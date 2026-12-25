#!/usr/bin/env python3
"""Arma edl.json (16:9) y edl_916.json (9:16) de esta partitura con el material de src/.
  python3 build_edl.py                       # con src/ de este ejemplo
  python3 build_edl.py otra.json carpeta     # otra partitura con tu biblioteca"""
import os, sys, json
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(A, "..", "..", "kit"))
import partitura
P = sys.argv[1] if len(sys.argv) > 1 else os.path.join(A, "partitura.json"); L = os.path.abspath(sys.argv[2] if len(sys.argv) > 2 else os.path.join(A, "src"))
for f, o in (("16:9", "edl.json"), ("9:16", "edl_916.json")):
    t = json.dumps(partitura.arma(json.load(open(P, encoding="utf-8")), L, f, 720), ensure_ascii=False).replace(A + os.sep, "").replace(A + "/", "")
    open(os.path.join(A, o), "w", encoding="utf-8").write(t); print(o, "listo")
