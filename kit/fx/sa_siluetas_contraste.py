"""sa_ · Siluetas de alto contraste (referencias Instagram De7QfA0T7fO y tutorial DdpGgJpO6Gs).

Dos familias:
 A) «Edit» 1‑bit: blanco y negro puros con punteado (tramado tipo ruido azul) en los medios tonos, resplandor en los
    blancos, cortes de 6–16 cuadros, sacudidas y franja horizontal centrada en un cuadro vertical.
 B) Silueta roja: sólido rojo multiplicado sobre el plano, persona recortada (MediaPipe) llevada a negro con la curva
    (255→0), alternancia plano a color / silueta, máscara que barre y sol circular detrás.

    Variante «reel» (medida cuadro a cuadro en DdmKrMEN_b-, 263 cuadros a 29.97 fps, 1920×1080): `"perfil": "reel"` o la
    escena sa_silueta_reel. Rojo de un solo canal con curva exponencial sobre la luminancia, ventanas rectangulares fijas
    que cambian por corte cada 5–7 cuadros y revelan otro acabado (claro, negativo, natural o rojo), plano natural por
    mapa de degradado y persona generada por código (busto de espaldas / brazos abiertos).

Escenas (SHOTS): sa_plano, sa_blanco, sa_figura, sa_contador, sa_letreros, sa_espiral, sa_ojo, sa_esfera, sa_silueta_roja,
sa_silueta_reel.
Gráficos (GFX): sa_texto (palabra del gancho / CTA en Montserrat).
Todo uint8 + OpenCV. Las escenas A se dibujan al tamaño de la franja y se pegan sobre negro.
"""
import os, math
import numpy as np, cv2
PE = globals().get("PE")
HERE = os.path.dirname(os.path.abspath(__file__))
_C = {}
BANDA = [0.3167, 0.6833]          # medido: y 608–1311 de 1920 (704 px, 1.534:1)


# ───────────────────────── utilidades comunes ─────────────────────────
def _rng(*k):
    return np.random.default_rng(PE.hash_estable(k))


