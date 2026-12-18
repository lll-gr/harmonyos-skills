#!/usr/bin/env python3
"""Validate a feature planning handoff, without inferring feature semantics."""

import importlib.util
import argparse
import json
from pathlib import Path


def validate_delivery(data, require):
    """Optional, explicit scope tiers; scope_items remain the authorization source."""
    delivery = data.get('delivery')
    if delivery is None:
        return
    require(data.get('schema') == 'd2h-feature-plan/v2', 'delivery requires v2 scope tracking')
    if not isinstance(delivery, dict):
        require(False, 'delivery must be an object')
        return
    tiers = {'mvp': 0, 'core': 1, 'full': 2}
    target = delivery.get('target')
    require(isinstance(target, str) and target in tiers, 'delivery target must be mvp/core/full')
    require(type(delivery.get('customized')) is bool, 'delivery customized must be boolean')
    require(isinstance(delivery.get('reason'), str) and bool(delivery['reason'].strip()), 'delivery reason required')
    feature_rows = data.get('features') if isinstance(data.get('features'), list) else []
    items = {(f.get('feature_id'), i.get('scope_id')): (f, i) for f in feature_rows if isinstance(f, dict) and isinstance(f.get('scope_items'), list) for i in f['scope_items'] if isinstance(i, dict) and isinstance(f.get('feature_id'), str) and isinstance(i.get('scope_id'), str)}
    remaining = {key for key, (f, i) in items.items() if f.get('scope_status') != 'excluded' and i.get('status') != 'excluded'}
    rows = delivery.get('scope_layers')
    require(isinstance(rows, list), 'delivery scope_layers must be an array')
    mapping = {}
    for row in rows if isinstance(rows, list) else []:
        if not isinstance(row, dict) or not isinstance(row.get('feature_id'), str) or not isinstance(row.get('scope_id'), str):
            require(False, 'delivery needs feature_id/scope_id references')
            continue
        key = (row['feature_id'], row['scope_id'])
        require(key in items, 'delivery references unknown scope')
        require(key not in mapping, 'delivery scope mapped more than once')
        layer = row.get('layer')
        require(isinstance(layer, str) and layer in tiers, 'delivery layer must be mvp/core/full')
        mapping[key] = layer if isinstance(layer, str) else None
    require(remaining <= mapping.keys(), 'delivery must map every non-excluded scope, including deferred/unresolved')
    if delivery.get('customized') is False and isinstance(target, str) and target in tiers:
        expected = {key for key in remaining if tiers.get(mapping.get(key), 99) <= tiers[delivery['target']]}
        selected = {key for key in remaining if items[key][0].get('scope_status') == 'included' and not items[key][0].get('needs_clarification') and items[key][1].get('status') == 'included' and items[key][1].get('milestone') != 'unassigned'}
        require(expected == selected, 'delivery preset must match authorized scope; use customized=true for local adjustments')


