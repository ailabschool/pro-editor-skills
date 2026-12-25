"""Piezas propias: guion hablado → montaje decidido a mano, frase por frase. python3 monta.py turco 16:9"""
import json,sys,subprocess,os,numpy as np
O=os.path.dirname(os.path.abspath(__file__))+'/';LIB=O+'src/';FPS=24;SR=48000
I=[m for m in json.load(open(LIB+'indice.json'))]
IM=O+'src/'
def im(f,foco=(.5,.45),**k):return dict(src="src/"+f,fijo=True,**{'in':0},foco=list(foco),**k)
usa={}
def F_(f,look=None,**k):
    m=next(x for x in I if x['f'].rsplit('.',1)[0]==f);return cl(None,None,look,False,_m=m,**k)
def cl(tag,n=None,look=None,persona=False,_m=None,**k):
    if _m:
        o=dict(src='src/'+_m['f'],foco=_m.get('foco',[.5,.45]),**{'in':.4},**k)
        if _m.get('mate'):o['mate']='src/'+_m['mate']
        if look:o['look']=look
        return o
    c=[m for m in I if tag in m['tags'] and (not persona or m.get('mate'))] or [m for m in I if tag in m['tags']] or I
    if n is None:n=usa.get(tag,0);usa[tag]=n+1
    m=c[n%len(c)];o=dict(src='src/'+m['f'],foco=m.get('foco',[.5,.45]),**{'in':.4},**k)
    if m.get('mate'):o['mate']='src/'+m['mate']
    if look:o['look']=look
    return o
