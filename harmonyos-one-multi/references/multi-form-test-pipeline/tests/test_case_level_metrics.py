"""v2.2.143 用例维度口径回归：三色卡/通过率按用例分账，检测项口径保留为对照行。

用户裁决 2026-10-27：报告主指标从检测项维度切换到用例维度——
通过/问题/跳过按用例计数，通过率 = 通过用例 ÷（总用例 − 跳过 − 待判定）。
"""
import json
import sys
from pathlib import Path
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'assets' / 'hypium'))
from report_builder import (build_report, case_outcome, case_level_outcome,
                            case_level_counts, collect_run_report,
                            skip_case_reason, skip_category)


def _write_case(root, name, result=None, receipt=None):
    d = Path(root) / 'cases' / name
    d.mkdir(parents=True)
    (d / 'case.json').write_text(json.dumps({'id': name, 'name': name}), encoding='utf-8')
    if result is not None:
        (d / 'result.json').write_text(json.dumps(result), encoding='utf-8')
    if receipt is not None:
        (d / 'execution-receipt.json').write_text(json.dumps(receipt), encoding='utf-8')
    return d


class CaseLevelOutcomeTests(unittest.TestCase):
    def test_buckets(self):
        checks = [
            # 通过：有通过判定且无失败判定（skip 项不拖累用例）
            ({'execution_status': 'executed', 'total': 4, 'passed': 3, 'failed': 0,
              'skipped': 1, 'results': [{'verdict': 'pass'}] * 3 + [{'verdict': 'skip'}]},
             'pass'),
            # 问题：UX 判定未通过
            ({'execution_status': 'executed', 'total': 1, 'passed': 0, 'failed': 1,
              'skipped': 0, 'results': [{'verdict': 'fail'}]}, 'fail'),
            # 问题：形态不可达 = 执行错误 = 真实发现（v2.2.34 精神沿用；v2.3.4
            # 拆分 B 侧：设备在且断点覆盖、页面仍不可达，保持计问题侧）
            ({'execution_status': 'env_mismatch',
              'env_block': {'kind': 'form_unreachable', 'reason': '无折叠设备'}}, 'fail'),
            # 跳过：登录墙（v2.3.4 用户裁决 2026-11-05：fail 改跳过剔分母——
            # v2.2.93 装后门自担语义由「分类可见 + 按分类重测」接替）
            ({'login_wall': True}, 'skip'),
            # 跳过：已登录致检测目标消失（需未登录态；v2.2.98 通道对称改跳过）
            ({'login_state_preempted': True}, 'skip'),
            # 跳过：断点无设备覆盖（v2.2.34 拆分 A 侧：环境前置非真实发现，
            # 如需 LG 断点但只连了双折叠）
            ({'execution_status': 'env_mismatch',
              'env_block': {'kind': 'device_not_connected', 'reason': '无三折叠或平板'}}, 'skip'),
            # 跳过：结构化 skip_reason（执行期叠加标记，与 execution_status 正交）
            ({'execution_status': 'not_executed_gated',
              'skip_reason': 'auth_required'}, 'skip'),
            # review 加固：误记录的 skip 信号不掩盖有效 fail 判定（verdicts 明细
            # 为唯一事实源）——login_wall 与 fail 判定矛盾共存时走 ux_fail 计问题侧
            ({'login_wall': True, 'total': 1, 'failed': 1,
              'results': [{'verdict': 'fail'}]}, 'fail'),
            # 问题：页面不符（导航未达，执行侧归因展示于异常表）
            ({'page_mismatch': 1}, 'fail'),
            # 跳过：门禁（数据不足）
            ({'execution_status': 'not_executed_gated',
              'skip_reason': 'test_data_insufficient', 'total': 1, 'passed': 0,
              'failed': 0, 'skipped': 1, 'results': [{'verdict': 'skip'}]}, 'skip'),
            # 跳过：环境受阻（通道死等非真实发现，v2.2.23 精神剔出分母）
            ({'execution_status': 'env_mismatch',
              'env_block': {'kind': 'rotation_channel_dead'}}, 'skip'),
            # 跳过：全部检测项不适用
            ({'execution_status': 'executed', 'total': 1, 'passed': 0, 'failed': 0,
              'skipped': 1, 'results': [{'verdict': 'skip'}]}, 'skip'),
            # 待判定：判定中断未重判（v2.2.61 精神剔出分母）
            ({'execution_status': 'executed', 'total': 1, 'passed': 0, 'failed': 0,
              'skipped': 0, 'interrupted': 1,
              'results': [{'verdict': 'fail', 'interrupted': True}]}, 'pending'),
            # 通过：仅含建议项（v2.3.8 用户裁决 2026-11-09，配套 ux-judge v2.2.12：
            # 留白 fail+advisory 不构成失败——「通过（附建议）」）
            ({'execution_status': 'executed', 'total': 1, 'passed': 0, 'failed': 0,
              'advised': 1, 'skipped': 0,
              'results': [{'verdict': 'fail', 'advisory': True}]}, 'pass'),
            # 问题：真实 fail 与建议项并存——真实失败主导，建议不掩盖缺陷
            ({'execution_status': 'executed', 'total': 2, 'passed': 0, 'failed': 1,
              'advised': 1, 'skipped': 0,
              'results': [{'verdict': 'fail'},
                          {'verdict': 'fail', 'advisory': True}]}, 'fail'),
        ]
        for result, expected in checks:
            case = {'result': result, 'execution': {}}
            self.assertEqual(case_level_outcome(case), expected, result)

    def test_counts_and_rate(self):
        entries = [
            {'result': {'execution_status': 'executed', 'total': 1, 'passed': 1,
                        'results': [{'verdict': 'pass'}]}, 'execution': {}},
            {'result': {'execution_status': 'executed', 'total': 1, 'failed': 1,
                        'results': [{'verdict': 'fail'}]}, 'execution': {}},
            {'result': {'execution_status': 'not_executed_gated'}, 'execution': {}},
            {'result': {'execution_status': 'executed', 'interrupted': 1,
                        'results': [{'verdict': 'fail', 'interrupted': True}]},
             'execution': {}},
        ]
        c = case_level_counts(entries)
        self.assertEqual((c['pass'], c['fail'], c['skip'], c['pending']), (1, 1, 1, 1))
        self.assertEqual(c['judged'], 2)
        self.assertEqual(c['pass_rate'], 50.0)

    def test_advisory_only_case_counts_as_pass(self):
        # v2.3.8：仅含建议项（advisory fail）的用例归通过桶——「通过（附建议）」
        # 的四桶对偶面：分母含它、算通过（用户裁决 2026-11-09）
        entries = [
            {'result': {'execution_status': 'executed', 'total': 1, 'passed': 0,
                        'failed': 0, 'advised': 1, 'skipped': 0,
                        'results': [{'verdict': 'fail', 'advisory': True}]},
             'execution': {}},
        ]
        c = case_level_counts(entries)
        self.assertEqual((c['pass'], c['fail'], c['skip'], c['pending']), (1, 0, 0, 0))
        self.assertEqual(c['pass_rate'], 100.0)


