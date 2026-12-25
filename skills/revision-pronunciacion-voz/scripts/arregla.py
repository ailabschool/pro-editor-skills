"""Quita una sílaba repetida de la voz SIN mover el resto de la línea de tiempo: corte sincronizado con el tono, empalme corto,
la palabra se alarga un poco (PSOLA, no cambia el tono) y lo que falta se rellena con silencio en el hueco natural más cercano.

  python3 arregla.py voz.mp3 voz_nueva.mp3 casos.json

casos.json, en segundos de la voz original:
  [{"n": "OpenAI 1", "p1": 20.21, "p2": 20.38, "ini": 19.69, "fin": 20.665, "f": 1.10, "hueco": 20.665}]
  p1, p2      dos puntos donde la boca está igual, uno en cada vuelta (dos crestas de F2): lo que hay entre ellos se quita
  ini, fin    la palabra completa
  f           cuánto se alarga lo que queda (1.06 a 1.10; más de 1.15 se nota)
  hueco       un silencio natural pegado a la palabra, antes de ini o desde fin: ahí se rellena
Necesita: pip install praat-parselmouth numpy · ffmpeg"""
import json, os, subprocess, sys, numpy as np, parselmouth
from parselmouth.praat import call
def lee(p):
    q = lambda k: int(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'a:0', '-show_entries', 'stream='+k, '-of', 'csv=p=0', p], capture_output=True, text=True, check=True).stdout.strip().strip(',')); sr, ch = q('sample_rate'), q('channels')
    return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, ch).astype(np.float64), sr
def empalme(x, sr, p1, p2, r=.028, v=.006):
    """Busca t1≈p1 y t2≈p2 con la misma forma de onda (misma fase del tono). Devuelve (parecido, t1, t2).
    La ventana (±6 ms) mide lo que dura el empalme: si es más larga, dos vueltas con tono distinto nunca se parecen."""
    m = x.mean(1); n = int(v*sr); R = int(r*sr); a0, b0 = int(p1*sr), int(p2*sr); mejor = (-9, 0, 0, 0); paso = max(1, sr//8000)
    for i in range(-R, R, paso*4):
        A = m[a0+i-n:a0+i+n]; na = np.linalg.norm(A)+1e-9
        for j in range(-R, R, paso):
            Q = m[b0+j-n:b0+j+n]; c = float(A@Q/(na*(np.linalg.norm(Q)+1e-9)))-.10*(abs(i)+abs(j))/R
            if c > mejor[0]: mejor = (c, a0+i, b0+j, c+.10*(abs(i)+abs(j))/R)
    return mejor[3], mejor[1], mejor[2]
def une(a, b, sr, cf=.010): k = int(cf*sr); w = (np.sin(np.linspace(0, np.pi/2, k))**2)[:, None]; return np.vstack([a[:-k], a[-k:]*(1-w)+b[:k]*w, b[k:]])
def alarga(x, sr, f):
    if abs(f-1) < .01: return x
    return np.stack([call(parselmouth.Sound(x[:, c], sampling_frequency=sr), 'Lengthen (overlap-add)', 75, 300, f).values[0] for c in range(x.shape[1])], 1)
def arregla(x, sr, casos):
    N = len(x)
    for c in sorted(casos, key=lambda c: -c['p1']):      # de atrás para adelante: los tiempos anteriores no cambian
        if not c['ini'] < c['p1'] < c['p2'] < c['fin']: raise SystemExit(f"{c['n']}: debe cumplirse ini < p1 < p2 < fin")
        if c['ini'] < c['hueco'] < c['fin']: raise SystemExit(f"{c['n']}: el hueco cae dentro de la palabra; ponlo antes de ini o desde fin")
        q, i1, i2 = empalme(x, sr, c['p1'], c['p2']); k = int(.005*sr); ini, fin, h = int(c['ini']*sr), int(c['fin']*sr), int(c['hueco']*sr)
        g = alarga(une(x[ini:i1+k], x[i2-k:fin], sr), sr, c.get('f', 1.))[:fin-ini]; falta = (fin-ini)-len(g)
        cf = int(.006*sr); w = np.linspace(0, 1, cf)[:, None]; g[:cf] = g[:cf]*w+x[ini:ini+cf]*(1-w); y = np.vstack([x[:ini], g, x[fin:]]); hh = h if h <= ini else h-falta      # el hueco posterior ya se recorrió
        if falta: n = int(.012*sr); A, Q = y[:hh].copy(), y[hh:].copy(); e = np.linspace(1, 0, n)[:, None]**1.5; A[-n:] *= e; Q[:n] *= e[::-1]; y = np.vstack([A, np.zeros((falta, x.shape[1])), Q])
        x = y; print(f"{c['n']}: parecido {q:.3f} · quita {(i2-i1)/sr*1000:.0f} ms · alarga {c.get('f', 1.)} · silencio {falta/sr*1000:.0f} ms · mismo largo: {'sí' if len(x) == N else 'NO'}"+('   ← parecido bajo: mueve p1 o p2 unos 10 ms' if q < .60 else ''))
    return x
def escribe(x, sr, p): subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(sr), '-ac', str(x.shape[1]), '-i', '-']+(['-c:a', 'libmp3lame', '-b:a', '320k'] if p.endswith('.mp3') else ['-c:a', 'pcm_s24le'])+[p], input=x.astype(np.float32).tobytes(), check=True)
if __name__ == '__main__':
    if len(sys.argv) != 4: raise SystemExit(__doc__)
    e, s, j = sys.argv[1:]
    if os.path.abspath(e) == os.path.abspath(s): raise SystemExit('Escribe en otro archivo: la voz original no se toca (es tu única copia buena).')
    x, sr = lee(e); escribe(arregla(x, sr, json.load(open(j, encoding='utf-8'))), sr, s); print(s)
