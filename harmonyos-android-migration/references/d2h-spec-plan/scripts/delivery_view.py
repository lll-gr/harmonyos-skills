"""Read-only delivery projection. Acceptance always comes from spec_runtime.derive."""
import json
import hashlib

LAYERS = ('mvp', 'core', 'full')


def ratio(items):
    total = len(items)
    accepted = sum(bool(i['accepted']) for i in items)
    percent = (100.0 if accepted == total else min(99.9, round(100 * accepted / total, 1))) if total else None
    return {'total': total, 'accepted': accepted, 'percent': percent,
            'unplanned': sum(i.get('spec_id') is None for i in items)}


def progress(features, view):
    if not view['scope_tracking']:
        return {'configured': False, 'scope_tracking': False, 'selected': None, 'full': None, 'layers': {}}
    rows = []
    for feature in features['features']:
        for item in view['feature_progress'][feature['feature_id']]['items']:
            if feature['scope_status'] == 'excluded' or item['status'] == 'excluded':
                continue
            selected = feature['scope_status'] == 'included' and not feature['needs_clarification'] and item['status'] == 'included' and item['milestone'] != 'unassigned'
            rows.append(dict(item, feature_id=feature['feature_id'], selected=selected))
    config = features.get('delivery')
    result = {'configured': config is not None, 'scope_tracking': True, 'target': config['target'] if config else None,
              'customized': config['customized'] if config else None, 'selected': ratio([i for i in rows if i['selected']]),
              'full': ratio(rows), 'layers': {}}
    if config:
        mapping = {(r['feature_id'], r['scope_id']): r['layer'] for r in config['scope_layers']}
        for index, layer in enumerate(LAYERS):
            result['layers'][layer] = {
                'increment': ratio([i for i in rows if mapping[(i['feature_id'], i['scope_id'])] == layer]),
                'cumulative': ratio([i for i in rows if mapping[(i['feature_id'], i['scope_id'])] in LAYERS[:index + 1]])}
    return result


def snapshot(plan, features, state, view, captured_at, baseline=None):
    """Capture raw status and current proof together; baseline never substitutes for evidence."""
    if view['running']:
        activity = {'phase': 'implementation', 'label': '正在实施'}
    elif view['validation_debt']['specs']:
        activity = {'phase': 'verification', 'label': '有待验证或修复范围'}
    elif state['candidate'] is None:
        activity = {'phase': 'planning', 'label': '已有规划，尚未建立实现候选'}
    else:
        activity = {'phase': 'waiting', 'label': '当前无在途实现，等待下一步调度或 Review'}
    before = {(f['feature_id'], i['scope_id']): i for f in (baseline or {}).get('features', []) for i in f.get('scope_items', [])}
    current = {(f['feature_id'], i['scope_id']): (f, i) for f in features['features'] for i in f.get('scope_items', [])}
    review = []
    for key, (feature, item) in current.items():
        derived = next((i for i in view['feature_progress'].get(key[0], {}).get('items', []) if i['scope_id'] == key[1]), {})
        old = before.get(key)
        difference = 'baseline-unavailable' if baseline is None else 'added' if old is None else 'changed' if any(old.get(k) != item.get(k) for k in ('description', 'acceptance')) else 'unchanged'
        review.append({'feature_id': key[0], 'scope_id': key[1], 'description': item['description'], 'difference': difference,
                       'status': item['status'], 'spec_id': derived.get('spec_id'), 'accepted': derived.get('accepted', False),
                       'baseline': old, 'current': item, 'manual_review': 'pending'})
    for key, item in before.items():
        if key not in current:
            review.append({'feature_id': key[0], 'scope_id': key[1], 'description': item['description'], 'difference': 'missing-from-current',
                           'status': 'unknown', 'spec_id': None, 'accepted': False, 'baseline': item, 'current': None, 'manual_review': 'pending'})
    starts = {}
    for entry in state['events']:
        event = entry['event']
        if event['type'] == 'start':
            starts[event['spec_id']] = entry['timestamp']
    # A task clock is the elapsed dispatch interval, not accumulated worker effort.
    timing = {'task_started_at': {sid: starts[sid] for sid in view['running'] if sid in starts}}
    return {'schema': 'd2h-dashboard/v1', 'captured_at': captured_at, 'activity': activity, 'timing': timing, 'feature_plan': features, 'plan': plan,
            'execution': {k: state[k] for k in ('schema', 'candidate', 'plan_hash', 'feature_hash', 'tasks')},
            'event_sequence': len(state['events']), 'derived': view, 'review': {
                'baseline_available': baseline is not None,
                'baseline_revision': baseline['revision'] if baseline else None,
                'baseline_hash': hashlib.sha256(json.dumps(baseline, sort_keys=True, ensure_ascii=False).encode()).hexdigest() if baseline else None,
                'items': review}}


def html(data, template):
    # Payload may contain source/user text, including closing script tags.
    payload = json.dumps(data, ensure_ascii=False).replace('<', '\\u003c').replace('\u2028', '\\u2028').replace('\u2029', '\\u2029')
    return template.replace('/*__D2H_SNAPSHOT__*/null', payload)
