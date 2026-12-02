#!/usr/bin/env python3
"""P66 · Who else is working (escenarios de la pieza, del encargo de construcción de F12 de Juanjo Jiménez-Alfaro del
2 de diciembre, taller/encargo-construccion-F12-P66.md, y de la decisión shared-memory/plugin-memoria#2026-12-01-14).

Desde P55 la apertura (abrir.py --sin-fechas) y el cierre (cerrar.py --sin-fechas) corren sobre una copia cuyas fechas de
archivo son las de la copia: cerrar.py deja «ajenos» y «sin_nombrar» vacíos y REGISTROS solo da tamaños. P66 los devuelve
desde el listado de la carpeta (device_list_dir recursivo de la carpeta del proyecto, guardado como JSON, nombres
relativos a la carpeta del proyecto); lo que esta sesión devolvió se sabe por `espejo.py hecho`.

- S1 · The opening says who is writing now. Dado un listado donde sesiones.md tiene mtimeMs de hace 19 minutos, Cuando
  `abrir.py <copia> <area>/<proyecto> --sin-fechas --listado <archivo>`, Entonces REGISTROS da a sesiones.md su última
  escritura (fecha y hora en la zona de la organización) y «hace 19 minutos: si no fue esta cuenta, otra persona trabaja
  ahora en el proyecto».
- S2 · An old write is only dated. proyecto.md con mtimeMs de hace tres días: su fecha y hora, sin «hace … minutos».
- S3 (error) · Without a usable listing nothing is invented. Sin --listado, y con un listado «truncated»: solo tamaños,
  ninguna línea dice «hace … minutos» ni toma una hora de la copia.
- S4 · The close names what someone else changed. proyecto.md con mtimeMs después de --abierto y no devuelto: «ajenos»
  lo trae con su hora (ISO en minutos, zona de la organización) y «respuesta» dice que lo escribió otra persona, con HH:MM.
- S5 · What this session returned is not someone else's. decisiones.md devuelto (espejo.py hecho) y en el listado con
  mtimeMs del momento de la devolución y el tamaño de la copia: no está en «ajenos».
- S6 · Someone else writing after this session returned it is someone else's. Diez minutos después de la devolución, o
  con otro tamaño: está en «ajenos».
- S7 · A document this session returned and the entry does not name. taller/nota.md devuelto, cambiado después de T y
  fuera de «escribio»: en «sin_nombrar» (relativa al proyecto), no en «ajenos»; nombrado en «escribio», en ninguno.
- S8 · A document someone else changed is someone else's. taller/otra.md cambiado después de T y no devuelto: en
  «ajenos», no en «sin_nombrar».
- S9 · The check before the yes says it too. S7 con --comprobar: «sin_nombrar» desde el listado.
- S10 (error) · Without a listing the close guesses nothing. Sin --listado: «ajenos» vacío y sin «sin_nombrar».
- S11 · The skill says when. session/SKILL.md dice que REGISTROS sale del listado; session/cerrar.md dice que justo
  antes de cerrar.py se toma un device_list_dir recursivo del proyecto y se pasa como --listado, sin preguntar nada.

Uso, desde la raíz del repositorio: python3 -I pruebas/aceptacion/P66_quien_mas_trabaja.py (0 pasa, 1 falla, 2 no se montó).
"""
import atexit, datetime, json, pathlib, re, shutil, subprocess, sys, tempfile, time

sys.dont_write_bytecode = True
AQUI = pathlib.Path(__file__).resolve().parent
REPO = AQUI.parents[1]
PLUGIN = REPO / "plugins" / "memoria"
SKILLS = PLUGIN / "skills"
SESION = SKILLS / "session"
CERRAR, ABRIR, ESPEJO = SESION / "cerrar.py", SESION / "abrir.py", PLUGIN / "espejo.py"
PROYECTO = "ventas/campana"
ANA = "ana@muestra.mx"
CABECERA = "---\nestado: vigente\nactualizado: 2026-11-20\n---\n"
MIN = 60 * 1000
DIA = 24 * 60 * MIN


class Montaje(Exception):
    pass


