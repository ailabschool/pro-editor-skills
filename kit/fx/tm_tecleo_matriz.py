"""tm_tecleo_matriz: «tipografía tecleada con matriz de puntos» (referencia x2135465401618223314, 16:9 a 60 fps).

Pieza de pura tipografía: frases que se teclean con cursor sobre papel con líneas de barrido o sobre negro, golpes de
una palabra enorme hecha de celdas (matriz de caracteres), una caja de texto en perspectiva sobre capturas que cambian
cada 0.2 s, una pila de tarjetas que entierra la frase, y figuras de luz (ráfaga radial, llama, anillo, cohete y humo)
pasadas por la misma matriz. Todo lleva el mismo acabado: líneas de barrido, franja espectral en los bordes y viñeta.

Registra:
  SHOTS tm_tecleo    frase tecleada (papel, negro o color), con rueda de dígitos, nubes y destellos de matriz
        tm_golpe     letras blancas sobre un arco, cada una en su caja roja (que la sigue con inercia), guía y coordenadas
        tm_caja      caja de texto en perspectiva sobre capturas fuera de foco que cambian cada N cuadros
        tm_pila      tarjetas que caen desde la cámara hasta tapar la frase; al final se rompe en mosaico
        tm_palabra   palabra enorme en matriz de celdas: destello, alejamiento, cajas por letra, se deshace en puntos
        tm_rafaga    ráfaga radial de pixeles con frase tecleada; una palabra puede desprenderse, caer y crecer
        tm_llama     una llama con su cerillo, varias a mano o un campo de llamas alrededor del texto
        tm_anillo    tubo de luz con cuentas blancas que se dibuja, cambia de color y crece
        tm_cohete    cohete pixelado que despega; fuego, humo y nubes que llenan el cuadro y aclaran hasta el papel
  POST  tm_matriz    pasa cualquier plano por la matriz de celdas     tm_acabado  líneas de barrido + franja de color

La matriz tiene tres dibujos (`modo`): "cuadros" (cuadritos que crecen con el brillo y se cierran con una equis),
"trama" (punto, equis, círculo, caja con barra, caja con equis: el de los destellos y rompimientos) y "barras"
(barritas verticales: ráfaga y anillo).
Medidas en references/x2135465401618223314/analisis.md. Todo tamaño va en fracción del lado corto: sirve en 16:9, 9:16 y 1:1.
"""
import os, math
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

PE = globals().get("PE")   # lo inyecta el cargador

FDIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "fonts")
FAM = {  # familia -> (archivo, peso normal, peso negrita); None = fuente estática
    "arimo": ("fa/Arimo-var.ttf", 570, 700),
    "montserrat": (("Montserrat-SemiBold.ttf", "Montserrat-ExtraBold.ttf"), None, None),
}
PAPEL = "#e6e9e7"      # medido en el centro del papel: (229, 232, 230) BGR; orilla −25 %, esquina −29 %
TINTA = "#0d0f0f"
ROJO = (52, 40, 214)   # contorno de las cajas (BGR)
_fc, _cache = {}, {}


def _rng(*k):
    return np.random.RandomState(PE.hash_estable("|".join(str(x) for x in k)) % (2 ** 31))


def _memo(key, fn, tope=0):
    """Guarda lo caro. Con tope, solo se conservan los últimos N de ese grupo (key[0])."""
    if key not in _cache:
        v = fn()
        if tope:
            viejas = [q for q in _cache if q[0] == key[0]]
            for q in viejas[:max(0, len(viejas) - tope + 1)]:
                _cache.pop(q)
        _cache[key] = v
    return _cache[key]


def _suave(a, b, x):
    t = np.clip((x - a) / float(b - a), 0, 1)
    return t * t * (3 - 2 * t)


def _font(fam, px, bold=False):
    px = max(4, int(round(px)))
    key = (fam, px, bold)
    if key not in _fc:
        fn, wn, wb = FAM.get(fam, FAM["arimo"])
        if isinstance(fn, tuple):
            f = ImageFont.truetype(os.path.join(FDIR, fn[1 if bold else 0]), px)
        else:
            f = ImageFont.truetype(os.path.join(FDIR, fn), px)
            try:
                f.set_variation_by_axes([wb if bold else wn])
            except Exception:
                pass
        _fc[key] = f
    return _fc[key]


def _col(h):
    return PE.hex2bgr(h) if isinstance(h, str) else tuple(int(c) for c in h)


# ----------------------------------------------------------------------------- acabado
def _papel(W, H, color=PAPEL):
    """Papel cepillado: claro al centro, orillas que caen y vetas horizontales muy finas."""
    def haz():
        c = np.array(_col(color), np.float32)
        r = _rng("papel", W, H)
        u = PE.corto(W, H)
        fino = cv2.resize(r.rand(max(8, int(H / max(1.0, u / 540.0))), 5).astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR) - .5
        ancho = cv2.resize(r.rand(max(8, int(H / (u * .013))), 4).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC) - .5
        grano = r.normal(0, 1.7, (H, W)).astype(np.float32)
        x = np.abs(np.linspace(-1, 1, W, dtype=np.float32))[None]
        y = np.abs(np.linspace(-1, 1, H, dtype=np.float32))[:, None]
        vig = 1 - .25 * x ** 1.9 - .06 * y ** 2
        f = (c[None, None] + (fino * 12 + ancho * 6 + grano)[..., None]) * vig[..., None]
        return np.clip(f, 0, 255).astype(np.uint8)
    return _memo(("papel", W, H, color), haz, 3).copy()


def _barrido(f, fuerza=1.0):
    """Líneas de barrido: periodo 0.0083 del lado corto (8.95 px a 1080), 5 % de hondo."""
    H, W = f.shape[:2]

    def haz():
        per = max(3.0, .00829 * PE.corto(W, H))
        y = np.arange(H, dtype=np.float32)
        v = 255 * (1 - .055 * fuerza * (0.5 + 0.5 * np.sin(2 * np.pi * y / per)))
        return np.repeat(np.repeat(np.round(v).astype(np.uint8)[:, None, None], W, 1), 3, 2)
    return cv2.multiply(f, _memo(("scan", W, H, round(fuerza, 2)), haz, 6), scale=1 / 255.0)


