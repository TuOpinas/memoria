// Recorre las páginas de prueba con Playwright (2.0.0, P59): inicio, cada área y cada proyecto, una página por nivel, en
// claro, oscuro y móvil, con capturas; marca una tarea hecha y una fecha, abre el selector de documentos y «Ver las N»,
// lleva las direcciones de antes a su nivel y falla si la página da algún error o pide algo fuera de ella.
// Uso: node recorrer.js <carpeta-con-las-páginas> <carpeta-de-capturas>. Sale con 1 si algo falla.
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const [dir, out] = process.argv.slice(2);
  const exe = process.env.CHROMIUM || undefined;
  const b = await chromium.launch(exe ? { executablePath: exe } : {});
  const errores = [];
  const vistas = [['inicio', ''], ['area', '#a-ventas'], ['area-restringida', '#a-personas'], ['area-sin-acceso', '#a-legal'],
    ['proyecto', '#p-ventas--cuentas'], ['proy-restringido', '#p-ventas--precios'], ['proy-sin-acceso', '#p-ventas--ronda'], ['proy-otra-area', '#p-operacion--soporte']];
  const abre = async (p, url, hash) => { await p.goto(url + '#x'); await p.goto(url + hash); await p.waitForTimeout(400); };
  async function pasada(pagina, etiqueta, opciones){
    const ctx = await b.newContext(opciones);
    const p = await ctx.newPage();
    p.on('pageerror', e => errores.push(`${etiqueta}: ${e.message}`));
    // nada de fuera de la página: ni fuentes, ni scripts, ni imágenes (escenario 6)
    p.on('request', r => { const u = r.url(); if(/^https?:/.test(u)) errores.push(`${etiqueta}: la página pidió ${u}`); });
    const url = 'file://' + path.resolve(dir, pagina);
    for(const [nombre, hash] of vistas){
      await abre(p, url, hash);
      const texto = await p.evaluate(() => document.getElementById('main').textContent);
      if(/No se pudo mostrar esta página/.test(texto)) errores.push(`${etiqueta}: ${nombre} no se pinta`);
      if(await p.$('[role="tab"],[role="tablist"]')) errores.push(`${etiqueta}: ${nombre} tiene pestañas`);
      await p.screenshot({ path: path.join(out, `${etiqueta}-${nombre}.png`), fullPage: true });
    }
    // el inicio: las tres preguntas, en su orden, y ninguna ayuda dentro
    await abre(p, url, '');
    const ini = await p.evaluate(() => ({ h: [...document.querySelectorAll('#main h3')].map(x => x.textContent), areas: document.querySelectorAll('#main [data-area]').length,
      toca: document.querySelectorAll('#main [data-toca]').length, ayuda: [...document.querySelectorAll('#idx a')].map(a => a.href), hq: document.querySelectorAll('.hq,[data-help]').length }));
    if(JSON.stringify(ini.h) !== JSON.stringify(['Cómo va cada área', 'Te toca', 'Por dónde empezar'])) errores.push(`${etiqueta}: el inicio no responde las tres preguntas en orden (${ini.h})`);
    if(ini.areas < 2 || ini.toca > 7) errores.push(`${etiqueta}: el inicio trae ${ini.areas} áreas y ${ini.toca} filas de «Te toca» (siete como mucho)`);
    if(!(ini.ayuda.length === 1 && ini.ayuda[0] === 'https://decisionbits.com/docs/method') || ini.hq) errores.push(`${etiqueta}: la ayuda no es un solo enlace a decisionbits.com (${ini.ayuda}, ${ini.hq} «?»)`);
    // el área, de arriba abajo
    await abre(p, url, '#a-ventas');
    const ar = await p.evaluate(() => [...document.querySelectorAll('#main h3')].map(x => x.textContent));
    if(JSON.stringify(ar) !== JSON.stringify(['Resumen', 'Proyectos', 'Lo decidido hace poco', 'Documentos'])) errores.push(`${etiqueta}: el área no se lee en su orden (${ar})`);
    // el proyecto: su orden, los documentos con el selector y las marcas
    await abre(p, url, '#p-ventas--cuentas');
    const pr = await p.evaluate(() => ({ h: [...document.querySelectorAll('#main h3')].map(x => x.textContent), marcas: [...new Set([...document.querySelectorAll('#main [data-marca]')].map(x => x.dataset.marca))].sort(),
      textarea: document.querySelectorAll('textarea').length }));
    if(JSON.stringify(pr.h) !== JSON.stringify(['Estatus', 'Lo que sigue', 'Lo decidido', 'Documentos', 'Últimas sesiones'])) errores.push(`${etiqueta}: el proyecto no se lee en su orden (${pr.h})`);
    if(JSON.stringify(pr.marcas) !== JSON.stringify(['fecha', 'hecho']) || pr.textarea) errores.push(`${etiqueta}: el proyecto marca algo más que «hecho» y la fecha (${pr.marcas})`);
    await p.click('[data-docs="borradores"]'); await p.waitForTimeout(200);
    if(!(await p.$('[data-docs="borradores"][aria-pressed="true"]'))) errores.push(`${etiqueta}: el selector de borradores no se queda marcado`);
    await p.screenshot({ path: path.join(out, `${etiqueta}-proyecto-borradores.png`), fullPage: true });
    if(etiqueta === 'claro' && pagina === 'completo.html'){
      // marcar hecha una tarea escribe en la cola de la página, y se puede deshacer
      const antes = await p.evaluate(() => Object.keys(window.__D.cambios || {}).length);
      const hecha = await p.$('#main [data-marca="hecho"][aria-pressed="false"]');
      if(!hecha) errores.push(`${etiqueta}: no hay tarea que marcar hecha`);
      else { await hecha.click(); await p.waitForTimeout(300);
        const nuevo = await p.evaluate(() => Object.values(window.__D.cambios || {}).filter(c => c.tipo === 'hecho').length);
        if(await p.evaluate(() => Object.keys(window.__D.cambios || {}).length) !== antes + 1 || !nuevo) errores.push(`${etiqueta}: marcar hecha no deja la marca en la cola`); }
      // una fecha nueva: el formulario se abre, guarda la fecha y se cierra
      await p.click('#main [data-marca="fecha"]'); await p.waitForTimeout(200);
      if(!(await p.$('#fecha-in'))) errores.push(`${etiqueta}: «Poner fecha» no abre el calendario`);
      else { await p.fill('#fecha-in', '2026-12-31'); await p.click('[data-fecha-ok]'); await p.waitForTimeout(300);
        const f = await p.evaluate(() => Object.values(window.__D.cambios || {}).some(c => c.tipo === 'fecha' && c.fecha_nueva === '2026-12-31'));
        if(!f) errores.push(`${etiqueta}: la fecha nueva no llegó a la cola`);
        await p.screenshot({ path: path.join(out, `${etiqueta}-fecha.png`), fullPage: true }); }
      // las direcciones de antes caen en su nivel, sin error
      for(const [h, nivel] of [['#pendientes', 'inicio'], ['#decisiones', 'inicio'], ['#entregables', 'inicio'], ['#ayuda-cuestionar', 'inicio'], ['#p-ventas--cuentas-t-pasos', 'proyecto'], ['#a-ventas-t-acciones', 'area']]){
        await abre(p, url, h);
        const h3 = await p.evaluate(() => (document.querySelector('#main h3') || {}).textContent);
        const esperado = {inicio: 'Cómo va cada área', proyecto: 'Estatus', area: 'Resumen'}[nivel];
        if(h3 !== esperado) errores.push(`${etiqueta}: ${h} no cae en su nivel (${h3})`); }
      // sincronizar lanza la tarea del botón
      await abre(p, url, '');
      const s = await p.$('[data-sync]:not([disabled])');
      if(!s) errores.push(`${etiqueta}: el botón de sincronizar no está o está apagado`);
      else { await s.click(); await p.waitForTimeout(300);
        if(!(await p.evaluate(() => (window.__llamadas || []).some(a => a[1] === 'fire_trigger')))) errores.push(`${etiqueta}: sincronizar no lanzó la tarea`); }
    }
    // el índice busca y lleva a cada proyecto
    await abre(p, url, '');
    await p.fill('#q', 'cuent'); await p.waitForTimeout(400);
    const idx = await p.evaluate(() => [...document.querySelectorAll('#idx .pr')].map(x => x.textContent.trim()));
    if(!idx.length || idx.some(t => !/cuent/i.test(t))) errores.push(`${etiqueta}: la búsqueda del índice no filtra (${idx})`);
    await ctx.close();
  }
  const paginas = ['completo.html', 'completo-cierres.html', 'migrado.html', 'estructura.html'];
  for(const pg of paginas){
    const et = pg.replace('.html', '');
    await pasada(pg, pg === 'completo.html' ? 'claro' : `claro-${et}`, { viewport: { width: 1280, height: 900 }, colorScheme: 'light' });
  }
  await pasada('completo.html', 'oscuro', { viewport: { width: 1280, height: 900 }, colorScheme: 'dark' });
  await pasada('completo.html', 'movil', { viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true });
  await b.close();
  for(const e of errores) console.log('  FALLA ' + e);
  console.log(errores.length ? `${errores.length} fallo(s) en el recorrido.` : '  bien  el recorrido de la página, en claro, oscuro y móvil, sin errores');
  process.exit(errores.length ? 1 : 0);
})();
