#!/usr/bin/env python3
"""P61 · The page reads top to bottom (esencial) (escenarios aprobados: Juanjo Jiménez-Alfaro, 2026-12-02).

- (esencial) The page reads top to bottom. A development project's page shows «Qué es» from its design, its prototypes
  as links, and its phases and pieces with the state of the last follow-up and its date. There is no tab and no drawing
  inside the page. A project without the «Desarrollo» section shows none of this.

Respuesta de Juanjo del mismo día: un diseño de antes de 2.0.0 sin «Alcance» o sin «Lo que está abierto» enseña lo que
tiene, y una línea nombra las partes que le faltan; nada se enseña vacío.

Por dos lados: el generador del tablero (generar_vista.py) sobre la raíz de muestra de P05_lectores.py, con «Alcance»,
«Lo que está abierto» y «Prototipos» añadidos al diseño, y lo que escribe en desarrollo/ventas--portal.json; y la función
pura paginaProyecto(D, id, ver) del bloque «paginas» de vista.html, corrida con node (como en P59) sobre el «D» de
P59_inicio_sin_pestanas.py con un proyecto de desarrollo añadido aquí. Este archivo guarda lo común de las pruebas de
P61 (la raíz de muestra en una carpeta, cómo se corren dibujos.py y el generador sobre ella, y el «D» con desarrollo):
los otros P61_* lo importan. Que la página se lea bien de arriba abajo queda para la verificación: lo dice RESUMEN.md.
Uso, desde la raíz del repositorio: python3 -I pruebas/aceptacion/P61_pagina_de_arriba_abajo.py (0 pasa, 1 falla, 2 no se montó).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # no deja __pycache__ en la carpeta
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flujo  # noqa: E402  (Informe, principal y Montaje)
import P05_lectores as P05  # noqa: E402  (la raíz de muestra MUESTRA y lo que dice: una sola copia)
import P59_inicio_sin_pestanas as P59  # noqa: E402  (el «D» de muestra, cómo se corre el bloque «paginas» y cómo se lee el HTML)
import atexit, copy, json, os, re, shutil, subprocess, tempfile  # noqa: E402

REPO = P05.REPO
GENERADOR = P05.GENERADOR
DIBUJOS = REPO / "plugins" / "memoria" / "skills" / "development" / "dibujos.py"
PORTAL_ID, PORTAL = "ventas--portal", "ventas/portal"
ENTREGABLES = "ventas/portal/entregables"
PAGINA_DATOS = ENTREGABLES + "/modelo-de-datos.html"
PAGINA_ARQ = ENTREGABLES + "/arquitectura.html"
ARQUITECTURA = ENTREGABLES + "/arquitectura.md"
H_DESARROLLO = ["Qué es", "Prototipos", "Fases y piezas"]
CLAVES_DIBUJO = ("entidades", "conceptos", "componentes", "infraestructura", "grupos", "datos_disposicion",
                 "componentes_flujo", "infraestructura_contenedores", "sistema")

# ---------- lo que se añade al diseño de la muestra («Alcance», «Lo que está abierto», «Prototipos») ----------
ALCANCE = ["Pedir y pagar en línea, sin llamar", "Seguir cada pedido hasta que llega"]
NO_ENTRA = "La facturación, que vive en el sistema contable."
ABIERTO = ["Si el envío se cobra aparte, lo decide Ana Pérez", "Qué pasa con un pedido sin pagar después de un día"]
PROTO_URL = {"nombre": "Tienda navegable", "url": "https://example.test/proto"}
PROTO_RUTA = {"nombre": "Pantallas del pedido", "ruta": "ventas/portal/entregables/pantallas.pdf"}   # añadido
CAMBIOS_DISENO = [
    (P05.DISENO, "## Cómo funciona\n",
     "## Alcance\nPara qué sirve, en pocos puntos.\n" + "".join(f"{i}. {t}\n" for i, t in enumerate(ALCANCE, 1))
     + f"\nNo entra: {NO_ENTRA}\n\n## Cómo funciona\n"),
    (P05.DISENO, "## Componentes\n",
     "## Lo que está abierto\n" + "".join(f"- {t}\n" for t in ABIERTO) + "\n## Componentes\n"),
    (P05.DISENO, "## Prototipo\nSin prototipo.\n",
     "## Prototipos\n" + f"- {PROTO_URL['url']} · {PROTO_URL['nombre']} · 2026-11-01\n"
     + f"- {PROTO_RUTA['ruta']} · {PROTO_RUTA['nombre']} · 2026-11-02\n"),
]
ARCHIVOS_DISENO = {PROTO_RUTA["ruta"]: "%PDF-1.4 de muestra\n"}

# ---------- las tablas técnicas, para llevarlas del diseño a arquitectura.md ----------
SECCIONES_TECNICAS = ("Componentes", "Datos", "Conceptos", "Infraestructura")


def seccion_md(texto, titulo):
    """La sección «## titulo» de un markdown, con su encabezado y hasta la siguiente «## » (o el final)."""
    m = re.search(r"^## " + re.escape(titulo) + r"\n.*?(?=^## |\Z)", texto, re.S | re.M)
    return m.group(0) if m else ""


