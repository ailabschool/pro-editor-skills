#!/usr/bin/env python3
"""Une bloques hechos como módulos de Python (`cuadro(n)`, n global) en un solo video, comprimiendo una sola vez.

  python3 kit/une_modulos.py montaje.json --bloque a                    # renderiza el bloque a completo
  python3 kit/une_modulos.py montaje.json --parche a 440 464            # rehace solo esos cuadros, sin tocar el bloque
  python3 kit/une_modulos.py montaje.json --hoja hoja.jpg --cada 12     # hoja con número de cuadro
  python3 kit/une_modulos.py montaje.json --uniones uniones.jpg         # 3 cuadros antes y 3 después de cada unión
  python3 kit/une_modulos.py montaje.json --efectos sfx.json            # junta las listas SFX de todos los módulos
  python3 kit/une_modulos.py montaje.json --wav mezcla.wav --sale final.mp4

montaje.json: {"w":1080,"h":1920,"fps":24,"bloques":[{"id":"a","desde":0,"hasta":243},…]}. Cada id es <id>.py junto al json.
Se niega a unir si a un bloque le falta o le sobra un cuadro."""
import argparse, glob, importlib, json, os, re, subprocess, sys
import cv2, numpy as np

class Montaje:
    def __init__(s, p):
        s.J = json.load(open(p, encoding="utf-8")); s.dir = os.path.dirname(os.path.abspath(p)); s.B = s.J["bloques"]; s.w, s.h, s.fps = s.J["w"], s.J["h"], s.J.get("fps", 24); s.r = os.path.join(s.dir, f"render_{s.w}x{s.h}"); os.makedirs(s.r, exist_ok=True); os.environ["CUADRO"] = f"{s.w},{s.h},{s.fps}"
        sys.path[:0] = [s.dir, os.path.dirname(os.path.abspath(__file__))]
        for x, y in zip(s.B, s.B[1:]):
            if x["hasta"] != y["desde"]: raise SystemExit(f"FALLA: {x['id']} acaba en {x['hasta']} y {y['id']} empieza en {y['desde']}")
    def bloque(s, i): return next(b for b in s.B if b["id"] == i)
    def mod(s, i): return importlib.import_module(i)
    def escribe(s, sal, cuadros, crf=12):
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{s.w}x{s.h}", "-r", str(s.fps), "-i", "-", "-c:v", "libx264", "-crf", str(crf), "-preset", "fast", "-pix_fmt", "yuv420p", sal], stdin=subprocess.PIPE)
        for f in cuadros:
            if f.shape != (s.h, s.w, 3) or f.dtype != np.uint8: raise SystemExit(f"FALLA: cuadro {f.shape} {f.dtype}")
            p.stdin.write(f.tobytes())
        p.stdin.close()
        if p.wait(): raise SystemExit("FALLA: ffmpeg")
    def hace(s, i, a, b, sal): m = s.mod(i); s.escribe(sal, (m.cuadro(n) for n in range(a, b)))
    def parches(s, i):
        o = []
        for f in glob.glob(os.path.join(s.r, f"{i}__*_*.mp4")): a, b = map(int, re.search(r"__(\d+)_(\d+)\.mp4$", f).groups()); o.append((os.path.getmtime(f), a, b, f))
        return [x[1:] for x in sorted(o)]                       # el más nuevo manda
    def cuadros(s):
        """(n, id, cuadro) de todo el video, con los parches encima"""
        for b in s.B:
            base = os.path.join(s.r, b["id"] + ".mp4"); n = b["desde"]; P = {}
            for a, z, f in s.parches(b["id"]):
                if os.path.exists(base) and os.path.getmtime(f) < os.path.getmtime(base): continue          # el bloque se rehizo después
                for k, im in zip(range(a, z), lee(f)): P[k] = f, k - a
            abiertos = {}
            for im in lee(base):
                if n in P:
                    f, k = P[n]
                    if f not in abiertos: abiertos[f] = cv2.VideoCapture(f)
                    abiertos[f].set(cv2.CAP_PROP_POS_FRAMES, k); im = abiertos[f].read()[1]
                yield n, b["id"], im; n += 1
            if n != b["hasta"]: raise SystemExit(f"FALLA: el bloque {b['id']} trae {n - b['desde']} cuadros y debían ser {b['hasta'] - b['desde']}")

