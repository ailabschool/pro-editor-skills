import sys,os,time,cv2,numpy as np
from escena import *; import tubo, acabado, json
for _d in('tex','plates','out'): os.makedirs(_d,exist_ok=True)      # en la carpeta de trabajo
if os.path.exists('dilema.json'): tubo.TEXTOS.update(json.load(open('dilema.json',encoding='utf-8'))['textos'])
def tex(t,n,seed=0): cv2.imwrite(f'tex/{n}.hdr',np.clip(t.luz(seed),0,None)[:,:,::-1].astype(np.float32)); return f'tex/{n}.hdr'
CTX={}
def luces(k=1.,c=1.,mu=1.,re=1.):
    area('llave',(-8,-7,13),(.5,0,2.5),3.5,3.5,1500*k,(1,.60,.29)); area('contra',(8,10.5,12),(0,1,4),8,3,1500*c,(.42,.72,.50)); area('ras',(-14,1,4.5),(0,0,3),1.2,5,420*re,(1,.42,.13))
    area('muro2',(13,10.5,.6),(13,13,7),7,.8,300*mu,(1,.42,.14))
def base(t='examen',f=1.3,foc=None,pal=0,fl=1.5,mb=True,vent=.5,**l):
    limpia(); m,F=mueble(pal); pantalla(FACE,0,0,.10,vidrio(t,f)); mat_focos(F,foc or (lambda L,k:1.),fl)
    if mb: cuarto(m,vent=vent)
    luces(**l); CTX.update(F=F); return m,F
def t1():
    m,F=base(tex(tubo.examen(),'t1'),k=.26,c=.6,re=.35,vent=.75); tarjeta(Matrix.Translation((-9.6,-3.9,.012))@Matrix.Rotation(.5,4,'Z'),m); lampara(9.3,2.6,0,m,2.9,26); area('lp',(8.9,2.4,2.6),(8.4,1.5,0),.5,.5,140,(1,.55,.22)); lampara(-12.5,8.5,0,m,.4,26); area('lp2',(-12.1,8.6,2.6),(-12,8.5,0),.5,.5,140,(1,.55,.22)); camara((-8.2,-19.5,7.6),(.55,1.2,3.25),46,2.2,(0,-.2,3.4))
def t2():
    base(tex(tubo.examen(sel='A',nA=30,nB=12),'t2'),k=.07,c=.35,re=.15,mu=.3,vent=.35); camara((-4.6,-6.6,4.2),(-.1,-.2,3.42),52,2.0,(.1,-.35,3.5),4)
def t3():
    base(tex(tubo.examen(),'t3'),k=.5,c=.7,re=.6,pal=0,foc=lambda L,k:.42); camara((-2.6,-9.2,5.6),(.05,-1.7,1.95),66,2.0,(0,-2.1,2.3),-2)
def t4():
    base(tex(tubo.examen(sel='A'),'t4'),k=.07,c=.4,re=.15,vent=.35,foc=lambda L,k:1. if L=='A' else .0); camara((-9.4,-4.2,4.3),(-4.25,-.05,3.35),62,1.8,(-4.35,-.3,3.42),-3)
def t5():
    base(tex(tubo.ficha(),'t5'),k=.07,c=.35,re=.15,mu=.3,vent=.35,pal=-24,foc=lambda L,k:1. if L=='A' else .0); camara((3.6,-7.4,4.6),(.05,-.2,3.40),52,2.4,(-.3,-.3,3.45),-3)
def t6():
    base(tex(tubo.esquema('B'),'t6'),k=.08,c=.4,re=.15,vent=.35,pal=24,foc=lambda L,k:1. if L=='B' else .03); camara((-1.6,-10.2,4.9),(1.5,-.3,3.25),50,2.6,(0,-.3,3.4),1.5)
