#!/usr/bin/env python3
"""P60 · Only whoever administers sees «Carpeta» (esencial) (escenarios aprobados: Juanjo Jiménez-Alfaro, 2026-12-02, en
la conversación: «Si», con su sí a tomar la ruta de cada línea de permisos de su «de quién»: un cambio de un área copia
«revisa los permisos de <área>», uno de la raíz copia «revisa los permisos»).

- (esencial) Only whoever administers sees «Carpeta». On the board of the account that guia.md says administers, the
  index shows «Carpeta». On another account's board there is no entry and its data carry no «Carpeta». Someone who opens
  that board without being its owner does not see it either. An address to «Carpeta» without the right to see it lands
  on home, without error.

Por dos entradas: las funciones del bloque «paginas» de vista.html (veCarpeta, indice y destino), corridas con node como
en P59 sobre el «D» de P59_inicio_sin_pestanas.py ampliado aquí (D.owner, D.meta.carpeta, D.permisos y la actividad), y el
generador (generar_vista.py) sobre una copia de pruebas/tablero/raiz con --cuenta ana@ejemplo.test (administra) y
--cuenta beto@ejemplo.test (no administra). Este archivo guarda lo común de las pruebas de P60 (el «D» de muestra, cómo se
corre el generador y cómo se lee lo que hay dentro de un elemento): los otros P60_* lo importan. Que alguien que abre el
tablero sin ser su dueño no vea la entrada en el artefacto real queda para la verificación: aquí se mira por D.owner.
Uso, desde la raíz del repositorio: python3 -I pruebas/aceptacion/P60_solo_quien_administra.py (0 pasa, 1 falla, 2 no se montó).
"""
import pathlib, sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from P59_inicio_sin_pestanas import *  # noqa: E402,F401,F403  (el «D» de P59, cómo se corre el bloque y cómo se lee el HTML)
import P59_inicio_sin_pestanas as p59  # noqa: E402

H_CARPETA = ["Personas y acceso", "Permisos en Drive", "Por poner al día", "Por persona", "Por área"]
ADMIN, OTRA = "ana@ejemplo.test", "beto@ejemplo.test"
AREAS_GUIA = ["ventas", "personas", "operacion", "futura", "legal", "archivo"]   # la tabla de pruebas/tablero/raiz/guia.md
RESTRINGIDAS_GUIA = {"personas", "legal"}

# ---------- «Quién es quién» y la tabla de áreas, como las deja el generador en D.meta.carpeta ----------
NOMBRES = {"ana@ejemplo.test": "Ana Prueba", "carla@ejemplo.test": "Carla Prueba", "beto@ejemplo.test": "Beto Prueba"}
CARPETA_AREAS = [
    {"slug": "ventas", "nombre": "Ventas", "responde": "Ana Prueba", "colabora": ["Carla Prueba"], "lee": "Todo el equipo",
     "acceso": "Abierta", "detalle": True},
    {"slug": "operacion", "nombre": "Operación", "responde": "Olga Operaciones", "colabora": ["Dani Soporte", "Fede Entregas"],
     "lee": "Todo el equipo de operación", "acceso": "Abierta", "detalle": True},
    {"slug": "personas", "nombre": "Personas", "responde": "Beto Prueba", "colabora": [], "lee": "Ana Prueba y Beto Prueba",
     "acceso": "Restringida", "detalle": True},
    # restringida y la cuenta del tablero no la lee: ninguno de estos textos puede salir
    {"slug": "legal", "nombre": "Legal", "responde": "Rita Reservada", "colabora": ["Uli Oculto"],
     "lee": "Solo dirección jurídica", "acceso": "Restringida", "detalle": False},
]
OCULTOS = ["Rita Reservada", "Uli Oculto", "Solo dirección jurídica"]
AVISO_PERSONA = "«Quién es quién» no da cuenta a Olga Operaciones"
AVISO_PERSONA_2 = "la cuenta zoe@ejemplo.test no está en «Quién es quién»"
AVISO_MANT = "guia.md no dice a qué se dedica la organización"
FUERA = [{"carpeta": "guia.md", "archivos": 0, "de_claude": False, "guia": AVISO_PERSONA, "personas": True},
         {"carpeta": "Claude outputs", "archivos": 2, "de_claude": True, "ultimo": "2026-12-02"},
         {"carpeta": "guia.md", "archivos": 0, "de_claude": False, "guia": AVISO_MANT},
         {"carpeta": "guia.md", "archivos": 0, "de_claude": False, "guia": AVISO_PERSONA_2, "personas": True}]

