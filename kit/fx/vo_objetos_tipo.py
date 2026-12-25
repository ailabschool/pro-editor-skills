"""vo_objetos_tipo.py — «ensayo visual de objetos + tipografía» (referencia: reel DUpVZZSDI-L, 12 fps, 1348x1080).

Todo se dibuja por código (ningún archivo externo): celular genérico, rollo de película, cámara instantánea,
foco, brazo en nube de puntos, fuego, fotos impresas. Tamaños en fracción de la unidad U (= alto en apaisado; ancho/1.248 en vertical: ver _lienzo); x en fracción del ancho.

SHOTS   vo_celular   celular que gira + texto gris enorme detrás que se escribe + anillo de luz + empuje al botón
        vo_luz       punto de luz blanco con cuñas de color que cambian cada cuadro (estrobo) + rayas de video
        vo_contador  cifra blanca con resplandor que entra con «pop», símbolo que cicla, pelota que llega
        vo_titular   escena genérica: fondo (liso/degradado/foco de luz) + objeto + bloques de texto palabra a palabra
        vo_rollo     rollo que cae y rebota, tira con texto a máquina y bloques amarillos, «+$0.25», pausa gigante
        vo_camara    cámara instantánea que gira, imprime la foto, dispara el flash, se desenfoca y recibe texto con brillo
        vo_mesa      fotos impresas que caen sobre la mesa + corte a plano inclinado con desenfoque
        vo_estela    pila de fotos que se duplica en diagonal + texto mono pequeño
        vo_brazo     brazo en nube de puntos, celular acostado que estalla en fuego, texto chico arriba y grande abajo
TRANS   vo_cortina   cortina vertical seca (2 cuadros) hacia el plano siguiente
POST    vo_acabado   suavizado leve + franja de color de video + grano mínimo (medido: σ≈0.2–1.6)
Bloque de texto (clave "textos" de cualquier escena): ver bloque() abajo.
"""
import os, math
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
PE = globals().get("PE")
HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(os.path.dirname(HERE), "fonts")
BLACK = "#101010"

# ----------------------------------------------------------------------------- lienzo (formatos)
ASP = 1348 / 1080.0                 # proporción del original
_CTX = [None, 0.0, 0]               # unidad U, origen Y0 y alto del cuadro de la escena en curso (lo usa bloque())

def _lienzo(W, H, s=None):
    """-> (U, Y0). Los tamaños son k*U y las alturas Y0 + y*U; x sigue siendo fracción del ancho.
    Apaisado (el nativo 1348x1080 y 16:9): U = alto, Y0 = 0 (lo de siempre). Vertical y cuadrado: U = ancho / 1.248, de modo
    que todo conserva su tamaño relativo al ANCHO, y el «cuadro virtual» W x U queda centrado en el área segura; fondos, luces,
    tira de película, brazo y mesa sí llenan el cuadro entero. En el plano: "u" escala la unidad, "centro" mueve el centro (0-1)."""
    s = s or {}
    if W / float(H) >= 1.2:
        return H, 0
    U = W / ASP * s.get("u", 1.0)
    a = PE.area_segura(W, H) if PE else (0, .13, 1, .76)
    return U, s.get("centro", (a[1] + a[3]) / 2) * H - U / 2

def _ctx(R, s):
    U, Y0 = _lienzo(R.W, R.H, s)
    _CTX[:] = [U, Y0, R.H]
    return R.H, R.W, U, Y0

def _foco_spec(spec, U, Y0, H):
    """Fondo {"foco"}: su centro y radio se miden en el cuadro virtual."""
    if isinstance(spec, dict) and "foco" in spec and (U != H or Y0):
        spec = dict(spec, cy=(Y0 + spec.get("cy", .6) * U) / H, r=spec.get("r", .45) * U / H)
    return spec

# ----------------------------------------------------------------------------- utilidades
def _bgr(h):
    h = h.lstrip("#")
    return (int(h[4:6], 16), int(h[2:4], 16), int(h[0:2], 16))

def _key(keys, lf, snap=False):
    """keys = [[cuadro, valor...], ...] -> valor interpolado (o escalonado con snap)."""
    if lf <= keys[0][0]:
        return np.array(keys[0][1:], np.float32)
    for a, b in zip(keys, keys[1:]):
        if a[0] <= lf < b[0]:
            if snap:
                return np.array(a[1:], np.float32)
            t = (lf - a[0]) / float(b[0] - a[0])
            return np.array(a[1:], np.float32) * (1 - t) + np.array(b[1:], np.float32) * t
    return np.array(keys[-1][1:], np.float32)

_fc, _wc = {}, {}
def _font(spec, px):
    """spec: 'intertight:800' · 'intertight-italic:800' · 'vt323' · 'montserrat:ExtraBold' · 'instrument-italic' · ruta .ttf"""
    k = (spec, px)
    if k in _fc:
        return _fc[k]
    name, _, w = spec.partition(":")
    if name == "intertight" or name == "intertight-italic":
        f = ImageFont.truetype(os.path.join(FONTS, "vo", "InterTight-var.ttf" if name == "intertight" else "InterTight-Italic-var.ttf"), px)
        f.set_variation_by_axes([int(w or 800)])
    elif name == "vt323":
        f = ImageFont.truetype(os.path.join(FONTS, "vo", "VT323-Regular.ttf"), px)
    elif name == "montserrat":
        f = ImageFont.truetype(os.path.join(FONTS, f"Montserrat-{w or 'ExtraBold'}.ttf"), px)
    elif name == "instrument-italic":
        f = ImageFont.truetype(os.path.join(FONTS, "InstrumentSerif-Italic.ttf"), int(px * 1.08))
    else:
        f = ImageFont.truetype(spec if os.path.isabs(spec) else os.path.join(FONTS, spec), px)
    _fc[k] = f
    return f

def _word(text, px, spec, color, tracking):
    """-> (BGRA, avance, pad). Texto con tracking en em."""
    k = (text, px, spec, color, tracking)
    if k in _wc:
        return _wc[k]
    f = _font(spec, px)
    tr = tracking * px
    xs, x = [], 0.0
    for ch in text:
        xs.append(x)
        x += f.getlength(ch) + tr
    adv = x - tr
    asc, desc = f.getmetrics()
    pad = int(px * .25) + 2
    im = Image.new("L", (int(adv) + 2 * pad, asc + desc + 2 * pad), 0)
    d = ImageDraw.Draw(im)
    for ch, cx in zip(text, xs):
        d.text((pad + cx, pad), ch, font=f, fill=255)
    a = np.asarray(im)
    out = np.zeros(a.shape + (4,), np.uint8)
    out[..., :3] = _bgr(color)
    out[..., 3] = a
    _wc[k] = (out, adv, pad)
    return _wc[k]

