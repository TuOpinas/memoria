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
ultimoSeguimiento(fuentes, hoy) → {"fecha", "dias", "cambiaron"} y fraseSeguimiento(proyecto) → la frase. Y vista.html
como texto: los rótulos «Último seguimiento», «Sin seguimiento todavía» y «Pedir seguimiento», y que el botón copie la
frase con el portapapeles del navegador. Y el generador sobre la raíz de muestra de P05: que el «fuentes» del proyecto
de desarrollo trae las fechas del plan, del diseño y del seguimiento. Dónde sale la línea, el aviso en pantalla y que
pulsar el botón copie y lo diga quedan para la verificación: lo dice RESUMEN.md.
Uso, desde la raíz del repositorio: python3 -I pruebas/aceptacion/P45_ultimo_seguimiento.py (0 pasa, 1 falla, 2 no se montó).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # no deja __pycache__ en la carpeta
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from P21_lineas_que_se_siguen import flujo, correr, bloque, VISTA  # noqa: E402  (cómo se saca y se corre un bloque de la página)
from P05_lectores import (generar, pestana, saca, igual, MUESTRA, SEGUIMIENTO,  # noqa: E402  (la muestra y el generador)
                          FECHA_DISENO, FECHA_PLAN, FECHA_ULTIMO)

INICIO, FIN = "// >>> ultimo seguimiento", "// <<< ultimo seguimiento"
ULTIMO, SIN, PEDIR = "Último seguimiento", "Sin seguimiento todavía", "Pedir seguimiento"
PORTAPAPELES = "navigator.clipboard"


def fuentes(seguimiento, plan="2026-11-18", diseno="2026-11-15"):
    """Un «fuentes» como el de la vista de desarrollo; None en una fecha deja esa fuente en null."""
    return {"diseno": {"ruta": "ventas/portal/entregables/diseno.md", "actualizado": diseno} if diseno else None,
            "plan": {"ruta": "ventas/portal/entregables/plan.md", "actualizado": plan} if plan else None,
            "seguimiento": {"ruta": "ventas/portal/entregables/seguimiento.md", "fecha": seguimiento} if seguimiento else None}


def ultimo(problemas, f, hoy):
    return correr(INICIO, FIN, "ultimoSeguimiento", [f, hoy], problemas)


def resultado(problemas, que, f, hoy, esperado):
    """ultimoSeguimiento(f, hoy) es esperado, mirando solo sus tres claves."""
    r = ultimo(problemas, f, hoy)
    if r is None:
        return
    if not isinstance(r, dict):
        problemas.append(f"ultimoSeguimiento {que} da {r!r}, no un objeto")
        return
    igual(problemas, f"ultimoSeguimiento {que}", {k: r.get(k, "(no está)") for k in esperado}, esperado)


def en_pagina(problemas, *cadenas):
    if not VISTA.is_file():
        raise flujo.Montaje(f"no está la página del tablero en {VISTA}")
    texto = VISTA.read_text(encoding="utf-8", errors="replace")
    for c in cadenas:
        if c not in texto:
            problemas.append(f"la página del tablero no tiene «{c}»")
    return texto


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
    #     noviembre, 3 días), y con el plan y el diseño del mismo día que el seguimiento (no son posteriores)
    problemas = []
    resultado(problemas, "con el seguimiento del 2026-11-20 y hoy 2026-11-23", fuentes("2026-11-20"), "2026-11-23",
              {"fecha": "2026-11-20", "dias": 3, "cambiaron": []})
    resultado(problemas, "con el seguimiento del 2026-10-30 y hoy 2026-11-02", fuentes("2026-10-30", "2026-10-20", "2026-10-10"),
              "2026-11-02", {"fecha": "2026-10-30", "dias": 3, "cambiaron": []})
    resultado(problemas, "con el plan y el diseño del mismo día que el seguimiento",
              fuentes("2026-11-20", "2026-11-20", "2026-11-20"), "2026-11-23",
              {"fecha": "2026-11-20", "dias": 3, "cambiaron": []})
    en_pagina(problemas, ULTIMO)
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

    # 3 · Sin entrada de seguimiento: fecha y días en null y nada cambiado, aunque el plan y el diseño tengan fecha. La
    #     página tiene el rótulo «Sin seguimiento todavía». Añadido: con el seguimiento de la muestra sin ninguna entrada,
    #     el generador da «seguimiento» en null (o con la fecha en null) y las fechas del plan y del diseño
    problemas = []
    resultado(problemas, "sin seguimiento", fuentes(None), "2026-11-23", {"fecha": None, "dias": None, "cambiaron": []})
    en_pagina(problemas, SIN)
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
    #     seguimiento», usa el portapapeles del navegador (navigator.clipboard) y llama a fraseSeguimiento fuera de su
    #     bloque (el botón). Añadido: con «ventas/portal», «haz el seguimiento de ventas/portal»
    problemas = []
    for proyecto in ("area/proyecto", "ventas/portal"):
        r = correr(INICIO, FIN, "fraseSeguimiento", [proyecto], problemas)
        if r is not None:
            igual(problemas, f"fraseSeguimiento({proyecto!r})", r, f"haz el seguimiento de {proyecto}")
    texto = en_pagina(problemas, PEDIR, PORTAPAPELES)
    b = bloque([], INICIO, FIN, "fraseSeguimiento")
    fuera = texto.replace(b, "") if b is not None else texto
    if "fraseSeguimiento(" not in fuera:
        problemas.append("la página no llama a fraseSeguimiento fuera de su bloque: el botón no copia la frase")
    inf.escenario("Asking for one", problemas)


if __name__ == "__main__":
    flujo.principal("P45", escenarios)
