import os as _os
_AQUI=_os.path.dirname(_os.path.abspath(__file__))
_HERR=_os.path.dirname(_AQUI)
_RAIZ=_os.path.dirname(_os.path.dirname(_HERR))+'/'
import json,re,sys,unicodedata
sys.path.insert(0,_AQUI)
from capitulos import capitulo,fold
g=json.load(open(_AQUI+'/glosarios.json'))
NOTA={'1.1':('modulos/modulo-1-fundamentos/contenidos/capitulo-1-1-historia','Cap. 1.1: Historia'),'1.2':('modulos/modulo-1-fundamentos/contenidos/capitulo-1-2-mlp','Cap. 1.2: MLP'),
 '1.3':('modulos/modulo-1-fundamentos/contenidos/capitulo-1-3-optimizacion','Cap. 1.3: Optimización'),'1.4':('modulos/modulo-1-fundamentos/contenidos/capitulo-1-4-backpropagation','Cap. 1.4: Retropropagación'),
 '1.5':('modulos/modulo-1-fundamentos/contenidos/capitulo-1-5-regularizacion','Cap. 1.5: Regularización y evaluación'),
 '2.1':('modulos/modulo-2-arquitecturas/contenidos/capitulo-2-1-cnn','Cap. 2.1: CNN y ViT'),'2.2':('modulos/modulo-2-arquitecturas/contenidos/capitulo-2-2-rnn-lstm-gru','Cap. 2.2: Secuencias y atención'),
 '2.3':('modulos/modulo-2-arquitecturas/contenidos/capitulo-2-3-modelos-generativos','Cap. 2.3: Modelos generativos'),
 '3.1':('modulos/modulo-3-implementacion/contenidos/capitulo-3-1-frameworks','Cap. 3.1: Frameworks'),'3.2':('modulos/modulo-3-implementacion/contenidos/capitulo-3-2-hpc-gpu','Cap. 3.2: HPC/GPU'),
 '3.3':('modulos/modulo-3-implementacion/contenidos/capitulo-3-3-pipelines-deployment','Cap. 3.3: Pipelines y despliegue')}
FORZAR={'F1':'1.5','Curva de aprendizaje':'1.5','DCGAN':'2.3','Convolución separable en profundidad':'2.1',
 'Cuantización':'3.3','CUDA OOM':'3.2',
 'Juego minimax (función de valor)':'2.3','Autograd':'1.4',
 'Adam':'1.3','AUC (área bajo la curva ROC)':'1.5','API REST':'3.3','Atención':'2.2','Consulta, clave y valor (Q, K, V)':'2.3','Cuello de botella':'2.3',
 'DataLoader (PyTorch)':'3.3','tf.data (TensorFlow)':'3.3','num_workers':'3.3','Mixup / CutMix':'3.3','DDP (DistributedDataParallel)':['3.1','3.2'],'FSDP':['3.1','3.2'],
 'Precisión mixta automática (AMP, *automatic mixed precision*)':['3.1','3.2'],'Escalado de pérdida':['3.1','3.2'],'SIMT':'3.2','TorchScript':'3.3',
 'Estado oculto':'2.2','*Dropout*':'1.5','Época (*epoch*)':'1.3','ReLU':'1.2','Sigmoide':'1.2','Grafo computacional':'1.4','Gamma (γ) y beta (β)':'1.5',
 'Procesos directo e inverso (*forward* / *reverse*)':'2.3','LiteRT':'3.3','CUDA':'3.2','Precarga (*prefetch*)':'3.3','VRAM':'3.2',
 'L1':'1.5','Equilibrio de la GAN':'2.3','Generación autorregresiva':'2.3','Invarianza a la traslación':'2.1','Kaggle Notebooks':'3.2',
 'Modelos de difusión latente':'2.3','Truco de reparametrización':'2.3'}
def head(t): return fold(re.sub(r'\s*\(.*\)','',t.replace('*','')).strip())
def mathobs(d): return re.sub(r'\\\((.+?)\\\)',r'$\1$',d)
def nombres(t):
    """Nombres con que se reconoce un término: el principal y los que van entre paréntesis."""
    t=t.replace('*','')
    ks=[re.sub(r'\s*\(.*?\)','',t).strip()]+re.findall(r'\(([^)]+)\)',t)
    return {fold(k.strip()) for k in ks if len(k.strip())>=3}
def cap_de(t,m):
    f=FORZAR.get(t)
    if f: return f if isinstance(f,list) else [f]
    c=capitulo(t,m)
    return [c[0]] if c else []