TIN={'corte':('corte',{}),'latigo':('barrido/zoom',dict(type='mm_latigo',frames=6)),'empuje':('desenfoque',dict(type='mm_empuje',frames=8)),'flash':('destello',dict(type='flash',frames=4,full=1)),'neg':('negativo',dict(type='mm_estrobo',frames=2)),'dip':('negro',dict(type='dip',frames=8)),'funde':('suave',dict(type='blurfade',frames=8)),'canales':('desenfoque',dict(type='mm_canales',frames=5))}
CAL=dict(stops=[[0,'#0b0705'],[.5,'#7d5433'],[1,'#ffe9cc']],mix=.55);FRI=dict(stops=[[0,'#05080c'],[.5,'#46545c'],[1,'#e8ecea']],mix=.6);BN='bw'
def S(esc,peso=1,t=None,x=None,p=None,tin='corte',cm=None,sub=True,misma=False):return dict(esc=esc,peso=peso,t=t or [None],x=x or [],p=p or {},tin=tin,cm=cm,sub=sub,misma=misma)
CUERPO=[dict(l=[[.668,.40]],w=.058),dict(l=[[.665,.45],[.655,.58],[.645,.66]],w=.085),dict(l=[[.65,.47],[.57,.53],[.46,.61],[.52,.45]],w=.03),dict(l=[[.64,.67],[.50,.70],[.36,.64]],w=.055),dict(l=[[.36,.64],[.38,.78],[.425,.94]],w=.042),dict(l=[[.425,.945],[.35,.95]],w=.03)]
def turco():
    return [
    [S('mmo_lamina',1.15,[im('fig1.jpg')],['1770'],dict(neg=True,de=[.585,.13,5.2],a=[.585,.13,4.2],de_v=[.6,.13,6],a_v=[.6,.13,5],curva='out',texto=[.24,.5],texto_v=[.5,.7],tam=.3,color='#ff7a1a',ancho=.4),sub=False),S('mmo_lamina',1.6,[im('fig1.jpg')],p=dict(de=[.6,.13,3.2],a=[.47,.37,1.06],de_v=[.6,.13,4.4],a_v=[.5,.4,1.35],curva='out'),tin='latigo')],
    [S('mmo_lamina',1,[im('fig1.jpg')],['Y ganó.'],dict(neg=True,de=[.585,.12,4.2],a=[.585,.12,4.8],de_v=[.58,.12,5.4],a_v=[.58,.12,6],texto=[.24,.52],texto_v=[.5,.68],tam=.2,ancho=.4),'neg',sub=False)],
    [S('mmo_lamina',1.2,[im('fig3.jpg')],p=dict(de=[.42,.16,2.4],a=[.40,.30,1.7],de_v=[.42,.18,3.2],a_v=[.4,.3,2.1])),S('mmo_lamina',1.1,[im('fig3.jpg')],p=dict(de=[.32,.55,3.2],a=[.31,.62,5],de_v=[.32,.58,4.6],a_v=[.31,.62,6.5],curva='io'),tin='empuje')],
    [S('mmo_lamina',1,[im('fig3.jpg')],p=dict(sigue='src/fig5.jpg',cuando=.5,de=[.47,.5,1.12],a=[.5,.56,1.35],de_v=[.45,.5,1.5],a_v=[.5,.55,1.75],curva='io'),tin='flash')],
    [S('mmo_lamina',1,[im('fig5.jpg')],p=dict(de=[.48,.6,1.9],a=[.5,.62,2.2],de_v=[.5,.6,2.6],a_v=[.52,.62,2.9],vela=[[.1,.62],[.34,.62]]))],
    [S('mmo_lamina',.9,[im('aic_teatro_4.jpg')],p=dict(neg=True,de=[.62,.3,1.7],a=[.72,.32,1.9],de_v=[.6,.5,3.1],a_v=[.72,.48,3.4]),tin='latigo'),S('mmo_lamina',1.5,[im('fig5.jpg')],['nadie'],dict(de=[.55,.62,2.2],a=[.6,.62,2.5],de_v=[.55,.6,2.9],a_v=[.58,.62,3.2],vela=[[.34,.62],[.66,.6]],texto=[.24,.5],texto_v=[.5,.26],tam=.2),'corte',sub=False,misma=True)],
    [S('mm_odometro',1.1,x=['84'],sub=True),S('mm_metraje',.5,[im('aic_vela_0.jpg',(.5,.5))],tin='flash'),S('mm_metraje',.4,[F_('foto_mapa_1' if 0 else 'foto_mapa_01',CAL)],cm=dict(s=1.4)),S('mm_metraje',.35,[im('aic_vela_1.jpg',(.5,.5))],tin='latigo'),S('mmo_lamina',.6,[im('aic_teatro_2.jpg')],p=dict(de=[.4,.4,1.5],a=[.5,.4,1.8],de_v=[.4,.5,3.1],a_v=[.55,.5,3.3]))],
    [S('mm_palabra',1,[im('napoleon_0.jpg',(.66,.42))],['NAPOLEÓN'],dict(color='#ffffff'),'neg',sub=False,cm=dict(s=1.14))],
    [S('mm_palabra',1,[im('loc_franklin_0.jpg',(.5,.35),look=CAL)],['FRANKLIN'],tin='latigo',sub=False,cm=dict(s=1.14))],
    [S('mm_metraje',.6,[im('aic_ajedrez_0.jpg',(.5,.42))],cm=dict(s=1.1)),S('mm_metraje',.6,[im('loc_ajedrez_3.jpg',(.4,.4))],tin='latigo',cm=dict(s=1.1)),S('mm_metraje',.8,[im('loc_ajedrez_3.jpg',(.75,.75))],cm=dict(s=1.3))],
    [S('mm_tarjeta_negra',1,x=['¿Cómo piensa','una máquina?'],p=dict(color='#ff7a1a'),tin='dip',sub=False)],
    [S('mmo_lamina',1,[im('fig7.jpg')],p=dict(neg=True,de=[.43,.17,2.6],a=[.43,.19,3.2],de_v=[.43,.18,3.4],a_v=[.43,.19,4.2]),tin='funde')],
    [S('mm_tarjeta_negra',1,x=['No pensaba.'],sub=False)],
    [S('mmo_lamina',1,[im('fig8.jpg')],p=dict(neg=True,de=[.5,.52,1.15],a=[.5,.6,1.55],de_v=[.5,.5,1.45],a_v=[.5,.6,1.75],rx=CUERPO,rx_en=.12,curva='io'),tin='flash')],
    [S('mmo_lamina',1,[im('pl43-43.jpg')],p=dict(de=[.5,.66,1.35],a=[.42,.66,1.8],de_v=[.5,.66,1.8],a_v=[.45,.66,2.3]),tin='latigo')],
    [S('mm_metraje',1,[im('loc_ajedrez_3.jpg',(.72,.78))],cm=dict(s=1.25),tin='corte')],
    [S('mmo_lamina',1,[im('fig8.jpg')],p=dict(neg=True,de=[.55,.52,2.2],a=[.6,.48,2.6],de_v=[.55,.5,2.6],a_v=[.6,.48,3],rx=CUERPO,rx_en=-.4,vela=[[.45,.6],[.56,.52]]),tin='empuje')],
    [S('mm_odometro',.8,x=['1854'],sub=False),S('mm_metraje',1,[F_('fuego_03')],tin='flash')],
    [S('mm_metraje',.5,[F_('fuego_04')]),S('mmo_lamina',1.1,[im('fig1.jpg')],p=dict(neg=True,de=[.6,.13,5],a=[.6,.13,4.2],de_v=[.6,.13,6],a_v=[.6,.13,5]),tin='funde')],
    [S('mm_metraje',.8,[F_('computadora_07',FRI)],tin='flash'),S('mm_metraje',.7,[F_('retrato_06',FRI)]),S('mm_metraje',.6,[F_('computadora_09',FRI)],tin='latigo'),S('mm_muro',1.3,[F_(a) for a in ('retrato_03','manos_08','oficina_07','retrato_12','telefono_06','laboratorio_02','retrato_09','aula_01','manos_13')],['ADENTRO'],dict(centro='texto'),'empuje',sub=False)],
    [S('mm_panel',1,[F_('manos_06'),F_('laboratorio_02'),F_('manos_08'),F_('oficina_02')],['escribió','dibujó','corrigió','etiquetó'],dict(n=4),sub=False)],
    [S('mmo_lamina',1.4,[im('fig7.jpg')],p=dict(de=[.45,.5,1.15],a=[.44,.3,1.6],de_v=[.45,.5,1.5],a_v=[.43,.3,2.1]),tin='flash'),S('mmo_lamina',1,[im('fig7.jpg')],p=dict(neg=True,de=[.43,.17,3.6],a=[.43,.18,4],de_v=[.43,.17,4.6],a_v=[.43,.18,5]),tin='neg')],
    [S('mmo_lamina',1,[im('fig8.jpg')],p=dict(neg=True,de=[.6,.46,2.6],a=[.5,.52,1.2],de_v=[.6,.46,3.2],a_v=[.5,.5,1.5],rx=CUERPO,rx_en=.1,curva='io'),tin='dip')],
    [S('mm_tarjeta_negra',1,x=['Coméntalo.'],sub=False)],
    [S('mm_logo',1,x=['AI LAB SCHOOL'],sub=False)]]
