#!/usr/bin/env python3
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent
PROFILE = Path(os.environ.get("CLAUDE_CONFIG_DIR") or SKILL_DIR.parents[1]).expanduser()
HOME = Path(os.environ.get("GRAPH_HOME") or PROFILE / "graph")
SPECS = HOME / "specs"
ACTIVE = HOME / "active"
PENDING = HOME / "pending.json"
TAG = re.compile(r"\[([A-Za-z0-9_.-]+)\]")
STOP_LINE = re.compile(r"(?m)^\s*\**\s*(WAITING|DECISION|BLOCKED)\s*:")
SAFETY_NUDGES = 25
CHECK_TIMEOUT = 540
LANG = os.environ.get("GRAPH_LANG", "en")

TEXT = {
    "en": {
        "no_commit": "Do not commit or push. Leave everything in the working tree.",
        "none": "- (none)",
        "manual": "  - manual check described in the goal",
        "agent": "Delegate to ONE agent (Agent tool) with this whole block as the prompt; check its result here when it returns.",
        "session": "Do it in this session.",
        "goal": "Goal",
        "done_when": "Done when (the hook runs this when the task is marked completed)",
        "how": "How",
        "answers": "Answers the user gave up front (use them instead of asking again)",
        "finished": "Graph finished. Run `graph.py report <session>` now and show the user the table, the decisions and what is still open.",
        "current": "CURRENT TASK (mark its TUI task in_progress now):",
        "later": "Later (titles only; each spec arrives when the previous task passes):",
        "rules": "Graph rules:",
        "rule_stop": "Keep working until the graph is finished. Stop only with a line that starts with WAITING: (CI, build, deploy, a background job), DECISION: (only for something the up-front answers do not cover and you cannot choose safely) or BLOCKED: (a real blocker).",
        "rule_decide": "Every choice the user did not explicitly make: choose the option the answers point to, record it right away with `graph.py decide <session> \"<decision>\"`, and keep going.",
        "rule_report": "When the graph ends or you stop with BLOCKED:, run `graph.py report <session>` and show the table, the decisions and what is still open.",
        "active": "GRAPH ACTIVE",
        "create": "CREATE these tasks in the TUI now (TaskCreate), in this order, with the subject exactly like this:",
        "passed": "passed its check.",
        "failed": "is not done. Its check failed. Set the TUI task back to in_progress, fix it and mark it completed again.",
        "deps": "depends on {deps}, which has not passed yet. Set the TUI task back to pending.",
        "nudge": "Graph '{name}': you stopped while task [{id}] {title} is open, without saying why. Keep going. If you are waiting for CI, a build, a deploy or a background job, write a line 'WAITING: <what>'. If you need the user, 'DECISION: <question>'. If there is a real blocker, 'BLOCKED: <reason>'.",
        "need_report": "Graph '{name}' finished. Before stopping, run `graph.py report <session>` and show the user the table, the decisions and what is still open.",
        "blocked_git": "Graph '{name}' does not allow commit, push or PR. Leave the changes in the working tree.",
        "no_graph": "no graph is active in this session",
        "decided": "decision recorded",
        "stopped": "graph turned off in this session",
        "installed": "hooks installed in {path}",
        "uninstalled": "hooks removed from {path}",
        "table": ["| Task | Result | Check |", "|---|---|---|"],
        "done": "done",
        "check_failed": "**failed its check**",
        "open": "**open**",
        "waiting_for": "waiting for ",
        "decisions_h": "### Decisions made without an explicit request",
        "none_logged": "- none recorded",
        "open_h": "### Still open",
        "nothing": "- nothing",
        "tasks": "tasks",
        "summary": "{name}: {done}/{total} done, current {current}",
        "missing_dep": "task {id} depends on {dep}, which does not exist",
    },
    "pt": {
        "no_commit": "Não commitar nem dar push. Deixar tudo no working tree.",
        "none": "- (nenhuma)",
        "manual": "  - verificação manual descrita no objetivo",
        "agent": "Delegar a UM agente (Agent tool) com este bloco inteiro como prompt; ao voltar, conferir o resultado aqui.",
        "session": "Fazer nesta sessão.",
        "goal": "Objetivo",
        "done_when": "Pronto quando (o hook roda isso ao marcar a task concluída)",
        "how": "Execução",
        "answers": "Respostas que o usuário deu no início (usar em vez de perguntar de novo)",
        "finished": "Grafo concluído. Rodar `graph.py report <sessão>` agora e mostrar ao usuário a tabela, as decisões e o que ficou aberto.",
        "current": "TAREFA ATUAL (marcar a task da TUI como in_progress agora):",
        "later": "Depois (só títulos; a spec de cada uma chega quando a anterior passar):",
        "rules": "Regras do grafo:",
        "rule_stop": "Seguir trabalhando até o grafo terminar. Só parar com uma linha começando por WAITING: (CI, build, deploy, tarefa em segundo plano), DECISION: (só para o que as respostas do início não cobrem e não dá para escolher com segurança) ou BLOCKED: (impedimento real).",
        "rule_decide": "Toda escolha que o usuário não fez explicitamente: escolher o que as respostas indicam, registrar na hora com `graph.py decide <sessão> \"<decisão>\"` e seguir.",
        "rule_report": "Ao terminar o grafo ou parar com BLOCKED:, rodar `graph.py report <sessão>` e mostrar a tabela, as decisões e o que ficou aberto.",
        "active": "GRAFO ATIVO",
        "create": "CRIAR AGORA estas tasks na TUI (TaskCreate), nesta ordem, com o subject exatamente assim:",
        "passed": "passou na verificação.",
        "failed": "não está pronta. A verificação falhou. Voltar a task da TUI para in_progress, corrigir e marcar concluída de novo.",
        "deps": "depende de {deps}, que ainda não passou. Voltar a task da TUI para pending.",
        "nudge": "Grafo '{name}': você parou com a tarefa [{id}] {title} aberta, sem dizer por quê. Continue. Se está esperando CI, build, deploy ou tarefa em segundo plano, escreva uma linha 'WAITING: <o quê>'. Se precisa do usuário, 'DECISION: <pergunta>'. Se há impedimento real, 'BLOCKED: <motivo>'.",
        "need_report": "Grafo '{name}' concluído. Antes de parar, rode `graph.py report <sessão>` e mostre ao usuário a tabela, as decisões e o que ficou aberto.",
        "blocked_git": "O grafo '{name}' não permite commit, push nem PR. Deixe as mudanças no working tree.",
        "no_graph": "nenhum grafo ativo nesta sessão",
        "decided": "decisão registrada",
        "stopped": "grafo desligado nesta sessão",
        "installed": "hooks instalados em {path}",
        "uninstalled": "hooks removidos de {path}",
        "table": ["| Tarefa | Resultado | Verificação |", "|---|---|---|"],
        "done": "feita",
        "check_failed": "**falhou na verificação**",
        "open": "**aberta**",
        "waiting_for": "esperando ",
        "decisions_h": "### Decisões tomadas sem pedido explícito",
        "none_logged": "- nenhuma registrada",
        "open_h": "### Aberto",
        "nothing": "- nada",
        "tasks": "tarefas",
        "summary": "{name}: {done}/{total} feitas, atual {current}",
        "missing_dep": "task {id} depende de {dep}, que não existe",
    },
}


