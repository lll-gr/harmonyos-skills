#!/usr/bin/env python3
"""Inspect source inputs, then validate and render an AI-authored architecture plan.

Only planning artifacts are written. No project scaffolding or build commands.
Standard library only; Python 3.9+.
"""
import argparse
import copy
import json
import os
from pathlib import Path, PurePosixPath
import re
import sys
import time
from collections import Counter
from source_audit import audit_markdown, audit_plan, build_baseline, is_under, parser_stamp

CATEGORIES = ("products", "features", "commons")
SHARED_LAYERS = {"ui", "domain", "data", "infrastructure", "contract"}
LEGACY_ANALYSIS_SECTIONS = ("tech_stack", "sdk_dependencies", "permissions", "device_adaptation",
                            "feature_mapping", "component_mapping", "user_inputs", "uncovered", "summary")
INVENTORY_ANALYSIS_SECTIONS = ("technology_stack", "external_dependencies", "android_permissions",
                               "open_questions", "excluded_candidates")
ANALYSIS_SECTIONS = LEGACY_ANALYSIS_SECTIONS + INVENTORY_ANALYSIS_SECTIONS
LAYOUTS = {"android-mirror": "方案一：安卓原结构对照", "harmony-practice": "方案二：鸿蒙最佳实践", "hybrid": "方案三：融合结构"}
COMPARISON_KIND = "harmony-architecture-comparison"
SHARED_PLAN_FIELDS = {"inputs", "sourceModules", "sourcePages", "sourceDependencies"}
ALLOWED = {"products": {"features", "commons"},
           "features": {"commons"}, "commons": {"commons"}}
IGNORED = {".git", ".gradle", ".kotlin", ".idea", ".cxx", ".externalNativeBuild",
           "node_modules", "oh_modules", "build", "dist", ".migration", "__pycache__"}
RESERVED = re.compile(r"^(CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])(?:\.|$)", re.I)
USER_REVIEW_ITEMS = [
    {"id": "target-boundaries", "question": "是否采用建议的鸿蒙模块拆分、公共能力归属与依赖？"},
    {"id": "directory-layout", "question": "是否按展示的模块目录、命名和关键子目录创建壳子？"},
]
DERIVED_FIELDS = {"stage", "readyForScaffold", "readyForSelection", "proposalResults", "validation", "createEntries", "sourceAudit", "userReview", "inputFeatureCoverage", "inputAnalysisCoverage", "schemaVersion"}
REVIEW_BEGIN = "<!-- d2h:editable-plan -->"
REVIEW_END = "<!-- /d2h:editable-plan -->"
REVIEW_PREFIX = ("# 架构与目录规划：可编辑确认稿\n\n"
                 "默认只需审阅 architecture-plan.md 的项目理解摘要与鸿蒙目录方案；本文件供需要直接编辑结构化规划时使用。\n\n"
                 "可直接编辑下方唯一 JSON 区块，或选择 architecture-plan.json 编辑；执行时通过 --plan 显式选择其中一份。\n"
                 "本文件的说明区不作为规划输入；如修改报告正文或在说明区提出文字意见，请先让 AI 同步到结构化规划并展示新版，再确认。\n"
                 "规划修改后需重新确认。AI 复核完成和脚本通过均不能代替用户确认。\n\n")


class PlanError(ValueError):
    pass


def require(condition, message):
    if not condition:
        raise PlanError(message)


def text(value, label):
    require(isinstance(value, str) and bool(value.strip()), label + " must be a nonempty string")
    return value


def array(obj, key):
    value = obj.get(key)
    require(isinstance(value, list), key + " must be an array")
    return value


def object_value(value, label):
    require(isinstance(value, dict), label + " must be an object")
    return value


def indexed(items, key, label):
    result = {}
    for item in items:
        object_value(item, label)
        ident = text(item.get(key), label + "." + key)
        require(ident not in result, label + ": duplicate " + ident)
        result[ident] = item
    return result


def relative(value, label, allow_root=False):
    text(value, label)
    if value == "." and allow_root:
        return value
    require(not value.startswith("/") and "\\" not in value, label + ": expected relative POSIX path")
    parts = value.split("/")
    require(all(p and p not in (".", "..") and not p.endswith((" ", "."))
                and not RESERVED.match(p) and not re.search(r'[<>:"|?*\x00-\x1f]', p)
                for p in parts), label + ": unsafe path " + repr(value))
    return value


def within(child, parent):
    return child == parent or parent in child.parents


def source_path(root, value, directory=None):
    relative(value, "source path", allow_root=True)
    path = (root / value).resolve()
    require(within(path, root), "source path escapes Android root: " + value)
    require(path.exists(), "source path missing: " + value)
    if directory is not None:
        require(path.is_dir() if directory else path.is_file(), "wrong source path kind: " + value)
    return path


def inventory(root):
    files = []

    def record_link(path):
        # Record the directory entry itself, including dangling/Windows links.
        # Do not follow it or materialize a mirror.
        target = os.readlink(path).replace("\\", "/")
        files.append({"path": path.relative_to(root).as_posix(), "kind": "symlink", "target": target})

    def is_link(path):
        return path.is_symlink() or getattr(path, "is_junction", lambda: False)()

    for current, dirs, names in os.walk(root, followlinks=False):
        for directory in sorted(dirs):
            path = Path(current) / directory
            if directory not in IGNORED and is_link(path):
                record_link(path)
        dirs[:] = sorted(d for d in dirs if d not in IGNORED and not is_link(Path(current) / d))
        for name in sorted(names):
            path = Path(current) / name
            if is_link(path):
                record_link(path)
                continue
            stat = path.stat()
            files.append({"path": path.relative_to(root).as_posix(), "size": stat.st_size, "mtimeNs": stat.st_mtime_ns})
    files.sort(key=lambda item: item["path"])
    return files


def identity(path):
    if path is None:
        return None
    require(path.exists(), "input missing: " + str(path))
    return {"path": path.as_posix()}


def file_metadata(path):
    path = Path(path).resolve()
    stat = path.stat()
    return {"path": path.as_posix(), "size": stat.st_size, "mtimeNs": str(stat.st_mtime_ns)}


def input_paths(recorded, root):
    def optional(value):
        return {"path": Path(value["path"]).resolve().as_posix()} if value else None
    return {"androidRoot": Path(recorded.get("androidRoot", root)).resolve().as_posix(),
            "featureList": optional(recorded.get("featureList")), "reference": optional(recorded.get("reference"))}


def source_baseline(root, files, candidates=(), refresh=False):
    if not refresh:
        for candidate in dict.fromkeys(candidates):
            try:
                value = json.loads(candidate.read_text(encoding="utf-8-sig"))
                if value.get("parserStamp") == parser_stamp() and value.get("sourceSnapshot") == {"androidRoot": root.as_posix(), "files": files}:
                    return value, True
            except (OSError, ValueError, AttributeError):
                pass
    return build_baseline(root, files), False


def package_groups(baseline, depth=2):
    """Index source directory clusters; never infer business modules from names."""
    modules = {m["id"]: m for m in baseline["modules"]}
    groups = {}
    for record in baseline["codeFiles"]:
        module = modules[record["moduleId"]]
        file = record["file"]
        parent = PurePosixPath(file).parent
        relative_parts = parent.relative_to(module["path"]).parts
        base = PurePosixPath(module["path"])
        if len(relative_parts) >= 3 and relative_parts[0] == "src" and relative_parts[2] in ("java", "kotlin"):
            base = base.joinpath(*relative_parts[:3])
            remainder = relative_parts[3:]
            namespace = tuple(module.get("namespace", "").split(".")) if module.get("namespace") else ()
            if namespace and remainder[:len(namespace)] == namespace:
                base = base.joinpath(*namespace)
                remainder = remainder[len(namespace):]
            base = base.joinpath(*remainder[:depth])
        else:
            base = base.joinpath(*relative_parts[:depth])
        key = module["id"], base.as_posix()
        group = groups.setdefault(key, {"moduleId": module["id"], "path": key[1], "productionCodeFiles": 0, "examples": []})
        group["productionCodeFiles"] += 1
        if len(group["examples"]) < 3:
            group["examples"].append(file)
    return sorted(groups.values(), key=lambda g: (g["moduleId"], -g["productionCodeFiles"], g["path"]))


def source_summary(root, baseline, catalog=None):
    code_counts = Counter(r["moduleId"] for r in baseline["codeFiles"])
    surface_counts = Counter(r["moduleId"] for r in baseline["surfaceCandidates"])
    tech = baseline["technology"]
    module_paths = {m["id"]: PurePosixPath(m["path"]) for m in baseline["modules"]}
    source_sets = set()
    for record in baseline["codeFiles"]:
        parts = PurePosixPath(record["file"]).relative_to(module_paths[record["moduleId"]]).parts
        if len(parts) > 2 and parts[0] == "src":
            source_sets.add(parts[1])
    return {"androidRoot": root.as_posix(), "mode": baseline["mode"],
            "counts": {"modules": len(baseline["modules"]), "productionCodeFiles": len(baseline["codeFiles"]),
                       "nonTestDependencies": sum(d["scope"] != "test" for d in baseline["dependencies"]),
                       "surfaceCandidates": len(baseline["surfaceCandidates"]), "importCandidates": len(baseline["importCandidates"])},
            "modules": [{"id": m["id"], "path": m["path"], "kind": m["kind"],
                         "productionCodeFiles": code_counts[m["id"]], "surfaceCandidates": surface_counts[m["id"]],
                         "dependencies": sorted({d["to"] for d in baseline["dependencies"] if d["from"] == m["id"] and d["scope"] != "test"})}
                        for m in baseline["modules"]],
            "technology": {"nativeLibraries": len(tech["nativeLibraries"]), "nativeUnits": len(tech["nativeUnits"]),
                           "reactNative": tech["reactNative"]["status"], "flutter": tech["flutter"]["status"]},
            "diagnostics": baseline["diagnostics"] + tech.get("diagnostics", []),
            "inputFeatures": {key: value for key, value in (catalog or {}).items() if key not in ("features", "analysisRecords")},
            "productionSourceSets": sorted(source_sets)}


