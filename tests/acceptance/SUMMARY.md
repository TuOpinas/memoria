# Acceptance tests · summary for whoever accepts

Scenarios approved by Juanjo Jiménez-Alfaro on 2026-11-22, in the plan (phase F1, version 1.27.1). This summary is written by hand; from piece P09 on it is generated from the tests themselves.

## What they look for

The kit gives each project an automatic check that GitHub runs on every pull request. Here it is called «the check»; the tests' titles call it «el check», which is the same thing. These tests look for it to pick each piece's tests correctly, run them all at once and not let badly named files or titles through.

A piece is **active** when its tests already count: its pull request added it to the repository's list of active pieces. The tests of a piece that is not active yet exist, fail, and must neither run nor get in the way.

## How they are set up

Each test builds a fake repository with a fake pull request, runs the check on it exactly as the kit delivers it, and looks at what happened: whether it ended green or red, which tests ran and what their error messages said.

Each row below carries the title exactly as the test prints it when it runs, so a «FALLA» can be matched to its row. The rows marked **Added** are not in the approved scenarios: they are control cases, and they are approved with this summary.

When they were written every row but one failed, as they should: the pieces did not exist yet. Since 1.27.1 they pass. The column «Turns it green» says which piece makes each row pass.

## P01 · Exact selection of the piece

| Title it prints | Situation | Must happen | Turns it green |
|---|---|---|---|
| Only the piece's tests run | P1 is active and its test passes. P10 and AP1 have tests in the folder, which fail, and are not active; P10's carries «P1_» in its internal name | P1's test runs and none of the others; it ends green | P01 |
| El fallo nombra a su pieza (falla P1, pasa P10) | P1 and P10 active; P1's test fails | It ends red, and the error names P1 and not P10 | P01 |
| **Added:** El fallo nombra a su pieza (falla P10, pasa P1) | The same, the other way round | It ends red, and the error names P10 and not P1 | P01 |
| **Added:** With every test passing, the check stays green | P1 and P10 active; both pass | Both run and it ends green | P01 |

**An approved scenario changes, and it asks for your approval.** The first one said «P1 and P10 active; when P1 runs, only P1's runs». With piece P02 all the active ones run together, so «running only P1» no longer exists. The test puts it this way: P10 has tests but is not active yet, and must not run.

## P02 · A single run

| Title it prints | Situation | Must happen | Turns it green |
|---|---|---|---|
| One run tests every active piece | P1, P2 and P3 active; P1 and P3 fail. **Added:** P4 has a test that fails and is not active | The three run in a single run; it ends red, and the error names P1 and P3. **Added:** P4's does not run and is not named | P02, with P01 done |
| Una prueba saltada no cuenta como pasada (la saltada es de P1) | P1 and P2 active; P1 has one test that passes and another that is skipped | It ends red and the error names P1, not P2 | P01 |
| **Added:** Una prueba saltada no cuenta como pasada (la saltada es de P2) | The same, the other way round | It ends red and the error names P2, not P1 | P01 |
| **Added:** With every test passing, one single run and the check green | P1, P2 and P3 active and passing; P4 fails and is not active | The three run in a single run, not P4's, and it ends green | P02, with P01 done |

The two rows about the skipped test are a safeguard: today's check already rejects skipped ones, and they pass as soon as P01 is done. They are there so that P02 does not break it.

## P03 · «Has tests» by the file's name

| Title it prints | Situation | Must happen | Turns it green |
|---|---|---|---|
| El archivo de una prueba empieza por su pieza (test_P1_extra.py) | A pull request «Escenarios · P1» brings `P1_alta.py`, well named, and that other file | It ends red, and the error names the file and says it starts with «P1_» | P03 |
| El archivo de una prueba empieza por su pieza (P1extra.py) | The same, with that file | The same | P03 |
| El archivo de una prueba empieza por su pieza (extra_P1.py) | The same, with that file | The same | P03 |
| **Added:** El archivo de una prueba empieza por su pieza (P2_extra.py) | The same, with a file of another piece | The same: in «Escenarios · P1» only P1's files go in | P03 |
| **Added:** A well-named scenarios pull request stays green | «Escenarios · P1» with `P1_alta.py`, which fails because the piece does not exist, and the support file `conftest.py`, which belongs to no piece | It ends green | P01 |
| Un título mal escrito no se cuela («P01: alta») | P01 has tests; a code pull request is titled like that | It ends red and the error says the title starts «P01 · » | P03 |
| **Added:** Un título mal escrito no se cuela («P07: alta») | The same with P07, so the message does not carry a fixed «P01» | It ends red and the error says «P07 · » | P03 |
| **Added:** Un título mal escrito no se cuela («P01 - alta») | The same with a hyphen instead of a colon | It ends red and the error says «P01 · » | P03 |
| **Added:** Such a title, of a piece with no tests, does not fail for the title | P1 has no tests; P10 and P01 do, and a file of P01 carries «P1» in its name. The pull request is titled «P1: algo» | It ends green. It is the only row that already passes today | — |
| **Added:** The piece's pull request, well titled, stays green | «P01 · alta» adds P01 to the list of active ones, and its test passes | It ends green | P01 |

## What the tests ask for beyond the scenarios

Besides what is marked «Added», the tests require five things your scenarios do not say in those words:

1. The name of the failing piece has to be in an error message of the check, not just anywhere in the output.
2. No error message may name a piece that did not fail among the active ones, nor one that is not active. An error like «Falla P1 (activas: P1, P2, P3)» does not do.
3. The test that fails or is skipped has to have actually run: the check ending red for another reason does not count.
4. «Ends green» means the check finishes well and without any error message.
5. The error for a badly named file has to carry the file's name and the prefix «P1_» as it is.

## P04 is not in this pull request

Its test is of another kind: the follow-up is done by Claude, with no program, so it is tested with a real session. Its scenario was withdrawn from here because it cannot run yet and did not check the citation that does not match the plan. It comes back in its own pull request, with pull requests already merged, which is what the follow-up looks at.

## What is not a test

- `run.py` is the control's own runner: with files it gives `PASA`, `FALLA` or `NO_CORRIO` for each, and by pieces it ends with «N pasan · M fallan · K saltadas», which counts test files, not rows of this summary. A test that does not start or is skipped counts neither as passed nor as a failure.
- `test_control.py` checks that the repository's control is the template with memoria's values, and generates it with `--escribe`.
- `flow.py` builds the fake repository and runs the check. It understands a part of what GitHub accepts, which its header lists; faced with what it does not understand, it stops with an error instead of running something else.

## What remains known

- The title rule is tested with a colon and with a hyphen, not with every way of writing it wrong.
- The skipped-tests safeguard does not cover tests marked «expected to fail», which today's check also rejects.
- If it is interrupted with Ctrl-C halfway, a temporary folder is left undeleted.
- With a Mac's stock bash the tests do not run: they warn and exit with an error.

## Phase F2 · The board's development view

Scenarios approved by Juanjo Jiménez-Alfaro on 2026-11-23, in the plan (phase F2, version 1.28.0).

**How they are set up.** The four pieces are tested the same way. There is a fake organization, written inside the first test: an area «ventas» with two projects, «portal», which builds software (it carries the «Desarrollo» section, with its design, its plan, its follow-up and a document with the detail of the data), and «campaña», which does not. Each test writes it into a temporary folder, changes in it what its scenario asks, generates the board on it and reads what the board prepares for the portal's Development tab. It opens no browser.

Today every row fails, as it should: the board does not prepare anything for that tab yet. The column «Turns it green» says which piece makes each row pass.

**What is left for the verification on screen**, because these tests do not see it: that the tab really draws the columns, the cards, the flow of steps and the diagrams; that a click opens the detail of a phase, a piece or an entity; and that the «Desarrollo» mark shows in every place of the board where the project appears. The tests check that all of that is prepared with the right data.

### P05 · Readers and the design template

| Title it prints | Situation | Must happen | Turns it green |
|---|---|---|---|
| A design made from the template is read | The portal's design, made with the template, with «Grupo» in the data, «Entidades» in the concepts and «Conecta con» in components and infrastructure | Out come the objective, the three steps of «Cómo funciona», the two rules with their exception, and each entity with its group and its relations, each concept with its entities, and each component and piece of infrastructure with what it connects to | P05 |
| A plan and its last follow-up are read | The plan with two phases and three pieces, and a follow-up with two entries: the top one (20 November) gives the state of P01 and P02; the bottom one (10 November), that of all three | Out come the phases with their pieces, each piece with its scenarios, and P01 and P02 with the state and date of the top entry. P03, which only appears in the bottom one, does not take its state from there | P05 |
| Una tabla que no se puede leer se nombra, no rompe (without the «Grupo» column of «Datos») | The design lacks that column | The board is generated without breaking, a warning names «Grupo», and the objective, the steps, the rules, the concepts, the components and the infrastructure come out whole | P05 |
| **Added:** Una tabla que no se puede leer se nombra, no rompe (without the «Reglas» section) | The design lacks that section | The same: a warning names «Reglas» and the rest comes out whole, entities included | P05 |

### P08 · Development tab: summary and plan

| Title it prints | Situation | Must happen | Turns it green |
|---|---|---|---|
| The tab shows the summary and the plan as a board | The portal with its section, design, plan and follow-up | Out come the objective, the steps of «Cómo funciona» in order and the rules; the plan, one column per phase in the plan's order (F1 with P01 and P02, F2 with P03), each piece with the state of the last follow-up, and the date of that follow-up | P08, with P05 done |
| A phase opens its detail | The same | Each phase brings its «en llano» sentence, what who will be able to do, its version and its «Listo cuando», as the plan says them | P08, with P05 done |
| A piece opens its detail | The same | Each piece brings what it delivers, its scenarios (title and its Dado, Cuando and Entonces) and who approved them and when | P08, with P05 done |
| Each source says its date | The same | Out come the date of the design (15 November), of the plan (18) and of the follow-up (20), each with the document it comes from | P08, with P05 done |
| Without a follow-up the plan is still shown | The project says «Seguimiento: por crear» and there is no follow-up file | Out come the phases and the three pieces, none with a state, and a follow-up warning says there is none yet | P08, with P05 done |
| What cannot be read is said, and the rest is drawn | The plan's pieces table is written as a sentence, not as a table | A plan warning says it could not be read, and the objective, the steps and the rules come out whole | P08, with P05 done |
| Development projects carry a mark | The portal, with the section, and the campaña, without it | The portal carries the «Desarrollo» mark and has a tab; the campaña has neither mark nor tab | P08 |

### P10 · The data model in the tab

| Title it prints | Situation | Must happen | Turns it green |
|---|---|---|---|
| The entities are drawn with their relations | Four entities in two groups (cliente and pedido in «Ventas», producto and categoría in «Catálogo»), with relations within a group and between the two | Each entity comes out with its group, each relation with its type, and each relation goes to an entity that exists | P10, with P05 done |
| An entity shows its detail and its concepts | The design's «Detalle:» line points to a document with a row for «cliente», and two concepts («Pedido» and «Cliente frecuente») name it | «cliente» brings the data of its row (fields and where it is stored) and those two concepts | P10, with P05 done |
| A mismatch is said, not hidden | The design has an entity «factura» with no row in the detail, and the detail a row «envio» the design does not have | The five entities come out, and there are two data warnings: one names «factura» and the other «envio» | P10, with P05 done |

### P11 · Components and infrastructure in the tab

| Title it prints | Situation | Must happen | Turns it green |
|---|---|---|---|
| Each diagram shows what connects to what | Four components and three pieces of infrastructure, with «Conecta con» filled | Each row comes out as a box with what it connects to, and each connection goes to another box of the same table | P11, with P05 done |
| A connection to something unknown is said | «Panel interno» also connects to «Buzón», which is not among the components, and «Dominio» to «CDN», which is not in the infrastructure | All the boxes come out and the connections that do exist; a components warning names «Buzón» and an infrastructure one names «CDN» | P11, with P05 done |

### How what the scenario leaves open was read

1. «Names it» means the text of a warning carries the name as it is: «Grupo», «Reglas», «factura», «envio», «Buzón», «CDN».
2. In the scenario of the follow-up with two entries, P03, which only appears in the bottom one, is not asked for a particular state: only that it does not take that entry's.
3. Without the «Grupo» column, «the rest» is the other parts of the design; the entities are not required to come out.
4. «Without breaking» means the board is generated whole, as today: it comes out right, not halfway.
5. Of a phase's «en llano» summary its sentence is checked; the piece table and what it fixes are not checked here: each piece of the phase already comes out with what it delivers.
6. Each relation is expected on the entity where the design writes it, once, not repeated on the other.
7. In a data mismatch two warnings are asked for, one for each thing that does not fit.
8. With the plan whole there can be no plan warning at all: that way the «could not be read» warning does not count if it always shows.

## Phase F4 · The diagrams as a path, and the detail in a window

Scenarios approved by Juanjo Jiménez-Alfaro on 2026-11-23, in the plan (phase F4, version 1.29.0).

**How they are set up.** P16, P17 and P18, like F2's: the fake organization gets what the scenario asks changed (a «Flujo:» line, the «Externo» column, the columns Proveedor, Cuenta and Ambiente), the board is generated and what it prepares for the Development tab is read. P15 is a screen one: it reads the board's page as text, without opening it.

Today every row fails, as it should. «Turns it green» says which piece makes each row pass.

