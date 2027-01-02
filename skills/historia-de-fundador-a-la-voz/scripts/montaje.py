"""montaje.py · arma el video cortándolo con las palabras de la narración.
En tu proyecto:  from montaje import *   (ver ejemplo/montaje_demo.py)
  F(img, mov)          foto fija con cámara virtual        C(toma, seg)  toma de clips/        NEG()  tarjeta negra        E(escena, …)  documento
  L(i, [planos])       planos de la línea i; en='palabra' hace que un plano entre 2 cuadros antes de esa palabra
  bloque(i, 'palabra', renglones)   cifra o remate grande: cada palabra entra cuando la voz la dice
  FU(a, b, texto)      crédito de la fuente del dato
  corre(G)             línea de comandos: info | hoja salida.jpg cols [v] | rinde salida.mp4 [v] | entrega salida.mp4 [v]
                       entrega = render + voz/mezcla.wav si existe + copia final sin metadatos"""
import sys, json, os, subprocess
import filme, voz
from filme import *

filme.carga_modulos()
V = 'v' in sys.argv[2:]
g = Guion()
_pj = f'{filme.P}/voz/palabras.json'
if not os.path.exists(_pj): os.makedirs(f'{filme.P}/voz', exist_ok=True); json.dump(voz.estima(), open(_pj, 'w'), ensure_ascii=False, indent=0)
PAL = json.load(open(_pj)); LIN = voz.lineas()
for p in PAL: p['f'] = round(p['t0']*24); p['g'] = round(p['t1']*24)
LW = [[p for p in PAL if p['l'] == i] for i in range(len(LIN))]
FIN = LW[-1][-1]['g']+round(LIN[-1][2]*24)
ini = lambda i: 0 if i == 0 else (LW[i][0]['f']-2 if i < len(LW) else FIN)          # el corte cae 2 cuadros antes de la palabra

C = lambda c, t=0, **k: {'c': str(c), 't': t, 'curva': 'sale', **k}
NEG = lambda **k: {'e': 'nada', 'bg': 'n', **k}


def E(nombre, **k):
    assert nombre in filme.ESCENAS, f'no existe la escena «{nombre}»; hay: {sorted(filme.ESCENAS)}'
    return {'e': nombre, **k}
def F(img, mov='empuje', **k): return E('foto', img=img, mov=mov, **k)


def pal(i, w):
    """cuadro en que empieza la palabra w (texto o índice) de la línea i"""
    if isinstance(w, int): return LW[i][w]['f']
    for p in LW[i]:
        if p['w'].strip('.,:;¿?¡!') == w.strip('.,:;¿?¡!'): return p['f']
    raise KeyError((i, w))


def L(ii, planos, sub=True, **tk):
    """Planos para la(s) línea(s) ii de la narración. Cada plano puede llevar en='palabra' o en=(línea, 'palabra'): arranca 2 cuadros antes
    de esa palabra; los que no, se reparten parejo. Pone los subtítulos de esas líneas (un grupo a la vez, palabra por palabra)."""
    ii = [ii] if isinstance(ii, int) else list(ii); a = g.F; b = ini(ii[-1]+1); st = [a]; por = tk.pop('por', {})
    if V: tk.setdefault('ancho', .70)
    for q in planos[1:]:
        e = q.pop('en', None)
        if e is None: st.append(None); continue
        li, w = e if isinstance(e, tuple) else (next(i for i in ii if any(p['w'].strip('.,:;¿?¡!') == str(e).strip('.,:;¿?¡!') for p in LW[i])), e)
        st.append(pal(li, w)-2)
    planos[0].pop('en', None); st.append(b)
    for j, x in enumerate(st):                                    # reparte parejo los tramos sin ancla
        if x is None:
            k = next(m for m in range(j, len(st)) if st[m] is not None); p0 = st[j-1]
            for m in range(j, k): st[m] = round(p0+(st[k]-p0)*(m-j+1)/(k-j+1))
    assert all(st[j+1] > st[j] for j in range(len(planos))), f'línea {ii}: dos planos caen en el mismo cuadro o van en desorden {st}; quita uno o cambia su en=…'
    for q, x, y in zip(planos, st, st[1:]): q['d'] = y-x
    g.p((b-a)/12, None, planos)
    if sub:
        for i in ii:
            W, G, pa = LIN[i]; G2 = G+[len(W)]; gr = []
            for u, v in zip(G2, G2[1:]):
                ws = [(W[k][0], LW[i][k]) for k in range(u, v) if W[k][1]]
                if ws: gr.append(ws)
            for n, ws in enumerate(gr):
                s = max(a, ws[0][1]['f']-1)
                e = gr[n+1][0][1]['f']-2 if n+1 < len(gr) else min(ini(i+1)-1, LW[i][-1]['g']+16)
                if not any(W[k][1] for k in range(G2[-2], len(W))) and n == len(gr)-1: e = min(e, next(LW[i][k]['f'] for k in range(len(W)) if not W[k][1])-2)   # lo sigue un bloque grande
                g.X.append({'s': s, 'e': e, 'w': [t for t, _ in ws], 'k': [p['f']-s for _, p in ws], **tk, **por.get(n, {})})
    return a, b


