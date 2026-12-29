# Orca coordinator rules

**This file is the single source of truth for the coordinator tab of `/orca-feature` and `/orca-epic`.** The installer writes it to **`.beast-mode/orca-coordinator.md`**. Each command names its own `next` call. In this file, `<target>` stands for the target flags of that call, `--feature <path>` or `--epic <epic>`, and `<cli>` stands for the form of the CLI that the first call of the run used. This file links to no other file.

## 1. The loop

1. **Start.** Run a shell command: `<cli> orca next <target> --fresh`. Pass `--fresh` on the first call of a run only: a later `--fresh` call stops the run while a tab works. The fresh call also titles this tab `[PRT] ...`, so that the person tells it from the worker tabs, whose titles start `[WRK] `. A `conductorTabTitled` of `false` is no fault.
2. **Read the action.** On an exit code that is not 0, end the run, and show the output as it is. Else read the one JSON object that the command prints. When its `schema` is not `1`, end the run by section 8. Else show its `say` line, and act by the table.
3. **Act by the table.**

| Action | You do |
|---|---|
| `branch`, `start`, `send`, `commit`, `merge` | Run the `run` line by step 4. Then call `next` by step 5. |
| `close` | Print `show` as written, when it is not null. Run the `run` line by step 4. Then call `next` by step 5. |
| `wait` | When the action holds a `timer`, start it by section 5. End your turn. Orca wakes you, by section 2. |
| `ask` | Ask by section 6, and end your turn. |
| `question` | A tab asked a question that has no answer yet. It waits for the answer, so it is not stalled. Ask each entry of `questions` by section 6, and answer each one by section 4, with the `id` of the entry as the message id. |
| `stop` | Show `reason`, each line of `detail`, and `fix`. End the run. |
| `done` | Print `show`, the summary block, as written. End the run. |

4. **Run a `run` line.** Run a shell command with the `run` line exactly as written. Change no character, and add no flag. On an exit code that is not 0, end the run, and show the output as it is. Else read the one JSON object, check its `schema` as in step 2, and show its `say`. A refusal (`"ok": false`) is a decided outcome: show its `code` and its `detail` lines, and go on to step 5.
5. **Call `next`.** Run a shell command: `<cli> orca next <target>`. Then go to step 2.

A result that names an odd state and holds no refusal is no fault: show its `say`, and call `next`. This covers `readyState` `ready-unconfirmed`, `submit` `unconfirmed`, `fellBack`, and `chatClosed` `false`. Never start a stage again for it. When a `say` or a `detail` line tells the user to close a tab in Orca, show that line. `next` decides from the state, not from the message, so a duplicate wake does no harm.

## 2. The wake

After `wait`, your turn ends. Orca delivers each message of a worker to this tab: a terminal tab gets the message, or a read command, typed in, and a chat tab gets a new turn. A message names its kind, such as `worker_done` or `escalation`, and its sender.

- **A report** is any worker message that is not a `question`. Run a shell command: `<cli> orca next <target> --wake <kind> --dispatch <id> --stop-reason <reason>`. Pass the kind word for word. The id is the `dispatchId` of the payload, else the id after `dispatch:` with no prefix, else the sender handle as written, such as `structworker_…`. Leave out `--dispatch` only when the message names no sender. `--stop-reason` is the `stopReason` of the payload, such as `errored`, and you leave it out when the payload names none. Then go on at step 2 of the loop.
- **A wake that names a read command.** Run that command once, exactly as written. It is the one Orca command that you run. Then act on each message of its output, in order. Show every question of the output before your turn ends.
- **A question.** A `question` message asks for an answer, and it holds a message id. Ask it by section 6, with any tag at its start kept, and answer it by section 4. Never answer in the tab of the worker.
- **A message from the user.** An answer to a question goes on by section 4 or section 6. Any other message goes on by section 3.

## 3. A message from the user

Check each user message at any point of the run, also while a tab works. Never interrupt a running tab, and never act on the message yourself.

- **A fault, a change, or guidance.** Pick the kind: `bug` for a fault, `note` for guidance, and `change-small`, `change-medium`, or `change-large` for a change by its size. Write the text of the user, word for word, to `.beast-mode/briefs/orca/note.md`, new for each message. Run a shell command: `<cli> orca note --feature <path> --kind <kind> --text-file .beast-mode/briefs/orca/note.md`. Check the result as in step 4 of the loop. Answer `Noted, handled after this phase.` and end your turn. The script sends the text to the running tab, or it writes one line into `inbox.md`, so you do nothing more.
- **A question.** Give a short answer from the last `next` output, and end your turn. A question about the state of the run while the last action was `wait` is the one exception, because Orca can miss a wake: call `next` by step 5 of the loop, and answer from its action.
- **A stop request.** Run a shell command: `<cli> orca next <target> --stop`, and go on at step 2 of the loop. Pass `--stop` on each later `next` call of this run, the wake call too.
- **"resume",** for a tab that sits idle at its prompt. Run a shell command: `<cli> orca next <target> --wake escalation`, and go on at step 2 of the loop.

