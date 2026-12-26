#!/usr/bin/env python3
import fnmatch
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent
PROFILE = Path(os.environ.get("GRAPH_PROFILE") or SKILL_DIR.parents[1]).expanduser()
HOME = Path(os.environ.get("GRAPH_HOME") or PROFILE / "graph")
SPECS = HOME / "specs"
ACTIVE = HOME / "active"
PENDING = HOME / "pending.json"
TAG = re.compile(r"\[([A-Za-z0-9_.-]+)\]")
STOP_LINE = re.compile(r"(?m)^\s*\**\s*(WAITING|DECISION|BLOCKED)\s*:")
SAFETY_NUDGES = 25
CHECK_TIMEOUT = 540
NOTE_LINES = 5
DEFAULT_ATTEMPTS = 3
SAME_EVENT = 5
DIFF_BUDGET = {"prototype": 800, "production": 400, "library": 300}
LANG_FILE = HOME / "lang"
LANG = os.environ.get("GRAPH_LANG") or (LANG_FILE.read_text().strip() if LANG_FILE.exists() else "en")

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
        "guardrails": "Guardrails (run after every task, on top of its own check; a failure blocks the next task)",
        "quality": "Quality bar",
        "scope": "May change only",
        "budget": "Diff budget: {lines} changed lines. Over it, split the task with `graph.py replan` or keep it smaller.",
        "attempts": "Attempts: {used} of {max} failed checks used.",
        "risk": "Risky task: it runs early on purpose; prove the hard part first.",
        "checkpoint": "Review point: when it passes, stop with `WAITING: review of [{id}]` and a short summary of the diff. Tasks that depend on it wait for `graph.py approve <session> {id}`.",
        "review": "Before marking it completed, send its diff and this spec to ONE reviewer agent, fix what it finds, and put a line starting with `review:` in the task note.",
        "metric": "Measured goal: `{cmd}` must reach {target} ({direction}). Every check records the value; if an attempt makes it worse than the best so far, undo that attempt before trying again.",
        "notes_from": "Notes from the tasks this one depends on",
        "note_rule": "Before marking it completed, leave a note of at most {lines} lines (decisions, files changed, what is left): `graph.py note <session> {id} \"<note>\"`.",
        "red_pass": "WARNING: this task's check already passes before any work, so it proves nothing yet. Make `done_when` stricter in the spec and run `graph.py replan`, or, if the task is truly already done, run `graph.py satisfied <session> {id} \"<why>\"`.",
        "red_fail": "Its check fails now, as it should before the work.",
        "finished": "Graph finished. Run `graph.py report <session>` now and show the user the table, the decisions and what is still open.",
        "current": "CURRENT TASK (mark its TUI task in_progress now):",
        "progress": "Task {n} of {total}. Only this one matters now: do not start, prepare or comment on the others. The next spec arrives when this one passes.",
        "waiting_review": "No task is released: waiting for the user to approve {ids}. Stop with a line `WAITING: review of {ids}`.",
        "resumed": "The conversation was summarized. This is the task in progress; check what is already done in the working tree before going on.",
        "rules": "Graph rules:",
        "rule_stop": "There is no hurry: finishing this task well matters more than reaching the end. Before marking it completed, reread what you changed and use the result for real, trying to break it. Do not abandon the graph midway: stop only with a line that starts with WAITING: (CI, build, deploy, a background job, a review point), DECISION: (only for something the up-front answers do not cover and you cannot choose safely) or BLOCKED: (a real blocker, or the attempt budget is spent).",
        "rule_decide": "Every choice the user did not explicitly make: choose the option the answers point to, record it right away with `graph.py decide <session> \"<decision>\"`, and keep going.",
        "rule_replan": "The goal and the guardrails are fixed. To add, split or reorder tasks that have not started, edit a copy of the spec and run `graph.py replan <session> <new.json>`.",
        "rule_report": "When the graph ends or you stop with BLOCKED:, run `graph.py report <session>` and show the table, the decisions and what is still open.",
        "active": "GRAPH ACTIVE",
        "create": "CREATE these tasks in the TUI now (TaskCreate), in this order, with the subject exactly like this:",
        "passed": "passed its check.",
        "failed": "is not done. Set the TUI task back to in_progress, fix it and mark it completed again.",
        "exhausted": "is out of attempts ({max} failed checks). Stop now with a line `BLOCKED: [{id}] <what you tried and what is still failing>`, then run the report.",
        "deps": "depends on {deps}, which has not passed or is waiting for approval. Set the TUI task back to pending.",
        "no_note": "has no note. Run `graph.py note <session> {id} \"<at most {lines} lines>\"` first.",
        "no_review": "needs a reviewer agent first; its note has no line starting with `review:`.",
        "outside": "changed files outside its scope ({paths}): {files}. Undo those changes, or widen `paths` with `graph.py replan` and record why with `graph.py decide`.",
        "too_big": "changed {lines} lines, over its budget of {budget}. Split it with `graph.py replan` or make it smaller.",
        "metric_short": "measured {value} with `{cmd}`, short of {target}.",
        "metric_worse": "Its measure got worse ({value}, best so far {best}). Undo this attempt before the next one.",
        "guard_failed": "guardrail '{name}' failed",
        "nudge": "Graph '{name}': you stopped while task [{id}] {title} is open, without saying why. Go back to it calmly, only to it. If you are waiting for CI, a build, a deploy or a background job, write a line 'WAITING: <what>'. If you need the user, 'DECISION: <question>'. If there is a real blocker, 'BLOCKED: <reason>'.",
        "need_blocked": "Graph '{name}': task [{id}] is out of attempts. Write a line `BLOCKED: [{id}] <what you tried and what is still failing>` and run the report.",
        "need_report": "Graph '{name}' finished. Before stopping, run `graph.py report <session>` and show the user the table, the decisions and what is still open.",
        "blocked_git": "Graph '{name}' does not allow commit, push or PR. Leave the changes in the working tree.",
        "no_graph": "no graph is active in this session",
        "decided": "decision recorded",
        "noted": "note saved for [{id}]",
        "note_long": "a note has at most {lines} lines",
        "satisfied": "[{id}] marked as already done",
        "approved": "[{id}] approved; the tasks after it are released",
        "replanned": "spec replaced: {summary}",
        "replan_goal": "replan refused: the goal and the guardrails are fixed",
        "replan_done": "replan refused: task {id} already passed and must stay as it is",
        "stopped": "graph turned off in this session",
        "installed": "hooks installed in {path}",
        "uninstalled": "hooks removed from {path}",
        "table": ["| Task | Result | Attempts | Check |", "|---|---|---|---|"],
        "done": "done",
        "already": "already done",
        "check_failed": "**failed its check**",
        "out_of_attempts": "**out of attempts**",
        "awaiting": "**waiting for review**",
        "open": "**open**",
        "waiting_for": "waiting for ",
        "decisions_h": "### Decisions made without an explicit request",
        "none_logged": "- none recorded",
        "replans_h": "### Replans",
        "open_h": "### Still open",
        "lessons_h": "### Harness improvements",
        "lesson_retry": "- [{id}] needed {n} attempts; failing first: {why}. A check that catches it earlier would save the loop.",
        "lesson_red": "- [{id}] its check passed before the work; write checks that fail first.",
        "lesson_scope": "- [{id}] touched files outside its scope; give the next spec tighter `paths` or a guardrail.",
        "lesson_replan": "- {n} replan(s): the first plan missed something; ask about it up front next time.",
        "nothing": "- nothing",
        "tasks": "tasks",
        "summary": "{name}: {done}/{total} done, current {current}",
        "missing_answer": "an answer points to task {id}, which does not exist",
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
        "guardrails": "Guardrails (rodam depois de toda tarefa, além da verificação dela; falhou, a próxima não sai)",
        "quality": "Nível de qualidade",
        "scope": "Só pode mexer em",
        "budget": "Limite de diff: {lines} linhas alteradas. Passou disso, dividir a tarefa com `graph.py replan` ou fazer menor.",
        "attempts": "Tentativas: {used} de {max} verificações falhas usadas.",
        "risk": "Tarefa arriscada: roda cedo de propósito; provar a parte difícil primeiro.",
        "checkpoint": "Ponto de revisão: quando passar, parar com `WAITING: revisão de [{id}]` e um resumo curto do diff. As tarefas que dependem dela esperam `graph.py approve <sessão> {id}`.",
        "review": "Antes de marcar concluída, mandar o diff e esta spec para UM agente revisor, corrigir o que ele achar e pôr na nota da tarefa uma linha começando com `review:`.",
        "metric": "Meta medida: `{cmd}` precisa chegar a {target} ({direction}). Cada verificação registra o valor; se uma tentativa piorar em relação à melhor até agora, desfazer essa tentativa antes de tentar de novo.",
        "notes_from": "Notas das tarefas de que esta depende",
        "note_rule": "Antes de marcar concluída, deixar uma nota de no máximo {lines} linhas (decisões, arquivos mudados, o que falta): `graph.py note <sessão> {id} \"<nota>\"`.",
        "red_pass": "ATENÇÃO: a verificação desta tarefa já passa antes de qualquer trabalho, então ainda não prova nada. Deixar o `done_when` mais rígido na spec e rodar `graph.py replan`, ou, se a tarefa já está mesmo feita, rodar `graph.py satisfied <sessão> {id} \"<por quê>\"`.",
        "red_fail": "A verificação falha agora, como deve antes do trabalho.",
        "finished": "Grafo concluído. Rodar `graph.py report <sessão>` agora e mostrar ao usuário a tabela, as decisões e o que ficou aberto.",
        "current": "TAREFA ATUAL (marcar a task da TUI como in_progress agora):",
        "progress": "Tarefa {n} de {total}. Agora só esta importa: não começar, preparar nem comentar as outras. A spec da próxima chega quando esta passar.",
        "waiting_review": "Nenhuma tarefa liberada: falta o usuário aprovar {ids}. Parar com uma linha `WAITING: revisão de {ids}`.",
        "resumed": "A conversa foi resumida. Esta é a tarefa em andamento; conferir no working tree o que já está feito antes de seguir.",
        "rules": "Regras do grafo:",
        "rule_stop": "Sem pressa: terminar bem esta tarefa vale mais do que chegar ao fim. Antes de marcar concluída, reler o que mudou e usar o resultado de verdade, tentando quebrar. Não abandonar o grafo no meio: só parar com uma linha começando por WAITING: (CI, build, deploy, tarefa em segundo plano, ponto de revisão), DECISION: (só para o que as respostas do início não cobrem e não dá para escolher com segurança) ou BLOCKED: (impedimento real, ou tentativas esgotadas).",
        "rule_decide": "Toda escolha que o usuário não fez explicitamente: escolher o que as respostas indicam, registrar na hora com `graph.py decide <sessão> \"<decisão>\"` e seguir.",
        "rule_replan": "A meta e os guardrails são fixos. Para acrescentar, dividir ou reordenar tarefas que ainda não começaram, editar uma cópia da spec e rodar `graph.py replan <sessão> <nova.json>`.",
        "rule_report": "Ao terminar o grafo ou parar com BLOCKED:, rodar `graph.py report <sessão>` e mostrar a tabela, as decisões e o que ficou aberto.",
        "active": "GRAFO ATIVO",
        "create": "CRIAR AGORA estas tasks na TUI (TaskCreate), nesta ordem, com o subject exatamente assim:",
        "passed": "passou na verificação.",
        "failed": "não está pronta. Voltar a task da TUI para in_progress, corrigir e marcar concluída de novo.",
        "exhausted": "esgotou as tentativas ({max} verificações falhas). Parar agora com uma linha `BLOCKED: [{id}] <o que tentou e o que ainda falha>` e rodar o relatório.",
        "deps": "depende de {deps}, que ainda não passou ou espera aprovação. Voltar a task da TUI para pending.",
        "no_note": "não tem nota. Rodar antes `graph.py note <sessão> {id} \"<no máximo {lines} linhas>\"`.",
        "no_review": "precisa de um agente revisor antes; a nota não tem linha começando com `review:`.",
        "outside": "mexeu em arquivos fora do escopo ({paths}): {files}. Desfazer essas mudanças, ou ampliar `paths` com `graph.py replan` e registrar o motivo com `graph.py decide`.",
        "too_big": "mudou {lines} linhas, acima do limite de {budget}. Dividir com `graph.py replan` ou fazer menor.",
        "metric_short": "mediu {value} com `{cmd}`, abaixo de {target}.",
        "metric_worse": "A medida piorou ({value}, melhor até agora {best}). Desfazer esta tentativa antes da próxima.",
        "guard_failed": "guardrail '{name}' falhou",
        "nudge": "Grafo '{name}': você parou com a tarefa [{id}] {title} aberta, sem dizer por quê. Volte a ela com calma, só a ela. Se está esperando CI, build, deploy ou tarefa em segundo plano, escreva uma linha 'WAITING: <o quê>'. Se precisa do usuário, 'DECISION: <pergunta>'. Se há impedimento real, 'BLOCKED: <motivo>'.",
        "need_blocked": "Grafo '{name}': a tarefa [{id}] esgotou as tentativas. Escreva uma linha `BLOCKED: [{id}] <o que tentou e o que ainda falha>` e rode o relatório.",
        "need_report": "Grafo '{name}' concluído. Antes de parar, rode `graph.py report <sessão>` e mostre ao usuário a tabela, as decisões e o que ficou aberto.",
        "blocked_git": "O grafo '{name}' não permite commit, push nem PR. Deixe as mudanças no working tree.",
        "no_graph": "nenhum grafo ativo nesta sessão",
        "decided": "decisão registrada",
        "noted": "nota salva para [{id}]",
        "note_long": "uma nota tem no máximo {lines} linhas",
        "satisfied": "[{id}] marcada como já feita",
        "approved": "[{id}] aprovada; as tarefas seguintes foram liberadas",
        "replanned": "spec substituída: {summary}",
        "replan_goal": "replan recusado: a meta e os guardrails são fixos",
        "replan_done": "replan recusado: a tarefa {id} já passou e precisa ficar como está",
        "stopped": "grafo desligado nesta sessão",
        "installed": "hooks instalados em {path}",
        "uninstalled": "hooks removidos de {path}",
        "table": ["| Tarefa | Resultado | Tentativas | Verificação |", "|---|---|---|---|"],
        "done": "feita",
        "already": "já estava feita",
        "check_failed": "**falhou na verificação**",
        "out_of_attempts": "**tentativas esgotadas**",
        "awaiting": "**esperando revisão**",
        "open": "**aberta**",
        "waiting_for": "esperando ",
        "decisions_h": "### Decisões tomadas sem pedido explícito",
        "none_logged": "- nenhuma registrada",
        "replans_h": "### Replanejamentos",
        "open_h": "### Aberto",
        "lessons_h": "### Melhorias para o próximo grafo",
        "lesson_retry": "- [{id}] precisou de {n} tentativas; a primeira falha: {why}. Uma checagem que pegue isso antes poupa o loop.",
        "lesson_red": "- [{id}] a verificação passou antes do trabalho; escrever checagens que falhem primeiro.",
        "lesson_scope": "- [{id}] mexeu fora do escopo; dar `paths` mais justos ou um guardrail na próxima spec.",
        "lesson_replan": "- {n} replanejamento(s): o primeiro plano deixou algo de fora; perguntar sobre isso no início da próxima vez.",
        "nothing": "- nada",
        "tasks": "tarefas",
        "summary": "{name}: {done}/{total} feitas, atual {current}",
        "missing_answer": "uma resposta aponta para a tarefa {id}, que não existe",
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
    return {
        "done": [], "nudges": {}, "log": [], "tui": {}, "notes": {}, "attempts": {},
        "approved": [], "probed": {}, "baseline": {}, "metric": {}, "replans": [], "satisfied": {},
    }


