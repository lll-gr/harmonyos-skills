"""v2.5.12 回归：登录状态落盘门禁（report_builder 收尾硬闸）。

2026-11-25 RecipesOrigin 会话实证（登录卡机制第三次事故，方向为漏发）：发卡判定
11/11 run 零执行、login-choice.json 0/11 落盘，B02 3 例 + B04 12 例 auth_required
静默跳过、全程无人被问登录——「未落盘不得收尾 run」纸面契约无机械执行即不绑定
（11-06 多发、11-25 漏发，纯纪律两方向各失效一次）。本门禁对齐 v2.5.2 B 位序
（validate_page_binding 后、02/03/04/run-state 落盘前，违规零写入），并把
no_login_cases 记录与本 run auth_required 终态的矛盾检查内置进收尾（内存计数零
token），配合 runtime_auth_walls 枚举让下轮判定只读小文件即可触发保守发卡。

v2.5.13 +1：补测轮根名（run-supp-<批次>-<ts>，无断点段）同入硬闸——时间戳照常
可提取、发卡判定照常执行，不因「补测」豁免（需登录欠账恰是补测常客，源 run 记
runtime_auth_walls 的补测轮必发卡）。
"""
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'assets' / 'hypium'))
import report_builder

NEW_RUN = 'run-B01-20991231-235959'      # 生效日（20261126）后 → 硬闸生效
LEGACY_RUN = 'run-B01-20261101-120000'   # 生效日前 → 存量豁免警告放行


def _mk_case(run_dir, name, verdicts, completed=True, result_extra=None):
    """最小用例夹具：完整判定产物（含采证）或 pending 半成品。"""
    folder = Path(run_dir) / 'cases' / name
    folder.mkdir(parents=True)
    items = ['%s-i%d' % (name, i) for i in range(len(verdicts))]
    case = {'caseId': name, 'detectionItems': [{'itemId': i} for i in items]}
    (folder / 'case.json').write_text(json.dumps(case), encoding='utf-8')
    (folder / 'captures.json').write_text(json.dumps(
        [{'capture_id': 'c1', 'screenshot': 's.png', 'layout_tree': 't.json'}]), encoding='utf-8')
    (folder / 's.png').write_bytes(b'img')
    (folder / 't.json').write_text('{}', encoding='utf-8')
    if completed:
        result = {'case_id': name, 'judgment_status': 'completed',
                  'total': len(items), 'passed': sum(v == 'pass' for v in verdicts),
                  'failed': sum(v == 'fail' for v in verdicts),
                  'skipped': sum(v == 'skip' for v in verdicts),
                  'results': [{'item_id': i, 'verdict': v} for i, v in zip(items, verdicts)]}
        result.update(result_extra or {})
        (folder / 'result.json').write_text(json.dumps(result), encoding='utf-8')


