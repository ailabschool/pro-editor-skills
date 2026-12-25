"""tl_texto_lateral_tv: «cabeza parlante con texto lateral y TV antigua» (video-ensayo, ref. Dfa75PJgdta).

Complementa a cc_cabeza_cortes (de ahí se reutilizan `cc_cabeza` para los planos de cámara web y `cc_texto`
para el subtítulo pequeño). Aquí solo está lo nuevo:

Escenas (SHOTS):
  tl_estudio   persona recortada (MediaPipe o matte ya hecho) sobre pared de estudio oscura #1a1b20, con la mesa
               del material apenas visible; deja el espacio libre para el texto lateral
  tl_set       toma filmada en un set, corrida hacia un lado y fundida a pared oscura: abre el espacio libre para el
               texto aunque la toma original venga llena (sin recortar a la persona)
  tl_tv        cuarto oscuro dibujado por código con televisores CRT; la pantalla principal muestra clips o
               imágenes que cambian por corte (a 12 fps, opcional paleta de cartel), halo, empuje lento del
               cuarto y la persona recortada fija en primer plano. Con "set": {img, pantalla} el cuarto es una foto o
               un cuadro filmado con una tele de verdad; {"apaga": true} en `pantallas` la apaga como un tubo
Gráficos (GFX):
  tl_lateral   palabras GRANDES gris azulado translúcido que se reemplazan en el mismo lugar; «cola» de 1 cuadro
               sobre el plano siguiente; elemento «marca» (rótulo dibujado por código en lugar de una palabra);
               `detras: true` las mete detrás de la persona
  tl_bloque    bloque blanco en negrita a dos tamaños (línea chica arriba + palabra grande), palabras que
               aparecen en su sitio; el primer cuadro de cada palabra entra a 50 %
Efectos por plano (POST):
  tl_destello  cuadro 0 del plano quemado a blanco (el texto queda encima), cuadro 1 con +7 %

Todo en uint8 + OpenCV. PE lo inyecta el cargador.
"""
import os, math
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
PE = globals().get("PE")

_KIT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONTS = os.path.join(_KIT, "fonts")
_MODELS_HERE = os.path.join(os.path.dirname(_KIT), "models")
MODELS = os.environ.get("CC_MODELS") or next((p for p in (_MODELS_HERE, os.path.join(_KIT, "models"), "/home/claude/tools/models")
                                              if os.path.exists(os.path.join(p, "selfie_segmenter.tflite"))), _MODELS_HERE)
SEG_URL = "https://storage.googleapis.com/mediapipe-models/image_segmenter/selfie_segmenter/float16/latest/selfie_segmenter.tflite"

GRIS = "#acc7db"          # con alpha .5 sobre #1a1b20 da el #63717d medido
PARED = "#1a1b20"
TONO_PIEL = [[0, "#07080a"], [.22, "#2a2523"], [.55, "#8d7566"], [.82, "#d9bfab"], [1, "#f6ece2"]]   # B/N -> piel cálida en clave baja
TONO_FRIO = [[0, "#08090c"], [.5, "#4c525c"], [1, "#aab2bd"]]

# ----------------------------------------------------------------------------- utilidades
def _lut(stops):
    xs = [int(round(p * 255)) for p, _ in stops]
    cols = np.array([PE.hex2bgr(c) for _, c in stops], np.float32)
    return np.stack([np.interp(np.arange(256), xs, cols[:, c]) for c in range(3)], 1).astype(np.uint8)

_LUTS = {}
def _tone(gray, stops):
    key = str(stops)
    if key not in _LUTS:
        _LUTS[key] = _lut(stops)
    return _LUTS[key][gray]

def _kf(v, p):
    return v[0] + (v[1] - v[0]) * p if isinstance(v, (list, tuple)) else v

def _v(W, H):
    """True si el cuadro no es apaisado (9:16, 4:5, 1:1): no hay «lado» libre junto a la persona, así que los valores
    por defecto pasan el texto al tercio alto, la persona al centro-abajo y el televisor arriba al centro."""
    return PE.fmt(W, H) != "h"

_SEG = {}
def _segmenter():
    if "s" not in _SEG:
        mp_ = os.path.join(MODELS, "selfie_segmenter.tflite")
        if not os.path.exists(mp_):
            os.makedirs(MODELS, exist_ok=True)
            import urllib.request
            urllib.request.urlretrieve(SEG_URL, mp_)
        import mediapipe as mp
        from mediapipe.tasks.python import vision, BaseOptions
        opt = vision.ImageSegmenterOptions(base_options=BaseOptions(model_asset_path=mp_), output_confidence_masks=True)
        _SEG["s"] = (mp, vision.ImageSegmenter.create_from_options(opt))
    return _SEG["s"]

_MASKC = {}
def matte_persona(frame, key=None):
    """Máscara uint8 (255 = persona) de un cuadro BGR, con MediaPipe selfie_segmenter (se guarda por clave)."""
    if key is not None and key in _MASKC:
        return _MASKC[key]
    mp, seg = _segmenter()
    H, W = frame.shape[:2]
    sm = cv2.resize(frame, (512, int(512 * H / W)), interpolation=cv2.INTER_AREA)
    res = seg.segment(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(cv2.cvtColor(sm, cv2.COLOR_BGR2RGB))))
    c = np.squeeze(res.confidence_masks[0].numpy_view()).astype(np.float32)
    m = cv2.resize((np.clip((c - .4) / .3, 0, 1) * 255).astype(np.uint8), (W, H), interpolation=cv2.INTER_LINEAR)
    if key is not None:
        if len(_MASKC) > 60:           # cada máscara pesa ~2 MB: con 600 un render largo se quedaba sin memoria
            _MASKC.clear()
        _MASKC[key] = m
    return m

