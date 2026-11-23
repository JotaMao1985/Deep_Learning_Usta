import os as _os
_AQUI=_os.path.dirname(_os.path.abspath(__file__))
_HERR=_os.path.dirname(_AQUI)
_RAIZ=_os.path.dirname(_os.path.dirname(_HERR))+'/'
import re,json,unicodedata
H=_RAIZ+'Material html/'
FILES={1:'01_Modulo_1_Fundamentos_Deep_Learning.html',2:'02_Modulo_2_Arquitecturas_Deep_Learning.html',3:'03_Modulo_3_Implementacion_Deep_Learning.html'}
CAPS={1:{'Cap1':'1.1','Cap2':'1.2','Cap3':'1.3','Cap4':'1.4','Cap5':'1.5'},2:{'Cap21':'2.1','Cap22':'2.2','Cap23':'2.3'},3:{'Cap31':'3.1','Cap32':'3.2','Cap33':'3.3'}}
def fold(s): return unicodedata.normalize('NFD',s).encode('ascii','ignore').decode().lower()
SEC={}
for m,f in FILES.items():
    L=open(H+f).read().split('\n'); marks=[(i,re.match(r'\s*const (\w+)Section = ',l).group(1)) for i,l in enumerate(L) if re.match(r'\s*const (\w+)Section = ',l)]
    for (i,n),(j,_) in zip(marks,marks[1:]+[(len(L),None)]):
        if n in CAPS[m]: SEC[CAPS[m][n]]=fold(re.sub(r'<[^>]+>|\*','',' '.join(L[i:j])))
def claves(t):
    t=t.replace('*','')
    ks=[re.sub(r'\s*\(.*?\)','',t).strip()]+re.findall(r'\(([^)]+)\)',t)
    out=[]
    for k in ks:
        for p in re.split(r'\s*[,/]\s*|\s+y\s+|\s+o\s+',k):
            p=p.strip()
            if len(p)>=3 and not p.startswith('p. ej'): out.append(fold(p))
    return out
def capitulo(t,m=None):
    ks=claves(t); best=None
    for c,txt in SEC.items():
        if m and not c.startswith(str(m)): continue
        n=sum(len(re.findall(r'(?<![a-z])'+re.escape(k)+r'(?![a-z])',txt)) for k in ks)
        if n and (best is None or n>best[1]): best=(c,n)
    return best