def t7():
    limpia(); m,F=mueble(0); pantalla(FACE,0,0,.10,vidrio(tex(tubo.examen(),'t7'),1.7)); mat_focos(F,lambda L,k:.42,2.0)
    CTX.update(F=F); s=bpy.context.scene; col=D.collections.new('pup'); 
    for o in list(s.collection.objects): s.collection.objects.unlink(o); col.objects.link(o)
    apag=D.collections.new('apag'); vi=vidrio(tex(tubo.MARCO(tubo.Tubo()),'t7b'),.5); off=material('fo','3a1d0c',.25,barniz=.5)
    for o in col.objects:
        q=o.copy(); apag.objects.link(q)
        if o.name.startswith('pantalla'): q.material_slots[0].link='OBJECT'; q.material_slots[0].material=vi
        if 'lado' in o: q.material_slots[0].material=off
    con=material('con','6a5d4e',.85,bump=.35,esc=3,sucio=.45); piso=material('piso','3a1a0e',.22,barniz=.4,bump=.03); met=m['acero']
    caja('piso',Matrix(),0,60,-7.3,200,240,.4,piso,0)
    for j in range(7):
        for i in range(-3,4):
            e=D.objects.new('i',None); e.instance_type='COLLECTION'; e.instance_collection=col if (i,j)==(0,1) else apag; e.location=(i*21,j*24,0); s.collection.objects.link(e)
            for sx in(-5,5): caja('pata',Matrix(),i*21+sx,j*24+.6,-3.6,.7,4.4,7.2,m['madera'] if 0 else m['negro'],.05)
            cil('banco',Matrix(),i*21,j*24-8.5,-3.2,2.0,.7,m['naranja'],bisel=.2); cil('pie',Matrix(),i*21,j*24-8.5,-7.1,.3,4,met)
    # techo con casetones redondos y vigas
    caja('losa',Matrix(),0,60,27,200,240,1,con,0); lz=emision('cas',(1,.56,.24),9)
    for j in range(-1,8):
        caja('viga',Matrix(),0,j*24-12,23.5,200,2.4,7,con,.3)
        for i in range(-5,5):
            caja('nerv',Matrix(),i*21+10.5,j*24,24.2,1.6,24,5.6,con,.2)
            if (i+j*2)%3==0: caja('luz',Matrix(),i*21,j*24,26.3,9,11,.2,lz,0)
        for sx in(-1,1): caja('col',Matrix(),10.5+sx*52.5,j*24-12,8,5,5,32,con,.4)
    caja('fondo',Matrix(),0,168,8,200,2,40,con,0); area('fz',(10.5,150,20),(10.5,166,6),110,3,26000,(.42,.66,.50)); area('sol',(0,22,24),(0,24,0),9,9,3000,(1,.6,.3)); area('amb',(10.5,50,22),(10.5,50,0),90,120,42000,(1,.70,.38))
    lam=material('lama','3a3428',.6,sucio=.5)
    for i in range(-22,24): caja('lama',Matrix.Translation((10.5+i*4.2,164.5,8))@Matrix.Rotation(math.radians(38),4,'Z'),0,0,0,.4,4.6,40,lam,.05)
    camara((10.5,-21,14.6),(10.5,40,9.2),27,0)
