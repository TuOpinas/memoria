# Pruebas de aceptación · resumen para quien acepta

Escenarios aprobados por Juanjo Jiménez-Alfaro el 2026-11-22, en el plan (fase F1, versión 1.27.1). Este resumen está escrito a mano; desde la pieza P09 se genera desde las propias pruebas.

## Qué buscan

El kit entrega a cada proyecto una comprobación automática que GitHub corre en cada pull request. Aquí se llama «la comprobación»; los títulos de las pruebas la llaman «el check», que es lo mismo. Estas pruebas buscan que elija bien las pruebas de cada pieza, las corra todas de una vez y no deje pasar archivos o títulos mal puestos.

Una pieza está **activa** cuando sus pruebas ya cuentan: su pull request la añadió a la lista de piezas activas del repositorio. Las pruebas de una pieza que aún no está activa existen, fallan y no deben correr ni estorbar.

## Cómo están planteadas

Cada prueba arma un repositorio de mentira con un pull request de mentira, corre sobre él la comprobación tal como la entrega el kit y mira qué pasó: si quedó en verde o en rojo, qué pruebas corrieron y qué dijeron sus mensajes de error.

Cada fila de abajo lleva el título tal como lo imprime la prueba al correr, para poder casar un «FALLA» con su fila. Las filas marcadas **Añadido** no están en los escenarios aprobados: son casos de control, y se aprueban con este resumen.

Cuando se escribieron fallaban todas las filas menos una, y debían: las piezas aún no existían. Desde la 1.27.1 pasan. La columna «La pone en verde» dice qué pieza hace pasar cada fila.

## P01 · Selección exacta de la pieza

| Título que imprime | Situación | Tiene que pasar | La pone en verde |
|---|---|---|---|
| Solo corren las pruebas de la pieza | P1 está activa y su prueba pasa. P10 y AP1 tienen pruebas en la carpeta, que fallan, y no están activas; la de P10 lleva «P1_» en su nombre interno | Corre la prueba de P1 y ninguna de las otras; queda en verde | P01 |
| El fallo nombra a su pieza (falla P1, pasa P10) | P1 y P10 activas; la prueba de P1 falla | Queda en rojo, y el error nombra a P1 y no a P10 | P01 |
| **Añadido:** El fallo nombra a su pieza (falla P10, pasa P1) | Lo mismo, al revés | Queda en rojo, y el error nombra a P10 y no a P1 | P01 |
| **Añadido:** Con todas las pruebas pasando, el check queda en verde | P1 y P10 activas; las dos pasan | Corren las dos y queda en verde | P01 |

**Cambia un escenario aprobado, y pide tu aprobación.** El primero decía «P1 y P10 activas; al correr P1, solo corre la de P1». Con la pieza P02 todas las activas corren juntas, así que «correr solo P1» deja de existir. La prueba lo plantea así: P10 tiene pruebas pero aún no está activa, y no debe correr.

## P02 · Una sola corrida

| Título que imprime | Situación | Tiene que pasar | La pone en verde |
|---|---|---|---|
| Una corrida prueba todas las piezas activas | P1, P2 y P3 activas; fallan P1 y P3. **Añadido:** P4 tiene una prueba que falla y no está activa | Corren las tres en una sola corrida; queda en rojo, y el error nombra a P1 y a P3. **Añadido:** la de P4 no corre ni se nombra | P02, con P01 hecha |
| Una prueba saltada no cuenta como pasada (la saltada es de P1) | P1 y P2 activas; P1 tiene una prueba que pasa y otra que se salta | Queda en rojo y el error nombra a P1, no a P2 | P01 |
| **Añadido:** Una prueba saltada no cuenta como pasada (la saltada es de P2) | Lo mismo, al revés | Queda en rojo y el error nombra a P2, no a P1 | P01 |
| **Añadido:** Con todas las pruebas pasando, una sola corrida y el check en verde | P1, P2 y P3 activas y pasando; P4 falla y no está activa | Corren las tres en una sola corrida, no la de P4, y queda en verde | P02, con P01 hecha |

Las dos filas de la prueba saltada son un seguro: la comprobación de hoy ya rechaza las saltadas, y pasan en cuanto P01 está hecha. Están para que P02 no lo rompa.

## P03 · «Tiene pruebas» por el nombre del archivo

| Título que imprime | Situación | Tiene que pasar | La pone en verde |
|---|---|---|---|
| El archivo de una prueba empieza por su pieza (test_P1_extra.py) | Un pull request «Escenarios · P1» trae `P1_alta.py`, bien nombrado, y ese otro archivo | Queda en rojo, y el error nombra el archivo y dice que empieza por «P1_» | P03 |
| El archivo de una prueba empieza por su pieza (P1extra.py) | Lo mismo, con ese archivo | Lo mismo | P03 |
| El archivo de una prueba empieza por su pieza (extra_P1.py) | Lo mismo, con ese archivo | Lo mismo | P03 |
| **Añadido:** El archivo de una prueba empieza por su pieza (P2_extra.py) | Lo mismo, con un archivo de otra pieza | Lo mismo: en «Escenarios · P1» solo entran archivos de P1 | P03 |
| **Añadido:** Un pull request de escenarios bien nombrado queda en verde | «Escenarios · P1» con `P1_alta.py`, que falla porque la pieza no existe, y el archivo de apoyo `conftest.py`, que no es de ninguna pieza | Queda en verde | P01 |
| Un título mal escrito no se cuela («P01: alta») | P01 tiene pruebas; un pull request de código se titula así | Queda en rojo y el error dice que el título empieza «P01 · » | P03 |
| **Añadido:** Un título mal escrito no se cuela («P07: alta») | Lo mismo con P07, para que el mensaje no lleve «P01» fijo | Queda en rojo y el error dice «P07 · » | P03 |
| **Añadido:** Un título mal escrito no se cuela («P01 - alta») | Lo mismo con un guion en vez de dos puntos | Queda en rojo y el error dice «P01 · » | P03 |
| **Añadido:** Un título así, de una pieza sin pruebas, no falla por el título | P1 no tiene pruebas; sí las tienen P10 y P01, y un archivo de P01 lleva «P1» en el nombre. El pull request se titula «P1: algo» | Queda en verde. Es la única fila que hoy ya pasa | — |
| **Añadido:** El pull request de la pieza, bien titulado, queda en verde | «P01 · alta» añade P01 a la lista de activas, y su prueba pasa | Queda en verde | P01 |

## Lo que las pruebas piden de más

Además de lo marcado «Añadido», las pruebas exigen cinco cosas que tus escenarios no dicen con esas palabras:

1. El nombre de la pieza que falla tiene que ir en un mensaje de error de la comprobación, no en cualquier parte de la salida.
2. Ningún mensaje de error puede nombrar a una pieza que no falló entre las activas, ni a una que no está activa. Un error como «Falla P1 (activas: P1, P2, P3)» no vale.
3. La prueba que falla o se salta tiene que haber llegado a correr: no vale que la comprobación quede en rojo por otra razón.
4. «Queda en verde» quiere decir que la comprobación termina bien y sin ningún mensaje de error.
5. El error de un archivo mal nombrado tiene que traer el nombre del archivo y el prefijo «P1_» tal cual.

## P04 no está en este pull request

Su prueba es de otro tipo: el seguimiento lo hace Claude, sin programa, así que se prueba con una sesión real. Su escenario se retiró de aquí porque todavía no puede correr y no comprobaba la cita que no coincide con el plan. Vuelve en su propio pull request, con pull requests ya unidos, que es lo que mira el seguimiento.

## Lo que no es una prueba

- `correr.py` es el corredor propio del control: con archivos da `PASA`, `FALLA` o `NO_CORRIO` por cada uno, y por piezas termina con «N pasan · M fallan · K saltadas», que cuenta archivos de prueba, no filas de este resumen. Una prueba que no arranca o se salta no cuenta como pasada ni como fallo.
- `probar_control.py` comprueba que el control del repositorio es la plantilla con lo de memoria, y lo genera con `--escribe`.
- `flujo.py` arma el repositorio de mentira y corre la comprobación. Entiende una parte de lo que GitHub admite, que su cabecera lista; ante lo que no entiende, se detiene con un error en vez de correr otra cosa.

## Lo que queda sabido

- La regla del título se prueba con dos puntos y con guion, no con todas las formas de escribirlo mal.
- El seguro de las saltadas no cubre las pruebas marcadas «se espera que falle», que la comprobación de hoy también rechaza.
- Si se interrumpe con Ctrl-C a mitad, queda una carpeta temporal sin borrar.
- Con el bash de serie de un Mac las pruebas no corren: avisan y salen con error.

## Fase F2 · La vista de desarrollo del tablero

Escenarios aprobados por Juanjo Jiménez-Alfaro el 2026-11-23, en el plan (fase F2, versión 1.28.0).

**Cómo están planteadas.** Las cuatro piezas se prueban igual. Hay una organización de mentira, escrita dentro de la primera prueba: un área «ventas» con dos proyectos, «portal», que construye software (lleva la sección «Desarrollo», con su diseño, su plan, su seguimiento y un documento con el detalle de los datos), y «campaña», que no. Cada prueba la escribe en una carpeta temporal, le cambia lo que pide su escenario, genera el tablero sobre ella y lee lo que el tablero prepara para la pestaña Desarrollo del portal. No abre ningún navegador.

Hoy fallan todas las filas, y deben: el tablero todavía no prepara nada para esa pestaña. La columna «La pone en verde» dice qué pieza hace pasar cada fila.

**Lo que queda para la verificación en pantalla**, porque estas pruebas no lo ven: que la pestaña dibuje de verdad las columnas, las tarjetas, el flujo de pasos y los diagramas; que un clic abra el detalle de una fase, de una pieza o de una entidad; y que la marca «Desarrollo» se vea en cada sitio del tablero donde sale el proyecto. Las pruebas comprueban que todo eso está preparado con los datos correctos.

### P05 · Lectores y plantilla del diseño

| Título que imprime | Situación | Tiene que pasar | La pone en verde |
|---|---|---|---|
| Se lee un diseño hecho con la plantilla | El diseño del portal, hecho con la plantilla, con «Grupo» en los datos, «Entidades» en los conceptos y «Conecta con» en componentes e infraestructura | Salen el objetivo, los tres pasos de «Cómo funciona», las dos reglas con su excepción, y cada entidad con su grupo y sus relaciones, cada concepto con sus entidades, y cada componente y pieza de infraestructura con lo que conecta | P05 |
| Se leen un plan y su último seguimiento | El plan con dos fases y tres piezas, y un seguimiento con dos entradas: la de arriba (20 de noviembre) dice el estado de P01 y P02; la de abajo (10 de noviembre), el de las tres | Salen las fases con sus piezas, cada pieza con sus escenarios, y P01 y P02 con el estado y la fecha de la entrada de arriba. P03, que solo sale en la de abajo, no se lleva su estado de ahí | P05 |
| Una tabla que no se puede leer se nombra, no rompe (sin la columna «Grupo» de «Datos») | Al diseño le falta esa columna | El tablero se genera sin romperse, un aviso nombra «Grupo», y el objetivo, los pasos, las reglas, los conceptos, los componentes y la infraestructura salen enteros | P05 |
| **Añadido:** Una tabla que no se puede leer se nombra, no rompe (sin la sección «Reglas») | Al diseño le falta esa sección | Lo mismo: un aviso nombra «Reglas» y lo demás sale entero, entidades incluidas | P05 |

### P08 · Pestaña Desarrollo: resumen y plan

| Título que imprime | Situación | Tiene que pasar | La pone en verde |
|---|---|---|---|
| La pestaña muestra el resumen y el plan como tablero | El portal con su sección, diseño, plan y seguimiento | Salen el objetivo, los pasos de «Cómo funciona» en orden y las reglas; el plan, una columna por fase en el orden del plan (F1 con P01 y P02, F2 con P03), cada pieza con el estado del último seguimiento, y la fecha de ese seguimiento | P08, con P05 hecha |
| Una fase abre su detalle | La misma | Cada fase trae su frase «en llano», qué podrá hacer quién, su versión y su «Listo cuando», tal como los dice el plan | P08, con P05 hecha |
| Una pieza abre su detalle | La misma | Cada pieza trae qué entrega, sus escenarios (título y su Dado, Cuando y Entonces) y quién los aprobó y cuándo | P08, con P05 hecha |
| Cada fuente dice su fecha | La misma | Salen la fecha del diseño (15 de noviembre), la del plan (18) y la del seguimiento (20), cada una con el documento del que sale | P08, con P05 hecha |
| Sin seguimiento el plan se sigue viendo | El proyecto dice «Seguimiento: por crear» y no hay archivo de seguimiento | Salen las fases y las tres piezas, ninguna con estado, y un aviso del seguimiento dice que aún no lo hay | P08, con P05 hecha |
| Lo que no se puede leer se dice, y lo demás se pinta | La tabla de piezas del plan está escrita como una frase, no como tabla | Un aviso del plan dice que no se pudo leer, y el objetivo, los pasos y las reglas salen enteros | P08, con P05 hecha |
| Los proyectos de desarrollo llevan una marca | El portal, con la sección, y la campaña, sin ella | El portal lleva la marca «Desarrollo» y tiene pestaña; la campaña no tiene ni marca ni pestaña | P08 |

### P10 · El modelo de datos en la pestaña

| Título que imprime | Situación | Tiene que pasar | La pone en verde |
|---|---|---|---|
| Las entidades se dibujan con sus relaciones | Cuatro entidades en dos grupos (cliente y pedido en «Ventas», producto y categoría en «Catálogo»), con relaciones dentro de un grupo y entre los dos | Cada entidad sale con su grupo, cada relación con su tipo, y cada relación va a una entidad que está | P10, con P05 hecha |
| Una entidad muestra su detalle y sus conceptos | La línea «Detalle:» del diseño apunta a un documento con una fila para «cliente», y dos conceptos («Pedido» y «Cliente frecuente») la nombran | «cliente» trae los datos de su fila (campos y dónde se guarda) y esos dos conceptos | P10, con P05 hecha |
| Un desajuste se dice, no se esconde | El diseño tiene una entidad «factura» sin fila en el detalle, y el detalle una fila «envio» que el diseño no tiene | Salen las cinco entidades, y hay dos avisos de los datos: uno nombra «factura» y otro «envio» | P10, con P05 hecha |

### P11 · Componentes e infraestructura en la pestaña

| Título que imprime | Situación | Tiene que pasar | La pone en verde |
|---|---|---|---|
| Cada diagrama muestra qué se conecta con qué | Cuatro componentes y tres piezas de infraestructura, con «Conecta con» lleno | Cada fila sale como una caja con lo que conecta, y cada conexión va a otra caja de la misma tabla | P11, con P05 hecha |
| Una conexión a algo desconocido se dice | «Panel interno» conecta también con «Buzón», que no está en los componentes, y «Dominio» con «CDN», que no está en la infraestructura | Salen todas las cajas y las conexiones que sí existen; un aviso de los componentes nombra «Buzón» y uno de la infraestructura nombra «CDN» | P11, con P05 hecha |

### Cómo se leyó lo que el escenario no precisa

1. «Lo nombra» quiere decir que el texto de un aviso trae el nombre tal cual: «Grupo», «Reglas», «factura», «envio», «Buzón», «CDN».
2. En el escenario del seguimiento con dos entradas, a P03, que solo sale en la de abajo, no se le pide un estado concreto: solo que no se lleve el de esa entrada.
3. Sin la columna «Grupo», «lo demás» son las otras partes del diseño; no se exige que las entidades salgan.
4. «Sin romperse» quiere decir que el tablero se genera entero, como hoy: sale bien, no a medias.
5. Del resumen «en llano» de una fase se comprueba su frase; la tabla de pieza y qué arregla no se comprueba aquí: cada pieza de la fase ya sale con lo que entrega.
6. Cada relación se espera en la entidad donde el diseño la escribe, una sola vez, no repetida en la otra.
7. En un desajuste de datos se piden dos avisos, uno por cada cosa que no cuadra.
8. Con el plan entero no puede haber ningún aviso del plan: así el aviso de «no se pudo leer» no vale si sale siempre.

## Fase F4 · Los diagramas como camino, y el detalle en una ventana

Escenarios aprobados por Juanjo Jiménez-Alfaro el 2026-11-23, en el plan (fase F4, versión 1.29.0).

**Cómo están planteadas.** P16, P17 y P18, como las de F2: a la organización de mentira se le cambia lo que pide el escenario (una línea «Flujo:», la columna «Externo», las columnas Proveedor, Cuenta y Ambiente), se genera el tablero y se lee lo que prepara para la pestaña Desarrollo. P15 es de pantalla: lee la página del tablero como texto, sin abrirla.

Hoy fallan todas las filas, y deben. «La pone en verde» dice qué pieza hace pasar cada fila.

**Queda para la verificación en pantalla**: el dibujo de las tres vistas (la fila del flujo con lo de arriba y abajo, las flechas de los componentes, los contenedores con su etiqueta, el verbo sobre la línea); que lo externo se distinga por algo más que el color; que la ventana se abra con el foco dentro, que Esc y el clic fuera la cierren y el foco vuelva; que diga «Sin detalle»; y que la marca sea un icono, sin la palabra, con su texto también al pasar el ratón.

### P15 · El detalle en una ventana, y el icono

| Título que imprime | Situación | Tiene que pasar | La pone en verde |
|---|---|---|---|
| Una pieza se abre en una ventana | La página del tablero | Tiene una ventana (`<dialog`) | P15 |
| La ventana se cierra y devuelve el foco | La misma | Lo mismo: sin abrirla solo se ve que la ventana existe | P15 |
| Lo que no tiene nada que mostrar se dice | La misma | Tiene la ventana y el texto «Sin detalle» | P15 |
| La marca es un icono | La misma | Tiene, escrito tal cual, `aria-label="Proyecto de desarrollo"` | P15 |

### P16 · El modelo de datos como camino

| Título que imprime | Situación | Tiene que pasar | La pone en verde |
|---|---|---|---|
| El flujo es una fila, en su orden | «**Flujo:** cliente → pedido → producto» bajo «Datos», y otra línea «Flujo:» en «Componentes», antes | El flujo es cliente, pedido, producto; categoría va arriba y nada abajo. **Añadido:** cada entidad en un solo sitio, y ningún aviso pide «Flujo:» | P16, con P05 hecha |
| **Añadido:** El flujo es una fila, en su orden (lo que recibe dos flechas va abajo) | «Flujo: cliente → pedido», y cliente se relaciona con producto: a producto apuntan cliente y pedido | Producto va abajo, categoría arriba | P16, con P05 hecha |
| Una relación lleva su verbo | La relación de producto se escribe «categoria (vive en)» | Lleva el verbo «vive en» y el tipo vacío. **Añadido:** la de cliente sigue como en la 1.28.0, «1:N» sin verbo | P16, con P05 hecha |
| Sin flujo se dibuja como antes | La muestra tal cual | Las entidades y relaciones como en la 1.28.0, sin disposición en fila, y un aviso de los datos pide «Flujo:» | P16, con P05 hecha |
| Una entidad desconocida en el flujo se dice | «Flujo: cliente -> pedido -> envio -> producto» (sin negrita, con «->»); «envio» no está en «Datos» | Las entidades enteras, el flujo cliente, pedido, producto, y un aviso de los datos nombra «envio» | P16, con P05 hecha |

### P17 · Los componentes como recorrido

| Título que imprime | Situación | Tiene que pasar | La pone en verde |
|---|---|---|---|
| El recorrido es una fila de flechas | «Componentes» con la columna «Externo» y «**Flujo:** Tienda web → API → Motor de pagos»; «Datos» con su propia línea «Flujo:» | El recorrido es Tienda web, API, Motor de pagos, y las cuatro cajas salen con lo que conectan y si son externas | P17, con P05 hecha |
| Lo externo se distingue, no solo por el color | «Motor de pagos» con «sí» en «Externo»; los demás, vacía; sin línea «Flujo:» | Motor de pagos es externo y los otros tres propios. **Añadido:** sin «Flujo:» no hay recorrido | P17, con P05 hecha |
| Una conexión a algo desconocido se dice | La tabla nueva, «Flujo: Tienda web -> API -> Motor de pagos» (sin negrita, con «->»), y «Panel interno» conecta también con «Buzón», que no está | Un aviso de los componentes nombra «Buzón», y salen las cajas, lo externo y el recorrido | P17, con P05 hecha |

### P18 · La infraestructura por proveedor y cuenta

| Título que imprime | Situación | Tiene que pasar | La pone en verde |
|---|---|---|---|
| Un contenedor por proveedor y cuenta | Con Proveedor, Cuenta y Ambiente: servidor web y base de datos en Nube · tienda-prod; dominio en Nube · cuenta-dominios | Dos contenedores, en ese orden: Nube · tienda-prod · producción con las dos piezas, y Nube · cuenta-dominios con el dominio. Cada pieza lleva su proveedor, cuenta y ambiente. **Añadido:** ningún aviso pide separar por proveedor | P18, con P05 hecha |
| La columna vieja se sigue dibujando | La muestra tal cual, con «Dónde» | Una caja por fila con lo que conecta, sin contenedores, y un aviso de la infraestructura nombra «Proveedor» | P18, con P05 hecha |
| Un servicio externo tiene su propio contenedor | Una fila más, «Carpeta de comprobantes», en Google Drive con la cuenta del cliente, entre las dos de tienda-prod | Un contenedor para ella sola, entre el de tienda-prod (con sus dos piezas) y el de cuenta-dominios | P18, con P05 hecha |

### Cómo se leyó lo que el escenario no precisa

1. «En una fila, en su orden» es la lista del flujo en el orden de la línea; abajo van las entidades que reciben dos o más relaciones escritas en filas del flujo; arriba, las demás.
2. Una relación con solo cardinalidad sigue como en la 1.28.0, sin verbo (así no cambian P05 ni P10); una con verbo lleva el tipo vacío.
3. «Lo nombra» y «dice qué añadir»: el texto de un aviso trae «envio», «Buzón», «Flujo:» o «Proveedor» tal cual.
4. La columna «Externo» va antes de «Conecta con»; «sí» es externo y la celda vacía, propio.
5. En la conexión desconocida de P17, «lo demás» es lo de la 1.29.0: cajas, lo externo y el recorrido. El aviso de «Buzón» ya sale hoy (lo pide P11); la fila falla por lo demás.
6. Los contenedores se comparan por proveedor, cuenta, ambiente y piezas, en orden; si traen más datos, no se miran.
7. El servicio externo se reconoce por otro proveedor y otra cuenta: el contrato no tiene marca de «del cliente».

### Lo que queda sabido

- Si dos filas comparten proveedor y cuenta pero no ambiente, el contrato no dice qué ambiente lleva el contenedor: la muestra usa uno solo.
- «Sin detalle» ya está hoy en la página (la ficha de una entidad sin detalle): la fila 3 de P15 solo prueba, de hecho, que hay ventana.
- P15 busca el atributo escrito exactamente `aria-label="Proyecto de desarrollo"`: otra forma de dar el mismo texto a los lectores de pantalla no la cuenta.

## P23 · La apertura conecta los repositorios

Escenarios aprobados por Juanjo Jiménez-Alfaro el 2026-11-23, en el plan.

**Cómo están planteadas.** La prueba escribe la misma organización de mentira de F2 en una carpeta temporal, abre la sesión de un proyecto con la apertura del plugin, como la cuenta de Ana Pérez, y lee lo que la apertura le pide a la sesión que responda: su lista de pasos numerados. El portal construye software y su sección «Desarrollo» dice «Repositorios: muestra/portal»; la campaña no tiene esa sección.

Hoy fallan las tres primeras filas, y deben: la apertura todavía no nombra los repositorios. La cuarta ya pasa hoy: la apertura de la campaña no habla de repositorios porque todavía no lo hace en ningún proyecto; está para que P23 no lo rompa.

**Queda para la verificación en pantalla**: que la sesión conecte de verdad cada repositorio con escritura antes de trabajar, y que, si uno no se puede conectar, lo diga en una línea con el motivo y siga. Eso lo hace el modelo con su herramienta de repositorios; la prueba solo comprueba que la apertura se lo pide.

| Título que imprime | Situación | Tiene que pasar | La pone en verde |
|---|---|---|---|
| La apertura nombra los repositorios que conectar | Se abre el portal, con «Repositorios: muestra/portal» | Un paso nombra `muestra/portal` tal cual y dice «con escritura» y «antes de trabajar» | P23 |
| **Añadido:** La apertura nombra los repositorios que conectar (dos repositorios) | La línea dice «Repositorios: muestra/portal · muestra/api» | Un mismo paso nombra los dos y dice «con escritura» y «antes de trabajar» | P23 |
| Un repositorio que no se puede conectar se dice | Se abre el portal | El paso que nombra `muestra/portal` dice «una línea», «motivo» y «sigue» | P23 |
| En otros proyectos no se dice nada | Se abre la campaña, sin «Desarrollo» | Lo que la apertura pide responder tiene pasos, y en ningún sitio dice «repositorio» ni «con escritura» | ya pasa hoy |

La fila de dos repositorios sale del contrato de la pieza, no de un escenario aparte: es cómo se comprueba «cada uno».

### Cómo se leyó lo que el escenario no precisa

1. «Lo que responde la apertura» es su sección «=== RESPUESTA», hasta la siguiente «=== » o el final; un paso va desde su «1. » hasta el siguiente número, aunque ocupe varias líneas.
2. Los nombres de los repositorios se buscan tal cual, con sus mayúsculas; «con escritura», «antes de trabajar», «una línea», «motivo» y «sigue» se buscan sin distinguir mayúsculas («Con escritura» también vale).
3. «Se dice en una línea con el motivo, y se sigue» se comprueba en el mismo paso que nombra los repositorios, no en otro.
4. En la campaña, «nada sobre repositorios» se mira en toda la apertura, no solo en lo que pide responder. **Añadido:** se pide que haya pasos, para que la fila no pase porque la apertura no diga nada de nada.

### Lo que queda sabido

- Un repositorio que no se puede conectar no se puede simular desde la apertura: la prueba no distingue qué repositorio falla, solo que el paso pide decirlo y seguir.
- La prueba busca palabras, no el sentido: un paso que dijera «no conectes con escritura… antes de trabajar» también pasaría. Eso lo ve quien verifica.

## Fase F5 · El tablero se lee de un vistazo

Escenarios aprobados por Juanjo Jiménez-Alfaro el 2026-11-23, en el plan (fase F5, versión 1.29.1): los dos nuevos de P15 y los de P19, P20, P21, P22 y P25.

**Cómo están planteadas.** Hay dos maneras de mirar.

- **Lo que el tablero prepara.** Como en F2 y F4: a la organización de mentira se le cambia lo que pide el escenario (una columna «En corto», una base, las columnas «Horas» y «Para antes»), se genera el tablero y se lee lo que prepara para la pestaña Desarrollo.
- **El dibujo.** P19, P20 y P21 miran además el dibujo. La página del tablero tendrá un trozo que calcula dónde va cada caja, cada línea y cada verbo. La prueba saca ese trozo de la página, lo corre aparte (con node) sobre lo que preparó el tablero y mide el resultado en píxeles. No abre ningún navegador.
- P21 se corre sobre dos muestras: el diseño de plugin-memoria tal cual y uno con la forma del de product-design (la nueva, con «En corto», ocho entidades y dos componentes externos) y otros nombres.
- P25 saca de la página, igual, el trozo que decide con qué pestaña se abre un proyecto, y lo corre aparte.
- P15 lee la página como texto, igual que en F4.

Hoy fallan todas las filas, y deben: la pieza que las pone en verde aún no existe. Las cuatro filas de P15 de F4 siguen pasando y no cambian.

