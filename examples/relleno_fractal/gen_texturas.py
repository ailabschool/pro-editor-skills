"""Escribe las texturas del relleno fractal a examples/relleno_fractal/texturas/.
    python3 gen_texturas.py            # 10 estáticas  <nn>_<estilo>.png
    python3 gen_texturas.py --anim 8   # + 8 cuadros animados por estilo: <nn>_<estilo>_a<k>.png
    python3 gen_texturas.py --size 512 --solo cian,oro
nn = posición en el ciclo del original (00..08); 09 = variante fuera del ciclo.
"""
import os, sys, argparse, importlib.util, time

HERE = os.path.dirname(os.path.abspath(__file__))
FX = os.path.join(HERE, "..", "..", "kit", "fx", "texturas_fractales.py")
spec = importlib.util.spec_from_file_location("texturas_fractales", FX)
TF = importlib.util.module_from_spec(spec); spec.loader.exec_module(TF)
import cv2

ap = argparse.ArgumentParser()
ap.add_argument("--size", type=int, default=1024)
ap.add_argument("--anim", type=int, default=0, help="cuadros animados por estilo (0 = ninguno)")
ap.add_argument("--dt", type=float, default=1.0 / 23.976 * 9, help="segundos entre cuadros animados (1 vuelta del ciclo)")
ap.add_argument("--solo", default="")
ap.add_argument("--out", default=os.path.join(HERE, "texturas"))
a = ap.parse_args()
os.makedirs(a.out, exist_ok=True)
names = TF.TODOS if not a.solo else a.solo.split(",")
for nm in names:
    nn = TF.TODOS.index(nm)
    t0 = time.time()
    cv2.imwrite(os.path.join(a.out, "%02d_%s.png" % (nn, nm)), TF.textura(nm, 0.0, a.size))
    for k in range(a.anim):
        cv2.imwrite(os.path.join(a.out, "%02d_%s_a%d.png" % (nn, nm, k)), TF.textura(nm, (k + 1) * a.dt, a.size))
    print("%-9s %.1fs" % (nm, time.time() - t0), flush=True)
