"""mg_ — edit motivacional con palabra gótica (referencia: reel DfuhFHFRuPM).

Planos oscuros de 0.3–1.5 s, frase completa en sans negrita blanca abajo del centro (y 0.747) y, cada cierto
tiempo, una palabra clave GIGANTE en letra gótica blanca con punto final que entra y sale por corte.
Entre bloques: fugas de luz de película que llegan a blanco, barras de falla digital, estática de TV,
monocromo de umbral con grano, páginas de libro a 10 fps con una frase resaltada en amarillo.

GFX   mg_gotica    palabra o frase en gótica (UnifrakturCook, OFL), centrada, estática
      mg_sub       frase completa en sans negrita, 1–5 renglones, con sombra suave
SHOTS mg_fuga      fuga de luz / quemado de película cuadro por cuadro (presets o paradas propias) + líder
      mg_crt       macro de pantalla CRT azul con letra enorme (falla de 5 cuadros antes de la palabra)
      mg_libro     páginas de libro generadas, 1 cada 3 cuadros, con la frase resaltada siempre en el mismo sitio
POST  mg_marco     destello turquesa con marco de fotograma (apertura)
      mg_barras    barras verticales de colores (falla digital) en el tercio inferior + quemado a blanco
      mg_estatica  cuadro de nieve de TV a color
      mg_umbral    monocromo de umbral con grano (fotocopia); "neg" para negativo, "suave" para manchas
      mg_parpadeo  parpadeo de exposición por tramos
"""
import os, math, random
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
PE = globals().get("PE")   # lo inyecta el cargador

_HERE = os.path.dirname(os.path.abspath(__file__))
_FONTS = os.path.join(_HERE, "..", "fonts")
GOTICAS = {
    "cook": os.path.join(_FONTS, "mg", "unifrakturcook_UnifrakturCook-Bold.ttf"),          # la más cercana (gruesa)
    "maguntia": os.path.join(_FONTS, "mg", "unifrakturmaguntia_UnifrakturMaguntia-Book.ttf"),
    "pirata": os.path.join(_FONTS, "mg", "pirataone_PirataOne-Regular.ttf"),
}
_cache = {}


def _v(W, H):
    return PE is None or PE.fmt(W, H) == "v"


def _u(W, H):
    """Unidad de los tamaños «fracción del alto»: el alto en vertical (nativo); en 16:9 y 1:1 el lado corto x 16/9,
    para que el texto mida los mismos px que en un cuadro vertical de ese ancho."""
    return H if _v(W, H) else min(W, H) * 16 / 9.0


def _hex(h):
    h = h.lstrip("#")
    return (int(h[4:6], 16), int(h[2:4], 16), int(h[0:2], 16))


def _font(name, px):
    """name: clave de GOTICAS, 'Inter-Bold', peso de Montserrat ('SemiBold') o ruta a .ttf."""
    key = ("f", name, px)
    if key not in _cache:
        if name in GOTICAS:
            _cache[key] = ImageFont.truetype(GOTICAS[name], px)
        elif str(name).startswith("Inter"):
            f = ImageFont.truetype(os.path.join(_FONTS, "Inter-var.ttf"), px)
            wt = {"Regular": 400, "Medium": 500, "SemiBold": 600, "Bold": 700, "ExtraBold": 800}.get(name.split("-")[-1], 700)
            f.set_variation_by_axes([32 if px >= 32 else 14, wt])
            _cache[key] = f
        elif str(name).lower().endswith((".ttf", ".otf")):
            _cache[key] = ImageFont.truetype(name, px)
        else:
            _cache[key] = ImageFont.truetype(os.path.join(_FONTS, f"Montserrat-{name}.ttf"), px)
    return _cache[key]


def _line_w(f, text, tr):
    return sum(f.getlength(ch) + tr for ch in text) - tr if text else 0


