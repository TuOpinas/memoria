#!/usr/bin/env python3
"""P77 · La invitación a registrarse (decisión decisionbits-product/plugin#2026-12-03-3; escenarios 1, 4 y 5 aprobados por
Juanjo Jiménez-Alfaro el 2026-12-03, y 2, 3 y 6 el 2026-12-04).

Quien responde por el contexto común ve, una sola vez, una invitación de dos líneas a registrarse en
https://decisionbits.com/register: al montar la raíz (skill new) o en su primera apertura con 2.0.0. El cierre de esa
sesión lo apunta en guia.md («Invitación a registrarse: AAAA-MM-DD», bajo «Versión mínima del plugin») y ya no vuelve.
«Ya salió en esta conversación» va en un marcador de la carpeta temporal del sistema, por raíz, como el contador de P78:
cada «conversación» de estas pruebas es una carpeta temporal (TMPDIR) propia.

- S1 (esencial) · A new root invites once. La plantilla de guia.md de skills/new/SKILL.md lleva, bajo «## Versión mínima
  del plugin», «Invitación a registrarse: AAAA-MM-DD»; «Qué respondo al terminar» lleva la invitación, para quien responde
  por el contexto, con el enlace, en dos líneas como mucho y con el mismo texto que la apertura. Nada sale del
  contenedor: skills/new/ no tiene scripts, y una apertura que invita no pide más que las dos descargas de P78.
- S2 (esencial) · The responsible's first opening with 2.0.0 invites once. La mínima y la completa de Ana (contexto común),
  cada una en su conversación, llevan en RESPUESTA un paso con la invitación; en la misma conversación, solo la primera.
- S3 · Another account does not see it. Beto (colabora en ventas) no la ve, y su cierre no escribe nada de ella.
- S4 · It never suggests migrating. La invitación nombra arreglos de seguridad, versiones nuevas y la versión alojada, sin
  precios ni «pásate»; ningún texto del plugin junta la versión alojada con pasarse a ella.
- S5 · Nothing else changes. Una apertura sin invitación imprime lo mismo que la de una raíz gemela que sí la lleva, menos ese
  paso, con el mismo código y las mismas dos peticiones del contador; open.py no importa nada nuevo y corre con 3.9.
- S6 (esencial) · The root remembers it. El cierre de la sesión que la enseñó escribe la línea con la fecha de hoy en la zona
  de la organización; la siguiente apertura no la enseña; sin cierre, vuelve; solo la cuenta del contexto la escribe.

Uso, desde la raíz del repositorio: python3 -I tests/acceptance/P77_invitation_to_register.py (0 pasa, 1 falla, 2 no
se montó).
"""
import ast, atexit, datetime, http.server, json, os, pathlib, re, shutil, subprocess, sys, tempfile, threading
import unicodedata

sys.dont_write_bytecode = True
AQUI = pathlib.Path(__file__).resolve().parent
REPO = AQUI.parents[1]
PLUGIN = REPO / "plugins" / "decisionbits-local"
SESION = PLUGIN / "skills" / "session"
NEW = PLUGIN / "skills" / "new"
ABRIR, CERRAR, ESPEJO = SESION / "open.py", SESION / "close.py", PLUGIN / "mirror.py"
ORG = "Prueba"
TITULO = f"{ORG} · esta carpeta"
ANA, BETO, CARLA = "ana@muestra.mx", "beto@muestra.mx", "carla@fuera.mx"
PROYECTO = "ventas/campana"
CABECERA = "---\nestado: vigente\nactualizado: 2026-11-20\n---\n"
URL = "https://decisionbits.com/register"
LINEA = re.compile(r"^\s*(?:[-*]\s+)?(?:\*\*)?invitaci[oó]n a registrarse:(?:\*\*)?\s*(.*)$", re.I | re.M)
TERMINOS = ("arreglos de seguridad", "versiones nuevas", "versión alojada")


