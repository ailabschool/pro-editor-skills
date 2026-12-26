"""profundidad.py · mapa de profundidad por imagen → gen/prof/<id>.png (16 bits, 0 = lejos, 65535 = cerca).
Uso: python3 profundidad.py [id ...]   (sin ids: todas las de gen/ y gen/crudo/)
Modelo: Depth Anything V2 small (ONNX, CPU). Se corre una sola vez por imagen; la escena 'foto' lo llama sola si falta el mapa."""
import cv2, os, sys, glob, time, numpy as np
B = os.path.abspath(os.environ.get('PROYECTO') or '.'); M = os.environ.get('MODELOS_PROF', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'modelos')); _S = {}

def ruta(i):
    """archivo de la imagen: la elegida o, si todavía no hay, la primera cruda"""
    for p in (f'{B}/gen/{i}.png', f'{B}/gen/{i}.jpg', f'{B}/gen/crudo/{i}__1.png'):
        if os.path.exists(p): return p
    c = sorted(glob.glob(f'{B}/gen/crudo/{i}__*.png'))
    if c: return c[0]
    raise FileNotFoundError(f'foto: no encuentro la imagen «{i}» en gen/ ni en gen/crudo/')

def lee(p, modo=cv2.IMREAD_COLOR):
    """lee una imagen aunque otro proceso la esté reescribiendo en ese instante"""
    for k in range(12):
        im = cv2.imread(p, modo)
        if im is not None: return im
        time.sleep(.5)
    raise IOError(f'foto: no pude leer {p}')

def da2(im, lado=770):
    import onnxruntime as ort
    if 'da2' not in _S:
        o = ort.SessionOptions(); o.intra_op_num_threads = 2; _S['da2'] = ort.InferenceSession(M+'/da2/da2_din.onnx', o, providers=['CPUExecutionProvider'])
    s = _S['da2']; h, w = im.shape[:2]; k = lado/max(h, w); a, b = [max(14, round(v*k/14)*14) for v in (w, h)]
    x = cv2.cvtColor(cv2.resize(im, (a, b), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2RGB).astype(np.float32)/255
    x = ((x-np.float32([.485, .456, .406]))/np.float32([.229, .224, .225])).transpose(2, 0, 1)[None]
    return np.squeeze(s.run(None, {s.get_inputs()[0].name: x})[0]).astype(np.float32)

def norma(d):
    a, b = np.percentile(d, (1, 99)); return np.clip((d-a)/max(1e-6, b-a), 0, 1)

def abre(im):
    """levanta las sombras: el modelo ve mejor a la gente en clave baja"""
    m = im.mean()/255; g = float(np.clip(np.log(.42)/np.log(max(.02, m)), .38, 1)); return cv2.LUT(im, (np.linspace(0, 1, 256)**g*255).astype(np.uint8))

def modelo():
    if not os.path.exists(M+'/da2/da2_din.onnx'): return False
    try: import onnxruntime; return True
    except ImportError: return False

def plano(im):
    """sin modelo de profundidad: rampa suave (abajo cerca, arriba lejos). La cámara se mueve casi en 2D, sin deformar a nadie"""
    if 'aviso' not in _S: _S['aviso'] = 1; print('[foto] sin modelo de profundidad: cámara 2D (ver SKILL.md, «Profundidad»)', flush=True)
    h, w = im.shape[:2]; k = 1024/max(h, w); a, b = round(w*k), round(h*k); return np.repeat(np.linspace(.45, .55, b, dtype=np.float32)[:, None], a, 1)

def mapa(i, fuerza=False):
    """float32 0..1 a 1024 px de lado mayor"""
    p = ruta(i); o = f'{B}/gen/prof/{i}.png'
    if not fuerza and os.path.exists(o): pass                          # si cambias la foto, borra su mapa o corre profundidad.py <id>
    elif not modelo(): return plano(lee(p))
    else:
        os.makedirs(B+'/gen/prof', exist_ok=True); im = lee(p); h, w = im.shape[:2]; k = 1024/max(h, w); t = (round(w*k), round(h*k))
        d = norma(cv2.resize(da2(abre(im)), t, interpolation=cv2.INTER_CUBIC)); tmp = o[:-4]+f'.{os.getpid()}.png'
        cv2.imwrite(tmp, (d*65535).astype(np.uint16)); os.replace(tmp, o); _S.pop('da2', None)      # suelta el modelo (300 MB): el mapa ya quedó en disco
    return lee(o, cv2.IMREAD_UNCHANGED).astype(np.float32)/65535

if __name__ == '__main__':
    I = sys.argv[1:] or sorted({os.path.basename(p)[:-4].split('__')[0] for p in glob.glob(B+'/gen/*.png')+glob.glob(B+'/gen/*.jpg')+glob.glob(B+'/gen/crudo/*.png')})
    for i in I: mapa(i, True); print('prof', i, flush=True)
