"""v2.5.2 页面身份全链回归（A 生成落键 / B 落盘门禁 / C 关联投影）。

起因 = harmonybot 会话（2026-11-19T02-48-43）实证：7/7 判定 pass 但 pageIdentity
为空，workflow 读取器（test_backend.case_page_error + 模板/实例双处校验 +
pipeline_sync 关联）按「page 与 pageIdentity.sourcePath 皆 == 冻结路由 targetPage」
拒绑定，整批 not_verified；agent 三轮手工补数据（case.json → 02-test-cases.json
→ coverage-requirements targets 四字段）才闭环。根因 = ADAPT 生成不产键、契约
只有 SKILL.md 一句 prose、pipeline 全链静默容忍（判定器/报告器零引用）。

铁三角：
- A 生成侧落键：ADAPT 用例出厂自带 pageIdentity{sourcePath=路由 targetPage,
  state=""}，02 与 case.json 同源——读取器双处/漂移校验天然过，agent 无物可漏填；
- B 门禁前移：collect_run_report 落盘前复刻读取器 G1（路由可解析、page ==
  sourcePath == targetPage），违规硬报错零写入——错误暴露在阶段 4/5 而非回写；
- C 投影加宽：coverage-requirements targets 补 checkKey/checkId/routeId/
  targetPage；checkKey 为读取器公式快照（全长 sha256、sort_keys、
  ensure_ascii=False），与内部 12 位截断 digest（detectionItems itemId 用）不同源。
"""
import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from assets.hypium.generate_cases import compile_input, write_bundle
from assets.hypium.report_builder import collect_run_report

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / 'tests/fixtures/recipes'


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


