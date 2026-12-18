# -*- coding: utf-8 -*-
"""decisions.json v4 适配回归（2.4.8）。

v4 契约（测试团队交接 2026-11-17）：schemaVersion=4；Issue 层 page/affectedPages
删除、改必填 pages 数组（1–3 个不重复页面）；「每个声明页面至少一个用例」——声明页
必须能由 verification/fallback 的 routeId（路由 targetPage）映射，缺映射生成期拒绝。
覆盖面：schema 门（v3/缺键/类型 + CLI）、pages 形状七违例、v4 残留旧字段拒绝、
覆盖校验（含 fallback 双页案——review 修正位）、fixture v4 全量页覆盖、annotate v4 round-trip、样例文档过门。
"""
from copy import deepcopy
import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest

from assets.hypium.generate_cases import compile_input
from assets.hypium.generate_cases import main as generate_cases_main
from assets.hypium.annotate_decisions import annotate

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / 'tests/fixtures/recipes'
SAMPLE = ROOT / 'references/decisions-v4-sample.json'
APP = dict(bundleName='test.v4', abilityName='EntryAbility')

SAMPLE_ROUTES = dict(routes=[
    dict(routeId='R-HOME', targetPage='pages/HomePage.ets', steps=[dict(action='open')]),
    dict(routeId='R-PROFILE', targetPage='pages/ProfilePage.ets', steps=[dict(action='open')])])


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def fixture_devices():
    return read(FIXTURE / 'devices.json')['devices']


class FixtureBasedTests(unittest.TestCase):
    """基于 recipes fixture（已 v4 化）：schema 门 + 全量页覆盖实证。"""

    def setUp(self):
        self.devices = fixture_devices()
        self.sn = self.devices[0]['sn']
        self.routes = read(FIXTURE / 'route-map.json')
        self.decisions = read(FIXTURE / 'decisions.json')

    def generate(self, decisions, **kwargs):
        return compile_input(decisions, self.routes, self.devices, [self.sn], APP, **kwargs)

    def test_v3_and_unversioned_decisions_rejected(self):
        for version in (3, "4", None):
            with self.subTest(version=version):
                doc = deepcopy(self.decisions)
                if version is None:
                    doc.pop('schemaVersion')
                else:
                    doc['schemaVersion'] = version
                with self.assertRaisesRegex(ValueError, 'schemaVersion 必须为 4'):
                    self.generate(doc)

    def test_cli_rejects_v3_decisions_with_clear_stderr(self):
        """进程内调 main()（与 test_test_input_gate 同款门测试惯例，规避子进程控制台编码）：
        v3 文档 → rc=1 且 stderr 带明确指引。"""
        doc = deepcopy(self.decisions)
        doc['schemaVersion'] = 3
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'decisions.json'
            path.write_text(json.dumps(doc, ensure_ascii=False), encoding='utf-8')
            argv = ['--phase', 'case', '--decisions', str(path), '--route-map', str(FIXTURE / 'route-map.json'),
                    '--devices', str(FIXTURE / 'devices.json'), '--sn', self.sn,
                    '--bundle', APP['bundleName'], '--skip-check']
            err = io.StringIO()
            with contextlib.redirect_stderr(err):
                rc = generate_cases_main(argv)
            self.assertEqual(rc, 1)
            self.assertIn('schemaVersion 必须为 4', err.getvalue())

    def test_pages_shape_violations_rejected(self):
        iid = self.decisions['issues'][0]['issueId']
        bad_pages = [
            None,                                    # 缺失
            [],                                      # 空
            "pages/HomePage.ets",                    # 非数组
            ["pages/A.ets", "pages/A.ets"],          # 重复
            ["pages/A.ets", 123],                    # 非字符串
            ["pages/A.ets", "   "],                  # 空白串
            ["pages/A.ets", "pages/B.ets", "pages/C.ets", "pages/D.ets"],  # 超过 3 页
        ]
        for pages in bad_pages:
            with self.subTest(pages=pages):
                doc = deepcopy(self.decisions)
                issue = doc['issues'][0]
                if pages is None:
                    issue.pop('pages', None)
                else:
                    issue['pages'] = pages
                with self.assertRaisesRegex(ValueError, 'pages 必须为'):
                    self.generate(doc, issue_ids=[iid])

    def test_stale_v3_fields_in_v4_issue_rejected(self):
        """review 修正案：schemaVersion=4 但 Issue 层残留 page/affectedPages 键同样拒绝——
        否则用例 page 的防御性回退分支会静默复活 v3「issue.page 压过路由 targetPage」语义。"""
        iid = self.decisions['issues'][0]['issueId']
        for stale, value in (('page', 'products/entry/src/main/ets/pages/MainEntry.ets'),
                             ('affectedPages', [])):
            with self.subTest(stale=stale):
                doc = deepcopy(self.decisions)
                doc['issues'][0][stale] = value
                with self.assertRaisesRegex(ValueError, 'v4 已删除字段'):
                    self.generate(doc, issue_ids=[iid])

    def test_fixture_generates_cases_for_every_declared_page(self):
        result = self.generate(self.decisions)
        pages_by_issue = {}
        for case in result['cases']:
            pages_by_issue.setdefault(case['issueId'], set()).add(case['page'])
        for issue in self.decisions['issues']:
            with self.subTest(issue=issue['issueId']):
                self.assertLessEqual(set(issue['pages']), pages_by_issue[issue['issueId']])
        # 双页 Issue 实证（B06-UI-001 浏览历史+我的收藏 / B07-UI-004 条款+隐私详情）：
        # 两页各有用例，且 case.page 唯一来源 = 路由 targetPage（issue.page 已随 v4 删除）。
        dual = {i['issueId'] for i in self.decisions['issues'] if len(i['pages']) == 2}
        self.assertEqual(dual, {'B06-UI-001', 'B07-UI-004'})
        target_pages = {r['routeId']: r.get('targetPage', r['routeId']) for r in self.routes['routes']}
        for case in result['cases']:
            self.assertEqual(case['page'], target_pages[case['routeId']])


