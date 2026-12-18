---
name: d2h-spec-develop
description: Implement fixed versioned incremental Specs in from-plan mode, or use the original ordered page-ledger flow in legacy-page mode. Implement ordered Android-to-HarmonyOS page tasks from pages.json, batch_report.json, and page-scoped spec.md files. Use during page development when a dedicated page-worker must complete one page through ArkTS implementation, managed build, Python Hypium tests, scoped commits, migration-report evidence, and in-place ledger updates before the next page starts.
---

# Spec implementation modes

- `from-plan`: a v2 plan, fixed spec_ids/batch and detailed generated Specs are supplied. Follow [fixed implementation](references/worker-workflow.md) and public `d2h workflow contract dispatch`. Return scoped code, evidence and requests; do not select tasks, load other Skills, write execution/report ledgers or claim acceptance. Do not execute the legacy workflow below.
- `legacy-page`: the original v1 pages.json and tasks[] ledger flow below. Preserve its serial page worker, implementation, actual evidence and ledger requirements.

A supplied incremental v2 plan selects from-plan. Invalid/missing version bindings return needs-input, never silently fall back to legacy or mix ledger schemas.

## Original page workflow (legacy-page only)

# Page development loop

Implement and verify one ordered page task at a time. The parent agent selects and reviews the task; a dedicated page-worker owns exactly one page's complete loop.

## Inputs and boundaries

- Use `.migration/page-specs/pages.json` as the immutable page order and `batch_report.json` as the mutable execution ledger.
- Use the selected page package's `spec.md` as the authority for page scope, behavior, acceptance sequences, Android evidence, and expected HarmonyOS files.
- Read `.migration/utg/page.json` when the Spec references a UTG node or the arrival path needs clarification. Read cited Android source before implementing behavior.
- Do not require or generate `ui-design.md`, copied screenshots, copied `view.xml`, or any other page-package artifact. Each `page_NNNN_<name>-<id>/` directory continues to contain only `spec.md`.
- Do not regenerate `pages.json`, page Specs, or `batch_report.json` during ordinary development. Correct an owning artifact only when current source proves it wrong, record the reason, and preserve execution history.
- Use `droid2hmos` managed build and test entry points. Do not use task-planning commands or static scripts to choose or execute page work.
- Preserve unrelated user changes. Never reset, discard, or include them in a page commit.

## Parent-agent mode

1. Read `pages.json` and `batch_report.json`; use AI judgment to verify their task IDs, order, links, counts, and current states agree.
2. Select the earliest ordered page whose development/build/validation states are not `implemented/passed/passed` and whose declared dependencies are satisfied.
3. Resolve the page package, Android root, HarmonyOS root, repository root, current `HEAD`, Git status, device target, and task evidence directory.
4. Dispatch exactly one page-worker with absolute paths, selected task ID, dispatch baseline, device target, and evidence directory. Do not run page-workers in parallel or give one worker multiple pages.
5. Wait for the worker to complete the selected page. If it is incomplete or fails review, send the same page back for repair; do not select another page.
6. Independently verify the resulting implementation, current managed build/test evidence, migration report, commits, batch ledger, and Git status.
7. Only after the selected task is genuinely `implemented/passed/passed` may the parent select the next task.
8. Only when the user explicitly requests it, enumerate every Python Hypium test list and run one managed batch regression. Append the batch evidence to `batch_report.json` and the migration report.

Use this worker prompt contract:

```text
Use $d2h-spec-develop in page-worker mode. Complete exactly <TASK_ID>.
Migration root: <absolute path>
Page package: <absolute path>
Android root: <absolute path>
HarmonyOS root: <absolute path>
Repository root: <absolute path>
Dispatch baseline: <HEAD and recorded Git status>
Device target: <target>
Evidence directory: <absolute task/run directory>

Own the complete page loop: read spec.md, UTG evidence and cited Android source;
implement the page; run managed build; load $d2h-hypium-forge and execute the
page tests through the managed Python runner; update the migration report;
create scoped commits; and update batch_report.json in place. Do not start another page.
```

If independent page-worker execution is unavailable, return that the required mode cannot run. Do not silently implement multiple pages in the parent agent.

## Page-worker mode

### 1. Claim and understand the page

- Confirm the task is the earliest incomplete eligible row and no other task is `in_progress`.
- Compare the checkout with the dispatch baseline. Preserve and avoid unrelated dirty files; if ownership conflicts with a build-affecting file, return the exact conflict instead of overwriting it.
- Mark only the selected task `in_progress` in the working copy of `batch_report.json`.
- Read the complete `spec.md`, the referenced `.migration/utg/page.json` node, every cited Fact, and every cited Android source file. Follow handlers, state transitions, repositories, navigation, persistence, error paths, and platform side effects far enough to establish the observable result.
- Inspect the HarmonyOS architecture, routes, resources, shared components, tests, and current implementation. Load `arkts-mvvm-architecture` before planning or writing ArkTS.
- Build a private checklist mapping every `F-xxx` to reachable code, a stable semantic locator, an executed test assertion, and an observable result. Do not create another planning file.
- Resume valid existing work for this same task instead of duplicating it.

### 2. Implement

