# skills

Claude Code skills I use every day.

## graph

Runs a long job as a graph of tasks written in a spec, one task at a time:

- `/graph` asks every question up front (goal, tasks, permissions, the forks that will come up, how to check each task), using what the session already knows, writes the answers into the spec and creates the tasks in the TUI.
- Only the current task's spec is injected. The rest is a list of titles until it is their turn.
- Marking a task completed runs its `done_when` commands. A failure sends the output back and the task is reopened. A pass hands over the next task's spec in the same `PostToolUse` hook on `TaskUpdate`, so it never depends on the order of two hooks. A `PostToolUse` hook on `TaskCreate` maps each TUI task to its spec task.
- A `Stop` hook hands the current task back, with its spec, every time the agent stops without saying why, until the task passes. It may stop only with a line that starts with `WAITING:` (CI, build, deploy, a background job), `DECISION:` (something the up-front answers do not cover) or `BLOCKED:`. When the graph is done it asks for the report before letting the agent stop.
- With `commit: false`, a `PreToolUse` hook blocks `git commit`, `git push`, `gh pr create` and `gh pr merge` while the graph is active.
- The hooks live in the profile's `settings.json`, written by `graph.py install`, so they keep working across turns and after compaction. With no active graph they do nothing.
- Each task can run in the session or be delegated to one agent.
- `graph.py decide` records every choice the agent made without being asked, and `graph.py report` prints a table of the tasks, those decisions and what is still open, at the end or when the graph is blocked.

### Flow

```mermaid
flowchart TD
    A["/graph"] --> B["Every question up front<br/>goal, tasks, permissions, forks, checks"]
    B --> C["Write spec.json with the answers"]
    C --> D["graph.py start<br/>create TUI tasks, inject the first task only"]
    D --> E["Work on the current task"]
    E --> F{"Agent stops?"}
    F -- "no line WAITING / DECISION / BLOCKED" --> G["Stop hook hands the task back<br/>with its spec"]
    G --> E
    F -- "WAITING / DECISION / BLOCKED" --> H["Stop allowed<br/>graph.py report if BLOCKED"]
    E --> I["Mark TUI task completed"]
    I --> J{"Hook runs done_when"}
    J -- "fails" --> K["Error goes back<br/>task reopened"]
    K --> E
    J -- "passes" --> L["Same hook saves state<br/>hands over the next ready task"]
    L --> M{"Tasks left?"}
    M -- "yes" --> E
    M -- "no" --> N["Stop hook asks for graph.py report<br/>task table, decisions, what is open"]
```

### One task, hook by hook

```mermaid
sequenceDiagram
    participant Agent
    participant Hooks as graph.py hooks
    participant State as spec.state.json
    Agent->>Hooks: Bash git commit (commit false)
    Hooks-->>Agent: blocked, keep it in the working tree
    Agent->>Hooks: graph.py decide "chose X"
    Hooks->>State: decision recorded
    Agent->>Hooks: TaskUpdate status completed
    Hooks->>Hooks: runs done_when
    alt check fails
        Hooks-->>Agent: decision block with the failing output
    else check passes
        Hooks->>State: task done, checkpoint
        Hooks-->>Agent: additionalContext with the next task spec
    end
    Agent->>Hooks: Stop without WAITING / DECISION / BLOCKED
    Hooks-->>Agent: decision block with the current task spec again
```

The state file next to the spec is the checkpoint, so `start` resumes where it stopped. The ideas come from LangGraph (state, nodes, edges, checkpoints, interrupts) and from the harness engineering write-ups by Anthropic, OpenAI and Mitchell Hashimoto.

### Install

```bash
git clone https://github.com/HugoluizMTB/skills.git
mkdir -p ~/.claude/skills && cp -r skills/graph ~/.claude/skills/
python3 ~/.claude/skills/graph/graph.py install
```

`install` adds the hooks to `~/.claude/settings.json` (or `$CLAUDE_CONFIG_DIR/settings.json`) and leaves your other hooks alone; `uninstall` removes them. Set `GRAPH_LANG=pt` before `install` for Portuguese messages. Needs Python 3.