def tablas_tecnicas():
    """Las cuatro secciones técnicas del diseño de la muestra, tal cual."""
    return "".join(seccion_md(P05.MUESTRA[P05.DISENO], s) for s in SECCIONES_TECNICAS)


def sin_tablas_tecnicas():
    """Cambios que quitan del diseño de la muestra las cuatro secciones técnicas."""
    return [(P05.DISENO, seccion_md(P05.MUESTRA[P05.DISENO], s), "") for s in SECCIONES_TECNICAS]


CABECERA_ARQ = '''---
estado: vigente
actualizado: 2026-11-16
aportacion: "La arquitectura del portal de pedidos."
basado_en: [ventas/portal/entregables/diseno.md]
---

# Arquitectura

Generada por Claude desde el diseño.

'''


def arquitectura_md(tablas=None):
    return CABECERA_ARQ + (tablas if tablas is not None else tablas_tecnicas())


# ---------- una raíz de muestra en una carpeta, y lo que se corre sobre ella ----------
def raiz(cambios=(), archivos=None, borrar=()):
    """Escribe MUESTRA (de P05_lectores.py) en una carpeta temporal, con los cambios (ruta, texto que está una sola vez,
    texto nuevo), los archivos añadidos y los borrados. Devuelve la carpeta de la raíz."""
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="aceptacion-p61-"))
    atexit.register(shutil.rmtree, tmp, True)
    r = tmp / "raiz"
    for ruta, texto in {**P05.MUESTRA, **(archivos or {})}.items():
        (r / ruta).parent.mkdir(parents=True, exist_ok=True)
        (r / ruta).write_text(texto, encoding="utf-8")
    for ruta, viejo, nuevo in cambios:
        p = r / ruta
        texto = p.read_text(encoding="utf-8")
        if texto.count(viejo) != 1:
            raise flujo.Montaje(f"{ruta} de la muestra no tiene una sola vez «{viejo[:60]}»")
        p.write_text(texto.replace(viejo, nuevo), encoding="utf-8")
    for ruta in borrar:
        (r / ruta).unlink()
    return r


def generar_en(r):
    """Corre el generador del tablero sobre la raíz r, como generar() de P05. Devuelve (código, lo que dijo, salida)."""
    if not GENERADOR.is_file():
        raise flujo.Montaje(f"no está el generador del tablero en {GENERADOR}")
    sal = r.parent / ("salida-" + str(len(list(r.parent.iterdir()))))
    try:
        p = subprocess.run([sys.executable, "-I", str(GENERADOR), str(r), str(sal)], cwd=str(REPO),
                           stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                           errors="replace", timeout=120)
    except subprocess.TimeoutExpired:
        return None, "pasó de 120 segundos", sal
    return p.returncode, p.stdout, sal


def datos_de_desarrollo(rc, salida, sal, problemas):
    """El JSON de desarrollo/ventas--portal.json que dejó el generador, o None con el porqué."""
    return P05.pestana(rc, salida, sal, problemas, dibujos_tambien=False)   # lo del tablero solo, sin las páginas de dibujo


def hay_dibujos(problemas):
    """Que exista dibujos.py; si no, lo dice una vez (la pieza no existe: la prueba falla, no se cae)."""
    if not DIBUJOS.is_file():
        problemas.append(f"no existe {DIBUJOS.relative_to(REPO)}: no hay quien escriba las páginas del modelo de datos "
                         "y de la arquitectura")
        return False
    return True


