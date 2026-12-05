#!/usr/bin/env python3
"""P60 · Only whoever administers sees «Carpeta» (esencial) (scenarios approved: Juanjo Jiménez-Alfaro, 2026-12-02, in
the conversation: «Si», with his yes to take the path of each permissions line from its «de quién»: a change of an area
copies «revisa los permisos de <área>», one of the root copies «revisa los permisos»).

- (esencial) Only whoever administers sees «Carpeta». On the board of the account that guia.md says administers, the
  index shows «Carpeta». On another account's board there is no entry and its data carry no «Carpeta». Someone who opens
  that board without being its owner does not see it either. An address to «Carpeta» without the right to see it lands
  on home, without error.

Through two entries: the functions of the «paginas» block of view.html (veCarpeta, indice and destino), run with node as
in P59 over the «D» of P59_home_without_tabs.py extended here (D.owner, D.meta.carpeta, D.permisos and the activity),
and the generator (build_view.py) over a copy of tests/board/root with --cuenta ana@ejemplo.test (administers) and
--cuenta beto@ejemplo.test (does not administer). This file keeps what P60's tests share (the sample «D», how the
generator is run and how what is inside an element is read): the other P60_* import it. That someone who opens the
board without being its owner does not see the entry in the real artifact is left to the verification: here it is
looked at through D.owner.
Usage, from the repository root: python3 -I tests/acceptance/P60_only_the_administrator.py (0 passes, 1 fails, 2 could
not be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from P59_home_without_tabs import *  # noqa: E402,F401,F403  (P59's «D», how the block is run and how the HTML is read)
import P59_home_without_tabs as p59  # noqa: E402

H_FOLDER = ["Personas y acceso", "Permisos en Drive", "Por poner al día", "Actividad por persona", "Actividad por área"]
ADMIN, OTHER = "ana@ejemplo.test", "beto@ejemplo.test"
GUIDE_AREAS = ["ventas", "personas", "operacion", "futura", "legal", "archivo"]   # the table of tests/board/root/guia.md
GUIDE_RESTRICTED = {"personas", "legal"}

# ---------- «Quién es quién» and the table of areas, as the generator leaves them in D.meta.carpeta ----------
NAMES = {"ana@ejemplo.test": "Ana Prueba", "carla@ejemplo.test": "Carla Prueba", "beto@ejemplo.test": "Beto Prueba"}
FOLDER_AREAS = [
    {"slug": "ventas", "nombre": "Ventas", "responde": "Ana Prueba", "colabora": ["Carla Prueba"], "lee": "Todo el equipo",
     "acceso": "Abierta", "detalle": True},
    {"slug": "operacion", "nombre": "Operación", "responde": "Olga Operaciones", "colabora": ["Dani Soporte", "Fede Entregas"],
     "lee": "Todo el equipo de operación", "acceso": "Abierta", "detalle": True},
    {"slug": "personas", "nombre": "Personas", "responde": "Beto Prueba", "colabora": [], "lee": "Ana Prueba y Beto Prueba",
     "acceso": "Restringida", "detalle": True},
    # restricted and the board's account does not read it: none of these texts may show
    {"slug": "legal", "nombre": "Legal", "responde": "Rita Reservada", "colabora": ["Uli Oculto"],
     "lee": "Solo dirección jurídica", "acceso": "Restringida", "detalle": False},
]
HIDDEN = ["Rita Reservada", "Uli Oculto", "Solo dirección jurídica"]
PERSON_NOTICE = "«Quién es quién» no da cuenta a Olga Operaciones"
PERSON_NOTICE_2 = "la cuenta zoe@ejemplo.test no está en «Quién es quién»"
MAINT_NOTICE = "guia.md no dice a qué se dedica la organización"
OUT_ENTRIES = [{"carpeta": "guia.md", "archivos": 0, "de_claude": False, "guia": PERSON_NOTICE, "personas": True},
               {"carpeta": "Claude outputs", "archivos": 2, "de_claude": True, "ultimo": "2026-12-02"},
               {"carpeta": "guia.md", "archivos": 0, "de_claude": False, "guia": MAINT_NOTICE},
               {"carpeta": "guia.md", "archivos": 0, "de_claude": False, "guia": PERSON_NOTICE_2, "personas": True}]

# ---------- meta/permisos: what permissions.py --tablero prints, with «revisado», which the session sets ----------
REVIEWED = "2026-11-28T10:15:00-06:00"
PERMISSIONS = {
    "revisado": REVIEWED, "tipo_unidad": "mi-unidad",
    "cambios": ["Quitar a zoe@ejemplo.test como Editor de ventas/", "Dar Lector a dani@ejemplo.test en operacion/",
                "Quitar el enlace público de la carpeta raíz"],
    "de_quien": ["del área ventas/ (responde Ana Prueba)", "del área operacion/", "de quien administra la carpeta (Ana Prueba)"],
    "comprobar": ["No se pudo mirar legal/: sus «Colabora:» y si está restringido quedan sin revisar.",
                  "La carpeta compartida no dice quién la administra en Drive."]}
COPIES = ["revisa los permisos de ventas", "revisa los permisos de operacion", "revisa los permisos"]

# ---------- what is overdue by more than 14 days (today is 2026-12-03 in P59's sample) ----------
OVERDUE_A, OVERDUE_B = "Revisar los márgenes del tercer trimestre", "Cobrar la factura de octubre"
OVERDUE_C, OVERDUE_D = "Ajustar la lista de distribuidores", "Mandar el reporte de márgenes"
OVERDUE_E = "Cerrar la conciliación de noviembre"                     # 2026-11-18: 15 days, it counts
OVERDUE_MOVED = "Revisar el contrato del almacén"                     # 2026-12-10, the mark «fecha» takes it to 2026-10-15
FOURTEEN = "Llamar al distribuidor del norte"                         # 2026-11-19: exactly 14 days, it does not count
RECENT = "Pedir el estado de cuenta"                                  # 2026-11-25
OLD_DONE = "Archivar las facturas viejas"                             # 2026-10-05, marked done
MOVED_FORWARD = "Renegociar la tarifa del flete"                      # 2026-10-03, the mark «fecha» takes it to 2026-12-20
HEADING = "Fase dos:"                                                 # a heading with an old date
NO_DATE = "Ordenar la carpeta de proveedores"
CLOSED_STEP, RESTRICTED_STEP = "Cerrar la cuenta vieja", "Firmar el contrato reservado"
IN_ORDER = [OVERDUE_A, OVERDUE_MOVED, OVERDUE_B, OVERDUE_C, OVERDUE_D, OVERDUE_E]   # from the oldest to the newest
NOT_SHOWN = [FOURTEEN, RECENT, OLD_DONE, MOVED_FORWARD, HEADING, NO_DATE, CLOSED_STEP, RESTRICTED_STEP]
NOT_SHOWN += [p["texto"] for p in ACCOUNT_STEPS]   # those of ventas--cuentas are overdue by 14 days or less

# ---------- the activity: window from 2026-11-06 to 2026-12-03 (28 days) ----------
WINDOW_DAYS = 28


def ses(date, title, who, wrote=(), published=()):
    return {"fecha": date, "titulo": title, "quien": who, "escribio": list(wrote), "publico": list(published)}


SESSIONS = {
    "ventas--cuentas": [
        ses("2026-12-01", "Revisión de la propuesta", "Ana Prueba", ["notas-propuesta.md", "anexo.md"], ["kit-cuentas.md"]),
        ses("2026-11-20", "Llamada con Cliente Uno", "Ana Prueba", ["llamada.md"]),
        ses("2026-11-20", "Repaso de la tarde", "Ana Prueba"),
        ses("2026-11-06", "Primera sesión de cuentas", "Carla Prueba", ["inicio.md"], ["propuesta-base.md"]),   # 27 days: it counts
        ses("2026-11-05", "Sesión de hace 28 días", "Carla Prueba", ["viejo-1.md", "viejo-2.md"], ["viejo-3.md"]),   # outside
        ses("2026-11-28", "2026-11-28 (tablero)", "Ana Prueba", ["tablero.md"]),          # not a session
        ses("2026-11-29", "Limpieza (mantenimiento)", "Ana Prueba", ["limpieza.md"]),     # not a session
    ],
    "operacion--soporte": [
        ses("2026-12-02", "Tickets de la semana", "Beto Prueba", ["tickets.md"], ["guion-soporte.md"]),
        ses("2026-11-15", "Reparto (tarea)", "Beto Prueba", ["reparto.md"]),               # not a session
        ses("2026-11-12", "Traída de la carpeta vieja (migracion)", "Beto Prueba"),       # not a session
    ],
    "ventas--margenes": [ses("2026-11-10", "Márgenes del trimestre", "Carla Prueba")],
    "ventas--precios": [],
}
DECISIONS = {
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
# what must show: sessions, decisions, written, published and days with a session
BY_PERSON = {"Ana Prueba": {"ses": 3, "dec": 2, "esc": 3, "pub": 1, "dias": 2},
             "Carla Prueba": {"ses": 2, "dec": 1, "esc": 1, "pub": 1, "dias": 2},
             "Beto Prueba": {"ses": 1, "dec": 1, "esc": 1, "pub": 1, "dias": 1}}
BY_AREA = {"ventas": {"ses": 5, "dec": 4, "pub": 2, "mov": 2},
           "operacion": {"ses": 1, "dec": 0, "pub": 1, "mov": 1},
           "personas": {"ses": 0, "dec": 0, "pub": 0, "mov": 0}}


def step(text, date):
    return {"texto": text, "fecha": date}


def sample_p60(owner=True, folder=True, permissions=True):
    """P59's «D» with what P60 adds: D.owner, D.meta.carpeta (if the account administers), D.meta.fuera, D.permisos,
    the sessions and decisions of the window and the overdue steps of ventas--margenes, ventas--viejo and legal--contratos."""
    D = sample()
    D["owner"] = owner
    D["permisos"] = json.loads(json.dumps(PERMISSIONS)) if permissions else None
    D["meta"]["administra"] = "Ana Prueba"
    D["meta"]["fuera"] = json.loads(json.dumps(OUT_ENTRIES))
    if folder:
        D["meta"]["carpeta"] = {"areas": json.loads(json.dumps(FOLDER_AREAS))}   # no accounts (decided by Juanjo, option A)
    margins = {
        "id": "ventas--margenes", "area": "ventas", "slug": "margenes", "nombre": "Márgenes",
        "objetivo": "Cuidar el margen.", "dueno": "Beto Prueba",
        "pasos": [step(HEADING, "2026-10-01"), step(OVERDUE_A, "2026-10-01"), step(OVERDUE_B, "2026-10-20"),
                  step(OVERDUE_C, "2026-11-02"), step(OVERDUE_D, "2026-11-10"), step(OVERDUE_E, "2026-11-18"),
                  step(FOURTEEN, "2026-11-19"), step(RECENT, "2026-11-25"), step(OLD_DONE, "2026-10-05"),
                  step(OVERDUE_MOVED, "2026-12-10"), step(MOVED_FORWARD, "2026-10-03"), step(NO_DATE, None)],
        "en_corto": "2026-11-25 · Revisando márgenes.", "decisiones": [], "sesiones": [], "entregables": [],
        "que_hay": {"taller": {"borrador": 0, "vigente": 0, "reemplazado": 0, "otros": 0}},
        "escribe": False, "cerrado": False, "desarrollo": None, "ultima_sesion": "2026-11-10"}
    old = {
        "id": "ventas--viejo", "area": "ventas", "slug": "viejo", "nombre": "Cuenta vieja", "objetivo": "Cerrada.",
        "dueno": "Ana Prueba", "pasos": [step(CLOSED_STEP, "2026-09-01")], "en_corto": "2026-09-01 · Cerrado.",
        "decisiones": [], "sesiones": [], "entregables": [], "que_hay": {"taller": {}},
        "escribe": True, "cerrado": True, "desarrollo": None, "ultima_sesion": "2026-09-01"}
    contracts = {
        "id": "legal--contratos", "area": "legal", "slug": "contratos", "nombre": "Contratos", "legible": False,
        "restringido": True, "motivo": "restringido", "dueno": "Beto Prueba",
        "pasos": [step(RESTRICTED_STEP, "2026-10-01")], "decisiones": [], "sesiones": [], "entregables": [],
        "escribe": False, "cerrado": False, "desarrollo": None}
    D["proyectos"] += [margins, old, contracts]
    D["areas"][0]["proyectos"] = D["areas"][0]["proyectos"] + ["ventas--margenes", "ventas--viejo"]
    D["areas"].append({"slug": "legal", "nombre": "Legal", "que": "Contratos", "dueno": "Beto Prueba",
                       "proyectos": ["legal--contratos"], "legible": False, "restringido": True, "motivo": "restringido"})
    for p in D["proyectos"]:
        # as the generator leaves them: those already in «sesiones» (the last five) are not repeated in
        # «sesiones_recientes», and the page counts both lists
        all_sessions = json.loads(json.dumps(SESSIONS.get(p["id"], [])))
        already = {(s.get("fecha"), s.get("titulo")) for s in p.get("sesiones") or []}
        p["sesiones"] = [s for s in all_sessions if (s["fecha"], s["titulo"]) in already] + [s for s in p.get("sesiones") or []
                                                                                             if (s.get("fecha"), s.get("titulo")) not in {(x["fecha"], x["titulo"]) for x in all_sessions}]
        p["sesiones_recientes"] = [s for s in all_sessions if (s["fecha"], s["titulo"]) not in already]
        p["decisiones"] = json.loads(json.dumps(DECISIONS.get(p["id"], [])))
    D["cambios"] = [{"tipo": "hecho", "proyecto": "ventas--margenes", "paso": OLD_DONE},
                    {"tipo": "fecha", "proyecto": "ventas--margenes", "paso": OVERDUE_MOVED,
                     "fecha_anterior": "2026-12-10", "fecha_nueva": "2026-10-15"},
                    {"tipo": "fecha", "proyecto": "ventas--margenes", "paso": MOVED_FORWARD,
                     "fecha_anterior": "2026-10-03", "fecha_nueva": "2026-12-20"}]
    return D


# ---------- read what is inside an element ----------
class _Inside(HTMLParser):
    """The elements that carry an attribute, with their attributes and the HTML they hold inside."""

    def __init__(self, h, attribute):
        super().__init__(convert_charrefs=True)
        self.h, self.attribute, self.stack, self.found = h, attribute, [], []
        self.line_starts = [0]
        for l in h.split("\n"):
            self.line_starts.append(self.line_starts[-1] + len(l) + 1)

    def _pos(self):
        line, col = self.getpos()
        return self.line_starts[line - 1] + col

    def handle_starttag(self, tag, attrs):
        if tag in VOID_TAGS:
            if self.attribute in dict(attrs):
                self.found.append((dict(attrs), "", self._pos()))
            return
        tag_end = self._pos() + len(self.get_starttag_text() or "")
        self.stack.append((tag, dict(attrs), tag_end))

    def handle_startendtag(self, tag, attrs):
        if self.attribute in dict(attrs):
            self.found.append((dict(attrs), "", self._pos()))

    def handle_endtag(self, tag):
        for k in range(len(self.stack) - 1, -1, -1):
            if self.stack[k][0] == tag:
                for t, a, begin in self.stack[k:]:
                    if t == tag and self.attribute in a:
                        self.found.append((a, self.h[begin:self._pos()], begin))
                del self.stack[k:]
                return

    def close(self):
        super().close()
        for t, a, begin in self.stack:   # not closed: up to the end
            if self.attribute in a:
                self.found.append((a, self.h[begin:], begin))


def inside(h, attribute):
    """[(attributes, inner html)] of the elements of h that carry that attribute, in the order they start."""
    p = _Inside(h, attribute)
    p.feed(h)
    p.close()
    return [(a, d) for a, d, _ in sorted(p.found, key=lambda x: x[2])]


def folder(D, problems):
    """The HTML of paginaCarpeta(D), or None with the reason."""
    return html_of("paginaCarpeta", [D], problems)


# ---------- the generator over a copy of the sample root ----------
def generate(account, problems, change=None):
    """(meta/estado.json as a dict, output folder) of build_view.py with --cuenta, or (None, None) with the reason."""
    if not GENERATOR.is_file():
        raise flow.Montaje(f"{GENERATOR} is missing")
    if not SAMPLE_ROOT.is_dir():
        raise flow.Montaje(f"the sample root {SAMPLE_ROOT} is missing")
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="aceptacion-p60-raiz-"))
    atexit.register(shutil.rmtree, tmp, True)
    root = tmp / "raiz"
    shutil.copytree(str(SAMPLE_ROOT), str(root))
    guide = (root / "guia.md").read_text(encoding="utf-8")
    if "Administra la carpeta: Ana Prueba" not in guide:
        raise flow.Montaje("the sample root no longer says «Administra la carpeta: Ana Prueba» in guia.md")
    if change:
        change(root)
    output = tmp / "salida"
    r = subprocess.run([sys.executable, "-I", str(GENERATOR), str(root), str(output), "--version", "prueba", "--cuenta", account],
                       cwd=str(REPO), stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                       text=True, errors="replace", timeout=300)
    state = output / "meta" / "estado.json"
    if r.returncode != 0 or not state.is_file():
        problems.append(f"the generator with --cuenta {account} exited with {r.returncode} without meta/estado.json: {r.stdout.strip()[-300:]}")
        return None, None
    return json.loads(state.read_text(encoding="utf-8")), output


def folder_data(o, path=""):
    """The paths of o where there is a key «carpeta» with data (an object or a list), not a folder's name."""
    hits = []
    if isinstance(o, dict):
        for k, v in o.items():
            if k == "carpeta" and isinstance(v, (dict, list)):
                hits.append(path + "/carpeta")
            hits += folder_data(v, path + "/" + str(k))
    elif isinstance(o, list):
        for i, v in enumerate(o):
            hits += folder_data(v, path + f"[{i}]")
    return hits


