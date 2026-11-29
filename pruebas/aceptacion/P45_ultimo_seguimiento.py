#!/usr/bin/env python3
"""P45 · When the last follow-up was, on the Desarrollo tab (escenarios aprobados: Juanjo Jiménez-Alfaro, 2026-11-28, en el plan).

- The date of the last follow-up is seen. Dado a last follow-up dated three days before the board was generated, and a
  plan and a design not changed after it, Cuando the Desarrollo tab shows, Entonces it says at its top «Último
  seguimiento: <date>, hace 3 días», with no warning.
- The plan or the design changed after it. Dado a plan updated after the last follow-up's date, Cuando the Desarrollo
  tab shows, Entonces the line warns that the plan changed after the last follow-up and the states may not match it; the
  same for the design.
- No follow-up yet. Dado a development project with no follow-up entry, Cuando the Desarrollo tab shows, Entonces it
  says «Sin seguimiento todavía».
- Asking for one. Dado the Desarrollo tab of `area/proyecto`, Cuando its button «Pedir seguimiento» is pressed, Entonces
  the phrase «haz el seguimiento de area/proyecto» is copied and the page says so.

Por el contrato del encargo (campo 3): dos funciones del bloque entre «// >>> ultimo seguimiento» y «// <<< ultimo
seguimiento» de vista.html, que se saca como texto y se corre con node como en P25_pestana_se_queda.py:
ultimoSeguimiento(fuentes, hoy) → {"fecha", "dias", "cambiaron"} y fraseSeguimiento(proyecto) → la frase; el bloque se
corre solo, así que no usa ayudantes de fuera. Y vista.html como texto, fuera de los comentarios (//…, /* … */ y <!-- … -->):
en cualquier sitio, también en el bloque, los rótulos «Último seguimiento» y «Pedir seguimiento»; y fuera del bloque
una llamada a ultimoSeguimiento( y otra a fraseSeguimiento(, para que la pestaña use el bloque. «Sin seguimiento todavía» y navigator.clipboard ya están hoy en la
página y no se miran. Y el generador sobre la raíz de muestra de P05: que el «fuentes» del proyecto
de desarrollo trae las fechas del plan, del diseño y del seguimiento. Dónde sale la línea, el aviso en pantalla y que
pulsar el botón copie y lo diga quedan para la verificación: lo dice RESUMEN.md.
Uso, desde la raíz del repositorio: python3 -I pruebas/aceptacion/P45_ultimo_seguimiento.py (0 pasa, 1 falla, 2 no se montó).
"""
import os, pathlib, re, sys

sys.dont_write_bytecode = True   # no deja __pycache__ en la carpeta
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from P21_lineas_que_se_siguen import flujo, correr, VISTA  # noqa: E402  (cómo se saca y se corre un bloque de la página)
from P05_lectores import (generar, pestana, saca, igual, MUESTRA, SEGUIMIENTO,  # noqa: E402  (la muestra y el generador)
                          FECHA_DISENO, FECHA_PLAN, FECHA_ULTIMO)

INICIO, FIN = "// >>> ultimo seguimiento", "// <<< ultimo seguimiento"
ULTIMO, PEDIR = "Último seguimiento", "Pedir seguimiento"


def fuentes(seguimiento, plan="2026-11-18", diseno="2026-11-15"):
    """Un «fuentes» como el de la vista de desarrollo; None en una fecha deja esa fuente en null."""
    return {"diseno": {"ruta": "ventas/portal/entregables/diseno.md", "actualizado": diseno} if diseno else None,
            "plan": {"ruta": "ventas/portal/entregables/plan.md", "actualizado": plan} if plan else None,
            "seguimiento": {"ruta": "ventas/portal/entregables/seguimiento.md", "fecha": seguimiento} if seguimiento else None}


def ultimo(problemas, f, hoy, tz=None):
    """ultimoSeguimiento(f, hoy) con node; con tz, node corre con TZ=tz (correr de P21 le pasa el entorno de la prueba)."""
    antes = os.environ.get("TZ")
    if tz is not None:
        os.environ["TZ"] = tz
    try:
        return correr(INICIO, FIN, "ultimoSeguimiento", [f, hoy], problemas)
    finally:
        if tz is not None:
            if antes is None:
                os.environ.pop("TZ", None)
            else:
                os.environ["TZ"] = antes