# ---------- meta/permisos: lo que imprime permisos.py --tablero, con «revisado» que pone la sesión ----------
REVISADO = "2026-11-28T10:15:00-06:00"
PERMISOS = {
    "revisado": REVISADO, "tipo_unidad": "mi-unidad",
    "cambios": ["Quitar a zoe@ejemplo.test como Editor de ventas/", "Dar Lector a dani@ejemplo.test en operacion/",
                "Quitar el enlace público de la carpeta raíz"],
    "de_quien": ["del área ventas/ (responde Ana Prueba)", "del área operacion/", "de quien administra la carpeta (Ana Prueba)"],
    "comprobar": ["No se pudo mirar legal/: sus «Colabora:» y si está restringido quedan sin revisar.",
                  "La carpeta compartida no dice quién la administra en Drive."]}
COPIAS = ["revisa los permisos de ventas", "revisa los permisos de operacion", "revisa los permisos"]

# ---------- lo vencido hace más de 14 días (hoy es 2026-12-03 en la muestra de P59) ----------
VENCIDO_A, VENCIDO_B = "Revisar los márgenes del tercer trimestre", "Cobrar la factura de octubre"
VENCIDO_C, VENCIDO_D = "Ajustar la lista de distribuidores", "Mandar el reporte de márgenes"
VENCIDO_E = "Cerrar la conciliación de noviembre"                     # 2026-11-18: 15 días, entra
VENCIDO_MOVIDO = "Revisar el contrato del almacén"                    # 2026-12-10, la marca «fecha» lo lleva a 2026-10-15
CATORCE = "Llamar al distribuidor del norte"                          # 2026-11-19: justo 14 días, no entra
RECIENTE = "Pedir el estado de cuenta"                                # 2026-11-25
HECHO_VIEJO = "Archivar las facturas viejas"                          # 2026-10-05, marcado hecho
MOVIDO_ADELANTE = "Renegociar la tarifa del flete"                    # 2026-10-03, la marca «fecha» lo lleva a 2026-12-20
ENCABEZADO = "Fase dos:"                                              # un encabezado con fecha vieja
SIN_FECHA = "Ordenar la carpeta de proveedores"
CERRADO_PASO, RESTRINGIDO_PASO = "Cerrar la cuenta vieja", "Firmar el contrato reservado"
EN_ORDEN = [VENCIDO_A, VENCIDO_MOVIDO, VENCIDO_B, VENCIDO_C, VENCIDO_D, VENCIDO_E]   # del más viejo al más nuevo
NO_SALEN = [CATORCE, RECIENTE, HECHO_VIEJO, MOVIDO_ADELANTE, ENCABEZADO, SIN_FECHA, CERRADO_PASO, RESTRINGIDO_PASO]
NO_SALEN += [p["texto"] for p in PASOS_CUENTAS]   # los de ventas--cuentas vencen hace 14 días o menos

# ---------- la actividad: ventana del 2026-11-06 al 2026-12-03 (28 días) ----------
VENTANA_DIAS = 28


def ses(fecha, titulo, quien, escribio=(), publico=()):
    return {"fecha": fecha, "titulo": titulo, "quien": quien, "escribio": list(escribio), "publico": list(publico)}


