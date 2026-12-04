#!/usr/bin/env python3
"""P69 · The follow-up connects with write (escenarios aprobados: Juanjo Jiménez-Alfaro, 2026-12-02, decisión
decisionbits-product/plugin#2026-12-02-3, que cambia P65).

1. (esencial) At the opening of a development project, whoever builds and asks for a follow-up or an audit gets the
   instruction to connect the repository with write and to say in one line that it only reads; a status question or a
   consultation of the code stays on read.
2. When the API refuses because the repository is on read, the follow-up saves nothing (exit 3) and its message says to
   connect the repository with write.
3. With the connection refused and a no from the person, the answer says what it could not read and does not give the
   folder as the pieces' current state (kept from P65).
4. At the opening of a development project, whoever accepts or whoever audits and is not in «Construye» gets the
   instruction to connect the repository with write for a follow-up or an audit, saying in one line that it only reads
   and changing nothing; anything else stays on read, and nothing is connected at opening.

Contexto: follow_up.py y collect_github.py leen solo por la API REST de GitHub (`gh api`); una sesión en la nube llega a
esa API solo con el repositorio conectado con credenciales, y la conexión para leer da solo git anónimo: `gh api`
contesta «GitHub access to this repository is not enabled for this session».

El 1, el 3 y el 4 se prueban, como P65, por el paso de la «=== RESPONSE» de la apertura (plugins/decisionbits-local/skills/
session/open.py) que nombra el repositorio, sobre la raíz de muestra de P47 con Ana construyendo (el 4 abriendo con
Marta, que acepta, con Pablo, que audita, y con Luis, que no tiene ningún papel); el 2 corriendo
plugins/decisionbits-local/skills/development/follow_up.py --save sobre una raíz de muestra (la de tests/session/
test_follow_up.py, copiada) con un `gh` falso delante en el PATH que rechaza cada llamada como esa sesión. Lo que va
más allá de los escenarios está marcado «Añadido». Lo que la conversación hace con la instrucción queda para la
verificación, como en P47 y P65. Cómo se lee cada escenario está en RESUMEN.md.
Uso, desde la raíz del repositorio: python3 -I tests/acceptance/P69_follow_up_with_write.py (0 pasa, 1 falla,
2 no se montó).
"""
import atexit, json, os, pathlib, re, shutil, subprocess, sys, tempfile

sys.dont_write_bytecode = True   # no deja __pycache__ en la carpeta
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from P47_titles import abrir, respuesta, sale_con_0, pasos, flow  # noqa: E402  (ayudas de la prueba, no la pieza)

REPO = pathlib.Path(__file__).resolve().parents[2]
DESARROLLO = REPO / "plugins" / "decisionbits-local" / "skills" / "development"
SEGUIMIENTO = DESARROLLO / "follow_up.py"
RECOGER = DESARROLLO / "collect_github.py"
SKILL = DESARROLLO / "SKILL.md"

# ---------- la apertura: la muestra y los roles de P65 (Ana construye; acepta Marta, audita Pablo) ----------
PORTAL, REPOSITORIO = "ventas/portal", "muestra/portal"
PROYECTO_MD, GUIA = "ventas/portal/proyecto.md", "guia.md"
ANA = "ana@muestra.mx"
MARTA, PABLO, LUIS = "marta@muestra.mx", "pablo@muestra.mx", "luis@muestra.mx"   # acepta, audita, ningún papel
QUIEN = ("- Ana Pérez · ana@muestra.mx\n- Luis Gómez · sin cuenta\n",
         "- Ana Pérez · ana@muestra.mx\n- Luis Gómez · luis@muestra.mx\n- Marta Ruiz · marta@muestra.mx\n"
         "- Pablo Díaz · pablo@muestra.mx\n")
BASE = [(GUIA,) + QUIEN,
        (PROYECTO_MD, "Acepta: Ana Pérez (ana@muestra.mx)\n", "Acepta: Marta Ruiz (marta@muestra.mx)\n"),
        (PROYECTO_MD, "Audita: Ana Pérez (ana@muestra.mx)\n", "Audita: Pablo Díaz (pablo@muestra.mx)\n")]
