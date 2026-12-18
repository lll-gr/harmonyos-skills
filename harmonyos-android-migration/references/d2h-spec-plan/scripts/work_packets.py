"""Explicit work-packet readiness and shared-state contracts; no source inference."""

POLICY = 'required-v1'
LAYERS = {'static', 'logic', 'integration', 'device'}


def enabled(plan):
    return plan.get('work_packet_policy') == POLICY


def validate(plan, specs, require, strings):
    require(plan.get('work_packet_policy') in (None, POLICY), 'unsupported work_packet_policy')
    contracts = plan.get('shared_contracts', [])
    require(isinstance(contracts, list), 'shared_contracts must be an array')
    seen = set()
    for contract in contracts:
        require(isinstance(contract, dict), 'shared contract must be an object')
        identity = contract.get('state_id')
        require(isinstance(identity, str) and bool(identity.strip()) and identity not in seen, 'unique shared state_id required')
        seen.add(identity)
        producer = contract.get('producer_spec_id')
        readers = strings(contract.get('consumer_spec_ids'), 'shared state consumers', True)
        require(producer in specs and all(s in specs and s != producer for s in readers), 'unknown/self shared contract participant')
        capability = contract.get('capability')
        require(any(c['capability'] == capability for c in specs[producer]['provides']), 'shared state capability must be provided by producer')
        require(all(capability in specs[s]['requires'] for s in readers), 'shared state consumers must require its capability')
        checks = strings(contract.get('checks'), 'shared contract checks', True)
        participants = [producer, *readers]
        allowed = {c for sid in participants for c in specs[sid]['checks']}
        require(set(checks) <= allowed and all(set(checks) & set(specs[s]['checks']) for s in participants), 'shared state needs checks from every participant')
    for sid, spec in specs.items():
        layers = spec.get('testing', {}).get('layers')
        if layers is not None:
            require(isinstance(layers, list), 'testing.layers must be an array')
            checks = set()
            for layer in layers:
                require(isinstance(layer, dict) and layer.get('check_id') in spec['checks'], 'unknown layered check')
                require(layer['check_id'] not in checks, 'duplicate layered check')
                checks.add(layer['check_id'])
                require(layer.get('layer') in LAYERS, 'unsupported validation layer')
                require(isinstance(layer.get('reason'), str) and bool(layer['reason'].strip()), 'validation layer reason required')
        brief = spec.get('implementation_brief')
        if brief is not None:
            require(isinstance(brief, dict), f'{sid}: implementation_brief must be an object')
            for key in ('behavior_notes', 'invariants', 'known_pitfalls', 'open_questions'):
                if key in brief:
                    strings(brief[key], f'{sid}.implementation_brief.{key}')


def readiness_gaps(plan, spec):
    if not enabled(plan):
        return []
    gaps = []
    brief = spec.get('implementation_brief') or {}
    if not brief.get('behavior_notes'):
        gaps.append('implementation_brief.behavior_notes missing')
    for key in ('invariants', 'known_pitfalls', 'open_questions'):
        if key not in brief:
            gaps.append(f'implementation_brief.{key} missing (use [] when reviewed and empty)')
    gaps.extend('unresolved: ' + q for q in brief.get('open_questions', []))
    covered = {i['check_id'] for i in (spec['testing'].get('layers') or [])}
    gaps.extend('validation layer missing: ' + c for c in sorted(set(spec['checks']) - covered))
    for contract in plan.get('shared_contracts', []):
        if spec['spec_id'] in [contract['producer_spec_id'], *contract['consumer_spec_ids']]:
            for field in ('channel', 'payload', 'initialization', 'lifecycle'):
                if not isinstance(contract.get(field), str) or not contract[field].strip():
                    gaps.append(f"shared state {contract['state_id']}: {field} missing")
    return gaps


def interface_ready(plan, task, capability, candidate, file_hash):
    if not enabled(plan):
        return True
    receipt = task.get('interfaces', {}).get(capability)
    if not receipt or not candidate or receipt['candidate'] != candidate:
        return False
    try:
        return bool(receipt['code_files']) and all(file_hash(ref['path']) == ref['sha256'] for ref in receipt['code_files'])
    except (KeyError, OSError, TypeError):
        return False


def packet(plan, spec, task, candidate, file_hash):
    """Materialize only this Spec's planning fields; receipts remain runtime-owned."""
    return {'goal': list(spec['scope']), 'source_refs': list(spec['evidence_refs']), 'target_paths': list(spec['allocation']['owned_paths']), 'implementation_brief': spec.get('implementation_brief'), 'validation_layers': (spec['testing'].get('layers') or []), 'shared_contracts': [c for c in plan.get('shared_contracts', []) if spec['spec_id'] in [c['producer_spec_id'], *c['consumer_spec_ids']]], 'confirmed_interfaces': {cap: receipt for cap, receipt in task.get('interfaces', {}).items() if interface_ready(plan, task, cap, candidate, file_hash)}}
