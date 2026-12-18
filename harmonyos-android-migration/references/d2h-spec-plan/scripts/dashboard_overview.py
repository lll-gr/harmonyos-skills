"""Validate optional report inputs and project AppGraph notifications without changing execution."""
import copy
import hashlib
import json
import math
from datetime import datetime, timezone
from pathlib import Path


def require(value, message):
    if not value:
        raise ValueError(message)


def prepare(data, candidate):
    if data is None:
        return {'available': False, 'stale': False, 'code': None, 'tech_stack': [], 'dependencies': [], 'tools': []}
    require(isinstance(data, dict) and data.get('schema') == 'd2h-overview/v1', 'd2h-overview/v1 required')
    timestamp = datetime.fromisoformat(data['generated_at'].replace('Z', '+00:00'))
    require(timestamp.tzinfo is not None, 'overview timestamp needs timezone')
    sources = data.get('sources')
    require(isinstance(sources, list), 'overview sources required')
    checks, identities = [], set()
    for source in sources:
        require(isinstance(source, dict) and isinstance(source.get('source_id'), str) and bool(source['source_id']) and source['source_id'] not in identities, 'unique overview source_id required')
        identities.add(source['source_id'])
        path = Path(source['path'])
        require(path.is_absolute() and isinstance(source.get('sha256'), str) and len(source['sha256']) == 64 and all(c in '0123456789abcdef' for c in source['sha256']), 'overview absolute source path and sha256 required')
        try:
            status = 'current' if hashlib.sha256(path.read_bytes()).hexdigest() == source['sha256'] else 'changed'
        except OSError:
            status = 'missing'
        checks.append({'source_id': source['source_id'], 'status': status})

    def refs(row):
        values = row.get('source_refs')
        require(isinstance(values, list) and bool(values) and all(isinstance(v, str) and v in identities for v in values), 'overview item needs known source_refs')

    code = data.get('code')
    if code is not None:
        require(isinstance(code, dict), 'overview code must be an object')
        refs(code)
        for key in ('files', 'lines'):
            require(code.get(key) is None or type(code[key]) is int and code[key] >= 0, 'nonnegative code counts or null required')
        require(isinstance(code.get('method'), str) and bool(code['method'].strip()), 'code counting method required')
        require(isinstance(code.get('languages', []), list), 'code languages must be an array')
        for row in code.get('languages', []):
            require(isinstance(row, dict) and isinstance(row.get('name'), str), 'language name required')
            require(all(type(row.get(k)) is int and row[k] >= 0 for k in ('files', 'lines')), 'language file/line counts required')
    for group in ('tech_stack', 'dependencies', 'tools', 'blockers'):
        rows = data.get(group, [])
        require(isinstance(rows, list), f'overview {group} must be an array')
        for row in rows:
            require(isinstance(row, dict) and isinstance(row.get('name'), str) and bool(row['name'].strip()), f'{group} item name required')
            refs(row)
            if group == 'blockers':
                require(row.get('status') in ('open', 'resolved'), 'blocker status must be open/resolved')
                require(isinstance(row.get('reason'), str) and bool(row['reason'].strip()), 'blocker reason required')
            if group == 'dependencies':
                require('blocking' not in row or type(row['blocking']) is bool, 'dependency blocking must be explicit boolean')
                require(row.get('kind') in ('sdk', 'so', 'library'), 'dependency kind must be sdk/so/library')
                require(row.get('provision') in ('self-build', 'provide-binary', 'platform-sdk', 'replace', 'unknown'), 'dependency provision decision required')
                require(isinstance(row.get('reason'), str) and bool(row['reason'].strip()), 'dependency assessment reason required')
            if group == 'tools':
                require(row.get('status') in ('passed', 'failed', 'missing', 'unknown'), 'tool status must reflect actual check results')
    result = copy.deepcopy(data)
    result.update(available=True, source_checks=checks,
                  stale=any(c['status'] != 'current' for c in checks) or 'candidate' in data and data['candidate'] != candidate)
    return result


def read_analysis(file, now=None):
    if file is None:
        return None
    content = Path(file).read_text(encoding='utf-8')
    # A concurrently appended last line is not an event until its newline is present.
    lines = content.split('\n')[:-1]
    run_id, sequence, latest, terminal = None, 0, None, None
    warnings, summary_counts = [], None
    for line in lines:
        if not line.strip():
            continue
        event = json.loads(line)
        require(event.get('schema') == 'appgraph-progress/v1', 'unsupported analysis progress schema')
        require(isinstance(event.get('run_id'), str) and bool(event['run_id']), 'analysis run_id required')
        if run_id is None:
            run_id = event['run_id']
        require(event['run_id'] == run_id, 'one AppGraph run per progress file required')
        require(type(event.get('sequence')) is int and event['sequence'] == sequence + 1, 'analysis progress sequence gap')
        require(terminal is None, 'analysis event after terminal event')
        require(event.get('status') in ('started', 'progress', 'completed', 'warning', 'failed'), 'unknown analysis event status')
        require(isinstance(event.get('phase'), str), 'analysis phase required')
        for key in ('current', 'total'):
            require(event.get(key) is None or type(event[key]) in (int, float) and math.isfinite(event[key]) and event[key] >= 0, 'invalid analysis count')
        sequence, latest = event['sequence'], event
        if event['status'] == 'warning':
            warnings.append({k: event[k] for k in ('phase', 'message', 'counts') if k in event})
        if event['status'] == 'completed' and isinstance(event.get('counts'), dict):
            summary_counts = event['counts']
        if event['phase'] == 'analysis' and event['status'] in ('completed', 'failed'):
            terminal = event['status']
    if latest is None:
        return {'state': 'unknown', 'message': '暂无完整进度事件', 'latest': None, 'stale': True}
    timestamp = datetime.fromisoformat(latest['timestamp'].replace('Z', '+00:00'))
    require(timestamp.tzinfo is not None, 'analysis timestamp needs timezone')
    age = max(0, ((now or datetime.now(timezone.utc)) - timestamp).total_seconds())
    return {'state': terminal or ('failed' if latest['status'] == 'failed' else 'running'), 'latest': latest, 'run_id': run_id, 'sequence': sequence,
            'warnings': warnings, 'summary_counts': summary_counts,
            'age_seconds': round(age, 1), 'stale': terminal is None and age > 30}
