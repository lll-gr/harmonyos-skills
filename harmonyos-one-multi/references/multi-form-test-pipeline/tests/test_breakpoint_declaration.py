"""断点/姿态声明穿刺（P0）：v2.3.2 家族态表、validate 自洽校验、执行期消费、序列与合并。

蓝本：breakpoint-declaration-probe.md 3.3 映射表 + 6 测试计划（v2.3.2 家族态表修订）。
要点：映射为独立纯函数（零设备依赖）；M1 直译优先，无声明回退形态默认档
（默认 = 该形态/家族在该方向的最大可达档）；unavailable 显性占位（覆盖缺口可见，不静默缩水）。
"""
import json
from pathlib import Path
import unittest

from assets.hypium.generate_cases import compile_input, expand_declared_breakpoints
from assets.hypium.device_capabilities import DEFAULT_REGISTRY

APP = dict(bundleName='test.decl', abilityName='EntryAbility')
LEGACY_TARGET_KEYS = {'id', 'breakpoint', 'checkKey', 'routeId', 'checkId', 'sourceForms', 'requirement', 'source'}


def routes():
    return dict(routes=[dict(routeId='R1', targetPage='pages/decl.ets', steps=[dict(action='open')])])


def plan(**overrides):
    base = dict(form='foldable', checkId='c1', routeId='R1', check='各形态下页面布局与控件完整')
    base.update(overrides)
    return base


def decisions(*plans):
    return dict(schemaVersion=4, issues=[dict(issueId='I1', targetForms=['foldable'],
                                               pages=['pages/decl.ets'], verification=list(plans))])


def registry(with_expanded_landscape=False):
    """测试设备表：三折 expanded·landscape 可控（补录前/后对照），其余结构沿用真表。"""
    reg = json.loads(DEFAULT_REGISTRY.read_text(encoding='utf-8'))
    md = [{'foldState': 'expanded', 'orientation': 'portrait'}, {'foldState': 'full', 'orientation': 'portrait'}]
    if with_expanded_landscape:
        md.insert(1, {'foldState': 'expanded', 'orientation': 'landscape'})
    reg['breakpoint_models'] = {
        'HUAWEI Mate X5': dict(profileId='standard', deviceType='foldable', foldFamily='standard',
                               productModels=['ALT-AL10'],
                               breakpoints={'sm': [{'foldState': 'folded', 'orientation': 'portrait'}],
                                            'md': [{'foldState': 'expanded', 'orientation': 'portrait'},
                                                   {'foldState': 'expanded', 'orientation': 'landscape'}]}),
        'HUAWEI Pura X Max': dict(profileId='wide', deviceType='foldable', foldFamily='wide',
                                  productModels=['HOP-AL00'],
                                  breakpoints={'sm': [{'foldState': 'folded', 'orientation': 'portrait'}],
                                               'md': [{'foldState': 'expanded', 'orientation': 'portrait'}],
                                               'lg': [{'foldState': 'expanded', 'orientation': 'landscape'}]}),
        'HUAWEI Mate XT': dict(profileId='trifold', deviceType='foldable', foldFamily='trifold',
                               productModels=['GRL-AL10'],
                               breakpoints={'sm': [{'foldState': 'folded', 'orientation': 'portrait'}],
                                            'md': md,
                                            'lg': [{'foldState': 'full', 'orientation': 'landscape'}]}),
        'HUAWEI MatePad Pro': dict(profileId='tablet', deviceType='tablet', productModels=['XYAO-W00'],
                                   breakpoints={'md': [{'orientation': 'portrait'}],
                                                'lg': [{'orientation': 'landscape'}]}),
    }
    return reg


def generate(dec, devices, reg='default'):
    return compile_input(dec, routes(), devices, [d['sn'] for d in devices], APP,
                         registry=None if reg == 'real' else (registry() if reg == 'default' else reg))


