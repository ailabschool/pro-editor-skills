"""Compositor del pupitre: suma placas en luz lineal y anima lo que dice dilema.json.

24 cuadros/s; todo cambio cae en cuadro par y dura >= 2 cuadros; corte seco. Los bloques de pantalla entran de golpe y se
sostienen de 8 a 12 cuadros; solo el pie RESPUESTA: se teclea, a 8 letras/s (2 y 4 cuadros por letra). Cursor fijo.

  python pelicula.py revisa                 valida dilema.json y dice que placas faltan
  python pelicula.py hoja                   out/hoja_film.jpg: un cuadro por cada fase de cada toma (barato)
  python pelicula.py eventos                out/eventos.json para sonido.py
  python pelicula.py render [i ...]         out/trabajo/seg_NN.mp4, uno por bloque; no repite los que siguen al dia
  python pelicula.py une [--parcial]        out/mudo.mp4, sin recodificar la imagen
  python pelicula.py mezcla sonido.wav      out/pelicula.mp4, imagen copiada tal cual
  python pelicula.py prueba t2              out/prueba_t2/: cuadros sueltos y un MP4 de esa toma
  python pelicula.py focos t2 [t8 ...]      rehace plates/<toma>.json sin Blender, a partir de tomas.py
Opciones: --dilema F  --placas DIR  --out DIR  --ancho 1920 (960 = borrador)  --forzar"""
import OpenEXR,numpy as np,cv2,json,sys,os,subprocess,argparse,hashlib,time,re,ast,threading,queue
from collections import OrderedDict
from functools import lru_cache
AQUI=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,AQUI)
import tubo; from acabado import acabado
FPS=24; W,H=1920,1080; PL=os.path.abspath('plates'); OUT=os.path.abspath('out')      # carpeta de trabajo: la actual
KC=np.array([.045,.30,1.],np.float32)          # BGR del tubo plano con el que se rindio _PS
POSES=(-27,-24,-9,0,9,24,27)                   # las que usa la palanca; 0 es la placa completa de la toma

# ------------------------------------------------------------------ placas
def exr(p):
    c=OpenEXR.File(p).channels(); a=next(c[k] for k in('RGB','RGBA') if k in c).pixels[:,:,:3].astype(np.float32); return np.ascontiguousarray(a[:,:,::-1])   # BGR
def cre(a,inter=cv2.INTER_CUBIC):
    if a.shape[1]==W: return a
    return cv2.resize(a,(W,H),interpolation=cv2.INTER_AREA if a.shape[1]>W else inter)
def ruta(n,k): return os.path.join(PL,f'{n}_{k}.exr')
def faltan(b):
    """archivos que le faltan a un bloque"""
    if b['toma']=='plano': return []
    n=b['toma']; f=[ruta(n,k) for k in('P0','PS','PA','PB','M','UV')]+[os.path.join(PL,n+'.json')]
    if b['tipo']=='palanca':
        f.append(os.path.join(PL,n+'_pal.json')); f+=[ruta(n,'pal%+03d_%s'%(a,k)) for a in sorted({a for a,_ in gesto(b)}-{0}) for k in('P0','PS','PA','PB','M')]
    return [x for x in f if not os.path.exists(x)]
def polinomio(x,y,z,g=6):
    """ajuste por minimos cuadrados; sirve para continuar las coordenadas mas alla del borde visible"""
    T=lambda x,y:np.stack([x**i*y**j for i in range(g+1) for j in range(g+1-i)],-1)
    c=np.linalg.lstsq(T(x,y),z,rcond=None)[0]; return lambda x,y:T(x,y)@c
_PL={}
_HZ={}
def haz():
    """cono de luz del proyector, de la lente a la tela (toma t9): se suma segun lo clara que este la imagen"""
    if W not in _HZ:
        m=cv2.resize(np.maximum(exr(ruta('t9','M')),0)[...,:3].max(2),(W,H)); ys,xs=np.where(m>.3*m.max()); x0,x1,y0,y1=xs.min(),xs.max(),ys.min(),ys.max()
        q=np.zeros((H,W),np.float32); cv2.fillConvexPoly(q,np.int32([(W*.5,H*.80),(x0,y1),(x0,y0),(x1,y0),(x1,y1)]),1.); q=cv2.GaussianBlur(q,(0,0),W/70)*(1-m/m.max())
        yy=np.linspace(0,1,H,dtype=np.float32)[:,None]; _HZ[W]=(q*(.25+.75*yy))[...,None]
    return _HZ[W]
def plano(im):
    """pantalla completa: el tubo llena el cuadro, con el vidrio bombeado (R28) y la orilla que se apaga. im: RGB lineal 768x1368. Devuelve BGR lineal WxH"""
    if W not in _PL:
        u,v=np.meshgrid(np.linspace(-1,1,W,dtype=np.float32),np.linspace(-1,1,H,dtype=np.float32)); r2=u*u*.6+v*v*.4; k=1+.030*(r2-.5)
        _PL[W]=(((u*k+1)*.5*1367).astype(np.float32),((v*k+1)*.5*767).astype(np.float32),np.clip((1.02-np.maximum(abs(u)**6,abs(v)**6))*14,0,1)[...,None])
    mx,my,bo=_PL[W]; return cv2.remap(np.ascontiguousarray(im[:,:,::-1]),mx,my,cv2.INTER_AREA if W<1368 else cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)*1.3*bo
