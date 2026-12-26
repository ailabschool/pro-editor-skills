import os
"""Placas lineales por toma, para que pelicula.py las sume:
P0 luces del cuarto · PS tubo ambar plano · PA/PB banco A/B al 100 % · M mascara del tubo (sin rebotes) · UV coordenadas del tubo (sin nada que lo tape)

  python placas.py t2 t4 t5 t6 t7 t8     placas completas de cada toma
  python placas.py t3 pal                 la toma de la palanca: completa en 0 grados, y 6 poses solo en el recorte que barre
Lo ya escrito no se repite: para rehacer una toma, borra sus plates/<toma>_*.exr."""
import json,sys,time; from tomas import *; import tomas
from bpy_extras.object_utils import world_to_camera_view as wc
_r=render
def render(p):
    if not os.path.exists(p): _r(p)
def exr(): s=bpy.context.scene; s.render.image_settings.file_format='OPEN_EXR'; s.render.image_settings.color_depth='32'
POSES=(-27,-24,-9,9,24,27)      # grados; las mismas que gesto() en pelicula.py
PAL_OBJ=('vara','collar','pomo')
def gira(ang,de=0):
    """lleva la palanca de un angulo a otro sin rehacer la escena (mismo eje que mueble() en escena.py)"""
    eje=lambda a:DECK@Matrix.Translation((0,.05,-.62))@Matrix.Rotation(math.radians(a),4,'Y'); M=eje(ang)@eje(de).inverted()
    for o in D.objects:
        if o.name.split('.')[0] in PAL_OBJ: o.matrix_world=M@o.matrix_world
    bpy.context.view_layer.update()
def recorte(margen=.05):
    """borde (x0,x1,y0,y1 en 0-1, origen abajo-izquierda) que contiene la palanca en todas las poses, con aire para su sombra"""
    s=bpy.context.scene; P=[]; bpy.context.view_layer.update()
    for a in (0,)+POSES:
        E=DECK@Matrix.Translation((0,.05,-.62))@Matrix.Rotation(math.radians(a),4,'Y')
        for h,r in((.6,.10),(1.98,.36)):
            for d in((r,0,0),(-r,0,0),(0,r,0),(0,-r,0),(0,0,r),(0,0,-r)): q=wc(s,s.camera,E@Vector((d[0],d[1],h+d[2]))); P.append((q[0],q[1]))
    x,y=zip(*P); return [max(0,min(x)-margen),min(1,max(x)+margen),max(0,min(y)-margen),min(1,max(y)+margen)]
BANCOS={'t4':'A','t5':'A','t6':'B','t9':'AB'}      # tomas donde solo se enciende un banco; las demas rinden A y B por separado. 'AB' ahorra un render, pero solo sirve si los dos bancos tienen 42 afectados
def cero(p,ref):
    import OpenEXR,numpy as np
    if os.path.exists(p): return
    c=OpenEXR.File(ref).channels(); k='RGB' if 'RGB' in c else 'RGBA'; OpenEXR.File({'compression':OpenEXR.ZIP_COMPRESSION,'type':OpenEXR.scanlineimage},{k:np.zeros_like(c[k].pixels)}).write(p)
