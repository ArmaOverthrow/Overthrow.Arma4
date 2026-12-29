---
name: update-epic
description: "Refresh an epic's overview and master rollup row with the latest progress from its child features. Usage: /update-epic [name]"
argument-hint: "[name]"
user-invocable: true
---

Refresh the `epic-overview.md` of an epic, and its one row in `docs/overview.md`, from the docs of its child features.

**Epic name (optional):** `$ARGUMENTS`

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
epic folders for bare names, and the target is an epic; refresh its `epic-overview.md` rollup and the epic's single row in the master overview.
If no epics exist in `docs/features/`, behave exactly as before.

## Process

1. **Find the epic.**
   - With an argument: `docs/features/$ARGUMENTS/epic-overview.md` must exist. A slash form such as `editor/base` names a feature: point the user at `/update-epic editor` and `/update-feature editor/base`. For an unknown name, list the epics.
   - With no argument: take the epic of the `docs/features/` paths that this session touched. Confirm one inferred epic with the user before any write. With several candidates, or with none, list the epics, and ask. With no epic in the project, point the user at `/plan-epic` or `/create-epic`.
2. **Read** `epic-overview.md` in full, and the row of the epic in `docs/overview.md`.
3. **Read every child feature:** the progress line of its `tasks.md`, and the status and the notes of its `context.md`. For a named epic, `git log --oneline --since="<Last Updated of epic-overview.md>" -- docs/features/<epic>/` shows what changed. A child with no `tasks.md` or `context.md` keeps its row: name it in the summary, and suggest `/start-feature <epic>/<feature>`.
4. **Sweep the human checks** of the child features, per section 3 of `.beast-mode/doc-status.md`.
5. **Edit `epic-overview.md`.** Edit the file, and never write it again, because a whole-file write can drop the findings and the notes that you did not read.
   - Features table: the status (`Planned`, `In Progress`, `Complete`, or `Superseded by <feature>`, per section 1 of `doc-status.md`) and the exact task count of each child, such as `12/18 (67%)`. Add a row for a new child. Change a description only when it is wrong.
   - Build Order / Dependencies, and Integration & Architecture: only when the session changed them. A parallel group stays one numbered item, with each feature name of the group in bold.
   - Master Overview Rollup: the rollup status, such as "In Progress (1/3 features complete, 45% tasks across the epic)", and the one-line summary for the master row.
   - `**Last Updated:**`, with the date and the time.
   - Leave Tech Debt / Findings as it is. `/review-epic` owns that section.
6. **Edit the row of the epic in `docs/overview.md`** with the rollup status, the aggregate task count, and the one-line summary. Change no other row. Add the row when the table has none. With no `docs/overview.md`, skip this step: `/update-master` creates the file. Update the entry of the epic in `docs/feature-status.md` when that file exists.
7. **Summarize:** each feature with its old and new status and count, the human checks that the sweep closed, and the sections that changed in each file.
