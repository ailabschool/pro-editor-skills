"""Ver la sílaba repetida: espectrograma con F1 (rojo, qué tan abierta está la boca) y F2 (azul, qué tan adelante va la lengua).

  python3 formantes.py antes.png "voz.mp3@19.4@1.7@OpenAI antes" "voz_nueva.mp3@19.4@1.7@OpenAI después"
  python3 formantes.py --cuenta voz.mp3@20.07@0.60          # cuántas «a» hay entre dos «i»: valles de F2

Cada tramo es ruta@inicio@duración@título. Necesita: pip install praat-parselmouth numpy scipy matplotlib · ffmpeg"""
import os, subprocess, sys, tempfile, numpy as np, parselmouth
from scipy.signal import find_peaks, medfilt
def carga(p, a, d):
    o = tempfile.NamedTemporaryFile(suffix='.wav', delete=False).name; subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(a), '-t', str(d), '-i', p, '-ac', '1', '-ar', '24000', o], check=True); s = parselmouth.Sound(o); os.remove(o); return s
def curvas(s, tope=5200):
    """tope: 5200–5500 Hz para voz aguda, 5000 para voz grave."""
    f = s.to_formant_burg(time_step=.01, max_number_of_formants=5, maximum_formant=tope); T = np.arange(0, s.duration, .01); I = s.to_intensity(minimum_pitch=90)
    F = [np.array([f.get_value_at_time(k, x) for x in T]) for k in (1, 2)]; ok = np.array([(I.get_value(x) or 0) > I.values.max()-28 for x in T]) & ~np.isnan(F[1]); return T, F[0], F[1], ok
def valles(s, prom=200):
    """Segundos (dentro del tramo) donde F2 baja y vuelve a subir: una por cada «a» entre sonidos «i/e»."""
    T, F1, F2, ok = curvas(s); y = medfilt(np.interp(T, T[ok], F2[ok]), 5); k, _ = find_peaks(-y, prominence=prom); return [float(T[i]) for i in k if ok[i]]
def dibuja(sale, L):
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    fig, ax = plt.subplots(len(L), 1, figsize=(13, 3.3*len(L))); ax = np.atleast_1d(ax)
    for x, (p, a, d, t) in zip(ax, L):
        s = carga(p, a, d); sp = s.to_spectrogram(window_length=.008, maximum_frequency=5000); db = 10*np.log10(sp.values+1e-12); x.pcolormesh(sp.x_grid()+a, sp.y_grid(), db, vmin=db.max()-55, cmap='Greys', shading='flat'); T, F1, F2, ok = curvas(s)
        x.plot(T[ok]+a, F1[ok], '.', color='#d11', ms=7, label='F1'); x.plot(T[ok]+a, F2[ok], '.', color='#06c', ms=7, label='F2'); x.set(title=t, ylim=(0, 4000), xlim=(a, a+d), ylabel='Hz'); x.set_xticks(np.arange(round(a, 1), a+d, .1)); x.grid(alpha=.3); x.legend(loc='upper right', ncol=2)
    ax[-1].set_xlabel('segundos'); plt.tight_layout(); plt.savefig(sale, dpi=80); print(sale)
if __name__ == '__main__':
    A = sys.argv[1:]
    if len(A) < 2: raise SystemExit(__doc__)
    T = [x.split('@', 3) for x in A[1:]]; T = [(x[0], float(x[1]), float(x[2]), x[3] if len(x) > 3 else os.path.basename(x[0])) for x in T]
    if A[0] == '--cuenta':
        for p, a, d, t in T: v = valles(carga(p, a, d)); print(f'{t}: {len(v)} «a» en {[round(a+x, 2) for x in v]}'+('  ← una de más' if len(v) > 1 else ''))
    else: dibuja(A[0], T)