def _block(lines, px, fname, color, tracking=0.0, leading=1.2, shadow=0.0, shadow_a=0.6):
    """Bloque de renglones centrados -> BGRA uint8 recortado a la tinta (más margen de sombra)."""
    key = ("b", tuple(lines), px, fname, color, tracking, leading, shadow, shadow_a)
    if key in _cache:
        return _cache[key]
    f = _font(fname, px)
    tr = tracking * px
    ws = [_line_w(f, l, tr) for l in lines]
    asc, desc = f.getmetrics()
    pitch = int(round(px * leading))
    pad = int(shadow * px * 3) + int(px * .25) + 4
    Wb = int(max(ws)) + 2 * pad
    Hb = pitch * (len(lines) - 1) + asc + desc + 2 * pad
    im = Image.new("L", (Wb, Hb), 0)
    d = ImageDraw.Draw(im)
    for j, l in enumerate(lines):
        x = (Wb - ws[j]) / 2
        for ch in l:
            d.text((x, pad + j * pitch), ch, font=f, fill=255)
            x += f.getlength(ch) + tr
    a = np.asarray(im)
    ys, xs = np.where(a > 8)
    m = int(shadow * px * 3) + 2
    y0, y1 = max(ys.min() - m, 0), min(ys.max() + m + 1, Hb)
    x0, x1 = max(xs.min() - m, 0), min(xs.max() + m + 1, Wb)
    a = a[y0:y1, x0:x1]
    out = np.zeros(a.shape + (4,), np.uint8)
    col = _hex(color)
    if shadow > 0:
        sh = cv2.GaussianBlur(a, (0, 0), shadow * px)
        sh = cv2.convertScaleAbs(sh, alpha=shadow_a * 1.6)
        al = cv2.max(a, sh)
        ratio = cv2.divide(a, al, scale=255)                 # tinta/alfa: la sombra queda negra, la tinta de color
        for c in range(3):
            out[..., c] = cv2.convertScaleAbs(ratio, alpha=col[c] / 255)
        out[..., 3] = al
    else:
        out[..., 0], out[..., 1], out[..., 2] = col
        out[..., 3] = a
    _cache[key] = out
    return out


def _ink_w(lines, px, fname, tracking):
    f = _font(fname, px)
    w = 0
    for l in lines:
        bb = f.getbbox(l)
        w = max(w, (bb[2] - bb[0]) + tracking * px * max(len(l) - 1, 0))
    return w


def _lines(t):
    return [l for l in t.split("\n")] if isinstance(t, str) else list(t)


# ----------------------------------------------------------------------------- GFX
def mg_gotica(frame, g, lf, W, H, seed, R):
    """Palabra/frase gótica centrada. "w": ancho de la tinta del renglón más largo (fracción del ancho) o "size"
    (px de fuente como fracción del alto). Entra y sale por corte: sin fundido ni escala (medido)."""
    lines = _lines(g["text"])
    fname = g.get("font", "cook")
    tr = g.get("tracking", 0.0)
    if g.get("size"):
        px = int(g["size"] * _u(W, H))
    else:
        key = ("gw", tuple(lines), fname, tr, g.get("w", .79), W)
        if key not in _cache:
            w200 = _ink_w(lines, 200, fname, tr)
            _cache[key] = max(int(200 * g.get("w", .79) * W / max(w200, 1)), 8)
        px = _cache[key]
    blk = _block(lines, px, fname, g.get("color", "#ffffff"), tr, g.get("leading", 1.32), g.get("shadow", 0.0), g.get("shadow_a", .5))
    if not _v(W, H) or g.get("maxh"):                     # apaisado: varios renglones a lo ancho no caben de alto
        blk = PE.fit_w(blk, .94 * W, g.get("maxh", .8) * H)
    PE.blit(frame, blk, g.get("x", .5) * W, g.get("y", .5) * H, g.get("opacity", 1.0))


def _wrap(text, f, tr, maxw):
    out, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if cur and _line_w(f, t, tr) > maxw:
            out.append(cur); cur = w
        else:
            cur = t
    if cur:
        out.append(cur)
    return out


def mg_sub(frame, g, lf, W, H, seed, R):
    """Subtítulo de frase completa (no palabra por palabra): se parte solo a "maxw" (0.64 del ancho) o con \\n,
    bloque centrado en y 0.747, interlínea 1.11, sombra suave. Cruza los cortes si va en el gfx global."""
    px = int(g.get("size", .0305) * _u(W, H))
    fname = g.get("weight", "Inter-Bold")
    tr = g.get("tracking", 0.0)
    key = ("sw", g["text"], px, fname, tr, g.get("maxw", .64), W)
    if key not in _cache:
        f = _font(fname, px)
        _cache[key] = _lines(g["text"]) if "\n" in g["text"] else _wrap(g["text"], f, tr * px, g.get("maxw", .64) * W)
    blk = _block(_cache[key], px, fname, g.get("color", "#ffffff"), tr, g.get("leading", 1.11), g.get("shadow", .16), g.get("shadow_a", .55))
    PE.blit(frame, blk, g.get("x", .5) * W, g.get("y", .747 if _v(W, H) else .8) * H, g.get("opacity", 1.0))


