---
name: suggest-epic
description: "Suggest the next epic to develop based on project state, mission statement, and technical design. Usage: /suggest-epic"
user-invocable: true
---

Suggest the epic to build next, from the state of the project. An epic is a group of related features that together deliver one coherent part of the system. This command writes `epic-requirements.md` for the pick, and `/plan-epic` plans the epic.

## Harness

This command runs on any agent harness. Read `.beast-mode/harness.md` first.
It maps the neutral terms in this command to the tools of this harness.
Terms include: ask the user to choose, delegate to an agent, search the web,
and the harness skills directory. Use the mapped tool. Do not use a tool name
from another harness.

## Epic awareness

This command is epic-aware. It takes no feature argument, but when surveying the project it must understand epics: read `.beast-mode/epic-resolution.md` for the rules, and detect epics by `epic-overview.md`.
When reading existing features, treat each **epic** as a unit — an epic directory has no `implementation.md` of its own, so read its `epic-overview.md` (purpose, Features table, build order, status) and descend into its child feature subfolders. A suggestion is always a **new top-level epic**. It never names a feature inside an existing epic, and it never nests an epic inside an epic.
If no epics exist in `docs/features/`, the survey reads plain features only, and the suggestions stay new top-level epics.

## Process

1. **Read the project:** `docs/overview.md` first (it tracks every feature and epic), the project instruction file, `docs/mission-statement.md`, `docs/technical-design.md`, the plans in `docs/features/`, and the source directories. Note a missing mission statement or technical design, and suggest that the user writes one.
2. **Find the current phase** of the project from the project instruction file or the technical design, else judge its maturity from what exists. Check each feature doc against the code: a plan is not a build.
3. **Pick the candidates.** An epic candidate is a part of the system that needs two or more features. A need that one feature covers belongs to `/suggest-feature`, and so does a new feature in the area of an existing epic. Pick by dependencies, by cohesion (one purpose, one area of the code, one user outcome), by the current phase, and by the mission.
4. **Research,** only when the next step depends on outside context, such as what comparable products offer. Ask the user to choose first: run deep research (the `/deep-research` command when the harness has it, else a web search), or suggest from the project alone.
5. **Present two to four suggestions:** the current phase, what exists (an epic as one item), then two lines per suggestion (a kebab-case name with one sentence, then the kebab-case names of two to five likely child features), the recommended one with its reason, and each dependency order. Add no implementation detail. The feature list is a first draft: `/plan-epic` settles the set and the build order.
6. **Ask the user to choose** a suggestion. For the pick, create `docs/features/<epic-name>/`, and write `epic-requirements.md` after `.beast-mode/templates/epic-requirements.md`, with `**Created:**`, `**Phase:**`, and the sections Overview, Requirements, Planned Features (each with a one-line description and its ordering reason), Dependencies, and Out of Scope. Write no `epic-overview.md` and no feature subfolder: `epic-overview.md` is the epic marker, and `/plan-epic` writes both. Then name `/plan-epic <epic-name>`. When the user asks for more on a suggestion, expand it in three to five sentences, and ask again.
