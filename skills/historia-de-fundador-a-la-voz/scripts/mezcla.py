"""mezcla.py · música, efectos, ambientes y voz en los tiempos del montaje.
   python3 ../scripts/mezcla.py mi_montaje.py      → voz/mezcla.wav a −14 LUFS
Los tiempos salen del montaje: cada plano puede llevar son=['golpe', ('sello', 5)] (nombre, cuadros después del corte) y amb='calle'.
'silencio' es un nombre reservado: en ese plano la música se retira. Los archivos los pones tú en sonido.json:
  {"musica":    {"archivo": "son/pista.mp3", "desde": 0, "nivel": -19},
   "voz":       {"archivo": "voz/voz.mp3", "t0": 0.3},
   "efectos":   {"golpe": {"archivo": "son/golpe.wav", "desde": 0, "dura": 1.5, "nivel": -18}},
   "ambientes": {"calle": {"archivo": "son/calle.wav", "nivel": -38}}}
nivel = sonoridad en LUFS (en efectos, la de su parte más fuerte). Con voz, la música baja 10 dB mientras habla."""
import sys, os, json, re, subprocess, runpy, numpy as np
SR = 48000; lin = lambda d: 10**(d/20)
mont = os.path.abspath(sys.argv[1]); P = os.environ.setdefault('PROYECTO', os.path.dirname(mont)); P = os.path.abspath(P); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.argv = [mont, 'info']
G = runpy.run_path(mont)['G']; N = int(G['N']/24*SR); S = sorted(G['S'], key=lambda q: q['s']); CFG = json.load(open(f'{P}/sonido.json')); falta = set()

def lee(c, dura=None):
    f = os.path.join(P, c['archivo']); r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(c.get('desde', 0))]+(['-t', str(dura)] if dura else [])+['-i', f, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True)
    if r.returncode: sys.exit(f'no pude leer {f}: {r.stderr.decode()[:200]}')
    return np.frombuffer(r.stdout, np.float32).reshape(-1, 2).astype(np.float64)
def mide(x, k='I'):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-af', 'ebur128=peak=true', '-f', 'null', '-'], input=x.astype(np.float32).tobytes(), capture_output=True).stderr.decode(); r = r[r.rfind('Summary'):]
    return float(re.search({'I': r'I:\s+(-?[\d.]+) LUFS', 'P': r'Peak:\s+(-?[\d.]+|-inf)'}[k], r).group(1))
def orillas(x, a=.005, b=.08):
    i, j = min(len(x)//2, int(a*SR)), min(len(x)//2, int(b*SR)); x = x.copy(); x[:i] *= np.linspace(0, 1, i)[:, None]; x[len(x)-j:] *= np.linspace(1, 0, j)[:, None]; return x
def suave(v, ms): k = max(1, int(ms*SR/1000)); c = np.cumsum(np.pad(v, (k, k), 'edge')); return (c[2*k:]-c[:-2*k])[:N]/(2*k)
def pon(B, x, t):
    i = int(t*SR); j = min(N, i+len(x))
    if 0 <= i < j: B[i:j] += x[:j-i]
sones = lambda q: [(z, 0) if isinstance(z, str) else (z[0], int(z[1])) for z in (q.get('son') or [])]

MU, FX, AM, VO = (np.zeros((N, 2)) for _ in range(4)); hay = np.zeros(N)
if CFG.get('voz'):
    x = lee(CFG['voz']); x = x*lin(-16-mide(x)); pon(VO, x, CFG['voz'].get('t0', 0)); e = np.sqrt(suave((VO**2).sum(1), 60)); hay = suave((suave((e > lin(-42)).astype(float), 130) > 0).astype(float), 90)
if CFG.get('musica'):
    c = CFG['musica']; x = lee(c, N/SR+1)
    if len(x) < N: print(f'AVISO la música dura {len(x)/SR:.0f} s y el video {N/SR:.0f} s: el final queda sin pista')
    x = x[:N]; x = orillas(x, .03, 1.5)*lin(c.get('nivel', -19)-mide(x)); MU[:len(x)] = x; cae = np.zeros(N)
    for q in S:
        if any(z == 'silencio' for z, _ in sones(q)): cae[int(q['s']/24*SR):int((q['s']+q['n'])/24*SR)] = 1
    MU *= (lin(-c.get('agacha', 10)*hay)*lin(-24*suave(cae, 120)))[:, None]
EF = {}; n = 0
for q in S:
    for nom, d in sones(q):
        if nom == 'silencio': continue
        c = CFG.get('efectos', {}).get(nom)
        if not c: falta.add(nom); continue
        if nom not in EF: x = orillas(lee(c, c.get('dura', 2))); r = np.sqrt(max((x[i:i+SR//10]**2).mean() for i in range(0, max(1, len(x)-SR//10), SR//50))+1e-12); EF[nom] = x*lin(c.get('nivel', -20))/r
        pon(FX, EF[nom]*lin(-3*(n % 2)*.5), (q['s']+d)/24); n += 1
FX *= lin(-3*hay)[:, None]
i = 0
while i < len(S):                                                       # un ambiente seguido mientras no cambie el lugar
    a = S[i].get('amb'); j = i
    while j+1 < len(S) and S[j+1].get('amb') == a: j += 1
    c = CFG.get('ambientes', {}).get(a) if a and a != 'nada' else None
    if a and a != 'nada' and not c: falta.add('amb:'+a)
    if c: du = (S[j]['s']+S[j]['n']-S[i]['s'])/24; x = lee(c, du+.3); x = orillas(x, .2, .3); pon(AM, x*lin(c.get('nivel', -38))/(np.sqrt((x**2).mean())+1e-9), max(0, S[i]['s']/24-.1))
    i = j+1

X = MU+FX+AM+VO
if not X.any(): sys.exit('sonido.json no tiene nada que suene')
def limita(x, tope):
    p = np.abs(x).max(1); k = int(.004*SR); m = len(p)//k+1; b = np.pad(p, (0, m*k-len(p))).reshape(m, k).max(1); b = np.maximum(b, np.maximum(np.r_[b[1:], 0], np.r_[0, b[:-1]])); g = np.minimum(1, tope/np.maximum(b, 1e-9)); y = 1.; o = []
    for v in g: y = v if v < y else y+(v-y)*.03; o.append(y)
    return x*np.minimum(np.interp(np.arange(len(x)), np.arange(m)*k+k/2, o), tope/np.maximum(p, 1e-9))[:, None]
k = 1.
for _ in range(5):
    Y = limita(X*k, lin(-2.2)); L = mide(Y); k *= lin(-14-L)
    if abs(L+14) < .15: break
os.makedirs(f'{P}/voz', exist_ok=True); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'pcm_s24le', f'{P}/voz/mezcla.wav'], input=Y.astype(np.float32).tobytes(), check=True)
print(f'voz/mezcla.wav · {N/SR:.1f} s · {mide(Y):.1f} LUFS · pico {mide(Y, "P"):.1f} dB · {n} efectos'+(f' · SIN ARCHIVO en sonido.json: {sorted(falta)}' if falta else ''))
if n > 35: print('AVISO más de 35 efectos: suele sonar a plantilla')