class Montaje(Exception):
    pass


# ---- el GitHub de mentira (el de P78, solo con 200) ----

class Servidor:
    def __init__(self):
        self.peticiones = []
        yo = self

        class H(http.server.BaseHTTPRequestHandler):
            def do_GET(self):
                yo.peticiones.append(self.path)
                self.send_response(200)
                self.send_header("Content-Length", "1")
                self.end_headers()
                self.wfile.write(b"x")

            def log_message(self, *a):
                pass

        self.http = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H)
        threading.Thread(target=self.http.serve_forever, daemon=True).start()

    @property
    def url(self):
        return f"http://127.0.0.1:{self.http.server_address[1]}/releases/download/uso/"

    def nombres(self):
        return sorted(p.rsplit("/", 1)[-1] for p in self.peticiones)

    def cierra(self):
        self.http.shutdown()
        self.http.server_close()


# ---- la raíz ----

def raiz_nueva(minima="1.0.0", extra="", zona=None, metodo="1.0.0"):
    """Ana responde por el contexto común y por ventas; Beto colabora en ventas. `extra` va en la sección «Versión mínima
    del plugin», después de su versión (otra línea como «Contador de uso: no» o una invitación ya apuntada)."""
    for f in (ABRIR, CERRAR, ESPEJO):
        if not f.is_file():
            raise Montaje(f"no está {f}")
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="aceptacion-p77-"))
    atexit.register(shutil.rmtree, tmp, True)
    raiz = tmp / "Prueba"
    guia = (CABECERA + f"# {TITULO}\n\n## Qué es\nUna organización de prueba.\n\n## Áreas\n"
            "| Área | Qué lleva | Responsable | Colabora | Quién lee |\n|---|---|---|---|---|\n"
            "| ventas | Las ventas | Ana Pérez | Beto Ruiz | todos |\n\n"
            "## Quién responde por qué\n- Contexto común: Ana Pérez (ana@muestra.mx).\n"
            + (f"Zona horaria: {zona}\n" if zona else "") +
            "\n## Quién es quién\n- Ana Pérez · ana@muestra.mx\n- Beto Ruiz · beto@muestra.mx\n\n"
            f"## Versión mínima del plugin\n{minima}\n{extra}")
    archivos = {
        "guia.md": guia,
        "metodo.md": f"# Método de trabajo · versión {metodo}\n",
        "ventas/area.md": CABECERA + "# Ventas\n\n## Proyectos\n- `campana/` — la campaña de fin de año\n",
        f"{PROYECTO}/proyecto.md": CABECERA + "# Campaña\n\n## Estatus\n2026-11-20 · **Empezada.**\n\n"
                                   "## Objetivo\nLanzar la campaña de fin de año.\n\n## Siguientes pasos\n- Escribir el plan.\n\n"
                                   "## Quién participa\nResponsable: Ana Pérez\n",
        f"{PROYECTO}/sesiones.md": CABECERA + "# Sesiones\n",
        f"{PROYECTO}/decisiones.md": CABECERA + "# Decisiones\n",
    }
    for ruta, texto in archivos.items():
        (raiz / ruta).parent.mkdir(parents=True, exist_ok=True)
        (raiz / ruta).write_text(texto, encoding="utf-8")
    rc, out = corre([ESPEJO, "instantanea", raiz], entorno(raiz, "montaje"))
    if rc != 0:
        raise Montaje(f"mirror.py instantanea salió con {rc}: {out.strip()[-200:]}")
    return raiz


