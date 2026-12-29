---
name: review-epic
description: "Review an epic holistically -- cross-feature integration, architecture fit, and per-feature tech debt. Usage: /review-epic <name>"
argument-hint: "<name>"
user-invocable: true
---

Review an epic across its features: how they fit together, and the tech debt that each one carries. This command records findings in the docs of the epic, and it changes no feature code. For a code pass on one feature, use `/review-feature <epic>/<feature>`.

**Epic name:** `$ARGUMENTS`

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
epic folders for bare names, and the target must be an epic; review it holistically across all its features (integration + per-feature tech debt) and write findings into `epic-overview.md` and child `context.md` files.
If no epics exist in `docs/features/`, behave exactly as before.

## Process

1. **Resolve the epic.** The target must hold `docs/features/$ARGUMENTS/epic-overview.md`.
   - With no argument, list the epics, and ask. With no epic in the project, say so, and point at `/review-feature <name>`.
   - A plain feature: point at `/review-feature`, `/review-ux`, `/review-ui`, or `/create-epic`, and stop.
   - A slash form such as `editor/base`: point at `/review-epic editor` or `/review-feature editor/base`, and stop.
2. **Read the epic,** per section 4 of `.beast-mode/epic-resolution.md`: `epic-overview.md`, `epic-requirements.md`, and for every child feature `implementation.md`, `context.md`, `tasks.md`, and `requirements.md`. Read enough of the Key Files of each feature to judge the fit and the debt.
3. **Review.** Produce two kinds of finding:
   - **Cross-feature:** contract drift between features, two implementations of one concern, a breach of the build order, a gap against the Integration & Architecture section, and a risk at the border to another epic. Each finding names the features that it spans, such as `base ↔ realtime`.
   - **Per-feature tech debt:** what will slow the epic down, and why it matters to the epic. Each item names its feature.
4. **Record the findings.** Edit each file, and never write it again, because a whole-file write can drop content that you did not read.
   - `epic-overview.md`, section **Tech Debt / Findings**: add a `> Last reviewed: [date] by /review-epic.` line, then `- [ ] 🔗 **<title>** — <feature-A ↔ feature-B> — <what and why>` under **Cross-feature / integration**, and `- [ ] 💳 **<title>** — <feature> — <what and why>` under **Per-feature tech debt**. Keep each item that the section holds. Add the section when the file has none.
   - The `context.md` of each feature with a finding: add the item to Gotchas & Learnings, Important Decisions, or Next Steps, with the prefix `**(epic review YYYY-MM-DD):**`. Skip a feature with no `context.md`, and name it in the summary.
5. **Report:** the features reviewed, each finding in one line, what fits together well, and the files written. Name `/review-feature <epic>/<feature>`, `/fix-feature <epic>/<feature>`, `/proceed`, and `/update-epic <epic>` as follow-ups.
