# -*- coding: utf-8 -*-
"""v2.5.13 补测轮（isSupplementaryTest 通道）端到端门测试（方案9 + 方案11）。

覆盖工单（方案9 定稿 v5 + 方案11 定稿 v1.1）验收面：
- test-input 补测轮门：isSupplementaryTest 恰为 true、一次一轮次互斥（batchId/uxIssueIds/
  supplementBreakpoints）、issueIds 键必须在场且允许空列表（空 = 无需补测，R0 由消费端
  落实）、decisions 指断点标注副本硬拒（现行账本不带 breakpoint 键）、旧键 isRetest
  硬拒（已更名）、isHealth 交接值即生效值（缺省 false、非布尔 false + 警告，R6）、
  公开硬门无补测意图 (None, None) 零变化；
- 命名第六形态：run-supp-<批次>-<ts> 与断点补测同前缀、段数区分（classify 三态互斥），
  闸门双向拦（漏断点段/多写一段/跨形态根），main 报错顺序（R0 判空先于命名闸、
  输入原因先于根名报错）；
- prepare 补测模式（有源路）：账本驱动半径（黄金 5 lg 原名复用、点名作废复活已 pass
  用例、not_modified 剔除、未映射两文案告警、R4 全映射不上指引无源路）、R0/R3 无需
  补测（NothingToRetest）、isHealth 交接值生效（源 02 不再被读）、绑定看现有绑定
  （重算/保留/剔除）、--issue-ids 拒、--case-ids 只能收窄、regression.json mode=retest、幂等；
- generate_cases 补测轮无源路（方案11 R2）：issueIds 锁范围实例化（内存标注、02 四键
  testInput、无 regression.json）、R0/R3 话术退出码 4、R5 兄弟守卫（含 issueIds 扇入、
  --fresh-first-run 豁免、先于 probe）、multi 批次段拒、预创建根注册表副本指引、
  不正确拒绝启动不回退 CLI 现状路、旧键拒绝、内存标注不落盘（N14 与落盘副本比对）。

黄金 fixture 复用 supp-golden（run-20261124-112200 判定件副本）；账本按黄金用例合成
（每个 adapt 用例一条检查项：checkId 取用例、form 取 sourceTargetForms[0]），缺省
lg=not_applicable、md/sm=passed——补测半径只看账本 status，与源 run 判定解耦。
无源路用 recipes 账本（29 Issue / 68 检查项，not_modified 3 个）搭合成工程。
fixture 的 case.json 为 CRLF 行尾，「保留绑定零改动」断言用 writer 归一化比对
（json.dumps indent=2）而非裸字节比对；真实 run（LF）两者等价。
"""
import contextlib
import io
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from assets.hypium.annotate_decisions import annotate
from assets.hypium.generate_cases import main as generate_main
from assets.hypium.prepare_regression import main as prepare_main
from assets.hypium.prepare_regression import NothingToRetest, prepare
from assets.hypium.run_naming import classify, validate_run_name
from assets.hypium.test_input import (NOTHING_TO_RETEST_EXIT, NOTHING_TO_RETEST_MESSAGE,
                                      load_supplementary_test_input,
                                      load_test_input, load_ux_test_input)

ROOT = Path(__file__).resolve().parents[1]
GOLDEN = ROOT / "tests" / "fixtures" / "supp-golden" / "run-20261124-112200"
RECIPES = ROOT / "tests" / "fixtures" / "recipes"
SN = "recipes-xt2-fixture"

LG = sorted(["ADAPT-B01-UI-001-lg-196e00b9b78f", "ADAPT-B01-UI-002-lg-f2d8a666a7bd",
             "ADAPT-B01-UI-003-lg-0e1b500fa76c", "ADAPT-B01-UI-004-lg-e3e9d6a5674c",
             "ADAPT-B01-UI-005-lg-488db432b16d"])
SM1 = "ADAPT-B01-UI-001-sm-b9fb0cc27232"
ISSUES = ["B01-UI-001", "B01-UI-002", "B01-UI-003", "B01-UI-004", "B01-UI-005"]
EXPECTED_DEVICE_STATE = {"breakpoint": "lg", "orientation": "landscape",
                         "basis": "supp-registry-refresh", "verification": "candidate"}


_SOURCE_SEQ = [0]


def golden_source(tmp):
    """黄金 fixture 拷入临时目录（共享原件零触碰），返回源 run 路径。

    同一 tmp 内可能多次拷贝（一个测试里两段 prepare 各用独立源），目录名递增避免冲突。
    """
    n = _SOURCE_SEQ[0]
    _SOURCE_SEQ[0] += 1
    dest = Path(tmp) / ("run-20261124-112200" if n == 0 else f"run-20261124-112200-{n}")
    shutil.copytree(GOLDEN, dest)
    return dest


def build_ledger(run_dir, statuses=None, extra_issues=(), mutate=None):
    """按黄金用例合成现行账本：每个 adapt 用例一条检查项（checkId 取用例、form 取
    sourceTargetForms[0]）；缺省 lg=not_applicable、md/sm=passed。statuses 按
    (issueId, 断点) 覆盖；extra_issues 追加整条 Issue；mutate 后处理文档。"""
    issues = {}
    for path in sorted((run_dir / "cases").glob("*/case.json")):
        if path.parent.name.startswith("HEALTH-"):
            continue
        case = json.loads(path.read_text(encoding="utf-8-sig"))
        bp = case["verifyStates"][0]["breakpoint"]
        status = (statuses or {}).get((case["issueId"], bp),
                                      "not_applicable" if bp == "lg" else "passed")
        issues.setdefault(case["issueId"], []).append(
            dict(form=case["sourceTargetForms"][0], checkId=case["checkId"],
                 routeId=case.get("routeId", ""), check=case.get("expected_result", ""),
                 status=status))
    doc = dict(issues=[dict(issueId=iid, batchId="B01", changeStatus="modified",
                            verification=[dict(item) for item in items])
                       for iid, items in sorted(issues.items())])
    doc["issues"].extend(dict(issue) for issue in extra_issues)
    if mutate is not None:
        mutate(doc)
    return doc


def ghost_issue(iid, check_id, status="not_verified", change_status="modified"):
    """合成无对应用例的 Issue（未映射半径语义测试用）。"""
    return dict(issueId=iid, batchId="B01", changeStatus=change_status,
                verification=[dict(form="tablet", checkId=check_id, routeId="R-GHOST",
                                  check="ghost", status=status)])


def with_breakpoint_keys(doc):
    """把账本变成断点标注副本形态（检查项带 breakpoint 键，annotate_decisions 同款）。"""
    for issue in doc["issues"]:
        for item in issue["verification"]:
            item["breakpoint"] = "lg"


def set_item_form(doc, iid, check_id, form):
    for issue in doc["issues"]:
        if issue["issueId"] == iid:
            for item in issue["verification"]:
                if item["checkId"] == check_id:
                    item["form"] = form


def add_item(doc, iid, check_id, status="not_verified"):
    for issue in doc["issues"]:
        if issue["issueId"] == iid:
            issue["verification"].append(dict(form="tablet", checkId=check_id,
                                              routeId="R-GHOST", check="ghost", status=status))


def write_project(root, ledger_doc):
    """搭 <root>/.onemulti/output 布局（manifest 地址按工程根解析）。"""
    (root / ".onemulti" / "output").mkdir(parents=True, exist_ok=True)
    (root / ".onemulti" / "decisions.json").write_text(
        json.dumps(ledger_doc, ensure_ascii=False), encoding="utf-8")
    (root / ".onemulti" / "output" / "route-map.json").write_text("{}", encoding="utf-8")
    return root / ".onemulti" / "output"