def t(key, **values):
    text = TEXT.get(LANG, TEXT["en"])[key]
    return text.format(**values) if values else text


def load(path):
    return json.loads(Path(path).read_text())


def save(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(data, indent=2, ensure_ascii=False))
    tmp.replace(path)


def state_path(spec_path):
    return Path(str(spec_path).removesuffix(".json") + ".state.json")


def fresh_state():
    return {"done": [], "nudges": {}, "log": [], "tui": {}}


def read_state(spec_path):
    sp = state_path(spec_path)
    state = load(sp) if sp.exists() else fresh_state()
    for key, value in fresh_state().items():
        state.setdefault(key, value)
    return sp, state


def nodes(spec):
    return {task["id"]: task for task in spec["tasks"]}


def ready(spec, state):
    done = set(state["done"])
    return [
        task
        for task in spec["tasks"]
        if task["id"] not in done and all(d in done for d in task.get("depends_on", []))
    ]


def finished(spec, state):
    return all(task["id"] in state["done"] for task in spec["tasks"])


def rules_text(spec):
    rules = list(spec.get("rules", []))
    if not spec.get("commit", False):
        rules.append(t("no_commit"))
    return "\n".join(f"- {rule}" for rule in rules) or t("none")


def answers_text(spec):
    answers = spec.get("answers", [])
    if not answers:
        return ""
    lines = []
    for answer in answers:
        if isinstance(answer, dict):
            lines.append(f"- {answer.get('question', '')} → {answer.get('answer', '')}")
        else:
            lines.append(f"- {answer}")
    return t("answers") + ":\n" + "\n".join(lines)


