#!/usr/bin/env python3
"""P59 · The board marks only done and a new date (esencial) (escenarios aprobados: Juanjo Jiménez-Alfaro, 2026-12-02,
con su respuesta del mismo día sobre «hecho»).

- (esencial) The board marks only done and a new date. The only marks are «hecho» and a new date on a step. There is no
  control for a note, a correction, a priority, an answer to a decision or a suggestion. The sync applies both marks as
  today.
- Respuesta de Juanjo (2026-12-02): the sync closes every «hecho», with a note or without one. A step that speaks of
  deciding has no «Hecho» button on the page (it carries «Decidir con Claude» instead).

Por dos entradas: las funciones del bloque «paginas» de vista.html (paginaInicio, paginaArea, paginaProyecto e
indice), corridas con node sobre el «D» de P59_inicio_sin_pestanas.py, y el guion de la sincronización,
aplicar_cambios.py, sobre una copia de pruebas/tablero/raiz. Los data-marca se miran solo en el HTML que devuelven esas
funciones, no en vista.html como texto (la sección de desarrollo, fuera del bloque hasta P61, lleva
data-marca="tecnica" como rótulo). Que una fecha elegida en el tablero se vea queda para la verificación.
Uso, desde la raíz del repositorio: python3 -I pruebas/aceptacion/P59_solo_hecho_y_fecha.py (0 pasa, 1 falla, 2 no se montó).
"""
import pathlib, sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from P59_inicio_sin_pestanas import *  # noqa: E402,F401,F403

DECIDIR = re.compile(r"\b(decidir|decide|decida|decidan|elegir|definir|acordar|aprobar)\b", re.I)
PROHIBIDOS = ("Anotar", "Corregir", "Prioridad", "Aceptar", "Cuestionar", "Sugerencia")
CUENTAS = "ventas--cuentas"
PASO_FECHA = "Llamar a Cliente Uno antes del 2026-10-06 para cerrar la propuesta."
PASO_HECHO = "Sostener la llamada semanal con cada cliente."
PASO_HECHO_NOTA = "Preparar el contrato de Cliente Uno con la plantilla de propuesta."
PASO_DECIDIR = "Decidir el precio de la fase 2 de Cliente Uno."
CUENTA = "ana@ejemplo.test"


# ---------- la sincronización sobre una copia de la raíz de muestra ----------
def raiz_copia():
    if not MUESTRA.is_dir():
        raise flujo.Montaje(f"no está la raíz de muestra {MUESTRA}")
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="aceptacion-p59-raiz-"))
    atexit.register(shutil.rmtree, tmp, True)
    raiz = tmp / "raiz"
    shutil.copytree(str(MUESTRA), str(raiz))
    proyecto = (raiz / "ventas" / "cuentas" / "proyecto.md").read_text(encoding="utf-8")
    for paso in (PASO_FECHA, PASO_HECHO, PASO_HECHO_NOTA, PASO_DECIDIR):
        if "- " + paso not in proyecto:
            raise flujo.Montaje(f"la raíz de muestra ya no tiene el paso «{paso}» en ventas/cuentas/proyecto.md")
    return raiz


def bytes_de(raiz):
    return {p.relative_to(raiz).as_posix(): p.read_bytes() for p in sorted(raiz.rglob("*")) if p.is_file()}


def doc(id_, tipo, paso="", fecha_anterior="", fecha_nueva="", nota=""):
    return {"id": id_, "tipo": tipo, "proyecto": CUENTAS, "paso": paso, "fecha_anterior": fecha_anterior,
            "fecha_nueva": fecha_nueva, "nota": nota}


def sincronizar(raiz, cola, problemas):
    """Lo que imprime aplicar_cambios.py (un objeto JSON), o None con el porqué."""
    if not APLICAR.is_file():
        raise flujo.Montaje(f"no está {APLICAR}")
    f = raiz.parent / "cola.json"
    f.write_text(json.dumps(cola, ensure_ascii=False), encoding="utf-8")
    r = subprocess.run([sys.executable, "-I", str(APLICAR), str(raiz), str(f), "--cuenta", CUENTA], cwd=str(REPO),
                       stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                       errors="replace", timeout=120)
    try:
        j = json.loads(r.stdout)
        if not isinstance(j, dict):
            raise ValueError
    except ValueError:
        problemas.append(f"aplicar_cambios.py salió con {r.returncode} sin un objeto JSON: {(r.stdout + r.stderr).strip()[-300:]}")
        return None
    return j


def ids(j, clave):
    v = j.get(clave)
    return [x.get("id") for x in v if isinstance(x, dict)] if isinstance(v, list) else None


def lista(problemas, j, clave):
    v = ids(j, clave)
    if v is None:
        problemas.append(f"la salida de la sincronización no trae la lista «{clave}» (trae {sorted(j)})")
        return []
    return v


def claves_que_salen(problemas, j):
    for k in ("para_sesion", "propuestas"):
        if k in j:
            problemas.append(f"la salida de la sincronización aún trae «{k}»")


