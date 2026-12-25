"""Lleva un video a otra computadora: junta lo de la traza, solo lo que allá falta, en partes de 24 MB.

  python3 empaca.py mi_video.traza.json --raiz ~/proyecto --sale envio/            # aquí
  python3 empaca.py --abre envio/ --raiz ~/proyecto_copia                          # allá: revisa cada parte y desempaca
Agrega archivos sueltos con --mas audio.wav otra_carpeta/. Recuerda lo ya enviado en envio/enviado.json; --todo lo manda completo."""
import argparse, glob, hashlib, json, os, sys, tarfile, time
p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('traza', nargs='*'); p.add_argument('--raiz', default='.'); p.add_argument('--sale', default='envio'); p.add_argument('--mas', nargs='*', default=[]); p.add_argument('--parte', type=float, default=24, help='MB por parte'); p.add_argument('--todo', action='store_true'); p.add_argument('--abre'); a = p.parse_args(); R = os.path.abspath(os.path.expanduser(a.raiz)); sha = lambda b: hashlib.sha256(b).hexdigest()
class Partes:
    """Escribe el tar cortado en partes sin guardarlo completo en disco."""
    def __init__(s, base, tope): s.base, s.tope, s.L, s.b = base, int(tope*1e6), [], bytearray()
    def write(s, x):
        s.b += x
        while len(s.b) >= s.tope: s.corta(s.tope)
        return len(x)
    def corta(s, n): d = bytes(s.b[:n]); del s.b[:n]; f = f'{s.base}.{len(s.L):02d}'; open(f, 'wb').write(d); s.L.append(dict(f=os.path.basename(f), sha=sha(d)))
class Lee:
    def __init__(s, L): s.L, s.b = list(L), b''
    def read(s, n):
        while len(s.b) < n and s.L: s.b += open(s.L.pop(0), 'rb').read()
        r, s.b = s.b[:n], s.b[n:]; return r
if a.abre:
    os.makedirs(R, exist_ok=True); I = sorted(glob.glob(a.abre+'/*.indice.json'))
    if not I: raise SystemExit('No hay ningún .indice.json en '+a.abre)
    for i in I:
        J = json.load(open(i, encoding='utf-8')); L = [os.path.join(a.abre, x['f']) for x in J['partes']]; mal = [x['f'] for x, f in zip(J['partes'], L) if not os.path.exists(f) or sha(open(f, 'rb').read()) != x['sha']]
        if mal: raise SystemExit(f'{os.path.basename(i)}: faltan o llegaron incompletas {mal}; vuelve a copiarlas')
        with tarfile.open(fileobj=Lee(L), mode='r|') as t: t.extractall(R, filter='data')
        print(f"{J['archivos']} archivos en {R} · {os.path.basename(i)}")
    sys.exit()
L = set()
for t in a.traza: L |= set(json.load(open(t, encoding='utf-8'))['archivos'])
for m in a.mas: m = os.path.abspath(m); L |= {os.path.relpath(x, R) for x in ([m] if os.path.isfile(m) else [y for y in glob.glob(m+'/**', recursive=True) if os.path.isfile(y)])}
if [x for x in L if x.startswith('..')]: raise SystemExit('Están fuera de la raíz: '+', '.join(x for x in L if x.startswith('..')))
S = os.path.abspath(a.sale); os.makedirs(S, exist_ok=True); MF = S+'/enviado.json'; ya = {} if a.todo or not os.path.exists(MF) else json.load(open(MF, encoding='utf-8')); firma = lambda x: [os.stat(os.path.join(R, x)).st_size, int(os.stat(os.path.join(R, x)).st_mtime)]; N = [x for x in sorted(L) if ya.get(x) != firma(x)]
if not N: print('Nada nuevo que enviar.'); sys.exit()
nom = (os.path.basename(a.traza[0]).split('.')[0] if a.traza else 'extra')+time.strftime('-%m%d-%H%M%S'); W = Partes(f'{S}/{nom}.tar', a.parte)
with tarfile.open(fileobj=W, mode='w|', dereference=True) as t: [t.add(os.path.join(R, x), x) for x in N]
if W.b: W.corta(len(W.b))
json.dump(dict(partes=W.L, archivos=len(N)), open(f'{S}/{nom}.indice.json', 'w', encoding='utf-8')); json.dump({**ya, **{x: firma(x) for x in N}}, open(MF, 'w', encoding='utf-8')); print(f"{len(N)} archivos · {sum(os.path.getsize(os.path.join(R, x)) for x in N)/1e6:.1f} MB · {len(W.L)} partes en {S}")
