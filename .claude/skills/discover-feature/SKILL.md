---
name: discover-feature
description: "Discover and document an existing feature in the codebase, creating implementation docs for legacy code. Usage: /discover-feature <feature-name> [description]"
argument-hint: "<feature-name> [description]"
user-invocable: true
---

Document a feature that exists in the code but has no Beast Mode docs: investigate the code, then write a retrospective `implementation.md`, and `context.md` and `tasks.md` stubs. This command changes no code.

**Feature name:** the first argument of `$ARGUMENTS`, in kebab-case. **Initial description:** the rest of `$ARGUMENTS`. With no argument, ask for both.

## Harness

This command runs on any agent harness. Read `.beast-mode/harness.md` first.
It maps the neutral terms in this command to the tools of this harness.
Terms include: ask the user to choose, delegate to an agent, search the web,
and the harness skills directory. Use the mapped tool. Do not use a tool name
from another harness.

## Epic awareness

This command is epic-aware. Before resolving the feature name to a path,
read `.beast-mode/epic-resolution.md` and apply its rules: detect epics by
`epic-overview.md`, resolve `<epic>/<feature>` references, and fuzzy-fall-back into
epic folders for bare names.
If no epics exist in `docs/features/`, behave exactly as before.

For `<epic>/<feature>`, every `docs/features/<feature-name>/` path below is `docs/features/<epic>/<feature>/`. Read the `epic-overview.md` of the epic first, so that the docs fit the epic.

## Process

1. **Check for a plan.** When `docs/features/<feature-name>/implementation.md` exists, show its status and its first lines, and ask the user to choose: start working on it (`/start-feature`), compare the code with the plan, replace the plan (confirm the overwrite first), or cancel.
2. **Ask the user** where the code is, what the feature does, how it is used, and what is known to be wrong. Wait for the answer.
3. **Investigate.** Delegate to a read-only search agent, at its most thorough setting: find every file of the feature, how the parts work together, the data flow, the dependencies and the integration points, the tests, and the technical debt.
4. **Show the findings:** the key files, the architecture, how the feature works, the dependencies, and what could be improved. Ask two to four questions on what the code leaves open, such as the purpose and the reason for a design. Ask the user to choose where a question has concrete options.
5. **Write the docs** in `docs/features/<feature-name>/`. Keep a file that exists and holds real content.
   - `implementation.md`: the title `# <Feature Name> - Implementation Plan (Retrospective)`, `**Status:** Implemented (Documented Retrospectively)`, the dates, an Executive Summary with a note that the plan was written from existing code, Goals, Current Architecture (key components, data flow, integration points), Implementation Details as phases (the built phases marked COMPLETED, and the possible improvements NOT STARTED), Key Technical Decisions, Current State (working, known issues, technical debt), Future Enhancements, Testing, Dependencies, and Notes.
   - `context.md`, from `.beast-mode/templates/context.md`: the status `✅ Documented (Existing Feature)`, the Key Files, and the decisions and the gotchas that the investigation found.
   - `tasks.md`, from `.beast-mode/templates/tasks.md`: the progress `Complete (Existing Feature)`, the original work as done tasks, and a pointer to the Future Enhancements of the plan.
6. **Show the result,** with the files and the count of improvement ideas. Ask the user to choose: start on the improvements (`/start-feature <feature-name>`), keep the docs as a reference, request a change (then edit the plan, and ask again), or cancel (ask before you delete the files).

A feature with no clear border: ask the user for the scope, or suggest a split into several features.