**Left for the verification on screen**: the drawing of the three views (the row of the flow with what goes above and below, the components' arrows, the containers with their label, the verb on the line); that what is external is told apart by something more than colour; that the window opens with the focus inside, that Esc and a click outside close it and the focus comes back; that it says «Sin detalle»; and that the mark is an icon, without the word, with its text also on hover.

### P15 · The detail in a window, and the icon

| Title it prints | Situation | Must happen | Turns it green |
|---|---|---|---|
| A piece opens in a window | The board's page | It has a window (`<dialog`) | P15 |
| The window closes and gives the focus back | The same | The same: without opening it, only that the window exists can be seen | P15 |
| Nothing to show is said | The same | It has the window and the text «Sin detalle» | P15 |
| The mark is an icon | The same | It has, written as it is, `aria-label="Proyecto de desarrollo"` | P15 |

### P16 · The data model as a path

| Title it prints | Situation | Must happen | Turns it green |
|---|---|---|---|
| The flow is one row, in its order | «**Flujo:** cliente → pedido → producto» under «Datos», and another «Flujo:» line in «Componentes», before it | The flow is cliente, pedido, producto; categoría goes above and nothing below. **Added:** each entity in one place only, and no warning asks for «Flujo:» | P16, with P05 done |
| **Added:** The flow is one row, in its order (what receives two arrows goes below) | «Flujo: cliente → pedido», and cliente relates to producto: cliente and pedido point to producto | Producto goes below, categoría above | P16, with P05 done |
| A relation carries its verb | Producto's relation is written «categoria (vive en)» | It carries the verb «vive en» and an empty type. **Added:** cliente's stays as in 1.28.0, «1:N» without a verb | P16, with P05 done |
| Without a flow it is drawn as before | The sample as it is | The entities and relations as in 1.28.0, with no row layout, and a data warning asks for «Flujo:» | P16, with P05 done |
| An unknown entity in the flow is said | «Flujo: cliente -> pedido -> envio -> producto» (without bold, with «->»); «envio» is not in «Datos» | The entities whole, the flow cliente, pedido, producto, and a data warning names «envio» | P16, with P05 done |

### P17 · The components as a route

| Title it prints | Situation | Must happen | Turns it green |
|---|---|---|---|
| The route is a row of arrows | «Componentes» with the «Externo» column and «**Flujo:** Tienda web → API → Motor de pagos»; «Datos» with its own «Flujo:» line | The route is Tienda web, API, Motor de pagos, and the four boxes come out with what they connect to and whether they are external | P17, with P05 done |
| External is told apart, not only by colour | «Motor de pagos» with «sí» in «Externo»; the others, empty; no «Flujo:» line | Motor de pagos is external and the other three are own. **Added:** without «Flujo:» there is no route | P17, with P05 done |
| A connection to something unknown is said | The new table, «Flujo: Tienda web -> API -> Motor de pagos» (without bold, with «->»), and «Panel interno» also connects to «Buzón», which does not exist | A components warning names «Buzón», and the boxes, what is external and the route come out | P17, with P05 done |

### P18 · The infrastructure by provider and account

| Title it prints | Situation | Must happen | Turns it green |
|---|---|---|---|
| One container per provider and account | With Proveedor, Cuenta and Ambiente: web server and database in Nube · tienda-prod; domain in Nube · cuenta-dominios | Two containers, in that order: Nube · tienda-prod · producción with the two pieces, and Nube · cuenta-dominios with the domain. Each piece carries its provider, account and environment. **Added:** no warning asks to split by provider | P18, with P05 done |
| The old column still draws | The sample as it is, with «Dónde» | One box per row with what it connects to, no containers, and an infrastructure warning names «Proveedor» | P18, with P05 done |
| An external service has its own container | One more row, «Carpeta de comprobantes», in Google Drive with the client's account, between the two of tienda-prod | A container for it alone, between tienda-prod's (with its two pieces) and cuenta-dominios's | P18, with P05 done |

### How what the scenario leaves open was read

1. «In a row, in its order» is the flow's list in the line's order; below go the entities that receive two or more relations written in rows of the flow; above, the rest.
2. A relation with only a cardinality stays as in 1.28.0, without a verb (so P05 and P10 do not change); one with a verb carries an empty type.
3. «Names it» and «says what to add»: the text of a warning carries «envio», «Buzón», «Flujo:» or «Proveedor» as it is.
4. The «Externo» column goes before «Conecta con»; «sí» is external and the empty cell, own.
5. In P17's unknown connection, «the rest» is what 1.29.0 brings: boxes, what is external and the route. The «Buzón» warning already shows today (P11 asks for it); the row fails because of the rest.
6. The containers are compared by provider, account, environment and pieces, in order; if they bring more data, it is not looked at.
7. The external service is recognized by another provider and another account: the contract has no «del cliente» mark.

### What remains known

- If two rows share provider and account but not environment, the contract does not say which environment the container carries: the sample uses only one.
- «Sin detalle» is already on the page today (the card of an entity without detail): row 3 of P15 in fact only tests that there is a window.
- P15 looks for the attribute written exactly `aria-label="Proyecto de desarrollo"`: another way of giving screen readers the same text does not count.

## P23 · The opening connects the repositories

Scenarios approved by Juanjo Jiménez-Alfaro on 2026-11-23, in the plan.

**How they are set up.** The test writes the same fake organization of F2 into a temporary folder, opens a project's session with the plugin's opening, as Ana Pérez's account, and reads what the opening asks the session to answer: its list of numbered steps. The portal builds software and its «Desarrollo» section says «Repositorios: muestra/portal»; the campaña does not have that section.

Today the first three rows fail, as they should: the opening does not name the repositories yet. The fourth already passes today: the campaña's opening does not talk about repositories because it does not do so in any project yet; it is there so that P23 does not break it.

**Left for the verification on screen**: that the session really connects each repository with write access before working, and that, if one cannot be connected, it says so in one line with the reason and goes on. The model does that with its repositories tool; the test only checks that the opening asks it to.

| Title it prints | Situation | Must happen | Turns it green |
|---|---|---|---|
| The opening names the repositories to connect | The portal is opened, with «Repositorios: muestra/portal» | A step names `muestra/portal` as it is and says «with write access» and «before working» | P23 |
| **Added:** The opening names the repositories to connect (two repositories) | The line says «Repositorios: muestra/portal · muestra/api» | One same step names both and says «with write access» and «before working» | P23 |
| A repository that cannot be connected is said | The portal is opened | The step that names `muestra/portal` says «one line», «reason» and «go on» | P23 |
| Nothing is said in other projects | The campaña is opened, without «Desarrollo» | What the opening asks to answer has steps, and nowhere does it say «repositor» or «with write access» | already passes today |

The two-repositories row comes from the piece's contract, not from a separate scenario: it is how «each one» is checked.

### How what the scenario leaves open was read

1. «What the opening answers» is its section «=== RESPONSE», up to the next «=== » or the end; a step goes from its «1. » to the next number, even if it takes several lines.
2. The repositories' names are looked for as they are, with their capitals; «with write access», «before working», «one line», «reason» and «go on» are looked for ignoring case («With write access» also does).
3. «It is said in one line with the reason, and it goes on» is checked in the same step that names the repositories, not in another.
4. In the campaña, «nothing about repositories» is looked for in the whole opening, not only in what it asks to answer. **Added:** steps are required, so that the row does not pass because the opening says nothing at all.

### What remains known

- A repository that cannot be connected cannot be simulated from the opening: the test does not tell which repository fails, only that the step asks to say so and go on.
- The test looks for words, not meaning: a step that said «do not connect with write access… before working» would also pass. Whoever verifies sees that.

## Phase F5 · The board reads at a glance

Scenarios approved by Juanjo Jiménez-Alfaro on 2026-11-23, in the plan (phase F5, version 1.29.1): the two new ones of P15 and those of P19, P20, P21, P22 and P25.

**How they are set up.** There are two ways of looking.

- **What the board prepares.** As in F2 and F4: the fake organization gets what the scenario asks changed (an «En corto» column, a base, the «Horas» and «Para antes» columns), the board is generated and what it prepares for the Development tab is read.
- **The drawing.** P19, P20 and P21 also look at the drawing. The board's page will have a part that works out where each box, each line and each verb goes. The test takes that part out of the page, runs it apart (with node) on what the board prepared and measures the result in pixels. It opens no browser.
- P21 is run on two samples: plugin-memoria's design as it is and one with the shape of product-design's (the new one, with «En corto», eight entities and two external components) and other names.
- P25 takes out of the page, the same way, the part that decides which tab a project opens on, and runs it apart.
- P15 reads the page as text, as in F4.

Today every row fails, as it should: the piece that turns them green does not exist yet. The four rows of P15 from F4 still pass and do not change.

**What is left for the verification on screen**, because these tests do not see it:
- P15: that the icon shows behind a cut name, and that the tooltip appears on hover, on focus and on touch.
- P19: the real colours, that the box shows its short line under the name, and that a box's window says its role in words.
- P20: that an entity's window lists its relation with the base.
- P21: that a wide drawing scrolls sideways.
- P22: the hours and the mark on the card, the sum in the phase and what the window says.
- P25: that choosing another project in the side menu really opens it on that tab, and that from Estatus to another development project it stays on Estatus.
- P20: that the band sits below the flow.
- P19 to P21: that what is seen is what the layout worked out (no crossings, free verbs, 13 px letters) in the two real designs, and that the infrastructure carries its containers.
- P15: the icon in the three places (side menu, its area and next to the title).

All this is walked on the candidate, with the real designs of product-design and plugin-memoria.

### P15 · The icon, always seen and explained (F5)

| Title it prints | Situation | Must happen | Turns it green |
|---|---|---|---|
| The icon survives a long name | The board's page | The side menu's name goes in its own element (`class="side-nombre"`), and the page cuts it with «…» (a rule of `.side-nombre` with `text-overflow:ellipsis`) | P15 |
| The icon explains itself at once | The same | The icon carries the board's own tooltip (`data-tip="Proyecto de desarrollo"`). **Added:** that the browser's one does not remain (`title="Proyecto de desarrollo"`, which is there today) | P15 |

### P19 · Boxes that say what they are

| Title it prints | Situation | Must happen | Turns it green |
|---|---|---|---|
| A box carries its short line | «En corto» in the three sections, in a different place in each (second column in «Datos», last in «Componentes», third in «Infraestructura»), with an empty cell in each section | Each row brings its short line as it is, or empty if the cell is. **Added:** the column in a different position in each section | P19 |
| Without the column nothing changes | The sample as it is | Each box brings an empty short line, and no warning names «En corto» | P19 |
| Colour tells the role | In «Componentes»: the flow «Tienda web → API»; «Motor de pagos» is external; «Buzón» receives a line and sends none; «Panel interno» sends lines without being in the flow | Tienda web and API are of the flow; Buzón is a destination; Motor de pagos and Panel interno, of the rest: the three roles come out, and the external one goes with the rest. **Added:** in «Datos» (the flow cliente → pedido → producto, with categoría as the base), the three of the flow are of the flow and the base is of the rest; in the infrastructure, which has no flow, the database is a destination and the other two, of the flow | P19 |
| The legend names the roles | The same, with the infrastructure without connections (all of the rest) | Componentes has three roles and Datos two: their legend brings one entry per role, each with text. **Added:** the infrastructure has only one and its legend is empty | P19 |

### P20 · The shared base, without lines

In every row, the fake organization has the flow «cliente → pedido → producto», and pedido and producto point to «categoría», which stays outside: categoría is the base. Pedido → producto carries the verb «lleva».

| Title it prints | Situation | Must happen | Turns it green |
|---|---|---|---|
| The base is a band with no lines | That one | The two relations towards categoría are marked as relations with the base, and the others are not. In the drawing, categoría is in the band, and no line reaches it or leaves it. **Added:** with plugin-memoria's design, where the base, «Project», points to «Area», no line leaves «Project» either | P20 |
| **Added:** The base is a band with no lines (without «Flujo:» there is no base) | The same relations, without the «Flujo:» line | No relation is marked, and there is no band | P20 |
| The relations to the base are still told | That one | The relation producto → categoría is still there with its verb «vive en», marked as a relation with the base, and the drawing brings a note that says where they are | P20 |
| Any other relation keeps its line | That one | Pedido → producto has its line and its verb «lleva» | P20 |

### P21 · Lines that can be followed

The three views (data, components, infrastructure) of the two sample designs.

| Title it prints | Situation | Must happen | Turns it green |
|---|---|---|---|
| No line passes over a box | The six views | Each segment of each line is horizontal or vertical. No segment passes inside a box that is not one of the two it joins. **Added:** each row is a box; each relation or connection has its line; and each line leaves its box and reaches the other (each end may be up to 12 px from its box, the place of the arrowhead) | P21 |
| A verb sits on a free stretch | The same | No verb sits on a box (not on the two it joins either) or on another verb. **Added:** each relation with a verb that is drawn has its own; those that go to the base or leave it are neither drawn nor carry it | P21 |
| Text keeps its size | The same | The page declares that its smallest letter is 13 px or more, in each drawing | P21 |
| A long label goes on to two lines | The same, and also a components box with a 70-letter name | Each box and container label has one or two lines. A one-line one goes whole. A two-line one forms, together, the whole text; if it is cut, it is cut at the end of the second line with «…» and the tooltip carries the whole text. The 70-letter one goes in two lines | P21 |

### P22 · Hours and stops in the plan

| Title it prints | Situation | Must happen | Turns it green |
|---|---|---|---|
| A piece shows its hours | «Horas» and «Para antes» after «Qué entrega»: P01 «0.5», P02 «0,75», P03 «1.5 h» | Each piece brings its hours (0.5, 0.75 and 1.5). F1 adds up to 1.25 and F2, 1.5. **Added:** no plan warning names the columns | P22 |
| **Added:** A piece shows its hours (the empty cell does not count) | P01 «1», P02 and P03 empty | P01 has 1 hour and the other two, none. F1 adds up to 1 and F2 is left without hours | P22 |
| A stop is marked | P02 carries «Que Ana Pérez apruebe la lista de precios» in «Para antes»; the others, nothing | P02 brings that text and the others, empty text | P22 |
| Without the columns the plan is drawn as today | The sample as it is | The phases and their pieces as in 1.29.0, without hours and without «Para antes», and no plan warning names the columns | P22 |

### P25 · The tab stays when changing project

**Retired in 2.0.0 (P59):** the board no longer has tabs (decisionbits-product/plugin#2026-12-01-6). The test and the piece leave the list of active ones in P59's commit; what it guaranteed (landing in the same place when changing project) is now covered by P59: every old address, with or without a tab, lands on the page of its level.

| Title it prints | Situation | Must happen | Turns it green |
|---|---|---|---|
| Desarrollo se queda abierta | A project open on its Development tab; another development project is chosen | It opens on Development | P25 |
| Sin la pestaña, vuelve a Estatus | The same, and a project that is not a development one is chosen | It opens on Estatus | P25 |

### How what the scenario leaves open was read

1. «Sees the name and the short line under it» (P19) is checked in what the board prepares, not in the drawing.
2. P19's roles follow this order of rules:
   - what is external, and P20's base, are of the rest;
   - what the «Flujo:» line names is of the flow;
   - what receives lines and sends none is a destination;
   - in a section without «Flujo:» (the infrastructure never has it), what has any line is of the flow;
   - the rest is of the rest.
3. «No line reaches the base» (P20) also means that none leaves it: a relation from the base towards another entity is not drawn, carries no verb and does not count for the other's role. So, in plugin-memoria, «Project → Area» has no line.
4. A verb may not sit even on the two boxes it joins.
5. «A drawing wider than the page» (P21): since the test does not know the page, the 13 px minimum is asked of every drawing.
6. Two lines of a label form, together, the whole text, separated by a space or without it (a split word).
7. A phase's sum of hours counts only the pieces that have hours. If none has, the phase is left without hours, not at zero.

### What remains known

- P21 does not measure the width of the text. A one-line label that sticks out of its box it does not see. It only checks the shape of the label and that the 70-letter one goes to two lines.
- That a container with a long label goes to two lines is only seen if one of the samples has one; there is no case made on purpose, like the 70-letter box.
- P15 looks for the texts written exactly so: `class="side-nombre"`, `data-tip="Proyecto de desarrollo"` and `title="Proyecto de desarrollo"`. It does not see whether the name of each project in the menu uses that class: only that the class and its rule exist.
- P25 only tests what happens when leaving Development. From another tab (Estatus, Pasos, Registro, Qué hay) the scenarios do not say which one it opens on, and the test does not look.
- The tests of P19, P20, P21 and P25 need node in the PATH (the one of GitHub's image); without it they are not set up and exit with 2, not with a failure.
- A change in P21's tests or in P05's sample is also run against P19, P20, P25 and P41, which depend on them (P41 imports from P21, which imports from P05).

## Phase F6 · The plan by state, the data by groups, the system and the process in the help

Scenarios approved by Juanjo Jiménez-Alfaro on 2026-11-25, in the plan (phase F6, version 1.30.0): those of P26, P27, P28 and P33.

**How they are set up.** As in F5, in three ways:

- **What the board prepares.** The fake organization gets what the scenario asks changed, the board is generated and what it prepares for the Development tab is read. The changes are, depending on the case:
  - a follow-up with other states;
  - the columns «Horas», «Para antes» and «Horas de cierre»;
  - a technical piece;
  - the «Grupos» table;
  - the columns «Tipo» and «Corre en».
- **The drawing.** P27 and P28 take out of the page the part that works out the drawing, run it apart (with node) and measure what comes out. They open no browser.
- **The page as text.** P26, P27, P28 and P33 look in the board's page for texts written as they are: the «técnica» mark (`data-marca="tecnica"`), the texts of the pending decision, «Cierre de fase», the «Todas las relaciones» button, «Arquitectura técnica» and the help's articles.

Today every row fails, as it should: the piece that turns them green does not exist yet. Those of P16 to P22 still pass and do not change.

**A «done» piece** is a merged or delivered one. Whoever accepts decided it on 2026-11-25: a piece counts as finished when its pull request is merged, delivered or not. «En curso» and «Revertida» are in progress.

**What is left for the verification on screen**, because these tests do not see it:
- **P26.**
  - That the done piece comes out dimmed, with a tick and folded at the end of its column, and the one in progress first and highlighted.
  - What the phase's header says: hours left of the total and pieces done of the total.
  - That the closed phase comes out folded.
  - That the «Cierre de fase» line comes out at the foot of the column, with its hours (the test only sees that the page carries that text).
  - That the mark says «decisión pendiente» on the card that carries it, and that the window says «Decisión pendiente antes de construirla: …» with its text.
  - That the technical card carries the «técnica» label.
- **P27.**
  - The thick border of the centre and the dashed one of the set-apart, as they look.
  - The colours of each group.
  - That the «Todas las relaciones» button changes the drawing and, when pressed again, the groups come back.
  - That an entity's window lists its relations with other groups.
- **P28.**
  - That the view is titled «Arquitectura técnica» and there is no components drawing (the test only sees that the page carries that text and that the layout leaves the components without a drawing).
  - The colour of each type.
  - That a piece's window shows the rows of its components.
- **P33.**
  - Reading whether the eleven steps are those of the process and go in their order: the test only counts them.
  - That the text says the audit is at the auditor's discretion: the test only looks for the word «auditor».
  - That the help opens and reads well.
- **All of them.** That the drawings of product-design and plugin-memoria read well with their new tables.

### P26 · The plan by state

| Title it prints | Situation | Must happen | Turns it green |
|---|---|---|---|
| States are told apart | The sample's last follow-up gives P01 «unida», P02 «en curso», and P03 does not appear | P01 is done, P02 in progress and P03 pending | P26 |
| **Added:** States are told apart (merged, reverted, another state and delivered in capitals) | P01 «UNIDA», P02 «revertida», P03 «pendiente»; and apart, P01 «ENTREGADA (1.0.0)» | The merged one in capitals is done, the reverted one in progress, the other state is pending, and the delivered one in capitals is done | P26 |
| The phase says what is left | Hours: P01 0.5 (merged), P02 0.75, P03 1.5; no «Horas de cierre» | F1: 1.25 in total, 0.75 left, 1 of 2 pieces done. F2: 1.5, 1.5 left, 0 of 1. With F1 closed, it has 0 left. **Added:** with P01 «Revertida», F1 has 0 done and 1.25 left. No warning names «Horas de cierre» | P26 |
| **Added:** The phase says what is left (no hours) | No hours and no closing anywhere | The total and what is left, without hours (null); the pieces are counted the same | P26 |
| A pending decision reads as one | P02 carries text in «Para antes» | That text still arrives, and the page has «decisión pendiente» and «Decisión pendiente antes de construirla:» | P26 |
| The phase's close is seen | The hours above, and «Horas de cierre» F1 «0,5» and F2 «1.5 h» | F1: 1.75 in total, 1.25 left (0.75 + 0.5). F2: 3 in total, 3 left. The page has «Cierre de fase» | P26 |
| **Added:** The phase's close is seen (empty cell, and no hours in the pieces) | No hours on the pieces; F1's closing empty and F2's «1» | F1, all without hours; F2: closing 1, total 1, 1 left | P26 |
| A technical piece is marked | P03's block in «Hecha cuando» says «Pieza técnica, sin escenarios.» instead of its scenario | P03 is technical and P01 and P02 are not, and the page has the mark `data-marca="tecnica"` | P26 |
| Without a follow-up, as today | «Seguimiento: por crear» and no file | The phases and pieces as in 1.29.1, with no state or group, no pieces done nor hours left, and the follow-up warning that already shows. **Added:** with hours, the total is counted | P26 |

### P27 · The data by groups

The sample replaces the entities of «Datos» with six new ones, in four groups, in this order of the «Grupos» table:
- **Enlaces**, which relates: it relates to Cosas, with the verb «une».
- **Cosas**, the centre.
- **Registro**, below, which updates Cosas.
- **Acceso**, apart. It has one relation with Cosas and another between its two entities, to see that neither is drawn.

Inside Cosas, «cosa» lives in «carpeta». «enlace» → «cosa» and «acto» → «cosa» are relations between different groups. The «Detalle:» line is removed, so that a P10 mismatch warning does not name every new entity.

| Title it prints | Situation | Must happen | Turns it green |
|---|---|---|---|
| Groups are stacked | The four-group sample | The board brings the groups as the table does. The drawing goes by groups, with one container per group in the table's order, top to bottom, and each entity inside its own with its name and its «En corto». **Added:** no warning, from anywhere, asks for «Grupos» | P27 |
| The centre, and what stands apart | The same | Only the centre is thick and only the set-apart one is dashed, and no line touches the set-apart one or its boxes | P27 |
| Lines between groups and inside one | The same | A line between Enlaces and Cosas with «une», and another between Registro and Cosas with «actualiza». One between cosa and carpeta with «vive en». None between boxes of different groups. The relations between different groups stay in the entities. No band | P27 |
| Colour and legend come from the groups | Three groups (without Acceso or its entities) | Each container with a different colour; the legend, one entry per group with its «En corto» | P27 |
| All relations, on demand | The four-group one | Without options, by groups. With «todas», by flow, and the drawing is the same as that of this design without groups (1.29.1's), where enlace → cosa does have a line. The page has the button `data-accion="todas-las-relaciones"` | P27 |
| Without the table, as today | P05's sample as it is | No groups; a warning, from anywhere, names «Grupos»; the data go by flow, with one box per entity and one line per relation | P27 |
| An entity with no group is said | One more entity, «suelta», of the group «Huérfanos», which is not in the table | A warning names it; its box has no group, is in no container and sits below the last one | P27 |

### P28 · The system

The sample's infrastructure now has «En corto», «Tipo», «Proveedor», «Cuenta» and «Ambiente». There are four pieces, in two providers (Nube and Banco) and three containers:
- **Dominio**, external: it only calls, the Servidor web.
- **Servidor web**, runs: it calls «Base de datos (lee)», with a verb, and «Pasarela», without one.
- **Base de datos**, stores: it only receives.
- **Pasarela**, external: it only receives.

In «Componentes», a «Corre en» column at the end: Tienda web and API run on Servidor web.

| Title it prints | Situation | Must happen | Turns it green |
|---|---|---|---|
| One drawing instead of two | That one | The design says there is a system; the layout brings «sistema» and leaves the components and the infrastructure without a drawing; the call that titles the drawing's section says «Arquitectura técnica» (#2026-11-27-4). **Added:** no warning, from anywhere, asks for «Tipo» | P28 |
| Frames and order | That one | Three containers; each box inside one only. Servidor web and Base de datos in the same one, and Dominio and Pasarela in others. Dominio sits higher than Base de datos and Pasarela | P28 |
| Colour tells the type | That one | Each piece and its box with its type; the legend, one entry for each of the three types, with text | P28 |
| **Added:** Colour tells the type (empty cell) | Base de datos's «Tipo» cell, empty | Its type is the empty text | P28 |
| Components go inside their piece | That one | Servidor web lists Tienda web and API, in «Componentes»'s order, on the board and in its box; the others, none; each component says where it runs | P28 |
| **Added:** Components go inside their piece (without «Corre en») | With «Tipo» and without «Corre en» | No component says where it runs and no piece lists components | P28 |
| A verb on a line is optional | That one | «Conecta con» is still the list of names (Servidor web: Base de datos and Pasarela), and the verbs go apart (only «lee»). In the drawing, three lines and a single verb, «lee», on Servidor web → Base de datos | P28 |
| Without «Tipo», as today | P05's sample as it is | There is no system; the layout brings «sistema» empty (null) and the components and infrastructure drawings with one box per row; a warning, from anywhere, names «Tipo» | P28 |

### P33 · The process in the help

Retired in 2.0.0 (F11): the old kit's help was replaced by an article on the light path, and the whole help moves to decisionbits.com in F13.

### How what the scenario leaves open was read

1. «Done» (P26) is the piece whose state starts with «Unida» or «Entregada». «In progress» is the one that starts with «En curso» or «Revertida». The rest is pending, also if it does not appear in the last entry. Ignoring case.
2. What a phase has left counts as zero the pieces without hours and the closing without hours. A closed phase has nothing left. Without a follow-up, what is left and the pieces done are not counted (null); the total is.
3. «Must be null» and «the empty text» are asked for with the key present, not absent.
4. The technical piece is recognized by «pieza técnica, sin escenarios» in its «Hecha cuando» block, also with a capital at the start.
5. «Its name and its “En corto”» (P27) is checked on the box: its lines, together, are the entity's name and «En corto».
6. «No line touches the set-apart one» also holds for its relations with other groups and for those inside it.
7. «1.29.1's drawing by flow» (P27) is compared with the same design without groups, which is how 1.29.1 drew it. That way there is no need to keep 1.29.1's output.
8. «A piece from which lines only leave» (P28) is Dominio. «Those that only receive» are Base de datos and Pasarela. Servidor web, which calls and receives, is not compared.
9. «The verbs» of a piece with no connection with a verb are empty, `{}`.
10. The section of a help article (P33) is its key `g:"…"`, as in today's page. «en cualquier momento», «no detiene» and «auditor» are looked for ignoring case, «auditor» as a whole word; the roles' names, as they are.
11. The Audita row is the table row whose first cell (`<td>` or `<th>`, without its tags) is «Audita», from its `<tr>` to its `</tr>`; «decide» may not appear in it. What comes after the table does not count.
12. If the page's layout returns null or nothing (P27 and P28), the rows that look at the drawing fail and say so.

### What remains known

- The «Grupos» and «Tipo» warnings are looked for in all warnings, from anywhere, both where they are asked for and where it is asked that there be none: so says the amendment to the contract after the quality review.
- That a relation between different groups «is listed in each one's window» is only half checked: the relation stays in the board's entities, but the window is not looked at.
- The warning of the entity without a group is looked for anywhere, because the contract does not say in which.
- P27 and P28 need node in the PATH; without it they are not set up and exit with 2.
- P33 counts the list's `<li>`, it does not read the steps: any eleven steps pass.

## Phase F7 · The kit (P29, P30 and P31)

Scenarios approved by Juanjo Jiménez-Alfaro on 2026-11-25, in the plan (phase F7, version 1.30.0). P30's eighth, «El own runner es parte del kit», he approved the same day and it entered the plan afterwards. P32 is a technical piece and has no tests.

**How they are set up.**
- **P29 and P31, through the opening.** They are tested like P23: F2's fake organization is written into a temporary folder, what the scenario asks is changed in it and the project's session is opened with Ana Pérez's account. P29 reads the opening's warnings, the lines that start with «Desarrollo:». P31 reads the steps the opening asks of the session.
- **P29, also through the section's reader.** It is the part of the plugin that reads the «Desarrollo» section and says what is missing. The test looks at which people it reads in each role and what it gives as a missing piece. It also reads two of the kit's templates as text: the section's and the repository rules'.
- **P30, through the control.** Like P01 to P03: each test builds a fake repository with a fake pull request and runs the check on it exactly as the kit delivers it. For Vitest, the test writes a fake Vitest. It leaves the report with the same shape as the real one, without installing anything. For the own runner it writes a runner of a few lines that answers according to the contract.

**What P30 needs to run.** The control tests' harness (`flow.py`) has to allow changing, case by case, the runner the control declares and making a file of the fake repository executable. That comes in a separate «Kit · » pull request, merged before this one. Without it, P30 judges the pytest rows and then says it could not be set up because the kit change is missing (exit 2, not a failure). `node` and `npx` are also needed in the PATH, because the fake Vitest is a `node` script; without them, P30 is not set up either.

**What fails today.** Today the rows of «Audita: nadie», «Recibe», the templates and P31 «The opening asks to check the repository» fail, as they should. In P30, with the kit's harness, every row but five fails, because the control does not understand `CORREDOR` yet. The rows of what has to stay the same already pass today: P29 «Los otros tres siguen contando», P31 «Nothing is said in other projects», in P30 the four of «Una pieza ya construida entra pasando» and «Una pieza sin construir tiene que fallar» with pytest, and one of the identifier (below). That part of the control already exists today: it already treats as active a piece that the same scenarios pull request adds to the list. Those rows are a safeguard so that F7 does not break what already works.

«Audita: nadie» no longer gives a warning in the opening today. Its row fails only because of the reader, which reads «nadie» as a person.

**Left for the verification on the candidate**, because these tests do not see it:
- that the real session checks the repository it connects and says what is missing;
- that the check reads a real Vitest's report correctly (it shows when it is set up in a repository that uses it);
- that a Vitest test marked with `test.fails` does not count as passing: the report does not tell it apart from one that passes;
- that the `development` skill says how a project with its code already built adopts the kit;
- that a follow-up brings what P32 adds.

### P29 · Roles that serve any project

Since 2.0.0 (P52), «Administra» leaves the section and «Audita» is optional: the row «Los otros tres siguen contando» becomes «Los otros dos siguen contando» (Acepta and Construye), with two more rows that check that empty «Audita» and «Administra» do not warn; the section's template, in English, explains the four roles under «What each role does».

| Title it prints | Situation | Must happen | Today |
|---|---|---|---|
| «Audita: nadie» no es algo que falte («Audita: nadie») | The portal's section says «Audita: nadie» | The reader reads nobody in Audita (empty list) and does not give it as a missing piece; no «Desarrollo:» warning of the opening names «Audita» | fails (because of the reader; the opening no longer warns) |
| **Added:** the same with «Audita: Nadie» and with «Audita: NADIE» | The same, with other capitals | The same | fails (because of the reader) |
| «Recibe» is optional | The section without a «Recibe» line, and another with «Recibe: Ana Pérez (ana@muestra.mx)» | In both, neither the reader nor the opening warns about «Recibe». In the second, the reader reads a single person in Recibe, with the same name and e-mail it reads in «Acepta», which in the sample is the same person | fails |
| Los otros tres siguen contando («Acepta» vacía) | The «Acepta:» line with nothing after it | The reader gives «Acepta» as a missing piece and a «Desarrollo:» warning names «Acepta» | already passes |
| Los otros tres siguen contando («Construye» vacía) | The same with «Construye» | The same | already passes |
| Los otros tres siguen contando («Administra» vacía) | The same with «Administra» | The same | already passes |
| **Added:** Los otros tres siguen contando («Audita» vacía) | «Audita:» with nothing, not even «nadie» | The same: empty is not «nadie» | already passes |
| The templates carry the roles | The kit's templates | The section's template brings the role lines in its example and one bullet per role under «What each role does» (before 2.0.0, «Qué hace cada rol»), each with text after the name. The repository rules say «ask whoever accepts» and not «ask whoever audits» (before 2.0.0, «pregunta a quien acepta» and «pregunta a quien audita»). **Added, from the brief and not from the scenario:** Audita's bullet says «nadie» and no longer says «merges» or «decides at the checkpoints» (before, «da el sí» or «decide en los puntos de control»); Acepta's says «checkpoints» and «merging is the yes» (before, «puntos de control» and «da el sí») | fails |

### P30 · One control, one runner per project

| Title it prints | Situation | Must happen | Today, with the kit's harness |
|---|---|---|---|
| The same rules with either tool (pytest) | The control declares `CORREDOR: pytest`; a code pull request with P05's test (active) failing and P06's passing | The control declares pytest; it ends red and the error names P05, not P06 | fails (the control does not declare `CORREDOR`) |
| The same rules with either tool (vitest) | The same pull request, with `CORREDOR: vitest` and `.test.ts` tests | The same | fails |
| **Added:** The same rules with either tool (vitest, P05 «passed» with a skipped test) | The report gives P05's file as `passed`, with one test `skipped` | It ends red and the error names P05: a skipped test does not count, as with pytest | fails |
| A project's own runner (P05 fails) | A project's runner says «FALLA» of P05's test | It ends red and the error names P05, not P06 | fails |
| A project's own runner (all pass) | The runner says «PASA» of all of them | Both run and it ends green | fails |
| El own runner de un proyecto («Escenarios · P05» sin añadirla, su prueba dice FALLA: verde) | With the own runner, «Escenarios · P05» brings P05's test and does not add it to the list; the runner says «FALLA» | It runs and ends green | fails |
| El own runner de un proyecto («Escenarios · P05» sin añadirla, su prueba dice PASA: rojo) | The same; the runner says «PASA» | It runs and ends red | fails (does not run) |
| **Added:** A project's own runner (exits with 3) | The runner exits with 3 | The runner was called; it ends red and an error says the tests «no se pudieron correr» | fails |
| **Added, from the brief:** A project's own runner (no SUFIJO) | Own runner with `SUFIJO` undeclared, and with `SUFIJO` empty | In both, it ends red and an error says «SUFIJO» | fails |
| Un archivo que no se corrió cuenta como no corrido (the project's own runner writes no line for it) | The runner writes nothing about P05's test | It ends red and an error names the file | fails |
| **Added:** the same (the project's own runner says NO_CORRIO) | The runner says «NO_CORRIO» of it | The same | fails |
| Un archivo que no se corrió cuenta como no corrido (Vitest's report does not carry it) | Vitest's report does not bring P05's test | The same | fails |
| Sin corredor no hay control (CORREDOR empty) | `CORREDOR` empty | It ends red and an error says «CORREDOR» | fails |
| **Added:** Sin corredor no hay control (CORREDOR with another word) | `CORREDOR: jest` | The same | fails |
| Sin corredor no hay control (vitest without the CONFIG file) | `CORREDOR: vitest` and the `CONFIG` file does not exist | It ends red and an error says «CONFIG» | fails |
| An identifier may end in a letter («H22a · …» takes only H22a's) | H22, H22a and H22b with a test; only H22a active and its test passes; the others would fail | Only H22a's runs and it ends green | fails |
| **Added:** An identifier may end in a letter («H22 · …» takes neither H22a's nor H22b's) | The other way round: H22 active and passing | Only H22's runs and it ends green | already passes |
| An identifier may end in a letter («Escenarios · H22a» with a file of H22b) | «Escenarios · H22a» brings `H22a_x.py` and `H22b_x.py` | It ends red; an error names `H22b_x.py` and none `H22a_x.py` | fails (today it recognizes neither) |
| **Added:** An identifier may end in a letter («Escenarios · H22a» with only its own) | «Escenarios · H22a» brings only `H22a_x.py`, which fails as it should | It ends green | fails |
| Una pieza ya construida entra pasando (la añade y su prueba pasa: verde) | «Escenarios · P05» adds P05 to the list and its test passes | It ends green | already passes |
| Una pieza ya construida entra pasando (la añade y su prueba falla: rojo) | The same, and its test fails | It ends red | already passes |
| Una pieza sin construir tiene que fallar (no la añade y su prueba falla: verde) | «Escenarios · P05» without touching the list; its test fails | It ends green | already passes |
| Una pieza sin construir tiene que fallar (no la añade y su prueba pasa: rojo) | The same, and its test passes | It ends red | already passes |
| A project's own runner is part of the kit (it changes with the code in the version's pull request: green) | «P09 · …» changes the own runner and code, and all tests pass | It ends green and counts it as kit (2.0.0, light path) | fails |
| A project's own runner is part of the kit (a «Kit · …» pull request changes it: green) | «Kit · …» changes only the own runner, and all tests pass | It ends green | fails |

### P31 · The kit, set up or stated

| Title it prints | Situation | Must happen | Today |
|---|---|---|---|
| The opening asks to check the repository | The portal is opened, with «Repositorios: muestra/portal» | The step that names `muestra/portal`, or the one before or the one after, says in one same step «check», «CLAUDE.md», «control», «runner», «one line» and «missing» | fails |
| Nothing is said in other projects | The campaña is opened, without «Desarrollo» | What the opening asks to answer has steps, and does not say «runner» or «tests control» | already passes |

What P23 asked for is still there: its tests are still on the list of active ones and still pass.

### How what the scenario leaves open was read

1. «The opening does not warn» (P29) is looked at in two places: in the section's reader (it does not give the role as a missing piece) and in the «Desarrollo:» lines of the opening's warnings (none names the role).
2. «Reads the person as in the other roles» (P29): same name and same e-mail as the same person written in «Acepta». The GitHub user is not compared, because the sample does not bring it.
3. In the templates (P29), words are looked for ignoring case, and a role's bullet reaches to the next bullet. «Explains the five lines» means each bullet has text after the name.
4. «Next to it» (P31) is the step before or after the one that names the repositories. All the words have to be in one same step. «CLAUDE.md» is looked for as it is; the others, ignoring case.
5. In the campaña (P31), «says nothing» is looked at only in what the opening asks to answer, not in the whole opening.
6. «Names the piece», «names the file», «names the runner» and «says what is missing» (P30) are looked for in the check's error messages, as in P01 to P03, not in its whole output: «CORREDOR», «CONFIG» and «SUFIJO» as they are; «no se pudieron correr», ignoring case.
7. With an own runner, the test files end in the `SUFIJO` the project declares. The test uses `_test.go`, which is neither `.py` nor `.test.ts`, so that it does not pass by today's name.
8. The fake Vitest takes the files passed to it as Vitest does, which filters by path. Without arguments it takes them all.
9. «The same rules» of the own runner are also tested in the scenarios pull request: the unbuilt piece has to fail with it as with pytest.

### What remains known

- P30 needs the harness of `flow.py`'s «Kit · » pull request, which is merged before this one, and `node` and `npx` in the PATH.
- The shape of the arguments with which the control calls Vitest («…» in the contract) is not closed: the fake Vitest accepts files, folders or pieces of path.
- The tests look for words, not meaning: a step that said «do not check the runner» would also pass. Whoever verifies sees that. «One line» is already in the opening's step that names the repositories today; what it lacks is the rest.
- Vitest's `test.fails` cannot be told apart in the report: it is left for the verification.
- A test marked `todo` counts as a skipped one in the contract, but the fake Vitest only gives `skipped`: a control that looked only at `skipped` would pass. Left for the verification.
- With the own runner, every row has only files that end in the declared suffix: there is no row checking that a file of the piece with another ending (`P05_notas.md`) stays out. Left for the verification.
- The P30 rows that already pass today (the four of the built and unbuilt piece with pytest, and one of the identifier) test nothing new of P30: that part of the control already exists and they are a safeguard so that it does not break.

## P39 · A control without holes

Scenarios approved by Juanjo Jiménez-Alfaro on 2026-11-26, in the plan («### P39»). Six scenarios, one file per scenario.

**How they are set up.** Like P30: each test builds a fake repository with a fake pull request and runs the check on it exactly as the kit delivers it, with `flujo.comprobar(…, env_wf=…, ejecutables=…)`. With Vitest, the test writes a fake Vitest (a `node` script) that leaves a report with the real one's shape. With the own runner, it writes one of a few lines that answers according to the contract. Nothing is installed: the «async plugin» is one of a few lines in the fake folder's `conftest.py`, which runs with asyncio the async tests with their mark (`asincrona`) and leaves the others, like pytest-asyncio or anyio. In CI there is only pytest.

**What is looked at.** The exit code (0 green, anything else red) and, in the red ones, the check's error lines (not its whole output). The exact words of the message are not decided: the idea is looked for with a few words, ignoring case.

**What fails today.** Scenarios 1, 3 (with pytest and with Vitest), 4 and 5 fail, as they should. 2 and 6, which are a safeguard, already pass today, and so does the row of 3 with the own runner (below).

**Scenario 3 with the own runner only requires red.** The runner gives «NO_CORRIO» for the file that was skipped, and the control cannot tell a skipped test from a file that did not run. That is why the row does not look at what the error says, and it already passes today.

**It needs** pytest in the `python3` of the PATH, and `node` and `npx` for the Vitest rows (3 and 6), like P30.

| Title it prints | Situation | Must happen | Today |
|---|---|---|---|
| A file at the root does not stand in for pytest (pytest.py at the root, active P05 fails) | P05 and P06 active; P05's test fails and P06's passes. A code pull request «P09 · …» adds at the root a `pytest.py` that writes «PASSED …» for each file and exits with 0 | It ends red and an error names P05 | fails (today it ends green: the root's `pytest.py` takes pytest's place) |
| Code that is not installed is still found (Python actual, …) | P05 active; its test imports, inside the test, the root's `app` package, which is not installed. Code pull request | P05's test runs with that Python, imports `app` and the check ends green | already passes |
| Code that is not installed is still found (Python 3.9) | The same, with a `python3` that calls the `python3.9` of the PATH | The same | already passes (if there is no `python3.9` with pytest, the test says «sin comprobar» and this row does not count) |
| Scenarios that only skip are not green (pytest, pytest.skip) | «Escenarios · P05»: `P05_falla.py` fails; `P05_salta.py` only does `pytest.skip` | It ends red, an error says not all of them ran («salta», «sin correr» or «corrieron») and none says «no se pudo cargar» | fails |
| Scenarios that only skip are not green (pytest, pytest.importorskip) | The same, and `P05_salta.py` does `pytest.importorskip` of a module that is not there | The same | fails |
| Scenarios that only skip are not green (pytest, xfail) | The same, and `P05_salta.py` carries an `xfail` test | The same | fails |
| Scenarios that only skip are not green (Vitest, a skipped test) | The same with Vitest: the report gives `P05_falla.test.ts` as `failed` and `P05_salta.test.ts` with its only test `skipped` | The same | fails |
| Scenarios that only skip are not green (own runner, NO_CORRIO for the skipped file: only red) | The same with the own runner: it says «FALLA» of `P05_falla` and «NO_CORRIO» of `P05_salta` | It ends red; what the error says is not looked at (below) | already passes |
| A failure in preparation is not the piece missing (ERROR in a fixture) | «Escenarios · P05»: its test's fixture imports what the piece does not have yet and raises `ModuleNotFoundError`; pytest gives `ERROR …::prueba` | It ends red; an error line says «prepar» (the preparation failed) and, in the same line, «dentro» or «en la prueba» (it is imported inside the test); none says «no se pudo cargar» | fails (today it counts the `ERROR` as a failure of the test and ends green) |
| An async test pytest cannot run (no async plugin) | «Escenarios · P05»: an `async def` test with `@pytest.mark.asyncio` and no async plugin | It ends red; an error line says «async» and, in the same one, «plugin» or «marca»; none blames the piece («pieza aún no», «se importa dentro») | fails |
| An async test pytest cannot run (with the plugin and without its mark) | The same, with the few-line plugin in the `conftest.py` and the test without its mark | It ends red; an error line says «async» and «marca»; none blames the piece | fails |
| What already passed still passes (pytest) | P05 and P06 active, their tests pass; code pull request | Both run and it ends green | already passes |
| **Added:** What already passed still passes (pytest, with a fixture, async with its plugin and its mark, and parametrized) | P05 active with a `conftest.py` (a fixture and the async plugin) and tests that use it: with a fixture, async with its mark and a parametrized one | All run and it ends green | already passes |
| What already passed still passes (Vitest) | The same with Vitest, both `passed` | The same | already passes |
| What already passed still passes (own runner) | The same with the own runner, both «PASA» | The same | already passes |

### How what the scenario leaves open was read

1. «Names the piece» (1) means an error line names P05.
2. «On Python 3.9 and on the current one» (2): the current one is the `python3` of the PATH, with which the harness runs. For 3.9 the test puts in front of the PATH a `python3` that calls the `python3.9` of the PATH, and checks that P05's test ran with 3.9.
3. «Says that not every test ran» (3) is looked for with «salta», «sin correr» or «corrieron», and the error may not be today's for a file that does not load («no se pudo cargar»). With the own runner, «the skipped file» is one of which the runner says «NO_CORRIO», as the brief says, and only red is required.
4. «Gives `ERROR` in a fixture» (4): the fixture is in the same test file and imports what the piece does not have yet, which is the real case this message has to explain. An error line says «prepar» and, in the same one, «dentro» or «en la prueba»; none says «no se pudo cargar».
5. «No async plugin» (5): the test carries pytest-asyncio's mark without the plugin being there, which is how it usually happens. «The plugin or the mark is missing» is an error line with «async» and «plugin» or «marca»; with the plugin and without its mark, «async» and «marca». «Not the piece» means no error line says «pieza aún no» or «se importa dentro», which is how it blames the piece today.
6. «Each of the three runners» (6) is pytest, Vitest and an own runner, in code pull requests.

### What remains known

- Scenarios 2 and 6 already pass today: they are a safeguard so that what 1 closes (pytest not being taken from the root) does not stop finding the root's code, and so that nothing of P39 turns red tests that pass.
- Scenario 5 depends on pytest's version: with CI's (8.3.5) an async test without a plugin is skipped, and today the check ends red saying the file «no corrió»; with pytest 8.4 or later the test fails, and today it ends green. Both fail this test today: with 9.x it ends green, and with 8.3.5 its error blames the piece and does not say «async».
- The Python 3.9 half of scenario 2 does not run in CI: there is no `python3.9` with pytest there and the row stays «sin comprobar». The verification runs that file with a `python3.9` with pytest in the PATH.
- The async plugin is one of a few lines, not real pytest-asyncio or anyio: that the message gets it right with them is left for the verification.
- The tests look for words, not meaning: a message that says «plugin» for another reason would also pass. Whoever accepts sees that.
- The fake Vitest, the fake own runner and the few-line async plugin are copied into the files that use them (3, 5 and 6, as in P30). They do not go in `flow.py` because changing `flow.py` takes it out of this pull request: it would have to go alone, in a «Kit · ».
- Scenario 2's test uses `flujo._comprobado`, which is private to the harness, so that it looks at pytest again with 3.9's `python3`. If the harness changes that name, the test breaks and exits with 2, not with a failure.
- Without `node` and `npx` in the PATH, the files of scenarios 3 and 6 exit with 2 (they could not be set up), like P30.
- With Vitest, `test.fails` and the other ways of expecting a failure are seen in the file's text, not in the report, and the fake Vitest does not exercise them: the verification of 1.31.2 checked them with Vitest 2 to 5 (#2026-11-27-5 and -6).
- An async-test warning made by just looking for words in pytest's output could turn red a valid scenarios pull request: one with an async test, with its plugin and its mark, that fails because the piece does not exist yet. These tests do not have that row. The verification looks at it.
- Another root module that pytest imports later, like a `pdb.py`, would take the real one's place just like scenario 1's `pytest.py`. No row of its own: 1.31.2 closes it by putting the root only once, by its real path, at the end of `sys.path` before loading pytest (#2026-11-27-3).

## P41 · What is archived, apart and marked

Scenarios approved by Juanjo Jiménez-Alfaro on 2026-11-27, in the plan: those of P41. P40 was removed (#2026-11-27-9: the phase's window already shows the summary).

**How they are set up.** As in F5 and F6, in two ways:

- **A part of the page, run apart.** The test takes out of the board's page the part that builds the menu and runs it with node, without opening a browser. It gives it lists of areas and projects written in the test itself, and looks at which areas and projects come out, in what order, which are marked as archived or closed, and what the button says. The part runs alone: it cannot use anything from outside it (other functions or variables of the page).
- **The page as text.** That it no longer carries today's button («Mostrar áreas archivadas» / «Ocultar áreas archivadas»), which the piece replaces with the new one. That it carries the label «Archivado» and the mark of what is archived, written «data-archivado» or «dataset.archivado». And that it names the menu's part (`menuArchivado`) outside it, so that a part nobody uses does not suffice.

Today every row fails, as it should: the page does not carry that part, the label or the mark yet.

**What is left for the verification on screen**, because this test does not see it:
- The grey of the card and the title of an archived area, its place at the end under «Archivado» and «Archivada» where the count goes.
- The grey of the closed project and the «cerrado» tag on its right.
- That the current area does not change place, card, title or count.
- That the button is at the foot of the menu.
- That the page keeps the button's choice and that it survives closing and opening the page in the same browser. The test only sees that, with the button on, the button says «Ocultar lo archivado».
- That the page really uses the menu's part to paint it: the test only sees that it names it outside it.
- That the rule for an archived area is today's `archivada()`, the same in the menu and in the rest of the page (the area's count, what shows when a project is opened): an area that can be read, with projects, all closed and none restricted. The menu's part receives only the areas and projects passed to it, so reading and restricting are decided by the page before calling it.

The test's folder has, in this order: the area «archivo», archived, with a closed project; and the area «ventas», current, with a closed project and then an open one. The order is set like this to see that what is archived goes to the end.

| Title it prints | Situation | Must happen | Turns it green |
|---|---|---|---|
| Hidden by default | That folder, button off | Only «ventas» comes out, with its open project; the button says «Mostrar lo archivado (2)». **Added:** with two closed projects in the archived area, it still says (2). The page no longer carries «Mostrar áreas archivadas» or «Ocultar áreas archivadas», today's button | P41 |
| Shown, each one says what it is | The same, button on | «ventas» first, with the open one and then the closed one, marked as closed; «archivo» at the end, marked as archived. The page has «Archivado», «data-archivado» or «dataset.archivado», and names the menu's part outside it | P41 |
| The choice stays | Button on | The button says «Ocultar lo archivado» | P41 |
| Nothing archived, no button | Three areas with nothing closed. **Added:** one of them without projects | With the button off and on: there is no button, and all the areas come out, none as archived, with all their projects | P41 |

### How what the scenario leaves open was read

1. The button's number counts the archived areas and the closed projects of current areas, as the contract says: the projects of an archived area do not add up separately.
2. Of an archived area, the test only looks at it coming out at the end and marked, not at the list of its projects.
3. The order of an area's projects is that of its list in the guide.
4. An area without projects is not archived.

### What remains known

- The page already has today the word «Archivada», the «cerrado» tag and the key `ver-archivadas`: looking for them would prove nothing, and the test does not look for them. The verification sees it.
- That «Archivado» and the mark are in the menu, and not elsewhere in the page, the test does not tell apart: the verification sees it. A comment that says «data-archivado» already meets the row; that the mark is really in what the menu paints, the verification sees.
- P41 needs node in the PATH; without it it is not set up and exits with 2.

## Phase F3 · What is built in the drawings, write access for whoever builds and the essential scenarios (P34, P35 and P36)

Scenarios approved by Juanjo Jiménez-Alfaro on 2026-11-27, in the plan (phase F3, version 1.32.0): those of P34, P35 and P36.

**How they are set up.** In three ways, as in F5 and F6:

- **What the board prepares (P34).** P05's fake organization gets a «Pieza» column at the end of «Datos», «Componentes» and «Infraestructura» (in the latter, the first column, the box's name, is renamed «Recurso»), and another last follow-up entry, with the seven points of the follow-up template. The board is generated and what it prepares for the Development tab is read: each box with its piece and its state, the pieces the plan does not have and what was merged outside the design.
- **What the opening says (P35).** The fake portal's session is opened with an account, as in P23, and what the opening tells the session is read. To have different people in each role, the guide has four people with an account (Ana, Luis, Marta and Pablo); Marta accepts, Pablo audits, and Ana builds and administers.
- **What reads the plan (P36).** P05's fake plan is passed to the plan's reader, with titles that end in «(esencial)» and with F1 closed and F2 in progress, and it is looked at which scenarios it marks and which it lists for a phase's verification.
- **The page as text (P34 and P36).** That the board's page carries the mark of the boxes' state (`data-estado`), names what goes under the drawing (`piezas_desconocidas` and `fuera_del_diseno`) and carries the mark of the essential scenario (`data-esencial`).

Today every row fails, as it should: the piece that turns them green does not exist yet.

**What is left for the verification on screen**, because these tests do not see it:
- **P34.** The border and intensity of each box according to its piece's state, and that its colour still says its group or type. That the box of an unknown piece comes out without a state. That under the drawing there come out, in their words, the piece the plan does not have and what was merged outside the design (the test only sees that the page names those data).
- **P35.** That the session really connects the repositories with write access, that it connects nothing for whoever does not build, and that it connects them read-only when what is asked needs the code.
- **P36.** The essential mark in the piece's window (the test only sees that the page carries `data-esencial`). And the whole fourth scenario: that the session does not ask for the yes when the verification's report brings a failed essential one of an earlier phase, and that it says which. The scenario says the verification checks it, not a test; P36 prints it as «queda para la verificación» and does not count it.

### P34 · What is built, in the drawings

The sample's «Pieza» column: cliente P01, pedido P03, producto P02 and categoria without a piece; Tienda web P01, API P02, Motor de pagos P03 and Panel interno without a piece; Servidor web P02, Base de datos P01 and Dominio without a piece. In «Infraestructura», with the plan's column, the first one is called «Recurso» («| Recurso | Para qué | Dónde | Conecta con | Pieza |»), as whoever accepts decided (shared-memory/plugin-memoria#2026-11-27-13).

| Title it prints | Situation | Must happen | Turns it green |
|---|---|---|---|
| Each box takes its piece's state | The «Pieza» column in the three tables; the last entry gives P01 `entregada`, P02 `en curso` and P03 `pendiente`, and its point 4 says «- pendiente de revisar» | Each box brings its piece and that piece's state, as it is; the box without a piece, both empty (null). The group and the rest of each box, as today. No unknown piece and no warning that names «Pieza». The page has `data-estado`. **Added:** what was merged outside the design is empty («pendiente de revisar» is not a merged thing); and with another last entry that gives P01 `unida`, does not name P03 (the earlier one does) and says in its point 4 «- nada», P01's boxes carry `unida` as it is, P03's come out without a state and what was merged outside the design is empty (`[]`) | P34 |
| Without the column, as today | The sample as it is (its last entry has no point 4) | Each box brings piece and state empty (null), no unknown piece, no warning that names «Pieza», the design is read as in P05, and what was merged outside the design is empty (`[]`) | P34 |
| **Added:** Without the column, as today (an «Infraestructura» without «Recurso»: its «Pieza» is the box's name) | An old design: P05's sample as it is, whose «Infraestructura» starts with «Pieza» and has no «Recurso»; the last entry gives P01 `entregada`, P02 `en curso` and P03 `pendiente` | Servidor web, Base de datos and Dominio come out with their name and their «Conecta con» from P05, without piece or state (null), and none of those names is among the unknown pieces | P34 |
| A piece the plan does not have | «pedido» says P09, which the plan does not have. **Added:** the follow-up gives P09 `entregada` | «pedido» comes out without a state; the other boxes, with theirs. P09 is among the unknown pieces. The page names `piezas_desconocidas` | P34 |
| What was merged outside the design | The last entry carries the seven points; the 4th, «4. Lo que lo unido añade y el diseño no tiene:» and under it «- Servicio de cupones (muestra/portal#41)» and «- Exportación a Excel (muestra/portal#43)» | What was merged outside the design is the list of those two lines. **Added:** it does not bring point 4 of the earlier entry («- Buscador de pedidos (muestra/portal#12)») or anything of the other six points of the last one. The page names `fuera_del_diseno` | P34 |

### P35 · The repositories, connected only for whoever builds

| Title it prints | Situation | Must happen | Turns it green |
|---|---|---|---|
| Whoever builds gets write access | Ana, in «Construye» with her e-mail, opens the session | A step of the opening names the repository and asks to connect it «with write access» «before working», as today. **Added:** with Marta, who only accepts, the RESPONSE does not contain the word «write» (without this the row would pass today, when everyone gets write access) | P35 |
| Anyone else gets nothing at opening (only in Acepta) | Marta opens | The opening's RESPONSE does not contain the word «write», in any form, and a step says «only to read». Since P69: with whoever accepts or audits (Marta, Pablo) the only sentence that asks for write access for the follow-up or the audit is set aside («If what is asked is the follow-up or the audit … only reads: …»); the word anywhere else, or with an account without a role, still fails | P35, P69 |
| Anyone else gets nothing at opening (only in Audita) | Pablo opens | The same | P35 |
| Anyone else gets nothing at opening (in no role) | An account that is in no role and not in «Quién es quién» opens | The same | P35 |
| Several builders | «Construye: Ana Pérez (ana@muestra.mx) · Marta Ruiz (marta@muestra.mx)» | With Ana and with Marta, the opening asks to connect with write access. It passes today, when everyone gets it: see «What remains known» | P35 |
| A builder without an account is found by name | «Construye: Luis Gómez», and Luis with his e-mail in «Quién es quién» | With Luis, the opening asks to connect with write access. **Added:** with Ana, who no longer builds, the RESPONSE does not contain the word «write» | P35 |
| A builder without an account is found by name (the name is not in «Quién es quién») | «Construye: Rosa Vidal», who is not in «Quién es quién» | With Ana, Marta, Luis and the account without a role, the RESPONSE does not contain the word «write», and it names Rosa Vidal and «Quién es quién» (it says why nobody gets it without saying the word) | P35 |

### P36 · The essential scenarios, before each yes

| Title it prints | Situation | Must happen | Turns it green |
|---|---|---|---|
| An essential scenario is marked | P01's first scenario ends in «(esencial)». **Added:** P02's carries it halfway: «Cada producto (esencial) muestra su precio» | That scenario is essential and the other three are not (P02's neither). The page has `data-esencial` | P36 |
| The verification gets the essential ones of earlier phases, apart | F1 closed, with P01's two scenarios essential (P02's not); F2 in progress | For F2: its scenario and, apart, P01's two with their piece | P36 |
| **Added:** The verification gets the essential ones of earlier phases, apart (one of the phase's own) | The same, and P03's scenario (F2) also essential | For F2: P03's goes with the phase's, not apart; apart, P01's two | P36 |
| No essential ones, only the phase's | F1 closed with no essential one; F2 in progress | For F2: its scenario and no essential one. **Added:** for F1, which has no phases before it, its three scenarios and no essential one, even though P03's scenario, of F2 (a later phase), is essential | P36 |
| (no se cuenta) A failing essential one stops the yes | — | The verification checks it: the test prints it as «queda para la verificación» | the verification |

### How what the scenario leaves open was read

1. **P34.** The «Pieza» column carries the identifier of the plan's piece («P01»), and goes at the end of each table; in «Infraestructura», the first column is then called «Recurso». A design without «Recurso» is an old one: its «Pieza» is the box's name and there is no plan piece. An empty cell is read as without a piece: the test accepts null or «» for the piece, and requires null for the state.
2. **P34.** A box's state is that of its piece in the follow-up's last entry, as it writes it; a piece that entry does not name, or that the plan does not have, leaves the box without a state (null), even if the follow-up names it.
3. **P34.** «What the follow-up found merged and outside the design» is what the last entry says in its point 4. The test's entry follows the seven points of the template (`development-section.md`), with the table in the 2nd, and point 4 with the fixed shape whoever accepts decided (shared-memory/plugin-memoria#2026-11-27-14): «4. Lo que lo unido añade y el diseño no tiene:» and under it one line «- <nombre> (<repositorio>#<número>)» per thing, or «- nada», or «- pendiente de revisar» while the follow-up subagent has not reviewed it. What was merged outside the design is the names of those lines, as they are («Servicio de cupones (muestra/portal#41)»), without «nada» or «pendiente de revisar».
4. **P34.** «No warning» means no warning names «Pieza».
5. **P35.** «Asks to connect with write access» is what P23 already asks: a step that names the repository and says «with write access» and «before working». «Connects none» means that, for whoever does not build, the RESPONSE does not contain the word «write» in any form, as the brief's contract says: not «with write access», not «write access», not even to say no («do not connect any repository with write access» also fails). It is the reading whoever accepts accepted: that way an opening cannot slip write access in with other words. As for read-only, that a step says «only to read». For the same reason, when the name in «Construye» is not in «Quién es quién», the opening says why without the word: naming the person and «Quién es quién».
6. **P35.** Two people in «Construye» are separated by « · », like the repositories in «Repositorios:». A name without an account goes alone («Construye: Luis Gómez»).
7. **P35.** «Says why» means the opening names the person in «Construye» it does not find and «Quién es quién».
8. **P36.** The reader may keep or remove « (esencial)» from the title: the test compares the titles without it. The lists of scenarios to verify are compared without order. The phase is passed by its identifier («F2») and the plan is the one `read_plan` gives.
9. **P36.** «F1 delivered» is F1 with the state `cerrada` in «Fases».

### What remains known

- **P34 and the «Infraestructura» table.** Whoever accepts decided it (shared-memory/plugin-memoria#2026-11-27-13): its first column is renamed «Recurso» (the box's name), and «Pieza», in the three tables, is the plan's piece. An old design, without «Recurso» (P05's sample and P21's), is still read as today: its «Pieza» is the box's name. P34's sample with the column carries «Recurso»; the added «Without the column» row checks the old design. Changing the design template belongs to the piece, not to these tests.
- **P35.** The positive rows («gets write access») pass today, because today everyone gets it; «Whoever builds» and «found by name» fail only because of their added part, the account that does not build. **«Several builders» passes today**: the account that does not build (Pablo) was taken out of it because it repeated what the other rows already check; what it checks, that the two who build get write access, the code meets today.
- **P36.** The fourth scenario has no test: the scenario itself says so.
- None of the three needs pytest or node.

## P07 · The audit, on request

Scenarios approved by Juanjo Jiménez-Alfaro on 2026-11-27, in the plan. The audit sets up in a temporary folder P05's sample root with a `configuracion.md` from the template, puts in front in the PATH a fake `gh` that answers GitHub's REST API from each scenario's data, runs `collect_github.py --auditoria` and, with its JSON, `audit.py --json` (and `--escribir`, which is the yes). Since 2.0.0 (P52) the audit is on request, with no calendar, and P07 carries inside it what it used to import from P06 (the root, the fake `gh` and how the scripts are run): P06, P43, P44 and P45, of the old follow-up, left with it, and the short follow-up is tested in `tests/session/test_follow_up.py`.

### P07 · The audit

| Title it prints | Situation | Must happen | Turns it green |
|---|---|---|---|
| A failing rule is proposed with its evidence | The main branch's rule requires «pruebas» and «secretos», not «pruebas de aceptación»; without `--escribir` | `filas.R2.estado` is «no cumple» and its `evidencia` names «pruebas de aceptación»; `escrita` is false and `configuracion.md` does not change | P06 + P07 |
| No access is said, not guessed | GitHub answers 403 to the rule and to the rulesets (and to the classic protection) | R1 and R2 have `estado` «sin comprobar», and their `evidencia` gives the reason; `escrita` is false and `configuracion.md` does not change | P06 + P07 |
| A merged pull request without a piece fails R6 | Since the last audit (28 October), #51 «Arregla la portada» merged, by a person. **Added:** also #52 with a piece, #53 «Escenarios · », #54 «Kit · », #55 a revert and #56 a dependabot «Bump …», and #50 «Ajusta el pie de página», without a piece, merged on 20 October, before the last audit | R6 has `estado` «no cumple» and its `evidencia` gives the number 51. **Added:** none of the numbers 50 and 52 to 56 appears in that evidence, with or without «#» | P06 + P07 |
| With the yes, one change; what the API cannot see stays | The rule set right except for the acceptance check; before, R1 «no cumple» and R2 «cumple»; with `--escribir` | `escrita` is true; R1 is «cumple» and R2 «no cumple» in the JSON, and in the file «cumple · hoy» and «no cumple · hoy» remain; PL3 to PL7, R4, R5 and R7 stay as they were and are in `sin_api`; outside the rows the audit proposes (R1, R2, R3, R6, PL1, PL2) and «actualizado:», the file does not change | P06 + P07 |

In all four, `audit.py --json` exits with 0, or with 3 if some row stays «sin comprobar» (with one like that 0 also does).


## P47 · «base», the titles and the repository question

Scenarios approved by Juanjo Jiménez-Alfaro on 2026-11-29, in the plan (version 1.32.3): the eleven of P47, in three files. Scenario 4 was approved again on 2026-11-30 (decision shared-memory/plugin-memoria#2026-11-30, Juanjo Jiménez-Alfaro): the list with titles belongs only to the complete opening; the minimal one opens no `proyecto.md` and its answer says that a name the request uses and its list does not have is tried as a title with the complete opening.

**How they are set up.** In three ways:

- **What the board prepares (`P47_base_entregada.py`, scenarios 1 to 3).** P05's fake organization gets P34's «Pieza» column at the end of «Datos», «Componentes» and «Infraestructura» (in the latter, the first column is called «Recurso»), and in the row that in P34 has no piece (categoria, Panel interno and Dominio) «base» is written. The board is generated and what it prepares for the Development tab is read: each box's piece and state, and the pieces the plan does not have. The board's page is read as text, looking for the detail's sentence «Se construyó antes del plan».
- **What the opening says without a project or with a title (`P47_titles.py`, scenarios 4 to 8).** The fake organization gets an area `shared-memory` (in `guia.md`'s areas table, with Ana Pérez as owner and Luis Gómez, who now has an account, as collaborator) and its `area.md` with its «Proyectos» block. The projects, each with the portal's `proyecto.md` with another title: `shared-memory/product-design` («Platform»), `shared-memory/plugin-memoria` («Plugin»), `shared-memory/website` and `ventas/sitio` (both «Website»), and the restricted `shared-memory/interno` («Ronda»), whose line in the block is «- `interno/` — restringido: responsable Ana Pérez. Lo interno de la organización», in the contract's form. The sales area also carries its block, with the portal («Portal»), the campaña («Campaña») and the sitio. The lines' descriptions do not contain the title, so that the line carries it only if the opening puts it there. It is opened with Ana's account, or Luis's for the restricted one, and the list «PROJECTS BY AREA», the section «=== PROJECT <ruta>» and the «RESPONSE» are read.
- **What the opening asks when connecting (`P47_repository_question.py`, scenarios 9 to 11).** The fake portal is opened with P35's roles (Marta accepts, Pablo audits, Ana builds and administers) and the «RESPONSE» step that connects the repository is read (`muestra/portal`, instead of `TuOpinas/memoria`). As the plan says, the three scenarios are tested through that instruction.

Today every row fails, as it should: the piece does not exist yet (the «base» boxes come out without a state and as an unknown piece; the list carries no titles; a title instead of `area/proyecto` makes the opening exit with 1, «El proyecto va como <area>/<proyecto>»; the step does not bring the question).

### «base» in the drawings

| Title it prints | Situation | Must happen | Turns it green |
|---|---|---|---|
| A box built before the plan is drawn as delivered | «base» in one row of each table; P34's last entry gives P01 `entregada`, P02 `en curso` and P03 `pendiente` | Each «base» box brings `"pieza": "base"` and `"estado": "entregada"`; «base», in no form, is among the unknown pieces; the page carries «Se construyó antes del plan» | P47 |
| «base» needs no follow-up (the follow-up has no entry) | The same design; the follow-up with its header and no entry | The «base» boxes, `entregada`; those that name a plan piece, with their piece and no state (null); «base» is not an unknown piece | P47 |
| «base» needs no follow-up (no follow-up file) | The same design, without the follow-up file | The same | P47 |
| «base» is read whatever its case | «Base» in «Datos», «base» with extra spaces around it in «Componentes» and, **added**, «BASE» in «Infraestructura» | Each brings `"pieza": "base"` and `"estado": "entregada"`, and no form of «base» is among the unknown pieces | P47 |

### The titles on opening

| Title it prints | Situation | Must happen | Turns it green |
|---|---|---|---|
| The list carries the board's title | Ana opens without a project, complete and with `--minima` | Complete: in «PROJECTS BY AREA», the line that names each project's folder (`shared-memory/product-design/`…) carries its title («Platform»…), the six Ana reads without restriction. Minimal: it exits with 0, opens no file called `proyecto.md`, and one same line of what follows «=== RESPONSE» says «title» and «complete session». The minimal list is no longer asked for titles | P47 |
| The opening finds a project by its title | Ana opens with «Platform» and with «plugin» (in another case than «# Plugin»), and with their folders | With the title, it exits with 0 and brings «=== PROJECT shared-memory/product-design/proyecto.md» (or plugin-memoria's), with the same text as with the folder; with the folder, as today | P47 |
| A title two projects share opens neither | Ana opens with «Website» | It exits with 0, without any «=== PROJECT <ruta>» section, and the RESPONSE names `ventas/sitio` and `shared-memory/website`, asks to choose and does not say «is not found» (that belongs to a title that does not exist) | P47 |
| A title no project has | Ana opens with «Ventas», which is the title of the sales area and of no project | As today with a folder that does not exist: it exits with 0, without a «=== PROJECT <ruta>» section, and the RESPONSE says «Ventas» in Latin quotes, «is not found» and «which one is opened» | P47 |
| A restricted project the account cannot read is not found by its title | Luis, who collaborates in `shared-memory` and is not the owner of «Ronda», opens without a project (complete and minimal) and with «Ronda» | In his list, the line of `shared-memory/interno/` still carries «restringido: responsable Ana Pérez» and no line says «Ronda»; with «Ronda», as a title that does not exist (it exits with 0, without a «=== PROJECT <ruta>» section, «is not found» and «which one is opened»). **Added:** in Luis's complete list, the line of `shared-memory/product-design/` carries «Platform» (without this the row would pass with a list without titles) | P47 |

### The repository question

| Title it prints | Situation | Must happen | Turns it green |
|---|---|---|---|
| The permission check refuses: one question | Ana, who builds, opens | The RESPONSE step that names `muestra/portal` brings, literally, «¿Conecto el repositorio?», and says «permission control», «reject…» («rejects», «rejected»…) and one of «once more» or «again» | P47 |
| Another refusal is said, without asking | Ana opens | In that same step, the one that brings the question, today's text stays: it says «cannot be connected» and «reason» | P47 |
| Nobody else is asked | Marta (only «Acepta»), Pablo (only «Audita») and an account in no role open | Their RESPONSE has steps and does not bring «¿Conecto el repositorio?». **Added:** with Ana, who builds, it does bring it (without this the row would pass today, when nobody gets it) | P47 |

### How what the scenario leaves open was read

1. **«Drawn as delivered»** means the box brings `"estado": "entregada"`, and **«read as base»**, `"pieza": "base"`, whatever the cell's form. **«Not named under the drawing»** means no form of «base» is in `diseno.piezas_desconocidas`. **«Its detail says it was built before the plan»** means the page carries the sentence «Se construyó antes del plan»; the test does not see that the box's window shows it.
2. **«No follow-up entry yet»** is tested in the two ways the brief says: the follow-up file without entries, and without the file. The boxes that name a plan piece carry their piece and `"estado": null`.
3. **«Each project's line»** is the line of «PROJECTS BY AREA» that names the project's folder with its trailing slash; it carries the title as the first «# » of its `proyecto.md` writes it, case-sensitive. The test does not fix where the title goes in the line or with what signs. The restricted one is not asked for its title in Ana's list, even though she is its owner: the contract does not say whether it carries it. In Luis's minimal list (scenario 8), that «Ronda» does not appear is an empty check by design, because the minimal one carries no titles. **The minimal opening** is judged as in `tests/session/test_open.py` («The minimal opening does not go down to the projects (1.22.1)»): an `open` audit hook in the same process, which runs `open.py` with `runpy`, counts the files called exactly `proyecto.md`; there must be zero. The counter holds for a migrated root, like 1.22.1's rule: that is why, in the sample's copy, each `area.md` carries in its «## Quién participa» the line «Responsable y colaboradores: en la tabla de áreas de guia.md.» (the section goes at the end, because the sample's `area.md` files do not have it). In an unmigrated area, the minimal one still reads the `proyecto.md` files to see whether they have the old structure, and that is not P47's. That the answer says how a name is tried as a title is looked for by «title» and «complete session» in one same line after «=== RESPONSE», ignoring case.
4. **«As if given its folder»** is the same «=== PROJECT <ruta>» section, with the same text (the `proyecto.md`); the other sections are not compared, because they carry the time.
5. **«Opens neither»** and **«not found»** mean the opening exits with 0 and brings no section that starts with «=== PROJECT » with a space (the bare «=== PROJECT», which today comes out with a folder that does not exist, and «=== PROJECTS BY AREA» do not count). **«Asks which one»** means the RESPONSE says «which» or «choose». **«Is not found and asks which project opens»** means the RESPONSE says the title in Latin quotes, «is not found» and «which one is opened», as it says today with a folder that does not exist.
6. **«Cannot read»**: in the sample, that an account cannot read the project is judged only by its line in `area.md`'s «Proyectos» block («- `interno/` — restringido: responsable Ana Pérez. Lo interno de la organización», in the contract's form) and by the account, which is Luis's and not Ana's; not by whether the file is on disk, which in the sample it always is. Today that account opens the project by its folder (`shared-memory/interno`), and the test neither changes nor checks it: the scenario speaks only of the list and the title. The restricted one lives in a folder (`interno`) not named like its title, so that «Ronda» is not mistaken for the folder.
7. **The question**: literal, only «¿Conecto el repositorio?». The rest is looked for by fragments, ignoring case: when it is asked, by «permission control» and the root «reject» («rejects», «rejected»…); what is done with the yes, by one of «once more» or «again». No other word is required (neither «only when» nor «with the yes»). Today's text, in the same step, by «cannot be connected» and «reason» («one line» not, because today's step says it more than once and does not single out that sentence). If whoever builds needs to say it in other words, the test is changed in a scenarios pull request. «Asks nothing» in scenario 10 has no fragment of its own: the test sees that the same step that brings the question still says today's text.

### What is left for the verification on screen

- **«base».** That the box is drawn as delivered, with its border and its intensity, and that its detail says, on screen, that it was built before the plan.
- **The titles.** That the conversation says the list with the titles, and that with a repeated title or one that does not exist it asks which one, with the list. The test does not see that, with «Ventas», the opening shows the list of projects: the brief's contract does not fix it.
- **The question.** That the conversation asks the question in one line, naming the repository, only when the permission control refuses to connect; that with the yes it retries once; that with the no it goes on without the repository saying that building waits, never on the person's computer; and that faced with another refusal it says so in one line with the reason, without asking.

### What remains known

- None needs pytest or node. They import from P05 the sample, the generator and `flujo`, without changing it; P34, P23 and P35 cannot be imported (they run their scenarios when loaded), so `P47_base_entregada.py` copies the table of P34's «Pieza» column and `P47_repository_question.py` P35's roles. `P47_repository_question.py` imports from `P47_titles.py` how the opening is opened and read.
- Parts that already pass today: with the folder instead of the title, the opening opens the project; the boxes that name a plan piece carry their piece's state (or null without an entry); the restricted one's line still carries its owner and does not say «Ronda»; the accounts that do not build do not get the question. Each row fails all the same because of what the piece lacks.

## P49 · The connection recipe with the plugin's address

Scenarios approved by Juanjo Jiménez-Alfaro on 2026-11-30, in the plan: the five of P49, in three files.

**How they are set up.** In three ways:

- **What `verify.sh` says (`P49_old_address.py`, scenarios 1 to 3).** The board's sample root (`tests/board/root/`) is copied, and at the end of its `guia.md` (it has no «## Versión del método») a section «## Cómo conectarte» is put with the shape of the recipe the `new` skill writes: a step «3. Escribe exactamente: `<dueño>/<repositorio>`» and a block indented with four spaces, like `new`'s, with `/plugin marketplace add <dueño>/<repositorio>` and `/plugin install memoria@memoria-marketplace`. If the sample's `guia.md` already brings «## Cómo conectarte», the test is not set up. `verify.sh` is run on the copy and its findings are read; if it does not finish its review (a Python error, an output with neither «findings:» nor «meets the contract»), the row fails. The plugin's address is read from `plugin.json`, not written in the test. The sample brings other findings (incomplete projects, an area without a folder…): they do not count.
- **A single address (`P49_one_address.py`, scenario 4).** `verify.sh` is searched for the line `REPO_PLUGIN = "<dueño>/<repositorio>"` and it is compared with `plugin.json`'s repository.
- **What the maintenance says (`P49_maintenance.py`, scenario 5).** The table «**One by one, with its question**» of `skills/session/maintenance.md` is read.

Today every row fails, as it should: the piece does not exist yet (`verify.sh` says nothing about the recipe, does not have the `REPO_PLUGIN` line and the maintenance table does not have the row).

| Title it prints | Situation | Must happen | Turns it green |
|---|---|---|---|
| The old address is said | The recipe gives `TuOpinas/memoria` in step 3 and in `/plugin marketplace add` | Exactly one finding line contains «Cómo conectarte»: it is a finding whose class contains it, on `guia.md`, and that says `TuOpinas/memoria` and `plugin.json`'s address (`decisionbits/plugins`) | P49 |
| The current address says nothing | The recipe gives `decisionbits/plugins`; and again with `Decisionbits/Plugins` | It exits with 0 or 1 and no line contains «Cómo conectarte». **Added:** with `TuOpinas/memoria`, the first row's finding does show (without this the row would pass today, when there is no finding with any address) | P49 |
| Without a recipe, nothing new | `guia.md` without «Cómo conectarte»; and with the section and a text without any address | It exits with 0 or 1 and no line contains «Cómo conectarte». **Added:** the same control as in the previous row | P49 |
| One address in one place | `plugin.json`'s repository (`https://github.com/decisionbits/plugins`) | `verify.sh` has exactly one line `REPO_PLUGIN = "<dueño>/<repositorio>"`, and its value is the end of that address, ignoring case | P49 |
| The maintenance fixes it with the yes | The table that follows «**One by one, with its question**» in `maintenance.md` | A row has «Cómo conectarte» in its first cell, and in the second «exact replacement» and «The context owner's» | P49 |

### How what the scenario leaves open was read

1. **«One finding on `guia.md`»** is a line `  <clase>  <ruta>  (<detalle>)` (columns separated by two spaces or more) whose class contains «Cómo conectarte» and whose path is `guia.md`; that it is **one** is measured by the finding lines (those that start with two spaces, before the first «Nota:») that contain «Cómo conectarte». **«Says that it installs from … and that the repository is …»** means that line contains both addresses, ignoring case; the test does not fix the words around them.
2. **«No finding about the recipe»** means no line of the output contains «Cómo conectarte», anywhere (also in the notes).
3. **«Names no address»**: the section says «Pide a quien administra la carpeta que te dé acceso y que te diga cómo instalar el plugin.», with nothing in backticks and without `/plugin marketplace add`.
4. **«Moving the repository again changes both or fails»** is row 4's comparison: if someone changes `plugin.json` and not `verify.sh` (or the other way round), the test fails. The line is looked for as it is (`REPO_PLUGIN = "…"`, with a space on each side of the equals sign, indented or not); another way of writing it does not count. That `verify.sh` really uses that value when comparing is covered by rows 1 and 2, which read the address from `plugin.json`. **Accepted:** the line lives in `verify.sh` and not in `context_core`; if one day it moves there, this test changes with it.
5. **The maintenance** is judged only by the text of its row, case-sensitive («The context owner's», like the rows next to it). «The old address is replaced by the plugin's in the lines of "Cómo conectarte" and nothing else of `guia.md`» has no fragment of its own: the brief's contract asks only for «exact replacement».

### What is left for the verification on screen

- That the maintenance, with the person in front, shows the finding in plain words, asks and, with the yes, changes only those lines of `guia.md` (the old address for the plugin's, in step 3 and in the block), and that with another account it says it as the context owner's.

### What remains known

- None needs pytest or node; the `verify.sh` one needs bash. They import from `flow.py` only the report and the temporary folder, without changing it.
- Parts that already pass today: without the recipe or with the current address no finding of the recipe comes out (that is why rows 2 and 3 carry the added control).

## P57 · A close from an account outside the project is refused

The piece's scenarios, from P57's brief (2026-12-01): `close.py` refuses the writing of an account that neither answers for the project nor collaborates in it, according to `guia.md`'s areas table and the project's «Colabora:» line; reading stays open.

**How they are set up.** `P57_close_from_outside.py` writes a small root into a temporary folder: two areas, ventas (owner Ana Pérez, collaborator Rosa Díaz) and compras (owner Pedro Gil), and the project `ventas/campana` with «Colabora: Marta Ruiz». Each row runs `close.py` with `--cuenta` on a fresh root and looks at the exit code, the JSON's «error» and whether the record changed. The last row runs `open.py`. Without `--cuenta`, `close.py` does not know who writes and goes on as today: the skill always passes it.

When written, the first three rows and the last one pass (it is today's behaviour, and must not break) and the other four fail, as they should: the piece does not exist yet.

| Title it prints | Situation | Must happen | Turns it green |
|---|---|---|---|
| The area's responsible closes | Ana closes a session | The entry is written | — (already passes) |
| Who collaborates in the area closes | Rosa, in ventas's «Colabora» column | It is written | — (already passes) |
| Who collaborates in the project closes | Marta, only in the project's «Colabora:» | It is written | — (already passes) |
| The responsible of another area does not close here | Pedro, owner of compras | It exits with 1, writes nothing, and the error names his account, says that Ana Pérez writes and that being added to «Colabora:» is asked for | P57 |
| An account that is not in the root does not close | An account in no row of `guia.md` | The same | P57 |
| A decision from an outside account is not registered | That account records a decision mid-session | `decisiones.md` does not change; the same error | P57 |
| The check from an outside account is refused | That account calls with `--comprobar` | It exits with 1 and the same error, so as not to prepare the close in vain | P57 |
| An outside account can still read | That account opens the session | `open.py` runs and prints the project | — (already passes) |

## P54 · A short, fixed scope, and what gets recorded

The piece's scenarios, from the brief of P54 and P55 (2026-12-01) and from decision shared-memory/plugin-memoria#2026-12-01-4: «Alcance» is short and fixed and only changes by a decision that says it extends it; a decision is recorded only when it changes the scope, is hard to reverse, affects another project or person, or replaces another, and the rest goes in «Avances»; a review hands in only what blocks; the opening proposes no focuses; «Siguientes pasos» carries ten at most and the limit never blocks the close: `close.py` counts it and says so in one line, without asking (the limit as a writing rule of the session, decision of decisionbits-product/plugin of 2026-12-02 that replaces #2026-12-02-7).

**How they are set up.** `P54_scope_and_record.py` writes a small root with the project `ventas/campana` and as many tasks as each row asks, runs `close.py` with its owner's account and looks at the exit code, the «error» and whether anything changed. The last four rows read the skills' text, because what they change is what Claude does when reading them. The limit counts only when the close writes `proyecto.md`: a mid-session decision does not touch it.

When written, the first, the fifth and the last pass (today's behaviour, or what P53 already brought) and the rest fail, as they should.

| Title it prints | Situation | Must happen | Turns it green |
|---|---|---|---|
| Ten tasks are written | A close leaves ten tasks | The entry and `proyecto.md` are written | — (already passes) |
| Eleven tasks are written and said without asking | A close leaves eleven, with a decision | It exits with 0, writes the entry, the decision and `proyecto.md`, returns `pasos_de_mas` 11 and the answer says the limit of ten and how many it leaves (#2026-12-02). **Changed when P70 was simplified** (2026-12-02): no line of the answer that names «Siguientes pasos» asks; weighing the new step belongs to the session, before the close | P54 |
| The check counts them without writing | The same with `--comprobar` | It exits with 0, writes nothing and returns `pasos_de_mas` 11 | P54 |
| A project with twelve is written and said | A project with twelve; a close that only rewrites the `Estatus`, another that removes two, and one with ten that adds a numbered step | The first is written, returns `pasos_de_mas` 12 and says so without asking; the second is written; the third counts 11, like the opening. **Changed when P70 was simplified**: before, it asked | P54 |
| A decision mid-session is not stopped by the limit | The project with twelve records a decision alone | It is written | — (already passes) |
| The opening proposes no focus | The complete opening and `session/SKILL.md` | Neither the RESPONSE nor the skill asks for focuses or «which one we start with»; the skill says none is proposed | P54 |
| What is registered as a decision | `writing.md` section 4 and `close.md` | They say the four cases and that the rest goes in «Avances» | P54 |
| The scope is short and fixed | `writing.md` section 3 | «Alcance» changes only by a decision that says it extends it; «Siguientes pasos», ten at most | P54 |
| A review hands in only what blocks | `review/SKILL.md` | It says so | — (already passes, P53) |

## P55 · The close in seven steps, in the container

The piece's scenarios, from the same brief, from row S7 of the simplification review and from decision shared-memory/plugin-memoria#2026-12-01-14: the close goes from fourteen steps to seven; the complete opening and the close run in the container on a copy and what is written comes back with `device_commit_files`; `sin-consola-sesion.md` is merged into that path; the opening stops offering the permissions review (what was left of P57).

**How they are set up.** `P55_close_in_seven_steps.py` reads `close.md` and `SKILL.md` of the `session` skill, and runs `open.py`, `close.py` and `mirror.py` on a small root and a copy of it, as in the container.

When written, «One rule for complex questions» and «The close goes back with device_commit_files» pass (they already existed) and the rest fail, as they should.

| Title it prints | Situation | Must happen | Turns it green |
|---|---|---|---|
| The close has seven steps | «Close the session» of `close.md` | Seven numbered steps: what is only in the conversation, log, decisions, status and next steps, the line of `area.md`, headers, rotation; none is the board's queue, the loose notes, the handovers or the area's `Estatus`, which is rewritten only when its owner asks | P55 |
| No question about loose notes | `--comprobar` with a workshop note nothing cites | It does not return «sin_citar» | P55 |
| One rule for complex questions | `session/SKILL.md` | It says that in a complex question other areas and projects are looked at and what was not read is said | — (already passes) |
| One path, in the container | The plugin | `sin-consola-sesion.md` neither exists nor is named; `SKILL.md` opens with `device_stage_files` and `close.md` returns with `mirror.py devolver` and `device_commit_files`; neither of the two orders downloading or running anything on the computer | P55 |
| open.py does not send work to the computer | A root the console does not see, and a complete opening on a copy with the root behind | It does not name the annex that left; it brings the method up to date with `device_commit_files` and nothing on the computer | P55 |
| The opening offers no review of permissions | The administrator of a root in Google Drive opens | Neither the PERMISOS line nor the question | P55 |
| The close goes back with device_commit_files | `close.py` on a registered copy | Its «respuesta» puts the return first, and `mirror.py devolver` lists what was written with its `expectedMtimeMs` | — (already passes) |
| **Added:** The board's mark is internal | A close | The «respuesta» still asks for the mark in «cierres», and the box carries no board row (Juanjo, 2026-12-02) | P55 |
| **Added:** On a copy, what exists is what the listing says | A development project whose prototype was not copied; a document only in the copy; the follow-up with its file in the folder and not in the copy | Without a listing, the opening says it could not check it; with the listing that brings it, nothing; with one without it, that it does not exist. The close refuses the document that is only in the copy and accepts the one declared new. The follow-up stops and asks to bring it (Juanjo, 2026-12-02) | P55 |

## P65 · What only reads connects to read

Scenarios approved by Juanjo Jiménez-Alfaro on 2026-12-01, in plugin-memoria's coordination session: the follow-up stopped twice because the session asked to connect `decisionbits/plugins` with write access and the permission control refused it. They are tested, like P47, through the «RESPONSE» step that connects the repository in the fake portal (Ana builds), and through the follow-up paragraph of `skills/development/SKILL.md`. What the conversation does with that instruction is left for the verification.

| Title it prints | Situation | Must happen | Turns it green |
|---|---|---|---|
| Whoever builds connects to read when the request only reads | Ana opens the portal | The step that names `muestra/portal` says «only to read», names «follow-up» and «status», and leaves «with write access» for «build» | P65 |
| A refusal leaves the follow-up honest | The same | That step says that with the no, what «could not be read» is said and that what is in the folder is not given as «current state» | P65 |
| The follow-up asks to read | The follow-up's «On request only» paragraph | It says «with write» and «only reads» (since P69, #2026-12-02-3: before, «to read» and «never with write») and, with the refusal, what «could not read» | P65, P69 |

Today all three fail, as they should: the step asks for write access for everything and the paragraph says nothing about write access or the refusal.

## P69 · The follow-up connects with write

Scenarios approved by Juanjo Jiménez-Alfaro on 2026-12-02 (decision decisionbits-product/plugin#2026-12-02-3, which changes P65): `follow_up.py` and `collect_github.py` read only through GitHub's REST API (`gh api`), and a cloud session reaches that API only with the repository connected with credentials; connected to read, `gh api` answers «GitHub access to this repository is not enabled for this session». So the follow-up and the audit connect with write access, saying in one line that they only read. They are tested in `P69_follow_up_with_write.py`: the first, the third and the fourth, like P65, through the step of the opening's «RESPONSE» that names `muestra/portal` in P47's sample root (Ana builds; with P65's changes, Marta Ruiz accepts and Pablo Díaz audits, and Luis Gómez has an account and no role); the second by running `follow_up.py <raíz> ventas/portal --asked-by "Ana Pérez" --save` on the sample root of `tests/session/test_follow_up.py` (copied), with a fake `gh` in front in the PATH that on every call writes «gh: GitHub access to this repository is not enabled for this session (HTTP 403)» and exits with 1.

**How what the scenario leaves open is read.** «Says in one line that it only reads» means the step says «only reads». «The status question and the look at the code stay on read» means the step says «only to read», «status question» and «look at the code», and that no clause with «only to read» names «follow-up»; a clause is what goes between «;», a full stop that ends a sentence or a line break (commas and colons do not cut: a text that puts the follow-up and «only to read» in the same sentence separated only by commas fails). «Saves nothing» means that, without an earlier follow-up, `entregables/seguimiento.md` is not created, and that an earlier one stays the same byte for byte. «Its message says to connect with write access» means stdout or stderr say «con escritura». In the fourth (approved separately the same day), «whoever accepts or whoever audits and is not in «Construye»» means opening with marta@muestra.mx and, separately, with pablo@muestra.mx; «nothing is connected when opening» means the step says «Do not connect any repository when opening»; «with write access for a follow-up or an audit, saying in one line that it only reads and without changing anything» means it says «follow-up», «audit», «with write access», «only reads» and «change nothing»; «the rest stays on read» means it also says «only to read». «The rest» includes whoever has no role: opening with luis@muestra.mx, the step does not say «with write access». That write access goes only with the follow-up or the audit, and not with the rest, is not split by clauses as in the first: the step for whoever does not build already mixes both things, and that is left for the verification.

**Added, beyond the scenarios** (marked «(añadido)» in what it prints): in the first, that the follow-up paragraph of `development/SKILL.md` («On request only» … `follow_up.py`) says «with write» and «only reads» and no longer says «never with write» (P65's, which also contains «with write»), and that the paragraph of «## The audit» says «with write»; in the second, that `collect_github.py muestra/portal --desde 2026-12-01 --auditoria` with the same `gh` exits with 0 and its «motivo» says «con escritura».

**Left for the verification on screen**: that the conversation really connects with write access, says the line that it only reads and, if the permission control refuses, asks «¿Conecto el repositorio?», as in P47 and P65; and, in the fourth, that with whoever accepts or audits the session connects with write access only when the follow-up or the audit is asked for, and nothing when opening.

| Title it prints | Situation | Must happen | Turns it green |
|---|---|---|---|
| A follow-up or an audit connects with write; a status question stays on read (esencial) | Ana opens the portal; (added) `development/SKILL.md` | The step that names `muestra/portal` says «follow-up», «audit», «with write access» and «only reads», and «only to read» with «status question» and «look at the code», without «follow-up» in the clause of «only to read»; (added) the follow-up paragraph says «with write» and «only reads», not «never with write», and that of «## The audit», «with write» | P69 |
| A refused API saves nothing and asks to connect with write | `follow_up.py --save` with the `gh` that refuses, without and with an earlier follow-up; (added) `collect_github.py --auditoria` | It exits with 3, neither creates nor changes `entregables/seguimiento.md`, and its output says «con escritura»; (added) collecting exits with 0 and its «motivo» says «con escritura» | P69 |
| A refusal and a no leave the answer honest | Ana opens the portal | The step says «could not be read» and «current state» (from P65) | already today |
| Whoever accepts or audits connects with write for a follow-up or an audit | Marta (accepts) and, separately, Pablo (audits) open the portal; Luis (no role) opens it | With Marta and with Pablo, the step that names `muestra/portal` says «Do not connect any repository when opening», «follow-up», «audit», «with write access», «only reads», «change nothing» and «only to read»; with Luis, it does not say «with write access» | P69 |

Today the first two fail, as they should: the step connects the follow-up «only to read» and does not name the audit, the skill says «never with write», the audit paragraph says nothing about write access, and neither `follow_up.py` nor `collect_github.py` says to connect with write access (it exits with 3 and does not save, they already do that). The third already passes: it is what P65 left and P69 keeps. The fourth, added later, fails on P69's branch as it stands, as it should: with Marta and with Pablo the step already says that nothing is connected when opening, «only to read» and «change nothing», but does not name the follow-up or the audit, or write access, or that it only reads; with Luis it no longer says «with write access».

## P64 · Fewer skills

The piece's scenarios, from P64's brief (2026-12-02) and from row S6 of the simplification review: `migrar` becomes an annex of `new` («adopting a folder that already exists»), and `entregable`, `revisar` and `donde-va` are merged into the contract (`conventions`) as annexes read when they apply; the phrases that start each one today still start their instructions; what two skills said twice is written once.

**How they are set up.** `P64_fewer_skills.py` reads the plugin's files: whether the four folders remain, whether the four annexes are there (`new/adopt.md`, `conventions/deliverable.md`, `conventions/publish.md`, `conventions/placing.md`) with what belongs to them and the `SKILL.md` of their skill names them, whether each phrase of the old descriptions is in the description of the skill that now carries it (without accents or capitals, and the description in 1,024 characters at most), whether any file of the plugin or the README's list of skills still sends to one of the four, and whether the start notice translates their names. `skills/session/` stays out of the fourth row until P66 is merged, which owns that folder. That Claude really picks the skill with each phrase is left for the verification.

Today all five fail, as they should.

| Title it prints | Situation | Must happen | Turns it green |
|---|---|---|---|
| Four skills leave | The plugin | `skills/migrar/`, `skills/entregable/`, `skills/revisar/` and `skills/donde-va/` do not exist | P64 |
| What they said lives once, as annexes | `new` and `conventions` | The four annexes are there, each speaks of its own and its `SKILL.md` names it | P64 |
| What people say still starts them | The descriptions of `new` and `conventions` | They carry each old phrase («migra esta carpeta», «prepara el documento de», «pásalo a vigente», «¿dónde guardo esto?», «ordena Claude outputs»…), set aside «revisa los permisos» and fit in 1,024 characters | P64 |
| Nothing points to what left | The plugin's files except `skills/session/`, and the README's list of skills | None names the four skills | P64 |
| The start notice maps the old names | `hooks/start.sh` | Its map says `migrar→new` and `entregable, revisar y donde-va→conventions` | P64 |

## P66 · Who else is working

Scenarios from Juanjo Jiménez-Alfaro's F12 build brief of 2 December (`taller/encargo-construccion-F12-P66.md`) and from decision shared-memory/plugin-memoria#2026-12-01-14: since P55 the opening and the close run on a copy whose dates are the copy's, so RECORDS only gives sizes and the close leaves «ajenos» and «sin_nombrar» empty. P66 brings them back from the listing of the project's folder (a recursive `device_list_dir` saved in a file), and what this session returned is known through `mirror.py hecho`. All come from the brief except what is marked.

**How they are set up.** `P66_who_else_works.py` builds a small root that is also the copy (with `mirror.py instantanea`), writes the listing with `mtimeMs` worked out from the current time, and runs `open.py --sin-fechas --listado` (it looks at the «=== RECORDS» section) and `close.py --sin-fechas --abierto <hace 30 minutos> --listado` (it looks at the last JSON line). The zone is the organization's default, America/Mexico_City. «Returned by this session» means having run `mirror.py hecho` on that file.

**How what the scenarios leave open was read.**
- «Its date and time» in RECORDS: the line that names the file carries the local date `AAAA-MM-DD` and time `HH:MM` of its `mtimeMs`; the warning «hace 19 minutos: si no fue esta cuenta, otra persona trabaja ahora en el proyecto» may go on that line or on another of RECORDS.
- «Only sizes» (without a useful listing): the RECORDS lines that name `proyecto.md`, `sesiones.md` and `decisiones.md` carry their size and neither a time `HH:MM` nor today's date; the «ahora:» line (for `--abierto`) does not count.
- «ajenos» may bring strings or objects: it is enough that the element carries the path from the root (`ventas/campana/proyecto.md`) and the ISO time in minutes (`AAAA-MM-DDTHH:MM`, without seconds). «sin_nombrar» carries the path relative to the project as it is (`taller/nota.md`).
- «In the answer, in plain words»: the «respuesta» names `proyecto.md` next to its `HH:MM` and says «otra persona», «alguien más», «otra cuenta» or «someone else».
- «Around the moment of the return»: the listing's `mtimeMs` is 2 seconds before `mirror.py hecho` ends. «Ten minutes after the return» is in the future relative to the close, which runs right away.
- «There is no sin_nombrar» (without a listing): the key is absent or empty.
- **Added:** in «What this session returned is not someone else's», the same listing brings `proyecto.md` changed by someone else, which must show in «ajenos»; that way the test does not pass with an «ajenos» that is always empty. In «Without a listing, the close does not guess», the copy has `proyecto.md` and the two notes touched after `--abierto`, and `taller/nota.md` returned.

When written, «Without a usable listing, the opening invents no times» and «Without a listing, the close does not guess» pass (what P55 already did) and the rest fail, as they should: `open.py` does not take times from the listing yet and `close.py` does not understand `--listado` yet.

| Title it prints | Situation | Must happen | Turns it green |
|---|---|---|---|
| The opening says who is writing now | Listing with `sesiones.md` written 19 minutes ago | RECORDS gives `sesiones.md` its date and time in the organization's zone and «hace 19 minutos: si no fue esta cuenta, otra persona trabaja ahora en el proyecto» | P66 |
| An old write carries only its date | Listing with `proyecto.md` from three days ago (and the rest from two) | Its date and time, and no «hace … minutos» | P66 |
| Without a usable listing, the opening invents no times | Without `--listado`, and with a listing `"truncated": true` | Only sizes: neither «hace … minutos» nor a time taken from the copy | — (already passes) |
| The close names what another person changed | `proyecto.md` changed after `--abierto` and not returned | «ajenos» brings it with its ISO time in minutes and the «respuesta» says someone else wrote it, with its HH:MM | P66 |
| What this session returned is not someone else's | `decisiones.md` returned, in the listing with the time of the return and the copy's size | It is not in «ajenos» (and `proyecto.md`, changed by someone else, is: **added**) | P66 |
| What someone else writes after it was returned is someone else's | `decisiones.md` returned, and the listing with a time ten minutes after, or with another size | It is in «ajenos» in both cases | P66 |
| What was returned and the entry does not name goes in sin_nombrar | `taller/nota.md` returned and changed after `--abierto`, outside «escribio»; and named in «escribio» | In «sin_nombrar» as `taller/nota.md` and not in «ajenos»; named, in neither | P66 |
| What another person changed is someone else's, not sin_nombrar | `taller/otra.md` changed after `--abierto` and not returned | In «ajenos», not in «sin_nombrar» | P66 |
| The check before the yes says it too | The same as «Lo devuelto…», with `--comprobar` | Its output brings `taller/nota.md` in «sin_nombrar» | P66 |
| Without a listing, the close does not guess | `--sin-fechas --abierto` without `--listado`, with the copy touched after `--abierto` | «ajenos» empty and no «sin_nombrar» | — (already passes) |
| The skill says when the listing is taken | `session/SKILL.md` and `session/close.md` | `SKILL.md` says that the opening's RECORDS comes from the listing; `close.md` says that just before `close.py` a recursive `device_list_dir` of the project is taken, passed as `--listado` and nothing is asked of the person | P66 |

Left for the verification on the installed candidate: how Claude tells the person what goes in «ajenos» and «sin_nombrar», and that in a real session it takes the listing before `close.py`.

## P67 · The kit up to date with metodologia-desarrollo

Scenarios approved by Juanjo Jiménez-Alfaro on 2026-12-02, in plugin-memoria's coordination session: the kit is brought up to date with decisions tecnologia/metodologia-desarrollo#2026-12-01-4, -5 and -6, which no piece of F12 had. The section's reader is tested through `context_core.development` (`plugins/decisionbits-local/lib`); the templates, the skills and the subagents are read as text.

| Title it prints | Situation | Must happen | Turns it green |
|---|---|---|---|
| «Administra» is an optional role again | A section with «Administra: Luis Gómez (luis@muestra.mx, @luis)», another without the line and another with the line empty | The first reads Luis in the «Administra» role; the other two do not say it is missing; the template carries the line and explains the role with «configuration», «Prod» and «whoever accepts» | P67 |
| The models go by family | `development/SKILL.md`, `review/SKILL.md` and the templates of the section, of the `CLAUDE.md` and of the brief; the two subagents | No text names a model with its version number (except the examples of what a pull request says: «Built with:», «Review:» and the citations); `escenarios` pins `opus` and `verificador`, `sonnet` | P67 |
| The control's two gaps are named | The `CLAUDE.md` template and the control's | Both say that «red first» is checked only while the pull request is a draft and that the «Review:» line is checked only for being there | P67 |

Today all three fail, as they should: the section ignores «Administra», the texts name Opus 5.5, Sonnet 5.5 and Fable 5.2 and the subagents pin their versions, and the templates do not name the two gaps.

## P59 · One page per level

Scenarios approved by Juanjo Jiménez-Alfaro on 2026-12-02 in the conversation («Sí, los ocho»), with two answers of his from the same day: the sync closes every «hecho», with a note or without, and a step that talks about deciding has no «Hecho» button (it carries «Decidir con Claude»; a «hecho» that arrives on it is said once and removed); and `barrido.py` leaves in P59. Four scenarios are essential and say so in their title.

**How they are set up.** Eight files, one per scenario. The pages are tested through the pure functions of the block between `// >>> paginas` and `// <<< paginas` of `view.html` (`destino`, `teToca`, `paginaInicio`, `paginaArea`, `paginaProyecto`, `indice`), which is taken out as text and run with node on a «D» written by hand in `P59_home_without_tabs.py` (which keeps what is shared and the others import): three areas, `ventas--cuentas` with eight overdue steps, one that falls due soon and one without a date (two talk about deciding: «Decidir…» and «Aprobar…»), a «Falta decidir» in its status, one in force, one draft and one replaced, five counted workshop notes and one with a title in `que_hay.piezas`; `ventas--precios` with `escribe: false`; and `operacion--soporte`. The HTML is read by its `<h3>` and by the attributes `data-area`, `data-toca`, `data-todo`, `data-marca`, `data-copia` and `data-docs`; the `data-marca` are looked at only in the HTML those functions return, never in `view.html` as text (the development section, outside the block until P61, carries `data-marca="tecnica"`). The sync is tested by running `apply_changes.py` on a copy of `tests/board/root` with the account `ana@ejemplo.test`; the opening, by running `open.py … ventas/cuentas --sin-fechas` on another copy; and the generator, `build_view.py` on another.

**How what the scenarios leave open was read.**
- The sections: each heading is an `<h3>` that is there once, in the scenario's order; there may be other `<h3>` between them. «A section brings X» means X is between its `<h3>` and the next.
- «One line per area, from its status»: one `data-area` element per area in «Cómo va cada área», and its text contains the area's `panorama.texto` (short in the sample).
- «Te toca»: each overdue step of a project where the viewer writes is in `teToca(D)`, and the «Falta decidir» goes as `decidir`; the seven rows shown are the first seven of `teToca(D)`, in that order (each row contains the first 25 characters of its text); the `data-todo` button carries the total; with `ver.todo` all are shown and there is no button. A project with `escribe: false` gives nothing: neither in `teToca(D)` nor on the page.
- «Without tabs or Consulta»: neither `role="tab"`/`role="tablist"` nor the whole words «Consulta» and «Agenda» on any page or in the index (whole word, so that «Agendar» does not count).
- The old addresses: `pendientes`, `decisiones`, `entregables`, `ayuda` and `ayuda-<x>` go to the home; `p-<id>-t-<pestaña>` (the seven tabs) to its project; `a-<slug>-t-<x>` to its area; an id that does not exist or garbage, to the home, without `destino` throwing.
- «Only done and date»: on every page, `data-marca` is only `hecho` or `fecha`; in «Lo que sigue», one `data-marca="fecha"` per step, one `data-marca="hecho"` for each step that does not talk about deciding and one `data-copia` «Decidir con Claude» for each one that does. «Talks about deciding»: decidir, decide, decida, decidan, elegir, definir, acordar or aprobar as a whole word, ignoring case. No page carries `<textarea` or the whole words «Anotar», «Corregir», «Prioridad», «Aceptar», «Cuestionar», «Sugerencia» (whole word: «Prioridades» does not count).
- The sync: the date goes in `aplicados` and is written into `proyecto.md`; the two «hecho» (with a note and without) go in `hechos`, the one with a note with its note and its step; none in `fuera`; there are no keys `para_sesion` or `propuestas`. The kinds that leave (`nota`, `corregir`, `prioridad`, `respuesta`, `propuesta` and an invented one) and a «hecho» on «Decidir el precio de la fase 2 de Cliente Uno.» each go once in `fuera`, in no other list, and the root stays the same byte for byte.
- The opening: `session/queue.md` does not exist, `session/SKILL.md` does not say «queue.md» or «board's queue», and the «=== RESPONSE» section of `open.py` does not say «queue», «cola», «list_artifacts» or «db_query». `board/barrido.py` does not exist either.
- What F13 leaves, in `view.html` as text: «aplica los permisos», «close.md, paso 11», «Cuestionar» and «Cómo conectarte» as they are; «director» as a whole word (also «directora», «directores») and «premisa» in any form, ignoring case. What is external: neither `fonts.googleapis` nor `fonts.gstatic`, nor `<link href`, `<script src`, `<img src` or `url(` to `http`. The help inside: neither `data-help`, nor `class="hq"`, nor `renderAyuda`.
- **Added:** in «Lo que sigue», the step «Revisar lo decidido con Soporte» does not talk about deciding («decidido» is not one of the words) and carries its «hecho»; in the addresses, empty `p-` and `a-` go to the home; in the documents, the title and the file of the workshop note of `que_hay.piezas` do not show in either of the selector's two modes, and the area's page does not carry the draft.

Today all eight fail, as they should: the page does not have the `paginas` block, loads Google's fonts and carries the help inside and F13's texts; the generator writes `premisas` and `cuestionamientos`; the sync has neither `hechos` nor `fuera` and still gives `para_sesion` and `propuestas`; `session/queue.md` and `board/barrido.py` exist and the opening sends to read the queue; `view.html` weighs 471,589 bytes.

| Title it prints | Situation | Must happen | Turns it green |
|---|---|---|---|
| Home without tabs (esencial) | The sample «D», without `ver` and with `ver.todo` | «Cómo va cada área», «Te toca» and «Por dónde empezar», in that order; one `data-area` per area with its status; seven `data-toca` rows and one `data-todo` with the total; with `ver.todo`, all and no button; nothing of `ventas--precios`; no tabs, «Consulta» or «Agenda» (not in the index either) | P59 |
| Area and project pages without tabs (esencial) | The page of `ventas`, that of `ventas--cuentas` and the old and new addresses | Area: «Resumen», «Proyectos», «Lo decidido hace poco», «Documentos»; project: «Estatus», «Lo que sigue», «Lo decidido», «Documentos», «Últimas sesiones», each with its own; no tabs; each old address lands on its level without error | P59 |
| Documents in force first | The page of `ventas--cuentas` without `ver`, with `vigentes` and with `borradores`, and that of `ventas` | Two `data-docs` controls; the one in force by default, without the draft; the draft with the selector; «5 notas de trabajo» and no workshop title or file; the area lists its project's document in force | P59 |
| The board marks only done and a new date (esencial) | All the sample's pages, and a queue with a date and two «hecho» | Only `data-marca` `hecho` and `fecha`; one «hecho» and one date per step, except the deciding ones, which carry «Decidir con Claude»; no control for note, correction, priority, answer or suggestion; the date written and in `aplicados`; the two «hecho» in `hechos` | P59 |
| No queue at opening (esencial) | The session skill, the opening of `ventas/cuentas` and a queue with the kinds that leave and a «hecho» on a deciding step | Without `session/queue.md` or `board/barrido.py`; the skill and the RESPONSE do not send to the queue; each mark once in `fuera`, none applied, the root the same | P59 |
| Help on decisionbits.com | The index and `view.html` as text | A link to `https://decisionbits.com/docs/method`; neither «?» nor help inside; nothing loaded from outside | P59 |
| What F13 leaves out of the board | `view.html` as text and the generator on the sample root, which has `base/premisas.md` | None of F13's texts; `meta/estado.json` without `premisas` or `cuestionamientos` | P59 |
| Size | `view.html` and `build_view.py` | Each below 262,144 bytes | P59 (if the development drawings leave `view.html` above it, the pull request says by how much and P61 closes it) |
| Fixes of F13's review: without the folder, nothing goes to the board's queue | `session/no-folder.md` and `conventions/SKILL.md` as text (`P59_no_queue_without_folder.py`, fix of F13's review approved by Juanjo on 2026-12-03) | None names the `cambios` collection, a note `tipo: "nota"`, the queue or `session/queue.md`; `no-folder.md` says the text is pasted in the next session with the folder connected | fixes of F13 |
| Fixes of Juanjo's reading of F13: short lists | `P59_f13_reading.py` (fixes approved by Juanjo on 2026-12-03, «Sí y opción A») | `paginaProyecto` of `ventas--cuentas` with 12 tasks («Después:» above, «Ahora:» below), 8 decisions (one with a three-sentence «Por qué») and 9 documents in force, and `paginaArea` of `ventas` with 9 projects; with and without `ver` | 7 tasks, the «Ahora» ones first, «Ver las 12» and «12 tareas» in the header; 5 decisions, the most recent first, «Ver todas (8)», the first sentence of the why in view and the rest behind a `<details>` «Ver más»; 7 documents and «Ver los 9»; in the area, 7 projects with «Ver los 9», 5 decisions with «Ver todas (8)» and 7 documents; with `ver`, everything and no button; without headings, the sample is cut the same | fixes of the reading of F13 |
| Fixes of Juanjo's reading of F13: fonts of the design system, served by the board | `P59_f13_reading.py` | `view.html` as text, `skills/board/fonts/` and `data.py pagina` in a temporary folder | One `@font-face` per file (Space Grotesk 700, Inter 400/500/600, JetBrains Mono 400/500) with relative path `fuentes/…` and `font-display: swap`; `--display`, `--body` and `--mono` start with those families; the OFL notice next to them; nothing from outside; `data.py pagina` publishes `fuentes-<versión>/<archivo>` identical to the plugin's and its css points there | fixes of the reading of F13 |
| Fixes of Juanjo's reading of F13: the sidebar | `P59_f13_reading.py` | `indice` with `ventas--cuentas` (recent session), `ventas--precios` («En pausa»), `operacion--soporte` (last session more than 30 days ago) and a closed project in view; `edadTablero` with three hours; `syncBtn` and the CSS as text | Each project with its `data-estado-proyecto` dot (en curso, en pausa, parado, cerrado) and the word in its `data-tip`; no area with a number; «hoy», «1 d» and «15 d»; the `sync-ico` icon with the age, without the word «Sincronizar»; the 272px sidebar | fixes of the reading of F13 |
| Fixes of Juanjo's reading of F13: breadcrumb spacing and the body's width | `P59_f13_reading.py` | The CSS of `view.html` as text | 20px or more under the breadcrumbs; `main` and `footer` up to 1180px; `.lead` and `.meta` up to 36rem | fixes of the reading of F13 |

Left for the verification on the installed candidate: that the pages read well top to bottom as in the approved prototype; that the «Ver las N» link and the documents selector work when pressed; that a date chosen on the board shows; and that the sync's final message names the removed marks once (the model writes it following `board/queue.md`; the tests look at the script's lists that feed it).

## P60 · Carpeta

Scenarios approved by Juanjo Jiménez-Alfaro on 2026-12-02 in the conversation («Si»), together with his yes to taking each permissions line's path from its «de quién»: a change of an area copies «revisa los permisos de <área>», one of the root copies «revisa los permisos». Four scenarios are essential and say so in their title.

**Change of 2026-12-03, approved by Juanjo Jiménez-Alfaro in the conversation (option A).** The brief asked `carpeta` for a map `nombres` {account: name} so that the page would translate the signatures; that put e-mails in the page's data and broke the guarantee of `tests/session/test_record.py` («sin poner la cuenta en claro en los datos de la página»). Now the generator translates the signatures and `carpeta` carries no accounts: the check of `nombres` and that of the collaborator without a name change (`P60_people_and_access.py`), and the one of Ana's three signatures comes in (`P60_activity_28_days.py`). The page's sample splits the sessions between `sesiones` and `sesiones_recientes` as the generator does, and the page counts both. The approved scenario does not change.

**How they are set up.** Six files, one per scenario. The page is tested as in P59: through the pure functions of the block between `// >>> paginas` and `// <<< paginas` of `view.html` (`veCarpeta`, `indice`, `destino` and `paginaCarpeta`), run with node (with the harness of `P59_home_without_tabs.py`, which is imported) on P59's «D» extended in `P60_only_the_administrator.py`, which keeps what is shared and the other P60_* import. P60's «D» adds `D.owner`, `D.meta.carpeta` (four areas: `ventas` and `operacion` open, `personas` restricted that the account reads, `legal` restricted that it does not read, with `detalle: false`; no accounts), `D.meta.fuera` (two «Quién es quién» warnings with `personas: true` and two from the maintenance), `D.permisos` (three changes: of `ventas/`, of `operacion/` and of whoever administers; two things to check; its `revisado`), the projects `ventas--margenes` (where the account does not write), `ventas--viejo` (closed) and `legal--contratos` (restricted), the window's sessions split as the generator leaves them (those already in `sesiones` are not repeated in `sesiones_recientes`), the `decisiones` and three board marks (one «hecho» and two «fecha»). Today is 2026-12-03. The HTML is read by its `<h3>` and by the attributes `data-go`, `data-acceso-area`, `data-aviso-persona`, `data-revisado`, `data-permiso`, `data-copia`, `data-comprobar`, `data-vencida`, `data-mas`, `data-aviso-mant`, `data-persona`, `data-dia` and `data-act-area`. The generator is tested by running `build_view.py` on a copy of `tests/board/root` (without changing it: nothing was added to the sample) with `--cuenta ana@ejemplo.test`, who administers, and with `--cuenta beto@ejemplo.test`, who does not.

**How what the scenarios leave open was read.**
- Who sees «Carpeta»: `veCarpeta(D)` is true only with `D.owner` and `D.meta.carpeta`; the four cases are tested (owner who administers; non-owner with `carpeta`; owner without `carpeta`; neither `owner` nor `carpeta`). The index carries a button `data-go="carpeta"` «Carpeta» only in the first; `destino("carpeta")` and `destino("#carpeta")` give `{nivel: "carpeta"}` there and `{nivel: "inicio"}` in the others, without throwing.
- «Its data do not carry Carpeta», for the other account: `meta/estado.json` without the `carpeta` key, and no JSON of the output with a `carpeta` key whose value is an object or a list (the entries of `fuera` carry `carpeta` as the name of a folder, which is something else).
- The page's sections: «Personas y acceso», «Permisos en Drive», «Por poner al día», «Actividad por persona», «Actividad por área», each an `<h3>`, once, in that order; «a section brings X» means X is between its `<h3>` and the next.
- Personas y acceso: one `<tr data-acceso-area>` per area of `D.meta.carpeta.areas`, in its order, with who answers, each name of who collaborates, who reads it and the access word; the restricted one not read says «Restringida» and none of its texts shows anywhere on the page. The «Quién es quién» warnings, one per entry of `D.meta.fuera` with `personas`, in a `data-aviso-persona` with its text, after the rows and before «Permisos en Drive»; a maintenance warning does not show there.
- From the generator with the account that administers: `carpeta.areas` are the six areas of `guia.md`'s table in their order, each with `slug`, `nombre`, `responde`, `colabora` (list), `lee`, `acceso` and `detalle` (true or false); `acceso` «Restringida» in `personas` and `legal` and «Abierta» in the other four, which carry `detalle` true; `ventas` answers «Ana Prueba» and its `colabora` has a single entry, which names carla (her name or, since the sample does not give her one, something that contains «carla»). The `detalle` of `personas` and `legal` is not fixed: the sample does not make clear whether Ana reads them («dirección»; «Ana Prueba y Beto Prueba»).
- Permisos en Drive: a single `data-revisado` with the `revisado` date; one `data-permiso` per change, in order, with its text, its «de quién» and an «Arreglar con Claude» button whose `data-copia` is «revisa los permisos de <área>» if the «de quién» starts with «del área <área>/» (with «(responde …)» after it or without) and «revisa los permisos» if not; one `data-comprobar` per thing to check, after the changes. Without `meta/permisos`: neither `data-permiso` nor `data-revisado`, and a `data-copia` «revisa los permisos» in the section; the sentence that says there is no review is not fixed. «Never reads Drive»: `view.html` does not say `googleapis.com`, `drive.google` or `gapi` (whole word) and the `paginas` block does not call `fetch(`.
- Por poner al día: the steps of every active and readable project (also where the account does not write), that are not a heading and are not marked done, with their date (the «fecha» mark counts) overdue by more than 14 days; five `data-vencida`, from the oldest to the newest, and a `data-mas="<resto>"` that says «y <resto> más»; with four, the four and no `data-mas`. One overdue by exactly 14 days does not show. The maintenance warnings, one per entry of `D.meta.fuera` without `personas`, in a `data-aviso-mant` that brings its `guia` or, if it has none, its folder's name, inside the section and after the steps.
- The activity: the window goes from today minus 27 days to today, both inside. It counts what is in readable projects; a session is an entry of `sesiones` or of `sesiones_recientes` whose title does not carry «(tarea)», «(tablero)», «(migracion)» or «(mantenimiento)». Actividad por persona: one `data-persona` per person with activity, with `data-ses`, `data-dec`, `data-esc` (what was written in their sessions), `data-pub` (what was published in their sessions) and `data-dias` (distinct days with a session); no person shows as an account: the generator translates each signature («Sesión de:», «Decidió:») to its name from «Quién es quién», and three signatures of Ana in the generator's sample («Ana», `ana@ejemplo.test` and «Ana Prueba») all three show as «Ana Prueba». Actividad por área: one `data-act-area` per readable area (also the one that had nothing, at zero), with `data-ses`, `data-dec`, `data-pub` and `data-mov` (projects with some session or decision in the window). No selector: neither `<select` nor `data-periodo` on the page.
- **The strip of days** (the brief did not fix how it is recognized): inside each `data-persona`, exactly 28 elements `data-dia="<AAAA-MM-DD>"`, one per day of the window, from the oldest to today. Which cells are marked is seen on screen; the number of days with a session is given by `data-dias`.
- **Added:** the generator's `carpeta` brings no account (whoever collaborates without a name shows «sin nombre en «Quién es quién»»); a person whose only session is 28 days old does not show in «Actividad por persona» and their area counts zero sessions; in «Por poner al día» neither a step of a closed project, one of a restricted project, one that a «fecha» mark takes to the future, a heading with a date nor one without a date show.

Today five fail, as they should: the `paginas` block defines neither `veCarpeta` nor `paginaCarpeta`, the index does not carry «Carpeta», `destino("carpeta")` gives the home and the generator does not write `carpeta`. The size one already passes (`view.html` 111,976 bytes, `build_view.py` 138,319): it guards that P60 does not take them above.

| Title it prints | File | Situation | Must happen | Turns it green |
|---|---|---|---|---|
| Only whoever administers sees «Carpeta» (esencial) | `P60_only_the_administrator.py` | Four «D» (owner or not, with `carpeta` or without) and the generator with Ana and with Beto | Entry «Carpeta», `veCarpeta` and `destino("carpeta")` only for the owner who administers; otherwise, no entry and `destino` to the home without error; `carpeta` in Ana's `meta/estado` and no `carpeta` data in Beto's | P60 |
| Personas y acceso shows what is declared (esencial) | `P60_people_and_access.py` | P60's «D» and the generator with Ana | The five sections in order; one row per area with its own; the restricted one not read, «Restringida» and nothing else; the «Quién es quién» warnings below; the generator's `carpeta.areas` with the six areas of `guia.md` | P60 |
| Permisos en Drive shows the last check (esencial) | `P60_permissions_in_drive.py` | The «D» with `meta/permisos` and without; `view.html` as text | Date, one line per change with its «de quién» and its «Arreglar con Claude» with its path's phrase, what has to be checked below; without a review, «revisa los permisos»; no Drive API nor `fetch` | P60 |
| Por poner al día | `P60_to_bring_up_to_date.py` | Six steps overdue by more than 14 days among others that do not count; then four | Five, from the oldest, and «y 1 más»; with four, the four without «más»; the maintenance warnings below | P60 |
| Activity covers 28 days (esencial) | `P60_activity_28_days.py` | Sessions and decisions inside, on the edge and outside the window, and some that are not sessions | The counts of each person and each area; the names from «Quién es quién»; 28 days in the strip; nothing from 28 days ago; no selector | P60 |
| Size | `P60_size.py` | `view.html` and `build_view.py` | Each below 262,144 bytes | already passes |

Left for the verification on the installed candidate: that the page reads well top to bottom; how the strip of days and the bars look; that «Arreglar con Claude» and «revisa los permisos» really copy when pressed; and that, in the real artifact, whoever opens a board without being its owner does not see the «Carpeta» entry (the tests look at it through `D.owner`).

## P61 · Development on the board

Scenarios approved by Juanjo Jiménez-Alfaro on 2026-12-02 (phase F13 of 2.0.0), with an answer of his from the same day: a pre-2.0.0 design without «Alcance» or without «Lo que está abierto» shows what it has, and a line names the parts it lacks; nothing is shown empty. Three scenarios are essential and say so in their title.

**How they are set up.** Five files, one per scenario; `P61_drawings_as_pages.py` also carries the case from the verification of F13's candidate. `P61_page_top_to_bottom.py` keeps what is shared and the others import it: the sample root `MUESTRA` of `P05_readers.py` written into a temporary folder (with changes and added files), the board's generator run on it as in P05's `generar()`, the development skill's `drawings.py` run on it (`python3 -I plugins/decisionbits-local/skills/development/drawings.py <raíz> <área/proyecto>`, and with `--datos`), and the «D» of `P59_home_without_tabs.py` with a development project added here (`ventas--portal`, `desarrollo: true`, and `D.desarrollo = {ventas--portal: …}`). The page is tested through `paginaProyecto(D, id, ver)` of the block `// >>> paginas` … `// <<< paginas` of `view.html`, run with node as in P59, and is read by its `<h3>` and by the attributes `data-proto`, `data-fase`, `data-fases-cerradas`, `data-pieza` and `data-estado`. The development data are read from `desarrollo/ventas--portal.json`, which the generator writes. The two drawing pages are read by the data they carry inside (`<script type="application/json" id="datos">`) and as text; that the drawing comes out of those data is only seen in a browser.

**How what the scenarios leave open was read.**
- «After Últimas sesiones»: the three `<h3>` «Qué es», «Prototipos» and «Fases y piezas» are there once each, after P59's five and in that order.
- «Qué es» brings the objective, each point of «Alcance» as an `<li>`, the steps of «Cómo funciona», the rules and the points of «Lo que está abierto». In the data: `diseno.alcance`, `no_entra`, `como_funciona`, `reglas`, `abierto` and `faltan` (empty, or not naming what the design has).
- Juanjo's answer: with the sample as it is (without «Alcance» or «Lo que está abierto»), `diseno.faltan` names both; on the page, «Qué es» still brings the objective, says «Alcance» and «Lo que está abierto» only once each (in the line of what is missing) and has no empty lists.
- The prototypes: one per prototype with `data-proto="<nombre>"`; the one with an address is `<a href="…" target="_blank" rel="noopener">`. In the data, `{"nombre", "url"}` or `{"nombre", "ruta"}`, from the bullets `- <dirección o ruta> · <qué muestra> · <fecha>` of «## Prototipos».
- «Fases y piezas», on data written by hand (two closed phases, one in progress with a piece «unida» and another «en curso», and a pending one with a piece without a state): the date of the last follow-up between the `<h3>` and the first phase; one `data-fase` per phase not closed, with «<n> de <m> entregadas»; the closed ones together in a single `data-fases-cerradas="2"`, without their pieces; each piece with its `data-pieza` and its `data-estado` (empty if it has none). Which state counts as «entregada» the scenarios do not say: for the phase in progress a number from 0 to 2 is enough; for the pending one, without states, it has to be «0 de 1».
- Without the development data yet (no entry in `D.desarrollo`, or no `D.desarrollo`), the page comes out without error, with its five sections from P59 and without phases or pieces; what the loading line says is not looked at.
- «Without tabs or drawing»: neither `<svg` nor `role="tab"`/`role="tablist"` in `paginaProyecto`'s HTML.
- `drawings.py`: it exits with 0, says the paths of `modelo-de-datos.html` and `arquitectura.html`, and leaves them in `entregables/` next to `arquitectura.md`; the model's data name the sample's four entities, and the architecture's, its four components and its three pieces of infrastructure. Afterwards, the generator lists both in `prototipos` with their path from the root, and leaves them the same byte for byte and with the same modification date. With `--datos` it prints a JSON with the keys `modelo-de-datos` and `arquitectura` and writes nothing. Without the «Desarrollo» section (`ventas/campana`) or without technical tables, it exits with 2 and writes nothing.
- «Without state»: not a single `estado` key in the pages' data, nor the classes `s-hecha`, `s-en_curso`, `s-pendiente` in the file. «Nothing from outside»: neither `src="http`, `src="//`, `<link href="http`, `@import`, `url(http`, `fetch(`, `XMLHttpRequest` nor `import(`.
- «No link if there is no page»: the sample with an `arquitectura.md` (header and technical tables) and without the pages: `prototipos` does not bring «Modelo de datos» or «Arquitectura» or anything ending in those `.html`, the generator does not write them, and `paginaProyecto` on those data comes out without error, with its «Prototipos» section and without those `data-proto` or links to those files.
- «The drawing code leaves»: in `view.html` and `build_view.py` as text, neither `>>> trazado`, `trazarDesarrollo`, `dev-svg`, `datos_disposicion`, `datos_por_grupos`, `el_sistema(`, `componentes_flujo` nor `infraestructura_contenedores`; in `view.html`, at most two `<svg` (the project type's icons), each closed within 400 characters and with only `<path` inside. Each file below 262,144 bytes; the test prints both sizes for the pull request.
- **Added:** a prototype with a path besides the one with an address; `drawings.py` also with the tables in `arquitectura.md` and not in the design; the two pages do not say «unida» or «en curso» even if the «Pieza» column of `arquitectura.md` points to pieces with those states in the follow-up; and the data the generator writes carry no drawing key (`entidades`, `conceptos`, `componentes`, `infraestructura`, `grupos`, `datos_disposicion`, `componentes_flujo`, `infraestructura_contenedores`, `sistema`) at any level, which goes with scenario 5.

Today all five fail, as they should: `drawings.py` does not exist; the generator does not write `alcance`, `abierto`, `faltan` or `prototipos` and does write the drawing data; `paginaProyecto` does not bring «Qué es», «Prototipos» or «Fases y piezas»; and `view.html` still carries the `trazado` block and its drawing code, and `build_view.py`, `datos_por_grupos` and `el_sistema(`. The sizes are already below: 111,976 and 138,319 bytes.

**What whoever builds has to retire.** That the development data stop carrying `entidades`, `conceptos`, `componentes` and `infraestructura` and that the `trazado` block leaves `view.html` clashes with tests of active pieces that look at them (P05, and those of the drawings that import the `trazado` block, like P19–P21): they are retired or moved with the code, as rule 1 of `CLAUDE.md` says, in the same commit.

| Title it prints | Situation | Must happen | Turns it green |
|---|---|---|---|
| The page reads top to bottom (esencial) | The generator on the sample with «Alcance», «Lo que está abierto» and «Prototipos», and on the sample as it is; `paginaProyecto` of `ventas--portal` with data by hand, from an old design, with no data yet, and that of `ventas--cuentas` | The data of «Qué es», the prototypes and the plan with the last follow-up; `faltan` names what is missing; the three sections after «Últimas sesiones» with their own; the prototype with an address is a link that opens outside; the closed phases together; no `<svg` or tabs; an old design names what it lacks once and nothing empty; without data, without error; a project without «Desarrollo», none of this | P61 |
| Data model and architecture as pages (esencial) | `drawings.py` on `ventas/portal` (tables in the design and in `arquitectura.md`), with `--datos`, on `ventas/campana` and without technical tables; the generator afterwards | The two pages next to `arquitectura.md` with their data; the generator lists them in `prototipos` and does not touch them; `--datos` prints without writing; the error cases exit with 2 without writing | P61 |
| No state on the drawings | `drawings.py` with the tables in `arquitectura.md` and its «Pieza» column | No `estado` key, no «unida» or «en curso», no state `s-*` classes and nothing loaded from outside | P61 |
| No link if no page | The sample with `arquitectura.md` and without the pages; `paginaProyecto` with those data | Neither «Modelo de datos» nor «Arquitectura» in `prototipos` or on the page, and no error | P61 |
| The drawing code leaves the board (esencial) | `view.html` and `build_view.py` as text, and the generator on the sample | None of the drawing code's names; at most the two icons' `<svg`; each file below 262,144 bytes, with their sizes printed; the data without drawing keys | P61 |
| Verification of F13's candidate: an archived project's pages go beside its architecture | `P61_drawings_as_pages.py`: `ventas/portal` moved to `ventas/_ARCHIVO/portal`; `drawings.py` on `ventas/portal` | It exits with 0; the two pages in `ventas/_ARCHIVO/portal/entregables/`; no new `ventas/portal/` folder | P61 |
| Fixes of Juanjo's reading of F13: the development page shows its design | `P61_f13_reading.py` (fixes approved by Juanjo on 2026-12-03, «Sí y opción A») | The generator on the sample with the design in English («Objective», «Scope» with «Out of scope:», «How it works», «Rules», «Open»); `paginaProyecto` of `ventas--portal` with the data by hand, with a plan and without | The objective, the scope, what is out, how it works, the rules and what is open read the same as in Spanish, and `faltan` empty; «Qué es» without «El diseño no tiene»; `data-doc-dev` «diseno» and «plan» with their path in the folder, and without a plan only the design | fixes of the reading of F13 |
| Fixes of Juanjo's reading of F13: pieces link to their pull requests | `P61_f13_reading.py` | The sample's follow-up with a «Pull request» column («#12» and «otra/cosa#14») and without it; `paginaProyecto` with P03 with `pr` and P04 without | `pr` of P01 with the section's repository and of P02 with its own, none in P03 or without the column; P03's chip is an `<a>` to its pull request that opens outside, with its tooltip; P04's is not | fixes of the reading of F13 |

Left for the verification on the installed candidate: that a development project's page reads well top to bottom; that the drawings of the two pages look good and stay readable (the geometry is already tested by the tests of the `trazado` block, which move with it to the new page, not by these); that pressing a prototype on the board inside Claude opens it; and dark mode.

**Changed in 2.0.0 by P61 (decisionbits-product/plugin#2026-12-01-6, method#2026-12-02-19).** The data model and the architecture leave the board and are two pages written by the development skill's `drawings.py`, without any piece's state. Which guarantee goes where:
- The drawings' data (P05 scenarios 1 and 3, P10, P11, P16 to P18, P27, P28): `pestana()` of `P05_readers.py` joins to the board's data those of the two pages (`drawings.py --datos`), in the same shape as before; the tests do not change.
- The layout (P19 to P21, P27, P28): it is read in `skills/development/drawing.html` instead of `view.html` (`DIBUJO` in `P21_lines_that_follow.py`); the title «Arquitectura técnica» (P28) and the «Todas las relaciones» button (P27), there too.
- The detail window (P15, scenarios 1 to 3): it is looked for in `drawing.html`, for the boxes; on the board a piece no longer opens a window. The icon (scenario 4) stays in `view.html`.
- P26, scenarios 3 to 5: the page no longer has columns, a «técnica» mark, «decisión pendiente» or «Cierre de fase»; they are narrowed to the data (`para_antes`, `tecnica`, `horas_cierre`), which are still read.
- P36, scenario 1: the board no longer opens a piece's window with its scenarios; it is narrowed to `read_plan`. The essential one stays in the plan and in this summary, where the verification looks for it.
- **Retired:** `P34_lo_construido_en_los_dibujos.py` (P34 leaves the active ones) and `P47_base_entregada.py`: they checked each box's state, which the decision removes from the drawings; no guarantee is left without a place except that one, which P61 replaces with its scenario 3 (no state on the drawings). P47 stays active with its other two files.

## P68 · What is closed, out of view

Scenarios approved by Juanjo Jiménez-Alfaro on 2 December 2026, without changing a word. That same day, in the session that commissioned these tests, he decided three additions, which go in the tests as «Added:» cases: (a) the first move to `_ARCHIVO` raises the root's «Versión mínima del plugin»; (b) archiving without finishing carries its own Estatus marker, «Proyecto archivado sin terminar el AAAA-MM-DD.»; (c) a move whose destination already exists is refused. Four scenarios are essential and say so at the end of their title, which is where the plan's reader (P36) looks for it.

**How they are set up.** Seven files, one per scenario, each with `flujo.principal("P68", …)`. Each case writes into a temporary folder a small root like those of P57 and P66: `guia.md` titled «Prueba · esta carpeta», with the areas `ventas` (Ana Pérez) and `compras` (Pedro Gil), and `eventos` (Ana Pérez) where the scenario needs it; «Quién es quién» with Ana Pérez, Pedro Gil and Rosa Díaz (`@prueba.mx`); `metodo.md`; each area with its `area.md` and its «Proyectos» block; each project with `proyecto.md` (Estatus, Objetivo, Siguientes pasos, Quién participa), `decisiones.md`, `sesiones.md`, `entregables/`, `taller/` and `fuentes/`. The plugin's scripts run as subprocesses, with `python3 -I` (`verify.sh` with `bash`), from the repository's root. The date of the closes is today's in America/Mexico_City, as `close.py` works it out, which is called with `--cuenta`, `--cualquier-fecha` and `--sin-rotar`, as in P57. «Nothing was written or moved» means the whole root (each file with its content and each folder) stays the same.

**How what the scenarios leave open was read.**
- **The areas table carries the «Acceso» column with «abierta»**, today's form, and not P57's «Quién lee: todos»: with that one, `permissions.py` takes every area as restricted and `verify.sh` counts it as 1.21's structure. `guia.md` says «Contexto común: Ana Pérez», so Ana's maintenance looks at the whole root and sees `compras/licitacion`.
- **What «closed» is.** An Estatus that starts with «AAAA-MM-DD · **Proyecto terminado el AAAA-MM-DD.**» or (added b) «**Proyecto archivado sin terminar el AAAA-MM-DD.**». Reopening is a close with an Estatus that starts with neither marker («**Se retoma el proyecto.**»), on the logical path `ventas/campana`.
- **The project keeps its `area/proyecto`.** `open.py ventas/campana` (and `ventas/feria`, `eventos/feria2025`) finds the archived project and prints its header with the logical path, `=== PROJECT ventas/campana/proyecto.md`, without `_ARCHIVO`; the decisions' identifiers do not change because the headers «## fecha · título» of `decisiones.md` stay the same.
- **`movidos`.** `close.py`'s JSON brings `"movidos": [{"de": …, "a": …}]`, with paths relative to the root, so that the session repeats the move on the computer.
- **The minimum version (added a).** It is 2.0.0's minimum and the constant `ESTE_PLUGIN` of `close.py`, read from its source (today 1.32.5, so today the test expects 1.32.5; with `release.sh` at 2.0.0 it will expect 2.0.0). The version with which the first paragraph of «## Versión mínima del plugin» starts is looked at, in a root without the section and in another with 1.26.0. It is tested with `close.py`, as the brief says; that the maintenance's first move also raises it is not tested here.
- **«A citation to `entregables/x.md` resolves there».** Today no reader checks `basado_en`: `verify.sh` gives no finding with `viejo.md` wherever it is. The test requires that `verify.sh` does not take the citation as lost or broken after the move, and that the opening of `ventas/campana` does not say in its WARNINGS that `viejo.md` is missing; that the citation can be followed to the archived one is left for the verification.
- **«The board does not count it as in force»**: in `proyectos/ventas--campana.json` no `viejo` deliverable has `"estado": "vigente"` and `entregables_vigentes` is 1.
- **The readers (scenario 3).** The copy: with the listing of `ventas/` noted by `mirror.py listado`, the rounds of `mirror.py rutas <copia> ventas/feria` (what exists is copied from the root; what does not is noted with `mirror.py falta`) ask for something of `ventas/_ARCHIVO/feria/` and nothing of `ventas/feria/`. `ask`: its `SKILL.md` names `_ARCHIVO`. The permissions: `permissions.py --plan` lists `- project ventas/feria/` (the project carries «Colabora: Rosa Díaz», which is what today makes `--plan` list it) and `- restricted folder ventas/feria/restringido/`, and no line names `_ARCHIVO`. The board: `proyectos/ventas--feria.json` with `"cerrado": true` and without `"motivo": "sin-carpeta"`, and `areas/eventos.json` without `"motivo": "sin-carpeta"`. «Says it is missing» is a line with «no existe», «no se encuentra», «no se pudo leer», «sin carpeta», «no está», «no hay carpeta», «does not exist», «is not found» or «could not be read» that names what is archived.
- **The stalled project (scenario 5).** Stalled is: its last session was 60 days ago, it has two open steps and its Estatus does not say «en pausa»; the threshold of days is set by the piece (the test uses 60). The offer is a single line of `open.py`'s WARNINGS block that contains «retomar», «pausa», «fecha de revisión», «archivar sin terminar» and «Ana Pérez», the owner. «Only with its owner's decision»: the close with the archive-without-finishing marker is refused without «decisiones», and also from the account of Rosa Díaz, who collaborates in the project, even if she brings the decision; with Ana's and the decision «Se archiva portal sin terminar» (which says which step is left and which passes to `compras/proveedores`) it is moved to `ventas/_ARCHIVO/portal/` and the decision stays in its `decisiones.md`.
- **The maintenance (scenarios 4, 6 and 7).** `maintenance.py <raíz> --cuenta ana@prueba.mx --hoy <hoy>` prints the `=== IN_VIEW` block with one line per thing: its path and its destination; that of `compras/licitacion` names Pedro Gil. Each `--mover <ruta>` is the yes of whoever asks for it; each move prints a line «MOVED <de> -> <a>» and each refusal a «REJECTED <ruta> …». With two `--mover` that can be done, it exits with 0. The calls carry no `--plugin`: moving does not depend on it. Moving an open project is refused and moves nothing.
- **The access (scenario 7).** On the computer, moving is renaming the same folder: the inode of `ventas/feria` and of `ventas/feria/restringido` (with the maintenance) and of `ventas/campana` and its `restringido/` (with the close) is the same in the new place; and `permissions.py --plan` still asks to look at `restringido ventas/feria/restringido/` afterwards.
- **Beyond the scenarios (mine, not Juanjo's):** in `P68_archived_area.py`, the case «Beyond the scenario: verify.sh does not take _ARCHIVO for an area»: `verify.sh` does not give `_ARCHIVO` as an area without `area.md`, a folder that is not a project or a badly placed folder name. It is scenario 3's reading («no reader takes what is archived as lost») for the reader that checks the structure. If Juanjo does not want it, it is removed without touching the rest.

Today all seven fail, as they should: `close.py` moves nothing nor brings `movidos`, does not refuse an occupied destination or archiving without finishing without its owner's decision; `open.py`, `mirror.py rutas`, `permissions.py --plan` and the board do not find what is in `_ARCHIVO`; `verify.sh` takes the archived area as without a folder; `maintenance.py` has no `A_LA_VISTA` and does not understand `--mover`; the opening does not offer the three ways out; `ask/SKILL.md` does not name `_ARCHIVO`.

| Title it prints | File | Situation | Must happen | Turns it green |
|---|---|---|---|---|
| Closing a project moves it (esencial) | `P68_close_moves.py` | Ana closes `ventas/campana` with «Proyecto terminado el <hoy>.», opens it and reopens it | It exits with 0; it ends up in `ventas/_ARCHIVO/campana/` with the new Estatus; `movidos` says so; the headers of `decisiones.md` the same; `open.py ventas/campana` exits with 0, prints `=== PROJECT ventas/campana/proyecto.md` and does not say it is missing; reopening brings it back to `ventas/campana` with its `movidos` | P68 |
| Added: the first move into _ARCHIVO raises the root's «Versión mínima del plugin» | `P68_close_moves.py` | The same close in a root without the section and in another with 1.26.0 | `guia.md` says 2.0.0's minimum and `ESTE_PLUGIN` | P68 |
| Added: a move whose destination already exists is refused | `P68_close_moves.py` | `ventas/_ARCHIVO/campana/` already exists | It does not exit with 0, brings «error», the root the same | P68 |
| Replacing a deliverable moves it (esencial) | `P68_replace_moves.py` | A close sets `viejo.md` to `reemplazado`; `nuevo.md` cites it in `basado_en` | It exits with 0; `entregables/_ARCHIVO/viejo.md` with `estado: reemplazado` and `viejo.md` out of view; `movidos` says so; `verify.sh` does not take the citation as lost; the board does not count it in force (`entregables_vigentes` 1) | P68 |
| Added: a move whose destination already exists is refused | `P68_replace_moves.py` | `entregables/_ARCHIVO/viejo.md` already exists | It does not exit with 0, brings «error», the root the same | P68 |
| Every reader finds what is archived (esencial) | `P68_readers.py` | A root with `ventas/_ARCHIVO/feria/`, `entregables/_ARCHIVO/viejo.md` and `_ARCHIVO/eventos/` | The opening opens `ventas/feria` and does not take `viejo.md` as lost; the copy asks for `ventas/_ARCHIVO/feria/…`; `ask` names `_ARCHIVO`; `--plan` lists `ventas/feria` and its `restringido/` without naming `_ARCHIVO`; the board gives feria `cerrado` and writes `areas/eventos.json`; nobody says it is missing | P68 |
| An archived area | `P68_archived_area.py` | `eventos` archived in `_ARCHIVO/eventos/`; in another root, still at the root, and `--mover eventos` | `verify.sh` does not say it has no folder; `open.py eventos/feria2025` opens it; the maintenance moves it with «MOVED eventos -> _ARCHIVO/eventos» and `guia.md` keeps its row | P68 |
| Beyond the scenario: verify.sh does not take _ARCHIVO for an area | `P68_archived_area.py` | The root with `_ARCHIVO/eventos/` | No finding gives `_ARCHIVO` as an area, a folder that is not a project or a badly placed name | P68 |
| A dormant project | `P68_stalled_project.py` | `ventas/portal` without a session for 60 days, with two steps; `ventas/pausado` «en pausa» | One WARNINGS line with the three ways out and Ana Pérez; none for the paused one; archiving without finishing is refused without a decision and from Rosa's account; with Ana's decision it is moved to `ventas/_ARCHIVO/portal/` | P68 |
| Added: archiving without finishing uses its own Estatus marker «Proyecto archivado sin terminar el AAAA-MM-DD.» | `P68_stalled_project.py` | Ana archives `ventas/portal` with that marker and her decision | It is taken as a close: it is moved, `movidos` says so and the Estatus keeps the marker | P68 |
| Moving what exists (esencial) | `P68_maintenance_moves.py` | `ventas/feria` closed, `viejo.md` replaced, `eventos/` archived and `compras/licitacion` closed, all in view; Ana's account | `IN_VIEW` lists them with their destination and `compras/licitacion` with Pedro Gil; without `--mover` nothing changes; with `--mover` the two asked for are moved («MOVED …») and nothing else; `compras/licitacion` and `ventas/campana` (open) give «REJECTED» and are not moved | P68 |
| Access is kept | `P68_access.py` | `--mover ventas/feria` and the close of `ventas/campana`, both with `restringido/` | Same inodes in the new place; `--plan` still lists `restringido ventas/feria/restringido/` | P68 |
| Fixes of F13's review: a move on the computer never nests a folder or overwrites a file | `P68_copy_and_computer.py` | `close.py --sin-fechas` on a copy: the replacement of `viejo.md` with `entregables/_ARCHIVO/viejo.md` in the `--listado` and not in the copy; the close of `ventas/campana` with `ventas/_ARCHIVO/campana` in the non-recursive listing of `ventas/_ARCHIVO` noted by `mirror.py listado`; and a replacement without an occupied destination | The first two do not exit with 0, bring «error» (the first names the destination), do not bring «mover» and the copy stays the same; the third's recipe and «Out of view, after returning» of `close.md` say `test -e` and `mv -n`, and no bare `mv`; `close.md` says that with the connector nothing is moved if `_ARCHIVO` already has an element with that name | fixes of F13 |
| Fixes of F13's review: over the copy, the opening finds what is archived (esencial) | `P68_copy_and_computer.py` | The root of `P68_readers.py` with a decision of `ventas/_ARCHIVO/feria` of 2026-11-26 that «Afecta a: ventas/campana»; the copy by rounds of `mirror.py rutas … ventas/campana`, with the project's listing and without listing `ventas/` first; and another copy with only `guia.md`, `metodo.md` and the `area.md` of `ventas` and `compras`, with `eventos/area.md` noted as «falta» | The rounds ask for `ventas/_ARCHIVO/feria/decisiones.md` and `_ARCHIVO/eventos/area.md` when their place is missing; `open.py`'s WARNINGS says «Le afecta una decisión de ventas/feria»; `open.py --minima` gives `eventos` as archived, never «aún no se creó», «no está sincronizada» or «no se pudo leer» | fixes of F13 |
| Fix 10 of F13's review: over the copy, a project's destination is checked before planning | `P68_review_154.py` | `close.py --sin-fechas` closes `ventas/campana` on a copy with its state and the project's listing noted: without a listing of `ventas/_ARCHIVO`; with the non-recursive listing of `ventas/_ARCHIVO` with `campana`; with that listing without `campana`; and with the non-recursive listing of `ventas` without `_ARCHIVO` | The first does not exit with 0, its «error» names `ventas/_ARCHIVO` and the copy stays the same; the second is refused naming `ventas/_ARCHIVO/campana`, without writing; the third and the fourth plan the move in «mover»; `close.md` says that `<area>/_ARCHIVO` is listed non-recursively before closing or reopening | fix 10 of F13 |
| Fix 10 of F13's review: a truly missing archived area keeps the old wording | `P68_review_154.py` | `open.py --minima` on a real disk with `eventos` archived in `guia.md`: without its folder anywhere, and with `_ARCHIVO/eventos/` empty | Without a folder, no line of `eventos` says «fuera de la vista»; with `_ARCHIVO/eventos/`, it shows as archived | fix 10 of F13 |
| Fix 10 of F13's review: one round less for an archived area's projects | `P68_review_154.py` | The copy by rounds of `ventas/campana` on the root of `P68_readers.py`, with `eventos` archived; and `session/SKILL.md` | The rounds never ask for `eventos/_ARCHIVO/…` and do ask for `_ARCHIVO/eventos/feria2025/…`; `session/SKILL.md` gives no number of rounds | fix 10 of F13 |
| Fix 11 of F13's review: a reopening moves back whatever the account | `P68_review_155.py` | `ventas/_ARCHIVO/campana` finished, whose owner is Rosa Díaz (collaborates in `ventas`); a close with «En marcha» from Ana's account (answers for the area) and, in another root, from Rosa's | Both exit with 0, the project ends up in `ventas/campana` and not in `_ARCHIVO`, without «sin_mover»; what the answer says about `campana` and the view says it comes back into view, never «queda a la vista», «the maintenance se lo propone» or «fuera de la vista» | fix 11 of F13 |
| Review of #158: a reopening without an account or from outside the project does not move it | `P68_review_155.py` | The same root; a close with «En marcha» without `--cuenta` and, in another root, from `fuera@ejemplo.com`, who does not write in the project | Without an account: it exits with 0, the project stays in `ventas/_ARCHIVO/campana` and the move goes to «sin_mover». From outside: it does not exit with 0 and nothing changes in the root. Besides, the maintenance's trace next to a stray folder does not exit with 0 and writes nothing, and a pause with «p. ej.» or with «Se revisa el …» in the following sentence silences the warning | review of #158 |
| Fix 11 of F13's review: the close refuses beside a stray folder | `P68_review_155.py` | `ventas/_ARCHIVO/campana` finished and a stray folder `ventas/campana/` with a `sesiones.md`; Ana closes a session of `ventas/campana` | It does not exit with 0; the error names `ventas/campana` and `ventas/_ARCHIVO/campana` and Ana Pérez, who solves it; the root stays the same | fix 11 of F13 |
| Fix 11 of F13's review: the pause's review date | `P68_review_155.py` | Three projects without a session for 60 days and with two steps: «En pausa desde el <hace 60>; is reviewed on 2099-01-15», «En pausa del <hace 60> al 2099-01-15» and «En pausa desde el <hace 60>; se revisa el <hace 5>» | The first two without the stalled-project warning; the third with the warning, which gives the date of 5 days ago | fix 11 of F13 |
| Fix 11 of F13's review: the maintenance proposes the new form of an archived area's row | `P68_review_155.py` | The row of `eventos` says «Archivada: 2026-10-01. …»; that of `ferias`, nothing, and its `area.md` «Área archivada el 2026-11-01» | `maintenance.py` without `--mover` gives one line per area that names `guia.md`, «Archivada el <fecha>» and Ana Pérez, who answers for the context; none for `ventas`; the root stays the same | fix 11 of F13 |
| Fix 12 of F13's review: an archived area's closed projects can still be in <area>/_ARCHIVO | `P68_review_154.py` | The root of `P68_readers.py` with `eventos` archived in `guia.md` but still in its place, and `feria2025` closed in `eventos/_ARCHIVO/` with a decision of 2026-11-26 that affects `ventas/campana`; the copy by rounds of `ventas/campana` and `open.py` on it | The rounds ask for `eventos/_ARCHIVO/feria2025/decisiones.md`, after the places of `_ARCHIVO/eventos/`; WARNINGS says «Le afecta una decisión de eventos/feria2025» | fix 12 of F13 |
| Fix 12 of F13's review: a collaborator who would move nothing is not refused | `P68_review_154.py` | Rosa Díaz collaborates in `ventas` and does not answer for `campana`; she closes `ventas/campana` with «Proyecto terminado el <hoy>.» on a copy with its state, without a listing of `ventas/_ARCHIVO` | It exits with 0 and without «error»; «sin_mover» brings `ventas/campana`; nothing in «mover»; `proyecto.md` carries the Estatus that closes | fix 12 of F13 |
| Fix 12 of F13's review: a reopening's destination is checked, and close.md names its parent folder | `P68_review_154.py` | `ventas/_ARCHIVO/campana` finished, with its listing noted; Ana reopens it with «En marcha» on the copy: without a listing of `ventas`, and with the non-recursive listing of `ventas` without `campana`; and `close.md` | The first does not exit with 0, its «error» names `ventas` and the copy stays the same; the second plans to bring it to `ventas/campana` in «mover»; `close.md` says «the destination's parent folder» | fix 12 of F13 |

Left for the verification on the installed candidate, on a TuOpinas test root in Google Drive:
- That a folder with limited access moved in Drive (with the computer's console or with the Drive connector) keeps its limited access and stays out of reach of the server's account: who has access to `restringido/` is looked at in Drive, before and after.
- That the session repeats on the computer each move the close returns in `movidos`, and that afterwards the folder is as in the container.
- How the board's page shows an archived project and area.
- The order of `_ARCHIVO` in Finder, Windows Explorer and Drive. SharePoint is not checked: Juanjo Jiménez-Alfaro accepted the gap on 2 December 2026.
- That a citation to an archived deliverable can be followed to it (today no script checks `basado_en`).

## P78 · The usage counter

Scenarios from the F14 build brief (`taller/encargo-construccion-F14-P78.md`), approved by Juanjo Jiménez-Alfaro on 3 December, and from decision decisionbits-product/plugin#2026-12-03-4: each opening downloads, once per conversation, two files from a public release of `decisionbits/plugins` (tag `uso`), and GitHub counts the downloads. Nothing else is sent.

**How they are set up.** `P78_usage_counter.py` builds a small root titled «Prueba · esta carpeta» that is also the copy (with `mirror.py instantanea`), starts in its own process an HTTP server that plays GitHub and notes each request with its raw headers, and runs `open.py --minima` and `open.py <proyecto>` with `--sin-fechas`. `open.py` reaches the server through `DECISIONBITS_USO_URL`, which only the tests read. Each root has its own temporary folder (`TMPDIR`), where the once-per-conversation marker goes. The surface is set in the environment: `CLAUDE_CODE_REMOTE_ENVIRONMENT_TYPE=cloud_default` (cloud), a `PATH` that starts with `/opt/cowork/` (desktop) or neither of the two (unknown).

**How what the scenarios leave open was read.**
- The bucket is the sha256 of the title in UTF-8, read as an integer, modulo 512, in three digits (`r-052.txt`); the title is the first «# » line of `guia.md`, without the «# ».
- The version is `open.py`'s `ESTE_PLUGIN`, the one `release.sh` raises.
- «The same as without a server»: the same opening on a twin root, with the URL on a closed port, compared without the time of «ahora:» or the root's temporary path. In S3 the reference is the twin with the counter off (`DECISIONBITS_USO_URL=no`), and «at most 3 seconds more» is measured adding the minimal and the complete, with half a second of slack for the process's start.
- «A server that does not answer»: it accepts the connection and never responds.
- «No headers apart from urllib's»: only `Host`, `User-Agent` (`Python-urllib/…`), `Accept-Encoding` and `Connection`; neither the request line nor the headers carry the title, the account, the folder's name or its path.
- «The opening says nothing about it» (S4): no line of the minimal or the complete says «contador», «uso de», «usage» or «telemetr…».
- S5 closes with `close.py` an entry whose «Sesión de:» is «Ana Pérez con Decisionbits Local 2.0.0», and looks at the last «Sesión de:» of `sesiones.md`: it ends in the surface's word, only once.
- S6: `open.py` and the `context_core` module that carries «uso» in its name are read with Python 3.9's grammar and import only the standard library, `context_core` and `mirror` (of the plugin itself, which `open.py` already imported; `espejo` before P62); with a `python3.9` on the machine, `open.py --minima` is also run with it and counts two requests. It needs Python 3.10 or later to run the test (`sys.stdlib_module_names`).

When written, «A root that says no» passes (nothing is requested yet) and the rest fail, as they should: `open.py` does not count yet and `close.py` does not put the surface.

| Title it prints | Situation | Must happen | Turns it green |
|---|---|---|---|
| An opening counts once | The minimal and the complete in the same conversation, in the cloud | Exactly two GETs: `r-<n>.txt` and `v-<versión>-nube.txt`; the same output and the same code as without a server | P78 |
| Nothing else leaves | A minimal opening | No query, no headers apart from urllib's, without the title, the account or the path; the bucket, three digits | P78 |
| Without network nothing changes | A server that stays silent, one that gives 404 and one that gives 500 | Same output, same code, at most 3 seconds more | P78 |
| A root that says no | `guia.md` with «Contador de uso: no» | No request, and the opening does not mention it | — (already passes) |
| The surface | Cloud, desktop and neither | `v-<versión>-<superficie>.txt` and `close.py`'s «Sesión de:» ending in that word | P78 |
| Size and dependencies | `open.py` | Only the standard library, `context_core` and `mirror`; it runs with Python 3.9 | P78 |

## P77 · The invitation to register

Scenarios from decision decisionbits-product/plugin#2026-12-03-3: 1, 4 and 5 approved by Juanjo Jiménez-Alfaro on 2026-12-03, and 2, 3 and 6 on 2026-12-04. Whoever answers for the common context sees only once a two-line invitation to register at `https://decisionbits.com/register`: when mounting the root (skill `new`) or in their first opening with 2.0.0; the close of that session notes it in `guia.md` and it does not come back.

**How they are set up.** `P77_invitation_to_register.py` builds, like P78, a small root titled «Prueba · esta carpeta» that is also the copy (`mirror.py instantanea`). Ana Pérez (`ana@muestra.mx`) answers for the common context and for `ventas`; Beto Ruiz (`beto@muestra.mx`) collaborates in `ventas`; its section is «## Versión mínima del plugin» with `1.0.0`. It runs `open.py --minima` and `open.py ventas/campana` with `--cuenta` and `--sin-fechas`, and `close.py` with a «sesion» entry (or a decision), `--cualquier-fecha` and `--sin-fechas`. «This conversation» is a temporary folder (`TMPDIR`) of its own: the «already shown» marker goes there, like the counter's; a new folder is a new conversation. The counter is off (`DECISIONBITS_USO_URL=no`) except in scenarios 1 and 5, which count requests with P78's fake GitHub. Scenario 1 also reads `skills/new/SKILL.md`, because `new` has no script: the session writes the root with its template.

**How what the scenarios leave open was read.**
- The invitation is a numbered step of the `=== RESPONSE` section with the link, the word «Invitación» (or «Invitation»), «after answering» and «only once», and the text shown between «» (with the link inside): at most two lines and 300 characters. One step and only one.
- «Only once» (scenario 2): in the same conversation, the minimal invites and the complete that follows no longer does. **Added.**
- «Whoever brought `metodo.md` to 2.0.0» (scenario 2): it also invites if the root's `metodo.md` already says 2.0.0, even if another account brought it up to date.
- «No invitation» means no line of the opening has the link, «registr», «register», «invitación» or «invitation», outside what it copies from `guia.md` (`=== GUIDE`) and the `=== RECORDS` header, which is something else and already shows today.
- The line already noted is recognized ignoring case and with optional bullet or bold («- **invitación a registrarse:** …»); the one the close writes is exactly «Invitación a registrarse: AAAA-MM-DD».
- «Today in the organization's zone»: that of `guia.md`'s «Zona horaria:» line, America/Mexico_City if there is none. One case uses `Pacific/Kiritimati` (UTC+14), so that the UTC date does not pass as good for ten hours of the day.
- «Under Versión mínima del plugin»: in that section, after its version, which is still its first line; «Contador de uso: no», if it was there, stays; and the next opening still says «WRITING: open».
- Scenario 1: «addressed to whoever answers for the context» means the invitation's paragraph in «What I answer when done» names the context; «the same text» is the text between «» of the opening and that of `new`, with «Prueba» changed to `[Organización]` and the spaces joined; «no request leaves» means `skills/new/` has no scripts (`.py`, `.sh`, `.js`) and that an opening that invites asks for no more than P78's two downloads.
- Scenario 4: price is «$» next to digits, MXN, USD, «precio», «price», «gratis», «free»; switching is «pásate», «cámbiate», «migra», «move to», «switch», «upgrade» (without accents or capitals). In all the `.md`, `.py`, `.html`, `.sh` and `.json` of `plugins/decisionbits-local/` (also `metodo.md`), no sentence joins «versión alojada» or «hosted» with «pásate», «migra a», «move to», «switch to», «upgrade to» or «cámbiate».
- Scenario 5: «the same as in `version-2-0-0`» is the same as a twin root whose turn it is, removing the invitation's step and the steps' numbering, without the time of «ahora:» or the temporary paths; the same exit code and the same two counter requests. It is tested with the line written plain and with bullet and bold. For the comparison to prove something, the twin has to invite. And `open.py` (with a `context_core` module whose name carries «invit» or «registr», if there is one) is read with 3.9's grammar and imports only the standard library, `context_core` and `mirror`; with a `python3.9` on the machine, it is also run. It needs Python 3.10 or later to run the test (`sys.stdlib_module_names`).
- Scenario 6: the line is not written by a close with `--comprobar`, a mid-session decision (without «sesion»), a close in a conversation that did not show it, or Beto's close even if in that conversation Ana's opening showed it. Each one requires that Ana's opening showed it before (except the one of the conversation without an opening): if not, the case proves nothing and says so.
- **Added**, in «Another account does not see it»: a control (in the same root, Ana does see it; if not, Beto not seeing it proves nothing), an account that is not in «Quién es quién» and Ana in a read-only root (minimum version 99.0.0): neither of the two sees it.
- The «(esencial)» mark, which the scenarios carry at the start of the title, goes at the end, which is where the verification looks for it (P36).

**What is left for the verification on screen.** That the session really shows the invitation after its answer, only once, in the person's conversation, and that the mounting's answer carries it: the model follows the text, and the tests only look at the text it is given.

When written all six fail, as they should: the opening does not invite, `close.py` does not write the line and `new`'s template does not carry it. Of «It never suggests migrating» the search in the plugin already passes (no text joins the hosted version with switching to it) and it fails because there is no invitation to look at; of «Nothing else changes» the comparison, the codes, the counter and the dependencies already pass, and it fails because the twin does not invite; of «Another account does not see it» and of the negative cases of «La raíz lo recuerda» nothing is seen to fail except their controls.

| Title it prints | Situation | Must happen | Turns it green |
|---|---|---|---|
| A new root invites once (esencial) | `skills/new/SKILL.md` and a minimal opening of Ana with the fake GitHub | The `guia.md` template carries «Invitación a registrarse: AAAA-MM-DD» in «Versión mínima del plugin»; «What I answer when done» carries the invitation, for the context, with the link, in two lines and with the opening's text; `skills/new/` without scripts; the opening that invites only makes the counter's two requests | P77 |
| The first opening of whoever answers for the context invites once (esencial) | Ana, minimal and complete, each in its conversation; also with `metodo.md` already at 2.0.0. **Added:** minimal and complete in the same conversation | A step in RESPONSE with the link, «Invitación», «after answering», «only once» and the text between «» in two lines. In the same conversation, only the first | P77 |
| Another account does not see it | Beto, minimal and complete, and his close. **Added:** the control with Ana, an outside account and a read-only root | None talks about registering; Beto's close writes his session and does not touch `guia.md` | P77 |
| It never suggests migrating | The opening's invitation and `new`'s; all of `plugins/decisionbits-local/` | They name security fixes, new versions and the hosted version; no prices or «pásate»; no sentence of the plugin joins the hosted version with switching to it | P77 (the search in the plugin already passes) |
| Nothing else changes | A root with the line already noted (plain and with bullet and bold) and its twin without it; `open.py` | The same output minus the invitation's step, the same code and the same two requests; only the standard library, `context_core` and `mirror`; it runs with Python 3.9 | P77 (the comparison already passes; the twin inviting is missing) |
| The root remembers it (esencial) | Ana opens and closes (with «1.0.0»; with «Contador de uso: no» and in Pacific/Kiritimati); `--comprobar`, a decision, a close without an opening, Beto's close; two conversations without a close | One line «Invitación a registrarse: <hoy en la zona>» under the version, «guia.md» in «escritos», the next opening without an invitation and with write access; the others do not touch `guia.md`; without a close, the next conversation shows it again | P77 |

## P62 · The rest in English

Scenarios approved by Juanjo Jiménez-Alfaro on 2026-12-03, word for word in the brief; how the messages the scripts print for Claude are treated, settled by him on 2026-12-04: they ARE translated, so scenario 2 compares what reaches the person and lets through only the lines the pass translated, listed as pairs. The plugin's code, tests and texts still in Spanish pass to English and the files are renamed, changing no behavior.

**How they are set up.** The tests use the new layout decided in the brief, which does not exist yet: the plugin in `plugins/decisionbits-local/`, `skills/session/open.py` and `close.py`, `mirror.py`, `prepare.py`, `skills/board/build_view.py`, the templates in `templates/`, `skills/session/maintenance-prompt.md`, `skills/board/task-prompt.md`, the tests in `tests/` (`tests/acceptance/run.py`, `tests/board/root`) and `.github/active-pieces.txt`. They call the scripts with today's flags and arguments (`--minima`, `--cuenta`, `--sin-fechas`, `--cualquier-fecha`, `instantanea`, the keys of `cambios.json`): renaming a flag is a change of behavior for them. What was true before P62 is data in `P62_reference.json`, written on commit 9fa7fca by the tests themselves with `--write-reference` (each test its own key: `outputs`, `root`, `plugin_files`, `old_prompts`, `imports`). `P62_translations.json` is a JSON list of `[old, new]` pairs, empty in this commit: the building session fills it and the pull request lists each pair. They print their last line in Spanish («RESULTADO: pasa»), which is what the runner reads today; if the translated runner reads other words, those lines are a translated expected text.

**How what the scenarios leave open was read.**
- Scenario 1 runs, from the repository root, every piece of `.github/active-pieces.txt` except P62 with `tests/acceptance/run.py`, and the suite of `.github/workflows/tests.yml` (`pruebas.yml` until P80) read from the file: the `run:` steps of its job «session» («sesion» until P80), with bash and the Python of the PATH only (CI runs 3.9, 3.10 and the current one). It leaves out the job «secrets» (it installs from the network; CI runs it), the job «notify», the install lines, and the job «board», the board's browser walk, which `tests.yml` runs on the same pull request: with it the file took 5 minutes 10 seconds on 2026-12-04, over the runner's limit of 5 minutes per file, and without it about 3 minutes. It does not check that no test changed beyond names, paths and translated texts, nor the evals' checks: that is for the review and the pull request.
- Scenario 2: the test root is copied to a temporary folder, every file with the modification time 2026-08-01 12:00 UTC, and made its own copy (`mirror.py instantanea`). On it run, for Ana (`ana@ejemplo.test`), the minimal opening, the full opening of `ventas/cuentas` and a close of that project with a session entry and a decision, all in one conversation (one temporary folder), with the counter off; the board's data are `build_view.py <root copy> <out> --version prueba --cuenta ana@ejemplo.test` on a second fresh copy, as `test.sh` generates them. What is compared: the standard output of each, the files the close lists in «escritos» as they are after it, and every JSON the board writes (a JSON is laid out one key per line, so a pair names one line). To make it deterministic, the clock is fixed: a small wrapper runs each script with `runpy` and today as 2026-12-04 18:00 UTC (12:00 in Mexico City), moving forward at real speed; without it the dates the scripts compute (today, ages, the invitation date in `guia.md`) would change with the day. Normalized anyway in both: the temporary folder, every ISO instant, the minute of a board mark and the plugin's own version. Then the reference lines that are the «old» of a pair become the «new», the box header lines are dropped and, in the other lines, the box's old name becomes the new one (the close names its box inside an instruction); any remaining difference fails and the diff is printed. The reference also keeps a hash of the test root: if the root's bytes changed, the test says so, since a difference could come from the sample.
- Scenario 3: the 67 fields of the Spanish pack (reserved folders and files, sections, register fields, header keys, the words that decide what is restricted) and the codes of `PACKS`, compared field by field; the SHA-256 of `brief.md` and `comparativo.md` of `skills/new/templates/` and of `configuracion.md`, `diseno.md`, `plan.md`, `arquitectura.md` and `seccion-desarrollo.md` of `skills/development/templates/`, each found by its bytes in the new `templates/` folder of its skill, whatever its new name; and the five fenced blocks of `skills/new/SKILL.md` (`guia.md`, `base/contexto.md`, `base/sistemas.md`, an `area.md`, the first entry of `sesiones.md`), each of which must be, byte for byte, a fenced block of the new one. `seccion-desarrollo.md` is held whole, as the brief lists it: if part of it is guidance that never lands in a root, the review decides.
- Scenario 4 walks the `.md` of `skills/` (with the two task prompts, and without the seven templates that land in a root, whose bytes scenario 3 keeps: Juanjo Jiménez-Alfaro decided on 2026-12-04 that scenario 3 rules where the two met, on `configuration.md`, `architecture.md` and `development-section.md`, which cite scripts by their names before P62), `hooks/`, `prepare.py` and `metodo.md`: every name ending in .py, .sh, .md, .html or .json in backticks or as a link target, and every `${CLAUDE_PLUGIN_ROOT}/…`. A name resolves if it is a file relative to the citing file or the end of the path of a file of the plugin; a leading placeholder of the plugin or a skill folder is taken away. **The ignore list**, short and in the test: templated names (`<area>/area.md`, `decisiones-<año>.md`); a root's (the reserved files of the ES pack, anything under `entregables/`, `taller/`, `fuentes/`, `restringido/`, `base/`, `_ARCHIVO/`, the yearly registers, the base files and the deliverables the templates become, when not inside a folder of the plugin); a repository's (`.github/…`, `pruebas/…`, `tests/…`, `CLAUDE.md`, `AGENTS.md`, `RESUMEN.md`, `SUMMARY.md`, `conftest.py`, `__init__.py`); a run's data (every `.json` but `hooks.json` and `plugin.json`); and an example document, a bare `.md` or `.html` that is not and was not before P62 a file of the plugin (`nom-035.md`, `index.html`). A bare name that was a plugin file before P62 is never ignored, so an annex renamed and still cited by its old name fails. On the pre-P62 plugin the same walk finds 999 citations and no false alarm (`--on-old-layout`).
- Scenario 5: the brief chose «the old name stays readable for one version». The new prompts cite only files and `decisionbits-local:<skill>` that exist (the plugin's name in `plugin.json` is `decisionbits-local`); the board's names no file and no skill but `board-task`. The two pre-P62 prompts are stored as data, since a task keeps the text it was saved with: their skills exist, and the maintenance one cites `mantenimiento.md`, which stays in `skills/session/` as a short pointer (15 lines at most) that names `maintenance.md`, which exists.
- Scenario 6: a small root like P77's, minimal and full openings and a close: the box line of RESPONSE starts with «| Decisionbits · Prueba · v», no line says «| Memoria de trabajo», and the close tells the session to show «Decisionbits · sesión cerrada · N archivos» and no longer «Memoria · sesión cerrada». The other boxes are held by scenario 2.
- Scenario 7: every `.py` of the plugin, `tests/` and `scripts/` read with the 3.9 grammar, and compiled by `python3.9` when there is one on the PATH (there was, installed with uv, when these were written; without it the test says so); and the modules the plugin imports, other than its own, are a subset of the 27 it imported before P62. A plugin module renamed (`espejo` → `mirror`) is its own, so it is not new.

**What is left for the verification on screen.** The board page itself (the browser walk of `test.sh`, in claro, oscuro and móvil) and how Claude reads and follows the instructions now in English: the tests only see the text that is given.

When written, the seven fail, and must: the new layout does not exist. Checked on a copy of the repository with the new names added beside the old ones (no text translated): scenarios 2, 3, 4 and 7 pass there, also with Python 3.9; scenario 2 lets a changed line through only with its pair, and a changed box name without one; 5 and 6 fail until the pointer and the box names change; and scenario 1 runs every piece and every step of the suite, failing only in «context-core», which there sees two copies of the plugin.

| Title it prints | Situation | Must happen | Makes it green |
|---|---|---|---|
| Behavior does not move (esencial) | The active pieces but P62, and the suite of `tests.yml`, after P62 | The runner exits with 0 and every step of the suite with 0 | P62 |
| A root in Spanish reads the same (esencial) | The test root: minimal and full opening, a close and the board's data, with the clock fixed | The same output, exit codes and written files as before P62, but box headers and the lines with a pair | P62 |
| A root keeps its names (esencial) | The ES pack, the templates that land in a root and the blocks of `new` | Field by field and byte for byte the same | P62 |
| Every cited name exists | Every cited path of the skills, annexes, hooks, `prepare.py`, `metodo.md` and the task prompts | Each resolves to a file of the plugin, but the ignore list | P62 |
| The scheduled tasks keep working | The new prompts; the pre-P62 prompts as data | They cite existing files and skills; `mantenimiento.md` stays short and points to `maintenance.md` | P62 |
| The boxes say «Decisionbits · …» | A small root: minimal and full opening, a close | «| Decisionbits · Prueba · v…» and «Decisionbits · sesión cerrada · N archivos» | P62 |
| Python 3.9 | Every `.py` of the plugin, `tests/` and `scripts/` | 3.9 grammar (and `python3.9` if there is one), and no module imported that was not before | P62 |

## F14B · Juanjo's board comments

Scenarios approved by Juanjo Jiménez-Alfaro on 2026-12-04 («Sí», the six points of `taller/comentarios-tablero-despues-de-p62.md`), with one answer of his the same day for scenario 1: «Siguiente» of the area is numbered now; marking an area priority done is left for a piece of its own, so no test looks at a done mark. One scenario is essential and says so at the end of its title, where the verification of later phases looks for it.

**How they are set up.** Seven files, one per scenario, each with `flow.principal("F14B", …)`. They reuse the harness of P59 and P61 without copying it: the «D» of `P59_home_without_tabs.py` (`sample()`), its `run_js` / `html_of`, which take the block `// >>> paginas` … `// <<< paginas` out of `view.html` and run one of its functions with node, and its readers of the HTML (`headings`, `section`, `elements`, `check_order`); and from `P61_page_top_to_bottom.py` the sample root of `P05_readers.py` in a temporary folder with «Alcance», «Lo que está abierto» and «Prototipos» added, `drawings.py` and the board's generator run over it, and the «D» with `ventas--portal`. Two small things are new and live in the F14B files: `inner()` (in `F14B_area_status.py`), the inner HTML of the elements that carry an attribute, and `dv_full()` (in `F14B_development_order.py`), P61's development data by hand with two drawings embedded (one with quotes and `&`, to see the `srcdoc` escaped), the design's markdown, and the plan's fields of the cards (`en_llano`, `listo_cuando`, `version`, `horas_total`, `horas_faltan`, `piezas_total`, `piezas_hechas`; per piece `entrega`, `estado`, `pr`, `horas`, `para_antes`). The new entry points are pure functions of the «paginas» block: `estadoSync(x)`, `modalDibujo(dv, nombre)`, `modalDiseno(dv)`, `tarjetaFase(dv, fid)` and `tarjetaPieza(dv, pid)`; `paginaArea`, `paginaProyecto`, `estadoProyecto(p, hoy, D)` and `indice(D, "")` already exist and change. The generator's side is read from `desarrollo/ventas--portal.json` (`dibujos`, `diseno_texto`, `avisos`).

**How what the scenarios leave open was read.**
- **The area's Estatus** (scenario 1): an `Estatus` of `ventas` written as writing.md section 2 says (date 2026-12-02, a bold sentence, «Se completó», «Siguiente» with three sub-items, «Falta decidir», «Preocupa», and the lines of `cuentas/` and `precios/`). The area page's `<h3>` are «Estatus», «Proyectos», «Lo decidido hace poco», «Documentos»; the header's `<small>` is «2 dic»; one `<p class="lead">` with the sentence and no «**»; one `<dl class="est">` whose `<dt>` are exactly «Se completó», «Siguiente», «Falta decidir», «Preocupa», each `<dd>` with its text; the «Siguiente» `<dd>` holds an `<ol>` with three `<li data-prioridad="1|2|3">` in order; one element `data-estatus-proyecto="ventas--cuentas"` and one `="ventas--precios"`, each with its line and a `data-go="p-<id>"`; the section's text has no «- **», «**» or backtick, and no element starts with «2026-». Error case: an area with no `Estatus` and no overview shows «Sin estatus todavía.» and no `<dl>`. An area without `Estatus` but with the generator's overview (`panorama`) keeps showing it: that is what `P59_pages_without_tabs.py` already checks, now under «Estatus».
- **The sync indicator** (scenario 2): `estadoSync({cierres, marcas, desfase, sincronizado, ahora, falta})` gives `{pend, rojo, tip}`. Two closes a day ago: pending, not red, «Hace falta sincronizar:» with «2 sesiones cerradas» and «hace 1 día»; one close eight days ago: pending and red, «1 sesión cerrada»; nothing, three hours ago: not pending, exactly «Al día: sincronizado hace 3 horas.»; two marks: pending, «2 marcas». From which age the dot turns red is not fixed (one day is not, eight days is). In `view.html` as text: `syncBtn` calls `estadoSync(`; `.sync-ico.pend::after` is 8px or more wide and high, with a 2px ring (box-shadow or border); there is a `.sync-ico.rojo` (or `.pend.rojo`) rule. What `falta` (the connector missing) does is not tested.
- **The shapes** (scenario 3): `estadoProyecto(p, hoy, D)` gives `{k, cls, tip}` with `k` one of «en curso», «en riesgo», «en pausa», «parado», «terminado», five distinct `cls`, and a tooltip that starts with the word. Recent session → en curso; recent session and two steps dated before today → en riesgo; first line of the Estatus with «en pausa» → en pausa; last session 40 days ago → parado; closed → terminado. Which wins when two apply is not tested. In `indice(D, "")` each project carries `data-estado-proyecto` and `data-tip` (cuentas, with eight overdue steps, en riesgo; precios en pausa; soporte en curso; one 63 days without a session parado; one closed terminado); each `cls` has its `.dot.<cls>` rule, and there is no legend (no `data-leyenda`). Juanjo changed two things of the approved scenario on 2026-12-04, after the first build: no legend, since the tooltip explains each dot, and «en pausa» instead of «espera».
- **The development order** (scenario 4): after «Últimas sesiones», the `<h3>` «Qué es», «Alcance», «Cómo funciona», «Reglas», «Prototipos», «Dibujos del diseño técnico» (only when there are drawings) and «Plan». «Alcance» is the element `data-alcance="diseno"` with «Entra», «No entra» and the points as `<li>`; with a design without «Alcance» and the project's «Entra: …\nNo entra: …», `data-alcance="proyecto"` with «del proyecto; el diseño no tiene Alcance» and both texts. What «Alcance» shows when neither has it is not tested. «Qué es» has one `data-doc-dev="diseno"` with a button «Abrir» `data-abrir="diseno"`; no `data-doc-dev="plan"` and no plan path anywhere. With no prototypes, «Prototipos» says «Sin prototipos todavía». With the generator's real data (which today lists the drawings in `prototipos`), no `data-proto` «Modelo de datos» or «Arquitectura»: the page leaves them out, whatever the generator lists. «Lo que está abierto» is not an `<h3>` and is not placed.
- **Drawings in place** (scenario 5): after `drawings.py`, `dibujos` is `[{nombre: "Modelo de datos", ruta, html}, {nombre: "Arquitectura", ruta, html}]` in that order, each `html` the file byte for byte, and `diseno_texto` is the design's markdown (whole, or without its front matter); without the two pages, no `dibujos` (or an empty list) and no «Dibujos del diseño técnico». «Dibujos del diseño técnico» has one button `data-dibujo="<nombre>"` per drawing. `modalDibujo` has exactly one `<iframe>` with `srcdoc` equal, once unescaped, to the drawing's page, and `sandbox`; no `src=` to http; one button «Abrir en página nueva» `data-abrir-pagina`. `modalDiseno` renders «## Objetivo» as a heading and a list as `<li>`, without `<iframe>`, «## » or «**».
- **The plan's cards** (scenario 6): in «Plan», each `data-fase` is a `<button>` and each `data-pieza` is a `<button>` or holds one. `tarjetaFase(dv, "F3")` says its `en_llano`, «2.0.0», «faltan 6 h de 10 h», «1 de 2 piezas hechas» and the `para_antes` of its piece P04; F4, with no `en_llano`, says its «Listo cuando» and «0 de 1 piezas hechas», and not F3's decision. `tarjetaPieza(dv, "P04")` says what it delivers, «en curso», «6 h» and «decisión pendiente», and does not link its non-GitHub `pr`; P03 links its github.com pull request, says «4 h» and «unida», and not «decisión pendiente». «For whom» is not checked apart: it is read as what «Qué entrega» says. A piece H22a with no phase, by hand and from the generator (a row of «Piezas» with an empty «Fase»): one `data-suelta="H22a"` that says exactly «H22a no tiene fase en el plan: no sale en ninguna», and ««»» nowhere.
- **The mark** (scenario 7, with the adjustment of the session that builds on 2026-12-04): the index's last item is `<a data-logo href="https://decisionbits.com" target="_blank" rel="noopener">` with an element `role="img"` `aria-label="Decisionbits"` inside, and nothing loaded from outside; it is not required to be an inline `<svg>`, since `P61_drawing_outside_the_board.py` allows at most two `<svg>` in `view.html` (the wordmark goes as a CSS mask from a `data:` URI). The item before it is a separator (`<li class="sep">`). The index has two links to decisionbits.com: the mark and the help. `view.html` has one `<link rel="icon">` whose `href` is a `data:image/svg+xml` URI, and so does the `index.html` that `data.py pagina … --titulo "Tablero X"` writes. In the `<h1>` the index is drawn with, nothing (text, `<svg>`, `<img>`, `<i>` or the mark) goes before `${esc(org)}`.
- **Added:** (2) a page and data of different versions alone is also «Hace falta sincronizar»; (3) 30 days exactly is already «parado», and two overdue steps the board moved to a later date with its marks (`D.cambios`) no longer make it «en riesgo».

Today all seven fail because the piece does not exist, as they should: the area page still has «Resumen»; `estadoSync`, `modalDibujo`, `modalDiseno`, `tarjetaFase` and `tarjetaPieza` are not defined; `estadoProyecto` still gives «en pausa» and «cerrado»; the development part is «Qué es», «Prototipos», «Fases y piezas», with the plan's line; the generator writes neither `dibujos` nor `diseno_texto`; the index has no legend and no mark, and the page no icon.

| Title it prints | Situation | Must happen | Turns it green |
|---|---|---|---|
| The area's status renders like the project's (esencial) | `F14B_area_status.py`: `paginaArea(D, "ventas")` with a writing.md Estatus; `paginaArea(D, "personas")` with none; added after the review: `ventas` with `prioridades` too, as the generator fills them | «Estatus» first; date «2 dic»; the lead sentence; the four rows in order; «Siguiente» numbered 1–3; one linked line per project; no raw markdown or date prefix; without Estatus, «Sin estatus todavía.» and no `<dl>` | F14B |
| The sync indicator | `F14B_sync_indicator.py`: `estadoSync` with closes, marks, versions and nothing; `view.html` as text | «Hace falta sincronizar:» with the count and the age, red when old; «Al día: sincronizado hace 3 horas.»; `syncBtn` uses it; a dot of 8px or more with a 2px ring and a red rule | F14B |
| Status shapes | `F14B_status_shapes.py`: `estadoProyecto` in seven cases; `indice(D, "")` with five projects | Five states with five classes and their word in the tooltip; each in the sidebar; one legend with the five; one `.dot.<cls>` rule each | F14B |
| The development section's order | `F14B_development_order.py`: `paginaProyecto` with data by hand (design with and without «Alcance», no prototypes) and with the generator's data | The seven sections in order; «Alcance» from the design or the project with its note; «Abrir» on the design, no plan; «Sin prototipos todavía»; drawings not as prototypes | F14B |
| Drawings and documents open in place | `F14B_drawings_in_place.py`: the generator after `drawings.py` and without it; the page; `modalDibujo`, `modalDiseno` | `dibujos` byte for byte and `diseno_texto`; one button per drawing; the modal with one sandboxed `srcdoc` iframe and «Abrir en página nueva»; the design rendered; no drawings, no section | F14B |
| The plan's cards | `F14B_plan_cards.py`: «Plan» of the data by hand; `tarjetaFase` F3, F4; `tarjetaPieza` P04, P03; a piece without phase by hand and from the generator | Phases and pieces as buttons; the phase card with objective, version, hours, pieces and decisions; the piece card with delivery, state, link, hours and «decisión pendiente» only when due; «H22a no tiene fase en el plan: no sale en ninguna» and no ««»» | F14B |
| The mark | `F14B_the_mark.py`: `indice(D, "")`, `view.html` as text, `data.py pagina` | The wordmark last, after a separator, linking decisionbits.com in a new tab; two links to the site; a `data:image/svg+xml` favicon in the page and in what is published; nothing before the name in the `<h1>` | F14B |
| The design, the plan and the architecture link to the Desarrollo tab (Juanjo, 2026-12-04) | `F14B_design_plan_link.py`: `paginaProyecto` and `paginaArea` with four deliverables, in a development project and in one that builds no software; the generator over P61's sample | The rows of `diseno.md`, `plan.md` and `arquitectura.md` carry `data-go="p-ventas--portal-t-desarrollo"` on both pages, the fourth document does not, and neither does any row of a project without the section; `docs_desarrollo` is `{"diseno.md": "diseno", "plan.md": "plan", "arquitectura.md": "arquitectura"}` | F14B |

Left for the verification on screen: sizes and colours; that the five dot shapes look like the note's table (green dot, green dot with red ring, amber dot, hollow grey ring, small grey check); the modal opening and closing (Esc, a click outside, ×); the iframe painting the drawing; the blob page of «Abrir en página nueva»; the typography (two options shown to Juanjo, not tested); and that the 75-character measure reads well.

**Second round of Juanjo's comments (2026-12-04, after seeing the first build).** Five changes he approved («Sí»): a development project's page has two tabs, «Proyecto» and «Desarrollo» (decisionbits-product/plugin#2026-12-04-3), and `paginaProyecto(D, id, {tab: "desarrollo"})` draws the second, which starts with «Qué es» and «Alcance»; «Carpeta» is called «Mantenimiento y uso» in the index and sits with «Cómo funciona» under «Inicio», with a hairline above each area; the index takes the 1.32.5 measures; titles of cards and sections in the display face and their text smaller and softer; and the HTML pages of the folder (the two drawings and any prototype that is an HTML file) travel in files of their own, `datos/paginas/<pagina>.json`, which the page brings only when one is opened (`modalDibujo(dv, nombre, html)`). The tests that call the development part pass `{tab: "desarrollo"}` (`P61_page_top_to_bottom`, `P61_f13_reading`, `P61_no_link_no_page`, `F14B_development_order`, and through it `F14B_plan_cards` and `F14B_drawings_in_place`); P61's «no tabs» allows exactly those two; `F14B_drawings_in_place` reads each drawing's page from its file; `P60_only_the_administrator` looks for «Mantenimiento y uso».

**Superseded by F14B in tests of active pieces** (each changed line says so in its file):
- `P59_home_without_tabs.py`: `H_AREA` starts with «Estatus», not «Resumen».
- `P59_pages_without_tabs.py`: the area's overview is looked for under «Estatus», not «Resumen» (the sentence is now in `<p class="lead">`).
- `P59_f13_reading.py`, «Sidebar»: «cerrado» reads «terminado»; `ventas--cuentas` goes without its overdue steps there, since F14B makes them «en riesgo». «Breadcrumb spacing and the body's width»: the 1180px container and the 36rem measure on `.lead`/`.meta` give way to point 3 (a cap of about 75 characters on the whole content area): `main` has a max-width in `ch`, between 70ch and 80ch (plus its padding), and `.lead`, `.pq` and `dl.est dd` carry no max-width; the 20px under the breadcrumb stays; `footer` is no longer looked at.
- `P61_page_top_to_bottom.py`: `H_DEVELOPMENT` is «Qué es», «Alcance», «Cómo funciona», «Reglas», «Prototipos», «Plan»; the scope, the steps and the rules are looked for in their own sections and the open items anywhere in the development part; «Fases y piezas» is «Plan»; a design from before names «Lo que está abierto» once in the development part with no empty list, and «Alcance» is no longer counted there (it is a section, with the fallback of scenario 4).
- `P61_f13_reading.py`: «Qué es» links the design only (no plan line); the chips are read in «Plan»; the link to a piece's pull request is checked in `tarjetaPieza`, and the chip keeps its tooltip.
- `P62_spanish_root_reads_the_same.py` (essential): F14B raises the board's data format to 14, so `formato_datos` and the `huella` it enters differ from the reference's; both sides now compare without those two values. The language of every other line is checked as before.
- `P61_drawings_as_pages.py`: the generator no longer lists the drawings in `prototipos` (point 5a: they are not prototypes); the check now looks for them, with the same name and path, in `dibujos`, and the rest of the essential scenario (the two pages beside the architecture, untouched by a sync) stays.

**Third round of Juanjo's comments (2026-12-04, after seeing the second build).** Eight changes he approved («Sí»): the root's method version under the board's title, in amber when it is older than the plugin; «Mantenimiento y uso» is called «Mantenimiento y actividad», with its sections «Actividad por persona» and «Actividad por área»; a project's header has a status pill with the shape and colour of its dot in the index, and «Responsable» and «Última sesión» on a smaller line of their own; a document's title opens a card with what it contributes, its state, date and file, and «Construido sobre» and «Lo usan» only when they have something; the index keeps the «Desarrollo» tab when going from one development project to another; the content goes up to about 1300px, with the paragraphs of a section cut at about 90 characters (this replaces F14B's 75ch, and `P59_f13_reading` checks it); the plan shows every piece, the delivered ones in green, and a complete phase carries a green ✓ with its title quieter; and the search box's text is smaller and lighter. `P60_only_the_administrator` and `P60_activity_28_days` look for the new names.

**The memory's boxes (Juanjo's yes, 2026-12-04).** The boxes that bring what comes from the folder are headed «Decisionbits · <qué es>», with no count: «Decisionbits · avisos», «Decisionbits · mantenimiento · <fecha>». P62's scenario 6 note and the translation of the RESPONSE line that names the warnings box say so.
