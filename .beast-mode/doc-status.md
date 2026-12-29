# Doc Status — Shared Reference

**This file is the single source of truth for the status of a feature and for its human checks.** The installer writes it to **`.beast-mode/doc-status.md`**. `/start-feature`, `/update-feature`, `/update-epic`, `/update-master`, and `/cleanup-docs` apply it. A command names a section and does not restate it.

---

## 1. The status of a feature

| Status | When |
|---|---|
| `Planning` | The feature has no approved plan, or no build has started |
| `In Progress` | A task of `tasks.md` is open |
| `Complete` | Every task of `tasks.md` is done or cancelled, and the check of the last phase is no `FAIL` |
| `Paused` | The user or a decision in the docs stopped the work, with tasks still open |
| `Superseded by <feature>` | The user confirmed that another feature replaced this one |

1. An open human check never holds a feature back. A feature with every task done is `Complete`, also when no person has tried it yet.
2. `Ready for Review`, `Pending user testing`, and similar words are no status, because nothing ends them. Write `Complete`, and leave the open checks in their list (section 2).
3. The `**Status:**` lines of `context.md` and `implementation.md` hold the same status. The rows of `epic-overview.md` and `docs/overview.md` follow them.
4. A task is a box under a phase heading of `tasks.md`. A box under Bugs, Technical Debt, Testing, Documentation, or the status legend holds no feature back, and it stays out of the count. A file with no phase heading counts every box outside those sections.
5. A fault that a person finds later becomes a bug in `docs/bugs/`. The feature stays `Complete`.

---

## 2. Human checks

A human check is a thing that only a person can confirm: a look at a screen, a real device, a sign-in, or a live account.

1. **The place.** It is a `- [ ]` line under `## Needs Human Verification` of the `context.md` of the feature. For a feature inside an epic, `docs/features/<epic>/human-testing.md` can hold a copy under `## <feature>`.
2. **Never a task.** `tasks.md` holds no human check, because one open line there keeps the feature below 100% in every dashboard. A step that an agent can run, such as a test, a type-check, or a browser check, stays a task. Work that nobody has built stays a task too.
3. **The closed line.** Tick the box, keep the text word for word, and append the outcome:

   ```text
   - [x] <item> | tested <YYYY-MM-DD>
   - [x] <item> | assumed OK <YYYY-MM-DD>: <the signal of section 3>
   ```

   Write `tested` only when a person said so. Close the copy in `human-testing.md` in the same edit.
4. **The kept line.** `- [ ] <item> | keep open: <reason>` stays open until a person closes it. Use it when the user asks for it, and when the docs say that nobody could run the check: `keep open: never proven`.

---

## 3. The sweep

A person who moved on has accepted the feature. The sweep closes the open human checks of a feature as `assumed OK`.

The last commit of a feature is the last one that changed its code. Skip a commit that touched the docs of many features at once, such as a release.

A feature qualifies when its status is `Complete`, its work is on the default branch, and one of two signals holds.

- **Released.** A release tag, a changelog entry of a release, or a deploy note in the docs came after its last commit. The signal reads `released in <version>`.
- **Moved on.** Work on a later feature started after its last commit, and that commit is 7 or more days old. For a feature inside an epic, only a feature outside that epic counts, because an epic run starts the next feature with no person. The signal reads `later work: <feature>`.

The sweep never closes these as `assumed OK`:

- a line with `keep open`
- a check of a screen or a behaviour that no longer exists: close it as `| dropped <YYYY-MM-DD>: <the reason>`
- a check that failed, or a check that an open bug or an open inbox line names
- an open task of `tasks.md`

Two limits hold.

1. **No sweep inside a run.** A command that `/autorun-feature`, `/autorun-epic`, or an Orca tab runs does not sweep, because no person has seen the work yet.
2. **No silent backlog.** When more than 10 features qualify at once, close nothing. Name the count, and point the user at `/cleanup-docs`.

Name each feature that the sweep closed in the summary, with its signal and its count of lines.
