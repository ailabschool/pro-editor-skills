"""eg_ — ensayo cinematográfico con titular gótico (referencia: reel DgXVKKvx6mW, 78.9 s, 1080×1920, 29.97 fps).

Planos oscuros con etalonaje frío verde-azul y luces cálidas. Encima:
  · titulares apilados que llenan el ancho del bloque: sans condensada crema en mayúsculas mezclada con palabras en
    letra gótica roja; cada renglón (o palabra) entra por corte con 2 cuadros de imagen doble;
  · subtítulo pequeño de máquina de escribir amarillo pálido, frase por frase, a y 0.821;
  · pantalla negra de VHS «TRACKING», foto con esquinas redondeadas sobre negro, nota manuscrita sobre papel verde,
    palabra serif blanca sola, sello circular cuyo texto gira, barrido rojo plano, derrame de píxeles y fugas de luz.

GFX   eg_titular   bloque de renglones ajustados al ancho (segmentos sans / gótica, cada uno con su cuadro de entrada)
      eg_sub       frase en mono amarillo pálido (una por gráfico; entra y sale por corte)
      eg_palabra   palabra sola (serif blanca, gótica, sans), con giro opcional
      eg_sello     sello circular: aros + texto en círculo que gira + marca central
SHOTS eg_vhs       pantalla negra de VHS: texto que desborda el cuadro + barra de tracking de guiones
      eg_foto      foto/video con esquinas redondeadas y borde suave sobre negro
      eg_nota      nota manuscrita blanca sobre papel verde (girada 90°), generada
      eg_fuga      cuadros de fuga de luz, blanco o rayas horizontales de color (golpes de 1–4 cuadros)
POST  eg_rojo      barrido rojo plano (banda diagonal, zigzag, disco o franja) solo sobre las zonas claras del plano
      eg_derrame   derrame de píxeles hacia abajo desde una línea
      eg_estatica  nieve de TV con bandas
"""
import os, math
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
PE = globals().get("PE")   # lo inyecta el cargador

_HERE = os.path.dirname(os.path.abspath(__file__))
_F = os.path.join(_HERE, "..", "fonts")
FUENTES = {
    "sans": os.path.join(_F, "eg", "BebasNeue-Regular.ttf"),                      # condensada del titular
    "anton": os.path.join(_F, "ce", "Anton-Regular.ttf"),
    "got": os.path.join(_F, "mg", "unifrakturcook_UnifrakturCook-Bold.ttf"),      # gótica gruesa
    "maguntia": os.path.join(_F, "mg", "unifrakturmaguntia_UnifrakturMaguntia-Book.ttf"),
    "mono": os.path.join(_F, "eg", "CourierPrime-Bold.ttf"),                      # subtítulo
    "serif": os.path.join(_F, "PTSerif-Regular.ttf"),
    "vhs": os.path.join(_F, "vo", "VT323-Regular.ttf"),
    "mano": os.path.join(_F, "ShadowsIntoLight.ttf"),
    "black": os.path.join(_F, "Montserrat-Black.ttf"),
    "bold": os.path.join(_F, "Montserrat-Bold.ttf"),
    "semibold": os.path.join(_F, "Montserrat-SemiBold.ttf"),
}
_c = {}


def _bgr(h):
    h = h.lstrip("#")
    return (int(h[4:6], 16), int(h[2:4], 16), int(h[0:2], 16))


def _font(name, px):
    k = ("f", name, px)
    if k not in _c:
        p = FUENTES.get(name, name)
        if not os.path.exists(p):                       # respaldo si falta la fuente del grupo
            p = FUENTES["black"] if name in ("sans", "anton") else FUENTES["bold"]
        _c[k] = ImageFont.truetype(p, px)
    return _c[k]


def _tinta(text, fname, px, tracking=0.0):
    """Máscara L recortada a la tinta del texto. Devuelve (mask uint8, baseline_y dentro del recorte)."""
    k = ("t", text, fname, px, tracking)
    if k in _c:
        return _c[k]
    f = _font(fname, px)
    tr = tracking * px
    w = int(sum(f.getlength(ch) + tr for ch in text) + px)
    asc, desc = f.getmetrics()
    im = Image.new("L", (w + px, asc + desc + px), 0)
    d = ImageDraw.Draw(im)
    x = px / 2
    for ch in text:
        d.text((x, px / 2), ch, font=f, fill=255)
        x += f.getlength(ch) + tr
    a = np.asarray(im)
    ys, xs = np.where(a > 10)
    if len(ys) == 0:
        r = (np.zeros((4, 4), np.uint8), 4)
    else:
        r = (a[ys.min():ys.max() + 1, xs.min():xs.max() + 1].copy(), int(px / 2 + asc - ys.min()))
    _c[k] = r
    return r


