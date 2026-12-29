# Agent Structure - Creating Sub-Agents

An agent is a markdown file with YAML frontmatter, in the harness agents directory. On a harness with no agents directory, the agent file is a flat skill in the harness skills directory.

**Claude Code reference:** https://docs.claude.com/en/docs/claude-code/sub-agents

---

## Frontmatter

```markdown
---
name: your-agent-name
description: When to use this agent
tools: Read, Write, Edit, Bash, Glob, Grep
model: sonnet
effort: high
color: green
---

The prompt body goes here.
```

| Field | Required | Purpose |
|-------|----------|---------|
| `name` | **Yes** | Unique identifier (lowercase, hyphens) |
| `description` | **Yes** | When to use this agent |
| `tools` | No | The tools of the agent. Grant only what its job needs |
| `model` | No | The model of this agent. The role sets the value: `sonnet` for a standard dev agent, `opus` for every other Beast Mode role |
| `effort` | No | The reasoning effort of this agent: `medium`, `high`, or `xhigh`. Beast Mode setup and Beast Mode upgrade write this value from the effort preset below |
| `color` | No | Status line color: **white** for planners, **blue** for frontend and CLI devs, **green** for backend devs, **red** for reviewers, and another colour for the rest |

---

## Model & Effort Policy

The user selects one of three effort presets at `/install-beast-mode` or at `/upgrade-beast-mode`. That one value sets the effort of every agent. The role sets the model.

| Agent role | Model | Why |
|------------|-------|-----|
| **solution-architect** | `opus` | The plan carries the load of the whole feature |
| **Standard dev agents** (`frontend-dev`, `backend-dev`, `ml-dev`, `dev`, …) | `sonnet` | The plan holds the design decisions, so `sonnet` builds at a lower cost |
| **Advanced dev agents** (`frontend-dev-advanced`, …) | `opus` | For a major refactor, an integration-heavy phase, or a high-risk phase. `/proceed-advanced` uses these agents |
| **Review and evaluation agents** | `opus` | A weak reviewer approves weak work |

| Preset | Effort of every agent |
|--------|-----------------------|
| `Max` | `xhigh` |
| `High` (default, recommended) | `high` |
| `Medium` | `medium` |

---

## The prompt body

An agent body holds what the agent cannot work out from the code: the process of its job in the workflow, and the facts of the project. Keep it short.

- **Process.** Where its task comes from (the phase brief that the caller names), which docs it updates, and what it returns.
- **Project facts.** The commands of the project for the type check, the lint, the tests, and the build, and each constraint that no config file states.
- **Tool rules.** One line that names `.beast-mode/tool-rules.md`. The caller pastes its rules into the prompt.

Leave these out: a role statement such as "You are a senior developer", coding advice, and a rule that the compiler, the linter, or a test of the project already enforces. A model works these out from the code and the project config, and an extra rule costs attention.

One agent has one job. An advanced agent holds the same body as its standard agent: only the name, the description, and the model differ.

---

## Example: a standard dev agent

```markdown
---
name: frontend-dev
description: Builds the frontend tasks of a phase from its brief. Use after an implementation plan exists.
tools: Read, Write, Edit, Bash, Glob, Grep
model: sonnet
effort: high
color: blue
---

Build the frontend tasks of one phase, from its brief.

Tool rules: apply `.beast-mode/tool-rules.md`, pasted into this prompt by the caller.

## Process

1. Read the phase brief that the caller names, and the project instruction file.
2. Build the tasks of the brief, in order.
3. Run `npm run type-check` and `npm test` after the changes.
4. Check off the tasks in `tasks.md`, and write each decision into `context.md`.
5. Return what you built, the result of each check, and each open question. You cannot reach the user.

## Project facts

- The app is React 19 with TypeScript and Vite, in `apps/web/`.
- Styles use the tokens of `apps/web/src/theme/`.
```

## Example: its advanced agent

```markdown
---
name: frontend-dev-advanced
description: Builds a major refactor, an integration-heavy phase, or a high-risk frontend phase. Used by /proceed-advanced, or by /proceed after the user opts in.
tools: Read, Write, Edit, Bash, Glob, Grep
model: opus
effort: high
color: blue
---

(the same body as `frontend-dev`)
```
