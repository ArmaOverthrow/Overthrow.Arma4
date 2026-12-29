---
name: suggest-feature
description: "Suggest the next feature to develop based on project state, mission statement, and technical design. Usage: /suggest-feature"
user-invocable: true
---

Suggest the feature to build next, from the state of the project. This command writes `requirements.md` for the pick, and `/plan-feature` writes the plan.

## Harness

This command runs on any agent harness. Read `.beast-mode/harness.md` first.
It maps the neutral terms in this command to the tools of this harness.
Terms include: ask the user to choose, delegate to an agent, search the web,
and the harness skills directory. Use the mapped tool. Do not use a tool name
from another harness.

## Epic awareness

This command is epic-aware. It takes no feature argument, but when surveying the project it must understand epics: read `.beast-mode/epic-resolution.md` for the rules, and detect epics by `epic-overview.md`.
When reading existing features, treat each **epic** as a unit — an epic directory has no `implementation.md` of its own, so read its `epic-overview.md` (purpose, Features table, build order, status) and descend into its child feature subfolders. A suggestion may be a **new feature inside an existing epic** — present it as `<epic>/<feature>` and, if chosen, scaffold `docs/features/<epic>/<feature>/requirements.md`.
If no epics exist in `docs/features/`, behave exactly as before.

## Process

1. **Read the project:** `docs/overview.md` first (it tracks every feature), the project instruction file, `docs/mission-statement.md`, `docs/technical-design.md`, the plans in `docs/features/`, and the source directories. Note a missing mission statement or technical design, and suggest that the user writes one.
2. **Find the current phase** of the project from the project instruction file or the technical design, else judge its maturity from what exists. Check each feature doc against the code: a plan is not a build.
3. **Pick the candidates** by dependencies, by end-to-end value, by the current phase, and by the mission.
4. **Research,** only when the next step depends on outside context, such as what comparable products offer. Ask the user to choose first: run deep research (the `/deep-research` command when the harness has it, else a web search), or suggest from the project alone.
5. **Present two to four suggestions:** the current phase, what exists, then one line per suggestion (a kebab-case name and one sentence), the recommended one with its reason, and each dependency order. Add no implementation detail.
6. **Ask the user to choose** a suggestion. For the pick, create `docs/features/<feature-name>/`, or `docs/features/<epic>/<feature-name>/` inside an epic, and write `requirements.md` with `**Created:**`, `**Phase:**`, and the sections Overview, Requirements, Dependencies, and Out of Scope. Then name `/plan-feature <feature-name>`. When the user asks for more on a suggestion, expand it in three to five sentences, and ask again.
