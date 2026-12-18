# Final acceptance ledger contract

`final-acceptance.json` records application-wide test results already produced by the caller. It does not schedule regression and does not decide that migration is complete.

## Required shape

```json
{
  "reportShardVersion": "1.2.0",
  "kind": "final-acceptance",
  "status": "pending | passed | failed",
  "tests": [
    {
      "ref": "acceptance.create-note-from-launcher",
      "name": "从启动页进入首页并完成新增笔记",
      "status": "passed | failed",
      "evidence": [".migration/evidence/managed/test-harmony-all-<fingerprint>.json"]
    }
  ],
  "blockers": [],
  "notes": []
}
```

Only these fields are allowed by `schemas/final-acceptance.schema.json`. `blockers` and `notes` are concise strings; do not add run IDs, commit hashes, nested blocker objects, or legacy aliases.

## Inputs from the caller

The caller supplies:

- the managed receipt from the application-wide suite it chose to run;
- the exact stable refs actually asserted by that suite;
- the structured execution totals and target device;
- any failed scenarios or external blockers;
- concise notes supported by observation.

Do not add every report ref to make coverage appear complete. A receipt may support only refs in its actual `scope.coveredRefs`.

## Recording rules

- Each test has a stable, unique, non-empty `ref` and a user-readable `name`.
- A `passed` test has at least one fresh managed receipt whose `scope.coveredRefs` contains that exact ref.
- The structured result must report a non-zero execution count and zero failures, errors, and ignored cases.
- The receipt must match current HarmonyOS source, facts and target device, and every archived artifact must pass size and SHA-256 checks.
- `status: passed` is invalid when tests are empty, any test failed, evidence is stale or damaged, coverage is absent, or blockers remain.
- When evidence is missing or invalid, record `pending` or `failed` according to observed results and return the gap; never synthesize a pass.

After writing, run `droid2hmos report validate <android-project>` and return its result unchanged. The caller, not this Skill, decides workflow state, runs any additional regression, invokes completion gates, and renders or delivers the final report.