**Lo que queda para la verificación en pantalla**, porque estas pruebas no lo ven:
- P15: que el icono se vea detrás de un nombre cortado, y que el tooltip salga al pasar el ratón, al enfocar y al tocar.
- P19: los colores de verdad, que la caja enseñe su línea corta bajo el nombre, y que la ventana de una caja diga su rol con palabras.
- P20: que la ventana de una entidad liste su relación con la base.
- P21: que un dibujo ancho se desplace de lado.
- P22: las horas y la marca en la tarjeta, la suma en la fase y lo que dice la ventana.
- P25: que al elegir otro proyecto en el menú lateral se abra de verdad en esa pestaña, y que desde Estatus a otro proyecto de desarrollo siga en Estatus.
- P20: que la banda quede debajo del flujo.
- P19 a P21: que lo que se ve sea lo que calculó el trazado (sin cruces, verbos libres, letra de 13 px) en los dos diseños reales, y que la infraestructura lleve sus contenedores.
- P15: el icono en los tres sitios (menú lateral, su área y junto al título).

Todo esto se recorre sobre la candidata, con los diseños reales de product-design y plugin-memoria.

### P15 · El icono, siempre visto y explicado (F5)

| Título que imprime | Situación | Tiene que pasar | La pone en verde |
|---|---|---|---|
| El icono sobrevive a un nombre largo | La página del tablero | El nombre del menú lateral va en su propio elemento (`class="side-nombre"`), y la página lo corta con «…» (una regla de `.side-nombre` con `text-overflow:ellipsis`) | P15 |
| El icono se explica al momento | La misma | El icono lleva el tooltip propio del tablero (`data-tip="Proyecto de desarrollo"`). **Añadido:** que no quede el del navegador (`title="Proyecto de desarrollo"`, que hoy sí está) | P15 |

### P19 · Cajas que dicen qué son

| Título que imprime | Situación | Tiene que pasar | La pone en verde |
|---|---|---|---|
| Una caja lleva su línea corta | «En corto» en las tres secciones, en otro sitio en cada una (segunda columna en «Datos», última en «Componentes», tercera en «Infraestructura»), con una celda vacía en cada sección | Cada fila trae su línea corta tal cual, o vacía si la celda lo está. **Añadido:** la columna en otra posición en cada sección | P19 |
| Sin la columna nada cambia | La muestra tal cual | Cada caja trae la línea corta vacía, y ningún aviso nombra «En corto» | P19 |
| El color dice el rol | En «Componentes»: el flujo «Tienda web → API»; «Motor de pagos» es externo; «Buzón» recibe una línea y no saca ninguna; «Panel interno» saca líneas sin estar en el flujo | Tienda web y API son del flujo; Buzón es destino; Motor de pagos y Panel interno, del resto: salen los tres roles, y el externo va con el resto. **Añadido:** en «Datos» (el flujo cliente → pedido → producto, con categoría de base), los tres del flujo son del flujo y la base es del resto; en la infraestructura, que no tiene flujo, la base de datos es destino y las otras dos, del flujo | P19 |
| La leyenda nombra los roles | La misma, con la infraestructura sin conexiones (todo del resto) | Componentes tiene tres roles y Datos dos: su leyenda trae una entrada por cada rol, cada una con texto. **Añadido:** la infraestructura tiene uno solo y su leyenda va vacía | P19 |

### P20 · La base compartida, sin líneas

En todas las filas, la organización de mentira tiene el flujo «cliente → pedido → producto», y pedido y producto apuntan a «categoría», que queda fuera: categoría es la base. Pedido → producto lleva el verbo «lleva».

| Título que imprime | Situación | Tiene que pasar | La pone en verde |
|---|---|---|---|
| La base es una banda sin líneas | Esa | Las dos relaciones hacia categoría van marcadas como relaciones con la base, y las demás no. En el dibujo, categoría está en la banda, y ninguna línea llega a ella ni sale de ella. **Añadido:** con el diseño de plugin-memoria, donde la base, «Project», apunta a «Area», tampoco sale ninguna línea de «Project» | P20 |
| **Añadido:** La base es una banda sin líneas (sin «Flujo:» no hay base) | Las mismas relaciones, sin la línea «Flujo:» | Ninguna relación va marcada, y no hay banda | P20 |
| Las relaciones con la base se siguen contando | Esa | La relación producto → categoría sigue ahí con su verbo «vive en», marcada como relación con la base, y el dibujo trae una nota que dice dónde están | P20 |
| Cualquier otra relación guarda su línea | Esa | Pedido → producto tiene su línea y su verbo «lleva» | P20 |

### P21 · Líneas que se pueden seguir

Las tres vistas (datos, componentes, infraestructura) de los dos diseños de muestra.

| Título que imprime | Situación | Tiene que pasar | La pone en verde |
|---|---|---|---|
| Ninguna línea pasa por encima de una caja | Las seis vistas | Cada tramo de cada línea es horizontal o vertical. Ningún tramo pasa por dentro de una caja que no sea una de las dos que une. **Añadido:** cada fila es una caja; cada relación o conexión tiene su línea; y cada línea sale de su caja y llega a la otra (cada extremo puede quedar hasta a 12 px de su caja, el sitio de la punta de flecha) | P21 |
| Un verbo va en un tramo libre | Las mismas | Ningún verbo se monta sobre una caja (tampoco sobre las dos que une) ni sobre otro verbo. **Añadido:** cada relación con verbo que se dibuja tiene el suyo; las que van a la base o salen de ella no se dibujan ni lo llevan | P21 |
| El texto guarda su tamaño | Las mismas | La página declara que su letra más pequeña es de 13 px o más, en cada dibujo | P21 |
| Un rótulo largo pasa a dos líneas | Las mismas, y además una caja de componentes con un nombre de 70 letras | Cada rótulo de caja y de contenedor tiene una o dos líneas. Uno de una línea va entero. Uno de dos líneas forma, junto, el texto entero; si se corta, se corta al final de la segunda línea con «…» y el tooltip lleva el texto entero. El de 70 letras va en dos líneas | P21 |

### P22 · Horas y paradas en el plan

| Título que imprime | Situación | Tiene que pasar | La pone en verde |
|---|---|---|---|
| Una pieza enseña sus horas | «Horas» y «Para antes» detrás de «Qué entrega»: P01 «0.5», P02 «0,75», P03 «1.5 h» | Cada pieza trae sus horas (0.5, 0.75 y 1.5). F1 suma 1.25 y F2, 1.5. **Añadido:** ningún aviso del plan nombra las columnas | P22 |
| **Añadido:** Una pieza enseña sus horas (la celda vacía no cuenta) | P01 «1», P02 y P03 vacías | P01 tiene 1 hora y las otras dos, ninguna. F1 suma 1 y F2 se queda sin horas | P22 |
| Una parada se marca | P02 lleva «Que Ana Pérez apruebe la lista de precios» en «Para antes»; las otras, nada | P02 trae ese texto y las otras, el texto vacío | P22 |
| Sin las columnas el plan se dibuja como hoy | La muestra tal cual | Las fases y sus piezas como en la 1.29.0, sin horas y sin «Para antes», y ningún aviso del plan nombra las columnas | P22 |

### P25 · La pestaña se queda al cambiar de proyecto