def bloque(i, desde, r, hasta=None, **k):
    """bloque grande cuyas palabras entran con la voz: `desde` = primera palabra dicha de la línea i que pertenece al bloque"""
    j0 = next(n for n, p in enumerate(LW[i]) if p['w'].strip('.,:;¿?¡!') == desde); a = LW[i][j0]['f']-1; b = hasta or ini(i+1)-1
    quita = set(k.pop('salta', ()))
    kf = [p['f']-a for p in LW[i][j0:] if p['w'].strip('.,:;¿?¡!') not in quita]
    g.g(a, b, r, k=kf, **k); return a, b


def FU(a, b, t, **k): g.X.append({'s': a, 'e': b, 'tipo': 'fuente', 't': t, **k})

def etiqueta(texto='RECREACIÓN CON IA', cuales=None):
    """OPCIONAL: solo si quieres el aviso en pantalla. Rótulo discreto sobre los planos hechos con imágenes generadas (cuales = ids; None = todas las fotos)"""
    ev = False
    for q in g.S:
        rec = (q['e'] == 'foto' and (cuales is None or q.get('img') in cuales)) or bool(q.get('placa')) or bool(q.get('mano'))
        if rec: g.X.append({'tipo': 'recre', 't': texto, 's': q['s'], 'e': q['s']+(q.get('entra', 30)+4 if q.get('mano') else q['n']), 'dur': 1 if ev else 5})
        ev = rec


def usadas(q):
    """ids de fotos y tomas de un plano, también las de paneles, mosaicos y collages"""
    o = [q[k] for k in ('c', 'img', 'placa', 'mano', 'obj') if q.get(k)]
    for k in ('imgs', 'imgsv', 'fotos', 'fotosv'): o += [x for x in (q.get(k) or []) if x]
    return {str(x) for z in o for x in (z if isinstance(z, (list, tuple)) else [z])}


def licencias(G):
    """todo lo que sale en pantalla debe estar en fuentes.json con "comercial": true"""
    p = f'{filme.P}/fuentes.json'; T = json.load(open(p)) if os.path.exists(p) else {}
    return sorted(u for u in set().union(*map(usadas, G['S'])) if T.get(u, {}).get('comercial') is not True)


def avisos(G):
    """lo que se nota en pantalla y conviene corregir antes de renderizar"""
    S = G['S']; o = []; cta = {}
    for q in S:
        n = q['n']; nom = ', '.join(sorted(usadas(q))[:2]) or q['e']
        if n < 7 and q['e'] != 'nada': o.append(f"cuadro {q['s']}: «{nom}» dura {n} cuadros; no se alcanza a ver")
        if n > 72 and q['e'] != 'turno': o.append(f"cuadro {q['s']}: «{nom}» dura {n/24:.1f} s; cambia de imagen o de encuadre")
        if q.get('img') or q.get('c'): k = str(q.get('img') or q.get('c')); cta[k] = cta.get(k, 0)+1
    o += [f'«{k}» sale {v} veces; máximo 2, 3 para la imagen que sostiene la historia' for k, v in cta.items() if v > 3]
    r = len(S)/(G['N']/24)*60
    if r < 75: o.append(f'{r:.0f} planos por minuto: el estilo pide de 75 a 115')
    return o


def corre(G):
    m = sys.argv[1] if len(sys.argv) > 1 else 'info'; W, H = (1080, 1920) if V else (1920, 1080); mal = licencias(G)
    print(G['N'], 'cuadros ·', round(G['N']/24, 1), 's ·', len(G['S']), 'planos'); print('LICENCIAS:', 'todo confirmado' if not mal else f'faltan en fuentes.json {mal}')
    if m == 'info':
        for q in G['S']: print(f"{q['s']:5d} {q['n']:4d} {q['e']:8s} {', '.join(sorted(usadas(q)))[:44]:44s} {q.get('mov', '') if isinstance(q.get('mov', ''), str) else '+'.join(q['mov'])} {q.get('tr', '') or ''}")
        for a in avisos(G): print('AVISO', a)
    elif m == 'hoja': filme.hoja(G, [q['s']+int(q['n']*r) for q in G['S'] for r in ((.35, .9) if q['n'] >= 30 else (.6,))], sys.argv[2], W, H, int(sys.argv[3]), 220 if V else 420)
    elif m in ('rinde', 'entrega'):
        assert not mal, 'falta confirmar licencias'; fin = sys.argv[2]; cru = fin if m == 'rinde' else fin[:-4]+'.crudo.mp4'; filme.rinde(G, cru, W, H, 0, G['N'])
        if m == 'entrega':
            mz = f'{filme.P}/voz/mezcla.wav'; med = fin[:-4]+'.union.mp4'
            subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', cru]+(['-i', mz, '-map', '0:v', '-map', '1:a', '-c:a', 'aac', '-b:a', '256k'] if os.path.exists(mz) else [])+['-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-maxrate', '7M', '-bufsize', '14M', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', med], check=True)
            subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sin_metadatos.py'), med, fin], check=True); os.remove(cru); os.remove(med); print('listo:', fin, '' if os.path.exists(mz) else '(sin sonido: no hay voz/mezcla.wav)')
