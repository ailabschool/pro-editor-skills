#!/usr/bin/env python3
"""Diseño sonoro por cortes: lee el EDL, pone un sonido en cada corte que lo merece y mezcla voz y música.

  python3 kit/sonido.py edl.json video.mp4 -o final.mp4                     # efectos sobre el video mudo
  python3 kit/sonido.py edl.json video.mp4 -o final.mp4 --voz voz.wav --musica musica.mp3
  python3 kit/sonido.py edl.json --wav efectos.wav --estilo golpes          # solo la pista de efectos
  python3 kit/sonido.py edl.json --lista                                    # qué sonaría y cuándo, sin escribir nada

Los efectos se sintetizan aquí mismo con NumPy (no hay archivos de terceros ni licencias que revisar) y con semilla
fija: el mismo EDL suena igual en cualquier máquina. La mezcla sale a −14 LUFS, el nivel de las redes.

Estilos: `sobrio` (tics y barridos discretos; para ensayo, documental, cabeza parlante), `golpes` (impacto en cada
corte fuerte y subida antes de los planos largos; para motivacional y deportivo), `cine` (golpes graves, barridos
largos y una cama oscura; para edits cinematográficos).
"""
import os, sys, json, argparse, subprocess, shutil, tempfile
import numpy as np

SR = 48000
ESTILOS = {
    #            tic    barrido impacto subida pop    cama   golpe_min_s  esp_tic
    "sobrio": dict(tic=0.30, bar=0.32, imp=0.38, sub=0.00, pop=0.22, cama=0.00, largo=1.6, esp=0.22),
    "golpes": dict(tic=0.34, bar=0.45, imp=0.80, sub=0.42, pop=0.28, cama=0.00, largo=0.9, esp=0.16),
    "cine":   dict(tic=0.18, bar=0.55, imp=0.95, sub=0.50, pop=0.18, cama=0.10, largo=1.3, esp=0.30),
}


# ───────────────────────── síntesis ─────────────────────────
def _ruido(n, rng):
    return rng.standard_normal(n).astype(np.float32)

def _pasa(x, lo, hi):
    """Filtro pasa-banda ideal por FFT (los efectos son cortos: basta y no pide SciPy)."""
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    X[(f < lo) | (f > hi)] = 0
    return np.fft.irfft(X, len(x)).astype(np.float32)

def _env(n, sube, baja, curva=2.0):
    a = int(n * sube)
    e = np.ones(n, np.float32)
    if a > 0:
        e[:a] = np.linspace(0, 1, a) ** curva
    if n - a > 0:
        e[a:] = np.linspace(1, 0, n - a) ** baja
    return e

def tic(rng):
    n = int(SR * 0.045)
    t = np.arange(n) / SR
    x = _pasa(_ruido(n, rng), 2500, 9000) * np.exp(-t * 260) * 0.8 + np.sin(2 * np.pi * 2100 * t) * np.exp(-t * 120) * 0.35
    return x.astype(np.float32), 0.0

def pop(rng):
    n = int(SR * 0.09)
    t = np.arange(n) / SR
    f = 520 + 420 * (t / t[-1])
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 45)).astype(np.float32), 0.0

def barrido(rng, dur=0.42):
    """Whoosh: ruido grave multiplicado por un seno que sube de tono; el pico cae justo en el corte."""
    n = int(SR * dur)
    t = np.arange(n) / SR
    base = _pasa(_ruido(n, rng), 20, 700)
    f = 500 * (6.0 ** (t / dur))
    x = base * np.sin(2 * np.pi * np.cumsum(f) / SR) * _env(n, 0.72, 2.5, 2.2)
    return (x / (np.abs(x).max() + 1e-6)).astype(np.float32), dur * 0.72      # (muestra, segundos antes del corte)

def impacto(rng, grave=1.0):
    n = int(SR * 0.9)
    t = np.arange(n) / SR
    f = 42 + 70 * np.exp(-t * 14)
    cuerpo = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * (5.5 / grave))
    golpe = _pasa(_ruido(n, rng), 60, 2600) * np.exp(-t * 38) * 0.6
    cola = _pasa(_ruido(n, rng), 120, 900) * np.exp(-t * 6) * 0.10
    x = cuerpo + golpe + cola
    return (x / (np.abs(x).max() + 1e-6)).astype(np.float32), 0.0

def subida(rng, dur=1.1):
    n = int(SR * dur)
    t = np.arange(n) / SR
    f = 300 * (9.0 ** (t / dur))
    x = _pasa(_ruido(n, rng), 20, 900) * np.sin(2 * np.pi * np.cumsum(f) / SR) * (t / dur) ** 2.2
    x[-int(SR * 0.012):] *= np.linspace(1, 0, int(SR * 0.012))
    return (x / (np.abs(x).max() + 1e-6)).astype(np.float32), dur

