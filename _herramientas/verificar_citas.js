#!/usr/bin/env node
/*
 * Verifica las citas APA de un SPA de módulo (AST).
 * Uso: node _herramientas/verificar_citas.js <archivo.html> [--fuentes DIR] [--boveda DIR]
 *
 * Reglas de siempre (auditoría 2026-10), por componente de sección (Cap1Section, …):
 *   - claves de <Cita k="…"/> que no existen en REFS,
 *   - claves citadas que faltan en la <Referencias claves={[…]}/> de la sección,
 *   - claves listadas en <Referencias> que no se citan (aviso),
 *   - citas autor-año que siguen como texto plano (aviso).
 *
 * Reglas de la política de fuentes (2026-11-22). Solo se exigen a las secciones «en
 * régimen», las que ya pasaron por leer-anotar-escribir-verificar; se declaran en
 * `_fuentes/regimen.json`:
 *     { "01_Modulo_1_….html": { "Cap1Section": { "id": "m1c1", "nota": "modulos/…/capitulo-1-1-historia.md" } } }
 *   F1  toda cita lleva localizador (k="clave@p. 12" o p="…");
 *   F2  cada par clave–localizador tiene fila en `_fuentes/afirmaciones/<id>.json`,
 *       y el ancla de cada fila sigue, literal, en la sección;
 *   F3  toda clave citada está en `_fuentes/referencias.json` y tiene DOI, ISBN o URL;
 *   F4  una obra no está a la vez en «Referencias» y en «Para profundizar»
 *       (<Referencias titulo="Para profundizar" …/>);
 *   F5  paridad: las claves citadas en la sección son las mismas que enlaza la nota
 *       Markdown del capítulo (`[[investigacion/fuentes/<clave>|…]]`).
 *
 * Sale con 1 si falla una regla (no un aviso).
 */
const fs = require('fs');
const path = require('path');
const MATERIAL = path.resolve(__dirname, '..');
const args = process.argv.slice(2);
const opcion = (n, d) => { const i = args.indexOf(n); return i >= 0 ? args.splice(i, 2)[1] : d; };
const DIR_FUENTES = path.resolve(opcion('--fuentes', path.join(MATERIAL, '_fuentes')));
const BOVEDA = path.resolve(opcion('--boveda', path.join(MATERIAL, '..')));
const archivo = args[0];
if (!archivo) { console.error('Uso: node verificar_citas.js <archivo.html> [--fuentes DIR] [--boveda DIR]'); process.exit(2); }

let parser;
for (const base of [path.join(MATERIAL, '..', 'dl-explorer'), MATERIAL, process.cwd()]) {
  try { parser = require(require.resolve('@babel/parser', { paths: [base] })); break; } catch (e) { /* siguiente */ }
}
if (!parser) { console.error('No se encuentra @babel/parser (está en dl-explorer/node_modules).'); process.exit(2); }

const leerJSON = (p, d) => (fs.existsSync(p) ? JSON.parse(fs.readFileSync(p, 'utf8')) : d);
const src = fs.readFileSync(archivo, 'utf8');
const lineas = src.split('\n');
const regimen = leerJSON(path.join(DIR_FUENTES, 'regimen.json'), {})[path.basename(archivo)] || {};
const referencias = new Map(leerJSON(path.join(DIR_FUENTES, 'referencias.json'), []).map((e) => [e.id, e]));
const plano = (s) => s.replace(/\s+/g, ' ').trim();

const re = /<script\b([^>]*)>([\s\S]*?)<\/script>/gi;
let m;
const refs = new Set();
const porSeccion = {}; // nombre → {citas, pares, lista, profundizar, rango}
const textoPlano = [];
const sec = (n) => (porSeccion[n] = porSeccion[n] || { citas: new Map(), pares: [], lista: null, profundizar: new Set(), listaLinea: 0 });

