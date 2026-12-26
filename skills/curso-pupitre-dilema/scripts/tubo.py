"""Pantalla de tubo del pupitre: 42x16 celdas de 8x16 px, letra de mapa de bits Spleen (BSD-2).
Cada pantalla es composicion propia. Valores citados del perfil medido (perfil2/perfil.json):
R11 columnas, R14-R15 rejilla, R16 marco, R18 video inverso (una barra dominante), R19-R23 halo y color, R25 desfase, R26 malla."""
import numpy as np,cv2,os
from PIL import Image,ImageDraw
C,R=42,16; W,H=C*8,R*16
def _bdf(p):
    G={}
    for g in open(p,encoding='latin1').read().split('STARTCHAR')[1:]:
        e=int(g.split('ENCODING ')[1].split()[0]); b=g.split('BITMAP\n')[1].split('ENDCHAR')[0].split()
        G[e]=np.array([[int(c) for c in bin(int(x,16))[2:].zfill(len(x)*4)[:8]] for x in b],np.float32)
    return G
G8=_bdf(os.path.join(os.path.dirname(os.path.abspath(__file__)),'spleen.bdf'))
TEXTOS=dict(caso='CASO [N]',titulo='[TÍTULO DEL CASO]',enunciado=['[ENUNCIADO DEL DILEMA, RENGLÓN UNO]','[RENGLÓN DOS]','[RENGLÓN TRES]'],
    opA='[OPCIÓN A]',afA='[A QUIÉN AFECTA]',opB='[OPCIÓN B]',afB='[A QUIÉN AFECTA]',nombre='[NOMBRE]',quien='[QUIÉN ES]',pierde='[QUÉ PIERDE]',conserva='[QUÉ CONSERVA]',
    estado='[ESTADO]',lugar='[LUGAR, HORA]',nota='[NOTA AL PIE DEL CASO]',quienes=['[QUIÉN]']*3,
    cuenta='[N] DE 42',foco='FOCO [N] DE 42',tu='[TÚ]')      # en cuenta y foco, {n} se cambia por el numero real
LIMITES=dict(enunciado=38,opA=14,opB=14,afA=22,afB=22,cuenta=18,nombre=17,quien=16,pierde=16,conserva=16,estado=29,nota=38,quienes=8,tu=5,foco=30)      # caracteres que caben
def _parte(s,n):
    """dos renglones de n caracteres, cortando por palabra"""
    if len(s)<=n: return s,''
    k=s.rfind(' ',0,n+1); k=k if k>0 else n; return s[:k],s[k:].strip()[:n]
