"""只读设备身份与能力：真机按精确型号表匹配，设备模拟器按实测形态签名匹配
（emulatorSignatures，v2.4.0），输出兼容 coverage-devices.json 的断点能力。
探测全程零形态切换；模拟器签名源为开机锚定值（RS 面板/DMS 当前块切换不跟随）。"""
import argparse
from copy import deepcopy
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import subprocess

DEFAULT_REGISTRY = Path(__file__).resolve().parents[2] / 'references/device-registry.json'


def command(args):
    result = subprocess.run(['hdc', *args], capture_output=True, text=True,
                            encoding='utf-8', errors='replace', timeout=15)
    if result.returncode:
        raise ValueError('HDC 命令失败：' + result.stderr.strip())
    return result.stdout.strip()


def connected_devices():
    out = command(['list', 'targets'])
    return list(dict.fromkeys(s for s in re.split(r'[\s,]+', re.sub(r'\[[^]]*\]', '', out))
                             if s and s != 'Empty'))


def read_identity(sn):
    return {key: command(['-t', sn, 'shell', 'param', 'get', field]) for key, field in (
        ('product', 'const.product.name'), ('model', 'const.product.model'))}


def normalized(value):
    return ' '.join(value.split()).casefold()


def is_emulator_identity(identity):
    """设备模拟器身份判定：const.product.name/model 任一报 emulator（实测唯一稳定身份标志；
    SN 随启动顺序漂移不作身份）。"""
    return 'emulator' in (normalized(identity.get('product', '')), normalized(identity.get('model', '')))


def parse_panel_from_rs(text):
    """RS screen dump → 最大分辨率屏面板 (w,h)（纯函数，离线可用实录 dump 回归）。

    模拟器上 RS 为开机锚定值（面板常量），任一时刻读数一致。"""
    best = None
    for line in (text or '').splitlines():
        if 'screen[' not in line:
            continue
        m = re.search(r'physical resolution=(\d+)x(\d+)', line) or re.search(r'render resolution=(\d+)x(\d+)', line)
        if not m:
            continue
        w, h = int(m.group(1)), int(m.group(2))
        if w and h and (best is None or w * h > best[0] * best[1]):
            best = (w, h)
    if best is None:
        raise ValueError('RenderService 无屏分辨率记录，无法实测面板签名')
    return best


def parse_dms_signature_fields(text):
    """DMS dump → (phy_w, phy_h | None, density, foldVocab)（纯函数，实录可回归）。"""
    density = re.search(r'^Density:[ \t]*([0-9]+(?:\.[0-9]+)?)[ \t]*$', text or '', re.M)
    vocab = re.search(r'^PhysicalFoldStatus:[ \t]*([A-Z_]+)', text or '', re.M)
    phy_w = re.search(r'^PhyWidth:[ \t]*(\d+)[ \t]*$', text or '', re.M)
    phy_h = re.search(r'^PhyHeight:[ \t]*(\d+)[ \t]*$', text or '', re.M)
    if not density:
        raise ValueError('DMS 无 Density 记录，无法实测密度签名')
    if not vocab:
        raise ValueError('DMS 无 PhysicalFoldStatus 记录，无法实测词表签名')
    return (int(phy_w.group(1)), int(phy_h.group(1))) if (phy_w and phy_h) else None, \
        float(density.group(1)), vocab.group(1)


def measure_signature(sn):
    """设备模拟器形态签名实测（只读，v2.4.0）：RS 最大分辨率屏面板px + DMS 物理mm/密度/折叠词表。

    模拟器上 RS screen 与 DMS 当前块均为开机锚定值（形态切换不跟随，2026-11-11 实测），
    任意探测时刻读数一致——探测阶段零形态切换。PhysicalFoldStatus 以探测实测词录入登记
    （2026-11-24 双实例实证同一词 FOLD_STATE_EXPAND_WITH_SECOND_EXPAND；登记值错录走重录，v2.5.10）。"""
    rs = command(['-t', sn, 'shell', 'hidumper', '-s', 'RenderService', '-a', 'screen'])
    dms = command(['-t', sn, 'shell', 'hidumper', '-s', 'DisplayManagerService', '-a', '-a'])
    best = parse_panel_from_rs(rs)
    phy, density, vocab = parse_dms_signature_fields(dms)
    sig = dict(panel=[best[0], best[1]], density=density, foldVocab=vocab)
    if phy:
        sig['phy'] = [phy[0], phy[1]]
    return sig


