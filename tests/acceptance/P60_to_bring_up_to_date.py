#!/usr/bin/env python3
"""P60 · Por poner al día (escenarios aprobados: Juanjo Jiménez-Alfaro, 2026-12-02, en la conversación: «Si», con su sí a
tomar la ruta de cada línea de permisos de su «de quién»: un cambio de un área copia «revisa los permisos de <área>», uno
de la raíz copia «revisa los permisos»).

- Por poner al día. It shows steps with a date overdue by more than 14 days and not done: five in view and «y N más».
  Under them, the maintenance's notices.

Por paginaCarpeta(D) del bloque «paginas» de view.html, corrida con node sobre el «D» de P60_only_the_administrator.py
(hoy 2026-12-03): en ventas--margenes, donde la cuenta no escribe, seis pasos vencidos hace más de 14 días (uno por una
marca «fecha» del tablero) y, sin salir, uno vencido hace justo 14, uno reciente, uno marcado hecho, uno que una marca
«fecha» lleva al futuro, un encabezado con fecha y uno sin fecha; un paso viejo en un proyecto cerrado y otro en uno
restringido; y los de ventas--cuentas, vencidos hace 14 días o menos. Los avisos del mantenimiento son las entradas de
D.meta.fuera sin «personas».
Uso, desde la raíz del repositorio: python3 -I tests/acceptance/P60_to_bring_up_to_date.py (0 pasa, 1 falla, 2 no se montó).
"""
import pathlib, sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from P60_only_the_administrator import *  # noqa: E402,F401,F403


def escenarios(inf):
    problemas = []
    D = muestra_p60()
    h = carpeta(D, problemas)
    if h is not None:
        sec = seccion(h, "Por poner al día")
        if not sec:
            problemas.append("la página Carpeta no trae la sección «Por poner al día»")
        filas = elementos(sec, "data-vencida")
        if len(filas) != 5:
            problemas.append(f"«Por poner al día» enseña {len(filas)} elementos data-vencida, no cinco (hay {len(EN_ORDEN)} vencidos)")
        for i, ((_, t), esperado) in enumerate(zip(filas, EN_ORDEN[:5])):
            if esperado not in t:
                problemas.append(f"el vencido {i + 1} no es «{esperado}» (del más viejo al más nuevo): «{t[:100]}»")
                break
        mas = elementos(sec, "data-mas")
        resto = len(EN_ORDEN) - 5
        if len(mas) != 1:
            problemas.append(f"«Por poner al día» trae {len(mas)} elementos data-mas (tiene que traer uno)")
        else:
            if mas[0][0].get("data-mas") != str(resto):
                problemas.append(f"data-mas vale «{mas[0][0].get('data-mas')}», no «{resto}»")
            if f"y {resto} más" not in mas[0][1]:
                problemas.append(f"el elemento data-mas no dice «y {resto} más»: «{mas[0][1]}»")
        t = texto(sec)
        for paso_ in NO_SALEN:
            if paso_ in t:
                problemas.append(f"«Por poner al día» trae «{paso_}», que no vence hace más de 14 días o no cuenta")
        # los avisos del mantenimiento, debajo
        avisos = elementos(h, "data-aviso-mant")
        mant = [f for f in FUERA if not f.get("personas")]
        if len(avisos) != len(mant):
            problemas.append(f"la página trae {len(avisos)} elementos data-aviso-mant, no uno por aviso del mantenimiento ({len(mant)})")
        for f in mant:
            que = f.get("guia") or f["carpeta"]
            if not any(que in x for _, x in avisos):
                problemas.append(f"ningún data-aviso-mant trae «{que}»")
        for f in FUERA:
            if f.get("personas") and any(f["guia"] in x for _, x in avisos):
                problemas.append(f"un data-aviso-mant trae «{f['guia']}», que es de «Quién es quién»")
        if avisos and filas and sec.find("data-aviso-mant") < sec.find("data-vencida"):
            problemas.append("los avisos del mantenimiento no están debajo de los pasos vencidos en «Por poner al día»")
    # con cuatro vencidos: los cuatro y sin «y N más»
    D = muestra_p60()
    m = next(p for p in D["proyectos"] if p["id"] == "ventas--margenes")
    m["pasos"] = [s for s in m["pasos"] if s["texto"] not in (VENCIDO_D, VENCIDO_E)]
    h = carpeta(D, problemas)
    if h is not None:
        sec = seccion(h, "Por poner al día")
        n = len(elementos(sec, "data-vencida"))
        if n != 4:
            problemas.append(f"con cuatro vencidos, «Por poner al día» enseña {n} elementos data-vencida, no cuatro")
        if elementos(sec, "data-mas"):
            problemas.append("con cuatro vencidos, «Por poner al día» aún trae data-mas")
    inf.escenario("Por poner al día", problemas)


if __name__ == "__main__":
    flow.principal("P60", escenarios)
