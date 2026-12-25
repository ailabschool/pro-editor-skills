"""fe_ · Ojo de pez con texto curvo (ref. Dehjq7QqHeo, 4:3 a 30 fps).

Lo que se midió en el original (references/Dehjq7QqHeo/analisis.md):
  · Lente: el plano vive en una tarjeta 4:3 de esquinas redondas (1.10–1.18 U de ancho; U = lado corto del cuadro) con
    barril leve, y en 20 cuadros se «abomba» hasta un disco elíptico (0.67×0.61 U en el título, 0.81×0.66 U en la
    sección 2, 0.86→1.05 U en la 3). Centro del plano ampliado ~1.4×, bordes comprimidos ~4×, viñeta fuerte hacia el
    borde, aro de luz blanca arriba a la derecha, rejilla de meridianos tenue y aberración cromática al crecer.
  · Texto en arco: grotesca negrita apretada (Inter Bold, tracking −0.035 em), blanca con resplandor y UNA palabra clave
    amarilla #f5d92e; la línea base va sobre el borde del disco (radio ×1.0–1.08). Entra palabra por palabra cada 2–6
    cuadros, cada una con 4 cuadros de desenfoque.
  · Fondo «tres formas»: bokeh café oscuro (#17100a→#6a5731), fichas 1·2·3 de 0.133 U, flecha dibujada en 14 cuadros,
    látigo de cámara (−38°, ×1.45 en 6 cuadros) hacia el ícono de guardar.
  · Gancho cómic: rayos amarillos #fbf12f y negros, agujas blancas, persona recortada con contorno blanco o silueta
    naranja con halo, miniaturas con borde amarillo, palabras apiladas.
  · Pantalla: interfaz ampliada e inclinada con bordes desenfocados y UNA palabra blanca (clave amarilla) en (0.5, 0.66).

Registros
  SHOTS  fe_lente     plano dentro de la tarjeta/disco de ojo de pez + bloques de texto (arco, línea, apilado)
         fe_tres      fondo bokeh, fichas numeradas, flecha, texto, ícono de guardar y cámara con látigo
         fe_comic     gancho de rayos de cómic con persona recortada o silueta, miniaturas y texto
         fe_cabeza    persona a cámara con látigo de entrada, palabras en arco alrededor de la cabeza y/o subtítulo
         fe_pantalla  interfaz genérica dibujada por código con cámara y subtítulo de una palabra
  GFX    fe_palabra   subtítulo de UNA palabra (blanca / clave) sobre cualquier plano
         fe_texto     bloques de texto (arco, línea, apilado) sobre cualquier plano

Claves comunes de los planos (todas las posiciones en fracción del cuadro; tamaños en U = min(ancho, alto)):
  "estilo": "original" | "ailab"      Inter Bold + amarillo  |  Montserrat ExtraBold + naranja #ff7a1a
  "textos": [bloque, ...]             ver abajo
  La cámara propia de estas escenas va en "camara" (no en "cam", que es la cámara del motor y se aplicaría encima).
  valores animables: número fijo o lista [[cuadro, valor, curva?], ...] con curva lin | in | out | inout | back

Bloque de texto
  {"tipo": "arco", "lado": "arriba" | "abajo", "cx": .49, "cy": .46, "rx": .335, "ry": .305,   # en fe_lente se omiten:
   "radio": 1.03, "centro": -92, "px": .08,                                                   # sigue al disco × radio
   "palabras": [{"w": "Aprende", "f": 0}, {"w": "IA", "f": 6, "clave": true}, ...]}
  {"tipo": "linea", "x": .5, "y": .5, "px": .042, "rot": 0, "palabras": [...]}                # una línea centrada
  {"tipo": "apilado", "x": .1, "y": .2, "px": .06, "inter": .8, "sangria": [0, .5, .1],       # una palabra por renglón
   "palabras": [{"w": "Deja", "f": 0}, {"w": "crecer", "f": 8, "l": 1, "dx": 1.2}, ...]}      # l = renglón, dx en em
  Opcionales: "color", "clave" (hex), "brillo" 0–1, "sombra" 0–1, "entra": "blur" | "cae" | "corte", "sale": cuadro.

fe_lente
  {"scene": "fe_lente", "dur": 121, "look": "none", "src": "src/joven.mp4", "in": 0, "foco": [.45, .42], "zoom": 1.0,
   "cx": .46, "cy": .48, "ancho": [[0,1.10],[65,1.10],[85,.81]], "alto": [[0,.82],[65,.82],[85,.66]],
   "forma": [[0,12],[65,12],[85,2.2]],      # exponente de la superelipse: 12 = tarjeta, 2 = disco
   "fuerza": [[0,.15],[65,.15],[85,1.0]],   # abombado (0 plano, 1 ojo de pez, 1.4 extremo)
   "vineta": .0–1, "aro": 0–1, "aro_ang": -55, "rejilla": .22, "ca": 0–.03, "pluma": .012,
   "entrada": "glitch" | "glitch_blanco" | null, "asienta": 12, "fondo": "#0d0b09", "textos": [...],
   "curva": [[0, 0], [90, 60], [255, 235]],  # luz de la toma (entrada → salida, 0–255): hunde sombras y cielo claro
   "foco": [[[0, .4], [60, .6]], .5],        # también animado: sigue a la persona dentro de la lente
   "satura": 1.0, "tibio": 0–1,              # color de la toma y cuánto se va a luz de tarde
   "ambiente": 0–1}                          # la propia toma, muy borrosa, ilumina lo negro alrededor de la lente
fe_tres
  {"scene": "fe_tres", "dur": 96, "look": "none", "n": 3, "activa": 2 | null, "fichas": {"x": .52, "y": .44, "paso": .25,
   "lado": .133, "f": [1, 3, 5] | "desliza"}, "flecha": {"a": 2, "f": [41, 55], "desde": "abajo" | "arriba"},
   "icono": {"tipo": "guardar", "x": .99, "y": .62, "alto": .2, "f": 69, "rot": -38},
   "camara": {"x": kf, "y": kf, "rot": kf, "zoom": kf}, "textos": [... con "rot" para leerse derechos tras el látigo]}
fe_comic
  {"scene": "fe_comic", "dur": 70, "look": "none", "fondo": "rayos" | "bn" | "negro" | [[cuadro, fondo], ...],
   "centro": [.33, .45], "figura": {"src": "src/banquero.mp4", "matte": "src/banquero_matte.mp4", "modo": "recorte" |
   "silueta", "x": .33, "base": 1.0, "alto": .95, "in": 0}, "tarjetas": [{"src", "in", "x", "y", "w", "rot", "f", "cambia"}],
   "flash": [[15, "negativo"]], "llamas": 3, "camara": {"zoom": kf}, "textos": [...]}
fe_cabeza
  {"scene": "fe_cabeza", "dur": 50, "look": "none", "src": "src/joven.mp4", "in": 2, "foco": [.45, .4], "zoom": 1.25,
   "latigo": 4, "tinte": "#3b5bd6" | null, "tinte_mix": .55, "ganancia": 1.5, "levanta": 12, "textos": [...], "subtitulo": [{"w": "Comenta", "f": 0}, ...]}
fe_pantalla
  {"scene": "fe_pantalla", "dur": 60, "look": "none", "busca": "editor de video", "pide": "Une mis clips…",
   "titulo": "Conectores", "fila": ["Editor de video", "Conector · edita por instrucciones"],
   "camara": {"x": kf, "y": kf, "zoom": kf, "giro": kf}, "subtitulo": [{"w": "Una", "f": 0}, {"w": "IA", "f": 9, "clave": true}]}
GFX fe_palabra
  {"type": "fe_palabra", "start": 0, "dur": N, "palabras": [{"w", "f", "clave"}], "x": .5, "y": .66, "px": .04}
"""
import os, math
import numpy as np, cv2
from PIL import Image, ImageDraw
PE = globals().get("PE")   # lo inyecta el cargador

