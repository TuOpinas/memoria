// Tests the page's texts for what is not read (noLeido, soloNombre, lectoresDe) with real guia.md cells.
// Takes the functions out of view.html and runs them alone. Usage: node texts.js <view.html>. Exits with 1 if something fails.
const fs = require('fs');
const h = fs.readFileSync(process.argv[2], 'utf8');
const start = h.indexOf('const soloNombre'), end = h.indexOf('// fin de lo restringido');
// the escape function is the page's, not one of the test: if the page stopped escaping, the test would see it
const escLine = h.slice(h.indexOf('const esc = '), h.indexOf('\n', h.indexOf('const esc = ')));
const { noLeido, soloNombre } = new Function(escLine + '\n' + h.slice(start, end) + '; return { noLeido, soloNombre };')();
let failures = 0;
const ok = (c, q) => { console.log((c ? '  bien  ' : '  FALLA ') + q); if(!c) failures++; };
const area = (lectores, dueno = 'Beto Prueba', motivo = 'restringido') => noLeido({ motivo, lectores, dueno }, true).txt;
console.log('Texts of what is not read');
ok(area('Restringida: Ana Prueba y Beto Prueba') === 'Restringida a Ana Prueba y Beto Prueba. Si necesitas acceso, pídeselo a Beto Prueba.', '«Restringida: X y Y»');
ok(area('Restringida a dirección') === 'Restringida a dirección. Si necesitas acceso, pídeselo a Beto Prueba.', '«Restringida a X» does not repeat the «a»');
ok(area('Restringida (dirección)') === 'Restringida a dirección. Si necesitas acceso, pídeselo a Beto Prueba.', '«Restringida (X)» without parentheses');
ok(area('**Restringida**: dirección') === 'Restringida a dirección. Si necesitas acceso, pídeselo a Beto Prueba.', 'with bold');
ok(area('Restringida') === 'Restringida. Si necesitas acceso, pídeselo a Beto Prueba.', 'without names');
ok(area('Restringida: dirección', 'Agustín Torres (escribe también Patricio Torres, dueño de `ronda-semilla/`)').endsWith('pídeselo a Agustín Torres.'), 'the note in parentheses is removed from the owner');
ok(area('Restringida al equipo directivo') === 'Restringida al equipo directivo. Si necesitas acceso, pídeselo a Beto Prueba.', '«Restringida al …» does not add another «a»');
ok(area('Restringida para dirección') === 'Restringida para dirección. Si necesitas acceso, pídeselo a Beto Prueba.', '«Restringida para …»');
ok(area('Restringida: la leen Ana y Beto') === 'Restringida a Ana y Beto. Si necesitas acceso, pídeselo a Beto Prueba.', '«la leen …» is removed');
ok(area('«Restringida» — dirección') === 'Restringida a dirección. Si necesitas acceso, pídeselo a Beto Prueba.', 'with quotes and dash');
ok(soloNombre('Dirección (Ana, Beto)') === 'Dirección (Ana, Beto)', 'a parenthesis with names stays');
ok(noLeido({ motivo: 'restringido', dueno: 'Beto Prueba' }, false).txt === 'Restringido. Si necesitas acceso, pídeselo a Beto Prueba.', 'a restricted project, without readers');
const sc = noLeido({ motivo: 'sin-carpeta', dueno: 'Ana Prueba' }, true);
ok(sc.pill === 'No disponible' && sc.txt === 'Aún no se creó, no está sincronizada o tu cuenta no tiene acceso. Pregunta a Ana Prueba.', 'without a folder: the three causes, without sending them to ask for access');
ok(area('Dirección (restringida)') === 'Restringida a Dirección. Si necesitas acceso, pídeselo a Beto Prueba.', 'the word elsewhere in the cell also counts, and does not stay in the text');
ok(area('Todo el equipo, nada restringido') === 'Restringida. Si necesitas acceso, pídeselo a Beto Prueba.', 'a cell that denies it gives no readers');
const mine = noLeido({ motivo: 'sin-carpeta', dueno: 'Ana Prueba', mio: true }, true);
ok(mine.txt === 'Aún no se creó o no está sincronizada en tu computadora.', 'without a folder of the account itself: it does not tell its owner «pregunta a»');
ok(noLeido({ motivo: 'sin-archivo', dueno: 'Ana Prueba', mio: true }, true).txt.indexOf('Ana') < 0 && noLeido({ motivo: 'sin-leer', dueno: 'Ana Prueba', mio: true }, true).txt.indexOf('Ana') < 0, 'it does not tell its owner that they themselves «responde», for any reason');
ok(!area('Restringida: <img src=x onerror=alert(1)>').includes('<img'), 'what comes from the folder is escaped');
process.exit(failures ? 1 : 0);
