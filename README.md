# skills

Claude Code skills I use every day.

## baked-scenes

Makes photo-like interactive 3D scenes for the browser. The set is modelled in Python and path traced in Blender/Cycles; insects, dust, water or a flashlight run live on top in Three.js, lit by the render itself. The result is one offline HTML file and card-size PNGs. The skill carries a working project with three example scenes.

```bash
mkdir -p ~/.claude/skills && cp -r skills/baked-scenes ~/.claude/skills/
```

Needs `uv`, Node and about 1.5 GB for Blender's Python module.

## game-maker

Makes realistic 3D games and scenes for the browser: light, materials, world, camera, animation, physics, sound, performance, and a capture-and-fix loop for the visuals.

```bash
mkdir -p ~/.claude/skills && cp -r skills/game-maker ~/.claude/skills/
```

## graph

Runs a long job as a graph of tasks written in a spec, one task at a time, until it is done:

- `/graph` asks every question up front, using what the session already knows: goal, tasks, permissions, the forks that will come up, the quality bar, guardrails, the scope of each task, how to check it and where you want to review. The answers go into the spec and travel with every task, or only with the tasks they name.
- Only the current task's spec is handed over, together with the short notes left by the tasks it depends on. The agent sees "task 2 of 6", not the rest of the list, so it does not rush ahead. Risky tasks run first.
- When a task is released its check runs once: a check that already passes proves nothing, so it has to be made stricter or the task marked as already done.
- Marking a task completed needs a handoff note, then runs its `done_when`, the guardrails that hold for every task, a scope fence (`paths`), a diff budget and, for measured goals, a metric. A failure comes back to the agent and spends one attempt; out of attempts, the agent must stop with `BLOCKED:`. A pass hands over the next task right away.
- Review points pause the graph with `WAITING:` until you approve; reviewer tasks need a second agent's review in their note.
- A `Stop` hook hands the current task back, with its spec, every time the agent stops without saying why. It may stop only with a line that starts with `WAITING:`, `DECISION:` (something the answers do not cover) or `BLOCKED:`. When the graph is done it asks for the report first.
- After a compaction or a resume, a `SessionStart` hook hands over the current task again.
- The goal and the guardrails are fixed; the task list can be replanned, and every replan is logged.
- With `commit: false`, a `PreToolUse` hook blocks `git commit`, `git push`, `gh pr create` and `gh pr merge` while the graph is active.
- `graph.py report` prints the tasks with their attempts, the decisions the agent made on its own, the replans, what is still open and which checks would have caught the failures earlier.
- The hooks live in the profile's `settings.json`, written by `graph.py install`, so they keep working across turns and after compaction. With no active graph they do nothing.

### Flow

```mermaid
flowchart TD
    A["/graph"] --> Q["Every question up front<br/>goal, tasks, permissions, quality bar,<br/>guardrails, scope, checks, review points"]
    Q --> S["spec.json<br/>answers inside, risky tasks first,<br/>vertical slices"]
    S --> ST["graph.py start<br/>create the TUI tasks"]
    ST --> R["Release the next ready task<br/>its spec + notes from its dependencies"]
    R --> P{"Its check already passes?"}
    P -- "yes" --> PX["Make the check stricter (replan)<br/>or mark it already done"]
    PX --> R
    P -- "no, as it should" --> W["Work on the task"]
    W --> STP{"Agent stops?"}
    STP -- "no WAITING / DECISION / BLOCKED line" --> HB["Stop hook hands the task back<br/>with its spec"]
    HB --> W
    STP -- "WAITING / DECISION / BLOCKED" --> PAUSE["Pause"]
    W --> N["graph.py note, then mark the TUI task completed"]
    N --> V{"done_when + guardrails<br/>+ scope + diff budget + metric"}
    V -- "fails" --> AT{"Attempts left?"}
    AT -- "yes" --> W
    AT -- "no" --> BL["BLOCKED: what was tried"]
    BL --> REP
    V -- "passes" --> CP{"Review point?"}
    CP -- "yes" --> WA["WAITING: review<br/>graph.py approve"]
    WA --> M
    CP -- "no" --> M{"Tasks left?"}
    M -- "yes" --> R
    M -- "no" --> REP["graph.py report<br/>tasks, attempts, decisions, replans,<br/>open, harness improvements"]
    W -.->|plan changed| RP["graph.py replan<br/>goal and guardrails fixed"]
    RP -.-> R
```

