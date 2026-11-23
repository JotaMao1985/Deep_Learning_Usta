import os as _os
_AQUI=_os.path.dirname(_os.path.abspath(__file__))
_HERR=_os.path.dirname(_AQUI)
_RAIZ=_os.path.dirname(_os.path.dirname(_HERR))+'/'
import sys,json
sys.path.insert(0,_AQUI)
from comun_biblio import *
ETQ={'Portada':'presentación','Evaluacion':'evaluación','Glosario':'bibliografía base'}
donde={}; modk={}
for m in (1,2,3):
    for s,t,ks in U[m]['secs']:
        lab=('Cap. '+ {'Cap1':'1.1','Cap2':'1.2','Cap3':'1.3','Cap4':'1.4','Cap5':'1.5'}.get(s, s[3]+'.'+s[4:] if s.startswith('Cap') else '')) if s.startswith('Cap') else f'M{m} · {ETQ.get(s,s)}'
        if t=='Bibliografía base': lab=f'M{m} · bibliografía base'
        for k in ks: donde.setdefault(k,[]); lab in donde[k] or donde[k].append(lab); modk.setdefault(k,m)
    for k in claves_consulta(CONS[m]):
        lab=f'consulta M{m}'; donde.setdefault(k,[]); lab in donde[k] or donde[k].append(lab); modk.setdefault(k,m)
EXTRA={'stanford_cs231n':'nota del Cap. 2.3','amatrodrigo_forecasting':'Guía 2','amatrodrigo_series':'Guía 3','javeriana_podcast':'recurso complementario','olah2017feature':'nota del Cap. 2.3'}
for k,v in EXTRA.items(): donde.setdefault(k,[]).append(v) if v not in donde.get(k,[]) else None
WEB={'webpage','software','motion_picture','broadcast','speech','post-weblog','post','article-newspaper','article-magazine','dataset'}
ks=[k for k in donde if B[k]['type'] in WEB or k in EXTRA]
CAT=[('📘 Documentación técnica y sitios oficiales','Documentación de *frameworks*, bibliotecas, hardware y plataformas de cómputo, sobre todo del [[modulos/modulo-3-implementacion/contenidos/capitulo-3-1-frameworks|Módulo 3]].',lambda e:e['type']=='webpage' and e['id']!='javeriana_podcast'),
     ('🧰 Software y repositorios','Herramientas y repositorios de código citados en los capítulos.',lambda e:e['type']=='software'),
     ('🎨 Blogs, visualizaciones y divulgación','Material de apoyo conceptual: explicaciones ilustradas, visualizaciones interactivas, prensa y pódcast.',lambda e:e['type'] in ('post-weblog','post','article-newspaper','article-magazine') or e['id'] in ('olah2017feature','javeriana_podcast') or (e['type']=='broadcast' and (e.get('genre') or '').startswith('Episodio de pódcast'))),
     ('🎥 Videos y conferencias','Clases y videos de divulgación (en español e inglés) usados en los capítulos y en las cápsulas de *microlearning*.',lambda e:e['type'] in ('motion_picture','broadcast','speech')),
     ('🗂️ Conjuntos de datos','Datos de práctica referenciados en los capítulos; el inventario completo está en el [[recursos/catalogo-fuentes-datos|Catálogo de fuentes de datos]].',lambda e:e['type']=='dataset')]
def ent(k):
    m=modk.get(k,1)
    return entrada(m,k)+' · <small>'+'; '.join(donde[k])+'</small>'
out=[];A=out.append
A('---\ntags:\n  - recurso\n  - referencia\n  - webgrafia\nfecha_creacion: 2026-06-01\nfecha_actualizacion: 2026-10-12\n---\n')
A('# 🌐 Webgrafía del Curso\n')
A('Recursos en línea —documentación oficial, software, blogs técnicos, visualizaciones, videos y conjuntos de datos— referenciados en los contenidos del curso. Complementa la [[recursos/bibliografia|Bibliografía]], que reúne las mismas fuentes ordenadas por capítulo.\n')
A('> [!info] Cómo leer cada entrada\n> Referencia en APA 7 generada desde `Material html/_fuentes/referencias.json`, seguida (en letra pequeña) de los lugares del curso donde se cita: «Cap. 2.2» es el capítulo, «M1 · presentación» la portada del módulo y «consulta M3» el material de consulta del módulo. Las letras tras el año (s. f.-a, s. f.-b) son las del módulo donde la fuente aparece primero.\n')
usadas=set()
for tit,desc,f in CAT:
    sel=[k for k in ks if k not in usadas and f(B[k])]
    if not sel: continue
    usadas|=set(sel)
    A(f'---\n\n## {tit}\n\n{desc}\n')
    A('\n'.join('- '+x for x in sorted((ent(k) for k in sel),key=clave_orden))+'\n')
resto=[k for k in ks if k not in usadas]
assert not resto,resto
A('> [!tip] Enlaces verificados\n> Todos los enlaces se comprobaron el 2026-10-12. Si alguno deja de responder, la referencia completa (autor, título y fecha) permite localizar la fuente; la [[recursos/bibliografia|Bibliografía]] indica en qué capítulo se usa.\n')
A('---\n## 🔗 Relacionado\n\n- [[Welcome|Mapa del Segundo Cerebro]]\n- [[generalidades/syllabus-curso|Syllabus del Curso]]\n- [[recursos/bibliografia|Bibliografía]]\n- [[recursos/glosario|Glosario de Términos]]\n- [[recursos/catalogo-fuentes-datos|Catálogo de fuentes de datos]]')
open(sys.argv[1],'w').write('\n'.join(out)+'\n')
print(len(ks),'entradas')
