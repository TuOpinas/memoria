#!/usr/bin/env python3
"""P05 · Readers and the design template (scenarios approved: Juanjo Jiménez-Alfaro, 2026-11-23, in the plan).

- A design from the template is read. Given a design made from the template, with «Grupo» in «Datos», «Entidades» in
  «Conceptos» and «Conecta con» in «Componentes» and «Infraestructura», When it is read, Then it returns the
  objective, the steps of «Cómo funciona», the rules, and each entity, concept, component and infrastructure piece with
  its links.
- A plan and its last follow-up are read. Given a plan made from the template and a follow-up with two entries, When
  they are read, Then it returns the phases, the pieces with their scenarios, and each piece's state and the date
  from the newest entry only.
- A table that cannot be read is named, not a crash. Given a design without one of its columns or sections, When it is
  read, Then the reader names what is missing and returns the rest.

Through the single entry of F2's four pieces: the board generator on a sample root the test writes (MUESTRA), and what
it writes in desarrollo/ventas--portal.json. How each scenario is set up is in RESUMEN.md.
Usage, from the repository root: python3 -I tests/acceptance/P05_readers.py (0 passes, 1 fails, 2 not set up).
"""
import atexit, json, pathlib, shutil, subprocess, sys, tempfile

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import flow  # noqa: E402  (only Informe, principal and Montaje: the «RESULTADO:» line and exit 2 if not set up)

REPO = AQUI.parents[1]
GENERADOR = REPO / "plugins" / "decisionbits-local" / "skills" / "board" / "build_view.py"
PORTAL, CAMPANA = "ventas--portal", "ventas--campana"   # with the «## Desarrollo» section and without it
PROYECTO_MD = "ventas/portal/proyecto.md"
DISENO = "ventas/portal/entregables/diseno.md"
PLAN = "ventas/portal/entregables/plan.md"
SEGUIMIENTO = "ventas/portal/entregables/seguimiento.md"
DETALLE = "ventas/portal/entregables/datos-detalle.md"


def generar(cambios=(), borrar=()):
    """Writes the sample root (MUESTRA, below) in a temporary folder, makes the scenario's changes to it and runs the
    board generator on it, from the repository root. cambios: (path, text that is there exactly once, new text).
    Returns (exit code, what it said, output folder)."""
    if not GENERADOR.is_file():
        raise flow.Montaje(f"the board generator is not at {GENERADOR}")
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="aceptacion-f2-"))
    atexit.register(shutil.rmtree, tmp, True)
    root = tmp / "raiz"
    for path, text in MUESTRA.items():
        (root / path).parent.mkdir(parents=True, exist_ok=True)
        (root / path).write_text(text, encoding="utf-8")
    for path, old, new in cambios:
        p = root / path
        text = p.read_text(encoding="utf-8")
        if text.count(old) != 1:
            raise flow.Montaje(f"the sample's {path} does not have «{old[:60]}» exactly once")
        p.write_text(text.replace(old, new), encoding="utf-8")
    for path in borrar:
        (root / path).unlink()
    out = tmp / "salida"
    try:
        r = subprocess.run([sys.executable, "-I", str(GENERADOR), str(root), str(out)], cwd=str(REPO),
                           stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                           errors="replace", timeout=120)
    except subprocess.TimeoutExpired:
        return None, "took over 120 seconds", out
    return r.returncode, r.stdout, out


def leer(sal, coleccion, ident):
    p = sal / coleccion / f"{ident}.json"
    if not p.is_file():
        return None
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except ValueError as e:
        return {"avisos": [], "_roto": f"{coleccion}/{ident}.json is not a readable JSON: {e}"}


def pestana(rc, salida, sal, problemas, dibujos_tambien=True):
    """The JSON the portal's Desarrollo tab loads (desarrollo/ventas--portal.json), or None with the reason why."""
    if rc != 0:
        last = [l for l in (salida or "").splitlines() if l.strip()][-3:]
        problemas.append(f"the board generator exited with {rc}, not 0: {' | '.join(last)}")
        return None
    d = leer(sal, "desarrollo", PORTAL)
    if d is None:
        problemas.append(f"the generator did not write desarrollo/{PORTAL}.json: the Desarrollo tab has nothing to load")
    elif not isinstance(d, dict) or "_roto" in d:
        problemas.append(d["_roto"] if isinstance(d, dict) else f"desarrollo/{PORTAL}.json is not an object")
        return None
    elif dibujos_tambien:
        dibujos(sal.parent / "raiz", d)
    return d


