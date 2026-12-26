import cv2,numpy as np,os
os.environ['OPENCV_IO_ENABLE_OPENEXR']='1'
def lee(p): return cv2.imread(p,cv2.IMREAD_UNCHANGED)[:,:,:3].astype(np.float32)
def acabado(x,seed=0,exp=1.,halo=.5,grano=1.,vin=.42,sombra=(.0010,.0010,.0011),ab=1.0,techo=.92):
    """lineal BGR -> 8 bits. R19-R21 halo corto, R22-R23 fondo casi neutro, R06 casi nada toca el blanco, R37 sombras neutras."""
    x=x*exp; h,w=x.shape[:2]; q=cv2.resize(np.clip(x,0,6),(w//4,h//4),interpolation=cv2.INTER_AREA)
    lum=np.clip(q.max(2,keepdims=True)-.45,0,None)/(q.max(2,keepdims=True)+1e-4)*q
    g=cv2.GaussianBlur(lum,(0,0),w/4*.005)*.55+cv2.GaussianBlur(lum,(0,0),w/4*.02)*.10+cv2.GaussianBlur(lum,(0,0),w/4*.07)*.03
    x=x+cv2.resize(g,(w,h))*np.array([.45,.70,1.25],np.float32)*halo
    if ab:
        for c,s in((2,1+ab/w),(0,1-ab/w)): x[:,:,c]=cv2.warpAffine(x[:,:,c],np.float32([[s,0,w/2*(1-s)],[0,s,h/2*(1-s)]]),(w,h),borderMode=cv2.BORDER_REFLECT)
    yy,xx=np.meshgrid(np.linspace(-1,1,h,dtype=np.float32),np.linspace(-1,1,w,dtype=np.float32),indexing='ij')
    x*=(1-vin*np.clip((xx**2*.75+yy**2*.6),0,1.2)**1.3)[...,None]
    l=x.mean(2,keepdims=True); x=x*np.clip((l+.003)/(l+.020),0,1)**.7+np.array(sombra,np.float32)
    m=x.max(2,keepdims=True); k=.30; mc=np.where(m<k,m,k+(techo-k)*(1-np.exp(-(m-k)/(techo-k)*.62))); x=x*(mc/np.maximum(m,1e-6))     # hombro sobre el canal mayor: el matiz no cambia
    t=np.clip((m-1.6)/5,0,.30); x=x*(1-t)+mc*t*np.array([.24,.72,1.],np.float32)                                              # solo lo muy caliente vira a #fed57d
    y=np.clip(x,0,1)**(1/2.2)
    r=np.random.default_rng(seed); n=cv2.GaussianBlur(cv2.resize(r.standard_normal((h*2//3,w*2//3)).astype(np.float32),(w,h),interpolation=cv2.INTER_LINEAR),(0,0),.6)
    y+=(n*.018*grano*(1.1-y.mean(2)))[...,None]
    return (np.clip(y,0,1)*255+.5).astype(np.uint8)
