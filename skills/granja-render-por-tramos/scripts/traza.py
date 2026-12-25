"""Qué archivos usa de verdad un video, para llevarlo a otra computadora: lo arma, pide cuadros salteados y anota todo lo que abre.

  python3 traza.py mi_video.py --raiz ~/proyecto [--cada 12]      → mi_video.traza.json (rutas relativas a la raíz)"""
import argparse, json, os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('video'); p.add_argument('--raiz', default='.'); p.add_argument('--cada', type=int, default=12); p.add_argument('--sale'); a = p.parse_args(); R = os.path.realpath(os.path.expanduser(a.raiz)); V, FUERA = set(), set()
SISTEMA = tuple(os.path.realpath(x) for x in {sys.prefix, sys.base_prefix, '/proc', '/sys', '/dev', '/etc', '/usr', '/lib', '/tmp'} if os.path.realpath(x) not in ('/',) and not R.startswith(os.path.realpath(x)+os.sep))
def anota(q):
    try: q = os.path.realpath(os.fsdecode(q))
    except Exception: return
    if not os.path.isfile(q) or '__pycache__' in q: return
    if q.startswith(R+os.sep): V.add(os.path.relpath(q, R))
    elif not q.startswith(SISTEMA) and 'site-packages' not in q and 'dist-packages' not in q: FUERA.add(q)
sys.addaudithook(lambda e, x: anota(x[0]) if e == 'open' and x and isinstance(x[0], (str, bytes, os.PathLike)) else None)
import cv2, functools      # OpenCV y FreeType abren por su cuenta, sin avisar a Python
for n in ('VideoCapture', 'imread'):
    f = getattr(cv2, n); setattr(cv2, n, (lambda f: functools.wraps(f)(lambda *x, **k: (x and isinstance(x[0], str) and anota(x[0]), f(*x, **k))[1]))(f))
try:
    from PIL import ImageFont; _t = ImageFont.truetype; ImageFont.truetype = lambda font=None, *x, **k: (isinstance(font, (str, os.PathLike)) and anota(font), _t(font, *x, **k))[1]
except ImportError: pass
from granja import abre
anota(a.video); d = abre(a.video); G = set(range(0, d.total, a.cada)) | {d.total-1} | {g for x in getattr(d, 'S', []) if isinstance(x, dict) and 'f' in x for g in (x['f'], x['f']+x.get('n', 1)-1)}; mal = 0
for g in sorted(G):
    try: d.cuadro(min(g, d.total-1))
    except Exception as e: mal += 1; print('ERROR en el cuadro', g, repr(e)[:160])
for m in list(sys.modules.values()): anota(getattr(m, '__file__', None) or '')
s = a.sale or os.path.splitext(a.video)[0]+'.traza.json'; json.dump(dict(raiz=os.path.basename(R), video=os.path.relpath(os.path.realpath(a.video), R), archivos=sorted(V)), open(s, 'w', encoding='utf-8'), ensure_ascii=False, indent=0); print(f'{len(V)} archivos en {len(G)} cuadros · {s}'); [print('FUERA de la raíz, no viajará:', q) for q in sorted(FUERA)[:20]]; sys.exit(bool(mal or FUERA))
