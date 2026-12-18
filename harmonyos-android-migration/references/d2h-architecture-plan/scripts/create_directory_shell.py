#!/usr/bin/env python3
"""Create/reuse a DevEco CLI base project and materialize a validated directory plan.

Default: read-only preview. --apply --user-confirmed creates the shell after user approval. Added feature/
shared modules are directories, not registered HAR/HSP projects. No business
source, module configuration, build, signing or device commands are generated.
"""
import argparse
import json
import os
from pathlib import Path, PurePosixPath
import shutil
import signal
import subprocess
import sys
import time

from plan_architecture import (LAYOUTS, PlanError, comparison_markdown, file_metadata, fill_simple_resolutions, identity, inventory,
                               load_plan, prepare_plan, proposal_markdown, relative, require, select_proposal, source_baseline, validate, within)
from source_audit import tokens


def link(path):
    return path.is_symlink() or getattr(path, "is_junction", lambda: False)()


def checked_path(root, value):
    relative(value, "planned shell directory")
    path = root / value
    require(within(path.resolve(), root), "shell path escapes target: " + value)
    for item in (path, *path.parents):
        if item == root.parent:
            break
        require(not link(item), "shell path traverses a link: " + str(item))
        require(not item.exists() or item.is_dir(), "planned directory conflicts with file: " + str(item))
    return path


def module_records(profile):
    """Read only literal name/srcPath pairs from the root JSON5 modules array.

    Tokens carry source offsets, so the one srcPath edit preserves all comments,
    formatting and unrelated configuration. This is not a general JSON5 writer.
    """
    ts = tokens(profile)
    root_depth, start = 0, None
    for i, token in enumerate(ts[:-2]):
        if token[:2] == ("punct", "{"):
            root_depth += 1
        elif token[:2] == ("punct", "}"):
            root_depth -= 1
        elif root_depth == 1 and token[1] == "modules" and ts[i + 1][1] == ":" and ts[i + 2][1] == "[":
            start = i + 3
            break
    require(start is not None, "root build-profile.json5 has no literal modules array")
    records, depth, current, index = [], 0, None, start
    while index < len(ts):
        token = ts[index]
        if token[:2] == ("punct", "]") and depth == 0:
            return records
        if token[:2] == ("punct", "{"):
            if depth == 0:
                current = {}
            depth += 1
        elif token[:2] == ("punct", "}"):
            depth -= 1
            if depth == 0:
                require("name" in current and "srcPath" in current, "module name/srcPath must be literal strings")
                records.append(current)
        elif depth == 1 and token[1] in ("name", "srcPath") and index + 2 < len(ts) and ts[index + 1][1] == ":":
            value = ts[index + 2]
            require(value[0] == "string" and "$" not in value[1], "module name/srcPath must be literal strings")
            current[token[1]] = value[1]
            if token[1] == "srcPath":
                current["srcToken"] = value
        index += 1
    raise PlanError("unterminated modules array")


def replace_src_path(profile, token, path):
    start = token[3]
    quote = profile[start]
    end = start + 1
    while end < len(profile):
        if profile[end] == "\\":
            end += 2
        elif profile[end] == quote:
            return profile[:start] + json.dumps("./" + path) + profile[end + 1:]
        else:
            end += 1
    raise PlanError("unterminated module srcPath string")


def cli_prefix(executable):
    resolved = shutil.which(executable) if not Path(executable).is_file() else executable
    require(resolved is not None, "devecocli unavailable; install/configure it or pass --deveco-cli with its JS/EXE path")
    path = Path(resolved).resolve()
    if path.suffix.lower() in (".cmd", ".bat", ".ps1"):
        # npm's Windows shim has a known adjacent JS entry. Do not launch cmd /c
        # or compose a shell command from application names or project paths.
        path = path.parent / "node_modules" / "@deveco" / "deveco-cli" / "cli.js"
        require(path.is_file(), "cannot resolve npm CLI shim; pass the actual devecocli JS/EXE path")
    if path.suffix.lower() in (".js", ".mjs", ".cjs"):
        node = shutil.which("node")
        require(node is not None, "Node.js is required for the DevEco CLI JS entry")
        return [node, str(path)]
    return [str(path)]


