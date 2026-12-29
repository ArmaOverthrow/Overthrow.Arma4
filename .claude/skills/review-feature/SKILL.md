---
name: review-feature
description: "Review a feature's code against Vercel best practices. Usage: /review-feature [feature-name]"
argument-hint: "[feature-name]"
user-invocable: true
---

Review the code of a feature against the Vercel React guideline skills, and write the findings to `code-review.md`. This command fixes nothing: `/proceed` works the findings.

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
epic folders for bare names, and operate across all of the epic's features when the target is an epic (aggregate findings, keep per-feature attribution).
If no epics exist in `docs/features/`, behave exactly as before.

**An epic as the target.** Review every child feature (list them from `epic-overview.md`), and write one report at `docs/features/<epic>/code-review.md`, with one section per feature and one fix order across the epic. Number each finding `<feature> CR-N`. Write no child `code-review.md`. For an architecture pass across the epic, point the user at `/review-epic <epic>`.

## Process

1. **Check for a review.** When `docs/features/$ARGUMENTS/code-review.md` exists, read it, and go to step 5.
2. **Load the feature.** Read `implementation.md`, `context.md`, and `tasks.md`. The **Key Files** list of `context.md` names the files to review. With no `context.md`, find the files from the plan and the codebase.
3. **Load the rules.** Load the `vercel-react-best-practices` skill and the `vercel-composition-patterns` skill, and read their compiled `AGENTS.md` guides. When the skills are not installed, tell the user, and stop.
4. **Review.** Read every key file, and the shared types, the index files, and the parent components that they use. Check them against the rules of the skills, the highest-priority rule groups first. Then write `docs/features/$ARGUMENTS/code-review.md`:
   - A header: `**Reviewed:**`, `**Skills Applied:**`, and `**Status:** Open - [N] findings, [M] resolved`.
   - `## Summary`, with the finding counts by severity.
   - `## Findings`: one `### CR-N: <title>` per finding, with `**Severity:**` (CRITICAL, HIGH, MEDIUM, or LOW), `**Rule:**` (the rule id), `**File:**` (the path and the lines), `**Problem:**` and `**Fix:**` (each with code), and `**Effort:**` (Low, Medium, or High).
   - `## What's Already Good`.
   - `## Recommended Fix Order`, a table sorted by impact against effort.
   - `## Progress`, one `- [ ] CR-N: <title>` line per finding.
5. **Show the status:** the counts by severity, the resolved and the open counts, and the next recommended finding. Name `/proceed` as the command that fixes it.

A finding about CSS, layout, or tokens belongs to `/review-ui`. A finding about the experience of the user belongs to `/review-ux`.