ESCRITURA = ("follow-up", "audit", "with write access", "only reads")   # el seguimiento y la auditoría, con escritura
LEER = "only to read"
SOLO_LEER = ("status question", "look at the code")                          # lo que sigue para leer
NO_PUDO, NO_ACTUAL = "could not be read", "current state"                    # lo que deja dicho el no (de P65)
NADA_AL_ABRIR = "Do not connect any repository when opening"               # quien no construye no conecta al abrir
NO_CAMBIA = "change nothing"                                           # y lo que conecte no lo cambia

# ---------- el seguimiento: el gh falso que rechaza como una sesión con el repositorio para leer ----------
RECHAZO = "gh: GitHub access to this repository is not enabled for this session (HTTP 403)"
GH_RECHAZA = f"import sys\nsys.stderr.write({RECHAZO + chr(10)!r})\nsys.exit(1)\n"
PIDE = "con escritura"
RUTA_SEGUIMIENTO = "ventas/portal/entregables/seguimiento.md"
ANTERIOR = ("---\nestado: vigente\nactualizado: 2026-11-30\n---\n\n# Seguimiento\n\n## 2026-11-30\nPidió: Ana Pérez\n\n"
            "| Pieza | Estado |\n|---|---|\n| P01 | entregada |\n")

# La raíz de muestra de tests/session/test_follow_up.py, copiada (no importada)
PROYECTO_SEG = """---
estado: vigente
actualizado: 2026-11-20
---

# Portal

## Quién participa
Responsable: Ana Pérez

## Desarrollo
Repositorios: muestra/portal

Diseño: ventas/portal/entregables/diseno.md

Prototipos: https://ejemplo.test/prototipo

Acepta: Ana Pérez (ana@muestra.test, @ana)

Construye: Luis Gómez (luis@muestra.test, @luis)
"""

PLAN_SEG = """---
estado: vigente
actualizado: 2026-11-20
---

# Plan

## Fases
| Fase | Qué podrá hacer quién | Versión | Listo cuando |
|---|---|---|---|
| F1 · Catálogo | ver productos | 1.0.0 | se ven |
| F2 · Pedidos | pedir | 1.1.0 | se pide |

## Piezas
| Pieza | Fase | Qué entrega |
|---|---|---|
| P01 · Lista | F1 | la lista |
| P02 · Precios | F1 | los precios |
| P03 · Pedido | F2 | el pedido |
| P04 · Pago | F2 | el pago |

## Hecha cuando
### P01 · Lista
Aprobó: Ana Pérez, 2026-11-10
- **Se ve la lista (esencial)**
  Dado x Cuando y Entonces z

### P03 · Pedido
Aprobó: Ana Pérez, 2026-11-10
- **Se pide**
  Dado x Cuando y Entonces z
"""


def _tmp(prefijo):
    d = pathlib.Path(tempfile.mkdtemp(prefix=prefijo))
    atexit.register(shutil.rmtree, d, True)
    return d


def raiz_seguimiento(anterior=None):
    r = _tmp("aceptacion-p69-") / "raiz"
    (r / "ventas/portal/entregables").mkdir(parents=True)
    (r / "guia.md").write_text("# Muestra\n\nZona horaria: UTC\n", encoding="utf-8")
    (r / "ventas/portal/proyecto.md").write_text(PROYECTO_SEG, encoding="utf-8")
    (r / "ventas/portal/entregables/plan.md").write_text(PLAN_SEG, encoding="utf-8")
    (r / "ventas/portal/entregables/diseno.md").write_text("# Diseño\n", encoding="utf-8")
    if anterior is not None:
        (r / RUTA_SEGUIMIENTO).write_text(anterior, encoding="utf-8")
    return r


