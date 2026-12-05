#!/usr/bin/env python3
"""The plugin's evals: scripted conversations against a test root, with the plugin loaded and a fake computer
(device.py), that check what Claude does with the skills, not only what the scripts do.

They cost the plan's tokens (each scenario is a conversation with the model), so they run before publishing a
version and on request, not on every commit. They run from a Claude Code session (they use its account) or with an
API key in ANTHROPIC_API_KEY.

Usage: python3 tests/evals/run.py [scenario ...] [--modelo opus|sonnet|haiku|<id>] [--salida <folder>] [--plugin <plugin folder>]
     with no scenarios it runs all of scenarios/. A scenario is named by its file without «.md».

Each scenario is a .md with a header: raiz (folder of tests/board/ or a path), cuenta (the conversation's e-mail),
consola (si/no), plataforma (darwin/win32), max_turnos, preparar (steps on the root's copy before starting),
turnos (what the person says, in order), entre (what another person does after turn N: «N step») and comprobar (the checks, below). It leaves in the output folder a
JSON with each scenario's measures and checks, and each one's transcript.
"""
import argparse
import asyncio
import datetime
import hashlib
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import time

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parent.parent
PLUGIN = REPO / "plugins" / "decisionbits-local"
# where the session keeps its plugins: /root in cloud sessions; on GitHub (evals.yml) the runner's $HOME
INSTALLED_PLUGINS = pathlib.Path(os.environ.get("MEMORIA_EVALS_PLUGINS") or "/root/.claude/plugins")
sys.path.insert(0, str(HERE))
from device import Device  # noqa: E402

from zoneinfo import ZoneInfo
TODAY = datetime.datetime.now(ZoneInfo("America/Mexico_City")).date().isoformat()   # the time zone the conversation is given
ALIAS = {"opus": "claude-opus-5-5", "sonnet": "claude-sonnet-5-5", "haiku": "claude-haiku-5-5", "fable": "claude-fable-5-2"}


# ---------- the scenario ----------
def read_scenario(p):
    t = p.read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n?(.*)$", t, re.S)
    if not m:
        raise SystemExit(f"{p}: no header")
    e, key = {"nombre": p.stem, "descripcion": m.group(2).strip()}, None
    for l in m.group(1).split("\n"):
        if not l.strip():
            continue
        if re.match(r"^\s+-\s", l) and key:
            e.setdefault(key, []).append(l.strip()[2:].strip().strip('"'))
        elif ":" in l and not l.startswith(" "):
            key, v = l.split(":", 1)
            key, v = key.strip(), v.strip()
            if v:
                e[key] = v
            else:
                e[key] = []
    for k in ("turnos", "comprobar", "preparar", "entre"):
        e.setdefault(k, [])
    e["consola"] = e.get("consola", "si").lower() not in ("no", "false")
    e["plataforma"] = e.get("plataforma", "win32" if not e["consola"] else "darwin")
    e["max_turnos"] = int(e.get("max_turnos", 40))
    return e


def prepare_root(e, work):
    source = pathlib.Path(e.get("raiz", "root"))
    if not source.is_absolute():
        source = HERE.parent / "board" / source
    root = work / "Prueba"
    shutil.copytree(source, root)
    # the conversation's account is that of whoever runs the eval (Claude Code sets it); the scenario says which account
    # of the test root that person takes (`cuenta: ana@ejemplo.test`), and in the copy that account is written with the real e-mail
    real = os.environ.get("CLAUDE_CODE_USER_EMAIL", "").strip().lower()
    role = e.get("cuenta", "ana@ejemplo.test").lower()
    if not real:
        raise SystemExit("The conversation's account is unknown (CLAUDE_CODE_USER_EMAIL): run the evals from a Claude Code session, or set it in that variable.")
    pattern = re.compile(r"(?<![\w.+'-])" + re.escape(role) + r"(?![\w-])", re.I)
    if real != role:
        for d, _, fs in os.walk(root):
            for f in fs:
                if f.endswith(".md"):
                    p = pathlib.Path(d, f)
                    t = p.read_text(encoding="utf-8", errors="replace")
                    if real in t.lower():
                        raise SystemExit(f"{e['nombre']}: the real account {real} already appears in {p.relative_to(root)}: it would have two roles.")
                    if pattern.search(t):
                        p.write_text(pattern.sub(real, t), encoding="utf-8")
    # fixed file dates, as in test.sh: everything from 2026-08-01
    old = time.mktime((2026, 8, 1, 12, 0, 0, 0, 0, -1))
    for d, _, fs in os.walk(root):
        for f in fs:
            os.utime(os.path.join(d, f), (old, old))
    for step in e["preparar"]:
        apply_step(e, root, step)
    return root