def eliza():
    R=lambda n:cl('retrato',n,FRI)
    return [
    [S('mm_metraje',1,[F_('retrato_03',FRI)],cm=dict(s=1.12))],
    [S('mm_metraje',1,[F_('manos_06',FRI)],tin='corte')],
    [S('mm_palabra',1,[F_('computadora_01',FRI)],['COMPUTADORA'],tin='flash',sub=False,cm=dict(s=1.2))],
    [S('mm_odometro',1,x=['1966'],tin='latigo',sub=False)],
    [S('mm_metraje',.8,[F_('retrato_12',FRI)]),S('mm_metraje',.7,[F_('computadora_11',FRI)],tin='latigo'),S('mm_metraje',.5,[F_('manos_04',FRI)])],
    [S('mm_titulo_cine',1,[F_('computadora_12',FRI)],['Eliza'],dict(fuente='serif',color='#ff7a1a'),'dip',sub=False)],
    [S('mm_tarjeta_blanca',1,x=['No entiende nada.'],sub=False)],
    [S('mm_documento',1.2,x=['Busca una palabra','en lo que escribes,','la voltea','y te la regresa.'],p=dict(color='#ffb77a'),sub=False)],
    [S('mmo_teletipo',1,x=['TÚ: estoy triste'],tin='dip',sub=False)],
    [S('mmo_teletipo',1,x=['TÚ: estoy triste','ELIZA: ¿por qué estás triste?'],p=dict(en=[-40,2]),sub=False,misma=True)],
    [S('mm_tarjeta_negra',1,x=['Eso es todo.'],sub=False)],
    [S('mm_metraje',.8,[F_('computadora_12',FRI)],tin='flash'),S('mm_metraje',.8,[F_('retrato_03',FRI)],cm=dict(s=1.15))],
    [S('mm_metraje',.6,[F_('manos_05',FRI)],tin='latigo'),S('mm_palabra',.9,[F_('computadora_10',FRI)],['truco'],dict(color='#ff7a1a'),sub=False)],
    [S('mm_metraje',1,[F_('foto_computadora_01',FRI)],cm=dict(s=1.15))],
    [S('mmo_teletipo',1,x=['TÚ: necesito hablar con alguien'],p=dict(en=[0]),tin='dip',sub=False)],
    [S('mm_metraje',.8,[F_('retrato_12',FRI)],tin='flash'),S('mm_palabra',1.2,[F_('retrato_perfil_02',FRI)],['sola'],dict(color='#ff7a1a'),sub=False)],
    [S('mm_metraje',.6,[F_('aula_02',FRI)],tin='latigo'),S('mm_metraje',.6,[F_('multitud_07',FRI)])],
    [S('mmo_teletipo',1.5,x=['TÚ: nunca se lo he dicho a nadie','ELIZA: cuéntame más'],p=dict(en=[0,20],vel=2.6),tin='dip',sub=False)],
    [S('mm_metraje',1,[F_('retrato_13',FRI)],tin='funde',cm=dict(s=1.2))],
    [S('mm_fotos_flotantes',1,[F_('retrato_03')]+[F_(a) for a in('computadora_11','manos_06','telefono_08','computadora_01','maquina_06','retrato_perfil_02')],p=dict(fondo='negro',bn=True),tin='empuje')],
    [S('mm_lateral',1,[F_('retrato_09',FRI)],['lo poco','que necesitábamos','para creerlo'],tin='flash',sub=False)],
    [S('mm_odometro',1,x=['60'],tin='latigo')],
    [S('mm_metraje',.6,[F_('computadora_06',FRI)]),S('mm_metraje',.6,[F_('foto_calle_noche_01',FRI)],tin='flash',cm=dict(s=1.3))],
    [S('mm_metraje',.7,[F_('retrato_06',FRI)],cm=dict(s=1.1)),S('mm_palabra',.7,[F_('retrato_06',FRI)],['tú'],dict(color='#ff7a1a'),'empuje',sub=False,cm=dict(s=1.35))],
    [S('mmo_teletipo',1,x=['ELIZA: ¿a quién le has contado algo que solo sabe una IA?'],p=dict(en=[0],vel=1.4),tin='dip',sub=False)],
    [S('mm_logo',1,x=['AI LAB SCHOOL'],sub=False)]]