def _unordered_pair(value):
    pair = tuple(int(v) for v in value)
    if len(pair) != 2 or pair[0] <= 0 or pair[1] <= 0:
        raise ValueError('签名尺寸必须为两个正整数')
    return tuple(sorted(pair))


def validate_measured_signature(sig):
    _unordered_pair(sig.get('panel'))
    if 'phy' in sig:
        _unordered_pair(sig['phy'])
    if float(sig.get('density', 0)) <= 0:
        raise ValueError('签名密度必须为正数')
    if not str(sig.get('foldVocab', '')):
        raise ValueError('签名折叠词表缺失')


def signature_matches(measured, registered):
    """四元组精确匹配：面板/物理按无序对全等（X6 2440×2240 与 X7 2416×2210 仅差 24px，
    模糊匹配必然串型），密度/词表精确；登记条目缺席的字段（如未实测 phy）不参与匹配。"""
    if 'panel' not in registered or 'density' not in registered:
        return False
    if 'panel' not in measured or _unordered_pair(measured['panel']) != _unordered_pair(registered['panel']):
        return False
    if 'phy' in registered and ('phy' not in measured
                                or _unordered_pair(measured['phy']) != _unordered_pair(registered['phy'])):
        return False
    if float(measured.get('density', 0)) != float(registered['density']):
        return False
    if str(measured.get('foldVocab', '')) != str(registered.get('foldVocab', '')):
        return False
    return True


def classify_emulator_scope(sig, scope):
    """未登记模拟器的范围判定（实测数据驱动，零猜测）：折叠词表命中→折叠系；
    非折叠按 min(面板px)÷密度 得 vp 宽分档——范围内（foldable/phone/tablet）触发补录处置，
    范围外报告实测签名与建议后忽略。"""
    validate_measured_signature(sig)
    vocab = str(sig.get('foldVocab', ''))
    fold_words = [str(w) for w in scope.get('foldVocabWords') or
                  ('FOLDED', 'HALF_FOLD', 'EXPAND', 'FOLD_STATE_EXPAND_WITH_SECOND_EXPAND')]
    if vocab in fold_words:
        return dict(verdict='in_scope', form='foldable')
    panel = _unordered_pair(sig['panel'])
    density = float(sig['density'])
    vp = min(panel) / density
    phone_max = int(scope.get('phoneVpMax', 600))
    tablet_max = int(scope.get('tabletVpMax', 1440))
    min_vp = int(scope.get('minVp', 320))
    if min_vp <= vp <= phone_max:
        return dict(verdict='in_scope', form='phone', vpWidth=round(vp, 1))
    if phone_max < vp <= tablet_max:
        return dict(verdict='in_scope', form='tablet', vpWidth=round(vp, 1))
    return dict(verdict='out_of_scope', vpWidth=round(vp, 1))


def _control_source(device, registry):
    """v2.4.1 修 6：controlConfig 为空 ≠ 无命令——真机 foldable 无 per-device 覆盖时由
    注册表全局 fold_control 兜底（如 4607 hidumper SA），首战曾把空 controlConfig 误读为
    软折展不可用。三态：per-device / global / none（非折叠形态无软折展语义）。"""
    if device.get('controlConfig'):
        return 'per-device'
    if device.get('form') == 'foldable':
        fold = registry.get('fold_control') or {}
        if any(key != 'per_device' and fold.get(key) for key in fold):
            return 'global'
    return 'none'


