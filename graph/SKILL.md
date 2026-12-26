---
name: graph
description: Runs a multi-step job as a spec-driven task graph, all the way to the end without nudging. Asks EVERY question up front, writes the answers into a JSON spec, creates the tasks in the TUI and hands over only the current task's spec; every completed task must pass a real check before the next one is released, and a Stop hook hands the work back while a task is open. Use when the user types /graph, asks to "run this as a graph", "work from a spec", "one task at a time", "go until it's done", or wants a long job to keep moving without babysitting.
---

# /graph

**One task at a time, calmly.** The whole spec stays in the file; only the current task enters the conversation, and the next one arrives when this one passes.

1. No edits before the questions, the spec and `start`.
2. Think only about the current task. Do not start, prepare or comment on the others, and do not reread the whole spec midway.
3. Noticed something that belongs to another task? One line in the note, then back to yours.
4. Before marking it completed: reread what you changed, use the result for real while trying to break it, and say what you ran and what came back.
5. Finishing one task well matters more than reaching the end quickly.

```
G="python3 -I ~/.claude/skills/graph/graph.py"
$G install                                   # once per profile: writes the hooks into settings.json
$G start <spec.json> ${CLAUDE_SESSION_ID}    # turns the graph on (or resumes it) in this session
$G note ${CLAUDE_SESSION_ID} <id> "<note>"   # the task's handoff note (max 5 lines), required
$G decide ${CLAUDE_SESSION_ID} "<decision>"  # records a choice the user did not make
$G satisfied ${CLAUDE_SESSION_ID} <id> "<why>"  # a task that was already done
$G approve ${CLAUDE_SESSION_ID} <id>         # releases what depends on a review point (once the user approves)
$G replan ${CLAUDE_SESSION_ID} <new.json>    # changes tasks; goal and guardrails stay fixed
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
- **Quality bar.** Prototype, production or library. It sets the default diff budget (800, 400, 300 lines) and which guardrails make sense.
- **Guardrails.** What must keep holding after EVERY task: the existing test suite, typecheck, lint, no secrets in the diff.
- **How to check each task.** A command that exits 0 when it is done and that FAILS today (tests, build, lint, a script). When there is no command, agree on what to look at.
- **Scope of each task.** The folders and files it may change (`paths`).
- **Review points.** Which tasks the user wants to see before the agent goes on (`autonomy: "checkpoint"`) and which need a reviewer agent (`review: true`).
- **When stopping is fine.** What justifies `DECISION:` instead of choosing alone.

Write every answer into `answers` in the spec. An answer that matters only to some tasks takes `"tasks": ["t2"]` and arrives only with them; without that field it arrives with every task.

## 2. Spec

Plan like this:
- **Vertical slices.** Each task cuts through every layer it needs, can be shown on its own and fits in a clean context. No "database only" task followed by a "UI only" task.
- **Risk first.** What is uncertain (an integration, a core abstraction, something never done before) gets `risk: "high"` and runs early; the easy wins go last.
- **Wide refactors:** three phases. Expand (the new lives next to the old), migrate in batches (one task per batch), contract (remove the old).
- **Measured goals** (performance, coverage, size): `metric` with a command, a target and a direction.
- **Small tasks.** If the expected diff is over the budget, split it.
- **Outcome, not steps.** `goal` and `spec` say what must be true at the end, the limits and the real cases. The path is decided when the task comes.
- **Checks that use the thing.** If a task changes behavior, at least one `done_when` uses the result (opens the page, calls the API, runs the command) with a case that tries to break it.

Write the spec (format below), show only the titles with each one's done criterion and turn it on. Do not ask for another ok: the questions were the ok.

## 3. Turn it on

`$G start <spec> ${CLAUDE_SESSION_ID}`. Create the TUI tasks with exactly the subjects the command prints (`[id] title`), mark the current one `in_progress` and start with it alone.

## 4. Keep going until it is done

- When a task is released, the hook runs its check once. If it already passes before any work, it proves nothing: make `done_when` stricter (`replan`) or, if the task was really already done, `satisfied`.
- Finished: `$G note` with up to 5 lines (decisions, files, what is left; with `review: true`, a `review:` line with what the reviewer found) and mark the TUI task `completed`. The hook runs `done_when` and the guardrails, checks that only `paths` changed, the diff size and the `metric`. Fails: the error comes back, set the task back to `in_progress`, fix it and mark it again. Passes: the next task's spec arrives right away, with the notes of the tasks it depends on.
- Every failed check spends one attempt (3 per task by default, `max_attempts`). Out of attempts: stop with `BLOCKED: [id] <what you tried>`.
- Review point (`autonomy: "checkpoint"`): when it passes, stop with `WAITING: review of [id]` and a diff summary. Its dependents are released only by `$G approve` after the user approves.
- Stopped without a reason: the hook hands the current task back with its spec. Go back to it, without rushing.
- Conversation compacted or resumed: another hook hands over the current task again, and only that one. Check what is already done before going on.
- Stop only with a line that starts with `WAITING:` (CI, build, deploy, a background job), `DECISION:` (something the up-front answers do not cover and that cannot be chosen safely) or `BLOCKED:` (a real blocker).
- Chose something alone (an interpretation, a value, a changed test, a relaxed rule): record it right away with `$G decide` and keep going.
- Reality changed (a new task, a split, a new order, a wrong check): copy the spec, edit it and run `$G replan`. The goal, the guardrails and the tasks that already passed do not change. The report lists every replan.

## 5. End

Run `$G report` and show the table (with attempts), the decisions, the replans, what is still open and the harness improvements for the next graph (checks that would have caught the failures earlier), plus 1 to 3 lines of summary. The Stop hook asks for the report before letting the agent stop. Never say it is done while the table has an open task. Then `$G stop`.

## Spec format

```json
{
  "name": "checkout-fixes",
  "goal": "one sentence with the outcome",
  "cwd": "~/code/project",
  "commit": false,
  "quality": "production",
  "max_attempts": 3,
  "guardrails": [
    {"name": "tests", "cmd": "npm test"},
    {"name": "types", "cmd": "npx tsc --noEmit"}
  ],
  "answers": [
    {"question": "May old tests change?", "answer": "Only when the behavior changed on purpose; record it with decide.", "tasks": ["t1"]}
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
      "mode": "session",
      "paths": ["src/checkout/", "test/checkout.test.ts"],
      "risk": "normal",
      "autonomy": "afk",
      "review": false,
      "max_diff_lines": 300,
      "metric": null
    }
  ]
}
```

- JSON, not markdown: only the `state` changes while it runs.
- `done_when` is a command, not an opinion. When no command is possible, describe the check in `goal` and leave the list empty.
- `mode: "agent"` delegates the task's block to ONE agent; the hook is still the check.
- `paths`: prefixes or globs. A changed file outside them fails the task.
- `metric`: `{"cmd": "command that prints a number", "target": 80, "direction": "up"}`. If an attempt makes the number worse, undo that attempt before the next one.
- `max_diff_lines` and `max_attempts` on a task override the top-level ones.
- `commit: false` makes the hook block `git commit`, `git push`, `gh pr create` and `gh pr merge` while the graph is active.

## Rules

- The hooks act only in the session with an active graph.
- Never edit `<slug>.state.json` by hand to "pass" a task.
- The Stop hook has a safety cap (25 hand-backs per task) so it never spins forever; getting close to it means `BLOCKED:`.
