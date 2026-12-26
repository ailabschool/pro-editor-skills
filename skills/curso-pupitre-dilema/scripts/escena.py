"""Pupitre de examen: mueble propio con tubo, palanca A/B y dos bancos de 42 focos (cada foco, una persona)."""
import bpy,math,random,sys,os
from mathutils import Matrix,Vector
random.seed(7); D=bpy.data
def limpia():
    bpy.ops.wm.read_factory_settings(use_empty=True)
def nodo(mat): return mat.node_tree.nodes,mat.node_tree.links
def material(n,col,rug=.5,metal=0,barniz=0,grano=0,desgaste=None,bump=0,esc=30,sucio=.35):
    m=D.materials.new(n); 
    if not m.node_tree: m.use_nodes=True
    N,L=nodo(m); b=N['Principled BSDF']; b.inputs['Roughness'].default_value=rug; b.inputs['Metallic'].default_value=metal; b.inputs['Coat Weight'].default_value=barniz; b.inputs['Coat Roughness'].default_value=.18
    c=(*[((x/255+.055)/1.055)**2.4 if x>10 else x/3295 for x in bytes.fromhex(col)],1)
    tc=N.new('ShaderNodeTexCoord'); nz=N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=1.3; nz.inputs['Detail'].default_value=9; L.new(tc.outputs['Object'],nz.inputs['Vector'])
    mx=N.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.inputs[6].default_value=c; mx.inputs[7].default_value=(*[x*(1-sucio) for x in c[:3]],1)
    r=N.new('ShaderNodeMapRange'); r.inputs[1].default_value=.42; r.inputs[2].default_value=.72; L.new(nz.outputs[0],r.inputs[0]); L.new(r.outputs[0],mx.inputs[0]); out=mx.outputs[2]
    if desgaste:
        g=N.new('ShaderNodeNewGeometry'); q=N.new('ShaderNodeMapRange'); q.inputs[1].default_value=.53; q.inputs[2].default_value=.60; L.new(g.outputs['Pointiness'],q.inputs[0])
        z=N.new('ShaderNodeTexNoise'); z.inputs['Scale'].default_value=7; z.inputs['Detail'].default_value=8; L.new(tc.outputs['Object'],z.inputs['Vector']); k=N.new('ShaderNodeMath'); k.operation='MULTIPLY'; zr=N.new('ShaderNodeMapRange'); zr.inputs[1].default_value=.45; zr.inputs[2].default_value=.6; L.new(z.outputs[0],zr.inputs[0]); L.new(zr.outputs[0],k.inputs[1]); L.new(q.outputs[0],k.inputs[0])
        w=N.new('ShaderNodeMix'); w.data_type='RGBA'; w.inputs[7].default_value=(*[((x/255+.055)/1.055)**2.4 for x in bytes.fromhex(desgaste)],1); L.new(k.outputs[0],w.inputs[0]); L.new(out,w.inputs[6]); out=w.outputs[2]
    L.new(out,b.inputs['Base Color'])
    if bump:
        z=N.new('ShaderNodeTexNoise'); z.inputs['Scale'].default_value=esc; z.inputs['Detail'].default_value=4; L.new(tc.outputs['Object'],z.inputs['Vector']); p=N.new('ShaderNodeBump'); p.inputs['Strength'].default_value=bump; p.inputs['Distance'].default_value=.02; L.new(z.outputs[0],p.inputs['Height']); L.new(p.outputs[0],b.inputs['Normal'])
    return m
def madera():
    m=material('madera','5a2f16',.38,barniz=.35); N,L=nodo(m); b=N['Principled BSDF']; tc=N.new('ShaderNodeTexCoord'); mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1,.35,6); w=N.new('ShaderNodeTexNoise'); w.inputs['Scale'].default_value=2.2; w.inputs['Detail'].default_value=10; w.inputs['Distortion'].default_value=1.6
    r=N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color=(.028,.009,.003,1); r.color_ramp.elements[1].color=(.17,.065,.022,1); r.color_ramp.elements[0].position=.38; r.color_ramp.elements[1].position=.64
    L.new(tc.outputs['Object'],mp.inputs[0]); L.new(mp.outputs[0],w.inputs['Vector']); L.new(w.outputs[0],r.inputs[0]); L.new(r.outputs[0],b.inputs['Base Color']); return m