def x5(sn='x5'):
    return dict(sn=sn, product='HUAWEI Mate X5', model='ALT-AL10')


def wide(sn='wide'):
    return dict(sn=sn, product='HUAWEI Pura X Max', model='HOP-AL00')


def tri(sn='tri'):
    return dict(sn=sn, product='HUAWEI Mate XT', model='GRL-AL10')


def tab(sn='tab'):
    return dict(sn=sn, product='HUAWEI MatePad Pro', model='XYAO-W00')


def targets_of(result):
    return result['coverage']['requirements'][0]['targets']


def breakpoints_of(result):
    return [t['breakpoint'] for t in targets_of(result)]


class DirectTranslationTests(unittest.TestCase):
    """M1 直译路径：breakpoint / breakpoints 直接定断点，姿态声明透传为约束。"""

    def test_01_single_breakpoint_direct_translation(self):
        result = generate(decisions(plan(form='tablet', breakpoint='lg')), [tab()])
        self.assertEqual(breakpoints_of(result), ['lg'])
        self.assertEqual(targets_of(result)[0]['id'], 'v1-lg')
        case = result['cases'][0]
        self.assertEqual(case['deviceState'].get('orientation'), 'landscape')
        self.assertEqual(case['device_sn'], 'tab')

    def test_02_candidate_array_preserved_in_order(self):
        result = generate(decisions(plan(breakpoints=['md', 'lg'])), [wide()])
        self.assertEqual(breakpoints_of(result), ['md', 'lg'])
        self.assertEqual([t['id'] for t in targets_of(result)], ['v1-md', 'v1-lg'])
        states = {c['verifyStates'][0]['breakpoint']: c['deviceState'] for c in result['cases']}
        self.assertEqual(states['md'].get('foldState'), 'expanded')
        self.assertEqual(states['lg'].get('orientation'), 'landscape')

    def test_03_no_declaration_falls_back_to_form_default(self):
        """回归锚：无声明 = 形态默认档（foldable → md），target 字段集与旧枚举完全一致。"""
        result = generate(decisions(plan()), [tri()])
        self.assertEqual(breakpoints_of(result), ['md'])
        for target in targets_of(result):
            self.assertEqual(set(target), LEGACY_TARGET_KEYS)
        self.assertEqual(len(result['cases']), 1)

    def test_04_direct_out_of_form_scope_rejected(self):
        with self.assertRaisesRegex(ValueError, '断点范围'):
            generate(decisions(plan(form='phone', breakpoint='lg')), [x5()])
        with self.assertRaisesRegex(ValueError, '断点范围'):
            generate(decisions(plan(form='tablet', breakpoint='xl')), [tab()])

    def test_05_declaration_structure_validation(self):
        cases = [
            (dict(breakpoint='lg', breakpoints=['md']), '互斥'),
            (dict(breakpoints=[]), '非空字符串数组'),
            (dict(breakpoints=['md', 1]), '非空字符串数组'),
            (dict(breakpoints=['md', 'md']), '不得重复'),
            (dict(breakpoint=5), '必须为字符串'),
        ]
        for overrides, message in cases:
            with self.subTest(overrides=overrides):
                with self.assertRaisesRegex(ValueError, message):
                    generate(decisions(plan(**overrides)), [wide()])

    def test_06_unreachable_declared_breakpoint_materializes_unavailable(self):
        result = generate(decisions(plan(form='tablet', breakpoint='lg')), [x5()])
        self.assertEqual(result['coverage']['assignments'], [])
        self.assertEqual(len(result['coverage']['unavailable']), 1)
        case = result['cases'][0]
        self.assertEqual(case['executionBinding']['status'], 'unavailable')
        self.assertNotIn('device_sn', case)
        self.assertEqual(case['deviceState'], {})

    def test_07_progressive_split_sequence_end_to_end(self):
        """D1 拆条：三档递进各带声明与专属文案，sequenceId 串成前后对比。"""
        dec = decisions(
            plan(foldState='folded', checkId='c1-sm', check='折叠态列表单列完整',
                 sequenceId='fold-steps', sequenceOrder=0),
            plan(foldState='expanded', checkId='c1-md', check='双屏档双列布局',
                 sequenceId='fold-steps', sequenceOrder=1),
            plan(foldState='full', orientation='landscape', foldKind='trifold', checkId='c1-lg',
                 check='三折叠全展开三栏布局', sequenceId='fold-steps', sequenceOrder=2))
        result = generate(dec, [tri()])
        self.assertEqual(result['coverage']['unavailable'], [])
        self.assertEqual(len(result['cases']), 1)
        case = result['cases'][0]
        self.assertEqual([s['breakpoint'] for s in case['verifyStates']], ['sm', 'md', 'lg'])
        for number, state in enumerate(case['verifyStates']):
            self.assertEqual(state['sequenceId'], 'fold-steps')
            self.assertEqual(state['sequenceOrder'], number)
        self.assertIn('折叠态列表单列完整', case['expected_result'])
        self.assertIn('全展开三栏布局', case['expected_result'])
        self.assertEqual(case['device_sn'], 'tri')

    def test_08_composite_form_scope_for_direct_translation(self):
        result = generate(decisions(plan(form='fold-expanded', breakpoint='md')), [tri()])
        self.assertEqual(breakpoints_of(result), ['md'])
        with self.assertRaisesRegex(ValueError, '断点范围'):
            generate(decisions(plan(form='fold-expanded', breakpoint='lg')), [tri()])