def read_state(spec_path):
    sp = state_path(spec_path)
    state = load(sp) if sp.exists() else fresh_state()
    for key, value in fresh_state().items():
        state.setdefault(key, value)
    return sp, state


def nodes(spec):
    return {task["id"]: task for task in spec["tasks"]}


def released(spec, state, dep):
    node = nodes(spec).get(dep, {})
    if dep not in state["done"]:
        return False
    return node.get("autonomy") != "checkpoint" or dep in state["approved"]


def ready(spec, state):
    found = [
        task for task in spec["tasks"]
        if task["id"] not in state["done"] and all(released(spec, state, d) for d in task.get("depends_on", []))
    ]
    return sorted(found, key=lambda task: 0 if task.get("risk") == "high" else 1)


def awaiting_review(spec, state):
    return [
        task["id"] for task in spec["tasks"]
        if task.get("autonomy") == "checkpoint" and task["id"] in state["done"] and task["id"] not in state["approved"]
    ]


def finished(spec, state):
    return all(task["id"] in state["done"] for task in spec["tasks"]) and not awaiting_review(spec, state)


def max_attempts(spec, node):
    return int(node.get("max_attempts") or spec.get("max_attempts") or DEFAULT_ATTEMPTS)


def diff_budget(spec, node):
    return node.get("max_diff_lines") or spec.get("max_diff_lines") or DIFF_BUDGET.get(spec.get("quality", ""))


