"""Revisa un módulo de escenas antes del render largo. Termina en «Todo listo» o sale con error y dice qué corregir.

  python3 verifica.py ejemplo/luna.py                 # ejemplo incluido: instalación + reglas + comparación con la huella guardada
  python3 verifica.py mi_video.py --formato 16:9      # tu video: solo reglas
  python3 verifica.py mi_video.py --guarda            # guarda su huella (6 cuadros chicos) para comparar en otra máquina

Reglas: el cuadro 0 no es negro · ninguna palabra se sale del cuadro ni de la zona segura · ningún texto que se lee mide menos de
30 px · la última palabra de cada escena se queda al menos 0.35 s · ninguna escena dura menos de 3 cuadros."""
import argparse, json, os, shutil, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('modulo'); p.add_argument('--formato', choices=['9:16', '16:9'], default='9:16'); p.add_argument('--guarda', action='store_true'); a = p.parse_args(); os.environ['RACIMO_FORMATO'] = a.formato
F, A = [], []
for m, q in (('cv2', 'opencv-python'), ('numpy', 'numpy'), ('PIL', 'pillow')):
    try: __import__(m)
    except ImportError: F.append(f'falta {q}: pip install {q}')
if not shutil.which('ffmpeg'): F.append('falta ffmpeg en el PATH (escribe el MP4)')
for f in ('Montserrat-var.ttf', 'Montserrat-Italic-var.ttf', 'IBMPlexMono-Medium.ttf'):
    if not os.path.exists(f'{AQUI}/fonts/{f}'): F.append(f'falta fonts/{f}: copia la carpeta scripts completa')
if F: print('\n'.join('FALLA  '+x for x in F)); sys.exit(1)
import cv2, numpy as np, motor as M
from ver import carga
d = carga(a.modulo).arma(); W, H, FPS = M.W, M.H, M.FPS; Z = (70, 230, 1000, 1600) if M.VERT else (90, 70, 1830, 1010)      # zona segura x0, y0, x1, y1
# ── cada palabra que se dibuja deja su caja: se mira el último cuadro de cada escena
cajas = []; orig = M.C._palabra
def espia(c, wd, xx, base, px, w, it, tr, mo, co, g, *r, **k): cajas.append((c.k, wd, xx, base-px*.75, xx+(len(wd)*px*.6 if mo else M.largo(wd, px, w, it, tr)), base+px*.05, px, g)); return orig(c, wd, xx, base, px, w, it, tr, mo, co, g, *r, **k)
M.C._palabra = espia
for k, x in enumerate(d.S):
    if x['n'] < 3: F.append(f"escena {k} ({x['fn'].__name__}): dura {x['n']} cuadros; su '@frase' casi coincide con la siguiente")
    cajas.clear(); d.escena(k, x['n']-1); nom = f"escena {k} ({x['fn'].__name__}, {x['f']/FPS:.1f} s)"
    for _, wd, x0, y0, x1, y1, px, g in cajas:
        if x0 < 0 or y0 < 0 or x1 > W or y1 > H: F.append(f'{nom}: «{wd}» se sale del cuadro (x {x0:.0f}–{x1:.0f}, y {y0:.0f}–{y1:.0f})')
        elif x0 < Z[0]-4 or y0 < Z[1]-4 or x1 > Z[2]+4 or y1 > Z[3]+4: A.append(f'{nom}: «{wd}» queda fuera de la zona segura (x {x0:.0f}–{x1:.0f}, y {y0:.0f}–{y1:.0f})')
        if px < 30: A.append(f'{nom}: «{wd}» mide {px:.0f} px; menos de 30 no se lee en un teléfono')
    if cajas and min(c[-1] for c in cajas)/FPS < .35: A.append(f"{nom}: «{min(cajas, key=lambda c: c[-1])[1]}» solo se queda {min(c[-1] for c in cajas)/FPS:.2f} s; pide 0.35")
M.C._palabra = orig
f0 = d.cuadro(0)
if f0.mean() < 22: F.append(f'el cuadro 0 es casi negro (luz media {f0.mean():.0f}): el gancho necesita imagen desde el primer cuadro')
# ── huella: seis cuadros en miniatura
hu = os.path.splitext(a.modulo)[0]+'.huella.json'; J = json.load(open(hu)) if os.path.exists(hu) else {}; G = [int(d.total*q) for q in (.02, .18, .38, .58, .72, .95)]
def mini(g): return cv2.resize(d.cuadro(g), (18, 32) if M.VERT else (32, 18), interpolation=cv2.INTER_AREA).astype(int)
if a.guarda: J[a.formato] = {'total': d.total, 'cuadros': {str(g): mini(g).ravel().tolist() for g in G}}; json.dump(J, open(hu, 'w')); print('huella guardada en', hu)
elif a.formato in J:
    j = J[a.formato]
    if j['total'] != d.total: F.append(f"dura {d.total} cuadros y la huella tiene {j['total']}: cambió la voz o el orden de escenas")
    else:
        D = {g: float(np.abs(mini(int(g)).ravel()-np.array(v)).mean()) for g, v in j['cuadros'].items()}; g = max(D, key=D.get)
        if D[g] > 4: F.append(f'el cuadro {g} sale distinto a la huella (diferencia {D[g]:.1f}; tope 4): cambió material, fuentes o medidas')
        else: print(f'huella: igual en {len(D)} cuadros (diferencia máxima {D[g]:.2f})')
print('\n'.join(['FALLA  '+x for x in F]+['aviso  '+x for x in A])); print(f"{d.total} cuadros · {d.total/FPS:.1f} s · {len(d.S)} escenas · {W}×{H} · "+(f'{len(F)} FALLA(s)' if F else 'Todo listo')); sys.exit(bool(F))