def acabado(f, ca=1.0, scan=1.0):
    """El acabado común: franja espectral (azul hacia afuera, rojo hacia adentro, con las mezclas de en medio) que crece
    hacia las orillas, y líneas de barrido. ca=1 separa azul y rojo 0.4 % del lado corto en el borde; 4 ya es un golpe."""
    H, W = f.shape[:2]
    sep = .0040 * PE.corto(W, H) * ca / (.5 * W)              # diferencia de escala entre los extremos del espectro
    if sep * .5 * W >= .6:
        ch = cv2.split(f)
        tomas = 1 if sep * .5 * W < 2.5 else 3
        base = ((.5, .3, .1), (.16, 0.0, -.16), (-.1, -.3, -.5)) if tomas == 3 else ((.4,), (0.0,), (-.4,))
        out = []
        for c, ds in zip(ch, base):
            acc = None
            for d in ds:
                if d == 0.0:
                    t = c
                else:
                    k = 1 + d * sep
                    M = np.float32([[k, 0, W / 2 * (1 - k)], [0, k, H / 2 * (1 - k)]])
                    t = cv2.warpAffine(c, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
                acc = t.astype(np.uint16) if acc is None else cv2.add(acc, t.astype(np.uint16))
            out.append(acc.astype(np.uint8) if len(ds) == 1 else cv2.convertScaleAbs(acc, alpha=1.0 / len(ds)))
        f = cv2.merge(out)
    return _barrido(f, scan) if scan > 0 else f


def _rebana(f, semilla, fuerza, n=5, celda=1, zona=(0.0, 1.0)):
    """Falla digital: n franjas horizontales que se corren a los lados (en múltiplos de la celda), dentro de la zona vertical dada."""
    H, W = f.shape[:2]
    u = PE.corto(W, H)
    r = _rng("reb", semilla)
    c = max(1, int(celda))
    out = f
    for _ in range(n):
        h = max(c, int(r.uniform(.008, .06) * u) // c * c)
        y = int(r.uniform(zona[0] * H, max(zona[0] * H + 1, zona[1] * H - h))) // c * c
        dx = int(round(r.uniform(-1, 1) * fuerza * u / c)) * c
        if dx:
            if out is f:
                out = f.copy()
            out[y:y + h] = np.roll(out[y:y + h], dx, axis=1)
    return out


def _negativo(f, semilla, tinta=.62):
    """Golpe blanco: el cuadro en negativo, aclarado, con la tinta corrida a lo ancho y rebanada."""
    H, W = f.shape[:2]
    u = PE.corto(W, H)
    g = cv2.blur(f, (max(1, int(.014 * u)) | 1, 1))
    g = _rebana(g, semilla, .02, 6)
    return cv2.bitwise_not(cv2.convertScaleAbs(g, alpha=tinta))


# ----------------------------------------------------------------------------- matriz de celdas
def _atlas(modo, cw, ch):
    """Dibujos de celda ordenados por brillo (máscaras 0..255), con bordes suavizados."""
    def haz():
        S = 6
        w, h = cw * S, ch * S
        out = []

        def cierra(m):
            out.append(cv2.resize(m, (cw, ch), interpolation=cv2.INTER_AREA))
        g = max(S, int(round(.085 * w)))                       # calle entre celdas
        if modo == "barras":
            out.append(np.zeros((ch, cw), np.uint8))
            for l in range(1, 17):
                t = l / 16.0
                bw = int(w * (.17 + .43 * min(1.0, t * 1.25)))
                bh = int((h - S) * (.14 + .86 * min(1.0, t * 1.12) ** .8))
                m = np.zeros((h, w), np.uint8)
                m[(h - bh) // 2:(h + bh) // 2, (w - bw) // 2:(w + bw) // 2] = 255
                cierra(m)
        elif modo == "trama":
            lw = max(S, int(round(.11 * w)))
            a, b = g, w - g
            for l in range(7):
                m = np.zeros((h, w), np.uint8)
                if l == 1:
                    cv2.circle(m, (w // 2, h // 2), int(.09 * w), 150, -1)
                elif l == 2:
                    q = int(.26 * w)
                    cv2.line(m, (q, q), (w - q, h - q), 200, lw); cv2.line(m, (w - q, q), (q, h - q), 200, lw)
                elif l == 3:
                    cv2.circle(m, (w // 2, h // 2), int(.27 * w), 225, lw)
                elif l in (4, 5):
                    cv2.rectangle(m, (a + lw // 2, a + lw // 2), (b - lw // 2, b - lw // 2), 245, lw)
                    cv2.line(m, (a + lw, a + lw), (b - lw, b - lw), 245, lw)
                    if l == 5:
                        cv2.line(m, (b - lw, a + lw), (a + lw, b - lw), 245, lw)
                elif l == 6:
                    m[g // 2:h - g // 2, g // 2:w - g // 2] = 250
                    cv2.line(m, (0, 0), (w, h), 70, max(S, int(.085 * w))); cv2.line(m, (w, 0), (0, h), 70, max(S, int(.085 * w)))
                cierra(m)
        else:                                                  # "cuadros"
            out.append(np.zeros((ch, cw), np.uint8))
            for l in range(1, 13):
                q = .13 + .87 * (l / 12.0) ** 1.15
                bw, bh = int((w - g) * q), int((h - g) * q)
                m = np.zeros((h, w), np.uint8)
                m[(h - bh) // 2:(h + bh) // 2, (w - bw) // 2:(w + bw) // 2] = 255
                cierra(m)
            for v in (120, 70):                                # llena con equis oscura (dos fuerzas)
                m = np.zeros((h, w), np.uint8)
                m[g // 2:h - g // 2, g // 2:w - g // 2] = 255
                q = int(.2 * w)
                cv2.line(m, (q, q), (w - q, h - q), v, max(S, int(.1 * w))); cv2.line(m, (w - q, q), (q, h - q), v, max(S, int(.1 * w)))
                cierra(m)
        return np.stack(out)
    return _memo(("atlas", modo, cw, ch), haz)


def _celda(W, H, fr):
    return max(4, int(round(fr * PE.corto(W, H))))


def matriz(img, celda=None, gana=1.0, fondo=None, umbral=.05, modo="cuadros", tope=.94, satura=.55, chica=None, tinte=.17):
    """Pasa una imagen por la matriz de celdas. celda en px o (ancho, alto); por defecto 0.0115 del lado corto (12 px a 1080).
    modo: "cuadros" | "trama" | "barras". tope: brillo máximo de la celda. satura: cuánto sube el color de las celdas tenues.
    chica: imagen ya reducida (filas × columnas de celdas) para no reducir otra vez."""
    H, W = img.shape[:2] if img is not None else (None, None)
    if isinstance(celda, (tuple, list)):
        cw, ch = int(celda[0]), int(celda[1])
    else:
        cw = ch = int(celda or _celda(W, H, .0115))
    if chica is None:
        rows, cols = int(math.ceil(H / float(ch))), int(math.ceil(W / float(cw)))
        lleno = img
        if rows * ch != H or cols * cw != W:
            lleno = cv2.copyMakeBorder(img, 0, rows * ch - H, 0, cols * cw - W, cv2.BORDER_REPLICATE)
        chica = cv2.resize(lleno, (cols, rows), interpolation=cv2.INTER_AREA)
    else:
        rows, cols = chica.shape[:2]
        H, W = (H or rows * ch), (W or cols * cw)
    sm = chica.astype(np.float32)
    lum = sm.max(2)
    at = _atlas(modo, cw, ch)
    nl = len(at)
    x = np.clip(lum / 255.0 * gana, 0, 1)
    if modo == "cuadros":                                      # 12 tamaños hasta .62 de brillo; de ahí en adelante, celda llena con equis
        idx = np.where(x < .62, 1 + (x / .62 * 11.99), 13 + np.clip((x - .62) / .2, 0, 1.0))
    elif modo == "trama":                                      # punto, equis, círculo, caja con barra, caja con equis, llena
        idx = np.digitize(x, (umbral, .13, .22, .32, .45, .60))
    else:
        idx = 1 + (x - umbral) / (1 - umbral) * (nl - 1.001)
    idx = np.clip(idx, 0, nl - 1).astype(np.int32)
    idx[x < umbral] = 0
    mask = at[idx].transpose(0, 2, 1, 3).reshape(rows * ch, cols * cw)
    puro = sm / np.maximum(lum, 1.0)[..., None] * 255.0        # el mismo tono a todo brillo
    col = np.minimum((sm * gana) * (1 - satura) + puro * satura, 255.0) * tope
    big = cv2.resize(col.astype(np.uint8), (cols * cw, rows * ch), interpolation=cv2.INTER_NEAREST)
    out = cv2.multiply(big, cv2.merge([mask, mask, mask]), scale=1 / 255.0)
    if modo == "trama" and tinte > 0:                          # la celda guarda un fondo del mismo color, muy oscuro
        bg = cv2.resize(np.clip(sm * tinte * gana, 0, 255).astype(np.uint8), (cols * cw, rows * ch), interpolation=cv2.INTER_NEAREST)
        out = cv2.max(out, bg)
    if fondo is not None:
        fo = np.empty_like(out)
        fo[:] = fondo
        inv = cv2.bitwise_not(mask)
        out = cv2.add(out, cv2.multiply(fo, cv2.merge([inv, inv, inv]), scale=1 / 255.0))
    return out[:H, :W]


def _halo(f, luz, fuerza=.4, radio=.03):
    """Suma un resplandor suave (a un octavo de tamaño) de la imagen `luz` sobre f."""
    H, W = f.shape[:2]
    u = PE.corto(W, H)
    s = cv2.resize(luz, (max(8, W // 8), max(8, H // 8)), interpolation=cv2.INTER_AREA)
    b = cv2.GaussianBlur(s, (0, 0), max(.6, radio * u / 8))
    return cv2.add(f, cv2.resize(cv2.convertScaleAbs(b, alpha=fuerza), (W, H), interpolation=cv2.INTER_LINEAR))


# ----------------------------------------------------------------------------- texto: maqueta, máscara y tinta
def _parte(txt, n):
    """Parte la frase en n renglones lo más parejos posible (por palabras). None si no se puede."""
    ws = txt.split(" ")
    if n > len(ws):
        return None
    mejor = None

    def rec(k, i, acc):
        nonlocal mejor
        if k == 1:
            c = acc + [" ".join(ws[i:])]
            v = max(len(q) for q in c) + .01 * (len(c[0]) < len(c[-1]) * .5)
            if mejor is None or v < mejor[0]:
                mejor = (v, c)
            return
        for j in range(i + 1, len(ws) - k + 2):
            rec(k - 1, j, acc + [" ".join(ws[i:j])])
    if len(ws) > 14:
        return None
    rec(n, 0, [])
    return mejor[1]


def _maqueta(s, W, H, texto=None, tam=None, pos=None, bold=None, tracking=None, ancho=None, renglones=None, alinea=None):
    """Dónde va cada letra. Ajusta el tamaño al área segura; si la frase quedaría chica, la parte en 2 o 3 renglones.
    Devuelve px, letras [(ch, x, línea base)], cursor [(x, línea base)] para 0..n letras, y la caja de tinta."""
    u = PE.corto(W, H)
    txt = s.get("texto", "") if texto is None else texto
    fam, bold = s.get("fuente", "arimo"), (s.get("negrita", False) if bold is None else bold)
    tr = s.get("tracking", -.03 if s.get("fuente", "arimo") == "arimo" else -.035) if tracking is None else tracking
    x0s, y0s, x1s, y1s = PE.area_segura(W, H)
    maxw = (ancho or x1s - x0s) * W                            # ancho: las palabras enormes pueden pasar un poco el área segura
    px0 = (tam or s.get("tam", .12)) * u
    f0 = _font(fam, 200, bold)
    med = lambda l: f0.getlength(l) / 200.0 + tr * max(0, len(l) - 1)
    if "\n" in txt:
        ops = [txt.split("\n")]
        txt = txt.replace("\n", " ")
    else:
        ops = [_parte(txt, n) for n in ([renglones] if renglones else (1, 2, 3))]
    mejor = None
    for l in [o for o in ops if o] or [[txt]]:
        px = min(px0, maxw / max(1e-3, max(med(q) for q in l)), (y1s - y0s) * H / (1.1 * len(l)))
        if mejor is None or px > mejor[0] * 1.12:
            mejor = (px, l)
        if px >= .86 * px0:
            break
    px, lin = mejor
    f = _font(fam, px, bold)
    px = float(f.size)
    anchos = [f.getlength(l) + tr * px * max(0, len(l) - 1) for l in lin]
    bw, lh = max(anchos), (1.02 if len(lin) > 1 else 1.1) * px
    cx, cy = pos or s.get("pos", (.5, .5))
    izq = cx * W - bw / 2 if ancho else min(max(cx * W - bw / 2, x0s * W), max(x0s * W, x1s * W - bw))
    alinea = alinea or s.get("alinea") or "centro"
    top = cy * H - lh * len(lin) / 2.0
    letras, cur = [], []
    for j, l in enumerate(lin):
        x = izq + (0 if alinea == "izq" else (bw - anchos[j]) / 2.0)
        base = top + lh * (j + .5) + .36 * px
        for n, ch in enumerate(l):
            gx = x + f.getlength(l[:n]) + tr * px * n if n else x
            letras.append((ch, gx, base))
            cur.append((gx, base))
        if j < len(lin) - 1:                                   # el espacio que se volvió salto de renglón
            letras.append((" ", x + anchos[j], base))
            cur.append((x + anchos[j], base))
        else:
            cur.append((x + anchos[j], base))
    return {"txt": txt, "px": px, "font": f, "letras": letras, "cur": cur, "fam": fam, "bold": bold, "renglones": len(lin),
            "caja": (izq, top + .1 * px, izq + bw, top + lh * len(lin)), "centro": (izq + bw / 2, cy * H)}


def _mascara(mk, W, H, a=0, b=None, z=1.0, alfas=None, salta=()):
    """Máscara (H, W) de las letras a..b. z: escala alrededor del centro del texto. alfas: {índice: 0..1}."""
    im = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(im)
    b = len(mk["letras"]) if b is None else min(b, len(mk["letras"]))
    for n in range(a, b):
        ch, x, y = mk["letras"][n]
        if ch != " " and n not in salta:
            d.text((x, y), ch, font=mk["font"], fill=int(255 * (alfas or {}).get(n, 1.0)), anchor="ls")
    m = np.asarray(im)
    if abs(z - 1) > 1e-4:
        cx, cy = mk["centro"]
        m = cv2.warpAffine(m, np.float32([[z, 0, cx * (1 - z)], [0, z, cy * (1 - z)]]), (W, H), flags=cv2.INTER_LINEAR)
    return m


def _cursor(m, mk, n, tipo, z=1.0):
    """Dibuja el cursor («|» fino o «_» ancho) sobre la máscara después de la letra n."""
    H, W = m.shape
    px = mk["px"]
    x, y = mk["cur"][min(n, len(mk["cur"]) - 1)]
    if tipo == "_":
        x0, y0, x1, y1 = x + .05 * px, y + .05 * px, x + .5 * px, y + .115 * px
    else:
        x0, y0, x1, y1 = x + .07 * px, y - .8 * px, x + .07 * px + max(1.6, .035 * px), y + .17 * px
    cx, cy = mk["centro"]
    p = [int(round((cx + (v - cx) * z if q % 2 == 0 else cy + (v - cy) * z) * 16)) for q, v in enumerate((x0, y0, x1, y1))]
    m = m.copy() if not m.flags.writeable else m
    cv2.rectangle(m, (p[0], p[1]), (p[2], p[3]), 255, -1, cv2.LINE_AA, 4)
    return m


def _tinta(f, m, col, al=1.0):
    """Pinta color plano con la máscara, solo en la caja que ocupa."""
    x, y, w, h = cv2.boundingRect(m)
    if w == 0 or al <= 0:
        return f
    a = m[y:y + h, x:x + w, None].astype(np.float32) * (al / 255.0)
    r = f[y:y + h, x:x + w]
    f[y:y + h, x:x + w] = (r * (1 - a) + np.array(col, np.float32) * a + .5).astype(np.uint8)
    return f


def _luz_texto(f, m, col=(255, 255, 255), al=1.0, brillo=1.0):
    """Texto claro sobre negro: resplandor corto + resplandor ancho + tinta."""
    if brillo > 0 and al > 0:
        H, W = m.shape
        u = PE.corto(W, H)
        s = cv2.resize(m, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
        b = cv2.addWeighted(cv2.GaussianBlur(s, (0, 0), .0045 * u), .55, cv2.GaussianBlur(s, (0, 0), .013 * u), .75, 0)
        b = cv2.resize(b, (W, H), interpolation=cv2.INTER_LINEAR)
        k = .42 * brillo * al / 255.0
        f = cv2.add(f, cv2.merge([cv2.convertScaleAbs(b, alpha=k * c) for c in col]))
    return _tinta(f, m, col, al)


def _tecleo(s, i, total):
    """(letras visibles, ¿ya terminó hace cuánto?, {última: alfa}). cada = cuadros por letra; pausas = [[tras la letra n, cuadros]]."""
    if s.get("listo"):
        return total, 10 ** 6, {}
    t, cada = i - s.get("inicio", 0), float(s.get("cada", 2))
    if t < 0:
        return 0, -1, {}
    for n0, dur in sorted(s.get("pausas", [])):
        ini = n0 * cada
        if t > ini:
            t = max(ini, t - dur) if t >= ini + dur else ini
    n = int(t / cada) + 1
    if n > total:
        return total, t - total * cada, {}
    return n, -1, ({n - 1: .7} if cada >= 2 and t - (n - 1) * cada < 1 else {})


def _frase(s, W, H, i, f, mk=None, color=None, luz=False, al=1.0, z=None, cursor=True, hasta=None):
    """Teclea la frase del plano sobre f (tinta o luz). Devuelve f y la máscara."""
    mk = mk or _maqueta(s, W, H)
    n, hace, alf = _tecleo(s, i, len(mk["letras"]))
    if hasta is not None:
        n, hace, alf = hasta, 10 ** 6, {}
    z = 1 + s.get("deriva", .03) * PE.clamp(i / float(max(1, s.get("dur", 60)))) if z is None else z
    m = _mascara(mk, W, H, 0, n, z, alf)
    par = max(1, s.get("parpadeo", 16))
    if cursor and s.get("con_cursor", True) and not s.get("listo") and (hace < 0 or (hace < s.get("cursor_fin", 40) and int(hace) // par % 2 == 0)):
        m = _cursor(m, mk, n, s.get("cursor", "|"), z)
    col = _col(color or s.get("color", TINTA if not luz else "#ffffff"))
    f = _luz_texto(f, m, col, al, s.get("brillo", 1.0)) if luz else _tinta(f, m, col, al)
    return f, m


# ----------------------------------------------------------------------------- ruido y nubes
def _ruido(w, h, esc, seed, dx=0.0, dy=0.0):
    """Ruido suave 0..1 de escala esc (px de ese lienzo) que se puede deslizar sin fin."""
    gw, gh = max(3, int(w / esc) + 3), max(3, int(h / esc) + 3)
    base = _memo(("ruido", gw, gh, seed), lambda: _rng("ruido", seed).rand(gh, gw).astype(np.float32))
    b = np.pad(base, ((0, 2), (0, 2)), mode="wrap")
    ox, oy = (dx / esc) % gw, (dy / esc) % gh
    ix, iy = int(ox), int(oy)
    b = np.roll(np.roll(b[:gh, :gw], -iy, 0), -ix, 1)
    b = np.pad(b, ((0, 2), (0, 2)), mode="wrap")
    M = np.float32([[1 / esc, 0, ox - ix], [0, 1 / esc, oy - iy]])
    return np.clip(cv2.warpAffine(b, M, (w, h), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE), 0, 1)


def _fbm(w, h, esc, seed, dx=0.0, dy=0.0):
    return (.5 * _ruido(w, h, esc, seed, dx, dy) + .27 * _ruido(w, h, esc / 2.1, seed + 1, dx * 1.3, dy * 1.3)
            + .15 * _ruido(w, h, esc / 4.3, seed + 2, dx * 1.6, dy * 1.6) + .08 * _ruido(w, h, esc / 9.0, seed + 3, dx * 2, dy * 2))


def _cumulos(w, h, seed=7):
    """Relieve de nubes: esferas de tres tamaños deformadas por turbulencia. Devuelve (silueta 0..1, luz 0..1) en un lienzo de
    h × 1.6 que da la vuelta en vertical."""
    def haz():
        u, hh = min(w, h), int(h * 1.6)
        r = _rng("cumulos", seed)
        alt = np.zeros((hh, w), np.float32)
        for n_, ra, rb, zz in ((30, .17, .30, .0), (110, .07, .14, .10), (330, .025, .06, .12)):
            for _ in range(int(n_ * w / u * hh / u)):
                rad = r.uniform(ra, rb) * u
                cx, cy = r.uniform(-.1 * u, w + .1 * u), r.uniform(0, hh)
                iy, R = int(cy), int(rad) + 1
                xa, xb = max(0, int(cx) - R), min(w, int(cx) + R + 1)
                if xb <= xa:
                    continue
                z0 = alt[min(hh - 1, iy), int(min(w - 1, max(0, cx)))] * .85 if zz else 0.0      # las chicas se montan sobre las grandes
                ys = np.arange(iy - R, iy + R + 1)
                yy, xx = np.meshgrid(ys - cy, np.arange(xa, xb) - cx, indexing="ij")
                d2 = 1 - (xx * xx + yy * yy) / (rad * rad)
                b = np.where(d2 > 0, z0 + rad / u * (.75 * np.maximum(d2, 0) ** .8), 0).astype(np.float32)
                fil = ys % hh
                alt[fil, xa:xb] = np.maximum(alt[fil, xa:xb], b)
        # silueta: los mismos cúmulos, apenas deshilachados (la usa la orilla del frente)
        gy, gx = np.mgrid[0:hh, 0:w].astype(np.float32)
        for esc, am in ((.045, .016), (.014, .011)):
            gx += (_ruido(w, hh, esc * u, seed + 50) - .5) * 2 * am * u
            gy += (_ruido(w, hh, esc * u, seed + 51) - .5) * 2 * am * u
        sil = cv2.GaussianBlur(cv2.remap(alt, gx, gy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE), (0, 0), .0022 * u)
        sil = (sil - sil.min()) / (sil.max() - sil.min() + 1e-6)
        # turbulencia: corre cada punto con ruido de tres escalas para que ninguna orilla sea un círculo
        gy, gx = np.mgrid[0:hh, 0:w].astype(np.float32)
        for esc, am in ((.11, .060), (.040, .026), (.016, .012)):
            gx += (_ruido(w, hh, esc * u, seed + 40) - .5) * 2 * am * u
            gy += (_ruido(w, hh, esc * u, seed + 41) - .5) * 2 * am * u
        env = np.concatenate([alt, alt, alt], 0)
        alt = cv2.remap(env, gx, gy + hh, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        alt = alt + (_fbm(w, hh, .05 * u, seed + 60) - .5) * .075
        env = np.concatenate([alt, alt, alt], 0)
        suave_ = lambda q: cv2.GaussianBlur(env, (0, 0), q * u)[hh:2 * hh]
        s1, s2, s3 = suave_(.006), suave_(.030), suave_(.075)
        luz = .53 + (s1 - s2) * 3.4 + (s2 - s3) * 3.8 + (_fbm(w, hh, .13 * u, seed + 70) - .5) * .95
        gyy = cv2.Sobel(np.concatenate([s2, s2, s2], 0), cv2.CV_32F, 0, 1, ksize=3)[hh:2 * hh] * u / 8
        luz = luz + np.clip(gyy, -1, 1) * .22
        return sil.astype(np.float32), np.clip(luz, 0, 1).astype(np.float32)
    return _memo(("cumulos", w, h, seed), haz, 3)


def _cielo(w, h, nivel, calor, avance=0.0, seed=7, cx=.5, claro=1.0):
    """Frente de nubes que sube: nivel = altura de la orilla (1 abajo … −0.3 lleno). Devuelve (color BGR float, alfa) en w × h."""
    alt, luz = _cumulos(w, h, seed)
    hh = alt.shape[0]
    fil = np.clip(np.arange(h) + int(min(max(avance, 0), .6) * h), 0, hh - 1)
    a, l = alt[fil], luz[fil]
    y = np.linspace(0, 1, h, dtype=np.float32)[:, None]
    onda = np.interp(np.linspace(0, 5, w), np.arange(6), _rng("onda", seed).rand(6)).astype(np.float32)[None]
    borde = y - nivel - (onda - .5) * .24 + (a - .5) * .40
    al = np.maximum(_suave(0, .030, borde), _suave(.09, .13, y - nivel - (onda - .5) * .24))
    luzb = _suave(.22, .66, l + .22 * _suave(.10, 0, borde))              # la orilla del frente recibe luz de arriba
    x = np.linspace(0, 1, w, dtype=np.float32)[None]
    q = np.clip(calor * (y * 1.7 - .55) * (.35 + .85 * np.exp(-((x - cx) / .30) ** 2)) + .55 * calor * np.exp(-((x - cx) / .045) ** 2) * _suave(.25, 0, borde), 0, 1)[..., None]
    crema = np.array((224, 232, 232), np.float32) * (1 - q * .8) + np.array((92, 186, 246), np.float32) * (q * .8)
    t = np.clip(q * 1.7, 0, 1) * .85
    som = np.array((186, 178, 184), np.float32) * (1 - t) + np.array((104, 112, 226), np.float32) * t
    L = (.20 + .80 * luzb)[..., None]
    return (som * (1 - L) + crema * L) * (.88 + .12 * claro), al


def _nubes(W, H, seed=7):
    """El cielo ya lleno y frío con el que termina tm_cohete (y del que sale el papel del plano siguiente)."""
    def haz():
        w, h = W // 4, H // 4
        c, _ = _cielo(w, h, -.6, 0.0, .55, seed)
        c = cv2.GaussianBlur(np.clip(c, 0, 255).astype(np.uint8), (0, 0), .8)
        f = cv2.resize(c, (W, H), interpolation=cv2.INTER_CUBIC)
        p = _papel(W, H)
        return cv2.multiply(f, p, scale=1 / 222.0)              # con la viñeta y las vetas del papel
    return _memo(("nubes", W, H, seed), haz, 2)


# ----------------------------------------------------------------------------- frase tecleada
def _fondo(s, W, H):
    fo = s.get("fondo", "papel")
    if fo == "papel":
        return _papel(W, H, s.get("papel", PAPEL))
    if fo == "negro":
        return np.zeros((H, W, 3), np.uint8)
    f = np.empty((H, W, 3), np.uint8)
    f[:] = _col(fo)
    return f


def _es_oscuro(s):
    fo = s.get("fondo", "papel")
    return False if fo == "papel" else True if fo == "negro" else sum(_col(fo)) < 380


def tm_tecleo(R, s, i, k):
    W, H = R.W, R.H
    u = PE.corto(W, H)
    f = _fondo(s, W, H)
    osc = _es_oscuro(s)
    if s.get("nubes"):                                         # nubes claras que se disuelven en el papel (cierre)
        nb = s["nubes"]
        a = (1 - _suave(0, 1, i / float(nb.get("dur", 26)))) * nb.get("fuerza", 1.0)
        if a > .005:
            n = _nubes(W, H, nb.get("semilla", 7))
            if i < 5:
                n = _rebana(n, "nb%d" % (i // 2), .10, 7)
            f = cv2.addWeighted(n, float(a), f, float(1 - a), 0)
    mk = _maqueta(s, W, H)
    z = 1 + s.get("deriva", .03) * PE.clamp(i / float(max(1, s.get("dur", 60))))
    if s.get("golpe"):                                         # la palabra llega grande y corrida, y se asienta
        q = PE.EASE["out_expo"](PE.clamp((i + 1) / 13.0))
        z *= 1 + .13 * (1 - q)
    rueda = s.get("rueda")
    col = _col(s.get("color", "#ffffff" if osc else TINTA))
    if rueda and i >= rueda["en"]:                             # los dígitos ruedan hacia arriba, de derecha a izquierda
        mb = _maqueta(s, W, H, texto=rueda["a"])
        a, b = mk["txt"], mb["txt"]
        if len(a) == len(b):
            camb = [n for n in range(len(a)) if a[n] != b[n]][::-1]
        else:
            ini = next((n for n in range(min(len(a), len(b))) if a[n] != b[n]), min(len(a), len(b)))
            camb = list(range(max(len(a), len(b)) - 1, ini - 1, -1))
        paso, dur, viaje = rueda.get("paso", 4), rueda.get("dur", 14), rueda.get("viaje", .92) * mk["px"]
        im = Image.new("L", (W, H), 0)
        d = ImageDraw.Draw(im)
        for n, (ch, x, y) in enumerate(mb["letras"]):
            if n not in camb and ch != " ":
                d.text((x, y), ch, font=mb["font"], fill=255, anchor="ls")
        for q, n in enumerate(camb):
            p = PE.EASE["inout"](PE.clamp((i - rueda["en"] - q * paso) / float(dur)))
            for m_, off, al in ((mk, -p, (1 - p) ** 1.15), (mb, 1 - p, p ** 1.15)):
                if n < len(m_["letras"]) and al > .01 and m_["letras"][n][0] != " ":
                    ch, x, y = m_["letras"][n]
                    d.text((x, y + off * viaje), ch, font=m_["font"], fill=int(255 * al), anchor="ls")
        m = np.asarray(im)
        cx, cy = mk["centro"]
        m = cv2.warpAffine(m, np.float32([[z, 0, cx * (1 - z)], [0, z, cy * (1 - z)]]), (W, H), flags=cv2.INTER_LINEAR)
        f = _luz_texto(f, m, col, 1.0, s.get("brillo", 1.0)) if osc else _tinta(f, m, col)
    else:
        ss = dict(s, color=s.get("color", "#ffffff" if osc else TINTA))
        if s.get("golpe") and i < 5:
            m = cv2.blur(_mascara(mk, W, H, z=z), (max(1, int((.016 - .0035 * i) * u)) | 1, 1))
            f = _tinta(f, m, col) if not osc else _luz_texto(f, m, col)
        else:
            f, _ = _frase(ss, W, H, i, f, mk, luz=osc, z=z)
    for q, (a0, n) in enumerate(s.get("destellos", [])):       # la misma imagen en matriz durante n cuadros
        if a0 <= i < a0 + n:
            f = matriz(_rebana(f, "d%d%d" % (q, i // 2), .05, 4), _celda(W, H, .0204), modo="trama", gana=1.2, satura=0, tope=.95)
        elif a0 + n <= i < a0 + n + 2:                         # y se va en dos cuadros
            t = matriz(f, _celda(W, H, .0204), modo="trama", gana=1.2, satura=0, tope=.95)
            f = cv2.addWeighted(f, .72 + .14 * (i - a0 - n), t, .28 - .14 * (i - a0 - n), 0)
    return acabado(f, s.get("ca", 1.9), s.get("scan", 1.0))


# ----------------------------------------------------------------------------- golpe: letras en cajas sobre un arco
def _guion(m, pts, largo, hueco, grosor):
    """Línea de guiones a lo largo de una polilínea, con bordes suaves, sobre una máscara."""
    p = np.asarray(pts, np.float64)
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
    s0 = 0.0
    while s0 < d[-1]:
        ss = np.linspace(s0, min(s0 + largo, d[-1]), 4)
        q = np.stack([np.interp(ss, d, p[:, 0]), np.interp(ss, d, p[:, 1])], 1)
        cv2.polylines(m, [np.int32(np.round(q * 16))], False, 255, grosor, cv2.LINE_AA, 4)
        s0 += largo + hueco


def _rotulos(m, items, px):
    """Etiquetas en letra de máquina [(texto, x, y)] sobre una máscara."""
    im = Image.fromarray(m)
    d = ImageDraw.Draw(im)
    fnt = PE.mono_font(max(9, int(round(px))))
    for t, x, y in items:
        x = max(4, min(x, m.shape[1] - 4 - d.textlength(t, font=fnt)))      # nunca se corta en la orilla
        d.text((x, y), t, font=fnt, fill=235, anchor="ls")
    return np.asarray(im).copy()


def _arco(txt, W, H, alto, curva, giro, fam, cy=.5):
    """Centro, ángulo y ancho de cada letra sobre una curva que cuelga (los extremos suben y siguen la tangente)."""
    u = PE.corto(W, H)
    f = _font(fam, 200, True)
    tr = .02
    ws = [f.getlength(ch) / 200.0 * (1.2 if ch == " " else 1) for ch in txt]
    tot = sum(ws) + tr * (len(ws) - 1)
    px = min(alto * u, .82 * W / max(tot, 1e-3))
    x, out = W / 2 - tot * px / 2, []
    for n, (ch, w) in enumerate(zip(txt, ws)):
        cx = x + w * px / 2
        t = (cx - W / 2) / max(1.0, tot * px / 2)
        out.append({"ch": ch, "n": n, "t": t, "cx": cx, "cy": cy * H + curva * u * (.42 - abs(t) ** 1.8), "ang": -giro * math.copysign(abs(t) ** .85, t), "w": w * px, "px": px})
        x += (w + tr) * px
    return out


def _resorte(t, amorti=.15, frec=.42):
    """1 → 0 con rebote corto."""
    return 1.0 if t <= 0 else math.exp(-amorti * t) * math.cos(frec * t)


def _pose(L, t, u, dur):
    """Dónde está la letra en el cuadro t: llega de más cerca, se pasa un poco y se asienta; luego deriva hacia afuera."""
    e = _resorte(t - abs(L["t"]) * 3)
    q = t / float(max(1, dur))
    return {"cx": L["cx"] + L["t"] * u * (.05 * e + .030 * q), "cy": L["cy"] - e * .035 * u * (.4 + abs(L["t"])) + q * .012 * u,
            "ang": L["ang"] * (1 + .30 * e) + math.sin(t * .06 + L["n"] * 1.9) * .6, "z": 1 + .07 * e + .015 * q}


def tm_golpe(R, s, i, k):
    W, H = R.W, R.H
    u = PE.corto(W, H)
    v = PE.fmt(W, H) == "v"
    dur, fam = s["dur"], s.get("fuente", "arimo")
    rojo = _col(s["acento"]) if s.get("acento") else ROJO
    txt = s.get("texto", "").strip()
    filas = [" ".join(l.split()) for l in txt.split("\n")] if "\n" in txt else (txt.split() if v else [" ".join(txt.split())])      # en vertical, cada palabra en su propio arco
    filas = [q for q in filas if q][:4]
    if not filas:
        return acabado(np.zeros((H, W, 3), np.uint8), 0, s.get("scan", .8))
    alto = s.get("alto", .42)
    Ls = []
    for r_, t_ in enumerate(filas):
        cy = .5 + (r_ - (len(filas) - 1) / 2.0) * min(.25, .62 / len(filas))
        Ls += _arco(t_, W, H, alto, s.get("curva", .11), s.get("giro", 17), fam, cy)
    m = np.zeros((H, W), np.uint8)
    fnt = _font(fam, max(l["px"] for l in Ls), True)
    base = float(fnt.size)
    for L in Ls:
        if not L["ch"].strip():
            continue
        p = _pose(L, i, u, dur)
        S = int(base * 1.5)
        im = Image.new("L", (S, S), 0)
        ImageDraw.Draw(im).text((S / 2 - fnt.getlength(L["ch"]) / 2, S / 2 + .36 * base), L["ch"], font=fnt, fill=255, anchor="ls")
        M = cv2.getRotationMatrix2D((S / 2, S / 2), -p["ang"], p["z"] * L["px"] / base)
        M[0, 2] += p["cx"] - S / 2
        M[1, 2] += p["cy"] - S / 2
        x0, y0 = int(max(0, p["cx"] - S)), int(max(0, p["cy"] - S))
        x1, y1 = int(min(W, p["cx"] + S)), int(min(H, p["cy"] + S))
        if x1 <= x0 or y1 <= y0:
            continue
        M[0, 2] -= x0
        M[1, 2] -= y0
        m[y0:y1, x0:x1] = np.maximum(m[y0:y1, x0:x1], cv2.warpAffine(np.asarray(im), M, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR))
    f = _luz_texto(np.zeros((H, W, 3), np.uint8), m, _col(s.get("color", "#fbfbf8")), 1.0, .5)
    sale = s.get("sale", 8)
    ca = s.get("ca", 6.0)
    if sale and i >= dur - sale:                               # se rompe en matriz: la celda crece y las franjas se corren
        q = PE.clamp((i - (dur - sale)) / float(max(1, sale - 1)))
        c = _celda(W, H, .013 + .021 * q)
        f = matriz(_rebana(f, "g%d%d" % (k, i // 2), .05 + .09 * q, 9, c), c, modo="trama", gana=1.05)
        ca *= .18
    f = acabado(f, ca, 0)
    # el andamio va encima y con filo: cajas (con inercia: van 5 cuadros atrás de su letra), curva y coordenadas
    mr, mb, rot = np.zeros((H, W), np.uint8), np.zeros((H, W), np.uint8), []
    g = max(1, int(round(u / 760.0)))
    vis = [L for L in Ls if L["ch"].strip()]
    esq = _rng("esq", txt).uniform(-.035, .035, (len(Ls), 4, 2))
    cen = []
    for j, L in enumerate(vis):
        p = _pose(L, i - 5, u, dur)
        bw, bh = (L["w"] + .16 * L["px"]) / 2 * p["z"], .62 * L["px"] * p["z"]
        a = math.radians(p["ang"])
        pts = []
        for q, (sx, sy) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
            x, y = sx * bw + esq[j][q][0] * L["px"], sy * bh + (esq[j][q][1] - .04) * L["px"]
            pts.append([p["cx"] + x * math.cos(a) - y * math.sin(a), p["cy"] + x * math.sin(a) + y * math.cos(a)])
        cv2.polylines(mr, [np.int32(np.round(np.array(pts) * 16))], True, 255, g, cv2.LINE_AA, 4)
        cen.append((p["cx"], p["cy"]))
        if j in (0, 2, len(vis) - 2) or len(vis) <= 3:
            rot.append(("x:%d y:%d" % (pts[0][0] * 1920 / W if not v else pts[0][0] * 1080 / W, pts[0][1] * 1080 / H if not v else pts[0][1] * 1920 / H),
                        pts[0][0] + .002 * u, pts[0][1] - .010 * u))
    if len(filas) == 1 and len(cen) >= 3:                       # curva de guiones que serpentea por los centros
        xs = np.linspace(cen[0][0], cen[-1][0], 160)
        ys = np.interp(xs, [c[0] for c in cen], [c[1] for c in cen]) + np.sin((xs - cen[0][0]) / (cen[-1][0] - cen[0][0] + 1e-6) * np.pi * (len(cen) - 1)) * .05 * u
        _guion(mb, np.stack([xs, ys], 1), .010 * u, .008 * u, g)
    for c in cen[1::3]:                                         # marca de centro
        cv2.line(mb, (int(c[0] - .02 * u), int(c[1] - .03 * u)), (int(c[0] + .02 * u), int(c[1] + .03 * u)), 170, g, cv2.LINE_AA)
    f = _tinta(f, mr, rojo, .9)
    f = _tinta(f, mb, (205, 210, 208), .55)
    f = _tinta(f, _rotulos(np.zeros((H, W), np.uint8), rot, (.0135 if not v else .02) * u), (228, 232, 230), .9)
    return _barrido(f, s.get("scan", .8)) if s.get("scan", .8) > 0 else f


# ----------------------------------------------------------------------------- caja de texto sobre capturas
def _img(R, path, maxw=1280):
    def haz():
        im = cv2.imread(path if os.path.isabs(path) else os.path.join(R.base, path))
        if im is None:
            raise SystemExit("No encuentro la imagen %s (tm_tecleo_matriz)" % path)
        if im.shape[1] > maxw:
            im = cv2.resize(im, (maxw, int(im.shape[0] * maxw / im.shape[1])), interpolation=cv2.INTER_AREA)
        return im
    return _memo(("img", path, maxw), haz, 48)


def _bokeh(img, r):
    """Desenfoque de lente (disco), a un cuarto de tamaño."""
    H, W = img.shape[:2]
    s = cv2.resize(img, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    q = max(1.0, r / 4.0)
    n = int(math.ceil(q)) * 2 + 1
    yy, xx = np.mgrid[:n, :n].astype(np.float32) - n // 2
    ker = np.clip(q + .5 - np.sqrt(xx * xx + yy * yy), 0, 1)
    return cv2.resize(cv2.filter2D(s, -1, ker / ker.sum(), borderType=cv2.BORDER_REPLICATE), (W, H), interpolation=cv2.INTER_LINEAR)


def _rect_red(w, h, rad, S=2):
    m = np.zeros((h * S, w * S), np.uint8)
    r = int(rad * S)
    cv2.rectangle(m, (r, 0), (w * S - r, h * S), 255, -1)
    cv2.rectangle(m, (0, r), (w * S, h * S - r), 255, -1)
    for cx, cy in ((r, r), (w * S - r - 1, r), (r, h * S - r - 1), (w * S - r - 1, h * S - r - 1)):
        cv2.circle(m, (cx, cy), r, 255, -1)
    return cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA)


def tm_caja(R, s, i, k):
    W, H = R.W, R.H
    u = PE.corto(W, H)
    v = PE.fmt(W, H) == "v"
    fondos = s["fondos"]
    cada = max(1, s.get("cada_fondo", 12))
    n = (i // cada) % len(fondos) if s.get("ciclo", True) else min(i // cada, len(fondos) - 1)
    t = i - (i // cada) * cada
    r = _rng("caja", k, n)
    im = _img(R, fondos[n], 1600)
    ih, iw = im.shape[:2]
    # la captura: ampliada, apenas inclinada, con el titular (arriba a la izquierda) asomando sobre la caja
    esc = (r.uniform(1.42, 1.72) if not v else r.uniform(1.12, 1.3)) * (1 + .0028 * t)
    base = max(W / float(iw), H / float(ih)) * esc
    fx, fy = s.get("foco", (.30, .36))
    hx, hy = ((r.uniform(.30, .38), r.uniform(.2, .27)) if not v else (r.uniform(.42, .5), r.uniform(.24, .28)))
    x = hx - .5 - (fx - .5) * iw * base / W
    y = hy - .5 - (fy - .5) * ih * base / H
    lx, ly = max(0.0, (iw * base / W - 1) / 2 - .02), max(0.0, (ih * base / H - 1) / 2 - .02)
    q = PE.quad(iw, ih, W, H, s=esc, x=PE.clamp(x, -lx, lx), y=PE.clamp(y, -ly, ly), rz=r.uniform(-3.5, 3.5), rx=r.uniform(-9, 9), ry=r.uniform(-13, 5))
    f = PE.warp(im, q, W, H, border=cv2.BORDER_REPLICATE)
    f = cv2.addWeighted(f, .55, cv2.GaussianBlur(f, (0, 0), .0022 * u), .45, 0)
    luma = float(cv2.resize(im, (16, 10), interpolation=cv2.INTER_AREA).mean())
    claro = s["claro"] if "claro" in s else luma > 135
    cb, ct = ((250, 251, 250), (22, 20, 20)) if claro else ((29, 28, 26), (246, 247, 245))
    # la caja de frente (doble resolución vertical suficiente para que el texto quede limpio)
    if not v:
        T = np.float32([[.247, .352], [1.045, .306], [1.045, .728], [.254, .672]])
    else:
        T = np.float32([[.065, .392], [1.05, .370], [1.05, .652], [.07, .624]])
    dv = PE.clamp(i / float(max(1, s["dur"])))
    T[:, 0] -= .006 * dv
    T[0, 1] -= .010 * dv; T[1, 1] -= .016 * dv; T[2, 1] += .004 * dv; T[3, 1] += .012 * dv
    Q = T * np.float32([W, H])
    bw, bh = int(Q[1, 0] - Q[0, 0]), int((Q[2, 1] - Q[1, 1] + Q[3, 1] - Q[0, 1]) / 2)
    m = _memo(("caja_m", bw, bh), lambda: _rect_red(bw, bh, .034 * u), 3)
    box = np.empty((bh, bw, 3), np.uint8)
    gr = np.linspace(1.0, .985 if claro else .9, bh, dtype=np.float32)[:, None, None]
    box[:] = (np.array(cb, np.float32)[None, None] * gr).astype(np.uint8)
    filo = cv2.subtract(m, cv2.erode(m, np.ones((3, 3), np.uint8)))
    _tinta(box, filo, (225, 226, 224) if claro else (72, 70, 66), .8)
    # el texto: 1 renglón en horizontal, hasta 2 en vertical, alineado a la izquierda
    izq = (.036 if not v else .055) * u + .02 * u
    util = (.885 * W if v else .93 * W) - Q[0, 0] - izq
    ss = dict(s, tam=s.get("tam", .092 if not v else .11), alinea="izq")
    fam = s.get("fuente", "arimo")
    f0 = _font(fam, 200, s.get("negrita", False))
    tr = s.get("tracking", -.03)
    fijo = [" ".join(l.split()) for l in s.get("texto", "").split("\n") if l.strip()]
    txt = " ".join(fijo) if len(fijo) > 1 else s.get("texto", "").replace("\n", " ")
    medida = lambda l: f0.getlength(l) / 200.0 + tr * max(0, len(l) - 1)
    lin, px = [txt], ss["tam"] * u
    for nl in (1, 2, 3):
        op = (fijo if nl == 2 else None) if len(fijo) == 2 else _parte(txt, nl)
        if op:
            p2 = min(ss["tam"] * u, util / max(1e-3, max(medida(l) for l in op)), (bh - .185 * u) / (1.12 * nl - .12) if nl > 1 else 1e9)
            if nl == 1 or len(fijo) == 2 or p2 > px * 1.15:
                lin, px = op, p2
        if px >= .9 * ss["tam"] * u:
            break
    fnt = _font(fam, px, s.get("negrita", False))
    px = float(fnt.size)
    lh = 1.12 * px
    y0 = .335 * bh + .1 * px if len(lin) == 1 else .058 * u + .74 * px
    nvis, hace, alf = _tecleo(s, i, len(txt))
    mt = Image.new("L", (bw, bh), 0)
    d = ImageDraw.Draw(mt)
    cnt, cx, cy = 0, izq, y0
    for j, l in enumerate(lin):
        yb = y0 + j * lh
        for q_, ch in enumerate(l):
            if cnt < nvis:
                gx = izq + (fnt.getlength(l[:q_]) + tr * px * q_ if q_ else 0)
                d.text((gx, yb), ch, font=fnt, fill=int(255 * alf.get(cnt, 1.0)), anchor="ls")
                cx, cy = gx + fnt.getlength(ch) + tr * px, yb
            cnt += 1
        cnt += 1                                                # el espacio del salto de renglón
    if nvis == 0:
        cy = y0
    if hace < 0 or (hace < 40 and int(hace) // 16 % 2 == 0):
        d.rectangle((cx + .06 * px, cy - .8 * px, cx + .06 * px + max(2, .035 * px), cy + .16 * px), fill=235)
    _tinta(box, np.asarray(mt), ct)
    et = s.get("etiquetas", [["Vista previa", "Dominios"], ["Publicar", "Compartir"], ["Principal", "Registros"], ["Desplegar", "Invitar"]])
    sm = Image.new("L", (bw, bh), 0)
    d = ImageDraw.Draw(sm)
    pe = (.036 if not v else .040) * u
    fe = _font(fam, pe, False)
    ye, xe = bh - (.060 if not v else .066) * u, izq + .008 * u
    a = .011 * u * (1 if not v else 1.3)
    d.line((xe - a, ye - .35 * pe, xe + a, ye - .35 * pe), fill=190, width=max(1, int(u / 540)))
    d.line((xe, ye - .35 * pe - a, xe, ye - .35 * pe + a), fill=190, width=max(1, int(u / 540)))
    xe += .042 * u
    for e in et[(i // cada) % len(et)]:
        d.text((xe, ye), e, font=fe, fill=225, anchor="ls")
        xe += fe.getlength(e) + .058 * u
    _tinta(box, np.asarray(sm), ct, .82)
    # a cuadro: sombra ancha + sombra de contacto, caja y foco que se pierde hacia la derecha
    M = cv2.getPerspectiveTransform(np.float32([[0, 0], [bw, 0], [bw, bh], [0, bh]]), Q)
    wm = cv2.warpPerspective(m, M, (W, H), flags=cv2.INTER_LINEAR)
    wb = cv2.warpPerspective(box, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    sh = cv2.resize(wm, (W // 8, H // 8), interpolation=cv2.INTER_AREA)
    s1 = cv2.warpAffine(cv2.GaussianBlur(sh, (0, 0), .048 * u / 8), np.float32([[1, 0, 0], [0, 1, .030 * u / 8]]), (W // 8, H // 8), borderMode=cv2.BORDER_REPLICATE)
    s2 = cv2.GaussianBlur(sh, (0, 0), .010 * u / 8)
    so = cv2.resize(cv2.addWeighted(s1, .5 if claro else .7, s2, .2, 0), (W, H), interpolation=cv2.INTER_LINEAR)
    f = cv2.multiply(f, cv2.merge([cv2.bitwise_not(so)] * 3), scale=1 / 255.0)
    im3 = cv2.merge([wm, wm, wm])
    f = cv2.add(cv2.multiply(f, cv2.bitwise_not(im3), scale=1 / 255.0), cv2.multiply(wb, im3, scale=1 / 255.0))

    def foco():
        xx = np.linspace(0, 1, W, dtype=np.float32)[None]
        yy = np.linspace(0, 1, H, dtype=np.float32)[:, None]
        a_, b_ = (.64, 1.06) if not v else (.74, 1.12)
        g = np.maximum(_suave(a_, b_, xx) * 1.0, _suave(.24, .0, xx) * .35)
        g = np.maximum(g, np.maximum(_suave(.16, -.06, yy), _suave(.80, 1.06, yy)) * .85)
        g = (g * 255).astype(np.uint8)
        vig = np.clip(1.03 - .34 * np.abs(xx * 2 - 1) ** 2.4 - .16 * np.abs(yy * 2 - 1) ** 2.4, 0, 1)
        return cv2.merge([g, g, g]), cv2.merge([(vig * 255).astype(np.uint8)] * 3)
    g3, vig = _memo(("foco", W, H, v), foco, 2)
    bl = _bokeh(f, .020 * u)
    f = cv2.add(cv2.multiply(f, cv2.bitwise_not(g3), scale=1 / 255.0), cv2.multiply(bl, g3, scale=1 / 255.0))
    f = cv2.multiply(f, vig, scale=1 / 255.0)
    return acabado(f, s.get("ca", 3.6), s.get("scan", 1.0))


# ----------------------------------------------------------------------------- pila de tarjetas
def _ranuras(n, v, seed):
    """Dónde cae cada tarjeta (fracción del cuadro desde el centro): primero la orilla, salteada; luego todo el cuadro."""
    r = _rng("ranuras", seed)
    cols, rows = (4, 3) if not v else (2, 6)
    g = [((c + .5) / cols - .5, (q + .5) / rows - .5) for c in range(cols) for q in range(rows)]
    orden = sorted(g, key=lambda p: -(abs(p[0]) * 1.15 + abs(p[1]) * (1.5 if not v else 1.9)) + r.uniform(-.24, .24))
    out = []
    while len(out) < n:
        for p in orden:
            out.append((p[0] * 1.04 + r.uniform(-.055, .055), p[1] * 1.0 + r.uniform(-.05, .05)))
        orden = [orden[j] for j in r.permutation(len(orden))]
    return out[:n]


def _pega_persp(f, card, qd, al=1.0, sombra=1.0, desenfoque=0.0, u=1080):
    """Pega una tarjeta en perspectiva con sombra ancha y de contacto, trabajando solo en su caja."""
    H, W = f.shape[:2]
    pad = int(.075 * u)
    x0, y0 = int(max(0, qd[:, 0].min() - pad)), int(max(0, qd[:, 1].min() - pad))
    x1, y1 = int(min(W, qd[:, 0].max() + pad)), int(min(H, qd[:, 1].max() + pad))
    if x1 - x0 < 4 or y1 - y0 < 4:
        return f
    th, tw = card.shape[:2]
    M = cv2.getPerspectiveTransform(np.float32([[0, 0], [tw, 0], [tw, th], [0, th]]), np.float32(qd) - np.float32([x0, y0]))
    w, h = x1 - x0, y1 - y0
    c = cv2.warpPerspective(card, M, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    a = cv2.warpPerspective(np.full((th, tw), 255, np.uint8), M, (w, h), flags=cv2.INTER_LINEAR)
    if desenfoque > .6:
        c, a = cv2.GaussianBlur(c, (0, 0), desenfoque), cv2.GaussianBlur(a, (0, 0), desenfoque)
    r = f[y0:y1, x0:x1]
    if sombra > 0:
        s = cv2.resize(a, (max(2, w // 8), max(2, h // 8)), interpolation=cv2.INTER_AREA)
        dy = .018 * u / 8
        s1 = cv2.warpAffine(cv2.GaussianBlur(s, (0, 0), .026 * u / 8), np.float32([[1, 0, dy * .3], [0, 1, dy]]), (s.shape[1], s.shape[0]))
        s = cv2.addWeighted(s1, .52 * sombra * al, cv2.GaussianBlur(s, (0, 0), max(.5, .006 * u / 8)), .20 * sombra * al, 0)
        s = cv2.bitwise_not(cv2.resize(s, (w, h), interpolation=cv2.INTER_LINEAR))
        r = cv2.multiply(r, cv2.merge([s, s, s]), scale=1 / 255.0)
    if al < 1:
        a = cv2.convertScaleAbs(a, alpha=al)
    a3 = cv2.merge([a, a, a])
    f[y0:y1, x0:x1] = cv2.add(cv2.multiply(r, cv2.bitwise_not(a3), scale=1 / 255.0), cv2.multiply(c, a3, scale=1 / 255.0))
    return f


def _tarjeta(R, path, tw):
    def haz():
        im = _img(R, path, 1600)
        th = int(tw * im.shape[0] / im.shape[1])
        c = cv2.resize(im, (tw, th), interpolation=cv2.INTER_AREA)
        cv2.line(c, (0, 0), (tw, 0), (255, 255, 255), max(1, tw // 500))       # filo de luz arriba
        return c
    return _memo(("tarj", path, tw), haz, 60)


def tm_pila(R, s, i, k):
    W, H = R.W, R.H
    u = PE.corto(W, H)
    v = PE.fmt(W, H) == "v"
    tar, dur = s["tarjetas"], s["dur"]
    rompe = s.get("rompe", 16)
    n_tot = max(1, s.get("cuantas", max(len(tar), 26)))
    util = max(4, dur - rompe)
    # la primera ya está cayendo en el cuadro 0; luego una cada 5 cuadros y al final varias por cuadro
    t_in = [util * .93 * (q / float(n_tot)) ** .72 - 5 for q in range(n_tot)]
    DUR = 10.0
    pos = _ranuras(n_tot, v, k)

    def ficha(q):
        r = _rng("pila", k, q)
        esc = r.uniform(.37, .49) if not v else r.uniform(.66, .86)
        prof = r.rand()
        path = tar[q % len(tar)]
        card = _tarjeta(R, path, int(esc * W))
        th, tw = card.shape[:2]
        if th > tw:                                            # captura vertical: que no sea una torre
            card = _tarjeta(R, path, int(esc * W * .62))
            th, tw = card.shape[:2]
        qd = PE.quad(tw, th, W, H, s=1.0, x=pos[q][0], y=pos[q][1], rz=r.uniform(-6, 6), rx=r.uniform(-9, 9), ry=r.uniform(-11, 11), fit="contain", box=(tw, th))
        des = (0.0 if prof < .5 else r.uniform(.0014, .0040)) * u
        return card, qd, des, r

    def andamio(f, q, qd, r, al=1.0):
        """Rectángulo guía desfasado, diagonal de guiones y etiqueta de la tarjeta."""
        if q % 4 == 3:
            return f
        m = np.zeros((H, W), np.uint8)
        g = max(1, int(round(u / 900.0)))
        c = qd.mean(0)
        qi = (qd - c) * r.uniform(.66, .84) + c + np.array([r.uniform(-.03, .03), r.uniform(-.02, .03)]) * u
        cv2.polylines(m, [np.int32(np.round(qi * 16))], True, 210, g, cv2.LINE_AA, 4)
        _guion(m, [qi[0], qi[2]] if q % 4 else [qi[1], qi[3]], .008 * u, .009 * u, g)
        px = (.0135 if not v else .019) * u
        m = _rotulos(m, [("pieza_%02d  x:%d y:%d" % (q + 1, max(0, qd[0][0]) * (1920 if not v else 1080) / W, max(0, qd[0][1]) * (1080 if not v else 1920) / H),
                          qd[0][0] + .004 * u, qd[0][1] - .008 * u)], px)
        return _tinta(f, m, (246, 246, 244), .78 * al)

    # lo que ya se asentó vive en un lienzo que se reutiliza de un cuadro al siguiente
    asent = sum(1 for t in t_in if i >= t + DUR)
    llave = ("pilabase", k, W, H, n_tot, s.get("texto", ""), dur)
    prev = _cache.get(llave)
    if prev is None or prev[0] > asent:
        f0 = _fondo(s, W, H)
        mk = _maqueta(s, W, H)
        f0 = _tinta(f0, _mascara(mk, W, H, z=1 + s.get("deriva", .03)), _col(s.get("color", TINTA)))
        prev = (0, f0)
        for q in [q for q in _cache if q[0] == "pilabase" and q != llave]:
            _cache.pop(q)
    n0, f = prev
    if n0 < asent:
        f = f.copy()
        for q in range(n0, asent):
            card, qd, des, r = ficha(q)
            f = andamio(_pega_persp(f, card, qd, 1.0, 1.0, des, u), q, qd, r)
        _cache[llave] = (asent, f)
    elif llave not in _cache:
        _cache[llave] = prev
    z = 1 + .055 * PE.clamp(i / float(dur)) ** 1.3             # la cámara se acerca despacio
    f = cv2.warpAffine(f, np.float32([[z, 0, W / 2 * (1 - z)], [0, z, H / 2 * (1 - z)]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    C = np.float32([W / 2, H / 2])
    for q in range(asent, n_tot):                              # las que vienen cayendo desde la cámara
        if i < t_in[q]:
            break
        card, qd, des, r = ficha(q)
        p = PE.clamp((i - t_in[q]) / DUR)
        e = 1 - (1 - p) ** 3.2
        c = qd.mean(0)
        crece = PE.lerp(1.62, 1.0, e)
        g = math.radians(r.uniform(-9, 9) * (1 - e))
        rot = np.float32([[math.cos(g), math.sin(g)], [-math.sin(g), math.cos(g)]])
        qd2 = ((qd - c) @ rot) * crece + c + (c - C) * .30 * (1 - e)
        qd2 = (qd2 - C) * z + C
        al = _suave(-.05, .40, p)
        f = _pega_persp(f, card, np.float32(qd2), float(al), float(.35 + .65 * e), des + .011 * u * (1 - e) ** 1.4, u)
        if p > .7:
            f = andamio(f, q, np.float32(qd2), r, (p - .7) / .3)
    p = PE.clamp(i / float(util))
    ca = s.get("ca", 1.6 + 7.5 * p ** 3)
    if i >= util - 8:                                          # sobrecarga: franjas que se corren antes de romperse
        f = _rebana(f, "p%d%d" % (k, i // 3), .05 + .14 * PE.clamp((i - util + 8) / 8.0), 5 + int(6 * PE.clamp((i - util + 8) / 8.0)))
    if i >= util:
        q = PE.clamp((i - util) / float(max(1, rompe - 1)))
        c = _celda(W, H, .0125 + .020 * q)
        f = _rebana(f, "q%d%d" % (k, i // 4), .12 + .1 * q, 10, c)
        f = matriz(f, c, modo="trama", gana=1.02 - .12 * q, satura=.25, umbral=.05 + .05 * q)
        ca = 1.0
    return acabado(f, ca, s.get("scan", 1.0))


# ----------------------------------------------------------------------------- palabra enorme en matriz
def _mk_palabra(s, W, H, texto=None, alto=None, separa=None):
    v = PE.fmt(W, H) != "h"
    return _maqueta(s, W, H, texto=texto, tam=alto or s.get("alto", .5), bold=True, tracking=s.get("separa", -.03) if separa is None else separa,
                    pos=s.get("pos", (.5, .5)), ancho=.89 if not v else (.84 if s.get("cajas") or s.get("cae") else .90), renglones=1)


def _gris(m):
    return cv2.merge([m, m, m])


def tm_palabra(R, s, i, k):
    W, H = R.W, R.H
    u = PE.corto(W, H)
    dur = s["dur"]
    mk = _mk_palabra(s, W, H)
    entra, dst = max(1, s.get("entra", 12)), s.get("destello", 3)
    p = PE.clamp(i / float(entra))
    z = PE.lerp(s.get("desde", 5.0), 1.0, 1 - (1 - p) ** 3.4) * (1 + s.get("deriva", .035) * PE.clamp((i - entra) / float(max(1, dur - entra))))
    cb = max(4, int(round(min(s.get("celda", .0135) * u, .046 * mk["px"]))))      # la celda nunca es tan gorda que la letra deje de leerse
    m = _mascara(mk, W, H, z=z)
    col = _col(s.get("color", "#ffffff"))
    base = _gris(m) if col == (255, 255, 255) else cv2.convertScaleAbs(_gris(m).astype(np.float32) * np.array(col, np.float32) / 255.0)
    lejos = PE.clamp((z - 1.15) / 1.2)
    if lejos > 0:
        base = cv2.GaussianBlur(base, (0, 0), .012 * u * lejos * min(z, 3))
    sale = s.get("sale", 24)
    if i < dst or lejos > .02:                                 # llega en trama gruesa que se afina mientras se aleja
        c = max(cb, int(round(PE.lerp(cb, .040 * u, min(1.0, lejos)))))
        yb, hb = cv2.boundingRect(m)[1::2]
        base = _rebana(base, "w%d%d" % (k, i // 2), .06, 6 if lejos < .5 else 5, c, (yb / H, min(1.0, (yb + hb) / H)))
        f = matriz(base, c, modo="trama", gana=1.0, tope=.88, tinte=.3)
    else:
        rows, cols = int(math.ceil(H / float(cb))), int(math.ceil(W / float(cb)))
        ch = cv2.resize(cv2.copyMakeBorder(base, 0, rows * cb - H, 0, cols * cb - W, cv2.BORDER_CONSTANT), (cols, rows), interpolation=cv2.INTER_AREA)
        if sale and i >= dur - sale:                           # se deshace: cada celda se encoge a su tiempo, empezando por adentro
            q = (i - (dur - sale)) / float(max(1, sale - 1))
            r = _rng("pal", k)
            az = .62 * r.rand(rows, cols).astype(np.float32) + .38 * _ruido(cols, rows, 7.0, 31 + k)
            ch = (ch * np.clip((az * .92 + .1 - q * 1.06) * 9, 0, 1)[..., None]).astype(np.uint8)
        f = matriz(np.empty((H, W, 3), np.uint8), cb, chica=ch, tope=.84, umbral=.07)
        if i < dst + 2 and s.get("cajas"):
            yb, hb = cv2.boundingRect(m)[1::2]
            f = _rebana(f, "x%d%d" % (k, i // 2), .05, 5, cb, (yb / H, (yb + hb) / H))
        f = _halo(f, f, .42, .022)
    if i < dst:
        f = cv2.bitwise_not(cv2.convertScaleAbs(f, alpha=.80))
        return acabado(f, s.get("ca", 1.2), .25)
    f = acabado(f, s.get("ca", .9), s.get("scan", .5))
    if s.get("cajas") and i >= max(entra, dst):                # una caja por letra, curva de guiones y coordenadas
        rojo = _col(s["acento"]) if s.get("acento") else ROJO
        v = PE.fmt(W, H) == "v"
        mr, mb, rot, cen = np.zeros((H, W), np.uint8), np.zeros((H, W), np.uint8), [], []
        g = max(1, int(round(u / 760.0)))
        px, cx0 = mk["px"], mk["centro"][0]
        j = _rng("cj", k).uniform(-.02, .02, (len(mk["letras"]), 4, 2))
        a_ = PE.clamp((i - max(entra, dst)) / 5.0)
        for n, (ch_, x, y) in enumerate(mk["letras"]):
            if ch_ == " ":
                continue
            w = mk["font"].getlength(ch_)
            xa, xb, ya, yb = x - .05 * px, x + w + .05 * px, y - .86 * px, y + .2 * px
            cy = mk["centro"][1]
            pts = np.array([[xa, ya], [xb, ya], [xb, yb], [xa, yb]]) + j[n] * px
            pts = (pts - (cx0, cy)) * z + (cx0, cy)
            c = pts.mean(0)
            pts = (pts - c) * (1.25 - .25 * PE.EASE["out"](a_)) + c
            cv2.polylines(mr, [np.int32(np.round(pts * 16))], True, 255, g, cv2.LINE_AA, 4)
            cen.append(c)
            if n % 2 == 0:
                rot.append(("x:%d y:%d" % (pts[0][0] * (1920 if not v else 1080) / W, pts[0][1] * (1080 if not v else 1920) / H), pts[0][0], pts[0][1] - .010 * u))
        if len(cen) >= 3:
            xs = np.linspace(cen[0][0], cen[-1][0], 200)
            ys = cen[0][1] + np.sin((xs - xs[0]) / (xs[-1] - xs[0]) * np.pi * (len(cen) - 1) / 2) * .16 * px
            _guion(mb, np.stack([xs, ys], 1), .009 * u, .008 * u, g)
        f = _tinta(f, mr, rojo, .72 * float(a_))
        f = _tinta(f, mb, (205, 210, 208), .5 * float(a_))
        f = _tinta(f, _rotulos(np.zeros((H, W), np.uint8), rot[:5], (.0135 if not v else .019) * u), (228, 232, 230), .85 * float(a_))
    return f


# ----------------------------------------------------------------------------- ráfaga radial
def _rafaga(W, H, i, fuerza, colores, seed=3):
    """Estelas de hipervelocidad en celdas verticales. fuerza 0..1 decide cuántas celdas están prendidas."""
    u = PE.corto(W, H)
    cw, ch = max(4, int(round(.0093 * u))), max(6, int(round(.0162 * u)))
    rows, cols = int(math.ceil(H / float(ch))), int(math.ceil(W / float(cw)))

    def geo():
        yy, xx = np.mgrid[0:rows, 0:cols].astype(np.float32)
        X, Y = (xx + .5) * cw - W / 2, (yy + .5) * ch - H / 2
        return np.arctan2(Y, X) / (2 * np.pi) + .5, np.hypot(X, Y) / (.5 * math.hypot(W, H)), np.sqrt((X / (.46 * W)) ** 2 + (Y / (.36 * H)) ** 2)
    ang, rad, ov = _memo(("rafgeo", W, H, cw, ch), geo, 2)
    pal = np.array([_col(h) for h in colores], np.float32)
    img = np.zeros((rows, cols, 3), np.float32)
    for capa, nray in enumerate((92, 61, 37)):
        r = _rng("raf", seed, capa)
        a = (ang + r.rand()) * nray
        a = a + .22 * np.sin(a * 1.7)
        idx = np.floor(a).astype(np.int32) % nray
        fr = np.abs((a % 1.0) - .5) * 2
        anc, fase, vel, lar = r.uniform(.3, 1.0, nray), r.rand(nray) * 1.5, r.uniform(.0035, .0095, nray), r.uniform(.4, .95, nray)
        t1, t2, bri = r.randint(0, len(pal), nray), r.randint(0, len(pal), nray), r.uniform(.45, 1.0, nray) * (r.rand(nray) < .72)
        q = (rad - fase[idx] - i * vel[idx]) % 1.5              # posición dentro de la estela
        largo = lar[idx]
        perfil = _suave(0, .30, q) * _suave(0, .16, largo - q)
        cruz = _suave(0, .30, anc[idx] - fr)
        x = (perfil * cruz * bri[idx] * _suave(.26, .92, ov) * (.5 + .7 * rad))[..., None]
        mz = np.clip(q / largo, 0, 1)[..., None]
        c = pal[t1[idx]] * (1 - mz) + pal[t2[idx]] * mz
        img = np.maximum(img, c * np.clip(x * 1.25, 0, 1))
    az = _rng("rafon", seed, i // 4 if fuerza < .97 else 0).rand(rows, cols)
    fijo = _rng("rafpolvo", seed, i // 26).rand(rows, cols)
    prende = (az < fuerza) if fuerza > .05 else np.zeros((rows, cols), bool)
    suelta = (fijo < .030) & (ov > .55)                         # polvo que queda prendido cuando la ráfaga se apaga
    pol = pal[(fijo * 1e5).astype(np.int32) % len(pal)] * np.clip(.45 + 18 * fijo, 0, 1)[..., None]
    img = np.where(prende[..., None], img, 0)
    img = np.where((suelta & ~prende)[..., None], np.maximum(img, pol * min(1.0, i / 6.0)), img)
    return np.clip(img, 0, 255).astype(np.uint8), (cw, ch)


def tm_rafaga(R, s, i, k):
    W, H = R.W, R.H
    u = PE.corto(W, H)
    v = PE.fmt(W, H) == "v"
    sube, baja = s.get("sube", 12), s.get("baja", [68, 78])
    fuerza = PE.clamp((i - s.get("inicio", 0) * .3) / float(max(1, sube))) ** 1.6 * (1 - PE.clamp((i - baja[0]) / float(max(1, baja[1] - baja[0])))) ** 1.8
    cae, txt = s.get("cae"), s.get("texto", "")
    col = _col(s.get("color", "#ffffff"))
    mk = _maqueta(s, W, H, bold=s.get("negrita", True))
    pal = (cae or {}).get("palabra", "")
    w0 = mk["txt"].rfind(pal) if pal else -1
    z = 1 + s.get("deriva", .03) * PE.clamp(i / float(max(1, s.get("dur", 60))))
    if not cae or w0 < 0 or i < cae["desde"]:
        im, cel = _rafaga(W, H, i, fuerza, s.get("colores", ["#1f3fe0", "#5a2be0", "#c427c8", "#ff2f86"]), k)
        f = matriz(np.empty((H, W, 3), np.uint8), cel, chica=im, modo="barras", umbral=.05, satura=.35, gana=1.12, tope=.95)
        if fuerza > .02:
            f = _halo(f, cv2.resize(im, (W, H), interpolation=cv2.INTER_LINEAR), .16, .02)
        x0, y0, x1, y1 = mk["caja"]                             # la ráfaga se aparta de la frase
        ve = np.zeros((H // 8, W // 8), np.uint8)
        cv2.rectangle(ve, (int(x0 / 8), int(y0 / 8)), (int(x1 / 8), int(y1 / 8)), 255, -1)
        ve = cv2.resize(cv2.GaussianBlur(ve, (0, 0), .05 * u / 8), (W, H), interpolation=cv2.INTER_LINEAR)
        f = cv2.multiply(f, cv2.merge([cv2.bitwise_not(cv2.convertScaleAbs(ve, alpha=.8))] * 3), scale=1 / 255.0)
        f, _ = _frase(dict(s, negrita=s.get("negrita", True)), W, H, i, f, mk, color=col, luz=True, z=z)
        return acabado(f, s.get("ca", 1.0), s.get("scan", .5))
    # la palabra se vuelve matriz, sus letras se sueltan una tras otra, caen girando y suben ya enormes a su sitio
    t = i - cae["desde"]
    dur = float(cae.get("dur", 26))
    md = _mk_palabra(s, W, H, pal, cae.get("alto", .34), cae.get("separa", .12))
    f = np.zeros((H, W, 3), np.uint8)
    al = 1 - _suave(.12, .5, t / dur)
    if al > .01:
        n1 = w0 + len(pal)
        resto = _mascara(mk, W, H, 0, None, z, salta=set(range(w0, n1)))
        f = _luz_texto(f, resto, col, float(al))
    g = np.zeros((H, W), np.uint8)
    nl = len(pal)
    prog = []
    cx, cy = mk["centro"]
    for n, ch in enumerate(pal):
        if ch == " ":
            continue
        q = PE.clamp((t - 2 - n * dur * .30 / max(1, nl)) / (dur * .70))
        prog.append(q)
        e = q * q * (3 - 2 * q)
        _, xa, ya = mk["letras"][w0 + n]
        _, xb, yb = md["letras"][n]
        ax, ay = cx + (xa - cx) * z + mk["font"].getlength(ch) * z / 2, cy + (ya - cy) * z - .36 * mk["px"]
        bx, by = xb + md["font"].getlength(ch) / 2, yb - .36 * md["px"]
        r = _rng("cae", pal, n)
        mx, my = PE.lerp(ax, bx, .35), max(ay, by) + (.40 + .06 * r.uniform(-1, 1)) * u     # punto bajo de la curva
        x = (1 - e) ** 2 * ax + 2 * e * (1 - e) * mx + e * e * bx
        y = (1 - e) ** 2 * ay + 2 * e * (1 - e) * my + e * e * by
        px = PE.lerp(mk["px"] * z, md["px"], PE.EASE["in"](min(1.0, q * 1.08)) if q < .925 else 1.0)
        ang = math.sin(min(1.0, q) * math.pi) * (18 + 26 * (n / float(max(1, nl - 1)))) * (1 if n % 3 != 1 else -.8) * (-1 if n > nl * .45 else 1)
        fnt = md["font"]
        B = float(fnt.size)
        S = int(B * 1.5)
        im = Image.new("L", (S, S), 0)
        ImageDraw.Draw(im).text((S / 2 - fnt.getlength(ch) / 2, S / 2 + .36 * B), ch, font=fnt, fill=255, anchor="ls")
        a = np.asarray(im)
        k_ = px / B
        if k_ < .5:                                            # reducir bien antes de girar
            sm = max(8, int(S * k_ * 1.6))
            a = cv2.resize(a, (sm, sm), interpolation=cv2.INTER_AREA)
            k_, S = px / B * S / sm, sm
        mov = math.sin(q * math.pi) if 0 < q < 1 else 0
        if mov > .12:
            a = cv2.GaussianBlur(a, (0, 0), max(.3, .030 * px * mov / k_), sigmaY=max(.3, .014 * px * mov / k_))
        M = cv2.getRotationMatrix2D((S / 2, S / 2), ang, k_)
        M[0, 2] += x - S / 2
        M[1, 2] += y - S / 2
        g = np.maximum(g, cv2.warpAffine(a, M, (W, H), flags=cv2.INTER_LINEAR))
    q = float(np.mean(prog)) if prog else 1.0
    c = max(4, int(round(PE.lerp(.0052 * u, min(s.get("celda", .0102) * u, .046 * md["px"]), PE.clamp(q * 1.2)))))
    w_ = matriz(_gris(g), c, tope=.86, umbral=.07)
    f = cv2.max(f, _halo(w_, w_, .42, .02))
    return acabado(f, s.get("ca", .9), s.get("scan", .5))


# ----------------------------------------------------------------------------- llamas
# (orilla, cuerpo, corazón, pie) en BGR; la segunda es la llama rosada del campo
FUEGO = [((24, 98, 234), (92, 172, 244), (198, 222, 238), (240, 200, 216)),
         ((88, 58, 230), (138, 146, 242), (200, 212, 234), (238, 202, 222))]
_PH = (0, .03, .10, .20, .30, .42, .55, .66, .76, .87, .96, 1.0)
_PW = (.0, .28, .56, .86, 1.0, .95, .74, .49, .33, .24, .15, 0.0)


def _llama(C, L, cx, by, alto, ancho, t, seed, colores, viva=1.0):
    """Pinta una llama sobre C (filas × columnas × BGR, en celdas) y su brillo sobre L. alto, ancho y posición van en celdas."""
    rows, cols = L.shape
    vv = 1.45 * ancho + 2
    x0, x1 = int(max(0, cx - vv * 1.6)), int(min(cols, cx + vv * 1.6 + 1))
    y0, y1 = int(max(0, by - alto - 2)), int(min(rows, by + 2))
    if x1 <= x0 or y1 <= y0 or alto < 1.2:
        return
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    h = np.clip((by - yy) / alto, 0, 1)
    s = seed * 1.7
    vai = (np.sin(h * 4.9 - t * .105 + s) * .58 + np.sin(h * 9.2 - t * .173 + s * 2.3) * .34) * h ** 1.5 * ancho * 1.05
    vai -= (math.sin(-t * .105 + s) * .1) * ancho * h
    w = np.interp(h, _PH, _PW).astype(np.float32) * ancho * (1 + .13 * np.sin(h * 7.0 - t * .21 + s * 1.3))
    e = w - np.abs(xx - cx - vai)                              # distancia a la orilla, en celdas
    e = np.where((yy > by + .4) | (yy < by - alto), -1, e)
    lum = np.clip(e + .55, 0, 1)
    esc = max(.5, .155 * ancho)                                # grosor de la orilla naranja
    a = np.clip(e / esc - .6, 0, 1)[..., None]
    b = np.clip(e / esc - 2.0, 0, 1)[..., None]
    o, m, c, pie = [np.array(q, np.float32) for q in colores]
    col = o * (1 - a) + m * a
    col = col * (1 - b) + c * b
    q = (_suave(.27, .05, h) * b[..., 0])[..., None]
    col = col * (1 - q) + pie * q
    lum = lum * viva
    sub, sl = C[y0:y1, x0:x1], L[y0:y1, x0:x1]
    k = np.clip(lum * 1.4, 0, 1)[..., None]
    sub[:] = sub * (1 - k) + col * k
    np.maximum(sl, lum, out=sl)


def _campo_llamas(W, H, cuantas, seed):
    """Reparte llamas en hileras con perspectiva (chicas arriba, grandes abajo). Posición y alto en fracción de u/cuadro."""
    u = PE.corto(W, H)
    r = _rng("campo", seed)
    v = PE.fmt(W, H) == "v"
    n_h = 5 if not v else 7
    hil = []
    for q in range(n_h):
        t = q / float(n_h - 1)
        hil.append((PE.lerp(.17, 1.06, t ** 1.08), PE.lerp(.15, .46, t ** 1.5) * (1 if not v else 1.12), PE.lerp(.13, .30, t) * (1 if not v else .92)))
    out = []
    for q, (y, alto, paso) in enumerate(hil):
        n = int(W / (paso * u)) + 1
        for j in range(n):
            x = (j + .5 + (.5 if q % 2 else 0) + r.uniform(-.3, .3)) / n
            if r.rand() < .14:
                continue
            out.append({"x": x, "y": y + r.uniform(-.035, .035), "alto": alto * r.uniform(.8, 1.18), "ancho": .155 * r.uniform(.85, 1.15), "tinte": float(r.rand() < .42)})
    out.sort(key=lambda l: math.hypot((l["x"] - .5) * W, (l["y"] - .5) * H))
    out = out[:cuantas]
    m = max(1e-6, math.hypot((out[-1]["x"] - .5) * W, (out[-1]["y"] - .5) * H)) if out else 1
    for l in out:                                              # se prenden del centro hacia afuera
        l["en"] = 4 + 19 * math.hypot((l["x"] - .5) * W, (l["y"] - .5) * H) / m
    return sorted(out, key=lambda l: l["y"])


def tm_llama(R, s, i, k):
    W, H = R.W, R.H
    u = PE.corto(W, H)
    v = PE.fmt(W, H) == "v"
    dur = s.get("dur", 60)
    c = max(4, int(round(s.get("celda", .0102) * u)))
    rows, cols = int(math.ceil(H / float(c))), int(math.ceil(W / float(c)))
    C, L = np.zeros((rows, cols, 3), np.float32), np.zeros((rows, cols), np.float32)
    G = np.zeros((rows, cols, 3), np.float32)                  # aire caliente: puntos rojizos muy tenues alrededor
    blanco = i < s.get("destello", 0) or i >= dur - s.get("destello_fin", 0)
    campo = s.get("campo")
    if campo:
        fl = _memo(("campo", W, H, campo.get("cuantas", 40), k), lambda: _campo_llamas(W, H, campo.get("cuantas", 40), k), 4)
        paleta = campo.get("paletas")
    else:
        fl = s.get("llamas", [{"x": .72 if not v else .5, "y": .76 if not v else .70, "alto": .66, "ancho": .17, "en": 2}])
        paleta = None
    fam = [tuple(_col(q) for q in p) for p in paleta] if paleta else (
        [tuple(tuple(q) for q in s["rampa"][-4:])] * 2 if s.get("rampa") and len(s["rampa"]) >= 4 else FUEGO)
    yy, xx = _memo(("mall", rows, cols), lambda: np.mgrid[0:rows, 0:cols].astype(np.float32), 4)
    for n, fl_ in enumerate(fl if not blanco else []):
        en = fl_.get("en", 0)
        x, y = fl_["x"] * W / c, fl_["y"] * H / c
        alto = fl_["alto"] * u / c
        ancho = fl_["ancho"] * alto if fl_["ancho"] >= .1 or campo else fl_["ancho"] * u / c
        mecha = fl_.get("mecha", not campo)
        t = i - en
        if mecha:                                              # el cerillo: se arma de pedazos en 4 cuadros
            y0, y1, w = int(y - .085 * alto), rows, max(1, int(round(.0062 * u / c * (1 if alto < 20 else 4.2))))
            for q in range(max(0, y0), y1):
                if t + 2 < 4 and _rng("mecha", k, n, q // 3, i).rand() < .55:
                    continue
                dx = int(_rng("mecha2", k, n, q // 3).randint(-3, 4)) if t + 2 < 3 else 0
                xa = int(round(x)) - w // 2 + dx
                if 0 <= xa < cols:
                    col = np.array((58, 104, 206), np.float32) * (1.0 if q < y + 2 else PE.lerp(.95, .5, (q - y) / max(1.0, rows - y)))
                    C[q, xa:xa + w] = col
                    L[q, xa:xa + w] = np.maximum(L[q, xa:xa + w], .40)
        if t < 0:
            continue
        g = 1 - (1 - PE.clamp((t + 1) / float(fl_.get("crece", 13)))) ** 1.8
        late = 1 + .045 * math.sin(i * .19 + n * 2.1) + .03 * math.sin(i * .43 + n)
        pal = fam[1 if fl_.get("tinte", 0) > .5 else 0]
        C2, L2 = C, L
        guard = None
        if mecha:                                              # la mecha se ve a través del pie de la llama
            ya, xa = int(y - .085 * alto), int(round(x)) - w // 2
            guard = (slice(max(0, ya), min(rows, int(y) + 2)), slice(max(0, xa), min(cols, xa + w)))
            salva = C[guard].copy()
        _llama(C2, L2, x, y, max(1.0, alto * g * late), ancho * (.15 + .85 * g), i, n * 1.31 + k, pal)
        if guard is not None:
            C[guard] = salva
            L[guard] = .40
        cy, rad = y - alto * .42 * g, max(3.0, alto * .46)
        dd = np.sqrt(((xx - x) / (rad * .92)) ** 2 + ((yy - cy) / (rad * 1.35)) ** 2)
        G = np.maximum(G, np.array((14, 40, 150), np.float32) * (np.clip(1.25 - dd, 0, 1) ** 1.3 * .55 * g * (1 if not campo else .55))[..., None])
        for q in range(s.get("chispas", 7) if not campo else (1 if n % 3 == 0 else 0)):     # chispas que suben, se mecen y se apagan
            r = _rng("chispa", k, n, q)
            vida = r.uniform(26, 48)
            fase = (t + r.uniform(0, vida)) % vida
            p = fase / vida
            if t < 10 or p > .92:
                continue
            sx = x + ancho * (r.uniform(-.5, .5) + r.uniform(-1.3, 1.3) * p) + math.sin(fase * .3 + q) * 1.2
            sy = y - alto * (.45 + (.75 + .35 * r.rand()) * p)
            a, b = int(sy), int(sx)
            if 0 <= a < rows and 0 <= b < cols and L[a, b] < .3:
                C[a, b] = np.array((60, 150, 255), np.float32) * (1 - p) + np.array((30, 60, 210), np.float32) * p
                L[a, b] = (.62 * (1 - p) + .12) * (.55 + .45 * math.sin(fase * 1.7 + q))
    ss = dict(s, negrita=s.get("negrita", True), brillo=0.0 if blanco else s.get("brillo", 1.0))
    mk = _maqueta(ss, W, H, bold=ss["negrita"])
    if campo or len(fl) > 1:                                   # claro para leer la frase: el fuego se apaga alrededor del texto
        x0, y0, x1, y1 = [q / c for q in mk["caja"]]
        d = np.hypot(np.maximum(np.maximum(x0 - xx, xx - x1), 0), np.maximum(np.maximum(y0 - yy, yy - y1), 0) * 1.35) * c / u
        cl = _suave(.015, .085, d)
        L *= cl
        G *= cl[..., None]
    img = np.clip(np.maximum(C * L[..., None], G), 0, 255).astype(np.uint8)
    f = matriz(np.empty((H, W, 3), np.uint8), c, chica=img, umbral=.035, satura=.45, tope=.96, gana=1.0)
    f = _halo(f, cv2.resize(img, (W, H), interpolation=cv2.INTER_LINEAR), .34, .035)
    f, m = _frase(ss, W, H, i, f, mk, luz=True, cursor=False)
    if blanco:
        return acabado(_negativo(f, "ll%d%d" % (k, i // 2)), .6, .2)
    return acabado(f, s.get("ca", .8), s.get("scan", .5))


# ----------------------------------------------------------------------------- anillo de luces
def tm_anillo(R, s, i, k):
    W, H = R.W, R.H
    u = PE.corto(W, H)
    v = PE.fmt(W, H) == "v"
    dur = s.get("dur", 96)
    n = max(3, s.get("puntos", 15))
    traza, cambia = max(1, s.get("traza", 30)), s.get("cambia", 48)
    seg = i >= cambia
    t = i - cambia if seg else i
    cols_ = s.get("colores_b", ["#ff6f1a", "#f5245f", "#ff6a1e", "#ea1f68"]) if seg else s.get("colores_a", ["#2741e6", "#8a2be2", "#d21fd0", "#c020d8", "#4a2ff0", "#2741e6"])
    pal = np.array([_col(h) for h in cols_], np.float32)
    w, h = W // 4, H // 4
    esc = 1 + .025 * PE.clamp(t / 48.0)
    if not v:
        rx, ry = (.385 * w, .405 * h) if not seg else (.435 * w * esc, .468 * h * esc)
    else:
        rx, ry = (.385 * w, .24 * h) if not seg else (.45 * w * esc, .285 * h * esc)
    r = _rng("anillo", k)
    f1, f2 = r.uniform(0, 6.28, 2)
    N = 360
    q = 1.0 if seg else PE.clamp((i + 1) / float(traza))
    q = q * q * (3 - 2 * q)
    a = np.linspace(0, 2 * np.pi, N + 1)
    ang = np.pi / 2 + a + (t * .0035 + (.35 if seg else 0))      # arranca abajo y sigue el reloj
    wob = 1 + (.050 * np.sin(3 * a + f1 + i * .02) + .042 * np.sin(7 * a + f2 - i * .025)) * (1 if not seg else .8)
    P = np.stack([w / 2 + np.cos(ang) * rx * wob, h / 2 + np.sin(ang) * ry * wob], 1)
    hasta = int(N * q)
    ug = u / 4.0
    gr = (.018 if not seg else .044) * ug
    base = np.zeros((h, w, 3), np.uint8)
    # el color da la vuelta: mezcla continua de la paleta por ángulo
    fase = (a / (2 * np.pi) * len(pal) + (.5 + t * .008 if seg else 0)) % len(pal)
    i0 = fase.astype(int) % len(pal)
    fr = (fase - np.floor(fase))[:, None]
    fr = fr * fr * (3 - 2 * fr)
    C = pal[i0] * (1 - fr) + pal[(i0 + 1) % len(pal)] * fr
    for j in range(hasta):
        cv2.line(base, tuple(int(x * 16) for x in P[j]), tuple(int(x * 16) for x in P[j + 1]), tuple(float(x) for x in C[j]), max(1, int(round(gr * 2))), cv2.LINE_AA, 4)
    # cuentas de luz: dónde van, y el halo de su color que engorda el tubo alrededor de cada una
    cta = []
    for j in range(n):
        p = (j + .5) / n
        if p * N > hasta - 4 and not (seg or hasta >= N):
            continue
        nace = 1.0 if seg else PE.clamp((q - p) * traza / 5.0 + max(0, i + 1 - traza) / 6.0)
        lat = (1 + .10 * math.sin(i * .13 + j * 1.7)) * nace
        g = math.degrees(math.atan2(*(P[min(N, int(p * N) + 3)] - P[max(0, int(p * N) - 3)])[::-1]))
        cta.append((P[int(p * N)], (.053 if not seg else .086) * ug * lat, (.026 if not seg else .052) * ug * lat, max(-28, min(28, ((g + 90) % 180) - 90)), C[int(p * N)]))
    for pt, ax, ay, g, col in cta:
        cv2.ellipse(base, (int(pt[0] * 16), int(pt[1] * 16)), (int(ax * 1.25 * 16), int(ay * 1.7 * 16)), g, 0, 360, tuple(float(x) for x in col), -1, cv2.LINE_AA, 4)
    tubo = cv2.GaussianBlur(base, (0, 0), gr * .6)
    ancho = cv2.GaussianBlur(base, (0, 0), gr * 2.2, sigmaY=gr * 1.2)
    campo = cv2.addWeighted(tubo, 1.0, ancho, .80 if not seg else .62, 0).astype(np.float32)
    cu = np.zeros((h, w), np.uint8)
    for pt, ax, ay, g, _ in cta:
        cv2.ellipse(cu, (int(pt[0] * 16), int(pt[1] * 16)), (int(ax * 16), int(ay * 16)), g, 0, 360, 255, -1, cv2.LINE_AA, 4)
    cu = cv2.GaussianBlur(cu, (0, 0), (.0040 if not seg else .0075) * ug + .3).astype(np.float32) / 255.0
    campo = campo * (1 - cu[..., None]) + np.array((244, 246, 250), np.float32) * cu[..., None]
    campo = np.clip(campo, 0, 255).astype(np.uint8)
    img = cv2.resize(campo, (W, H), interpolation=cv2.INTER_LINEAR)
    esc_c = 1.0 if not seg else 1.18
    cel = (max(4, int(round(.0093 * u * esc_c))), max(6, int(round(.0165 * u * esc_c))))
    blanco = cambia <= i < cambia + s.get("destello", 2)
    if seg and t < 5:                                          # el cambio entra con tirones laterales
        img = _rebana(img, "an%d%d" % (k, i // 2), .10 - .016 * t, 9, cel[0])
    f = matriz(img, cel, modo="barras", umbral=.045, satura=.42, gana=1.06, tope=.97)
    f = _halo(f, img, .38 if not seg else .42, .026)
    ss = dict(s, listo=True, negrita=s.get("negrita", True), deriva=s.get("deriva", 0.0), brillo=0.0 if blanco else s.get("brillo", 1.0))
    mk = _maqueta(ss, W, H, bold=ss["negrita"], ancho=None if s.get("pos") else (.54 if not v else .56))      # la frase cabe adentro del anillo
    f, _ = _frase(ss, W, H, i, f, mk, luz=True, cursor=False)
    if blanco:
        return acabado(_negativo(f, "an%d" % k, .42), .6, .2)
    return acabado(f, s.get("ca", .9), s.get("scan", .5))


# ----------------------------------------------------------------------------- cohete, fuego y humo
def _cohete(alto):
    """Cohete de frente (BGR, alfa) dibujado a alto px: ojiva, fuselaje, dos propulsores y falda."""
    def haz():
        S = 4
        h, w = int(alto * S), int(alto * S * .54)
        m = np.zeros((h, w), np.uint8)
        cx = w / 2.0
        yy = np.linspace(0, 1, h)
        medio = np.interp(yy, (0, .03, .09, .17, .27, .38, .78, .805, .81, 1.0), (.0, .055, .115, .165, .20, .215, .22, .24, .45, .46)) * w
        for y in range(h):
            cv2.line(m, (int(cx - medio[y]), y), (int(cx + medio[y]), y), 255, 1)
        for sg in (-1, 1):                                      # propulsores pegados al fuselaje
            cv2.ellipse(m, (int(cx + sg * .275 * w), int(.60 * h)), (int(.075 * w), int(.10 * h)), 0, 180, 360, 255, -1)
            cv2.rectangle(m, (int(cx + sg * .275 * w - .075 * w), int(.60 * h)), (int(cx + sg * .275 * w + .075 * w), int(.82 * h)), 255, -1)
        x = (np.linspace(-1, 1, w)[None] / np.maximum(medio / (w / 2.0), .05)[:, None]).clip(-1, 1)
        luz = .80 + .20 * np.sqrt(np.clip(1 - (x + .25) ** 2, 0, 1)) - .10 * np.clip(x, 0, 1)
        im = np.dstack([luz * 252, luz * 250, luz * 246]).astype(np.float32)
        im[int(.80 * h):int(.835 * h)] *= .62                   # anillo y toberas
        im[int(.965 * h):] *= np.array((.35, .45, .8), np.float32)
        im[int(.30 * h):int(.325 * h)] *= .80
        d = (int(w // S), int(h // S))
        return cv2.resize(np.clip(im, 0, 255).astype(np.uint8), d, interpolation=cv2.INTER_AREA), cv2.resize(m, d, interpolation=cv2.INTER_AREA)
    return _memo(("cohete", int(alto)), haz, 3)


FUEGO_HUMO = np.array([[0, 0, 0], [34, 20, 28], [66, 44, 62], [84, 70, 118], [70, 92, 186], [44, 124, 230], [62, 148, 240], [132, 196, 250]], np.float32)


def _rampa(v, rampa):
    x = np.clip(v, 0, 1) * (len(rampa) - 1)
    i0 = np.floor(x).astype(np.int32).clip(0, len(rampa) - 2)
    t = (x - i0)[..., None]
    return rampa[i0] * (1 - t) + rampa[i0 + 1] * t


def tm_cohete(R, s, i, k):
    W, H = R.W, R.H
    u = PE.corto(W, H)
    v = PE.fmt(W, H) == "v"
    dur = s["dur"]
    t0, lleno = s.get("despega", 45), s.get("lleno", 130)       # encendido; el humo ya tapa todo
    T = float(max(8, lleno - t0))
    q = PE.clamp((i - t0) / T)
    w, h = W // 4, H // 4
    ug = u / 4.0
    X, Y = s.get("x", .262 if not v else .20) * w, s.get("y", .80 if not v else .74) * h
    alto = s.get("alto", .235 if not v else .28) * ug
    sube = 1.02 * q ** 2.1 * h + (.012 * h * math.sin(i * .05) if i < t0 else 0) + .02 * h * PE.clamp(i / float(max(1, t0)))
    base_y = Y - sube
    f = np.zeros((h, w, 3), np.float32)
    yy, xx = _memo(("mall", h, w), lambda: np.mgrid[0:h, 0:w].astype(np.float32), 4)
    c = _celda(W, H, .0093)
    # aire caliente bajo el cohete
    pre = .5 * PE.clamp(i / 40.0) if i < t0 else 1.0
    d = np.sqrt(((xx - X) / ((.13 + .05 * q) * ug)) ** 2 + ((yy - base_y - .02 * ug) / (.15 * ug)) ** 2)
    f = np.maximum(f, np.array((14, 34, 150), np.float32) * (np.clip(1.15 - d, 0, 1) ** 1.4 * .55 * pre)[..., None])
    if i >= t0:
        t = i - t0
        g = PE.EASE["out"](PE.clamp(t / 34.0))
        dx, dy = (xx - X) / ug, (h - yy) / ug                   # distancia al chorro y altura sobre el piso, en lados cortos
        n1 = _fbm(w, h, .17 * ug, 11 + k, -t * .35 * ug / 270, t * 1.25 * ug / 270)
        n2 = _fbm(w, h, .30 * ug, 23 + k, -t * .55 * ug / 270, t * .60 * ug / 270)
        if q < .92:
            # fuego: bola que nace en el piso y se abre a los lados; se apaga cuando llegan las nubes
            rad = .05 + .60 * g
            den = np.exp(-(dx / rad) ** 2) * np.exp(-(np.maximum(dy, 0) / (.10 + .20 * g)) ** 2)
            v_ = den * (1.30 - .25 * g) * (.38 + .92 * _suave(.28, .70, n1)) * PE.clamp(t / 6.0) - .02
            v_ = np.maximum(v_, _suave(1.0, .55, np.sqrt(dx ** 2 + dy ** 2) / (.05 + .20 * PE.clamp(t / 14.0))) * .80 * (1 - PE.clamp((t - 10) / 16.0)))
            v_ = np.where(v_ > .70, .70 + (v_ - .70) * .28, v_)      # meseta naranja: el fuego no llega a blanco
            hu = np.exp(-(dy / (.16 + .18 * g)) ** 2) * np.clip(1.15 - np.abs(dx) / (.25 + 1.5 * g), 0, 1) * _suave(.44, .78, n2) * .46 * g   # humo oscuro que se adelanta
            campo = np.maximum(v_, hu)
            col = _rampa(campo, FUEGO_HUMO)
            al = np.clip(campo * 7, 0, 1)[..., None]
            f = f * (1 - al) + np.maximum(f * .3, col) * al
        # chorro: columna que se abre hacia el piso, blanca al centro y naranja en la orilla
        lar = (yy - base_y) / ug
        anc = (.015 + .046 * np.clip(lar / .75, 0, 1.3) ** .9) * (1 + .22 * (n1 - .5))
        e = 1 - np.abs(dx) / anc
        fin = np.clip(1.25 - lar / max(.12, .14 * t), 0, 1) if t < 8 else 1.0
        mk_ = np.clip(e * 2.2 + .25, 0, 1) * (lar > -.004) * fin
        ch = _rampa(np.clip(.52 + .55 * np.clip(e, 0, 1) - .22 * np.clip(lar / .9, 0, 1) + .12 * (n1 - .5), 0, 1),
                    np.array([[20, 50, 190], [26, 92, 236], [60, 150, 250], [150, 214, 252], [232, 246, 252]], np.float32))
        f = f * (1 - mk_[..., None]) + ch * mk_[..., None]
        glo = np.exp(-(dx / (.08 + .10 * np.clip(lar, 0, 1))) ** 2) * (lar > 0) * .46
        f = np.maximum(f, np.array((16, 40, 190), np.float32) * glo[..., None])
    # el cohete, en la misma retícula que lo demás
    if base_y > -2:
        co, ma = _cohete(alto)
        hh, ww = ma.shape
        M = np.float32([[1, 0, X - ww / 2.0], [0, 1, base_y - hh]])
        m = cv2.warpAffine(ma, M, (w, h), flags=cv2.INTER_LINEAR).astype(np.float32)[..., None] / 255.0
        cc = cv2.warpAffine(co, M, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        f = f * (1 - m) + cc * (.80 + .20 * PE.clamp((i - t0 + 6) / 6.0)) * m
    q8 = np.clip(f, 0, 255).astype(np.uint8)
    if t0 <= i < t0 + 2:                                        # el encendido sacude la imagen
        q8 = _rebana(q8, "enc%d%d" % (k, i), .05, 6, max(1, c // 4))
    big = cv2.resize(q8, (W, H), interpolation=cv2.INTER_LINEAR)
    if i >= t0:                                                 # estrellas: celdas azuladas que titilan, detrás de todo
        r = _rng("estrellas", k)
        est = np.zeros((int(math.ceil(H / float(c))), int(math.ceil(W / float(c))), 3), np.uint8)
        for a, b, d, e in r.rand(int(230 * W * H / (u * u * 1.78)), 4):
            br = (.30 + .70 * d) * (.74 + .26 * math.sin(i * .16 + e * 40)) * PE.clamp((i - t0 + 1) / 2.0)
            y_, x_ = int(a * est.shape[0]), int(b * est.shape[1])
            est[y_:y_ + (2 if e > .93 else 1), x_:x_ + (2 if e > .88 else 1)] = np.array((250, 196, 188), np.float32) * br
        est = cv2.resize(est, (est.shape[1] * c, est.shape[0] * c), interpolation=cv2.INTER_NEAREST)[:H, :W]
        libre = (cv2.resize(q8, (W, H), interpolation=cv2.INTER_NEAREST).max(2) < 30).astype(np.uint8)
        big = cv2.max(big, cv2.bitwise_and(est, est, mask=libre))
    out = matriz(big, c, umbral=.04, satura=.30, tope=.95, gana=1.05)
    out = _halo(out, big, .40, .028)
    # la frase: si texto2 empieza con texto, la primera parte no se mueve
    t1, t2 = s.get("texto", ""), s.get("texto2", s.get("texto", ""))
    ss = dict(s, negrita=s.get("negrita", True), listo=True, texto=t2 if (i >= t0 or t2.startswith(t1)) else t1, deriva=0.0)
    ss["pos"] = s.get("pos", (.665, .5) if not v else (.665, .47))
    ss["alinea"] = s.get("alinea", "izq")
    mk = _maqueta(ss, W, H, bold=ss["negrita"], ancho=None if s.get("pos") else (.58 if not v else .57))
    if q < .95:
        out, _ = _frase(ss, W, H, i, out, mk, luz=True, cursor=False, hasta=len(t1) if (i < t0 and t2.startswith(t1)) else len(mk["letras"]))
    # las nubes: frente de cúmulos que sube por delante de todo y se enfría hasta quedar claro como el papel
    qn = PE.clamp((i - (t0 + .60 * T)) / (.40 * T))
    if qn > 0 or i >= lleno:
        niv = float(np.interp(qn, (0, .23, .41, .59, .80, 1.0), (1.24, .93, .74, .54, .22, -.34)))
        frio = PE.clamp((i - (lleno - .10 * T)) / float(max(4, dur - lleno + .10 * T)))
        cie, al = _cielo(w, h, niv, 1.25 * (1 - _suave(0, .75, frio)), .15 + .40 * qn, s.get("semilla", 7), X / w, _suave(0, .8, frio))
        cie = np.clip(cie, 0, 255).astype(np.uint8)
        a8 = (al * 255).astype(np.uint8)
        B = cv2.resize(cie, (W, H), interpolation=cv2.INTER_CUBIC)
        A = cv2.resize(a8, (W, H), interpolation=cv2.INTER_LINEAR)
        mez = float(.78 * (1 - _suave(.70, 1.05, qn + frio * .4)))    # celdas a la vista mientras sube; al final, nube lisa
        if mez > .01:
            c2 = _celda(W, H, .0083)
            B = cv2.addWeighted(matriz(cv2.multiply(B, _gris(A), scale=1 / 255.0), c2, umbral=.05, satura=0, tope=1.0, gana=1.1), mez, B, 1 - mez, 0)
        if t0 <= i and qn < 1:                                  # el pie del chorro se mete en la nube encendiéndola, sin corte
            xw = np.exp(-((np.arange(W) / 4.0 - X) / (.050 * ug)) ** 2).astype(np.float32)[None]
            yw = _suave(.16, 0, np.abs(np.linspace(0, 1, H, dtype=np.float32)[:, None] - niv - .02))
            luz = (xw * yw * 150 * (1 - qn)).astype(np.uint8)
            B = cv2.add(B, cv2.merge([cv2.convertScaleAbs(luz, alpha=.25), cv2.convertScaleAbs(luz, alpha=.55), luz]))
            A = cv2.subtract(A, cv2.convertScaleAbs(luz, alpha=.75))
        out = cv2.add(cv2.multiply(out, _gris(cv2.bitwise_not(A)), scale=1 / 255.0), cv2.multiply(B, _gris(A), scale=1 / 255.0))
        if frio > 0:                                            # y termina exactamente en el cielo del que parte el papel
            out = cv2.addWeighted(out, float(1 - _suave(.2, .95, frio)), _nubes(W, H, s.get("semilla", 7)), float(_suave(.2, .95, frio)), 0)
    if i < s.get("destello", 0):
        return acabado(_negativo(out, "co%d" % k), .6, .2)
    return acabado(out, s.get("ca", .9), s.get("scan", .6))


# ----------------------------------------------------------------------------- POST
def post_matriz(frame, p, i, s, R):
    c = max(4, int(round(p["celda"] * PE.corto(R.W, R.H)))) if p.get("celda") else None
    f = matriz(frame, celda=c, gana=p.get("gana", 1.0), modo=p.get("modo", "cuadros"), tope=p.get("tope", .94), satura=p.get("satura", .35))
    mix = p.get("mix", 1.0)
    return f if mix >= 1 else cv2.addWeighted(f, mix, frame, 1 - mix, 0)


def post_acabado(frame, p, i, s, R):
    return acabado(frame, p.get("ca", 1.0), p.get("scan", 1.0))


SHOTS = {"tm_tecleo": tm_tecleo, "tm_golpe": tm_golpe, "tm_caja": tm_caja, "tm_pila": tm_pila, "tm_palabra": tm_palabra,
         "tm_rafaga": tm_rafaga, "tm_llama": tm_llama, "tm_anillo": tm_anillo, "tm_cohete": tm_cohete}
GFX = {}
TRANS = {}
POST = {"tm_matriz": post_matriz, "tm_acabado": post_acabado}