def dibujos(r, proyecto=PORTAL, *extra):
    """Corre dibujos.py <raíz> <área/proyecto> [extra], desde la raíz del repositorio. Devuelve (código, stdout, stderr)."""
    try:
        p = subprocess.run([sys.executable, "-I", str(DIBUJOS), str(r), proyecto, *extra], cwd=str(REPO),
                           stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                           errors="replace", timeout=120)
    except subprocess.TimeoutExpired:
        return None, "", "pasó de 120 segundos"
    return p.returncode, p.stdout, p.stderr


def foto(r):
    """{ruta relativa: (bytes, mtime_ns)} de todos los archivos de la raíz."""
    out = {}
    for d, _, fs in os.walk(r):
        for f in fs:
            p = pathlib.Path(d) / f
            out[str(p.relative_to(r))] = (p.read_bytes(), p.stat().st_mtime_ns)
    return out


def ultimas(t, n=3):
    return " | ".join([l for l in (t or "").splitlines() if l.strip()][-n:])


# ---------- el «D» de P59 con un proyecto de desarrollo ----------
def dev_a_mano(faltan=()):
    """Los datos de desarrollo de ventas--portal escritos a mano, con la forma del encargo: dos fases cerradas (F1, F2),
    una en curso (F3: P03 unida y P04 en curso, del seguimiento del 2026-11-20) y una pendiente (F4: P05 sin estado).
    Con faltan, el diseño es de antes de 2.0.0: sin esas partes."""
    diseno = {"objetivo": P05.OBJETIVO, "alcance": list(ALCANCE), "no_entra": NO_ENTRA,
              "como_funciona": list(P05.PASOS), "reglas": copy.deepcopy(P05.REGLAS), "abierto": list(ABIERTO),
              "faltan": list(faltan)}
    if "Alcance" in faltan:
        diseno["alcance"], diseno["no_entra"] = [], ""
    if "Lo que está abierto" in faltan:
        diseno["abierto"] = []
    fase = lambda i, n, e, ps: {"id": i, "nombre": n, "estado": e, "piezas": ps, "version": "1.0.0"}
    pieza = lambda i, n, f, e, fe: {"id": i, "nombre": n, "fase": f, "estado": e, "fecha_estado": fe, "escenarios": []}
    return {
        "fuentes": {"diseno": {"ruta": P05.DISENO, "actualizado": "2026-11-15"},
                    "plan": {"ruta": P05.PLAN, "actualizado": "2026-11-18"},
                    "seguimiento": {"ruta": P05.SEGUIMIENTO, "fecha": FECHA_SEGUIMIENTO}},
        "diseno": diseno,
        "prototipos": [dict(PROTO_URL), dict(PROTO_RUTA)],
        "plan": {"fases": [fase("F1", "Base", "cerrada", ["P01"]), fase("F2", "Catálogo", "cerrada", ["P02"]),
                           fase("F3", "Pedidos", "en curso", ["P03", "P04"]), fase("F4", "Envíos", "pendiente", ["P05"])],
                 "piezas": [pieza("P01", "Raíz del proyecto", "F1", "unida", "2026-10-01"),
                            pieza("P02", "Lista de productos", "F2", "unida", "2026-11-01"),
                            pieza("P03", "Carrito", "F3", "unida", FECHA_SEGUIMIENTO),
                            pieza("P04", "Pago en línea", "F3", "en curso", FECHA_SEGUIMIENTO),
                            pieza("P05", "Aviso de envío", "F4", None, None)]},
        "avisos": []}


FECHA_SEGUIMIENTO = "2026-11-20"
ESTADOS_A_MANO = {"P03": "unida", "P04": "en curso", "P05": ""}


