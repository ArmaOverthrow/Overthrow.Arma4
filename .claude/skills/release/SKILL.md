---
name: release
description: "Use when preparing, checking or finishing an Overthrow Workshop release: finding what is merged but not deployed, drafting patch notes, or tagging a published version. Usage: /release [version]"
---

# Release Overthrow to the Workshop

**Version:** `$ARGUMENTS` (optional, for example `1.5.4`)

A `v*` tag marks the commit that was published to the Workshop. Everything after the
last tag is undeployed. The user exports from Workbench and publishes. You find the
changes, check them, draft the notes, and tag.

If the user asks only what is undeployed, do Steps 1 and 2 and stop.

## Step 1 - Find the range

```bash
git fetch origin --tags
git status -sb
LAST=$(git describe --tags --match 'v[0-9]*' --abbrev=0 origin/main); echo "$LAST"
```

Workbench publishes the **working tree**, not `origin/main`. Report local commits that
are not pushed, commits to pull, and uncommitted changes to shipped files.

Version: use the argument. Without one, propose the next patch number, or the next minor
number for a large feature set, and let the user confirm it with the notes.

## Step 2 - Collect the changes

```bash
SHIPPED="AI Assets Configs Language Missions Prefabs PrefabsEditable Scripts Sounds UI Worlds addon.gproj thumbnail.png"
git log --no-merges --format='%h %as %an %s' $LAST..origin/main -- $SHIPPED ':!Scripts/Game/Tests' ':!Configs/Tests'
git diff --stat $LAST origin/main -- $SHIPPED ':!Scripts/Game/Tests' ':!Configs/Tests'
git rev-list $LAST..origin/main > /tmp/release-range
gh pr list --state merged --base main --limit 100 --json number,title,author,mergeCommit \
  --jq '.[]|[.mergeCommit.oid,.number,.author.login,.title]|@tsv' | grep -Ff /tmp/release-range
gh pr list --state open --json number,title,author --jq '.[]|[.number,.author.login,.title]|@tsv'
```

The log lists the commits that touch shipped files. The diff is the net change: use it to
find a change made inside a merge commit, which the log hides. The PR list gives the
contributors. A commit outside the log that is not a merge is docs or tooling: leave it out.

Read the diff of each commit that you will describe. A commit subject is not evidence. For
a translation commit, the languages it changed are enough.

## Step 3 - Check readiness

Run both, in parallel:

```bash
tools/compile-check.sh
python3 tools/check-localization.py
```

- Compile exit 2 is "could not determine". Never report it as a pass.
- A localization `error:` blocks the release unless the user accepts it. A stale string
  needs a re-export: the user closes the string table without saving, reopens it, and
  builds the runtime tables. Never write a `Language/*.conf`, and never copy one into
  place with a shell command.
- Both tools check the working tree, so Step 1 must show it matches `origin/main`.
- For each feature or bug whose shipped code changed, read its docs under `docs/features/`
  or `docs/bugs/`. List the open manual checks (often "Needs human verification"). Drop an
  item that the repo shows is done. For a change with no docs, propose one short check.
- `tools/run-tests.sh` opens a game window. Offer it, and run it only on a yes.

## Step 4 - Report and draft the notes

Report in this order: the working tree state and check results, the blockers, the manual
checks, open PRs that could go in, then the notes in a code block. Put missing contributor
mentions and changes you left out below the block.

```
<@&1219211499768250478>

**v1.5.4**
- NEW: <a feature players will notice> (Thank you to <contributor>)
- Added: <a smaller addition, or an admin command or server option>
- Changed: <different behaviour>
- Fixed: <the symptom the player saw>

**Localization**
- Updated German translation (Thank you to <@723216088384536697>)
```

- Leave out a section or prefix that has no entries.
- Write each line as what the player sees, not what the code does. Each line must be true
  of a diff you read.
- Credit every contributor who is not the maintainer (`aaronstatic`, `armazac`). Look up
  the PR author in `contributors.json` beside this file. If the name is not there, use the
  GitHub name and tell the user. Add a mention only when the user gives it.
- Leave out a fix for a bug that never shipped, and a fix that has not reached the exports.

## Step 5 - The user publishes

Stop here. The user does the export, the manual checks and the Workshop upload. Continue
only when they say that the version is live.

## Step 6 - Tag the published commit

Run `git fetch origin --tags`, `git status -sb` and `python3 tools/check-localization.py`
again. The export can change files after your first check.

- Uncommitted or unpushed changes to shipped files: they were probably published. Show
  them and ask how to land them (`main` has a pull request rule that the maintainer's push
  bypasses). Tag after they land.
- New commits on `origin/main` since Step 3: ask which commit was published.

Then tag that commit:

```bash
git tag -a v1.5.4 <sha> -m "v1.5.4"
git push origin refs/tags/v1.5.4
```

Never move or delete a pushed tag unless the user asks.

## Step 7 - Post the notes

The maintainer usually posts the notes from their own account. Read
`#reforger-patch-notes` (`992700839661674606`) first. If the version is there, the release
is finished.

If it is not, show the final text and ask if you should post it. The post pings a role and
comes from the bot account. Post only on a yes for that exact text. Discord limits a
message to 2000 characters, so split longer notes at a section heading.
