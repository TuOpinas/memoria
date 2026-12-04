---
estado: borrador
actualizado: AAAA-MM-DD
aportacion: "[Lo que este documento aporta, en una frase]"
basado_en: []
---

# Configuración de plataforma y repositorios

Lo imprescindible para que cada cambio se pueda rastrear y nadie libere directo a la rama principal. La mantiene quien administra y la comprueba quien acepta al montar el proyecto y cada vez que algo de esto cambia. Dos proyectos que comparten plataforma apuntan al mismo archivo, y lo mantiene el proyecto donde vive.

En cada estado: `cumple · AAAA-MM-DD`, `no cumple · AAAA-MM-DD`, `no aplica` o `excepción`. El porqué de un `no aplica` y la decisión de una `excepción` van en una nota debajo de su tabla.

## Plataforma

| # | Qué se cumple | Cómo se comprueba | Estado |
|---|---|---|---|
| PL1 | GitHub es de la empresa, pide verificación en dos pasos y su plan permite reglas en repositorios privados | En GitHub, la organización → Settings → Authentication security y Billing | |
| PL2 | Dos personas pueden administrar GitHub | En GitHub, la organización → People → filtro Owners | |
| PL3 | El dominio y la nube están a nombre de la empresa | El titular en el registrador y en la facturación de la nube | |
| PL4 | Hay un entorno de Release separado de Prod | Los entornos de la nube; con `no aplica`, la verificación corre sobre una vista previa o en local | |
| PL5 | Los secretos viven en un gestor de secretos, nunca en el código | El gestor tiene las claves | |
| PL6 | La base de datos se respalda sola y la restauración se ha probado | Los respaldos de la nube y la fecha de la última prueba | |
| PL7 | Si Prod se cae, avisa a una persona | El servicio de monitoreo y a quién avisa | |

## Repositorios
Una columna por repositorio de la línea «Repositorios:».

| # | Qué se cumple | Cómo se comprueba | [organización/repositorio] |
|---|---|---|---|
| R1 | Nada llega a la rama principal sin pull request, se une con squash y nadie se salta la regla | En GitHub, el repositorio → Settings → Rules: la regla de la rama principal, sin excepciones; en General, solo squash | |
| R2 | Las pruebas pasan antes de unir, también las de aceptación de las piezas activas; las pruebas de una pieza van en su pull request como primer commit, en borrador tienen que fallar y, listo para revisión, la pieza está en la lista; lo une quien acepta | En la regla de la rama principal, la suite de «Cómo se prueba», que deja fuera la carpeta de aceptación, y el check «pruebas de aceptación» (`.github/workflows/pruebas-aceptacion.yml`, con su carpeta, su lista y su corredor puestos, y el corredor sin leer configuración de fuera de la carpeta, que un pull request de código podría cambiar: con pytest, el paso de la plantilla con `PYTEST_DISABLE_PLUGIN_AUTOLOAD`, `PYTEST_ADDOPTS` y `PYTEST_PLUGINS`; con Vitest, solo la configuración de `CONFIG`, dentro de la carpeta; con un corredor propio, quien acepta revisa qué lee de fuera) son obligatorios; si quien acepta no es quien construye y tiene cuenta, un `CODEOWNERS` le pone en la carpeta y en el kit (el `CLAUDE.md`, los workflows, el corredor propio si lo hay y la configuración del repositorio: `CODEOWNERS` y `.github/dependabot.yml` o `.yaml`) (la lista no: cada pieza se añade en su propio pull request, y una pieza sale de ella solo con sus pruebas, con su pull request de escenarios o con su reversión), con la revisión de propietarios obligatoria. Con Vitest, cambiar la versión de Vitest, de lo que carga `CONFIG` o de Node (`.nvmrc`) es una dependencia nueva (regla 6 del `CLAUDE.md`). | |
| R3 | Ningún secreto entra en el código | En la regla de la rama principal, el control de secretos es obligatorio | |
| R4 | La base de datos cambia solo con migraciones nuevas, y una unida no se edita | Quien revisa el pull request; sin base de datos, `no aplica` | |
| R5 | A Prod solo llega lo que unió quien acepta (o el release que publicó): ese es el sí | Quién tiene permiso de unir a la rama principal y de publicar releases | |
| R6 | Cada pull request empieza por las piezas que lleva («P01 · …», «P01 + P02 · …»), o por «Escenarios · » y la pieza cuando sus pruebas van aparte; los cambios del kit (el `CLAUDE.md`, los workflows, el corredor propio, `CODEOWNERS`, `.github/dependabot.yml`) van con el código, sin título propio; una reversión, con el título que le da GitHub; los de bots, con el suyo | Los pull requests unidos desde la última auditoría (`auditoria.py`) | |
| R7 | El `CLAUDE.md` existe y tiene las reglas de la plantilla del kit | El archivo | |
| R8 | Las alertas de dependencias están encendidas | En GitHub, el repositorio → Settings → Advanced Security: Dependabot alerts | |
| R9 | El escaneo de secretos con protección al subir está encendido, donde el plan de GitHub lo da | En el mismo sitio: Secret scanning y Push protection; sin ellos en el plan, `no aplica` | |
| R10 | Con dos o más personas, Claude trabaja con una credencial propia que no puede unir, aprobar ni cambiar reglas | Los permisos de esa credencial en la organización y en la regla de la rama principal; con una persona, `no aplica` | |
| R11 | Con dos o más personas, los secretos de Prod viven en un entorno que solo usa la rama principal | En GitHub, el repositorio → Settings → Environments: el de Prod, limitado a la rama principal; con una persona, `no aplica` | |

R8 a R11 se comprueban a mano: la auditoría (`auditoria.py`) no las mira y las lista entre lo que no ve.

**El kit entero** se monta en este orden, y no a medias: la apertura de sesión dice lo que le falta a cada repositorio hasta que lo tenga.
1. Qué se construye: el diseño y sus prototipos, que aprueba quien acepta.
2. Cómo se construye: la arquitectura, que se genera del diseño y no se edita a mano.
3. Los roles, en la sección «Desarrollo» del `proyecto.md`: la sección ya existe desde que se creó el proyecto, y aquí se completan sus roles.
4. La plataforma y cada repositorio, que prepara quien administra antes de construir nada: esta configuración; en cada repositorio, un pull request con el `CLAUDE.md`, el control (`.github/workflows/pruebas-aceptacion.yml`, con su `CORREDOR`) y, si lo hay, el corredor propio; y la regla de la rama principal, con el check «pruebas de aceptación» obligatorio (R1 y R2). Mientras no exista la carpeta de aceptación, el check pasa.
5. El plan por fases, que aprueba quien acepta.
6. Los escenarios de las primeras piezas; con el código ya construido, los de las piezas que ya existen, que entran pasando (skill `development`).

Después, un cambio al kit (como dice R6) va con el código en el pull request que lo necesita, y lo une quien acepta: en su pull request corre ya la versión cambiada del control, así que lo mira quien une. La auditoría (`auditoria.py`) se pide cuando cambia la plataforma o cuando quien acepta quiere comprobarla; no tiene calendario.

## Verificación
Dónde encuentra la verificación la aplicación antes del sí (decisión tecnologia/metodologia-desarrollo#2026-11-19-8).

| | |
|---|---|
| Dónde corre | [Release; sin Release, la aplicación levantada desde el commit unido, con su comando; si unir publica, la candidata instalada en una raíz o un entorno de prueba] |
| Cuentas de prueba | [cuáles, y quién las da] |
| Datos de prueba | [de dónde salen, nunca de clientes] |