def _rugoso(mask, amt, seed=7):
    """Borde comido de tinta impresa: resta ruido de dos escalas al alfa y lo vuelve a umbralar suave."""
    if amt <= 0:
        return mask
    h, w = mask.shape
    rng = np.random.default_rng(seed + w + h)
    n1 = cv2.resize(rng.integers(0, 255, (h // 3 + 2, w // 3 + 2), dtype=np.uint8), (w, h), interpolation=cv2.INTER_CUBIC)
    n2 = rng.integers(0, 255, (h, w), dtype=np.uint8)
    n = cv2.addWeighted(n1, .7, n2, .3, 0)
    soft = cv2.GaussianBlur(mask, (0, 0), 1.6)
    m = cv2.subtract(soft, cv2.convertScaleAbs(n, alpha=amt * 1.15))
    m = cv2.multiply(cv2.subtract(m, 29), 2.4)                 # saturado: lo que era 0 sigue en 0
    holes = (cv2.GaussianBlur(n2, (0, 0), 1.2) > 128 + 40 * (1 - amt) + 26).astype(np.uint8) * int(60 * amt)
    return cv2.subtract(m, holes)


def _rgba(mask, color, op=1.0):
    out = np.empty(mask.shape + (4,), np.uint8)
    out[..., 0], out[..., 1], out[..., 2] = _bgr(color)
    out[..., 3] = mask if op >= 1 else cv2.convertScaleAbs(mask, alpha=op)
    return out


def _pegar(frame, rgba, x0, y0, alpha=1.0):
    h, w = rgba.shape[:2]
    PE.blit(frame, rgba, x0 + w / 2, y0 + h / 2, alpha)


def _lienzo(W, H):
    """Lienzo de medida. Todo se midió en 9:16 (anchos en fracción del ancho, altos en fracción del alto): en vertical es el
    cuadro; en horizontal o cuadrado es una columna 9:16 virtual de alto 1.6·H (ancho 0.9·H), para que letras, sello y
    foto conserven su proporción en vez de estirarse a lo ancho."""
    if PE.fmt(W, H) == "v":
        return W, H
    return int(H * .9), int(H * 1.6)


# ----------------------------------------------------------------------------- GFX: titular
def _armar_titular(g, W, H):
    """Calcula una vez la posición y la imagen de cada segmento. Devuelve lista de (f, rgba, x, y)."""
    x0, x1 = g.get("x0", .139) * W, g.get("x1", .862) * W
    bw = x1 - x0
    gap = g.get("gap", .0125) * H
    crema, rojo = g.get("color", "#c4bcb1"), g.get("rojo", "#97140f")
    rug = g.get("rugoso", .32)
    y = g.get("y", .13) * H
    items = []
    REF = 300
    for ri, row in enumerate(g["rows"]):
        segs = row["segs"] if isinstance(row, dict) else row
        rf = row.get("f", 0) if isinstance(row, dict) else 0
        parts = []
        for sg in segs:
            fn = sg.get("font", "sans")
            m, base = _tinta(sg["t"], fn, int(REF * sg.get("s", 1.0)), sg.get("tracking", 0.0))
            parts.append((sg, m, base))
        sp = row.get("sp", .09) * REF if isinstance(row, dict) else .09 * REF
        tw = sum(p[1].shape[1] for p in parts) + sp * (len(parts) - 1)
        kx = bw / tw
        hfix = row.get("h") if isinstance(row, dict) else None
        # altura del renglón = la del segmento más alto (escala uniforme) o la fija "h" (se estira a lo ancho)
        top = max(p[2] for p in parts)                           # ascenso máximo sobre la línea base
        bot = max(p[1].shape[0] - p[2] for p in parts)
        ky = (hfix * H / (top + bot)) if hfix else kx
        x = x0
        for sg, m, base in parts:
            w2, h2 = max(int(round(m.shape[1] * kx)), 2), max(int(round(m.shape[0] * ky)), 2)
            mm = cv2.resize(m, (w2, h2), interpolation=cv2.INTER_AREA)
            mm = _rugoso(mm, rug * sg.get("rugoso", 1.0), seed=ri * 13 + len(items))
            va = sg.get("va", "base")
            if va == "top":
                yy = y
            elif va == "mid":
                yy = y + ((top + bot) * ky - h2) / 2
            else:
                yy = y + (top - base) * ky
            col = sg.get("color") or (rojo if sg.get("font", "sans") in ("got", "maguntia") else crema)
            items.append((sg.get("f", rf), _rgba(mm, col, sg.get("op", g.get("op", .97))), x, yy + sg.get("dy", 0) * H))
            x += w2 + sp * kx
        y += (top + bot) * ky + (row.get("gap", g.get("gap", .0125)) * H if isinstance(row, dict) else gap)
    return items


def eg_titular(frame, g, lf, W, H, seed, R):
    """Bloque de titular. rows: [{"f": cuadro, "h": alto fijo opcional, "segs": [{"t","font","f","s","va","color"}]}].
    Cada segmento aparece en su cuadro "f" (relativo al inicio del gráfico) y queda fijo; los 2 primeros cuadros
    sale doble (medido). "x0"/"x1" bordes del bloque, "y" borde superior."""
    k = ("tit", repr(g["rows"]), g.get("y"), g.get("x0"), g.get("x1"), g.get("color"), g.get("rojo"), W, H)
    Wv, Hv = _lienzo(W, H)
    if k not in _c:
        its = _armar_titular(g, Wv, Hv)
        if (Wv, Hv) != (W, H) and its:               # horizontal: el bloque apilado va centrado y completo dentro del cuadro
            bx0, by0 = min(x for _, _, x, _ in its), min(y for _, _, _, y in its)
            bx1, by1 = max(x + im.shape[1] for _, im, x, _ in its), max(y + im.shape[0] for _, im, _, y in its)
            kk = min(1.0, g.get("alto_h", .74) * H / (by1 - by0), .9 * W / (bx1 - bx0))
            ox = g.get("cx_h", .5) * W - (bx1 - bx0) * kk / 2
            oy = g.get("cy_h", .45) * H - (by1 - by0) * kk / 2
            its = [(f0, im if kk >= 1 else cv2.resize(im, None, fx=kk, fy=kk, interpolation=cv2.INTER_AREA),
                    ox + (x - bx0) * kk, oy + (y - by0) * kk) for f0, im, x, y in its]
        _c[k] = its
    nd = g.get("doble", 2)
    dx = g.get("doble_px", .012) * Wv
    for f0, im, x, y in _c[k]:
        a = lf - f0
        if a < 0:
            continue
        if a < nd:                                   # entrada: imagen doble desplazada, sin fundido
            q = 1 - a / nd
            _pegar(frame, im, x - dx * q, y, .55)
            _pegar(frame, im, x + dx * q, y + dx * .25 * q, .55)
        else:
            _pegar(frame, im, x, y, g.get("opacity", 1.0))


# ----------------------------------------------------------------------------- GFX: subtítulo, palabra, sello
def eg_sub(frame, g, lf, W, H, seed, R):
    """Frase en mono (Courier Prime Bold), amarillo pálido #e6dba3, centrada en y 0.821, tamaño 0.0266 del alto."""
    px = int(g.get("size", .0266) * _lienzo(W, H)[1])
    fn = g.get("font", "mono")
    k = ("sub", g["text"], px, fn, g.get("color", "#e6dba3"), g.get("tracking", 0.0))
    if k not in _c:
        m, _ = _tinta(g["text"], fn, px, g.get("tracking", 0.0))
        pad = int(px * .6)
        m = cv2.copyMakeBorder(m, pad, pad, pad, pad, cv2.BORDER_CONSTANT, value=0)
        sh = cv2.convertScaleAbs(cv2.GaussianBlur(m, (0, 0), px * .16), alpha=g.get("sombra", .75))
        _c[k] = (PE.fit_w(_rgba(sh, "#000000"), .94 * W), PE.fit_w(_rgba(m, g.get("color", "#e6dba3")), .94 * W))
    sh, tx = _c[k]
    cx, cy = g.get("x", .5) * W, g.get("y", .821) * H
    PE.blit(frame, sh, cx, cy + px * .06, 1.0)
    PE.blit(frame, tx, cx, cy, g.get("opacity", 1.0))


def eg_palabra(frame, g, lf, W, H, seed, R):
    """Palabra sola. "font": serif | got | sans | maguntia; "w": ancho de tinta (fracción del ancho); "rz" giro."""
    k = ("pal", g["text"], g.get("font", "serif"), g.get("w", .47), g.get("color", "#f1f1ee"), g.get("rz", 0), W,
         g.get("rugoso", 0), g.get("arco", 0))
    if k not in _c:
        m, _ = _tinta(g["text"], g.get("font", "serif"), 300, g.get("tracking", 0.0))
        s = g.get("w", .47) * _lienzo(W, H)[0] / m.shape[1]
        m = cv2.resize(m, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
        m = _rugoso(m, g.get("rugoso", 0))
        pad = int(max(m.shape) * .25)
        m = cv2.copyMakeBorder(m, pad, pad, pad, pad, cv2.BORDER_CONSTANT, value=0)
        if g.get("arco"):                           # curva la palabra (flecha en px como fracción del ancho de tinta)
            h, w = m.shape
            xs = np.linspace(-1, 1, w, dtype=np.float32)
            off = (g["arco"] * (w - 2 * pad) * (xs ** 2 - .33)).astype(np.float32)
            mx, my = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
            m = cv2.remap(m, mx, my + off[None, :], cv2.INTER_LINEAR)
        if g.get("rz"):
            h, w = m.shape
            M = cv2.getRotationMatrix2D((w / 2, h / 2), g["rz"], 1)
            m = cv2.warpAffine(m, M, (w, h), flags=cv2.INTER_LINEAR)
        _c[k] = _rgba(m, g.get("color", "#f1f1ee"))
    PE.blit(frame, _c[k], g.get("x", .5) * W, g.get("y", .374) * H, g.get("opacity", 1.0))


def _sello_capas(g, W):
    """Capas del sello a tamaño final: (fija BGRA con aros + centro, aro de texto BGRA que gira)."""
    Rout = g.get("r", .355) * W
    S = int(Rout * 2 + 24) | 1
    c = S / 2
    SS = 2                                            # supermuestreo
    col = g.get("color", "#f4f4f0")
    # --- fija: aro exterior, aro interior, marca central
    im = Image.new("L", (S * SS, S * SS), 0)
    d = ImageDraw.Draw(im)

    def aro(r, t):
        d.ellipse([(c - r) * SS, (c - r) * SS, (c + r) * SS, (c + r) * SS], outline=255, width=max(int(t * SS), 1))
    aro(Rout, Rout * g.get("grosor", .045))
    aro(Rout * g.get("r_int", .715), Rout * g.get("grosor_int", .018))
    centro = g.get("centro", "IA")
    if centro:
        f = _font(g.get("font_centro", "black"), int(Rout * g.get("centro_px", .62) * SS))
        bb = d.textbbox((0, 0), centro, font=f)
        d.text((c * SS - (bb[0] + bb[2]) / 2, c * SS - (bb[1] + bb[3]) / 2), centro, font=f, fill=255)
    marca = g.get("marca", "subrayado")
    if marca == "subrayado":                           # doble raya bajo la marca (sello propio, no una tachadura)
        y = (c + Rout * .36) * SS
        d.rectangle([(c - Rout * .30) * SS, y, (c + Rout * .30) * SS, y + Rout * .06 * SS], fill=255)
    elif marca == "estrella":
        for kx in (-1, 1):
            cx_, cy_ = (c + kx * Rout * .47) * SS, c * SS
            pts = []
            for j in range(10):
                rr = Rout * (.085 if j % 2 == 0 else .036) * SS
                an = -math.pi / 2 + j * math.pi / 5
                pts.append((cx_ + rr * math.cos(an), cy_ + rr * math.sin(an)))
            d.polygon(pts, fill=255)
    fija = cv2.resize(np.asarray(im), (S, S), interpolation=cv2.INTER_AREA)
    # --- texto en círculo
    txt = g.get("text", "APRENDE IA · SIN MIEDO · ")
    rt = Rout * g.get("r_texto", .855)
    px = int(Rout * g.get("texto_px", .15) * SS)
    f = _font(g.get("font", "bold"), px)
    ring = Image.new("L", (S * SS, S * SS), 0)
    n = len(txt)
    for j, ch in enumerate(txt):
        if ch == " ":
            continue
        ang = 360.0 * j / n
        t = Image.new("L", (px * 2, px * 2), 0)
        dd = ImageDraw.Draw(t)
        bb = dd.textbbox((0, 0), ch, font=f)
        dd.text((px - (bb[0] + bb[2]) / 2, px - (bb[1] + bb[3]) / 2), ch, font=f, fill=255)
        t = t.rotate(-ang, resample=Image.BICUBIC)
        a = math.radians(ang - 90)
        ring.paste(255, (int(c * SS + rt * SS * math.cos(a) - px), int(c * SS + rt * SS * math.sin(a) - px)), t)
    anillo = cv2.resize(np.asarray(ring), (S, S), interpolation=cv2.INTER_AREA)
    rug = g.get("rugoso", .35)
    return _rgba(_rugoso(fija, rug, 3), col), _rgba(_rugoso(anillo, rug * .6, 5), col)


def eg_sello(frame, g, lf, W, H, seed, R):
    """Sello circular. Entra por corte a tamaño final; solo gira el aro de texto ("vel" grados por cuadro, medido
    ≈ −0.25). "r" radio exterior (fracción del ancho), "x","y" centro, "text" (se reparte en 360°), "centro"."""
    Wv = _lienzo(W, H)[0]
    k = ("sello", g.get("text"), g.get("centro"), g.get("r"), g.get("color"), g.get("marca"), g.get("font"), Wv)
    if k not in _c:
        _c[k] = _sello_capas(g, Wv)
    fija, anillo = _c[k]
    cx, cy = g.get("x", .5) * W, g.get("y", .4266) * H
    if Wv != W:                                      # horizontal: el sello entero dentro del cuadro, sobre el subtítulo
        rr = fija.shape[0] / 2
        cy = min(max(cy, rr + .02 * H), .77 * H - rr) if 2 * rr < .75 * H else H / 2
    op = g.get("opacity", 1.0)
    PE.blit(frame, fija, cx, cy, op)
    ang = g.get("ang0", 0) + g.get("vel", -.25) * lf
    S = anillo.shape[0]
    M = cv2.getRotationMatrix2D((S / 2, S / 2), -ang, 1)
    PE.blit(frame, cv2.warpAffine(anillo, M, (S, S), flags=cv2.INTER_LINEAR), cx, cy, op)


# ----------------------------------------------------------------------------- SHOTS
def eg_vhs(R, s, i, k):
    """Pantalla de VHS: negro #121011, texto blanco que desborda el ancho (y 0.711, alto de mayúscula 0.052) y
    barra de tracking de guiones con bloque (y 0.869; bloque en x 0.548–0.619). 9 cuadros en la referencia."""
    W, H = R.W, R.H
    key = ("vhs", s.get("text", "TRACKING NORMAL"), W, H, s.get("w", 1.10))
    if key not in _c:
        f = np.full((H, W, 3), _bgr(s.get("fondo", "#121011")), np.uint8)
        m, _ = _tinta(s.get("text", "TRACKING NORMAL"), "vhs", 240)
        cap = s.get("alto", .052) * H
        if PE.fmt(W, H) != "v":                      # horizontal: misma proporción de letra que en 9:16 (no se aplasta)
            cap *= (W / H) * 16 / 9 * .55
        sc = cap / m.shape[0]
        m = cv2.resize(m, (int(W * s.get("w", 1.10)), int(m.shape[0] * sc)), interpolation=cv2.INTER_NEAREST)
        m = cv2.GaussianBlur(m, (0, 0), 1.4)
        _pegar(f, _rgba(m, "#f2f2f2"), W / 2 - m.shape[1] / 2, s.get("y", .711) * H - m.shape[0] / 2)
        yb = int(s.get("y_barra", .869) * H)
        t = max(int(.004 * H), 3)
        step = int(.044 * W)
        for x in range(-step // 2, W, step):
            cv2.rectangle(f, (x, yb - t), (x + int(step * .62), yb + t), (240, 240, 240), -1)
        _c[key] = cv2.GaussianBlur(f, (0, 0), 1.0)
    f = _c[key].copy()
    bx = s.get("bloque", [.548, .619])
    yb, hb = int(s.get("y_barra", .869) * H), int(.026 * H)
    cv2.rectangle(f, (int(bx[0] * W), yb - hb), (int(bx[1] * W), yb + hb), (245, 245, 245), -1)
    if i % 3 == 2:                                  # una línea de ruido que baja
        y = int((.2 + .13 * i) % 1 * H)
        f[y:y + 3] = cv2.add(f[y:y + 3], (40, 40, 40, 0))
    return f


def eg_foto(R, s, i, k):
    """Foto o video con esquinas redondeadas sobre negro. "caja": [x0, y0, x1, y1] (medido .093, .283, .906, .682),
    "radio" (fracción del ancho), borde interior suave. El material va en "img" con "cam"/"in" propios."""
    W, H = R.W, R.H
    x0, y0, x1, y1 = s.get("caja", [.093, .283, .906, .682])
    Wv, Hv = _lienzo(W, H)
    if (Wv, Hv) != (W, H) and not s.get("caja_h"):   # horizontal: la tarjeta conserva su proporción, centrada
        bh_ = min(s.get("alto_h", .72) * H, .86 * W * ((y1 - y0) * 16) / ((x1 - x0) * 9))
        bw_ = bh_ * ((x1 - x0) * 9) / ((y1 - y0) * 16)
        cy_ = s.get("cy_h", .45)
        x0, x1, y0, y1 = .5 - bw_ / W / 2, .5 + bw_ / W / 2, cy_ - bh_ / H / 2, cy_ + bh_ / H / 2
    elif s.get("caja_h") and (Wv, Hv) != (W, H):
        x0, y0, x1, y1 = s["caja_h"]
    bw, bh = int((x1 - x0) * W), int((y1 - y0) * H)
    sp = {"src": s["img"], "in": s.get("in", 0), "cam": s.get("cam_img", {"s": [1.0, 1.04]})}
    im = PE.grade(R.plate(sp, i, s["dur"], W=bw, H=bh), s.get("look_img", "none"))
    key = ("fotom", bw, bh, s.get("radio", .04), W)
    if key not in _c:
        m = np.zeros((bh, bw), np.uint8)
        r = int(s.get("radio", .04) * Wv)
        cv2.rectangle(m, (r, 0), (bw - r, bh), 255, -1)
        cv2.rectangle(m, (0, r), (bw, bh - r), 255, -1)
        for cx_, cy_ in ((r, r), (bw - r, r), (r, bh - r), (bw - r, bh - r)):
            cv2.circle(m, (cx_, cy_), r, 255, -1, cv2.LINE_AA)
        inner = cv2.GaussianBlur(cv2.erode(m, np.ones((31, 31), np.uint8)), (0, 0), 14)     # borde interior suave
        m = cv2.GaussianBlur(m, (0, 0), 2.5)
        _c[key] = cv2.merge([cv2.multiply(m, cv2.addWeighted(inner, .55, m, .45, 0), scale=1 / 255)] * 3)
    f = np.full((H, W, 3), _bgr(s.get("fondo", "#020104")), np.uint8)
    xx, yy = int(x0 * W), int(y0 * H)
    roi = f[yy:yy + bh, xx:xx + bw]
    a = _c[key]
    f[yy:yy + bh, xx:xx + bw] = cv2.add(cv2.multiply(im, a, scale=1 / 255), cv2.multiply(roi, cv2.bitwise_not(a), scale=1 / 255))
    return f


def eg_nota(R, s, i, k):
    """Nota manuscrita blanca sobre papel verde pálido, girada 90° (golpe de 3 cuadros en la referencia)."""
    W, H = R.W, R.H
    key = ("nota", tuple(s.get("lineas", [])), W, H, s.get("papel", "#a9c9b5"))
    if key not in _c:
        lin = s.get("lineas") or ["miedo = no saber", "empezar chico", "1 prompt al día", "preguntar", "equivocarse",
                                  "→ repetir", "30 días", "ya no da miedo"]
        gira = PE.fmt(W, H) == "v"                   # en vertical se dibuja apaisada y luego se gira; en horizontal va derecha
        w, h = (H, W) if gira else (W, H)
        rng = np.random.default_rng(11)
        base = np.full((h, w, 3), _bgr(s.get("papel", "#a9c9b5")), np.uint8)
        n = cv2.resize(rng.integers(0, 255, (h // 6, w // 6), dtype=np.uint8), (w, h), interpolation=cv2.INTER_CUBIC)
        base = cv2.addWeighted(base, 1, cv2.merge([n] * 3), .10, -12)
        im = Image.fromarray(base)
        d = ImageDraw.Draw(im)
        f = _font("mano", int(h * .075))
        cols = 2
        per = (len(lin) + cols - 1) // cols
        for j, t in enumerate(lin):
            cx_, r = j // per, j % per
            d.text((w * (.06 + .47 * cx_) + rng.integers(-20, 20), h * (.10 + .2 * r) + rng.integers(-12, 12)), t, font=f,
                   fill=(246, 250, 246), stroke_width=2, stroke_fill=(246, 250, 246))
        # flechas y subrayados
        for _ in range(3):
            xa, ya = rng.integers(int(w * .2), int(w * .8)), rng.integers(int(h * .2), int(h * .8))
            xb, yb = xa + rng.integers(120, 320), ya + rng.integers(-160, 160)
            d.line([(xa, ya), (xb, yb)], fill=(246, 250, 246), width=5)
            d.line([(xb, yb), (xb - 34, yb - 10)], fill=(246, 250, 246), width=5)
            d.line([(xb, yb), (xb - 12, yb - 34)], fill=(246, 250, 246), width=5)
        _c[key] = cv2.rotate(np.asarray(im), cv2.ROTATE_90_CLOCKWISE) if gira else np.asarray(im).copy()
    return _c[key].copy()


_FUGAS = {   # (color arriba, color abajo) por tipo
    "naranja": ("#f0a020", "#d83a10"), "rojo": ("#f4d8d0", "#c81808"), "ambar": ("#f8e89a", "#e08a18"),
    "verde": ("#a8d070", "#c8e090"), "lila": ("#b890b8", "#e8b0a0"), "azul": ("#16306a", "#3a6ab0"),
    "blanco": ("#f6f6f2", "#f6f6f2"), "negro": ("#0a0508", "#0a0508"), "hielo": ("#cfe4e6", "#dcecea"),
    "rosa": ("#f0a8b0", "#f0a8b0"), "miel": ("#f0b830", "#f0b830"),
}


def eg_fuga(R, s, i, k):
    """Golpes de luz de 1–4 cuadros. "cuadros": lista de tipos (naranja, rojo, ambar, verde, lila, azul, blanco,
    negro, rayas). «rayas» = rayas horizontales de color (falla de cinta: azul/rosa/cian)."""
    W, H = R.W, R.H
    seq = s.get("cuadros", ["naranja"])
    t = seq[min(i, len(seq) - 1)]
    rng = np.random.default_rng(100 + k * 7 + i)
    if t == "rayas":
        pal = [_bgr(c) for c in s.get("paleta", ["#1830c0", "#2848e0", "#e8a0d8", "#40c8e0", "#f0c060", "#0a1060", "#6a40d0"])]
        col = np.zeros((H // 4, 1, 3), np.uint8)
        y = 0
        while y < H // 4:
            hh = int(rng.integers(1, 26))
            col[y:y + hh] = pal[int(rng.integers(0, len(pal)))]
            y += hh
        f = cv2.resize(col, (W, H), interpolation=cv2.INTER_LINEAR)
        g = np.linspace(.75, 1.15, W, dtype=np.float32)[None, :, None]
        return cv2.convertScaleAbs(f * g)
    a, b = _FUGAS.get(t, _FUGAS["naranja"])
    a, b = np.float32(_bgr(a)), np.float32(_bgr(b))
    ys = np.linspace(0, 1, H, dtype=np.float32)
    band = np.clip((ys - rng.uniform(.25, .6)) / rng.uniform(.08, .3), 0, 1)[:, None]
    f = np.repeat((a * (1 - band) + b * band)[:, None, :], W, 1).astype(np.uint8)
    if t not in ("blanco",):
        n = rng.normal(0, 7, (H // 2, W // 2)).astype(np.int16)
        n = cv2.resize(n, (W, H), interpolation=cv2.INTER_NEAREST)
        f = np.clip(f.astype(np.int16) + n[..., None], 0, 255).astype(np.uint8)
    return f


# ----------------------------------------------------------------------------- POST
def _on(p, i):
    on = p.get("on")
    return True if not on else any(a <= i < b for a, b in on)


def eg_rojo(frame, p, i, s, R):
    """Barrido rojo plano. "forma": banda (diagonal) | zigzag | disco | franja (vertical). Solo pinta donde el plano
    es más claro que "umbral" (0 = todo), así las siluetas oscuras quedan delante. "pos": [a, b] recorre la forma."""
    if not _on(p, i):
        return frame
    H, W = frame.shape[:2]
    q = i / max(s["dur"] - 1, 1)
    pos = p.get("pos", [.5, .5])
    c = pos[0] + (pos[1] - pos[0]) * q
    m = np.zeros((H, W), np.uint8)
    forma = p.get("forma", "banda")
    an = math.radians(p.get("ang", 40))
    wd = p.get("ancho", .32) * W
    if forma == "banda":
        cx_, cy_ = W * c, H * p.get("cy", .42)
        dx, dy = math.cos(an) * 3000, math.sin(an) * 3000
        cv2.line(m, (int(cx_ - dx), int(cy_ - dy)), (int(cx_ + dx), int(cy_ + dy)), 255, int(wd))
    elif forma == "zigzag":
        pts, y, sgn = [], -100, 1
        while y < H + 200:
            pts.append((int(W * c + sgn * W * .22), int(y)))
            y += H * .2
            sgn = -sgn
        cv2.polylines(m, [np.int32(pts)], False, 255, int(wd), cv2.LINE_8)
    elif forma == "disco":
        cv2.circle(m, (int(W * c), int(H * p.get("cy", .12))), int(wd), 255, -1, cv2.LINE_AA)
    else:
        cv2.rectangle(m, (int(W * c - wd / 2), 0), (int(W * c + wd / 2), H), 255, -1)
    thr = p.get("umbral", .32)
    if thr > 0:
        g = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        g = cv2.GaussianBlur(g, (0, 0), 2)
        m = cv2.bitwise_and(m, cv2.threshold(g, int(thr * 255), 255, cv2.THRESH_BINARY)[1])
    red = np.full_like(frame, _bgr(p.get("color", "#d8100c")))
    m3 = cv2.merge([m] * 3)
    return cv2.add(cv2.multiply(red, m3, scale=1 / 255), cv2.multiply(frame, cv2.bitwise_not(m3), scale=1 / 255))


def eg_derrame(frame, p, i, s, R):
    """Derrame de píxeles: desde la línea "y0" cada columna repite hacia abajo el píxel de esa línea, con largo
    distinto por grupo de columnas; crece con el tiempo ("crece": cuadros para llegar a todo)."""
    a = i - p.get("start", 0)
    if a < 0 or (p.get("dur") and a >= p["dur"]):
        return frame
    H, W = frame.shape[:2]
    q = min((a + 1) / max(p.get("crece", 20), 1), 1.0)
    y0 = int(p.get("y0", .52) * H)
    rng = np.random.default_rng(p.get("seed", 5))
    out = frame.copy()
    x = 0
    while x < W:
        w = int(rng.integers(6, 70))
        L = int(rng.uniform(.25, 1.0) * (H - y0) * q * (1.6 if rng.random() < .5 else .5))
        ys = y0 - int(rng.integers(0, int(.12 * H)) * q)
        if L > 4:
            y1 = min(ys + L, H)
            row = frame[ys:ys + 1, x:x + w]
            out[ys:y1, x:x + w] = cv2.addWeighted(np.repeat(row, y1 - ys, 0), 1.08, out[ys:y1, x:x + w], 0, 6)
        x += w
    return out


def eg_estatica(frame, p, i, s, R):
    if not _on(p, i):
        return frame
    H, W = frame.shape[:2]
    rng = np.random.default_rng(900 + i)
    n = rng.integers(0, 255, (H // 4, W // 4, 3), dtype=np.uint8)
    n = cv2.resize(n, (W, H), interpolation=cv2.INTER_NEAREST)
    out = cv2.addWeighted(frame, 1 - p.get("mezcla", .7), n, p.get("mezcla", .7) * .6, 0)
    y = int(rng.uniform(.3, .8) * H)
    out[y:y + int(.012 * H)] = (40, 20, 200)
    out[y + int(.03 * H):y + int(.04 * H)] = (200, 40, 30)
    return out


SHOTS = {"eg_vhs": eg_vhs, "eg_foto": eg_foto, "eg_nota": eg_nota, "eg_fuga": eg_fuga}
GFX = {"eg_titular": eg_titular, "eg_sub": eg_sub, "eg_palabra": eg_palabra, "eg_sello": eg_sello}
TRANS = {}
POST = {"eg_rojo": eg_rojo, "eg_derrame": eg_derrame, "eg_estatica": eg_estatica}
