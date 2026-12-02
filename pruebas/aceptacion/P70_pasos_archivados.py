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

Uso, desde la raíz del repositorio: python3 -I pruebas/aceptacion/P70_pasos_archivados.py (0 pasa, 1 falla, 2 no se montó).
"""
import atexit, json, pathlib, re, shutil, subprocess, sys, tempfile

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


def cambios_con(reemplazos=None):
    pr = {"estatus": ESTATUS}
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


def mira_archivado(raiz, j, out, antes, despues, movidos, p, que):
    """Lo común a un cierre que mueve pasos: la entrada y la decisión escritas, diez pasos, la clave y la línea."""
    if not j:
        p.append(f"{que}: cerrar.py no devolvió JSON: {out.strip()[-300:]}")
        return
    for r_ in ("sesiones.md", "decisiones.md"):
        if despues[r_] == antes[r_]:
            p.append(f"{que}: no escribió {r_}")
    if "pasos_de_mas" in j:
        p.append(f"{que}: todavía devuelve «pasos_de_mas» = {j.get('pasos_de_mas')!r}")
    pa = j.get("pasos_archivados")
    if pa != {"nota": NOTA_REL, "movidos": movidos}:
        p.append(f"{que}: «pasos_archivados» es {pa!r}, no {{'nota': '{NOTA_REL}', 'movidos': {movidos}}}")
    lineas = linea_de_la_nota(j)
    if len(lineas) != 1:
        p.append(f"{que}: la «respuesta» no tiene una línea que nombre {NOTA_NOMBRE} ({len(lineas)}): {breve(j)}")
    else:
        if not re.search(rf"\b{movidos}\b", lineas[0]):
            p.append(f"{que}: la línea de la nota no dice cuántos pasos movió ({movidos}): «{lineas[0][:300]}»")
    # solo las líneas de los pasos: otras líneas de la «respuesta» dicen «sin preguntar» con todo derecho
    for l in respuesta(j):
        if (NOTA_NOMBRE in l or "Siguientes pasos" in l) and (PREGUNTA.search(l) or "pasos_de_mas" in l):
            p.append(f"{que}: una línea de la «respuesta» sobre los pasos todavía pregunta: «{l[:160]}…»")


def mira_nota(raiz, esperados, p, que):
    """La nota: cabecera de nota del taller, título, «## FECHA» y debajo los pasos movidos, en orden y tal como eran."""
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
    b = re.search(rf"^## {FECHA}[ \t]*\n(.*?)(?=^## |\Z)", t, re.M | re.S)
    if not b:
        p.append(f"{que}: la nota no tiene el bloque «## {FECHA}»")
        return t
    bloque = b.group(1)
    if bloque.strip() != "".join(esperados).strip():
        p.append(f"{que}: debajo de «## {FECHA}» no están los pasos movidos en su orden y tal cual: «{bloque[:300]}»")
    return t


def mira_diez(despues, p, que):
    ps = pasos_de(despues["proyecto.md"])
    if len(ps) != 10:
        p.append(f"{que}: «Siguientes pasos» tiene {len(ps)} pasos, no diez")
        return ps
    for i in range(9):
        if not ps[i].startswith(f"- Paso {i + 1}."):
            p.append(f"{que}: el paso {i + 1} es «{ps[i][:80]}», no «Paso {i + 1}.»")
            break
    if NOTA not in ps[9] and NOTA_REL not in ps[9]:
        p.append(f"{que}: el décimo paso no nombra {NOTA_REL}: «{ps[9][:120]}»")
    return ps


def catorce(desde=11):
    return [{"de": "- Paso 10.\n", "a": "- Paso 10.\n" + pasos(14, desde)}]


# --- los escenarios -------------------------------------------------------------------------------------------------

def esencial(p):
    raiz = raiz_nueva(10)
    rc, j, out, antes, despues = cerrar(raiz, cambios_con(catorce()), "--comprobar")
    if rc != 0:
        p.append(f"--comprobar salió con {rc}: {out.strip()[-300:]}")
    if despues != antes or (raiz / NOTA).exists():
        p.append("--comprobar escribió algo")
    if "pasos_de_mas" in j:
        p.append(f"--comprobar todavía devuelve «pasos_de_mas» = {j.get('pasos_de_mas')!r}")
    if j.get("pasos_archivados") != {"nota": NOTA_REL, "movidos": 5}:
        p.append(f"--comprobar no dice lo que movería: «pasos_archivados» es {j.get('pasos_archivados')!r}")
    rc, j, out, antes, despues = cerrar(raiz, cambios_con(catorce()))
    if rc != 0:
        p.append(f"cerrar.py salió con {rc}: {out.strip()[-300:]}")
    mira_archivado(raiz, j, out, antes, despues, 5, p, "Con catorce")
    mira_diez(despues, p, "Con catorce")
    mira_nota(raiz, [f"- Paso {i}.\n" for i in range(10, 15)], p, "Con catorce")


