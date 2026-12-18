# Android source provenance

Use this contract whenever a report item becomes `implemented` or `verified`. Provenance binds a claim to current Android source; it does not prove runtime behavior and does not by itself prove that source was read before target code was written.

## Required inputs

For each report ref collect:

- the Android project root and exact report ref;
- every Android source file that informed the behavior, including manifests, Kotlin/Java, XML and relevant resources;
- the real HarmonyOS implementation files;
- the current Task and epoch identifiers when the caller has them;
- the current Task source closure, when available.

A prose summary, fact label, earlier report, or generated plan can help locate source but cannot replace current files.

## Safe update

Use the CLI so it verifies source membership and computes hashes:

```text
droid2hmos report update <android-project> \
  --ref <report-ref> \
  --status implemented \
  --harmony-file <harmony-file> \
  --android-source <android-file> \
  [--android-source <android-file>...]
```

`--android-source` records whole-file provenance. Prefer whole files when a symbol cannot be located deterministically. If the active host provides a schema-aware way to record precise ranges, every range must include `symbol`, `startLine`, and `endLine` and must satisfy `migration-report-item.schema.json`; do not bypass the safe update path with an ad hoc report edit.

## Source-closure reconciliation

When a current Task/epoch source closure exists:

1. compare its members with the Android files actually read for the behavior;
2. include every behavior-relevant member in `--android-source`;
3. treat a newly discovered relevant file as a closure/epoch issue for the caller to resolve;
4. do not silently add an unrelated file merely to satisfy a count;
5. do not mark the item `implemented` or `verified` while a relevant closure member is missing from provenance.

`report validate` generates `.migration/audit/android-source-manifest.json` and checks managed file membership and hashes. When a Task Plan is available it also reconciles report provenance with the plan's source closure.

## Evidence levels

- `declared-hash-validated`: the declared file is in the managed Android project and its SHA-256 matches the current file. This is the normal CLI guarantee.
- `observed-order-audited`: available only when a trusted host/runner supplies ordered Read/Write events for the same session and epoch and D1 passes.
- `enforced-prewrite`: not provided by the current CLI; ordinary writes are not intercepted before they occur.

Project-created `.migration/audit/source-events.jsonl` is not a trusted event source and must not upgrade the evidence level.

## D1 and D2 audits

D1 writes `.migration/audit/source-order-audit.json`:

- `passed`: trusted events show declared Android reads before the first target write in the same session/epoch;
- `red-flag`: reads are missing, late, concurrent in an invalid action group, malformed, or inconsistent; report validation fails;
- `unavailable`: no trusted event source exists; hash evidence remains usable, but read-before-write must not be claimed.

D2 writes `.migration/audit/literal-drift-audit.json`. It deterministically samples up to five implemented/verified refs and compares selected strings, colors, values and simple conditions. D2 warnings require source and behavior review; they are not automatic failures because i18n, resource renaming, unit conversion, theming, and equivalent refactors can be valid.

## Existing reports

`report init` upgrades supported older reports by adding empty `sourceProvenance` arrays without fabricating history. Existing `implemented` or `verified` claims remain invalid until current Android sources are declared and validation passes.

Return provenance or closure gaps to the caller as `unresolved`. This Skill does not create a checkpoint or invoke completion after provenance validation.
