"""v2.4.0 设备模拟器支持回归：签名匹配、四分支分配纪律、载体标注、实录 dump 解析。

签名四元组与实录 dump 片段均锚定 2026-11-11 在线实测（Mate X6 127.0.0.1:5557 /
Pura X Max 127.0.0.1:5555 复测核对，X7 phy 按实例 config.ini 与 X6 实测同值推导）。
测试全程离线：probe 用注入 reader/measurer；compile_input 走存档签名零设备访问。
"""
import json
from pathlib import Path
import tempfile
import unittest

from assets.hypium.device_capabilities import (
    DEFAULT_REGISTRY, allocate_forms, classify_emulator_scope, parse_dms_signature_fields,
    parse_panel_from_rs, probe, resolve, runtime_registry, signature_matches)
from assets.hypium.issue_coverage import allocate, device_rank
from assets.hypium.generate_cases import compile_input, write_bundle
from assets.hypium.report_builder import carrier_coverage_note, collect_case

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / 'tests/fixtures/recipes'


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


# 实测签名快照（trifold 为 2026-11-24 重录双实例实测词，其余 2026-11-11；panel/phy 保留实测轴向原序，匹配按无序对）
TRIFOLD_SIGNATURE = {'panel': [2232, 3184], 'phy': [156, 219], 'density': 2.875, 'foldVocab': 'FOLD_STATE_EXPAND_WITH_SECOND_EXPAND'}
X6_SIGNATURE = {'panel': [2440, 2240], 'phy': [158, 141], 'density': 3.125, 'foldVocab': 'EXPAND'}
X7_SIGNATURE = {'panel': [2416, 2210], 'phy': [158, 141], 'density': 3.125, 'foldVocab': 'EXPAND'}
WIDEFOLD_SIGNATURE = {'panel': [1828, 2584], 'phy': [116, 162], 'density': 2.75, 'foldVocab': 'EXPAND'}
TABLET_SIGNATURE = {'panel': [2880, 1920], 'phy': [237, 148], 'density': 2.0, 'foldVocab': 'UNKNOWN'}

# 实录 dump 片段（2026-11-11 在线读取，解析器离线回归源）
X6_RS_DUMP = """
----------------------------------RenderService----------------------------------
screen[0]: id=0, powerStatus=POWER_STATUS_ON, backlight=9, screenType=EXTERNAL_TYPE, render resolution=2440x2240, physical resolution=2440x2240, isVirtual=false, skipFrameInterval=1, expectedRefreshRate=-1, skipFrameStrategy=0
screen[1]: id=5, powerStatus=POWER_STATUS_OFF, backlight=5, screenType=EXTERNAL_TYPE, render resolution=1080x2440, physical resolution=1080x2440, isVirtual=false, skipFrameInterval=1, expectedRefreshRate=-1, skipFrameStrategy=0
foldScreenIds_ size is 0
"""
PURAX_RS_DUMP = """
----------------------------------RenderService----------------------------------
screen[0]: id=0, powerStatus=POWER_STATUS_ON, backlight=9, screenType=EXTERNAL_TYPE, render resolution=1828x2584, physical resolution=1828x2584, isVirtual=false, skipFrameInterval=1, expectedRefreshRate=-1, skipFrameStrategy=0
screen[1]: id=5, powerStatus=POWER_STATUS_OFF, backlight=5, screenType=EXTERNAL_TYPE, render resolution=1264x1848, physical resolution=1264x1848, isVirtual=false, skipFrameInterval=1, expectedRefreshRate=-1, skipFrameStrategy=0
foldScreenIds_ size is 0
"""
X6_DMS_DUMP = """
[11-11 17:06:38.578]: screenId: 0 rotation: 0 width: 1080 height: 2440 type: UNSPECIFIED
[11-11 17:06:44.207]: screenId: 0 rotation: 0 width: 2240 height: 2440 type: UNSPECIFIED
PhysicalFoldStatus:           EXPAND
FoldLockStatus:           NORMAL
DisplayFoldStatus: EXPAND
Density:                      3.125
DensityInCurResolution:       3.125
PhyWidth:                     158
PhyHeight:                    141
PhyBounds<L,T,W,H>:           0, 0, 2440, 2240,
Density:                      3.125
DensityInCurResolution:       3.125
PhyWidth:                     158
PhyHeight:                    141
PhyBounds<L,T,W,H>:           0, 0, 2440, 2240,
"""