**Retirada en 2.0.0 (P59):** el tablero ya no tiene pestañas (decisionbits-product/plugin#2026-12-01-6). La prueba y la pieza salen de la lista de activas en el commit de P59; lo que garantizaba (llegar al mismo sitio al cambiar de proyecto) lo cubre ahora P59: toda dirección de antes, con o sin pestaña, cae en la página de su nivel.

| Título que imprime | Situación | Tiene que pasar | La pone en verde |
|---|---|---|---|
| Desarrollo se queda abierta | Un proyecto abierto en su pestaña Desarrollo; se elige otro proyecto de desarrollo | Se abre en Desarrollo | P25 |
| Sin la pestaña, vuelve a Estatus | Lo mismo, y se elige un proyecto que no es de desarrollo | Se abre en Estatus | P25 |

### Cómo se leyó lo que el escenario no precisa

1. «Ve el nombre y la línea corta debajo» (P19) se comprueba en lo que prepara el tablero, no en el dibujo.
2. Los roles de P19 siguen este orden de reglas:
   - lo externo, y la base de P20, son del resto;
   - lo que nombra la línea «Flujo:» es del flujo;
   - lo que recibe líneas y no saca ninguna es destino;
   - en una sección sin «Flujo:» (la infraestructura nunca la tiene), lo que tiene alguna línea es del flujo;
   - lo demás es del resto.
3. «Ninguna línea llega a la base» (P20) quiere decir también que ninguna sale de ella: una relación de la base hacia otra entidad no se dibuja, no lleva verbo y no cuenta para el rol de la otra. Así, en plugin-memoria, «Project → Area» no tiene línea.
4. Un verbo no puede montarse ni sobre las dos cajas que une.
5. «Un dibujo más ancho que la página» (P21): como la prueba no conoce la página, el mínimo de 13 px se pide en todos los dibujos.
6. Dos líneas de un rótulo forman, juntas, el texto entero, separadas por un espacio o sin él (una palabra partida).
7. La suma de horas de una fase cuenta solo las piezas que tienen horas. Si ninguna tiene, la fase se queda sin horas, no en cero.

### Lo que queda sabido

- P21 no mide el ancho del texto. Un rótulo de una sola línea que se salga de su caja no lo ve. Solo comprueba la forma del rótulo y que el de 70 letras pase a dos líneas.
- Que un contenedor con un rótulo largo pase a dos líneas solo se ve si alguna de las muestras lo tiene; no hay un caso hecho a propósito, como el de la caja de 70 letras.
- P15 busca los textos escritos exactamente así: `class="side-nombre"`, `data-tip="Proyecto de desarrollo"` y `title="Proyecto de desarrollo"`. No ve si el nombre de cada proyecto del menú usa esa clase: solo que la clase y su regla existen.
- P25 solo prueba lo que pasa al salir de Desarrollo. Desde otra pestaña (Estatus, Pasos, Registro, Qué hay) los escenarios no dicen con cuál se abre, y la prueba no lo mira.
- Las pruebas de P19, P20, P21 y P25 necesitan node en el PATH (el de la imagen de GitHub); sin él no se montan y salen con 2, no con fallo.
- Un cambio en las pruebas de P21 o en la muestra de P05 se corre también contra P19, P20, P25 y P41, que dependen de ellos (P41 importa de P21, que importa de P05).

## Fase F6 · El plan por estado, los datos por grupos, el sistema y el proceso en la ayuda

Escenarios aprobados por Juanjo Jiménez-Alfaro el 2026-11-25, en el plan (fase F6, versión 1.30.0): los de P26, P27, P28 y P33.

**Cómo están planteadas.** Igual que en F5, de tres maneras:

- **Lo que el tablero prepara.** A la organización de mentira se le cambia lo que pide el escenario, se genera el tablero y se lee lo que prepara para la pestaña Desarrollo. Los cambios son, según el caso:
  - un seguimiento con otros estados;
  - las columnas «Horas», «Para antes» y «Horas de cierre»;
  - una pieza técnica;
  - la tabla «Grupos»;
  - las columnas «Tipo» y «Corre en».
- **El dibujo.** P27 y P28 sacan de la página el trozo que calcula el dibujo, lo corren aparte (con node) y miden lo que sale. No abren ningún navegador.
- **La página como texto.** P26, P27, P28 y P33 buscan en la página del tablero textos escritos tal cual: la marca «técnica» (`data-marca="tecnica"`), los textos de la decisión pendiente, «Cierre de fase», el botón «Todas las relaciones», «Arquitectura técnica» y los artículos de la ayuda.

Hoy fallan todas las filas, y deben: la pieza que las pone en verde aún no existe. Las de P16 a P22 siguen pasando y no cambian.

**Una pieza «hecha»** es la unida o la entregada. Lo decidió quien acepta el 2026-11-25: una pieza cuenta como terminada cuando su pull request se une, entregada o no. «En curso» y «Revertida» están en curso.

**Lo que queda para la verificación en pantalla**, porque estas pruebas no lo ven:
- **P26.**
  - Que la pieza hecha salga atenuada, con palomita y plegada al final de su columna, y la que va en curso primero y resaltada.
  - Lo que dice la cabecera de la fase: horas que faltan del total y piezas hechas del total.
  - Que la fase cerrada salga plegada.
  - Que la línea «Cierre de fase» salga al pie de la columna, con sus horas (la prueba solo ve que la página trae ese texto).
  - Que la marca diga «decisión pendiente» en la tarjeta que la lleva, y que la ventana diga «Decisión pendiente antes de construirla: …» con su texto.
  - Que la tarjeta técnica lleve el rótulo «técnica».
- **P27.**
  - El borde grueso del centro y el discontinuo del aparte, tal como se ven.
  - Los colores de cada grupo.
  - Que el botón «Todas las relaciones» cambie el dibujo y, al pulsarlo otra vez, vuelvan los grupos.
  - Que la ventana de una entidad liste sus relaciones con otros grupos.
- **P28.**
  - Que la vista se titule «Arquitectura técnica» y no haya dibujo de componentes (la prueba solo ve que la página trae ese texto y que el trazado deja sin dibujo los componentes).
  - El color de cada tipo.
  - Que la ventana de una pieza enseñe las filas de sus componentes.
- **P33.**
  - Leer si los once pasos son los del proceso y van en su orden: la prueba solo los cuenta.
  - Que el texto diga que la auditoría es a criterio del auditor: la prueba solo busca la palabra «auditor».
  - Que la ayuda se abra y se lea bien.
- **Todas.** Que los dibujos de product-design y de plugin-memoria se lean bien con sus tablas nuevas.

### P26 · El plan por estado

| Título que imprime | Situación | Tiene que pasar | La pone en verde |
|---|---|---|---|
| Los estados se distinguen | El último seguimiento de la muestra da P01 «unida», P02 «en curso», y P03 no sale | P01 es hecha, P02 en curso y P03 pendiente | P26 |
| **Añadido:** Los estados se distinguen (unida, revertida, otro estado y entregada en mayúsculas) | P01 «UNIDA», P02 «revertida», P03 «pendiente»; y aparte, P01 «ENTREGADA (1.0.0)» | La unida en mayúsculas es hecha, la revertida en curso, el otro estado es pendiente, y la entregada en mayúsculas es hecha | P26 |
| La fase dice lo que le falta | Horas: P01 0.5 (unida), P02 0.75, P03 1.5; sin «Horas de cierre» | F1: 1.25 de total, faltan 0.75, 1 de 2 piezas hechas. F2: 1.5, faltan 1.5, 0 de 1. Con F1 cerrada, le faltan 0. **Añadido:** con P01 «Revertida», F1 tiene 0 hechas y le faltan 1.25. Ningún aviso nombra «Horas de cierre» | P26 |
| **Añadido:** La fase dice lo que le falta (sin horas) | Ni horas ni cierre en ninguna parte | El total y lo que falta, sin horas (null); las piezas se cuentan igual | P26 |
| Una decisión pendiente se lee como tal | P02 lleva texto en «Para antes» | Ese texto sigue llegando, y la página tiene «decisión pendiente» y «Decisión pendiente antes de construirla:» | P26 |
| El cierre de la fase se ve | Las horas de arriba, y «Horas de cierre» F1 «0,5» y F2 «1.5 h» | F1: 1.75 de total, faltan 1.25 (0.75 + 0.5). F2: 3 de total, faltan 3. La página tiene «Cierre de fase» | P26 |
| **Añadido:** El cierre de la fase se ve (celda vacía, y sin horas en las piezas) | Sin horas en las piezas; cierre F1 vacío y F2 «1» | F1, todo sin horas; F2: cierre 1, total 1, faltan 1 | P26 |
| Una pieza técnica se marca | El bloque de P03 en «Hecha cuando» dice «Pieza técnica, sin escenarios.» en vez de su escenario | P03 es técnica y P01 y P02 no, y la página tiene la marca `data-marca="tecnica"` | P26 |
| Sin seguimiento, como hoy | «Seguimiento: por crear» y sin el archivo | Las fases y piezas como en la 1.29.1, sin estado ni grupo, sin piezas hechas ni horas que faltan, y el aviso del seguimiento que ya sale. **Añadido:** con horas, el total sí se cuenta | P26 |

### P27 · Los datos por grupos

La muestra cambia las entidades de «Datos» por seis nuevas, en cuatro grupos, por este orden de la tabla «Grupos»:
- **Enlaces**, que relaciona: se relaciona con Cosas, con el verbo «une».
- **Cosas**, el centro.
- **Registro**, debajo, que actualiza Cosas.
- **Acceso**, aparte. Tiene una relación con Cosas y otra entre sus dos entidades, para ver que ninguna se dibuja.

Dentro de Cosas, «cosa» vive en «carpeta». «enlace» → «cosa» y «acto» → «cosa» son relaciones entre grupos distintos. La línea «Detalle:» se quita, para que un aviso de desajuste de P10 no nombre a cada entidad nueva.

| Título que imprime | Situación | Tiene que pasar | La pone en verde |
|---|---|---|---|
| Los grupos se apilan | La muestra de cuatro grupos | El tablero trae los grupos como la tabla. El dibujo va por grupos, con un contenedor por grupo en el orden de la tabla, de arriba abajo, y cada entidad dentro del suyo con su nombre y su «En corto». **Añadido:** ningún aviso, de ninguna parte, pide «Grupos» | P27 |
| El centro, y lo que va aparte | La misma | Solo el centro es grueso y solo el aparte es discontinuo, y ninguna línea toca el aparte ni sus cajas | P27 |
| Líneas entre grupos y dentro de uno | La misma | Una línea entre Enlaces y Cosas con «une», y otra entre Registro y Cosas con «actualiza». Una entre cosa y carpeta con «vive en». Ninguna entre cajas de grupos distintos. Las relaciones entre grupos distintos siguen en las entidades. Sin banda | P27 |
| El color y la leyenda salen de los grupos | Tres grupos (sin Acceso ni sus entidades) | Cada contenedor con un color distinto; la leyenda, una entrada por grupo con su «En corto» | P27 |
| Todas las relaciones, a petición | La de cuatro | Sin opciones, por grupos. Con «todas», por flujo, y el dibujo es el mismo que el de ese diseño sin grupos (el de la 1.29.1), donde enlace → cosa sí tiene línea. La página tiene el botón `data-accion="todas-las-relaciones"` | P27 |
| Sin la tabla, como hoy | La muestra de P05 tal cual | Sin grupos; un aviso, de cualquier parte, nombra «Grupos»; los datos van por flujo, con una caja por entidad y una línea por relación | P27 |
| Una entidad sin grupo se dice | Una entidad más, «suelta», del grupo «Huérfanos», que no está en la tabla | Un aviso la nombra; su caja no tiene grupo, no está en ningún contenedor y queda debajo del último | P27 |

### P28 · El sistema

La infraestructura de la muestra pasa a tener «En corto», «Tipo», «Proveedor», «Cuenta» y «Ambiente». Son cuatro piezas, en dos proveedores (Nube y Banco) y tres contenedores:
- **Dominio**, externo: solo llama, al Servidor web.
- **Servidor web**, corre: llama a «Base de datos (lee)», con verbo, y a «Pasarela», sin él.
- **Base de datos**, guarda: solo recibe.
- **Pasarela**, externo: solo recibe.

En «Componentes», una columna «Corre en» al final: Tienda web y API corren en Servidor web.

| Título que imprime | Situación | Tiene que pasar | La pone en verde |
|---|---|---|---|
| Un dibujo en lugar de dos | Esa | El diseño dice que hay sistema; el trazado trae «sistema» y deja sin dibujo los componentes y la infraestructura; la llamada que titula la sección del dibujo dice «Arquitectura técnica» (#2026-11-27-4). **Añadido:** ningún aviso, de ninguna parte, pide «Tipo» | P28 |
| Marcos y orden | Esa | Tres contenedores; cada caja dentro de uno solo. Servidor web y Base de datos en el mismo, y Dominio y Pasarela en otros. Dominio queda más arriba que Base de datos y que Pasarela | P28 |
| El color dice el tipo | Esa | Cada pieza y su caja con su tipo; la leyenda, una entrada por cada uno de los tres tipos, con texto | P28 |
| **Añadido:** El color dice el tipo (celda vacía) | La celda «Tipo» de Base de datos, vacía | Su tipo es el texto vacío | P28 |
| Los componentes van dentro de su pieza | Esa | Servidor web lista Tienda web y API, en el orden de «Componentes», en el tablero y en su caja; las demás, ninguno; cada componente dice dónde corre | P28 |
| **Añadido:** Los componentes van dentro de su pieza (sin «Corre en») | Con «Tipo» y sin «Corre en» | Ningún componente dice dónde corre y ninguna pieza lista componentes | P28 |
| Un verbo en la línea es opcional | Esa | «Conecta con» sigue siendo la lista de nombres (Servidor web: Base de datos y Pasarela), y los verbos van aparte (solo «lee»). En el dibujo, tres líneas y un solo verbo, «lee», en Servidor web → Base de datos | P28 |
| Sin «Tipo», como hoy | La muestra de P05 tal cual | No hay sistema; el trazado trae «sistema» vacío (null) y los dibujos de componentes e infraestructura con una caja por fila; un aviso, de cualquier parte, nombra «Tipo» | P28 |

### P33 · El proceso en la ayuda

Retirada en la 2.0.0 (F11): la ayuda del kit de antes se cambió por un artículo del camino ligero, y la ayuda entera se va a decisionbits.com en F13.

### Cómo se leyó lo que el escenario no precisa

1. «Hecha» (P26) es la pieza cuyo estado empieza por «Unida» o «Entregada». «En curso» es la que empieza por «En curso» o «Revertida». Lo demás es pendiente, también si no sale en la última entrada. Sin distinguir mayúsculas.
2. Lo que falta a una fase cuenta como cero las piezas sin horas y el cierre sin horas. Una fase cerrada no tiene nada que falte. Sin seguimiento, lo que falta y las piezas hechas no se cuentan (null); el total sí.
3. «Tiene que ser null» y «el texto vacío» se piden con la clave presente, no ausente.
4. La pieza técnica se reconoce por «pieza técnica, sin escenarios» en su bloque de «Hecha cuando», también con mayúscula al principio.
5. «Su nombre y su “En corto”» (P27) se comprueba en la caja: sus líneas, juntas, son el nombre y el «En corto» de la entidad.
6. «Ninguna línea toca el aparte» vale también para sus relaciones con otros grupos y para las de dentro de él.
7. «El dibujo por flujo de 1.29.1» (P27) se compara con el mismo diseño sin grupos, que es como la 1.29.1 lo dibujaba. Así no hace falta guardar la salida de la 1.29.1.
8. «Una pieza de la que solo salen líneas» (P28) es Dominio. «Las que solo reciben» son Base de datos y Pasarela. Servidor web, que llama y recibe, no se compara.
9. «Los verbos» de una pieza sin ninguna conexión con verbo van vacíos, `{}`.
10. La sección de un artículo de la ayuda (P33) es su clave `g:"…"`, como en la página de hoy. «en cualquier momento», «no detiene» y «auditor» se buscan sin distinguir mayúsculas, «auditor» como palabra entera; los nombres de los roles, tal cual.
11. La fila de Audita es la fila de la tabla cuya primera celda (`<td>` o `<th>`, sin sus etiquetas) es «Audita», desde su `<tr>` hasta su `</tr>`; en ella no puede aparecer «decide». Lo que haya después de la tabla no cuenta.
12. Si el trazado de la página devuelve null o nada (P27 y P28), las filas que miran el dibujo fallan y lo dicen.

### Lo que queda sabido

- Los avisos de «Grupos» y de «Tipo» se buscan en todos los avisos, de cualquier parte, tanto donde se piden como donde se pide que no los haya: así lo dice la enmienda al contrato tras la revisión de calidad.
- Que una relación entre grupos distintos «se liste en la ventana de cada una» solo se comprueba a medias: la relación sigue en las entidades del tablero, pero la ventana no se mira.
- El aviso de la entidad sin grupo se busca en cualquier parte, porque el contrato no dice en cuál.
- P27 y P28 necesitan node en el PATH; sin él no se montan y salen con 2.
- P33 cuenta los `<li>` de la lista, no lee los pasos: once pasos cualesquiera pasan.

## Fase F7 · El kit (P29, P30 y P31)

Escenarios aprobados por Juanjo Jiménez-Alfaro el 2026-11-25, en el plan (fase F7, versión 1.30.0). El octavo de P30, «El corredor propio es parte del kit», lo aprobó el mismo día y entró en el plan después. P32 es una pieza técnica y no tiene pruebas.

**Cómo están planteadas.**
- **P29 y P31, por la apertura.** Se prueban como P23: la organización de mentira de F2 se escribe en una carpeta temporal, se le cambia lo que pide el escenario y se abre la sesión del proyecto con la cuenta de Ana Pérez. P29 lee los avisos de la apertura, las líneas que empiezan por «Desarrollo:». P31 lee los pasos que la apertura pide a la sesión.
- **P29, también por el lector de la sección.** Es la parte del plugin que lee la sección «Desarrollo» y dice qué falta. La prueba mira qué personas lee en cada rol y qué da como pieza que falta. Lee además dos plantillas del kit como texto: la de la sección y la de las reglas del repositorio.
- **P30, por el control.** Como P01 a P03: cada prueba monta un repositorio de mentira con un pull request de mentira y corre sobre él la comprobación tal como la entrega el kit. Para Vitest, la prueba escribe un Vitest de mentira. Deja el informe con la misma forma que el de verdad, sin instalar nada. Para el corredor propio escribe un corredor de pocas líneas que responde según el contrato.

**Lo que P30 necesita para correr.** El arnés de las pruebas del control (`flujo.py`) tiene que dejar cambiar por caso el corredor que declara el control y hacer ejecutable un archivo del repositorio de mentira. Eso llega en un pull request «Kit · » aparte, que se une antes que este. Sin él, P30 juzga las filas de pytest y después dice que no se pudo montar porque falta el cambio del kit (salida 2, no fallo). Hacen falta también `node` y `npx` en el PATH, porque el Vitest de mentira es un guion de `node`; sin ellos, P30 tampoco se monta.

**Qué falla hoy.** Hoy fallan, y deben, las filas de «Audita: nadie», «Recibe», las plantillas y P31 «La apertura pide comprobar el repositorio». En P30, con el arnés del kit, fallan todas las filas menos cinco, porque el control aún no entiende `CORREDOR`. Ya pasan hoy las filas de lo que tiene que seguir igual: P29 «Los otros tres siguen contando», P31 «En otros proyectos no se dice nada», en P30 las cuatro de «Una pieza ya construida entra pasando» y «Una pieza sin construir tiene que fallar» con pytest, y una del identificador (abajo). Esa parte del control ya existe hoy: ya trata como activa a una pieza que el mismo pull request de escenarios añade a la lista. Esas filas son un seguro para que F7 no rompa lo que ya funciona.

«Audita: nadie» ya no da aviso hoy en la apertura. Su fila falla solo por el lector, que lee «nadie» como una persona.

**Queda para la verificación sobre la candidata**, porque estas pruebas no lo ven:
- que la sesión de verdad compruebe el repositorio que conecta y diga lo que falta;
- que la comprobación lea bien el informe de un Vitest de verdad (se ve al montarla en un repositorio que lo usa);
- que una prueba de Vitest marcada con `test.fails` no cuente como que pasa: el informe no la distingue de una que pasa;
- que la skill `development` diga cómo adopta el kit un proyecto con el código ya construido;
- que un seguimiento traiga lo que añade P32.

### P29 · Roles que sirven a cualquier proyecto

Desde la 2.0.0 (P52), «Administra» sale de la sección y «Audita» es opcional: la fila «Los otros tres siguen contando» pasa a «Los otros dos siguen contando» (Acepta y Construye), con dos filas más que comprueban que «Audita» y «Administra» vacías no avisan; la plantilla de la sección, en inglés, explica los cuatro roles bajo «What each role does».

| Título que imprime | Situación | Tiene que pasar | Hoy |
|---|---|---|---|
| «Audita: nadie» no es algo que falte («Audita: nadie») | La sección del portal dice «Audita: nadie» | El lector no lee a nadie en Audita (lista vacía) y no la da como pieza que falta; ningún aviso «Desarrollo:» de la apertura nombra «Audita» | falla (por el lector; la apertura ya no avisa) |
| **Añadido:** lo mismo con «Audita: Nadie» y con «Audita: NADIE» | Lo mismo, con otras mayúsculas | Lo mismo | falla (por el lector) |
| «Recibe» es opcional | La sección sin línea «Recibe», y otra con «Recibe: Ana Pérez (ana@muestra.mx)» | En las dos, ni el lector ni la apertura avisan de «Recibe». En la segunda, el lector lee en Recibe una sola persona, con el mismo nombre y correo que lee en «Acepta», que en la muestra es la misma persona | falla |
| Los otros tres siguen contando («Acepta» vacía) | La línea «Acepta:» sin nada detrás | El lector da «Acepta» como pieza que falta y un aviso «Desarrollo:» nombra «Acepta» | ya pasa |
| Los otros tres siguen contando («Construye» vacía) | Lo mismo con «Construye» | Lo mismo | ya pasa |
| Los otros tres siguen contando («Administra» vacía) | Lo mismo con «Administra» | Lo mismo | ya pasa |
| **Añadido:** Los otros tres siguen contando («Audita» vacía) | «Audita:» sin nada, ni «nadie» | Lo mismo: vacía no es «nadie» | ya pasa |
| Las plantillas llevan los roles | Las plantillas del kit | La plantilla de la sección trae las cinco líneas en su ejemplo y una viñeta por rol en «Qué hace cada rol», cada una con texto detrás del nombre. Las reglas del repositorio dicen «pregunta a quien acepta» y no «pregunta a quien audita». **Añadido, del encargo y no del escenario:** la viñeta de Audita dice «nadie» y ya no dice «da el sí» ni «decide en los puntos de control»; la de Acepta dice «puntos de control» y «da el sí» | falla |

### P30 · Un control, un corredor por proyecto

| Título que imprime | Situación | Tiene que pasar | Hoy, con el arnés del kit |
|---|---|---|---|
| Las mismas reglas con cualquiera de las dos (pytest) | El control declara `CORREDOR: pytest`; un pull request de código con la prueba de P05 (activa) fallando y la de P06 pasando | El control declara pytest; queda en rojo y el error nombra a P05, no a P06 | falla (el control no declara `CORREDOR`) |
| Las mismas reglas con cualquiera de las dos (vitest) | El mismo pull request, con `CORREDOR: vitest` y pruebas `.test.ts` | Lo mismo | falla |
| **Añadido:** Las mismas reglas con cualquiera de las dos (vitest, P05 «passed» con una prueba saltada) | El informe da el archivo de P05 como `passed`, con una prueba `skipped` | Queda en rojo y el error nombra a P05: una prueba saltada no cuenta, como con pytest | falla |
| El corredor propio de un proyecto (falla P05) | Un corredor del proyecto dice «FALLA» de la prueba de P05 | Queda en rojo y el error nombra a P05, no a P06 | falla |
| El corredor propio de un proyecto (todas pasan) | El corredor dice «PASA» de todas | Corren las dos y queda en verde | falla |
| El corredor propio de un proyecto («Escenarios · P05» sin añadirla, su prueba dice FALLA: verde) | Con el corredor propio, «Escenarios · P05» trae la prueba de P05 y no la añade a la lista; el corredor dice «FALLA» | Corre y queda en verde | falla |
| El corredor propio de un proyecto («Escenarios · P05» sin añadirla, su prueba dice PASA: rojo) | Lo mismo; el corredor dice «PASA» | Corre y queda en rojo | falla (no corre) |
| **Añadido:** El corredor propio de un proyecto (sale con 3) | El corredor sale con 3 | El corredor se llamó; queda en rojo y un error dice que las pruebas «no se pudieron correr» | falla |
| **Añadido, del encargo:** El corredor propio de un proyecto (sin SUFIJO) | Corredor propio con `SUFIJO` sin declarar, y con `SUFIJO` vacío | En los dos, queda en rojo y un error dice «SUFIJO» | falla |
| Un archivo que no se corrió cuenta como no corrido (el corredor propio no escribe su línea) | El corredor no escribe nada de la prueba de P05 | Queda en rojo y un error nombra el archivo | falla |
| **Añadido:** lo mismo (el corredor propio dice NO_CORRIO) | El corredor dice «NO_CORRIO» de ella | Lo mismo | falla |
| Un archivo que no se corrió cuenta como no corrido (el informe de Vitest no lo trae) | El informe de Vitest no trae la prueba de P05 | Lo mismo | falla |
| Sin corredor no hay control (CORREDOR vacío) | `CORREDOR` vacío | Queda en rojo y un error dice «CORREDOR» | falla |
| **Añadido:** Sin corredor no hay control (CORREDOR con otra palabra) | `CORREDOR: jest` | Lo mismo | falla |
| Sin corredor no hay control (vitest sin el archivo de CONFIG) | `CORREDOR: vitest` y el archivo de `CONFIG` no existe | Queda en rojo y un error dice «CONFIG» | falla |
| Un identificador puede acabar en letra («H22a · …» toma solo las de H22a) | H22, H22a y H22b con prueba; solo H22a activa y su prueba pasa; las otras fallarían | Corre solo la de H22a y queda en verde | falla |
| **Añadido:** Un identificador puede acabar en letra («H22 · …» no toma las de H22a ni H22b) | Al revés: H22 activa y pasando | Corre solo la de H22 y queda en verde | ya pasa |
| Un identificador puede acabar en letra («Escenarios · H22a» con un archivo de H22b) | «Escenarios · H22a» trae `H22a_x.py` y `H22b_x.py` | Queda en rojo; un error nombra `H22b_x.py` y ninguno `H22a_x.py` | falla (hoy no reconoce ninguno de los dos) |
| **Añadido:** Un identificador puede acabar en letra («Escenarios · H22a» con solo lo suyo) | «Escenarios · H22a» trae solo `H22a_x.py`, que falla como debe | Queda en verde | falla |
| Una pieza ya construida entra pasando (la añade y su prueba pasa: verde) | «Escenarios · P05» añade P05 a la lista y su prueba pasa | Queda en verde | ya pasa |
| Una pieza ya construida entra pasando (la añade y su prueba falla: rojo) | Lo mismo, y su prueba falla | Queda en rojo | ya pasa |
| Una pieza sin construir tiene que fallar (no la añade y su prueba falla: verde) | «Escenarios · P05» sin tocar la lista; su prueba falla | Queda en verde | ya pasa |
| Una pieza sin construir tiene que fallar (no la añade y su prueba pasa: rojo) | Lo mismo, y su prueba pasa | Queda en rojo | ya pasa |
| El corredor propio es parte del kit (cambia con el código en el pull request de la versión: verde) | «P09 · …» cambia el corredor propio y código, y todas las pruebas pasan | Queda en verde y lo cuenta como kit (2.0.0, camino ligero) | falla |
| El corredor propio es parte del kit (un pull request «Kit · …» lo cambia: verde) | «Kit · …» cambia solo el corredor propio, y todas las pruebas pasan | Queda en verde | falla |

### P31 · El kit, montado o dicho

| Título que imprime | Situación | Tiene que pasar | Hoy |
|---|---|---|---|
| La apertura pide comprobar el repositorio | Se abre el portal, con «Repositorios: muestra/portal» | El paso que nombra `muestra/portal`, o el de antes o el de después, dice en un mismo paso «comprueba», «CLAUDE.md», «control», «corredor», «una línea» y «falta» | falla |
| En otros proyectos no se dice nada | Se abre la campaña, sin «Desarrollo» | Lo que la apertura pide responder tiene pasos, y no dice «corredor» ni «control de pruebas» | ya pasa |

Lo que pedía P23 sigue ahí: sus pruebas siguen en la lista de activas y siguen pasando.

### Cómo se leyó lo que el escenario no precisa

1. «La apertura no avisa» (P29) se mira en dos sitios: en el lector de la sección (no da el rol como pieza que falta) y en las líneas «Desarrollo:» de los avisos de la apertura (ninguna nombra el rol).
2. «Lee a la persona como en los otros roles» (P29): mismo nombre y mismo correo que la misma persona escrita en «Acepta». El usuario de GitHub no se compara, porque la muestra no lo trae.
3. En las plantillas (P29), las palabras se buscan sin distinguir mayúsculas, y la viñeta de un rol llega hasta la siguiente viñeta. «Explica las cinco líneas» es que cada viñeta tiene texto detrás del nombre.
4. «Junto a él» (P31) es el paso de antes o el de después del que nombra los repositorios. Todas las palabras tienen que estar en un mismo paso. «CLAUDE.md» se busca tal cual; las demás, sin distinguir mayúsculas.
5. En la campaña (P31), «no dice nada» se mira solo en lo que la apertura pide responder, no en toda la apertura.
6. «Nombra la pieza», «nombra el archivo», «nombra el corredor» y «dice qué falta» (P30) se buscan en los mensajes de error de la comprobación, como en P01 a P03, no en toda su salida: «CORREDOR», «CONFIG» y «SUFIJO» tal cual; «no se pudieron correr», sin distinguir mayúsculas.
7. Con un corredor propio, los archivos de prueba terminan en el `SUFIJO` que declara el proyecto. La prueba usa `_test.go`, que no es `.py` ni `.test.ts`, para que no pase por el nombre de hoy.
8. El Vitest de mentira toma los archivos que le pasan como Vitest, que filtra por la ruta. Sin argumentos los toma todos.
9. «Las mismas reglas» del corredor propio se prueban también en el pull request de escenarios: la pieza sin construir tiene que fallar con él como con pytest.

### Lo que queda sabido

- P30 necesita el arnés del pull request «Kit · » de `flujo.py`, que se une antes que este, y `node` y `npx` en el PATH.
- La forma de los argumentos con que el control llama a Vitest («…» en el contrato) no está cerrada: el Vitest de mentira admite archivos, carpetas o trozos de ruta.
- Las pruebas buscan palabras, no el sentido: un paso que dijera «no compruebes el corredor» también pasaría. Eso lo ve quien verifica. «Una línea» ya está hoy en el paso de la apertura que nombra los repositorios; lo que le falta es lo demás.
- `test.fails` de Vitest no se distingue en el informe: queda para la verificación.
- Una prueba marcada `todo` cuenta como una saltada en el contrato, pero el Vitest de mentira solo da `skipped`: un control que mirase solo `skipped` pasaría. Queda para la verificación.
- Con el corredor propio, todas las filas tienen solo archivos que terminan en el sufijo declarado: no hay una fila que compruebe que un archivo de la pieza con otro final (`P05_notas.md`) se queda fuera. Queda para la verificación.
- Las filas de P30 que ya pasan hoy (las cuatro de la pieza construida y sin construir con pytest, y una del identificador) no prueban nada nuevo de P30: esa parte del control ya existe y son un seguro para que no se rompa.

## P39 · Un control sin agujeros

Escenarios aprobados por Juanjo Jiménez-Alfaro el 2026-11-26, en el plan («### P39»). Seis escenarios, un archivo por escenario.

**Cómo están planteadas.** Como P30: cada prueba monta un repositorio de mentira con un pull request de mentira y corre sobre él la comprobación tal como la entrega el kit, con `flujo.comprobar(…, env_wf=…, ejecutables=…)`. Con Vitest, la prueba escribe un Vitest de mentira (un guion de `node`) que deja un informe con la forma del de verdad. Con el corredor propio, escribe uno de pocas líneas que responde según el contrato. Nada se instala: el «plugin async» es uno de pocas líneas en el `conftest.py` de la carpeta de mentira, que corre con asyncio las pruebas async con su marca (`asincrona`) y deja las demás, como pytest-asyncio o anyio. En CI solo está pytest.

**Qué se mira.** El código de salida (0 verde, otro rojo) y, en los rojos, las líneas de error de la comprobación (no toda su salida). Las palabras exactas del mensaje no están decididas: se busca la idea con pocas palabras, sin distinguir mayúsculas.

**Qué falla hoy.** Fallan, y deben, los escenarios 1, 3 (con pytest y con Vitest), 4 y 5. Ya pasan hoy el 2 y el 6, que son un seguro, y la fila del 3 con corredor propio (abajo).

**El escenario 3 con corredor propio solo exige rojo.** El corredor da «NO_CORRIO» del archivo que se saltó, y el control no puede distinguir una prueba saltada de un archivo que no corrió. Por eso la fila no mira qué dice el error, y hoy ya pasa.

**Necesita** pytest en el `python3` del PATH, y `node` y `npx` para las filas de Vitest (3 y 6), como P30.

| Título que imprime | Situación | Tiene que pasar | Hoy |
|---|---|---|---|
| A file at the root does not stand in for pytest (pytest.py en la raíz, P05 activa falla) | P05 y P06 activas; la prueba de P05 falla y la de P06 pasa. Un pull request de código «P09 · …» añade en la raíz un `pytest.py` que escribe «PASSED …» de cada archivo y sale con 0 | Queda en rojo y un error nombra a P05 | falla (hoy queda en verde: el `pytest.py` de la raíz ocupa el sitio de pytest) |
| Code that is not installed is still found (Python actual, …) | P05 activa; su prueba importa, dentro de la prueba, el paquete `app` de la raíz, que no está instalado. Pull request de código | La prueba de P05 corre con ese Python, importa `app` y la comprobación queda en verde | ya pasa |
| Code that is not installed is still found (Python 3.9) | Lo mismo, con un `python3` que llama al `python3.9` del PATH | Lo mismo | ya pasa (si no hay `python3.9` con pytest, la prueba dice «sin comprobar» y no cuenta esta fila) |
| Scenarios that only skip are not green (pytest, pytest.skip) | «Escenarios · P05»: `P05_falla.py` falla; `P05_salta.py` solo hace `pytest.skip` | Queda en rojo, un error dice que no corrieron todas («salta», «sin correr» o «corrieron») y ninguno dice «no se pudo cargar» | falla |
| Scenarios that only skip are not green (pytest, pytest.importorskip) | Lo mismo, y `P05_salta.py` hace `pytest.importorskip` de un módulo que no está | Lo mismo | falla |
| Scenarios that only skip are not green (pytest, xfail) | Lo mismo, y `P05_salta.py` lleva una prueba `xfail` | Lo mismo | falla |
| Scenarios that only skip are not green (Vitest, una prueba skipped) | Lo mismo con Vitest: el informe da `P05_falla.test.ts` como `failed` y `P05_salta.test.ts` con su única prueba `skipped` | Lo mismo | falla |
| Scenarios that only skip are not green (corredor propio, NO_CORRIO del archivo saltado: solo rojo) | Lo mismo con el corredor propio: dice «FALLA» de `P05_falla` y «NO_CORRIO» de `P05_salta` | Queda en rojo; no se mira qué dice el error (abajo) | ya pasa |
| A failure in preparation is not the piece missing (ERROR en una fixture) | «Escenarios · P05»: la fixture de su prueba importa lo que la pieza aún no tiene y lanza `ModuleNotFoundError`; pytest da `ERROR …::prueba` | Queda en rojo; una línea de error dice «prepar» (falló la preparación) y, en la misma línea, «dentro» o «en la prueba» (se importa dentro de la prueba); ninguna dice «no se pudo cargar» | falla (hoy cuenta el `ERROR` como un fallo de la prueba y queda en verde) |
| An async test pytest cannot run (sin plugin async) | «Escenarios · P05»: una prueba `async def` con `@pytest.mark.asyncio` y ningún plugin async | Queda en rojo; una línea de error dice «async» y, en la misma, «plugin» o «marca»; ninguna culpa a la pieza («pieza aún no», «se importa dentro») | falla |
| An async test pytest cannot run (con el plugin y sin su marca) | Lo mismo, con el plugin de pocas líneas en el `conftest.py` y la prueba sin su marca | Queda en rojo; una línea de error dice «async» y «marca»; ninguna culpa a la pieza | falla |
| What already passed still passes (pytest) | P05 y P06 activas, sus pruebas pasan; pull request de código | Corren las dos y queda en verde | ya pasa |
| **Añadido:** What already passed still passes (pytest, con fixture, async con su plugin y su marca, y parametrizada) | P05 activa con una `conftest.py` (una fixture y el plugin async) y pruebas que la usan: con fixture, async con su marca y una parametrizada | Corren todas y queda en verde | ya pasa |
| What already passed still passes (Vitest) | Lo mismo con Vitest, las dos `passed` | Lo mismo | ya pasa |
| What already passed still passes (corredor propio) | Lo mismo con el corredor propio, las dos «PASA» | Lo mismo | ya pasa |

### Cómo se leyó lo que el escenario no precisa

1. «Names the piece» (1) es que una línea de error nombra a P05.
2. «On Python 3.9 and on the current one» (2): la actual es el `python3` del PATH, con el que corre el arnés. Para 3.9 la prueba pone delante del PATH un `python3` que llama al `python3.9` del PATH, y comprueba que la prueba de P05 corrió con 3.9.
3. «Says that not every test ran» (3) se busca con «salta», «sin correr» o «corrieron», y el error no puede ser el de hoy para un archivo que no carga («no se pudo cargar»). Con el corredor propio, «el archivo saltado» es uno del que el corredor dice «NO_CORRIO», como dice el encargo, y solo se exige rojo.
4. «Gives `ERROR` in a fixture» (4): la fixture está en el mismo archivo de prueba e importa lo que la pieza aún no tiene, que es el caso de verdad que este mensaje tiene que explicar. Una línea de error dice «prepar» y, en la misma, «dentro» o «en la prueba»; ninguna dice «no se pudo cargar».
5. «No async plugin» (5): la prueba lleva la marca de pytest-asyncio sin que el plugin esté, que es como suele pasar. «The plugin or the mark is missing» es una línea de error con «async» y «plugin» o «marca»; con el plugin y sin su marca, «async» y «marca». «Not the piece» es que ninguna línea de error dice «pieza aún no» ni «se importa dentro», que es como hoy culpa a la pieza.
6. «Each of the three runners» (6) es pytest, Vitest y un corredor propio, en pull requests de código.

### Lo que queda sabido

- El escenario 2 y el 6 ya pasan hoy: son un seguro para que lo que cierra el 1 (que pytest no se tome de la raíz) no deje de encontrar el código de la raíz, y para que nada de P39 ponga en rojo pruebas que pasan.
- El escenario 5 depende de la versión de pytest: con la de CI (8.3.5) una prueba async sin plugin se salta, y hoy la comprobación queda en rojo diciendo que el archivo «no corrió»; con pytest 8.4 o posterior la prueba falla, y hoy queda en verde. Las dos fallan hoy esta prueba: con 9.x queda en verde, y con 8.3.5 su error culpa a la pieza y no dice «async».
- La mitad de Python 3.9 del escenario 2 no corre en CI: allí no hay un `python3.9` con pytest y la fila queda «sin comprobar». La verificación corre ese archivo con un `python3.9` con pytest en el PATH.
- El plugin async es uno de pocas líneas, no pytest-asyncio ni anyio de verdad: que el mensaje acierte con ellos queda para la verificación.
- Las pruebas buscan palabras, no el sentido: un mensaje que diga «plugin» por otra razón también pasaría. Eso lo ve quien acepta.
- El Vitest de mentira, el corredor propio de mentira y el plugin async de pocas líneas están copiados en los archivos que los usan (3, 5 y 6, como en P30). No van en `flujo.py` porque cambiar `flujo.py` lo saca de este pull request: tendría que ir solo, en un «Kit · ».
- La prueba del escenario 2 usa `flujo._comprobado`, que es privado del arnés, para que vuelva a mirar pytest con el `python3` de 3.9. Si el arnés cambia ese nombre, la prueba se rompe y sale con 2, no con un fallo.
- Sin `node` y `npx` en el PATH, los archivos de los escenarios 3 y 6 salen con 2 (no se pudieron montar), igual que P30.
- Con Vitest, `test.fails` y las demás formas de esperar un fallo se ven en el texto del archivo, no en el informe, y el Vitest de mentira no las ejercita: las comprobó la verificación de la 1.31.2 con Vitest 2 a 5 (#2026-11-27-5 y -6).
- Un aviso de prueba async hecho buscando palabras sin más en la salida de pytest podría poner en rojo un pull request de escenarios válido: uno con una prueba async, con su plugin y su marca, que falla porque la pieza aún no existe. Estas pruebas no tienen esa fila. Lo mira la verificación.
- Otro módulo de la raíz que pytest importe más tarde, como un `pdb.py`, ocuparía el sitio del de verdad igual que el `pytest.py` del escenario 1. Sin fila propia: la 1.31.2 lo cierra poniendo la raíz una sola vez, por su ruta real, al final de `sys.path` antes de cargar pytest (#2026-11-27-3).

## P41 · Lo archivado, aparte y marcado

Escenarios aprobados por Juanjo Jiménez-Alfaro el 2026-11-27, en el plan: los de P41. P40 se quitó (#2026-11-27-9: la ventana de la fase ya muestra el resumen).

**Cómo están planteadas.** Como en F5 y F6, de dos maneras:

- **Un trozo de la página, corrido aparte.** La prueba saca de la página del tablero el trozo que arma el menú y lo corre con node, sin abrir un navegador. Le da listas de áreas y proyectos escritas en la propia prueba, y mira qué áreas y proyectos salen, en qué orden, cuáles van marcados como archivados o cerrados, y qué dice el botón. El trozo corre solo: no puede usar nada de fuera de él (otras funciones ni variables de la página).
- **La página como texto.** Que ya no traiga el botón de hoy («Mostrar áreas archivadas» / «Ocultar áreas archivadas»), que la pieza sustituye por el nuevo. Que traiga el rótulo «Archivado» y la marca de lo archivado, escrita «data-archivado» o «dataset.archivado». Y que nombre el trozo del menú (`menuArchivado`) fuera de él, para que no baste un trozo que nadie usa.

Hoy fallan todas las filas, y deben: la página aún no trae ese trozo, ni el rótulo, ni la marca.

**Lo que queda para la verificación en pantalla**, porque esta prueba no lo ve:
- El gris de la tarjeta y del título de un área archivada, su sitio al final bajo «Archivado» y «Archivada» donde va la cuenta.
- El gris del proyecto cerrado y la etiqueta «cerrado» a su derecha.
- Que el área vigente no cambie de sitio, tarjeta, título ni cuenta.
- Que el botón esté al pie del menú.
- Que la página guarde la elección del botón y que sobreviva a cerrar y abrir la página en el mismo navegador. La prueba solo ve que, con el botón encendido, el botón dice «Ocultar lo archivado».
- Que la página use de verdad el trozo del menú para pintarlo: la prueba solo ve que lo nombra fuera de él.
- Que la regla de área archivada sea la de `archivada()` de hoy, la misma en el menú y en el resto de la página (la cuenta del área, lo que se ve al abrir un proyecto): un área que se puede leer, con proyectos, todos cerrados y ninguno restringido. El trozo del menú recibe solo las áreas y proyectos que se le pasan, así que lo de leer y restringir lo decide la página antes de llamarlo.

La carpeta de la prueba tiene, en este orden: el área «archivo», archivada, con un proyecto cerrado; y el área «ventas», vigente, con un proyecto cerrado y después uno abierto. El orden está puesto así para ver que lo archivado pasa al final.

| Título que imprime | Situación | Tiene que pasar | La pone en verde |
|---|---|---|---|
| Hidden by default | Esa carpeta, botón apagado | Solo sale «ventas», con su proyecto abierto; el botón dice «Mostrar lo archivado (2)». **Añadido:** con dos proyectos cerrados en el área archivada, sigue diciendo (2). La página ya no trae «Mostrar áreas archivadas» ni «Ocultar áreas archivadas», el botón de hoy | P41 |
| Shown, each one says what it is | La misma, botón encendido | «ventas» primero, con el abierto y después el cerrado, marcado como cerrado; «archivo» al final, marcada como archivada. La página tiene «Archivado», «data-archivado» o «dataset.archivado», y nombra el trozo del menú fuera de él | P41 |
| The choice stays | Botón encendido | El botón dice «Ocultar lo archivado» | P41 |
| Nothing archived, no button | Tres áreas sin nada cerrado. **Añadido:** una de ellas sin proyectos | Con el botón apagado y encendido: no hay botón, y salen todas las áreas, ninguna como archivada, con todos sus proyectos | P41 |

### Cómo se leyó lo que el escenario no precisa

1. El número del botón cuenta las áreas archivadas y los proyectos cerrados de áreas vigentes, como dice el contrato: los proyectos de un área archivada no suman aparte.
2. De un área archivada, la prueba solo mira que salga al final y marcada, no la lista de sus proyectos.
3. El orden de los proyectos de un área es el de su lista en la guía.
4. Un área sin proyectos no es archivada.

### Lo que queda sabido

- La página ya tiene hoy la palabra «Archivada», la etiqueta «cerrado» y la clave `ver-archivadas`: buscarlas no probaría nada, y la prueba no las busca. Lo ve la verificación.
- Que «Archivado» y la marca estén en el menú, y no en otra parte de la página, no lo distingue la prueba: lo ve la verificación. Un comentario que diga «data-archivado» ya cumple la fila; que la marca esté de verdad en lo que pinta el menú lo ve la verificación.
- P41 necesita node en el PATH; sin él no se monta y sale con 2.

## Fase F3 · Lo construido en los dibujos, la escritura para quien construye y los escenarios esenciales (P34, P35 y P36)

Escenarios aprobados por Juanjo Jiménez-Alfaro el 2026-11-27, en el plan (fase F3, versión 1.32.0): los de P34, P35 y P36.

**Cómo están planteadas.** De tres maneras, como en F5 y F6:

- **Lo que el tablero prepara (P34).** A la organización de mentira de P05 se le pone una columna «Pieza» al final de «Datos», «Componentes» e «Infraestructura» (en esta, la primera columna, el nombre de la caja, pasa a llamarse «Recurso»), y otra última entrada de seguimiento, con los siete puntos de la plantilla del seguimiento. Se genera el tablero y se lee lo que prepara para la pestaña Desarrollo: cada caja con su pieza y su estado, las piezas que el plan no tiene y lo unido fuera del diseño.
- **Lo que dice la apertura (P35).** Se abre la sesión del portal de mentira con una cuenta, como en P23, y se lee lo que la apertura le dice a la sesión. Para tener personas distintas en cada rol, la guía tiene cuatro personas con cuenta (Ana, Luis, Marta y Pablo); acepta Marta, audita Pablo, y construye y administra Ana.
- **Lo que lee el plan (P36).** Se le pasa al lector del plan el plan de mentira de P05, con títulos que terminan en «(esencial)» y con F1 cerrada y F2 en curso, y se mira qué escenarios marca y qué lista para la verificación de una fase.
- **La página como texto (P34 y P36).** Que la página del tablero traiga la marca del estado de las cajas (`data-estado`), nombre lo que va bajo el dibujo (`piezas_desconocidas` y `fuera_del_diseno`) y traiga la marca del escenario esencial (`data-esencial`).

Hoy fallan todas las filas, y deben: la pieza que las pone en verde aún no existe.

**Lo que queda para la verificación en pantalla**, porque estas pruebas no lo ven:
- **P34.** El borde y la intensidad de cada caja según el estado de su pieza, y que su color siga diciendo su grupo o tipo. Que la caja de una pieza desconocida salga sin estado. Que bajo el dibujo salgan, con sus palabras, la pieza que el plan no tiene y lo unido fuera del diseño (la prueba solo ve que la página nombra esos datos).
- **P35.** Que la sesión conecte de verdad los repositorios con escritura, que no conecte nada a quien no construye, y que los conecte solo para leer cuando lo que se pide necesita el código.
- **P36.** La marca de esencial en la ventana de la pieza (la prueba solo ve que la página trae `data-esencial`). Y el cuarto escenario entero: que la sesión no pida el sí cuando el informe de la verificación trae un esencial de una fase anterior fallado, y que diga cuál. El escenario dice que lo comprueba la verificación, no una prueba; P36 lo imprime como «queda para la verificación» y no lo cuenta.

### P34 · Lo construido, en los dibujos

La columna «Pieza» de la muestra: cliente P01, pedido P03, producto P02 y categoria sin pieza; Tienda web P01, API P02, Motor de pagos P03 y Panel interno sin pieza; Servidor web P02, Base de datos P01 y Dominio sin pieza. En «Infraestructura», con la columna del plan, la primera se llama «Recurso» («| Recurso | Para qué | Dónde | Conecta con | Pieza |»), como decidió quien acepta (shared-memory/plugin-memoria#2026-11-27-13).

| Título que imprime | Situación | Tiene que pasar | La pone en verde |
|---|---|---|---|
| Each box takes its piece's state | La columna «Pieza» en las tres tablas; la última entrada da P01 `entregada`, P02 `en curso` y P03 `pendiente`, y su punto 4 dice «- pendiente de revisar» | Cada caja trae su pieza y el estado de esa pieza, tal cual; la caja sin pieza, los dos vacíos (null). El grupo y lo demás de cada caja, como hoy. Ninguna pieza desconocida y ningún aviso que nombre «Pieza». La página tiene `data-estado`. **Añadido:** lo unido fuera del diseño va vacío («pendiente de revisar» no es una cosa unida); y con otra última entrada que da P01 `unida`, no nombra P03 (la anterior sí) y dice en su punto 4 «- nada», las cajas de P01 llevan `unida` tal cual, las de P03 salen sin estado y lo unido fuera del diseño va vacío (`[]`) | P34 |
| Without the column, as today | La muestra tal cual (su última entrada no tiene punto 4) | Cada caja trae pieza y estado vacíos (null), ninguna pieza desconocida, ningún aviso que nombre «Pieza», el diseño se lee como en P05, y lo unido fuera del diseño va vacío (`[]`) | P34 |
| **Añadido:** Without the column, as today (an «Infraestructura» without «Recurso»: its «Pieza» is the box's name) | Un diseño de antes: la muestra de P05 tal cual, cuya «Infraestructura» empieza por «Pieza» y no tiene «Recurso»; la última entrada da P01 `entregada`, P02 `en curso` y P03 `pendiente` | Servidor web, Base de datos y Dominio salen con su nombre y su «Conecta con» de P05, sin pieza ni estado (null), y ninguno de esos nombres está en las piezas desconocidas | P34 |
| A piece the plan does not have | «pedido» dice P09, que el plan no tiene. **Añadido:** el seguimiento da P09 `entregada` | «pedido» sale sin estado; las demás cajas, con el suyo. P09 está en las piezas desconocidas. La página nombra `piezas_desconocidas` | P34 |
| What was merged outside the design | La última entrada lleva los siete puntos; el 4, «4. Lo que lo unido añade y el diseño no tiene:» y debajo «- Servicio de cupones (muestra/portal#41)» y «- Exportación a Excel (muestra/portal#43)» | Lo unido fuera del diseño es la lista de esas dos líneas. **Añadido:** no trae el punto 4 de la entrada anterior («- Buscador de pedidos (muestra/portal#12)») ni nada de los otros seis puntos de la última. La página nombra `fuera_del_diseno` | P34 |

### P35 · Los repositorios, conectados solo para quien construye

| Título que imprime | Situación | Tiene que pasar | La pone en verde |
|---|---|---|---|
| Whoever builds gets write access | Ana, en «Construye» con su correo, abre la sesión | Un paso de la apertura nombra el repositorio y pide conectarlo «con escritura» «antes de trabajar», como hoy. **Añadido:** con Marta, que solo acepta, la RESPUESTA no contiene la palabra «escritura» (sin esto la fila pasaría hoy, que todos reciben escritura) | P35 |
| Anyone else gets nothing at opening (only in Acepta) | Abre Marta | La RESPUESTA de la apertura no contiene la palabra «escritura», en ninguna forma, y un paso dice «solo para leer». Desde P69: con quien acepta o audita (Marta, Pablo) se aparta la única frase que pide escritura para el seguimiento o la auditoría («Si lo que se pide es el seguimiento o la auditoría … solo lee: …»); la palabra en cualquier otro sitio, o con una cuenta sin rol, sigue fallando | P35, P69 |
| Anyone else gets nothing at opening (only in Audita) | Abre Pablo | Lo mismo | P35 |
| Anyone else gets nothing at opening (in no role) | Abre una cuenta que no está en ningún rol ni en «Quién es quién» | Lo mismo | P35 |
| Several builders | «Construye: Ana Pérez (ana@muestra.mx) · Marta Ruiz (marta@muestra.mx)» | Con Ana y con Marta, la apertura pide conectar con escritura. Pasa hoy, que todos la reciben: ver «Lo que queda sabido» | P35 |
| A builder without an account is found by name | «Construye: Luis Gómez», y Luis con su correo en «Quién es quién» | Con Luis, la apertura pide conectar con escritura. **Añadido:** con Ana, que ya no construye, la RESPUESTA no contiene la palabra «escritura» | P35 |
| A builder without an account is found by name (the name is not in «Quién es quién») | «Construye: Rosa Vidal», que no está en «Quién es quién» | Con Ana, Marta, Luis y la cuenta sin rol, la RESPUESTA no contiene la palabra «escritura», y nombra a Rosa Vidal y «Quién es quién» (dice por qué nadie la recibe sin decir la palabra) | P35 |

### P36 · Los escenarios esenciales, antes de cada sí

| Título que imprime | Situación | Tiene que pasar | La pone en verde |
|---|---|---|---|
| An essential scenario is marked | El primer escenario de P01 termina en «(esencial)». **Añadido:** el de P02 lo lleva a mitad: «Cada producto (esencial) muestra su precio» | Ese escenario es esencial y los otros tres no (tampoco el de P02). La página tiene `data-esencial` | P36 |
| The verification gets the essential ones of earlier phases, apart | F1 cerrada, con los dos escenarios de P01 esenciales (el de P02 no); F2 en curso | Para F2: su escenario y, aparte, los dos de P01 con su pieza | P36 |
| **Añadido:** The verification gets the essential ones of earlier phases, apart (one of the phase's own) | Lo mismo, y el escenario de P03 (F2) también esencial | Para F2: el de P03 va con los de la fase, no aparte; aparte, los dos de P01 | P36 |
| No essential ones, only the phase's | F1 cerrada sin ningún esencial; F2 en curso | Para F2: su escenario y ningún esencial. **Añadido:** para F1, que no tiene fases antes, sus tres escenarios y ningún esencial, aunque el escenario de P03, de F2 (una fase posterior), sea esencial | P36 |
| (no se cuenta) A failing essential one stops the yes | — | Lo comprueba la verificación: la prueba lo imprime como «queda para la verificación» | la verificación |

### Cómo se leyó lo que el escenario no precisa

1. **P34.** La columna «Pieza» lleva el identificador de la pieza del plan («P01»), y va al final de cada tabla; en «Infraestructura», la primera columna se llama entonces «Recurso». Un diseño sin «Recurso» es de antes: su «Pieza» es el nombre de la caja y no hay pieza del plan. Una celda vacía se lee como sin pieza: la prueba acepta null o «» para la pieza, y exige null para el estado.
2. **P34.** El estado de una caja es el de su pieza en la última entrada del seguimiento, tal cual lo escribe; una pieza que esa entrada no nombra, o que el plan no tiene, deja la caja sin estado (null), aunque el seguimiento la nombre.
3. **P34.** «Lo que el seguimiento encontró unido y fuera del diseño» es lo que la última entrada dice en su punto 4. La entrada de la prueba sigue los siete puntos de la plantilla (`seccion-desarrollo.md`), con la tabla en el 2, y el punto 4 con la forma fija que decidió quien acepta (shared-memory/plugin-memoria#2026-11-27-14): «4. Lo que lo unido añade y el diseño no tiene:» y debajo una línea «- <nombre> (<repositorio>#<número>)» por cosa, o «- nada», o «- pendiente de revisar» mientras el subagente seguimiento no lo ha revisado. Lo unido fuera del diseño son los nombres de esas líneas, tal cual («Servicio de cupones (muestra/portal#41)»), sin «nada» ni «pendiente de revisar».
4. **P34.** «Sin aviso» quiere decir que ningún aviso nombra «Pieza».
5. **P35.** «Pide conectar con escritura» es lo que P23 ya pide: un paso que nombra el repositorio y dice «con escritura» y «antes de trabajar». «No conecta ninguno» es que, para quien no construye, la RESPUESTA no contenga la palabra «escritura» en ninguna forma, como dice el contrato del encargo: ni «con escritura», ni «acceso de escritura», ni para decir que no («no conectes ningún repositorio con escritura» también falla). Es la lectura que aceptó quien acepta: así una apertura no puede colar la escritura con otras palabras. Lo de solo leer, que un paso diga «solo para leer». Por lo mismo, cuando el nombre de «Construye» no está en «Quién es quién», la apertura dice por qué sin la palabra: nombrando a la persona y «Quién es quién».
6. **P35.** Dos personas en «Construye» van separadas por « · », como los repositorios en «Repositorios:». Un nombre sin cuenta va solo («Construye: Luis Gómez»).
7. **P35.** «Dice por qué» es que la apertura nombre a la persona de «Construye» que no encuentra y «Quién es quién».
8. **P36.** El lector puede dejar o quitar « (esencial)» del título: la prueba compara los títulos sin él. Las listas de escenarios a verificar se comparan sin orden. La fase se pasa por su identificador («F2») y el plan es el que da `read_plan`.
9. **P36.** «F1 entregada» es F1 con el estado `cerrada` en «Fases».

### Lo que queda sabido

- **P34 y la tabla «Infraestructura».** Lo decidió quien acepta (shared-memory/plugin-memoria#2026-11-27-13): su primera columna pasa a llamarse «Recurso» (el nombre de la caja), y «Pieza», en las tres tablas, es la pieza del plan. Un diseño de antes, sin «Recurso» (la muestra de P05 y las de P21), se sigue leyendo como hoy: su «Pieza» es el nombre de la caja. La muestra de P34 con la columna lleva «Recurso»; la fila añadida de «Without the column» comprueba el diseño de antes. Cambiar la plantilla del diseño es de la pieza, no de estas pruebas.
- **P35.** Las filas positivas («recibe escritura») pasan hoy, porque hoy todos la reciben; «Whoever builds» y «found by name» fallan solo por su parte añadida, la cuenta que no construye. **«Several builders» pasa hoy**: se le quitó la cuenta que no construye (Pablo) porque repetía lo que ya comprueban las otras filas; lo que comprueba, que las dos que construyen reciban escritura, lo cumple hoy el código.
- **P36.** El cuarto escenario no tiene prueba: lo dice el propio escenario.
- Ninguna de las tres necesita pytest ni node.

## P07 · La auditoría, a pedido

Escenarios aprobados por Juanjo Jiménez-Alfaro el 2026-11-27, en el plan. La auditoría monta en una carpeta temporal la raíz de muestra de P05 con un `configuracion.md` de la plantilla, pone delante en el PATH un `gh` falso que responde la API REST de GitHub desde los datos de cada escenario, corre `recoger_github.py --auditoria` y, con su JSON, `auditoria.py --json` (y `--escribir`, que es el sí). Desde la 2.0.0 (P52) la auditoría es a pedido, sin calendario, y P07 lleva dentro lo que antes importaba de P06 (la raíz, el `gh` falso y cómo se corren los scripts): P06, P43, P44 y P45, del seguimiento de antes, salieron con él, y el seguimiento corto se prueba en `pruebas/sesion/probar_seguimiento.py`.

### P07 · La auditoría

| Título que imprime | Situación | Tiene que pasar | La pone en verde |
|---|---|---|---|
| A failing rule is proposed with its evidence | La regla de la rama principal exige «pruebas» y «secretos», no «pruebas de aceptación»; sin `--escribir` | `filas.R2.estado` es «no cumple» y su `evidencia` nombra «pruebas de aceptación»; `escrita` es false y `configuracion.md` no cambia | P06 + P07 |
| No access is said, not guessed | GitHub responde 403 a la regla y a los rulesets (y a la protección clásica) | R1 y R2 tienen `estado` «sin comprobar», y su `evidencia` da el motivo; `escrita` es false y `configuracion.md` no cambia | P06 + P07 |
| A merged pull request without a piece fails R6 | Desde la última auditoría (28 de octubre), unido #51 «Arregla la portada», de una persona. **Añadido:** también #52 de pieza, #53 «Escenarios · », #54 «Kit · », #55 una reversión y #56 un «Bump …» de dependabot, y #50 «Ajusta el pie de página», sin pieza, unido el 20 de octubre, antes de la última auditoría | R6 tiene `estado` «no cumple» y su `evidencia` da el número 51. **Añadido:** ninguno de los números 50 y 52 a 56 sale en esa evidencia, con o sin «#» | P06 + P07 |
| With the yes, one change; what the API cannot see stays | La regla bien puesta salvo el check de aceptación; antes, R1 «no cumple» y R2 «cumple»; con `--escribir` | `escrita` es true; R1 es «cumple» y R2 «no cumple» en el JSON, y en el archivo quedan «cumple · hoy» y «no cumple · hoy»; PL3 a PL7, R4, R5 y R7 quedan como estaban y están en `sin_api`; fuera de las filas que propone la auditoría (R1, R2, R3, R6, PL1, PL2) y de «actualizado:», el archivo no cambia | P06 + P07 |

En las cuatro, `auditoria.py --json` sale con 0, o con 3 si alguna fila queda «sin comprobar» (con alguna así también vale 0).


## P47 · «base», los títulos y la pregunta del repositorio

Escenarios aprobados por Juanjo Jiménez-Alfaro el 2026-11-29, en el plan (versión 1.32.3): los once de P47, en tres archivos. El escenario 4 se aprobó otra vez el 2026-11-30 (decisión shared-memory/plugin-memoria#2026-11-30, Juanjo Jiménez-Alfaro): la lista con títulos es solo de la apertura completa; la mínima no abre ningún `proyecto.md` y su respuesta dice que un nombre que la petición usa y su lista no tiene se prueba como título con la apertura completa.

**Cómo están planteadas.** De tres maneras:

- **Lo que el tablero prepara (`P47_base_entregada.py`, escenarios 1 a 3).** A la organización de mentira de P05 se le pone la columna «Pieza» de P34 al final de «Datos», «Componentes» e «Infraestructura» (en esta, la primera columna se llama «Recurso»), y en la fila que en P34 va sin pieza (categoria, Panel interno y Dominio) se escribe «base». Se genera el tablero y se lee lo que prepara para la pestaña Desarrollo: la pieza y el estado de cada caja, y las piezas que el plan no tiene. La página del tablero se lee como texto, buscando la frase del detalle «Se construyó antes del plan».
- **Lo que dice la apertura sin proyecto o con un título (`P47_titulos.py`, escenarios 4 a 8).** A la organización de mentira se le añade un área `shared-memory` (en la tabla de áreas de `guia.md`, con Ana Pérez de responsable y Luis Gómez, que pasa a tener cuenta, de colaborador) y su `area.md` con su bloque «Proyectos». Los proyectos, cada uno con el `proyecto.md` del portal con otro título: `shared-memory/product-design` («Platform»), `shared-memory/plugin-memoria` («Plugin»), `shared-memory/website` y `ventas/sitio` (los dos «Website»), y el restringido `shared-memory/interno` («Ronda»), cuya línea en el bloque es «- `interno/` — restringido: responsable Ana Pérez. Lo interno de la organización», en la forma del contrato. El área de ventas lleva también su bloque, con el portal («Portal»), la campaña («Campaña») y el sitio. Las descripciones de las líneas no contienen el título, para que la línea lo lleve solo si la apertura lo pone. Se abre con la cuenta de Ana, o de Luis para el restringido, y se leen la lista «PROYECTOS POR ÁREA», la sección «=== PROYECTO <ruta>» y la «RESPUESTA».
- **Lo que pide la apertura al conectar (`P47_pregunta_del_repositorio.py`, escenarios 9 a 11).** Se abre el portal de mentira con los roles de P35 (acepta Marta, audita Pablo, construye y administra Ana) y se lee el paso de la «RESPUESTA» que conecta el repositorio (`muestra/portal`, en lugar de `TuOpinas/memoria`). Como dice el plan, los tres escenarios se prueban por esa instrucción.

Hoy fallan todas las filas, y deben: la pieza aún no existe (las cajas «base» salen sin estado y como pieza desconocida; la lista no lleva títulos; un título en lugar de `area/proyecto` hace salir la apertura con 1, «El proyecto va como <area>/<proyecto>»; el paso no trae la pregunta).

### «base» en los dibujos

| Título que imprime | Situación | Tiene que pasar | La pone en verde |
|---|---|---|---|
| A box built before the plan is drawn as delivered | «base» en una fila de cada tabla; la última entrada de P34 da P01 `entregada`, P02 `en curso` y P03 `pendiente` | Cada caja «base» trae `"pieza": "base"` y `"estado": "entregada"`; «base», en ninguna forma, está en las piezas desconocidas; la página trae «Se construyó antes del plan» | P47 |
| «base» needs no follow-up (the follow-up has no entry) | El mismo diseño; el seguimiento con su cabecera y sin ninguna entrada | Las cajas «base», `entregada`; las que nombran una pieza del plan, con su pieza y sin estado (null); «base» no es pieza desconocida | P47 |
| «base» needs no follow-up (no follow-up file) | El mismo diseño, sin el archivo del seguimiento | Lo mismo | P47 |
| «base» is read whatever its case | «Base» en «Datos», «base» con espacios de más alrededor en «Componentes» y, **añadido**, «BASE» en «Infraestructura» | Cada una trae `"pieza": "base"` y `"estado": "entregada"`, y ninguna forma de «base» está en las piezas desconocidas | P47 |

### Los títulos al abrir

| Título que imprime | Situación | Tiene que pasar | La pone en verde |
|---|---|---|---|
| The list carries the board's title | Ana abre sin proyecto, completa y con `--minima` | Completa: en «PROYECTOS POR ÁREA», la línea que nombra la carpeta de cada proyecto (`shared-memory/product-design/`…) lleva su título («Platform»…), los seis que Ana lee sin restricción. Mínima: sale con 0, no abre ningún archivo que se llame `proyecto.md`, y una misma línea de lo que sigue a «=== RESPUESTA» dice «título» y «sesión completa». A la lista mínima ya no se le piden títulos | P47 |
| The opening finds a project by its title | Ana abre con «Platform» y con «plugin» (en otra caja que «# Plugin»), y con sus carpetas | Con el título, sale con 0 y trae «=== PROYECTO shared-memory/product-design/proyecto.md» (o el de plugin-memoria), con el mismo texto que con la carpeta; con la carpeta, como hoy | P47 |
| A title two projects share opens neither | Ana abre con «Website» | Sale con 0, sin ninguna sección «=== PROYECTO <ruta>», y la RESPUESTA nombra `ventas/sitio` y `shared-memory/website`, pide elegir y no dice «no se encuentra» (eso es de un título que no existe) | P47 |
| A title no project has | Ana abre con «Ventas», que es el título del área de ventas y de ningún proyecto | Como hoy con una carpeta que no existe: sale con 0, sin sección «=== PROYECTO <ruta>», y la RESPUESTA dice «Ventas» entre comillas latinas, «no se encuentra» y «cuál se abre» | P47 |
| A restricted project the account cannot read is not found by its title | Luis, que colabora en `shared-memory` y no es el responsable de «Ronda», abre sin proyecto (completa y mínima) y con «Ronda» | En su lista, la línea de `shared-memory/interno/` sigue con «restringido: responsable Ana Pérez» y ninguna línea dice «Ronda»; con «Ronda», como un título que no existe (sale con 0, sin sección «=== PROYECTO <ruta>», «no se encuentra» y «cuál se abre»). **Añadido:** en la lista completa de Luis, la línea de `shared-memory/product-design/` lleva «Platform» (sin esto la fila pasaría con una lista sin títulos) | P47 |

### La pregunta del repositorio

| Título que imprime | Situación | Tiene que pasar | La pone en verde |
|---|---|---|---|
| The permission check refuses: one question | Abre Ana, que construye | El paso de la RESPUESTA que nombra `muestra/portal` trae, literal, «¿Conecto el repositorio?», y dice «control de permisos», «rechaz…» («rechaza», «rechace»…) y una de «una vez más», «otra vez» o «de nuevo» | P47 |
| Another refusal is said, without asking | Abre Ana | En ese mismo paso, el que trae la pregunta, sigue lo de hoy: dice «no se puede conectar» y «motivo» | P47 |
| Nobody else is asked | Abren Marta (solo «Acepta»), Pablo (solo «Audita») y una cuenta en ningún rol | Su RESPUESTA tiene pasos y no trae «¿Conecto el repositorio?». **Añadido:** con Ana, que construye, sí la trae (sin esto la fila pasaría hoy, que no la trae nadie) | P47 |

### Cómo se leyó lo que el escenario no precisa

1. **«Drawn as delivered»** es que la caja traiga `"estado": "entregada"`, y **«read as base»**, `"pieza": "base"`, sea cual sea la forma de la celda. **«Not named under the drawing»** es que ninguna forma de «base» esté en `diseno.piezas_desconocidas`. **«Its detail says it was built before the plan»** es que la página traiga la frase «Se construyó antes del plan»; la prueba no ve que la ventana de la caja la enseñe.
2. **«No follow-up entry yet»** se prueba de las dos formas que dice el encargo: el archivo del seguimiento sin entradas, y sin el archivo. Las cajas que nombran una pieza del plan llevan su pieza y `"estado": null`.
3. **«Each project's line»** es la línea de «PROYECTOS POR ÁREA» que nombra la carpeta del proyecto con su barra final; lleva el título tal cual lo escribe el primer «# » de su `proyecto.md`, distinguiendo mayúsculas. La prueba no fija dónde va el título en la línea ni con qué signos. Al restringido no se le pide el título en la lista de Ana, aunque ella es su responsable: el contrato no dice si lo lleva. En la lista mínima de Luis (escenario 8), que «Ronda» no salga es una comprobación vacía por diseño, porque la mínima no lleva títulos. **La apertura mínima** se juzga como en `pruebas/sesion/probar_abrir.py` («En una raíz migrada, la apertura mínima no baja a los proyectos (1.22.1)»): un audit hook de `open` en el mismo proceso, que corre `abrir.py` con `runpy`, cuenta los archivos que se llaman exactamente `proyecto.md`; tienen que ser cero. El contador vale para una raíz migrada, como la regla de la 1.22.1: por eso, en la copia de la muestra, cada `area.md` lleva en su «## Quién participa» la línea «Responsable y colaboradores: en la tabla de áreas de guia.md.» (la sección va al final, porque los `area.md` de la muestra no la tienen). En un área sin migrar, la mínima sigue leyendo los `proyecto.md` para ver si tienen la estructura anterior, y eso no es de P47. Que la respuesta diga cómo se prueba un nombre como título se busca por «título» y «sesión completa» en una misma línea después de «=== RESPUESTA», sin distinguir mayúsculas.
4. **«As if given its folder»** es la misma sección «=== PROYECTO <ruta>», con el mismo texto (el `proyecto.md`); las demás secciones no se comparan, porque llevan la hora.
5. **«Opens neither»** y **«not found»** son que la apertura salga con 0 y no traiga ninguna sección que empiece por «=== PROYECTO » con espacio (la «=== PROYECTO» sola, que hoy sale con una carpeta que no existe, y «=== PROYECTOS POR ÁREA» no cuentan). **«Asks which one»** es que la RESPUESTA diga «cuál», «elige» o «elegir». **«Is not found and asks which project opens»** es que la RESPUESTA diga el título entre comillas latinas, «no se encuentra» y «cuál se abre», como dice hoy con una carpeta que no existe.
6. **«Cannot read»**: en la muestra, que una cuenta no pueda leer el proyecto se juzga solo por su línea en el bloque «Proyectos» de `area.md` («- `interno/` — restringido: responsable Ana Pérez. Lo interno de la organización», en la forma del contrato) y por la cuenta, que es de Luis y no de Ana; no por si el archivo está en disco, que en la muestra siempre está. Hoy esa cuenta abre el proyecto por su carpeta (`shared-memory/interno`), y la prueba no lo cambia ni lo comprueba: el escenario habla solo de la lista y del título. El restringido vive en una carpeta (`interno`) que no se llama como su título, para que «Ronda» no se confunda con la carpeta.
7. **La pregunta**: literal, solo «¿Conecto el repositorio?». Lo demás se busca por fragmentos, sin distinguir mayúsculas: cuándo se pregunta, por «control de permisos» y la raíz «rechaz» («rechaza», «rechace»…); qué se hace con el sí, por una de «una vez más», «otra vez» o «de nuevo». No se exige ninguna otra palabra (ni «solo cuando» ni «con el sí»). Lo de hoy, en el mismo paso, por «no se puede conectar» y «motivo» («una línea» no, porque el paso de hoy la dice más de una vez y no distingue esa frase). Si quien construye necesita decirlo con otras palabras, se cambia la prueba en un pull request de escenarios. «Asks nothing» en el escenario 10 no tiene fragmento propio: la prueba ve que el mismo paso que trae la pregunta sigue diciendo lo de hoy.

### Lo que queda para la verificación en pantalla

- **«base».** Que la caja se dibuje como entregada, con su borde y su intensidad, y que su detalle diga, en pantalla, que se construyó antes del plan.
- **Los títulos.** Que la conversación diga la lista con los títulos, y que con un título repetido o que no existe pregunte cuál, con la lista. La prueba no ve que, con «Ventas», la apertura enseñe la lista de proyectos: el contrato del encargo no lo fija.
- **La pregunta.** Que la conversación haga la pregunta en una línea, nombrando el repositorio, solo cuando el control de permisos rechaza conectar; que con el sí reintente una vez; que con el no siga sin el repositorio diciendo que construir espera, nunca en la computadora de la persona; y que ante otro rechazo lo diga en una línea con el motivo, sin preguntar.

### Lo que queda sabido

- Ninguna necesita pytest ni node. Importan de P05 la muestra, el generador y `flujo`, sin cambiarlo; P34, P23 y P35 no se pueden importar (corren sus escenarios al cargarse), así que `P47_base_entregada.py` copia la tabla de la columna «Pieza» de P34 y `P47_pregunta_del_repositorio.py` los roles de P35. `P47_pregunta_del_repositorio.py` importa de `P47_titulos.py` cómo se abre y se lee la apertura.
- Partes que ya pasan hoy: con la carpeta en lugar del título, la apertura abre el proyecto; las cajas que nombran una pieza del plan llevan el estado de su pieza (o null sin entrada); la línea del restringido sigue con su responsable y no dice «Ronda»; las cuentas que no construyen no reciben la pregunta. Cada fila falla igual por lo que falta de la pieza.

## P49 · La receta de conexión con la dirección del plugin

Escenarios aprobados por Juanjo Jiménez-Alfaro el 2026-11-30, en el plan: los cinco de P49, en tres archivos.

**Cómo están planteadas.** De tres maneras:

- **Lo que dice `verificar.sh` (`P49_direccion_vieja.py`, escenarios 1 a 3).** Se copia la raíz de muestra del tablero (`pruebas/tablero/raiz/`), se pone al final de su `guia.md` (no tiene «## Versión del método») una sección «## Cómo conectarte» con la forma de la receta que escribe la skill `new`: un paso «3. Escribe exactamente: `<dueño>/<repositorio>`» y un bloque sangrado con cuatro espacios, como el de `new`, con `/plugin marketplace add <dueño>/<repositorio>` y `/plugin install memoria@memoria-marketplace`. Si la `guia.md` de la muestra ya trae «## Cómo conectarte», la prueba no se monta. Se corre `verificar.sh` sobre la copia y se leen sus hallazgos; si no termina su revisión (un error de Python, una salida sin «hallazgos:» ni «cumple el contrato»), la fila falla. La dirección del plugin se lee de `plugin.json`, no se escribe en la prueba. La muestra trae otros hallazgos (proyectos incompletos, un área sin carpeta…): no cuentan.
- **Una sola dirección (`P49_una_direccion.py`, escenario 4).** Se busca en `verificar.sh` la línea `REPO_PLUGIN = "<dueño>/<repositorio>"` y se compara con el repositorio de `plugin.json`.
- **Lo que dice el mantenimiento (`P49_mantenimiento.py`, escenario 5).** Se lee la tabla «Uno a uno, con su pregunta» de `skills/session/mantenimiento.md`.

Hoy fallan todas las filas, y deben: la pieza aún no existe (`verificar.sh` no dice nada de la receta, no tiene la línea `REPO_PLUGIN` y la tabla del mantenimiento no tiene la fila).

| Título que imprime | Situación | Tiene que pasar | La pone en verde |
|---|---|---|---|
| The old address is said | La receta da `TuOpinas/memoria` en el paso 3 y en `/plugin marketplace add` | Exactamente una línea de hallazgo contiene «Cómo conectarte»: es un hallazgo cuya clase lo contiene, sobre `guia.md`, y que dice `TuOpinas/memoria` y la dirección de `plugin.json` (`decisionbits/plugins`) | P49 |
| The current address says nothing | La receta da `decisionbits/plugins`; y otra vez con `Decisionbits/Plugins` | Sale con 0 o 1 y ninguna línea contiene «Cómo conectarte». **Añadido:** con `TuOpinas/memoria`, el hallazgo de la primera fila sí sale (sin esto la fila pasaría hoy, que no hay hallazgo con ninguna dirección) | P49 |
| Without a recipe, nothing new | `guia.md` sin «Cómo conectarte»; y con la sección y un texto sin ninguna dirección | Sale con 0 o 1 y ninguna línea contiene «Cómo conectarte». **Añadido:** el mismo control que en la fila anterior | P49 |
| One address in one place | El repositorio de `plugin.json` (`https://github.com/decisionbits/plugins`) | `verificar.sh` tiene exactamente una línea `REPO_PLUGIN = "<dueño>/<repositorio>"`, y su valor es el final de esa dirección, sin distinguir mayúsculas | P49 |
| The maintenance fixes it with the yes | La tabla que sigue a «**Uno a uno, con su pregunta**» en `mantenimiento.md` | Una fila tiene «Cómo conectarte» en su primera celda, y en la segunda «reemplazo exacto» y «Del responsable de contexto» | P49 |

### Cómo se leyó lo que el escenario no precisa

1. **«One finding on `guia.md`»** es una línea `  <clase>  <ruta>  (<detalle>)` (columnas separadas por dos espacios o más) cuya clase contiene «Cómo conectarte» y cuya ruta es `guia.md`; que sea **una** se mide por las líneas de hallazgo (las que empiezan por dos espacios, antes de la primera «Nota:») que contienen «Cómo conectarte». **«Says that it installs from … and that the repository is …»** es que esa línea contenga las dos direcciones, sin distinguir mayúsculas; la prueba no fija las palabras de alrededor.
2. **«No finding about the recipe»** es que ninguna línea de la salida contenga «Cómo conectarte», en ninguna parte (también en las notas).
3. **«Names no address»**: la sección dice «Pide a quien administra la carpeta que te dé acceso y que te diga cómo instalar el plugin.», sin nada entre comillas invertidas y sin `/plugin marketplace add`.
4. **«Moving the repository again changes both or fails»** es la comparación de la fila 4: si alguien cambia `plugin.json` y no `verificar.sh` (o al revés), la prueba falla. La línea se busca tal cual (`REPO_PLUGIN = "…"`, con un espacio a cada lado del igual, con sangría o sin ella); otra forma de escribirla no cuenta. Que `verificar.sh` use de verdad ese valor al comparar lo cubren las filas 1 y 2, que leen la dirección de `plugin.json`. **Aceptado:** la línea vive en `verificar.sh` y no en `context_core`; si un día se lleva allí, esta prueba cambia con ella.
5. **El mantenimiento** se juzga solo por el texto de su fila, distinguiendo mayúsculas («Del responsable de contexto», como las filas de al lado). «La dirección vieja se cambia por la del plugin en las líneas de "Cómo conectarte" y nada más de `guia.md`» no tiene fragmento propio: el contrato del encargo pide solo «reemplazo exacto».

### Lo que queda para la verificación en pantalla

- Que el mantenimiento, con la persona delante, enseñe el hallazgo en llano, pregunte y, con el sí, cambie solo esas líneas de `guia.md` (la dirección vieja por la del plugin, en el paso 3 y en el bloque), y que con otra cuenta lo diga como del responsable de contexto.

### Lo que queda sabido

- Ninguna necesita pytest ni node; la de `verificar.sh` necesita bash. Importan de `flujo.py` solo el informe y la carpeta temporal, sin cambiarlo.
- Partes que ya pasan hoy: sin la receta o con la dirección actual no sale ningún hallazgo de la receta (por eso las filas 2 y 3 llevan el control añadido).

## P57 · Un cierre de una cuenta de fuera del proyecto se rechaza

Escenarios de la pieza, del encargo de P57 (2026-12-01): `cerrar.py` rechaza la escritura de una cuenta que ni responde por el proyecto ni colabora en él, según la tabla de áreas de `guia.md` y la línea «Colabora:» del proyecto; la lectura sigue abierta.

**Cómo están planteadas.** `P57_cierre_de_fuera.py` escribe una raíz pequeña en una carpeta temporal: dos áreas, ventas (responsable Ana Pérez, colabora Rosa Díaz) y compras (responsable Pedro Gil), y el proyecto `ventas/campana` con «Colabora: Marta Ruiz». Cada fila corre `cerrar.py` con `--cuenta` en una raíz nueva y mira el código de salida, el «error» del JSON y si el registro cambió. La última fila corre `abrir.py`. Sin `--cuenta`, `cerrar.py` no sabe quién escribe y sigue como hoy: la skill siempre la pasa.

Al escribirse, las tres primeras filas y la última pasan (es lo de hoy, y no se debe romper) y las otras cuatro fallan, y deben: la pieza aún no existe.

| Título que imprime | Situación | Tiene que pasar | La pone en verde |
|---|---|---|---|
| La responsable del área cierra | Ana cierra una sesión | Se escribe la entrada | — (ya pasa) |
| Quien colabora en el área cierra | Rosa, en la columna «Colabora» de ventas | Se escribe | — (ya pasa) |
| Quien colabora en el proyecto cierra | Marta, solo en «Colabora:» del proyecto | Se escribe | — (ya pasa) |
| El responsable de otra área no cierra aquí | Pedro, responsable de compras | Sale con 1, no escribe nada, y el error nombra su cuenta, dice que escribe Ana Pérez y que se pide entrar en «Colabora:» | P57 |
| Una cuenta que no está en la raíz no cierra | Una cuenta en ninguna fila de `guia.md` | Lo mismo | P57 |
| Una decisión de una cuenta de fuera no se registra | Esa cuenta registra una decisión a mitad de sesión | `decisiones.md` no cambia; el mismo error | P57 |
| La comprobación de una cuenta de fuera se rechaza | Esa cuenta llama con `--comprobar` | Sale con 1 y el mismo error, para no preparar el cierre en balde | P57 |
| Una cuenta de fuera sigue pudiendo leer | Esa cuenta abre la sesión | `abrir.py` corre e imprime el proyecto | — (ya pasa) |

## P54 · Un alcance corto y fijo, y qué se registra

Escenarios de la pieza, del encargo de P54 y P55 (2026-12-01) y de la decisión shared-memory/plugin-memoria#2026-12-01-4: «Alcance» es corto y fijo y solo cambia por una decisión que diga que lo amplía; una decisión se registra solo cuando cambia el alcance, es difícil de revertir, afecta a otro proyecto o persona, o reemplaza a otra, y lo demás va en «Avances»; una revisión entrega solo lo que bloquea; la apertura no propone focos; «Siguientes pasos» lleva diez como mucho y el límite nunca bloquea el cierre: `cerrar.py` lo cuenta y lo dice en una línea, sin preguntar (el límite como regla de escritura de la sesión, decisión de decisionbits-product/plugin del 2026-12-02 que reemplaza a #2026-12-02-7).

**Cómo están planteadas.** `P54_alcance_y_registro.py` escribe una raíz pequeña con el proyecto `ventas/campana` y tantas tareas como pide cada fila, corre `cerrar.py` con la cuenta de su responsable y mira el código de salida, el «error» y si algo cambió. Las cuatro últimas filas leen el texto de las skills, porque lo que cambian es lo que Claude hace al leerlas. El límite cuenta solo cuando el cierre escribe `proyecto.md`: una decisión a mitad de sesión no lo toca.

Al escribirse pasan la primera, la quinta y la última (lo de hoy, o lo que ya trajo P53) y fallan las demás, y deben.

| Título que imprime | Situación | Tiene que pasar | La pone en verde |
|---|---|---|---|
| Diez tareas se escriben | Un cierre deja diez tareas | Se escriben la entrada y `proyecto.md` | — (ya pasa) |
| Once tareas se escriben y se dicen sin preguntar | Un cierre deja once, con una decisión | Sale con 0, escribe la entrada, la decisión y `proyecto.md`, devuelve `pasos_de_mas` 11 y la respuesta dice el límite de diez y cuántas deja (#2026-12-02). **Cambiada al simplificar P70** (2026-12-02): ninguna línea de la respuesta que nombre «Siguientes pasos» pregunta; pesar el paso nuevo es de la sesión, antes del cierre | P54 |
| La comprobación las cuenta sin escribir | Lo mismo con `--comprobar` | Sale con 0, no escribe nada y devuelve `pasos_de_mas` 11 | P54 |
| Un proyecto con doce se escribe y se dice | Un proyecto con doce; un cierre que solo reescribe el `Estatus`, otro que quita dos, y uno con diez que añade un paso numerado | El primero se escribe, devuelve `pasos_de_mas` 12 y lo dice sin preguntar; el segundo se escribe; el tercero cuenta 11, como la apertura. **Cambiada al simplificar P70**: antes se preguntaba | P54 |
| Una decisión a mitad de sesión no la frena el límite | El proyecto con doce registra una decisión sola | Se escribe | — (ya pasa) |
| La apertura no propone focos | La apertura completa y `session/SKILL.md` | Ni la RESPUESTA ni la skill piden focos ni «¿por cuál empezamos?»; la skill dice que no se propone ninguno | P54 |
| Qué se registra como decisión | `escribir.md` sección 4 y `cerrar.md` | Dicen los cuatro casos y que lo demás va en «Avances» | P54 |
| El alcance es corto y fijo | `escribir.md` sección 3 | «Alcance» cambia solo por una decisión que diga que lo amplía; «Siguientes pasos», diez como mucho | P54 |
| Una revisión entrega solo lo que bloquea | `review/SKILL.md` | Lo dice | — (ya pasa, P53) |

## P55 · El cierre en siete pasos, en el contenedor

Escenarios de la pieza, del mismo encargo, de la fila S7 de la revisión de simplificación y de la decisión shared-memory/plugin-memoria#2026-12-01-14: el cierre pasa de catorce pasos a siete; la apertura completa y el cierre corren en el contenedor sobre una copia y lo escrito vuelve con `device_commit_files`; `sin-consola-sesion.md` se funde en ese camino; la apertura deja de ofrecer la revisión de permisos (lo que quedó de P57).

**Cómo están planteadas.** `P55_cierre_en_siete_pasos.py` lee `cerrar.md` y `SKILL.md` de la skill `session`, y corre `abrir.py`, `cerrar.py` y `espejo.py` sobre una raíz pequeña y una copia suya, como en el contenedor.

Al escribirse pasan «Una regla para las preguntas complejas» y «El cierre vuelve con device_commit_files» (ya existían) y fallan las demás, y deben.

| Título que imprime | Situación | Tiene que pasar | La pone en verde |
|---|---|---|---|
| El cierre tiene siete pasos | «Close the session» de `cerrar.md` | Siete pasos numerados: lo que solo está en la conversación, bitácora, decisiones, estatus y siguientes pasos, la línea de `area.md`, cabeceras, rotación; ninguno es la cola del tablero, las notas sueltas, los traspasos ni el `Estatus` del área, que se reescribe solo cuando su responsable lo pide | P55 |
| Sin pregunta por las notas sueltas | `--comprobar` con una nota del taller que nada cita | No devuelve «sin_citar» | P55 |
| Una regla para las preguntas complejas | `session/SKILL.md` | Dice que en una pregunta compleja se miran otras áreas y proyectos y se dice qué no se leyó | — (ya pasa) |
| Un solo camino, en el contenedor | El plugin | `sin-consola-sesion.md` no existe ni se nombra; `SKILL.md` abre con `device_stage_files` y `cerrar.md` devuelve con `espejo.py devolver` y `device_commit_files`; ninguna de las dos manda descargar ni correr nada en la computadora | P55 |
| abrir.py no manda trabajo a la computadora | Una raíz que la consola no ve, y una apertura completa sobre una copia con la raíz atrasada | No nombra el anexo que se fue; pone al día el método con `device_commit_files` y nada en la computadora | P55 |
| La apertura no ofrece revisar los permisos | El administrador de una raíz en Google Drive abre | Ni la línea PERMISOS ni la pregunta | P55 |
| El cierre vuelve con device_commit_files | `cerrar.py` sobre una copia registrada | Su «respuesta» pone primero la devolución, y `espejo.py devolver` lista lo escrito con su `expectedMtimeMs` | — (ya pasa) |
| **Añadido:** La marca del tablero es interna | Un cierre | La «respuesta» sigue pidiendo la marca en «cierres», y el recuadro no lleva fila del tablero (Juanjo, 2026-12-02) | P55 |
| **Añadido:** Sobre una copia, existe lo que dice el listado | Un proyecto de desarrollo cuyo prototipo no se copió; un documento solo en la copia; el seguimiento con su archivo en la carpeta y no en la copia | Sin listado, la apertura dice que no pudo comprobarlo; con el listado que lo trae, nada; con uno sin él, que no existe. El cierre rechaza el documento que solo está en la copia y acepta el declarado nuevo. El seguimiento para y pide traerlo (Juanjo, 2026-12-02) | P55 |

## P65 · Lo que solo lee conecta para leer

Escenarios aprobados por Juanjo Jiménez-Alfaro el 2026-12-01, en la sesión de coordinación de plugin-memoria: el seguimiento se paró dos veces porque la sesión pidió conectar `decisionbits/plugins` con escritura y el control de permisos lo rechazó. Se prueban, como P47, por el paso de la «RESPUESTA» que conecta el repositorio en el portal de mentira (construye Ana), y por el párrafo del seguimiento de `skills/development/SKILL.md`. Lo que la conversación hace con esa instrucción queda para la verificación.

| Título que imprime | Situación | Tiene que pasar | La pone en verde |
|---|---|---|---|
| Whoever builds connects to read when the request only reads | Ana abre el portal | El paso que nombra `muestra/portal` dice «solo para leer», nombra «seguimiento» y «estado», y deja «con escritura» para «construir» | P65 |
| A refusal leaves the follow-up honest | Lo mismo | Ese paso dice que con el no se dice lo que «no pudo leer» y que lo de la carpeta no se da como «estado actual» | P65 |
| The follow-up asks to read | El párrafo «On request only» del seguimiento | Dice «with write» y «only reads» (desde P69, #2026-12-02-3: antes «to read» y «never with write») y, con el rechazo, lo que «could not read» | P65, P69 |

Hoy fallan las tres, y deben: el paso pide escritura para todo y el párrafo no habla de escritura ni del rechazo.

## P69 · El seguimiento conecta con escritura

Escenarios aprobados por Juanjo Jiménez-Alfaro el 2026-12-02 (decisión decisionbits-product/plugin#2026-12-02-3, que cambia P65): `seguimiento.py` y `recoger_github.py` leen solo por la API REST de GitHub (`gh api`), y una sesión en la nube llega a esa API solo con el repositorio conectado con credenciales; conectado para leer, `gh api` contesta «GitHub access to this repository is not enabled for this session». Así que el seguimiento y la auditoría conectan con escritura, diciendo en una línea que solo leen. Se prueban en `P69_seguimiento_con_escritura.py`: el primero, el tercero y el cuarto, como P65, por el paso de la «RESPUESTA» de la apertura que nombra `muestra/portal` en la raíz de muestra de P47 (construye Ana; con los cambios de P65, acepta Marta Ruiz y audita Pablo Díaz, y Luis Gómez tiene cuenta y ningún papel); el segundo corriendo `seguimiento.py <raíz> ventas/portal --asked-by "Ana Pérez" --save` sobre la raíz de muestra de `pruebas/sesion/probar_seguimiento.py` (copiada), con un `gh` falso delante en el PATH que a cada llamada escribe «gh: GitHub access to this repository is not enabled for this session (HTTP 403)» y sale con 1.

**Cómo se lee lo que el escenario deja abierto.** «Dice que solo lee en una línea» es que el paso dice «solo lee». «La pregunta de estado y la consulta siguen para leer» es que el paso dice «solo para leer», «pregunta de estado» y «consulta», y que ninguna cláusula con «solo para leer» nombra «seguimiento»; una cláusula es lo que va entre «;», un punto que cierra oración o un salto de línea (las comas y los dos puntos no cortan: un texto que ponga el seguimiento y «solo para leer» en la misma frase separados solo por comas falla). «No guarda nada» es que, sin seguimiento anterior, no se crea `entregables/seguimiento.md`, y que uno anterior queda igual byte a byte. «Su mensaje dice que se conecte con escritura» es que stdout o stderr dicen «con escritura». En el cuarto (aprobado aparte el mismo día), «quien acepta o quien audita y no está en «Construye»» es abrir con marta@muestra.mx y, aparte, con pablo@muestra.mx; «nada se conecta al abrir» es que el paso dice «No conectes ningún repositorio al abrir»; «con escritura para un seguimiento o una auditoría, diciendo en una línea que solo lee y sin cambiar nada» es que dice «seguimiento», «auditoría», «con escritura», «solo lee» y «no cambies nada»; «lo demás sigue para leer» es que dice también «solo para leer». «Lo demás» incluye a quien no tiene papel: abriendo con luis@muestra.mx, el paso no dice «con escritura». Que la escritura vaya solo con el seguimiento o la auditoría, y no con lo demás, no se separa por cláusulas como en el primero: el paso de quien no construye ya mezcla ambas cosas, y eso queda para la verificación.

**Añadido, más allá de los escenarios** (marcado «(añadido)» en lo que imprime): en el primero, que el párrafo del seguimiento de `development/SKILL.md` («On request only» … `seguimiento.py`) dice «with write» y «only reads» y ya no dice «never with write» (lo de P65, que también contiene «with write»), y que el párrafo de «## The audit» dice «with write»; en el segundo, que `recoger_github.py muestra/portal --desde 2026-12-01 --auditoria` con el mismo `gh` sale con 0 y su «motivo» dice «con escritura».

**Queda para la verificación en pantalla**: que la conversación conecte de verdad con escritura, diga la línea de que solo lee y, si el control de permisos rechaza, pregunte «¿Conecto el repositorio?», como en P47 y P65; y, en el cuarto, que con quien acepta o audita la sesión conecte con escritura solo cuando se pide el seguimiento o la auditoría, y nada al abrir.

| Título que imprime | Situación | Tiene que pasar | La pone en verde |
|---|---|---|---|
| A follow-up or an audit connects with write; a status question stays on read (esencial) | Ana abre el portal; (añadido) `development/SKILL.md` | El paso que nombra `muestra/portal` dice «seguimiento», «auditoría», «con escritura» y «solo lee», y «solo para leer» con «pregunta de estado» y «consulta», sin «seguimiento» en la cláusula de «solo para leer»; (añadido) el párrafo del seguimiento dice «with write» y «only reads», no «never with write», y el de «## The audit», «with write» | P69 |
| A refused API saves nothing and asks to connect with write | `seguimiento.py --save` con el `gh` que rechaza, sin y con seguimiento anterior; (añadido) `recoger_github.py --auditoria` | Sale con 3, no crea ni cambia `entregables/seguimiento.md`, y su salida dice «con escritura»; (añadido) recoger sale con 0 y su «motivo» dice «con escritura» | P69 |
| A refusal and a no leave the answer honest | Ana abre el portal | El paso dice «no pudo leer» y «estado actual» (de P65) | ya hoy |
| Whoever accepts or audits connects with write for a follow-up or an audit | Marta (acepta) y, aparte, Pablo (audita) abren el portal; Luis (sin papel) lo abre | Con Marta y con Pablo, el paso que nombra `muestra/portal` dice «No conectes ningún repositorio al abrir», «seguimiento», «auditoría», «con escritura», «solo lee», «no cambies nada» y «solo para leer»; con Luis, no dice «con escritura» | P69 |

Hoy fallan las dos primeras, y deben: el paso conecta el seguimiento «solo para leer» y no nombra la auditoría, la skill dice «never with write», el párrafo de la auditoría no habla de escritura, y ni `seguimiento.py` ni `recoger_github.py` dicen que se conecte con escritura (sale con 3 y no guarda, eso ya lo hacen). La tercera pasa ya: es lo que P65 dejó y P69 conserva. La cuarta, añadida después, falla en la rama de P69 tal como está, y debe: con Marta y con Pablo el paso ya dice que no se conecte nada al abrir, «solo para leer» y «no cambies nada», pero no nombra el seguimiento ni la auditoría, ni la escritura, ni que solo lee; con Luis ya no dice «con escritura».

## P64 · Menos skills

Escenarios de la pieza, del encargo de P64 (2026-12-02) y de la fila S6 de la revisión de simplificación: `migrar` pasa a ser un anexo de `new` («adoptar una carpeta que ya existe»), y `entregable`, `revisar` y `donde-va` se funden en el contrato (`conventions`) como anexos que se leen cuando tocan; las frases que hoy arrancan cada una siguen arrancando sus instrucciones; lo que dos skills decían dos veces se escribe una.

**Cómo están planteadas.** `P64_menos_skills.py` lee los archivos del plugin: si siguen las cuatro carpetas, si están los cuatro anexos (`new/adopt.md`, `conventions/deliverable.md`, `conventions/publish.md`, `conventions/placing.md`) con lo que les toca y el `SKILL.md` de su skill los nombra, si cada frase de las descripciones de antes está en la descripción de la skill que ahora la lleva (sin tildes ni mayúsculas, y la descripción en 1.024 caracteres como mucho), si algún archivo del plugin o la lista de skills del README manda todavía a una de las cuatro, y si el aviso de arranque traduce sus nombres. `skills/session/` queda fuera de la cuarta fila hasta que se una P66, que es de quien es esa carpeta. Que Claude elija de verdad la skill con cada frase queda para la verificación.

Hoy fallan las cinco, y deben.

| Título que imprime | Situación | Tiene que pasar | La pone en verde |
|---|---|---|---|
| Cuatro skills salen | El plugin | No existen `skills/migrar/`, `skills/entregable/`, `skills/revisar/` ni `skills/donde-va/` | P64 |
| Lo que decían vive una vez, como anexos | `new` y `conventions` | Están los cuatro anexos, cada uno habla de lo suyo y su `SKILL.md` lo nombra | P64 |
| Lo que la gente dice las sigue arrancando | Las descripciones de `new` y `conventions` | Llevan cada frase de antes («migra esta carpeta», «prepara el documento de», «pásalo a vigente», «¿dónde guardo esto?», «ordena Claude outputs»…), apartan «revisa los permisos» y caben en 1.024 caracteres | P64 |
| Nada manda a lo que salió | Los archivos del plugin salvo `skills/session/`, y la lista de skills del README | Ninguno nombra las cuatro skills | P64 |
| El aviso de arranque traduce los nombres de antes | `hooks/arranque.sh` | Su mapa dice `migrar→new` y `entregable, revisar y donde-va→conventions` | P64 |

## P66 · Quién más trabaja

Escenarios del encargo de construcción de F12 de Juanjo Jiménez-Alfaro del 2 de diciembre (`taller/encargo-construccion-F12-P66.md`) y de la decisión shared-memory/plugin-memoria#2026-12-01-14: desde P55 la apertura y el cierre corren sobre una copia cuyas fechas son las de la copia, así que REGISTROS solo da tamaños y el cierre deja «ajenos» y «sin_nombrar» vacíos. P66 los devuelve desde el listado de la carpeta del proyecto (`device_list_dir` recursivo guardado en un archivo), y lo que esta sesión devolvió se sabe por `espejo.py hecho`. Todas salen del encargo salvo lo marcado.

**Cómo están planteadas.** `P66_quien_mas_trabaja.py` arma una raíz pequeña que es a la vez la copia (con `espejo.py instantanea`), escribe el listado con `mtimeMs` calculados desde la hora actual, y corre `abrir.py --sin-fechas --listado` (mira la sección «=== REGISTROS») y `cerrar.py --sin-fechas --abierto <hace 30 minutos> --listado` (mira la última línea JSON). La zona es la de la organización por omisión, America/Mexico_City. «Devuelto por esta sesión» es haber corrido `espejo.py hecho` sobre ese archivo.

**Cómo se leyó lo que los escenarios dejan abierto.**
- «Su fecha y hora» en REGISTROS: la línea que nombra el archivo lleva la fecha `AAAA-MM-DD` y la hora `HH:MM` locales de su `mtimeMs`; el aviso «hace 19 minutos: si no fue esta cuenta, otra persona trabaja ahora en el proyecto» puede ir en esa línea o en otra de REGISTROS.
- «Solo tamaños» (sin listado útil): las líneas de REGISTROS que nombran `proyecto.md`, `sesiones.md` y `decisiones.md` llevan su tamaño y ni una hora `HH:MM` ni la fecha de hoy; la línea «ahora:» (para `--abierto`) no cuenta.
- «ajenos» puede traer cadenas u objetos: basta con que el elemento lleve la ruta desde la raíz (`ventas/campana/proyecto.md`) y la hora ISO en minutos (`AAAA-MM-DDTHH:MM`, sin segundos). «sin_nombrar» lleva la ruta relativa al proyecto tal cual (`taller/nota.md`).
- «En la respuesta, en llano»: la «respuesta» nombra `proyecto.md` junto a su `HH:MM` y dice «otra persona», «alguien más» u «otra cuenta».
- «Alrededor del momento de la devolución»: el `mtimeMs` del listado es 2 segundos antes de que acabe `espejo.py hecho`. «Diez minutos después de la devolución» queda en el futuro respecto al cierre, que corre enseguida.
- «No hay sin_nombrar» (sin listado): la clave no está o va vacía.
- **Añadido:** en «Lo que esta sesión devolvió no es ajeno», el mismo listado trae `proyecto.md` cambiado por otra persona, que sí tiene que salir en «ajenos»; así la prueba no pasa con un «ajenos» siempre vacío. En «Sin listado, el cierre no adivina», la copia tiene `proyecto.md` y las dos notas tocadas después de `--abierto`, y `taller/nota.md` devuelta.

Al escribirse pasan «Sin un listado útil, la apertura no inventa horas» y «Sin listado, el cierre no adivina» (lo que ya hacía P55) y fallan las demás, y deben: `abrir.py` todavía no saca horas del listado y `cerrar.py` aún no entiende `--listado`.

| Título que imprime | Situación | Tiene que pasar | La pone en verde |
|---|---|---|---|
| La apertura dice quién escribe ahora | Listado con `sesiones.md` escrito hace 19 minutos | REGISTROS da a `sesiones.md` su fecha y hora en la zona de la organización y «hace 19 minutos: si no fue esta cuenta, otra persona trabaja ahora en el proyecto» | P66 |
| Una escritura vieja solo lleva su fecha | Listado con `proyecto.md` de hace tres días (y lo demás de hace dos) | Su fecha y hora, y ningún «hace … minutos» | P66 |
| Sin un listado útil, la apertura no inventa horas | Sin `--listado`, y con un listado `"truncated": true` | Solo tamaños: ni «hace … minutos» ni una hora sacada de la copia | — (ya pasa) |
| El cierre nombra lo que cambió otra persona | `proyecto.md` cambiado después de `--abierto` y no devuelto | «ajenos» lo trae con su hora ISO en minutos y la «respuesta» dice que lo escribió otra persona, con su HH:MM | P66 |
| Lo que esta sesión devolvió no es ajeno | `decisiones.md` devuelto, en el listado con la hora de la devolución y el tamaño de la copia | No está en «ajenos» (y `proyecto.md`, cambiado por otro, sí: **añadido**) | P66 |
| Lo que otro escribe después de la devolución es ajeno | `decisiones.md` devuelto, y el listado con una hora diez minutos después, o con otro tamaño | Está en «ajenos» en los dos casos | P66 |
| Lo devuelto que la entrada no nombra va en sin_nombrar | `taller/nota.md` devuelto y cambiado después de `--abierto`, fuera de «escribio»; y nombrado en «escribio» | En «sin_nombrar» como `taller/nota.md` y no en «ajenos»; nombrado, en ninguno | P66 |
| Lo que cambió otra persona es ajeno, no sin_nombrar | `taller/otra.md` cambiado después de `--abierto` y no devuelto | En «ajenos», no en «sin_nombrar» | P66 |
| La comprobación antes del sí también lo dice | Lo mismo que «Lo devuelto…», con `--comprobar` | Su salida trae `taller/nota.md` en «sin_nombrar» | P66 |
| Sin listado, el cierre no adivina | `--sin-fechas --abierto` sin `--listado`, con la copia tocada después de `--abierto` | «ajenos» vacío y sin «sin_nombrar» | — (ya pasa) |
| La skill dice cuándo se toma el listado | `session/SKILL.md` y `session/cerrar.md` | `SKILL.md` dice que REGISTROS de la apertura sale del listado; `cerrar.md` dice que justo antes de `cerrar.py` se toma un `device_list_dir` recursivo del proyecto, se pasa como `--listado` y no se pregunta nada a la persona | P66 |

Queda para la verificación en el candidato instalado: cómo dice Claude a la persona lo que va en «ajenos» y «sin_nombrar», y que en una sesión de verdad toma el listado antes de `cerrar.py`.

## P67 · El kit al día con metodologia-desarrollo

Escenarios aprobados por Juanjo Jiménez-Alfaro el 2026-12-02, en la sesión de coordinación de plugin-memoria: el kit se pone al día con las decisiones tecnologia/metodologia-desarrollo#2026-12-01-4, -5 y -6, que ninguna pieza de F12 tenía. El lector de la sección se prueba por `context_core.development` (`plugins/memoria/lib`); las plantillas, las skills y los subagentes se leen como texto.

| Título que imprime | Situación | Tiene que pasar | La pone en verde |
|---|---|---|---|
| «Administra» is an optional role again | Una sección con «Administra: Luis Gómez (luis@muestra.mx, @luis)», otra sin la línea y otra con la línea vacía | La primera lee a Luis en el rol «Administra»; las otras dos no dicen que falte; la plantilla trae la línea y explica el rol con «configuration», «Prod» y «whoever accepts» | P67 |
| The models go by family | `development/SKILL.md`, `review/SKILL.md` y las plantillas de la sección, del `CLAUDE.md` y del encargo; los dos subagentes | Ningún texto nombra un modelo con su número de versión (salvo los ejemplos de lo que dice un pull request: «Built with:», «Review:» y las citas); `escenarios` fija `opus` y `verificador`, `sonnet` | P67 |
| The control's two gaps are named | La plantilla del `CLAUDE.md` y la del control | Las dos dicen que «red first» se comprueba solo mientras el pull request es borrador y que la línea «Review:» se comprueba solo por estar | P67 |

Hoy fallan las tres, y deben: la sección ignora «Administra», los textos nombran Opus 5.5, Sonnet 5.5 y Fable 5.2 y los subagentes fijan sus versiones, y las plantillas no nombran los dos huecos.

## P59 · Una página por nivel

Escenarios aprobados por Juanjo Jiménez-Alfaro el 2026-12-02 en la conversación («Sí, los ocho»), con dos respuestas suyas del mismo día: la sincronización cierra todo «hecho», con nota o sin ella, y un paso que habla de decidir no tiene botón «Hecho» (lleva «Decidir con Claude»; un «hecho» que llegue sobre él se dice una vez y se quita); y `barrido.py` sale en P59. Cuatro escenarios son esenciales y lo dicen en su título.

**Cómo están planteadas.** Ocho archivos, uno por escenario. Las páginas se prueban por las funciones puras del bloque entre `// >>> paginas` y `// <<< paginas` de `vista.html` (`destino`, `teToca`, `paginaInicio`, `paginaArea`, `paginaProyecto`, `indice`), que se saca como texto y se corre con node sobre un «D» escrito a mano en `P59_inicio_sin_pestanas.py` (que guarda lo común y los demás importan): tres áreas, `ventas--cuentas` con ocho pasos vencidos, uno que vence pronto y uno sin fecha (dos hablan de decidir: «Decidir…» y «Aprobar…»), un «Falta decidir» en su estatus, un vigente, un borrador y un reemplazado, cinco notas de taller contadas y una con título en `que_hay.piezas`; `ventas--precios` con `escribe: false`; y `operacion--soporte`. El HTML se lee por sus `<h3>` y por los atributos `data-area`, `data-toca`, `data-todo`, `data-marca`, `data-copia` y `data-docs`; los `data-marca` se miran solo en el HTML que devuelven esas funciones, nunca en `vista.html` como texto (la sección de desarrollo, fuera del bloque hasta P61, lleva `data-marca="tecnica"`). La sincronización se prueba corriendo `aplicar_cambios.py` sobre una copia de `pruebas/tablero/raiz` con la cuenta `ana@ejemplo.test`; la apertura, corriendo `abrir.py … ventas/cuentas --sin-fechas` sobre otra copia; y el generador, `generar_vista.py` sobre otra.

**Cómo se leyó lo que los escenarios dejan abierto.**
- Las secciones: cada encabezado es un `<h3>` que está una vez, en el orden del escenario; puede haber otros `<h3>` entre ellos. «Una sección trae X» es que X está entre su `<h3>` y el siguiente.
- «Una línea por área, desde su estatus»: un elemento `data-area` por área en «Cómo va cada área», y su texto contiene el `panorama.texto` del área (corto en la muestra).
- «Te toca»: cada paso vencido de un proyecto donde quien mira escribe está en `teToca(D)`, y el «Falta decidir» va como `decidir`; las siete filas que se ven son las siete primeras de `teToca(D)`, en ese orden (cada fila contiene los primeros 25 caracteres de su texto); el botón `data-todo` lleva el total; con `ver.todo` se ven todas y no hay botón. Un proyecto con `escribe: false` no da nada: ni en `teToca(D)` ni en la página.
- «Sin pestañas ni Consulta»: ni `role="tab"`/`role="tablist"` ni las palabras enteras «Consulta» y «Agenda» en ninguna página ni en el índice (palabra entera, para que «Agendar» no cuente).
- Las direcciones de antes: `pendientes`, `decisiones`, `entregables`, `ayuda` y `ayuda-<x>` van al inicio; `p-<id>-t-<pestaña>` (las siete pestañas) a su proyecto; `a-<slug>-t-<x>` a su área; un id que no existe o basura, al inicio, sin que `destino` lance.
- «Solo hecho y fecha»: en todas las páginas, `data-marca` solo vale `hecho` o `fecha`; en «Lo que sigue», un `data-marca="fecha"` por paso, un `data-marca="hecho"` por cada paso que no habla de decidir y un `data-copia` «Decidir con Claude» por cada uno que sí. «Habla de decidir»: decidir, decide, decida, decidan, elegir, definir, acordar o aprobar como palabra entera, sin mirar mayúsculas. Ninguna página trae `<textarea` ni las palabras enteras «Anotar», «Corregir», «Prioridad», «Aceptar», «Cuestionar», «Sugerencia» (palabra entera: «Prioridades» no cuenta).
- La sincronización: la fecha va en `aplicados` y queda escrita en `proyecto.md`; los dos «hecho» (con nota y sin ella) van en `hechos`, el de nota con su nota y su paso; ninguno en `fuera`; no hay claves `para_sesion` ni `propuestas`. Las clases que salen (`nota`, `corregir`, `prioridad`, `respuesta`, `propuesta` y una inventada) y un «hecho» sobre «Decidir el precio de la fase 2 de Cliente Uno.» van cada una una vez en `fuera`, en ninguna otra lista, y la raíz queda igual byte a byte.
- La apertura: no existe `session/cola.md`, `session/SKILL.md` no dice «cola.md» ni «board's queue», y la sección «=== RESPUESTA» de `abrir.py` no dice «cola», «list_artifacts» ni «db_query». Tampoco existe `board/barrido.py`.
- Lo que deja F13, en `vista.html` como texto: «aplica los permisos», «cerrar.md, paso 11», «Cuestionar» y «Cómo conectarte» tal cual; «director» como palabra entera (también «directora», «directores») y «premisa» en cualquier forma, sin mirar mayúsculas. Lo de fuera: ni `fonts.googleapis` ni `fonts.gstatic`, ni `<link href`, `<script src`, `<img src` o `url(` a `http`. La ayuda dentro: ni `data-help`, ni `class="hq"`, ni `renderAyuda`.
- **Añadido:** en «Lo que sigue», el paso «Revisar lo decidido con Soporte» no habla de decidir («decidido» no es una de las palabras) y lleva su «hecho»; en las direcciones, `p-` y `a-` vacíos van al inicio; en los documentos, el título y el archivo de la nota de taller de `que_hay.piezas` no salen en ninguno de los dos modos del selector, y la página del área no trae el borrador.

Hoy fallan las ocho, y deben: la página no tiene el bloque `paginas`, carga las fuentes de Google y trae la ayuda dentro y los textos de F13; el generador escribe `premisas` y `cuestionamientos`; la sincronización no tiene `hechos` ni `fuera` y aún da `para_sesion` y `propuestas`; `session/cola.md` y `board/barrido.py` existen y la apertura manda a leer la cola; `vista.html` pesa 471.589 bytes.

| Título que imprime | Situación | Tiene que pasar | La pone en verde |
|---|---|---|---|
| Home without tabs (esencial) | El «D» de muestra, sin `ver` y con `ver.todo` | «Cómo va cada área», «Te toca» y «Por dónde empezar», en ese orden; un `data-area` por área con su estatus; siete filas `data-toca` y un `data-todo` con el total; con `ver.todo`, todas y sin botón; nada de `ventas--precios`; sin pestañas, «Consulta» ni «Agenda» (tampoco en el índice) | P59 |
| Area and project pages without tabs (esencial) | La página de `ventas`, la de `ventas--cuentas` y las direcciones de antes y de ahora | Área: «Resumen», «Proyectos», «Lo decidido hace poco», «Documentos»; proyecto: «Estatus», «Lo que sigue», «Lo decidido», «Documentos», «Últimas sesiones», cada una con lo suyo; sin pestañas; cada dirección vieja cae en su nivel sin error | P59 |
| Documents in force first | La página de `ventas--cuentas` sin `ver`, con `vigentes` y con `borradores`, y la de `ventas` | Dos controles `data-docs`; el vigente por defecto, sin el borrador; el borrador con el selector; «5 notas de trabajo» y ningún título ni archivo de taller; el área lista el vigente de su proyecto | P59 |
| The board marks only done and a new date (esencial) | Todas las páginas de la muestra, y una cola con una fecha y dos «hecho» | Solo `data-marca` `hecho` y `fecha`; un «hecho» y una fecha por paso, salvo los de decidir, que llevan «Decidir con Claude»; ningún control para nota, corrección, prioridad, respuesta o sugerencia; la fecha escrita y en `aplicados`; los dos «hecho» en `hechos` | P59 |
| No queue at opening (esencial) | La skill session, la apertura de `ventas/cuentas` y una cola con las clases que salen y un «hecho» sobre un paso de decidir | Sin `session/cola.md` ni `board/barrido.py`; la skill y la RESPUESTA no mandan a la cola; cada marca una vez en `fuera`, ninguna aplicada, la raíz igual | P59 |
| Help on decisionbits.com | El índice y `vista.html` como texto | Un enlace a `https://decisionbits.com/docs/method`; ni «?» ni ayuda dentro; nada cargado de fuera | P59 |
| What F13 leaves out of the board | `vista.html` como texto y el generador sobre la raíz de muestra, que tiene `base/premisas.md` | Ninguno de los textos de F13; `meta/estado.json` sin `premisas` ni `cuestionamientos` | P59 |
| Size | `vista.html` y `generar_vista.py` | Cada uno por debajo de 262.144 bytes | P59 (si los dibujos de desarrollo dejan `vista.html` por encima, el pull request dice por cuánto y la cierra P61) |
| Fixes of F13's review: without the folder, nothing goes to the board's queue | `session/sin-carpeta.md` y `conventions/SKILL.md` como texto (`P59_sin_cola_sin_carpeta.py`, arreglo de la revisión de F13 aprobado por Juanjo el 2026-12-03) | Ninguno nombra la colección `cambios`, una nota `tipo: "nota"`, la cola ni `session/cola.md`; `sin-carpeta.md` dice que el texto se pega en la próxima sesión con la carpeta conectada | arreglos de F13 |
| Fixes of Juanjo's reading of F13: short lists | `P59_lectura_f13.py` (arreglos aprobados por Juanjo el 2026-12-03, «Sí y opción A») | `paginaProyecto` de `ventas--cuentas` con 12 tareas («Después:» arriba, «Ahora:» debajo), 8 decisiones (una con un «Por qué» de tres frases) y 9 documentos vigentes, y `paginaArea` de `ventas` con 9 proyectos; con y sin `ver` | 7 tareas, las de «Ahora» primero, «Ver las 12» y «12 tareas» en la cabecera; 5 decisiones, la más reciente primero, «Ver todas (8)», la primera frase del porqué a la vista y el resto tras un `<details>` «Ver más»; 7 documentos y «Ver los 9»; en el área, 7 proyectos con «Ver los 9», 5 decisiones con «Ver todas (8)» y 7 documentos; con `ver`, todo y sin botón; sin encabezados, la muestra corta igual | arreglos de la lectura de F13 |
| Fixes of Juanjo's reading of F13: fonts of the design system, served by the board | `P59_lectura_f13.py` | `vista.html` como texto, `skills/board/fuentes/` y `datos.py pagina` en una carpeta temporal | Un `@font-face` por archivo (Space Grotesk 700, Inter 400/500/600, JetBrains Mono 400/500) con ruta relativa `fuentes/…` y `font-display: swap`; `--display`, `--body` y `--mono` empiezan por esas familias; el aviso de la OFL junto a ellas; nada de fuera; `datos.py pagina` publica `fuentes-<versión>/<archivo>` idéntico al del plugin y su css apunta ahí | arreglos de la lectura de F13 |
| Fixes of Juanjo's reading of F13: the sidebar | `P59_lectura_f13.py` | `indice` con `ventas--cuentas` (sesión reciente), `ventas--precios` («En pausa»), `operacion--soporte` (última sesión hace más de 30 días) y un proyecto cerrado a la vista; `edadTablero` con tres horas; `syncBtn` y el CSS como texto | Cada proyecto con su punto `data-estado-proyecto` (en curso, en pausa, parado, cerrado) y la palabra en su `data-tip`; ningún área con número; «hoy», «1 d» y «15 d»; el icono `sync-ico` con la edad, sin la palabra «Sincronizar»; el lateral de 272px | arreglos de la lectura de F13 |
| Fixes of Juanjo's reading of F13: breadcrumb spacing and the body's width | `P59_lectura_f13.py` | El CSS de `vista.html` como texto | 20px o más bajo las migas; `main` y `footer` hasta 1180px; `.lead` y `.meta` hasta 36rem | arreglos de la lectura de F13 |

Queda para la verificación en el candidato instalado: que las páginas se lean bien de arriba abajo como en el prototipo aprobado; que el enlace «Ver las N» y el selector de documentos funcionen al pulsarlos; que una fecha elegida en el tablero se vea; y que el mensaje final de la sincronización nombre una vez las marcas quitadas (lo escribe el modelo siguiendo `board/cola.md`; las pruebas miran las listas del guion que lo alimentan).

## P60 · Carpeta

Escenarios aprobados por Juanjo Jiménez-Alfaro el 2026-12-02 en la conversación («Si»), junto con su sí a tomar la ruta de cada línea de permisos de su «de quién»: un cambio de un área copia «revisa los permisos de <área>», uno de la raíz copia «revisa los permisos». Cuatro escenarios son esenciales y lo dicen en su título.

**Cambio del 2026-12-03, aprobado por Juanjo Jiménez-Alfaro en la conversación (opción A).** El encargo pedía a `carpeta` un mapa `nombres` {cuenta: nombre} para que la página tradujera las firmas; eso metía correos en los datos de la página y rompía la garantía de `pruebas/sesion/probar_registro.py` («sin poner la cuenta en claro en los datos de la página»). Ahora el generador traduce las firmas y `carpeta` no lleva cuentas: cambian la comprobación de `nombres` y la del colaborador sin nombre (`P60_personas_y_acceso.py`), y entra la de las tres firmas de Ana (`P60_actividad_28_dias.py`). La muestra de la página reparte las sesiones entre `sesiones` y `sesiones_recientes` como el generador, y la página cuenta las dos. El escenario aprobado no cambia.

**Cómo están planteadas.** Seis archivos, uno por escenario. La página se prueba como en P59: por las funciones puras del bloque entre `// >>> paginas` y `// <<< paginas` de `vista.html` (`veCarpeta`, `indice`, `destino` y `paginaCarpeta`), corridas con node (con el arnés de `P59_inicio_sin_pestanas.py`, que se importa) sobre el «D» de P59 ampliado en `P60_solo_quien_administra.py`, que guarda lo común y los demás P60_* importan. El «D» de P60 añade `D.owner`, `D.meta.carpeta` (cuatro áreas: `ventas` y `operacion` abiertas, `personas` restringida que la cuenta lee, `legal` restringida que no lee, con `detalle: false`; sin cuentas), `D.meta.fuera` (dos avisos de «Quién es quién» con `personas: true` y dos del mantenimiento), `D.permisos` (tres cambios: de `ventas/`, de `operacion/` y de quien administra; dos cosas por comprobar; su `revisado`), los proyectos `ventas--margenes` (donde la cuenta no escribe), `ventas--viejo` (cerrado) y `legal--contratos` (restringido), las sesiones de la ventana repartidas como las deja el generador (las que ya van en `sesiones` no se repiten en `sesiones_recientes`), las `decisiones` y tres marcas del tablero (un «hecho» y dos «fecha»). Hoy es 2026-12-03. El HTML se lee por sus `<h3>` y por los atributos `data-go`, `data-acceso-area`, `data-aviso-persona`, `data-revisado`, `data-permiso`, `data-copia`, `data-comprobar`, `data-vencida`, `data-mas`, `data-aviso-mant`, `data-persona`, `data-dia` y `data-act-area`. El generador se prueba corriendo `generar_vista.py` sobre una copia de `pruebas/tablero/raiz` (sin cambiarla: no se añadió nada a la muestra) con `--cuenta ana@ejemplo.test`, que administra, y con `--cuenta beto@ejemplo.test`, que no.

**Cómo se leyó lo que los escenarios dejan abierto.**
- Quién ve «Carpeta»: `veCarpeta(D)` es verdadero solo con `D.owner` y `D.meta.carpeta`; se prueban los cuatro casos (dueño que administra; no dueño con `carpeta`; dueño sin `carpeta`; sin `owner` ni `carpeta`). El índice trae un botón `data-go="carpeta"` «Carpeta» solo en el primero; `destino("carpeta")` y `destino("#carpeta")` dan `{nivel: "carpeta"}` ahí y `{nivel: "inicio"}` en los otros, sin lanzar.
- «Sus datos no llevan Carpeta», para la otra cuenta: `meta/estado.json` sin la clave `carpeta`, y ningún JSON de la salida con una clave `carpeta` cuyo valor sea un objeto o una lista (las entradas de `fuera` llevan `carpeta` como nombre de una carpeta, que es otra cosa).
- Las secciones de la página: «Personas y acceso», «Permisos en Drive», «Por poner al día», «Por persona», «Por área», cada una un `<h3>`, una vez, en ese orden; «una sección trae X» es que X está entre su `<h3>` y el siguiente.
- Personas y acceso: un `<tr data-acceso-area>` por área de `D.meta.carpeta.areas`, en su orden, con quién responde, cada nombre de quién colabora, quién la lee y la palabra del acceso; la restringida sin leer dice «Restringida» y ninguno de sus textos sale en ninguna parte de la página. Los avisos de «Quién es quién», uno por entrada de `D.meta.fuera` con `personas`, en un `data-aviso-persona` con su texto, después de las filas y antes de «Permisos en Drive»; un aviso del mantenimiento no sale ahí.
- Del generador con la cuenta que administra: `carpeta.areas` son las seis áreas de la tabla de `guia.md` en su orden, cada una con `slug`, `nombre`, `responde`, `colabora` (lista), `lee`, `acceso` y `detalle` (verdadero o falso); `acceso` «Restringida» en `personas` y `legal` y «Abierta» en las otras cuatro, que llevan `detalle` verdadero; `ventas` responde «Ana Prueba» y su `colabora` tiene una sola entrada, que nombra a carla (su nombre o, como la muestra no le da nombre, algo que contiene «carla»). El `detalle` de `personas` y `legal` no se fija: la muestra no deja claro si Ana las lee («dirección»; «Ana Prueba y Beto Prueba»).
- Permisos en Drive: un solo `data-revisado` con la fecha `revisado`; un `data-permiso` por cambio, en orden, con su texto, su «de quién» y un botón «Arreglar con Claude» cuyo `data-copia` es «revisa los permisos de <área>» si el «de quién» empieza por «del área <área>/» (con «(responde …)» detrás o sin él) y «revisa los permisos» si no; un `data-comprobar` por cosa a comprobar, después de los cambios. Sin `meta/permisos`: ni `data-permiso` ni `data-revisado`, y un `data-copia` «revisa los permisos» en la sección; la frase que dice que no hay revisión no se fija. «Nunca lee Drive»: `vista.html` no dice `googleapis.com`, `drive.google` ni `gapi` (palabra entera) y el bloque `paginas` no llama a `fetch(`.
- Por poner al día: los pasos de todo proyecto activo y legible (también donde la cuenta no escribe), que no son encabezado ni están marcados hechos, con su fecha (la marca «fecha» cuenta) vencida hace más de 14 días; cinco `data-vencida`, del más viejo al más nuevo, y un `data-mas="<resto>"` que dice «y <resto> más»; con cuatro, los cuatro y sin `data-mas`. Uno vencido hace justo 14 días no sale. Los avisos del mantenimiento, uno por entrada de `D.meta.fuera` sin `personas`, en un `data-aviso-mant` que trae su `guia` o, si no tiene, el nombre de su carpeta, dentro de la sección y después de los pasos.
- La actividad: la ventana va de hoy menos 27 días a hoy, ambos dentro. Cuenta lo que hay en proyectos legibles; una sesión es una entrada de `sesiones` o de `sesiones_recientes` cuyo título no lleva «(tarea)», «(tablero)», «(migracion)» ni «(mantenimiento)». Por persona: un `data-persona` por persona con actividad, con `data-ses`, `data-dec`, `data-esc` (lo escrito en sus sesiones), `data-pub` (lo publicado en sus sesiones) y `data-dias` (días distintos con sesión); ninguna persona sale como cuenta: el generador traduce cada firma («Sesión de:», «Decidió:») a su nombre de «Quién es quién», y tres firmas de Ana en la muestra del generador («Ana», `ana@ejemplo.test` y «Ana Prueba») salen las tres como «Ana Prueba». Por área: un `data-act-area` por área legible (también la que no tuvo nada, en cero), con `data-ses`, `data-dec`, `data-pub` y `data-mov` (proyectos con alguna sesión o decisión en la ventana). Sin selector: ni `<select` ni `data-periodo` en la página.
- **La tira de días** (el encargo no fijaba cómo se reconoce): dentro de cada `data-persona`, exactamente 28 elementos `data-dia="<AAAA-MM-DD>"`, uno por día de la ventana, del más viejo a hoy. Qué celdas se marcan se ve en pantalla; el número de días con sesión lo da `data-dias`.
- **Añadido:** `carpeta` del generador no trae ninguna cuenta (quien colabora sin nombre sale «sin nombre en «Quién es quién»»); una persona cuya única sesión es de hace 28 días no sale en «Por persona» y su área cuenta cero sesiones; en «Por poner al día» tampoco salen un paso de un proyecto cerrado, uno de un proyecto restringido, uno que una marca «fecha» lleva al futuro, un encabezado con fecha ni uno sin fecha.

Hoy fallan cinco, y deben: el bloque `paginas` no define `veCarpeta` ni `paginaCarpeta`, el índice no trae «Carpeta», `destino("carpeta")` da el inicio y el generador no escribe `carpeta`. La de tamaño ya pasa (`vista.html` 111.976 bytes, `generar_vista.py` 138.319): guarda que P60 no los lleve por encima.

| Título que imprime | Archivo | Situación | Tiene que pasar | La pone en verde |
|---|---|---|---|---|
| Only whoever administers sees «Carpeta» (esencial) | `P60_solo_quien_administra.py` | Cuatro «D» (dueño o no, con `carpeta` o sin ella) y el generador con Ana y con Beto | Entrada «Carpeta», `veCarpeta` y `destino("carpeta")` solo para el dueño que administra; si no, ni entrada y `destino` al inicio sin error; `carpeta` en el `meta/estado` de Ana y ningún dato de `carpeta` en lo de Beto | P60 |
| Personas y acceso shows what is declared (esencial) | `P60_personas_y_acceso.py` | El «D» de P60 y el generador con Ana | Las cinco secciones en orden; una fila por área con lo suyo; la restringida sin leer, «Restringida» y nada más; los avisos de «Quién es quién» debajo; `carpeta.areas` del generador con las seis áreas de `guia.md` | P60 |
| Permisos en Drive shows the last check (esencial) | `P60_permisos_en_drive.py` | El «D» con `meta/permisos` y sin él; `vista.html` como texto | Fecha, una línea por cambio con su «de quién» y su «Arreglar con Claude» con la frase de su ruta, lo que hay que comprobar debajo; sin revisión, «revisa los permisos»; ninguna API de Drive ni `fetch` | P60 |
| Por poner al día | `P60_por_poner_al_dia.py` | Seis pasos vencidos hace más de 14 días entre otros que no cuentan; luego cuatro | Cinco, del más viejo, y «y 1 más»; con cuatro, los cuatro sin «más»; los avisos del mantenimiento debajo | P60 |
| Activity covers 28 days (esencial) | `P60_actividad_28_dias.py` | Sesiones y decisiones dentro, en el borde y fuera de la ventana, y algunas que no son sesiones | Las cuentas de cada persona y cada área; los nombres de «Quién es quién»; 28 días en la tira; nada de hace 28 días; sin selector | P60 |
| Size | `P60_tamano.py` | `vista.html` y `generar_vista.py` | Cada uno por debajo de 262.144 bytes | ya pasa |

Queda para la verificación en el candidato instalado: que la página se lea bien de arriba abajo; cómo se ven la tira de días y las barras; que «Arreglar con Claude» y «revisa los permisos» copien de verdad al pulsarlos; y que, en el artefacto real, quien abre un tablero sin ser su dueño no vea la entrada «Carpeta» (las pruebas lo miran por `D.owner`).

## P61 · Development on the board

Escenarios aprobados por Juanjo Jiménez-Alfaro el 2026-12-02 (fase F13 de 2.0.0), con una respuesta suya del mismo día: un diseño de antes de 2.0.0 sin «Alcance» o sin «Lo que está abierto» enseña lo que tiene, y una línea nombra las partes que le faltan; nada se enseña vacío. Tres escenarios son esenciales y lo dicen en su título.

**Cómo están planteadas.** Cinco archivos, uno por escenario; `P61_dibujos_como_paginas.py` lleva además el caso de la verificación de la candidata de F13. `P61_pagina_de_arriba_abajo.py` guarda lo común y los demás lo importan: la raíz de muestra `MUESTRA` de `P05_lectores.py` escrita en una carpeta temporal (con cambios y archivos añadidos), el generador del tablero corrido sobre ella como en `generar()` de P05, `dibujos.py` de la skill development corrido sobre ella (`python3 -I plugins/memoria/skills/development/dibujos.py <raíz> <área/proyecto>`, y con `--datos`), y el «D» de `P59_inicio_sin_pestanas.py` con un proyecto de desarrollo añadido aquí (`ventas--portal`, `desarrollo: true`, y `D.desarrollo = {ventas--portal: …}`). La página se prueba por `paginaProyecto(D, id, ver)` del bloque `// >>> paginas` … `// <<< paginas` de `vista.html`, corrida con node como en P59, y se lee por sus `<h3>` y por los atributos `data-proto`, `data-fase`, `data-fases-cerradas`, `data-pieza` y `data-estado`. Los datos de desarrollo se leen de `desarrollo/ventas--portal.json`, que escribe el generador. Las dos páginas de dibujo se leen por los datos que llevan dentro (`<script type="application/json" id="datos">`) y como texto; que el dibujo salga de esos datos solo se ve en un navegador.

**Cómo se leyó lo que los escenarios dejan abierto.**
- «Después de Últimas sesiones»: los tres `<h3>` «Qué es», «Prototipos» y «Fases y piezas» están una vez cada uno, después de los cinco de P59 y en ese orden.
- «Qué es» trae el objetivo, cada punto de «Alcance» como `<li>`, los pasos de «Cómo funciona», las reglas y los puntos de «Lo que está abierto». En los datos: `diseno.alcance`, `no_entra`, `como_funciona`, `reglas`, `abierto` y `faltan` (vacía, o sin nombrar lo que el diseño tiene).
- La respuesta de Juanjo: con la muestra tal cual (sin «Alcance» ni «Lo que está abierto»), `diseno.faltan` nombra las dos; en la página, «Qué es» sigue trayendo el objetivo, dice «Alcance» y «Lo que está abierto» una sola vez cada una (en la línea de lo que falta) y no tiene listas vacías.
- Los prototipos: uno por prototipo con `data-proto="<nombre>"`; el que tiene dirección es `<a href="…" target="_blank" rel="noopener">`. En los datos, `{"nombre", "url"}` o `{"nombre", "ruta"}`, desde las viñetas `- <dirección o ruta> · <qué muestra> · <fecha>` de «## Prototipos».
- «Fases y piezas», sobre datos escritos a mano (dos fases cerradas, una en curso con una pieza «unida» y otra «en curso», y una pendiente con una pieza sin estado): la fecha del último seguimiento entre el `<h3>` y la primera fase; un `data-fase` por fase sin cerrar, con «<n> de <m> entregadas»; las cerradas juntas en un solo `data-fases-cerradas="2"`, sin sus piezas; cada pieza con su `data-pieza` y su `data-estado` (vacío si no tiene). Qué estado cuenta como «entregada» no lo dicen los escenarios: para la fase en curso basta un número de 0 a 2; para la pendiente, sin estados, tiene que ser «0 de 1».
- Sin los datos de desarrollo aún (sin entrada en `D.desarrollo`, o sin `D.desarrollo`), la página sale sin error, con sus cinco secciones de P59 y sin fases ni piezas; qué dice la línea de carga no se mira.
- «Sin pestañas ni dibujo»: ni `<svg` ni `role="tab"`/`role="tablist"` en el HTML de `paginaProyecto`.
- `dibujos.py`: sale con 0, dice las rutas de `modelo-de-datos.html` y `arquitectura.html`, y las deja en `entregables/` junto a `arquitectura.md`; los datos del modelo nombran las cuatro entidades de la muestra, y los de la arquitectura, sus cuatro componentes y sus tres piezas de infraestructura. Después, el generador lista las dos en `prototipos` con su ruta desde la raíz, y las deja iguales byte a byte y con la misma fecha de modificación. Con `--datos` imprime un JSON con las claves `modelo-de-datos` y `arquitectura` y no escribe nada. Sin la sección «Desarrollo» (`ventas/campana`) o sin tablas técnicas, sale con 2 y no escribe nada.
- «Sin estado»: ni una clave `estado` en los datos de las páginas, ni las clases `s-hecha`, `s-en_curso`, `s-pendiente` en el archivo. «Nada de fuera»: ni `src="http`, `src="//`, `<link href="http`, `@import`, `url(http`, `fetch(`, `XMLHttpRequest` ni `import(`.
- «Sin enlace si no hay página»: la muestra con un `arquitectura.md` (cabecera y tablas técnicas) y sin las páginas: `prototipos` no trae «Modelo de datos» ni «Arquitectura» ni nada que acabe en esos `.html`, el generador no las escribe, y `paginaProyecto` sobre esos datos sale sin error, con su sección «Prototipos» y sin esos `data-proto` ni enlaces a esos archivos.
- «El código de dibujo sale»: en `vista.html` y `generar_vista.py` como texto, ni `>>> trazado`, `trazarDesarrollo`, `dev-svg`, `datos_disposicion`, `datos_por_grupos`, `el_sistema(`, `componentes_flujo` ni `infraestructura_contenedores`; en `vista.html`, como mucho dos `<svg` (los iconos del tipo de proyecto), cada uno cerrado en 400 caracteres y con solo `<path` dentro. Cada archivo por debajo de 262.144 bytes; la prueba imprime los dos tamaños para el pull request.
- **Añadido:** un prototipo con ruta además del de dirección; `dibujos.py` también con las tablas en `arquitectura.md` y no en el diseño; las dos páginas no dicen «unida» ni «en curso» aunque la columna «Pieza» de `arquitectura.md` apunte a piezas con esos estados en el seguimiento; y los datos que escribe el generador no llevan ninguna clave de dibujo (`entidades`, `conceptos`, `componentes`, `infraestructura`, `grupos`, `datos_disposicion`, `componentes_flujo`, `infraestructura_contenedores`, `sistema`) en ningún nivel, que va con el escenario 5.

Hoy fallan las cinco, y deben: no existe `dibujos.py`; el generador no escribe `alcance`, `abierto`, `faltan` ni `prototipos` y sí los datos de dibujo; `paginaProyecto` no trae «Qué es», «Prototipos» ni «Fases y piezas»; y `vista.html` aún trae el bloque `trazado` y su código de dibujo, y `generar_vista.py`, `datos_por_grupos` y `el_sistema(`. Los tamaños ya están por debajo: 111.976 y 138.319 bytes.

**Lo que tiene que retirar quien construya.** Que los datos de desarrollo dejen de llevar `entidades`, `conceptos`, `componentes` e `infraestructura` y que el bloque `trazado` salga de `vista.html` choca con pruebas de piezas activas que los miran (P05, y las de los dibujos que importan el bloque `trazado`, como P19–P21): se retiran o se mueven con el código, como dice la regla 1 de `CLAUDE.md`, en el mismo commit.

| Título que imprime | Situación | Tiene que pasar | La pone en verde |
|---|---|---|---|
| The page reads top to bottom (esencial) | El generador sobre la muestra con «Alcance», «Lo que está abierto» y «Prototipos», y sobre la muestra tal cual; `paginaProyecto` de `ventas--portal` con datos a mano, de un diseño de antes, sin datos aún, y la de `ventas--cuentas` | Los datos de «Qué es», los prototipos y el plan con el último seguimiento; `faltan` nombra lo que falta; las tres secciones después de «Últimas sesiones» con lo suyo; el prototipo con dirección es un enlace que abre fuera; las fases cerradas juntas; sin `<svg` ni pestañas; un diseño de antes nombra lo que le falta una vez y nada vacío; sin datos, sin error; un proyecto sin «Desarrollo», nada de esto | P61 |
| Data model and architecture as pages (esencial) | `dibujos.py` sobre `ventas/portal` (tablas en el diseño y en `arquitectura.md`), con `--datos`, sobre `ventas/campana` y sin tablas técnicas; el generador después | Las dos páginas junto a `arquitectura.md` con sus datos; el generador las lista en `prototipos` y no las toca; `--datos` imprime sin escribir; los casos de error salen con 2 sin escribir | P61 |
| No state on the drawings | `dibujos.py` con las tablas en `arquitectura.md` y su columna «Pieza» | Sin clave `estado`, sin «unida» ni «en curso», sin clases `s-*` de estado y sin nada cargado de fuera | P61 |
| No link if no page | La muestra con `arquitectura.md` y sin las páginas; `paginaProyecto` con esos datos | Ni «Modelo de datos» ni «Arquitectura» en `prototipos` ni en la página, y sin error | P61 |
| The drawing code leaves the board (esencial) | `vista.html` y `generar_vista.py` como texto, y el generador sobre la muestra | Ninguno de los nombres del código de dibujo; como mucho los dos `<svg` de los iconos; cada archivo por debajo de 262.144 bytes, con sus tamaños impresos; los datos sin claves de dibujo | P61 |
| Verification of F13's candidate: an archived project's pages go beside its architecture | `P61_dibujos_como_paginas.py`: `ventas/portal` movido a `ventas/_ARCHIVO/portal`; `dibujos.py` sobre `ventas/portal` | Sale con 0; las dos páginas en `ventas/_ARCHIVO/portal/entregables/`; ninguna carpeta `ventas/portal/` nueva | P61 |
| Fixes of Juanjo's reading of F13: the development page shows its design | `P61_lectura_f13.py` (arreglos aprobados por Juanjo el 2026-12-03, «Sí y opción A») | El generador sobre la muestra con el diseño en inglés («Objective», «Scope» con «Out of scope:», «How it works», «Rules», «Open»); `paginaProyecto` de `ventas--portal` con los datos a mano, con plan y sin él | El objetivo, el alcance, lo que no entra, cómo funciona, las reglas y lo abierto leídos igual que en español, y `faltan` vacía; «Qué es» sin «El diseño no tiene»; `data-doc-dev` «diseno» y «plan» con su ruta en la carpeta, y sin plan solo el diseño | arreglos de la lectura de F13 |
| Fixes of Juanjo's reading of F13: pieces link to their pull requests | `P61_lectura_f13.py` | El seguimiento de la muestra con una columna «Pull request» («#12» y «otra/cosa#14») y sin ella; `paginaProyecto` con P03 con `pr` y P04 sin él | `pr` de P01 con el repositorio de la sección y de P02 con el suyo, ninguno en P03 ni sin la columna; el chip de P03 es un `<a>` a su pull request que abre fuera, con su tooltip; el de P04 no | arreglos de la lectura de F13 |

Queda para la verificación en el candidato instalado: que la página de un proyecto de desarrollo se lea bien de arriba abajo; que los dibujos de las dos páginas se vean bien y sigan legibles (la geometría ya la prueban las pruebas del bloque `trazado`, que se mueven con él a la página nueva, no estas); que pulsar un prototipo en el tablero dentro de Claude lo abra; y el modo oscuro.

**Cambiadas en 2.0.0 por P61 (decisionbits-product/plugin#2026-12-01-6, method#2026-12-02-19).** El modelo de datos y la arquitectura dejan el tablero y son dos páginas que escribe `dibujos.py` de la skill development, sin el estado de ninguna pieza. Qué garantía va adónde:
- Los datos de los dibujos (P05 escenarios 1 y 3, P10, P11, P16 a P18, P27, P28): `pestana()` de `P05_lectores.py` junta a lo del tablero los datos de las dos páginas (`dibujos.py --datos`), en la misma forma de antes; las pruebas no cambian.
- El trazado (P19 a P21, P27, P28): se lee en `skills/development/dibujo.html` en lugar de `vista.html` (`DIBUJO` en `P21_lineas_que_se_siguen.py`); el título «Arquitectura técnica» (P28) y el botón «Todas las relaciones» (P27), también ahí.
- La ventana del detalle (P15, escenarios 1 a 3): se busca en `dibujo.html`, para las cajas; en el tablero una pieza ya no abre ventana. El icono (escenario 4) sigue en `vista.html`.
- P26, escenarios 3 a 5: la página ya no tiene columnas, marca «técnica», «decisión pendiente» ni «Cierre de fase»; se estrechan a los datos (`para_antes`, `tecnica`, `horas_cierre`), que siguen leyéndose.
- P36, escenario 1: el tablero ya no abre la ventana de una pieza con sus escenarios; se estrecha a `read_plan`. El esencial sigue en el plan y en este RESUMEN, donde lo busca la verificación.
- **Retiradas:** `P34_lo_construido_en_los_dibujos.py` (P34 sale de las activas) y `P47_base_entregada.py`: comprobaban el estado de cada caja, que la decisión quita de los dibujos; ninguna garantía se queda sin sitio salvo esa, que P61 sustituye por su escenario 3 (sin estado en los dibujos). P47 sigue activa con sus otros dos archivos.

## P68 · Lo cerrado fuera de la vista

Escenarios aprobados por Juanjo Jiménez-Alfaro el 2 de diciembre de 2026, sin cambiar una palabra. Ese mismo día, en la sesión que encargó estas pruebas, decidió tres añadidos, que van en las pruebas como casos «Added:»: (a) el primer movimiento a `_ARCHIVO` sube la «Versión mínima del plugin» de la raíz; (b) archivar sin terminar lleva su propia marca de Estatus, «Proyecto archivado sin terminar el AAAA-MM-DD.»; (c) un movimiento cuyo destino ya existe se rechaza. Cuatro escenarios son esenciales y lo dicen al final de su título, que es donde lo busca el lector del plan (P36).

**Cómo están planteadas.** Siete archivos, uno por escenario, cada uno con `flujo.principal("P68", …)`. Cada caso escribe en una carpeta temporal una raíz pequeña como las de P57 y P66: `guia.md` titulada «Prueba · esta carpeta», con las áreas `ventas` (Ana Pérez) y `compras` (Pedro Gil), y `eventos` (Ana Pérez) donde el escenario la necesita; «Quién es quién» con Ana Pérez, Pedro Gil y Rosa Díaz (`@prueba.mx`); `metodo.md`; cada área con su `area.md` y su bloque «Proyectos»; cada proyecto con `proyecto.md` (Estatus, Objetivo, Siguientes pasos, Quién participa), `decisiones.md`, `sesiones.md`, `entregables/`, `taller/` y `fuentes/`. Los scripts del plugin corren como subprocesos, con `python3 -I` (`verificar.sh` con `bash`), desde la raíz del repositorio. La fecha de los cierres es la de hoy en America/Mexico_City, como la calcula `cerrar.py`, que se llama con `--cuenta`, `--cualquier-fecha` y `--sin-rotar`, como en P57. «No se escribió ni se movió nada» es que la raíz entera (cada archivo con su contenido y cada carpeta) queda igual.

**Cómo se leyó lo que los escenarios dejan abierto.**
- **La tabla de áreas lleva la columna «Acceso» con «abierta»**, la forma de hoy, y no la «Quién lee: todos» de P57: con aquella, `permisos.py` toma todas las áreas por restringidas y `verificar.sh` la cuenta como estructura de la 1.21. `guia.md` dice «Contexto común: Ana Pérez», así que el mantenimiento de Ana mira la raíz entera y ve `compras/licitacion`.
- **Qué es «cerrado».** Un Estatus que empieza por «AAAA-MM-DD · **Proyecto terminado el AAAA-MM-DD.**» o (añadido b) «**Proyecto archivado sin terminar el AAAA-MM-DD.**». Reabrir es un cierre con un Estatus que no empieza por ninguna de las dos marcas («**Se retoma el proyecto.**»), sobre la ruta lógica `ventas/campana`.
- **El proyecto conserva su `area/proyecto`.** `abrir.py ventas/campana` (y `ventas/feria`, `eventos/feria2025`) encuentra el proyecto archivado e imprime su encabezado con la ruta lógica, `=== PROYECTO ventas/campana/proyecto.md`, sin `_ARCHIVO`; los identificadores de las decisiones no cambian porque los encabezados «## fecha · título» de `decisiones.md` quedan iguales.
- **`movidos`.** El JSON de `cerrar.py` trae `"movidos": [{"de": …, "a": …}]`, con rutas relativas a la raíz, para que la sesión repita el movimiento en la computadora.
- **La versión mínima (añadido a).** Es el mínimo de 2.0.0 y la constante `ESTE_PLUGIN` de `cerrar.py`, leída de su fuente (hoy 1.32.5, así que hoy la prueba espera 1.32.5; con `release.sh` a 2.0.0 esperará 2.0.0). Se mira la versión con que empieza el primer párrafo de «## Versión mínima del plugin», en una raíz sin la sección y en otra con 1.26.0. Se prueba con `cerrar.py`, como dice el encargo; que el primer movimiento del mantenimiento la suba también no se prueba aquí.
- **«Una cita a `entregables/x.md` se resuelve allí».** Hoy ningún lector comprueba `basado_en`: `verificar.sh` no da ningún hallazgo con `viejo.md` esté donde esté. La prueba exige que `verificar.sh` no dé la cita por perdida o rota tras el movimiento, y que la apertura de `ventas/campana` no diga en sus AVISOS que falta `viejo.md`; que se pueda seguir la cita hasta el archivado queda para la verificación.
- **«El tablero no lo cuenta como vigente»**: en `proyectos/ventas--campana.json` ningún entregable `viejo` tiene `"estado": "vigente"` y `entregables_vigentes` es 1.
- **Los lectores (escenario 3).** La copia: con el listado de `ventas/` apuntado por `espejo.py listado`, las rondas de `espejo.py rutas <copia> ventas/feria` (lo que existe se copia de la raíz; lo que no, se apunta con `espejo.py falta`) piden algo de `ventas/_ARCHIVO/feria/` y nada de `ventas/feria/`. `ask`: su `SKILL.md` nombra `_ARCHIVO`. Los permisos: `permisos.py --plan` lista `- proyecto ventas/feria/` (el proyecto lleva «Colabora: Rosa Díaz», que es lo que hoy hace que `--plan` lo liste) y `- restringido ventas/feria/restringido/`, y ninguna línea nombra `_ARCHIVO`. El tablero: `proyectos/ventas--feria.json` con `"cerrado": true` y sin `"motivo": "sin-carpeta"`, y `areas/eventos.json` sin `"motivo": "sin-carpeta"`. «Dice que falta» es una línea con «no existe», «no se encuentra», «no se pudo leer», «sin carpeta», «no está» o «no hay carpeta» que nombra lo archivado.
- **El proyecto parado (escenario 5).** Parado es: su última sesión fue hace 60 días, tiene dos pasos abiertos y su Estatus no dice «en pausa»; el umbral de días lo pone la pieza (la prueba usa 60). La oferta es una sola línea del bloque AVISOS de `abrir.py` que contiene «retomar», «pausa», «fecha de revisión», «archivar sin terminar» y «Ana Pérez», la responsable. «Solo con la decisión de su responsable»: el cierre con la marca de archivar sin terminar se rechaza sin «decisiones», y también desde la cuenta de Rosa Díaz, que colabora en el proyecto, aunque traiga la decisión; con la de Ana y la decisión «Se archiva portal sin terminar» (que dice qué paso se deja y cuál pasa a `compras/proveedores`) se mueve a `ventas/_ARCHIVO/portal/` y la decisión queda en su `decisiones.md`.
- **El mantenimiento (escenarios 4, 6 y 7).** `mantenimiento.py <raíz> --cuenta ana@prueba.mx --hoy <hoy>` imprime el bloque `=== A_LA_VISTA` con una línea por cosa: su ruta y su destino; la de `compras/licitacion` nombra a Pedro Gil. Cada `--mover <ruta>` es el sí de quien la pide; cada movimiento imprime una línea «MOVIDO <de> -> <a>» y cada rechazo una «RECHAZADO <ruta> …». Con dos `--mover` que se pueden, sale con 0. Las llamadas no llevan `--plugin`: mover no depende de él. Mover un proyecto abierto se rechaza y no mueve nada.
- **El acceso (escenario 7).** En la computadora, mover es renombrar la misma carpeta: el inodo de `ventas/feria` y de `ventas/feria/restringido` (con el mantenimiento) y de `ventas/campana` y su `restringido/` (con el cierre) es el mismo en el sitio nuevo; y `permisos.py --plan` sigue pidiendo mirar `restringido ventas/feria/restringido/` después.
- **Más allá de los escenarios (mío, no de Juanjo):** en `P68_area_archivada.py`, el caso «Beyond the scenario: verificar.sh does not take _ARCHIVO for an area»: `verificar.sh` no da `_ARCHIVO` como un área sin `area.md`, una carpeta que no es un proyecto ni un nombre de carpeta mal puesto. Es la lectura del escenario 3 («ningún lector da lo archivado por perdido») para el lector que comprueba la estructura. Si Juanjo no lo quiere, se quita sin tocar lo demás.

Hoy fallan los siete, y deben: `cerrar.py` no mueve nada ni trae `movidos`, no rechaza un destino ocupado ni archivar sin terminar sin la decisión de su responsable; `abrir.py`, `espejo.py rutas`, `permisos.py --plan` y el tablero no encuentran lo que está en `_ARCHIVO`; `verificar.sh` da el área archivada por sin carpeta; `mantenimiento.py` no tiene `A_LA_VISTA` ni entiende `--mover`; la apertura no ofrece las tres salidas; `ask/SKILL.md` no nombra `_ARCHIVO`.

| Título que imprime | Archivo | Situación | Tiene que pasar | La pone en verde |
|---|---|---|---|---|
| Closing a project moves it (esencial) | `P68_cerrar_mueve.py` | Ana cierra `ventas/campana` con «Proyecto terminado el <hoy>.», la abre y la reabre | Sale con 0; queda en `ventas/_ARCHIVO/campana/` con el Estatus nuevo; `movidos` lo dice; los encabezados de `decisiones.md` iguales; `abrir.py ventas/campana` sale con 0, imprime `=== PROYECTO ventas/campana/proyecto.md` y no dice que no está; reabrir lo devuelve a `ventas/campana` con su `movidos` | P68 |
| Added: the first move into _ARCHIVO raises the root's «Versión mínima del plugin» | `P68_cerrar_mueve.py` | El mismo cierre en una raíz sin la sección y en otra con 1.26.0 | `guia.md` dice el mínimo de 2.0.0 y `ESTE_PLUGIN` | P68 |
| Added: a move whose destination already exists is refused | `P68_cerrar_mueve.py` | `ventas/_ARCHIVO/campana/` ya existe | No sale con 0, trae «error», la raíz igual | P68 |
| Replacing a deliverable moves it (esencial) | `P68_reemplazar_mueve.py` | Un cierre pasa `viejo.md` a `reemplazado`; `nuevo.md` lo cita en `basado_en` | Sale con 0; `entregables/_ARCHIVO/viejo.md` con `estado: reemplazado` y `viejo.md` fuera de la vista; `movidos` lo dice; `verificar.sh` no da la cita por perdida; el tablero no lo cuenta vigente (`entregables_vigentes` 1) | P68 |
| Added: a move whose destination already exists is refused | `P68_reemplazar_mueve.py` | `entregables/_ARCHIVO/viejo.md` ya existe | No sale con 0, trae «error», la raíz igual | P68 |
| Every reader finds what is archived (esencial) | `P68_lectores.py` | Una raíz con `ventas/_ARCHIVO/feria/`, `entregables/_ARCHIVO/viejo.md` y `_ARCHIVO/eventos/` | La apertura abre `ventas/feria` y no da por perdido `viejo.md`; la copia pide `ventas/_ARCHIVO/feria/…`; `ask` nombra `_ARCHIVO`; `--plan` lista `ventas/feria` y su `restringido/` sin nombrar `_ARCHIVO`; el tablero da feria `cerrado` y escribe `areas/eventos.json`; nadie dice que falte | P68 |
| An archived area | `P68_area_archivada.py` | `eventos` archivada en `_ARCHIVO/eventos/`; en otra raíz, aún en la raíz, y `--mover eventos` | `verificar.sh` no dice que no tenga carpeta; `abrir.py eventos/feria2025` la abre; el mantenimiento la mueve con «MOVIDO eventos -> _ARCHIVO/eventos» y `guia.md` guarda su fila | P68 |
| Beyond the scenario: verificar.sh does not take _ARCHIVO for an area | `P68_area_archivada.py` | La raíz con `_ARCHIVO/eventos/` | Ningún hallazgo da `_ARCHIVO` como área, carpeta que no es proyecto o nombre mal puesto | P68 |
| A dormant project | `P68_proyecto_parado.py` | `ventas/portal` sin sesión hace 60 días, con dos pasos; `ventas/pausado` «en pausa» | Una línea de AVISOS con las tres salidas y Ana Pérez; ninguna para el pausado; archivar sin terminar se rechaza sin decisión y desde la cuenta de Rosa; con la decisión de Ana se mueve a `ventas/_ARCHIVO/portal/` | P68 |
| Added: archiving without finishing uses its own Estatus marker «Proyecto archivado sin terminar el AAAA-MM-DD.» | `P68_proyecto_parado.py` | Ana archiva `ventas/portal` con esa marca y su decisión | Se toma como cierre: se mueve, `movidos` lo dice y el Estatus guarda la marca | P68 |
| Moving what exists (esencial) | `P68_mantenimiento_mueve.py` | `ventas/feria` cerrado, `viejo.md` reemplazado, `eventos/` archivada y `compras/licitacion` cerrado, todos a la vista; la cuenta de Ana | `A_LA_VISTA` los lista con su destino y `compras/licitacion` con Pedro Gil; sin `--mover` nada cambia; con `--mover` se mueven los dos pedidos («MOVIDO …») y nada más; `compras/licitacion` y `ventas/campana` (abierto) dan «RECHAZADO» y no se mueven | P68 |
| Access is kept | `P68_acceso.py` | `--mover ventas/feria` y el cierre de `ventas/campana`, los dos con `restringido/` | Mismos inodos en el sitio nuevo; `--plan` sigue listando `restringido ventas/feria/restringido/` | P68 |
| Fixes of F13's review: a move on the computer never nests a folder or overwrites a file | `P68_copia_y_computadora.py` | `cerrar.py --sin-fechas` sobre una copia: el reemplazo de `viejo.md` con `entregables/_ARCHIVO/viejo.md` en el `--listado` y no en la copia; el cierre de `ventas/campana` con `ventas/_ARCHIVO/campana` en el listado sin recursive de `ventas/_ARCHIVO` apuntado por `espejo.py listado`; y un reemplazo sin destino ocupado | Los dos primeros no salen con 0, traen «error» (el primero nombra el destino), no traen «mover» y la copia queda igual; la receta del tercero y «Out of view, after returning» de `cerrar.md` dicen `test -e` y `mv -n`, y ningún `mv` suelto; `cerrar.md` dice que con el conector no se mueve si `_ARCHIVO` ya tiene un elemento con ese nombre | arreglos de F13 |
| Fixes of F13's review: over the copy, the opening finds what is archived (esencial) | `P68_copia_y_computadora.py` | La raíz de `P68_lectores.py` con una decisión de `ventas/_ARCHIVO/feria` del 2026-11-26 que «Afecta a: ventas/campana»; la copia por rondas de `espejo.py rutas … ventas/campana`, con el listado del proyecto y sin listar `ventas/` antes; y otra copia con solo `guia.md`, `metodo.md` y los `area.md` de `ventas` y `compras`, con `eventos/area.md` apuntado como «falta» | Las rondas piden `ventas/_ARCHIVO/feria/decisiones.md` y `_ARCHIVO/eventos/area.md` cuando su sitio falta; AVISOS de `abrir.py` dice «Le afecta una decisión de ventas/feria»; `abrir.py --minima` da `eventos` por archivada, nunca «aún no se creó», «no está sincronizada» ni «no se pudo leer» | arreglos de F13 |
| Fix 10 of F13's review: over the copy, a project's destination is checked before planning | `P68_revision_154.py` | `cerrar.py --sin-fechas` cierra `ventas/campana` sobre una copia con su estado y el listado del proyecto apuntado: sin listado de `ventas/_ARCHIVO`; con el listado sin recursive de `ventas/_ARCHIVO` con `campana`; con ese listado sin `campana`; y con el listado sin recursive de `ventas` sin `_ARCHIVO` | El primero no sale con 0, su «error» nombra `ventas/_ARCHIVO` y la copia queda igual; el segundo se rechaza nombrando `ventas/_ARCHIVO/campana`, sin escribir; el tercero y el cuarto planean el traslado en «mover»; `cerrar.md` dice que se lista sin recursive `<area>/_ARCHIVO` antes de cerrar o reabrir | arreglo 10 de F13 |
| Fix 10 of F13's review: a truly missing archived area keeps the old wording | `P68_revision_154.py` | `abrir.py --minima` en un disco de verdad con `eventos` archivada en `guia.md`: sin su carpeta en ninguna parte, y con `_ARCHIVO/eventos/` vacía | Sin carpeta, ninguna línea de `eventos` dice «fuera de la vista»; con `_ARCHIVO/eventos/`, sale como archivada | arreglo 10 de F13 |
| Fix 10 of F13's review: one round less for an archived area's projects | `P68_revision_154.py` | La copia por rondas de `ventas/campana` sobre la raíz de `P68_lectores.py`, con `eventos` archivada; y `session/SKILL.md` | Las rondas nunca piden `eventos/_ARCHIVO/…` y sí `_ARCHIVO/eventos/feria2025/…`; `session/SKILL.md` no da un número de rondas | arreglo 10 de F13 |
| Fix 11 of F13's review: a reopening moves back whatever the account | `P68_revision_155.py` | `ventas/_ARCHIVO/campana` terminado, cuyo responsable es Rosa Díaz (colabora en `ventas`); un cierre con «En marcha» desde la cuenta de Ana (responde por el área) y, en otra raíz, desde la de Rosa | Las dos salen con 0, el proyecto queda en `ventas/campana` y no en `_ARCHIVO`, sin «sin_mover»; lo que la respuesta dice de `campana` y la vista dice que vuelve a la vista, nunca «queda a la vista», «el mantenimiento se lo propone» ni «fuera de la vista» | arreglo 11 de F13 |
| Review of #158: a reopening without an account or from outside the project does not move it | `P68_revision_155.py` | La misma raíz; un cierre con «En marcha» sin `--cuenta` y, en otra raíz, desde `fuera@ejemplo.com`, que no escribe en el proyecto | Sin cuenta: sale con 0, el proyecto sigue en `ventas/_ARCHIVO/campana` y el traslado va a «sin_mover». Desde fuera: no sale con 0 y nada cambia en la raíz. Además, el rastro del mantenimiento junto a una carpeta suelta no sale con 0 y no escribe nada, y una pausa con «p. ej.» o con «Se revisa el …» en la frase siguiente calla el aviso | revisión de #158 |
| Fix 11 of F13's review: the close refuses beside a stray folder | `P68_revision_155.py` | `ventas/_ARCHIVO/campana` terminado y una carpeta suelta `ventas/campana/` con un `sesiones.md`; Ana cierra una sesión de `ventas/campana` | No sale con 0; el error nombra `ventas/campana` y `ventas/_ARCHIVO/campana` y a Ana Pérez, que lo resuelve; la raíz queda igual | arreglo 11 de F13 |
| Fix 11 of F13's review: the pause's review date | `P68_revision_155.py` | Tres proyectos sin sesión hace 60 días y con dos pasos: «En pausa desde el <hace 60>; se revisa el 2099-01-15», «En pausa del <hace 60> al 2099-01-15» y «En pausa desde el <hace 60>; se revisa el <hace 5>» | Los dos primeros sin aviso de proyecto parado; el tercero con el aviso, que da la fecha de hace 5 días | arreglo 11 de F13 |
| Fix 11 of F13's review: the maintenance proposes the new form of an archived area's row | `P68_revision_155.py` | La fila de `eventos` dice «Archivada: 2026-10-01. …»; la de `ferias`, nada, y su `area.md` «Área archivada el 2026-11-01» | `mantenimiento.py` sin `--mover` da una línea por área que nombra `guia.md`, «Archivada el <fecha>» y a Ana Pérez, que responde por el contexto; ninguna para `ventas`; la raíz queda igual | arreglo 11 de F13 |
| Fix 12 of F13's review: an archived area's closed projects can still be in <area>/_ARCHIVO | `P68_revision_154.py` | La raíz de `P68_lectores.py` con `eventos` archivada en `guia.md` pero aún en su sitio, y `feria2025` cerrado en `eventos/_ARCHIVO/` con una decisión del 2026-11-26 que afecta a `ventas/campana`; la copia por rondas de `ventas/campana` y `abrir.py` sobre ella | Las rondas piden `eventos/_ARCHIVO/feria2025/decisiones.md`, después de los sitios de `_ARCHIVO/eventos/`; AVISOS dice «Le afecta una decisión de eventos/feria2025» | arreglo 12 de F13 |
| Fix 12 of F13's review: a collaborator who would move nothing is not refused | `P68_revision_154.py` | Rosa Díaz colabora en `ventas` y no responde por `campana`; cierra `ventas/campana` con «Proyecto terminado el <hoy>.» sobre una copia con su estado, sin listado de `ventas/_ARCHIVO` | Sale con 0 y sin «error»; «sin_mover» trae `ventas/campana`; nada en «mover»; `proyecto.md` lleva el Estatus que cierra | arreglo 12 de F13 |
| Fix 12 of F13's review: a reopening's destination is checked, and cerrar.md names its parent folder | `P68_revision_154.py` | `ventas/_ARCHIVO/campana` terminado, con su listado apuntado; Ana lo reabre con «En marcha» sobre la copia: sin listado de `ventas`, y con el listado sin recursive de `ventas` sin `campana`; y `cerrar.md` | El primero no sale con 0, su «error» nombra `ventas` y la copia queda igual; el segundo planea traerlo a `ventas/campana` en «mover»; `cerrar.md` dice «the destination's parent folder» | arreglo 12 de F13 |

Queda para la verificación en el candidato instalado, en una raíz de prueba de TuOpinas en Google Drive:
- Que una carpeta con acceso limitado movida en Drive (con la consola de la computadora o con el conector de Drive) sigue con su acceso limitado y fuera del alcance de la cuenta del servidor: se mira en Drive, antes y después, quién tiene acceso a `restringido/`.
- Que la sesión repite en la computadora cada movimiento que el cierre devuelve en `movidos`, y que después la carpeta queda como en el contenedor.
- Cómo enseña la página del tablero un proyecto y un área archivados.
- El orden de `_ARCHIVO` en Finder, el Explorador de Windows y Drive. SharePoint no se comprueba: el hueco lo aceptó Juanjo Jiménez-Alfaro el 2 de diciembre de 2026.
- Que una cita a un entregable archivado se puede seguir hasta él (hoy ningún script comprueba `basado_en`).

## P78 · El contador de uso

Escenarios del encargo de construcción de F14 (`taller/encargo-construccion-F14-P78.md`), aprobados por Juanjo Jiménez-Alfaro el 3 de diciembre, y de la decisión decisionbits-product/plugin#2026-12-03-4: cada apertura descarga, una vez por conversación, dos archivos de una release pública de `decisionbits/plugins` (etiqueta `uso`), y GitHub cuenta las descargas. No se manda nada más.

**Cómo están planteadas.** `P78_contador_de_uso.py` arma una raíz pequeña titulada «Prueba · esta carpeta» que es a la vez la copia (con `espejo.py instantanea`), levanta en su propio proceso un servidor HTTP que hace de GitHub y apunta cada petición con sus cabeceras crudas, y corre `abrir.py --minima` y `abrir.py <proyecto>` con `--sin-fechas`. `abrir.py` llega al servidor por `DECISIONBITS_USO_URL`, que solo leen las pruebas. Cada raíz tiene su propia carpeta temporal (`TMPDIR`), donde va el marcador de una vez por conversación. La superficie se fija en el entorno: `CLAUDE_CODE_REMOTE_ENVIRONMENT_TYPE=cloud_default` (nube), `PATH` que empieza por `/opt/cowork/` (escritorio) o ninguna de las dos (desconocida).

**Cómo se leyó lo que los escenarios dejan abierto.**
- El cubo es el sha256 del título en UTF-8, leído como entero, módulo 512, en tres cifras (`r-052.txt`); el título es la primera línea «# » de `guia.md`, sin el «# ».
- La versión es la `ESTE_PLUGIN` de `abrir.py`, la que sube `release.sh`.
- «Lo mismo que sin servidor»: la misma apertura sobre una raíz gemela, con la URL en un puerto cerrado, comparada sin la hora de «ahora:» ni la ruta temporal de la raíz. En S3 la referencia es la gemela con el contador apagado (`DECISIONBITS_USO_URL=no`), y «como mucho 3 segundos más» se mide sumando la mínima y la completa, con medio segundo de holgura para el arranque del proceso.
- «Un servidor que no contesta»: acepta la conexión y no responde nunca.
- «Sin cabeceras aparte de las de urllib»: solo `Host`, `User-Agent` (`Python-urllib/…`), `Accept-Encoding` y `Connection`; ni la línea de la petición ni las cabeceras llevan el título, la cuenta, el nombre de la carpeta o su ruta.
- «La apertura no dice nada de ello» (S4): ninguna línea de la mínima ni de la completa dice «contador», «usage» o «telemetr…».
- S5 cierra con `cerrar.py` una entrada cuya «Sesión de:» es «Ana Pérez con Decisionbits Local 2.0.0», y mira la última «Sesión de:» de `sesiones.md`: acaba en la palabra de la superficie, una sola vez.
- S6: `abrir.py` y el módulo de `context_core` que lleve «uso» en su nombre se leen con la gramática de Python 3.9 e importan solo la biblioteca estándar, `context_core` y `espejo` (del propio plugin, que `abrir.py` ya importaba); con un `python3.9` en la máquina, además se corre `abrir.py --minima` con él y cuenta dos peticiones. Necesita Python 3.10 o más para correr la prueba (`sys.stdlib_module_names`).

Al escribirse pasa «Una raíz que dice no» (todavía no se pide nada) y fallan las demás, y deben: `abrir.py` aún no cuenta y `cerrar.py` no pone la superficie.

| Título que imprime | Situación | Tiene que pasar | La pone en verde |
|---|---|---|---|
| Una apertura cuenta una vez | La mínima y la completa en la misma conversación, en la nube | Exactamente dos GET: `r-<n>.txt` y `v-<versión>-nube.txt`; la misma salida y el mismo código que sin servidor | P78 |
| No sale nada más | Una apertura mínima | Sin query, sin cabeceras aparte de las de urllib, sin el título, la cuenta ni la ruta; el cubo, tres cifras | P78 |
| Sin red no cambia nada | Un servidor que calla, uno que da 404 y uno que da 500 | Misma salida, mismo código, como mucho 3 segundos más | P78 |
| Una raíz que dice no | `guia.md` con «Contador de uso: no» | Ninguna petición, y la apertura no lo menciona | — (ya pasa) |
| La superficie | Nube, escritorio y ninguna | `v-<versión>-<superficie>.txt` y la «Sesión de:» de `cerrar.py` acabada en esa palabra | P78 |
| Tamaño y dependencias | `abrir.py` | Solo biblioteca estándar, `context_core` y `espejo`; corre con Python 3.9 | P78 |

## P77 · La invitación a registrarse

Escenarios de la decisión decisionbits-product/plugin#2026-12-03-3: el 1, el 4 y el 5 aprobados por Juanjo Jiménez-Alfaro el 2026-12-03, y el 2, el 3 y el 6 el 2026-12-04. Quien responde por el contexto común ve una sola vez una invitación de dos líneas a registrarse en `https://decisionbits.com/register`: al montar la raíz (skill `new`) o en su primera apertura con 2.0.0; el cierre de esa sesión lo apunta en `guia.md` y ya no vuelve.

**Cómo están planteadas.** `P77_invitacion_a_registrarse.py` arma, como P78, una raíz pequeña titulada «Prueba · esta carpeta» que es a la vez la copia (`espejo.py instantanea`). Ana Pérez (`ana@muestra.mx`) responde por el contexto común y por `ventas`; Beto Ruiz (`beto@muestra.mx`) colabora en `ventas`; su sección es «## Versión mínima del plugin» con `1.0.0`. Corre `abrir.py --minima` y `abrir.py ventas/campana` con `--cuenta` y `--sin-fechas`, y `cerrar.py` con una entrada «sesion» (o una decisión), `--cualquier-fecha` y `--sin-fechas`. «Esta conversación» es una carpeta temporal (`TMPDIR`) propia: ahí va el marcador de «ya se enseñó», como el del contador; una carpeta nueva es una conversación nueva. El contador va apagado (`DECISIONBITS_USO_URL=no`) salvo en los escenarios 1 y 5, que cuentan peticiones con el GitHub de mentira de P78. El escenario 1 lee además `skills/new/SKILL.md`, porque `new` no tiene script: la raíz la escribe la sesión con su plantilla.

**Cómo se leyó lo que los escenarios dejan abierto.**
- La invitación es un paso numerado de la sección `=== RESPUESTA` con el enlace, la palabra «Invitación», «después de responder» y «una sola vez», y el texto que se enseña entre «» (con el enlace dentro): como mucho dos líneas y 300 caracteres. Un paso y solo uno.
- «Una sola vez» (escenario 2): en la misma conversación, la mínima invita y la completa que sigue ya no. **Añadido.**
- «Whoever brought `metodo.md` to 2.0.0» (escenario 2): invita también si el `metodo.md` de la raíz ya dice 2.0.0, aunque lo pusiera al día otra cuenta.
- «Sin invitación» es que ninguna línea de la apertura tenga el enlace, «registr» o «invitación», fuera de lo que copia de `guia.md` (`=== GUIA`) y del encabezado `=== REGISTROS`, que es otra cosa y ya sale hoy.
- La línea ya apuntada se reconoce sin distinguir mayúsculas y con viñeta o negrita opcionales («- **invitación a registrarse:** …»); la que escribe el cierre es exactamente «Invitación a registrarse: AAAA-MM-DD».
- «Hoy en la zona de la organización»: la de la línea «Zona horaria:» de `guia.md`, America/Mexico_City si no la hay. Un caso usa `Pacific/Kiritimati` (UTC+14), para que la fecha de UTC no pase por buena durante diez horas del día.
- «Bajo Versión mínima del plugin»: en esa sección, después de su versión, que sigue siendo su primera línea; «Contador de uso: no», si estaba, sigue; y la apertura siguiente sigue diciendo «ESCRITURA: abierta».
- Escenario 1: «addressed to whoever answers for the context» es que el párrafo de la invitación en «Qué respondo al terminar» nombre el contexto; «the same text» es el texto entre «» de la apertura y el de `new`, con «Prueba» cambiado por `[Organización]` y los espacios juntados; «no request leaves» es que `skills/new/` no tenga scripts (`.py`, `.sh`, `.js`) y que una apertura que invita no pida más que las dos descargas de P78.
- Escenario 4: precio es «$» junto a cifras, MXN, USD, «precio», «price», «gratis», «free»; cambiarse es «pásate», «cámbiate», «migra», «move to», «switch», «upgrade» (sin acentos ni mayúsculas). En todos los `.md`, `.py`, `.html`, `.sh` y `.json` de `plugins/memoria/` (también `metodo.md`), ninguna frase junta «versión alojada» o «hosted» con «pásate», «migra a», «move to», «switch to», «upgrade to» o «cámbiate».
- Escenario 5: «lo mismo que en `version-2-0-0`» es lo mismo que una raíz gemela a la que sí le toca, quitándole el paso de la invitación y la numeración de los pasos, sin la hora de «ahora:» ni las rutas temporales; el mismo código de salida y las mismas dos peticiones del contador. Se prueba con la línea escrita llana y con viñeta y negrita. Para que la comparación pruebe algo, la gemela tiene que invitar. Y `abrir.py` (con un módulo de `context_core` cuyo nombre lleve «invit» o «registr», si lo hay) se lee con la gramática de 3.9 e importa solo la biblioteca estándar, `context_core` y `espejo`; con un `python3.9` en la máquina, además se corre. Necesita Python 3.10 o más para correr la prueba (`sys.stdlib_module_names`).
- Escenario 6: no escriben la línea un cierre con `--comprobar`, una decisión a mitad de sesión (sin «sesion»), un cierre en una conversación que no la enseñó, ni el cierre de Beto aunque en esa conversación la apertura de Ana la enseñara. Cada uno exige que la apertura de Ana la enseñara antes (salvo el de la conversación sin apertura): si no, el caso no prueba nada y lo dice.
- **Añadido**, en «Otra cuenta no la ve»: un control (en la misma raíz, Ana sí la ve; si no, que Beto no la vea no prueba nada), una cuenta que no está en «Quién es quién» y Ana en una raíz de solo lectura (versión mínima 99.0.0): ninguna de las dos la ve.
- La marca «(esencial)», que los escenarios llevan al principio del título, va al final, que es donde la busca la verificación (P36).

**Lo que queda para la verificación en pantalla.** Que la sesión enseñe de verdad la invitación después de su respuesta, una sola vez, en la conversación de la persona, y que la respuesta del montaje la lleve: el modelo sigue el texto, y las pruebas solo miran el texto que se le da.

Al escribirse fallan las seis, y deben: la apertura no invita, `cerrar.py` no escribe la línea y la plantilla de `new` no la lleva. De «Nunca sugiere migrar» ya pasa la búsqueda en el plugin (ningún texto junta la versión alojada con pasarse a ella) y falla porque no hay invitación que mirar; de «Nada más cambia» ya pasan la comparación, los códigos, el contador y las dependencias, y falla porque la gemela no invita; de «Otra cuenta no la ve» y de los casos negativos de «La raíz lo recuerda» no se ve nada que falle salvo sus controles.

| Título que imprime | Situación | Tiene que pasar | La pone en verde |
|---|---|---|---|
| Una raíz nueva invita una vez (esencial) | `skills/new/SKILL.md` y una apertura mínima de Ana con el GitHub de mentira | La plantilla de `guia.md` lleva «Invitación a registrarse: AAAA-MM-DD» en «Versión mínima del plugin»; «Qué respondo al terminar» lleva la invitación, para el contexto, con el enlace, en dos líneas y con el texto de la apertura; `skills/new/` sin scripts; la apertura que invita solo hace las dos peticiones del contador | P77 |
| La primera apertura de quien responde por el contexto invita una vez (esencial) | Ana, mínima y completa, cada una en su conversación; también con `metodo.md` ya en 2.0.0. **Añadido:** mínima y completa en la misma conversación | Un paso en RESPUESTA con el enlace, «Invitación», «después de responder», «una sola vez» y el texto entre «» en dos líneas. En la misma conversación, solo la primera | P77 |
| Otra cuenta no la ve | Beto, mínima y completa, y su cierre. **Añadido:** el control con Ana, una cuenta de fuera y una raíz de solo lectura | Ninguna habla de registrarse; el cierre de Beto escribe su sesión y no toca `guia.md` | P77 |
| Nunca sugiere migrar | La invitación de la apertura y la de `new`; todo `plugins/memoria/` | Nombran arreglos de seguridad, versiones nuevas y la versión alojada; sin precios ni «pásate»; ninguna frase del plugin junta la versión alojada con pasarse a ella | P77 (la búsqueda en el plugin ya pasa) |
| Nada más cambia | Una raíz con la línea ya apuntada (llana y con viñeta y negrita) y su gemela sin ella; `abrir.py` | La misma salida menos el paso de la invitación, el mismo código y las mismas dos peticiones; solo biblioteca estándar, `context_core` y `espejo`; corre con Python 3.9 | P77 (la comparación ya pasa; falta que la gemela invite) |
| La raíz lo recuerda (esencial) | Ana abre y cierra (con «1.0.0»; con «Contador de uso: no» y en Pacific/Kiritimati); `--comprobar`, una decisión, un cierre sin apertura, el cierre de Beto; dos conversaciones sin cierre | Una línea «Invitación a registrarse: <hoy en la zona>» debajo de la versión, «guia.md» en «escritos», la apertura siguiente sin invitación y con escritura; los demás no tocan `guia.md`; sin cierre, la siguiente conversación la vuelve a enseñar | P77 |

## P62 · The rest in English

Scenarios approved by Juanjo Jiménez-Alfaro on 2026-12-03, word for word in the brief; how the messages the scripts print for Claude are treated, settled by him on 2026-12-04: they ARE translated, so scenario 2 compares what reaches the person and lets through only the lines the pass translated, listed as pairs. The plugin's code, tests and texts still in Spanish pass to English and the files are renamed, changing no behavior.

**How they are set up.** The tests use the new layout decided in the brief, which does not exist yet: the plugin in `plugins/decisionbits-local/`, `skills/session/open.py` and `close.py`, `mirror.py`, `prepare.py`, `skills/board/build_view.py`, the templates in `templates/`, `skills/session/maintenance-prompt.md`, `skills/board/task-prompt.md`, the tests in `tests/` (`tests/acceptance/run.py`, `tests/board/root`) and `.github/active-pieces.txt`. They call the scripts with today's flags and arguments (`--minima`, `--cuenta`, `--sin-fechas`, `--cualquier-fecha`, `instantanea`, the keys of `cambios.json`): renaming a flag is a change of behavior for them. What was true before P62 is data in `P62_reference.json`, written on commit 9fa7fca by the tests themselves with `--write-reference` (each test its own key: `outputs`, `root`, `plugin_files`, `old_prompts`, `imports`). `P62_translations.json` is a JSON list of `[old, new]` pairs, empty in this commit: the building session fills it and the pull request lists each pair. They print their last line in Spanish («RESULTADO: pasa»), which is what the runner reads today; if the translated runner reads other words, those lines are a translated expected text.

**How what the scenarios leave open was read.**
- Scenario 1 runs, from the repository root, every piece of `.github/active-pieces.txt` except P62 with `tests/acceptance/run.py`, and the suite of `.github/workflows/pruebas.yml` read from the file: the `run:` steps of its jobs «sesion» and «tablero», with bash and the Python of the PATH only (CI runs 3.9, 3.10 and the current one). It leaves out the job «secretos» (it installs from the network; CI runs it), the job «aviso» and the install lines; without Node and Playwright it also leaves out the line that checks Playwright loads, and `probar.sh` skips the browser walk and says so. **It is heavy**: on a copy of the repository with the new names beside the old ones, on 2026-12-04, the active pieces took 99 seconds and the suite about 210 more (86 of them the session tests and 114 `probar.sh`), 5 minutes 10 seconds in all: over the runner's limit of 5 minutes per file, where it comes out as «could not run»; whether to raise that limit for it or run it apart is the building session's to decide (the runner is not touched here). It does not check that no test changed beyond names, paths and translated texts, nor the evals' checks: that is for the review and the pull request.
- Scenario 2: the test root is copied to a temporary folder, every file with the modification time 2026-08-01 12:00 UTC, and made its own copy (`mirror.py instantanea`). On it run, for Ana (`ana@ejemplo.test`), the minimal opening, the full opening of `ventas/cuentas` and a close of that project with a session entry and a decision, all in one conversation (one temporary folder), with the counter off; the board's data are `build_view.py <root copy> <out> --version prueba --cuenta ana@ejemplo.test` on a second fresh copy, as `probar.sh` generates them. What is compared: the standard output of each, the files the close lists in «escritos» as they are after it, and every JSON the board writes (a JSON is laid out one key per line, so a pair names one line). To make it deterministic, the clock is fixed: a small wrapper runs each script with `runpy` and today as 2026-12-04 18:00 UTC (12:00 in Mexico City), moving forward at real speed; without it the dates the scripts compute (today, ages, the invitation date in `guia.md`) would change with the day. Normalized anyway in both: the temporary folder, every ISO instant, the minute of a board mark and the plugin's own version. Then the reference lines that are the «old» of a pair become the «new», the box header lines are dropped and, in the other lines, the box's old name becomes the new one (the close names its box inside an instruction); any remaining difference fails and the diff is printed. The reference also keeps a hash of the test root: if the root's bytes changed, the test says so, since a difference could come from the sample.
- Scenario 3: the 67 fields of the Spanish pack (reserved folders and files, sections, register fields, header keys, the words that decide what is restricted) and the codes of `PACKS`, compared field by field; the SHA-256 of `brief.md` and `comparativo.md` of `skills/new/plantillas/` and of `configuracion.md`, `diseno.md`, `plan.md`, `arquitectura.md` and `seccion-desarrollo.md` of `skills/development/plantillas/`, each found by its bytes in the new `templates/` folder of its skill, whatever its new name; and the five fenced blocks of `skills/new/SKILL.md` (`guia.md`, `base/contexto.md`, `base/sistemas.md`, an `area.md`, the first entry of `sesiones.md`), each of which must be, byte for byte, a fenced block of the new one. `seccion-desarrollo.md` is held whole, as the brief lists it: if part of it is guidance that never lands in a root, the review decides.
- Scenario 4 walks the `.md` of `skills/` (with the two task prompts), `hooks/`, `prepare.py` and `metodo.md`: every name ending in .py, .sh, .md, .html or .json in backticks or as a link target, and every `${CLAUDE_PLUGIN_ROOT}/…`. A name resolves if it is a file relative to the citing file or the end of the path of a file of the plugin; a leading placeholder of the plugin or a skill folder is taken away. **The ignore list**, short and in the test: templated names (`<area>/area.md`, `decisiones-<año>.md`); a root's (the reserved files of the ES pack, anything under `entregables/`, `taller/`, `fuentes/`, `restringido/`, `base/`, `_ARCHIVO/`, the yearly registers, the base files and the deliverables the templates become, when not inside a folder of the plugin); a repository's (`.github/…`, `pruebas/…`, `tests/…`, `CLAUDE.md`, `AGENTS.md`, `RESUMEN.md`, `SUMMARY.md`, `conftest.py`, `__init__.py`); a run's data (every `.json` but `hooks.json` and `plugin.json`); and an example document, a bare `.md` or `.html` that is not and was not before P62 a file of the plugin (`nom-035.md`, `index.html`). A bare name that was a plugin file before P62 is never ignored, so an annex renamed and still cited by its old name fails. On the pre-P62 plugin the same walk finds 999 citations and no false alarm (`--on-old-layout`).
- Scenario 5: the brief chose «the old name stays readable for one version». The new prompts cite only files and `decisionbits-local:<skill>` that exist (the plugin's name in `plugin.json` is `decisionbits-local`); the board's names no file and no skill but `board-task`. The two pre-P62 prompts are stored as data, since a task keeps the text it was saved with: their skills exist, and the maintenance one cites `mantenimiento.md`, which stays in `skills/session/` as a short pointer (15 lines at most) that names `maintenance.md`, which exists.
- Scenario 6: a small root like P77's, minimal and full openings and a close: the box line of RESPUESTA starts with «| Decisionbits · Prueba · v», no line says «| Memoria de trabajo», and the close tells the session to show «Decisionbits · sesión cerrada · N archivos» and no longer «Memoria · sesión cerrada». The other boxes are held by scenario 2.
- Scenario 7: every `.py` of the plugin, `tests/` and `scripts/` read with the 3.9 grammar, and compiled by `python3.9` when there is one on the PATH (there was, installed with uv, when these were written; without it the test says so); and the modules the plugin imports, other than its own, are a subset of the 27 it imported before P62. A plugin module renamed (`espejo` → `mirror`) is its own, so it is not new.

**What is left for the verification on screen.** The board page itself (the browser walk of `probar.sh`, in claro, oscuro and móvil) and how Claude reads and follows the instructions now in English: the tests only see the text that is given.

When written, the seven fail, and must: the new layout does not exist. Checked on a copy of the repository with the new names added beside the old ones (no text translated): scenarios 2, 3, 4 and 7 pass there, also with Python 3.9; scenario 2 lets a changed line through only with its pair, and a changed box name without one; 5 and 6 fail until the pointer and the box names change; and scenario 1 runs every piece and every step of the suite, failing only in «context-core», which there sees two copies of the plugin.

| Title it prints | Situation | Must happen | Makes it green |
|---|---|---|---|
| Behavior does not move (esencial) | The active pieces but P62, and the suite of `pruebas.yml`, after P62 | The runner exits with 0 and every step of the suite with 0 | P62 |
| A root in Spanish reads the same (esencial) | The test root: minimal and full opening, a close and the board's data, with the clock fixed | The same output, exit codes and written files as before P62, but box headers and the lines with a pair | P62 |
| A root keeps its names (esencial) | The ES pack, the templates that land in a root and the blocks of `new` | Field by field and byte for byte the same | P62 |
| Every cited name exists | Every cited path of the skills, annexes, hooks, `prepare.py`, `metodo.md` and the task prompts | Each resolves to a file of the plugin, but the ignore list | P62 |
| The scheduled tasks keep working | The new prompts; the pre-P62 prompts as data | They cite existing files and skills; `mantenimiento.md` stays short and points to `maintenance.md` | P62 |
| The boxes say «Decisionbits · …» | A small root: minimal and full opening, a close | «| Decisionbits · Prueba · v…» and «Decisionbits · sesión cerrada · N archivos» | P62 |
| Python 3.9 | Every `.py` of the plugin, `tests/` and `scripts/` | 3.9 grammar (and `python3.9` if there is one), and no module imported that was not before | P62 |
