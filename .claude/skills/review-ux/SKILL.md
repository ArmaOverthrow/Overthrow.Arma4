---
name: review-ux
description: "Run a comprehensive UX quality review -- flows, cognitive load, heuristics, and journey optimisation. Usage: /review-ux [scope]"
argument-hint: "[scope]"
user-invocable: true
---

Review the experience of the application: task flows, cognitive load, usability heuristics, and journeys. `/review-ui` covers the implementation (CSS, tokens, layout), and `/review-feature` covers code patterns.

**Target scope:** `$ARGUMENTS`: empty for every screen and key journey, a feature or a screen name, `journey:<name>` for one journey, or `live` to add the live audit of a running app.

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
epic folders for bare names, and operate across all of the epic's features when the target is an epic (aggregate findings, keep per-feature attribution).
If no epics exist in `docs/features/`, behave exactly as before.

An epic name: review the combined experience of its features (read `epic-overview.md` first), with one persona, the cross-feature flows as the journeys, one scorecard, and the feature name on each finding.

## Report first

This command reports, and the user picks what to address. Apply no change before the user picks it.

## Process

1. **Define the persona.** Write four lines: the persona (role, experience, frequency of use), the context of use, the two or three jobs to be done, and the constraints. Infer it from the codebase, and show it, so that the user can correct it. Ask when you cannot infer it. A finding that does not matter to this persona stays out of the report.
2. **Name the top five journeys** of the persona, by frequency, then by stakes. State each assumption.
3. **Score ten dimensions** from 1 (users cannot complete the task) to 5 (nothing to improve): task flow, Nielsen's heuristics, cognitive load, information architecture, visual hierarchy, microinteractions, error prevention and recovery, contextual relevance, efficiency, and journey optimisation. Read the screens and the components, and trace each journey. Check the empty, the error, the loading, and the interrupted state of each key screen.
4. **Keep a friction inventory:** a flat list of small papercuts, `F-001: <screen> -- <what costs the user> (<rough cost>)`, with no score.
5. **Number each dimension finding** `UX-N`, with a severity: CRITICAL (a core task cannot be done), HIGH, MEDIUM, LOW, or OPPORTUNITY. For a structural change, name one or two products that solve the same problem, and the pattern in one sentence.
6. **Name three or more things that work well,** with the reason for each.
7. **Run the live audit,** when asked, with the browser automation tool. Open a tab in a tab group of its own. The user signs in: type no password. Walk each journey and time each step, run a keyboard-only pass, and trigger the empty, the error, and the interrupted states. Close the tab when done. Stop a browser process that this audit started and left behind, and stop no browser that the user runs.
8. **Show the Findings Summary:** the persona, the scorecard (one row per dimension with its score and its key finding, and the overall average), the critical and the high findings (each with `file:line`, the impact on the persona, and the improvement), the quick wins, the friction inventory, what works well, the UX debt backlog (priority, ID, issue, dimension, effort, impact), and the live audit results.
9. **Ask what to address:** the critical issues, the quick wins, named `UX-N` or `F-N` items, one dimension, a redesign plan, or none. Wait for the answer.
