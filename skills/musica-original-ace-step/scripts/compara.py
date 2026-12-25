"""¿Tu pista está al nivel de tus referencias? Compara reparto por bandas, vaivén, ataques, caídas y paros.

  python3 compara.py mi_pista.mp3 ref1.mp3 ref2.mp3 ref3.mp3 [--grafica compara.jpg]

Las referencias son audio que tú ya tienes y solo se miden: nada de ellas entra en tu pista. Lo ideal son 3 o más del mismo estilo."""
import argparse, numpy as np
from medidas import BANDAS, mide
p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('mia'); p.add_argument('refs', nargs='+'); p.add_argument('--grafica'); p.add_argument('--bpm', type=float); a = p.parse_args(); m = mide(a.mia, a.bpm); R = [mide(r) for r in a.refs]
CONSEJO = {'sub': ('sube «deep sub bass 808» en el caption o suma un sub propio en la caída', 'recorta debajo de 35 Hz'), 'bajo': ('pide «punchy kick»', 'baja 2 dB cerca de 90 Hz'), 'grave': ('', 'recorta 2 a 3 dB cerca de 200 Hz: suena a caja'), 'cuerpo': ('', 'recorta 2 dB cerca de 400 Hz'), 'medio': ('faltan instrumentos: piano, cuerdas o metales', 'choca con la voz: baja 500–2000 Hz mientras se habla'), 'presencia': ('pide «cracking snare»', 'tapa las consonantes de la voz'), 'brillo': ('suena opaca: realce suave desde 7 kHz o platillos', 'baja 2 dB desde 8 kHz')}
print(f"{'':12s}{'la tuya':>9s}{'refs':>9s}{'rango':>16s}"); mal = 0
def fila(n, v, r, u, tol, bajo='', alto=''):
    global mal; lo, hi = min(r)-tol, max(r)+tol; s = '' if lo <= v <= hi else ('  ← falta. '+bajo if v < lo else '  ← sobra. '+alto); mal += bool(s); print(f'{n:12s}{v:8.1f}{u:1s}{np.median(r):8.1f}{u:1s}{min(r):8.1f} a {max(r):.1f}{s}')
for n, *_ in BANDAS: fila(n, m['bandas'][n], [x['bandas'][n] for x in R], ' ', 1.5, *CONSEJO[n])
fila('vaivén dB', m['vaiven'], [x['vaiven'] for x in R], ' ', 1.5, 'plana: pide «sparse intro then a hard drop, sudden stops»', 'comprime un poco'); fila('ataques/s', m['ataques'], [x['ataques'] for x in R], ' ', .5, 'poca batería', 'muy cargada para ir debajo de una voz')
fila('caídas/min', len(m['caidas'])/m['dur']*60, [len(x['caidas'])/x['dur']*60 for x in R], ' ', 1, 'pide «dramatic stops and drops»', ''); fila('paros/min', len(m['paros'])/m['dur']*60, [len(x['paros'])/x['dur']*60 for x in R], ' ', 1, 'hazlos tú en la mezcla, antes de la frase clave', '')
print('En rango: está al nivel de tus referencias.' if not mal else f'{mal} medida(s) fuera de rango.')
if a.grafica:
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; x = range(len(BANDAS)); Q = np.array([[r['bandas'][n] for n, *_ in BANDAS] for r in R]); f, z = plt.subplots(figsize=(10, 4)); z.fill_between(x, Q.min(0), Q.max(0), color='#bbb', alpha=.6, label=f'rango de {len(R)} referencias'); z.plot(x, np.median(Q, 0), '--', color='#555', label='mediana'); z.plot(x, [m['bandas'][n] for n, *_ in BANDAS], '-o', color='#ff7a00', lw=2.5, label='tu pista')
    z.set_xticks(list(x), [f'{n}\n{lo}–{hi} Hz' for n, lo, hi in BANDAS]); z.set_ylabel('dB respecto al total'); z.grid(alpha=.3); z.legend(); plt.tight_layout(); plt.savefig(a.grafica, dpi=90); print(a.grafica)