VIEJA = ("---\nestado: borrador\nactualizado: 2026-11-20\naportacion: Los pasos que salieron de «Siguientes pasos».\n"
         "basado_en: proyecto.md\n---\n# Siguientes pasos archivados\n\n")
BLOQUE_VIEJO = "## 2026-11-20\n- Paso viejo.\n"


def nota_que_ya_existe(p):
    raiz = raiz_nueva(10)
    (raiz / NOTA).parent.mkdir(parents=True, exist_ok=True)
    (raiz / NOTA).write_text(VIEJA + BLOQUE_VIEJO, encoding="utf-8")
    rc, j, out, antes, despues = cerrar(raiz, cambios_con(catorce()))
    if rc != 0:
        p.append(f"cerrar.py salió con {rc}: {out.strip()[-300:]}")
    t = mira_nota(raiz, [f"- Paso {i}.\n" for i in range(10, 15)], p, "Con la nota") or ""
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
    raiz = raiz_nueva(10)
    (raiz / PROYECTO / "taller").write_text("no es una carpeta\n", encoding="utf-8")
    rc, j, out, antes, despues = cerrar(raiz, cambios_con(catorce()))
    if rc != 0:
        p.append(f"cerrar.py salió con {rc}: {out.strip()[-300:]}")
    sin_poder_escribir(raiz, j, out, antes, despues, p, "Con taller como archivo")


# --- añadidas --------------------------------------------------------------------------------------------------------

LARGO = ("- Paso 11, con detalle:\n"
         "  sigue en otra línea.\n"
         "  - subviñeta uno.\n"
         "  - subviñeta dos.\n")


def paso_largo_entero(p):
    raiz = raiz_nueva(10)
    a = "- Paso 10.\n" + LARGO + pasos(14, 12)
    rc, j, out, antes, despues = cerrar(raiz, cambios_con([{"de": "- Paso 10.\n", "a": a}]))
    if rc != 0:
        p.append(f"cerrar.py salió con {rc}: {out.strip()[-300:]}")
    mira_archivado(raiz, j, out, antes, despues, 5, p, "Con un paso largo")
    mira_diez(despues, p, "Con un paso largo")
    mira_nota(raiz, ["- Paso 10.\n", LARGO] + [f"- Paso {i}.\n" for i in range(12, 15)], p, "Con un paso largo")
    sp = seccion_pasos(despues["proyecto.md"])
    for linea in LARGO.split("\n"):
        if linea.strip() and linea in sp.split("\n"):
            p.append(f"una línea del paso largo se quedó en proyecto.md: «{linea}»")


PUNTERO = f"- Lo demás, en `{NOTA}`.\n"


def puntero_no_se_mueve(p):
    for que, de, a in (
            ("Añadidos al final", PUNTERO, PUNTERO + "- Paso 10.\n- Paso 11.\n"),
            ("Añadidos antes del que nombra la nota", "- Paso 9.\n", "- Paso 9.\n- Paso 10.\n- Paso 11.\n")):
        raiz = raiz_nueva(siguientes=pasos(9) + PUNTERO)
        (raiz / NOTA).parent.mkdir(parents=True, exist_ok=True)
        (raiz / NOTA).write_text(VIEJA + BLOQUE_VIEJO, encoding="utf-8")
        rc, j, out, antes, despues = cerrar(raiz, cambios_con([{"de": de, "a": a}]))
        if rc != 0:
            p.append(f"{que}: cerrar.py salió con {rc}: {out.strip()[-300:]}")
        mira_archivado(raiz, j, out, antes, despues, 2, p, que)
        ps = mira_diez(despues, p, que)
        nombran = [s for s in ps if NOTA_NOMBRE in s]
        if len(nombran) != 1:
            p.append(f"{que}: {len(nombran)} pasos nombran la nota, no uno")
        t = mira_nota(raiz, ["- Paso 10.\n", "- Paso 11.\n"], p, que) or ""
        if "Lo demás, en" in t:
            p.append(f"{que}: el paso que nombra la nota se movió a la nota")


