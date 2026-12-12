#!/usr/bin/env python3
"""Música y efectos generados por código (libres de derechos) para la pieza de ritual.

Uso: python3 musica.py escena.json salida.wav
Lee escena["duracion"] y escena["audio"]:
  bpm, tonalidad (C, D, E♭→"Eb", …), modo ("mayor"/"menor"), progresion (grados, opcional),
  piano (true/false), pulso (true/false), volumen_musica_db (−18 por defecto),
  eventos: [{"t":s, "tipo":"lapiz|pincel|pluma|campana|brillo|golpe_suave|tic", "dur":s, "db":-12}]
  motivo: {"notas":[midi…], "t":[instantes], "db":-10}  ← firma sonora de la serie: las MISMAS notas
          cada semana, al inicio y en la revelación (la comunidad la reconoce sin ver la pantalla).
Salida: WAV 48 kHz estéreo SIN normalizar (render.sh hace loudnorm a −14 LUFS / −1 dBTP).
"""
import json, sys, math
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io import wavfile

SR = 48000
NOTAS = {"C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6, "Gb": 6,
         "G": 7, "G#": 8, "Ab": 8, "A": 9, "A#": 10, "Bb": 10, "B": 11}
ESCALA = {"mayor": [0, 2, 4, 5, 7, 9, 11], "menor": [0, 2, 3, 5, 7, 8, 10]}


def hz(midi):
    return 440.0 * 2 ** ((midi - 69) / 12)


def filtro(x, tipo, f, orden=2):
    wn = [v / (SR / 2) for v in f] if isinstance(f, (list, tuple)) else f / (SR / 2)
    sos = butter(orden, wn, btype=tipo, output="sos")
    return sosfilt(sos, x)


def env(n, a, r, sr=SR):
    e = np.ones(n, np.float32)
    na, nr = min(n, int(a * sr)), min(n, int(r * sr))
    if na:
        e[:na] = np.linspace(0, 1, na)
    if nr:
        e[-nr:] *= np.linspace(1, 0, nr)
    return e


