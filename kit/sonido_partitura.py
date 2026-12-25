#!/usr/bin/env python3
"""Partitura sonora: efectos con motivo, música original y mezcla para un video de hipercorte hecho por código.

  python3 kit/sonido_partitura.py edl.json video.mp4 -o final.mp4                          # decide por reglas a partir del EDL
  python3 kit/sonido_partitura.py edl.json video.mp4 -o final.mp4 --voz voz.wav            # con voz (la música cede lo medido)
  python3 kit/sonido_partitura.py edl.json video.mp4 -o final.mp4 --efectos son.json       # reproduce una partitura sonora medida
  python3 kit/sonido_partitura.py edl.json --wav pista.wav --caracter asombro              # solo el audio
  python3 kit/sonido_partitura.py edl.json --lista                                         # qué sonaría, sin escribir nada

Todo se sintetiza aquí con NumPy y semilla fija: ni muestras de terceros ni melodías copiadas. El EDL necesita fps y shots[] con dur;
si además trae scene ("mm_<rol>"), tr (corte | barrido/zoom | desenfoque | suave | destello | negativo | negro), textos y gi/gn/j/jn,
cada escena suena a lo que es: el odómetro a trinquete, la terminal a teclas, el chat a aviso, el tablero a papel y chinche.
Las proporciones por transición, los desfases y los niveles salen de medir 30 videos del estilo (REGLAS, abajo).
Salida estéreo a −14 LUFS con pico real ≤ −1 dB. Junto al video escribe <salida>.sonido.json con cada efecto."""
import os, sys, json, argparse, subprocess, tempfile
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from sonido import SR, leer, envolvente, escribir_wav, _pasa
try: from scipy import signal as _sg
except ImportError: _sg = None
TAU = 2*np.pi; F32 = np.float32
# ───────── medido en 30 videos (son/TABLA.md) ─────────
REGLAS = {  # fracción de transiciones de cada clase que llevan ese efecto encima (30 videos, 3509 cortes)
 "corte": {"impacto": 0.11, "barrido": 0.21, "subida": 0.01, "tic": 0.02, "golpe_seco": 0.03},
 "barrido/zoom": {"impacto": 0.19, "barrido": 0.31, "subida": 0.04, "tic": 0.03, "papel": 0.01},
 "desenfoque": {"impacto": 0.17, "barrido": 0.23, "tic": 0.04},
 "suave": {"impacto": 0.12, "barrido": 0.16, "golpe_seco": 0.03},
 "destello": {"impacto": 0.25, "sub_bajada": 0.03, "barrido": 0.4, "tic": 0.02, "golpe_seco": 0.02},
 "negativo": {"impacto": 0.17, "barrido": 0.36},
 "negro": {"impacto": 0.15, "barrido": 0.25}}
DESF = {"barrido": 0., "subida": 0., "impacto": 0., "tic": 0.}          # segundos del acento contra el corte
NIVEL = {"impacto": -4, "sub_bajada": -4, "barrido": -14, "subida": -16, "tic": -12, "golpe_seco": -11, "papel": -13, "metal": -15, "ding": -15, "glitch": -13, "tecleo": -15, "pop": -13, "trinquete": -14, "tictac": -16, "chinche": -13}
POR_MIN = 68.; DUCK = -1.; NIVEL_MUSICA = -12.
CARACTER = {"tension": dict(bpm=100, raiz=38, ac=[(0, 3, 7, 14), (-4, 0, 3, 10), (5, 8, 12, 15), (-5, -1, 2, 8)], comp=2, brillo=.8), "asombro": dict(bpm=88, raiz=41, ac=[(0, 4, 7, 14), (2, 6, 9, 16), (-3, 0, 4, 11), (5, 9, 12, 16)], comp=2, brillo=1.2),
            "melancolia": dict(bpm=76, raiz=36, ac=[(0, 3, 7, 14), (-4, 0, 3, 7), (3, 7, 10, 14), (-2, 2, 5, 12)], comp=2, brillo=.65), "impulso": dict(bpm=124, raiz=40, ac=[(0, 3, 7, 10), (-2, 2, 5, 12), (-4, 0, 3, 10), (-2, 2, 5, 9)], comp=2, brillo=1.05)}

# ───────── piezas de síntesis ─────────
def suave_lp(x, lo, hi):
    """Pasabanda de pendiente natural (24 dB por octava arriba, 12 abajo): sin el filo de un filtro ideal."""
    n = len(x); L = 1 << int(np.ceil(np.log2(n+2048))); f = np.fft.rfftfreq(L, 1/SR); G = 1/np.sqrt(1+(f/hi)**8)*(f/lo)**2/np.sqrt(1+(f/lo)**4); return np.fft.irfft(np.fft.rfft(x, L)*G, L)[:n].astype(F32)
def tt(d): return np.arange(max(8, int(d*SR)), dtype=F32)/SR
def dbg(d): return 10**(d/20)
def seno(f, n, fase=0.): return np.sin(TAU*np.cumsum(np.broadcast_to(np.asarray(f, np.float64), (n,)))/SR+fase).astype(F32)
def cae(t, tau): return np.exp(-t/max(tau, 1e-4)).astype(F32)
def filo(x, a=.002, b=.01):
    a, b = int(a*SR), int(b*SR); x = np.array(x, F32); sh = (slice(None), None) if x.ndim > 1 else slice(None)
    if a: x[:a] *= np.linspace(0, 1, a, dtype=F32)[sh]
    if b: x[-b:] *= np.linspace(1, 0, b, dtype=F32)[sh]
    return x
