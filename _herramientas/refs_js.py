#!/usr/bin/env python3
"""Auditoría 2026-10 · genera el bloque JSX de citas APA 7 (REFS + <Cita> + <Referencias>) para un SPA de módulo.

Uso: python3 refs_js.py <salida.jsx> <clave> [<clave> ...]
- Lee _fuentes/referencias.json (exportación de Zotero) y formatea con apa.py.
- Desambigua autor-año dentro del conjunto (APA 7: 2018a, 2018b, ordenadas por título) y antepone iniciales
  cuando dos primeros autores comparten apellido pero no inicial (APA 7 §8.20: «Y. Song» / «J. Song»).
- El bloque resultante se pega UNA vez dentro del <script type="text/babel"> del módulo, antes de las secciones.
"""
import json, os, sys
from apa import cita, referencia, anio, _url, _iniciales

BASE = os.path.dirname(os.path.abspath(__file__))
MAESTRA = os.path.abspath(os.path.join(BASE, '..', '_fuentes', 'referencias.json'))

def js(s):
    return "'" + s.replace('\\', '\\\\').replace("'", "\\'") + "'"

def main():
    salida, claves = sys.argv[1], list(dict.fromkeys(sys.argv[2:]))
    B = {b['id']: b for b in json.load(open(MAESTRA, encoding='utf-8'))}
    faltan = [k for k in claves if k not in B]
    if faltan:
        sys.exit(f'claves inexistentes en la maestra: {faltan}')
    datos = {}
    for k in claves:
        e = B[k]
        c = cita(e)
        a, y = c.rsplit(', ', 1)
        segs = referencia(e)
        u = _url(e)
        if u and segs and segs[-1][0].strip() == u:
            segs = segs[:-1]
        if segs:
            segs[-1][0] = segs[-1][0].rstrip()
        datos[k] = {'a': a, 'y': y, 'r': segs, 'u': u, 't': (e.get('title') or '').lower()}
    # APA 7 (§8.20): primeros autores con el mismo apellido e iniciales distintas → iniciales en todas sus citas
    # («Y. Song et al., 2021» frente a «J. Song et al., 2021»). Mismo apellido y misma primera inicial = misma persona.
    por_apellido = {}
    for k in claves:
        auts = B[k].get('author') or B[k].get('editor') or []
        p = auts[0] if auts else {}
        if 'literal' in p or not p.get('given'):
            continue
        fam = (p.get('non-dropping-particle', '') + ' ' + p.get('family', '')).strip()
        por_apellido.setdefault(fam, {}).setdefault(p['given'].strip()[0].upper(), []).append((k, p['given']))
    for fam, por_inicial in por_apellido.items():
        if len(por_inicial) < 2:
            continue
        for ks in por_inicial.values():
            for k, given in ks:
                datos[k]['a'] = f"{_iniciales(given)} {datos[k]['a']}"
                print(f'iniciales (APA 8.20): {k} → {datos[k]["a"]}', file=sys.stderr)
    # desambiguación autor-año
    grupos = {}
    for k, d in datos.items():
        grupos.setdefault((d['a'], d['y']), []).append(k)
    for (a, y), ks in grupos.items():
        if len(ks) < 2:
            continue
        for i, k in enumerate(sorted(ks, key=lambda x: datos[x]['t'])):
            suf = 'abcdefghijklmnopqrstuvwxyz'[i]
            nuevo = f"{y}-{suf}" if y == 's. f.' else f"{y}{suf}"
            datos[k]['y'] = nuevo
            r0 = datos[k]['r'][0][0]
            datos[k]['r'][0][0] = r0.replace(f"({y}", f"({nuevo}", 1)
            print(f'desambiguada: {k} → {a}, {nuevo}', file=sys.stderr)
    lineas = []
    for k in claves:
        d = datos[k]
        r = ', '.join(f"[{js(t)}, {1 if it else 0}]" for t, it in d['r'])
        lineas.append(f"            {k}: {{ a: {js(d['a'])}, y: {js(d['y'])}, u: {js(d['u'])}, r: [{r}] }},")
    bloque = """        // ===== Citas APA 7 (auditoría 2026-10) =====
        // Datos generados con .claude/auditoria-2026-10/scripts/refs_js.py desde recursos/bibliografia-maestra.json.
        // No editar a mano: regenerar el bloque REFS si cambia la bibliografía maestra.
        const REFS = {
%s
        };
        const refTexto = (k) => (REFS[k] ? REFS[k].r.map((s) => s[0]).join('') + (REFS[k].u ? ' ' + REFS[k].u : '') : k);
        // <Cita k="a, b" /> → «(Autor, 2015; Otro, 2016)». n: forma narrativa «Autor (2015)».
        // Localizador por clave con «@»: k="goodfellow2016deep@sec. 6.5, nielsen2015neural@cap. 2". p: localizador único (una sola clave).
        const Cita = ({ k, n = false, p = '' }) => {
            const ks = k.split(',').map((s) => s.trim()).filter(Boolean).map((s) => { const [c, loc] = s.split('@'); return { c: c.trim(), loc: (loc || '').trim() }; });
            const grupos = [];
            ks.forEach(({ c, loc }) => {
                const R = REFS[c] || { a: c, y: '¿?' };
                const y = R.y + (loc ? `, ${loc}` : '');
                const g = grupos.find((gg) => gg.a === R.a);
                if (g) g.ys.push(y); else grupos.push({ a: R.a, ys: [y] });
            });
            const loc = p ? `, ${p}` : '';
            const titulo = ks.map(({ c }) => refTexto(c)).join('\\n');
            if (n) return <span className="cita" title={titulo}>{grupos.map((g) => `${g.a} (${g.ys.join(', ')}${loc})`).join('; ')}</span>;
            return <span className="cita" title={titulo}>({grupos.map((g) => `${g.a}, ${g.ys.join(', ')}`).join('; ')}{loc})</span>;
        };
        // Lista «Referencias» de un capítulo (APA 7: orden alfabético, sangría francesa).
        const Referencias = ({ claves, titulo = 'Referencias' }) => {
            const ks = [...new Set(claves)].filter((k) => REFS[k]).sort((x, y) => refTexto(x).localeCompare(refTexto(y), 'es'));
            return (
                <section className="mt-10 pt-6 border-t border-gray-200" aria-label={titulo}>
                    <h3 className="text-lg font-bold text-primary mb-3">{titulo}</h3>
                    <ul className="refs-apa space-y-2 text-sm text-gray-700" style={{ listStyle: 'none', paddingLeft: 0 }}>
                        {ks.map((k) => (
                            <li key={k} id={`ref-${k}`} style={{ paddingLeft: '2em', textIndent: '-2em' }}>
                                {REFS[k].r.map((s, i) => (s[1] ? <em key={i}>{s[0]}</em> : <React.Fragment key={i}>{s[0]}</React.Fragment>))}
                                {REFS[k].u ? <>{' '}<a className="text-primary underline break-all" href={REFS[k].u} target="_blank" rel="noopener noreferrer">{REFS[k].u}</a></> : null}
                            </li>
                        ))}
                    </ul>
                </section>
            );
        };
""" % '\n'.join(lineas)
    open(salida, 'w', encoding='utf-8').write(bloque)
    print(f'{len(claves)} claves → {salida}', file=sys.stderr)

if __name__ == '__main__':
    main()
