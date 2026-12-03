#!/usr/bin/env python3
"""P59 · What F13 leaves out of the board (escenarios aprobados: Juanjo Jiménez-Alfaro, 2026-12-02).

- What F13 leaves out of the board: «Aplicar con Claude» no longer copies «aplica los permisos»; the page no longer
  cites «cerrar.md, paso 11»; the board's data no longer reads premises or challenges; no text names «Cuestionar», the
  director or the premises; the board no longer sends anyone to the «Cómo conectarte» recipe of `guia.md`.

Por vista.html leída como texto y por el generador (generar_vista.py) sobre una copia de pruebas/tablero/raiz, que tiene
base/premisas.md: su meta/estado.json no trae «premisas» ni «cuestionamientos».
Uso, desde la raíz del repositorio: python3 -I pruebas/aceptacion/P59_lo_que_deja_f13.py (0 pasa, 1 falla, 2 no se montó).
"""
import pathlib, sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from P59_solo_hecho_y_fecha import *  # noqa: E402,F401,F403  (la copia de la raíz de muestra)

TEXTOS = [("aplica los permisos", None), ("cerrar.md, paso 11", None), ("Cuestionar", None),
          ("director", r"\bdirector(a|es)?\b"), ("premisa", r"premisa"), ("Cómo conectarte", None)]


def escenarios(inf):
    problemas = []
    t = pagina_texto()
    for que, patron in TEXTOS:
        m = re.search(patron, t, re.I) if patron else (re.search(re.escape(que), t))
        if m:
            problemas.append(f"vista.html aún dice «{que}» («{t[max(0, m.start() - 30):m.end() + 30]}»)")
    if not GENERADOR.is_file():
        raise flujo.Montaje(f"no está {GENERADOR}")
    raiz = raiz_copia()
    if not (raiz / "base" / "premisas.md").is_file():
        raise flujo.Montaje("la raíz de muestra ya no tiene base/premisas.md")
    salida = raiz.parent / "salida"
    r = subprocess.run([sys.executable, "-I", str(GENERADOR), str(raiz), str(salida), "--version", "prueba"],
                       cwd=str(REPO), stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                       text=True, errors="replace", timeout=300)
    estado = salida / "meta" / "estado.json"
    if r.returncode != 0 or not estado.is_file():
        problemas.append(f"el generador salió con {r.returncode} sin meta/estado.json: {r.stdout.strip()[-300:]}")
    else:
        e = json.loads(estado.read_text(encoding="utf-8"))
        for clave in ("premisas", "cuestionamientos"):
            if clave in e:
                problemas.append(f"meta/estado.json aún trae «{clave}»")
    inf.escenario("What F13 leaves out of the board", problemas)


if __name__ == "__main__":
    flujo.principal("P59", escenarios)
