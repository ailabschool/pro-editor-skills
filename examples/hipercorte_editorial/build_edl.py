#!/usr/bin/env python3
"""Arma edl.json (16:9) y edl_916.json (9:16) de esta partitura con el material de src/.
  python3 build_edl.py                       # con src/ de este ejemplo
  python3 build_edl.py otra.json carpeta     # otra partitura con tu biblioteca"""
import os, sys, json
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(A, "..", "..", "kit"))
import partitura
P = sys.argv[1] if len(sys.argv) > 1 else os.path.join(A, "partitura.json"); L = os.path.abspath(sys.argv[2] if len(sys.argv) > 2 else os.path.join(A, "src"))
for f, o in (("16:9", "edl.json"), ("9:16", "edl_916.json")):
    p = json.load(open(P, encoding="utf-8")); e = partitura.arma(p, L, f, 1080)
    # "reparto": qué clip va en cada plano, decidido a mano (si la partitura no lo trae, el motor reparte por etiquetas); "look": un solo color para todo
    for s, r in zip(e["shots"], p.get("reparto", [])): s["tomas"] = [{"src": os.path.join(L, r["clip"]), "in": r["in"], "foco": r["foco"], "look": p.get("look")}]; (s.get("p") or {}).pop("looks", None)
    e["finish"].update(p.get("finish", {}))
    if p.get("base"):      # sombra suave en la base: el subtítulo se lee sin sombra propia
        for s in (x for x in e["shots"] if not x["textos"]): s["gfx"] = [{"type": "mmo_sombra", "start": 0, "dur": s["dur"], **p["base"]}]
    t = json.dumps(e, ensure_ascii=False).replace(A + os.sep, "").replace(A + "/", "")
    open(os.path.join(A, o), "w", encoding="utf-8").write(t); print(o, "listo")