SESIONES = {
    "ventas--cuentas": [
        ses("2026-12-01", "Revisión de la propuesta", "Ana Prueba", ["notas-propuesta.md", "anexo.md"], ["kit-cuentas.md"]),
        ses("2026-11-20", "Llamada con Cliente Uno", "Ana Prueba", ["llamada.md"]),
        ses("2026-11-20", "Repaso de la tarde", "Ana Prueba"),
        ses("2026-11-06", "Primera sesión de cuentas", "Carla Prueba", ["inicio.md"], ["propuesta-base.md"]),   # 27 días: entra
        ses("2026-11-05", "Sesión de hace 28 días", "Carla Prueba", ["viejo-1.md", "viejo-2.md"], ["viejo-3.md"]),   # fuera
        ses("2026-11-28", "2026-11-28 (tablero)", "Ana Prueba", ["tablero.md"]),          # no es una sesión
        ses("2026-11-29", "Limpieza (mantenimiento)", "Ana Prueba", ["limpieza.md"]),     # no es una sesión
    ],
    "operacion--soporte": [
        ses("2026-12-02", "Tickets de la semana", "Beto Prueba", ["tickets.md"], ["guion-soporte.md"]),
        ses("2026-11-15", "Reparto (tarea)", "Beto Prueba", ["reparto.md"]),               # no es una sesión
        ses("2026-11-12", "Traída de la carpeta vieja (migracion)", "Beto Prueba"),       # no es una sesión
    ],
    "ventas--margenes": [ses("2026-11-10", "Márgenes del trimestre", "Carla Prueba")],
    "ventas--precios": [],
}
DECISIONES = {
    "ventas--cuentas": [{"fecha": "2026-11-30", "titulo": DECISION, "decidio": "Ana Prueba", "afecta": "ventas/cuentas"},
                        {"fecha": "2026-11-20", "titulo": "Cliente Uno entra por la propuesta base", "decidio": "Ana Prueba",
                         "afecta": "ventas/cuentas"},
                        {"fecha": "2026-11-10", "titulo": "Se cotiza en pesos", "decidio": "Carla Prueba",
                         "afecta": "ventas/cuentas"},
                        {"fecha": "2026-11-05", "titulo": "Decisión de hace 28 días", "decidio": "Ana Prueba",
                         "afecta": "ventas/cuentas"}],
    "ventas--margenes": [{"fecha": "2026-11-25", "titulo": "El margen mínimo es 20 %", "decidio": "Beto Prueba",
                          "afecta": "ventas/margenes"}],
}
# lo que tiene que salir: sesiones, decisiones, escritos, publicados y días con sesión
POR_PERSONA = {"Ana Prueba": {"ses": 3, "dec": 2, "esc": 3, "pub": 1, "dias": 2},
               "Carla Prueba": {"ses": 2, "dec": 1, "esc": 1, "pub": 1, "dias": 2},
               "Beto Prueba": {"ses": 1, "dec": 1, "esc": 1, "pub": 1, "dias": 1}}
POR_AREA = {"ventas": {"ses": 5, "dec": 4, "pub": 2, "mov": 2},
            "operacion": {"ses": 1, "dec": 0, "pub": 1, "mov": 1},
            "personas": {"ses": 0, "dec": 0, "pub": 0, "mov": 0}}


def paso(texto, fecha):
    return {"texto": texto, "fecha": fecha}