class SignatureParserTests(unittest.TestCase):
    def test_x6_live_rs_dump_max_screen(self):
        self.assertEqual(parse_panel_from_rs(X6_RS_DUMP), (2440, 2240))

    def test_purax_live_rs_dump_max_screen(self):
        self.assertEqual(parse_panel_from_rs(PURAX_RS_DUMP), (1828, 2584))

    def test_x6_live_dms_fields(self):
        phy, density, vocab = parse_dms_signature_fields(X6_DMS_DUMP)
        self.assertEqual(phy, (158, 141))
        self.assertEqual(density, 3.125)
        self.assertEqual(vocab, 'EXPAND')

    def test_missing_density_raises(self):
        with self.assertRaises(ValueError):
            parse_dms_signature_fields('PhysicalFoldStatus: EXPAND\n')

    def test_missing_panel_raises(self):
        with self.assertRaises(ValueError):
            parse_panel_from_rs('foldScreenIds_ size is 0\n')

    def test_signature_matches_omitted_registered_field(self):
        registered = {'panel': [2240, 2440], 'density': 3.125, 'foldVocab': 'EXPAND'}
        self.assertTrue(signature_matches(dict(X6_SIGNATURE), registered))
        self.assertFalse(signature_matches(dict(X7_SIGNATURE), registered))

    def test_signature_matches_requires_panel_and_density(self):
        self.assertFalse(signature_matches(dict(X6_SIGNATURE), {'phy': [141, 158]}))