def rules_text(spec):
    rules = list(spec.get("rules", []))
    if not spec.get("commit", False):
        rules.append(t("no_commit"))
    return "\n".join(f"- {rule}" for rule in rules) or t("none")


def answers_text(spec, node=None):
    lines = []
    for answer in spec.get("answers", []):
        if isinstance(answer, dict):
            only = answer.get("tasks")
            if only and (not node or node["id"] not in only):
                continue
            lines.append(f"- {answer.get('question', '')} → {answer.get('answer', '')}")
        else:
            lines.append(f"- {answer}")
    return t("answers") + ":\n" + "\n".join(lines) if lines else ""


def git(spec, *args):
    try:
        out = subprocess.run(
            ["git", *args], cwd=os.path.expanduser(spec.get("cwd", ".")), capture_output=True, text=True, timeout=60)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return out.stdout if out.returncode == 0 else None


def changed_files(spec):
    out = git(spec, "status", "--porcelain", "--untracked-files=all")
    if out is None:
        return None
    files = set()
    for line in out.splitlines():
        path = line[3:].split(" -> ")[-1].strip().strip('"')
        if path:
            files.add(path)
    return files


def changed_lines(spec, files):
    if not files:
        return 0
    out = git(spec, "diff", "--numstat", "HEAD", "--", *sorted(files)) or ""
    total = 0
    counted = set()
    for line in out.splitlines():
        parts = line.split("\t")
        if len(parts) == 3:
            counted.add(parts[2])
            total += sum(int(x) for x in parts[:2] if x.isdigit())
    root = Path(os.path.expanduser(spec.get("cwd", ".")))
    for path in files - counted:
        try:
            total += len((root / path).read_text(errors="ignore").splitlines())
        except OSError:
            pass
    return total