class PageIdentityBindingTests(unittest.TestCase):
    def setUp(self):
        self.decisions = read(FIXTURE / 'decisions.json')
        self.routes = read(FIXTURE / 'route-map.json')
        self.devices = read(FIXTURE / 'devices.json')['devices']
        self.sn = self.devices[0]['sn']
        self.app = dict(bundleName='test.recipes', abilityName='EntryAbility')
        self.by_route = {r['routeId']: r for r in self.routes['routes']}

    def generate(self):
        return compile_input(self.decisions, self.routes, self.devices, [self.sn], self.app)

    # ---- A：生成侧落键 ----

    def test_adapt_cases_carry_page_identity(self):
        """A：全部用例（含 unavailable 占位）出厂自带与 page 同源、与路由绑定的身份。"""
        result = self.generate()
        self.assertTrue(result['cases'])
        for case in result['cases']:
            with self.subTest(caseId=case['caseId']):
                target = self.by_route[case['routeId']].get('targetPage', case['routeId'])
                self.assertEqual(case['page'], target)
                self.assertEqual(case['pageIdentity'], {'sourcePath': target, 'state': ''})

    def test_bundle_template_and_instance_share_identity(self):
        """A：02 模板与 case.json 同源落键——读取器双处校验与漂移校验（比整个 dict）出厂即过。"""
        result = self.generate()
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / 'run'
            write_bundle(output, result)
            doc = read(output / '02-test-cases.json')
            self.assertEqual(len(doc['adaptTestCases']), len(result['cases']))
            for entry in doc['adaptTestCases']:
                with self.subTest(caseId=entry['caseId']):
                    cj = read(output / 'cases' / entry['caseId'] / 'case.json')
                    self.assertEqual(entry['pageIdentity'], cj['pageIdentity'])
                    self.assertEqual((entry['routeId'], entry['page']), (cj['routeId'], cj['page']))

    # ---- B：阶段 4/5 落盘门禁 ----

    def test_gate_passes_on_generated_run_and_exempts_health(self):
        """B 快乐路：正常生成 run 门禁通过；无 routeId 的 HEALTH 式用例豁免。"""
        result = self.generate()
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / 'run'
            write_bundle(output, result)
            health_dir = output / 'cases' / 'HEALTH-X'
            health_dir.mkdir()
            (health_dir / 'case.json').write_text(
                json.dumps(dict(caseId='HEALTH-X', category='ux-health', page='pages/Home.ets'), ensure_ascii=False),
                encoding='utf-8')
            report = collect_run_report(output)
            self.assertEqual(report['run_state'], 'interrupted')  # 判定未跑，门禁照过
            self.assertTrue((output / 'run-state.json').is_file())

    def test_gate_blocks_identity_drift_before_any_write(self):
        """B：采证期改坏 sourcePath → collect 硬报错，02/03/run-state 零写入。"""
        result = self.generate()
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / 'run'
            write_bundle(output, result)
            before = read(output / '02-test-cases.json')
            cj_path = output / 'cases' / result['cases'][0]['caseId'] / 'case.json'
            cj = read(cj_path)
            cj['pageIdentity'] = {'sourcePath': 'entry/src/main/ets/pages/Wrong.ets', 'state': ''}
            cj_path.write_text(json.dumps(cj, ensure_ascii=False), encoding='utf-8')
            with self.assertRaisesRegex(ValueError, '页面身份门禁'):
                collect_run_report(output)
            # 零写入：02 仍是生成期镜像（未被改坏值污染），03/run-state 不落盘
            self.assertEqual(read(output / '02-test-cases.json'), before)
            self.assertFalse((output / '03-ux-health-report.json').is_file())
            self.assertFalse((output / 'run-state.json').is_file())

    def test_gate_blocks_route_without_target_page(self):
        """B：路由缺 targetPage（读取器同拦的死路）→ 门禁硬报错，修复成本一轮。"""
        result = self.generate()
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / 'run'
            write_bundle(output, result)
            src_path = output / 'compilation-source.json'
            src = read(src_path)
            src['routes'][0].pop('targetPage', None)
            src_path.write_text(json.dumps(src, ensure_ascii=False), encoding='utf-8')
            with self.assertRaisesRegex(ValueError, '页面身份门禁'):
                collect_run_report(output)

    def test_gate_skips_when_generation_artifacts_absent(self):
        """B：无 compilation-source 的目录（历史 run / 手工夹具）门禁跳过不误伤。"""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            case_dir = root / 'cases' / 'ADAPT-LEGACY'
            case_dir.mkdir(parents=True)
            (case_dir / 'case.json').write_text(
                json.dumps(dict(caseId='ADAPT-LEGACY', routeId='R-B01-MAIN', page='x.ets'), ensure_ascii=False),
                encoding='utf-8')
            report = collect_run_report(root)  # 不抛——compilation-source 缺省即跳过
            self.assertEqual(report['run_state'], 'interrupted')

    def test_gate_skips_legacy_run_then_strict_once_identity_present(self):
        """B 存量兼容：pageIdentity 全员缺席（前代生成）照旧重收集；一例在场即严格校验全员。"""
        result = self.generate()
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / 'run'
            write_bundle(output, result)
            for case in result['cases']:
                cj_path = output / 'cases' / case['caseId'] / 'case.json'
                cj = read(cj_path)
                cj.pop('pageIdentity', None)
                cj_path.write_text(json.dumps(cj, ensure_ascii=False), encoding='utf-8')
            report = collect_run_report(output)  # 不抛——全员缺席按前代生成跳过
            self.assertEqual(report['run_state'], 'interrupted')
            first = output / 'cases' / result['cases'][0]['caseId'] / 'case.json'
            cj = read(first)
            cj['pageIdentity'] = {'sourcePath': cj['page'], 'state': ''}
            first.write_text(json.dumps(cj, ensure_ascii=False), encoding='utf-8')
            with self.assertRaisesRegex(ValueError, '页面身份门禁'):
                collect_run_report(output)  # 半修补态：其余缺席者现形

    # ---- C：coverage-requirements 投影加宽 ----

    def test_coverage_targets_carry_reader_fields_and_key_snapshot(self):
        """C：targets 带 checkKey/checkId/routeId/targetPage；checkKey 为读取器公式快照（全长 64 位）。"""
        result = self.generate()
        issues = {i['issueId']: i for i in self.decisions['issues']}
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / 'run'
            write_bundle(output, result)
            doc = read(output / 'coverage-requirements.json')
        seen = 0
        for row in doc['issues']:
            plan_issue = issues[row['issueId']]
            self.assertTrue(row['targets'])
            for t in row['targets']:
                seen += 1
                index = int(t['id'].split('-')[0][1:]) - 1
                plan = plan_issue['verification'][index]
                with self.subTest(id=t['id']):
                    self.assertEqual(t['checkId'], plan.get('checkId', ''))
                    self.assertEqual(t['routeId'], plan['routeId'])
                    target_page = self.by_route[plan['routeId']].get('targetPage', plan['routeId'])
                    self.assertEqual(t['targetPage'], target_page)
                    expected = hashlib.sha256(json.dumps(
                        {'checkId': plan.get('checkId', ''), 'check': plan['check'],
                         'routeId': plan['routeId'], 'targetPage': target_page},
                        sort_keys=True, ensure_ascii=False).encode()).hexdigest()
                    self.assertEqual(t['checkKey'], expected)
                    self.assertEqual(len(t['checkKey']), 64)
                    self.assertTrue(t['sourceForms'])
        self.assertTrue(seen)


if __name__ == '__main__':
    unittest.main()