class SkipCategoryTests(unittest.TestCase):
    """v2.3.4 跳过分类体系（用户裁决 2026-11-05）：4 类 + 其他。

    结构化信号（skip_reason 枚举 / login_wall / login_state_preempted /
    env_block.kind=device_not_connected）优先；存量 run 自由文本 reason 走
    关键词兜底（run-20261104 真实数据磨准，登录类优先于数据类）。"""

    def test_structured_signals(self):
        checks = [
            ({'skip_reason': 'auth_required'}, 'auth_required'),
            ({'skip_reason': 'anonymous_required'}, 'anonymous_required'),
            ({'skip_reason': 'device_not_connected'}, 'device_not_connected'),
            ({'skip_reason': 'test_data_insufficient'}, 'test_data_insufficient'),
            ({'skip_reason': 'other'}, 'other'),
            ({'login_wall': True}, 'auth_required'),
            ({'login_state_preempted': True}, 'anonymous_required'),
            ({'execution_status': 'env_mismatch',
              'env_block': {'kind': 'device_not_connected'}}, 'device_not_connected'),
            ({'execution_status': 'not_executed_gated',
              'skip_reason': 'test_data_insufficient',
              'reason': '列表无数据'}, 'test_data_insufficient'),
        ]
        for result, expected in checks:
            case = {'result': result, 'execution': {}}
            self.assertEqual(skip_category(case), expected, result)

    def test_binding_unavailable_derivation(self):
        # review 加固：生成器确定性信号 executionBinding.status=unavailable
        # （断点无设备覆盖）→ 需连接设备——agent 未写 skip_reason、reason 无
        # 关键词时兜底，生成期门禁 skip 的分类行带设备重测建议
        case = {'result': {'execution_status': 'not_executed_gated',
                           'exec_result': {'reason': '无三折叠设备覆盖 LG 断点'}},
                'execution': {},
                'executionBinding': {'status': 'unavailable',
                                     'reason': '无三折叠或平板'}}
        self.assertEqual(case_outcome(case)[0], 'skip')
        self.assertEqual(skip_category(case), 'device_not_connected')
        # 有结构化 skip_reason 时 agent 信号优先于绑定推导
        case2 = {**case, 'result': {**case['result'],
                                    'skip_reason': 'auth_required'}}
        self.assertEqual(skip_category(case2), 'auth_required')

    def test_legacy_reason_keywords(self):
        checks = [
            # 「需登录后才有数据」是登录问题不是数据问题——登录类优先
            ('需登录后才有数据；未登录无内容列表可判', 'auth_required'),
            ('isLogin=false 分流到登录页', 'auth_required'),
            ('route-map 声明该路由需已登录', 'auth_required'),
            ('列表仅含 1 条示例数据，不足 3 条', 'test_data_insufficient'),
            ('静态分析意图，无布局树可判', 'other'),
        ]
        for reason, expected in checks:
            case = {'result': {'execution_status': 'not_executed_gated',
                               'exec_result': {'reason': reason}}, 'execution': {}}
            self.assertEqual(skip_category(case), expected, reason)

    def test_reason_extraction_layers(self):
        # 提取优先级：result.reason → exec_result.reason → 首个 skip 项
        # reason → case_outcome 展示文案兜底
        self.assertEqual(skip_case_reason(
            {'result': {'reason': 'A'}, 'execution': {}}), 'A')
        self.assertEqual(skip_case_reason(
            {'result': {'exec_result': {'reason': 'B'}}, 'execution': {}}), 'B')
        self.assertEqual(skip_case_reason(
            {'result': {'skipped': 1,
                        'results': [{'verdict': 'skip', 'reason': 'C'}]},
             'execution': {}}), 'C')
        self.assertEqual(skip_case_reason(
            {'result': {'skipped': 1, 'results': [{'verdict': 'skip'}]},
             'execution': {}}), '所有已返回检测项均不适用')