def feature_catalog(path):
    if not path:
        return {"mode": "not-provided", "count": 0, "features": []}
    source = Path(path).read_text(encoding="utf-8-sig")
    try:
        value = json.loads(source)
    except ValueError:
        return {"mode": "text", "path": str(path), "count": 0, "features": []}
    is_inventory = (isinstance(value, dict) and value.get("schema_version") == "1.1"
                    and isinstance(value.get("repositories"), list)
                    and isinstance(value.get("features"), list))
    rows = value.get("features") if is_inventory else value.get("feature_list") if isinstance(value, dict) else None
    if not isinstance(rows, list):
        return {"mode": "text", "path": str(path), "count": 0, "features": []}
    features, levels, groups, ids = [], [""] * 4, Counter(), set()
    for number, row in enumerate(rows, 1):
        require(isinstance(row, dict), ("features" if is_inventory else "feature_list") + " rows must be objects")
        ident = str(row.get("id") or "feature-%04d" % number)
        require(ident not in ids, "duplicate feature id: " + ident)
        ids.add(ident)
        if is_inventory:
            path_parts = row.get("path")
            require(isinstance(path_parts, list) and 1 <= len(path_parts) <= 4
                    and all(isinstance(part, str) and part.strip() for part in path_parts),
                    "inventory feature path must contain 1..4 non-empty strings")
            label = " / ".join(path_parts)
            group = path_parts[0]
        else:
            for index in range(4):
                part = row.get("level" + str(index + 1))
                if part:
                    levels[index:] = [str(part)] + [""] * (3 - index)
            label = " / ".join(part for part in levels if part) or str(row.get("name") or ident)
            group = levels[0] or "其他"
        groups[group] += 1
        features.append({**row, "id": ident, "row": number, "name": label})
    records = []
    if is_inventory:
        record_counts = Counter()

        def add_record(section, item):
            record_counts[section] += 1
            records.append({"ref": "%s:%04d" % (section, record_counts[section]),
                            "section": section, "row": record_counts[section], "value": item})

        architectural_stacks = {"cpp", "react-native", "flutter", "h5"}
        for feature in features:
            implementations = feature.get("implementations")
            require(isinstance(implementations, dict), "inventory feature implementations must be an object")
            for repository_id, implementation in implementations.items():
                require(isinstance(implementation, dict), "inventory implementation must be an object")
                stacks = implementation.get("technology_stack") or []
                require(isinstance(stacks, list), "inventory technology_stack must be an array")
                if len(stacks) > 1 or architectural_stacks.intersection(stacks):
                    add_record("technology_stack", {"featureId": feature["id"],
                               "repositoryId": repository_id, "stacks": stacks,
                               "evidence": implementation.get("technology_evidence", [])})
                for field in ("external_dependencies", "android_permissions"):
                    finding = implementation.get(field)
                    if isinstance(finding, dict) and finding.get("status") in ("present", "uncertain"):
                        add_record(field, {**finding, "featureId": feature["id"],
                                   "repositoryId": repository_id})
        for section in ("open_questions", "excluded_candidates"):
            entries = value.get(section, [])
            require(isinstance(entries, list), section + " must be an array in inventory.json")
            for entry in entries:
                add_record(section, entry)
    elif value.get("project"):
        for section in LEGACY_ANALYSIS_SECTIONS:
            entries = value.get(section, [])
            require(isinstance(entries, list), section + " must be an array in feature-analysis.json")
            records.extend({"ref": "%s:%04d" % (section, index), "section": section, "row": index, "value": entry}
                           for index, entry in enumerate(entries, 1))
    repositories = value.get("repositories", []) if is_inventory else []
    android_roots = [repository.get("path") for repository in repositories
                     if isinstance(repository, dict) and repository.get("platform") == "android" and repository.get("path")]
    return {"mode": "structured", "path": str(path), "count": len(features), "features": features,
            "groups": [{"name": name, "count": count} for name, count in groups.items()],
            "uncovered": value.get("open_questions", []) if is_inventory else value.get("uncovered", []),
            "analysisRecords": records,
            "analysis": {"mode": "inventory-1.1" if is_inventory else "full-report" if value.get("project") else "feature-list",
                         "project": value.get("title") if is_inventory else value.get("project"),
                         "androidRoot": value.get("android_root"), "androidRoots": android_roots,
                         "generatedAt": value.get("generated_at"),
                         "snapshot": file_metadata(path),
                         "sections": dict(Counter(r["section"] for r in records))}}


def require_catalog_root(catalog, root):
    analysis = catalog.get("analysis", {})
    roots = analysis.get("androidRoots", [])
    if roots:
        require(any(Path(item).resolve() == root for item in roots),
                "upstream inventory does not contain the selected Android root")
    else:
        upstream_root = analysis.get("androidRoot")
        require(not upstream_root or Path(upstream_root).resolve() == root,
                "upstream feature analysis belongs to another Android root")


def analysis_coverage(plan, root):
    """Keep upstream conclusions traceable without treating them as verified APIs."""
    catalog = feature_catalog((plan.get("inputs", {}).get("featureList") or {}).get("path"))
    require_catalog_root(catalog, root)
    known = {r["ref"] for r in catalog.get("analysisRecords", []) if r["section"] != "summary"}
    targets = {m["id"] for m in plan["modules"]}
    uncertainties = {u["id"] for u in plan.get("uncertainties", [])}
    covered = set()
    source_current = (catalog.get("analysis", {}).get("mode") not in ("full-report", "inventory-1.1") or
                      plan.get("upstreamSnapshot") == catalog["analysis"]["snapshot"])
    for decision in plan.get("upstreamDecisions", []):
        refs = array(decision, "inputRefs")
        require(bool(refs) and len(refs) == len(set(refs)) and set(refs) <= known, "upstreamDecisions needs current analysis refs")
        require(not set(refs) & covered, "upstream analysis has multiple dispositions; group owners in one decision")
        action = decision.get("disposition")
        require(action in ("adopt", "adapt", "verify", "not-applicable"), "unknown upstream disposition")
        text(decision.get("reason"), "upstream decision reason")
        owners = array(decision, "targetModules")
        require(set(owners) <= targets and (owners or action == "not-applicable"), "upstream decision needs valid target ownership")
        risk_ids = decision.get("uncertaintyIds", [])
        require(isinstance(risk_ids, list) and set(risk_ids) <= uncertainties, "upstream decision references unknown uncertainties")
        require(action != "verify" or bool(risk_ids), "unverified upstream conclusions need explicit uncertaintyIds")
        covered.update(refs)
    return {"path": catalog.get("path"), "mode": catalog.get("analysis", {}).get("mode", catalog["mode"]),
            "sections": catalog.get("analysis", {}).get("sections", {}), "total": len(known),
            "covered": len(covered), "missing": sorted(known - covered), "sourceCurrent": source_current,
            "passed": known <= covered and source_current}


def feature_coverage(plan, root, files):
    catalog = feature_catalog((plan.get("inputs", {}).get("featureList") or {}).get("path"))
    known = {item["id"] for item in catalog["features"]}
    covered, excluded = set(), set()
    targets = {m["id"] for m in plan["modules"]}
    for mapping in plan.get("featureMappings", []):
        refs = mapping.get("inputRefs")
        require(isinstance(refs, list) and refs and set(refs) <= known, "featureMappings needs known input feature ids")
        require(not (set(refs) & covered), "input feature has multiple dispositions; group its targetModules in one mapping")
        action = mapping.get("disposition")
        require(action in ("preserve", "adapt", "exclude"), "unknown input feature disposition")
        text(mapping.get("reason"), "feature mapping reason")
        owners = array(mapping, "targetModules")
        require(set(owners) <= targets and (owners or action == "exclude"), "input feature needs valid target ownership")
        evidence(mapping.get("evidence"), root, "input feature mapping", files)
        covered.update(refs)
        if action == "exclude":
            excluded.update(refs)
    return {"mode": catalog["mode"], "total": len(known), "covered": len(covered), "excluded": len(excluded),
            "missing": sorted(known - covered), "passed": known <= covered}


def draft_plan(root, inputs, baseline):
    """Copy mechanical source facts once; leave every semantic decision to AI."""
    source_modules = []
    for module in baseline["modules"]:
        location = module["path"]
        main = str(PurePosixPath(location) / "src/main")
        directory = main if (root / main).is_dir() else location
        refs = [{"file": module["buildFile"]}] if module.get("buildFile") else [module["evidence"]] if module.get("evidence") else []
        source_modules.append({"id": module["id"], "path": location, "responsibility": "",
                               "directories": [{"path": directory, "purpose": "源模块代码与资源"}], "evidence": refs})
    dependencies = {}
    for dep in baseline["dependencies"]:
        if dep["scope"] == "test":
            continue
        key = dep["from"], dep["to"]
        item = dependencies.setdefault(key, {"id": dep["from"] + "->" + dep["to"], "from": dep["from"], "to": dep["to"],
                                              "kind": "declared", "configurations": [], "evidence": []})
        if dep["configuration"] not in item["configurations"]:
            item["configurations"].append(dep["configuration"])
        if dep["evidence"] not in item["evidence"]:
            item["evidence"].append(dep["evidence"])
    return {"kind": COMPARISON_KIND, "inputs": inputs,
            "upstreamSnapshot": file_metadata(inputs["featureList"]["path"]) if inputs.get("featureList") else None,
            "sourceModules": source_modules, "sourcePages": [], "sourceDependencies": list(dependencies.values()),
            "layoutDecision": {"recommended": None, "reason": "待源码分析后推荐，三套均需完整展开", "options": [
                {"id": ident, "benefit": "", "cost": "", "evidence": []} for ident in LAYOUTS]},
            "proposals": [{"id": ident, "maintainability": {"naming": "", "conventions": "", "sourceLookupExamples": []},
                **{key: [] for key in ("modules", "mappings", "excludedModules", "excludedPages", "dependencyResolutions", "decisions", "emptyCategories", "uncertainties")},
                "review": {"completed": False, "summary": "待 AI 阅读源码后完成本套方案；不能只复制另外一套的目录名称。"}}
                for ident in LAYOUTS]}