def _paste(dst, rgba, x0, y0, alpha=1.0):
    """Pega BGRA con su esquina superior izquierda en (x0, y0)."""
    if alpha <= 0:
        return
    h, w = rgba.shape[:2]
    H, W = dst.shape[:2]
    x0, y0 = int(round(x0)), int(round(y0))
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    if xb <= xa or yb <= ya:
        return
    src = rgba[ya - y0:yb - y0, xa - x0:xb - x0]
    a = src[..., 3:4].astype(np.uint16)
    if alpha < 1:
        a = (a * int(alpha * 256)) >> 8
    roi = dst[ya:yb, xa:xb, :3].astype(np.uint16)
    dst[ya:yb, xa:xb, :3] = ((roi * (255 - a) + src[..., :3].astype(np.uint16) * a) // 255).astype(np.uint8)
    if dst.shape[2] == 4:                              # sobre una capa BGRA: el alfa se acumula
        dst[ya:yb, xa:xb, 3] = np.maximum(dst[ya:yb, xa:xb, 3], a[..., 0].astype(np.uint8))

def _glow(frame, mask, sigma, strength, color=(255, 255, 255)):
    """Suma el resplandor de una máscara (uint8) desenfocada. Trabaja a 1/4 de tamaño."""
    if strength <= 0:
        return
    H, W = frame.shape[:2]
    sm = cv2.resize(mask, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    sm = cv2.GaussianBlur(sm, (0, 0), max(sigma / 4, .6))
    wide = cv2.GaussianBlur(sm, (0, 0), max(sigma * 3 / 4, 1))
    sm = cv2.addWeighted(sm, 1.2 * strength, wide, 2.6 * strength, 0)
    g = cv2.resize(sm, (W, H), interpolation=cv2.INTER_LINEAR)
    for c in range(3):
        frame[..., c] = cv2.add(frame[..., c], cv2.convertScaleAbs(g, alpha=color[c] / 255.0))

# ----------------------------------------------------------------------------- bloque de texto
def bloque(frame, t, lf):
    """Bloque de texto que se escribe palabra por palabra.
    text     líneas con \\n; *palabra* = cursiva (ifont)         size      alto de la fuente (em) / alto del cuadro
    x, y     ancla (x fracción del ancho, y = tope del bloque)   anchor    'l' | 'c' | 'r'
    leading  interlineado en em (0.86 = cerrado)                 tracking  en em (-0.06 = apretado)
    font / ifont  ver _font()                                    color, opacity
    ev       cuadro de entrada de cada palabra (lista)           out       cuadro de salida de cada palabra (lista)
    enter    'caer' (entra 0.22 em abajo y se asienta en 2 cuadros) | 'fade' (gris→blanco en 4) | 'none'
    ital_at  cuadro en que las *palabras* pasan a cursiva (antes van rectas)
    glow     {"r":0.05,"a":1,"decay":10,"start":0,"min":0}  resplandor que se apaga    fade  [inicio, dur, hasta]
    aster    true = asterisco de 8 puntas a la izquierda de la primera línea
    """
    H, W = frame.shape[:2]
    U, Y0 = (_CTX[0], _CTX[1]) if _CTX[0] and _CTX[2] == H else (H, 0)
    px = max(6, int(t["size"] * U))
    font, ifont = t.get("font", "intertight:800"), t.get("ifont", "intertight-italic:800")
    trk, lead, space = t.get("tracking", -0.06), t.get("leading", 0.86) * px, t.get("space", 0.2) * px
    color = t.get("color", "#111111")
    ev, out, ital_at = t.get("ev"), t.get("out"), t.get("ital_at", -999)
    enter = t.get("enter", "caer")
    op = t.get("opacity", 1.0)
    if t.get("fade"):
        fd = t["fade"]
        op *= 1 - (1 - (fd[2] if len(fd) > 2 else 0)) * min(1, max(0, (lf - fd[0]) / float(fd[1])))
    place, wi = [], 0
    for li, line in enumerate(t["text"].split("\n")):
        ws, x = [], 0.0
        for w in line.split(" "):
            it = w.startswith("*")
            im, adv, pad = _word(w.strip("*"), px, ifont if (it and lf >= ital_at) else font, color, trk)
            ws.append((wi, im, x, pad))
            x += adv + space
            wi += 1
        width = x - space
        x0 = t["x"] * W - (0 if t.get("anchor", "l") == "l" else width / 2 if t["anchor"] == "c" else width)
        for (j, im, wx, pad) in ws:
            a0 = lf - (ev[min(j, len(ev) - 1)] if ev else 0)
            if a0 < 0 or (out and lf >= out[min(j, len(out) - 1)]):
                continue
            dy, al = 0.0, 1.0
            if enter == "caer":
                dy, al = (.22 * px, .8) if a0 == 0 else (.07 * px, 1) if a0 == 1 else (0, 1)
            elif enter == "fade":
                al = (.35, .6, .8)[a0] if a0 < 3 else 1
            place.append((im, x0 + wx - pad, Y0 + t["y"] * U + li * lead - pad + dy, al * op))
    if not place:
        return
    g = t.get("glow")
    if g:
        st = g.get("a", 1) * max(g.get("min", 0), 1 - (lf - g.get("start", 0)) / float(g.get("decay", 10))) * op
        if st > 0:
            tmp = np.zeros((H, W, 3), np.uint8)
            for im, x, y, al in place:
                wm = im.copy(); wm[..., :3] = 255
                _paste(tmp, wm, x, y, al)
            m = tmp[..., 0]
            _glow(frame, m, g.get("r", .05) * U, st, _bgr(g.get("color", "#ffffff")))
    for im, x, y, al in place:
        _paste(frame, im, x, y, al)
    if t.get("aster") and (not ev or lf >= ev[0]):
        a0 = lf - (ev[0] if ev else 0)
        al = ((.35, .6, .8)[a0] if a0 < 3 else 1) * op
        c = tuple(int(v * al + 16 * (1 - al)) for v in _bgr(color))
        cx, cy, r = t["x"] * W - .62 * px, Y0 + t["y"] * U + .55 * px, .26 * px
        for k in range(4):
            a = math.pi * k / 4 + math.pi / 8
            cv2.line(frame, (int(cx - r * math.cos(a)), int(cy - r * math.sin(a))), (int(cx + r * math.cos(a)), int(cy + r * math.sin(a))),
                     c, max(2, int(px * .075)), cv2.LINE_AA)

def _textos(frame, s, lf, capa=None):
    for t in s.get("textos", []):
        if capa is None or t.get("capa", "frente") == capa:
            bloque(frame, t, lf)

# ----------------------------------------------------------------------------- fondos
_bgc = {}
def fondo(H, W, spec):
    """'#hex' liso · {"grad": [arriba_izq, abajo, derecha]} degradado gris del original · {"foco": [centro, borde], "cx","cy","r"}"""
    k = (H, W, str(spec))
    if k not in _bgc:
        if isinstance(spec, str):
            f = np.full((H, W, 3), _bgr(spec), np.uint8)
        elif "grad" in spec:
            a, b, c = [np.array(_bgr(h), np.float32) for h in spec["grad"]]
            yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
            yy, xx = (yy / H)[..., None], (xx / W)[..., None]
            f = np.clip(a + (b - a) * yy + (c - a) * xx * .9, 0, 255).astype(np.uint8)
        else:
            a, b = [np.array(_bgr(h), np.float32) for h in spec["foco"]]
            yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
            d = np.sqrt(((xx - spec.get("cx", .5) * W) / (spec.get("r", .45) * H)) ** 2 + ((yy - spec.get("cy", .6) * H) / (spec.get("r", .45) * H * .7)) ** 2)
            f = np.clip(b + (a - b) * np.clip(1 - d, 0, 1)[..., None] ** 1.5, 0, 255).astype(np.uint8)
        _bgc[k] = f
    return _bgc[k].copy()

# ----------------------------------------------------------------------------- objetos
def _rrect(img, x0, y0, x1, y1, r, col, th=-1):
    x0, y0, x1, y1, r = int(x0), int(y0), int(x1), int(y1), int(max(1, min(r, (x1 - x0) / 2, (y1 - y0) / 2)))
    if x1 - x0 < 3:
        cv2.rectangle(img, (x0, y0), (max(x1, x0 + 1), y1), col, -1)
        return
    if th < 0:
        cv2.rectangle(img, (x0 + r, y0), (x1 - r, y1), col, -1, cv2.LINE_AA)
        cv2.rectangle(img, (x0, y0 + r), (x1, y1 - r), col, -1, cv2.LINE_AA)
        for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r), (x0 + r, y1 - r), (x1 - r, y1 - r)):
            cv2.circle(img, (cx, cy), r, col, -1, cv2.LINE_AA)
    else:
        cv2.line(img, (x0 + r, y0), (x1 - r, y0), col, th, cv2.LINE_AA); cv2.line(img, (x0 + r, y1), (x1 - r, y1), col, th, cv2.LINE_AA)
        cv2.line(img, (x0, y0 + r), (x0, y1 - r), col, th, cv2.LINE_AA); cv2.line(img, (x1, y0 + r), (x1, y1 - r), col, th, cv2.LINE_AA)
        for cx, cy, a in ((x0 + r, y0 + r, 180), (x1 - r, y0 + r, 270), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90)):
            cv2.ellipse(img, (cx, cy), (r, r), a, 0, 90, col, th, cv2.LINE_AA)

def _sombra(frame, x0, y0, x1, y1, a=.35, blur=18):
    H, W = frame.shape[:2]
    p = int(blur * 3)
    xa, ya, xb, yb = max(0, int(x0) - p), max(0, int(y0) - p), min(W, int(x1) + p), min(H, int(y1) + p)
    if xb <= xa or yb <= ya:
        return
    m = np.zeros((yb - ya, xb - xa), np.uint8)
    cv2.ellipse(m, (int((x0 + x1) / 2) - xa, int((y0 + y1) / 2) - ya), (max(1, int((x1 - x0) / 2)), max(1, int((y1 - y0) / 2))), 0, 0, 360, int(255 * a), -1)
    m = cv2.GaussianBlur(m, (0, 0), blur)
    roi = frame[ya:yb, xa:xb]
    frame[ya:yb, xa:xb] = cv2.multiply(roi, cv2.merge([255 - m] * 3), scale=1 / 255.0)

def celular(frame, cx, cy, h, yaw=0.0, acento="#e9f01a", sombra=True, pantalla=None):
    """Celular genérico sin marca. yaw en grados: 0 = pantalla de frente, 180 = espalda. Devuelve el centro del botón."""
    H, W = frame.shape[:2]
    c = math.cos(math.radians(yaw))
    w = h * .47 * max(abs(c), .07)
    x0, y0, x1, y1 = cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2
    if sombra:
        _sombra(frame, x0 - h * .02, y1 - h * .01, x1 + h * .04, y1 + h * .035, .3, h * .02)
    r = h * .06 * max(abs(c), .2)
    if abs(c) < .25:                                   # de canto
        _rrect(frame, x0, y0, x1, y1, r, (38, 34, 34))
        cv2.line(frame, (int(cx), int(y0 + h * .05)), (int(cx), int(y1 - h * .05)), (70, 66, 66), 1, cv2.LINE_AA)
        return (cx, cy + h * .34)
    if c < 0:                                          # espalda: cuerpo gris, isla con 2 lentes y destello
        _rrect(frame, x0, y0, x1, y1, r, (46, 44, 44))
        _rrect(frame, x0 + 2, y0 + 2, x1 - 2, y1 - 2, r, (150, 148, 148))
        _rrect(frame, x0 + w * .08, y0 + h * .03, x0 + w * .55, y0 + h * .25, r * .7, (120, 118, 118))
        for k, (ly, rr) in enumerate(((.085, .085), (.19, .085))):
            cv2.circle(frame, (int(x0 + w * .3), int(y0 + h * ly)), int(w * rr * 1.25), (30, 28, 28), -1, cv2.LINE_AA)
            cv2.circle(frame, (int(x0 + w * .3), int(y0 + h * ly)), int(w * rr * .6), (70, 60, 50), -1, cv2.LINE_AA)
        cv2.circle(frame, (int(x0 + w * .47), int(y0 + h * .06)), max(2, int(w * .035)), (235, 240, 245), -1, cv2.LINE_AA)
        return (cx, cy + h * .34)
    _rrect(frame, x0, y0, x1, y1, r, (40, 36, 36))     # frente: marco, pantalla negra con arco, botón
    _rrect(frame, x0 + w * .035, y0 + w * .035, x1 - w * .035, y1 - w * .035, r * .8, (12, 10, 10))
    sub = frame[max(0, int(y0)):int(y0 + h * .62), max(0, int(x0 + w * .05)):int(x1 - w * .05)]
    if sub.size and pantalla is not None:              # lo que ve el celular: tu foto en el visor
        ph, pw = sub.shape[:2]
        t0 = int(ph * .12)
        sub[t0:] = pantalla(pw, ph - t0)
    elif sub.size:
        ov = sub.copy()
        cv2.ellipse(ov, (int(sub.shape[1] * 1.0), int(sub.shape[0] * 1.25)), (int(sub.shape[1] * .95), int(sub.shape[0] * .95)), 0, 180, 270, (120, 118, 116), -1, cv2.LINE_AA)
        cv2.ellipse(ov, (int(sub.shape[1] * 1.0), int(sub.shape[0] * 1.25)), (int(sub.shape[1] * .93), int(sub.shape[0] * .93)), 0, 180, 270, (30, 28, 28), -1, cv2.LINE_AA)
        cv2.addWeighted(ov, .8, sub, .2, 0, sub)
    for k in range(5):                                 # modos de cámara: rayitas (texto ilegible a esta escala)
        col = _bgr(acento) if k == 2 else (150, 150, 150)
        xx = x0 + w * (.14 + .16 * k)
        cv2.line(frame, (int(xx), int(cy + h * .255)), (int(xx + w * .09), int(cy + h * .255)), col, max(1, int(h * .004)), cv2.LINE_AA)
    bx, by = cx, cy + h * .34
    cv2.circle(frame, (int(bx), int(by)), int(w * .115), (245, 245, 245), max(1, int(w * .02)), cv2.LINE_AA)
    cv2.circle(frame, (int(bx), int(by)), int(w * .08), (245, 245, 245), -1, cv2.LINE_AA)
    cv2.line(frame, (int(cx - w * .16), int(y1 - h * .025)), (int(cx + w * .16), int(y1 - h * .025)), (230, 230, 230), max(1, int(h * .005)), cv2.LINE_AA)
    return (bx, by)