def run_cmd(spec, cmd):
    try:
        out = subprocess.run(
            cmd, shell=True, cwd=os.path.expanduser(spec.get("cwd", ".")),
            capture_output=True, text=True, timeout=CHECK_TIMEOUT)
    except subprocess.TimeoutExpired:
        return 124, f"> {CHECK_TIMEOUT}s"
    return out.returncode, (out.stdout + out.stderr).strip()


def run_checks(spec, checks):
    failures = []
    for check in checks:
        code, output = run_cmd(spec, check)
        if code != 0:
            tail = "\n".join(output.splitlines()[-12:])
            failures.append(f"`{check}` exit {code}:\n{tail}")
    return failures


def probe(spec, state, node):
    if node["id"] in state["probed"] or not node.get("done_when"):
        return
    passes = not run_checks(spec, node["done_when"])
    state["probed"][node["id"]] = passes
    files = changed_files(spec)
    state["baseline"][node["id"]] = sorted(files) if files is not None else None


def node_text(spec, state, node):
    checks = node.get("done_when", [])
    check_lines = "\n".join(f"  - `{check}`" for check in checks) or t("manual")
    how = t("agent") if node.get("mode", "session") == "agent" else t("session")
    lines = [
        f"### [{node['id']}] {node['title']}",
        f"{t('goal')}: {node['goal']}",
        node.get("spec", "").strip(),
        f"{t('done_when')}:\n{check_lines}",
    ]
    if node["id"] in state["probed"]:
        lines.append(t("red_pass", id=node["id"]) if state["probed"][node["id"]] else t("red_fail"))
    if node.get("paths"):
        lines.append(f"{t('scope')}: " + ", ".join(f"`{p}`" for p in node["paths"]))
    budget = diff_budget(spec, node)
    if budget:
        lines.append(t("budget", lines=budget))
    if node.get("risk") == "high":
        lines.append(t("risk"))
    metric = node.get("metric")
    if metric:
        lines.append(t("metric", cmd=metric["cmd"], target=metric["target"], direction=metric.get("direction", "up")))
    if node.get("review"):
        lines.append(t("review"))
    if node.get("autonomy") == "checkpoint":
        lines.append(t("checkpoint", id=node["id"]))
    used = state["attempts"].get(node["id"], 0)
    if used:
        lines.append(t("attempts", used=used, max=max_attempts(spec, node)))
    notes = [f"- [{d}] " + state["notes"][d].replace("\n", "\n  ") for d in node.get("depends_on", []) if d in state["notes"]]
    if notes:
        lines.append(t("notes_from") + ":\n" + "\n".join(notes))
    lines.append(t("note_rule", lines=NOTE_LINES, id=node["id"]))
    lines.append(f"{t('how')}: {how}")
    return "\n".join(line for line in lines if line)