def correr(args):
    """Corre un script del plugin con Python 3 -I desde la raíz del repositorio, con el gh que rechaza delante en el PATH
    y la red cerrada por un proxy que no existe (como P07). Devuelve (código, stdout, stderr)."""
    env = {k: v for k, v in os.environ.items() if not k.startswith("GH_") and not k.startswith("GITHUB_")
           and k.upper() not in ("HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY", "NO_PROXY")}
    b = _tmp("gh-rechaza-")
    (b / "gh").write_text(f"#!{sys.executable} -I\n{GH_RECHAZA}", encoding="utf-8")
    (b / "gh").chmod(0o755)
    env["PATH"] = f"{b}{os.pathsep}{env.get('PATH', '')}"
    for k in ("HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY", "http_proxy", "https_proxy", "all_proxy"):
        env[k] = "http://127.0.0.1:9"
    try:
        r = subprocess.run([sys.executable, "-I"] + [str(a) for a in args], cwd=str(REPO), env=env,
                           stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                           errors="replace", timeout=120)
        return r.returncode, r.stdout, r.stderr
    except subprocess.TimeoutExpired:
        return None, "", "pasó de 120 segundos"


def corto(texto, n=500):
    return json.dumps(texto or "", ensure_ascii=False)[:n]


# ---------- la apertura ----------
def paso_del_repo(problemas, cuenta=ANA):
    """El paso de la RESPUESTA de la apertura (Ana construye) que nombra muestra/portal, abierta con esa cuenta, o None
    con el porqué."""
    rc, salida = abrir([PORTAL], cuenta, BASE)
    if not sale_con_0(rc, salida, f"con {cuenta}", problemas):
        return None
    texto = respuesta(salida, f"con {cuenta}", problemas)
    if texto is None:
        return None
    con = [p for p in pasos(texto) if REPOSITORIO in p]
    if not con:
        problemas.append(f"con {cuenta}, ningún paso de la RESPUESTA nombra «{REPOSITORIO}»")
        return None
    return con[0]


def dice(texto, frases, que, problemas):
    for f in frases:
        if f.lower() not in texto.lower():
            problemas.append(f"{que} no dice «{f}»: {corto(texto)}")


def clausulas(texto):
    """Las oraciones y cláusulas del texto: cortado en «;», en un punto seguido de espacio o fin, y en cada salto de
    línea. Los dos puntos y las comas no cortan."""
    return [c.strip() for c in re.split(r";|\.(?=\s|$)|\n", texto) if c.strip()]


