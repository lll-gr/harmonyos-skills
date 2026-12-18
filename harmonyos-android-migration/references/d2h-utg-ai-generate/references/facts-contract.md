# `utg-facts.json` contract

The facts file is the only AI-authored data input. It describes source evidence; it is not the final UTG format.

```json
{
  "schema_version": "d2h-utg-facts/v1",
  "graph": {
    "app": "Example",
    "package": "com.example.app",
    "architecture": "jetpack-compose/navigation-compose",
    "root": "MainActivity",
    "start_destination": "home",
    "version_name": "1.4.2",
    "build_variant": "debug"
  },
  "nodes": [
    {
      "id": "MainActivity",
      "kind": "activity",
      "label": "MainActivity (launcher)",
      "declared_at": "app/src/main/java/com/example/MainActivity.kt:20",
      "widgets": [],
      "expected": {"activity_any": ["com.example.app/.MainActivity"]},
      "required_state": [],
      "extra": {"launcher": true},
      "confidence": 1.0
    }
  ],
  "edges": [
    {
      "source": "MainActivity",
      "target": "home",
      "mechanism": "navhost-start",
      "trigger": "app/src/main/java/com/example/MainActivity.kt:45",
      "guard": null,
      "args": {
        "action": "default",
        "label": "Example",
        "label_source": "string"
      },
      "confidence": 0.98
    }
  ],
  "unresolved": [
    {
      "subject": "dynamic route from server config",
      "reason": "target value is not present in source",
      "evidence": "app/src/main/java/com/example/Router.kt:81"
    }
  ]
}
```

## Graph

Required fields are `app`, `architecture`, and `root`. `package` and `start_destination` may be empty only when the source ecosystem genuinely has no equivalent. Record `version_name` and `build_variant` when they are determinable from the analyzed source/build configuration; runtime replay refuses a non-empty version that differs from the installed package. Additional graph metadata is preserved.

## Nodes

Required:

- `id`: stable, unique code identity. Do not use display text as identity.
- `kind`: framework-independent semantic kind such as `activity`, `fragment`, `compose-route`, `voyager-screen`, `dialog`, `sheet`, `menu`, `mode`, `nav-graph`, `hybrid`, or `hybrid-page`.
- `label`: human-readable description.
- `declared_at`: project-relative `file:line` that declares or hosts the UI.

Optional fields default to `status="static-only"`, `provenance="ai-source-analysis"`, empty `widgets`, empty `expected`, empty `required_state`, and `extra=null`. Use an object for `extra` only when the node has extension metadata. A node intended for runtime capture must not leave `expected` empty. Supported arrival rules are string arrays: `text_any`, `text_all`, `content_desc_any`, `resource_id_any`, and `activity_any`. Derive them from source literals/resources or stable component identities, not guesses.

Use `required_state` only for a node-level state axis, such as `content`, `login`, `permission`, or `network`. Put edge-specific conditions on the edge guard.

## Edges

Required:

- `source`, `target`: existing node IDs.
- `mechanism`: navigation mechanism, not a prose summary.
- `trigger`: project-relative navigation call-site `file:line`.
- `confidence`: numeric `[0, 1]`.

`guard` is either `null` or an object containing non-empty `kind` and `text`. `args` may contain:

- `action`: `tap`, `back`, `default`, `launch`, `home`, `swipe`, or another concrete driver action.
- `label`: visible text or URI. It is a compatibility selector only when `selector` is absent.
- `label_source`: normally `string`, `content-description`, `system`, `code-name`, or `nl_hint`.
- `label_ambiguous`: boolean.
- `nl_hint`: source-grounded instruction for human interpretation. It is not executable.
- `selector`: deterministic ADB selector. It may contain `text`, `text_any`, `content_desc`, `content_desc_any`, `resource_id`, or `resource_id_any`. `normalized_point: [x, y]` uses 0–1 screen fractions and is an explicitly enabled last resort, never an inferred default.
- `direction`, `distance`, `duration_ms`, and `max_scrolls`: optional deterministic parameters for swipe/search behavior.
- route arguments or other mechanism-specific metadata.

The generator assigns parallel-edge `key` values. Do not supply them.

## Unresolved findings

Use `unresolved` when the source proves a boundary but not a safe graph fact: runtime/server routes, reflection, computed destinations, missing bundles, build-flavor-only pages, or ambiguous callback ownership. These entries remain in `generation-report.json` and never enter the graph silently.