def fill_simple_resolutions(plan):
    """Derive only explicit exclusions or unambiguous one-to-one target edges.

    Splits, inverted contracts and absent edges still need an AI-authored
    disposition. A helper must never invent a target dependency to make it pass.
    """
    modules = {m["id"]: m for m in plan.get("modules", [])}
    mapped = {}
    for mapping in plan.get("mappings", []):
        mapped.setdefault(mapping["source"], set()).add(mapping["target"])
    excluded = {m["source"] for m in plan.get("excludedModules", [])}
    resolutions = plan.get("dependencyResolutions", [])
    supplied = {r["sourceDependency"] for r in resolutions}
    for dep in plan.get("sourceDependencies", []):
        if dep["id"] in supplied or dep.get("kind") == "candidate":
            continue
        frm, to = mapped.get(dep["from"], set()), mapped.get(dep["to"], set())
        item = None
        if dep["from"] in excluded or dep["to"] in excluded:
            item = {"action": "excluded", "targetEdges": [], "reason": "依赖端点已明确排除。"}
        elif len(frm) == len(to) == 1:
            a, b = next(iter(frm)), next(iter(to))
            if a == b:
                item = {"action": "internalized", "targetEdges": [], "reason": "双方唯一映射到同一目标模块。"}
            elif b in modules.get(a, {}).get("dependencies", []):
                item = {"action": "preserved", "targetEdges": [{"from": a, "to": b}], "reason": "双方一对一映射，目标已显式声明此依赖。"}
        if item:
            resolutions.append({"sourceDependency": dep["id"], **item, "derived": True})
    plan["dependencyResolutions"] = resolutions


def load_plan(path, include_derived=False):
    """Accept editable JSON or the explicit JSON section of a review Markdown.

    Refuse prose edits rather than silently discarding user feedback. A human
    may also edit the narrative report; the agent must reconcile those edits
    into the structured plan and present the revision before requesting consent.
    """
    source = path.read_text(encoding="utf-8-sig").replace("\r\n", "\n")
    if path.suffix.lower() == ".md":
        require(source.count(REVIEW_BEGIN) == source.count(REVIEW_END) == 1,
                "Markdown input needs the editable-plan section from architecture-review.md; reconcile narrative edits into the plan first")
        prefix, rest = source.split(REVIEW_BEGIN)
        block, suffix = rest.split(REVIEW_END)
        require(prefix == REVIEW_PREFIX and not suffix.strip(),
                "Markdown prose was edited; synchronize those edits into the structured plan before confirmation")
        block = block.strip()
        require(block.startswith("```json\n") and block.endswith("\n```"), "editable plan must be a fenced JSON object")
        source = block[len("```json\n"):-len("\n```")]
    plan = object_value(json.loads(source), "plan")
    return plan if include_derived else {key: value for key, value in plan.items() if key not in DERIVED_FIELDS}


def editable_markdown(plan):
    model = {key: value for key, value in plan.items() if key not in DERIVED_FIELDS}
    return (REVIEW_PREFIX + REVIEW_BEGIN + "\n```json\n" + json.dumps(model, ensure_ascii=False, indent=2)
            + "\n```\n" + REVIEW_END + "\n")


def evidence(refs, root, label, files):
    require(isinstance(refs, list) and len(refs) > 0, label + ": source evidence required")
    for ref in refs:
        object_value(ref, label + " evidence")
        name = ref.get("file")
        require(name in files and files[name].get("kind") != "symlink", label + ": evidence file missing or linked: " + str(name))
        info = files[name]
        if "resolvedPath" not in info:
            info["resolvedPath"] = source_path(root, name, directory=False)
        path = info["resolvedPath"]
        if "line" in ref or "endLine" in ref:
            start, end = ref.get("line"), ref.get("endLine", ref.get("line"))
            if "lineCount" not in info:
                info["lineCount"] = len(path.read_text(encoding="utf-8-sig").splitlines())
            count = info["lineCount"]
            require(type(start) is int and type(end) is int and 1 <= start <= end <= count,
                    label + ": invalid evidence line span: " + ref["file"])


def prepare_plan(plan):
    """Discard output metadata and supply the current contract's base directories."""
    result = copy.deepcopy({key: value for key, value in plan.items() if key not in DERIVED_FIELDS})
    for module in result.get("modules", []):
        directories = module.get("directories")
        if isinstance(directories, list):
            known = {d.get("path") for d in directories if isinstance(d, dict)}
            for path, purpose in (("src/main/ets", "模块代码目录"), ("src/main/resources", "模块资源目录")):
                if path not in known:
                    directories.append({"path": path, "purpose": purpose})
    return result


def validate_developer_brief(plan, root, files, source, source_pages, modules, mapped, excluded, excluded_pages):
    brief = plan.get("developerBrief")
    if brief is None:  # An incomplete draft can be viewed, but cannot create a shell.
        return
    object_value(brief, "developerBrief")
    text(brief.get("summary"), "developerBrief.summary")
    text(brief.get("retainedArchitecture"), "developerBrief.retainedArchitecture")
    domains = indexed(array(brief, "domains"), "id", "developerBrief.domains")
    require(bool(domains), "developer brief needs concrete business/capability domains")
    covered = {key: set() for key in ("sourceModules", "sourcePages", "targetModules")}
    for domain in domains.values():
        text(domain.get("name"), "developer domain name")
        text(domain.get("understanding"), "developer domain understanding")
        evidence(domain.get("evidence"), root, "developer domain " + domain["id"], files)
        for key, known in (("sourceModules", source), ("sourcePages", source_pages), ("targetModules", modules)):
            refs = array(domain, key)
            require(all(ref in known for ref in refs), "developer domain references unknown " + key)
            require(bool(refs) or key == "sourcePages", "developer domain needs " + key)
            covered[key].update(refs)
        require(all(source_pages[pid]["moduleId"] in domain["sourceModules"] for pid in domain["sourcePages"]),
                "developer domain page conflicts with its source modules")
        require(set(domain["targetModules"]) <= set().union(*(mapped[sid] for sid in domain["sourceModules"])),
                "developer domain targets conflict with source mappings")
    for key, expected in (("sourceModules", set(source) - set(excluded)),
                          ("sourcePages", set(source_pages) - set(excluded_pages)), ("targetModules", set(modules))):
        require(expected <= covered[key], "developer brief coverage incomplete for " + key + ": " + ", ".join(sorted(expected - covered[key])))
    for choice in indexed(array(brief, "choices"), "id", "developerBrief.choices").values():
        for key in ("topic", "recommendation", "alternative", "reason"):
            text(choice.get(key), "architecture choice " + key)
        require(bool(array(choice, "affectedModules")) and all(mid in modules for mid in choice["affectedModules"]),
                "architecture choice references unknown affected modules")


def validate_layout(plan, root, files):
    layout = plan.get("layoutDecision")
    if layout is None:
        return None
    object_value(layout, "layoutDecision")
    require(layout.get("selected") in LAYOUTS, "layoutDecision.selected must be android-mirror/harmony-practice/hybrid")
    require(layout.get("recommended") in LAYOUTS, "layoutDecision.recommended must identify one of the three proposals")
    require(plan.get("proposalId") == layout["selected"], "proposalId must match the concrete layoutDecision.selected")
    text(layout.get("reason"), "layoutDecision.reason")
    options = indexed(array(layout, "options"), "id", "layoutDecision.options")
    require(set(options) == set(LAYOUTS), "layoutDecision must compare all three directory proposals")
    for option in options.values():
        for field in ("benefit", "cost"):
            text(option.get(field), "layout option " + field)
        evidence(option.get("evidence"), root, "layout option", files)
    return layout


def validate_android_mirror(plan, source, modules, mapped, excluded, source_deps, baseline):
    """A source-faithful alternative must not silently become a refactoring."""
    active = set(source) - set(excluded)
    require(all(len(mapped[sid]) == 1 for sid in active), "android-mirror must preserve one target module per source module")
    owners = {sid: next(iter(mapped[sid])) for sid in active}
    require(len(set(owners.values())) == len(active) == len(modules), "android-mirror cannot merge source modules")
    for sid, mid in owners.items():
        require(source[sid]["path"] == "." or modules[mid]["path"] == source[sid]["path"],
                "android-mirror must preserve source module path: " + sid)
        require(source[sid]["path"] == "." or modules[mid]["name"] == sid.rsplit(":", 1)[-1],
                "android-mirror must preserve source module name: " + sid)
        expected = {owners[d["to"]] for d in source_deps.values() if d["from"] == sid and d["to"] in active and d["kind"] != "candidate"}
        require(set(modules[mid]["dependencies"]) == expected, "android-mirror must preserve declared source dependencies: " + sid)
    for record in baseline["codeFiles"]:
        sid, file = record["moduleId"], record["file"]
        if sid not in active or not file.endswith((".java", ".kt")):
            continue
        if any(x.get("source") == sid and any(is_under(file, p) for p in x.get("sourcePaths", [])) for x in plan.get("sourceExclusions", [])):
            continue
        parts = PurePosixPath(file).relative_to(source[sid]["path"]).parts
        language = next((i for i, part in enumerate(parts[:-1]) if part in ("java", "kotlin")), None)
        if language is None or language == len(parts) - 2:
            continue
        package_path = "/".join(parts[language + 1:-1])
        directories = {d["path"] for d in modules[owners[sid]]["directories"]}
        require(any(d.startswith("src/main/ets/") and d.endswith("/" + package_path) for d in directories),
                "android-mirror must preserve source package directory under ets: " + file)