- Implement all page-scoped UI, navigation, overlays, state transitions, persistence/data effects, error paths, resources, and required shared integration.
- Use the Android source and observable behavior for functional truth. Use HarmonyOS-native architecture and components for the target implementation.
- Give tested interactive elements stable, unique semantic locators. Do not add controls solely to make testing easier.
- Load the applicable domain Skill for identity, i18n, drawable conversion, icon sizing, or third-party substitution when the page touches that domain. Before implementing platform capabilities or uncertain HarmonyOS APIs (`@kit.*` Kit imports or `@ohos.*` modules), and when build or test failures point to API signatures or behavior, load `d2h-cloud-knowledge`: check `.migration/knowledge/kb_cache.json` first, query only on cache miss, and record conclusions with doc `title`/`uri` back into the cache, the page spec evidence, and the migration report.
- Keep shared changes limited to capabilities this page actually needs and record downstream consumers.
- Do not leave stubs, fixed success values, swallowed errors, unreachable pages, placeholder controls, or TODO implementations.

### 3. Managed build

- Run a fresh, non-interactive, bounded build through `droid2hmos build harmony <ANDROID_PROJECT>` using the resolved project configuration.
- Save the exact command, exit status, timestamps, relevant log, produced HAP path, and HAP SHA-256 in the task evidence directory.
- Treat compilation errors caused or exposed by the implementation as work to fix. Repeat edit/build until the managed build passes.
- An older HAP, static analysis result, direct Hvigor run, or previous log is not current build evidence.

### 4. Managed page tests

- Load `d2h-hypium-forge`. Add or update executable Python Hypium tests for every `F-xxx`, with paired `.py` and `.json` test-list assets and stable semantic locators.
- Cover navigation or overlay lifecycle, state changes, data effects, and error behavior required by the Spec. Assertions must prove the declared result, not merely that a page or button exists.
- Run only the current page's test lists (the `pageNNNN_*` lists owned by this task) through the managed entry point. Do not append regression lists from other pages.

  ```text
  droid2hmos test harmony <ANDROID_PROJECT> \
    --runner python --hypium-project <HARMONY_PROJECT>/.hypium_forge \
    --test-list <THIS_PAGE_LIST> --target <DEVICE> \
    --ref <ACTUALLY_ASSERTED_REF>...
  ```

- Save the exact command, result, native report/log, device target, timestamps, hashes, and returned `managedEvidence` in the task evidence directory.
- A written-but-unexecuted test, screenshot-only check, coordinate-only replay, direct local runner, old log, or zero-test result is not a pass.
- Fix implementation or test defects and repeat managed build/test until both pass. Only a persistent external environment, signing, or device failure may become `blocked`, after bounded retries with diagnostics recorded.

### 5. Report and commit

- Load `maintaining-migration-report` while evidence is fresh. Record real HarmonyOS files, Android source provenance, current managed evidence, differences, and source-proven discoveries; run report validation.
- Inspect Git status and diff. Stage only the selected page's implementation, resources, tests, necessary shared files, and a source-proven correction to this page's `spec.md` when required. Do not include unrelated changes.
- Create a scoped implementation commit only after the managed build and page tests pass. Record its commit ID.
- If build-affecting page changes remain after the commit, correct the commit and rerun build/test so the evidence proves the committed tree.
- Update the selected `tasks[]` object in `batch_report.json`: states, evidence, files, implementation commit, differences, timestamp, blockers, and append-only history. Recalculate `summary` using the classification in `d2h-spec-generate` and update the report timestamp. Do not rerun `build_batch_report.py`.
- Set `development/build/validation` to `implemented/passed/passed` only with current evidence. Check task/summary consistency and preserve all prior history; store batch regression evidence and review in `regression`.
- Commit the ledger and immutable task evidence separately from the implementation commit. Do not create a self-referential commit field.

## Parent verification

Before accepting the worker result, independently confirm:

- every `F-xxx` has reachable implementation, a stable locator, and an actually executed assertion;
- the page is reachable from the real app entry without a test-only route or replacement control;
- build logs, HAP hash, test reports, managed evidence, and migration-report refs correspond to the implementation commit;
- `batch_report.json` is valid JSON, its summary matches `tasks[]`, and the selected task is `implemented/passed/passed`;
- both scoped commits exist and no uncommitted change owned by the page remains;
- user changes and other pages were not reset or included;
- no implementation defect was reclassified as a platform difference or external blocker.

Review failure returns the same task for repair. The worker never selects or starts the next task.

## Batch regression

Run the batch regression only when the user explicitly requests it. During ordinary page development, run only the current page's test lists (see Step 4). The parent agent's final delivery gate in `agents/d2h.md` remains responsible for application-wide acceptance.

When a batch regression is requested:

1. Enumerate every current Python Hypium test list explicitly; the Python runner does not use `--all`.
2. Run one managed command with all required `--test-list` values on the qualified device, using only refs actually asserted by the batch.
3. Require non-zero execution with no failures, errors, or ignored tests.
4. Append the managed batch evidence and timestamp to `batch_report.json`, then update and validate the migration report.
5. Treat this managed Python batch as the primary application-wide regression for the page-spec workflow. Run ArkTS `--all` only as supplemental coverage when the project maintains relevant ArkTS ohosTest assets; it is not a fixed completion gate for this workflow.

## Worker result
Return the task ID and page, final states, implementation and test files, managed build command/HAP/evidence, managed test command/evidence, implementation and ledger commit IDs, unrelated Git changes left untouched, and any genuine blocker or unresolved item.
