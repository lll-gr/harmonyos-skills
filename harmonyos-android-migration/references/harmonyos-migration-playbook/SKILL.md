---
name: harmonyos-migration-playbook
description: Diagnose Android-to-HarmonyOS migration failures, check whether verified lessons apply, and return the smallest scoped fix or recommendation for ArkTS compilation, HarmonyOS runtime, UI automation, protocol E2E, and Windows toolchains. Use during implementation, failure recovery, validation, or retrospectives; do not control checkpoints or outer workflow state.
---

# HarmonyOS migration playbook

Use verified experience to shorten diagnosis without replacing current-project evidence.

## Inputs and domain result

Accept the current symptom, in-scope files, SDK/tool versions, relevant logs or managed evidence, and any project lesson candidates. Do not infer success from an earlier project.

Return the same result shape whether called directly or from an orchestrator:

```json
{
  "status": "completed | partial | failed",
  "changedFiles": [],
  "sourceFiles": [],
  "evidence": [],
  "domainChecks": [],
  "unresolved": [],
  "verificationRequests": [],
  "suggestedRemediation": [],
  "details": {
    "validatedRootCause": null,
    "applicability": {},
    "lessonCandidates": []
  }
}
```

`status` describes diagnosis and any in-scope fix only. `validatedRootCause` requires current-project evidence. Put repository-level build, test, device, or review needs in `verificationRequests`; do not choose the caller's checkpoint or workflow transition.

## Required operating loop

1. Identify the current symptom and task boundary.
2. Read only the relevant reference below.
3. Check that the recorded applicability conditions match the current SDK, UI stack, runtime and code path.
4. Reproduce or inspect evidence before applying a fix. Historical experience is a hypothesis until confirmed in the current project.
5. If the request authorizes a change, apply the smallest in-scope fix; otherwise return the smallest concrete recommendation.
6. Perform only domain-local checks available within scope. Return repository-level verification as `verificationRequests` and a reusable `lessonCandidates` entry only when the root cause and fix are supported by current-project evidence.

## Reference routing

- ArkTS compiler errors or language restrictions: read [references/arkts-compile.md](references/arkts-compile.md).
- Socket, TLS, IME, asynchronous execution, component state or theme problems: read [references/harmony-runtime.md](references/harmony-runtime.md).
- Emulator interaction, screenshots, `dumpLayout`, input or scrolling failures: read [references/ui-automation.md](references/ui-automation.md).
- IMAP/SMTP or other protocol-level end-to-end verification: read [references/protocol-e2e.md](references/protocol-e2e.md).
- Windows, Gradle, SDK, proxy, encoding or background-service process hangs: read [references/windows-environment.md](references/windows-environment.md).
- DevEco CLI login callback refused (`localhost 拒绝了连接`) or auth gate retries: read [references/windows-environment.md](references/windows-environment.md).
- Recording or promoting migration experience: read [references/lesson-lifecycle.md](references/lesson-lifecycle.md).

## Evidence levels

- **Platform rule**: supported by the active SDK/compiler behavior or repeatable minimal reproduction.
- **Reusable pattern**: reproduced in more than one relevant project or independent environment.
- **Project-validated**: fully proven in one project and useful beyond that project. It may enter the public playbook immediately, but every new project must revalidate it before relying on it.
- **Candidate observation**: plausible but not yet proven; never use as a completion claim.

Prefer narrower classifications. Public does not mean universal: a project-validated lesson is visible for reuse but remains a hypothesis outside its source project. Record SDK/tool versions when behavior could change.

## Non-negotiable boundaries

- Android source and observable behavior remain authoritative.
- Do not bypass AppGraph, compilation, tests or device validation merely because an earlier project was slow or unreliable. Diagnose the current failure; any explicit degradation must preserve a visible coverage gap.
- Do not convert implementation defects into platform limitations or external blockers.
- Do not claim a lesson is verified from a report, comment, code existence or compile success alone when runtime behavior is relevant.
- Do not modify the public playbook from every task. First record the lesson in the current project; a reviewed, non-obvious and well-verified single-project lesson may be promoted as `project-validated` under `lesson-lifecycle.md` instead of waiting invisibly for another project.
- Do not stage or commit files, create a checkpoint, update the migration report, call `complete`, schedule full regression, or decide an outer workflow state. The caller owns those actions.

## Quick triage

```text
Compile failure       -> ArkTS error code and exact source construct
Native .so/NAPI issue -> wrong triplet, liblog/libandroid linkage, missing napi_module_register; route the disposal through d2h-native-library-build
Button does nothing   -> reachability, UI tree, callback log, async context
Socket failure        -> bind/connect/TLS stage and network logs
Login callback refused-> login process lifecycle (windows-environment.md)
Input corruption      -> focus, IME state, input command and current value
Visual mismatch       -> element-by-element layout/style/content comparison
Repeated task failure -> read project lessons, then verify applicability
```