def node_text(spec, node):
    checks = node.get("done_when", [])
    check_lines = "\n".join(f"  - `{check}`" for check in checks) or t("manual")
    how = t("agent") if node.get("mode", "session") == "agent" else t("session")
    return (
        f"### [{node['id']}] {node['title']}\n"
        f"{t('goal')}: {node['goal']}\n"
        f"{node.get('spec', '').strip()}\n"
        f"{t('done_when')}:\n{check_lines}\n"
        f"{t('how')}: {how}"
    )


def injection(spec, state, header):
    parts = [header]
    if finished(spec, state):
        parts.append(t("finished"))
        return "\n\n".join(parts)
    nxt = ready(spec, state)
    current = nxt[0] if nxt else None
    if current:
        state["current"] = current["id"]
        parts.append(t("current") + "\n" + node_text(spec, current))
    done = set(state["done"])
    rest = [task for task in spec["tasks"] if task["id"] not in done and (not current or task["id"] != current["id"])]
    if rest:
        parts.append(t("later") + "\n" + "\n".join(f"- [{task['id']}] {task['title']}" for task in rest))
    answers = answers_text(spec)
    if answers:
        parts.append(answers)
    parts.append(
        t("rules") + "\n" + rules_text(spec)
        + "\n- " + t("rule_stop")
        + "\n- " + t("rule_decide")
        + "\n- " + t("rule_report")
    )
    return "\n\n".join(parts)


def active_for(session):
    path = ACTIVE / f"{session}.json"
    if session and path.exists():
        return load(path)
    if session and PENDING.exists():
        pending = load(PENDING)
        if time.time() - pending.get("at", 0) < 1800:
            save(path, {"spec": pending["spec"]})
            PENDING.unlink()
            return {"spec": pending["spec"]}
    return None


def read_hook():
    try:
        return json.loads(sys.stdin.read() or "{}")
    except json.JSONDecodeError:
        return {}


def context_for(hook):
    active = active_for(hook.get("session_id", ""))
    if not active:
        return None, None, None
    spec_path = Path(active["spec"])
    if not spec_path.exists():
        return None, None, None
    sp, state = read_state(spec_path)
    return load(spec_path), sp, state


def spec_of_session(session):
    active = active_for(session)
    if not active:
        sys.exit(t("no_graph"))
    spec_path = Path(active["spec"])
    sp, state = read_state(spec_path)
    return load(spec_path), sp, state


def run_checks(spec, node):
    failures = []
    for check in node.get("done_when", []):
        try:
            out = subprocess.run(
                check, shell=True, cwd=os.path.expanduser(spec.get("cwd", ".")),
                capture_output=True, text=True, timeout=CHECK_TIMEOUT,
            )
        except subprocess.TimeoutExpired:
            failures.append(f"`{check}` > {CHECK_TIMEOUT}s")
            continue
        if out.returncode != 0:
            tail = (out.stdout + out.stderr).strip().splitlines()[-12:]
            failures.append(f"`{check}` exit {out.returncode}:\n" + "\n".join(tail))
    return failures


def verify(spec, sp, state, node):
    if node["id"] in state["done"]:
        return None
    blocked = [d for d in node.get("depends_on", []) if d not in state["done"]]
    if blocked:
        return f"[{node['id']}] " + t("deps", deps=", ".join(blocked))
    failures = run_checks(spec, node)
    if failures:
        state["log"].append({"id": node["id"], "at": time.time(), "result": "failed"})
        save(sp, state)
        return f"[{node['id']}] " + t("failed") + "\n\n" + "\n\n".join(failures)
    state["done"].append(node["id"])
    state["nudges"].pop(node["id"], None)
    state["log"].append({"id": node["id"], "at": time.time(), "result": "passed"})
    save(sp, state)
    return None


def node_for(spec, state, task_id, subject=""):
    match = TAG.search(subject or "")
    if match and match.group(1) in nodes(spec):
        return nodes(spec)[match.group(1)]
    mapped = state["tui"].get(str(task_id))
    if mapped in nodes(spec):
        return nodes(spec)[mapped]
    current = state.get("current")
    if current in nodes(spec) and str(task_id) not in state["tui"]:
        return nodes(spec)[current]
    return None


def find_task_id(value):
    if isinstance(value, dict):
        for key in ("taskId", "task_id", "id"):
            if key in value and isinstance(value[key], (str, int)):
                return str(value[key])
        for inner in value.values():
            found = find_task_id(inner)
            if found:
                return found
    if isinstance(value, list):
        for inner in value:
            found = find_task_id(inner)
            if found:
                return found
    if isinstance(value, str):
        match = re.search(r"#(\d+)|\b[Tt]ask\s+(\d+)", value)
        if match:
            return match.group(1) or match.group(2)
    return None


