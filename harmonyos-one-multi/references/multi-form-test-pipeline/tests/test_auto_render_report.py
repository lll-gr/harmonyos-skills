"""v2.5.6 S1 回归：04 报告随采集自动生成 + 渲染先于 run-state 落盘。

readTest 会话（2026-11-21）实证：run3（health_batch 收尾写 completed、阶段 5
漏跑无 04，假终结）与 run4（UX 修复轮判完 03、无 04 无 run-state）两形态缺口
对下游不可见，同会话 report_builder 手动执行率 3/5。S1 把 04 变成 03 的孪生：
collect_run_report 内 03 落盘后同刻渲染 04，渲染失败则 run-state 不落——绝不
制造 completed 无 04 的假终结。
"""
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'assets' / 'hypium'))
import report_builder


def _gda_case(root, name, items, verdicts, completed=True):
    d = Path(root) / 'cases' / name
    d.mkdir(parents=True)
    case = {'caseId': name, 'detectionItems': [{'itemId': i} for i in items]}
    (d / 'case.json').write_text(json.dumps(case), encoding='utf-8')
    (d / 'captures.json').write_text(json.dumps(
        [{'capture_id': 'c1', 'screenshot': 's.png', 'layout_tree': 't.json'}]), encoding='utf-8')
    (d / 's.png').write_bytes(b'img')
    (d / 't.json').write_text('{}', encoding='utf-8')
    if completed:
        (d / 'result.json').write_text(json.dumps(
            {'case_id': name, 'judgment_status': 'completed', 'execution_status': 'executed',
             'total': len(items), 'passed': sum(v == 'pass' for v in verdicts),
             'failed': sum(v == 'fail' for v in verdicts),
             'skipped': sum(v == 'skip' for v in verdicts),
             'schema_version': 'ux-judge.result/v1',
             'results': [{'item_id': i, 'verdict': v} for i, v in zip(items, verdicts)]}),
            encoding='utf-8')


class AutoRenderTests(unittest.TestCase):
    """collect_run_report = 02 → 03 → 渲染 04 → run-state（顺序即纪律）。"""

    def test_collect_writes_04_and_state_together(self):
        # completed run：collect 即出 04 + run-state（run3 形态根除）
        with tempfile.TemporaryDirectory() as root:
            _gda_case(root, 'ADAPT-A1', ['ADAPT-1'], ['pass'])
            _gda_case(root, 'ADAPT-A2', ['ADAPT-2'], ['fail'])
            report_builder.collect_run_report(root)
            html = (Path(root) / '04-ux-report.html').read_text(encoding='utf-8')
            state = json.loads((Path(root) / 'run-state.json').read_text(encoding='utf-8'))
            self.assertIn('ADAPT-A1', html)
            self.assertIn('ADAPT-A2', html)
            self.assertEqual(state['run_state'], 'completed')

    def test_render_failure_leaves_state_unwritten(self):
        # 顺序纪律：渲染挂 → 硬报错且 run-state 不落（03 已先落盘）——
        # 绝不制造 completed 无 04 的假终结（口子 2 消解的机制根源）
        with tempfile.TemporaryDirectory() as root:
            _gda_case(root, 'ADAPT-A1', ['ADAPT-1'], ['pass'])
            with mock.patch('report_builder.build_report',
                            side_effect=ValueError('渲染挂')):
                with self.assertRaises(ValueError):
                    report_builder.collect_run_report(root)
            self.assertTrue((Path(root) / '03-ux-health-report.json').is_file())
            self.assertFalse((Path(root) / 'run-state.json').exists())
            self.assertFalse((Path(root) / '04-ux-report.html').exists())

    def test_pending_midflight_collect_renders_semi_report(self):
        # health_batch 入口/中间调用：存在未判定用例 → 可正常半成品渲染，
        # run_state=interrupted（04 mid-flight 属预期，终态 last-wins 覆盖）
        with tempfile.TemporaryDirectory() as root:
            _gda_case(root, 'ADAPT-A1', ['ADAPT-1'], ['pass'])
            _gda_case(root, 'ADAPT-A2', ['ADAPT-2'], ['fail'], completed=False)
            report_builder.collect_run_report(root)
            state = json.loads((Path(root) / 'run-state.json').read_text(encoding='utf-8'))
            html = (Path(root) / '04-ux-report.html').read_text(encoding='utf-8')
            self.assertEqual(state['run_state'], 'interrupted')
            self.assertIn('ADAPT-A1', html)

    def test_recollect_idempotent_last_wins(self):
        # 幂等：重复采集/显式 report_builder 重跑均覆盖刷新，状态不回退
        with tempfile.TemporaryDirectory() as root:
            _gda_case(root, 'ADAPT-A1', ['ADAPT-1'], ['pass'])
            report_builder.collect_run_report(root)
            report_builder.collect_run_report(root)
            state = json.loads((Path(root) / 'run-state.json').read_text(encoding='utf-8'))
            html = (Path(root) / '04-ux-report.html').read_text(encoding='utf-8')
            self.assertEqual(state['run_state'], 'completed')
            self.assertIn('ADAPT-A1', html)


if __name__ == '__main__':
    unittest.main()