class EmulatorResolveTests(unittest.TestCase):
    def setUp(self):
        self.reg = json.loads(DEFAULT_REGISTRY.read_text(encoding='utf-8'))

    def emu(self, sig):
        return dict(product='emulator', model='emulator', emulatorSignature=sig)

    def test_all_five_registered_entries_resolve(self):
        for sig, key in ((TRIFOLD_SIGNATURE, 'emulator-trifold-460'),
                          (X6_SIGNATURE, 'emulator-dualfold-500-x6'),
                          (X7_SIGNATURE, 'emulator-dualfold-500-x7'),
                          (WIDEFOLD_SIGNATURE, 'emulator-widefold-440'),
                          (TABLET_SIGNATURE, 'emulator-tablet-320')):
            d = resolve('e-' + key, self.emu(dict(sig)), self.reg)
            self.assertTrue(d['profileMatched'], key)
            self.assertEqual(d['profileKey'], key)
            self.assertEqual(d['carrier'], 'emulator')
            self.assertEqual(d['matchBasis'], 'emulator-signature')

    def test_x6_x7_distinguished_by_24px_and_axis_free(self):
        # X6 2440×2240 与 X7 2416×2210 仅差 24px——无序对精确匹配是唯一区分，模糊匹配必然串型
        self.assertEqual(resolve('e6', self.emu(dict(X6_SIGNATURE)), self.reg)['profileKey'],
                         'emulator-dualfold-500-x6')
        self.assertEqual(resolve('e7', self.emu(dict(X7_SIGNATURE)), self.reg)['profileKey'],
                         'emulator-dualfold-500-x7')
        # 登记轴向（短×长）与实测轴向（W×H）互换仍命中同一条目
        flipped = resolve('e6b', self.emu(dict(X6_SIGNATURE, panel=[2240, 2440], phy=[141, 158])), self.reg)
        self.assertEqual(flipped['profileKey'], 'emulator-dualfold-500-x6')

    def test_trifold_entry_full_chain(self):
        d = resolve('e-tri', self.emu(dict(TRIFOLD_SIGNATURE)), self.reg)
        self.assertEqual(d['foldFamily'], 'trifold')
        self.assertEqual({s['breakpoint'] for s in d['states']}, {'sm', 'md', 'lg'})
        lg = next(s for s in d['states'] if s['breakpoint'] == 'lg')
        self.assertEqual((lg['foldState'], lg['orientation']), ('full', 'landscape'))
        self.assertEqual(lg['basis'], 'device-registry.json#emulatorSignatures/entries/emulator-trifold-460')
        self.assertEqual(lg['verification'], 'candidate')
        cfg = d['controlConfig']
        self.assertEqual(cfg['args'], {'folded': '-m', 'expanded': '-f', 'half': '-f'})
        self.assertEqual(cfg['confirm_aliases'], {'half': ['expanded']})
        self.assertEqual(cfg['full_form'], {'arg': '-g', 'panel_dims': [2232, 3184]})
        self.assertEqual(cfg['emulator_display_states'],
                         {'folded': [1008, 2232], 'expanded': [2048, 2232], 'full': [3184, 2232]})

    def test_widefold_lg_native_landscape_no_md(self):
        d = resolve('e-wide', self.emu(dict(WIDEFOLD_SIGNATURE)), self.reg)
        self.assertEqual({s['breakpoint'] for s in d['states']}, {'sm', 'lg'})
        lg = next(s for s in d['states'] if s['breakpoint'] == 'lg')
        self.assertEqual((lg['foldState'], lg['orientation']), ('expanded', 'landscape'))

    def test_tablet_lg_both_orientations_no_fold_control(self):
        d = resolve('e-tab', self.emu(dict(TABLET_SIGNATURE)), self.reg)
        self.assertEqual(d['deviceType'], 'tablet')
        self.assertEqual({s['breakpoint'] for s in d['states']}, {'lg'})
        self.assertEqual(sorted(s['orientation'] for s in d['states']), ['landscape', 'portrait'])
        self.assertEqual(d['controlConfig'], {})
        self.assertNotIn('foldFamily', d)

    def test_real_resolve_carries_real_carrier(self):
        d = resolve('real-xt2',
                    {'product': 'HUAWEI Mate XT 2 | ULTIMATE DESIGN', 'model': 'LAP-AL10'}, self.reg)
        self.assertEqual(d['carrier'], 'real')
        self.assertTrue(d['profileMatched'])

    def test_unmatched_foldable_carries_in_scope_verdict(self):
        d = resolve('e-new', self.emu({'panel': [2000, 2400], 'density': 2.5, 'foldVocab': 'EXPAND'}), self.reg)
        self.assertFalse(d['profileMatched'])
        self.assertEqual(d['status'], 'unmatched')
        self.assertEqual(d['carrier'], 'emulator')
        self.assertEqual(d['scopeVerdict'], 'in_scope')
        self.assertEqual(d['scopeForm'], 'foldable')
        self.assertIn('处置实测补录', d['reason'])

    def test_unmatched_phone_and_tablet_scope(self):
        phone = classify_emulator_scope(
            {'panel': [1280, 2832], 'density': 3.5, 'foldVocab': 'UNKNOWN'}, self.reg['emulatorSignatures']['scope'])
        self.assertEqual(phone['verdict'], 'in_scope')
        self.assertEqual(phone['form'], 'phone')
        self.assertAlmostEqual(phone['vpWidth'], 365.7, places=1)
        tablet = classify_emulator_scope(
            {'panel': [2560, 1800], 'density': 2.0, 'foldVocab': 'UNKNOWN'}, self.reg['emulatorSignatures']['scope'])
        self.assertEqual((tablet['verdict'], tablet['form']), ('in_scope', 'tablet'))

    def test_out_of_scope_verdict_blocks_registration(self):
        d = resolve('e-pc', self.emu({'panel': [3200, 2200], 'density': 1.3, 'foldVocab': 'UNKNOWN'}), self.reg)
        self.assertEqual(d['scopeVerdict'], 'out_of_scope')
        self.assertIn('不补录', d['reason'])

    def test_missing_signature_reports_unmatched(self):
        d = resolve('e-bare', dict(product='emulator', model='emulator'), self.reg)
        self.assertEqual(d['status'], 'unmatched')
        self.assertIn('缺实测形态签名', d['reason'])

    def test_malformed_emulator_entry_rejected(self):
        reg = json.loads(DEFAULT_REGISTRY.read_text(encoding='utf-8'))
        reg['emulatorSignatures']['entries']['emulator-trifold-460']['breakpoints']['md'][0]['orientation'] = 'diagonal'
        with self.assertRaises(ValueError):
            resolve('e-tri', self.emu(dict(TRIFOLD_SIGNATURE)), reg)

    def test_runtime_registry_injects_emulator_control(self):
        d = resolve('emu-x6', self.emu(dict(X6_SIGNATURE)), self.reg)
        rr = runtime_registry(self.reg, [d])
        per = rr['fold_control']['per_device']['emu-x6']
        self.assertEqual(per['args'], {'folded': '-m', 'expanded': '-f'})
        self.assertEqual(per['emulator_display_states'], {'folded': [1080, 2440], 'expanded': [2240, 2440]})
        # 注入不污染原表（探测原 registry 零引用泄漏）
        self.assertNotIn('emu-x6', self.reg['fold_control']['per_device'])

    def test_probe_measures_emulator_signature(self):
        devices = probe(['emu-x6'], self.reg,
                        reader=lambda sn: dict(product='emulator', model='emulator'),
                        measurer=lambda sn: dict(X6_SIGNATURE))['devices']
        self.assertEqual(len(devices), 1)
        self.assertEqual(devices[0]['profileKey'], 'emulator-dualfold-500-x6')
        self.assertEqual(devices[0]['emulatorSignature']['density'], 3.125)
        self.assertEqual(devices[0]['carrier'], 'emulator')

    def test_probe_skips_measurement_for_real_identity(self):
        calls = []

        def measurer(sn):
            calls.append(sn)
            return dict(X6_SIGNATURE)

        devices = probe(['real-xt2'], self.reg,
                        reader=lambda sn: dict(product='HUAWEI Mate XT 2 | ULTIMATE DESIGN',
                                               model='LAP-AL10'),
                        measurer=measurer)['devices']
        self.assertEqual(calls, [])
        self.assertEqual(devices[0]['carrier'], 'real')
        self.assertTrue(devices[0]['profileMatched'])

    def test_probe_measurement_failure_reports_probe_failed(self):
        def broken(sn):
            raise OSError('hidumper timeout')

        devices = probe(['emu-x'], self.reg,
                        reader=lambda sn: dict(product='emulator', model='emulator'),
                        measurer=broken)['devices']
        self.assertEqual(devices[0]['status'], 'probe_failed')
        self.assertIn('hidumper timeout', devices[0]['reason'])
        self.assertFalse(devices[0]['profileMatched'])