def pixel():
    F=F_('retrato_12');F['foco']=[.5,.36];T=lambda **k:k
    return [
    [S('mmo_trama',1,[F],p=T(enc=1.25,escaneo=[.05,.85]),sub=False)],
    [S('mmo_trama',1,[F],['esta no'],T(enc=1.25,tono='#ff7a1a'),'neg',sub=False)],
    [S('mm_tarjeta_negra',1,x=['Era un bebé.'],sub=False)],
    [S('mm_odometro',1,x=['1957'],tin='latigo',sub=False)],
    [S('mm_metraje',.7,[F_('telefono_07',CAL)]),S('mm_metraje',.6,[F_('computadora_11',CAL)],tin='latigo'),S('mm_metraje',.6,[F_('maquina_06',CAL)]),S('mmo_trama',.9,[F],p=T(enc=1.25,zoom=[14,16],cifras=True,punto=[.42,.5]),tin='flash')],
    [S('mm_metraje',1,[F_('laboratorio_02',CAL)],cm=dict(s=1.12))],
    [S('mm_titulo_cine',1,[F_('retrato_perfil_01',CAL)],['¿Y si','pudieran ver?'],T(fuente='serif'),'dip',sub=False)],
    [S('mm_metraje',.8,[F_('laboratorio_03',CAL)],tin='flash'),S('mm_metraje',.7,[F_('manos_10',CAL)])],
    [S('mm_metraje',1,[F_('oficina_05',CAL)],tin='latigo')],
    [S('mm_metraje',.5,[F_('fabrica_04',CAL)]),S('mm_metraje',.5,[F_('fabrica_03',CAL)],tin='latigo')],
    [S('mmo_trama',1,[F],p=T(enc=1.25,escaneo=[0,1]),tin='dip')],
    [S('mmo_trama',1,[F],p=T(enc=1.25,zoom=[1,22],cifras=True,punto=[.47,.36]),tin='corte',misma=True)],
    [S('mmo_trama',1,[F],p=T(enc=1.25,zoom=[22,24],cifras=True,punto=[.8,.2]),tin='latigo')],
    [S('mmo_trama',1,[F],p=T(enc=1.25,zoom=[13,8],cifras=True,punto=[.3,.36]),tin='corte')],[S('mmo_trama',1,[F],p=T(enc=1.25,zoom=[5,2.2],punto=[.45,.4]),tin='empuje')],
    [S('mm_odometro',1,x=['30976'],tin='latigo',sub=False)],
    [S('mmo_trama',1,[F],p=T(enc=1.25,zoom=[.25,.22]),tin='flash')],
    [S('mmo_trama',.8,[F],p=T(enc=2.4,n=120,zoom=[1.5,1.8],punto=[.5,.45])),S('mm_palabra',1,[F_('retrato_13',CAL)],['OJOS'],tin='flash',sub=False,cm=dict(s=1.3))],
    [S('mmo_trama',1.75,[F_('retrato_perfil_01')],p=T(enc=1.3,escaneo=[.02,.9]),tin='latigo'),S('mm_metraje',.75,[F_('espacio_03')],tin='flash'),S('mm_metraje',1,[F_('computadora_02',CAL)],tin='latigo',cm=dict(s=1.3))],
    [S('mm_metraje',1,[F_('multitud_08')])],
    [S('mm_muro',1,[F_(a) for a in('fuego_02','auto_01','retrato_01','mar_01','multitud_07','deporte_01','espacio_01','edificio_01','telefono_06','aula_01','retrato_03','laboratorio_03','oficina_05')],p=T(centro='texto'),tin='empuje')],
    [S('mm_tarjeta_negra',1,x=['Y sigue haciendo','lo mismo.'],sub=False)],
    [S('mmo_trama',1,[F_('retrato_06')],p=T(escaneo=[0,1],enc=1.3),tin='flash')],
    [S('mmo_trama',1,[F],p=T(enc=1.25,zoom=[23,24],cifras=True,punto=[.47,.36]))],[S('mmo_trama',1,[F],p=T(enc=1.25,zoom=[23,24],cifras=True,punto=[.8,.2]),tin='neg')],
    [S('mm_metraje',.8,[F_('laboratorio_02',CAL)],tin='funde',cm=dict(s=1.15)),S('mmo_trama',1.3,[F],p=T(enc=1.25,zoom=[6,1],punto=[.45,.36]),tin='flash')],
    [S('mm_tarjeta_blanca',1,x=['¿Qué foto le','enseñarías tú?'],p=T(color='#ff7a1a'),sub=False)],
    [S('mm_logo',1,x=['AI LAB SCHOOL'],sub=False)]]