def run_cli(command, logs, name, timeout):
    logs.mkdir(parents=True, exist_ok=True)
    stdout, stderr = logs / (name + ".stdout.log"), logs / (name + ".stderr.log")
    require(not link(stdout) and not link(stderr), "refusing linked CLI log files")
    env = dict(os.environ, DEVECO_CLI_SKIP_VERSION_CHECK="1")
    flags = {"creationflags": subprocess.CREATE_NO_WINDOW | subprocess.CREATE_NEW_PROCESS_GROUP} if os.name == "nt" else {"start_new_session": True}
    with stdout.open("wb") as out, stderr.open("wb") as err:
        child = subprocess.Popen(command, stdin=subprocess.DEVNULL, stdout=out, stderr=err, env=env, shell=False, **flags)
        try:
            code = child.wait(timeout=timeout)
        except subprocess.TimeoutExpired:
            if os.name == "nt":
                subprocess.run(["taskkill", "/PID", str(child.pid), "/T", "/F"], stdin=subprocess.DEVNULL,
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=10,
                               creationflags=subprocess.CREATE_NO_WINDOW, check=False)
            else:
                os.killpg(child.pid, signal.SIGKILL)
            child.wait(timeout=10)
            raise PlanError("DevEco CLI timed out; partial project retained for inspection: " + str(logs))
    require(code == 0, "DevEco CLI failed (exit %s); inspect %s" % (code, logs))
    return {"args": command[1:], "stdout": str(stdout), "stderr": str(stderr), "exitCode": code}


def file_contents(root):
    result = {}
    for current, dirs, files in os.walk(root, followlinks=False):
        for name in dirs:
            require(not link(Path(current) / name), "base project contains a directory link")
        dirs[:] = sorted(d for d in dirs if d not in (".git", ".hvigor", "build", "oh_modules", ".idea"))
        for name in sorted(files):
            path = Path(current) / name
            require(not link(path), "base project contains a file link")
            result[path.relative_to(root).as_posix()] = path.read_bytes()
    return result


def base_project(root):
    for name in ("build-profile.json5", "oh-package.json5", "hvigorfile.ts", "AppScope/app.json5"):
        path = root / name
        require(path.is_file() and not link(path), "missing/linked base project file: " + name)
    profile = (root / "build-profile.json5").read_text(encoding="utf-8-sig")
    records = module_records(profile)
    require(bool(records), "base project has no registered module")
    return profile, records


def update_review_page(plan_file, validated, receipt, receipt_file):
    page = plan_file.parent / "architecture-plan.md"
    if not page.is_file() or link(page):
        return False
    current = page.read_text(encoding="utf-8-sig")
    previous = None
    try:
        previous = json.loads(receipt_file.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError):
        pass
    for details in (None, "architecture-details.md"):
        model = {**validated, "userReview": {**validated["userReview"], "detailsDocument": details}}
        candidates = [proposal_markdown(model)]
        if isinstance(previous, dict) and previous.get("status") == "complete" and isinstance(previous.get("target"), str) and isinstance(previous.get("confirmation"), dict):
            candidates.append(proposal_markdown(model, previous))
        if current in candidates:
            value = {**receipt, "receiptFile": receipt_file.as_posix()}
            with page.open("w", encoding="utf-8", newline="\n") as handle:
                handle.write(proposal_markdown(model, value))
            receipt["receiptFile"] = value["receiptFile"]
            return True
    return False