def _capa_persona(R, p, i, W, H):
    """Coloca el material de la persona en el lienzo. p: src, in, speed, flip, box [cx, cy, alto] (centro y alto del
    material en fracción del cuadro), matte (video de máscara opcional), encoge (px a 1080), tono | color:"natural",
    ganancia, nitidez. Devuelve (persona BGR, máscara uint8, gris del material colocado, cobertura uint8)."""
    t = p.get("in", 0) + i / R.fps * p.get("speed", 1.0)
    src = R.source(p["src"]).frame(t)
    if p.get("recorte"):                              # [x0, y0, x1, y1] del material (para dejar fuera a otra persona)
        c = p["recorte"]; hh_, ww_ = src.shape[:2]
        src = np.ascontiguousarray(src[int(c[1] * hh_):int(c[3] * hh_), int(c[0] * ww_):int(c[2] * ww_)])
    key = (p["src"], round(t * R.fps), str(p.get("recorte")))
    if p.get("matte"):
        m = R.source(p["matte"]).frame(t)
        m = m[..., 1] if m.ndim == 3 else m
        if m.shape[:2] != src.shape[:2]:
            m = cv2.resize(m, (src.shape[1], src.shape[0]))
    else:
        m = matte_persona(src, key)
    if p.get("recorte_pluma"):                        # funde la orilla izquierda del recorte (una mano que entra a medias)
        n_ = max(int(p["recorte_pluma"] * m.shape[1]), 2); m = m.copy()
        m[:, :n_] = (m[:, :n_].astype(np.float32) * np.linspace(0, 1, n_, dtype=np.float32)[None] ** 1.5).astype(np.uint8)
    if p.get("flip"):
        src = cv2.flip(src, 1); m = cv2.flip(m, 1)
    sh, sw = src.shape[:2]
    cx, cy, hh = p.get("box", [.50, .66, .95] if _v(W, H) else [.68, .55, 1.1])
    jit = p.get("pulso", .0012)
    cx += math.sin(i * .19 + 1.3) * jit; cy += math.cos(i * .15) * jit
    sc = hh * H / sh
    M = np.float32([[sc, 0, cx * W - sc * sw / 2], [0, sc, cy * H - sc * sh / 2]])
    F = cv2.warpAffine(src, M, (W, H), flags=cv2.INTER_CUBIC if sc > 1 else cv2.INTER_AREA, borderMode=cv2.BORDER_CONSTANT)
    Mk = cv2.warpAffine(m, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    cov = cv2.warpAffine(np.full((sh, sw), 255, np.uint8), M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    e = int(round(p.get("encoge", 3) * H / 1080))
    if e > 0:
        Mk = cv2.erode(Mk, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * e + 1, 2 * e + 1)))
    Mk = cv2.GaussianBlur(Mk, (0, 0), max(1.0, p.get("pluma", 2.5) * H / 1080))
    gray = cv2.cvtColor(F, cv2.COLOR_BGR2GRAY)
    if p.get("color") == "natural":
        P = F
    else:
        P = _tone(gray, p.get("tono", TONO_PIEL))
    if p.get("nitidez", .6) > 0 and sc > 1.2:
        P = cv2.addWeighted(P, 1 + p.get("nitidez", .6), cv2.GaussianBlur(P, (0, 0), 1.2 * sc), -p.get("nitidez", .6), 0)
    if p.get("ganancia", 1.0) != 1.0:
        P = cv2.convertScaleAbs(P, alpha=p["ganancia"])
    return P, Mk, gray, cov

