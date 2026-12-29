---
name: orca-setup
description: "Set up the orchestration settings of /orca-feature and /orca-epic: which agent plans, builds, verifies, reviews, and writes the docs, how often a commit runs, and whether lanes run side by side. Writes .beast-mode/orca.json. Usage: /orca-setup"
user-invocable: true
---

Set up the orchestration settings of this project: which agent runs each stage of `/orca-feature` and `/orca-epic`. You find out what the machine can run, ask the questions, and write the `orchestration` object of `.beast-mode/orca.json`.

- `beast-mode orca detect` reads the machine and the settings file. It prints one JSON object.
- `beast-mode orca config --write <file>` writes the answers. The writer owns the file, keeps every other key, and refuses a bad value.

Change no other file, and run no other Orca command. Run every command from the project root.

## Harness

This command runs on any agent harness. Read `.beast-mode/harness.md` first.
It maps the neutral terms in this command to the tools of this harness.
Terms include: ask the user to choose, delegate to an agent, search the web,
and the harness skills directory. Use the mapped tool. Do not use a tool name
from another harness.

## Epic awareness

This command is epic-aware. It takes no argument and writes `.beast-mode/orca.json`
only, so it needs no epic-reference resolution and it reads no feature path.
If no epics exist in `docs/features/`, behave exactly as before.

## Process

1. **Detect.** Run a shell command: `beast-mode orca detect`. When the shell finds no `beast-mode`, use the absolute form of the CLI from the `## Notes` section of `.beast-mode/harness.md`, for every command. On an exit code that is not 0, show the output, and end the run. When the `schema` of the object is not `1`, tell the user to upgrade Beast Mode, and end the run. Else show its `say` line.
2. **Stops.** On the first one that applies, show the text, and end the run with no write.
   - `orca.found` is false: show each line of `orca.detail`, and tell the user to install Orca.
   - `usable` is empty: list each entry of `harnesses` with its `command`, its `onPath` value, and its `hint`. Tell the user to run `beast-mode install <harness>`, and to put the command on `PATH`.
   - `config.state` is `invalid`: show `config.file`, and the `code` and the `at` path of each entry of `config.problems`. The writer refuses an invalid file, so the user fixes or deletes it.

   An `orca.running` of false is a warning only: the settings are written now, and a run needs the app.
3. **Show the current state:** the settings file and its state, the usable agents, the command of each harness, each variant (its launch, model, effort, and harness), the surface of each agent with its source (`surfaceFrom`), the six stage values, `commit`, `concurrent`, the backstop timer, the status cadence, and the step round cap. Take the values from `config.resolved` when `config.hasOrchestration` is true, else from `suggested.stages` (name `suggested.source`) and the defaults of `numberSettings`. Show each `hint`, `dshChat.hint`, and each line of `orcaSettings.detail` when `orcaSettings.state` is not `read` or `none`. Commands, variants, `surface`, `model`, and `effort` are hand edits of `agents`: ask no question about them.
4. **Ask,** with "ask the user to choose". Put the current value first, else the suggested value, marked as recommended. Offer only names of `usable`, and ask also when it holds one name.
   - **Call 1:** Plan (the agent that runs `/plan-feature` and `/start-feature`), Build (`implement`), Verify (the same name as the agent of a phase means no separate verify tab), and Review (a usable name, or `off`).
   - **Call 2:** Advanced build (`implementAdvanced`, for a phase with an `**Agent tier: ADVANCED**` line; the Build answer first), Docs (the Build answer first), Commit (`phase` or `feature`), and Concurrent (`true` or `false`).
   - **Call 3:** the backstop timer in seconds (`backstopSeconds`, default 600), the status line cadence in minutes (`statusEveryMinutes`, default 30), and the step round cap (`stepRoundCap`, default 3). The user may type a whole number: check it against the `min` and the `max` of `numberSettings`.
5. **The steps round.** A step is one command that a worker tab runs at a point of the run, and that writes a verdict. Suggest at most 16 lines: the current lines of `config.orchestration.steps` first, then the entries of `projectSkills` that review or check work, the commands that the user added to an edited autorun (`editedAutoruns[].added`), and the Beast Mode review commands that fit the project. A line holds `after` (`phase`, `feature`, or `epic`), `command` (it starts with `/`, on one line of at most 200 characters, with the tokens `{feature}`, `{phase}`, or `{epic}` that its point allows), and `agent` (a name of `usable`; recommend the Review agent). Ask with one multi-select call, the current lines first, plus the option `no steps`. Check a line that the user writes by hand against these rules.
6. **Write.** Write `.beast-mode/briefs/orca-setup/orchestration.json`, with only the `orchestration` object:

   ```json
   {
     "stages": { "plan": "claude", "implement": "dsh", "implementAdvanced": "dsh", "verify": "dsh", "review": "claude", "docs": "dsh" },
     "commit": "phase",
     "concurrent": true,
     "backstopSeconds": 600,
     "statusEveryMinutes": 30,
     "stepRoundCap": 3,
     "steps": [{ "after": "feature", "command": "/review-ux {feature}", "agent": "claude" }]
   }
   ```

   `review` is `false` for the answer `off`. The writer replaces the whole object, so always include `steps`, as `[]` for no line. Then run a shell command: `beast-mode orca config --write .beast-mode/briefs/orca-setup/orchestration.json`. `"ok": false` is a refusal: show its `say`, its `detail`, its `code`, and its `problems`, and offer to ask the questions again. Do not retry the same patch. `"written": true` is a success: show its `say`, and the new `resolved` values.
7. **Next commands.** Tell the user to commit `.beast-mode/orca.json`, so that the team shares the settings, and name `/orca-feature <feature>` and `/orca-epic <epic>`.
