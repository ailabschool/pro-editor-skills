"""gt_glitch_terminal: «glitch onírico con terminal» (referencia Instagram DfHtML4IP_9).

Pieza experimental casi monocroma: franja apaisada (1080x787) al centro de un cuadro vertical negro, estrobo de
4 Hz (8 cuadros de imagen / 7 de negro a 60 fps), paisajes sobreexpuestos o muy oscuros con fallas digitales,
columna de texto diminuto que se escribe (11.5 renglones/s) y se reinicia cada 2.875 s, etiquetas numéricas
sueltas, «plataforma» luminosa abajo a la derecha y un contorno arcoíris que se derrite.

Registra:
  SHOTS gt_escena   toda la pieza: letterbox vertical, estrobo por lista de eventos, fallas (bloques, barrido,
                    datamosh, aberración rosa/verde, halo, sobreexposición, negativo, umbral, tinte), texto terminal,
                    etiquetas, plataforma, contorno arcoíris derretido y destello de lente.
  SHOTS gt_cierre   cierre «Versión AI Lab School»: Montserrat sobre negro dentro de la franja, CTA de comentar y seguir.

Los tiempos van en cuadros del ORIGINAL (60 por segundo): la escena convierte con el fps del EDL, así que el mismo
EDL sirve a 30 o 60 fps. Todo en uint8 + OpenCV. Medidas: references/DfHtML4IP_9/analisis.md.
Usa el plano con "clean": true (el acabado lo hace la escena).
"""
import os, zlib
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

PE = globals().get("PE")   # lo inyecta el cargador

# ----------------------------------------------------------------------------- medidas del original (fracciones)
FRANJA = (0.2948, 0.7047)          # y0, y1 del cuadro (566..1353 de 1920)
TXT_X, TXT_Y = 0.5204, 0.1512      # columna: x en fracción del ancho; y en fracción del alto de la franja
TXT_PASO = 0.0075                  # interlínea / ancho del cuadro (8.1 px a 1080)
TXT_PX = 0.0068                    # cuerpo / ancho (7.3 px)
TXT_ANCHO = 0.145                  # ancho de la columna / ancho (155 px)
PAGINA = 172.5                     # cuadros@60 entre reinicios del texto (2.875 s)
RENGLONES_S = 11.5                 # renglones por segundo
PLAT = (0.522, 0.812, 0.928, 0.881)  # x0, y0, x1, y1 (x / ancho; y / alto de la franja)

_cache = {}

def _franja(s, W, H):
    """Franja (y0, y1) y unidad de medida u. Vertical: franja apaisada 1080x787 sobre negro (el original) y u = ancho.
    Horizontal: la franja llena el cuadro y u = alto x 1080/787, así texto, etiquetas y cierre conservan su tamaño
    relativo al alto de la franja. Cuadrado: franja centrada con la proporción del original."""
    f = PE.fmt(W, H) if PE else "v"
    if "franja" in s:
        fy0, fy1 = s["franja"]
    elif f == "h":
        fy0, fy1 = 0.0, 1.0
    elif f == "c":
        a = min(1.0, 787.0 / 1080.0 * W / H)
        fy0, fy1 = 0.5 - a / 2, 0.5 + a / 2
    else:
        fy0, fy1 = FRANJA
    Y0, Y1 = int(round(fy0 * H)), int(round(fy1 * H))
    u = W if f != "h" else min(W, int(round((Y1 - Y0) * 1080.0 / 787.0)))
    return Y0, Y1, u

def _rng(*k):
    return np.random.default_rng(zlib.crc32(repr(k).encode()))

def _fdir():
    return getattr(PE, "FONTS", os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "fonts"))

def _font(nombre, px):
    k = ("f", nombre, px)
    if k not in _cache:
        if nombre == "mono":
            f = ImageFont.truetype(os.path.join(_fdir(), "gt", "IBMPlexMono-Medium.ttf"), px)
        elif str(nombre).lower().endswith((".ttf", ".otf")):
            f = ImageFont.truetype(nombre if os.path.isabs(nombre) else os.path.join(_fdir(), nombre), px)
        else:                               # "sans": Inter (lo más cercano a la sans diminuta del original)
            f = ImageFont.truetype(os.path.join(_fdir(), "Inter-var.ttf"), px)
            try:
                f.set_variation_by_axes([14, 600])
            except Exception:
                pass
        _cache[k] = f
    return _cache[k]