def write_manifest_root(output, doc):
    """预创建仅含 workflow-input/test-input.json 的 run 根（doc 为完整 manifest）。"""
    (output / "workflow-input").mkdir(parents=True, exist_ok=True)
    (output / "workflow-input" / "test-input.json").write_text(
        json.dumps(doc, ensure_ascii=False), encoding="utf-8")


def recipes_project(root):
    """recipes 账本搭合成工程（无源路专用）：decisions/route-map 拷入工程（原件零触碰），
    返回 <root>/.onemulti/output——与 retest_doc 默认地址对齐。"""
    (root / ".onemulti" / "output").mkdir(parents=True, exist_ok=True)
    shutil.copy(RECIPES / "decisions.json", root / ".onemulti" / "decisions.json")
    shutil.copy(RECIPES / "route-map.json", root / ".onemulti" / "output" / "route-map.json")
    return root / ".onemulti" / "output"


def retest_doc(issue_ids=None, is_health="unset", is_retest_key=False):
    """补测轮 manifest：issue_ids 缺省 = 显式全部五条（R0 后「空 = 无需补测」只由
    显式 [] 触发，默认不再用空列表表达「全部账本」）；"unset" 即键缺席。"""
    doc = dict(schema_version="onemulti.test-input/v1", isSupplementaryTest=True,
               decisions=".onemulti/decisions.json",
               routeMap=".onemulti/output/route-map.json")
    if issue_ids == "unset":
        pass
    else:
        doc["issueIds"] = list(ISSUES if issue_ids is None else issue_ids)
    if is_health != "unset":
        doc["isHealth"] = is_health
    if is_retest_key:
        doc.pop("isSupplementaryTest")
        doc["isRetest"] = True
    return doc


def edit_registry(source, mutate):
    """读取/改写源 run 注册表（测试夹具变异用）。"""
    path = source / "device-registry.json"
    doc = json.loads(path.read_text(encoding="utf-8-sig"))
    mutate(doc)
    path.write_text(json.dumps(doc, ensure_ascii=False), encoding="utf-8")


def write_source_02(src, is_health="unset"):
    """往源 run 补 02-test-cases.json（isHealth 交接值对照用——源 02 恒记指定值，
    证明交接值即生效值、源 02 不再被读；"unset" 即无 testInput）。
    """
    doc = dict(adaptTestCases=[], uxHealthTestCases=[])
    if is_health != "unset":
        doc["testInput"] = {"source": "manifest", "issueIds": [], "isHealth": is_health}
    (src / "02-test-cases.json").write_text(json.dumps(doc, ensure_ascii=False),
                                           encoding="utf-8")


def read_case(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))


def normalized_dump(case):
    """与 prepare 写入口径一致的归一化输出（indent=2、ensure_ascii=False）。"""
    return json.dumps(case, ensure_ascii=False, indent=2)