PAUSA={'turco':{1:.55,5:.35,9:.2,10:.7,12:.75,13:.5,16:.35,18:.5,22:.6,23:.35,24:1.5},'eliza':{2:.6,5:.5,6:.35,9:.6,10:.5,12:.4,14:.45,15:.7,17:.6,20:.7,23:.5,24:.5,25:1.4},'pixel':{0:.3,2:.6,6:.6,9:.3,12:.3,15:.4,17:.5,21:.5,24:.5,26:.4,27:1.4}}
def audio(k):
    V=json.load(open(f'{O}voz/{k}.json'));y=[];T=[];t=.12
    for n,v in enumerate(V):
        a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',O+v['p'],'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32);e=np.where(np.abs(a)>.006)[0];i0=max(0,e[0]-900);i1=min(len(a),e[-1]+2600);b=a[i0:i1].copy();b[:300]*=np.linspace(0,1,300);b[-1500:]*=np.linspace(1,0,1500)
        T.append((t,t+len(b)/SR,[(w,t+s-i0/SR,d) for w,s,d in v['W']],v['t']));y.append((t,b));t+=len(b)/SR+PAUSA[k].get(n,.14)
    z=np.zeros(int(t*SR)+SR//2,np.float32)
    for s,b in y:z[int(s*SR):int(s*SR)+len(b)]+=b
    import wave;w=wave.open(f'{O}voz/{k}.wav','wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(z/np.abs(z).max()*.9,-1,1)*32767).astype(np.int16).tobytes());w.close();return T,t
def main(k,fm,p=720):
    G={'turco':turco,'eliza':eliza,'pixel':pixel}[k]();T,fin=audio(k);assert len(G)==len(T),(len(G),len(T));W,H=(p*16//9,p) if fm=='16:9' else (p,p*16//9);sh=[];cap=[];tapa=[];f=0
    for n,(g,(a,b,W_,txt)) in enumerate(zip(G,T)):
        F=round((T[n+1][0] if n+1<len(T) else fin+.6)*FPS)-f if n else round(T[1][0]*FPS);P=sum(s['peso'] for s in g);c0=f
        for j,s in enumerate(g):
            d=(c0+F-f) if j==len(g)-1 else max(5,round(F*s['peso']/P));tr,ti=TIN[s['tin']];e=dict(scene=s['esc'],dur=d,gi=0,gn=d,j=0,jn=1,esc=n*10+j,tomas=s['t'],textos=s['x'],p=s['p'],cm=s['cm'] or {},tr=tr,son=[])
            if ti and sh:e['tin']={**ti,'frames':min(ti['frames'],max(1,d-2))}
            if s['esc'] in('mm_tarjeta_blanca','mm_odometro','mm_documento','mm_muro') or s['esc']=='mmo_lamina' and not(s['p'].get('neg') or s['p'].get('vela') or s['p'].get('rx')):e['finish']=dict(vignette=.14,grain=.035,bloom=0,soft=.12,ca=.0012,cap=.98)
            if s['sub'] and s['esc']!='mm_odometro':e['gfx']=[dict(type='mmo_sombra',start=0,dur=d,a=.8 if s['esc']=='mmo_trama' or e.get('finish') else .62,y0=.52 if fm=='16:9' else .46,y1=.86 if fm=='16:9' else .74)]
            sh.append(e);(None if s['sub'] else tapa.append((f,f+d)));f+=d
        lim=c0+F;toks=txt.split()
        for q,(w,t,d) in enumerate(W_):
            g_=int(t*FPS)
            if any(x<=g_<y for x,y in tapa):cap.append(dict(f=g_,clear=True));continue
            w=toks[q] if len(toks)==len(W_) else w;cap.append(dict(f=g_,w=w.strip('.,'),new=(q%2==0 or not cap or 'clear' in cap[-1])))
        cap.append(dict(f=lim-1,clear=True))
    for x,y in tapa:cap.append(dict(f=x,clear=True))
    cap.sort(key=lambda c:(c['f'],'w' in c))
    E=dict(w=W,h=H,fps=FPS,mm=dict(acento='#ff7a1a',fuente='Inter',marca='AI LAB SCHOOL',papel='#efece6'),finish=dict(vignette=.36,grain=.045,bloom=.12,soft=.18,ca=.0014,cap=1,contrast=1.06,saturation=1.04),caption_style=dict(size=.072 if fm=='16:9' else .043,weight='Inter-Medium',color='#ffffff',tracking=-.03,shadow=0,x=.5,y=.875 if fm=='16:9' else .755,max_w=.86,auto=False),shots=sh,captions=cap)
    o=f"{O}edl_{k}{'' if fm=='16:9' else '_916'}.json";json.dump(E,open(o,'w'),ensure_ascii=False);print(o,f,'cuadros',round(f/FPS,1),'s',len(sh),'planos')
main(sys.argv[1],sys.argv[2],int(sys.argv[3]) if len(sys.argv)>3 else 720)
