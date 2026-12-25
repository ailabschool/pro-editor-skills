"""Render en paralelo por tramos, reanudable: si se corta, repite el mismo comando y sigue donde se quedó.

  python3 granja.py mi_video.py                                    # renderiza lo que falte (tramos de 36 cuadros)
  python3 granja.py mi_video.py --wav mezcla.wav --sale final.mp4  # y al terminar une todo con su audio
  python3 granja.py mi_video.py --borra 12.0 15.5                  # rehace solo del segundo 12 al 15.5
  python3 granja.py mi_video.py hoja hoja.jpg --cada 12            # hoja de cuadros en paralelo
  python3 granja.py edl.json --wav mezcla.wav --sale final.mp4     # también con un EDL de Pro Editor (kit/proedit.py)
Opciones: --n 4 (procesos) · --seg 120 (se detiene solo tras ese tiempo y sale con código 3) · --tramo 36 · --nuevo · --revisa

mi_video.py debe tener arma(), que devuelve un objeto con .total (cuadros), .cuadro(g) → imagen BGR uint8 y, si no son 24, .fps.
Regla única: el cuadro g debe depender solo de g (nada de contadores que se acumulan ni azar sin semilla); --revisa lo comprueba."""
import argparse, glob, importlib.util, json, multiprocessing as mp, os, queue, shutil, subprocess, sys, time
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
def abre(p):
    if p.lower().endswith('.json'): import edl_modulo; return edl_modulo.arma(p)
    p = os.path.abspath(p); sys.path.insert(0, os.path.dirname(p)); s = importlib.util.spec_from_file_location(os.path.splitext(os.path.basename(p))[0], p); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m.arma()
def rinde(d, sale, a, b, crf, preset):
    f = d.cuadro(a); h, w = f.shape[:2]; p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{w}x{h}', '-r', str(getattr(d, 'fps', 24)), '-i', '-', '-c:v', 'libx264', '-preset', preset, '-crf', str(crf), '-pix_fmt', 'yuv420p', sale], stdin=subprocess.PIPE)
    for g in range(a, b): p.stdin.write((f if g == a else d.cuadro(g)).tobytes())
    p.stdin.close()
    if p.wait(): raise RuntimeError('ffmpeg falló')
def obrero(n, ruta, q, lim, D, TR, crf, T0):
    d = abre(ruta)
    while time.time() < lim:
        try: k = q.get(timeout=.2)
        except queue.Empty: return
        t, fin, t0 = f'{D}/{k:04d}.tmp.mp4', f'{D}/{k:04d}.mp4', time.time()
        try: rinde(d, t, k*TR, min(d.total, (k+1)*TR), crf, 'veryfast'); os.replace(t, fin)      # aparece completo o no aparece
        except Exception as e: print(f'ERROR en el tramo {k}: {repr(e)[:300]}', flush=True); return
        with open(D+'/bitacora.jsonl', 'a') as f: f.write(json.dumps(dict(k=k, obrero=n, de=round(t0, 2), a=round(time.time(), 2), tanda=round(T0)))+'\n')
