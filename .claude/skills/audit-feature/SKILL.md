---
name: audit-feature
description: "Audit a feature's architecture, integration, and DX from a meta standpoint. Usage: /audit-feature [feature-name]"
argument-hint: "[feature-name]"
user-invocable: true
---

Audit the architecture and the integration of a feature, and write the findings to `audit.md`. This command changes no code: a finding becomes a new feature through `/plan-feature`.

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
If `$ARGUMENTS` is a bare epic name, this command audits one feature at a time — list the epic's child features and ask which to audit.
If no epics exist in `docs/features/`, behave exactly as before.

For a feature inside an epic, every `docs/features/$ARGUMENTS/` path below is `docs/features/<epic>/<feature>/`.

## Process

1. **Check for an audit.** When `docs/features/$ARGUMENTS/audit.md` exists, read it, and go to step 6.
2. **Load the feature:** `implementation.md`, `context.md`, and `tasks.md`. The **Key Files** list of `context.md` names the files to audit. With no `context.md`, find them from the plan and the codebase.
3. **Load the other features:** the `context.md` and the `implementation.md` of each. For an epic, read its `epic-overview.md`, and treat each child as a feature.
4. **Load the project skills** of the harness skills directory, as the baseline for conventions. Skip a skill whose `SKILL.md` holds a `## Harness` block: it is a Beast Mode command, not project knowledge.
5. **Audit.** Read every key file, and the shared types, the index files, and the parent components that they use. Look at six areas: architecture, integration with other features, duplication and overlap, developer experience, optimization at the level of the architecture, and refactoring. Then write `docs/features/$ARGUMENTS/audit.md`:
   - A header: `**Audited:**` and `**Status:** Open — [N] findings`.
   - `## Executive Summary`, with a table of the finding counts by type and severity.
   - `## What's Already Strong`.
   - `## Findings`: one `### AF-N: <title>` per finding, with `**Type:**` (Architecture, Integration, Duplication, DX, Optimization, or Refactoring), `**Severity:**` (Critical, High, Medium, or Low), `**Current State:**` (with `file:line`), `**Recommendation:**`, `**Impact:**`, and `**Effort:**` (Small, Medium, or Large).
   - `## Cross-Feature Opportunities`.
   - `## Recommended Refactor Order`, a table sorted by impact against effort.
   - `## Next Steps`: run `/plan-feature <finding-name>` with the recommendation as the requirements.
6. **Show the summary:** the counts by severity and by type, the top recommendation, and the path of the audit.
