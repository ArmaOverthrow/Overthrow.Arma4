---
name: review-pr
description: "Independent review of PR changes - either an open GitHub PR or local uncommitted work about to become one. Usage: /review-pr [PR-number]"
argument-hint: "[PR-number]"
user-invocable: true
---

Review a pull request as a second opinion: an open GitHub PR, or the local changes that are about to become one.

**PR number:** `$ARGUMENTS`. A number, with or without `#`, means GitHub-PR mode. No argument means pre-submit mode. For anything else, ask which mode the user wants.

## Harness

This command runs on any agent harness. Read `.beast-mode/harness.md` first.
It maps the neutral terms in this command to the tools of this harness.
Terms include: ask the user to choose, delegate to an agent, search the web,
and the harness skills directory. Use the mapped tool. Do not use a tool name
from another harness.

## Epic awareness

This command is epic-aware. `$ARGUMENTS` here is a PR number, not a feature — but when this review maps changed files back to feature docs (deferring findings to `pr-notes.md`, deriving a PR branch name), read `.beast-mode/epic-resolution.md` and apply its rules: a feature affected by the diff may live **inside an epic** at `docs/features/<epic>/<feature>/`, not at the top level.
If no epics exist in `docs/features/`, behave exactly as before.

## Context gate

This review is a second opinion, so it needs a session with no earlier work in it. When this conversation holds more than this command, tell the user to run `/clear` and then `/review-pr` again, and stop.

## GitHub-PR mode

1. **Clean tree.** `git status --porcelain` must print nothing. Else show the changes, and ask the user to choose: commit them yourself, let me commit them (I draft the message, and you approve it), stash them, or cancel.
2. **Fetch the PR:** `gh pr view <N> --json title,body,headRefName,baseRefName,state,additions,deletions,changedFiles,commits,author,url`. For a merged or a closed PR, ask whether to go on.
3. **Check out the branch:** `git fetch origin`, `git checkout <headRefName>`, and `git pull --ff-only origin <headRefName>`. On a failure, report it, and stop.
4. **Review the diff** against `<baseRefName>`. Read each new file in full. Look first at migrations, new dependencies, auth and session code, the API surface, input validation, new environment variables, and tests.
5. **Verify the build** with the verification command of the project instruction file or of the README, else with the type-check and the tests of the stack. Record PASS, FAIL, or SKIPPED for each check. A failed build is a blocker finding.
6. **Present the findings,** numbered across the sections Blockers, Security, Architecture, Test coverage, and Smaller issues. Each finding holds a headline, `file:line`, the impact, and a fix. Show the scope of the PR and the build results above them. A clean PR gets no padded finding. Ask which numbers to post as PR comments: some, all, or none. Post nothing before the answer.
7. **Post** each chosen finding with `gh pr comment <N> --body "<headline, file:line, impact, suggested fix>"`.
8. **Save the rest** to `pr-notes.md` of the feature whose `context.md` Key Files match the changed paths, else to `docs/pr-notes.md`. Append a section `## Items from PR #<N> review — <YYYY-MM-DD>`. Ask whether to commit the notes onto the PR branch.
9. **Reply** with the comment URLs, the notes files, and the PR URL.

## Pre-submit mode

1. **Read the local state:** the branch, the uncommitted changes, and the diff against `origin/main` or the default base. The uncommitted changes are part of the review.
2. **Review** as in steps 4 and 5 above, and leave out style and naming nits. Report what blocks the PR, what is unsafe, and what the author would want to know before others read it.
3. **Present the findings,** and ask which numbers to fix: some, all, or none. Edit a simple fix yourself. Delegate a larger fix to the dev agent of the domain, and a major refactor to its `*-advanced` agent. Run the verification again after the fixes.
4. **Branch.** A PR branch is named `feat/<feature-name>`, or `feat/<feature-name>/<short-description>` for an extension, or `feat/<epic>/<feature>` inside an epic. Take the feature name from the feature whose Key Files the diff touches, else ask. When the work sits on `main`, `master`, or `develop`, create the branch from `HEAD`. Reset the default branch only after the user confirms. When `origin/main` moved ahead, rebase the PR branch, and stop on a conflict.
5. **Open the PR.** For uncommitted changes, draft a commit message, and ask the user to approve it. Push with `git push -u origin <branch>`, and run `gh pr create` with a summary and a test plan.
6. **Reply** with the findings fixed and deferred, the branch, and the PR URL.

Force-push, reset, and discard nothing without the confirmation of the user. With no `gh`, or with no login, tell the user to run `gh auth login`, and stop.