# Regla única: toda definición sale de un glosario publicado. Aquí no se escribe ninguna.
E={}      # head -> [termino, definicion, [caps], {modulo: definicion}]
VISTOS={} # nombre -> head
# 1) Núcleo: los glosarios de los tres módulos. Si un término está en dos, se conserva la
#    definición del primero y se añade la del otro, rotulada, cuando el texto difiere.
for m in ('M1','M2','M3'):
    for t,d in g[m]:
        h=head(t); d=mathobs(d); n=int(m[1])
        if h in E:
            E[h][2]+= [c for c in cap_de(t,n) if c not in E[h][2]]
            if d.strip()!=E[h][1].strip(): E[h][3][n]=d
            continue
        E[h]=[t,d,cap_de(t,n),{}]
        for k in nombres(t): VISTOS.setdefault(k,h)
# 2) Rutas: solo los términos que el núcleo no tiene bajo ningún nombre.
# Variantes de nombre de términos del núcleo que la comparación automática no reconoce (solo nombres).
ALIAS={'*Query*, *Key*, *Value*','Validación cruzada','Difusión (modelos de)','Estado de la celda (*cell state*)','Paso hacia adelante (*forward pass*)'}
OMITIDOS=[]
for m in ('R1','R2','R3'):
    for t,d in g[m]:
        h=head(t)
        if h in E or t in ALIAS or (nombres(t)&set(VISTOS)): OMITIDOS.append((m,t)); continue
        E[h]=[t,mathobs(d),cap_de(t,int(m[1])),{}]
        for k in nombres(t): VISTOS.setdefault(k,h)
for h,e in E.items():
    for n,d in sorted(e[3].items()): e[1]+=f' *En el Módulo {n}:* {d}'
E={h:e[:3] for h,e in E.items()}
# salida
def letra(t): return re.search(r'[a-z0-9]',fold(t)).group(0).upper()
def orden(t): return re.sub(r'^[^a-z0-9]+','',fold(t.replace('*','')))
items=sorted(E.values(),key=lambda x:orden(x[0]))
out=[];A=out.append
A('---\ntags:\n  - recurso\n  - referencia\n  - glosario\nfecha_creacion: 2026-06-01\nfecha_actualizacion: '+__import__('datetime').date.today().isoformat()+'\n---\n')
A('# 🔤 Glosario de Términos\n')
A(f'Definiciones operativas de los conceptos clave del curso **Profundización I: Redes Neuronales - Deep Learning**: {len(items)} términos que unifican los glosarios de los tres módulos interactivos y de sus rutas de aprendizaje. Cada término enlaza al capítulo donde se desarrolla en profundidad.\n')
A('> [!info] Convenciones\n> Los términos van en español cuando el curso ya tiene un equivalente asentado, con el original inglés en *cursiva* entre paréntesis (p. ej., «parada temprana (*early stopping*)»); los que no tienen equivalente se escriben en *cursiva* (*dropout*, *token*, *embedding*). Los nombres de bibliotecas, funciones y formatos (PyTorch, `torch.export`, ONNX) van en redonda. Las definiciones proceden de los glosarios de los módulos interactivos, que son la fuente de verdad.\n')
cur=None
for t,d,c in items:
    L=letra(t)
    if L!=cur: A(f'\n## {L}\n'); cur=L
    links=' · '.join(f'[[{NOTA[x][0]}|{NOTA[x][1]}]]' for x in dict.fromkeys(c))
    tt=t if not re.match(r'^(torch\.|tf\.|pin_memory|num_workers|state_dict|weights_only|DataLoader)',t) else re.sub(r'^([\w.]+)',r'`\1`',t)
    A(f'- **{tt}** — {d}' + (f' → {links}' if links else ''))
A('\n---\n## 🔗 Relacionado\n\n- [[Welcome|Mapa del Segundo Cerebro]]\n- [[generalidades/syllabus-curso|Syllabus del Curso]]\n- [[recursos/bibliografia|Bibliografía]]\n- [[recursos/webgrafia|Webgrafía]]')
open(sys.argv[1],'w').write('\n'.join(out)+'\n')
print(len(items),'términos');print('omitidos de las rutas por estar ya en el núcleo:',len(OMITIDOS))
usadas={t for t,d,c in items}
for k in FORZAR:
    if k not in usadas: print('FORZAR SIN USO',k)
for t,d,c in items:
    if not c: print('SIN CAPÍTULO',t)
