// Walks the test pages with Playwright (2.0.0, P59): home, each area and each project, one page per level, in light,
// dark and mobile, with screenshots; marks a task done and a date, opens the documents selector and «Ver las N», takes
// the old addresses to their level and fails if the page gives any error or asks for anything outside it.
// Usage: node walk.js <folder-with-the-pages> <screenshots-folder>. Exits with 1 if something fails.
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const [dir, out] = process.argv.slice(2);
  const exe = process.env.CHROMIUM || undefined;
  const b = await chromium.launch(exe ? { executablePath: exe } : {});
  const errors = [];
  const views = [['inicio', ''], ['area', '#a-ventas'], ['area-restringida', '#a-personas'], ['area-sin-acceso', '#a-legal'],
    ['proyecto', '#p-ventas--cuentas'], ['proy-restringido', '#p-ventas--precios'], ['proy-sin-acceso', '#p-ventas--ronda'], ['proy-otra-area', '#p-operacion--soporte']];
  const openAt = async (p, url, hash) => { await p.goto(url + '#x'); await p.goto(url + hash); await p.waitForTimeout(400); };
  async function pass(page, label, options){
    const ctx = await b.newContext(options);
    const p = await ctx.newPage();
    p.on('pageerror', e => errors.push(`${label}: ${e.message}`));
    // nothing from outside the page: no fonts, no scripts, no images (scenario 6)
    p.on('request', r => { const u = r.url(); if(/^https?:/.test(u)) errors.push(`${label}: the page asked for ${u}`); });
    const url = 'file://' + path.resolve(dir, page);
    for(const [name, hash] of views){
      await openAt(p, url, hash);
      const text = await p.evaluate(() => document.getElementById('main').textContent);
      if(/No se pudo mostrar esta página/.test(text)) errors.push(`${label}: ${name} is not drawn`);
      if(await p.$('[role="tab"],[role="tablist"]')) errors.push(`${label}: ${name} has tabs`);
      await p.screenshot({ path: path.join(out, `${label}-${name}.png`), fullPage: true });
    }
    // the home: the three questions, in their order, and no help inside
    await openAt(p, url, '');
    const ini = await p.evaluate(() => ({ h: [...document.querySelectorAll('#main h3')].map(x => x.textContent), areas: document.querySelectorAll('#main [data-area]').length,
      toca: document.querySelectorAll('#main [data-toca]').length, ayuda: [...document.querySelectorAll('#idx a:not([data-logo])')].map(a => a.href), hq: document.querySelectorAll('.hq,[data-help]').length }));
    if(JSON.stringify(ini.h) !== JSON.stringify(['Cómo va cada área', 'Te toca', 'Por dónde empezar'])) errors.push(`${label}: the home does not answer the three questions in order (${ini.h})`);
    if(ini.areas < 2 || ini.toca > 7) errors.push(`${label}: the home brings ${ini.areas} areas and ${ini.toca} rows of «Te toca» (seven at most)`);
    if(!(ini.ayuda.length === 1 && ini.ayuda[0] === 'https://decisionbits.com/docs/method') || ini.hq) errors.push(`${label}: the help is not a single link to decisionbits.com (${ini.ayuda}, ${ini.hq} «?»)`);
    // the area, from top to bottom
    await openAt(p, url, '#a-ventas');
    const ar = await p.evaluate(() => [...document.querySelectorAll('#main h3')].map(x => x.textContent));
    if(JSON.stringify(ar) !== JSON.stringify(['Estatus', 'Proyectos', 'Lo decidido hace poco', 'Documentos'])) errors.push(`${label}: the area does not read in its order (${ar})`);
    // the project: its order, the documents with the selector and the marks
    await openAt(p, url, '#p-ventas--cuentas');
    const pr = await p.evaluate(() => ({ h: [...document.querySelectorAll('#main h3')].map(x => x.textContent), marcas: [...new Set([...document.querySelectorAll('#main [data-marca]')].map(x => x.dataset.marca))].sort(),
      textarea: document.querySelectorAll('textarea').length }));
    if(JSON.stringify(pr.h) !== JSON.stringify(['Estatus', 'Lo que sigue', 'Lo decidido', 'Documentos', 'Últimas sesiones'])) errors.push(`${label}: the project does not read in its order (${pr.h})`);
    if(JSON.stringify(pr.marcas) !== JSON.stringify(['fecha', 'hecho']) || pr.textarea) errors.push(`${label}: the project marks something other than «hecho» and the date (${pr.marcas})`);
    await p.click('[data-docs="borradores"]'); await p.waitForTimeout(200);
    if(!(await p.$('[data-docs="borradores"][aria-pressed="true"]'))) errors.push(`${label}: the drafts selector does not stay pressed`);
    await p.screenshot({ path: path.join(out, `${label}-proyecto-borradores.png`), fullPage: true });
    if(label === 'claro' && page === 'completo.html'){
      // marking a task done writes in the page's queue, and can be undone
      const before = await p.evaluate(() => Object.keys(window.__D.cambios || {}).length);
      const done = await p.$('#main [data-marca="hecho"][aria-pressed="false"]');
      if(!done) errors.push(`${label}: there is no task to mark done`);
      else { await done.click(); await p.waitForTimeout(300);
        const fresh = await p.evaluate(() => Object.values(window.__D.cambios || {}).filter(c => c.tipo === 'hecho').length);
        if(await p.evaluate(() => Object.keys(window.__D.cambios || {}).length) !== before + 1 || !fresh) errors.push(`${label}: marking done does not leave the mark in the queue`); }
      // a new date: the form opens, saves the date and closes
      await p.click('#main [data-marca="fecha"]'); await p.waitForTimeout(200);
      if(!(await p.$('#fecha-in'))) errors.push(`${label}: «Poner fecha» does not open the calendar`);
      else { await p.fill('#fecha-in', '2026-12-31'); await p.click('[data-fecha-ok]'); await p.waitForTimeout(300);
        const f = await p.evaluate(() => Object.values(window.__D.cambios || {}).some(c => c.tipo === 'fecha' && c.fecha_nueva === '2026-12-31'));
        if(!f) errors.push(`${label}: the new date did not reach the queue`);
        await p.screenshot({ path: path.join(out, `${label}-fecha.png`), fullPage: true }); }
      // the old addresses land on their level, without error
      for(const [h, level] of [['#pendientes', 'inicio'], ['#decisiones', 'inicio'], ['#entregables', 'inicio'], ['#ayuda-cuestionar', 'inicio'], ['#p-ventas--cuentas-t-pasos', 'proyecto'], ['#a-ventas-t-acciones', 'area']]){
        await openAt(p, url, h);
        const h3 = await p.evaluate(() => (document.querySelector('#main h3') || {}).textContent);
        const expected = {inicio: 'Cómo va cada área', proyecto: 'Estatus', area: 'Estatus'}[level];
        if(h3 !== expected) errors.push(`${label}: ${h} does not land on its level (${h3})`); }
      // syncing launches the button's task
      await openAt(p, url, '');
      // the visible one: on a phone it is in the top bar, on a wide screen in the index (2.0.1)
      const s = await p.$('[data-sync]:not([disabled]):visible');
      if(!s) errors.push(`${label}: the sync button is missing or disabled`);
      else { await s.click(); await p.waitForTimeout(300);
        if(!(await p.evaluate(() => (window.__calls || []).some(a => a[1] === 'fire_trigger')))) errors.push(`${label}: syncing did not launch the task`); }
    }
    // the index searches and takes to each project
    await openAt(p, url, '');
    // 2.0.1: on a phone the index is a folded menu: closed at first, opened with ☰, closed by choosing a project, by the veil and by Esc
    const narrow = (options.viewport || {}).width <= 760;
    if(narrow){
      if(await p.isVisible('#idx')) errors.push(`${label}: the index is not folded on a phone`);
      if(!(await p.isVisible('#mob-tog'))) errors.push(`${label}: no menu button on a phone`);
      else {
        await p.click('#mob-tog'); await p.waitForTimeout(300);
        if(!(await p.isVisible('#idx')) || await p.getAttribute('#mob-tog', 'aria-expanded') !== 'true') errors.push(`${label}: ☰ does not open the index`);
        await p.screenshot({ path: path.join(out, `${label}-menu.png`) });
        await p.keyboard.press('Escape'); await p.waitForTimeout(300);
        if(await p.isVisible('#idx')) errors.push(`${label}: Esc does not close the index`);
        await p.click('#mob-tog'); await p.waitForTimeout(300);
        await p.click('.idx-veil', { position: { x: 370, y: 400 } }); await p.waitForTimeout(300);
        if(await p.isVisible('#idx')) errors.push(`${label}: the veil does not close the index`);
        await p.click('#mob-tog'); await p.waitForTimeout(300);
        const pr = await p.$('#idx .pr[data-go]');
        if(pr){ await pr.click(); await p.waitForTimeout(400);
          if(await p.isVisible('#idx')) errors.push(`${label}: choosing a project does not close the index`);
          if(!/^#p-/.test(await p.evaluate(() => location.hash))) errors.push(`${label}: choosing a project in the menu does not open it`); }
        await openAt(p, url, '');
        await p.click('#mob-tog'); await p.waitForTimeout(300);
      }
    }
    await p.fill('#q', 'cuent'); await p.waitForTimeout(400);
    const idx = await p.evaluate(() => [...document.querySelectorAll('#idx .pr')].map(x => x.textContent.trim()));
    if(!idx.length || idx.some(t => !/cuent/i.test(t))) errors.push(`${label}: the index search does not filter (${idx})`);
    await ctx.close();
  }
  const pages = ['completo.html', 'completo-cierres.html', 'migrado.html', 'estructura.html'];
  for(const pg of pages){
    const et = pg.replace('.html', '');
    await pass(pg, pg === 'completo.html' ? 'claro' : `claro-${et}`, { viewport: { width: 1280, height: 900 }, colorScheme: 'light' });
  }
  // F14B: the development section of a project, from top to bottom, and what opens in its window (the design, a drawing,
  // a phase and a piece), closed with Esc, with ×, and with a click outside; the sidebar's mark, and no legend
  async function dev(label, options){
    const ctx = await b.newContext(options);
    const p = await ctx.newPage();
    p.on('pageerror', e => errors.push(`${label}: ${e.message}`));
    p.on('request', r => { const u = r.url(); if(/^https?:/.test(u)) errors.push(`${label}: the page asked for ${u}`); });
    const url = 'file://' + path.resolve(dir, 'desarrollo.html');
    await openAt(p, url, '#p-ventas--portal'); await p.waitForTimeout(600);
    // two tabs (F14B, second round): «Proyecto» first, and the development part in «Desarrollo»
    const tabs = await p.evaluate(() => [...document.querySelectorAll('#main [role="tab"]')].map(x => x.textContent));
    if(JSON.stringify(tabs) !== JSON.stringify(['Proyecto', 'Desarrollo'])) errors.push(`${label}: a development project does not carry its two tabs (${tabs})`);
    await p.screenshot({ path: path.join(out, `${label}-desarrollo-proyecto.png`), fullPage: true });
    await p.click('#main [role="tab"]:nth-child(2)'); await p.waitForTimeout(600);
    const h = await p.evaluate(() => [...document.querySelectorAll('#main h3')].map(x => x.textContent));
    const want = ['Qué es', 'Alcance', 'Cómo funciona', 'Reglas', 'Prototipos', 'Dibujos del diseño técnico', 'Plan'];
    if(JSON.stringify(h) !== JSON.stringify(want)) errors.push(`${label}: the development section does not read in its order (${h})`);
    await p.screenshot({ path: path.join(out, `${label}-desarrollo.png`), fullPage: true });
    const opens = [['[data-abrir="diseno"]', 'diseno', '.md h3,.md h4'], ['[data-dibujo]', 'dibujo', 'iframe[srcdoc]'], ['[data-fase]', 'fase', 'dl.est'], ['[data-pieza]', 'pieza', 'dl.est']];
    for(const [sel, name, inside] of opens){
      const btn = await p.$('#main ' + sel);
      if(!btn){ errors.push(`${label}: no ${sel} to open`); continue; }
      await btn.click(); await p.waitForTimeout(400);
      const ok = await p.evaluate(s => { const m = document.querySelector('#modal'); return !m.hidden && !!m.querySelector(s); }, inside);
      if(!ok) errors.push(`${label}: ${name} does not open in the window`);
      await p.screenshot({ path: path.join(out, `${label}-ventana-${name}.png`) });
      if(name === 'dibujo') await p.keyboard.press('Escape');
      else if(name === 'fase') await p.mouse.click(5, 5);
      else await p.click('#modal [data-cerrar]');
      await p.waitForTimeout(200);
      if(!(await p.evaluate(() => document.querySelector('#modal').hidden))) { errors.push(`${label}: the window of ${name} does not close`); await p.keyboard.press('Escape'); }
    }
    const idx = await p.evaluate(() => { const li = [...document.querySelectorAll('#idx > ul > li')]; const last = li[li.length - 1]; return {logo: !!(last && last.querySelector('a[data-logo]')), ley: !document.querySelector('#idx [data-leyenda]')}; });
    if(!idx.logo || !idx.ley) errors.push(`${label}: the sidebar does not close with the mark (${idx.logo}) or still carries a legend (${!idx.ley})`);
    await ctx.close();
  }
  await dev('claro', { viewport: { width: 1280, height: 900 }, colorScheme: 'light' });
  await dev('movil', { viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true });
  await pass('completo.html', 'oscuro', { viewport: { width: 1280, height: 900 }, colorScheme: 'dark' });
  await pass('completo.html', 'movil', { viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true });
  await b.close();
  for(const e of errors) console.log('  FALLA ' + e);
  console.log(errors.length ? `${errors.length} failure(s) in the walk.` : '  bien  the page walk, in light, dark and mobile, without errors');
  process.exit(errors.length ? 1 : 0);
})();
