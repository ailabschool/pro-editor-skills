"""Medidas de una pista: tempo, compases, caídas, paros, reparto por bandas. La usan mapa.py, compara.py y caida.py. Solo NumPy, SciPy y ffmpeg."""
import subprocess, numpy as np
from scipy import signal as S
SR = 22050; H = 221; FR = SR/H
BANDAS = [('sub', 25, 60), ('bajo', 60, 120), ('grave', 120, 250), ('cuerpo', 250, 500), ('medio', 500, 2000), ('presencia', 2000, 5000), ('brillo', 5000, 10000)]
def lee(p, sr=SR):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(sr), '-f', 'f32le', '-'], capture_output=True)
    if r.returncode or not r.stdout: raise SystemExit(f'No pude leer {p}: {r.stderr.decode()[:200]}')
    return np.frombuffer(r.stdout, np.float32)
db = lambda e: 10*np.log10(np.asarray(e)+1e-12)
def mide(p, bpm=None):
    x = lee(p); f, _, Z = S.stft(x, SR, nperseg=2048, noverlap=2048-H); A = np.abs(Z); P = A**2; n = P.shape[1]; b = lambda a, c: P[(f >= a) & (f < c)].sum(0)
    L = np.log1p(1e3*A); o = np.maximum(0, np.diff(L, axis=1, prepend=L[:, :1])).sum(0); o = np.maximum(o-S.medfilt(o, 87), 0)      # ataques
    ac = np.correlate(o-o.mean(), o-o.mean(), 'full')[n-1:]; k = np.arange(1, n); B = 60*FR/k; m = (B > 66) & (B < 170); w = np.exp(-.5*(np.log2(B/(bpm or 100))/(.06 if bpm else .7))**2); j = k[m][np.argmax((ac[1:]*w)[m])]
    g = np.convolve(ac, np.hanning(9), 'same'); K = np.arange(1, max(5, min(65, int(n*.8/j)))); T_ = j*np.linspace(.97, 1.03, 601); j = T_[np.argmax([np.interp(K*q, np.arange(n), g).sum() for q in T_])]      # afina con 64 pulsos: un error de 1 % son 0.4 s en 40 s
    t = 60*FR/j; q = int(1.5*FR); E = sum(e/(np.percentile(e, 98)+1e-12) for e in (b(25, 110), b(250, 2500), b(2500, 10000))); c = np.concatenate([[0], np.cumsum(E)]); J = np.zeros(n)
    for a in range(q//2, n-q): J[a] = db((c[a+q]-c[a])/q)-db((c[a]-c[max(0, a-q)])/min(a, q))
    h = 45; Q = SR/h; e = np.concatenate([[0], np.cumsum((x[:len(x)//h*h].reshape(-1, h)**2).mean(1))]); piso = e[-1]/len(e)*1e-3; C = []
    def ancla(s):      # el salto más brusco (60 ms después contra 120 ms antes) a medio segundo a la redonda, en pasos de 2 ms (45 muestras)
        i = np.arange(max(60, int((s-.5)*Q)), min(len(e)-31, int((s+.5)*Q))); return float(i[np.argmax(((e[i+30]-e[i])/30+piso)/((e[i]-e[i-60])/60+piso)*((e[i+30]-e[i])/30+piso)**.5)]/Q) if len(i) else s
    for a in np.argsort(-J)[:6000]:      # caídas: 1.5 s después contra 1.5 s antes
        if J[a] < 2.5 or len(C) >= 9: break
        if all(abs(a-z) > FR*2.5 for z, _, _ in C): C.append((a, ancla(a/FR), float(J[a])))
    T = db(P.sum(0)); z = T < np.percentile(T, 80)-32; G = []; a = None
    for i, v in enumerate(np.append(z, False)):
        if v and a is None: a = i
        if not v and a is not None:
            if (i-a)/FR > .18: G.append((a/FR, (i-a)/FR))
            a = None
    tot = P[(f >= 25) & (f < 10000)].sum(); r = np.array([T[i:i+int(.4*FR)].mean() for i in range(0, max(1, n-int(.4*FR)), int(.2*FR))]); pk = S.find_peaks(o, height=np.percentile(o, 90), distance=int(.09*FR))[0]
    return dict(dur=len(x)/SR, bpm=float(t), compas=240/float(t), caidas=sorted((s, v) for _, s, v in C), paros=G, bandas={nm: float(db(b(a, c).sum()/tot)) for nm, a, c in BANDAS}, vaiven=float(np.percentile(r, 95)-np.percentile(r, 10)), ataques=len(pk)/(len(x)/SR), P=P, f=f, ataque=o, nivel=T)
def mejor_caida(M): return max(M['caidas'], key=lambda c: c[1])[0] if M['caidas'] else None
