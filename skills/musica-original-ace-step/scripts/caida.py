"""Pone la caída de la pista justo en la palabra clave.

  python3 caida.py pista.mp3 cama.wav --palabra 4.71 --dur 74                                # segundo del video en que se dice
  python3 caida.py pista.mp3 cama.wav --palabras palabras.json --dice "hacer" --dur 74
Opciones: --caida 27.70 (si ya la mediste a mano) · --bpm 96 · --paro 0.15 (silencio justo antes de la palabra)

La pista empieza «caída − palabra» segundos adentro, así su propia tensión queda debajo del gancho. Imprime también en qué segundo del
video cae cada compás, para cortar y repetir por compases completos."""
import argparse, json, subprocess, sys, unicodedata
from medidas import mejor_caida, mide
p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('pista'); p.add_argument('sale'); p.add_argument('--palabra', type=float); p.add_argument('--palabras'); p.add_argument('--dice'); p.add_argument('--dur', type=float, required=True); p.add_argument('--caida', type=float); p.add_argument('--bpm', type=float); p.add_argument('--paro', type=float, default=.15); a = p.parse_args()
n = lambda s: ''.join(c for c in unicodedata.normalize('NFD', s.lower()) if c.isalnum())
if a.palabras:
    W = json.load(open(a.palabras, encoding='utf-8')); q = [n(x) for x in (a.dice or '').split()]; K = [W[k]['s'] for k in range(len(W)-len(q)+1) if q and [n(x['w']) for x in W[k:k+len(q)]] == q]
    if not K: raise SystemExit(f'No encuentro «{a.dice}» en {a.palabras}')
    a.palabra = K[0]
if a.palabra is None: raise SystemExit('Dime la palabra: --palabra SEGUNDO, o --palabras palabras.json --dice "…"')
M = mide(a.pista, a.bpm); c = a.caida if a.caida is not None else mejor_caida(M)
if c is None: raise SystemExit('La pista no tiene una caída clara. Mira mapa.py y pásala con --caida, o genera otra con «hard drop» en el caption.')
ini = c-a.palabra; print(f'caída de la pista {c:.2f} s → palabra en {a.palabra:.2f} s · la pista entra en su segundo {max(0, ini):.2f}'+(f' y el video arranca con {-ini:.2f} s sin música' if ini < 0 else '')); fin = M['dur']-ini
if fin < a.dur: print(f'la pista se acaba en {fin:.1f} s y pediste {a.dur:.1f}: repite desde la caída por compases completos ({M["compas"]:.3f} s cada uno)')
f = f"atrim=start={max(0, ini):.4f},asetpts=PTS-STARTPTS,afade=t=in:d=0.02"+(f',adelay={-ini*1000:.0f}:all=1' if ini < 0 else '')+(f",volume=0:enable='between(t,{a.palabra-a.paro:.3f},{a.palabra-.006:.3f})'" if a.paro else '')+f',apad,atrim=0:{a.dur},afade=t=out:st={max(0, min(a.dur, fin)-1):.3f}:d=1'
# se decodifica entera y se corta después: el salto directo (-ss antes de -i) en un MP3 puede correrse unos 50 ms
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', a.pista, '-af', f, '-ar', '48000', '-c:a', 'pcm_s24le', a.sale], check=True); print('compases en el video:', ' '.join(f'{a.palabra+k*M["compas"]:.2f}' for k in range(int((min(a.dur, fin)-a.palabra)/M['compas'])+1))); print(a.sale)
