#!/usr/bin/env python3
"""Validate hierarchy, repository coverage, confidence, and source citations."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path


STATUSES = {"implemented", "partial", "mock", "unreachable", "absent", "uncertain", "not-applicable"}
CONFIDENCES = {"high", "medium", "low"}
KINDS = {"screen", "surface", "tab", "menu", "dialog", "action", "setting", "flow-step", "external"}
EVIDENCE_TYPES = {"entry", "route_declaration", "navigation_call", "ui_label", "ui_interaction", "menu_item", "visibility_condition", "effect", "test", "doc"}
EVIDENCE_TYPES |= {"tech_stack", "dependency_declaration", "native_library", "permission_declaration", "permission_request"}
VISIBLE_TYPES = {"ui_label", "menu_item"}
ACTION_TYPES = {"navigation_call", "ui_interaction", "route_declaration", "effect"}
RELEASE_STAGES = {"mvp", "core", "full", "uncertain"}
TECHNOLOGIES = {"java", "kotlin", "cpp", "react-native", "flutter", "h5", "swift", "objective-c", "arkts", "javascript", "typescript", "other", "unknown"}
TECHNICAL_STATUSES = {"present", "none", "uncertain", "not-applicable"}
DEPENDENCY_KINDS = {"sdk", "so"}
PROVENANCE = {"open-source", "closed-source", "mixed", "unknown"}
LINKAGES = {"direct", "transitive", "dynamic", "unknown"}
PERMISSION_REQUIREMENTS = {"install-time", "runtime", "special", "conditional", "unknown"}


def validate_citations(items: object, label: str, repo_id: str, repo_map: dict[str, Path], line_counts: dict[Path, int], errors: list[str]) -> set[str]:
    if not isinstance(items, list):
        errors.append(f"{label} must be an array")
        return set()
    types: set[str] = set()
    for evidence_index, citation in enumerate(items):
        citation_label = f"{label}[{evidence_index}]"
        if not isinstance(citation, dict):
            errors.append(f"{citation_label} must be an object")
            continue
        evidence_type = citation.get("type")
        if evidence_type not in EVIDENCE_TYPES:
            errors.append(f"{citation_label}.type invalid: {evidence_type}")
        else:
            types.add(evidence_type)
        rel = citation.get("path")
        line_start = citation.get("line_start")
        if not isinstance(rel, str) or not rel or Path(rel).is_absolute() or ".." in Path(rel).parts:
            errors.append(f"{citation_label}.path must be repository-relative")
            continue
        repo_root = repo_map.get(repo_id)
        source = repo_root / rel if repo_root else Path(rel)
        if not source.is_file():
            errors.append(f"{citation_label} source not found: {source}")
            continue
        if not isinstance(line_start, int) or line_start < 1:
            errors.append(f"{citation_label}.line_start must be >= 1")
        else:
            if source not in line_counts:
                try:
                    line_counts[source] = sum(1 for _ in source.open("rb"))
                except OSError:
                    line_counts[source] = 0
            if line_start > line_counts[source]:
                errors.append(f"{citation_label}.line_start exceeds file length")
        line_end = citation.get("line_end", line_start)
        if not isinstance(line_end, int) or isinstance(line_start, int) and line_end < line_start:
            errors.append(f"{citation_label}.line_end must be >= line_start")
        if not isinstance(citation.get("summary"), str) or not citation["summary"].strip():
            errors.append(f"{citation_label}.summary is required")
    return types


def validate_negative_searches(value: object, label: str, errors: list[str]) -> list[str]:
    if not isinstance(value, list):
        errors.append(f"{label} must be an array")
        return []
    searches = [item.strip() for item in value if isinstance(item, str) and item.strip()]
    if len(searches) < 2:
        errors.append(f"{label} requires at least two concrete searches")
    return searches


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inventory", type=Path)
    parser.add_argument("--strict", action="store_true", help="fail when warnings exist")
    args = parser.parse_args()
    data = json.loads(args.inventory.read_text(encoding="utf-8"))
    errors: list[str] = []
    warnings: list[str] = []

    if data.get("schema_version") != "1.2":
        errors.append("schema_version must be '1.2'")
    max_depth = data.get("max_depth")
    if max_depth != 4:
        errors.append("max_depth must be 4")

    repos = data.get("repositories")
    if not isinstance(repos, list) or not repos:
        errors.append("repositories must be a non-empty array")
        repos = []
    repo_map: dict[str, Path] = {}
    repo_platforms: dict[str, str] = {}
    for index, repo in enumerate(repos):
        label = f"repositories[{index}]"
        repo_id = repo.get("id") if isinstance(repo, dict) else None
        if not isinstance(repo_id, str) or not re.fullmatch(r"[a-z][a-z0-9_]*", repo_id):
            errors.append(f"{label}.id must be stable snake_case")
            continue
        if repo_id in repo_map:
            errors.append(f"duplicate repository id: {repo_id}")
        path = Path(str(repo.get("path", ""))).expanduser()
        if not path.is_absolute() or not path.is_dir():
            errors.append(f"{label}.path must be an existing absolute directory: {path}")
        repo_map[repo_id] = path
        repo_platforms[repo_id] = str(repo.get("platform", "")).lower()

    features = data.get("features")
    if not isinstance(features, list):
        errors.append("features must be an array")
        features = []
    seen: set[tuple[str, tuple[str, ...]]] = set()
    line_counts: dict[Path, int] = {}

    for index, feature in enumerate(features):
        label = f"features[{index}]"
        if not isinstance(feature, dict):
            errors.append(f"{label} must be an object")
            continue
        context = feature.get("entry_context")
        if not isinstance(context, str) or not context.strip():
            errors.append(f"{label}.entry_context is required")
        path_parts = feature.get("path")
        if not isinstance(path_parts, list) or not 1 <= len(path_parts) <= 4 or any(not isinstance(part, str) or not part.strip() for part in path_parts):
            errors.append(f"{label}.path must contain 1-4 non-empty strings")
            continue
        dedupe_key = (str(context), tuple(part.strip() for part in path_parts))
        if dedupe_key in seen:
            errors.append(f"duplicate path in context {context}: {' > '.join(path_parts)}")
        seen.add(dedupe_key)
        if feature.get("kind") not in KINDS:
            errors.append(f"{label}.kind must be one of {sorted(KINDS)}")
        if not isinstance(feature.get("trigger"), str) or not feature["trigger"].strip():
            errors.append(f"{label}.trigger is required")
        if not isinstance(feature.get("effect"), str) or not feature["effect"].strip():
            warnings.append(f"{label}.effect is empty")
        if not isinstance(feature.get("should_develop"), bool):
            errors.append(f"{label}.should_develop must be boolean")
        elif feature["should_develop"] is False and (not isinstance(feature.get("notes"), str) or not feature["notes"].strip()):
            errors.append(f"{label}.notes must explain why should_develop is false")
        if feature.get("release_stage") not in RELEASE_STAGES:
            errors.append(f"{label}.release_stage must be one of {sorted(RELEASE_STAGES)}")
        if not isinstance(feature.get("release_rationale"), str) or not feature["release_rationale"].strip():
            errors.append(f"{label}.release_rationale is required")

        implementations = feature.get("implementations")
        if not isinstance(implementations, dict):
            errors.append(f"{label}.implementations must be an object")
            continue
        missing = sorted(set(repo_map) - set(implementations))
        extra = sorted(set(implementations) - set(repo_map))
        if missing:
            errors.append(f"{label} missing repository statuses: {missing}")
        if extra:
            errors.append(f"{label} has unknown repository statuses: {extra}")

        for repo_id, impl in implementations.items():
            impl_label = f"{label}.implementations.{repo_id}"
            if not isinstance(impl, dict):
                errors.append(f"{impl_label} must be an object")
                continue
            status = impl.get("status")
            confidence = impl.get("confidence")
            if status not in STATUSES:
                errors.append(f"{impl_label}.status invalid: {status}")
            if confidence not in CONFIDENCES:
                errors.append(f"{impl_label}.confidence invalid: {confidence}")
            technology_stack = impl.get("technology_stack")
            if not isinstance(technology_stack, list) or any(item not in TECHNOLOGIES for item in technology_stack):
                errors.append(f"{impl_label}.technology_stack must contain only {sorted(TECHNOLOGIES)}")
                technology_stack = []
            elif len(technology_stack) != len(set(technology_stack)):
                errors.append(f"{impl_label}.technology_stack must not contain duplicates")
            if status in {"implemented", "partial", "mock", "unreachable"} and not technology_stack:
                errors.append(f"{impl_label}.technology_stack is required for status {status}")
            technology_types = validate_citations(impl.get("technology_evidence", []), f"{impl_label}.technology_evidence", repo_id, repo_map, line_counts, errors)
            if status in {"implemented", "partial", "mock", "unreachable"} and "tech_stack" not in technology_types:
                errors.append(f"{impl_label}.technology_evidence needs tech_stack evidence")

            external = impl.get("external_dependencies")
            if not isinstance(external, dict):
                errors.append(f"{impl_label}.external_dependencies must be an object")
            else:
                external_status = external.get("status")
                if external_status not in TECHNICAL_STATUSES:
                    errors.append(f"{impl_label}.external_dependencies.status invalid: {external_status}")
                if status in {"implemented", "partial", "mock", "unreachable"} and external_status == "not-applicable":
                    errors.append(f"{impl_label}.external_dependencies cannot be not-applicable for an existing implementation")
                items = external.get("items", [])
                if not isinstance(items, list):
                    errors.append(f"{impl_label}.external_dependencies.items must be an array")
                    items = []
                if external_status == "present" and not items:
                    errors.append(f"{impl_label}.external_dependencies present requires items")
                if external_status in {"none", "not-applicable"} and items:
                    errors.append(f"{impl_label}.external_dependencies {external_status} must not contain items")
                if external_status == "none":
                    validate_negative_searches(external.get("negative_searches"), f"{impl_label}.external_dependencies.negative_searches", errors)
                for item_index, item in enumerate(items):
                    item_label = f"{impl_label}.external_dependencies.items[{item_index}]"
                    if not isinstance(item, dict):
                        errors.append(f"{item_label} must be an object")
                        continue
                    if not isinstance(item.get("name"), str) or not item["name"].strip():
                        errors.append(f"{item_label}.name is required")
                    if item.get("kind") not in DEPENDENCY_KINDS:
                        errors.append(f"{item_label}.kind invalid: {item.get('kind')}")
                    if item.get("provenance") not in PROVENANCE:
                        errors.append(f"{item_label}.provenance invalid: {item.get('provenance')}")
                    if item.get("linkage") not in LINKAGES:
                        errors.append(f"{item_label}.linkage invalid: {item.get('linkage')}")
                    if not isinstance(item.get("required"), bool):
                        errors.append(f"{item_label}.required must be boolean")
                    if not isinstance(item.get("purpose"), str) or not item["purpose"].strip():
                        errors.append(f"{item_label}.purpose is required")
                    dependency_types = validate_citations(item.get("evidence", []), f"{item_label}.evidence", repo_id, repo_map, line_counts, errors)
                    if not dependency_types & {"dependency_declaration", "native_library"}:
                        errors.append(f"{item_label}.evidence needs dependency declaration or native-library evidence")
                    if not dependency_types & {"effect", "native_library"}:
                        errors.append(f"{item_label}.evidence needs feature usage, bridge, call, or load evidence")

            permissions = impl.get("android_permissions")
            if not isinstance(permissions, dict):
                errors.append(f"{impl_label}.android_permissions must be an object")
            else:
                permission_status = permissions.get("status")
                if permission_status not in TECHNICAL_STATUSES:
                    errors.append(f"{impl_label}.android_permissions.status invalid: {permission_status}")
                if repo_platforms.get(repo_id) != "android" and permission_status != "not-applicable":
                    errors.append(f"{impl_label}.android_permissions must be not-applicable for non-Android repositories")
                if repo_platforms.get(repo_id) == "android" and status in {"implemented", "partial", "mock", "unreachable"} and permission_status == "not-applicable":
                    errors.append(f"{impl_label}.android_permissions cannot be not-applicable for an Android implementation")
                permission_items = permissions.get("items", [])
                if not isinstance(permission_items, list):
                    errors.append(f"{impl_label}.android_permissions.items must be an array")
                    permission_items = []
                if permission_status == "present" and not permission_items:
                    errors.append(f"{impl_label}.android_permissions present requires items")
                if permission_status in {"none", "not-applicable"} and permission_items:
                    errors.append(f"{impl_label}.android_permissions {permission_status} must not contain items")
                if permission_status == "none":
                    validate_negative_searches(permissions.get("negative_searches"), f"{impl_label}.android_permissions.negative_searches", errors)
                for item_index, item in enumerate(permission_items):
                    item_label = f"{impl_label}.android_permissions.items[{item_index}]"
                    if not isinstance(item, dict):
                        errors.append(f"{item_label} must be an object")
                        continue
                    if not isinstance(item.get("name"), str) or not item["name"].strip():
                        errors.append(f"{item_label}.name is required")
                    if item.get("requirement") not in PERMISSION_REQUIREMENTS:
                        errors.append(f"{item_label}.requirement invalid: {item.get('requirement')}")
                    if not isinstance(item.get("required_when"), str) or not item["required_when"].strip():
                        errors.append(f"{item_label}.required_when is required")
                    if not isinstance(item.get("purpose"), str) or not item["purpose"].strip():
                        errors.append(f"{item_label}.purpose is required")
                    permission_types = validate_citations(item.get("evidence", []), f"{item_label}.evidence", repo_id, repo_map, line_counts, errors)
                    if not permission_types & {"permission_request", "effect"}:
                        errors.append(f"{item_label}.evidence needs a permission request/check or protected API usage")
            evidence = impl.get("evidence", [])
            if not isinstance(evidence, list):
                errors.append(f"{impl_label}.evidence must be an array")
                evidence = []
            types: set[str] = set()
            production_types: set[str] = set()
            for evidence_index, citation in enumerate(evidence):
                citation_label = f"{impl_label}.evidence[{evidence_index}]"
                if not isinstance(citation, dict):
                    errors.append(f"{citation_label} must be an object")
                    continue
                evidence_type = citation.get("type")
                if evidence_type not in EVIDENCE_TYPES:
                    errors.append(f"{citation_label}.type invalid: {evidence_type}")
                else:
                    types.add(evidence_type)
                    if evidence_type not in {"test", "doc"}:
                        production_types.add(evidence_type)
                rel = citation.get("path")
                line_start = citation.get("line_start")
                if not isinstance(rel, str) or not rel or Path(rel).is_absolute() or ".." in Path(rel).parts:
                    errors.append(f"{citation_label}.path must be repository-relative")
                    continue
                repo_root = repo_map.get(repo_id)
                source = repo_root / rel if repo_root else Path(rel)
                if not source.is_file():
                    errors.append(f"{citation_label} source not found: {source}")
                    continue
                if not isinstance(line_start, int) or line_start < 1:
                    errors.append(f"{citation_label}.line_start must be >= 1")
                else:
                    if source not in line_counts:
                        try:
                            line_counts[source] = sum(1 for _ in source.open("rb"))
                        except OSError:
                            line_counts[source] = 0
                    if line_start > line_counts[source]:
                        errors.append(f"{citation_label}.line_start exceeds file length")
                line_end = citation.get("line_end", line_start)
                if not isinstance(line_end, int) or isinstance(line_start, int) and line_end < line_start:
                    errors.append(f"{citation_label}.line_end must be >= line_start")
                if not isinstance(citation.get("summary"), str) or not citation["summary"].strip():
                    errors.append(f"{citation_label}.summary is required")

            if status in {"implemented", "partial", "mock"} and not (types & ACTION_TYPES):
                errors.append(f"{impl_label} needs interaction, route, navigation, or effect evidence")
            if status in {"implemented", "partial", "mock", "unreachable"} and not production_types:
                errors.append(f"{impl_label} cannot rely only on test/doc evidence")
            if status == "implemented" and confidence == "high":
                if not (types & VISIBLE_TYPES):
                    warnings.append(f"{impl_label} high confidence lacks visible label/menu evidence")
                if len(production_types & ACTION_TYPES) < 1 or len(production_types) < 2:
                    warnings.append(f"{impl_label} high confidence has fewer than two production evidence classes")
            if status == "absent":
                searches = impl.get("negative_searches")
                if not isinstance(searches, list) or len([item for item in searches if isinstance(item, str) and item.strip()]) < 2:
                    errors.append(f"{impl_label} absent requires at least two concrete negative_searches")
                if confidence == "high" and len(searches or []) < 4:
                    warnings.append(f"{impl_label} high-confidence absence should document broader negative searches")

    for message in errors:
        print(f"ERROR: {message}")
    for message in warnings:
        print(f"WARNING: {message}")
    print(json.dumps({"features": len(features), "repositories": len(repo_map), "errors": len(errors), "warnings": len(warnings)}, ensure_ascii=False))
    return 1 if errors or args.strict and warnings else 0


if __name__ == "__main__":
    raise SystemExit(main())