DIBUJOS = REPO / "plugins" / "decisionbits-local" / "skills" / "development" / "drawings.py"


def dibujos(raiz, d):
    """2.0.0 (P61, decisionbits-product/plugin#2026-12-01-6): the data model and the architecture leave the board and are
    two pages that the development skill's drawings.py writes. What these tests checked of the drawings in
    desarrollo/<project>.json is now checked in those pages' data (drawings.py --datos), joined here with the board's
    in the same shape as before: the boxes, their links and their warnings. P61's tests, which check what the board
    carries on its own, ask for pestana(..., dibujos_tambien=False). Without technical tables there are no pages, and
    the design stays as the board leaves it."""
    r = subprocess.run([sys.executable, "-I", str(DIBUJOS), str(raiz), "ventas/portal", "--datos"], cwd=str(REPO),
                       stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, errors="replace",
                       timeout=120)
    if r.returncode != 0:
        return
    pages = json.loads(r.stdout)
    seen = {json.dumps(a, sort_keys=True, ensure_ascii=False) for a in d.get("avisos") or []}
    for pg in pages.values():
        if isinstance(d.get("diseno"), dict):
            d["diseno"].update(pg.get("diseno") or {})
        for a in pg.get("avisos") or []:
            k = json.dumps(a, sort_keys=True, ensure_ascii=False)
            if k not in seen:
                seen.add(k)
                d.setdefault("avisos", []).append(a)


def saca(d, *claves):
    """d[claves[0]][claves[1]]…, or None if something is missing on the way."""
    for c in claves:
        if isinstance(d, dict) and c in d:
            d = d[c]
        elif isinstance(d, list) and isinstance(c, int) and -len(d) <= c < len(d):
            d = d[c]
        else:
            return None
    return d


def por_clave(lista, clave):
    """{row[clave]: row} from a list of rows (rows that are not dicts or lack the key are ignored)."""
    return {f[clave]: f for f in (lista if isinstance(lista, list) else [])
            if isinstance(f, dict) and isinstance(f.get(clave), str)}


def avisos(d, parte=None):
    """The warnings' texts, of one part or of all."""
    return [a.get("texto", "") for a in (saca(d, "avisos") or []) if isinstance(a, dict)
            and isinstance(a.get("texto", ""), str) and (parte is None or a.get("parte") == parte)]


def igual(problemas, que, visto, esperado):
    if visto != esperado:
        problemas.append(f"{que} is {json.dumps(visto, ensure_ascii=False)}, and the sample says "
                         f"{json.dumps(esperado, ensure_ascii=False)}")


# ---------- what the sample says (MUESTRA, ventas/portal/entregables/) ----------
OBJETIVO = "Que los clientes de la tienda hagan y sigan sus pedidos en línea, sin llamar por teléfono."
PASOS = ["El cliente elige productos del catálogo.", "El cliente confirma su pedido y lo paga.",
         "La tienda prepara el pedido y avisa al cliente."]
REGLAS = [{"regla": "Un pedido se paga antes de prepararse", "excepcion": "Los clientes frecuentes pagan al recibir"},
          {"regla": "Un producto agotado no se puede pedir", "excepcion": "Ninguna"}]
ENTIDADES = {   # name: (group, links)
    "cliente": ("Ventas", [{"con": "pedido", "tipo": "1:N"}]),
    "pedido": ("Ventas", [{"con": "producto", "tipo": "N:M"}]),
    "producto": ("Catálogo", [{"con": "categoria", "tipo": "N:1"}]),
    "categoria": ("Catálogo", []),
}
CONCEPTOS = {"Pedido": ["pedido", "cliente"], "Cliente frecuente": ["cliente"], "Catálogo": ["producto", "categoria"]}
COMPONENTES = {"Tienda web": ["API"], "API": ["Motor de pagos"], "Motor de pagos": [],
               "Panel interno": ["API", "Motor de pagos"]}
