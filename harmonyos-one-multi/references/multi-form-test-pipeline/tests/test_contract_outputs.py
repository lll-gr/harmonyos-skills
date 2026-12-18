"""v2.4.1 契约产出钉扎：coverage-requirements.json、顶层 coverageTargetIds、滚动判定口径。

对应 harmonybot 首战复盘（CaseAdaptiveLayoutStretch4，2026-11-12）A1/A2/C1：
workflow 读取器逐 run 读 coverage-requirements.json、从 [02 条目, *verify_states] 取
verificationRefs——顶层缺 coverageTargetIds 或清单缺目标时 ref 溯源退化并告警（首战为
人工派生补写）；截断/完整性检查的判定语义需与 UX-H-06 滚动边缘口径对齐（首战 UI-002
曾因首屏视口底边把可滚动内容误判为截断）。
"""
import json
from pathlib import Path
import tempfile

from assets.hypium.generate_cases import (SCROLL_CONTEXT_NOTE, SCROLL_CONTEXT_TRIGGERS,
                                           compile_input, with_scroll_context, write_bundle)

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / 'tests/fixtures/recipes'
# X5 无 lg 档（sm/md only）：单一折叠真机 + tablet/lg 目标 → 复现首战 unavailable skip 场景
X5_ONLY = [dict(sn='fixture-x5', product='HUAWEI Mate X5', model='ALT-AL10')]


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def generate_bundle(tmp, devices=None):
    decisions = read(FIXTURE / 'decisions.json')
    routes = read(FIXTURE / 'route-map.json')
    devices = devices if devices is not None else read(FIXTURE / 'devices.json')['devices']
    result = compile_input(decisions, routes, devices, [devices[0]['sn']],
                           dict(bundleName='test.recipes', abilityName='EntryAbility'))
    output = Path(tmp) / 'run'
    write_bundle(output, result)
    return result, output


def test_with_scroll_context_appends_note_only_for_trigger_words():
    plain = 'lg 下搜索结果 3 列、无分割线错位'
    assert with_scroll_context(plain) == plain
    for word in SCROLL_CONTEXT_TRIGGERS:
        base = '卡片文字' + word + '显示'
        assert with_scroll_context(base) == base + '（' + SCROLL_CONTEXT_NOTE + '）'


def test_bundle_writes_coverage_requirements_with_full_target_projection():
    """修 1：全量投影（含无设备覆盖的 unavailable 目标），逐 Issue 与覆盖计划分毫不差。"""
    with tempfile.TemporaryDirectory() as tmp:
        result, output = generate_bundle(tmp)
        doc = read(output / 'coverage-requirements.json')
        assert set(doc) == {'issues'}
        index = {row['issueId']: {t['id']: t['sourceForms'] for t in row['targets']} for row in doc['issues']}
        plan = result['coverage']
        declared = {}
        for unit in plan['assignments']:
            for state in unit['states']:
                declared.setdefault(unit['issueId'], set()).update(state['targetIds'])
        for row in plan['unavailable']:
            declared.setdefault(row['issueId'], set()).add(row['target']['id'])
        assert {iid: set(tids) for iid, tids in index.items()} == declared
        for forms in index.values():
            assert forms
            assert all(form in ('phone', 'foldable', 'tablet')
                       for target_forms in forms.values() for form in target_forms)


def test_every_case_target_id_resolves_in_coverage_requirements():
    """修 2：全部用例（含 unavailable skip）顶层 coverageTargetIds 均可在清单内按 Issue 溯源。"""
    with tempfile.TemporaryDirectory() as tmp:
        result, output = generate_bundle(tmp, X5_ONLY)
        doc = read(output / 'coverage-requirements.json')
        index = {row['issueId']: {t['id'] for t in row['targets']} for row in doc['issues']}
        blocked = [c for c in result['cases'] if c.get('executionBinding', {}).get('status') == 'unavailable']
        assert blocked, 'X5 夹具（无 lg 档）应产生 unavailable 用例，复现首战 lg skip 场景'
        for case in result['cases']:
            assert case['coverageTargetIds'], case['caseId']
            assert set(case['coverageTargetIds']) <= index[case['issueId']], case['caseId']


def test_case_json_and_manifest_share_top_level_coverage_target_ids():
    """修 2：顶层 coverageTargetIds = verifyStates 并集，02 条目与 case.json 同源一致。"""
    with tempfile.TemporaryDirectory() as tmp:
        result, output = generate_bundle(tmp, X5_ONLY)
        index = read(output / '02-test-cases.json')
        assert len(index['adaptTestCases']) == len(result['cases'])
        for case in index['adaptTestCases']:
            union = list(dict.fromkeys(tid for state in case['verifyStates'] for tid in state['coverageTargetIds']))
            assert case['coverageTargetIds'] == union
            stored = read(output / 'cases' / case['caseId'] / 'case.json')
            assert stored['coverageTargetIds'] == case['coverageTargetIds']


def test_detection_prompt_scroll_context_invariant_and_expected_result_untouched():
    """修 8：命中词表的检查 prompt 追加滚动判定口径；expected_result 与不命中项保持原文。"""
    with tempfile.TemporaryDirectory() as tmp:
        result, output = generate_bundle(tmp)
        triggered = 0
        for case in result['cases']:
            base = case['expected_result']
            prompt = case['detectionItems'][0]['prompt']
            assert SCROLL_CONTEXT_NOTE not in base
            if any(word in base for word in SCROLL_CONTEXT_TRIGGERS):
                triggered += 1
                assert prompt == base + '（' + SCROLL_CONTEXT_NOTE + '）'
            else:
                assert prompt == base
        assert triggered, 'recipes 夹具应存在命中词表的检查文案'