# ----------------------------------------------------------------------------- fugas de luz
BLANCO = "#f5f8f0"       # el "blanco" del quemado no es 255 puro: bgr 240,248,245
FUGAS = {
    # paradas verticales [posición 0–1, color]; medidas de los cuadros 258–263, 317, 386–393, 840–852, 1894–1921
    "azul_naranja":  [[0, "#0c2f55"], [.24, "#17456e"], [.30, "#d9a15a"], [.38, "#1d7fa8"], [1, "#0e5f86"]],
    "negro_naranja": [[0, "#1a6f9a"], [.22, "#0e4a6c"], [.42, "#050608"], [.62, "#b5500f"], [.8, "#3a2a2c"], [1, "#0b5e83"]],
    "azul":          [[0, "#0d5a80"], [.4, "#1a86a8"], [1, "#0f6a90"]],
    "quemado":       [[0, BLANCO], [.55, "#f6ead8"], [.8, "#c5532a"], [1, "#0e4d86"]],
    "rojo":          [[0, BLANCO], [.38, "#f3e6dc"], [.6, "#b83a1e"], [.85, "#3a0a06"], [1, "#050203"]],
    "negro":         [[0, "#07060a"], [.3, "#0c0a10"], [1, "#030304"]],
    "magenta_alto":  [[0, "#3a0420"], [.26, "#c4127a"], [.40, "#08020a"], [1, "#060208"]],
    "magenta":       [[0, "#d0127c"], [.66, "#d8187e"], [.73, BLANCO], [1, BLANCO]],
    "magenta_bajo":  [[0, BLANCO], [.44, BLANCO], [.47, "#f0a060"], [.5, "#c81474"], [1, "#b81070"]],
    "magenta_fin":   [[0, "#c0106c"], [.18, "#b00e64"], [.36, "#07030a"], [1, "#0a040c"]],
    "magenta_pie":   [[0, "#08020a"], [.68, "#0a0310"], [.88, "#c4127a"], [1, "#d0147e"]],
    "negro_magenta": [[0, "#1a0612"], [.3, "#08030a"], [1, "#120410"]],
    "naranja":       [[0, "#c8340c"], [.3, "#e0700f"], [.46, "#f2c22c"], [.5, BLANCO], [1, BLANCO]],
    "ambar_azul":    [[0, "#06223c"], [.55, "#061a30"], [.75, "#b4400c"], [1, "#e0600c"]],
    "blanco":        [[0, BLANCO], [1, BLANCO]],
}
_noise = {}


