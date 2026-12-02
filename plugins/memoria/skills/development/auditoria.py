#!/usr/bin/env python3
"""La auditoría de la configuración, a pedido: propone, con su evidencia, el estado de lo que GitHub deja ver.

Con lo que `recoger_github.py --auditoria` leyó de cada repositorio, propone el estado de R1 (sin pull request no se
llega a la rama principal, solo squash y nadie se salta la regla), R2 (el check «pruebas de aceptación» es obligatorio),
R3 (el control de secretos es obligatorio), R6 (cada pull request unido desde la última auditoría empieza por su pieza,
«Escenarios · », «Kit · », es una reversión o de un bot), PL1 (la organización pide verificación en dos pasos y tiene un
plan de pago) y PL2 (dos personas administran), junto al estado que tiene ahora cada fila, y lista lo que la API no ve,
para quien administra. Lo que no puede leer lo dice «sin comprobar», con el motivo: nunca lo adivina; tampoco lo que
depende de la protección clásica de la rama cuando no se pudo leer, salvo que los rulesets o sus checks obligatorios,
que se leen aparte, ya lo prueben. No escribe
nada sin --escribir, que es el sí de quien acepta: entonces cambia esas filas en el archivo de «Configuración de
plataforma» y de «Configuración de repositorios» con la fecha de hoy, en una sola escritura por archivo, sin tocar las
demás ni las que dicen «excepción» o «no aplica», y nombra lo que no pudo escribir. Sin esos archivos propone igual;
solo --escribir los necesita. Python 3.9, sin dependencias.

Uso:  auditoria.py <raíz> <área/proyecto> --datos <json> [--datos <json> …] [--json] [--escribir]

  --json      en lugar del texto, {"filas": {"R1": {"estado", "evidencia", "actual"}, …}, "sin_api": ["PL3", …],
              "escrita", "sin_tocar", "no_escritas"} (#2026-11-27-15); con varios repositorios, las filas de repositorio
              van como «R1 · owner/repo»

Sale con 0, con 3 si alguna fila queda «sin comprobar» y con 2 si no puede leer la raíz o los datos, o si con
--escribir no hay configuración donde escribir.
"""
import argparse, json, pathlib, re, sys

sys.path.append(str(pathlib.Path(__file__).resolve().parent))   # seguimiento.py y recoger_github.py, a su lado
import seguimiento as S  # noqa: E402  (la misma lectura de la memoria)
from recoger_github import (control, es_del_kit, en_aceptacion, arnes, piezas_del_titulo, pieza, revertido,  # noqa: E402
                            ID)

CUMPLE, NO_CUMPLE, SIN = "cumple", "no cumple", "sin comprobar"
PLATAFORMA, REPOSITORIO = ("PL1", "PL2"), ("R1", "R2", "R3", "R6")
SIN_API = ("PL3", "PL4", "PL5", "PL6", "PL7", "R4", "R5", "R7")   # las de la plantilla, sin archivo que leer
FILA = re.compile(r"^\s*\|\s*((?:PL|R)\d+)\s*\|")
SECRETOS = re.compile(r"\w*(?:secret|gitleaks|trufflehog)\w*", re.I)
NO_SE_TOCA = ("excepcion", "no aplica")


# ---------- los pull requests (de seguimiento.py hasta la 1.32.5: el seguimiento corto de la 2.0.0 no los usa) ----------
def es_bot(pr):
    return str(pr.get("user") or "").endswith("[bot]")


def control_de(datos):
    return control(datos.get("control"))