def emision(n,col,f):
    m=D.materials.new(n)
    if not m.node_tree: m.use_nodes=True
    N,L=nodo(m); N.clear(); e=N.new('ShaderNodeEmission'); o=N.new('ShaderNodeOutputMaterial'); e.inputs[0].default_value=(*col,1); e.inputs[1].default_value=f; L.new(e.outputs[0],o.inputs[0]); return m
def obj(n,me,mat=None,M=None,bisel=0,seg=3,suave=True):
    o=D.objects.new(n,me); bpy.context.scene.collection.objects.link(o)
    if mat: o.data.materials.clear() if hasattr(o.data,'materials') else 0; o.data.materials.append(mat)
    if M is not None: o.matrix_world=M
    if bisel: b=o.modifiers.new('b','BEVEL'); b.width=bisel; b.segments=seg; b.limit_method='ANGLE'; b.harden_normals=False
    if suave and me.id_type=='MESH':
        for p in me.polygons: p.use_smooth=True
        w=o.modifiers.new('n','WEIGHTED_NORMAL'); w.keep_sharp=True
    return o
def prisma(n,perfil,x0,x1,mat,bisel=.12):
    k=len(perfil); v=[(x0,y,z) for y,z in perfil]+[(x1,y,z) for y,z in perfil]
    f=[tuple(range(k)),tuple(reversed(range(k,2*k)))]+[(i+k,(i+1)%k+k,(i+1)%k,i) for i in range(k)]
    me=D.meshes.new(n); me.from_pydata(v,[],f); me.validate(); 
    import bmesh; b=bmesh.new(); b.from_mesh(me); bmesh.ops.recalc_face_normals(b,faces=b.faces); b.to_mesh(me); b.free()
    return obj(n,me,mat,bisel=bisel,seg=5)
def caja(n,M,u,v,w,su,sv,sw,mat,bisel=.04):
    a,b,c=su/2,sv/2,sw/2; V=[(x,y,z) for x in(-a,a) for y in(-b,b) for z in(-c,c)]
    me=D.meshes.new(n); me.from_pydata(V,[],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)])
    return obj(n,me,mat,M@Matrix.Translation((u,v,w)),bisel)
def cil(n,M,u,v,w,r,h,mat,r2=None,bisel=.02,k=40):
    r2=r if r2 is None else r2; V=[(r*math.cos(i/k*6.2832),r*math.sin(i/k*6.2832),0) for i in range(k)]+[(r2*math.cos(i/k*6.2832),r2*math.sin(i/k*6.2832),h) for i in range(k)]
    me=D.meshes.new(n); me.from_pydata(V,[],[tuple(reversed(range(k))),tuple(range(k,2*k))]+[(i,(i+1)%k,(i+1)%k+k,i+k) for i in range(k)])
    return obj(n,me,mat,M@Matrix.Translation((u,v,w)),bisel)
def rr(w,h,r,k=10):
    P=[]
    for cx,cy,a in((w/2-r,h/2-r,0),(-w/2+r,h/2-r,90),(-w/2+r,-h/2+r,180),(w/2-r,-h/2+r,270)):
        P+=[(cx+r*math.cos(math.radians(a+90*i/k)),cy+r*math.sin(math.radians(a+90*i/k))) for i in range(k+1)]
    return P
def aro(n,M,u,v,w,ext,hue,alto,mat,bisel=.05):
    c=D.curves.new(n,'CURVE'); c.dimensions='2D'; c.fill_mode='BOTH'; c.extrude=alto/2; c.bevel_depth=bisel; c.bevel_resolution=4
    for P in(ext,hue):
        s=c.splines.new('POLY'); s.points.add(len(P)-1); s.use_cyclic_u=True
        for p,q in zip(s.points,P): p.co=(*q,0,1)
    return obj(n,c,mat,M@Matrix.Translation((u,v,w+alto/2)),suave=False)
