---
name: proceed-advanced
description: "Proceed on the current feature using ADVANCED (opus, at the preset effort) agents, one phase only. Usage: /proceed-advanced"
user-invocable: true
---

Continue the current feature with the advanced agents, for one phase only. Use this command for a phase that is a major refactor, crosses many integration points, or is otherwise high-risk. Run it after `/start-feature`, `/continue-feature`, or `/review-feature`. When the current feature is unclear, ask the user to run one of them first.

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
epic folders for bare names, and resolve the current feature's nested `<epic>/<feature>` path when it lives inside an epic.
If no epics exist in `docs/features/`, behave exactly as before.

When the feature lives inside an epic, every `docs/features/<feature-name>/` path below is `docs/features/<epic>/<feature>/`.

## Phase handoff

Before you build or delegate a phase, read `.beast-mode/phase-handoff.md` and apply its rules:
decide whether to build the phase yourself or to delegate it, write the phase brief for a
subagent, and put the stop rule and the tool rules into its prompt. Read `.beast-mode/tool-rules.md`
once per run, and paste its `## Tool rules` section into every subagent prompt. Apply its delegator
rules and its check of a finished phase too.
`.beast-mode/phase-handoff.md` is the single source of truth for the handoff; this
command does not restate those rules.

## How it differs from `/proceed`

This command always uses the `*-advanced` agent (`opus`, at the preset effort), also for a phase that looks routine, and it stops after one phase. The stop hands the choice of the next tier back to the user, because an advanced agent costs more tokens.

The implementation workflow is the default. The code review workflow applies only when `/review-feature` ran earlier in this conversation and `code-review.md` is in context.

## Implementation workflow

1. Read `docs/features/<feature-name>/tasks.md` and `context.md`, and take the next phase.
2. Pick the `*-advanced` agent of the domain of the phase, such as `frontend-dev-advanced`. With no such agent, tell the user, and ask the user to choose: create the advanced agent now after `.beast-mode/agent-structure-example.md` (with the body of the standard agent), or use the standard agent for this phase.
3. Write the brief, and delegate the phase to the advanced agent, per `.beast-mode/phase-handoff.md`. This command always delegates, because the advanced agent is its point. Split the phase into task groups only when section 1 calls for it.
4. Run the post-phase step of section 10 of `.beast-mode/phase-handoff.md`, with the test prompt. A `FAIL` or an open `bug` line goes back to the advanced agent as a fix brief. Run up to three fix rounds for one fault. When the fault stays, stop, and show the error text. A large change ends the step, per section 12 rule 10.
5. Update `tasks.md` and `context.md`, when the agent did not.
6. Stop. Report the phase, the agent, and the progress count. Name `/proceed-advanced` for a next phase that is also hard, and `/proceed` for a routine one.

Apply section 12 rule 3 of `.beast-mode/phase-handoff.md` to each user message of the run, and to the free text of a test prompt answer: write the inbox line, give the answer of rule 3, and keep the agent running.

## Code review workflow

1. Read `docs/features/<feature-name>/code-review.md`, and take the first unchecked `- [ ] CR-N`.
2. Group the findings per section 6 of `.beast-mode/phase-handoff.md`, and write one brief for the group, with the file and the lines, the Problem and the Fix sections, and the rule of each finding. Delegate to the advanced dev agent of the domain.
3. The advanced agent runs the type-check, and it reports the result. Mark the finding `- [x] CR-N` when it passes, and update the Status line.
4. Stop. Report the progress, and name `/proceed-advanced` and `/proceed` for the next finding.
