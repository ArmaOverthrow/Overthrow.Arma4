---
name: fix-feature
description: "Fix all open bugs linked to a feature. Usage: /fix-feature [feature-name]"
argument-hint: "[feature-name]"
user-invocable: true
---

Fix every open bug that is linked to a feature, one feature group at a time, with a test by the user after each group.

**Feature name:** `$ARGUMENTS`. With no argument, process every open bug of the project.

## Harness

This command runs on any agent harness. Read `.beast-mode/harness.md` first.
It maps the neutral terms in this command to the tools of this harness.
Terms include: ask the user to choose, delegate to an agent, search the web,
and the harness skills directory. Use the mapped tool. Do not use a tool name
from another harness.

## Epic awareness

This command is epic-aware. Before resolving `$ARGUMENTS` (and each bug's `linkedFeature`) to a feature path,
read `.beast-mode/epic-resolution.md` and apply its rules: detect epics by
`epic-overview.md`, resolve `<epic>/<feature>` references, fuzzy-fall-back into
epic folders for bare names, and load epic context (the `epic-overview.md` + all sibling features) when a feature lives inside an epic.
Additionally, if `$ARGUMENTS` is a bare epic name, operate across all of the epic's features — fix every open bug linked to any of its child features.
If no epics exist in `docs/features/`, behave exactly as before.

## Process

1. **Resolve the target.** A feature inside an epic uses its `<epic>/<feature>` path. A bare epic name covers every child feature. For a feature with no folder in `docs/features/`, warn, and still search the bugs.
2. **Load the open bugs.** Read the frontmatter of each `docs/bugs/BUG-*.md` of this checkout, and keep those with `status: open`. For a feature, keep the bugs whose `linkedFeature` names it. For an epic, keep the bugs of each child feature. Read and write the bugs as these files, so each change stays in this checkout. With no open bug, say so, and stop.
3. **Group and order.** One group per `linkedFeature` value, with the unlinked bugs last. Inside a group: critical, high, medium, low. Show the counts per group before the first fix.
4. **For each group, in turn:**
   - Read `implementation.md` and `context.md` of the feature, and the epic context inside an epic.
   - Set each bug of the group to `status: in-progress` with a new `updatedAt`, by an edit of those two frontmatter lines.
   - Fix each bug, in priority order: find the root cause, and keep the change to the bug. When a fix brings a new error, report it, and wait.
   - List the bugs fixed, with one line per fix, and the files changed. Ask the user to test, and wait.
   - Close each bug that the user confirms (`status: closed`, with a new `updatedAt`). Keep a bug that is still broken `in-progress`, and note it. Start the next group only after the answer.
5. **Summarize:** the bugs closed, the bugs still in progress with their IDs and titles, and each error.
