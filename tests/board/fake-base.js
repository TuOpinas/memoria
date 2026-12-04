// Replaces window.claude with an in-memory base holding the test data. Only for tests.
window.__D = __DATA__;
(function(){
 const D = window.__D;
 const snap = col => ({docs: Object.entries(D[col]||{}).map(([id,v])=>({id, data:()=>v}))});
 // like the real base, each write notifies whoever listens to the collection (1.24: the row's flows are tested whole)
 const notify = col => setTimeout(() => ((window.__subs||{})[col]||[]).forEach(cb => cb(snap(col))), 0);
 let seq = 0;
 const db = {
  collection: name => ({ onSnapshot:(cb)=>{ ((window.__subs = window.__subs || {})[name] = window.__subs[name] || []).push(cb); setTimeout(()=>cb(snap(name)),0); return ()=>{}; }, add: async v=>{ const id='n'+Date.now()+'-'+(++seq); (D[name]=D[name]||{})[id]=v; notify(name); return {id}; } }),
  doc: path => { const [c,id]=path.split('/'); const ds = () => { const v=(D[c]||{})[id]; return {exists:!!v, data:()=>v}; }; return { onSnapshot:(cb)=>{ ((window.__subs = window.__subs || {})[path] = window.__subs[path] || []).push(()=>cb(ds())); setTimeout(()=>cb(ds()),0); return ()=>{}; }, delete: async()=>{ delete (D[c]||{})[id]; notify(c); }, update: async u=>{ Object.assign(D[c][id],u); notify(c); }, set: async v=>{ (D[c]=D[c]||{})[id]=v; notify(c); } }; }
 };
 const user = { me: async()=>({id:'u_1', __USER__}) };
 const mcp = { callTool: async(...a)=>{ (window.__calls = window.__calls || []).push(a); return {}; } };
 // simulates another session writing to a collection with the page open: notifies whoever listens to it again
 // name is a collection («cierres») or a document («meta/estado»)
 window.__emit = name => ((window.__subs||{})[name]||[]).forEach(cb => cb(snap(name)));
 // the files the update publishes (1.24.1), served from the same data: the page asks for them with fetch.
 // With window.__NO_FILES the page does not find them and reads from the base, like a board without its first 1.24.1 sync.
 const _fetch = window.fetch;
 window.fetch = async (u, o) => {
  const m = /(?:^|\/)datos\/(\w+)(?:\/([\w.~-]+))?\.json$/.exec(String(u));
  if(!m) return _fetch(u, o);
  (window.__requested = window.__requested || []).push(String(u));
  if(window.__NO_FILES) return new Response("", {status: 404});
  const props = Object.fromEntries(Object.entries(D.cambios||{}).filter(([,v]) => v.tipo === "propuesta"));
  let body = {estado: (D.meta||{}).estado || {}, tablero: {areas: D.areas||{}, proyectos: D.proyectos||{}, resumenes: D.resumenes||{}, enfoque: (D.enfoque||{}).actual || null},
                  propuestas: props, detalle: D.detalle||{}}[m[1]];
  // since 1.24.2, datos/detalle/<area>.json: that area's; with window.__ONE_DETAIL (a 1.24.1 board) it does not exist
  // since 1.24.4, datos/proyectos/<area>.json, and tablero.json without the projects; with window.__ONE_BOARD, as before
  const areaOf = id => id.split("--")[0];
  if(m[2] !== undefined){
   // F14B: the HTML pages of the folder, one file each by its fingerprint
   if(m[1] === "paginas") body = (D.paginas || {})[m[2]];
   else if(m[1] === "detalle" && !window.__ONE_DETAIL) body = Object.fromEntries(Object.entries(D.detalle||{}).filter(([id]) => areaOf(id) === m[2]));
   else if(m[1] === "proyectos" && !window.__ONE_BOARD) body = Object.fromEntries(Object.entries(D.proyectos||{}).filter(([id]) => areaOf(id) === m[2]));
   else return new Response("", {status: 404});
  } else if(m[1] === "detalle" && !window.__ONE_DETAIL) return new Response("", {status: 404});
  else if(m[1] === "tablero" && !window.__ONE_BOARD){ body = {...body}; delete body.proyectos; }
  else if(m[1] === "estado" && !window.__ONE_BOARD) body = {...body, proyectos_areas: [...new Set(Object.keys(D.proyectos||{}).map(areaOf))].sort()};
  return body === undefined ? new Response("", {status: 404}) : new Response(JSON.stringify(body), {status: 200, headers: {"Content-Type": "application/json"}});
 };
 window.claude = { use: async n => n==='db'?db : n==='user'?user : n==='mcp'?mcp : null };
})();
