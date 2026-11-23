import os as _os
_AQUI=_os.path.dirname(_os.path.abspath(__file__))
_HERR=_os.path.dirname(_AQUI)
_RAIZ=_os.path.dirname(_os.path.dirname(_HERR))+'/'
import sys,re,json,html,unicodedata
sys.path.insert(0,_HERR)
sys.path.insert(0,_AQUI)
from apa import referencia,_url
from usos import usos,R,H,CONS
B={x['id']:x for x in json.load(open(R+'Material html/_fuentes/referencias.json'))}
U=usos()
def md(segs,u=None):
    out=''
    for s,it in segs:
        if it and s.strip():
            l=s[:len(s)-len(s.lstrip())]; r=s[len(s.rstrip()):]
            out+=l+'*'+s.strip()+'*'+r
        else: out+=s
    out=out.strip()
    if u: out+=f' [{u}]({u})'
    return re.sub(r'\s+',' ',out)
def entrada(m,k):
    if k in U[m]['refs']:
        e=U[m]['refs'][k]; return md(e['r'],e.get('u'))
    segs=referencia(B[k]); u=_url(B[k])
    if u and segs and segs[-1][0]==u: segs=segs[:-1]
    return md(segs,u or None)
def clave_orden(t):
    t=re.sub(r'\[([^\]]+)\]\([^)]+\)',r'\1',t).replace('*','')
    return unicodedata.normalize('NFD',t).encode('ascii','ignore').decode().lower()
def lista(m,ks):
    xs=[entrada(m,k) for k in dict.fromkeys(ks)]
    return '\n'.join('- '+x for x in sorted(xs,key=clave_orden))
# claves de las páginas de consulta (mismo emparejamiento título+año que la verificación)
from apa import anio
def plain(segs): return re.sub(r'\s+',' ',''.join(s for s,_ in segs)).strip()
def norm(s): return re.sub(r'[^a-z0-9]','',s.lower())
MT={k:(norm(x.get('title','')),anio(x)) for k,x in B.items()}
def claves_consulta(f):
    src=open(H+f).read(); ks=[]
    for m in re.finditer(r'<td[^>]*>(.*?)</td>',src,re.S):
        t=re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>','',m.group(1)))).strip()
        ym=re.search(r'\((\d{4}|s\. f\.)[a-z]?(, [^)]*)?\)\.',t)
        if not ym: continue
        c=[k for k,(ti,yy) in MT.items() if ti and len(ti)>8 and ti in norm(t) and yy==ym.group(1)]
        if c: ks.append(max(c,key=lambda k:len(MT[k][0])))
    return ks
CAP={1:{'Portada':('Presentación del módulo',None),'Cap1':('Capítulo 1.1 — Introducción y contexto histórico','modulos/modulo-1-fundamentos/contenidos/capitulo-1-1-historia'),
        'Cap2':('Capítulo 1.2 — Perceptrón multicapa (MLP) y arquitectura','modulos/modulo-1-fundamentos/contenidos/capitulo-1-2-mlp'),
        'Cap3':('Capítulo 1.3 — La matemática del error y la optimización','modulos/modulo-1-fundamentos/contenidos/capitulo-1-3-optimizacion'),
        'Cap4':('Capítulo 1.4 — El algoritmo de retropropagación','modulos/modulo-1-fundamentos/contenidos/capitulo-1-4-backpropagation'),
        'Cap5':('Capítulo 1.5 — Ajuste, evaluación y ética de modelos','modulos/modulo-1-fundamentos/contenidos/capitulo-1-5-regularizacion'),
        'Evaluacion':('Evaluación y recursos del módulo',None)},
     2:{'Portada':('Presentación del módulo',None),'Cap21':('Capítulo 2.1 — Redes convolucionales (CNN) y Vision Transformers','modulos/modulo-2-arquitecturas/contenidos/capitulo-2-1-cnn'),
        'Cap22':('Capítulo 2.2 — Modelos secuenciales (RNN, LSTM, GRU) y atención','modulos/modulo-2-arquitecturas/contenidos/capitulo-2-2-rnn-lstm-gru'),
        'Cap23':('Capítulo 2.3 — Modelos generativos y espacios latentes','modulos/modulo-2-arquitecturas/contenidos/capitulo-2-3-modelos-generativos'),
        'Evaluacion':('Evaluación del módulo',None)},
     3:{'Portada':('Presentación del módulo',None),'Cap31':('Capítulo 3.1 — *Frameworks* de *deep learning* (TensorFlow, PyTorch y Keras 3)','modulos/modulo-3-implementacion/contenidos/capitulo-3-1-frameworks'),
        'Cap32':('Capítulo 3.2 — Computación de alto rendimiento (GPU, Colab y Kaggle)','modulos/modulo-3-implementacion/contenidos/capitulo-3-2-hpc-gpu'),
        'Cap33':('Capítulo 3.3 — *Pipelines* de datos y despliegue','modulos/modulo-3-implementacion/contenidos/capitulo-3-3-pipelines-deployment'),
        'Evaluacion':('Evaluación del módulo',None)}}
NOMBRE={1:'Módulo 1 — Fundamentos del aprendizaje profundo',2:'Módulo 2 — Arquitecturas especializadas',3:'Módulo 3 — Implementación y herramientas profesionales'}
NOTA={'goodfellow2016deep':'Texto canónico del área: base teórica de la retropropagación, la regularización, las CNN (cap. 9) y las RNN (cap. 10).',
      'zhang2023dive':'Libro abierto con cuadernos ejecutables en PyTorch; acompaña los tres módulos.',
      'geron2025hands':'Edición alineada con PyTorch, el marco del curso; referencia práctica de los Módulos 2 y 3.',
      'geron2022hands':'Edición anterior, basada en Keras y TensorFlow; sigue citada en el Módulo 1.',
      'chollet2025deep':'Edición basada en Keras 3 (*multi-backend*); referencia central del Capítulo 3.1.',
      'chollet2021deep':'Edición anterior a Keras 3; citada en el Módulo 1.',
      'stevens2020deep':'Introducción práctica a PyTorch; bibliografía base del Módulo 3.'}
