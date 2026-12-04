#!/usr/bin/env python3
"""P57 · A close from an account outside the project is refused (escenarios de la pieza, decisión
shared-memory/plugin-memoria#2026-12-01, punto 7 del alcance, y fila S5 de la revisión de simplificación).

- Who answers for the area writes. Dado the responsible of the project's area in guia.md's table, Cuando they close a
  session, Entonces the entry is written, as today.
- Who collaborates in the area writes. Dado an account in the area's «Colabora» column, Cuando it closes, Entonces the
  entry is written.
- Who collaborates in the project writes. Dado an account named only in the project's «Colabora:» line, Cuando it
  closes, Entonces the entry is written.
- Someone from another area is refused. Dado the responsible of another area, Cuando they close in this project,
  Entonces `close.py` writes nothing, exits with 1, and its error says who writes there (the area's responsible, by
  name) and what to do (be added to «Colabora:» or pass today's work to that person).
- Someone outside the root is refused. Dado an account that is in no row of guia.md, Cuando it closes, Entonces the same.
- A decision is refused too. Dado that outside account, Cuando it registers a decision mid-session (only «decisiones»),
  Entonces `decisiones.md` does not change and the error is the same.
- The check is refused too. Dado that outside account, Cuando it calls `--comprobar`, Entonces it exits with 1 and the
  same error, so the close is not prepared in vain.
- Reading stays open. Dado that outside account, Cuando it opens the session (`open.py`), Entonces the opening runs and
  prints the project.

Por close.py y open.py (plugins/decisionbits-local/skills/session/) sobre una raíz pequeña escrita aquí en una carpeta temporal.
Uso, desde la raíz del repositorio: python3 -I tests/acceptance/P57_close_from_outside.py (0 pasa, 1 falla, 2 no se montó).
"""
import atexit, json, pathlib, shutil, subprocess, sys, tempfile

sys.dont_write_bytecode = True
AQUI = pathlib.Path(__file__).resolve().parent
REPO = AQUI.parents[1]
SESION = REPO / "plugins" / "decisionbits-local" / "skills" / "session"
CERRAR, ABRIR = SESION / "close.py", SESION / "open.py"
PROYECTO = "ventas/campana"

ANA, ROSA, MARTA, PEDRO, OTRA = ("ana@muestra.mx", "rosa@muestra.mx", "marta@muestra.mx", "pedro@muestra.mx",
                                 "otra@muestra.mx")
LUIS, FERIA = "luis@muestra.mx", "ventas/feria"
CABECERA = "---\nestado: vigente\nactualizado: 2026-11-20\n---\n"
RAIZ = {
    "guia.md": CABECERA + "# Muestra\n\n## Qué es\nUna organización de muestra.\n\n## Áreas\n"
               "| Área | Qué lleva | Responsable | Colabora | Quién lee |\n|---|---|---|---|---|\n"
               "| ventas | Las ventas | Ana Pérez | Rosa Díaz | todos |\n"
               "| compras | Las compras | Pedro Gil | — | todos |\n\n"
               "## Quién es quién\n- Ana Pérez · ana@muestra.mx\n- Rosa Díaz · rosa@muestra.mx\n"
               "- Marta Ruiz · marta@muestra.mx\n- Pedro Gil · pedro@muestra.mx\n- Luis Romero · luis@muestra.mx\n",
    "metodo.md": "# Método de trabajo · versión 1.0.0\n",
    "ventas/area.md": CABECERA + "# Ventas\n\n## Proyectos\n- `campana/` — la campaña de fin de año\n",
    "compras/area.md": CABECERA + "# Compras\n\n## Proyectos\n",
    "ventas/campana/proyecto.md": CABECERA + "# Campaña\n\n## Estatus\n2026-11-20 · **Empezada.**\n\n"
                                  "## Objetivo\nLanzar la campaña de fin de año.\n\n## Siguientes pasos\n- Escribir el plan.\n\n"
                                  "## Quién participa\nResponsable: Ana Pérez\nColabora: Marta Ruiz\n",
    "ventas/campana/sesiones.md": CABECERA + "# Sesiones\n",
    # el responsable de un proyecto que no está en la fila de su área (revisión de F12, #2026-12-02)
    "ventas/feria/proyecto.md": CABECERA + "# Feria\n\n## Estatus\n2026-11-20 · **Empezada.**\n\n"
                                "## Objetivo\nIr a la feria.\n\n## Siguientes pasos\n- Reservar.\n\n"
                                "## Quién participa\nResponsable: Luis Romero (ventas)\n",
    "ventas/feria/sesiones.md": CABECERA + "# Sesiones\n",
    "ventas/feria/decisiones.md": CABECERA + "# Decisiones\n",
    "ventas/campana/decisiones.md": CABECERA + "# Decisiones\n",
}
SESION_HOY = {"sesion": "## 2026-12-01\nTema: el plan de la campaña.\nAvances: escrito el plan.\nSesión de: Prueba · plugin 2.0.0"}
DECISION = {"decisiones": ["## 2026-12-01 · La campaña sale en diciembre\nDecidió: Prueba\nPor qué: porque sí."]}


class Montaje(Exception):
    pass


def raiz_nueva():
    if not CERRAR.is_file() or not ABRIR.is_file():
        raise Montaje(f"no están close.py y open.py en {SESION}")
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="aceptacion-p57-"))
    atexit.register(shutil.rmtree, tmp, True)
    raiz = tmp / "raiz"
    for ruta, texto in RAIZ.items():
        (raiz / ruta).parent.mkdir(parents=True, exist_ok=True)
        (raiz / ruta).write_text(texto, encoding="utf-8")
    return raiz