def build_emulator_device(sn, identity, key, entry):
    """签名命中条目 → 与真机同构的设备字典（states/basis/verification 结构一致）。"""
    if entry.get('deviceType') not in ('phone', 'foldable', 'tablet'):
        raise ValueError('设备表 deviceType 必须是 phone/foldable/tablet：' + key)
    device = dict(sn=sn, product=identity.get('product', ''), model=identity.get('model', ''),
                  carrier='emulator', profileMatched=True, status='matched', profileKey=key,
                  matchBasis='emulator-signature', states=[],
                  deviceType=entry['deviceType'], form=entry['deviceType'])
    if entry.get('foldFamily'):
        device['foldFamily'] = entry['foldFamily']
    device['emulatorSignature'] = deepcopy(identity['emulatorSignature'])
    device['controlConfig'] = deepcopy(entry.get('foldControl', {}))
    # 模拟器不吃真机全局 hidumper 兜底（-motion 全 no-op 实测）：无条目 foldControl 即无命令
    device['controlSource'] = 'per-device' if device['controlConfig'] else 'none'
    for bp, entries in entry['breakpoints'].items():
        if bp not in ('sm','md','lg','xl') or not entries:
            raise ValueError('设备表断点无效：' + key)
        for e in entries:
            if e.get('orientation') not in ('portrait','landscape') or set(e)-{'foldState','orientation'}:
                raise ValueError('设备表进入参数无效：' + key)
            if e.get('foldState') not in (None,'folded','expanded','full','half'):
                raise ValueError('设备表折叠参数无效：' + key)
            device['states'].append(dict(breakpoint=bp, **e,
                                         basis='device-registry.json#emulatorSignatures/entries/' + key,
                                         verification='candidate'))
    return device


def resolve_emulator(sn, identity, registry):
    """设备模拟器解析：实测签名精确匹配 emulatorSignatures；无匹配时带范围判定供处置分流。"""
    section = registry.get('emulatorSignatures') or {}
    entries = section.get('entries') or {}
    device = dict(sn=sn, product=identity.get('product', ''), model=identity.get('model', ''),
                 carrier='emulator', profileMatched=False, states=[])
    sig = identity.get('emulatorSignature')
    if not isinstance(sig, dict):
        device.update(status='unmatched',
                      reason='模拟器身份缺实测形态签名（探测结果需携带 emulatorSignature）')
        return device
    validate_measured_signature(sig)
    device['emulatorSignature'] = deepcopy(sig)
    for key, entry in entries.items():
        if signature_matches(sig, entry.get('signature') or {}):
            return build_emulator_device(sn, identity, key, entry)
    verdict = classify_emulator_scope(sig, section.get('scope') or {})
    device.update(scopeVerdict=verdict['verdict'])
    if verdict['verdict'] == 'in_scope':
        device.update(status='unmatched', scopeForm=verdict.get('form'),
                      reason='模拟器形态签名无匹配；范围内未登记（' + verdict.get('form', '?') +
                             '）——按未登记设备模拟器处置实测补录')
    else:
        device.update(status='unmatched', scopeForm=None, scopeVpWidth=verdict.get('vpWidth'),
                      reason='模拟器形态签名无匹配；范围外形态（vp 宽 ' + str(verdict.get('vpWidth')) +
                             '）——报告实测签名与建议后忽略，不补录')
    return device