def cama(n, rng):
    t = np.arange(n) / SR
    x = sum(np.sin(2 * np.pi * f * t + p) * (0.6 + 0.4 * np.sin(2 * np.pi * l * t)) for f, p, l in
            ((55.0, 0.0, 0.07), (82.6, 1.3, 0.05), (110.4, 2.1, 0.09)))
    return (x / 3).astype(np.float32)


# ───────────────────────── del EDL a la lista de sonidos ─────────────────────────
def eventos(edl, estilo, con_texto=False):
    """Devuelve [(segundo, tipo, fuerza 0-1)]. No suena cada corte: con planos de medio segundo sería una metralleta."""
    E = ESTILOS[estilo]
    fps = float(edl.get("fps", 24))
    out, t, ult_tic, ult_imp = [], 0.0, -9.0, -9.0
    shots = edl.get("shots", [])
    for i, s in enumerate(shots):
        d = float(s.get("dur", 0)) / fps
        if i > 0:
            if s.get("tin") or shots[i - 1].get("tout"):
                out.append((t, "bar", 1.0))                          # transición animada: barrido que termina en el corte
            if d >= E["largo"] and t - ult_imp >= 1.2:
                out.append((t, "imp", min(1.0, 0.6 + d / 6)))        # entra un plano largo: golpe
                ult_imp = t
                if E["sub"] and t > 1.3:
                    out.append((t, "sub", 1.0))
            elif t - ult_tic >= E["esp"]:
                out.append((t, "tic", 0.6 if d < 0.5 else 1.0))      # corte seco corto: tic
                ult_tic = t
        if s.get("burst"):                                           # ráfaga de planos dentro de un shot
            n = len(s["burst"]) if isinstance(s["burst"], list) else int(s["burst"]) if isinstance(s["burst"], (int, float)) else 4
            for k in range(1, max(2, n)):
                out.append((t + d * k / max(2, n), "tic", 0.5))
        t += d
    for g in edl.get("gfx", []) or []:
        if isinstance(g, dict) and "start" in g:
            out.append((float(g["start"]) / fps, "pop", 0.8))
    if con_texto:
        for c in edl.get("captions", []) or []:
            if isinstance(c, dict) and c.get("new") and "f" in c:
                out.append((float(c["f"]) / fps, "tic", 0.35))
    return sorted(out), t


def pista(edl, estilo="sobrio", con_texto=False, semilla=7):
    E = ESTILOS[estilo]
    ev, dur = eventos(edl, estilo, con_texto)
    n = int(SR * (dur + 1.0))
    L = np.zeros(n, np.float32); R = np.zeros(n, np.float32)
    rng = np.random.default_rng(semilla)
    for k, (t, tipo, fz) in enumerate(ev):
        if tipo == "tic":   x, ant = tic(rng)
        elif tipo == "pop": x, ant = pop(rng)
        elif tipo == "bar": x, ant = barrido(rng, 0.6 if estilo == "cine" else 0.42)
        elif tipo == "imp": x, ant = impacto(rng, 1.5 if estilo == "cine" else 1.0)
        else:               x, ant = subida(rng)
        g = E[tipo] * fz
        if g <= 0:
            continue
        i0 = int((t - ant) * SR)
        if i0 < 0:
            x = x[-i0:]; i0 = 0
        x = x[: max(0, n - i0)]
        pan = 0.5 if tipo in ("imp", "sub") else 0.5 + 0.28 * (1 if k % 2 else -1)     # tics y barridos alternan lado
        if tipo == "bar":                                                             # el barrido cruza de un lado al otro
            p = np.linspace(0.2, 0.8, len(x)) if k % 2 else np.linspace(0.8, 0.2, len(x))
            L[i0:i0 + len(x)] += x * g * np.sqrt(1 - p); R[i0:i0 + len(x)] += x * g * np.sqrt(p)
        else:
            L[i0:i0 + len(x)] += x * g * np.sqrt(1 - pan) * 1.41; R[i0:i0 + len(x)] += x * g * np.sqrt(pan) * 1.41
    if E["cama"]:
        c = cama(n, rng) * E["cama"] * _env(n, min(0.2, 1.5 / max(dur, 1.5)), 1.0, 1.0)
        L += c; R += c
    m = int(SR * dur)
    return np.stack([L[:m], R[:m]], 1), ev, dur


# ───────────────────────── mezcla ─────────────────────────
def leer(ruta, dur=None, bucle=False):
    cmd = ["ffmpeg", "-v", "error"] + (["-stream_loop", "-1"] if bucle else []) + ["-i", ruta, "-f", "f32le", "-ac", "2", "-ar", str(SR)]
    cmd += (["-t", f"{dur:.3f}"] if dur else []) + ["-"]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()

