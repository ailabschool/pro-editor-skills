"""alinea.py · tiempos reales de cada palabra a partir de la voz grabada.
   PROYECTO=mi_video python3 alinea.py [--t0 0.3]
Lee voz/voz.mp3 y guion.py, escribe voz/palabras.json y el montaje se vuelve a cortar solo.
Transcribe con faster-whisper (pip install faster-whisper). Si ya tienes la transcripción, deja voz/asr.json = [["palabra", inicio, fin], …] y no lo necesita.
--t0: segundo del video donde empieza la voz; usa el mismo en sonido.json."""
import sys, os, json, re, difflib, unicodedata, subprocess, numpy as np
import voz
B = voz.B; t0v = float(sys.argv[sys.argv.index('--t0')+1]) if '--t0' in sys.argv else .3

def oye(a0=0., a1=None):
    global MODELO
    from faster_whisper import WhisperModel
    try: MODELO
    except NameError: MODELO = WhisperModel(os.environ.get('WHISPER', 'small'), device='cpu', compute_type='int8')
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(a0)]+(['-to', str(a1)] if a1 else [])+['-i', f'{B}/voz/voz.mp3', '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32)
    return [[w.word.strip(), w.start+a0, w.end+a0] for s in MODELO.transcribe(x, language='es', word_timestamps=True, condition_on_previous_text=False)[0] for w in s.words]

NUM = dict(zip('0 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20 30 40 50 100 1000'.split(), 'cero uno dos tres cuatro cinco seis siete ocho nueve diez once doce trece catorce quince dieciseis diecisiete dieciocho diecinueve veinte treinta cuarenta cincuenta cien mil'.split()))
def n(x): x = unicodedata.normalize('NFD', x.lower()); x = re.sub(r'[^a-z0-9%.]', '', ''.join(c for c in x if unicodedata.category(c) != 'Mn')).strip('.'); return NUM.get(x, x)

def junta(W):
    o = []                                                            # «16» + «.6» → «16.6»
    for w in W:
        if o and w[0].startswith('.') and o[-1][0][-1:].isdigit(): o[-1] = [o[-1][0]+w[0], o[-1][1], w[2]]
        else: o.append(list(w))
    return o

G = [(i, w) for i, (W, _, _) in enumerate(voz.lineas()) for w, _ in W]
def empareja(W):
    """una palabra del guion puede ser varias dichas (DICHO: «2012» = «dos mil doce»)"""
    A, due = [], []
    for k, (_, w) in enumerate(G):
        d = voz.DICHO.get(w, voz.DICHO.get(w.strip('.,:;¿?¡!'))); v = w if n(w) in {n(x[0]) for x in W} or not d else d
        for z in v.split(): A.append(n(z)); due.append(k)
    M = {}
    for a, b, k in difflib.SequenceMatcher(None, A, [n(w[0]) for w in W], autojunk=False).get_matching_blocks():
        for j in range(k): x = W[b+j]; u = M.get(due[a+j]); M[due[a+j]] = [u[0], x[2]] if u else [x[1], x[2]]
    return M

p = f'{B}/voz/asr.json'
if os.path.exists(p): W = junta(json.load(open(p)))
else: W = junta(oye()); json.dump(W, open(p, 'w'), ensure_ascii=False)
M = empareja(W); falta = [k for k in range(len(G)) if k not in M]; print(f'{len(M)} de {len(G)} palabras emparejadas'+(f' · interpoladas: {[G[k][1] for k in falta]}' if falta else ''))
if len(M) < .85*len(G): sys.exit('muy pocas: ¿la voz dice otro texto? Revisa voz/asr.json, o bórralo para volver a transcribir')
o = []
for k, (l, w) in enumerate(G):
    if k in M: a, b = M[k]
    else:
        i = max((x for x in M if x < k), default=None); j = min((x for x in M if x > k), default=None); ta = M[i][1] if i is not None else 0.; tb = M[j][0] if j is not None else ta+.3*(len(G)-k); i = -1 if i is None else i; j = len(G) if j is None else j; u = (tb-ta)/max(1, j-i-1); a, b = ta+u*(k-i-1), ta+u*(k-i)
    o.append({'l': l, 'w': w, 't0': round(a+t0v, 3), 't1': round(max(b, a+.06)+t0v, 3)})
for a, b in zip(o, o[1:]): b['t0'] = max(b['t0'], a['t0']+.03); a['t1'] = min(a['t1'], max(b['t0'], a['t0']+.05))
json.dump(o, open(f'{B}/voz/palabras.json', 'w'), ensure_ascii=False, indent=0); print('voz/palabras.json ·', o[-1]['t1'], 's')
