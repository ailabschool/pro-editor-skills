#!/usr/bin/env python3
"""Diseño sonoro generado por código a partir de timeline.json (48 kHz estéreo, WAV float).

Uso: python3 sonido.py timeline.json audio.wav [--sin-musica] [--pista mi_pista.wav]

Capas:
  musica    bombo en cada golpe de la rejilla, hats a corcheas, clap en 2 y 4, sub en el 1; la intensidad
            sale de cada sección (0 = nada, 1 = todo). Con --pista se usa tu música y se omite esta capa.
  firma     SFX firma (doble chasquido seco) en los golpes de secciones con sonido "sfx_firma":
            suena ANTES de la imagen (sección negra previa).
  cortes    tick grave en cada corte; impacto (boom + crack) en cortes con flash; whoosh que TERMINA en el
            corte con barrido; swell inverso antes de una silueta.
  riser     ruido + seno ascendente en secciones con sonido "riser"; acaba justo en el siguiente golpe.
  silencio  secciones con sonido "silencio": se apaga TODO (fundido de 8 ms) -> el remate pega más.
  remate    sub drop + impacto al empezar la sección tagline, cola grave.
  voz       si timeline["sonido"]["voz"] apunta a un WAV, se mezcla y la música baja 6 dB debajo (ducking).
"""
import sys, json, argparse, subprocess
import numpy as np

ap = argparse.ArgumentParser(); ap.add_argument("timeline"); ap.add_argument("salida")
ap.add_argument("--sin-musica", action="store_true"); ap.add_argument("--pista")
A = ap.parse_args()
T = json.load(open(A.timeline)); SR = 48000; DUR = T["salida"]["dur"] + 0.05
N = int(DUR * SR); rng = np.random.default_rng(11)
mus = np.zeros(N, np.float32); sfx = np.zeros(N, np.float32)
SON = {"vol_musica": 0.8, "vol_sfx": 1.0, "tono_bombo": 52, "tono_sub": 41.2}
SON.update(T.get("sonido", {}))


def add(buf, sig, t, g=1.0):
    i = int(t * SR)
    if i >= len(buf) or i + len(sig) <= 0:
        return
    a = max(0, -i); i = max(0, i); n = min(len(sig) - a, len(buf) - i)
    buf[i:i + n] += sig[a:a + n] * g


def env(n, att=0.002, dec=0.2):
    t = np.arange(n) / SR
    return np.minimum(1, t / max(att, 1e-4)) * np.exp(-t / dec)


def bombo(f0=None, d=0.45):
    f0 = f0 or SON["tono_bombo"]; n = int(d * SR); t = np.arange(n) / SR
    f = f0 + 110 * np.exp(-t * 35)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.001, 0.16)
    s += 0.25 * rng.normal(0, 1, n) * env(n, 0.0005, 0.004)
    return np.tanh(s * 1.6).astype(np.float32)


def ruido_filtrado(n, lo, hi):
    x = rng.normal(0, 1, n); X = np.fft.rfft(x); fr = np.fft.rfftfreq(n, 1 / SR)
    X[(fr < lo) | (fr > hi)] = 0; y = np.fft.irfft(X, n); return (y / (np.abs(y).max() + 1e-9)).astype(np.float32)


def clap():
    n = int(0.25 * SR); s = ruido_filtrado(n, 900, 6000)
    e = np.zeros(n)
    for k, o in enumerate([0, 0.008, 0.017]):
        i = int(o * SR); e[i:] += env(n - i, 0.0005, 0.02 if k < 2 else 0.09)
    return (s * e * 0.6).astype(np.float32)


def hat(d=0.05):
    n = int(d * SR); return (ruido_filtrado(n, 7000, 16000) * env(n, 0.0005, d / 3) * 0.25).astype(np.float32)


def sub(f=None, d=0.5):
    f = f or SON["tono_sub"]; n = int(d * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * f * t) * env(n, 0.01, d * 0.6) * 0.5).astype(np.float32)


def impacto():
    n = int(1.4 * SR); t = np.arange(n) / SR
    boom = np.sin(2 * np.pi * np.cumsum(38 + 80 * np.exp(-t * 12)) / SR) * env(n, 0.001, 0.45)
    crack = ruido_filtrado(n, 1500, 12000) * env(n, 0.0005, 0.03)
    tail = ruido_filtrado(n, 80, 600) * env(n, 0.01, 0.5) * 0.3
    return np.tanh((boom + crack * 0.7 + tail) * 1.3).astype(np.float32)


def tick():
    n = int(0.12 * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * np.cumsum(90 + 200 * np.exp(-t * 60)) / SR) * env(n, 0.0005, 0.04) * 0.5).astype(np.float32)


def whoosh(d=0.35):
    n = int(d * SR); x = rng.normal(0, 1, n); out = np.zeros(n)
    # barrido de banda: filtro paso-banda que sube (aprox. por bloques)
    blk = 1024
    for i in range(0, n, blk):
        q = i / n; lo, hi = 300 + 3000 * q, 1500 + 9000 * q
        seg = x[i:i + blk]; X = np.fft.rfft(seg, blk); fr = np.fft.rfftfreq(blk, 1 / SR)
        X[(fr < lo) | (fr > hi)] = 0; out[i:i + blk] = np.fft.irfft(X, blk)[:len(seg)]
    e = (np.arange(n) / n) ** 2.2; e[-int(0.01 * SR):] *= np.linspace(1, 0, int(0.01 * SR))
    return (out / (np.abs(out).max() + 1e-9) * e * 0.7).astype(np.float32)


def riser(d):
    n = int(d * SR); t = np.arange(n) / SR; q = t / d
    s = 0.5 * ruido_filtrado(n, 400, 9000) * q ** 2 + 0.35 * np.sin(2 * np.pi * np.cumsum(180 + 900 * q ** 2) / SR) * q ** 1.5
    return s.astype(np.float32)