class RetestGateTests(unittest.TestCase):
    """test-input 补测轮门（load_test_input 转交 + 公开硬门）。"""

    def _load(self, doc, ledger_doc=None):
        with tempfile.TemporaryDirectory() as tmp:
            ledger = ledger_doc if ledger_doc is not None else build_ledger(GOLDEN)
            output = write_project(Path(tmp) / "proj", ledger)
            run_root = output / "run-supp-B01-20261124-150000"
            write_manifest_root(run_root, doc)
            return load_test_input(run_root)

    def _load_public(self, doc, ledger_doc=None):
        with tempfile.TemporaryDirectory() as tmp:
            ledger = ledger_doc if ledger_doc is not None else build_ledger(GOLDEN)
            output = write_project(Path(tmp) / "proj", ledger)
            run_root = output / "run-supp-B01-20261124-150000"
            write_manifest_root(run_root, doc)
            return load_supplementary_test_input(run_root)

    def test_valid_manifest_carries_flag_and_ids(self):
        manifest, reason = self._load(retest_doc(issue_ids=["B01-UI-001"]))
        self.assertIsNone(reason)
        self.assertIs(manifest["isSupplementaryTest"], True)
        self.assertEqual(manifest["issueIds"], ["B01-UI-001"])
        self.assertEqual(manifest["decisions"].name, "decisions.json")
        self.assertNotIn("isHealthWarning", manifest)
        self.assertFalse(manifest["isHealth"])    # 未提供交接值 → 缺省 false，不警告

    def test_empty_issue_ids_allowed(self):
        manifest, reason = self._load(retest_doc(issue_ids=[]))
        self.assertIsNone(reason)
        self.assertEqual(manifest["issueIds"], [])   # 空 = 无需补测（R0 由消费端落实）

    def test_conflicts_rejected(self):
        for key, value in (("batchId", "B01"), ("uxIssueIds", ["B01-UX-001"]),
                           ("supplementBreakpoints", ["lg"])):
            doc = retest_doc()
            doc[key] = value
            manifest, reason = self._load(doc)
            self.assertIsNone(manifest, key)
            self.assertIn("不得同时携带 isSupplementaryTest 与 " + key, reason)

    def test_non_bool_flag_rejected(self):
        for value in ("true", 1):
            doc = retest_doc()
            doc["isSupplementaryTest"] = value
            manifest, reason = self._load(doc)
            self.assertIsNone(manifest)
            self.assertIn("isSupplementaryTest 须为布尔 true", reason)

    def test_explicit_false_falls_back_to_reval(self):
        doc = retest_doc(issue_ids=["B01-UI-001"])
        doc["isSupplementaryTest"] = False
        manifest, reason = self._load(doc)
        self.assertIsNone(reason)
        self.assertNotIn("isSupplementaryTest", manifest)   # 显式 false = 非补测轮
        self.assertEqual(manifest["issueIds"], ["B01-UI-001"])
        self.assertIs(manifest["isHealth"], False)          # 复验门缺省 false

    def test_issue_ids_missing_or_invalid(self):
        manifest, reason = self._load(retest_doc(issue_ids="unset"))
        self.assertIsNone(manifest)
        self.assertIn("必须携带 issueIds 键", reason)
        for bad in ("x", [""], ["B01-UI-001", "B01-UI-001"]):
            doc = retest_doc()
            doc["issueIds"] = bad
            manifest, reason = self._load(doc)
            self.assertIsNone(manifest)
            self.assertIn("须为不重复的字符串列表", reason)

    def test_ishealth_defaults_false(self):
        manifest, reason = self._load(retest_doc())           # 缺席 → 缺省 false，无警告
        self.assertIsNone(reason)
        self.assertFalse(manifest["isHealth"])
        self.assertNotIn("isHealthWarning", manifest)
        manifest, reason = self._load(retest_doc(is_health="yes"))
        self.assertIsNone(reason)
        self.assertFalse(manifest["isHealth"])                # 非布尔 → false + 警告
        self.assertIn("isHealth 非布尔", manifest["isHealthWarning"])
        self.assertIn("视为缺省", manifest["isHealthWarning"])
        self.assertNotIn("继承源 run", manifest["isHealthWarning"])   # 交接值即生效值

    def test_ishealth_handoff_wins(self):
        # 交接 isHealth=true 而源 run 02 记 false → 生效值 = 交接值（R6：交接值即生效值）
        with tempfile.TemporaryDirectory() as tmp:
            src = golden_source(tmp)
            write_source_02(src, is_health=False)
            output = write_project(Path(tmp) / "proj", build_ledger(src))
            run_root = output / "run-supp-B01-20261124-150000"
            write_manifest_root(run_root, retest_doc(is_health=True))
            result = prepare(src, output=run_root)
            self.assertIs(result["isHealth"], True)           # 交接值生效，源 02 不再被读
            self.assertFalse(any("继承源 run" in w for w in result["warnings"]))

    def test_old_key_renamed_rejected_on_both_entries(self):
        manifest, reason = self._load(retest_doc(issue_ids=["B01-UI-001"], is_retest_key=True))
        self.assertIsNone(manifest)
        self.assertIn("已更名为 isSupplementaryTest", reason)
        manifest, reason = self._load_public(retest_doc(issue_ids=["B01-UI-001"], is_retest_key=True))
        self.assertIsNone(manifest)
        self.assertIn("已更名为 isSupplementaryTest", reason)

    def test_breakpoint_copy_rejected(self):
        manifest, reason = self._load(retest_doc(),
                                      ledger_doc=build_ledger(GOLDEN, mutate=with_breakpoint_keys))
        self.assertIsNone(manifest)
        self.assertIn("断点标注副本", reason)
        self.assertIn("现行账本", reason)

    def test_unknown_issue_ids_rejected(self):
        manifest, reason = self._load(retest_doc(issue_ids=["B01-UI-999"]))
        self.assertIsNone(manifest)
        self.assertIn("在 decisions 文件中找不到", reason)
        self.assertIn("B01-UI-999", reason)

    def test_ux_gate_absent_list_covers_both_keys(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = write_project(Path(tmp) / "proj", build_ledger(GOLDEN))
            run_root = output / "run-uxr-B01-20261124-150000"
            doc = retest_doc(issue_ids="unset")   # 不带其余缺席清单键，让互斥走到目标键
            doc["uxIssueIds"] = ["B01-UX-001"]
            write_manifest_root(run_root, doc)
            manifest, reason = load_ux_test_input(run_root)
            self.assertIsNone(manifest)
            self.assertIn("UX 复验输入不得携带 isSupplementaryTest", reason)
            doc = retest_doc(issue_ids="unset", is_retest_key=True)
            doc["uxIssueIds"] = ["B01-UX-001"]
            write_manifest_root(run_root, doc)
            manifest, reason = load_ux_test_input(run_root)
            self.assertIsNone(manifest)
            self.assertIn("UX 复验输入不得携带 isRetest", reason)

    def test_public_gate_without_intent_returns_none_none(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = write_project(Path(tmp) / "proj", build_ledger(GOLDEN))
            run_root = output / "run-supp-B01-20261124-150000"
            self.assertEqual(load_supplementary_test_input(run_root), (None, None))  # 文件缺失
            write_manifest_root(run_root, retest_doc())
            manifest, reason = load_supplementary_test_input(run_root)
            self.assertIsNotNone(manifest)   # 合法 → (manifest, None)
            self.assertIsNone(reason)
            reval_doc = dict(schema_version="onemulti.test-input/v1", issueIds=["B01-UI-001"],
                            decisions=".onemulti/decisions.json",
                            routeMap=".onemulti/output/route-map.json")
            write_manifest_root(run_root, reval_doc)
            self.assertEqual(load_supplementary_test_input(run_root), (None, None))  # 无键 → 不接管
            doc = retest_doc(issue_ids=["B01-UI-001"])
            doc["isSupplementaryTest"] = False
            write_manifest_root(run_root, doc)
            self.assertEqual(load_supplementary_test_input(run_root), (None, None))  # false → 非补测


class RetestNamingTests(unittest.TestCase):
    """第六形态：RETEST_RE / 闸门双向拦 / main 报错顺序。"""

    def test_classify_retest_vs_supp_vs_platform(self):
        self.assertEqual(classify("run-supp-B01-20261127-100000"), "retest")
        self.assertEqual(classify("run-supp-B01-lg-20261127-100000"), "supp")
        self.assertEqual(classify("run-supp-20261127-100000"), "platform")   # 批次段=supp

    def test_validate_run_name_cross_channel(self):
        self.assertIsNone(validate_run_name("run-supp-B01-20261124-150000", "retest"))
        err = validate_run_name("run-supp-B01-lg-20261124-150000", "retest")
        self.assertIn("run-supp-<批次>-<YYYYMMDD>-<HHMMSS>", err)   # 断点补测名在补测轮通道被拒
        self.assertIn("run-supp-B01-20261124-150000", err)
        err = validate_run_name("run-supp-B01-20261124-150000", "supp")
        self.assertIn("run-supp-<批次>-<断点段>-", err)             # 补测轮名在断点补测通道被拒
        self.assertIsNotNone(validate_run_name("run-reval-B01-20261124-150000", "retest"))

    @staticmethod
    def run_main(argv):
        out, err = io.StringIO(), io.StringIO()
        with mock.patch.object(sys, "argv", ["prepare_regression.py"] + argv):
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                try:
                    prepare_main()
                    code = 0
                except SystemExit as exc:
                    code = exc.code
        return code, out.getvalue(), err.getvalue()

    def test_main_gate_cross_form_rejections(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = golden_source(tmp)
            output = write_project(Path(tmp) / "proj", build_ledger(src))
            # 补测 manifest 落 reval 名根 → 期望第六形态报错
            out = output / "run-reval-B01-20261124-150000"
            write_manifest_root(out, retest_doc())
            code, stdout, err = self.run_main(["--run-dir", str(src), "--output", str(out)])
            self.assertEqual(code, 1)
            self.assertIn("run-supp-<批次>-<YYYYMMDD>-<HHMMSS>", err)
            self.assertEqual(sorted(p.name for p in out.rglob("*")),
                             ["test-input.json", "workflow-input"])
            # 补测 manifest 落断点补测名根（多写断点段）→ 同上
            out = output / "run-supp-B01-lg-20261124-150000"
            write_manifest_root(out, retest_doc())
            code, stdout, err = self.run_main(["--run-dir", str(src), "--output", str(out)])
            self.assertEqual(code, 1)
            self.assertIn("run-supp-<批次>-<YYYYMMDD>-<HHMMSS>", err)
            # retest 名根混复验 manifest → 期望 reval 报错
            out = output / "run-supp-B01-20261124-150000"
            write_manifest_root(out, dict(schema_version="onemulti.test-input/v1",
                                           issueIds=["B01-UI-001"],
                                           decisions=".onemulti/decisions.json",
                                           routeMap=".onemulti/output/route-map.json"))
            code, stdout, err = self.run_main(["--run-dir", str(src), "--output", str(out)])
            self.assertEqual(code, 1)
            self.assertIn("run-reval-<批次>-<YYYYMMDD>-<HHMMSS>", err)
            # retest 名根混断点补测 manifest → 期望 supp 报错
            write_manifest_root(out, dict(schema_version="onemulti.test-input/v1",
                                           supplementBreakpoints=["lg"],
                                           decisions=".onemulti/decisions.json",
                                           routeMap=".onemulti/output/route-map.json"))
            code, stdout, err = self.run_main(["--run-dir", str(src), "--output", str(out)])
            self.assertEqual(code, 1)
            self.assertIn("run-supp-<批次>-<断点段>-", err)

    def test_main_reports_input_reason_before_naming_gate(self):
        # 不正确的补测输入落在合规 retest 名根 → 报输入的具体原因，不是根名报错
        with tempfile.TemporaryDirectory() as tmp:
            src = golden_source(tmp)
            output = write_project(Path(tmp) / "proj", build_ledger(src))
            out = output / "run-supp-B01-20261124-150000"
            write_manifest_root(out, retest_doc(issue_ids=["B01-UI-999"]))
            code, stdout, err = self.run_main(["--run-dir", str(src), "--output", str(out)])
            self.assertEqual(code, 1)
            self.assertIn("在 decisions 文件中找不到", err)
            self.assertNotIn("run 根名不合规", err)

    def test_main_r0_empty_issue_ids_exit_4_before_naming_gate(self):
        # N13（R0）：空 issueIds → 话术走 stdout、原因行走 stderr、exit 4 零写入；
        # 根名不合规的空 issueIds 根同样 4（R0 判空先于命名闸）。
        with tempfile.TemporaryDirectory() as tmp:
            src = golden_source(tmp)
            output = write_project(Path(tmp) / "proj", build_ledger(src))
            out = output / "run-supp-B01-20261124-150000"
            write_manifest_root(out, retest_doc(issue_ids=[]))
            code, stdout, err = self.run_main(["--run-dir", str(src), "--output", str(out)])
            self.assertEqual(code, NOTHING_TO_RETEST_EXIT)
            self.assertEqual(stdout, NOTHING_TO_RETEST_MESSAGE + "\n")
            self.assertIn("issueIds 为空列表", err)
            self.assertEqual(sorted(p.name for p in out.rglob("*")),
                             ["test-input.json", "workflow-input"])
            out = output / "run-reval-B01-20261124-150000"      # 根名不合规同样 R0 在前
            write_manifest_root(out, retest_doc(issue_ids=[]))
            code, stdout, err = self.run_main(["--run-dir", str(src), "--output", str(out)])
            self.assertEqual(code, NOTHING_TO_RETEST_EXIT)
            self.assertEqual(stdout, NOTHING_TO_RETEST_MESSAGE + "\n")
            self.assertNotIn("run 根名不合规", err)


class RetestRadiusTests(unittest.TestCase):
    """prepare 补测模式半径（账本驱动）：黄金 fixture 端到端。"""

    def _prepare(self, tmp, ledger_doc, doc=None, src_mutate=None, **kwargs):
        src = golden_source(tmp)
        if src_mutate is not None:
            src_mutate(src)
        output = write_project(Path(tmp) / "proj", ledger_doc)
        run_root = output / "run-supp-B01-20261124-150000"
        write_manifest_root(run_root, doc if doc is not None else retest_doc())
        return src, run_root, prepare(src, output=run_root, **kwargs)

    def test_golden_ledger_scoped_issue_ids(self):
        with tempfile.TemporaryDirectory() as tmp:
            src, run_root, result = self._prepare(
                tmp, build_ledger(GOLDEN), doc=retest_doc(issue_ids=ISSUES))
            self.assertEqual(result["mode"], "retest")
            self.assertEqual(result["case_ids"], LG)          # lg 5 原名复用
            self.assertEqual(result["excluded_case_ids"], sorted(
                ["ADAPT-B01-UI-001-md-5827030375df", SM1,
                 "ADAPT-B01-UI-002-sm-c12d49264eae", "ADAPT-B01-UI-003-sm-705bd7190d90",
                 "ADAPT-B01-UI-004-md-fc1fd1fdc85d", "ADAPT-B01-UI-004-sm-3f26bd7a14d3",
                 "ADAPT-B01-UI-005-sm-617546ff4657"]))
            self.assertEqual(result["scopeIssueIds"], sorted(ISSUES))
            self.assertEqual(len(result["targetChecks"]), 5)  # 5 条 lg 欠账检查项
            self.assertIn({"issueId": "B01-UI-001", "form": "tablet",
                           "checkId": "home-grid-lg-4col"}, result["targetChecks"])
            self.assertEqual(result["unmappedChecks"], [])
            self.assertEqual(result["skippedNotModifiedIssueIds"], [])

    def test_single_issue_scoped(self):
        with tempfile.TemporaryDirectory() as tmp:
            src, run_root, result = self._prepare(
                tmp, build_ledger(GOLDEN), doc=retest_doc(issue_ids=["B01-UI-002"]))
            self.assertEqual(result["case_ids"], [LG[1]])
            self.assertEqual(result["scopeIssueIds"], ["B01-UI-002"])

    def test_empty_issue_ids_reports_nothing_to_retest(self):
        # R0：空 issueIds = 无需补测（库层兜底抛 NothingToRetest；main 层话术见 N13），零写入
        with tempfile.TemporaryDirectory() as tmp:
            src = golden_source(tmp)
            output = write_project(Path(tmp) / "proj", build_ledger(src))
            run_root = output / "run-supp-B01-20261124-150000"
            write_manifest_root(run_root, retest_doc(issue_ids=[]))
            with self.assertRaises(NothingToRetest):
                prepare(src, output=run_root)
            self.assertEqual(sorted(p.name for p in run_root.rglob("*")),
                             ["test-input.json", "workflow-input"])

    def test_concluded_check_revived_by_ledger(self):
        # 账本置 not_verified → 源 run 已 pass 的用例照进半径（点名作废；产物零改动）
        with tempfile.TemporaryDirectory() as tmp:
            ledger = build_ledger(GOLDEN, statuses={("B01-UI-001", "sm"): "not_verified"})
            src, run_root, result = self._prepare(tmp, ledger)
            self.assertEqual(result["case_ids"], sorted([*LG, SM1]))
            out_case = read_case(run_root / "cases" / SM1 / "case.json")
            src_case = read_case(src / "cases" / SM1 / "case.json")
            self.assertEqual(out_case, src_case)               # 用例对象零改动
            self.assertEqual((run_root / "cases" / SM1 / "case.json").read_text(encoding="utf-8"),
                             normalized_dump(src_case))         # writer 归一化逐字节同

    def test_concluded_checks_not_selected(self):
        with tempfile.TemporaryDirectory() as tmp:
            ledger = build_ledger(GOLDEN, statuses={("B01-UI-001", "lg"): "failed"})
            src, run_root, result = self._prepare(tmp, ledger)
            self.assertEqual(result["case_ids"], LG[1:])        # failed 不进半径

    def test_form_mismatch_goes_unmapped(self):
        # 同 checkId、账本 form=phone、用例 forms=[tablet] → 检查项无对应用例
        def mutate(doc):
            set_item_form(doc, "B01-UI-001", "home-grid-lg-4col", "phone")
        with tempfile.TemporaryDirectory() as tmp:
            src, run_root, result = self._prepare(tmp, build_ledger(GOLDEN, mutate=mutate))
            self.assertEqual(result["case_ids"], LG[1:])
            self.assertIn({"issueId": "B01-UI-001", "form": "phone",
                           "checkId": "home-grid-lg-4col"}, result["unmappedChecks"])
            self.assertTrue(any("B01-UI-001" in w for w in result["warnings"]))

    def test_not_modified_issues_skipped(self):
        extra = ghost_issue("B01-UI-009", "ghost-009", change_status="not_modified")
        with tempfile.TemporaryDirectory() as tmp:
            src, run_root, result = self._prepare(
                tmp, build_ledger(GOLDEN, extra_issues=[extra]),
                doc=retest_doc(issue_ids=[*ISSUES, "B01-UI-009"]))
            self.assertEqual(result["skippedNotModifiedIssueIds"], ["B01-UI-009"])
            self.assertEqual(result["case_ids"], LG)
            self.assertTrue(any("not_modified" in w and "B01-UI-009" in w
                                for w in result["warnings"]))
            # 范围只剩 not_modified Issue → R3：无需补测（NothingToRetest），零写入
            output = run_root.parent / "run-supp-B01-20261124-150001"
            write_manifest_root(output, retest_doc(issue_ids=["B01-UI-009"]))
            with self.assertRaisesRegex(NothingToRetest, "全部 changeStatus=not_modified"):
                prepare(src, output=output)
            self.assertEqual(sorted(p.name for p in output.rglob("*")),
                             ["test-input.json", "workflow-input"])

    def test_partial_unmapped_warns_both_wordings(self):
        # Issue 不在源 run（B01-UI-010 新增）+ Issue 在源 run 但检查项无用例（B01-UI-001 加项）
        def mutate(doc):
            add_item(doc, "B01-UI-001", "ghost-001")
        extra = ghost_issue("B01-UI-010", "ghost-010")
        with tempfile.TemporaryDirectory() as tmp:
            src, run_root, result = self._prepare(
                tmp, build_ledger(GOLDEN, extra_issues=[extra], mutate=mutate),
                doc=retest_doc(issue_ids=[*ISSUES, "B01-UI-010"]))
            self.assertEqual(result["case_ids"], LG)           # 其余照常
            self.assertEqual({c["issueId"] for c in result["unmappedChecks"]},
                             {"B01-UI-001", "B01-UI-010"})
            self.assertTrue(any("Issue 不在源 run" in w and "B01-UI-010" in w
                                for w in result["warnings"]))
            self.assertTrue(any("该检查项没有对应用例" in w and "B01-UI-001" in w
                                for w in result["warnings"]))

    def test_all_targets_unmapped_zero_writes(self):
        extra = ghost_issue("B01-UI-010", "ghost-010")
        with tempfile.TemporaryDirectory() as tmp:
            src = golden_source(tmp)
            output = write_project(Path(tmp) / "proj", build_ledger(src, extra_issues=[extra]))
            run_root = output / "run-supp-B01-20261124-150000"
            write_manifest_root(run_root, retest_doc(issue_ids=["B01-UI-010"]))
            # R4：全映射不上 = 源 run 接不住 → 报错指引改走无源路（--fresh-first-run 豁免）
            with self.assertRaises(ValueError) as ctx:
                prepare(src, output=run_root)
            self.assertIn("全部映射不上源 run 用例", str(ctx.exception))
            self.assertIn("generate_cases", str(ctx.exception))
            self.assertIn("--fresh-first-run", str(ctx.exception))
            self.assertEqual(sorted(p.name for p in run_root.rglob("*")),
                             ["test-input.json", "workflow-input"])

    def test_all_concluded_zero_writes(self):
        statuses = {("B01-UI-001", "lg"): "passed", ("B01-UI-001", "md"): "passed",
                    ("B01-UI-001", "sm"): "failed"}
        with tempfile.TemporaryDirectory() as tmp:
            src = golden_source(tmp)
            output = write_project(Path(tmp) / "proj", build_ledger(src, statuses=statuses))
            run_root = output / "run-supp-B01-20261124-150000"
            write_manifest_root(run_root, retest_doc(issue_ids=["B01-UI-001"]))
            # R3：范围内没有未结论检查项 → 无需补测（NothingToRetest），零写入
            with self.assertRaisesRegex(NothingToRetest, "没有未结论检查项"):
                prepare(src, output=run_root)
            self.assertFalse((run_root / "02-test-cases.json").exists())

    def test_regressed_source_hint_for_unmapped(self):
        extra = ghost_issue("B01-UI-010", "ghost-010")
        with tempfile.TemporaryDirectory() as tmp:
            def mutate(src):
                (src / "regression.json").write_text(json.dumps(
                    dict(schema="onemulti.regression/v1", mode="regression")), encoding="utf-8")
            src, run_root, result = self._prepare(
                tmp, build_ledger(GOLDEN, extra_issues=[extra]), src_mutate=mutate,
                doc=retest_doc(issue_ids=[*ISSUES, "B01-UI-010"]))
            self.assertEqual(result["case_ids"], LG)
            self.assertTrue(any("首测 run" in w for w in result["warnings"]))


class RetestIsHealthTests(unittest.TestCase):
    """isHealth 交接值即生效值（用户裁决 2026-11-28；源 run 02 不再被读）。"""

    def _prepare_with_02_false(self, tmp, is_health):
        src = golden_source(tmp)
        write_source_02(src, is_health=False)   # 源 02 恒记 false——交接值必须压过它
        output = write_project(Path(tmp) / "proj", build_ledger(src))
        run_root = output / "run-supp-B01-20261124-150000"
        write_manifest_root(run_root, retest_doc(is_health=is_health))
        return run_root, prepare(src, output=run_root)

    def test_handoff_true_wins_over_source_02(self):
        with tempfile.TemporaryDirectory() as tmp:
            run_root, result = self._prepare_with_02_false(tmp, True)
            self.assertIs(result["isHealth"], True)
            self.assertEqual(read_case(run_root / "02-test-cases.json")["testInput"]["isHealth"], True)
            self.assertFalse(any("继承源 run" in w for w in result["warnings"]))

    def test_handoff_false_recorded(self):
        with tempfile.TemporaryDirectory() as tmp:
            run_root, result = self._prepare_with_02_false(tmp, False)
            self.assertIs(result["isHealth"], False)
            self.assertEqual(read_case(run_root / "02-test-cases.json")["testInput"]["isHealth"], False)

    def test_absent_defaults_false_even_if_source_02_says_true(self):
        # 保留例：源 02 记 true、交接缺席 → 仍 false——证明生效值不再取源 run
        with tempfile.TemporaryDirectory() as tmp:
            src = golden_source(tmp)
            write_source_02(src, is_health=True)
            output = write_project(Path(tmp) / "proj", build_ledger(src))
            run_root = output / "run-supp-B01-20261124-150000"
            write_manifest_root(run_root, retest_doc())
            result = prepare(src, output=run_root)
            self.assertIs(result["isHealth"], False)
            self.assertEqual(read_case(run_root / "02-test-cases.json")["testInput"]["isHealth"], False)

    def test_nonbool_handoff_false_with_warning(self):
        with tempfile.TemporaryDirectory() as tmp:
            run_root, result = self._prepare_with_02_false(tmp, "yes")
            self.assertIs(result["isHealth"], False)
            self.assertTrue(any("isHealth 非布尔" in w for w in result["warnings"]))
            self.assertFalse(any("继承源 run" in w for w in result["warnings"]))


class RetestBindingTests(unittest.TestCase):
    """绑定：看现有绑定不看源 run 判定（重算 / 保留 / 剔除）与预检。"""

    def _setup(self, tmp, statuses=None, src_mutate=None, ledger_mutate=None):
        src = golden_source(tmp)
        if src_mutate is not None:
            src_mutate(src)
        ledger = build_ledger(src, statuses=statuses, mutate=ledger_mutate)
        output = write_project(Path(tmp) / "proj", ledger)
        run_root = output / "run-supp-B01-20261124-150000"
        write_manifest_root(run_root, retest_doc())
        return src, run_root

    def test_rebound_binding_shape(self):
        with tempfile.TemporaryDirectory() as tmp:
            src, run_root = self._setup(tmp)
            result = prepare(src, output=run_root)
            self.assertEqual(result["reboundCaseIds"], LG)
            self.assertEqual(result["keptBindingCaseIds"], [])
            case = read_case(run_root / "cases" / LG[0] / "case.json")
            self.assertNotIn("executionBinding", case)      # 可用绑定 = 无该键
            self.assertEqual(case["device_sn"], "127.0.0.1:5555")
            self.assertEqual(case["form"], "tablet")        # sourceTargetForms 交集优先
            self.assertEqual(case["carrier"], "emulator")
            self.assertEqual(case["carrierProfile"], "")
            self.assertEqual(case["deviceState"], EXPECTED_DEVICE_STATE)
            src_case = read_case(src / "cases" / LG[0] / "case.json")
            self.assertEqual(src_case["executionBinding"]["status"], "unavailable")  # 源件零触碰

    def test_usable_binding_kept_untouched(self):
        # sm-001 有 device_sn（可用绑定）且账本置 not_verified → 进半径且原绑定不动
        with tempfile.TemporaryDirectory() as tmp:
            src, run_root = self._setup(tmp, statuses={("B01-UI-001", "sm"): "not_verified"})
            result = prepare(src, output=run_root)
            self.assertEqual(result["keptBindingCaseIds"], [SM1])
            self.assertEqual(result["reboundCaseIds"], sorted(LG))
            src_case = read_case(src / "cases" / SM1 / "case.json")
            out_text = (run_root / "cases" / SM1 / "case.json").read_text(encoding="utf-8")
            self.assertEqual(out_text, normalized_dump(src_case))   # writer 归一化逐字节同
            self.assertIn('"device_sn": "127.0.0.1:5555"', out_text)

    def test_no_device_coverage_drops_cases(self):
        def strip_lg_devices(doc):
            doc["sn_registry"].pop("127.0.0.1:5555")   # tablet
            doc["sn_registry"].pop("127.0.0.1:5557")   # foldable → lg 无覆盖行
        with tempfile.TemporaryDirectory() as tmp:
            src, run_root = self._setup(tmp, statuses={("B01-UI-001", "sm"): "not_verified"},
                                        src_mutate=lambda s: edit_registry(s, strip_lg_devices))
            result = prepare(src, output=run_root)
            self.assertEqual(result["case_ids"], [SM1])           # sm 可用绑定存活
            self.assertEqual(result["droppedNoDeviceCaseIds"], sorted(LG))
            self.assertTrue(any("剔除" in w for w in result["warnings"]))
            # 点名被剔除用例 → 拒（不在半径内）
            out2 = run_root.parent / "run-supp-B01-20261124-150001"
            write_manifest_root(out2, retest_doc())
            with self.assertRaisesRegex(ValueError, "不在半径内"):
                prepare(src, output=out2, case_ids=[LG[0]])

    def test_registry_missing_or_invalid_hard_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            src, run_root = self._setup(tmp, src_mutate=lambda s: (s / "device-registry.json").unlink())
            with self.assertRaisesRegex(ValueError, "补录副本"):
                prepare(src, output=run_root)
            self.assertFalse((run_root / "02-test-cases.json").exists())
            src, run_root = self._setup(tmp, src_mutate=lambda s: edit_registry(s, lambda d: d.pop("sn_registry")))
            with self.assertRaisesRegex(ValueError, "缺少 sn_registry"):
                prepare(src, output=run_root)

    def test_missing_result_json_still_selected_unresolved(self):
        with tempfile.TemporaryDirectory() as tmp:
            src, run_root = self._setup(
                tmp, src_mutate=lambda s: (s / "cases" / LG[2] / "result.json").unlink())
            result = prepare(src, output=run_root)
            self.assertEqual(result["case_ids"], LG)       # 命中与源 run 判定解耦
            self.assertEqual(result["unresolved_case_ids"], [LG[2]])
            case = read_case(run_root / "cases" / LG[2] / "case.json")
            self.assertNotIn("executionBinding", case)      # 未定同样重算绑定

    def test_health_cases_never_in_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            src, run_root = self._setup(tmp)
            result = prepare(src, output=run_root)
            names = sorted(p.name for p in (run_root / "cases").iterdir())
            self.assertEqual(names, LG)                    # HEALTH-* 不进产物
            self.assertFalse(any(n.startswith("HEALTH-") for n in result["excluded_case_ids"]))


class RetestFinalizeTests(unittest.TestCase):
    """收尾与产物契约。"""

    def _setup(self, tmp, statuses=None, doc=None, src_mutate=None):
        src = golden_source(tmp)
        if src_mutate is not None:
            src_mutate(src)
        ledger = build_ledger(src, statuses=statuses)
        output = write_project(Path(tmp) / "proj", ledger)
        run_root = output / "run-supp-B01-20261124-150000"
        write_manifest_root(run_root, doc if doc is not None else retest_doc())
        return src, run_root

    def test_cli_issue_ids_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            src, run_root = self._setup(tmp)
            with self.assertRaisesRegex(ValueError, "不接受 --issue-ids"):
                prepare(src, issue_ids=["B01-UI-001"], output=run_root)
            self.assertFalse((run_root / "02-test-cases.json").exists())

    def test_case_ids_narrowing_and_outside_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            src, run_root = self._setup(tmp)
            result = prepare(src, output=run_root, case_ids=[LG[0], LG[2]])
            self.assertEqual(result["case_ids"], [LG[0], LG[2]])
            with self.assertRaisesRegex(ValueError, "不在半径内"):
                prepare(src, output=run_root, case_ids=[SM1])   # 半径外（sm 已结论）

    def test_regression_and_02_shape(self):
        with tempfile.TemporaryDirectory() as tmp:
            src, run_root = self._setup(tmp)
            result = prepare(src, output=run_root)
            reg = read_case(run_root / "regression.json")
            self.assertEqual(reg["schema"], "onemulti.regression/v1")
            self.assertEqual(reg["mode"], "retest")
            self.assertEqual(reg["sourceRun"], str(src.resolve()))
            self.assertEqual(reg["issueIds"], sorted(ISSUES))
            self.assertEqual(reg["caseIds"], LG)
            self.assertTrue(reg["manifest"])
            doc = read_case(run_root / "02-test-cases.json")
            self.assertEqual(doc["testInput"], {"source": "manifest", "issueIds": list(ISSUES),
                                               "isSupplementaryTest": True, "isHealth": False})
            self.assertEqual(len(doc["adaptTestCases"]), 5)
            self.assertEqual(doc["uxHealthTestCases"], [])

    def test_supplied_registry_wins_and_coverage_brought_in(self):
        def drop_tablet(doc):
            doc["sn_registry"].pop("127.0.0.1:5555")
        with tempfile.TemporaryDirectory() as tmp:
            src, run_root = self._setup(tmp, src_mutate=lambda s: (
                edit_registry(s, drop_tablet),
                (s / "coverage-requirements.json").write_text(
                    json.dumps(dict(rows=[])), encoding="utf-8")))
            supplied = json.loads((src / "device-registry.json").read_text(encoding="utf-8-sig"))
            supplied["sn_registry"]["10.1.1.99"] = "tablet"
            (run_root / "device-registry.json").write_text(
                json.dumps(supplied, ensure_ascii=False), encoding="utf-8")
            result = prepare(src, output=run_root)
            case = read_case(run_root / "cases" / LG[0] / "case.json")
            self.assertEqual(case["device_sn"], "10.1.1.99")    # 预创建根补录副本优先
            written = read_case(run_root / "device-registry.json")
            self.assertIn("10.1.1.99", written["sn_registry"])
            self.assertTrue((run_root / "coverage-requirements.json").is_file())

    def test_idempotent_rerun(self):
        with tempfile.TemporaryDirectory() as tmp:
            src, run_root = self._setup(tmp)
            first = prepare(src, output=run_root)
            second = prepare(src, output=run_root)
            self.assertEqual(first["case_ids"], second["case_ids"])
            self.assertEqual(first["excluded_case_ids"], second["excluded_case_ids"])
            self.assertEqual(first["unmappedChecks"], second["unmappedChecks"])

    def test_cli_supp_with_retest_manifest_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            src, run_root = self._setup(tmp)
            with self.assertRaisesRegex(ValueError, "形态不匹配"):
                prepare(src, output=run_root, supplement_breakpoints=["lg"])


class RetestGenerateTests(unittest.TestCase):
    """generate_cases 补测轮无源路（方案11 R2）：实例化整链 + R0/R3/R5/闸门 + 拒绝面。"""

    @staticmethod
    def run_generate(argv):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = generate_main(argv)
        return code, out.getvalue(), err.getvalue()

    @staticmethod
    def recipes_argv(output):
        return ["--phase", "case", "--decisions", str(RECIPES / "decisions.json"),
                "--route-map", str(RECIPES / "route-map.json"),
                "--devices", str(RECIPES / "devices.json"), "--sn", SN,
                "--bundle", "test.recipes", "--output", str(output), "--skip-check"]

    @staticmethod
    def supp_argv(output, devices=True, extra=()):
        """无源路 argv：不带 --decisions/--route-map（地址取自 manifest），范围由 issueIds 锁死。"""
        argv = ["--phase", "case", "--sn", SN, "--bundle", "test.recipes", "--skip-check"]
        if devices:
            argv += ["--devices", str(RECIPES / "devices.json")]
        return [*argv, "--output", str(output), *extra]

    @staticmethod
    def write_brother(output, name, cases):
        """合成兄弟 run（仅 02 adapt 用例清单——_history_overlap 只读该文件）。"""
        brother = output / name
        brother.mkdir(parents=True)
        (brother / "02-test-cases.json").write_text(
            json.dumps(dict(adaptTestCases=cases, uxHealthTestCases=[]), ensure_ascii=False),
            encoding="utf-8")

    def test_valid_retest_manifest_instantiates(self):
        # N1（R2）：无源实例化整链——范围 Issue 锁死 issueIds，02 四键 testInput，
        # 无 regression.json，用例全部落在范围内，stdout 摘要键齐全。
        with tempfile.TemporaryDirectory() as tmp:
            output = recipes_project(Path(tmp) / "proj")
            run_root = output / "run-supp-B01-20261124-150000"
            write_manifest_root(run_root, retest_doc(issue_ids=["B01-PKG-001", "B01-UI-001"]))
            code, stdout, err = self.run_generate(self.supp_argv(run_root))
            self.assertEqual(code, 0, err)
            self.assertFalse((run_root / "regression.json").exists())   # 无源路不写
            doc = read_case(run_root / "02-test-cases.json")
            self.assertEqual(doc["testInput"], {"source": "manifest",
                                                "issueIds": ["B01-PKG-001", "B01-UI-001"],
                                                "isSupplementaryTest": True, "isHealth": False})
            self.assertTrue(doc["adaptTestCases"])
            self.assertTrue(all(c["issueId"] in ("B01-PKG-001", "B01-UI-001")
                                for c in doc["adaptTestCases"]))
            summary = json.loads(stdout)
            self.assertEqual(summary["phase"], "case")
            self.assertTrue(summary["output"].endswith("run-supp-B01-20261124-150000"))
            self.assertEqual(summary["cases"], len(doc["adaptTestCases"]))
            self.assertFalse(summary["executed"])
            self.assertIs(summary["isHealth"], False)
            self.assertIs(summary["isSupplementaryTest"], True)
            self.assertEqual(summary["batchId"], "B01")
            self.assertEqual(summary["scopeIssueIds"], ["B01-PKG-001", "B01-UI-001"])
            self.assertEqual(summary["skippedNotModifiedIssueIds"], [])

    def test_scope_excludes_not_modified(self):
        # N2：范围剔 changeStatus=not_modified（stderr 提示 + 摘要记录）
        with tempfile.TemporaryDirectory() as tmp:
            output = recipes_project(Path(tmp) / "proj")
            run_root = output / "run-supp-B02-20261124-150000"
            write_manifest_root(run_root, retest_doc(issue_ids=["B02-UI-001", "B02-UI-003"]))
            code, stdout, err = self.run_generate(self.supp_argv(run_root))
            self.assertEqual(code, 0, err)
            self.assertIn("not_modified", err)
            self.assertIn("B02-UI-003", err)
            summary = json.loads(stdout)
            self.assertEqual(summary["batchId"], "B02")
            self.assertEqual(summary["scopeIssueIds"], ["B02-UI-001"])
            self.assertEqual(summary["skippedNotModifiedIssueIds"], ["B02-UI-003"])
            doc = read_case(run_root / "02-test-cases.json")
            self.assertTrue(doc["adaptTestCases"])
            self.assertEqual({c["issueId"] for c in doc["adaptTestCases"]}, {"B02-UI-001"})

    def test_cross_batch_issue_rejected(self):
        # N3：issueIds 越出根名批次段 → 报错零写入（补测轮按单批次进行）
        with tempfile.TemporaryDirectory() as tmp:
            output = recipes_project(Path(tmp) / "proj")
            run_root = output / "run-supp-B01-20261124-150000"
            write_manifest_root(run_root, retest_doc(issue_ids=["B01-UI-001", "B02-UI-001"]))
            code, stdout, err = self.run_generate(self.supp_argv(run_root))
            self.assertEqual(code, 1)
            self.assertIn("越出批次", err)
            self.assertIn("B02-UI-001", err)
            self.assertEqual(sorted(p.name for p in run_root.rglob("*")),
                             ["test-input.json", "workflow-input"])

    def test_all_not_modified_reports_nothing_to_retest(self):
        # N4（R3）：范围 Issue 全部 not_modified → 话术走 stdout、原因行走 stderr、exit 4
        with tempfile.TemporaryDirectory() as tmp:
            output = recipes_project(Path(tmp) / "proj")
            run_root = output / "run-supp-B02-20261124-150000"
            write_manifest_root(run_root, retest_doc(issue_ids=["B02-UI-003"]))
            code, stdout, err = self.run_generate(self.supp_argv(run_root))
            self.assertEqual(code, NOTHING_TO_RETEST_EXIT)
            self.assertEqual(stdout, NOTHING_TO_RETEST_MESSAGE + "\n")
            self.assertIn("not_modified", err)
            self.assertIn("B02-UI-003", err)
            self.assertEqual(sorted(p.name for p in run_root.rglob("*")),
                             ["test-input.json", "workflow-input"])

    def test_empty_issue_ids_reports_nothing_to_retest(self):
        # N5（R0）：空 issueIds → 无需补测，话术 + exit 4，零写入
        with tempfile.TemporaryDirectory() as tmp:
            output = recipes_project(Path(tmp) / "proj")
            run_root = output / "run-supp-B01-20261124-150000"
            write_manifest_root(run_root, retest_doc(issue_ids=[]))
            code, stdout, err = self.run_generate(self.supp_argv(run_root))
            self.assertEqual(code, NOTHING_TO_RETEST_EXIT)
            self.assertEqual(stdout, NOTHING_TO_RETEST_MESSAGE + "\n")
            self.assertIn("issueIds 为空列表", err)
            self.assertEqual(sorted(p.name for p in run_root.rglob("*")),
                             ["test-input.json", "workflow-input"])

    def test_brother_overlap_rejected_before_probe(self):
        # N6（R5）：兄弟 run 已含范围 Issue 用例 → 拒并指有源路；probe 不被调用（守卫在前）
        with tempfile.TemporaryDirectory() as tmp:
            output = recipes_project(Path(tmp) / "proj")
            self.write_brother(output, "run-B01-20261124-090000",
                               [dict(issueId="B01-UI-001", checkId="x", caseId="x-lg")])
            run_root = output / "run-supp-B01-20261124-150000"
            write_manifest_root(run_root, retest_doc(issue_ids=["B01-UI-001"]))
            with mock.patch("assets.hypium.generate_cases.probe") as probe_mock:
                code, stdout, err = self.run_generate(self.supp_argv(run_root, devices=False))
            self.assertEqual(code, 1)
            probe_mock.assert_not_called()
            self.assertIn("补测轮兄弟守卫拒绝启动", err)
            self.assertIn("run-B01-20261124-090000", err)
            self.assertIn("prepare_regression --run-dir", err)
            self.assertIn("--fresh-first-run", err)
            self.assertEqual(sorted(p.name for p in run_root.rglob("*")),
                             ["test-input.json", "workflow-input"])

    def test_brother_overlap_fresh_first_run_exempts(self):
        # N7：显式 --fresh-first-run 豁免（源 run 无法承接 / workflow 判定中断 run）→ 放行
        with tempfile.TemporaryDirectory() as tmp:
            output = recipes_project(Path(tmp) / "proj")
            self.write_brother(output, "run-B01-20261124-090000",
                               [dict(issueId="B01-UI-001", checkId="x", caseId="x-lg")])
            run_root = output / "run-supp-B01-20261124-150000"
            write_manifest_root(run_root, retest_doc(issue_ids=["B01-UI-001"]))
            code, stdout, err = self.run_generate(
                self.supp_argv(run_root, extra=["--fresh-first-run"]))
            self.assertEqual(code, 0, err)
            self.assertTrue((run_root / "02-test-cases.json").is_file())

    def test_brother_overlap_via_issue_ids_fanin(self):
        # N8（R5 扇入）：兄弟用例 issueId 不同、issueIds 含范围 Issue → 同样拒绝
        with tempfile.TemporaryDirectory() as tmp:
            output = recipes_project(Path(tmp) / "proj")
            self.write_brother(output, "run-B01-20261124-090000",
                               [dict(issueId="B01-UI-999", issueIds=["B01-UI-001"],
                                     checkId="x", caseId="x-lg")])
            run_root = output / "run-supp-B01-20261124-150000"
            write_manifest_root(run_root, retest_doc(issue_ids=["B01-UI-001"]))
            with mock.patch("assets.hypium.generate_cases.probe") as probe_mock:
                code, stdout, err = self.run_generate(self.supp_argv(run_root, devices=False))
            self.assertEqual(code, 1)
            probe_mock.assert_not_called()
            self.assertIn("补测轮兄弟守卫拒绝启动", err)
            self.assertIn("run-B01-20261124-090000", err)

    def test_naming_gate_rejects_wrong_form_roots(self):
        # N9：补测 manifest 配平台/复验/断点补测名根 → 期望第六形态报错，零写入
        with tempfile.TemporaryDirectory() as tmp:
            output = recipes_project(Path(tmp) / "proj")
            for name in ("run-B01-20261124-150000", "run-reval-B01-20261124-150000",
                         "run-supp-B01-lg-20261124-150000"):
                run_root = output / name
                write_manifest_root(run_root, retest_doc(issue_ids=["B01-UI-001"]))
                code, stdout, err = self.run_generate(self.supp_argv(run_root))
                self.assertEqual(code, 1, name)
                self.assertIn("run-supp-<批次>-<YYYYMMDD>-<HHMMSS>", err)
                self.assertEqual(sorted(p.name for p in run_root.rglob("*")),
                                 ["test-input.json", "workflow-input"])

    def test_cli_issue_ids_rejected(self):
        # N10：--issue-ids 同传 → 拒（一次一轮次，范围由绑定 issueIds 锁死）
        with tempfile.TemporaryDirectory() as tmp:
            output = recipes_project(Path(tmp) / "proj")
            run_root = output / "run-supp-B01-20261124-150000"
            write_manifest_root(run_root, retest_doc(issue_ids=["B01-UI-001"]))
            code, stdout, err = self.run_generate(
                self.supp_argv(run_root, extra=["--issue-ids", "B01-UI-001"]))
            self.assertEqual(code, 1)
            self.assertIn("一次一轮次", err)
            self.assertEqual(sorted(p.name for p in run_root.rglob("*")),
                             ["test-input.json", "workflow-input"])

    def test_precreated_registry_copy_guided_to_registry_flag(self):
        # N11：预创建根内 device-registry.json 不被读取 → 报错指引 --registry，零写入
        with tempfile.TemporaryDirectory() as tmp:
            output = recipes_project(Path(tmp) / "proj")
            run_root = output / "run-supp-B01-20261124-150000"
            write_manifest_root(run_root, retest_doc(issue_ids=["B01-UI-001"]))
            (run_root / "device-registry.json").write_text("{}", encoding="utf-8")
            code, stdout, err = self.run_generate(self.supp_argv(run_root))
            self.assertEqual(code, 1)
            self.assertIn("--registry", err)
            self.assertIn("device-registry.json", err)
            self.assertEqual(sorted(p.name for p in run_root.rglob("*")),
                             ["device-registry.json", "test-input.json", "workflow-input"])

    def test_multi_batch_segment_rejected(self):
        # N12：批次段 multi → 拒（补测轮按单批次进行，回写按批校验）
        with tempfile.TemporaryDirectory() as tmp:
            output = recipes_project(Path(tmp) / "proj")
            run_root = output / "run-supp-multi-20261124-150000"
            write_manifest_root(run_root, retest_doc(issue_ids=["B01-UI-001"]))
            code, stdout, err = self.run_generate(self.supp_argv(run_root))
            self.assertEqual(code, 1)
            self.assertIn("multi", err)
            self.assertIn("单批次", err)
            self.assertEqual(sorted(p.name for p in run_root.rglob("*")),
                             ["test-input.json", "workflow-input"])

    def test_in_memory_annotation_matches_disk_copy_and_ledger_untouched(self):
        # N14：内存标注生效（用例集与「标注副本落盘后走 issueIds manifest 路」逐三元组一致）
        # 且工程 decisions.json 字节不变、.onemulti/ 下无新增文件（run 根产物除外）。
        scope = ["B01-PKG-001", "B01-UI-001", "B01-UI-002"]
        with tempfile.TemporaryDirectory() as tmp:
            proj = Path(tmp) / "proj"
            output = recipes_project(proj)
            ledger_path = proj / ".onemulti" / "decisions.json"
            before_bytes = ledger_path.read_bytes()
            before_paths = {p for p in (proj / ".onemulti").rglob("*")}
            run_root = output / "run-supp-B01-20261124-150000"
            write_manifest_root(run_root, retest_doc(issue_ids=scope))
            code, stdout, err = self.run_generate(self.supp_argv(run_root))
            self.assertEqual(code, 0, err)
            self.assertEqual(ledger_path.read_bytes(), before_bytes)   # 现行账本字节不变
            new_paths = {p for p in (proj / ".onemulti").rglob("*")} - before_paths
            self.assertTrue(new_paths)
            self.assertTrue(all(p == run_root or run_root in p.parents for p in new_paths))
            supp_cases = read_case(run_root / "02-test-cases.json")["adaptTestCases"]

            def triples(cases):
                return sorted((c["issueId"], c["checkId"], c["verifyStates"][0].get("breakpoint"))
                              for c in cases)

            # 对照组：标注副本落盘后走 issueIds manifest 路（reval 形态）——首测正路
            annotated, _audit = annotate(
                json.loads(ledger_path.read_text(encoding="utf-8-sig")))
            (proj / ".onemulti" / "decisions.annotated.json").write_text(
                json.dumps(annotated, ensure_ascii=False), encoding="utf-8")
            reval_root = output / "run-reval-B01-20261124-160000"
            write_manifest_root(reval_root, dict(
                schema_version="onemulti.test-input/v1", issueIds=scope,
                decisions=".onemulti/decisions.annotated.json",
                routeMap=".onemulti/output/route-map.json"))
            code, stdout, err = self.run_generate(self.supp_argv(reval_root))
            self.assertEqual(code, 0, err)
            reval_cases = read_case(reval_root / "02-test-cases.json")["adaptTestCases"]
            self.assertEqual(triples(supp_cases), triples(reval_cases))
            self.assertTrue(any(bp for _, _, bp in triples(supp_cases)))  # 标注非空转

    def test_invalid_retest_manifest_rejects_startup(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = write_project(Path(tmp) / "proj", build_ledger(GOLDEN))
            run_root = output / "run-supp-B01-20261124-150000"
            write_manifest_root(run_root, retest_doc(issue_ids=["B01-UI-999"]))
            code, stdout, err = self.run_generate(self.recipes_argv(run_root))
            self.assertEqual(code, 1)
            self.assertIn("不正确，拒绝启动", err)
            self.assertIn("在 decisions 文件中找不到", err)

    def test_old_key_rejected_by_generate(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = write_project(Path(tmp) / "proj", build_ledger(GOLDEN))
            run_root = output / "run-supp-B01-20261124-150000"
            write_manifest_root(run_root, retest_doc(issue_ids=["B01-UI-001"], is_retest_key=True))
            code, stdout, err = self.run_generate(self.recipes_argv(run_root))
            self.assertEqual(code, 1)
            self.assertIn("已更名为 isSupplementaryTest", err)


if __name__ == "__main__":
    unittest.main()