function attr(el, nombre) {
  const a = el.openingElement.attributes.find((x) => x.type === 'JSXAttribute' && x.name.name === nombre);
  return a ? a.value : null;
}
function walk(n, seccion) {
  if (!n || typeof n.type !== 'string') return;
  if (n.type === 'JSXElement') {
    const nm = n.openingElement.name.name;
    if (nm === 'Cita') {
      const v = attr(n, 'k');
      const k = v && v.type === 'StringLiteral' ? v.value : null;
      const pv = attr(n, 'p');
      const p = pv && pv.type === 'StringLiteral' ? pv.value.trim() : '';
      if (k) k.split(',').map((s) => s.trim()).filter(Boolean).forEach((trozo) => {
        const [c, loc] = trozo.split('@').map((x) => (x || '').trim());
        const s = sec(seccion);
        if (!s.citas.has(c)) s.citas.set(c, []);
        s.citas.get(c).push(n.loc.start.line);
        s.pares.push({ clave: c, loc: loc || p, linea: n.loc.start.line });
      });
    }
    if (nm === 'Referencias') {
      const v = attr(n, 'claves');
      const s = sec(seccion);
      const t = attr(n, 'titulo');
      const titulo = t && t.type === 'StringLiteral' ? t.value : 'Referencias';
      const claves = [];
      if (v && v.type === 'JSXExpressionContainer' && v.expression.type === 'ArrayExpression')
        v.expression.elements.forEach((e) => e && e.type === 'StringLiteral' && claves.push(e.value));
      if (/^para profundizar/i.test(titulo)) claves.forEach((c) => s.profundizar.add(c));
      else {
        s.lista = s.lista || new Set();
        s.listaLinea = n.loc.start.line;
        s.titulo = titulo;
        claves.forEach((c) => s.lista.add(c));
      }
    }
  }
  if (n.type === 'JSXText' || (n.type === 'StringLiteral' && seccion)) {
    const v = n.value || '';
    const mm = (v.match(/\([^()]*?[A-ZÁÉÍÓÚ][^()]*?,\s(?:1[89]\d\d|20\d\d)[a-z]?[^()]*\)/g) || [])
      .concat(v.match(/[A-ZÁÉÍÓÚ][\wáéíóúñ'\-]+(?: et al\.)? \((?:1[89]|20)\d\d[a-z]?\)/g) || []);
    if (mm.length) mm.forEach((x) => textoPlano.push(`${seccion || '?'} L${n.loc.start.line}: ${x}`));
  }
  for (const k of Object.keys(n)) {
    if (['loc', 'start', 'end', 'extra', 'leadingComments', 'trailingComments'].includes(k)) continue;
    const v = n[k];
    if (Array.isArray(v)) v.forEach((x) => x && typeof x.type === 'string' && walk(x, seccion));
    else if (v && typeof v.type === 'string') walk(v, seccion);
  }
}
while ((m = re.exec(src))) {
  if (!/text\/babel/.test(m[1])) continue;
  const startLine = src.slice(0, m.index + m[0].indexOf('>') + 1).split('\n').length;
  const ast = parser.parse(m[2], { sourceType: 'script', startLine, plugins: ['jsx'], errorRecovery: true });
  for (const st of ast.program.body) {
    if (st.type === 'VariableDeclaration') {
      for (const d of st.declarations) {
        const nombre = d.id && d.id.name;
        if (nombre === 'REFS' && d.init && d.init.type === 'ObjectExpression')
          d.init.properties.forEach((p) => refs.add(p.key.name || p.key.value));
        walk(d.init, nombre);
        if (nombre && d.init && d.init.loc) sec(nombre).rango = [d.init.loc.start.line, d.init.loc.end.line];
      }
    } else walk(st, null);
  }
}

let error = 0;
const falla = (t) => { error = 1; console.log('  ✖ ' + t); };
console.log(`REFS: ${refs.size} claves`);
for (const [nombre, s] of Object.entries(porSeccion)) {
  const citadas = [...s.citas.keys()];
  const enRegimen = regimen[nombre];
  if (!citadas.length && !s.lista && !enRegimen) continue;
  const inexist = citadas.filter((c) => !refs.has(c));
  const faltan = s.lista ? citadas.filter((c) => !s.lista.has(c)) : citadas;
  const sobran = s.lista ? [...s.lista].filter((c) => !s.citas.has(c)) : [];
  const listaInexist = [...(s.lista || []), ...s.profundizar].filter((c) => !refs.has(c));
  console.log(`\n${nombre}: ${citadas.length} claves citadas · lista «${s.titulo || '—'}» ${s.lista ? s.lista.size + ' (L' + s.listaLinea + ')' : 'AUSENTE'}`
    + (s.profundizar.size ? ` · «Para profundizar» ${s.profundizar.size}` : '') + (enRegimen ? ` · EN RÉGIMEN (${enRegimen.id})` : ''));
  if (inexist.length) falla('claves inexistentes en REFS: ' + inexist.join(', '));
  if (listaInexist.length) falla('claves de las listas inexistentes en REFS: ' + listaInexist.join(', '));
  if (citadas.length && faltan.length) falla('citadas pero ausentes de la lista: ' + faltan.join(', '));
  if (sobran.length) console.log('  ⚠ en la lista sin cita en la sección: ' + sobran.join(', '));
  if (!enRegimen) continue;

  // F1 — localizador
  s.pares.filter((p) => !p.loc).forEach((p) => falla(`F1 cita sin localizador: ${p.clave} (L${p.linea})`));
  // F2 — registro y ancla
  const registro = leerJSON(path.join(DIR_FUENTES, 'afirmaciones', `${enRegimen.id}.json`), { filas: [] }).filas;
  const texto = s.rango ? plano(lineas.slice(s.rango[0] - 1, s.rango[1]).join('\n')) : plano(src);
  s.pares.filter((p) => p.loc).forEach((p) => {
    if (!registro.some((f) => f.clave === p.clave && f.loc === p.loc))
      falla(`F2 cita sin fila en el registro: ${p.clave}@${p.loc} (L${p.linea})`);
  });
  registro.forEach((f) => {
    if (!texto.includes(plano(f.ancla))) falla(`F2 el ancla de ${f.id} ya no está en la sección: «${f.ancla}»`);
    if (!s.pares.some((p) => p.clave === f.clave && p.loc === f.loc))
      falla(`F2 la fila ${f.id} (${f.clave}@${f.loc}) no corresponde a ninguna cita de la sección`);
  });
  // F3 — la fuente existe y tiene identificador
  [...citadas, ...s.profundizar].forEach((c) => {
    const e = referencias.get(c);
    if (!e) falla(`F3 ${c} no está en referencias.json (la exportación de Zotero)`);
    else if (!(e.DOI || e.ISBN || e.URL)) falla(`F3 ${c} no tiene DOI, ISBN ni URL`);
  });
  // F4 — citar y recomendar se excluyen
  [...s.profundizar].filter((c) => s.citas.has(c)).forEach((c) => falla(`F4 ${c} está citada y también en «Para profundizar»`));
  // F5 — paridad con la nota Markdown
  if (enRegimen.nota) {
    const rutaNota = path.join(BOVEDA, enRegimen.nota);
    if (!fs.existsSync(rutaNota)) console.log(`  ⚠ F5 no se alcanza la nota ${enRegimen.nota} (¿fuera de la bóveda?): paridad sin comprobar`);
    else {
      const enNota = new Set([...fs.readFileSync(rutaNota, 'utf8').matchAll(/\[\[investigacion\/fuentes\/([a-z][a-z0-9_-]*)\|/g)].map((x) => x[1]));
      citadas.filter((c) => !enNota.has(c)).forEach((c) => falla(`F5 ${c} se cita en el HTML y no en la nota`));
      [...enNota].filter((c) => !s.citas.has(c)).forEach((c) => falla(`F5 ${c} se cita en la nota y no en el HTML`));
    }
  }
}
if (textoPlano.length) { console.log('\nCitas en texto plano (convertir a <Cita>):'); textoPlano.forEach((x) => console.log('  ' + x)); }
process.exit(error);
