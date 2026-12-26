"""Animacion 2D a cuadro completo en el registro del tubo (sin 3D). Rejilla de 60x16 celdas de 8x16 sobre 480x270; salida 1920x1080 a 24 c/s.
Reglas del perfil: R48 los bloques entran de golpe, R45 tecleo a 8 caracteres/s, R47 confirmacion 2 si / 2 no, R51 cursor fijo, todo cambio en cuadro par.
Uso: python3 plano2d.py incursion.json salida.mp4   |   python3 plano2d.py incursion.json --hoja hoja.jpg"""
import sys,json,subprocess,numpy as np,cv2,tubo
from acabado import acabado
tubo.W,tubo.H=480,270; W,H,K=480,270,4
def luz(t,seed=0):
    a=cv2.resize(t.a,(W*K,H*K),interpolation=cv2.INTER_NEAREST); a=cv2.GaussianBlur(a,(0,0),sigmaX=1.5,sigmaY=.75)
    yy,xx=np.mgrid[0:H*K,0:W*K]; a*=(1-.09*((yy%12==0)|(xx%12==0))).astype(np.float32); a*=np.tile(np.array([.86,1.,1.,.80],np.float32),W)[None,:]*1.1
    r=np.random.default_rng(seed); a*=1+.05*cv2.resize(r.random((H,1),np.float32)-.5,(W*K,H*K),interpolation=cv2.INTER_NEAREST)
    g=cv2.resize(cv2.GaussianBlur(cv2.resize(a,(W//2,H//2),interpolation=cv2.INTER_AREA),(0,0),6),(W*K,H*K)); aR=np.roll(a,2,1); n=np.clip(a,0,1.4)**4
    return np.stack([a*.07+n*.03+g*.002+.0009,a*.42+n*.14+g*.008+.0008,aR+g*.045+.0010],2).astype(np.float32)          # BGR lineal
u,v=np.meshgrid(np.linspace(-1,1,W*K,dtype=np.float32),np.linspace(-1,1,H*K,dtype=np.float32)); r2=u*u*.6+v*v*.4
MX=((u*(1+.030*(r2-.5))+1)*.5*(W*K-1)).astype(np.float32); MY=((v*(1+.030*(r2-.5))+1)*.5*(H*K-1)).astype(np.float32)             # R28 vidrio bombeado
BORDE=np.clip((1.02-np.maximum(abs(u)**6,abs(v)**6))*14,0,1)[...,None]
def cuadro(t,g):
    x=cv2.remap(luz(t,g//2),MX,MY,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)*1.3*BORDE
    return acabado(x,seed=g,grano=.7,vin=.5)
def incursion(f,d):
    """Simulacion: lo de un lado entra en el otro, columna por columna, y se detiene sin resolverse."""
    T=d['textos']; t=tubo.MARCO(tubo.Tubo()); n=d['columnas']; fil=d['filas']; e=[]
    if f>=8: t.txt(16,14,T['cabecera']).txt(W-16-8*len(T['titulo']),14,T['titulo'],.75).linea(10,36,W-11,36,.8,1)
    if f>=20:
        t.txt(24,44,T['ladoA']).txt(W-24-8*len(T['ladoB']),44,T['ladoB']); x0,y0,p=28,68,14; cols=2*n
        k=int(np.clip((f-d['inicio'])//d['paso'],0,d['alcance'])) if f>=d['inicio'] else 0
        nt=0
        for i in range(cols):
            for j in range(fil):
                x,y=x0+i*p+(12 if i>=n else 0),y0+j*p; esA=i<n; toma=(not esA) and (i-n)<k and ((j*7+i*3)%5!=0 or (i-n)<k-1)
                nt+=toma
                if esA or toma: t.lleno(x,y,x+8,y+8,.95 if esA else .8)
                else: t.caja(x,y,x+7,y+7,.5,1)
        xf=x0+n*p+3; par=(f-d['inicio'])//2%2==0 if d['inicio']<=f<d['inicio']+12 else True                     # R47: la frontera parpadea 2 y 2 al cruzarse
        if par:
            for y in range(y0-4,y0+fil*p,6): t.linea(xf,y,xf,y+3,.9,1)
        t.linea(10,y0+fil*p+8,W-11,y0+fil*p+8,.8,1); yb=y0+fil*p+16
        t.txt(24,yb,f"{T['cuenta']} {nt:02d} DE {n*fil}",.8)
        if f>=d['inicio']+d['paso']*d['alcance']+12:
            s=T['estado']; t.txt(W-24-8*(8+len(s))-10,yb,'ESTADO:',.8); w=8*len(s)+10; t.lleno(W-24-w,yb-2,W-24,yb+18,.95).txt(W-24-w+5,yb,s,.95,True)
    fp=d['pie']; 
    if f>=fp:
        s='RESPUESTA:'; g=f-fp; q=min(len(s),g//6*2+(2 if g%6>=2 else 1)); t.linea(10,H-36,W-11,H-36,.8,1).txt(16,H-28,s[:q],.95); t.lleno(16+8*q+(8 if q==len(s) else 0),H-27,24+8*q+(8 if q==len(s) else 0),H-13,1.)
    return t
def eventos(d):
    E=[{'t':0,'tipo':'cama'},{'t':8/24,'tipo':'tecla'},{'t':20/24,'tipo':'tecla'}]
    E+=[{'t':(d['inicio']+i*d['paso'])/24,'tipo':'rele','lado':'B'} for i in range(1,d['alcance']+1)]+[{'t':(d['pie']+i*3)/24,'tipo':'tecla'} for i in range(10)]
    return {'fps':24,'dur':d['cuadros']/24,'eventos':sorted(E,key=lambda e:e['t'])}
if __name__=='__main__':
    d=json.load(open(sys.argv[1],encoding='utf-8')); N=d['cuadros']
    if sys.argv[2]=='--hoja':
        F=[int(N*q)//2*2 for q in(.03,.1,.2,.32,.45,.6,.75,.97)]; I=[cv2.resize(cuadro(incursion(f,d),f),(480,270),interpolation=cv2.INTER_AREA) for f in F]
        cv2.imwrite(sys.argv[3],np.vstack([np.hstack(I[:4]),np.hstack(I[4:])]),[1,90]); sys.exit()
    json.dump(eventos(d),open(sys.argv[2]+'.eventos.json','w'))
    P=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1920x1080','-r','24','-i','-','-c:v','libx264','-crf','16','-preset','fast','-pix_fmt','yuv420p',sys.argv[2]],stdin=subprocess.PIPE); m=None
    for f in range(N):
        e=f//2*2; z=1+.010*f/24; M=np.float32([[z,0,960*(1-z)],[0,z,540*(1-z)]])                                         # R49 acercamiento continuo
        if m is None or m[0]!=e: m=(e,cuadro(incursion(e,d),e))
        P.stdin.write(cv2.warpAffine(m[1],M,(1920,1080),flags=cv2.INTER_LINEAR).tobytes())
    P.stdin.close(); P.wait(); print('listo',sys.argv[2])
