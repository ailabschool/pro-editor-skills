#!/usr/bin/env python3
"""Pista de prueba con tempo conocido (numpy puro, libre de derechos).

Genera bombo en cada negra, tarola en 2 y 4, hi-hat en corcheas, pad de acordes (I-V-vi-IV)
y un arpegio tipo piano. Las primeras `intro_compases` llevan solo pad + hat (energia baja)
para probar que el plan alarga planos donde la musica baja.
Escribe tambien <salida>.golpes.json con los tiempos exactos de cada golpe (verdad de referencia).

Uso: python3 musica_prueba.py --bpm 96 --dur 30 --salida musica.wav [--intro-compases 2] [--tono 57]
"""
import argparse, json, wave
import numpy as np

SR = 44100


def env_exp(n, tau):
    return np.exp(-np.arange(n) / (tau * SR))


def bombo(amp=1.0):
    n = int(0.35 * SR); t = np.arange(n) / SR
    f = 45 + 75 * np.exp(-t / 0.03)
    return amp * np.sin(2 * np.pi * np.cumsum(f) / SR) * env_exp(n, 0.12)


def tarola(rng, amp=0.55):
    n = int(0.22 * SR)
    ruido = rng.standard_normal(n)
    ruido = np.convolve(ruido, np.array([1, -0.9]), "same")
    tono = np.sin(2 * np.pi * 190 * np.arange(n) / SR)
    return amp * (0.7 * ruido * env_exp(n, 0.05) + 0.4 * tono * env_exp(n, 0.04))


def hat(rng, amp=0.12):
    n = int(0.04 * SR)
    r = rng.standard_normal(n)
    r = r - np.convolve(r, np.ones(4) / 4, "same")
    return amp * r * env_exp(n, 0.01)


def nota(freq, dur, amp, tau=0.5):
    n = int(dur * SR); t = np.arange(n) / SR
    s = sum(np.sin(2 * np.pi * freq * k * t) / k ** 1.6 for k in (1, 2, 3, 4))
    a = np.minimum(1, t / 0.005)
    return amp * s * a * np.exp(-t / tau)


def pad(freqs, dur, amp):
    n = int(dur * SR); t = np.arange(n) / SR
    s = np.zeros(n)
    for f in freqs:
        for det in (-0.12, 0.0, 0.11):
            s += np.sin(2 * np.pi * f * (1 + det / 100) * t + det)
    a = np.minimum(1, t / 0.4) * np.minimum(1, (dur - t) / 0.3).clip(0, 1)
    s = np.convolve(s, np.ones(24) / 24, "same")  # filtro pasa bajos sencillo
    return amp * s * a / len(freqs)


def mtof(m):
    return 440 * 2 ** ((m - 69) / 12)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bpm", type=float, default=96)
    ap.add_argument("--dur", type=float, default=30)
    ap.add_argument("--salida", default="musica_prueba.wav")
    ap.add_argument("--intro-compases", type=int, default=2)
    ap.add_argument("--tono", type=int, default=57, help="nota MIDI de la tonica (57 = La)")
    ap.add_argument("--semilla", type=int, default=7)
    a = ap.parse_args()
    rng = np.random.default_rng(a.semilla)
    beat = 60.0 / a.bpm
    n = int((a.dur + 2) * SR)
    L = np.zeros(n); R = np.zeros(n)

    def put(sig, t, pan=0.0):
        i = int(round(t * SR)); j = min(n, i + len(sig))
        if i >= n: return
        L[i:j] += sig[:j - i] * (1 - pan) ** 0.5; R[i:j] += sig[:j - i] * (1 + pan) ** 0.5

    T = a.tono
    prog = [[0, 4, 7], [7, 11, 14], [9, 12, 16], [5, 9, 12]]  # I V vi IV
    n_beats = int(a.dur / beat) + 1
    golpes = []
    for k in range(n_beats):
        t = k * beat
        golpes.append(round(t, 6))
        compas, tiempo = divmod(k, 4)
        intro = compas < a.intro_compases
        if tiempo == 0:
            ch = prog[compas % 4]
            put(pad([mtof(T + 12 + x) for x in ch], 4 * beat, 0.22), t)
            put(nota(mtof(T - 12 + ch[0]), 4 * beat, 0.25, tau=1.2), t)
        if not intro:
            put(bombo(1.0 if tiempo == 0 else 0.8), t)
            if tiempo in (1, 3):
                put(tarola(rng), t, 0.1)
        for half in (0, 1):
            put(hat(rng, 0.10 if half else 0.14), t + half * beat / 2, -0.3)
            if not intro:
                ch = prog[compas % 4]
                m = T + 24 + ch[(2 * tiempo + half) % 3]
                put(nota(mtof(m), beat, 0.09, tau=0.25), t + half * beat / 2, 0.25)
    x = np.stack([L, R], 1)[: int(a.dur * SR)]
    fade = int(0.8 * SR); x[-fade:] *= np.linspace(1, 0, fade)[:, None]
    x = x / (np.abs(x).max() + 1e-9) * 0.89
    with wave.open(a.salida, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((x * 32767).astype("<i2").tobytes())
    json.dump({"bpm": a.bpm, "periodo_s": beat, "golpes": [g for g in golpes if g < a.dur],
               "intro_compases": a.intro_compases}, open(a.salida + ".golpes.json", "w"), indent=0)
    print(f"{a.salida}: {a.bpm} bpm, {a.dur} s, {len(golpes)} golpes")


if __name__ == "__main__":
    main()