def foco(frame, cx, cy, h, rot=0.0, acento="#f2c230"):
    """Foco (bombilla) recortado con sombra corta: el «objeto pequeño» junto al titular."""
    S = int(h * 1.5)
    L = np.zeros((S, S, 4), np.uint8)
    c = S // 2
    r = int(h * .3)
    col = _bgr(acento)
    cv2.circle(L, (c, c - int(h * .12)), r, col + (255,), -1, cv2.LINE_AA)
    cv2.circle(L, (c - int(r * .3), c - int(h * .12) - int(r * .3)), int(r * .45), tuple(min(255, v + 70) for v in col) + (255,), -1, cv2.LINE_AA)
    pts = np.array([[c - r * .55, c + h * .1], [c + r * .55, c + h * .1], [c + r * .4, c + h * .26], [c - r * .4, c + h * .26]], np.int32)
    cv2.fillPoly(L, [pts], col + (255,), cv2.LINE_AA)
    for k in range(3):
        y = int(c + h * (.28 + .055 * k))
        cv2.rectangle(L, (int(c - r * .42), y), (int(c + r * .42), y + int(h * .04)), (95, 95, 100, 255) if k % 2 == 0 else (60, 60, 64, 255), -1)
    cv2.line(L, (c - int(r * .25), c + int(h * .08)), (c, c - int(h * .1)), (40, 90, 160, 255), max(2, int(h * .02)), cv2.LINE_AA)
    cv2.line(L, (c + int(r * .25), c + int(h * .08)), (c, c - int(h * .1)), (40, 90, 160, 255), max(2, int(h * .02)), cv2.LINE_AA)
    if rot:
        L = cv2.warpAffine(L, cv2.getRotationMatrix2D((c, c), rot, 1), (S, S), flags=cv2.INTER_LINEAR)
    _sombra(frame, cx - h * .3, cy + h * .38, cx + h * .34, cy + h * .47, .28, h * .04)
    _paste(frame, L, cx - c, cy - c)

def _volumen(L, luz_x=-.35, luz_y=-.8, fuerza=.5, grano=5, seed=4):
    """Da volumen a un objeto dibujado plano (BGRA): bisel de luz y sombra en cada borde de color, caída de luz general y grano."""
    a = L[..., 3]
    ys, xs = np.nonzero(a)
    if not len(ys):
        return
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    R_ = L[y0:y1, x0:x1]
    h, w = R_.shape[:2]
    g = cv2.GaussianBlur(cv2.cvtColor(R_[..., :3], cv2.COLOR_BGR2GRAY).astype(np.float32), (0, 0), max(1.0, h * .007))
    rel = cv2.Sobel(g, cv2.CV_32F, 1, 0, ksize=3) * luz_x + cv2.Sobel(g, cv2.CV_32F, 0, 1, ksize=3) * luz_y      # bordes que miran a la luz
    rel = np.clip(-rel * .55, -34, 34)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    cae = 1 + fuerza * (.16 - .42 * (yy / h) ** 1.4 - .22 * np.abs(xx / w - .36))
    n = cv2.GaussianBlur(np.random.default_rng(seed).normal(0, grano * 2.2, (h, w)).astype(np.float32), (0, 0), .8)
    R_[..., :3] = np.clip(R_[..., :3].astype(np.float32) * cae[..., None] + (rel + n)[..., None], 0, 255).astype(np.uint8)

def camara(frame, cx, cy, h, flash=0.0, eject=0.0, plana=False, xs=1.0, luz=1.0, rot=0.0, acento="#c0392b", impresa=None):
    """Cámara instantánea genérica (sin marca). plana=True: versión simplificada sobre claro con sombra dura."""
    S = int(h * 1.7)
    L = np.zeros((S, S, 4), np.uint8)
    o = (S - h) / 2
    def P(pts, col):
        cv2.fillPoly(L, [np.array([[o + x * h, o + y * h] for x, y in pts], np.int32)], tuple(int(v * luz) for v in col) + (255,), cv2.LINE_AA)
    if plana:
        P([(.62, .9), (1.12, .9), (1.3, 1.02), (.2, 1.02)], (170, 170, 170))           # sombra dura en el piso
        cv2.GaussianBlur(L, (0, 0), 1.5, dst=L)
    if eject > 0:
        e = eject
        P([(.0, .90), (.56, .90), (.56 - .14 * e, .90 + .13 * e), (-.14 * e, .90 + .13 * e)], (236, 240, 244))
        if impresa is not None:                        # la foto que sale: el papel lleva TU imagen, en perspectiva
            q = np.float32([[o + x * h, o + y * h] for x, y in ((.03, .905), (.53, .905), (.53 - .14 * e, .905 + .105 * e), (.03 - .14 * e, .905 + .105 * e))])
            im = impresa(240, 200)
            M = cv2.getPerspectiveTransform(np.float32([[0, 0], [240, 0], [240, 200], [0, 200]]), q)
            m_ = cv2.warpPerspective(np.full((200, 240), 255, np.uint8), M, (S, S), flags=cv2.INTER_AREA)
            w_ = cv2.warpPerspective(im, M, (S, S), flags=cv2.INTER_AREA)
            L[m_ > 127, :3] = cv2.convertScaleAbs(w_[m_ > 127], alpha=luz).reshape(-1, 3)
        elif e > .5:
            P([(.02 - .12 * e * .2, .915), (.53, .915), (.53 - .12 * e, .90 + .115 * e), (.02 - .125 * e, .90 + .115 * e)], (150, 200, 225))
            P([(.05 - .1 * e, .95), (.5 - .06 * e, .95), (.5 - .09 * e, .975), (.05 - .12 * e, .975)], (110, 150, 185))
    body, side, top, base = ((214, 214, 214), (58, 58, 58), (110, 110, 110), (232, 232, 232)) if plana else ((178, 180, 182), (40, 40, 42), (96, 97, 99), (150, 152, 154))
    P([(.62, .22), (.96, .14), (.96, .58), (.80, .88), (.62, .88)], side)
    P([(.08, .22), (.62, .22), (.96, .14), (.46, .14)], top)
    P([(.08, .22), (.62, .22), (.62, .72), (.08, .72)], body)
    P([(.02, .72), (.62, .72), (.62, .88), (.02, .88)], base)
    P([(.14, .04), (.44, .04), (.44, .22), (.14, .22)], (228, 230, 232))
    fl = int(200 + 55 * min(1, flash)) if not plana else int(120 + 135 * min(1, flash))
    P([(.16, .06), (.42, .06), (.42, .19), (.16, .19)], (fl, fl, fl))
    if not plana:
        P([(.08, .40), (.62, .40), (.62, .44), (.08, .44)], (60, 60, 62))
        P([(.05, .775), (.6, .775), (.6, .80), (.05, .80)], (60, 62, 66))
        P([(.27, .72), (.31, .72), (.31, .88), (.27, .88)], _bgr(acento))
    lc = (int(o + .33 * h), int(o + .5 * h))
    for rr, col in ((.155, (24, 24, 26)), (.125, (52, 52, 56)), (.095, (14, 14, 16)), (.05, (40, 36, 34))):
        cv2.circle(L, lc, int(rr * h), tuple(int(v * luz) for v in col) + (255,), -1, cv2.LINE_AA)
    cv2.circle(L, (lc[0] - int(.03 * h), lc[1] - int(.03 * h)), max(2, int(.012 * h)), (255, 255, 255, 255), -1, cv2.LINE_AA)
    P([(.49, .30), (.57, .30), (.57, .38), (.49, .38)], (30, 30, 32))
    if not plana:
        cv2.circle(L, (int(o + .135 * h), int(o + .63 * h)), int(.032 * h), tuple(int(v * luz) for v in _bgr(acento)) + (255,), -1, cv2.LINE_AA)
    cv2.circle(L, (int(o + .54 * h), int(o + .63 * h)), int(.028 * h), (30, 30, 32, 255) if not plana else (200, 200, 200, 255), -1, cv2.LINE_AA)
    if not plana:
        for rr, k_ in ((.142, 60), (.11, 30), (.08, 46)):                             # aros del lente: brillo arriba a la izquierda
            cv2.ellipse(L, lc, (int(rr * h), int(rr * h)), 0, 190, 275, (int(90 * luz) + k_,) * 3 + (255,), max(1, int(.006 * h)), cv2.LINE_AA)
        _volumen(L)
    if xs != 1.0:
        L = cv2.warpAffine(L, np.float32([[xs, 0, (1 - xs) * S / 2], [0, 1, 0]]), (S, S), flags=cv2.INTER_LINEAR)
    if rot:
        L = cv2.warpAffine(L, cv2.getRotationMatrix2D((S / 2, S / 2), rot, 1), (S, S), flags=cv2.INTER_LINEAR)
    _paste(frame, L, cx - S / 2, cy - S / 2)
    if flash > 0:
        m = np.zeros(frame.shape[:2], np.uint8)
        cv2.rectangle(m, (int(cx - .21 * h * xs), int(cy - .44 * h)), (int(cx - .08 * h * xs + .0 * h), int(cy - .31 * h)), 255, -1)
        _glow(frame, m, h * (.03 if plana else .09), flash * (.35 if plana else 1.6))

