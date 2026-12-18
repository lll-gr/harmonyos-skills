---
name: d2h-utg-ai-generate
description: Independently generate or repair a source-derived UI Transition Graph with AI-assisted code understanding. Produces schema-checked utg.json, click_paths.json, and page.json for Android View/Fragment, Jetpack Compose, Voyager, and uni-app/Vue projects; for Android runtime capture, replays the generated plan directly through ADB and captures screenshots plus UIAutomator view trees. Use when source analysis must produce a UTG and optionally collect device evidence without another skill or AI navigation service.
---

# AI-assisted source UTG generation

Use source evidence to identify pages and transitions, then hand only structured facts to the bundled deterministic scripts. The model must not directly author the final `utg.json`, `click_paths.json`, or `page.json`.

This skill owns two explicit phases:

1. **Source phase** — runs for independent generation or repair; produces the validated graph, paths, and capture plan without requiring a device. Skip it in explicit existing-plan capture mode.
2. **Runtime phase** — runs when screenshot/DOM capture is requested and an unlocked Android ADB device is available. The bundled TypeScript script consumes `page.json`, replays deterministic navigation steps through ADB, and captures device evidence itself.

The source-analysis mode runs independently. The explicit existing-plan capture mode may consume a validated page.json produced by d2h-utg-static-generate; it must not repeat source analysis or overwrite that graph. Do not use AutoGLM or blind crawling. The runtime phase is targeted deterministic replay, not blind crawling: only nodes marked `capture=true` in `page.json` are requested.

## Inputs

Resolve absolute paths for:

- `source_project_dir` — application source root.
- `output_workspace` — a new or explicitly selected UTG workspace. In the droid2hmos migration flow, set this to `<工程名>-migration/.migration/utg/` so the UTG artifacts live in the migration workspace alongside `spec/`, `report/`, `tasks/`, `arch/`, instead of inside either source project.
- Optional existing `utg.json` and `click_paths.json` when the user requests repair.
- Optional page/module scope. Never broaden a scoped request silently.
- For runtime capture: Node.js 22.18+ (or 23.6+), `adb`, an installed APK on an unlocked device, optional `device_serial`, and `capture_workspace` (default `<output_workspace>/../ui_info` — a `ui_info/` sibling of the UTG workspace; in the migration flow use `<工程名>-migration/.migration/ui_info/`, sibling of `.migration/utg/`).

Write to a new workspace unless the user explicitly requested repair in place. Do not overwrite unrelated UTG or capture artifacts.

## Existing-plan capture mode

When the caller provides an existing `page.json`, skip source-generation steps 1–5. Validate the referenced graph/path/plan with `scripts/validate_utg.py --utg <utg.json> --click-paths <click_paths.json> --page-json <page.json> --project-root <source>`. Run `node scripts/capture_from_page_json.ts --page-json <page.json> --output-workspace <capture-workspace> --dry-run` first; this validates without touching a device. If capture was requested, run the same command without `--dry-run` and apply all existing device boundaries below. Do not reinterpret `capture=false` nodes as capture tasks or regenerate the plan to force them eligible. The capture plan remains read-only; runtime outputs go to its selected capture workspace.

## Workflow

1. Classify the source stack from its manifests, build files, route registries, and navigation dependencies.
2. Read [references/extraction-guide.md](references/extraction-guide.md) for the detected stack. Locate entry points, page declarations, navigation calls, back transitions, overlays, modes, deep links, and state guards.
3. Read [references/facts-contract.md](references/facts-contract.md), then write `<output_workspace>/utg-facts.json`. Every emitted node and edge must cite an existing project-relative `file:line`. Every capture-eligible node needs at least one source-grounded `expected` arrival rule. Record `graph.version_name` and `graph.build_variant` when the source makes them deterministic. Put uncertain or unresolved findings in the top-level `unresolved` array instead of turning them into graph facts.
4. Build the final artifacts with the deterministic generator. This writes `utg.json`, `click_paths.json`, and `page.json` atomically from the same normalized facts:

   ```bash
   python scripts/build_utg.py \
     --facts <output_workspace>/utg-facts.json \
     --project-root <source_project_dir> \
     --workspace <output_workspace>
   ```

   Use `--force` only when the user requested regeneration/repair or the files belong to the current incomplete run. The build also renders the self-contained `utg.html` interactive visualization; a visualization failure is non-blocking.
5. Validate the graph, paths, and page plan independently:

   ```bash
   python scripts/validate_utg.py \
     --utg <output_workspace>/utg.json \
     --click-paths <output_workspace>/click_paths.json \
     --page-json <output_workspace>/page.json \
     --project-root <source_project_dir>
   ```

