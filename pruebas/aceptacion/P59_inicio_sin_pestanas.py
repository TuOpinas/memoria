#!/usr/bin/env python3
"""P59 · Home without tabs (esencial) (escenarios aprobados: Juanjo Jiménez-Alfaro, 2026-12-02, en la conversación:
«Sí, los ocho»).

- (esencial) Home without tabs. Home reads top to bottom with three blocks: «Cómo va cada área»: one line per area, from
  its status; «Te toca»: one list of what waits for the person, seven in view and the rest behind one link; «Por dónde
  empezar». There are no tabs and no Consulta group.

Por las funciones puras de la página del tablero: el bloque entre «// >>> paginas» y «// <<< paginas» de vista.html,
que se saca como texto y se corre con node (sin DOM), sobre un «D» escrito aquí a mano. Este archivo guarda lo común de
las pruebas de P59 (el «D» de muestra, cómo se corre el bloque y cómo se lee el HTML que devuelve): los otros archivos
P59_* lo importan. Que la página se lea bien de arriba abajo y que el enlace «Ver las N» funcione al pulsarlo quedan
para la verificación: lo dice RESUMEN.md.
Uso, desde la raíz del repositorio: python3 -I pruebas/aceptacion/P59_inicio_sin_pestanas.py (0 pasa, 1 falla, 2 no se montó).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # no deja __pycache__ en la carpeta
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flujo  # noqa: E402  (Informe, principal y Montaje: la línea «RESULTADO:» y la salida 2 si no se monta)
import atexit, html, json, re, shutil, subprocess, tempfile  # noqa: E402
from html.parser import HTMLParser  # noqa: E402

AQUI = pathlib.Path(__file__).resolve().parent
REPO = AQUI.parents[1]
PLUGIN = REPO / "plugins" / "memoria"
BOARD = PLUGIN / "skills" / "board"
SESION = PLUGIN / "skills" / "session"
VISTA = BOARD / "vista.html"
GENERADOR = BOARD / "generar_vista.py"
APLICAR = BOARD / "aplicar_cambios.py"
ABRIR = SESION / "abrir.py"
MUESTRA = REPO / "pruebas" / "tablero" / "raiz"
INICIO, FIN = "// >>> paginas", "// <<< paginas"

H_INICIO = ["Cómo va cada área", "Te toca", "Por dónde empezar"]
H_AREA = ["Resumen", "Proyectos", "Lo decidido hace poco", "Documentos"]
H_PROYECTO = ["Estatus", "Lo que sigue", "Lo decidido", "Documentos", "Últimas sesiones"]
TIPOS_TOCA = ("vence", "decidir", "espera")
DOCS = "https://decisionbits.com/docs/method"
HOY = "2026-12-03"

# ---------- el «D» de muestra ----------
# ventas--cuentas: ocho pasos vencidos, uno que vence pronto y uno sin fecha; dos de ellos hablan de decidir
# («Decidir…», «Aprobar…») y uno nombra lo decidido sin ser una decisión («Revisar lo decidido…», añadido)
VENCIDOS = ["Llamar a Cliente Uno para cerrar la propuesta", "Enviar el anexo firmado a Cliente Uno",
            "Mandar la factura de noviembre", "Revisar lo decidido con Soporte", "Programar la visita a la planta",
            "Decidir el precio de la fase 2", "Actualizar el kit de cuentas", "Aprobar el presupuesto de viajes"]
PASOS_CUENTAS = ([{"texto": t, "fecha": f} for t, f in zip(VENCIDOS, ["2026-11-24", "2026-11-26", "2026-11-27",
                                                                     "2026-11-28", "2026-11-29", "2026-11-30",
                                                                     "2026-12-01", "2026-12-02"])]
                 + [{"texto": "Preparar el contrato de Cliente Uno", "fecha": "2026-12-05"},
                    {"texto": "Sostener la llamada semanal", "fecha": None}])
DE_DECIDIR = {"Decidir el precio de la fase 2", "Aprobar el presupuesto de viajes"}
FALTA_DECIDIR = "si la fase 2 lleva descuento"
VIGENTE, BORRADOR, REEMPLAZADO = "Kit para preparar una cuenta", "Oferta preliminar sin revisar", "Propuesta de la temporada pasada"
TALLER = {"borrador": 2, "vigente": 1, "reemplazado": 1, "otros": 1}   # 5 notas de trabajo
TALLER_TITULO, TALLER_ARCHIVO = "Cálculo reservado del margen", "nota-reservada"
DECISION, SESION_TITULO = "La fase 2 se cotiza aparte", "Revisión de la propuesta"
ESTATUS = "Propuesta enviada, falta la respuesta"
PANORAMAS = {"ventas": "Una sola cuenta grande abierta, con la llamada vencida.",
             "operacion": "Soporte al día, sin pendientes graves.",
             "personas": "Nómina cerrada del mes."}
# ventas--precios: no escribe quien mira; su paso vencido y su «Falta decidir» no son suyos
PRECIOS_PASO, PRECIOS_DECIDIR = "Fijar la tarifa de mayoreo", "la tarifa de mayoreo nueva"
ENFOQUE = "Cerrar Cliente Uno esta semana"


def muestra():
    """Un D nuevo (cada prueba puede cambiar el suyo)."""
    areas = [
        {"slug": "ventas", "nombre": "Ventas", "que": "Clientes, propuestas y precios", "dueno": "Ana Prueba",
         "proyectos": ["ventas--cuentas", "ventas--precios"], "panorama": {"fecha": "2026-12-01", "texto": PANORAMAS["ventas"]},
         "prioridades": ["Cerrar la propuesta de Cliente Uno."], "legible": True},
        {"slug": "operacion", "nombre": "Operación", "que": "Soporte y entregas", "dueno": "Ana Prueba",
         "proyectos": ["operacion--soporte"], "panorama": {"fecha": "2026-12-02", "texto": PANORAMAS["operacion"]},
         "prioridades": [], "legible": True},
        {"slug": "personas", "nombre": "Personas", "que": "Nómina del equipo", "dueno": "Beto Prueba",
         "proyectos": [], "panorama": {"fecha": "2026-11-30", "texto": PANORAMAS["personas"]},
         "prioridades": [], "legible": True},
    ]
    cuentas = {
        "id": "ventas--cuentas", "area": "ventas", "slug": "cuentas", "nombre": "Cuentas",
        "objetivo": "Llevar las cuentas grandes de la propuesta a la firma.", "dueno": "Ana Prueba",
        "pasos": [dict(p) for p in PASOS_CUENTAS],
        "en_corto": f"2026-12-01 · {ESTATUS}.\n- **Falta decidir:** {FALTA_DECIDIR}.\n- **Riesgo:** la llamada venció.",
        "decisiones": [{"fecha": "2026-11-30", "titulo": DECISION, "decidio": "Ana Prueba"},
                       {"fecha": "2026-11-20", "titulo": "Cliente Uno entra por la propuesta base", "decidio": "Ana Prueba"}],
        "sesiones": [{"fecha": "2026-12-01", "titulo": SESION_TITULO, "avances": "Se mandó la propuesta.", "quien": "Ana Prueba"}],
        "entregables": [
            {"archivo": "kit-cuentas.md", "titulo": VIGENTE, "estado": "vigente", "actualizado": "2026-09-10",
             "descripcion": "guía para preparar una cuenta"},
            {"archivo": "oferta-preliminar.md", "titulo": BORRADOR, "estado": "borrador", "actualizado": "2026-11-28",
             "descripcion": "la oferta antes de revisarla"},
            {"archivo": "propuesta-vieja.md", "titulo": REEMPLAZADO, "estado": "reemplazado", "actualizado": "2026-05-01",
             "descripcion": "la de antes"}],
        # «taller» son cuentas; «piezas» trae además una nota de taller con su título, como la deja el generador
        "que_hay": {"taller": dict(TALLER),
                    "piezas": [{"archivo": TALLER_ARCHIVO + ".md", "nombre": TALLER_ARCHIVO, "titulo": TALLER_TITULO,
                                "estado": "borrador", "actualizado": "2026-11-29", "tipo": "taller"}]},
        "escribe": True, "cerrado": False, "desarrollo": None, "ultima_sesion": "2026-12-01"}
    precios = {
        "id": "ventas--precios", "area": "ventas", "slug": "precios", "nombre": "Precios",
        "objetivo": "Ordenar los precios.", "dueno": "Beto Prueba",
        "pasos": [{"texto": PRECIOS_PASO, "fecha": "2026-11-20"}],
        "en_corto": f"2026-11-25 · En pausa.\n- **Falta decidir:** {PRECIOS_DECIDIR}.",
        "decisiones": [], "sesiones": [], "entregables": [],
        "que_hay": {"taller": {"borrador": 0, "vigente": 0, "reemplazado": 0, "otros": 0}},
        "escribe": False, "cerrado": False, "desarrollo": None, "ultima_sesion": "2026-11-25"}
    soporte = {
        "id": "operacion--soporte", "area": "operacion", "slug": "soporte", "nombre": "Soporte",
        "objetivo": "Responder a los clientes.", "dueno": "Ana Prueba",
        "pasos": [{"texto": "Responder los tickets abiertos", "fecha": "2026-12-04"}],
        "en_corto": "2026-12-02 · Al día.", "decisiones": [], "sesiones": [],
        "entregables": [{"archivo": "guion-soporte.md", "titulo": "Guion de soporte", "estado": "vigente",
                         "actualizado": "2026-10-01", "descripcion": "cómo se atiende"}],
        "que_hay": {"taller": {"borrador": 0, "vigente": 0, "reemplazado": 0, "otros": 0}},
        "escribe": True, "cerrado": False, "desarrollo": None, "ultima_sesion": "2026-12-02"}
    return {"meta": {"organizacion": "Organización de prueba", "snapshot": HOY, "tablero_de": "ana@ejemplo.test"},
            "areas": areas, "proyectos": [cuentas, precios, soporte],
            "enfoque": {"grupos": [{"titulo": ENFOQUE, "razon": "La llamada venció.",
                                    "sesion": "abre sesión de ventas/cuentas"}]},
            "cambios": [], "hoy": HOY}


# ---------- sacar el bloque de la página y correrlo con node ----------
_JS = r'''
const fs = require("fs");
const [bloqueF, nombre, argsF] = process.argv.slice(2);
const salir = (o) => { process.stdout.write(JSON.stringify(o)); };
let f;
try {
  f = new Function(fs.readFileSync(bloqueF, "utf8") + "\n; return " + nombre + ";")();
} catch (e) { salir({ _error: "el bloque no se pudo cargar o no define " + nombre + ": " + e }); process.exit(0); }
if (typeof f !== "function") { salir({ _error: "el bloque no define la función " + nombre }); process.exit(0); }
let r;
try { r = f(...JSON.parse(fs.readFileSync(argsF, "utf8"))); }
catch (e) { salir({ _error: nombre + "(...) lanzó: " + e }); process.exit(0); }
salir({ _r: r === undefined ? null : r });
'''


def pagina_texto():
    if not VISTA.is_file():
        raise flujo.Montaje(f"no está la página del tablero en {VISTA}")
    return VISTA.read_text(encoding="utf-8", errors="replace")


def bloque(problemas, funcion):
    lineas = pagina_texto().split("\n")
    ini = [i for i, l in enumerate(lineas) if l.lstrip().startswith(INICIO)]
    fi = [i for i, l in enumerate(lineas) if l.lstrip().startswith(FIN)]
    if len(ini) != 1 or len(fi) != 1 or fi[0] <= ini[0]:
        problemas.append(f"la página del tablero no trae un bloque entre una línea «{INICIO}» y otra «{FIN}» "
                         f"(hay {len(ini)} de inicio y {len(fi)} de fin): no hay {funcion} que correr")
        return None
    return "\n".join(lineas[ini[0] + 1:fi[0]])


def correr(funcion, args, problemas):
    """Lo que da funcion(*args) del bloque «paginas», corrido con node, o None con el porqué en problemas."""
    node = shutil.which("node")
    if not node:
        raise flujo.Montaje(f"no hay node en el PATH: {funcion} de la página se corre con él")
    b = bloque(problemas, funcion)
    if b is None:
        return None
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="aceptacion-p59-"))
    atexit.register(shutil.rmtree, tmp, True)
    (tmp / "bloque.js").write_text(b, encoding="utf-8")
    (tmp / "args.json").write_text(json.dumps(list(args), ensure_ascii=False), encoding="utf-8")
    (tmp / "correr.js").write_text(_JS, encoding="utf-8")
    try:
        r = subprocess.run([node, str(tmp / "correr.js"), str(tmp / "bloque.js"), funcion, str(tmp / "args.json")],
                           cwd=str(tmp), stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                           text=True, errors="replace", timeout=60)
    except subprocess.TimeoutExpired:
        problemas.append(f"{funcion}(...) pasó de 60 segundos")
        return None
    try:
        o = json.loads(([l for l in r.stdout.splitlines() if l.strip()] or [""])[-1])
        if not isinstance(o, dict):
            raise ValueError
    except ValueError:
        problemas.append(f"node no devolvió lo que da {funcion} (salió con {r.returncode}): {r.stderr.strip()[-200:]}")
        return None
    if "_error" in o:
        problemas.append(o["_error"])
        return None
    return o.get("_r")


def html_de(funcion, args, problemas):
    """El HTML (cadena) que devuelve una de las funciones de páginas, o None con el porqué."""
    antes = len(problemas)
    r = correr(funcion, args, problemas)
    if len(problemas) > antes:
        return None
    if not isinstance(r, str):
        problemas.append(f"{funcion}(...) devolvió {json.dumps(r, ensure_ascii=False)[:120]}, no una cadena de HTML")
        return None
    return r


def te_toca(D, problemas):
    antes = len(problemas)
    r = correr("teToca", [D], problemas)
    if len(problemas) > antes:
        return None
    if not isinstance(r, list) or any(not isinstance(x, dict) for x in r):
        problemas.append(f"teToca(D) devolvió {json.dumps(r, ensure_ascii=False)[:120]}, no una lista de objetos")
        return None
    return r


# ---------- leer el HTML ----------
VACIOS = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}


class _Elementos(HTMLParser):
    """Los elementos que llevan un atributo, con sus atributos y su texto."""

    def __init__(self, atributo):
        super().__init__(convert_charrefs=True)
        self.atributo, self.abiertos, self.hallados = atributo, [], []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        for e in self.abiertos:
            if tag not in VACIOS:
                e["prof"] += 1
        if self.atributo in a:
            e = {"tag": tag, "attrs": a, "texto": [], "prof": 0 if tag not in VACIOS else -1}
            self.hallados.append(e)
            if tag not in VACIOS:
                self.abiertos.append(e)

    def handle_startendtag(self, tag, attrs):
        a = dict(attrs)
        if self.atributo in a:
            self.hallados.append({"tag": tag, "attrs": a, "texto": [], "prof": -1})

    def handle_endtag(self, tag):
        if tag in VACIOS:
            return
        quedan = []
        for e in self.abiertos:
            if e["prof"] == 0:
                continue   # se cierra
            e["prof"] -= 1
            quedan.append(e)
        self.abiertos = quedan

    def handle_data(self, data):
        for e in self.abiertos:
            e["texto"].append(data)


def elementos(h, atributo):
    """[(atributos, texto)] de los elementos de h que llevan ese atributo, en orden."""
    p = _Elementos(atributo)
    p.feed(h)
    p.close()
    return [(e["attrs"], limpio("".join(e["texto"]))) for e in p.hallados]


def limpio(t):
    return re.sub(r"\s+", " ", html.unescape(t)).strip()


def texto(h):
    """El texto de un trozo de HTML, sin etiquetas."""
    return limpio(re.sub(r"<[^>]*>", " ", h or ""))


def titulos(h):
    """[(texto, inicio, fin)] de los <h3> de h."""
    return [(texto(m.group(1)), m.start(), m.end()) for m in re.finditer(r"<h3\b[^>]*>(.*?)</h3\s*>", h, re.S | re.I)]


def orden(problemas, que, h, esperados):
    """Que cada encabezado esperado esté una vez como <h3>, en ese orden."""
    ts = [t for t, _, _ in titulos(h)]
    for e in esperados:
        n = ts.count(e)
        if n != 1:
            problemas.append(f"{que} tiene {n} <h3> «{e}» (tiene que tener uno); sus <h3>: {ts}")
    vistos = [t for t in ts if t in esperados]
    if vistos != esperados and all(ts.count(e) == 1 for e in esperados):
        problemas.append(f"{que} trae sus secciones en el orden {vistos}, no {esperados}")


def seccion(h, titulo):
    """El HTML entre el <h3> «titulo» y el <h3> siguiente (o el final); '' si no está."""
    ts = titulos(h)
    for i, (t, _, fin) in enumerate(ts):
        if t == titulo:
            return h[fin:ts[i + 1][1]] if i + 1 < len(ts) else h[fin:]
    return ""


def sin_pestanas(problemas, que, h):
    if re.search(r"""role\s*=\s*["']?tab(list)?\b""", h):
        problemas.append(f"{que} trae role=\"tab\" o role=\"tablist\": quedan pestañas")
    for palabra in ("Consulta", "Agenda"):
        if re.search(r"\b" + palabra + r"\b", h):
            problemas.append(f"{que} dice «{palabra}»")


