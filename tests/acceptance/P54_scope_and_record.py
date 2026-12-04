#!/usr/bin/env python3
"""P54 · A short fixed scope, and what is registered (escenarios de la pieza, decisión
shared-memory/plugin-memoria#2026-12-01-4, del encargo de P54 y P55).

- Ten steps are written. Dado a close that leaves «Siguientes pasos» with ten tasks, Cuando close.py writes, Entonces
  proyecto.md and the log entry are written, as today.
- Eleven are written, and said in one line (shared-memory/plugin-memoria#2026-12-02; changed by
  decisionbits-product/plugin's decision of 2026-12-02 that makes the cap a writing rule the session applies). Dado a
  close whose replacements leave eleven tasks, Cuando close.py runs, Entonces it exits with 0, writes the log entry,
  the decisions and proyecto.md, returns «pasos_de_mas» with eleven, and its answer says in one line that the limit is
  ten and how many it leaves, without asking which leave: weighing a new step is the session's, before the close. A
  numbered list counts as the opening counts it.
- The check counts them without writing. Dado the same close, Cuando it is called with --comprobar, Entonces it exits
  with 0, writes nothing and returns «pasos_de_mas» with eleven.
- A project that already has more is written and said. Dado a project with twelve tasks, Cuando a close rewrites only
  its Estatus, Entonces it is written and returns «pasos_de_mas» with twelve, said in one line and not asked; Cuando the
  close removes two, Entonces it is written with none.
- A decision mid-session is not stopped by the limit. Dado that project with twelve tasks, Cuando a decision is registered
  alone, Entonces it is written.
- The opening proposes no focus. Dado the full opening, Entonces neither its RESPUESTA nor the skill «session» asks for a
  proposal of focuses or «¿por cuál empezamos?».
- What is registered as a decision. Dado the contract (`conventions/writing.md`, section 4) and the close
  (`session/close.md`), Entonces both say a decision is registered only when it changes the scope, is hard to reverse,
  affects another project or person, or replaces an earlier one, and that the rest goes in «Avances».
- The scope is short and fixed. Dado the structure of proyecto.md (`writing.md`, section 3), Entonces «Alcance» changes
  only by a decision that says it extends it, and «Siguientes pasos» holds at most ten.
- A review hands in only what blocks (`review/SKILL.md`).

Uso, desde la raíz del repositorio: python3 -I tests/acceptance/P54_scope_and_record.py (0 pasa, 1 falla, 2 no se montó).
"""
import atexit, json, pathlib, re, shutil, subprocess, sys, tempfile

sys.dont_write_bytecode = True
AQUI = pathlib.Path(__file__).resolve().parent
REPO = AQUI.parents[1]
SKILLS = REPO / "plugins" / "decisionbits-local" / "skills"
SESION = SKILLS / "session"
CERRAR, ABRIR = SESION / "close.py", SESION / "open.py"
PROYECTO = "ventas/campana"
ANA = "ana@muestra.mx"
CABECERA = "---\nestado: vigente\nactualizado: 2026-11-20\n---\n"


def pasos(n):
    return "".join(f"- Paso {i}.\n" for i in range(1, n + 1))


def raiz_nueva(n_pasos):
    if not CERRAR.is_file() or not ABRIR.is_file():
        raise Montaje(f"no están close.py y open.py en {SESION}")
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="aceptacion-p54-"))
    atexit.register(shutil.rmtree, tmp, True)
    raiz = tmp / "raiz"
    archivos = {
        "guia.md": CABECERA + "# Muestra\n\n## Qué es\nUna organización de muestra.\n\n## Áreas\n"
                   "| Área | Qué lleva | Responsable | Colabora | Quién lee |\n|---|---|---|---|---|\n"
                   "| ventas | Las ventas | Ana Pérez | — | todos |\n\n"
                   "## Quién es quién\n- Ana Pérez · ana@muestra.mx\n",
        "metodo.md": "# Método de trabajo · versión 1.0.0\n",
        "ventas/area.md": CABECERA + "# Ventas\n\n## Proyectos\n- `campana/` — la campaña de fin de año\n",
        f"{PROYECTO}/proyecto.md": CABECERA + "# Campaña\n\n## Estatus\n2026-11-20 · **Empezada.**\n\n"
                                   "## Objetivo\nLanzar la campaña de fin de año.\n\n## Alcance\nEntra: la campaña.\n\n"
                                   f"## Siguientes pasos\n{pasos(n_pasos)}\n## Quién participa\nResponsable: Ana Pérez\n",
        f"{PROYECTO}/sesiones.md": CABECERA + "# Sesiones\n",
        f"{PROYECTO}/decisiones.md": CABECERA + "# Decisiones\n",
    }
    for ruta, texto in archivos.items():
        (raiz / ruta).parent.mkdir(parents=True, exist_ok=True)
        (raiz / ruta).write_text(texto, encoding="utf-8")
    return raiz