def clasificar(pr, ids_del_plan, c):
    """Qué es un pull request unido: ("pieza", [ids]), ("reversion", [ids]), ("escenarios", [ids]), ("kit", []),
    ("bot", []) o ("fuera", [motivo])."""
    titulo, archivos = pr.get("title") or "", pr.get("files") or []
    solo_workflows = bool(archivos) and all(a.startswith(".github/workflows/") for a in archivos)
    n, dentro = revertido(titulo)
    if n:
        ids = piezas_del_titulo(dentro)
        fuera = [i for i in ids if i not in ids_del_plan]
        if fuera:
            return ("fuera", [f"{'revierte' if n % 2 else 'devuelve'} {', '.join(fuera)}, que el plan no tiene"])
        return ("reversion", ids) if n % 2 else ("pieza", ids)
    m = re.match(r"^\s*Escenarios\s*·\s*(.*)$", titulo)
    if m:
        ids = [pieza(x) for x in re.findall(ID, m.group(1).split("·")[0])]
        ajenos = [a for a in archivos if not en_aceptacion(a, c) and a != c.get("ACTIVAS")]
        if ajenos:
            return ("fuera", [f"«Escenarios · » que toca fuera de las pruebas de aceptación ({', '.join(ajenos[:3])})"])
        return ("escenarios", ids)
    if re.match(r"^\s*Kit\s*·", titulo):
        ajenos = [a for a in archivos if not es_del_kit(a, c) and a not in (c.get("ACTIVAS"), c.get("CONFIG"))
                  and not arnes(a, c)]
        if ajenos:
            return ("fuera", [f"«Kit · » que cambia código ({', '.join(ajenos[:3])})"])
        return ("kit", [])
    if solo_workflows:
        return ("kit", [])
    ids = piezas_del_titulo(titulo)
    if ids:
        ajenos = [i for i in ids if i not in ids_del_plan]
        return ("fuera", [f"nombra {', '.join(ajenos)}, que el plan no tiene"]) if ajenos else ("pieza", ids)
    if es_bot(pr):
        return ("bot", [])
    return ("fuera", ["sin pieza"])


def cargar_datos(rutas):
    out = []
    for r in rutas:
        try:
            d = json.loads(pathlib.Path(r).read_text(encoding="utf-8"))
        except (OSError, ValueError) as e:
            raise S.Fallo(f"no se pueden leer los datos de {r}: {e}")
        for x in (d if isinstance(d, list) else [d]):
            if not isinstance(x, dict) or not x.get("repo"):
                raise S.Fallo(f"{r} no es la salida de recoger_github.py")
            out.append(x)
    return out


def regla(reglas, tipo):
    return next((r for r in reglas or [] if isinstance(r, dict) and r.get("type") == tipo), None)


def checks(reglas):
    r = [x for x in reglas or [] if isinstance(x, dict) and x.get("type") == "required_status_checks"]
    return [c.get("context") if isinstance(c, dict) else c for x in r
            for c in (x.get("parameters") or {}).get("required_status_checks") or []]


def sin_clasica(d, que, checks=False):
    """Si la protección clásica no se pudo leer, lo que no prueban los rulesets queda «sin comprobar»: puede que ella lo
    cumpla. None si se leyó (o no la hay), y con checks, también si se leyeron sus checks obligatorios."""
    if d.get("clasica") not in ("sin leer", "solo checks") or (checks and d.get("clasica") == "solo checks"):
        return None
    return SIN, f"{que}; {d.get('clasica_motivo') or 'la protección clásica no se pudo leer'}, y puede que ella lo exija"


def r1(d):
    if d.get("reglas") is None:
        return SIN, d.get("reglas_motivo") or "no se pudo leer la regla de la rama principal"
    rama = d.get("rama") or "la rama principal"
    pr = regla(d["reglas"], "pull_request")
    if pr is None:
        return sin_clasica(d, f"los rulesets de {rama} no exigen pull request") or \
            (NO_CUMPLE, f"la regla de {rama} no exige pull request")
    metodos = (pr.get("parameters") or {}).get("allowed_merge_methods")
    aj = d.get("ajustes") or {}
    if metodos != ["squash"] and any(aj.get(k) is None for k in ("allow_merge_commit", "allow_squash_merge", "allow_rebase_merge")):
        return SIN, ("no se leyeron los métodos de unión del repositorio: GitHub los da solo con permiso de escritura en el "
                     "contenido")
    solo_squash = metodos == ["squash"] or (aj.get("allow_squash_merge") and aj.get("allow_merge_commit") is False
                                            and aj.get("allow_rebase_merge") is False)
    if not solo_squash:   # la protección clásica no elige el método de unión: no hace falta leerla
        return NO_CUMPLE, (f"la regla de {rama} exige pull request pero deja unir con "
                           f"{', '.join(metodos or ['cualquier método'])} y el repositorio no admite solo squash")
    if d.get("bypass") is None:
        return SIN, f"la regla de {rama} exige pull request y solo squash; quién se la puede saltar: {d.get('bypass_motivo') or 'sin leer'}"
    if d["bypass"]:
        quien = ", ".join(str(b.get("actor_type") or "") + (f" {b.get('actor_id')}" if b.get("actor_id") else "")
                          for b in d["bypass"] if isinstance(b, dict))
        return sin_clasica(d, f"los rulesets de {rama} se los pueden saltar: {quien}") or \
            (NO_CUMPLE, f"la regla de {rama} exige pull request y solo squash, pero se la pueden saltar: {quien}")
    return CUMPLE, f"la regla de {rama} exige pull request, solo squash, y nadie se la puede saltar"


