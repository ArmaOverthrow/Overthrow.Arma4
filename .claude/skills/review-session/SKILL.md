---
name: review-session
description: "Review a session log, not the code. Rank findings that each point to one step, and apply the ones you pick as a check, a rule, or a pointer. Usage: /review-session [session-id]"
argument-hint: "[session-id]"
user-invocable: true
---

Review the log of one session, not the code. `/review-feature` and `/review-pr` review the code. No other command calls this one.

**Session id:** `$ARGUMENTS`

## Harness

This command runs on any agent harness. Read `.beast-mode/harness.md` first.
It maps the neutral terms in this command to the tools of this harness.
Terms include: ask the user to choose, delegate to an agent, search the web,
and the harness skills directory. Use the mapped tool. Do not use a tool name
from another harness.

## Epic awareness

This command is epic-aware. It takes a session id, not a feature name, so it
needs no epic-reference resolution for `$ARGUMENTS`. Detect epics by
`epic-overview.md` only to resolve a feature path that the log names, as
`<epic>/<feature>`.
If no epics exist in `docs/features/`, behave exactly as before.

## Process

1. **Write the transcript.** Run a shell command: `beast-mode transcript <id> --out .beast-mode/briefs/review-session`, with the first word of `$ARGUMENTS` as the id. With no argument, leave the id out, and the CLI reads the current session. When the shell does not find the command, use the absolute form of the CLI from the `## Notes` section of `.beast-mode/harness.md`. Show the summary lines as they are. With no `Transcript:` line, show the note or the error, name `/token-report` as the command that lists the session ids, and stop. With no argument and `1 user messages` on the `Steps:` line, the session holds only this command: tell the user to run `/review-session <session-id>`, and stop.
2. **Delegate the review** to a fresh agent, on opus at the preset effort when the harness can set the model. Read no line of the transcript in this context. Send the prompt below, with the `## Tool rules` section of `.beast-mode/tool-rules.md`, the transcript path, and the summary lines in their slots.

   ```text
   <the ## Tool rules section of .beast-mode/tool-rules.md, word for word>
   (Source of the block above: `.beast-mode/tool-rules.md`.)

   You review one session log of this project. You do not review the code. You change no file. You cannot ask the user a question.

   Transcript: <the path of the Transcript: line>
   <the summary lines of step 1>

   Read the transcript in ranges of 300 lines or fewer. Read the project instruction file, and the check files of the project: the package manifest, the lint, test, and type-check configs, and the hook files. Read `.beast-mode/tool-rules.md` and `.beast-mode/phase-handoff.md`. For each path of the Features line, read `docs/features/<path>/inbox.md` and `context.md` when they exist. Read no source file for review. Ignore the steps from the last `/review-session` user message on.

   Ask these questions of the log.
   1. **Navigation.** How easily did the agent find the right files? Look for searches and reads before the first read of the file that the task needed. Route: pointer.
   2. **Checks.** Which error would a lint, a type-check, a test, or a pre-commit hook catch? Route: check. A project with no check at all is a finding. It points to the first step that changed a file.
   3. **Steering.** Which line of the project instruction file belongs in a check? A line that a check can hold is a finding when a step shows it. Route: check, then delete the line.
   4. **Rules.** Which judgement call belongs in `.beast-mode/tool-rules.md` or `.beast-mode/phase-handoff.md`? Route: rule.

   A finding points to one step: quote the step line word for word, with its number. A generic best practice is not a finding. HIGH: the mistake repeats at two or more steps, breaks the gate, or loses work. The no-check finding is HIGH. MEDIUM: one moment that costs five or more steps. LOW: one moment that costs fewer than five steps. Rank by severity, then by the steps that the moment cost, then by the step number. Return at most 8 findings, or `No finding.`. An inbox line of the session ties to the user step with the same text.

   Return each finding in this shape, and no other text.

   F<n> | <HIGH, MEDIUM, or LOW> | <navigation, checks, steering, or rules> | <pointer, check, or rule> | <the target file>
   Step: <the step line, word for word>
   Finding: <one sentence>
   Change: <the exact line, and the line that it replaces, or the check and the command that runs it>
   Inbox: <the inbox line, word for word, only when one ties to the step>

   When the log is too long to finish, return the findings that you have.
   ```

3. **Check and show the findings.** With `No finding.`, say so, and stop. Print the transcript line of each `Step:` number with one shell command, and drop each finding whose `Step:` line differs from it. Tell the user the count of dropped findings. Show the kept findings as the agent returned them, in rank order.
4. **Ask for the pick.** Ask the user to choose which findings to apply, with several choices allowed: the first four findings as options, and any other finding number, or `none`, as free text. With `none`, change no file, and stop.
5. **Apply each pick** in rank order, by the route of its first line. Skip a pick whose target line an earlier pick removed, and tell the user.
   - **Pointer.** Edit the project instruction file: replace the line that `Change:` names, or add the one line under the heading of the nearest topic. A pointer is one line that names a path and what the path holds.
   - **Check.** Delegate to the dev agent of the domain of the check, else to a fresh agent, one at a time. The prompt holds the `## Tool rules` section, the finding block, and these steps: add the check of `Change:` to the gate of the project; copy the mistake of the step into a scratch file, run the check, and see it fail; delete the scratch file; run the check on the tree, and see it pass with no source change; return `PASS` with the check command and the last lines of both runs, else restore every changed file, delete every added file, and return `FAIL` with the last 30 lines. Show the whole result. After a `PASS` of a steering finding, delete the line that the check replaces from the project instruction file. After a `PASS` of the no-check finding, add one pointer line that names the check command.
   - **Rule.** Edit only `.beast-mode/tool-rules.md` or `.beast-mode/phase-handoff.md`. In `tool-rules.md`, replace or reword one of the seven rules of `## Tool rules`, on one line, with its number. The section stays under 300 words and holds seven rules: count both after the edit, and restore the old line when a limit fails. In `phase-handoff.md`, add or reword one line in the section that `Change:` names. A new rule goes at the end of its list with the next number, and the count sentence of the section changes with it. Never edit section 13, add a section, or renumber a rule, because other text names a rule by its number. For any other change, change no file, and tell the user. After an edit that stays, tell the user: `<file> is a Beast Mode file. The next beast-mode upgrade keeps your edit and skips this file. Merge a new release of the file by hand.`
6. **Report** one line per applied pick, `F<n>: <route> <file> - <the change, in short>`, with the check command and its result under a check pick, and the upgrade note under a rule pick. End with the path of the transcript.