class ReportRenderTests(unittest.TestCase):
    @staticmethod
    def _fixture_run(root):
        # 检测项口径预期：total 8（含形态错误 1）/ 通过 4 / 问题 1 / 跳过 2 / 中断 1
        # / v1 跳过剔出分母 1 → 检测项通过率 4/6 ≈ 66.7%；
        # 用例口径预期：通过 2 / 问题 2 / 跳过 3 / 待判定 1 → 2/4 = 50.0%
        _write_case(root, 'ADAPT-PASS-1', {'execution_status': 'executed', 'total': 1,
                   'passed': 1, 'failed': 0, 'skipped': 0,
                   'results': [{'verdict': 'pass', 'reason': 'ok'}]},
                   {'status': 'executed'})
        _write_case(root, 'ADAPT-PASS-2-MIXED', {'execution_status': 'executed', 'total': 3,
                   'passed': 3, 'failed': 0, 'skipped': 1,
                   'results': [{'verdict': 'pass'}, {'verdict': 'pass'}, {'verdict': 'skip'}]},
                   {'status': 'executed'})
        _write_case(root, 'ADAPT-FAIL-1', {'execution_status': 'executed', 'total': 1,
                   'passed': 0, 'failed': 1, 'skipped': 0,
                   'results': [{'verdict': 'fail', 'reason': '布局越界'}]},
                   {'status': 'executed'})
        _write_case(root, 'ADAPT-ERR-FORM', {'execution_status': 'env_mismatch', 'total': 1,
                   'passed': 0, 'failed': 0, 'skipped': 0,
                   'env_block': {'kind': 'form_unreachable', 'reason': '无折叠设备'}})
        _write_case(root, 'ADAPT-GATE-1', {'execution_status': 'not_executed_gated',
                   'skip_reason': 'test_data_insufficient', 'total': 1, 'passed': 0,
                   'failed': 0, 'skipped': 1, 'results': [{'verdict': 'skip'}]})
        _write_case(root, 'ADAPT-ENV-1', {'execution_status': 'env_mismatch', 'total': 1,
                   'passed': 0, 'failed': 0, 'skipped': 0,
                   'env_block': {'kind': 'rotation_channel_dead', 'reason': '通道死'}})
        _write_case(root, 'ADAPT-SKIP-1', {'execution_status': 'executed',
                   'schema_version': 'ux-judge.result/v1', 'total': 1,
                   'passed': 0, 'failed': 0, 'skipped': 1,
                   'results': [{'verdict': 'skip'}]},
                   {'status': 'executed'})
        _write_case(root, 'ADAPT-INT-1', {'execution_status': 'executed', 'total': 1,
                   'passed': 0, 'failed': 0, 'skipped': 0, 'interrupted': 1,
                   'results': [{'verdict': 'fail', 'interrupted': True}]},
                   {'status': 'executed'})

    def test_case_level_cards_and_item_reference(self):
        with tempfile.TemporaryDirectory() as root:
            self._fixture_run(root)
            html = build_report(root, 'Case level')
            # 新标签（用户指定文案）
            self.assertIn('生成 / 实执行(测试用例)', html)
            self.assertIn('用例通过率（跳过用例剔出分母）', html)
            self.assertIn('通过 / 问题 / 跳过（适配内容用例） / 待判定', html)
            # 旧检测项口径标签退场
            self.assertNotIn('通过率（分母含形态错误）', html)
            # 用例口径数字：2/2/3 + 待判定 1，通过率 50.0% = 2 ÷ (8−3−1)
            self.assertIn('50.0%', html)
            self.assertIn('通过 2 / 计分 4', html)
            self.assertIn('待判定 1 例不计分母', html)
            # v2.4.5：三色卡副行统一为一句口径说明（用例维度主口径 50.0%），
            # 拆分行与检测项对照行退役
            self.assertIn('适配内容通过率 50.0% · UX检测不计入，单独卡片呈现', html)
            self.assertIn('检测项判定（实执行+形态错误）', html)
            self.assertNotIn('检测项对照：', html)
            self.assertNotIn('UX判定未通过 1 · 执行失败或受阻 1', html)
            # v2.3.4：跳过行按分类拆行（GATE-1→数据不满足；SKIP-1→其他；
            # ENV-1 环境受阻按展示层归因留在执行失败行、桶口径仍为跳过）
            self.assertIn('跳过·数据不满足（1）', html)
            self.assertIn('跳过·其他（1）', html)
            self.assertIn('悬停看跳过分类与原因', html)
            # 药丸悬停 = 逐例真实 reason（data-tip 深色浮层）；行头悬停 = 分类说明
            self.assertIn('data-tip="测试数据不足，无法验证"', html)
            self.assertIn('data-tip="页面到达但被测数据缺失，无法验证检查要求。重测前置：准备测试数据。"', html)
            # 跳过用例明细卡归因 = 分类·真实 reason
            self.assertIn('归因：数据不满足·测试数据不足，无法验证', html)
            # 报告不携带版本号记账与口径定义文案（用户裁决 2026-10-27 复议）
            self.assertNotIn('v2.2.143 口径', html)
            self.assertNotIn('精神沿用', html)
            # 执行结果分节仍按 case_outcome 展示（环境受阻在异常表，不在问题表）
            self.assertIn('执行与判定异常', html)

    def test_supplementary_mode_adapt_rows_only(self):
        with tempfile.TemporaryDirectory() as root:
            sup = {'schema': 'onemulti.supplementary-health/v1', 'healthItemIds': ['UX-H-01']}
            _write_case(root, 'ADAPT-SUP-1', {'execution_status': 'executed', 'total': 2,
                       'passed': 1, 'failed': 1, 'skipped': 0,
                       'supplementary_health': sup,
                       'results': [{'item_id': 'B01-CP1', 'verdict': 'pass'},
                                   {'item_id': 'UX-H-01', 'verdict': 'fail'}]},
                       {'status': 'executed'})
            (Path(root) / '03-ux-health-report.json').write_text(json.dumps(
                {'health_summary': {'pass': 0, 'fail': 1},
                 'adapt_summary': {'pass': 1, 'fail': 0}}), encoding='utf-8')
            html = build_report(root, 'Supplementary')
            self.assertIn('适配内容用例通过率（跳过用例剔出分母）', html)
            # Health 附加行 fail 不拖累 Adapt 用例口径：1 通过用例 / 1 = 100%
            self.assertIn('100.0%', html)
            self.assertIn('通过 1 / 计分 1', html)
            # v2.4.5：三色卡统一形式——健康模式同款口径句（clc 用例维度主口径）
            self.assertIn('适配内容通过率 100.0% · UX检测不计入，单独卡片呈现', html)

    def test_problem_card_colors_and_empty_side_collapse(self):
        # v2.3.12：问题用例卡有数红显带跳转、零值绿显无跳转；空侧明细块与
        # 导航子链接折叠；零值 LLM 卡与已删的 hypium 耗时卡不渲染
        with tempfile.TemporaryDirectory() as root:
            self._fixture_run(root)
            html = build_report(root, 'v2312')
            # 适配内容侧 1 例问题（FAIL-1 有效失败判定；形态错误/中断用例归
            # 「执行与判定异常」表不进问题明细——v2.2.34 语义保持）→ 红显 + 数字跳转
            self.assertIn('<a class="jump" href="#fail-tbl-adapt">1</a>', html)
            self.assertIn('点击数字跳转明细表', html)
            # UX检测侧无问题（fixture 无 HEALTH 用例）→ 绿显 0、副行「无问题」、无跳转
            self.assertIn('<div class="k">UX检测问题用例</div><div class="v pass">0</div>'
                          '<div class="k">无问题</div>', html)
            # 空侧明细块折叠：「无问题用例」占位行退场、锚点与导航子链接不渲染
            self.assertIn('id="fail-tbl-adapt"', html)
            self.assertNotIn('fail-tbl-uxh', html)
            self.assertIn('<a href="#fail-tbl-adapt">适配内容问题（1）</a>', html)
            self.assertNotIn('UX检测问题（', html)
            self.assertNotIn('无问题用例', html)
            # 头部计数保留空侧 0，跳转提示句在有目标侧时保留
            self.assertIn('适配内容 1 + UX检测 0 · 总览卡片数字点击跳转至此', html)
            # 零值/删除卡：fixture 无判定 latency 与 03 tokens_total
            self.assertNotIn('LLM 判定总耗时', html)
            self.assertNotIn('LLM token 消耗', html)
            self.assertNotIn('hypium 执行总耗时', html)

    def test_all_green_zero_state_header_only(self):
        # v2.3.12：两侧全零 → 模块三仅头部计数（无明细块/占位行/跳转提示），
        # 双问题卡绿显无跳转，导航问题子链接整组隐藏
        with tempfile.TemporaryDirectory() as root:
            _write_case(root, 'ADAPT-A1', {'execution_status': 'executed', 'total': 1,
                       'passed': 1, 'failed': 0, 'skipped': 0,
                       'results': [{'item_id': 'B01', 'verdict': 'pass', 'reason': 'ok'}]},
                       {'status': 'executed'})
            _write_case(root, 'HEALTH-H1', {'execution_status': 'executed', 'total': 1,
                       'passed': 1, 'failed': 0, 'skipped': 0,
                       'results': [{'item_id': 'UX-H-03', 'verdict': 'pass', 'reason': 'ok'}]},
                       {'status': 'executed'})
            html = build_report(root, 'v2312')
            self.assertIn('适配内容 0 + UX检测 0</span></h2>', html)
            self.assertNotIn('总览卡片数字点击跳转至此', html)
            self.assertNotIn('id="fail-tbl', html)
            self.assertNotIn('href="#fail-tbl-adapt"', html)
            self.assertNotIn('href="#fail-tbl-uxh"', html)
            self.assertEqual(html.count('<div class="v pass">0</div>'), 2)
            self.assertNotIn('无问题用例', html)
            self.assertNotIn('适配内容问题（', html)
            self.assertNotIn('UX检测问题（', html)

    def test_llm_cards_zero_hidden_and_data_present(self):
        # v2.3.12：LLM 两卡零值不渲染——判定 latency 与 03 tokens_total 各自独立驱动
        with tempfile.TemporaryDirectory() as root:
            _write_case(root, 'ADAPT-F1', {'execution_status': 'executed', 'total': 1,
                       'passed': 0, 'failed': 1, 'skipped': 0,
                       'results': [{'item_id': 'B01', 'verdict': 'fail',
                                    'reason': '越界', 'latency_ms': 1500}]},
                       {'status': 'executed'})
            html = build_report(root, 'v2312')
            self.assertIn('LLM 判定总耗时', html)
            self.assertIn('1.5s', html)
            self.assertNotIn('LLM token 消耗', html)   # 03 未写 tokens_total → 零值隐藏
            (Path(root) / '03-ux-health-report.json').write_text(json.dumps(
                {'tokens_total': {'prompt_tokens': 100, 'completion_tokens': 50,
                                  'total_tokens': 150}}), encoding='utf-8')
            html = build_report(root, 'v2312')
            self.assertIn('LLM token 消耗', html)
            self.assertIn('150（输入 100 / 输出 50）', html)