class MappingTableTests(unittest.TestCase):
    """v2.3.2 家族态表（普通/未声明家族行）：纯函数直测，零设备/registry 依赖。"""

    def expand(self, form, **declaration):
        return expand_declared_breakpoints(form, declaration)

    def test_09_unfolded_maps_to_expanded_family_without_constraint(self):
        self.assertEqual(self.expand('foldable', foldState='unfolded'), [('md', {})])

    def test_10_folded_and_form_fallbacks(self):
        self.assertEqual(self.expand('foldable', foldState='folded'), [('sm', {'foldState': 'folded'})])
        self.assertEqual(self.expand('foldable'), [('md', {})])
        self.assertEqual(self.expand('phone'), [('sm', {})])

    def test_11_unfolded_with_orientation(self):
        self.assertEqual(self.expand('foldable', foldState='unfolded', orientation='portrait'),
                         [('md', {'orientation': 'portrait'})])
        self.assertEqual(self.expand('foldable', foldState='unfolded', orientation='landscape'),
                         [('md', {'orientation': 'landscape'})])

    def test_12_expanded_variants(self):
        self.assertEqual(self.expand('foldable', foldState='expanded'), [('md', {'foldState': 'expanded'})])
        self.assertEqual(self.expand('foldable', foldState='expanded', orientation='landscape'),
                         [('md', {'foldState': 'expanded', 'orientation': 'landscape'})])
        self.assertEqual(self.expand('foldable', foldState='expanded', orientation='portrait'),
                         [('md', {'foldState': 'expanded', 'orientation': 'portrait'})])

    def test_13_full_variants(self):
        """普通折叠 full 物理同态、归并展开系：一律 md（约束仍透传 full，执行期筛设备）。"""
        self.assertEqual(self.expand('foldable', foldState='full'),
                         [('md', {'foldState': 'full'})])
        self.assertEqual(self.expand('foldable', foldState='full', orientation='portrait'),
                         [('md', {'foldState': 'full', 'orientation': 'portrait'})])
        self.assertEqual(self.expand('foldable', foldState='full', orientation='landscape'),
                         [('md', {'foldState': 'full', 'orientation': 'landscape'})])

    def test_14_tablet_orientation_words(self):
        self.assertEqual(self.expand('tablet', orientation='portrait'), [('md', {'orientation': 'portrait'})])
        self.assertEqual(self.expand('tablet', orientation='landscape'), [('lg', {'orientation': 'landscape'})])
        self.assertEqual(self.expand('tablet'), [('lg', {})])

    def test_15_phone_orientation_word(self):
        self.assertEqual(self.expand('phone', orientation='portrait'), [('sm', {'orientation': 'portrait'})])
        self.assertEqual(self.expand('phone', orientation='landscape'), [('sm', {'orientation': 'landscape'})])