def _bn(h, w):
    """Mapa de umbrales tipo ruido azul (sin grumos), en mosaico. Fijo: el punteado no hierve entre cuadros."""
    if "bn" not in _C:
        r = np.random.default_rng(7)
        n = r.random((192, 192)).astype(np.float32)
        for _ in range(5):
            pad = np.pad(n, 8, mode="wrap")                 # desenfoque con borde envolvente (el mosaico no deja costura)
            n = n - cv2.GaussianBlur(pad, (0, 0), 1.3)[8:-8, 8:-8]
            o = np.argsort(n.ravel()); rk = np.empty_like(o); rk[o] = np.arange(o.size)
            n = (rk.reshape(n.shape) / o.size).astype(np.float32)
        _C["bn"] = (n * 236 + 10).astype(np.uint8)        # 10..246: el negro y el blanco puros no se puntean
    t = _C["bn"]
    return np.tile(t, (h // 192 + 1, w // 192 + 1))[:h, :w]


_NIV, _MOS = 48, 192              # grises que distingue la trama por difusión y lado del mosaico


def _difusion():
    """Trama de difusión de error (Floyd–Steinberg) ya resuelta por nivel de gris, en mosaico: da los «gusanos»
    y rayitas diagonales del original sin recorrer cada cuadro píxel por píxel, y no hierve entre cuadros."""
    if "dif" not in _C:
        W_, H_, L = _MOS, _MOS, _NIV
        v = np.linspace(0, 1, L, dtype=np.float32)
        r = np.random.default_rng(3)
        ac = np.tile(r.uniform(-.25, .25, (W_ + 2, 1)).astype(np.float32), (1, L))
        o = np.zeros((H_, W_, L), np.uint8)
        for y in range(-24, H_):                          # 24 renglones de arranque que no se guardan
            sg = np.zeros((W_ + 2, L), np.float32)
            rg = range(W_) if y % 2 == 0 else range(W_ - 1, -1, -1)      # ida y vuelta: las rayas no se cargan a un lado
            d = 1 if y % 2 == 0 else -1
            for x in rg:
                q = v + ac[x + 1]
                n = q >= .5
                if y >= 0:
                    o[y, x] = n
                e = q - n
                ac[x + 1 + d] += e * .4375
                sg[x + 1 - d] += e * .1875; sg[x + 1] += e * .3125; sg[x + 1 + d] += e * .0625
            sg[1] += sg[W_ + 1]; sg[W_] += sg[0]          # el mosaico pega por los lados
            ac = sg
        o[:, :, 0] = 0; o[:, :, -1] = 1
        _C["dif"] = np.ascontiguousarray(np.moveaxis(o, 2, 0) * 255).ravel()
    return _C["dif"]


def _trama(g):
    """Gris uint8 -> 0/255 con la trama de difusión."""
    D = _difusion()
    h, w = g.shape
    k = ("difxy", h, w)
    if k not in _C:
        yy, xx = np.mgrid[0:h, 0:w]
        _C[k] = ((yy % _MOS) * _MOS + xx % _MOS).astype(np.int32)
    if "difn" not in _C:
        _C["difn"] = np.round(np.arange(256) / 255.0 * (_NIV - 1)).astype(np.int32) * _MOS * _MOS
    return D[_C["difn"][g] + _C[k]]


def _bit(g, u=None):
    """Gris uint8 -> 1 bit con punteado. u: contraste, pivote, gamma, bloom, radio, corte, grano, suave,
    trama ("azul" de fábrica: ruido parejo · "difusion": la rayita diagonal del original)."""
    u = u or {}
    c, pv, gm = u.get("contraste", 1.9), u.get("pivote", 118), u.get("gamma", 1.0)
    k = ("lut", c, pv, gm)
    if k not in _C:
        x = np.arange(256, dtype=np.float32)
        x = 255 * (x / 255) ** gm
        _C[k] = np.clip((x - pv) * c + pv, 0, 255).astype(np.uint8)
    g = cv2.LUT(g, _C[k])
    b = u.get("bloom", 0.55)
    if b > 0:                                             # resplandor: solo lo que pasa del corte, desenfocado y sumado
        hi = cv2.threshold(g, u.get("corte", 215), 255, cv2.THRESH_TOZERO)[1]
        rad = u.get("radio", 0.028) * g.shape[1]          # medido: halo de ~30 px en 1080 (2.8 % del ancho)
        sm = cv2.resize(hi, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA)
        sm = cv2.GaussianBlur(sm, (0, 0), max(rad / 4 / 1.6, .6))
        g = cv2.add(g, cv2.convertScaleAbs(cv2.resize(sm, (g.shape[1], g.shape[0])), alpha=b))
    gr = max(int(u.get("grano", 1)), 1)
    h, w = g.shape
    if u.get("trama") == "difusion":
        if gr > 1:                                        # el punto mide "grano" px; el contorno se queda a resolución completa
            sm = cv2.resize(g, (-(-w // gr), -(-h // gr)), interpolation=cv2.INTER_AREA)
            o = cv2.resize(_trama(sm), None, fx=gr, fy=gr, interpolation=cv2.INTER_NEAREST)[:h, :w]
            o = np.where(g < 14, 0, np.where(g > 241, 255, o)).astype(np.uint8)
        else:
            o = _trama(g)
    else:
        if gr > 1:
            t = cv2.resize(_bn(h // gr + 1, w // gr + 1), None, fx=gr, fy=gr, interpolation=cv2.INTER_NEAREST)[:h, :w]
        else:
            t = _bn(h, w)
        o = cv2.compare(g, t, cv2.CMP_GT)
    s = u.get("suave", 0.55)
    return cv2.GaussianBlur(o, (0, 0), s) if s > 0 else o


def _sacude(img, i, s):
    """Sacudida: {"px": 2, "cada": 3, "eje": "y"|"xy", "deriva": [dx,dy] px/cuadro, "golpes": [[cuadro, dx, dy, cuadros]]}."""
    q = s.get("sacudida")
    if not q:
        return img
    dx = dy = 0.0
    px, cada = q.get("px", 0), max(q.get("cada", 3), 1)
    if px:
        r = _rng("sh", s.get("_start", 0), i // cada)
        a = r.uniform(-1, 1, 2) * px
        dy += a[1]
        if q.get("eje", "y") == "xy":
            dx += a[0]
    if q.get("deriva"):
        st = i // cada * cada
        dx += q["deriva"][0] * st; dy += q["deriva"][1] * st
    for gp in q.get("golpes", []):
        f0, gx, gy = gp[0], gp[1], gp[2]
        n = gp[3] if len(gp) > 3 else 1
        if f0 <= i < f0 + n:
            dx += gx; dy += gy
    if abs(dx) < .01 and abs(dy) < .01:
        return img
    M = np.float32([[1, 0, dx], [0, 1, dy]])
    return cv2.warpAffine(img, M, (img.shape[1], img.shape[0]), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)


def _banda(R):
    """Franja de la familia A. Se midió en vertical (franja 1.534:1 al centro, negro arriba y abajo). En 16:9 la imagen
    llena el cuadro; en cuadrado conserva la proporción de la franja."""
    f = PE.fmt(R.W, R.H)
    if f == "v":
        return BANDA
    if f == "h":
        return [0.0, 1.0]
    h = min(R.W / 1.534 / R.H, 1.0)
    return [.5 - h / 2, .5 + h / 2]


def _tam(R, s):
    b = s.get("banda") or _banda(R)
    y0, y1 = int(round(b[0] * R.H)), int(round(b[1] * R.H))
    return R.W, y1 - y0, y0


def _fin(R, s, i, g):
    """Cola común de la familia A: sacudida -> estrobo -> 1 bit -> franja sobre negro."""
    W, bh, y0 = _tam(R, s)
    g = _sacude(g, i, s)
    u = dict(s.get("umbral", {}))
    e = s.get("estrobo")
    if e and (i // e.get("cada", 1)) % 2 == 1:           # estrobo: cuadros alternos más oscuros y sin resplandor
        g = cv2.convertScaleAbs(g, alpha=e.get("gain", .45)); u["bloom"] = 0
    if s.get("invertir"):
        g = 255 - g
    o = _bit(g, u)
    f = np.zeros((R.H, R.W, 3), np.uint8)
    f[y0:y0 + bh] = cv2.merge([o, o, o])
    return f


def _txt(text, px, weight="Black", tr=0.0):
    k = ("t", text, px, weight, tr)
    if k not in _C:
        _C[k] = PE.text_rgba(text, px, weight, "#ffffff", tr)
    return _C[k]


def _pega_txt(g, text, px, cx, cy, val=255, weight="Black", tr=0.0, anchor="c"):
    """Texto sobre lienzo gris (una canal)."""
    a = _txt(text, px, weight, tr)[..., 3]
    h, w = a.shape
    x0 = int(cx - w / 2) if anchor == "c" else int(cx)
    y0 = int(cy - h / 2)
    X0, Y0, X1, Y1 = max(x0, 0), max(y0, 0), min(x0 + w, g.shape[1]), min(y0 + h, g.shape[0])
    if X1 <= X0 or Y1 <= Y0:
        return
    al = a[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0]
    reg = g[Y0:Y1, X0:X1]
    g[Y0:Y1, X0:X1] = cv2.add(cv2.multiply(reg, 255 - al, scale=1 / 255), cv2.multiply(np.full_like(reg, val), al, scale=1 / 255))


# ───────────────────────── familia A: escenas ─────────────────────────
def sa_plano(R, s, i, k):
    """Material (video o imagen) -> 1 bit. Claves: src, in, speed, cam (del motor, pon "auto_blur": false), umbral, sacudida,
    estrobo, invertir, espejo ("x": calidoscopio izquierda/derecha), banda,
    niveles [negro, blanco] (niveles automáticos: fracción objetivo de negro y de blanco puros; sustituye contraste/pivote)."""
    W, bh, _ = _tam(R, s)
    sp = {kk: v for kk, v in s.items() if kk in ("src", "in", "speed", "flip", "fit", "color")}
    sp["cam"] = s.get("camara", {"s": [1.0, 1.0]})
    f = R.plate(sp, i, s["dur"], 1.0, W, bh)
    g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
    if s.get("espejo") == "x":
        g[:, W // 2:] = g[:, :W - W // 2][:, ::-1]
    au = s.get("niveles")                      # [negro, blanco]: fracción del cuadro que debe quedar negra pura / blanca pura
    if au:
        key = ("niv", s.get("_start", 0), s.get("src"))
        if key not in _C:                      # se mide una vez (primer cuadro pedido del plano) y se fija: no parpadea
            lo, hi = np.percentile(g[::4, ::4], [au[0] * 100, 100 - au[1] * 100])
            x = np.arange(256, dtype=np.float32)
            _C[key] = np.clip((x - lo) / max(hi - lo, 1) * 255, 0, 255).astype(np.uint8)
        g = cv2.LUT(g, _C[key])
        s = dict(s); s["umbral"] = {"contraste": 1.0, "pivote": 128, **{kk: v for kk, v in s.get("umbral", {}).items() if kk not in ("contraste", "pivote", "gamma")}}
    return _fin(R, s, i, g)


def _persona(g, cx, pie, alto, val=255, brazos=0.0, grosor=1.0):
    """Persona de frente dibujada por código. brazos: 0 = en cruz, 1 = caídos. Sin rasgos (silueta)."""
    u = alto / 8.0
    cab = (int(cx), int(pie - 7.25 * u))
    cv2.circle(g, cab, int(.62 * u * grosor), val, -1, cv2.LINE_AA)
    hom, cad = pie - 6.45 * u, pie - 3.9 * u
    t = np.array([[cx - 1.05 * u * grosor, hom], [cx + 1.05 * u * grosor, hom], [cx + .8 * u * grosor, cad], [cx - .8 * u * grosor, cad]], np.int32)
    cv2.fillConvexPoly(g, t, val, cv2.LINE_AA)
    ang = brazos * math.radians(78)
    for sg in (-1, 1):
        x0, y0 = cx + sg * .95 * u * grosor, hom + .28 * u
        x1, y1 = x0 + sg * 2.9 * u * math.cos(ang), y0 + 2.9 * u * math.sin(ang)
        cv2.line(g, (int(x0), int(y0)), (int(x1), int(y1)), val, max(int(.5 * u * grosor), 1), cv2.LINE_AA)
        cv2.circle(g, (int(x1), int(y1)), max(int(.3 * u * grosor), 1), val, -1, cv2.LINE_AA)
        cv2.line(g, (int(cx + sg * .42 * u * grosor), int(cad - .2 * u)), (int(cx + sg * .5 * u * grosor), int(pie)), val, max(int(.62 * u * grosor), 1), cv2.LINE_AA)
    cv2.line(g, (int(cx), int(hom - .1 * u)), cab, val, max(int(.42 * u * grosor), 1), cv2.LINE_AA)


def sa_blanco(R, s, i, k):
    """Tarjeta blanca con dos figuras diminutas al centro (cuadro de arranque y de bucle)."""
    W, bh, _ = _tam(R, s)
    g = np.full((bh, W), 252, np.uint8)
    h = s.get("alto", .2) * bh
    for sg in (-1, 1):
        _persona(g, W / 2 + sg * .02 * W, bh * .5 + h / 2, h, 70, brazos=1.0, grosor=.8)
    return _fin(R, s, i, g)


def sa_figura(R, s, i, k):
    """Figura de brazos abiertos que brilla sobre negro. modo: "cruz" (cuerpo entero), "busto" (masa blanca abajo), "lejos"."""
    W, bh, _ = _tam(R, s)
    g = np.zeros((bh, W), np.uint8)
    modo = s.get("modo", "cruz")
    v = s.get("valor", 255)
    if modo == "cruz":
        h = bh * 1.05
        cv2.rectangle(g, (int(W * .24), int(bh * .19)), (int(W * .76), int(bh * .30)), 96, -1)      # travesaño gris (se puntea)
        _persona(g, W / 2, bh * 1.03, h, v, brazos=s.get("brazos", 0.0))
    elif modo == "busto":
        cv2.rectangle(g, (0, int(bh * .12)), (W, int(bh * .2)), 80, -1)
        pts = np.array([[0, bh], [0, bh * .62], [W * .3, bh * .5], [W * .42, bh * .34], [W * .58, bh * .34], [W * .7, bh * .5], [W, bh * .62], [W, bh]], np.int32)
        cv2.fillPoly(g, [pts], v, cv2.LINE_AA)
        cv2.ellipse(g, (W // 2, int(bh * .2)), (int(W * .06), int(bh * .15)), 0, 0, 360, v, -1, cv2.LINE_AA)
        cv2.ellipse(g, (W // 2, int(bh * .21)), (int(W * .042), int(bh * .115)), 0, 0, 360, 120, -1, cv2.LINE_AA)
    else:                                                                                           # lejos
        cv2.rectangle(g, (int(W * .2), 0), (int(W * .8), bh), 26, -1)
        _persona(g, W / 2, bh * .68, bh * .36, v, brazos=0.0, grosor=1.5)
    g = cv2.GaussianBlur(g, (0, 0), 1.2)
    return _fin(R, s, i, g)


_SEG = {"0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc", "5": "afgcd", "6": "afgedc", "7": "abc", "8": "abcdefg", "9": "abfgcd"}


def _digito(g, ch, x, y, w, h, val=255):
    t = max(int(w * .2), 2)
    P = {"a": ((x, y), (x + w, y)), "b": ((x + w, y), (x + w, y + h / 2)), "c": ((x + w, y + h / 2), (x + w, y + h)),
         "d": ((x, y + h), (x + w, y + h)), "e": ((x, y + h / 2), (x, y + h)), "f": ((x, y), (x, y + h / 2)), "g": ((x, y + h / 2), (x + w, y + h / 2))}
    for sgm in _SEG.get(ch, ""):
        (a, b), (c, d) = P[sgm]
        m = t * .75
        if a == c: b += m; d -= m
        else: a += m; c -= m
        cv2.line(g, (int(a), int(b)), (int(c), int(d)), val, t, cv2.LINE_AA)


def _tipo(nombre, px, wg=900, wd=62):
    """Letra de los letreros: Archivo variable (peso, ancho)."""
    k = ("tipo", nombre, px, wg, wd)
    if k not in _C:
        from PIL import ImageFont
        F = os.path.join(HERE, "..", "fonts")
        f = ImageFont.truetype(os.path.join(F, "kt", "Archivo-var.ttf"), px)
        f.set_variation_by_axes([wg, wd])
        _C[k] = f
    return _C[k]


def _rot(g, text, x, y, alto, val=255, ancho=None, wg=900, wd=62, ancla="i"):
    """Rótulo con la mayúscula de `alto` px y la base en y; `ancho` lo estira o aprieta a esa medida. ancla: i, c, d."""
    from PIL import Image, ImageDraw
    k = ("rot", text, int(alto), wg, wd)
    if k not in _C:
        px = int(alto * 1.44) + 1
        f = _tipo("archivo", px, wg, wd)
        bb = f.getbbox(text)
        im = Image.new("L", (bb[2] - bb[0] + 4, bb[3] - bb[1] + 4), 0)
        ImageDraw.Draw(im).text((2 - bb[0], 2 - bb[1]), text, font=f, fill=255)
        a = np.asarray(im)
        _C[k] = a
    a = _C[k]
    if ancho:
        a = cv2.resize(a, (max(int(ancho), 2), a.shape[0]), interpolation=cv2.INTER_AREA)
    h, w = a.shape
    x0 = int(x - (w / 2 if ancla == "c" else w if ancla == "d" else 0)); y0 = int(y - h)
    X0, Y0, X1, Y1 = max(x0, 0), max(y0, 0), min(x0 + w, g.shape[1]), min(y0 + h, g.shape[0])
    if X1 > X0 and Y1 > Y0:
        al = a[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0]; reg = g[Y0:Y1, X0:X1]
        g[Y0:Y1, X0:X1] = cv2.add(cv2.multiply(reg, 255 - al, scale=1 / 255), cv2.multiply(np.full_like(reg, val), al, scale=1 / 255))
    return w


def _cifras(g, txt, x, y, dw, dh, val=255, incl=.10):
    """Cifras de 7 segmentos inclinadas; devuelve dónde termina."""
    cap = np.zeros_like(g)
    for c in txt:
        if c == ":":
            for yy in (.30, .70):
                cv2.circle(cap, (int(x + dw * .02), int(y + dh * yy)), max(int(round(dw * .15)), 2), val, -1, cv2.LINE_AA)
            x += dw * .52
        else:
            _digito(cap, c, x, y, dw, dh, val)
            x += dw * 1.46
    M = np.float32([[1, -incl, incl * (y + dh)], [0, 1, 0]])
    cv2.max(g, cv2.warpAffine(cap, M, (g.shape[1], g.shape[0]), flags=cv2.INTER_LINEAR), g)
    return x


def _hora(cs):
    cs = max(int(round(cs)), 0)
    return "%d:%02d:%02d" % (cs // 6000, cs // 100 % 60, cs % 100)


def sa_contador(R, s, i, k):
    """Tablero inclinado con reloj de 7 segmentos y dos placas. Claves: cuenta [de, a] en centésimas (corre de
    verdad a lo largo del plano) o base + baja/base2 (centésimas al azar, como en el original); rotulo; placa [grande,
    chico]; placa2 [grande, chico]; botones y activo (cuál va encendido); rz, escala, dx, dy."""
    W, bh, _ = _tam(R, s)
    Wc = W if PE.fmt(R.W, R.H) == "v" else min(W, int(bh * 1.62))      # fuera de vertical el tablero conserva su proporción medida
    cw, ch = int(Wc * 1.62), int(bh * 1.7)
    if s.get("cuenta"):
        a, b = s["cuenta"]
        txt = _hora(a + (b - a) * min(i / max(s["dur"] - 1, 1), 1))
    else:
        cs = _rng("cnt", s.get("_start", 0), i).integers(0, 100)
        txt = (s.get("base2", "0:14") if s.get("baja") and i >= s["baja"] else s.get("base", "0:15")) + ":%02d" % cs
    ck = ("tablero", W, bh, repr([s.get(q) for q in ("rotulo", "placa", "placa2", "botones", "activo")]))
    if ck not in _C:
        g = np.zeros((ch, cw), np.uint8)

        x0 = cw * .15
        g[:int(ch * .26), :int(cw * .40)] = np.tile(np.linspace(205, 92, int(cw * .40)).astype(np.uint8), (int(ch * .26), 1))       # placa gris: se puntea
        _rot(g, s.get("rotulo", "TIEMPO REAL"), x0, ch * .345, ch * .030, 255, wg=700, wd=80)
        A, B = s.get("placa", ["PATADA", "LATERAL"]), s.get("placa2", ["1×", "SIN CÁMARA LENTA"])
        px0, px1, py0 = cw * .555, cw * .90, ch * .155
        gr = max(int(ch * .0045), 2)
        h1, h2 = ch * .125, ch * .085                                          # placa grande con marco; placa chica invertida
        cv2.rectangle(g, (int(px0), int(py0)), (int(px1), int(py0 + h1)), 255, gr)
        w_ = _rot(g, A[0], px0 + cw * .012, py0 + h1 * .84, h1 * .66, 255)
        _rot(g, A[1], px0 + cw * .022 + w_, py0 + h1 * .80, h1 * .30, 255, ancho=min(px1 - cw * .012 - (px0 + cw * .022 + w_), cw * .155))
        for q in range(5):                                                      # franjas de aviso
            xx = px0 + cw * .024 + w_ + q * cw * .020
            cv2.fillConvexPoly(g, np.array([[xx + cw * .010, py0 + h1 * .16], [xx + cw * .020, py0 + h1 * .16], [xx + cw * .010, py0 + h1 * .40], [xx, py0 + h1 * .40]], np.int32), 215, cv2.LINE_AA)
        y2 = py0 + h1 + ch * .012
        cv2.rectangle(g, (int(px0), int(y2)), (int(px1), int(y2 + h2)), 255, -1)
        w_ = _rot(g, B[0], px0 + cw * .012, y2 + h2 * .80, h2 * .60, 0)
        _rot(g, B[1], px0 + cw * .024 + w_, y2 + h2 * .74, h2 * .36, 0, wg=800, wd=74, ancho=min(px1 - cw * .012 - (px0 + cw * .024 + w_), cw * .19))
        by = ch * .80; bt = s.get("botones", ["SALUDO", "AIRE", "DISTANCIA", "YA"]); ac = s.get("activo", len(bt) - 1)
        cv2.rectangle(g, (int(x0 - cw * .01), int(by - ch * .040)), (int(cw * .74), int(by + ch * .040)), 104, -1)
        bw = (cw * .74 - x0) / len(bt)
        for q, b_ in enumerate(bt):
            xa, xb = int(x0 + q * bw + cw * .003), int(x0 + (q + 1) * bw - cw * .010)
            cv2.rectangle(g, (xa, int(by - ch * .026)), (xb, int(by + ch * .026)), 255 if q == ac else 0, -1)
            _rot(g, b_, (xa + xb) / 2, by + ch * .013, ch * .024, 0 if q == ac else 255, wg=800, wd=74, ancla="c")
        _C[ck] = g
    g = _C[ck].copy()
    _cifras(g, txt, cw * .165, ch * .395, cw * .066, ch * .335)
    M = cv2.getRotationMatrix2D((cw / 2, ch / 2), s.get("rz", 17), s.get("escala", .66))
    M[0, 2] += W / 2 - cw / 2 + s.get("dx", -.01) * Wc
    M[1, 2] += bh / 2 - ch / 2 + s.get("dy", .045) * bh
    if s.get("umbral") is None:
        s = dict(s, umbral={"trama": "difusion", "contraste": 1.0, "pivote": 128, "grano": max(int(round(W / 960.0)), 1), "bloom": .4})
    return _fin(R, s, i, cv2.warpAffine(g, M, (W, bh), flags=cv2.INTER_AREA))


def _letrero(word, px):
    k = ("sign", word, px)
    if k not in _C:
        a = _txt(word, px, "Black", -0.02)[..., 3]
        th, tw = a.shape
        w, h = int(tw * 1.22), int(tw * 1.9)
        g = np.zeros((h, w), np.uint8)
        c = w * .24
        oc = np.array([[c, 0], [w - c, 0], [w, c], [w, h - c], [w - c, h], [c, h], [0, h - c], [0, c]], np.int32)
        cv2.fillConvexPoly(g, oc, 255, cv2.LINE_AA)
        y0, x0 = (h - th) // 2, (w - tw) // 2
        g[y0:y0 + th, x0:x0 + tw] = cv2.subtract(g[y0:y0 + th, x0:x0 + tw], a)
        t = tw * .2
        for sg in (-1, 1):
            cy = h / 2 + sg * (th / 2 + t * 1.5)
            cv2.fillConvexPoly(g, np.array([[w / 2, cy + sg * t], [w / 2 - t, cy - sg * t * .7], [w / 2 + t, cy - sg * t * .7]], np.int32), 0, cv2.LINE_AA)
        _C[k] = g
    return _C[k]


def _letrero_forma(sign):
    """Contorno relleno del letrero (para que uno tape a otro)."""
    k = ("forma", sign.shape, int(sign[::7, ::7].sum()))
    if k not in _C:
        cs, _ = cv2.findContours(sign, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        m = np.zeros_like(sign); cv2.drawContours(m, cs, -1, 255, -1)
        _C[k] = m
    return _C[k]


def sa_letreros(R, s, i, k):
    """Letreros octagonales con una palabra que se multiplican: cada cuadro es un acomodo distinto con más letreros.
    Claves: palabra ("ALERTA"), cuenta ([2,2,2,4,5,6,8]), rz (-68: la palabra queda casi vertical), ruido (granos sueltos)."""
    W, bh, _ = _tam(R, s)
    g = np.zeros((bh, W), np.uint8)
    if s.get("acumula"):                                                                             # cada letrero entra y se queda: suma sin parpadear
        sign = _letrero(s.get("palabra", "YA"), int(bh * s.get("tam", .30)))
        sh, sw = sign.shape
        n = min(s.get("de", 0) + i // max(s.get("cada", 1), 1) + 1, s.get("max", 9))
        r = _rng("letac", s.get("semilla", 1))
        sit = s.get("sitios") or [[.50, .50, 1.0], [.16, .30, .72], [.84, .70, .78], [.80, .20, .56], [.22, .82, .60], [.36, .14, .46], [.64, .90, .50], [.04, .62, .52], [.97, .42, .50]]
        for q in range(n):
            x_, y_, e_ = sit[q % len(sit)]
            M = cv2.getRotationMatrix2D((sw / 2, sh / 2), s.get("rz", -14) + r.uniform(-8, 8), e_ * (1.10 if q == n - 1 and i % max(s.get("cada", 1), 1) == 0 else 1.0))
            M[0, 2] += x_ * W - sw / 2; M[1, 2] += y_ * bh - sh / 2
            lay = cv2.warpAffine(sign, M, (W, bh), flags=cv2.INTER_AREA)
            mk = cv2.dilate(cv2.warpAffine(_letrero_forma(sign), M, (W, bh), flags=cv2.INTER_NEAREST), np.ones((9, 9), np.uint8))
            g = np.where(mk > 0, lay, g)
        if s.get("umbral") is None:
            s = dict(s, umbral={"trama": "difusion", "contraste": 1.0, "pivote": 128, "grano": max(int(round(W / 960.0)), 1), "bloom": .4})
        return _fin(R, s, i, g)
    cu = s.get("cuenta", [2, 2, 2, 4, 5, 6, 8])
    n = cu[min(i, len(cu) - 1)]
    r = _rng("let", s.get("_start", 0), i)
    if s.get("ruido", True):                                                                         # manchas de grano gris
        for _ in range(2):
            cv2.circle(g, (int(r.uniform(0, W)), int(r.uniform(0, bh))), int(bh * .22), 38, -1)
        g = cv2.blur(g, (61, 61))
    sign = _letrero(s.get("palabra", "ALERTA"), int(bh * .2))
    sh, sw = sign.shape
    cols = max(int(math.ceil(n / 2)), 1)
    for j in range(n):
        sc = r.uniform(.45, .8) if n > 3 else r.uniform(.8, 1.05)
        if n <= 3:
            cx, cy = W * (.12 + .78 * (j / max(n - 1, 1))) + r.uniform(-.04, .04) * W, bh * r.uniform(.35, .65)
        else:
            cx = W * ((j // 2 + .5) / cols) + r.uniform(-.05, .05) * W
            cy = bh * (.28 + .5 * (j % 2)) + r.uniform(-.08, .08) * bh
        M = cv2.getRotationMatrix2D((sw / 2, sh / 2), s.get("rz", -68) + r.uniform(-9, 9), sc)
        M[0, 2] += cx - sw / 2; M[1, 2] += cy - sh / 2
        lay = cv2.warpAffine(sign, M, (W, bh), flags=cv2.INTER_LINEAR)
        mk = cv2.warpAffine(np.full_like(sign, 255), M, (W, bh), flags=cv2.INTER_NEAREST)
        mk = cv2.dilate(mk, np.ones((9, 9), np.uint8))                                              # filo negro entre letreros
        g = np.where(mk > 0, lay, g)
    return _fin(R, s, i, g)


def _polar(W, bh, cx, cy):
    k = ("pol", W, bh, cx, cy)
    if k not in _C:
        y, x = np.mgrid[0:bh // 2, 0:W // 2].astype(np.float32)
        dx, dy = x * 2 - cx * W, (y * 2 - cy * bh) * 1.25
        _C[k] = (np.sqrt(dx * dx + dy * dy) / bh, np.arctan2(dy, dx))
    return _C[k]


def sa_espiral(R, s, i, k):
    """Remolino por código con disco oscuro al centro (gira un poco por cuadro). modo "rayos": abanico de rayos + medio disco
    abajo (úsalo con estrobo)."""
    W, bh, _ = _tam(R, s)
    cx, cy = s.get("cx", .5), s.get("cy", .5)
    r, th = _polar(W, bh, cx, cy)
    if s.get("modo") == "rayos":
        r2, th2 = _polar(W, bh, .5, .08)
        v = (np.cos(th2 * 26) > .82) & (r2 > .1) & (th2 > .12) & (th2 < math.pi - .12)
        g = np.where(v, 255, 0).astype(np.uint8)
        g = cv2.resize(g, (W, bh), interpolation=cv2.INTER_LINEAR)
        cv2.ellipse(g, (W // 2, int(bh * .06)), (int(W * .09), int(bh * .07)), 0, 0, 360, 255, -1, cv2.LINE_AA)
        cv2.circle(g, (W // 2, int(bh * 1.08)), int(bh * .3), 70, -1, cv2.LINE_AA)
        cv2.circle(g, (W // 2, int(bh * 1.1)), int(bh * .3), 0, -1, cv2.LINE_AA)
        for sg in (-1, 1):                                                                           # rombos laterales
            for yy in (.2, .55, .9):
                c = (int(W / 2 + sg * W * .42), int(bh * yy))
                cv2.fillConvexPoly(g, np.array([[c[0], c[1] - bh * .12], [c[0] + W * .05, c[1]], [c[0], c[1] + bh * .12], [c[0] - W * .05, c[1]]], np.int32), 255, cv2.LINE_AA)
        return _fin(R, s, i, g)
    ph = i * s.get("giro", .09)
    v = np.sin(s.get("brazos", 5) * th + 9.0 * np.log(r + .03) - ph * 4) * .5 + .5
    v = v * np.clip((r - .2) * 2.2, 0, 1) ** .6 * 235 + 12
    ring = np.exp(-((r - .27) / .035) ** 2) * 150                                                   # aro claro del ojo del remolino
    g = np.clip(v + ring, 0, 255)
    g[r < .2] = 8
    g = cv2.resize(g.astype(np.uint8), (W, bh), interpolation=cv2.INTER_LINEAR)
    return _fin(R, s, i, g)


def sa_ojo(R, s, i, k):
    """Ojo dibujado por código sobre blanco: párpado, pestañas, iris con fibras y brillo. El iris tiembla 1–2 px."""
    W, bh, _ = _tam(R, s)
    g = np.full((bh, W), 250, np.uint8)
    r = _rng("ojo", i // 3)
    cx, cy = W * .5 + r.uniform(-2, 2), bh * .58
    a, b = W * .3, bh * .2
    xs = np.linspace(-1, 1, 60)
    up = np.stack([cx + xs * a, cy - b * (1 - xs ** 2) ** .8 - xs * bh * .03], 1)
    lo = np.stack([cx + xs * a, cy + b * .62 * (1 - xs ** 2) ** .9 - xs * bh * .03], 1)
    mk = np.zeros_like(g); cv2.fillPoly(mk, [np.concatenate([up, lo[::-1]]).astype(np.int32)], 255, cv2.LINE_AA)
    ir = np.full_like(g, 250)
    R0 = int(bh * .2)
    cv2.circle(ir, (int(cx), int(cy - bh * .02)), R0, 60, -1, cv2.LINE_AA)
    rr = _rng("fib")
    for _ in range(90):
        t = rr.uniform(0, 2 * math.pi); r0 = rr.uniform(.45, .6) * R0; r1 = rr.uniform(.8, .98) * R0
        cv2.line(ir, (int(cx + r0 * math.cos(t)), int(cy - bh * .02 + r0 * math.sin(t))), (int(cx + r1 * math.cos(t)), int(cy - bh * .02 + r1 * math.sin(t))), int(rr.uniform(20, 150)), 2, cv2.LINE_AA)
    cv2.circle(ir, (int(cx), int(cy - bh * .02)), R0, 10, max(int(R0 * .09), 2), cv2.LINE_AA)
    cv2.circle(ir, (int(cx), int(cy - bh * .02)), int(R0 * .42), 6, -1, cv2.LINE_AA)
    cv2.ellipse(ir, (int(cx - R0 * .35), int(cy - bh * .02 - R0 * .45)), (int(R0 * .22), int(R0 * .1)), -25, 0, 360, 255, -1, cv2.LINE_AA)
    g = np.where(mk > 0, ir, g)
    cv2.polylines(g, [up.astype(np.int32)], False, 10, max(int(bh * .012), 2), cv2.LINE_AA)
    cv2.polylines(g, [lo.astype(np.int32)], False, 90, 2, cv2.LINE_AA)
    cv2.polylines(g, [(up - [0, bh * .13]).astype(np.int32)[6:-6]], False, 170, 2, cv2.LINE_AA)       # pliegue
    for j in range(8, 60, 2):                                                                        # pestañas
        x0, y0 = up[j]
        L = bh * (.05 + .05 * (j / 60))
        cv2.line(g, (int(x0), int(y0)), (int(x0 + L * (.3 + j / 60)), int(y0 - L * .8)), 20, 2, cv2.LINE_AA)
    return _fin(R, s, i, g)


def sa_esfera(R, s, i, k):
    """Esfera de retícula blanca con puntos, sobre negro; gira un paso por cuadro."""
    W, bh, _ = _tam(R, s)
    g = np.zeros((bh, W), np.uint8)
    cx, cy, rad = W * .5, bh * .47, bh * .42
    ph = i * .05
    for m in range(10):
        lon = ph + m * math.pi / 10
        ax = abs(rad * math.sin(lon))
        cv2.ellipse(g, (int(cx), int(cy)), (max(int(ax), 1), int(rad)), 0, 0, 360, 255, 3, cv2.LINE_AA)
    for p in range(1, 8):
        la = -math.pi / 2 + p * math.pi / 8
        yy, rx = cy + rad * math.sin(la), rad * math.cos(la)
        cv2.ellipse(g, (int(cx), int(yy)), (int(rx), max(int(rx * .12), 1)), 0, 0, 180, 255, 3, cv2.LINE_AA)
    cv2.circle(g, (int(cx), int(cy)), int(rad), 255, 4, cv2.LINE_AA)
    rr = _rng("est")
    for _ in range(60):
        a, d = rr.uniform(0, 2 * math.pi), rr.uniform(0, .9) * rad
        cv2.circle(g, (int(cx + d * math.cos(a)), int(cy + d * math.sin(a))), 3, 255, -1, cv2.LINE_AA)
    cv2.rectangle(g, (int(W * .9), int(bh * .05)), (int(W * .92), int(bh * .3)), 255, -1)
    return _fin(R, s, i, g)


# ───────────────────────── familia B: silueta roja ─────────────────────────
def _modelo():
    for d in (os.environ.get("SA_MODELOS", ""), os.path.join(HERE, "..", "models"), "/home/claude/tools/models"):
        p = os.path.join(d, "selfie_segmenter.tflite")
        if d and os.path.exists(p):
            return p
    raise SystemExit("sa_silueta_roja: falta selfie_segmenter.tflite (pon la carpeta en SA_MODELOS) o usa la clave \"matte\"")


def sa_matte(bgr):
    """Máscara de persona 0–255 con MediaPipe selfie_segmenter (API tasks). La usa hacer_matte.py y el modo en vivo."""
    if "seg" not in _C:
        import mediapipe as mp
        from mediapipe.tasks import python as mpp
        from mediapipe.tasks.python import vision
        _C["mp"] = mp
        _C["seg"] = vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(
            base_options=mpp.BaseOptions(model_asset_path=_modelo()), output_confidence_masks=True))
    mp = _C["mp"]
    res = _C["seg"].segment(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(bgr[..., ::-1])))
    m = res.confidence_masks[-1].numpy_view()
    return (np.clip(m, 0, 1) * 255).astype(np.uint8)


def _mascara(W, H, mk, p):
    """Máscara de revelado 0–255. tipo: lineal (borde que barre; ang 0 = de izq a der, 90 = de arriba a abajo),
    franja (banda vertical/horizontal: x, ancho), rect (x, y, w, h). de/a: posición 0–1 del borde al inicio y al final."""
    m = np.zeros((H, W), np.uint8)
    t = mk.get("tipo", "lineal")
    q = mk.get("de", 0.0) + (mk.get("a", 1.0) - mk.get("de", 0.0)) * PE.EASE[mk.get("ease", "out")](p)
    if t == "lineal":
        if mk.get("ang", 0) == 90:
            m[:int(q * H)] = 255
        else:
            m[:, :int(q * W)] = 255
    elif t == "franja":
        an = mk.get("ancho", .16)
        if mk.get("ang", 0) == 90:
            m[int((q - an / 2) * H):int((q + an / 2) * H)] = 255
        else:
            m[:, max(int((q - an / 2) * W), 0):int((q + an / 2) * W)] = 255
    elif "x0" in mk or "y0" in mk or "x1" in mk or "y1" in mk:                                     # rect por esquinas (fracciones), fijo
        m[int(round(mk.get("y0", 0.0) * H)):int(round(mk.get("y1", 1.0) * H)), int(round(mk.get("x0", 0.0) * W)):int(round(mk.get("x1", 1.0) * W))] = 255
    else:
        x, y, w, h = mk.get("x", .5), mk.get("y", .5), mk.get("w", .6), mk.get("h", .25)
        w = w * (mk.get("crece", [1, 1])[0] + (mk.get("crece", [1, 1])[1] - mk.get("crece", [1, 1])[0]) * p)
        m[max(int((y - h / 2) * H), 0):int((y + h / 2) * H), max(int((x - w / 2) * W), 0):int((x + w / 2) * W)] = 255
    if mk.get("invertir"):
        m = 255 - m
    return m


def sa_silueta_roja(R, s, i, k):
    """Plano a color <-> silueta negra sobre color pleno (técnica del tutorial).
    Claves: src, in, speed, camara; matte (video/imagen de máscara; si falta se calcula en vivo con MediaPipe);
    rojo ("#e60000"; AI Lab: "#ff7a1a"); mezcla ("multiplicar" | "plano"); sol {x, y, r, color}; negro (0–1, curva 255→0);
    patron: lista de [cuadros, estado, mascara?] con estado "color" | "silueta"; con máscara la silueta solo aparece dentro
    de ella (el resto queda a color) y la máscara puede barrer (de/a). banda: [y0, y1] o [0, 1] para cuadro completo."""
    if s.get("perfil") == "reel":
        return _silueta_reel(R, s, i, k)
    b = s.get("banda", [0.0, 1.0])
    W, y0 = R.W, int(round(b[0] * R.H))
    bh = int(round(b[1] * R.H)) - y0
    sp = {kk: v for kk, v in s.items() if kk in ("src", "in", "speed", "flip", "fit")}
    sp["cam"] = s.get("camara", {"s": [1.0, 1.04]})
    col = R.plate(sp, i, s["dur"], 1.0, W, bh)
    if s.get("matte"):
        ms = dict(sp); ms["src"] = s["matte"]
        m = cv2.cvtColor(R.plate(ms, i, s["dur"], 1.0, W, bh), cv2.COLOR_BGR2GRAY)
    else:
        key = ("mt", s.get("src"), s.get("_start", 0), i)
        if key not in _C:
            sm = cv2.resize(col, (W // 3, bh // 3), interpolation=cv2.INTER_AREA)
            _C[key] = cv2.resize(sa_matte(sm), (W, bh), interpolation=cv2.INTER_LINEAR)
        m = _C[key]
    m = cv2.GaussianBlur(cv2.convertScaleAbs(m, alpha=1.6, beta=-70), (0, 0), 1.5)                  # borde firme
    m3 = cv2.merge([m, m, m])
    if s.get("gris", True) is False:
        pass
    sol = s.get("sol")
    if sol:                                                                                          # sol detrás de la persona
        lay = col.copy()
        cv2.circle(lay, (int(sol.get("x", .68) * W), int(sol.get("y", .22) * bh)), int(sol.get("r", .16) * W),
                   PE.hex2bgr(sol.get("color", "#ff5a4a")), -1, cv2.LINE_AA)
        col = cv2.add(cv2.multiply(col, m3, scale=1 / 255), cv2.multiply(lay, 255 - m3, scale=1 / 255))
    rojo = np.full_like(col, PE.hex2bgr(s.get("rojo", "#e60000")))
    if s.get("mezcla", "multiplicar") == "multiplicar":
        fondo = cv2.multiply(cv2.convertScaleAbs(col, alpha=s.get("fondo_gain", 1.7), beta=45), rojo, scale=1 / 255)
    else:
        fondo = rojo
    ng = s.get("negro", 1.0)
    sujeto = cv2.convertScaleAbs(col, alpha=1 - ng)                                                  # curva: 255 -> 0
    sil = cv2.add(cv2.multiply(sujeto, m3, scale=1 / 255), cv2.multiply(fondo, 255 - m3, scale=1 / 255))
    # estado según el patrón
    est, mk, p, acc = "color", None, 0.0, 0
    pat = s.get("patron", [[s["dur"], "silueta"]])
    for seg in pat:
        if i < acc + seg[0] or seg is pat[-1]:
            est = seg[1]; mk = seg[2] if len(seg) > 2 else None
            p = min(max((i - acc) / max(seg[0] - 1, 1), 0), 1)
            break
        acc += seg[0]
    if est == "color":
        out = col
    elif mk:
        mm = _mascara(W, bh, mk, p)
        out = np.where(cv2.merge([mm, mm, mm]) > 0, sil, col)
    else:
        out = sil
    f = np.zeros((R.H, R.W, 3), np.uint8)
    f[y0:y0 + bh] = out
    return f


# ───────────────────── personas filmadas sobre fondo negro ─────────────────────
def _mate_negro(f, lim=9, pelo=3, cierra=.026, limpia=.0012, tapa=.34):
    """Mate 0–255 de alguien filmado sobre negro: todo lo que recibe luz, con el cinturón, el cuello y el pelo (que casi
    no la reciben) pegados al cuerpo y sin motas sueltas. No usa modelos: sale igual en cualquier máquina.
    cierra: ancho de lo negro que se cose (acercamientos: .06–.09); tapa: parte de arriba del cuerpo donde ningún hueco
    queda abierto (la cabeza); más abajo solo se tapan los chicos, para respetar el aire entre brazo y cuerpo."""
    H0, W0 = f.shape[:2]
    f = cv2.resize(f, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA)
    h, w = f.shape[:2]
    M = max(h, w); u = M / 1920.0
    b_, g_, r_ = cv2.split(f)
    g = cv2.GaussianBlur(cv2.max(cv2.max(b_, g_), r_), (0, 0), max(1.1 * u, .5))
    a = cv2.threshold(g, lim, 255, cv2.THRESH_BINARY)[1]
    n, lab, st, _ = cv2.connectedComponentsWithStats(a, connectivity=8)
    if n < 2:
        return np.zeros((H0, W0), np.uint8)
    gde = st[1:, cv2.CC_STAT_AREA].max()
    ok = np.zeros(n, np.uint8); ok[1:] = (st[1:, cv2.CC_STAT_AREA] > max(limpia * h * w * .25, gde * .012)) * 255
    a = ok[lab]
    y0 = int(np.argmax(a.any(1))); y1 = h - int(np.argmax(a[::-1].any(1)))
    if pelo:                                              # lo casi negro, solo si está pegado a la mitad de arriba del cuerpo
        q = max(int(M * .024 / 2) | 1, 3)
        cerca = cv2.resize(cv2.dilate(cv2.resize(a, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (q, q))), (w, h), interpolation=cv2.INTER_NEAREST)
        cerca[y0 + int((y1 - y0) * .45):] = 0
        bajo = cv2.threshold(cv2.GaussianBlur(g, (0, 0), max(2.2 * u, .8)), pelo, 255, cv2.THRESH_BINARY)[1]
        a = cv2.bitwise_or(a, cv2.bitwise_and(bajo, cerca))
    k = max(int(M * cierra) | 1, 3)                       # cose cinturón, solapa y pelo; lejos de la orilla no engorda
    e = 1 if k < 31 else 3
    z = cv2.resize(a, None, fx=1 / e, fy=1 / e, interpolation=cv2.INTER_AREA) if e > 1 else a
    kz = max(k // e | 1, 3)
    z = cv2.morphologyEx(cv2.copyMakeBorder(z, kz, kz, kz, kz, cv2.BORDER_REPLICATE), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (kz, kz)))[kz:-kz, kz:-kz]
    a = cv2.bitwise_or(a, cv2.threshold(cv2.resize(z, (w, h), interpolation=cv2.INTER_LINEAR), 127, 255, cv2.THRESH_BINARY)[1] if e > 1 else z)
    cs, jer = cv2.findContours(a, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_SIMPLE)
    for c, j in zip(cs, jer[0] if jer is not None else []):
        if j[3] >= 0 and (cv2.contourArea(c) < limpia * h * w * 1.6 or c[:, 0, 1].mean() < y0 + (y1 - y0) * tapa):
            cv2.drawContours(a, [c], -1, 255, -1)
    a = cv2.resize(cv2.GaussianBlur(a, (0, 0), 1.0), (W0, H0), interpolation=cv2.INTER_CUBIC)
    return cv2.convertScaleAbs(cv2.subtract(cv2.GaussianBlur(a, (0, 0), 1.2), 100), alpha=255 / 80.0)     # orilla lisa, un paso hacia adentro


def _sin_filo(f, m, px=5):
    """Quita el filo negro del recorte: cerca de la orilla, el color de la persona se toma de más adentro."""
    d = cv2.erode(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (px * 2 + 1,) * 2))
    r = .25
    ds = cv2.resize(d, None, fx=r, fy=r, interpolation=cv2.INTER_AREA)
    fs = cv2.resize(f, (ds.shape[1], ds.shape[0]), interpolation=cv2.INTER_AREA)
    w = ds.astype(np.float32) / 255 + 1e-4
    num = cv2.GaussianBlur(fs.astype(np.float32) * w[..., None], (0, 0), px * r * 1.6)
    den = cv2.GaussianBlur(w, (0, 0), px * r * 1.6)[..., None]
    rel = cv2.resize(np.clip(num / den, 0, 255).astype(np.uint8), (f.shape[1], f.shape[0]), interpolation=cv2.INTER_LINEAR)
    d = cv2.GaussianBlur(d, (0, 0), px * .5)
    return _mix(f, cv2.max(f, rel), d)


def _cuadros_de(R, src, k):
    """Cuadro k de una fuente, con memoria de los últimos 4 (pedir k y k+1 no regresa la lectura)."""
    S = R.source(src)
    if S.is_img:
        return S.img
    m = _C.setdefault(("cuad", S.path), {})
    k = max(0, min(k, S.n - 1)) if S.n > 0 else max(k, 0)
    if k not in m:
        if len(m) >= 4:
            m.pop(next(iter(m)))
        m[k] = S.frame((k + .01) / S.sfps).copy()
    return m[k]


def _persona_en(R, src, t, mate_k):
    """(color, mate) de la persona en el segundo t. Entre dos cuadros de la toma, los dobla con flujo óptico: la cámara
    lenta sale lisa aunque la toma sea de 24 cuadros."""
    S = R.source(src)
    q = max(t, 0) * (S.sfps if not S.is_img else 1)
    k = int(math.floor(q + 1e-4)); a = q - k

    def par(j):
        ck = ("pm", S.path, j, str(mate_k))
        c = _C.setdefault("pmc", {})
        if ck not in c:
            if len(c) >= 6:
                c.pop(next(iter(c)))
            f = _cuadros_de(R, src, j)
            mm = _mate_negro(f, **mate_k)
            c[ck] = (_sin_filo(f, mm), mm)
        return c[ck]
    if S.is_img or a < .08 or (S.n > 0 and k >= S.n - 1):
        return par(k)
    if a > .92:
        return par(k + 1)
    (f0, m0), (f1, m1) = par(k), par(k + 1)
    h, w = m0.shape
    e = 480.0 / max(h, w)
    fk = ("flujo", S.path, k)
    c = _C.setdefault("flc", {})
    if fk not in c:
        if len(c) >= 3:
            c.pop(next(iter(c)))
        g = [cv2.resize(cv2.addWeighted(cv2.cvtColor(x, cv2.COLOR_BGR2GRAY), .55, y, .45, 0), None, fx=e, fy=e, interpolation=cv2.INTER_AREA) for x, y in ((f0, m0), (f1, m1))]
        D = _C.setdefault("dis", cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM))
        c[fk] = tuple(cv2.resize(D.calc(g[i_], g[1 - i_], None), (w, h), interpolation=cv2.INTER_LINEAR) / e for i_ in (0, 1))
    ida, vta = c[fk]
    yy, xx = _C.setdefault(("rej", h, w), np.mgrid[0:h, 0:w].astype(np.float32))

    def va(im, fl, z):
        return cv2.remap(im, xx - fl[..., 0] * z, yy - fl[..., 1] * z, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    f = cv2.addWeighted(va(f0, ida, a), 1 - a, va(f1, vta, 1 - a), a, 0)
    m = cv2.addWeighted(va(m0, ida, a), 1 - a, va(m1, vta, 1 - a), a, 0)
    m = cv2.convertScaleAbs(cv2.subtract(cv2.GaussianBlur(m, (0, 0), 1.6), 84), alpha=255 / 87.0)
    return f, m


def _reloj(fg, i, fps):
    """Segundo de la toma en el cuadro i: "in" + "speed", o "tiempo": [[cuadro, segundo], …] para frenar y soltar."""
    if fg.get("tiempo"):
        k = fg["tiempo"]
        return float(np.interp(i, [q[0] for q in k], [q[1] for q in k]))
    return fg.get("in", 0) + i / fps * fg.get("speed", 1.0)


def _figuras(R, s, i, W, H):
    """Junta las personas de s["figuras"] a tamaño del lienzo: (color BGR, mate). Cada una: src, in, speed o tiempo, flip,
    alto (altura del cuadro de la toma entre la del lienzo; [a, b] = empuje), x, y (dónde cae el punto "ancla" [ax, ay] de la
    toma), rz, mate {lim, pelo, cierra, limpia}."""
    col = np.zeros((H, W, 3), np.uint8); ma = np.zeros((H, W), np.uint8)
    p = min(max(i / max(s["dur"] - 1, 1), 0), 1)

    def v(q):
        return q[0] + (q[1] - q[0]) * p if isinstance(q, (list, tuple)) else q
    for fg in s["figuras"]:
        f, m = _persona_en(R, fg["src"], _reloj(fg, i, R.fps), fg.get("mate", {}))
        h, w = m.shape
        e = v(fg.get("alto", 1.0)) * H / h
        ax, ay = fg.get("ancla", [.5, .5])
        an = math.radians(v(fg.get("rz", 0)))
        c_, s_ = math.cos(an) * e, math.sin(an) * e
        sx = -1 if fg.get("flip") else 1
        M = np.float32([[c_ * sx, -s_, 0], [s_ * sx, c_, 0]])
        o = M[:, :2] @ np.float32([ax * w, ay * h])
        M[:, 2] = [v(fg.get("x", .5)) * W - o[0], v(fg.get("y", .5)) * H - o[1]]
        itp = cv2.INTER_AREA if e < .7 else cv2.INTER_CUBIC
        if e < .7:                                        # al reducir mucho, primero se achica: los cinturones no parpadean
            r = max(e * 1.4, .02)
            f, m = cv2.resize(f, None, fx=r, fy=r, interpolation=cv2.INTER_AREA), cv2.resize(m, None, fx=r, fy=r, interpolation=cv2.INTER_AREA)
            M[:, :2] /= r; itp = cv2.INTER_LINEAR
        fc = cv2.warpAffine(f, M, (W, H), flags=itp)
        mc = cv2.warpAffine(m, M, (W, H), flags=cv2.INTER_LINEAR)
        if e > 1.05:                                      # al agrandar, la orilla se vuelve a apretar
            mc = cv2.convertScaleAbs(cv2.subtract(cv2.GaussianBlur(mc, (0, 0), 1.1 * e), 90), alpha=255 / 75.0)
        col = _mix(fc, col, mc) if mc.any() else col
        ma = cv2.max(ma, mc)
    return col, ma


def sa_figuras(R, s, i, k):
    """Familia A con personas filmadas sobre negro: se recortan y se ponen sobre "fondo": gris 0–255, [arriba, abajo] o
    {"src", "in", "speed", "camara", "niveles"}. Sobre blanco el traje blanco se funde con el papel y quedan pelo, ojos y
    cinturón. "tono" [negro, blanco, gamma] de la persona; "invertir", "sacudida", "umbral" y "banda" como en sa_plano.
    "raya": {"x0","x1","y","marcas"} dibuja una medida (fracción del lienzo)."""
    W, bh, _ = _tam(R, s)
    fo = s.get("fondo", 0)
    if isinstance(fo, dict):
        sp = {kk: v for kk, v in fo.items() if kk in ("src", "in", "speed", "flip", "fit")}
        sp["cam"] = fo.get("camara", {"s": [1.0, 1.0]})
        g = cv2.cvtColor(R.plate(sp, i, s["dur"], 1.0, W, bh), cv2.COLOR_BGR2GRAY)
        if fo.get("niveles"):
            key = ("nivf", s.get("_start", 0), fo.get("src"), k)
            if key not in _C:
                lo, hi = np.percentile(g[::4, ::4], [fo["niveles"][0] * 100, 100 - fo["niveles"][1] * 100])
                _C[key] = np.clip((np.arange(256, dtype=np.float32) - lo) / max(hi - lo, 1) * 255, 0, 255).astype(np.uint8)
            g = cv2.LUT(g, _C[key])
        g = cv2.convertScaleAbs(g, alpha=fo.get("gain", 1.0))
    elif isinstance(fo, (list, tuple)):
        g = np.repeat(np.linspace(fo[0], fo[1], bh).astype(np.uint8)[:, None], W, 1)
    else:
        g = np.full((bh, W), int(fo), np.uint8)
    col, m = _figuras(R, s, i, W, bh)
    lo, hi, gm = (list(s.get("tono", [8, 150, .85])) + [1.0])[:3]
    tk = ("tono", lo, hi, gm)
    if tk not in _C:
        _C[tk] = np.clip(255 * np.clip((np.arange(256, dtype=np.float32) - lo) / max(hi - lo, 1), 0, 1) ** gm, 0, 255).astype(np.uint8)
    pg = cv2.LUT(cv2.cvtColor(col, cv2.COLOR_BGR2GRAY), _C[tk])
    if s.get("silueta"):
        pg = np.zeros_like(pg)
    g = cv2.add(cv2.multiply(pg, m, scale=1 / 255), cv2.multiply(g, 255 - m, scale=1 / 255))
    ry = s.get("raya")
    if ry:                                                # medida con marcas que se traza en "traza" cuadros
        q = min((i + 1) / max(ry.get("traza", 6), 1), 1)
        xa, xb, yy = ry["x0"] * W, (ry["x0"] + (ry["x1"] - ry["x0"]) * q) * W, int(ry["y"] * bh)
        gr = max(int(round(bh * .0035)), 2); v_ = ry.get("valor", 255)
        cv2.line(g, (int(xa), yy), (int(xb), yy), v_, gr)
        n_ = ry.get("marcas", 9)
        for q_ in range(n_):
            x_ = (ry["x0"] + (ry["x1"] - ry["x0"]) * q_ / (n_ - 1)) * W
            if (x_ - xa) * (xb - xa) >= 0 and abs(x_ - xa) <= abs(xb - xa) + 1:
                l_ = int(bh * (.030 if q_ in (0, n_ - 1) else .014))
                cv2.line(g, (int(x_), yy - l_), (int(x_), yy + l_), v_, gr)
    u = {"trama": "difusion", "contraste": 1.0, "pivote": 128, "grano": max(int(round(W / 960.0)), 1), **s.get("umbral", {})}
    return _fin(R, dict(s, umbral=u), i, g)


# ───────────────────── variante «reel» de la silueta roja (DdmKrMEN_b-) ─────────────────────
# Mapas de degradado del plano natural: [luminancia, color]. Medidos en el reel (mediana por tramo de luminancia).
MAPAS = {
    "cielo_azul": [[0, "#02000b"], [30, "#171939"], [50, "#2a2d58"], [70, "#3d4271"], [90, "#505687"], [110, "#636b9d"], [130, "#7680b3"],
                   [150, "#8a9ccd"], [170, "#9fb0db"], [190, "#a9bbe2"], [255, "#c9d6f2"]],                       # plano cerrado (cielo liso, S≈78)
    "cielo_gris": [[0, "#020101"], [40, "#232c4f"], [77, "#3f4f76"], [92, "#4e5e80"], [107, "#5e6d8b"], [122, "#717b94"], [137, "#818aa2"],
                   [152, "#9099af"], [167, "#9ea9bd"], [182, "#adb9c9"], [197, "#bcc8d5"], [212, "#c8d2dd"], [255, "#e8eef4"]],   # plano abierto (nubes, S≈41)
}
# Percentiles 1·5·25·50·75·95·99 de la luminancia del cielo en el plano natural del reel.
NIVELES = {"cielo_azul": [73, 96, 156, 169, 178, 186, 192], "cielo_gris": [65, 95, 135, 167, 193, 207, 212]}
_PCT = [1, 5, 25, 50, 75, 95, 99]
REEL = {                              # predeterminados medidos (cada uno se puede cambiar en el plano)
    "rojo": "#ff0000",                # un solo canal: tono 0°, saturación 100 % (G = 0 en todo el cuadro)
    "curva": [2.663, 0.0139],         # R = exp(a + k·Y): plano abierto. Plano cerrado: [3.181, 0.0113]
    "vineta": 0.124,                  # caída hacia las esquinas (logarítmica; esquina ≈ ×0.88)
    "tope": "#fe0025",                # al saturar, el rojo se va a rosa: R>243 sube el azul hasta 37
    "gain_ventana": 0.93,             # el rojo dentro de una ventana es 7 % más oscuro que el rojo a cuadro completo
    "suave": 2.2,                     # desenfoque del cielo (px a 1080 de alto)
    "claro": {"fondo": "#fcfcfc", "gain": 3.2, "desat": 0.6, "sube": 4},   # persona recortada sobre blanco, algo levantada y menos azul
    "negativo": {"sat": 1.5, "tono": 6, "luz": 0.89},
}


def _lut_mapa(tabla):
    tb = MAPAS[tabla] if isinstance(tabla, str) else tabla
    cols = np.array([PE.hex2bgr(p[1]) for p in tb], np.float32)
    xs = cols @ np.array([.114, .587, .299], np.float32)             # cada color se coloca en SU luminancia: el mapa no cambia el brillo
    xs[0], xs[-1] = 0, 255
    xs = np.maximum.accumulate(xs + np.arange(len(xs)) * 1e-3)
    lut = np.stack([np.interp(np.arange(256), xs, cols[:, c]) for c in range(3)], 1)
    return np.clip(lut + .5, 0, 255).astype(np.uint8).reshape(256, 1, 3)


def _natural(g, cfg, key, excl=None):
    """Plano natural por mapa de degradado. g: gris uint8. cfg: {"mapa": nombre|tabla, "niveles": nombre|7 percentiles|False}.
    Los niveles igualan los percentiles 1·5·25·50·75·95·99 del cielo (sin la persona: `excl`) a los del reel."""
    mapa = cfg.get("mapa", "cielo_gris")
    niv = cfg.get("niveles", mapa if isinstance(mapa, str) else None)
    if niv:
        dst = NIVELES[niv] if isinstance(niv, str) else niv
        ck = ("niv", key)
        if ck not in _C:                                           # la tabla se calcula una vez por plano (primer cuadro pedido)
            v = g[::4, ::4]
            if excl is not None and (excl[::4, ::4] < 128).sum() > 2000:
                v = v[excl[::4, ::4] < 128]
            src = np.percentile(v, _PCT).astype(np.float32)
            src = np.maximum.accumulate(src + np.arange(7) * 1e-3)
            xs = np.concatenate([[min(src[0] - 30, 0)], src, [max(src[-1] + 30, 255)]])
            ys = np.concatenate([[max(dst[0] - 22, 0)], dst, [min(dst[-1] + 10, 255)]])
            _C[ck] = np.clip(np.interp(np.arange(256), xs, ys) + .5, 0, 255).astype(np.uint8)
        g = cv2.LUT(g, _C[ck])
    lk = ("mapa", str(mapa))
    if lk not in _C:
        _C[lk] = _lut_mapa(mapa)
    return cv2.LUT(cv2.merge([g, g, g]), _C[lk]), g


def _rizos(m, cx, cy, rx, ry, seed, n=52, r=(0.06, 0.21), base=True):
    """Borde rizado: círculos de radio desigual sobre el contorno de una elipse + rizos sueltos (arcos finos)."""
    rng = np.random.default_rng(1000 + int(seed))
    if base:
        cv2.ellipse(m, (int(cx), int(cy)), (int(rx), int(ry)), 0, 0, 360, 255, -1, cv2.LINE_AA)
    for j in range(n):
        a = 2 * math.pi * j / n + rng.uniform(-.07, .07)
        rr = rx * rng.uniform(*r)
        d = rng.uniform(.0, .45)
        if math.sin(a) > .55:                                      # abajo va el cuello: sin rizos
            continue
        cv2.circle(m, (int(cx + (rx - rr * d) * math.cos(a)), int(cy + (ry - rr * d) * math.sin(a))), int(rr), 255, -1, cv2.LINE_AA)


def _rizos_sueltos(m, cx, cy, rx, ry, seed, n=14):
    rng = np.random.default_rng(3000 + int(seed))
    for j in range(n):
        a = -math.pi * rng.uniform(.04, .96)
        rr = rx * rng.uniform(.05, .11)
        c = (int(cx + (rx + rr * .35) * math.cos(a)), int(cy + (ry + rr * .35) * math.sin(a)))
        cv2.ellipse(m, c, (int(rr), int(rr * rng.uniform(.55, 1.0))), rng.uniform(0, 360), 0, rng.uniform(200, 330), 255, max(int(rx * .008), 2), cv2.LINE_AA)


def _redondea(m, sigma):
    """Redondea esquinas de una máscara dura: desenfoque + umbral firme (borde de ~1.5 px)."""
    return cv2.convertScaleAbs(cv2.subtract(cv2.GaussianBlur(m, (0, 0), sigma), 106), alpha=6)


def _kfr(kfs, i):
    """Cuadros clave [[cuadro, valor], …] con interpolación suave."""
    if isinstance(kfs, (int, float)):
        return float(kfs)
    if i <= kfs[0][0]:
        return float(kfs[0][1])
    for (a, va), (b, vb) in zip(kfs, kfs[1:]):
        if i <= b:
            p = (i - a) / max(b - a, 1)
            return va + (vb - va) * p
    return float(kfs[-1][1])


def sa_figura_reel(W, H, fg, i):
    """Persona de espaldas generada por código (no copia a nadie): máscara 0–255.
    modo "busto": cabeza rizada + hombros, plano cerrado; `sube` = cuadros clave del descenso de la cabeza (fracción del alto).
    modo "abierto": cuerpo entero lejos con los brazos abriéndose; `brazos` = cuadros clave del ángulo bajo la horizontal (grados).
    Comunes: x (centro, fracción del ancho), y (desplazamiento, fracción del alto), escala, seed. Las medidas internas son px de un
    cuadro de 1920×1080 centrado: en vertical usa escala ≈ 0.56–0.6 y mueve las ventanas con la misma transformación (build_edl_reel.py)."""
    m = np.zeros((H, W), np.uint8)
    cx = fg.get("x", .502) * W
    e = fg.get("escala", 1.0)
    oy = fg.get("y", 0.0) * H
    if fg.get("modo", "busto") == "busto":
        u = H / 1080.0 * e                                          # las medidas van en px de un cuadro de 1080 de alto
        P = lambda pts: np.array([[cx + (x - .5) * 1920 * u, H / 2 + (y - .5) * 1080 * u + oy] for x, y in pts], np.int32)
        cv2.fillPoly(m, [P([(.10, 3.0), (.150, 1.05), (.174, .97), (.193, .857), (.216, .746), (.246, .652), (.300, .592), (.392, .556), (.50, .548), (.612, .540),
                            (.660, .580), (.705, .640), (.760, .690), (.795, .746), (.815, .857), (.840, .97), (.855, 1.05), (.90, 3.0)])], 255, cv2.LINE_AA)
        dy = _kfr(fg.get("sube", [[0, .178], [14, .105], [29, .054], [57, .0], [121, -.018]]), i)
        hx, hy = .508, .305 + dy
        cv2.fillPoly(m, [P([(hx - .100, hy + .04), (hx + .100, hy + .04), (hx + .088, hy + .21), (.592, .545), (.612, .60), (.392, .60), (.410, .548), (hx - .092, hy + .21)])], 255, cv2.LINE_AA)
        c = P([(hx, hy)])[0]
        _rizos(m, c[0], c[1], .136 * 1920 * u, .195 * 1080 * u, fg.get("seed", 7))
        m = _redondea(m, 5 * u)
        _rizos_sueltos(m, c[0], c[1], .142 * 1920 * u, .205 * 1080 * u, fg.get("seed", 7), 26)
        return cv2.GaussianBlur(m, (0, 0), 1.0)
    u = H / 1080.0 * e
    X = lambda x: cx + x * u
    Y = lambda y: H / 2 + (y - 540) * u + oy
    pol = lambda pts: cv2.fillPoly(m, [np.array([[X(x), Y(y)] for x, y in pts], np.int32)], 255, cv2.LINE_AA)
    cir = lambda x, y, r: cv2.circle(m, (int(X(x)), int(Y(y))), max(int(r * u), 1), 255, -1, cv2.LINE_AA)
    ang = math.radians(_kfr(fg.get("brazos", [[0, 52], [43, 29], [87, 16], [105, 8], [140, 0]]), i))
    pol([(-116, 3000), (-112, 1090), (-104, 972), (-140, 952), (-147, 840), (-160, 730), (-150, 690), (-100, 662), (-48, 642), (48, 642), (100, 662), (150, 690),
         (160, 730), (149, 840), (143, 952), (104, 972), (114, 1090), (118, 3000)])                              # saco + cadera
    pol([(-50, 665), (-45, 585), (45, 585), (50, 665)])                                             # cuello
    _rizos(m, X(3), Y(537), 62 * u, 64 * u, fg.get("seed", 11), n=22, r=(0.10, 0.22))
    dedos = []
    for sg in (-1, 1):                                                                              # brazo en dos tramos con codo suave
        sx, sy = sg * 142, 716
        a2 = ang - math.radians(7)                                                                  # el antebrazo sube un poco más
        ex, ey = sx + sg * 158 * math.cos(ang), sy + 158 * math.sin(ang)
        wx, wy = ex + sg * 150 * math.cos(a2), ey + 150 * math.sin(a2)
        for (x0, y0, r0), (x1, y1, r1), aa in (((sx, sy, 42), (ex, ey, 30), ang), ((ex, ey, 30), (wx, wy, 21), a2)):
            nx, ny = -math.sin(aa) * sg, math.cos(aa)
            pol([(x0 - nx * r0, y0 - ny * r0), (x1 - nx * r1, y1 - ny * r1), (x1 + nx * r1, y1 + ny * r1), (x0 + nx * r0, y0 + ny * r0)])
            cir(x0, y0, r0); cir(x1, y1, r1)
        hxm, hym = wx + sg * 30 * math.cos(a2), wy + 30 * math.sin(a2)
        cv2.ellipse(m, (int(X(hxm)), int(Y(hym))), (max(int(30 * u), 1), max(int(17 * u), 1)), math.degrees(a2) * sg, 0, 360, 255, -1, cv2.LINE_AA)
        dedos.append((hxm, hym, a2, sg))
    m = _redondea(m, 4 * u)
    for hxm, hym, a2, sg in dedos:                                                                  # pulgar y dedos abiertos (después de redondear)
        for da, ln in ((-.62, 36), (-.12, 46), (.14, 46), (.45, 38)):
            af = a2 + da
            cv2.line(m, (int(X(hxm)), int(Y(hym))), (int(X(hxm + sg * ln * math.cos(af))), int(Y(hym + ln * math.sin(af)))), 255, max(int(8 * u), 1), cv2.LINE_AA)
    _rizos_sueltos(m, X(3), Y(537), 62 * u, 64 * u, fg.get("seed", 11), 8)
    return cv2.GaussianBlur(m, (0, 0), .8)


def _cuerpo_natural(W, H, seed):
    """Color de la persona en el plano natural: casi negro azulado con algo de detalle (medido: mediana #02000b, p95 #0e0d23)."""
    k = ("cuerpo", W, H, seed)
    if k not in _C:
        rng = np.random.default_rng(2000 + int(seed))
        n = cv2.resize(rng.random((5, 7)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)   # relieve muy amplio (tela)
        yy = np.linspace(0, 1, H, dtype=np.float32)[:, None]
        n = np.clip((n - .5) * 85 * np.clip((yy - .3) * 2.2, 0, 1), 0, 34)                               # casi todo negro; manchas de luz en la espalda
        g = rng.integers(0, 5, (H, W)).astype(np.float32)                                                # grano fino
        n = (n + g * (n > 2)).astype(np.uint8)
        _C[k] = cv2.merge([cv2.add(n, 4), cv2.add(cv2.multiply(n, 1, scale=.36), 1), cv2.add(cv2.multiply(n, 1, scale=.40), 2)])
    return _C[k]


def _mix(a, b, m):
    """a donde m=255, b donde m=0 (m uint8 de 1 canal)."""
    m3 = cv2.merge([m, m, m])
    return cv2.add(cv2.multiply(a, m3, scale=1 / 255), cv2.multiply(b, 255 - m3, scale=1 / 255))


def _rojo_reel(Y, W, H, cfg, gain=1.0):
    """Acabado rojo medido: R = exp(a + k·Y)·viñeta; G = 0; al saturar vira a `tope`. Y: luminancia uint8 del plano natural."""
    a, k = cfg["curva"]
    kk = ("rlut", a, k, gain)
    if kk not in _C:
        _C[kk] = np.clip(np.exp(a + k * np.arange(256)) * gain * 64, 0, 65535).astype(np.uint16)
    raw = _C[kk][Y]                                                                                # ×64
    v = cfg.get("vineta", 0)
    if v:
        vk = ("vin", W, H, v)
        if vk not in _C:
            yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
            r2 = ((xx / W - .5) * W / H) ** 2 + (yy / H - .5) ** 2
            _C[vk] = np.clip(np.exp(-v * r2) * 256, 0, 65535).astype(np.uint16)
        raw = cv2.multiply(raw, _C[vk], scale=1 / 256, dtype=cv2.CV_16U)
    idx = np.minimum(raw >> 4, 1199)                                                               # R×4
    ck = ("rcol", cfg["rojo"], cfg.get("tope"))
    if ck not in _C:
        col = np.array(PE.hex2bgr(cfg["rojo"]), np.float32)
        top = np.array(PE.hex2bgr(cfg.get("tope") or cfg["rojo"]), np.float32)
        r = np.arange(1200, dtype=np.float32) / 4.0
        base = np.minimum(r, 255)[:, None] / 255.0 * col[None]
        t = np.clip((r - 243) / 22.0, 0, 1)[:, None]
        _C[ck] = np.clip(base + (top[None] - col[None] * np.minimum(r, 255)[:, None] / 255.0) * t * (col.max() / 255.0) + .5, 0, 255).astype(np.uint8)
    return _C[ck][idx]


def _negativo(col, cfg):
    """Negativo de luminancia que conserva el tono: L → 1−L (×luz), saturación ×sat, tono +grados."""
    hls = cv2.cvtColor(col, cv2.COLOR_BGR2HLS)
    h, l, sa = cv2.split(hls)
    lz = cfg.get("luz", .89)                                                                        # lo negro queda casi blanco (#eee7f6–#fafafa)
    l = cv2.LUT(l, np.clip(np.interp(np.arange(256), [0, 40, 128, 255], [247, 215 * lz + 14, 127 * lz, 0]) + .5, 0, 255).astype(np.uint8))
    sa = cv2.convertScaleAbs(sa, alpha=cfg.get("sat", 1.5))
    h = ((h.astype(np.int16) + int(round(cfg.get("tono", 6) / 2))) % 180).astype(np.uint8)
    return cv2.cvtColor(cv2.merge([h, l, sa]), cv2.COLOR_HLS2BGR)


def _silueta_reel(R, s, i, k):
    """Variante medida en DdmKrMEN_b-. Claves (además de src, in, speed, flip, banda, patron, matte):
    natural {mapa, niveles} | False · figura {modo, …} · recorte [x0,y0,x1,y1] de la fuente · suave · curva [a,k] · vineta · rojo · tope ·
    gain_ventana · claro {fondo, gain} · negativo {sat, tono, luz}.
    Pieza del patrón: [cuadros, "color"|"silueta"|"claro"|"negativo", ventana?]. Ventana = rect por esquinas {x0,y0,x1,y1} (fija) o cualquier
    máscara antigua. Con "dentro": el estado de la pieza queda fuera y `dentro` se ve en la ventana; sin "dentro" (uso antiguo): el estado
    se ve dentro y fuera queda el plano a color. gain: brillo del acabado dentro de la ventana. filo: {lado, px [de, a], color}."""
    cfg = dict(REEL)
    for kk in REEL:
        if kk in s:
            cfg[kk] = {**REEL[kk], **s[kk]} if isinstance(REEL[kk], dict) else s[kk]
    b = s.get("banda", [0.0, 1.0])
    W, y0 = R.W, int(round(b[0] * R.H))
    bh = int(round(b[1] * R.H)) - y0
    cam = s.get("camara", {"s": [1.0, 1.0]})
    fijo = cam.get("s", [1, 1]) in ([1.0, 1.0], [1, 1], 1, 1.0) and not any(cam.get(q) for q in ("x", "y", "rz")) and str(s.get("src", "")).lower().endswith((".jpg", ".jpeg", ".png"))
    pk = ("placa", k, s.get("src"), W, bh)
    if fijo and pk in _C:
        col, Y = _C[pk]
    else:
        if s.get("recorte") and s.get("src") not in (None, "black"):
            fr = R.source(s["src"]).frame(s.get("in", 0) + i / R.fps * s.get("speed", 1.0))
            x0r, y0r, x1r, y1r = s["recorte"]
            sh, sw = fr.shape[:2]
            fr = fr[int(y0r * sh):int(y1r * sh), int(x0r * sw):int(x1r * sw)]
            if s.get("flip"):
                fr = cv2.flip(fr, 1)
            if s.get("flip_v"):
                fr = cv2.flip(fr, 0)
            sc = max(W / fr.shape[1], bh / fr.shape[0])
            fr = cv2.resize(fr, (max(int(fr.shape[1] * sc + .5), W), max(int(fr.shape[0] * sc + .5), bh)), interpolation=cv2.INTER_CUBIC)
            oy, ox = (fr.shape[0] - bh) // 2, (fr.shape[1] - W) // 2
            col = np.ascontiguousarray(fr[oy:oy + bh, ox:ox + W])
        else:
            sp = {kk: v for kk, v in s.items() if kk in ("src", "in", "speed", "flip", "fit", "color")}
            sp["cam"] = cam
            col = R.plate(sp, i, s["dur"], 1.0, W, bh)
        if cfg.get("suave"):
            col = cv2.GaussianBlur(col, (0, 0), cfg["suave"] * bh / 1080.0)
        nat = s.get("natural", {"mapa": "cielo_gris"})
        Y = cv2.cvtColor(col, cv2.COLOR_BGR2GRAY)
        if nat:
            col, Y = _natural(Y, nat, (k, s.get("src")), sa_figura_reel(W, bh, s["figura"], s["dur"] - 1) if s.get("figura") else None)
        if fijo:
            _C[pk] = (col, Y)
    sol = s.get("sol")                                                                             # disco detrás de la persona: {x, y, r, luz, filo}
    if sol and sol.get("src"):                                                                     # filmado sobre negro (la luna): se suma al cielo con su halo
        xs_, ys_, rs_ = [PE.kf(sol[q], min(i / max(s["dur"] - 1, 1), 1)) if isinstance(sol[q], list) else sol[q] for q in ("x", "y", "r")]
        lf_ = _cuadros_de(R, sol["src"], int((sol.get("in", 0) + i / R.fps * sol.get("speed", 1.0)) * (24 if R.source(sol["src"]).is_img else R.source(sol["src"]).sfps)))
        cx_, cy_, cr_ = sol.get("disco", [.5, .5, .18])                                            # dónde está el disco en su toma: x, y (fracción) y radio (del alto)
        e_ = rs_ * min(W, bh) / (cr_ * lf_.shape[0])
        M_ = np.float32([[e_, 0, xs_ * W - cx_ * lf_.shape[1] * e_], [0, e_, ys_ * bh - cy_ * lf_.shape[0] * e_]])
        lu = cv2.cvtColor(cv2.warpAffine(lf_, M_, (W, bh), flags=cv2.INTER_AREA if e_ < 1 else cv2.INTER_CUBIC), cv2.COLOR_BGR2GRAY)
        lu = cv2.convertScaleAbs(lu, alpha=sol.get("luz", 1.0))
        tl = cv2.multiply(cv2.merge([lu, lu, lu]), np.full_like(col, PE.hex2bgr(sol.get("color", "#fbf4e6"))), scale=1 / 255)
        col = cv2.bitwise_not(cv2.multiply(cv2.bitwise_not(col), cv2.bitwise_not(tl), scale=1 / 255))
        Y = cv2.bitwise_not(cv2.multiply(cv2.bitwise_not(Y), cv2.bitwise_not(lu), scale=1 / 255))
    elif sol:
        xs_, ys_, rs_ = [PE.kf(sol[q], min(i / max(s["dur"] - 1, 1), 1)) if isinstance(sol[q], list) else sol[q] for q in ("x", "y", "r")]
        ds = np.zeros((bh, W), np.uint8)
        cv2.circle(ds, (int(xs_ * W * 8), int(ys_ * bh * 8)), int(rs_ * min(W, bh) * 8), 255, -1, cv2.LINE_AA, 3)
        ds = cv2.GaussianBlur(ds, (0, 0), sol.get("filo", 1.2) * bh / 1080.0)
        tex = cv2.addWeighted(Y, sol.get("nubes", .22), np.full_like(Y, 255), 1 - sol.get("nubes", .22), 0)     # las nubes lo cruzan apenas
        Yd = cv2.add(cv2.multiply(tex, ds, scale=1 / 255), cv2.multiply(Y, 255 - ds, scale=1 / 255))
        ccol = np.full_like(col, PE.hex2bgr(sol.get("color", "#f3efe6")))
        col = _mix(cv2.addWeighted(ccol, 1 - sol.get("nubes", .22), col, sol.get("nubes", .22), 0), col, ds)
        Y = Yd
    # persona: filmada sobre negro, figura por código, máscara en archivo o MediaPipe en vivo
    fg = s.get("figura")
    pleno = None
    if s.get("figuras"):
        pleno, m = _figuras(R, s, i, W, bh)
        pc = {"gain": .34, "tinte": "#7f93b4", "mezcla": .45, "sube": 3, **s.get("persona", {})} if s.get("persona") is not False else {"gain": 1.0, "mezcla": 0, "sube": 0, "tinte": "#ffffff"}
        pg = cv2.cvtColor(cv2.cvtColor(pleno, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR)
        pt = cv2.addWeighted(pleno, 1 - pc["mezcla"], cv2.multiply(pg, np.full_like(pg, PE.hex2bgr(pc["tinte"])), scale=1.7 / 255), pc["mezcla"], 0)
        col = _mix(cv2.convertScaleAbs(pt, alpha=pc["gain"], beta=pc["sube"]), col, m)              # natural: a contraluz, con el color del cielo
    elif fg:
        m = sa_figura_reel(W, bh, fg, i)
        col = _mix(_cuerpo_natural(W, bh, fg.get("seed", 7)), col, m)
    elif s.get("matte"):
        ms = {kk: v for kk, v in s.items() if kk in ("in", "speed", "flip", "fit")}
        ms["src"] = s["matte"]; ms["cam"] = cam
        m = cv2.cvtColor(R.plate(ms, i, s["dur"], 1.0, W, bh), cv2.COLOR_BGR2GRAY)
        m = cv2.GaussianBlur(cv2.convertScaleAbs(m, alpha=1.6, beta=-70), (0, 0), 1.5)
    elif s.get("persona", True):
        key = ("mt", s.get("src"), k, i)
        if key not in _C:
            sm = cv2.resize(col, (W // 3, bh // 3), interpolation=cv2.INTER_AREA)
            _C[key] = cv2.resize(sa_matte(sm), (W, bh), interpolation=cv2.INTER_LINEAR)
        m = cv2.GaussianBlur(cv2.convertScaleAbs(_C[key], alpha=1.6, beta=-70), (0, 0), 1.5)
    else:
        m = np.zeros((bh, W), np.uint8)
    inv = 255 - m

    def acabado(nombre, gain=1.0):
        if nombre == "color":
            return col if gain == 1.0 else cv2.convertScaleAbs(col, alpha=gain)
        if nombre == "claro":                                                                      # persona recortada sobre blanco
            c = cfg["claro"]
            bs = col if pleno is None else pleno
            pg = cv2.cvtColor(cv2.cvtColor(bs, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR)
            pp = cv2.addWeighted(bs, 1 - c.get("desat", .6), pg, c.get("desat", .6), 0)
            return _mix(cv2.convertScaleAbs(pp, alpha=c.get("gain", 3.2) if pleno is None else c.get("gain_pleno", 1.25), beta=c.get("sube", 4)),
                        np.full_like(col, PE.hex2bgr(c.get("fondo", "#fcfcfc"))), m)
        if nombre == "negativo":
            return _negativo(col, cfg["negativo"])
        rj = _rojo_reel(Y, W, bh, cfg, gain)                                                       # "silueta"
        ng = s.get("negro", 1.0)
        return cv2.multiply(rj, cv2.merge([inv, inv, inv]), scale=1 / 255) if ng >= 1 else _mix(cv2.convertScaleAbs(col, alpha=1 - ng), rj, m)

    est, mk, p, acc = "color", None, 0.0, 0
    pat = s.get("patron", [[s["dur"], "silueta"]])
    for seg in pat:
        if i < acc + seg[0] or seg is pat[-1]:
            est = seg[1]; mk = seg[2] if len(seg) > 2 else None
            p = min(max((i - acc) / max(seg[0] - 1, 1), 0), 1)
            break
        acc += seg[0]
    if not mk:
        out = acabado(est)
    else:
        mm = _mascara(W, bh, mk, p)
        if "dentro" in mk:
            den, fue = acabado(mk["dentro"], mk.get("gain", 1.0)), acabado(est)
        else:
            den, fue = acabado(est, mk.get("gain", cfg["gain_ventana"] if est == "silueta" else 1.0)), col
        out = fue.copy()
        sel = mm > 0
        out[sel] = den[sel]
        fl = mk.get("filo")
        if fl and "y0" in mk:                                                                      # filo: línea de 2–8 px en un lado de la ventana
            px = fl.get("px", [4, 8])
            g = int(round((px[0] + (px[1] - px[0]) * p) * bh / 1080.0))
            xa, xb = int(round(mk.get("x0", 0) * W)), int(round(mk.get("x1", 1) * W))
            ya, yb = int(round(mk.get("y0", 0) * bh)), int(round(mk.get("y1", 1) * bh))
            cfl = PE.hex2bgr(fl.get("color", "#000000"))
            if fl.get("lado", "arriba") == "arriba":
                out[ya:ya + g, xa:xb] = cfl
            else:
                out[yb - g:yb, xa:xb] = cfl
    su = s.get("suelo")                                                                            # loma negra donde pisan, igual en todos los acabados: {y, curva}
    if su:
        out = out.copy()
        xx = np.linspace(-1, 1, 120); yy = (su["y"] + su.get("curva", .03) * xx ** 2) * bh
        cv2.fillPoly(out, [np.int32(np.concatenate([np.stack([(xx + 1) / 2 * W, yy], 1), [[W, bh], [0, bh]]]))], (0, 0, 0), cv2.LINE_AA)
    if bh == R.H:
        return out
    f = np.zeros((R.H, R.W, 3), np.uint8)
    f[y0:y0 + bh] = out
    return f


def sa_silueta_reel(R, s, i, k):
    """Atajo: sa_silueta_roja con "perfil": "reel" (valores medidos en DdmKrMEN_b- como predeterminados)."""
    return _silueta_reel(R, s, i, k)



# ───────────────────────── gráficos ─────────────────────────
def sa_texto(frame, g, lf, W, H, seed, R):
    """Palabra del gancho o CTA. Claves: text, size (fracción del alto), weight, color, x, y, caja (color de placa) , pop (cuadros)."""
    px = int(g.get("size", .06) * H)     # fracción del alto: en 16:9 usa ~1.6× el size de vertical (0.075 → 0.12)
    rgba = PE.fit_w(PE.text_rgba(g["text"], px, g.get("weight", "Black"), g.get("color", "#ffffff"), g.get("tracking", -0.02)), .9 * W)
    sc = 1.0
    if g.get("pop") and lf < g["pop"]:
        sc = 1.25 - .25 * PE.EASE["out"](lf / g["pop"])
    cx, cy = int(g.get("x", .5) * W), int(g.get("y", .5) * H)
    if g.get("caja"):
        h_, w_ = rgba.shape[:2]
        pad = int(px * .35)
        cv2.rectangle(frame, (cx - w_ // 2 - pad, cy - h_ // 2 - pad // 2), (cx + w_ // 2 + pad, cy + h_ // 2 + pad // 2), PE.hex2bgr(g["caja"]), -1)
    PE.blit(frame, rgba, cx, cy, 1.0, sc)


def sa_reloj(frame, g, lf, W, H, seed, R):
    """Reloj de 7 segmentos en el lugar del subtítulo. cuenta [de, a] en centésimas durante "corre" cuadros; después se queda.
    size (fracción del alto), x, y, color."""
    a, b = g.get("cuenta", [0, 50])
    txt = _hora(a + (b - a) * min(lf / max(g.get("corre", g.get("dur", 25)) - 1, 1), 1))
    h = g.get("size", .045) * H
    dw = h * .50
    lar = int(dw * 1.46 * sum(c != ":" for c in txt) + dw * .52 * txt.count(":"))
    m = np.zeros((int(h * 1.5), lar + int(h)), np.uint8)
    _cifras(m, txt, h * .3, h * .25, dw, h)
    col = PE.hex2bgr(g.get("color", "#ffffff"))
    PE.blit(frame, cv2.merge([np.full_like(m, c) for c in col] + [m]), g.get("x", .5) * W, g.get("y", .5) * H, 1.0)


SHOTS = {"sa_plano": sa_plano, "sa_blanco": sa_blanco, "sa_figura": sa_figura, "sa_contador": sa_contador, "sa_letreros": sa_letreros,
         "sa_espiral": sa_espiral, "sa_ojo": sa_ojo, "sa_esfera": sa_esfera, "sa_silueta_roja": sa_silueta_roja, "sa_silueta_reel": sa_silueta_reel, "sa_figuras": sa_figuras}
GFX = {"sa_texto": sa_texto, "sa_reloj": sa_reloj}
TRANS = {}
POST = {}
