---
name: fix-bug
description: "Fix a specific bug by ID. Usage: /fix-bug [bug-ID]"
argument-hint: "[bug-ID]"
user-invocable: true
---

Fix one bug of `docs/bugs/`, and close it when the user confirms the fix.

**Bug ID:** `$ARGUMENTS`, such as `BUG-001`. With no argument, list the bugs, and ask which one.

## Harness

This command runs on any agent harness. Read `.beast-mode/harness.md` first.
It maps the neutral terms in this command to the tools of this harness.
Terms include: ask the user to choose, delegate to an agent, search the web,
and the harness skills directory. Use the mapped tool. Do not use a tool name
from another harness.

## Epic awareness

This command is epic-aware. Before resolving the bug's `linkedFeature` to a feature path,
read `.beast-mode/epic-resolution.md` and apply its rules: detect epics by
`epic-overview.md`, resolve `<epic>/<feature>` references, fuzzy-fall-back into
epic folders for bare names, and load epic context (the `epic-overview.md` + all sibling features) when the linked feature lives inside an epic.
If no epics exist in `docs/features/`, behave exactly as before.

## Process

1. **Load the bug.** Read `docs/bugs/$ARGUMENTS.md` of this checkout: YAML frontmatter (`id`, `title`, `status`, `priority`, `linkedFeature`, `createdAt`, `updatedAt`), then the description. Read and write the bugs as these files, so each change stays in this checkout. For an unknown ID, list the bugs (`docs/bugs/BUG-*.md`), and ask. For a `closed` bug, ask whether to reopen it.
2. **Load the feature.** When the bug holds a `linkedFeature`, resolve it per `.beast-mode/epic-resolution.md`, and read `implementation.md` and `context.md` of that feature. Inside an epic, load the epic context per section 4. Go on without a file that does not exist.
3. **Mark the bug in progress.** Edit the frontmatter: set `status: in-progress` and `updatedAt` (ISO 8601). Change no other line.
4. **Fix the bug.** Find the root cause in the source, and fix it. Keep the change to the bug. When the fix fails or brings a new error, report it, and wait.
5. **Report and ask.** Name what changed, why, and each file. Ask the user to test the fix, and wait.
6. **Close or retry.** When the user confirms the fix, set `status: closed` and `updatedAt`, and report "Bug $ARGUMENTS closed." Else keep `in-progress`, ask what is still broken, and go back to step 4.
