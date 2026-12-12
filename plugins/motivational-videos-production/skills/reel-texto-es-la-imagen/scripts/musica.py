#!/usr/bin/env python3
"""Música de fondo generada por código (sin derechos): pad + piano en arpegio a tempo, pulso suave
opcional y golpes/«tics» en tiempos dados (cambios de escena o palabras clave).

Uso:
  python musica.py -o musica.wav --dur 24 --bpm 100 [--acordes "Am F C G"] [--pulso] \
      [--golpes 3.6,9.0] [--tics words.json|lista] [--silencio 8.2:8.8]
El tempo manda: si el texto entra a 0.3 s por palabra, usa 100 BPM con corcheas (60/100/2 = 0.3).
"""
import argparse, json, wave
import numpy as np

SR = 48000
NOTAS = {"C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6, "Gb": 6, "G": 7, "G#": 8, "Ab": 8, "A": 9, "A#": 10, "Bb": 10, "B": 11}


def acorde(nombre, octava=3):
    menor = nombre.endswith("m")
    raiz = NOTAS[nombre.rstrip("m")]
    base = 12 * (octava + 1) + raiz
    return [base, base + (3 if menor else 4), base + 7]


def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def piano(f, dur, amp):
    t = np.arange(int(dur * SR)) / SR
    env = np.exp(-t * 3.2) * (1 - np.exp(-t * 400))
    s = sum(a * np.sin(2 * np.pi * f * k * t) for k, a in ((1, 1), (2, 0.35), (3, 0.12), (4, 0.05)))
    return s * env * amp


def pad(fs, dur, amp):
    t = np.arange(int(dur * SR)) / SR
    s = np.zeros_like(t)
    for f in fs:
        for det in (-0.12, 0.0, 0.11):
            s += np.sin(2 * np.pi * f * (1 + det / 100) * t + det)
    att = np.clip(t / 0.6, 0, 1); rel = np.clip((dur - t) / 0.6, 0, 1)
    return s / (len(fs) * 3) * att * rel * amp


def kick(amp):
    t = np.arange(int(0.35 * SR)) / SR
    f = 50 + 70 * np.exp(-t * 30)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9) * amp


def golpe(amp):  # golpe grave con cola, para cambios de escena
    t = np.arange(int(1.6 * SR)) / SR
    rng = np.random.default_rng(3)
    n = rng.normal(0, 1, t.size) * np.exp(-t * 18) * 0.3
    f = 42 + 40 * np.exp(-t * 12)
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 2.5) + n) * amp


def tic(amp):   # clic suave de máquina/teclado para palabras
    t = np.arange(int(0.05 * SR)) / SR
    rng = np.random.default_rng(5)
    return rng.normal(0, 1, t.size) * np.exp(-t * 160) * amp


def add(buf, x, t0):
    i = int(t0 * SR)
    if i >= buf.shape[0] or i < 0:
        return
    n = min(x.shape[0], buf.shape[0] - i)
    buf[i:i + n] += x[:n, None] if x.ndim == 1 else x[:n]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("-o", "--out", required=True); ap.add_argument("--dur", type=float, required=True)
    ap.add_argument("--bpm", type=float, default=100); ap.add_argument("--acordes", default="Am F C G")
    ap.add_argument("--compases_por_acorde", type=int, default=1)
    ap.add_argument("--pulso", action="store_true"); ap.add_argument("--golpes", default="")
    ap.add_argument("--tics", default="", help="words.json o lista de segundos separada por comas")
    ap.add_argument("--silencio", default="", help="ini:fin con la música en silencio (p. ej. antes del remate)")
    a = ap.parse_args()
    buf = np.zeros((int(a.dur * SR) + SR, 2), np.float32)
    beat = 60.0 / a.bpm
    compas = 4 * beat * a.compases_por_acorde
    acs = a.acordes.split()
    t = 0.0; k = 0
    rng = np.random.default_rng(1)
    while t < a.dur:
        ac = acorde(acs[k % len(acs)])
        p = pad([hz(m) for m in ac] + [hz(ac[0] - 12)], compas + 0.6, 0.16)
        add(buf, np.stack([p, np.roll(p, 240)], 1), t)
        arp = [ac[0] + 12, ac[1] + 12, ac[2] + 12, ac[1] + 24, ac[2] + 12, ac[1] + 12, ac[0] + 24, ac[2] + 12]
        for i in range(int(8 * a.compases_por_acorde)):
            nt = t + i * beat / 2
            if nt >= a.dur:
                break
            n = piano(hz(arp[i % 8]), 1.6, 0.11 * (1.0 if i % 2 == 0 else 0.7))
            pan = 0.5 + 0.25 * np.sin(i)
            add(buf, np.stack([n * (1 - pan) * 1.4, n * pan * 1.4], 1), nt + rng.uniform(0, 0.008))
            if a.pulso and i % 2 == 0:
                add(buf, kick(0.35), nt)
        t += compas; k += 1
    for g in filter(None, a.golpes.split(",")):
        add(buf, golpe(0.5), float(g))
    if a.tics:
        ts = [w["start"] for w in json.load(open(a.tics))["words"]] if a.tics.endswith(".json") else [float(x) for x in a.tics.split(",")]
        for x in ts:
            add(buf, tic(0.05), x)
    if a.silencio:
        s0, s1 = [float(x) for x in a.silencio.split(":")]
        i0, i1 = int(s0 * SR), int(s1 * SR)
        fade = np.linspace(1, 0, 2400)[:, None]
        buf[i0 - 2400:i0] *= fade
        buf[i0:i1] = 0
    buf = buf[:int(a.dur * SR)]
    fo = int(1.2 * SR); buf[-fo:] *= np.linspace(1, 0, fo)[:, None]
    buf /= max(1e-6, np.abs(buf).max()) / 0.7
    with wave.open(a.out, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((buf * 32767).astype(np.int16).tobytes())
    print(a.out)


if __name__ == "__main__":
    main()
