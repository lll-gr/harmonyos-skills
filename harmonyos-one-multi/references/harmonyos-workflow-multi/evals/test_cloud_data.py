"""云测试数据脚本回归：截图按 taskId 分目录防跨设备冲突；xpath 定位摘要生成。

不访问网络（下载经 urlopen 打桩），不构建应用或调用设备。
"""

from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from run_evals import ROOT

SCRIPTS = ROOT / "scripts"


def _load_script(name: str):
    """文件名带连字符的脚本只能按路径加载。"""
    spec = importlib.util.spec_from_file_location(name.replace("-", "_"), SCRIPTS / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


cloud_report = _load_script("cloud-report")
cloud_xpath = _load_script("cloud-xpath")


class _FakeResponse:
    def __init__(self, data: bytes):
        self._data = data

    def read(self) -> bytes:
        return self._data

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False


def _write_json(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")


def _task_fixture(task_dir: Path) -> None:
    """两台设备使用同一位置号（1），是跨设备冲突的最小复现。"""
    _write_json(task_dir / "overview.json", {
        "categoryResults": [{"category": 24, "executeStatus": 3, "ruleInfo": {}}],
        "analysisSummary": {"overallAnalysis": {"errorRuleNum": 1, "waringRuleNum": 0}},
    })
    _write_json(task_dir / "problems.json", [{
        "ruleNumber": "7.1.1.4.4", "useCaseCn": "图标", "ruleLevel": "1", "count": 3,
        "errorTask": [
            {"taskId": "t1", "errorPositions": [1],
             "deviceInfo": {"displayName": "D1", "model": "M1", "sn": "S1"}},
            {"taskId": "t2", "errorPositions": [1],
             "deviceInfo": {"displayName": "D2", "model": "M2", "sn": "S2"}},
        ],
    }])
    _write_json(task_dir / "detail-t1.json", {
        "screenshotUrls": [{"position": 1, "url": "t1/shot-a.jpeg", "tempUrl": "http://mock/t1"}],
    })
    _write_json(task_dir / "detail-t2.json", {
        "screenshotUrls": [{"position": 1, "url": "t2/shot-b.jpeg", "tempUrl": "http://mock/t2"}],
    })


class ScreenshotCollisionTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="cloud-report-")
        self.addCleanup(self.temp.cleanup)
        self.task_dir = Path(self.temp.name) / "cloud-test" / "G1"
        _task_fixture(self.task_dir)

    def _run(self) -> None:
        group = cloud_report.load_task_group(self.task_dir)
        data = cloud_report.normalize(self.task_dir, group)
        with patch("urllib.request.urlopen", return_value=_FakeResponse(b"fake-jpeg")):
            shots = cloud_report.download_evidences(self.task_dir, data)
        out_path = self.task_dir.parent.parent / "output" / "report.html"
        cloud_report.build_report(self.task_dir, data, shots, out_path, "Demo")
        self.out_path = out_path

    def test_same_position_on_two_devices_lands_in_separate_files(self):
        self._run()
        shot1 = self.task_dir / "screenshots" / "t1" / "pos-1.jpeg"
        shot2 = self.task_dir / "screenshots" / "t2" / "pos-1.jpeg"
        self.assertTrue(shot1.exists() and shot2.exists(), "两设备的同位置号截图都应落盘")
        self.assertEqual(shot1.read_bytes(), shot2.read_bytes())

    def test_download_keys_and_report_mapping_carry_task_id(self):
        self._run()
        # 键为 (taskId, position)，不再按位置号一维去重
        evidences = cloud_report.load_task_group(self.task_dir)
        data = cloud_report.normalize(self.task_dir, evidences)
        keys = {(e["taskId"], e["position"]) for e in data["evidences"]}
        self.assertEqual(keys, {("t1", 1), ("t2", 1)})
        html = self.out_path.read_text(encoding="utf-8")
        # 模板查找必须带 taskId，否则同规则同位置号跨设备会取错证据
        self.assertIn("x.taskId===String(t.taskId)", html)
        self.assertIn("screenshots/t1/pos-1.jpeg", html)
        self.assertIn("screenshots/t2/pos-1.jpeg", html)


class _XPathBase(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="cloud-xpath-")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.task_dir = self.root / ".onemulti" / "cloud-test" / "G1"
        self._mini_project()
        self._xpath_fixture()

    def _mini_project(self) -> None:
        base = self.root / "product" / "entry" / "src" / "main"
        _write_json(base / "module.json5", {"module": {"name": "entry", "pages": "$profile:main_pages"}})
        _write_json(base / "resources" / "base" / "profile" / "main_pages.json", {"src": ["pages/Index"]})
        pages_dir = base / "ets" / "pages"
        pages_dir.mkdir(parents=True, exist_ok=True)
        (pages_dir / "Index.ets").write_text("@Entry struct Index{}", encoding="utf-8")
        mine = self.root / "features" / "mine" / "src" / "main"
        _write_json(mine / "resources" / "base" / "profile" / "route_map.json", {
            "routerMap": [{"name": "VipOpenCenter", "pageSourceFile": "src/main/ets/components/VipOpenCenter.ets"}],
        })

    def _xpath_fixture(self) -> None:
        _write_json(self.task_dir / "overview.json", {
            "analysisSummary": {"overallAnalysis": {"errorRuleNum": 1, "waringRuleNum": 0}}})
        _write_json(self.task_dir / "problems.json", [{
            "ruleNumber": "7.1.1.4.4", "useCaseCn": "图标", "ruleLevel": "1", "count": 3,
            "errorTask": [
                {"taskId": "t1", "errorPositions": [1, 2],
                 "deviceInfo": {"displayName": "D1", "model": "M1", "resolution": "100×200", "deviceKind": 0}},
                {"taskId": "t2", "errorPositions": [1],
                 "deviceInfo": {"displayName": "D2", "model": "M2", "resolution": "300×400", "deviceKind": 15}},
            ],
        }])
        _write_json(self.task_dir / "detail-t1.json", {
            "screenshotUrls": [
                {"position": 1, "url": "t1/a_icon_size.jpeg"},
                {"position": 2, "url": "t1/b_icon_size.jpeg"},
            ],
        })
        _write_json(self.task_dir / "detail-t2.json", {
            "screenshotUrls": [{"position": 1, "url": "t2/fold_c_icon_size.jpeg"}],
        })
        # t1 pos1：Index 页两处抖动观测（应聚成一组）；pos2：VipOpenCenter 页 + 轨迹 + null 后页
        _write_json(self.task_dir / "xpath-t1.json", {"testCaseList": [{"ruleNum": "7.1.1.4.4", "subTestcases": [
            {"position": "t1/a_icon_size.jpeg",
             "extInfos": {"pageOperateBefore": "routerPage: entry/pages/Index",
                          "pageOperateAfter": "routerPage: entry/pages/Index",
                          "issueComponents": [
                              {"type": "Image", "location": [10, 10, 30, 50], "errorMsg": "图标小于8vp"},
                              {"type": "Image", "location": [10, 12, 30, 52], "errorMsg": "图标小于8vp"}]}},
            {"position": "t1/b_icon_size.jpeg",
             "extInfos": {"pageOperateBefore": "navigationPage: entry/VipOpenCenter",
                          "pageOperateAfter": "routerPage: null",
                          "issueComponents": [{"type": "Image", "location": [500, 500, 520, 540]}],
                          "graphCompressOper": [{"xpath": "/root/Column/Row/Button[1]", "operType": "CLICK",
                                                 "text": "同意", "bounds": "[104,1852][1112,1982]"}]}},
        ]}]})
        # t2 pos1：折叠态（文件名含 fold）+ 系统权限页线索
        _write_json(self.task_dir / "xpath-t2.json", {"testCaseList": [{"ruleNum": "7.1.1.4.4", "subTestcases": [
            {"position": "t2/fold_c_icon_size.jpeg",
             "extInfos": {"pageOperateBefore": "navigationPage: entry/VipOpenCenter",
                          "pageOperateAfter": "routerPage: permissionmanager/pages/permissionGrantDialog/PermissionGrantDialog",
                          "issueComponents": [{"type": "List", "location": [0, 0, 300, 400]}]}},
        ]}]})


class XPathSummaryTests(_XPathBase):
    def test_summary_joins_resolves_and_clusters(self):
        markdown, stats = cloud_xpath.build_summary(self.task_dir, str(self.root))
        self.assertEqual(stats["joined"], 3)
        self.assertEqual(stats["missing"], 0)
        # 页面反查：router → main_pages；navigation → route_map
        self.assertIn("product/entry/src/main/ets/pages/Index.ets", markdown)
        self.assertIn("features/mine/src/main/ets/components/VipOpenCenter.ets", markdown)
        # 同组件抖动聚成一组，页面绑定跟随
        self.assertIn("观测 2 次", markdown)
        self.assertIn("页面 entry/pages/Index → entry/pages/Index", markdown)
        # null 页与系统页如实标注，不猜测映射
        self.assertIn("routerPage: null（页面未记录）", markdown)
        self.assertIn("未在工程 main_pages 注册表命中", markdown)
        # 折叠态来自证据文件名
        self.assertIn("折叠态", markdown)
        # 到达轨迹带末步操作、bounds 与文本
        self.assertIn('CLICK /root/Column/Row/Button[1] bounds=[104,1852][1112,1982]（"同意"）', markdown)
        # 摘要是裁剪产物，不应整页塞入原始 actionList
        self.assertNotIn("testCaseList", markdown)

    def test_unjoined_position_is_reported_as_gap(self):
        fixture = json.loads((self.task_dir / "problems.json").read_text(encoding="utf-8"))
        fixture[0]["errorTask"][0]["errorPositions"].append(9)  # detail 中不存在 pos 9
        _write_json(self.task_dir / "problems.json", fixture)
        markdown, stats = cloud_xpath.build_summary(self.task_dir, str(self.root))
        self.assertEqual(stats["missing"], 1)
        self.assertIn("未关联：9", markdown)

    def test_script_skips_cleanly_without_xpath_files(self):
        empty_dir = self.root / ".onemulti" / "cloud-test" / "G2"
        _write_json(empty_dir / "overview.json", {
            "analysisSummary": {"overallAnalysis": {"errorRuleNum": 1, "waringRuleNum": 0}}})
        _write_json(empty_dir / "problems.json", [])
        proc = subprocess.run(
            [sys.executable, str(SCRIPTS / "cloud-xpath.py"), str(empty_dir)],
            capture_output=True, text=True, encoding="utf-8", errors="replace")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("无 xpath", proc.stdout)
        self.assertFalse((empty_dir / "xpath-summary.md").exists())

    def test_ignored_rule_is_annotated_and_not_located(self):
        # 7.1.1.5.5 在忽略清单：标注原因，不做定位、不出设备段
        _write_json(self.task_dir / "problems.json", [{
            "ruleNumber": "7.1.1.5.5", "useCase": "UX_SERVICE_NO_LOSS_DYNAMIC_CHECKER",
            "useCaseCn": "无损耗动效", "ruleLevel": "1", "count": 1,
            "errorTask": [
                {"taskId": "t1", "errorPositions": [1],
                 "deviceInfo": {"displayName": "D1", "model": "M1", "resolution": "100×200", "deviceKind": 0}},
            ],
        }])
        markdown, stats = cloud_xpath.build_summary(self.task_dir, str(self.root))
        self.assertEqual(stats["ignored"], 1)
        self.assertIn("不建 Issue", markdown)
        self.assertIn("依赖视频证据", markdown)
        # 不做定位：不出现设备小节与定位产物（头部说明中的"页面线索"字样不算）
        self.assertNotIn("### D1", markdown)
        self.assertNotIn("- 证据位置", markdown)
        self.assertNotIn("问题组件", markdown)
        self.assertNotIn("命中页面全集", markdown)

    def test_usecase_name_collision_does_not_cause_ignore(self):
        # useCase 撞名（应用图标类 useCase 名）但规则号不在忽略清单：过滤键按 ruleNumber，照常定位
        fixture = json.loads((self.task_dir / "problems.json").read_text(encoding="utf-8"))
        fixture[0]["useCase"] = "UX_APP_ICON_CHECKER"
        _write_json(self.task_dir / "problems.json", fixture)
        markdown, stats = cloud_xpath.build_summary(self.task_dir, str(self.root))
        self.assertEqual(stats["ignored"], 0)
        self.assertIn("页面线索", markdown)
        self.assertIn("问题组件", markdown)

    def test_trace_renders_ordinal_when_text_missing(self):
        # 轨迹无 text 时按结构下标标注屏幕序位；嵌套列表取最内层下标（实际点击所在列表）
        xpath_t2 = json.loads((self.task_dir / "xpath-t2.json").read_text(encoding="utf-8"))
        sub = xpath_t2["testCaseList"][0]["subTestcases"][0]
        sub["extInfos"]["graphCompressOper"] = [{
            "xpath": "/root/Column/List/ListItem[2]/Column/Column/Column/List/ListItem[1]/Column",
            "operType": "CLICK", "bounds": "[91,1691][1125,1980]"}]
        _write_json(self.task_dir / "xpath-t2.json", xpath_t2)
        markdown, stats = cloud_xpath.build_summary(self.task_dir, str(self.root))
        # 外层 ListItem[2]、内层 ListItem[1]：取内层 → 屏幕第 2 项（0 基下标 1）
        self.assertIn("（列表第 2 项，0 基下标 1，无文本回传）", markdown)
        self.assertIn("bounds=[91,1691][1125,1980]", markdown)
        # text 存在的步骤维持文本注记，不出现序位标注
        self.assertIn('（"同意"）', markdown)
        self.assertNotIn("（列表第 1 项", markdown)

    def test_hit_page_inventory_lists_deduped_pages(self):
        markdown, stats = cloud_xpath.build_summary(self.task_dir, str(self.root))
        self.assertEqual(stats["joined"], 3)
        inventory = [line for line in markdown.splitlines() if line.startswith("- 命中页面全集")]
        self.assertEqual(len(inventory), 1)
        # t1: Index、VipOpenCenter(+null)；t2: VipOpenCenter、permissionmanager → 去重 3 页，null 不计入
        self.assertIn("3 页", inventory[0])
        self.assertIn("entry/pages/Index", inventory[0])
        self.assertIn("entry/VipOpenCenter", inventory[0])
        self.assertIn("permissionmanager/pages/permissionGrantDialog/PermissionGrantDialog", inventory[0])
        self.assertNotIn("未记录", inventory[0])


class CleanErrorTests(unittest.TestCase):
    """坏数据必须干净报错（前缀 + 退出码 2），不得抛堆栈。"""

    def _run(self, script: str, task_dir: Path):
        return subprocess.run(
            [sys.executable, str(SCRIPTS / script), str(task_dir)],
            capture_output=True, text=True, encoding="utf-8", errors="replace")

    def test_corrupt_json_exits_cleanly_for_both_scripts(self):
        # cloud-report 的入口数据是 overview.json
        with tempfile.TemporaryDirectory(prefix="cloud-corrupt-") as temp:
            task_dir = Path(temp) / "G1"
            task_dir.mkdir()
            (task_dir / "overview.json").write_text("{broken", encoding="utf-8")
            proc = self._run("cloud-report.py", task_dir)
            self.assertEqual(proc.returncode, 2, proc.stderr)
            self.assertIn("[cloud-report] 无法读取", proc.stderr)
            self.assertNotIn("Traceback", proc.stderr)
        # cloud-xpath 的入口数据是 problems.json 与 xpath-<taskId>.json
        with tempfile.TemporaryDirectory(prefix="cloud-corrupt-") as temp:
            task_dir = Path(temp) / "G1"
            task_dir.mkdir()
            _write_json(task_dir / "problems.json", [])
            (task_dir / "xpath-t1.json").write_text("{broken", encoding="utf-8")
            proc = self._run("cloud-xpath.py", task_dir)
            self.assertEqual(proc.returncode, 2, proc.stderr)
            self.assertIn("[cloud-xpath] 无法读取", proc.stderr)
            self.assertNotIn("Traceback", proc.stderr)


if __name__ == "__main__":
    unittest.main()