def placas(n,W=1280,H=720,poses=()):
    T[n](); ajustes(W,H,64); exr(); s=bpy.context.scene; bpy.context.view_layer.update()      # sin esto la camara sigue en el origen y las posiciones de los focos salen mal
    F=tomas.CTX['F']; t0=time.time()
    pan=next(o for o in D.objects if o.name.startswith('pantalla')); tub=pan.data.materials[0]
    L=[o for o in D.objects if o.type=='LIGHT']; w=s.world.node_tree.nodes['Background']; w0=w.inputs[1].default_value; em=[(e,e.inputs[1].default_value) for m in D.materials if m.node_tree and (m.name.startswith('bul') or m.name.startswith('cas')) for e in m.node_tree.nodes if e.type=='EMISSION']
    otr=[m for m in D.materials if m.name.startswith('tubo') and m!=tub]; of=[m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value for m in otr]
    b=tub.node_tree.nodes['Principled BSDF']; 
    for k in list(tub.node_tree.links):
        if k.to_socket==b.inputs['Emission Color']: tub.node_tree.links.remove(k)
    def pon(luz,tubo,A,B,spp,den=True):
        for o in L:o.hide_render=not luz
        w.inputs[1].default_value=w0 if luz else 0
        for e,v in em: e.inputs[1].default_value=v if luz else 0
        for m,v in zip(otr,of): m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=v if luz else 0
        b.inputs['Emission Color'].default_value=(1,.30,.045,1); b.inputs['Emission Strength'].default_value=tubo; mat_focos(F,lambda l,k:A if l=='A' else B,1.5); s.cycles.samples=spp; s.cycles.use_denoising=den
    cam=s.camera; json.dump([(o['lado'],o['k'],*wc(s,cam,o.matrix_world.translation+Vector((0,24,0) if n=='t7' else (0,0,0)))[:2]) for o in F],open(f'plates/{n}.json','w'))
    rb=s.cycles.max_bounces; s.cycles.adaptive_threshold=.05; blanco=emision('mas',(1,1,1),1)
    def serie(pre):
        pon(True,0,0,0,40); render(f'plates/{pre}P0.exr'); pon(False,1,0,0,16); render(f'plates/{pre}PS.exr'); q=BANCOS.get(n)
        if q is None: pon(False,0,1,0,16); render(f'plates/{pre}PA.exr'); pon(False,0,0,1,16); render(f'plates/{pre}PB.exr')
        elif q=='B': pon(False,0,0,1,16); render(f'plates/{pre}PB.exr'); cero(f'plates/{pre}PA.exr',f'plates/{pre}PS.exr')
        else: pon(False,0,1,1 if q=='AB' else 0,16); render(f'plates/{pre}PA.exr'); cero(f'plates/{pre}PB.exr',f'plates/{pre}PS.exr')
        # mascara: un solo rayo directo; con rebotes, el vidrio blanco iluminaba la visera y el brillo se contaba dos veces
        pon(False,0,0,0,32,False); pan.data.materials[0]=blanco; s.cycles.max_bounces=0; render(f'plates/{pre}M.exr'); s.cycles.max_bounces=rb; pan.data.materials[0]=tub
    serie(n+'_')
    if poses:
        b4=recorte(); json.dump({'borde':b4,'pluma':.015,'poses':list(poses)},open(f'plates/{n}_pal.json','w')); s.render.use_border=True; s.render.use_crop_to_border=False
        s.render.border_min_x,s.render.border_max_x,s.render.border_min_y,s.render.border_max_y=b4; de=0
        for a in poses: gira(a,de); de=a; serie(f'{n}_pal{a:+03d}_'); print('LISTA',n,'pose',a,'%.0fs'%(time.time()-t0),flush=True)
        gira(0,de); s.render.use_border=False
    # coordenadas: solo la pantalla, sin nada delante; uv*.5+.25 para no perder lo que cae fuera de 0-1, azul=1 marca donde hay pantalla
    pon(False,0,0,0,1,False); e=emision('uv',(0,0,0),1); pan.data.materials[0]=e; N,K=nodo(e); u=N.new('ShaderNodeUVMap'); v=N.new('ShaderNodeVectorMath'); v.operation='MULTIPLY_ADD'; v.inputs[1].default_value=(.5,.5,0); v.inputs[2].default_value=(.25,.25,1); K.new(u.outputs[0],v.inputs[0]); K.new(v.outputs[0],next(x for x in N if x.type=='EMISSION').inputs[0])
    for o in D.objects:
        if o.type in('MESH','CURVE','FONT') and o!=pan: o.hide_render=True
    s.cycles.max_bounces=0; cam.data.dof.use_dof=False; s.cycles.use_adaptive_sampling=False; s.cycles.pixel_filter_type='BOX'; s.cycles.filter_width=.01; s.render.resolution_x=1920; s.render.resolution_y=1080; render(f'plates/{n}_UV.exr')
    print('LISTA',n,'%.0fs'%(time.time()-t0),flush=True)
if __name__=='__main__':
    a=sys.argv[1:]
    for n in a:
        if n!='pal': placas(n,poses=POSES if n=='t3' and 'pal' in a else ())
    if a==['pal']: placas('t3',poses=POSES)
