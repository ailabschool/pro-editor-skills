"""Sonido del ejemplo: foley CC0 y síntesis de kit/terminal/foley.py, y una música chica hecha aquí con NumPy. Nada que licenciar.

    python3 hacer_sonido.py video_mudo.mp4 salida.mp4      los tiempos son cuadros de build_edl.py (24 fps)
"""
import os, subprocess, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); KIT = os.path.join(AQUI, "..", "..", "kit"); sys.path[:0] = [os.path.join(KIT, "terminal"), KIT]
import foley, sonido as syn
SR, F, P = 48000, 24, (0, 66, 106, 146, 190, 242, 330); FIN = P[-1]; E = []
def ev(tipo, cuadro, db=0., dur=None): E.append((tipo, cuadro / F, db, dur))
def cicla(a, n, cada, db=2): [ev("interruptor" if j % 2 else "tic", a + j * cada, db - j % 3) for j in range(int(n / cada))]          # un clic por cada tipografía
def negativo(c): ev("obt", c, 5); ev("glitch", c, 3); ev("neon", c, 3, .4)

cicla(0, 11, 3); cicla(13, 11, 3); negativo(1); ev("tecla", 13, 3); ev("whoosh", P[0] + 29, 4); ev("hit", 34, 6); ev("sub", 34, 4); negativo(34); ev("neon", 36, 2, 1.)
ev("celular", P[1], 2); ev("tela", P[1] + 3, 0); cicla(P[1] + 5, 9, 3); ev("brillo", P[1] + 14, 2)
ev("gis", P[2] + 2, 7, .9); negativo(P[2] + 4); cicla(P[2] + 5, 9, 3, 0); ev("gis", P[2] + 15, 6, .8)
ev("robot", P[3], 0, .8); ev("contador", P[3] + 4, 6, 1.); cicla(P[3] + 4, 24, 3); ev("aprobado", P[3] + 28, 3)
negativo(P[4] + 1); cicla(P[4], 36, 2, 1); [ev("engrane", P[4] + 7.2 * (j + 1), 3 + j) for j in range(5)]; ev("tono", P[4] + 37, 2)
ev("agua", P[5], -4, 1.6); [ev("tambor", P[5] + c, -2 + j) or cicla(P[5] + c, 6, 2, 0) for j, c in enumerate((5, 12, 19))]; ev("riser", P[5] + 36, 2, .6); ev("hit", P[5] + 36, 7); ev("tambor", P[5] + 36, 4); ev("subdrop", P[5] + 36, 3); negativo(P[5] + 36)


def musica():
    n = int(FIN / F * SR); t = np.arange(n) / SR; x = np.zeros((n, 2), np.float32); hz = lambda m: 440 * 2 ** ((m - 69) / 12)
    for a, b, N, fuerza in ((0, 34, (45, 60, 64), .5), (34, 66, (45, 57, 60, 64), 1), (66, 106, (41, 57, 60, 65), .8), (106, 146, (43, 55, 59, 62), .8), (146, 190, (40, 52, 55, 59), .9), (190, 242, (45, 57, 60, 64), .7), (242, 278, (41, 53, 57, 60), .55), (278, FIN, (48, 55, 60, 64, 67), 1.15)):
        i0, i1 = int(a / F * SR), min(n, int((b + 5) / F * SR)); q = t[i0:i1] - t[i0]; env = np.minimum(1, q / .06) * np.clip((q[-1] - q) / .2, 0, 1)
        for j, m in enumerate(N):
            for d, c in ((-.05, 0), (.05, 1)): x[i0:i1, c] += (np.sin(2 * np.pi * hz(m + d) * q) + .3 * np.sin(4 * np.pi * hz(m + d) * q + j)) * env * fuerza * (.06 if j == 0 else .045)
        for k, c in enumerate(np.arange(a, b, 3)):
            i = int(c / F * SR); d = np.arange(int(.4 * SR)) / SR; m = N[(k * 2 + 1) % len(N)] + (24 if N[(k * 2 + 1) % len(N)] < 50 else 12); g = np.sin(2 * np.pi * hz(m) * d + 1.6 * np.sin(4 * np.pi * hz(m) * d) * np.exp(-d * 20)) * np.exp(-d * 11) * .085 * fuerza; e = min(n, i + len(d)); pan = .5 + .34 * np.sin(k * 2.3); x[i:e, 0] += g[:e - i] * (1 - pan) * 1.6; x[i:e, 1] += g[:e - i] * pan * 1.6
        for c in np.arange(a, b, 12):
            i = int(c / F * SR); d = np.arange(int(.28 * SR)) / SR; g = np.sin(2 * np.pi * (48 * d + 5 * (1 - np.exp(-d * 32)))) * np.exp(-d * 12) * .28 * fuerza; e = min(n, i + len(d)); x[i:e] += g[:e - i, None]
    return x * np.interp(t * F, [0, 3, FIN - 22, FIN - 1], [.6, 1, 1, 0])[:, None]


if __name__ == "__main__":
    mudo, sale = sys.argv[1:3]; dur = FIN / F; n = int(dur * SR); fx = foley.mezcla(E, dur)[:n]; fx[-24000:] *= np.linspace(1, 0, 24000)[:, None]; x = fx * 1.5 + musica()[:n] * .75; syn.escribir_wav(sale + ".wav", np.tanh(x * 1.3) / 1.3)
    subprocess.run(["ffmpeg", "-nostdin", "-y", "-v", "error", "-i", mudo, "-i", sale + ".wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", "loudnorm=I=-14:TP=-2:LRA=11,aresample=192000,alimiter=limit=0.74:level=false:attack=2:release=60,aresample=48000,apad", "-t", str(dur), "-ar", "48000", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", sale], check=True); os.remove(sale + ".wav"); print("listo:", sale)
