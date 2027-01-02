"""filme.py · montaje desde la toma: metraje a cuadro completo, subtítulo mínimo, blancos de estudio y ventanas. 16:9 y 9:16."""
import cv2, math, subprocess, sys, os, json, glob, numpy as np
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont
cv2.setNumThreads(1)
B=os.path.dirname(os.path.abspath(__file__)); FPS=24
P=os.path.abspath(os.environ.get('PROYECTO') or '.')      # carpeta del video: ahí van gen/ (fotos), clips/ (tomas) y voz/
cl=lambda x,a=0.,b=1.:max(a,min(b,x)); sua=lambda t:cl(t)**2*(3-2*cl(t)); out=lambda t:1-(1-cl(t))**3; expo=lambda t:1-2**(-10*cl(t)) if t<1 else 1.
IDX={}
for f in glob.glob(P+'/clips/*.mp4'):
    n=os.path.basename(f)[:-4]; IDX[n]=f; (n.endswith('mate') or IDX.__setitem__(n.rsplit('_',1)[-1],f))
class Clip:
    """Lee en orden y a la medida; guarda solo el último cuadro."""
    def __init__(s,n,t,w,h,fo,vel,zo=1):
        s.f=IDX[n]; p=subprocess.run(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=width,height,nb_frames','-of','csv=p=0',s.f],capture_output=True,text=True).stdout.strip().split(','); W,H,s.N=int(p[0]),int(p[1]),int(p[2]); k=max(w/W,h/H)*zo; a,b=math.ceil(W*k),math.ceil(H*k); x=int((a-w)*fo[0]); y=int((b-h)*fo[1]); s.w,s.h=w,h; t0=min(t,max(0,s.N/24-.2)); s.vel=vel
        s.p=subprocess.Popen(['ffmpeg','-v','error','-loglevel','quiet','-ss',f'{t0:.3f}','-i',s.f,'-vf',f'scale={a}:{b}:flags=lanczos,crop={w}:{h}:{x}:{y}'+(',unsharp=7:7:0.9' if k>1.35 else ''),'-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE); s.i=-1; s.im=None
    def __call__(s,k):
        k=int(k*s.vel)
        while s.i<k:
            b=s.p.stdout.read(s.w*s.h*3)
            if len(b)<s.w*s.h*3: break
            s.im=np.frombuffer(b,np.uint8).reshape(s.h,s.w,3); s.i+=1
        return s.im
    def fin(s): s.p.stdout.close(); s.p.kill(); s.p.wait()
@lru_cache(None)
def fnt(peso,px): return ImageFont.truetype(f'{B}/fonts/Montserrat-{peso}.ttf',px)
@lru_cache(None)
def letra(txt,px,peso='Bold',col=(255,255,255),tr=-.035):
    f=fnt(peso,px); x=0; P=[]
    for ch in txt: P.append(x); x+=f.getlength(ch)+px*tr
    w=int(x+px*.3); h=int(px*1.35); im=Image.new('L',(w,h),0); d=ImageDraw.Draw(im)
    for ch,a in zip(txt,P): d.text((a+px*.1,px*.08),ch,font=f,fill=255)
    a=np.array(im); return a,np.float32(col[::-1]),x-px*tr
def pon(f,al,col,cx,cy,op=1.,sombra=0.,bl=0.,esc=1.):
    """pega una letra (alfa) centrada en cx,cy con sombra suave"""
    if bl>.3 or esc!=1:
        m=int(bl*2+2); al=cv2.copyMakeBorder(al,m,m,m,m,cv2.BORDER_CONSTANT)
        if esc!=1: al=cv2.resize(al,None,fx=esc,fy=esc,interpolation=cv2.INTER_AREA if esc<1 else cv2.INTER_LINEAR)
        if bl>.3: al=cv2.GaussianBlur(al,(0,0),bl)
    h,w=al.shape; H,W=f.shape[:2]
    if sombra:
        s=max(2,h*.10); m=int(s*3); sh=cv2.GaussianBlur(cv2.copyMakeBorder(al,m,m,m,m,cv2.BORDER_CONSTANT),(0,0),s); _mez(f,sh.astype(np.float32)/255*sombra*op,np.float32([0,0,0]),int(cx-w/2-m),int(cy-h/2-m+h*.03))
    _mez(f,al.astype(np.float32)/255*op,col,int(round(cx-w/2)),int(round(cy-h/2)))
def _mez(f,a,col,x,y):
    H,W=f.shape[:2]; h,w=a.shape[:2]; x0,y0,x1,y1=max(0,x),max(0,y),min(W,x+w),min(H,y+h)
    if x1<=x0 or y1<=y0: return
    a=a[y0-y:y1-y,x0-x:x1-x,None]; c=col if col.ndim==1 else col[y0-y:y1-y,x0-x:x1-x]; f[y0:y1,x0:x1]=(f[y0:y1,x0:x1]*(1-a)+c*a).astype(np.uint8)
OPTICA={'foto','full','rejilla','panel','muro','fila','fila_morada','rafaga_caras','tiles','tri','letras','rafaga'}      # escenas de metraje a cuadro completo: llevan óptica de lente
OPTICA_PLACA={'sellos','estado','turno'}      # evidencia: solo cuando va sobre una placa fotografiada (q['placa'] / q['mano']); 'turno' apaga q['optica'] solo al llegar a la tarjeta de cierre
ESCENAS={}      # nombre -> fn(s,q,g,n) -> cuadro BGR uint8 de s.H x s.W   (ver MOTOR.md)
TEXTOS={}       # tipo   -> fn(s,f,x,F) dibuja sobre f (en sitio)
def carga_modulos():
    import importlib.util
    for p in sorted(glob.glob(B+'/escenas/*.py')):
        sp=importlib.util.spec_from_file_location('escenas_'+os.path.basename(p)[:-3],p); m=importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
        ESCENAS.update(getattr(m,'ESCENAS',{})); TEXTOS.update(getattr(m,'TEXTOS',{}))
def camara_stock(s,q,g,n):
    """avance con curva y mano para las tomas en video de 'full': (u 0..1, dx, dy en fracción del cuadro)"""
    ru=ESCENAS['foto'].__globals__['_ruido']; r=s.memo(('mano_full',id(q),n),lambda:[np.clip(ru(n*7+j,n,17)*.0009+ru(n*7+j+3,n,6.5)*.00018,-.002,.002) for j in range(2)]); t=g/max(1,n-1); k={'sale':2.4,'suave':1.2}.get(q.get('curva','sale'),2.4); u=(1-math.exp(-k*t))/(1-math.exp(-k)); u=.72+.28*u if n<=8 else u; i=min(g,n-1)
    return u,float(r[0][i]),float(r[1][i])
class Filme:
    def __init__(s,W,H,G):
        s.W,s.H,s.V=W,H,H>W; s.U=min(W,H); s.G=G; s.N=G['N']; yy,xx=np.mgrid[0:H,0:W].astype(np.float32); r=np.sqrt(((xx-W/2)/(W*.62))**2+((yy-H/2)/(H*.62))**2); s.vi=np.clip(1.02-.30*np.clip(r-.35,0,None)**1.6,0,1); s.vi3=cv2.merge([(s.vi*255).astype(np.uint8)]*3)
        rb=np.sqrt(((xx-W/2)/max(W,H)*1.6)**2+((yy-H*.46)/max(W,H)*1.6)**2); b=250-58*np.clip(rb,0,1.3)**1.6; g=np.random.default_rng(1).normal(0,1.5,(H,W)).astype(np.float32); s.bl=np.clip(np.dstack([b+g+1,b+g-2,b+g+1]),0,255).astype(np.uint8); s.ng=np.zeros((H,W,3),np.uint8)
        s.gr=[np.clip(cv2.GaussianBlur(np.random.default_rng(50+k).normal(0,1,(H,W)).astype(np.float32),(0,0),.75)*11+128,0,255).astype(np.uint8) for k in range(6)]; s.gr=[cv2.merge([x]*3) for x in s.gr]; om=np.clip((np.sqrt(((xx-W/2)/(W/2))**2+((yy-H/2)/(H/2))**2)/1.414-.55)/.45,0,1)**1.4; s.opm=cv2.merge([(om*255).astype(np.uint8)]*3); s.opn=255-s.opm; s.ab={}; s.own={}; s.exp={}; s.cache={}; s.prev=None; s.prevF=-9; s.mate=None
        x=np.linspace(0,1,256); s.curva=np.clip((.000+.980*x)*255,0,255).astype(np.uint8)   # negros levantados y luces contenidas, medido en la referencia (tarjeta negra = 0, p1 de las tomas 3–11; mesa blanca ≈ 235–250)
    def memo(s,k,fn):
        """guarda cosas caras (texturas, máscaras) por clave"""
        if k not in s.cache: s.cache[k]=fn()
        return s.cache[k]
    def clip(s,q,key,w,h):
        k=(id(q),key)
        if k not in s.ab: s.own[k]=getattr(s,'act',None)
        if k not in s.ab: s.ab[k]=Clip(str(q['c']),q.get('t',0),w,h,q.get('fv' if s.V else 'fo',q.get('fo',(.5,.5))),q.get('vel',1),q.get('zov',q.get('zo',1)) if s.V else q.get('zo',1))
        return s.ab[k]
    def cierra(s,q):
        for k in [k for k in s.ab if k[0]==id(q)]: s.ab.pop(k).fin()
    def cierra_de(s,i):
        """cierra todas las tomas que abrió el plano i (también las que abren por dentro las escenas de los agentes)"""
        for k in [k for k in s.ab if s.own.get(k)==i]: s.ab.pop(k).fin(); s.own.pop(k,None)
    def look(s,q,im,key=0):
        k=(id(q),key)
        if k not in s.exp:
            m=cv2.cvtColor(cv2.resize(im,(96,54)),cv2.COLOR_BGR2GRAY).mean()/255; t=q.get('luz',.40); g=cl(math.log(t)/math.log(cl(m,.04,.9)),.50,1.35); x=np.linspace(0,1,256)**g; x=x+.07*np.sin((x-.5)*2*math.pi)*(1 if g>.75 else .4); x=.022+x*.955; W=q.get('temp',.018); s.exp[k]=np.dstack([np.clip((x-W*x*(1-x)*4)*255,0,255),np.clip(x*255,0,255),np.clip((x+W*x*(1-x)*4)*255,0,255)]).astype(np.uint8)
        im=cv2.LUT(im,s.exp[k]); st=q.get('sat',1.32)
        if q.get('look')=='bn': st=0
        if st!=1: g=cv2.cvtColor(cv2.cvtColor(im,cv2.COLOR_BGR2GRAY),cv2.COLOR_GRAY2BGR); im=cv2.addWeighted(im,st,g,1-st,0)
        return im
    def cam(s,im,z,px=0,py=0,rot=0):
        h,w=im.shape[:2]; M=cv2.getRotationMatrix2D((w/2,h/2),rot,z); M[0,2]+=px*w; M[1,2]+=py*h; return cv2.warpAffine(im,M,(w,h),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    # ── escenas ──
    def full(s,q,g,n):
        im=s.look(q,s.clip(q,0,s.W,s.H)(g)); z0,z1=q.get('z',(1.03,1.08)); u=g/max(1,n-1); m=.0011; mx,my=m*math.sin(g*.21+n),m*math.cos(g*.17+n)
        if q.get('curva','sale')!='lineal': u,mx,my=camara_stock(s,q,g,n)      # 'sale' (omisión): el zoom arranca con velocidad y se asienta; mano sin periodo
        if q.get('con'): k_=('con',q['con'],q.get('piv',.45)); s.memo_con=getattr(s,'memo_con',{}); s.memo_con.setdefault(k_,np.clip((np.arange(256)/255-k_[2])*k_[1]+k_[2],0,1).__mul__(255).astype(np.uint8)); im=cv2.LUT(im,s.memo_con[k_])   # contraste duro (siluetas)
        if q.get('bl'): d=max(2,int(q.get('bl')*s.U)); im=cv2.resize(cv2.GaussianBlur(cv2.resize(im,(s.W//4,s.H//4),interpolation=cv2.INTER_AREA),(0,0),d/4),(s.W,s.H),interpolation=cv2.INTER_CUBIC)   # fuera de foco: cede el cuadro al dato
        cam=(z0+(z1-z0)*u,mx+q.get('px',0)*(u-.5),my+q.get('py',0)*(u-.5))
        if q.get('_m'):
            mt=cv2.GaussianBlur(s.clip(q['_m'],0,s.W,s.H)(g)[...,0],(0,0),2)
            if q.get('sel'): a=mt.astype(np.float32)[...,None]/255; bn=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY)[...,None].astype(np.float32)*q.get('fon',.86)+12; im=(im*a+bn*(1-a)).astype(np.uint8)
            s.mate=s.cam(mt,*cam).astype(np.float32)/255          # mate del sujeto ya con la cámara aplicada: lo usa el texto «detrás»
        im=s.cam(im,*cam)
        if q.get('tinte') or q.get('de'): import tintes; im=tintes.aplica(s,im,q,g,None if s.mate is None else (s.mate*255).astype(np.uint8))
        return cv2.multiply(im,s.vi3,scale=1/255)
    def fondo(s,q): return (s.bl if q.get('bg','b')=='b' else s.ng).copy()
    def foto(s,f,q,key,c,g,cx,cy,w,h,rot=0,op=1.,marco=None,bl=0):
        """una ventana con borde blanco y sombra"""
        w,h=int(w),int(h); k=s.exp.setdefault(('tam',id(q),key),(int(w*1.12)//2*2,int(h*1.12)//2*2)); im=cv2.resize(s.look({'luz':.45,**c},s.clip(c,key,*k)(g),key),(w,h),interpolation=cv2.INTER_AREA); m=marco if marco is not None else max(2,int(s.U*.005)); im=cv2.copyMakeBorder(im,m,m,m,m,cv2.BORDER_CONSTANT,value=(250,250,250)) if m else im; h,w=im.shape[:2]; p=int(s.U*.05); al=cv2.copyMakeBorder(np.full((h,w),255,np.uint8),p,p,p,p,cv2.BORDER_CONSTANT); sh=cv2.resize(cv2.GaussianBlur(cv2.resize(al,None,fx=.25,fy=.25),(0,0),s.U*.016/4),(al.shape[1],al.shape[0]))
        if rot: M=cv2.getRotationMatrix2D((al.shape[1]/2,al.shape[0]/2),rot,1); im=cv2.warpAffine(cv2.copyMakeBorder(im,p,p,p,p,cv2.BORDER_REPLICATE),M,(al.shape[1],al.shape[0]),flags=1,borderMode=1); al=cv2.warpAffine(al,M,(al.shape[1],al.shape[0]),flags=1); sh=cv2.warpAffine(sh,M,(al.shape[1],al.shape[0]))
        else: im=cv2.copyMakeBorder(im,p,p,p,p,cv2.BORDER_REPLICATE)
        if bl>.4: im=cv2.GaussianBlur(im,(0,0),bl); al=cv2.GaussianBlur(al,(0,0),bl)
        x,y=int(cx-al.shape[1]/2),int(cy-al.shape[0]/2); _mez(f,sh.astype(np.float32)/255*.38*op,np.float32([20,16,14]),x+int(s.U*.004),y+int(s.U*.014)); _mez(f,al.astype(np.float32)/255*op,im.astype(np.float32),x,y)
    def win(s,q,g,n):
        f=s.fondo(q); e=expo((g+2)/9); u=g/n; w=s.W*(q.get('wv',.62) if s.V else q.get('w',.36))*(.90+.10*e)*(1+.05*u); h=w*(q.get('av',.80) if s.V else .60); s.foto(f,q,0,q['m'][0],g,s.W/2,s.H*.5,w,h,marco=q.get('marco'),rot=q.get('rot',0)*(1-u*.4),bl=8*(1-e)); return f
    def floats(s,q,g,n):
        f=s.fondo(q); P=q['pv'] if s.V else q['p']
        for j,(c,(x,y,w,d)) in enumerate(zip(q['m'],P)):
            t=g-q.get('paso',6)*j
            if t<0: continue
            e=expo((t+1)/8); r=(j*37%9-4)*.8*q.get('giro',1); w=w*s.W*(1+.045*g/n*d); s.foto(f,q,j,c,t,s.W*(.5+(x-.5)*(1.10-.10*e+.03*g/n*d)),s.H*(.5+(y-.5)*(1.10-.10*e+.03*g/n*d)),w*(.86+.14*e),w*.66*(.86+.14*e),rot=r,op=min(1,(t+1)/3),bl=6*(1-e))
        return f
    def tiles(s,q,g,n):
        """la imagen llega partida en losetas: cada una salta de otra toma (o blanco) a la principal"""
        W,H=s.W,s.H; base=s.look(q['m'][0],s.clip(q['m'][0],0,W,H)(g)); f=s.cam(base,1.03+.05*g/n); C,F=(3,5) if s.V else (4,3); r=np.random.default_rng(q.get('sem',3)); o=r.permutation(C*F); otros=[s.look(c,s.clip(c,1+j,W,H)(g)) for j,c in enumerate(q['m'][1:])] if g<q.get('fin',26) else []
        for k in range(C*F):
            x0,x1,y0,y1=W*(k%C)//C,W*(k%C+1)//C,H*(k//C)//F,H*(k//C+1)//F; a=int(q.get('a0',5)+o[k]*q.get('paso',1.5))
            if g<a:
                j=(k*7+g//5)%(len(otros)+(1 if k%C in(0,C-1) else 0)); f[y0:y1,x0:x1]=otros[j][y0:y1,x0:x1] if j<len(otros) else s.bl[y0:y1,x0:x1]
            elif g<a+2: f[y0:y1,x0:x1]=cv2.convertScaleAbs(f[y0:y1,x0:x1],alpha=1.5,beta=70)
            if g<a+7: cv2.rectangle(f,(x0,y0),(x1,y1),(235,235,235) if g<a else (30,30,30),1)
        return cv2.multiply(f,s.vi3,scale=1/255)
    def tri(s,q,g,n):
        W,H=s.W,s.H; f=np.zeros((H,W,3),np.uint8); K=len(q['m']); e=[expo((g-3*j+1)/9) for j in range(K)]
        for j,c in enumerate(q['m']):
            im=s.cam(s.look(c,s.clip(c,j,W,H)(g)),1.05+.05*g/n); k=.10
            if s.V: a=lambda t:[(0,H*(t/K)+W*k*(t%K>0)),(W,H*(t/K)-W*k*(t%K>0))]; p=a(j)+a(j+1)[::-1]; d=(W*(1-e[j])*(1 if j%2 else -1),0)
            else: a=lambda t:[(W*(t/K)+H*k*(t%K>0),0),(W*(t/K)-H*k*(t%K>0),H)]; p=a(j)+a(j+1)[::-1]; d=(0,H*(1-e[j])*(1 if j%2 else -1))
            P=np.int32([(x+d[0],y+d[1]) for x,y in p]); m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[P],255,cv2.LINE_AA); im=np.roll(im,(int(d[1]),int(d[0])),(0,1)); cv2.copyTo(im,m,f); cv2.polylines(f,[P],True,(12,12,12),max(3,s.U//160),cv2.LINE_AA)
        return cv2.multiply(f,s.vi3,scale=1/255)
    def muro(s,q,g,n):
        """pared de ventanas que se aleja"""
        W,H=s.W,s.H; f=s.fondo(q); C,F=(5,9) if s.V else (7,7); e=out((g+1)/(n*.75)); z=q.get('z0',3.1)*(1-e)+1.0*e; cw=W/(C-1.2); ch=cw*(.62 if not s.V else .78); w,h=int(cw*.93),int(ch*.93); K=len(q['m']); I=[s.look({'luz':.42,**c},s.clip(c,j,int(w*1.5)//2*2,int(h*1.5)//2*2)(g),j) for j,c in enumerate(q['m'])]; el={}
        for a in range(F):
            for b in range(C):
                x=W/2+(b-(C-1)/2)*cw*z+math.sin(a*2.1)*cw*.10*z; y=H/2+(a-(F-1)/2)*ch*z; ww,hh=int(w*z),int(h*z); x0,y0=int(x-ww/2),int(y-hh/2)
                if x0>=W or y0>=H or x0+ww<=0 or y0+hh<=0: continue
                j=(b*3+a*5)%K
                if j not in el: el[j]=cv2.resize(I[j],(ww,hh),interpolation=cv2.INTER_AREA if z<1.5 else 1)
                a0,b0,a1,b1=max(0,x0),max(0,y0),min(W,x0+ww),min(H,y0+hh); f[b0:b1,a0:a1]=el[j][b0-y0:b1-y0,a0-x0:a1-x0]
        k=.30+.30*(1-e); return cv2.multiply(cv2.convertScaleAbs(f,alpha=1-k*q.get('osc',1)),s.vi3,scale=1/255)
    def tarjeta(s,q,g,n):
        f=s.fondo(q); C=_tarj(); U=s.U; e=expo((g+1)/14); ya=math.radians(-200*(1-e)+(20-30*sua(g/n))*e); pi_=math.radians(-13+8*g/n); ro=math.radians(-7+4*g/n); esc=U*q.get('esc',.60)*(.7+.3*e)*(1+.05*g/n); cx,cy=s.W*.5,s.H*q.get('y',.47)+math.sin(g*.08)*U*.005
        def pr(x,y):
            y*=.631; x,y=x*math.cos(ro)-y*math.sin(ro),x*math.sin(ro)+y*math.cos(ro); x,z=x*math.cos(ya),-x*math.sin(ya); y,z=y*math.cos(pi_)-z*math.sin(pi_),y*math.sin(pi_)+z*math.cos(pi_); w=3/(3+z); return cx+x*w*esc,cy+y*w*esc
        Q=np.float32([pr(*p) for p in ((-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5))]); im=C.copy(); xs=np.arange(1100,dtype=np.float32)[None]; ys=np.arange(694,dtype=np.float32)[:,None]; at=(g-4)/n*1900-250
        if math.cos(ya)<0: im[...,:3]=(im[:,::-1,:3]*.6).astype(np.uint8); im[86:210,:,:3]=22
        im[...,:3]=np.clip(im[...,:3]*(.78+.22*abs(math.cos(ya)))+(np.exp(-((xs+ys*.55-at)/110)**2)*80+np.exp(-((xs+ys*.55-at-260)/34)**2)*44)[...,None],0,255); M=cv2.getPerspectiveTransform(np.float32([[0,0],[1100,0],[1100,694],[0,694]]),Q); so=cv2.warpPerspective(C[...,3],np.float32([[1,0,U*.012],[0,1,U*.075],[0,0,1]])@M,(s.W,s.H)); so=cv2.resize(cv2.GaussianBlur(cv2.resize(so,(s.W//4,s.H//4)),(0,0),U*.03/4),(s.W,s.H)).astype(np.float32)[...,None]/255; f=(f*(1-so*.42)).astype(np.uint8); w=cv2.warpPerspective(im,M,(s.W,s.H),flags=cv2.INTER_AREA); a=w[...,3:].astype(np.float32)/255; f=(f*(1-a)+w[...,:3]*a).astype(np.uint8); return f
    def nada(s,q,g,n): return s.fondo(q)
    # ── texto ──
    def lados(s,f,x,g):
        px=int(s.U*(x.get('pxv',.10) if s.V else x.get('pxh',.062)))
        for j,w in enumerate(x['lados']):
            a=g-x['s']-(2,9)[j]
            if a<0 or not w: continue
            l=letra(w,px,'Bold',(255,255,255) if x.get('cla') else (26,26,28)); u=cl((a+1)/4); cx,cy=(s.W*.5,s.H*x.get('yy',(.335,.665))[j]) if s.V else (s.W*x.get('xx',(.19,.81))[j],s.H*.5); pon(f,l[0],l[1],cx+(1-u)*(j*2-1)*-20,cy,op=u,bl=px*.1*(1-u))
    def sub(s,f,x,g):
        if x.get('lados'): return s.lados(f,x,g)
        """línea mínima centrada: las palabras nacen en su sitio final"""
        px=int(s.U*x.get('px',.066 if s.V else .050)); osc=x.get('osc'); col=(26,26,28) if osc else (255,255,255); W=x['w']; L=[]; ren=[[]]; anc=s.W*(.84 if s.V else .8); esp=px*.24; al=0
        for w in W:
            l=letra(w,px,x.get('peso','Bold'),col)
            if al+l[2]>anc and ren[-1]: ren.append([]); al=0
            ren[-1].append(l); al+=l[2]+esp
        y0=s.H*x.get('y',.5)-(len(ren)-1)*px*.55; k=0; sale=x['e']-g
        for r in ren:
            t=sum(l[2] for l in r)+esp*(len(r)-1); X=s.W/2-t/2
            for l in r:
                a=g-x['s']-x['k'][k]; k+=1
                if a>=0: u=cl((a+1)/3); pon(f,l[0],l[1],X+l[2]/2,y0,op=u*(1 if sale>1 else .55),sombra=0 if osc else .55,bl=px*.10*(1-u))
                X+=l[2]+esp
            y0+=px*1.12
    def big(s,f,x,g):
        """bloque grande y apretado, solo para dos o tres frases del video"""
        px=int(s.W*x.get('pv',.15) if s.V else s.H*x.get('ph',.135)); lad=x.get('lado','d'); R=x['r']; T=[int(px*z[1]) if isinstance(z,tuple) else px for z in R]; sep=[(T[j]+T[j+1])/2*(.86 if T[j]==T[j+1] else .80) for j in range(len(T)-1)]+[0]; y=s.H*(x.get('yv',.66) if s.V else x.get('yh',.5))-sum(sep)/2; k=0; nr=0; col=x.get('col',(255,255,255)); osc=x.get('osc')
        for r in R:
            p=int(px*r[1]) if isinstance(r,tuple) else px; tx=r[0] if isinstance(r,tuple) else r; L=[letra(w,p,'ExtraBold',(26,26,28) if osc else col,-.05) for w in tx.split()]; esp=p*.20; t=sum(l[2] for l in L)+esp*(len(L)-1); X=(s.W*.5-t/2) if s.V or lad=='c' else (s.W*.93-t if lad=='d' else s.W*.07)
            for l in L:
                a=g-x['s']-x.get('paso',5)*k; k+=1
                if a>=0: u=cl((a+1)/4); pon(f,l[0],l[1],X+l[2]/2,y,op=u*(1 if x['e']-g>1 else .5),sombra=0 if osc else .40,bl=p*.12*(1-u))
                X+=l[2]+esp
            y+=sep[nr]; nr+=1
    def crudo(s,i,g):
        q=s.G['S'][i]; s.act=i; s.actg=g; e=q['ev'] if s.V and q.get('ev') else q['e']; return (ESCENAS[e](s,q,g,q['n']) if e in ESCENAS else getattr(s,e)(q,g,q['n']))
    def limpio(s,F):
        """escena + texto, sin transición ni acabado"""
        S=s.G['S']; i=max(j for j in range(len(S)) if S[j]['s']<=F); q=S[i]; s.mate=None; f=cv2.LUT(s.crudo(i,F-q['s']),s.curva) if not q.get('sin_curva') else s.crudo(i,F-q['s']).copy()
        for x in s.G['X']:
            if x['s']<=F<x['e']:
                t=x.get('tipo') or ('big' if x.get('r') else 'lados' if x.get('lados') else 'sub'); TEXTOS[t](s,f,x,F) if t in TEXTOS else getattr(s,t)(f,x,F)
        return f,q,F-q['s']
    def anterior(s,F):
        """último cuadro limpio de la escena que sale (para transiciones que lo mezclan)"""
        k=('ant',F)
        if k not in s.cache:
            for z in [z for z in s.cache if isinstance(z,tuple) and z and z[0]=='ant']: s.cache.pop(z)          # solo se guarda el del corte en curso
            s.cache[k]=s.prev if (s.prevF==F-1 and s.prev is not None) else (s.limpio(F-1)[0] if F>0 else None)
        return s.cache[k]
    def cuadro(s,F):
        import trans
        f,q,g=s.limpio(F); ant=s.anterior(F-g) if (g<8 and q.get('tr')) else None; lim=f
        f=trans.aplica(s,f,q,g,ant)
        s.prev,s.prevF=lim,F
        return s.final(f,F,q)
    def final(s,f,F,q=None):
        """halo en las luces, óptica (orillas suaves, solo en tomas), suavidad y grano. Medido en la referencia: el centro queda limpio y la
        esquina pierde nitidez (esquina/centro ≈ .35); tarjeta negra = 0 sin grano; en tarjeta blanca el ruido es ≈ .6."""
        p=cv2.resize(f,(s.W//4,s.H//4),interpolation=cv2.INTER_AREA); m=float(p.mean()); t=1. if (q or {}).get('_papel') else cl((m-105)/75)      # _papel: fondo claro de compo.py
        h=cv2.GaussianBlur(cv2.subtract(p,np.full_like(p,150)),(0,0),s.U*.014/4); h=cv2.resize(h,(s.W,s.H)); k=np.float32([.16,.22,.34])*(1-t)+np.float32([.07,.07,.07])*t
        h=(h*k).astype(np.uint8); f=cv2.add(f,h)
        op=(q or {}).get('optica', (q or {}).get('e') in OPTICA or ((q or {}).get('e') in OPTICA_PLACA and bool(q.get('placa') or q.get('mano'))))
        if op:
            b=cv2.GaussianBlur(f,(0,0),s.W*.0034*(op if isinstance(op,(int,float)) and not isinstance(op,bool) else 1)); f=cv2.add(cv2.multiply(f,s.opn,scale=1/255),cv2.multiply(b,s.opm,scale=1/255))
        f=cv2.GaussianBlur(f,(0,0),.55*s.U/1080); gk=(.30*(1-t)+.10*t)*cl((m-6)/18)
        if gk>.01: f=cv2.addWeighted(f,1,s.gr[(F//1)%6],gk,-128*gk)
        return f
@lru_cache(None)
def _tarj():
    w,h=1100,694; a,b=np.float32([224,59,150]),np.float32([140,15,74]); yy,xx=np.mgrid[0:h,0:w].astype(np.float32); t=np.clip(xx/w*.7+yy/h*.5,0,1)[...,None]; c=np.clip(a*(1-t)+b*t+np.random.default_rng(2).normal(0,2.2,(h,w,1)),0,255).astype(np.uint8); cv2.rectangle(c,(96,262),(236,366),(126,196,226),-1,cv2.LINE_AA)
    for q in ((96,297,142,297),(96,331,142,331),(190,297,236,297),(190,331,236,331),(142,262,142,366),(190,262,190,366)): cv2.line(c,q[:2],q[2:],(60,110,140),3,cv2.LINE_AA)
    for z in (22,40,58): cv2.ellipse(c,(266,314),(z,z),0,-42,42,(244,226,236),6,cv2.LINE_AA)
    al=np.zeros((h,w),np.uint8); r=54; cv2.rectangle(al,(r,0),(w-r,h),255,-1); cv2.rectangle(al,(0,r),(w,h-r),255,-1); [cv2.circle(al,z,r,255,-1,cv2.LINE_AA) for z in ((r,r),(w-r,r),(r,h-r),(w-r,h-r))]; return np.dstack([c,al])
# ── guion: se escribe en golpes (12 cuadros) ──
class Guion:
    def __init__(s): s.F=0; s.S=[]; s.X=[]
    def p(s,b,txt,planos,**k):
        """b golpes; txt: subtítulo; planos: lista de escenas, cada una con 'd' (peso) o reparto parejo"""
        n=round(b*12); a=s.F; D=[q.get('d',1) for q in planos]; T=sum(D); c=0
        for q,d in zip(planos,D): x=a+round(n*c/T); c+=d; q=dict(q); q['s']=x; q['n']=a+round(n*c/T)-x; q.setdefault('e','full'); s.S.append(q)
        if txt: w=txt.split(); h=k.pop('paso',4); s.X.append({'s':a+k.pop('de',0),'e':a+n,'w':w,'k':[h*i for i in range(len(w))],**k})
        s.F=a+n; return a,a+n
    def g(s,a,b,r,**k): s.X.append({'s':a,'e':b,'r':r,**k})
    def fin(s):
        for i,q in enumerate(s.S):
            if i+1<len(s.S) and s.S[i+1].get('tr')=='quema': q['qm']=1
            if (q.get('sel') or q.get('mate')) and 'c' in q: q['_m']={**{k:q[k] for k in ('t','fo','fv','vel') if k in q},'c':str(q['c'])+'_mate'}
        return {'S':s.S,'X':s.X,'N':s.F}
def hoja(G,fs,out,W,H,cols,w):
    carga_modulos(); f=Filme(W,H,G); o=[]; ult=None
    for F in sorted(fs):
        im=f.cuadro(F); im=cv2.resize(im,(w,int(w*H/W)),interpolation=cv2.INTER_AREA); cv2.putText(im,str(F),(3,12),0,.38,(0,200,255),1,cv2.LINE_AA); o.append(im)
        i=max(j for j in range(len(G['S'])) if G['S'][j]['s']<=F); 
        for j in range(i): f.cierra_de(j)
    while len(o)%cols: o.append(o[0]*0)
    cv2.imwrite(out,np.vstack([np.hstack(o[i:i+cols]) for i in range(0,len(o),cols)]))
def rinde(G,out,W,H,a,b):
    carga_modulos(); f=Filme(W,H,G); p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','24','-i','-','-c:v','libx264','-crf','14','-preset','veryfast','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
    for F in range(a,b):
        p.stdin.write(f.cuadro(F).tobytes())
        for i,q in enumerate(G['S']):
            if q['s']+q['n']==F+1: f.cierra_de(i)
        if F%100==0: print(F,flush=True)
    p.stdin.close(); p.wait()
