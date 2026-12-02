#!/usr/bin/env python3
"""P70 · The close archives the steps beyond ten (escenarios de la pieza, decisión decisionbits-product/plugin#2026-12-02-4,
que reemplaza a #2026-12-02 y cambia P54; aprobados por Juanjo Jiménez-Alfaro el 2 de diciembre de 2026).

- 1 (esencial). A close that would leave 14 steps writes its log entry and its decisions, leaves ten (the first nine and
  one that names the note) and moves the other five to `taller/siguientes-pasos-archivados.md`, without asking, and says
  it in one line.
- 2. If the note already exists, the new steps go on top under the day's date and what was there is not touched.
- 3. With ten steps or fewer, nothing moves and no note is created.
- 4. The opening's warning for a project with more than ten steps says the close will move the rest; it no longer
  announces a question.
- 5. If the note cannot be written, the close is written all the same, the steps stay where they are and one line says so.

Añadidas (Juanjo, 2 de diciembre: los pasos se cortan estrictamente por su orden en la lista, recordatorios con fecha
incluidos; un paso de varias líneas o con subviñetas se mueve entero):
- A. A step with continuation lines and indented sub-bullets beyond the ninth moves whole to the note, and none of its
  lines stay in proyecto.md.
- B. A project whose «Siguientes pasos» already ends with the step that names the note gets to 12 with this close: that
  step is not moved into the note, exactly one step names the note afterwards, and ten remain.
- C. Over a copy of the container: `cerrar.py --comprobar` says in its «respuesta» which preparation the note needs
  (`espejo.py nuevo` when the folder's listing does not have it; `device_stage_files` and `espejo.py registrar` when it
  does), and a close that writes over the copy when the note was neither declared new nor registered is written, the
  steps stay, and one line says so.

Segunda ronda (decisión decisionbits-product/method#2026-12-02-9: un paso nuevo se pesa siempre contra los diez que hay;
aprobados por Juanjo Jiménez-Alfaro el 2 de diciembre de 2026). El movimiento automático se queda, pero solo para lo que ya
pasaba de diez al abrir la sesión; los escenarios 1 a 5 se leen ahora a través del 7:
- 6 (esencial). A project with ten steps whose session adds one: the close does not move any step on its own; its
  `--comprobar` returns the eleven and `respuesta` asks the session to propose which leaves and why (done, two that are
  one, or not for the next sessions and to the note), and to ask once among the close's questions. The new step is never
  the one left out without that question.
- 7. A project that opened with fourteen steps and whose session adds none: the first round's rule, without asking
  (scenario 1).
- 8. A project that opened with fourteen and whose session adds one: what was beyond ten at opening moves without asking,
  and the new one is a question as in scenario 6.
- 9. With the answer, the close is repeated with only that replacement, and what leaves to the note goes there as in
  scenario 2.

Tercera ronda (Juanjo Jiménez-Alfaro, 2 de diciembre de 2026, en la sesión que construye; reemplaza a
decisionbits-product/plugin#2026-12-02-4): la nota la nombra una línea al principio de «Siguientes pasos», no un paso, y no
cuenta entre los diez; el cierre deja los diez primeros, no nueve. Lo demás de las rondas uno y dos sigue:
- 1 (esencial). Catorce al abrir: quedan los diez primeros, los otros cuatro van a la nota, sin preguntar, una línea lo dice,
  y una línea al principio de «Siguientes pasos», que no es un paso, nombra la nota.
- 8. Catorce al abrir y la sesión añade uno: los cuatro de más de diez se mueven y el nuevo es la pregunta (once quedan).
- 9. De once, mandar uno a la nota deja diez y no vuelve la pregunta, también sin nota todavía: se crea y la línea la nombra.
- B (cambia). La línea se escribe una vez y nunca es un paso: con la línea, la nota y doce pasos, quedan diez, se mueven dos
  y una sola línea, que no es viñeta ni va a la nota, nombra la nota.
- D (nueva). El paso que escribía la primera ronda para nombrar la nota («- Los pasos que no cabían en esta lista…») se
  vuelve la línea en cualquier cierre que escriba proyecto.md, y no cuenta entre los diez.

Uso, desde la raíz del repositorio: python3 -I pruebas/aceptacion/P70_pasos_archivados.py (0 pasa, 1 falla, 2 no se montó).
"""
import atexit, json, os, pathlib, re, shutil, subprocess, sys, tempfile, time, unicodedata
from datetime import datetime, timedelta, timezone

sys.dont_write_bytecode = True
AQUI = pathlib.Path(__file__).resolve().parent
REPO = AQUI.parents[1]
PLUGIN = REPO / "plugins" / "memoria"
SESION = PLUGIN / "skills" / "session"
CERRAR, ABRIR, ESPEJO = SESION / "cerrar.py", SESION / "abrir.py", PLUGIN / "espejo.py"
PROYECTO = "ventas/campana"
ANA = "ana@muestra.mx"
CABECERA = "---\nestado: vigente\nactualizado: 2026-11-20\n---\n"
NOTA_NOMBRE = "siguientes-pasos-archivados.md"
NOTA_REL = "taller/" + NOTA_NOMBRE                      # relativa al proyecto
NOTA = f"{PROYECTO}/{NOTA_REL}"                         # relativa a la raíz
FECHA = "2026-12-01"                                    # la de la entrada «sesion» del cierre


class Montaje(Exception):
    pass


# --- la raíz pequeña de P54 (copiada, no importada) -------------------------------------------------------------------

def pasos(n, desde=1):
    return "".join(f"- Paso {i}.\n" for i in range(desde, n + 1))


def raiz_nueva(n_pasos=None, siguientes=None):
    """La raíz de P54 con «Siguientes pasos» de n_pasos «- Paso N.» o con el texto «siguientes» tal cual."""
    for f in (CERRAR, ABRIR, ESPEJO):
        if not f.is_file():
            raise Montaje(f"no está {f}")
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="aceptacion-p70-"))
    atexit.register(shutil.rmtree, tmp, True)
    raiz = tmp / "raiz"
    lista = siguientes if siguientes is not None else pasos(n_pasos)
    archivos = {
        "guia.md": CABECERA + "# Muestra\n\n## Qué es\nUna organización de muestra.\n\n## Áreas\n"
                   "| Área | Qué lleva | Responsable | Colabora | Quién lee |\n|---|---|---|---|---|\n"
                   "| ventas | Las ventas | Ana Pérez | — | todos |\n\n"
                   "## Quién es quién\n- Ana Pérez · ana@muestra.mx\n",
        "metodo.md": "# Método de trabajo · versión 1.0.0\n",
        "ventas/area.md": CABECERA + "# Ventas\n\n## Proyectos\n- `campana/` — la campaña de fin de año\n",
        f"{PROYECTO}/proyecto.md": CABECERA + "# Campaña\n\n## Estatus\n2026-11-20 · **Empezada.**\n\n"
                                   "## Objetivo\nLanzar la campaña de fin de año.\n\n## Alcance\nEntra: la campaña.\n\n"
                                   f"## Siguientes pasos\n{lista}\n## Quién participa\nResponsable: Ana Pérez\n",
        f"{PROYECTO}/sesiones.md": CABECERA + "# Sesiones\n",
        f"{PROYECTO}/decisiones.md": CABECERA + "# Decisiones\n",
    }
    for ruta, texto in archivos.items():
        (raiz / ruta).parent.mkdir(parents=True, exist_ok=True)
        (raiz / ruta).write_text(texto, encoding="utf-8")
    return raiz


SESION_HOY = f"## {FECHA}\nTema: el plan.\nAvances: escrito el plan.\nSesión de: Ana Pérez · plugin 2.0.0"
ESTATUS = f"{FECHA} · **El plan está escrito.**\n- **Siguiente:** lanzarla."
DECISION = [f"## {FECHA} · La campaña sale en diciembre\nDecidió: Ana Pérez\nPor qué: porque llega la temporada."]


def cambios_con(reemplazos=None, estatus=ESTATUS):
    pr = {"estatus": estatus}
    if reemplazos:
        pr["reemplazos"] = reemplazos
    return {"sesion": SESION_HOY, "decisiones": list(DECISION), "proyecto": pr}


