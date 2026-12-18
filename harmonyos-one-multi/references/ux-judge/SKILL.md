---
name: ux-judge
description: >-
  Use when the user asks to judge UI/UX evidence, run Harmony multi-form UX health checks, rejudge existing captures, or audit visual issues from screenshots and layout trees. This skill is a minimal standalone migration of the current multi-form test judge: input is an existing case directory or run directory; output is judgments, result summaries, and optional run-level aggregation.
---

# UX Judge Skill

This skill performs multimodal UI/UX judgment. It does not operate devices and does not generate test cases. Device execution and evidence collection remain the caller's responsibility.

## Interface

The judge consumes explicit evidence packages:

```text
case.json
captures.json
config.yaml
```

and writes:

```text
judgments/{itemId}.json
result.json
03-ux-health-report.json
```

## Input contract

### Single case layout

Use `--case-dir` for one evidence package. The directory name is not required to be `case`, and it does not need to be inside a run directory.

```text
<case_dir>/
├─ case.json          # Required. Explicit evidence schema and role bindings.
├─ captures.json      # Required. Non-empty JSON array of capture records.
├─ config.yaml        # Optional when --config is provided.
├─ screenshot.png     # Referenced by captures.json, relative to <case_dir>.
└─ layout.json        # Referenced by captures.json, relative to <case_dir>.
```

The judge writes these files back into the same case directory:

```text
<case_dir>/judgments/<itemId>.json
<case_dir>/result.json
```

### Batch run layout

Use `--run-dir` to judge multiple cases. This mode requires the exact structure below:

```text
<run_dir>/
├─ config.yaml                    # Optional; see configuration lookup order.
└─ cases/
   ├─ case-a/
   │  ├─ case.json                # Required for each case.
   │  ├─ captures.json            # Required for each case.
   │  ├─ screenshot.png
   │  └─ layout.json
   └─ case-b/
      ├─ case.json
      ├─ captures.json
      ├─ screenshot.png
      └─ layout.json
```

Every direct child of `cases/` that contains `captures.json` is judged. A case without `captures.json` is ignored. The run report is written to:

```text
<run_dir>/03-ux-health-report.json
```

When a single case is judged with `--case-dir`, the run report is refreshed only when that case is laid out as `<run_dir>/cases/<case_dir>`.

### captures.json schema

`captures.json` must contain a JSON array. An empty array is treated as `no_evidence` and the case is blocked without calling the model.

Each capture record has the following shape:

```json
[
  {
    "capture_id": "page_top",
    "name": "initial",
    "form": "portrait",
    "purpose": "Initial page state before interaction",
    "screenshot": "screenshots/initial.png",
    "layout_tree": "layout-trees/initial.json",
    "device_state": {
      "display_width": 1000,
      "display_height": 2000,
      "orientation": "portrait",
      "density": 480,
      "rotation": "0"
    }
  }
]
```

Field contract:

| Field | Required | Type | Meaning |
|---|---|---|---|
| `screenshot` | Required for a useful judgment | string | Image path relative to the case directory. Captures without this field cannot be sent to the model. |
| `layout_tree` | Recommended | string | Layout-tree path relative to the case directory. Used by layout-sensitive checks and deterministic skip rules. |
| `capture_id` | Required | string | Unique ID declared by case.json.capturePoints. |
| `name` | Optional | string | Display label only; does not select evidence. |
| `form` | Optional | string | Declared device form, such as `portrait`, `landscape`, or a form label. Values containing `land`/`port` are checked against measured orientation. |
| `purpose` | Optional | string | Added to the prompt as semantic context for the image. |
| `device_state` | Recommended | object | Measured device state. Missing fields reduce precision and disable some safeguards. |
| `device_state.display_width` | Recommended | number | Display width in px. |
| `device_state.display_height` | Recommended | number | Display height in px. |
| `device_state.orientation` | Recommended | string | `portrait` or `landscape`. Used to detect declared-versus-measured form mismatch. |
| `device_state.density` | Optional | number | Device density **in dpi** (e.g. `460` — the value measured and injected by the capture runtime's `device_state()`; do NOT copy the probe registry's `signature.density`, which is a scale factor such as `2.875 = dpi/160`). Used to convert `vp` criteria to px; out-of-range values are rejected with an explicit degradation instead of being converted. |
| `device_state.rotation` | Optional | string or number | Used to select one layout tree per orientation for multi-orientation judgments. |
| `foreground_package` | Optional | string | Foreground app package at capture time. Compared with `case.json.app_package` when both exist. |