_armc = {}
def _brazo_gris(H, W, U=None, Y0=0, X0=0, Wv=None):
    """Brazo dibujado con cápsulas sombreadas (hombro arriba a la derecha, codo, muñeca y mano que cuelga). Gris 0-255.
    Otro formato: U, Y0 = lienzo vertical (el hombro sigue saliendo del borde de arriba del cuadro); X0, Wv = caja apaisada
    con la proporción del original pegada a la derecha (el brazo no se estira en 16:9)."""
    U, Wv = U or H, Wv or W
    kk = (H, W, U, Y0, X0, Wv)
    if kk in _armc:
        return _armc[kk]
    g = np.zeros((H, W), np.uint8)
    def seg(p, q, r0, r1, v0, v1, n=60):
        n = int(n * max(1, (Y0 + U) / float(U)))
        for k in range(n + 1):
            t = k / n
            x, y, r = p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, r0 + (r1 - r0) * t
            cv2.circle(g, (int(X0 + x * Wv), int(Y0 + y * U)), max(1, int(r * U)), int(v0 + (v1 - v0) * t), -1)
    seg((1.06, -.02 - Y0 / float(U)), (.70, .40), .10, .058, 250, 150)            # brazo
    seg((.70, .40), (.385, .345), .060, .036, 150, 120)           # antebrazo
    seg((.385, .345), (.315, .40), .040, .038, 150, 190)          # dorso de la mano
    for k, (dx, ln) in enumerate(((-.035, .085), (-.015, .10), (.006, .10), (.026, .085))):
        seg((.318 + dx * .8, .415), (.290 + dx, .415 + ln), .0125, .009, 200, 235, 24)
    seg((.36, .40), (.375, .47), .013, .009, 170, 200, 16)        # pulgar
    m = (g > 0).astype(np.uint8) * 255                              # luz desde arriba: borde superior claro, panza en sombra
    sh = cv2.GaussianBlur(m, (0, 0), U * .012)
    sh = cv2.warpAffine(sh, np.float32([[1, 0, -U * .012], [0, 1, U * .035]]), (W, H))
    top = cv2.subtract(m, sh).astype(np.float32) / 255
    lit = (m.astype(np.float32) / 255) * (38 + 230 * top ** .8) * (g.astype(np.float32) / 255 * .5 + .5)
    lit = np.clip(cv2.GaussianBlur(lit, (0, 0), 2), 0, 255)
    _armc[kk] = lit.astype(np.uint8)
    return _armc[kk]