def t9():
    """sala de proyeccion: el aula a media luz, vista desde atras de los operadores, con una pantalla colgada al frente. La 'pantalla' de las placas es la tela"""
    limpia(); m,F=mueble(0); pantalla(FACE,0,0,.10,vidrio(tex(tubo.examen(),'t7'),1.7)); mat_focos(F,lambda L,k:.42,2.0)
    CTX.update(F=F); s=bpy.context.scene; col=D.collections.new('pup'); 
    for o in list(s.collection.objects): s.collection.objects.unlink(o); col.objects.link(o)
    apag=D.collections.new('apag'); vi=vidrio(tex(tubo.MARCO(tubo.Tubo()),'t7b'),.5); off=material('fo','3a1d0c',.25,barniz=.5)
    for o in col.objects:
        q=o.copy(); apag.objects.link(q)
        if o.name.startswith('pantalla'): q.material_slots[0].link='OBJECT'; q.material_slots[0].material=vi; q.name='vid_apag'
        if 'lado' in o: q.material_slots[0].material=off
    con=material('con','6a5d4e',.85,bump=.35,esc=3,sucio=.45); piso=material('piso','3a1a0e',.22,barniz=.4,bump=.03); met=m['acero']
    caja('piso',Matrix(),0,60,-7.3,200,240,.4,piso,0)
    for o in col.objects:
        if o.name.startswith('pantalla'): o.name='vid_orig'
    for j in range(2,6):
        for i in range(-3,4):
            e=D.objects.new('i',None); e.instance_type='COLLECTION'; e.instance_collection=apag; e.location=(i*21,j*24,0); s.collection.objects.link(e)
            for sx in(-5,5): caja('pata',Matrix(),i*21+sx,j*24+.6,-3.6,.7,4.4,7.2,m['madera'] if 0 else m['negro'],.05)
            cil('banco',Matrix(),i*21,j*24-8.5,-3.2,2.0,.7,m['naranja'],bisel=.2); cil('pie',Matrix(),i*21,j*24-8.5,-7.1,.3,4,met)
    # techo con casetones redondos y vigas
    caja('losa',Matrix(),0,60,27,200,240,1,con,0); lz=emision('cas',(1,.56,.24),1.2)
    for j in range(-1,8):
        caja('viga',Matrix(),0,j*24-12,23.5,200,2.4,7,con,.3)
        for i in range(-5,5):
            caja('nerv',Matrix(),i*21+10.5,j*24,24.2,1.6,24,5.6,con,.2)
            if (i+j*2)%3==0: caja('luz',Matrix(),i*21,j*24,26.3,9,11,.2,lz,0)
        for sx in(-1,1): caja('col',Matrix(),10.5+sx*52.5,j*24-12,8,5,5,32,con,.4)
    caja('fondo',Matrix(),0,168,8,200,2,40,con,0); area('fz',(10.5,150,20),(10.5,166,6),110,3,5000,(.42,.66,.50)); area('sol',(0,22,24),(0,24,0),9,9,300,(1,.6,.3)); area('amb',(10.5,50,22),(10.5,50,0),90,120,11000,(1,.70,.38))
    lam=material('lama','3a3428',.6,sucio=.5)
    for i in range(-22,24): caja('lama',Matrix.Translation((10.5+i*4.2,164.5,8))@Matrix.Rotation(math.radians(38),4,'Z'),0,0,0,.4,4.6,40,lam,.05)
    tela=pantalla(plano((104,2.5),(104,21.5)),10.5,0,0,vidrio(tex(tubo.MARCO(tubo.Tubo()),'t9'),1.),sw=33.8,sh=19,bomba=0,n=2); tela.name='pantalla'
    caja('estuche',Matrix(),10.5,104,22.2,36,1.3,1.3,m['negro'],.2); caja('proy',Matrix(),10.5,60,1.4,3.4,5.4,2.4,m['negro'],.2); cil('lente',Matrix.Rotation(math.radians(90),4,'X'),10.5,-1.6,-63.0,.8,.5,emision('lz2',(1,.75,.4),40))
    camara((10.5,34,18.5),(10.5,104,10.5),35,0)
def t8():
    m,F=base(tex(tubo.examen(),'t8'),k=.16,c=.6,re=.25,foc=lambda L,k:.42,vent=.7); tarjeta(Matrix.Translation((7.2,-4.6,.012))@Matrix.Rotation(-.35,4,'Z'),m); camara((4.6,-12.2,6.3),(-.45,-.9,2.75),46,1.7,(0,-.35,3.4),0)
T=dict(t1=t1,t2=t2,t3=t3,t4=t4,t5=t5,t6=t6,t7=t7,t8=t8,t9=t9)
if __name__=='__main__':
    w,h,s=map(int,sys.argv[1:4])
    for n in sys.argv[4:]:
        t=time.time(); T[n](); ajustes(w,h,s); render(f'plates/{n}.hdr'); a=acabado.lee(f'plates/{n}.hdr'); o=acabado.acabado(a,grano=.8); cv2.imwrite(f'out/{n}.png',o); g=cv2.cvtColor(o,6); print(n,'%.0fs'%(time.time()-t),'negro<40 %.0f%% mediana %.0f luz>200 %.1f%%'%((g<40).mean()*100,np.median(g),(g>200).mean()*100),flush=True)
