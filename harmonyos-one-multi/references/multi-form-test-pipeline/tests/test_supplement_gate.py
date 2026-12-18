# -*- coding: utf-8 -*-
"""v2.5.9 断点补测复用通道（supp 模式）端到端门测试。

覆盖工单（方案3）验收面：
- run 命名第五形态：SUPP_RE 形态/跨形态无歧义（无断点段=平台形态 batch=supp）、
  supp_name 排序去重、断点段字符规则、闸门被拒即教；
- test-input supplementBreakpoints 门：校验（空/坏字/重复）、一次一轮次互斥
  （issueIds/batchId/uxIssueIds）、isHealth 缺省 true 分歧（显式 false 合法、
  非布尔视为缺省并携警告）、decisions 地址解析；
- prepare supp 模式：黄金 fixture 半径（lg 5 原名复用、md/sm 排除、HEALTH 跳过）、
  绑定重算（deviceType 级 + sourceTargetForms 交集优先 + foldable 兜底）、
  注册表预检零写入报错、预创建根补录副本通道、声明断点无欠账报错附清单、
  --case-ids 收窄与越出半径中性提示、多状态用例整例不进、结果未定如实上报、
  manifest 同义键（同传一致/不一致报错）、CLI supp 不接受 --issue-ids、
  形态不匹配护栏（issueIds/batchId manifest）、幂等、main 命名闸门；
- generate_cases 历史预检（CLI 裸路硬兜）：兄弟 run 重叠拒绝零写入、
  --fresh-first-run 豁免、manifest 轮次声明豁免、supp manifest 硬拒。

黄金 fixture = 2026-11-24 11:22 首测实录 run-20261124-112200 的判定件副本
（Desktop 原件零触碰）：lg 5 例全 skip（无平板、executionBinding=unavailable、
sourceTargetForms=tablet）、md 2/sm 5 全 pass、HEALTH 5；源注册表 sn_registry
含 127.0.0.1:5555→tablet（breakpoint_form_scope tablet=md+lg）。13:50 平板上線后
全批重生成 → SN 入 hash 名字漂移 + 已判用例白跑——本通道即该实录的正解。
"""
import contextlib
import io
import json
import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from assets.hypium.generate_cases import main as generate_main
from assets.hypium.prepare_regression import main as prepare_main
from assets.hypium.prepare_regression import prepare
from assets.hypium.run_naming import classify, supp_name, validate_run_name
from assets.hypium.test_input import load_test_input, load_ux_test_input

ROOT = Path(__file__).resolve().parents[1]
GOLDEN = ROOT / "tests" / "fixtures" / "supp-golden" / "run-20261124-112200"
RECIPES = ROOT / "tests" / "fixtures" / "recipes"
SN = "recipes-xt2-fixture"

LG = sorted(["ADAPT-B01-UI-001-lg-196e00b9b78f", "ADAPT-B01-UI-002-lg-f2d8a666a7bd",
             "ADAPT-B01-UI-003-lg-0e1b500fa76c", "ADAPT-B01-UI-004-lg-e3e9d6a5674c",
             "ADAPT-B01-UI-005-lg-488db432b16d"])
EXPECTED_DEVICE_STATE = {"breakpoint": "lg", "orientation": "landscape",
                         "basis": "supp-registry-refresh", "verification": "candidate"}


def golden_source(tmp):
    """黄金 fixture 拷入临时目录（共享原件零触碰），返回源 run 路径。"""
    dest = Path(tmp) / "run-20261124-112200"
    shutil.copytree(GOLDEN, dest)
    return dest


def write_project(root, issue_ids=("I1",), batch="B01"):
    """搭 <root>/.onemulti/output 布局（manifest 地址按工程根解析）。"""
    (root / ".onemulti" / "output").mkdir(parents=True)
    (root / ".onemulti" / "decisions.breakpoint.json").write_text(json.dumps(
        dict(issues=[dict(issueId=i, batchId=batch, requirements=[]) for i in issue_ids]),
        ensure_ascii=False), encoding="utf-8")
    (root / ".onemulti" / "output" / "route-map.json").write_text("{}", encoding="utf-8")
    return root / ".onemulti" / "output"


