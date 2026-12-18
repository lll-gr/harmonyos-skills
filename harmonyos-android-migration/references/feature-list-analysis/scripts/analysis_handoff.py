"""Read-only bindings between analysis reports, versioned requirements and dashboard metadata."""
import hashlib
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path


FEATURE_LIST_REQUIRED = ["trigger", "result", "priority", "evidence"]


def validate_legacy_report(data):
    errors = []
    for field in ("project", "feature_list", "summary"):
        if field not in data:
            errors.append("缺少必填字段: {}".format(field))
    if errors:
        return errors
    if not isinstance(data["project"], str) or not data["project"].strip():
        errors.append("project 必须是非空字符串")
    if not isinstance(data["feature_list"], list) or not data["feature_list"]:
        errors.append("feature_list 必须是非空数组")
    else:
        for idx, row in enumerate(data["feature_list"], 1):
            if not isinstance(row, dict):
                errors.append("feature_list 第 {} 行不是对象".format(idx))
                continue
            for field in FEATURE_LIST_REQUIRED:
                value = str(row.get(field, "") or "").strip()
                if not value:
                    errors.append("feature_list 第 {} 行缺少必填字段 {}".format(idx, field))
            if str(row.get("priority", "")).strip() not in ("P0", "P1", "P2"):
                errors.append("feature_list 第 {} 行 priority 必须是 P0/P1/P2".format(idx))
    if not isinstance(data["summary"], list) or not data["summary"]:
        errors.append("summary 必须是非空数组")
    return errors


def inventory_view(data):
    """Read-only presentation projection; source references keep /features/N."""
    result = {'project': data.get('title', ''), 'feature_list': [], 'summary': [],
              'tech_stack': [], 'sdk_dependencies': [], 'permissions': [], 'user_inputs': [],
              'uncovered': [{'component': 'inventory question', 'reason': str(q), 'evidence': ''}
                            for q in data.get('open_questions', [])]}
    for i, feature in enumerate(data['features']):
        evidence = []
        implementations = feature.get('implementations', {})
        for repo_id, impl in implementations.items():
            evidence.extend(f"{repo_id}:{e.get('path', '')}:{e.get('line_start', '')}" for e in impl.get('evidence', []))
            for tech in impl.get('technology_stack', []):
                result['tech_stack'].append({'item': tech, 'conclusion': repo_id, 'evidence': '; '.join(evidence), 'impact': ' / '.join(feature['path'])})
            for dep in impl.get('external_dependencies', {}).get('items', []):
                result['sdk_dependencies'].append({'sdk': dep['name'], 'category': dep['kind'],
                    'harmony_support': '待确认', 'alternative': dep.get('purpose', ''),
                    'evidence': f"/features/{i}/implementations/{repo_id}/external_dependencies", 'provenance': dep.get('provenance', 'unknown')})
        result['feature_list'].append({'trigger': feature.get('trigger', ''), 'result': feature.get('effect', ''),
            'condition': ' / '.join(feature.get('conditions', [])), 'carrier': ' / '.join(feature['path']),
            'priority': feature.get('release_stage', 'uncertain'), 'note': feature.get('release_rationale', ''),
            'evidence': '; '.join(evidence), 'implementations': implementations})
    return result


def load_report(path):
    path = Path(path).resolve()
    raw = path.read_bytes()
    data = json.loads(raw)
    if not isinstance(data, dict):
        raise ValueError('feature-analysis report must be an object')
    if data.get('schema_version') == '1.1':
        checker = Path(__file__).with_name('validate_inventory.py')
        try:
            result = subprocess.run([sys.executable, str(checker), str(path)], capture_output=True, text=True, timeout=60)
        except subprocess.TimeoutExpired as error:
            raise ValueError('inventory validation timed out') from error
        if result.returncode:
            raise ValueError('inventory validation failed: ' + result.stdout + result.stderr)
        if not data.get('features'):
            raise ValueError('inventory requires at least one feature for migration planning')
        return {'path': str(path), 'sha256': hashlib.sha256(raw).hexdigest(), 'pointer_prefix': '/features/',
                'source_schema': 'inventory/1.1', 'inventory': data, 'data': inventory_view(data)}
    errors = validate_legacy_report(data)
    if errors:
        raise ValueError('; '.join(errors))
    fingerprint = data.get('fingerprint')
    if not isinstance(fingerprint, dict) or not isinstance(fingerprint.get('value'), str) or not fingerprint['value'].strip() or fingerprint.get('algorithm') == 'none':
        raise ValueError('feature-analysis source fingerprint required; rerun analysis')
    for key in ('tech_stack', 'sdk_dependencies', 'user_inputs', 'permissions', 'uncovered'):
        if not isinstance(data.get(key, []), list) or any(not isinstance(row, dict) for row in data.get(key, [])):
            raise ValueError('feature-analysis ' + key + ' must be an object array')
    return {'path': str(path), 'sha256': hashlib.sha256(raw).hexdigest(), 'pointer_prefix': '/feature_list/', 'data': data}