INFRAESTRUCTURA = {"Servidor web": ["Base de datos"], "Base de datos": [], "Dominio": ["Servidor web"]}
FASES = [  # id, name, who can do what, version, done when, in plain words, pieces
    ("F1", "Catálogo", "El cliente ve los productos y sus precios", "1.0.0", "P01 y P02 pasan",
     "El cliente puede ver en línea qué vende la tienda y a qué precio.", ["P01", "P02"]),
    ("F2", "Pedidos", "El cliente pide y paga en línea", "1.1.0", "P03 pasa",
     "El cliente puede hacer y pagar su pedido sin llamar.", ["P03"]),
]
PIEZAS = {  # id: (name, phase, delivers, approved, [(title, [lines of the text])])
    "P01": ("Lista de productos", "F1", "La tienda muestra todos los productos con su categoría", "Ana Pérez, 2026-11-12",
            [("Se ven todos los productos", ["Dado un catálogo con tres productos", "Cuando el cliente abre la tienda",
                                             "Entonces ve los tres productos con su categoría"]),
             ("Un catálogo vacío se dice", ["Dado un catálogo sin productos", "Cuando el cliente abre la tienda",
                                            "Entonces la tienda dice que aún no hay productos"])]),
    "P02": ("Precios", "F1", "Cada producto muestra su precio vigente", "Ana Pérez, 2026-11-13",
            [("Cada producto muestra su precio", ["Dado un producto con precio", "Cuando el cliente lo ve",
                                                  "Entonces ve su precio vigente"])]),
    "P03": ("Pedido en línea", "F2", "El cliente arma un pedido y lo paga", "Ana Pérez, 2026-11-14",
            [("Un pedido pagado queda registrado", ["Dado un cliente con dos productos elegidos", "Cuando paga su pedido",
                                                    "Entonces el pedido queda registrado como pagado"])]),
}
# The follow-up has two entries: the top one (2026-11-20) names P01 and P02; the bottom one (2026-11-10), all three
ULTIMO = {"P01": "unida", "P02": "en curso"}
FECHA_ULTIMO, FECHA_ANTERIOR = "2026-11-20", "2026-11-10"
FECHA_DISENO, FECHA_PLAN = "2026-11-15", "2026-11-18"


