import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location("prepare_regression", Path(__file__).parents[1] / "assets/hypium/prepare_regression.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


def write_case(source, name, definition, verdicts=None):
    """写一个源 run 用例；verdicts=None 时 result.json 为无效 JSON（结果未定夹具）。"""
    folder = source / "cases" / name
    folder.mkdir(parents=True)
    (folder / "case.json").write_text(json.dumps(definition))
    (folder / "captures.json").write_text("old-captures")
    if verdicts is None:
        (folder / "result.json").write_text("old-result")
    else:
        (folder / "result.json").write_text(json.dumps(dict(
            case_id=name, judgment_status="completed",
            results=[dict(item_id="x", verdict=verdict) for verdict in verdicts])))


def write_project(root, issue_ids=("I1", "I2")):
    """搭 <root>/.onemulti/output 布局；manifest 校验按 run 位于工程 .onemulti/output/ 下解析。"""
    (root / ".onemulti" / "output").mkdir(parents=True)
    (root / ".onemulti" / "decisions.breakpoint.json").write_text(json.dumps(
        dict(issues=[dict(issueId=issue_id, requirements=[]) for issue_id in issue_ids])))
    (root / ".onemulti" / "output" / "route-map.json").write_text("{}")
    return root / ".onemulti" / "output"


def write_manifest_root(output, issue_ids, is_health="unset"):
    """预创建仅含 workflow-input/test-input.json 的 run 根。"""
    (output / "workflow-input").mkdir(parents=True, exist_ok=True)
    manifest = dict(schema_version="onemulti.test-input/v1", issueIds=list(issue_ids),
                    decisions=".onemulti/decisions.breakpoint.json",
                    routeMap=".onemulti/output/route-map.json")
    if is_health != "unset":
        manifest["isHealth"] = is_health
    (output / "workflow-input" / "test-input.json").write_text(json.dumps(manifest))


class RegressionTests(unittest.TestCase):
    def test_selected_cases_clean_output_and_original_preserved(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "run-original"
            write_case(source, "A", dict(issueId="I1"), ["fail"])
            write_case(source, "B", dict(issueIds=["I1", "I2"]), ["fail", "pass"])
            write_case(source, "C", dict(issueId="I3"), ["pass"])
            write_case(source, "D", dict(issueId="I1"), ["pass"])
            write_case(source, "HEALTH-X", dict(issueId="I1"))
            (source / "scripts").mkdir()
            (source / "scripts/collect.py").write_text("# actual successful command")
            result = module.prepare(source, ["I1"])
            output = Path(result["output"])
            # v2.5.7 复验半径：I1 含 fail（A/B）→ 其全部用例进半径（D 此前 pass，仍须修复后重验）
            self.assertEqual(result["case_ids"], ["A", "B", "D"])
            self.assertEqual(result["excluded_case_ids"], [])
            self.assertEqual(result["unresolved_case_ids"], [])
            self.assertFalse(result["manifest"])
            self.assertIsNone(result["isHealth"])
            self.assertEqual(sorted(p.name for p in (output / "cases").iterdir()), ["A", "B", "D"])
            self.assertFalse(list(output.rglob("result.json")))
            self.assertFalse(list(output.rglob("captures.json")))
            self.assertTrue((output / "scripts/collect.py").exists())
            self.assertEqual(json.loads((source / "cases/A/result.json").read_text())["results"][0]["verdict"], "fail")
            with self.assertRaises(ValueError):
                module.prepare(source, ["missing"])
            with self.assertRaises(ValueError):
                module.prepare(source, ["I1"], output=source / "nested")
            with self.assertRaises(FileExistsError):
                module.prepare(source, ["I1"], output=output)

    def test_missing_scripts_is_explicit(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "original"
            write_case(source, "A", dict(issueId="I1"), ["fail"])
            self.assertFalse(module.prepare(source, ["I1"])["scripts_available"])

    def test_invalid_source_and_case_do_not_create_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / 'original'
            output = Path(tmp) / 'regression'
            with self.assertRaises(ValueError):
                module.prepare(source, ['I1'], output=output)
            folder = source / 'cases/A'
            folder.mkdir(parents=True)
            for invalid in ([], {'issueIds': 12}, {'issueIds': [{}]}, {'issueId': 12}):
                (folder / 'case.json').write_text(json.dumps(invalid))
                with self.assertRaises(ValueError):
                    module.prepare(source, ['I1'], output=output)
                self.assertFalse(output.exists())

    def test_preserves_requirements_but_discards_old_artifacts(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / 'original'
            definition = dict(issueIds=['I1', 'I2'], detectionItems=[dict(itemId='CUSTOM', expected='original expectation')])
            write_case(source, "A", definition, ["fail"])
            (source / 'cases/A/screen.png').write_bytes(b'old evidence')
            (source / 'cases/A/receipt.json').write_text('{}')
            (source / '03-test-report.json').write_text('{}')
            result = module.prepare(source, ['I2'])
            output = Path(result['output'])
            self.assertEqual(json.loads((output / 'cases/A/case.json').read_text()), definition)
            self.assertEqual([p.name for p in (output / 'cases/A').iterdir()], ['case.json'])
            self.assertFalse((output / '03-test-report.json').exists())
            self.assertFalse(result['executed'])

    def test_fresh_regression_flows_through_existing_report_builder(self):
        from assets.hypium.report_builder import collect_run_report
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / 'original'
            folder = source / 'cases/A'
            folder.mkdir(parents=True)
            definition = dict(caseId='A', issueId='I1', detectionItems=[dict(itemId='adapt-I1')])
            (folder / 'case.json').write_text(json.dumps(definition))
            (folder / 'result.json').write_text(json.dumps(dict(case_id='A', judgment_status='completed', results=[dict(item_id='adapt-I1', verdict='fail')])))
            output = Path(module.prepare(source, ['I1'])['output'])
            initial = collect_run_report(output)
            self.assertEqual(initial['pending_cases'], 1)
            self.assertEqual(initial['executed_cases'], 0)
            self.assertFalse(initial['execution_complete'])
            fresh = output / 'cases/A'
            (fresh / 'new.png').write_bytes(b'fresh screenshot fixture')
            (fresh / 'new.json').write_text('{}')
            (fresh / 'captures.json').write_text(json.dumps([dict(screenshot='new.png', layout_tree='new.json')]))
            (fresh / 'result.json').write_text(json.dumps(dict(case_id='A', judgment_status='completed', results=[dict(item_id='adapt-I1', verdict='pass')])))
            # v2.5.12：新 run 收尾硬闸要求落 login-choice.json——回归 run 同样做
            # 自己的发卡判定并按「登录状态记录」契约落痕（此处记 skipped/no_login_cases）
            (output / 'login-choice.json').write_text(json.dumps(
                dict(card='skipped', reason='no_login_cases', devices={})))
            completed = collect_run_report(output)
            self.assertTrue(completed['execution_complete'])
            self.assertEqual(completed['pass_cases'], 1)
            self.assertEqual(completed['executed_cases'], 1)
            self.assertEqual(json.loads((folder / 'result.json').read_text())['results'][0]['verdict'], 'fail')

    def test_empty_scripts_and_category_health_are_not_reusable_adapt(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / 'original'
            write_case(source, "A", dict(issueId="I1"), ["fail"])
            write_case(source, "custom-health", dict(issueId="I1", category="health"))
            (source / "scripts").mkdir()
            (source / "scripts/README.md").write_text('no executable script')
            result = module.prepare(source, ["I1"])
            self.assertFalse(result["scripts_available"])
            self.assertEqual(result["cases"], 1)

    def test_manifest_reuse_records_test_input_and_selects_issue_radius(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            output_dir = write_project(root)
            source = output_dir / "run-original"
            write_case(source, "A", dict(issueId="I1"), ["fail"])
            write_case(source, "B", dict(issueId="I1"), ["pass"])
            write_case(source, "C", dict(issueId="I3"), ["fail"])
            (source / "scripts").mkdir()
            (source / "scripts/collect.py").write_text("# ok")
            output = output_dir / "run-retest"
            write_manifest_root(output, ["I1"], is_health=True)
            result = module.prepare(source, output=output)
            self.assertEqual(result["output"], str(output))
            self.assertTrue(result["manifest"])
            self.assertTrue(result["isHealth"])
            # v2.5.7 复验半径：I1 含 fail（A）→ A+B 全进半径，B 不再账面沿用旧证据
            self.assertEqual(result["case_ids"], ["A", "B"])
            self.assertEqual(result["excluded_case_ids"], [])
            self.assertEqual(result["unresolved_case_ids"], [])
            out = Path(result["output"])
            self.assertEqual(sorted(p.name for p in (out / "cases").iterdir()), ["A", "B"])
            doc = json.loads((out / "02-test-cases.json").read_text())
            self.assertEqual(doc["testInput"], {"source": "manifest", "issueIds": ["I1"], "isHealth": True})
            self.assertEqual([c["issueId"] for c in doc["adaptTestCases"]], ["I1", "I1"])
            self.assertEqual(doc["uxHealthTestCases"], [])
            self.assertTrue((out / "workflow-input" / "test-input.json").exists())
            self.assertFalse(list(out.rglob("result.json")))
            reg = json.loads((out / "regression.json").read_text())
            self.assertEqual(reg["schema"], "onemulti.regression/v1")
            self.assertEqual(reg["mode"], "regression")
            self.assertEqual(reg["caseIds"], ["A", "B"])
            self.assertEqual(reg["issueIds"], ["I1"])
            self.assertTrue(reg["manifest"])
            self.assertIn("run-original", reg["sourceRun"])
            self.assertFalse((out / "regression-source.json").exists())

    def test_bare_session_keeps_standalone_shape(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "run-original"
            write_case(source, "A", dict(issueId="I1"), ["fail"])
            write_case(source, "B", dict(issueId="I1"), ["pass"])
            result = module.prepare(source, ["I1"])
            self.assertFalse(result["manifest"])
            self.assertIsNone(result["isHealth"])
            self.assertEqual(result["case_ids"], ["A", "B"])
            self.assertEqual(result["excluded_case_ids"], [])
            doc = json.loads((Path(result["output"]) / "02-test-cases.json").read_text())
            self.assertNotIn("testInput", doc)
            reg = json.loads((Path(result["output"]) / "regression.json").read_text())
            self.assertEqual(reg["schema"], "onemulti.regression/v1")
            self.assertFalse(reg["manifest"])

    def test_case_ids_explicit_subset_within_radius(self):
        # v2.5.7：--case-ids 显式为半径内子集（含非 fail 兄弟）＝合法收窄，零提示；
        # 越出所选 Issue 照旧报错
        import contextlib
        import io as _io
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "run-original"
            write_case(source, "A", dict(issueId="I1"), ["fail"])
            write_case(source, "B", dict(issueId="I1"), ["pass"])
            write_case(source, "C", dict(issueId="I3"), ["fail"])
            (source / "device-registry.json").write_text("{}")
            sink = _io.StringIO()
            with contextlib.redirect_stderr(sink):
                result = module.prepare(source, ["I1"], case_ids=["B"])
            self.assertEqual(result["case_ids"], ["B"])
            self.assertEqual(result["excluded_case_ids"], ["A"])
            self.assertEqual(sink.getvalue(), "")        # 半径内子集：零噪音
            with self.assertRaises(ValueError):
                module.prepare(source, ["I1"], case_ids=["missing"])
            with self.assertRaises(ValueError):
                module.prepare(source, ["I1"], case_ids=["C"])

    def test_case_ids_hint_narrowed_to_outside_radius(self):
        # v2.5.7：v2.4.7 中性提示触发面收窄——fail-Issue 半径内子集显式（含此前
        # pass 兄弟）零提示；仅显式含复验半径之外（所属 Issue 全部无 fail）的
        # 用例才提示（堵 pass 证据疑点当修复触发，「pass 即终态」）
        import contextlib
        import io as _io
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "run-original"
            write_case(source, "A", dict(issueId="I2"), ["fail"])
            write_case(source, "B", dict(issueId="I1"), ["pass"])
            write_case(source, "C", dict(issueId="I1"), ["skip"])
            write_case(source, "D", dict(issueId="I2"), ["pass"])   # 半径内 pass 兄弟
            # v2.5.5：源 run 真实形态含 device-registry.json——缺失时注册表警告进入 stderr；
            # 本锚只测提示触发面，注册表缺失/损坏路径由 v2.5.5 新锚覆盖。
            (source / "device-registry.json").write_text("{}")
            # 半径内 pass 兄弟显式：零提示（v2.4.7 会提示——触发面收窄的实锚）
            sink = _io.StringIO()
            with contextlib.redirect_stderr(sink):
                result = module.prepare(source, ["I1", "I2"], case_ids=["D"])
            self.assertEqual(result["case_ids"], ["D"])
            self.assertEqual(sink.getvalue(), "")
            # 半径之外（I1 无 fail）显式：提示列出且不阻断
            sink2 = _io.StringIO()
            with contextlib.redirect_stderr(sink2):
                result2 = module.prepare(source, ["I1", "I2"], case_ids=["B", "C"])
            self.assertEqual(result2["case_ids"], ["B", "C"])       # 不阻断，照常准备
            err = sink2.getvalue()
            self.assertIn("复验半径之外的用例（B, C）", err)
            self.assertIn("pass 即终态", err)
            # 混合显式：提示只列半径之外者，半径内者不列
            sink3 = _io.StringIO()
            with contextlib.redirect_stderr(sink3):
                result3 = module.prepare(source, ["I1", "I2"], case_ids=["A", "B"])
            self.assertEqual(result3["case_ids"], ["A", "B"])
            self.assertIn("复验半径之外的用例（B）", sink3.getvalue())
            self.assertNotIn("（A）", sink3.getvalue())
            # 自动半径路径不经过提示（无显式 case_ids，无提示噪音）
            sink4 = _io.StringIO()
            with contextlib.redirect_stderr(sink4):
                module.prepare(source, ["I1", "I2"])
            self.assertEqual(sink4.getvalue(), "")

    def test_manifest_root_with_extra_files_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            output_dir = write_project(root)
            source = output_dir / "run-original"
            write_case(source, "A", dict(issueId="I1"), ["fail"])
            output = output_dir / "run-retest"
            write_manifest_root(output, ["I1"])
            (output / "extra.txt").write_text("x")
            with self.assertRaises(FileExistsError):
                module.prepare(source, output=output)
            self.assertTrue((output / "workflow-input" / "test-input.json").exists())

    def test_manifest_invalid_hard_errors(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            output_dir = write_project(root)
            source = output_dir / "run-original"
            write_case(source, "A", dict(issueId="I1"), ["fail"])
            output = output_dir / "run-retest"
            doc_path = output / "workflow-input" / "test-input.json"

            def rewrite(**changes):
                write_manifest_root(output, ["I1"])
                doc = json.loads(doc_path.read_text())
                doc.update(changes)
                doc_path.write_text(json.dumps(doc))

            rewrite(schema_version="other/v9")
            with self.assertRaises(ValueError):
                module.prepare(source, output=output)
            rewrite(issueIds=[])
            with self.assertRaises(ValueError):
                module.prepare(source, output=output)
            write_manifest_root(output, ["I9"])
            with self.assertRaises(ValueError):
                module.prepare(source, output=output)
            rewrite(routeMap=".onemulti/missing.json")
            with self.assertRaises(ValueError):
                module.prepare(source, output=output)
            write_manifest_root(output, ["I1"])
            doc_path.unlink()
            with self.assertRaises(ValueError):
                module.prepare(source, output=output)
            self.assertEqual(sorted(p.name for p in output.iterdir()), ["workflow-input"])

    def test_issue_ids_conflict_with_manifest(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            output_dir = write_project(root)
            source = output_dir / "run-original"
            write_case(source, "A", dict(issueId="I1"), ["fail"])
            write_case(source, "B", dict(issueId="I2"), ["fail"])
            output = output_dir / "run-retest"
            write_manifest_root(output, ["I1"])
            with self.assertRaises(ValueError):
                module.prepare(source, ["I2"], output=output)
            result = module.prepare(source, ["I1"], output=output)
            self.assertEqual(result["case_ids"], ["A"])
            self.assertFalse(result["isHealth"])
            self.assertEqual(result["warnings"], [])

    def test_unresolved_siblings_enter_fail_issue_radius_and_are_reported(self):
        # v2.5.7：result.json 缺失/不可读的兄弟用例随 fail-Issue 半径进、获得修复后
        # 全新判定（blocked 常即无 result.json 形态）；unresolved_case_ids 照旧如实
        # 上报（不猜源 verdict），skip 兄弟同样进半径
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "run-original"
            write_case(source, "A", dict(issueId="I1"), ["fail"])
            write_case(source, "B", dict(issueId="I1"))
            write_case(source, "C", dict(issueId="I1"), ["skip"])
            result = module.prepare(source, ["I1"])
            self.assertEqual(result["case_ids"], ["A", "B", "C"])
            self.assertEqual(result["unresolved_case_ids"], ["B"])
            self.assertEqual(result["excluded_case_ids"], [])
            all_unresolved = Path(tmp) / "run-original2"
            write_case(all_unresolved, "A", dict(issueId="I1"))
            with self.assertRaises(ValueError):
                module.prepare(all_unresolved, ["I1"])
            explicit = module.prepare(all_unresolved, ["I1"], case_ids=["A"])
            self.assertEqual(explicit["case_ids"], ["A"])
            self.assertEqual(explicit["unresolved_case_ids"], ["A"])

    def test_issue_without_fail_stays_out_of_radius(self):
        # v2.5.7：无 fail 用例的 Issue 不进半径（半径外的 pass/skip 不静默扩入）；
        # 混合请求只选含 fail 的 Issue 的用例，无 fail 的 Issue 单独请求照旧报错
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "run-original"
            write_case(source, "A", dict(issueId="I1"), ["pass"])
            write_case(source, "B", dict(issueId="I1"), ["skip"])
            write_case(source, "C", dict(issueId="I2"), ["fail"])
            write_case(source, "D", dict(issueId="I2"), ["pass"])
            result = module.prepare(source, ["I1", "I2"])
            self.assertEqual(result["case_ids"], ["C", "D"])
            self.assertEqual(result["excluded_case_ids"], ["A", "B"])
            self.assertEqual(result["unresolved_case_ids"], [])
            with self.assertRaises(ValueError):
                module.prepare(source, ["I1"])

    def test_multi_issue_case_enters_radius_by_membership(self):
        # v2.5.7 成员制：用例同属多 Issue 时，任一所属 Issue 含 fail 即进半径
        # （该用例承载其全部检查要求，修复影响面覆盖各所属形态）
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "run-original"
            write_case(source, "A", dict(issueId="I1"), ["fail"])
            write_case(source, "B", dict(issueIds=["I1", "I2"]), ["pass"])
            write_case(source, "C", dict(issueId="I2"), ["pass"])
            result = module.prepare(source, ["I1", "I2"])
            self.assertEqual(result["case_ids"], ["A", "B"])
            self.assertEqual(result["excluded_case_ids"], ["C"])
            with self.assertRaises(ValueError):
                module.prepare(source, ["I2"])

    def test_manifest_ishealth_nonbool_treated_as_false_with_warning(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            output_dir = write_project(root)
            source = output_dir / "run-original"
            write_case(source, "A", dict(issueId="I1"), ["fail"])
            output = output_dir / "run-retest"
            write_manifest_root(output, ["I1"], is_health="yes")
            result = module.prepare(source, output=output)
            self.assertTrue(result["manifest"])
            self.assertFalse(result["isHealth"])
            self.assertTrue(result["warnings"])
            doc = json.loads((Path(result["output"]) / "02-test-cases.json").read_text())
            self.assertEqual(doc["testInput"], {"source": "manifest", "issueIds": ["I1"], "isHealth": False})

    def test_coverage_requirements_copied_from_source_run(self):
        """v2.4.1 修 1 配套：回归 run 携带 coverage-requirements.json（读取器按 sourceRun 逐 run 解析，
        回归 run 自身行的 verificationRefs 溯源需要本 run 下的清单）；源 run 无该文件时不造。"""
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "run-original"
            write_case(source, "A", dict(issueId="I1"), ["fail"])
            (source / "coverage-requirements.json").write_text(json.dumps(
                dict(issues=[dict(issueId="I1", targets=[dict(id="v1-lg", sourceForms=["tablet"])])])))
            out = Path(module.prepare(source, ["I1"])["output"])
            self.assertEqual(json.loads((out / "coverage-requirements.json").read_text())
                             ["issues"][0]["targets"][0]["id"], "v1-lg")
            bare = Path(tmp) / "run-original2"
            write_case(bare, "A", dict(issueId="I1"), ["fail"])
            out2 = Path(module.prepare(bare, ["I1"])["output"])
            self.assertFalse((out2 / "coverage-requirements.json").exists())

    def test_registry_copied_from_source_run_or_warns_when_missing(self):
        """v2.5.5：回归 run 携带 device-registry.json（阶段 2 硬纪律接线目标）——此前回归 run
        根缺该文件，折叠/三折设备静默回退默认开合词表（XT2 落 M右 弃用面、页面不可达，
        2026-11-20 实证）。副本取源 run、逐字节相同；源 run 无注册表：警告不阻断、不造文件。"""
        import contextlib
        import io as _io
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "run-original"
            write_case(source, "A", dict(issueId="I1"), ["fail"])
            (source / "device-registry.json").write_text(
                json.dumps({"fold_control": {"per_device": {"s": {}}}}))
            result = module.prepare(source, ["I1"])
            out = Path(result["output"])
            self.assertTrue(result["registryCopied"])
            self.assertEqual((out / "device-registry.json").read_bytes(),
                             (source / "device-registry.json").read_bytes())
            bare = Path(tmp) / "run-original2"
            write_case(bare, "A", dict(issueId="I1"), ["fail"])
            sink = _io.StringIO()
            with contextlib.redirect_stderr(sink):
                result2 = module.prepare(bare, ["I1"])
            self.assertFalse(result2["registryCopied"])
            self.assertFalse((Path(result2["output"]) / "device-registry.json").exists())
            self.assertIn("device-registry.json", sink.getvalue())

    def test_registry_corrupt_in_source_warns_and_skips_copy(self):
        """v2.5.5 护栏：源 run 注册表损坏 → 警告 + 跳过拷贝（与缺失同路径，不传播烂文件）。"""
        import contextlib
        import io as _io
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "run-original"
            write_case(source, "A", dict(issueId="I1"), ["fail"])
            (source / "device-registry.json").write_text("{not-json")
            sink = _io.StringIO()
            with contextlib.redirect_stderr(sink):
                result = module.prepare(source, ["I1"])
            self.assertFalse(result["registryCopied"])
            self.assertFalse((Path(result["output"]) / "device-registry.json").exists())
            self.assertIn("不可解析", sink.getvalue())

    def test_registry_copy_survives_reentry_rebuild(self):
        """v2.5.5：注册表副本属准备产物——重入 stale 白名单接受（不误拒为未知内容）、清理后重写。"""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            output_dir = write_project(root)
            source = output_dir / "run-original"
            write_case(source, "A", dict(issueId="I1"), ["fail"])
            (source / "device-registry.json").write_text(json.dumps({"fold_control": {"args": {}}}))
            output = output_dir / "run-retest"
            write_manifest_root(output, ["I1"])
            # 模拟上次准备中途失败留下的旧副本（stale 白名单须接受、清理后重写）
            (output / "device-registry.json").write_text(json.dumps({"stale": True}))
            result = module.prepare(source, output=output)
            self.assertTrue(result["registryCopied"])
            out = Path(result["output"])
            self.assertEqual(json.loads((out / "device-registry.json").read_text(encoding="utf-8-sig")),
                             json.loads((source / "device-registry.json").read_text(encoding="utf-8-sig")))

    def test_manifest_root_reentry_rebuilds_after_partial_prepare(self):
        """v2.4.1 修 4：预创建根上准备中途失败（残留仅准备产物、无采证）可原参重入整备；
        已写入采证产物后拒绝覆盖。"""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            output_dir = write_project(root)
            source = output_dir / "run-original"
            write_case(source, "A", dict(issueId="I1"), ["fail"])
            write_case(source, "B", dict(issueId="I1"), ["fail"])
            write_case(source, "C", dict(issueId="I3"), ["fail"])
            output = output_dir / "run-retest"
            write_manifest_root(output, ["I1"])
            # 模拟上次准备中途失败：写出部分 case 与 02（含旧版残留 regression-source.json 与
            # 已不在本轮选择的 C 目录），缺 scripts/regression.json
            (output / "cases/B").mkdir(parents=True)
            (output / "cases/B/case.json").write_text("{}")
            (output / "cases/C").mkdir(parents=True)
            (output / "cases/C/case.json").write_text("{}")
            (output / "02-test-cases.json").write_text("{}")
            (output / "regression-source.json").write_text("{}")
            result = module.prepare(source, output=output)
            self.assertEqual(result["case_ids"], ["A", "B"])
            out = Path(result["output"])
            self.assertEqual(sorted(p.name for p in (out / "cases").iterdir()), ["A", "B"])
            reg = json.loads((out / "regression.json").read_text())
            self.assertEqual(reg["caseIds"], ["A", "B"])
            self.assertFalse((out / "regression-source.json").exists())
            self.assertTrue((out / "workflow-input" / "test-input.json").exists())
            # 已含采证产物的 run 根拒绝重入
            (out / "cases/A/screenshots").mkdir()
            with self.assertRaises(FileExistsError):
                module.prepare(source, output=output)