def entorno(raiz, conversacion, url="no"):
    """Cada conversación, su carpeta temporal (donde van el marcador de la invitación y el del contador); sin señales de
    superficie, y el contador apagado salvo que se dé la URL del GitHub de mentira."""
    e = {k: v for k, v in os.environ.items()
         if k not in ("CLAUDE_CODE_REMOTE_ENVIRONMENT_TYPE", "DECISIONBITS_USO_URL", "CI", "GITHUB_ACTIONS")}
    e["PATH"] = ":".join(p for p in e.get("PATH", "/usr/bin:/bin").split(":") if not p.startswith("/opt/cowork"))
    t = raiz.parent / f"temporal-{conversacion}"
    t.mkdir(exist_ok=True)
    e.update(TMPDIR=str(t), TEMP=str(t), TMP=str(t), DECISIONBITS_USO_URL=url)
    return e


def corre(args, env, py=None):
    r = subprocess.run([py or sys.executable, "-I", *map(str, args)], cwd=str(REPO), stdin=subprocess.DEVNULL, env=env,
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace", timeout=120)
    return r.returncode, r.stdout


def abrir(raiz, env, cuenta=ANA, minima=False, py=None):
    return corre([ABRIR, raiz] + (["--minima"] if minima else [PROYECTO]) + ["--cuenta", cuenta, "--sin-fechas"], env, py)


def cerrar(raiz, env, cuenta=ANA, sesion=True, comprobar=False):
    hoy = datetime.date.today().isoformat()
    nombre = "Ana Pérez" if cuenta == ANA else "Beto Ruiz"
    cambios = ({"sesion": f"## {hoy}\nTema: el plan.\nAvances: escrito.\nSesión de: {nombre} con Decisionbits Local 2.0.0"}
               if sesion else
               {"decisiones": [f"## {hoy} · Usar el plan\nDecidió: usar el plan.\nPor qué: sirve.\nDescartado: nada."]})
    f = raiz.parent / "cambios.json"
    f.write_text(json.dumps(cambios, ensure_ascii=False), encoding="utf-8")
    rc, out = corre([CERRAR, raiz, PROYECTO, f, "--cuenta", cuenta, "--cualquier-fecha", "--sin-fechas"]
                    + (["--comprobar"] if comprobar else []), env)
    try:
        js = json.loads(out)
    except ValueError:
        js = {}
    return rc, out, js


def guia(raiz):
    return (raiz / "guia.md").read_text(encoding="utf-8")


def hoy_en(zona):
    from zoneinfo import ZoneInfo
    return datetime.datetime.now(ZoneInfo(zona)).date().isoformat()


# ---- lo que se lee de la salida ----

def seccion(out, nombre):
    m = re.search(r"^=== " + re.escape(nombre) + r".*?(?=^=== |\Z)", out, re.M | re.S)
    return m.group(0) if m else ""


def pasos_que_invitan(out):
    return [l for l in seccion(out, "RESPUESTA").splitlines() if re.match(r"^\d+\. ", l) and "decisionbits.com/register" in l]


def menciones(out):
    """Las líneas que hablan de registrarse, fuera de lo que la apertura copia de guia.md (=== GUIA) y del encabezado
    «=== REGISTROS», que es otra cosa."""
    sin_guia = out.replace(seccion(out, "GUIA"), "")
    return [l for l in sin_guia.splitlines() if not l.startswith("=== REGISTROS")
            and ("decisionbits.com/register" in l or re.search(r"registr|invitaci[oó]n", l, re.I))]


def entrecomillados(texto):
    """Los textos entre «» del nivel de fuera (dentro puede haber otros «»)."""
    fuera, nivel, actual = [], 0, ""
    for c in texto:
        if c == "«":
            if nivel:
                actual += c
            nivel += 1
        elif c == "»" and nivel:
            nivel -= 1
            if nivel:
                actual += c
            else:
                fuera.append(actual)
                actual = ""
        elif nivel:
            actual += c
    return fuera


def invitacion_en(texto):
    return [t for t in entrecomillados(texto) if "decisionbits.com/register" in t]


def cabe(t):
    return t.count("\n") <= 1 and len(t) <= 300


def mira_paso(out, p, que):
    """El paso de la invitación tal como lo pide la entrada: uno, con el enlace, «Invitación», después de responder, una
    sola vez, y el texto entre «» con el enlace, en dos líneas. Devuelve el texto de la invitación (o None)."""
    pasos = pasos_que_invitan(out)
    if len(pasos) != 1:
        p.append(f"{que}: RESPUESTA lleva {len(pasos)} pasos con {URL} (se esperaba uno)")
        return None
    paso = pasos[0]
    for falta, ok in (("«Invitación»", re.search(r"invitaci[oó]n", paso, re.I)), (URL, URL in paso),
                      ("«después de responder»", "después de responder" in paso), ("«una sola vez»", "una sola vez" in paso)):
        if not ok:
            p.append(f"{que}: el paso de la invitación no dice {falta}: «{paso[:200]}»")
    textos = invitacion_en(paso)
    if len(textos) != 1:
        p.append(f"{que}: el paso no lleva entre «» un solo texto con el enlace ({len(textos)})")
        return None
    if not cabe(textos[0]):
        p.append(f"{que}: la invitación no cabe en dos líneas ({len(textos[0])} caracteres, {textos[0].count(chr(10)) + 1} líneas)")
    return textos[0]


def no_menciona(out, p, que):
    m = menciones(out)
    if m:
        p.append(f"{que}: la apertura habla de registrarse: «{m[0][:160]}»")


# ---- lo que se lee de skills/new/SKILL.md ----

def skill_new():
    f = NEW / "SKILL.md"
    if not f.is_file():
        raise Montaje(f"no está {f}")
    return f.read_text(encoding="utf-8")


def plantilla_guia(texto):
    m = re.search(r"\*\*1\. `guia\.md`\.\*\*.*?```markdown\n(.*?)\n```", texto, re.S)
    return m.group(1) if m else None


def al_terminar_raiz(texto):
    """«Qué respondo al terminar» del nivel 1 (la raíz): la primera, hasta la raya que abre el nivel 2."""
    m = re.search(r"^## Qué respondo al terminar\n(.*?)(?=^---\s*$|^# Nivel 2)", texto, re.M | re.S)
    return m.group(1) if m else None


def bloque(texto, encabezado):
    m = re.search(r"^## " + re.escape(encabezado) + r"[ \t]*\n(.*?)(?=^## |\Z)", texto, re.M | re.S)
    return m.group(1) if m else None


# ---- los escenarios ----

def raiz_nueva_invita(p):
    texto = skill_new()
    plantilla = plantilla_guia(texto)
    if plantilla is None:
        raise Montaje("skills/new/SKILL.md no tiene la plantilla de guia.md (el bloque ```markdown de «**1. `guia.md`.**»)")
    vmin = bloque(plantilla, "Versión mínima del plugin")
    if vmin is None:
        p.append("la plantilla de guia.md no tiene la sección «## Versión mínima del plugin»")
    elif not re.search(r"^Invitación a registrarse: AAAA-MM-DD\s*$", vmin, re.M):
        p.append("la sección «Versión mínima del plugin» de la plantilla no lleva «Invitación a registrarse: AAAA-MM-DD»")
    respuesta = al_terminar_raiz(texto)
    if respuesta is None:
        raise Montaje("skills/new/SKILL.md no tiene «## Qué respondo al terminar» del nivel 1")
    textos = invitacion_en(respuesta)
    de_skill = None
    if len(textos) != 1:
        p.append(f"«Qué respondo al terminar» no lleva entre «» una invitación con {URL} ({len(textos)})")
    else:
        de_skill = textos[0]
        if not cabe(de_skill):
            p.append(f"la invitación de new no cabe en dos líneas ({len(de_skill)} caracteres)")
        parrafo = next((x for x in respuesta.split("\n\n") if de_skill in x), "")
        if not re.search(r"contexto", parrafo, re.I):
            p.append("el párrafo de la invitación en new no dice que va a quien responde por el contexto")
    # la apertura que invita: el mismo texto, y no pide más que las dos descargas del contador (P78)
    raiz = raiz_nueva()
    s = Servidor()
    try:
        rc, out = abrir(raiz, entorno(raiz, "1", s.url), minima=True)
    finally:
        s.cierra()
    if rc != 0:
        p.append(f"la apertura mínima salió con {rc}: {out.strip()[-200:]}")
    de_apertura = mira_paso(out, p, "la apertura de Ana")
    if de_apertura is None:
        p.append("la apertura no invita, así que no se pudo comparar su texto con el de new ni contar lo que sale")
    else:
        if len(s.peticiones) != 2 or not all(re.fullmatch(r"[rv]-.*\.txt", n) for n in s.nombres()):
            p.append(f"una apertura que invita hace otras peticiones que las dos del contador: {s.nombres()}")
        if de_skill is not None:
            a = " ".join(de_apertura.replace(ORG, "[Organización]").split())
            b = " ".join(de_skill.split())
            if a != b:
                p.append(f"la invitación de new no es la de la apertura: «{b}» frente a «{a}»")
    scripts = sorted(str(f.relative_to(NEW)) for f in NEW.rglob("*") if f.suffix in (".py", ".sh", ".js"))
    if scripts:
        p.append(f"skills/new/ tiene scripts (algo podría salir del contenedor al montar): {scripts}")


def primera_apertura_invita(p):
    for que, metodo, minima in (("la mínima", "1.0.0", True), ("la completa", "1.0.0", False),
                                ("la mínima con metodo.md ya en 2.0.0", "2.0.0", True)):
        raiz = raiz_nueva(metodo=metodo)
        rc, out = abrir(raiz, entorno(raiz, "1"), minima=minima)
        if rc != 0 or "ESCRITURA: abierta" not in out:
            p.append(f"{que}: la apertura salió con {rc} o sin «ESCRITURA: abierta»: {out.strip()[-200:]}")
        mira_paso(out, p, que)
    # una sola vez por conversación: la mínima invita y la completa de la misma conversación ya no
    raiz = raiz_nueva()
    env = entorno(raiz, "1")
    _, out1 = abrir(raiz, env, minima=True)
    _, out2 = abrir(raiz, env)
    if len(pasos_que_invitan(out1)) != 1:
        p.append("misma conversación: la mínima no invita")
    if pasos_que_invitan(out2) or menciones(out2):
        p.append("misma conversación: la completa vuelve a invitar después de la mínima")


def otra_cuenta(p):
    raiz = raiz_nueva()
    antes = guia(raiz)
    # control: en esta raíz la invitación sí toca (Ana la ve); si no, que Beto no la vea no prueba nada
    _, ctl = abrir(raiz, entorno(raiz, "ana"), minima=True)
    if len(pasos_que_invitan(ctl)) != 1:
        p.append("control: en esta raíz Ana no ve la invitación, así que lo de Beto no prueba nada")
    rc1, out1 = abrir(raiz, entorno(raiz, "beto-1"), cuenta=BETO, minima=True)
    env = entorno(raiz, "beto-2")
    rc2, out2 = abrir(raiz, env, cuenta=BETO)
    if rc1 != 0 or rc2 != 0 or "=== PROYECTO" not in out2:
        p.append(f"las aperturas de Beto salieron con {rc1}/{rc2}: {out2.strip()[-200:]}")
    no_menciona(out1, p, "la mínima de Beto")
    no_menciona(out2, p, "la completa de Beto")
    rc, out, js = cerrar(raiz, env, cuenta=BETO)
    if rc != 0 or f"{PROYECTO}/sesiones.md" not in js.get("escritos", []):
        p.append(f"el cierre de Beto no escribió su sesión (salió con {rc}): {out.strip()[-300:]}")
    if "guia.md" in js.get("escritos", []) or guia(raiz) != antes:
        p.append("el cierre de Beto tocó guia.md")
    # añadidos: una cuenta que no está en la raíz, y Ana en una raíz de solo lectura
    rc3, out3 = abrir(raiz, entorno(raiz, "carla"), cuenta=CARLA, minima=True)
    no_menciona(out3, p, "la mínima de una cuenta que no está en «Quién es quién»")
    ro = raiz_nueva(minima="99.0.0")
    rc4, out4 = abrir(ro, entorno(ro, "1"), minima=True)
    if "ESCRITURA: abierta" in out4:
        p.append("la raíz con «Versión mínima del plugin» 99.0.0 sale con escritura abierta: el caso no prueba nada")
    no_menciona(out4, p, "Ana en una raíz de solo lectura")


def _norm(t):
    return unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode().lower()


PRECIO = re.compile(r"\$\s?\d|\d\s?\$|\bmxn\b|\busd\b|precio|\bprice|gratis|\bfree\b")
MUDARSE = re.compile(r"pasate|cambiate|migra|move to|switch|upgrade")
ALOJADA = re.compile(r"version alojada|hosted")
A_ELLA = re.compile(r"pasate|migra a|move to|switch to|upgrade to|cambiate")


def nunca_migrar(p):
    raiz = raiz_nueva()
    _, out = abrir(raiz, entorno(raiz, "1"), minima=True)
    pasos = pasos_que_invitan(out)
    de_apertura = invitacion_en(pasos[0]) if len(pasos) == 1 else []
    respuesta = al_terminar_raiz(skill_new()) or ""
    de_skill = invitacion_en(respuesta)
    if not de_apertura:
        p.append("la apertura no trae la invitación: no hay texto que mirar")
    if not de_skill:
        p.append("«Qué respondo al terminar» de new no trae la invitación: no hay texto que mirar")
    for que, textos in (("la de la apertura", de_apertura), ("la de new", de_skill)):
        for t in textos:
            for termino in TERMINOS:
                if termino not in t.lower():
                    p.append(f"{que} no nombra «{termino}»: «{t}»")
            n = _norm(t)
            if PRECIO.search(n):
                p.append(f"{que} habla de precio: «{PRECIO.search(n).group(0)}» en «{t}»")
            if MUDARSE.search(n):
                p.append(f"{que} invita a cambiarse: «{MUDARSE.search(n).group(0)}» en «{t}»")
    for f in sorted(PLUGIN.rglob("*")):
        if not f.is_file() or f.suffix not in (".md", ".py", ".html", ".sh", ".json"):
            continue
        try:
            texto = _norm(f.read_text(encoding="utf-8"))
        except (UnicodeDecodeError, OSError):
            continue
        for frase in re.split(r"(?<=[.!?])\s+|\n\s*\n", texto):
            if ALOJADA.search(frase) and A_ELLA.search(frase):
                p.append(f"{f.relative_to(REPO)} junta la versión alojada con pasarse a ella: «{' '.join(frase.split())[:200]}»")


def normal(out):
    """Sin la hora de «ahora», sin las rutas temporales, sin el paso de la invitación y sin la numeración de los pasos."""
    out = re.sub(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}[+-]\d{2}:\d{2}", "<hora>", out)
    out = re.sub(r"/[^\s`'\"«»]*aceptacion-p77-[^/\s]+", "<tmp>", out)
    lineas = [l for l in out.splitlines() if not (re.match(r"^\d+\. ", l) and "decisionbits.com/register" in l)]
    return "\n".join(re.sub(r"^\d+\. ", "N. ", l) for l in lineas)


def _modulos(arbol):
    for n in ast.walk(arbol):
        if isinstance(n, ast.Import):
            for a in n.names:
                yield a.name.split(".")[0]
        elif isinstance(n, ast.ImportFrom) and n.level == 0 and n.module:
            yield n.module.split(".")[0]


def nada_mas_cambia(p):
    for apuntada in ("Invitación a registrarse: 2026-11-30\n", "- **invitación a registrarse:** 2026-11-30\n"):
        con, sin = raiz_nueva(extra=apuntada), raiz_nueva()
        corridas = {}
        for nombre, raiz in (("con", con), ("sin", sin)):
            s = Servidor()
            try:
                env = entorno(raiz, "1", s.url)
                corridas[nombre] = (abrir(raiz, env, minima=True), abrir(raiz, env), s.nombres())
            finally:
                s.cierra()
        (rc_cm, cm), (rc_cc, cc), pet_c = corridas["con"]
        (rc_sm, sm), (rc_sc, sc), pet_s = corridas["sin"]
        que = f"con «{apuntada.strip()}»"
        if not pasos_que_invitan(sm):
            p.append(f"{que}: la gemela sin la línea no invita, así que la comparación no prueba nada")
        no_menciona(cm, p, f"{que}, la mínima")
        no_menciona(cc, p, f"{que}, la completa")
        if (rc_cm, rc_cc) != (rc_sm, rc_sc) or rc_cm != 0 or rc_cc != 0:
            p.append(f"{que}: los códigos de salida cambian: {(rc_cm, rc_cc)} contra {(rc_sm, rc_sc)}")
        for cual, a, b in (("la mínima", cm, sm), ("la completa", cc, sc)):
            if normal(a) != normal(b):
                dif = next(((x, y) for x, y in zip(normal(a).splitlines(), normal(b).splitlines()) if x != y), ("", ""))
                p.append(f"{que}: {cual} no imprime lo mismo que la gemela sin la invitación: «{dif[0][:120]}» frente a «{dif[1][:120]}»")
        if pet_c != pet_s or len(pet_c) != 2:
            p.append(f"{que}: el contador no pide lo mismo: {pet_c} contra {pet_s}")
    # dependencias: open.py (y un módulo de context_core que sea de la invitación) con la gramática de 3.9
    estandar = getattr(sys, "stdlib_module_names", None)
    if not estandar:
        raise Montaje("este Python no da sys.stdlib_module_names (hace falta 3.10 o más para correr esta prueba)")
    for f in [ABRIR] + sorted(f for f in (PLUGIN / "lib" / "context_core").glob("*.py") if re.search(r"invit|registr", f.stem)):
        try:
            arbol = ast.parse(f.read_text(encoding="utf-8"), feature_version=(3, 9))
        except SyntaxError as ex:
            p.append(f"{f.name} no se lee con la gramática de Python 3.9: {ex}")
            continue
        fuera = sorted({m for m in _modulos(arbol) if m not in estandar and m not in ("context_core", "mirror") and not m.startswith("_")})
        if fuera:
            p.append(f"{f.name} importa fuera de la biblioteca estándar, context_core y espejo: {fuera}")
    py39 = shutil.which("python3.9")
    if not py39:
        print("      (aviso: no hay python3.9 en esta máquina; solo se comprobó la gramática de 3.9)")
        return
    raiz = raiz_nueva()
    rc, out = abrir(raiz, entorno(raiz, "1"), minima=True, py=py39)
    if rc != 0 or len(pasos_que_invitan(out)) != 1:
        p.append(f"con Python 3.9, open.py --minima sale con {rc} y {len(pasos_que_invitan(out))} pasos de invitación")


def la_raiz_lo_recuerda(p):
    # a y b: la sesión que la enseñó cierra; la línea, una, con la fecha de la zona, debajo de la versión
    for que, extra, zona in (("raíz con «1.0.0»", "", None),
                             ("raíz con «1.0.0» y «Contador de uso: no», en Pacific/Kiritimati", "Contador de uso: no\n", "Pacific/Kiritimati")):
        raiz = raiz_nueva(extra=extra, zona=zona)
        env = entorno(raiz, "1")
        _, out = abrir(raiz, env, minima=True)
        if len(pasos_que_invitan(out)) != 1:
            p.append(f"{que}: la apertura no enseñó la invitación")
        rc, sal, js = cerrar(raiz, env)
        if rc != 0:
            p.append(f"{que}: close.py salió con {rc}: {sal.strip()[-300:]}")
        texto = guia(raiz)
        hoy = hoy_en(zona or "America/Mexico_City")
        lineas = LINEA.findall(texto)
        vmin = bloque(texto, "Versión mínima del plugin") or ""
        cuerpo = [l for l in vmin.splitlines() if l.strip()]
        if len(lineas) != 1:
            p.append(f"{que}: guia.md lleva {len(lineas)} líneas «Invitación a registrarse:» después del cierre (se esperaba una)")
        elif f"Invitación a registrarse: {hoy}" not in cuerpo:
            p.append(f"{que}: la sección «Versión mínima del plugin» no lleva «Invitación a registrarse: {hoy}» (fecha de la zona): {cuerpo}")
        if not cuerpo or cuerpo[0].strip() != "1.0.0":
            p.append(f"{que}: la sección «Versión mínima del plugin» ya no empieza por su versión: {cuerpo}")
        if extra and "Contador de uso: no" not in cuerpo:
            p.append(f"{que}: se perdió «Contador de uso: no»: {cuerpo}")
        if "guia.md" not in js.get("escritos", []):
            p.append(f"{que}: «guia.md» no está en «escritos»: {js.get('escritos')}")
        _, otra = abrir(raiz, entorno(raiz, "2"), minima=True)
        if "ESCRITURA: abierta" not in otra:
            p.append(f"{que}: después del cierre la apertura ya no dice «ESCRITURA: abierta»")
        no_menciona(otra, p, f"{que}, la apertura siguiente de Ana")
    # c, d, e, g: lo que no escribe la línea
    for que, como in (("con --comprobar", "comprobar"), ("una decisión a mitad de sesión (sin «sesion»)", "decision"),
                      ("en una conversación que no la enseñó", "sin_apertura"), ("el cierre de Beto", "beto")):
        raiz = raiz_nueva()
        antes = guia(raiz)
        env = entorno(raiz, "1")
        if como != "sin_apertura":
            _, out = abrir(raiz, env, minima=True)
            if len(pasos_que_invitan(out)) != 1:
                p.append(f"{que}: la apertura de Ana no enseñó la invitación, así que el caso no prueba nada")
        rc, sal, js = cerrar(raiz, env, cuenta=BETO if como == "beto" else ANA,
                             sesion=como != "decision", comprobar=como == "comprobar")
        if rc != 0:
            p.append(f"{que}: close.py salió con {rc}: {sal.strip()[-300:]}")
        if guia(raiz) != antes or "guia.md" in js.get("escritos", []):
            p.append(f"{que}: se tocó guia.md")
    # f: la enseñó y no cerró: la siguiente conversación la vuelve a enseñar
    raiz = raiz_nueva()
    _, uno = abrir(raiz, entorno(raiz, "1"), minima=True)
    _, dos = abrir(raiz, entorno(raiz, "2"), minima=True)
    if len(pasos_que_invitan(uno)) != 1 or len(pasos_que_invitan(dos)) != 1:
        p.append(f"sin cierre: la primera conversación la enseña {len(pasos_que_invitan(uno))} veces y la siguiente "
                 f"{len(pasos_que_invitan(dos))} (se esperaba una y una)")


CASOS = [
    ("Una raíz nueva invita una vez (esencial)", raiz_nueva_invita),
    ("La primera apertura de quien responde por el contexto invita una vez (esencial)", primera_apertura_invita),
    ("Otra cuenta no la ve", otra_cuenta),
    ("Nunca sugiere migrar", nunca_migrar),
    ("Nada más cambia", nada_mas_cambia),
    ("La raíz lo recuerda (esencial)", la_raiz_lo_recuerda),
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