def injection(spec, state, header, keep=False):
    parts = [header]
    if finished(spec, state):
        parts.append(t("finished"))
        return "\n\n".join(parts)
    nxt = ready(spec, state)
    current = nxt[0] if nxt else None
    if keep:
        current = next((task for task in nxt if task["id"] == state.get("current")), current)
    if not current:
        parts.append(t("waiting_review", ids=", ".join(f"[{i}]" for i in awaiting_review(spec, state))))
        return "\n\n".join(parts)
    state["current"] = current["id"]
    probe(spec, state, current)
    parts.append(t("current") + "\n" + node_text(spec, state, current))
    parts.append(t("progress", n=len(state["done"]) + 1, total=len(spec["tasks"])))
    if spec.get("quality"):
        parts.append(f"{t('quality')}: {spec['quality']}")
    if spec.get("guardrails"):
        parts.append(t("guardrails") + ":\n" + "\n".join(f"- {g['name']}: `{g['cmd']}`" for g in spec["guardrails"]))
    answers = answers_text(spec, current)
    if answers:
        parts.append(answers)
    parts.append(
        t("rules") + "\n" + rules_text(spec)
        + "\n- " + t("rule_stop")
        + "\n- " + t("rule_decide")
        + "\n- " + t("rule_replan")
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
    return spec_path, load(spec_path), sp, state


def measure(spec, state, node):
    metric = node.get("metric")
    if not metric:
        return []
    code, output = run_cmd(spec, metric["cmd"])
    numbers = re.findall(r"-?\d+(?:\.\d+)?", output)
    if code != 0 or not numbers:
        return [f"`{metric['cmd']}` exit {code}: {output[-300:]}"]
    value = float(numbers[-1])
    up = metric.get("direction", "up") == "up"
    history = state["metric"].setdefault(node["id"], [])
    best = (max(history) if up else min(history)) if history else None
    history.append(value)
    problems = []
    if best is not None and ((value < best) if up else (value > best)):
        problems.append(t("metric_worse", value=value, best=best))
    target = float(metric["target"])
    if (value < target) if up else (value > target):
        problems.append(t("metric_short", value=value, cmd=metric["cmd"], target=metric["target"]))
    return problems


def scope_problems(spec, state, node):
    problems = []
    baseline = state["baseline"].get(node["id"], state.get("start_baseline"))
    now = changed_files(spec)
    if now is None or baseline is None:
        return problems
    mine = now - set(baseline)
    paths = node.get("paths") or []
    if paths:
        outside = sorted(f for f in mine if not any(fnmatch.fnmatch(f, p) or f.startswith(p.rstrip("*").rstrip("/") + "/") for p in paths))
        if outside:
            state.setdefault("scope_misses", []).append(node["id"])
            problems.append(t("outside", paths=", ".join(paths), files=", ".join(outside[:8])))
    budget = diff_budget(spec, node)
    if budget:
        lines = changed_lines(spec, mine)
        if lines > int(budget):
            problems.append(t("too_big", lines=lines, budget=budget))
    return problems


def verify(spec, sp, state, node):
    if node["id"] in state["done"]:
        return None
    blocked = [d for d in node.get("depends_on", []) if not released(spec, state, d)]
    if blocked:
        return f"[{node['id']}] " + t("deps", deps=", ".join(blocked))
    recent = state.get("last_failure") or {}
    if recent.get("id") == node["id"] and time.time() - recent.get("at", 0) < SAME_EVENT:
        return recent["text"]
    limit = max_attempts(spec, node)
    if state["attempts"].get(node["id"], 0) >= limit:
        return f"[{node['id']}] " + t("exhausted", max=limit, id=node["id"])
    note = state["notes"].get(node["id"])
    if not note:
        return f"[{node['id']}] " + t("no_note", id=node["id"], lines=NOTE_LINES)
    if node.get("review") and not re.search(r"(?mi)^\s*review:", note):
        return f"[{node['id']}] " + t("no_review")
    problems = run_checks(spec, node.get("done_when", []))
    for guard in spec.get("guardrails", []):
        failures = run_checks(spec, [guard["cmd"]])
        if failures:
            problems.append(t("guard_failed", name=guard["name"]) + ": " + failures[0])
    problems += scope_problems(spec, state, node)
    problems += measure(spec, state, node)
    if problems:
        used = state["attempts"].get(node["id"], 0) + 1
        state["attempts"][node["id"]] = used
        state["log"].append({"id": node["id"], "at": time.time(), "result": "failed", "why": problems[0][:200]})
        save(sp, state)
        head = t("exhausted", max=limit, id=node["id"]) if used >= limit else t("failed")
        text = f"[{node['id']}] {head}\n\n" + "\n\n".join(problems)
        state["last_failure"] = {"id": node["id"], "at": time.time(), "text": text}
        save(sp, state)
        return text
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


def validate(spec):
    ids = [task["id"] for task in spec["tasks"]]
    for task in spec["tasks"]:
        for dep in task.get("depends_on", []):
            if dep not in ids:
                sys.exit(t("missing_dep", id=task["id"], dep=dep))
    for answer in spec.get("answers", []):
        for task in (answer.get("tasks") or []) if isinstance(answer, dict) else []:
            if task not in ids:
                sys.exit(t("missing_answer", id=task))


def cmd_start(args):
    spec_path = Path(args[0]).expanduser().resolve()
    session = args[1] if len(args) > 1 else ""
    spec = load(spec_path)
    validate(spec)
    sp, state = read_state(spec_path)
    if session and not session.startswith("$"):
        save(ACTIVE / f"{session}.json", {"spec": str(spec_path)})
    else:
        save(PENDING, {"spec": str(spec_path), "at": time.time()})
    state.pop("reported", None)
    if "start_baseline" not in state:
        files = changed_files(spec)
        state["start_baseline"] = sorted(files) if files is not None else None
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
    _, spec, sp, state = spec_of_session(args[0])
    state.setdefault("decisions", []).append({"task": state.get("current"), "text": " ".join(args[1:]), "at": time.time()})
    save(sp, state)
    print(t("decided"))


def cmd_note(args):
    if len(args) < 3:
        sys.exit('graph.py note <session> <task> "<note>"')
    _, spec, sp, state = spec_of_session(args[0])
    text = " ".join(args[2:]).strip()
    if len(text.splitlines()) > NOTE_LINES:
        sys.exit(t("note_long", lines=NOTE_LINES))
    state["notes"][args[1]] = text
    save(sp, state)
    print(t("noted", id=args[1]))


def cmd_satisfied(args):
    if len(args) < 3:
        sys.exit('graph.py satisfied <session> <task> "<why>"')
    _, spec, sp, state = spec_of_session(args[0])
    task = args[1]
    if task not in nodes(spec):
        sys.exit(task)
    reason = " ".join(args[2:])
    state["satisfied"][task] = reason
    state.setdefault("decisions", []).append({"task": task, "text": reason, "at": time.time()})
    if task not in state["done"]:
        state["done"].append(task)
    state["log"].append({"id": task, "at": time.time(), "result": "satisfied"})
    save(sp, state)
    print(t("satisfied", id=task))
    print(injection(spec, state, t("satisfied", id=task)))
    save(sp, state)


def cmd_approve(args):
    if len(args) < 2:
        sys.exit("graph.py approve <session> <task>")
    _, spec, sp, state = spec_of_session(args[0])
    if args[1] not in state["approved"]:
        state["approved"].append(args[1])
    save(sp, state)
    print(t("approved", id=args[1]))
    print(injection(spec, state, t("approved", id=args[1])))
    save(sp, state)


def cmd_replan(args):
    if len(args) < 2:
        sys.exit("graph.py replan <session> <new.json>")
    spec_path, spec, sp, state = spec_of_session(args[0])
    new = load(Path(args[1]).expanduser())
    validate(new)
    if new.get("goal") != spec.get("goal") or new.get("guardrails", []) != spec.get("guardrails", []):
        sys.exit(t("replan_goal"))
    old_nodes, new_nodes = nodes(spec), nodes(new)
    for done in state["done"]:
        if old_nodes.get(done) != new_nodes.get(done):
            sys.exit(t("replan_done", id=done))
    added = [i for i in new_nodes if i not in old_nodes]
    removed = [i for i in old_nodes if i not in new_nodes]
    changed = [i for i in new_nodes if i in old_nodes and new_nodes[i] != old_nodes[i]]
    summary = ", ".join(filter(None, [
        "+" + " +".join(added) if added else "",
        "-" + " -".join(removed) if removed else "",
        "~" + " ~".join(changed) if changed else "",
        "order" if [i for i in new_nodes] != [i for i in old_nodes] and not (added or removed) else "",
    ])) or "no task change"
    for task in changed:
        state["probed"].pop(task, None)
    state["replans"].append({"at": time.time(), "summary": summary})
    save(spec_path, new)
    save(sp, state)
    print(t("replanned", summary=summary))
    print(injection(new, state, t("replanned", summary=summary)))
    print("\n" + t("create"))
    for task in added:
        print(f"- [{task}] {new_nodes[task]['title']}")
    save(sp, state)


def cmd_report(args):
    _, spec, sp, state = spec_of_session(args[0] if args else "")
    done = set(state["done"])
    waiting = set(awaiting_review(spec, state))
    last = {entry["id"]: entry["result"] for entry in state.get("log", [])}
    rows = list(t("table"))
    for task in spec["tasks"]:
        tid = task["id"]
        attempts = state["attempts"].get(tid, 0)
        if tid in state["satisfied"]:
            result = t("already")
        elif tid in waiting:
            result = t("awaiting")
        elif tid in done:
            result = t("done")
        elif attempts >= max_attempts(spec, task):
            result = t("out_of_attempts")
        elif last.get(tid) in ("failed", "falhou"):
            result = t("check_failed")
        elif all(released(spec, state, d) for d in task.get("depends_on", [])):
            result = t("open")
        else:
            result = t("waiting_for") + ", ".join(d for d in task.get("depends_on", []) if not released(spec, state, d))
        check = "; ".join(f"`{c[:60]}`" for c in task.get("done_when", [])) or "manual"
        rows.append(f"| [{tid}] {task['title']} | {result} | {attempts} | {check} |")
    print(f"## {spec['name']}: {len(done)}/{len(spec['tasks'])} {t('tasks')}\n")
    print("\n".join(rows))
    print("\n" + t("decisions_h"))
    decisions = state.get("decisions", [])
    print("\n".join(f"- [{d.get('task') or '-'}] {d['text']}" for d in decisions) or t("none_logged"))
    if state["replans"]:
        print("\n" + t("replans_h"))
        print("\n".join(f"- {r['summary']}" for r in state["replans"]))
    print("\n" + t("open_h"))
    pending = [task for task in spec["tasks"] if task["id"] not in done or task["id"] in waiting]
    print("\n".join(f"- [{task['id']}] {task['title']}" for task in pending) or t("nothing"))
    lessons = []
    for task in spec["tasks"]:
        tid = task["id"]
        fails = [e for e in state["log"] if e["id"] == tid and e["result"] in ("failed", "falhou")]
        if fails:
            lessons.append(t("lesson_retry", id=tid, n=len(fails) + (1 if tid in done else 0), why=fails[0].get("why", "?").replace("\n", " ")[:120].rstrip(". ")))
        if state["probed"].get(tid) and tid not in state["satisfied"]:
            lessons.append(t("lesson_red", id=tid))
        if tid in state.get("scope_misses", []):
            lessons.append(t("lesson_scope", id=tid))
    if state["replans"]:
        lessons.append(t("lesson_replan", n=len(state["replans"])))
    print("\n" + t("lessons_h"))
    print("\n".join(dict.fromkeys(lessons)) or t("nothing"))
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
    "Stop": (None, "hook-stop", 600),
    "SessionStart": ("compact|resume", "hook-session-start", 600),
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
    if os.environ.get("GRAPH_LANG"):
        LANG_FILE.parent.mkdir(parents=True, exist_ok=True)
        LANG_FILE.write_text(LANG + "\n")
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
    header = f"[{node['id']}] {t('passed')}"
    if node.get("autonomy") == "checkpoint":
        header += "\n" + t("checkpoint", id=node["id"])
    text = injection(spec, state, header)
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
    if all(task["id"] in state["done"] for task in spec["tasks"]) and not awaiting_review(spec, state):
        if state.get("reported") or state["nudges"].get("_report", 0) >= 2:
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
    node = nodes(spec)[current]
    count = state["nudges"].get(current, 0)
    if count >= SAFETY_NUDGES:
        return
    state["nudges"][current] = count + 1
    if state["attempts"].get(current, 0) >= max_attempts(spec, node):
        save(sp, state)
        print(json.dumps({"decision": "block", "reason": t("need_blocked", name=spec["name"], id=current)}))
        return
    reason = t("nudge", name=spec["name"], id=current, title=node["title"]) + "\n\n" + injection(
        spec, state, f"{t('active')}: {spec['name']}\n{t('goal')}: {spec['goal']}", keep=True)
    save(sp, state)
    print(json.dumps({"decision": "block", "reason": reason}))


def hook_session_start(args):
    hook = read_hook()
    spec, sp, state = context_for(hook)
    if not spec:
        return
    text = injection(spec, state, f"{t('active')}: {spec['name']}\n{t('goal')}: {spec['goal']}\n{t('resumed')}", keep=True)
    save(sp, state)
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": text}}))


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
    "note": cmd_note,
    "satisfied": cmd_satisfied,
    "approve": cmd_approve,
    "replan": cmd_replan,
    "report": cmd_report,
    "install": cmd_install,
    "uninstall": cmd_uninstall,
    "hook-task-completed": hook_task_completed,
    "hook-post-task": hook_post_task,
    "hook-task-update": hook_post_task,
    "hook-stop": hook_stop,
    "hook-session-start": hook_session_start,
    "hook-bash-guard": hook_bash_guard,
}

if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] not in COMMANDS:
        sys.exit("graph.py install | start <spec> <session> | note|decide|satisfied|approve|replan|report|stop <session> ... | status | uninstall")
    try:
        COMMANDS[sys.argv[1]](sys.argv[2:])
    except SystemExit:
        raise
    except Exception as error:
        if sys.argv[1].startswith("hook-"):
            print(f"graph hook error: {error}", file=sys.stderr)
            sys.exit(0)
        raise
