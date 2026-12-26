#!/usr/bin/env python3
"""Lienzo vertical 1080×1920 a 24 fps para escenas dibujadas: fondo casi negro con retícula, letra que emite luz, entrada palabra por palabra,
escenas en paralelo y con caché (solo se redibuja lo que cambió). Cada escena es una función draw(i, t) → imagen RGB; render() la vuelve MP4."""
import cv2, numpy as np, subprocess, os, hashlib, json, math
import sys as _y, os as _o; _y.path.insert(0, _o.path.dirname(_o.path.abspath(__file__))); from rutas import ROOT, KIT, fuente
from PIL import Image, ImageDraw, ImageFont
W, H, FPS = (1920, 1080, 24) if os.environ.get("FORMATO", "").replace(":", "") == "169" else (1080, 1920, 24)      # FORMATO=16:9 solo lo componen las escenas de datos.py
OUT = f"{ROOT}/cine"; VERS = 8
ESTILO = {"tinte": (7, 9, 13), "punto": (10, 10, 12), "trama": "tech", "empuje": .03}      # fondo de cada video (ver estilo())
DIFERIR = False; COLA = []; MUESTRA = None; IMS = []
HU = (246, 245, 240); NA = (255, 122, 26); GR = (139, 141, 147); OS = (7, 8, 11)
VE = (40, 255, 90); RO = (255, 38, 44); CI = (45, 215, 255); RS = (255, 70, 190); MO = (140, 60, 255); AM = (255, 190, 60)
FT = {"inter": fuente("Inter-var.ttf"), "serif": fuente("InstrumentSerif-Italic.ttf"), "pts": fuente("PTSerif-Bold.ttf"), "fred": fuente("Fredoka.ttf"), "anton": fuente("Anton-Regular.ttf"),
      "pix": fuente("VT323-Regular.ttf"), "arch": fuente("Archivo-var.ttf"), "mono": fuente("IBMPlexMono-Medium.ttf"), "mano": fuente("PermanentMarker-Regular.ttf")}
MARCA = os.environ.get("MARCA", "tu marca")                                 # sale en el mueble del monitor, en el título de la consola y en las láminas
_fc, _mc = {}, {}
def font(n, s):
    s = int(s); k = (n, s)
    if k not in _fc:
        if n in ("m", "sb", "b"): f = ImageFont.truetype(FT["inter"], s); f.set_variation_by_axes([32, {"m": 500, "sb": 600, "b": 700}[n]])
        elif n == "wide": f = ImageFont.truetype(FT["arch"], s); f.set_variation_by_axes([800, 125] if f.get_variation_axes()[0]["maximum"] > 200 else [125, 800])
        elif n == "cond": f = ImageFont.truetype(FT["arch"], s); f.set_variation_by_axes([800, 62] if f.get_variation_axes()[0]["maximum"] > 200 else [62, 800])
        elif n == "fred": f = ImageFont.truetype(FT["fred"], s); f.set_variation_by_axes([a["default"] if i else 500 for i, a in enumerate(f.get_variation_axes())])
        else: f = ImageFont.truetype(FT[n], s)
        _fc[k] = f
    return _fc[k]
TR = {"m": -.055, "sb": -.06, "b": -.06, "wide": -.04, "anton": -.005, "cond": -.01, "serif": -.01, "pix": 0, "mano": 0, "mono": 0, "fred": 0, "pts": -.02}
def mask(t, f, s, tr=None):
    """máscara alfa de una palabra, con margen; devuelve (alfa, ancho útil, línea base)"""
    tr = TR.get(f, 0) if tr is None else tr; k = (t, f, int(s), tr)
    if k not in _mc:
        ft = font(f, s); asc, desc = ft.getmetrics(); pad = int(s * .25) + 4; xs = []; x = 0
        for i, c in enumerate(t):
            xs.append(x); x += (ft.getlength(t[i:i + 2]) - ft.getlength(t[i + 1:i + 2]) if i + 1 < len(t) else ft.getlength(c)) + tr * s
        w = max(1, x - tr * s); im = Image.new("L", (int(w) + 2 * pad, asc + desc + 2 * pad)); d = ImageDraw.Draw(im)
        for c, xx in zip(t, xs):
            l = Image.new("L", im.size) if 0 else None; d.text((pad + xx, pad), c, font=ft, fill=255)
        _mc[k] = (np.array(im), w, pad + asc, pad)
    return _mc[k]