class CollectRunReportHealthWiringTests(unittest.TestCase):
    """v2.2.144 接线：collect_run_report 分区补写 03 健康汇总（main 版 llm_judge 语义）。

    健康行位于独立 HEALTH Case 的 case.json supplementaryHealth 标记（goal-driven
    架构），partition 需带 case 参数；无健康行不写字段、pass_rate 保持用例口径。
    """

    @staticmethod
    def _gda_case(root, name, items, verdicts, marker=False):
        d = Path(root) / 'cases' / name
        d.mkdir(parents=True)
        case = {'caseId': name, 'detectionItems': [{'itemId': i} for i in items]}
        if marker:
            case['supplementaryHealth'] = {'schema': 'onemulti.supplementary-health/v1',
                                           'healthItemIds': list(items), 'excluded': {}}
            case['healthEvidenceSet'] = {'schema': 'onemulti.health-evidence/v1'}
        (d / 'case.json').write_text(json.dumps(case), encoding='utf-8')
        (d / 'captures.json').write_text(json.dumps(
            [{'capture_id': 'c1', 'screenshot': 's.png', 'layout_tree': 't.json'}]), encoding='utf-8')
        (d / 's.png').write_bytes(b'img')
        (d / 't.json').write_text('{}', encoding='utf-8')
        (d / 'result.json').write_text(json.dumps(
            {'case_id': name, 'judgment_status': 'completed', 'execution_status': 'executed',
             'total': len(items), 'passed': sum(v == 'pass' for v in verdicts),
             'failed': sum(v == 'fail' for v in verdicts),
             'skipped': sum(v == 'skip' for v in verdicts),
             'schema_version': 'ux-judge.result/v1',
             'results': [{'item_id': i, 'verdict': v} for i, v in zip(items, verdicts)]}), encoding='utf-8')

    def test_health_rows_write_summaries_and_rewrite_rate(self):
        with tempfile.TemporaryDirectory() as root:
            self._gda_case(root, 'ADAPT-A1', ['ADAPT-1'], ['pass'])
            self._gda_case(root, 'HEALTH-H1', ['UX-H-03', 'UX-H-06'], ['pass', 'skip'], marker=True)
            report = collect_run_report(root)
            self.assertEqual(report['adapt_summary'],
                             {'pass': 1, 'fail': 0, 'skip': 0, 'blocked': 0, 'interrupted': 0,
                              'advised': 0, 'total': 1, 'verdict': 'pass'})
            self.assertEqual(report['health_summary']['pass'], 1)
            self.assertEqual(report['health_summary']['skip'], 1)
            self.assertEqual(report['health_summary']['total'], 2)
            # main 语义：健康模式下 pass_rate 重写为 Adapt 项维度口径
            self.assertEqual(report['pass_rate'], 100.0)

    def test_adapt_only_run_keeps_case_dimension_rate(self):
        with tempfile.TemporaryDirectory() as root:
            self._gda_case(root, 'ADAPT-A1', ['ADAPT-1'], ['pass'])
            self._gda_case(root, 'ADAPT-A2', ['ADAPT-2'], ['fail'])
            report = collect_run_report(root)
            self.assertNotIn('adapt_summary', report)
            self.assertNotIn('health_summary', report)
            self.assertEqual(report['pass_rate'], 50.0)

    def test_advisory_only_health_case_status_pass(self):
        # v2.3.8 建议级：仅含建议项（fail+advisory）的 HEALTH 用例 status=pass、
        # health_summary 单列 advised 不计 fail；Adapt 通过率口径不受影响
        with tempfile.TemporaryDirectory() as root:
            self._gda_case(root, 'ADAPT-A1', ['ADAPT-1'], ['pass'])
            self._gda_case(root, 'HEALTH-H1', ['UX-H-01'], ['fail'], marker=True)
            rp = Path(root) / 'cases' / 'HEALTH-H1' / 'result.json'
            data = json.loads(rp.read_text(encoding='utf-8'))
            data['results'][0]['advisory'] = True
            data['failed'] = 0
            data['advised'] = 1
            rp.write_text(json.dumps(data), encoding='utf-8')
            report = collect_run_report(root)
            by_id = {c['caseId']: c for c in report['cases']}
            self.assertEqual(by_id['HEALTH-H1']['status'], 'pass')
            self.assertEqual(report['health_summary']['advised'], 1)
            self.assertEqual(report['health_summary']['fail'], 0)
            self.assertEqual(report['pass_rate'], 100.0)

    def test_integrity_recompute_respects_advisory(self):
        # v2.3.8 加固（A/B 实证发现）：INTEGRITY 重算（顶层 vs verdicts 明细）
        # 补 advisory 口径——顶层 failed=0/advised=1（v2.2.12 落盘口径）与明细
        # 重算一致，不误报失配；04 渲染携带「建议修改」
        import contextlib
        import io
        with tempfile.TemporaryDirectory() as root:
            self._gda_case(root, 'ADAPT-A1', ['ADAPT-1'], ['pass'])
            self._gda_case(root, 'HEALTH-H1', ['UX-H-01'], ['fail'], marker=True)
            rp = Path(root) / 'cases' / 'HEALTH-H1' / 'result.json'
            data = json.loads(rp.read_text(encoding='utf-8'))
            data['results'][0]['advisory'] = True
            data['failed'] = 0
            data['advised'] = 1
            rp.write_text(json.dumps(data), encoding='utf-8')
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                html = build_report(root, 't')
            self.assertNotIn('INTEGRITY_WARN', buf.getvalue())
            self.assertIn('建议修改', html)

    def test_advisory_only_case_passes_card_case_rate(self):
        # v2.4.5：三色卡口径句取用例维度主口径（clc）——检测项对照行退役后
        # 03 顶层 pass_rate 不再进 04 展示；本用例保留 v2.3.8 行为锚：仅含建议项
        # 的用例归「通过」（case_outcome），不拖累卡片通过率（2/2=100.0%）；
        # 用例明细卡 meta 行建议计数照常渲染（存量 run 无 advised 键零噪音）。
        with tempfile.TemporaryDirectory() as root:
            self._gda_case(root, 'ADAPT-A1', ['ADAPT-1'], ['pass'])
            self._gda_case(root, 'HEALTH-H1', ['UX-H-01'], ['fail'], marker=True)
            rp = Path(root) / 'cases' / 'HEALTH-H1' / 'result.json'
            data = json.loads(rp.read_text(encoding='utf-8'))
            data['results'][0]['advisory'] = True
            data['failed'] = 0
            data['advised'] = 1
            rp.write_text(json.dumps(data), encoding='utf-8')
            import contextlib
            import io
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                html = build_report(root, 't')
            self.assertNotIn('INTEGRITY_WARN', buf.getvalue())
            self.assertIn('适配内容通过率 100.0% · UX检测不计入，单独卡片呈现', html)
            self.assertIn('建议修改 1（不构成失败）', html)  # 用例明细卡 meta 行建议计数


if __name__ == '__main__':
    unittest.main()