def resultado(problemas, que, f, hoy, esperado, tz=None):
    """ultimoSeguimiento(f, hoy) es esperado, mirando solo sus tres claves."""
    r = ultimo(problemas, f, hoy, tz)
    if r is None:
        return
    if not isinstance(r, dict):
        problemas.append(f"ultimoSeguimiento {que} da {r!r}, no un objeto")
        return
    igual(problemas, f"ultimoSeguimiento {que}", {k: r.get(k, "(no está)") for k in esperado}, esperado)


def sin_comentarios(texto):
    """El texto sin comentarios: primero // hasta el final de la línea (salvo el de «://», de una URL), para que un «*/»
    o un «/*» dentro de uno no corte de más; después /* … */ y <!-- … -->."""
    texto = re.sub(r"(?<!:)//[^\n]*", "", texto)
    texto = re.sub(r"/\*.*?\*/", " ", texto, flags=re.S)
    return re.sub(r"<!--.*?-->", " ", texto, flags=re.S)


def en_la_pagina(problemas, rotulo, llamada):
    """Que vista.html sin comentarios tiene el rótulo (en cualquier sitio, también dentro del bloque) y, fuera del
    bloque (de su línea de inicio a la de fin), la llamada."""
    if not VISTA.is_file():
        raise flujo.Montaje(f"no está la página del tablero en {VISTA}")
    lineas = VISTA.read_text(encoding="utf-8", errors="replace").split("\n")
    if rotulo not in sin_comentarios("\n".join(lineas)):
        problemas.append(f"la página del tablero no tiene «{rotulo}» en su código, fuera de los comentarios")
    ini = [i for i, l in enumerate(lineas) if l.lstrip().startswith(INICIO)]
    fin = [i for i, l in enumerate(lineas) if l.lstrip().startswith(FIN)]
    if len(ini) == 1 and len(fin) == 1 and fin[0] > ini[0]:
        lineas = lineas[:ini[0]] + lineas[fin[0] + 1:]
    if llamada not in sin_comentarios("\n".join(lineas)):
        problemas.append(f"la página del tablero no tiene «{llamada}» en su código, fuera de los comentarios y del bloque")


def fuentes_del_generador(problemas, cambios=()):
    d = pestana(*generar(cambios), problemas)
    if d is None:
        return None
    if "fuentes" not in d:
        problemas.append("desarrollo/ventas--portal.json no trae «fuentes»")
        return None
    return d["fuentes"]


