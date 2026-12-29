---
name: autorun-epic
description: "Run a whole epic to completion: plan each feature, delegate each feature build to a fresh orchestrator agent, and collect a human testing list. It commits, fast-forwards the base branch, and pushes per feature. Usage: /autorun-epic <epic-name>"
argument-hint: "<epic-name>"
user-invocable: true
---

Build every feature of an epic, one at a time, in the Build Order of `epic-overview.md`. You are the conductor: you check, hold the plan questions, delegate each feature to a fresh `feature-orchestrator` agent, read its report, and do the git work. The orchestrator owns the feature loop, so you write no feature code, and you run no phase agent.

**Epic name:** the first argument of `$ARGUMENTS`, in kebab-case. With no argument, list every folder that holds an `epic-overview.md`, and ask the user to choose.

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
epic folders for bare names. The target of this command is an epic. Run its child features one at a time, in the build order of `epic-overview.md`.
If no epics exist in `docs/features/`, behave exactly as before.

## Rules

- Git: run no `git rebase`, no merge without `--ff-only`, and no command with `--force` or `--force-with-lease`. A merge that is not a fast-forward is a stop.
- Touch no shared or production environment: no deploy and no service restart. A local type-check, lint, test, or build is for verification only.
- Apply section 12 rule 12 of `.beast-mode/phase-handoff.md` to each user message of the run.
- Keep one report per feature in context, and no file content.
- A stop names the action in progress, the cause, and the smallest thing that the user must do.

## Process

### Step 1 — Check the preconditions

A failure ends the run.

1. `docs/features/<epic>/epic-overview.md` exists. Else point the user at `/plan-epic` or `/create-epic`.
2. The epic holds two or more feature subfolders. With one, point at `/autorun-feature <epic>/<feature>`.
3. Each subfolder holds `requirements.md` or `implementation.md`.
4. The `## Build Order` section names every subfolder.
5. **A resumed run:** `HEAD` is `feat/<epic>/<feature>` of this epic, so the last run stopped inside that feature. The base branch is `git config --get "branch.<branch>.autorun-epic-base"`, else the default branch of `origin`, else `main`, else `master`. The dirty tree is the resume point. `git rev-list --left-right --count <base>...<base>@{upstream}` must print `0	0`.
6. **A fresh run:** the base branch is the current branch. `git status --porcelain` must print nothing, and after `git fetch`, `git rev-list --left-right --count HEAD...@{upstream}` must print `0	0`.

### Step 2 — Build the run list

The run list is the Build Order minus each feature with a complete `tasks.md`. A resumed feature stays, and it goes first. Features that the Build Order marks parallel still run one at a time. Announce the base branch, the run list, and the skipped features. An empty list ends the run.

### Step 3 — Plan the first feature of the run list

Only when that feature holds no `implementation.md`: run `/plan-feature <epic>/<feature>` in the main thread. Its interview, its research choice, and its approach choice run as written. Ask no other planning question, and treat the finished plan as accepted. A stop answer ends the run with no git write.

### Step 4 — Build the current feature

- **4a.** Check out `feat/<epic>/<feature>`, and create it when it does not exist. Never recreate a branch. Record the base: `git config "branch.feat/<epic>/<feature>.autorun-epic-base" "<base-branch>"`.
- **4b.** Delegate to the `feature-orchestrator` agent. The prompt states six facts: the feature reference `<epic>/<feature>`; the branch name; the sentence "You are called by `/autorun-epic`"; the next feature of the run list, or `none`; the epic folder `docs/features/<epic>/`; and the base branch.
- **4c.** Wait for the report. One feature builds at a time.

### Step 5 — Read the report and act

The report holds eight sections: `Feature`, `Phases`, `Findings fixed`, `Needs human verification`, `Next feature draft`, `Open scope questions`, `Blockers`, and `Notes`. Act in this order:

- **5a. Blockers.** A blocker stops the loop: make no commit and no merge.
  1. Show the ask, and ask the user to choose: fix it and retry, or end the run.
  2. Before a retry, wait until no child agent of the last orchestrator runs. Then delegate the feature to a fresh orchestrator, from Step 4b.
  3. Never take the next feature with an open blocker.
  4. A blocker that names a medium inbox change runs section 12 rule 9 of `.beast-mode/phase-handoff.md` before the retry. A large change runs rule 10, and it ends the run.
- **5b. Needs human verification.** Append each item to `docs/features/<epic>/human-testing.md` (from `.beast-mode/templates/human-testing.md`), under `## <feature>`, as `- [ ] <item>`. Append only, and skip an item that the section holds.
- **5c. Git.** Run `git add -A`, `git commit -m "feat: <epic>/<feature>"` (the body follows the commit convention of the project instruction file), `git checkout <base-branch>`, `git merge --ff-only "feat/<epic>/<feature>"`, `git push`, and `git branch -d "feat/<epic>/<feature>"`. A failed merge or push is a stop, and it leaves the branch and the commit in place. A report that reads `Complete` above an incomplete `tasks.md` is a mismatch: commit, name it in the summary, and keep the feature for the next run.
- **5d. Open scope questions.** With `none`, accept the draft plan of the next feature. Else ask every question in one batched question, with the recommended option named, and edit the draft plan where an answer changes the scope. A draft that reads `not written` sends the next feature through Step 3.

### Step 6 — Take the next feature

Repeat Steps 4 and 5 for each feature of the run list. Keep one line per finished feature.

### Step 7 — Close the epic

Run `/update-epic <epic>`, then `/update-master`. Commit the docs on the base branch (`docs: <epic> epic rollup`), and push. Show the summary: the base branch, the commits, the findings fixed, one line per feature (built, skipped, or stopped with its cause), the notes, the path of `human-testing.md`, and each open inbox line. Name `/review-epic <epic>` as a next step for the user.

A second run of `/autorun-epic <epic>` resumes from the real state: the resumed feature of Step 1 first, then each feature with no plan or with an incomplete `tasks.md`.