def update_comparison_page(out, plan_file, validated, receipt, receipt_file):
    """Update generated comparison prose only; preserve annotations and edits."""
    page, catalog_file = out / "architecture-plan.md", out / "architecture-plan.json"
    try:
        if not page.is_file() or not catalog_file.is_file() or link(page) or link(catalog_file):
            return False
        expected_file = checked_path(out, "proposals/" + validated["proposalId"]) / "architecture-plan.json"
        if link(expected_file) or expected_file.resolve() != plan_file:
            return False
        original_catalog = catalog_file.read_bytes()
        comparison = load_plan(catalog_file, include_derived=True)
        if comparison.get("kind") != "harmony-architecture-comparison":
            return False
        materialized = select_proposal(comparison, validated["proposalId"])
        fill_simple_resolutions(materialized)
        if prepare_plan(materialized) != prepare_plan(validated):
            return False
        files = [checked_path(out, "proposals/" + ident) / "architecture-plan.json" for ident in LAYOUTS]
        if any(link(file) for file in files):
            return False
        plans = [load_plan(file, include_derived=True) for file in files]
        if any(plan.get("proposalId") != ident for plan, ident in zip(plans, LAYOUTS)):
            return False
        candidates = [comparison_markdown(comparison, plans)]
        if receipt_file.is_file():
            previous = json.loads(receipt_file.read_text(encoding="utf-8-sig"))
            if previous.get("status") == "complete":
                candidates.append(comparison_markdown(comparison, plans, previous))
        current = page.read_text(encoding="utf-8-sig")
        if current not in candidates or catalog_file.read_bytes() != original_catalog:
            return False
        completion = {**receipt, "receiptFile": receipt_file.as_posix()}
        with page.open("w", encoding="utf-8", newline="\n") as handle:
            handle.write(comparison_markdown(comparison, plans, completion))
        return True
    except (PlanError, OSError, ValueError, TypeError, KeyError):
        return False