def letra(M,u,v,w,t,s,mat,al='CENTER',f='Arimo700.ttf'):
    c=D.curves.new('t','FONT'); c.body=t; c.size=s; c.align_x=al; c.align_y='CENTER'; c.font=D.fonts.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),f),check_existing=True); c.extrude=.004; return obj('t',c,mat,M@Matrix.Translation((u,v,w)),suave=False)
def plano(P0,P1):
    V=Vector((0,P1[0]-P0[0],P1[1]-P0[1])).normalized(); U=Vector((1,0,0)); Nn=U.cross(V)
    M=Matrix.Identity(4); M.col[0][:3]=U; M.col[1][:3]=V; M.col[2][:3]=Nn; M.col[3][:3]=(0,(P0[0]+P1[0])/2,(P0[1]+P1[1])/2); return M
FACE=plano((-.6,1.5),(.25,5.3)); DECK=plano((-3.3,.75),(-.6,1.5))
SW,SH=4.0,3.05
def pantalla(M,u,v,w,mat,sw=SW,sh=SH,bomba=.30,n=28):
    V=[];U=[]
    for j in range(n+1):
        for i in range(n+1):
            a,b=i/n*2-1,j/n*2-1; V.append((a*sw/2,b*sh/2,bomba*(1-.5*a*a-.5*b*b))); U.append((.5+(i/n-.5)*1.10,.5+(j/n-.5)*1.12))
    F=[(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for j in range(n) for i in range(n)]
    me=D.meshes.new('pantalla'); me.from_pydata(V,[],F); uv=me.uv_layers.new(name='UV')
    for p in me.polygons:
        for l in p.loop_indices: uv.data[l].uv=U[me.loops[l].vertex_index]
    return obj('pantalla',me,mat,M@Matrix.Translation((u,v,w)))
def mueble(palanca=0,color='93321a'):
    m={k:v for k,v in dict(
     lamina=material('lamina',color,.34,barniz=.5,desgaste='7c7266',bump=.05,esc=22), negro=material('negro','14110f',.55,bump=.55,esc=95,desgaste='6b5f4c'), crema=material('crema','8f7b56',.42,barniz=.25,sucio=.5), baq=material('baq','120c09',.22,barniz=.6),
     laton=material('laton','86703a',.33,1,sucio=.6,bump=.05), acero=material('acero','8d8a84',.3,1,sucio=.5), verde=material('verde','2d4630',.42,barniz=.3,desgaste='8b8468',bump=.04), naranja=material('naranja','c9541a',.35,barniz=.4), rojo=material('rojo','6c180f',.3,barniz=.5), teclav=material('teclav','344629',.4,barniz=.3), teclan=material('teclan','1b1714',.4,barniz=.3), tinta=material('tinta','d8c9a4',.6), oscuro=material('oscuro','080605',.7)).items()}
    m['madera']=madera()
    per=[(-3.4,0),(-3.4,.72),(-.62,1.5),(.25,5.35),(.85,5.95),(2.9,5.7),(3.3,4.6),(3.3,0)]
    prisma('cuerpo',per,-6,6,m['lamina'],.16)
    ch=[(-3.62,0),(-3.62,.86),(-.8,1.72),(.05,5.5),(.72,6.2),(3.05,5.95),(3.55,4.7),(3.55,0)]
    for s in(-1,1): prisma('costado',ch,s*6.0,s*6.42,m['madera'],.09)
    caja('cara',FACE,0,-.02,.03,11.5,3.5,.12,m['negro'],.07)
    # tubo
    aro('visera',FACE,0,0,.08,rr(5.15,3.72,.62),rr(4.52,3.40,.56),.55,m['crema'],.10)
    aro('junta',FACE,0,0,.05,rr(4.64,3.52,.56),rr(3.80,2.86,.42),.40,m['baq'],.06)
    # focos: 7 x 6 por lado
    focos=[]
    for s,L in((-1,'A'),(1,'B')):
        cu=s*4.18; aro('placa'+L,FACE,cu,-.12,.09,rr(2.75,2.72,.12),rr(2.55,2.52,.08),.05,m['laton'],.012); caja('fondo'+L,FACE,cu,-.12,.10,2.6,2.58,.03,m['verde'],.01)
        for j in range(6):
            for i in range(7):
                u,v=cu+(i-3)*.345,-.12+(2.5-j)*.395
                cil('casq',FACE,u,v,.10,.135,.07,m['acero'],bisel=.015,k=24)
                me=D.meshes.get('foco') or None
                if me is None:
                    import bmesh; me=D.meshes.new('foco'); b=bmesh.new(); bmesh.ops.create_uvsphere(b,u_segments=20,v_segments=12,radius=.105); b.to_mesh(me); b.free(); me.materials.append(D.materials.new('foco'))
                o=obj('foco',me,None,FACE@Matrix.Translation((u,v,.18))@Matrix.Diagonal((1,1,.8,1)),suave=True); o['lado']=L; o['k']=j*7+i; focos.append(o)
        for j in range(6): letra(FACE,cu-s*1.19,-.12+(2.5-j)*.395,.118,str(j+1),.13,m['tinta'])
        caja('rot'+L,FACE,cu,1.48,.11,.62,.34,.04,m['crema'],.02); letra(FACE,cu,1.47,.136,L,.30,m['oscuro'])
    for u in(-5.55,-2.78,2.78,5.55):
        for v in(-1.55,1.55): cil('torn',FACE,u,v,.09,.075,.035,m['laton'],k=18); caja('ran',FACE,u,v,.127,.11,.016,.006,m['oscuro'],0)
    # cubierta: placa, palanca, teclas, perillas
    caja('cub',DECK,0,0,.02,11.5,2.5,.10,m['negro'],.05)
    caja('plpal',DECK,0,.02,.08,3.9,1.75,.05,m['verde'],.03); aro('ranura',DECK,0,.05,.10,rr(3.2,.50,.25),rr(2.95,.26,.13),.05,m['laton'],.012); caja('hueco',DECK,0,.05,.106,2.95,.26,.01,m['oscuro'],0)
    for s,L in((-1,'A'),(1,'B')): letra(DECK,s*1.55,-.48,.108,L,.46,m['tinta']); 
    for i in range(-6,7): caja('tick',DECK,i*.235,.50,.108,.022,.20 if i%6==0 else .11,.004,m['tinta'],0)
    E=DECK@Matrix.Translation((0,.05,-.62))@Matrix.Rotation(math.radians(palanca),4,'Y')
    cil('vara',E,0,0,.2,.085,1.55,m['acero'],.07,k=28); cil('collar',E,0,0,1.6,.13,.12,m['laton'],k=28); 
    import bmesh; me=D.meshes.new('pomo'); b=bmesh.new(); bmesh.ops.create_uvsphere(b,u_segments=40,v_segments=24,radius=.33); b.to_mesh(me); b.free(); obj('pomo',me,m['baq'],E@Matrix.Translation((0,0,1.98))@Matrix.Diagonal((1,1,.9,1)))
    for j in range(3):
        for i in range(5):
            mt={(3,1):m['teclav'],(3,2):m['teclav'],(4,0):emision('bulk',(1,.30,.05),.7),(4,1):m['rojo'],(4,2):m['teclan']}.get((i,j),m['crema']); u,v=-4.95+i*.62,.72-j*.66
            caja('tb',DECK,u,v,.10,.54,.56,.08,m['oscuro'],.03); caja('tecla',DECK,u,v,.24,.46,.48,.26,mt,.085)
            dg={(0,0):'7',(1,0):'8',(2,0):'9',(0,1):'4',(1,1):'5',(2,1):'6',(0,2):'1',(1,2):'2',(2,2):'3',(3,0):'0'}.get((i,j))
            if dg: letra(DECK,u,v+.01,.372,dg,.21,m['oscuro'])
    for i,u in enumerate((2.95,3.95)):
        cil('fald',DECK,u,.38,.07,.38,.06,m['acero']); cil('per',DECK,u,.38,.12,.29,.30,m['baq'],.25,bisel=.03); caja('ind',DECK@Matrix.Translation((u,.38,0))@Matrix.Rotation(-.7+i*1.5,4,'Z'),0,.15,.425,.035,.22,.01,m['tinta'],0)
        for k in range(11): 
            a=math.radians(-130+26*k); caja('t',DECK@Matrix.Translation((u,.38,0))@Matrix.Rotation(a,4,'Z'),0,.47,.075,.018,.07,.004,m['tinta'],0)
    for i in range(5): cil('tg',DECK,2.65+i*.42,-.62,.07,.10,.08,m['acero'],k=20); cil('tgv',DECK@Matrix.Translation((2.65+i*.42,-.62,.1))@Matrix.Rotation(.45*(1 if i%2 else -1),4,'X'),0,0,0,.035,.36,m['acero'],.06,k=16)
    for u,c,f in((2.75,(1,.16,.03),7.),(3.45,(.25,.8,.3),.0),(4.15,(1,.5,.1),.0)):
        cil('pil',DECK,u,1.02,.07,.13,.05,m['laton'],k=20); o=cil('pilj',DECK,u,1.02,.11,.095,.07,emision('bulp%.1f'%u,c,f) if f else material('pj%.1f'%u,'%02x%02x%02x'%tuple(int(x*70) for x in c),.2,barniz=.6),.06,bisel=.02,k=20)
    aro('mb',DECK,5.15,0,.07,rr(.92,1.5,.1),rr(.76,1.34,.06),.10,m['laton'],.015)
    for k in range(9): caja('rej',DECK,5.15,-.56+k*.14,.09,.74,.05,.05,m['oscuro'],.01)
    for k in range(16): caja('vent',Matrix.Translation((-4.2+k*.56,1.85,5.86))@Matrix.Rotation(-.12,4,'X'),0,0,0,.34,1.35,.05,m['oscuro'],.02)
    return m,focos
def area(n,loc,mira,sx,sy,w,col):
    l=D.lights.new(n,'AREA'); l.shape='RECTANGLE'; l.size=sx; l.size_y=sy; l.energy=w; l.color=col; o=D.objects.new(n,l); bpy.context.scene.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(mira)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
def lampara(x,y,z,m,ang=0,f=60):
    M=Matrix.Translation((x,y,z))@Matrix.Rotation(ang,4,'Z'); cil('lb',M,0,0,0,.75,.16,m['laton'],.65); cil('lv',M,0,0,.1,.05,3.3,m['laton']); T=M@Matrix.Translation((-.35,0,3.3))@Matrix.Rotation(.45,4,'Y'); cil('lp',T,0,0,-.55,.95,.8,m['verde'],.32,k=40)
    import bmesh; me=D.meshes.new('bul'); b=bmesh.new(); bmesh.ops.create_uvsphere(b,u_segments=20,v_segments=12,radius=.34); b.to_mesh(me); b.free(); o=obj('bul',me,emision('bul',(1,.55,.2),f),T@Matrix.Translation((0,0,-.5))); return o
def cuarto(m,lejos=13,vent=1.5):
    con=material('concreto','4b4239',.9,bump=.5,esc=6,sucio=.5); caja('mesa',Matrix(),0,2,-.25,60,22,.5,material('mesa','2a1a10',.32,barniz=.3,bump=.04),.1)
    caja('ventanal',Matrix(),0,lejos+2.4,10,90,.2,40,emision('casv',(.36,.62,.44),vent),0); lam=material('lama','3a3428',.6,sucio=.5)
    for i in range(-40,41): caja('lama',Matrix.Translation((i*.92,lejos,10))@Matrix.Rotation(math.radians(38),4,'Z'),0,0,0,.09,1.05,40,lam,.02)
    for x in(-17.5,17.5): caja('pilar',Matrix(),x,lejos-.6,10,3.2,2.2,40,con,.25)
def tarjeta(M,m):
    """tarjeta perforada del caso: cartulina con esquina cortada y columnas de perforaciones (objeto propio)"""
    import random as R; r=R.Random(11); car=material('cartulina','d9c79a',.85,sucio=.25)
    prisma_xy('tarjeta',[(-1.85,-.82),(1.85,-.82),(1.85,.82),(-1.55,.82),(-1.85,.52)],.012,car,M)
    for i in range(34):
        for j in range(10):
            if r.random()<.2: caja('perf',M,-1.6+i*.097,-.62+j*.138,.008,.05,.09,.012,m['oscuro'],0)
def prisma_xy(n,P,h,mat,M):
    k=len(P); v=[(x,y,0) for x,y in P]+[(x,y,h) for x,y in P]; me=D.meshes.new(n); me.from_pydata(v,[],[tuple(reversed(range(k))),tuple(range(k,2*k))]+[(i,(i+1)%k,(i+1)%k+k,i+k) for i in range(k)]); return obj(n,me,mat,M,suave=False)
def camara(loc,mira,mm=50,fst=0,foco=None,rueda=0):
    c=D.cameras.new('c'); c.lens=mm; o=D.objects.new('c',c); bpy.context.scene.collection.objects.link(o); o.location=loc; q=(Vector(mira)-Vector(loc)).to_track_quat('-Z','Y'); o.rotation_euler=(q.to_matrix().to_4x4()@Matrix.Rotation(math.radians(rueda),4,'Z')).to_euler()
    if fst: c.dof.use_dof=True; c.dof.aperture_fstop=fst; c.dof.focus_distance=(Vector(foco or mira)-Vector(loc)).length
    bpy.context.scene.camera=o; return o
def ajustes(w,h,spp):
    s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.device='CPU'; s.cycles.samples=spp; s.cycles.use_adaptive_sampling=True; s.cycles.adaptive_threshold=.03; s.cycles.use_denoising=True; s.cycles.max_bounces=5; s.cycles.glossy_bounces=3; s.cycles.transmission_bounces=2; s.cycles.sample_clamp_indirect=4; s.cycles.caustics_reflective=False; s.render.resolution_x=w; s.render.resolution_y=h; s.render.resolution_percentage=100; s.render.use_persistent_data=True; s.render.threads_mode='AUTO'
    s.view_settings.view_transform='Standard'; s.render.image_settings.file_format='HDR'
    if not s.world: s.world=D.worlds.new('w')
    if not s.world.node_tree: s.world.use_nodes=True
    s.world.node_tree.nodes['Background'].inputs[0].default_value=(.0012,.0014,.0013,1); return s
def vidrio(img=None,f=1.0):
    """pantalla: emision por imagen + reflejo de vidrio"""
    m=D.materials.new('tubo'); 
    if not m.node_tree: m.use_nodes=True
    N,L=nodo(m); b=N['Principled BSDF']; b.inputs['Base Color'].default_value=(.006,.005,.004,1); tc=N.new('ShaderNodeTexCoord'); nz=N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=2.2; nz.inputs['Detail'].default_value=10; rr_=N.new('ShaderNodeMapRange'); rr_.inputs[1].default_value=.35; rr_.inputs[2].default_value=.8; rr_.inputs[3].default_value=.05; rr_.inputs[4].default_value=.24; L.new(tc.outputs['Object'],nz.inputs['Vector']); L.new(nz.outputs[0],rr_.inputs[0]); L.new(rr_.outputs[0],b.inputs['Roughness'])
    if img: t=N.new('ShaderNodeTexImage'); t.image=D.images.load(os.path.abspath(img)); t.extension='CLIP'; L.new(t.outputs[0],b.inputs['Emission Color'])
    b.inputs['Emission Strength'].default_value=f if img else 0; return m
def mat_focos(focos,fn,f=9):
    """fn(lado,k)->0..1"""
    c={}
    for o in focos:
        v=round(fn(o['lado'],o['k']),2)
        if v not in c:
            m=material('foco%s'%v,'7a3a12',.2,barniz=.6); b=m.node_tree.nodes['Principled BSDF']; N,L=nodo(m); lw=N.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.45; rp=N.new('ShaderNodeValToRGB'); e=rp.color_ramp.elements; e[0].color=(1,.50,.13,1); e[0].position=0; e[1].color=(.10,.008,.001,1); e[1].position=.92; q=e.new(.34); q.color=(.62,.13,.014,1); L.new(lw.outputs['Facing'],rp.inputs[0]); L.new(rp.outputs[0],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=f*v; c[v]=m
        o.material_slots[0].link='OBJECT'; o.material_slots[0].material=c[v]
def render(p):
    s=bpy.context.scene; s.render.filepath=os.path.abspath(p); bpy.ops.render.render(write_still=True)