def muestra_p60(owner=True, carpeta=True, permisos=True):
    """El «D» de P59 con lo que añade P60: D.owner, D.meta.carpeta (si la cuenta administra), D.meta.fuera, D.permisos,
    las sesiones y decisiones de la ventana y los pasos vencidos de ventas--margenes, ventas--viejo y legal--contratos."""
    D = muestra()
    D["owner"] = owner
    D["permisos"] = json.loads(json.dumps(PERMISOS)) if permisos else None
    D["meta"]["administra"] = "Ana Prueba"
    D["meta"]["fuera"] = json.loads(json.dumps(FUERA))
    if carpeta:
        D["meta"]["carpeta"] = {"areas": json.loads(json.dumps(CARPETA_AREAS))}   # sin cuentas (decidido por Juanjo, opción A)
    margenes = {
        "id": "ventas--margenes", "area": "ventas", "slug": "margenes", "nombre": "Márgenes",
        "objetivo": "Cuidar el margen.", "dueno": "Beto Prueba",
        "pasos": [paso(ENCABEZADO, "2026-10-01"), paso(VENCIDO_A, "2026-10-01"), paso(VENCIDO_B, "2026-10-20"),
                  paso(VENCIDO_C, "2026-11-02"), paso(VENCIDO_D, "2026-11-10"), paso(VENCIDO_E, "2026-11-18"),
                  paso(CATORCE, "2026-11-19"), paso(RECIENTE, "2026-11-25"), paso(HECHO_VIEJO, "2026-10-05"),
                  paso(VENCIDO_MOVIDO, "2026-12-10"), paso(MOVIDO_ADELANTE, "2026-10-03"), paso(SIN_FECHA, None)],
        "en_corto": "2026-11-25 · Revisando márgenes.", "decisiones": [], "sesiones": [], "entregables": [],
        "que_hay": {"taller": {"borrador": 0, "vigente": 0, "reemplazado": 0, "otros": 0}},
        "escribe": False, "cerrado": False, "desarrollo": None, "ultima_sesion": "2026-11-10"}
    viejo = {
        "id": "ventas--viejo", "area": "ventas", "slug": "viejo", "nombre": "Cuenta vieja", "objetivo": "Cerrada.",
        "dueno": "Ana Prueba", "pasos": [paso(CERRADO_PASO, "2026-09-01")], "en_corto": "2026-09-01 · Cerrado.",
        "decisiones": [], "sesiones": [], "entregables": [], "que_hay": {"taller": {}},
        "escribe": True, "cerrado": True, "desarrollo": None, "ultima_sesion": "2026-09-01"}
    contratos = {
        "id": "legal--contratos", "area": "legal", "slug": "contratos", "nombre": "Contratos", "legible": False,
        "restringido": True, "motivo": "restringido", "dueno": "Beto Prueba",
        "pasos": [paso(RESTRINGIDO_PASO, "2026-10-01")], "decisiones": [], "sesiones": [], "entregables": [],
        "escribe": False, "cerrado": False, "desarrollo": None}
    D["proyectos"] += [margenes, viejo, contratos]
    D["areas"][0]["proyectos"] = D["areas"][0]["proyectos"] + ["ventas--margenes", "ventas--viejo"]
    D["areas"].append({"slug": "legal", "nombre": "Legal", "que": "Contratos", "dueno": "Beto Prueba",
                       "proyectos": ["legal--contratos"], "legible": False, "restringido": True, "motivo": "restringido"})
    for p in D["proyectos"]:
        # como las deja el generador: las que ya van en «sesiones» (las cinco últimas) no se repiten en «sesiones_recientes»,
        # y la página cuenta las dos listas
        todas = json.loads(json.dumps(SESIONES.get(p["id"], [])))
        ya = {(s.get("fecha"), s.get("titulo")) for s in p.get("sesiones") or []}
        p["sesiones"] = [s for s in todas if (s["fecha"], s["titulo"]) in ya] + [s for s in p.get("sesiones") or []
                                                                                 if (s.get("fecha"), s.get("titulo")) not in {(x["fecha"], x["titulo"]) for x in todas}]
        p["sesiones_recientes"] = [s for s in todas if (s["fecha"], s["titulo"]) not in ya]
        p["decisiones"] = json.loads(json.dumps(DECISIONES.get(p["id"], [])))
    D["cambios"] = [{"tipo": "hecho", "proyecto": "ventas--margenes", "paso": HECHO_VIEJO},
                    {"tipo": "fecha", "proyecto": "ventas--margenes", "paso": VENCIDO_MOVIDO,
                     "fecha_anterior": "2026-12-10", "fecha_nueva": "2026-10-15"},
                    {"tipo": "fecha", "proyecto": "ventas--margenes", "paso": MOVIDO_ADELANTE,
                     "fecha_anterior": "2026-10-03", "fecha_nueva": "2026-12-20"}]
    return D


