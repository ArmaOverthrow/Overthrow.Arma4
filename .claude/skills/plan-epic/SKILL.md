---
name: plan-epic
description: "Plan an epic from scratch - define the set of constituent features, their build order, and scaffold the epic folder with requirements. Usage: /plan-epic <epic-name> [initial requirements prompt]"
argument-hint: "<epic-name> [initial requirements prompt]"
user-invocable: true
---

Plan an epic: agree its features and their build order with the user, then write `epic-overview.md`, `epic-requirements.md`, and one `requirements.md` per feature. `/plan-feature <epic>/<feature>` plans each feature later. To group existing features into an epic, use `/create-epic`.

**Epic name:** the first argument of `$ARGUMENTS`, in kebab-case. **Initial requirements prompt:** the rest of `$ARGUMENTS`.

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
epic folders for bare names, and the target is the epic itself; if the target already has an `epic-overview.md`, read the existing docs and continue planning (this command is re-runnable and additive — it refines an existing epic rather than erroring).
If no epics exist in `docs/features/`, behave exactly as before.

## Process

### 1. Parse the arguments

With no argument, ask the user for the epic name and a short description. `docs/features/<epic-name>/` is the epic folder. A plain feature at that path (an `implementation.md` and no `epic-overview.md`) is a conflict: ask the user for another name, or point at `/create-epic`.

### 2. Source the requirements

The base is `docs/features/<epic-name>/epic-requirements.md` when it exists, else the prompt, else the answer of the user to "What is this epic about?". An existing `epic-overview.md` means a re-run: read it and the feature subfolders, and refine the epic.

**Plan interview.** Read `.beast-mode/interview.md`, and run the interview by its rules.
The facts come first, then the rounds, each with a stop check. The file holds the
question set of this command and the point where the round runs.
`.beast-mode/interview.md` is the single source of truth for the interview. This
command does not restate it.

### 3. Draft the feature set

Draft a named list of features, each with a one-line description and a rough size. Two to five features is a healthy epic. Note each open scoping decision for the round. Design no feature here: that is the job of `/plan-feature`.

### 4. Draft the build order

Order the features, with one sentence of reason each: the foundations first, then the earliest slice of value. Features that can build in parallel share one numbered item, with each feature name of the item in bold, such as `2. **ux** and **api** (parallel, both need base)`.

### 5. Write the scaffold

Write the files in one pass, after the user confirms the list of the interview.

- **`epic-overview.md`,** from `.beast-mode/templates/epic-overview.md`: the status `Planned` (a re-run keeps the status), the Purpose, one Features row per feature in build order (`Planned`, tasks `—`), the Build Order with its reasons, the Integration notes, an empty Tech Debt / Findings section, the Master Overview Rollup (`Planned (0/<N> features)` and a one-line summary), and "Last Updated".
- **`epic-requirements.md`,** from `.beast-mode/templates/epic-requirements.md`: Overview, Requirements, Planned Features, Dependencies, and Out of Scope. Keep a file that exists, and edit only what the interview changed.
- **`<feature-name>/requirements.md`** for each feature, with `**Epic:**`, `**Created:**`, and the sections Overview, Requirements, Dependencies, and Out of Scope. `/plan-feature` reads this file. Keep a file that exists, and add a confirmed item that shapes the feature to its Requirements or Out of Scope list.

`/plan-feature` and `/start-feature` write `implementation.md`, `context.md`, and `tasks.md` later, so write none of them here.

### 6. Report

Show the files, the features in build order, and one `/plan-feature <epic-name>/<feature>` command per feature, in that order.