def is_folder_entry(at, t):
    # its name in the index is «Mantenimiento y actividad» since Juanjo's third round of comments on the board (2026-12-04;
    # «Mantenimiento y uso» in the second); the page and its address stay those of «Carpeta»
    return at.get("data-go") == "carpeta" and "Mantenimiento y actividad" in t


def scenarios(inf):
    problems = []
    cases = [("owner, administers", sample_p60(), True),
             ("not the owner, administers", sample_p60(owner=False), False),
             ("owner, does not administer", sample_p60(folder=False), False),
             ("no owner, does not administer", {k: v for k, v in sample_p60(folder=False).items() if k != "owner"}, False)]
    for name, D, sees in cases:
        before = len(problems)
        v = run_js("veCarpeta", [D], problems)
        if len(problems) > before:
            problems[-1] = f"veCarpeta(D) ({name}) failed: {problems[-1]}"
            if "has no block" in problems[-1]:
                break
        elif v is not sees:
            problems.append(f"veCarpeta(D) ({name}) gives {json.dumps(v)}, not {json.dumps(sees)}")
        i = html_of("indice", [D, ""], problems)
        if i is not None:
            entries = [t for at, t in elements(i, "data-go") if is_folder_entry(at, t)]
            if sees and len(entries) != 1:
                problems.append(f"the index ({name}) has {len(entries)} buttons data-go=\"carpeta\" «Carpeta» (it must have one)")
            if not sees and any(at.get("data-go") == "carpeta" for at, _ in elements(i, "data-go")):
                problems.append(f"the index ({name}) has the entry data-go=\"carpeta\" without the right to see it")
        for h in ("carpeta", "#carpeta"):
            before = len(problems)
            r = run_js("destino", [h, D], problems)
            if len(problems) > before:
                problems[-1] = f"destino(«{h}») ({name}) failed: {problems[-1]}"
                continue
            expected = {"nivel": "carpeta" if sees else "inicio", "id": None}
            if not isinstance(r, dict) or r.get("nivel") != expected["nivel"] or r.get("id") is not None:
                problems.append(f"destino(«{h}») ({name}) gives {json.dumps(r, ensure_ascii=False)[:100]}, not {json.dumps(expected)}")
    # the generator: the account that administers carries «carpeta»; another account, nothing
    e, _ = generate(ADMIN, problems)
    if e is not None and not isinstance(e.get("carpeta"), dict):
        problems.append(f"with --cuenta {ADMIN}, which administers, meta/estado.json does not bring «carpeta» as an object "
                        f"(it brings {json.dumps(e.get('carpeta'), ensure_ascii=False)[:80]})")
    e, output = generate(OTHER, problems)
    if e is not None:
        if "carpeta" in e:
            problems.append(f"with --cuenta {OTHER}, which does not administer, meta/estado.json brings «carpeta»")
        for f in sorted(output.rglob("*.json")):
            try:
                hits = folder_data(json.loads(f.read_text(encoding="utf-8")))
            except ValueError:
                continue
            if hits:
                problems.append(f"with --cuenta {OTHER}, {f.relative_to(output)} brings «carpeta» data in {hits[:3]}")
    inf.escenario("Only whoever administers sees «Carpeta» (esencial)", problems)


if __name__ == "__main__":   # the other P60_* import what they share from here
    flow.principal("P60", scenarios)