def write_manifest_root(output, doc):
    """预创建仅含 workflow-input/test-input.json 的 run 根（doc 为完整 manifest）。"""
    (output / "workflow-input").mkdir(parents=True, exist_ok=True)
    (output / "workflow-input" / "test-input.json").write_text(
        json.dumps(doc, ensure_ascii=False), encoding="utf-8")


def supp_manifest_doc(bps, is_health="unset"):
    doc = dict(schema_version="onemulti.test-input/v1", supplementBreakpoints=list(bps),
               decisions=".onemulti/decisions.breakpoint.json",
               routeMap=".onemulti/output/route-map.json")
    if is_health != "unset":
        doc["isHealth"] = is_health
    return doc


def edit_registry(source, mutate):
    """读取/改写源 run 注册表（测试夹具变异用）。"""
    path = source / "device-registry.json"
    doc = json.loads(path.read_text(encoding="utf-8-sig"))
    mutate(doc)
    path.write_text(json.dumps(doc, ensure_ascii=False), encoding="utf-8")


def write_extra_case(source, name, verify_states, verdict="skip"):
    """追加合成用例（多状态半径语义测试用）。"""
    folder = source / "cases" / name
    folder.mkdir(parents=True)
    (folder / "case.json").write_text(json.dumps(dict(
        caseId=name, category="adapt", issueId="B01-UI-009",
        sourceTargetForms=["tablet"], verifyStates=verify_states), ensure_ascii=False),
        encoding="utf-8")
    (folder / "result.json").write_text(json.dumps(dict(
        results=[dict(item_id="x", verdict=verdict)])), encoding="utf-8")


def read_case(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))


class SuppNamingTests(unittest.TestCase):
    """第五形态：SUPP_RE / supp_name / 闸门。"""

    def test_supp_name_pattern_sorted_dedup(self):
        self.assertRegex(supp_name("B01", ["lg"]), r"^run-supp-B01-lg-\d{8}-\d{6}$")
        self.assertRegex(supp_name("B01", ["xl", "lg", "lg"]), r"^run-supp-B01-lg-xl-\d{8}-\d{6}$")

    def test_supp_name_rejects_invalid_breakpoint(self):
        with self.assertRaisesRegex(ValueError, "断点段须为字母数字"):
            supp_name("B01", ["l-g"])
        with self.assertRaisesRegex(ValueError, "断点段须为字母数字"):
            supp_name("B01", [])

    def test_classify_forms_and_cross_form_no_ambiguity(self):
        self.assertEqual(classify("run-supp-B01-lg-20261124-150000"), "supp")
        self.assertEqual(classify("run-supp-B01-lg-xl-20261124-150000"), "supp")
        # 无断点段 = 平台形态（supp 为合法批次段；时间戳收尾使解析唯一）
        self.assertEqual(classify("run-supp-20261124-150000"), "platform")
        # 批次后直接时间戳（无断点段）= 补测轮第六形态（v2.5.13；与断点补测同前缀、段数区分）
        self.assertEqual(classify("run-supp-B01-20261124-150000"), "retest")

    def test_gate_supp_form(self):
        self.assertIsNone(validate_run_name("run-supp-B01-lg-20261124-150000", "supp"))
        err = validate_run_name("run-reval-B01-20261124-150000", "supp")
        self.assertIn("run-supp-<批次>-<断点段>-<YYYYMMDD>-<HHMMSS>", err)
        self.assertIn("run-supp-B01-lg-20261124-150000", err)
        # supp 名在 reval 通道同样被拒（通道锁定）
        self.assertIsNotNone(validate_run_name("run-supp-B01-lg-20261124-150000", "reval"))