ESTILOS = {
    "original": {"fuente": "Inter-Bold", "tracking": -0.035, "blanco": "#ffffff", "clave": "#f5d92e", "fondo": "#0d0b09",
                 "rayo": "#fbf12f", "ficha": "#f5d92e", "mano": "ShadowsIntoLight.ttf"},
    "ailab": {"fuente": "ExtraBold", "tracking": -0.03, "blanco": "#ffffff", "clave": "#ff7a1a", "fondo": "#0a0a0a",
              "rayo": "#ff7a1a", "ficha": "#ff7a1a", "mano": "ShadowsIntoLight.ttf"},
}

def _est(s):
    e = dict(ESTILOS.get(s.get("estilo", "original"), ESTILOS["original"]))
    for k in ("fuente", "tracking", "clave", "blanco"):
        if k in s:
            e[k] = s[k]
    return e

_EASE = {"lin": lambda p: p, "in": lambda p: p * p * p, "out": lambda p: 1 - (1 - p) ** 3,
         "inout": lambda p: p * p * (3 - 2 * p),
         "back": lambda p: 1 + 2.2 * (p - 1) ** 3 + 1.2 * (p - 1) ** 2}

def _kf(v, i, d=0.0):
    """Número fijo o [[cuadro, valor, curva?], ...]."""
    if v is None:
        return d
    if isinstance(v, (int, float)):
        return float(v)
    if i <= v[0][0]:
        return float(v[0][1])
    for a, b in zip(v, v[1:]):
        if i <= b[0]:
            p = (i - a[0]) / max(b[0] - a[0], 1e-6)
            return a[1] + (b[1] - a[1]) * _EASE[b[2] if len(b) > 2 else "inout"](p)
    return float(v[-1][1])

def _U(R):
    return min(R.W, R.H)

def _rot(M, deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return M @ np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]], np.float64)

def _tr(M, x, y):
    return M @ np.array([[1, 0, x], [0, 1, y], [0, 0, 1]], np.float64)

def _sc(M, k):
    return M @ np.array([[k, 0, 0], [0, k, 0], [0, 0, 1]], np.float64)

I3 = np.eye(3)

# ----------------------------------------------------------------------------- tinta (texto con resplandor)
_spr_cache = {}
def _spr(text, px, weight, tracking):
    """Máscara L del texto, línea base y ancho de avance."""
    key = (text, px, weight, tracking)
    if key not in _spr_cache:
        f = PE.font(weight, px)
        tr = tracking * px
        xs, x = [], 0.0
        for ch in text:
            xs.append(x)
            x += f.getlength(ch) + tr
        adv = x - tr if text else 0
        asc, desc = f.getmetrics()
        pad = 6
        im = Image.new("L", (int(adv) + 2 * pad + 4, asc + desc + 2 * pad), 0)
        d = ImageDraw.Draw(im)
        for ch, cx in zip(text, xs):
            d.text((pad + cx, pad), ch, font=f, fill=255)
        _spr_cache[key] = (np.asarray(im).copy(), pad + asc, adv, pad)
        if len(_spr_cache) > 4000:
            _spr_cache.clear()
    return _spr_cache[key]

class _Tinta:
    """Acumula máscaras por color y las vuelca con resplandor (y sombra opcional)."""
    def __init__(self, W, H):
        self.W, self.H, self.m = W, H, {}

    def capa(self, color):
        if color not in self.m:
            self.m[color] = np.zeros((self.H, self.W), np.uint8)
        return self.m[color]

    def pega(self, color, spr, M, alpha=1.0, blur=0.0):
        h, w = spr.shape[:2]
        c = (M[:2] @ np.array([[0, w, w, 0], [0, 0, h, h], [1, 1, 1, 1]], np.float64))
        x0, y0 = int(math.floor(c[0].min())) - 1, int(math.floor(c[1].min())) - 1
        x1, y1 = int(math.ceil(c[0].max())) + 2, int(math.ceil(c[1].max())) + 2
        x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, self.W), min(y1, self.H)
        if x1 <= x0 or y1 <= y0 or alpha <= 0.01:
            return
        if blur > 0.4:
            spr = cv2.GaussianBlur(spr, (0, 0), blur)
        M2 = M[:2].copy()
        M2[0, 2] -= x0
        M2[1, 2] -= y0
        roi = cv2.warpAffine(spr, M2, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR)
        if alpha < 1:
            roi = cv2.convertScaleAbs(roi, alpha=alpha)
        dst = self.capa(color)[y0:y1, x0:x1]
        np.maximum(dst, roi, out=dst)

    def poli(self, color, pts, grosor, cerrado=False, relleno=False):
        p = np.round(np.asarray(pts) * 8).astype(np.int32).reshape(-1, 1, 2)
        if relleno:
            cv2.fillPoly(self.capa(color), [p], 255, cv2.LINE_AA, 3)
        else:
            cv2.polylines(self.capa(color), [p], cerrado, 255, max(1, int(round(grosor))), cv2.LINE_AA, 3)

    def vuelca(self, frame, glow_px=10.0, brillo=0.55, sombra=0.0):
        for color, m in self.m.items():
            x, y, w, h = cv2.boundingRect(m)
            if w == 0:
                continue
            pad = int(glow_px * 3.5) + 2
            x0, y0, x1, y1 = max(x - pad, 0), max(y - pad, 0), min(x + w + pad, self.W), min(y + h + pad, self.H)
            mm = m[y0:y1, x0:x1]
            roi = frame[y0:y1, x0:x1]
            col = np.array(PE.hex2bgr(color), np.float32)
            small = cv2.resize(mm, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA)
            g = cv2.resize(cv2.GaussianBlur(small, (0, 0), max(glow_px / 4, .6)), (mm.shape[1], mm.shape[0]))
            out = roi.astype(np.float32)
            if sombra > 0:
                out *= (1 - sombra * np.minimum(g.astype(np.float32) / 110, 1))[..., None]
            if brillo > 0:
                k = .5 if col.min() < .6 * col.max() else 1.0      # la clave de color lleva la mitad de halo: si no, se empasta
                out += (g.astype(np.float32) * (k * brillo / 255 * 1.6))[..., None] * col
            a = (mm.astype(np.float32) / 255)[..., None]
            out = out * (1 - a) + col * a
            frame[y0:y1, x0:x1] = np.clip(out, 0, 255).astype(np.uint8)

# ----------------------------------------------------------------------------- bloques de texto
_el_cache = {}
def _elipse(rx, ry):
    key = (round(rx, 1), round(ry, 1))
    if key not in _el_cache:
        th = np.linspace(0, 2 * np.pi, 1441)
        x, y = rx * np.cos(th), ry * np.sin(th)
        s = np.concatenate([[0], np.cumsum(np.hypot(np.diff(x), np.diff(y)))])
        _el_cache[key] = (th, s)
        if len(_el_cache) > 600:
            _el_cache.clear()
    return _el_cache[key]

def _entra(w, i, modo):
    """alpha, desplazamiento (0–1) y desenfoque (0–1) de una palabra en el cuadro i."""
    f = w.get("f", 0)
    if i < f:
        return 0.0, 0.0, 0.0
    if modo == "corte":
        return 1.0, 0.0, 0.0
    p = min((i - f + 1) / 4.0, 1.0)          # 4 cuadros medidos
    return min(1.0, p * 1.5), (1 - _EASE["out"](p)), (1 - p)