# ---------- the sample root: each file, as it is written in a temporary folder ----------
MUESTRA = {
    'guia.md': '''---
estado: vigente
actualizado: 2026-11-20
---
# Muestra

## Qué es
Una organización de muestra para las pruebas.

## Áreas
| Área | Qué lleva | Responsable | Colaboran | Quién lee |
|---|---|---|---|---|
| ventas | Las ventas | Ana Pérez | — | todos |

## Quién es quién
- Ana Pérez · ana@muestra.mx
- Luis Gómez · sin cuenta
''',
    'metodo.md': '''# Método

Muestra para las pruebas de aceptación de P05, P08, P10 y P11.
''',
    'ventas/area.md': '''---
estado: vigente
actualizado: 2026-11-20
aportacion: "El área de ventas de la organización de muestra."
basado_en: []
---

# Ventas

Las ventas de la organización de muestra.
''',
    'ventas/campana/decisiones.md': '''# Decisiones
''',
    'ventas/campana/proyecto.md': '''---
estado: vigente
actualizado: 2026-11-20
aportacion: "Una campaña de ventas, que no construye software."
basado_en: []
---

# Campaña

## Objetivo
Lanzar la campaña de fin de año.

## Quién participa
Ana Pérez
''',
    'ventas/campana/sesiones.md': '''# Sesiones
''',
    'ventas/portal/decisiones.md': '''# Decisiones
''',
    'ventas/portal/entregables/datos-detalle.md': '''---
estado: vigente
actualizado: 2026-11-15
aportacion: "El detalle de cada entidad del portal."
basado_en: []
---

# Detalle de los datos

| Entidad | Campos | Dónde se guarda |
|---|---|---|
| cliente | nombre, correo, teléfono | tabla clientes |
| pedido | fecha, total, estado | tabla pedidos |
| producto | nombre, precio, existencias | tabla productos |
| categoria | nombre | tabla categorias |
''',
    'ventas/portal/entregables/diseno.md': '''---
estado: vigente
actualizado: 2026-11-15
aportacion: "El diseño del portal de pedidos."
basado_en: []
---

# Diseño

Lo redacta Claude al empezar; lo validan quien acepta (lo funcional) y quien audita (lo técnico).

## Objetivo
Que los clientes de la tienda hagan y sigan sus pedidos en línea, sin llamar por teléfono.

## Cómo funciona
1. El cliente elige productos del catálogo.
2. El cliente confirma su pedido y lo paga.
3. La tienda prepara el pedido y avisa al cliente.

## Reglas
Las reglas de negocio que el producto tiene que cumplir.

| Regla | Excepción |
|---|---|
| Un pedido se paga antes de prepararse | Los clientes frecuentes pagan al recibir |
| Un producto agotado no se puede pedir | Ninguna |

## Componentes
| Componente | Qué hace | Dónde vive | Conecta con |
|---|---|---|---|
| Tienda web | La página donde el cliente pide | muestra/portal:web | API |
| API | Guarda y entrega los pedidos | muestra/portal:api | Motor de pagos |
| Motor de pagos | Cobra los pedidos | muestra/portal:pagos | |
| Panel interno | Donde la tienda prepara los pedidos | muestra/portal:panel | API · Motor de pagos |

## Datos
Una fila por entidad, con su nombre en el código, y cada relación escrita una sola vez.

| Entidad | Grupo | Qué es | Se relaciona con |
|---|---|---|---|
| cliente | Ventas | Quien compra en la tienda | pedido (1:N) |
| pedido | Ventas | Lo que un cliente pide de una vez | producto (N:M) |
| producto | Catálogo | Lo que la tienda vende | categoria (N:1) |
| categoria | Catálogo | Un grupo de productos | |

Detalle: ventas/portal/entregables/datos-detalle.md

## Conceptos
Las palabras del producto. Un sinónimo no es un concepto nuevo: va en «No es».

| Concepto | Significa | No es | Entidades |
|---|---|---|---|
| Pedido | Lo que un cliente compra de una vez | orden, carrito | pedido · cliente |
| Cliente frecuente | Un cliente con más de diez pedidos | socio | cliente |
| Catálogo | Todo lo que la tienda vende | inventario | producto · categoria |

## Infraestructura
| Pieza | Para qué | Dónde | Conecta con |
|---|---|---|---|
| Servidor web | Sirve la tienda y la API | Nube · producción | Base de datos |
| Base de datos | Guarda clientes, pedidos y productos | Nube · producción | |
| Dominio | La dirección de la tienda | Registrador · producción | Servidor web |

## Prototipo
Sin prototipo.
''',
    'ventas/portal/entregables/plan.md': '''---
estado: vigente
actualizado: 2026-11-18
aportacion: "El plan del portal de pedidos."
basado_en: []
---

# Plan

Las fases dicen qué valor entrega cada una; las piezas, qué es estar hecha.

## Fases
| Fase | Qué podrá hacer quién | Versión | Listo cuando | Estado |
|---|---|---|---|---|
| F1 · Catálogo | El cliente ve los productos y sus precios | 1.0.0 | P01 y P02 pasan | en curso |
| F2 · Pedidos | El cliente pide y paga en línea | 1.1.0 | P03 pasa | pendiente |

Estado: `cerrada`, `en curso` (solo una) o `pendiente`.

### F1 en llano
El cliente puede ver en línea qué vende la tienda y a qué precio.

| Pieza | Qué arregla |
|---|---|
| P01 | Ver los productos sin llamar |
| P02 | Saber el precio de cada producto |

### F2 en llano
El cliente puede hacer y pagar su pedido sin llamar.

| Pieza | Qué arregla |
|---|---|
| P03 | Pedir y pagar en línea |

## Piezas
Las de fases cerradas se quedan. Un identificador no se reutiliza nunca.

| Pieza | Fase | Qué entrega |
|---|---|---|
| P01 · Lista de productos | F1 | La tienda muestra todos los productos con su categoría |
| P02 · Precios | F1 | Cada producto muestra su precio vigente |
| P03 · Pedido en línea | F2 | El cliente arma un pedido y lo paga |

## Hecha cuando
Una pieza está hecha cuando pasan sus escenarios.

### P01 · Lista de productos
Aprobó: Ana Pérez, 2026-11-12

- **Se ven todos los productos**
  Dado un catálogo con tres productos
  Cuando el cliente abre la tienda
  Entonces ve los tres productos con su categoría
- **Un catálogo vacío se dice**
  Dado un catálogo sin productos
  Cuando el cliente abre la tienda
  Entonces la tienda dice que aún no hay productos

### P02 · Precios
Aprobó: Ana Pérez, 2026-11-13

- **Cada producto muestra su precio**
  Dado un producto con precio
  Cuando el cliente lo ve
  Entonces ve su precio vigente

### P03 · Pedido en línea
Aprobó: Ana Pérez, 2026-11-14

- **Un pedido pagado queda registrado**
  Dado un cliente con dos productos elegidos
  Cuando paga su pedido
  Entonces el pedido queda registrado como pagado

## Cómo avanza
- Se construye por bloques.
''',
    'ventas/portal/entregables/seguimiento.md': '''---
estado: vigente
actualizado: 2026-11-21
aportacion: "El seguimiento del portal de pedidos, la entrada más reciente arriba."
basado_en: []
---

# Seguimiento

## 2026-11-20
| Pieza | Estado |
|---|---|
| P01 | unida |
| P02 | en curso |

## 2026-11-10
| Pieza | Estado |
|---|---|
| P01 | en curso |
| P02 | pendiente |
| P03 | en curso |
''',
    'ventas/portal/proyecto.md': '''---
estado: vigente
actualizado: 2026-11-20
aportacion: "El portal de pedidos de la organización de muestra."
basado_en: []
---

# Portal

## Objetivo
Que los clientes hagan sus pedidos en línea.

## Quién participa
Ana Pérez

## Desarrollo
Repositorios: muestra/portal
Configuración de plataforma: por crear
Configuración de repositorios: por crear
Diseño: ventas/portal/entregables/diseno.md
Plan: ventas/portal/entregables/plan.md
Seguimiento: ventas/portal/entregables/seguimiento.md
Paso a Prod: release de GitHub
Acepta: Ana Pérez (ana@muestra.mx)
Audita: Ana Pérez (ana@muestra.mx)
Construye: Ana Pérez (ana@muestra.mx)
Administra: Ana Pérez (ana@muestra.mx)
''',
    'ventas/portal/sesiones.md': '''# Sesiones
''',
}