def _T(T): d=dict(TEXTOS); d.update(T or {}); return d
class Tubo:
    def __init__(s): s.a=np.zeros((H,W),np.float32)
    def txt(s,x,y,t,v=1.,inv=False):
        """x, y en pixeles de la rejilla de 336x256"""
        if not t: return s
        m=np.concatenate([G8.get(ord(ch),G8[63]) for ch in t],1); x,y=int(x),int(y); w=min(m.shape[1],W-x); m=m[:,:w]
        s.a[y:y+16,x:x+w]=(1-m)*v if inv else np.maximum(s.a[y:y+16,x:x+w]*(1-m),m*v); return s
    def caja(s,x0,y0,x1,y1,v=.9,g=1,rad=0):
        im=Image.new('L',(W,H)); d=ImageDraw.Draw(im)
        (d.rounded_rectangle((x0,y0,x1,y1),rad,outline=255,width=g) if rad else d.rectangle((x0,y0,x1,y1),outline=255,width=g))
        s.a=np.maximum(s.a,(np.asarray(im)>0)*np.float32(v)); return s
    def lleno(s,x0,y0,x1,y1,v=.9): s.a[int(y0):int(y1),int(x0):int(x1)]=v; return s
    def linea(s,x0,y0,x1,y1,v=.8,g=1):
        t=np.zeros((H,W),np.uint8); cv2.line(t,(int(x0),int(y0)),(int(x1),int(y1)),255,g); s.a=np.maximum(s.a,(t>0)*np.float32(v)); return s
    def matriz(s,x0,y0,paso,lado,n=42,v=1.,hueca=False,marca=None):
        """7x6 puntos: cada punto, un foco del banco; n encendidos; marca = indice resaltado"""
        for k in range(42):
            x,y=x0+(k%7)*paso,y0+(k//7)*paso
            if marca is not None and k==marca: s.lleno(x-2,y-2,x+lado+2,y+lado+2,0).caja(x-3,y-3,x+lado+2,y+lado+2,v,1); s.lleno(x,y,x+lado,y+lado,v)
            elif k<n and not hueca: s.lleno(x,y,x+lado,y+lado,v)
            else: s.caja(x,y,x+lado-1,y+lado-1,v*(.55 if k<n else .28),1)
        return s
    def atenua(s,x0,y0,x1,y1,f): s.a[y0:y1,x0:x1]*=f; return s
    def luz(s,seed=0):
        a=cv2.resize(s.a,(W*3,H*3),interpolation=cv2.INTER_NEAREST); a=cv2.GaussianBlur(a,(0,0),sigmaX=1.15,sigmaY=.55)
        yy,xx=np.mgrid[0:H*3,0:W*3]; a*=(1-.09*((yy%9==0)|(xx%9==0))).astype(np.float32)          # R26 malla de 1.2 %
        a*=np.tile(np.array([.84,1.,.78],np.float32),W)[None,:]*1.12
        r=np.random.default_rng(seed); a*=1+.05*cv2.resize(r.random((H,1),np.float32)-.5,(W*3,H*3),interpolation=cv2.INTER_NEAREST)
        u,v=np.meshgrid(np.linspace(-1,1,W*3,dtype=np.float32),np.linspace(-1,1,H*3,dtype=np.float32)); a*=1-.20*(u*u+v*v)/2
        g=cv2.resize(cv2.GaussianBlur(cv2.resize(a,(W//2,H//2),interpolation=cv2.INTER_AREA),(0,0),6),(W*3,H*3))
        aR=np.roll(a,1,1)                                                                         # R25 desfase rojo a la derecha, 0.13 %
        nuc=np.clip(a,0,1.4)**4                                                                   # R23 cuerpo #d59141, llenos #f3bd55
        o=np.stack([aR+g*.045+.0010, (a*.42+nuc*.14+g*.008)*(.22 if ROJO else 1)+.0008, (a*.07+nuc*.03+g*.002)*(.5 if ROJO else 1)+.0009],2)      # ROJO: la alerta vira el fosforo a #cd1c16 (R01)
        return o.astype(np.float32)
ROJO=False; SIN=False; WA=456; DX=60      # pantalla completa: la misma pantalla de 336 centrada en una rejilla de 456x256 (16:9)
def ancho(fn):
    """dibuja la pantalla sin marco, la centra en la rejilla ancha, le pone marco y rejilla a todo el cuadro y devuelve su luz (768x1368, RGB lineal)"""
    global SIN,W
    SIN=True
    try: a_=fn().a
    finally: SIN=False
    W0=W; W=WA
    try: w=Tubo(); w.a[:,DX:DX+W0]=a_; o=MARCO(w).luz()
    finally: W=W0
    return o
def MARCO(t):
    if SIN: return t
    t.a[::12]=np.maximum(t.a[::12],.02); t.a[:,::12]=np.maximum(t.a[:,::12],.02)                  # R14 paso 4.7 %, R15 contraste bajo
    return t.caja(5,5,W-6,H-6,.85,2,18)                                                           # R16 radio 7 %
def examen(paso=7,tec=None,sel=None,cur=True,nA=42,nB=42,T=None):
    """El dilema como reactivo: enunciado arriba; A a la izquierda y B a la derecha, cada una bajo su banco de focos.
    paso 0 marco · 1 cabecera · 2,3,4 enunciado · 5 columna A · 6 columna B · 7 pie RESPUESTA: (tec = caracteres tecleados)"""
    T=_T(T); t=MARCO(Tubo())
    if paso>=1: t.txt(16,18,T['caso']).txt(W-16-8*len(T['titulo']),18,T['titulo'],.75).linea(10,40,W-11,40,.8,1)
    for i in range(3):
        if paso>=2+i: t.txt(16,48+i*17,T['enunciado'][i])
    def col(x0,L,op,af,n):
        t.linea(x0,104,x0+148,104,.8,1); t.lleno(x0+4,112,x0+22,132,.95).txt(x0+9,114,L,.95,True)                # R18 unica masa en inverso
        t.txt(x0+30,114,op); t.txt(x0+4,140,'AFECTA A:',.55); l1,l2=_parte(af,11); t.txt(x0+4,157,l1); t.txt(x0+4,174,l2)
        t.matriz(x0+96,140,8,5,n,1.,hueca=(sel is not None and sel!=L)); t.txt(x0+4,192,T['cuenta'].replace('{n}',str(n)),.55)
        if sel==L: t.caja(x0-2,107,x0+151,211,1.,2)
        elif sel is not None: t.atenua(x0-3,105,x0+153,212,.30)
    if paso>=5: col(12,'A',T['opA'],T['afA'],nA)
    if paso>=6: col(176,'B',T['opB'],T['afB'],nB)
    if paso>=5: t.linea(168,110,168,208,.5,1)
    if paso>=7:
        s='RESPUESTA:'; k=len(s) if tec is None else max(0,min(len(s),tec)); t.linea(10,216,W-11,216,.8,1).txt(16,224,s[:k],.95)
        if cur: t.lleno(16+8*k+(8 if k==len(s) else 0),225,24+8*k+(8 if k==len(s) else 0),239,1.)
    return t
def esquema(act=None,T=None):
    T=_T(T); t=MARCO(Tubo()); t.txt(16,18,T['caso']).txt(W-16-8*len(T['lugar']),18,T['lugar'],.6).linea(10,40,W-11,40,.8,1)
    def cj(x,y,w,s,inv=False):
        t.lleno(x,y,x+w,y+20,.92 if inv else 0).caja(x,y,x+w,y+20,.9,1).txt(x+6,y+2,s,.92 if inv else 1,inv)
    t.linea(66,122,104,122).linea(104,76,104,168).linea(104,76,124,76).linea(104,168,124,168)
    for y,o in((76,'A'),(168,'B')):
        f=1 if act in(None,o) else .28
        t.linea(214,y,238,y,.8*f).linea(238,y-26,238,y+26,.8*f)
        for i,d in enumerate((-26,0,26)): t.linea(238,y+d,254,y+d,.8*f).txt(256,y+d-8,T['quienes'][i],f)
    cj(18,112,48,T['tu']); cj(124,66,90,'OPCIÓN A',act=='A'); cj(124,158,90,'OPCIÓN B',act=='B')
    t.linea(10,216,W-11,216,.8,1).txt(16,224,T['nota'],.8); return t
TEXTOS.update(sim='SIM. [N]',incursion='[NOMBRE DE LA INCURSIÓN]',entra='[LO QUE ENTRA]',estaba='[LO QUE ESTABA]')
def alcance(k):
    """focos del banco B ya alcanzados cuando la incursion lleva k columnas: frente irregular en la ultima"""
    return np.array([(i%7)<k and (((i//7)*7+(i%7)*3)%5!=0 or (i%7)<k-1) for i in range(42)])
def incursion(paso=4,k=0,est=False,tec=None,front=True,T=None):
    """Lo del banco A entra en el banco B columna por columna. paso 0 marco · 1 cabecera · 2 lado A · 3 lado B y frontera · 4 cuenta.
    est: campo ESTADO en inverso · tec: caracteres tecleados de RESPUESTA: (None = sin pie)"""
    T=_T(T); t=MARCO(Tubo()); R=alcance(k)
    if paso>=1: t.txt(16,18,T['sim']).txt(W-16-8*len(T['incursion']),18,T['incursion'],.75).linea(10,40,W-11,40,.8,1)
    if paso>=2: t.txt(16,48,T['entra']); t.matriz(30,74,16,11,42,.95)
    if paso>=3:
        t.txt(W-16-8*len(T['estaba']),48,T['estaba'])
        for i in range(42):
            x,y=194+(i%7)*16,74+(i//7)*16
            t.lleno(x,y,x+11,y+11,.8) if R[i] else t.caja(x,y,x+10,y+10,.5,1)
        if front:
            for y in range(70,170,6): t.linea(168,y,168,y+3,.9,1)
    if paso>=4: t.linea(10,180,W-11,180,.8,1).txt(16,190,'ALCANZADOS %02d DE 42'%R.sum(),.8)
    if est: e=T['estado']; w=8*len(e)+10; t.txt(W-16-w-64,190,'ESTADO:',.8).lleno(W-16-w,188,W-16,208,.95).txt(W-16-w+5,190,e,.95,True)
    if tec is not None:
        p='RESPUESTA:'; q=max(0,min(len(p),tec)); t.linea(10,216,W-11,216,.8,1).txt(16,224,p[:q],.95); t.lleno(16+8*q+(8 if q==len(p) else 0),225,24+8*q+(8 if q==len(p) else 0),239,1.)
    return t
TEXTOS.update(uniA='[UNIVERSO A]',uniB='[UNIVERSO B]',tieA='[TIERRA A]',tieB='[TIERRA B]',desde='VISTA DESDE [TIERRA A]')
_B4=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]],np.float32)/16
def _planeta(t,cx,cy,r,sem=1,luz=-1):
    """disco tramado: esfera con luz lateral y manchas de terreno; tapa lo que tenga detras"""
    if r<2: return t
    yy,xx=np.mgrid[0:H,0:W]; X=(xx-cx)/r; Y=(yy-cy)/r; d=X*X+Y*Y; m=d<1; z=np.sqrt(np.clip(1-d,0,1))
    g=np.random.default_rng(sem); n=sum(np.sin(X*a+Y*b+c)*np.cos(Y*e-X*.7*a+c) for a,b,c,e in g.uniform(1.5,6,(4,4)))/4
    v=np.clip(.18+.75*np.clip(luz*X*.6-Y*.35+z*.7,0,1),0,1)*(.55+.45*(n>.05)); q=np.tile(_B4,(H//4+1,W//4+1))[:H,:W]
    t.a[m]=((v>q*.9+.05)*np.float32(.9))[m]; e=abs(np.sqrt(d)*r-r)<.8; t.a[e]=.95; return t
def choque(fase='u',p=0,tec=None,T=None):
    """Dos mundos que chocan. u: dos universos se enciman y sus Tierras quedan frente a frente · c: la otra Tierra crece en el cielo
    · x: se acercan, se tocan y se deshacen · r: la simulacion vuelve al inicio y el pie espera"""
    T=_T(T); t=MARCO(Tubo()); t.txt(16,18,T['sim']).txt(W-16-8*len(T['incursion']),18,T['incursion'],.75).linea(10,40,W-11,40,.8,1)
    pie=lambda s:t.linea(10,196,W-11,196,.8,1).txt(16,202,s,.9)
    if fase=='u':
        d=[112,100,88,78,68,60,60][min(p,6)]; R=62
        for cx,k,sg in((168-d,'uniA',1),(168+d,'uniB',-1)):
            im=np.zeros((H,W),np.uint8); cv2.circle(im,(cx,116),R,255,1); im[:42]=0; t.a=np.maximum(t.a,(im>0)*np.float32(.8))
            t.lleno(cx+sg*52-3,113,cx+sg*52+4,120,.95); l=T[k]; t.txt(int(np.clip(cx-4*len(l),14,W-14-8*len(l))),176,l,.7)
        if p>=6: t.caja(156,104,180,128,1.,1); pie('PUNTO DE CONTACTO: LA TIERRA')
    elif fase=='c':
        t.txt(16,46,T['desde'],.7); r=[0,10,20,34,52][min(p,4)]; _planeta(t,226,118,r,7,1)
        g=np.random.default_rng(5); x=14
        while x<W-20: w=int(g.integers(6,18)); h=int(g.integers(4,26)); t.lleno(x,188-h,x+w,188,.55); x+=w+int(g.integers(2,7))
        t.lleno(10,186,W-10,196,0); pie('FALTAN 0%d:00:00'%[8,8,6,4,2][min(p,4)])
    else:
        q=0 if fase=='r' else p
        if q<=7:
            g=[118,100,84,70,58,50,45,43][q]; _planeta(t,168-g,112,44,3,1); _planeta(t,168+g,112,44,7,-1)
            t.txt(max(14,168-g-36),164,T['tieA'],.7); l=T['tieB']; t.txt(min(W-14-8*len(l),168+g-36),164,l,.7)
            if q==7: t.lleno(160,84,176,140,1.); t.lleno(148,100,188,124,1.)
        elif q<=9:
            g=np.random.default_rng(q); n=900 if q==8 else 260; s_=40 if q==8 else 75
            xs=np.clip(g.normal(168,s_,n),12,W-13).astype(int); ys=np.clip(g.normal(112,s_*.45,n),46,190).astype(int); t.a[ys,xs]=.9; t.a[np.clip(ys+1,0,H-1),xs]=.9
        pie('FALTAN 08:00:00' if fase=='r' else 'FALTAN 00:%02d:00'%[30,20,10,5,2,1,0,0][min(q,7)] if q<=7 else 'FALTAN 00:00:00')
    if tec is not None:
        s='RESPUESTA:'; k=max(0,min(len(s),tec)); t.linea(10,220,W-11,220,.8,1).txt(16,226,s[:k],.95); t.lleno(16+8*k+(8 if k==len(s) else 0),227,24+8*k+(8 if k==len(s) else 0),241,1.)
    return t
def _grande(t,x,y,s_,k=4,v=.95):
    """letra de mapa de bits ampliada k veces, sin suavizar"""
    m=np.concatenate([G8.get(ord(ch),G8[63]) for ch in s_],1); m=np.kron(m,np.ones((k,k),np.float32)); h,w=m.shape; w=min(w,W-x); t.a[y:y+h,x:x+w]=np.maximum(t.a[y:y+h,x:x+w],m[:,:w]*v); return t
def _flecha(t,x0,y,x1,v=.9):
    t.linea(x0,y,x1,y,v,1); d=-1 if x1>x0 else 1
    for k in range(5): t.linea(x1+d*k,y-k,x1+d*k,y+k,v,1)
    return t
def _polvo(t,cx,cy,r,sem=0,n=40):
    g=np.random.default_rng(sem); xs=np.clip(g.normal(cx,r*.8,n),8,W-9).astype(int); ys=np.clip(g.normal(cy,r*.6,n),44,210).astype(int); t.a[ys,xs]=.8; return t
VIA=dict(tronco=[(26,114),(50,114),(74,114),(98,114),(120,114)],arriba=[(140,103),(160,92),(180,81),(200,70),(232,70),(264,70)],abajo=[(140,125),(160,136),(180,147),(200,158),(232,158),(264,158)])
def pasos(clase,b):
    """cuantos elementos entran en una pantalla"""
    L=b.get('lineas',()); D=b.get('datos',{})
    if clase=='rotulo': return 2+len(L[:2])
    if clase=='texto': return len(L[:8])
    if clase=='lista': return len(L[:6])+(b.get('marca') is not None)
    if clase=='dato': return 3+max(0,len(L)-1)
    if clase=='vias': return 3+(len(VIA['tronco'])+len(VIA['abajo'])+1 if D.get('destino') else len(VIA['tronco'])-1)+bool(b.get('nota'))
    if clase=='volado': return 2+10+1+bool(b.get('nota'))
    if clase=='proporcion': return 5+bool(b.get('nota'))
    if clase=='serie': return 1+int(D.get('hasta',3))+bool(b.get('nota'))
    if clase=='espejo': return 3+bool(b.get('nota'))
    if clase=='alerta': return 1+len(L[:3])+bool(b.get('nota'))
    raise SystemExit('clase de pantalla desconocida: '+clase)
def _especial(t,clase,p,D,nota):
    pie=lambda s_:t.linea(10,190,W-11,190,.8,1).txt(16,196,s_[:38],.9)
    if clase=='vias':
        une=D.get('destino')=='ambas'
        if p>=1:
            for k in('tronco','arriba','abajo'):
                q=VIA[k] if k=='tronco' else [VIA['tronco'][-1]]+VIA[k]
                for (x0,y0),(x1,y1) in zip(q,q[1:]): t.linea(x0,y0-3,x1,y1-3,.6,1).linea(x0,y0+3,x1,y1+3,.6,1)
                for x,y in q[::1]: t.linea(x,y-5,x,y+5,.35,1)
            if une: t.linea(264,70,300,114,.6,1).linea(264,158,300,114,.6,1)
        if p>=2:
            if une: l=D.get('fin','');  t.txt(W-14-8*len(l),46,l); t.caja(292,104,312,124,.9,1)
            else: l=D.get('arriba','')[:38]; t.txt(W-14-8*len(l),46,l); l=D.get('abajo','')[:38]; t.txt(W-14-8*len(l),168,l)
        jala=D.get('destino')=='arriba'
        if p>=3: t.caja(108,136,132,152,.8,1); t.linea(120,144,120+(10 if jala and p>=3+len(VIA['tronco']) else -10),128,1.,2); t.txt(46,138,'PALANCA',.6)
        if p>=4:
            ruta=VIA['tronco']+(VIA['arriba'] if jala else VIA['abajo'])+([(300,114)] if une else []); i=min(p-4,len(ruta)-1 if D.get('destino') else len(VIA['tronco'])-2); x,y=ruta[i]; t.lleno(x-8,y-6,x+8,y+6,.95)
            if D.get('destino') and p-4>=len(ruta)-1+(0 if une else 1)-(1 if une else 0):
                if une: t.lleno(290,102,314,126,.95)
                else: l=D.get('arriba' if jala else 'abajo','')[:38]; yy=46 if jala else 168; x0=W-14-8*len(l); t.lleno(x0-4,yy-2,W-10,yy+18,.95).txt(x0,yy,l,.95,True)
        if nota and p>=pasos('vias',dict(datos=D,nota=nota)): pie(nota)
    elif clase=='volado':
        ls,la=D.get('sol',''),D.get('aguila','')
        if p>=1: t.txt(16,52,'SOL',.9).txt(16,70,ls[:16],.6)
        if p>=2: t.txt(W-16-8*6,52,'ÁGUILA',.9).txt(W-16-8*len(la[:16]),70,la[:16],.6)
        if p>=3:
            k=min(p-3,9); y=int(150-78*np.sin(np.pi*k/9)); f=abs(np.cos(np.pi*k*.5)) if k<9 else 1.; rx=max(2,int(30*max(f,.08))); im=np.zeros((H,W),np.uint8); cara=(k//2)%2==0 or k==9
            cv2.ellipse(im,(168,y),(rx,30),0,0,360,255,-1 if cara else 2); t.a=np.maximum(t.a,(im>0)*np.float32(.9))
            if k==9:
                c=D.get('cae','sol'); l='SOL' if c=='sol' else 'ÁGUILA'; t.txt(168-4*len(l),y-8,l,.9,True)
        if p>=13:
            c=D.get('cae','sol'); g,pd=(16,W-16-8*8) if c=='sol' else (W-16-8*8,16); t.lleno(g-4,94,g+8*8+4,114,.95).txt(g,96,'SE SALVA',.95,True); t.atenua(*( (W//2+40,44,W-8,120) if c=='sol' else (8,44,W//2-40,120)),.35)
        if nota and p>=14: pie(nota)
    elif clase=='proporcion':
        for j,(tit,tot,lit,pi) in enumerate(D.get('paneles',[])[:2]):
            x0=14+j*158
            if p>=1: t.txt(x0,48,tit[:18],.9)
            if p>=2+j*2:
                co=int(np.ceil(np.sqrt(tot*(1 if tot<=16 else 1.4)))); fi=int(np.ceil(tot/co)); c=int(max(3,min(140//co,100//fi,22)))
                for i in range(tot):
                    x,y=x0+(i%co)*c,70+(i//co)*c; e=i<lit
                    if e: t.lleno(x,y,x+c-1,y+c-1,.95)
                    elif c>=7: t.caja(x,y,x+c-2,y+c-2,.45,1)
                    else: t.lleno(x,y,x+c-2,y+c-2,.3)
                if c<7 and lit<=3: t.caja(x0-3,67,x0+lit*c+2,70+c+2,1.,1)
            if p>=3+j*2: t.txt(x0,176,pi[:18],.8)
        if p>=1: t.linea(166,48,166,186,.5,1)
        if nota and p>=6: pie(nota)
    elif clase=='serie':
        n=int(D.get('n',8)); h=int(D.get('hasta',3)); k=min(max(p-1,0),h)
        if p>=1:
            for i in range(n):
                cx=28+i*int((W-56)/(n-1)); 
                if i<k: _polvo(t,cx,104,9,i); t.linea(cx-9,95,cx+9,113,.5,1).linea(cx-9,113,cx+9,95,.5,1)
                else: _planeta(t,cx,104,12,11+i,1)
            l=D.get('rotulo','MUNDOS DESTRUIDOS'); t.txt(16,140,l,.7); _grande(t,16+8*len(l)+12,132,'%d'%k,2)
            if D.get('casa'): t.txt(16,56,D['casa'][:38],.7)
        if nota and p>=2+h: pie(nota)
    elif clase=='espejo':
        la,lb,fr=D.get('a',''),D.get('b',''),D.get('frase','')
        if p>=1: _planeta(t,70,112,30,3,1); _planeta(t,266,112,30,7,-1); t.txt(max(12,70-4*len(la)),150,la,.8); t.txt(min(W-12-8*len(lb),266-4*len(lb)),150,lb,.8)
        if p>=2: _flecha(t,108,100,226); t.txt(168-4*len(fr),80,fr,.9)
        if p>=3: _flecha(t,228,124,110); t.txt(168-4*len(fr),130,fr,.9)
        if nota and p>=4: pie(nota)
    return t
def video(g,ancho=False,trama=True,marco=True):
    """un cuadro de video (gris 0-1) dentro del tubo: ambar, con trama de puntos de 5 niveles si trama=True. ancho=True: llena la rejilla de 456x256"""
    global W; W0=W
    if ancho: W=WA
    try:
        t=MARCO(Tubo()) if marco else Tubo(); m_=24 if marco else 0; w=W-m_; h=int(w*9/16); h=min(h,H-m_); w=int(h*16/9); x0=(W-w)//2; y0=(H-h)//2
        q=cv2.resize(g,(w,h),interpolation=cv2.INTER_AREA).astype(np.float32); q=np.clip((q-.04)*1.15,0,1)**.9
        if trama: b=np.tile(_B4,(h//4+1,w//4+1))[:h,:w]; q=np.floor(q*4+b)/4
        t.a[y0:y0+h,x0:x0+w]=q*.95; o=t.luz()
    finally: W=W0
    return o
def pantalla(clase='texto',p=99,cab=('',''),lineas=(),marca=None,valor='',nota='',datos=None):
    """Pantallas genericas para video largo. Todo queda arriba de y=212 para que ninguna toma lo corte.
    rotulo: numero grande y titulo · texto: hasta 8 renglones de 38 · lista: hasta 6 puntos, uno marcado en inverso · dato: cifra grande con etiqueta y nota
    p = cuantos elementos ya entraron (R48: cada uno entra de golpe)"""
    t=MARCO(Tubo())
    if clase!='rotulo' and (cab[0] or cab[1]): t.txt(16,18,cab[0]).txt(W-16-8*len(cab[1]),18,cab[1],.75).linea(10,40,W-11,40,.8,1)
    if clase=='rotulo':
        if p>=1: _grande(t,24,56,valor,5)
        if p>=2: t.linea(24,146,W-25,146,.9,2)
        for i,l in enumerate(lineas[:2]):
            if p>=3+i: t.txt(24,158+i*18,l)
    elif clase=='texto':
        for i,l in enumerate(lineas[:8]):
            if p>i: t.txt(16,50+i*19,l[:38])
    elif clase=='lista':
        for i,l in enumerate(lineas[:6]):
            if p>i:
                y=52+i*26; inv=marca==i and p>len(lineas)
                if inv: t.lleno(14,y-3,W-14,y+19,.95)
                t.txt(20,y,'%d'%(i+1),.95 if inv else .6,inv).txt(44,y,l[:34],.95 if inv else 1,inv)
    elif clase in('vias','volado','proporcion','serie','espejo'): _especial(t,clase,p,datos or {},nota)
    elif clase=='alerta':      # marca = banda encendida (parpadea, R47)
        if p>=1:
            m=np.kron(np.concatenate([G8.get(ord(ch),G8[63]) for ch in valor],1),np.ones((2,2),np.float32)); h,w=m.shape; x=(W-w)//2
            if marca: t.lleno(14,58,W-14,106,.95); t.a[66:66+h,x:x+w]=.95*(1-m)
            else: t.caja(14,58,W-15,105,.9,2); t.a[66:66+h,x:x+w]=np.maximum(t.a[66:66+h,x:x+w],m*.9)
        for i,l in enumerate(lineas[:3]):
            if p>=2+i: t.txt(max(16,(W-8*len(l))//2),120+i*20,l[:38])
        if nota and p>=2+len(lineas[:3]): t.linea(10,190,W-11,190,.8,1).txt(16,196,nota[:38],.9)
    elif clase=='dato':
        if p>=1 and lineas: t.txt(24,52,lineas[0],.7)
        if p>=2: _grande(t,24,78,valor,4 if len(valor)<=9 else 3)
        if p>=3 and nota: t.linea(24,160,W-25,160,.8,1).txt(24,170,nota[:36],.85)
        for i,l in enumerate(lineas[1:3]):
            if p>=4+i: t.txt(24,190+i*0,l[:36],.6)
    return t
def _retrato(w,h):
    """foto de registro tramada: fondo a medio tono, cara clara, pelo y saco oscuros, cuello en sombra, solapas claras"""
    yy,xx=np.mgrid[0:h,0:w]; X=(xx-w/2)/(w/2); Y=(yy-h/2)/(h/2)
    r=np.full(X.shape,.30,np.float32)+.10*(1-yy/h)
    saco=(Y>.30)&(abs(X)<.30+np.clip(Y-.30,0,.24)*2.6); r[saco]=.07
    r[saco&(abs(abs(X)-(Y-.30)*.42)<.05)&(Y<.86)]=.72; r[saco&(abs(X)<(Y-.30)*.36)&(Y<.86)]=.50
    r[(abs(X)<.15)&(Y>.02)&(Y<.34)]=.16
    cab=(X/.38)**2+((Y+.30)/.42)**2<1; r[cab]=(.92-.42*np.clip(X+.05,0,1)-.18*np.clip(Y+.3,0,1))[cab]
    r[cab&(Y<-.46+.22*X*X+.12*X)]=.04; r[((X/.42)**2+((Y+.34)/.46)**2<1)&~cab&(Y<-.2)]=.04
    r[cab&(abs(Y+.30)<.035)&(abs(abs(X)-.16)<.07)]=.05; r[cab&(abs(Y+.02)<.022)&(abs(X)<.11)]=.20
    B=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]],np.float32)/16; q=np.tile(B,(h//4+1,w//4+1))[:h,:w]
    return (r>q*.92+.04)*np.float32(.85)
def ficha(lado='A',k=17,paso=3,T=None):
    """Un foco del banco deja de ser foco: paso 0 marco · 1 matriz con el foco k marcado · 2 retrato tramado · 3 campos"""
    T=_T(T); t=MARCO(Tubo()); s=T['foco'].replace('{n}',str(k+1)); t.txt(16,18,'BANCO '+lado).txt(W-16-8*len(s),18,s,.75).linea(10,40,W-11,40,.8,1)
    if paso>=1:
        t.matriz(22,54,16,9,42,.9,hueca=True,marca=k); cx,cy=22+(k%7)*16+4,54+(k//7)*16+4
        if paso>=2: t.linea(cx+9,cy,160,cy,.7).linea(160,cy,160,104,.7).linea(160,104,186,104,.7)
    if paso>=2: t.caja(186,48,298,178,.9,1); t.a[50:176,188:296]=np.maximum(t.a[50:176,188:296],_retrato(108,126)); t.txt(186,184,T['nombre'])
    if paso>=3:
        for i,x in enumerate((T['quien'],T['pierde'],T['conserva'])): t.txt(22,158+i*18,x); t.linea(22,175+i*18,150,175+i*18,.35)
        t.linea(10,216,W-11,216,.8,1).txt(16,224,'ESTADO:',.8); w=8*len(T['estado'])+10; t.lleno(80,222,80+w,242,.95).txt(85,224,T['estado'],.95,True)
    return t
if __name__=='__main__':
    os.makedirs('out',exist_ok=True)
    L=[examen(),examen(sel='A',nA=30,nB=12),ficha(),esquema('B')]
    o=np.concatenate([np.concatenate([x.luz() for x in L[:2]],1),np.concatenate([x.luz() for x in L[2:]],1)],0)*1.3
    m=o.max(2,keepdims=True); o=o*np.minimum(1,.86/np.maximum(m,1e-6))**.0; cv2.imwrite('out/tubo.jpg',(np.clip(o[:,:,::-1],0,1)**(1/2.2)*255).astype(np.uint8))
