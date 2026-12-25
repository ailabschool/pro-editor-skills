"""Mapa visual de una pista: espectro, energía, compases y dónde cae la batería.   python3 mapa.py pista.mp3 mapa.jpg [--bpm 96]"""
import argparse, cv2, numpy as np
from medidas import FR, db, mejor_caida, mide
def mapa(p, sale, bpm=None, w=1800):
    M = mide(p, bpm); D = M['dur']; f, P = M['f'], M['P']; X = lambda s: int(s/D*w); g = np.geomspace(30, 10000, 300); i = np.clip(np.searchsorted(f, g), 1, len(f)-1); u = (g-f[i-1])/(f[i]-f[i-1]); Q = db(P); Q = Q[i-1]*(1-u)[:, None]+Q[i]*u[:, None]; Q = np.clip((Q-np.percentile(Q, 99.8)+62)/62, 0, 1)
    im = cv2.applyColorMap((cv2.resize(Q[::-1].astype(np.float32), (w, 300), interpolation=cv2.INTER_AREA)*255).astype(np.uint8), cv2.COLORMAP_INFERNO)
    n = np.interp(np.linspace(0, len(M['nivel'])-1, w), range(len(M['nivel'])), M['nivel']); n = np.clip((n-n.max()+42)/42, 0, 1); e = np.full((130, w, 3), 18, np.uint8)
    for x in range(w): e[130-int(n[x]*112):, x] = (70, 170, 90)
    c = mejor_caida(M); t = (c or 0) % M['compas']
    while t < D: cv2.line(im, (X(t), 0), (X(t), 14), (255, 255, 255), 2); t += M['compas']
    for s in range(0, int(D)+1, 5): cv2.putText(e, f'{s} s', (X(s)+3, 13), 0, .42, (235, 235, 235), 1, cv2.LINE_AA); cv2.line(e, (X(s), 0), (X(s), 130), (80, 80, 80), 1)
    for s, d in M['paros']: cv2.rectangle(e, (X(s), 118), (max(X(s)+2, X(s+d)), 130), (230, 200, 60), -1)
    for s, v in M['caidas']:
        m = s == c; k = (0, 122, 255) if m else (190, 190, 190); cv2.line(im, (X(s), 0), (X(s), 300), k, 3 if m else 1); 
        if m: q = f'caida {s:.2f} s'; cv2.rectangle(im, (min(X(s)+4, w-190), 22), (min(X(s)+184, w-10), 50), k, -1); cv2.putText(im, q, (min(X(s)+12, w-182), 42), 0, .6, (0, 0, 0), 2, cv2.LINE_AA)
    cv2.imwrite(sale, np.vstack([im, e]), [1, 88]); return M
if __name__ == '__main__':
    a = argparse.ArgumentParser(description=__doc__); a.add_argument('pista'); a.add_argument('sale'); a.add_argument('--bpm', type=float); a = a.parse_args(); M = mapa(a.pista, a.sale, a.bpm)
    print(f"{M['dur']:.1f} s · {M['bpm']:.1f} pulsos/min · compás {M['compas']:.3f} s"); print('caídas:', ', '.join(f'{s:.2f} s (+{v:.0f} dB)' for s, v in M['caidas']) or 'ninguna clara'); print('paros:', ', '.join(f'{s:.2f} s ({d:.2f})' for s, d in M['paros'][:12]) or 'ninguno'); print(a.sale)
