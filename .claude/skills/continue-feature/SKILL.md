---
name: continue-feature
description: "Resume work on an existing feature. Usage: /continue-feature [feature-name]"
argument-hint: "[feature-name]"
user-invocable: true
---

Load an existing feature, and show where it stands.

**Feature name:** `$ARGUMENTS`. With no argument, list the features of `docs/features/`, and ask which one.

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
Additionally, if the target is a bare epic name, switch to whole-epic summary mode instead of treating it as a single feature.
If no epics exist in `docs/features/`, behave exactly as before.

For a feature inside an epic, every `docs/features/$ARGUMENTS/` path below is `docs/features/<epic>/<feature>/`.

## Process

1. **Resolve the target.** A bare epic name goes to step 1a. A feature inside an epic goes to step 1b. A plain feature goes to step 2. Announce a fuzzy-resolved path.
   - **1a. Whole-epic summary.** Read `epic-overview.md` and `epic-requirements.md`, and the `context.md` and `tasks.md` of each child feature. Show the purpose of the epic, the rolled-up progress, one line per feature in build order (status, tasks done, current focus or blocker), the integration notes, the blockers, and the feature to work next with its command. A child with only `requirements.md` is "planned, not started". Then ask which feature the user wants to work on, and stop here.
   - **1b. Epic context.** Load it per section 4 of `.beast-mode/epic-resolution.md`.
2. **Read** `implementation.md`, `context.md`, and `tasks.md` of the feature.
3. **Show the status:** the current phase, the progress count, what is done, the task in progress, the next steps and the blockers of `context.md`, the key files, and the last decisions. Warn when the "Last Updated" of `context.md` is old.
4. **Name the next commands:** `/proceed` for the next phase, `/proceed-advanced` for a hard phase, and `/update-feature $ARGUMENTS` before a compaction.

A feature that does not exist: list the features, and ask. No feature at all: suggest `/plan-feature`. A missing `context.md` or `tasks.md`: offer `/start-feature`.
