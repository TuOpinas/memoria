#!/usr/bin/env python3
"""P55 · The close in seven steps, run in the container (escenarios de la pieza, fila S7 de la revisión de
simplificación, decisiones shared-memory/plugin-memoria#2026-12-01-4 y #2026-12-01-14, del encargo de P54 y P55).

- The close has seven steps. Dado `session/close.md`, Entonces «Close the session» numbers seven steps: what exists
  only in the conversation, the log entry, the decisions, the project's status and next steps, the project's line in
  area.md, the headers, and rotation; none of them is the board's queue, the loose notes, transfers between roots or the
  area's status, which is rewritten only when its responsible asks.
- No question about loose notes. Dado a close whose «escribio» names a taller note nothing cites, Cuando it is checked
  with --comprobar, Entonces the output has no «sin_citar».
- One rule for complex questions. Dado `session/SKILL.md`, Entonces it says that on a complex question the session
  considers other areas and projects and says what it did not read.
- One path, in the container. Dado the plugin, Entonces `session/sin-consola-sesion.md` is gone and nothing names it;
  `session/SKILL.md` and `session/close.md` open and close with device_stage_files and device_commit_files and tell
  nothing to download or run on the computer.
- open.py does not send work to the computer. Dado a root the console does not see, Entonces open.py does not name the
  annex that is gone; Dado a full opening over a copy with the root behind the plugin, Entonces its RESPUESTA brings the
  method up to date from the container, never by running anything on the computer.
- The opening offers no review of permissions. Dado the administrator of a root in Google Drive, Cuando the opening
  runs, Entonces it prints no «PERMISOS» line and asks nothing about permissions.
- The close goes back with device_commit_files. Dado a copy with proyecto.md registered with mirror.py, Cuando close.py
  writes over it, Entonces its «respuesta» puts the return first and `mirror.py devolver` lists the files with their
  expectedMtimeMs.
- On a copy, whether a path exists is answered by the folder's listing, never by what was copied (Juanjo,
  2026-12-02). Dado a development project whose «Prototipos» was not copied, Cuando its folder's listing (noted with
  `mirror.py listado`) has it, Entonces the opening does not say it is missing; Cuando the listing lacks it, Entonces it
  says so; Cuando no listing covers it, Entonces it says it could not be checked, never that it is missing. Dado a
  document in the copy that the listing lacks and the session did not create, Cuando the close names it in «escribio»,
  Entonces it is refused, and one declared new with `mirror.py nuevo` is accepted. Dado the follow-up file in the
  listing and not in the copy, Cuando `follow_up.py` runs, Entonces it stops and asks to stage it.
- The board's mark is internal. Dado a close, Cuando close.py writes, Entonces its «respuesta» still asks to write the
  mark in the board's «cierres», and the closing box has no row about the board (Juanjo, 2026-12-02).

Uso, desde la raíz del repositorio: python3 -I tests/acceptance/P55_close_in_seven_steps.py (0 pasa, 1 falla, 2 no se montó).
"""
import atexit, json, os, pathlib, re, shutil, subprocess, sys, tempfile

sys.dont_write_bytecode = True
AQUI = pathlib.Path(__file__).resolve().parent
REPO = AQUI.parents[1]
PLUGIN = REPO / "plugins" / "decisionbits-local"
SKILLS = PLUGIN / "skills"
SESION = SKILLS / "session"
CERRAR, ABRIR, ESPEJO = SESION / "close.py", SESION / "open.py", PLUGIN / "mirror.py"
PROYECTO = "ventas/campana"
ANA = "ana@muestra.mx"
CABECERA = "---\nestado: vigente\nactualizado: 2026-11-20\n---\n"
DRIVE = "/Users/ana/Library/CloudStorage/GoogleDrive-ana@muestra.mx/Shared drives/Muestra"


class Montaje(Exception):
    pass