def corre(*args):
    r = subprocess.run([sys.executable, "-I", *map(str, args)], cwd=str(REPO), stdin=subprocess.DEVNULL,
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace")
    return r.returncode, r.stdout


def ultimo_json(out):
    try:
        return json.loads(out.strip().splitlines()[-1])
    except (ValueError, IndexError):
        return {}


def leer(f):
    try:
        return f.read_text(encoding="utf-8")
    except OSError:
        return None


REGISTROS = ("proyecto.md", "sesiones.md", "decisiones.md")


def cerrar(raiz, cambios, *extra):
    """Corre cerrar.py como P54; devuelve código, JSON, salida, y los tres archivos antes y después."""
    antes = {p: leer(raiz / PROYECTO / p) for p in REGISTROS}
    f = raiz.parent / "cambios.json"
    f.write_text(json.dumps(cambios, ensure_ascii=False), encoding="utf-8")
    rc, out = corre(CERRAR, raiz, PROYECTO, f, "--cuenta", ANA, "--cualquier-fecha", "--sin-rotar", *extra)
    despues = {p: leer(raiz / PROYECTO / p) for p in REGISTROS}
    return rc, ultimo_json(out), out, antes, despues


# --- lo que se mira -------------------------------------------------------------------------------------------------

VINETA = re.compile(r"^(?:[-*+]|\d+[.)])\s")


def seccion_pasos(t):
    m = re.search(r"^## Siguientes pasos[ \t]*\n(.*?)(?=^## |\Z)", t or "", re.M | re.S)
    return m.group(1) if m else ""


def pasos_de(t):
    """Los pasos de primer nivel de «Siguientes pasos», cada uno con sus líneas de continuación (como cuenta P54)."""
    out = []
    for linea in seccion_pasos(t).split("\n"):
        if VINETA.match(linea):
            out.append(linea)
        elif out and linea.strip():
            out[-1] += "\n" + linea
    return out


def respuesta(j):
    r = j.get("respuesta")
    if isinstance(r, list):
        return [str(x) for x in r]
    return [l for l in str(r or "").split("\n") if l.strip()]


PREGUNTA = re.compile(r"pregunta|cu[aá]les|\bwhich\b|\bask|¿", re.I)


def breve(j):
    return [l[:160] + ("…" if len(l) > 160 else "") for l in respuesta(j)[:2]]


def linea_de_la_nota(j):
    return [l for l in respuesta(j) if NOTA_NOMBRE in l]


def llano(s):
    """Sin acentos y en minúsculas, para buscar ideas y no frases exactas."""
    return "".join(c for c in unicodedata.normalize("NFD", s) if not unicodedata.combining(c)).lower()


def es_la_pregunta(l):
    """Una línea de la «respuesta» que nombra «Siguientes pasos» y pide a la sesión que proponga cuál sale."""
    t = llano(l)
    return "siguientes pasos" in t and "propon" in t


def mira_archivado(raiz, j, out, antes, despues, movidos, p, que, pregunta=False):
    """Lo común a un cierre que mueve pasos: la entrada y la decisión escritas, diez pasos, la clave y la línea.
    Con pregunta=True (escenario 8) la pregunta del paso nuevo se espera y no cuenta como la línea del movimiento."""
    if not j:
        p.append(f"{que}: cerrar.py no devolvió JSON: {out.strip()[-300:]}")
        return
    for r_ in ("sesiones.md", "decisiones.md"):
        if despues[r_] == antes[r_]:
            p.append(f"{que}: no escribió {r_}")
    if "pasos_de_mas" in j and not pregunta:
        p.append(f"{que}: devuelve «pasos_de_mas» = {j.get('pasos_de_mas')!r} sin que la sesión añadiera un paso")
    pa = j.get("pasos_archivados")
    if pa != {"nota": NOTA_REL, "movidos": movidos}:
        p.append(f"{que}: «pasos_archivados» es {pa!r}, no {{'nota': '{NOTA_REL}', 'movidos': {movidos}}}")
    lineas = [l for l in linea_de_la_nota(j) if not (pregunta and es_la_pregunta(l))]
    if len(lineas) != 1:
        p.append(f"{que}: la «respuesta» no tiene una línea que nombre {NOTA_NOMBRE} ({len(lineas)}): {breve(j)}")
    else:
        if not re.search(rf"\b{movidos}\b", lineas[0]):
            p.append(f"{que}: la línea de la nota no dice cuántos pasos movió ({movidos}): «{lineas[0][:300]}»")
    # solo las líneas de los pasos: otras líneas de la «respuesta» dicen «sin preguntar» con todo derecho
    for l in respuesta(j):
        if pregunta and es_la_pregunta(l):
            continue
        if (NOTA_NOMBRE in l or "Siguientes pasos" in l) and (PREGUNTA.search(l) or "pasos_de_mas" in l):
            p.append(f"{que}: una línea de la «respuesta» sobre los pasos todavía pregunta: «{l[:160]}…»")
        elif es_la_pregunta(l):
            p.append(f"{que}: la «respuesta» pide proponer qué paso sale sin que la sesión añadiera uno: «{l[:160]}…»")


def mira_nota(raiz, esperados, p, que, fecha=FECHA):
    """La nota: cabecera de nota del taller, título, «## FECHA» y debajo los pasos movidos, en orden y tal como eran.
    fecha es un patrón: con «20\\d\\d-…» vale el primer bloque con fecha (una llamada sin «sesion»)."""
    t = leer(raiz / NOTA)
    if t is None:
        p.append(f"{que}: no existe {NOTA}")
        return None
    m = re.match(r"---\n(.*?)\n---\n", t, re.S)
    if not m:
        p.append(f"{que}: la nota no empieza por una cabecera YAML: «{t[:120]}»")
    else:
        cab = m.group(1)
        for campo in ("estado: borrador", "actualizado:", "aportacion:", "basado_en:"):
            if not re.search(rf"^{re.escape(campo)}", cab, re.M):
                p.append(f"{que}: la cabecera de la nota no lleva «{campo}»")
        cuerpo = t[m.end():]
        if not re.match(r"\s*# \S", cuerpo):
            p.append(f"{que}: después de la cabecera no va un título «# …»: «{cuerpo[:120]}»")
    b = re.search(rf"^## {fecha}[ \t]*\n(.*?)(?=^## |\Z)", t, re.M | re.S)
    if not b:
        p.append(f"{que}: la nota no tiene el bloque «## {fecha}»")
        return t
    bloque = b.group(1)
    if bloque.strip() != "".join(esperados).strip():
        p.append(f"{que}: debajo de «## {fecha}» no están los pasos movidos en su orden y tal cual: «{bloque[:300]}»")
    return t


# Tercera ronda (Juanjo, 2 de diciembre, en la sesión que construye; reemplaza a decisionbits-product/plugin#2026-12-02-4):
# la nota la nombra una línea al principio de «Siguientes pasos», que no es un paso ni cuenta entre los diez; el cierre
# deja los diez primeros.

def nombran_la_nota(t):
    """Las líneas de «Siguientes pasos» que nombran la nota, sean pasos o no."""
    return [l for l in seccion_pasos(t).split("\n") if NOTA_NOMBRE in l]


def mira_linea(t, p, que):
    """Exactamente una línea de «Siguientes pasos» nombra la nota; va entre el título y el primer paso, no empieza por
    viñeta ni número y no va sangrada bajo un paso; ningún paso nombra la nota. Su redacción no se mira."""
    sec = seccion_pasos(t).split("\n")
    for s in pasos_de(t):
        if NOTA_NOMBRE in s:
            p.append(f"{que}: un paso nombra la nota: «{s[:160]}»")
    nombran = [i for i, l in enumerate(sec) if NOTA_NOMBRE in l]
    if len(nombran) != 1:
        p.append(f"{que}: {len(nombran)} líneas de «Siguientes pasos» nombran {NOTA_NOMBRE}, no una")
        return
    i = nombran[0]
    linea = sec[i]
    if VINETA.match(linea.lstrip()):
        p.append(f"{que}: la línea que nombra la nota empieza por viñeta o número: «{linea[:160]}»")
    primer_paso = next((k for k, x in enumerate(sec) if VINETA.match(x)), len(sec))
    if i > primer_paso:
        p.append(f"{que}: la línea que nombra la nota no va entre «## Siguientes pasos» y el primer paso "
                 f"(línea {i + 1} de la sección; el primer paso, en la {primer_paso + 1})")


def mira_diez(despues, p, que, quedan=None):
    """Diez pasos (viñetas) y la línea que nombra la nota. quedan: la primera línea de cada paso que se queda, en orden
    (por omisión, Paso 1…10)."""
    quedan = quedan if quedan is not None else [f"- Paso {i}." for i in range(1, 11)]
    ps = pasos_de(despues["proyecto.md"])
    if [s.split("\n")[0] for s in ps] != quedan:
        p.append(f"{que}: «Siguientes pasos» tiene {len(ps)} pasos y no son los {len(quedan)} esperados "
                 f"({quedan[0]} … {quedan[-1]}): {[s[:40] for s in ps]!r}")
    mira_linea(despues["proyecto.md"], p, que)
    return ps


# Segunda ronda: «catorce» ya no se arma añadiendo cuatro en el cierre (eso es una sesión que añade pasos a una lista
# llena: escenario 6). Los pasos de más de diez están en el disco antes del cierre, y el cierre no añade ninguno.


# --- los escenarios -------------------------------------------------------------------------------------------------

def esencial(p):
    raiz = raiz_nueva(14)
    rc, j, out, antes, despues = cerrar(raiz, cambios_con(), "--comprobar")
    if rc != 0:
        p.append(f"--comprobar salió con {rc}: {out.strip()[-300:]}")
    if despues != antes or (raiz / NOTA).exists():
        p.append("--comprobar escribió algo")
    if "pasos_de_mas" in j:
        p.append(f"--comprobar todavía devuelve «pasos_de_mas» = {j.get('pasos_de_mas')!r}")
    if j.get("pasos_archivados") != {"nota": NOTA_REL, "movidos": 4}:
        p.append(f"--comprobar no dice lo que movería (4): «pasos_archivados» es {j.get('pasos_archivados')!r}")
    rc, j, out, antes, despues = cerrar(raiz, cambios_con())
    if rc != 0:
        p.append(f"cerrar.py salió con {rc}: {out.strip()[-300:]}")
    mira_archivado(raiz, j, out, antes, despues, 4, p, "Con catorce")
    mira_diez(despues, p, "Con catorce")
    mira_nota(raiz, [f"- Paso {i}.\n" for i in range(11, 15)], p, "Con catorce")


VIEJA = ("---\nestado: borrador\nactualizado: 2026-11-20\naportacion: Los pasos que salieron de «Siguientes pasos».\n"
         "basado_en: proyecto.md\n---\n# Siguientes pasos archivados\n\n")
BLOQUE_VIEJO = "## 2026-11-20\n- Paso viejo.\n"
# Tercera ronda: la línea que nombra la nota, como la tendría un proyecto que ya la tiene (su redacción no se mira), y
# el paso que escribía la primera ronda para nombrarla, tal como lo escribe hoy cerrar.py.
LINEA = f"Lo que no cabe aquí está en `{NOTA_REL}`.\n"
PASO_VIEJO = (f"- Los pasos que no cabían en esta lista, por fecha, en `{NOTA_REL}`: siguen pendientes; para traer uno "
              "de vuelta, se sube aquí.\n")


def nota_que_ya_existe(p):
    raiz = raiz_nueva(14)
    (raiz / NOTA).parent.mkdir(parents=True, exist_ok=True)
    (raiz / NOTA).write_text(VIEJA + BLOQUE_VIEJO, encoding="utf-8")
    rc, j, out, antes, despues = cerrar(raiz, cambios_con())
    if rc != 0:
        p.append(f"cerrar.py salió con {rc}: {out.strip()[-300:]}")
    mira_diez(despues, p, "Con la nota")
    t = mira_nota(raiz, [f"- Paso {i}.\n" for i in range(11, 15)], p, "Con la nota") or ""
    if "# Siguientes pasos archivados\n" not in t:
        p.append("la nota perdió su título")
    if BLOQUE_VIEJO not in t:
        p.append(f"el bloque viejo «## 2026-11-20» no sigue byte a byte: «{t[-300:]}»")
    elif f"## {FECHA}" not in t or t.index(f"## {FECHA}") > t.index(BLOQUE_VIEJO):
        p.append(f"el bloque nuevo «## {FECHA}» no va encima del viejo")


def diez_o_menos(p):
    for n, cambios, que in (
            (10, cambios_con(), "Diez y solo el Estatus"),
            (9, cambios_con([{"de": "- Paso 9.\n", "a": "- Paso 9.\n- Paso 10.\n"}]), "Nueve y uno más"),
            (7, cambios_con(), "Siete")):
        raiz = raiz_nueva(n)
        rc, j, out, antes, despues = cerrar(raiz, cambios)
        if rc != 0 or j.get("error"):
            p.append(f"{que}: cerrar.py salió con {rc}: {out.strip()[-300:]}")
        if list(raiz.rglob(NOTA_NOMBRE)):
            p.append(f"{que}: se creó {NOTA_NOMBRE}")
        if "pasos_archivados" in j:
            p.append(f"{que}: devuelve «pasos_archivados» = {j.get('pasos_archivados')!r}")
        quedan = max(n, 10) if que.startswith("Nueve") else n
        if [s.split("\n")[0] for s in pasos_de(despues["proyecto.md"])] != [f"- Paso {i}." for i in range(1, quedan + 1)]:
            p.append(f"{que}: «Siguientes pasos» no quedó como se escribió")
        if nombran_la_nota(despues["proyecto.md"]):
            p.append(f"{que}: una línea de «Siguientes pasos» nombra la nota sin que nada se moviera")


def avisos(out):
    s = out.split("=== AVISOS", 1)
    if len(s) < 2:
        return []
    return [l for l in re.split(r"^=== ", s[1], maxsplit=1, flags=re.M)[0].split("\n") if l.strip()]


def aviso_de_la_apertura(p):
    raiz = raiz_nueva(14)
    rc, out = corre(ABRIR, raiz, PROYECTO, "--cuenta", ANA)
    if rc != 0:
        p.append(f"abrir.py salió con {rc}: {out.strip()[-300:]}")
    av = [l for l in avisos(out) if re.search(r"Siguientes pasos|\bpasos\b", l)]
    if not av:
        p.append("con catorce pasos, AVISOS no dice nada de «Siguientes pasos»")
    for l in av:
        if not re.search(rf"\bmover|\bmoverá|\bmove|{re.escape(NOTA_NOMBRE)}", l, re.I):
            p.append(f"el aviso no dice que el cierre moverá el resto a la nota: «{l[:300]}»")
        if re.search(r"preguntar[aá]|\bpregunta\b", l, re.I):
            p.append(f"el aviso todavía anuncia una pregunta: «{l[:300]}»")
    raiz = raiz_nueva(10)
    rc, out = corre(ABRIR, raiz, PROYECTO, "--cuenta", ANA)
    av = [l for l in avisos(out) if re.search(r"Siguientes pasos|\bpasos\b", l)]
    if av:
        p.append(f"con diez pasos, AVISOS avisa de los pasos: «{av[0][:200]}»")
    # tercera ronda: la línea que nombra la nota no cuenta como paso
    raiz = raiz_nueva(siguientes=LINEA + pasos(10))
    (raiz / NOTA).parent.mkdir(parents=True, exist_ok=True)
    (raiz / NOTA).write_text(VIEJA + BLOQUE_VIEJO, encoding="utf-8")
    rc, out = corre(ABRIR, raiz, PROYECTO, "--cuenta", ANA)
    if rc != 0:
        p.append(f"abrir.py con diez pasos y la línea salió con {rc}: {out.strip()[-300:]}")
    av = [l for l in avisos(out) if re.search(r"Siguientes pasos|\bpasos\b", l)]
    if av:
        p.append(f"con diez pasos y la línea que nombra la nota, AVISOS avisa de los pasos: «{av[0][:200]}»")


def sin_poder_escribir(raiz, j, out, antes, despues, p, que, copia=False):
    if rc_ok(j, out, p, que):
        for r_ in ("sesiones.md", "decisiones.md"):
            if despues[r_] == antes[r_]:
                p.append(f"{que}: no escribió {r_}")
        if "El plan está escrito." not in (despues["proyecto.md"] or ""):
            p.append(f"{que}: no escribió el Estatus de proyecto.md")
    ps = [s.split("\n")[0] for s in pasos_de(despues["proyecto.md"])]
    if ps != [f"- Paso {i}." for i in range(1, 15)]:
        p.append(f"{que}: los catorce pasos no se quedaron donde estaban: {len(ps)} pasos")
    if nombran_la_nota(despues["proyecto.md"]):
        p.append(f"{que}: se añadió a «Siguientes pasos» una línea que nombra la nota, y la nota no se escribió: "
                 f"«{nombran_la_nota(despues['proyecto.md'])[0][:160]}»")
    if "pasos_archivados" in j:
        p.append(f"{que}: devuelve «pasos_archivados» = {j.get('pasos_archivados')!r} aunque no movió nada")
    if not copia and NOTA not in json.dumps(j.get("fallidos"), ensure_ascii=False):
        p.append(f"{que}: «fallidos» no trae {NOTA}: {j.get('fallidos')!r}")
    lineas = [l for l in linea_de_la_nota(j) if re.search(r"qued|\bstay", l, re.I)]
    if len(lineas) != 1:
        p.append(f"{que}: la «respuesta» no tiene una línea que diga que los pasos se quedan y nombre {NOTA_NOMBRE}: "
                 f"{breve(j)}")


def rc_ok(j, out, p, que):
    if not j or j.get("error"):
        p.append(f"{que}: el cierre no se escribió: {out.strip()[-300:]}")
        return False
    return True


def nota_imposible(p):
    raiz = raiz_nueva(14)
    (raiz / PROYECTO / "taller").write_text("no es una carpeta\n", encoding="utf-8")
    rc, j, out, antes, despues = cerrar(raiz, cambios_con())
    if rc != 0:
        p.append(f"cerrar.py salió con {rc}: {out.strip()[-300:]}")
    sin_poder_escribir(raiz, j, out, antes, despues, p, "Con taller como archivo")


# --- añadidas --------------------------------------------------------------------------------------------------------

LARGO = ("- Paso 11, con detalle:\n"
         "  sigue en otra línea.\n"
         "  - subviñeta uno.\n"
         "  - subviñeta dos.\n")


def paso_largo_entero(p):
    raiz = raiz_nueva(siguientes=pasos(10) + LARGO + pasos(14, 12))   # en el disco al abrir; el cierre no añade
    rc, j, out, antes, despues = cerrar(raiz, cambios_con())
    if rc != 0:
        p.append(f"cerrar.py salió con {rc}: {out.strip()[-300:]}")
    mira_archivado(raiz, j, out, antes, despues, 4, p, "Con un paso largo")
    mira_diez(despues, p, "Con un paso largo")
    mira_nota(raiz, [LARGO] + [f"- Paso {i}.\n" for i in range(12, 15)], p, "Con un paso largo")
    sp = seccion_pasos(despues["proyecto.md"])
    for linea in LARGO.split("\n"):
        if linea.strip() and linea in sp.split("\n"):
            p.append(f"una línea del paso largo se quedó en proyecto.md: «{linea}»")


def linea_una_vez(p):
    # tercera ronda: el proyecto ya tiene la línea (y la nota) y doce pasos en el disco al abrir (de otra persona)
    que = "La línea y doce pasos"
    raiz = raiz_nueva(siguientes=LINEA + pasos(12))
    (raiz / NOTA).parent.mkdir(parents=True, exist_ok=True)
    (raiz / NOTA).write_text(VIEJA + BLOQUE_VIEJO, encoding="utf-8")
    rc, j, out, antes, despues = cerrar(raiz, cambios_con())
    if rc != 0:
        p.append(f"{que}: cerrar.py salió con {rc}: {out.strip()[-300:]}")
    mira_archivado(raiz, j, out, antes, despues, 2, p, que)
    mira_diez(despues, p, que)
    t = mira_nota(raiz, ["- Paso 11.\n", "- Paso 12.\n"], p, que) or ""
    if LINEA.strip() in t:
        p.append(f"{que}: la línea que nombra la nota se movió a la nota")


def paso_viejo_se_vuelve_linea(p):
    """Añadido D: el paso que la primera ronda escribía para nombrar la nota se vuelve la línea en cualquier cierre que
    escriba proyecto.md, y no cuenta entre los diez."""
    for que, proyecto_, quedan in (
            ("Nueve y el paso viejo, solo el Estatus", {"estatus": ESTATUS}, [f"- Paso {i}." for i in range(1, 10)]),
            ("Nueve y el paso viejo, la sesión añade «- Paso 10.»",
             {"reemplazos": [{"de": "- Paso 9.\n", "a": "- Paso 9.\n- Paso 10.\n"}]},
             [f"- Paso {i}." for i in range(1, 11)])):
        raiz = raiz_nueva(siguientes=pasos(9) + PASO_VIEJO)
        (raiz / NOTA).parent.mkdir(parents=True, exist_ok=True)
        (raiz / NOTA).write_text(VIEJA + BLOQUE_VIEJO, encoding="utf-8")
        ab = abierto(raiz)
        cambios = {"sesion": SESION_HOY, "decisiones": list(DECISION), "proyecto": proyecto_}
        rc, j, out, antes, despues = cerrar(raiz, cambios, "--abierto", ab)
        if rc != 0:
            p.append(f"{que}: cerrar.py salió con {rc}: {out.strip()[-300:]}")
        escrito(j, out, antes, despues, p, que)
        if despues["proyecto.md"] == antes["proyecto.md"]:
            p.append(f"{que}: no escribió proyecto.md")
        mira_diez(despues, p, que, quedan)
        if "pasos_de_mas" in j:
            p.append(f"{que}: el paso viejo cuenta entre los diez: «pasos_de_mas» = {j.get('pasos_de_mas')!r}")
        if (j.get("pasos_archivados") or {}).get("movidos"):
            p.append(f"{que}: movió pasos: «pasos_archivados» = {j.get('pasos_archivados')!r}")
        t = leer(raiz / NOTA)
        if t != VIEJA + BLOQUE_VIEJO:
            p.append(f"{que}: la nota cambió sin que nada se moviera: «{(t or '')[-300:]}»")


def copia_con_listado(con_nota_en_la_carpeta, raiz=None, nota_traida=False):
    """La raíz de diez pasos y su copia con el estado de espejo.py: los tres registros registrados y el listado del
    proyecto apuntado; la nota, si está, solo en la carpeta (no traída a la copia). Segunda ronda: catorce pasos en el
    disco, para que los de más de diez sean de la apertura y el cierre no añada ninguno. Segunda ronda de los arreglos de F12:
    con «raiz», esa raíz en lugar de la de catorce; con nota_traida, la nota de la carpeta también está en la copia y
    registrada, como la deja device_stage_files con espejo.py registrar."""
    raiz = raiz or raiz_nueva(14)
    if con_nota_en_la_carpeta:
        (raiz / NOTA).parent.mkdir(parents=True, exist_ok=True)
        (raiz / NOTA).write_text(VIEJA + BLOQUE_VIEJO, encoding="utf-8")
    copia = raiz.parent / "copia" / "raiz"
    shutil.copytree(raiz, copia)
    if (copia / NOTA).exists() and not nota_traida:
        (copia / NOTA).unlink()
    args = []
    for r_ in [f"{PROYECTO}/{n}" for n in REGISTROS] + ([NOTA] if nota_traida and (copia / NOTA).exists() else []):
        args += [r_, "1764000000000", str((copia / r_).stat().st_size)]
    rc, out = corre(ESPEJO, "registrar", copia, *args)
    if rc != 0:
        raise Montaje(f"espejo.py registrar salió con {rc}: {out.strip()[-200:]}")
    entradas = [{"name": f.relative_to(raiz / PROYECTO).as_posix(), "type": "file", "mtimeMs": 1764000000000,
                 "size": f.stat().st_size}
                for f in sorted((raiz / PROYECTO).rglob("*")) if f.is_file()]
    archivo = copia.parent / "listado-proyecto.json"
    archivo.write_text(json.dumps({"entries": entradas}), encoding="utf-8")
    rc, out = corre(ESPEJO, "listado", copia, PROYECTO, archivo)
    if rc != 0:
        raise Montaje(f"espejo.py listado salió con {rc}: {out.strip()[-200:]}")
    return raiz, copia


def en_la_copia(p):
    # sin la nota en la carpeta: se declara nueva
    raiz, copia = copia_con_listado(False)
    rc, j, out, antes, despues = cerrar(copia, cambios_con(), "--sin-fechas", "--comprobar")
    if rc != 0:
        p.append(f"--comprobar sobre la copia salió con {rc}: {out.strip()[-300:]}")
    todo = " ".join(respuesta(j))
    if not (NOTA_NOMBRE in todo and "espejo.py nuevo" in todo):
        p.append(f"sin la nota en el listado, --comprobar no dice que se declare con «espejo.py nuevo»: «{todo[:300]}»")
    # con la nota en la carpeta: se trae y se registra
    raiz2, copia2 = copia_con_listado(True)
    rc, j, out, antes, despues = cerrar(copia2, cambios_con(), "--sin-fechas", "--comprobar")
    if rc != 0:
        p.append(f"--comprobar sobre la copia (nota en la carpeta) salió con {rc}: {out.strip()[-300:]}")
    todo = " ".join(respuesta(j))
    if not (NOTA_NOMBRE in todo and "device_stage_files" in todo and "espejo.py registrar" in todo):
        p.append(f"con la nota en el listado, --comprobar no dice que se traiga con device_stage_files y se registre "
                 f"(«espejo.py registrar»): «{todo[:300]}»")
    # el cierre que escribe sin haberla preparado: se escribe, los pasos se quedan, una línea lo dice
    rc, j, out, antes, despues = cerrar(copia, cambios_con(), "--sin-fechas")
    if rc != 0:
        p.append(f"cerrar.py sobre la copia sin preparar la nota salió con {rc}: {out.strip()[-300:]}")
    sin_poder_escribir(copia, j, out, antes, despues, p, "Sobre la copia sin preparar la nota", copia=True)
    if (copia / NOTA).exists():
        p.append("sobre la copia sin preparar la nota, la nota se escribió en la copia aunque los pasos se quedaron")
    # Añadido: declarada nueva, el cierre sobre la copia sí la mueve
    raiz3, copia3 = copia_con_listado(False)
    corre(ESPEJO, "nuevo", copia3, NOTA)
    rc, j, out, antes, despues = cerrar(copia3, cambios_con(), "--sin-fechas")
    if rc != 0:
        p.append(f"cerrar.py sobre la copia con la nota declarada nueva salió con {rc}: {out.strip()[-300:]}")
    mira_archivado(copia3, j, out, antes, despues, 4, p, "Sobre la copia con la nota declarada nueva")
    mira_diez(despues, p, "Sobre la copia con la nota declarada nueva")


# --- segunda ronda: un paso nuevo en una lista llena es una pregunta ---------------------------------------------------

def abierto(raiz):
    """Una hora pasada del día de la prueba, ISO 8601 con desfase: la misma en todas las llamadas de una sesión. Los
    archivos de la raíz se fechan diez minutos antes, para que el cierre no los tome por escritos por otra persona
    desde que se abrió."""
    antes = time.time() - 600
    for x in raiz.rglob("*"):
        os.utime(str(x), (antes, antes))
    ahora = datetime.now(timezone.utc).astimezone()
    h = ahora - timedelta(minutes=1)
    if h.date() != ahora.date():
        h = ahora.replace(second=0, microsecond=0)
    return h.isoformat(timespec="seconds")


def primeras(t):
    return [s.split("\n")[0] for s in pasos_de(t)]


IDEAS = [  # lo que la línea de la pregunta tiene que decir, sin acentos ni mayúsculas
    (r"siguientes pasos", "nombra «Siguientes pasos»"),
    (r"propon", "pide a la sesión que proponga cuál sale"),
    (r"por ?que|\bwhy\b", "pide el porqué"),
    (r"hech", "nombra «hecho»"),
    (r"dos que son un", "nombra «dos que son uno»"),
    (r"nota", "nombra «a la nota»"),
    (r"una vez|una sola vez", "dice que se pregunte una vez"),
    (r"preguntas del cierre", "dice que va con las preguntas del cierre"),
]


def mira_pregunta(j, hay, esperados, nuevos, p, que):
    """«pasos_de_mas» con hay, tope, los pasos que pueden salir (en orden, sin el que nombra la nota) y los nuevos, y
    exactamente una línea de la «respuesta» que pide proponer cuál sale, con sus tres salidas, una vez."""
    pm = j.get("pasos_de_mas")
    if not isinstance(pm, dict):
        p.append(f"{que}: no devuelve «pasos_de_mas» (es {pm!r}); claves: {sorted(j)}")
    else:
        if pm.get("hay") != hay or pm.get("tope") != 10:
            p.append(f"{que}: «pasos_de_mas» trae hay={pm.get('hay')!r}, tope={pm.get('tope')!r}, no hay={hay}, tope=10")
        if esperados is not None and pm.get("pasos") != esperados:
            p.append(f"{que}: «pasos_de_mas.pasos» es {pm.get('pasos')!r}, no {esperados!r}")
        if any(NOTA_NOMBRE in str(x) for x in pm.get("pasos") or []):
            p.append(f"{que}: el paso que nombra la nota está entre los que pueden salir")
        if nuevos is not None and pm.get("nuevos") != nuevos:
            p.append(f"{que}: «pasos_de_mas.nuevos» es {pm.get('nuevos')!r}, no {nuevos!r}")
    lineas = [l for l in respuesta(j) if es_la_pregunta(l)]
    if len(lineas) != 1:
        p.append(f"{que}: la «respuesta» no tiene una línea que nombre «Siguientes pasos» y pida proponer cuál sale "
                 f"({len(lineas)}): {breve(j)}")
        return
    t = llano(lineas[0])
    for patron, idea in IDEAS:
        if not re.search(patron, t):
            p.append(f"{que}: la línea de la pregunta no {idea}: «{lineas[0][:300]}»")


def escrito(j, out, antes, despues, p, que, decision=True):
    if not j or j.get("error"):
        p.append(f"{que}: el cierre no se escribió: {out.strip()[-300:]}")
        return
    for r_ in ("sesiones.md", "decisiones.md") if decision else ():
        if despues[r_] == antes[r_]:
            p.append(f"{que}: no escribió {r_}")


def diez_y_uno_nuevo(p):
    for que, reemplazos, esperados in (
            ("Diez y uno nuevo al final", [{"de": "- Paso 10.\n", "a": "- Paso 10.\n- Paso 11.\n"}],
             [f"- Paso {i}." for i in range(1, 12)]),
            ("Diez y uno nuevo arriba", [{"de": "- Paso 1.\n", "a": "- Paso 11.\n- Paso 1.\n"}],
             ["- Paso 11."] + [f"- Paso {i}." for i in range(1, 11)])):
        raiz = raiz_nueva(10)
        ab = abierto(raiz)
        rc, j, out, antes, despues = cerrar(raiz, cambios_con(reemplazos), "--comprobar", "--abierto", ab)
        if rc != 0:
            p.append(f"{que}, --comprobar: salió con {rc}: {out.strip()[-300:]}")
        if despues != antes or list(raiz.rglob(NOTA_NOMBRE)):
            p.append(f"{que}, --comprobar: escribió algo")
        if "pasos_archivados" in j:
            p.append(f"{que}, --comprobar: movería pasos solo: «pasos_archivados» = {j.get('pasos_archivados')!r}")
        mira_pregunta(j, 11, esperados, ["- Paso 11."], p, f"{que}, --comprobar")
        rc, j, out, antes, despues = cerrar(raiz, cambios_con(reemplazos), "--abierto", ab)
        if rc != 0:
            p.append(f"{que}: cerrar.py salió con {rc}; el tope no bloquea: {out.strip()[-300:]}")
        escrito(j, out, antes, despues, p, que)
        if "El plan está escrito." not in (despues["proyecto.md"] or ""):
            p.append(f"{que}: no escribió el Estatus")
        ps = primeras(despues["proyecto.md"])
        if ps != esperados:
            p.append(f"{que}: «Siguientes pasos» no quedó con los once, el nuevo incluido: {ps!r}")
        if list(raiz.rglob(NOTA_NOMBRE)):
            p.append(f"{que}: se creó {NOTA_NOMBRE} sin la pregunta")
        if nombran_la_nota(despues["proyecto.md"]):
            p.append(f"{que}: una línea de «Siguientes pasos» nombra la nota sin que nada se moviera")
        if "pasos_archivados" in j:
            p.append(f"{que}: movió pasos solo: «pasos_archivados» = {j.get('pasos_archivados')!r}")
        mira_pregunta(j, 11, esperados, ["- Paso 11."], p, que)


def catorce_sin_anadir(p):
    raiz = raiz_nueva(14)
    rc, j, out, antes, despues = cerrar(raiz, cambios_con())
    if rc != 0:
        p.append(f"Catorce y solo el Estatus: cerrar.py salió con {rc}: {out.strip()[-300:]}")
    mira_archivado(raiz, j, out, antes, despues, 4, p, "Catorce y solo el Estatus")
    mira_diez(despues, p, "Catorce y solo el Estatus")
    mira_nota(raiz, [f"- Paso {i}.\n" for i in range(11, 15)], p, "Catorce y solo el Estatus")
    # quita uno hecho de los diez primeros y no añade: trece al cerrar, se mueven tres
    que = "Catorce, quita uno hecho"
    raiz = raiz_nueva(14)
    rc, j, out, antes, despues = cerrar(raiz, cambios_con([{"de": "- Paso 3.\n", "a": ""}]))
    if rc != 0:
        p.append(f"{que}: cerrar.py salió con {rc}: {out.strip()[-300:]}")
    mira_archivado(raiz, j, out, antes, despues, 3, p, que)
    mira_diez(despues, p, que, [f"- Paso {i}." for i in (1, 2, 4, 5, 6, 7, 8, 9, 10, 11)])
    mira_nota(raiz, [f"- Paso {i}.\n" for i in range(12, 15)], p, que)


def catorce_y_uno_nuevo(p):
    for que, reemplazos, puede_salir in (
            ("Catorce y uno nuevo al final", [{"de": "- Paso 14.\n", "a": "- Paso 14.\n- Paso 15.\n"}],
             [f"- Paso {i}." for i in range(1, 11)] + ["- Paso 15."]),
            ("Catorce y uno nuevo arriba", [{"de": "- Paso 1.\n", "a": "- Paso 15.\n- Paso 1.\n"}],
             ["- Paso 15."] + [f"- Paso {i}." for i in range(1, 11)])):
        raiz = raiz_nueva(14)
        ab = abierto(raiz)
        rc, j, out, antes, despues = cerrar(raiz, cambios_con(reemplazos), "--comprobar", "--abierto", ab)
        if rc != 0 or despues != antes or (raiz / NOTA).exists():
            p.append(f"{que}, --comprobar: salió con {rc} o escribió algo: {out.strip()[-200:]}")
        if j.get("pasos_archivados") != {"nota": NOTA_REL, "movidos": 4}:
            p.append(f"{que}, --comprobar: «pasos_archivados» es {j.get('pasos_archivados')!r}, no 4 movidos")
        mira_pregunta(j, 11, puede_salir, ["- Paso 15."], p, f"{que}, --comprobar")
        rc, j, out, antes, despues = cerrar(raiz, cambios_con(reemplazos), "--abierto", ab)
        if rc != 0:
            p.append(f"{que}: cerrar.py salió con {rc}: {out.strip()[-300:]}")
        mira_archivado(raiz, j, out, antes, despues, 4, p, que, pregunta=True)
        mira_nota(raiz, [f"- Paso {i}.\n" for i in range(11, 15)], p, que)
        # once pasos: los diez de la apertura y el nuevo en su sitio; la línea que nombra la nota no es uno
        mira_diez(despues, p, que, puede_salir)
        if "- Paso 15." in (leer(raiz / NOTA) or ""):
            p.append(f"{que}: el paso nuevo se movió a la nota")
        mira_pregunta(j, 11, puede_salir, ["- Paso 15."], p, que)
        # la misma sesión, otra llamada sin respuesta que solo reescribe el Estatus: nada más se mueve
        nota_antes = leer(raiz / NOTA)
        otra = {"proyecto": {"estatus": f"{FECHA} · **Sigue el plan.**\n- **Siguiente:** lanzarla."}}
        rc, j, out, antes, despues = cerrar(raiz, otra, "--abierto", ab)
        q2 = f"{que}, otra llamada sin respuesta"
        if rc != 0 or not j or j.get("error"):
            p.append(f"{q2}: el cierre no se escribió: {out.strip()[-300:]}")
        if (j.get("pasos_archivados") or {}).get("movidos"):
            p.append(f"{q2}: movió más pasos: «pasos_archivados» = {j.get('pasos_archivados')!r}")
        if leer(raiz / NOTA) != nota_antes:
            p.append(f"{q2}: la nota cambió")
        if primeras(despues["proyecto.md"]) != primeras(antes["proyecto.md"]):
            p.append(f"{q2}: «Siguientes pasos» cambió: {primeras(despues['proyecto.md'])!r}")
        mira_pregunta(j, 11, puede_salir, None, p, q2)
        if "- Paso 15." not in ((j.get("pasos_de_mas") or {}).get("nuevos") or []):
            p.append(f"{q2}: el paso nuevo ya no cuenta como nuevo: {j.get('pasos_de_mas')!r}")


def con_la_respuesta(p):
    # (a) hecho, o dos que son uno: un reemplazo en la misma sesión, sin «sesion» ni «decisiones»
    for que, respuesta_ in (
            ("Respuesta «ya está hecho»", [{"de": "- Paso 3.\n", "a": ""}]),
            ("Respuesta «dos que son uno»", [{"de": "- Paso 3.\n- Paso 4.\n", "a": "- Paso 3 y 4.\n"}])):
        raiz = raiz_nueva(10)
        ab = abierto(raiz)
        rc, j, out, antes, despues = cerrar(raiz, cambios_con([{"de": "- Paso 10.\n", "a": "- Paso 10.\n- Paso 11.\n"}]),
                                            "--abierto", ab)
        if rc != 0 or not j or j.get("error"):
            p.append(f"{que}: el primer cierre no se escribió: {out.strip()[-300:]}")
        rc, j, out, antes, despues = cerrar(raiz, {"proyecto": {"reemplazos": respuesta_}}, "--abierto", ab)
        if rc != 0 or not j or j.get("error"):
            p.append(f"{que}: el cierre con la respuesta no se escribió: {out.strip()[-300:]}")
        ps = primeras(despues["proyecto.md"])
        if len(ps) != 10 or "- Paso 11." not in ps:
            p.append(f"{que}: no quedaron diez con el nuevo: {ps!r}")
        if "pasos_de_mas" in j:
            p.append(f"{que}: todavía devuelve «pasos_de_mas» = {j.get('pasos_de_mas')!r}")
        if "pasos_archivados" in j:
            p.append(f"{que}: movió algo: «pasos_archivados» = {j.get('pasos_archivados')!r}")
        if list(raiz.rglob(NOTA_NOMBRE)):
            p.append(f"{que}: hay una nota {NOTA_NOMBRE} en la raíz, y ninguna llamada de esta sesión tenía que crearla")
    # (b) a la nota, de once: quedan diez y no vuelve la pregunta. Tercera ronda: sin nota ni línea antes de la sesión
    # (la nota se crea y la línea la nombra), con uno viejo y en otra raíz con el nuevo; y con la nota y la línea ya
    # escritas (lo que tenía la nota no se toca, lo nuevo va encima, la línea no se repite).
    for que, sale, con_nota in (("Respuesta «a la nota», uno viejo, sin nota", "- Paso 3.", False),
                                ("Respuesta «a la nota», el nuevo, sin nota", "- Paso 11.", False),
                                ("Respuesta «a la nota», uno viejo, con la nota y la línea", "- Paso 3.", True)):
        raiz = raiz_nueva(siguientes=(LINEA if con_nota else "") + pasos(10))
        if con_nota:
            (raiz / NOTA).parent.mkdir(parents=True, exist_ok=True)
            (raiz / NOTA).write_text(VIEJA + BLOQUE_VIEJO, encoding="utf-8")
        ab = abierto(raiz)
        rc, j, out, antes, despues = cerrar(raiz, cambios_con([{"de": "- Paso 10.\n", "a": "- Paso 10.\n- Paso 11.\n"}]),
                                            "--abierto", ab)
        if rc != 0 or not j or j.get("error"):
            p.append(f"{que}: el primer cierre no se escribió: {out.strip()[-300:]}")
        mira_pregunta(j, 11, [f"- Paso {i}." for i in range(1, 12)], ["- Paso 11."], p, f"{que}, primer cierre")
        if leer(raiz / NOTA) != ((VIEJA + BLOQUE_VIEJO) if con_nota else None):
            p.append(f"{que}: el primer cierre, sin respuesta, cambió o creó la nota")
        rc, j, out, antes, despues = cerrar(raiz, {"proyecto": {"a_la_nota": [sale]}}, "--abierto", ab)
        if rc != 0 or not j or j.get("error"):
            p.append(f"{que}: el cierre con la respuesta no se escribió: {out.strip()[-300:]}")
        mira_diez(despues, p, que, [f"- Paso {i}." for i in range(1, 12) if f"- Paso {i}." != sale])
        if "pasos_de_mas" in j:
            p.append(f"{que}: todavía devuelve «pasos_de_mas» = {j.get('pasos_de_mas')!r}")
        if j.get("pasos_archivados") != {"nota": NOTA_REL, "movidos": 1}:
            p.append(f"{que}: «pasos_archivados» es {j.get('pasos_archivados')!r}, no 1 movido")
        t = mira_nota(raiz, [sale + "\n"], p, que, fecha=r"20\d\d-\d\d-\d\d") or ""
        if con_nota:
            if "# Siguientes pasos archivados\n" not in t or BLOQUE_VIEJO not in t:
                p.append(f"{que}: lo que tenía la nota no sigue byte a byte: «{t[-300:]}»")
            elif sale + "\n" not in t[:t.find(BLOQUE_VIEJO)]:
                p.append(f"{que}: «{sale}» no va en la nota encima de lo que había: «{t[:400]}»")
        if LINEA.strip() in t:
            p.append(f"{que}: la línea que nombra la nota se movió a la nota")

# --- arreglos de la revisión de F12 (encargo-arreglos-revision-F12-P69-P71, 2026-12-02) ------------------------------
# E. Con proyecto.md rechazado, los pasos se quedan en él, la nota no recibe nada y la respuesta lo dice. Antes la nota se
#    escribía primero y nadie la deshacía: los pasos quedaban en los dos sitios, la respuesta decía «moví» y, repetido el
#    cierre con --forzar, la nota los llevaba dos veces.
# F. Los pasos que el mismo cierre mueve a la nota no cuentan para la comprobación de que proyecto.md no encoja a menos
#    de la mitad: con 40 pasos largos (el caso de Platform), quedan diez, la nota lleva los 30 una sola vez.

OBJETIVO_LARGO = "Lanzar la campaña de fin de año. " + "Con mucho detalle que una sesión quita de golpe. " * 120


def raiz_con_objetivo_largo(n_pasos):
    raiz = raiz_nueva(n_pasos)
    f = raiz / PROYECTO / "proyecto.md"
    f.write_text(f.read_text(encoding="utf-8").replace("Lanzar la campaña de fin de año.\n", OBJETIVO_LARGO + "\n"),
                 encoding="utf-8")
    return raiz


def proyecto_rechazado(p):
    quita = [{"de": OBJETIVO_LARGO, "a": "Lanzar la campaña."}]   # encoge proyecto.md a menos de la mitad por sí solo
    for con_nota in (False, True):
        que = "Con proyecto.md rechazado" + (" y la nota ya escrita" if con_nota else "")
        raiz = raiz_con_objetivo_largo(14)
        if con_nota:
            (raiz / NOTA).parent.mkdir(parents=True, exist_ok=True)
            (raiz / NOTA).write_text(VIEJA + BLOQUE_VIEJO, encoding="utf-8")
        nota_antes = leer(raiz / NOTA)
        rc, j, out, antes, despues = cerrar(raiz, cambios_con(quita))
        if rc != 0:
            p.append(f"{que}: cerrar.py salió con {rc}: {out.strip()[-300:]}")
        if not j:
            p.append(f"{que}: cerrar.py no devolvió JSON: {out.strip()[-300:]}")
            continue
        if "proyecto.md" not in json.dumps(j.get("rechazados"), ensure_ascii=False):
            p.append(f"{que}: proyecto.md no salió rechazado, la prueba no prueba nada: {j.get('rechazados')!r}")
        if despues["proyecto.md"] != antes["proyecto.md"]:
            p.append(f"{que}: proyecto.md cambió aunque se rechazó")
        if leer(raiz / NOTA) != nota_antes:
            p.append(f"{que}: la nota recibió algo aunque proyecto.md no se escribió: «{(leer(raiz / NOTA) or '')[:300]}»")
        if "pasos_archivados" in j:
            p.append(f"{que}: devuelve «pasos_archivados» = {j.get('pasos_archivados')!r} aunque no movió nada")
        for l in respuesta(j):
            if re.search(r"(?<!no )\bmov[ií]\b", l):
                p.append(f"{que}: la «respuesta» dice que movió pasos: «{l[:200]}»")
        lineas = [l for l in linea_de_la_nota(j) if re.search(r"qued|\bstay", l, re.I)]
        if len(lineas) != 1:
            p.append(f"{que}: la «respuesta» no tiene una línea que diga que los pasos se quedan y nombre {NOTA_NOMBRE}: "
                     f"{breve(j)}")
        if NOTA in json.dumps(j.get("fallidos"), ensure_ascii=False):
            p.append(f"{que}: «fallidos» trae la nota, que no falló: {j.get('fallidos')!r}")
        # repetido con --forzar, como pide el rechazo: la nota lleva los cuatro una sola vez
        rc, j, out, antes, despues = cerrar(raiz, {"proyecto": {"estatus": ESTATUS, "reemplazos": quita}},
                                            "--forzar", f"{PROYECTO}/proyecto.md")
        t = leer(raiz / NOTA) or ""
        for i in range(11, 15):
            if t.count(f"- Paso {i}.\n") != 1:
                p.append(f"{que}, repetido con --forzar: «- Paso {i}.» va {t.count(f'- Paso {i}.' + chr(10))} veces en la nota")
        mira_diez(despues, p, que + ", repetido con --forzar")


    # Segunda ronda de los arreglos: la nota vuelve byte a byte, con su BOM y sus finales de línea de Windows
    que = "Con proyecto.md rechazado y la nota con BOM y finales de línea de Windows"
    raiz = raiz_con_objetivo_largo(14)
    (raiz / NOTA).parent.mkdir(parents=True, exist_ok=True)
    crudo = b"\xef\xbb\xbf" + (VIEJA + BLOQUE_VIEJO).replace("\n", "\r\n").encode("utf-8")
    (raiz / NOTA).write_bytes(crudo)
    rc, j, out, antes, despues = cerrar(raiz, cambios_con(quita))
    if "proyecto.md" not in json.dumps(j.get("rechazados"), ensure_ascii=False):
        p.append(f"{que}: proyecto.md no salió rechazado, la prueba no prueba nada: {j.get('rechazados')!r}")
    if (raiz / NOTA).read_bytes() != crudo:
        p.append(f"{que}: la nota no volvió byte a byte: empieza por {(raiz / NOTA).read_bytes()[:12]!r} y tiene "
                 f"{(raiz / NOTA).read_bytes().count(bytes([13, 10]))} finales de Windows, no {crudo.count(bytes([13, 10]))}")


LARGO_N = "- Paso {i}, " + "con una explicación larga de lo que hay que hacer y de quién espera, " * 4 + "\n"


def cuarenta_largos(p):
    que = "Con 40 pasos largos"
    raiz = raiz_nueva(siguientes="".join(LARGO_N.format(i=i) for i in range(1, 41)))
    rc, j, out, antes, despues = cerrar(raiz, cambios_con())
    if rc != 0:
        p.append(f"{que}: cerrar.py salió con {rc}: {out.strip()[-300:]}")
    if "proyecto.md" in json.dumps(j.get("rechazados"), ensure_ascii=False):
        p.append(f"{que}: proyecto.md se rechazó por encoger, contando los pasos que van a la nota: {j.get('rechazados')!r}")
    mira_archivado(raiz, j, out, antes, despues, 30, p, que)
    mira_diez(despues, p, que, [LARGO_N.format(i=i).rstrip("\n") for i in range(1, 11)])
    t = leer(raiz / NOTA) or ""
    for i in range(11, 41):
        if t.count(LARGO_N.format(i=i)) != 1:
            p.append(f"{que}: el paso {i} va {t.count(LARGO_N.format(i=i))} veces en la nota, no una")



# --- segunda ronda de los arreglos de F12: la copia, por espejo.py devolver, y un paso que la nota ya tiene -------------

COMPUTADORA = "/Users/ana/Raiz"
PRO = f"{PROYECTO}/proyecto.md"


def devolver(copia, *extra):
    rc, out = corre(ESPEJO, "devolver", copia, COMPUTADORA, "--salidas", copia.parent / "salidas", *extra)
    try:
        return json.loads(out[out.index("{"):])
    except ValueError:
        raise Montaje(f"espejo.py devolver salió con {rc} y sin JSON: {out.strip()[-300:]}")


def en_la_computadora(raiz, d):
    """proyecto.md y la nota como quedarían en la computadora si se escribe todo lo que «devolver» da en sus lotes: lo
    que no va en ningún lote sigue como estaba en la carpeta."""
    ent = {x["rel"]: pathlib.Path(x["stagedPath"]) for l in d.get("lotes") or [] for x in l}
    return [leer(ent[r_]) if r_ in ent else (leer(raiz / r_) or "") for r_ in (PRO, NOTA)]


def cada_paso_una_vez(raiz, d, bloques, p, que):
    pro, nota = en_la_computadora(raiz, d)
    mal = [(x[:14], pro.count(x), nota.count(x)) for x in bloques if pro.count(x) + nota.count(x) != 1]
    if mal:
        p.append(f"{que}: en la computadora hay pasos que no están una sola vez entre proyecto.md y la nota "
                 f"(paso, veces en proyecto.md, veces en la nota): {mal[:4]}{'…' if len(mal) > 4 else ''}")


def orden_de(d):
    return [[x["rel"] for x in l] for l in d.get("lotes") or []]


def retenidos_de(d):
    return {x["rel"]: x["motivo"] for x in d.get("retenidos") or []}


def copia_devuelta(p):
    largos = [LARGO_N.format(i=i) for i in range(1, 41)]
    # (a) el caso de la revisión: 40 pasos largos y la nota declarada nueva; (b) lo mismo con la nota ya en la carpeta
    for con_nota in (False, True):
        que = "Sobre la copia con 40 pasos largos y la nota " + ("traída y registrada" if con_nota else "declarada nueva")
        raiz, copia = copia_con_listado(con_nota, raiz_nueva(siguientes="".join(largos)), nota_traida=con_nota)
        if not con_nota:
            corre(ESPEJO, "nuevo", copia, NOTA)
        rc, j, out, antes, despues = cerrar(copia, cambios_con(), "--sin-fechas")
        if (j.get("pasos_archivados") or {}).get("movidos") != 30:
            p.append(f"{que}: el cierre no movió los 30 en la copia, la prueba no prueba nada: {j.get('pasos_archivados')!r}")
            continue
        d = devolver(copia)
        orden, ret = orden_de(d), retenidos_de(d)
        if PRO in ret or NOTA in ret:
            p.append(f"{que}: «devolver» retiene {ret}: los pasos que fueron a la nota no son encoger")
        if not (orden and orden[0] == [NOTA] and any(PRO in l for l in orden[1:])):
            p.append(f"{que}: «devolver» no da la nota sola en el primer lote y proyecto.md en uno posterior: {orden}")
        cada_paso_una_vez(raiz, d, largos, p, que)
    # (c) proyecto.md retenido por lo suyo (un Objetivo largo quitado con --forzar en el cierre): la nota se retiene con él
    que = "Sobre la copia con proyecto.md retenido por «devolver»"
    quita = [{"de": OBJETIVO_LARGO, "a": "Lanzar la campaña."}]
    raiz, copia = copia_con_listado(False, raiz_con_objetivo_largo(14))
    corre(ESPEJO, "nuevo", copia, NOTA)
    rc, j, out, antes, despues = cerrar(copia, cambios_con(quita), "--sin-fechas", "--forzar", PRO)
    if (j.get("pasos_archivados") or {}).get("movidos") != 4:
        p.append(f"{que}: el cierre con --forzar no movió los 4 en la copia, la prueba no prueba nada: "
                 f"{j.get('pasos_archivados')!r} {j.get('rechazados')!r}")
        return
    d = devolver(copia)
    orden, ret = orden_de(d), retenidos_de(d)
    if PRO not in ret:
        p.append(f"{que}: proyecto.md no salió retenido, la prueba no prueba nada: {ret} {orden}")
    if NOTA not in ret or any(NOTA in l for l in orden):
        p.append(f"{que}: la nota no se retiene con proyecto.md (retenidos {sorted(ret)}, lotes {orden})")
    elif "proyecto.md" not in ret[NOTA]:
        p.append(f"{que}: el motivo de la nota no nombra proyecto.md: «{ret[NOTA]}»")
    pasos14 = [f"- Paso {i}.\n" for i in range(1, 15)]
    cada_paso_una_vez(raiz, d, pasos14, p, que)
    d = devolver(copia, "--forzar", PRO)
    orden, ret = orden_de(d), retenidos_de(d)
    if ret or not (orden and orden[0] == [NOTA] and any(PRO in l for l in orden[1:])):
        p.append(f"{que}, con --forzar de proyecto.md: no vuelven los dos, la nota primero (retenidos {ret}, lotes {orden})")
    cada_paso_una_vez(raiz, d, pasos14, p, que + ", con --forzar de proyecto.md")


def paso_que_la_nota_ya_tiene(p):
    for ya, que in ((range(11, 15), "Con los cuatro pasos ya en la nota y todavía en proyecto.md"),
                    (range(11, 13), "Con dos de los cuatro pasos ya en la nota")):
        raiz = raiz_nueva(14)
        (raiz / NOTA).parent.mkdir(parents=True, exist_ok=True)
        nota_antes = VIEJA + f"## {FECHA}\n" + "".join(f"- Paso {i}.\n" for i in ya) + "\n" + BLOQUE_VIEJO
        (raiz / NOTA).write_text(nota_antes, encoding="utf-8")
        rc, j, out, antes, despues = cerrar(raiz, cambios_con())
        if rc != 0:
            p.append(f"{que}: cerrar.py salió con {rc}: {out.strip()[-300:]}")
        if not j:
            p.append(f"{que}: cerrar.py no devolvió JSON: {out.strip()[-300:]}")
            continue
        t = leer(raiz / NOTA) or ""
        for i in range(11, 15):
            if t.count(f"- Paso {i}.\n") != 1:
                p.append(f"{que}: «- Paso {i}.» va {t.count(f'- Paso {i}.' + chr(10))} veces en la nota, no una")
        if BLOQUE_VIEJO not in t:
            p.append(f"{que}: lo que la nota tenía de antes no sigue tal cual")
        if len(ya) == 4 and t != nota_antes:
            p.append(f"{que}: la nota cambió aunque ya tenía los cuatro")
        if (j.get("pasos_archivados") or {}).get("movidos") != 4:
            p.append(f"{que}: «pasos_archivados» es {j.get('pasos_archivados')!r}: los cuatro salen de proyecto.md")
        if j.get("pasos_sin_archivar") or NOTA in json.dumps(j.get("fallidos"), ensure_ascii=False):
            p.append(f"{que}: el cierre da los pasos por no archivados: {j.get('pasos_sin_archivar')!r} {j.get('fallidos')!r}")
        mira_diez(despues, p, que)


CASOS = [
    ("Catorce pasos: quedan los diez primeros, cuatro van a la nota y una línea la nombra, sin preguntar (esencial)",
     esencial),
    ("Si la nota ya existe, lo nuevo va encima y lo de antes no se toca", nota_que_ya_existe),
    ("Con diez pasos o menos no se mueve nada ni se crea la nota", diez_o_menos),
    ("El aviso de la apertura dice que el cierre moverá el resto", aviso_de_la_apertura),
    ("Si la nota no se puede escribir, el cierre se escribe y los pasos se quedan", nota_imposible),
    ("Un paso de varias líneas se mueve entero", paso_largo_entero),
    ("La línea que nombra la nota se escribe una vez y nunca es un paso", linea_una_vez),
    ("Sobre una copia, la nota se prepara antes del cierre", en_la_copia),
    ("El paso viejo que nombra la nota se vuelve la línea y no cuenta entre los diez", paso_viejo_se_vuelve_linea),
    ("Diez y la sesión añade uno: no se mueve nada y se pregunta cuál sale (esencial)", diez_y_uno_nuevo),
    ("Catorce al abrir y la sesión no añade: se mueven sin preguntar", catorce_sin_anadir),
    ("Catorce al abrir y la sesión añade uno: lo de la apertura se mueve y el nuevo se pregunta", catorce_y_uno_nuevo),
    ("Con la respuesta, el cierre se repite con ese reemplazo y lo que sale a la nota va allí", con_la_respuesta),
    ("Con proyecto.md rechazado, los pasos se quedan, la nota no recibe nada y la respuesta lo dice (esencial)",
     proyecto_rechazado),
    ("Los pasos que van a la nota no cuentan para que proyecto.md encoja: con 40 largos, quedan diez", cuarenta_largos),
    ("Sobre la copia, «espejo.py devolver» da la nota y proyecto.md juntos o ninguno: cada paso queda en un solo sitio (esencial)",
     copia_devuelta),
    ("Un paso que la nota ya tiene no se añade otra vez y sale de proyecto.md", paso_que_la_nota_ya_tiene),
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