def _bloque(T, b, i, W, H, U, est, Mcam=I3, lente=None):
    """Dibuja un bloque de texto en la tinta T. lente = (cx, cy, rx, ry) en px para los arcos que siguen al disco."""
    if b.get("sale") is not None and i >= b["sale"]:
        return
    if i < b.get("desde", -10 ** 6):
        return
    px = max(8, int(round(b.get("px", .06) * U)))
    wt, tr = b.get("fuente", est["fuente"]), b.get("tracking", est["tracking"])
    cb, ck = b.get("color", est["blanco"]), b.get("clave", est["clave"])
    modo = b.get("entra", "blur")
    pal = b["palabras"]
    f = PE.font(wt, px)
    esp = f.getlength(" ") + tr * px
    tipo = b.get("tipo", "linea")
    if tipo == "arco":
        if lente is not None and "cx" not in b:
            cx, cy, rx, ry = lente
            k = b.get("radio", 1.03)
            rx, ry = rx * k, ry * k
        else:
            cx, cy, rx, ry = b["cx"] * W, b["cy"] * H, b["rx"] * W, b["ry"] * H
        abajo = b.get("lado", "arriba") == "abajo"
        th, s = _elipse(rx, ry)
        L = s[-1]
        # avance de cada glifo a lo largo de la frase completa
        gl, x = [], 0.0
        for n, w in enumerate(pal):
            for ch in w["w"]:
                a = f.getlength(ch) + tr * px
                gl.append((n, ch, x + a / 2))
                x += a
            x += esp
        total = x - esp
        sc = float(np.interp(math.radians(b.get("centro", -90)) % (2 * np.pi), th, s))
        sgn = -1 if abajo else 1
        for n, ch, xc in gl:
            w = pal[n]
            al, off, bl = _entra(w, i, modo)
            if al <= 0:
                continue
            ss = (sc + sgn * (xc - total / 2)) % L
            t = float(np.interp(ss, s, th))
            nx, ny = math.cos(t), math.sin(t)
            dx, dy = -rx * math.sin(t) * sgn, ry * math.cos(t) * sgn
            ang = math.degrees(math.atan2(dy, dx))
            # la entrada empuja el glifo hacia fuera del arco
            k = 1 + off * .12 * (-1 if abajo else 1)
            P = (cx + rx * nx * k, cy + ry * ny * k)
            spr, base, adv, pad = _spr(ch, px, wt, 0)
            M = _tr(_rot(_tr(Mcam, P[0], P[1]), ang), -(pad + adv / 2), -base)
            T.pega(ck if w.get("clave") else cb, spr, M, al, bl * px * .12)
        return
    rot = b.get("rot", 0)
    M0 = _rot(_tr(Mcam, b.get("x", .5) * W, b.get("y", .5) * H), rot)
    if tipo == "linea":
        ws = [_spr(w["w"], px, wt, tr) for w in pal]
        total = sum(a[2] for a in ws) + esp * (len(ws) - 1)
        x = -total / 2 if b.get("ancla", "c") == "c" else 0
        for w, (spr, base, adv, pad) in zip(pal, ws):
            al, off, bl = _entra(w, i, modo)
            if al > 0:
                dy = -off * px * (1.6 if modo == "cae" else .25)
                T.pega(ck if w.get("clave") else cb, spr, _tr(M0, x - pad, dy - base + px * .36), al, bl * px * .14)
            x += adv + esp
        return
    # apilado: una palabra por renglón con sangría escalonada
    inter = b.get("inter", .8) * px
    sang = b.get("sangria", [0, .55, .12, .7, .3])
    for n, w in enumerate(pal):
        al, off, bl = _entra(w, i, modo)
        if al <= 0:
            continue
        l = w.get("l", n)
        dx = w.get("dx", sang[n % len(sang)]) * px
        spr, base, adv, pad = _spr(w["w"], px, wt, tr)
        T.pega(ck if w.get("clave") else cb, spr, _tr(M0, dx - pad + off * px * .5, l * inter - base), al, bl * px * .14)

def _textos(frame, s, i, R, est, Mcam=I3, lente=None, sombra=None):
    bl = s.get("textos") or []
    if not bl:
        return
    U = _U(R)
    grupos = {}
    for b in bl:
        grupos.setdefault((b.get("brillo", .55), b.get("sombra", sombra if sombra is not None else 0.0)), []).append(b)
    for (br, so), bs in grupos.items():
        T = _Tinta(R.W, R.H)
        for b in bs:
            _bloque(T, b, i, R.W, R.H, U, est, Mcam, lente)
        T.vuelca(frame, glow_px=.011 * U, brillo=br, sombra=so)

def _subtitulo(frame, pal, i, R, est, x=.5, y=.66, px=.04, sombra=.75, brillo=.25):
    act = None
    for w in pal:
        if w.get("f", 0) <= i and (w.get("e") is None or i < w["e"]):
            act = w
    if act is None or not act.get("w"):
        return
    U = _U(R)
    p = max(8, int(round(act.get("px", px) * U)))
    spr, base, adv, pad = _spr(act["w"], p, est["fuente"], est["tracking"])
    T = _Tinta(R.W, R.H)
    T.pega(est["clave"] if act.get("clave") else est["blanco"], spr,
           _tr(I3, x * R.W - adv / 2 - pad, y * R.H - base + p * .36))
    T.vuelca(frame, glow_px=.016 * U, brillo=brillo if not act.get("clave") else .5, sombra=sombra)