def validate(data, previous=None, check_analysis=True, require_delivery=False):
    errors = []

    def require(condition, message):
        if not condition:
            errors.append(message)

    def text(value):
        return isinstance(value, str) and bool(value.strip())

    def records(key, id_key):
        items = data.get(key)
        if not isinstance(items, list):
            errors.append(f"{key} must be an array")
            return {}
        result = {}
        for item in items:
            if not isinstance(item, dict) or not text(item.get(id_key)):
                errors.append(f"{key} entries require {id_key}")
                continue
            identity = item[id_key]
            require(identity not in result, f"duplicate {id_key}: {identity}")
            result[identity] = item
        return result

    if not isinstance(data, dict):
        return ["plan must be an object"]
    require(data.get("schema") in {"d2h-feature-plan/v1", "d2h-feature-plan/v2"}, "unsupported schema")
    revision = data.get("revision")
    require(type(revision) is int and revision > 0, "revision must be a positive integer")
    sources = records("sources", "source_id")
    milestones = records("milestones", "milestone_id")
    features = records("features", "feature_id")
    require("unassigned" not in milestones, "unassigned is a reserved milestone")
    for identity, source in sources.items():
        require(source.get("kind") in {"facts", "utg", "inventory", "source", "user"}, f"{identity}: invalid source kind")
        require(text(source.get("locator")) and text(source.get("revision")), f"{identity}: locator and revision required")
    for identity, milestone in milestones.items():
        require(text(milestone.get("title")), f"{identity}: title required")
        checks = milestone.get("acceptance")
        require(isinstance(checks, list) and bool(checks) and all(text(c) for c in checks), f"{identity}: acceptance required")

    graph = {}
    for identity, feature in features.items():
        require(text(feature.get("title")), f"{identity}: title required")
        origin = feature.get("origin")
        require(origin in {"extracted", "user", "merged"}, f"{identity}: invalid origin")
        refs = feature.get("source_refs")
        kinds = set()
        require(isinstance(refs, list) and bool(refs), f"{identity}: source_refs required")
        for ref in refs if isinstance(refs, list) else []:
            if not isinstance(ref, dict) or not text(ref.get("ref")) or ref.get("source_id") not in sources:
                errors.append(f"{identity}: invalid source reference")
                continue
            kind = sources[ref["source_id"]].get("kind")
            if isinstance(kind, str):
                kinds.add(kind)
        if origin in {"user", "merged"}:
            require("user" in kinds, f"{identity}: user provenance required")
        if origin in {"extracted", "merged"}:
            require(bool(kinds - {"user"}), f"{identity}: extracted provenance required")
        require(feature.get("user_priority") in {"must", "normal", "later"}, f"{identity}: invalid priority")
        status = feature.get("scope_status")
        require(status in {"included", "deferred", "excluded"}, f"{identity}: invalid scope status")
        if status in {"deferred", "excluded"}:
            require(text(feature.get("reason")), f"{identity}: scope change reason required")
        require(feature.get("milestone") in [*milestones, "unassigned"], f"{identity}: unknown milestone")
        for key in (("required_scope", "acceptance") if data.get("schema") == "d2h-feature-plan/v1" else ("acceptance",)):
            values = feature.get(key)
            require(isinstance(values, list) and bool(values) and all(text(v) for v in values), f"{identity}: {key} must be nonempty strings")
        deferred = feature.get("deferred_scope", [])
        require(isinstance(deferred, list), f"{identity}: deferred_scope must be an array")
        for item in deferred if isinstance(deferred, list) else []:
            require(isinstance(item, dict) and text(item.get("description")) and item.get("target_milestone") in [*milestones, "unassigned"], f"{identity}: invalid deferred scope")
        if data.get("schema") == "d2h-feature-plan/v2":
            items = feature.get("scope_items")
            require(isinstance(items, list) and bool(items), f"{identity}: scope_items required")
            seen = set()
            for item in items if isinstance(items, list) else []:
                if not isinstance(item, dict) or not text(item.get("scope_id")):
                    errors.append(f"{identity}: scope_id required")
                    continue
                scope_id = item["scope_id"]
                require(scope_id not in seen, f"{identity}: duplicate scope_id {scope_id}")
                seen.add(scope_id)
                require(text(item.get("description")), f"{identity}/{scope_id}: description required")
                require(item.get("status") in {"included", "deferred", "excluded", "unresolved"}, f"{identity}/{scope_id}: invalid scope status")
                require(item.get("milestone") in [*milestones, "unassigned"], f"{identity}/{scope_id}: unknown milestone")
                require(isinstance(item.get("acceptance"), list) and bool(item["acceptance"]) and all(text(v) for v in item["acceptance"]), f"{identity}/{scope_id}: acceptance required")
                if item.get("status") != "included":
                    require(text(item.get("reason")), f"{identity}/{scope_id}: disposition reason required")
            require("required_scope" not in feature and "deferred_scope" not in feature, f"{identity}: v2 uses scope_items as sole scope source")
        derived = feature.get("derived_from")
        require(isinstance(derived, list) and all(text(v) and v != identity for v in derived), f"{identity}: invalid derived_from")
        require(type(feature.get("needs_clarification")) is bool, f"{identity}: needs_clarification must be boolean")
        targets = feature.get("requested_before")
        require(isinstance(targets, list), f"{identity}: requested_before must be an array")
        graph[identity] = []
        for target in targets if isinstance(targets, list) else []:
            if not text(target) or target not in features or target == identity:
                errors.append(f"{identity}: invalid requested_before target: {target}")
                continue
            require(feature.get("milestone") == features[target].get("milestone"), f"{identity}: ordering crosses milestones: {target}")
            graph[identity].append(target)

    validate_delivery(data, require)
    if require_delivery and not errors:
        delivery = data.get('delivery')
        require(isinstance(delivery, dict), 'usable delivery presets require explicit delivery configuration')
        if isinstance(delivery, dict):
            eligible = {(f.get('feature_id'), i.get('scope_id')) for f in features.values() if f.get('scope_status') != 'excluded' for i in f.get('scope_items', []) if i.get('status') != 'excluded'}
            rows = delivery.get('scope_layers')
            for index, target in enumerate(('mvp', 'core', 'full')):
                layers = ('mvp', 'core', 'full')[:index + 1]
                keys = {(r.get('feature_id'), r.get('scope_id')) for r in rows if isinstance(r, dict) and r.get('layer') in layers} if isinstance(rows, list) else set()
                require(bool(keys & eligible), f'{target} preset has no selectable scope; assess scope_layers instead of assigning every item to full')

    # Iterative topological check supports large inventories without recursion limits.
    indegree = dict.fromkeys(graph, 0)
    for targets in graph.values():
        for target in targets:
            indegree[target] += 1
    ready = [key for key, degree in indegree.items() if degree == 0]
    visited = 0
    while ready:
        visited += 1
        for target in graph[ready.pop()]:
            indegree[target] -= 1
            if indegree[target] == 0:
                ready.append(target)
    require(visited == len(graph), "requested_before contains a cycle")
    changes = data.get("changes")
    require(isinstance(changes, list), "changes must be an array")
    for change in changes if isinstance(changes, list) else []:
        if not isinstance(change, dict):
            errors.append("invalid change record")
            continue
        number = change.get("revision")
        require(type(number) is int and type(revision) is int and 1 <= number <= revision, "invalid change revision")
        require(change.get("actor") in {"user", "ai", "import"} and text(change.get("summary")), "change actor and summary required")
        ids = change.get("feature_ids")
        require(isinstance(ids, list) and all(text(v) and v in features for v in ids), "change references unknown features")
    require(isinstance(data.get("open_questions"), list), "open_questions must be an array")
    if previous is not None:
        if not isinstance(previous, dict) or (previous.get("schema"), data.get("schema")) not in {("d2h-feature-plan/v1", "d2h-feature-plan/v1"), ("d2h-feature-plan/v1", "d2h-feature-plan/v2"), ("d2h-feature-plan/v2", "d2h-feature-plan/v2")}:
            errors.append("unsupported feature schema transition")
        else:
            old_revision = previous.get("revision")
            if data != previous:
                require(type(revision) is int and type(old_revision) is int and revision == old_revision + 1, "changed plan must increment revision by one")
                require(isinstance(changes, list) and any(isinstance(c, dict) and c.get("revision") == revision for c in changes), "changed plan needs a current revision event")
            old_changes = previous.get("changes", [])
            require(isinstance(changes, list) and changes[:len(old_changes)] == old_changes, "previous change history must be preserved")
            for feature in features.values():
                old = next((f for f in previous.get("features", []) if f.get("feature_id") == feature["feature_id"]), {})
                old_scope = {v["scope_id"] for v in old.get("scope_items", [])}
                new_scope = {v["scope_id"] for v in feature.get("scope_items", [])}
                require(old_scope <= new_scope, "previous scope IDs must be retained; exclude replaced scope items")
            old_ids = {f["feature_id"] for f in previous.get("features", []) if isinstance(f, dict) and text(f.get("feature_id"))}
            require(old_ids <= features.keys(), "previous feature IDs must be retained; exclude replaced features")
    if not errors and check_analysis:
        loader = importlib.util.spec_from_file_location('analysis_handoff', Path(__file__).with_name('analysis_handoff.py'))
        handoff = importlib.util.module_from_spec(loader)
        loader.loader.exec_module(handoff)
        errors.extend(handoff.validate_links(data))
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("--previous", type=Path)
    parser.add_argument("--require-delivery", action="store_true", help="Require explicit, nonempty MVP/core/full cumulative presets")
    args = parser.parse_args()
    try:
        data = json.loads(args.plan.read_text(encoding="utf-8"))
        previous = json.loads(args.previous.read_text(encoding="utf-8")) if args.previous else None
        errors = validate(data, previous, require_delivery=args.require_delivery)
    except (OSError, ValueError) as error:
        errors = [str(error)]
    for error in errors:
        print(f"ERROR: {error}")
    print(json.dumps({"errors": len(errors)}, ensure_ascii=False))
    return bool(errors)


if __name__ == "__main__":
    raise SystemExit(main())