### Explicit evidence references (required)

Before generating case.json and operation scripts, read each selected rule's `evidenceRequirements` in `assets/hypium/ux_judge_prompts.json`. Plan capture points and bind the rule's evidence roles to unique capture IDs. Follow [the explicit evidence contract](references/explicit-evidence.md), its [schema](references/evidence.schema.json), and [example](references/explicit-evidence-example.json). In this mode screenshots are selected exclusively by IDs, never by filenames or tags. Run `--case-dir <case_dir> --check-input` before judgment; no model configuration is needed for this check. The existing output contract remains unchanged.

### case.json schema

`case.json` is required. Use `evidence_schema: "ux-judge.evidence/v1"`, declare `capturePoints`, and provide each detection item as an object with `itemId` and `evidence` role bindings. There is no default all-rules fallback and no filename/tag-based selection.

See [the complete example](references/explicit-evidence-example.json) and [JSON schema](references/evidence.schema.json).

Library items use their declared `evidenceRequirements`. Custom inline items may define `name`, `checkpoints`, `expected`, and `prompt`, and bind the `observations` role. Optional context fields remain supported: `caseId`, `title`, `pageName`, `app_package`, `category`, and `baseline_image` (a path or an orientation-to-path object).

Legacy packages must use the `legacy-filename-tag-evidence-selection` tag or be migrated to explicit references. The output contract is unchanged.

### Configuration lookup order

`--config` is optional, but model configuration is mandatory. The lookup order is:

1. Explicit `--config`
2. `<run_dir>/config.yaml` (legacy runs ship their own copy; not written for new runs)
3. `<case_dir>/config.yaml`
4. `<case_dir>/../config.yaml`
5. `<run_dir>/config.yaml` when `<case_dir>` is directly under `cases/`
6. `config.yaml` at the skill root — the single source of truth (create it with `cp config.example.yaml config.yaml` and fill real values; placeholder values are rejected)

The selected file must use one of two key forms (v2.2.10, mutually exclusive — both present is an ambiguity error, neither is a missing-key error):

```yaml
# Form 1 — standalone inline (self-provided key, stored explicitly):
execute_model:
  name: "model-name"
  base_url: "https://example.com/v1"
  api_key: "real-api-key"

# Form 2 — harmonybot platform pointer (key never stored on disk; the
# assembler wrapper injects it into this environment variable per run):
execute_model:
  name: "model-name"
  base_url: "https://example.com/v1"
  api_key_env: "HARMONYBOT_UX_JUDGE_KEY"
```