# ----------------------------------------------------------------------------- lente de ojo de pez
def _lente(src, a, b, c, n, foco=(.5, .5), zoom=1.0, rejilla=.22, ca=0.0, vin=.6, pluma=.012):
    """Devuelve (BGR, alpha uint8, d) de tamaño (2b, 2a). c = abombado, n = exponente de la superelipse."""
    w, h = max(8, int(round(2 * a))), max(8, int(round(2 * b)))
    xs = (np.arange(w, dtype=np.float32) + .5 - w / 2) / (w / 2)
    ys = (np.arange(h, dtype=np.float32) + .5 - h / 2) / (h / 2)
    X, Y = np.meshgrid(xs, ys)
    r2 = X * X + Y * Y
    rm2 = 2.0 * 2.0 ** (-2.0 / n)            # r² en la «esquina» de la superelipse: 1 en el disco, ~1.8 en la tarjeta
    g = (1 + c * r2) / ((1 + c * rm2) * zoom)
    sh, sw = src.shape[:2]
    asp = w / h
    cw, ch = (sh * asp, sh) if sw / sh > asp else (sw, sw / asp)
    cx0 = min(max(foco[0] * sw, cw / 2), sw - cw / 2)
    cy0 = min(max(foco[1] * sh, ch / 2), sh - ch / 2)
    gx, gy = X * g, Y * g
    mx, my = cx0 + gx * (cw / 2), cy0 + gy * (ch / 2)
    if ca > 0:
        k = ca * r2
        ch_b = cv2.remap(src[..., 0], mx * 1 - (mx - cx0) * k, my - (my - cy0) * k, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
        ch_g = cv2.remap(src[..., 1], mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
        ch_r = cv2.remap(src[..., 2], mx + (mx - cx0) * k, my + (my - cy0) * k, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
        img = cv2.merge([ch_b, ch_g, ch_r])
    else:
        img = cv2.remap(src, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
    d = (np.abs(X) ** n + np.abs(Y) ** n) ** (1.0 / n)
    mult = np.ones_like(d)
    if vin > 0:
        t = np.clip((d - .58) / .42, 0, 1)
        mult = 1 - vin * t * t * (3 - 2 * t)
    if rejilla > 0:                      # meridianos y paralelos tenues que se curvan con la lente
        gr = (1 + 3 * c * r2) / ((1 + c * rm2) * zoom)
        tw = 1.3 * gr / (w / 2)
        fx = np.abs(((gx * 3 + .5) % 1.0) - .5) / 3
        fy = np.abs(((gy * 2.25 + .5) % 1.0) - .5) / 2.25
        ln = np.clip(1 - np.minimum(fx, fy) / tw, 0, 1) * rejilla
        img = (img.astype(np.float32) * (mult * (1 - ln))[..., None] + (255 * ln * mult)[..., None]).astype(np.uint8)
    else:
        img = (img.astype(np.float32) * mult[..., None]).astype(np.uint8)
    alpha = np.clip((1 - d) / max(pluma, 1e-3), 0, 1)
    return img, (alpha * 255).astype(np.uint8), d, (X, Y)

_bg_cache = {}
def _fondo_oscuro(W, H, color, cx, cy, halo=.11):
    key = (W, H, color, round(cx, 2), round(cy, 2), halo)
    if key not in _bg_cache:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        U = min(W, H)
        d = np.sqrt(((xx - cx * W) / (U * .95)) ** 2 + ((yy - cy * H) / (U * .8)) ** 2)
        g = np.clip(1 - d, 0, 1) ** 1.5
        base = np.array(PE.hex2bgr(color), np.float32)
        warm = np.array([14, 20, 26], np.float32) * (halo / .11)
        _bg_cache[key] = np.clip(base + g[..., None] * warm, 0, 255).astype(np.uint8)
        if len(_bg_cache) > 12:
            _bg_cache.pop(next(iter(_bg_cache)))
    return _bg_cache[key].copy()

def _src_frame(R, s, i, key="src"):
    return R.source(s[key]).frame(s.get("in", 0) + i / R.fps * s.get("speed", 1.0))

def _glitch(f, i, blanco, U):
    f = PE.zoom_blur(f, .5 if i == 0 else .22, n=9)
    f = cv2.convertScaleAbs(f, alpha=.75)
    H, W = f.shape[:2]
    cv2.line(f, (W // 2 + int(.02 * U), 0), (W // 2 + int(.02 * U), H), (235, 235, 235), 1, cv2.LINE_AA)
    cv2.line(f, (int(W * .15), H // 2), (int(W * .85), H // 2), (235, 235, 235), 1, cv2.LINE_AA)
    return cv2.bitwise_not(f) if blanco else f

def _luz_toma(f, s):
    """Luz de la toma antes de entrar a la lente: curva, color y tibieza. Sin claves, la toma queda igual."""
    c = s.get("curva")
    if c:
        xs, ys = zip(*c)
        f = cv2.LUT(f, np.clip(np.interp(np.arange(256), xs, ys), 0, 255).astype(np.uint8))
    k = s.get("satura", 1.0)
    if k != 1:
        g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
        f = cv2.addWeighted(f, k, cv2.merge([g, g, g]), 1 - k, 0)
    t = s.get("tibio", 0.0)
    if t:
        f = cv2.multiply(f, (1 - .30 * t, 1 - .05 * t, 1 + .06 * t, 0))
    return f

def fe_lente(R, s, i, k):
    W, H, U = R.W, R.H, _U(R)
    est = _est(s)
    cx, cy = _kf(s.get("cx", .5), i), _kf(s.get("cy", .48), i)
    f = _fondo_oscuro(W, H, s.get("fondo", est["fondo"]), cx, cy)
    toma = _luz_toma(_src_frame(R, s, i), s)
    amb = _kf(s.get("ambiente", 0.0), i)
    if amb > 0:                              # el lugar sigue afuera de la lente: su luz, sin forma
        q = cv2.GaussianBlur(cv2.resize(toma, (48, 48), interpolation=cv2.INTER_AREA), (0, 0), 5)
        f = cv2.add(f, cv2.convertScaleAbs(cv2.resize(q, (W, H), interpolation=cv2.INTER_CUBIC), alpha=amb))
    asi = s.get("asienta", 12)
    esc = 1 + .10 * (1 - _EASE["out"](min(i / max(asi, 1), 1))) if asi else 1.0
    a = _kf(s.get("ancho", .8), i) * U / 2 * esc
    b = _kf(s.get("alto", .7), i) * U / 2 * esc
    c = _kf(s.get("fuerza", 1.0), i)
    n = _kf(s.get("forma", 2.0), i)
    img, alpha, d, (X, Y) = _lente(toma, a, b, c, n, [_kf(q, i) for q in s.get("foco", (.5, .5))], _kf(s.get("zoom", 1.0), i),
                                   s.get("rejilla", .22), _kf(s.get("ca", 0.0), i), _kf(s.get("vineta", .6), i),
                                   _kf(s.get("pluma", .012), i))
    aro = _kf(s.get("aro", 0.0), i)
    h, w = img.shape[:2]
    x0, y0 = int(round(cx * W - w / 2)), int(round(cy * H - h / 2))
    sx0, sy0 = max(0, -x0), max(0, -y0)
    x1, y1 = min(W, x0 + w), min(H, y0 + h)
    X0, Y0 = max(0, x0), max(0, y0)
    if x1 > X0 and y1 > Y0:
        sl = (slice(sy0, sy0 + y1 - Y0), slice(sx0, sx0 + x1 - X0))
        al = (alpha[sl].astype(np.float32) / 255)[..., None]
        roi = f[Y0:y1, X0:x1].astype(np.float32)
        f[Y0:y1, X0:x1] = (roi * (1 - al) + img[sl].astype(np.float32) * al).astype(np.uint8)
        if aro > 0:                      # aro de luz en el borde, hacia aro_ang
            ang = np.arctan2(Y, X)
            wa = np.clip(np.cos(ang - math.radians(s.get("aro_ang", -55))), 0, 1) ** 1.5
            rim = np.exp(-((d - .992) / .010) ** 2) * wa * aro
            lay = np.zeros((H, W), np.uint8)
            lay[Y0:y1, X0:x1] = (np.clip(rim[sl], 0, 1) * 255).astype(np.uint8)
            small = cv2.GaussianBlur(cv2.resize(lay, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA), (0, 0), .012 * U / 4 + .6)
            glow = cv2.resize(small, (W, H))
            add = cv2.addWeighted(lay, 1.0, glow, 1.6, 0)
            f = cv2.add(f, cv2.merge([add, add, add]))
    _textos(f, s, i, R, est, lente=(cx * W, cy * H, a, b))
    if s.get("subtitulo"):
        _subtitulo(f, s["subtitulo"], i, R, est, y=s.get("sub_y", .66))
    ent = s.get("entrada")
    if ent and i < 2:
        f = _glitch(f, i, ent == "glitch_blanco", U)
    return f

# ----------------------------------------------------------------------------- fondo bokeh + fichas
_tex_cache = {}
def _bokeh(size, seed=7):
    key = (size, seed)
    if key not in _tex_cache:
        rng = np.random.default_rng(seed)
        acc = np.zeros((size, size), np.float32)
        for (nx, ny, amp) in ((14, 40, 1.0), (30, 70, .45)):
            n = rng.random((ny, nx)).astype(np.float32)
            acc += cv2.resize(n, (size, size), interpolation=cv2.INTER_CUBIC) * amp
        M = cv2.getRotationMatrix2D((size / 2, size / 2), 62, 1.5)
        acc = cv2.warpAffine(acc, M, (size, size), borderMode=cv2.BORDER_REFLECT_101)
        acc = cv2.GaussianBlur(acc, (0, 0), size / 60)
        acc = (acc - acc.min()) / (acc.max() - acc.min())
        acc = np.clip((acc - .18) / .7, 0, 1) ** 1.5
        lut = PE.build_lut([[0, "#1c140c"], [.5, "#3f2f1e"], [1, "#6c5733"]])
        g = (acc * 255).astype(np.uint8)
        _tex_cache[key] = cv2.LUT(cv2.merge([g, g, g]), lut)
    return _tex_cache[key]

_ficha_cache = {}
def _ficha(lado, num, activa, est):
    key = (lado, num, activa, est["ficha"], est["mano"])
    if key not in _ficha_cache:
        S = 3
        n = lado * S
        pad = int(n * .35)
        im = Image.new("RGBA", (n + 2 * pad, n + 2 * pad), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        rr = int(n * .2)
        box = (pad, pad, pad + n, pad + n)
        fc = PE.hex2bgr(est["ficha"])[::-1]
        if activa:
            d.rounded_rectangle(box, rr, fill=(118, 90, 44, 170), outline=tuple(int(v * .8) for v in fc) + (235,), width=max(2, int(n * .018)))
        else:
            d.rounded_rectangle(box, rr, fill=(120, 96, 66, 105))
        try:
            from PIL import ImageFont
            fn = ImageFont.truetype(os.path.join(PE.FONTS, est["mano"]), int(n * .72))
        except Exception:
            fn = PE.font("Medium", int(n * .6))
        t = str(num)
        bb = d.textbbox((0, 0), t, font=fn)
        col = (226, 186, 104, 255) if activa else (176, 142, 96, 230)
        d.text((pad + n / 2 - (bb[0] + bb[2]) / 2, pad + n / 2 - (bb[1] + bb[3]) / 2), t, font=fn, fill=col)
        im = im.resize((im.width // S, im.height // S), Image.LANCZOS)
        a = np.asarray(im).copy()
        rgba = cv2.cvtColor(a, cv2.COLOR_RGBA2BGRA)
        if activa:                       # halo de la ficha encendida
            g = cv2.GaussianBlur(rgba[..., 3], (0, 0), lado * .09)
            halo = np.zeros_like(rgba)
            halo[..., :3] = PE.hex2bgr(est["ficha"])
            halo[..., 3] = (g * .28).astype(np.uint8)
            aa = rgba[..., 3:4].astype(np.float32) / 255
            halo[..., :3] = (halo[..., :3] * (1 - aa) + rgba[..., :3] * aa).astype(np.uint8)
            halo[..., 3] = np.maximum(halo[..., 3], rgba[..., 3])
            rgba = halo
        _ficha_cache[key] = rgba
    return _ficha_cache[key]

def _pega_rgba(frame, rgba, M, alpha=1.0, add=False):
    """Pega un BGRA (o BGR) con una matriz afín 3×3 (sprite → cuadro), solo en su caja."""
    H, W = frame.shape[:2]
    h, w = rgba.shape[:2]
    c = (M[:2] @ np.array([[0, w, w, 0], [0, 0, h, h], [1, 1, 1, 1]], np.float64))
    x0, y0 = max(int(math.floor(c[0].min())) - 1, 0), max(int(math.floor(c[1].min())) - 1, 0)
    x1, y1 = min(int(math.ceil(c[0].max())) + 2, W), min(int(math.ceil(c[1].max())) + 2, H)
    if x1 <= x0 or y1 <= y0 or alpha <= 0:
        return
    if rgba.shape[2] == 3:
        rgba = np.dstack([rgba, np.full((h, w), 255, np.uint8)])
    M2 = M[:2].copy()
    M2[0, 2] -= x0
    M2[1, 2] -= y0
    det = abs(M2[0, 0] * M2[1, 1] - M2[0, 1] * M2[1, 0])
    roi = cv2.warpAffine(rgba, M2, (x1 - x0, y1 - y0), flags=cv2.INTER_AREA if det < .6 else cv2.INTER_LINEAR)
    a = (roi[..., 3:4].astype(np.float32) / 255) * alpha
    dst = frame[y0:y1, x0:x1].astype(np.float32)
    dst = dst + roi[..., :3] * a if add else dst * (1 - a) + roi[..., :3].astype(np.float32) * a
    frame[y0:y1, x0:x1] = np.clip(dst, 0, 255).astype(np.uint8)

def _bez(p0, p1, p2, n=40):
    t = np.linspace(0, 1, n)[:, None]
    return (1 - t) ** 2 * np.array(p0) + 2 * (1 - t) * t * np.array(p1) + t ** 2 * np.array(p2)

def _flecha(T, color, p0, p1, p2, prog, grosor, cabeza, M):
    """Flecha curva que se dibuja sola (prog 0–1); la punta aparece al final."""
    if prog <= 0:
        return
    pts = _bez(p0, p1, p2)
    m = max(2, int(round(len(pts) * min(prog / .8, 1))))
    q = (M[:2] @ np.vstack([pts[:m].T, np.ones(m)])).T
    T.poli(color, q, grosor)
    if prog > .8:
        k = min((prog - .8) / .2, 1)
        e, pv = q[-1], q[-4]
        v = (e - pv) / (np.linalg.norm(e - pv) + 1e-6)
        for sg in (1, -1):
            ang = math.radians(150 * sg)
            r = np.array([v[0] * math.cos(ang) - v[1] * math.sin(ang), v[0] * math.sin(ang) + v[1] * math.cos(ang)])
            T.poli(color, [e, e + r * cabeza * k], grosor)

def _guardar(frame, M, alto, color, U):
    """Ícono de guardar (marcador) con contorno oscuro y halo."""
    w = alto * .62
    r = alto * .09
    pts = np.array([[-w / 2, -alto / 2], [w / 2, -alto / 2], [w / 2, alto / 2], [0, alto * .2], [-w / 2, alto / 2]], np.float64)
    q = (M[:2] @ np.vstack([pts.T, np.ones(len(pts))])).T
    H, W = frame.shape[:2]
    m = np.zeros((H, W), np.uint8)
    cv2.fillPoly(m, [np.round(q * 8).astype(np.int32)], 255, cv2.LINE_AA, 3)
    kr = max(3, int(r) | 1)
    m = cv2.GaussianBlur(m, (0, 0), r * .5)
    m = cv2.threshold(m, 118, 255, cv2.THRESH_BINARY)[1]
    m = cv2.GaussianBlur(m, (0, 0), 1.0)
    x, y, w_, h_ = cv2.boundingRect(m)
    if w_ == 0:
        return
    pad = int(.06 * U)
    x0, y0, x1, y1 = max(x - pad, 0), max(y - pad, 0), min(x + w_ + pad, W), min(y + h_ + pad, H)
    mm = m[y0:y1, x0:x1]
    col = np.array(PE.hex2bgr(color), np.float32)
    g = cv2.GaussianBlur(mm, (0, 0), .018 * U).astype(np.float32) / 255
    inner = cv2.erode(mm, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (kr, kr))).astype(np.float32) / 255
    a = mm.astype(np.float32) / 255
    out = frame[y0:y1, x0:x1].astype(np.float32) + g[..., None] * col * .55
    out = out * (1 - a[..., None]) + (col * .78) * a[..., None]
    out = out * (1 - inner[..., None]) + np.minimum(col * 1.04 + 6, 255) * inner[..., None]
    frame[y0:y1, x0:x1] = np.clip(out, 0, 255).astype(np.uint8)

def _cam(s, i, W, H):
    cm = s.get("camara", {})
    x, y = _kf(cm.get("x", .5), i), _kf(cm.get("y", .5), i)
    rot, zoom = _kf(cm.get("rot", 0), i), _kf(cm.get("zoom", 1.0), i, 1.0)
    M = _tr(_rot(_sc(_tr(I3, W / 2, H / 2), zoom), -rot), -x * W, -y * H)
    return M, (x, y, rot, zoom)

def fe_tres(R, s, i, k):
    W, H, U = R.W, R.H, _U(R)
    est = _est(s)
    M, (cx, cy, rot, zoom) = _cam(s, i, W, H)
    _, (px_, py_, prot, pzoom) = _cam(s, i - 1, W, H)
    size = int(max(W, H) * 1.7)
    tex = _bokeh(size, s.get("semilla", 7))
    drift = i * s.get("deriva", .0022) * U
    Mt = _tr(_sc(M, s.get("bokeh_zoom", 1.25)), W / 2 - size / 2 + drift, H / 2 - size / 2 - drift * .5)
    f = cv2.warpAffine(tex, Mt[:2], (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
    fi = s.get("fichas", {})
    n = s.get("n", 3)
    lado = int(round(fi.get("lado", .133) * U))
    paso = fi.get("paso", .25) * U
    fx, fy = fi.get("x", .5) * W, fi.get("y", .44) * H
    ff = fi.get("f", [1, 3, 5])
    act = s.get("activa")
    act_f = s.get("activa_f", 0)
    centros = []
    for j in range(n):
        x = fx + (j - (n - 1) / 2) * paso
        centros.append((x, fy))
        if ff == "desliza":
            p = _EASE["out"](min(max((i - j * 2 + 1) / 12.0, 0), 1))
            x += (1 - p) * W * .6
            al, sc = min(1, p * 2), 1.0
        else:
            f0 = ff[j] if j < len(ff) else 0
            if i < f0:
                continue
            p = min((i - f0 + 1) / 5.0, 1)
            al, sc = p, .6 + .4 * _EASE["back"](p)
        on = act is not None and j == act - 1 and i >= act_f
        spr = _ficha(lado, j + 1, on, est)
        Ms = _tr(_sc(_tr(M, x, fy), sc), -spr.shape[1] / 2, -spr.shape[0] / 2)
        _pega_rgba(f, spr, Ms, al)
    T = _Tinta(W, H)
    fl = s.get("flecha")
    if fl:
        a, (f0, f1) = centros[fl.get("a", 1) - 1], fl["f"]
        prog = (i - f0) / max(f1 - f0, 1)
        if fl.get("desde", "abajo") == "abajo":
            p0, p1, p2 = (a[0] - .30 * U, a[1] + .27 * U), (a[0] - .04 * U, a[1] + .30 * U), (a[0] + .005 * U, a[1] + .115 * U)
        else:
            p0, p1, p2 = (a[0] + .17 * U, a[1] - .225 * U), (a[0] + .03 * U, a[1] - .22 * U), (a[0] + .015 * U, a[1] - .105 * U)
        _flecha(T, est["blanco"], p0, p1, p2, prog, max(2, .0042 * U * zoom), .035 * U * zoom, M)
    T.vuelca(f, glow_px=.009 * U, brillo=.5)
    _textos(f, s, i, R, est, Mcam=M)
    ic = s.get("icono")
    if ic and i >= ic.get("f", 0):
        p = min((i - ic["f"] + 1) / 9.0, 1)
        sc = _kf([[0, .2], [.45, 1.3, "out"], [1, 1.0, "inout"]], p)
        Mi = _sc(_rot(_tr(M, ic["x"] * W, ic["y"] * H), ic.get("rot", 0) + (1 - p) * 10), sc)
        _guardar(f, Mi, ic.get("alto", .2) * U, ic.get("color", est["clave"]), U)
    # látigo: desenfoque según lo que se movió la cámara en este cuadro
    dr = abs(rot - prot)
    dz = abs(zoom / max(pzoom, 1e-6) - 1)
    dp = math.hypot((cx - px_) * W, (cy - py_) * H) * zoom
    if i > 0 and dr > 1.2:
        f = PE.rot_blur(f, min(dr, 14), n=9)
    if i > 0 and dz > .03:
        f = PE.zoom_blur(f, min(dz, .3), n=7)
    elif i > 0 and dp > .02 * U:
        f = PE.dir_blur(f, min(dp, .12 * W), math.degrees(math.atan2((cy - py_) * H, (cx - px_) * W)))
    if s.get("subtitulo"):
        _subtitulo(f, s["subtitulo"], i, R, est, y=s.get("sub_y", .66))
    return f

# ----------------------------------------------------------------------------- gancho cómic
def _rayos(W, H, cx, cy, i, modo, color, U, seed=3):
    rng = np.random.default_rng(seed)
    S = 2
    w, h = W // S, H // S
    c = np.array([cx * w, cy * h])
    Rm = float(math.hypot(w, h)) * 1.1
    rot = i * .12
    if modo == "bn":
        img = np.zeros((h, w, 3), np.uint8)
    else:
        img = np.full((h, w, 3), PE.hex2bgr(color), np.uint8)
        nb = 11
        base = np.sort(rng.uniform(0, 360, nb))
        for j, a0 in enumerate(base):         # cuñas negras con borde en zigzag (rayo)
            wd = rng.uniform(13, 38)
            a0 = a0 + rot
            pts = [c]
            r0 = rng.uniform(.0, .08) * Rm
            for r, da in ((r0, 0), (.33, wd * .15), (.30, wd * .55), (1.0, wd)):
                rr = r * Rm if r > .09 else r0
                pts.append(c + rr * np.array([math.cos(math.radians(a0 + da)), math.sin(math.radians(a0 + da))]))
            for r, da in ((1.0, -wd * .1), (.36, -wd * .45), (.40, -wd * .1)):
                pts.append(c + r * Rm * np.array([math.cos(math.radians(a0 + da)), math.sin(math.radians(a0 + da))]))
            cv2.fillPoly(img, [np.round(np.array(pts) * 8).astype(np.int32)], (0, 0, 0), cv2.LINE_AA, 3)
        for _ in range(4):                    # rayos (relámpagos) negros sueltos
            a = math.radians(rng.uniform(0, 360) + rot)
            r0, r1 = rng.uniform(.12, .2) * Rm, rng.uniform(.34, .5) * Rm
            u = np.array([math.cos(a), math.sin(a)]); v = np.array([-u[1], u[0]])
            wz = rng.uniform(.018, .03) * Rm
            zz = [c + u * r0, c + u * (r0 + (r1 - r0) * .55) + v * wz, c + u * (r0 + (r1 - r0) * .45) + v * wz * .25,
                  c + u * r1 + v * wz * .6, c + u * (r0 + (r1 - r0) * .5) - v * wz * .35, c + u * (r0 + (r1 - r0) * .6) + v * wz * .3]
            cv2.fillPoly(img, [np.round(np.array(zz) * 8).astype(np.int32)], (0, 0, 0), cv2.LINE_AA, 3)
    rng2 = np.random.default_rng(seed * 100 + i // 2)      # las agujas blancas «hierven» cada 2 cuadros
    for _ in range(70 if modo == "bn" else 16):
        a = math.radians(rng2.uniform(0, 360))
        r1 = rng2.uniform(.25, .6) * Rm * (.6 if modo == "bn" else 1)
        wd = math.radians(rng2.uniform(.35, 1.5) * (1.6 if modo == "bn" else 1))
        p = [c + r1 * np.array([math.cos(a), math.sin(a)]), c + Rm * np.array([math.cos(a - wd), math.sin(a - wd)]),
             c + Rm * np.array([math.cos(a + wd), math.sin(a + wd)])]
        cv2.fillPoly(img, [np.round(np.array(p) * 8).astype(np.int32)], (255, 255, 255), cv2.LINE_AA, 3)
    img = cv2.resize(img, (W, H), interpolation=cv2.INTER_LINEAR)
    if modo != "bn":                       # halo suave del amarillo sobre el negro
        g = cv2.GaussianBlur(cv2.resize(img, (W // 8, H // 8), interpolation=cv2.INTER_AREA), (0, 0), 5)
        img = cv2.addWeighted(img, 1.0, cv2.resize(g, (W, H)), .28, 0)
    return img

def _llamas(W, H, i, color):
    rng = np.random.default_rng(11)
    n = cv2.resize(rng.random((9, 16)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
    M = np.float32([[1, .9, -H * .5 + i * W * .12], [0, 1, 0]])
    n = cv2.warpAffine(n, M, (W, H), borderMode=cv2.BORDER_REFLECT_101)
    base = np.array(PE.hex2bgr(color), np.float32)
    f = np.empty((H, W, 3), np.uint8)
    f[:] = np.clip(base * .93, 0, 255)
    f[n > .56] = np.clip(base * 1.0 + np.array([40, 22, 6]), 0, 255)
    return f

def _figura(frame, R, s, fg, i, est, U, M):
    W, H = R.W, R.H
    t = fg.get("in", 0) + i / R.fps
    img = R.source(fg["src"]).frame(t)
    mt = R.source(fg["matte"]).frame(t)
    mt = mt[..., 0] if mt.ndim == 3 else mt
    sh, sw = img.shape[:2]
    rc = fg.get("recorta", [0, 0, 1, 1])          # x0, y0, x1, y1 de la fuente
    X0, Y0, X1, Y1 = int(rc[0] * sw), int(rc[1] * sh), int(rc[2] * sw), int(rc[3] * sh)
    img, mt = img[Y0:Y1, X0:X1], mt[Y0:Y1, X0:X1]
    hh = int(fg.get("alto", .95) * H)
    ww = int(hh * img.shape[1] / img.shape[0])
    img = cv2.resize(img, (ww, hh), interpolation=cv2.INTER_CUBIC)
    mt = cv2.resize(mt, (ww, hh), interpolation=cv2.INTER_LINEAR)
    mt = cv2.GaussianBlur(mt, (0, 0), 2.0)
    mt = np.clip((mt.astype(np.float32) - 90) * 3.2, 0, 255).astype(np.uint8)
    pad = int(.05 * U)
    mt = cv2.copyMakeBorder(mt, pad, 0, pad, pad, cv2.BORDER_CONSTANT, value=0)
    img = cv2.copyMakeBorder(img, pad, 0, pad, pad, cv2.BORDER_REPLICATE)
    x, base = fg.get("x", .5) * W, fg.get("base", 1.0) * H
    Mf = _tr(M, x - img.shape[1] / 2, base - img.shape[0])
    if fg.get("modo", "recorte") == "silueta":
        c1 = np.array(PE.hex2bgr(fg.get("color", "#f7b21e")), np.float32)
        hh2, ww2 = mt.shape
        yy, xx = np.mgrid[0:hh2, 0:ww2].astype(np.float32)
        hot = np.clip(1 - np.sqrt(((xx - ww2 * .5) / (ww2 * .22)) ** 2 + ((yy - hh2 * 1.0) / (hh2 * .42)) ** 2), 0, 1) ** .8
        fill = c1 * (1 - hot[..., None]) + np.array([235, 245, 255], np.float32) * hot[..., None]
        halo = cv2.GaussianBlur(mt, (0, 0), .028 * U)
        hl = np.dstack([np.full(mt.shape + (3,), 0, np.uint8), halo])
        hl[..., :3] = (c1 * .9).astype(np.uint8)
        _pega_rgba(frame, hl, Mf, .75 * fg.get("halo", 1.0), add=True)
        _pega_rgba(frame, np.dstack([fill.astype(np.uint8), mt]), Mf)
    else:
        kk = max(3, int(fg.get("contorno", .011) * U) * 2 + 1)
        out = cv2.dilate(mt, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (kk, kk)))
        out = cv2.GaussianBlur(out, (0, 0), 1.2)
        _pega_rgba(frame, np.dstack([np.full(mt.shape + (3,), 255, np.uint8), out]), Mf)
        _pega_rgba(frame, np.dstack([img, mt]), Mf)

def fe_comic(R, s, i, k):
    W, H, U = R.W, R.H, _U(R)
    est = _est(s)
    ll = s.get("llamas", 0)
    if i < ll:
        return _llamas(W, H, i, est["clave"])
    fondo = s.get("fondo", "rayos")
    if isinstance(fondo, list):
        cur = fondo[0][1]
        for f0, nm in fondo:
            if i >= f0:
                cur = nm
        fondo = cur
    cx, cy = s.get("centro", [.4, .45])
    zoom = _kf(s.get("camara", {}).get("zoom", 1.0), i, 1.0)
    M = _tr(_sc(_tr(I3, cx * W, cy * H), zoom), -cx * W, -cy * H)
    if fondo == "negro":
        f = np.zeros((H, W, 3), np.uint8)
    else:
        f = _rayos(W, H, cx, cy, i, fondo, s.get("rayo", est["rayo"]), U, s.get("semilla", 3))
        if zoom != 1.0:
            f = cv2.warpAffine(f, M[:2], (W, H), borderMode=cv2.BORDER_REFLECT_101)
    def tarjetas(capa):
        for c in s.get("tarjetas", []):
            if c.get("capa", "atras") != capa or i < c.get("f", 0) or (fondo == "negro" and not c.get("siempre")):
                continue
            j = i - c.get("f", 0)
            p = min((j + 1) / 6.0, 1)
            cw = int(c.get("w", .3) * U)
            chh = int(cw * c.get("asp", .7))
            t_in = c.get("in", 0)
            flash = 0
            if c.get("cambia"):
                t_in += (j // c["cambia"]) * c.get("salto", 1.1)
                if j >= c["cambia"] and j % c["cambia"] < 2:
                    flash = 1
            src = R.source(c["src"]).frame(t_in + j / R.fps)
            sh, sw = src.shape[:2]
            asp = cw / chh
            cw0, ch0 = (sh * asp, sh) if sw / sh > asp else (sw, sw / asp)
            crop = src[int((sh - ch0) / 2):int((sh + ch0) / 2), int((sw - cw0) / 2):int((sw + cw0) / 2)]
            card = cv2.resize(crop, (cw, chh), interpolation=cv2.INTER_AREA)
            if c.get("gris", True):          # la película de archivo desteñida se pasa a gris neutro
                gcar = cv2.cvtColor(card, cv2.COLOR_BGR2GRAY)
                card = cv2.merge([gcar, gcar, gcar])
            if flash:
                card = cv2.addWeighted(card, .25, np.full_like(card, 255), .75, 0)
            bd = max(2, int(.005 * U))
            card = cv2.copyMakeBorder(card, bd, bd, bd, bd, cv2.BORDER_CONSTANT, value=PE.hex2bgr(c.get("borde", est["clave"])))
            sc = .35 + .65 * _EASE["back"](p)
            x = c["x"] * W + (1 - _EASE["out"](p)) * (cx - c["x"]) * W * .7 + j * c.get("vx", .0004) * W
            y = c["y"] * H + (1 - _EASE["out"](p)) * (cy - c["y"]) * H * .7
            Mc = _tr(_sc(_rot(_tr(M, x, y), c.get("rot", 0) + (1 - p) * 14), sc), -card.shape[1] / 2, -card.shape[0] / 2)
            _pega_rgba(f, card, Mc, min(1, p * 2))
    tarjetas("atras")
    fg = s.get("figura")
    if fg:
        fgm = dict(fg)
        if fondo == "negro" and fg.get("modo_negro"):
            fgm["modo"] = fg["modo_negro"]
        _figura(f, R, s, fgm, i, est, U, M)
    tarjetas("frente")
    _textos(f, s, i, R, est, Mcam=M, sombra=.0 if fondo == "negro" else .8)
    for f0, tipo in s.get("flash", []):
        if f0 <= i < f0 + 3:
            if tipo == "negativo":
                f = cv2.bitwise_not(f)
                if i > f0:
                    f = PE.zoom_blur(f, .35, n=9)
            else:
                f = cv2.addWeighted(f, .3, np.full_like(f, 255), .7, 0)
    zs = s.get("sale_latigo", 0)
    if zs and i >= s["dur"] - zs:
        f = PE.zoom_blur(f, .12 * (i - (s["dur"] - zs) + 1), n=9)
    return f

# ----------------------------------------------------------------------------- persona a cámara
def _cover(src, W, H, foco=(.5, .5), zoom=1.0):
    sh, sw = src.shape[:2]
    asp = W / H
    cw, ch = (sh * asp, sh) if sw / sh > asp else (sw, sw / asp)
    cw, ch = cw / zoom, ch / zoom
    x0 = min(max(foco[0] * sw - cw / 2, 0), sw - cw)
    y0 = min(max(foco[1] * sh - ch / 2, 0), sh - ch)
    M = np.float32([[W / cw, 0, -x0 * W / cw], [0, H / ch, -y0 * H / ch]])
    return cv2.warpAffine(src, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT_101)

def fe_cabeza(R, s, i, k):
    W, H, U = R.W, R.H, _U(R)
    est = _est(s)
    lt = s.get("latigo", 4)
    z = _kf(s.get("zoom", 1.2), i, 1.2)
    p = min(i / max(lt, 1), 1) if lt else 1
    f = _cover(_src_frame(R, s, i), W, H, s.get("foco", (.5, .45)), z * (1 + .35 * (1 - _EASE["out"](p))))
    tn = s.get("tinte")
    if tn:                                # baño de color (el original es una sala azul)
        g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
        lut = PE.build_lut([[0, "#05060f"], [.45, tn], [1, "#f4f6ff"]])
        col = cv2.LUT(cv2.merge([g, g, g]), lut)
        f = cv2.addWeighted(f, 1 - s.get("tinte_mix", .7), col, s.get("tinte_mix", .7), 0)
    if s.get("ganancia"):
        f = cv2.convertScaleAbs(f, alpha=s["ganancia"], beta=s.get("levanta", 0))
    if lt and i < lt:
        f = PE.dir_blur(f, (1 - p) * .09 * W, 0)
        f = PE.zoom_blur(f, (1 - p) * .25, n=7)
    _textos(f, s, i, R, est, sombra=s.get("sombra", .35))
    if s.get("subtitulo"):
        _subtitulo(f, s["subtitulo"], i, R, est, y=s.get("sub_y", .66), px=s.get("sub_px", .04))
    return f

# ----------------------------------------------------------------------------- interfaz genérica
_ui_cache = {}
def _ui(s, i, est, fps):
    """Interfaz oscura genérica (1600×1200): buscador, fila de resultado y caja de instrucción que se escribe sola."""
    busca, pide = s.get("busca", "editor de video"), s.get("pide", "Une mis clips en orden y genera el audio.")
    nb = int(min(len(busca), max(0, (i - s.get("busca_f", 4)) / s.get("cps_f", 3.0))))
    npd = int(min(len(pide), max(0, (i - s.get("pide_f", 60)) / s.get("cps_f2", 1.2))))
    key = (busca[:nb], pide[:npd], s.get("titulo"), tuple(s.get("fila", [])), (i // 15) % 2)
    if key in _ui_cache:
        return _ui_cache[key]
    Wc, Hc = 1600, 1200
    im = Image.new("RGB", (Wc, Hc), (36, 36, 38))
    d = ImageDraw.Draw(im)
    f1, f2, f3 = PE.font("Inter-SemiBold", 30), PE.font("Inter-Medium", 22), PE.font("Inter-Regular", 19)
    d.text((120, 330), s.get("titulo", "Conectores"), font=f1, fill=(236, 236, 240))
    d.rounded_rectangle((330, 326, 520, 372), 12, fill=(44, 44, 48))
    d.text((352, 338), "Tuyos", font=f3, fill=(150, 150, 158))
    d.text((440, 338), "Explorar", font=f3, fill=(150, 150, 158))
    d.rounded_rectangle((900, 322, 1330, 376), 14, fill=(22, 22, 24), outline=(70, 120, 255), width=3)
    d.ellipse((922, 340, 940, 358), outline=(170, 170, 178), width=2)
    d.line((938, 356, 946, 364), fill=(170, 170, 178), width=2)
    d.text((960, 336), busca[:nb], font=f2, fill=(232, 232, 236))
    if key[4] == 0:
        cx = 960 + d.textlength(busca[:nb], font=f2) + 3
        d.line((cx, 334, cx, 364), fill=(232, 232, 236), width=2)
    d.text((1296, 334), "×", font=f2, fill=(200, 200, 206))
    for xx in (1360, 1374, 1388):
        d.line((xx, 336, xx, 362), fill=(170, 170, 178), width=2)
    fila = s.get("fila", ["Editor de video", "Conector · edita tus clips por instrucciones en una línea de tiempo"])
    if nb >= min(4, len(busca)):
        d.rounded_rectangle((120, 410, 1480, 500), 14, fill=(33, 33, 36))
        d.rounded_rectangle((140, 430, 190, 480), 10, fill=(48, 48, 52))
        d.rectangle((156, 446, 164, 464), outline=(200, 200, 206), width=2)
        d.rectangle((166, 440, 176, 452), outline=(200, 200, 206), width=2)
        d.text((212, 426), fila[0], font=f2, fill=(236, 236, 240))
        tw = d.textlength(fila[0], font=f2)
        d.rounded_rectangle((226 + tw, 428, 346 + tw, 454), 8, fill=(46, 46, 50))
        d.text((238 + tw, 431), "Comunidad", font=PE.font("Inter-Medium", 16), fill=(170, 170, 178))
        d.text((360 + tw, 431), "Nuevo", font=PE.font("Inter-SemiBold", 16), fill=(90, 140, 255))
        d.text((212, 462), fila[1], font=f3, fill=(140, 140, 148))
    d.rounded_rectangle((300, 760, 1300, 900), 22, fill=(38, 38, 41), outline=(52, 52, 56), width=2)
    d.text((330, 786), pide[:npd] + ("|" if key[4] == 0 and npd < len(pide) and npd > 0 else ""), font=f2, fill=(228, 228, 232))
    d.text((330, 848), "+", font=f1, fill=(170, 170, 178))
    if npd >= len(pide):
        d.rounded_rectangle((1236, 842, 1276, 882), 10, fill=(222, 86, 64))
        d.polygon([(1256, 852), (1246, 866), (1266, 866)], fill=(255, 255, 255))
    d.text((330, 916), "Proyecto o carpeta ▾", font=f3, fill=(120, 120, 128))
    out = cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2BGR)
    if len(_ui_cache) > 40:
        _ui_cache.clear()
    _ui_cache[key] = out
    return out

_pm_cache = {}
def fe_pantalla(R, s, i, k):
    W, H, U = R.W, R.H, _U(R)
    est = _est(s)
    ui = _ui(s, i, est, R.fps)
    hc, wc = ui.shape[:2]
    cm = s.get("camara", {})
    x, y, z = _kf(cm.get("x", .5), i), _kf(cm.get("y", .5), i), _kf(cm.get("zoom", 1.6), i, 1.6)
    giro = _kf(cm.get("giro", 0), i)
    base = max(W / wc, H / hc) * z
    # perspectiva leve: un lado se aleja
    src = np.float32([[0, 0], [wc, 0], [wc, hc], [0, hc]])
    P = np.float64([[base, 0, W / 2 - x * wc * base], [0, base, H / 2 - y * hc * base], [0, 0, 1]])
    dst = (P[:2] @ np.vstack([src.T, np.ones(4)])).T
    kx = giro * .0009
    c0 = np.array([W / 2, H / 2])
    out = []
    for p_ in dst:
        w_ = 1 + kx * (p_[0] - c0[0])
        out.append(c0 + (p_ - c0) / w_)
    Mp = cv2.getPerspectiveTransform(src, np.float32(out))
    f = cv2.warpPerspective(ui, Mp, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    key = (W, H)
    if key not in _pm_cache:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        dd = np.sqrt(((xx - W / 2) / (W * .46)) ** 2 + ((yy - H * .5) / (H * .50)) ** 2)
        bl = np.clip((dd - .45) / .55, 0, 1)
        vg = 1 - .5 * np.clip((dd - .3) / .8, 0, 1) ** 1.3
        _pm_cache[key] = ((bl * 255).astype(np.uint8), (vg * 255).astype(np.uint8))
    bl, vg = _pm_cache[key]
    soft = cv2.resize(cv2.GaussianBlur(cv2.resize(f, (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), .006 * U),
                      (W, H))
    b3 = cv2.merge([bl, bl, bl])
    f = cv2.add(cv2.multiply(f, cv2.bitwise_not(b3), scale=1 / 255), cv2.multiply(soft, b3, scale=1 / 255))
    f = cv2.multiply(f, cv2.merge([vg, vg, vg]), scale=1 / 255)
    if s.get("subtitulo"):
        _subtitulo(f, s["subtitulo"], i, R, est, y=s.get("sub_y", .66), px=s.get("sub_px", .04))
    return f

# ----------------------------------------------------------------------------- gráficos sobre cualquier plano
def gfx_palabra(frame, g, lf, W, H, seed, R):
    _subtitulo(frame, g["palabras"], lf, R, _est(g), x=g.get("x", .5), y=g.get("y", .66), px=g.get("px", .04),
               sombra=g.get("sombra", .75), brillo=g.get("brillo", .25))

def gfx_texto(frame, g, lf, W, H, seed, R):
    _textos(frame, g, lf, R, _est(g), sombra=g.get("sombra", .35))

SHOTS = {"fe_lente": fe_lente, "fe_tres": fe_tres, "fe_comic": fe_comic, "fe_cabeza": fe_cabeza, "fe_pantalla": fe_pantalla}
GFX = {"fe_palabra": gfx_palabra, "fe_texto": gfx_texto}
TRANS = {}
POST = {}