class Toma:
    def __init__(s,n,pose=0):
        q=lambda k:np.maximum(exr(ruta(n,k)),0); P={k:q(k) for k in('P0','PS','PA','PB','M')}
        if pose:
            j=json.load(open(os.path.join(PL,n+'_pal.json'))); h,w=P['P0'].shape[:2]; x0,x1,y0,y1=j['borde']; pl=j.get('pluma',.015)
            X=np.linspace(0,1,w,dtype=np.float32); Y=1-np.linspace(0,1,h,dtype=np.float32); r=lambda t,a,b:np.clip(np.minimum((t-a)/pl if a>0 else 1,(b-t)/pl if b<1 else 1),0,1)
            m=(r(Y,y0,y1)[:,None]*r(X,x0,x1)[None])[...,None].astype(np.float32); m=m*m*(3-2*m)
            for k in P: P[k]=P[k]*(1-m)+q('pal%+03d_%s'%(pose,k))*m
        s._uv(exr(ruta(n,'UV')))
        M=cre(P['M'],cv2.INTER_LINEAR).mean(2)
        if not s.limpia:            # placas viejas: _M trae el rebote del vidrio sobre la visera; se quita para no contarlo dos veces
            M=np.clip((M-.25)/.73,0,1)*cv2.dilate(s.ok.astype(np.uint8),np.ones((9,9),np.uint8))
        s.M=np.clip(M,0,1)[...,None]; s.R=np.maximum(cre(P['PS'],cv2.INTER_LINEAR)-KC*s.M,0); s.P0,s.PA,s.PB=(np.maximum(cre(P[k]),0) for k in('P0','PA','PB'))
        # el rebote cerca del tubo sigue lo que hay escrito al lado; lejos, el promedio
        ok=s.ok.astype(np.uint8); a=max(8,np.sqrt(ok.sum())); d=cv2.resize(cv2.distanceTransform(1-ok,cv2.DIST_L2,3),(W//8,H//8),interpolation=cv2.INTER_AREA)
        s.cerca=np.exp(-d/(.22*a))[...,None].astype(np.float32); e=2.*s.paso/8; s.lx,s.ly=(np.clip(cv2.resize(m,(W//8,H//8),interpolation=cv2.INTER_AREA)*s.paso/16,0,l) for m,l in((s.mx,62),(s.my,47)))
        ys,xs=np.where(s.M[...,0]>0); s.caja=(slice(ys.min(),ys.max()+1),slice(xs.min(),xs.max()+1)) if len(ys) else None
        F=json.load(open(os.path.join(PL,n+'.json'))); s.w={L:s._pesos(np.array([(k,x*W,(1-y)*H) for l,k,x,y in F if l==L])) for L in 'AB'}
    def _uv(s,uv):
        """mapa pantalla -> textura del tubo. Nuevas: azul=1 marca y uv*.5+.25. Viejas: uv crudo con rebote alrededor."""
        h,w=uv.shape[:2]; u,v=uv[:,:,2],uv[:,:,1]; s.limpia=bool((uv[:,:,0]>.9).any())
        if s.limpia: ok=uv[:,:,0]>.9; u,v=(u-.25)*2,(v-.25)*2
        else:
            liso=lambda a:np.abs(a-cv2.medianBlur(a,5))<.004
            ok=((u+v)>.004)&liso(u)&liso(v); ok=cv2.morphologyEx(ok.astype(np.uint8),cv2.MORPH_OPEN,np.ones((7,7),np.uint8))
            for a in(u,v): ok&=(cv2.morphologyEx(a,cv2.MORPH_GRADIENT,np.ones((3,3),np.uint8))<.03).astype(np.uint8)
            _,lb,st,_=cv2.connectedComponentsWithStats(ok,connectivity=4); ok=lb==1+st[1:,4].argmax(); ok=cv2.erode((ok&(u>.004)&(v>.004)).astype(np.uint8),np.ones((7,7),np.uint8))>0      # la orilla, contaminada por el rebote, la pone el polinomio
        yy,xx=np.where(ok); 
        if len(yy)<200: raise SystemExit('la mascara UV no ve la pantalla')
        i=np.random.default_rng(0).choice(len(yy),min(len(yy),20000),replace=False); cx,cy,e=xx.mean(),yy.mean(),max(np.ptp(xx),np.ptp(yy))/2+1
        X,Y=((xx[i]-cx)/e).astype(np.float64),((yy[i]-cy)/e).astype(np.float64)
        # fuera de lo visible: polinomio, y a mas de un 30 % del ancho ya solo importa el rebote
        gx,gy=np.meshgrid(np.arange(0,w,8),np.arange(0,h,8)); t=np.clip(np.stack([(gx-cx)/e,(gy-cy)/e]),-1.25,1.25); o=[]
        for a,l in((u,1008),(v,768)):
            f=polinomio(X,Y,a[yy[i],xx[i]].astype(np.float64)); fuera=np.clip(f(t[0],t[1]),-.6,1.6).astype(np.float32); M=np.float32([[1/8,0,0],[0,1/8,0]])
            fuera=cv2.warpAffine(fuera,M,(w,h),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE); z=np.where(ok,a,fuera); o.append((z if l==1008 else 1-z)*l)
        g=np.hypot(cv2.Sobel(o[0],5,1,0,ksize=1),cv2.Sobel(o[0],5,0,1,ksize=1))/2; s.error=float(np.abs(polinomio(X,Y,u[yy[i],xx[i]].astype(np.float64))(X,Y)-u[yy[i],xx[i]]).max()*1008)
        s.paso=max(1.,float(np.median(g[ok]))*w/W)      # texeles por pixel final: si reduce, primero se promedia
        if s.paso<1.35: s.paso=1.
        o=[cre(a.astype(np.float32),cv2.INTER_LINEAR)/s.paso-.5 for a in o]; s.mx,s.my=o; s.ok=cv2.resize(ok.astype(np.uint8),(W,H),interpolation=cv2.INTER_NEAREST)>0
    def _pesos(s,p):
        """reparto de la placa del banco entre sus 42 focos: peso 1/d^6, y lejos del banco el promedio"""
        p=p[p[:,0].argsort()][:,1:]; D=np.hypot(*(p[:,None]-p[None]).transpose(2,0,1)); np.fill_diagonal(D,1e9); q=float(np.median(D.min(1))); m=2.5*q
        x0,x1=int(max(0,p[:,0].min()-m)),int(min(W,p[:,0].max()+m)); y0,y1=int(max(0,p[:,1].min()-m)),int(min(H,p[:,1].max()+m))
        if x1-x0<4 or y1-y0<4: return None
        e=int(np.clip(q/14,1,8)); w,h=(x1-x0+e-1)//e,(y1-y0+e-1)//e; X,Y=np.meshgrid(x0+(np.arange(w)+.5)*e,y0+(np.arange(h)+.5)*e)
        d=np.stack([(X-a)**2+(Y-b)**2 for a,b in p]).astype(np.float32)/q**2; g=1/(d+.004)**3; g/=g.sum(0); l=np.clip((np.sqrt(d.min(0))-.8)/1.5,0,1); l=l*l*(3-2*l)
        return (slice(y0,y1),slice(x0,x1)),e,(g*(1-l)+l/len(p)).reshape(len(p),-1).astype(np.float32),(h,w)
    def suma_banco(s,x,L,niv):
        niv=np.asarray(niv,np.float32)
        if niv.max()<=0: return
        P=s.PA if L=='A' else s.PB; med=float(niv.mean()); r=s.w[L]
        if r is None or np.ptp(niv)<1e-6: x+=P*med; return
        (sy,sx),e,g,(h,w)=r; m=(niv@g).reshape(h,w); m=cv2.resize(m,(w*e,h*e),interpolation=cv2.INTER_LINEAR)[:sy.stop-sy.start,:sx.stop-sx.start] if e>1 else m
        t=P*med; t[sy,sx]=P[sy,sx]*m[...,None]; x+=t
    def cuadro(s,im,A,B,f=1.3,luz=1.):
        """im: luz del tubo en RGB lineal, 768x1008. Devuelve el cuadro lineal en BGR."""
        im=im[:,:,::-1]; x=s.P0*luz if luz!=1 else s.P0.copy()
        if im.max()>0:
            t=cv2.resize(im,(64,48),interpolation=cv2.INTER_AREA); med=t.mean((0,1)); loc=cv2.remap(cv2.GaussianBlur(t,(0,0),5),s.lx,s.ly,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
            c=(loc*s.cerca+med*(1-s.cerca))/KC*f; x+=s.R*cv2.resize(c.astype(np.float32),(W,H),interpolation=cv2.INTER_LINEAR)
            if s.caja:
                if s.paso>1: im=cv2.resize(im,None,fx=1/s.paso,fy=1/s.paso,interpolation=cv2.INTER_AREA)
                x[s.caja]+=cv2.remap(np.ascontiguousarray(im),s.mx[s.caja],s.my[s.caja],cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)*(s.M[s.caja]*f)
        s.suma_banco(x,'A',A); s.suma_banco(x,'B',B); return x

# ------------------------------------------------------------------ pantalla y montaje: laminas de tubo.py con los textos de dilema.json
PIE='RESPUESTA:'; CAE=6      # CAE: cuadros entre el tope de la palanca y la caida del banco (0.25 s, igual que en sonido.py)
class Cine:
    def __init__(s,ruta_d):
        if not hasattr(tubo,'TEXTOS'): raise SystemExit('tubo.py es el viejo: falta tubo.TEXTOS y examen(paso=...)')
        s.d=d=json.load(open(ruta_d,encoding='utf-8')); s.nA,s.nB=(int(np.clip(d['afectados'][L],0,42)) for L in 'AB'); s.med=d.get('media_luz',.42); s.sem=d.get('semilla',3); s.num=max(1,min(d.get('ficha_numero',1),max(1,s.nA)))
        s.B=d['bloques']; s.avisos=[]; a=s.avisos.append; T=d['textos']; s.T=dict(tubo.TEXTOS,**T)
        for k in set(T)-set(tubo.TEXTOS): a(f'textos.{k}: tubo.py no conoce esa clave')
        for k in set(tubo.TEXTOS)-set(T)-set('sim incursion entra estaba uniA uniB tieA tieB desde'.split()): a(f'textos.{k}: falta, se usa el de muestra')
        for k,v in s.T.items():
            for t in(v if isinstance(v,(list,tuple)) else [v]):
                q=[c for c in str(t) if ord(c) not in tubo.G8]
                if q: a(f'«{t}» ({k}): la letra del tubo no trae {q}')
        for k in('enunciado','quienes'):
            if len(s.T[k])!=3: raise SystemExit(f'textos.{k} lleva 3 elementos; usa "" en los que sobren')
        for k,n in tubo.LIMITES.items():
            for t in(s.T[k] if isinstance(s.T[k],(list,tuple)) else [s.T[k]]):
                if len(t.replace('{n}','42'))>n or(k in('afA','afB') and len(''.join(tubo._parte(t,11)))<len(t)-1): a(f'«{t}» ({k}): {len(t)} caracteres y caben {n}'+(' en dos renglones de 11' if n==22 else ''))
        for k in('titulo','lugar'):
            if len(s.T['caso'])+len(s.T[k])>37: a(f'caso + {k}: {len(s.T["caso"])+len(s.T[k])} caracteres y caben 37')
        for i,b in enumerate(s.B):
            if b['tipo'] not in s.TIPOS: raise SystemExit(f"bloque {i}: tipo desconocido {b['tipo']}")
            if b['cuadros']%2: b['cuadros']+=1; a(f"bloque {i}: cuadros impares, se sube a {b['cuadros']}")
            z=b.setdefault('zoom',[1,1]); z=abs(z[1]/z[0]-1)
            if z>min(.03,.01*b['cuadros']/FPS)+1e-4: a(f'bloque {i}: la deriva es {z:.1%}; tope 1 %/s y 3 % por toma')
        s.t0=np.cumsum([0]+[b['cuadros'] for b in s.B]).tolist()
        for i,b in enumerate(s.B): s._prepara(i,b)
    _v={}
    def lee_video(s,p,i):
        """cuadro i del archivo p, en gris 0-1"""
        if p not in s._v: s._v[p]=cv2.VideoCapture(p)
        v=s._v[p]
        if int(v.get(cv2.CAP_PROP_POS_FRAMES))!=i: v.set(cv2.CAP_PROP_POS_FRAMES,i)
        ok,x=v.read()
        return cv2.cvtColor(x,cv2.COLOR_BGR2GRAY).astype(np.float32)/255 if ok else np.zeros((180,320),np.float32)
    def dib(s,k):
        """k -> funcion que dibuja la pantalla (devuelve un Tubo)"""
        if k[0]=='pantalla': return lambda:tubo.pantalla(clase=k[1],p=k[2],cab=k[3],lineas=k[4],marca=k[5],valor=k[6],nota=k[7],datos=json.loads(k[8]))
        if k[0]=='choque': return lambda:tubo.choque(fase=k[1],p=k[2],tec=k[3],T=s.T)
        if k[0]=='incursion': return lambda:tubo.incursion(paso=k[1],k=k[2],est=k[3],tec=k[4],front=k[5],T=s.T)
        if k[0]=='examen': return lambda:tubo.examen(paso=k[1],tec=k[2],sel=k[3],cur=k[4],nA=s.nA,nB=s.nB,T=s.T)
        if k[0]=='ficha': return lambda:tubo.ficha(lado=k[1],k=k[2],paso=k[3],T=s.T)
        return lambda:tubo.esquema(k[1],T=s.T)
    @lru_cache(48)
    def tubo(s,k,plano=False):
        """luz del tubo para la clave k (None = apagado). plano=True: pantalla completa, 768x1368"""
        if k is None: return np.zeros((768,1368 if plano else 1008,3),np.float32)
        if k[0]=='video': return tubo.video(s.lee_video(k[1],k[2]),ancho=plano,trama=k[3],marco=k[3])      # en la tela del proyector (sin trama) la imagen va sin marco
        tubo.ROJO=k[0]=='pantalla' and k[1]=='alerta'
        try: t=tubo.ancho(s.dib(k)) if plano else s.dib(k)().luz()
        finally: tubo.ROJO=False
        return calienta(t,k[5]) if k[0]=='examen' and len(k)>5 else t
    # ---- bancos: los primeros n focos en orden de lectura son los afectados; se prenden en orden salteado
    def banco(s,L,nivel): e=np.zeros(42,np.float32); e[:s.nA if L=='A' else s.nB]=nivel; return e
    def van(s,b,f): return int(np.ceil(b['_n']*np.clip((f-b['_ini'])//2/b['_j'],0,1)-1e-9))      # focos ya prendidos en el cuadro f
    def cascada(s,L,c):
        """a media luz y los c primeros del orden salteado, a toda luz"""
        n=s.nA if L=='A' else s.nB; e=s.banco(L,s.med); e[np.random.default_rng(s.sem+(L=='B')).permutation(n)[:max(0,c)]]=1.; return e
    # ---- cada tipo de bloque: f -> (tubo, A, B, pose, fase). f siempre par
    def _prepara(s,i,b):
        N=b['cuadros']; tipo=b['tipo']; aviso=lambda n:s.avisos.append(f'bloque {i} ({tipo}): {N} cuadros no alcanzan, hacen falta {n}') if N<n else 0
        if tipo in('examen','ficha'):
            # cuadro en que entra cada paso; sostenido parejo de 8 a 12 y lo que sobre, en el marco vacio
            p,cola=(7,3*len(PIE)-4+12) if tipo=='examen' else (3,12); q=int(np.clip((N-cola)//p//2*2,8,12)); b['_e']=[N-cola-q*(p-1-j) for j in range(p)]; aviso(cola+8*p)
        if tipo in('banco','esquema'):
            n=s.nA if b.get('lado','A')=='A' else s.nB; ini,fin=(6,32) if tipo=='banco' else (12,12); b['_j']=max(1,(N-ini-fin)//2); b['_ini']=ini; b['_n']=n; aviso(ini+fin+8)
        if tipo=='palanca': b['_tope']=tope(b); aviso(b['_tope']+CAE+4)
    def aula(s,b,f):
        k=(f-int(b.get('enciende',22)))//2; e=s.med if k>5 else 0
        return (None if k<=0 else ('examen',0,None,None,False,min(k,10))),s.banco('A',e),s.banco('B',e),0,('apagado' if k<=0 else 'enciende' if k<10 else 'encendido')
    def examen(s,b,f):
        paso=sum(f>=x for x in b['_e']); tec=None; cur=True
        if paso>=7:
            g=f-b['_e'][6]; n=g//6*2+(2 if g%6>=2 else 1)          # 2 cuadros una letra, 4 la siguiente: 8 por segundo
            if n<len(PIE): tec=n
            else: cur=True                                   # R51: en la referencia el cursor no parpadea
        return ('examen',paso,tec,None,cur),s.banco('A',s.med),s.banco('B',s.med),0,f'paso {paso}' if paso<7 else 'pie' if tec else 'completo'
    def palanca(s,b,f):
        t=0; G=gesto(b)
        for ang,q in G:
            t+=q
            if f<t: break
        # en pantalla: se marca al tocar el tope. Bancos: cambian CAE cuadros despues, cuando suena la caida del relevador
        de,a=(x if x in('A','B') else None for x in(b['de'],b['a'])); T=b['_tope']; sel=de if f<G[0][1] else a if f>=T else None; llego=f>=T+CAE; L_=a if llego else de
        e=lambda L:s.med if L_ is None else 0 if L!=L_ else s.med if llego else 1.
        return ('examen',7,None,sel,True),s.banco('A',e('A')),s.banco('B',e('B')),ang,f'pose {ang:+d}'+(' banco cae' if llego else '')
    def banco_(s,b,f):
        L=b.get('lado','A'); c=s.van(b,f); e=s.cascada(L,c); fin=b['_ini']+2*b['_j']; q=f-fin-8; fase='media luz' if c<=0 else 'cascada' if c<b['_n'] else 'lleno'
        if L=='A' and s.nA and (0<=q<4 or 8<=q<12): e[s.num-1]=0; fase='foco de la ficha'         # parpadea el foco cuya ficha se abre despues
        o=np.zeros(42); return ('examen',7,None,L,True),*((e,o) if L=='A' else (o,e)),0,fase
    def ficha(s,b,f):
        L=b.get('lado','A'); paso=sum(f>=x for x in b['_e']); o=np.zeros(42); e=s.banco(L,1.)
        return ('ficha',L,s.num-1,paso),*((e,o) if L=='A' else (o,e)),0,f'paso {paso}'
    def esquema(s,b,f):
        L=b.get('lado','B'); c=s.van(b,f); e=s.cascada(L,c); o=np.zeros(42)
        return ('esquema',L if f>=6 else None),*((e,o) if L=='A' else (o,e)),0,('sin marcar' if f<6 else 'marcado' if c<=0 else 'cascada' if c<b['_n'] else 'lleno')
    def abierto(s,b,f): c=True; return ('examen',7,None,None,c),s.banco('A',s.med),s.banco('B',s.med),0,('cursor si' if c else 'cursor no')
    def incursion(s,b,f):
        """fase arma: la pantalla se arma por pasos · avanza: de 'de' a 'a' columnas, una cada 'paso' cuadros · queda: se detiene, ESTADO, y el pie espera"""
        fa=b.get('fase','avanza'); a=int(b.get('a',0)); A=s.banco('A',1.); B=s.banco('B',s.med)
        if fa=='arma':
            p=int(np.clip(f//12,0,4)); k=0; t=('incursion',p,0,False,None,True); A=s.banco('A',1. if p>=2 else s.med); q=f'arma {p}'
        elif fa=='avanza':
            de=int(b.get('de',0)); g=f-12; k=int(np.clip(de+max(0,g)//int(b.get('paso',8))+(g>=0),de,a)); par=not(0<=g<12 and de==0 and g//2%2)      # R47: la frontera parpadea 2 y 2 al cruzarse
            t=('incursion',4,k,False,None,bool(par)); q=f'alcanza {k}'
        else:
            k=a; g=f-int(b.get('pie',36)); tec=None if g<0 else min(len(PIE),g//6*2+(2 if g%6>=2 else 1)); est=f>=12
            t=('incursion',4,k,est,tec,True); q='se detiene' if not est else 'estado' if tec is None else 'pie' if tec<len(PIE) else 'espera'
        B[tubo.alcance(k)[:42]&(np.arange(42)<s.nB)]=1.; return t,A,B,0,q
    def choque(s,b,f):
        fa=b['fase']; r=int(b.get('ritmo',10)); tec=None; e=1.
        if fa in('u','c'): p=min(f//r,6 if fa=='u' else 4)
        elif fa=='x':
            n=f//r; p=n if n<=6 else 7+min((f-7*r)//4,3)
            e=(s.med if p%2 else 1.) if 4<=p<=6 else 1. if p<4 else 0.
        else: p=0; g=f-int(b.get('pie',24)); tec=None if g<0 else min(len(PIE),g//6*2+(2 if g%6>=2 else 1)); e=s.med
        return ('choque',fa,p,tec),s.banco('A',e),s.banco('B',e),0,f'{fa}{p}'+('' if tec is None else ' pie' if tec<len(PIE) else ' espera')
    def pantalla(s,b,f):
        """pantalla generica: los elementos entran uno por uno cada 'ritmo' cuadros desde el cuadro 6; 'focos': [a, b] prende a toda luz ese numero en cada banco"""
        c=b.get('clase','texto'); L=tuple(b.get('lineas',())); n=tubo.pasos(c,b)
        p=int(np.clip((f-6)//int(b.get('ritmo',10))+1,0,n)) if f>=6 else 0; fo=b.get('focos'); A=s.banco('A',s.med); B=s.banco('B',s.med)
        if fo and p>=n: A[:min(int(fo[0]),s.nA)]=1.; B[:min(int(fo[1]),s.nB)]=1.
        mar=b.get('marca')
        if c=='alerta':
            mar=int(f>=6 and ((f-6)//int(b.get('pulso',12)))%2==0)
            if mar: A=s.banco('A',1.); B=s.banco('B',1.)
        return ('pantalla',c,p,tuple(b.get('cab',('',''))),L,mar,str(b.get('valor','')),b.get('nota',''),json.dumps(b.get('datos',{}),sort_keys=True,ensure_ascii=False)),A,B,0,f'{c} {p}'
    def video(s,b,f):
        """un clip propio visto en el tubo (o en la tela de la sala de proyeccion, toma t9). 12 imagenes por segundo, como todo lo demas"""
        p=os.path.abspath(b['archivo'])
        if p not in s._v: s._v[p]=cv2.VideoCapture(p)
        r=s._v[p].get(cv2.CAP_PROP_FPS) or 24; i=int((b.get('inicio',0)+f/FPS)*r) if f>=int(b.get('espera',6)) else -1
        return (None if i<0 else ('video',p,i,bool(b.get('trama',b['toma']!='t9')))),s.banco('A',s.med),s.banco('B',s.med),0,('apagado' if i<0 else 'video')
    TIPOS=dict(video=video,pantalla=pantalla,choque=choque,incursion=incursion,aula=aula,examen=examen,palanca=palanca,banco=banco_,ficha=ficha,esquema=esquema,abierto=abierto)
    def estado(s,i,f): return s.TIPOS[s.B[i]['tipo']](s,s.B[i],int(f)//2*2)
    # ---- imagen
    _t=OrderedDict(); _x=OrderedDict()
    def toma(s,n,pose):
        k=(n,pose)
        if k not in s._t:
            while len(s._t)>=1: s._t.popitem(False)
            s._t[k]=Toma(n,pose)
        return s._t[k]
    def lineal(s,i,f):
        """cuadro lineal sin deriva; los estados repetidos salen de memoria"""
        t,A,B,pose,_=s.estado(i,f); b=s.B[i]; k=(b['toma'],pose,t,tuple(A),tuple(B),W)
        if k not in s._x:
            while len(s._x)>=8: s._x.popitem(False)
            s._x[k]=plano(s.tubo(t,True)) if b['toma']=='plano' else s.toma(b['toma'],pose).cuadro(s.tubo(t),A,B)
            if t and t[0]=='pantalla' and t[1]=='alerta' and t[5] and b['toma']!='plano': s._x[k]=s._x[k]*np.float32([.42,.55,1.30])      # la sala se tiñe de rojo con cada pulso
            if b['toma']=='t9': s._x[k]=s._x[k]+haz()*(s.tubo(t).mean((0,1))[::-1]*.9)
        s._x.move_to_end(k); return s._x[k]
    def pinta(s,i,f):
        b=s.B[i]; g=s.t0[i]+f; x=s.lineal(i,f); z=b['zoom'][0]+(b['zoom'][1]-b['zoom'][0])*f/b['cuadros']; r=np.random.default_rng(g); e=W/1920
        # deriva, y salto de compuerta de un tercio de pixel, en una sola interpolacion
        x=cv2.warpAffine(x,np.float32([[z,0,W/2*(1-z)+r.normal(0,.25)*e],[0,z,H/2*(1-z)+r.normal(0,.35)*e]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
        x=np.maximum(x,0)*(1+.010*float(np.random.default_rng(10**6+g//2).standard_normal())); return acabado(x,seed=g,grano=.75)
    # ---- sonido: los eventos salen de comparar cada dibujo con el anterior, asi no se despegan de la imagen
    def eventos(s,cuales=None):
        E=[{'t':0.,'tipo':'cama'}]; g=0; cuales=range(len(s.B)) if cuales is None else cuales
        for o,i in enumerate(cuales):
            b=s.B[i]; T=lambda f:round((g+f)/FPS,4); p=None
            if o: E.append({'t':T(0),'tipo':'corte'})
            G=gesto(b) if b['tipo']=='palanca' else None
            for f in range(0,b['cuadros'],2):
                q=s.estado(i,f)
                if p:
                    if p[0] is None and q[0] is not None: E.append({'t':T(f),'tipo':'encendido'})
                    # una tecla por letra del pie y una por bloque que aparece
                    elif q[0] and p[0] and q[0][0] in('examen','ficha','incursion','choque','pantalla') and p[0][0]==q[0][0] and avance(q[0])>avance(p[0]): E.append({'t':T(f),'tipo':'tecla'})
                    if b['tipo'] in('banco','esquema','incursion'):      # solo los focos que encienden uno por uno
                        for L,j in(('A',1),('B',2)):
                            if (q[j]>p[j]).any(): E.append({'t':T(f),'tipo':'rele','lado':L})
                    if q[0] and q[0][0]=='pantalla' and q[0][1]=='alerta' and q[0][5] and not(p[0] and p[0][0]=='pantalla' and p[0][5]): E.append({'t':T(f),'tipo':'alarma'})
                    if b['tipo']=='choque' and p[1].max()>0 and q[1].max()==0: E.append({'t':T(f),'tipo':'palanca_tope','lado':'A'})
                    if G and p[3]!=q[3] and p[3]==G[0][0]: E.append({'t':T(f),'tipo':'palanca_mueve','hacia':b['a']})
                    if G and f==b['_tope']: E.append({'t':T(f),'tipo':'palanca_tope','lado':b['a']})
                p=q
            g+=b['cuadros']
        return {'fps':FPS,'dur':round(g/FPS,4),'eventos':sorted(E,key=lambda e:e['t'])}
def audita(c):
    """comprueba la regla: cambios en cuadro par, 2 cuadros o mas, y de 4 a 12 cuadros quietos al final de cada bloque"""
    ok=True
    for i,b in enumerate(c.B):
        q=[c.estado(i,f)[:4] for f in range(b['cuadros'])]; ig=lambda a,b_:a[0]==b_[0] and a[3]==b_[3] and np.array_equal(a[1],b_[1]) and np.array_equal(a[2],b_[2])
        k=[f for f in range(1,len(q)) if not ig(q[f-1],q[f])]; fin=b['cuadros']-(k[-1] if k else 0); bien=all(f%2==0 for f in k) and 4<=fin and (fin<=12 or b['tipo'] in('pantalla','choque','incursion','abierto')); ok&=bien
        print(f"  {i} {b['tipo']}: {len(k)} cambios, todos pares {all(f%2==0 for f in k)}, sostenido final {fin}{'' if bien else '   <-- REVISAR'}")
    return ok
def gesto(b):
    """(angulo, cuadros): la palanca se resiste, cede de golpe, pega en el tope y se asienta. A = negativo"""
    k=(b.get('de','centro'),b['a']); s=int(b.get('espera',12))//2*2
    if k in(('centro','A'),('centro','B')): d=-1 if k[1]=='A' else 1; return [(0,s),(9*d,4),(27*d,2),(24*d,9999)]
    if k in(('A','B'),('B','A')): d=1 if k[1]=='B' else -1; return [(-24*d,s),(-9*d,4),(9*d,2),(27*d,2),(24*d,9999)]
    if k[1]=='centro': d=-1 if k[0]=='A' else 1; return [(24*d,s),(9*d,2),(-9*d,2),(0,9999)]
    raise SystemExit(f'gesto de palanca desconocido: {k}')
def tope(b):
    """cuadro en que la palanca toca fondo"""
    t=0
    for a,q in gesto(b):
        if t and a=={'A':-27,'B':27,'centro':0}[b['a']]: return t
        t+=q
def avance(k):
    if k[0]=='video': return (0,0)
    if k[0]=='pantalla': return (k[2],0)      # el parpadeo de la alerta no cuenta como tecla
    if k[0]=='choque': return (k[2],-1 if k[3] is None else k[3])
    if k[0]=='incursion': return (k[1]+int(k[3]),99 if k[4] is None and not k[3] else -1 if k[4] is None else k[4])
    return (k[1],k[2] or 99) if k[0]=='examen' else (k[3],0)
def calienta(im,k):
    """encendido del tubo: raya que se abre y brillo que sube por escalones"""
    h,w=im.shape[:2]
    if k<4: a=max(2,int(h*[0,.012,.05,.4][k])); y=np.zeros_like(im); y[(h-a)//2:(h-a)//2+a]=cv2.resize(im,(w,a),interpolation=cv2.INTER_AREA)*[0,5,3,1.6][k]; return y
    return im*min(1,.45+.1*(k-4))

# ------------------------------------------------------------------ salida
def ffmpeg(p,crf=16): return subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-crf',str(crf),'-preset','fast','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv','-video_track_timescale','24000',p],stdin=subprocess.PIPE)
def firma(c,i):
    """cambia si cambia algo que se ve en el segmento"""
    b={k:v for k,v in c.B[i].items() if k[0]!='_'}; h=hashlib.sha1(json.dumps([b,c.t0[i],W,{k:v for k,v in c.d.items() if k!='bloques'}],sort_keys=True).encode())
    for p in[os.path.join(AQUI,x) for x in('tubo.py','acabado.py','pelicula.py')]: h.update(open(p,'rb').read())
    for p in sorted(os.listdir(PL)) if os.path.isdir(PL) else []:      # la toma plano no usa placas
        if re.match(re.escape(b['toma'])+r'[_.].*(exr|json)$',p): q=os.stat(os.path.join(PL,p)); h.update(f'{p}{q.st_size}{q.st_mtime_ns}'.encode())
    return h.hexdigest()
def rinde(c,i,p):
    N=c.B[i]['cuadros']; P=ffmpeg(p+'.tmp.mp4'); q=queue.Queue(4); malo=[]
    def manda():
        while (y:=q.get()) is not None:
            try: P.stdin.write(y)
            except Exception as e: malo.append(e)
    h=threading.Thread(target=manda); h.start(); t=time.time()
    try:
        for f in range(N): q.put(np.ascontiguousarray(c.pinta(i,f)))
    finally: q.put(None); h.join(); P.stdin.close(); P.wait()
    if malo or P.returncode: raise SystemExit(f'ffmpeg fallo en el bloque {i}')
    os.replace(p+'.tmp.mp4',p); return (time.time()-t)/N
def rotula(y,t,rojo=False):
    y=cv2.resize(y,(480,270),interpolation=cv2.INTER_AREA); cv2.rectangle(y,(0,252),(480,270),(0,0,0),-1); cv2.putText(y,t.encode('ascii','ignore').decode(),(5,265),0,.38,(90,90,255) if rojo else (170,210,240),1,cv2.LINE_AA); return y
def fases(c,i):
    """ultimo cuadro de cada fase, mas el primero de la toma y la mitad de las fases que corren"""
    o=[]; p=None
    for f in range(0,c.B[i]['cuadros'],2):
        q=c.estado(i,f)[4]
        if q!=p and not any(x[2]==q for x in o): o.append([f,f,q])
        elif o and o[-1][2]==q: o[-1][1]=f
        p=q
    r=[]
    for a,b,q in o:
        if q in('enciende','cascada','pie'): r.append(((a+b)//4*2,q))
        r.append((b,q)) if q not in('enciende','cascada','pie') else 0
    return r
def geometria(n):
    """rehace plates/<toma>.json: lee la ultima camara() de la toma en tomas.py y la geometria del mueble, sin Blender"""
    src=open(os.path.join(AQUI,'tomas.py'),encoding='utf-8').read(); fn=next(x for x in ast.parse(src).body if isinstance(x,ast.FunctionDef) and x.name==n)
    c=[x for x in ast.walk(fn) if isinstance(x,ast.Call) and getattr(x.func,'id','')=='camara'][-1]; a=[ast.literal_eval(x) for x in c.args]; kw={k.arg:ast.literal_eval(k.value) for k in c.keywords}
    loc,mira=np.array(a[0],float),np.array(a[1],float); mm=a[2] if len(a)>2 else kw.get('mm',50); ru=np.radians(a[5] if len(a)>5 else kw.get('rueda',0))
    z=loc-mira; z/=np.linalg.norm(z); x=np.cross([0,0,1],z); x/=np.linalg.norm(x); y=np.cross(z,x); x,y=x*np.cos(ru)+y*np.sin(ru),y*np.cos(ru)-x*np.sin(ru)
    P0,P1=(-.6,1.5),(.25,5.3); V=np.array([0,P1[0]-P0[0],P1[1]-P0[1]]); V/=np.linalg.norm(V); U=np.array([1.,0,0]); Nn=np.cross(U,V); O=np.array([0,(P0[0]+P1[0])/2,(P0[1]+P1[1])/2])
    if n=='t7': O=O+np.array([0,24,0])       # el pupitre encendido del aula es la copia (0,1)
    r=[]
    for s_,L in((-1,'A'),(1,'B')):
        for k in range(42): i,j=k%7,k//7; q=O+(s_*4.18+(i-3)*.345)*U+(-.12+(2.5-j)*.395)*V+.18*Nn-loc; d=-q@z; r.append((L,k,.5+q@x/d*mm/36,.5+q@y/d*mm/36*16/9))
    return r
def main():
    global W,H,PL,OUT
    a=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter); a.add_argument('orden',choices='revisa hoja eventos render une mezcla prueba focos'.split()); a.add_argument('x',nargs='*'); a.add_argument('--dilema',default='dilema.json'); a.add_argument('--placas',default=PL); a.add_argument('--out',default=OUT); a.add_argument('--ancho',type=int); a.add_argument('--forzar',action='store_true'); a.add_argument('--parcial',action='store_true'); a=a.parse_args()
    PL,OUT=os.path.abspath(a.placas),os.path.abspath(a.out); os.makedirs(OUT,exist_ok=True); W=a.ancho or (960 if a.orden=='hoja' else 1920); H=W*9//16
    if a.orden=='focos':
        for n in a.x: json.dump(geometria(n),open(os.path.join(PL,n+'.json'),'w')); print('escrito',n+'.json')
        return
    c=Cine(a.dilema); [print('AVISO',x) for x in c.avisos]; TR=os.path.join(OUT,'trabajo'); os.makedirs(TR,exist_ok=True); seg=lambda i:os.path.join(TR,f'seg_{i:02d}.mp4')
    def hay(i):
        f=faltan(c.B[i])
        if f: print(f"AVISO bloque {i} ({c.B[i]['tipo']}, {c.B[i]['toma']}): se salta, faltan {len(f)} placas: {', '.join(os.path.basename(x) for x in f[:4])}{'...' if len(f)>4 else ''}",flush=True)
        return not f
    def aldia(i): return os.path.exists(seg(i)) and os.path.exists(seg(i)+'.firma') and open(seg(i)+'.firma').read()==firma(c,i)
    def escribe(e,p): json.dump(e,open(p,'w'),ensure_ascii=False,indent=1); print(p,len(e['eventos']),'eventos',e['dur'],'s')
    if a.orden=='revisa': [print(i,b['tipo'],b['toma'],b['cuadros'],'cuadros desde',c.t0[i],'listo' if hay(i) else '') for i,b in enumerate(c.B)]; print('total %.2f s'%(c.t0[-1]/FPS)); audita(c)
    elif a.orden=='eventos': escribe(c.eventos(),os.path.join(OUT,'eventos.json'))
    elif a.orden=='hoja':
        o=[]
        for i,b in enumerate(c.B):
            ok=hay(i)
            for f,q in fases(c,i): o.append(rotula(c.pinta(i,f) if ok else np.zeros((270,480,3),np.uint8),f"{i} {b['toma']} c{f} {b['tipo']}: {q}"+('' if ok else ' (FALTAN PLACAS)'),not ok))
        while len(o)%4: o.append(np.zeros((270,480,3),np.uint8))
        p=os.path.join(OUT,'hoja_film.jpg'); cv2.imwrite(p,np.vstack([np.hstack(o[k:k+4]) for k in range(0,len(o),4)]),[1,90]); print(p,len(o))
    elif a.orden=='render':
        for i in(map(int,a.x) if a.x else range(len(c.B))):
            if not hay(i): continue
            if aldia(i) and not a.forzar: print('bloque',i,'al dia'); continue
            fr=firma(c,i); v=rinde(c,i,seg(i)); open(seg(i)+'.firma','w').write(fr); print(f"bloque {i} {c.B[i]['tipo']}: {v:.2f} s por cuadro",flush=True)
    elif a.orden=='une':
        L=[i for i in range(len(c.B)) if aldia(i)]; no=[i for i in range(len(c.B)) if i not in L]
        if no and not a.parcial: raise SystemExit(f'faltan o estan viejos los bloques {no}; usa render, o --parcial para unir solo {L}')
        if not L: raise SystemExit('no hay segmentos que unir')
        t=os.path.join(TR,'lista.txt'); open(t,'w').write(''.join(f"file '{os.path.basename(seg(i))}'\n" for i in L)); p=os.path.join(OUT,'mudo.mp4')
        subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',t,'-c','copy','-movflags','+faststart',p],check=True); print(p,'bloques',L); escribe(c.eventos(L),os.path.join(OUT,'eventos.json' if not no else 'eventos_parcial.json'))
    elif a.orden=='mezcla':
        p=os.path.join(OUT,'pelicula.mp4'); subprocess.run(['ffmpeg','-v','error','-y','-i',os.path.join(OUT,'mudo.mp4'),'-i',a.x[0],'-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','256k','-ar','48000','-movflags','+faststart',p],check=True); print(p)
    elif a.orden=='prueba':
        n=a.x[0]; L=[i for i,b in enumerate(c.B) if b['toma']==n and hay(i)]
        if not L: raise SystemExit('sin placas para '+n)
        D=os.path.join(OUT,'prueba_'+n); os.makedirs(D,exist_ok=True)
        for i in L:
            for f,q in fases(c,i): cv2.imwrite(os.path.join(D,f"b{i}_c{f:03d}_{q.replace(' ','_')}.png"),c.pinta(i,f))
            # la misma toma en estados que no le tocan en el montaje: prueba que tubo y focos responden por separado
            t=c.toma(n,0); z=np.zeros(42); uno=z.copy(); uno[15]=1; lleno=np.ones(42)
            for q,k,A,B in(('tubo_apagado_focos_si',None,lleno,lleno),('tubo_si_un_solo_foco',('examen',7,None,'B',True),z,uno),('marcada_A_banco_B_apagado',('examen',7,None,'A',True),lleno,z)): cv2.imwrite(os.path.join(D,'x_'+q+'.png'),acabado(t.cuadro(c.tubo(k),A,B),grano=.75))
            print('%.2f s por cuadro'%rinde(c,i,os.path.join(D,f'b{i}.mp4')))
if __name__=='__main__': main()
