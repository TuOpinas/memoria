#!/usr/bin/env python3
"""P78 · The usage counter (escenarios del encargo de construcción de F14 de Juanjo Jiménez-Alfaro del 3 de diciembre,
taller/encargo-construccion-F14-P78.md, aprobados ese día, y de la decisión decisionbits-product/plugin#2026-12-03-4).

Cada apertura descarga, una vez por conversación, dos archivos de una release pública de decisionbits/plugins (etiqueta
`uso`): `r-<n>.txt`, con n el sha256 del título de la raíz (la primera línea «# » de guia.md) módulo 512, en tres cifras,
y `v-<versión>-<superficie>.txt`. GitHub cuenta las descargas; no se manda nada más. Aquí GitHub lo hace un servidor local
en este proceso, al que abrir.py llega por DECISIONBITS_USO_URL (solo lo leen las pruebas); el marcador de «ya contó» va
en la carpeta temporal del sistema, que cada caso aísla con TMPDIR.

- S1 (esencial) · An opening counts once. `abrir.py --minima` y luego el `abrir.py` completo en la misma conversación:
  el servidor recibe exactamente dos GET, `r-<n>.txt` con la n esperada y `v-<versión>-<superficie>.txt`, y lo que
  imprime la apertura es lo mismo que sin servidor.
- S2 (esencial) · Nothing else leaves. Ninguna de las dos lleva el título, la cuenta, una ruta, una query ni cabeceras
  aparte de las de urllib por omisión, y el cubo son tres cifras.
- S3 (esencial) · Without network nothing changes. Un servidor que no contesta, o que contesta 404 o 500: la apertura
  imprime lo mismo, sale con el mismo código y tarda como mucho 3 segundos más.
- S4 · A root that says no. guia.md con «Contador de uso: no»: ninguna petición, y la apertura no dice nada de ello.
- S5 · The surface. Con la variable de la nube, con PATH que empieza por /opt/cowork/, y sin ninguna: el archivo de
  versión dice `nube`, `escritorio` o `desconocida`, y la línea «Sesión de:» que escribe cerrar.py acaba en esa palabra.
- S6 · Size and dependencies. abrir.py no importa nada fuera de la biblioteca estándar, context_core y espejo (del
  propio plugin), y sigue corriendo con Python 3.9.

Uso, desde la raíz del repositorio: python3 -I pruebas/aceptacion/P78_contador_de_uso.py (0 pasa, 1 falla, 2 no se montó).
"""
import ast, atexit, datetime, hashlib, http.server, json, os, pathlib, re, shutil, socket, subprocess, sys, tempfile
import threading, time

sys.dont_write_bytecode = True
AQUI = pathlib.Path(__file__).resolve().parent
REPO = AQUI.parents[1]
PLUGIN = REPO / "plugins" / "memoria"
SESION = PLUGIN / "skills" / "session"
ABRIR, CERRAR, ESPEJO = SESION / "abrir.py", SESION / "cerrar.py", PLUGIN / "espejo.py"
TITULO = "Prueba · esta carpeta"
ANA = "ana@muestra.mx"
PROYECTO = "ventas/campana"
CABECERA = "---\nestado: vigente\nactualizado: 2026-11-20\n---\n"
PERMITIDAS = {"host", "user-agent", "accept-encoding", "connection"}   # lo que urllib manda por omisión


class Montaje(Exception):
    pass


def version():
    m = re.search(r'^ESTE_PLUGIN = "([0-9.]+)"', ABRIR.read_text(encoding="utf-8"), re.M)
    if not m:
        raise Montaje("abrir.py no tiene la línea ESTE_PLUGIN")
    return m.group(1)


def cubo(titulo):
    return int(hashlib.sha256(titulo.encode("utf-8")).hexdigest(), 16) % 512


# ---- el GitHub de mentira ----

class Servidor:
    """Un servidor HTTP local que apunta cada petición (línea, ruta y cabeceras crudas). modo: 200, 404, 500 o «calla»
    (acepta la conexión y no contesta nunca)."""

    def __init__(self, modo=200):
        self.peticiones, self.modo = [], modo
        if modo == "calla":
            self.sock = socket.socket()
            self.sock.bind(("127.0.0.1", 0))
            self.sock.listen(16)
            self.puerto = self.sock.getsockname()[1]
            self.abiertas = []
            threading.Thread(target=self._acepta_y_calla, daemon=True).start()
            return
        yo = self

        class H(http.server.BaseHTTPRequestHandler):
            def do_GET(self):
                yo.peticiones.append({"linea": self.requestline, "ruta": self.path,
                                      "cabeceras": [(k, v) for k, v in self.headers.items()]})
                self.send_response(yo.modo)
                self.send_header("Content-Length", "1")
                self.end_headers()
                self.wfile.write(b"x")

            def log_message(self, *a):
                pass

        self.http = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H)
        self.puerto = self.http.server_address[1]
        threading.Thread(target=self.http.serve_forever, daemon=True).start()

    def _acepta_y_calla(self):
        while True:
            try:
                c, _ = self.sock.accept()
            except OSError:
                return
            self.abiertas.append(c)
            self.peticiones.append({"linea": "(conexión sin respuesta)", "ruta": "", "cabeceras": []})

    @property
    def url(self):
        return f"http://127.0.0.1:{self.puerto}/releases/download/uso/"

    def cierra(self):
        if self.modo == "calla":
            for c in self.abiertas:
                c.close()
            self.sock.close()
        else:
            self.http.shutdown()
            self.http.server_close()


