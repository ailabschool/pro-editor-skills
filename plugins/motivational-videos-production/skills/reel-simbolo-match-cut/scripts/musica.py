#!/usr/bin/env python3
"""Música y efectos generados por código (sin derechos) para reels cortos.

  python3 musica.py --bpm 96 --dur 13.5 --estilo pluck --eventos video_mudo_eventos.json --salida audio.wav

Estilos:
  pluck   : marimba/pluck en corcheas + bombo suave en cada tiempo (flat lay, branding)
  festivo : pluck + campanitas + palmas en 2 y 4 (temporada)
  pad     : colchón lento + piano disperso + pulso grave (simbólico, match cut)
Efectos por evento (de *_eventos.json):
  entrada_pop -> «toc» de madera; entrada_deslizar -> roce de papel; entrada_caer -> golpe sordo;
  mosaico -> tics por paso; corte -> nada (el corte ya cae en el golpe); match -> golpe grave + aire
Salida: WAV 48 kHz estéreo, picos a -6 dBFS (la normalización final la hace mezcla.sh).
"""
import argparse, json, math, wave
import numpy as np

SR = 48000
ESCALAS = {"mayor": [0, 2, 4, 7, 9], "menor": [0, 3, 5, 7, 10]}


def nota(midi):
    return 440.0 * 2 ** ((midi - 69) / 12)


def env(n, a=0.005, d=0.3):
    t = np.arange(n) / SR
    return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / max(d, 1e-4))


def pluck(f, dur, brillo=0.5):
    n = int(dur * SR)
    t = np.arange(n) / SR
    s = np.sin(2 * np.pi * f * t) + brillo * 0.5 * np.sin(2 * np.pi * 2 * f * t) + brillo * 0.2 * np.sin(2 * np.pi * 4.01 * f * t)
    return s * env(n, 0.002, 0.18 + 40 / f)


def bombo(dur=0.35):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = 50 + 70 * np.exp(-t * 30)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.001, 0.12)


def ruido_filtrado(dur, lp=0.15, seed=0):
    n = int(dur * SR)
    x = np.random.default_rng(seed).normal(0, 1, n)
    y = np.zeros(n)
    a = lp
    for i in range(1, n):  # pasa-bajos de un polo (barato y suficiente)
        y[i] = y[i - 1] + a * (x[i] - y[i - 1])
    return y / (np.abs(y).max() + 1e-9)


def pad(f, dur):
    n = int(dur * SR)
    t = np.arange(n) / SR
    s = sum(np.sin(2 * np.pi * f * k * (1 + 0.002 * j) * t) / k for k in (1, 2, 3) for j in (-1, 1))
    a = np.minimum(1, t / 0.8) * np.minimum(1, (dur - t) / 0.8)
    return s * np.clip(a, 0, 1)


def suma(*xs):
    """Suma señales de distinta longitud (rellena con ceros)."""
    n = max(len(x) for x in xs)
    out = np.zeros(n)
    for x in xs:
        out[:len(x)] += x
    return out


def mezclar(dst, src, t, g=1.0, pan=0.0):
    i = int(t * SR)
    if i >= len(dst) or i + len(src) <= 0:
        return
    src = src[: len(dst) - i]
    l, r = math.cos((pan + 1) * math.pi / 4), math.sin((pan + 1) * math.pi / 4)
    dst[i:i + len(src), 0] += src * g * l
    dst[i:i + len(src), 1] += src * g * r