SOLO_EL_CHECK = "se mira solo que el check sea obligatorio en la regla; que las pruebas pasen lo ven el check y quien une"


def r2(d):
    if d.get("reglas") is None:
        return SIN, d.get("reglas_motivo") or "no se pudo leer la regla de la rama principal"
    rama = d.get("rama") or "la rama principal"
    cs = checks(d["reglas"])
    if any(S.clave(c) == S.clave(S.CHECK) for c in cs):
        return CUMPLE, f"la regla de {rama} exige los checks: {', '.join(cs)} ({SOLO_EL_CHECK})"
    falta = f"la regla de {rama} exige {('los checks: ' + ', '.join(cs)) if cs else 'ningún check'}; falta «{S.CHECK}»"
    return sin_clasica(d, falta, checks=True) or (NO_CUMPLE, f"{falta} ({SOLO_EL_CHECK})")


def r3(d):
    if d.get("reglas") is None:
        return SIN, d.get("reglas_motivo") or "no se pudo leer la regla de la rama principal"
    cs = checks(d["reglas"])
    s = [c for c in cs if SECRETOS.search(S.clave(c))]
    if s:
        return CUMPLE, f"el control de secretos es obligatorio: {', '.join(s)}"
    falta = f"ningún check obligatorio es de secretos ({', '.join(cs) or 'no hay checks obligatorios'})"
    m = SECRETOS.search(S.clave(d.get("como_se_prueba") or ""))
    if cs and m:   # «Cómo se prueba» nombra los secretos, y ningún check lleva ese nombre: pueden correr dentro de otro
        return SIN, f"{falta}; «Cómo se prueba» del CLAUDE.md dice «{m.group(0)}», y puede que corra dentro de otro check"
    sin_claude = d.get("como_se_prueba_motivo") or ""
    if cs and d.get("como_se_prueba") is None and sin_claude and sin_claude != "el repositorio no tiene CLAUDE.md":
        return SIN, f"{falta}; {sin_claude}, que diría si corren dentro de otro check"
    return sin_clasica(d, falta, checks=True) or (NO_CUMPLE, falta)


def r6(d, ids):
    desde = d.get("desde") or "la última auditoría"
    if not (d.get("completo") or {}).get("prs"):
        m = (d.get("completo_motivo") or {}).get("prs") or "no se leyó entera"
        return SIN, f"la lista de pull requests desde {desde} {m}: puede faltar alguno"
    c = control_de(d)
    malos = []
    for p in d.get("prs") or []:
        if not p.get("merged_at"):
            continue
        tipo, que = clasificar(p, ids, c)
        if tipo == "fuera" and (que[0] == "sin pieza" or que[0].startswith("«Kit · »")):
            malos.append(f"#{p['number']} «{p.get('title')}» ({que[0]})")
    if malos:
        return NO_CUMPLE, f"unidos desde {desde} sin el identificador de su pieza: {'; '.join(malos)}"
    return CUMPLE, f"todos los pull requests unidos desde {desde} empiezan por su pieza, «Escenarios · » o «Kit · », son reversiones o de bots"