class FamilyTableTests(unittest.TestCase):
    """v2.3.2 家族态表：foldKind × foldState × orientation → 断点（默认 = 该家族最大可达档）。"""

    def expand(self, form, **declaration):
        return expand_declared_breakpoints(form, declaration)

    def test_29_wide_inner_screen_rows(self):
        """阔折叠内屏（expanded）：竖 md / 横 lg / 未指 lg；full 物理同态归并。"""
        self.assertEqual(self.expand('foldable', foldKind='wide', foldState='expanded'),
                         [('lg', {'foldState': 'expanded'})])
        self.assertEqual(self.expand('foldable', foldKind='wide', foldState='expanded', orientation='portrait'),
                         [('md', {'foldState': 'expanded', 'orientation': 'portrait'})])
        self.assertEqual(self.expand('foldable', foldKind='wide', foldState='expanded', orientation='landscape'),
                         [('lg', {'foldState': 'expanded', 'orientation': 'landscape'})])
        self.assertEqual(self.expand('foldable', foldKind='wide', foldState='full', orientation='landscape'),
                         [('lg', {'foldState': 'full', 'orientation': 'landscape'})])

    def test_30_wide_no_state_max_tier(self):
        """只声明阔折叠家族：竖 md / 横 lg / 未指 lg。"""
        self.assertEqual(self.expand('foldable', foldKind='wide'), [('lg', {})])
        self.assertEqual(self.expand('foldable', foldKind='wide', orientation='portrait'),
                         [('md', {'orientation': 'portrait'})])
        self.assertEqual(self.expand('foldable', foldKind='wide', orientation='landscape'),
                         [('lg', {'orientation': 'landscape'})])

    def test_31_trifold_dual_screen_rows(self):
        """三折叠双屏（expanded）：横竖一律 md；unfolded 宽集合词按双屏语义取档且不带约束。"""
        self.assertEqual(self.expand('foldable', foldKind='trifold', foldState='expanded'),
                         [('md', {'foldState': 'expanded'})])
        self.assertEqual(self.expand('foldable', foldKind='trifold', foldState='expanded', orientation='portrait'),
                         [('md', {'foldState': 'expanded', 'orientation': 'portrait'})])
        self.assertEqual(self.expand('foldable', foldKind='trifold', foldState='expanded', orientation='landscape'),
                         [('md', {'foldState': 'expanded', 'orientation': 'landscape'})])
        self.assertEqual(self.expand('foldable', foldKind='trifold', foldState='unfolded'),
                         [('md', {})])

    def test_32_trifold_full_rows(self):
        """三折叠全展（full）：竖 md / 横 lg / 未指 lg。"""
        self.assertEqual(self.expand('foldable', foldKind='trifold', foldState='full'),
                         [('lg', {'foldState': 'full'})])
        self.assertEqual(self.expand('foldable', foldKind='trifold', foldState='full', orientation='portrait'),
                         [('md', {'foldState': 'full', 'orientation': 'portrait'})])
        self.assertEqual(self.expand('foldable', foldKind='trifold', foldState='full', orientation='landscape'),
                         [('lg', {'foldState': 'full', 'orientation': 'landscape'})])

    def test_33_trifold_no_state_max_tier(self):
        """只声明三折叠家族：竖 md / 横 lg / 未指 lg（与本表默认模型一致）。"""
        self.assertEqual(self.expand('foldable', foldKind='trifold'), [('lg', {})])
        self.assertEqual(self.expand('foldable', foldKind='trifold', orientation='portrait'),
                         [('md', {'orientation': 'portrait'})])
        self.assertEqual(self.expand('foldable', foldKind='trifold', orientation='landscape'),
                         [('lg', {'orientation': 'landscape'})])