def validate(plan, root, inputs, inventory_files, baseline=None):
    object_value(plan, "plan")
    require(plan.get("kind") == "harmony-architecture-plan", "expected kind harmony-architecture-plan")
    plan = prepare_plan(plan)
    require(input_paths(plan.get("inputs", {}), root) == inputs, "input paths differ; check Android/catalog/reference inputs")
    plan["inputs"] = inputs
    files = {f["path"]: {"kind": f.get("kind")} for f in inventory_files}
    source = indexed(array(plan, "sourceModules"), "id", "sourceModules")
    require(bool(source), "sourceModules must include the Android modules")
    for sid, mod in source.items():
        source_path(root, mod.get("path"), directory=True)
        text(mod.get("responsibility"), sid + ".responsibility")
        evidence(mod.get("evidence"), root, sid, files)
        require(bool(array(mod, "directories")), sid + ": directory responsibilities required")
        for directory in mod["directories"]:
            source_path(root, directory.get("path"), directory=True)
            text(directory.get("purpose"), sid + ".directories.purpose")
            require(within((root / directory["path"]).resolve(), (root / mod["path"]).resolve()),
                    sid + ": directory outside module")
    for exclusion in plan.get("sourceExclusions", []):
        review = exclusion.get("referenceReview")
        if review:
            object_value(review, "source exclusion referenceReview")
            evidence(review.get("evidence"), root, "excluded source callers", files)

    source_pages = indexed(array(plan, "sourcePages"), "id", "sourcePages")
    require(bool(source_pages), "at least the main source page must be analyzed")
    for page in source_pages.values():
        require(page.get("moduleId") in source, "source page has unknown module: " + page["id"])
        text(page.get("name"), "source page name")
        evidence(page.get("evidence"), root, page["id"], files)

    source_deps = indexed(array(plan, "sourceDependencies"), "id", "sourceDependencies")
    for dep in source_deps.values():
        require(dep.get("from") in source and dep.get("to") in source, "unknown source dependency endpoint")
        require(dep.get("kind") in ("declared", "source", "candidate"), "unknown source dependency kind")
        evidence(dep.get("evidence"), root, dep["id"], files)

    modules = indexed(array(plan, "modules"), "id", "modules")
    layout = validate_layout(plan, root, files)
    assessment = plan.get("architectureAssessment")
    if assessment is not None:
        object_value(assessment, "architectureAssessment")
        text(assessment.get("pattern"), "architectureAssessment.pattern")
        text(assessment.get("summary"), "architectureAssessment.summary")
        approach = object_value(assessment.get("targetApproach"), "architectureAssessment.targetApproach")
        for field in ("style", "reason", "tradeoffs"):
            text(approach.get(field), "targetApproach." + field)
        evidence(assessment.get("evidence"), root, "architectureAssessment", files)
        require(bool(array(assessment, "reuse")), "architectureAssessment needs source architecture reuse/adaptation decisions")
        for item in assessment["reuse"]:
            text(item.get("sourceScope"), "architecture reuse sourceScope")
            text(item.get("reason"), "architecture reuse reason")
            require(item.get("decision") in ("preserve", "merge", "split", "adapt"), "unknown architecture reuse decision")
            require(bool(array(item, "targetModules")) and all(mid in modules for mid in item["targetModules"]),
                    "architecture reuse references unknown target modules")
        for flow in indexed(assessment.get("criticalFlows", []), "id", "criticalFlows").values():
            for field in ("name", "entry", "stateOwner", "contract", "lifecycle", "failure"):
                text(flow.get(field), "critical flow " + field)
            owners = array(flow, "targetModules")
            require(bool(owners) and set(owners) <= set(modules), "critical flow needs known targetModules")
            require(flow["stateOwner"] in owners, "critical flow stateOwner must be one of its targetModules")
            evidence(flow.get("evidence"), root, "critical flow", files)
    paths, entries, page_sources, page_ids = {}, {}, set(), set()

    def add_entry(path, kind, module_id=None, page_id=None):
        relative(path, "target path")
        require(PurePosixPath(path).suffix.lower() not in (".ets", ".ts", ".java", ".kt", ".json", ".json5", ".xml"),
                "target entries must be key directories, not implementation filenames: " + path)
        folded = path.casefold()
        if folded in paths:
            require(paths[folded] == path and entries[path]["kind"] == kind,
                    "target path collision: " + path)
            require(kind == "directory", "duplicate target page: " + path)
            return
        paths[folded] = path
        item = {"path": path, "kind": kind}
        if module_id:
            item["moduleId"] = module_id
        if page_id:
            item["pageId"] = page_id
        entries[path] = item

    module_paths = set()
    product_count = 0
    for mid, mod in modules.items():
        category = mod.get("category")
        require(category in CATEGORIES, mid + ": category must be products/features/commons; keep local components in features and shared UI in commons/ui")
        if category == "commons":
            require(mod.get("layer") in SHARED_LAYERS, mid + ": commons needs a ui/domain/data/infrastructure/contract layer")
        expected_kinds = ("hap",) if category == "products" else ("har", "hsp")
        require(mod.get("packageKind") in expected_kinds, mid + ": invalid packageKind for category")
        product_count += category == "products"
        path = relative(mod.get("path"), mid + ".path")
        if not layout or layout["selected"] == "harmony-practice":
            require(len(path.split("/")) == 2 and path.split("/")[0] == category, mid + ": expected category/module path")
        else:
            require(path.split("/")[0].casefold() not in {"appscope", "hvigor", "oh_modules", "node_modules", "build", "docs"}
                    and not path.split("/")[0].startswith("."), mid + ": module path overlaps project infrastructure")
        require(not any(is_under(path.casefold(), p) or is_under(p, path.casefold()) for p in module_paths),
                mid + ": overlapping module paths")
        require(path.casefold() not in module_paths, "duplicate module path: " + path)
        module_paths.add(path.casefold())
        for field in ("name", "responsibility", "rationale"):
            text(mod.get(field), mid + "." + field)
        evidence(mod.get("evidence"), root, mid, files)
        add_entry(path, "directory", mid)
        directories = indexed(array(mod, "directories"), "path", mid + ".directories")
        require(bool(directories), mid + ": key directories required")
        for value, directory in directories.items():
            relative(value, mid + ".directory")
            text(directory.get("purpose"), mid + ".directory purpose")
            add_entry(path + "/" + value, "directory", mid)
        for page in array(mod, "pages"):
            require("path" not in page, "page groups use directory, not implementation file paths")
            pid = text(page.get("id"), "page.id")
            require(pid not in page_ids, "duplicate page id: " + pid)
            page_ids.add(pid)
            text(page.get("name"), pid + ".name")
            value = relative(page.get("directory"), pid + ".directory")
            require(value in directories, pid + ": page group directory must be planned")
            require((category == "products" and page.get("role") in ("container", "business")) or
                    (category == "features" and page.get("role") == "business"), pid + ": page ownership/role violates category")
            refs = array(page, "sourcePageIds")
            require(bool(refs) and all(ref in source_pages for ref in refs), pid + ": missing/unknown source pages")
            page_sources.update(refs)
        require(category != "products" or any(p["role"] == "container" for p in mod["pages"]), mid + ": product main container page required")
        deps = array(mod, "dependencies")
        require(all(isinstance(dep, str) for dep in deps) and len(deps) == len(set(deps)), mid + ": invalid/duplicate dependencies")
        for dep in deps:
            require(dep in modules and dep != mid, mid + ": unknown/self dependency " + dep)
            if not layout or layout["selected"] != "android-mirror":
                require(modules[dep].get("category") in ALLOWED[category], mid + ": forbidden dependency direction to " + dep)
                require(not (category == "commons" and mod["layer"] != "ui" and modules[dep].get("layer") == "ui"),
                        mid + ": shared non-UI modules cannot depend on shared UI: " + dep)
    require(product_count > 0, "at least one products HAP required")
    if layout:
        maintenance = object_value(layout.get("maintainability"), "layoutDecision.maintainability")
        for field in ("naming", "conventions"):
            text(maintenance.get(field), "maintainability." + field)
        require(bool(array(maintenance, "sourceLookupExamples")), "show how Android maintainers locate target code")
        for example in maintenance["sourceLookupExamples"]:
            source_path(root, example.get("sourcePath"))
            owner = modules.get(example.get("targetModule"))
            require(owner is not None and example.get("targetDirectory") in {d["path"] for d in owner["directories"]},
                    "maintainer lookup must point to an actual planned module directory")
            require(any(m.get("target") == example["targetModule"] and
                        any(is_under(example["sourcePath"], p) for p in m.get("sourcePaths", [])) for m in plan.get("mappings", [])),
                    "maintainer lookup conflicts with actual source ownership")
            text(example.get("reason"), "maintainer lookup reason")
    # Materialize parent directories, detecting file/directory prefix collisions too.
    for path in list(entries):
        for parent in reversed(PurePosixPath(path).parents):
            if str(parent) != ".":
                add_entry(str(parent), "directory")

    visited, stack = set(), []

    def visit(mid):
        require(mid not in stack, "dependency cycle: " + " -> ".join(stack + [mid]))
        if mid in visited:
            return
        stack.append(mid)
        for dep in modules[mid]["dependencies"]:
            visit(dep)
        stack.pop()
        visited.add(mid)

    for mid in modules:
        visit(mid)
    reachable = set()

    def reach(mid):
        if mid not in reachable:
            reachable.add(mid)
            for dep in modules[mid]["dependencies"]:
                reach(dep)

    for mid, mod in modules.items():
        if mod["category"] == "products":
            reach(mid)
    require(reachable == set(modules), "unreachable target modules: " + ", ".join(sorted(set(modules) - reachable)))

    excluded = indexed(array(plan, "excludedModules"), "source", "excludedModules")
    mapped = {sid: set() for sid in source}
    for sid, exclusion in excluded.items():
        require(sid in source, "unknown excluded source module: " + sid)
        text(exclusion.get("reason"), "excluded module reason")
    for mapping in array(plan, "mappings"):
        sid, mid = mapping.get("source"), mapping.get("target")
        require(sid in source and mid in modules and sid not in excluded, "unknown/excluded mapping endpoint")
        text(mapping.get("reason"), "mapping reason")
        scope = array(mapping, "sourcePaths")
        require(bool(scope), "mapping sourcePaths cannot be empty")
        for path in scope:
            located = source_path(root, path)
            require(within(located, (root / source[sid]["path"]).resolve()), "mapping scope outside source module: " + path)
        mapped[sid].add(mid)
    require(all(mapped[sid] or sid in excluded for sid in source), "unmapped source module; map it or explain exclusion")
    require(set().union(*mapped.values()) == set(modules), "target module has no Android source mapping")
    if layout and layout["selected"] == "android-mirror":
        if baseline is None:
            baseline = build_baseline(root, inventory_files)
        validate_android_mirror(plan, source, modules, mapped, excluded, source_deps, baseline)
    for mid, mod in modules.items():
        for page in mod["pages"]:
            require(all(mid in mapped[source_pages[pid]["moduleId"]] for pid in page["sourcePageIds"]),
                    page["id"] + ": page owner conflicts with source module mapping")
    excluded_pages = indexed(array(plan, "excludedPages"), "source", "excludedPages")
    for pid, exclusion in excluded_pages.items():
        require(pid in source_pages and pid not in page_sources, "unknown/already mapped excluded page: " + pid)
        text(exclusion.get("reason"), "excluded page reason")
    require(set(source_pages) == page_sources | set(excluded_pages), "unplanned major source page; map it or explain exclusion")
    validate_developer_brief(plan, root, files, source, source_pages, modules, mapped, excluded, excluded_pages)

    empty = indexed(array(plan, "emptyCategories"), "category", "emptyCategories")
    absent = set(CATEGORIES) - {m["category"] for m in modules.values()}
    require(set(empty) == absent, "emptyCategories must explain exactly the categories without modules")
    for value in empty.values():
        text(value.get("reason"), "empty category reason")
    uncertainties = indexed(array(plan, "uncertainties"), "id", "uncertainties")
    for item in uncertainties.values():
        require(type(item.get("blocking")) is bool, "uncertainty.blocking must be boolean")
        for field in ("scope", "reason", "impact", "resolution"):
            text(item.get(field), "uncertainty." + field)
        if "blocks" in item:
            require(isinstance(item["blocks"], list) and set(item["blocks"]) <= {"scaffold", "implementation", "release"},
                    "uncertainty.blocks must list scaffold/implementation/release")
            require(item["blocking"] == ("scaffold" in item["blocks"]), "blocking must match scaffold in blocks")
    fill_simple_resolutions(plan)
    resolutions = indexed(array(plan, "dependencyResolutions"), "sourceDependency", "dependencyResolutions")
    require(set(resolutions) == set(source_deps), "each source dependency needs exactly one resolution; unresolved: " + ", ".join(sorted(set(source_deps) - set(resolutions))))
    for dep_id, resolution in resolutions.items():
        dep = source_deps[dep_id]
        action = resolution.get("action")
        require(action in ("preserved", "internalized", "decoupled", "excluded", "unresolved"), "unknown dependency action")
        text(resolution.get("reason"), "dependency resolution reason")
        edges = array(resolution, "targetEdges")
        for edge in edges:
            require(edge.get("from") in modules and edge.get("to") in modules[edge["from"]]["dependencies"],
                    "dependency resolution refers to missing target edge")
        if action == "preserved":
            require(bool(edges) and all(e["from"] in mapped[dep["from"]] and e["to"] in mapped[dep["to"]] for e in edges),
                    "preserved dependency must connect mapped endpoints")
        elif action == "internalized":
            require(not edges and bool(mapped[dep["from"]] & mapped[dep["to"]]), "internalized dependency requires shared target")
        elif action == "excluded":
            require(not edges and (dep["from"] in excluded or dep["to"] in excluded), "excluded dependency requires excluded module")
        elif action == "unresolved":
            require(not edges and uncertainties.get(resolution.get("uncertaintyId"), {}).get("blocking") is True,
                    "unresolved dependency requires a blocking uncertainty")
        require(dep["kind"] != "candidate" or action == "unresolved", "candidate dependency must remain unresolved")
    for item in indexed(array(plan, "decisions"), "id", "decisions").values():
        require(item.get("kind") in ("split", "merge", "ownership", "dependency", "reference"), "unknown decision kind")
        text(item.get("reason"), "decision reason")
        evidence(item.get("evidence"), root, item["id"], files)
    review = object_value(plan.get("review"), "review")
    require(type(review.get("completed")) is bool, "review.completed must be boolean")
    text(review.get("summary"), "review.summary")
    warnings = [item["id"] + ": " + item["reason"] for item in uncertainties.values()]
    ready = review["completed"] and layout is not None and not any(item["blocking"] for item in uncertainties.values())
    if layout is None:
        warnings.append("Complete the three-proposal comparison before scaffolding")
    if layout and layout["selected"] == "android-mirror":
        for mid, mod in modules.items():
            for dep in mod["dependencies"]:
                if modules[dep]["category"] not in ALLOWED[mod["category"]] or (mod["category"] == "commons" and
                        mod["layer"] != "ui" and modules[dep].get("layer") == "ui"):
                    warnings.append("Android mirror retains source architecture debt: " + mid + " -> " + dep)
    if not review["completed"]:
        warnings.append("AI semantic review is incomplete")
    result = copy.deepcopy(plan)
    result.update(stage="architecture-planning", readyForScaffold=ready,
                  validation={"structuralChecksPassed": True, "semanticReviewCompleted": review["completed"], "warnings": warnings},
                  createEntries=sorted(entries.values(), key=lambda item: item["path"]))
    source_audit = audit_plan(result, baseline if baseline is not None else build_baseline(root, inventory_files), inventory_files)
    result["sourceAudit"] = source_audit
    result["inputFeatureCoverage"] = feature_coverage(result, root, files)
    result["inputAnalysisCoverage"] = analysis_coverage(result, root)
    result["readyForScaffold"] = (result["readyForScaffold"] and source_audit["passed"]
                                  and result["inputFeatureCoverage"]["passed"] and result["inputAnalysisCoverage"]["passed"])
    result["validation"]["sourceAuditPassed"] = source_audit["passed"]
    review_status = "blocked" if not result["readyForScaffold"] else "awaiting-user-confirmation" if plan.get("developerBrief") else "needs-developer-brief"
    result["userReview"] = {"status": review_status, "decisionDocument": "architecture-plan.md",
                            "detailsDocument": None, "requiredBeforeApply": True,
                            "checklist": copy.deepcopy(USER_REVIEW_ITEMS),
                            "architectureChoices": copy.deepcopy((plan.get("developerBrief") or {}).get("choices", []))}
    result["userReview"]["layoutDecision"] = copy.deepcopy(layout)
    if not source_audit["passed"]:
        result["validation"]["warnings"].append("Independent source audit found %d unresolved coverage items" % source_audit["counts"]["errors"])
    if not result["inputFeatureCoverage"]["passed"]:
        result["validation"]["warnings"].append("First-stage input features need ownership: " + ", ".join(result["inputFeatureCoverage"]["missing"]))
    if not result["inputAnalysisCoverage"]["passed"]:
        result["validation"]["warnings"].append("First-stage technical conclusions need dispositions: " + ", ".join(result["inputAnalysisCoverage"]["missing"]))
    if not result["inputAnalysisCoverage"]["sourceCurrent"]:
        result["validation"]["warnings"].append("First-stage report changed or lacks reviewed metadata; reconcile decisions and upstreamSnapshot")
    return result