def pl1(d):
    o = d.get("organizacion")
    if o is None:
        m = d.get("organizacion_motivo") or "no se pudo leer la organización"
        return (NO_CUMPLE if "cuenta personal" in m else SIN), m
    if o.get("dos_pasos") is None:
        return SIN, (f"la organización {o.get('login')} no deja ver si pide verificación en dos pasos: hace falta "
                     "el token de quien la administra")
    if o.get("dos_pasos") is False:
        return NO_CUMPLE, f"la organización {o.get('login')} no pide verificación en dos pasos"
    plan = o.get("plan")
    if not plan:
        return SIN, f"la organización {o.get('login')} pide verificación en dos pasos; su plan no se deja ver"
    if S.clave(plan) == "free":
        return NO_CUMPLE, f"la organización {o.get('login')} pide verificación en dos pasos, pero su plan (free) no permite reglas en repositorios privados"
    return CUMPLE, f"la organización {o.get('login')} pide verificación en dos pasos y su plan es {plan}"


def pl2(d):
    o = d.get("organizacion")
    if o is None:
        m = d.get("organizacion_motivo") or "no se pudo leer la organización"
        return (NO_CUMPLE if "cuenta personal" in m else SIN), m
    ps = [p for p in o.get("propietarios") or [] if p]
    if len(ps) >= 2:
        return CUMPLE, f"administran la organización {o.get('login')}: {', '.join(ps)}"
    if not o.get("propietarios_completo", True):
        return SIN, f"la lista de propietarios de {o.get('login')} llegó al límite"
    if o.get("dos_pasos") is None:   # sin los datos de propietario, puede que GitHub no enseñe los propietarios ocultos
        return SIN, (f"se ven como propietarios de {o.get('login')} solo {', '.join(ps) or 'nadie'}, y puede haber ocultos: "
                     "hace falta el token de quien la administra")
    return NO_CUMPLE, f"administra la organización {o.get('login')} solo {', '.join(ps) or 'nadie que se vea'}"


# ---------- la configuración ----------
def tablas(texto):
    """[(línea de títulos, [nº de línea de cada fila PL*/R*])] de las tablas del archivo."""
    out, lineas = [], texto.split("\n")
    i = 0
    while i < len(lineas):
        if lineas[i].strip().startswith("|"):
            j = i
            while j < len(lineas) and lineas[j].strip().startswith("|"):
                j += 1
            filas = [n for n in range(i + 2, j) if FILA.match(lineas[n])]
            if filas:
                out.append((i, filas))
            i = j
        else:
            i += 1
    return out


def celdas(linea):
    return [x.strip() for x in linea.strip().strip("|").split("|")]


def columna(titulos, repo, n_repos):
    """La columna de un repositorio en la tabla de repositorios: la que lo nombra; con uno solo, la última."""
    c = [S.clave(t.strip("`[] ")) for t in titulos]
    if S.clave(repo) in c:
        return c.index(S.clave(repo))
    return len(titulos) - 1 if n_repos == 1 and len(titulos) > 3 else None


def proponer(raiz, proyecto, datos):
    sec = S.seccion(raiz, proyecto)
    try:
        plan, _ = S.leer_plan(raiz, sec)
        ids = [p["id"] for p in plan["piezas"]]
    except S.Fallo:
        ids = []
    repos = sec.repositories or [d.get("repo") for d in datos]
    por_repo = {str(d.get("repo") or "").lower(): d for d in datos}
    varios = len(repos) > 1
    filas = {}   # nombre en el JSON: (fila, repo o None, estado, evidencia)
    for repo in repos:
        d = por_repo.get(str(repo).lower())
        for f, fn in (("R1", r1), ("R2", r2), ("R3", r3), ("R6", lambda x: r6(x, ids))):
            if d is None:
                e = (SIN, "no se recogió con recoger_github.py --auditoria")
            elif not d.get("acceso"):
                e = (SIN, d.get("motivo") or "sin acceso al repositorio")
            else:
                e = fn(d)
            filas[f"{f} · {repo}" if varios else f] = (f, repo, e[0], e[1])
    org = next((d for d in datos if d.get("acceso") and (d.get("organizacion") or "cuenta personal" in (d.get("organizacion_motivo") or ""))), None) \
        or next((d for d in datos if d.get("acceso")), None)
    for f, fn in (("PL1", pl1), ("PL2", pl2)):
        if org is None:
            e = (SIN, "no se pudo leer ningún repositorio")
        elif "organizacion" not in org:
            e = (SIN, "los datos no son de recoger_github.py --auditoria")
        else:
            e = fn(org)
        filas[f] = (f, None, e[0], e[1])
    return sec, filas, repos