def puntos(gris, seed, cell=3, gamma=1.6):
    """Nube de puntos / semitono estocástico: cada celda de `cell` px se enciende con probabilidad = luminancia^gamma."""
    h, w = gris.shape
    sm = cv2.resize(gris, (w // cell, h // cell), interpolation=cv2.INTER_AREA)
    rng = np.random.default_rng(seed)
    thr = rng.integers(0, 256, sm.shape, dtype=np.uint8)
    lut = (np.linspace(0, 1, 256) ** gamma * 255).astype(np.uint8)
    on = (cv2.LUT(sm, lut) > thr).astype(np.uint8) * 255
    return cv2.resize(on, (w, h), interpolation=cv2.INTER_NEAREST)

def fuego(frame, cx, base_y, h, fase, lf, seed=0):
    """fase 0..1 chispa→bola, 1..2 hongo de explosión, >2 columna de llama que parpadea. Aditivo."""
    H, W = frame.shape[:2]
    S = int(h * 2.2)
    L = np.zeros((S, S, 3), np.uint8)
    rng = np.random.default_rng(seed * 977 + lf)
    c = S // 2
    by = int(S * .86)
    if fase < 1:
        r = h * (.05 + .2 * fase)
        cv2.circle(L, (c, by - int(r * .7)), int(r), (40, 170, 255), -1, cv2.LINE_AA)
        cv2.circle(L, (c, by - int(r * .7)), int(r * .6), (190, 245, 255), -1, cv2.LINE_AA)
        cv2.ellipse(L, (c, by), (int(h * (.2 + .5 * fase)), int(h * .035)), 0, 0, 360, (20, 120, 230), -1, cv2.LINE_AA)
    elif fase < 2:
        t = fase - 1
        for k in range(26):
            a, d = rng.uniform(0, 6.283), rng.uniform(0, 1) ** .5
            x, y = c + math.cos(a) * d * h * (.26 + .1 * t), by - h * (.3 + .25 * t) + math.sin(a) * d * h * .22
            hot = 1 - d * (.6 + .4 * t)
            cv2.circle(L, (int(x), int(y)), int(h * rng.uniform(.06, .12)), (int(20 + 60 * hot), int(70 + 150 * hot), int(200 + 55 * hot)), -1, cv2.LINE_AA)
        cv2.ellipse(L, (c, by - int(h * .1)), (int(h * .1), int(h * .16)), 0, 0, 360, (30, 120, 230), -1, cv2.LINE_AA)
        cv2.ellipse(L, (c, by), (int(h * .42), int(h * .05)), 0, 0, 360, (10, 80, 190), -1, cv2.LINE_AA)
    else:
        for k in range(46):
            u = rng.uniform(0, 1)
            wdt = (1 - u) ** .7 * h * .3 + h * .03
            x = c + float(np.clip(rng.normal(0, wdt * .38), -wdt, wdt)) + math.sin(u * 5 + lf * 1.3) * h * .04
            y = by - u * h * rng.uniform(.6, .95)
            hot = (1 - u) * rng.uniform(.6, 1)
            cv2.circle(L, (int(x), int(y)), int(h * rng.uniform(.03, .085) * (1.1 - u * .6)), (int(10 + 90 * hot * hot), int(120 + 125 * hot), 255), -1, cv2.LINE_AA)
        for k in range(8):
            cv2.circle(L, (int(c + rng.normal(0, h * .18)), int(by - rng.uniform(.5, 1.05) * h)), max(1, int(h * .012)), (30, 130, 240), -1, cv2.LINE_AA)
    L = cv2.GaussianBlur(L, (0, 0), max(1.2, h * .012))
    x0, y0 = int(cx - c), int(base_y - by)
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + S), min(H, y0 + S)
    if xb > xa and yb > ya:
        frame[ya:yb, xa:xb] = cv2.add(frame[ya:yb, xa:xb], L[ya - y0:yb - y0, xa - x0:xb - x0])

_cardc = {}
def tarjeta(size, kind=0, borde=3):
    """Foto cuadrada B/N generada: 0 = mano clara sobre gris (semitono), 1 = celular en mano (alto contraste), 2.. = motivos."""
    k = (size, kind, borde)
    if k in _cardc:
        return _cardc[k]
    S = size
    g = np.full((S, S), 40 if kind == 0 else 225, np.uint8)
    if kind == 0:
        cv2.rectangle(g, (0, 0), (S, int(S * .22)), 120, -1)
        cv2.fillPoly(g, [np.array([[S * .62, 0], [S, 0], [S, S * .9], [S * .78, S * .5]], np.int32)], 15)
        arm = _brazo_gris(540, 674)[150:300, 150:300]
        arm = cv2.resize(arm, (S, S))
        g = cv2.max(g, cv2.convertScaleAbs(arm, alpha=1.5))
    elif kind == 1:
        cv2.fillPoly(g, [np.array([[0, S], [0, S * .62], [S * .3, S * .5], [S * .8, S * .62], [S, S * .8], [S, S]], np.int32)], 70)
        _rrect(g, S * .36, S * .2, S * .66, S * .86, S * .04, 20)
        _rrect(g, S * .39, S * .25, S * .63, S * .8, S * .02, 245)
        for j in range(5):
            cv2.line(g, (int(S * .42), int(S * (.32 + .09 * j))), (int(S * (.5 + .02 * (j % 3))), int(S * (.32 + .09 * j))), 30, max(1, S // 60))
    else:
        rng = np.random.default_rng(kind)
        for j in range(5):
            cv2.circle(g, (int(rng.uniform(.1, .9) * S), int(rng.uniform(.1, .9) * S)), int(rng.uniform(.1, .3) * S), int(rng.uniform(30, 200)), -1, cv2.LINE_AA)
        g = cv2.GaussianBlur(g, (0, 0), S * .03)
    d = puntos(g, 7 + kind, cell=max(1, S // 130), gamma=1.0)
    g = cv2.addWeighted(g, .45, d, .55, 0)
    g = cv2.convertScaleAbs(g, alpha=1.5, beta=-50)
    im = np.dstack([g, g, g, np.full_like(g, 255)])
    cv2.rectangle(im, (0, 0), (S - 1, S - 1), (255, 255, 255, 255), borde)
    _cardc[k] = im
    return im

# ----------------------------------------------------------------------------- escenas
def vo_celular(R, s, i, k):
    """0-7 el celular gira (un paso por cuadro) · 8+ texto gris detrás · tap → anillo de luz · push: empuje al botón (últimos cuadros)."""
    H, W, U, Y0 = _ctx(R, s)
    f = fondo(H, W, s.get("bg", "#f1f1f1"))
    ac = s.get("acento", "#e9f01a")
    tap, push = s.get("tap", 17), s.get("push", 21)
    for t in s.get("textos", []):                  # el texto se aclara cuando aparece la luz
        t["opacity"] = 1.0 if i < tap else max(.45, 1 - .14 * (i - tap))
    _textos(f, s, i, "detras")
    yaws = s.get("yaws", [200, 215, 180, 195, 250, 275, 320, 340])
    yaw = yaws[i] if i < len(yaws) else 0
    cy = .5 if i < 8 else .55
    hh = (.5 - .012 * i if i < 8 else .47) * U
    bx, by = celular(f, .5 * W, Y0 + cy * U, hh, yaw, ac, pantalla=(lambda w, h: foto(R, s["foto"], w, h, s.get("tono", "papel"))) if s.get("foto") else None)
    if tap - 5 <= i < push + 2:                    # puntero (sustituye al dedo del original): disco que sube y toca
        py = by + max(0, (tap - 1 - i)) * .07 * U + .035 * U
        cv2.circle(f, (int(bx + .012 * U), int(py)), int(.03 * U), (150, 160, 175), -1, cv2.LINE_AA)
        cv2.circle(f, (int(bx + .012 * U), int(py)), int(.03 * U), (90, 96, 110), 2, cv2.LINE_AA)
    if i >= tap:
        a = i - tap
        m = np.zeros((H, W), np.uint8)
        cv2.circle(m, (int(bx), int(by)), int((.03 + .028 * a) * U), 255, max(3, int(.008 * U)), cv2.LINE_AA)
        _glow(f, m, .02 * U, .9, _bgr(ac))
        cv2.circle(f, (int(bx), int(by)), int((.03 + .028 * a) * U), _bgr(ac), max(2, int(.005 * U)), cv2.LINE_AA)
    _textos(f, s, i, "frente")
    if i >= push:                                  # empuje: escala por cuadro medida ×1.2 ×1.5 ×2.2 ×4 ×6.5 ×11 ×17
        sc = s.get("escalas", [1.2, 1.5, 2.2, 4.0, 6.5, 11.0, 17.0])[min(i - push, 6)]
        if sc <= 4.5:
            M = np.float32([[sc, 0, W / 2 - sc * bx + (bx - W / 2) * .5 / sc], [0, sc, Y0 + U * (.5 + .12 / sc) - sc * by]])
            f = cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        else:
            f[:] = _bgr(BLACK)
            r0 = hh * .47 * sc
            cv2.circle(f, (W // 2, int(Y0 + U * .5)), int(r0 * .115), (245, 245, 245), max(2, int(r0 * .02)), cv2.LINE_AA)
            cv2.circle(f, (W // 2, int(Y0 + U * .5)), int(min(r0 * .08, .075 * U * (1 + .02 * sc))), (245, 245, 245), -1, cv2.LINE_AA)
    return f

LUCES = [  # una receta por cuadro (None = solo el punto). ang 0 = derecha, 90 = abajo. Medido en el original (3.00-4.33 s)
    {"ang": -15, "ab": 150, "c": "#f4f03a", "e": "#35c04a", "rin": .30}, {"ang": -30, "ab": 95, "c": "#e9f03c", "e": "#2fd05a", "rin": .34},
    {"ang": 90, "ab": 115, "c": "#fff1ea", "e": "#ff4a1e", "rin": .07}, {"ang": -12, "ab": 150, "c": "#ffd8ff", "e": "#c22adf", "rin": .13},
    {"halo": .13, "c": "#e6f03a"}, {"ang": 90, "ab": 125, "c": "#34e6e0", "e": "#e8f03a", "rin": .10, "lleno": "#e6ee3a"}, None,
    {"halo": .09, "c": "#e6f03a"}, {"ang": 185, "ab": 215, "c": "#eef23a", "e": "#35b04a", "rin": .22}, None, None,
    {"ang": 90, "ab": 120, "c": "#fffbe0", "e": "#f0a020", "rin": .07}, {"ang": -5, "ab": 135, "c": "#ffd0c0", "e": "#b030e0", "rin": .30},
    {"halo": .24, "c": "#30dff0"}, {"ang": 90, "ab": 115, "c": "#e6f03a", "e": "#30c048", "rin": .07}, None]

def vo_luz(R, s, i, k):
    """Punto blanco fijo + cuña de color distinta cada cuadro (estrobo). `luces` = lista de recetas; `paleta` las recolorea."""
    H, W, U, Y0 = _ctx(R, s)
    f = np.full((H, W, 3), _bgr(BLACK), np.uint8)
    rec = s.get("luces", LUCES)
    q = rec[i % len(rec)]
    cx, cy = int(s.get("x", .5) * W), int(Y0 + s.get("y", .5) * U)
    pal = s.get("paleta")                           # p. ej. ["#ff7a1a", "#ffb060", "#ffffff"] para la versión de marca
    if q:
        c = pal[i % len(pal)] if pal else q["c"]
        e = pal[(i + 1) % len(pal)] if pal else q.get("e", q["c"])
        L = np.zeros((H // 2, W // 2, 3), np.uint8)
        if "halo" in q:
            cv2.circle(L, (cx // 2, cy // 2), int(q["halo"] * U / 2), _bgr(c), -1, cv2.LINE_AA)
            L = cv2.GaussianBlur(L, (0, 0), U * .02)
        else:
            if q.get("lleno"):
                L[:] = _bgr(pal[(i + 2) % len(pal)] if pal else q["lleno"])
                cv2.circle(L, (cx // 2, cy // 2), int(.3 * U / 2), (0, 0, 0), -1, cv2.LINE_AA)
            far = max(W, H)
            for ab, col in ((q["ab"], e), (q["ab"] * .72, c)):
                a0, a1 = math.radians(q["ang"] - ab / 2), math.radians(q["ang"] + ab / 2)
                n = 12
                pts = [[cx / 2, cy / 2]] + [[cx / 2 + far * math.cos(a0 + (a1 - a0) * j / n), cy / 2 + far * math.sin(a0 + (a1 - a0) * j / n)] for j in range(n + 1)]
                cv2.fillPoly(L, [np.array(pts, np.int32)], _bgr(col), cv2.LINE_AA)
            L = cv2.GaussianBlur(L, (0, 0), U * .018)
            m = np.full((H // 2, W // 2), 255, np.uint8)       # disco negro alrededor del punto (borde suave)
            cv2.circle(m, (cx // 2 + int(.02 * W * math.cos(math.radians(q["ang"] + 180))), cy // 2), int(q.get("rin", .1) * U / 2), 0, -1, cv2.LINE_AA)
            m = cv2.GaussianBlur(m, (0, 0), U * .012)
            L = cv2.multiply(L, cv2.merge([m] * 3), scale=1 / 255.0)
        rng = np.random.default_rng(i + 11)                    # rayas horizontales de video: filas desplazadas y atenuadas
        for y in rng.integers(0, H // 2 - 4, 46):
            hgt = int(rng.integers(1, 4))
            L[y:y + hgt] = cv2.convertScaleAbs(L[y:y + hgt], alpha=float(rng.uniform(.55, 1.0)))
        f = cv2.add(f, cv2.resize(L, (W, H), interpolation=cv2.INTER_LINEAR))
    r = int(s.get("r", .058) * U * (1 + .06 * math.sin(i * 2.1)))
    m = np.zeros((H, W), np.uint8)
    cv2.circle(m, (cx, cy), r, 255, -1, cv2.LINE_AA)
    _glow(f, m, .02 * U, .35)
    cv2.circle(f, (cx, cy), r, (246, 246, 246), -1, cv2.LINE_AA)
    _textos(f, s, i)
    return f

def vo_contador(R, s, i, k):
    """Cifra grande con resplandor: entra con pop (0.62→0.8→1), el símbolo cicla por cuadro, una pelota llega desde la izquierda."""
    H, W, U, Y0 = _ctx(R, s)
    f = np.full((H, W, 3), _bgr(BLACK), np.uint8)
    for gx in (.17, .44, .705, .97):                # retícula tenue
        cv2.line(f, (int(gx * W), 0), (int(gx * W), H), (26, 26, 26), 1)
    for gy in (.19, .5, .81):
        cv2.line(f, (0, int(gy * H)), (W, int(gy * H)), (26, 26, 26), 1)
    sim = s.get("simbolos", ["€", "€", "€", "¥", "£", "£", "₹", "₽", "₽", "₩", "$", "$", "$", "$"])
    sc = s.get("pop", [.62, .8, 1.0])[min(i, 2)]
    size = s.get("size", .25) * sc
    col = s.get("color", "#ffffff")
    t = {"text": sim[min(i, len(sim) - 1)] + s.get("cifra", "0.0"), "size": size, "x": .5, "y": .5 - size * .62, "anchor": "c",
         "font": s.get("font", "intertight:500"), "tracking": -.05, "color": col, "enter": "none",
         "glow": {"r": .008, "a": .3, "decay": 1e9, "color": col}}
    bloque(f, t, i)
    b = s.get("pelota", {"start": 9, "color": "#7cf23a", "path": [[0, -.02, .80], [1, .03, .75], [2, .10, .69], [3, .2, .61], [4, .33, .58]]})
    if b and i >= b["start"]:
        x, y = _key(b["path"], i - b["start"])
        m = np.zeros((H, W), np.uint8)
        cv2.circle(m, (int(x * W), int(Y0 + y * U)), int(.047 * U), 255, -1, cv2.LINE_AA)
        _glow(f, m, .012 * U, .3, _bgr(b["color"]))
        cv2.circle(f, (int(x * W), int(Y0 + y * U)), int(.047 * U), _bgr(b["color"]), -1, cv2.LINE_AA)
    _textos(f, s, i)
    return f

_fotoc = {}
def foto(R, spec, w, h, tono="papel"):
    """Foto real recortada a w×h (BGR). spec = ruta o {"src", "x", "y", "zoom"} (centro del recorte, 0–1).
    tono: "papel" = color de instantánea (negros levantados, tibio) · "bn" = plata · "tinta" = alto contraste · "negativo" = fotograma de película."""
    if spec is None or spec == "vacia":                # papel sin revelar: la foto que falta
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        t = 62 + 26 * (1 - yy / h) + 16 * np.exp(-(((xx / w - yy / h * .5 - .28) / .16) ** 2)) + np.random.default_rng(9).normal(0, 2.2, (h, w))
        return np.clip(t[..., None] * np.array([.93, 1.0, 1.01]), 0, 255).astype(np.uint8)
    if isinstance(spec, str):
        spec = {"src": spec}
    key = (id(R), spec["src"], spec.get("x"), spec.get("y"), spec.get("zoom"), w, h, tono)
    if key in _fotoc:
        return _fotoc[key]
    im = R.source(spec["src"]).frame(0)
    H, W = im.shape[:2]
    k = max(w / W, h / H) * spec.get("zoom", 1.0)
    cw, ch = w / k, h / k
    x0 = min(max(spec.get("x", .5) * W - cw / 2, 0), W - cw); y0 = min(max(spec.get("y", .5) * H - ch / 2, 0), H - ch)
    f = cv2.resize(im[int(y0):int(y0 + ch), int(x0):int(x0 + cw)], (w, h), interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC)
    if tono == "papel":
        f = PE.grade(f, {"stops": [[0, "#1c1512"], [.5, "#8a7a66"], [1, "#f6ead2"]], "mix": .38})
        f = cv2.convertScaleAbs(f, alpha=1.06, beta=6)
    else:
        g = cv2.createCLAHE(2.0, (4, 4)).apply(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY))
        if tono == "negativo":
            q = (255 - g).astype(np.float32)[..., None] / 255
            f = (np.array([22, 24, 34], np.float32) + q * np.array([38, 62, 104], np.float32)).astype(np.uint8)
        else:
            g = cv2.convertScaleAbs(cv2.addWeighted(g, 1.5 if tono == "tinta" else 1.15, g, 0, -44 if tono == "tinta" else -10))
            f = cv2.merge([g, g, g])
    f = cv2.GaussianBlur(f, (0, 0), .6)
    _fotoc[key] = f
    return f

def instantanea(R, spec, S, tono="papel", pie=None, lf=0):
    """Instantánea con su foto: papel tibio, foto hundida y margen ancho abajo. Devuelve BGRA de S × 1.2 S."""
    card = np.full((int(S * 1.2), S, 4), 255, np.uint8)
    card[..., :3] = (232, 241, 245)
    a, b = int(S * .06), int(S * .88)
    card[a:a + b, a:a + b, :3] = foto(R, spec, b, b, tono)
    cv2.rectangle(card, (a, a), (a + b, a + b), (150, 158, 165, 255), max(1, S // 260))
    if pie:
        q = dict(pie); q["x"] = .07; q["y"] = .985 * S / card.shape[0] if _CTX[2] != card.shape[0] else .985
        bloque(card[..., :3], q, lf)
    return card

def _pega_rot(f, card, cx, cy, rz, sc, U):
    D = int(card.shape[0] * 1.6 * sc)
    M = cv2.getRotationMatrix2D((card.shape[1] / 2, card.shape[0] / 2), rz, sc)
    M[0, 2] += D / 2 - card.shape[1] / 2; M[1, 2] += D / 2 - card.shape[0] / 2
    rc = cv2.warpAffine(card, M, (D, D), flags=cv2.INTER_LINEAR)
    sh = np.zeros_like(rc); sh[..., 3] = cv2.convertScaleAbs(cv2.GaussianBlur(rc[..., 3], (0, 0), .014 * U), alpha=.42)      # sombra con la forma girada
    _paste(f, sh, cx - D / 2 + .008 * U, cy - D / 2 + .016 * U)
    _paste(f, rc, cx - D / 2, cy - D / 2)

def vo_titular(R, s, i, k):
    """Genérica: bg + objeto opcional {"tipo": "foco"|"camara"|"celular", "path": [[cuadro, x, y, rot], ...], "h"} + textos.
    `dim`: [inicio, dur, hasta] atenúa todo (fundido del final). `cam_keys`: estados de la cámara plana [[cuadro, flash]]."""
    H, W, U, Y0 = _ctx(R, s)
    f = fondo(H, W, _foco_spec(s.get("bg", "#f0f0f0"), U, Y0, H))
    if s.get("piso"):                                # banda de piso un poco más oscura (plano de la cámara sobre claro)
        y = int(Y0 + s["piso"] * U)
        f[y:] = cv2.subtract(f[y:], (12, 12, 12, 0))
    _textos(f, s, i, "detras")
    o = s.get("obj")
    if o:
        x, y, rot = _key(o.get("path", [[0, .8, .75, 0]]), i)
        h = o.get("h", .2) * U
        if Y0 or U != H:
            y = (Y0 + y * U) / H
        if o["tipo"] == "foco":
            foco(f, x * W, y * H, h, rot, o.get("acento", "#f2c230"))
        elif o["tipo"] == "camara":
            st = o.get("plana_desde", 0)
            camara(f, x * W, y * H, h, flash=float(_key(o.get("flash", [[0, 0]]), i)[0]), plana=i >= st, xs=o.get("xs", 1), acento=o.get("acento", "#c0392b"))
        elif o["tipo"] == "foto":                      # instantánea real: h = lado
            im = instantanea(R, o["foto"], int(h), o.get("tono", "papel"))
            if o.get("revela"):                        # la foto sale del papel gris en [inicio, dur] cuadros
                q = min(1.0, max(0.0, (i - o["revela"][0]) / float(o["revela"][1])))
                im = cv2.addWeighted(instantanea(R, "vacia", int(h)), 1 - q, im, q, 0)
            _pega_rot(f, im, x * W, y * H, rot, 1.0, U)
        elif o["tipo"] == "celular":
            celular(f, x * W, y * H, h, rot, o.get("acento", "#e9f01a"))
    _textos(f, s, i, "frente")
    if s.get("dim"):
        d = s["dim"]
        a = 1 - (1 - d[2]) * min(1, max(0, (i - d[0]) / float(d[1])))
        if a < 1:
            f = cv2.convertScaleAbs(f, alpha=a, beta=16 * (1 - a))
    return f

_stripc = {}
def _tira(w, h, period, acento):
    """Tira de película recta: fondo negro, perforaciones blancas a ambos lados, fotogramas café oscuro generados."""
    k = (w, h, period)
    if k not in _stripc:
        im = np.full((h, w, 3), (14, 12, 12), np.uint8)
        hole = max(3, int(w * .055))
        for y in range(0, h, int(hole * 1.9)):
            for x in (int(w * .035), int(w * .965) - hole):
                cv2.rectangle(im, (x, y), (x + hole, y + int(hole * 1.15)), (240, 240, 240), -1)
        for n, y in enumerate(range(0, h, period)):
            rng = np.random.default_rng(5 + n % 3)
            if n % 3 == 1:
                continue                               # fotograma negro: ahí va el texto
            x0, x1 = int(w * .14), int(w * .86)
            fr = np.zeros((int(period * .9), x1 - x0, 3), np.uint8)
            fr[:] = (30, 34, 44)
            for j in range(4):
                cv2.circle(fr, (int(rng.uniform(0, 1) * fr.shape[1]), int(rng.uniform(0, 1) * fr.shape[0])), int(rng.uniform(.15, .4) * fr.shape[1]),
                           tuple(int(v) for v in rng.integers(28, 70, 1)[0] * np.array([.62, .78, 1.0])), -1, cv2.LINE_AA)
            fr = cv2.GaussianBlur(fr, (0, 0), w * .03)
            im[y:y + fr.shape[0], x0:x1] = fr[:max(0, min(fr.shape[0], h - y))]
        _stripc[k] = im
    return _stripc[k]

def vo_rollo(R, s, i, k):
    """Rollo que cae (0-4), rebota y se mece; la tira sube; texto a máquina con bloques amarillos dentro de un fotograma negro;
    `desliza` [inicio, fin, x0, x1] corre el rollo; `mas` = cifras «+$0.25» que aparecen; `pausa` = cuadro en que todo se congela
    al 15 % de brillo y entra el ícono de pausa (pop 0.72→0.9→1)."""
    H, W, U, Y0 = _ctx(R, s)
    ps = s.get("pausa")
    j = min(i, ps - 1) if ps is not None else i
    f = fondo(H, W, s.get("bg", {"grad": ["#cfccd0", "#b2b1b4", "#dcdcdc"]}))
    ac = s.get("acento", "#e9e032")
    cw, ch, sw = .40 * U, .27 * U, .33 * U
    yk = s.get("caida", [[0, -.16, -24], [1, .02, -18], [2, .45, -12], [3, .72, 6], [4, .845, 0], [5, .86, -3], [6, .855, 4], [7, .855, 3], [8, .855, -2], [10, .855, 2], [13, .855, -1], [16, .855, 0]])
    cyf, rot = _key(yk, j)
    dz = s.get("desliza", [21, 24, .5, .79])
    cxf = dz[2] + (dz[3] - dz[2]) * min(1, max(0, (j - dz[0]) / float(dz[1] - dz[0])))
    sway = rot + (3.5 * math.sin(j * .8) * math.exp(-max(0, j - 8) / 14.0) if j > 4 else 0)
    cx, cy = cxf * W, cyf * U + Y0 * min(1.0, max(0.0, (cyf + .16) / 1.005))   # cae desde fuera del cuadro
    L = np.zeros((H, W, 4), np.uint8)                 # capa del rollo (se rota entera alrededor de la base)
    top = cy - ch / 2
    if j >= 1:                                        # tira hacia arriba, con scroll
        period = int(.32 * U)
        st = _tira(int(sw), period * 12, period, ac)
        if s.get("fotos"):
            kf = ("fotos", int(sw), period, repr(s["fotos"]))
            if kf not in _stripc:
                st = st.copy()
                for n, y in enumerate(range(0, st.shape[0], period)):
                    if n % 3 != 1:
                        xa_, xb_ = int(sw * .14), int(sw * .86)
                        st[y:y + int(period * .9), xa_:xb_] = foto(R, s["fotos"][(n - n // 3) % len(s["fotos"])], xb_ - xa_, int(period * .9), "negativo")
                _stripc[kf] = st
            st = _stripc[kf]
        off = float(_key(s.get("scroll", [[0, 0], [20, 0], [23, .23], [34, .49], [40, .57], [43, .58]]), j)[0]) * U
        y1 = int(top + ch * .08)
        y0 = max(0, int(y1 - min(Y0 + U * 1.2, (j - .5) * .45 * (U + Y0))))
        src0 = int(period * 4.9 + off - (y1 - y0)) % (period * 3) + period * 3
        seg = st[src0:src0 + (y1 - y0)]
        x0 = int(cx - sw / 2)
        xa, xb = max(0, x0), min(W, x0 + seg.shape[1])
        if xb > xa and seg.shape[0] > 0:
            L[y0:y0 + seg.shape[0], xa:xb, :3] = seg[:, xa - x0:xb - x0]
            L[y0:y0 + seg.shape[0], xa:xb, 3] = 255
        tx = s.get("maquina")                         # texto a máquina dentro del fotograma negro
        if tx and j >= tx["start"]:
            n = (j - tx["start"]) * tx.get("cps", 1.6)
            px = int(tx.get("size", .034) * U)
            ty = y1 - U * tx.get("alto", .17) - off
            lines = tx["text"].split("\n")
            cnt = 0
            for li, ln in enumerate(lines):
                show = int(max(0, min(len(ln), n - cnt)))
                yy = ty + li * px * .95
                if show > 0:
                    im, adv, pad = _word(ln[:show], px, tx.get("font", "intertight:500"), "#ffffff", -.03)
                    _paste(L, im, cx - sw * .30 - pad, yy - pad)
                    L[max(0, int(yy)):int(yy + px * 1.1), int(cx - sw * .3):int(cx - sw * .3 + adv), 3] = 255
                if 0 < n - cnt < len(ln) + 3 and yy > 0:   # bloque amarillo: el cursor que va destapando
                    bx = cx - sw * .30 + (im.shape[1] - 2 * pad if show > 0 else 0)
                    cv2.rectangle(L, (int(bx), int(yy + px * .2)), (int(min(bx + px * 2.4, cx + sw * .34)), int(yy + px * 1.0)), _bgr(ac) + (255,), -1)
                    if li + 1 < len(lines):
                        cv2.rectangle(L, (int(cx - sw * .30), int(yy + px * 1.05)), (int(cx - sw * .30 + px * 1.6), int(yy + px * 1.75)), _bgr(ac) + (255,), -1)
                cnt += len(ln)
    # cartucho: banda gris arriba (etiqueta al revés), cuerpo amarillo, perilla negra a la derecha
    x0, x1, y0, y1 = cx - cw / 2, cx + cw / 2, top, cy + ch / 2
    _rrect(L, x0 + cw * .86, y0 + ch * .2, x1 + cw * .07, y0 + ch * .62, 6, (22, 22, 22, 255))
    _rrect(L, x0, y0, x1 - cw * .08, y1, ch * .08, (20, 20, 20, 255))
    _rrect(L, x0 + 3, y0 + ch * .06, x1 - cw * .08 - 3, y0 + ch * .42, 4, (205, 205, 205, 255))
    _rrect(L, x0 + 3, y0 + ch * .44, x1 - cw * .08 - 3, y1 - 3, 4, _bgr(ac) + (255,))
    lab, _, pad = _word(s.get("etiqueta", "IA  12 EXP"), int(ch * .2), "intertight:700", "#141414", -.02)
    lab = cv2.flip(lab, -1)
    _paste(L, lab, x0 + cw * .1, y0 + ch * .1)
    for q in range(4):
        cv2.rectangle(L, (int(x0 + cw * (.1 + .2 * q)), int(y0 + ch * .58)), (int(x0 + cw * (.2 + .2 * q)), int(y0 + ch * (.74 + .08 * (q % 2)))), (20, 20, 20, 255), -1)
    cv2.line(L, (int(x0 + 6), int(y0 + ch * .5)), (int(x1 - cw * .1), int(y0 + ch * .5)), (20, 20, 20, 255), 2)
    if s.get("fotos"):                                # cartucho metálico: luz de cilindro de arriba abajo y grano
        a_, b_ = max(0, int(y0)), min(H, int(y1) + 1)
        if b_ - a_ > 8:
            t_ = (np.arange(a_, b_) - y0) / max(ch, 1)
            luz_ = np.interp(t_, [0, .1, .24, .5, .8, 1], [.62, 1.06, 1.16, .98, .72, .45]).astype(np.float32)[:, None, None]
            z = L[a_:b_, max(0, int(x0)):min(W, int(x1 + cw * .08)), :3]
            n_ = np.random.default_rng(3).normal(0, 5, z.shape[:2]).astype(np.float32)[..., None]
            z[:] = np.clip(z.astype(np.float32) * luz_ + n_, 0, 255).astype(np.uint8)
    if abs(sway) > .05:
        M = cv2.getRotationMatrix2D((cx, y1), sway, 1)
        L = cv2.warpAffine(L, M, (W, H), flags=cv2.INTER_LINEAR)
    if j >= 3:
        _sombra(f, x0 - cw * .02, y1 - ch * .04, x1, y1 + ch * .06, .4, U * .012)
    _paste(f, L, 0, 0)
    for n, st0 in enumerate(s.get("mas", {}).get("ev", [])):   # «+$0.25»: entra en 3 cuadros, sube despacio; la anterior se apaga
        mm = s["mas"]
        a0 = j - st0
        nxt = mm["ev"][n + 1] if n + 1 < len(mm["ev"]) else 10 ** 6
        if a0 < 0 or j >= nxt + 2:
            continue
        al = min(1, (.25, .6, 1)[min(a0, 2)]) * (1 if j < nxt else .3)
        bloque(f, {"text": mm.get("text", "+$0.25"), "size": mm.get("size", .047), "x": mm.get("x", .37), "y": mm.get("y", .425) - .0012 * a0 + (.03 if j >= nxt else 0),
                   "font": "intertight:500", "tracking": -.04, "color": mm.get("color", "#2f7d32"), "enter": "none", "opacity": al}, j)
    if not (s.get("pausa_limpia") and ps is not None and i >= ps):
        _textos(f, s, j)
    if ps is not None and i >= ps:
        f = cv2.convertScaleAbs(f, alpha=.11, beta=12)
        sc = (.72, .9, 1.0)[min(i - ps, 2)]
        bw, bh, gap = .055 * W * sc, .32 * U * sc, .04 * W * sc
        for sx in (-1, 1):
            xc = W * .5 + sx * (gap + bw) / 2
            cv2.rectangle(f, (int(xc - bw / 2), int(Y0 + U * .5 - bh / 2)), (int(xc + bw / 2), int(Y0 + U * .5 + bh / 2)), _bgr(s.get("pausa_color", "#f4f4f4")), -1)
    return f

def vo_camara(R, s, i, k):
    """Sobre negro: 0-4 la cámara gira hasta quedar de frente, 3-10 imprime la foto, `flash` [inicio, dur] dispara,
    desde `blur` todo se desenfoca y entran los textos con resplandor. Último cuadro: destello a gris claro."""
    H, W, U, Y0 = _ctx(R, s)
    f = fondo(H, W, _foco_spec(s.get("bg", {"foco": ["#2c2c2e", "#101010"], "cx": .5, "cy": .62, "r": .62}), U, Y0, H))
    xs = (.5, .28, .6, .86)[i] if i < 4 else 1.0
    luz = (.3, .35, .65, .9)[i] if i < 4 else 1.0
    fl0, fld = s.get("flash", [20, 3])
    fl = (0.7, 1, 1)[min(i - fl0, 2)] if fl0 <= i < fl0 + fld else 0
    bl = s.get("blur", 23)
    h = s.get("h", .56) * U * (1 + .0025 * min(i, bl))
    ej = min(1, max(0, (i - 3) / 7.0))
    camara(f, s.get("x", .5) * W, Y0 + s.get("y", .5) * U, h, flash=fl, eject=ej, xs=xs, luz=luz, rot=-7 if i == fl0 + fld - 1 else 0, acento=s.get("acento", "#c0392b"),
           impresa=(lambda w, h: foto(R, s["foto"], w, h, "papel")) if s.get("foto") else None)
    if i >= bl:
        f = cv2.GaussianBlur(f, (0, 0), .011 * U)
        f = cv2.convertScaleAbs(f, alpha=.82, beta=6)
    _textos(f, s, i)
    if i == s["dur"] - 1 and s.get("destello", True):
        f = cv2.convertScaleAbs(f, alpha=1.1, beta=105)
    return f

def vo_mesa(R, s, i, k):
    """Fotos impresas que caen una tras otra sobre la mesa (cada una entra grande y girada y se asienta en 2 cuadros);
    desde `corte` el plano cambia a una vista inclinada cercana con desenfoque de profundidad."""
    H, W, U, Y0 = _ctx(R, s)
    key = ("mesa", H, W)
    if key not in _bgc:
        rng = np.random.default_rng(2)
        t = np.zeros((H, W, 3), np.uint8)
        for y in range(0, H, int(U * .09)):
            c = np.array(_bgr("#746a55"), np.float32) * rng.uniform(.8, 1.08)
            t[y:y + int(U * .09)] = np.clip(c, 0, 255)
            cv2.line(t, (0, y), (W, y), (40, 52, 60), 2)
        n = rng.normal(0, 7, (H // 4, W)).astype(np.float32)
        t = np.clip(t.astype(np.float32) + cv2.resize(n, (W, H))[..., None], 0, 255).astype(np.uint8)
        _bgc[key] = cv2.GaussianBlur(t, (0, 0), 1.2)
    f = _bgc[key].copy()
    fotos = s.get("fotos", [{"f": 0, "x": .5, "y": .46, "rz": -3, "kind": 2}, {"f": 2, "x": .21, "y": .3, "rz": 12, "kind": 3},
                            {"f": 6, "x": .84, "y": .16, "rz": -16, "kind": 4}, {"f": 7, "x": .82, "y": .86, "rz": -9, "kind": 5}, {"f": 10, "x": .16, "y": .84, "rz": 6, "kind": 6}])
    S = int(s.get("lado", .40) * U)
    for n, p in enumerate(fotos):
        a0 = i - p["f"]
        if a0 < 0:
            continue
        if p.get("foto"):
            sc = (1.35, 1.1)[a0] if a0 < 2 else 1.0
            _pega_rot(f, instantanea(R, p["foto"], S, p.get("tono", "papel"), s.get("pie") if n == 0 else None, i), p["x"] * W, p["y"] * H,
                      p["rz"] + ((14, 5)[a0] if a0 < 2 else 0), sc, U)
            continue
        card = np.full((int(S * 1.2), S, 4), 255, np.uint8)
        card[..., :3] = (244, 246, 248)
        im = tarjeta(int(S * .88), p["kind"], 0)
        card[int(S * .06):int(S * .06) + im.shape[0], int(S * .06):int(S * .06) + im.shape[1]] = im
        if n == 0 and s.get("pie"):
            pie = dict(s["pie"]); pie["x"] = .07 * S / card.shape[1]; pie["y"] = .96 * S / card.shape[0]
            bloque(card[..., :3], pie, i)
        sc = (1.35, 1.1)[a0] if a0 < 2 else 1.0
        rz = p["rz"] + ((14, 5)[a0] if a0 < 2 else 0)
        D = int(card.shape[0] * 1.6 * sc)
        M = cv2.getRotationMatrix2D((card.shape[1] / 2, card.shape[0] / 2), rz, sc)
        M[0, 2] += D / 2 - card.shape[1] / 2; M[1, 2] += D / 2 - card.shape[0] / 2
        rc = cv2.warpAffine(card, M, (D, D), flags=cv2.INTER_LINEAR)
        _sombra(f, p["x"] * W - S * .5 * sc, p["y"] * H - S * .55 * sc + 8, p["x"] * W + S * .5 * sc + 10, p["y"] * H + S * .62 * sc + 14, .28, 10)
        _paste(f, rc, p["x"] * W - D / 2, p["y"] * H - D / 2)
    ct = s.get("corte")
    if ct is not None and i >= ct:
        z = 1.9 + .012 * (i - ct)
        src = np.float32([[0, 0], [W, 0], [W, H], [0, H]])
        dst = np.float32([[-W * .25 * z, -H * .1 * z + H * .32], [W * (1 + .1) * z * .62, -H * .38 * z + H * .32], [W * 1.25 * z * .62, H * .52 * z], [-W * .5 * z, H * .78 * z]])
        f = cv2.warpPerspective(f, cv2.getPerspectiveTransform(src, dst), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        b = cv2.GaussianBlur(f, (0, 0), .012 * U)
        m = np.zeros((H, W), np.uint8); m[:int(H * .42)] = 255
        m = cv2.GaussianBlur(m, (0, 0), H * .08)
        m3 = cv2.merge([m] * 3)
        f = cv2.add(cv2.multiply(b, m3, scale=1 / 255.0), cv2.multiply(f, 255 - m3, scale=1 / 255.0))
    _textos(f, s, i)
    return f

def vo_estela(R, s, i, k):
    """Pila de fotos que se duplica en diagonal: cada copia nueva entra DETRÁS, desplazada (dx, dy). `ev` = cuadro de cada copia.
    `base` = [[cuadro, x, y]] posición (escalonada) de la primera foto. `retira` = cuadro desde el que se quitan de atrás hacia delante."""
    H, W, U, Y0 = _ctx(R, s)
    f = np.full((H, W, 3), _bgr(BLACK), np.uint8)
    S = int(s.get("lado", .256) * U)
    ev = s.get("ev", [1, 3, 7, 10, 13, 15, 17, 19, 22, 24, 26])
    bx, by = _key(s.get("base", [[0, .336, .37], [6, .34, .47], [24, .34, .36]]), i, snap=True)
    dx, dy = s.get("dx", .077), s.get("dy", -.058)
    n = sum(1 for e in ev if i >= e)
    rt = s.get("retira")
    if rt is not None and i >= rt:
        n = max(1, n - (i - rt + 1) * s.get("retira_paso", 2))
    for c in range(n - 1, -1, -1):
        if s.get("fotos"):                             # la misma toma casi igual: una por copia, en ciclo
            im = cv2.cvtColor(foto(R, s["fotos"][c % len(s["fotos"])], S, S, s.get("tono", "tinta")), cv2.COLOR_BGR2BGRA)
            cv2.rectangle(im, (0, 0), (S - 1, S - 1), (255, 255, 255, 255), max(2, S // 90))
            _paste(f, im, (bx + dx * c) * W, Y0 + (by + dy * c) * U)
            continue
        im = tarjeta(S, s.get("kind", 0) if c % 2 == 0 else s.get("kind2", s.get("kind", 0)), max(2, S // 90))
        if c % 2 == 1 and s.get("kind2") is None:
            im = im.copy(); im[..., :3] = np.roll(im[..., :3], S // 5, 1)
            cv2.rectangle(im, (0, 0), (S - 1, S - 1), (255, 255, 255, 255), max(2, S // 90))
        _paste(f, im, (bx + dx * c) * W, Y0 + (by + dy * c) * U)
    for t in s.get("textos", []):
        t2 = dict(t)
        if t.get("sigue"):                             # el texto acompaña a la foto base
            t2["y"] = by + t.get("dy", .08)
        bloque(f, t2, i)
    return f

def vo_brazo(R, s, i, k):
    """Brazo en nube de puntos que entra desde arriba a la derecha (0-3) y baja la mano; celular acostado que se desliza (3-7);
    `chispa` = cuadro del toque: chispa → bola → hongo → llama. Textos encima. `dim` atenúa al final."""
    H, W, U, Y0 = _ctx(R, s)
    f = np.full((H, W, 3), _bgr(BLACK), np.uint8)
    if U == H and W <= int(H * ASP) + 2:             # nativo
        g = _brazo_gris(H, W)
    else:                                            # vertical: hombro desde el borde de arriba; 16:9: caja 1.248 a la derecha
        Wv = min(W, int(U * ASP))
        g = _brazo_gris(H, W, U, Y0, W - Wv, Wv)
    ox, oy = ((.42, -.46), (.3, -.34), (.16, -.2), (.05, -.06))[i] if i < 4 else (0, .03 * min(1, (i - 4) / 8.0))
    M = np.float32([[1, 0, ox * W], [0, 1, oy * (H if oy < 0 else U)]])
    d = puntos(cv2.warpAffine(g, M, (W, H)), 31 + i, cell=s.get("celda", 3), gamma=s.get("gamma", 1.25))
    f = cv2.max(f, cv2.merge([d, d, d]))
    px0 = .03 + min(0, (i - 7) * .05)                 # celular acostado (paralelogramo claro) abajo a la izquierda
    if i >= 3:
        y = Y0 + .93 * U
        pts = np.array([[(px0 + .02) * W, y - .012 * U], [(px0 + .165) * W, y - .012 * U], [(px0 + .15) * W, y + .012 * U], [px0 * W, y + .012 * U]], np.int32)
        cv2.fillPoly(f, [pts], (236, 236, 236), cv2.LINE_AA)
        cv2.circle(f, (int((px0 + .045) * W), int(y - .003 * U)), int(.006 * U), (60, 60, 60), -1, cv2.LINE_AA)
    ch = s.get("chispa", 12)
    if i >= ch:
        a = i - ch
        fase = a / 6.0 if a < 6 else 1 + (a - 6) / 9.0 if a < 15 else 2.5
        fuego(f, (px0 + .085) * W, Y0 + .925 * U, s.get("fuego_h", .27) * U * (1 if a >= 15 else .8), fase, i)
    _textos(f, s, i)
    if s.get("dim"):
        dd = s["dim"]
        a = 1 - (1 - dd[2]) * min(1, max(0, (i - dd[0]) / float(dd[1])))
        if a < 1:
            f = cv2.convertScaleAbs(f, alpha=a, beta=16 * (1 - a))
    return f

# ----------------------------------------------------------------------------- transición y acabado
def vo_cortina(A, B, i, n, p, seed):
    """Cortina vertical seca: el plano nuevo (B) entra desde la izquierda; borde recto, sin desenfoque (2 cuadros en el original)."""
    W = A.shape[1]
    x = int(W * (i + 1) / float(n + 1))
    out = A.copy()
    out[:, :x] = B[:, :x]
    return out

_gr = {}
def vo_acabado(frame, p, i, s, R):
    """Acabado del original: suavizado leve (σ 1.1 al 30 %) y grano mínimo. `franja`: 1 = franja roja/azul de 1 px (video);
    viene apagada porque sube la saturación medida 4× sobre los planos en blanco y negro."""
    H, W = frame.shape[:2]
    f = cv2.addWeighted(frame, 1 - p.get("soft", .3), cv2.GaussianBlur(frame, (0, 0), 1.1), p.get("soft", .3), 0)
    fr = int(p.get("franja", 0))
    if fr:
        b, g, r = cv2.split(f)
        b, r = np.roll(b, -fr, 1), np.roll(r, fr, 1)
        b[:, -fr:] = b[:, -fr - 1:-fr]; r[:, :fr] = r[:, fr:fr + 1]     # sin envolver en los bordes
        f = cv2.merge([b, g, r])
    ga = p.get("grain", .012)
    if ga > 0:
        if (H, W) not in _gr:
            rng = np.random.default_rng(3)
            _gr[(H, W)] = [cv2.merge([rng.normal(128, 40, (H, W)).clip(0, 255).astype(np.uint8)] * 3) for _ in range(4)]
        f = cv2.addWeighted(f, 1, _gr[(H, W)][(i + s.get("_start", 0)) % 4], ga, -128 * ga)
    return f

SHOTS = {"vo_celular": vo_celular, "vo_luz": vo_luz, "vo_contador": vo_contador, "vo_titular": vo_titular, "vo_rollo": vo_rollo,
         "vo_camara": vo_camara, "vo_mesa": vo_mesa, "vo_estela": vo_estela, "vo_brazo": vo_brazo}
def _gfx_bloque(frame, g, lf, W, H, seed, R):
    _CTX[:] = list(_lienzo(W, H)) + [H]
    bloque(frame, g, lf)
GFX = {"vo_bloque": _gfx_bloque}
TRANS = {"vo_cortina": vo_cortina}
POST = {"vo_acabado": vo_acabado}
