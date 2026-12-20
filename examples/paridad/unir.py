#!/usr/bin/env python3
"""Une los EDL de cada tramo (a_..g_) en edl_completo.json, en orden alfabético de carpeta.
Reescribe rutas relativas, desplaza subtítulos y gráficos globales. Uso: python3 unir.py
Vertical: python3 unir.py --formato 9:16 une los edl_916.json (genéralos con build_edl.py --formato 9:16 en cada
tramo) y escribe edl_completo_916.json y edl_global_916.json."""
import json, os, glob
AQUI = os.path.dirname(os.path.abspath(__file__))

def fix(v, base):
    if isinstance(v, str) and not os.path.isabs(v) and os.path.exists(os.path.join(base, v)):
        return os.path.relpath(os.path.join(base, v), AQUI)
    if isinstance(v, list):
        return [fix(x, base) for x in v]
    if isinstance(v, dict):
        return {k: fix(x, base) for k, x in v.items()}
    return v

import sys
from _formato import formato_arg, nombre, TAM
FMT = formato_arg()                     # --formato 9:16: une los edl_916.json
VERT = FMT == "9:16"
WH = TAM[FMT or "16:9"]
# Ajuste global medido con HyperFrames (measure look): a todos los tramos les faltaba contraste y saturación
GLOBAL = {"contrast": float(sys.argv[1]) if len(sys.argv) > 1 else 1.35, "saturation": float(sys.argv[2]) if len(sys.argv) > 2 else 1.12}
CAPTION = {"size": 0.064, "weight": "Inter-Medium", "color": "#ffffff", "tracking": -0.02, "shadow": 0, "x": 0.5, "y": 0.505}
if VERT:
    CAPTION = dict(CAPTION, size=0.036, max_w=0.86)
out = {"w": WH[0], "h": WH[1], "fps": 24, "shots": [], "captions": [], "gfx": [], "caption_style": CAPTION}
off = 0
# cuadros duplicados entre tramos vecinos (b termina y c empieza en el cuadro 230 del original): se saltan al unir
TRIM = {"c_dinero_tierra": 1}
for d in sorted(glob.glob(os.path.join(AQUI, "[a-z]_*/"))):
    p = os.path.join(d, nombre(FMT))
    if not os.path.exists(p):
        print("falta", p); continue
    e = json.load(open(p, encoding="utf-8"))
    t = TRIM.get(os.path.basename(d.rstrip("/")), 0)
    if t:
        e["shots"][0]["dur"] -= t
        e["shots"][0]["skip"] = e["shots"][0].get("skip", 0) + t
        for c in e.get("captions", []):
            c["f"] = max(c["f"] - t, 0)
        for g in e.get("gfx", []):
            g["start"] = max(g.get("start", 0) - t, 0)
    fin = dict(e.get("finish") or {}); fin.update(GLOBAL)
    shots = fix(e["shots"], d)
    for sh in shots:
        sh.setdefault("finish", fin)
    n = sum(s["dur"] for s in shots)
    out["shots"] += shots
    for c in e.get("captions", []):
        c = dict(c); c["f"] += off; out["captions"].append(c)
    for g in fix(e.get("gfx", []), d):
        g = dict(g); g["start"] = g.get("start", 0) + off; out["gfx"].append(g)
    # EDL del tramo con los ajustes globales, junto a su original (las rutas relativas siguen valiendo)
    loc = json.loads(json.dumps(e["shots"]))
    for sh in loc:
        sh.setdefault("finish", fin)
    one = {"w": WH[0], "h": WH[1], "fps": 24, "shots": loc, "caption_style": CAPTION,
           "captions": e.get("captions", []), "gfx": e.get("gfx", [])}
    json.dump(one, open(os.path.join(d, nombre(FMT, "edl_global")), "w"), ensure_ascii=False)
    print(f"{os.path.basename(d.rstrip('/')):22s} {len(shots):3d} planos {n:5d} cuadros  desde {off}")
    off += n
json.dump(out, open(os.path.join(AQUI, nombre(FMT, "edl_completo")), "w"), ensure_ascii=False)
print("total", off, "cuadros =", round(off / 24, 2), "s (original 75.71 s = 1817 cuadros)")