def _grain(W, H, j, div=2):
    key = (W, H, div)
    if key not in _noise:
        rng = np.random.default_rng(11)
        _noise[key] = [cv2.resize(rng.normal(128, 46, (H // div, W // div)).clip(0, 255).astype(np.uint8), (W, H),
                                  interpolation=cv2.INTER_LINEAR) for _ in range(6)]
    return _noise[key][j % 6]


def fuga_frame(W, H, spec, seed=0, grain=.28):
    """Un cuadro de fuga de luz: degradado vertical con borde ondulado, manchas suaves y grano grueso."""
    stops = FUGAS[spec] if isinstance(spec, str) else spec
    if spec == "blanco":
        return np.full((H, W, 3), _hex(BLANCO), np.uint8)
    key = ("fuga", W, H, str(stops), seed)
    if key in _cache:
        base = _cache[key]
    else:
        h, w = H // 8, W // 8
        rng = np.random.default_rng(seed + 5)
        ys = np.linspace(0, 1, h, dtype=np.float32)
        pos = [s[0] for s in stops]
        cols = np.array([_hex(s[1]) for s in stops], np.float32)
        # borde ondulado: cada columna lee el degradado un poco desplazado
        wob = cv2.GaussianBlur(rng.normal(0, 1, (1, w)).astype(np.float32), (0, 0), w / 5)
        wob = wob / (np.abs(wob).max() + 1e-6) * .02
        yy = np.clip(ys[:, None] + wob, 0, 1)
        img = np.zeros((h, w, 3), np.float32)
        for c in range(3):
            img[..., c] = np.interp(yy, pos, cols[:, c])
        blot = cv2.GaussianBlur(rng.normal(0, 1, (h, w)).astype(np.float32), (0, 0), w / 4)
        img *= (1 + .10 * blot / (np.abs(blot).max() + 1e-6))[..., None]
        base = cv2.resize(np.clip(img, 0, 255).astype(np.uint8), (W, H), interpolation=cv2.INTER_CUBIC)
        base = cv2.GaussianBlur(base, (0, 0), H / 300)
        _cache[key] = base
    if grain <= 0:
        return base.copy()
    n = _grain(W, H, seed)
    return cv2.addWeighted(base, 1, cv2.merge([n, n, n]), grain, -128 * grain)


def _lider(f, L, W, H):
    """Rectángulo redondeado del líder de película: relleno (sobre blanco) o solo contorno (sobre negro)."""
    x, y, w, h = L.get("x", .22), L.get("y", .485), L.get("w", .36), L.get("h", .25)
    x0, y0, x1, y1 = int((x - w / 2) * W), int((y - h / 2) * H), int((x + w / 2) * W), int((y + h / 2) * H)
    if not _v(W, H):                                      # conserva la proporción del rectángulo (0.81 de ancho por alto)
        wp = (y1 - y0) * (w * 1080) / (h * 1920.0)
        x0, x1 = int(x * W - wp / 2), int(x * W + wp / 2)
    C = min(W, H)                                         # lado corto: radio, grosor y resplandor
    r = int(L.get("r", .045) * C)
    m = np.zeros((H, W), np.uint8)
    cv2.rectangle(m, (x0 + r, y0), (x1 - r, y1), 255, -1); cv2.rectangle(m, (x0, y0 + r), (x1, y1 - r), 255, -1)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r), (x0 + r, y1 - r), (x1 - r, y1 - r)):
        cv2.circle(m, (cx, cy), r, 255, -1, cv2.LINE_AA)
    col = _hex(L.get("color", "#c8203a"))
    if L.get("fill", True):
        glow = cv2.GaussianBlur(m, (0, 0), C * .012)
        a = cv2.merge([glow] * 3)
        f[:] = cv2.add(cv2.multiply(f, 255 - a, scale=1 / 255), cv2.multiply(np.full_like(f, col), a, scale=1 / 255))
    else:
        t = max(int(C * .004), 2)
        edge = cv2.subtract(m, cv2.erode(m, np.ones((2 * t + 1, 2 * t + 1), np.uint8)))
        glow = cv2.max(edge, cv2.convertScaleAbs(cv2.GaussianBlur(edge, (0, 0), t * 2), alpha=1.6))
        a = cv2.merge([glow] * 3)
        f[:] = cv2.add(f, cv2.multiply(np.full_like(f, col), a, scale=1 / 255))


def mg_fuga(R, s, i, k):
    """Escena: "cuadros": lista con un preset de FUGAS (o lista de paradas) por cuadro; el último se sostiene.
    "lider": {x,y,w,h,color,fill,desde,hasta} dibuja el rectángulo redondeado del líder."""
    cu = s.get("cuadros", ["blanco"])
    spec = cu[min(i, len(cu) - 1)]
    f = fuga_frame(R.W, R.H, spec, seed=k * 31 + min(i, len(cu) - 1), grain=0 if spec == "blanco" else s.get("grano", .28))
    L = s.get("lider")
    if L and L.get("desde", 0) <= i < L.get("hasta", 10 ** 6):
        _lider(f, L, R.W, R.H)
    return f


