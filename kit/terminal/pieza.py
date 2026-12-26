#!/usr/bin/env python3
"""Arma una pieza vertical con las escenas de terminal: cada escena deja su plano, su transición y sus sonidos; al final se monta con proedit y se mezcla.

    from terminal import *
    v = Term("demo", palabras="palabras.json", voz="voz.wav")     # sin voz: Term("demo") y tiempos en segundos
    v.consola(0, 3, [("$", "ls respaldos", .2), ("B", "NADA", 1.8)])
    v.escena(3, 6, trazo2.elo, …)                                 # cualquier lámina o escena de render()
    v.fin(6); v.main()                                            # edl | hoja archivo.jpg | (nada) = demo/demo.mp4

`palabras` es [{"w","s","e"}] en segundos (skill voz-a-palabras-json). Donde se pide un tiempo cabe una frase: entra cuando la voz la dice.
Escena → t, fin en segundos de la pieza; lo de adentro, relativo a la escena o una frase."""
import sys, os, re, json, subprocess, unicodedata
import cv2; cv2.setNumThreads(1)                                  # ANTES de cualquier uso: con hilos abiertos, fork() se queda trabado
import numpy as np
from rutas import ROOT, KIT
import cine, foley, trazo
from cine import HU, VE, CI, RO, RS, MO, AM, FPS
NA_ = cine.NA; TEAL, NIGHT, AMBER, BW = "teal", "night", "amber", "bw"
_t = lambda tipo, n, **k: dict({"type": tipo, "frames": n}, **k)
TR_ = {"destello": _t("flash", 6), "glitch": _t("glitch", 6)}
def _norm(w): return re.sub(r"[^a-z0-9ñ]", "", unicodedata.normalize("NFD", w.lower().replace("ñ", "\0")).encode("ascii", "ignore").decode().replace("\0", "ñ"))
class Pieza:
    def __init__(s, nombre, palabras=None, voz=None, musica=None, estilo=None, rejilla=1):
        s.nombre, s.voz, s.musica, s.g = nombre, voz, musica, rejilla; s.words = json.load(open(palabras)) if isinstance(palabras, str) else palabras or []; s.toks = [_norm(w["w"]) for w in s.words]; s.S = []; s.E = []; s.usados = {}; s.faltan = []; s.END = None
        cine.DIFERIR = True; trazo.FIG["n"] = 0; cine.estilo(**(estilo or dict(trama="tech", tinte=(7, 9, 13), punto=(10, 10, 12))))
    # tiempos
    def snap(s, t): return round(round(t * FPS) / s.g) * s.g / FPS
    def busca(s, frase, t0=0.):
        q = [x for x in map(_norm, frase.split()) if x]; I = [i for i in range(len(s.toks) - len(q) + 1) if s.toks[i:i + len(q)] == q]
        if not I: raise SystemExit(f"[{s.nombre}] la voz no dice: {frase!r}")
        return next((i for i in I if s.words[i]["s"] >= t0 - .3), I[-1])
    def T(s, frase): return s.words[s.busca(frase)]["s"]
    def R(s, x, t0): return round(max(0, (s.words[s.busca(x, t0)]["s"] if isinstance(x, str) else x) - s.snap(t0)), 3)
    def W(s, frase, t0):
        """palabras de una frase con su tiempo relativo a la escena: [(palabra, t)]"""
        i = s.busca(frase, t0); j = 0; out = []
        for x in frase.split(): out.append((x, round(max(0, s.words[i + j]["s"] - s.snap(t0)), 3))); j += bool(_norm(x))
        return out
    # sonido
    def ev(s, tipo, t, db=0., pan=None, dur=None, **k): s.E.append((tipo, float(s.T(t) if isinstance(t, str) else t), db, dur))
    def suena(s, *E): [s.ev(e[0], e[1], *(e[2:3] or (0,)), **(e[3] if len(e) > 3 else {})) for e in E]
    def cama(s, nom, t0, t1, db=0.): s.ev(nom, t0, db, dur=max(.3, t1 - t0))
    # planos
    def at(s, t, **k): s.S.append((s.snap(t), k))
    def u(s, i, inn=0):
        """un clip se usa una sola vez por pieza. Acepta una ruta o el número de un plano propio (900001…)"""
        if str(i) in s.usados: raise SystemExit(f"[{s.nombre}] clip repetido: {i}")
        s.usados[str(i)] = 1
        if re.fullmatch(r"900\d{3}", str(i)):
            p = f"{ROOT}/mk/{i}.mp4"
            if not os.path.exists(p): s.faltan.append(int(i))      # se calcula al dibujar, no al revisar el plan
            return p
        p = os.path.abspath(str(i))
        if not os.path.exists(p): raise SystemExit(f"[{s.nombre}] no existe el clip {i}")
        return p
    def _tin(s, k, tin, accent):
        if tin: k["tin"] = TR_[tin] if isinstance(tin, str) else tin
        if accent: k["accent"] = accent
        return k
    def tipo(s, t, fin, f, *a, tin=None, accent=None, **k):
        """escena dibujada: f(duración, *a, **k) → MP4"""
        t = s.T(t) if isinstance(t, str) else t; fin = s.T(fin) if isinstance(fin, str) else fin; s.at(t, **s._tin(dict(src=f(round(s.snap(fin) - s.snap(t), 4), *a, **k), look="none", clean=True), tin, accent))
    def escena(s, t, fin, f, *a, **k):
        """lámina de trazo/trazo2 con el sonido de la línea que se dibuja"""
        t = s.T(t) if isinstance(t, str) else t; s.tipo(t, fin, f, *a, **k); s.suena(("trazo", s.snap(t) + .02), ("interruptor", s.snap(t), -3))
    def clip(s, t, i, inn=1., look=TEAL, tin=None, accent=None, zoom=(1.05, 1.2), titulo="", **k):
        """toma real o plano propio; titulo = qué se ve, para que suene a eso"""
        t = s.T(t) if isinstance(t, str) else t; s.at(t, **s._tin(dict(src=s.u(i), look=look, cam={"s": list(zoom)}, **{"in": inn}, **k), tin, accent)); [s.ev(a, s.snap(t) + r, g, dur=1.6) for a, r, g in foley.para(titulo)]
    def gx(s, t, i, gfx, inn=1., look="none", post=None, cam=(1.04, 1.14), **k): s.clip(t, i, inn, look, zoom=cam, gfx=[dict({"start": 0, "dur": 400}, **g) for g in gfx], **({"post": post} if post else {}), **k)
    def fin(s, t): s.END = s.snap(s.T(t) if isinstance(t, str) else t)
    # salida
    def edl(s):
        q = sorted(s.S, key=lambda x: x[0]); end = s.END or (max([w["e"] for w in s.words] or [0]) + .5); T = [x[0] for x in q] + [end]; sh = []
        if not q or T[0] > 0: raise SystemExit(f"[{s.nombre}] la primera escena debe empezar en 0")
        for (t, k), b in zip(q, T[1:]):
            d = int(round((b - t) * FPS))
            if d < 2: raise SystemExit(f"[{s.nombre}] hay una escena de {d} cuadros en {t:.2f} s")
            sh.append(dict(k, dur=d))
        return {"w": cine.W, "h": cine.H, "fps": FPS, "finish": {"vignette": .35, "grain": .02, "bloom": .15, "soft": .2, "ca": .001, "cap": .95}, "shots": sh, "captions": [], "gfx": []}
    def main(s):
        a = sys.argv[1:]; os.makedirs(s.nombre, exist_ok=True); E = s.edl(); f = f"{s.nombre}/edl.json"; json.dump(E, open(f, "w"), ensure_ascii=False, indent=1); dur = sum(x["dur"] for x in E["shots"]) / FPS; print(f"{s.nombre}: {len(E['shots'])} planos · {dur:.2f} s · {len(s.E)} sonidos")
        if a[:1] == ["edl"]: return
        for i in s.faltan: import propios; print("calculando el plano propio", i, flush=True); propios.haz(i, propios.L[i][2])
        cine.corre(int(os.environ.get("PROCESOS", 2))); run = lambda *c: subprocess.run([sys.executable, f"{KIT}/proedit.py", *c], check=True)
        if a[:1] == ["hoja"]: return run(f, "--sheet", a[1], "--every", a[2] if len(a) > 2 else "12")
        run(f, f"{s.nombre}/mudo.mp4"); P = foley.mezcla(s.E, dur); import sonido
        fx = sonido.mezclar(P, dur, s.voz, s.musica, vol_musica=.16); sonido.escribir_wav(f"{s.nombre}/mezcla.wav", fx)
        subprocess.run(["ffmpeg", "-nostdin", "-y", "-v", "error", "-i", f"{s.nombre}/mudo.mp4", "-i", f"{s.nombre}/mezcla.wav", "-c:v", "copy", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", f"{s.nombre}/{s.nombre}.mp4"], check=True); print("listo:", f"{s.nombre}/{s.nombre}.mp4")