def firma():
    """SFX firma: doble chasquido seco (tipo tacos/cleats sobre concreto)."""
    n = int(0.2 * SR); s = np.zeros(n, np.float32)
    for o, g in ((0, 1.0), (0.07, 0.8)):
        i = int(o * SR); m = int(0.05 * SR)
        s[i:i + m] += (ruido_filtrado(m, 2000, 9000) * env(m, 0.0002, 0.006) * g).astype(np.float32)
        s[i:i + m] += (np.sin(2 * np.pi * 1800 * np.arange(m) / SR) * env(m, 0.0002, 0.01) * 0.3 * g).astype(np.float32)
    return s


def drone(d, f=55):
    n = int(d * SR); t = np.arange(n) / SR
    s = sum(np.sin(2 * np.pi * f * k * t + k) / k ** 1.3 for k in (1, 2, 3, 5))
    return (s * np.minimum(1, t / 0.3) * np.minimum(1, (d - t) / 0.6) * 0.18).astype(np.float32)


secs = T["secciones"]
def seccion_en(t):
    return next((s for s in secs if s["t0"] <= t < s["t1"]), secs[-1])

# --- música por rejilla
g = T["golpes"]
if not A.sin_musica and not A.pista:
    for k, tb in enumerate(g):
        s = seccion_en(tb + 1e-3); I = s.get("intensidad", 0.7)
        if I <= 0:
            continue
        add(mus, bombo(), tb, 0.9 * min(1, I + 0.2))
        if k % 2 == 1 and I >= 0.6:
            add(mus, clap(), tb, 0.55 * I)
        if k % 4 == 0 and I >= 0.5:
            add(mus, sub(d=min(1.2, (g[min(k + 1, len(g) - 1)] - tb) * 2)), tb, 0.8 * I)
        if I >= 0.4 and k + 1 < len(g):
            mid = (tb + g[k + 1]) / 2
            add(mus, hat(), mid, 0.8 * I)
            if I >= 0.9:
                add(mus, hat(0.03), tb, 0.5)
                add(mus, hat(0.03), (tb + mid) / 2, 0.35); add(mus, hat(0.03), (mid + g[k + 1]) / 2, 0.35)
elif A.pista:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", A.pista, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
    p = np.frombuffer(raw, np.float32)[:N]; mus[:len(p)] = p

# --- eventos
for ev in T["eventos"]:
    t = ev["t"]; tp = ev["tipo"]
    if tp == "corte":
        fx = ev.get("fx", [])
        if any(f in fx for f in ("flash_blanco", "flash_invertido", "estrobo")):
            add(sfx, impacto(), t, 0.55)
        elif "barrido" in fx:
            w = whoosh(); add(sfx, w, t - len(w) / SR, 0.8)
        else:
            add(sfx, tick(), t, 0.5)
        if "silueta" in fx:
            r = riser(0.18); add(sfx, r, t - len(r) / SR, 0.6); add(sfx, impacto(), t, 0.4)
    elif tp == "sfx_firma":
        gs = [x for x in g if ev["t"] - 1e-3 <= x < ev["t1"] - 1e-3] or [ev["t"]]
        for x in gs:
            add(sfx, firma(), x, SON.get("vol_firma", 1.4))
    elif tp == "riser":
        d = ev["t1"] - ev["t"]; r = riser(d); add(sfx, r, ev["t"], SON.get("vol_riser", 1.0))
    elif tp == "impacto":
        add(sfx, impacto(), t, 0.8)
    elif tp == "drone":
        add(mus, drone(ev["t1"] - ev["t"]), ev["t"], 1.0)

# remate en tagline
for s in secs:
    if s["tipo"] == "tagline":
        add(sfx, impacto(), s["t0"], 0.9)
        n = int(1.6 * SR); tt = np.arange(n) / SR
        add(sfx, (np.sin(2 * np.pi * np.cumsum(70 * np.exp(-tt * 1.2) + 28) / SR) * env(n, 0.005, 0.9) * 0.6).astype(np.float32), s["t0"])
        add(mus, drone(s["t1"] - s["t0"], 41.2), s["t0"], 0.8)

mix = mus * SON["vol_musica"] + sfx * SON["vol_sfx"]

# --- voz con ducking
voz = SON.get("voz")
if voz:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", voz, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
    v = np.frombuffer(raw, np.float32); vv = np.zeros(N, np.float32); off = int(SON.get("voz_inicio", 0) * SR)
    vv[off:off + len(v)] = v[:max(0, N - off)]
    envv = np.convolve(np.abs(vv), np.ones(4800) / 4800, "same"); duck = 1 - 0.5 * np.clip(envv / (envv.max() + 1e-9) * 4, 0, 1)
    mix = mus * SON["vol_musica"] * duck + sfx * SON["vol_sfx"] + vv * SON.get("vol_voz", 1.0)

# --- silencios (apagan todo)
for ev in T["eventos"]:
    if ev["tipo"] == "silencio":
        a, b = int(ev["t"] * SR), int(ev["t1"] * SR); f = int(0.008 * SR)
        mix[a:b] = 0
        mix[max(0, a - f):a] *= np.linspace(1, 0, a - max(0, a - f))

mix = mix / (np.abs(mix).max() + 1e-9) * 0.7
st = np.stack([mix, mix], 1)
# ancho estéreo leve: hats/whoosh un poco desfasados
st[:, 1] = np.roll(mix, int(0.0004 * SR))
import wave
with wave.open(A.salida, "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(st, -1, 1) * 32767).astype(np.int16).tobytes())
print("audio:", A.salida, f"{DUR:.2f} s")