def escenarios(inf):
    problemas = []
    D = muestra()
    # la página: solo «hecho» y «fecha»
    paginas = []
    for f, args in (("paginaInicio", [D]), ("paginaInicio", [D, {"todo": True, "docs": "vigentes"}]),
                    ("paginaArea", [D, "ventas"]), ("paginaArea", [D, "operacion"]),
                    ("paginaProyecto", [D, CUENTAS, {"pasos": True}]), ("paginaProyecto", [D, CUENTAS]),
                    ("paginaProyecto", [D, CUENTAS, {"todo": False, "docs": "borradores"}]),
                    ("paginaProyecto", [D, "operacion--soporte"]), ("indice", [D, ""])):
        h = html_de(f, args, problemas)
        if h is None:
            break
        paginas.append((f, args, h))
    for f, args, h in paginas:
        que = f"{f}({', '.join(json.dumps(a, ensure_ascii=False) for a in args[1:])})"
        otras = sorted({at.get("data-marca") for at, _ in elementos(h, "data-marca")} - {"hecho", "fecha"})
        if otras:
            problemas.append(f"{que} trae data-marca con otros valores: {otras}")
        if re.search(r"<textarea", h, re.I):
            problemas.append(f"{que} trae un <textarea")
        for palabra in PROHIBIDOS:
            if re.search(r"\b" + palabra + r"\b", h):
                problemas.append(f"{que} dice «{palabra}»")
    # con la lista entera a la vista («ver.pasos»: sin él la página enseña 7 tareas, arreglos de la lectura de F13)
    proyecto = next((h for f, args, h in paginas if f == "paginaProyecto" and args[1] == CUENTAS), None)
    if proyecto is not None:
        sigue = seccion(proyecto, "Lo que sigue")
        marcas = [at.get("data-marca") for at, _ in elementos(sigue, "data-marca")]
        de_decidir = [p["texto"] for p in PASOS_CUENTAS if DECIDIR.search(p["texto"])]
        if set(de_decidir) != DE_DECIDIR:
            raise flujo.Montaje(f"la muestra no tiene los pasos de decidir que se esperan: {de_decidir}")
        if marcas.count("fecha") != len(PASOS_CUENTAS):
            problemas.append(f"«Lo que sigue» trae {marcas.count('fecha')} data-marca=\"fecha\", no uno por paso ({len(PASOS_CUENTAS)})")
        if marcas.count("hecho") != len(PASOS_CUENTAS) - len(de_decidir):
            problemas.append(f"«Lo que sigue» trae {marcas.count('hecho')} data-marca=\"hecho\", no uno por cada paso que no "
                             f"habla de decidir ({len(PASOS_CUENTAS) - len(de_decidir)})")
        copias = [t for _, t in elementos(sigue, "data-copia") if "Decidir con Claude" in t]
        if len(copias) != len(de_decidir):
            problemas.append(f"«Lo que sigue» trae {len(copias)} controles data-copia «Decidir con Claude», no uno por cada "
                             f"paso que habla de decidir ({len(de_decidir)})")
    # la sincronización: la fecha se escribe, los dos «hecho» se cierran
    raiz = raiz_copia()
    j = sincronizar(raiz, [doc("c-fecha", "fecha", PASO_FECHA, "2026-10-06", "2026-12-15"),
                           doc("c-hecho", "hecho", PASO_HECHO),
                           doc("c-hecho-nota", "hecho", PASO_HECHO_NOTA, nota="Ya se mandó a firma.")], problemas)
    if j is not None:
        if "c-fecha" not in lista(problemas, j, "aplicados"):
            problemas.append(f"la fecha nueva no está en «aplicados»: {json.dumps(j.get('aplicados'), ensure_ascii=False)[:200]}")
        md = (raiz / "ventas" / "cuentas" / "proyecto.md").read_text(encoding="utf-8")
        if "- Llamar a Cliente Uno antes del 2026-12-15 para cerrar la propuesta." not in md:
            problemas.append("proyecto.md no lleva la fecha nueva (2026-12-15) en el paso de la llamada")
        hechos = lista(problemas, j, "hechos")
        for i in ("c-hecho", "c-hecho-nota"):
            if i not in hechos:
                problemas.append(f"el «hecho» {i} no está en «hechos»")
        nota = [x for x in (j.get("hechos") or []) if isinstance(x, dict) and x.get("id") == "c-hecho-nota"]
        if nota and nota[0].get("nota") != "Ya se mandó a firma.":
            problemas.append(f"el «hecho» con nota no lleva su nota en «hechos»: {json.dumps(nota[0], ensure_ascii=False)[:160]}")
        if nota and nota[0].get("paso") != PASO_HECHO_NOTA:
            problemas.append(f"el «hecho» con nota no lleva su paso en «hechos»: {json.dumps(nota[0], ensure_ascii=False)[:160]}")
        fuera = ids(j, "fuera") or []
        if set(fuera) & {"c-fecha", "c-hecho", "c-hecho-nota"}:
            problemas.append(f"«fuera» trae marcas que se aplican: {fuera}")
        claves_que_salen(problemas, j)
    inf.escenario("The board marks only done and a new date (esencial)", problemas)


if __name__ == "__main__":
    flujo.principal("P59", escenarios)