def archivos_config(sec):
    """[(qué, ruta)] de las líneas de la sección que la tienen, y [clave] de las que no."""
    out, faltan = [], []
    for k, que in ((S.PLATFORM, "plataforma"), (S.REPOSITORY_CONFIG, "repositorios")):
        r = S.ruta(sec, k)
        (out.append((que, r)) if r else faltan.append(k))
    return out, faltan


def leer_config(raiz, sec):
    """{ruta: texto} de los archivos de configuración que se pueden leer, y [(ruta, por qué)] de los que no."""
    textos, malos = {}, []
    for _, rel in archivos_config(sec)[0]:
        if rel in textos:
            continue
        try:
            t = S.leer(S.en_raiz(raiz, rel))
        except S.Fallo as e:
            t, why = None, str(e)
        else:
            why = "no se puede leer"
        if t is None:
            malos.append((rel, why))
        else:
            textos[rel] = t
    return textos, malos


def ubicar(sec, textos, filas, repos):
    """Dónde va cada fila propuesta: {nombre: (ruta, nº de línea, columna, celda de ahora)}, y {nombre: por qué no}."""
    ques = {}
    for que, rel in archivos_config(sec)[0]:
        ques.setdefault(rel, set()).add(que)
    donde, motivo = {}, {}
    for rel, texto in textos.items():
        lineas = texto.split("\n")
        for i_tit, ns in tablas(texto):
            titulos = celdas(lineas[i_tit])
            for n in ns:
                c = celdas(lineas[n])
                for k, (fila, repo, _, _) in filas.items():
                    if c[0] != fila or k in donde:
                        continue
                    if fila.startswith("PL") and "plataforma" in ques[rel]:
                        donde[k] = (rel, n, len(c) - 1, c[-1])
                    elif fila.startswith("R") and "repositorios" in ques[rel]:
                        col = columna(titulos, repo, len(repos))
                        if col is not None and col < len(c):
                            donde[k] = (rel, n, col, c[col])
                        else:
                            motivo[k] = f"la tabla de {rel} no tiene la columna de {repo}"
    for k, (fila, _, _, _) in filas.items():
        if k not in donde and k not in motivo:
            motivo[k] = (f"{', '.join(textos)} no {'tienen' if len(textos) > 1 else 'tiene'} la fila {fila}" if textos
                         else "no hay archivo de configuración que leer")
    return donde, motivo


def sin_api(textos, propuestas):
    vistas, out = set(), []
    for texto in textos.values():
        for l in texto.split("\n"):
            m = FILA.match(l)
            if m and m.group(1) not in propuestas and m.group(1) not in vistas:
                vistas.add(m.group(1))
                out.append(m.group(1))
    return out if textos else list(SIN_API)


def intocable(celda):
    return any(S.clave(celda).startswith(x) for x in NO_SE_TOCA)


def escribir(raiz, filas, donde, hoy_):
    """Pone «<estado> · hoy» en las filas propuestas que se pueden escribir (no las «sin comprobar» ni las que dicen
    «excepción» o «no aplica») y «actualizado:» a hoy, una escritura por archivo. Devuelve las filas escritas."""
    escritas, por_archivo = [], {}
    for k, (fila, repo, estado, _) in filas.items():
        if k not in donde or estado == SIN or intocable(donde[k][3]):
            continue
        rel, n, col, _ = donde[k]
        por_archivo.setdefault(rel, []).append((n, col, f"{estado} · {hoy_}", k))
    for rel, cambios in por_archivo.items():
        p = S.en_raiz(raiz, rel)
        texto = S.leer(p)
        lineas = texto.split("\n")
        for n, col, valor, k in cambios:
            c = celdas(lineas[n])
            c[col] = valor
            lineas[n] = "| " + " | ".join(c) + " |"
            escritas.append(k)
        out = "\n".join(lineas)
        if out.startswith("---"):
            out = re.sub(r"^(actualizado:\s*).*$", lambda m: m.group(1) + hoy_, out, count=1, flags=re.M)
        if out != texto:
            tmp = p.with_name(p.name + ".tmp")
            tmp.write_text(out, encoding="utf-8")
            tmp.replace(p)
    return escritas