def copia_con_listado(con_nota_en_la_carpeta):
    """La raíz de diez pasos y su copia con el estado de espejo.py: los tres registros registrados y el listado del
    proyecto apuntado; la nota, si está, solo en la carpeta (no traída a la copia)."""
    raiz = raiz_nueva(10)
    if con_nota_en_la_carpeta:
        (raiz / NOTA).parent.mkdir(parents=True, exist_ok=True)
        (raiz / NOTA).write_text(VIEJA + BLOQUE_VIEJO, encoding="utf-8")
    copia = raiz.parent / "copia" / "raiz"
    shutil.copytree(raiz, copia)
    if (copia / NOTA).exists():
        (copia / NOTA).unlink()
    args = []
    for n in REGISTROS:
        r_ = f"{PROYECTO}/{n}"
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
    rc, j, out, antes, despues = cerrar(copia, cambios_con(catorce()), "--sin-fechas", "--comprobar")
    if rc != 0:
        p.append(f"--comprobar sobre la copia salió con {rc}: {out.strip()[-300:]}")
    todo = " ".join(respuesta(j))
    if not (NOTA_NOMBRE in todo and "espejo.py nuevo" in todo):
        p.append(f"sin la nota en el listado, --comprobar no dice que se declare con «espejo.py nuevo»: «{todo[:300]}»")
    # con la nota en la carpeta: se trae y se registra
    raiz2, copia2 = copia_con_listado(True)
    rc, j, out, antes, despues = cerrar(copia2, cambios_con(catorce()), "--sin-fechas", "--comprobar")
    if rc != 0:
        p.append(f"--comprobar sobre la copia (nota en la carpeta) salió con {rc}: {out.strip()[-300:]}")
    todo = " ".join(respuesta(j))
    if not (NOTA_NOMBRE in todo and "device_stage_files" in todo and "espejo.py registrar" in todo):
        p.append(f"con la nota en el listado, --comprobar no dice que se traiga con device_stage_files y se registre "
                 f"(«espejo.py registrar»): «{todo[:300]}»")
    # el cierre que escribe sin haberla preparado: se escribe, los pasos se quedan, una línea lo dice
    rc, j, out, antes, despues = cerrar(copia, cambios_con(catorce()), "--sin-fechas")
    if rc != 0:
        p.append(f"cerrar.py sobre la copia sin preparar la nota salió con {rc}: {out.strip()[-300:]}")
    sin_poder_escribir(copia, j, out, antes, despues, p, "Sobre la copia sin preparar la nota", copia=True)
    if (copia / NOTA).exists():
        p.append("sobre la copia sin preparar la nota, la nota se escribió en la copia aunque los pasos se quedaron")
    # Añadido: declarada nueva, el cierre sobre la copia sí la mueve
    raiz3, copia3 = copia_con_listado(False)
    corre(ESPEJO, "nuevo", copia3, NOTA)
    rc, j, out, antes, despues = cerrar(copia3, cambios_con(catorce()), "--sin-fechas")
    if rc != 0:
        p.append(f"cerrar.py sobre la copia con la nota declarada nueva salió con {rc}: {out.strip()[-300:]}")
    mira_archivado(copia3, j, out, antes, despues, 5, p, "Sobre la copia con la nota declarada nueva")
    mira_diez(despues, p, "Sobre la copia con la nota declarada nueva")


CASOS = [
    ("Catorce pasos: quedan diez y cinco van a la nota, sin preguntar (esencial)", esencial),
    ("Si la nota ya existe, lo nuevo va encima y lo de antes no se toca", nota_que_ya_existe),
    ("Con diez pasos o menos no se mueve nada ni se crea la nota", diez_o_menos),
    ("El aviso de la apertura dice que el cierre moverá el resto", aviso_de_la_apertura),
    ("Si la nota no se puede escribir, el cierre se escribe y los pasos se quedan", nota_imposible),
    ("Un paso de varias líneas se mueve entero", paso_largo_entero),
    ("El paso que nombra la nota no se mueve a la nota", puntero_no_se_mueve),
    ("Sobre una copia, la nota se prepara antes del cierre", en_la_copia),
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
