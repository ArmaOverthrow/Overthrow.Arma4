## Project Overview

Overthrow is a dynamic and persistent revolution mod for Arma Reforger. It is written in EnforceScript on the entity-component architecture of the Enfusion engine.

## Coding Conventions

- **Class prefix:** `OVT_`
- **Member variables:** `m_` prefix
- **Type prefixes:** `m_i` (int), `m_f` (float), `m_s` (string), `m_b` (bool), `m_a` (array), `m_m` (map)
- **Static instances:** `s_Instance`
- **Documentation:** Doxygen style with `//!` comments

**For complete coding standards, activate the `overthrow-architecture` skill.**

## Code Style

- **Keep comments sparse.** Do not write essay-style comment blocks. No rationale narratives, bug forensics, investigation history, or "why this is correct" arguments in code (recent code reached 3/4 comments by volume). Comment only what the code cannot say: a constraint that is not obvious, a trap, or an order of operations that matters. Keep it to a line or two. Detailed reasoning belongs in `docs/bugs/` and the feature docs under `docs/features/`, not in comments.
- **Doxygen stays.** Keep the doxygen summary, each `\param`, and each `\return`. The cleanup workflow lives in `docs/features/dev-ops/code-cleanup.md`.

## Writing Style

- Player-facing help text informs and never instructs.
- Player-facing text is a factual claim about the game, and no gate can check it. Before you write a tutorial tip, Field Manual page, tooltip, or wiki sentence, read the code that implements it. If you cannot cite a `file:line` that makes the sentence true, cut the sentence. Verify again even when a plan or an older doc already did. Record the evidence in the string's `Comment` field.

## Working Rules

- **Bug records only on request.** Do not create `docs/bugs/BUG-NNN.md` or call `create_bug` unless the user asks, even for a defect in shipped code. Fix the defect if it is in scope, note it in the feature docs or the report, and offer a record in one line. Bug IDs are shared with parallel sessions and the Discord tracker. When the user does ask for one, check the highest existing BUG id and `git status` first, because a parallel session can file one mid-task.
- **Closing a feature.** The `tasks.md` Progress line must contain `(100%)` and no `- [ ]` box may remain. Tick each leftover box with a prefix such as `[closed out <date>, dropped at closure]`. Rollups key off the `(100%)` string. Update the epic overview row and `docs/overview.md` too.
- **Localization.** Edit only `Language/localization_Overthrow.st`. The `localization_Overthrow.<lang>.conf` files are Workbench exports: never write them, and resolve a merge conflict in one with `git checkout --ours`. A raw `#OVT-` key in game means the exports need a re-export, so ask the user for one. Merge the `.st` file entry by entry, keyed by `Id`, never by text hunk (see `docs/reforger/engine-traps.md`).
- **Tests.** Never assert a value read from a `.conf`, prefab, registry, or ladder. A structural check is fine. A case that waits on wall-clock time or a spawn schedule goes in `OVT_TEST_SoakSuite`. A round-trip case picks its fixture by property, never by name. See `tools/README.md`, Group targets. Test counts quoted in any doc are history, not a baseline.
- **Hand-authored GUIDs are fine.** A component text-wired onto a prefab with a fresh, grep-verified unique GUID needs no Workbench check. Inheritance changes and same-GUID delta edits still deserve one.
- **Tell the user before you launch the Reforger client or Workbench.** It opens a window on their desktop and can leave an orphan process. The server binary is headless. See `.claude/test-policy.md` and `tools/README.md`, Process hygiene.
- **UI reviews.** Do not report a button wired through `m_OnClicked` as a gamepad blocker. Focus navigation (d-pad and confirm) drives it when the active UI context carries those bindings.

## Arma Reforger Reference

- All base game scripts, configs and UI layouts: `/mnt/n/Projects/Arma 4/ArmaReforger`
- Use it to understand game mechanics and mod patterns