# ----------------------------------------------------------------------------- imagen base
def _img(R, src, bw, bh):
    k = ("img", src, bw, bh)
    if k not in _cache:
        p = src if os.path.isabs(src) else os.path.join(R.base, src)
        im = cv2.imread(p, cv2.IMREAD_GRAYSCALE)
        if im is None:
            raise SystemExit("gt_escena: no puedo leer " + p)
        h, w = im.shape
        sc = max(bw / w, bh / h)
        im = cv2.resize(im, (int(np.ceil(w * sc)), int(np.ceil(h * sc))), interpolation=cv2.INTER_AREA)
        y0, x0 = (im.shape[0] - bh) // 2, (im.shape[1] - bw) // 2
        _cache[k] = np.ascontiguousarray(im[y0:y0 + bh, x0:x0 + bw])
    return _cache[k]

def _vineta(bw, bh, fuerza):
    k = ("vin", bw, bh, fuerza)
    if k not in _cache:
        y, x = np.mgrid[0:bh, 0:bw].astype(np.float32)
        d = np.sqrt(((x - bw / 2) / (bw / 2)) ** 2 + ((y - bh / 2) / (bh / 2)) ** 2) / 1.414
        _cache[k] = np.clip(255 * (1 - fuerza * d ** 2.2), 0, 255).astype(np.uint8)
    return _cache[k]

def _lut_expo(gan, piso, gamma):
    x = np.arange(256, dtype=np.float32) / 255
    return np.clip((x ** gamma * gan) * 255 + piso, 0, 255).astype(np.uint8)

def _lut_tinte(k):
    """Falso color en las altas: anillo menta (~170) y anillo rosa (~205), como los halos rosa/verde del original."""
    v = np.arange(256, dtype=np.float32)
    base = np.stack([v, v, v], 1)
    rosa = np.array([200, 150, 255], np.float32)      # BGR
    menta = np.array([215, 255, 160], np.float32)
    wr = np.exp(-((v - 212) / 12) ** 2)[:, None] * k * 0.8
    wm = np.exp(-((v - 178) / 10) ** 2)[:, None] * k * 0.8
    out = base * (1 - wr - wm) + rosa * wr + menta * wm
    return np.clip(out, 0, 255).astype(np.uint8).reshape(256, 1, 3)

# ----------------------------------------------------------------------------- fallas
def gt_aberracion(img, px):
    """Aberración rosa/verde: el verde se corre a un lado y rojo+azul al otro (px en total)."""
    if px <= 0:
        return img
    a = max(1, int(round(px / 2)))
    out = img.copy()
    out[:, a:, 1] = img[:, :-a, 1]
    out[:, :-a, 0] = img[:, a:, 0]
    out[:, :-a, 2] = img[:, a:, 2]
    return out

