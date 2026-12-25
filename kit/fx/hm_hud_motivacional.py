"""hm_ · Edit motivacional con marco HUD y palabras rojas (referencia Instagram De9p0GAKVAV, 16:9, 24 fps).

Escenas (SHOTS):
  hm_silueta      persona recortada (mate) sobre un fondo, con «eventos» por cuadro: relleno rojo/negro/blanco plano,
                  relleno con otro clip, palabra gótica negra encima; también silueta negra fija sobre cielo con estela y luna.
  hm_circulo      persona dentro de un disco de color (verde, blanco, amarillo, cian, rayado de gis) sobre planos técnicos
                  dibujados por código o sobre pizarra gris; la silueta va en negro, blanco, boceto o foto en blanco y negro.
  hm_hud          marco rectangular rojo de cámara (código de tiempo, REC, clip, tarjeta, formato, FPS) con el video adentro
                  y palabras rojas con resplandor que llegan volando desde cerca de la cámara y se asientan dentro y fuera.
  hm_calendario   calendario dibujado por código sobre pared roja con banda de luz, silueta y fuego real con clave de color.
  hm_rebanadas    rostro cortado en franjas horizontales ampliadas y desplazadas que se reacomodan hasta quedar normal.
  hm_tunel        túnel de cuadros/fotos con borde blanco que vuelan hacia la cámara alrededor de la cabeza (3D falso).
  hm_cara_codigo  rostro en blanco y negro con caja sobre los ojos y parpadeo a verde con renglones de código espejeado.
Transición (TRANS): hm_losetas (rejilla 3×3 con costuras; una loseta cambia por cuadro).
Todo en uint8 + OpenCV. Posiciones y tamaños en fracción del cuadro (x de 0 a 1 sobre el ancho, y y tamaños sobre el alto).
"""
import os, math
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
PE = globals().get("PE")
HERE = os.path.dirname(os.path.abspath(__file__))
FD = os.path.join(HERE, "..", "fonts")
FONTS = {
    "bold": ("Inter-var.ttf", 700), "black": ("Inter-var.ttf", 900), "reg": ("Inter-var.ttf", 450),
    "mont": ("Montserrat-Black.ttf", None), "montb": ("Montserrat-Bold.ttf", None), "montm": ("Montserrat-Medium.ttf", None),
    "gotica": ("hm/UnifrakturCook-Bold.ttf", None), "mono": ("hm/IBMPlexMono-Medium.ttf", None),
    "mano": ("ShadowsIntoLight.ttf", None),
}
_C = {}


# ----------------------------------------------------------------------------- utilerías
def _hex(h):
    h = h.lstrip("#")
    return (int(h[4:6], 16), int(h[2:4], 16), int(h[0:2], 16))


def _rng(seed):
    return np.random.default_rng(int(seed) & 0x7fffffff)


def _clamp(x, a=0.0, b=1.0):
    return a if x < a else b if x > b else x


def _eout(p):
    return 1 - (1 - _clamp(p)) ** 3


def _font(name, px):
    k = ("f", name, px)
    if k not in _C:
        p, wt = FONTS.get(name, (name, None))
        f = ImageFont.truetype(p if os.path.isabs(p) else os.path.join(FD, p), px)
        if wt:
            try:
                f.set_variation_by_axes([32 if px >= 32 else 14, wt])
            except Exception:
                pass
        _C[k] = f
    return _C[k]


