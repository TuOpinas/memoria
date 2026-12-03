#!/usr/bin/env python3
"""P61 · The drawing code leaves the board (esencial) (escenarios aprobados: Juanjo Jiménez-Alfaro, 2026-12-02).

- (esencial) The drawing code leaves the board. No SVG drawing code and no drawing data remain in `vista.html` or
  `generar_vista.py`. Both stay under 256 KiB, and the pull request writes their sizes.

Por vista.html y generar_vista.py como texto (y su tamaño en bytes, que esta prueba imprime para el pull request), y por
lo que el generador escribe en desarrollo/ventas--portal.json sobre la raíz de muestra de P05_lectores.py.
Uso, desde la raíz del repositorio: python3 -I pruebas/aceptacion/P61_dibujo_fuera_del_tablero.py (0 pasa, 1 falla, 2 no se montó).
"""
import pathlib, sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from P61_pagina_de_arriba_abajo import *  # noqa: E402,F401,F403  (lo común de P61)

LIMITE = 256 * 1024
PROHIBIDOS = (">>> trazado", "trazarDesarrollo", "dev-svg", "datos_disposicion", "datos_por_grupos", "el_sistema(",
              "componentes_flujo", "infraestructura_contenedores")
MAX_SVG = 2          # los dos iconos del tipo de proyecto
VENTANA = 400        # caracteres en los que un icono cierra su </svg>


def svgs_de_mas(t):
    """Los <svg> de vista.html que no son un icono: más de MAX_SVG, o sin </svg> en VENTANA caracteres, o con algo
    dentro que no es <path>."""
    malos = []
    ps = [m.start() for m in re.finditer(r"<svg\b", t, re.I)]
    if len(ps) > MAX_SVG:
        malos.append(f"hay {len(ps)} «<svg», más de {MAX_SVG} (los iconos del tipo de proyecto)")
    for i in ps:
        trozo = t[i:i + VENTANA]
        fin = re.search(r"</svg\s*>", trozo, re.I)
        if not fin:
            malos.append(f"el <svg> de la línea {t.count(chr(10), 0, i) + 1} no se cierra en {VENTANA} caracteres")
            continue
        abre = trozo.find(">")
        dentro = trozo[abre + 1:fin.start()]
        otras = [m.group(1) for m in re.finditer(r"</?\s*([A-Za-z][\w-]*)", dentro) if m.group(1).lower() != "path"]
        if otras:
            malos.append(f"el <svg> de la línea {t.count(chr(10), 0, i) + 1} trae dentro {sorted(set(otras))}, no solo <path>")
    return malos


def claves_en(x, buscadas, camino="desarrollo"):
    out = []
    if isinstance(x, dict):
        for k, v in x.items():
            if k in buscadas:
                out.append(f"{camino}.{k}")
            out += claves_en(v, buscadas, f"{camino}.{k}")
    elif isinstance(x, list):
        for i, v in enumerate(x):
            out += claves_en(v, buscadas, f"{camino}[{i}]")
    return out


def escenarios(inf):
    problemas = []
    vista = P59.VISTA
    for f in (vista, GENERADOR):
        if not f.is_file():
            raise flujo.Montaje(f"no está {f}")
        n = f.stat().st_size
        print(f"  tamaño: {f.relative_to(REPO)} pesa {n} bytes ({n / 1024:.1f} KiB; el límite es {LIMITE})")
        if n >= LIMITE:
            problemas.append(f"{f.relative_to(REPO)} pesa {n} bytes, {n - LIMITE} más que 256 KiB ({LIMITE})")
        t = f.read_text(encoding="utf-8", errors="replace")
        for p in PROHIBIDOS:
            if p in t:
                problemas.append(f"{f.relative_to(REPO)} aún trae «{p}» ({t.count(p)} veces)")
        if f == vista:
            problemas += [f"vista.html: {m}" for m in svgs_de_mas(t)]
    # añadido: los datos que escribe el generador no llevan datos de dibujo
    d = datos_de_desarrollo(*generar_en(raiz()), problemas)
    if d is not None:
        hay = claves_en(d, CLAVES_DIBUJO)
        if hay:
            problemas.append(f"desarrollo/ventas--portal.json aún lleva datos de dibujo: {hay[:6]}"
                             + (f" y {len(hay) - 6} más" if len(hay) > 6 else ""))
    inf.escenario("The drawing code leaves the board (esencial)", problemas)


if __name__ == "__main__":
    flujo.principal("P61", escenarios)