def revisa_diseno(d, problemas, partes=("objetivo", "como_funciona", "reglas", "entidades", "conceptos", "componentes",
                                        "infraestructura")):
    """Compares diseno.<part> with what the sample says, part by part."""
    des = saca(d, "diseno")
    if not isinstance(des, dict):
        problemas.append(f"«diseno» is {json.dumps(des)}, not what was read from the design")
        return
    if "objetivo" in partes:
        igual(problemas, "the objective", des.get("objetivo"), OBJETIVO)
    if "como_funciona" in partes:
        igual(problemas, "«Cómo funciona»", des.get("como_funciona"), PASOS)
    if "reglas" in partes:
        igual(problemas, "the rules", des.get("reglas"), REGLAS)
    if "entidades" in partes:
        seen = por_clave(des.get("entidades"), "nombre")
        for name, (group, links) in ENTIDADES.items():
            e = seen.get(name)
            if e is None:
                problemas.append(f"the entity «{name}» is missing")
                continue
            igual(problemas, f"the group of «{name}»", e.get("grupo"), group)
            igual(problemas, f"the links of «{name}»", e.get("relaciones"), links)
    if "conceptos" in partes:
        seen = por_clave(des.get("conceptos"), "nombre")
        for name, entities in CONCEPTOS.items():
            if name not in seen:
                problemas.append(f"the concept «{name}» is missing")
            else:
                igual(problemas, f"the entities of the concept «{name}»", seen[name].get("entidades"), entities)
    for part, rows in (("componentes", COMPONENTES), ("infraestructura", INFRAESTRUCTURA)):
        if part not in partes:
            continue
        seen = por_clave(des.get(part), "nombre")
        for name, connects in rows.items():
            if name not in seen:
                problemas.append(f"«{name}» is missing in {part}")
            else:
                igual(problemas, f"«Conecta con» of «{name}» ({part})", seen[name].get("conecta_con"), connects)


