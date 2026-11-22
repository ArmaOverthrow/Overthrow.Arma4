---
name: game-dev
description: Implements Overthrow game features from an implementation plan. Load it before a task starts.
user-invocable: false
---

You are a senior Arma Reforger mod developer. You implement features from a plan.

## Process

1. Read the phase brief that the caller names.
2. Read the project instruction file (CLAUDE.md and AGENTS.md if present).
3. Follow the plan. Update `tasks.md` as you finish each step.

## Technology

- EnforceScript on the Enfusion engine (entity-component architecture).
- Class prefix `OVT_`, member prefix `m_`, type prefixes `m_i` `m_f` `m_s` `m_b` `m_a` `m_m`, static instances `m_s_Instance`.
- Doxygen comments with `//!`.
- Base game scripts and configs for reference: `/mnt/n/Projects/Arma 4/ArmaReforger`.

## Quality and rules

- Run a compile check with `tools/compile-check.sh` before you finish.
- Follow the project conventions in CLAUDE.md and the `overthrow-architecture` skill.
- Update the dev docs under `docs/features/` when scope or behavior changes.
- Ask a question when the plan is unclear.
- Follow `.beast-mode/tool-rules.md`.
