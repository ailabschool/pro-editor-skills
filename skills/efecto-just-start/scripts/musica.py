#!/usr/bin/env python3
"""Música y efectos generados por código para el efecto «just start».

Arquitectura del sonido (medida en la referencia F1 «just start»):
  1. Intro adelgazada: la música suena sin graves y con siseo (pasa-banda 300 Hz–3 kHz
     + ruido agudo), como radio vieja, desde el cuadro 0.
  2. Clic seco 1 cuadro antes de cada cambio de palabra.
  3. En la penúltima palabra el agudo se corta en seco: casi silencio (respiro).
  4. En la última palabra de la lista entra la mezcla completa con graves (la «caída»).
  5. El remate cae en un acorde nuevo, adelantado 1/4 de pulso (empuje).
  6. Variante silueta: 3 golpes tartamudeados a semicorchea dentro del hueco,
     alineados con las ventanas rectangulares.

Todo es numpy puro (CC0). Se puede reemplazar por una pista propia: ver SKILL.md.
"""
import numpy as np
np.random.seed(7)   # misma música en cada corrida

SR = 48000


def _onepole_lp(x, fc):
    a = np.exp(-2 * np.pi * fc / SR)
    y = np.empty_like(x); z = 0.0
    # vectorizado por bloques sería más rápido; lfilter si hay scipy
    try:
        from scipy.signal import lfilter
        return lfilter([1 - a], [1, -a], x)
    except Exception:
        for i, v in enumerate(x):
            z = (1 - a) * v + a * z; y[i] = z
        return y


def lp(x, fc, orden=2):
    for _ in range(orden):
        x = _onepole_lp(x, fc)
    return x


def hp(x, fc, orden=2):
    return x - lp(x, fc, orden)


def nota(n):
    """n en semitonos MIDI -> Hz"""
    return 440.0 * 2 ** ((n - 69) / 12)


# progresión por defecto (re mayor, cálida): Dmaj7 - Bm7 - Gmaj7 - A6sus
PROGRESION = [[50, 62, 66, 69, 73], [47, 62, 66, 69, 71], [43, 62, 66, 67, 71], [45, 61, 64, 66, 69]]


def _saw(f, t):
    return 2 * ((f * t) % 1.0) - 1


def pad(dur, notas, amp=0.12):
    t = np.arange(int(dur * SR)) / SR
    y = np.zeros_like(t)
    for n in notas[1:]:
        for d in (-0.08, 0.0, 0.07):
            y += _saw(nota(n + d), t + np.random.rand())
    env = np.minimum(1, t / 0.35) * np.minimum(1, (dur - t) / 0.25).clip(0, 1)
    return lp(y, 1500, 2) * env * amp / len(notas)


def keys(dur, f, amp=0.18):
    t = np.arange(int(dur * SR)) / SR
    y = np.sin(2 * np.pi * f * t) + 0.35 * np.sin(4 * np.pi * f * t) * np.exp(-t * 6) + 0.1 * np.sin(6 * np.pi * f * t) * np.exp(-t * 9)
    return y * np.exp(-t * 2.2) * np.minimum(1, t / 0.004) * amp


def bass(dur, f, amp=0.32):
    t = np.arange(int(dur * SR)) / SR
    y = np.tanh(1.6 * np.sin(2 * np.pi * f * t)) * np.minimum(1, t / 0.01) * np.minimum(1, (dur - t) / 0.08).clip(0, 1)
    return lp(y, 400, 1) * amp


def kick(amp=0.55):
    t = np.arange(int(0.35 * SR)) / SR
    f = 45 + 75 * np.exp(-t * 28)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * np.exp(-t * 9) * amp


def clic(amp=0.35, dur=0.03):
    t = np.arange(int(dur * SR)) / SR
    n = np.random.randn(len(t))
    return hp(n, 2500, 2) * np.exp(-t * 160) * amp


def shaker(amp=0.05):
    t = np.arange(int(0.06 * SR)) / SR
    return hp(np.random.randn(len(t)), 5000, 2) * np.exp(-t * 70) * amp


