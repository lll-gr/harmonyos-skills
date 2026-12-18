# Protocol-level E2E

For mail or other network protocols, use a deterministic local server when external infrastructure makes results unstable.

Derive a version-1 protocol specification from Android source evidence. Every route must include non-empty `sourceEvidence` and the four scenarios `success`, `empty`, `business-failure`, and `boundary`; do not invent routes or payloads. Generate the server with:

```text
droid2hmos mock init <android-project> --spec <protocol-spec.json>
```

The generated `mock-server/scenarios.json` is the protocol fixture and `transcript.jsonl` is request evidence. Start the generated server through the managed service command shown in `mock-server/README.md`, then use `droid2hmos service status` and `droid2hmos service stop`; do not launch a detached Node process directly. Select scenarios with the `x-droid2hmos-scenario` header or `scenario` query parameter.

## Evidence layers

1. Protocol driver: real socket exchange and server transcript.
2. Application behavior: parsed data, persistence and error handling.
3. UI flow: real user action reaches the protocol path and renders the result.

Keep each layer's evidence separate. A direct protocol driver does not prove the UI path is connected.

For IMAP literals, preserve byte lengths and response framing exactly. Seed known messages and assert complete subjects/senders/content rather than only response success. A small host-side parser mimic can help isolate tokenizer differences, but the final assertion must run against the ArkTS implementation.

Restart behavior must be deterministic when launch parameters are consumed only during application creation; verify the process lifecycle rather than assuming a foreground launch recreates it.