6. Fix facts, not generated JSON. Rebuild and revalidate until valid or until remaining ambiguity requires user/runtime evidence.
7. When runtime capture is requested, verify `node --version`, `adb devices`, that the app is installed, and that the device is unlocked. Compare the installed package version with `page.json.source.version_name`; the script stops on a mismatch. Then run:

   ```bash
   node scripts/capture_from_page_json.ts \
     --page-json <output_workspace>/page.json \
     --output-workspace <capture_workspace> \
     [--device <device_serial>] \
     [--adb-path <adb>] \
     [--satisfied-state content,login] \
     [--max-scrolls 4]
   ```

   The zero-dependency TypeScript script validates the plan and its UTG/path pair, force-stops and launches the package for each selected page, then replays supported steps using only `adb shell`: `launch/default` (no-op after launch), `tap/click/open/navigate/select`, `long-press`, `back`, `home`, `swipe`, and URI deep links. It parses the UIAutomator hierarchy, promotes a semantic match to its clickable ancestor, deduplicates matches that lead to the same target, and scrolls to search for off-screen targets. Prefer an explicit `args.selector`; `nl_hint` is documentation and is never executed as a selector. A normalized coordinate requires both source evidence and the explicit `--allow-coordinate-fallback` flag.
8. Inspect `<capture_workspace>/capture-report.json`. A page counts as captured only when deterministic replay completed, its `expected` arrival rules passed, and its `screenshot.png`, `view.xml`, and `meta.json` were atomically promoted. Pages whose state requirements were not asserted are `blocked`, not captured. Record failed and blocked pages as manual follow-up work.
9. The runtime phase writes `<capture_workspace>/pages.json` directly in `page.json` order and includes only successful captures. `page.json` remains the pre-capture plan; `pages.json` is the post-capture conversion index.

Use `--dry-run` on `capture_from_page_json.ts` to validate and print selected nodes plus their required states without touching a device. Use `--only nodeA,nodeB` only for an explicitly scoped capture or retry; it must be a subset of `capture=true` nodes. Use `--satisfied-state` only for conditions verified in the current device/app state. Use `--allow-partial` only when the caller wants a zero exit code despite failed or blocked pages; their status remains visible in `capture-report.json`.

Runtime capture does not authorize modifying application source, rebuilding or reinstalling the APK, clearing app data, changing locale, changing display size/density, granting permissions, or changing device roles/settings. Stop and ask before any such expansion. If the user authorizes a temporary device mutation, record the original value first and restore it in a `finally` path; never leave a device override behind silently.

## Evidence rules

- A source fact needs a real project-relative `file:line`; the scripts reject missing files and out-of-range lines.
- Prefer navigation call sites for edge `trigger`, not only route declarations.
- Use a numeric confidence in `[0, 1]`. The builder accepts `high`, `medium`, and `low` only as a compatibility input and records their normalization.
- Use `guard` for reachability preconditions. Do not claim a guarded page is fresh-install reachable without evidence.
- Use `args.label_source="nl_hint"` only when literal UI text/content description is unavailable, and include `args.nl_hint` plus evidence.
- Never invent reverse/back edges merely to make the graph connected. Emit them only when source behavior supports them.
- Keep external destinations out of the graph unless the source project owns the destination UI. Record them in node/widget metadata or `unresolved`.

## Deterministic invariants

The bundled scripts own all final-format mechanics:

- canonical node/edge defaults, numeric confidence, and parallel-edge keys;
- referential integrity and root validation;
- in-app paths from the declared root that minimize guard requirements before hop count;
- deep-link fallback only for nodes not reachable through normal in-app edges;
- `depth`, `clicks`, `labels`, `kind`, `path_text`, and `unreachable`;
- stable capture ordering, collision-safe capture keys, per-node capture eligibility, and exact copied navigation steps in `page.json`;
- atomic writes and a machine-readable `generation-report.json`.

Do not hand-edit these derived fields.

## Required outputs

The completed workspace contains:

- `utg-facts.json` — AI-authored source facts and unresolved findings.
- `utg.json` — normalized node-link directed multigraph.
- `click_paths.json` — deterministic paths derived from that exact graph.
- `page.json` — deterministic, schema-checked runtime capture plan derived from that exact graph/path pair. It includes every UTG node, marking unreachable/container nodes with `capture=false` and a reason.
- `generation-report.json` — counts, normalizations, warnings, and unresolved items.
- `utg.html` — self-contained interactive visualization rendered by `build_utg.py`; before runtime capture, screenshot thumbnails are empty.

The schemas are [references/utg-schema.json](references/utg-schema.json), [references/click-paths-schema.json](references/click-paths-schema.json), and [references/page-schema.json](references/page-schema.json).

When runtime capture runs, it additionally produces:

- `<capture_workspace>/<capture_key>/screenshot.png`;
- `<capture_workspace>/<capture_key>/view.xml`;
- `<capture_workspace>/<capture_key>/meta.json`;
- `<capture_workspace>/pages.json` — verified captured pages in downstream conversion order;
- `<capture_workspace>/capture-report.json` — per-planned-node captured/failed/skipped status and exact artifact paths.

## Report

Report the node count by kind, edge count by mechanism, reachable/unreachable counts, `page.json` capture-planned/skipped counts, unresolved findings, validation result, provenance method (`ai-source-analysis`), and absolute output paths. Clearly state that source-derived reachability is not runtime confirmation.

If runtime capture ran, also report selected/captured/failed counts, screenshot and DOM root paths, `capture-report.json`, `pages.json`, and every failed replay that needs manual setup or a better source selector. A valid source phase with a partial runtime phase is not a total failure: preserve the valid graph and report capture limitations precisely.