def d_con_desarrollo(dev=None, con_clave=True):
    """El «D» de P59 con ventas--portal (desarrollo: true) en el área ventas; D.desarrollo = {ventas--portal: dev}.
    dev None: sin entrada para el proyecto (los datos aún no llegan). con_clave False: D sin «desarrollo»."""
    D = P59.muestra()
    D["areas"][0]["proyectos"].append(PORTAL_ID)
    D["proyectos"].append({
        "id": PORTAL_ID, "area": "ventas", "slug": "portal", "nombre": "Portal",
        "objetivo": "Que los clientes hagan sus pedidos en línea.", "dueno": "Ana Prueba",
        "pasos": [{"texto": "Revisar el pago en línea", "fecha": "2026-12-08"}],
        "en_corto": "2026-12-01 · Pedidos en curso.", "decisiones": [],
        "sesiones": [{"fecha": "2026-12-01", "titulo": "Pago en línea", "avances": "Se probó el cobro.", "quien": "Ana Prueba"}],
        "entregables": [], "que_hay": {"taller": {"borrador": 0, "vigente": 0, "reemplazado": 0, "otros": 0}},
        "escribe": True, "cerrado": False, "desarrollo": True, "ultima_sesion": "2026-12-01"})
    if con_clave:
        D["desarrollo"] = {} if dev is None else {PORTAL_ID: dev}
    return D


# ---------- leer el HTML de la página ----------
def con_etiqueta(h, atributo):
    """[(etiqueta, atributos, texto)] de los elementos de h que llevan ese atributo."""
    p = P59._Elementos(atributo)
    p.feed(h)
    p.close()
    return [(e["tag"], e["attrs"], P59.limpio("".join(e["texto"]))) for e in p.hallados]


def sin_dibujo_ni_pestanas(problemas, que, h):
    if re.search(r"<svg\b", h, re.I):
        problemas.append(f"{que} trae un <svg>: hay un dibujo dentro de la página")
    if re.search(r"""role\s*=\s*["']?tab(list)?\b""", h):
        problemas.append(f"{que} trae role=\"tab\" o role=\"tablist\": quedan pestañas")


def lis(h):
    return [P59.texto(m.group(1)) for m in re.finditer(r"<li\b[^>]*>(.*?)</li\s*>", h, re.S | re.I)]


def vacias(h):
    """Las listas vacías de h (<ul></ul>, <ol></ol>)."""
    return re.findall(r"<(ul|ol)\b[^>]*>\s*</\1\s*>", h, re.I)


def revisa_datos(d, problemas):
    """El lado del generador: lo de «Qué es», los prototipos y el plan con el último seguimiento."""
    dis = P05.saca(d, "diseno") or {}
    P05.igual(problemas, "diseno.objetivo", dis.get("objetivo"), P05.OBJETIVO)
    P05.igual(problemas, "diseno.alcance", dis.get("alcance"), ALCANCE)
    if NO_ENTRA not in str(dis.get("no_entra")):
        problemas.append(f"diseno.no_entra es {json.dumps(dis.get('no_entra'), ensure_ascii=False)}, no trae «{NO_ENTRA}»")
    P05.igual(problemas, "diseno.como_funciona", dis.get("como_funciona"), P05.PASOS)
    P05.igual(problemas, "diseno.reglas", dis.get("reglas"), P05.REGLAS)
    P05.igual(problemas, "diseno.abierto", dis.get("abierto"), ABIERTO)
    faltan = dis.get("faltan")
    if not isinstance(faltan, list):
        problemas.append(f"diseno.faltan es {json.dumps(faltan, ensure_ascii=False)}, no una lista")
    elif any(("Alcance" in str(x) or "abierto" in str(x)) for x in faltan):
        problemas.append(f"diseno.faltan nombra partes que el diseño sí tiene: {json.dumps(faltan, ensure_ascii=False)}")
    protos = P05.saca(d, "prototipos")
    for esperado in (PROTO_URL, PROTO_RUTA):
        if not isinstance(protos, list) or esperado not in protos:
            problemas.append(f"prototipos es {json.dumps(protos, ensure_ascii=False)[:200]}, sin "
                             f"{json.dumps(esperado, ensure_ascii=False)}")
    P05.igual(problemas, "fuentes.seguimiento.fecha", P05.saca(d, "fuentes", "seguimiento", "fecha"), P05.FECHA_ULTIMO)
    P05.igual(problemas, "las fases y su estado", [(P05.saca(f, "id"), P05.saca(f, "estado"))
                                                    for f in P05.saca(d, "plan", "fases") or []],
              [("F1", "en curso"), ("F2", "pendiente")])
    vistas = P05.por_clave(P05.saca(d, "plan", "piezas"), "id")
    for pid, estado in P05.ULTIMO.items():
        P05.igual(problemas, f"el estado de {pid}", vistas.get(pid, {}).get("estado"), estado)
        P05.igual(problemas, f"la fecha del estado de {pid}", vistas.get(pid, {}).get("fecha_estado"), P05.FECHA_ULTIMO)


