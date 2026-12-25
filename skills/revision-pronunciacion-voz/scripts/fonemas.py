"""Qué suena de verdad: transcribe un tramo de voz a fonemas (allosaurus), no a palabras, y señala sonidos que se repiten.

  python3 fonemas.py voz.mp3 --de 19.4 --dur 1.7            # un tramo, con el segundo de cada fonema
  python3 fonemas.py voz.mp3 --palabras palabras.json --busca "OpenAI" "Ei Ai"     # cada vez que se dice

Un transcriptor normal (Whisper) escribe «OpenAI» aunque suene «OpenAIAI»: corrige con el contexto. Por eso aquí se miran fonemas.
Necesita: pip install allosaurus torch · ffmpeg. La primera vez baja su modelo."""
import argparse, collections, json, os, pickle, re, subprocess, sys, tempfile, types, unicodedata
VOC = 'aeiouəɛɔɪʊæɑʌɒɐ'; SUAVES = 'jʝwʎɥ'
def reconocedor():
    import torch
    class Seguro(pickle.Unpickler):              # el modelo viene en pickle: solo se aceptan tensores y diccionarios, nada de código ajeno
        OK = {('collections', 'OrderedDict'), ('torch._utils', '_rebuild_tensor_v2'), ('torch._utils', '_rebuild_tensor'), ('torch._utils', '_rebuild_parameter'), ('torch', 'FloatStorage'), ('torch', 'LongStorage'), ('torch', 'IntStorage'), ('torch', 'HalfStorage'), ('torch', 'DoubleStorage'), ('torch', 'device')}
        def find_class(s, m, n):
            if (m, n) in s.OK: return super().find_class(m, n)
            raise pickle.UnpicklingError(f'bloqueado {m}.{n}')
    pm = types.ModuleType('pm'); pm.Unpickler = Seguro; pm.load = lambda f, **k: Seguro(f, **k).load(); pm.UnpicklingError = pickle.UnpicklingError; o = torch.load
    torch.load = lambda p, map_location=None, **k: o(p, map_location=map_location, weights_only=False, pickle_module=pm); torch.set_num_threads(1)
    from allosaurus.app import read_recognizer
    return read_recognizer()
def recorta(voz, a, d):
    f = tempfile.NamedTemporaryFile(suffix='.wav', delete=False).name; subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(max(0, a)), '-t', str(d), '-i', voz, '-ac', '1', '-ar', '16000', f], check=True); return f
def base(f): return unicodedata.normalize('NFD', f)[0]
def vueltas(F):
    """Cuántas «a» se oyen seguidas, separadas solo por «i/e/y», sin una consonante firme en medio: «ei ai» = 1, «ei ai ai» = 2."""
    m = n = 0; abierta = False
    for f in F:
        b = base(f)
        if b in 'aæɑɐ': n += not abierta; abierta = True
        elif b in VOC+SUAVES: abierta = False
        else: n = 0; abierta = False
        m = max(m, n)
    return m
def mira(m, voz, a, d, lang='ipa'):
    f = recorta(voz, a, d); L = [x.split() for x in m.recognize(f, lang, timestamp=True, emit=1.1).strip().split('\n') if x.strip()]; os.remove(f)
    F = [x[2] for x in L]; v = vueltas(F); print(f'{a:7.2f} s  {" ".join(F)}'); print('           '+' '.join(f'{a+float(x[0]):.2f}:{x[2]}' for x in L))
    print(f'           «a» seguidas: {v}'+('  ← REVISA: puede sonar repetido (una «a» suelta justo antes, como en «sigue a Ei Ai», cuenta una más)' if v > 1 else '')); return v
if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('voz'); p.add_argument('--de', type=float); p.add_argument('--dur', type=float, default=1.6); p.add_argument('--palabras'); p.add_argument('--busca', nargs='+', default=[]); p.add_argument('--idioma', default='ipa', help='ipa (todos los sonidos), spa o eng'); a = p.parse_args(); T = []
    if a.de is not None: T.append((a.de, a.dur))
    if a.palabras:
        n = lambda s: ''.join(c for c in unicodedata.normalize('NFD', s.lower()) if c.isalnum()); W = json.load(open(a.palabras, encoding='utf-8'))
        for b in a.busca:
            q = [n(x) for x in b.split()]
            for k in range(len(W)-len(q)+1):
                if [n(x['w']) for x in W[k:k+len(q)]] == q: T.append((max(0, W[k]['s']-.25), W[k+len(q)-1]['e']-W[k]['s']+.5))
    if not T: raise SystemExit('Dime qué tramo: --de 19.4 --dur 1.7, o --palabras palabras.json --busca "OpenAI"')
    m = reconocedor(); sys.exit(1 if max(mira(m, a.voz, x, d, a.idioma) for x, d in T) > 1 else 0)