def cmd_start(args):
    spec_path = Path(args[0]).expanduser().resolve()
    session = args[1] if len(args) > 1 else ""
    spec = load(spec_path)
    ids = [task["id"] for task in spec["tasks"]]
    for task in spec["tasks"]:
        for dep in task.get("depends_on", []):
            if dep not in ids:
                sys.exit(t("missing_dep", id=task["id"], dep=dep))
    sp, state = read_state(spec_path)
    if session and not session.startswith("$"):
        save(ACTIVE / f"{session}.json", {"spec": str(spec_path)})
    else:
        save(PENDING, {"spec": str(spec_path), "at": time.time()})
    state.pop("reported", None)
    text = injection(spec, state, f"{t('active')}: {spec['name']}\n{t('goal')}: {spec['goal']}")
    save(sp, state)
    print(text)
    print("\n" + t("create"))
    for task in spec["tasks"]:
        if task["id"] not in state["done"]:
            print(f"- [{task['id']}] {task['title']}")


def cmd_status(args):
    for f in sorted(SPECS.glob("*.state.json")):
        state = load(f)
        spec = load(str(f).replace(".state.json", ".json"))
        print(t("summary", name=spec["name"], done=len(state["done"]), total=len(spec["tasks"]), current=state.get("current")))


def cmd_decide(args):
    if len(args) < 2:
        sys.exit('graph.py decide <session> "<decision>"')
    spec, sp, state = spec_of_session(args[0])
    state.setdefault("decisions", []).append({"task": state.get("current"), "text": " ".join(args[1:]), "at": time.time()})
    save(sp, state)
    print(t("decided"))


def cmd_report(args):
    spec, sp, state = spec_of_session(args[0] if args else "")
    done = set(state["done"])
    last = {entry["id"]: entry["result"] for entry in state.get("log", [])}
    rows = list(t("table"))
    for task in spec["tasks"]:
        if task["id"] in done:
            result = t("done")
        elif last.get(task["id"]) in ("failed", "falhou"):
            result = t("check_failed")
        elif all(d in done for d in task.get("depends_on", [])):
            result = t("open")
        else:
            result = t("waiting_for") + ", ".join(d for d in task.get("depends_on", []) if d not in done)
        check = "; ".join(f"`{c[:60]}`" for c in task.get("done_when", [])) or "manual"
        rows.append(f"| [{task['id']}] {task['title']} | {result} | {check} |")
    print(f"## {spec['name']}: {len(done)}/{len(spec['tasks'])} {t('tasks')}\n")
    print("\n".join(rows))
    print("\n" + t("decisions_h"))
    decisions = state.get("decisions", [])
    print("\n".join(f"- [{d.get('task') or '-'}] {d['text']}" for d in decisions) or t("none_logged"))
    print("\n" + t("open_h"))
    pending = [task for task in spec["tasks"] if task["id"] not in done]
    print("\n".join(f"- [{task['id']}] {task['title']}" for task in pending) or t("nothing"))
    state["reported"] = True
    save(sp, state)


def cmd_stop(args):
    session = args[0] if args else ""
    if ACTIVE.exists():
        for f in ACTIVE.glob("*.json"):
            if not session or f.stem == session:
                f.unlink()
    if PENDING.exists():
        PENDING.unlink()
    print(t("stopped"))


HOOKS = {
    "TaskCompleted": (None, "hook-task-completed", 600),
    "PostToolUse": ("TaskCreate|TaskUpdate", "hook-post-task", 600),
    "PreToolUse": ("Bash", "hook-bash-guard", None),
    "Stop": (None, "hook-stop", None),
}


def settings_path():
    return PROFILE / "settings.json"


def is_ours(entry):
    return any("graph.py hook-" in h.get("command", "") for h in entry.get("hooks", []))


def cmd_install(args):
    path = settings_path()
    settings = load(path) if path.exists() else {}
    hooks = settings.setdefault("hooks", {})
    script = str(SKILL_DIR / "graph.py")
    prefix = f"GRAPH_LANG={LANG} " if LANG != "en" else ""
    for event, (matcher, command, timeout) in HOOKS.items():
        entries = [entry for entry in hooks.get(event, []) if not is_ours(entry)]
        hook = {"type": "command", "command": f"{prefix}python3 -I {script} {command}"}
        if timeout:
            hook["timeout"] = timeout
        entry = {"hooks": [hook]}
        if matcher:
            entry["matcher"] = matcher
        entries.append(entry)
        hooks[event] = entries
    save(path, settings)
    print(t("installed", path=path))


