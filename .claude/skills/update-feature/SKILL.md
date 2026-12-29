---
name: update-feature
description: "Update feature docs with current progress before compacting. Usage: /update-feature [feature-name]"
argument-hint: "[feature-name]"
user-invocable: true
---

Write the progress of this conversation into the feature docs, so that a new session can resume from them.

**Feature name:** `$ARGUMENTS`. With no argument, detect the feature from the conversation, and confirm it with the user. Else list the features, and ask.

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
epic folders for bare names, and resolve `<epic>/<feature>` (auto-detect may land on a nested feature).
If no epics exist in `docs/features/`, behave exactly as before.

For a feature inside an epic, every `docs/features/$ARGUMENTS/` path below is `docs/features/<epic>/<feature>/`.

## Process

1. **Update `tasks.md`.**
   - Mark each task that the conversation completed: `- [x] ✅ **Task** - Completed YYYY-MM-DD`.
   - Mark the one task in progress: `- [ ] 🔄 **Task**`. At most one task holds 🔄.
   - Add each newly found task to its phase, as `- [ ]`.
   - Move each open task that only a person can confirm to `## Needs Human Verification` of `context.md`, per section 2 of `.beast-mode/doc-status.md`.
   - Recount, and update the line `**Progress:** X/Y tasks complete (Z%)` and "Last Updated".
   - Add the completed tasks and the newly found tasks to the session notes.
2. **Update `context.md`.**
   - The `**Status:**` line, per section 1 of `.beast-mode/doc-status.md`. Open human checks do not hold back `Complete`.
   - Each human check that the user reported as tested: close it, per section 2 of the same file.
   - Quick Status: what is done, the next two or three tasks, and each new blocker.
   - Important Decisions: each decision of the session, with the date, the context, the decision, and the reason.
   - Gotchas & Learnings: each problem, with the fix that worked.
   - Next Steps: the immediate tasks, and the short-term tasks.
   - A new session note: the timestamp, the progress, the decisions, the blockers, and the focus of the next session. When nothing was done, say so.
   - "Last Updated", and the current phase when it changed.
3. **Fold the inbox.** When `docs/features/$ARGUMENTS/inbox.md` exists, apply rule 7 of section 12 of `.beast-mode/phase-handoff.md`, and fold the done lines into the new session note. When every task of `tasks.md` is done, promote each open `bug` line to `docs/bugs/`.
4. **Leave `implementation.md` as it is.** Update its `**Status:**` line when the status changed, and its "Last Updated" only when the plan itself changed. A build that left the plan gets a note in `context.md`.
5. **Summarize:** the tasks marked and added, the new progress count, the decisions and the learnings added, the inbox lines folded, the bugs promoted, each open inbox line, and the focus of the next session. Name `/continue-feature $ARGUMENTS` as the resume command.

A missing `context.md` or `tasks.md`: offer `/start-feature`. A conversation with nothing to record: say so, and ask before you write.
