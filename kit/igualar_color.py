#!/usr/bin/env python3
"""Iguala clips de rodajes distintos a una misma referencia de color y mide antes y después.

  python3 kit/igualar_color.py --edl examples/mundos_color/edl.json --hoja antes_despues.jpg
  python3 kit/igualar_color.py --ref mi_referencia.jpg clip1.mp4 clip2.mp4 --hoja hoja.jpg
  python3 kit/igualar_color.py --mundo ciudad clip1.mp4 clip2.mp4

Con --ref, la referencia es una foto o video tuyo: se imprime el bloque "grado" para pegar en el plano del EDL.
La distancia junta luz (percentiles 2, 50 y 98 de L) y tono (a, b en sombras, medios y luces): menos es más parecido.
"""
import argparse, json, os, sys
import cv2, numpy as np

KIT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, KIT)
sys.path.insert(0, os.path.join(KIT, "fx"))
import proedit
import mu_mundos as mu
mu.PE = proedit


def cuadros(path, t0=0.0, dur=None):
    if os.path.splitext(path)[1].lower() in (".jpg", ".jpeg", ".png", ".webp"):
        im = cv2.imread(path)
        if im is None:
            raise SystemExit("no pude leer " + path)
        return [im]
    c = cv2.VideoCapture(path)
    total = c.get(cv2.CAP_PROP_FRAME_COUNT) / (c.get(cv2.CAP_PROP_FPS) or 24)
    dur = dur or max(total - t0, .1)
    out = []
    for q in (.1, .5, .9):
        c.set(cv2.CAP_PROP_POS_MSEC, 1000 * min(t0 + dur * q, max(total - .05, 0)))
        ok, f = c.read()
        if ok:
            out.append(f)
    if not out:
        raise SystemExit("no pude leer " + path + " (¿falta el material? python3 kit/material.py <ejemplo>)")
    return out


def distancia(m, meta):
    dl = np.mean(np.abs(np.subtract(m["luz"], meta["luz"])))
    dt = np.mean([np.hypot(a - x, b - y) for (a, b), (x, y) in zip(m["tono"], meta["tono"])])
    return float(dl), float(dt)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("clips", nargs="*")
    ap.add_argument("--edl")
    ap.add_argument("--ref")
    ap.add_argument("--mundo", default="desierto", choices=sorted(mu.MUNDOS))
    ap.add_argument("--hoja")
    a = ap.parse_args()
    lista = []                                       # (nombre, ruta, segundo, duración, referencia)
    if a.edl:
        e = json.load(open(a.edl, encoding="utf-8"))
        base = os.path.dirname(os.path.abspath(a.edl))
        fps = e.get("fps", 24)
        for s in e["shots"]:
            if s.get("scene") == "mu_toma":
                lista.append((s["mundo"] + " · " + os.path.basename(s["src"]), os.path.join(base, s["src"]), s.get("in", 0),
                              s["dur"] / fps * s.get("speed", 1), mu.meta_de(s), s.get("piel", 0), s.get("fuerza", 1.0)))
    else:
        meta = dict(mu.MUNDOS[a.mundo])
        if a.ref:
            m = mu.medir(cuadros(a.ref))
            meta.update(luz=[round(v) for v in m["luz"]], tono=[[round(x), round(y)] for x, y in m["tono"]], halo=0.0)
            print('"grado": ' + json.dumps({"luz": meta["luz"], "tono": meta["tono"], "halo": .3}))
        lista = [(os.path.basename(c), c, 0, None, meta, 0, 1.0) for c in a.clips]
    if not lista:
        raise SystemExit("dame clips o --edl")
    filas, antes, despues = [], [], []
    print("%-32s %15s %15s" % ("plano", "antes luz/tono", "después"))
    for nombre, ruta, t0, dur, meta, piel, fuerza in lista:
        F = cuadros(ruta, t0, dur)
        m = mu.medir(F)
        G = [mu.etalonar(f, m, meta, fuerza, piel, halo=0) for f in F]      # se mide sin halación
        d0, d1 = distancia(m, meta), distancia(mu.medir(G), meta)
        antes.append(d0); despues.append(d1)
        print("%-32s %7.1f /%5.1f %8.1f /%5.1f" % (nombre[:32], d0[0], d0[1], d1[0], d1[1]))
        f = F[len(F) // 2]
        par = [cv2.resize(x, (480, 270), interpolation=cv2.INTER_AREA) for x in (f, mu.etalonar(f, m, meta, fuerza, piel))]
        cv2.putText(par[0], nombre, (8, 20), 0, .55, (255, 255, 255), 1, cv2.LINE_AA)
        filas.append(np.hstack(par))
    A, D = np.mean(antes, 0), np.mean(despues, 0)
    print("%-32s %7.1f /%5.1f %8.1f /%5.1f" % ("PROMEDIO", A[0], A[1], D[0], D[1]))
    if a.hoja:
        cv2.imwrite(a.hoja, np.vstack(filas), [1, 85])
        print("hoja antes | después:", a.hoja)


if __name__ == "__main__":
    main()