def acorde(grado, raiz, modo):
    esc = ESCALA[modo]
    notas = []
    for k in (0, 2, 4):
        i = grado - 1 + k
        notas.append(raiz + esc[i % 7] + 12 * (i // 7))
    return notas


def pad(notas, dur, r):
    n = int(dur * SR)
    t = np.arange(n) / SR
    out = np.zeros((n, 2), np.float32)
    for m in notas:
        for det, pan in ((-0.07, 0.2), (0.07, 0.8)):
            f = hz(m) * 2 ** (det / 12)
            ph = r.random() * 6.28
            w = np.sin(2 * np.pi * f * t + ph) + 0.35 * np.sin(4 * np.pi * f * t + ph) + 0.12 * np.sin(6 * np.pi * f * t)
            out[:, 0] += w * (1 - pan); out[:, 1] += w * pan
    out *= env(n, min(1.2, dur * 0.4), min(1.5, dur * 0.4))[:, None]
    for c in (0, 1):
        out[:, c] = filtro(out[:, c], "lowpass", 1800)
    return out / (len(notas) * 2)


def piano(m, dur, vel):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = hz(m)
    w = (np.sin(2 * np.pi * f * t) + 0.5 * np.sin(4 * np.pi * f * t) * np.exp(-t * 3)
         + 0.25 * np.sin(6 * np.pi * f * t) * np.exp(-t * 6))
    w *= np.exp(-t * 2.2) * env(n, 0.004, 0.05)
    return (w * vel).astype(np.float32)


def reverb(x, seg=2.2, mezcla=0.28, semilla=5):
    r = np.random.default_rng(semilla)
    n = int(seg * SR)
    ir = r.normal(0, 1, (n, 2)).astype(np.float32) * np.exp(-np.linspace(0, 6, n))[:, None]
    ir[: int(0.02 * SR)] = 0
    wet = np.stack([fftconvolve(x[:, c], ir[:, c])[: len(x)] for c in (0, 1)], 1)
    wet /= (np.abs(wet).max() + 1e-9) / (np.abs(x).max() + 1e-9)
    return x * (1 - mezcla) + wet * mezcla


def ruido_banda(n, lo, hi, r):
    return filtro(r.normal(0, 1, n), "bandpass", [lo, hi]).astype(np.float32)


def efecto(tipo, dur, r):
    n = max(1, int(dur * SR))
    t = np.arange(n) / SR
    if tipo == "lapiz":  # grafito raspando el papel: ráfagas de 60–180 ms
        x = ruido_banda(n, 1800, 7000, r)
        modul = np.zeros(n, np.float32); p = 0
        while p < n:
            L = int(r.uniform(0.06, 0.18) * SR); g = int(r.uniform(0.02, 0.09) * SR)
            modul[p:p + L] = np.hanning(min(L, n - p)) * r.uniform(0.5, 1)
            p += L + g
        return x * modul * 0.9
    if tipo == "pluma":  # pluma escribiendo: más aguda y suave
        x = ruido_banda(n, 3000, 9000, r)
        modul = 0.5 + 0.5 * np.sin(2 * np.pi * r.uniform(7, 10) * t) ** 2
        return x * modul * env(n, 0.03, 0.08) * 0.55
    if tipo == "pincel":  # pinceladas: barridos de ruido grave
        out = np.zeros(n, np.float32); p = 0
        while p < n:
            L = int(r.uniform(0.18, 0.4) * SR)
            seg = ruido_banda(L, 300, 2500, r) * np.hanning(L)
            out[p:p + L] += seg[: n - p] * r.uniform(0.5, 1)
            p += int(r.uniform(0.25, 0.5) * SR)
        return out * 0.8
    if tipo == "campana":  # campanita: parciales inarmónicos
        n = int(3.5 * SR); t = np.arange(n) / SR
        f0 = r.choice([1318.5, 1567.98, 1760.0])
        w = sum(a * np.sin(2 * np.pi * f0 * k * t) * np.exp(-t * d) for k, a, d in ((1, 1, 1.6), (2.76, 0.4, 3), (5.4, 0.2, 5)))
        return (w * 0.35).astype(np.float32)
    if tipo == "brillo":  # destello: ruido que sube + racimo agudo
        x = ruido_banda(n, 4000, 12000, r) * np.linspace(0, 1, n) ** 2 * 0.5
        for f in (2093, 2637, 3136):
            x += 0.08 * np.sin(2 * np.pi * f * t) * np.linspace(0, 1, n)
        return x * env(n, 0.01, 0.15)
    if tipo == "tic":  # pulso corto tipo madera/pluck para palabras que aparecen
        n = int(0.25 * SR); t = np.arange(n) / SR
        f0 = r.uniform(900, 1300)
        w = np.sin(2 * np.pi * f0 * t) * np.exp(-t * 38) + 0.4 * ruido_banda(n, 2000, 6000, r) * np.exp(-t * 90)
        return (w * 0.6).astype(np.float32)
    if tipo == "golpe_suave":
        n = int(0.6 * SR); t = np.arange(n) / SR
        return (np.sin(2 * np.pi * (60 + 40 * np.exp(-t * 20)) * t) * np.exp(-t * 7) * 0.9).astype(np.float32)
    return np.zeros(n, np.float32)


def tiempos_ruleta(t0, t1, n, i0=0.40, i1=0.24):
    """Igual que en plantillas/ilustrada.py: instantes de una ruleta que acelera."""
    ts, t = [], t0
    for k in range(n):
        ts.append(round(t, 3))
        t += i0 + (i1 - i0) * (k / max(1, n - 1))
    return [x for x in ts if x < t1]


def generar(esc):
    a = esc.get("audio", {})
    dur = esc["duracion"] + 0.5
    n = int(dur * SR)
    r = np.random.default_rng(a.get("semilla", 7))
    bpm = a.get("bpm", 72)
    beat = 60.0 / bpm
    raiz = 48 + NOTAS.get(a.get("tonalidad", "D"), 2)
    modo = a.get("modo", "mayor")
    prog = a.get("progresion", [1, 6, 4, 5] if modo == "mayor" else [1, 6, 3, 7])
    musica = np.zeros((n, 2), np.float32)
    dur_acorde = beat * 4 * a.get("compases_por_acorde", 2)
    t0, k = 0.0, 0
    while t0 < dur:
        notas = acorde(prog[k % len(prog)], raiz, modo)
        p = pad(notas, dur_acorde + 1.0, r)
        i0 = int(t0 * SR); i1 = min(n, i0 + len(p))
        musica[i0:i1] += p[: i1 - i0]
        if a.get("piano", True):
            arpe = [notas[0] + 12, notas[1] + 12, notas[2] + 12, notas[1] + 24]
            pasos = int(dur_acorde / (beat))
            for s in range(pasos):
                if r.random() < a.get("densidad_piano", 0.7):
                    nota = arpe[s % len(arpe)]
                    w = piano(nota, 2.5, r.uniform(0.18, 0.3))
                    j0 = int((t0 + s * beat) * SR); j1 = min(n, j0 + len(w))
                    if j0 >= n: continue
                    musica[j0:j1, 0] += w[: j1 - j0] * 0.55; musica[j0:j1, 1] += w[: j1 - j0] * 0.45
        if a.get("pulso", False):
            for s in range(int(dur_acorde / beat)):
                w = efecto("golpe_suave", 0.6, r) * 0.35
                j0 = int((t0 + s * beat) * SR); j1 = min(n, j0 + len(w))
                if j0 >= n: continue
                musica[j0:j1] += w[: j1 - j0, None]
        t0 += dur_acorde; k += 1
    mot = a.get("motivo")
    if mot:  # celesta: 4 notas que se repiten igual en todos los episodios
        for t_m in mot.get("t", [0.2]):
            for k, nota in enumerate(mot["notas"]):
                w = piano(nota, 3.0, 0.5)
                w[: int(2.0 * SR)] += 0.4 * piano(nota + 12, 2.0, 0.3)
                j0 = int((t_m + k * mot.get("paso", 0.32)) * SR); j1 = min(n, j0 + len(w))
                if j0 >= n: continue
                g = 10 ** ((mot.get("db", -10) + 6) / 20)
                musica[j0:j1, 0] += w[: j1 - j0] * g * (0.4 + 0.2 * k / 3); musica[j0:j1, 1] += w[: j1 - j0] * g * (0.6 - 0.2 * k / 3)
    musica = reverb(musica, mezcla=a.get("reverb", 0.3))
    musica /= np.abs(musica).max() + 1e-9
    musica *= 10 ** (a.get("volumen_musica_db", -6) / 20)
    # fundidos de entrada/salida de la música
    fi, fo = int(a.get("fade_in", 0.4) * SR), int(a.get("fade_out", 1.2) * SR)
    musica[:fi] *= np.linspace(0, 1, fi)[:, None]
    musica[n - fo:] *= np.linspace(1, 0, fo)[:, None]
    fx = np.zeros((n, 2), np.float32)
    eventos = list(a.get("eventos", []))
    if a.get("tics_texto", False):  # un tic en cada palabra que aparece (modo palabras / ruleta)
        for tx in esc.get("textos", []):
            if tx.get("modo") == "palabras":
                eventos += [{"t": ev["t"], "tipo": "tic", "db": a.get("tic_db", -15)} for ev in tx["eventos"]]
            elif tx.get("modo") == "ruleta":
                ts = tx.get("tiempos") or tiempos_ruleta(tx["t0"], tx["t1"], len(tx["palabras"]), *tx.get("intervalos", [0.40, 0.24]))
                eventos += [{"t": t, "tipo": "tic", "db": a.get("tic_db", -15) + 2} for t in ts]
    for ev in eventos:
        w = efecto(ev["tipo"], ev.get("dur", 1.0), r) * 10 ** (ev.get("db", -10) / 20)
        j0 = int(ev["t"] * SR); j1 = min(n, j0 + len(w))
        if j0 >= n: continue
        pan = ev.get("pan", 0.5)
        fx[j0:j1, 0] += w[: j1 - j0] * (1 - pan) * 2 ** 0.5
        fx[j0:j1, 1] += w[: j1 - j0] * pan * 2 ** 0.5
    fx = reverb(fx, seg=1.2, mezcla=0.18, semilla=9)
    mix = musica + fx
    mix = mix[: int(esc["duracion"] * SR)]
    mix /= max(1.0, np.abs(mix).max() / 0.89)
    return mix


if __name__ == "__main__":
    esc = json.load(open(sys.argv[1]))
    mix = generar(esc)
    wavfile.write(sys.argv[2], SR, (mix * 32767).astype(np.int16))
    print("wav", sys.argv[2], f"{len(mix) / SR:.2f}s")