def _tmask(text, name="bold", px=160, tr=-0.02):
    """Máscara uint8 ajustada de un texto en una línea (se dibuja una vez y luego se reescala)."""
    k = ("t", text, name, px, tr)
    if k not in _C:
        f = _font(name, px)
        xs, x = [], 0.0
        for ch in text:
            xs.append(x); x += f.getlength(ch) + tr * px
        asc, desc = f.getmetrics()
        im = Image.new("L", (int(x) + px, asc + desc + px // 2), 0)
        d = ImageDraw.Draw(im)
        for ch, cx in zip(text, xs):
            d.text((px // 4 + cx, px // 8), ch, font=f, fill=255)
        a = np.asarray(im)
        ys, xx = np.where(a > 8)
        _C[k] = a[ys.min():ys.max() + 1, xx.min():xx.max() + 1].copy() if len(ys) else np.zeros((2, 2), np.uint8)
    return _C[k]


def _paste(dst, m, cx, cy):
    """Pega la máscara m centrada en (cx, cy) con máximo."""
    h, w = m.shape[:2]; H, W = dst.shape[:2]
    x0, y0 = int(round(cx - w / 2)), int(round(cy - h / 2))
    a0, b0 = max(0, x0), max(0, y0); a1, b1 = min(W, x0 + w), min(H, y0 + h)
    if a1 > a0 and b1 > b0:
        r = dst[b0:b1, a0:a1]
        np.maximum(r, m[b0 - y0:b1 - y0, a0 - x0:a1 - x0], out=r)


def _word(dst, text, cx, cy, hpx, name="bold", tr=-0.02, blur=0.0, ref="x"):
    """Dibuja un texto en la máscara dst con alto de «x» ≈ hpx (alto de la caja del texto de referencia)."""
    m = _tmask(text, name, 160, tr)
    base = _tmask(ref if ref != "x" else "desire", name, 160, tr).shape[0] if ref else m.shape[0]
    k = hpx / max(base, 1)
    w, h = max(2, int(m.shape[1] * k)), max(2, int(m.shape[0] * k))
    if w > dst.shape[1] * 6:
        return
    mm = cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_LINEAR)
    if blur > 0.6:
        b = int(blur * 3) | 1
        mm = cv2.copyMakeBorder(mm, b, b, b, b, cv2.BORDER_CONSTANT, value=0)
        mm = cv2.GaussianBlur(mm, (0, 0), blur)
    _paste(dst, mm, cx, cy)


def _over(dst, src, m):
    """dst = dst*(1-m) + src*m; src puede ser un color BGR o una imagen."""
    if isinstance(src, (tuple, list)):
        src = np.full_like(dst, src)
    m3 = cv2.merge([m, m, m])
    return cv2.add(cv2.multiply(dst, cv2.bitwise_not(m3), scale=1 / 255), cv2.multiply(src, m3, scale=1 / 255))


def _glow(dst, m, color, r=18, k=1.0):
    """Suma un resplandor de color alrededor de la máscara (se calcula a 1/4 de resolución)."""
    H, W = m.shape
    s = cv2.resize(m, (max(W // 4, 2), max(H // 4, 2)), interpolation=cv2.INTER_AREA)
    s = cv2.GaussianBlur(s, (0, 0), max(r / 4, .8))
    s = cv2.resize(s, (W, H))
    return cv2.add(dst, cv2.multiply(np.full_like(dst, color), cv2.merge([s, s, s]), scale=k / 255))


def _tsrc(R, src, i, inn=0.0, speed=1.0):
    """Cuadro de una fuente con ida y vuelta (los clips son cortos: al acabarse regresan en lugar de congelarse)."""
    S = R.source(src)
    if getattr(S, "is_img", False):
        return S.frame(0)
    T = max((S.n - 2) / S.sfps, 1e-3)
    u = (inn + i / R.fps * speed) % (2 * T)
    return S.frame(u if u <= T else 2 * T - u)


def _cover(img, W, H, s=1.0, x=.5, y=.5, interp=cv2.INTER_LINEAR):
    """Llena W×H con la imagen (cover), escala extra s; (x, y) = punto de la fuente que queda al centro."""
    h, w = img.shape[:2]
    k = max(W / w, H / h) * s
    M = np.float32([[k, 0, W / 2 - x * w * k], [0, k, H / 2 - y * h * k]])
    return cv2.warpAffine(img, M, (W, H), flags=interp, borderMode=cv2.BORDER_REPLICATE)


def _persona(R, per, i, W, H):
    """Persona y su mate colocados en el cuadro. per: {src, matte, in, speed, h, x, y, flip}.
    h = alto de la fuente en fracción del alto del cuadro; (x, y) = dónde cae el centro de la fuente."""
    img = _tsrc(R, per["src"], i, per.get("in", 0), per.get("speed", 1))
    mt = _tsrc(R, per["matte"], i, per.get("in", 0), per.get("speed", 1))
    mt = mt[:, :, 1] if mt.ndim == 3 else mt
    if mt.shape[:2] != img.shape[:2]:            # el mate puede venir a otra resolución que el clip
        mt = cv2.resize(mt, (img.shape[1], img.shape[0]), interpolation=cv2.INTER_LINEAR)
    mt = cv2.threshold(mt, 96, 255, cv2.THRESH_BINARY)[1]
    n, lab, st, _ = cv2.connectedComponentsWithStats(mt)
    if n > 2:                                   # solo la figura más grande (quita manchas de otras personas)
        mt = np.where(lab == 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA])), 255, 0).astype(np.uint8)
    if per.get("zona"):                          # [x0, y0, x1, y1] de la fuente: fuera de ahí el mate se anula
        z = per["zona"]; hh, ww = mt.shape[:2]; mk = np.zeros_like(mt)
        mk[int(z[1] * hh):int(z[3] * hh), int(z[0] * ww):int(z[2] * ww)] = 255
        mt = cv2.bitwise_and(mt, mk)
    if per.get("flip"):
        img, mt = cv2.flip(img, 1), cv2.flip(mt, 1)
    sh, sw = img.shape[:2]
    if per.get("cover"):                         # misma colocación que un fondo «cover» con s, x, y (persona = su propio plano)
        k = max(W / sw, H / sh) * per.get("s", 1.0)
        M = np.float32([[k, 0, W / 2 - per.get("x", .5) * sw * k], [0, k, H / 2 - per.get("y", .5) * sh * k]])
    else:
        k = per.get("h", 1.0) * H / sh
        M = np.float32([[k, 0, per.get("x", .5) * W - sw * k / 2], [0, k, per.get("y", .5) * H - sh * k / 2]])
    im = cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    m = cv2.warpAffine(mt, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    m = cv2.GaussianBlur(m, (0, 0), max(H / 400, 1.0))
    m = cv2.multiply(cv2.subtract(m, 64), 2)                  # borde más firme (saturado, sin valor absoluto)
    return im, m


def _fondo(R, b, i, W, H):
    """Fondo: {src, in, speed, s, x, y, look, blur, gain} o {color}."""
    if not b or b.get("src") in (None, "black"):
        return np.full((H, W, 3), _hex((b or {}).get("color", "#000000")), np.uint8)
    img = _tsrc(R, b["src"], i, b.get("in", 0), b.get("speed", 1))
    s = b.get("s", 1.0)
    if isinstance(s, (list, tuple)):
        s = s[0] + (s[1] - s[0]) * _clamp(i / max(b.get("frames", 48), 1))
    f = _cover(img, W, H, s, b.get("x", .5), b.get("y", .5))
    if b.get("pre"):                             # ganancia antes del look (material oscuro)
        f = cv2.convertScaleAbs(f, alpha=b["pre"])
    if b.get("look"):
        f = PE.grade(f, b["look"])
    if b.get("blur"):
        f = cv2.GaussianBlur(f, (0, 0), b["blur"] * H)
    if b.get("gain"):
        f = cv2.convertScaleAbs(f, alpha=b["gain"])
    return f


# ----------------------------------------------------------------------------- 1 y 8 · silueta sobre cielo
def _estela(f, e, i, W, H):
    """Estela de avión (línea que se alarga) + luna creciente."""
    col = _hex(e.get("color", "#fff3e0"))
    x1 = e.get("x1", .78) + e.get("v", .0006) * i
    x0 = e.get("x0", .50) + e.get("v", .0006) * i * .4
    y = e.get("y", .16)
    lay = np.zeros((H, W), np.uint8)
    n = 24
    for j in range(n):                           # se adelgaza y se apaga hacia la cola
        a, b = x0 + (x1 - x0) * j / n, x0 + (x1 - x0) * (j + 1) / n
        cv2.line(lay, (int(a * W), int(y * H)), (int(b * W), int(y * H)), int(60 + 195 * (j / n) ** 1.5),
                 max(1, int(H * .004 * (1.6 - j / n))), cv2.LINE_AA)
    lay = cv2.GaussianBlur(lay, (0, 0), H * .0018)
    f = _over(f, col, lay)
    if e.get("luna", True):
        mx, my, r = int((x1 + e.get("luna_dx", .035)) * W), int((y - .004) * H), max(3, int(H * .011))
        mo = np.zeros((H, W), np.uint8)
        cv2.circle(mo, (mx, my), r, 255, -1, cv2.LINE_AA)
        cv2.circle(mo, (mx - int(r * .55), my - int(r * .2)), r, 0, -1, cv2.LINE_AA)
        f = _over(f, (240, 246, 250), mo)
    return f


def _cerros(W, H, y=.86, seed=3):
    k = ("cerros", W, H, y, seed)
    if k not in _C:
        r = _rng(seed)
        xs = np.linspace(0, W, 60)
        ys = y * H + np.cumsum(r.normal(0, H * .006, 60)) - H * .05 * np.exp(-((xs / W - .3) / .18) ** 2)
        m = np.zeros((H, W), np.uint8)
        cv2.fillPoly(m, [np.int32(np.vstack([np.column_stack([xs, ys]), [[W, H], [0, H]]]))], 255, cv2.LINE_AA)
        _C[k] = m
    return _C[k]


def hm_silueta(R, s, i, k):
    """Persona con mate sobre un fondo y relleno por eventos.
    s: fondo {...}, persona {src, matte, h, x, y, ...}, tono (0–1: cuánto se oscurece la persona en modo normal),
       eventos [[a, b, modo, extra]]: modo = normal | negro | blanco | color (extra "#hex") | clip (extra {src, ...}) |
       todo_blanco; palabra {t, font, size, x, y, color} se dibuja mientras dure el evento que lleve "palabra": true
       (5.º elemento) o siempre si palabra.siempre. eco (n copias fantasma), estela {...}, cerros (y del horizonte),
       fijo ("negro": silueta negra todo el plano)."""
    W, H = R.W, R.H
    f = _fondo(R, s.get("fondo"), i, W, H)
    if s.get("estela"):
        f = _estela(f, s["estela"], i, W, H)
    if s.get("cerros"):
        f = _over(f, (10, 6, 8), _cerros(W, H, s["cerros"]))
    per = s.get("persona")
    if not per:
        return f
    im, m = _persona(R, per, i, W, H)
    modo, extra, pal = s.get("fijo", "normal"), s.get("fijo_extra"), False
    for ev in s.get("eventos", []):
        if ev[0] <= i < ev[1]:
            modo, extra = ev[2], ev[3] if len(ev) > 3 else None
            pal = len(ev) > 4 and ev[4]
    if s.get("eco") and i < s["eco"].get("frames", 4):      # copias fantasma que se cierran sobre la figura
        e = s["eco"]; q = 1 - i / e.get("frames", 4)
        for j in (2, 1):
            dx = int(e.get("dx", -.05) * W * q * j)
            Mx = np.float32([[1, 0, dx], [0, 1, 0]])
            f = _over(f, cv2.warpAffine(im, Mx, (W, H)), cv2.convertScaleAbs(cv2.warpAffine(m, Mx, (W, H)), alpha=.38 * q))
    if modo == "todo_blanco":
        return np.full_like(f, 250)
    if modo == "normal":
        t = s.get("tono", .0)
        pim = im if not s.get("persona_look") else PE.grade(im, s["persona_look"])
        if t:
            pim = cv2.convertScaleAbs(pim, alpha=1 - t)
        f = _over(f, pim, m)
    elif modo == "negro":
        f = _over(f, (0, 0, 0), m)
    elif modo == "blanco":
        f = _over(f, (252, 250, 250), m)
    elif modo == "color":
        f = _over(f, _hex(extra or "#e63026"), m)
    elif modo == "clip":
        f = _over(f, _fondo(R, extra, i, W, H), m)
    p = s.get("palabra")
    if p and (pal or p.get("siempre")):
        tm = np.zeros((H, W), np.uint8)
        _word(tm, p["t"], p.get("x", .5) * W, p.get("y", .6) * H, p.get("size", .12) * H, p.get("font", "gotica"),
              p.get("tr", 0.0), ref=None)
        if p.get("recorta", True):
            tm = cv2.multiply(tm, m, scale=1 / 255)
        f = _over(f, _hex(p.get("color", "#000000")), tm)
    return f


# ----------------------------------------------------------------------------- 2 · círculo + planos técnicos
NOTAS = ["entrada", "datos", "modelo", "prueba 3", "salida", "ajustar", "capa 2", "error ↓", "repetir", "idea", "norte",
         "escala 1:50", "paso a paso", "practica", "versión 4", "sí funciona", "revisar", "pesos", "contexto", "medir"]


def _planos(W, H, seed=1, dens=1.0):
    """Planos y dibujos técnicos blancos sobre negro (isométricos, plantas, cotas, notas a mano). Una capa uint8."""
    k = ("planos", W, H, seed, dens)
    if k in _C:
        return _C[k]
    r = _rng(seed * 977 + 5)
    m = np.zeros((H, W), np.uint8)
    u = H / 1080.0
    th = max(1, int(round(1.6 * u)))

    def ln(a, b, v=235, t=None, wob=1.2):
        a = (int(a[0] + r.normal(0, wob * u)), int(a[1] + r.normal(0, wob * u)))
        b = (int(b[0] + r.normal(0, wob * u)), int(b[1] + r.normal(0, wob * u)))
        cv2.line(m, a, b, int(v), t or th, cv2.LINE_AA)

    def caja_iso(cx, cy, w, d, h):
        ax, ay = np.array([.87, .5]), np.array([-.87, .5])
        P = lambda x, y, z: (cx + ax[0] * x + ay[0] * y, cy + ax[1] * x + ay[1] * y - z)
        c = [P(0, 0, 0), P(w, 0, 0), P(w, d, 0), P(0, d, 0), P(0, 0, h), P(w, 0, h), P(w, d, h), P(0, d, h)]
        for a, b in ((1, 2), (2, 3), (4, 5), (5, 6), (6, 7), (7, 4), (1, 5), (2, 6), (3, 7)):
            ln(c[a], c[b]); ln(c[a], c[b], 150)
        for j in range(1, int(r.integers(3, 8))):                 # rayado / ventanas en una cara
            q = j / 8
            ln(P(w, d * q, 0), P(w, d * q, h), 140, 1)
        for j in range(1, 4):
            ln(P(w * j / 4, d, 0), P(w * j / 4, d, h * r.uniform(.4, 1)), 120, 1)

    def planta(x, y, w, h):
        cv2.rectangle(m, (int(x), int(y)), (int(x + w), int(y + h)), 240, th + 1, cv2.LINE_AA)
        for _ in range(int(r.integers(2, 5))):
            if r.random() < .5:
                xx = x + w * r.uniform(.25, .75); ln((xx, y), (xx, y + h * r.uniform(.4, 1)))
            else:
                yy = y + h * r.uniform(.25, .75); ln((x, yy), (x + w * r.uniform(.4, 1), yy))
        cx_, cy_ = int(x + w * r.uniform(.2, .8)), int(y + h)
        cv2.ellipse(m, (cx_, cy_), (int(w * .12), int(w * .12)), 0, 180, 270, 200, 1, cv2.LINE_AA)
        ln((x, y + h + 18 * u), (x + w, y + h + 18 * u), 170, 1)   # cota
        for xx in (x, x + w):
            ln((xx, y + h + 10 * u), (xx, y + h + 26 * u), 170, 1)

    def nota(x, y, px):
        t = NOTAS[int(r.integers(len(NOTAS)))]
        tm = _tmask(t, "mano", 96, 0.0)
        kk = px / 96
        tm = cv2.resize(tm, (max(2, int(tm.shape[1] * kk)), max(2, int(tm.shape[0] * kk))), interpolation=cv2.INTER_AREA)
        _paste(m, cv2.convertScaleAbs(tm, alpha=.92), x, y)
        if r.random() < .4:
            ln((x - tm.shape[1] / 2, y + px * .6), (x + tm.shape[1] / 2, y + px * .6), 200, 1)

    n = int(9 * dens)
    for _ in range(n):
        caja_iso(r.uniform(0, W), r.uniform(0, H), *(r.uniform(60, 240, 3) * u))
    for _ in range(int(7 * dens)):
        planta(r.uniform(0, W * .9), r.uniform(0, H * .9), r.uniform(90, 300) * u, r.uniform(80, 220) * u)
    for _ in range(int(46 * dens)):
        nota(r.uniform(0, W), r.uniform(0, H), r.uniform(26, 54) * u)
    for _ in range(int(10 * dens)):                               # círculos con letra y flechas
        c = (int(r.uniform(0, W)), int(r.uniform(0, H))); rr = int(r.uniform(14, 34) * u)
        cv2.circle(m, c, rr, 220, th, cv2.LINE_AA)
        ln(c, (c[0] + r.uniform(-140, 140) * u, c[1] + r.uniform(-90, 90) * u), 180, 1)
    for _ in range(int(8 * dens)):                                # cuadrículas pequeñas
        x, y, c = r.uniform(0, W), r.uniform(0, H), r.uniform(10, 18) * u
        for j in range(4):
            ln((x, y + j * c), (x + 3 * c, y + j * c), 200, 1, .5); ln((x + j * c, y), (x + j * c, y + 3 * c), 200, 1, .5)
    m = cv2.addWeighted(m, .8, cv2.GaussianBlur(m, (0, 0), 1.2 * u), .5, 0)
    _C[k] = m
    return m


def _pizarra(W, H, seed=2):
    k = ("pizarra", W, H, seed)
    if k not in _C:
        r = _rng(seed)
        n = r.integers(0, 255, (H // 24 + 2, W // 24 + 2), dtype=np.uint8)
        n = cv2.GaussianBlur(cv2.resize(n, (W, H), interpolation=cv2.INTER_CUBIC), (0, 0), 9)
        g = cv2.convertScaleAbs(n, alpha=.16, beta=28)
        fino = r.integers(0, 14, (H, W), dtype=np.uint8)
        g = cv2.add(g, fino)
        _C[k] = cv2.merge([cv2.add(g, 6), cv2.add(g, 3), g])       # gris azulado
    return _C[k]


def _rayado(W, H, seed=4):
    """Trama de gis: trazos casi paralelos en dos ángulos."""
    k = ("rayado", W, H, seed)
    if k not in _C:
        r = _rng(seed); m = np.zeros((H, W), np.uint8); u = H / 1080
        for ang, n in ((-58, 190), (22, 110)):
            a = math.radians(ang + 0.0)
            for _ in range(n):
                cx, cy, L = r.uniform(0, W), r.uniform(0, H), r.uniform(120, 520) * u
                aa = a + r.normal(0, .05)
                cv2.line(m, (int(cx - math.cos(aa) * L), int(cy - math.sin(aa) * L)),
                         (int(cx + math.cos(aa) * L), int(cy + math.sin(aa) * L)), int(r.uniform(150, 255)),
                         max(1, int(r.uniform(1, 3.4) * u)), cv2.LINE_AA)
        _C[k] = m
    return _C[k]


def hm_circulo(R, s, i, k):
    """Persona dentro de un disco de color.
    s: fondo "planos" | "pizarra" | "blanco" | "negro", semilla, deriva (px/cuadro del fondo, fracción),
       disco {color, r, x, y, estilo "liso"|"rayado", suave}, persona {...}, relleno "negro" | "blanco" | "gris" | "boceto"
       | "bn" | "fondo", contorno (true), tiembla (px de temblor por cuadro)."""
    W, H = R.W, R.H
    fondo = s.get("fondo", "planos")
    if fondo == "planos":
        pl = _planos(W, H, s.get("semilla", 1), s.get("dens", 1.0))
        d = s.get("deriva", .0015)
        Mx = np.float32([[1 + d * i * .6, 0, -d * i * W], [0, 1 + d * i * .6, -d * i * H * .3]])
        pl = cv2.warpAffine(pl, Mx, (W, H), borderMode=cv2.BORDER_REFLECT)
        f = cv2.merge([pl, pl, pl])
    elif fondo == "pizarra":
        f = _pizarra(W, H, s.get("semilla", 2)).copy()
    elif fondo == "blanco":
        f = np.full((H, W, 3), (250, 246, 240), np.uint8)
    else:
        f = np.zeros((H, W, 3), np.uint8)
    dsc = s.get("disco")
    jx = jy = 0
    if s.get("tiembla"):
        r = _rng(k * 131 + i); jx, jy = r.normal(0, s["tiembla"] * H, 2)
    dm = None
    if dsc:
        dm = np.zeros((H, W), np.uint8)
        cv2.circle(dm, (int(dsc.get("x", .49) * W + jx), int(dsc.get("y", .55) * H + jy)), int(dsc.get("r", .37) * H), 255, -1, cv2.LINE_AA)
        if dsc.get("estilo") == "rayado":
            ry = _rayado(W, H, 4 + (i // 2) % 3)                 # la trama hierve cada 2 cuadros
            borde = cv2.morphologyEx(dm, cv2.MORPH_GRADIENT, np.ones((5, 5), np.uint8))
            dm = cv2.max(cv2.multiply(dm, ry, scale=1 / 255), borde)
        elif dsc.get("suave", .012):
            dm = cv2.GaussianBlur(dm, (0, 0), dsc.get("suave", .012) * H)
        col = _hex(dsc.get("color", "#46cf85"))
        if dsc.get("estilo") != "rayado" and fondo == "planos":   # los planos se asoman un poco sobre el disco
            f = cv2.convertScaleAbs(f, alpha=1.0)
            base = _over(f, col, dm)
            f = cv2.addWeighted(base, 1.0, cv2.multiply(f, cv2.merge([dm, dm, dm]), scale=.28 / 255), 1.0, 0)
        else:
            f = _over(f, col, dm)
    per = s.get("persona")
    if per:
        im, m = _persona(R, per, i, W, H)
        rel = s.get("relleno", "negro")
        if rel == "negro":
            f = _over(f, (0, 0, 0), m)
        elif rel == "blanco":
            f = _over(f, (252, 250, 248), m)
        elif rel == "gris":
            f = _over(f, (62, 58, 56), m)
        elif rel == "fondo":
            f = _over(f, _pizarra(W, H, s.get("semilla", 2)), m)
        elif rel == "bn":
            g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
            g = cv2.convertScaleAbs(g, alpha=1.25, beta=-18)
            f = _over(f, cv2.merge([g, g, g]), m)
        elif rel == "boceto":                                   # dibujo técnico dentro de la silueta
            pl = _planos(W, H, s.get("semilla_boceto", 7), 1.5)
            g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
            ed = cv2.Canny(cv2.GaussianBlur(g, (0, 0), 2), 30, 80)
            ed = cv2.dilate(ed, np.ones((2, 2), np.uint8))
            inner = cv2.max(pl, ed)
            f = _over(f, cv2.merge([inner, inner, inner]), m)
        if s.get("contorno", rel in ("boceto", "negro", "fondo")):
            ed = cv2.morphologyEx(cv2.threshold(m, 127, 255, cv2.THRESH_BINARY)[1], cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8))
            ed = cv2.GaussianBlur(ed, (0, 0), .8)
            if rel == "negro" and dm is not None:              # el contorno solo se ve fuera del disco
                ed = cv2.multiply(ed, cv2.bitwise_not(cv2.threshold(dm, 60, 255, cv2.THRESH_BINARY)[1]), scale=1 / 255)
            f = _over(f, (245, 245, 245), cv2.convertScaleAbs(ed, alpha=1.6))
    return f


# ----------------------------------------------------------------------------- 3 · marco HUD + palabras rojas
def _ancho_marco(s, i):
    """Ancho del marco (fracción del ancho del cuadro): llega grande y se asienta con caída exponencial."""
    w0, w1 = s.get("ancho", [.7676, .6213])
    ni = s.get("intro", 16) + 3
    wi = s.get("ancho_intro", w0 + .035)
    if i < ni:
        return wi + (w0 - wi) * i / ni
    q = (i - ni)
    return w1 + (w0 - w1) * math.exp(-q / s.get("tau", 29.0)) * _clamp(1 - q / s.get("asienta", 82.0)) ** .5


def hm_hud(R, s, i, k):
    """Marco rojo de cámara con el video adentro, etiquetas mono y palabras rojas que vuelan desde cerca de la cámara.
    s: interior {src, in, speed, look, s, x, y}, ancho [inicio, final], aspecto (ancho/alto del marco, 1.78), centro [x, y],
       color_marco, color (palabras), font, palabras [{t, x, y, size, in, m0, tau, font}], destellos [[cuadro, índice, dur]],
       etiquetas {tc, rec, clip, tarjeta [a, b], formato, vivo}, intro (cuadros de entrada con parpadeo),
       zoom (cuadros finales en los que el marco crece hasta salirse), zoom_foco [x, y] dentro del video,
       apaga (cuadros finales en los que la cámara se apaga: la imagen se aplasta en una línea de luz y desaparece)."""
    W, H = R.W, R.H
    dur = s["dur"]
    nz = s.get("zoom", 0)
    cx, cy = s.get("centro", [.501, .495])
    asp = s.get("aspecto", 1.78)
    wf = _ancho_marco(s, i)
    Z = 1.0
    zi = i - (dur - nz)
    if nz and zi >= 0:                                           # empuje final: el marco crece hasta salirse
        q = (zi + 1) / nz
        Z = math.exp(s.get("zoom_k", 2.6) * q ** 2.2)
        fx_, fy_ = s.get("zoom_foco", [.66, .42])
        e = _clamp((Z - 1) / 2.0)
        cx = cx + (.5 - (fx_ - .5) * wf * Z - cx) * e
        cy = cy + (.5 - (fy_ - .5) * wf * Z * W / asp / H - cy) * e
    rw = wf * Z * W
    rh = rw / asp
    x0, y0 = cx * W - rw / 2, cy * H - rh / 2
    f = np.zeros((H, W, 3), np.uint8)
    # --- video dentro del marco
    inn = s.get("interior", {})
    ib = _fondo(R, inn, i, max(8, int(min(rw, W * 2.5) / (2 if rw > W * 1.2 else 1))), max(8, int(min(rh, W * 2.5 / asp) / (2 if rw > W * 1.2 else 1))))
    M = np.float32([[rw / ib.shape[1], 0, x0], [0, rh / ib.shape[0], y0]])
    cv2.warpAffine(ib, M, (W, H), dst=f, flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    intro = s.get("intro", 16)
    hud_on = not (nz and zi >= 0)
    colm = _hex(s.get("color_marco", "#c93311"))
    if hud_on or Z < 1.25:
        t = max(2, int(round(H * .0024)))
        cv2.rectangle(f, (int(x0), int(y0)), (int(x0 + rw), int(y0 + rh)), colm, t, cv2.LINE_AA)
    if not hud_on:
        if Z > 1.5:
            f = PE.zoom_blur(f, min(.05 * Z, .35), 6, s.get("zoom_foco", [.66, .42])[0], s.get("zoom_foco", [.66, .42])[1])
        return f
    # --- etiquetas de cámara (blancas, pequeñas, ancladas al marco)
    et = s.get("etiquetas", {})
    lab = np.zeros((H, W), np.uint8)
    ph = s.get("etq_size", .028) * H * (wf / s.get("ancho", [.77, .6213])[1]) ** .5
    ph = min(ph, .031 * rw)                                      # los rótulos siguen al marco: no crecen más que él (9:16)
    fn = s.get("etq_font", "reg")
    seg = i / R.fps

    def L(t, x, y, anchor="l", kk=1.0):
        m = _tmask(t, fn, 96, 0.01)
        sc = ph * kk / _tmask("0", fn, 96, 0.01).shape[0]
        mm = cv2.resize(m, (max(2, int(m.shape[1] * sc)), max(2, int(m.shape[0] * sc))), interpolation=cv2.INTER_AREA)
        _paste(lab, mm, x + (mm.shape[1] / 2 if anchor == "l" else 0), y)
        return mm.shape[1]
    if et is not None:
        base = et.get("tc", [3, 57, 54, 0])
        tot = base[0] * 3600 * 24 + base[1] * 60 * 24 + base[2] * 24 + base[3] + int(i * et.get("tc_vel", 5.3))
        tc = "%02d:%02d:%02d:%02d" % (tot // 86400, tot // 1440 % 60, tot // 24 % 60, tot % 24)
        lx = x0 + .028 * rw
        L(tc, lx, y0 - 4.9 * ph)
        rs = et.get("rec", 27) + int(seg * et.get("rec_vel", 1.4))
        L("%02d:%02d:%02d" % (rs // 3600, rs // 60 % 60, rs % 60), lx + 1.3 * ph, y0 - 3.37 * ph)
        L(et.get("clip", "CLASE 07"), x0 + .028 * rw, y0 + rh + 1.63 * ph)
        tj = et.get("tarjeta", ["25", "min"])
        ix, iy = int(x0 + .036 * rw), int(y0 + rh + 3.2 * ph)
        cv2.rectangle(lab, (ix, iy), (ix + int(ph * .7), iy + int(ph * 1.1)), 255, max(1, int(ph * .09)), cv2.LINE_AA)
        L(tj[0], ix + 1.5 * ph, y0 + rh + 3.4 * ph); L(tj[1], ix + 1.6 * ph, y0 + rh + 4.55 * ph, kk=.9)
        L(et.get("formato", "IA · 4K"), x0 + .652 * rw, y0 + rh + 3.4 * ph)
        r = _rng(1000 + i // 9)
        L(et.get("vivo", "Vista en vivo:"), x0 + .872 * rw, y0 + rh + 3.4 * ph)
        L("%.1f FPS" % (r.choice([12, 13, 15, 17, 17, 17, 20])), x0 + .874 * rw, y0 + rh + 4.6 * ph)
    f = _over(f, (238, 238, 240), lab)
    if et is not None:                                           # punto rojo de grabación
        cv2.circle(f, (int(x0 + .028 * rw + .45 * ph), int(y0 - 3.37 * ph)), max(2, int(ph * .36)), (40, 44, 225), -1, cv2.LINE_AA)
    # --- palabras
    col = _hex(s.get("color", "#ff1f1f"))
    red = np.zeros((H, W), np.uint8)
    wht = np.zeros((H, W), np.uint8)
    flashes = {}
    for d in s.get("destellos", []):
        if d[0] <= i < d[0] + (d[2] if len(d) > 2 else 2):
            flashes[d[1]] = True
    zc = s.get("fuga", [.5, .5])
    kw = wf / s.get("ancho", [.77, .6213])[1]                    # las palabras acompañan el encogimiento del marco
    for j, w in enumerate(s.get("palabras", [])):
        t0 = w.get("in", 0)
        if i < t0:
            continue
        q = i - max(t0, w.get("sale", t0))                         # «sale»: cuadro en que empieza a viajar (por defecto, al aparecer)
        if w.get("desde"):                                       # viaje medido: de (x, y, tamaño) inicial al final
            d0 = w["desde"]; e = _eout(q / max(w.get("viaje", 40), 1)) if w.get("curva", "out") == "out" else _clamp(q / max(w.get("viaje", 40), 1)) ** 2 * (3 - 2 * _clamp(q / max(w.get("viaje", 40), 1)))
            sz = d0[2] * (w.get("size", .03) / d0[2]) ** e       # el tamaño se interpola en escala logarítmica
            m = sz / w.get("size", .03)
            px, py, hp = (d0[0] + (w["x"] - d0[0]) * e) * W, (d0[1] + (w["y"] - d0[1]) * e) * H, sz * H
        else:                                                    # vuelo en z: llega enorme desde fuera y cae a su sitio
            m = 1 + (w.get("m0", 4.0) - 1) * math.exp(-q / w.get("tau", 9.0))
            if q > w.get("tau", 9.0) * 6:
                m = 1.0
            m *= 1 + (kw - 1) * w.get("z", 1.0)
            px = (zc[0] + (w["x"] - zc[0]) * m) * W
            py = (zc[1] + (w["y"] - zc[1]) * m) * H
            hp = w.get("size", .03) * H * m
        bl = max(0.0, (m - 1.25)) * H * .004 * w.get("blur", 1.0)
        _word(wht if j in flashes else red, w["t"], px, py, hp, w.get("font", s.get("font", "bold")), w.get("tr", -0.02), blur=bl,
              ref=s.get("ref", "x"))
    u = H / 1080
    f = _glow(f, red, col, 26 * u, .55)
    f = _glow(f, red, col, 7 * u, .9)
    f = _over(f, col, red)
    if wht.any():
        f = _glow(f, wht, (235, 235, 255), 22 * u, 1.3)
        f = _over(f, (255, 255, 255), wht)
    # --- entrada con parpadeo, polvo y abombado
    if i < intro:
        r = _rng(77 + i)
        pat = s.get("intro_patron", [.35, .8, .85, .6, .75, .45, .5, .95, .8, .55, .6, .7, .8, .55, .35, .06])
        a = pat[min(i, len(pat) - 1)]
        dust = np.zeros((H // 4, W // 4), np.uint8)
        for _ in range(70):
            cv2.circle(dust, (int(r.uniform(0, W / 4)), int(r.uniform(0, H / 4))), int(r.uniform(1, 4)), int(r.uniform(40, 200)), -1)
        dust = cv2.resize(cv2.GaussianBlur(dust, (0, 0), 1.6), (W, H))
        f = cv2.add(f, cv2.merge([dust, cv2.convertScaleAbs(dust, alpha=.85), cv2.convertScaleAbs(dust, alpha=.8)]))
        if i in s.get("intro_lente", (5, 6, 12)):
            f = PE.barrel(f, .22)
        if i % 5 == 2:                                           # palabras lavadas hacia rosa
            f = cv2.addWeighted(f, .8, cv2.GaussianBlur(f, (0, 0), 6 * u), .5, 0)
        f = cv2.convertScaleAbs(f, alpha=a)
    elif i == intro and intro:                                    # un cuadro fantasma desenfocado y luego limpio
        f = cv2.addWeighted(f, .75, cv2.GaussianBlur(f, (0, 0), 9 * u), .6, 0)
    na = s.get("apaga", 0)
    if na and i >= dur - na:                                      # la cámara se apaga
        q = (i - (dur - na) + 1) / na
        ky, kx = max((1 - q) ** 3, .0025), (1.0 if q < .6 else max(1 - ((q - .6) / .4) ** 2, 0))
        if kx <= 0.01:
            return np.zeros_like(f)
        M = np.float32([[kx, 0, cx * W * (1 - kx)], [0, ky, cy * H * (1 - ky)]])
        f = cv2.warpAffine(cv2.convertScaleAbs(f, alpha=1 + 2.6 * q), M, (W, H), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_CONSTANT)
        if q > .45:                                               # lo que queda es una línea de luz
            L_ = int(rw / 2 * kx)
            cv2.line(f, (int(cx * W) - L_, int(cy * H)), (int(cx * W) + L_, int(cy * H)), (255, 244, 236), max(2, int(3 * u)), cv2.LINE_AA)
        f = cv2.add(f, cv2.resize(cv2.GaussianBlur(cv2.resize(f, (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), 6 * u), (W, H)))
    return f


def hm_palabras(frame, g, lf, W, H, seed, R):
    """Gráfico: las mismas palabras rojas con resplandor sobre cualquier toma, chicas y con aire.
    {"type": "hm_palabras", "start": 0, "dur": 40, "palabras": [{"t": "otra vez", "x": .2, "y": .5, "size": .045, "in": 0, "out": 30}],
     "color": "#ff1f1f", "font": "bold"}. Cada palabra entra con un cuadro fantasma, dos en blanco y se queda roja; sale por corte."""
    col = _hex(g.get("color", "#ff1f1f"))
    red, wht = np.zeros((H, W), np.uint8), np.zeros((H, W), np.uint8)
    for w in g.get("palabras", []):
        q = lf - w.get("in", 0)
        if q < 0 or lf >= w.get("out", 10 ** 9):
            continue
        fijo = w.get("fijo")                                      # ya estaba ahí: sin destello (primer cuadro del video)
        capa = wht if (q in (1, 2) and not fijo) else red
        _word(capa, w["t"], w["x"] * W, w["y"] * H, w.get("size", .045) * H, w.get("font", g.get("font", "bold")), w.get("tr", -0.02),
              blur=(H * .009 if q == 0 and not fijo else 0), ref=g.get("ref", "x"))
    u = min(W, H) / 1080
    f = frame
    if red.any():
        f = _glow(f, red, col, 26 * u, .5); f = _glow(f, red, col, 7 * u, .8); f = _over(f, col, red)
    if wht.any():
        f = _glow(f, wht, (235, 235, 255), 22 * u, 1.2); f = _over(f, (255, 255, 255), wht)
    frame[:] = f


# ----------------------------------------------------------------------------- 4 · calendario + fuego
def _calendario(w, h, c):
    k = ("cal", w, h, str(sorted(c.items())))
    if k not in _C:
        im = np.full((h, w, 3), _hex(c.get("papel", "#e9d8cf")), np.uint8)
        tm = np.zeros((h, w), np.uint8)
        fn = c.get("font", "bold")
        dias = c.get("dias", "L M M J V S D").split()
        _word(tm, c.get("titulo", "2026 · diciembre"), w * .5, h * .045, h * .022, "reg", 0.0, ref=None)
        cw = w / 7.6
        for j, d in enumerate(dias):
            _word(tm, d, w * .07 + cw * (j + .5), h * .16, h * .062, fn, 0.0, ref=None)
        first, n = c.get("inicio", 1), c.get("n", 31)             # columna del día 1 (0 = lunes)
        for d in range(1, n + 1):
            p = first + d - 1
            _word(tm, str(d), w * .07 + cw * (p % 7 + .5), h * (.30 + .135 * (p // 7)), h * .085, fn, -0.05, ref=None)
        _C[k] = _over(im, _hex(c.get("tinta", "#2a1512")), tm)
    return _C[k]


def _clave_fuego(fr):
    """Máscara de llama: rojo alto y bien por encima del azul."""
    b, g, r = cv2.split(fr)
    m = cv2.subtract(r, b)
    m = cv2.multiply(m, cv2.threshold(r, 185, 255, cv2.THRESH_BINARY)[1], scale=1 / 255)
    m = cv2.multiply(m, cv2.threshold(g, 85, 255, cv2.THRESH_BINARY)[1], scale=1 / 255)   # fuera el suelo pardo
    return cv2.multiply(cv2.subtract(cv2.GaussianBlur(m, (0, 0), 1.5), 70), 3.5)


def _chispas(f, i, W, H, n, seed, ox=.5, oy=.6, col=(60, 150, 255)):
    r = _rng(seed)
    P = r.uniform(0, 1, (n, 5))
    lay = np.zeros((H, W, 3), np.uint8)
    for a, b, v, ph, sz in P:
        life = ((i / 40.0) * (0.6 + v) + ph) % 1.0
        x = ox + (a - .35) * .55 * life + .03 * math.sin(life * 9 + ph * 6)
        y = oy - life * (.35 + .5 * b)
        c = tuple(int(cc * (1 - life) ** 1.2) for cc in col)
        cv2.circle(lay, (int(x * W), int(y * H)), max(1, int(H * .0022 * (1 + sz))), c, -1, cv2.LINE_AA)
    return cv2.add(f, cv2.add(lay, cv2.GaussianBlur(lay, (0, 0), H * .004)))


def _llama(i, w, h, seed=5, viento=.35):
    """Llama por código (ruido que sube + forma de gota inclinada por el viento). Devuelve BGR y máscara a w×h."""
    k = ("ruido_llama", seed)
    if k not in _C:
        r = _rng(seed)
        a = cv2.resize(r.integers(0, 255, (24, 24), dtype=np.uint8), (192, 192), interpolation=cv2.INTER_CUBIC)
        b = cv2.resize(r.integers(0, 255, (64, 64), dtype=np.uint8), (192, 192), interpolation=cv2.INTER_CUBIC)
        _C[k] = cv2.addWeighted(a, .65, b, .35, 0)
        yy, xx = np.mgrid[0:96, 0:96].astype(np.float32)
        y = 1 - yy / 95.0; x = (xx / 95.0) * 2 - 1
        _C[("geo_llama",)] = (x, y)
        _C[("lut_llama",)] = PE.build_lut([(0, "#000000"), (.25, "#7a1200"), (.5, "#ff5a00"), (.75, "#ffc21a"), (1, "#fff6d0")])
    n = _C[k]; x, y = _C[("geo_llama",)]
    n = np.roll(np.roll(n, int(i * 9), 0), int(-i * 3), 1)[:96, :96].astype(np.float32) / 255
    n2 = np.roll(_C[k], int(i * 15), 0)[48:144, 60:156].astype(np.float32) / 255
    xc = x - viento * y ** 1.3 - .10 * np.sin(y * 7 + i * .9) * y
    ancho = .95 * (1 - y) ** .6 + .10
    base = 1 - np.abs(xc) / ancho
    v = np.clip(base * 1.5 + (n - .5) * 1.5 * (y + .25) + (n2 - .5) * .7, 0, 1) * np.clip((1 - y) * 3.2, 0, 1) * np.clip(y * 12, 0, 1) ** .3
    v8 = cv2.GaussianBlur((np.clip(v, 0, 1) * 255).astype(np.uint8), (0, 0), 1.0)
    v8 = cv2.resize(v8, (w, h), interpolation=cv2.INTER_CUBIC)
    return cv2.LUT(cv2.merge([v8, v8, v8]), _C[("lut_llama",)]), cv2.multiply(cv2.subtract(v8, 40), 2.2)


def hm_calendario(R, s, i, k):
    """Calendario por código sobre pared roja, banda de luz horizontal, silueta y fuego real con clave de color.
    s: pared "#hex", cal {x, y, w, h, dias, inicio, n, titulo, papel, tinta}, banda {y, h, a},
       persona {...} (silueta negra), llama {x, y (base), w, h, viento} (llama por código), fuego {src, in, speed, x, y, h, flip}
       (fuego real con clave de color, opcional), chispas n."""
    W, H = R.W, R.H
    pared = _hex(s.get("pared", "#7a0f0c"))
    kk = ("pared", W, H, pared)
    if kk not in _C:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        v = np.clip(1.15 - (((xx / W - .5) / .62) ** 2 + ((yy / H - .42) / .7) ** 2), .12, 1)
        _C[kk] = cv2.merge([(v * c).astype(np.uint8) for c in pared])
    f = _C[kk].copy()
    c = s.get("cal", {})
    cw, ch = int(c.get("w", .37) * W), int(c.get("h", .50) * H)
    cal = _calendario(cw, ch, {a: b for a, b in c.items() if a not in ("x", "y", "w", "h")})
    cal = cv2.multiply(cal, np.full_like(cal, _hex(s.get("tinte", "#ffb4a0"))), scale=1 / 255)
    x0, y0 = int(c.get("x", .52) * W - cw / 2), int(c.get("y", .30) * H - ch / 2)
    f[max(y0, 0):y0 + ch, x0:x0 + cw] = cal[max(-y0, 0):]
    b = s.get("banda", {})
    if b is not None:                                            # fuga de luz horizontal
        bm = np.zeros((H, W), np.uint8)
        by, bh = b.get("y", .33), b.get("h", .028)
        cv2.ellipse(bm, (int(W * .52), int(by * H)), (int(W * b.get("w", .34)), int(bh * H)), 0, 0, 360, 255, -1, cv2.LINE_AA)
        bm = cv2.GaussianBlur(bm, (0, 0), H * .012)
        f = cv2.add(f, cv2.multiply(np.full_like(f, (225, 215, 255)), cv2.merge([bm, bm, bm]), scale=b.get("a", .55) / 255))
    per = s.get("persona")
    if per:
        im, m = _persona(R, per, i, W, H)
        f = _over(f, (6, 4, 10), m)
        ed = cv2.morphologyEx(m, cv2.MORPH_GRADIENT, np.ones((7, 7), np.uint8))   # canto encendido
        f = cv2.add(f, cv2.multiply(np.full_like(f, (40, 120, 255)), cv2.merge([ed, ed, ed]), scale=.5 / 255))
    fu = s.get("fuego")
    if fu:
        fr = _tsrc(R, fu["src"], i, fu.get("in", 0), fu.get("speed", 1))
        if fu.get("flip"):
            fr = cv2.flip(fr, 1)
        fm = _clave_fuego(fr)
        sh, sw = fr.shape[:2]
        kf_ = fu.get("h", .7) * H / sh
        M = np.float32([[kf_, 0, fu.get("x", .52) * W - sw * kf_ / 2], [0, kf_, fu.get("y", .62) * H - sh * kf_ / 2]])
        frw = cv2.warpAffine(fr, M, (W, H)); fmw = cv2.warpAffine(fm, M, (W, H))
        vy = np.zeros((H, W), np.uint8)                          # la llama se desvanece hacia los bordes del clip
        cv2.ellipse(vy, (int(fu.get("x", .52) * W), int(fu.get("y", .62) * H)), (int(sw * kf_ * .36), int(sh * kf_ * .40)), 0, 0, 360, 255, -1)
        vy = cv2.GaussianBlur(vy, (0, 0), H * .05)
        fmw = cv2.multiply(fmw, vy, scale=1 / 255)
        f = _glow(f, fmw, (30, 110, 255), H * .03, .6)
        f = _over(f, cv2.convertScaleAbs(frw, alpha=1.25, beta=10), fmw)
    ll = s.get("llama")
    if ll:                                                       # llama por código pegada a la silueta
        lw, lh = int(ll.get("w", .30) * H), int(ll.get("h", .42) * H)
        lim, lm = _llama(i, lw, lh, ll.get("semilla", 5), ll.get("viento", .35))
        x0_, y0_ = int(ll.get("x", .5) * W - lw / 2), int(ll.get("y", .5) * H - lh)
        a0, b0, a1, b1 = max(x0_, 0), max(y0_, 0), min(x0_ + lw, W), min(y0_ + lh, H)
        if a1 > a0 and b1 > b0:
            full = np.zeros((H, W), np.uint8); full[b0:b1, a0:a1] = lm[b0 - y0_:b1 - y0_, a0 - x0_:a1 - x0_]
            f = _glow(f, full, (20, 90, 255), H * .035, .55)
            roi = f[b0:b1, a0:a1]
            f[b0:b1, a0:a1] = _over(roi, lim[b0 - y0_:b1 - y0_, a0 - x0_:a1 - x0_], lm[b0 - y0_:b1 - y0_, a0 - x0_:a1 - x0_])
    if s.get("chispas", 40):
        f = _chispas(f, i, W, H, s.get("chispas", 40), 31 + k, s.get("fuego", {}).get("x", .52) + .05, s.get("fuego", {}).get("y", .62) - .05)
    return f


# ----------------------------------------------------------------------------- 5 · rostro en rebanadas
REBANADAS = [   # [y0, y1, x0, x1, zoom0, dx0, dy0, ganancia0, inicio, fin]  (medidas del original, cuadros 404–470)
    [.00, 1.0, .00, .50, 6.0, .30, .10, 1.9, 0, 2],
    [.00, .26, .50, 1.0, 3.0, -.06, -.02, 1.3, 0, 22],
    [.00, .13, .00, .53, 5.2, .10, -.07, 2.2, 2, 26],
    [.13, .68, .00, .50, 3.1, .18, .03, 1.7, 1, 34],
    [.13, .34, .50, 1.0, 2.6, -.02, -.01, 1.25, 2, 40],
    [.68, 1.0, .00, 1.0, 2.9, .00, .12, 1.3, 2, 18],
    [.62, .80, .17, .83, 2.4, .00, .10, 1.9, 9, 30],
    [.50, .57, .42, .62, 1.0, .06, .0, 1.9, 40, 50],
    [.42, .47, .50, .82, 1.0, .10, .0, 1.6, 46, 56],
    [.06, .20, .16, .55, 1.0, .16, .0, 1.5, 60, 70],
]


def hm_rebanadas(R, s, i, k):
    """Rostro cortado en franjas: cada franja muestra el mismo plano ampliado y corrido, y se reacomoda hasta quedar normal.
    s: base {src, in, speed, s, x, y, look, gain}, foco [x, y] (centro del rostro en el cuadro), rebanadas [[...]] (ver REBANADAS),
       fantasma (texto tenue de fondo, p. ej. números de calendario)."""
    W, H = R.W, R.H
    base = _fondo(R, s.get("base"), i, W, H)
    f = base.copy()
    i = i - s.get("desfase", 0)                                 # cuadros que se come la transición de entrada
    if s.get("oscuro", .0):
        f = cv2.convertScaleAbs(f, alpha=1 - s["oscuro"])
    fx_, fy_ = s.get("foco", [.5, .38])
    for y0, y1, x0, x1, z0, dx0, dy0, g0, a, b in s.get("rebanadas", REBANADAS):
        if not (a <= i < b):
            continue
        p = (i - a) / max(b - a - 1, 1)
        e = 1 - (1 - p) ** 2.2                                   # frena al llegar
        z = 1 + (z0 - 1) * (1 - e) if z0 > 1 else 1.0
        dx, dy = dx0 * (1 - e), dy0 * (1 - e)
        g = 1 + (g0 - 1) * (1 - e * .6)
        M = np.float32([[z, 0, fx_ * W * (1 - z) + dx * W], [0, z, fy_ * H * (1 - z) + dy * H]])
        X0, X1, Y0, Y1 = int(x0 * W), int(x1 * W), int(y0 * H), int(y1 * H)
        Mi = M.copy(); Mi[0, 2] -= X0; Mi[1, 2] -= Y0
        part = cv2.warpAffine(base, Mi, (X1 - X0, Y1 - Y0), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        if z > 2.5:
            part = cv2.GaussianBlur(part, (0, 0), H * .002 * z)
        f[Y0:Y1, X0:X1] = cv2.convertScaleAbs(part, alpha=g, beta=6 * (g - 1) * 4)
    return f


# ----------------------------------------------------------------------------- 6 · túnel de cuadros
def _tarjetas(R, srcs, hpx, borde, bn=False):
    k = ("tarj", tuple(srcs), hpx, borde, bn)
    if k not in _C:
        out = []
        for p in srcs:
            im = R.source(p).frame(0)
            w = int(hpx * .74)
            im = _cover(im, w, hpx, 1.0)
            if bn:
                g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY); im = cv2.merge([g, g, g])
            b = int(hpx * borde)
            im = cv2.copyMakeBorder(im, b, int(b * 1.6), b, b, cv2.BORDER_CONSTANT, value=(236, 238, 240))
            out.append(im)
        _C[k] = out
    return _C[k]


def hm_tunel(R, s, i, k):
    """Túnel de cuadros con borde blanco que vuelan hacia la cámara alrededor de la cabeza.
    s: base {…} (plano de la persona), persona {…} (la misma, con mate, para que quede al frente), tarjetas [rutas],
       cols, filas, capas, hueco (medio ancho libre al centro), arranque (cuadros en que aparecen lejos y quietas),
       vel (unidades de profundidad por cuadro), giro (grados de vaivén), bn_desde (cuadro en que todo pasa a blanco y negro)."""
    W, H = R.W, R.H
    bn = i >= s.get("bn_desde", 10 ** 9)
    base = s.get("base")
    f = _fondo(R, base, i, W, H) if base else np.zeros((H, W, 3), np.uint8)
    if s.get("oscuro"):
        f = cv2.convertScaleAbs(f, alpha=1 - s["oscuro"])
    arr = s.get("arranque", 22)
    cols, rows, capas = s.get("cols", 13), s.get("filas", 7), s.get("capas", 7)
    hueco = s.get("hueco", .13)
    dz = s.get("dz", .75)
    vel = s.get("vel", .085)
    # recorrido de la cámara: casi quieta mientras aparecen, luego acelera
    if i < arr:
        cam = .012 * i
    else:
        q = i - arr
        cam = .012 * arr + vel * q + s.get("acel", .0) * q * q
    cards = _tarjetas(R, s["tarjetas"], max(64, int(H * .42)), s.get("borde", .05), bn)
    r = _rng(4242)
    items = []
    zmax = 1.0 + capas * dz
    sx, sy = s.get("paso_x", .55), s.get("paso_y", .62)       # separación de la retícula (en medios anchos / medios altos)
    for c in range(cols):
        for rw_ in range(rows):
            X = (c - (cols - 1) / 2) * sx
            if abs(X) < hueco * 2:                               # la columna central se abre para dejar libre la cabeza
                X = math.copysign(hueco * 2 + .05, X if X else (1 if rw_ % 2 else -1))
            Y = (rw_ - (rows - 1) / 2) * sy
            for l in range(capas):
                jx, jy, rot, ph, pick = r.uniform(-.10, .10), r.uniform(-.10, .10), r.uniform(-9, 9), r.uniform(0, 6.28), int(r.integers(len(cards)))
                z = (1.0 + l * dz + (c * 7 + rw_ * 3) % 5 * dz / 5 - cam) % (capas * dz) + .16     # se recicla al fondo
                items.append((z, X + jx, Y + jy, rot, ph, pick))
    items.sort(key=lambda t: -t[0])
    alpha_in = _clamp(i / max(arr * .8, 1))
    foc = s.get("f", .62)
    # al aparecer la cámara está «atrás» (todas las tarjetas lejanas y chicas) y luego se lanza hacia adelante
    u_ = _clamp((i - (arr - 3)) / s.get("lanzamiento", 9.0))
    back = s.get("atras", 3.2) * (1 - u_ * u_ * (3 - 2 * u_))
    for z, X, Y, rot, ph, pick in items:
        z = z + back
        sc = foc / z
        if sc > 2.6:
            continue
        px, py = W / 2 + X * sc * W * .5, H * s.get("cy", .47) + Y * sc * H * .5
        im = cards[pick]
        ch_, cw_ = im.shape[:2]
        kk = sc * H * s.get("alto", .30) / ch_
        ang = rot + s.get("giro", 7) * math.sin(i * .13 + ph) + (s.get("giro_vel", 0) * (i - arr) if i > arr else 0)
        dw, dh = cw_ * kk, ch_ * kk
        if px + dw < 0 or px - dw > W or py + dh < 0 or py - dh > H or dh < 3:
            continue
        M = cv2.getRotationMatrix2D((cw_ / 2, ch_ / 2), ang, kk)
        M[0, 2] += px - cw_ / 2; M[1, 2] += py - ch_ / 2
        # zona de dibujo (para no deformar el cuadro completo)
        rad = int(math.hypot(dw, dh) / 2) + 3
        bx0, by0, bx1, by1 = max(0, int(px) - rad), max(0, int(py) - rad), min(W, int(px) + rad), min(H, int(py) + rad)
        if bx1 - bx0 < 2 or by1 - by0 < 2:
            continue
        M[0, 2] -= bx0; M[1, 2] -= by0
        dim = _clamp(1.05 - (z - back) / zmax * 1.0, .08, 1.0) * s.get("brillo", .8) * (alpha_in if i < arr else 1.0)
        patch = cv2.warpAffine(im, M, (bx1 - bx0, by1 - by0), flags=cv2.INTER_LINEAR if kk > .5 else cv2.INTER_AREA)
        am = cv2.warpAffine(np.full((ch_, cw_), 255, np.uint8), M, (bx1 - bx0, by1 - by0))
        if sc > .8:                                               # cerca de la cámara: desenfoque
            sg = (sc - .8) * H * .012
            patch = cv2.GaussianBlur(patch, (0, 0), sg); am = cv2.GaussianBlur(am, (0, 0), sg)
        patch = cv2.convertScaleAbs(patch, alpha=dim)
        roi = f[by0:by1, bx0:bx1]
        f[by0:by1, bx0:bx1] = _over(roi, patch, am)
    per = s.get("persona")
    if per:
        im, m = _persona(R, per, i, W, H)
        if s.get("persona_look"):
            im = PE.grade(im, s["persona_look"])
        f = _over(f, (252, 252, 252) if i < s.get("destello", 0) else im, m)
    if bn:
        g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY); f = cv2.merge([g, g, g])
    return f


# ----------------------------------------------------------------------------- 7 · rostro B/N + código verde
CODIGO = ["def aprender(tema, minutos=25):", "    for dia in calendario:", "        practica(tema, minutos)",
          "        if error: corrige(); repite()", "modelo.entrena(datos, epocas=30)", "enfoque = 1.0  # sin distracciones",
          "while not dominas(tema): practica()", "constancia += 1", "return habilidad_nueva", "prompt = contexto + pregunta",
          "respuesta = modelo(prompt)", "evalua(respuesta); ajusta(prompt)", "# disciplina > motivacion",
          "pesos = pesos - tasa * gradiente", "git commit -m 'un dia mas'"]


def _capa_codigo(W, H, lineas, size, seed):
    k = ("cod", W, H, tuple(lineas), size, seed)
    if k not in _C:
        r = _rng(seed)
        m = np.zeros((H * 2, W), np.uint8)
        y, px = 0.0, size * H
        j = 0
        while y < H * 2:
            t = lineas[(j * 7 + int(r.integers(3))) % len(lineas)]
            sc = r.choice([1.0, 1.0, 1.35, .8])
            x = r.uniform(-.05, .45) * W
            tm = _tmask(t, "mono", 96, 0.0)
            kk = px * sc / 96
            tm = cv2.resize(tm, (max(2, int(tm.shape[1] * kk)), max(2, int(tm.shape[0] * kk))), interpolation=cv2.INTER_AREA)
            _paste(m, tm, x + tm.shape[1] / 2, y + px)
            if r.random() < .3:                                   # barra de luz
                cv2.rectangle(m, (int(r.uniform(0, W)), int(y + px * .6)), (int(r.uniform(0, W)), int(y + px * .9)), 150, -1)
            y += px * r.uniform(1.9, 3.4); j += 1
        _C[k] = m
    return _C[k]


def hm_cara_codigo(R, s, i, k):
    """Rostro en blanco y negro con caja sobre los ojos; por tramos se vuelve verde con renglones de código encima.
    s: base {src, in, speed, s, x, y}, caja {x, y, w, h} (sobre los ojos), verde [[a, b], ...], ruido [[a, b], ...],
       tono_codigo (paradas del virado, verde por defecto), color_codigo "#hex",
       quemado [[a, b]] (destello final), codigo [líneas], cod_size, espejo (true = texto espejeado, como proyectado)."""
    W, H = R.W, R.H
    b = dict(s.get("base", {})); b.pop("look", None)
    f = _fondo(R, b, i, W, H)
    g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
    g = cv2.convertScaleAbs(g, alpha=s.get("contraste", 1.15), beta=-10)
    en = lambda key: any(a <= i < b_ for a, b_ in s.get(key, []))
    if en("verde"):
        lut = PE.build_lut(s.get("tono_codigo") or [(0, "#020807"), (.45, "#2c5f55"), (.8, "#9fd8c4"), (1, "#f2fff6")])
        f = cv2.LUT(cv2.merge([g, g, g]), lut)
        cod = _capa_codigo(W, H, s.get("codigo", CODIGO), s.get("cod_size", .030), 9)
        off = int(i * H * s.get("cod_vel", .004)) % H
        cm = cod[off:off + H]
        if s.get("espejo", True):
            cm = cv2.flip(cm, 1)
        r = _rng(500 + i)
        if r.random() < .5:                                       # salto horizontal de un tramo
            y0 = int(r.uniform(0, H * .8)); cm = cm.copy(); cm[y0:y0 + H // 9] = np.roll(cm[y0:y0 + H // 9], int(r.uniform(-.1, .1) * W), 1)
        cc = _hex(s.get("color_codigo", "#beffd7"))
        f = _glow(f, cm, tuple(int(c * .8) for c in cc), H * .012, .9)
        f = _over(f, cc, cv2.convertScaleAbs(cm, alpha=.85))
    else:
        f = cv2.merge([g, g, g])
        if s.get("suave", .003):
            f = cv2.GaussianBlur(f, (0, 0), s.get("suave", .003) * H)
        c = s.get("caja")
        if c:
            r = _rng(900 + i // 3)
            pc = i / max(s["dur"] - 1, 1)                          # x, y pueden ir de un valor a otro: la caja sigue al ojo
            kfc = lambda q_: q_[0] + (q_[1] - q_[0]) * pc if isinstance(q_, (list, tuple)) else q_
            x, y = kfc(c["x"]) + r.normal(0, .0015), kfc(c["y"]) + r.normal(0, .0015)
            a, b2 = (int((x - c["w"] / 2) * W), int((y - c["h"] / 2) * H)), (int((x + c["w"] / 2) * W), int((y + c["h"] / 2) * H))
            roi = f[a[1]:b2[1], a[0]:b2[0]]
            f[a[1]:b2[1], a[0]:b2[0]] = cv2.convertScaleAbs(roi, alpha=1.12, beta=14)
            cv2.rectangle(f, a, b2, (225, 225, 225), max(1, int(H * .0016)), cv2.LINE_AA)
    if en("ruido"):
        r = _rng(700 + i)
        n = r.integers(0, 110, (H // 2, W // 2), dtype=np.uint8)
        n = cv2.resize(n, (W, H), interpolation=cv2.INTER_NEAREST)
        f = cv2.add(cv2.convertScaleAbs(f, alpha=.9), cv2.merge([n, n, n]))
        f = PE.dir_blur(f, int(H * .02), 0)
    if en("quemado"):
        f = cv2.addWeighted(f, 1.5, cv2.GaussianBlur(f, (0, 0), H * .03), 1.0, 30)
    return f


# ----------------------------------------------------------------------------- transición de losetas
def hm_losetas(A, B, i, n, p, seed):
    """Rejilla (3×3 por defecto) con costuras negras: cada cuadro cambia una loseta de A a B."""
    H, W = A.shape[:2]
    cols, rows = p.get("cols", 3), p.get("rows", 3)
    orden = p.get("orden") or [6, 2, 0, 5, 3, 8, 1, 7, 4]
    hechas = int(round((i + 1) / max(n, 1) * cols * rows))
    f = A.copy()
    for j in orden[:hechas]:
        c, r = j % cols, j // cols
        x0, x1, y0, y1 = W * c // cols, W * (c + 1) // cols, H * r // rows, H * (r + 1) // rows
        f[y0:y1, x0:x1] = B[y0:y1, x0:x1]
    t = max(1, int(H * p.get("costura", .0015)))
    for c in range(1, cols):
        cv2.line(f, (W * c // cols, 0), (W * c // cols, H), (0, 0, 0), t)
    for r in range(1, rows):
        cv2.line(f, (0, H * r // rows), (W, H * r // rows), (0, 0, 0), t)
    return f


def _fx(fn):
    """Efectos propios sobre cualquier escena hm_ (el motor no aplica zblur/mblur/barrel a escenas de plugin):
    hm_zblur 0–0.5 o [a, b], hm_mblur (fracción del ancho) o [a, b], hm_barrel k, hm_fx_frames [a, b] (tramo en que aplican)."""
    def w(R, s, i, k):
        f = fn(R, s, i, k)
        a, b = s.get("hm_fx_frames", [0, 10 ** 9])
        if a <= i < b:
            p = _clamp((i - a) / max(min(b, s["dur"]) - a - 1, 1))
            v = lambda x: x[0] + (x[1] - x[0]) * p if isinstance(x, (list, tuple)) else x
            if s.get("hm_zblur"):
                f = PE.zoom_blur(f, v(s["hm_zblur"]), 7)
            if s.get("hm_mblur"):
                f = PE.dir_blur(f, v(s["hm_mblur"]) * R.W, s.get("hm_mblur_ang", 0))
            if s.get("hm_barrel"):
                f = PE.barrel(f, s["hm_barrel"])
            if s.get("hm_blur") and v(s["hm_blur"]) * R.H > .3:
                f = cv2.GaussianBlur(f, (0, 0), v(s["hm_blur"]) * R.H)
        return f
    w.__doc__ = fn.__doc__
    return w


SHOTS = {"hm_silueta": _fx(hm_silueta), "hm_circulo": _fx(hm_circulo), "hm_hud": _fx(hm_hud), "hm_calendario": _fx(hm_calendario),
         "hm_rebanadas": _fx(hm_rebanadas), "hm_tunel": _fx(hm_tunel), "hm_cara_codigo": _fx(hm_cara_codigo)}
GFX = {"hm_palabras": hm_palabras}
TRANS = {"hm_losetas": hm_losetas}
POST = {}