### One task, hook by hook

```mermaid
sequenceDiagram
    participant Agent
    participant Hooks as graph.py hooks
    participant Repo as repository
    participant State as spec.state.json
    Hooks->>Repo: run the task's check once
    Hooks-->>Agent: task spec, dependency notes, warning if the check already passes
    Agent->>Hooks: Bash git commit (commit false)
    Hooks-->>Agent: blocked, keep it in the working tree
    Agent->>Hooks: graph.py note and graph.py decide
    Hooks->>State: note and decision saved
    Agent->>Hooks: TaskUpdate status completed
    Hooks->>Repo: done_when, guardrails, git status for scope and diff, metric
    alt something fails
        Hooks->>State: one attempt spent
        Hooks-->>Agent: decision block with the failing output (or BLOCKED when out of attempts)
    else everything passes
        Hooks->>State: task done, checkpoint
        Hooks-->>Agent: next task spec (or WAITING for review)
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

`install` adds the hooks to the `settings.json` of the profile the skill sits in (`~/.claude` here; override with `GRAPH_PROFILE`) and leaves your other hooks alone. With several profiles, copy the skill into each one and run its own `install`; `uninstall` removes them. Set `GRAPH_LANG=pt` before `install` for Portuguese messages. Needs Python 3 and git.

## verify

Uses the change for real and tries to break it before anyone says it is done:

- Writes down what was asked and what you would see if it were right, then checks that, not what the code claims to do.
- Opens the page, calls the API or runs the command, then picks a few ways to break it: empty and huge input, the same action twice, a reload midway, no login, a slow API, a phone screen.
- `look.mjs` opens a URL on desktop and phone sizes in headless Chromium, saves the screenshots and reports JavaScript errors, failed requests, broken images and sideways scrolling.
- Keeps one recipe per project (how to start it, what must always work, what usually breaks) in `recipes/`, outside your repositories.
- Answers with works, does not work or could not test, and what it ran.

```bash
mkdir -p ~/.claude/skills && cp -r skills/verify ~/.claude/skills/
```

Claude also runs it on its own before saying a change is done; add `disable-model-invocation: true` to the frontmatter to run it only when you type `/verify`. `look.mjs` needs Node and Playwright in your home folder (`cd ~ && npm install playwright && npx playwright install chromium`).

## video-maker

Makes brand and product videos, from the idea to a finished MP4. It reads your project, proposes three ideas with a recommendation, writes the script and waits for your approval before producing anything:

- Interfaces, text, prices and logos are drawn in code, so they stay sharp. People talking come from the AI video model you already use, with prompts that avoid the generated look.
- `template/` is a working film: edit one JSON file (brand, scenes, captions, music) and render it in 9:16, 4:5, 1:1 or 16:9, with motion blur, interface sounds and leveled audio. No API key and no npm packages.
- Every frame depends only on its time, so any second can be checked alone and frames render in parallel.
- `check.py` measures the finished MP4 and lays out its frames for review. `stitch.py` joins two AI clips into one shot.
- Guides for ideas, script, direction, people, 3D and delivery.

```bash
mkdir -p ~/.claude/skills && cp -r skills/video-maker ~/.claude/skills/
```

Needs FFmpeg, Python 3 with NumPy, Node 22 or newer and a headless Chromium (`npx playwright install chromium-headless-shell`). Blender only for studio 3D. The bundled Archivo font is under the SIL Open Font License.