def soplo(n, fc, bw, g, rng, ancho=.55):
    """Ruido estéreo con filtro que se mueve: cada cuadro de 1024 lleva su propio centro (Hz), ancho (octavas) y ganancia."""
    M, H = 1024, 256; K = n//H+5; u = np.clip(np.arange(K)*H/max(1, n), 0, 1); ej = np.linspace(0, 1, len(fc)); c = np.interp(u, ej, fc); w = np.interp(u, np.linspace(0, 1, len(bw)), bw) if np.ndim(bw) else np.full(K, bw); a = np.interp(u, np.linspace(0, 1, len(g)), g)
    f = np.fft.rfftfreq(M, 1/SR)+20.; L2 = (np.log2(f[None]/c[:, None])/w[:, None])**2; G = (np.exp(-.5*L2)+.14*np.exp(-.07*L2))*(a/np.sqrt(c*w))[:, None]; z = rng.standard_normal((3, K, len(f), 2)).astype(F32); z = z[..., 0]+1j*z[..., 1]; r = np.sqrt(ancho)
    o = np.zeros((2, n+M*3), F32); W = np.hanning(M).astype(F32)
    for k in (0, 1):
        y = np.fft.irfft((z[2]*np.sqrt(1-ancho)+z[k]*r)*G, M).astype(F32)*W
        for q in range(4): s = y[q::4].ravel(); s = s[:o.shape[1]-q*H]; o[k, q*H:q*H+len(s)] += s
    return o[:, M//2:M//2+n].T.copy()
def modos(d, fs, taus, amps, rng, abre=.0):
    """Cuerpo resonante: suma de modos con su propia caída; `abre` separa los canales por fase."""
    t = tt(d); o = np.zeros((len(t), 2), F32)
    for f, ta, a in zip(fs, taus, amps):
        if f < SR*.45: p = rng.uniform(0, TAU); e = cae(t, ta)*a; o[:, 0] += np.sin(TAU*f*t+p)*e; o[:, 1] += np.sin(TAU*f*(1+abre*.002)*t+p+abre)*e
    return o
def est(x, pan=0.): x = np.asarray(x, F32); a = (pan+1)*np.pi/4; return np.stack([x*np.cos(a), x*np.sin(a)], 1)*1.414 if x.ndim == 1 else x*np.array([np.cos(a), np.sin(a)], F32)*1.414
def chasquido(rng, lo=1500, hi=9000, tau=.004, d=.03): t = tt(d); return _pasa(rng.standard_normal(len(t)).astype(F32), lo, hi)*cae(t, tau)
def pon(o, x, i):
    i = int(i); a = max(0, -i); n = min(len(x)-a, len(o)-i-a)
    if n > 0: o[i+a:i+a+n] += x[a:a+n]
def nivel(x):
    """Nivel del instante más fuerte (ventana de 21 ms), la misma medida que usó el detector."""
    m = x.mean(1); p = np.convolve(m*m, np.ones(1024, F32)/1024, "same") if len(m) < 6000 else np.add.reduceat(m*m, np.arange(0, len(m), 512))/512; return float(np.sqrt(p.max())*.87+1e-9)

# ───────── efectos: cada uno devuelve (estéreo, segundos hasta el acento, envío a reverberación) ─────────
def impacto(d, at, v, rng, **k):
    d = max(.05, min(d or .5, 2.2)); v %= 6; f1, f0, tau, dis = ((46, 150, .02, 1.6), (52, 210, .012, 1.), (38, 110, .035, 2.6), (60, 260, .009, 1.2), (42, 170, .028, 3.4), (49, 130, .02, 1.))[v]; t = tt(d*1.35+.12); n = len(t); tau = min(tau, d*.25); kb = max(d/2., .024)
    f = f1*(1+.25*np.exp(-t/(d*.5)))+f0*np.exp(-t/tau); cu = np.tanh(seno(f, n)*cae(t, kb)*dis)/np.tanh(dis); sub = seno(f1*.5*(1+.3*np.exp(-t/.2)), n)*cae(t, d/1.7)*(.35 if d > .4 else .12)
    golpe = chasquido(rng, 900, 7500, .0035, .04); nudo = modos(.16, np.array([190, 287, 431, 612])*(1+.12*v), (.035, .025, .018, .012), (1, .7, .5, .35), rng, .5); aire = soplo(n, (1400, 420, 160), 1.1, np.r_[1, .45, .18, .05, 0], rng, .8)
    x = est(cu*.95+sub); pon(x, est(golpe)*(.5, .3, .22, .7, .35, .25)[v], 0); pon(x, nudo*(.28, .5, .12, .45, .2, .3)[v], 0); x += aire/(np.abs(aire).max()+1e-6)*(.2, .12, .34, .1, .28, .4)[v]; return filo(x, .0006, .05), 0., .16+.1*(d > .6)
def sub_bajada(d, at, v, rng, **k):
    d = max(.6, min(d or 1., 2.6)); t = tt(d*1.25); n = len(t); a, b = ((118, 31), (96, 34), (150, 38), (82, 28))[v % 4]; f = b+(a-b)*np.exp(-t/(d*.33)); x = np.tanh(1.7*seno(f, n))*.8+.16*seno(f*2, n); x *= np.minimum(1, t/.006)*np.clip(1-t/t[-1], 0, 1)**.7*cae(t, d*.75); x = est(x)
    x += soplo(n, (900, 260, 90), .9, np.r_[1, .5, .2, 0], rng, .9)*.012; pon(x, est(chasquido(rng, 300, 4000, .006, .05))*.35, 0); return filo(x, .001, .08), 0., .14
def barrido(d, at, v, rng, **k):
    """Whoosh: el filtro sube hasta el acento y cae después (Doppler), cruza de un lado al otro y lleva una lengua grave debajo."""
    d = max(.16, min(d or .4, 1.6)); at = min(max(at or d*.6, .07), d*.92); v %= 7; n = int(d*SR); q = at/d; u = np.linspace(0, 1, 48); s = np.where(u < q, (u/q), 1-(u-q)/max(1e-3, 1-q)); lo, hi, bw = ((320, 2600, .75), (240, 1700, .6), (700, 5200, .8), (160, 950, .8), (420, 3600, .45), (260, 2200, 1.1), (900, 3000, .35))[v]
    e = np.where(u < q, (.03+.97*np.sin(s*np.pi/2)**(2.2+.4*(v % 3)))*np.minimum(1, u/.04), np.sin(np.maximum(s, 0)*np.pi/2)**(1.8+.5*(v % 2))); fc = lo*(hi/lo)**np.where(u < q, s**.8, 1-.8*(1-np.clip(s, 0, 1))); x = soplo(n, fc, bw, e, rng, .5); x /= np.abs(x).max()+1e-6
    y = soplo(n, fc*.32, .6, e**1.4, rng, .3); x += y/(np.abs(y).max()+1e-6)*(.5 if v in (0, 1, 3, 5) else .22)
    if v == 6: t = tt(d)[:n]; w = np.interp(np.arange(n), np.linspace(0, n, 48), e); m = np.sin(TAU*np.cumsum(np.interp(np.arange(n), np.linspace(0, n, 48), fc*.5))/SR); x[:len(t)] *= (.72+.28*m[:len(t)])[:, None]
    pan = np.interp(np.arange(n), [0, n*q, n], np.array([-.75, 0, .75])*(1 if rng.random() < .5 else -1)); a = (pan+1)*np.pi/4; x[:, 0] *= np.cos(a)*1.41; x[:, 1] *= np.sin(a)*1.41; return filo(x, .004, .02), at, .2
def subida(d, at, v, rng, **k):
    d = max(.6, min(d or 1.4, 4.)); at = min(max(at or d*.95, d*.6), d); n = int(d*SR); t = tt(d)[:n]; u = np.linspace(0, 1, 64); q = at/d; s = np.minimum(u/q, 1); e = (.03+.97*s**1.75)*np.where(u > q, np.maximum(0, 1-(u-q)/max(1e-3, 1-q))**1.5, 1); x = soplo(n, 300*(18+6*(v % 3))**s, .55, e, rng, .7); x /= np.abs(x).max()+1e-6
    ei = np.interp(np.arange(n), np.linspace(0, n, 64), e).astype(F32); f = (110, 98, 130.8, 82.4)[v % 4]*2**(np.minimum(t/at, 1)*(1 if v % 2 else 1.58)); trem = .6+.4*np.sin(TAU*np.cumsum(4+13*np.minimum(t/at, 1)**2)/SR)
    ton = sum(np.tanh(1.5*seno(f*m*(1+de), n, p)) for m, de, p in ((1, .004, 0), (1.5, -.005, 1), (2, .006, 2)))*ei*trem*.11; x[:, 0] += ton; x[:, 1] += np.roll(ton, 260); return filo(x, .02, .012), at, .22
def tic(d, at, v, rng, **k):
    v %= 7; t = tt(.09)
    if v in (0, 4): x = np.zeros_like(t); a = chasquido(rng, 1800, 9500, .0022, .02); b = chasquido(rng, 1100, 6000, .0035, .03); pon(x, a, 0); pon(x, b*.8, int((.034 if v == 0 else .021)*SR)); pon(x, chasquido(rng, 3000, 9000, .012, .04)*.16, int(.008*SR)); x = est(x)     # obturador: dos golpes de cortina
    elif v in (1, 5): x = modos(.07, np.array([2350, 3710, 5480, 7120])*(1 if v == 1 else .72), (.006, .005, .0035, .0025), (1, .8, .6, .4), rng, .6); pon(x, est(chasquido(rng, 2500, 11000, .0012, .01)), 0)                                              # interruptor
    elif v == 2: x = modos(.08, (1240, 1985, 3130, 4400), (.012, .008, .005, .003), (1, .6, .4, .3), rng, .3); pon(x, est(chasquido(rng, 1500, 8000, .0015, .015))*.7, 0)                                                                                             # madera
    elif v == 3: x = est(chasquido(rng, 2800, 12500, .0065, .05)*(1+.5*np.sin(TAU*310*tt(.05))))                                                                                                                                                                          # uña en papel
    else: x = np.zeros_like(t); [pon(x, chasquido(rng, 2000, 9000, .0018, .012)*g, int(c*SR)) for c, g in ((0, .5), (.011, 1), (.027, .45))]; x = est(x)                                                                                                                       # trinquete de cámara
    return x, 0., .07
def golpe_seco(d, at, v, rng, **k):
    v %= 5; d = max(.08, min(d or .16, .7))
    if v == 0: x = modos(d+.1, (268, 409, 655, 1010, 1490), (.05, .04, .025, .016, .01), (1, .8, .6, .4, .3), rng, .5); pon(x, est(chasquido(rng, 900, 7000, .003, .03)), 0)
    elif v == 1: n = int((d+.12)*SR); x = np.zeros((n, 2), F32); [pon(x, est(_pasa(rng.standard_normal(3000).astype(F32), 700, 6000)*cae(tt(3000/SR)[:3000], tau), p)*g, int(c*SR)) for c, g, tau, p in ((0, .6, .004, -.3), (.009, .8, .004, .3), (.019, 1, .03+d*.18, 0))]
    elif v == 2: t = tt(d+.1); x = est(np.tanh(2.2*seno(170+260*np.exp(-t/.012), len(t))*cae(t, d*.32))); pon(x, est(chasquido(rng, 1400, 8000, .008, .05))*.8, 0)
    elif v == 3: x = modos(d+.12, np.array([340, 522, 790, 1230, 1900, 2750]), (.03, .05, .03, .03, .02, .012), (.8, 1, .7, .6, .5, .3), rng, .9); pon(x, est(chasquido(rng, 500, 3500, .006, .05))*1.2, 0)
    else: x = soplo(int((d+.05)*SR), (2600, 900, 500), .9, np.r_[1, .4, .12, 0], rng, .6); x /= np.abs(x).max()+1e-6; pon(x, est(chasquido(rng, 300, 2500, .008, .06))*.9, 0)
    return filo(x, .0004, .02), 0., .15
def metal(d, at, v, rng, **k):
    d = max(.2, min(d or .6, 2.)); b = (612, 845, 508, 1130)[v % 4]; m = np.array([1, 1.483, 2.07, 2.71, 3.36, 4.18, 5.43, 6.79, 8.21, 9.92])*rng.uniform(.985, 1.015, 10); x = modos(d*1.3, b*m, d*.42/m**.45, 1/m**.35*rng.uniform(.6, 1, 10), rng, 1.2); pon(x, est(chasquido(rng, 2500, 11000, .006, .05))*2.2, 0); return filo(x, .0004, .04), 0., .24
def ding(d, at, v, rng, **k):
    d = max(.3, min(d or .8, 2.4)); b = (1174.7, 987.8, 1318.5, 1568.)[v % 4]; m = np.array([.5, 1, 2.0, 2.99, 4.17, 5.43, 6.8]); x = modos(d*1.4, b*m, d*.45*np.array([.9, 1, .55, .4, .25, .16, .1]), (.22, 1, .4, .26, .2, .12, .08), rng, .8); pon(x, est(chasquido(rng, 1800, 9000, .003, .02))*.55, 0); return filo(x, .001, .06), 0., .3
def papel(d, at, v, rng, **k):
    """Papel: miles de crujidos minúsculos sobre un roce; la mano acelera y suelta."""
    d = max(.12, min(d or .28, 1.1)); n = int((d+.05)*SR); u = np.linspace(0, 1, n); e = np.interp(u, *((((0, .1, .35, .6, 1), (0, 1, .35, .8, 0)), ((0, .25, .55, 1), (0, .6, 1, 0)), ((0, .05, .3, 1), (.2, 1, .3, 0)), ((0, .4, .5, .75, 1), (0, .9, .25, 1, 0)))[v % 4])); im = (rng.random(n) < .011*e)*rng.standard_exponential(n); gr = np.convolve(im, np.exp(-np.arange(90)/16)*rng.standard_normal(90), "same")
    x = _pasa(gr.astype(F32), 900, 11000); r = soplo(n, (2100, 3600+500*(v % 3), 1900), .8, np.interp(np.linspace(0, 1, 40), u[::max(1, n//200)], e[::max(1, n//200)]), rng, .7); x = est(x/(np.abs(x).max()+1e-6), rng.uniform(-.3, .3))*.9+r/(np.abs(r).max()+1e-6)*.5; return filo(x, .002, .02), (at or 0.), .08
def glitch(d, at, v, rng, **k):
    d = max(.08, min(d or .2, .7)); n = int(d*SR); x = np.zeros((n, 2), F32); c = 0
    while c < n:
        L = int(SR*rng.choice((.008, .013, .021, .034, .05))); y = rng.integers(0, 5); t = np.arange(L)/SR
        s = (np.sign(np.sin(TAU*rng.choice((90, 180, 360, 1440, 2900))*t))*.5 if y == 0 else np.round(rng.standard_normal(L)*2)/3 if y == 1 else np.repeat(rng.standard_normal(L//12+1), 12)[:L]*.8 if y == 2 else np.sin(TAU*(3200-2400*t/(L/SR))*t)*.6 if y == 3 else np.zeros(L))
        pon(x, est(s.astype(F32), rng.uniform(-.8, .8)), c); c += L
    return filo(x, .0005, .003), 0., .06
def tecla(rng, g=1., grande=False):
    x = np.zeros((int(.13*SR), 2), F32); b = (1450 if not grande else 760)*rng.uniform(.88, 1.14); p = rng.uniform(-.35, .35); pon(x, est(chasquido(rng, 1500, 8500, .0022, .02), p), 0); pon(x, modos(.07, (b, b*1.62, b*2.45, b*3.3), (.011, .008, .005, .003), (.7, .5, .35, .2), rng, .5), 0)
    pon(x, est(seno(170*rng.uniform(.9, 1.1), int(.04*SR))*cae(tt(.04), .009), p)*.5, 0); pon(x, est(chasquido(rng, 2200, 9500, .0016, .015), p)*rng.uniform(.22, .4), int(rng.uniform(.055, .085)*SR)); return x*g
def tecleo(d, at, v, rng, ts=None, n=None, **k):
    ts = np.asarray(ts, float)-ts[0] if ts else np.sort(np.cumsum(rng.uniform(.06, .13, n or max(3, int((d or .6)/.095))))-.06); x = np.zeros((int((ts[-1]+.2)*SR), 2), F32); [pon(x, tecla(rng, rng.uniform(.65, 1), j % 6 == 5), c*SR) for j, c in enumerate(ts)]; return x, 0., .07
def pop(d, at, v, rng, **k):
    """Aviso de mensaje: burbuja que se abre + dos notas de marimba suave."""
    a = (587.3, 659.3, 523.3, 698.5)[v % 4]; t = tt(.42); f = 240+520*np.minimum(t/.05, 1)**.6; x = est(seno(f, len(t))*cae(t, .022)*.9)
    for c, m, g in ((.0, 1, .55), (.075, 1.335, .7)): pon(x, modos(.3, a*m*np.array([1, 3.93, 9.2]), (.075, .022, .008), (1, .28, .1), rng, .4)*g, c*SR)
    return filo(x, .001, .03), 0., .16
def trinquete(d, at, v, rng, paros=(1.,), **k):
    """Tambor de dígitos: dientes que se espacian al frenar y un tope por dígito."""
    d = max(.25, d or .8); x = np.zeros((int((d+.25)*SR), 2), F32); c = 0.
    while c < d*.94: q = c/d; pon(x, est(chasquido(rng, 1700, 7500, .0026, .02), .25*np.sin(c*9))*(.45+.3*rng.random())+modos(.02, (rng.uniform(900, 1150), 2300), (.004, .003), (.5, .4), rng), c*SR); c += .021+.085*q**2.2
    for p in paros: pon(x, modos(.14, np.array([410, 705, 1190, 1840])*rng.uniform(.95, 1.05), (.03, .022, .014, .009), (1, .8, .5, .35), rng, .5)*.9+0, p*d*SR); pon(x, est(chasquido(rng, 900, 7000, .004, .03))*1.1, p*d*SR)
    return x, 0., .1
def tictac(d, at, v, rng, paso=.5, **k):
    x = np.zeros((int(((d or 2)+.12)*SR), 2), F32)
    for j, c in enumerate(np.arange(0, d or 2, paso)): b = 2650 if j % 2 == 0 else 2050; pon(x, modos(.09, (b, b*1.51, b*2.2, 510), (.010, .007, .004, .02), (1, .7, .4, .25), rng, .5)+0, c*SR); pon(x, est(chasquido(rng, 2500, 10000, .001, .01))*.8, c*SR)
    return x, 0., .22
def chinche(d, at, v, rng, **k):
    x = np.zeros((int(.3*SR), 2), F32); p, a, _ = papel(.16, 0, v, rng); pon(x, p*.35, 0); pon(x, est(chasquido(rng, 1500, 8000, .002, .02))*.9, .085*SR); t = tt(.12); pon(x, est(seno(150+120*np.exp(-t/.01), len(t))*cae(t, .022)), .087*SR); return x, .085, .09
SINT = dict(impacto=impacto, sub_bajada=sub_bajada, barrido=barrido, subida=subida, tic=tic, golpe_seco=golpe_seco, metal=metal, ding=ding, papel=papel, glitch=glitch, tecleo=tecleo, pop=pop, trinquete=trinquete, tictac=tictac, chinche=chinche)
GRAVE = ("impacto", "sub_bajada")

def reverbera(x, seg, brillo, rng, pre=.012):
    """Sala por convolución con ruido que decae, distinto en cada canal; los agudos mueren antes."""
    t = tt(seg*1.3); r = rng.standard_normal((len(t), 2)).astype(F32); y = np.zeros_like(x)
    for c in (0, 1):
        h = _pasa(r[:, c], 180, 1800)*cae(t, seg/5.5)+_pasa(r[:, c], 1800, 5000+5000*brillo)*cae(t, seg/9.)*.7; h = np.r_[np.zeros(int((pre+.004*c)*SR), F32), h]; h /= np.sqrt((h**2).sum())
        if _sg is not None: y[:, c] = _sg.oaconvolve(x[:, c], h)[:len(x)]
        else: L = 1 << int(np.ceil(np.log2(len(x)+len(h)))); y[:, c] = np.fft.irfft(np.fft.rfft(x[:, c], L)*np.fft.rfft(h, L), L)[:len(x)]
    return y

# ───────── del EDL a la partitura de efectos ─────────
MOTIVO = (("odometro", "contador ano_corre rodillo fichero rueda_nombres"), ("terminal", "codigo compu renglon teletipo trama"), ("chat", "mensaje llamado"), ("tablero", "mural mesa_cenital"), ("periodicos", "periodico"), ("papel", "pagina hoja libro carpeta expediente ficha fieltro recorte collage papel documento frase_foto tarjetas_apiladas gis lista tinta lamina"), ("grafica", "tendencia grafica escalera"), ("logo", "cierre estandarte"), ("titulo_cine", "rotulo emblema"),
          ("viaje", "planeta globo tunel lente_barril viaje cuarto3d constelacion llanura camino domo"), ("dossier", "visor tele pantalla reticula3d plano_tecnico interfaz falla rastreo senal"), ("muro", "mosaico losetas celdas ajedrez rejilla placas muro"), ("fotos_flotantes", "fotos ventanas_viajan pieza piezas_numeradas carrusel"), ("palabra", "palabra titulo_detras"))
EXACTO = {"metraje", "retrato", "rafaga", "lateral", "palabra", "titulo_detras", "tarjeta_blanca", "tarjeta_negra", "frase_foto", "fotos_flotantes", "ventana", "ventana_vertical", "panel", "muro", "tablero", "periodicos", "documento", "odometro", "dossier", "chat", "terminal", "grafica", "editorial", "papel", "objeto", "titulo_cine", "logo", "negro"}
def rol_sonoro(s):
    """Qué suena una escena: por su nombre exacto (mm_<rol>) o por palabras de su nombre en las familias mma_/mmb_/mmc_."""
    r = str(s.get("scene", "")); r = r.split("_", 1)[1] if r[:2] == "mm" and "_" in r else r; p = s.get("p") or {}
    if r in EXACTO: return r
    for m, ks in MOTIVO:
        if any(k in r for k in ks.split()): return m
    if r in ("texto", "toma", "lamina"):
        tam = max([float(z) for z in [p.get("tam"), *(p.get("tams") or [])] if isinstance(z, (int, float))] or [0])
        if tam >= .13 and s.get("textos"): return "palabra"
        if r == "lamina": return "papel" if p.get("deco") else "tarjeta_blanca"
        if p.get("fondo") == "negro" and s.get("textos"): return "tarjeta_negra"
    return "metraje"
def planos(edl):
    fps = float(edl.get("fps", 24)); S = []; t = 0.
    for k, s in enumerate(edl.get("shots", [])): d = s["dur"]/fps; S.append(dict(k=k, t=t, d=d, rol=rol_sonoro(s), tr=s.get("tr") or ("barrido/zoom" if s.get("tin") else "corte"), j=s.get("j", 0), jn=s.get("jn", 1), gd=s.get("gn", s["dur"])/fps, X=s.get("textos") or [], p=s.get("p") or {})); t += d
    return S, t, fps
def reglas(edl, semilla):
    """Efectos con motivo primero (lo que la escena ES) y después los de transición, por cuotas medidas y no por azar puro."""
    S, dur, fps = planos(edl); rng = np.random.default_rng(semilla); E = []; paros = []; q = {}
    def mas(t, tipo, d=None, db=0., **k):
        if -.05 <= t < dur-.04: E.append(dict(t=max(0., float(t)), tipo=tipo, dur=d, db=NIVEL[tipo]+db, **k))
    dens = [sum(abs(z["t"]-s["t"]) < 1.5 for z in S) for s in S]; ult = {"paro": -9., "imp": -9.}
    for s in S:
        t, g, X, r = s["t"], s["gd"], s["X"], s["rol"]
        if s["j"] == 0:
            if r == "odometro":
                Y = X if s["jn"] == 1 and X else (X or ["1969"])[:1]; h = g/len(Y)
                for b, x in enumerate(Y): L = max(1, len(str(x))); F = min(18/fps, h*.45); mas(t+b*h, "trinquete", F, paros=[.5+.5*(c+1)/L for c in range(L)]); mas(t+b*h+F, "golpe_seco", .2, -3)
            elif r == "terminal": 
                Y = X or ["buscando"]; [mas(t+b*g/len(Y), "tecleo", n=max(4, min(26, int(min(len(x), g/len(Y)/.055))))) for b, x in enumerate(Y)]
            elif r == "chat": N = max(4, len(X)); [mas(t+b*g*.85/N, "pop", .3, -2*(b % 2)) for b in range(N)]
            elif r == "tablero":
                N = max(4, min(8, int(s["p"].get("n") or 6))) if str(s["p"].get("n") or 6).isdigit() else 6; P = max(1, min(N, max(s["jn"], int(g/1.3)))); mas(t, "papel", .3)
                for b in range(P): b and mas(t+b*g/P+.06, "barrido", .34, at=.18); mas(t+b*g/P+(.36 if b else .3), "chinche", .2, -2)
            elif r in ("papel", "periodicos", "documento", "frase_foto"): m = max(1, min(4 if r in ("periodicos", "documento") else 2, len(X), 1+int(g/.8))); t-ult.get("pap", -9) > 1.1 and [mas(t+b*g*.72/m, "papel", .32 if r != "periodicos" else .22, 0 if b == 0 else -3) for b in range(m)]; ult["pap"] = t if t-ult.get("pap", -9) > 1.1 else ult["pap"]; r == "periodicos" and mas(t+.05, "golpe_seco", .14)
            elif r == "objeto" and "reloj" in str(s["p"].get("objeto", "")): mas(t, "tictac", g)
            elif r == "objeto" and "cuaderno" in str(s["p"].get("objeto", "")): mas(t, "papel", .4)
            elif r in ("palabra", "titulo_detras"): mas(t, "impacto", .75, 2); r == "titulo_detras" and mas(t, "sub_bajada", 1.2, -3)
            elif r == "viaje": mas(t+min(.9, g*.5), "barrido", min(1.5, g*.9), 0, at=min(.9, g*.5)); mas(t, "sub_bajada", min(1.6, g), -4)
            elif r == "titulo_cine": mas(t, "sub_bajada", 1.4)
            elif r == "dossier": mas(t, "glitch", .18); mas(t+.22, "tic")
            elif r in ("fotos_flotantes", "ventana", "ventana_vertical"): mas(t, "barrido", .36, -2, at=.16)
            elif r in ("muro", "panel"): m = 3 if r == "panel" else 6; [mas(t+b*.085, "tic", None, -b*.6) for b in range(m)]
            elif r == "grafica": mas(t+g*.9, "subida", min(3., g*.85), -3); mas(t+g*.9, "ding", .7, -3)
            elif r == "editorial": mas(t, "golpe_seco", .18, 1)
            elif r == "tarjeta_blanca": mas(t, "golpe_seco" if len(X) < 2 else "tic", .12)
            elif r == "logo": mas(t, "barrido", .7, 2, at=.5); mas(t+min(.5, g*.4), "impacto", 1.6, 3); mas(t+min(.5, g*.4), "ding", 1.8)
            if r in ("tarjeta_negra", "negro") and t > 2 and t-ult["paro"] > 9 and dur-t > 3: h = min(max(.35, g*.6), 1.1); paros.append([round(t-.03, 3), round(t+h, 3)]); ult["paro"] = t; t+h < dur-1 and mas(t+h, "impacto", .9, 2)
        if r == "rafaga" and s["j"] and s["t"]-ult.get("raf", -9) >= .1: mas(t, "tic", None, -2+(s["j"] % 2)); ult["raf"] = t; continue
        if s["k"] == 0: continue
        R = REGLAS.get(s["tr"], REGLAS["corte"]); fz = (1.2 if s["j"] == 0 else .85)*min(1.4, max(.65, s["d"]/.6)); aqui = {"impacto" if e["tipo"] == "sub_bajada" else e["tipo"] for e in E if abs(e["t"]-t) < .12}
        for tipo, p in R.items():
            c = (s["tr"], tipo); q[c] = q.get(c, .5)+p*fz-(tipo in aqui)                                     # lo que ya puso el motivo cuenta en la cuota
            q[c] = max(q[c], -1.)
            if q[c] >= 1:
                q[c] -= 1
                if tipo in GRAVE and t-ult["imp"] < .7: q[c] += .6; continue
                if tipo == "subida" and (t < 2 or any(e["tipo"] == "subida" and abs(e["t"]-t) < 6 for e in E)): continue
                largo = {"barrido": .3+.25*rng.random()+(.15 if s["tr"] in ("suave", "desenfoque") else 0), "impacto": .3+.5*min(1, s["d"]/1.5), "subida": 1.1+rng.random()}.get(tipo); mas(t+DESF.get(tipo, 0), tipo, largo, float(rng.uniform(-2.5, 1.5))); tipo in GRAVE and ult.update(imp=t)
    if not paros and dur > 14:       # todo video necesita un vacío: el cambio de escena más cercano al 62 %
        C = [s["t"] for s in S if s["j"] == 0 and dur*.35 < s["t"] < dur*.85]
        if C: c = min(C, key=lambda c: abs(c-dur*.62)); paros.append([round(c-.42, 3), round(c, 3)]); mas(c, "impacto", 1.1, 3)
    for a, b in paros:               # aire antes del paro y nada encima de él
        E[:] = [e for e in E if not a < e["t"] < b-.02]; a > 3 and mas(a, "subida", 1.5, 1)
    E.sort(key=lambda e: e["t"]); lim = max(4, int(POR_MIN*dur/60)); fam = lambda e: "g" if e["tipo"] in GRAVE else "b" if e["tipo"] in ("barrido", "subida") else e["tipo"]; O = []
    PRI = {"papel": -6, "tic": -5, "golpe_seco": -2, "glitch": -2}; peso = lambda e: e["db"]-NIVEL[e["tipo"]]+PRI.get(e["tipo"], 3)
    for e in E:
        z = next((o for o in reversed(O[-6:]) if fam(o) == fam(e) and e["t"]-o["t"] < (.09 if e["tipo"] == "tic" else .16)), None)
        if z is None or e["tipo"] in ("tecleo", "trinquete"): O.append(e)
        elif e["db"] > z["db"] and z["tipo"] not in ("tecleo", "trinquete"): O.remove(z); O.append(e)
    while len(O) > lim: O.remove(min(O, key=peso))                                          # tope de densidad: se van primero los tics y papeles más flojos
    cv = np.interp(np.arange(0, dur, 1.), [s["t"] for s in S], np.array(dens, float)) if S else np.zeros(1); cv = np.convolve(np.pad(cv, 2, mode="edge"), np.ones(5)/5, "valid"); cv = (cv-cv.min())/(np.ptp(cv)+1e-6); u = np.linspace(0, 1, len(cv)); cv = .55*cv+.45*np.interp(u, (0, .08, .3, .55, .68, .9, 1), (.55, .35, .6, .8, .5, 1, .75))
    return O, dict(curva=[round(float(NIVEL_MUSICA-4+8*c), 1) for c in cv], paros=paros, tramos=[], ducking_db=DUCK), dur

# ───────── música original ─────────
def tabla(arm, L=2048): p = np.arange(L)/L*TAU; w = sum(a*np.sin(p*(h+1)) for h, a in enumerate(arm)); return (w/np.abs(w).max()).astype(F32)
def onda(f, n, T, fase=0.): return T[((np.arange(n)*(f*len(T)/SR)+fase*len(T)).astype(np.int64)) % len(T)]
def hz(m): return 440*2**((m-69)/12)
def musica(dur, M, car, semilla, cortes):
    """Bajo en corcheas, colchón que cambia de acorde, piano escaso, percusión por secciones y subidas; la energía sigue la curva."""
    C = CARACTER[car]; n = int(dur*SR); rng = np.random.default_rng(semilla+91); raiz = C["raiz"]+int(rng.integers(-2, 3)); bus = {k: np.zeros((n, 2), F32) for k in ("bajo", "colchon", "piano", "perc")}; cv = np.array(M.get("curva") or [NIVEL_MUSICA]*int(dur+1), float); cv = np.maximum(cv, -45); lo, hi = np.percentile(cv, 15), np.percentile(cv, 92); en = np.clip(((cv-lo)/(hi-lo+3.))*.72+.28, 0, 1) if len(cv) > 3 else np.full(len(cv), .6); en = np.convolve(np.pad(en, 1, mode="edge"), (.25, .5, .25), "valid"); E = lambda t: float(np.interp(t, np.arange(len(en))+.5, en))
    # tramos: cada pista medida conserva su tempo y su fase; el cambio cae en el corte más cercano
    Tr = sorted([z for z in M.get("tramos") or [] if z.get("bpm")], key=lambda z: z["t0"]); G = []
    if not Tr: G = [(0., dur, 60/float(M.get("bpm") or C["bpm"]), float(M.get("fase") or 0.))]
    for i, z in enumerate(Tr):
        a = 0. if i == 0 else G[-1][1]; b = dur if i == len(Tr)-1 else (z["t1"]+Tr[i+1]["t0"])/2
        if i < len(Tr)-1 and len(cortes): c = min(cortes, key=lambda c: abs(c-b)); b = c if abs(c-b) < 2 else b
        bt = 60/z["bpm"]; G.append((a, b, bt, z.get("fase", 0.)))
    medida = "tramos" in M and M.get("medida"); late = lambda t: not medida or any(z["t0"]-2 < t < z["t1"]+2 for z in Tr)      # sin pulso medido, la música queda en colchón, bajo largo y piano
    saw = tabla([1/(h+1) for h in range(24)]); suave = tabla([1, .42, .2, .12, .05, .03]); cal = tabla([1, 0, .33, 0, .16, 0, .08]); notas = {}
    def bajo(m, d, ac):
        k = ("b", m, round(d, 3), ac)
        if k not in notas: t = tt(d); x = np.tanh(1.6*(onda(hz(m), len(t), saw)*(.25+.75*cae(t, .05))*.55+seno(hz(m), len(t))*.9)); x = suave_lp(x, 26, 380 if not ac else 800); notas[k] = est(filo(x*np.clip(1-t/t[-1], 0, 1)**.6*np.minimum(1, t/.004), 0, .01))
        return notas[k]
    def piano(m, g):
        k = ("p", m)
        if k not in notas: r = np.random.default_rng(m); h = np.arange(1, 11); f = hz(m)*h*np.sqrt(1+.0004*h*h); x = modos(2.6, f, 1.1*(60/m)**1.5/h**.7, 1/h**1.25*np.where(h % 7 == 0, .3, 1), r, .35); pon(x, est(chasquido(r, 250, 2600, .01, .05))*.5, 0); notas[k] = filo(x, .002, .3)
        return notas[k]*g
    t = tt(.34); bombo = est(np.tanh(1.8*seno(47+125*np.exp(-t/.022), len(t))*cae(t, .1))); pon(bombo, est(chasquido(rng, 1200, 6000, .002, .02))*.1, 0); caja = golpe_seco(.2, 0, 1, rng)[0]*.75; pon(caja, est(seno(188, int(.09*SR))*cae(tt(.09), .025))*.5, 0); platos = [est(chasquido(rng, 6500, 12500, ta, .09), p) for ta, p in ((.012, .25), (.016, -.3), (.03, .1), (.011, -.1))]; tamb = [est(seno(f+60*np.exp(-tt(.4)/.03), int(.4*SR))*cae(tt(.4), .11), p) for f, p in ((92, -.3), (73, .3), (61, 0))]
    Gp = np.array(M.get("golpes") or [])
    for gi, (a, b, bt, fase) in enumerate(G):
        while bt > .8: bt /= 2
        tr = raiz+(0, 3, -2, 5, 0, -4)[gi % 6]; tr -= 12*(tr > 43); ac = C["ac"] if gi % 2 == 0 else C["ac"][2:]+C["ac"][:2]; lento = bt < .42; comp = 4*bt; t0 = fase+np.ceil((a-fase)/bt-1e-6)*bt; cb = C["comp"]*(2 if lento else 1); nb = int((b-a)/bt)+2; mot = [int(z) for z in rng.integers(0, 4, 4)]; hue = rng.random(16) < .34
        for c in range(int(np.ceil((b-a)/(comp*cb)))+1):                                   # colchón: tres voces desafinadas por nota, filtro que respira con la energía
            ta = t0-bt*0+c*comp*cb if c else a; tb = min(b, t0+(c+1)*comp*cb)
            if ta >= b or tb-ta < .05: continue
            ch = ac[c % len(ac)]; nn = int((tb-ta+.5)*SR); x = np.zeros((nn, 2), F32); w = E((ta+tb)/2); u = np.arange(nn)/SR
            for z, iv in enumerate(ch):
                f = hz(tr+12+iv+(12 if iv < 3 and z else 0))
                for de, p in ((-.0032, 0), (.0028, 1)): x[:, p] += (onda(f*(1+de), nn, suave, rng.random())*(1-.45*w)+onda(f*(1-de*.6), nn, saw, rng.random())*(.1+.32*w)*C["brillo"])*(.8 if z else 1.)
            for p in (0, 1): x[:, p] = suave_lp(x[:, p], 95, 650+2600*w*C["brillo"])
            x *= (.8+.2*np.sin(TAU*u/(bt*8)+c))[:, None]; pon(bus["colchon"], filo(x, .25 if c else .02, .5)*.16, ta*SR)
        for i in range(-1, nb*2):                                                          # corcheas
            tm = t0+i*bt/2
            if tm < a-.001 or tm >= b-.02: continue
            be = i//2; w = E(tm); ch = ac[int(max(0, tm-t0)/(comp*cb)) % len(ac)]; s8 = i % 8; bar = i//8; ruido = float(rng.normal(0, .004))
            pl = late(tm); choca = len(Gp) and np.abs(Gp-tm).min() < .13                          # bajo y bombo ceden el lugar al golpe de la edición
            if not choca and w > .12 and (pl and (w > .45 or i % 2 == 0) or not pl and s8 == 0): m = tr-12+ch[0]+(12 if s8 == 7 and w > .7 else 0); m += 12*(m < 28); pon(bus["bajo"], bajo(m, bt*.5*(.92 if s8 % 4 else 1.15) if pl else bt*3.6, pl and s8 % 4 == 0)*(.62 if s8 % 4 == 0 else .4), tm*SR)
            if hue[(i+bar) % 16] and w < .93 and i % 2 == (0 if w < .5 else i % 2): iv = ch[mot[(i//2) % 4]]; pon(bus["piano"], piano(tr+24+iv+(12 if (i//4) % 3 == 2 else 0), .34*rng.uniform(.6, 1)), (tm+abs(ruido)*2)*SR)
            if not pl: continue
            if lento: i2, s8 = i//2 if i % 2 == 0 else None, (i//2) % 8
            else: i2 = i
            if i2 is not None:
                if not choca and (w > .4 and (s8 in (0, 4) if w > .6 else s8 == 0) or w > .8 and s8 == 3): pon(bus["perc"], bombo*(.9 if s8 != 3 else .5), tm*SR)
                if w > .58 and s8 in ((2, 6) if w > .75 else (6,)): pon(bus["perc"], caja*.42, tm*SR)
                if w > .3 and w <= .62 and s8 in (3, 5) and bar % 2: pon(bus["perc"], tamb[(i+bar) % 3]*.5, tm*SR)
            if w > .5: pon(bus["perc"], platos[i % 4]*(.16 if i % 2 else .1)*rng.uniform(.7, 1), (tm+ruido)*SR)
            if w > .85: pon(bus["perc"], platos[(i+1) % 4]*.07, (tm+bt/4)*SR)
    v = np.ones(n, F32)                                                                      # el bombo respira: todo lo sostenido cede 3 dB en cada golpe
    k = np.abs(bus["perc"]).max(1)[::480]; k = np.convolve(k, np.r_[np.zeros(9), np.exp(-np.arange(10)/3.5)], "same"); v -= .3*np.interp(np.arange(n), np.arange(len(k))*480, np.clip(k*1.2, 0, 1)).astype(F32)
    mus = (bus["bajo"]*.8+bus["colchon"]*.95)*v[:, None]+bus["piano"]*.8+bus["perc"]*.72; return mus+reverbera(bus["piano"]*.5+bus["colchon"]*.25+bus["perc"]*.1, 2.4, .5, rng, .02)*.5, G

# ───────── mezcla ─────────
REGISTRO = dict(sub=-3, grave=-7, medio=-11, agudo=-19)                                       # dB de cada banda contra el total (20–90–250–2000–14000 Hz); la mediana medida es −2/−10/−14/−21, aquí un poco menos hundida para que se oiga en celular
def registra(x, meta):
    """Ecualiza la música al reparto por registro medido: así deja libre el lugar de la voz."""
    n = len(x); L = 1 << int(np.ceil(np.log2(n+SR//10))); f = np.fft.rfftfreq(L, 1/SR); X = [np.fft.rfft(x[:, c], L) for c in (0, 1)]; p = abs(X[0]+X[1])**2; B = dict(sub=(20, 90), grave=(90, 250), medio=(250, 2000), agudo=(2000, 14000)); tot = sum(10**(meta[k]/10) for k in B); g = []
    for k, (a, b) in B.items(): g.append((np.sqrt(a*b), .5*(10*np.log10(10**(meta[k]/10)/tot)-10*np.log10(p[(f >= a) & (f < b)].sum()+1e-12))))
    d = np.array([z[1] for z in g]); d = np.clip(d-np.median(d), -12, 12)*2; c = np.interp(np.log2(np.maximum(f, 10)), np.log2([z[0] for z in g]), d); G = 10**(c/20)*(f > 24); return np.stack([np.fft.irfft(z*G, L)[:n] for z in X], 1).astype(F32)
def suaviza(x, paso, n): return np.interp(np.arange(n), (np.arange(len(x))+.5)*paso, x).astype(F32)
def rms_activo(v): e = np.sqrt(np.add.reduceat((v**2).mean(1), np.arange(0, len(v), 2400))/2400); e = e[e > e.max()*.08]; return float(np.sqrt((e**2).mean())) if len(e) else 1.
def lufs(x):
    """Sonoridad integrada BS.1770 (filtro K en frecuencia, compuertas a −70 y −10 LU)."""
    n = len(x); L = 1 << int(np.ceil(np.log2(n))); z = np.exp(-1j*TAU*np.fft.rfftfreq(L)); b1, a1 = (1.53512485958697, -2.69169618940638, 1.19839281085285), (1, -1.69065929318241, .73248077421585); b2, a2 = (1, -2, 1), (1, -1.99004745483398, .99007225036621); H = (b1[0]+b1[1]*z+b1[2]*z*z)/(a1[0]+a1[1]*z+a1[2]*z*z)*(b2[0]+b2[1]*z+b2[2]*z*z)/(a2[0]+a2[1]*z+a2[2]*z*z); h = 4800; p = 0
    for c in (0, 1): y = np.fft.irfft(np.fft.rfft(x[:, c], L)*H, L)[:n]; p = p+np.add.reduceat(y*y, np.arange(0, n-h, h))/h
    p = np.convolve(p, np.ones(4)/4, "valid"); l = -.691+10*np.log10(p+1e-12); g = l > -70; g &= l > -.691+10*np.log10(p[g].mean()+1e-12)-10 if g.any() else g; return float(-.691+10*np.log10(p[g].mean()+1e-12)) if g.any() else -70.
def limita(x, techo):
    b = 48; m = len(x)//b+1; a = np.abs(np.pad(x, ((0, m*b-len(x)), (0, 0)))).max(1); a[:-1] = np.maximum(a[:-1], np.abs(np.diff(a))*.25+a[:-1]); p = a.reshape(m, b).max(1); g = np.minimum(1, techo/(p+1e-9)); g = np.lib.stride_tricks.sliding_window_view(np.pad(g, 6, mode="edge"), 13).min(1); s = g.copy(); r = np.exp(-1/70)
    for i in range(1, m): s[i] = min(g[i], 1-(1-s[i-1])*r)
    s = np.convolve(np.pad(s, 3, mode="edge"), np.ones(7)/7, "valid"); return x*np.minimum(suaviza(s, b, len(x)), 1)[:, None]
def compuerta(n, paros, piso=0.):
    g = np.ones(n, F32)
    for a, b in paros: i, j = max(0, int(a*SR)), min(n, int(b*SR)); g[i:j] = piso; w = int(.02*SR); k = max(0, i-w); g[k:i] = np.minimum(g[k:i], np.linspace(1, piso, i-k)); g[j:j+240] = np.linspace(piso, 1, 240)[:len(g[j:j+240])]
    return g
def compone(E, M, dur, car="tension", semilla=7, voz=None, mus_ext=None, sin_musica=False, sueltos=False, vol_fx=1., vol_mus=1.):
    n = int(dur*SR); rng = np.random.default_rng(semilla); seco = np.zeros((n, 2), F32); env = np.zeros((n, 2), F32); ref = dbg(-20.); cuenta = {}; paros = [p for p in M.get("paros") or [] if p[0] < dur-.02 and p[1] > p[0]]; E = [e for e in E if e["t"] < dur]; orden = {k: rng.permutation(7) for k in SINT}
    Tg = sorted(e["t"] for e in E if e["tipo"] in GRAVE)
    for e in sorted(E, key=lambda e: e["t"]):                                               # efectos: variante rotada, nunca la misma dos veces seguidas
        if e["tipo"] == "silencio": continue
        k = {"golpe_medio": "golpe_seco"}.get(e["tipo"], e["tipo"]); k = k if k in SINT else "tic"; c = cuenta.get(k, 0); cuenta[k] = c+1; du, a0 = e.get("dur"), e.get("at")
        if a0 is None and e.get("ataque") and k in ("barrido", "subida"): a0 = e["ataque"]*1.7; du = a0+max(.05, (du or .3)-e["ataque"])*1.5      # lo medido va de −10 dB a la cima; el sonido completo es más largo
        x, at, rv = SINT[k](du, a0, int(orden[k][c % 7]), rng, **{q: e[q] for q in ("ts", "n", "paros", "paso") if e.get(q) is not None}); x = x*(ref*dbg(min(e.get("db", NIVEL.get(k, -14)), 9.))/nivel(x)); i = (e["t"]-at)*SR
        if k in GRAVE:                                                                       # un solo grave a la vez: el golpe nuevo calla la cola del anterior
            sg = next((g for g in Tg if g > e["t"]+.03), None)
            if sg is not None and (sg-.035-e["t"])*SR < len(x): x = filo(x[:max(480, int((sg-.02-e["t"])*SR))], 0, .025)
        pon(seco, x, i); pon(env, x*rv, i)
    fx = (seco+reverbera(env, 1.1, .7, rng)*.9)*compuerta(n, paros, .03)[:, None]*vol_fx; G = []
    if sin_musica: mu = np.zeros_like(fx)
    else:
        if mus_ext: mu = np.zeros((n, 2), F32); m = leer(mus_ext, dur, bucle=True)[:n]; mu[:len(m)] = m
        else: mu, G = musica(dur, {**M, "golpes": Tg}, car, semilla, M.get("cortes") or [])
        if not mus_ext: mu = registra(mu, {**REGISTRO, **(M.get("registro_db") or {})})
        cv = np.array(M.get("curva") or [NIVEL_MUSICA]*int(dur+1), float)                    # nivel por segundo: el de la curva, sin seguir los picos de los efectos
        cv = np.maximum(cv, -42)
        if M.get("medida"): pf = np.add.reduceat(fx.mean(1)**2, np.arange(0, n, SR))/SR/ref**2; pf = np.pad(pf, (0, max(0, len(cv)-len(pf))))[:len(cv)]; pc = 10**(cv/10); cv = 10*np.log10(np.maximum(pc-pf, pc*.08))      # la curva medida trae los efectos dentro: la música es lo que resta
        cv = np.array([np.median(cv[max(0, i-1):i+2]) for i in range(len(cv))]); pr = np.sqrt(np.add.reduceat((mu.mean(1))**2, np.arange(0, n, SR))/SR)[:max(1, n//SR)]; pr = np.convolve(np.pad(pr, 1, mode="edge"), np.ones(3)/3, "valid"); ob = ref*10**(np.interp(np.arange(len(pr)), np.arange(len(cv)), cv)/20); g = ob/(pr+ref*.02); md = np.median(g); g = np.clip(g, md*dbg(-14), md*dbg(12)); mu = mu*suaviza(g, SR, n)[:, None]*vol_mus; mu *= compuerta(n, paros)[:, None]; mu = filo(mu, .01, min(.5, dur*.05))*(dbg(-2.5) if M.get("medida") else 1.)      # medida: 2.5 dB abajo para que se lean los golpes suaves
        f = np.zeros(n//480+2)                                                               # la música toma aire 70 ms antes de cada impacto y se aparta mientras suena
        for e in E:
            if e["tipo"] in GRAVE: i = int(e["t"]*100); w = np.r_[np.linspace(.4, 1.25, 7), np.exp(-np.arange(24)/8.)]; a = max(0, i-7); w = w[a-(i-7):]; f[a:a+len(w)] = np.maximum(f[a:a+len(w)], w[:len(f[a:a+len(w)])])
        mu *= (1-.55*np.minimum(suaviza(f, 480, n), 1.25))[:, None]
    if voz:
        v = np.zeros((n, 2), F32); w = leer(voz, dur)[:n]; v[:len(w)] = w; v *= ref*1.08/rms_activo(v); h = np.clip(envolvente(v)/(ref*.9), 0, 1); mu = mu*(1-(1-dbg(min(0., M["ducking_db"] if M.get("ducking_db") is not None else DUCK)))*h)[:, None]; fx = fx*(1-.12*h)[:, None]
    else: v = 0
    mix = fx+mu+v; L = lufs(mix); mix = mix*dbg(-14-L); mix = limita(mix, dbg(-1.9)); L2 = lufs(mix); mix = limita(mix*dbg(np.clip(-14-L2, -3, 3)), dbg(-1.9)); return (mix, G) if not sueltos else (mix, G, fx, mu, v, ref)

def carga(a):
    edl = json.load(open(a.edl, encoding="utf-8")); S, dur, _ = planos(edl); E, M, dur = reglas(edl, a.semilla)
    if a.efectos: D = json.load(open(a.efectos, encoding="utf-8")); E = D["efectos"] if isinstance(D, dict) else D; M = {**M, **(dict(D["musica"], medida=True) if isinstance(D, dict) and D.get("musica") else {})}; E = [e for e in E if e["t"] < dur]; M["paros"] = [p for p in M.get("paros") or [] if p[0] < dur]
    M["cortes"] = [s["t"] for s in S]; return edl, E, M, dur
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument("edl"); ap.add_argument("video", nargs="?"); ap.add_argument("-o", "--salida"); ap.add_argument("--wav"); ap.add_argument("--efectos", help="partitura sonora medida: {efectos:[…], musica:{…}}"); ap.add_argument("--voz"); ap.add_argument("--musica", help="pista propia en vez de la sintetizada"); ap.add_argument("--caracter", choices=list(CARACTER), default="tension")
    ap.add_argument("--sin-musica", action="store_true"); ap.add_argument("--vol-fx", type=float, default=1.); ap.add_argument("--vol-musica", type=float, default=1.); ap.add_argument("--semilla", type=int, default=7); ap.add_argument("--lista", action="store_true"); a = ap.parse_args()
    for r in (a.edl, a.video, a.voz, a.musica, a.efectos):
        if r and not os.path.exists(r): raise SystemExit(f"No encuentro {r}")
    if not a.lista and not a.wav and not (a.video and a.salida): raise SystemExit("Di qué escribir: video.mp4 -o final.mp4, --wav pista.wav, o --lista.")
    edl, E, M, dur = carga(a); c = {}
    for e in E: c[e["tipo"]] = c.get(e["tipo"], 0)+1
    print(f"{dur:.2f} s · {len(E)} efectos ({len(E)/max(dur, 1)*60:.0f}/min): "+", ".join(f"{v} {k}" for k, v in sorted(c.items(), key=lambda z: -z[1]))+f" · {len(M.get('paros') or [])} paros")
    if a.lista: [print(f"  {e['t']:7.2f} s  {e['tipo']:11s} {e.get('db', 0):6.1f} dB") for e in E]; return
    mix, G = compone(E, M, dur, a.caracter, a.semilla, a.voz, a.musica, a.sin_musica, vol_fx=a.vol_fx, vol_mus=a.vol_musica); tmp = a.wav or os.path.join(tempfile.mkdtemp(), "mezcla.wav"); escribir_wav(tmp, mix)
    json.dump(dict(efectos=E, musica=dict(paros=M.get("paros"), tramos=[dict(t0=round(g[0], 2), t1=round(g[1], 2), bpm=round(60/g[2], 1)) for g in G])), open(os.path.splitext(a.salida or a.wav)[0]+".sonido.json", "w"), ensure_ascii=False, default=float)
    if a.video and a.salida: subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", a.video, "-i", tmp, "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-shortest", "-movflags", "+faststart", a.salida], check=True); print("escrito", a.salida)
    else: print("escrito", a.wav)
if __name__ == "__main__": main()
