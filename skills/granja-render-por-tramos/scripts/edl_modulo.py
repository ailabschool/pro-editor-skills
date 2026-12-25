"""Puente para que la granja renderice un EDL de Pro Editor: arma(edl) → objeto con .total, .fps y .cuadro(g)."""
import json, os, sys
def _kit():
    d = os.path.dirname(os.path.abspath(__file__)); L = [os.environ.get('PROEDIT_KIT', '')]
    while os.path.dirname(d) != d: L.append(d+'/kit'); d = os.path.dirname(d)
    for k in L:
        if k and os.path.exists(k+'/proedit.py'): return k
    raise SystemExit('No encuentro kit/proedit.py; apunta PROEDIT_KIT a la carpeta kit del repo.')
def arma(p):
    sys.path.insert(0, _kit()); import proedit; R = proedit.Render(json.load(open(p, encoding='utf-8')), os.path.dirname(os.path.abspath(p)))
    class D: total, fps, cuadro = R.total, R.fps, staticmethod(R.frame)
    return D()