class DirectionOnlyMappingTests(unittest.TestCase):
    """仅方向词（无 foldState）：普通折叠横竖一律 md；阔折叠/三折叠竖 md / 横 lg（最大可达档）。"""

    def test_27_foldable_direction_only_words(self):
        self.assertEqual(expand_declared_breakpoints('foldable', {'orientation': 'portrait'}),
                         [('md', {'orientation': 'portrait'})])
        self.assertEqual(expand_declared_breakpoints('foldable', {'orientation': 'landscape'}),
                         [('md', {'orientation': 'landscape'})])
        self.assertEqual(expand_declared_breakpoints('foldable', {'orientation': 'portrait', 'foldKind': 'wide'}),
                         [('md', {'orientation': 'portrait'})])
        self.assertEqual(expand_declared_breakpoints('foldable', {'orientation': 'landscape', 'foldKind': 'wide'}),
                         [('lg', {'orientation': 'landscape'})])
        self.assertEqual(expand_declared_breakpoints('foldable', {'orientation': 'portrait', 'foldKind': 'trifold'}),
                         [('md', {'orientation': 'portrait'})])
        self.assertEqual(expand_declared_breakpoints('foldable', {'orientation': 'landscape', 'foldKind': 'trifold'}),
                         [('lg', {'orientation': 'landscape'})])


class DeclarationValidationTests(unittest.TestCase):
    """validate 自洽：只拦逻辑矛盾，物理组合（如 md+landscape）留给执行期。"""

    def test_17_illogical_declarations_rejected(self):
        cases = [
            (dict(foldState='half'), '值域'),
            (dict(orientation='diagonal'), '值域'),
            (dict(form='tablet', foldState='expanded'), '不支持 foldState'),
            (dict(foldKind='tri'), '值域'),
            (dict(form='tablet', foldKind='wide'), '不支持 foldKind'),
            (dict(foldState='folded', breakpoint='lg'), '矛盾'),
            (dict(breakpointTerms='lg 断点'), 'breakpointTerms'),
            (dict(breakpointTerms=[]), 'breakpointTerms'),
        ]
        for overrides, message in cases:
            with self.subTest(overrides=overrides):
                with self.assertRaisesRegex(ValueError, message):
                    generate(decisions(plan(**overrides)), [wide()])

    def test_17b_terms_and_physical_combinations_pass(self):
        """breakpointTerms 留痕合法；md+landscape 物理组合不拦（交给执行期筛）。"""
        result = generate(decisions(plan(breakpoint='md', orientation='landscape',
                                         breakpointTerms=['双屏横屏'])), [wide()])
        self.assertEqual(breakpoints_of(result), ['md'])


