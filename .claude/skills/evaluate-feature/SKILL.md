---
name: evaluate-feature
description: "Evaluate a feature against its acceptance criteria using a fresh evaluator agent. Usage: /evaluate-feature [feature-name]"
argument-hint: "[feature-name]"
user-invocable: true
---

Check a feature against its acceptance criteria with a fresh evaluator agent, which has no context of the build. `/review-feature` reviews the code quality instead. This command fixes nothing.

**Feature name:** `$ARGUMENTS`. With no argument, use the feature of this conversation, else list the features, and ask.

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
If `$ARGUMENTS` is a bare epic name, this command evaluates one feature at a time — list the epic's child features and ask which to evaluate.
If no epics exist in `docs/features/`, behave exactly as before.

For a feature inside an epic, every `docs/features/<feature-name>/` path below is `docs/features/<epic>/<feature>/`.

## Process

1. **Load the criteria** from `docs/features/<feature-name>/implementation.md`: the Definition of Done with its Verification Method, the Executive Summary, and the Goals. With no Definition of Done, tell the user, and offer to write one into the plan from the acceptance criteria of the phases and the success criteria.
2. **Load the state:** the Key Files of `context.md`, and what `tasks.md` shows as built.
3. **Delegate the evaluation** to a fresh agent, on `model: opus` at the preset effort when the harness can set it, else to the `*-advanced` agent of the project. The fresh context is the point of this command, so evaluate nothing in this context. The prompt holds:
   - The role: an independent evaluator that verifies the feature against the criteria, with no knowledge of how it was built, and that fixes nothing.
   - The quality bar: production grade. A criterion that is partly met fails, and nothing counts as working until it is verified.
   - The feature name, the Executive Summary, the full Definition of Done, the Verification Method, the Key Files, and for a feature inside an epic a short epic context.
   - The method: read the key source files, check each criterion in the code paths, follow the Verification Method, run the tests of the project, and check the UI with the browser automation tool when it is there.
   - The output file, `docs/features/<feature-name>/evaluation.md`: `**Evaluated:**`, `**Overall Verdict:** PASS | PARTIAL | FAIL`, one table per criteria group (Functional `F<n>`, Quality `Q<n>`, Integration `I<n>`) with the criterion, the verdict, and the evidence (`file:line`, test output, or observed behaviour), then `## Issues Found` (severity, criterion, description, location, suggested fix), `## Score Summary` (the passed counts per group), and `## Verdict`.
   - The verdict rule: PASS when every criterion is met, FAIL when a critical criterion is not met, and PARTIAL otherwise.
4. **Read `evaluation.md`,** and show the verdict, the passed counts per group, the issue counts by severity, and the path. When the evaluator fails, show the error, and offer a retry.
5. **Next steps.** PASS: suggest `/review-feature`. PARTIAL or FAIL: list the failed criteria, add one task per failed criterion to `tasks.md`, and name `/proceed`, then `/evaluate-feature` again.
