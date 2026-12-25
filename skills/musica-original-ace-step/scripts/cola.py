"""Fila de música original con ACE-Step 1.5 (acestep.cpp) en CPU: una pista a la vez, prioridad baja, sigue donde se quedó.

  python3 cola.py pedidos/ pistas/ --ace ~/acestep.cpp              # hace todos los pedidos/*.json → pistas/<nombre>.mp3
  python3 cola.py pedidos/ pistas/ --ace ~/acestep.cpp --espera     # se queda vigilando la carpeta
  python3 cola.py pedidos/ pistas/ --ace ~/acestep.cpp --solo plan  # solo la partitura (la síntesis se hace en otra máquina)
  python3 cola.py pedidos/ pistas/ --revisa                         # valida los pedidos sin generar nada

Dos pasos por pista: ace-lm escribe el plan (partitura en códigos, a0.json) y ace-synth lo convierte en audio. Si uno muere por falta de
memoria (código 137), el siguiente intento reusa el plan y decodifica por tramos más chicos (--vae-chunk 256 → 128)."""
import argparse, glob, json, os, shutil, subprocess, sys, time
BASE = {"lm_model": "acestep-5Hz-lm-1.7B-Q8_0.gguf", "synth_model": "acestep-v15-turbo-Q8_0.gguf", "lyrics": "[Instrumental]", "timesignature": "4", "vocal_language": "en", "inference_steps": 8, "guidance_scale": 1.0, "shift": 3.0}
TRAMOS = [(1024, 64), (256, 48), (128, 32)]      # cuadros latentes por tramo y traslape: 1024 es lo normal; menos = menos memoria y más lento
def libre():
    """GB disponibles (Linux). En otros sistemas no estorba."""
    try: return int(next(l for l in open('/proc/meminfo') if l.startswith('MemAvailable')).split()[1])/1e6
    except Exception: return 99.
def revisa(p):
    m, q = [], {}
    try: q = json.load(open(p, encoding='utf-8'))
    except Exception as e: return q, [f'JSON mal escrito: {e}']
    c = q.get('caption', '')
    if len(c.split()) < 12: m.append('caption muy corto: di género, batería, bajo, dos instrumentos, carácter y mezcla')
    if 'no vocals' not in c.lower() and q.get('lyrics', '[Instrumental]').startswith('['): m.append('agrega «no vocals» al caption si va debajo de una voz')
    if not 60 <= q.get('bpm', 0) <= 180: m.append('falta bpm (60 a 180)')
    if not 10 <= q.get('duration', 0) <= 240: m.append('falta duration en segundos (10 a 240)')
    if not q.get('keyscale'): m.append('falta keyscale, por ejemplo "C minor"')
    if 'seed' not in q: m.append('falta seed: sin ella no podrás repetir la pista')
    return q, m
def corre(cmd, w, log):
    with open(os.path.join(w, log), 'w') as f: return subprocess.run((['nice', '-n', '10'] if shutil.which('nice') else [])+cmd, cwd=w, stdout=f, stderr=subprocess.STDOUT).returncode
def espera_memoria(gb):
    t = time.time()
    while libre() < gb:
        if time.time()-t > 60: print(f'  esperando {gb} GB libres (hay {libre():.1f})', flush=True); t = time.time()
        time.sleep(5)
def pista(p, sal, a):
    n = os.path.splitext(os.path.basename(p))[0]; w = os.path.abspath(os.path.join(sal, '_trabajo', n)); os.makedirs(w, exist_ok=True); X = lambda b: os.path.join(a.ace, 'build', b); MD = os.path.join(a.ace, 'models'); q, _ = revisa(p); q.pop('prioridad', None); t = time.time()
    if not os.path.exists(w+'/a0.json'):
        json.dump({**BASE, **q}, open(w+'/a.json', 'w')); espera_memoria(a.memoria); r = corre([X('ace-lm'), '--models', MD, '--request', 'a.json', '--max-seq', '1536'], w, 'plan.log'); print(f'{n}: plan {"listo" if not r else f"FALLÓ (código {r}; mira {w}/plan.log)"} · {time.time()-t:.0f} s', flush=True)
        if r or a.solo == 'plan': return not r
    if a.solo == 'plan': return True
    for ch, ov in [x for x in TRAMOS if x[0] <= a.tramo]:
        for f in glob.glob(w+'/*.mp3'): os.remove(f)
        espera_memoria(a.memoria); t = time.time(); r = corre([X('ace-synth'), '--models', MD, '--request', 'a0.json', '--vae-chunk', str(ch), '--vae-overlap', str(ov)], w, 'sintesis.log'); m = glob.glob(w+'/*.mp3')
        if not r and m: shutil.copy(m[0], os.path.join(sal, n+'.mp3')); print(f'{n}: pista lista · {time.time()-t:.0f} s · tramos de {ch}', flush=True); return True
        print(f'{n}: la síntesis murió (código {r}) con tramos de {ch}'+(' — falta de memoria' if r in (137, -9) else f'; mira {w}/sintesis.log'), flush=True)
    return False
if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('pedidos'); p.add_argument('pistas'); p.add_argument('--ace', default=os.environ.get('ACESTEP', os.path.expanduser('~/acestep.cpp'))); p.add_argument('--espera', action='store_true'); p.add_argument('--solo', choices=['plan']); p.add_argument('--revisa', action='store_true')
    p.add_argument('--tramo', type=int, default=1024, help='primer tamaño de tramo al decodificar: 1024, 256 o 128'); p.add_argument('--memoria', type=float, default=2.75, help='GB libres que pide antes de cada paso'); a = p.parse_args(); a.ace = os.path.abspath(os.path.expanduser(a.ace)); mal = {}
    if a.revisa:
        L = sorted(glob.glob(a.pedidos+'/*.json')); T = {x: revisa(x)[1] for x in L}; [print(('FALLA  ' if m else 'bien   ')+os.path.basename(x)+(': '+'; '.join(m) if m else '')) for x, m in T.items()]; sys.exit(any(T.values()) or not L)
    if not os.path.exists(a.ace+'/build/ace-lm'): raise SystemExit(f'No encuentro {a.ace}/build/ace-lm. Corre instala.sh o pasa --ace con tu carpeta de acestep.cpp.')
    os.makedirs(a.pistas, exist_ok=True); lista = lambda x: os.path.join(a.pistas, '_trabajo' if a.solo else '', os.path.splitext(os.path.basename(x))[0]+('/a0.json' if a.solo else '.mp3'))
    while True:
        L = [x for x in glob.glob(a.pedidos+'/*.json') if not os.path.exists(lista(x)) and mal.get(x, 0) < 3]
        if not L:
            if not a.espera: break
            time.sleep(5); continue
        x = min(L, key=lambda x: (revisa(x)[0].get('prioridad', 5), os.path.getmtime(x)))
        if revisa(x)[1] and not revisa(x)[0]: mal[x] = 9; print(x, revisa(x)[1]); continue
        if not pista(x, a.pistas, a): mal[x] = mal.get(x, 0)+1; time.sleep(8)
    sys.exit(bool(mal and any(v >= 3 for v in mal.values())))
