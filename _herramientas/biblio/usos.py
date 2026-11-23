import os as _os
_AQUI=_os.path.dirname(_os.path.abspath(__file__))
_HERR=_os.path.dirname(_AQUI)
_RAIZ=_os.path.dirname(_os.path.dirname(_HERR))+'/'
# Devuelve {modulo: [(seccion, titulo, [claves])]} y claves de 0x1_ ; REFS por módulo
import re,json,subprocess,sys,html
sys.path.insert(0,_HERR)
R=_RAIZ
H=R+'Material html/'
FILES={1:'01_Modulo_1_Fundamentos_Deep_Learning.html',2:'02_Modulo_2_Arquitecturas_Deep_Learning.html',3:'03_Modulo_3_Implementacion_Deep_Learning.html'}
CONS={1:'011_material-consulta-modulo-1.html',2:'021_material-consulta-modulo-2.html',3:'031_material-consulta-modulo-3.html'}
def refs_obj(src):
    i=src.find('const REFS = {'); j=src.find('\n        };',i)
    js=src[i+len('const REFS = '):j+len('\n        }')]
    out=subprocess.run(['node','-e','const o=('+js+');process.stdout.write(JSON.stringify(o))'],capture_output=True,text=True)
    return json.loads(out.stdout)
def usos():
    res={}
    for m,f in FILES.items():
        src=open(H+f).read(); L=src.split('\n'); secs=[]
        for i,l in enumerate(L):
            if '<Referencias' in l:
                j=i
                while not re.match(r'\s*const [A-Z]\w*Section = ',L[j]): j-=1
                sec=re.match(r'\s*const (\w+)Section',L[j]).group(1)
                k=i; blk=''
                while True:
                    blk+=L[k]
                    if '/>' in L[k]: break
                    k+=1
                tit=re.search(r'titulo="([^"]+)"',blk)
                secs.append((sec, tit.group(1) if tit else None, re.findall(r"'([\w@.\-]+)'",blk.split('claves=')[1])))
        res[m]={'secs':secs,'refs':refs_obj(src)}
    return res
if __name__=='__main__':
    u=usos()
    for m in u: 
        print(m,len(u[m]['refs']),[(s,t,len(c)) for s,t,c in u[m]['secs']])
        allk=set(k for _,_,c in u[m]['secs'] for k in c); print('  claves en listas',len(allk),'REFS sin lista',set(u[m]['refs'])-allk)