def resolve(sn, identity, registry):
    """只接受表中产品名或硬件型号的精确匹配；当前窗口不影响全部能力。"""
    if is_emulator_identity(identity):
        return resolve_emulator(sn, identity, registry)
    records = registry['breakpoint_models']
    names = [k for k in records if normalized(k) == normalized(identity['product'])]
    models = [k for k, v in records.items() if identity['model'] and
              normalized(identity['model']) in [normalized(m) for m in v.get('productModels', [])]]
    matches = set(names + models)
    device = dict(sn=sn, **identity, profileMatched=False, states=[], carrier='real')
    if len(matches) != 1:
        device.update(status='identity_conflict' if matches else 'unmatched',
                      reason='产品名与硬件型号冲突或表项不唯一' if matches else '设备表没有精确匹配；不猜测断点')
        return device
    key = matches.pop(); profile = records[key]
    device.update(profileMatched=True, status='matched', profileKey=key,
                  matchBasis='product-name' if names else 'product-model',
                  deviceType=profile['deviceType'], form=profile['deviceType'])
    if profile['deviceType'] not in ('phone', 'foldable', 'tablet'):
        raise ValueError('设备表 deviceType 必须是 phone/foldable/tablet')
    if profile.get('foldFamily'):
        device['foldFamily'] = profile['foldFamily']
    device['controlConfig'] = deepcopy(profile.get('foldControl', {}))
    device['controlSource'] = _control_source(device, registry)
    for bp, entries in profile['breakpoints'].items():
        if bp not in ('sm','md','lg','xl') or not entries:
            raise ValueError('设备表断点无效：' + key)
        for entry in entries:
            if entry.get('orientation') not in ('portrait','landscape') or set(entry)-{'foldState','orientation'}:
                raise ValueError('设备表进入参数无效：' + key)
            if entry.get('foldState') not in (None,'folded','expanded','full','half'):
                raise ValueError('设备表折叠参数无效：' + key)
            device['states'].append(dict(breakpoint=bp, **entry, basis='device-registry.json#breakpoint_models/' + key,
                                         verification='candidate'))
    return device


def probe(serials, registry, reader=read_identity, measurer=measure_signature):
    """探测设备（真机身份匹配 + 设模拟器签名实测匹配，全部只读零切换）。"""
    devices=[]
    for sn in dict.fromkeys(serials):
        try:
            identity = reader(sn)
            if is_emulator_identity(identity):
                identity['emulatorSignature'] = measurer(sn)
            devices.append(resolve(sn, identity, registry))
        except (OSError, subprocess.TimeoutExpired, ValueError) as exc:
            devices.append(dict(sn=sn, status='probe_failed', profileMatched=False, states=[], reason=str(exc)))
    return dict(schema='coverage-devices/v1', observedAt=datetime.now(timezone.utc).isoformat(),
                mode='read-only-capabilities', devices=devices)




def form_breakpoints(form, registry):
    """设备形态对应的完整断点范围，探测分配与 verification 展开共用。"""
    if form not in ('phone','foldable','tablet'):
        raise ValueError('form 必须为 phone/foldable/tablet')
    points=set(registry['breakpoint_form_scope'][form])
    for model in registry['breakpoint_models'].values():
        if model['deviceType']==form:
            points.update(model['breakpoints'])
    if points-{'sm','md','lg','xl'} or not points:
        raise ValueError('设备表形态断点无效：'+form)
    return [bp for bp in ('sm','md','lg','xl') if bp in points]


def preferred_devices(devices):
    """共用断点进入方式优先级；只返回精确匹配的设备，不修改原探测资料。"""
    matched=deepcopy([d for d in devices if d.get('profileMatched')])
    # MD 优先双屏竖屏，LG 优先全面板横屏；其余保留表中的候选顺序。
    for device in matched:
        device['states'].sort(key=lambda state: (0 if state['breakpoint']=='md' and state.get('orientation')=='portrait' and state.get('foldState')=='expanded' else 1 if state['breakpoint']=='md' and state.get('orientation')=='portrait' else 0 if state['breakpoint']=='lg' and state.get('orientation')=='landscape' else 2))
    return matched