# ----------------------------------------------------------------------------- CRT
def mg_crt(R, s, i, k):
    """Macro de pantalla de tubo: azul con letra sans enorme, tríadas RGB, puntos y banda de barrido.
    El primer cuadro va quemado (banda blanca); 5 cuadros en total antes de la palabra gótica."""
    W, H = R.W, R.H
    key = ("crt", W, H, s.get("text", "IA"), k)
    if key not in _cache:
        base = np.zeros((H, W, 3), np.uint8)
        base[:] = _hex(s.get("fondo", "#0b2f9e"))
        grad = np.linspace(0.55, 1.15, H, dtype=np.float32)[:, None]
        base = np.clip(base * grad[..., None], 0, 255).astype(np.uint8)
        blk = _block([s.get("text", "IA")], int(_u(W, H) * s.get("size", .30)), "Black", s.get("color", "#7fc0ee"))
        if not _v(W, H):
            blk = PE.fit_w(blk, .9 * W, .56 * H)
        PE.blit(base, blk, W * .5, H * s.get("y", .30))
        base = cv2.GaussianBlur(base, (0, 0), 3)
        rng = np.random.default_rng(k)
        pts = rng.integers(0, [W, H], (260, 2))
        for (x, y) in pts:
            cv2.circle(base, (int(x), int(y)), int(rng.integers(2, 5)), (235, 190, 120), -1, cv2.LINE_AA)
        tri = np.full((H, W, 3), 150, np.uint8)            # tríadas: columnas R/G/B de 3 px y línea oscura cada 6 px
        tri[:, 0::9, 2] = 255; tri[:, 1::9, 2] = 255; tri[:, 2::9, 2] = 255
        tri[:, 3::9, 1] = 255; tri[:, 4::9, 1] = 255; tri[:, 5::9, 1] = 255
        tri[:, 6::9, 0] = 255; tri[:, 7::9, 0] = 255; tri[:, 8::9, 0] = 255
        tri[5::6] = (tri[5::6] * .45).astype(np.uint8)
        _cache[key] = (base, tri)
    base, tri = _cache[key]
    f = cv2.multiply(base, tri, scale=1 / 200)
    dy = int((i * .037 % 1) * H * .2)
    f = np.roll(f, -dy * 3, 0)
    if i == 0:                                             # cuadro quemado: mitad inferior casi blanca con ruido azul
        n = _grain(W, H, k, 2)
        hot = cv2.merge([np.full_like(n, 255), cv2.convertScaleAbs(n, alpha=1.5), cv2.convertScaleAbs(n, alpha=1.3)])
        y0 = int(H * .34)
        f[y0:] = cv2.addWeighted(f[y0:], .25, hot[y0:], .9, 0)
        f[:y0] = cv2.convertScaleAbs(f[:y0], alpha=.35)
    else:
        yb = int(H * (.33 + .02 * i))
        f[yb:yb + 6] = cv2.convertScaleAbs(f[yb:yb + 6], alpha=.3)
    return f


# ----------------------------------------------------------------------------- libro
_CORPUS = (
    "Nadie nace sabiendo. Se aprende con las manos, un intento después de otro. El que pregunta avanza; el que "
    "espera a entenderlo todo se queda en la orilla. Cada herramienta nueva asusta la primera semana y se vuelve "
    "costumbre la tercera. La práctica corta de todos los días vale más que el maratón de un domingo. Un error "
    "bien leído enseña más que diez aciertos de suerte. Escribe lo que quieres con tus propias palabras y revisa "
    "lo que te devuelven. No hace falta permiso para empezar: hace falta una pregunta y diez minutos. El oficio "
    "se nota en los detalles que nadie pidió. Quien enseña lo que aprendió lo aprende dos veces. La máquina "
    "responde; la decisión sigue siendo tuya. Duda de la respuesta fácil y comprueba la difícil. Mide antes de "
    "opinar. Lo que hoy parece magia mañana será una tecla. Guarda tus mejores instrucciones como quien guarda "
    "una receta. Un buen ejemplo ahorra un párrafo de explicación. Pide una versión, luego otra, luego la tuya. "
    "El miedo a quedar atrás se cura haciendo la primera tarea pequeña. Aprender es cambiar de opinión con "
    "método. Nada sustituye a entender tu propio trabajo. Empieza por lo que más repites cada semana. "
).split(". ")
_TITULOS = ["El primer intento", "Preguntar bien", "La costumbre", "Medir y decidir", "Manos a la obra", "Lo que se repite"]