# ---------- leer lo que hay dentro de un elemento ----------
class _Dentro(HTMLParser):
    """Los elementos que llevan un atributo, con sus atributos y el HTML que tienen dentro."""

    def __init__(self, h, atributo):
        super().__init__(convert_charrefs=True)
        self.h, self.atributo, self.pila, self.hallados = h, atributo, [], []
        self.inicios = [0]
        for l in h.split("\n"):
            self.inicios.append(self.inicios[-1] + len(l) + 1)

    def _pos(self):
        linea, col = self.getpos()
        return self.inicios[linea - 1] + col

    def handle_starttag(self, tag, attrs):
        if tag in VACIOS:
            if self.atributo in dict(attrs):
                self.hallados.append((dict(attrs), "", self._pos()))
            return
        fin_etiqueta = self._pos() + len(self.get_starttag_text() or "")
        self.pila.append((tag, dict(attrs), fin_etiqueta))

    def handle_startendtag(self, tag, attrs):
        if self.atributo in dict(attrs):
            self.hallados.append((dict(attrs), "", self._pos()))

    def handle_endtag(self, tag):
        for k in range(len(self.pila) - 1, -1, -1):
            if self.pila[k][0] == tag:
                for t, a, ini in self.pila[k:]:
                    if t == tag and self.atributo in a:
                        self.hallados.append((a, self.h[ini:self._pos()], ini))
                del self.pila[k:]
                return

    def close(self):
        super().close()
        for t, a, ini in self.pila:   # sin cerrar: hasta el final
            if self.atributo in a:
                self.hallados.append((a, self.h[ini:], ini))


def dentro(h, atributo):
    """[(atributos, html de dentro)] de los elementos de h que llevan ese atributo, en el orden en que empiezan."""
    p = _Dentro(h, atributo)
    p.feed(h)
    p.close()
    return [(a, d) for a, d, _ in sorted(p.hallados, key=lambda x: x[2])]


def carpeta(D, problemas):
    """El HTML de paginaCarpeta(D), o None con el porqué."""
    return html_de("paginaCarpeta", [D], problemas)


# ---------- el generador sobre una copia de la raíz de muestra ----------
def generar(cuenta, problemas, cambiar=None):
    """(meta/estado.json como dict, carpeta de salida) de generar_vista.py con --cuenta, o (None, None) con el porqué."""
    if not GENERADOR.is_file():
        raise flujo.Montaje(f"no está {GENERADOR}")
    if not MUESTRA.is_dir():
        raise flujo.Montaje(f"no está la raíz de muestra {MUESTRA}")
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="aceptacion-p60-raiz-"))
    atexit.register(shutil.rmtree, tmp, True)
    raiz = tmp / "raiz"
    shutil.copytree(str(MUESTRA), str(raiz))
    guia = (raiz / "guia.md").read_text(encoding="utf-8")
    if "Administra la carpeta: Ana Prueba" not in guia:
        raise flujo.Montaje("la raíz de muestra ya no dice «Administra la carpeta: Ana Prueba» en guia.md")
    if cambiar:
        cambiar(raiz)
    salida = tmp / "salida"
    r = subprocess.run([sys.executable, "-I", str(GENERADOR), str(raiz), str(salida), "--version", "prueba", "--cuenta", cuenta],
                       cwd=str(REPO), stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                       text=True, errors="replace", timeout=300)
    estado = salida / "meta" / "estado.json"
    if r.returncode != 0 or not estado.is_file():
        problemas.append(f"el generador con --cuenta {cuenta} salió con {r.returncode} sin meta/estado.json: {r.stdout.strip()[-300:]}")
        return None, None
    return json.loads(estado.read_text(encoding="utf-8")), salida