def allocate_forms(forms, devices, registry, covered=()):
    """形态限定所需断点，不强制实际设备类型；复用确定性覆盖分配算法。"""
    if __package__:
        from .issue_coverage import allocate
    else:
        from issue_coverage import allocate
    forms=list(dict.fromkeys(forms))
    if not forms or set(forms)-{'phone','foldable','tablet'}:
        raise ValueError('forms 必须为 phone/foldable/tablet')
    sources={bp:[] for bp in ('sm','md','lg','xl')}
    for form in forms:
        for bp in form_breakpoints(form,registry):
            sources[bp].append(form)
    required=[bp for bp in sources if sources[bp]]
    if set(covered)-set(sources):
        raise ValueError('已覆盖断点无效')
    completed=[bp for bp in required if bp in covered]
    targets=[dict(id=bp,breakpoint=bp,source='device-registry.json#breakpoint_form_scope',
                  sourceForms=sources[bp],requirement='验证 '+bp+' 断点') for bp in required if bp not in completed]
    if not required:
        raise ValueError('设备表没有所选形态的断点定义')
    if not targets:
        return dict(requestedForms=forms,requiredBreakpoints=required,alreadyCoveredBreakpoints=completed,assignments=[],unavailable=[])
    matched=preferred_devices(devices)
    plan=allocate([dict(issueId='FORM-COVERAGE',targets=targets)],matched)
    assignments=[]
    by_sn={d['sn']:d for d in matched}
    for assignment in plan['assignments']:
        device=by_sn[assignment['device_sn']]
        state=assignment['states'][0]['deviceState']
        bp=state['breakpoint']
        candidates=[{k:s[k] for k in ('foldState','orientation') if k in s}
                    for s in device['states'] if s['breakpoint']==bp]
        assignments.append(dict(breakpoint=bp,sourceForms=sources[bp],device_sn=device['sn'],
                                deviceType=device['deviceType'],product=device['product'],
                                foldFamily=device.get('foldFamily'),entry=candidates[0],
                                entryCandidates=candidates,basis=state['basis'],verification='candidate'))
    return dict(requestedForms=forms,requiredBreakpoints=required,alreadyCoveredBreakpoints=completed,assignments=assignments,
                unavailable=[dict(breakpoint=r['target']['breakpoint'],sourceForms=r['target']['sourceForms'],
                                  reason=r['reason']) for r in plan['unavailable']])


def runtime_registry(registry, devices):
    result=deepcopy(registry)
    for device in devices:
        if device.get('profileMatched') and device.get('controlConfig'):
            result.setdefault('fold_control',{}).setdefault('per_device',{}).setdefault(device['sn'],{}).update(deepcopy(device['controlConfig']))
    return result


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--sn', nargs='+', help='仅探测指定在线设备；任务内必须传授权 SN')
    parser.add_argument('--forms', nargs='+', choices=('phone','foldable','tablet'), help='按所选形态的断点需求分配在线设备（不强制实际设备类型）')
    parser.add_argument('--covered-breakpoints', nargs='+', choices=('sm','md','lg','xl'), default=[], help='调用方确认已验证的断点；本次仅分配新增断点，需与 --forms 一起使用')
    parser.add_argument('--registry', type=Path, default=DEFAULT_REGISTRY)
    parser.add_argument('--output', type=Path)
    args=parser.parse_args()
    try:
        if args.covered_breakpoints and not args.forms:
            raise ValueError('--covered-breakpoints 需要与 --forms 一起使用')
        registry=json.loads(args.registry.read_text(encoding='utf-8-sig'))
        connected=connected_devices()
        requested=list(dict.fromkeys(args.sn or connected))
        if not requested: raise ValueError('没有已连接设备')
        if set(requested)-set(connected): raise ValueError('指定设备不在线：'+', '.join(sorted(set(requested)-set(connected))))
        result=probe(requested,registry)
        if args.forms:
            result['allocation']=allocate_forms(args.forms,result['devices'],registry,args.covered_breakpoints)
        if args.output:
            args.output.parent.mkdir(parents=True,exist_ok=True)
            runtime=args.output.with_name(args.output.stem+'-registry.json')
            if runtime.resolve()==args.registry.resolve() or args.output.resolve()==args.registry.resolve():
                raise ValueError('输出不能覆盖源设备表')
            runtime.write_text(json.dumps(runtime_registry(registry,result['devices']),ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
            result['deviceRegistryPath']=str(runtime.resolve())
            args.output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        print(json.dumps(result,ensure_ascii=False,indent=2))
    except (OSError,ValueError,KeyError,subprocess.TimeoutExpired) as exc:
        parser.exit(2,str(exc)+'\n')


if __name__=='__main__': main()
