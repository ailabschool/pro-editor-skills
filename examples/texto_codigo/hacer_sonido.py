"""Sonido del ejemplo: foley CC0 y síntesis de kit/terminal/foley.py, y una música chica hecha aquí con NumPy. Nada que licenciar.

    python3 hacer_sonido.py video_mudo.mp4 salida.mp4      los tiempos son cuadros de build_edl.py (24 fps)
"""
import os, subprocess, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); KIT = os.path.join(AQUI, "..", "..", "kit"); sys.path[:0] = [os.path.join(KIT, "terminal"), KIT]
import foley, sonido as syn
SR, F, FIN = 48000, 24, 420
P1, P2, P3, P4, P5, P6, P7 = 0, 62, 144, 184, 232, 294, 348          # en qué cuadro empieza cada plano
CALLA = (163, 181)                                                    # «SIN VOZ»: la música se calla de verdad
E = []
def ev(tipo, cuadro, db=0., dur=None): E.append((tipo, cuadro / F, db, dur))

for k in range(14): ev("tecla", P1 + 1 + k * 1.09, 5 + (k % 3)); 
ev("enter", 17, 4); ev("aprobado", 22, 2); ev("codigo_f", 32, 5, .7); ev("riser", 47, 0, .6); ev("hit", 47, 3); ev("sub", 47, 2)
ev("codigo_f", P2 + 5, 5, .7); [ev("tic", P2 + 13 + k, -2 + k % 3) for k in range(0, 14)]; ev("disquete", P2 + 24, 3, .8)
ev("codigo_f", P2 + 46, 5, .7); ev("riser", P2 + 63, 0, .6); ev("hit", P2 + 63, 4); ev("subdrop", P2 + 63, 0)
ev("whoosh_l", P3 + 8, 3); ev("teclitas", P3 + 6, 0, .5); ev("crt_off", CALLA[0], 0)
ev("whoosh", P4 + 4, 3); ev("codigo_f", P4 + 2, 4, .6); [ev("interruptor", P4 + 9 + 4.5 * k, -1 + (k * 5) % 4) for k in range(8)]; ev("pieza", P4 + 20, 0); ev("pieza", P4 + 34, 0)
ev("swish", P5 + 5, 2); [ev("teclitas" if k % 2 else "tecla", P5 + c, -5 if k % 2 else 4, .3) for k, c in enumerate((4, 18, 25, 28, 32))]; ev("monitor_h", P5 + 6, 0); ev("aprobado", P5 + 44, -4)
ev("whoosh", P6 + 5, 3); ev("codigo_f", P6 + 14, 6, .7); ev("tambor", P6 + 16, 2); ev("brillo", P6 + 26, 3)
ev("codigo_f", P7 + 3, 5, 1.2); ev("codigo_f", P7 + 18, 4, .7); ev("riser", P7 + 43, 3, 1.); ev("hit", P7 + 43, 5); ev("tambor", P7 + 43, 3); ev("sub", P7 + 43, 4)


def nota(m): return 440 * 2 ** ((m - 69) / 12)
def musica():
    n = int(FIN / F * SR); t = np.arange(n) / SR; x = np.zeros((n, 2), np.float32); r = np.random.default_rng(2)
    AC = [(0, 144, (38, 57, 62, 65)), (144, 232, (34, 53, 58, 62)), (232, 310, (36, 55, 60, 63)), (310, 391, (41, 57, 60, 65)), (391, FIN, (36, 55, 64, 67))]      # re menor → fa mayor en «TÚ SÍ» → do
    for a, b, N in AC:
        i0, i1 = int(a / F * SR), min(n, int((b + 10) / F * SR)); q = t[i0:i1] - t[i0]; env = np.minimum(1, q / .25) * np.minimum(1, np.maximum(0, (q[-1] - q)) / .4)
        for j, m in enumerate(N):
            for d, p in ((-.06, 0), (.06, 1)): x[i0:i1, p] += (np.sin(2 * np.pi * nota(m + d) * q) + .35 * np.sin(4 * np.pi * nota(m + d) * q + j) * (.6 + .4 * np.sin(q * 2.1 + j))) * env * (.075 if j == 0 else .055)
        for k, c in enumerate(np.arange(a, b, 3)):                                                             # arpegio: una nota cada tres cuadros
            i = int(c / F * SR); d = np.arange(int(.5 * SR)) / SR; m = N[1 + (k * 2) % 3] + (12 if k % 4 else 24); g = np.sin(2 * np.pi * nota(m) * d + 1.2 * np.sin(2 * np.pi * nota(m) * 2 * d) * np.exp(-d * 18)) * np.exp(-d * 9) * (.10 if k % 4 == 0 else .062); e = min(n, i + len(d)); pan = .5 + .32 * np.sin(k * 1.7)
            if i < n: x[i:e, 0] += g[:e - i] * (1 - pan) * 1.6; x[i:e, 1] += g[:e - i] * pan * 1.6
        for c in np.arange(a, b, 12):                                                                          # pulso grave
            i = int(c / F * SR); d = np.arange(int(.3 * SR)) / SR; g = np.sin(2 * np.pi * (46 * d + 5 * (1 - np.exp(-d * 30)))) * np.exp(-d * 11) * .30; e = min(n, i + len(d)); x[i:e] += g[:e - i, None]
    v = np.interp(np.arange(n) / SR * F, [0, 6, 46, 47, CALLA[0] - .5, CALLA[0] + .5, CALLA[1], CALLA[1] + 4, 232, 294, 310, 346, 352, 384, 391, 404, FIN - 1], [.2, .5, .7, 1, 1, 0, 0, .9, .62, .7, 1.15, 1.1, .45, .5, 1.25, 1.1, 0]); return x * v[:, None]


if __name__ == "__main__":
    mudo, sale = sys.argv[1:3]; dur = FIN / F; fx = foley.mezcla(E, dur)[:int(dur * SR)]; a, b = (int(c / F * SR) for c in CALLA); fx[a + 9000:b] *= .12
    x = fx * 1.6 + musica()[:len(fx)] * .62; x = np.tanh(x * 1.3) / 1.3; syn.escribir_wav(sale + ".wav", x)
    subprocess.run(["ffmpeg", "-nostdin", "-y", "-v", "error", "-i", mudo, "-i", sale + ".wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", "loudnorm=I=-14:TP=-2:LRA=11,apad", "-t", str(dur), "-ar", "48000", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", sale], check=True); os.remove(sale + ".wav"); print("listo:", sale)