def datos_de_carpeta(o, ruta=""):
    """Las rutas de o donde hay una clave «carpeta» con datos (un objeto o una lista), no el nombre de una carpeta."""
    hay = []
    if isinstance(o, dict):
        for k, v in o.items():
            if k == "carpeta" and isinstance(v, (dict, list)):
                hay.append(ruta + "/carpeta")
            hay += datos_de_carpeta(v, ruta + "/" + str(k))
    elif isinstance(o, list):
        for i, v in enumerate(o):
            hay += datos_de_carpeta(v, ruta + f"[{i}]")
    return hay


def es_entrada_carpeta(at, t):
    return at.get("data-go") == "carpeta" and "Carpeta" in t


def escenarios(inf):
    problemas = []
    casos = [("dueño, administra", muestra_p60(), True),
             ("no es el dueño, administra", muestra_p60(owner=False), False),
             ("dueño, no administra", muestra_p60(carpeta=False), False),
             ("sin owner, no administra", {k: v for k, v in muestra_p60(carpeta=False).items() if k != "owner"}, False)]
    for nombre, D, ve in casos:
        antes = len(problemas)
        v = correr("veCarpeta", [D], problemas)
        if len(problemas) > antes:
            problemas[-1] = f"veCarpeta(D) ({nombre}) falló: {problemas[-1]}"
            if "no trae un bloque" in problemas[-1]:
                break
        elif v is not ve:
            problemas.append(f"veCarpeta(D) ({nombre}) da {json.dumps(v)}, no {json.dumps(ve)}")
        i = html_de("indice", [D, ""], problemas)
        if i is not None:
            entradas = [t for at, t in elementos(i, "data-go") if es_entrada_carpeta(at, t)]
            if ve and len(entradas) != 1:
                problemas.append(f"el índice ({nombre}) trae {len(entradas)} botones data-go=\"carpeta\" «Carpeta» (tiene que traer uno)")
            if not ve and any(at.get("data-go") == "carpeta" for at, _ in elementos(i, "data-go")):
                problemas.append(f"el índice ({nombre}) trae la entrada data-go=\"carpeta\" sin que se pueda ver")
        for h in ("carpeta", "#carpeta"):
            antes = len(problemas)
            r = correr("destino", [h, D], problemas)
            if len(problemas) > antes:
                problemas[-1] = f"destino(«{h}») ({nombre}) falló: {problemas[-1]}"
                continue
            esperado = {"nivel": "carpeta" if ve else "inicio", "id": None}
            if not isinstance(r, dict) or r.get("nivel") != esperado["nivel"] or r.get("id") is not None:
                problemas.append(f"destino(«{h}») ({nombre}) da {json.dumps(r, ensure_ascii=False)[:100]}, no {json.dumps(esperado)}")
    # el generador: la cuenta que administra lleva «carpeta»; otra cuenta, nada
    e, _ = generar(ADMIN, problemas)
    if e is not None and not isinstance(e.get("carpeta"), dict):
        problemas.append(f"con --cuenta {ADMIN}, que administra, meta/estado.json no trae «carpeta» como objeto "
                         f"(trae {json.dumps(e.get('carpeta'), ensure_ascii=False)[:80]})")
    e, salida = generar(OTRA, problemas)
    if e is not None:
        if "carpeta" in e:
            problemas.append(f"con --cuenta {OTRA}, que no administra, meta/estado.json trae «carpeta»")
        for f in sorted(salida.rglob("*.json")):
            try:
                hay = datos_de_carpeta(json.loads(f.read_text(encoding="utf-8")))
            except ValueError:
                continue
            if hay:
                problemas.append(f"con --cuenta {OTRA}, {f.relative_to(salida)} trae datos de «carpeta» en {hay[:3]}")
    inf.escenario("Only whoever administers sees «Carpeta» (esencial)", problemas)


if __name__ == "__main__":   # los otros P60_* importan de aquí lo común
    flujo.principal("P60", escenarios)
