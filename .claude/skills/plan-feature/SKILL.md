---
name: plan-feature
description: "Plan a new feature by gathering requirements and creating an implementation plan. Usage: /plan-feature <feature-name> [initial requirements]"
argument-hint: "<feature-name> [initial requirements]"
user-invocable: true
---

Plan a feature, and write `docs/features/<feature-name>/implementation.md`. This command writes the plan only, and it builds nothing.

**Feature name:** the first word of `$ARGUMENTS`, in kebab-case. **Initial requirements:** the rest of `$ARGUMENTS`.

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

For a feature inside an epic, load the epic context per section 4 of `.beast-mode/epic-resolution.md` in step 3, and pass it into the architect prompt of step 7.

## Process

### 1. Parse the arguments

With no argument, ask the user for the feature name and for what the feature is about.

### 2. Check the feature folder

When `docs/features/<feature-name>/implementation.md` exists, ask the user to choose: overwrite the plan, run `/start-feature`, or run `/discover-feature`.

### 3. Read the project

Read the project instruction file, the recent commits, the code structure, and the plans in `docs/features/`.

### 4. Gather the requirements

The base is the initial requirements, else `docs/features/<feature-name>/requirements.md`, else the answer of the user to "What is this feature about?".

**Plan interview.** Read `.beast-mode/interview.md`, and run the interview by its rules.
The facts come first, then the rounds, each with a stop check. The file holds the
question set of this command and the point where the round runs.
`.beast-mode/interview.md` is the single source of truth for the interview. This
command does not restate it.

### 4b. Research

When the plan depends on an external fact that the codebase cannot give, ask the user to choose: a quick web search (recommended), deep research (the `/deep-research` command when the harness has it, else a wider web search), or no research. The architect cannot research, so gather every external fact here, with its source.

### 5. Approach

Present two or three approaches with the trade-offs of each, the recommended one first. A small change needs one approach. Ask the user to choose, and wait.

### 6. Create the feature folder

Create `docs/features/<feature-name>/`.

### 7. Delegate the plan

Delegate to the `solution-architect` agent. The prompt holds these blocks, in this order:

1. The `## Tool rules` section of `.beast-mode/tool-rules.md`, word for word, and the name of that file as its source. This is part 1 of the prompt shape in section 7 of `.beast-mode/phase-handoff.md`.
2. The feature name, the requirements, and the chosen approach with its reason.
3. **Confirmed Assumptions:** the confirmed list of the interview, word for word. The architect copies it unchanged under `### Confirmed Assumptions`, the first sub-section of Key Technical Decisions.
4. **Research Findings:** the findings of step 4b with their sources. Leave the block out when no research ran.
5. **Context:** the project, the tech stack, and the existing patterns that the plan builds on.
6. **Epic Context:** the purpose of the epic, the build order and the place of this feature in it, one line per sibling feature, and the integration points. Leave the block out for a plain feature.
7. **Slice rules:** section 11 of `.beast-mode/phase-handoff.md`, word for word.
8. **Output:** the path `docs/features/<feature-name>/implementation.md`, and the sections of the plan: Quality Bar, Executive Summary, User Personas Alignment, Goals, Architecture Overview, Implementation Phases, Key Technical Decisions, Risks & Mitigation, Dependencies, Definition of Done, Testing Strategy, Related Documentation, and Notes. The header holds `**Status:** Planning`, `**Started:**`, `**Target Completion:**`, and `**Last Updated:**`.

The plan follows these format rules, so state them in the prompt:

- Each phase holds a `**Demo:**` line, a `**Needs:**` line, tasks, an estimate in steps, and acceptance criteria.
- A phase that needs an advanced dev agent holds the line `**Agent tier: ADVANCED**`. `/proceed` routes by it.
- The Definition of Done holds functional, quality, and integration criteria, and a verification method. An evaluator with no context of the build verifies the feature from it.

### 8. Check the plan

Check that the file exists and holds the sections. When it does not, show the error, and offer a retry.

### 9. Show the plan

Show the path, one `Phase <n>: <name> - Demo: <the Demo line>` line per phase, the estimate in steps, and the first lines of the plan.

### 10. Approval

Ask the user to choose: start (run `/start-feature <feature-name>`), request changes, or cancel.

- **Changes.** Edit the plan, or delegate to the architect again with the prompt of step 7, then ask again. A change to a confirmed item also changes that item under `### Confirmed Assumptions`.
- **Cancel.** Ask before you delete the plan file.