def cmd_uninstall(args):
    path = settings_path()
    if not path.exists():
        return
    settings = load(path)
    hooks = settings.get("hooks", {})
    for event in list(hooks):
        hooks[event] = [entry for entry in hooks[event] if not is_ours(entry)]
        if not hooks[event]:
            del hooks[event]
    save(path, settings)
    print(t("uninstalled", path=path))


def hook_task_completed(args):
    hook = read_hook()
    spec, sp, state = context_for(hook)
    if not spec:
        return
    node = node_for(spec, state, hook.get("task_id", ""), hook.get("task_subject", ""))
    if not node:
        return
    state["tui"][str(hook.get("task_id", ""))] = node["id"]
    save(sp, state)
    problem = verify(spec, sp, state, node)
    if problem:
        print(problem, file=sys.stderr)
        sys.exit(2)


def hook_post_task(args):
    hook = read_hook()
    spec, sp, state = context_for(hook)
    if not spec:
        return
    tool = hook.get("tool_name", "")
    tool_input = hook.get("tool_input") or {}
    if tool == "TaskCreate":
        match = TAG.search(tool_input.get("subject", ""))
        task_id = find_task_id(hook.get("tool_response"))
        if match and task_id and match.group(1) in nodes(spec):
            state["tui"][task_id] = match.group(1)
            save(sp, state)
        return
    if tool != "TaskUpdate" or tool_input.get("status") != "completed":
        return
    task_id = str(tool_input.get("taskId", ""))
    node = node_for(spec, state, task_id, tool_input.get("subject", ""))
    if not node:
        return
    state["tui"][task_id] = node["id"]
    save(sp, state)
    problem = verify(spec, sp, state, node)
    if problem:
        print(json.dumps({"decision": "block", "reason": problem}))
        return
    text = injection(spec, state, f"[{node['id']}] {t('passed')}")
    save(sp, state)
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "PostToolUse", "additionalContext": text}}))


def hook_stop(args):
    hook = read_hook()
    spec, sp, state = context_for(hook)
    if not spec:
        return
    last = hook.get("last_assistant_message") or ""
    if STOP_LINE.search(last):
        return
    if finished(spec, state):
        if state.get("reported"):
            return
        if state["nudges"].get("_report", 0) >= 2:
            return
        state["nudges"]["_report"] = state["nudges"].get("_report", 0) + 1
        save(sp, state)
        print(json.dumps({"decision": "block", "reason": t("need_report", name=spec["name"])}))
        return
    if hook.get("background_tasks"):
        return
    nxt = ready(spec, state)
    if not nxt:
        return
    current = state.get("current") if state.get("current") in [task["id"] for task in nxt] else nxt[0]["id"]
    count = state["nudges"].get(current, 0)
    if count >= SAFETY_NUDGES:
        return
    state["nudges"][current] = count + 1
    node = nodes(spec)[current]
    reason = t("nudge", name=spec["name"], id=current, title=node["title"]) + "\n\n" + injection(
        spec, state, f"{t('active')}: {spec['name']}\n{t('goal')}: {spec['goal']}")
    save(sp, state)
    print(json.dumps({"decision": "block", "reason": reason}))


def hook_bash_guard(args):
    hook = read_hook()
    spec, _, _ = context_for(hook)
    if not spec or spec.get("commit", False):
        return
    command = (hook.get("tool_input") or {}).get("command", "")
    if re.search(r"\bgit\b[^|;&]*\b(commit|push)\b", command) or re.search(r"\bgh\s+pr\s+(create|merge)\b", command):
        print(t("blocked_git", name=spec["name"]), file=sys.stderr)
        sys.exit(2)


COMMANDS = {
    "start": cmd_start,
    "status": cmd_status,
    "stop": cmd_stop,
    "decide": cmd_decide,
    "report": cmd_report,
    "install": cmd_install,
    "uninstall": cmd_uninstall,
    "hook-task-completed": hook_task_completed,
    "hook-post-task": hook_post_task,
    "hook-task-update": hook_post_task,
    "hook-stop": hook_stop,
    "hook-bash-guard": hook_bash_guard,
}

if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] not in COMMANDS:
        sys.exit("graph.py install | start <spec.json> <session> | status | decide <session> \"<text>\" | report <session> | stop <session> | uninstall")
    try:
        COMMANDS[sys.argv[1]](sys.argv[2:])
    except SystemExit:
        raise
    except Exception as error:
        if sys.argv[1].startswith("hook-"):
            print(f"graph hook error: {error}", file=sys.stderr)
            sys.exit(0)
        raise
