---
name: create-epic
description: "Group existing prefixed features into an epic (move + un-prefix + rewrite references) with a mandatory preview/confirm. Usage: /create-epic <epic-name> <prompt>"
argument-hint: "<epic-name> <prompt>"
user-invocable: true
---

Create an epic from existing features: move the feature folders into `docs/features/<epic-name>/`, drop the shared prefix of their names, rewrite every reference to the old names, and fold their rows of `docs/overview.md` into one epic row. For an epic with no existing feature, use `/plan-epic`.

**Epic name:** the first argument of `$ARGUMENTS`, in kebab-case. **Prompt:** the rest of `$ARGUMENTS`, what the epic covers. With no argument, ask for both.

The moves and the rewrites are hard to reverse. Steps 1 to 3 read and compute only, and nothing changes before the user confirms the preview of step 4.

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
epic folders for bare names, and the target is the epic itself; if a target that is already an epic is passed to `/create-epic`, error clearly instead of nesting.
If no epics exist in `docs/features/`, behave exactly as before.

Apply section 5 of `.beast-mode/epic-resolution.md`, the reference-rewrite convention, in steps 3 to 5.

## Process

1. **Check the target.** When `docs/features/<epic-name>/epic-overview.md` exists, the target is an epic already: stop, and point the user at `/plan-epic <epic-name>` or `/update-epic <epic-name>`. A plain feature at `docs/features/<epic-name>/` is a collision for step 3.
2. **Find the candidates:** the folders named `<epic-name>-*`, and the features whose purpose fits the prompt (mark these as theme matches). Skip a folder that is an epic. Read the `context.md` of each candidate, and note whether it belongs. With no candidate, point the user at `/plan-epic`, and stop.
3. **Compute the plan.**
   - **Moves and names.** `docs/features/<old-name>/` moves to `docs/features/<epic-name>/<new-name>/`. The new name drops the leading `<epic-name>-`. A theme match keeps its name.
   - **Flags.** A collision: two candidates get the same new name, or the name exists under the epic. An over-generic name: `base`, `core`, `ux`, `api`, `common`, `shared`, `utils`, `main`, and the like.
   - **References.** Run `grep -rn "<old-name>" . --exclude-dir=.git` for each old name. Treat the name as a whole token, so that `editor-base` does not match `editor-base-extras`: mark such a hit SKIP. A path reference becomes `<epic-name>/<new-name>`. A bare reference becomes the new name where it is clear, else the path form.
   - **Master overview.** The rows of `docs/overview.md` to remove, one per absorbed feature, and the one epic row to add, with the rollup status and a one-line summary. The same for `docs/feature-status.md` when it exists.
4. **Preview and confirm.** Show the whole plan in one block: the moves and the renames, each flag, each reference hit with its file, its line, and its rewrite, the master rows, and the totals. Then ask the user to choose: confirm and apply, adjust names, adjust scope, or cancel. Offer no confirm while a collision or an over-generic name is open. After an adjustment, compute step 3 again, and show the preview again.
5. **Apply,** in this order:
   1. Create `docs/features/<epic-name>/`.
   2. Move each feature with `git mv` (plain `mv` outside a git repo). When a move fails, stop, and report what moved and what did not.
   3. Rewrite the confirmed reference hits, one edit per hit, and the self-references inside the moved folders.
   4. Create `epic-overview.md` from `.beast-mode/templates/epic-overview.md`: the Purpose from the prompt, one Features row per feature with its real status and task count, the Build Order and the Integration notes from the docs of the features, the Master Overview Rollup, and "Last Updated".
   5. Create `epic-requirements.md` from `.beast-mode/templates/epic-requirements.md`, from the prompt and the absorbed features.
   6. Edit `docs/overview.md`: remove each child row, and add the epic row, one edit each. Never write the file again. With no such file, skip this step.
   7. Update `docs/feature-status.md` the same way when it exists.
6. **Report** what was applied, with counts, and name `/update-epic <epic-name>`, `/plan-epic <epic-name>`, and `/continue-feature <epic-name>`.