def escenarios(inf):
    # 1 · (esencial) El seguimiento y la auditoría, con escritura; lo que solo pregunta, para leer
    problemas = []
    paso = paso_del_repo(problemas)
    if paso is not None:
        dice(paso, ESCRITURA, "el paso que conecta el repositorio", problemas)
        dice(paso, (LEER,) + SOLO_LEER, "el paso que conecta el repositorio", problemas)
        para_leer = [c for c in clausulas(paso) if LEER in c.lower()]
        con_seguimiento = [c for c in para_leer if "follow-up" in c.lower()]
        if con_seguimiento:
            problemas.append(f"el paso que conecta el repositorio pone todavía el seguimiento entre lo que conecta "
                             f"«{LEER}»: {corto(con_seguimiento[0], 300)}")
    # Añadido (más allá de los escenarios): el texto de la skill development dice lo mismo
    skill = SKILL.read_text(encoding="utf-8") if SKILL.is_file() else ""
    parrafo = next((l for l in skill.splitlines() if "follow_up.py" in l and "On request only" in l), "")
    if not parrafo:
        problemas.append("(añadido) development/SKILL.md no tiene el párrafo del seguimiento («On request only» … "
                         "follow_up.py)")
    else:
        dice(parrafo, ("with write", "only reads"), "(añadido) el párrafo del seguimiento de development/SKILL.md",
             problemas)
        # «never with write» (lo que dejó P65) también contiene «with write»: que ya no esté
        if "never with write" in parrafo.lower():
            problemas.append(f"(añadido) el párrafo del seguimiento de development/SKILL.md dice todavía «never with "
                             f"write»: {corto(parrafo, 300)}")
    lineas = skill.splitlines()
    i = next((n for n, l in enumerate(lineas) if l.strip() == "## The audit"), None)
    if i is None:
        problemas.append("(añadido) development/SKILL.md no tiene la sección «## The audit»")
    else:
        cuerpo = []
        for l in lineas[i + 1:]:
            if l.startswith("## "):
                break
            if l.strip():
                cuerpo.append(l)
            elif cuerpo:
                break
        dice("\n".join(cuerpo), ("with write",), "(añadido) el párrafo de «## The audit» de development/SKILL.md",
             problemas)
    inf.escenario("A follow-up or an audit connects with write; a status question stays on read (esencial)", problemas)

    # 2 · La API rechaza porque el repositorio está para leer: sale con 3, no guarda nada y pide conectar con escritura
    problemas = []
    if not SEGUIMIENTO.is_file():
        problemas.append(f"no está follow_up.py en {SEGUIMIENTO.relative_to(REPO)}")
    else:
        for anterior, que in ((None, "sin seguimiento anterior"), (ANTERIOR, "con un seguimiento anterior")):
            r = raiz_seguimiento(anterior)
            rc, out, err = correr([SEGUIMIENTO, r, PORTAL, "--asked-by", "Ana Pérez", "--save"])
            f = r / RUTA_SEGUIMIENTO
            if rc != 3:
                problemas.append(f"{que}: follow_up.py salió con {rc}, no con 3: {corto((out + err)[-400:], 400)}")
            if anterior is None and f.exists():
                problemas.append(f"{que}: follow_up.py guardó {RUTA_SEGUIMIENTO}")
            if anterior is not None and (not f.is_file() or f.read_text(encoding="utf-8") != anterior):
                problemas.append(f"{que}: follow_up.py cambió {RUTA_SEGUIMIENTO}")
            if PIDE not in (out + err).lower():
                problemas.append(f"{que}: el mensaje de follow_up.py no dice «{PIDE}»: "
                                 f"{corto((out + err).strip()[-400:], 400)}")
    # Añadido (más allá de los escenarios): la auditoría lee igual, y su motivo también pide conectar con escritura
    if not RECOGER.is_file():
        problemas.append(f"(añadido) no está collect_github.py en {RECOGER.relative_to(REPO)}")
    else:
        rc, out, err = correr([RECOGER, REPOSITORIO, "--desde", "2026-12-01", "--auditoria"])
        try:
            datos = json.loads(out)
        except ValueError:
            datos = None
        if rc != 0 or not isinstance(datos, dict):
            problemas.append(f"(añadido) collect_github.py --auditoria salió con {rc} sin un objeto JSON: "
                             f"{corto((err or out).strip()[-300:], 300)}")
        elif PIDE not in str(datos.get("motivo") or "").lower():
            problemas.append(f"(añadido) el «motivo» de collect_github.py --auditoria no dice «{PIDE}»: "
                             f"{corto(datos.get('motivo'), 300)}")
    inf.escenario("A refused API saves nothing and asks to connect with write", problemas)

    # 3 · Con el no, lo que no pudo leer, y la carpeta no como estado actual (de P65)
    problemas = []
    paso = paso_del_repo(problemas)
    if paso is not None:
        dice(paso, (NO_PUDO, NO_ACTUAL), "el paso que conecta el repositorio", problemas)
    inf.escenario("A refusal and a no leave the answer honest", problemas)

    # 4 · Quien acepta o audita y no construye: nada al abrir; el seguimiento y la auditoría, con escritura, sin cambiar
    #     nada; lo demás, para leer. Quien no tiene ningún papel no recibe la escritura
    problemas = []
    for cuenta, papel in ((MARTA, "acepta"), (PABLO, "audita")):
        paso = paso_del_repo(problemas, cuenta)
        if paso is not None:
            dice(paso, (NADA_AL_ABRIR,) + ESCRITURA + (NO_CAMBIA, LEER),
                 f"con {cuenta} ({papel}), el paso que nombra el repositorio", problemas)
    paso = paso_del_repo(problemas, LUIS)
    if paso is not None and "with write access" in paso.lower():
        problemas.append(f"con {LUIS} (sin papel), el paso que nombra el repositorio dice «con escritura»: "
                         f"{corto(paso)}")
    inf.escenario("Whoever accepts or audits connects with write for a follow-up or an audit", problemas)


flow.principal("P69", escenarios)