def select_proposal(comparison, ident):
    require(comparison.get("kind") == COMPARISON_KIND, "expected a three-proposal comparison")
    require(ident in LAYOUTS, "choose android-mirror/harmony-practice/hybrid")
    proposals = indexed(array(comparison, "proposals"), "id", "proposals")
    require(set(proposals) == set(LAYOUTS), "comparison must contain exactly three complete proposals")
    proposal = proposals[ident]
    require(not (set(proposal) & (SHARED_PLAN_FIELDS | {"kind", "proposalId", "layoutDecision", "upstreamSnapshot"})),
            ident + ": proposal cannot override shared source facts or selection")
    decision = object_value(comparison.get("layoutDecision"), "layoutDecision")
    require(decision.get("recommended") in LAYOUTS, "recommend one of the three proposals")
    result = {key: copy.deepcopy(comparison[key]) for key in SHARED_PLAN_FIELDS}
    if comparison.get("upstreamSnapshot"):
        result["upstreamSnapshot"] = copy.deepcopy(comparison["upstreamSnapshot"])
    result.update(copy.deepcopy({key: value for key, value in proposal.items() if key not in ("id", "maintainability")}))
    result.update(kind="harmony-architecture-plan", proposalId=ident,
                  layoutDecision={"selected": ident, "recommended": decision["recommended"], "reason": decision.get("reason"),
                                  "options": copy.deepcopy(decision.get("options")),
                                  "maintainability": copy.deepcopy(proposal.get("maintainability"))})
    return result


def scope_signature(plan):
    """Compare exclusions, not target grouping or implementation strategies."""
    return {
        "modules": sorted(x["source"] for x in plan.get("excludedModules", [])),
        "source": sorted((x["source"], tuple(sorted(x["sourcePaths"]))) for x in plan.get("sourceExclusions", [])),
        "pages": sorted(x["source"] for x in plan.get("excludedPages", []) if x.get("disposition") == "out-of-scope"),
        "surfaces": sorted(x["surfaceId"] for x in plan.get("surfaceDecisions", []) if x.get("disposition") == "out-of-scope"),
        "native": sorted(x["unitId"] for x in plan.get("nativeDecisions", []) if x.get("strategy") == "out-of-scope"),
        "stacks": sorted(x["stack"] for x in plan.get("stackDecisions", []) if x.get("strategy") == "out-of-scope"),
        "features": sorted(ref for x in plan.get("featureMappings", []) if x.get("disposition") == "exclude" for ref in x["inputRefs"])}


def validate_comparison(comparison, root, inputs, files, baseline):
    plans = [validate(select_proposal(comparison, ident), root, inputs, files, baseline) for ident in LAYOUTS]
    for plan in plans:
        if not plan.get("architectureAssessment") or not plan.get("developerBrief"):
            plan["readyForScaffold"] = False
            plan["userReview"]["status"] = "blocked"
            plan["validation"]["warnings"].append("Complete this proposal's architectureAssessment and developerBrief before selection")
    scope = scope_signature(plans[0])
    require(all(scope_signature(plan) == scope for plan in plans[1:]),
            "three proposals must cover the same source and feature scope; do not omit capabilities to simplify an option")
    result = copy.deepcopy(comparison)
    result.update(readyForSelection=all(p["readyForScaffold"] for p in plans), readyForScaffold=False,
                  proposalResults=[{"id": p["proposalId"], "planFile": "proposals/" + p["proposalId"] + "/architecture-plan.json",
                                    "treeFile": "proposals/" + p["proposalId"] + "/architecture-tree.txt",
                                    "readyForScaffold": p["readyForScaffold"], "sourceAuditCounts": p["sourceAudit"]["counts"]}
                                   for p in plans])
    result["userReview"] = {"status": "awaiting-user-selection" if result["readyForSelection"] else "blocked",
                            "requiredBeforeApply": True, "decisionDocument": "architecture-plan.md",
                            "recommendedProposal": comparison["layoutDecision"]["recommended"]}
    return result, plans