class Montaje(Exception):
    pass


SESION_HOY = "## 2026-12-01\nTema: el plan.\nAvances: escrito el plan.\nSesión de: Ana Pérez · plugin 2.0.0"
ESTATUS = "2026-12-01 · **El plan está escrito.**\n- **Siguiente:** lanzarla."
DECISION = {"decisiones": ["## 2026-12-01 · La campaña sale en diciembre\nDecidió: Ana Pérez\nPor qué: porque llega la temporada."]}


def cerrar(n_pasos, cambios, *extra):
    raiz = raiz_nueva(n_pasos)
    antes = {p: (raiz / PROYECTO / p).read_text(encoding="utf-8") for p in ("proyecto.md", "sesiones.md", "decisiones.md")}
    f = raiz.parent / "cambios.json"
    f.write_text(json.dumps(cambios, ensure_ascii=False), encoding="utf-8")
    r = subprocess.run([sys.executable, "-I", str(CERRAR), str(raiz), PROYECTO, str(f), "--cuenta", ANA,
                        "--cualquier-fecha", "--sin-rotar", *extra], cwd=str(REPO), stdin=subprocess.DEVNULL,
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace")
    try:
        j = json.loads(r.stdout.strip().splitlines()[-1]) if r.stdout.strip() else None
    except ValueError:
        j = None
    despues = {p: (raiz / PROYECTO / p).read_text(encoding="utf-8") for p in antes}
    return r.returncode, j or {}, r.stdout, antes, despues


def cambios_con(estatus=True, reemplazos=None):
    pr = {}
    if estatus:
        pr["estatus"] = ESTATUS
    if reemplazos:
        pr["reemplazos"] = reemplazos
    return {"sesion": SESION_HOY, "proyecto": pr}


def escribe(n_pasos, cambios, p, que):
    rc, j, out, antes, despues = cerrar(n_pasos, cambios)
    if rc != 0 or j.get("error"):
        p.append(f"{que}: close.py salió con {rc}: {out.strip()[-300:]}")
    elif despues["sesiones.md"] == antes["sesiones.md"] or despues["proyecto.md"] == antes["proyecto.md"]:
        p.append(f"{que}: no escribió la entrada o proyecto.md")


def rechaza(n_pasos, cambios, p, que, quedan, *extra):
    """The cap never blocks (#2026-12-02): the close writes (nothing with --comprobar), counts in «pasos_de_mas» and
    says it in one line without asking (the cap as a writing rule, decisionbits-product/plugin#2026-12-02-8)."""
    cambios = dict(cambios, **DECISION)
    rc, j, out, antes, despues = cerrar(n_pasos, cambios, *extra)
    if rc != 0 or j.get("error"):
        p.append(f"{que}: close.py salió con {rc}; el límite ya no bloquea: {out.strip()[-300:]}")
    if "--comprobar" in extra:
        if despues != antes:
            p.append(f"{que}: --comprobar escribió algo")
    elif any(despues[f] == antes[f] for f in ("sesiones.md", "decisiones.md", "proyecto.md")):
        p.append(f"{que}: no escribió la entrada, la decisión o proyecto.md")
    if j.get("pasos_de_mas") != quedan:
        p.append(f"{que}: «pasos_de_mas» es {j.get('pasos_de_mas')!r}, no {quedan}")
    resp = " ".join(j.get("respuesta") or []) if isinstance(j.get("respuesta"), list) else str(j.get("respuesta") or "")
    if "--comprobar" not in extra and not (re.search(r"\bten\b|\bdiez\b|\b10\b", resp, re.I) and str(quedan) in resp):
        p.append(f"{que}: la respuesta no dice el límite de diez y cuántas deja ({quedan}): «{resp[:300]}»")
    for linea in (j.get("respuesta") or []) if isinstance(j.get("respuesta"), list) else [str(j.get("respuesta") or "")]:
        if "Siguientes pasos" in linea and re.search(r"pregunt|cu[aá]les|¿|\bwhich\b|\bask", linea, re.I):
            p.append(f"{que}: la respuesta pregunta por los pasos, y el cierre solo lo dice: «{linea[:300]}»")


def diez_se_escriben(p):
    escribe(9, cambios_con(reemplazos=[{"de": "- Paso 9.\n", "a": "- Paso 9.\n- Paso 10.\n"}]), p, "Con diez")


def once_se_rechazan(p):
    rechaza(10, cambios_con(reemplazos=[{"de": "- Paso 10.\n", "a": "- Paso 10.\n- Paso 11.\n"}]), p, "Con once", 11)


def comprobar_rechaza(p):
    rechaza(10, cambios_con(reemplazos=[{"de": "- Paso 10.\n", "a": "- Paso 10.\n- Paso 11.\n"}]), p,
            "Con once y --comprobar", 11, "--comprobar")


def doce_hay_que_recortar(p):
    rechaza(12, cambios_con(), p, "Doce y solo el Estatus", 12)
    rc, j, out, antes, despues = cerrar(10, cambios_con(reemplazos=[{"de": "- Paso 10.\n", "a": "- Paso 10.\n1. Paso 11.\n"}]))
    if j.get("pasos_de_mas") != 11:
        p.append(f"Una lista numerada no cuenta como la apertura: pasos_de_mas = {j.get('pasos_de_mas')!r}, no 11")
    escribe(12, cambios_con(reemplazos=[{"de": "- Paso 11.\n- Paso 12.\n", "a": ""}]), p, "Doce recortados a diez")


def decision_con_doce(p):
    rc, j, out, antes, despues = cerrar(12, DECISION)
    if rc != 0 or "La campaña sale en diciembre" not in despues["decisiones.md"]:
        p.append(f"una decisión a mitad de sesión con doce tareas no se escribió: código {rc}, {out.strip()[-300:]}")


def texto(ruta):
    try:
        return (SKILLS / ruta).read_text(encoding="utf-8")
    except OSError as ex:
        raise Montaje(f"no se lee {ruta}: {ex}")


def seccion(t, numero):
    m = re.search(rf"^## {numero}\. .*?(?=^## \d+\. |\Z)", t, re.M | re.S)
    return m.group(0) if m else ""


def sin_focos(p):
    raiz = raiz_nueva(3)
    r = subprocess.run([sys.executable, "-I", str(ABRIR), str(raiz), PROYECTO, "--cuenta", ANA], cwd=str(REPO),
                       stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace")
    if r.returncode != 0:
        p.append(f"open.py salió con {r.returncode}: {r.stdout.strip()[-200:]}")
    resp = r.stdout.split("RESPONSE", 1)[-1]
    if re.search(r"propuesta de trabajo|focos|por cuál empezamos|work proposal|focus|which one we start with", resp, re.I):
        p.append("la RESPUESTA de la apertura completa todavía pide proponer focos")
    skill = texto("session/SKILL.md")
    if re.search(r"Propuesta de trabajo|focos|por cuál empezamos", skill, re.I):
        p.append("session/SKILL.md todavía propone focos al abrir")
    if not re.search(r"proposes no focus|no propone (ningún )?foco", skill, re.I):
        p.append("session/SKILL.md no dice que la apertura no propone foco")


CUATRO = [r"changes the scope", r"hard to reverse", r"affects another project or person", r"replaces an earlier one"]


def lo_que_se_registra(p):
    s4 = seccion(texto("conventions/writing.md"), 4)
    if not s4:
        raise Montaje("writing.md no tiene sección 4")
    for patron in CUATRO + [r"Avances"]:
        if not re.search(patron, s4, re.I):
            p.append(f"writing.md, sección 4, no dice «{patron}»")
    cerrar_md = texto("session/close.md")
    for patron in CUATRO:
        if not re.search(patron, cerrar_md, re.I):
            p.append(f"close.md no dice «{patron}» al decir qué se registra")


def alcance_fijo(p):
    s3 = seccion(texto("conventions/writing.md"), 3)
    if not re.search(r"changes only by a decision that says it extends it", s3, re.I):
        p.append("writing.md, sección 3, no dice que «Alcance» cambia solo por una decisión que diga que lo amplía")
    if not re.search(r"at most ten", s3, re.I):
        p.append("writing.md, sección 3, no dice que «Siguientes pasos» lleva diez como mucho")


def revision_bloquea(p):
    if not re.search(r"hands in only what blocks", texto("review/SKILL.md"), re.I):
        p.append("review/SKILL.md no dice que una revisión entrega solo lo que bloquea")


CASOS = [
    ("Diez tareas se escriben", diez_se_escriben),
    ("Once tareas se escriben y se dicen sin preguntar", once_se_rechazan),
    ("La comprobación las cuenta sin escribir", comprobar_rechaza),
    ("Un proyecto con doce se escribe y se dice", doce_hay_que_recortar),
    ("Una decisión a mitad de sesión no la frena el límite", decision_con_doce),
    ("La apertura no propone focos", sin_focos),
    ("Qué se registra como decisión", lo_que_se_registra),
    ("El alcance es corto y fijo", alcance_fijo),
    ("Una revisión entrega solo lo que bloquea", revision_bloquea),
]


def main():
    fallos = 0
    try:
        for titulo, caso in CASOS:
            problemas = []
            caso(problemas)
            print(("PASA  " if not problemas else "FALLA ") + titulo)
            for x in problemas:
                print("      " + x)
            fallos += bool(problemas)
    except Montaje as ex:
        print(f"No se montó: {ex}")
        print("RESULTADO: no corrió")
        return 2
    print("RESULTADO: " + ("pasa" if not fallos else "falla"))
    return 1 if fallos else 0


if __name__ == "__main__":
    sys.exit(main())
