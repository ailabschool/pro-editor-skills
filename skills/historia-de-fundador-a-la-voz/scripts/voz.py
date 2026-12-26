"""voz.py · narración y tiempos por palabra.
Las líneas viven en guion.py de tu proyecto:  LINEAS = [("texto / con cortes de subtítulo {y lo que va en bloque}", pausa_en_segundos), ...]
    '/'    donde cambia el subtítulo
    {…}    lo dice la voz, pero en pantalla lo lleva un bloque grande o un documento
    DICHO  = {'2012.': 'dos mil doce'}  cómo se pronuncia lo que se escribe con cifras (para estimar cuánto dura)
Sin voz grabada:  PROYECTO=mi_video python3 voz.py   → voz/palabras.json con tiempos ESTIMADOS y voz/guion.txt para grabar.
Con voz grabada:  sustituye voz/palabras.json por los tiempos reales, misma forma:  [{"l": línea, "w": "palabra", "t0": seg, "t1": seg}, ...]
El montaje se vuelve a cortar solo."""
import json, os, re, importlib.util

B = os.path.abspath(os.environ.get('PROYECTO') or '.')
_e = importlib.util.spec_from_file_location('guion', B+'/guion.py'); _g = importlib.util.module_from_spec(_e); _e.loader.exec_module(_g)
LINEAS, DICHO = _g.LINEAS, getattr(_g, 'DICHO', {})
RITMO = 6.2          # sílabas por segundo (narración ágil; ElevenLabs a velocidad 1.05–1.1)
COMA, DOSP = .16, .26


def silabas(p):
    p = DICHO.get(p, DICHO.get(p.strip('.,:;¿?¡!{}'), p)).lower()
    n = 0
    for w in p.split():
        w = re.sub('[^a-záéíóúüñ]', '', w)
        w = re.sub('qu|gu(?=[eié])', 'k', w)
        g = re.findall('[aeiouáéíóúü]+', w); c = 0
        for x in g:
            c += 1
            c += sum(1 for a, b in zip(x, x[1:]) if (a in 'aeoáéó' and b in 'aeoáéó') or a in 'íú' or b in 'íú')   # hiatos
        n += max(1, c)
    return n


def lineas():
    """[(palabras, grupos, pausa)]; cada palabra = (texto, en_subtitulo); grupos = índices donde empieza cada subtítulo"""
    o = []
    for tx, pa in LINEAS:
        W, G, dentro = [], [0], False
        for t in tx.split():
            if t == '/': G.append(len(W)); continue
            if t.startswith('{'): dentro = True
            W.append((t.strip('{}'), not dentro))
            if t.endswith('}'): dentro = False
        o.append((W, G, pa))
    return o


def estima():
    t = .25; P = []
    for i, (W, G, pa) in enumerate(lineas()):
        for w, _ in W:
            d = silabas(w)/RITMO; P.append({'l': i, 'w': w, 't0': round(t, 3), 't1': round(t+d, 3)}); t += d+.012
            if w.endswith(','): t += COMA
            if w.endswith(':'): t += DOSP
        t += pa
    return P


if __name__ == '__main__':
    os.makedirs(f'{B}/voz', exist_ok=True); P = estima()
    json.dump(P, open(f'{B}/voz/palabras.json', 'w'), ensure_ascii=False, indent=0)
    open(f'{B}/voz/guion.txt', 'w').write('\n'.join(re.sub(r'[{}]| /', '', t) for t, _ in LINEAS)+'\n')
    print(len(P), 'palabras ·', round(P[-1]['t1'], 2), 's de voz estimada ·', sum(silabas(p['w']) for p in P), 'sílabas')
    for i, (tx, pa) in enumerate(LINEAS):
        q = [p for p in P if p['l'] == i]; print(f"{i:2d} {q[0]['t0']:6.2f}–{q[-1]['t1']:6.2f}  {re.sub(r'[{}]', '', tx)}")
