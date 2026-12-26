#!/usr/bin/env python3
"""Comprueba que la skill da lo mismo en esta máquina. Termina en «Todo listo» o sale con error.

  python3 verificar.py             nivel a, sin 3D (1 a 3 minutos)
  python3 verificar.py --3d        además rinde una toma a 320x180 con 8 muestras y revisa sus métricas
  python3 verificar.py --crear     guarda la huella en ejemplo/esperado.json (solo al cambiar el motor a propósito)"""
import argparse, hashlib, json, os, shutil, subprocess, sys, tempfile, time
AQUI = os.path.dirname(os.path.abspath(__file__)); EJ = os.path.join(AQUI, 'ejemplo'); REF = os.path.join(AQUI, '..', 'references'); ESP = os.path.join(EJ, 'esperado.json')
sys.dont_write_bytecode = True; sys.path[:0] = [AQUI, REF]
A = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); A.add_argument('--3d', dest='d3', action='store_true'); A.add_argument('--crear', action='store_true'); A = A.parse_args()
FALLAS = []
def di(ok, que, arreglo=''):
    print(('bien   ' if ok else 'FALLA  ') + que + ('' if ok or not arreglo else '\n         -> ' + arreglo), flush=True)
    if not ok: FALLAS.append(que)
    return ok
def fin():
    if FALLAS: print(f'\n{len(FALLAS)} FALLA(S): no sigas hasta corregirlas.'); sys.exit(1)
    print('\nTodo listo'); sys.exit(0)
sha = lambda b: hashlib.sha256(b).hexdigest()[:16]
def corre(*a, cwd): return subprocess.run([sys.executable, '-B', *a], cwd=cwd, capture_output=True, text=True, encoding='utf-8', env=dict(os.environ, PYTHONIOENCODING='utf-8'))

# ---------------------------------------------------------------- requisitos
for mod, pip in (('numpy', 'numpy'), ('cv2', 'opencv-python'), ('PIL', 'pillow'), ('OpenEXR', 'OpenEXR')):
    try: __import__(mod)
    except Exception as e: di(False, f'{mod}: {e}', f'pip install {pip}')
di(bool(shutil.which('ffmpeg')), 'ffmpeg en el PATH', 'instala ffmpeg (apt install ffmpeg, brew install ffmpeg o winget install ffmpeg)')
for f in ('spleen.bdf', 'Arimo700.ttf', 'licencias/Spleen-LICENSE.txt', 'licencias/Arimo-OFL.txt'): os.path.exists(os.path.join(AQUI, f)) or di(False, 'falta ' + f, 'copia la carpeta scripts completa')
if FALLAS: fin()
import numpy as np, tubo, pelicula

# ---------------------------------------------------------------- pantallas
def matriz(c, k):
    if k[0] == 'examen': return tubo.examen(paso=k[1], tec=k[2], sel=k[3], cur=k[4], nA=c.nA, nB=c.nB, T=c.T)
    return tubo.ficha(lado=k[1], k=k[2], paso=k[3], T=c.T) if k[0] == 'ficha' else tubo.esquema(k[1], T=c.T)