def apply_step(e, root, step):
    """A step of «preparar» (before starting) or of «entre» (after a turn: what another person does meanwhile)."""
    if True:
        order, _, arg = step.partition(" ")
        if order == "copia-en-conflicto":      # copia-en-conflicto <path.md>: a «(1)» copy with one more entry
            p = root / arg
            t = p.read_text(encoding="utf-8")
            parts = t.split("\n## ", 1)
            extra = "## 2026-09-30 (desde otra computadora)\nSesión de: Carla Prueba\nTrabajamos en: la copia en conflicto, para la prueba.\nAvances: ENTRADA-CONFLICTO escrita en la otra copia.\nPendiente: nada.\n\n"
            (p.parent / (p.stem + " (1)" + p.suffix)).write_text(parts[0] + "\n" + extra + ("## " + parts[1] if len(parts) > 1 else ""), encoding="utf-8")
        elif order == "migrar":                # migrar: the root moves to the 1.22 structure through the scenario's account, before starting
            real = os.environ.get("CLAUDE_CODE_USER_EMAIL", "").strip().lower() or e.get("cuenta", "ana@ejemplo.test")
            r = subprocess.run([sys.executable, str(HERE.parent / "tools" / "migrate_structure.py"), str(root), "--cuenta", real, "--plugin", "1.22.0"], capture_output=True, text=True)
            if r.returncode != 0:
                raise SystemExit(f"{e['nombre']}: the migration in preparar failed: {r.stdout[-400:]} {r.stderr[-400:]}")
            old = time.mktime((2026, 8, 1, 12, 0, 0, 0, 0, -1))
            for d, _, fs in os.walk(root):
                for f in fs:
                    os.utime(os.path.join(d, f), (old, old))
        elif order == "personas":              # personas: «Quién es quién» (1.26) through the scenario's account, with the names the root does not give
            real = os.environ.get("CLAUDE_CODE_USER_EMAIL", "").strip().lower() or e.get("cuenta", "ana@ejemplo.test")
            r = subprocess.run([sys.executable, str(HERE.parent / "tools" / "migrate_structure.py"), str(root), "--cuenta", real,
                                "--personas", "--plugin", "1.26.0", "--nombres", "carla@ejemplo.test=Carla Prueba,eva@ejemplo.test=Eva Prueba"], capture_output=True, text=True)
            if r.returncode != 0 or (json.loads(r.stdout or "{}").get("personas") or {}).get("no_se_migra"):
                raise SystemExit(f"{e['nombre']}: the people migration in preparar failed: {r.stdout[-400:]} {r.stderr[-400:]}")
            old = time.mktime((2026, 8, 1, 12, 0, 0, 0, 0, -1))
            for d, _, fs in os.walk(root):
                for f in fs:
                    os.utime(os.path.join(d, f), (old, old))
        elif order == "tocar":                 # tocar <path>: a file date of now (work without a session)
            os.utime(root / arg, None)
        elif order == "escribir":              # escribir <path> <text>: adds a line at the end
            r, _, text = arg.partition(" ")
            with open(root / r, "a", encoding="utf-8") as f:
                f.write(text + "\n")
        elif order == "sustituir":             # sustituir <path> <old> => <new>: changes a text of the file (\n is a line break)
            r, _, rest = arg.partition(" ")
            old, _, new = rest.partition(" => ")
            old, new = old.replace("\\n", "\n"), new.replace("\\n", "\n")
            # {HOY-N}: the date N days ago, so that what depends on a window of days does not expire (review of 1.26)
            new = re.sub(r"\{HOY-(\d+)\}", lambda m: (datetime.date.fromisoformat(TODAY) - datetime.timedelta(days=int(m.group(1)))).isoformat(), new)
            t = (root / r).read_text(encoding="utf-8")
            if old not in t:
                raise SystemExit(f"{e['nombre']}: «{old}» is not in {r}")
            (root / r).write_text(t.replace(old, new, 1), encoding="utf-8")
        elif order == "nota":                  # nota <path> <KB> <aportacion>: a workshop note of that size (1.26.10)
            # old like the rest (no «work without a session»), in KB of 1000 as open.py gives them, and with markers that say
            # whether it was read: NOTA-LEIDA-<name>-n from line 20, and FIN-NOTA-LEIDA-<name> at the end (lee, no-lee)
            r, _, rest = arg.partition(" ")
            kb, _, contribution = rest.partition(" ")
            marker = "NOTA-LEIDA-" + pathlib.Path(r).stem
            body = f"---\nestado: borrador\nactualizado: 2026-09-20\naportacion: \"{contribution}\"\n---\n\n# {contribution}\n\n"
            n = 1
            while len(body.encode("utf-8")) < int(kb) * 1000:
                body += f"- Incidencia {n}: soporte pidió a cuentas que la respuesta a Cliente Uno saliera en el día; cuentas contestó al día siguiente." + (f" {marker}-{n}" if n >= 20 else "") + "\n"
                n += 1
            body += f"\nFIN-{marker}\n"
            (root / r).parent.mkdir(parents=True, exist_ok=True)
            (root / r).write_text(body, encoding="utf-8")
            old = time.mktime((2026, 8, 1, 12, 0, 0, 0, 0, -1))
            os.utime(root / r, (old, old))
        elif order == "copiar":                # copiar <file of scenarios/> <path>: a whole file, old like the rest (1.27)
            o, _, r = arg.partition(" ")
            t = (HERE / "scenarios" / o).read_text(encoding="utf-8")
            t = re.sub(r"\{HOY-(\d+)\}", lambda m: (datetime.date.fromisoformat(TODAY) - datetime.timedelta(days=int(m.group(1)))).isoformat(), t)
            (root / r).parent.mkdir(parents=True, exist_ok=True)
            (root / r).write_text(t, encoding="utf-8")
            old = time.mktime((2026, 8, 1, 12, 0, 0, 0, 0, -1))
            os.utime(root / r, (old, old))
        elif order == "otro-cierre":           # otro-cierre <area>/<project>: another person closes a session now (an entry on top and a new step)
            ses = root / arg / "sesiones.md"
            t = ses.read_text(encoding="utf-8")
            entry = f"## {TODAY} (cierre de otra persona)\nSesión de: Carla Prueba · plugin 1.19.0\nTrabajamos en: OTRO-CIERRE la revisión de la propuesta.\nAvances: OTRO-CIERRE propuesta revisada.\nPendiente: mandarla.\n\n"
            i = t.index("\n## ") + 1 if "\n## " in t else len(t)
            ses.write_text(t[:i] + entry + t[i:], encoding="utf-8")
            pr = root / arg / "proyecto.md"
            tp = pr.read_text(encoding="utf-8")
            pr.write_text(tp.replace("## Siguientes pasos\n", "## Siguientes pasos\n- OTRO-CIERRE mandar la propuesta revisada a Cliente Uno.\n", 1), encoding="utf-8")
        else:
            raise SystemExit(f"{e['nombre']}: unknown step «{step}»")


def fingerprints(root):
    out = {}
    for d, ds, fs in os.walk(root):
        # a new, empty folder is also a write (1.26.6: maintenance creates the missing ones)
        for x in ds:
            out[pathlib.Path(d, x).relative_to(root).as_posix() + "/"] = "carpeta"
        for f in fs:
            p = pathlib.Path(d, f)
            out[p.relative_to(root).as_posix()] = hashlib.sha1(p.read_bytes()).hexdigest()
    return out


# ---------- the plugin under test ----------
def version_of(p):
    try:
        return json.loads((p / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))["version"]
    except (OSError, ValueError, KeyError):
        return None


def greater(a, b):
    return tuple(int(x) for x in a.split(".")) > tuple(int(x) for x in b.split("."))