def gt_bloques(img, n, maxpx, rng, celda=16):
    """Desplazamiento de bloques: n rectángulos alineados a una retícula de 16 px corridos en horizontal."""
    h, w = img.shape[:2]
    out = img.copy()
    for _ in range(n):
        bh = celda * int(rng.integers(1, 5))
        bw = min(celda * int(rng.integers(4, 28)), w)     # en vistas chicas el bloque no puede ser más ancho que la franja
        y = celda * int(rng.integers(0, max(1, (h - bh) // celda)))
        x = celda * int(rng.integers(0, max(1, (w - bw) // celda)))
        dx = int(rng.integers(-maxpx, maxpx + 1))
        xs = int(np.clip(x + dx, 0, w - bw))
        out[y:y + bh, x:x + bw] = img[y:y + bh, xs:xs + bw]
    return out

def gt_barrido(img, fuerza, rng):
    """Barrido vertical (pixel drag): a partir de una fila al azar cada columna repite su valor hacia abajo."""
    h, w = img.shape[:2]
    out = img.copy()
    ncol = int(w * min(1.0, fuerza))
    cols = rng.choice(w, ncol, replace=False)
    y0 = (rng.random(ncol) ** 1.5 * h * 0.75).astype(np.int32)
    lar = (h * (0.15 + 0.85 * rng.random(ncol)) * fuerza).astype(np.int32) + 4
    for c, a, l in zip(cols, y0, lar):
        b = min(h, a + l)
        out[a:b, c] = img[a, c]
    return out

def gt_mosh(img, guia, amp, celda=16):
    """Datamosh barato: la imagen se desplaza con los «vectores» (gradiente por bloques) de otra imagen."""
    h, w = img.shape[:2]
    g = cv2.resize(guia, (w // celda, h // celda), interpolation=cv2.INTER_AREA).astype(np.float32)
    gx = cv2.Sobel(g, cv2.CV_32F, 1, 0, ksize=3)
    gy = cv2.Sobel(g, cv2.CV_32F, 0, 1, ksize=3)
    gx = cv2.resize(gx, (w, h), interpolation=cv2.INTER_NEAREST) * (amp / 255.0)
    gy = cv2.resize(gy, (w, h), interpolation=cv2.INTER_NEAREST) * (amp / 255.0)
    k = ("grid", w, h)
    if k not in _cache:
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        _cache[k] = (xx, yy)
    xx, yy = _cache[k]
    return cv2.remap(img, xx + gx, yy + gy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)

def gt_halo(img, k, sigma):
    """Halo: las altas luces desenfocadas se suman en pantalla (screen)."""
    if k <= 0:
        return img
    hi = cv2.subtract(img, np.full_like(img, 150))
    small = cv2.resize(hi, None, fx=0.25, fy=0.25, interpolation=cv2.INTER_AREA)
    small = cv2.GaussianBlur(small, (0, 0), sigma / 4)
    glow = cv2.resize(small, (img.shape[1], img.shape[0]), interpolation=cv2.INTER_LINEAR)
    return cv2.add(img, cv2.convertScaleAbs(glow, alpha=k * 2.4))

def gt_lineas(img, n, rng, brillo=200):
    """Líneas horizontales de ruido: tramos de 1–2 px de alto y 20–260 px de largo."""
    h, w = img.shape[:2]
    for _ in range(n):
        y = int(rng.integers(0, h - 2)); x = int(rng.integers(0, w - 30))
        l = int(rng.integers(20, 260)); v = int(brillo * (0.3 + 0.7 * rng.random()))
        hh = int(rng.integers(1, 3))
        img[y:y + hh, x:x + l] = cv2.add(img[y:y + hh, x:x + l], (v, v, v, 0))
    return img

# ----------------------------------------------------------------------------- contorno arcoíris y destello
def gt_contorno(bw, bh, p, q, rng):
    """Contorno luminoso arcoíris (forma de ojo) que se derrite. q = avance 0..1 dentro del evento."""
    cx, cy = p.get("x", 0.42) * bw, p.get("y", 0.42) * bh
    rx, ry = p.get("rx", 0.17) * bw, p.get("ry", 0.105) * bh
    ang = np.linspace(0, 2 * np.pi, 180, endpoint=False)
    rr = 1 + 0.10 * np.sin(3 * ang + 1.3) + 0.06 * np.sin(7 * ang + 0.4) + 0.5 * np.abs(np.cos(ang)) ** 6
    pts = np.stack([cx + rx * rr * np.cos(ang), cy + ry * rr * np.sin(ang) * (1 - 0.35 * np.abs(np.cos(ang)) ** 3)], 1)
    m = np.zeros((bh, bw), np.uint8)
    cv2.fillPoly(m, [pts.astype(np.int32)], 255)
    d0, d1 = p.get("derrite", [0, 0])
    der = d0 + (d1 - d0) * q
    if der > 0:                                   # derretido: cada columna escurre hacia abajo una distancia distinta
        k = ("melt", bw, p.get("seed", 0))
        if k not in _cache:
            r2 = _rng("melt", p.get("seed", 0))
            n = r2.random(bw // 12 + 2).astype(np.float32) ** 2.2
            _cache[k] = cv2.resize(n.reshape(1, -1), (bw, 1), interpolation=cv2.INTER_CUBIC)[0]
        xx, yy = _cache.setdefault(("grid", bw, bh), tuple(np.mgrid[0:bh, 0:bw].astype(np.float32)[::-1]))
        off = _cache[k][None, :] * der * bh * 0.30
        fall = np.clip((yy - cy + ry) / (ry * 2), 0, 1.6)
        m = cv2.remap(m, xx, yy - off * fall, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    borde = cv2.morphologyEx(m, cv2.MORPH_GRADIENT, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
    borde = cv2.GaussianBlur(borde, (0, 0), 4)
    borde = cv2.convertScaleAbs(borde, alpha=2.6)
    s = int(p.get("ab", 12))
    arco = np.zeros((bh, bw, 3), np.uint8)        # cada canal se corre distinto: el filo se abre en arcoíris
    arco[:, s:, 2] = borde[:, :-s]
    arco[:, :, 1] = borde
    arco[:, :-s, 0] = borde[:, s:]
    arco[: -(s // 2), :, 1] = cv2.max(arco[: -(s // 2), :, 1], borde[s // 2:, :] // 2)
    sat = p.get("sat", 0.0)
    if sat > 0:                                   # estado final: manchas de color saturado
        hsv = np.zeros((bh, bw, 3), np.uint8)
        xs = np.arange(bw, dtype=np.float32)
        hsv[..., 0] = ((xs / bw * 540 + 20 * np.sin(xs / 37)) % 180).astype(np.uint8)[None, :]
        hsv[..., 1] = 255
        hsv[..., 2] = cv2.GaussianBlur(cv2.max(borde, m // 2), (0, 0), 6)
        col = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)
        arco = cv2.addWeighted(arco, 1 - sat, col, sat * 1.6, 0)
    lleno = cv2.GaussianBlur(m, (0, 0), 3)
    resplandor = cv2.GaussianBlur(cv2.resize(m, (bw // 8, bh // 8)), (0, 0), 6)
    resplandor = cv2.resize(resplandor, (bw, bh), interpolation=cv2.INTER_LINEAR)
    return arco, lleno, resplandor

def gt_destello(bw, bh, p, q):
    """Destello de lente: arco horizontal cálido sobre negro que crece."""
    f = np.zeros((bh, bw, 3), np.uint8)
    cx, cy = int(p.get("x", 0.5) * bw), int(p.get("y", 0.45) * bh)
    a = int(bw * (0.2 + 0.2 * q))
    cv2.ellipse(f, (cx, cy + a // 8), (a, a // 8), 0, 185, 355, (200, 225, 255), 5, cv2.LINE_AA)
    f = cv2.add(cv2.GaussianBlur(f, (0, 0), 3), cv2.GaussianBlur(f, (0, 0), 22))
    f = cv2.convertScaleAbs(f, alpha=2.2)
    cv2.circle(f, (int(bw * 0.44), int(bh * 0.86)), 9, (255, 255, 255), 3, cv2.LINE_AA)
    br = p.get("bruma", 0)
    if br:                                            # bruma: el destello levanta el negro alrededor
        vin = _vineta(bw, bh, 0.9)
        f = cv2.add(f, cv2.merge([cv2.convertScaleAbs(vin, alpha=br * 1.6 / 255.0)] * 3))
    return f

# ----------------------------------------------------------------------------- texto, etiquetas, plataforma
def _por_pagina(cfg, tref):
    """"paginas": [{...}, ...] en texto o plataforma: cambia de lugar cada vez que el texto se reinicia (2.875 s)."""
    if cfg and cfg.get("paginas"):
        return dict(cfg, **cfg["paginas"][int(tref // PAGINA) % len(cfg["paginas"])])
    return cfg

def _capa_texto(lineas, n, parcial, bw, cfg):
    """Capa L (alfa) y máscara de acento con los primeros n renglones (el último, parcial 0..1)."""
    px = max(6, int(round(cfg.get("px", TXT_PX) * bw)))
    paso = cfg.get("paso", TXT_PASO) * bw
    f = _font(cfg.get("fuente", "sans"), px)
    ancho = int(cfg.get("ancho", TXT_ANCHO) * bw) + 40
    alto = int(paso * (cfg.get("renglones", 34) + 2))
    im = Image.new("L", (ancho, alto), 0); ac = Image.new("L", (ancho, alto), 0)
    d, da = ImageDraw.Draw(im), ImageDraw.Draw(ac)
    for j in range(min(n, len(lineas))):
        t = lineas[j]
        acento = t.startswith("*")
        if acento:
            t = t[1:]
        if j == n - 1:
            t = t[: max(1, int(len(t) * parcial))]
        d.text((0, j * paso), t, font=f, fill=255)
        if acento:
            da.text((0, j * paso), t, font=f, fill=255)
    return np.asarray(im), np.asarray(ac)

def _texto(band, tref, bw, bh, cfg, lineas, u=None):
    u = u or bw
    pag_len = cfg.get("pagina", PAGINA)
    pag = int(tref // pag_len)
    tp = (tref - pag * pag_len) / 60.0
    por_pag = cfg.get("renglones", 34)
    n_f = cfg.get("inicio", 2) + tp * cfg.get("renglones_s", RENGLONES_S)
    n = int(min(por_pag, n_f)) + 1
    parcial = n_f - int(n_f) if n_f < por_pag else 1.0
    ini = (pag * por_pag) % max(1, len(lineas))
    ls = [lineas[(ini + j) % len(lineas)] for j in range(por_pag + 1)]
    k = ("txt", id(lineas), pag, n, int(parcial * 4), u)
    if k not in _cache:
        if len([c for c in _cache if c[0] == "txt"]) > 40:
            for c in [c for c in _cache if c[0] == "txt"]:
                del _cache[c]
        _cache[k] = _capa_texto(ls, n, parcial, u, cfg)
    a, ac = _cache[k]
    x0 = int(cfg.get("x", TXT_X) * bw); y0 = int(cfg.get("y", TXT_Y) * bh)
    h = min(a.shape[0], bh - y0); w = min(a.shape[1], bw - x0)
    roi = band[y0:y0 + h, x0:x0 + w]
    al = a[:h, :w]
    k_b = cfg.get("brillo", 0.86)
    lum = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
    al3 = cv2.merge([al, al, al])
    al3 = cv2.convertScaleAbs(al3, alpha=k_b)
    claro = cv2.subtract(roi, cv2.convertScaleAbs(al3, alpha=0.75))    # sobre blanco el texto oscurece (gris)
    oscuro = cv2.add(roi, al3)                                         # sobre oscuro suma (blanco)
    m = (lum > 165)[..., None]
    out = np.where(m, claro, oscuro)
    acento = cfg.get("acento")
    if acento:
        col = np.array(PE.hex2bgr(acento), np.float32) / 255
        am = ac[:h, :w]
        sel = am > 40
        if sel.any():
            base = np.where(m, claro, roi)
            tint = (am[..., None].astype(np.float32) * col[None, None, :] * 1.0)
            out2 = np.clip(base.astype(np.float32) * (1 - am[..., None] / 255.0) + tint, 0, 255).astype(np.uint8)
            out = np.where(sel[..., None], out2, out)
    band[y0:y0 + h, x0:x0 + w] = out

def _etiquetas(band, ciclo, bw, bh, cfg, semilla, u=None):
    u = u or bw
    rng = _rng("et", semilla, ciclo)
    niveles = cfg.get("niveles", [0, 0, 0, 5, 10, 18, 30, 42])
    n = int(niveles[int(rng.integers(0, len(niveles)))])
    if n == 0:
        return
    f = _font(cfg.get("fuente", "sans"), max(6, int(round(cfg.get("px", 0.0065) * u))))
    im = Image.new("L", (bw, bh), 0); d = ImageDraw.Draw(im)
    for _ in range(n):
        x = int(rng.random() * bw * 0.96); y = int(rng.random() * bh * 0.92)
        t = "%.2f / %.2f" % (rng.random() * 900 + 20, rng.random() * 900 + 20)
        if rng.random() < 0.25:
            t = t[: int(rng.integers(3, len(t)))]
        d.text((x, y), t, font=f, fill=int(45 + 120 * rng.random() ** 2))
        if rng.random() < 0.12:                          # rayita horizontal de ruido junto a la etiqueta
            d.line([(x, y + 12), (x + int(rng.integers(20, 140)), y + 12)], fill=90, width=1)
    a = np.asarray(im)
    lum = cv2.cvtColor(band, cv2.COLOR_BGR2GRAY)
    a3 = cv2.merge([a, a, a])
    band[:] = np.where((lum > 165)[..., None], cv2.subtract(band, a3 // 2), cv2.add(band, a3))

def _plataforma(band, ciclo, bw, bh, cfg, semilla, encendida, u=None):
    rng = _rng("pl", semilla, ciclo)
    x0, y0, x1, y1 = [cfg.get(k, v) for k, v in zip(("x0", "y0", "x1", "y1"), PLAT)]
    X0, X1 = int(x0 * bw), int(x1 * bw); Y0, Y1 = int(y0 * bh), int(y1 * bh)
    if u and u != bw:                                     # franja a cuadro completo: la losa conserva su largo relativo al alto
        X1 = min(bw - 8, X0 + int((x1 - x0) * u))
    w = X1 - X0; h = Y1 - Y0
    losa = int(h * 0.52)                                  # la losa ocupa la mitad baja; el «relieve» la mitad alta
    modo = cfg.get("modo") or ("linea" if rng.random() < 0.08 else "relieve")
    pad = 30
    lay = np.zeros((h + 2 * pad, w + 2 * pad), np.uint8)
    if modo == "linea":
        lay[pad + h - 5:pad + h, pad + w // 5:pad + w - w // 8] = 235
    else:
        xs = np.arange(w, dtype=np.float32)
        perfil = np.zeros(w, np.float32)
        for _ in range(int(rng.integers(2, 5))):
            c, s, a = rng.random() * w, w * (0.04 + 0.16 * rng.random()), rng.random()
            perfil += a * np.exp(-((xs - c) / s) ** 2)
        perfil += 0.06 * rng.random(w).astype(np.float32)
        perfil = np.clip(perfil / max(1e-3, perfil.max()), 0, 1) * (h - losa) * (0.55 + 0.45 * rng.random())
        yy = np.arange(h, dtype=np.float32)[:, None]
        cuerpo = (yy >= (h - losa - perfil)[None, :])
        lay[pad:pad + h, pad:pad + w] = np.where(cuerpo, 245, 0).astype(np.uint8)
        tex = (150 + 100 * rng.random((h, 1))).astype(np.uint8)       # rayado horizontal (líneas de barrido)
        tex[::2] = 250
        lay[pad:pad + h, pad:pad + w] = cv2.min(lay[pad:pad + h, pad:pad + w], np.repeat(tex, w, 1))
        for _ in range(int(rng.integers(0, 4))):                        # cortes horizontales corridos
            y = int(rng.integers(0, h - 3)); dx = int(rng.integers(-18, 19))
            lay[pad + y:pad + y + 2] = np.roll(lay[pad + y:pad + y + 2], dx, 1)
    glow = cv2.GaussianBlur(lay, (0, 0), 9)
    tintes = cfg.get("tintes", ["#f4f7f6", "#e6f1ef", "#f3e9eb", "#ffffff"])   # casi neutros: en negro la plataforma mide saturación ~0
    col = np.array(PE.hex2bgr(tintes[int(rng.integers(0, len(tintes)))]), np.float32) / 255
    k = cfg.get("brillo", 1.0) * (1.0 if encendida else 0.92)
    capa = cv2.max(lay, cv2.convertScaleAbs(glow, alpha=0.55)).astype(np.float32) * k
    capa3 = np.clip(capa[..., None] * col[None, None, :], 0, 255).astype(np.uint8)
    ya, yb = max(0, Y0 - pad), min(bh, Y1 + pad); xa, xb = max(0, X0 - pad), min(bw, X1 + pad)
    sub = capa3[ya - (Y0 - pad):yb - (Y0 - pad), xa - (X0 - pad):xb - (X0 - pad)]
    roi = band[ya:yb, xa:xb]
    if encendida:                                         # sobre imagen: la losa se ve con filo rosa (aberración)
        sub = gt_aberracion(sub, 3)
        band[ya:yb, xa:xb] = cv2.max(roi, sub)
    else:
        band[ya:yb, xa:xb] = cv2.add(roi, sub)

# ----------------------------------------------------------------------------- un evento (imagen con fallas)
def _evento(R, s, e, idx, bw, bh):
    k = ("ev", id(s), idx, bw)
    if k in _cache:
        return _cache[k]
    for c in [c for c in _cache if c[0] == "ev" and (c[1] != id(s) or abs(c[2] - idx) > 3)]:
        del _cache[c]
    rng = _rng("ev", s.get("semilla", 0), idx)
    tipo = e.get("tipo", "imagen")
    if tipo == "blanco":
        out = np.full((bh, bw, 3), e.get("nivel", 244), np.uint8)
    elif tipo == "destello":
        out = None
    elif tipo == "contorno":
        out = None
    else:
        g = _img(R, e["src"], bw, bh)
        if e.get("espejo"):
            g = g[:, ::-1]
        if e.get("mosh"):
            g = gt_mosh(g, _img(R, e["mosh"]["src"], bw, bh), e["mosh"].get("amp", 300))
        if e.get("desenfoque"):
            g = cv2.GaussianBlur(g, (0, 0), e["desenfoque"])
        ex = e.get("expo", {})
        g = cv2.LUT(g, _lut_expo(ex.get("gan", 1.0), ex.get("piso", 0), ex.get("gamma", 1.0)))
        if e.get("neg"):
            g = 255 - g
        if e.get("umbral") is not None:
            g = np.where(g > e["umbral"], 250, 0).astype(np.uint8)
        if e.get("barrido"):
            g = gt_barrido(g, e["barrido"], rng)
        if e.get("tinte"):
            out = cv2.LUT(cv2.merge([g, g, g]), _lut_tinte(e["tinte"]))
        else:
            out = cv2.merge([g, g, g])
        if e.get("color"):                                  # velo de color tenue (el original casi nunca pasa de 5 % de saturación)
            c = np.array(PE.hex2bgr(e["color"][0]), np.float32)
            a = e["color"][1]
            out = cv2.addWeighted(out, 1 - a, np.full_like(out, c.astype(np.uint8)), a, 0)
        if e.get("bloques"):
            out = gt_bloques(out, e["bloques"][0], e["bloques"][1], rng)
        out = gt_halo(out, e.get("halo", 0.5), e.get("halo_sigma", 28))
        out = gt_aberracion(out, e.get("ab", 8))
        v = e.get("vineta", 0.55)
        if v:
            vin = _vineta(bw, bh, v)
            out = cv2.multiply(out, cv2.merge([vin, vin, vin]), scale=1 / 255.0)
        if e.get("lineas"):
            out = gt_lineas(out, e["lineas"], rng)
        out = cv2.GaussianBlur(out, (0, 0), e.get("suave", 0.7))
    _cache[k] = out
    return out

def gt_escena(R, s, i, k):
    W, H, fps = R.W, R.H, R.fps
    f = np.zeros((H, W, 3), np.uint8)
    Y0, Y1, u = _franja(s, W, H)
    bw, bh = W, Y1 - Y0
    tl = i / fps * 60.0 + 0.01                       # cuadro local en la escala del original (60 fps); a 30 fps toma los pares, igual que ffmpeg fps=30
    tref = s.get("t0", 0) + tl                       # cuadro absoluto del original (fase del texto)
    semilla = s.get("semilla", 0)
    evs = s.get("eventos", [])
    idx = -1
    for j, e in enumerate(evs):
        if e["a"] <= tl < e["b"]:
            idx = j
            break
    ciclo = int((tref - 4) // 15)
    band = np.zeros((bh, bw, 3), np.uint8)
    encendida = idx >= 0
    if encendida:
        e = evs[idx]
        q = (tl - e["a"]) / max(1e-6, e["b"] - e["a"])
        tipo = e.get("tipo", "imagen")
        if tipo == "destello":
            band = gt_destello(bw, bh, e, q)
        elif tipo == "contorno":
            if e.get("src"):
                e2 = dict(e); e2["tipo"] = "imagen"
                band = _evento(R, s, e2, idx, bw, bh).copy()
            arco, lleno, resp = gt_contorno(bw, bh, e, q, None)
            kk = e.get("resplandor", 0.9)
            band = cv2.add(band, cv2.merge([cv2.convertScaleAbs(resp, alpha=kk)] * 3))
            band = cv2.add(band, cv2.merge([cv2.convertScaleAbs(lleno, alpha=e.get("lleno", 0.8))] * 3))
            band = cv2.add(band, arco)
        else:
            band = _evento(R, s, e, idx, bw, bh).copy()
            dr = e.get("deriva", 0)                  # deriva lenta dentro del destello (px por cuadro@60)
            if dr:
                band = np.roll(band, int(dr * (tl - e["a"])), 1)
        rj = _rng("j", semilla, int(tl))
        if s.get("tiron", 0.25) > rj.random():       # tirón: una banda de filas se corre unos px (cambia por cuadro)
            y = int(rj.integers(0, bh - 40)); hh = int(rj.integers(6, 40))
            band[y:y + hh] = np.roll(band[y:y + hh], int(rj.integers(-30, 31)), 1)
    else:
        nl = s.get("lineas_negro", 5)
        if nl:
            gt_lineas(band, int(_rng("ln", semilla, ciclo).integers(0, nl + 1)), _rng("ln2", semilla, ciclo), brillo=70)
    pc = _por_pagina(s.get("plataforma", {}), tref)
    if pc is not None and not pc.get("oculta"):
        _plataforma(band, ciclo, bw, bh, pc, semilla, encendida, u)
    ec = s.get("etiquetas", {})
    if ec is not None:
        _etiquetas(band, ciclo, bw, bh, ec, semilla, u)
    tc = _por_pagina(s.get("texto", {}), tref)
    if tc is not None and s.get("lineas"):
        _texto(band, tref, bw, bh, tc, s["lineas"], u)
    gr = s.get("grano", 5)
    if gr:
        k2 = ("grano", bw, bh)
        if k2 not in _cache:
            _cache[k2] = _rng("grano").integers(0, 256, (bh + 64, bw + 64), dtype=np.uint8)
        rj = _rng("g", int(tl))
        oy, ox = int(rj.integers(0, 64)), int(rj.integers(0, 64))
        n = _cache[k2][oy:oy + bh, ox:ox + bw]
        n3 = cv2.merge([n, n, n])
        band = cv2.subtract(cv2.add(band, cv2.convertScaleAbs(n3, alpha=gr / 255.0)), np.full_like(band, gr // 2))
    f[Y0:Y1] = band
    return f

# ----------------------------------------------------------------------------- cierre «Versión AI Lab School»
def gt_cierre(R, s, i, k):
    W, H = R.W, R.H
    f = np.zeros((H, W, 3), np.uint8)
    Y0, Y1, u = _franja(s, W, H)
    bh = Y1 - Y0
    band = np.zeros((bh, W, 3), np.uint8)
    t = i / R.fps
    y = bh * s.get("y", 0.30)
    for j, (txt, peso, tam, color) in enumerate(s.get("lineas", [])):
        ap = s.get("entra", 0.0) + j * s.get("escalon", 0.2)
        px = int(tam * u)
        if t >= ap:
            rgba = PE.text_rgba(txt, px, weight=peso, color=color, tracking=-0.01)
            PE.blit(band, rgba, W / 2, y + px * 0.5)
        y += px * 1.28
    q = t - s.get("entra", 0.0)
    if 0 <= q < 0.2:                                  # entra con la misma aberración y bloques de la pieza
        band = gt_aberracion(gt_bloques(band, 6, 60, _rng("c", i)), int(18 * (1 - q / 0.2)) + 2)
    pc = s.get("plataforma", {})
    if pc is not None:
        _plataforma(band, int(t * 4), W, bh, pc, s.get("semilla", 0), False, u)
    f[Y0:Y1] = band
    return f

SHOTS = {"gt_escena": gt_escena, "gt_cierre": gt_cierre}
GFX = {}
TRANS = {}
POST = {}
