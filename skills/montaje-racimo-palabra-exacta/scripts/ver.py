"""Mira, lista o renderiza un módulo de escenas (un .py con arma()).

  python3 ver.py ejemplo/luna.py hoja.jpg 0.0 0.5 1.2          # cuadros sueltos, en segundos
  python3 ver.py ejemplo/luna.py hoja.jpg --cada 7 --de 0 --a 6   # uno de cada 7 cuadros, del segundo 0 al 6
  python3 ver.py ejemplo/luna.py --lista                       # escenas, segundo de entrada, cuadros y transición
  python3 ver.py ejemplo/luna.py video.mp4                     # render completo, sin audio
Agrega --formato 16:9 para horizontal, --cols 9 y --ancho 210 para la hoja."""
import argparse, importlib.util, os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
def carga(p): s = importlib.util.spec_from_file_location(os.path.splitext(os.path.basename(p))[0], os.path.abspath(p)); m = importlib.util.module_from_spec(s); sys.path.insert(0, os.path.dirname(os.path.abspath(p))); s.loader.exec_module(m); return m
if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('modulo'); p.add_argument('sale', nargs='?'); p.add_argument('segundos', nargs='*', type=float)
    p.add_argument('--cada', type=int); p.add_argument('--de', type=float, default=0); p.add_argument('--a', type=float); p.add_argument('--cols', type=int, default=9); p.add_argument('--ancho', type=int); p.add_argument('--formato', choices=['9:16', '16:9'], default=os.environ.get('RACIMO_FORMATO', '9:16')); p.add_argument('--lista', action='store_true'); p.add_argument('--crf', type=int, default=17)
    a = p.parse_args(); os.environ['RACIMO_FORMATO'] = a.formato; d = carga(a.modulo).arma(); import motor as M; F = M.FPS; fin = min(d.total, round(a.a*F)) if a.a else d.total
    if a.lista or not a.sale:
        print(f'{d.total} cuadros · {d.total/F:.2f} s · {len(d.S)} escenas · {M.W}×{M.H}')
        for k, x in enumerate(d.S): print(f"{k:3d}  {x['f']/F:6.2f} s  {x['n']:4d} cuadros  {x['fn'].__name__:12s} {x['tr'][0] if x['tr'] else 'corte'}")
    elif a.sale.lower().endswith('.mp4'): M.rinde(d, a.sale, round(a.de*F), fin, a.crf); print(a.sale)
    else: M.hoja(d, a.sale, cols=a.cols, w=a.ancho or (210 if M.VERT else 420), fs=[min(d.total-1, round(s*F)) for s in a.segundos] or list(range(round(a.de*F), fin, a.cada or 12)))