class CarrierDisciplineTests(unittest.TestCase):
    def setUp(self):
        self.reg = json.loads(DEFAULT_REGISTRY.read_text(encoding='utf-8'))
        self.emu = lambda sig: dict(product='emulator', model='emulator', emulatorSignature=sig)
        self.real_x5 = resolve('real-x5', {'product': 'HUAWEI Mate X5', 'model': 'ALT-AL10'}, self.reg)
        self.emu_tri = resolve('emu-tri', self.emu(dict(TRIFOLD_SIGNATURE)), self.reg)
        self.emu_x6 = resolve('emu-x6', self.emu(dict(X6_SIGNATURE)), self.reg)

    def test_device_rank_real_before_emulator(self):
        self.assertEqual(device_rank(self.real_x5), (0, 2, 'real-x5'))
        self.assertEqual(device_rank(self.emu_tri), (1, 0, 'emu-tri'))
        self.assertLess(device_rank(self.real_x5), device_rank(self.emu_tri))

    def test_shared_breakpoints_go_to_real_emulator_only_to_emulator(self):
        plan = allocate_forms(['foldable'], [self.real_x5, self.emu_tri], self.reg)
        by_bp = {a['breakpoint']: a['device_sn'] for a in plan['assignments']}
        # 规则③：sm/md 重合档归真机 X5（其无 lg），三折模拟器只接独有 lg
        self.assertEqual(by_bp, {'sm': 'real-x5', 'md': 'real-x5', 'lg': 'emu-tri'})
        self.assertEqual(plan['unavailable'], [])

    def test_multi_emulator_overlap_goes_to_fullest_coverage(self):
        plan = allocate_forms(['foldable'], [self.emu_x6, self.emu_tri], self.reg)
        by_bp = {a['breakpoint']: a['device_sn'] for a in plan['assignments']}
        # 无真机时多台模拟器重合档（sm/md）全归覆盖最全的三折（sm/md/lg）
        self.assertEqual(by_bp, {'sm': 'emu-tri', 'md': 'emu-tri', 'lg': 'emu-tri'})

    def test_device_constraint_overrides_carrier_priority(self):
        target = dict(id='t1', breakpoint='md', source='s', requirement='r',
                      deviceConstraint={'sn': 'emu-tri'})
        plan = allocate([dict(issueId='I1', targets=[target])], [self.real_x5, self.emu_tri])
        self.assertEqual(len(plan['assignments']), 1)
        self.assertEqual(plan['assignments'][0]['device_sn'], 'emu-tri')

    def test_assignment_rows_carry_carrier(self):
        # 分配行自带载体（coverage-plan.json 自描述，报告覆盖矩阵数据源）
        raw = allocate([dict(issueId='I1', targets=[dict(id='t1', breakpoint='md', source='s', requirement='r')])],
                       [self.real_x5, self.emu_tri])
        self.assertEqual(raw['assignments'][0]['carrier'], 'real')