class SuppManifestTests(unittest.TestCase):
    """test-input supplementBreakpoints 门。"""

    def _load(self, doc):
        with tempfile.TemporaryDirectory() as tmp:
            output = write_project(Path(tmp) / "proj")
            run_root = output / "run-supp-B01-lg-20261124-150000"
            write_manifest_root(run_root, doc)
            return load_test_input(run_root)

    def test_valid_manifest_defaults(self):
        manifest, reason = self._load(supp_manifest_doc(["lg"]))
        self.assertIsNone(reason)
        self.assertEqual(manifest["supplementBreakpoints"], ["lg"])
        self.assertIs(manifest["isHealth"], True)   # v2.5.9 分歧：缺省 true
        self.assertNotIn("isHealthWarning", manifest)
        self.assertEqual(manifest["decisions"].name, "decisions.breakpoint.json")

    def test_breakpoints_sorted(self):
        manifest, _ = self._load(supp_manifest_doc(["xl", "lg"]))
        self.assertEqual(manifest["supplementBreakpoints"], ["lg", "xl"])

    def test_ishealth_explicit_false_and_nonbool(self):
        manifest, _ = self._load(supp_manifest_doc(["lg"], is_health=False))
        self.assertIs(manifest["isHealth"], False)
        self.assertEqual(manifest["warnings"] if "warnings" in manifest else None, None)
        manifest, _ = self._load(supp_manifest_doc(["lg"], is_health="yes"))
        self.assertIs(manifest["isHealth"], True)
        self.assertIn("isHealth 非布尔", manifest["isHealthWarning"])

    def test_invalid_breakpoints_rejected(self):
        manifest, reason = self._load(supp_manifest_doc([]))
        self.assertIsNone(manifest)
        self.assertIn("supplementBreakpoints 缺失、为空", reason)
        manifest, reason = self._load(supp_manifest_doc(["l-g"]))
        self.assertIsNone(manifest)
        self.assertIn("断点段须为字母数字", reason)
        manifest, reason = self._load(supp_manifest_doc(["lg", "lg"]))
        self.assertIsNone(manifest)
        self.assertIn("不得重复", reason)

    def test_once_per_round_conflicts(self):
        doc = supp_manifest_doc(["lg"])
        doc["issueIds"] = ["B01-UI-001"]
        manifest, reason = self._load(doc)
        self.assertIsNone(manifest)
        self.assertIn("不得同时携带 supplementBreakpoints 与 issueIds", reason)
        doc = supp_manifest_doc(["lg"])
        doc["batchId"] = "B01"
        manifest, reason = self._load(doc)
        self.assertIsNone(manifest)
        self.assertIn("batchId", reason)
        with tempfile.TemporaryDirectory() as tmp:
            output = write_project(Path(tmp) / "proj")
            run_root = output / "run-uxr-B01-20261124-150000"
            write_manifest_root(run_root, dict(
                schema_version="onemulti.test-input/v1", uxIssueIds=["B01-UX-001"],
                decisions=".onemulti/decisions.breakpoint.json",
                routeMap=".onemulti/output/route-map.json",
                supplementBreakpoints=["lg"]))
            manifest, reason = load_ux_test_input(run_root)
            self.assertIsNone(manifest)
            self.assertIn("UX 复验输入不得携带 supplementBreakpoints", reason)

    def test_decisions_address_resolution(self):
        doc = supp_manifest_doc(["lg"])
        doc["decisions"] = ".onemulti/missing.json"
        manifest, reason = self._load(doc)
        self.assertIsNone(manifest)
        self.assertIn("地址按工程根解析失败", reason)


