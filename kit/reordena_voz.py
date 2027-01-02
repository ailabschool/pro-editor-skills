#!/usr/bin/env python3
"""Saca otro video de la misma voz: cambia el orden de sus partes y recalcula los tiempos de cada palabra.

  python3 kit/reordena_voz.py voz.wav palabras.json --pausas                       # dónde se puede cortar sin tocar una palabra
  python3 kit/reordena_voz.py voz.wav palabras.json --orden 53.78-63.92 0-53.70 63.92-fin --sale otro/

Escribe otro/voz.wav, otro/palabras.json y otro/orden.json (con el segundo nuevo de cada parte). No genera voz."""
import argparse, json, os, subprocess, wave
import numpy as np
SR = 48000

def lee(p):
    return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], check=True, capture_output=True).stdout, np.float32).reshape(-1, 2).copy()

def nivel(v, a, b):
    x = v[max(0, int(a * SR)):max(1, int(b * SR))]; return 20 * np.log10(max(1e-6, float(np.sqrt((x ** 2).mean())) if len(x) else 0))

def pausas(P, v, minimo=.18):
    """huecos entre palabras, de la pausa más larga a la más corta: (centro, duración, antes, después, nivel en dB)"""
    o = [((a["e"] + b["s"]) / 2, b["s"] - a["e"], a["w"], b["w"], nivel(v, a["e"], b["s"])) for a, b in zip(P, P[1:]) if b["s"] - a["e"] >= minimo]
    return sorted(o, key=lambda x: -x[1])

def reordena(P, v, tramos, funde=.006):
    """tramos = [(desde, hasta)…] en el orden nuevo. Devuelve voz, palabras e inicio nuevo de cada tramo."""
    k = int(funde * SR); out, Q, ini, t = [], [], [], 0.
    for a, b in tramos:
        x = v[int(round(a * SR)):int(round(b * SR))].copy(); g = np.linspace(0, 1, k, dtype=np.float32)[:, None]; x[:k] *= g; x[-k:] *= g[::-1]
        Q += [dict(p, s=round(p["s"] - a + t, 3), e=round(min(p["e"], b) - a + t, 3)) for p in P if a <= (p["s"] + p["e"]) / 2 < b]
        ini.append(round(t, 3)); out.append(x); t += len(x) / SR
    return np.concatenate(out), Q, ini

def revisa(P, tramos, dur):
    """avisos: corte a media palabra, palabras que se pierden o se repiten"""
    A = []
    for c in sorted({round(x, 3) for t in tramos for x in t}):
        q = next((p for p in P if p["s"] + .02 < c < p["e"] - .02), None)
        if q: A.append(f"FALLA: el corte en {c:.2f} s parte la palabra «{q['w']}» ({q['s']:.2f}–{q['e']:.2f})")
    v = [sum(a <= (p["s"] + p["e"]) / 2 < b for a, b in tramos) for p in P]
    if 0 in v: A.append("AVISO: se quedan fuera: " + " ".join(p["w"] for p, n in zip(P, v) if n == 0)[:160])
    if max(v, default=0) > 1: A.append("AVISO: se repiten: " + " ".join(p["w"] for p, n in zip(P, v) if n > 1)[:160])
    if max(b for _, b in tramos) > dur + .01: A.append(f"FALLA: la voz dura {dur:.2f} s")
    return A

if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("voz"); ap.add_argument("palabras"); ap.add_argument("--pausas", action="store_true"); ap.add_argument("--orden", nargs="+", metavar="DESDE-HASTA"); ap.add_argument("--sale", default="otro")
    a = ap.parse_args(); P = json.load(open(a.palabras, encoding="utf-8")); P = P["palabras"] if isinstance(P, dict) else P; v = lee(a.voz); D = len(v) / SR
    if a.pausas or not a.orden:
        for c, d, x, y, n in pausas(P, v)[:24]: print(f"{c:7.2f} s  pausa {d:.2f} s  {n:6.1f} dB   …{x} | {y}…")
        raise SystemExit
    T = [tuple(D if x == "fin" else float(x) for x in t.split("-")) for t in a.orden]; M = revisa(P, T, D); print("\n".join(M))
    if any(m.startswith("FALLA") for m in M): raise SystemExit(1)
    x, Q, ini = reordena(P, v, T); os.makedirs(a.sale, exist_ok=True)
    w = wave.open(os.path.join(a.sale, "voz.wav"), "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
    json.dump(Q, open(os.path.join(a.sale, "palabras.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    json.dump({"dura": round(len(x) / SR, 3), "partes": [{"de": p, "a": q, "empieza_en": i} for (p, q), i in zip(T, ini)]}, open(os.path.join(a.sale, "orden.json"), "w"), indent=1)
    print(f"{len(Q)} palabras, {len(x) / SR:.2f} s. Uniones que hay que OÍR: " + ", ".join(f"{i:.2f} s" for i in ini[1:]))
