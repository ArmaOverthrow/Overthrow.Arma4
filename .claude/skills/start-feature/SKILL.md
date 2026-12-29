---
name: start-feature
description: "Start a new feature with dev docs structure. Usage: /start-feature [feature-name]"
argument-hint: "[feature-name]"
user-invocable: true
---

Set up the dev docs of a planned feature: `context.md`, `tasks.md`, and `inbox.md`. This command builds nothing.

**Feature name:** `$ARGUMENTS`, in kebab-case. With no argument, list the features of `docs/features/`, and ask which one.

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
epic folders for bare names, and load epic context (the `epic-overview.md` + all sibling features) when the target is a feature inside an epic.
If no epics exist in `docs/features/`, behave exactly as before.

For a feature inside an epic, every `docs/features/$ARGUMENTS/` path below is `docs/features/<epic>/<feature>/`. Load the epic context first, per section 4 of `.beast-mode/epic-resolution.md`.

## Process

1. **Check the plan.** `docs/features/$ARGUMENTS/implementation.md` must exist. Without it, list the features, and point the user at `/plan-feature`.
2. **Check for a started feature.** When `context.md` and `tasks.md` exist, ask the user to choose: continue (`/continue-feature`), start fresh (this keeps `inbox.md`), or cancel.
3. **Update the plan header.** Edit `implementation.md`: set `Status: In Progress`, the "Started" date (YYYY-MM-DD), and "Last Updated" (YYYY-MM-DD HH:MM). Change no other line, because a whole-file write can drop plan content.
4. **Create `context.md`** from `.beast-mode/templates/context.md`. Set the feature name, the timestamp, the status "🟡 In Progress", the first phase of the plan as the current phase, and the first task as "What's Next".
5. **Create `inbox.md`** from `.beast-mode/templates/inbox.md`, with the feature name and no item line. Keep an `inbox.md` that exists.
6. **Create `tasks.md`** from `.beast-mode/templates/tasks.md`:
   - Break each phase of the plan into tasks, under the same phase headings. A task names what to do, the files that it touches, and an estimate in steps.
   - Copy the `**Demo:**` line and the `**Needs:**` line of each phase, word for word, right below its `## Phase` heading, as plain lines and never as `- [ ]` tasks. Keep the `(Base)` label of a heading. A phase with no Demo line gets no line.
   - A step that only a person can confirm is no task: write it as a `- [ ]` line under `## Needs Human Verification` of `context.md`, per section 2 of `.beast-mode/doc-status.md`.
   - Set the progress line to `0/<total> tasks complete (0%)`.
7. **Summarize.** Show the folder, the files, and the task and phase counts. Name the next commands: `/proceed` for the next phase, `/proceed-advanced` for a hard phase, and `/update-feature $ARGUMENTS` before a compaction.

With no template file, follow the shape of an existing feature.