class CoverageGateTests(unittest.TestCase):
    """交接 §3.2「每个声明页面至少一个用例」的负例与 fallback 路覆盖。"""

    def setUp(self):
        self.devices = fixture_devices()
        self.sn = self.devices[0]['sn']

    def test_uncovered_declared_page_rejected(self):
        doc = dict(schemaVersion=4, issues=[dict(
            issueId='V4-UNCOVERED', targetForms=['phone'],
            pages=['pages/HomePage.ets', 'pages/ProfilePage.ets'],
            verification=[dict(form='phone', checkId='home-dialog', routeId='R-HOME',
                               check='首页打开弹窗，内容完整且可关闭')])])
        with self.assertRaisesRegex(ValueError, r'V4-UNCOVERED.*ProfilePage'):
            compile_input(doc, SAMPLE_ROUTES, self.devices, [self.sn], APP)

    def test_fallback_issue_with_uncovered_page_rejected(self):
        """review 修正案：无 verification 的回退 Issue 只能从 issue 级 routeId 覆盖一页，
        声明双页时与 verification 路同规拦截（覆盖校验在计划解析之后，两路全覆盖）。"""
        doc = dict(schemaVersion=4, issues=[dict(
            issueId='V4-FALLBACK', targetForms=['phone'], routeId='R-HOME',
            pages=['pages/HomePage.ets', 'pages/ProfilePage.ets'],
            problem='弹窗两页异常', proposal='两页各自验收')])
        with self.assertRaisesRegex(ValueError, r'V4-FALLBACK.*ProfilePage'):
            compile_input(doc, SAMPLE_ROUTES, self.devices, [self.sn], APP)


class AnnotateRoundtripTests(unittest.TestCase):
    def test_annotate_preserves_v4_shape(self):
        doc = read(FIXTURE / 'decisions.json')
        out, audit = annotate(doc)
        self.assertEqual(out['schemaVersion'], 4)
        self.assertTrue(audit)
        for source, annotated in zip(doc['issues'], out['issues']):
            with self.subTest(issue=source['issueId']):
                self.assertEqual(annotated['pages'], source['pages'])
                self.assertNotIn('page', annotated)
                self.assertNotIn('affectedPages', annotated)


class SampleDocTests(unittest.TestCase):
    def test_sample_passes_gate_and_covers_both_pages(self):
        """references/decisions-v4-sample.json（交接 §2 示例具体化）必须过门且双页各有用例——
        样例被回归钉住，联调交付物不会随代码演进漂移。"""
        doc = read(SAMPLE)
        self.assertEqual(doc['schemaVersion'], 4)
        devices = fixture_devices()
        result = compile_input(doc, SAMPLE_ROUTES, devices, [devices[0]['sn']], APP)
        pages_with_cases = {c['page'] for c in result['cases']}
        self.assertEqual(pages_with_cases, {'pages/HomePage.ets', 'pages/ProfilePage.ets'})


if __name__ == '__main__':
    unittest.main()
