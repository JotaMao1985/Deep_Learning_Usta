#!/usr/bin/env python3
"""Formateador APA 7 (español) para el CSL-JSON maestro del curso.

Uso como módulo:  from apa import cita, referencia
Uso en consola:   python3 apa.py <bibliografia.json> [clave ...]   → imprime cita y referencia en markdown

Convenciones (fijadas en la auditoría 2026-10):
  · «y» entre autores (sin coma serial), «et al.» solo en la cita en el texto (3+ autores).
  · Títulos de obras autónomas en cursiva; artículos y capítulos en redonda.
  · DOI como URL https://doi.org/…; sin fecha → «(s. f.)».
Salida estructurada: lista de segmentos [texto, cursiva:bool] para renderizar sin HTML crudo.
"""
import json, sys, re

def _iniciales(given):
    partes = re.split(r'[\s]+', given.strip())
    out = []
    for p in partes:
        if not p:
            continue
        if '-' in p:
            out.append('-'.join(s[0] + '.' for s in p.split('-') if s))
        elif re.fullmatch(r'[A-ZÁÉÍÓÚÑ]\.?', p):
            out.append(p[0] + '.')
        else:
            out.append(p[0] + '.')
    return ' '.join(out)

def _autor_ref(a):
    if 'literal' in a:
        return a['literal']
    fam = (a.get('non-dropping-particle', '') + ' ' + a.get('family', '')).strip()
    r = f"{fam}, {_iniciales(a.get('given', ''))}".rstrip(', ') if a.get('given') else fam
    return r + (f" {a['suffix']}" if a.get('suffix') else '')

def _autor_cita(a):
    if 'literal' in a:
        return a['literal']
    return (a.get('non-dropping-particle', '') + ' ' + a.get('family', '')).strip()

def _autores_ref(auts):
    n = [_autor_ref(a) for a in auts]
    if not n:
        return ''
    if len(n) == 1:
        return n[0]
    if len(n) <= 20:
        return ', '.join(n[:-1]) + ' y ' + n[-1]
    return ', '.join(n[:19]) + ', … ' + n[-1]

def anio(e):
    dp = (e.get('issued') or {}).get('date-parts') or [[None]]
    y = dp[0][0] if dp and dp[0] else None
    return str(y) if y else 's. f.'

# Tipos que llevan fecha completa en la referencia (APA 7: videos, blogs, páginas web, prensa y revistas).
FECHA_COMPLETA = ('motion_picture', 'broadcast', 'post-weblog', 'post', 'webpage', 'article-newspaper', 'article-magazine')

MESES = ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre']

def fecha_ref(e):
    """Fecha de la referencia: año, o «2018, 3 de octubre» para videos, blogs y páginas web."""
    dp = ((e.get('issued') or {}).get('date-parts') or [[None]])[0]
    if e.get('type') in FECHA_COMPLETA and len(dp) >= 3 and dp[0]:
        return f"{dp[0]}, {dp[2]} de {MESES[dp[1] - 1]}"
    if e.get('type') in FECHA_COMPLETA and len(dp) == 2 and dp[0]:
        return f"{dp[0]}, {MESES[dp[1] - 1]}"
    return anio(e)

def cita(e):
    """Texto de la cita en el texto, sin paréntesis: «Kingma y Ba, 2015»."""
    auts = e.get('author') or e.get('editor') or []
    if not auts:
        base = e.get('title', '')[:40]
    elif len(auts) == 1:
        base = _autor_cita(auts[0])
    elif len(auts) == 2:
        base = f"{_autor_cita(auts[0])} y {_autor_cita(auts[1])}"
    else:
        base = f"{_autor_cita(auts[0])} et al."
    return f"{base}, {anio(e)}"

def _url(e):
    if e.get('DOI'):
        d = re.sub(r'^https?://(dx\.)?doi\.org/', '', e['DOI'])
        return f"https://doi.org/{d}"
    return e.get('URL', '')