def validate_links(features):
    errors = []
    for source in features.get('sources', []):
        if not isinstance(source, dict) or source.get('kind') not in ('inventory', 'source') or not isinstance(source.get('locator'), str) or Path(source['locator']).name not in ('feature-analysis.json', 'inventory.json'):
            continue
        try:
            if not Path(source['locator']).is_absolute():
                raise ValueError('feature-analysis locator must be absolute')
            report = load_report(source['locator'])
            if source.get('revision') != 'sha256:' + report['sha256']:
                raise ValueError('feature-analysis report hash changed; revise upstream plan before Spec dispatch')
            expected = {report['pointer_prefix'] + str(i) for i in range(len(report['data']['feature_list']))}
            seen = set()
            for feature in features.get('features', []):
                for ref in feature.get('source_refs', []):
                    if ref.get('source_id') == source['source_id']:
                        pointer = ref.get('ref')
                        if pointer not in expected:
                            raise ValueError('feature-analysis ref must identify an existing ' + report['pointer_prefix'] + 'N row')
                        seen.add(pointer)
            if seen != expected:
                raise ValueError('every analysis feature row needs explicit planning coverage, including deferred/excluded/unresolved')
        except (OSError, ValueError, KeyError, TypeError) as error:
            errors.append(str(error))
    return errors


def dashboard_report(path, features):
    report = load_report(path)
    sources = [s for s in features['sources'] if s.get('kind') in ('inventory', 'source') and Path(s.get('locator', '')).resolve() == Path(report['path']) and s.get('revision') == 'sha256:' + report['sha256']]
    if not sources:
        raise ValueError('--feature-analysis must be bound by the current features.json source path and report hash')
    errors = validate_links(features)
    if errors:
        raise ValueError('; '.join(errors))
    data = report['data']
    overview = {'schema': 'd2h-overview/v1', 'generated_at': datetime.now(timezone.utc).isoformat(),
                'source_revision': 'analysis-report-sha256:' + report['sha256'],
                'sources': [{'source_id': 'feature-analysis', 'path': report['path'], 'sha256': report['sha256']}],
                'tech_stack': [], 'dependencies': [], 'tools': [], 'blockers': []}
    refs = ['feature-analysis']
    stack_path = Path(report['path']).with_name('stack.json')
    if report.get('source_schema') != 'inventory/1.1' and stack_path.exists():
        stack_raw = stack_path.read_bytes()
        stack = json.loads(stack_raw)
        fp = data['fingerprint']
        if not isinstance(stack, dict) or any(stack.get('fingerprint', {}).get(k) != fp.get(k) for k in ('algorithm', 'value')):
            raise ValueError('stack.json fingerprint differs from feature-analysis; rerun consistent analysis')
        languages = stack.get('languages')
        if not isinstance(languages, dict) or any(not isinstance(row, dict) or any(type(row.get(k)) is not int or row[k] < 0 for k in ('files', 'lines')) for row in languages.values()):
            raise ValueError('stack.json language counts invalid')
        overview['sources'].append({'source_id': 'analysis-stack', 'path': str(stack_path), 'sha256': hashlib.sha256(stack_raw).hexdigest()})
        overview['code'] = {'files': sum(row['files'] for row in languages.values()), 'lines': sum(row['lines'] for row in languages.values()),
            'languages': [dict(name=name, files=row['files'], lines=row['lines']) for name, row in languages.items()],
            'method': 'feature-list-analysis analyze_stack.py identified source extensions and physical lines; completeness not independently verified',
            'source_refs': ['analysis-stack']}

    for row in data.get('tech_stack', []):
        overview['tech_stack'].append({'name': row.get('item') or '分析项未命名', 'scope': str(row.get('conclusion', '')), 'evidence': row.get('evidence', ''), 'impact': row.get('impact', ''), 'source_refs': refs})
    for i, row in enumerate(data.get('sdk_dependencies', [])):
        name = str(row.get('sdk') or '未命名依赖')
        category = str(row.get('category', '')).lower()
        kind = 'so' if 'so' in category or name.lower().endswith('.so') else 'sdk' if 'sdk' in category or 'sdk' in name.lower() else 'library'
        overview['dependencies'].append({'name': name, 'kind': kind, 'platform': 'Android → HarmonyOS', 'provision': 'unknown',
            'status': '报告适配结论：' + str(row.get('harmony_support') or '待确认'),
            'reason': '尚未确认自编译或供应商产物处置；' + str(row.get('alternative', '')),
            'evidence': row.get('evidence', ''), 'analysis_ref': '/sdk_dependencies/' + str(i), 'source_refs': refs})
    for row in data.get('user_inputs', []):
        overview['blockers'].append({'name': row.get('item') or '用户待提供项', 'category': row.get('kind') or '接入准备',
            'status': 'open', 'reason': row.get('reason') or '报告记录待提供，实际准备状态待复核',
            'action': row.get('usage') or '核对报告并补齐所需配置', 'evidence': row.get('evidence', ''), 'source_refs': refs})
    return report, overview
