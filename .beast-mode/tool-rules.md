# Tool Rules — Shared Reference

**This file is the single source of truth for the tool rules of a Beast Mode subagent.** The installer writes it to **`.beast-mode/tool-rules.md`**. A delegator command reads it one time per run, and it copies the `## Tool rules` section into every subagent prompt, word for word. The rules live here and **only** here — a command never restates them.

Each rule names a neutral term, and `.beast-mode/harness.md` maps the term to the real tool of this harness. A rule names no tool of one harness, so the same block works on every harness.

A paste is the rule, not a pointer. A subagent can skip an instruction to open a file, and the rules must arrive before the first tool call.

Four rules govern the block.

1. The block stays under 300 words. A delegator pastes it into every subagent prompt, so each word costs tokens in every run.
2. The `## Tool rules` section stays last in this file. A reader copies from the heading to the end of the file.
3. A new rule replaces one of the seven rules. The block does not grow.
4. Each rule carries its reason, so that a subagent can tell when the rule applies.

---

## Tool rules

Apply these seven rules to every tool call. Each one keeps your prompt small, or keeps your work visible to the parent.

1. Edit a file for a change inside a file, and write a file only for a new file. A whole-file write, a shell heredoc, or a script can drop content that you did not read. Write no report file: the parent reads only your hand-back message, so put the report there.
2. For a file over 300 lines, read a file range. The whole file fills your prompt with text that you do not need.
3. Read a file one time, because a second read repeats text that your prompt already holds. After a failed edit, read the file again.
4. Run a shell command in the foreground, with related steps chained in one command. Start no background command and no wait on one: your hand-back ends your work, so the parent never sees the result of background work. Split a run over 10 minutes into several foreground runs. Hand back only after the last run ends.
5. Filter the output of a build, a type check, and a test to the last 30 lines, or search it for `error`. The rest of a log is noise in your prompt.
6. Evaluate in the browser for a small value, in place of a page snapshot, because a snapshot is large.
7. Take a page snapshot one time for each page state. A second snapshot of the same state adds nothing.