def mini(x):
    ruta, G, w, R = x; import cv2; d = abre(ruta); F = getattr(d, 'fps', 24)
    for g in G:
        f = d.cuadro(g); f = cv2.resize(f, (w, w*f.shape[0]//f.shape[1]), interpolation=cv2.INTER_AREA)
        for gr, col in ((3, (0, 0, 0)), (1, (0, 255, 255))): cv2.putText(f, f'{g/F:.1f}', (3, 13), 0, .4, col, gr)
        cv2.imwrite(f'{R}/{g:06d}.png', f)
def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('video'); p.add_argument('modo', nargs='?', choices=['hoja']); p.add_argument('hoja', nargs='?'); p.add_argument('--n', type=int, default=max(1, (os.cpu_count() or 2)//2)); p.add_argument('--seg', type=float, default=1e9); p.add_argument('--tramo', type=int, default=36); p.add_argument('--nuevo', action='store_true'); p.add_argument('--revisa', action='store_true')
    p.add_argument('--borra', nargs=2, type=float, metavar=('DE', 'A')); p.add_argument('--wav'); p.add_argument('--sale'); p.add_argument('--crf', type=int, default=19); p.add_argument('--crf-tramo', type=int, default=13); p.add_argument('--preset', default='fast'); p.add_argument('--trabajo'); p.add_argument('--cada', type=int, default=12); p.add_argument('--cols', type=int, default=10); p.add_argument('--ancho', type=int, default=180); a = p.parse_args(); T0 = time.time(); TR = a.tramo
    d = abre(a.video); F = getattr(d, 'fps', 24); nom = os.path.splitext(os.path.basename(a.video))[0]
    if a.revisa:
        import numpy as np; G = sorted({0, d.total//3, d.total//2, d.total-1}); A = {g: d.cuadro(g).copy() for g in G}; e = abre(a.video); mal = [g for g in reversed(G) if np.abs(e.cuadro(g).astype(int)-A[g]).max() > 0]; print(f'FALLA: los cuadros {sorted(mal)} salen distintos según el orden en que se piden; se notaría en las uniones' if mal else 'Todo listo: cada cuadro depende solo de su número'); sys.exit(bool(mal))
    if a.modo == 'hoja':
        import cv2, numpy as np, tempfile; G = list(range(0, d.total, a.cada)); R = tempfile.mkdtemp(); n = min(a.n, len(G)); Z = [G[len(G)*i//n:len(G)*(i+1)//n] for i in range(n)]
        with mp.Pool(n) as P: P.map(mini, [(a.video, z, a.ancho, R) for z in Z])
        I = [cv2.imread(f'{R}/{g:06d}.png') for g in G]; I += [np.zeros_like(I[0])]*(-len(I) % a.cols); cv2.imwrite(a.hoja or nom+'_hoja.jpg', np.vstack([np.hstack(I[k:k+a.cols]) for k in range(0, len(I), a.cols)]), [1, 87]); shutil.rmtree(R); print(len(G), 'cuadros ·', a.hoja or nom+'_hoja.jpg'); return
    D = os.path.abspath(a.trabajo or f'tramos/{nom}'); os.makedirs(D, exist_ok=True); K = (d.total+TR-1)//TR; fmt = D+'/formato.json'; firma = dict(total=d.total, tramo=TR); mio = lambda k: f'{D}/{k:04d}.mp4'
    if os.path.exists(fmt) and json.load(open(fmt)) != firma and not a.nuevo: raise SystemExit(f'Los tramos de {D} son de otra versión ({json.load(open(fmt))} contra {firma}). Usa --nuevo para empezar de cero.')
    for x in glob.glob(D+'/*.tmp.mp4')+(glob.glob(D+'/*.mp4')+glob.glob(D+'/bitacora.jsonl') if a.nuevo else []):
        if os.path.exists(x): os.remove(x)
    json.dump(firma, open(fmt, 'w'))
    if a.borra: [os.remove(mio(k)) for k in range(int(a.borra[0]*F)//TR, min(K-1, int(a.borra[1]*F)//TR)+1) if os.path.exists(mio(k))]
    P = [k for k in range(K) if not os.path.exists(mio(k))]
    if P:
        q = mp.Queue(); [q.put(k) for k in P]; W = [mp.Process(target=obrero, args=(n, a.video, q, T0+a.seg, D, TR, a.crf_tramo, T0)) for n in range(min(a.n, len(P)))]; [w.start() for w in W]
        while any(w.is_alive() for w in W): time.sleep(.2)
        q.cancel_join_thread()
    falta = [k for k in range(K) if not os.path.exists(mio(k))]; print(f'{K-len(falta)}/{K} tramos · {d.total} cuadros · {time.time()-T0:.0f} s', flush=True)
    if falta: print('Repite el mismo comando para seguir.'); sys.exit(3)
    if a.sale or a.wav:
        s = a.sale or nom+'.mp4'; L = D+'/lista.txt'; open(L, 'w').write(''.join(f"file '{k:04d}.mp4'\n" for k in range(K))); os.makedirs(os.path.dirname(os.path.abspath(s)), exist_ok=True)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', L]+(['-i', a.wav] if a.wav else [])+['-map', '0:v']+(['-map', '1:a', '-c:a', 'aac', '-b:a', '256k', '-ar', '48000'] if a.wav else [])+['-c:v', 'libx264', '-preset', a.preset, '-crf', str(a.crf), '-maxrate', '14M', '-bufsize', '28M', '-r', str(F), '-pix_fmt', 'yuv420p', '-movflags', '+faststart', s], check=True)
        n = int(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-count_packets', '-show_entries', 'stream=nb_read_packets', '-of', 'csv=p=0', s], capture_output=True, text=True).stdout.strip().strip(',') or 0)
        print(f'{s} · {os.path.getsize(s)/1e6:.1f} MB · {n} cuadros'+('' if n == d.total else f'  ← FALLA: debían ser {d.total}')); sys.exit(n != d.total)
if __name__ == '__main__': main()
