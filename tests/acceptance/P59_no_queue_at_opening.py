#!/usr/bin/env python3
"""P59 · No queue at opening (esencial) (escenarios aprobados: Juanjo Jiménez-Alfaro, 2026-12-02, con sus dos
respuestas del mismo día).

- (esencial) No queue at opening. The opening of a project reads no queue: `session/queue.md` leaves, along with step 4
  of «Open the session» and step 1 of `open.py`'s RESPUESTA. Marks of the kinds that leave, already in a board's queue,
  are said once in the sync's final message and removed. They are never applied, and never silently lost.
- Respuestas de Juanjo (2026-12-02): a «hecho» on a step that speaks of deciding is said once and removed, like the
  kinds that leave; `barrido.py` is removed in P59, so no sync puts suggestions back in the queue.

Por los archivos de la skill session y de la skill board, por open.py sobre una copia de tests/board/root
(sección «=== RESPUESTA») y por apply_changes.py sobre otra copia con una cola de marcas de las clases que salen
(lista «fuera», y los bytes de la raíz iguales antes y después). Que el mensaje final de la sincronización las nombre
una vez lo escribe el modelo siguiendo board/queue.md y queda para la verificación.
Uso, desde la raíz del repositorio: python3 -I tests/acceptance/P59_no_queue_at_opening.py (0 pasa, 1 falla, 2 no se montó).
"""
import pathlib, sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from P59_only_done_and_date import *  # noqa: E402,F401,F403  (la copia de la raíz y cómo se sincroniza)

QUE_SALEN = ("nota", "corregir", "prioridad", "respuesta", "propuesta", "inventada")


def respuesta_de_abrir(problemas):
    if not ABRIR.is_file():
        raise flow.Montaje(f"no está {ABRIR}")
    metodo = PLUGIN / "metodo.md"
    if not metodo.is_file():
        raise flow.Montaje(f"no está {metodo}")
    primera = metodo.read_text(encoding="utf-8").split("\n", 1)[0]
    raiz = raiz_copia()
    r = subprocess.run([sys.executable, "-I", str(ABRIR), str(raiz), "ventas/cuentas", "--cuenta", CUENTA,
                        "--plugin", primera, "--sin-fechas"], cwd=str(REPO), stdin=subprocess.DEVNULL,
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, errors="replace", timeout=120)
    m = re.search(r"^=== RESPONSE.*?(?=^=== |\Z)", r.stdout, re.M | re.S)
    if r.returncode != 0 or not m:
        problemas.append(f"open.py salió con {r.returncode} o sin «=== RESPUESTA»: {(r.stdout + r.stderr).strip()[-300:]}")
        return None
    return m.group(0)


def escenarios(inf):
    problemas = []
    # la sesión ya no lee la cola
    if (SESION / "queue.md").exists():
        problemas.append("plugins/decisionbits-local/skills/session/queue.md sigue existiendo")
    skill = SESION / "SKILL.md"
    if not skill.is_file():
        raise flow.Montaje(f"no está {skill}")
    st = skill.read_text(encoding="utf-8")
    for frase in ("queue.md", "board's queue"):
        if frase in st:
            problemas.append(f"session/SKILL.md aún dice «{frase}»")
    resp = respuesta_de_abrir(problemas)
    if resp is not None:
        for palabra in ("queue", "cola", "list_artifacts", "db_query"):
            if palabra in resp:
                linea = next((l for l in resp.splitlines() if palabra in l), "")
                problemas.append(f"la RESPUESTA de open.py dice «{palabra}»: «{linea.strip()[:160]}»")
    if (BOARD / "barrido.py").exists():
        problemas.append("plugins/decisionbits-local/skills/board/barrido.py sigue existiendo")
    # la sincronización: las clases que salen y un «hecho» de un paso de decidir van a «fuera», sin tocar la raíz
    raiz = raiz_copia()
    antes = bytes_de(raiz)
    cola = [doc(f"c-{t}", t, PASO_HECHO, nota=f"marca de la clase {t}") for t in QUE_SALEN]
    cola.append(doc("c-hecho-decidir", "hecho", PASO_DECIDIR))
    j = sincronizar(raiz, cola, problemas)
    if j is not None:
        fuera = lista(problemas, j, "fuera")
        for d in cola:
            if d["id"] not in fuera:
                problemas.append(f"la marca {d['id']} (tipo «{d['tipo']}») no está en «fuera»")
            elif fuera.count(d["id"]) != 1:
                problemas.append(f"la marca {d['id']} está {fuera.count(d['id'])} veces en «fuera» (va una)")
        for clave in ("aplicados", "hechos"):
            v = ids(j, clave) or []
            if set(v) & {d["id"] for d in cola}:
                problemas.append(f"«{clave}» trae marcas que salen: {v}")
        claves_que_salen(problemas, j)
    despues = bytes_de(raiz)
    cambiados = sorted(k for k in set(antes) | set(despues) if antes.get(k) != despues.get(k))
    if cambiados:
        problemas.append(f"la sincronización de marcas que salen cambió la raíz: {cambiados[:5]}")
    inf.escenario("No queue at opening (esencial)", problemas)


if __name__ == "__main__":
    flow.principal("P59", escenarios)