def zona():
    try:
        from zoneinfo import ZoneInfo
        return ZoneInfo("America/Mexico_City")
    except Exception as ex:   # sin zoneinfo o sin tzdata no se puede calcular lo esperado
        raise Montaje(f"no se carga la zona America/Mexico_City: {ex}")


def local(ms):
    """La fecha y hora de un mtimeMs en la zona de la organización."""
    return datetime.datetime.fromtimestamp(ms / 1000, zona())


def raiz_nueva():
    """Una raíz de muestra, que es a la vez la copia del contenedor, con su <copia>.estado.json al lado."""
    for f in (CERRAR, ABRIR, ESPEJO):
        if not f.is_file():
            raise Montaje(f"no está {f}")
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="aceptacion-p66-"))
    atexit.register(shutil.rmtree, tmp, True)
    raiz = tmp / "Muestra"
    archivos = {
        "guia.md": CABECERA + "# Muestra\n\n## Qué es\nUna organización de muestra.\n\n## Áreas\n"
                   "| Área | Qué lleva | Responsable | Colabora | Quién lee |\n|---|---|---|---|---|\n"
                   "| ventas | Las ventas | Ana Pérez | — | todos |\n\n"
                   "## Quién responde por qué\n- Contexto común: Ana Pérez (ana@muestra.mx).\n\n"
                   "## Quién es quién\n- Ana Pérez · ana@muestra.mx\n",
        "metodo.md": "# Método de trabajo · versión 1.0.0\n",
        "ventas/area.md": CABECERA + "# Ventas\n\n## Proyectos\n- `campana/` — la campaña de fin de año\n",
        f"{PROYECTO}/proyecto.md": CABECERA + "# Campaña\n\n## Estatus\n2026-11-20 · **Empezada.**\n\n"
                                   "## Objetivo\nLanzar la campaña de fin de año.\n\n## Siguientes pasos\n- Escribir el plan.\n\n"
                                   "## Quién participa\nResponsable: Ana Pérez\n",
        f"{PROYECTO}/sesiones.md": CABECERA + "# Sesiones\n",
        f"{PROYECTO}/decisiones.md": CABECERA + "# Decisiones\n",
        f"{PROYECTO}/taller/nota.md": CABECERA + "# Nota\n\nUna nota de esta sesión.\n",
        f"{PROYECTO}/taller/otra.md": CABECERA + "# Otra\n\nUna nota de otra persona.\n",
    }
    for ruta, texto in archivos.items():
        (raiz / ruta).parent.mkdir(parents=True, exist_ok=True)
        (raiz / ruta).write_text(texto, encoding="utf-8")
    rc, out = corre(ESPEJO, "instantanea", raiz)
    if rc != 0:
        raise Montaje(f"espejo.py instantanea salió con {rc}: {out.strip()[-200:]}")
    return raiz