def relocate_entry(root, product_path):
    profile, records = base_project(root)
    already = next((r for r in records if r["srcPath"].removeprefix("./") == product_path), None)
    if already:
        checked_path(root, product_path)
        require((root / product_path / "src/main/module.json5").is_file(), "registered product has no module.json5")
        return {"moved": False, "moduleName": already["name"], "srcPath": product_path}
    require(len(records) == 1 and records[0]["srcPath"] in ("entry", "./entry"),
            "reuse requires a matching product path or a single standard entry module")
    source, target = checked_path(root, "entry"), checked_path(root, product_path)
    require(source.is_dir(), "base project entry directory missing")
    require(not target.exists(), "product destination already exists; refusing to merge or overwrite it")
    package = source / "oh-package.json5"
    if package.is_file():
        require(not any(t[0] == "string" and t[1].startswith("file:") for t in tokens(package.read_text(encoding="utf-8-sig"))),
                "entry has local file dependencies; relocating it requires an explicit dependency-path migration")
    before = file_contents(root)
    updated = replace_src_path(profile, records[0]["srcToken"], product_path)
    target.parent.mkdir(parents=True, exist_ok=True)
    # Both resolved paths were checked to remain inside this explicit target.
    source.rename(target)
    try:
        (root / "build-profile.json5").write_text(updated, encoding="utf-8")
    except OSError:
        target.rename(source)
        raise
    after = file_contents(root)
    for name, contents in before.items():
        if name == "build-profile.json5":
            continue
        moved_name = product_path + name[len("entry"):] if name.startswith("entry/") else name
        require(after.get(moved_name) == contents, "base file changed during relocation: " + name)
    require(module_records(updated)[0]["srcPath"] == "./" + product_path, "root module registration did not follow entry relocation")
    return {"moved": True, "moduleName": records[0]["name"], "from": "entry", "srcPath": product_path}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--android", required=True, type=Path)
    parser.add_argument("--plan", required=True, type=Path)
    parser.add_argument("--target", required=True, type=Path)
    parser.add_argument("--product-id")
    parser.add_argument("--app-name")
    parser.add_argument("--bundle-name")
    parser.add_argument("--api-level", type=int)
    parser.add_argument("--device-types", nargs="+", default=["phone"])
    parser.add_argument("--deveco-cli", default=os.environ.get("DEVECO_CLI_BINARY", "devecocli"))
    parser.add_argument("--reuse", action="store_true", help="reuse an existing base project, preserving its files")
    parser.add_argument("--apply", action="store_true", help="create the base and directories; default is read-only preview")
    parser.add_argument("--user-confirmed", action="store_true", help="operator confirms the user approved this directory proposal; required with --apply")
    parser.add_argument("--confirmation-mode", choices=("reviewed-proposal", "recommended-options"), default="reviewed-proposal",
                        help="record whether approval follows proposal review or explicit delegation to recommended choices")
    parser.add_argument("--refresh-source", action="store_true", help="rescan source instead of reusing a metadata-matching baseline")
    parser.add_argument("--timeout-seconds", type=int, default=120)
    parser.add_argument("--out-dir", type=Path)
    args = parser.parse_args(argv)
    started = time.perf_counter()
    try:
        android = args.android.resolve()
        require(android.is_dir(), "Android source root missing")
        plan_file = args.plan.resolve()
        original_plan_contents = plan_file.read_bytes()
        plan = load_plan(plan_file)
        if plan.get("kind") == "harmony-architecture-comparison":
            print(json.dumps({"status": "selection-required", "reason": "Select and confirm one proposal, then pass its proposals/<id>/architecture-plan.json; the comparison cannot create a shell", "planFile": str(plan_file)}, ensure_ascii=False))
            return 2
        require(not link(args.target), "target root cannot be a link")
        target = args.target.resolve()
        require(not within(target, android) and not within(android, target), "target must be separate from Android source")
        out = (args.out_dir or plan_file.parent).resolve()
        require(not within(out, target) and not within(target, out), "receipt/log directory and shell project must be separate")
        require(not within(out, android), "receipt directory must be outside Android source")
        records = inventory(android)
        recorded_inputs = plan.get("inputs", {})
        protected_files = {plan_file}
        inputs = {"androidRoot": android.as_posix()}
        for key in ("featureList", "reference"):
            record = recorded_inputs.get(key)
            inputs[key] = identity(Path(record["path"]).resolve()) if record else None
            if record:
                reference_path = Path(record["path"]).resolve()
                require(not within(target, reference_path) and not within(reference_path, target), "target overlaps a planning input")
                if reference_path.is_dir():
                    require(not within(out, reference_path), "receipt directory overlaps reference project")
                else:
                    protected_files.add(reference_path)
        for name in ("shell-receipt.json", "shell-logs/create-help.stdout.log", "shell-logs/create-help.stderr.log", "shell-logs/create.stdout.log", "shell-logs/create.stderr.log"):
            require((out / name).resolve() not in protected_files, "shell output would overwrite a planning input")
        baseline, reused_baseline = source_baseline(android, records, [plan_file.parent / "source-baseline.json",
            out / "source-baseline.json", android.parent / (android.name + "-migration") / ".migration/architecture-plan/source-baseline.json"], args.refresh_source)
        input_snapshots = {"architecturePlan": file_metadata(plan_file)}
        if inputs.get("featureList"):
            input_snapshots["featureAnalysis"] = file_metadata(inputs["featureList"]["path"])
        validated = validate(plan, android, inputs, records, baseline)
        if not validated["readyForScaffold"]:
            print(json.dumps({"status": "blocked", "reason": "architecture plan still needs source/semantic review", "sourceAudit": validated["sourceAudit"]["counts"]}))
            return 2
        if not validated.get("architectureAssessment"):
            print(json.dumps({"status": "blocked", "reason": "source architecture assessment/reuse decisions are required before shell creation"}))
            return 2
        if not validated.get("developerBrief"):
            print(json.dumps({"status": "blocked", "reason": "a concrete developer understanding brief is required before the directory decision"}))
            return 2
        require(args.confirmation_mode != "recommended-options" or validated["proposalId"] == validated["layoutDecision"]["recommended"],
                "recommended-options must use the actually recommended proposal; choose reviewed-proposal for an explicit different choice")
        products = [m for m in validated["modules"] if m["category"] == "products"]
        chosen = next((p for p in products if p["id"] == args.product_id), None) if args.product_id else products[0] if len(products) == 1 else None
        require(chosen is not None, "select the base HAP with --product-id when there are multiple products")
        directories = sorted({e["path"] for e in validated["createEntries"]} |
                             {m["path"] + "/src/main/ets" for m in validated["modules"]} |
                             {m["path"] + "/src/main/resources" for m in validated["modules"]})
        for value in directories:
            checked_path(target, value)
        if args.reuse:
            require(target.is_dir(), "--reuse requires an existing base project")
            base_project(target)
        else:
            require(not target.exists() or not any(target.iterdir()), "target not empty; use --reuse for an existing base project")
            require(bool(args.app_name and args.app_name.strip()), "--app-name is required for DevEco CLI creation")
        require(1 <= args.timeout_seconds <= 600, "timeout must be between 1 and 600 seconds")
        preview = {"status": "preview", "target": str(target), "product": chosen["id"], "productPath": chosen["path"],
                   "planFile": str(plan_file), "proposalId": validated["proposalId"],
                   "featureAnalysis": (validated["inputs"].get("featureList") or {}).get("path"),
                   "inputSnapshots": input_snapshots,
                   "layoutDecision": validated["layoutDecision"],
                   "userConfirmationRequired": True, "reviewChecklist": validated["userReview"]["checklist"],
                   "architectureChoices": validated["userReview"]["architectureChoices"],
                   "directories": directories, "businessFilesToGenerate": [], "directoryOnlyModules": [m["id"] for m in validated["modules"] if m["id"] != chosen["id"]]}
        if not args.apply:
            print(json.dumps(preview, ensure_ascii=False))
            return 0
        if not args.user_confirmed:
            print(json.dumps({"status": "blocked", "reason": "explicit user approval is required; pass --user-confirmed only after approval",
                              "planFile": str(plan_file)}, ensure_ascii=False))
            return 2
        require(plan_file.read_bytes() == original_plan_contents, "plan changed during execution; review the revised file")
        creation = None
        if not args.reuse:
            prefix = cli_prefix(args.deveco_cli)
            logs = out / "shell-logs"
            require(not link(logs), "refusing linked CLI log directory")
            run_cli(prefix + ["create", "--help"], logs, "create-help", min(args.timeout_seconds, 20))
            help_text = (logs / "create-help.stdout.log").read_text(encoding="utf-8", errors="replace")
            require("--project-path" in help_text and "--app-name" in help_text, "DevEco CLI create capability does not match this adapter")
            command = prefix + ["create", "--project-path", str(target), "--app-name", args.app_name]
            if args.bundle_name:
                command += ["--bundle-name", args.bundle_name]
            if args.api_level is not None:
                command += ["--api-level", str(args.api_level)]
            command += ["--device-types", *args.device_types]
            creation = run_cli(command, logs, "create", args.timeout_seconds)
        require(plan_file.read_bytes() == original_plan_contents, "plan changed during execution; do not materialize revised directories")
        moved = relocate_entry(target, chosen["path"])
        before = file_contents(target)
        created, reused = [], []
        for value in directories:
            directory = checked_path(target, value)
            (reused if directory.exists() else created).append(value)
            directory.mkdir(parents=True, exist_ok=True)
        require(file_contents(target) == before, "directory materialization unexpectedly changed base project files")
        require(inventory(android) == records, "Android file metadata changed during shell creation; review before continuing")
        require(plan_file.read_bytes() == original_plan_contents, "architecture input changed during shell creation")
        require(all(file_metadata(item["path"]) == item for item in input_snapshots.values()),
                "confirmed plan or feature-analysis metadata changed during shell creation")
        receipt = {**preview, "status": "complete",
                   "userConfirmationRequired": False,
                   "confirmation": {"planFile": str(plan_file), "userConfirmed": True, "mode": args.confirmation_mode,
                                    "adoptedChoices": [{"id": choice["id"], "selection": choice["recommendation"]}
                                        for choice in validated["userReview"]["architectureChoices"]]
                                        if args.confirmation_mode == "recommended-options" else []},
                   "metrics": {"baselineReused": reused_baseline, "totalSeconds": round(time.perf_counter() - started, 4)},
                   "baseProjectCreated": creation is not None, "cli": creation, "registeredProduct": moved,
                   "createdDirectories": created, "existingDirectories": reused,
                   "verification": {"allDirectoriesExist": all((target / d).is_dir() for d in directories),
                                    "baseFilesPreserved": True, "sourceMetadataUnchanged": True, "sourceWritePerformed": False,
                                    "buildPerformed": False, "businessCodeGenerated": False,
                                    "additionalModuleConfigsGenerated": False}}
        out.mkdir(parents=True, exist_ok=True)
        receipt_file = out / "shell-receipt.json"
        require(not link(receipt_file), "refusing linked shell receipt")
        receipt["verification"]["reviewPageUpdated"] = update_review_page(plan_file, validated, receipt, receipt_file)
        receipt["verification"]["comparisonPageUpdated"] = update_comparison_page(out, plan_file, validated, receipt, receipt_file)
        receipt_file.write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(json.dumps({"status": "complete", "target": str(target), "receipt": str(receipt_file), "directoriesCreated": len(created)}, ensure_ascii=False))
        return 0
    except (PlanError, OSError, ValueError, TypeError, KeyError, subprocess.SubprocessError) as exc:
        print("directory shell error: " + str(exc), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