def revisa_pagina(h, problemas, que):
    """La página de un proyecto de desarrollo con los datos de dev_a_mano()."""
    P59.orden(problemas, que, h, P59.H_PROYECTO + H_DESARROLLO)   # las tres, después de «Últimas sesiones»
    sin_dibujo_ni_pestanas(problemas, que, h)
    if any(t not in [x for x, _, _ in P59.titulos(h)] for t in H_DESARROLLO):
        return   # sin sus secciones no hay qué mirar dentro: ya lo dijo orden()
    # «Qué es»
    q = P59.seccion(h, "Qué es")
    tq = P59.texto(q)
    for t in [P05.OBJETIVO] + P05.PASOS + [r["regla"] for r in P05.REGLAS] + ABIERTO:
        if t not in tq:
            problemas.append(f"«Qué es» no trae «{t}»")
    items = lis(q)
    for t in ALCANCE:
        if not any(t in i for i in items):
            problemas.append(f"«Qué es» no trae el punto del alcance «{t}» como <li>")
    # «Prototipos»: uno por prototipo; el de url, un enlace que abre fuera
    protos = {a.get("data-proto"): (tag, a) for tag, a, _ in con_etiqueta(P59.seccion(h, "Prototipos"), "data-proto")}
    for p in (PROTO_URL, PROTO_RUTA):
        if p["nombre"] not in protos:
            problemas.append(f"«Prototipos» no tiene un elemento data-proto=\"{p['nombre']}\" (tiene {sorted(protos)})")
    if PROTO_URL["nombre"] in protos:
        tag, a = protos[PROTO_URL["nombre"]]
        if tag != "a" or a.get("href") != PROTO_URL["url"] or a.get("target") != "_blank" or "noopener" not in (a.get("rel") or "").split():
            problemas.append(f"el prototipo «{PROTO_URL['nombre']}» es <{tag} {a}>, no un <a href=\"{PROTO_URL['url']}\" "
                             "target=\"_blank\" rel=\"noopener\">")
    # «Fases y piezas»
    f = P59.seccion(h, "Fases y piezas")
    primera = f.find("data-fase")
    fecha = f.find(FECHA_SEGUIMIENTO)
    if fecha < 0 or (primera >= 0 and fecha > primera):
        problemas.append(f"«Fases y piezas» no dice la fecha del seguimiento ({FECHA_SEGUIMIENTO}) en su cabecera, antes de las fases")
    fases = {a.get("data-fase"): t for _, a, t in con_etiqueta(f, "data-fase")}
    if sorted(fases) != ["F3", "F4"]:
        problemas.append(f"«Fases y piezas» trae data-fase {sorted(fases)}, no las dos sin cerrar [F3, F4]")
    if "F3" in fases and not re.search(r"(?<!\d)[0-2] de 2 entregadas", fases["F3"]):
        problemas.append(f"la fase F3 no dice «<n> de 2 entregadas»: «{fases['F3'][:120]}»")
    if "F4" in fases and not re.search(r"(?<!\d)0 de 1 entregadas", fases["F4"]):
        problemas.append(f"la fase F4 no dice «0 de 1 entregadas»: «{fases['F4'][:120]}»")
    cerradas = [a.get("data-fases-cerradas") for _, a, _ in con_etiqueta(f, "data-fases-cerradas")]
    if cerradas != ["2"]:
        problemas.append(f"las dos fases cerradas no se juntan en un elemento data-fases-cerradas=\"2\" (hay {cerradas})")
    piezas = {a.get("data-pieza"): a.get("data-estado") for _, a, _ in con_etiqueta(f, "data-pieza")}
    for pid, estado in ESTADOS_A_MANO.items():
        if pid not in piezas:
            problemas.append(f"«Fases y piezas» no tiene data-pieza=\"{pid}\"")
        elif piezas[pid] != estado:
            problemas.append(f"data-pieza=\"{pid}\" lleva data-estado={json.dumps(piezas[pid])}, no {json.dumps(estado)}")
    for pid in ("P01", "P02"):
        if pid in piezas:
            problemas.append(f"«Fases y piezas» lista {pid}, de una fase cerrada")


