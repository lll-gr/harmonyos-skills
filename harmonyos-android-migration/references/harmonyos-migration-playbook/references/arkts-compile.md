# ArkTS compilation diagnosis

Use the compiler error and the smallest failing construct. These are migration patterns, not permission to mechanically rewrite unrelated code.

| Error/pattern | Check | Typical repair |
|---|---|---|
| `arkts-no-any-unknown` | untyped catch/callback value | introduce an explicit supported type and narrow safely |
| `arkts-no-untyped-obj-literals` | object literal crosses a typed boundary | define a class/interface and construct the declared value |
| `arkts-no-obj-literals-as-types` | inline object type | introduce a named type |
| `arkts-no-indexed-signatures` | string-key object access | use `Map` or a typed wrapper API |
| `arkts-no-structural-typing` | shape-compatible literal assigned to class | use the class constructor |
| `arkts-no-destruct-params` | destructured callback parameter | accept one typed parameter, then read fields |
| `arkts-no-misplaced-imports` | import emitted below declarations | move imports to the file header |
| implicit return failure | branch result cannot be inferred | declare a concrete return type |

Also check compiler/SDK support before applying these previously observed repairs:

- Enum strings usually need an explicit parser rather than a blind cast.
- Unsupported Unicode escape syntax can be replaced with a supported literal or four-digit escape.
- A `Button` label constructor and child content must follow the active ArkUI API signature.
- Complex inline component callbacks may need a data-driven component API.
- Expressions rejected inside `build()` can move to a typed helper method.

Verification: rerun the exact ArkTS compile command and a focused test for behavior affected by the rewrite. A different compiler error is not success.