def raiz_nueva(metodo="# Método de trabajo · versión 1.0.0\n"):
    for f in (CERRAR, ABRIR, ESPEJO):
        if not f.is_file():
            raise Montaje(f"no está {f}")
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="aceptacion-p55-"))
    atexit.register(shutil.rmtree, tmp, True)
    raiz = tmp / "Muestra"
    archivos = {
        "guia.md": CABECERA + "# Muestra\n\n## Qué es\nUna organización de muestra.\n\n## Áreas\n"
                   "| Área | Qué lleva | Responsable | Colabora | Quién lee |\n|---|---|---|---|---|\n"
                   "| ventas | Las ventas | Ana Pérez | — | todos |\n\n"
                   "## Quién responde por qué\n- Contexto común: Ana Pérez (ana@muestra.mx).\n\n"
                   "## Quién es quién\n- Ana Pérez · ana@muestra.mx\n",
        "metodo.md": metodo,
        "ventas/area.md": CABECERA + "# Ventas\n\n## Proyectos\n- `campana/` — la campaña de fin de año\n",
        f"{PROYECTO}/proyecto.md": CABECERA + "# Campaña\n\n## Estatus\n2026-11-20 · **Empezada.**\n\n"
                                   "## Objetivo\nLanzar la campaña de fin de año.\n\n## Siguientes pasos\n- Escribir el plan.\n\n"
                                   "## Quién participa\nResponsable: Ana Pérez\n",
        f"{PROYECTO}/sesiones.md": CABECERA + "# Sesiones\n",
        f"{PROYECTO}/decisiones.md": CABECERA + "# Decisiones\n",
        f"{PROYECTO}/taller/notas-sueltas.md": CABECERA + "# Notas sueltas\n\nAlgo que nadie cita.\n",
    }
    for ruta, texto in archivos.items():
        (raiz / ruta).parent.mkdir(parents=True, exist_ok=True)
        (raiz / ruta).write_text(texto, encoding="utf-8")
    return raiz