def escenarios(inf):
    problemas = []
    # el lado del generador
    r = raiz(CAMBIOS_DISENO, ARCHIVOS_DISENO)
    d = datos_de_desarrollo(*generar_en(r), problemas)
    if d is not None:
        revisa_datos(d, problemas)
    # un diseño de antes de 2.0.0 (la muestra tal cual: sin «Alcance» ni «Lo que está abierto»): lo nombra «faltan»
    d0 = datos_de_desarrollo(*generar_en(raiz()), problemas)
    if d0 is not None:
        faltan = P05.saca(d0, "diseno", "faltan")
        for parte in ("Alcance", "Lo que está abierto"):
            if not isinstance(faltan, list) or not any(parte in str(x) for x in faltan):
                problemas.append(f"con un diseño sin «{parte}», diseno.faltan es {json.dumps(faltan, ensure_ascii=False)}: no la nombra")
        P05.igual(problemas, "diseno.objetivo (diseño de antes)", P05.saca(d0, "diseno", "objetivo"), P05.OBJETIVO)
    # el lado de la página
    for ver in ([], [{"todo": False, "docs": "vigentes"}]):
        h = P59.html_de("paginaProyecto", [d_con_desarrollo(dev_a_mano()), PORTAL_ID] + ver, problemas)
        if h is None:
            break
        revisa_pagina(h, problemas, "la página de ventas--portal" + (" (con ver)" if ver else ""))
    # un diseño de antes: lo que tiene, una línea que nombra lo que falta, nada vacío
    h = P59.html_de("paginaProyecto", [d_con_desarrollo(dev_a_mano(("Alcance", "Lo que está abierto"))), PORTAL_ID],
                    problemas)
    if h is not None:
        q = P59.seccion(h, "Qué es")
        tq = P59.texto(q)
        if "Qué es" not in [t for t, _, _ in P59.titulos(h)]:
            problemas.append("con un diseño de antes, la página de ventas--portal no tiene el <h3> «Qué es»")
        elif P05.OBJETIVO not in tq:
            problemas.append("con un diseño de antes, «Qué es» no trae el objetivo")
        for parte in ("Alcance", "Lo que está abierto"):
            n = tq.count(parte)
            if n != 1:
                problemas.append(f"con un diseño sin «{parte}», «Qué es» la dice {n} veces: tiene que nombrarla una vez, "
                                 "en la línea de lo que falta, sin sección vacía")
        if vacias(q):
            problemas.append(f"con un diseño de antes, «Qué es» trae listas vacías: {vacias(q)}")
    # sin los datos aún (D.desarrollo sin el proyecto, o D sin «desarrollo»): una línea de carga y ningún error
    for D, que in ((d_con_desarrollo(None), "sin D.desarrollo[ventas--portal]"),
                   (d_con_desarrollo(None, con_clave=False), "sin D.desarrollo")):
        h = P59.html_de("paginaProyecto", [D, PORTAL_ID], problemas)
        if h is not None:
            P59.orden(problemas, f"la página de ventas--portal {que}", h, P59.H_PROYECTO)
            if con_etiqueta(h, "data-fase") or con_etiqueta(h, "data-pieza"):
                problemas.append(f"la página de ventas--portal {que} trae fases o piezas que no tiene")
    # un proyecto sin «Desarrollo»: nada de esto
    h = P59.html_de("paginaProyecto", [d_con_desarrollo(dev_a_mano()), "ventas--cuentas"], problemas)
    if h is not None:
        ts = [t for t, _, _ in P59.titulos(h)]
        for t in H_DESARROLLO:
            if t in ts:
                problemas.append(f"la página de ventas--cuentas, sin «Desarrollo», trae el <h3> «{t}»")
        if con_etiqueta(h, "data-fase") or con_etiqueta(h, "data-proto"):
            problemas.append("la página de ventas--cuentas, sin «Desarrollo», trae fases o prototipos")
    inf.escenario("The page reads top to bottom (esencial)", problemas)


if __name__ == "__main__":   # los otros P61_* importan de aquí lo común
    flujo.principal("P61", escenarios)