class LoginChoiceGateTests(unittest.TestCase):

    def _run(self, tmp, name=NEW_RUN):
        run_dir = Path(tmp) / name
        run_dir.mkdir(parents=True)
        return run_dir

    def _choice(self, run_dir, payload):
        (run_dir / 'login-choice.json').write_text(
            json.dumps(payload, ensure_ascii=False), encoding='utf-8')

    def _assert_zero_write(self, run_dir):
        for f in ('02-test-cases.json', '03-ux-health-report.json',
                  '04-ux-report.html', 'run-state.json'):
            self.assertFalse((run_dir / f).exists(), '零写入被破坏：' + f)

    def test_completed_new_run_missing_file_rejects_zero_write(self):
        with tempfile.TemporaryDirectory() as tmp:
            run_dir = self._run(tmp)
            _mk_case(run_dir, 'ADAPT-A1', ['pass'])
            with self.assertRaises(ValueError) as cm:
                report_builder.collect_run_report(run_dir)
            self.assertIn('login-choice.json', str(cm.exception))
            self._assert_zero_write(run_dir)

    def test_completed_retest_run_missing_file_rejects(self):
        # v2.5.13 补测轮根名（run-supp-<批次>-<ts>，无断点段）同入收尾硬闸：时间戳
        # 可提取即硬闸生效，补测不豁免发卡判定。
        with tempfile.TemporaryDirectory() as tmp:
            run_dir = self._run(tmp, 'run-supp-B01-20991231-235959')
            _mk_case(run_dir, 'ADAPT-A1', ['pass'])
            with self.assertRaises(ValueError) as cm:
                report_builder.collect_run_report(run_dir)
            self.assertIn('login-choice.json', str(cm.exception))
            self._assert_zero_write(run_dir)

    def test_fired_first_run_passes(self):
        with tempfile.TemporaryDirectory() as tmp:
            run_dir = self._run(tmp)
            _mk_case(run_dir, 'ADAPT-A1', ['pass'])
            self._choice(run_dir, {'card': 'fired', 'reason': 'first_run',
                                   'devices': {'127.0.0.1:5555': {
                                       'choice': 'logged_in', 'data_cleared_at_end': False}}})
            report = report_builder.collect_run_report(run_dir)
            self.assertEqual(report['run_state'], 'completed')
            self.assertTrue((run_dir / '04-ux-report.html').exists())

    def test_skipped_no_login_cases_without_walls_passes(self):
        with tempfile.TemporaryDirectory() as tmp:
            run_dir = self._run(tmp)
            _mk_case(run_dir, 'ADAPT-A1', ['pass'])
            self._choice(run_dir, {'card': 'skipped', 'reason': 'no_login_cases',
                                   'devices': {}})
            report = report_builder.collect_run_report(run_dir)
            self.assertEqual(report['run_state'], 'completed')

    def test_legacy_flat_choice_shape_passes(self):
        with tempfile.TemporaryDirectory() as tmp:
            run_dir = self._run(tmp)
            _mk_case(run_dir, 'ADAPT-A1', ['pass'])
            self._choice(run_dir, {'choice': 'logged_in'})
            report = report_builder.collect_run_report(run_dir)
            self.assertEqual(report['run_state'], 'completed')

    def test_card_reason_contradiction_rejects_zero_write(self):
        with tempfile.TemporaryDirectory() as tmp:
            run_dir = self._run(tmp)
            _mk_case(run_dir, 'ADAPT-A1', ['pass'])
            self._choice(run_dir, {'card': 'skipped', 'reason': 'uncertain_fallback',
                                   'devices': {}})
            with self.assertRaises(ValueError) as cm:
                report_builder.collect_run_report(run_dir)
            self.assertIn('组合不合法', str(cm.exception))
            self._assert_zero_write(run_dir)

    def test_no_login_cases_with_auth_walls_rejects(self):
        with tempfile.TemporaryDirectory() as tmp:
            run_dir = self._run(tmp)
            _mk_case(run_dir, 'ADAPT-A1', ['pass'])
            _mk_case(run_dir, 'ADAPT-A2', ['skip'],
                     result_extra={'skip_reason': 'auth_required'})
            self._choice(run_dir, {'card': 'skipped', 'reason': 'no_login_cases',
                                   'devices': {}})
            with self.assertRaises(ValueError) as cm:
                report_builder.collect_run_report(run_dir)
            self.assertIn('runtime_auth_walls', str(cm.exception))
            self._assert_zero_write(run_dir)

    def test_runtime_auth_walls_with_walls_passes(self):
        with tempfile.TemporaryDirectory() as tmp:
            run_dir = self._run(tmp)
            _mk_case(run_dir, 'ADAPT-A1', ['pass'])
            _mk_case(run_dir, 'ADAPT-A2', ['skip'],
                     result_extra={'skip_reason': 'auth_required'})
            self._choice(run_dir, {'card': 'skipped', 'reason': 'runtime_auth_walls',
                                   'devices': {}})
            report = report_builder.collect_run_report(run_dir)
            self.assertEqual(report['run_state'], 'completed')

    def test_legacy_run_missing_file_warns_and_passes(self):
        with tempfile.TemporaryDirectory() as tmp:
            run_dir = self._run(tmp, LEGACY_RUN)
            _mk_case(run_dir, 'ADAPT-A1', ['pass'])
            report = report_builder.collect_run_report(run_dir)  # 不抛：存量豁免
            self.assertEqual(report['run_state'], 'completed')

    def test_interrupted_missing_file_warns_not_blocks(self):
        with tempfile.TemporaryDirectory() as tmp:
            run_dir = self._run(tmp)
            _mk_case(run_dir, 'ADAPT-A1', ['pass'])
            _mk_case(run_dir, 'ADAPT-A2', ['skip'], completed=False)  # pending
            report = report_builder.collect_run_report(run_dir)  # 不抛：收尾轮才硬校验
            self.assertEqual(report['run_state'], 'interrupted')

    def test_malformed_json_rejects_zero_write(self):
        # review R2：非法 JSON 硬分支——硬闸的死代码位必须有测试钉
        with tempfile.TemporaryDirectory() as tmp:
            run_dir = self._run(tmp)
            _mk_case(run_dir, 'ADAPT-A1', ['pass'])
            (run_dir / 'login-choice.json').write_text('not-json{', encoding='utf-8')
            with self.assertRaises(ValueError) as cm:
                report_builder.collect_run_report(run_dir)
            self.assertIn('不是合法 JSON', str(cm.exception))
            self._assert_zero_write(run_dir)

    def test_non_dict_json_rejects_zero_write(self):
        # review R2：合法 JSON 但非对象——同上，硬分支测试钉
        with tempfile.TemporaryDirectory() as tmp:
            run_dir = self._run(tmp)
            _mk_case(run_dir, 'ADAPT-A1', ['pass'])
            (run_dir / 'login-choice.json').write_text('[]', encoding='utf-8')
            with self.assertRaises(ValueError) as cm:
                report_builder.collect_run_report(run_dir)
            self.assertIn('不是 JSON 对象', str(cm.exception))
            self._assert_zero_write(run_dir)

    def test_login_wall_signal_counts_same_as_skip_reason(self):
        # review R1：矛盾检查口径与 03/04 跳过分类同源（skip_category）——
        # login_wall 信号（v2.3.4 双通道，无 skip_reason）同样构成 no_login_cases 矛盾
        with tempfile.TemporaryDirectory() as tmp:
            run_dir = self._run(tmp)
            _mk_case(run_dir, 'ADAPT-A1', ['pass'])
            _mk_case(run_dir, 'ADAPT-A2', ['skip'],
                     result_extra={'login_wall': True})
            self._choice(run_dir, {'card': 'skipped', 'reason': 'no_login_cases',
                                   'devices': {}})
            with self.assertRaises(ValueError) as cm:
                report_builder.collect_run_report(run_dir)
            self.assertIn('runtime_auth_walls', str(cm.exception))
            self._assert_zero_write(run_dir)


if __name__ == '__main__':
    unittest.main()