def cerrar(cuenta, cambios, *extra, proyecto=PROYECTO):
    """Corre close.py con esa cuenta en una raíz nueva. Devuelve (código, JSON o None, salida, raíz)."""
    raiz = raiz_nueva()
    f = raiz.parent / "cambios.json"
    f.write_text(json.dumps(cambios, ensure_ascii=False), encoding="utf-8")
    r = subprocess.run([sys.executable, "-I", str(CERRAR), str(raiz), proyecto, str(f), "--cuenta", cuenta,
                        "--cualquier-fecha", "--sin-rotar", *extra], cwd=str(REPO), stdin=subprocess.DEVNULL,
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace")
    try:
        j = json.loads(r.stdout.strip().splitlines()[-1]) if r.stdout.strip() else None
    except ValueError:
        j = None
    return r.returncode, j, r.stdout, raiz


def escribe(cuenta, quien, problemas, proyecto=PROYECTO):
    rc, j, out, raiz = cerrar(cuenta, SESION_HOY, proyecto=proyecto)
    texto = (raiz / proyecto / "sesiones.md").read_text(encoding="utf-8")
    if rc != 0 or "## 2026-12-01" not in texto:
        problemas.append(f"{quien} ({cuenta}) no pudo cerrar: código {rc}, salida {out.strip()[-300:]}")


def rechazado(cuenta, quien, cambios, archivo, problemas, *extra):
    rc, j, out, raiz = cerrar(cuenta, cambios, *extra)
    antes = RAIZ[f"{PROYECTO}/{archivo}"]
    despues = (raiz / PROYECTO / archivo).read_text(encoding="utf-8")
    if despues != antes:
        problemas.append(f"{quien} ({cuenta}) escribió {archivo}: tenía que quedar igual")
    if rc != 1:
        problemas.append(f"{quien} ({cuenta}): close.py salió con {rc}, no con 1")
    error = (j or {}).get("error") or ""
    if not error:
        problemas.append(f"{quien} ({cuenta}): la salida no trae «error»: {out.strip()[-300:]}")
        return
    if "Ana Pérez" not in error:
        problemas.append(f"{quien} ({cuenta}): el error no dice que escribe Ana Pérez, la responsable del área: «{error}»")
    if "Colabora" not in error:
        problemas.append(f"{quien} ({cuenta}): el error no dice qué hacer (que la añadan en «Colabora:»): «{error}»")
    if cuenta not in error:
        problemas.append(f"{quien} ({cuenta}): el error no nombra la cuenta rechazada: «{error}»")


def apertura_coincide(cuenta, proyecto, problemas):
    """La apertura dice lo mismo que el cierre: el responsable del proyecto escribe aquí (revisión de F12)."""
    raiz = raiz_nueva()
    r = subprocess.run([sys.executable, "-I", str(ABRIR), str(raiz), proyecto, "--cuenta", cuenta], cwd=str(REPO),
                       stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace")
    cuenta_sec = r.stdout.split("=== ACCOUNT IN THE PROJECT", 1)[-1].split("===", 1)[0] if "=== ACCOUNT IN THE PROJECT" in r.stdout else ""
    if r.returncode != 0 or "does not write here" in cuenta_sec or not cuenta_sec.strip():
        problemas.append(f"la apertura no dice que {cuenta} escribe en {proyecto}: código {r.returncode}, «{cuenta_sec.strip()[:200]}»")


def lee(cuenta, problemas):
    raiz = raiz_nueva()
    r = subprocess.run([sys.executable, "-I", str(ABRIR), str(raiz), PROYECTO, "--cuenta", cuenta], cwd=str(REPO),
                       stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                       errors="replace")
    if r.returncode != 0 or "Lanzar la campaña" not in r.stdout:
        problemas.append(f"{cuenta} no pudo abrir la sesión para leer: código {r.returncode}, {r.stdout.strip()[-200:]}")


CASOS = [
    ("La responsable del área cierra", lambda p: escribe(ANA, "La responsable", p)),
    ("Quien colabora en el área cierra", lambda p: escribe(ROSA, "Quien colabora en el área", p)),
    ("Quien colabora en el proyecto cierra", lambda p: escribe(MARTA, "Quien colabora en el proyecto", p)),
    ("El responsable del proyecto cierra aunque no esté en la fila del área",
     lambda p: escribe(LUIS, "El responsable del proyecto", p, FERIA)),
    ("La apertura le dice al responsable del proyecto que escribe",
     lambda p: apertura_coincide(LUIS, FERIA, p)),
    ("El responsable de otra área no cierra aquí",
     lambda p: rechazado(PEDRO, "El de otra área", SESION_HOY, "sesiones.md", p)),
    ("Una cuenta que no está en la raíz no cierra",
     lambda p: rechazado(OTRA, "La de fuera", SESION_HOY, "sesiones.md", p)),
    ("Una decisión de una cuenta de fuera no se registra",
     lambda p: rechazado(OTRA, "La de fuera", DECISION, "decisiones.md", p)),
    ("La comprobación de una cuenta de fuera se rechaza",
     lambda p: rechazado(OTRA, "La de fuera", SESION_HOY, "sesiones.md", p, "--comprobar")),
    ("Una cuenta de fuera sigue pudiendo leer", lambda p: lee(OTRA, p)),
]


def main():
    fallos = 0
    try:
        for titulo, caso in CASOS:
            problemas = []
            caso(problemas)
            print(("PASA  " if not problemas else "FALLA ") + titulo)
            for x in problemas:
                print("      " + x)
            fallos += bool(problemas)
    except Montaje as ex:
        print(f"No se montó: {ex}")
        print("RESULTADO: no corrió")
        return 2
    print("RESULTADO: " + ("pasa" if not fallos else "falla"))
    return 1 if fallos else 0


if __name__ == "__main__":
    sys.exit(main())