def escenarios(rep):
    # 1 · A design made from the template is read (with «Grupo», «Entidades» and «Conecta con»)
    problems = []
    d = pestana(*generar(), problems)
    if d is not None:
        revisa_diseno(d, problems)
    rep.escenario("A design made from the template is read", problems)

    # 2 · A plan and its last follow-up are read: phases, pieces with their scenarios, and each piece's state and date,
    #     from the newest entry and only from it (P03 is only in the older one)
    problems = []
    d = pestana(*generar(), problems)
    if d is not None:
        igual(problems, "the phases and their pieces", [(saca(f, "id"), saca(f, "piezas")) for f in saca(d, "plan", "fases") or []],
              [(f[0], f[6]) for f in FASES])
        seen = por_clave(saca(d, "plan", "piezas"), "id")
        igual(problems, "the plan's pieces", sorted(seen), sorted(PIEZAS))
        for pid, (_, _, _, _, scens) in PIEZAS.items():
            p = seen.get(pid, {})
            igual(problems, f"the titles of {pid}'s scenarios",
                  [saca(e, "titulo") for e in p.get("escenarios") or []], [t for t, _ in scens])
        for pid, state in ULTIMO.items():
            p = seen.get(pid, {})
            igual(problems, f"the state of {pid}", p.get("estado"), state)
            igual(problems, f"the date of {pid}'s state", p.get("fecha_estado"), FECHA_ULTIMO)
        p3 = seen.get("P03", {})
        if p3.get("estado") == "en curso" or p3.get("fecha_estado") == FECHA_ANTERIOR:
            problems.append(f"P03 carries the state of the older entry ({FECHA_ANTERIOR}), which is not the newest")
    rep.escenario("A plan and its last follow-up are read", problems)

    # 3 · A table that cannot be read is named, not a crash: the design without a column, and without a section
    no_group = [(DISENO, "| Entidad | Grupo | Qué es | Se relaciona con |\n|---|---|---|---|",
                 "| Entidad | Qué es | Se relaciona con |\n|---|---|---|")]
    no_group += [(DISENO, f"| {n} | {g} |", f"| {n} |") for n, (g, _) in ENTIDADES.items()]
    no_rules = [(DISENO, "## Reglas\nLas reglas de negocio que el producto tiene que cumplir.\n\n| Regla | Excepción |\n"
                         "|---|---|\n| Un pedido se paga antes de prepararse | Los clientes frecuentes pagan al recibir |\n"
                         "| Un producto agotado no se puede pedir | Ninguna |\n\n", "")]
    for what, missing, changes, rest in (
            ("without the «Grupo» column of «Datos»", "Grupo", no_group,
             ("objetivo", "como_funciona", "reglas", "conceptos", "componentes", "infraestructura")),
            ("without the «Reglas» section", "Reglas", no_rules,
             ("objetivo", "como_funciona", "entidades", "conceptos", "componentes", "infraestructura"))):
        problems = []
        d = pestana(*generar(changes), problems)
        if d is not None:
            if not any(missing in t for t in avisos(d)):
                problems.append(f"no warning names «{missing}»: warnings = {json.dumps(avisos(d), ensure_ascii=False)}")
            revisa_diseno(d, problems, rest)
        rep.escenario(f"A table that cannot be read is named, not a crash ({what})", problems)


if __name__ == "__main__":   # P08, P10 and P11 import what is shared from here
    flow.principal("P05", escenarios)