`--check-config` validates both forms' legality without resolving the pointer's env (resolvability belongs to the assembler's `--resolve-check`). Direct judgment on a pointer-form config without the env set exits with a clean error pointing to the wrapped command (`assemble_judge_config.py --exec-with-key -- ...`).

## Commands

Check model configuration:

```bash
cp config.example.yaml config.yaml   # 一次性：复制出厂模板并填 name/base_url/api_key
python assets/hypium/llm_judge.py --check-config   # 之后无需 --config，就近读 skill 根 config.yaml
```

Judge one case:

```bash
python assets/hypium/llm_judge.py --case-dir <case_dir> --config <config.yaml>
```

Judge all cases in a run:

```bash
python assets/hypium/llm_judge.py --run-dir <run_dir> --config <config.yaml>
```

Refresh the run-level report without new model calls:

```bash
python assets/hypium/llm_judge.py --run-dir <run_dir> --refresh-only
```

`--refresh-only` only aggregates existing `result.json` files and does not read model configuration. The report model name is inferred from existing judgments and falls back to `unknown` when no judgment exists.

## Statistics semantics

`passed` counts only real `pass` verdicts. `skipped` counts inapplicable checks separately, and `skipped_items` is excluded from the run-level `pass_rate` denominator. Case-level `success` remains the gate semantics: every effective verdict is `pass` or `skip`, and no judgment is interrupted.

## Rule artifacts

assets/agent_ux_health.md is the source-of-truth UX health standard.

assets/hypium/ux_judge_prompts.json holds rule metadata, evidence requirements and prompt_file references. Each referenced Markdown file under assets/hypium/prompts/ contains the rule prompt sent to the model. Paths resolve relative to the selected JSON file. Updating agent_ux_health.md alone does not change judgment behavior; synchronize the referenced runtime prompt. See [prompt maintenance](references/prompt-maintenance.md).

The global system prompt is assets/hypium/prompts/system.md. llm_judge.py loads its text verbatim as SYSTEM_PROMPT and adds rule text, device information and evidence at request time. Keep global rules in system.md and per-rule criteria in the corresponding UX-H-xx.md; do not duplicate prompt bodies in Python or JSON.

## Regression test

Run after moving or editing the judge:

```bash
python assets/hypium/test_llm_judge_parse.py
python -X utf8 tests/test_minimal_migration.py
```


## Public output contract

The authoritative single-case output is `<case_dir>/result.json`, validated against
[references/result.schema.json](references/result.schema.json). Consumers must check
`schema_version = "ux-judge.result/v1"` before reading it. Unknown versions must fail
explicitly; do not guess field meanings. Additive fields are compatible. Breaking
field or meaning changes require a new version and an updated schema here.

- `case_id`: `case.json.caseId`, falling back to the evidence directory name.
- `judgment_status`: `completed` means judgment finished (it may find defects),
  `blocked` means evidence/environment prevented judgment, `interrupted` means a
  model/tool call failed. It is independent of app execution status.
- `results`: per-check `item_id`, `verdict`, `reason`, plus available `issues`,
  `checks`, model and evidence details. `interrupted=true` is infrastructure failure,
  never an app defect. `pass`, `fail`, `skip`, `blocked` retain their distinct meanings.
- `passed` counts only pass; `failed` excludes interrupted calls; `skipped` does not
  mean a passed check. `success` allows pass/skip and rejects interruption.
- `tokens` contains this invocation's prompt/completion/total usage. Cached judgments
  may have historical item usage; use summary usage for this invocation's cost.
- `exec_result`, when present, preserves the caller's execution result. The caller
  must archive its own execution evidence before invoking judgment.

A calling Agent reads this Skill's input contract and command instructions, prepares
inputs, then consumes this public output. Callers must not duplicate internal prompt,
preprocessing or command construction logic. Run-level reports and HTML are presentation
artifacts, not substitutes for this single-case interchange contract. Preserve the raw
result when mapping it into a caller-specific report. This contract does not perform
AI comparison against hidden ground-truth issues; evaluation review remains external.

### Evidence validation and partial rejudgment

Before any model request, the judge validates that each selected item matches captures and that its screenshot and any declared layout files exist. A mismatch raises an input error with the item ID, requested tags and available names/tags; it is not a UX skip. Producers should explicitly write semantic `tag` values (for example `initial`, `after_swipe`, `scroll_1`).

`--items` limits which items are judged. The output summary also retains other existing judgments whose files are no older than captures.json, in case detection order. Stale evidence results are excluded. Token usage for partial rejudgment accumulates the existing current-evidence summary usage plus new calls; existing execution evidence is retained.

## Shared LLM request concurrency

`--concurrency N` (default 8, minimum 1) is the total number of simultaneous LLM requests within one invocation, shared across cases and detection items, including retries and rejudgments. It is not multiplied by the number of cases. Each case retains its own results, timing and token usage. Resume and deterministic skips do not consume request slots. Separate CLI processes do not share this limit.

```text
# All ready cases, with a shared request limit
python assets/hypium/llm_judge.py --run-dir <run> --concurrency 8
# Only the captured cases in the current page group
python assets/hypium/llm_judge.py --run-dir <run> --cases CASE-A CASE-B CASE-C --concurrency 8
```

`--cases` takes exact directory names under `<run>/cases/`, not item IDs. Duplicate or missing selections are rejected. A malformed case is reported without cancelling other cases; the command exits nonzero after processing the remaining cases. Each case writes its own result as soon as it completes; the coordinator refreshes the run report once after all selected cases finish. `--no-refresh` skips this final aggregation. Results within a case remain in detectionItems order. The run report still aggregates all existing results in the run, not just the selected group.

For caller-side result conversion and lightweight review, wait for this command, then process each selected case's native output with the caller's importer before visiting the next page. Do not run the single-case `--judge-command` wrapper against the entire run, since it only imports its own case.