def add(buf, x, t0):
    i = int(round(t0 * SR))
    if i >= len(buf) or i + len(x) <= 0:
        return
    if i < 0:
        x = x[-i:]; i = 0
    j = min(len(buf), i + len(x))
    buf[i:j] += x[: j - i]


def generar(tl, dur_total, progresion=None, semilla=3, silueta_golpes=None):
    """tl: dict con 'b' (s por pulso), 'cambios' (lista de tiempos de cambio de palabra
    sin el 0), 'drop', 'respiro', 'remate'. Devuelve (estéreo float32 [-1..1], SR)."""
    np.random.seed(semilla)
    prog = progresion or PROGRESION
    b = tl["b"]; drop = tl["drop"]; rem = tl["remate"]
    N = int(dur_total * SR) + SR
    musica = np.zeros(N); graves = np.zeros(N); perc = np.zeros(N)

    # acordes cada 2 pulsos anclados a la caída; el acorde más cercano al remate
    # se adelanta para que empiece justo en el remate (empuje)
    k0 = -int(np.ceil(drop / (2 * b))) - 1
    starts = [drop + 2 * b * k for k in range(k0, int((dur_total - drop) / (2 * b)) + 2)]
    j = int(np.argmin([abs(s_ - rem) for s_ in starts]))
    starts[j] = rem
    for idx in range(len(starts) - 1):
        t0, dur = starts[idx], starts[idx + 1] - starts[idx]
        if t0 + dur < 0:
            continue
        ch = prog[idx % len(prog)]
        add(musica, pad(dur + 0.4, ch), t0)
        for p in range(int(round(dur / b + 0.49))):
            n = ch[1 + (p % (len(ch) - 1))] + (12 if p % 2 else 0)
            add(musica, keys(1.6, nota(n), amp=0.16 if p == 0 else 0.11), t0 + p * b)
        add(graves, bass(dur, nota(ch[0] - 12)), t0)

    # percusión desde la caída: bombo en cada pulso, shaker en corcheas tras el remate
    t = drop
    while t < dur_total:
        add(perc, kick(0.5 if abs(((t - drop) / b) % 2) < 1e-6 else 0.32), t)
        t += b
    t = rem
    while t < dur_total:
        add(perc, shaker(), t + b / 2); t += b

    # --- secciones ---
    tt = np.arange(N) / SR
    resp0, resp1 = tl["respiro"]
    intro = tt < resp0
    respiro = (tt >= resp0) & (tt < drop)
    thin = hp(lp(musica, 3000, 2), 300, 2) * 1.6
    hiss = hp(np.random.randn(N), 3500, 2) * 0.035
    crack = (np.random.rand(N) > 0.9993) * np.random.randn(N) * 0.25
    out = np.where(intro, thin + hiss + crack, 0.0)
    out += np.where(respiro, thin * 0.3, 0.0)                               # casi silencio (~ -25 dB, como la referencia)
    full = musica + graves + perc
    fade = np.clip((tt - drop) / 0.01, 0, 1)
    out += full * fade
    # clics de cambio de palabra (1 cuadro antes)
    for c in tl["cambios"]:
        add(out, clic(), c - 1 / 30)
    # golpes tartamudeados de la variante silueta
    if silueta_golpes:
        frag = full[int(rem * SR): int(rem * SR) + int(0.09 * SR)].copy()
        frag *= np.minimum(1, np.arange(len(frag)) / 60)[::1] * np.linspace(1, 0.2, len(frag))
        for g in silueta_golpes:
            add(out, frag * 1.3 + np.pad(clic(0.3), (0, max(0, len(frag) - int(0.03 * SR))))[: len(frag)], g - 0.025)
    # cola: fundido de 0.3 s
    n_end = int(dur_total * SR)
    out = out[:n_end]
    out[-int(0.3 * SR):] *= np.linspace(1, 0, int(0.3 * SR))
    # estéreo con leve ensanche del pad
    L = out + 0.02 * np.roll(out, 240); R = out + 0.02 * np.roll(out, -240)
    st = np.stack([L, R], 1)
    st /= max(1e-6, np.abs(st).max()) / 0.8
    return st.astype(np.float32), SR


def guardar_wav(path, st, sr=SR):
    import wave
    x = (np.clip(st, -1, 1) * 32767).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes(x.tobytes())