def corre(*args):
    r = subprocess.run([sys.executable, "-I", *map(str, args)], cwd=str(REPO), stdin=subprocess.DEVNULL,
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace")
    return r.returncode, r.stdout


def ultimo_json(out):
    try:
        j = json.loads(out.strip().splitlines()[-1])
        return j if isinstance(j, dict) else {}
    except (ValueError, IndexError):
        return {}


def devolvio(raiz, rel):
    """Lo que hace la sesión tras device_commit_files: espejo.py hecho. Devuelve el instante (ms) de la devolución."""
    rc, out = corre(ESPEJO, "hecho", raiz, f"{PROYECTO}/{rel}")
    if rc != 0:
        raise Montaje(f"espejo.py hecho salió con {rc}: {out.strip()[-200:]}")
    return time.time() * 1000


def listado(raiz, cambios=None, truncado=False):
    """El device_list_dir recursivo de la carpeta del proyecto, guardado en un archivo. Todo lleva una hora de hace dos
    horas (antes de --abierto) y el tamaño de la copia, salvo lo que diga «cambios»: {rel: {"mtimeMs": …, "size": …}}."""
    base = raiz / PROYECTO
    viejo = time.time() * 1000 - 2 * 60 * MIN
    entradas = []
    for f in sorted(base.rglob("*")):
        rel = f.relative_to(base).as_posix()
        e = {"name": rel, "type": "dir" if f.is_dir() else "file"}
        if f.is_file():
            e.update(size=f.stat().st_size, mtimeMs=int(viejo))
            e.update((cambios or {}).get(rel, {}))
            e["mtimeMs"] = int(e["mtimeMs"])
        if "/" in rel:
            e["depth"] = rel.count("/")
        entradas.append(e)
    d = {"entries": entradas}
    if truncado:
        d["truncated"] = True
    archivo = raiz.parent / f"listado-{len(list(raiz.parent.glob('listado-*.json')))}.json"
    archivo.write_text(json.dumps(d), encoding="utf-8")
    return archivo


def abierto():
    """--abierto: la línea «ahora» de una apertura de hace 30 minutos, en la zona de la organización."""
    t = datetime.datetime.now(zona()).replace(microsecond=0) - datetime.timedelta(minutes=30)
    return t.isoformat(), t.timestamp() * 1000


def cambios_json(raiz, escribio=None):
    hoy = datetime.datetime.now(zona()).strftime("%Y-%m-%d")
    c = {"sesion": f"## {hoy}\nTema: el plan.\nAvances: escrito.\nSesión de: Ana Pérez · plugin 2.0.0"}
    if escribio:
        c["escribio"] = escribio
    f = raiz.parent / f"cambios-{len(list(raiz.parent.glob('cambios-*.json')))}.json"
    f.write_text(json.dumps(c, ensure_ascii=False), encoding="utf-8")
    return f


def cerrar(raiz, t, lista=None, escribio=None, comprobar=False):
    args = [CERRAR, raiz, PROYECTO, cambios_json(raiz, escribio), "--cuenta", ANA, "--cualquier-fecha", "--sin-fechas",
            "--abierto", t]
    if lista is not None:
        args += ["--listado", lista]
    if comprobar:
        args.append("--comprobar")
    rc, out = corre(*args)
    return rc, out, ultimo_json(out)


def registros(raiz, lista=None):
    args = [ABRIR, raiz, PROYECTO, "--cuenta", ANA, "--sin-fechas"]
    if lista is not None:
        args += ["--listado", lista]
    rc, out = corre(*args)
    m = re.search(r"^=== REGISTROS.*?(?=^=== |\Z)", out, re.M | re.S)
    return rc, out, (m.group(0) if m else "")


def linea(seccion, nombre):
    """Las líneas de REGISTROS que nombran ese archivo (sin la de «ahora»)."""
    return " ".join(l for l in seccion.splitlines() if re.search(r"(^|[\s/`])" + re.escape(nombre), l))


def en(lista, texto):
    """Si algún elemento de «ajenos» o «sin_nombrar» (cadena u objeto) contiene ese texto."""
    return [x for x in (lista or []) if texto in (x if isinstance(x, str) else json.dumps(x, ensure_ascii=False))]


def es_rel(lista, rel):
    """Si «sin_nombrar» trae esa ruta tal cual, relativa al proyecto (como cadena o como valor de un objeto)."""
    for x in lista or []:
        if x == rel or (isinstance(x, dict) and rel in x.values()):
            return True
    return False


# ---- la apertura ----

def quien_escribe_ahora(p):
    raiz = raiz_nueva()
    ms = time.time() * 1000 - 19 * MIN - 20 * 1000
    rc, out, reg = registros(raiz, listado(raiz, {"sesiones.md": {"mtimeMs": ms}, "proyecto.md": {"mtimeMs": time.time() * 1000 - 3 * DIA}}))
    if rc != 0 or not reg:
        p.append(f"abrir.py salió con {rc} o sin REGISTROS: {out.strip()[-300:]}")
        return
    l, t = linea(reg, "sesiones.md"), local(ms)
    if t.strftime("%Y-%m-%d") not in l or t.strftime("%H:%M") not in l:
        p.append(f"REGISTROS no da a sesiones.md su última escritura {t.strftime('%Y-%m-%d %H:%M')} (zona de la organización): «{l[:200]}»")
    if not re.search(r"hace 19 minutos.{0,10}si no fue esta cuenta, otra persona trabaja ahora en el proyecto", reg, re.S):
        p.append(f"REGISTROS no dice «hace 19 minutos: si no fue esta cuenta, otra persona trabaja ahora en el proyecto»: «{reg.strip()[-300:]}»")


def vieja_solo_fecha(p):
    raiz = raiz_nueva()
    ahora = time.time() * 1000
    ms = ahora - 3 * DIA
    rc, out, reg = registros(raiz, listado(raiz, {"proyecto.md": {"mtimeMs": ms}, "sesiones.md": {"mtimeMs": ahora - 2 * DIA},
                                                  "decisiones.md": {"mtimeMs": ahora - 2 * DIA}}))
    if rc != 0 or not reg:
        p.append(f"abrir.py salió con {rc} o sin REGISTROS: {out.strip()[-300:]}")
        return
    l, t = linea(reg, "proyecto.md"), local(ms)
    if t.strftime("%Y-%m-%d") not in l or t.strftime("%H:%M") not in l:
        p.append(f"REGISTROS no da a proyecto.md su fecha y hora {t.strftime('%Y-%m-%d %H:%M')}: «{l[:200]}»")
    if re.search(r"hace \d+ minutos?", reg):
        p.append("con escrituras de hace días, REGISTROS dice «hace … minutos»")


def sin_listado_util(p):
    hoy = datetime.datetime.now(zona()).strftime("%Y-%m-%d")
    for caso in ("sin --listado", "con un listado truncado"):
        raiz = raiz_nueva()
        lista = None
        if caso != "sin --listado":
            ahora = time.time() * 1000
            lista = listado(raiz, {"sesiones.md": {"mtimeMs": ahora - 19 * MIN}, "proyecto.md": {"mtimeMs": ahora - 3 * DIA}}, truncado=True)
        rc, out, reg = registros(raiz, lista)
        if rc != 0 or not reg:
            p.append(f"{caso}: abrir.py salió con {rc} o sin REGISTROS: {out.strip()[-300:]}")
            continue
        if re.search(r"hace \d+ minutos?", reg):
            p.append(f"{caso}: REGISTROS dice «hace … minutos»")
        for nombre in ("proyecto.md", "sesiones.md", "decisiones.md"):
            l = linea(reg, nombre)
            if not re.search(r"\d+(\.\d+)? ?(bytes|B|KB|kB)\b", l):
                p.append(f"{caso}: REGISTROS no da el tamaño de {nombre}: «{l[:200]}»")
            if re.search(r"\b\d{1,2}:\d{2}\b", l) or hoy in l:
                p.append(f"{caso}: REGISTROS da a {nombre} una hora que no viene del listado (la de la copia): «{l[:200]}»")


# ---- el cierre ----

def nombra_lo_ajeno(p):
    raiz = raiz_nueva()
    t, _ = abierto()
    ms = time.time() * 1000 - 5 * MIN
    rc, out, j = cerrar(raiz, t, listado(raiz, {"proyecto.md": {"mtimeMs": ms}}))
    if rc != 0:
        p.append(f"cerrar.py salió con {rc}: {out.strip()[-300:]}")
        return
    h = local(ms)
    iso, hhmm = h.strftime("%Y-%m-%dT%H:%M"), h.strftime("%H:%M")
    a = en(j.get("ajenos"), f"{PROYECTO}/proyecto.md")
    if not a:
        p.append(f"«ajenos» no trae {PROYECTO}/proyecto.md: {j.get('ajenos')}")
    elif not re.search(re.escape(iso) + r"(?!:\d)", json.dumps(a, ensure_ascii=False)):
        p.append(f"«ajenos» no da a proyecto.md su hora {iso} (ISO en minutos, zona de la organización): {a}")
    resp = " ".join(map(str, j.get("respuesta") or []))
    if not re.search(r"proyecto\.md.{0,300}" + re.escape(hhmm) + r"|" + re.escape(hhmm) + r".{0,300}proyecto\.md", resp, re.S) \
            or not re.search(r"otra persona|alguien m[aá]s|otra cuenta|someone else", resp, re.I):
        p.append(f"la «respuesta» no dice en llano que otra persona escribió proyecto.md a las {hhmm}")


def lo_devuelto_no_es_ajeno(p):
    raiz = raiz_nueva()
    t, _ = abierto()
    vuelta = devolvio(raiz, "decisiones.md")
    tam = (raiz / PROYECTO / "decisiones.md").stat().st_size
    rc, out, j = cerrar(raiz, t, listado(raiz, {"decisiones.md": {"mtimeMs": vuelta - 2000, "size": tam},
                                                "proyecto.md": {"mtimeMs": time.time() * 1000 - 5 * MIN}}))
    if rc != 0:
        p.append(f"cerrar.py salió con {rc}: {out.strip()[-300:]}")
        return
    if not en(j.get("ajenos"), f"{PROYECTO}/proyecto.md"):
        p.append(f"«ajenos» no trae lo que sí cambió otra persona (proyecto.md), así que no se puede juzgar: {j.get('ajenos')}")
    if en(j.get("ajenos"), "decisiones.md"):
        p.append(f"«ajenos» trae decisiones.md, que devolvió esta sesión: {j.get('ajenos')}")


def lo_escrito_despues_es_ajeno(p):
    for caso in ("diez minutos después de la devolución", "con otro tamaño"):
        raiz = raiz_nueva()
        t, _ = abierto()
        vuelta = devolvio(raiz, "decisiones.md")
        tam = (raiz / PROYECTO / "decisiones.md").stat().st_size
        cambio = ({"mtimeMs": vuelta + 10 * MIN, "size": tam} if caso.startswith("diez")
                  else {"mtimeMs": vuelta - 2000, "size": tam + 37})
        rc, out, j = cerrar(raiz, t, listado(raiz, {"decisiones.md": cambio}))
        if rc != 0:
            p.append(f"{caso}: cerrar.py salió con {rc}: {out.strip()[-300:]}")
            continue
        if not en(j.get("ajenos"), f"{PROYECTO}/decisiones.md"):
            p.append(f"{caso}: «ajenos» no trae decisiones.md: {j.get('ajenos')}")


def devuelto_sin_nombrar(raiz, comprobar=False, escribio=None):
    t, _ = abierto()
    vuelta = devolvio(raiz, "taller/nota.md")
    tam = (raiz / PROYECTO / "taller" / "nota.md").stat().st_size
    return cerrar(raiz, t, listado(raiz, {"taller/nota.md": {"mtimeMs": vuelta - 2000, "size": tam}}),
                  escribio=escribio, comprobar=comprobar)


def sin_nombrar(p):
    rc, out, j = devuelto_sin_nombrar(raiz_nueva())
    if rc != 0:
        p.append(f"cerrar.py salió con {rc}: {out.strip()[-300:]}")
    else:
        if not es_rel(j.get("sin_nombrar"), "taller/nota.md"):
            p.append(f"«sin_nombrar» no trae taller/nota.md (relativa al proyecto): {j.get('sin_nombrar')}")
        if en(j.get("ajenos"), "nota.md"):
            p.append(f"«ajenos» trae taller/nota.md, que devolvió esta sesión: {j.get('ajenos')}")
    rc, out, j = devuelto_sin_nombrar(raiz_nueva(), escribio=["taller/nota.md"])
    if rc != 0:
        p.append(f"nombrada en «escribio»: cerrar.py salió con {rc}: {out.strip()[-300:]}")
    elif en(j.get("sin_nombrar"), "nota.md") or en(j.get("ajenos"), "nota.md"):
        p.append(f"nombrada en «escribio», taller/nota.md sigue en «sin_nombrar» o en «ajenos»: {j.get('sin_nombrar')} · {j.get('ajenos')}")


def lo_de_otro_es_ajeno(p):
    raiz = raiz_nueva()
    t, _ = abierto()
    rc, out, j = cerrar(raiz, t, listado(raiz, {"taller/otra.md": {"mtimeMs": time.time() * 1000 - 5 * MIN}}))
    if rc != 0:
        p.append(f"cerrar.py salió con {rc}: {out.strip()[-300:]}")
        return
    if not en(j.get("ajenos"), f"{PROYECTO}/taller/otra.md"):
        p.append(f"«ajenos» no trae {PROYECTO}/taller/otra.md: {j.get('ajenos')}")
    if en(j.get("sin_nombrar"), "otra.md"):
        p.append(f"«sin_nombrar» trae taller/otra.md, que no devolvió esta sesión: {j.get('sin_nombrar')}")


def comprobar_tambien(p):
    rc, out, j = devuelto_sin_nombrar(raiz_nueva(), comprobar=True)
    if rc != 0 or not j.get("comprobado"):
        p.append(f"cerrar.py --comprobar salió con {rc}: {out.strip()[-300:]}")
        return
    if not es_rel(j.get("sin_nombrar"), "taller/nota.md"):
        p.append(f"--comprobar no trae taller/nota.md en «sin_nombrar»: {j.get('sin_nombrar')}")


def sin_listado_no_adivina(p):
    raiz = raiz_nueva()
    t, _ = abierto()
    devolvio(raiz, "taller/nota.md")
    for rel in ("proyecto.md", "taller/otra.md", "taller/nota.md"):   # la copia dice que todo cambió después de T
        (raiz / PROYECTO / rel).touch()
    rc, out, j = cerrar(raiz, t)
    if rc != 0:
        p.append(f"cerrar.py salió con {rc}: {out.strip()[-300:]}")
        return
    if j.get("ajenos"):
        p.append(f"sin listado, «ajenos» no va vacío: {j.get('ajenos')}")
    if j.get("sin_nombrar"):
        p.append(f"sin listado, el cierre trae «sin_nombrar»: {j.get('sin_nombrar')}")


# ---- la skill ----

def leer(ruta):
    try:
        return (SKILLS / ruta).read_text(encoding="utf-8")
    except OSError as ex:
        raise Montaje(f"no se lee {ruta}: {ex}")


def skill_dice_cuando(p):
    skill, cerrar_md = leer("session/SKILL.md"), leer("session/cerrar.md")
    if not re.search(r"REGISTROS.{0,300}(listado|listing|device_list_dir)|(listado|listing|device_list_dir).{0,300}REGISTROS", skill, re.S | re.I):
        p.append("session/SKILL.md no dice que REGISTROS de la apertura sale del listado")
    ventanas = [cerrar_md[max(0, m.start() - 600): m.end() + 600] for m in re.finditer(r"--listado", cerrar_md)]
    ok = [v for v in ventanas
          if "device_list_dir" in v and re.search(r"recursiv", v, re.I) and "cerrar.py" in v
          and re.search(r"\b(before|antes)\b", v, re.I)]
    if not ok:
        p.append("session/cerrar.md no dice que justo antes de cerrar.py se toma un device_list_dir recursivo del proyecto y se pasa como --listado")
    elif not any(re.search(r"without asking|sin preguntar|asks? (the person )?nothing|no (le )?pregunta|nada a la persona|"
                           r"do(es)? not ask|don't ask|never ask|no se pregunta", v, re.I) for v in ok):
        p.append("session/cerrar.md no dice que ese listado se toma sin preguntar nada a la persona")


CASOS = [
    ("La apertura dice quién escribe ahora", quien_escribe_ahora),
    ("Una escritura vieja solo lleva su fecha", vieja_solo_fecha),
    ("Sin un listado útil, la apertura no inventa horas", sin_listado_util),
    ("El cierre nombra lo que cambió otra persona", nombra_lo_ajeno),
    ("Lo que esta sesión devolvió no es ajeno", lo_devuelto_no_es_ajeno),
    ("Lo que otro escribe después de la devolución es ajeno", lo_escrito_despues_es_ajeno),
    ("Lo devuelto que la entrada no nombra va en sin_nombrar", sin_nombrar),
    ("Lo que cambió otra persona es ajeno, no sin_nombrar", lo_de_otro_es_ajeno),
    ("La comprobación antes del sí también lo dice", comprobar_tambien),
    ("Sin listado, el cierre no adivina", sin_listado_no_adivina),
    ("La skill dice cuándo se toma el listado", skill_dice_cuando),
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