def corre(*args, env=None):
    r = subprocess.run([sys.executable, "-I", *map(str, args)], cwd=str(REPO), stdin=subprocess.DEVNULL,
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace", env=env)
    return r.returncode, r.stdout


def ultimo_json(out):
    try:
        return json.loads(out.strip().splitlines()[-1])
    except (ValueError, IndexError):
        return {}


def texto(ruta):
    try:
        return (SKILLS / ruta).read_text(encoding="utf-8")
    except OSError as ex:
        raise Montaje(f"no se lee {ruta}: {ex}")


def cierre(t):
    """La parte «Close the session» de close.md (o «Cerrar sesión», la de antes), hasta la siguiente de su nivel."""
    m = re.search(r"^## (Close the session|Cerrar sesi[oó]n)\b.*?(?=^## |\Z)", t, re.M | re.S)
    return m.group(0) if m else ""


SIETE = [r"conversation|conversación", r"log|sesiones\.md", r"decision", r"status|Estatus", r"area\.md", r"header|cabecera", r"rotat"]
FUERA = [r"queue|cola", r"loose|sueltas|sin_citar", r"transfer|traspaso", r"area's status|Estatus.{0,5}del área"]


def siete_pasos(p):
    c = cierre(texto("session/close.md"))
    if not c:
        raise Montaje("close.md no tiene la parte «Close the session»")
    pasos = re.findall(r"^\*\*(\d+)\. ([^*]+)\*\*", c, re.M)
    numeros = [int(n) for n, _ in pasos]
    if numeros != list(range(1, 8)):
        p.append(f"los pasos del cierre son {numeros}, no del 1 al 7")
        return
    for i, (patron, (_, titulo)) in enumerate(zip(SIETE, pasos), 1):
        if not re.search(patron, titulo, re.I):
            p.append(f"el paso {i} es «{titulo}», no el que toca ({patron})")
    for _, titulo in pasos:
        for patron in FUERA:
            if re.search(patron, titulo, re.I):
                p.append(f"un paso del cierre todavía es «{titulo}»")
    if not re.search(r"only when its responsible asks", texto("session/close.md") + texto("session/SKILL.md"), re.I):
        p.append("ni close.md ni SKILL.md dicen que el Estatus del área se reescribe solo cuando su responsable lo pide")


def sin_notas_sueltas(p):
    raiz = raiz_nueva()
    f = raiz.parent / "cambios.json"
    f.write_text(json.dumps({"sesion": "## 2026-12-01\nTema: notas.\nAvances: una nota.\nSesión de: Ana Pérez · plugin 2.0.0",
                             "escribio": ["taller/notas-sueltas.md"]}, ensure_ascii=False), encoding="utf-8")
    rc, out = corre(CERRAR, raiz, PROYECTO, f, "--cuenta", ANA, "--cualquier-fecha", "--comprobar")
    j = ultimo_json(out)
    if rc != 0 or not j.get("comprobado"):
        p.append(f"--comprobar salió con {rc}: {out.strip()[-300:]}")
    if "sin_citar" in j:
        p.append("--comprobar todavía devuelve «sin_citar»: la pregunta por las notas sueltas sigue")


def regla_compleja(p):
    if not re.search(r"complex question.{0,200}other areas and projects.{0,200}did not read", texto("session/SKILL.md"), re.I | re.S):
        p.append("session/SKILL.md no tiene la regla: en una pregunta compleja, mirar otras áreas y proyectos y decir qué no se leyó")


def un_camino(p):
    if (SESION / "sin-consola-sesion.md").exists():
        p.append("session/sin-consola-sesion.md sigue existiendo")
    for f in PLUGIN.rglob("*"):
        if f.is_file() and f.suffix in (".md", ".py", ".sh", ".json", ".html") and "sin-consola-sesion" in f.read_text(encoding="utf-8", errors="replace"):
            p.append(f"{f.relative_to(PLUGIN)} todavía nombra sin-consola-sesion.md")
    skill, cerrar_md = texto("session/SKILL.md"), texto("session/close.md")
    for nombre, t in (("SKILL.md", skill), ("close.md", cerrar_md)):
        if "device_bash" in t or "DESCARGA" in t or "DOWNLOAD" in t or "$HOME/memoria" in t:
            p.append(f"session/{nombre} todavía manda descargar o correr algo en la computadora (device_bash, DESCARGA o $HOME/memoria)")
    if "device_stage_files" not in skill:
        p.append("session/SKILL.md no abre trayendo la copia con device_stage_files")
    if "device_commit_files" not in cerrar_md or "mirror.py devolver" not in cerrar_md:
        p.append("session/close.md no devuelve lo escrito con mirror.py devolver y device_commit_files")


def abrir_sin_computadora(p):
    raiz = raiz_nueva()
    rc, out = corre(ABRIR, "/no/existe/Muestra", PROYECTO, "--cuenta", ANA)
    if "sin-consola-sesion" in out:
        p.append("con una raíz que la consola no ve, open.py todavía nombra sin-consola-sesion.md")
    salidas = raiz.parent / "salidas"
    salidas.mkdir()
    env = dict(os.environ, MEMORIA_SALIDAS=str(salidas))
    linea = (PLUGIN / "metodo.md").read_text(encoding="utf-8").split("\n", 1)[0]
    rc, out = corre(ABRIR, raiz, PROYECTO, "--cuenta", ANA, "--plugin", linea, "--sin-fechas", "--origen", DRIVE, env=env)
    resp = out.split("RESPONSE", 1)[-1]
    if rc != 0:
        p.append(f"la apertura completa sobre una copia salió con {rc}: {out.strip()[-300:]}")
    if "device_commit_files" not in resp:
        p.append("con la raíz atrasada, la RESPUESTA de la apertura completa no pone al día el método con device_commit_files")
    if re.search(r"device_bash|\$HOME/memoria|DESCARGA|DOWNLOAD", resp):
        p.append("la RESPUESTA de la apertura completa manda algo a la computadora")


def sin_permisos(p):
    raiz = raiz_nueva()
    rc, out = corre(ABRIR, raiz, PROYECTO, "--cuenta", ANA, "--origen", DRIVE)
    if rc != 0:
        p.append(f"open.py salió con {rc}: {out.strip()[-300:]}")
    if "PERMISOS:" in out:
        p.append("la apertura todavía imprime la línea PERMISOS al administrador de una raíz en Drive")
    if re.search(r"Reviso ahora los permisos|Permisos de Drive", out):
        p.append("la apertura todavía ofrece revisar los permisos")


def devuelve(p):
    raiz = raiz_nueva()
    copia = raiz.parent / "copia" / "Muestra"
    shutil.copytree(raiz, copia)
    salidas = raiz.parent / "salidas"
    salidas.mkdir()
    rels = [f"{PROYECTO}/{n}" for n in ("proyecto.md", "sesiones.md")]
    args = []
    for r_ in rels:
        args += [r_, "1764000000000", str((copia / r_).stat().st_size)]
    rc, out = corre(ESPEJO, "registrar", copia, *args)
    if rc != 0:
        raise Montaje(f"mirror.py registrar salió con {rc}: {out.strip()[-200:]}")
    f = raiz.parent / "cambios.json"
    f.write_text(json.dumps({"sesion": "## 2026-12-01\nTema: el plan.\nAvances: escrito.\nSesión de: Ana Pérez · plugin 2.0.0",
                             "proyecto": {"estatus": "2026-12-01 · **El plan está escrito.**"}}, ensure_ascii=False), encoding="utf-8")
    rc, out = corre(CERRAR, copia, PROYECTO, f, "--cuenta", ANA, "--cualquier-fecha", "--sin-fechas", "--abierto", "2026-12-01T09:00:00-06:00")
    j = ultimo_json(out)
    if rc != 0:
        p.append(f"close.py sobre la copia salió con {rc}: {out.strip()[-300:]}")
        return
    resp = j.get("respuesta") or []
    primero = resp[0] if isinstance(resp, list) and resp else str(resp)
    if "devolver" not in str(primero) or "device_commit_files" not in str(primero):
        p.append(f"la «respuesta» de close.py no pone primero la devolución con device_commit_files: «{str(primero)[:200]}»")
    # revisión de F12: un reintento por mtime-drift nunca repite el Estatus de antes sobre un archivo vivo
    if "nunca con el estatus de antes" not in str(primero):
        p.append(f"la devolución no dice que un reintento por mtime-drift nunca repite el Estatus de antes: «{str(primero)[:300]}»")
    rc, out = corre(ESPEJO, "devolver", copia, DRIVE, "--salidas", salidas)
    try:
        d = json.loads(out)
    except ValueError:
        p.append(f"mirror.py devolver no dio JSON: {out.strip()[-200:]}")
        return
    entradas = [e for lote in d.get("lotes") or [] for e in lote]
    devueltos = {e.get("devicePath", "").replace(DRIVE + "/", ""): e for e in entradas}
    for r_ in rels:
        e = devueltos.get(r_)
        if not e:
            p.append(f"mirror.py devolver no devuelve {r_}")
        elif "expectedMtimeMs" not in e:
            p.append(f"{r_} se devuelve sin expectedMtimeMs: pisaría lo que otro escribió")


SEGUIMIENTO = PLUGIN / "skills" / "development" / "follow_up.py"
DESARROLLO = ("\n## Desarrollo\nRepositorios: muestra/campana\n\nDiseño: ventas/campana/entregables/diseno.md\n\n"
              "Prototipos: ventas/campana/entregables/proto.html\n\nPlan: ventas/campana/entregables/plan.md\n\n"
              "Seguimiento: ventas/campana/entregables/seguimiento.md\n\n"
              "Acepta: Ana Pérez (ana@muestra.mx)\n\nConstruye: Ana Pérez (ana@muestra.mx)\n")


def copia_de_desarrollo():
    """Una raíz con un proyecto de desarrollo y su copia, sin proto.html ni seguimiento.md, como la deja una apertura."""
    raiz = raiz_nueva()
    pm = raiz / PROYECTO / "proyecto.md"
    pm.write_text(pm.read_text(encoding="utf-8") + DESARROLLO, encoding="utf-8")
    for n, txt in (("diseno.md", "# Diseño\n"), ("proto.html", "<html></html>\n"), ("seguimiento.md", "# Seguimiento\n"),
                   ("plan.md", "# Plan\n\n## Piezas\n\n| Pieza | Qué entrega |\n|---|---|\n| P1 · Algo | algo |\n")):
        (raiz / PROYECTO / "entregables" / n).parent.mkdir(parents=True, exist_ok=True)
        (raiz / PROYECTO / "entregables" / n).write_text(CABECERA + txt, encoding="utf-8")
    copia = raiz.parent / "copia" / "Muestra"
    shutil.copytree(raiz, copia)
    for n in ("proto.html", "seguimiento.md"):
        (copia / PROYECTO / "entregables" / n).unlink()
    return raiz, copia


def listar(raiz, copia, carpeta, quitar=()):
    """El device_list_dir recursivo de una carpeta de la raíz, sin las rutas de «quitar», apuntado en la copia."""
    entradas = [{"name": f.relative_to(raiz / carpeta).as_posix(), "type": "file", "mtimeMs": 1764000000000}
                for f in sorted((raiz / carpeta).rglob("*")) if f.is_file()
                and f.relative_to(raiz).as_posix() not in quitar]
    archivo = copia.parent / f"listado-{carpeta.replace('/', '-')}.json"
    archivo.write_text(json.dumps({"entries": entradas}), encoding="utf-8")
    rc, out = corre(ESPEJO, "listado", copia, carpeta, archivo)
    if rc != 0:
        raise Montaje(f"mirror.py listado salió con {rc}: {out.strip()[-200:]}")


def abrir_copia(copia):
    rc, out = corre(ABRIR, copia, PROYECTO, "--cuenta", ANA, "--sin-fechas")
    avisos = [l for l in out.split("\n") if "Desarrollo:" in l]
    return rc, out, " ".join(avisos)


def existe_por_el_listado(p):
    raiz, copia = copia_de_desarrollo()
    rc, out, av = abrir_copia(copia)
    if "proto.html" in av and "no existe" in av:
        p.append(f"sin listado, la apertura da por que no existe lo que no se copió: «{av[:200]}»")
    elif "proto.html" not in av:
        p.append(f"sin listado, la apertura no dice que no pudo comprobar el prototipo: «{av[:200]}»")
    listar(raiz, copia, PROYECTO)
    rc, out, av = abrir_copia(copia)
    if rc != 0:
        p.append(f"open.py salió con {rc}: {out.strip()[-200:]}")
    if "proto.html" in av:
        p.append(f"con el listado que lo trae, la apertura todavía avisa del prototipo: «{av[:200]}»")
    listar(raiz, copia, PROYECTO, quitar={f"{PROYECTO}/entregables/proto.html"})
    rc, out, av = abrir_copia(copia)
    if not ("proto.html" in av and "no existe" in av):
        p.append(f"con un listado sin el prototipo, la apertura no dice que no existe: «{av[:200]}»")
    # el cierre: un documento que está en la copia y no en la carpeta no se da por escrito; uno nuevo, sí
    (copia / PROYECTO / "taller").mkdir(parents=True, exist_ok=True)
    (copia / PROYECTO / "taller" / "solo-en-la-copia.md").write_text(CABECERA + "# x\n", encoding="utf-8")
    f = copia.parent / "cambios.json"
    f.write_text(json.dumps({"sesion": "## 2026-12-01\nTema: x.\nAvances: y.\nSesión de: Ana Pérez · plugin 2.0.0",
                             "escribio": ["taller/solo-en-la-copia.md"]}, ensure_ascii=False), encoding="utf-8")
    rc, out = corre(CERRAR, copia, PROYECTO, f, "--cuenta", ANA, "--cualquier-fecha", "--sin-fechas", "--comprobar")
    if rc != 1 or "solo-en-la-copia.md" not in (ultimo_json(out).get("error") or ""):
        p.append(f"el cierre da por existente un documento que solo está en la copia: código {rc}, {out.strip()[-200:]}")
    corre(ESPEJO, "nuevo", copia, f"{PROYECTO}/taller/solo-en-la-copia.md")
    rc, out = corre(CERRAR, copia, PROYECTO, f, "--cuenta", ANA, "--cualquier-fecha", "--sin-fechas", "--comprobar")
    if rc != 0:
        p.append(f"el cierre rechaza un documento declarado nuevo: código {rc}, {out.strip()[-200:]}")
    # el seguimiento: el archivo existe en la carpeta y no en la copia
    rc, out = corre(SEGUIMIENTO, copia, PROYECTO, "--json")
    if rc != 2 or "seguimiento.md" not in out or "device_stage_files" not in out:
        p.append(f"el seguimiento no pide traer el archivo que existe en la carpeta y no en la copia: código {rc}, {out.strip()[-200:]}")


def marca_interna(p):
    raiz = raiz_nueva()
    f = raiz.parent / "cambios.json"
    f.write_text(json.dumps({"sesion": "## 2026-12-01\nTema: el plan.\nAvances: escrito.\nSesión de: Ana Pérez · plugin 2.0.0"},
                            ensure_ascii=False), encoding="utf-8")
    rc, out = corre(CERRAR, raiz, PROYECTO, f, "--cuenta", ANA, "--cualquier-fecha")
    resp = " ".join(ultimo_json(out).get("respuesta") or [])
    if rc != 0:
        p.append(f"close.py salió con {rc}: {out.strip()[-300:]}")
    if "cierres/" not in resp or "db_write" not in resp:
        p.append("la «respuesta» ya no pide escribir la marca en «cierres» del tablero")
    if "Tablero:" in resp:
        p.append("el recuadro del cierre todavía lleva una fila «Tablero: …»")
    if not re.search(r"Tablero: avisado", texto("session/close.md")) is None:
        p.append("close.md todavía enseña la fila «Tablero: avisado»")


CASOS = [
    ("El cierre tiene siete pasos", siete_pasos),
    ("Sin pregunta por las notas sueltas", sin_notas_sueltas),
    ("Una regla para las preguntas complejas", regla_compleja),
    ("Un solo camino, en el contenedor", un_camino),
    ("open.py no manda trabajo a la computadora", abrir_sin_computadora),
    ("La apertura no ofrece revisar los permisos", sin_permisos),
    ("El cierre vuelve con device_commit_files", devuelve),
    ("La marca del tablero es interna", marca_interna),
    ("Sobre una copia, existe lo que dice el listado", existe_por_el_listado),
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
