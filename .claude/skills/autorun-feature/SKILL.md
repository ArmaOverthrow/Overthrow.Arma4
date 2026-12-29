---
name: autorun-feature
description: "Autonomously run a feature to completion: plan (if needed), start, then per phase implement, verify (the browser automation tool for UI), end with a cross-phase review, /update-feature, and /update-master. Epic-aware. Usage: /autorun-feature <feature-name | epic/feature>"
argument-hint: "<feature-name | epic/feature>"
user-invocable: true
---

Run a feature to completion: plan when needed, start, build each phase, review, and update the docs. Stop only for a blocker of "When to stop".

**Feature name:** the first argument of `$ARGUMENTS`, in kebab-case, or `<epic>/<feature>`. With no argument, use the in-progress feature of this conversation, else list the features with an incomplete `tasks.md`, and ask.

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

For a feature inside an epic, every `docs/features/<feature-name>/` path below is `docs/features/<epic>/<feature>/`, and a fuzzy-resolved name is announced first. A bare epic name is not one feature: ask the user to choose one child, or the whole epic, which runs through `/autorun-epic <epic>`. In the called mode a bare epic name is a blocker.

## Phase handoff

Before you build or delegate a phase, read `.beast-mode/phase-handoff.md` and apply its rules:
decide whether to build the phase yourself or to delegate it, write the phase brief for a
subagent, and put the stop rule and the tool rules into its prompt. Read `.beast-mode/tool-rules.md`
once per run, and paste its `## Tool rules` section into every subagent prompt. Apply its delegator
rules and its check of a finished phase too.
`.beast-mode/phase-handoff.md` is the single source of truth for the handoff; this
command does not restate those rules.

## Operating mode

- Decide for each phase whether to build it yourself or to delegate it, per section 8 of `.beast-mode/phase-handoff.md`. In a run over many phases, lean to delegation, because every step of yours resends the whole run. One implementation agent runs at a time.
- Ask nothing between routine steps. Pick the option that fits the plan and the existing patterns, and go on.
- Follow the tier of the plan. A phase with `**Agent tier: ADVANCED**`, and load-bearing work (auth, concurrency, schema, sync), goes to the matched `*-advanced` agent with no question. With no such agent, use the standard agent, note it in `context.md`, and name `.beast-mode/agent-structure-example.md` as the guide to create one in the final summary.
- Apply section 12 rule 3 of `.beast-mode/phase-handoff.md` to each user message of the run.
- Touch no shared or production environment: no deploy, no service restart, and no build on a server. A local type-check, lint, test, or build is for verification only.

## Process

1. **Preconditions.** Stop when one fails. (1) `docs/features/<feature-name>/` exists. (2) It holds `requirements.md` or `implementation.md`; invent no requirements. (3) The feature branch is checked out, on a clean tree that matches the remote. Create a missing branch from the default branch, as `feat/<epic>/<feature>` or `feat/<feature-name>`. Make no commit and no push: the user ships the branch.
2. **Read the plan:** `implementation.md`, `tasks.md`, and `context.md`, else `requirements.md`, and the project instruction file. For a feature inside an epic, load the epic context first, per section 4 of `.beast-mode/epic-resolution.md`.
3. **Plan,** only with no `implementation.md`. Run `/plan-feature <feature-name>` with the requirements as the prompt. Its interview, its research choice, and its approach choice run as written. Ask no other planning question, and treat the finished plan as approved.
4. **Start,** only with no `tasks.md`. Run `/start-feature <feature-name>`. Existing docs mean a resumed feature: go on from the first incomplete phase.
5. **The phase loop.** For each incomplete phase of `tasks.md`, in order:
   - **5a. Implement.** Build a small phase yourself. Else write the brief, and delegate the phase to the agent of the plan tier, per `.beast-mode/phase-handoff.md`. Split it into task groups only when section 1 calls for it. A subagent prompt holds the brief path, the `## Tool rules` section, the stop rule, and the inbox sentence of part 5 of section 7.
   - **5b. Gate.** Run the fix brief of the open `bug` lines first, per part 1 of section 10. Then run the check of section 9: one verifier subagent for a delegated phase with a Demo line, the gate result of the builder for a delegated phase with no demo, and your own gate and demo for a phase that you built. A verification brief names the type-check, the lint, the build, and the tests of the touched code, the Demo line, and the UI check of 5c. For a delegated phase, run no gate command yourself, and read no source to find a cause. A `FAIL` gets up to three fix rounds, then a stop with the error text.
   - **5c. UI check.** For a phase that changed user-facing UI, the `## UI check` section of the brief names the acceptance criteria that name a screen, how to bring the dev environment up, and the browser rules of the project instruction file. A backend phase names API calls or a focused test instead. A `BLOCKED` result is a stop.
   - **5d. Docs.** Check off the tasks, update the `Progress:` line of `tasks.md`, and update `context.md`. Edit both files, and write neither again. Add each item that needs a human eye to `## Needs Human Verification` of `context.md`, as a `- [ ]` line.
   - **5e. Slice test.** Run part 3 of section 10, in its autorun form. A phase with no demo follows part 4.
   - **5f. Inbox.** Run part 5 of section 10. When it sends the step back to part 1, run 5b to 5f again.
   - **5g.** Take the next phase.
6. **After the last phase.**
   1. Run `/review-feature <feature-name>`. Group the unchecked findings per `.beast-mode/phase-handoff.md`, write one fix brief per group (`review-g<n>.md`, in the brief folder of the feature), and delegate as in 5a. A finding that you leave gets its reason in `code-review.md`. Run the verifier once after the last group, and mark each fixed finding `- [x] CR-N`.
   2. Run step 5f once more. An open task that it leaves sends the run back to step 5. Run it a last time right before the summary.
   3. Run `/update-feature <feature-name>`, then `/update-epic` for a feature inside an epic, then `/update-master`.
   4. Summarize: the phases with the demo result of each slice, the findings fixed and left, the inbox lines done and open, what the verifier checked in the browser, the `## Needs Human Verification` items, and each known issue. Tell the user to test, commit, push, and open the PR.

## When called by /autorun-epic

The sentence "You are called by `/autorun-epic`" in the caller prompt is the only signal of the called mode. The steps run as written, with these differences:

1. Make no git write, check no tree state, and treat precondition 3 as met.
2. When the caller names a next feature with no `implementation.md`, delegate its plan to the `solution-architect` agent after the review of step 6, with the epic context, its `requirements.md`, the state of the finished feature, and section 11 of `.beast-mode/phase-handoff.md` as the Slice rules block. Collect the open scope questions of the draft.
3. Ask nothing. Write each ask into `Blockers` of the report, and end the run.
4. End with the report of the `feature-orchestrator` agent file, in place of the summary.
5. Skip `/update-epic` and `/update-master`.
6. In 5e, run the called-mode form: append each demo line to `docs/features/<epic>/human-testing.md`.
7. In 5f, a medium or a large change is a blocker, per section 12 rule 11. Edit no plan for it.

## When to stop

Stop, state what you were doing, what blocked you, and the smallest thing that you need, then wait. The blockers: a precondition fails; the plan interview needs the user; a bare epic name needs a choice; the check of a phase is `BLOCKED`; the gate fails after three fix rounds; a credential or a manual prerequisite is missing; an action is irreversible or outward-facing (a commit, a push, a deploy, a write to a real external account, or a delete of something that you did not create); a pull hits a conflict, or the tree holds unrelated changes; the plan does not fit the requirements; an inbox change needs the user (section 12 rules 9 and 10); or a needed command is missing.