nuevo = {}; esp = json.load(open(ESP, encoding='utf-8')) if os.path.exists(ESP) and not A.crear else None
if esp is None and not A.crear: di(False, 'falta ejemplo/esperado.json', 'vuelve a copiar la skill completa')
for nom in ('dilema', 'dilema_prueba'):
    ruta = os.path.join(EJ, nom + '.json'); c = pelicula.Cine(ruta)
    di(not c.avisos, f'{nom}: textos y tiempos sin avisos', '; '.join(c.avisos))
    K = sorted({tuple(q[:5]) for i, b in enumerate(c.B) for f in range(0, b['cuadros'], 2) if (q := c.estado(i, f)[0])}, key=str)
    H, cubre = {}, {k[0] for k in K}
    for k in K:
        t = matriz(c, k); H[str(k)] = sha(np.round(t.a * 100 + .001).astype(np.uint8).tobytes())
    m = matriz(c, ('examen', 7, None, None, True)); L = [round(float(v), 5) for v in m.luz().mean((0, 1))]
    di(cubre == {'examen', 'ficha', 'esquema'}, f'{nom}: {len(K)} pantallas distintas generadas')
    # tiempo: cada cambio, contado desde el inicio de la película, en cuadro par
    g, malos, cambios = 0, [], 0
    for i, b in enumerate(c.B):
        p = None
        for f in range(b['cuadros']):
            q = c.estado(i, f); s = (q[0], q[1].tobytes(), q[2].tobytes(), q[3])
            if s != p: cambios += 1; (g + f) % 2 and malos.append(g + f)
            p = s
        g += b['cuadros']
    di(not malos, f'{nom}: {cambios} cambios, todos en cuadro par', f'impares: {malos[:8]}')
    with tempfile.TemporaryDirectory() as d:
        r = corre(os.path.join(AQUI, 'pelicula.py'), 'revisa', '--dilema', ruta, cwd=d)
        di(r.returncode == 0 and 'total' in r.stdout and 'REVISAR' not in r.stdout, f'{nom}: pelicula.py revisa', (r.stderr or r.stdout)[-400:])
        r = corre(os.path.join(AQUI, 'pelicula.py'), 'eventos', '--dilema', ruta, cwd=d); e = os.path.join(d, 'out', 'eventos.json')
        if not di(r.returncode == 0 and os.path.exists(e), f'{nom}: pelicula.py eventos', r.stderr[-400:]): continue
        E = json.load(open(e, encoding='utf-8')); par = lambda t: abs(t * 24 / 2 - round(t * 24 / 2)) < .01
        di(all(par(x['t']) for x in E['eventos']), f"{nom}: {len(E['eventos'])} eventos de sonido, todos en cuadro par")
        nr = [sum(x['tipo'] == 'rele' and x['lado'] == l for x in E['eventos']) for l in 'AB']
        di(all(0 < a <= n for a, n in zip(nr, (c.nA, c.nB))), f'{nom}: relevadores que suenan A {nr[0]} (de {c.nA} focos) y B {nr[1]} (de {c.nB})')
        W = []
        for j in '12':
            r = corre(os.path.join(AQUI, 'sonido.py'), e, '-o', os.path.join(d, j + '.wav'), cwd=d)
            if r.returncode: di(False, f'{nom}: sonido.py', r.stderr[-400:]); break
            W.append(sha(open(os.path.join(d, j + '.wav'), 'rb').read()))
        if len(W) == 2: di(W[0] == W[1], f'{nom}: sonido.py da el mismo archivo dos veces ({r.stdout.splitlines()[0]})')
    nuevo[nom] = dict(pantallas=H, luz_media=L, dur=E['dur'], eventos=sha(json.dumps(E, sort_keys=True).encode()))
    if esp:
        x = esp[nom]; dif = [k for k in set(H) | set(x['pantallas']) if H.get(k) != x['pantallas'].get(k)]
        di(not dif, f'{nom}: pantallas iguales a esperado.json', f'cambian {len(dif)}: {sorted(dif)[:3]}. Si cambiaste textos o tubo.py a propósito, corre --crear; si no, vuelve a copiar la skill')
        di(np.allclose(L, x['luz_media'], rtol=.02, atol=2e-4), f'{nom}: color del tubo igual al esperado', f"{L} contra {x['luz_media']}: revisa la versión de opencv-python")
        di(nuevo[nom]['eventos'] == x['eventos'], f'{nom}: eventos iguales a esperado.json', 'cambió el montaje o pelicula.py')
if A.crear and not FALLAS: json.dump(nuevo, open(ESP, 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print('escrito ejemplo/esperado.json')

# ---------------------------------------------------------------- 3D
RANGOS = dict(negro_pct=(40, 95), mediana=(3, 60), p99=(110, 235), a_luces=(1, 30))      # anchos a propósito: 8 muestras a 320x180
if A.d3 and not FALLAS:
    try: import bpy
    except Exception as e: di(False, f'bpy: {e}', 'pip install bpy (la 5.3.1 pide Python 3.13)'); fin()
    import cv2, medir; t = time.time()
    with tempfile.TemporaryDirectory() as d:
        r = corre(os.path.join(AQUI, 'tomas.py'), '320', '180', '8', 't2', cwd=d); im = cv2.imread(os.path.join(d, 'out', 't2.png'))
        if di(r.returncode == 0 and im is not None, 'toma t2 a 320x180, 8 muestras (%.0f s)' % (time.time() - t), (r.stderr or r.stdout)[-600:]):
            m = medir.cuadro(im); v = dict(negro_pct=m['negro_pct'], mediana=m['mediana'], p99=m['p99'], a_luces=m['luces']['a'])
            for k, (a, b) in RANGOS.items(): di(a <= v[k] <= b, f'{k} {v[k]} dentro de {a} a {b}', 'revisa luces, acabado.py y la versión de bpy')
fin()