def envolvente(x, ataque=0.06, suelta=0.35):
    a = np.abs(x).max(1)
    paso = SR // 100
    b = a[: len(a) // paso * paso].reshape(-1, paso).max(1)
    e = np.zeros_like(b); v = 0.0
    ka, ks = np.exp(-1 / (ataque * 100)), np.exp(-1 / (suelta * 100))
    for i, s in enumerate(b):
        v = ka * v + (1 - ka) * s if s > v else ks * v + (1 - ks) * s
        e[i] = v
    return np.interp(np.arange(len(x)), np.arange(len(e)) * paso, e).astype(np.float32)

def mezclar(fx, dur, voz=None, musica=None, vol_fx=1.0, vol_musica=0.32):
    n = int(SR * dur)
    mix = np.zeros((n, 2), np.float32)
    mix[: len(fx)] += fx[:n] * vol_fx
    env = None
    if voz:
        v = leer(voz, dur)[:n]
        pico = np.abs(v).max() + 1e-6
        v *= 0.85 / pico
        mix[: len(v)] += v
        env = np.zeros(n, np.float32); env[: len(v)] = envolvente(v)
        mix[: len(fx)] -= fx[:n] * vol_fx * 0.35 * np.clip(env[: len(fx), None] * 6, 0, 1)   # los efectos ceden un poco a la voz
    if musica:
        m = leer(musica, dur, bucle=True)[:n]
        m *= vol_musica / (np.sqrt((m ** 2).mean()) * 6 + 1e-6)
        g = np.ones(n, np.float32)
        if env is not None:
            g = 1 - 0.72 * np.clip(env * 7, 0, 1)                    # la música baja ~11 dB mientras habla la voz
        f = int(SR * 0.6)
        g[:f] *= np.linspace(0, 1, f); g[-f:] *= np.linspace(1, 0, f)
        mix[: len(m)] += m * g[: len(m), None]
    return np.tanh(mix * 0.9) / 0.9                                   # limitador suave: nunca recorta

def escribir_wav(ruta, x):
    import wave
    with wave.open(ruta, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes())


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("edl"); ap.add_argument("video", nargs="?")
    ap.add_argument("-o", "--salida"); ap.add_argument("--wav")
    ap.add_argument("--estilo", choices=list(ESTILOS), default="sobrio")
    ap.add_argument("--voz"); ap.add_argument("--musica")
    ap.add_argument("--vol-fx", type=float, default=1.0); ap.add_argument("--vol-musica", type=float, default=0.32)
    ap.add_argument("--texto", action="store_true", help="tic suave cuando entra un bloque de subtítulo")
    ap.add_argument("--lista", action="store_true"); ap.add_argument("--semilla", type=int, default=7)
    a = ap.parse_args()
    edl = json.load(open(a.edl, encoding="utf-8"))
    fx, ev, dur = pista(edl, a.estilo, a.texto, a.semilla)
    nombres = {"tic": "tic", "bar": "barrido", "imp": "golpe", "sub": "subida", "pop": "pop"}
    cuenta = {}
    for _, t, _ in ev:
        cuenta[nombres[t]] = cuenta.get(nombres[t], 0) + 1
    print(f"{dur:.2f} s, estilo {a.estilo}: " + (", ".join(f"{v} {k}" for k, v in cuenta.items()) or "ningún sonido (un solo plano sin gráficos)"))
    if a.lista:
        for t, tipo, fz in ev:
            print(f"  {t:7.2f} s  {nombres[tipo]:8s} {fz:.2f}")
        return
    for r in (a.voz, a.musica, a.video):
        if r and not os.path.exists(r):
            raise SystemExit(f"No encuentro {r}")
    if not shutil.which("ffmpeg") and (a.video or a.voz or a.musica):
        raise SystemExit("Falta ffmpeg en el PATH: lo uso para leer la voz y la música y para unir el audio al video.")
    mix = mezclar(fx, dur, a.voz, a.musica, a.vol_fx, a.vol_musica)
    tmp = a.wav or os.path.join(tempfile.mkdtemp(), "mezcla.wav")
    escribir_wav(tmp, mix)
    json.dump([{"s": round(t, 3), "tipo": nombres[k], "fuerza": round(f, 2)} for t, k, f in ev],
              open(os.path.splitext(a.salida or tmp)[0] + ".sonido.json", "w"), ensure_ascii=False, indent=0)
    if a.video:
        if not a.salida:
            raise SystemExit("Di dónde escribir el video con sonido: -o final.mp4")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", a.video, "-i", tmp, "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy",
                        "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", "-c:a", "aac", "-b:a", "192k", "-shortest",
                        "-movflags", "+faststart", a.salida], check=True)
        print("escrito", a.salida)
    elif a.wav:
        print("escrito", a.wav)
    else:
        raise SystemExit("Pasa el video y -o final.mp4, o --wav pista.wav, o --lista.")


if __name__ == "__main__":
    main()