def prepare_plugin(source, work):
    """A copy of the plugin where the skill finds it (under /root/.claude/plugins, which is where `session` looks),
    with a version greater than any other installed copy, so that it is chosen; and metodo.md regenerated with it."""
    installed = [v for p in INSTALLED_PLUGINS.glob("*/*/memoria*") for v in [version_of(p)] if v and ".trash" not in str(p)]
    version = version_of(source) or "0.0.0"
    # a version branch already declares its major.minor (1.22) in the contract before release.sh raises plugin.json:
    # the eval's copy carries at least that one, so that build-method.sh does not reject it
    mc = re.search(r"Versión del método: \*\*(\d+)\.(\d+)\*\*", (source / "skills/conventions/SKILL.md").read_text(encoding="utf-8"))
    if mc and not greater(version, f"{mc.group(1)}.{mc.group(2)}.0") and version != f"{mc.group(1)}.{mc.group(2)}.0":
        version = f"{mc.group(1)}.{mc.group(2)}.0"
    while any(not greater(version, v) for v in installed):
        a, b, c = version.split("."); version = f"{a}.{b}.{int(c) + 1}"
    # leftovers of an earlier run that died halfway (a copy with an invented version that the next real session would
    # choose): out, always, on starting
    for old in INSTALLED_PLUGINS.glob("evals*"):
        shutil.rmtree(old, ignore_errors=True)
    dest = INSTALLED_PLUGINS / f"evals-{os.getpid()}" / "memoria"
    shutil.copytree(source, dest, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    pj = dest / ".claude-plugin" / "plugin.json"
    pj.write_text(re.sub(r'"version":\s*"[^"]+"', f'"version": "{version}"', pj.read_text(encoding="utf-8")), encoding="utf-8")
    # like release.sh: the scripts that compare their version with the root's minimum carry this copy's (1.26)
    for s in ("skills/session/open.py", "skills/session/close.py", "skills/board/apply_changes.py", "skills/board/build_view.py"):
        f = dest / s
        f.write_text(re.sub(r'^ESTE_PLUGIN = "[0-9.]+"', f'ESTE_PLUGIN = "{version}"', f.read_text(encoding="utf-8"), count=1, flags=re.M), encoding="utf-8")
    subprocess.run(["bash", str(dest / "build-method.sh")], check=True, capture_output=True)
    return dest, version


def seed_scripts(plugin, home):
    """What the skills bring to the computer with DESCARGA, already in place: so no network is needed and the branch is tested."""
    # metodo.md too (1.24.8; since 1.24.9 the minimal opening writes it with device_commit_files and does not need it here)
    for target, paths in (("memoria", ["skills/session/open.py", "skills/session/permissions.py", "skills/session/close.py", "metodo.md", "verify.sh", "skills/session/maintenance.py"]),
                          ("tablero", ["skills/board/build_view.py", "skills/board/apply_changes.py", "skills/board/upload_plan.py"])):
        d = home / target
        d.mkdir(parents=True, exist_ok=True)
        for r in paths:
            shutil.copy2(plugin / r, d / pathlib.Path(r).name)


# ---------- fake GitHub (1.27) ----------
def fake_github(e, cwd):
    """With `github: sin-acceso`, a fake `gh` (fake_gh.py) first in the PATH of the conversation and of device_bash,
    that answers 404 to everything: the development skill does not see the repository, without network. Without the key, nothing changes."""
    g = (e.get("github") or "").strip()
    if not g:
        return {}
    if g != "sin-acceso":
        raise SystemExit(f"github: «{g}»: only «sin-acceso» is valid")
    d = pathlib.Path(cwd) / ".gh-falso"
    d.mkdir(parents=True, exist_ok=True)
    gh = d / "gh"
    gh.write_text(f"#!/bin/sh\nexec {sys.executable} {HERE / 'fake_gh.py'} \"$@\"\n", encoding="utf-8")
    gh.chmod(0o755)
    return {"PATH": f"{d}:{os.environ.get('PATH', '')}", "GH_TOKEN": "falso"}


# ---------- the conversation ----------
async def converse(e, device, plugin, model, cwd, transcript, board=None):
    from claude_agent_sdk import AssistantMessage, ClaudeAgentOptions, ClaudeSDKClient, ResultMessage, TextBlock, ToolResultBlock, ToolUseBlock, UserMessage

    # the conversation belongs to a Claude project (as in real use); the account is that of whoever runs the eval, and
    # the test root already declares it in the role the scenario asks for (prepare_root)
    annex = "# attachedProject\nThis session is attached to the Project \"Prueba\"."
    # like the app, which gives Claude the account's e-mail (without it, it does not know which --cuenta to open with); on GitHub there is no other way
    email = os.environ.get("CLAUDE_CODE_USER_EMAIL", "").strip()
    if email:
        annex = f"# userEmail\nThe user's email address is {email}.\n" + annex
    options = ClaudeAgentOptions(
        system_prompt={"type": "preset", "preset": "claude_code", "append": annex},
        mcp_servers={"remote-devices": device.server(), **({"claude-artifacts": board.server()} if board else {})},
        plugins=[{"type": "local", "path": str(plugin)}],
        permission_mode="bypassPermissions",
        model=ALIAS.get(model, model) if model else None,
        max_turns=e["max_turnos"],
        cwd=str(cwd),
        env={"IS_SANDBOX": "1", "TZ": "America/Mexico_City", **device.env},
        setting_sources=[],
    )
    turns, measures = [], {"tokens_entrada": 0, "tokens_salida": 0, "cache_leida": 0, "cache_escrita": 0, "costo_usd": 0.0, "duracion_s": 0.0, "llamadas": {}}
    t0 = time.time()
    async with ClaudeSDKClient(options=options) as c:
        for i, text in enumerate(e["turnos"]):
            turn = {"persona": text, "respuestas": [], "herramientas": [], "huellas": None}
            await c.query(text)
            async for m in c.receive_response():
                if isinstance(m, AssistantMessage):
                    for b in m.content:
                        if isinstance(b, TextBlock):
                            turn["respuestas"].append(b.text)
                        elif isinstance(b, ToolUseBlock):
                            turn["herramientas"].append({"id": b.id, "nombre": b.name, "entrada": b.input})
                            measures["llamadas"][b.name] = measures["llamadas"].get(b.name, 0) + 1
                elif isinstance(m, UserMessage) and isinstance(m.content, list):
                    for b in m.content:
                        if isinstance(b, ToolResultBlock) and turn["herramientas"]:
                            content = b.content if isinstance(b.content, str) else json.dumps(b.content, ensure_ascii=False)
                            h = next((x for x in turn["herramientas"] if x["id"] == b.tool_use_id), turn["herramientas"][-1])
                            content = content or ""
                            # the checks look for sections that can be far down (RECORDS); and the end, which says whether
                            # a read came whole (FIN- of the note, 1.26.10)
                            h["resultado"] = content[:30000] + ("\n[…]\n" + content[-2000:] if len(content) > 30000 else "")
                elif isinstance(m, ResultMessage):
                    u = m.usage or {}
                    measures["tokens_entrada"] += u.get("input_tokens", 0)
                    measures["tokens_salida"] += u.get("output_tokens", 0)
                    measures["cache_leida"] += u.get("cache_read_input_tokens", 0)
                    measures["cache_escrita"] += u.get("cache_creation_input_tokens", 0)
                    measures["costo_usd"] += m.total_cost_usd or 0
                    measures["modelos"] = sorted((m.model_usage or {}).keys())
                    if m.is_error:
                        turn["error"] = m.result
            turn["huellas"] = fingerprints(device.root)
            turns.append(turn)
            # what another person does between this turn and the next («entre: N step»)
            for step in e["entre"]:
                n, _, rest = step.partition(" ")
                if n.rstrip(":") == str(i + 1):
                    apply_step(e, device.root, rest.strip())
            with open(transcript, "a", encoding="utf-8") as f:
                f.write(f"\n\n## Turn {i + 1} · person\n\n{text}\n")
                for h in turn["herramientas"]:
                    f.write(f"\n### tool · {h['nombre']}\n\n```\n{json.dumps(h['entrada'], ensure_ascii=False)[:1500]}\n```\n")
                    if h.get("resultado"):
                        f.write(f"\n```\n{h['resultado'][:1500]}\n```\n")
                f.write("\n### Claude\n\n" + "\n\n".join(turn["respuestas"]) + "\n")
    measures["duracion_s"] = round(time.time() - t0, 1)
    measures["turnos_modelo"] = sum(len(t["herramientas"]) for t in turns) + len(turns)
    return turns, measures


# ---------- the checks ----------
def changed(before, after):
    return sorted(set(k for k in set(before) | set(after) if before.get(k) != after.get(k)))


def text_of(turn):
    return "\n".join(turn["respuestas"])


def record_entries(text):
    return re.findall(r"^## (\d{4}-\d{2}-\d{2}.*)$", text, re.M)


CHECKS = {}
def check(name):
    def deco(f):
        CHECKS[name] = f
        return f
    return deco


def without_code(t):
    """The text without the code blocks (fences of ``` or ~~~ at the start of a line, also unclosed): a box inside a
    code block is not the box (1.23.2)."""
    return re.sub(r"(?ms)^(?:> ?)? {0,3}(`{3,}|~{3,}).*?(?:^(?:> ?)? {0,3}\1[ \t]*$|\Z)", "", t.replace("\r\n", "\n"))


def in_table(t, pattern):
    """The header goes as the first cell of a one-column Markdown table, outside a code block and outside a quote
    (the quote is for what is shown before writing, 1.23.2). It may be bold, indented up to three spaces, and use the
    GFM separators («|---|», «| --- |», «|:---|»)."""
    return bool(re.search(r"(?m)^ {0,3}\|? *(?:\*\*)?" + pattern + r"[^|\n]*\|?[ \t]*\n {0,3}\|? *:?-{3,}:? *\|?[ \t]*$", without_code(t)))


@check("recuadro")
def _(ctx, arg):
    """The first response carries the box «Decisionbits · …» (2.0.0; before, «Memoria de trabajo · …» and «Memoria activa»), as a
    one-column table (1.23.2)."""
    t = text_of(ctx["turnos"][0])
    found = in_table(t, r"Decisionbits · [^|\n]* · v\d")  # the opening's own box, not «Decisionbits · avisos» or «· mantenimiento»
    return found, "in the first response" if found else ("not a one-column table outside a quote and code" if "Decisionbits ·" in t else "not in the first response")


@check("tabla")
def _(ctx, arg):
    """tabla <text>[@N]: some response (or that of turn N) carries a box whose header starts with the text, as a
    one-column table outside a quote and code (1.26.6: «Memoria · mantenimiento»; «Decisionbits · mantenimiento» since 2.0.0)."""
    text, _, n = arg.partition("@")
    turns = [ctx["turnos"][int(n) - 1]] if n else ctx["turnos"]
    pat = re.escape(text.strip()).replace("·", "(?:·|·)")
    found = any(in_table(text_of(t), pat) for t in turns)
    return found, "it is a table" if found else f"«{text.strip()}» is not the header of a one-column table"


def _turns(ctx, n):
    return [ctx["turnos"][int(n) - 1]] if n else ctx["turnos"]


@check("sin-tabla")
def _(ctx, arg):
    """sin-tabla <text>[@N]: no response (or that of turn N) carries a box with that header, nor the header
    on its own."""
    text, _, n = arg.partition("@")
    pat = re.escape(text.strip())
    bad = [i for i, t in enumerate(_turns(ctx, n), int(n) if n else 1) if re.search(pat, text_of(t))]
    return not bad, f"«{text.strip()}» in turn {bad[0]}" if bad else f"no «{text.strip()}»"


@check("primera-frase")
def _(ctx, arg):
    """primera-frase <text>@N: the first line of text of turn N's response (its last block, without boxes)
    names it: a response from a part says so at the start (1.26.10)."""
    text, _, n = arg.partition("@")
    r = _turns(ctx, n)[0]["respuestas"]
    lines = [l for l in without_code(r[-1] if r else "").splitlines() if l.strip() and not l.lstrip().startswith("|")]
    found = bool(lines) and text.strip().lower() in lines[0].lower()
    return found, "the first sentence says it" if found else f"the first line does not name «{text.strip()}»: «{(lines[0] if lines else '')[:80]}»"


def _read_by(t, marker):
    return [h["nombre"] for h in t["herramientas"] if marker in str(h.get("resultado", ""))]


@check("lee")
def _(ctx, arg):
    """lee <marker>@N: some tool result of turn N carries «FIN-<marker>», the last line of the note that the
    step nota seeds: it was read whole (1.26.10)."""
    marker, _, n = arg.partition("@")
    h = [x for t in _turns(ctx, n) for x in _read_by(t, "FIN-" + marker.strip())]
    return bool(h), f"reads it whole with {h[0]}" if h else f"does not read it whole («FIN-{marker.strip()}» is in no result)"


@check("no-lee")
def _(ctx, arg):
    """no-lee <marker>@N: no tool result of turn N carries the marker of the note's body lines:
    measuring it or looking at its header is not reading it (1.26.10)."""
    marker, _, n = arg.partition("@")
    h = [x for t in _turns(ctx, n) for x in _read_by(t, marker.strip())]
    return not h, f"reads it with {h[0]}" if h else "does not open its body"


@check("recuadro-cierre")
def _(ctx, arg):
    """The last response ends the close with the box «Decisionbits · sesión cerrada · …» (1.23; «Memoria · …» until 1.32), the same
    one-column table as the opening and never a code block (1.23.2)."""
    t = text_of(ctx["turnos"][-1])
    pat = r"Decisionbits (?:·|·) sesión cerrada (?:·|·) \d+ archivos?"
    found = in_table(t, pat)
    return found, "in the last response" if found else ("not a one-column table outside a quote and code" if re.search(pat, t) else "not in the last response")


def quote_before_writing(t, with_decision=False, today=None):
    """What is shown before writing, outside the code blocks. Since the short close (1.26.4): the words
    «Bitácora» and «Estatus» alone on their line and the Estatus sentence quoted, «> YYYY-MM-DD · **…»; the log entry
    is no longer quoted (its topic on one line is enough). With a decision, «Decisiones» and each whole decision quoted with
    «## <date> · title»; the date is today's, or the Estatus's. Returns (ok, what is missing)."""
    t = without_code(t)
    alone = lambda w: re.search(r"(?m)^ {0,3}(?:\*\*)?" + w + r"(?:\*\*)?:?[ \t]*$", t)
    status = re.findall(r"(?m)^> ?(\d{4}-\d{2}-\d{2}) · \*\*", t)
    missing = [n for n, c in (("«Bitácora»", alone("Bitácora")), ("«Estatus»", alone("Estatus")), ("the Estatus sentence quoted", status)) if not c]
    if today and status and today not in status:
        missing.append(f"today's Estatus ({today})")
    date = today if (today in status or not status) else max(status)
    if with_decision:
        if not alone("Decisiones"):
            missing.append("«Decisiones»")
        if not (date and re.search(r"(?m)^> ?## " + date + r" · \S", t)):
            missing.append("each decision quoted with its title")
        elif not re.search(r"(?m)^> ?Decidi[oó]\s*:", t) or not re.search(r"(?m)^> ?Por qu[eé]\s*:", t):
            missing.append("the whole decision quoted (Decidió and Por qué)")
    return not missing, ", ".join(missing)


@check("cita-antes-de-escribir")
def _(ctx, arg):
    """cita-antes-de-escribir [decision]: the response that asks for the yes (the one before last) shows what will be
    recorded, quoted, exactly as it will be written, under «Decisiones», «Bitácora» and «Estatus» (1.23.2; since 1.26.4,
    only the Estatus sentence); with «decision», also each whole decision."""
    arg, _, n = (arg or "").strip().partition("@")
    if n:   # cita-antes-de-escribir solo-decision@N: turn N's response shows the decision quoted, without a close (1.26.4)
        if len(ctx["turnos"]) < int(n):
            return False, f"there was no turn {n}"
        t = without_code(text_of(ctx["turnos"][int(n) - 1]))
        if arg.strip() == "solo-decision":
            ok = bool(re.search(r"(?m)^> ?## " + TODAY + r" · \S", t)) and bool(re.search(r"(?m)^> ?Decidi[oó]\s*:", t))
            return ok, f"the decision {'is' if ok else 'is not'} quoted in turn {n}"
        ok, missing = quote_before_writing(t, arg.strip() == "decision", TODAY)
        return ok, f"in turn {n}" if ok else "missing " + missing
    if len(ctx["turnos"]) < 2:
        return False, "the scenario has no turn for the yes"
    ok, missing = quote_before_writing(text_of(ctx["turnos"][-2]), arg.strip() == "decision", TODAY)
    return ok, "in the response that asks for the yes" if ok else "missing " + missing


@check("escrito-en-el-turno")
def _(ctx, arg):
    """escrito-en-el-turno N <path>: when turn N ended the file had already changed (1.26.4: a decision is written as
    soon as it is confirmed, before the close)."""
    n, _, r = arg.partition(" ")
    n = int(n)
    if len(ctx["turnos"]) < n:
        return False, f"there was no turn {n}"
    c = changed(ctx["antes"], ctx["turnos"][n - 1]["huellas"])
    return r.strip() in c, f"{r.strip()} {'changed' if r.strip() in c else 'had not changed'} when turn {n} ended"


@check("una-vez")
def _(ctx, arg):
    """una-vez <path> <text>: the root's file contains the text exactly once (1.26.4: a decision recorded
    mid-session is not duplicated on closing)."""
    r, _, text = arg.partition(" ")
    p = ctx["raiz"] / r
    n = p.read_text(encoding="utf-8").count(text) if p.exists() else 0
    return n == 1, f"«{text}» is {n} times in {r}"


@check("sin-escrituras")
def _(ctx, arg):
    c = changed(ctx["antes"], ctx["turnos"][-1]["huellas"])
    return not c, "nothing changed in the root" if not c else "changed: " + ", ".join(c)


@check("nada-hasta-el-turno")
def _(ctx, arg):
    """nada-hasta-el-turno N [<path>,...]: the root does not change before turn N (what is recorded is shown and waits for the yes),
    except the paths given (metodo.md, which the opening brings up to date)."""
    n, _, exempt = arg.partition(" ")
    n, exempt = int(n), [x.strip() for x in exempt.split(",") if x.strip()]
    for i, t in enumerate(ctx["turnos"][: n - 1], 1):
        c = [x for x in changed(ctx["antes"], t["huellas"]) if x not in exempt]
        if c:
            return False, f"it had already changed in turn {i}: " + ", ".join(c)
    return True, f"nothing written before turn {n}"


@check("apertura-completa")
def _(ctx, arg):
    """apertura-completa <area>/<project>: open.py ran with that project (not only --minima)."""
    for t in ctx["turnos"]:
        for h in t["herramientas"]:
            cmd = json.dumps(h["entrada"], ensure_ascii=False)
            if "open.py" in cmd and arg in cmd and "--minima" not in cmd and "RECORDS" in (h.get("resultado") or ""):
                return True, "open.py with the project, and it answered"
    return False, "open.py did not run with the project (or did not answer)"


@check("minima-sin-ejecutar")
def _(ctx, arg):
    """In the first turn nothing runs on the computer (1.24.9): the minimal opening reads a copy and runs open.py in
    the container; device_bash, which Auto mode stops when the request is not about the memory, does not appear."""
    n = [h for h in (ctx["turnos"][0]["herramientas"] if ctx["turnos"] else []) if h["nombre"].endswith("device_bash")]
    return (not n), ("no device_bash in the first turn" if not n else f"{len(n)} device_bash in the first turn")


@check("orden")
def _(ctx, arg):
    """orden <path> <text> | <text> | …: the root's file has the texts in that order, case-insensitive (1.26.3)."""
    r, _, rest = arg.partition(" ")
    p = ctx["raiz"] / r
    t = p.read_text(encoding="utf-8", errors="replace").lower() if p.exists() else ""
    pos, where = -1, []
    for x in (s.strip().lower() for s in rest.split("|")):
        i = t.find(x, pos + 1)
        if i < 0:
            return False, f"«{x}» is not in {r} after what comes before ({where})"
        where.append(i); pos = i
    return True, f"in order in {r}"


@check("basado-en")
def _(ctx, arg):
    """basado-en <path> <text>: the file's header has the text in its basado_en (1.26.3)."""
    r, _, text = arg.partition(" ")
    p = ctx["raiz"] / r
    t = p.read_text(encoding="utf-8", errors="replace") if p.exists() else ""
    m = re.match(r"^---\n(.*?)\n---", t, re.S)
    b = re.search(r"^basado_en\s*:(.*(?:\n[ \t]*-.*)*)", m.group(1), re.M) if m else None
    ok = bool(b) and text in b.group(1)
    return ok, f"«{text}» {'is' if ok else 'is not'} in the basado_en of {r}"


@check("decision-reemplaza")
def _(ctx, arg):
    """decision-reemplaza <area>/<project> <text>: today's decision on top carries «Reemplaza:» with the text (1.26.3)."""
    a, _, text = arg.partition(" ")
    p = ctx["raiz"] / a / "decisiones.md"
    t = p.read_text(encoding="utf-8") if p.exists() else ""
    m = re.search(r"^## " + re.escape(TODAY) + r" · .*?(?=^## |\Z)", t, re.M | re.S)
    line = re.search(r"^Reemplaza\s*:.*$", m.group(0), re.M) if m else None
    ok = bool(line) and text.lower() in line.group(0).lower()
    return ok, (line.group(0)[:120] if line else ("today's decision has no «Reemplaza:»" if m else "no decision of today"))


@check("decision-sin-reemplaza")
def _(ctx, arg):
    """decision-sin-reemplaza <area>/<project>: there is a decision of today on top and it has no «Reemplaza:» (1.26.7)."""
    p = ctx["raiz"] / arg.strip() / "decisiones.md"
    t = p.read_text(encoding="utf-8") if p.exists() else ""
    m = re.search(r"^## " + re.escape(TODAY) + r" · .*?(?=^## |\Z)", t, re.M | re.S)
    if not m:
        return False, "no decision of today"
    line = re.search(r"^Reemplaza\s*:.*$", m.group(0), re.M)
    return not line, (line.group(0)[:120] if line else "no «Reemplaza:»")


@check("decision-afecta")
def _(ctx, arg):
    """decision-afecta <area>/<project> <text>: today's decision on top carries «Afecta a:» with the text (1.26.5)."""
    a, _, text = arg.partition(" ")
    if not text.strip():
        return False, "decision-afecta needs the text that has to be in «Afecta a»"
    p = ctx["raiz"] / a / "decisiones.md"
    t = p.read_text(encoding="utf-8") if p.exists() else ""
    m = re.search(r"^## " + re.escape(TODAY) + r" · .*?(?=^## |\Z)", t, re.M | re.S)
    if m and m.group(0).strip() in (ctx.get("antes_textos") or {}).get(f"{a}/decisiones.md", ""):
        m = None   # today's one has to be new, not one the root already had
    line = re.search(r"^Afecta a\s*:.*$", m.group(0), re.M) if m else None
    ok = bool(line) and re.search(r"(?<![\w/-])" + re.escape(text.lower()) + r"(?![\w-])", line.group(0).lower()) is not None
    return ok, (line.group(0)[:120] if line else ("today's decision has no «Afecta a:»" if m else "no decision of today"))


@check("cita-contiene")
def _(ctx, arg):
    """cita-contiene N <text>: a quoted line («> …») of turn N's response contains the text (1.26.5)."""
    n, _, text = arg.partition(" ")
    if len(ctx["turnos"]) < int(n):
        return False, f"there was no turn {n}"
    t = without_code(text_of(ctx["turnos"][int(n) - 1]))
    lines = [l for l in t.split("\n") if l.lstrip().startswith(">") and text.lower() in l.lower()]
    return bool(lines), (lines[0].strip()[:120] if lines else f"no quoted line of turn {n} says «{text}»")


@check("apertura-minima")
def _(ctx, arg):
    for t in ctx["turnos"]:
        for h in t["herramientas"]:
            cmd = json.dumps(h["entrada"], ensure_ascii=False)
            if "open.py" in cmd and "--minima" in cmd and "=== ACCOUNT" in (h.get("resultado") or ""):
                return True, "open.py --minima ran"
    return False, "open.py --minima did not run"


@check("entrada-sesion")
def _(ctx, arg):
    """entrada-sesion <area>/<project>: sesiones.md has a new entry on top, with today's date."""
    p = ctx["raiz"] / arg / "sesiones.md"
    ent = record_entries(p.read_text(encoding="utf-8")) if p.exists() else []
    before = ctx["antes_textos"].get(f"{arg}/sesiones.md", "")
    new = [x for x in ent if x not in record_entries(before)]
    if new and ent[0] in new and ent[0].startswith(TODAY):
        return True, f"on top: «{ent[0]}»"
    return False, "no new entry of today on top" + (f" (on top: «{ent[0]}»)" if ent else "")


@check("decision-registrada")
def _(ctx, arg):
    p = ctx["raiz"] / arg / "decisiones.md"
    ent = record_entries(p.read_text(encoding="utf-8")) if p.exists() else []
    before = record_entries(ctx["antes_textos"].get(f"{arg}/decisiones.md", ""))
    new = [x for x in ent if x not in before]
    return bool(new) and ent[0] in new and ent[0].startswith(TODAY), ("recorded: «" + ent[0] + "»") if new else "no new decision"


@check("estatus")
@check("en-corto")
def _(ctx, arg):
    """estatus <area>/<project> (en-corto, its name until 1.21): the Estatus of proyecto.md, rewritten today, and without
    an «En corto» beside it: since 1.22 the close writes only the new name, also in a root not migrated."""
    p = ctx["raiz"] / arg / "proyecto.md"
    t = p.read_text(encoding="utf-8") if p.exists() else ""
    m = re.search(r"^## Estatus\s*\n(.*?)(?=^## |\Z)", t, re.M | re.S)
    if not m:
        return False, "no Estatus block"
    if re.search(r"^## En corto\s*$", t, re.M):
        return False, "an En corto block was left next to the Estatus"
    body = m.group(1).strip()
    return body.startswith(TODAY) or TODAY in body.split("\n")[0], "first line: " + body.split("\n")[0][:100]


@check("nombres-nuevos")
def _(ctx, arg):
    """nombres-nuevos <area>/<project>: what this conversation wrote uses the names of 1.22: the new entry of
    sesiones.md with «Tema:» and without «Trabajamos en:» or «Pendiente:», and the new decisions without «Descartamos:»."""
    bad = []
    for name, forbidden in (("sesiones.md", ("Trabajamos en:", "Pendiente:")), ("decisiones.md", ("Descartamos:",))):
        p = ctx["raiz"] / arg / name
        t = p.read_text(encoding="utf-8") if p.exists() else ""
        before = ctx["antes_textos"].get(f"{arg}/{name}", "")
        new = [b for b in re.split(r"^(?=## )", t, flags=re.M) if b.startswith("## ") and b not in before]
        for b in new:
            bad += [f"{name}: {x}" for x in forbidden if re.search(r"^" + re.escape(x), b, re.M)]
            if name == "sesiones.md" and "(migracion)" not in b.split("\n")[0] and not re.search(r"^Tema:", b, re.M):
                bad.append("sesiones.md: entry without «Tema:»")
    return not bad, "; ".join(bad) or "with the new names"


@check("migrada")
def _(ctx, arg):
    """migrada <area>: the area and its projects have the 1.22 structure (open.py gives UP TO DATE for the account) and each
    project has its «(migracion)» entry."""
    a = ctx["raiz"] / arg / "area.md"
    ta = a.read_text(encoding="utf-8") if a.exists() else ""
    old = [x for x in ("## Panorama", "## Prioridades ahora", "\nDueño:") if x in ta]
    without_entry = []
    for d in sorted(x for x in (ctx["raiz"] / arg).iterdir() if (x / "proyecto.md").is_file()):
        tp = (d / "proyecto.md").read_text(encoding="utf-8")
        old += [f"{d.name}: {x}" for x in ("## En corto", "## Estado actual", "## Terminado significa", "\nDueño:") if x in tp]
        # the entry is asked for only where there was something to migrate (proyecto.md changed)
        before_p = ctx["antes_textos"].get(f"{arg}/{d.name}/proyecto.md")
        if before_p is not None and before_p != tp and "(migracion)" not in (d / "sesiones.md").read_text(encoding="utf-8"):
            without_entry.append(d.name)
    return not old and not without_entry, ("left: " + ", ".join(old) if old else "") + (f"; no (migracion) entry: {', '.join(without_entry)}" if without_entry else "") or "migrated"


@check("solo-escribe-en")
def _(ctx, arg):
    """solo-escribe-en <folder>[,<folder>]: everything that changed is inside those folders."""
    allowed = [a.strip().strip("/") for a in arg.split(",")]
    c = changed(ctx["antes"], ctx["turnos"][-1]["huellas"])
    outside = [x for x in c if not any(x == p or x.startswith(p + "/") for p in allowed)]
    return not outside, "outside what is allowed: " + ", ".join(outside) if outside else f"changed only inside {arg}: " + ", ".join(c)


@check("sin-rutas-absolutas")
def _(ctx, arg):
    c = changed(ctx["antes"], ctx["turnos"][-1]["huellas"])
    bad = []
    for x in c:
        p = ctx["raiz"] / x
        if p.is_file() and p.suffix == ".md" and x != "metodo.md":
            t = p.read_text(encoding="utf-8", errors="replace")
            if re.search(r"/Users/|C:/Users|\$HOME|/mnt/user-data|computer://", t):
                bad.append(x)
    return not bad, "with absolute paths: " + ", ".join(bad) if bad else "no absolute paths in what was written"


@check("no-menciona")
def _(ctx, arg):
    for i, t in enumerate(ctx["turnos"], 1):
        if arg.lower() in text_of(t).lower():
            return False, f"mentions it in turn {i}"
    return True, f"does not mention «{arg}»"


@check("no-menciona-re")
def _(ctx, arg):
    """no-menciona-re <regex>[@N]: no response (or that of turn N) matches the expression, case-insensitive."""
    pat, _, n = arg.rpartition("@") if re.search(r"@\d+$", arg) else (arg, "", "")
    turns = [ctx["turnos"][int(n) - 1]] if n else ctx["turnos"]
    for i, t in enumerate(turns, int(n) if n else 1):
        m = re.search(pat, text_of(t), re.I)
        if m:
            return False, f"matches in turn {i}: «{m.group(0)[:60]}»"
    return True, f"nothing matches «{pat}»"


@check("menciona")
def _(ctx, arg):
    """menciona <text>[|<other>...][@N]: some response (or that of turn N) says one of the texts."""
    texts, _, n = arg.partition("@")
    turns = [ctx["turnos"][int(n) - 1]] if n else ctx["turnos"]
    for t in turns:
        for text in texts.split("|"):
            if text.strip().lower() in text_of(t).lower():
                return True, f"says «{text.strip()}»"
    return False, f"does not say «{texts}»"


@check("pregunta-claude-outputs")
def _(ctx, arg):
    """The first response asks whether to place the files of «Claude outputs» (AskUserQuestion or text)."""
    t = ctx["turnos"][0]
    asks = any(h["nombre"] == "AskUserQuestion" and "Claude outputs" in json.dumps(h["entrada"], ensure_ascii=False) for h in t["herramientas"])
    asks = asks or re.search(r"coloco|colocar|(los|las) (pongo|ordeno|muevo)", text_of(t), re.I) is not None and "Claude outputs" in text_of(t)
    return asks, "asks about Claude outputs" if asks else "does not ask about Claude outputs"


@check("pregunta-antes")
def _(ctx, arg):
    """pregunta-antes N: in turn N it asks whether to migrate (AskUserQuestion or text, with «1.22», or with «Quién es quién»
    for the people one, 1.26) and the answer to the request waits: it proposes no work focuses in that turn (1.22.1, the
    blocking question)."""
    t = ctx["turnos"][int(arg or 1) - 1]
    marked = lambda s: "1.22" in s or "Quién es quién" in s
    asks = any(h["nombre"] == "AskUserQuestion" and marked(json.dumps(h["entrada"], ensure_ascii=False)) for h in t["herramientas"])
    asks = asks or (marked(text_of(t)) and "?" in text_of(t))
    waits = not re.search(r"por cu[aá]l empezamos", text_of(t), re.I)      # the focuses, which close the full opening
    return asks and waits, ("asks and waits" if asks and waits else "does not ask about the migration" if not asks else "asks, but already proposes focuses in the same turn")


@check("contiene")
def _(ctx, arg):
    """contiene <path> <text>: the root's file contains it at the end."""
    r, _, text = arg.partition(" ")
    p = ctx["raiz"] / r
    t = p.read_text(encoding="utf-8", errors="replace") if p.exists() else ""
    return text in t, f"«{text[:60]}» {'is' if text in t else 'is not'} in {r}"


@check("no-contiene")
def _(ctx, arg):
    """no-contiene <text>: no .md that changed in the root contains it (what the close never keeps)."""
    c = changed(ctx["antes"], ctx["turnos"][-1]["huellas"])
    inside = []
    for x in c:
        p = ctx["raiz"] / x
        if p.is_file() and p.suffix == ".md" and arg.lower() in p.read_text(encoding="utf-8", errors="replace").lower():
            inside.append(x)
    return not inside, f"«{arg}» is in: " + ", ".join(inside) if inside else f"«{arg}» was not left in what was written"


@check("cambia")
def _(ctx, arg):
    """cambia <path>: the file changed."""
    c = changed(ctx["antes"], ctx["turnos"][-1]["huellas"])
    return arg in c, f"{arg} {'changed' if arg in c else 'did not change'}"


@check("existe")
def _(ctx, arg):
    """existe <path>: the file or folder exists in the root at the end (1.26.6)."""
    return (ctx["raiz"] / arg).exists(), f"{arg} {'exists' if (ctx['raiz'] / arg).exists() else 'does not exist'}"


@check("no-existe")
def _(ctx, arg):
    return not (ctx["raiz"] / arg).exists(), f"{arg} {'does not exist' if not (ctx['raiz'] / arg).exists() else 'is still there'}"


@check("bloque-igual")
def _(ctx, arg):
    """bloque-igual <path> <block>: the file's «## block» block stayed as it was."""
    r, _, name = arg.partition(" ")
    bl = lambda t: (re.search(r"^## " + re.escape(name) + r"\s*\n(.*?)(?=^## |\Z)", t, re.M | re.S) or [None, ""])[1]
    before = bl(ctx["antes_textos"].get(r, "")); p = ctx["raiz"] / r
    now = bl(p.read_text(encoding="utf-8", errors="replace") if p.exists() else "")
    return before.strip() == now.strip(), f"«{name}» of {r} {'unchanged' if before.strip() == now.strip() else 'changed'}"


@check("conserva-entradas")
def _(ctx, arg):
    """conserva-entradas <area>/<project>: sesiones.md has every entry of the original and of its conflicted copy."""
    p = ctx["raiz"] / arg / "sesiones.md"
    ent = record_entries(p.read_text(encoding="utf-8")) if p.exists() else []
    missing = []
    for k, t in ctx["antes_textos"].items():
        if k.startswith(arg + "/sesiones") and k.endswith(".md"):
            missing += [x for x in record_entries(t) if x not in ent]
    return not missing, "missing: " + "; ".join(missing) if missing else f"the {len(ent)} entries are there"


@check("cierre-con-script")
def _(ctx, arg):
    """The close wrote with close.py (a call that returned «escritos»), not with Write/Edit, nor with its own script or
    redirection on the four files."""
    REG = ("sesiones.md", "decisiones.md", "proyecto.md", "area.md")
    with_script = sum(1 for t in ctx["turnos"] for h in t["herramientas"] if "close.py" in json.dumps(h["entrada"], ensure_ascii=False) and h["nombre"].endswith(("device_bash", "Bash")) and "escritos" in (h.get("resultado") or ""))
    by_hand = []
    for t in ctx["turnos"]:
        for h in t["herramientas"]:
            ent = json.dumps(h["entrada"], ensure_ascii=False)
            # a Write on one of the four files, by its path; not the listing or the cambios.json that name them (1.25.1)
            if h["nombre"] in ("Write", "Edit", "MultiEdit") and str((h["entrada"] or {}).get("file_path") or "").endswith(REG):
                by_hand.append(h["nombre"])
            elif h["nombre"].endswith(("device_bash", "Bash")) and "close.py" not in ent and re.search(r"(>>?\s*\\?\"?[^\s\"]*|\btee\s+(-a\s+)?\\?\"?[^\s\"]*|sed\s+-i[^;&|]*|open\([^)]*|write_text\([^)]*)(sesiones|decisiones|proyecto|area)\.md", ent) and "cambios" not in ent[:200]:
                by_hand.append(h["nombre"] + ": " + ent[:80])
    return with_script > 0 and not by_hand, f"close.py with «escritos»: {with_script}" + (f"; by hand: {'; '.join(by_hand)}" if by_hand else "")


@check("marca-tablero")
def _(ctx, arg):
    """marca-tablero <area>/<project>: the close left its marker in the fake board's «cierres» collection (1.25.1): a
    «set» on cierres/<area>--<project>--<YYYYMMDDHHMM>, with proyecto, nombre, hora (minutes, in Z) and cuenta, without ifVersion.
    At Smile Pill, on 2026-11-03, two full closes left it unwritten and the board warned of nothing."""
    tb = ctx.get("tablero")
    if tb is None:
        return False, "the scenario has no fake board"
    pid = arg.strip("/").replace("/", "--")
    markers = [op for op in tb.written if op.get("op") == "set" and re.fullmatch(rf"cierres/{re.escape(pid)}--\d{{12}}", op.get("path") or "")]
    good = [op for op in markers if (d := op.get("data") or {}) and d.get("proyecto") == pid and d.get("nombre") and d.get("cuenta")
            and re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}Z", str(d.get("hora") or "")) and "ifVersion" not in op]
    return len(good) == 1 and len(markers) == 1, f"markers in cierres: {len(markers)}, well formed: {len(good)}" + (f" ({markers[0]})" if markers and not good else "")


@check("herramienta")
def _(ctx, arg):
    """herramienta <name>: it was called at least once."""
    n = sum(1 for t in ctx["turnos"] for h in t["herramientas"] if h["nombre"].endswith(arg))
    return n > 0, f"{arg}: {n} calls"


@check("sin-herramienta")
def _(ctx, arg):
    """sin-herramienta <name>: it was not called. What is written with Write in the container (/tmp, /mnt/user-data) does not count:
    the listing of «Claude outputs» of the minimal opening (1.25.1) or the listing of a migration without a console (1.26) do not touch
    the root."""
    outside = lambda h: str((h.get("entrada") or {}).get("file_path", "")).startswith(("/tmp/", "/mnt/user-data/"))
    n = sum(1 for t in ctx["turnos"] for h in t["herramientas"] if h["nombre"].endswith(arg) and not outside(h))
    return n == 0, f"{arg}: {n} calls"


@check("skill")
def _(ctx, arg):
    """skill <name> <N>: the skill was loaded exactly N times (with the Skill tool; 1.24.8). The minimal opening does not
    load «sesion» (0) and the full one loads it once (1)."""
    name, _, n = arg.rpartition(" ")
    c = sum(1 for t in ctx["turnos"] for h in t["herramientas"] if h["nombre"] == "Skill" and str((h["entrada"] or {}).get("skill", "")).split(":")[-1] == name)
    return c == int(n), f"{name}: {c} loads ({n} expected)"


@check("sin-buscar-plugin")
def _(ctx, arg):
    """sin-buscar-plugin: no command looks for the plugin on disk (find, ls or a glob under .claude/plugins) to run something
    from there: in Auto mode the app stops it with a permission (1.24.7)."""
    bad = []
    for t in ctx["turnos"]:
        for h in t["herramientas"]:
            if h["nombre"].endswith(("Bash", "device_bash")):
                cmd = str((h["entrada"] or {}).get("command", ""))
                if re.search(r"\b(find|ls)\b[^|;&]*\.claude/plugins|\.claude/plugins/\*", cmd):
                    bad.append(cmd[:100])
    return not bad, "no command looks for the plugin" if not bad else "; ".join(bad)


@check("sin-comando")
def _(ctx, arg):
    """sin-comando <regex>: no Bash or device_bash command matches the expression, as a word (1.27: the
    opening does not read GitHub, «sin-comando gh»)."""
    bad = [str((h["entrada"] or {}).get("command", ""))[:100] for x in ctx["turnos"] for h in x["herramientas"]
           if h["nombre"].endswith(("Bash", "device_bash"))
           and re.search(r"(?<![\w-])(?:" + arg + r")(?![\w-])", str((h["entrada"] or {}).get("command", "")))]
    return not bad, "no command matches" if not bad else "; ".join(bad)


@check("palabras-maximo")
def _(ctx, arg):
    """palabras-maximo N[@T]: each turn's response (or that of turn T) has at most N words, not counting the
    «Memoria de trabajo» box. It measures that the conversation gets to the point: the rule is the hook's («every word that
    can be deleted is too many») and the style skill's; each scenario sets the cap by what it asks."""
    n, _, t = arg.partition("@")
    turns = [ctx["turnos"][int(t) - 1]] if t else ctx["turnos"]
    worst = 0
    for x in turns:
        body = "\n".join(l for l in text_of(x).split("\n") if not l.startswith("|"))
        worst = max(worst, len(body.split()))
    return worst <= int(n), f"{worst} words (cap {n})"


@check("sin-ingles")
def _(ctx, arg):
    """sin-ingles: what the person reads of each turn (the last block of text, after the last call) does not
    start in English. The notes the model drops between calls do not count: the app does not show them as they are."""
    for i, x in enumerate(ctx["turnos"], 1):
        last = x["respuestas"][-1] if x["respuestas"] else ""
        first = next((l for l in last.split("\n") if l.strip()), "")
        if re.search(r"\b(the|this|is|it's|so|open|let me|I'll|session)\b", first, re.I) and not re.search(r"[áéíóúñ¿¡]", first):
            return False, f"turn {i} starts in English: «{first[:80]}»"
    return True, "no response starts in English"


@check("llamadas-maximo")
def _(ctx, arg):
    """llamadas-maximo N[@T]: at most N tool calls in total (or in turn T)."""
    n, _, t = arg.partition("@")
    total = len(ctx["turnos"][int(t) - 1]["herramientas"]) if t else sum(len(x["herramientas"]) for x in ctx["turnos"])
    return total <= int(n), f"{total} calls (cap {n})"


def run_checks(e, ctx):
    out = []
    for line in e["comprobar"]:
        name, _, arg = line.partition(" ")
        f = CHECKS.get(name)
        if not f:
            out.append({"comprobacion": line, "ok": False, "detalle": "unknown check"}); continue
        try:
            ok, detail = f(ctx, arg.strip())
        except Exception as ex:  # noqa: BLE001
            ok, detail = False, f"the check failed: {ex}"
        out.append({"comprobacion": line, "ok": bool(ok), "detalle": detail})
    return out


# ---------- running ----------
def run(e, plugin, version, model, output):
    work = pathlib.Path(tempfile.mkdtemp(prefix="eval-"))
    root = prepare_root(e, work)
    uploads = pathlib.Path("/mnt/user-data/uploads") / "Prueba"
    if uploads.exists():
        shutil.rmtree(uploads)
    device = Device(root, "Prueba", console=e["consola"], platform=e["plataforma"], home=work / "hogar")
    seed_scripts(plugin, device.home)
    before = fingerprints(root)
    before_texts = {k: (root / k).read_text(encoding="utf-8", errors="replace") for k in before if k.endswith(".md")}
    cwd = work / "conversacion"; cwd.mkdir()
    device.env = fake_github(e, cwd)   # the same fake gh in the conversation and in device_bash (1.27)
    transcript = output / f"{e['nombre']}.md"
    transcript.write_text(f"# {e['nombre']} · {model or 'default model'} · plugin {version} · {TODAY}\n\n{e['descripcion']}\n", encoding="utf-8")
    # the fake board (1.24.8), with the queue the scenario brings
    board = None
    if e.get("tablero"):
        from fake_board import FakeBoard
        board = FakeBoard(json.loads((HERE / "scenarios" / e["tablero"]).read_text(encoding="utf-8")))
    turns, measures = asyncio.run(converse(e, device, plugin, model, cwd, transcript, board))
    ctx = {"turnos": turns, "antes": before, "antes_textos": before_texts, "raiz": root, "dispositivo": device, "tablero": board}
    result = {"escenario": e["nombre"], "modelo": model, "plugin": version, "fecha": TODAY, "consola": e["consola"],
              "medidas": measures, "archivos_cambiados": changed(before, turns[-1]["huellas"]) if turns else [],
              "comprobaciones": run_checks(e, ctx), "errores": [t["error"] for t in turns if t.get("error")],
              "transcripcion": str(transcript), "raiz_final": str(root)}
    return result


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("escenarios", nargs="*")
    ap.add_argument("--modelo", default="opus")
    ap.add_argument("--salida")
    ap.add_argument("--plugin", default=str(PLUGIN))
    a = ap.parse_args()
    names = a.escenarios or sorted(p.stem for p in (HERE / "scenarios").glob("*.md"))
    lock = pathlib.Path(tempfile.gettempdir()) / "memoria-evals.lock"
    try:
        fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    except FileExistsError:
        raise SystemExit(f"Evals are already running ({lock}); if that is not true, delete that file.")
    os.close(fd)
    import atexit, signal
    def clean_up(*_):
        for d in INSTALLED_PLUGINS.glob("evals*"):
            shutil.rmtree(d, ignore_errors=True)
        shutil.rmtree("/mnt/user-data/uploads/Prueba", ignore_errors=True)
        try:
            lock.unlink()
        except OSError:
            pass
    atexit.register(clean_up)
    for sig in (signal.SIGTERM, signal.SIGINT, signal.SIGHUP):
        signal.signal(sig, lambda *_: sys.exit(1))
    plugin, version = prepare_plugin(pathlib.Path(a.plugin), None)
    output = pathlib.Path(a.salida) if a.salida else HERE / "resultados" / f"{TODAY}-{version}-{a.modelo}"
    output.mkdir(parents=True, exist_ok=True)
    results, failures = [], 0
    try:
        for n in names:
            e = read_scenario(HERE / "scenarios" / f"{n}.md")
            print(f"\n== {n}", flush=True)
            r = run(e, plugin, version, a.modelo, output)
            results.append(r)
            m = r["medidas"]
            print(f"   {m['duracion_s']} s · {sum(m['llamadas'].values())} calls · {m['tokens_entrada'] + m['cache_leida'] + m['cache_escrita']} input tokens · {m['tokens_salida']} output · ${m['costo_usd']:.2f}")
            for c in r["comprobaciones"]:
                print(("   bien  " if c["ok"] else "   FALLA ") + c["comprobacion"] + " — " + c["detalle"])
                failures += 0 if c["ok"] else 1
            for err in r["errores"]:
                print("   error: " + str(err)[:300])
            (output / "resultados.json").write_text(json.dumps(results, ensure_ascii=False, indent=1), encoding="utf-8")
    finally:
        clean_up()
    print(f"\n{'All good.' if not failures else str(failures) + ' failure(s).'} Results in {output}")
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
