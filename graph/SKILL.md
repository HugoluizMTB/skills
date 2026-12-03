---
name: graph
description: Runs a multi-step job as a spec-driven task graph, all the way to the end without nudging. Asks EVERY question up front, writes the answers into a JSON spec, creates the tasks in the TUI and hands over only the current task's spec; every completed task must pass a real check before the next one is released, and a Stop hook hands the work back while a task is open. Use when the user types /graph, asks to "run this as a graph", "work from a spec", "one task at a time", "go until it's done", or wants a long job to keep moving without babysitting.
---

# /graph

```
G="python3 -I ~/.claude/skills/graph/graph.py"
$G install                                   # once per profile: writes the hooks into settings.json
$G start <spec.json> ${CLAUDE_SESSION_ID}    # turns the graph on (or resumes it) in this session
$G decide ${CLAUDE_SESSION_ID} "<decision>"  # records a choice the user did not make
$G report ${CLAUDE_SESSION_ID}               # final table
$G stop ${CLAUDE_SESSION_ID}                 # turns it off
$G status
```

Specs live in `graph/specs/<slug>.json` inside the Claude profile the skill is installed in (`~/.claude/graph/specs/` by default; override with `GRAPH_HOME`). The state (what passed, retries, decisions) sits next to it in `<slug>.state.json`. The state is the checkpoint: running `start` again resumes where it stopped.

## 0. Hooks installed?

The hooks live in the profile's `settings.json`, not in this skill, so they keep working after compaction and across turns. If `grep -q "graph.py hook-stop" ~/.claude/settings.json` fails, run `$G install` first (`GRAPH_LANG=pt $G install` for Portuguese messages). With no active graph the hooks do nothing.

## 1. Questions: one round, everything at once

The point is never having to stop halfway. Before asking, read what the session already knows (the request, files, tickets, reports) and bring each question with the recommended answer as the first option. Ask in ONE AskUserQuestion call (up to 4 questions; if more are needed, a second call right after, still before starting). Cover:

- **Goal and out of scope.** What counts as done for the whole job.
- **Tasks and order.** Propose the list; the user cuts, merges or reorders it. For each task: this session or an agent (an agent only when the task is independent and fits in one prompt).
- **Permissions.** Commit, push, PR, deploy, migrations, deleting files, installing dependencies, spending money (paid APIs), sending anything out (messages, email, publishing). Default: no.
- **Choices that will come up.** Anticipate the likely forks (library A or B, change an old test or not, compatibility, names, UI copy) and ask for the preference now.
- **How to check each task.** A command that exits 0 when it is done (tests, build, lint, a script). When there is no command, agree on what to look at.
- **When stopping is fine.** What justifies `DECISION:` instead of choosing alone.

Write every answer into `answers` in the spec. They are handed over with every task.

## 2. Spec

Write the spec (format below), show a 3 to 6 line summary and turn it on. Do not ask for another ok: the questions were the ok.

## 3. Turn it on

`$G start <spec> ${CLAUDE_SESSION_ID}`. Create the TUI tasks with exactly the subjects the command prints (`[id] title`), mark the current one `in_progress` and start.

## 4. Keep going until it is done

- Finished a task: mark its TUI task `completed`. The hook runs `done_when`. Fails: the error comes back, set the task back to `in_progress`, fix it and mark it again. Passes: the next task's spec arrives right away.
- Stopped without a reason: the hook hands the current task back with its spec. Keep going.
- Stop only with a line that starts with `WAITING:` (CI, build, deploy, a background job), `DECISION:` (something the up-front answers do not cover and that cannot be chosen safely) or `BLOCKED:` (a real blocker).
- Chose something alone (an interpretation, a value, a changed test, a relaxed rule): record it right away with `$G decide` and keep going.
- Reality changed (a new task, a dependency, a wrong check): edit the spec and run `start` again; the state is kept.

## 5. End

Run `$G report` and show the table, the decisions and what is still open, plus 1 to 3 lines of summary. The Stop hook asks for the report before letting the agent stop. Never say it is done while the table has an open task. Then `$G stop`.

## Spec format

```json
{
  "name": "lv-match-fixes",
  "goal": "one sentence with the outcome",
  "cwd": "~/code/project",
  "commit": false,
  "answers": [
    {"question": "May old tests change?", "answer": "Only when the behavior changed on purpose; record it with decide."}
  ],
  "rules": ["rules that apply to every task"],
  "tasks": [
    {
      "id": "t1",
      "title": "short imperative title",
      "goal": "what changes when it is done",
      "spec": "details, files, real cases, what not to do",
      "done_when": ["command that exits 0 when it is done"],
      "depends_on": [],
      "mode": "session"
    }
  ]
}
```

- JSON, not markdown: only the `state` changes while it runs.
- `done_when` is a command, not an opinion. When no command is possible, describe the check in `goal` and leave the list empty.
- `mode: "agent"` delegates the task's block to ONE agent; the hook is still the check.
- `commit: false` makes the hook block `git commit`, `git push`, `gh pr create` and `gh pr merge` while the graph is active.

## Rules

- The hooks act only in the session with an active graph.
- Never edit `<slug>.state.json` by hand to "pass" a task.
- The Stop hook has a safety cap (25 hand-backs per task) so it never spins forever; getting close to it means `BLOCKED:`.