def referencia(e):
    """Lista de segmentos [texto, cursiva] en APA 7 (es)."""
    t = e.get('type', '')
    S = []
    add = lambda s, it=False: S.append([s, it])
    auts = e.get('author') or []
    eds = e.get('editor') or []
    if auts:
        a = _autores_ref(auts)
        add(a + ('' if a.endswith('.') else '.') + f" ({fecha_ref(e)}). ")
    elif eds:
        add(_autores_ref(eds) + (' (Ed.). ' if len(eds) == 1 else ' (Eds.). ') + f"({fecha_ref(e)}). ")
    else:
        add(f"({fecha_ref(e)}). ")
    titulo = (e.get('title') or '').rstrip('.')
    cont = e.get('container-title', '')
    vol, num, pag = e.get('volume'), e.get('issue'), e.get('page')
    edit = e.get('publisher', '')
    if t in ('article-journal',):
        add(titulo + '. ')
        if cont:
            add(cont, True)
            if vol:
                add(', ')
                add(str(vol), True)
            if num:
                add(f"({num})")
            if pag:
                add(f", {pag}")
            elif e.get('number'):
                add(f", Artículo {e['number']}")   # número de artículo (revistas sin paginación)
            add('. ')
    elif t in ('paper-conference', 'chapter'):
        add(titulo + '. ')
        if cont:
            add('En ')
            add(cont, True)
            det = ([f"Vol. {vol}"] if vol else []) + ([f"pp. {pag}"] if pag else [])
            if det:
                add(f" ({', '.join(det)})")
            add('. ')
        if edit:
            add(edit + '. ')
        elif e.get('collection-title'):
            add(e['collection-title'] + '. ')
    elif t == 'broadcast' and (e.get('genre') or '').startswith('Episodio de pódcast'):
        # APA 7: el título del episodio va en redonda y el del pódcast en cursiva, precedido de «En»
        add(titulo + (f" (N.º {e['number']})" if e.get('number') else '') + f" [{e['genre']}]. ")
        if cont:
            add('En ')
            add(cont, True)
            add('. ')
    elif t in ('post-weblog', 'post', 'article-newspaper', 'article-magazine'):
        add(titulo + '. ')
        if cont:
            add(cont, True)
            add('. ')
    else:
        etiqueta = {'dataset': ' [Conjunto de datos]', 'software': ' [Software]', 'motion_picture': ' [Video]',
                    'broadcast': ' [Video]', 'speech': ' [Conferencia]'}.get(t, '')
        add(titulo, True)
        extra = []
        if e.get('edition'):
            extra.append(f"{e['edition']}.ª ed.")
        if e.get('number') and t in ('report', 'legislation'):
            extra.append(e['number'])
        if e.get('version'):
            extra.append(f"Versión {e['version']}")
        if extra:
            add(f" ({'; '.join(extra)})")
        if t == 'thesis' and e.get('genre'):
            etiqueta = f" [{e['genre']}" + (f", {edit}]" if edit else ']')
            edit = ''
        elif e.get('genre') and t != 'thesis':
            etiqueta = f" [{e['genre']}]"
        add(etiqueta + '. ')
        if cont and t in ('webpage', 'motion_picture', 'broadcast', 'chapter', 'speech'):
            add(cont + '. ')
        if t == 'thesis' and e.get('archive'):
            add(e['archive'] + '. ')   # repositorio institucional (APA 7, tesis publicada)
        if edit and edit not in ' '.join(x for x, _ in S):
            add(edit + '. ')
    u = _url(e)
    if u:
        add(u)
    # limpieza de dobles puntos/espacios (también entre segmentos: «¿…?*.» → «¿…?*»)
    for i in range(1, len(S)):
        if S[i][0].startswith('.') and S[i - 1][0].rstrip().endswith(('?', '!', '.')):
            S[i][0] = S[i][0][1:]
    for s in S:
        s[0] = re.sub(r'\.\.(?!\.)', '.', s[0]).replace('  ', ' ')
        s[0] = re.sub(r'([?!])\.', r'\1', s[0])
    return S

def a_markdown(segs):
    return ''.join(f"*{s}*" if it and s.strip() else s for s, it in segs).strip()

if __name__ == '__main__':
    B = {b['id']: b for b in json.load(open(sys.argv[1]))}
    claves = sys.argv[2:] or list(B)[:10]
    for k in claves:
        e = B[k]
        print(f"({cita(e)})  ←  {k}\n  {a_markdown(referencia(e))}\n")