def puerto_muerto():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    p = s.getsockname()[1]
    s.close()
    return f"http://127.0.0.1:{p}/releases/download/uso/"


# ---- la raíz ----

def raiz_nueva(no_cuenta=False):
    for f in (ABRIR, CERRAR, ESPEJO):
        if not f.is_file():
            raise Montaje(f"no está {f}")
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="aceptacion-p78-"))
    atexit.register(shutil.rmtree, tmp, True)
    raiz = tmp / "Prueba"
    (tmp / "temporal").mkdir()
    guia = (CABECERA + f"# {TITULO}\n\n## Qué es\nUna organización de prueba.\n\n## Áreas\n"
            "| Área | Qué lleva | Responsable | Colabora | Quién lee |\n|---|---|---|---|---|\n"
            "| ventas | Las ventas | Ana Pérez | — | todos |\n\n"
            "## Quién responde por qué\n- Contexto común: Ana Pérez (ana@muestra.mx).\n\n"
            "## Quién es quién\n- Ana Pérez · ana@muestra.mx\n\n"
            "## Versión mínima del plugin\n1.0.0\n" + ("Contador de uso: no\n" if no_cuenta else ""))
    archivos = {
        "guia.md": guia,
        "metodo.md": "# Método de trabajo · versión 1.0.0\n",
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
    rc, out, _ = corre([ESPEJO, "instantanea", raiz], entorno(raiz, "no"))
    if rc != 0:
        raise Montaje(f"espejo.py instantanea salió con {rc}: {out.strip()[-200:]}")
    return raiz


def entorno(raiz, url, superficie="desconocida"):
    """El entorno del proceso: sin las señales de superficie salvo la pedida, con la carpeta temporal de esta raíz (el
    marcador de una vez por conversación) y la URL del GitHub de mentira."""
    e = {k: v for k, v in os.environ.items()
         if k not in ("CLAUDE_CODE_REMOTE_ENVIRONMENT_TYPE", "DECISIONBITS_USO_URL", "CI", "GITHUB_ACTIONS")}
    camino = ":".join(p for p in e.get("PATH", "/usr/bin:/bin").split(":") if not p.startswith("/opt/cowork"))
    e["PATH"] = camino
    if superficie == "nube":
        e["CLAUDE_CODE_REMOTE_ENVIRONMENT_TYPE"] = "cloud_default"
    elif superficie == "escritorio":
        e["PATH"] = "/opt/cowork/claude-bin:" + camino
    t = str(raiz.parent / "temporal")
    e.update(TMPDIR=t, TEMP=t, TMP=t, DECISIONBITS_USO_URL=url)
    return e


def corre(args, env, py=None):
    t0 = time.monotonic()
    r = subprocess.run([py or sys.executable, "-I", *map(str, args)], cwd=str(REPO), stdin=subprocess.DEVNULL, env=env,
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace", timeout=120)
    return r.returncode, r.stdout, time.monotonic() - t0


def abrir(raiz, env, minima=False, py=None):
    args = [ABRIR, raiz] + (["--minima"] if minima else [PROYECTO]) + ["--cuenta", ANA, "--sin-fechas"]
    return corre(args, env, py)


def normal(out):
    """Lo que cambia de una corrida a otra sin que tenga que ver con el contador: la hora de «ahora» y las rutas de la raíz."""
    out = re.sub(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}[+-]\d{2}:\d{2}", "<hora>", out)
    return re.sub(r"/[^\s`'\"«»]*aceptacion-p78-[^/\s]+", "<tmp>", out)


def gemela(no_cuenta=False):
    """Otra raíz igual (otra carpeta temporal, así que otro marcador): la corrida de referencia."""
    return raiz_nueva(no_cuenta)


# ---- los escenarios ----

def cuenta_una_vez(p):
    raiz, ver = raiz_nueva(), version()
    s = Servidor()
    try:
        env = entorno(raiz, s.url, "nube")
        rc1, out1, _ = abrir(raiz, env, minima=True)
        rc2, out2, _ = abrir(raiz, env)
    finally:
        s.cierra()
    ref = gemela()
    env_ref = entorno(ref, puerto_muerto(), "nube")
    rr1, ref1, _ = abrir(ref, env_ref, minima=True)
    rr2, ref2, _ = abrir(ref, env_ref)
    rutas = sorted(x["ruta"].rsplit("/", 1)[-1] for x in s.peticiones)
    esperadas = sorted([f"r-{cubo(TITULO):03d}.txt", f"v-{ver}-nube.txt"])
    if rutas != esperadas:
        p.append(f"la mínima y la completa piden {rutas}; se esperaban exactamente {esperadas}")
    if (rc1, rc2) != (rr1, rr2):
        p.append(f"los códigos de salida cambian con el servidor: {(rc1, rc2)} contra {(rr1, rr2)}")
    if rc2 != 0 or "=== PROYECTO" not in out2:
        p.append(f"la apertura completa no abrió el proyecto (salió con {rc2}): {out2.strip()[-300:]}")
    for que, a, b in (("la mínima", out1, ref1), ("la completa", out2, ref2)):
        if normal(a) != normal(b):
            p.append(f"{que} no imprime lo mismo con el servidor que sin él")


def nada_mas(p):
    raiz = raiz_nueva()
    s = Servidor()
    try:
        abrir(raiz, entorno(raiz, s.url, "nube"), minima=True)
    finally:
        s.cierra()
    if len(s.peticiones) != 2:
        p.append(f"se esperaban dos peticiones y llegaron {len(s.peticiones)}")
    prohibido = [TITULO, TITULO.split(" · ")[0], ANA, "ana", str(raiz), raiz.name, "Prueba", "aceptacion-p78"]
    for x in s.peticiones:
        nombre = x["ruta"].rsplit("/", 1)[-1]
        if "?" in x["ruta"] or "#" in x["ruta"]:
            p.append(f"la petición lleva query o fragmento: {x['ruta']}")
        if not x["ruta"].startswith("/releases/download/uso/"):
            p.append(f"la petición no va a la carpeta de la URL dada: {x['ruta']}")
        if not (re.fullmatch(r"r-\d{3}\.txt", nombre) or re.fullmatch(r"v-\d+\.\d+\.\d+-(nube|escritorio|desconocida)\.txt", nombre)):
            p.append(f"el archivo pedido no es ni un cubo de tres cifras ni uno de versión: {nombre}")
        extra = [k for k, _ in x["cabeceras"] if k.lower() not in PERMITIDAS]
        if extra:
            p.append(f"la petición lleva cabeceras aparte de las de urllib: {extra}")
        ua = dict((k.lower(), v) for k, v in x["cabeceras"]).get("user-agent", "")
        if ua and not ua.startswith("Python-urllib/"):
            p.append(f"el User-Agent no es el de urllib por omisión: {ua}")
        crudo = x["linea"] + "\n" + "\n".join(f"{k}: {v}" for k, v in x["cabeceras"])
        for f in prohibido:
            if f.lower() in crudo.lower():
                p.append(f"la petición lleva «{f}»: {crudo[:200]}")


def sin_red(p):
    for modo in ("calla", 404, 500):
        raiz, ref = raiz_nueva(), gemela()
        s = Servidor(modo)
        try:
            rc, out, t = abrir(raiz, entorno(raiz, s.url), minima=True)
            rc_c, out_c, t_c = abrir(raiz, entorno(raiz, s.url))
        finally:
            s.cierra()
        env_ref = entorno(ref, "no")   # sin contador: la referencia de lo que imprime y de cuánto tarda
        rr, ro, tr = abrir(ref, env_ref, minima=True)
        rr_c, ro_c, tr_c = abrir(ref, env_ref)
        if not s.peticiones:
            p.append(f"{modo}: el servidor no recibió ninguna conexión, así que no se probó nada")
        if (rc, rc_c) != (rr, rr_c):
            p.append(f"{modo}: los códigos de salida cambian: {(rc, rc_c)} contra {(rr, rr_c)}")
        if normal(out) != normal(ro) or normal(out_c) != normal(ro_c):
            p.append(f"{modo}: la apertura no imprime lo mismo")
        if (t + t_c) - (tr + tr_c) > 3.5:
            p.append(f"{modo}: la apertura tarda {(t + t_c) - (tr + tr_c):.1f} s más (como mucho 3)")


def raiz_que_dice_no(p):
    raiz = raiz_nueva(no_cuenta=True)
    s = Servidor()
    try:
        env = entorno(raiz, s.url, "nube")
        rc1, out1, _ = abrir(raiz, env, minima=True)
        rc2, out2, _ = abrir(raiz, env)
    finally:
        s.cierra()
    if s.peticiones:
        p.append(f"con «Contador de uso: no» se hicieron {len(s.peticiones)} peticiones: {[x['ruta'] for x in s.peticiones]}")
    if rc1 != 0 or rc2 != 0:
        p.append(f"la apertura salió con {rc1}/{rc2}")
    for que, out in (("la mínima", out1), ("la completa", out2)):
        if re.search(r"contador|uso de|usage|telemetr", out, re.I):
            p.append(f"{que} dice algo del contador: «{[l for l in out.splitlines() if re.search(r'contador|usage|telemetr', l, re.I)][:2]}»")


def sesion_de(raiz, env):
    hoy = datetime.date.today().isoformat()
    cambios = {"sesion": f"## {hoy}\nTema: el plan.\nAvances: escrito.\nSesión de: Ana Pérez con Decisionbits Local 2.0.0"}
    f = raiz.parent / "cambios.json"
    f.write_text(json.dumps(cambios, ensure_ascii=False), encoding="utf-8")
    rc, out, _ = corre([CERRAR, raiz, PROYECTO, f, "--cuenta", ANA, "--cualquier-fecha", "--sin-fechas"], env)
    texto = (raiz / PROYECTO / "sesiones.md").read_text(encoding="utf-8")
    lineas = [l for l in texto.splitlines() if re.match(r"^Sesi[oó]n de\s*:", l)]
    return rc, out, (lineas[-1] if lineas else "")


def superficie(p):
    ver = version()
    for sup in ("nube", "escritorio", "desconocida"):
        raiz = raiz_nueva()
        s = Servidor()
        try:
            env = entorno(raiz, s.url, sup)
            abrir(raiz, env, minima=True)
        finally:
            s.cierra()
        rutas = [x["ruta"].rsplit("/", 1)[-1] for x in s.peticiones]
        if f"v-{ver}-{sup}.txt" not in rutas:
            p.append(f"{sup}: el archivo de versión no es v-{ver}-{sup}.txt: {rutas}")
        rc, out, linea = sesion_de(raiz, entorno(raiz, "no", sup))
        if rc != 0:
            p.append(f"{sup}: cerrar.py salió con {rc}: {out.strip()[-300:]}")
        elif not re.search(r"(^|\s)" + sup + r"\s*$", linea):
            p.append(f"{sup}: la línea «Sesión de:» no acaba en «{sup}»: «{linea}»")
        elif linea.count(sup) != 1:
            p.append(f"{sup}: la línea «Sesión de:» repite la superficie: «{linea}»")


def _modulos(arbol):
    for n in ast.walk(arbol):
        if isinstance(n, ast.Import):
            for a in n.names:
                yield a.name.split(".")[0]
        elif isinstance(n, ast.ImportFrom) and n.level == 0 and n.module:
            yield n.module.split(".")[0]


def tamano_y_dependencias(p):
    estandar = getattr(sys, "stdlib_module_names", None)
    if not estandar:
        raise Montaje("este Python no da sys.stdlib_module_names (hace falta 3.10 o más para correr esta prueba)")
    propios = {"context_core", "espejo"}
    for f in [ABRIR] + sorted((PLUGIN / "lib" / "context_core").glob("*.py")):
        if f.parent.name == "context_core" and "uso" not in f.stem:
            continue
        try:
            arbol = ast.parse(f.read_text(encoding="utf-8"), feature_version=(3, 9))
        except SyntaxError as ex:
            p.append(f"{f.name} no se lee con la gramática de Python 3.9: {ex}")
            continue
        fuera = sorted({m for m in _modulos(arbol) if m not in estandar and m not in propios and not m.startswith("_")})
        if fuera:
            p.append(f"{f.name} importa fuera de la biblioteca estándar y context_core: {fuera}")
    py39 = shutil.which("python3.9")
    if not py39:
        print("      (aviso: no hay python3.9 en esta máquina; solo se comprobó la gramática de 3.9)")
        return
    raiz = raiz_nueva()
    s = Servidor()
    try:
        rc, out, _ = abrir(raiz, entorno(raiz, s.url, "nube"), minima=True, py=py39)
    finally:
        s.cierra()
    if rc != 0:
        p.append(f"con Python 3.9, abrir.py --minima sale con {rc}: {out.strip()[-300:]}")
    elif len(s.peticiones) != 2:
        p.append(f"con Python 3.9, la apertura hizo {len(s.peticiones)} peticiones (se esperaban dos)")


CASOS = [
    ("Una apertura cuenta una vez", cuenta_una_vez),
    ("No sale nada más", nada_mas),
    ("Sin red no cambia nada", sin_red),
    ("Una raíz que dice no", raiz_que_dice_no),
    ("La superficie", superficie),
    ("Tamaño y dependencias", tamano_y_dependencias),
]


def main():
    fallos = 0
    try:
        version()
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