class SuppPrepareTests(unittest.TestCase):
    """prepare_regression supp 模式（黄金 fixture 端到端）。"""

    def test_golden_cli_lg_radius_rebind_and_reuse(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = golden_source(tmp)
            out = Path(tmp) / "run-supp-B01-lg-20261124-150000"
            result = prepare(src, output=out, supplement_breakpoints=["lg"])
            self.assertEqual(result["mode"], "supplement")
            self.assertEqual(result["case_ids"], LG)          # lg 5 原名复用
            # excluded = 声明断点池内未进半径者（lg 全在半径 → 空）；md/sm 断点未声明，
            # 不属本补测轮（非「排除」）——不在 case_ids 即不在场，语义由断点声明解释。
            self.assertEqual(result["excluded_case_ids"], [])
            self.assertEqual(result["unresolved_case_ids"], [])
            self.assertIs(result["isHealth"], True)            # CLI 缺省 true
            self.assertTrue(result["registryCopied"])
            self.assertEqual(sorted(p.name for p in (out / "cases").iterdir()), LG)
            for name in LG:
                case = read_case(out / "cases" / name / "case.json")
                self.assertEqual(case["caseId"], name)        # caseId 不重算
                self.assertNotIn("executionBinding", case)     # 可用绑定 = 无该键
                self.assertEqual(case["device_sn"], "127.0.0.1:5555")  # tablet 行（交集优先）
                self.assertEqual(case["form"], "tablet")
                self.assertEqual(case["carrier"], "emulator")
                self.assertEqual(case["carrierProfile"], "")
                self.assertEqual(case["deviceState"], EXPECTED_DEVICE_STATE)
            # 源件零触碰：源 lg 用例仍是无设备快照
            src_case = read_case(src / "cases" / LG[0] / "case.json")
            self.assertEqual(src_case["executionBinding"]["status"], "unavailable")
            # 02 溯源 + regression 形态
            doc = read_case(out / "02-test-cases.json")
            self.assertEqual(doc["testInput"], {"source": "cli",
                                               "supplementBreakpoints": ["lg"], "isHealth": True})
            self.assertEqual(len(doc["adaptTestCases"]), 5)
            self.assertEqual(doc["uxHealthTestCases"], [])
            reg = read_case(out / "regression.json")
            self.assertEqual(reg["mode"], "supplement")
            self.assertEqual(reg["supplementBreakpoints"], ["lg"])
            self.assertEqual(reg["caseIds"], LG)
            self.assertTrue((out / "device-registry.json").is_file())

    def test_golden_fallback_foldable_when_tablet_absent(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = golden_source(tmp)
            edit_registry(src, lambda doc: doc["sn_registry"].pop("127.0.0.1:5555"))
            out = Path(tmp) / "run-supp-B01-lg-20261124-150001"
            result = prepare(src, output=out, supplement_breakpoints=["lg"])
            case = read_case(out / "cases" / LG[0] / "case.json")
            # sourceTargetForms 交集空 → 退回任意覆盖行（foldable 覆盖 lg）
            self.assertEqual(case["device_sn"], "127.0.0.1:5557")
            self.assertEqual(case["form"], "foldable")

    def test_registry_precheck_fails_zero_writes(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = golden_source(tmp)
            def strip_lg_devices(doc):
                doc["sn_registry"].pop("127.0.0.1:5555")   # tablet
                doc["sn_registry"].pop("127.0.0.1:5557")   # foldable → lg 无覆盖行
            edit_registry(src, strip_lg_devices)
            out = Path(tmp) / "run-supp-B01-lg-20261124-150002"
            with self.assertRaisesRegex(ValueError, "无授权设备行"):
                prepare(src, output=out, supplement_breakpoints=["lg"])
            self.assertFalse(out.exists())   # 零写入

    def test_registry_missing_hard_error_with_guidance(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = golden_source(tmp)
            (src / "device-registry.json").unlink()
            out = Path(tmp) / "run-supp-B01-lg-20261124-150003"
            with self.assertRaisesRegex(ValueError, "补录副本"):
                prepare(src, output=out, supplement_breakpoints=["lg"])
            self.assertFalse(out.exists())

    def test_supplied_registry_in_preroot_wins(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = golden_source(tmp)
            edit_registry(src, lambda doc: doc["sn_registry"].pop("127.0.0.1:5555"))
            proj = Path(tmp) / "proj"
            output = write_project(proj)
            run_root = output / "run-supp-B01-lg-20261124-150000"
            write_manifest_root(run_root, supp_manifest_doc(["lg"]))
            # 预创建根补录副本：新平板 SN 行（源 run 副本不含）
            supplied = json.loads((src / "device-registry.json").read_text(encoding="utf-8-sig"))
            supplied["sn_registry"]["10.1.1.99"] = "tablet"
            (run_root / "device-registry.json").write_text(
                json.dumps(supplied, ensure_ascii=False), encoding="utf-8")
            result = prepare(src, output=run_root)
            self.assertEqual(result["case_ids"], LG)
            case = read_case(run_root / "cases" / LG[0] / "case.json")
            self.assertEqual(case["device_sn"], "10.1.1.99")   # 补录副本优先
            self.assertEqual(case["form"], "tablet")
            # 回写保留补录副本（非源 run 旧副本）
            written = read_case(run_root / "device-registry.json")
            self.assertIn("10.1.1.99", written["sn_registry"])

    def test_declared_breakpoint_without_debt_errors_with_listing(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = golden_source(tmp)
            out = Path(tmp) / "run-supp-B01-sm-20261124-150000"
            with self.assertRaisesRegex(ValueError, "没有 skip/结果未定用例") as ctx:
                prepare(src, output=out, supplement_breakpoints=["sm"])
            for name in ("ADAPT-B01-UI-001-sm-b9fb0cc27232", "ADAPT-B01-UI-002-sm-c12d49264eae"):
                self.assertIn(name, str(ctx.exception))   # 附源 run 该断点用例清单
            self.assertIn("pass", str(ctx.exception))
            self.assertFalse(out.exists())

    def test_case_ids_narrowing_with_neutral_hint(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = golden_source(tmp)
            passed = LG[0]
            result_path = src / "cases" / passed / "result.json"
            doc = read_case(result_path)
            doc["results"][0]["verdict"] = "pass"   # 一例 lg 已判 pass → 出半径
            result_path.write_text(json.dumps(doc, ensure_ascii=False), encoding="utf-8")
            out = Path(tmp) / "run-supp-B01-lg-20261124-150000"
            err = io.StringIO()
            with contextlib.redirect_stderr(err):
                result = prepare(src, output=out, supplement_breakpoints=["lg"],
                                 case_ids=[passed, LG[1]])
            self.assertEqual(result["case_ids"], [passed, LG[1]])   # 定向复测选中
            self.assertIn("skip/结果未定之外", err.getvalue())       # 中性提示不阻断
            self.assertEqual(result["excluded_case_ids"], sorted(LG[2:]))
            case = read_case(out / "cases" / passed / "case.json")
            self.assertNotIn("executionBinding", case)   # 越半径选中同样重算绑定

    def test_case_ids_outside_declared_pool_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = golden_source(tmp)
            out = Path(tmp) / "run-supp-B01-lg-20261124-150000"
            with self.assertRaisesRegex(ValueError, "断点不在声明集合内"):
                prepare(src, output=out, supplement_breakpoints=["lg"],
                        case_ids=["ADAPT-B01-UI-001-sm-b9fb0cc27232"])
            with self.assertRaisesRegex(ValueError, "断点不在声明集合内"):
                prepare(src, output=out, supplement_breakpoints=["lg"],
                        case_ids=["ADAPT-B01-UI-009-none-0000000000000000"])
            self.assertFalse(out.exists())

    def test_multi_state_case_not_selected(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = golden_source(tmp)
            write_extra_case(src, "ADAPT-B01-UI-009-lgsm-aaaaaaaaaaaaaaaa",
                             [dict(breakpoint="lg", orientation="landscape"),
                              dict(breakpoint="sm", orientation="portrait")])
            out = Path(tmp) / "run-supp-B01-lg-20261124-150000"
            result = prepare(src, output=out, supplement_breakpoints=["lg"])
            # 多状态用例部分命中即整例不进（执行会连带跑未声明断点）
            self.assertNotIn("ADAPT-B01-UI-009-lgsm-aaaaaaaaaaaaaaaa", result["case_ids"])
            self.assertNotIn("ADAPT-B01-UI-009-lgsm-aaaaaaaaaaaaaaaa",
                             result["excluded_case_ids"])
            self.assertEqual(result["case_ids"], LG)

    def test_unresolved_selected_and_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = golden_source(tmp)
            (src / "cases" / LG[2] / "result.json").unlink()   # 结果未定
            out = Path(tmp) / "run-supp-B01-lg-20261124-150000"
            result = prepare(src, output=out, supplement_breakpoints=["lg"])
            self.assertEqual(result["case_ids"], LG)          # 未定随半径进
            self.assertEqual(result["unresolved_case_ids"], [LG[2]])
            case = read_case(out / "cases" / LG[2] / "case.json")
            self.assertNotIn("executionBinding", case)         # 未定同样重算绑定

    def test_cli_supp_rejects_issue_ids(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = golden_source(tmp)
            out = Path(tmp) / "run-supp-B01-lg-20261124-150000"
            with self.assertRaisesRegex(ValueError, "不接受 --issue-ids"):
                prepare(src, issue_ids=["B01-UI-001"], output=out,
                        supplement_breakpoints=["lg"])
            self.assertFalse(out.exists())

    def test_manifest_supp_round_trip(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = golden_source(tmp)
            proj = Path(tmp) / "proj"
            output = write_project(proj)
            run_root = output / "run-supp-B01-lg-20261124-150000"
            write_manifest_root(run_root, supp_manifest_doc(["lg"]))
            result = prepare(src, output=run_root)
            self.assertTrue(result["manifest"])
            doc = read_case(run_root / "02-test-cases.json")
            self.assertEqual(doc["testInput"], {"source": "manifest",
                                                "supplementBreakpoints": ["lg"],
                                                "isHealth": True})
            reg = read_case(run_root / "regression.json")
            self.assertTrue(reg["manifest"])

    def test_manifest_and_cli_breakpoints_must_match(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = golden_source(tmp)
            proj = Path(tmp) / "proj"
            output = write_project(proj)
            run_root = output / "run-supp-B01-lg-20261124-150000"
            write_manifest_root(run_root, supp_manifest_doc(["lg"]))
            with self.assertRaisesRegex(ValueError, "不一致"):
                prepare(src, output=run_root, supplement_breakpoints=["md"])

    def test_manifest_ishealth_false_records_warning(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = golden_source(tmp)
            proj = Path(tmp) / "proj"
            output = write_project(proj)
            run_root = output / "run-supp-B01-lg-20261124-150000"
            write_manifest_root(run_root, supp_manifest_doc(["lg"], is_health=False))
            result = prepare(src, output=run_root)
            self.assertIs(result["isHealth"], False)
            self.assertTrue(any("isHealth=false" in w for w in result["warnings"]))

    def test_cli_supp_with_foreign_manifest_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = golden_source(tmp)
            proj = Path(tmp) / "proj"
            output = write_project(proj, issue_ids=("B01-UI-001",))
            run_root = output / "run-supp-B01-lg-20261124-150000"
            write_manifest_root(run_root, dict(
                schema_version="onemulti.test-input/v1", issueIds=["B01-UI-001"],
                decisions=".onemulti/decisions.breakpoint.json",
                routeMap=".onemulti/output/route-map.json"))
            with self.assertRaisesRegex(ValueError, "形态不匹配"):
                prepare(src, output=run_root, supplement_breakpoints=["lg"])

    def test_platform_manifest_clean_guard(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = golden_source(tmp)
            proj = Path(tmp) / "proj"
            output = write_project(proj)
            run_root = output / "run-reval-B01-20261124-150000"
            write_manifest_root(run_root, dict(
                schema_version="onemulti.test-input/v1", batchId="B01",
                decisions=".onemulti/decisions.breakpoint.json",
                routeMap=".onemulti/output/route-map.json"))
            with self.assertRaisesRegex(ValueError, "绑定输入形态不匹配"):
                prepare(src, output=run_root)   # 此前 KeyError 崩栈

    def test_idempotent_selection(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = golden_source(tmp)
            first = prepare(src, output=Path(tmp) / "run-supp-B01-lg-20261124-150000",
                            supplement_breakpoints=["lg"])
            second = prepare(src, output=Path(tmp) / "run-supp-B01-lg-20261124-160000",
                             supplement_breakpoints=["lg"])
            self.assertEqual(first["case_ids"], second["case_ids"])
            self.assertEqual(first["excluded_case_ids"], second["excluded_case_ids"])


class SuppMainTests(unittest.TestCase):
    """prepare_regression main：CLI 参数、命名闸门、默认名。"""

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

    def test_default_name_supplements_batch_from_source(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = golden_source(tmp)
            code, out, err = self.run_main(["--run-dir", str(src),
                                            "--supplement-breakpoints", "lg"])
            self.assertEqual(code, 0)
            result = json.loads(out)
            self.assertEqual(result["mode"], "supplement")
            self.assertRegex(Path(result["output"]).name, r"^run-supp-B01-lg-\d{8}-\d{6}$")
            self.assertIn("isHealth=True", err)

    def test_gate_rejects_non_supp_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = golden_source(tmp)
            out = Path(tmp) / "run-reval-B01-20261124-150000"
            code, stdout, err = self.run_main(["--run-dir", str(src),
                                              "--supplement-breakpoints", "lg",
                                              "--output", str(out)])
            self.assertEqual(code, 1)
            self.assertIn("run-supp-<批次>-<断点段>-<YYYYMMDD>-<HHMMSS>", err)
            self.assertFalse(out.exists())

    def test_gate_accepts_supp_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = golden_source(tmp)
            out = Path(tmp) / "run-supp-B01-lg-20261124-150000"
            code, stdout, err = self.run_main(["--run-dir", str(src),
                                              "--supplement-breakpoints", "lg",
                                              "--output", str(out)])
            self.assertEqual(code, 0)
            self.assertTrue((out / "02-test-cases.json").is_file())

    def test_gate_detects_manifest_only_supp_output(self):
        # v2.5.9 闸门形态从实际轮次推导（不只看 CLI）：manifest-only supp 是 prepare
        # 层支持的正路，正名 run-supp-* 根不得被当 reval 误拒
        with tempfile.TemporaryDirectory() as tmp:
            src = golden_source(tmp)
            proj = Path(tmp) / "proj"
            output = write_project(proj)
            out = output / "run-supp-B01-lg-20261124-150000"
            write_manifest_root(out, supp_manifest_doc(["lg"]))
            code, stdout, err = self.run_main(["--run-dir", str(src), "--output", str(out)])
            self.assertEqual(code, 0)
            doc = read_case(out / "02-test-cases.json")
            self.assertEqual(doc["testInput"]["source"], "manifest")
            self.assertEqual(doc["testInput"]["supplementBreakpoints"], ["lg"])
            self.assertTrue(read_case(out / "regression.json")["manifest"])

    def test_gate_rejects_reval_named_root_with_supp_manifest(self):
        # 反向兜底：reval 名根混 supp manifest —— 闸门按第五形态认领后拒绝，零写入
        with tempfile.TemporaryDirectory() as tmp:
            src = golden_source(tmp)
            proj = Path(tmp) / "proj"
            output = write_project(proj)
            out = output / "run-reval-B01-20261124-150000"
            write_manifest_root(out, supp_manifest_doc(["lg"]))
            code, stdout, err = self.run_main(["--run-dir", str(src), "--output", str(out)])
            self.assertEqual(code, 1)
            self.assertIn("run-supp-<批次>-<断点段>-<YYYYMMDD>-<HHMMSS>", err)
            self.assertEqual(sorted(p.name for p in out.rglob("*")),
                             ["test-input.json", "workflow-input"])

    def test_cli_rejects_invalid_breakpoint_before_gate(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = golden_source(tmp)
            code, stdout, err = self.run_main(["--run-dir", str(src),
                                              "--supplement-breakpoints", "l-g"])
            self.assertEqual(code, 1)
            self.assertIn("断点段须为字母数字", err)


class GenerateHistoryTests(unittest.TestCase):
    """generate_cases v2.5.9 历史预检（CLI 裸路硬兜）与 supp manifest 硬拒。"""

    @staticmethod
    def run_generate(argv):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = generate_main(argv)
        return code, out.getvalue(), err.getvalue()

    @staticmethod
    def recipes_argv(output, extra=()):
        return ["--phase", "case", "--decisions", str(RECIPES / "decisions.json"),
                "--route-map", str(RECIPES / "route-map.json"),
                "--devices", str(RECIPES / "devices.json"), "--sn", SN,
                "--bundle", "test.recipes", "--output", str(output), "--skip-check",
                *extra]

    @staticmethod
    def _sibling_with_history(parent, name="run-20261124-112200", issue="B01-UI-001"):
        sib = parent / name
        sib.mkdir(parents=True)
        (sib / "02-test-cases.json").write_text(json.dumps(
            dict(adaptTestCases=[dict(issueId=issue)]), ensure_ascii=False), encoding="utf-8")
        return sib

    def test_history_overlap_blocks_cli_zero_writes(self):
        with tempfile.TemporaryDirectory() as tmp:
            self._sibling_with_history(Path(tmp))
            output = Path(tmp) / "run-20261124-093001"
            code, stdout, err = self.run_generate(self.recipes_argv(output))
            self.assertEqual(code, 1)
            self.assertIn("历史预检拒绝启动", err)
            self.assertIn("B01-UI-001", err)
            self.assertIn("prepare_regression --supplement-breakpoints", err)
            self.assertIn("--fresh-first-run", err)
            self.assertFalse(output.exists())   # 零写入

    def test_fresh_first_run_exempts(self):
        with tempfile.TemporaryDirectory() as tmp:
            self._sibling_with_history(Path(tmp))
            output = Path(tmp) / "run-20261124-093001"
            code, stdout, err = self.run_generate(self.recipes_argv(output, ["--fresh-first-run"]))
            self.assertEqual(code, 0)
            self.assertTrue((output / "02-test-cases.json").is_file())

    def test_no_overlap_passes(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "run-20261124-093001"
            code, stdout, err = self.run_generate(self.recipes_argv(output))
            self.assertEqual(code, 0)
            self.assertTrue((output / "02-test-cases.json").is_file())

    def test_manifest_round_exempt_from_history_check(self):
        # 轮次声明路（issueIds manifest）不做历史预检——同 Issue 复验半径重验是合法轮次
        with tempfile.TemporaryDirectory() as tmp:
            proj = Path(tmp) / "proj"
            output = proj / ".onemulti" / "output"
            output.mkdir(parents=True)
            (proj / "decisions").mkdir()
            shutil.copy2(RECIPES / "decisions.json", proj / "decisions" / "decisions.json")
            (proj / "route-map").mkdir()
            shutil.copy2(RECIPES / "route-map.json", proj / "route-map" / "route-map.json")
            run_root = output / "run-reval-B01-20261124-150000"
            write_manifest_root(run_root, dict(
                schema_version="onemulti.test-input/v1", issueIds=["B01-UI-001"],
                decisions="decisions/decisions.json", routeMap="route-map/route-map.json"))
            self._sibling_with_history(output)   # 若误走 CLI 预检必拦的兄弟历史
            code, stdout, err = self.run_generate(
                ["--phase", "case", "--devices", str(RECIPES / "devices.json"), "--sn", SN,
                 "--bundle", "test.recipes", "--output", str(run_root), "--skip-check"])
            self.assertEqual(code, 0)
            self.assertTrue((run_root / "02-test-cases.json").is_file())

    def test_supp_manifest_hard_rejected_by_generate(self):
        with tempfile.TemporaryDirectory() as tmp:
            proj = Path(tmp) / "proj"
            output = write_project(proj)
            run_root = output / "run-supp-B01-lg-20261124-150000"
            write_manifest_root(run_root, supp_manifest_doc(["lg"]))
            code, stdout, err = self.run_generate(
                ["--phase", "case", "--decisions", str(RECIPES / "decisions.json"),
                 "--route-map", str(RECIPES / "route-map.json"),
                 "--devices", str(RECIPES / "devices.json"), "--sn", SN,
                 "--bundle", "test.recipes", "--output", str(run_root), "--skip-check"])
            self.assertEqual(code, 1)
            self.assertIn("不在补测轮出现", err)
            self.assertIn("prepare_regression --supplement-breakpoints", err)


if __name__ == "__main__":
    unittest.main()
