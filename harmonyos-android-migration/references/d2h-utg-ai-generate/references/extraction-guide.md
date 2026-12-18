# Source extraction guide

Read only the section matching the detected stack. Record source facts rather than framework tutorials.

## Android View / Fragment

Start with merged-source equivalents of the manifest, launcher activities, navigation XML, fragment transactions, explicit/implicit intents, menus/preferences, dialog construction, and callbacks that invoke navigation. Treat an implicit intent whose destination is outside the project as an external boundary, not an owned page.

## Jetpack Compose / Navigation-Compose

Locate `NavHost`, graph start destinations, `composable`/`navigation` declarations, route registries, `navigate`, `popBackStack`, deep links, modal state controlling dialogs/sheets, and callbacks passed across composables. Resolve route templates and arguments without substituting sample runtime values. A navigation graph container may be a `nav-graph` node when it is needed to preserve source topology, but click paths should still land on actual pages through its start edge.

## Voyager or other source routers

Locate screen objects/classes, navigator creation, `push`/`replace`/`pop`, tab navigators, nested routers, and modal navigators. Use the router's stable code identity as the node ID. Do not collapse distinct state variants unless the rendered UI and reachable actions are equivalent.

## uni-app / Vue

Start with `pages.json`, subpackages, tab bar entries, `uni.navigateTo`, `redirectTo`, `reLaunch`, `switchTab`, `navigateBack`, router wrappers, and conditional component branches. Normalize source-owned route paths consistently. Treat downloaded WGT bundles and server-provided decorated-page configs as unresolved boundaries unless those inputs are supplied.

## Overlays, modes, and state

Dialogs, sheets, menus, selection modes, PiP, and meaningful empty/populated variants must be nodes when they expose distinct user actions or coverage obligations, even when they are state-driven rather than router destinations. Omit only purely decorative/transient UI, and state that reason in `unresolved`. Pair open/dismiss transitions only when each direction is supported by source behavior. Record permissions, login, content, server configuration, hardware, build flavor, and time-window constraints as guards.

## Completeness pass

Before building, compare:

- declared routes versus nodes;
- navigation call targets versus nodes;
- nodes with no incoming edge other than legitimate roots/entry points;
- nodes with no outgoing edge where back/dismiss behavior should exist;
- ambiguous or computed targets versus `unresolved`;
- every fact's evidence against the current source tree.
