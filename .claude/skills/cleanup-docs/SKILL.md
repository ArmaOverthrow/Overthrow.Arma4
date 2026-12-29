---
name: cleanup-docs
description: "Clean up stale feature docs: check each open feature against the code, correct its tasks and status, move human checks out of tasks.md, and find superseded features. Usage: /cleanup-docs [feature | epic]"
argument-hint: "[feature | epic]"
user-invocable: true
---

Make the feature docs agree with the code. Agents check each open feature, you approve the result, and then the docs change. This command changes files under `docs/` only, and it makes no commit.

**Scope:** `$ARGUMENTS`, a feature, an `<epic>/<feature>`, or an epic. With no argument, every open feature of the project.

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
epic folders for bare names, and check every child feature when the target is an epic. With no argument, descend into every epic.
If no epics exist in `docs/features/`, behave exactly as before.

## Process

1. **Read the rules:** `.beast-mode/doc-status.md`. Every status, move, and close below follows it.
2. **Check the tree.** Run `git status --porcelain -- docs/`. With uncommitted changes there, ask the user to choose: go on, or stop and commit first. A clean start makes the whole cleanup one diff that the user can review or undo.
3. **Build the index** with shell commands, and open no feature doc in full. For each feature folder, collect the path, the title, the `**Status:**` lines, the counts of open and done boxes in `tasks.md`, the count of open human checks, and the date of its last commit, per section 3 of `doc-status.md`. Count the boxes of the phases only, per section 1.
   - **Open** is a feature with a `tasks.md` or an `implementation.md` that has an open box, an open human check, or a status other than `Complete` or `Superseded by`. A documented existing feature (`Implemented`) with no open box is not open.
   - **Skip** a feature with only requirements, a feature with a plan and no `tasks.md` that nobody started, and a feature in active work: an unmerged branch or another worktree names it. List the skipped ones.
4. **Agree the size.** Group the open features into batches: one epic or a part of it, at most five features and about 60 open boxes each. With more than eight batches, show the counts per epic, and ask the user to choose: all of them, only the features with no commit in the last 30 days, or a list of epics. Each batch costs one agent for the check and one for the edits.
5. **Check each batch.** Delegate to an agent per batch, up to four side by side, with the prompt below. A verdict file in `.beast-mode/briefs/cleanup-docs/` that is newer than the last commit is a batch of an earlier run: reuse it.

   ```text
   <the ## Tool rules section of .beast-mode/tool-rules.md, word for word>

   You check whether feature docs agree with the code. Change no code and no doc. Run no build, no test, and no app. You cannot ask the user a question.

   Features: <the paths of the batch>
   Index of all features: <path | title | status | last commit, one per line>
   Read `.beast-mode/doc-status.md` first.

   For each feature, read `tasks.md`, the status and the human checks of `context.md`, and the parts of `implementation.md` that name files and acceptance criteria. Then look for the work in the code and in `git log`. Ignore the boxes of the status legend, the open questions, and the acceptance criteria of `implementation.md`. Give each other open box of `tasks.md` one verdict:
   - done: the outcome exists in the code, also under another file name or built by another feature. Give the evidence as `file:line` or a commit. For a box that only asks for a test or browser run, a dated note of that run is evidence. For a copy of a ticked box, the ticked box is. For a bug box, a closed file in `docs/bugs/` is.
   - human: only a person can confirm it, and the work behind it is built. With the work not built, the verdict is open.
   - open: the work is missing or partial, or you found no evidence. Say what is missing.
   - dropped: a later decision removed it, or it is template text that nobody filled in. Give the source.
   - debt: a note of a known limit or a later idea, not work that this feature promised.
   For a box with two halves, name the verdict of each half. Apart from the cases above, a status line, a session note, or a ticked box is a claim, not evidence. When in doubt, the verdict is open.

   Then check the ticked work: does the code hold what the main ticked tasks promise? Give each one that it does not hold a `gone` line with its cause: removed (a decision took it out), replaced (it lives elsewhere), unbuilt (ticked, but descoped or never built), or missing (no explanation).
   Then check the open human checks: name each one that the code can no longer pass as `stale`.
   Last, look for a replacement: a later feature that deleted, rewrote, or took over the code of this one. Shared code or a similar name is not enough. Give the evidence, and say whether all of the feature is replaced, or which part. A verdict of done wins over superseded.

   Write the full verdicts to <the verdict file>, one block per feature. This file is an exception to tool rule 1.
   Feature: <path> | now: <status, done/total> | new: <status, done/total> | shipped: <the signal of section 3 of doc-status.md, or no>
   <verdict> | <the box line, word for word> | <evidence or reason>
   gone | <removed, replaced, unbuilt, or missing> | <the box line> | <what the code or the decision shows>
   stale | <the human check, word for word> | <why it can no longer pass>
   superseded | <all or part> | <the replacing feature> | <evidence>

   Return only the `Feature:` lines, the count of each verdict per feature, and every `gone`, `stale`, and `superseded` line.
   ```

