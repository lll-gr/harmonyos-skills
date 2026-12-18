# Lesson lifecycle

## Read before a task

Read `.migration/experience/lessons.md` when it exists. Select lessons by task type, symptom, subsystem and applicability. Do not load or repeat unrelated lessons.

## Record after validation and commit

The playbook returns a lesson candidate only after the root cause and fix are supported by current-project evidence. The caller decides whether validation and checkpoint requirements are satisfied and whether to persist or promote the candidate. Use this structure:

```markdown
## <short title>
- Task/commit: `<task>` / `<sha>`
- Evidence level: project-validated | reusable-pattern | platform-rule
- Applies when: <specific conditions and versions>
- Symptom: <observable failure>
- Root cause: <proven cause>
- Fix: <minimal effective change>
- Verification: <commands, tests, device evidence>
- Does not apply when: <known boundary>
```

Skip routine success, generic coding advice, speculative causes, duplicate lessons and details recoverable from the commit alone.

If the project tracks `.migration/experience/lessons.md`, the caller may persist an accepted candidate there. The migration workspace `<android-project>-migration/` lives outside the Android Git repository, so the lesson remains workspace-local run memory unless that workspace is versioned independently.

This reference does not inspect, create, or time checkpoints and never recommends broad staging merely to capture a lesson.

## Promote to the public playbook

`.migration/experience/lessons.md` is the source-project evidence log, not the cross-project knowledge base. After the caller confirms acceptance, review whether a lesson is non-obvious, reproducible, useful beyond one task, bounded by explicit applicability conditions, and backed by real verification evidence. Only then may its generalized form enter the relevant public Playbook reference as `project-validated`.

Public entries must contain:

- evidence level;
- symptom and proven root cause;
- applicable SDK/tool versions and conditions;
- recommended fix or workflow;
- repeatable verification;
- non-applicable cases;
- source project and commits.

Remove project-specific names and identifiers from the recommendation. Keep them only in source evidence. A public `project-validated` entry is discoverable by later projects but must be treated as a candidate solution there. After an independent project or environment reproduces it, upgrade it to `reusable-pattern` and add the new evidence. Upgrade to `platform-rule` only with active SDK/compiler evidence or a repeatable minimal reproduction.

Do not promote routine success, generic advice, speculation, or a workaround whose root cause is unknown. Promotion is a reviewed change to the plugin Playbook; migration agents must not silently mutate an installed or cached plugin copy.