class ExecutionPhaseTests(unittest.TestCase):
    """执行期：matches 消费 target 姿态约束；缺口 unavailable 显性占位。"""

    def test_19_unfolded_landscape_matches_md_on_x5(self):
        """普通折叠展开横屏 = md（最大档），X5 标准双折池即可达、零缺口。"""
        result = generate(decisions(plan(foldState='unfolded', orientation='landscape')), [x5()])
        assigned = {c['verifyStates'][0]['breakpoint']: c for c in result['cases'] if c.get('device_sn')}
        unavailable = {row['target']['breakpoint'] for row in result['coverage']['unavailable']}
        self.assertEqual(set(assigned), {'md'})
        self.assertEqual(assigned['md']['deviceState'].get('orientation'), 'landscape')
        self.assertEqual(unavailable, set())

    def test_20_expanded_landscape_requires_registry_data(self):
        """声明态+方向的档位可达性由设备表数据决定：补录前缺口 → 补录后 md 可达（数据驱动，补表即生效）。"""
        dec = decisions(plan(foldState='expanded', orientation='landscape'))
        before = generate(dec, [tri()], reg=registry(with_expanded_landscape=False))
        self.assertEqual(before['coverage']['assignments'], [])
        self.assertEqual({row['target']['breakpoint'] for row in before['coverage']['unavailable']}, {'md'})
        after = generate(dec, [tri()], reg=registry(with_expanded_landscape=True))
        self.assertEqual({c['verifyStates'][0]['breakpoint'] for c in after['cases'] if c.get('device_sn')}, {'md'})
        # 真表锚：2026-11-02 直测补录已生效（GRL-AL10 expanded·landscape=md）
        real = generate(dec, [tri()], reg='real')
        self.assertEqual({c['verifyStates'][0]['breakpoint'] for c in real['cases'] if c.get('device_sn')}, {'md'})

    def test_21_full_declaration_unreachable_on_x5_pool(self):
        """普通折叠 full 归并 md 档，但 full 约束透传 → X5 无 full 态：单条缺口显性占位。"""
        result = generate(decisions(plan(foldState='full')), [x5()])
        self.assertEqual(result['coverage']['assignments'], [])
        self.assertEqual(len(result['coverage']['unavailable']), 1)
        self.assertTrue(all(c['executionBinding']['status'] == 'unavailable' for c in result['cases']))

    def test_22_wide_inner_screen_matched_by_wide_fold(self):
        """阔折叠内屏：横屏 lg / 未指方向 lg，均由 wide 设备态承接。"""
        result = generate(decisions(plan(foldKind='wide', foldState='expanded', orientation='landscape')), [wide()])
        states = {c['verifyStates'][0]['breakpoint']: c['deviceState'] for c in result['cases']}
        self.assertEqual(set(states), {'lg'})
        self.assertEqual(states['lg'].get('orientation'), 'landscape')
        result = generate(decisions(plan(foldKind='wide')), [wide()])
        self.assertEqual({c['verifyStates'][0]['breakpoint'] for c in result['cases']}, {'lg'})

    def test_24_composite_intersects_base_form_mapping(self):
        result = generate(decisions(plan(form='fold-full', foldKind='trifold', foldState='full')), [wide()])
        self.assertEqual(breakpoints_of(result), ['lg'])
        with self.assertRaisesRegex(ValueError, '无交集'):
            generate(decisions(plan(form='fold-folded', foldState='unfolded')), [wide()])

    def test_25_sequence_atomicity_blocks_whole_sequence(self):
        dec = decisions(
            plan(foldState='folded', sequenceId='fold-steps', sequenceOrder=0),
            plan(foldState='full', sequenceId='fold-steps', sequenceOrder=2))
        result = generate(dec, [x5()])
        self.assertEqual(result['coverage']['assignments'], [])
        rows = result['coverage']['unavailable']
        self.assertEqual({row['reason'] for row in rows},
                         {'无满足断点及明确设备/形态约束的授权设备', '无同一授权设备可完整执行前后对比序列'})
        # 本可匹配的 folded 档也被整序列阻塞（原子性锚点）
        self.assertTrue(any(row['target']['breakpoint'] == 'sm' and row['reason'].endswith('前后对比序列')
                            for row in rows))
        self.assertEqual(len(result['cases']), 1)
        case = result['cases'][0]
        self.assertEqual(case['executionBinding']['status'], 'unavailable')
        # full 无方向词 → v2.3.2 普通归并展开系 = 单条 md target（order=2，full 约束透传）
        self.assertEqual([s['breakpoint'] for s in case['verifyStates']], ['sm', 'md'])
        self.assertEqual(len(case['verifyStates'][1]['coverageTargetIds']), 1)
        self.assertNotIn('device_sn', case)

    def test_36_unavailable_sequence_member_multi_breakpoints_merge_by_order(self):
        """同一 sequenceOrder 的多条 target（M1 breakpoints 数组）合并为一个状态的多个覆盖目标。"""
        dec = decisions(
            plan(foldState='folded', sequenceId='fold-steps', sequenceOrder=0),
            plan(breakpoints=['md', 'lg'], sequenceId='fold-steps', sequenceOrder=1))
        result = generate(dec, [x5()])
        self.assertEqual(result['coverage']['assignments'], [])
        case = result['cases'][0]
        self.assertEqual(case['executionBinding']['status'], 'unavailable')
        states = case['verifyStates']
        self.assertEqual(len(states), 2)
        self.assertEqual(states[0]['breakpoint'], 'sm')
        self.assertIn(states[1]['breakpoint'], ('md', 'lg'))
        self.assertEqual(len(states[1]['coverageTargetIds']), 2)

    def test_26_unfolded_never_enters_target_constraints(self):
        result = generate(decisions(plan(foldState='unfolded')), [wide()])
        for target in targets_of(result):
            self.assertNotIn('foldState', target)
        result = generate(decisions(plan(foldState='unfolded', orientation='landscape')), [wide()])
        for target in targets_of(result):
            self.assertNotIn('foldState', target)
            self.assertEqual(target.get('orientation'), 'landscape')


