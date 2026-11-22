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
- **Write comments in Simplified Technical English.** See Writing Style below. The doxygen summary, each `\param`, and each `\return` stay. The cleanup workflow and the comment scorer live in `docs/features/dev-ops/code-cleanup.md`.

## Writing Style

All prose that a person reads follows ASD-STE100 Simplified Technical English, through the `asd-ste100` skill. This covers docs, bug records, feature docs, commit messages, code comments, in-game help text, wiki pages, and the final report of an agent. It does not cover code, identifiers, or command syntax.

- Activate the skill before you write prose.
- Flavored mode is the default. Use strict mode for error messages, runbooks, and safety text.
- Lint a doc before you finish it: `python3 ~/.claude/skills/asd-ste100/scripts/ste-lint.py --fail-over 2.5 <file>`. Fix the reported categories, then lint one more time. Report the score with the file.
- No em dashes. The linter counts them as a slop marker.
- Player-facing help text keeps its own tone rule: it informs and never instructs. That rule wins over the imperative form that STE prefers.

## Arma Reforger Reference

- All base game scripts, configs and UI layouts: `/mnt/n/Projects/Arma 4/ArmaReforger`
- Use it to understand game mechanics and mod patterns