def _mezcla(a, b, m):
    """a*m + b*(1-m) con m uint8 de un canal."""
    m3 = cv2.merge([m, m, m]).astype(np.uint16)
    return ((a.astype(np.uint16) * m3 + b.astype(np.uint16) * (255 - m3)) // 255).astype(np.uint8)

_PARED = {}
def _pared(W, H, color, luz, cx, cy):
    key = (W, H, color, luz, round(cx, 2), round(cy, 2))
    if key not in _PARED:
        yy, xx = np.mgrid[0:H // 4, 0:W // 4].astype(np.float32)
        d = np.sqrt(((xx - cx * W / 4) / (W / 4 * .55)) ** 2 + ((yy - cy * H / 4) / (H / 4 * .8)) ** 2)
        g = np.clip(1 - d, 0, 1) ** 1.5 * luz
        base = np.array(PE.hex2bgr(color), np.float32)
        im = np.clip(base[None, None] * (1 + g[..., None]), 0, 255).astype(np.uint8)
        _PARED[key] = cv2.resize(im, (W, H), interpolation=cv2.INTER_CUBIC)
    return _PARED[key]

# ----------------------------------------------------------------------------- escena: estudio oscuro
def s_estudio(R, s, i, k):
    """Persona en estudio oscuro. Claves de _capa_persona (src, in, flip, box, matte, tono, color) y además:
    pared "#1a1b20", luz .35 (charco de luz detrás de la persona), fondo 0 (cuánto del cuarto original se asoma),
    mesa (fracción del alto del cuadro donde empieza la mesa: madera dibujada a todo lo ancho + la del material),
    mesa_luz .55, mesa_color, mesa_tono, recorte [x0,y0,x1,y1] del material."""
    W, H = R.W, R.H
    P, M, gray, cov = _capa_persona(R, s, i, W, H)
    R._tl_mask = M
    cx, cy, hh = s.get("box", [.50, .66, .95] if _v(W, H) else [.68, .55, 1.1])
    bg = _pared(W, H, s.get("pared", PARED), s.get("luz", .35), cx, cy - .1).copy()
    covf = cv2.GaussianBlur(cv2.erode(cov, np.ones((1, int(.12 * W)), np.uint8)), (0, 0), .045 * W)
    fd = s.get("fondo", 0)
    if fd > 0:                                        # deja asomar el cuarto original (0 = pared lisa, como el original)
        room = _tone(cv2.GaussianBlur(gray, (0, 0), .006 * W), s.get("tono_fondo", TONO_FRIO))
        bg = _mezcla(room, bg, cv2.convertScaleAbs(covf, alpha=fd))
    if s.get("mesa") is not None:
        y0 = int(s["mesa"] * H)
        r_ = max(int(.012 * H), 2)
        # mesa de madera oscura a todo lo ancho (dibujada) + la mesa del material encima, difuminada a los lados
        tabla = np.zeros((H - y0, W, 3), np.uint8)
        c0 = np.array(PE.hex2bgr(s.get("mesa_color", "#3a2114")), np.float32)
        for j in range(H - y0):
            tabla[j] = np.clip(c0 * (1.15 - .75 * j / max(H - y0, 1)), 0, 255)
        tabla[:r_] = np.clip(c0 * 1.7, 0, 255)
        bg[y0:] = tabla
        a = np.zeros((H, W), np.uint8)
        a[y0:] = cv2.convertScaleAbs(covf[y0:], alpha=s.get("mesa_luz", .55))
        mesa = _tone(gray, s.get("mesa_tono", [[0, "#060607"], [.5, "#5a4034"], [1, "#b99680"]]))
        bg = _mezcla(mesa, bg, a)
    return _mezcla(P, bg, M)

# ----------------------------------------------------------------------------- escena: toma filmada con pared abierta
_FUNDE = {}
def s_set(R, s, i, k):
    """Toma filmada colocada en box [cx, cy, alto] (centro y alto del clip en fracción del cuadro) sobre pared oscura; las orillas
    que quedan dentro del cuadro se funden: funde {izq, der, arr, aba} = tramo de fundido en fracción del cuadro (hueco = cuánto
    se come antes de empezar a fundir por la izquierda). Claves: src, in,
    speed, flip, pared, luz, empuje [1, 1.03] (con pivote en la caja), post para etalonar."""
    W, H = R.W, R.H
    src = R.source(s["src"]).frame(s.get("in", 0) + i / R.fps * s.get("speed", 1.0))
    if s.get("flip"):
        src = cv2.flip(src, 1)
    sh, sw = src.shape[:2]
    cx, cy, al = s.get("box", [.5, .60, .80] if _v(W, H) else [.64, .5, 1.0])
    e = _kf(s.get("empuje", [1.0, 1.0]), i / max(s["dur"] - 1, 1))
    px, py = s.get("pivote", [cx, cy])
    z = al * H / sh * e
    ox = (px + (cx - px) * e) * W - z * sw / 2; oy = (py + (cy - py) * e) * H - z * sh / 2
    f = cv2.warpAffine(src, np.float32([[z, 0, ox], [0, z, oy]]), (W, H), flags=cv2.INTER_AREA if z < .8 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    bg = _pared(W, H, s.get("pared", PARED), s.get("luz", .25), cx, cy)
    x0, y0, x1, y1 = ox / W, oy / H, (ox + z * sw) / W, (oy + z * sh) / H
    fd = s.get("funde", {})
    key = (W, H, round(x0, 3), round(y0, 3), round(x1, 3), round(y1, 3), str(fd))
    if key not in _FUNDE:
        if len(_FUNDE) > 8:
            _FUNDE.clear()
        xx = np.linspace(0, 1, W, dtype=np.float32); yy = np.linspace(0, 1, H, dtype=np.float32)
        sua = lambda v: (lambda q: q * q * (3 - 2 * q))(np.clip(v, 0, 1))
        mx = np.ones(W, np.float32); my = np.ones(H, np.float32)
        if x0 > .001: mx *= sua((xx - x0 - fd.get("hueco", 0)) / max(fd.get("izq", .28), .01))
        if x1 < .999: mx *= sua((x1 - xx) / max(fd.get("der", .28), .01))
        if y0 > .001: my *= sua((yy - y0) / max(fd.get("arr", .12), .01))
        if y1 < .999: my *= sua((y1 - yy) / max(fd.get("aba", .12), .01))
        _FUNDE[key] = (np.outer(my, mx) * 255).astype(np.uint8)
    return _mezcla(f, bg, _FUNDE[key])

# ----------------------------------------------------------------------------- escena: cuarto con televisores
def _superelipse(w, h, n=5.5):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    d = np.abs((xx - (w - 1) / 2) / (w / 2)) ** n + np.abs((yy - (h - 1) / 2) / (h / 2)) ** n
    return (np.clip((1 - d) * min(w, h) * .12, 0, 1) * 255).astype(np.uint8)

def _tele(d, x0, y0, x1, y1, panel=.24, cuerpo=(30, 31, 36), z=1.0, lado="der"):
    """Televisor apagado: caja, pantalla oscura con reflejo, panel de perillas."""
    d.rounded_rectangle([x0, y0, x1, y1], radius=int(.03 * (x1 - x0)), fill=cuerpo, outline=(52, 53, 60), width=max(1, int(2 * z)))
    pw = (x1 - x0) * panel
    sx0, sx1 = (x0, x1 - pw) if lado == "der" else (x0 + pw, x1)
    mg = .07 * (y1 - y0)
    d.rounded_rectangle([sx0 + mg, y0 + mg, sx1 - mg * .6, y1 - mg], radius=int(.12 * (y1 - y0)), fill=(11, 12, 15), outline=(22, 23, 27), width=max(1, int(2 * z)))
    # reflejo tenue
    d.ellipse([sx0 + mg * 2.2, y0 + mg * 2, sx0 + mg * 2.2 + (sx1 - sx0) * .28, y0 + mg * 2 + (y1 - y0) * .12], fill=(24, 25, 30))
    px0 = x1 - pw if lado == "der" else x0
    r = pw * .26
    d.ellipse([px0 + pw / 2 - r, y0 + mg * 1.4, px0 + pw / 2 + r, y0 + mg * 1.4 + 2 * r], fill=(20, 21, 25), outline=(60, 61, 68), width=max(1, int(2 * z)))
    d.rectangle([px0 + pw * .22, y0 + mg * 1.4 + 2.6 * r, px0 + pw * .78, y1 - mg * 1.3], fill=(21, 22, 26))

_ROOM = {}
def _cuarto_set(W, H, s, tv):
    """Cuarto a partir de una imagen con una tele de verdad. set: {img, pantalla: [x0, y0, x1, y1] (fracción de la imagen),
    luz: 1 (exposición), pared: "#…" (con qué se rellena lo que la imagen no alcanza)}. La imagen se escala para que su pantalla
    caiga en `tv`; las orillas se funden a la pared."""
    st = s["set"]; Z = s.get("zmax", 1.12)
    path = PE.media(st["img"]); path = path if os.path.isabs(path) else os.path.join(s.get("_base", "."), path)
    key = ("set", W, H, tuple(tv), str(st), Z, path)
    if key not in _ROOM:
        im = cv2.imread(path, cv2.IMREAD_COLOR)
        if im is None:
            raise SystemExit(PE._falta(path))
        ih, iw = im.shape[:2]
        x0, y0, x1, y1 = [a * b for a, b in zip(st["pantalla"], (iw, ih, iw, ih))]
        W0, H0 = int(W * Z), int(H * Z)
        z = tv[2] * W0 / (x1 - x0)
        ox, oy = tv[0] * W0 - z * (x0 + x1) / 2, tv[1] * H0 - z * (y0 + y1) / 2
        f = cv2.warpAffine(im, np.float32([[z, 0, ox], [0, z, oy]]), (W0, H0), flags=cv2.INTER_AREA if z < .8 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        if st.get("luz", 1.0) != 1.0:
            f = cv2.convertScaleAbs(f, alpha=st["luz"])
        xx = np.arange(W0, dtype=np.float32); yy = np.arange(H0, dtype=np.float32); m = np.ones((H0, W0), np.float32)
        ft = .10 * H0
        if ox > 0: m *= np.clip((xx - ox) / ft, 0, 1)[None]
        if ox + z * iw < W0: m *= np.clip((ox + z * iw - xx) / ft, 0, 1)[None]
        if oy > 0: m *= np.clip((yy - oy) / ft, 0, 1)[:, None]
        if oy + z * ih < H0: m *= np.clip((oy + z * ih - yy) / ft, 0, 1)[:, None]
        base = np.full_like(f, PE.hex2bgr(st.get("pared", "#0a0a0e")))
        f = _mezcla(f, base, (m * 255).astype(np.uint8))
        _ROOM[key] = (f, (int(tv[0] * W0 - z * (x1 - x0) / 2), int(tv[1] * H0 - z * (y1 - y0) / 2), int(z * (x1 - x0)), int(z * (y1 - y0))), Z)
    return _ROOM[key]

def _cuarto(W, H, s):
    """Cuarto dibujado una vez a Z× del cuadro. Devuelve (imagen, caja de la pantalla principal en px del cuarto, Z)."""
    tv = s.get("tv", [.5, .36, .44] if _v(W, H) else [.415, .60, .187])
    if s.get("set"):
        return _cuarto_set(W, H, s, tv)
    key = (W, H, tuple(tv), s.get("pared", "#1f2029"), s.get("zmax", 1.3), s.get("mesa_y", .30))
    if key in _ROOM:
        return _ROOM[key]
    Z = s.get("zmax", 1.3)
    W0, H0 = int(W * Z), int(H * Z)
    u = tv[2] * W0                                  # ancho de la pantalla principal (px del cuarto)
    sw_, sh_ = u, u / 1.105                         # pantalla 1.105:1 medida
    cx, cy = tv[0] * W0, tv[1] * H0
    # pared con charco de luz y viñeta
    yy, xx = np.mgrid[0:H0 // 4, 0:W0 // 4].astype(np.float32)
    dd = np.sqrt(((xx * 4 - cx) / (W0 * .7)) ** 2 + ((yy * 4 - (cy - .6 * u)) / (H0 * .8)) ** 2)
    g = np.clip(1.25 - dd, .35, 1.25)
    base = np.array(PE.hex2bgr(s.get("pared", "#1f2029")), np.float32)
    wall = np.clip(base[None, None] * g[..., None], 0, 255).astype(np.uint8)
    rng = np.random.default_rng(5)
    wall = cv2.add(wall, rng.integers(0, 5, wall.shape[:2] + (1,), dtype=np.uint8).repeat(3, 2))
    wall = cv2.resize(wall, (W0, H0), interpolation=cv2.INTER_CUBIC)
    im = Image.fromarray(cv2.cvtColor(wall, cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(im)
    ty = cy + s.get("mesa_y", .30) * u               # borde lejano de la mesa
    # televisores de atrás (más chicos y oscuros)
    _tele(d, cx - 1.02 * u, cy - 1.42 * u, cx - .06 * u, cy - .76 * u, cuerpo=(24, 25, 30), z=Z)
    _tele(d, cx + .18 * u, cy - .98 * u, cx + .80 * u, cy - .54 * u, cuerpo=(22, 23, 27), z=Z)
    _tele(d, cx + .86 * u, cy - 1.05 * u, cx + 1.52 * u, cy - .54 * u, cuerpo=(23, 24, 28), z=Z)
    # repisa bajo los de atrás
    d.rectangle([cx - 1.15 * u, cy - .76 * u, cx + 1.7 * u, cy - .70 * u], fill=(16, 17, 20))
    back = cv2.GaussianBlur(cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2BGR), (0, 0), 2.2 * Z)   # fondo fuera de foco
    im = Image.fromarray(cv2.cvtColor(back, cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(im)
    # mesa de madera oscura
    mesa = np.zeros((H0, W0, 3), np.uint8)
    for yy_ in range(int(ty), H0):
        q = (yy_ - ty) / max(H0 - ty, 1)
        mesa[yy_] = (int(20 + 10 * q), int(21 + 12 * q), int(27 + 20 * q))
    veta = cv2.GaussianBlur(rng.integers(0, 22, (H0 // 6, 1, 1), dtype=np.uint8).repeat(W0, 1).repeat(3, 2), (0, 0), 1)
    mesa = cv2.add(mesa, cv2.resize(veta, (W0, H0)))
    arr = cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2BGR)
    arr[int(ty):] = mesa[int(ty):]
    cv2.line(arr, (0, int(ty)), (W0, int(ty)), (12, 12, 14), max(2, int(3 * Z)))
    im = Image.fromarray(cv2.cvtColor(arr, cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(im)
    # televisor izquierdo y bocina a la derecha, sobre la mesa
    _tele(d, cx - 1.78 * u, cy - .30 * u, cx - .72 * u, cy + .40 * u, cuerpo=(33, 34, 39), z=Z)
    d.rounded_rectangle([cx + 1.12 * u, cy - .62 * u, cx + 1.62 * u, cy + .42 * u], radius=int(.03 * u), fill=(27, 24, 24), outline=(44, 40, 40), width=max(1, int(2 * Z)))
    d.ellipse([cx + 1.22 * u, cy - .5 * u, cx + 1.52 * u, cy - .2 * u], fill=(15, 15, 17), outline=(48, 46, 48), width=max(1, int(2 * Z)))
    # televisor principal: caja, bisel y panel
    bx0, by0, bx1, by1 = cx - sw_ / 2 - .10 * u, cy - sh_ / 2 - .11 * u, cx + sw_ / 2 + .50 * u, cy + sh_ / 2 + .14 * u
    d.rounded_rectangle([bx0, by0, bx1, by1], radius=int(.04 * u), fill=(38, 34, 33), outline=(58, 54, 52), width=max(1, int(2 * Z)))
    d.rounded_rectangle([cx - sw_ / 2 - .06 * u, cy - sh_ / 2 - .06 * u, cx + sw_ / 2 + .06 * u, cy + sh_ / 2 + .06 * u], radius=int(.14 * u), fill=(17, 17, 19))
    r = .13 * u
    d.ellipse([cx + sw_ / 2 + .28 * u - r, cy - sh_ / 2 + .02 * u, cx + sw_ / 2 + .28 * u + r, cy - sh_ / 2 + .02 * u + 2 * r], fill=(20, 20, 22), outline=(70, 66, 64), width=max(1, int(2 * Z)))
    d.rounded_rectangle([cx + sw_ / 2 + .14 * u, cy - sh_ / 2 + .36 * u, cx + sw_ / 2 + .42 * u, cy + sh_ / 2], radius=int(.02 * u), fill=(24, 22, 22))
    arr = cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2BGR)
    # sombra de contacto y reflejo del televisor en la mesa
    sh = np.zeros((H0, W0), np.uint8)
    cv2.ellipse(sh, (int((bx0 + bx1) / 2), int(by1)), (int((bx1 - bx0) * .62), int(.10 * u)), 0, 0, 360, 150, -1)
    sh = cv2.GaussianBlur(sh, (0, 0), .05 * u)
    arr = cv2.multiply(arr, cv2.merge([255 - sh] * 3), scale=1 / 255)
    im = Image.fromarray(cv2.cvtColor(arr, cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([bx0, by0, bx1, by1], radius=int(.04 * u), fill=(38, 34, 33), outline=(58, 54, 52), width=max(1, int(2 * Z)))
    d.rounded_rectangle([cx - sw_ / 2 - .06 * u, cy - sh_ / 2 - .06 * u, cx + sw_ / 2 + .06 * u, cy + sh_ / 2 + .06 * u], radius=int(.14 * u), fill=(17, 17, 19))
    d.ellipse([cx + sw_ / 2 + .28 * u - r, cy - sh_ / 2 + .02 * u, cx + sw_ / 2 + .28 * u + r, cy - sh_ / 2 + .02 * u + 2 * r], fill=(20, 20, 22), outline=(70, 66, 64), width=max(1, int(2 * Z)))
    d.rounded_rectangle([cx + sw_ / 2 + .14 * u, cy - sh_ / 2 + .36 * u, cx + sw_ / 2 + .42 * u, cy + sh_ / 2], radius=int(.02 * u), fill=(24, 22, 22))
    arr = cv2.GaussianBlur(cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2BGR), (0, 0), .8 * Z)
    box = (int(cx - sw_ / 2), int(cy - sh_ / 2), int(sw_), int(sh_))
    _ROOM[key] = (arr, box, Z)
    return _ROOM[key]

_CART = {}
def _cartel(im, paleta, niveles=None):
    """Cartel de colores planos: gris suavizado -> N niveles -> paleta (como caricatura de los 60)."""
    g = cv2.GaussianBlur(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY), (0, 0), max(im.shape[1] / 70, 1))
    g = cv2.createCLAHE(2.5, (4, 4)).apply(g)
    n = len(paleta)
    key = tuple(paleta)
    if key not in _CART:
        cols = np.array([PE.hex2bgr(c) for c in paleta], np.uint8)
        idx = np.minimum((np.arange(256) * n // 256), n - 1)
        _CART[key] = cols[idx]
    out = _CART[key][g]
    return cv2.GaussianBlur(out, (0, 0), .8)

def _pantalla_fuente(R, it, lf, w, h, cadencia):
    """Cuadro de un elemento de `pantallas` ajustado a w×h (cover)."""
    if it.get("src"):
        j = lf // cadencia * cadencia
        im = R.source(it["src"]).frame(it.get("in", 0) + j / R.fps * it.get("speed", 1.0))
    else:
        im = np.full((h, w, 3), PE.hex2bgr(it.get("color", "#f2b632")), np.uint8)
    if it.get("crop"):
        c = it["crop"]; hh, ww = im.shape[:2]
        im = im[int(c[1] * hh):int(c[3] * hh), int(c[0] * ww):int(c[2] * ww)]
    hh, ww = im.shape[:2]
    sc = max(w / ww, h / hh) * it.get("s", 1.0)
    im = cv2.resize(im, (max(int(ww * sc), w), max(int(hh * sc), h)), interpolation=cv2.INTER_AREA if sc < 1 else cv2.INTER_LINEAR)
    y0 = (im.shape[0] - h) // 2; x0 = (im.shape[1] - w) // 2
    im = im[y0:y0 + h, x0:x0 + w]
    if it.get("paleta"):
        im = _cartel(im, it["paleta"])
    if it.get("texto"):                               # rótulo dibujado dentro de la pantalla (gráfico por código)
        px = int(it.get("texto_size", .3) * h)
        rg = _txt(it["texto"], px, it.get("peso", 800), it.get("texto_color", "#ffffff"), -0.04, it.get("fuente"))
        im = np.ascontiguousarray(im)
        PE.blit(im, rg, w / 2, h * it.get("texto_y", .5))
    return im

def s_tv(R, s, i, k):
    """Cuarto con televisores. tv [cx, cy, ancho] de la pantalla principal (fracción del cuadro, al inicio);
    cam_s [1, 1.21] empuje lento del cuarto con pivote `pivote` [.446, .495]; pantallas [{src|color, in, at, paleta,
    crop, texto}] (cada una entra por corte en `at`); cadencia 2 (12 fps); halo .5; curva 0 (abombado de barril, opcional);
    scan 0 (líneas; el original no las muestra); persona {src, in, box, flip, tono...} fija en primer plano."""
    W, H = R.W, R.H
    s["_base"] = R.base
    room, (bx, by, bw, bh), Z = _cuarto(W, H, s)
    f = room.copy()
    its = [it for it in s.get("pantallas", []) if it.get("at", 0) <= i]
    msk = _superelipse(bw, bh, s.get("esquinas", 5.5))
    luz_tele = None
    apagada = its and its[-1].get("apaga") and i - its[-1].get("at", 0) >= 9
    vidrio = f[by:by + bh, bx:bx + bw].copy() if s.get("set") else None      # el reflejo del vidrio real se conserva encima
    if vidrio is not None and (not its or apagada):                          # tele apagada: vidrio oscuro con su reflejo
        f[by:by + bh, bx:bx + bw] = _mezcla(cv2.convertScaleAbs(vidrio, alpha=s["set"].get("apagada", .42)), vidrio, msk)
    if its and not apagada:
        it = its[-1]
        lf = i - it.get("at", 0)
        if it.get("apaga"):                                                  # tubo que se apaga: raya, punto y nada
            ant = its[-2] if len(its) > 1 else {"color": "#ffffff"}
            base_ = _pantalla_fuente(R, ant, lf + it.get("at", 0) - ant.get("at", 0), bw, bh, s.get("cadencia", 2))
            ex, ey = [(1, .55), (1, .16), (1, .03), (.72, .014), (.30, .014), (.10, .02), (.05, .03), (.03, .03), (.02, .02)][lf]
            ww_, hh_ = max(int(bw * ex), 3), max(int(bh * ey), 3)
            b_ = cv2.addWeighted(cv2.resize(base_, (ww_, hh_), interpolation=cv2.INTER_AREA), max(0, 1 - lf * .4), np.full((hh_, ww_, 3), 255, np.uint8), min(1, lf * .4), 0)
            scr = np.full((bh, bw, 3), (14, 12, 12), np.uint8)
            scr[(bh - hh_) // 2:(bh - hh_) // 2 + hh_, (bw - ww_) // 2:(bw - ww_) // 2 + ww_] = b_
            scr = cv2.max(scr, cv2.convertScaleAbs(cv2.GaussianBlur(scr, (0, 0), bw * .03), alpha=1.3))
        else:
            scr = _pantalla_fuente(R, it, lf, bw, bh, s.get("cadencia", 2))
        if it.get("look"):
            scr = PE.grade(scr, it["look"])
        cv_ = s.get("curva", 0)
        if cv_:
            scr = PE.barrel(scr, cv_)
        # brillo de tubo: viñeta interior y, opcional, líneas
        yy, xx = np.mgrid[0:bh, 0:bw].astype(np.float32)
        v = 1 - .22 * (((xx - bw / 2) / (bw / 2)) ** 2 + ((yy - bh / 2) / (bh / 2)) ** 2)
        scr = cv2.multiply(scr, cv2.merge([np.clip(v * 255, 0, 255).astype(np.uint8)] * 3), scale=1 / 255)
        sc_ = s.get("scan", 0)
        if sc_ > 0:
            ln = np.ones((bh, 1, 1), np.float32); ln[::max(int(3 * Z * H / 1080), 2)] = 1 - sc_
            scr = (scr * ln).astype(np.uint8)
        scr = cv2.convertScaleAbs(scr, alpha=s.get("brillo", 1.12), beta=10)
        luz_tele = scr.reshape(-1, 3).mean(0)
        if vidrio is not None:
            scr = cv2.addWeighted(scr, 1, vidrio, s["set"].get("reflejo", .16), 0)
        # halo alrededor de la pantalla (blanco azulado, ~0.12 del ancho de la pantalla)
        halo = s.get("halo", .5)
        if halo > 0:
            pad = int(bw * .45)
            hm = np.zeros((bh + 2 * pad, bw + 2 * pad), np.uint8)
            hm[pad:pad + bh, pad:pad + bw] = msk
            hm = cv2.GaussianBlur(hm, (0, 0), bw * .085)
            mean = scr.reshape(-1, 3).mean(0) * .35 + np.array([255, 250, 245]) * .65 if vidrio is None else luz_tele * 1.15
            y0, x0 = by - pad, bx - pad
            ys0, xs0 = max(0, -y0), max(0, -x0)
            y1, x1 = min(f.shape[0], y0 + hm.shape[0]), min(f.shape[1], x0 + hm.shape[1])
            roi = f[max(y0, 0):y1, max(x0, 0):x1]
            hmr = hm[ys0:ys0 + roi.shape[0], xs0:xs0 + roi.shape[1]]
            add = (hmr[..., None].astype(np.float32) / 255 * mean[None, None] * halo).astype(np.uint8)
            f[max(y0, 0):y1, max(x0, 0):x1] = cv2.add(roi, add)
        f[by:by + bh, bx:bx + bw] = _mezcla(scr, f[by:by + bh, bx:bx + bw], msk)
    p = i / max(s["dur"] - 1, 1)
    sc = _kf(s.get("cam_s", [1.0, 1.21]), p)
    px, py = s.get("pivote", [.5, .20] if _v(W, H) else [.446, .495])
    M = np.float32([[sc / Z, 0, W * px * (1 - sc)], [0, sc / Z, H * py * (1 - sc)]])
    out = cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_AREA if sc / Z < .9 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    per = s.get("persona")
    if per:
        P, Mk, _, _ = _capa_persona(R, per, i, W, H)
        R._tl_mask = Mk
        if per.get("luz_tele", 0) and luz_tele is not None:      # la tele le pega en la cara: luz del color de la pantalla desde su lado
            tx, ty = (bx + bw / 2) / (W * Z), (by + bh / 2) / (H * Z)
            key = ("luz", W, H, round(tx, 2), round(ty, 2))
            if key not in _PARED:
                yy, xx = np.mgrid[0:H:8, 0:W:8].astype(np.float32)
                d_ = np.sqrt(((xx / W - tx) * W / max(W, H)) ** 2 + ((yy / H - ty) * H / max(W, H)) ** 2)
                _PARED[key] = cv2.resize(np.clip(1 - d_ / .55, 0, 1) ** 1.5, (W, H))
            g_ = cv2.cvtColor(P, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
            add = (_PARED[key] * g_ ** .8 * per["luz_tele"])[..., None] * luz_tele[None, None].astype(np.float32)
            P = np.clip(P.astype(np.float32) + add, 0, 255).astype(np.uint8)
        out = _mezcla(P, out, Mk)
    return out

# ----------------------------------------------------------------------------- texto
_FN, _TX = {}, {}
def _fuente(px, peso=600, fuente=None):
    key = (px, peso, fuente)
    if key not in _FN:
        if fuente and fuente.lower().startswith("montserrat"):
            w_ = fuente.split("-")[1] if "-" in fuente else {400: "Regular", 500: "Medium", 600: "SemiBold", 700: "Bold", 800: "ExtraBold", 900: "Black"}.get(peso, "Bold")
            f = ImageFont.truetype(os.path.join(FONTS, f"Montserrat-{w_}.ttf"), px)
        elif fuente and fuente.lower().endswith((".ttf", ".otf")):
            f = ImageFont.truetype(fuente if os.path.isabs(fuente) else os.path.join(FONTS, fuente), px)
        else:
            f = ImageFont.truetype(os.path.join(FONTS, "Inter-var.ttf"), px)
            f.set_variation_by_axes([32 if px >= 32 else 14, peso])
        _FN[key] = f
    return _FN[key]

def _txt(t, px, peso=600, color="#ffffff", tracking=-0.055, fuente=None, sombra=0.0, sombra_a=.5):
    """BGRA del texto con tracking en em (el original va muy apretado: −0.055)."""
    key = (t, px, peso, color, tracking, fuente, sombra, sombra_a)
    if key in _TX:
        return _TX[key]
    f = _fuente(px, peso, fuente)
    tr = tracking * px
    if fuente and fuente.lower().startswith("montserrat"):
        tr = max(tr, -0.03 * px)                      # Montserrat es más ancha: no apretar tanto
    xs, x = [], 0.0
    for ch in t:
        xs.append(x); x += f.getlength(ch) + tr
    asc, desc = f.getmetrics()
    pad = int(px * (sombra * 3 + .12)) + 4
    im = Image.new("L", (int(x - tr) + 2 * pad + 4, asc + desc + 2 * pad), 0)
    d = ImageDraw.Draw(im)
    for ch, cx in zip(t, xs):
        d.text((pad + cx, pad), ch, font=f, fill=255)
    a = np.asarray(im)
    res = np.zeros(a.shape + (4,), np.uint8)
    res[..., :3] = PE.hex2bgr(color)
    al = a.astype(np.float32)
    if sombra > 0:
        shd = np.asarray(im.filter(ImageFilter.GaussianBlur(sombra * px)), np.float32) * sombra_a * 1.5
        res[..., :3] = (res[..., :3].astype(np.float32) * (al[..., None] / 255)).astype(np.uint8)
        al = np.clip(shd, 0, 255 * sombra_a) * (1 - al / 255) + al
    res[..., 3] = np.clip(al, 0, 255).astype(np.uint8)
    _TX[key] = res
    return res

def _marca(t, px, color="#ff7a1a", color2="#1b2a6b", fuente=None):
    """Rótulo «de marca» dibujado por código (sustituye al logotipo del original): negrita inclinada con extrusión."""
    key = ("marca", t, px, color, color2, fuente)
    if key in _TX:
        return _TX[key]
    a = _txt(t, px, 900, "#ffffff", -0.03, fuente)[..., 3]
    h, w = a.shape
    sh = .22
    M = np.float32([[1, -sh, sh * h], [0, 1, 0]])
    a = cv2.warpAffine(a, M, (w + int(sh * h), h), flags=cv2.INTER_LINEAR)
    e = max(2, int(px * .055))
    ext = np.zeros_like(a)
    for j in range(1, e + 1):
        ext = np.maximum(ext, np.roll(np.roll(a, j, 0), j, 1))
    out = np.zeros(a.shape + (4,), np.uint8)
    out[..., :3] = PE.hex2bgr(color2)
    out[..., 3] = ext
    c1 = np.array(PE.hex2bgr(color), np.float32)
    af = a[..., None].astype(np.float32) / 255
    out[..., :3] = (out[..., :3] * (1 - af) + c1 * af).astype(np.uint8)
    out[..., 3] = np.maximum(ext, a)
    _TX[key] = out
    return out

def _pega(frame, rgba, cx, cy, alpha=1.0, mask=None, anchor="c"):
    """Pega BGRA centrado (o anclado l/r); `mask` (uint8, 255 = persona) lo deja detrás de la persona."""
    if alpha <= 0:
        return
    h, w = rgba.shape[:2]
    H, W = frame.shape[:2]
    x0 = int(round(cx - w / 2)) if anchor == "c" else (int(round(cx)) if anchor == "l" else int(round(cx - w)))
    y0 = int(round(cy - h / 2))
    xa, ya, xb, yb = max(x0, 0), max(y0, 0), min(x0 + w, W), min(y0 + h, H)
    if xb <= xa or yb <= ya:
        return
    src = rgba[ya - y0:yb - y0, xa - x0:xb - x0]
    a = src[..., 3].astype(np.uint16) * int(alpha * 256) >> 8
    if mask is not None:
        a = a * (255 - mask[ya:yb, xa:xb].astype(np.uint16)) // 255
    a = a[..., None]
    roi = frame[ya:yb, xa:xb].astype(np.uint16)
    frame[ya:yb, xa:xb] = ((src[..., :3].astype(np.uint16) * a + roi * (255 - a)) // 255).astype(np.uint8)

def g_lateral(frame, g, lf, W, H, seed, R):
    """Palabras grandes gris translúcido en el espacio libre junto a la persona; cada elemento sustituye al anterior
    por corte seco en el mismo lugar. x .258, y .375, size .152 (fracción del alto), color "#acc7db", alpha .5, peso 600.
    items: [{t | marca, at, until, x?, y?, size?, color?, alpha?, detras?, cola: [cuadros, color, alpha]}]
    `cola` deja el texto N cuadros más (sobre el plano siguiente) con otro color/alpha: blanco 1.0 sobre el destello,
    o el mismo gris a .25 sobre un plano oscuro."""
    for it in g.get("items", []):
        at, un = it.get("at", 0), it.get("until", 10 ** 6)
        cola = it.get("cola")
        en_cola = cola and un <= lf < un + cola[0]
        if not (at <= lf < un or en_cola):
            continue
        vt = _v(W, H)                                  # vertical: arriba al centro y a 0.062 del alto (≈ 0.11 del ancho)
        px = max(8, int(it.get("size", g.get("size", .062 if vt else .152)) * H))
        col = cola[1] if en_cola else it.get("color", g.get("color", GRIS))
        al = cola[2] if en_cola else it.get("alpha", g.get("alpha", .5))
        if it.get("marca"):
            rg = _marca(it["marca"], int(px * it.get("marca_s", 1.05)), it.get("color", g.get("marca_color", "#ff7a1a")),
                        it.get("color2", g.get("marca_color2", "#1b2a6b")), g.get("fuente"))
            al = 1.0 if not en_cola else al
        else:
            rg = _txt(it["t"], px, it.get("peso", g.get("peso", 600)), col, it.get("tracking", g.get("tracking", -0.055)), g.get("fuente"))
        mk = getattr(R, "_tl_mask", None) if it.get("detras", g.get("detras")) and not en_cola else None
        an = it.get("anchor", g.get("anchor", "c"))
        cx = it.get("x", g.get("x", .5 if vt else .258)) * W
        if rg.shape[1] > .94 * W:                      # nunca se sale del cuadro: se encoge al ancho
            rg = PE.fit_w(rg, .94 * W)
        if an == "c":                                  # y si queda cortada por un lado, se recorre hacia dentro
            cx = min(max(cx, rg.shape[1] / 2 + .02 * W), W - rg.shape[1] / 2 - .02 * W)
        _pega(frame, rg, cx, it.get("y", g.get("y", .20 if vt else .375)) * H, al, mk, an)

def g_bloque(frame, g, lf, W, H, seed, R):
    """Bloque blanco en negrita, centrado en x. lineas: [{size, y, peso, palabras: [[texto, at], ...], until?}].
    Cada palabra aparece en su sitio final (la línea se compone completa desde el principio) y su primer cuadro va
    al 50 % (`entra`: cuadros a media opacidad, 1 medido). until: cuadro en que se va todo; cola: [cuadros, alpha]."""
    un = g.get("until", 10 ** 6)
    cola = g.get("cola")
    en_cola = cola and un <= lf < un + cola[0]
    if lf >= un and not en_cola:
        return
    col = g.get("color", "#ffffff")
    for ln in g.get("lineas", []):
        if ln.get("until") is not None and lf >= ln["until"]:
            continue
        vt = _v(W, H)
        px = max(8, int(ln.get("size", .07 if vt else .177) * H))
        peso = ln.get("peso", g.get("peso", 700))
        tr = ln.get("tracking", g.get("tracking", -0.055))
        full = " ".join(w for w, _ in ln["palabras"])
        wt = _txt(full, px, peso, col, tr, g.get("fuente")).shape[1]
        if wt > .94 * W:                               # la línea completa debe caber: baja el tamaño
            px = max(8, int(px * .94 * W / wt))
            wt = _txt(full, px, peso, col, tr, g.get("fuente")).shape[1]
        x0 = min(max(g.get("x", .5 if vt else .477) * W - wt / 2, .02 * W), W - wt - .02 * W)
        pre = ""
        for w_, at in ln["palabras"]:
            if lf >= at:
                rg = _txt(w_, px, peso, col, tr, g.get("fuente"))
                off = _txt(pre + "x", px, peso, col, tr, g.get("fuente")).shape[1] - _txt("x", px, peso, col, tr, g.get("fuente")).shape[1] if pre else 0
                al = g.get("entra_alpha", .5) if lf - at < g.get("entra", 1) else 1.0
                if en_cola:
                    al = cola[1]
                _pega(frame, rg, x0 + off, ln.get("y", .215 if vt else .335) * H, al, None, "l")
            pre += w_ + " "

# ----------------------------------------------------------------------------- post
def p_destello(frame, p, i, s, R):
    """Entrada con destello: cuadro 0 quemado (luma ×2 medida), cuadro 1 con +7 %. Úsalo con "pre": true para que
    el texto lateral que sigue 1 cuadro quede encima."""
    j = i - p.get("start", 0)
    if j == 0:
        b = cv2.GaussianBlur(frame, (0, 0), frame.shape[1] * .012)
        f = cv2.addWeighted(frame, .8, b, .3 + p.get("fuerza", .24) * .4, 0)
        return cv2.addWeighted(f, 1, np.full_like(f, 255), p.get("fuerza", .24), 0)
    if j == 1:
        return cv2.convertScaleAbs(frame, alpha=1.07)
    return frame

SHOTS = {"tl_estudio": s_estudio, "tl_set": s_set, "tl_tv": s_tv}
GFX = {"tl_lateral": g_lateral, "tl_bloque": g_bloque}
TRANS = {}
POST = {"tl_destello": p_destello}