class EmulatorPipelineTests(unittest.TestCase):
    def setUp(self):
        self.decisions = read(FIXTURE / 'decisions.json')
        self.routes = read(FIXTURE / 'route-map.json')
        self.app = dict(bundleName='test.recipes', abilityName='EntryAbility')

    def compile(self, devices, serials):
        return compile_input(self.decisions, self.routes, devices, serials, self.app,
                             issue_ids=['B01-UI-002'])

    @staticmethod
    def bp_to_case(cases):
        mapping = {}
        for c in cases:
            for vs in c['verifyStates']:
                mapping[vs['breakpoint']] = c
        return mapping

    def test_emulator_only_run_allocates_union(self):
        devices = [dict(sn='emu-tri', product='emulator', model='emulator',
                        emulatorSignature=dict(TRIFOLD_SIGNATURE))]
        result = self.compile(devices, ['emu-tri'])
        self.assertEqual(len(result['cases']), 3)
        by_bp = self.bp_to_case(result['cases'])
        self.assertEqual(set(by_bp), {'sm', 'md', 'lg'})
        for c in result['cases']:
            self.assertEqual(c['device_sn'], 'emu-tri')
            self.assertEqual(c['carrier'], 'emulator')
            self.assertEqual(c['carrierProfile'], 'emulator-trifold-460')
        self.assertEqual(result['coverage']['unavailable'], [])
        # 落盘设备清单保留实测签名：后续 run 零设备访问离线重解析
        self.assertEqual(result['devices'][0]['emulatorSignature']['panel'], [2232, 3184])

    def test_mixed_run_rule3_shared_to_real(self):
        devices = [dict(sn='real-x5', product='HUAWEI Mate X5', model='ALT-AL10'),
                   dict(sn='emu-tri', product='emulator', model='emulator',
                        emulatorSignature=dict(TRIFOLD_SIGNATURE))]
        result = self.compile(devices, ['real-x5', 'emu-tri'])
        by_bp = self.bp_to_case(result['cases'])
        self.assertEqual(set(by_bp), {'sm', 'md', 'lg'})
        self.assertEqual((by_bp['sm']['device_sn'], by_bp['sm']['carrier']), ('real-x5', 'real'))
        self.assertEqual((by_bp['md']['device_sn'], by_bp['md']['carrier']), ('real-x5', 'real'))
        self.assertEqual((by_bp['lg']['device_sn'], by_bp['lg']['carrier']), ('emu-tri', 'emulator'))
        self.assertEqual(by_bp['lg']['carrierProfile'], 'emulator-trifold-460')
        self.assertEqual(by_bp['sm']['carrierProfile'], 'HUAWEI Mate X5')

    def test_report_carrier_note_and_device_view(self):
        devices = [dict(sn='real-x5', product='HUAWEI Mate X5', model='ALT-AL10'),
                   dict(sn='emu-tri', product='emulator', model='emulator',
                        emulatorSignature=dict(TRIFOLD_SIGNATURE))]
        result = self.compile(devices, ['real-x5', 'emu-tri'])
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / 'run'
            write_bundle(out, result)
            cases = [collect_case(str(p)) for p in sorted((out / 'cases').iterdir())]
            note = carrier_coverage_note(cases)
            self.assertIn('设备模拟器·emulator-trifold-460', note)
            self.assertIn('真机', note)
            self.assertIn('LG 1 例', note)
            emu = next(c for c in cases if c['device']['carrier'] == 'emulator')
            self.assertEqual(emu['device']['carrier_profile'], 'emulator-trifold-460')
            real = next(c for c in cases if c['device']['carrier'] == 'real')
            self.assertEqual(real['device']['sn'], 'real-x5')
            # 渲染层：用例卡设备行载体感知（真机显示 SN/型号，模拟器显示「设备模拟器 · 签名键」）
            from assets.hypium.report_builder import render_case
            emu_html = render_case(emu, 1)
            self.assertIn('设备：设备模拟器 · emulator-trifold-460', emu_html)
            real_html = render_case(real, 2)
            self.assertIn('设备：real-x5', real_html)
            self.assertNotIn('设备模拟器', real_html)

    def test_pure_real_run_note_unchanged(self):
        devices = read(FIXTURE / 'devices.json')['devices']
        result = compile_input(self.decisions, self.routes, devices, [devices[0]['sn']], self.app,
                                issue_ids=['B01-UI-001'])
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / 'run'
            write_bundle(out, result)
            cases = [collect_case(str(p)) for p in sorted((out / 'cases').iterdir())]
            # 纯真机 run 渲染零变化（载体摘要行不出现）
            self.assertEqual(carrier_coverage_note(cases), '')


class SkillDisciplineTests(unittest.TestCase):
    def test_four_branch_prohibition_and_prompt_anchors(self):
        text = (ROOT / 'SKILL.md').read_text(encoding='utf-8')
        self.assertIn('version: 2.5.13', text)
        # 分支④提示语必须逐字保真（用户定稿原文）
        self.assertIn('当前未连接设备，请连接真机（推荐）或启动设备模拟器后回复继续', text)
        # 规则⑤禁令句逐字保真
        self.assertIn('除用户明确指令启动设备模拟器外，任何阶段不得有主动启动设备模拟器的行为', text)
        # 规则③载体优先级与④分支表
        self.assertIn('断点重合**优先真机**', text)
        self.assertIn('不生成 run、不预占 run 根', text)
        # 未登记模拟器处置分流键
        self.assertIn('scopeVerdict', text)
        self.assertIn('emulator_display_states', text)


if __name__ == '__main__':
    unittest.main()
