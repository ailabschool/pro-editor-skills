#!/usr/bin/env python3
"""Cama musical sintetizada (sin archivos ni licencias de nadie): pulso grave, bajo, arpegio con eco, colchón y platillo, que crecen por secciones.

    v = Term("mi_video", musica=pulso.haz("cama.wav", 18, bpm=120, caidas=[10], calla=[(9.5, 10)]))

raiz = nota MIDI · modo = "menor" | "mayor" | "tenso" · caidas = segundos donde entra todo · calla = tramos en silencio, que hacen que lo siguiente pegue"""
import numpy as np, os, sys
from rutas import KIT
sys.path.insert(0, KIT); import sonido as syn
SR = 48000; AC = {"menor": [(0, 3, 7, 10), (-4, 0, 3, 7), (-9, -5, -2, 3), (-2, 2, 5, 9)], "mayor": [(0, 4, 7, 11), (-3, 0, 4, 7), (-7, -3, 0, 5), (-5, -1, 2, 7)], "tenso": [(0, 3, 7, 12), (0, 3, 8, 12), (0, 3, 6, 12), (-1, 3, 6, 11)]}
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
def _pon(x, a, t, g=1., pan=0.): i = int(t * SR); a = a[:max(0, len(x) - i)]; x[i:i + len(a), 0] += a * g * (1 - max(0, pan)); x[i:i + len(a), 1] += a * g * (1 + min(0, pan))
def haz(ruta, dur, bpm=120, raiz=45, modo="menor", caidas=(0.,), calla=(), arpegio=1., semilla=3):
    r = np.random.default_rng(semilla); b = 60 / bpm; n = int((dur + .5) * SR); sec, arp, pad = [np.zeros((n, 2), np.float32) for _ in range(3)]; T = lambda d: np.arange(int(d * SR)) / SR; lleno = lambda t: any(t >= c - 1e-3 for c in caidas); mudo = lambda t: any(p - 1e-3 <= t < q - 1e-3 for p, q in calla); u = T(.32); bombo = np.sin(2 * np.pi * np.cumsum(42 + 95 * np.exp(-u * 30)) / SR) * np.exp(-u * 11); plat = syn._pasa(syn._ruido(int(.07 * SR), r), 6500, 15000) * np.exp(-T(.07) * 60)
    for k in range(int(dur / b * 4) + 1):
        t = k * b / 4; c = AC[modo][int(t / (4 * b)) % 4]; L = lleno(t)
        if mudo(t) or t > dur - .25: continue
        if k % 4 == 0 and (L or k % 16 == 0): _pon(sec, bombo, t, .95 if L else .6)
        if L and k % 4 == 2: _pon(sec, plat, t, .20, .3)
        if L and k % 2 == 1: _pon(sec, plat, t, .07, -.4)
        if k % 2 == 0 and (L or k % 8 < 4): v = T(b * .46); f = hz(raiz - 12 + c[0]); _pon(sec, np.tanh(1.6 * (np.sin(2 * np.pi * f * v) + .35 * np.sin(4 * np.pi * f * v))) * np.exp(-v * 7) * (0.55 if k % 4 == 0 else 1), t, .30)
        if arpegio and (L or k % 2 == 0): v = T(.5); f = hz(raiz + 24 + c[(k * 3 + k // 5) % 4] + (12 if k % 7 == 3 else 0)); a = (np.sin(2 * np.pi * f * v) + .4 * np.sin(4 * np.pi * f * v) * np.exp(-v * 14)) * np.exp(-v * 9); [_pon(arp, a, t + e * b * .75, .11 * arpegio * g * (1 if L else .6), p) for e, g, p in ((0, 1, .2), (1, .45, -.6), (2, .2, .6))]
    for k in range(int(dur / (4 * b)) + 1):
        t = k * 4 * b
        if t >= dur: break
        v = T(4 * b + .6); e = np.minimum(1, v / .5) * np.minimum(1, (v[-1] - v) / .6)
        for j, m in enumerate(AC[modo][k % 4]): f = hz(raiz + 12 + m); [_pon(pad, (np.sin(2 * np.pi * f * d * v + j) + .3 * np.sin(4 * np.pi * f * d * v)) * e, t, .045, p) for d, p in ((.997, -.7), (1.003, .7))]
    x = sec + arp + pad; g = np.ones(n, np.float32)
    for p, q in calla: a, z_ = int(p * SR), int(q * SR); g[a:z_] = 0
    g = np.convolve(g, np.ones(960) / 960, "same"); g[int((dur - .5) * SR):] *= np.linspace(1, 0, len(g) - int((dur - .5) * SR)); x = np.tanh(x * g[:, None] * 1.1)[:int(dur * SR)]; syn.escribir_wav(ruta, x); return ruta
if __name__ == "__main__": haz(sys.argv[1] if len(sys.argv) > 1 else "pulso.wav", 16, caidas=[8], calla=[(7.5, 8)])
