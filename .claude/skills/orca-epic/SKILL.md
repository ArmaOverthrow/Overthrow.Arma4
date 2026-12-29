---
name: orca-epic
description: "Run a whole epic to completion in Orca. A step script builds each feature of the Build Order on its own branch, one fresh agent tab per phase, and merges it into epic/<epic>. This tab ends its turn while a tab works. Usage: /orca-epic <epic-name>"
argument-hint: "<epic-name>"
user-invocable: true
---

Run a whole epic in Orca, one fresh agent tab per phase. This tab is the **conductor** of the run. `beast-mode orca next --epic <epic>` reads the docs, git, the run records, and the Orca state, and it prints the next step as one JSON action. You do that one action, and you call `next` again. The tabs do the work, so you run no phase, no git command, and no other Beast Mode command.

The script builds the features in the Build Order of `epic-overview.md`. Each feature builds on its own branch, `feat/<epic>/<feature>`, and the script merges that branch into `epic/<epic>`. The default branch does not move: the user merges `epic/<epic>`.

**Epic name:** the first argument of `$ARGUMENTS`, in kebab-case. With no argument, list every folder of `docs/features/` that holds `epic-overview.md`, and ask which one. With no such folder, end the run, and point the user at `/plan-epic` or `/create-epic`.

Run this command in an Orca agent tab, a terminal tab or a chat tab. Run every command from the project root.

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
epic folders for bare names. The target of this command is an epic: a folder that holds `epic-overview.md`. Pass the bare epic name to the step script. The script builds the child features in the Build Order of `epic-overview.md`. It builds the features of one Build Order item side by side when the `concurrent` setting of `.beast-mode/orca.json` allows it. A plain feature or an `<epic>/<feature>` reference stops with a pointer to `/orca-feature`.
If no epics exist in `docs/features/`, behave exactly as before.

You load no epic context, because each tab loads it. An argument that names a feature (an `<epic>/<feature>` reference, a plain feature, or a bare name that the fuzzy fallback finds inside an epic) ends the run before the first step, with a pointer to `/orca-feature <path>`.

## Process

1. Read `.beast-mode/orca-coordinator.md`. It holds the loop, the wake, the messages of the user, the answers, the backstop timer, the ask rule, the safety rules, and the end of a run. Follow it for the whole run.
2. In that file, `<target>` is `--epic <epic>`, so the first call is `beast-mode orca next --epic <epic> --fresh`. When the shell finds no `beast-mode`, use the absolute form of the CLI from the `## Notes` section of `.beast-mode/harness.md`, for every call of the run.
3. Do each action, until `next` gives `done` or `stop`. A wake after the end names `/orca-epic <epic>` as the command that continues the run.

## What differs in an epic run

- **Several tabs.** One `wait` action lists every running tab in `workers`. Show the `feature`, the `stage`, the `phase`, and the `worktree` of each one. Each tab after the first runs in its own worktree.
- **Tags.** A question starts with a tag that names its feature, such as `[editor/ux phase 2]`, or `[editor epic-docs]` for the epic docs tab. Keep the tag at the start of each question.
- **The inbox feature.** A note of the user goes into the inbox of one feature: `beast-mode orca note --feature <epic>/<feature>`, with no `--epic` flag. Use the feature that the message names. When it names none and more than one tab runs, ask which feature. Else use the `feature` of the last `start`, `wait`, or `close` action, and after the last feature, the last feature of the Build Order. When the run ends, name each line that you wrote while the epic docs tab worked, and the path of its inbox.
- **Git.** The script owns each branch, each commit, and each merge into `epic/<epic>`. Never rebase, push, pull, pass `--force` or `--no-verify`, or merge into the default branch. No `fix` and no user request lifts this rule. Resolve no merge conflict: the user does that on the lane branch, then runs `/orca-epic <epic>` again.
- **The end.** `done` prints the summary block. It names the uncommitted files, the worktrees, the human tests, and the merge into the default branch, which is the job of the user.

## The run order

`next` names each feature and each stage, and you choose none:

1. `branch` creates `epic/<epic>` from the default branch, or switches to it.
2. For each feature of the Build Order that is not merged yet: `branch` creates `feat/<epic>/<feature>`; the tabs of the feature run (a plan tab when it has no plan, one tab per phase with the verify and the fix tabs that `stages.verify` asks for, the review, the inbox, and a docs tab that runs `/update-feature`); `commit` makes the commit `feat: <epic>/<feature>`; and `merge` merges the lane into `epic/<epic>`, and adds the open human tests to `docs/features/<epic>/human-testing.md`.
3. A step with `after: "epic"` runs one time, before the epic docs.
4. An epic docs tab runs `/update-epic <epic>`, then `/update-master <epic>`.