def musica(bpm, dur, estilo, raiz=57, modo="mayor", seed=1):
    out = np.zeros((int(dur * SR) + SR, 2))
    tb = 60 / bpm
    esc = ESCALAS[modo]
    rng = np.random.default_rng(seed)
    acordes = [0, 5, 3, 4]  # grados (I–vi–IV–V en mayor)
    nb = int(dur / tb) + 1
    for b in range(nb):
        t = b * tb
        grado = acordes[(b // 4) % 4]
        base = raiz + [0, 2, 4, 5, 7, 9, 11][grado] if modo == "mayor" else raiz + [0, 2, 3, 5, 7, 8, 10][grado]
        if estilo in ("pluck", "festivo"):
            mezclar(out, bombo(), t, 0.55)
            for k in range(2):  # corcheas
                m = base + 12 + esc[rng.integers(0, len(esc))]
                mezclar(out, pluck(nota(m), 0.6, 0.6), t + k * tb / 2, 0.22, rng.uniform(-0.5, 0.5))
            if b % 4 == 0:
                mezclar(out, pad(nota(base), 4 * tb), t, 0.06)
            if estilo == "festivo":
                if b % 2 == 1:
                    mezclar(out, ruido_filtrado(0.12, 0.6, b) * env(int(0.12 * SR), 0.001, 0.03), t, 0.18)
                if b % 4 == 3:
                    mezclar(out, pluck(nota(base + 31), 1.2, 0.9), t + tb / 2, 0.08, 0.6)
        elif estilo == "pad":
            if b % 4 == 0:
                for iv in (0, 7, 16):
                    mezclar(out, pad(nota(base - 12 + iv), 4 * tb + 0.5), t, 0.05)
                mezclar(out, bombo(0.6), t, 0.35)
            if rng.random() < 0.45:
                m = base + 12 + esc[rng.integers(0, len(esc))]
                mezclar(out, pluck(nota(m), 1.5, 0.3), t, 0.16, rng.uniform(-0.4, 0.4))
    return out[: int(dur * SR)]


def efectos(out, eventos, bpm):
    for e in eventos:
        t, k = e["t"], e["tipo"]
        if k == "entrada_pop":
            s = suma(pluck(900, 0.08, 1.0) * 0.5, ruido_filtrado(0.03, 0.5, int(t * 100)) * env(int(0.03 * SR), 0.0005, 0.006))
            mezclar(out, s, t, 0.35)
        elif k == "entrada_deslizar":
            n = int(0.35 * SR)
            s = ruido_filtrado(0.35, 0.25, int(t * 100)) * np.sin(np.linspace(0, np.pi, n)) ** 2
            mezclar(out, s, max(0, t - 0.05), 0.22)
        elif k == "entrada_caer":
            mezclar(out, suma(bombo(0.25) * 0.7, pluck(300, 0.1, 0.2) * 0.3), t + 0.25, 0.4)
        elif k == "mosaico":
            pasos = int(e.get("dur", 1.0) * 7.5)
            for i in range(pasos):
                mezclar(out, pluck(2400 + 150 * (i % 3), 0.03, 0.2), t + i / 7.5, 0.06, (-1) ** i * 0.4)
        elif k == "match":
            n = int(1.2 * SR)
            aire = ruido_filtrado(1.2, 0.05, 7) * np.linspace(1, 0, n) ** 2
            mezclar(out, bombo(0.9), t, 0.6)
            mezclar(out, aire, t, 0.18)
        elif k == "sube":  # aire que crece hacia un momento (riser)
            d = e.get("dur", 1.0)
            n = int(d * SR)
            s = ruido_filtrado(d, 0.2, 3) * np.linspace(0, 1, n) ** 2
            mezclar(out, s, t - d, 0.2)
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--bpm", type=float, required=True)
    ap.add_argument("--dur", type=float, required=True)
    ap.add_argument("--estilo", default="pluck")
    ap.add_argument("--raiz", type=int, default=57)
    ap.add_argument("--modo", default="mayor")
    ap.add_argument("--eventos")
    ap.add_argument("--sin_musica_hasta", type=float, default=0.0, help="silencio de música al inicio (s)")
    ap.add_argument("--fin_seco", action="store_true", help="corta la música en seco en el último cuadro")
    ap.add_argument("--salida", default="audio.wav")
    a = ap.parse_args()
    out = musica(a.bpm, a.dur, a.estilo, a.raiz, a.modo)
    if a.sin_musica_hasta > 0:
        out[: int(a.sin_musica_hasta * SR)] = 0
    if not a.fin_seco:
        n = int(0.4 * SR)
        out[-n:] *= np.linspace(1, 0, n)[:, None]
    if a.eventos:
        out = efectos(out, json.load(open(a.eventos)), a.bpm)
    out = out / (np.abs(out).max() + 1e-9) * 10 ** (-6 / 20)
    w = wave.open(a.salida, "wb")
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((out * 32767).astype("<i2").tobytes())
    w.close()
    print(a.salida)
