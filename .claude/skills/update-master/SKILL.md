---
name: update-master
description: "Update project master overview with latest feature progress, status, and changelog. Usage: /update-master [feature-name]"
argument-hint: "[feature-name]"
user-invocable: true
---

Sync the master overview, `docs/overview.md`, with the feature docs.

**Feature name (optional):** `$ARGUMENTS`. With no argument, update every feature whose docs changed since the "Last Updated" of the overview.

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
epic folders for bare names, and roll an epic up to a single row (read its `epic-overview.md`; never list the epic's child features individually).
If no epics exist in `docs/features/`, behave exactly as before.

An epic is one row. Take its status, its task count, and its notes from the Master Overview Rollup section and the Features table of its `epic-overview.md`, and add no row for a child feature. For `<epic>/<feature>` the overview does not change: point the user at `/update-epic <epic>`. An epic with no rollup data yet gets a summary from its Features table, and a pointer to `/update-epic`.

## Process

1. **Sweep the human checks** of every feature that holds an open one, per section 3 of `.beast-mode/doc-status.md`. With a named feature, sweep only that one. A swept feature counts as changed.
2. **Scope.** For one named feature, update that row. Else compare the "Last Updated" of each feature's `context.md` (for an epic, of its `epic-overview.md`) with the "Last Updated" of the overview, and name the features that changed. With no change, say that the overview is up to date, and ask before a forced update.
3. **Gather.** For a plain feature, read `context.md`, `tasks.md`, and `implementation.md`: the task count and percent, the status, the session notes, the decisions, and each cross-feature integration. Run `git log --oneline --since="<last updated>"` for commits that the docs do not show. Skip a feature with no `context.md` or `tasks.md`, with a warning.
4. **Edit `docs/overview.md`** in place, in the format of the rows and the entries that it holds:
   - "Last Updated", to today.
   - The Feature Status table: the task counts, the status (per section 1 of `doc-status.md`), and the notes of each changed feature, and a row for each new feature.
   - The feature description blocks and the Integration Points, where the file holds them.
   - The Changelog: raise the version (v1.3 to v1.4), and add one entry at the top: `- v{version} ({date}): **{Feature Name} {summary}** - {details}`.
5. **Create a missing `docs/overview.md`** with these parts: the title, `**Last Updated:**`, `**Version:** v1.0`, `## Project Summary` (from the project instruction file and `docs/mission-statement.md`), `## Feature Status` (a table with the columns Feature, Status, Tasks, and Notes), `## Integration Points`, and `## Changelog`.
6. **Refresh `docs/feature-status.md`** when it exists: a flat list of every feature by completeness tier, each with its `Tasks X/Y (%)`, and an epic as one entry with its aggregate percent. A feature that shipped with unticked boxes goes by its true state, with a mark.
7. **Summarize:** the version change, the human checks that the sweep closed, the features updated with their old and new counts, and the key changes.

Take each task count from the `tasks.md` file, not from the old row.