def texto_propuesta(filas, donde, motivo, faltan, escritas, escribir_, avisos):
    L = ["Auditoría de la configuración: lo que GitHub deja ver, con su evidencia y el estado que tiene ahora cada fila.", ""]
    for k, (_, _, estado, ev) in filas.items():
        ahora = f"ahora «{donde[k][3] or 'vacía'}»" if k in donde else "sin fila donde escribirla"
        toca = "; sin tocar: " + donde[k][3].split("·")[0].strip() if k in donde and intocable(donde[k][3]) else ""
        L.append(f"- {k}: {estado} ({ahora}{toca}). {ev[:1].upper() + ev[1:]}.")
    L += ["", "La API no ve, y lo comprueba quien administra: " + (", ".join(faltan) if faltan else "nada más") + "."]
    L += avisos
    no = [f"{k} ({motivo[k]})" for k in filas if k not in donde]
    if escribir_:
        L.append(f"Escrito con la fecha de hoy: {', '.join(escritas) or 'nada'}; lo «sin comprobar» y lo que dice «excepción» "
                 "o «no aplica» se queda como estaba.")
        if no:
            L.append(f"No se escribió, porque no hay dónde: {'; '.join(no)}.")
    else:
        L.append("No se escribió nada: con el sí de quien acepta, se escribe con --escribir.")
        if no:
            L.append(f"Con --escribir no se podría escribir: {'; '.join(no)}.")
    return "\n".join(L) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description="Propone el estado de la configuración con lo que GitHub deja ver.")
    ap.add_argument("raiz")
    ap.add_argument("proyecto")
    ap.add_argument("--datos", action="append", default=[], required=True)
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--escribir", action="store_true")
    a = ap.parse_args(argv)
    raiz = pathlib.Path(a.raiz)
    try:
        datos = cargar_datos(a.datos)
        sec, filas, repos = proponer(raiz, a.proyecto.strip("/"), datos)
        _, faltan_lineas = archivos_config(sec)
        textos, malos = leer_config(raiz, sec)
        avisos = [f"La sección dice «{k}: {sec.paths.get(k) or 'nada'}»: la propuesta no enseña el estado de ahora de esas filas."
                  for k in faltan_lineas] + [f"{rel}: {why}." for rel, why in malos]
        if a.escribir and (faltan_lineas or malos):
            raise S.Fallo("con --escribir hace falta la configuración: " + " ".join(avisos))
        donde, motivo = ubicar(sec, textos, filas, repos)
        escritas = escribir(raiz, filas, donde, S.hoy(raiz)) if a.escribir else []
        faltan = sin_api(textos, PLATAFORMA + REPOSITORIO)
    except S.Fallo as e:
        sys.stderr.write(f"auditoria.py: {e}\n")
        return 2
    if a.json:
        sys.stdout.write(json.dumps({"filas": {k: {"estado": v[2], "evidencia": v[3], "actual": donde[k][3] if k in donde else None}
                                               for k, v in filas.items()},
                                     "sin_api": faltan, "escrita": bool(escritas),
                                     "sin_tocar": [k for k in filas if k in donde and intocable(donde[k][3])],
                                     "no_escritas": {k: motivo[k] for k in filas if k not in donde}}, ensure_ascii=False) + "\n")
    else:
        sys.stdout.write(texto_propuesta(filas, donde, motivo, faltan, escritas, a.escribir, avisos))
    return 3 if any(v[2] == SIN for v in filas.values()) else 0


if __name__ == "__main__":
    sys.exit(main())