6. **Check the verdicts.** Per batch, open the evidence of three `done` verdicts, and of every `superseded` verdict. When one does not hold, send the batch to a fresh agent once, with the fault named.
7. **Show the result:** one table per epic (feature, old status and count, new status and count, human checks moved, checks to close as `assumed OK`), then the features that stay open with the work that is missing, then the `gone` lines, then the superseded candidates with their evidence. An epic with every child superseded is a candidate too.
8. **Ask for the pick.** Ask the user to choose: apply all, apply without the `assumed OK` closes, pick features, or change nothing. Then ask which superseded candidates are right, with several choices allowed. A candidate with no yes keeps its status.
9. **Apply.** Delegate the edits of each batch to an agent, with the `## Tool rules` section, the verdict file, `.beast-mode/doc-status.md`, the picks, and these edits. Edit in place, and drop no text.
   - **done:** `- [x] ✅ <the task> - Completed (confirmed in code <YYYY-MM-DD>: <evidence>)`.
   - **human:** move the line, word for word, to `## Needs Human Verification` of `context.md`. Skip a check that the section already holds, also in other words. Add the section when the file has none.
   - **dropped:** `- [x] ❌ <the task> - Dropped: <the reason>`.
   - **debt:** make it a plain bullet with no box under `## Technical Debt` of `tasks.md`. A line that is already there only loses its box.
   - **gone:** for `unbuilt`, change the mark ✅ to ❌ and append `- Not built: <the reason>`. For `removed` and `replaced`, append the reason to the line. Leave a `missing` line as it is.
   - **stale:** close the check as `dropped`, per section 3 of `doc-status.md`.
   - **Two halves:** split the line into two, and apply one verdict to each.
   - **open:** leave the line as it is.
   - **superseded, all of it:** set the status, cancel each open task as `- [x] ❌ <the task> - Superseded by <feature>`, and add one line under the title of `implementation.md` that names the replacing feature. Close its open human checks the same way. Move and delete no folder. For a part, cancel only the tasks of that part.
   - **Human checks:** apply the sweep of section 3 of `doc-status.md` to each approved feature. The pick of step 8 replaces its limit of 10.
   - Then update the `**Progress:**` line and the phase counts. When the file counts in its own way, such as one line for eight tasks, keep that way and change the count by the boxes that changed. After that, set both `**Status:**` lines, and add one session note to `context.md`: `- /cleanup-docs: <old status and count> to <new status and count>`.
10. **Check the edits.** `git status --porcelain` shows new changes under `docs/` only. For each feature, the open boxes of the phases equal the `open` verdicts, no text is lost, and the progress line moved by the boxes that changed. Fix a mismatch.
11. **Roll up.** Run `/update-epic <epic>` for each epic that changed, then `/update-master` once.
12. **Summarize:** the features completed, superseded, and still open, the tasks ticked, the human checks moved and closed, each `gone` line, and the skipped features. Offer to file a bug for each `gone` line with the cause `missing`. Tell the user to review `git diff docs/` and commit.
