"""v2.2.19 S2 回归：--run-dir 判定终了自动渲染 04（best-effort）。

readTest run4 实证（2026-11-21）：UX 修复轮判完 03 已写、04/run-state 无人生成。
S2 在 --run-dir（含 --refresh-only）末端拉兄弟 multi-form-test-pipeline 的
report_builder 收尾（03 落盘→渲染 04→写 run-state）；--case-dir 逐例模式不挂。
"""
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("auto_render_judge",
                                             ROOT / "assets/hypium/llm_judge.py")
judge = importlib.util.module_from_spec(spec)
spec.loader.exec_module(judge)

BUILDER = judge._sibling_report_builder()


class SiblingDerivationTests(unittest.TestCase):
    def test_sibling_path_shape(self):
        # 三技能同目录部署契约：ux-judge 技能根的父目录下找 pipeline 兄弟
        expected = Path(ROOT).parent / "multi-form-test-pipeline" / "assets" / "hypium" / "report_builder.py"
        self.assertEqual(Path(BUILDER), expected)


class BestEffortTests(unittest.TestCase):
    def test_missing_sibling_skips_without_error(self):
        # 兄弟缺席（单仓部署）→ 跳过不抛
        with mock.patch.object(judge, "_sibling_report_builder",
                               return_value=os.path.join(ROOT, "no-such-builder.py")):
            judge.auto_render_report(str(ROOT))  # 不抛即过

    def test_builder_failure_warns_not_raises(self):
        # 退出码非 0 → 只警告不阻断（03 仍为有效产物）
        fake = SimpleNamespace(returncode=1, stderr="ValueError: 结果检查项与 Case 不一致：X", stdout="")
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp) / "cases" / "ADAPT-A1"
            d.mkdir(parents=True)
            (d / "case.json").write_text(json.dumps(
                {"caseId": "ADAPT-A1", "detectionItems": []}), encoding="utf-8")
            with mock.patch.object(judge.subprocess, "run", return_value=fake) as spy:
                judge.auto_render_report(tmp)
                spy.assert_called_once()
                args = spy.call_args[0][0]
                self.assertEqual(args[0], sys.executable)
                self.assertTrue(args[1].endswith("report_builder.py"))
                self.assertEqual(args[2:], ["--run-dir", tmp])

    def test_non_pipeline_shape_skips_subprocess(self):
        # 裸判定目录（无 case.json）——非 pipeline 形态，静默跳过不触发收尾
        # （保护 llm_judge 自身 03 不被 report_builder 空采集覆盖）
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp) / "cases" / "C-1"
            d.mkdir(parents=True)
            (d / "result.json").write_text(json.dumps(
                {"case_dir": str(d), "execution_status": "executed", "total": 1,
                 "passed": 1, "failed": 0, "skipped": 0, "success": True,
                 "results": []}), encoding="utf-8")
            with mock.patch.object(judge.subprocess, "run") as spy:
                judge.auto_render_report(tmp)
                spy.assert_not_called()

    def test_hooks_only_at_run_dir_terminals(self):
        # 源锚：恰两处挂点（--refresh-only 与 --run-dir 判定末端），
        # --case-dir 逐例路径不挂
        src = (ROOT / "assets/hypium/llm_judge.py").read_text(encoding="utf-8")
        self.assertEqual(src.count("auto_render_report(args.run_dir)"), 2)


@unittest.skipUnless(os.path.isfile(BUILDER), "兄弟 report_builder 不在部署位（单仓部署）")
class EndToEndTests(unittest.TestCase):
    def test_refresh_only_renders_report_and_state(self):
        # 端到端：--refresh-only 收尾 → llm_judge 写 03 → S2 拉兄弟 report_builder
        # → 04 + run-state 同刻落（run4 形态根除的判定侧闭环）
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp) / "cases" / "ADAPT-A1"
            d.mkdir(parents=True)
            (d / "case.json").write_text(json.dumps(
                {"caseId": "ADAPT-A1", "detectionItems": [{"itemId": "ADAPT-1"}]}),
                encoding="utf-8")
            (d / "captures.json").write_text(json.dumps(
                [{"capture_id": "c1", "screenshot": "s.png", "layout_tree": "t.json"}]),
                encoding="utf-8")
            (d / "s.png").write_bytes(b"img")
            (d / "t.json").write_text("{}", encoding="utf-8")
            (d / "result.json").write_text(json.dumps(
                {"case_id": "ADAPT-A1", "judgment_status": "completed",
                 "execution_status": "executed", "total": 1, "passed": 1, "failed": 0,
                 "skipped": 0, "schema_version": "ux-judge.result/v1",
                 "results": [{"item_id": "ADAPT-1", "verdict": "pass"}]}), encoding="utf-8")
            proc = subprocess.run([sys.executable, str(ROOT / "assets/hypium/llm_judge.py"),
                                   "--run-dir", tmp, "--refresh-only"],
                                  capture_output=True, encoding="utf-8", errors="replace")
            self.assertEqual(proc.returncode, 0, proc.stderr)
            html = (Path(tmp) / "04-ux-report.html").read_text(encoding="utf-8")
            state = json.loads((Path(tmp) / "run-state.json").read_text(encoding="utf-8"))
            self.assertIn("ADAPT-A1", html)
            self.assertEqual(state["run_state"], "completed")


if __name__ == "__main__":
    unittest.main()