class MergeAndCoexistenceTests(unittest.TestCase):
    """去重/合并与共存：等价才合并；约束不一致不合并（标注纪律缓解）。"""

    def test_16_inconsistent_constraints_do_not_merge(self):
        dec = decisions(plan(orientation='portrait'), plan())
        result = generate(dec, [wide()])
        counts = {}
        for case in result['cases']:
            counts[case['verifyStates'][0]['breakpoint']] = counts.get(case['verifyStates'][0]['breakpoint'], 0) + 1
        self.assertEqual(counts, {'md': 2})
        # 同文案均无声明 → 同断点等价合并为一条（targetIds 聚合）
        merged = generate(decisions(plan(), plan()), [wide()])
        self.assertEqual(len(merged['cases']), 1)
        for case in merged['cases']:
            self.assertEqual(len(case['verifyStates'][0]['coverageTargetIds']), 2)

    def test_18_declared_and_undeclared_coexist(self):
        result = generate(decisions(plan(foldState='folded'), plan()), [wide()])
        self.assertEqual(breakpoints_of(result), ['sm', 'md'])
        self.assertEqual(len(result['cases']), 2)

    def test_23_cross_form_equivalent_targets_merge_same_check(self):
        text = '同文案横竖检查'
        dec = decisions(plan(form='tablet', check=text), plan(form='foldable', foldKind='wide', check=text))
        result = generate(dec, [wide()])
        cases = {c['verifyStates'][0]['breakpoint']: c for c in result['cases']}
        self.assertEqual(set(cases), {'lg'})
        self.assertEqual(sorted(cases['lg']['sourceTargetForms']), ['foldable', 'tablet'])
        self.assertEqual(len(cases['lg']['verifyStates'][0]['coverageTargetIds']), 2)
        different = decisions(plan(form='tablet', check=text), plan(form='foldable', foldKind='wide', check='不同文案'))
        result = generate(different, [wide()])
        self.assertEqual(len(result['cases']), 2)

    def test_28_direct_translation_coexists_with_posture(self):
        """M1×姿态：直译定断点，姿态转约束；unfolded 不带约束（单值比较保护）。"""
        result = generate(decisions(plan(breakpoint='lg', foldState='unfolded', orientation='landscape')), [wide()])
        target = targets_of(result)[0]
        self.assertEqual(target['breakpoint'], 'lg')
        self.assertEqual(target['orientation'], 'landscape')
        self.assertNotIn('foldState', target)
        self.assertEqual(result['cases'][0]['device_sn'], 'wide')


if __name__ == '__main__':
    unittest.main()