def lee(p):
    if not os.path.exists(p): raise SystemExit(f"FALLA: falta {p}: renderiza ese bloque con --bloque")
    c = cv2.VideoCapture(p)
    while True:
        ok, f = c.read()
        if not ok: return
        yield f

def hoja(C, sal, cols, w=200):
    L = []
    for n, i, f in C: m = cv2.resize(f, (w, int(w * f.shape[0] / f.shape[1])), interpolation=cv2.INTER_AREA); cv2.putText(m, f"{i} {n}", (5, 17), 0, .5, (0, 0, 0), 3); cv2.putText(m, f"{i} {n}", (5, 17), 0, .5, (0, 255, 255), 1); L.append(m)
    while len(L) % cols: L.append(np.zeros_like(L[0]))
    cv2.imwrite(sal, np.vstack([np.hstack(L[k:k + cols]) for k in range(0, len(L), cols)]), [1, 88])

if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument("montaje")
    ap.add_argument("--bloque", nargs="+"); ap.add_argument("--parche", nargs=3, metavar=("ID", "DESDE", "HASTA")); ap.add_argument("--hoja"); ap.add_argument("--cada", type=int, default=12); ap.add_argument("--cols", type=int, default=12); ap.add_argument("--uniones"); ap.add_argument("--efectos"); ap.add_argument("--separa", type=float, default=.5, help="segundos mínimos entre efectos"); ap.add_argument("--wav"); ap.add_argument("--sale"); ap.add_argument("--crf", type=int, default=18)
    a = ap.parse_args(); M = Montaje(a.montaje)
    for i in a.bloque or []: b = M.bloque(i); M.hace(i, b["desde"], b["hasta"], os.path.join(M.r, i + ".mp4")); print("bloque", i, b["hasta"] - b["desde"], "cuadros")
    if a.parche: i, x, y = a.parche[0], int(a.parche[1]), int(a.parche[2]); M.hace(i, x, y, os.path.join(M.r, f"{i}__{x}_{y}.mp4")); print("parche", i, x, y)
    if a.hoja: hoja((q for q in M.cuadros() if q[0] % a.cada == 0), a.hoja, a.cols)
    if a.uniones: U = {b["desde"] + k for b in M.B[1:] for k in range(-3, 3)}; hoja((q for q in M.cuadros() if q[0] in U), a.uniones, 6, 260)
    if a.efectos:
        S, u = [], -1e9
        for b in M.B:
            for n, t, v in sorted(getattr(M.mod(b["id"]), "SFX", [])):
                if n - u >= a.separa * M.fps: S.append([int(n), t, v]); u = n
                else: print(f"fuera por pegado: {t} en {n}")
        json.dump(S, open(a.efectos, "w")); print(len(S), "efectos")
    if a.sale:
        mudo = a.sale + ".mudo.mp4"; k = 0
        def cuenta():
            global k
            for _, _, f in M.cuadros(): k += 1; yield f
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{M.w}x{M.h}", "-r", str(M.fps), "-i", "-"] + (["-i", a.wav, "-map", "0:v", "-map", "1:a", "-c:a", "aac", "-b:a", "256k"] if a.wav else []) + ["-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:v", "libx264", "-crf", str(a.crf), "-maxrate", "10M", "-bufsize", "20M", "-preset", "medium", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", mudo], stdin=subprocess.PIPE)
        for f in cuenta(): p.stdin.write(f.tobytes())
        p.stdin.close()
        if p.wait(): raise SystemExit("FALLA: ffmpeg")
        from sin_metadatos import limpia
        r = limpia(mudo, a.sale); os.remove(mudo); print(f"{a.sale}: {k} cuadros, {k / M.fps:.2f} s, " + ("sin metadatos" if not r else "AVISO, quedan rastros: " + "; ".join(r)))
