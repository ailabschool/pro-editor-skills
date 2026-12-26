"""Video largo en el registro del pupitre, de un guion.json a un MP4 con sonido, en una sola orden.
  python3 largo.py guion.json --out out_largo            # arma, revisa, renderiza en paralelo, une, sonoriza y mide el estilo
  python3 largo.py guion.json --out out_largo --hoja     # solo la hoja de revision (rapido)
guion.json: {"textos": {...}, "afectados": {"A":42,"B":42}, "escenas": [ {...}, ... ]}
Cada escena es un bloque de pelicula.py; lo que falte se completa aqui:
  toma     si no viene, se reparte sola entre las tomas con pantalla sin repetir la anterior (pantallas genericas nunca en una toma que corte el pie)
  cuadros  si no viene, sale de cuanto tarda en entrar todo mas el tiempo de lectura (15 caracteres por segundo), o de "segundos"
  "pantalla_completa": true en el guion pone a cuadro completo (toma "plano") toda escena que sea solo pantalla; tambien se puede pedir escena por escena
  zoom     si no viene, acercamiento de 1 % por segundo con tope de 3 % por toma (R49)
Solo se vuelven a renderizar las escenas que cambiaron (firma por segmento)."""
import sys,os,json,subprocess,argparse,itertools,numpy as np,cv2
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import tubo
AQ=os.path.dirname(os.path.abspath(__file__)); FPS=24
FIJA=dict(video='t6',aula='t7',examen='t2',palanca='t3',banco='t4',ficha='t5',esquema='t6',abierto='t8')
GIRA=dict(pantalla=('t6','t8'),incursion=('t2','t8','t6'),choque=('t2','t6','t8'))
NEGRO=(56,93); P99=220                                   # del perfil: negro 56-90 % en primer plano, nada toca el blanco
def lee(b):
    """cuadros que tarda en entrar todo y caracteres que hay que leer"""
    L=b.get('lineas',[]); r=int(b.get('ritmo',10)); c=b.get('clase','texto'); t=b['tipo']
    if t=='pantalla': n=tubo.pasos(c,b); return 6+r*(n-1),sum(map(len,L))+len(str(b.get('valor','')))+len(b.get('nota',''))+len(json.dumps(b.get('datos',{}),ensure_ascii=False))//3
    if t=='choque': return {'u':7*r,'c':5*r,'x':7*r+16,'r':b.get('pie',24)+30}[b['fase']],20
    if t=='incursion': return {'arma':60,'avanza':12+int(b.get('paso',8))*max(1,b.get('a',0)-b.get('de',0)),'queda':b.get('pie',36)+30}[b.get('fase','avanza')],20
    return None,0
def arma(g):
    B=[]; ant=None; rot={k:itertools.cycle(v) for k,v in GIRA.items()}
    for e in g['escenas']:
        b=dict(e); t=b['tipo']
        if 'toma' not in b and g.get('pantalla_completa') and t in('pantalla','choque','incursion','examen','ficha','esquema','abierto','video'): b['toma']='plano'
        if 'toma' not in b:
            b['toma']=FIJA.get(t) or next(rot[t])
            if b['toma']==ant and t in rot: b['toma']=next(rot[t])
            if t=='choque' and b['fase']=='r' and b['toma']=='t2': b['toma']=next(rot[t])       # t2 corta el pie
        if 'cuadros' not in b:
            if 'segundos' in b: b['cuadros']=int(round(b.pop('segundos')*FPS/2))*2
            else:
                fin,ch=lee(b)
                if fin is None: raise SystemExit(f"escena {len(B)} ({t}): le falta 'cuadros' o 'segundos'")
                b['cuadros']=int(np.ceil((fin+max(10,ch*FPS/15))/2))*2
        b.pop('segundos',None)
        if 'zoom' not in b: b['zoom']=[1,round(1+min(.03,.01*b['cuadros']/FPS),4)]
        ant=b['toma']; B.append(b)
    return dict(textos=g.get('textos',{}),afectados=g.get('afectados',{'A':42,'B':42}),bloques=B,**{k:g[k] for k in('media_luz','semilla','ficha_numero') if k in g})
def estilo(out,d):
    """mide un cuadro a mitad de cada escena contra el perfil y dice cuales se salen"""
    v=cv2.VideoCapture(os.path.join(out,'mudo.mp4')); t0=0; mal=0; print('ESTILO  escena  toma  negro%  p99')
    for i,b in enumerate(d['bloques']):
        v.set(cv2.CAP_PROP_POS_FRAMES,t0+b['cuadros']//2); ok,x=v.read(); t0+=b['cuadros']
        if not ok: continue
        y=cv2.cvtColor(x,cv2.COLOR_BGR2GRAY); n=100*(y<40).mean(); p=np.percentile(y,99); lo=41 if b['toma']=='t7' else NEGRO[0]
        m='' if lo<=n<=NEGRO[1] and p<=P99 else '   <-- FUERA DEL PERFIL'; mal+=bool(m); print(f"  {i:3d} {b['tipo']:9s} {b['toma']}  {n:5.1f}  {p:5.0f}{m}")
    print('estilo:', 'todo dentro del perfil' if not mal else f'{mal} escenas por revisar')
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter); a.add_argument('guion'); a.add_argument('--out',default='out_largo'); a.add_argument('--hoja',action='store_true'); a.add_argument('--procesos',type=int,default=min(2,os.cpu_count() or 1)); a.add_argument('--placas'); a.add_argument('--vol',nargs='*',default=['cama=-12','tecla=+2','rele=+3']); a=a.parse_args()
    out=os.path.abspath(a.out); os.makedirs(out,exist_ok=True); d=arma(json.load(open(a.guion,encoding='utf-8'))); dj=os.path.join(out,'dilema.json'); json.dump(d,open(dj,'w',encoding='utf-8'),ensure_ascii=False,indent=1)
    P=[sys.executable,os.path.join(AQ,'pelicula.py'),'--dilema',dj,'--out',out]+(['--placas',a.placas] if a.placas else []); run=lambda *x:subprocess.run(P[:2]+list(x)+P[2:],check=True)
    N=len(d['bloques']); print(f"{N} escenas, {sum(b['cuadros'] for b in d['bloques'])/FPS:.1f} s"); run('revisa')
    if a.hoja: run('hoja'); sys.exit()
    k=max(1,a.procesos); Q=[subprocess.Popen(P[:2]+['render']+[str(i) for i in range(j,N,k)]+P[2:]) for j in range(min(k,N))]
    if any(q.wait() for q in Q): raise SystemExit('fallo el render de alguna escena')
    run('une'); w=os.path.join(out,'s.wav'); subprocess.run([sys.executable,os.path.join(AQ,'sonido.py'),os.path.join(out,'eventos.json'),'-o',w,'--lufs','-14','--vol',*a.vol],check=True); run('mezcla',w); estilo(out,d); print(os.path.join(out,'pelicula.mp4'))