def escenarios(inf):
    # 1 · El último seguimiento del 20, el tablero generado el 23, y el plan (18) y el diseño (15) de antes: fecha, hace
    #     3 días y nada que avisar. La página tiene el rótulo «Último seguimiento», y el generador da en «fuentes» las
    #     fechas de la muestra (plan 18, diseño 15, seguimiento 20). Añadido: entre meses (del 30 de octubre al 2 de
    #     noviembre, 3 días), y con el plan y el diseño del mismo día que el seguimiento (no son posteriores). Añadido:
    #     con el cambio de hora de primavera, del 6 al 9 de marzo con node en TZ=America/New_York, 3 días. La página
    #     usa el bloque: llama a ultimoSeguimiento( fuera de él (el rótulo puede estar en cualquier sitio, también dentro)
    problemas = []
    resultado(problemas, "con el seguimiento del 2026-11-20 y hoy 2026-11-23", fuentes("2026-11-20"), "2026-11-23",
              {"fecha": "2026-11-20", "dias": 3, "cambiaron": []})
    resultado(problemas, "con el seguimiento del 2026-10-30 y hoy 2026-11-02", fuentes("2026-10-30", "2026-10-20", "2026-10-10"),
              "2026-11-02", {"fecha": "2026-10-30", "dias": 3, "cambiaron": []})
    resultado(problemas, "con el plan y el diseño del mismo día que el seguimiento",
              fuentes("2026-11-20", "2026-11-20", "2026-11-20"), "2026-11-23",
              {"fecha": "2026-11-20", "dias": 3, "cambiaron": []})
    resultado(problemas, "con el seguimiento del 2026-03-06 y hoy 2026-03-09, en America/New_York (Añadido)",
              fuentes("2026-03-06", "2026-03-01", "2026-02-20"), "2026-03-09",
              {"fecha": "2026-03-06", "dias": 3, "cambiaron": []}, tz="America/New_York")
    en_la_pagina(problemas, ULTIMO, "ultimoSeguimiento(")
    f = fuentes_del_generador(problemas)
    if f is not None:
        igual(problemas, "la fecha del plan en «fuentes»", saca(f, "plan", "actualizado"), FECHA_PLAN)
        igual(problemas, "la fecha del diseño en «fuentes»", saca(f, "diseno", "actualizado"), FECHA_DISENO)
        igual(problemas, "la fecha del último seguimiento en «fuentes»", saca(f, "seguimiento", "fecha"), FECHA_ULTIMO)
    inf.escenario("The date of the last follow-up is seen", problemas)

    # 2 · El plan actualizado después del seguimiento: «cambiaron» trae "plan"; lo mismo con el diseño; con los dos,
    #     "plan" y después "diseno". Añadido: un plan o un diseño en null no cuentan como cambiados
    problemas = []
    for que, f, cambiaron in (
            ("con el plan del 21 y el seguimiento del 20", fuentes("2026-11-20", plan="2026-11-21"), ["plan"]),
            ("con el diseño del 22 y el seguimiento del 20", fuentes("2026-11-20", diseno="2026-11-22"), ["diseno"]),
            ("con el plan del 21, el diseño del 22 y el seguimiento del 20",
             fuentes("2026-11-20", plan="2026-11-21", diseno="2026-11-22"), ["plan", "diseno"]),
            ("con el plan y el diseño en null (Añadido)", fuentes("2026-11-20", plan=None, diseno=None), [])):
        resultado(problemas, que, f, "2026-11-23", {"fecha": "2026-11-20", "dias": 3, "cambiaron": cambiaron})
    inf.escenario("The plan or the design changed after it", problemas)

    # 3 · Sin entrada de seguimiento: fecha y días en null y nada cambiado, aunque el plan y el diseño tengan fecha (el
    #     rótulo «Sin seguimiento todavía» ya está hoy en la página: no se mira). Añadido: con el seguimiento de la muestra sin ninguna entrada,
    #     el generador da «seguimiento» en null (o con la fecha en null) y las fechas del plan y del diseño
    problemas = []
    resultado(problemas, "sin seguimiento", fuentes(None), "2026-11-23", {"fecha": None, "dias": None, "cambiaron": []})
    entradas = MUESTRA[SEGUIMIENTO].split("# Seguimiento\n", 1)[1]
    f = fuentes_del_generador(problemas, [(SEGUIMIENTO, entradas, "")])
    if f is not None:
        s = saca(f, "seguimiento")
        if not (s is None or (isinstance(s, dict) and s.get("fecha") is None)):
            problemas.append(f"con el seguimiento sin entradas, «seguimiento» de «fuentes» es {s!r}, no null")
        igual(problemas, "la fecha del plan en «fuentes», sin seguimiento", saca(f, "plan", "actualizado"), FECHA_PLAN)
        igual(problemas, "la fecha del diseño en «fuentes», sin seguimiento", saca(f, "diseno", "actualizado"), FECHA_DISENO)
    inf.escenario("No follow-up yet", problemas)

    # 4 · fraseSeguimiento("area/proyecto") da «haz el seguimiento de area/proyecto». La página tiene «Pedir
    #     seguimiento» en su código (también dentro del bloque) y llama a fraseSeguimiento( fuera del bloque (el botón);
    #     navigator.clipboard ya está hoy en la página y no se mira. Añadido: con «ventas/portal», «haz el seguimiento de ventas/portal»
    problemas = []
    for proyecto in ("area/proyecto", "ventas/portal"):
        r = correr(INICIO, FIN, "fraseSeguimiento", [proyecto], problemas)
        if r is not None:
            igual(problemas, f"fraseSeguimiento({proyecto!r})", r, f"haz el seguimiento de {proyecto}")
    en_la_pagina(problemas, PEDIR, "fraseSeguimiento(")
    inf.escenario("Asking for one", problemas)


if __name__ == "__main__":
    flujo.principal("P45", escenarios)
