#!/usr/bin/env python3
"""Cama musical lo-fi + efectos sincronizados para el ensayo mixed media, todo generado por código (sin derechos).

Lee las marcas que escribe el motor (`ensayo.py proyecto.json --marcas marcas.json`):
  - golpe corto (pop grave + aire) en cada palabra clave,
  - «whoosh» en las entradas con barrido o iris,
  - subida (riser) que termina en la revelación de la marca/producto y la cama sube +3 dB desde ahí,
  - tics suaves por palabra (opcional) para revisar la sincronía cuando todavía no hay voz.

Uso:
  python sonido.py marcas.json -o musica.wav --dur 36 [--bpm 100] [--revelacion 23.4] [--tics] [--cola 31.5]
  (--cola: desde ese segundo sólo queda la cama, para la tarjeta final)
Luego: python mezcla.py mudo.mp4 musica.wav -o final.mp4 [--voz voz.wav]   (ducking, -14 LUFS, sin metadatos)
"""
import argparse, json, wave
import numpy as np

SR = 48000
NOTAS = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}


def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def acorde7(nombre, octava=3):
    menor = nombre.endswith("m"); raiz = NOTAS[nombre.rstrip("m")]
    b = 12 * (octava + 1) + raiz
    return [b, b + (3 if menor else 4), b + 7, b + (10 if menor else 11)]


def rhodes(f, dur, amp):
    t = np.arange(int(dur * SR)) / SR
    env = np.exp(-t * 1.6) * (1 - np.exp(-t * 300))
    trem = 1 + 0.15 * np.sin(2 * np.pi * 4.5 * t)
    s = np.sin(2 * np.pi * f * t + 0.6 * np.sin(2 * np.pi * f * 2 * t) * np.exp(-t * 4))
    return s * env * trem * amp


def kick(amp):
    t = np.arange(int(0.3 * SR)) / SR
    f = 48 + 60 * np.exp(-t * 35)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 10) * amp


def hat(amp, rng):
    t = np.arange(int(0.06 * SR)) / SR
    n = rng.normal(0, 1, t.size); n = np.diff(n, prepend=0)
    return n * np.exp(-t * 70) * amp


def golpe_clave(amp):
    t = np.arange(int(0.45 * SR)) / SR
    f = 90 + 140 * np.exp(-t * 40)
    tono = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 12)
    aire = np.random.default_rng(9).normal(0, 1, t.size) * np.exp(-t * 30) * 0.25
    return (tono + aire) * amp


def whoosh(amp, dur=0.35):
    t = np.arange(int(dur * SR)) / SR
    n = np.random.default_rng(4).normal(0, 1, t.size)
    k = np.exp(-((t - dur * 0.6) / (dur * 0.25)) ** 2)
    sm = np.convolve(n, np.ones(24) / 24, "same")
    return (sm * 3 + n * 0.15) * k * amp


def riser(amp, dur):
    t = np.arange(int(dur * SR)) / SR
    n = np.random.default_rng(6).normal(0, 1, t.size)
    f = 200 + 1800 * (t / dur) ** 2
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.3 + n * 0.25
    return s * (t / dur) ** 2 * amp


def tic(amp):
    t = np.arange(int(0.04 * SR)) / SR
    return np.random.default_rng(5).normal(0, 1, t.size) * np.exp(-t * 180) * amp


def crackle(n, amp, rng):
    x = np.zeros(n)
    idx = rng.integers(0, n, n // 2500)
    x[idx] = rng.normal(0, 1, idx.size)
    return np.convolve(x, np.exp(-np.arange(60) / 8), "same") * amp + rng.normal(0, 1, n) * amp * 0.03


def add(buf, x, t0, pan=0.5):
    i = int(t0 * SR)
    if i < 0 or i >= buf.shape[0]:
        return
    n = min(x.shape[0], buf.shape[0] - i)
    buf[i:i + n, 0] += x[:n] * (1 - pan) * 1.4
    buf[i:i + n, 1] += x[:n] * pan * 1.4


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("marcas"); ap.add_argument("-o", "--out", required=True); ap.add_argument("--dur", type=float, required=True)
    ap.add_argument("--bpm", type=float, default=100); ap.add_argument("--acordes", default="Dm Am C G")
    ap.add_argument("--revelacion", type=float); ap.add_argument("--tics", action="store_true")
    ap.add_argument("--cola", type=float, help="desde aquí sin efectos, sólo cama")
    ap.add_argument("--golpe_db", type=float, default=-6)
    a = ap.parse_args()
    M = json.load(open(a.marcas))
    rng = np.random.default_rng(1)
    buf = np.zeros((int((a.dur + 1) * SR), 2), np.float32)
    beat = 60 / a.bpm; compas = 4 * beat
    acs = a.acordes.split(); t = 0; k = 0
    while t < a.dur:
        g = 1.0 if (a.revelacion is None or t < a.revelacion) else 1.4
        ac = acorde7(acs[k % len(acs)])
        for j, m in enumerate(ac):
            add(buf, rhodes(hz(m), compas + 0.5, 0.06 * g), t + j * 0.012, 0.35 + 0.1 * j)
        add(buf, rhodes(hz(ac[0] - 12), compas, 0.09 * g), t, 0.5)
        for b in range(4):
            tb = t + b * beat
            if b in (0, 2):
                add(buf, kick(0.32 * g), tb)
            add(buf, hat(0.05 * g, rng), tb + beat / 2 + rng.uniform(0, 0.012), 0.62)
            if b in (1, 3):
                add(buf, hat(0.035 * g, rng) * 1.6, tb, 0.4)
        t += compas; k += 1
    cr = crackle(buf.shape[0], 0.05, rng); buf[:, 0] += cr; buf[:, 1] += np.roll(cr, 300)
    gk = 10 ** (a.golpe_db / 20)
    fin_fx = a.cola if a.cola else a.dur
    for tc in M.get("claves", []):
        if tc < fin_fx:
            add(buf, golpe_clave(0.5 * gk), tc - 0.005)
    for e in M.get("escenas", []):
        if e.get("entrada") in ("barrido", "iris") and e["inicio"] < fin_fx:
            add(buf, whoosh(0.35), e["inicio"] - 0.2, 0.3 if e.get("entrada") == "barrido" else 0.5)
    if a.revelacion:
        add(buf, riser(0.25, 1.6), a.revelacion - 1.6)
        add(buf, golpe_clave(0.6 * gk), a.revelacion)
    if a.tics:
        for tw in M.get("palabras", []):
            if tw < fin_fx:
                add(buf, tic(0.06), tw, 0.5 + rng.uniform(-0.2, 0.2))
    buf = buf[:int(a.dur * SR)]
    fo = int(1.2 * SR); buf[-fo:] *= np.linspace(1, 0, fo)[:, None]
    buf /= max(1e-6, np.abs(buf).max()) / 0.7
    with wave.open(a.out, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((buf * 32767).astype(np.int16).tobytes())
    print(a.out)


if __name__ == "__main__":
    main()
