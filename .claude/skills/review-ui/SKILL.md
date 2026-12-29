---
name: review-ui
description: "Run UI/UX quality review -- layout, a11y, tokens, CSS, and live browser audit via the browser automation tool. Usage: /review-ui [layer]"
argument-hint: "[layer]"
user-invocable: true
---

Review the UI implementation of the frontend: layout, utility class order, CSS accessibility, design tokens, Lighthouse accessibility, and an optional live browser audit. `/review-feature` covers code patterns, and `/review-ux` covers the experience of the user.

**Target layer:** `$ARGUMENTS`

## Harness

This command runs on any agent harness. Read `.beast-mode/harness.md` first.
It maps the neutral terms in this command to the tools of this harness.
Terms include: ask the user to choose, delegate to an agent, search the web,
and the harness skills directory. Use the mapped tool. Do not use a tool name
from another harness.

## Epic awareness

This command is epic-aware. Before resolving `$ARGUMENTS` to a feature path,
read `.beast-mode/epic-resolution.md` and apply its rules: detect epics by
`epic-overview.md`, resolve `<epic>/<feature>` references, fuzzy-fall-back into
epic folders for bare names, and operate across all of the epic's features when the target is an epic (aggregate findings, keep per-feature attribution).
If no epics exist in `docs/features/`, behave exactly as before.

`$ARGUMENTS` is normally a layer. An epic name runs the layers over the UI of every child feature (from the Key Files of each `context.md`), with one combined summary and the feature name on each finding.

## Report first

This command reports, and the user picks what to fix. Apply no fix, automatic or manual, before the user picks it, also with the argument `fix`.

## Process

1. **Pick the layers** from `$ARGUMENTS`: empty runs every layer; `layout`, `format`, `css`, `tokens`, or `lighthouse` runs that one; `live` runs the live browser audit; `fix` shows what a fix run would change, then asks.
2. **Run the static layers** through the scripts of the project, such as `npm run ui:review`, or the Prettier, Stylelint, Playwright, and Lighthouse commands that it defines. With no such script, skip the static layers, and name the tools worth wiring in. The layout layer and the Lighthouse layer need a running dev server: mark them SKIPPED without one.
3. **Run the live audit,** when asked. It needs a running app.
   - Open a new tab with the browser automation tool, in a tab group of its own. When the app needs a sign-in, ask the user to sign in. Type no password.
   - Click through each surface two screens deep: each nav tab, each button that opens a modal, each form submit and cancel, and each list edit and delete. Batch a click and its read into one call.
   - Check which component renders for each state, the computed styles of a region whose colours look wrong, and the server response against the screen: fetch the same endpoint from the page, and compare. An iframe that the tool does not expose gets the same fetch.
   - Close the tab when done. Stop a browser process that this audit started and left behind, and stop no browser that the user runs.
4. **Show the Findings Summary:** a table with one row per layer (status, errors, warnings), then the critical findings, the warnings, what a script can fix, and each manual fix with its code change. A finding reads `[LAYER] file:line -- description`. A live-audit bug holds a one-line repro and its evidence.
5. **Ask what to fix:** fix all, auto-fix only, named items, or none. Wait for the answer.

Severity: CRITICAL is a hidden control, a broken scroll, an overlap, or a horizontal overflow. WARNING is a hardcoded token, a CSS accessibility issue, a class order issue, or a small tap target.