def escenarios(inf):
    # (esencial) Home without tabs
    problemas = []
    D = muestra()
    h = html_de("paginaInicio", [D], problemas)               # sin «ver»: lo de por defecto
    toca = te_toca(D, problemas)
    if toca is not None:
        malos = [x for x in toca if x.get("tipo") not in TIPOS_TOCA]
        if malos:
            problemas.append(f"teToca(D) trae tipos fuera de {TIPOS_TOCA}: {json.dumps(malos[:2], ensure_ascii=False)}")
        textos = [str(x.get("texto", "")) for x in toca]
        for paso in VENCIDOS:
            if not any(paso in t for t in textos):
                problemas.append(f"«Te toca» no trae el paso vencido «{paso}»")
        if not any(FALTA_DECIDIR in t for t, x in zip(textos, toca) if x.get("tipo") == "decidir"):
            problemas.append(f"«Te toca» no trae, como «decidir», el «Falta decidir» del estatus («{FALTA_DECIDIR}»)")
        if any(x.get("proyecto") in ("ventas--precios", "Precios") or PRECIOS_PASO in t or PRECIOS_DECIDIR in t
               for t, x in zip(textos, toca)):
            problemas.append("«Te toca» trae algo de ventas--precios, un proyecto donde quien mira no escribe")
    if h is not None:
        orden(problemas, "el inicio", h, H_INICIO)
        sin_pestanas(problemas, "el inicio", h)
        # «Cómo va cada área»: una línea por área, desde su estatus
        lineas = elementos(seccion(h, "Cómo va cada área"), "data-area")
        for a in D["areas"]:
            suyas = [t for at, t in lineas if at.get("data-area") == a["slug"]]
            if len(suyas) != 1:
                problemas.append(f"«Cómo va cada área» tiene {len(suyas)} elementos data-area=\"{a['slug']}\" (tiene que tener uno)")
            elif PANORAMAS[a["slug"]] not in suyas[0]:
                problemas.append(f"la línea de «{a['slug']}» no trae su estatus («{PANORAMAS[a['slug']]}»): «{suyas[0][:160]}»")
        # «Te toca»: siete a la vista y un enlace con el total
        filas = elementos(h, "data-toca")
        todo = elementos(h, "data-todo")
        if toca is not None:
            if len(toca) <= 7:
                problemas.append(f"teToca(D) trae {len(toca)} cosas, y la muestra deja más de siete")
            else:
                if len(filas) != 7:
                    problemas.append(f"el inicio enseña {len(filas)} filas data-toca, no siete (hay {len(toca)})")
                else:
                    for i, ((_, t), x) in enumerate(zip(filas, toca)):
                        if str(x.get("texto", ""))[:25] not in t:
                            problemas.append(f"la fila {i + 1} de «Te toca» no es la {i + 1}.ª de teToca(D) "
                                             f"(«{str(x.get('texto'))[:40]}»): «{t[:80]}»")
                            break
                if len(todo) != 1:
                    problemas.append(f"el inicio trae {len(todo)} elementos data-todo (tiene que traer uno)")
                elif not re.search(r"(?<!\d)" + str(len(toca)) + r"(?!\d)", todo[0][1]):
                    problemas.append(f"el enlace data-todo no dice el total, {len(toca)}: «{todo[0][1]}»")
        for _, t in filas:
            if PRECIOS_PASO in t or PRECIOS_DECIDIR in t:
                problemas.append("una fila de «Te toca» es de ventas--precios, donde quien mira no escribe")
        # «Por dónde empezar»
        if ENFOQUE not in texto(seccion(h, "Por dónde empezar")):
            problemas.append(f"«Por dónde empezar» no trae el grupo del enfoque («{ENFOQUE}»)")
    # con ver.todo, todas las filas y sin enlace
    h2 = html_de("paginaInicio", [D, {"todo": True, "docs": "vigentes"}], problemas)
    if h2 is not None and toca is not None:
        n = len(elementos(h2, "data-toca"))
        if n != len(toca):
            problemas.append(f"con ver.todo el inicio enseña {n} filas data-toca, no las {len(toca)}")
        if elementos(h2, "data-todo"):
            problemas.append("con ver.todo el inicio aún trae el enlace data-todo")
        if PRECIOS_PASO in h2 or PRECIOS_DECIDIR in h2:
            problemas.append("con ver.todo el inicio trae lo de ventas--precios, donde quien mira no escribe")
    # el índice tampoco tiene pestañas ni el grupo Consulta
    i = html_de("indice", [D, ""], problemas)
    if i is not None:
        sin_pestanas(problemas, "el índice", i)
    inf.escenario("Home without tabs (esencial)", problemas)


if __name__ == "__main__":   # los otros P59_* importan de aquí lo común
    flujo.principal("P59", escenarios)
