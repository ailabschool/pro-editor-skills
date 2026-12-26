#!/usr/bin/env python3
"""Base musical sintetizada con NumPy (nadie puede reclamarla): bajo en pulsos, bombo, platillo y colchón, por secciones, con el golpe fuerte donde tú digas.
    pista(dur, golpe=2.6, secciones=[(0, "gancho"), (2.6, "lleno"), (13.7, "tension"), (16, "cierre")], bpm=120, tono=38) → estéreo a 48 kHz
Secciones: gancho (filtrada, sin bombo) · lleno · medio (sin bajo de dieciseisavos) · tension (solo colchón y pulso) · silencio · cierre"""
import numpy as np
from rutas import KIT
import sys; sys.path.insert(0, KIT); import sonido as syn
SR = 48000; hz = lambda n: 440 * 2 ** ((n - 69) / 12)
NIV = {"gancho": dict(colchon=1., pulso=.55, bombo=0, plato=.25, bajo=0), "lleno": dict(colchon=.7, pulso=1., bombo=1., plato=1., bajo=1.), "medio": dict(colchon=.8, pulso=.7, bombo=1., plato=.5, bajo=.35), "tension": dict(colchon=1.1, pulso=.35, bombo=0, plato=0, bajo=0), "silencio": dict(colchon=.12, pulso=0, bombo=0, plato=0, bajo=0), "cierre": dict(colchon=1., pulso=.8, bombo=.7, plato=.4, bajo=.5)}
ACORDES = [(0, 3, 7, 14), (-4, 0, 3, 10), (-7, -4, 0, 7), (-2, 2, 5, 12)]
def _sierra(f, n, arm=14, brillo=1.): t = np.arange(n) / SR; return sum(np.sin(2 * np.pi * f * k * t + k * k) / k ** (1.15 + .5 * (1 - brillo)) for k in range(1, arm + 1) if f * k < 9000).astype(np.float32)
def _env(n, a, r): e = np.exp(-np.arange(n) / SR * r).astype(np.float32); m = max(1, int(a * SR)); e[:m] *= np.linspace(0, 1, m); q = min(n, 480); e[-q:] *= np.linspace(1, 0, q); return e
def pista(dur, golpe=0., secciones=((0, "lleno"),), bpm=120, tono=38, semilla=4):
    n = int(dur * SR) + SR; r = np.random.default_rng(semilla); q = 60 / bpm; seis = q / 4; P = {k: np.zeros((n, 2), np.float32) for k in ("colchon", "pulso", "bombo", "plato", "bajo")}
    def pega(capa, x, t, pan=0., g=1.):
        i = int(t * SR); a = max(0, -i); i = max(0, i); x = x[a:a + max(0, n - i)]; P[capa][i:i + len(x)] += x[:, None] * np.array([1 - max(0, pan), 1 + min(0, pan)], np.float32) * g
    t = np.arange(int(.42 * SR)) / SR; bombo = (np.sin(2 * np.pi * np.cumsum(46 + 110 * np.exp(-t * 34)) / SR) * np.exp(-t * 9)).astype(np.float32); bombo[:240] += syn._pasa(syn._ruido(240, r), 1500, 9000) * .25
    ini = golpe - np.ceil(golpe / (4 * q)) * 4 * q; c = 0; bar = ini
    while bar < dur:
        ac = ACORDES[(c // 1) % 4]; L = int((4 * q + .5) * SR)
        for k, s in enumerate(ac):                                      # colchón: dos sierras apenas desafinadas por nota
            for d, p in ((-.06, -.7), (.07, .7)): x = _sierra(hz(tono + 24 + s + d), L, 9, .3) * np.minimum(1, np.arange(L) / SR / .5) * np.minimum(1, (L - np.arange(L)) / SR / .5); pega("colchon", x.astype(np.float32), bar, p, .05)
        for j in range(16):
            tt = bar + j * seis; s = ac[0]
            if j % 4: pega("bajo", syn._pasa(_sierra(hz(tono + s), int(seis * 1.1 * SR), 10) * _env(int(seis * 1.1 * SR), .003, 11), 30, 500 + 220 * (j % 3)), tt, 0, .34)
            nota = ac[(j * 3) % 4] + (12 if j % 8 > 5 else 0); m = int(.26 * SR); pega("pulso", syn._pasa(_sierra(hz(tono + 36 + nota), m, 8) * _env(m, .002, 17), 200, 5200), tt, .55 * (-1) ** j, .10 * (1. if j % 4 == 0 else .6))
            if j % 2 == 0: m = int((.05 if j % 4 else .025) * SR); pega("plato", syn._pasa(syn._ruido(m, r), 7000, 16000) * _env(m, .001, 70), tt, .2, .16)
        [pega("bombo", bombo, bar + j * q, 0, .62) for j in range(4)]; c += 1; bar += 4 * q
    S = sorted(secciones); o = np.zeros((n, 2), np.float32); ker = np.ones(1440) / 1440
    for k, x in P.items():
        g = np.zeros(n, np.float32)
        for j, (a, s) in enumerate(S): g[int(a * SR):int(S[j + 1][0] * SR) if j + 1 < len(S) else n] = NIV[s][k]
        o += x * np.convolve(g, ker, "same")[:, None].astype(np.float32)
    eco = int(q * .75 * SR); e = o.copy(); e[eco:, 0] += .22 * P["pulso"][:-eco, 1]; e[eco:, 1] += .22 * P["pulso"][:-eco, 0]; e = e[:int(dur * SR)]; f = min(len(e), int(1. * SR)); e[-f:] *= np.linspace(1, 0, f)[:, None] ** 1.3; return e / (np.abs(e).max() + 1e-6) * .8
if __name__ == "__main__": syn.escribir_wav(sys.argv[1], pista(float(sys.argv[2]) if len(sys.argv) > 2 else 16, 2., [(0, "gancho"), (2, "lleno"), (10, "tension"), (12, "cierre")]))
