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
FORZAR={'F1':'1.5','L2 (Ridge)':'1.5','Curva de aprendizaje':'1.5','Estado de la celda':'2.2','DCGAN':'2.3','Convolución separable en profundidad':'2.1',
 'Cuantización':'3.3','Computación en el borde (*edge computing*)':'3.3','CUDA OOM':'3.2','Paso hacia adelante (*forward pass*)':'1.2',
 'Extracción de características (*feature extraction*)':'2.1','Juego minimax (función de valor)':'2.3','Autograd':'1.4','Aprendizaje por transferencia (*transfer learning*)':'2.1',
 'Adam':'1.3','AUC (área bajo la curva ROC)':'1.5','API REST':'3.3','Atención':'2.2','Consulta, clave y valor (Q, K, V)':'2.3','Cuello de botella':'2.3',
 'DataLoader (PyTorch)':'3.3','tf.data (TensorFlow)':'3.3','num_workers':'3.3','Mixup / CutMix':'3.3','DDP (DistributedDataParallel)':['3.1','3.2'],'FSDP':['3.1','3.2'],
 'Precisión mixta automática (AMP, *automatic mixed precision*)':['3.1','3.2'],'Escalado de pérdida':['3.1','3.2'],'SIMT':'3.2','TorchScript':'3.3','*Embedding*':'2.3',
 'Estado oculto':'2.2','*Dropout*':'1.5','Época (*epoch*)':'1.3','ReLU':'1.2','Sigmoide':'1.2','Grafo computacional':'1.4','Gamma (γ) y beta (β)':'1.5',
 'Procesos directo e inverso (*forward* / *reverse*)':'2.3','LiteRT':'3.3','CUDA':'3.2','Precarga (*prefetch*)':'3.3','VRAM':'3.2'}
def head(t): return fold(re.sub(r'\s*\(.*\)','',t.replace('*','')).strip())
def mathobs(d): return re.sub(r'\\\((.+?)\\\)',r'$\1$',d)
E={}   # head → [termino, definicion, [caps]]
def add(t,d,m,caps=None):
    h=head(t)
    if h in E: return False
    f=FORZAR.get(t); c=caps or (f if isinstance(f,list) else [f or (capitulo(t,m) or (None,))[0]])
    E[h]=[t,mathobs(d),[x for x in c if x]]; return True
# 1) Fusiones (términos definidos en dos módulos)
MERGE=[('Autograd','Motor de diferenciación automática de PyTorch: registra las operaciones sobre tensores con requires_grad=True y, al llamar a .backward(), aplica la regla de la cadena en orden inverso. En el Módulo 1 se presenta como el «secretario invisible» que anota cada operación.',['1.4','3.1']),
 ('Desvanecimiento del gradiente','El gradiente se vuelve diminuto al retropropagarse por muchas capas (p. ej., con sigmoide, cuya derivada no supera 0,25) y las primeras capas apenas aprenden; ReLU lo mitiga. En las RNN simples aparece en el tiempo: multiplicar muchos jacobianos acotados diluye la señal de error en dependencias largas, el problema que resuelven la LSTM y la GRU. Su gemelo opuesto es la explosión del gradiente, que se controla con el recorte de gradiente.',['1.4','2.2']),
 ('Cuantización','Reducir la precisión de los pesos (p. ej., de FP32 a INT8): el modelo queda unas 4 veces más pequeño y, en hardware con aritmética entera de 8 bits, más rápido, con cierta pérdida de exactitud; clave para el despliegue en el borde.',['2.1','3.3']),
 ('Computación en el borde (*edge computing*)','Ejecutar el modelo en el propio dispositivo (teléfono, dron, cámara trampa, sensor) en lugar de enviar los datos a un servidor o a la nube: funciona sin conexión, reduce la latencia y no saca los datos del dispositivo. Requiere modelos compactos o cuantizados.',['2.1','3.3']),
 ('Aprendizaje por transferencia (*transfer learning*)','Reutilizar un modelo preentrenado en un conjunto de datos masivo (ImageNet) —p. ej., ResNet-18 o MobileNetV3— para una tarea nueva con menos datos y cómputo; clave en entornos con recursos limitados. El Módulo 3 lo llama también «transferencia de aprendizaje».',['2.1','3.3'])]
for t,d,c in MERGE: add(t,d,None,c)
E[head('Transferencia de aprendizaje')]=['Transferencia de aprendizaje','Véase **aprendizaje por transferencia**.',['3.3']]
# 2) Núcleo (fuente de verdad)
for m in ('M1','M2','M3'):
    for t,d in g[m]: add(t,d,int(m[1]))
# 3) Rutas: solo términos ausentes del núcleo (y que no sean variantes de nombre)
ALIAS={'Relleno (*padding*)','Paso (*stride*)','ViT (Vision Transformer)','Difusión (modelos de)','*Query*, *Key*, *Value*','Precisión mixta (AMP)','Validación cruzada'}
for m in ('R1','R2','R3'):
    for t,d in g[m]:
        if t not in ALIAS: add(t,d,int(m[1]))
# 4) Términos de la nota anterior que no estaban en ningún HTML (con la terminología de la Fase 4a)
add('MLP (perceptrón multicapa)','Red de propagación hacia adelante formada por capas densas totalmente conectadas; arquitectura fundacional del aprendizaje profundo.',1,['1.2'])
add('*Framework*','Biblioteca de software que organiza, calcula y ejecuta el cómputo de las redes neuronales (TensorFlow, PyTorch, Keras).',3,['3.1'])
add('Flujo de datos (*pipeline*)','Secuencia de operaciones que carga, transforma y entrega los datos a la GPU sin cuellos de botella (DataLoader, tf.data).',3,['3.3'])
# salida
def letra(t): return fold(t.replace('*','').lstrip('¿«('))[0].upper()
def orden(t): return fold(t.replace('*',''))
items=sorted(E.values(),key=lambda x:orden(x[0]))
out=[];A=out.append
A('---\ntags:\n  - recurso\n  - referencia\n  - glosario\nfecha_creacion: 2026-06-01\nfecha_actualizacion: 2026-10-12\n---\n')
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
print(len(items),'términos'); 
for t,d,c in items:
    if not c: print('SIN CAPÍTULO',t)