def comparison_markdown(comparison, plans, completion=None):
    decision = comparison["layoutDecision"]
    lines = ["# 三套架构与目录方案", "", "三套采用相同源码和业务范围；以下均为完整关键目录，不是只列备选名称。", "",
             "推荐 **%s**：%s" % (LAYOUTS[decision["recommended"]], cell(decision["reason"])), "",
             "| 方案 | 模块数 | 本项目收益 | 本项目成本 | 核查 |", "|---|---:|---|---|---|"]
    completed = completion is not None and completion.get("status") == "complete" and completion.get("proposalId") in LAYOUTS
    if completed:
        lines[2:2] = ["已选择 **%s** 并创建目录壳子：`%s`。创建记录：[shell-receipt.json](%s)。" % (
            LAYOUTS[completion["proposalId"]], cell(completion["target"]), completion.get("receiptFile", "shell-receipt.json")), ""]
    options = {x["id"]: x for x in decision["options"]}
    for plan in plans:
        ident = plan["proposalId"]
        lines.append("| %s | %d | %s | %s | %s |" % (LAYOUTS[ident], len(plan["modules"]), cell(options[ident]["benefit"]),
                     cell(options[ident]["cost"]), "可提交选择" if plan["readyForScaffold"] else "草案，仍有问题"))
    for plan in plans:
        ident = plan["proposalId"]
        approach = (plan.get("architectureAssessment") or {}).get("targetApproach", {})
        brief = plan.get("developerBrief") or {}
        lines += ["", "## " + LAYOUTS[ident], "", cell(brief.get("summary", "待完成业务理解")), "",
                  "方法：%s。%s 代价：%s。" % (cell(approach.get("style", "待分析")), cell(approach.get("reason", "")), cell(approach.get("tradeoffs", ""))), "",
                  "```text", tree(plan["createEntries"]).rstrip(), "```", "",
                  "| 模块 | 职责 | 依赖 |", "|---|---|---|"]
        modules = {m["id"]: m for m in plan["modules"]}
        for mod in modules.values():
            lines.append("| `%s` | %s | %s |" % (mod["path"], cell(mod["responsibility"]), ", ".join("`" + modules[d]["path"] + "`" for d in mod["dependencies"]) or "无"))
        maintenance = plan["layoutDecision"]["maintainability"]
        lines += ["", "维护定位：" + cell(maintenance["naming"]), "约定：" + cell(maintenance["conventions"])]
        for example in maintenance["sourceLookupExamples"]:
            lines.append("- `%s` → `%s/%s`：%s" % (example["sourcePath"], modules[example["targetModule"]]["path"], example["targetDirectory"], cell(example["reason"])))
        for warning in plan["validation"]["warnings"]:
            lines.append("- 核查/风险：" + cell(warning))
        for risk in plan["uncertainties"]:
            if set(risk.get("blocks", [])) & {"implementation", "release"}:
                lines.append("- 实现/交付风险：%s；%s" % (cell(risk["reason"]), cell(risk["impact"])))
        lines += ["", "[本套规划 JSON](proposals/%s/architecture-plan.json) · [本套完整目录树](proposals/%s/architecture-tree.txt)" % (ident, ident)]
    if completed:
        lines += ["", "本次仅创建上述已选方案；其余两套保留为对照，后续实现沿用 receipt.planFile 的实际规划。", ""]
    elif comparison["readyForSelection"]:
        lines += ["", "请确认方案一、二或三（也可批注调整）。推荐不等于用户确认；创建时只将选定方案的 JSON 传给壳子工具，不能把三套同时创建到同一工程。", ""]
    else:
        lines += ["", "当前仍为草案，模型须先完成各套范围/架构/业务摘要与语义复核并处理阻断，再提交创建确认；可在此批注调整。", ""]
    return "\n".join(lines)


def tree(entries, annotations=None):
    nodes = {}
    kinds = {item["path"]: item["kind"] for item in entries}
    for item in entries:
        current = nodes
        for part in item["path"].split("/"):
            current = current.setdefault(part, {})
    lines = ["<HarmonyOS>/"]

    def walk(children, prefix="", parent=""):
        ordered = sorted(children, key=lambda name: (CATEGORIES.index(name) if name in CATEGORIES else 4, name))
        for index, name in enumerate(ordered):
            last = index == len(ordered) - 1
            path = parent + "/" + name if parent else name
            full = prefix + ("└── " if last else "├── ") + name
            lines.append(full + ("/" if kinds.get(path, "directory") == "directory" else "") + (annotations or {}).get(path, ""))
            walk(children[name], prefix + ("    " if last else "│   "), path)

    walk(nodes)
    return "\n".join(lines) + "\n"


def detailed_markdown(plan, directory_tree):
    lines = ["# 架构分析与源码证据", "", "本文件按需查阅；开发者默认审阅 [鸿蒙目录方案](architecture-plan.md)。", "",
             "```text", directory_tree.rstrip(), "```", "", "## Android 模块与目录职责", ""]
    if plan.get("architectureAssessment"):
        assessment = plan["architectureAssessment"]
        lines += ["原架构模式：" + assessment["pattern"], "", assessment["summary"], ""]
        approach = assessment["targetApproach"]
        lines += ["目标方法：%s。适用原因：%s。代价：%s。" % (approach["style"], approach["reason"], approach["tradeoffs"]), ""]
        lines.extend("- %s → %s（%s）：%s" % (item["sourceScope"], ", ".join(item["targetModules"]), item["decision"], item["reason"]) for item in assessment["reuse"])
        lines.append("")
        for flow in assessment.get("criticalFlows", []):
            lines += ["### 关键链路：" + flow["name"], "",
                      "入口：%s；状态所有者：%s；参与模块：%s。" % (flow["entry"], flow["stateOwner"], ", ".join(flow["targetModules"])),
                      "契约：%s；生命周期：%s；失败处理：%s。" % (flow["contract"], flow["lifecycle"], flow["failure"]), ""]
    for mod in plan["sourceModules"]:
        lines.append("- `%s`（`%s`）：%s" % (mod["id"], mod["path"], mod["responsibility"]))
        lines.extend("  - `%s`：%s" % (d["path"], d["purpose"]) for d in mod["directories"])
    lines += ["", "## 目标模块与主要页面", ""]
    for mod in plan["modules"]:
        lines += ["### %s（%s / %s）" % (mod["id"], mod["category"], mod["packageKind"]), "",
                  "`%s`：%s" % (mod["path"], mod["responsibility"]), "", mod["rationale"], "",
                  "依赖：" + (", ".join(mod["dependencies"]) or "无"), ""]
        lines.extend("- `%s/%s`：%s" % (mod["path"], d["path"], d["purpose"]) for d in mod["directories"])
        lines.extend("- 页面组 %s → `%s/%s/`：来源 %s" % (p["name"], mod["path"], p["directory"], ", ".join(p["sourcePageIds"])) for p in mod["pages"])
        lines.append("")
    lines += ["## Android → HarmonyOS 映射", ""]
    lines.extend("- `%s` → `%s`（%s）：%s" % (m["source"], m["target"], ", ".join(m["sourcePaths"]), m["reason"]) for m in plan["mappings"])
    for key in ("excludedModules", "excludedPages"):
        lines.extend("- 排除 `%s`：%s" % (m["source"], m["reason"]) for m in plan[key])
    lines += ["", "## 源依赖与目标处理", ""]
    deps = {d["id"]: d for d in plan["sourceDependencies"]}
    for r in plan["dependencyResolutions"]:
        d = deps[r["sourceDependency"]]
        lines.append("- `%s` → `%s`（%s / %s）：%s；目标边 %s" % (d["from"], d["to"], d["kind"], r["action"], r["reason"], json.dumps(r["targetEdges"], ensure_ascii=False)))
    lines += ["", "## 拆合与归属决策", ""]
    lines.extend("- %s（%s）：%s" % (d["id"], d["kind"], d["reason"]) for d in plan["decisions"])
    lines.extend("- 暂无 %s：%s" % (d["category"], d["reason"]) for d in plan["emptyCategories"])
    lines += ["", "## 复核与不确定项", "", plan["review"]["summary"], ""]
    lines.extend("- %s [%s] %s：%s；影响：%s；后续：%s" % (u["id"], "阻断" if u["blocking"] else "非阻断", u["scope"], u["reason"], u["impact"], u["resolution"]) for u in plan["uncertainties"])
    lines += ["", "## 输入依据", "", "```json", json.dumps(plan["inputs"], ensure_ascii=False, indent=2), "```", "",
              "本交付只规划模块、关键目录与页面组归属。createEntries 仅包含目录，不展开 ArkTS 文件。", ""]
    if "sourceAudit" in plan:
        lines += [audit_markdown(plan["sourceAudit"])]
    return "\n".join(lines)


def cell(value):
    return " ".join(str(value).split()).replace("|", "\\|")