def _pagina(W, H, frase, hx, hy, seed, color_res="#e8f23c"):
    rng = random.Random(seed)
    sc = rng.uniform(1.0, 1.28)                    # cada página a distinta escala: el resaltado es el ancla
    px = int(_u(W, H) * .025 * sc)
    f = _font(os.path.join(_FONTS, "PTSerif-Regular.ttf"), px)
    fb = _font(os.path.join(_FONTS, "PTSerif-Bold.ttf"), px)
    fn = _font(os.path.join(_FONTS, "PTSerif-Bold.ttf"), int(px * 2.6))
    pitch = int(px * 1.22)
    colw = int(W * rng.uniform(.80, .92) * sc)
    CW, CH = int(W * 3.6), int(H * 1.7)
    paper = rng.choice(["#d2d0cb", "#cbc9c6", "#d6d3cf", "#c6c4c2"])
    im = Image.new("RGB", (CW, CH), paper)
    d = ImageDraw.Draw(im)
    sents = _CORPUS[:]
    rng.shuffle(sents)
    words = (". ".join(sents) + ". ").split()
    # renglón y posición del resaltado dentro de la columna central
    hl_line = rng.randint(10, 16)
    col_x = [CW // 2 - colw - int(px * 1.6), CW // 2, CW // 2 + colw + int(px * 1.6)]
    hl_xy = None
    wi = 0
    for ci, x0 in enumerate(col_x):
        y = int(CH * .04) + rng.randint(0, pitch)
        ln = 0
        head_at = rng.randint(5, 10)
        while y < CH - pitch * 2:
            if ln == head_at:                                   # subtítulo en negrita + numeral grande de capítulo
                y += pitch // 2
                d.text((x0, y), rng.choice(_TITULOS), font=fb, fill=(22, 20, 20))
                y += int(pitch * 1.15)
                d.text((x0, y - px * .2), str(rng.randint(2, 48)), font=fn, fill=(22, 20, 20))
                ind = int(fn.getlength("48") + px * .4)
                for _ in range(2):
                    line, x = "", x0 + ind
                    while wi < len(words) * 50 and f.getlength(line + words[wi % len(words)] + " ") < colw - ind:
                        line += words[wi % len(words)] + " "; wi += 1
                    d.text((x, y), line, font=f, fill=(30, 28, 28)); y += pitch
                ln += 3
                continue
            if ci == 1 and ln >= hl_line and hl_xy is None:
                pre = ""
                for _ in range(rng.randint(0, 2)):
                    pre += words[wi % len(words)] + " "; wi += 1
                xh = x0 + f.getlength(pre)
                wh = f.getlength(frase)
                d.rounded_rectangle((xh - px * .25, y + px * .12, xh + wh + px * .25, y + px * 1.22), radius=px * .3,
                                    fill=tuple(_hex(color_res)[::-1]))
                d.text((x0, y), pre, font=f, fill=(30, 28, 28))
                d.text((xh, y), frase, font=f, fill=(20, 18, 18))
                line, x = "", xh + wh + f.getlength(" ")
                while f.getlength(line + words[wi % len(words)] + " ") < colw - (x - x0):
                    line += words[wi % len(words)] + " "; wi += 1
                d.text((x, y), line, font=f, fill=(30, 28, 28))
                hl_xy = (xh + wh / 2, y + px * .67)
                y += pitch; ln += 1
                continue
            line = ""
            while f.getlength(line + words[wi % len(words)] + " ") < colw:
                line += words[wi % len(words)] + " "; wi += 1
            d.text((x0, y), line, font=f, fill=(30, 28, 28))
            y += pitch; ln += 1
    page = cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2BGR)
    # sombra del lomo entre columnas y curvatura de la hoja
    gx = int(col_x[1] - px * .8 + rng.choice([0, colw + px * 1.6]))
    shade = np.full((1, CW), 255, np.uint8)
    cv2.line(shade, (gx, 0), (gx, 0), 120, int(px * 1.4))
    shade = cv2.GaussianBlur(shade, (0, 0), px * 1.5)
    page = cv2.multiply(page, cv2.merge([np.repeat(shade, CH, 0)] * 3), scale=1 / 255)
    ang = rng.uniform(-2.2, 2.2)
    M = cv2.getRotationMatrix2D(hl_xy, ang, 1.0)
    M[0, 2] += hx * W - hl_xy[0]
    M[1, 2] += hy * H - hl_xy[1]
    out = cv2.warpAffine(page, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    out = PE.tilt_dof(out, rng.uniform(.5, 1.1), "x", hx, .32)          # macro: bordes fuera de foco
    return out


def mg_libro(R, s, i, k):
    """Escena: páginas de libro generadas (texto propio), una cada "paso" cuadros (3 = 10 páginas/s). La frase
    "frase" va resaltada en amarillo y cae siempre en (hx, hy): es un match cut sobre el resaltado."""
    paso = s.get("paso", 3)
    j = (i + s.get("fase", 0)) // paso
    key = ("lib", k, j, R.W, R.H, s.get("frase"))
    if key not in _cache:
        for kk in [q for q in _cache if isinstance(q, tuple) and q[0] == "lib" and q[2] < j - 1]:
            del _cache[kk]
        _cache[key] = _pagina(R.W, R.H, s.get("frase", "No tengas miedo"), s.get("hx", .40), s.get("hy", .548),
                              k * 1000 + j, s.get("color", "#e8f23c"))
    return _cache[key].copy()


# ----------------------------------------------------------------------------- POST
def _on(p, i):
    r = p.get("on")
    return True if r is None else any(a <= i < b for a, b in r)


def mg_marco(frame, p, i, s, R):
    """Destello turquesa con marco de fotograma (esquinas redondeadas): cuadros de "on": [[a,b],...]."""
    if not _on(p, i):
        return frame
    H, W = frame.shape[:2]
    col = np.full_like(frame, _hex(p.get("color", "#6fd8d4")))
    a = p.get("mezcla", .58)
    f = cv2.addWeighted(frame, 1 - a, col, a, 0)
    key = ("marco", W, H)
    if key not in _cache:
        m = np.zeros((H, W), np.uint8)
        y0, y1, r = int(H * .012), int(H * .957), int(min(W, H) * .035)
        cv2.rectangle(m, (r, y0), (W - r, y1), 255, -1); cv2.rectangle(m, (0, y0 + r), (W, y1 - r), 255, -1)
        for cx, cy in ((r, y0 + r), (W - r, y0 + r), (r, y1 - r), (W - r, y1 - r)):
            cv2.circle(m, (cx, cy), r, 255, -1, cv2.LINE_AA)
        _cache[key] = cv2.merge([cv2.GaussianBlur(m, (0, 0), 2)] * 3)
    m = _cache[key]
    edge = np.full_like(f, _hex(p.get("borde", "#0b0c1c")))
    return cv2.add(cv2.multiply(f, m, scale=1 / 255), cv2.multiply(edge, 255 - m, scale=1 / 255))


_PAL = ["#19e04a", "#18c8e8", "#1a48e0", "#e818d0", "#ffffff", "#060608", "#8ae81a", "#1ae8b0", "#7a1ae8", "#0a1a60"]


def mg_barras(frame, p, i, s, R):
    """Falla digital: barras verticales de colores desde "y0" (0.89) hasta abajo, línea arcoíris encima,
    "blanco": 0–1 quema a blanco lo de arriba, "rgb": px de separación de canales en todo el cuadro."""
    if not _on(p, i):
        return frame
    H, W = frame.shape[:2]
    rng = random.Random(p.get("seed", 3) * 131 + i // max(p.get("cada", 1), 1))
    f = frame
    if p.get("blanco"):
        y1 = int(H * p.get("blanco_hasta", .72))
        f[:y1] = cv2.addWeighted(f[:y1], 1 - p["blanco"], np.full_like(f[:y1], _hex(BLANCO)), p["blanco"], 0)
    if p.get("rgb"):
        d = int(p["rgb"])
        b, g, r = cv2.split(f)
        f = cv2.merge([np.roll(b, -d, 1), g, np.roll(r, d, 1)])
        for _ in range(4):                                   # bandas horizontales desplazadas
            yb = rng.randint(0, H - 40); hb = rng.randint(6, 40)
            f[yb:yb + hb] = np.roll(f[yb:yb + hb], rng.randint(-60, 60), 1)
    y0 = int(H * p.get("y0", .89))
    if y0 < H:
        strip = np.zeros((1, W, 3), np.uint8)
        x = 0
        pal = p.get("paleta", _PAL)
        while x < W:
            w = rng.choice([3, 5, 8, 12, 20, 34, 60, 90])
            strip[0, x:x + w] = _hex(rng.choice(pal))
            x += w
        strip = cv2.GaussianBlur(strip, (0, 0), 1.2, sigmaY=.1)
        row = f[max(y0 - 4, 0):y0].mean(axis=0, keepdims=True).astype(np.uint8)          # se mezcla con el renglón real
        strip = cv2.addWeighted(strip, .8, row, .35, 0)
        f[y0:] = np.repeat(strip, H - y0, 0)
        hl = max(int(H * .012), 4)                           # franja arcoíris + línea negra encima de las barras
        yl = y0 - int(H * .03)
        rb = np.zeros((1, W, 3), np.uint8)
        rb[0, :, 0] = np.linspace(0, 179, W).astype(np.uint8); rb[0, :, 1] = 200; rb[0, :, 2] = 255
        rb = cv2.cvtColor(rb, cv2.COLOR_HSV2BGR)
        f[yl:yl + hl] = cv2.addWeighted(f[yl:yl + hl], .35, np.repeat(rb, hl, 0), .65, 0)
        f[yl + hl:yl + hl + 3] = 10
    return f


def mg_estatica(frame, p, i, s, R):
    """Nieve de TV a color (1 cuadro): ruido grueso estirado en horizontal."""
    if not _on(p, i):
        return frame
    H, W = frame.shape[:2]
    rng = np.random.default_rng(i + 7)
    n = rng.integers(0, 255, (H // 10, W // 24, 3), dtype=np.uint8)
    n = cv2.resize(n, (W, H), interpolation=cv2.INTER_NEAREST)
    n = cv2.GaussianBlur(n, (0, 0), 2)
    n[..., 0] = cv2.convertScaleAbs(n[..., 0], alpha=1.25)
    a = p.get("mezcla", .85)
    f = cv2.addWeighted(frame, 1 - a, n, a, 0)
    f[::4] = cv2.convertScaleAbs(f[::4], alpha=.6)
    return f


def mg_umbral(frame, p, i, s, R):
    """Monocromo de umbral con grano (fotocopia / tramado): gris + ruido -> umbral. "thr" 0–255, "grano" 0–1.5,
    "suave": desenfoque previo (manchas grandes), "neg": negativo, "cada": el grano cambia cada N cuadros."""
    if not _on(p, i):
        return frame
    H, W = frame.shape[:2]
    g = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    if p.get("suave"):
        g = cv2.GaussianBlur(g, (0, 0), p["suave"] * min(W, H) / 1080)
    g = cv2.convertScaleAbs(g, alpha=p.get("contraste", 1.6), beta=-(p.get("contraste", 1.6) - 1) * p.get("pivote", 90))
    ga = p.get("grano", .9)
    if ga > 0:
        n = _grain(W, H, i // max(p.get("cada", 1), 1), p.get("tam", 2))
        g = cv2.addWeighted(g, 1, n, ga, -128 * ga)
    _, m = cv2.threshold(g, p.get("thr", 110), 255, cv2.THRESH_BINARY)
    m = cv2.GaussianBlur(m, (0, 0), p.get("borde", .7))
    if p.get("neg"):
        m = 255 - m
    return cv2.merge([m, m, m])


def mg_parpadeo(frame, p, i, s, R):
    """Parpadeo de exposición: "patron": [[cuadros, ganancia], ...] recorrido en orden (y repetido)."""
    pat = p.get("patron", [[3, 1.0], [5, .35]])
    tot = sum(n for n, _ in pat)
    j = (i - p.get("start", 0)) % tot
    for n, gn in pat:
        if j < n:
            return frame if gn == 1 else cv2.convertScaleAbs(frame, alpha=gn)
        j -= n
    return frame


SHOTS = {"mg_fuga": mg_fuga, "mg_crt": mg_crt, "mg_libro": mg_libro}
GFX = {"mg_gotica": mg_gotica, "mg_sub": mg_sub}
TRANS = {}
POST = {"mg_marco": mg_marco, "mg_barras": mg_barras, "mg_estatica": mg_estatica, "mg_umbral": mg_umbral,
        "mg_parpadeo": mg_parpadeo}