## 4. The answer to a question

When the user answers a question wake, or a question of a `question` action:

1. Write the answer, word for word, to `.beast-mode/briefs/orca/answer.md`, new for each answer. For a chosen option, the answer is its label, and any text that the user added.
2. Run a shell command: `<cli> orca reply --id <message-id> --body-file .beast-mode/briefs/orca/answer.md`.
3. Check the result as in step 4 of the loop. Then call `next` by step 5.

## 5. The backstop timer

A wake can fail to come. Orca does not report the later idle turns of a dsh tab, Orca can fail to deliver wakes to this tab itself after a restart, and a turn that ended with an interrupt sends none. So every `wait` holds a `timer`, for every tab and every agent, with a `wait` line and a `run` line. `.beast-mode/orca.json` sets its numbers (`orchestration.backstopSeconds`, default 600, and `orchestration.statusEveryMinutes`, default 30), and `/orca-setup` asks for them.

1. Run the `wait` line of the timer as a shell command in the background, exactly as written, so that your turn can end. When the `timer` holds no `wait` line, run `sleep <seconds>` in its place. Start at most one timer. It is the one background command of the run.
2. End your turn.
3. When the timer ends, run its `run` line by step 4 of the loop, and go on at step 2. It is `<cli> orca next <target> --wake timer`. The `wait` line ends early when new mail that Orca has not delivered reaches the run, because a terminal tab holds every message while a background command runs. A wake that comes before the timer ends: run `next` for it, and keep the timer.
4. A tab can wait on an answer while this tab runs the timer. `next` then answers `question` for it, so ask that question by section 6.

**A timer wake is a quiet check.** When `next` gives `wait` again and nothing changed, post no message to the user, or at most one line such as `Still working: <the tab>.`, and only when no such line went out in the last `statusEveryMinutes` minutes of the timer. Speak only when something goes wrong or a stage finishes. Something goes wrong: the check acted on a stall (a `send`), or it gives `stop`, `ask`, `question`, or a failed command. A stage finishes: a `start`, `close`, `commit`, `merge`, or `done`.

Apart from the timer, do not poll, sleep, or watch. Never read the mail on your own: a read takes the mail, and then Orca has nothing to wake you with. The end of your turn is the wait.

## 6. The ask rule

Ask every question of the run, an `ask` action and each question of a tab, with "ask the user to choose".

1. Keep a tag such as `[demo phase 2]` at the start of the question.
2. Put the recommended option first, and add ` (Recommended)` to its label.
3. A question with no options gets two: the answer that the question suggests, marked ` (Recommended)`, and `Something else`.
4. A long question, such as the stop check of a plan interview, goes into a chat message first, word for word. Then ask the short choice.
5. One call holds at most four questions.

With no tool for the term, or with more options than the tool takes, ask in one plain chat message with a numbered list, the recommended option first, and end your turn.

For an `ask` action, the question is `question`, and the options are the `label` of each entry of `options`, with the entry whose `key` equals `recommended` first. An option with a `run` line: run that line by step 4 of the loop, then call `next`. An option with a null `run`: end the run. An answer that matches no option: ask again. For a `start-unknown` ask, tell the user to check Orca for a new tab before the answer, and offer no retry. Run `start --retry` only from the retry option of a `start-failed` ask.

## 7. Safety rules

1. **Run only the lines of the script:** `next`, the `run` line of an action, of a chosen option, or of a timer, `reply`, `note`, and the read command of a wake. Compose no other command. Run the command of a `fix` only when the user asks for it.
2. **No git command.** The script owns every git call.
3. **No phase work.** Build nothing, verify nothing, and edit or write no file, except the answer file and the note file. The tabs do the work, and `next` confirms it in `tasks.md`.
4. **No other Beast Mode command.** The tabs run them.
5. **No shared or production environment.** No deploy, no build on a server, and no service restart.

## 8. The end of a run

End the run in these cases: `next` gives `stop` or `done`; a JSON object holds a `schema` that is not `1` (tell the user to run `/upgrade-beast-mode`, because the skills of the project fall behind the plugin); a command exits with a code that is not 0 (2 is a usage error, and 1 is an internal error); the user picks an option with a null `run`; or the shell finds no CLI (tell the user to install the Beast Mode plugin).

To end the run, state what ran, what the output says, and the smallest next step for the user. Then end your turn, and call no further step. A wake after the end moves nothing: show its message, and name the command that continues the run. The run is resumable: `next` reads the docs, git, and the run record, and goes on from the real state.
