---
name: orca-feature
description: "Run a feature to completion in Orca, one fresh agent tab per phase. A step script decides each step, and this tab ends its turn while a phase tab works. Epic-aware. Usage: /orca-feature <feature-name | epic/feature>"
argument-hint: "<feature-name | epic/feature>"
user-invocable: true
---

Run a feature in Orca, one fresh agent tab per phase. This tab is the **coordinator** of the run. `beast-mode orca next` reads the docs, git, the run record, and the Orca state, and it prints the next step as one JSON action. You do that one action, and you call `next` again. The tabs do the work, so you run no phase, no git command, and no other Beast Mode command.

**Feature name:** the first argument of `$ARGUMENTS`, in kebab-case, or `<epic>/<feature>`. With no argument, list the features whose `tasks.md` holds an open task, and ask which one.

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
epic folders for bare names, and pass the nested `<epic>/<feature>` path to the step script when the target is a feature inside an epic. For a bare epic name, ask which child feature to run, or run `/orca-epic <epic>` for the whole epic.
If no epics exist in `docs/features/`, behave exactly as before.

`<path>` below is the resolved feature path. Announce a fuzzy-resolved `<epic>/<feature>` before the first step. You load no epic context, because each tab loads it. For a bare epic name, list the child features, and ask which one to run: recommend the first one of the Build Order that is not done, and offer "run the whole epic" last. The whole epic runs through `/orca-epic <epic>`, in place of this run.

## Process

1. Read `.beast-mode/orca-coordinator.md`. It holds the loop, the wake, the messages of the user, the answers, the backstop timer, the ask rule, the safety rules, and the end of a run. Follow it for the whole run.
2. In that file, `<target>` is `--feature <path>`, so the first call is `beast-mode orca next --feature <path> --fresh`. When the shell finds no `beast-mode`, use the absolute form of the CLI from the `## Notes` section of `.beast-mode/harness.md`, for every call of the run.
3. Do each action, until `next` gives `done` or `stop`. A wake after the end names `/orca-feature <path>` as the command that continues the run.

## The stages

`next` names each stage in its `start` action, and you choose none:

1. **`plan`,** only for a feature with no plan. A plan tab runs `/plan-feature`, then `/start-feature`. It sends each question of the plan interview to you as a `question` message, so the user answers in this tab.
2. **`phase`,** once per phase. A phase tab builds the phase by `.beast-mode/phase-handoff.md`. A verify tab runs when `stages.verify` names another agent than the agent of the phase. A `FAIL` starts a fix tab, with at most three fix rounds before an ask. The phase commits only after `PASS`. The `close` action of a phase holds the slice block in `show`.
3. **`review`,** after the last phase, unless `stages.review` is `false`.
4. **`inbox`,** only when `inbox.md` holds an open line.
5. **`docs`:** `/update-feature`, `/update-epic`, and `/update-master`.
6. **`step`:** one configured command of `orchestration.steps`, in its own tab, with a verdict.

`.beast-mode/orca.json` holds the settings, and `/orca-setup` writes them. The script commits only at a cadence point of that file, and it never pushes.