def proposal_markdown(plan, completion=None):
    """A directory decision page for developers who already know their Android app."""
    brief = plan.get("developerBrief")
    modules = {m["id"]: m for m in plan["modules"]}
    counts = plan["sourceAudit"]["counts"]
    status = plan["userReview"]["status"]
    state = {"awaiting-user-confirmation": "待确认，尚未创建目录", "blocked": "核查尚未完成，暂不能创建",
             "needs-developer-brief": "待补充项目理解摘要，再提交目录评审"}[status]
    completed = completion is not None and completion.get("status") == "complete"
    delegated = completed and completion.get("confirmation", {}).get("mode") == "recommended-options"
    if completed:
        state = "目录壳子已创建；业务实现与额外模块配置由下游完成"
    lines = ["# 鸿蒙目录方案", "", state + "。", "", "## 项目理解", ""]
    if brief:
        lines += [cell(brief["summary"]), "", "| 已理解的范围 | 关键行为与边界 | 鸿蒙归属 |", "|---|---|---|"]
        for domain in brief["domains"]:
            paths = ", ".join("`" + modules[mid]["path"] + "`" for mid in domain["targetModules"])
            lines.append("| %s | %s | %s |" % (cell(domain["name"]), cell(domain["understanding"]), paths))
        lines += ["", "沿用原架构：" + cell(brief["retainedArchitecture"])]
    else:
        lines += ["规划缺少业务/能力摘要，先补充 developerBrief 再提交目录评审。"]
    if plan.get("architectureAssessment"):
        approach = plan["architectureAssessment"]["targetApproach"]
        lines += ["", "目标架构方法：%s。%s 代价：%s。" % (cell(approach["style"]), cell(approach["reason"]), cell(approach["tradeoffs"]))]
    lines += ["", "核查范围：%s 个声明模块、%s 项主要源页面；未处置入口 %s 项。" %
              (counts["declaredModules"], len(plan["sourcePages"]), counts["unreviewedSurfaces"])]
    coverage = plan.get("inputFeatureCoverage", {})
    if coverage.get("mode") == "structured":
        lines.append("第一阶段功能：%s/%s 项已有归属或明确处置；排除 %s 项。" % (coverage["covered"], coverage["total"], coverage["excluded"]))
    analysis = plan.get("inputAnalysisCoverage", {})
    if analysis.get("mode") == "full-report":
        lines.append("第一阶段技术/适配结论：%s/%s 项已承接，原报告 `%s`。" % (analysis["covered"], analysis["total"], analysis["path"]))
    technology = plan["sourceAudit"].get("technology", {})
    tech = []
    if technology.get("nativeUnits"):
        owners = sorted({(d.get("target"), d.get("strategy", "待定")) for d in plan.get("nativeDecisions", [])}, key=str)
        tech.append("Native %d 个单元：%s" % (len(technology["nativeUnits"]), "；".join(
            (modules[target]["path"] if target in modules else "未保留/待定") + " / " + strategy for target, strategy in owners)))
    for stack, label in (("reactNative", "RN"), ("flutter", "Flutter")):
        if technology.get(stack, {}).get("status") == "evidence-found":
            decision = next((d for d in plan.get("stackDecisions", []) if d.get("stack") == stack), {})
            target = decision.get("target")
            tech.append(label + " → " + (modules[target]["path"] if target in modules else "未保留/待定") + " / " + decision.get("strategy", "待定"))
    lines += ["技术边界（仓库静态证据）：" + ("；".join(tech) if tech else "Native/RN/Flutter 未发现直接证据") + "。"]
    delivery_risks = [u for u in plan["uncertainties"] if set(u.get("blocks", [])) & {"implementation", "release"}]
    for risk in delivery_risks:
        lines += ["", "**实现/交付风险**：%s 影响：%s 处理：%s" % (cell(risk["reason"]), cell(risk["impact"]), cell(risk["resolution"]))]
    layout = plan.get("layoutDecision")
    lines += ["", "## 目录组织推荐", ""]
    if layout:
        lines += ["本方案：**%s**。" % LAYOUTS[layout["selected"]], "",
                  "整体推荐 **%s**：%s" % (LAYOUTS[layout["recommended"]], cell(layout["reason"])), "",
                  "| 方案 | 本项目收益 | 本项目成本 |", "|---|---|---|"]
        for option in layout["options"]:
            lines.append("| %s | %s | %s |" % (LAYOUTS[option["id"]], cell(option["benefit"]), cell(option["cost"])))
        maintenance = layout["maintainability"]
        lines += ["", "Android 开发者维护：" + cell(maintenance["naming"]), "约定：" + cell(maintenance["conventions"]), "",
                  "| 熟悉的 Android 位置 | 鸿蒙定位目录 | 定位依据 |", "|---|---|---|"]
        for example in maintenance["sourceLookupExamples"]:
            target_path = modules[example["targetModule"]]["path"] + "/" + example["targetDirectory"]
            lines.append("| `%s` | `%s` | %s |" % (example["sourcePath"], target_path, cell(example["reason"])))
    else:
        lines += ["尚未比较参考结构与源工程结构，需补充 layoutDecision 后再创建。"]
    entries = [{"path": m["path"], "kind": "directory"} for m in modules.values()]
    annotations = {m["path"]: "  → " + ", ".join(modules[mid]["path"] for mid in m["dependencies"])
                   for m in modules.values() if m["dependencies"]}
    lines += ["", "## 建议的鸿蒙目录", "", "```text", tree(entries, annotations).rstrip()]
    lines += ["```", "", "每个模块含 `src/main/ets`、`src/main/resources`；相同的子目录组织合并展示：", "",
              "| 适用模块 | 关键目录（省略 src/main/） |", "|---|---|"]
    groups = {}
    for mod in modules.values():
        directories = tuple(sorted(d["path"].removeprefix("src/main/") for d in mod["directories"] if d["path"] not in ("src/main/ets", "src/main/resources")))
        groups.setdefault(directories, []).append(mod["path"])
    for directories, paths in groups.items():
        lines.append("| %s | %s |" % (", ".join("`" + path + "`" for path in sorted(paths)),
                                     ", ".join("`" + path + "`" for path in directories) or "仅基础目录"))
    choices = brief.get("choices", []) if brief else []
    if choices:
        lines += ["", "## " + ("已采用的推荐方案" if delegated else "已确认的架构选择" if completed else "需要你决定"), ""]
        for choice in choices:
            paths = ", ".join("`" + modules[mid]["path"] + "`" for mid in choice["affectedModules"])
            if delegated:
                lines += ["- **%s**：已采用%s。%s 影响：%s。" % (
                    cell(choice["topic"]), cell(choice["recommendation"]), cell(choice["reason"]), paths)]
            else:
                lines += ["- **%s**：建议%s；备选%s。%s 影响：%s。" % (
                    cell(choice["topic"]), cell(choice["recommendation"]), cell(choice["alternative"]), cell(choice["reason"]), paths)]
    nonblocking = [u for u in plan["uncertainties"] if not u["blocking"]]
    if nonblocking:
        lines += ["", "已记录 %d 项不阻止目录创建的事项；其中实现/交付风险见上文，其余见[规划数据](architecture-plan.json)中的 uncertainties。" % len(nonblocking)]
    if completed:
        lines += ["", "实际工程：`%s`。创建结果见 [shell-receipt.json](%s)。" % (
            completion["target"], completion.get("receiptFile", "shell-receipt.json"))]
    elif status == "awaiting-user-confirmation":
        lines += ["", "确认后只生成目录壳子，保留 CLI 基础文件。回复“按此目录创建”，或直接在本页标注需调整的模块/目录；修改会同步到规划并重新确认。"]
    elif status == "blocked":
        lines += ["", "模型需先处理 %d 项源码核查问题、%d 项输入功能缺口、%d 项架构阻断及未完成的语义复核，再提交创建确认。" % (
            counts["errors"], len(coverage.get("missing", [])), sum(u["blocking"] for u in plan["uncertainties"]))]
    detail_link = " · [分析与源码证据](architecture-details.md)" if plan["userReview"].get("detailsDocument") else ""
    lines += ["", "[完整目录树](architecture-tree.txt)" + detail_link + " · [编辑规划 JSON](architecture-plan.json)", ""]
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("inspect", "query", "audit", "render"))
    parser.add_argument("--android", required=True, type=Path)
    parser.add_argument("--plan", type=Path)
    parser.add_argument("--proposal", choices=tuple(LAYOUTS), help="select a comparison proposal for query/audit; render always expands all three")
    parser.add_argument("--feature-list", type=Path)
    parser.add_argument("--reference", type=Path)
    parser.add_argument("--out-dir", type=Path)
    parser.add_argument("--refresh-source", action="store_true", help="ignore metadata cache and rescan source")
    parser.add_argument("--details", action="store_true", help="also render the full analysis Markdown")
    parser.add_argument("--editable-md", action="store_true", help="also render the full editable JSON-in-Markdown copy")
    parser.add_argument("--draft", action="store_true", help="inspect also creates a source-fact plan draft if plan-input.json does not exist")
    parser.add_argument("--view", choices=("modules", "packages", "files", "surfaces", "imports", "technology", "findings", "dependencies", "features", "analysis"), default="modules")
    parser.add_argument("--section", choices=ANALYSIS_SECTIONS, help="select one upstream feature-analysis section")
    parser.add_argument("--module", help="filter query results to one source module id")
    parser.add_argument("--scope", help="filter files/surfaces/imports/packages by an Android-relative path")
    parser.add_argument("--depth", type=int, default=2, help="package grouping depth below namespace (1..8)")
    parser.add_argument("--limit", type=int, default=50)
    parser.add_argument("--offset", type=int, default=0)
    args = parser.parse_args(argv)
    started = time.perf_counter()
    try:
        root = args.android.resolve()
        require(root.is_dir(), "Android source directory missing")
        selected_plan = load_plan(args.plan) if args.plan and args.command != "inspect" else None
        require(not args.proposal or args.command in ("query", "audit"), "--proposal is for query/audit; render expands the comparison")
        require(not args.proposal or (selected_plan and selected_plan.get("kind") == COMPARISON_KIND), "--proposal requires a comparison --plan; concrete proposal files are already selected")
        if selected_plan and selected_plan.get("kind") == COMPARISON_KIND:
            if args.proposal:
                selected_plan = select_proposal(selected_plan, args.proposal)
            elif args.command == "audit" or (args.command == "query" and args.view in ("findings", "dependencies")):
                raise PlanError("choose --proposal android-mirror/harmony-practice/hybrid for target-specific diagnostics")
        if selected_plan is not None:
            for key in ("featureList", "reference"):
                option = "feature_list" if key == "featureList" else key
                recorded = (selected_plan.get("inputs", {}).get(key) or {}).get("path")
                if getattr(args, option) is None and recorded:
                    setattr(args, option, Path(recorded))
        if selected_plan is None and args.feature_list is None:
            upstream_dir = root.parent / (root.name + "-migration") / ".migration/feature-analysis"
            for filename in ("inventory.json", "feature-analysis.json"):
                upstream = upstream_dir / filename
                if upstream.is_file():
                    args.feature_list = upstream
                    break
        reference = args.reference.resolve() if args.reference else None
        out = (args.out_dir or root.parent / (root.name + "-migration") / ".migration" / "architecture-plan").resolve()
        require(not within(out, root), "output must be outside Android source")
        if reference:
            require(not within(out, reference) if reference.is_dir() else not within(reference, out),
                    "output must be outside reference input")
        if args.feature_list:
            require(args.feature_list.is_file(), "--feature-list must be a UTF-8 text file")
            args.feature_list.read_text(encoding="utf-8-sig")
        inventory_started = time.perf_counter()
        files = inventory(root)
        inventory_seconds = time.perf_counter() - inventory_started
        names = {item["path"] for item in files}
        require(any(name in names for name in ("settings.gradle", "settings.gradle.kts", "build.gradle", "build.gradle.kts"))
                and any(name.endswith("AndroidManifest.xml") for name in names), "expected Android Gradle root with Manifest")
        inputs = {"androidRoot": root.as_posix(),
                  "featureList": identity(args.feature_list.resolve() if args.feature_list else None), "reference": identity(reference)}
        baseline_started = time.perf_counter()
        candidates = [out / "source-baseline.json"]
        if args.plan:
            candidates.append(args.plan.resolve().parent / "source-baseline.json")
        candidates.append(root.parent / (root.name + "-migration") / ".migration/architecture-plan/source-baseline.json")
        baseline, reused = source_baseline(root, files, candidates, args.refresh_source)
        baseline_seconds = time.perf_counter() - baseline_started
        catalog = feature_catalog(args.feature_list)
        require_catalog_root(catalog, root)
        summary = source_summary(root, baseline, catalog)
        value = {"androidRoot": root.as_posix(), "inputs": inputs, "files": files,
                 "buildAndManifestFiles": [name for name in sorted(names) if Path(name).name in
                    ("settings.gradle", "settings.gradle.kts", "build.gradle", "build.gradle.kts", "AndroidManifest.xml", "libs.versions.toml")]}
        outputs = {} if reused and args.command != "inspect" else {
            "source-inventory.json": json.dumps(value, ensure_ascii=False, separators=(",", ":")) + "\n",
            "source-baseline.json": json.dumps(baseline, ensure_ascii=False, separators=(",", ":")) + "\n",
            "source-summary.json": json.dumps(summary, ensure_ascii=False, indent=2) + "\n"}
        query_result = None
        if args.command == "query":
            require(1 <= args.limit <= 200 and args.offset >= 0, "query limit must be 1..200 and offset nonnegative")
            require(1 <= args.depth <= 8, "depth must be 1..8")
            if args.scope:
                relative(args.scope, "query scope", allow_root=True)
            selected_module = next((m for m in baseline["modules"] if m["id"] == args.module), None) if args.module else None
            require(not args.module or selected_module is not None, "unknown source module: " + str(args.module))
            require(not args.module or args.view in ("modules", "packages", "files", "surfaces", "imports", "technology"),
                    "module filter supports modules/packages/files/surfaces/imports/technology")
            if args.view == "features":
                items = catalog["features"]
            elif args.view == "analysis":
                items = catalog.get("analysisRecords", [])
                if args.section:
                    items = [item for item in items if item["section"] == args.section]
            elif args.view == "packages":
                items = package_groups(baseline, args.depth)
            elif args.view == "dependencies":
                require(args.plan is not None, "query dependencies requires --plan")
                model = prepare_plan(selected_plan)
                fill_simple_resolutions(model)
                handled = {r["sourceDependency"] for r in model["dependencyResolutions"]}
                items = [d for d in model.get("sourceDependencies", []) if d["id"] not in handled]
            elif args.view == "findings":
                require(args.plan is not None, "query findings requires --plan")
                items = audit_plan(prepare_plan(selected_plan), baseline, files)["findings"]
            elif args.view == "technology":
                tech = baseline["technology"]
                items = [{**unit, "recordKind": "native-unit"} for unit in tech["nativeUnits"]]
                for stack in ("reactNative", "flutter"):
                    items += [{"kind": stack, "status": tech[stack]["status"], "evidence": ref} for ref in tech[stack]["evidence"]]
                items += [{"kind": "hybrid-source", "file": file} for file in tech["hybridSourceFiles"]]
            else:
                key = {"modules": "modules", "files": "codeFiles", "surfaces": "surfaceCandidates", "imports": "importCandidates"}[args.view]
                items = baseline[key]
            if selected_module:
                items = [item for item in items if item.get("moduleId", item.get("id")) == args.module
                         or any(is_under(file, selected_module["path"]) for file in
                                [item.get("fromFile", ""), item.get("file", ""), item.get("evidence", {}).get("file", "")] if file)]
            if args.scope:
                require(args.view in ("files", "surfaces", "imports", "packages"), "scope supports files/surfaces/imports/packages")
                items = [item for item in items if any(is_under(file, args.scope) for file in
                         [item.get("file", ""), item.get("path", ""), item.get("fromFile", ""),
                          *item.get("sourceFiles", []), item.get("evidence", {}).get("file", "")] if file)
                         or (args.view == "packages" and is_under(args.scope, item["path"]))]
            query_result = {"view": args.view, "total": len(items), "offset": args.offset,
                            "items": items[args.offset:args.offset + args.limit]}
            ready = True
        elif args.command == "inspect":
            if args.draft and not (out / "plan-input.json").exists():
                outputs["plan-input.json"] = json.dumps(draft_plan(root, inputs, baseline), ensure_ascii=False, indent=2) + "\n"
            ready = True
        elif args.command == "audit":
            require(args.plan is not None, "audit requires --plan")
            plan = prepare_plan(selected_plan)
            value = audit_plan(plan, baseline, files)
            value["androidRoot"] = root.as_posix()
            value["inputs"] = inputs
            value["inputPathsMatch"] = input_paths(plan.get("inputs", {}), root) == inputs
            if not value["inputPathsMatch"]:
                value["findings"].insert(0, {"code": "input-path-mismatch", "severity": "error",
                                            "message": "Plan paths do not match the source root/catalog/reference"})
                value["counts"]["errors"] += 1
                value["passed"] = False
            outputs.update({"architecture-audit.json": json.dumps(value, ensure_ascii=False, indent=2) + "\n",
                            "architecture-audit.md": audit_markdown(value)})
            ready = value["passed"]
        else:
            require(args.plan is not None, "render requires --plan")
            value = selected_plan
            if value.get("kind") == COMPARISON_KIND:
                value, plans = validate_comparison(value, root, inputs, files, baseline)
                combined_trees = []
                for plan in plans:
                    prefix = "proposals/" + plan["proposalId"] + "/"
                    directory_tree = tree(plan["createEntries"])
                    combined_trees.append(LAYOUTS[plan["proposalId"]] + "\n" + directory_tree)
                    if args.details:
                        plan["userReview"]["detailsDocument"] = "architecture-details.md"
                        outputs[prefix + "architecture-details.md"] = detailed_markdown(plan, directory_tree)
                    outputs[prefix + "architecture-plan.json"] = json.dumps(plan, ensure_ascii=False, indent=2) + "\n"
                    outputs[prefix + "architecture-plan.md"] = proposal_markdown(plan)
                    outputs[prefix + "architecture-tree.txt"] = directory_tree
                outputs.update({"architecture-plan.json": json.dumps(value, ensure_ascii=False, indent=2) + "\n",
                                "architecture-plan.md": comparison_markdown(value, plans), "architecture-tree.txt": "\n".join(combined_trees)})
                if args.editable_md:
                    outputs["architecture-review.md"] = editable_markdown(value)
                ready = value["readyForSelection"]
            else:
                existing_catalog = out / "architecture-plan.json"
                if existing_catalog.is_file():
                    existing_kind = json.loads(existing_catalog.read_text(encoding="utf-8-sig")).get("kind")
                    require(existing_kind != COMPARISON_KIND,
                            "a single proposal cannot overwrite the three-proposal comparison; update the comparison input or use a separate revision output")
                value = validate(value, root, inputs, files, baseline)
                if args.details:
                    value["userReview"]["detailsDocument"] = "architecture-details.md"
                directory_tree = tree(value["createEntries"])
                outputs.update({"architecture-plan.json": json.dumps(value, ensure_ascii=False, indent=2) + "\n",
                                "architecture-plan.md": proposal_markdown(value), "architecture-tree.txt": directory_tree})
                if args.details:
                    outputs["architecture-details.md"] = detailed_markdown(value, directory_tree)
                if args.editable_md:
                    outputs["architecture-review.md"] = editable_markdown(value)
                ready = value["readyForScaffold"]
        out.mkdir(parents=True, exist_ok=True)
        protected_inputs = {p.resolve() for p in (args.plan, args.feature_list, reference) if p and p.is_file()}
        for name in outputs:
            output_file = out / name
            require(within(output_file.resolve(), out), "output escapes artifact directory: " + name)
            for part in (output_file, *output_file.parents):
                if part == out:
                    break
                require(not part.is_symlink() and not getattr(part, "is_junction", lambda: False)(), "refusing linked output path: " + name)
            require(output_file.resolve() not in protected_inputs, "output would overwrite an input: " + name)
        for name, content in outputs.items():
            (out / name).parent.mkdir(parents=True, exist_ok=True)
            with (out / name).open("w", encoding="utf-8", newline="\n") as handle:
                handle.write(content)
        metrics = {"inventorySeconds": round(inventory_seconds, 4), "baselineSeconds": round(baseline_seconds, 4),
                   "baselineReused": reused, "totalSeconds": round(time.perf_counter() - started, 4)}
        print(json.dumps({"outputDirectory": out.as_posix(), "files": list(outputs), "metrics": metrics,
                          **(query_result or {}),
                          "readyForScaffold": value.get("readyForScaffold") if args.command == "render" else None,
                          "readyForSelection": value.get("readyForSelection") if args.command == "render" else None,
                          "userReviewStatus": value.get("userReview", {}).get("status") if args.command == "render" else None,
                          "sourceAuditPassed": ready if args.command == "audit" else None}, ensure_ascii=False))
        return 0 if ready else 2
    except (PlanError, OSError, ValueError, TypeError, KeyError, AttributeError, RecursionError) as exc:
        print("architecture plan error: " + str(exc), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