ancho = lambda t, f, s, tr=None: mask(t, f, s, tr)[1]
def cabe(t, f, w, tr=None): return 100 * w / ancho(t, f, 100, tr)            # tamaño para que mida w
ease = lambda x: 1 - (1 - min(1, max(0, x))) ** 3
expo = lambda x: 1 if x >= 1 else 0 if x <= 0 else 1 - 2 ** (-10 * x)
fr = lambda t, a: int(math.floor((t - a) * FPS + 1e-4))                      # cuadros desde a

# ── lienzo: base + capa que emite luz ──
_by = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16
def estilo(**k):
    """cambia fondo y empuje de cámara para el video actual: tinte (RGB que suma al centro), punto (RGB de la trama), trama bayer|rejilla|lineas|polvo, empuje"""
    global _FB
    ESTILO.update(k); _FB = None
def _fondos():
    if ESTILO["trama"] != "bayer": return _fondos2()
    g = []; rng = np.random.default_rng(5); b = np.tile(_by, (H // 24 + 1, W // 24 + 1))[:H // 6, :W // 6]
    yy, xx = np.mgrid[0:H // 6, 0:W // 6]; r = np.hypot((xx / (W / 6) - .5) * 1.0, (yy / (H / 6) - .5) * .9)
    n0 = [cv2.resize(rng.random((26, 15)).astype(np.float32), (W // 6, H // 6), interpolation=cv2.INTER_CUBIC) for _ in range(4)]
    for i in range(12):
        a = i / 12 * 3; k = int(a) % 3; n = n0[k] * (1 - a % 1) + n0[k + 1] * (a % 1); on = (n - .52 > b * .55).astype(np.uint8)
        im = np.zeros((H // 6, W // 6, 3), np.float32); im[:] = OS; im += (np.clip(1 - r / .75, 0, 1) ** 1.6)[..., None] * np.array(ESTILO["tinte"]); im += on[..., None] * np.array(ESTILO["punto"])
        g.append(cv2.resize(np.clip(im, 0, 255).astype(np.uint8), (W, H), interpolation=cv2.INTER_NEAREST))
    # suavizar el degradado conservando los puntos no importa: la referencia es así de granulada
    return g
def _fondos2():
    """fondos alternos: rejilla de puntos, líneas de barrido o polvo flotante, siempre casi negros"""
    g = []; yy, xx = np.mgrid[0:H // 4, 0:W // 4].astype(np.float32); r = np.hypot((xx / (W / 4) - .5), (yy / (H / 4) - .46) * .85); rng = np.random.default_rng(9)
    base = np.zeros((H // 4, W // 4, 3), np.float32); base[:] = OS; base += (np.clip(1 - r / .7, 0, 1) ** 1.5)[..., None] * np.array(ESTILO["tinte"], np.float32) * 1.25
    b = cv2.resize(np.clip(base + rng.random(base.shape) * 1.6, 0, 255).astype(np.uint8), (W, H), interpolation=cv2.INTER_CUBIC); pt = np.array(ESTILO["punto"], np.float32); P = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(1.2, 4.2), rng.uniform(0, 6.28)) for _ in range(90)]
    tup = lambda v: tuple(float(q) for q in np.clip(v, 0, 255))
    if ESTILO["trama"] == "tech":                                     # la retícula de marca: negro puro, puntos casi invisibles y una onda de luz (la misma de las láminas de trazo.py)
        R_ = np.hypot(xx * 4 - W / 2, yy * 4 - H * .45); tq = np.array(ESTILO["tinte"], np.float32); pd = np.zeros((H, W), np.uint8)
        for gx in range(60, W, 60):
            for gy in range(60, H, 60): cv2.circle(pd, (gx, gy), 1, 255, -1, cv2.LINE_AA)
        for i in range(12):
            m = np.exp(-((R_ - (i / 12 * 1500 - 60)) / 170) ** 2); lz = (np.clip(1 - r / .62, 0, 1) ** 2)[..., None] * tq + rng.random((H // 4, W // 4, 1)) * 1.5; im = cv2.resize(np.clip(lz, 0, 255).astype(np.uint8), (W, H), interpolation=cv2.INTER_CUBIC)
            k = cv2.resize(.40 + .75 * m.astype(np.float32), (W, H)) * (pd / 255.); g.append(np.clip(im + k[..., None] * np.array([112, 116, 122], np.float32), 0, 255).astype(np.uint8))
        return g
    for i in range(12):
        im = b.copy(); f0 = i / 12 * 6.283
        if ESTILO["trama"] == "rejilla":
            for gx in range(36, W, 72):
                for gy in range(24, H, 72): cv2.circle(im, (gx, gy), 2, tup(pt * (1 + 2.2 * (.55 + .45 * math.sin(gx * .011 + gy * .007 + f0)))), -1, cv2.LINE_AA)
        elif ESTILO["trama"] == "lineas":
            im[::6] = cv2.add(im[::6], np.full_like(im[::6], 1) * pt.astype(np.uint8)); y0 = int(i / 12 * H); k = im[y0:y0 + 220]; k[:] = np.clip(k + (np.sin(np.linspace(0, math.pi, len(k)))[:, None, None] * pt * .8), 0, 255).astype(np.uint8)
        elif ESTILO["trama"] == "polvo":
            for x, y, rad, f in P: cv2.circle(im, (int((x + 9 * math.sin(f0 + f)) * 8), int((y + 9 * math.cos(f0 + f)) * 8)), int(rad * 8), tup(pt * (1.2 + 4.5 * (.5 + .5 * math.sin(f0 + f)))), -1, cv2.LINE_AA, 3)
            im = cv2.GaussianBlur(im, (0, 0), 1.1)
        g.append(im)
    return g
_FB = None
class C:
    def __init__(s, i, fondo=True):
        global _FB
        if _FB is None: _FB = _fondos()
        s.i = i; s.b = _FB[(i // 3) % 12].copy() if fondo else np.zeros((H, W, 3), np.uint8); s.e = np.zeros((H, W, 3), np.uint8); s.nx = np.zeros((H, W), np.uint8)
    def pon(s, a, x, y, col, al=1.0, em=False, blur=0, pix=0):
        """compone la máscara a con esquina superior izquierda (x,y)"""
        if al <= 0: return
        if pix: h, w = a.shape; a = cv2.resize(cv2.resize(a, (max(1, w // pix), max(1, h // pix)), interpolation=cv2.INTER_AREA), (w, h), interpolation=cv2.INTER_NEAREST); a = ((a > 90) * 255).astype(np.uint8)
        if blur: a = cv2.GaussianBlur(cv2.copyMakeBorder(a, 40, 40, 40, 40, cv2.BORDER_CONSTANT), (0, 0), blur); x -= 40; y -= 40
        x, y = int(round(x)), int(round(y)); h, w = a.shape; x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
        if x1 <= x0 or y1 <= y0: return
        m = a[y0 - y:y1 - y, x0 - x:x1 - x].astype(np.float32)[..., None] * (al / 255)
        c = col[y0 - y:y1 - y, x0 - x:x1 - x].astype(np.float32) if isinstance(col, np.ndarray) else np.array(col, np.float32)
        r = s.b[y0:y1, x0:x1]; r[:] = (r * (1 - m) + c * m).astype(np.uint8)
        q = s.e[y0:y1, x0:x1]; q[:] = (q * (1 - m) + (c * m * em if em else 0)).astype(np.uint8)
        if not em: x_ = s.nx[y0:y1, x0:x1]; x_[:] = np.maximum(x_, (m[..., 0] * 255).astype(np.uint8))
    def txt(s, t, x, y, f, sz, col=HU, al=1.0, anc="m", em=.55, sx=1.0, sy=1.0, blur=0, pix=0, tr=None, rot=0):
        """y = línea base; x según anc (l, m, r)"""
        a, w, bl, pad = mask(t, f, sz, tr)
        if rot:
            h_, w_ = a.shape; d = int(math.hypot(h_, w_)) + 4; M = cv2.getRotationMatrix2D((w_ / 2, h_ / 2), -rot, 1); M[0, 2] += d / 2 - w_ / 2; M[1, 2] += d / 2 - h_ / 2
            s.pon(cv2.warpAffine(a, M, (d, d)), x - d / 2, y - d / 2, col, al, em, blur, pix); return
        if sx != 1 or sy != 1: a = cv2.resize(a, (max(1, int(a.shape[1] * sx)), max(1, int(a.shape[0] * sy))), interpolation=cv2.INTER_AREA if sy < 1 else cv2.INTER_CUBIC)
        X = x - pad * sx - (0 if anc == "l" else w * sx / 2 if anc == "m" else w * sx); s.pon(a, X, y - bl * sy, col, al, em, blur, pix)
    def pal(s, t0, t, tx, x, y, f, sz, col=HU, anc="m", em=.55, **k):
        """entrada de la referencia: 3 cuadros, atenuada y desenfocada → nítida"""
        n = fr(t, t0)
        if n < 0: return
        s.txt(tx, x, y, f, sz, col, (.35, .75)[n] if n < 2 else 1, anc, em, blur=(12, 5)[n] if n < 2 else 0, **k)
    def fila(s, t, ws, y, f, sz, gap=.32, cx=W / 2, em=.55, x0=None):
        """ws: [(palabra, t0, {f, sz, col})]; centrada con anchos finales"""
        q = []; tot = 0
        for w in ws:
            o = w[2] if len(w) > 2 else {}; ff, ss = o.get("f", f), o.get("sz", sz); a = ancho(w[0], ff, ss); q.append((w[0], w[1], ff, ss, o.get("col", HU), a)); tot += a
        tot += gap * sz * (len(q) - 1); x = cx - tot / 2 if x0 is None else x0
        for tx, t0, ff, ss, col, a in q: s.pal(t0, t, tx, x, y, ff, ss, col, "l", em); x += a + gap * sz
    def caja(s, x, y, w, h, col, al=1.0, em=0):
        x0, y0, x1, y1 = [int(round(v)) for v in (max(0, x), max(0, y), min(W, x + w), min(H, y + h))]
        if x1 <= x0 or y1 <= y0: return
        r = s.b[y0:y1, x0:x1]; c = col[y0 - int(y):y1 - int(y), x0 - int(x):x1 - int(x)] if isinstance(col, np.ndarray) else np.array(col, np.float32)
        r[:] = (r * (1 - al) + c * al).astype(np.uint8)
        q = s.e[y0:y1, x0:x1]; q[:] = (q * (1 - al) + c * al * em).astype(np.uint8)
    def linea(s, pts, col, th=5, em=1.0, nucleo=True):
        p = [np.round(np.array(pts, np.float32) * 8).astype(np.int32)]; c = tuple(int(v) for v in col)
        cv2.polylines(s.e, p, False, tuple(int(v * em) for v in c), th + 4, cv2.LINE_AA, 3); cv2.polylines(s.b, p, False, c, th, cv2.LINE_AA, 3)
        if nucleo: cv2.polylines(s.b, p, False, tuple(int(v + (255 - v) * .75) for v in c), max(1, th // 2), cv2.LINE_AA, 3)
    def rr(s, x, y, w, h, r, col, th=4, em=1.0, p=1.0, nucleo=True):
        P = []
        for cx, cy, a0 in ((x + w - r, y + r, -90), (x + w - r, y + h - r, 0), (x + r, y + h - r, 90), (x + r, y + r, 180)):
            P += [(cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))) for a in np.linspace(a0, a0 + 90, 12)]
        P.append(P[0]); s.linea(P[:max(2, int(len(P) * p))], col, th, em, nucleo)
    def sale(s, k=1.0, ca=1):
        im = s.b
        if s.e.any():
            q = cv2.resize(s.e, (W // 4, H // 4), interpolation=cv2.INTER_AREA); o = cv2.resize(q, (W // 12, H // 12), interpolation=cv2.INTER_AREA)
            g = cv2.addWeighted(cv2.GaussianBlur(q, (0, 0), 3.5), .6 * k, cv2.GaussianBlur(q, (0, 0), 12), .6 * k, 0)
            g = cv2.addWeighted(cv2.resize(g, (W, H)), 1, cv2.resize(cv2.GaussianBlur(o, (0, 0), 14), (W, H)), .7 * k, 0)
            g = cv2.subtract(g, cv2.convertScaleAbs(s.e, alpha=1.15))
            if s.nx.any(): g = cv2.multiply(g, cv2.cvtColor(255 - s.nx, cv2.COLOR_GRAY2RGB), scale=1 / 255)
            im = cv2.add(im, g)
        if ca: im = np.dstack([np.roll(im[..., 0], ca, 1), im[..., 1], np.roll(im[..., 2], -ca, 1)]); im[:, :ca] = im[:, ca:ca + 1]; im[:, -ca:] = im[:, -ca - 1:-ca]      # np.roll trae la orilla contraria: sin esto quedan rayas de color de 1 a 3 px
        return im
def grad(w, h, cs, vert=False):
    n = h if vert else w; x = np.linspace(0, len(cs) - 1, n); a = np.stack([np.interp(x, range(len(cs)), [c[j] for c in cs]) for j in range(3)], -1).astype(np.float32)
    return np.repeat(a[:, None], w, 1) if vert else np.repeat(a[None], h, 0)
_AZ = "abcdefghijklmnopqrstuvwxyz/%#$&0123456789"
def decod(t, n, i, sem=0):
    """texto con n letras ya resueltas y 4 aleatorias al frente"""
    r = np.random.default_rng(i // 2 * 97 + sem); return t[:n] + "".join(c if c == " " else _AZ[r.integers(len(_AZ))] for c in t[n:n + 4])
def _sac(im, i, amp):
    r = np.random.default_rng(i); dx, dy = r.integers(-amp, amp + 1, 2); return cv2.warpAffine(im, np.float32([[1, 0, dx], [0, 1, dy]]), (W, H), borderMode=cv2.BORDER_REPLICATE)
def _falla(im, i, f=.6):
    r = np.random.default_rng(i + 7); im = im.copy()
    for _ in range(int(9 * f)):
        y = r.integers(0, H - 90); h = r.integers(6, 80); im[y:y + h] = np.roll(im[y:y + h], int(r.integers(-160, 160) * f), 1)
    for _ in range(int(14 * f)): x, y = r.integers(0, W - 80), r.integers(0, H - 14); im[y:y + 10, x:x + r.integers(16, 80)] = HU
    return im
def render(nombre, dur, draw, par, fps_n=None):
    os.makedirs(OUT, exist_ok=True); h = hashlib.md5(json.dumps([nombre, round(dur, 3), par, VERS if H > W else f"{VERS}h", ESTILO], sort_keys=True, default=str).encode()).hexdigest()[:10]; out = f"{OUT}/{nombre}_{h}.mp4"
    if os.path.exists(out): return out
    if MUESTRA is not None:
        n = max(2, int(round(dur * FPS))); IMS.extend((nombre, _emp(draw(int(k * (n - 1)), int(k * (n - 1)) / FPS), int(k * (n - 1)), n, draw)) for k in MUESTRA); return out
    if DIFERIR:
        if out not in [q[0] for q in COLA]: COLA.append((out, dur, draw))
        return out
    return _escribe(out, dur, draw)
def _emp(im, i, n, draw=None):
    """cámara viva: empuje lento y continuo, para que ninguna escena quede quieta"""
    e = ESTILO["empuje"]
    if not e or getattr(draw, "quieta", False): return im          # las láminas de trazo ya traen su propia cámara
    q = 1 + e * i / max(1, n); return cv2.warpAffine(im, np.float32([[q, 0, W / 2 * (1 - q) + 3 * math.sin(i * .045)], [0, q, H * .45 * (1 - q) + 4 * math.sin(i * .031 + 1)]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
def _escribe(out, dur, draw):
    n = int(round(dur * FPS)) + 2; tmp = out[:-4] + f".{os.getpid()}.tmp.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "14",
                          "-preset", "veryfast", "-threads", "1", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", tmp], stdin=subprocess.PIPE)
    for i in range(n): p.stdin.write(np.ascontiguousarray(_emp(draw(i, i / FPS), i, n, draw)).tobytes())
    p.stdin.close(); p.wait(); os.rename(tmp, out); return out
def corre(procesos=2):
    """dibuja en paralelo las escenas pendientes (DIFERIR = True)"""
    global COLA
    import sys, traceback
    L = [q for q in sorted(COLA, key=lambda q: -q[1]) if not os.path.exists(q[0])]; COLA = []; hijos = []; os.makedirs(OUT, exist_ok=True)
    if not L: return 0
    for o, _, _ in L:
        if os.path.exists(o + ".lock"): os.remove(o + ".lock")
    sys.stdout.flush()
    for w in range(procesos):
        pid = os.fork()
        if pid == 0:
            cod = 0; cv2.setNumThreads(1)
            for o, d, f in L:
                try: os.close(os.open(o + ".lock", os.O_CREAT | os.O_EXCL))
                except FileExistsError: continue
                try: _escribe(o, d, f)
                except Exception: print("FALLÓ", o, flush=True); traceback.print_exc(); cod = 1
            os._exit(cod)
        hijos.append(pid)
    mal = [os.waitpid(p, 0)[1] for p in hijos]
    for o, _, _ in L:
        if os.path.exists(o + ".lock"): os.remove(o + ".lock")
    if any(mal): raise SystemExit("una escena falló")
    return len(L)
