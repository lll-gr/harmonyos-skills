from collections import Counter
from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from assets.hypium.generate_cases import compile_input, write_bundle, default_output
from assets.hypium.report_builder import collect_run_report
from assets.hypium.issue_coverage import validate_cases

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / 'tests/fixtures/recipes'


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


class GoalCasesTests(unittest.TestCase):
    def setUp(self):
        self.decisions = read(FIXTURE/'decisions.json')
        self.routes = read(FIXTURE/'route-map.json')
        self.devices = read(FIXTURE/'devices.json')['devices']
        self.sn = self.devices[0]['sn']
        self.app = dict(bundleName='test.recipes', abilityName='EntryAbility')

    def generate(self, **kwargs):
        return compile_input(self.decisions, self.routes, self.devices, [self.sn], self.app, **kwargs)

    def test_recipes_preserves_case_targets_without_execution_plan(self):
        original = deepcopy((self.decisions, self.routes, self.devices))
        result = self.generate()
        expected = read(FIXTURE/'expected.json')
        self.assertEqual(len(result['cases']), expected['cases'])
        self.assertEqual(Counter(c['verifyStates'][0]['breakpoint'] for c in result['cases']), expected['breakpoints'])
        self.assertEqual(Counter(c['routeId'] for c in result['cases']), expected['routeCaseCounts'])
        self.assertEqual({c['device_sn'] for c in result['cases']}, {self.sn})
        self.assertEqual(original, (self.decisions, self.routes, self.devices))
        self.assertFalse({'runner', 'groups', 'bindings'} & result.keys())
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp)/'run'
            write_bundle(output, result)
            self.assertEqual(len(list((output/'cases').glob('*/case.json'))), expected['cases'])
            self.assertFalse(list(output.glob('runner*')))
            self.assertFalse((output/'execution-groups.json').exists())
            self.assertEqual(len(read(output/'02-test-cases.json')['adaptTestCases']), expected['cases'])
            with self.assertRaises(FileExistsError):
                write_bundle(output, result)

    def test_missing_route_rejected_and_issue_filter_honored(self):
        iid = self.decisions['issues'][0]['issueId']
        result = self.generate(issue_ids=[iid])
        self.assertEqual({c['issueId'] for c in result['cases']}, {iid})
        self.routes['routes'] = []
        with self.assertRaisesRegex(ValueError, '未找到路由'):
            self.generate(issue_ids=[iid])

    def test_fallback_generates_cases_through_current_entry(self):
        iid = self.decisions['issues'][0]['issueId']
        issue = self.decisions['issues'][0]
        issue['routeId'] = issue['verification'][0]['routeId']
        issue.pop('verification', None)
        issue.update(targetForms=['phone', 'foldable'], problem='标题截断', proposal='完整展示')
        result = self.generate(issue_ids=[iid])
        self.assertEqual({c['verifyStates'][0]['breakpoint'] for c in result['cases']}, {'sm', 'md'})
        self.assertEqual(len(result['cases']), 2)
        self.assertTrue(all('标题截断' in c['expected_result'] for c in result['cases']))

    def test_stale_verificationplan_field_rejected(self):
        issue = self.decisions['issues'][0]
        issue['verificationPlan'] = issue.pop('verification')
        with self.assertRaisesRegex(ValueError, '旧版 verificationPlan 字段'):
            self.generate()

    def test_generated_coverage_rejects_missing_duplicate_or_wrong_binding(self):
        result = self.generate()
        mutations = {
            'missing': lambda cases: cases.pop(),
            'duplicate': lambda cases: cases.append(deepcopy(cases[0])),
            'wrong_sn': lambda cases: cases[0].update(device_sn='wrong'),
            'wrong_breakpoint': lambda cases: cases[0]['verifyStates'][0].update(breakpoint='xl'),
        }
        for name, mutate in mutations.items():
            with self.subTest(name=name):
                cases = deepcopy(result['cases'])
                mutate(cases)
                with self.assertRaises(ValueError):
                    validate_cases(result['coverage'], cases)

    def test_output_is_always_under_onemulti_for_default_paths(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp)
            for source in (project/'decisions.json', project/'.onemulti/decisions.json', project/'.onemulti/input/decisions.json'):
                self.assertEqual(default_output(source).parent, project/'.onemulti/output')

    def test_cli_only_case_phase_and_project_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp); inputs = project/'.onemulti'; inputs.mkdir()
            (inputs/'decisions.json').write_text(json.dumps(self.decisions), encoding='utf-8')
            command = [sys.executable, str(ROOT/'assets/hypium/generate_cases.py'), '--phase', 'case',
                       '--decisions', str(inputs/'decisions.json'), '--route-map', str(FIXTURE/'route-map.json'),
                       '--devices', str(FIXTURE/'devices.json'), '--sn', self.sn, '--bundle', self.app['bundleName'],
                       '--skip-check']
            proc = subprocess.run(command, capture_output=True, text=True, encoding='utf-8')
            self.assertEqual(proc.returncode, 0, proc.stderr)
            response = json.loads(proc.stdout)
            self.assertEqual(Path(response['output']).parent, inputs/'output')
            self.assertFalse(response['executed'])
            proc = subprocess.run([*command[:3], 'run', *command[4:]], capture_output=True, text=True)
            self.assertNotEqual(proc.returncode, 0)

    def test_report_uses_real_results_not_runner_receipt(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp)/'run'; result = self.generate(issue_ids=[self.decisions['issues'][0]['issueId']])
            write_bundle(output, result)
            report = collect_run_report(output)
            self.assertFalse(report['execution_complete'])
            for case in result['cases']:
                folder = output/'cases'/case['caseId']
                data = dict(case_id=case['caseId'], judgment_status='completed', results=[
                    dict(item_id=i['itemId'], verdict='blocked', reason='设备不可用') for i in case['detectionItems']])
                (folder/'result.json').write_text(json.dumps(data), encoding='utf-8')
            report = collect_run_report(output)
            self.assertTrue(report['execution_complete'])
            self.assertNotIn('runner_status', report)
            folder = output/'cases'/result['cases'][0]['caseId']
            data = read(folder/'result.json'); data['results'][0]['verdict'] = 'pass'
            (folder/'result.json').write_text(json.dumps(data), encoding='utf-8')
            with self.assertRaisesRegex(ValueError, '缺少采证'):
                collect_run_report(output)
            (folder/'screenshots').mkdir()
            (folder/'layout_trees').mkdir()
            (folder/'screenshots/page.jpeg').write_bytes(b'test-evidence')
            (folder/'layout_trees/page.json').write_text('{}', encoding='utf-8')
            captures = [dict(capture_id='observations', screenshot='screenshots/page.jpeg', layout_tree='layout_trees/page.json')]
            (folder/'captures.json').write_text(json.dumps(captures), encoding='utf-8')
            report = collect_run_report(output)
            self.assertTrue(report['execution_complete'])
            self.assertEqual(report['pass_cases'], 1)
            captures[0]['layout_tree'] = '../../coverage-plan.json'
            (folder/'captures.json').write_text(json.dumps(captures), encoding='utf-8')
            with self.assertRaisesRegex(ValueError, '越界'):
                collect_run_report(output)


if __name__ == '__main__':
    unittest.main()
