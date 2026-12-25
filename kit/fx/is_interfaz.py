"""is_interfaz: interfaces y pantallas simuladas (skill general `interfaz-simulada-recorrido`).

13 técnicas para enseñar un producto, un proceso o un antes/después con pantallas dibujadas por código (ninguna copia
una aplicación real: ventanas, pistas, deslizadores, iconos y cursores son genéricos). Todo en fracción del lado corto:
16:9, 9:16 y 1:1, con disposición propia en vertical (no es la horizontal reescalada).

SHOTS  is_recorrido   interfaz propia con cámara que sigue lo que se teclea, cursor, inclinación 3D, foco selectivo y retroceso
                      final; con "pasos" hace los tres acercamientos (subir, escribir, confirmar)
       is_control     deslizadores que un cursor arrastra y el resultado cambia en la misma toma
       is_editor      editor genérico: pistas que se acumulan (miniaturas, forma de onda, textos), cabezal fijo, herramientas,
                      mano de pixeles y avisos, desde una lista de pasos
       is_curva       curva de ajuste con histograma cuyos puntos se mueven mientras la imagen cambia con ella
       is_mascara     ventana con borde y tiradores que se arrastra, crece y gira sobre el antes/después de un plano
       is_ventanas    cursor, clic y enjambre de ventanas con profundidad que se vuelven error; ráfaga de código
       is_diagrama    ventana que se abre en iris rectangular, cajas con icono, conectores con flecha y línea que hierve
       is_trama       capturas propias ampliadas con trama de puntos, inclinación, paneo a saltos, cursor y una palabra por golpe
       is_entrar      un dispositivo dibujado en 3D se abre, se enciende y la cámara entra en su pantalla hasta llenar el cuadro
       is_tutorial    visor arriba, pregunta-título al inicio y panel de proceso abajo (el mismo clip abre y cierra)
       is_led         macro de pantalla LED: subpíxeles sobre manchas que fluyen, palabras que cambian y colapso a una franja
TRANS  is_scroll (desplazamiento vertical rápido) · is_zoom (disolvencia con acercamiento) · is_clic (iris desde el clic) · is_latigo (látigo lateral)
"""
import os, math
import numpy as np, cv2

PE = globals().get("PE")
_c, _peso = {}, [0]
CLARO = {"fondo": "#e6e4de", "panel": "#ffffff", "borde": "#dcdad3", "tinta": "#17161a", "tenue": "#6f6d76", "acento": "#ff5b35"}
OSCURO = {"fondo": "#121215", "panel": "#1e1e23", "borde": "#33333b", "tinta": "#f4f2ee", "tenue": "#9a98a4", "acento": "#ff6a42"}


# ----------------------------------------------------------------------------- base: caché, color, máscaras, texto
def _memo(key, fn, tope=240 * 2 ** 20):
    """Caché con tope de memoria (se va lo más viejo)."""
    if key in _c:
        return _c[key]
    v = fn()
    _c[key] = v
    _peso[0] += _nb(v)
    while _peso[0] > tope and len(_c) > 1:
        _peso[0] -= _nb(_c.pop(next(iter(_c))))
    return v


def _nb(v):
    return v.nbytes if isinstance(v, np.ndarray) else (sum(_nb(x) for x in v) if isinstance(v, (list, tuple)) else 64)


def _rng(*k):
    return np.random.RandomState(PE.hash_estable("|".join(str(x) for x in k)) % (2 ** 31))


def _tema(s, oscuro=False):
    t = dict(OSCURO if s.get("tema", "oscuro" if oscuro else "claro") == "oscuro" else CLARO)
    t.update({k: v for k, v in s.items() if k in t and isinstance(v, str) and v.startswith("#")})
    return {k: PE.hex2bgr(v) for k, v in t.items()}, t


def _hx(bgr):
    return "#%02x%02x%02x" % tuple(int(max(0, min(255, c))) for c in (bgr[2], bgr[1], bgr[0]))


def _mz(a, b, t):
    return tuple(int(round(x * (1 - t) + y * t)) for x, y in zip(a, b))


def _luma(bgr):
    return (.114 * bgr[0] + .587 * bgr[1] + .299 * bgr[2]) / 255.0


def _sobre(bgr):
    """Tinta que se lee encima de un color."""
    return "#16130f" if _luma(bgr) > .52 else "#ffffff"


def _mrr(w, h, r):
    """Máscara float 0..1 de un rectángulo redondeado con borde suave."""
    w, h = int(max(1, w)), int(max(1, h))
    r = int(max(0, min(r, w / 2, h / 2)))

    def hace():
        m = np.ones((h, w), np.float32)
        if r > 0:
            g = np.arange(r, dtype=np.float32) + .5
            q = np.clip(r - np.hypot(r - g[None, :], r - g[:, None]) + .5, 0, 1)
            m[:r, :r] = q; m[:r, w - r:] = q[:, ::-1]; m[h - r:, :r] = q[::-1]; m[h - r:, w - r:] = q[::-1, ::-1]
        return m
    return _memo(("mrr", w, h, r), hace)


def _mezcla(roi, src, m8):
    """roi ← src con máscara uint8 (h, w); src es imagen o color. Todo en enteros: mucho más rápido que en flotante."""
    m3 = cv2.merge([m8, m8, m8])
    if isinstance(src, np.ndarray):
        enc = cv2.multiply(src if src.dtype == np.uint8 else np.clip(src, 0, 255).astype(np.uint8), m3, scale=1 / 255.0)
    else:
        enc = cv2.merge([cv2.convertScaleAbs(m8, alpha=c / 255.0) for c in src])
    roi[:] = cv2.add(cv2.multiply(roi, 255 - m3, scale=1 / 255.0), enc)


def _pon(im, x, y, m, col, a=1.0):
    """Mezcla col (color BGR o imagen BGR del tamaño de m) sobre im con la máscara float m, desde (x, y)."""
    if a <= 0:
        return
    H, W = im.shape[:2]
    x, y = int(round(x)), int(round(y))
    h, w = m.shape[:2]
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if x1 <= x0 or y1 <= y0:
        return
    mm = m[y0 - y:y1 - y, x0 - x:x1 - x]
    mm = cv2.convertScaleAbs(mm[..., 0] if mm.ndim == 3 else mm, alpha=255.0 * a)
    _mezcla(im[y0:y1, x0:x1], col[y0 - y:y1 - y, x0 - x:x1 - x] if isinstance(col, np.ndarray) and col.ndim == 3 else col, mm)


def _sprite(im, rgba, cx, cy, a=1.0, esc=1.0):
    """Pega un BGRA centrado (rápido)."""
    if abs(esc - 1) > 1e-3:
        rgba = cv2.resize(rgba, None, fx=esc, fy=esc, interpolation=cv2.INTER_AREA if esc < 1 else cv2.INTER_LINEAR)
    h, w = rgba.shape[:2]
    H, W = im.shape[:2]
    x, y = int(round(cx - w / 2.0)), int(round(cy - h / 2.0))
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if x1 <= x0 or y1 <= y0 or a <= 0:
        return
    s = rgba[y0 - y:y1 - y, x0 - x:x1 - x]
    _mezcla(im[y0:y1, x0:x1], s[..., :3], cv2.convertScaleAbs(s[..., 3], alpha=a) if a < 1 else s[..., 3])


def _sombra(im, x0, y0, x1, y1, r, sig, a=.35, dy=None, col=(0, 0, 0)):
    """Sombra suave de una tarjeta (se calcula chica y se amplía)."""
    w, h, sig = int(x1 - x0), int(y1 - y0), max(1.0, sig)
    if w < 2 or h < 2:
        return
    dy = sig * .55 if dy is None else dy
    p = int(sig * 2.6)
    q = max(1, int(sig / 3))

    def hace():
        sm = np.zeros(((h + 2 * p) // q + 1, (w + 2 * p) // q + 1), np.float32)
        cv2.rectangle(sm, (p // q, p // q), ((p + w) // q, (p + h) // q), 1.0, -1)
        return cv2.resize(cv2.GaussianBlur(sm, (0, 0), sig / q), (w + 2 * p, h + 2 * p), interpolation=cv2.INTER_LINEAR)
    m = _memo(("som", w // 2 * 2, h // 2 * 2, int(sig * 2)), hace)
    _pon(im, x0 - p, y0 - p + dy, m, col, a)


def _caja(im, x0, y0, x1, y1, r, col, a=1.0, borde=None, gro=0, sombra=0.0, sig=None):
    """Tarjeta redondeada: sombra, borde y relleno (color, o par de colores para degradado vertical)."""
    x0, y0, x1, y1 = int(round(x0)), int(round(y0)), int(round(x1)), int(round(y1))
    w, h = x1 - x0, y1 - y0
    if w < 2 or h < 2:
        return
    if sombra:
        _sombra(im, x0, y0, x1, y1, r, sig or max(4, r * 1.6), sombra * a)
    gro = int(round(gro)) if gro else 0
    if borde is not None and gro > 0:
        if col is None:                                      # solo el contorno
            m = _mrr(w, h, r).copy()
            m[gro:h - gro, gro:w - gro] -= _mrr(w - 2 * gro, h - 2 * gro, r - gro)
            _pon(im, x0, y0, np.clip(m, 0, 1), borde, a)
            return
        _pon(im, x0, y0, _mrr(w, h, r), borde, a)
        x0, y0, w, h, r = x0 + gro, y0 + gro, w - 2 * gro, h - 2 * gro, r - gro
    if isinstance(col, list):                                # degradado de arriba abajo
        t = np.linspace(0, 1, h, dtype=np.float32)[:, None, None]
        col = np.broadcast_to(np.array(col[0], np.float32) * (1 - t) + np.array(col[1], np.float32) * t, (h, w, 3))
    _pon(im, x0, y0, _mrr(w, h, r), col, a)


def _foto(im, src, x0, y0, x1, y1, r, a=1.0):
    """Imagen BGR recortada para cubrir la caja, con esquinas redondeadas."""
    w, h = int(round(x1)) - int(round(x0)), int(round(y1)) - int(round(y0))
    if w < 2 or h < 2:
        return
    if src.shape[0] != h or src.shape[1] != w:
        k = max(w / float(src.shape[1]), h / float(src.shape[0]))
        b = cv2.resize(src, (max(w, int(round(src.shape[1] * k))), max(h, int(round(src.shape[0] * k)))), interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC)
        oy, ox = (b.shape[0] - h) // 2, (b.shape[1] - w) // 2
        src = b[oy:oy + h, ox:ox + w]
    _pon(im, x0, y0, _mrr(w, h, r), src, a)


def _cap(w, px):
    """(alto de mayúscula, ascendente) de una fuente, para centrar por la óptica y no por la caja."""
    f = PE.font(w, int(px))
    b = f.getbbox("H")
    return b[3] - b[1], f.getmetrics()[0]


def _tx(im, t, x, y, px, w="Inter-Medium", col="#ffffff", tr=-0.01, maxw=None, an="l", a=1.0, esc=1.0, base=False, glow=0.0):
    """Escribe t en im. y = centro óptico de las mayúsculas (o línea base si base=True). Devuelve el ancho en px."""
    px = max(7, int(round(px)))
    if t is None or t == "":
        return 0
    rg = PE.text_rgba(str(t), px, w, col, tr, 0.0, glow)
    pad = int(glow * px * 3) + 4
    cap, asc = _cap(w, px)
    k = min(1.0, maxw / float(rg.shape[1] - 2 * pad)) if maxw else 1.0
    k *= esc
    if abs(k - 1) > 1e-3:
        rg = cv2.resize(rg, (max(1, int(rg.shape[1] * k)), max(1, int(rg.shape[0] * k))), interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_LINEAR)
    an_ = rg.shape[1] - 2 * pad * k
    xb = {"l": x, "c": x - an_ / 2, "r": x - an_}[an] - pad * k
    yb = y - (pad + asc) * k if base else y - (pad + asc - cap / 2.0) * k
    PE.blit(im, rg, xb + rg.shape[1] / 2.0, yb + rg.shape[0] / 2.0, a)
    return an_


def _anc(t, px, w="Inter-Medium", tr=-0.01):
    f = PE.font(w, max(7, int(round(px))))
    return sum(f.getlength(ch) for ch in t) + tr * px * max(0, len(t) - 1)


def _parte(t, px, w, maxw, tr=-0.01):
    """Renglones que caben en maxw (por palabras)."""
    out, cur = [], ""
    for p in str(t).split():
        n = (cur + " " + p).strip()
        if cur and _anc(n, px, w, tr) > maxw:
            out.append(cur); cur = p
        else:
            cur = n
    return out + [cur] if cur else out


ICO = {
    "inicio": [("l", [(3, 11), (12, 3.5), (21, 11)]), ("l", [(5.5, 9.5), (5.5, 20), (18.5, 20), (18.5, 9.5)]), ("l", [(10, 20), (10, 14), (14, 14), (14, 20)])],
    "carpeta": [("l", [(3, 18.5), (3, 5.5), (9.5, 5.5), (12, 8.5), (21, 8.5), (21, 18.5), (3, 18.5)])],
    "reticula": [("r", 3.5, 3.5, 10, 10), ("r", 14, 3.5, 20.5, 10), ("r", 3.5, 14, 10, 20.5), ("r", 14, 14, 20.5, 20.5)],
    "equipo": [("a", 9, 8, 3.7, 0, 360), ("a", 9, 20.5, 6.3, 180, 360), ("a", 17.3, 9, 2.6, 0, 360), ("a", 17.3, 19.5, 4.4, 220, 360)],
    "ajustes": [("l", [(3, 7), (21, 7)]), ("d", 9, 7, 3), ("l", [(3, 17), (21, 17)]), ("d", 15.5, 17, 3)],
    "subir": [("l", [(12, 16), (12, 4)]), ("l", [(7, 9), (12, 4), (17, 9)]), ("l", [(4, 15), (4, 20), (20, 20), (20, 15)])],
    "chispa": [("f", [(11, 2.5), (13, 9), (19.5, 11), (13, 13), (11, 19.5), (9, 13), (2.5, 11), (9, 9)]), ("f", [(19, 15.5), (19.9, 18.1), (22.5, 19), (19.9, 19.9), (19, 22.5), (18.1, 19.9), (15.5, 19), (18.1, 18.1)])],
    "visto": [("l", [(5, 12.5), (10, 17.5), (19.5, 7)])],
    "cruz": [("l", [(6, 6), (18, 18)]), ("l", [(18, 6), (6, 18)])],
    "mas": [("l", [(12, 5), (12, 19)]), ("l", [(5, 12), (19, 12)])],
    "lupa": [("a", 10.5, 10.5, 6.5, 0, 360), ("l", [(15.4, 15.4), (21, 21)])],
    "campana": [("l", [(5, 17), (6.5, 14.5), (6.5, 10)]), ("a", 12, 9.5, 5.5, 180, 360), ("l", [(17.5, 10), (17.5, 14.5), (19, 17), (5, 17)]), ("a", 12, 18.3, 2.3, 20, 160)],
    "tijeras": [("a", 6.3, 6.5, 2.8, 0, 360), ("a", 6.3, 17.5, 2.8, 0, 360), ("l", [(8.6, 8.2), (20, 17.5)]), ("l", [(8.6, 15.8), (20, 6.5)])],
    "texto": [("l", [(5, 7.5), (5, 5), (19, 5), (19, 7.5)]), ("l", [(12, 5), (12, 19)]), ("l", [(9, 19), (15, 19)])],
    "nota": [("d", 7.5, 17.5, 3), ("d", 17, 15.5, 3), ("l", [(9.7, 17.5), (9.7, 6.5), (19.2, 4.5), (19.2, 15.5)])],
    "capas": [("l", [(12, 3.5), (21, 8.5), (12, 13.5), (3, 8.5), (12, 3.5)]), ("l", [(3, 13), (12, 18), (21, 13)])],
    "volumen": [("f", [(3.5, 9.5), (7, 9.5), (12, 5), (12, 19), (7, 14.5), (3.5, 14.5)]), ("a", 12.5, 12, 4, -50, 50), ("a", 12.5, 12, 8, -50, 50)],
    "micro": [("r", 9, 3, 15, 13.5), ("a", 12, 11.5, 6.3, 10, 170), ("l", [(12, 18), (12, 21)])],
    "imagen": [("r", 3, 4.5, 21, 19.5), ("a", 8.5, 9.5, 1.7, 0, 360), ("l", [(4, 18), (10, 13), (13.5, 16), (17, 12), (20.5, 15.5)])],
    "play": [("f", [(7.5, 4.5), (19.5, 12), (7.5, 19.5)])],
    "pausa": [("f", [(6.5, 5), (10, 5), (10, 19), (6.5, 19)]), ("f", [(14, 5), (17.5, 5), (17.5, 19), (14, 19)])],
    "ojo": [("a", 12, 20.2, 12.6, 226, 314), ("a", 12, 3.8, 12.6, 46, 134), ("a", 12, 12, 2.9, 0, 360)],
    "candado": [("r", 5, 10.5, 19, 20.5), ("a", 12, 10, 4, 180, 360)],
    "deshacer": [("l", [(8, 4.5), (3.5, 9), (8, 13.5)]), ("l", [(3.5, 9), (14, 9)]), ("a", 14, 14, 5, -90, 90), ("l", [(14, 19), (8, 19)])],
    "burbuja": [("l", [(4, 16.5), (4, 4.5), (20, 4.5), (20, 16.5), (12, 16.5), (7.5, 20.5), (7.5, 16.5), (4, 16.5)])],
    "pregunta": [("a", 12, 8.6, 4.1, 170, 390), ("l", [(15.4, 10.9), (12, 13.6), (12, 15.4)]), ("d", 12, 19.4, 1.5)],
    "datos": [("l", [(5, 20), (5, 13)]), ("l", [(12, 20), (12, 5)]), ("l", [(19, 20), (19, 9)])],
    "comparar": [("r", 3, 5, 10, 19), ("r", 14, 5, 21, 19), ("l", [(12, 2.5), (12, 21.5)])],
    "reloj": [("a", 12, 12, 8.6, 0, 360), ("l", [(12, 7), (12, 12), (15.5, 14)])],
    "enviar": [("l", [(21, 3), (10.5, 13.5)]), ("l", [(21, 3), (14.5, 21), (10.5, 13.5), (3, 9.5), (21, 3)])],
    "corazon": [("l", [(12, 20), (4, 12), (3.4, 8.4), (5.6, 5.4), (9, 5), (12, 7.8), (15, 5), (18.4, 5.4), (20.6, 8.4), (20, 12), (12, 20)])],
    "menu": [("l", [(4, 7), (20, 7)]), ("l", [(4, 12), (20, 12)]), ("l", [(4, 17), (14, 17)])],
    "alerta": [("l", [(12, 5), (12, 14)]), ("d", 12, 18.6, 1.7)],
    "hoja": [("l", [(6, 3.5), (14.5, 3.5), (19, 8), (19, 20.5), (6, 20.5), (6, 3.5)]), ("l", [(9, 12), (16, 12)]), ("l", [(9, 16), (14, 16)])],
}


def _mico(nombre, lado, gro=1.9):
    """Máscara float de un icono de trazo dibujado en una retícula de 24."""
    lado = max(6, int(lado))

    def hace():
        k = lado * 4 / 24.0
        m = np.zeros((lado * 4, lado * 4), np.uint8)
        g = max(2, int(round(gro * k)))
        P = lambda p: tuple(int(round(v * k)) for v in p)
        for t in ICO.get(nombre, ICO["reticula"]):
            if t[0] == "l":
                cv2.polylines(m, [np.int32([P(p) for p in t[1]])], t[1][0] == t[1][-1], 255, g, cv2.LINE_AA)
            elif t[0] == "f":
                cv2.fillPoly(m, [np.int32([P(p) for p in t[1]])], 255, cv2.LINE_AA)
            elif t[0] == "d":
                cv2.circle(m, P(t[1:3]), int(t[3] * k), 255, -1, cv2.LINE_AA)
            elif t[0] == "a":
                cv2.ellipse(m, P(t[1:3]), (int(t[3] * k),) * 2, 0, t[4], t[5], 255, g, cv2.LINE_AA)
            elif t[0] == "r":
                cv2.rectangle(m, P(t[1:3]), P(t[3:5]), 255, g, cv2.LINE_AA)
        return cv2.resize(m, (lado, lado), interpolation=cv2.INTER_AREA).astype(np.float32) / 255.0
    return _memo(("ico", nombre, lado, gro), hace)


def _ico(im, nombre, cx, cy, lado, col, a=1.0, gro=1.9):
    m = _mico(nombre, lado, gro)
    _pon(im, cx - m.shape[1] / 2.0, cy - m.shape[0] / 2.0, m, col, a)


def _disco(im, cx, cy, r, col, a=1.0):
    d = max(2, int(round(r * 2)))
    _pon(im, cx - d / 2.0, cy - d / 2.0, _mrr(d, d, d // 2), col, a)


def _punta(tipo, s):
    """Cursor (flecha o mano de pixeles) BGRA con contorno y sombra suave; el origen del gesto queda en (pad, pad)."""
    s = max(10, int(s))

    def hace():
        pad = int(s * .35)
        q = 4
        w, h = int(s * 1.2) + 2 * pad, int(s * 1.45) + 2 * pad
        bl, ng = np.zeros((h * q, w * q), np.uint8), np.zeros((h * q, w * q), np.uint8)
        if tipo == "mano":
            g = [".....##.........", "....#oo#........", "....#oo#........", "....#oo#........", "....#oo###......", "....#oo#oo###...",
                 "....#oo#oo#oo##.", ".##.#oo#oo#oo#o#", "#oo##oooooooooo#", "#ooo#oooooooooo#", ".#oooooooooooo#.", "..#ooooooooooo#.",
                 "..#ooooooooooo#.", "...#ooooooooo#..", "...#ooooooooo#..", "...###########.."]
            p = s * 1.3 / len(g) * q
            ox, oy = pad * q - 6 * p, pad * q
            for y, fila in enumerate(g):
                for x, ch in enumerate(fila):
                    if ch != ".":
                        a_, b_ = (int(ox + x * p), int(oy + y * p)), (int(ox + (x + 1) * p), int(oy + (y + 1) * p))
                        cv2.rectangle(ng, a_, b_, 255, -1)
                        if ch == "o":
                            cv2.rectangle(bl, a_, b_, 255, -1)
        else:
            pts = np.array([[0, 0], [0, 1.02], [.235, .8], [.41, 1.2], [.585, 1.125], [.415, .74], [.735, .735]]) * s + pad
            cv2.fillPoly(bl, [np.int32(pts * q)], 255, cv2.LINE_AA)
            ng = cv2.dilate(bl, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (int(s * .075 * q) * 2 + 1,) * 2))
        bl, ng = [cv2.resize(a, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255 for a in (bl, ng)]
        sh = cv2.GaussianBlur(np.roll(np.roll(ng, int(s * .1), 0), int(s * .04), 1), (0, 0), max(1, s * .09)) * .45
        al = ng + sh * (1 - ng)
        claro, osc = (bl, np.array([255, 255, 255.])) if tipo == "mano" else (bl, np.array([22, 18, 18.]))
        borde = np.array([22, 18, 18.]) if tipo == "mano" else np.array([255, 255, 255.])
        rgb = (borde * (1 - claro[..., None]) + osc * claro[..., None]) * (ng / np.maximum(al, 1e-4))[..., None]
        return np.dstack([rgb, al * 255]).astype(np.uint8)
    return _memo(("cur", tipo, s), hace), int(s * .35)


def _cursor(im, x, y, u, clic=0.0, mano=False, s=None, tono=None):
    """Cursor con la punta en (x, y); clic 1→0 dibuja la onda del toque y lo encoge un poco."""
    s = (s or (.06 if mano else .042)) * u
    if clic > 0:
        r = s * (.35 + 1.5 * (1 - clic) ** .6)
        cv_, w = tono or (255, 255, 255), int(r * 2) + 8
        yy, xx = np.mgrid[0:w, 0:w].astype(np.float32) - w / 2.0 + .5
        d = np.hypot(xx, yy)
        g = max(1.5, s * .09 * clic + 1)
        m = np.clip(g / 2 + .7 - np.abs(d - r), 0, 1) * clic ** .5 + np.clip(r - d, 0, 1) * .28 * clic
        _pon(im, x - w / 2.0, y - w / 2.0, np.clip(m, 0, 1), cv_)
    sp, pad = _punta("mano" if mano else "flecha", int(s))
    k = 1 - .12 * PE.clamp(clic * 1.6 - .5)
    if k < .995:
        sp = cv2.resize(sp, None, fx=k, fy=k, interpolation=cv2.INTER_AREA)
    PE.blit(im, sp, x - pad * k + sp.shape[1] / 2.0, y - pad * k + sp.shape[0] / 2.0)


def _luz(W, H, cx=.5, cy=.42, borde=.86, centro=1.0):
    """Multiplicador de luz suave (uint8, 128 = igual) para que los planos lisos no se vean muertos."""
    def hace():
        yy, xx = np.mgrid[0:H // 8 + 1, 0:W // 8 + 1].astype(np.float32)
        d = np.hypot((xx * 8 / W - cx) * 1.0, (yy * 8 / H - cy) * 1.0) / .75
        m = cv2.resize(centro + (borde - centro) * np.clip(d, 0, 1.2) ** 1.7, (W, H), interpolation=cv2.INTER_CUBIC)
        m = m + (_rng("dz", W, H).rand(H, W).astype(np.float32) - .5) * .012             # grano finísimo: quita las bandas
        return cv2.merge([np.clip(m * 128, 0, 255).astype(np.uint8)] * 3)
    return _memo(("luz", W, H, cx, cy, borde, centro), hace)


def _alumbra(f, **k):
    return cv2.multiply(f, _luz(f.shape[1], f.shape[0], **k), scale=1 / 128.0)


def _halo_fondo(W, H, base, tono, cx=.5, cy=.4, fza=.22, radio=.75):
    """Fondo liso con una mancha de luz de otro tono (sin bandas)."""
    def hace():
        yy, xx = np.mgrid[0:H // 8 + 1, 0:W // 8 + 1].astype(np.float32)
        d = np.hypot((xx * 8 - cx * W), (yy * 8 - cy * H)) / (radio * max(W, H))
        m = cv2.resize(np.clip(1 - d, 0, 1) ** 2 * fza, (W, H), interpolation=cv2.INTER_CUBIC)[..., None]
        f = np.array(base, np.float32) * (1 - m) + np.array(tono, np.float32) * m
        f += ((_rng("hf", W, H).rand(H, W).astype(np.float32) - .5) * 2.4)[..., None]
        return np.clip(f, 0, 255).astype(np.uint8)
    return _memo(("hal", W, H, tuple(base), tuple(tono), cx, cy, fza, radio), hace).copy()


def _enfoca(f, fza, cx=.5, cy=.5, r=.42):
    """Foco selectivo: nítido alrededor de (cx, cy) y suave hacia las orillas, como lente cerca de la pantalla."""
    if fza <= .02:
        return f
    H, W = f.shape[:2]
    sm = cv2.resize(f, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    bl = cv2.resize(cv2.GaussianBlur(sm, (0, 0), 1.6 + 1.8 * fza), (W, H), interpolation=cv2.INTER_LINEAR)
    u = min(W, H)
    yy, xx = np.mgrid[0:H // 8 + 1, 0:W // 8 + 1].astype(np.float32)
    d = np.hypot(xx * 8 - cx * W, yy * 8 - cy * H) / u
    m = (np.clip((d - r) / .38, 0, 1) * min(1.0, fza) * 255).astype(np.uint8)
    m = cv2.merge([cv2.resize(m, (W, H), interpolation=cv2.INTER_LINEAR)] * 3)
    return cv2.add(cv2.multiply(f, 255 - m, scale=1 / 255.0), cv2.multiply(bl, m, scale=1 / 255.0))


def _mov(i, t0, n=10, e="inout"):
    return PE.EASE[e](PE.clamp((i - t0) / float(max(1e-3, n))))


def _rebote(t, s=1.4):
    """Entrada con un pasón corto que se asienta (0→1)."""
    t = PE.clamp(t) - 1
    return 1 + t * t * ((s + 1) * t + s)


def _vel(R, src, t0, dur):
    """Velocidad para que un clip corto no se quede congelado antes de acabar el plano."""
    so = R.source(src)
    if getattr(so, "is_img", True) or not getattr(so, "n", 0):
        return 1.0
    return float(np.clip((so.n / float(so.sfps) - t0 - .08) / max(.1, dur / float(R.fps)), .35, 1.0))


def _src(R, s, i, W=None, H=None, clave="src", zoom=(1.0, 1.05), t0=None):
    if not s.get(clave):
        return _paisaje(int(W or R.W), int(H or R.H), 3)
    t0 = s.get("in", 0) if t0 is None else t0
    spec = {"src": s[clave], "in": t0, "speed": s.get("speed", _vel(R, s[clave], t0, s["dur"])), "cam": {"s": list(zoom), "ease": "linear"}, "fit": "cover"}
    return R.plate(spec, i, s["dur"], 1.0, int(W or R.W), int(H or R.H))


def _paisaje(w, h, seed=1):
    """Paisaje generado (cielo, sol y lomas): sirve de foto cuando no se da una."""
    def hace():
        r = _rng("pai", seed)
        pal = [((90, 150, 250), (200, 225, 255), (70, 60, 90)), ((190, 140, 90), (225, 215, 190), (80, 70, 40)), ((150, 120, 210), (215, 200, 245), (90, 50, 60))][seed % 3]
        t = np.linspace(0, 1, h, dtype=np.float32)[:, None, None]
        f = np.ascontiguousarray(np.broadcast_to(np.array(pal[0], np.float32) * (1 - t) + np.array(pal[1], np.float32) * t, (h, w, 3)))
        f = f.astype(np.uint8)
        cv2.circle(f, (int(w * (.3 + .4 * r.rand())), int(h * .42)), int(min(w, h) * .13), (235, 245, 255), -1, cv2.LINE_AA)
        x = np.linspace(0, 1, 60)
        for q in range(3):
            y = .56 + q * .13 + .06 * np.sin(x * (5 + 3 * r.rand()) + r.rand() * 6) + .025 * np.sin(x * 17 + q)
            col = _mz(pal[1], pal[2], .45 + q * .27)
            cv2.fillPoly(f, [np.int32(np.concatenate([np.stack([x * w, y * h], 1), [[w, h], [0, h]]]))], col, cv2.LINE_AA)
        return f
    return _memo(("pai", w, h, seed), hace)


def _ventana(im, x0, y0, x1, y1, T, u, titulo=None, error=False, barra=.04):
    """Ventana genérica: sombra suave, panel, barra con tres puntos y título. Devuelve el alto de la barra."""
    r, bh = .016 * u, barra * u
    _caja(im, x0, y0, x1, y1, r, T["panel"], 1.0, (60, 60, 226) if error else T["borde"], max(1, .0016 * u), .34, .035 * u)
    g = max(1, int(.0016 * u))
    m = _mrr(x1 - x0 - 2 * g, y1 - y0 - 2 * g, r - g)[:int(bh)]
    _pon(im, x0 + g, y0 + g, m, (60, 60, 226) if error else _mz(T["panel"], T["borde"], .35))
    if not error:
        cv2.line(im, (int(x0 + g), int(y0 + bh + g)), (int(x1 - g - 1), int(y0 + bh + g)), T["borde"], g)
    for q, c in enumerate(((87, 95, 240), (72, 188, 245), (92, 196, 100))):
        _disco(im, x0 + bh * (.62 + q * .52), y0 + bh * .52, bh * .155, c if not error else (190, 190, 255))
    if titulo:
        _tx(im, titulo, (x0 + x1) / 2, y0 + bh * .52, bh * .46, "Inter-SemiBold", "#ffffff" if error else _hx(T["tenue"]), 0, (x1 - x0) * .6, "c")
    return bh


# ----------------------------------------------------------------------------- recorrido de interfaz
SL = 2.0                                                     # el lienzo de la aplicación se dibuja al doble para poder acercarse sin que se ablande


class _Lz:
    """Lienzo en unidades lógicas (se dibuja a SL×)."""
    def __init__(self, im):
        self.im = im

    def caja(self, x0, y0, x1, y1, r, col, a=1.0, borde=None, gro=0, sombra=0.0, sig=None):
        _caja(self.im, x0 * SL, y0 * SL, x1 * SL, y1 * SL, r * SL, col, a, borde, gro * SL, sombra, sig * SL if sig else None)

    def tx(self, t, x, y, px, w="Inter-Medium", col="#000000", tr=-0.01, maxw=None, an="l", a=1.0, **k):
        return _tx(self.im, t, x * SL, y * SL, px * SL, w, col, tr, maxw * SL if maxw else None, an, a, **k) / SL

    def ico(self, n, cx, cy, lado, col, a=1.0, gro=1.9):
        _ico(self.im, n, cx * SL, cy * SL, lado * SL, col, a, gro)

    @staticmethod
    def anc(t, px, w="Inter-Medium", tr=-0.01):               # se mide al tamaño real: la fuente cambia de corte óptico
        return _anc(t, px * SL, w, tr) / SL

    @staticmethod
    def parte(t, px, w, maxw, tr=-0.01):
        return _parte(t, px * SL, w, maxw * SL, tr)

    def disco(self, cx, cy, r, col, a=1.0):
        _disco(self.im, cx * SL, cy * SL, r * SL, col, a)

    def foto(self, src, x0, y0, x1, y1, r, a=1.0):
        _foto(self.im, src, x0 * SL, y0 * SL, x1 * SL, y1 * SL, r * SL, a)

    def lin(self, x0, y0, x1, y1, col, g=1.0):
        cv2.line(self.im, (int(x0 * SL), int(y0 * SL)), (int(x1 * SL), int(y1 * SL)), col, max(1, int(g * SL)), cv2.LINE_AA)


def _planta(v):
    """Medidas lógicas de la aplicación inventada: apaisada (con barra lateral) o de teléfono (una columna, botón ancho, barra abajo)."""
    if v:
        return dict(L=(900, 1600), win=(32, 128, 868, 1440), subir=(72, 256, 828, 456), rot=506, campo=(72, 536, 828, 700), chips=(72, 724, 828, 784),
                    boton=(72, 812, 828, 908), res=(72, 940, 828, 1330), px=36, chico=32, alto_r=50, version=(72, 1012, 236, 306, 24),
                    foco={"subir": (450, 356, 862, 520), "campo": (450, 610, 840, 520), "boton": (450, 850, 850, 520), "resultado": (450, 1090, 850, 640), "todo": (450, 800, 900, 1600)})
    return dict(L=(1600, 900), win=(56, 40, 1544, 860), subir=(352, 196, 916, 356), rot=396, campo=(352, 422, 916, 552), chips=(352, 572, 916, 620),
                boton=(352, 664, 916, 740), res=(960, 130, 1504, 820), px=28, chico=21, alto_r=38, version=(984, 252, 156, 300, 14),
                foco={"subir": (640, 262, 700, 394), "campo": (634, 476, 560, 315), "boton": (640, 680, 520, 292), "resultado": (1210, 450, 760, 428), "todo": (800, 450, 1600, 900)})


def _app(s, v, T, Th, P, foto, subido, hecho, activo):
    """Partes fijas de la aplicación para un estado (se guarda en caché)."""
    key = ("app", v, repr(sorted((k, x) for k, x in s.items() if isinstance(x, (str, int, float, list, tuple)))), subido, hecho, activo)

    def hace():
        Lw, Lh = P["L"]
        im = np.full((int(Lh * SL), int(Lw * SL), 3), T["fondo"], np.uint8)
        z = _Lz(im)
        ten, tin, suave, linea = Th["tenue"], Th["tinta"], _mz(T["panel"], T["fondo"], .5), _mz(T["panel"], T["borde"], .8)
        tinte = lambda a: _mz(T["panel"], T["acento"], a)
        x0, y0, x1, y1 = P["win"]
        z.caja(x0, y0, x1, y1, 30 if v else 18, T["panel"], 1.0, T["borde"], 1, .30, 34)
        ch, px = P["chico"], P["px"]
        titulo = s.get("titulo", "Mi proyecto")
        menu = s.get("menu", ["Inicio", "Archivos", "Plantillas", "Equipo", "Ajustes"])
        icos = s.get("iconos", ["inicio", "carpeta", "reticula", "equipo", "ajustes", "datos", "ojo", "candado"])
        if v:                                                 # cabecera de teléfono y barra de pestañas
            z.ico("menu", 94, 196, 40, T["tinta"])
            z.tx(titulo, 450, 196, 38, "Inter-Bold", tin, -.02, 520, "c")
            z.disco(796, 196, 30, tinte(.18)); z.ico("equipo", 796, 196, 34, T["acento"])
            z.lin(x0 + 1, 1346, x1 - 1, 1346, linea)
            n = min(5, len(menu))
            for q in range(n):
                cx = x0 + (x1 - x0) * (q + .5) / n
                on = q == activo
                if on:
                    z.caja(cx - 44, 1364, cx + 44, 1420, 28, tinte(.14))
                z.ico(icos[q % len(icos)], cx, 1392, 36, T["acento"] if on else T["tenue"])
        else:
            sb = 312                                          # barra lateral
            m = _mrr((x1 - x0 - 2) * SL, (y1 - y0 - 2) * SL, 17 * SL)[:, :int((sb - x0) * SL)]
            _pon(im, (x0 + 1) * SL, (y0 + 1) * SL, m, suave)
            z.lin(sb, y0 + 1, sb, y1 - 1, linea)
            z.caja(82, 74, 122, 114, 11, T["acento"]); z.ico("chispa", 102, 94, 24, PE.hex2bgr(_sobre(T["acento"])))
            lt = [titulo] if z.anc(titulo, 21, "Inter-Bold", -.02) <= 164 else z.parte(titulo, 19, "Inter-Bold", 164, -.02)[:2]
            for q, l in enumerate(lt):
                z.tx(l, 134, 94 + (q - (len(lt) - 1) / 2.0) * 23, 21 if len(lt) == 1 else 19, "Inter-Bold", tin, -.02, 168)
            for q, n in enumerate(menu[:8]):
                y = 172 + q * 56
                on = q == activo
                if on:
                    z.caja(76, y - 23, 294, y + 23, 12, tinte(.15))
                z.ico(icos[q % len(icos)], 102, y, 25, T["acento"] if on else T["tenue"])
                z.tx(n, 128, y, 21, "Inter-SemiBold" if on else "Inter-Medium", Th["acento"] if on and _luma(T["panel"]) < .5 else (tin if on else ten), -.01, 150)
            z.caja(76, 752, 294, 836, 14, T["panel"], 1.0, linea, 1)
            z.disco(108, 794, 19, tinte(.22)); z.ico("equipo", 108, 794, 22, T["acento"])
            z.caja(140, 774, 262, 784, 5, _mz(T["panel"], T["tinta"], .20)); z.caja(140, 800, 220, 809, 4, _mz(T["panel"], T["tinta"], .10))
            z.tx(s.get("encabezado", "Nuevo proyecto"), 352, 104, 32, "Inter-Bold", tin, -.025, 400)
            z.caja(1206, 82, 1420, 126, 22, suave); z.ico("lupa", 1232, 104, 21, T["tenue"]); z.caja(1254, 99, 1350, 108, 4, _mz(suave, T["tinta"], .14))
            z.disco(1452, 104, 21, suave); z.ico("campana", 1452, 104, 22, T["tenue"]); z.disco(1465, 92, 5, T["acento"])
            z.lin(sb + 1, 152, x1 - 1, 152, linea)
        # zona de subir
        a0, b0, a1, b1 = P["subir"]
        if subido:
            z.caja(a0, b0, a1, b1, 18, T["panel"], 1.0, linea, 1.5, .10, 10)
            fh = b1 - b0 - 28
            fw = fh * 1.38
            z.foto(foto, a0 + 14, b0 + 14, a0 + 14 + fw, b1 - 14, 12)
            tx = a0 + 14 + fw + (26 if not v else 30)
            z.tx(s.get("archivo", "foto_producto.jpg"), tx, b0 + (b1 - b0) * .36, px * (.86 if v else .82), "Inter-Bold", tin, -.02, a1 - tx - 24)
        else:
            z.caja(a0, b0, a1, b1, 18, suave)
            for bx0, by0, bx1, by1 in ((a0 + 20, b0, a1 - 20, b0), (a0 + 20, b1, a1 - 20, b1)):       # orilla punteada
                for q in range(int((bx1 - bx0) // 22) + 1):
                    z.lin(bx0 + q * 22, by0, min(bx1, bx0 + q * 22 + 11), by1, _mz(T["borde"], T["tinta"], .22), 1.6)
            for bx in (a0, a1):
                for q in range(int((b1 - b0 - 40) // 22) + 1):
                    z.lin(bx, b0 + 20 + q * 22, bx, min(b1 - 20, b0 + 31 + q * 22), _mz(T["borde"], T["tinta"], .22), 1.6)
            cy = (b0 + b1) / 2
            z.disco((a0 + a1) / 2, cy - (32 if v else 26), 36 if v else 29, tinte(.16)); z.ico("subir", (a0 + a1) / 2, cy - (32 if v else 26), 38 if v else 30, T["acento"])
            z.tx(s.get("subir", "Arrastra aquí tu archivo"), (a0 + a1) / 2, cy + (44 if v else 36), px * .84, "Inter-SemiBold", tin, -.015, a1 - a0 - 60, "c")
        z.tx(s.get("etiqueta", "¿Qué quieres hacer?"), a0, P["rot"], px * (.92 if v else .8), "Inter-SemiBold", tin, -.015, a1 - a0)
        a0, b0, a1, b1 = P["campo"]
        z.caja(a0, b0, a1, b1, 16, _mz(T["panel"], T["fondo"], .22), 1.0, _mz(T["borde"], T["tinta"], .08), 1.5)
        # opciones
        a0, b0, a1, b1 = P["chips"]
        op = s.get("opciones", ["Vertical", "Cálido", "15 s"])
        xx = a0
        for q, o in enumerate(op):
            w = z.anc(o, ch, "Inter-SemiBold") + (92 if v else 62)
            if xx + w > a1:
                break
            z.caja(xx, b0, xx + w, b1, (b1 - b0) / 2, tinte(.13) if q == 0 else T["panel"], 1.0, _mz(T["panel"], T["acento"], .5) if q == 0 else T["borde"], 1.4)
            z.ico(["reticula", "chispa", "reloj", "capas"][q % 4], xx + (34 if v else 24), (b0 + b1) / 2, ch * .98, T["acento"] if q == 0 else T["tenue"])
            z.tx(o, xx + (62 if v else 42), (b0 + b1) / 2, ch, "Inter-SemiBold", tin)
            xx += w + (16 if v else 12)
        # panel de resultado
        a0, b0, a1, b1 = P["res"]
        if not v:
            z.caja(a0, 176, a1, b1, 18, suave)
        z.tx(s.get("rotulo_resultado", "Resultado"), a0 + (0 if v else 24), 968 if v else 214, px * (.92 if v else .8), "Inter-SemiBold", tin, -.015)
        vx, vy, vw, vh, gp = P["version"]
        if not hecho:
            for q in range(3):
                bx = vx + q * (vw + gp)
                z.caja(bx, vy, bx + vw, vy + vh, 16, _mz(suave if not v else T["panel"], T["tinta"], .05), 1.0, _mz(T["borde"], T["tinta"], .04), 1.2)
                z.ico("imagen", bx + vw / 2, vy + vh / 2, 40, _mz(T["borde"], T["tinta"], .16))
            if not v:
                z.caja(vx, 592, vx + 330, 606, 7, _mz(suave, T["tinta"], .09)); z.caja(vx, 622, vx + 220, 634, 6, _mz(suave, T["tinta"], .06))
        return im
    return _memo(key, hace)


def _version(foto, w, h, q, texto, T):
    """Tres versiones del mismo anuncio: foto con velo, mitad color y virado; el texto es del usuario."""
    w, h = int(w), int(h)
    f = np.full((h, w, 3), T["acento"], np.uint8)
    ac, pad = T["acento"], w * .09
    if q % 3 == 0:
        _foto(f, foto, 0, 0, w, h, 0)
        t = np.clip(np.linspace(-.9, 1.0, h, dtype=np.float32), 0, 1)[:, None, None] * .82
        f = (f * (1 - t) + np.array((18, 14, 14), np.float32) * t).astype(np.uint8)
        col, y1, px = "#ffffff", h - pad, w * .165
    elif q % 3 == 1:
        _foto(f, foto, 0, 0, w, h * .56, 0)
        col, y1, px = _sobre(ac), h - pad, w * .165
    else:
        g = cv2.cvtColor(cv2.convertScaleAbs(foto, alpha=1.15), cv2.COLOR_BGR2GRAY).astype(np.float32)[..., None] / 255
        osc = np.array(_mz(ac, (30, 16, 20), .82), np.float32); cl = np.array(_mz(ac, (235, 245, 255), .72), np.float32)
        _foto(f, (osc * (1 - g) + cl * g).astype(np.uint8), 0, 0, w, h, 0)
        t = np.clip(np.linspace(1.0, -1.1, h, dtype=np.float32), 0, 1)[:, None, None] * .75
        f = (f * (1 - t) + osc * t).astype(np.uint8)
        col, y1, px = "#ffffff", None, w * .185
    ls = _parte(texto, px, "ExtraBold", w - 2 * pad, -.03)[:4]
    lh = px * 1.06
    y = pad + px * .74 if y1 is None else y1 - lh * (len(ls) - 1)
    for l in ls:
        _tx(f, l, pad, y, px, "ExtraBold", col, -.035, w - 2 * pad, "l", base=True)
        y += lh
    return f


def _teclea(txt, seed):
    """Fracción de tiempo en que cae cada letra: ritmo humano (ráfagas y respiros en los espacios)."""
    r = _rng("tec", seed)
    d = np.array([(1.9 if c == " " else 1.0) * r.uniform(.55, 1.5) for c in txt] or [1.0])
    return np.cumsum(d) / d.sum()


def _plano3d(lz, W, H, fx, fy, k, rx, ry, rz, fondo, cy=.5):
    """Lleva el lienzo a pantalla con el punto (fx, fy) del lienzo al centro, escala k e inclinación. Devuelve (cuadro, matriz)."""
    h, w = lz.shape[:2]
    p = (np.array([[0, 0], [w, 0], [w, h], [0, h]], np.float64) - (fx, fy)) * k
    p = np.c_[p, np.zeros(4)]
    a, b, c = math.radians(rx), math.radians(ry), math.radians(rz)
    Rx = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
    Ry = np.array([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]])
    Rz = np.array([[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]])
    p = p @ (Ry @ Rx @ Rz).T
    foc = 1.9 * max(W, H)
    q = foc / np.maximum(foc * .2, foc + p[:, 2])
    dst = np.stack([p[:, 0] * q + W / 2, p[:, 1] * q + H * cy], 1).astype(np.float32)
    M = cv2.getPerspectiveTransform(np.float32([[0, 0], [w, 0], [w, h], [0, h]]), dst)
    return cv2.warpPerspective(lz, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=tuple(int(c) for c in fondo)), M


def is_recorrido(R, s, i, k):
    W, H = R.W, R.H
    u = PE.corto(W, H)
    T, Th = _tema(s)
    v = PE.fmt(W, H) != "h"
    P = _planta(v)
    dur = s["dur"]
    txt = s.get("campo", "un anuncio para mi cafetería")
    pasos = s.get("pasos") or [{"foco": "subir", "dur": .2}, {"foco": "campo", "dur": .32}, {"foco": "boton", "dur": .14}, {"foco": "resultado", "dur": .16}, {"foco": "todo", "dur": .18}]
    tot = float(sum(p["dur"] for p in pasos))
    acc, ini, idx = 0.0, [], 0
    for q, p in enumerate(pasos):
        ini.append(acc / tot * dur)
        if i >= ini[-1] - 1e-6:
            idx = q
        acc += p["dur"]
    largo = lambda q: pasos[q]["dur"] / tot * dur
    loc = PE.clamp((i - ini[idx]) / largo(idx))
    orden = [p["foco"] for p in pasos]
    foco = orden[idx]
    en = lambda f, d=0.0: (i - ini[orden.index(f)] - d * largo(orden.index(f))) if f in orden else (9999 if f in ("subir",) else -1)   # cuadros desde que pasó algo
    # --- estado de la aplicación
    foto = _memo(("fotoapp", s.get("imagen"), s.get("in")), lambda: cv2.resize(R.source(s["imagen"]).frame(s.get("in", .5)), (640, 640), interpolation=cv2.INTER_AREA).copy()) if s.get("imagen") else _paisaje(640, 640, 0)
    t_sub = en("subir", .5)
    subido = t_sub >= 0
    tec = _teclea(txt, k)
    if "campo" in orden:
        qc = orden.index("campo")
        avance = (i - ini[qc] - .2 * largo(qc)) / (.68 * largo(qc))
        n = int(np.searchsorted(tec, PE.clamp(avance), side="right")) if avance > 0 else 0
    else:
        qc, n = None, len(txt)
    t_cl = en("boton", .5) if "boton" in orden else en("resultado", 0)
    hecho = t_cl >= (min(12, .45 * largo(orden.index("boton"))) if "boton" in orden else 0)
    t_res = t_cl - (min(12, .45 * largo(orden.index("boton"))) if "boton" in orden else 0)
    lz = _app(s, v, T, Th, P, foto, subido, hecho, s.get("activo", 1)).copy()
    z = _Lz(lz)
    px, tin = P["px"], Th["tinta"]
    # --- archivo arrastrado y barra de avance
    a0, b0, a1, b1 = P["subir"]
    ax, ay = (a0 + a1) / 2, (b0 + b1) / 2
    raton = {}
    if "subir" in orden:
        q0 = orden.index("subir")
        e = _mov(i, ini[q0] + .04 * largo(q0), .44 * largo(q0))
        raton["subir"] = (PE.lerp(ax + (a1 - a0) * .42, ax + 20, e), PE.lerp(b1 + (150 if v else 130), ay + 26, e))
        if not subido and i >= ini[q0]:                       # la ficha viaja pegada al cursor
            mx, my = raton["subir"]
            tw = 200 if v else 150
            _caja(lz, (mx - tw * .62) * SL, (my - tw * .52) * SL, (mx + tw * .38) * SL, (my + tw * .24) * SL, 12 * SL, T["panel"], .97, T["borde"], 2, .36, 14 * SL)
            z.foto(foto, mx - tw * .62 + 7, my - tw * .52 + 7, mx + tw * .38 - 7, my + tw * .24 - 7, 8)
            if e > .72:                                       # la zona se ilumina al recibirla
                z.caja(a0 - 3, b0 - 3, a1 + 3, b1 + 3, 20, None, 1.0, T["acento"], 3)
    if subido:
        fh = b1 - b0 - 28
        tx = a0 + 14 + fh * 1.38 + (26 if not v else 30)
        yb = b0 + (b1 - b0) * .68
        p = PE.EASE["out"](PE.clamp(t_sub / 13.0))
        if p < 1:
            z.caja(tx, yb - 6, a1 - 28, yb + 6, 6, _mz(T["panel"], T["tinta"], .1)); z.caja(tx, yb - 6, tx + max(12, (a1 - 28 - tx) * p), yb + 6, 6, T["acento"])
        else:
            e = _rebote((t_sub - 13) / 7.0)
            rr = (19 if v else 14) * e
            z.disco(tx + 18, yb, rr, T["acento"]); z.ico("visto", tx + 18, yb, max(6, rr * 1.35), PE.hex2bgr(_sobre(T["acento"])), 1, 2.8)
            z.tx(s.get("listo", "Listo para usar"), tx + 46, yb, px * .76, "Inter-Medium", Th["tenue"], -.01, a1 - tx - 60)
    # --- campo de texto: renglones fijos, se destapan letra por letra
    a0, b0, a1, b1 = P["campo"]
    pc, lr = px, P["alto_r"]
    ls = z.parte(txt, pc, "Inter-Medium", a1 - a0 - 48)
    while len(ls) * lr > b1 - b0 - 14 and pc > px * .55:      # si el encargo es largo, la letra baja hasta caber
        pc, lr = pc * .93, lr * .93
        ls = z.parte(txt, pc, "Inter-Medium", a1 - a0 - 48)
    if foco == "campo" or (qc is not None and 0 < n < len(txt)):
        z.caja(a0 - 5, b0 - 5, a1 + 5, b1 + 5, 20, _mz(T["panel"], T["acento"], .22)); z.caja(a0, b0, a1, b1, 16, T["panel"], 1.0, T["acento"], 2.4)
    y, rest, car = b0 + 24 + pc * .4, n, (a0 + 24, b0 + 24 + pc * .4)
    for l in ls[:max(1, int((b1 - b0 - 8) // lr))]:
        t = l[:max(0, rest)]
        if t:
            z.tx(t, a0 + 24, y, pc, "Inter-Medium", tin)
        if rest >= 0:
            car = (a0 + 24 + (z.anc(t, pc) if t else 0) + 2, y)
        rest -= len(l) + 1
        y += lr
    if n == 0 and foco != "campo":
        z.tx(s.get("pista_campo", "Escríbelo como se lo dirías a alguien"), a0 + 24, b0 + 24 + px * .4, px * .92, "Inter-Regular", _hx(_mz(T["panel"], T["tenue"], .7)), -.01, a1 - a0 - 48)
    if foco == "campo" and ((i // 9) % 2 == 0 or 0 < n < len(txt)):
        z.caja(car[0], car[1] - pc * .58, car[0] + 3.2, car[1] + pc * .58, 1.6, T["acento"])
    # --- botón: normal, encima, oprimido, trabajando
    a0, b0, a1, b1 = P["boton"]
    enc = foco == "boton" and loc > .34
    opr = max(0.0, 1 - abs(t_cl - 1.5) / 3.5) if "boton" in orden else 0
    d = 4 * opr
    cb = _mz(T["acento"], (0, 0, 0), .10 * enc + .10 * opr)
    z.caja(a0 + d, b0 + d * .6, a1 - d, b1 - d * .6, 18 if v else 14, [_mz(cb, (255, 255, 255), .10), cb], 1.0, None, 0, .30 if not opr else .1, 12)
    tb = _sobre(T["acento"])
    if "boton" in orden and 0 <= t_cl and not hecho:
        cx = (a0 + a1) / 2
        for q in range(3):
            z.disco(cx + (q - 1) * 26, (b0 + b1) / 2 - 5 * max(0, math.sin((i - q * 2.5) * .55)), 7, PE.hex2bgr(tb))
    else:
        bt = s.get("boton", "Generar")
        w = z.anc(bt, px * 1.04, "Inter-Bold", -.015)
        z.ico("chispa", (a0 + a1) / 2 - w / 2 - 8, (b0 + b1) / 2, px * 1.05, PE.hex2bgr(tb)); z.tx(bt, (a0 + a1) / 2 + 18, (b0 + b1) / 2, px * 1.04, "Inter-Bold", tb, -.015, a1 - a0 - 120, "c")
    # --- resultado: las versiones caen una tras otra y se elige la primera
    vx, vy, vw, vh, gp = P["version"]
    if hecho:
        tv = s.get("versiones", ["Hoy se antoja", "Tu mesa te espera", "Ven por la tuya"])
        for q in range(3):
            bx = vx + q * (vw + gp)
            e = PE.EASE["out"](PE.clamp((t_res - q * 4) / 11.0))
            if e <= 0:
                z.caja(bx, vy, bx + vw, vy + vh, 16, _mz(T["panel"], T["tinta"], .06 + .03 * math.sin(i * .4 + q)))
                continue
            im = _memo(("ver", s.get("imagen"), s.get("in"), v, q, tv[q % len(tv)], Th["acento"]), lambda: _version(foto, vw * SL, vh * SL, q, tv[q % len(tv)], T))
            yy = vy + 26 * (1 - e)
            _sombra(lz, bx * SL, yy * SL, (bx + vw) * SL, (yy + vh) * SL, 16 * SL, 14 * SL, .26 * e)
            z.foto(im, bx, yy, bx + vw, yy + vh, 16, e)
        e = _rebote((t_res - 18) / 8.0) if t_res > 18 else 0
        if e > 0:
            g = 4
            z.caja(vx - g, vy - g, vx + vw + g, vy + vh + g, 19, None, PE.clamp(e), T["acento"], 4)
            z.disco(vx + vw - 6, vy + 6, 20 * e, T["acento"]); z.ico("visto", vx + vw - 6, vy + 6, max(6, 27 * e), PE.hex2bgr(tb), 1, 2.8)
        a = PE.clamp((t_res - 12) / 6.0)
        if a > 0:
            rt = s.get("resultado", "Listo: 3 versiones para elegir")
            if v:
                w0, _, w1, _ = P["res"]
                _pon(lz, w0 * SL, 944 * SL, np.ones((int(48 * SL), int((w1 - w0) * SL)), np.float32), T["panel"], min(1.0, a * 4))
                z.tx(rt, w0, 968 + 10 * (1 - a), px, "Inter-Bold", tin, -.025, w1 - w0, a=a)
            else:
                ls = z.parte(rt, 33, "Inter-Bold", 490, -.03)[:3]
                for q, l in enumerate(ls):
                    z.tx(l, vx, 604 + q * 42 + 12 * (1 - a), 33, "Inter-Bold", tin, -.03, a=a)
                yb = 604 + len(ls) * 42 + 18
                z.caja(vx, yb, vx + 200, yb + 50, 25, T["tinta"], a); z.tx(s.get("accion", "Descargar"), vx + 100, yb + 25, 21, "Inter-SemiBold", _hx(T["panel"]), -.01, 180, "c", a)
    # --- cámara: cada foco tiene su encuadre; entre focos viaja con curva y en el foco sigue empujando un poco
    def enc_(q, t):
        cx, cy, w, h = P["foco"][orden[q]]
        if orden[q] == "campo":                               # la cámara persigue la punta de lo tecleado (promedio de los últimos cuadros)
            c0 = P["campo"][0] + 24
            m = len(ls_c) and sum(caret(i - j) for j in range(0, 14, 2)) / 7.0
            cx = PE.lerp(cx, c0 + m, .66) if not v else PE.lerp(cx, c0 + m, .05)
        kz = min(W / float(w), H / float(h)) if orden[q] == "todo" else min(W / float(w), H * .8 / float(h))
        if not v and orden[q] == "campo":                     # sin cortar la orilla del campo mientras quepa entero
            vw_, (a_, _, b_, _) = W / kz, P["campo"]
            lo_, hi_ = b_ + 24 - vw_ / 2, a_ - 24 + vw_ / 2
            cx = float(np.clip(cx, lo_, hi_)) if lo_ < hi_ else cx
        if v and orden[q] != "todo":                          # en vertical la ventana nunca deja medio cuadro vacío
            vh_ = H / kz
            lo_, hi_ = P["win"][1] + vh_ * .40, P["win"][3] - vh_ * .36
            cy = float(np.clip(cy, lo_, hi_)) if lo_ < hi_ else (lo_ + hi_) / 2
        return cx, cy, kz * (1 + .035 * t) if orden[q] != "todo" else kz * (1.03 - .03 * PE.EASE["out"](t))
    ls_c = ls

    def caret(j):
        if qc is None:
            return 0
        av = (j - ini[qc] - .2 * largo(qc)) / (.68 * largo(qc))
        m = int(np.searchsorted(tec, PE.clamp(av), side="right")) if av > 0 else 0
        for l in ls_c:
            if m <= len(l):
                return z.anc(l[:max(0, m)], pc)
            m -= len(l) + 1
        return z.anc(ls_c[-1], pc) if ls_c else 0
    fx, fy, kz = enc_(idx, loc)
    inc = s.get("inclina", 10)
    gir = lambda q: (0.0, 0.0, 0.0) if orden[q] == "todo" else (inc * .34, inc * (.62 if q % 2 else -.62), inc * (.10 if q % 2 else -.10))
    g = gir(idx)
    if idx:
        n_v = min(20.0, largo(idx) * .5)
        e = _mov(i, ini[idx] - 2, n_v)
        px_, py_, pz_ = enc_(idx - 1, 1.0)
        fx, fy = PE.lerp(px_, fx, e), PE.lerp(py_, fy, e)
        kz = math.exp(PE.lerp(math.log(pz_), math.log(kz), e)) * (1 - .10 * math.sin(math.pi * e) * (foco != "todo"))        # sale un poco, cruza y vuelve a entrar
        g = tuple(PE.lerp(a, b, e) for a, b in zip(gir(idx - 1), g))
    else:
        e = _mov(i, 0, min(24, largo(0) * .6), "out")
        kz *= PE.lerp(.72, 1.0, e)
    f, M = _plano3d(lz, W, H, fx * SL, fy * SL, kz / SL, g[0], g[1], g[2], T["fondo"], .5 if not v else (.5 if foco == "todo" and e >= 1 else .47 if foco != "todo" else PE.lerp(.47, .5, e)))
    f = _enfoca(f, (0 if foco == "todo" and e >= 1 else .75 * (1 - e if foco == "todo" else 1)), .5, .47, .66 if not v else .70)
    f = _alumbra(f, borde=.84)
    # --- cursor en pantalla (tamaño constante), con trayecto curvo entre blancos
    ba0, bb0, ba1, bb1 = P["boton"]
    c0, d0, c1, d1 = P["campo"]
    raton.update({"campo": (c1 - 60, d1 - 26), "boton": (PE.lerp(ba0, ba1, .60), PE.lerp(bb0, bb1, .62)), "resultado": (vx + vw * .80, vy + vh * .40), "todo": (vx + vw * .80, vy + vh * .40)})
    dst = raton[foco] if foco in raton else raton["campo"]
    if idx:
        ant = raton.get(orden[idx - 1], dst)
        e = _mov(i, ini[idx] + .04 * largo(idx), min(16, .42 * largo(idx)))
        dst = (PE.lerp(ant[0], dst[0], e) + math.sin(math.pi * e) * 40, PE.lerp(ant[1], dst[1], e))
    p = M @ np.array([dst[0] * SL, dst[1] * SL, 1.0])
    clic = 0
    if "boton" in orden and 0 <= t_cl < 11:
        clic = 1 - t_cl / 11.0
    if "subir" in orden and 0 <= t_sub < 9:
        clic = 1 - t_sub / 9.0
    if not (foco == "campo" and .2 < loc < .9):               # mientras se teclea el cursor se quita
        _cursor(f, p[0] / p[2], p[1] / p[2], u, clic, s=.05 if v else .042, tono=T["acento"])
    return f


# ----------------------------------------------------------------------------- control y resultado
def _ajusta(img, brillo=0.0, contraste=1.0, sat=1.0, calidez=0.0):
    x = np.arange(256, dtype=np.float32)                      # con tabla: los negros no se voltean cuando el ajuste baja de cero
    f = cv2.LUT(img, np.clip(x * contraste + brillo * 255 + (1 - contraste) * 128, 0, 255).astype(np.uint8))
    if sat != 1.0:
        g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
        f = cv2.addWeighted(f, sat, cv2.cvtColor(g, cv2.COLOR_GRAY2BGR), 1 - sat, 0)
    if calidez:
        b, g_, r = cv2.split(f)
        f = cv2.merge([cv2.convertScaleAbs(b, alpha=1 - calidez * .35), g_, cv2.convertScaleAbs(r, alpha=1 + calidez * .22)])
    return f


def _histo(f, x0, y0, x1, y1, img, col, a=.9, separa=False):
    """Histograma suave de img dentro de la caja (una silueta, o los tres canales sumados en luz)."""
    w, h = int(x1 - x0), int(y1 - y0)
    if w < 8 or h < 8:
        return
    sm = cv2.resize(img, (160, 160), interpolation=cv2.INTER_AREA)
    lay = np.zeros((h, w, 3), np.float32)
    xs = np.linspace(0, 255, w)
    can = [(sm[..., q], tuple(230 if j == q else 46 for j in range(3))) for q in range(3)] if separa else [(cv2.cvtColor(sm, cv2.COLOR_BGR2GRAY), col)]
    al = np.zeros((h, w), np.float32)
    yy = np.arange(h, dtype=np.float32)[:, None]
    for c, cc in can:
        hs = cv2.GaussianBlur(np.bincount(c.ravel(), minlength=256).astype(np.float32).reshape(1, -1), (0, 0), 4).ravel()
        hs = np.interp(xs, np.arange(256), hs) / max(1e-6, np.percentile(hs, 98)) * .82
        m = np.clip(yy - (h - np.clip(hs, 0, 1) * h) + .5, 0, 1)
        lay += m[..., None] * np.array(cc, np.float32) * (.62 if separa else 1)
        al = np.maximum(al, m)
    _pon(f, x0, y0, al, np.clip(lay / (1 if separa else 1), 0, 255), a)


def is_control(R, s, i, k):
    W, H = R.W, R.H
    u = PE.corto(W, H)
    T, Th = _tema(s, True)
    v = PE.fmt(W, H) == "v"
    f = _halo_fondo(W, H, T["fondo"], T["acento"], .32 if not v else .5, .3, .10)
    ctr = s.get("controles", [{"nombre": "Brillo", "clave": "brillo", "de": 0, "a": .10}, {"nombre": "Contraste", "clave": "contraste", "de": 1, "a": 1.28},
                              {"nombre": "Color", "clave": "sat", "de": 1, "a": 1.45}, {"nombre": "Calidez", "clave": "calidez", "de": 0, "a": .42}])[:8]
    dur, nc = s["dur"], len(ctr)
    tramo = (dur * .88) / nc
    vals, pos = {}, []
    for q, c in enumerate(ctr):
        e = _mov(i, q * tramo + tramo * .34, tramo * .5)
        vals[c["clave"]] = PE.lerp(c["de"], c["a"], e)
        pos.append(e)
    act = min(nc - 1, int(i / tramo))
    m = .05 * u
    if v:                                                     # apilados: visor alto y tablero de dedos gordos
        vx0, vy0, vx1, vy1 = .045 * W, .075 * H, .955 * W, .455 * H
        px0, py0, px1, py1 = .045 * W, .475 * H, .955 * W, .475 * H + min(.33 * H, (nc * .115 + .15) * u + .05 * u)
    else:
        vx0, vy0, vx1, vy1 = m, .075 * H, .655 * W, .925 * H
        px0, py0, px1, py1 = .68 * W, .075 * H, W - m, .925 * H
    base = _src(R, s, i, int(vx1 - vx0), int(vy1 - vy0), zoom=(1.0, 1.04))
    ok = {q: x for q, x in vals.items() if q in ("brillo", "contraste", "sat", "calidez")}
    img = _ajusta(base, **ok)
    _sombra(f, vx0, vy0, vx1, vy1, .02 * u, .035 * u, .5)
    _foto(f, img, vx0, vy0, vx1, vy1, .022 * u)
    rot = .036 * u if v else .021 * u
    if s.get("original", True):                               # testigo del original, para ver cuánto cambió
        tw = (.24 if v else .21) * (vx1 - vx0); th = tw * .68
        tx0, ty1 = vx0 + .022 * u, vy1 - .022 * u
        _sombra(f, tx0, ty1 - th, tx0 + tw, ty1, .012 * u, .016 * u, .5)
        _caja(f, tx0 - 3, ty1 - th - 3, tx0 + tw + 3, ty1 + 3, .014 * u, (245, 245, 245))
        _foto(f, base, tx0, ty1 - th, tx0 + tw, ty1, .012 * u)
        t = s.get("rotulo_original", "Original")
        w = _anc(t, rot, "Inter-SemiBold")
        _caja(f, tx0 + .008 * u, ty1 - th + .008 * u, tx0 + .008 * u + w + rot, ty1 - th + .008 * u + rot * 1.6, rot * .5, (24, 20, 20), .8)
        _tx(f, t, tx0 + .008 * u + rot * .5, ty1 - th + .008 * u + rot * .8, rot, "Inter-SemiBold", "#ffffff")
    _caja(f, px0, py0, px1, py1, .024 * u, [_mz(T["panel"], (255, 255, 255), .035), T["panel"]], 1.0, T["borde"], max(1, .0014 * u), .45, .035 * u)
    pad = .034 * u if v else .03 * u
    hy = py0 + (.056 * u if v else .05 * u)
    _ico(f, "ajustes", px0 + pad + .014 * u, hy, .036 * u if not v else .044 * u, T["acento"])
    _tx(f, s.get("titulo", "Ajustes"), px0 + pad + .044 * u + (.012 * u if v else 0), hy, .042 * u if v else .03 * u, "Inter-Bold", Th["tinta"], -.02)
    y0 = py0 + (.11 * u if v else .1 * u)
    if v:                                                     # histograma chico a la derecha del título
        _histo(f, px1 - pad - .30 * u, py0 + .022 * u, px1 - pad, py0 + .088 * u, img, T["tenue"], .75)
    else:
        hh = min(.17 * u, (py1 - y0) * .25)
        _caja(f, px0 + pad, y0, px1 - pad, y0 + hh, .012 * u, _mz(T["panel"], (0, 0, 0), .28))
        _histo(f, px0 + pad + 4, y0 + .012 * u, px1 - pad - 4, y0 + hh - 2, img, None, .8, True)
        y0 += hh + .02 * u
    paso = (py1 - .02 * u - y0) / nc
    pn = min(.040 * u if v else .026 * u, paso * .34)
    xa, xb = px0 + pad, px1 - pad
    kn = []
    for q, c in enumerate(ctr):
        neu = 1.0 if c["clave"] in ("contraste", "sat") else 0.0
        dv, av, vv = c["de"] - neu, c["a"] - neu, PE.lerp(c["de"], c["a"], pos[q]) - neu
        rg = float(c.get("rango", max(abs(dv), abs(av), 1e-3) * 1.45))
        yr = y0 + paso * (q + .5)
        on = q == act
        yt, yl = yr - paso * .2, yr + paso * .2
        _tx(f, c["nombre"], xa, yt, pn, "Inter-SemiBold", Th["tinta"] if on or pos[q] > 0 else Th["tenue"], -.01, (xb - xa) * .66)
        _tx(f, "%+d" % round(vv * 100) if round(vv * 100) else "0", xb, yt, pn, "Inter-Bold", Th["acento"] if on else Th["tenue"], 0, None, "r")
        g = max(3, .0065 * u)
        _caja(f, xa, yl - g / 2, xb, yl + g / 2, g / 2, _mz(T["borde"], T["tinta"], .10))
        xc = xa + (xb - xa) * .5
        X = lambda val: xa + (xb - xa) * (.5 + .5 * float(np.clip(val / rg, -1, 1)))
        xk = X(vv)
        if abs(xk - xc) > 2:                                  # se llena desde el centro, como en un revelador de fotos
            _caja(f, min(xc, xk), yl - g / 2, max(xc, xk), yl + g / 2, g / 2, T["acento"] if on or pos[q] >= 1 else _mz(T["acento"], T["panel"], .4))
        _caja(f, xc - g * .28, yl - g * 1.5, xc + g * .28, yl + g * 1.5, 1, _mz(T["borde"], T["tinta"], .35))
        tira = on and .3 < (i - q * tramo) / tramo < .88
        rk = (.017 if v else .0125) * u * (1.18 if tira else 1.0)
        if tira:
            _disco(f, xk, yl, rk * 1.9, T["acento"], .24)
        _sombra(f, xk - rk, yl - rk, xk + rk, yl + rk, rk, rk * .5, .5)
        _disco(f, xk, yl, rk, (250, 250, 252)); _disco(f, xk, yl, rk * .36, T["acento"] if on else _mz(T["tenue"], (255, 255, 255), .3))
        kn.append((xk, yl, X(dv)))
    a = kn[max(0, act - 1)] if act else (px1 - .1 * u, py1 + .05 * u, 0)
    e = _mov(i, act * tramo + 1, tramo * .3)
    cx, cy = (PE.lerp(a[0], kn[act][2], e), PE.lerp(a[1], kn[act][1], e)) if e < 1 else kn[act][:2]
    lo = (i - act * tramo) / tramo
    _cursor(f, cx + .002 * u, cy + .002 * u, u, 1 - (lo - .3) / .25 if .3 <= lo < .55 else 0, s=.052 if v else .042, tono=T["acento"])
    return f


# ----------------------------------------------------------------------------- editor simulado
def _tipo_pista(p):
    if p.get("tipo"):
        return p["tipo"]
    n = p.get("pista", "").lower()
    for t, ks in (("musica", ("músic", "music", "canci", "sonido")), ("voz", ("voz", "audio", "narra", "micr")), ("texto", ("text", "títul", "titul", "subt", "palab", "letr")),
                  ("video", ("video", "vídeo", "clip", "toma", "imagen", "foto", "plano"))):
        if any(x in n for x in ks):
            return t
    return "efecto"


def _onda(r, n, musica=False):
    """Envolvente de onda: voz por sílabas con silencios, o música pareja con golpes."""
    x = np.arange(n, dtype=np.float32)
    if musica:
        e = .42 + .16 * np.sin(x * .05 + r.rand() * 6) + .42 * np.clip(1 - (x % 13) / 6.0, 0, 1) ** 2
        return np.clip(e * r.uniform(.7, 1.0, n), .08, 1)
    e, j = np.zeros(n, np.float32), 0
    while j < n:
        L = r.randint(5, 13)
        L = min(L, n - j)
        e[j:j + L] = np.sin(np.linspace(0, math.pi, L)) ** .7 * r.uniform(.45, 1)
        j += L + (r.randint(4, 9) if r.rand() < .25 else 0)
    return np.clip(e * r.uniform(.55, 1.0, n), .06, 1)


def _tira(R, s, k, q, p, tipo, L, h, u, T, col):
    """Una pista completa (BGRA, L×h px): bloques con miniaturas, onda o textos. Devuelve (tira, [(x0, x1, texto)])."""
    key = ("tira", k, q, tipo, L, h, s.get("src"), s.get("in"), _hx(col), tuple(p.get("textos") or s.get("textos") or ()))

    def hace():
        im = np.zeros((h, L, 3), np.uint8); al = np.zeros((h, L), np.float32)
        r = _rng("ed", k, q)
        tx = p.get("textos") or s.get("textos") or ["MIRA", "ESTO", "UNA", "VEZ", "MÁS"]
        x, j, blo = 0, 0, []
        rng_ = {"video": (.55, 1.05), "voz": (.7, 1.4), "musica": (2.6, 3.4), "texto": (.17, .30), "efecto": (.35, .8)}[tipo]
        while x < L:
            w = int(r.uniform(*rng_) * u)
            w = min(w, L - x)
            g = max(2, int(.004 * u))
            if w > 3 * g:
                m = _mrr(w - g, h, h * .18)
                osc = _mz(col, (0, 0, 0), .52)
                c = np.zeros((h, w - g, 3), np.uint8); c[:] = osc
                if tipo == "video":
                    tw, z = max(8, int(h * 1.25)), 0
                    while z < w - g:
                        fr = _src(R, dict(s, dur=40), 0, tw, h, zoom=((1, 1), (1.7, 1.7), (1.3, 1.3))[j % 3], t0=s.get("in", 0) + (j * 3 + z // tw) % 5 * .35) if s.get("src") else _paisaje(tw, h, j)
                        c[:, z:z + tw] = fr[:, :max(0, min(tw, w - g - z))]
                        z += tw
                    c[:max(2, h // 14)] = col
                elif tipo in ("voz", "musica"):
                    ps = max(3, int(.0052 * u)); n = max(1, (w - g) // ps)
                    e = _onda(r, n, tipo == "musica")
                    cl = _mz(col, (255, 255, 255), .30)
                    for z in range(n):
                        a = max(1.0, e[z] * h * .40)
                        cv2.rectangle(c, (z * ps + 1, int(h * .52 - a)), (z * ps + max(1, ps - 2), int(h * .52 + a)), cl, -1)
                elif tipo == "texto":
                    c[:] = col
                    _tx(c, tx[j % len(tx)], (w - g) / 2.0, h / 2.0, min(h * .42, .034 * u), "Inter-Bold", _sobre(col), 0, (w - g) * .8, "c")
                else:
                    cv2.line(c, (0, h // 2), (w, h // 2), _mz(col, (255, 255, 255), .1), 2)
                    for z in (.12, .5, .88):
                        cz, d = int((w - g) * z), int(h * .16)
                        cv2.fillPoly(c, [np.int32([[cz, h // 2 - d], [cz + d, h // 2], [cz, h // 2 + d], [cz - d, h // 2]])], _mz(col, (255, 255, 255), .7), cv2.LINE_AA)
                im[:, x:x + w - g] = c; al[:, x:x + w - g] = m
                blo.append((x, x + w - g, tx[j % len(tx)] if tipo == "texto" else ""))
            x += w; j += 1
        return [np.dstack([im, (al * 255).astype(np.uint8)]), tuple(blo)]
    return _memo(key, hace)


def is_editor(R, s, i, k):
    W, H = R.W, R.H
    u = PE.corto(W, H)
    T, Th = _tema(s, True)
    v = PE.fmt(W, H) == "v"
    pasos = s.get("pasos", [{"pista": "Video", "aviso": "Pon tu clip"}, {"pista": "Voz", "aviso": "Graba la voz"},
                            {"pista": "Texto", "aviso": "Una palabra por golpe"}, {"pista": "Música", "aviso": "Baja la música"}])[:8]
    dur, n = s["dur"], len(pasos)
    tramo = dur / float(n)
    act = min(n - 1, int(i / tramo))
    loc = (i - act * tramo) / tramo
    tipos = [_tipo_pista(p) for p in pasos]
    base_c = {"video": T["acento"], "voz": (178, 190, 64), "musica": (206, 118, 150), "texto": (74, 200, 246), "efecto": (150, 170, 120)}
    base_c.update({q: PE.hex2bgr(c) for q, c in s.get("colores_pistas", {}).items()})   # {"texto": "#…", "voz": "#…"} para que las pistas sigan la paleta
    cols = [base_c[t] if tipos.index(t) == q else _mz(base_c[t], (255, 255, 255), .22) for q, t in enumerate(tipos)]
    f = _halo_fondo(W, H, T["fondo"], T["acento"], .5, .18, .10)
    m = .035 * u if not v else .045 * W
    if v:
        vx0, vy0, vx1, vy1 = m, .07 * H, W - m, .405 * H
        ry, ly0, ly1, hy = .431 * H, .462 * H, .80 * H, .855 * H
    else:
        vx0, vy0, vx1, vy1 = .128 * W, m, W - .128 * W, .555 * H
        ry, ly0, ly1, hy = .592 * H, .635 * H, .965 * H, None
    # --- visor con el efecto del paso ya puesto
    vis = _src(R, s, i, int(vx1 - vx0), int(vy1 - vy0))
    vel = s.get("avanza", .0062) * u                          # px por cuadro que «pasan» las pistas
    xl, xr = (m + (.155 if v else .13) * u, W - m)
    xc = xl + (xr - xl) * (.42 if not v else .40)             # cabezal fijo: las pistas son las que pasan
    x_off = lambda j: j * vel + .35 * u
    L = int((xr - xl) + dur * vel + .5 * u)
    alto = min((.098 if v else .078) * u, (ly1 - ly0) / float(max(n, 4 if not v else 5)) - .012 * u)
    sep = alto + min(.014 * u, .16 * alto)
    tiras = [_tira(R, s, k, q, p, tipos[q], L, int(alto), u, T, cols[q]) for q, p in enumerate(pasos[:act + 1])]
    pal = None
    for q in range(act + 1):                                  # el texto bajo el cabezal sale en el visor
        if tipos[q] == "texto" and (q < act or loc > .42):
            xx = xc - xl + x_off(i)
            for a, b, t in tiras[q][1]:
                if a <= xx < b:
                    pal = (t, PE.clamp((xx - a) / (vel * 4)))
    if pal:
        ph = min(.17 * u, (vy1 - vy0) * .27)
        cap = _memo(("palv", pal[0], int(ph), vis.shape), lambda: _palabra_velo(pal[0], ph, vis.shape[1], vis.shape[0]))
        vis = vis.copy()
        PE.blit(vis, cap, vis.shape[1] / 2.0, vis.shape[0] * .54, 1.0, 1 + .10 * (1 - PE.EASE["out"](pal[1])))
    _sombra(f, vx0, vy0, vx1, vy1, .02 * u, .035 * u, .5)
    _foto(f, vis, vx0, vy0, vx1, vy1, .02 * u)
    # --- controles de reproducción
    seg = i / float(R.fps)
    pr = .036 * u if v else .023 * u
    _tx(f, "%02d:%02d" % (int(seg), int(seg % 1 * R.fps)), vx0 if not v else m + .01 * u, ry, pr, "Inter-SemiBold", Th["tinta"], .01)
    _ico(f, "pausa", W / 2, ry, (.052 if v else .036) * u, T["tinta"])
    for q, n_ in enumerate(("deshacer", "volumen")):
        _ico(f, n_, (vx1 if not v else W - m - .01 * u) - (.02 + q * (.075 if v else .05)) * u, ry, (.044 if v else .03) * u, T["tenue"])
    # --- herramientas
    herr = s.get("herramientas", ["tijeras", "micro", "texto", "nota", "chispa", "capas", "ajustes"])
    del_tipo = {"video": "imagen", "voz": "micro", "texto": "texto", "musica": "nota", "efecto": "chispa"}
    activo = del_tipo[tipos[act]]
    hs = [h_ for h_ in ["imagen"] + herr]
    if activo not in hs:
        hs = [activo] + hs
    hs = hs[:6 if v else 8]
    if activo not in hs:
        hs[-1] = activo
    th = {}
    for q, h_ in enumerate(hs):
        if v:
            x, y, l = m + (W - 2 * m) * (q + .5) / len(hs), hy, .118 * u
        else:
            x, y, l = (m + .038 * u) if q < 4 else W - m - .038 * u, vy0 + (q % 4 + .5) * (vy1 - vy0) / 4.0, .076 * u
        on = h_ == activo
        e = _rebote(loc * tramo / 7.0) if on else 1
        _caja(f, x - l / 2 * (.9 + .1 * e), y - l / 2 * (.9 + .1 * e), x + l / 2 * (.9 + .1 * e), y + l / 2 * (.9 + .1 * e), l * .26, T["acento"] if on else T["panel"], 1.0, None if on else T["borde"], 0 if on else max(1, .0013 * u), .35 if on else 0, .016 * u)
        _ico(f, h_, x, y, l * .5, PE.hex2bgr(_sobre(T["acento"])) if on else T["tenue"])
        th[h_] = (x, y)
    # --- línea de tiempo
    _caja(f, m - .008 * u if not v else -.03 * u, ly0 - .03 * u, W - m + .008 * u if not v else W + .03 * u, ly1 + (.004 if not v else 0) * u, .018 * u, _mz(T["fondo"], T["panel"], .45))
    pe, x0 = .16 * u, -(x_off(i) % (.16 * u))
    yr = ly0 - .012 * u
    j0 = int(x_off(i) // pe)
    for j in range(int((xr - xl) / pe) + 2):
        x = xl + x0 + j * pe
        for z in range(4):
            xx = x + z * pe / 4
            if xl <= xx <= xr:
                cv2.line(f, (int(xx), int(yr - (.010 if z == 0 else .005) * u)), (int(xx), int(yr)), _mz(T["borde"], T["tinta"], .3 if z == 0 else .1), max(1, int(.0016 * u)), cv2.LINE_AA)
    yt0 = ly0 + .012 * u
    if v:                                                     # las pistas se reparten en el alto libre
        yt0 += max(0, (ly1 - yt0 - sep * max(n, 4)) / 2.0)
    for q, p in enumerate(pasos):
        y = yt0 + q * sep
        if q > act:                                           # renglones vacíos que esperan su pista
            _caja(f, xl, y, xr, y + alto, alto * .18, _mz(T["fondo"], T["panel"], .75), 1.0, _mz(T["panel"], T["borde"], .5), 1)
            _ico(f, "mas", xl + alto * .5, y + alto / 2, alto * .36, _mz(T["borde"], T["tinta"], .12))
            continue
        e = 1.0 if q < act else _mov(loc * tramo, 6, min(18, tramo * .5), "out")
        a = PE.clamp(e * 2)
        cw = xl - m - .012 * u
        _caja(f, m, y, m + cw, y + alto, alto * .2, T["panel"], a)
        ic = del_tipo[tipos[q]]
        if v:
            _ico(f, ic, m + cw / 2, y + alto / 2, alto * .46, cols[q], a)
        else:
            _ico(f, ic, m + .024 * u, y + alto / 2, alto * .36, cols[q], a)
            _tx(f, p["pista"], m + .044 * u, y + alto / 2, .0215 * u, "Inter-SemiBold", Th["tinta"], -.01, cw - .05 * u, a=a)
        t = tiras[q][0]
        o = int(x_off(i))
        vw = int(xr - xl)
        parte = t[:, o:o + vw]
        if e < 1:                                             # la pista nace en el cabezal y se abre a los lados
            w = parte.shape[1]
            c0 = xc - xl
            a_, b_ = int(c0 * (1 - e)), int(c0 + (w - c0) * e)
            parte = parte.copy(); parte[:, :a_, 3] = 0; parte[:, b_:, 3] = 0
        _sprite(f, parte, xl + parte.shape[1] / 2.0, y + alto / 2.0)
        if q == act and e >= .3:
            _caja(f, xl - 2, y - 2, xr + 2, y + alto + 2, alto * .2, None, PE.clamp((1 - loc) * 3) * .9, (255, 255, 255), max(2, .0022 * u))
    yb = yt0 + sep * max(n, 1)
    _caja(f, xc - .0016 * u, yr - .004 * u, xc + .0016 * u, min(yb, ly1), 1, (250, 250, 252), 1, None, 0, .5, .008 * u)
    hp = .02 * u
    cv2.fillPoly(f, [np.int32([[xc - hp * .6, yr - hp * 1.3], [xc + hp * .6, yr - hp * 1.3], [xc + hp * .6, yr - hp * .35], [xc, yr + hp * .25], [xc - hp * .6, yr - hp * .35]])], (250, 250, 252), cv2.LINE_AA)
    # --- aviso del paso sobre el visor
    av = pasos[act].get("aviso", "")
    if av:
        pa = .05 * u if v else .036 * u
        num = "%d" % (act + 1) if not av[:1].isdigit() else ""
        w = min(_anc(av, pa, "Inter-Bold", -.02), (vx1 - vx0) * .74)
        e, al = _rebote((loc * tramo - 2) / 8.0), PE.clamp((loc * tramo - 1) / 4.0) * PE.clamp((tramo - loc * tramo) / 3.0 if act < n - 1 else 1)
        hh = pa * 2.1
        tot = w + pa * 1.5 + (hh * .86 if num else 0)
        ax, ay = (vx0 + vx1) / 2, vy0 + hh * .5 + .024 * u - (1 - e) * .03 * u
        _caja(f, ax - tot / 2, ay - hh / 2, ax + tot / 2, ay + hh / 2, hh / 2, (250, 249, 247), al, None, 0, .4, .02 * u)
        x = ax - tot / 2 + pa * .75
        if num:
            _disco(f, ax - tot / 2 + hh / 2, ay, hh * .36, T["acento"], al)
            _tx(f, num, ax - tot / 2 + hh / 2, ay, pa * .82, "Inter-Bold", _sobre(T["acento"]), 0, None, "c", al)
            x = ax - tot / 2 + hh * .98
        _tx(f, av, x, ay, pa, "Inter-Bold", "#17161a", -.02, w + 2, "l", al)
    # --- mano de pixeles: toca la herramienta y luego la pista que nace
    hx0, hy0 = th.get(activo, (W / 2, H * .6))
    hx1, hy1 = xc + .06 * u, yt0 + act * sep + alto * .55
    e1, e2 = _mov(loc * tramo, 0, 6), _mov(loc * tramo, 8, min(12, tramo * .35))
    pa_ = th.get(del_tipo[tipos[act - 1]], (hx0, hy0)) if act else (W * .6, H * .62)
    prev = (xc + .06 * u, yt0 + (act - 1) * sep + alto * .55) if act else pa_
    x, y = (PE.lerp(prev[0], hx0, e1), PE.lerp(prev[1], hy0, e1)) if e2 <= 0 else (PE.lerp(hx0, hx1, e2), PE.lerp(hy0, hy1, e2))
    f_ = loc * tramo
    _cursor(f, x, y, u, 1 - (f_ - 6) / 8.0 if 6 <= f_ < 14 else 0, mano=s.get("mano", True), s=(.085 if v else .056) if s.get("mano", True) else (.05 if v else .042), tono=T["acento"])
    return f


def _palabra_velo(t, px, w, h):
    """Palabra blanca con sombra ancha y suave, para leerse sobre cualquier video."""
    px = int(px)
    rg = PE.text_rgba(t, px, "Black", "#ffffff", -.03)
    rg = PE.fit_w(rg, w * .86)
    p = int(px * .5)
    al = cv2.copyMakeBorder(rg[..., 3], p, p, p, p, cv2.BORDER_CONSTANT).astype(np.float32) / 255
    q = 4
    sm = cv2.resize(al, (al.shape[1] // q + 1, al.shape[0] // q + 1), interpolation=cv2.INTER_AREA)
    sh = cv2.resize(np.clip(cv2.GaussianBlur(sm, (0, 0), px * .13 / q) * 1.1, 0, 1), (al.shape[1], al.shape[0])) * .62
    a = al + sh * (1 - al)
    return np.dstack([np.repeat((255 * al / np.maximum(a, 1e-4))[..., None], 3, 2), a * 255]).astype(np.uint8)


# ----------------------------------------------------------------------------- curva de ajuste
def _pchip(px, py, xs):
    """Curva suave que pasa por los puntos sin pasarse (interpolación cúbica monótona)."""
    px, py = np.asarray(px, np.float64), np.asarray(py, np.float64)
    h = np.maximum(np.diff(px), 1e-6); d = np.diff(py) / h
    m = np.zeros(len(px))
    if len(px) > 2:
        w1, w2 = 2 * h[1:] + h[:-1], h[1:] + 2 * h[:-1]
        ok = d[:-1] * d[1:] > 0
        m[1:-1] = np.where(ok, (w1 + w2) / np.where(ok, w1 / np.where(d[:-1] == 0, 1, d[:-1]) + w2 / np.where(d[1:] == 0, 1, d[1:]), 1), 0)
    m[0], m[-1] = d[0], d[-1]
    q = np.clip(np.searchsorted(px, xs, side="right") - 1, 0, len(px) - 2)
    t = (xs - px[q]) / h[q]
    return ((1 + 2 * t) * (1 - t) ** 2 * py[q] + t * (1 - t) ** 2 * h[q] * m[q] + t * t * (3 - 2 * t) * py[q + 1] + t * t * (t - 1) * h[q] * m[q + 1])


def is_curva(R, s, i, k):
    W, H = R.W, R.H
    u = PE.corto(W, H)
    T, Th = _tema(s, True)
    v = PE.fmt(W, H) == "v"
    a, b = s.get("de", [[0, 0], [.25, .25], [.75, .75], [1, 1]]), s.get("a", [[0, .02], [.25, .15], [.72, .84], [1, 1]])
    n = min(len(a), len(b))
    a, b = a[:n], b[:n]
    ini, tot = s.get("inicio", 8), float(s.get("mueve", s["dur"] * .66))
    mueve = [q for q in range(n) if abs(a[q][0] - b[q][0]) + abs(a[q][1] - b[q][1]) > 1e-3 and 0 < q < n - 1] or [q for q in range(n) if a[q] != b[q]] or [min(1, n - 1)]
    tr = tot / len(mueve)
    es = [0.0] * n
    for j, q in enumerate(mueve):                             # el cursor toma un punto, lo lleva y va por el siguiente
        es[q] = _mov(i, ini + j * tr + tr * .22, tr * .68)
    for q in range(n):
        if q not in mueve:
            es[q] = _mov(i, ini, tot)
    pts = [(PE.lerp(p[0], q_[0], e), PE.lerp(p[1], q_[1], e)) for p, q_, e in zip(a, b, es)]
    xs = np.linspace(0, 1, 256)
    ys = np.clip(_pchip([p[0] for p in pts], [p[1] for p in pts], xs), 0, 1)
    orig = _src(R, s, i)
    img = cv2.LUT(orig, np.clip(ys * 255, 0, 255).astype(np.uint8))
    # --- panel de vidrio oscuro: arriba el título y los canales, en medio la gráfica, abajo entrada y salida
    if v:
        x0, x1 = .06 * W, .94 * W
        y1 = .775 * H; y0 = y1 - .72 * u
    else:
        x1, y1 = W - .055 * u, H - .065 * u
        x0, y0 = x1 - .60 * u, y1 - .74 * u
    e0 = PE.EASE["out"](PE.clamp((i + 3) / 10.0))
    dy = (1 - e0) * .05 * u
    y0, y1 = y0 + dy, y1 + dy
    rx0, ry0, rx1, ry1 = [int(z) for z in (x0, y0, x1, y1)]
    ry1 = min(H, ry1)
    z = img[ry0:ry1, rx0:rx1]
    vid = cv2.resize(cv2.GaussianBlur(cv2.resize(z, (max(2, z.shape[1] // 8), max(2, z.shape[0] // 8)), interpolation=cv2.INTER_AREA), (0, 0), 5), (z.shape[1], z.shape[0]), interpolation=cv2.INTER_CUBIC)
    vid = cv2.addWeighted(vid, .30, np.full_like(vid, _mz(T["fondo"], (0, 0, 0), .15)), .70, 0)
    _sombra(img, rx0, ry0, rx1, ry1, .024 * u, .04 * u, .5 * e0)
    _pon(img, rx0, ry0, _mrr(rx1 - rx0, ry1 - ry0, .024 * u), vid, e0)
    _caja(img, rx0, ry0, rx1, ry1, .024 * u, None, .5 * e0, _mz(T["borde"], (255, 255, 255), .3), max(1, .0014 * u))
    pt = .042 * u if v else .028 * u
    pad = .034 * u
    hy = y0 + .055 * u
    _ico(img, "ajustes", x0 + pad + pt * .5, hy, pt * 1.25, T["acento"])
    _tx(img, s.get("titulo", "Curvas"), x0 + pad + pt * 1.45, hy, pt, "Inter-Bold", Th["tinta"], -.02)
    for q, c in enumerate(((235, 235, 235), (80, 80, 240), (110, 205, 110), (245, 150, 70))):
        cx = x1 - pad - pt * .4 - (3 - q) * pt * 1.25
        if q == 0:
            _disco(img, cx, hy, pt * .5, T["acento"], .9); _disco(img, cx, hy, pt * .40, _mz(T["fondo"], (0, 0, 0), .2))
        _disco(img, cx, hy, pt * .29, c)
    gx0, gx1 = x0 + pad, x1 - pad
    gy0, gy1 = y0 + .105 * u, y1 - (.095 * u if v else .075 * u)
    gw, gh = gx1 - gx0, gy1 - gy0
    _caja(img, gx0, gy0, gx1, gy1, .01 * u, (0, 0, 0), .38)
    _histo(img, gx0 + 2, gy0 + gh * .12, gx1 - 2, gy1 - 2, img, (205, 200, 200), .24)
    for q in range(1, 4):
        for p0, p1 in (((gx0 + gw * q / 4, gy0), (gx0 + gw * q / 4, gy1)), ((gx0, gy0 + gh * q / 4), (gx1, gy0 + gh * q / 4))):
            _pon(img, p0[0], p0[1], np.ones((max(1, int(p1[1] - p0[1])), max(1, int(p1[0] - p0[0]))), np.float32), (255, 255, 255), .10)
    P = lambda x, y: (int(round((gx0 + x * gw) * 8)), int(round((gy0 + (1 - y) * gh) * 8)))
    cv2.line(img, P(0, 0), P(1, 1), (120, 118, 118), max(1, int(.0016 * u)), cv2.LINE_AA, 3)
    c = np.int32([P(x, y) for x, y in zip(xs, ys)])
    cv2.polylines(img, [c], False, _mz(T["acento"], (0, 0, 0), .3), max(4, int(.0095 * u)), cv2.LINE_AA, 3)
    cv2.polylines(img, [c], False, (250, 250, 250), max(2, int(.0042 * u)), cv2.LINE_AA, 3)
    j = int(np.clip((i - ini) / tr, 0, len(mueve) - 1))
    act, lo = mueve[j], (i - ini - j * tr) / tr
    toma = .16 < lo < .95
    rp = (.0145 if v else .0105) * u
    for q, p in enumerate(pts):
        cx, cy = gx0 + p[0] * gw, gy0 + (1 - p[1]) * gh
        if q == act and toma:
            _disco(img, cx, cy, rp * 2.3, T["acento"], .35)
        _disco(img, cx, cy, rp * (1.2 if q == act else 1), (252, 252, 252))
        _disco(img, cx, cy, rp * (.8 if q == act else .6), T["acento"] if q == act else _mz(T["fondo"], (0, 0, 0), .2))
    yb = (gy1 + y1) / 2 - .002 * u
    pv = .038 * u if v else .024 * u
    w = _tx(img, s.get("rotulo_x", "Entrada"), gx0, yb, pv, "Inter-Medium", Th["tenue"])
    _tx(img, "%d" % round(pts[act][0] * 255), gx0 + w + pv * .5, yb, pv, "Inter-Bold", Th["tinta"])
    w2 = _anc("000", pv, "Inter-Bold")
    _tx(img, "%d" % round(pts[act][1] * 255), gx1, yb, pv, "Inter-Bold", Th["acento"], 0, None, "r")
    _tx(img, s.get("rotulo_y", "Salida"), gx1 - w2 - pv * .5, yb, pv, "Inter-Medium", Th["tenue"], -.01, None, "r")
    des = pts[mueve[j - 1]] if j else (.62, .28)
    e = _mov(i, ini + j * tr - 2, tr * .2 + 2)
    cx, cy = PE.lerp(des[0], pts[act][0], e), PE.lerp(des[1], pts[act][1], e)
    _cursor(img, gx0 + cx * gw + rp * .3, gy0 + (1 - cy) * gh + rp * .3, u, 1 - (lo - .16) / .2 if .16 <= lo < .36 else 0, s=.05 if v else .042, tono=T["acento"])
    return img


# ----------------------------------------------------------------------------- máscara con tiradores
def _pildora(f, t, cx, cy, px, fondo, tinta, an="c", a=1.0, w="Inter-Bold", tr=.04):
    """Etiqueta en cápsula. Devuelve su ancho."""
    tw = _anc(t, px, w, tr)
    ww, hh = tw + px * 1.5, px * 1.95
    x0 = {"c": cx - ww / 2, "l": cx, "r": cx - ww}[an]
    _caja(f, x0, cy - hh / 2, x0 + ww, cy + hh / 2, hh / 2, fondo, a, None, 0, .35, px * .6)
    _tx(f, t, x0 + px * .75, cy, px, w, tinta, tr, None, "l", a)
    return ww


def is_mascara(R, s, i, k):
    W, H = R.W, R.H
    u = PE.corto(W, H)
    T, Th = _tema(s, True)
    v = PE.fmt(W, H) == "v"
    antes = _src(R, s, i)
    desp = _src(R, s, i, clave="src2") if s.get("src2") else _ajusta(antes, **s.get("ajuste", {"brillo": .16, "contraste": 1.24, "sat": 1.6, "calidez": .32}))
    claves = s.get("claves") or ([[0, .5, .36, .50, .20, 0], [.14, .5, .36, .50, .20, 0], [.34, .5, .52, .50, .20, 0], [.62, .5, .45, .74, .40, -7], [.72, .5, .45, .74, .40, -7], [.92, .5, .5, 1.5, 1.5, 0]] if v else
                                 [[0, .30, .5, .26, .44, 0], [.14, .30, .5, .26, .44, 0], [.34, .62, .5, .26, .44, 0], [.62, .54, .5, .54, .62, -6], [.72, .54, .5, .54, .62, -6], [.92, .5, .5, 1.5, 1.5, 0]])      # t, cx, cy, w, h, giro
    t = i / float(max(1, s["dur"] - 1))
    q = max([j for j in range(len(claves)) if t >= claves[j][0]] or [0])
    a, b = claves[q], claves[min(q + 1, len(claves) - 1)]
    e = PE.EASE["inout"](PE.clamp((t - a[0]) / (b[0] - a[0]))) if b[0] > a[0] else 1.0
    cx, cy, w, h, g = [PE.lerp(a[j], b[j], e) for j in range(1, 6)]
    box = cv2.boxPoints(((cx * W, cy * H), (w * W, h * H), g))      # abajo-izq, arriba-izq, arriba-der, abajo-der
    m = np.zeros((H, W), np.uint8)
    cv2.fillPoly(m, [np.int32(np.round(box * 16))], 255, cv2.LINE_AA, 4)
    if s.get("invierte_en") is not None and t >= s["invierte_en"]:
        m = 255 - m
    # fuera de la ventana el plano baja un poco: la vista se va sola al recuadro
    fue = cv2.convertScaleAbs(antes, alpha=PE.lerp(1.0, .72, PE.clamp(i / 10.0)))
    m3 = cv2.merge([m] * 3)
    sh = cv2.resize(cv2.GaussianBlur(cv2.resize(m, (W // 8, H // 8), interpolation=cv2.INTER_AREA), (0, 0), 3.2), (W, H), interpolation=cv2.INTER_LINEAR)
    fue = cv2.multiply(fue, 255 - cv2.merge([sh] * 3) // 2, scale=1 / 255.0)
    f = cv2.add(cv2.multiply(desp, m3, scale=1 / 255.0), cv2.multiply(fue, 255 - m3, scale=1 / 255.0))
    al = PE.clamp((1.25 - max(w, h)) / .3)
    if al > 0:
        lay = f if al >= 1 else f.copy()
        gr = max(2, int(.0032 * u))
        cv2.polylines(lay, [np.int32(np.round(box * 16))], True, (255, 255, 255), gr, cv2.LINE_AA, 4)
        ux, uy = (box[2] - box[1]) / max(1e-3, np.linalg.norm(box[2] - box[1])), (box[0] - box[1]) / max(1e-3, np.linalg.norm(box[0] - box[1]))
        for z in (1, 2):                                      # tercios, apenas visibles, mientras se mueve
            if 0 < e < 1:
                for p0, p1 in ((box[1] + (box[2] - box[1]) * z / 3, box[0] + (box[3] - box[0]) * z / 3), (box[1] + (box[0] - box[1]) * z / 3, box[2] + (box[3] - box[2]) * z / 3)):
                    ly = lay.copy(); cv2.line(ly, tuple(int(c) for c in p0), tuple(int(c) for c in p1), (255, 255, 255), max(1, gr // 2), cv2.LINE_AA)
                    cv2.addWeighted(ly, .45, lay, .55, 0, lay)
        l = .030 * u
        for c0, dx, dy in ((box[1], ux, uy), (box[2], -ux, uy), (box[3], -ux, -uy), (box[0], ux, -uy)):        # escuadras gruesas en las esquinas
            for d in (dx, dy):
                cv2.line(lay, tuple(np.int32(np.round(c0 * 16))), tuple(np.int32(np.round((c0 + d * l) * 16))), (255, 255, 255), gr * 3, cv2.LINE_AA, 4)
        for j in range(4):
            p = (box[j] + box[(j + 1) % 4]) / 2
            _disco(lay, p[0], p[1], .0125 * u, (30, 26, 26), .35); _disco(lay, p[0], p[1], .0095 * u, (255, 255, 255)); _disco(lay, p[0], p[1], .0050 * u, T["acento"])
        top = (box[1] + box[2]) / 2 - uy * .055 * u            # tirador de giro
        cv2.line(lay, tuple(np.int32((box[1] + box[2]) / 2)), tuple(np.int32(top)), (255, 255, 255), max(1, gr // 2 + 1), cv2.LINE_AA)
        _disco(lay, top[0], top[1], .013 * u, (255, 255, 255)); _disco(lay, top[0], top[1], .0075 * u, T["acento"])
        if lay is not f:
            f = cv2.addWeighted(lay, al, f, 1 - al, 0)
        px = .040 * u if v else .026 * u
        x0s, y0s, x1s, y1s = PE.area_segura(W, H)
        if s.get("rotulo_a", "ANTES"):
            _pildora(f, s.get("rotulo_a", "ANTES"), x0s * W, y0s * H + px, px, (24, 20, 20), "#ffffff", "l", al * .92)
        if s.get("rotulo_b", "DESPUÉS"):
            p = box[1] + ux * .03 * u + uy * .05 * u
            _pildora(f, s.get("rotulo_b", "DESPUÉS"), max(x0s * W, p[0]), max((y0s + .05) * H, p[1]), px, T["acento"], _sobre(T["acento"]), "l", al)
        girando = abs(b[5] - a[5]) > 1 and 0 < e < 1
        crece = abs(b[3] - a[3]) > .01
        obj = box[3] if crece else (np.array([cx * W, cy * H]) + (.04 * u, .05 * u))
        q_ = claves[max(0, q - 1)]
        prev = box[3] if (q and abs(a[3] - q_[3]) > .01) or (b[0] - a[0] > 0 and a[1:] == b[1:] and q + 2 < len(claves) and abs(claves[q + 2][3] - b[3]) > .01) else obj
        if a[1:] == b[1:]:                                    # pausas: el cursor viaja al siguiente agarre
            sig = claves[min(q + 2, len(claves) - 1)]
            sigp = box[3] if abs(sig[3] - b[3]) > .01 else (np.array([cx * W, cy * H]) + (.04 * u, .05 * u))
            ini_ = (np.array([W * .86, H * .84]) if not v else np.array([W * .8, H * .74])) if q == 0 else box[3]
            ee = PE.EASE["inout"](PE.clamp((t - a[0]) / max(1e-3, b[0] - a[0]) * 1.25))
            obj = ini_ * (1 - ee) + np.array(sigp) * ee
        _cursor(f, obj[0], obj[1], u, 0, s=.052 if v else .042)
    return f


# ----------------------------------------------------------------------------- ventanas en cascada
def _vent(tipo, err, w, T, Th, textos, bor=0.0):
    """Ventana suelta (BGRA con su sombra): documento, gráfica, chat, foto, tabla, avance; o aviso de error."""
    w = int(w)
    key = ("vent", tipo, err, w, _hx(T["panel"]), _hx(T["acento"]), _hx(T["tinta"]), textos, round(bor, 1))

    def hace():
        h = int(w * (.66 if err else (.72, .62, .80, .68, .60, .46)[tipo % 6]))
        bh, pad, r = max(8, int(w * .085)), int(w * .11), max(3, int(w * .028))
        im = np.zeros((h + 2 * pad, w + 2 * pad, 3), np.uint8)
        im[:] = T["panel"]
        rj = (62, 62, 224)
        x0, y0, x1, y1 = pad, pad, pad + w, pad + h
        im[y0:y0 + bh, x0:x1] = rj if err else _mz(T["panel"], T["borde"], .45)
        for q, c in enumerate(((87, 95, 240), (72, 188, 245), (92, 196, 100))):
            _disco(im, x0 + bh * (.62 + q * .55), y0 + bh / 2, bh * .16, (188, 188, 250) if err else c)
        cx, by, ch = (x0 + x1) / 2, y0 + bh, h - bh
        gris, gris2 = _mz(T["panel"], T["tinta"], .16), _mz(T["panel"], T["tinta"], .08)
        g = max(2, int(w * .024))
        r_ = _rng("vt", tipo)
        if err:
            _tx(im, textos[0], x0 + bh * 2.4, y0 + bh / 2, bh * .48, "Inter-Bold", "#ffffff", 0, w * .6)
            _disco(im, x0 + w * .16, by + ch * .36, w * .072, rj); _ico(im, "alerta", x0 + w * .16, by + ch * .36, w * .09, (255, 255, 255), 1, 3)
            for q, l in enumerate(_parte(textos[1], w * .058, "Inter-SemiBold", w * .62)[:3]):
                _tx(im, l, x0 + w * .29, by + ch * .27 + q * w * .078, w * .058, "Inter-SemiBold", Th["tinta"], -.02)
            _caja(im, x1 - w * .36, y1 - w * .155, x1 - w * .06, y1 - w * .05, w * .02, rj)
            _tx(im, textos[2], x1 - w * .21, y1 - w * .1025, w * .048, "Inter-Bold", "#ffffff", 0, w * .26, "c")
        elif tipo % 6 == 0:                                   # documento
            _caja(im, x0 + w * .08, by + ch * .13, x0 + w * .55, by + ch * .13 + g * 1.8, g, _mz(T["panel"], T["tinta"], .55))
            for q in range(6):
                y = by + ch * (.31 + q * .1)
                _caja(im, x0 + w * .08, y, x0 + w * (.92 if q % 3 != 2 else .60) - w * .05 * r_.rand(), y + g, g / 2, gris)
        elif tipo % 6 == 1:                                   # gráfica
            for q in range(6):
                a_ = .25 + .55 * abs(math.sin(q * 1.3 + 1))
                _caja(im, x0 + w * (.09 + q * .143), y1 - ch * (.13 + .62 * a_), x0 + w * (.18 + q * .143), y1 - ch * .13, w * .012, T["acento"] if q == 4 else gris)
            _caja(im, x0 + w * .06, y1 - ch * .11, x1 - w * .06, y1 - ch * .10, 1, gris)
        elif tipo % 6 == 2:                                   # conversación
            for q, (a_, b_, mio) in enumerate(((.07, .58, 0), (.40, .93, 1), (.07, .46, 0), (.52, .93, 1))):
                y = by + ch * (.09 + q * .22)
                _caja(im, x0 + w * a_, y, x0 + w * b_, y + ch * .16, ch * .06, T["acento"] if mio else gris2)
                _caja(im, x0 + w * (a_ + .05), y + ch * .068, x0 + w * (b_ - .07), y + ch * .068 + g * .8, g / 2, _mz(T["acento"], (255, 255, 255), .7) if mio else gris)
        elif tipo % 6 == 3:                                   # foto
            _foto(im, _paisaje(400, 270, tipo // 6), x0 + w * .05, by + ch * .08, x1 - w * .05, y1 - ch * .18, w * .015)
            _caja(im, x0 + w * .05, y1 - ch * .12, x0 + w * .42, y1 - ch * .12 + g, g / 2, gris)
        elif tipo % 6 == 4:                                   # tabla
            for q in range(5):
                y = by + ch * (.08 + q * .175)
                if q == 0:
                    _caja(im, x0 + w * .05, y - ch * .01, x1 - w * .05, y + ch * .115, w * .012, _mz(T["panel"], T["acento"], .22))
                for c in range(4):
                    _caja(im, x0 + w * (.09 + c * .22), y + ch * .035, x0 + w * (.09 + c * .22 + .09 + .05 * r_.rand()), y + ch * .035 + g, g / 2, gris if q else _mz(T["panel"], T["acento"], .8))
        else:                                                 # avance
            _caja(im, x0 + w * .08, by + ch * .22, x0 + w * .5, by + ch * .22 + g * 1.4, g / 2, _mz(T["panel"], T["tinta"], .5))
            _caja(im, x0 + w * .08, by + ch * .52, x1 - w * .08, by + ch * .52 + g * 2.2, g, gris2)
            _caja(im, x0 + w * .08, by + ch * .52, x0 + w * .66, by + ch * .52 + g * 2.2, g, T["acento"])
        m = np.zeros(im.shape[:2], np.float32); m[y0:y1, x0:x1] = _mrr(w, h, r)
        q = max(1, int(w * .035 / 3))
        sm = cv2.resize(m, (m.shape[1] // q + 1, m.shape[0] // q + 1), interpolation=cv2.INTER_AREA)
        M = np.float32([[1, 0, 0], [0, 1, w * .022 / q]])
        sh = cv2.resize(cv2.GaussianBlur(cv2.warpAffine(sm, M, (sm.shape[1], sm.shape[0])), (0, 0), w * .035 / q), (m.shape[1], m.shape[0])) * .36
        fl = np.zeros_like(m); fl[y0:y1, x0:x1] = _mrr(w, h, r)
        fl[y0 + 1:y1 - 1, x0 + 1:x1 - 1] -= _mrr(w - 2, h - 2, r - 1)
        fl = np.clip(fl, 0, 1)[..., None]
        rgb = im * (1 - fl) + np.array(rj if err else _mz(T["borde"], T["tinta"], .12), np.float32) * fl
        a = m + sh * (1 - m)
        o = np.dstack([rgb * (m / np.maximum(a, 1e-4))[..., None], a * 255]).astype(np.uint8)
        return cv2.GaussianBlur(o, (0, 0), bor) if bor > .4 else o
    return _memo(key, hace)


def _codigo(W, H, u, r, ac):
    """Pared de código inventado, con sangrías y colores de sintaxis."""
    from PIL import Image, ImageDraw
    im = Image.new("RGB", (W, H), (9, 9, 12))
    d = ImageDraw.Draw(im)
    px = max(14, int(.026 * u)); fn = PE.mono_font(px); cw = fn.getlength("0")
    pal = [["si", "para", "mientras", "regresa", "intenta", "función"], ["datos", "clave", "lista", "enlace", "cola", "nodo", "bloque", "firma", "paso", "ruta"], ["0x3F", "0xA1", "404", "500", "0", "1", "255", "null"], ["=", "(", ")", "{", "}", "=>", "!=", ";", "::", "+="]]
    col = [ac, (232, 230, 226), (120, 200, 255), (130, 130, 142)]
    y, sang = int(-px * r.rand()), 0
    while y < H:
        sang = int(np.clip(sang + r.randint(-1, 2), 0, 6))
        x = .03 * W + sang * cw * 3
        d.text((.008 * W, y), "%3d" % r.randint(1, 999), font=fn, fill=(62, 62, 72))
        x += cw * 3
        fin = W * r.uniform(.35, .98)
        mal = r.rand() < .10
        if mal:
            d.rectangle([0, y - 2, W, y + int(px * 1.25)], fill=(96, 18, 22))
        while x < fin:
            c = r.choice(4, p=[.16, .44, .16, .24]); t = pal[c][r.randint(len(pal[c]))]
            d.text((x, y), t, font=fn, fill=(255, 210, 205) if mal else col[c])
            x += cw * (len(t) + 1)
        y += int(px * 1.42)
    return cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2BGR)


def is_ventanas(R, s, i, k):
    W, H = R.W, R.H
    u = PE.corto(W, H)
    T, Th = _tema(s)
    v = PE.fmt(W, H) == "v"
    dur, n = s["dur"], s.get("cuantas", 22)
    t_clic, t_err = s.get("clic", 10), s.get("error_en", int(dur * .56))
    t_cod = s.get("codigo_en", int(dur * .84))
    if i >= t_cod:                                            # ráfaga de código: cambia cada 2 cuadros, sin destello a blanco
        j = (i - t_cod) // 2
        f = _codigo(W, H, u, _rng("cod", k, j), T["acento"][::-1])
        if j % 3 == 2:
            f = cv2.addWeighted(f, .75, np.full_like(f, _mz(T["acento"], (0, 0, 60), .5)), .25, 0)
        f = cv2.add(f, cv2.resize(cv2.GaussianBlur(cv2.resize(f, (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), 3), (W, H)) // 2)
        return _alumbra(f, borde=.45)
    f = _halo_fondo(W, H, T["fondo"], (255, 255, 255) if _luma(T["fondo"]) > .5 else T["acento"], .5, .45, .45 if _luma(T["fondo"]) > .5 else .14)
    cx0, cy0 = .5 * W, .47 * H
    # --- la aplicación de donde sale todo: icono grande con su botón
    lado = (.30 if v else .24) * u
    pul = max(0.0, 1 - abs(i - t_clic - 1) / 4.0)
    l = lado * (1 - .06 * pul)
    esc = PE.EASE["out"](PE.clamp((i + 4) / 9.0))
    ya = cy0 - lado * .30
    _caja(f, cx0 - l / 2 * esc, ya - l / 2 * esc, cx0 + l / 2 * esc, ya + l / 2 * esc, l * .24, [_mz(T["acento"], (255, 255, 255), .16), _mz(T["acento"], (0, 0, 0), .06)], 1.0, None, 0, .36, .05 * u)
    _ico(f, s.get("icono", "carpeta"), cx0, ya, l * .56 * esc, PE.hex2bgr(_sobre(T["acento"])), 1, 1.7)
    bt = s.get("boton", "Abrir")
    px = .046 * u if v else .034 * u
    bw, yb = min(_anc(bt, px, "Inter-Bold") + px * 2.6, .86 * W), ya + lado * .5 + px * 2.1
    _caja(f, cx0 - bw / 2, yb - px * 1.15, cx0 + bw / 2, yb + px * 1.15, px * 1.15, _mz(T["tinta"], T["acento"], .35 * pul), 1.0, None, 0, .22, .02 * u)
    _tx(f, bt, cx0, yb, px, "Inter-Bold", _hx(T["panel"]), -.01, bw - px * 1.6, "c")
    # --- enjambre: salen del clic hacia afuera, las del frente más grandes; las lejanas, algo borrosas
    r = _rng("ven", k)
    orden, oro = [], 2.399963
    for q in range(n):
        z = .42 + .85 * ((q * .618 + r.uniform(0, .18)) % 1.0)
        rad = math.sqrt((q + .7) / n)
        a = q * oro + r.uniform(-.2, .2)
        orden.append((z, q, .5 + rad * math.cos(a) * .52, .48 + rad * math.sin(a) * (.50 if not v else .44)))
    orden.sort()
    tx = (s.get("error_titulo", "Error"), s.get("error_texto", "No se pudo guardar el archivo"), s.get("error_boton", "Aceptar"))
    paso = max(.6, (t_err - t_clic - 8) / float(max(1, n)))
    base = (.60 if v else .40) * u
    for z, q, x, y in orden:
        t0 = t_clic + 2 + q * paso
        if i < t0:
            continue
        e = PE.EASE["out"](PE.clamp((i - t0 + 1) / 9.0))
        te = t_err + (q * 5) % 12 * .8                        # cada una se vuelve error a su tiempo
        err = i >= te
        sp = _vent(q, err, base * z, T, Th, tx, max(0.0, (.62 - z) * .010 * u))
        d = 1 + .0016 * (i - t0) * z                          # deriva hacia la cámara
        cx, cy = cx0 + (x * W - cx0) * e * d, cy0 + (y * H - cy0) * e * d
        es = (.18 + .82 * e) * (1 + .10 * max(0.0, 1 - (i - te) / 4.0) * err)
        if err and i - te < 5:
            cx += math.sin((i - te) * 2.6) * .008 * u
        _sprite(f, sp, cx, cy, PE.clamp((i - t0 + 1) / 3.0), es if abs(es - 1) > .012 else 1.0)
    if 0 <= i - t_err < 10:                                   # el tono entero se va al rojo un momento
        a = .26 * (1 - (i - t_err) / 10.0)
        f = cv2.addWeighted(f, 1 - a, np.full_like(f, (48, 40, 214)), a, 0)
    cl = 1 - PE.clamp((i - t_clic) / 9.0) if i >= t_clic else 0
    p = PE.EASE["inout"](PE.clamp(i / float(max(1, t_clic - 1))))
    _cursor(f, PE.lerp(.80 * W, cx0 + bw * .22, p), PE.lerp(.78 * H, yb + px * .2, p), u, cl, s=.085 if v else .064, tono=T["acento"])
    return f


# ----------------------------------------------------------------------------- diagrama en ventana
def _icono_de(t, q, n):
    t = t.lower()
    for ks, ic in ((("pregunt", "duda", "¿"), "pregunta"), (("busc", "encuentr", "investig"), "lupa"), (("compar", "eval", "revis"), "comparar"), (("respon", "contest", "habl", "mensaj"), "burbuja"),
                   (("escrib", "redact", "guion", "texto"), "texto"), (("grab", "voz"), "micro"), (("public", "envía", "envia", "manda", "entrega"), "enviar"), (("mide", "dato", "anali", "result"), "datos"),
                   (("idea", "crea", "genera", "diseñ"), "chispa"), (("listo", "aprueb", "decid", "fin"), "visto"), (("sub", "carga"), "subir"), (("guard", "archiv"), "carpeta"), (("edit", "cort"), "tijeras"), (("lee", "document"), "hoja"),
                   (("tiempo", "espera", "agenda"), "reloj"), (("client", "equipo", "person"), "equipo")):
        if any(x in t for x in ks):
            return ic
    return "visto" if q == n - 1 else ["chispa", "capas", "ajustes", "datos", "ojo", "hoja"][q % 6]


def is_diagrama(R, s, i, k):
    W, H = R.W, R.H
    u = PE.corto(W, H)
    T, Th = _tema(s)
    v = PE.fmt(W, H) != "h"
    f = _halo_fondo(W, H, T["fondo"], (255, 255, 255) if _luma(T["fondo"]) > .5 else T["acento"], .5, .4, .4 if _luma(T["fondo"]) > .5 else .12)
    wx0, wy0, wx1, wy1 = (.05 * W, .085 * H, .95 * W, .80 * H) if v else (.055 * W, .075 * H, .945 * W, .925 * H)
    bh_ = _ventana(f, wx0, wy0, wx1, wy1, T, u, s.get("titulo", "cómo funciona"), barra=.075 if v else .052)
    pd = .042 * u                                             # papel de puntos dentro de la ventana
    for y in np.arange(wy0 + bh_ + pd * .8, wy1 - pd * .4, pd):
        for x in np.arange(wx0 + pd * .8, wx1 - pd * .4, pd):
            cv2.circle(f, (int(x), int(y)), max(1, int(.0018 * u)), _mz(T["borde"], T["tinta"], .06), -1, cv2.LINE_AA)
    cajas = list(s.get("cajas", ["Pregunta", "Busca", "Compara", "Responde"]))[:8]
    n = len(cajas)
    ini = s.get("inicio", 8)
    cada = s.get("cada", max(5, int(s["dur"] * .56 / n)))
    ix0, iy0, ix1, iy1 = wx0 + .05 * u, wy0 + bh_ + .05 * u, wx1 - .05 * u, wy1 - .05 * u
    pts = []
    if v:                                                     # escalera de ida y vuelta hacia abajo
        ph = (iy1 - iy0) / n
        ch, cw = min(ph * .62, .22 * u), min(.66 * (ix1 - ix0), .60 * u)
        for q in range(n):
            pts.append((ix0 + cw / 2 if q % 2 == 0 else ix1 - cw / 2, iy0 + ph * (q + .5)))
    else:                                                     # un renglón; con más de 4, dos renglones en serpentina
        filas = 1 if n <= 4 else 2
        por = int(math.ceil(n / float(filas)))
        pw = (ix1 - ix0) / por
        cw, ch = min(pw * .80, .42 * u), min((iy1 - iy0) / filas * .60, .38 * u)
        for q in range(n):
            fl, c = divmod(q, por)
            c = c if fl % 2 == 0 else por - 1 - c
            zg = (.105 * H if c % 2 else -.105 * H) if filas == 1 and n > 1 else 0
            pts.append((ix0 + pw * (c + .5), iy0 + (iy1 - iy0) * (fl + .5) / filas + zg))
    g = max(2, int(.0042 * u))
    gris = _mz(T["panel"], T["tinta"], .62)

    def camino(a_, b_):
        """Conector curvo entre bordes de cajas; devuelve los puntos."""
        dx, dy = b_[0] - a_[0], b_[1] - a_[1]
        if v or abs(dy) > abs(dx) * 1.2:
            sy = 1 if dy > 0 else -1
            p0, p3 = np.array([a_[0] + (dx * .22 if v else 0), a_[1] + sy * ch / 2]), np.array([b_[0] - (dx * .22 if v else 0), b_[1] - sy * (ch / 2 + .012 * u)])
            m = (p3[1] - p0[1]) * .7
            p1, p2 = p0 + (0, m), p3 - (0, m)
        else:
            sx = 1 if dx > 0 else -1
            p0, p3 = np.array([a_[0] + sx * cw / 2, a_[1]]), np.array([b_[0] - sx * (cw / 2 + .012 * u), b_[1]])
            m = (p3[0] - p0[0]) * .6
            p1, p2 = p0 + (m, 0), p3 - (m, 0)
        t = np.linspace(0, 1, 40)[:, None]
        return (1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * p1 + 3 * (1 - t) * t * t * p2 + t ** 3 * p3

    act = min(n - 1, max(0, (i - ini) // cada))
    for q in range(1, n):
        t0 = ini + q * cada - max(3, cada * .55)
        e = PE.EASE["inout"](PE.clamp((i - t0) / max(3.0, cada * .5)))
        if e <= 0:
            continue
        c = camino(pts[q - 1], pts[q])
        m = max(2, int(len(c) * e))
        cv2.polylines(f, [np.int32(np.round(c[:m] * 8))], False, gris, g, cv2.LINE_AA, 3)
        d = c[m - 1] - c[max(0, m - 4)]
        d = d / max(1e-3, np.linalg.norm(d)); o = np.array([-d[1], d[0]]); tip = c[m - 1] + d * .010 * u
        cv2.fillPoly(f, [np.int32(np.round(np.array([tip, tip - d * .026 * u + o * .012 * u, tip - d * .019 * u, tip - d * .026 * u - o * .012 * u]) * 8))], gris, cv2.LINE_AA, 3)
        if e >= 1:                                            # un punto de luz viaja por lo ya conectado
            j = (i * 1.1 + q * 13) % 40
            _disco(f, *c[int(j)], .0085 * u, T["acento"])
    for q in range(n):
        t0 = ini + q * cada
        if i < t0:
            continue
        e = _rebote((i - t0 + 1) / 8.0)
        cx, cy = pts[q]
        ult = q == n - 1
        w2, h2 = cw / 2 * (.72 + .28 * e), ch / 2 * (.72 + .28 * e)
        a = PE.clamp((i - t0 + 1) / 3.0)
        fon = T["acento"] if ult else T["panel"]
        tin = _sobre(T["acento"]) if ult else Th["tinta"]
        _caja(f, cx - w2, cy - h2, cx + w2, cy + h2, .024 * u, fon, a, T["tinta"] if not ult else _mz(T["acento"], (0, 0, 0), .25), g, .20, .024 * u)
        if q == act and not ult:
            _caja(f, cx - w2 - g * 1.6, cy - h2 - g * 1.6, cx + w2 + g * 1.6, cy + h2 + g * 1.6, .028 * u, None, a * .9, T["acento"], g)
        ic = (s.get("iconos") or [None] * n)[q] if q < len(s.get("iconos") or [None] * n) else None
        ic = ic or _icono_de(cajas[q], q, n)
        if v:                                                 # icono a la izquierda del nombre
            ri = min(ch * .27, .048 * u)
            _disco(f, cx - cw / 2 + ch * .42, cy, ri * 1.18, (255, 255, 255) if ult else T["acento"], a * (.22 if ult else .16))
            _ico(f, ic, cx - cw / 2 + ch * .42, cy, ri * 1.5, PE.hex2bgr(tin) if ult else T["acento"], a)
            _tx(f, cajas[q], cx - cw / 2 + ch * .80, cy, min(.050 * u, ch * .34), "Inter-Bold", tin, -.025, cw - ch * .98, "l", a)
        else:
            ri = min(ch * .19, .044 * u)
            _disco(f, cx, cy - ch * .16, ri * 1.35, (255, 255, 255) if ult else T["acento"], a * (.22 if ult else .16))
            _ico(f, ic, cx, cy - ch * .16, ri * 1.7, PE.hex2bgr(tin) if ult else T["acento"], a)
            _tx(f, cajas[q], cx, cy + ch * .26, min(.040 * u, ch * .20), "Inter-Bold", tin, -.025, cw * .86, "c", a)
    if i > s.get("hierve_desde", int(s["dur"] * .72)):        # ebullición: todo el dibujo tiembla como línea a mano, 10 veces por segundo
        r = _rng("hv", k, i // 3)
        am = s.get("hierve", .0030) * u
        gw, gh = (22, 13) if W >= H else (13, 22)
        dx = cv2.resize(r.uniform(-1, 1, (gh, gw)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC) * am
        dy = cv2.resize(r.uniform(-1, 1, (gh, gw)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC) * am
        gx, gy = _memo(("mg", W, H), lambda: [a.astype(np.float32) for a in np.meshgrid(np.arange(W), np.arange(H))])
        den = _memo(("den", W, H, v, int(bh_)), lambda: cv2.GaussianBlur(cv2.rectangle(np.zeros((H, W), np.float32), (int(wx0 + .05 * u), int(wy0 + bh_ + .05 * u)), (int(wx1 - .05 * u), int(wy1 - .05 * u)), 1.0, -1), (0, 0), .018 * u))
        dx, dy = dx * den, dy * den                           # la ventana no tiembla: solo lo dibujado dentro
        f = cv2.remap(f, gx + dx, gy + dy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    p1 = np.array(pts[act]) + (cw * .36, ch * .34)
    p0 = np.array(pts[act - 1]) + (cw * .36, ch * .34) if act else np.array([wx1 - .1 * u, wy1 - .06 * u])
    lo = i - ini - act * cada
    e = _mov(lo, -4, 7) if i >= ini else 0
    if act + 1 < n and i >= ini and lo > cada - 5:
        p0, p1, e = p1, np.array(pts[act + 1]) + (cw * .36, ch * .34), _mov(lo - cada, -5, 8)
    c = p0 * (1 - e) + p1 * e
    _cursor(f, c[0], c[1], u, 1 - PE.clamp(lo / 7.0) if i >= ini and lo < 7 else 0, s=.055 if v else .042, tono=T["acento"])
    ab = s.get("abre", 8)                                     # iris rectangular de entrada
    if i < ab:
        e = PE.EASE["out"]((i + 1) / float(ab))
        m = np.zeros((H, W), np.uint8)
        cv2.rectangle(m, (int(W / 2 - W / 2 * e), int(H / 2 - H / 2 * e)), (int(W / 2 + W / 2 * e), int(H / 2 + H / 2 * e)), 255, -1)
        f[m == 0] = T["acento"] if s.get("iris", "acento") == "acento" else T["tinta"]
    return f


# ----------------------------------------------------------------------------- recorrido de capturas con trama
def _trama(img, u, celda=.012, fondo=(245, 240, 230), tinta=(25, 22, 20), giro=18):
    """Medio tono de puntos redondos en retícula girada (como impreso), con borde suave."""
    H, W = img.shape[:2]
    c = max(4.0, celda * u)
    g = cv2.GaussianBlur(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY), (0, 0), c * .32).astype(np.float32) / 255.0
    g = np.clip((g - .5) * 1.12 + .52, 0, 1)
    a = math.radians(giro)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    p, q = (xx * math.cos(a) + yy * math.sin(a)) / c, (-xx * math.sin(a) + yy * math.cos(a)) / c
    d = np.hypot(p - np.floor(p) - .5, q - np.floor(q) - .5)
    dot = np.clip((np.sqrt(np.clip(1 - g, 0, 1)) * .74 - d) * c * .85 + .5, 0, 1)[..., None]
    fib = (_rng("fib", W, H).rand(H, W).astype(np.float32)[..., None] - .5) * 7
    return np.clip((np.array(fondo, np.float32) + fib) * (1 - dot) + np.array(tinta, np.float32) * dot, 0, 255).astype(np.uint8)


def is_trama(R, s, i, k):
    W, H = R.W, R.H
    u = PE.corto(W, H)
    v = PE.fmt(W, H) == "v"
    caps = s["capturas"]
    cada = s.get("cada", 14)
    n = min(len(caps) - 1, i // cada)
    loc = i - n * cada
    pap, tin = PE.hex2bgr(s.get("papel", "#f3eee2")), PE.hex2bgr(s.get("tinta", "#191613"))

    def hace():
        im = R.source(caps[n]).frame(0)
        kx = max(W * 1.5 / im.shape[1], H * 1.5 / im.shape[0])
        an = int(W * 2.1 / kx)
        if im.shape[1] > an:                                  # solo la parte que alcanza a verse (importa en vertical)
            x0 = int((im.shape[1] - an) * .30); im = im[:, x0:x0 + an]
        return _trama(cv2.resize(im, None, fx=kx, fy=kx, interpolation=cv2.INTER_CUBIC), u, s.get("celda", .0105), pap, tin)
    big = _memo(("tr", caps[n], W, H, s.get("celda"), pap, tin), hace)
    r = _rng("trm", k, n)
    salto = loc // s.get("salto", 5)                          # el paneo avanza a saltos y deriva entre salto y salto
    der = (loc % s.get("salto", 5)) * .0022
    dx, dy = r.choice([-1, 1]) * (.045 * salto + der), r.choice([-1, 1]) * (.028 * salto + der)
    ax, ay = r.uniform(-.15, .15) - dx * .5, r.uniform(-.10, .10) - dy * .5
    e = PE.EASE["out"](PE.clamp((loc + 1) / 5.0))
    q = PE.quad(big.shape[1], big.shape[0], W, H, 1.52 + .10 * (1 - e), ax + dx, ay + dy, r.uniform(-4, 4), r.uniform(-12, 12), r.choice([-1, 1]) * r.uniform(8, 17), "cover", None)
    f = PE.warp(big, q, W, H, cv2.BORDER_REFLECT_101)
    f = _enfoca(f, .8, .5, .5, .40 if not v else .52)
    f = _alumbra(f, cx=.5 + .22 * math.cos(n * 2.1), cy=.32, borde=.66, centro=1.03)
    x0s, y0s, x1s, y1s = PE.area_segura(W, H)
    pal = s.get("palabras", [])
    cy = H * (.5 if not v else .46)
    if n < len(pal) and pal[n]:                               # la palabra va impresa en una banda: siempre se lee
        ac = PE.hex2bgr(s.get("acento", "#ff3d2e"))
        px = int(s.get("alto", .16) * u * (1.0 if not v else 1.12))
        px = int(min(px, px * ((x1s - x0s) * W - px * .7) / max(1.0, _anc(pal[n], px, "Black", -.045))))
        cap, _ = _cap("Black", px)
        w = min(_anc(pal[n], px, "Black", -.045), (x1s - x0s) * W - px * .7)
        bw, bh = int(w + px * .62), int(cap + px * .52)
        sp = np.zeros((bh, bw, 3), np.uint8); sp[:] = ac
        _tx(sp, pal[n], bw / 2.0, bh / 2.0, px, "Black", s.get("color_palabra", _sobre(ac)), -.045, w + 2, "c")
        gz = (_rng("tnt", n).rand(bh, bw).astype(np.float32)[..., None] - .5) * 16
        sp = np.dstack([np.clip(sp + gz, 0, 255).astype(np.uint8), np.full((bh, bw), 255, np.uint8)])
        p = int(px * .5)
        sp = cv2.copyMakeBorder(sp, p, p, p, p, cv2.BORDER_CONSTANT, value=(0, 0, 0, 0))
        M = cv2.getRotationMatrix2D((sp.shape[1] / 2.0, sp.shape[0] / 2.0), (2.2 if n % 2 else -2.2), 1.0)
        z = 1 + .22 * (1 - PE.EASE["out"](PE.clamp((loc + 1) / 4.0)))
        sp = cv2.warpAffine(sp, M, (sp.shape[1], sp.shape[0]), flags=cv2.INTER_CUBIC)
        _sombra(f, W / 2 - bw / 2, cy - bh / 2, W / 2 + bw / 2, cy + bh / 2, 4, .02 * u, .45)
        PE.blit(f, sp, W / 2, cy, 1.0, z if z > 1.004 else 1.0)
        ax_, ay_ = W / 2 + bw * .5 - px * .1, cy + bh * .5
    else:
        ax_, ay_ = W * (.5 + r.uniform(-.2, .2)), H * (.5 + r.uniform(-.15, .2))
    e = _mov(loc, -2, 9, "out")
    _cursor(f, PE.lerp(ax_ + .22 * u, ax_, e), PE.lerp(ay_ + .16 * u, ay_, e), u, 1 - PE.clamp((loc - 4) / 7.0) if loc >= 4 else 0, s=.10 if v else .075, tono=(255, 255, 255))
    return f


# ----------------------------------------------------------------------------- entrar en la pantalla
def _cam3(P, tgt, D, az, el, foc, W, H, alza=0.0):
    """Proyecta puntos 3D (x derecha, y arriba, z hacia la cámara) desde una cámara que orbita tgt a distancia D."""
    a, b = math.radians(az), math.radians(el)
    pos = np.array(tgt) + D * np.array([math.sin(a) * math.cos(b), math.sin(b), math.cos(a) * math.cos(b)])
    z = (pos - np.array(tgt)) / D
    x = np.array([math.cos(a), 0, -math.sin(a)])
    y = np.cross(z, x)
    q = np.asarray(P, np.float64) - pos
    d = np.maximum(-(q @ z), .05)
    return np.stack([W / 2 + foc * (q @ x) / d, H / 2 + alza - foc * (q @ y) / d], 1).astype(np.float32)


def _cara3(f, tex, q, luz=1.0, a=1.0):
    """Pega una textura BGRA (o BGR) en el cuadrilátero q (px), solo en su zona."""
    H, W = f.shape[:2]
    x0, y0 = np.floor(q.min(0)).astype(int) - 1; x1, y1 = np.ceil(q.max(0)).astype(int) + 2
    x0, y0, x1, y1 = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
    if x1 - x0 < 2 or y1 - y0 < 2:
        return
    h, w = tex.shape[:2]
    if tex.shape[2] == 3:
        tex = np.dstack([tex, np.full((h, w), 255, np.uint8)])
    M = cv2.getPerspectiveTransform(np.float32([[0, 0], [w, 0], [w, h], [0, h]]), np.float32(q - (x0, y0)))
    red = max(np.linalg.norm(q[1] - q[0]), np.linalg.norm(q[2] - q[1])) / float(max(w, h))
    g = cv2.warpPerspective(tex, M, (x1 - x0, y1 - y0), flags=cv2.INTER_AREA if red < .5 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    _mezcla(f[y0:y1, x0:x1], cv2.convertScaleAbs(g[..., :3], alpha=luz), cv2.convertScaleAbs(g[..., 3], alpha=a) if a < 1 else g[..., 3])


def _mancha(W, H, q, sig, a=1.0):
    """Máscara suave (uint8, tamaño del cuadro) de un polígono: sombras y resplandores sobre la mesa."""
    s = 8
    m = np.zeros((H // s + 1, W // s + 1), np.uint8)
    cv2.fillPoly(m, [np.int32(np.round(q / s))], 255, cv2.LINE_AA)
    return cv2.convertScaleAbs(cv2.resize(cv2.GaussianBlur(m, (0, 0), max(.8, sig / s)), (W, H), interpolation=cv2.INTER_LINEAR), alpha=a)


def _tapa_luz(f, m):
    """Sombra: multiplica por 1 − máscara."""
    return cv2.multiply(f, 255 - cv2.merge([m] * 3), scale=1 / 255.0)


def _suma_luz(f, m, col):
    """Luz: suma un color por una máscara."""
    return cv2.add(f, cv2.merge([cv2.convertScaleAbs(m, alpha=float(c) / 255.0) for c in col]))


def _tex_teclado(w, h, metal):
    def hace():
        t = np.linspace(0, 1, h, dtype=np.float32)[:, None, None]
        im = np.clip(np.array(metal, np.float32) * (.82 + .30 * t) + ((_rng("tk", w).rand(h, w).astype(np.float32) - .5) * 5)[..., None], 0, 255).astype(np.uint8)
        x0, y0, x1, y1 = w * .07, h * .09, w * .93, h * .60
        _caja(im, x0 - w * .008, y0 - w * .008, x1 + w * .008, y1 + w * .008, w * .014, _mz(metal, (0, 0, 0), .42))
        fil = [[1] * 14, [1.5] + [1] * 11 + [1.5], [1.8] + [1] * 10 + [2.2], [2.3] + [1] * 9 + [2.7], [1.2, 1.2, 1.2, 1.4, 5.4, 1.4, 1.2, 1.0]]
        fh = (y1 - y0) / len(fil)
        for q, fl in enumerate(fil):
            x, tot = x0, float(sum(fl))
            for c in fl:
                cw = (x1 - x0) * c / tot
                _caja(im, x + w * .0032, y0 + q * fh + w * .0032, x + cw - w * .0032, y0 + (q + 1) * fh - w * .0032, w * .007, [(46, 42, 42), (30, 27, 27)])
                x += cw
        _caja(im, w * .33, h * .66, w * .67, h * .94, w * .012, _mz(metal, (255, 255, 255), .05), 1.0, _mz(metal, (0, 0, 0), .22), 2)
        return np.dstack([im, (_mrr(w, h, int(w * .02)) * 255).astype(np.uint8)])
    return _memo(("tec", w, h, metal), hace)


def is_entrar(R, s, i, k):
    W, H = R.W, R.H
    u = PE.corto(W, H)
    v = PE.fmt(W, H) == "v"
    dur = s["dur"]
    enc = s.get("enciende", int(dur * .28))
    disp = s.get("dispositivo", "celular" if v else "laptop")
    fon = PE.hex2bgr(s.get("fondo", "#17161a"))
    lap = disp == "laptop"
    asp = (W / float(H)) if not (lap and v) else 1.5
    foc = 1.5 * max(W, H)
    sw = 1.6 if lap else (1.6 * min(1.0, asp))
    sh = sw / asp
    e = PE.EASE["inout"](PE.clamp((i - enc - 3) / float(max(1, dur - enc - 3 - s.get("lleno", 4)))))
    ab = PE.EASE["out"](PE.clamp((i + 2) / float(max(4, enc))))
    # --- encuadre final: la pantalla llena el cuadro exacto y de frente
    Dl = min(foc * sw / float(W), foc * sh / float(H)) * .992
    bz = (.045, .05, .085) if lap else (.045, .045, .045)      # lados, arriba, abajo
    hy = (bz[2] + sh / 2) if lap else 0.0
    if lap:
        D0, az0, el0, tg0 = foc * 1.75 / (s.get("ancho", .50 if not v else .92) * W), PE.lerp(-26, -15, ab), 17.0, (0, .34, .16)
    else:
        D0, az0, el0, tg0 = foc * (sw + .1) / ((.64 if v else .5) * W), PE.lerp(-44, -24, ab), 9.0, (0, -.02, 0)
    D = math.exp(PE.lerp(math.log(D0), math.log(Dl), e))
    az, el = az0 * (1 - e), el0 * (1 - e)
    tg = tuple(PE.lerp(a, b, e) for a, b in zip(tg0, (0, hy, 0)))
    P = lambda pts: _cam3(pts, tg, D, az, el, foc, W, H, (0 if v else .02 * H) * (1 - e))
    # --- estudio: mesa con un charco de luz
    luz_ = _mz(fon, (190, 205, 232), .34)
    f = _halo_fondo(W, H, _mz(fon, (0, 0, 0), .35), luz_, .5 if lap else .30, .52 if lap else .30, 1.0, .62 if not v else .70)
    on = PE.clamp((i - enc) / 4.0) if i >= enc else 0.0
    parp = 1.0 if i - enc not in (1,) else .45                  # un parpadeo al encender
    cont = None
    if on > 0:
        cw_, ch_ = (W, H) if not (lap and v) else (int(H * asp), H)
        cont = _src(R, s, i, cw_, ch_, zoom=(1.0, 1.0))
        prom = np.array(cv2.mean(cv2.resize(cont, (32, 18), interpolation=cv2.INTER_AREA))[:3], np.float32)
        prom = prom * (150 / max(60.0, float(prom.max())))
    metal = PE.hex2bgr(s.get("metal", "#8d8b90" if lap else "#77757d"))
    dep = 1.12
    if lap:
        x = sw / 2 + bz[0]
        alt = bz[2] + sh + bz[1]
        fi = math.radians(PE.lerp(PE.lerp(38, 104, ab), 90, e))
        L3 = lambda px_, py_: (px_, py_ * math.sin(fi), py_ * math.cos(fi))
        base = P([(-x, 0, 0), (x, 0, 0), (x, 0, dep), (-x, 0, dep)])
        som = P([(-x * 1.02, -.05, -.05), (x * 1.02, -.05, -.05), (x * 1.04, -.05, dep * 1.06), (-x * 1.04, -.05, dep * 1.06)])
        esc = float(np.linalg.norm(base[2] - base[3])) / (2 * x)
        f = _tapa_luz(_tapa_luz(f, _mancha(W, H, som, .10 * esc, .55)), _mancha(W, H, som, .025 * esc, .45))
        if on > 0:                                            # la pantalla baña la mesa
            re = P([(-x * 1.25, -.05, dep * .2), (x * 1.25, -.05, dep * .2), (x * 1.5, -.05, dep * 2.0), (-x * 1.5, -.05, dep * 2.0)])
            f = _suma_luz(f, _mancha(W, H, re, .30 * esc, .40 * on * parp), prom)
        frente = P([(-x, 0, dep), (x, 0, dep), (x * .985, -.055, dep * .985), (-x * .985, -.055, dep * .985)])
        cv2.fillPoly(f, [np.int32(np.round(frente * 16))], _mz(metal, (0, 0, 0), .45), cv2.LINE_AA, 4)
        lado_ = P([(-x, 0, 0), (-x, 0, dep), (-x * .985, -.055, dep * .985), (-x * .985, -.055, 0)]) if az < 0 else P([(x, 0, 0), (x, 0, dep), (x * .985, -.055, dep * .985), (x * .985, -.055, 0)])
        cv2.fillPoly(f, [np.int32(np.round(lado_ * 16))], _mz(metal, (0, 0, 0), .60), cv2.LINE_AA, 4)
        tk = _tex_teclado(1500, int(1500 * dep / (2 * x)), metal)
        _cara3(f, tk, base, .50)
        cv2.polylines(f, [np.int32(np.round(base[2:4] * 16))], False, _mz(metal, (255, 255, 255), .25), max(1, int(.012 * esc)), cv2.LINE_AA, 4)
        if on > 0:                                            # y el teclado, más cerca de la bisagra
            g = _memo(("gl", 300), lambda: (np.outer(np.linspace(1, .05, 200) ** 1.6, np.sin(np.linspace(.25, math.pi - .25, 300)) ** .6) * 255).astype(np.uint8))
            gl = np.dstack([cv2.merge([np.clip(prom[c] * 1.0, 0, 255).astype(np.uint8) * np.ones_like(g) for c in range(3)]), (g * (.62 * on * parp)).astype(np.uint8)])
            capa = f.copy(); _cara3(capa, gl, base)
            f = cv2.max(f, cv2.addWeighted(f, .35, capa, .75, 0))
        # bisagra, marco y vidrio de la tapa
        LW = 1500; LH = int(LW * alt / (2 * x))

        def tapa():
            t = np.zeros((LH, LW, 3), np.uint8); t[:] = (20, 18, 18)
            g_ = max(3, LW // 260)
            _caja(t, 0, 0, LW, LH, LW * .022, (20, 18, 18), 1.0, _mz(metal, (0, 0, 0), .18), g_)
            _disco(t, LW / 2, LH * bz[1] / alt * .52, LW * .0035, (52, 48, 48))
            return np.dstack([t, (_mrr(LW, LH, int(LW * .022)) * 255).astype(np.uint8)])
        tq = P([L3(-x, alt), L3(x, alt), L3(x, 0), L3(-x, 0)])
        _cara3(f, _memo(("tapa", LW, LH, metal), tapa), tq)
        cv2.line(f, tuple(np.int32(PE.lerp(tq[3], tq[2], .10))), tuple(np.int32(PE.lerp(tq[3], tq[2], .90))), (12, 11, 11), max(2, int(.026 * esc)), cv2.LINE_AA)
        pq = P([L3(-sw / 2, bz[2] + sh), L3(sw / 2, bz[2] + sh), L3(sw / 2, bz[2]), L3(-sw / 2, bz[2])])
        rad = .0
    else:
        bx, by, gr, rd = sw / 2 + bz[0], sh / 2 + bz[1], .085, .15
        Q = lambda z_, mx=1.0: P([(-bx * mx, by * mx, z_), (bx * mx, by * mx, z_), (bx * mx, -by * mx, z_), (-bx * mx, -by * mx, z_)])
        fr = Q(0)
        esc = float(np.linalg.norm(fr[1] - fr[0])) / (2 * bx)
        dx_, dy_ = .16 * esc * (1 - e), .20 * esc * (1 - e)
        f = _tapa_luz(f, _mancha(W, H, fr + (dx_, dy_), .16 * esc, .62))
        if on > 0:                                            # halo de color en el fondo
            f = _suma_luz(f, _mancha(W, H, Q(0, 1.12), .42 * esc, .42 * on * parp), prom)
        PW, PH = 900, int(900 * by / bx)
        rp = int(rd / (2 * bx) * PW)

        def canto(c0):
            t = np.zeros((PH, PW, 3), np.uint8); t[:] = c0
            return np.dstack([t, (_mrr(PW, PH, rp) * 255).astype(np.uint8)])
        cap = 9
        for q in range(cap if e < .9 else 0, 0, -1):                           # grosor: capas del canto, con brillo en la orilla
            t = q / float(cap)
            c0 = _mz(metal, (0, 0, 0), .42) if .15 < t < .85 else _mz(metal, (255, 255, 255), .28)
            _cara3(f, _memo(("canto", PW, PH, c0), lambda: canto(c0)), Q(-gr * t))

        def frente():
            t = np.zeros((PH, PW, 3), np.uint8); t[:] = (14, 12, 12)
            _caja(t, 0, 0, PW, PH, rp, (14, 12, 12), 1.0, _mz(metal, (255, 255, 255), .22), 5)
            return np.dstack([t, (_mrr(PW, PH, rp) * 255).astype(np.uint8)])
        _cara3(f, _memo(("frente", PW, PH, metal), frente), fr)
        pq = P([(-sw / 2, sh / 2, .001), (sw / 2, sh / 2, .001), (sw / 2, -sh / 2, .001), (-sw / 2, -sh / 2, .001)])
        rad = (rd - bz[0]) * PE.clamp((.93 - e) / .25)
    # --- la pantalla: apagada con reflejo, o encendida (quemada y baja)
    if cont is None:
        def ref():
            t = np.zeros((400, int(400 * asp), 3), np.uint8); t[:] = (17, 15, 15)
            m = np.zeros(t.shape[:2], np.float32); w_ = t.shape[1]
            cv2.fillPoly(m, [np.int32([[w_ * .50, 0], [w_ * .82, 0], [w_ * .42, 400], [w_ * .10, 400]])], 1.0, cv2.LINE_AA)
            cv2.fillPoly(m, [np.int32([[w_ * .88, 0], [w_ * .93, 0], [w_ * .53, 400], [w_ * .48, 400]])], .7, cv2.LINE_AA)
            m = cv2.GaussianBlur(m, (0, 0), 3) * np.linspace(1, .15, 400, dtype=np.float32)[:, None]
            return (t + m[..., None] * np.array((40, 36, 34), np.float32)).astype(np.uint8)
        t = _memo(("ref", asp), ref)
        _cara3(f, np.dstack([t, (_mrr(t.shape[1], t.shape[0], int(rad / sw * t.shape[1])) * 255).astype(np.uint8)]) if rad > 0 else t, pq)
        return _alumbra(f, borde=.80)
    br = (1 + 1.1 * (1 - PE.clamp((i - enc) / 7.0))) * parp
    if rad > 0:
        cont = np.dstack([cont, (_mrr(cont.shape[1], cont.shape[0], int(rad / sw * cont.shape[1])) * 255).astype(np.uint8)])
    g = f.copy()
    _cara3(g, cont, pq, br, on)
    if e < .98:                                               # resplandor de la pantalla sobre el lente
        sm = cv2.resize(g, (W // 8, H // 8), interpolation=cv2.INTER_AREA)
        ms = np.zeros(sm.shape[:2], np.uint8); cv2.fillPoly(ms, [np.int32(pq / 8)], 255)
        gl = cv2.GaussianBlur(cv2.bitwise_and(sm, sm, mask=ms), (0, 0), u / 8 * .045)
        g = cv2.add(g, cv2.resize(cv2.convertScaleAbs(gl, alpha=.38 * (1 - e)), (W, H), interpolation=cv2.INTER_LINEAR))
    al = _alumbra(g, borde=.80)
    return cv2.addWeighted(al, 1 - e, g, e, 0) if e > 0 else al


# ----------------------------------------------------------------------------- tutorial: resultado arriba, proceso abajo
def is_tutorial(R, s, i, k):
    W, H = R.W, R.H
    u = PE.corto(W, H)
    T, Th = _tema(s, True)
    v = PE.fmt(W, H) != "h"
    dur = s["dur"]
    f = _halo_fondo(W, H, T["fondo"], T["acento"], .7 if not v else .5, .2 if not v else .45, .12)
    if v:                                                     # resultado, banda de texto, proceso y avance
        ax0, ay0, ax1, ay1 = .045 * W, .065 * H, .955 * W, .392 * H
        tx0, ty0, tx1, ty1 = .07 * W, ay1, .93 * W, .487 * H
        bx0, by0, bx1, by1 = .045 * W, .487 * H, .955 * W, .772 * H
    else:                                                     # el resultado manda; a la derecha, texto arriba y proceso abajo
        ax0, ay0, ax1, ay1 = .035 * W, .062 * H, .605 * W, .938 * H
        bx0, by0, bx1, by1 = .635 * W, .455 * H, .965 * W, .875 * H
        tx0, ty0, tx1, ty1 = bx0, ay0, bx1, by0
    res = _src(R, s, i, int(ax1 - ax0), int(ay1 - ay0))
    rr = .022 * u
    _sombra(f, ax0, ay0, ax1, ay1, rr, .04 * u, .55)
    _foto(f, res, ax0, ay0, ax1, ay1, rr)
    _sombra(f, bx0, by0, bx1, by1, rr, .035 * u, .5)
    if s.get("proceso"):
        t0 = s.get("in_proceso", 0)
        pr = R.plate({"src": s["proceso"], "in": t0, "speed": _vel(R, s["proceso"], t0, dur), "cam": {"s": [1.0, 1.06]}, "fit": "cover"}, i, dur, 1.0, int(bx1 - bx0), int(by1 - by0))
        _foto(f, pr, bx0, by0, bx1, by1, rr)
    else:
        _caja(f, bx0, by0, bx1, by1, rr, T["panel"])
    pr_ = .034 * u if v else .021 * u
    _pildora(f, s.get("rotulo_a", "RESULTADO"), ax0 + .022 * u, ay0 + .022 * u + pr_, pr_, T["acento"], _sobre(T["acento"]), "l")
    _pildora(f, s.get("rotulo_b", "CÓMO SE HACE"), bx0 + .022 * u, by0 + .022 * u + pr_, pr_, (24, 20, 20), "#ffffff", "l", .86)
    pasos = s.get("pasos", [])[:8]
    tq = s.get("pregunta_cuadros", int(R.fps * 8)) if s.get("pregunta") else 0
    banda = tq < dur * .62                                    # tras la pregunta, los pasos toman su lugar
    t0 = tq if banda else 0
    if pasos:
        lp = (dur - t0) / float(len(pasos))
        q = int(np.clip((i - t0) / lp, 0, len(pasos) - 1)) if i >= t0 else -1
        gy, gg = (by1 + .030 * u, .010 * u) if v else (by1 + .034 * u, .0075 * u)
        n = len(pasos)
        for j in range(n):                                    # avance por tramos bajo el proceso
            xa, xb = bx0 + (bx1 - bx0) * j / n + (.008 * u if j else 0), bx0 + (bx1 - bx0) * (j + 1) / n - (.008 * u if j < n - 1 else 0)
            _caja(f, xa, gy, xb, gy + gg, gg / 2, _mz(T["borde"], T["tinta"], .06))
            p = PE.clamp((i - t0 - j * lp) / lp)
            if p > 0:
                _caja(f, xa, gy, xa + max(gg, (xb - xa) * p), gy + gg, gg / 2, T["acento"])
        if q >= 0 and banda:
            if v:                                             # un paso a la vez, grande
                lo = i - t0 - q * lp
                e, a = PE.EASE["out"](PE.clamp((lo + 1) / 8.0)), PE.clamp((lo + 1) / 4.0) * (PE.clamp((lp - lo) / 3.0) if q < n - 1 else 1)
                px, cy = .070 * u, (ty0 + ty1) / 2
                w = min(_anc(pasos[q], px, "ExtraBold", -.03), tx1 - tx0 - .13 * u)
                x = W / 2 - (w + .125 * u) / 2 + .05 * u * (1 - e)
                _disco(f, x + .045 * u, cy, .045 * u, T["acento"], a)
                _tx(f, "%d" % (q + 1), x + .045 * u, cy, .052 * u, "ExtraBold", _sobre(T["acento"]), 0, None, "c", a)
                _tx(f, pasos[q], x + .125 * u, cy, px, "ExtraBold", Th["tinta"], -.03, w + 2, "l", a)
            else:                                             # lista completa con el paso vivo resaltado
                al = min((ty1 - ty0 - .05 * u) / n, .105 * u)
                y0 = ty0 + (ty1 - ty0 - .045 * u - al * n) / 2
                for j in range(n):
                    e = PE.EASE["out"](PE.clamp((i - t0 - j * 2.5 + 1) / 8.0))
                    if e <= 0:
                        continue
                    on, hecho = j == q, j < q
                    y = y0 + al * (j + .5)
                    x = tx0 + (1 - e) * .04 * u
                    rd = al * .27
                    _disco(f, x + rd, y, rd, T["acento"] if on or hecho else _mz(T["panel"], T["tinta"], .08), e * (1 if on else .85))
                    if hecho:
                        _ico(f, "visto", x + rd, y, rd * 1.25, PE.hex2bgr(_sobre(T["acento"])), e, 2.6)
                    else:
                        _tx(f, "%d" % (j + 1), x + rd, y, rd * 1.05, "Inter-Bold", _sobre(T["acento"]) if on else Th["tenue"], 0, None, "c", e)
                    _tx(f, pasos[j], x + rd * 2.75, y, al * .44, "ExtraBold", Th["tinta"] if on else Th["tenue"], -.03, tx1 - tx0 - rd * 3, "l", e)
        elif q >= 0:                                          # pregunta larga: el paso va como etiqueta en el proceso
            _pildora(f, "%d. %s" % (q + 1, pasos[q]), bx0 + .022 * u, by1 - .022 * u - pr_ * 1.25, pr_ * 1.2, (24, 20, 20), "#ffffff", "l", .88, "Inter-Bold", -.01)
    if s.get("pregunta") and i < tq:                          # pregunta-título: palabra por palabra, sale en seco hacia arriba
        a, sal = PE.clamp((tq - i) / 5.0), PE.EASE["in"](PE.clamp((6 - (tq - i)) / 6.0)) if tq - i < 6 else 0
        px = (.082 if v else .088) * u
        anch = tx1 - tx0
        un = anch / _anc(s["pregunta"], px, "ExtraBold", -.04)    # si cabe en un renglón sin quedar chica, mejor un renglón
        px *= un if v and .74 < un < 1 else 1
        ls = _parte(s["pregunta"], px, "ExtraBold", anch + 2, -.04)
        while len(ls) > (2 if v else 4) or max(_anc(l, px, "ExtraBold", -.04) for l in ls) > anch:
            px *= .92
            ls = _parte(s["pregunta"], px, "ExtraBold", anch, -.04)
            if px < .03 * u:
                break
        if v and len(ls) == 2:
            px = min(px, (ty1 - ty0) * .33)
        lh = px * 1.08
        y = (ty0 + ty1) / 2 - lh * (len(ls) - 1) / 2 - (.02 * u if not v else 0) - sal * .03 * u
        nw = 0
        for l in ls:
            x = W / 2 - min(_anc(l, px, "ExtraBold", -.04), anch) / 2 if v else tx0
            for p in l.split(" "):
                e = PE.EASE["out"](PE.clamp((i - nw * 2 + 1) / 6.0))
                if e > 0:
                    _tx(f, p, x, y + (1 - e) * .03 * u, px, "ExtraBold", Th["tinta"], -.04, None, "l", a * e)
                x += _anc(p + " ", px, "ExtraBold", -.04) - .04 * px
                nw += 1
            y += lh
    return f


# ----------------------------------------------------------------------------- pantalla LED
def is_led(R, s, i, k):
    W, H = R.W, R.H
    u = PE.corto(W, H)
    v = PE.fmt(W, H) == "v"
    c = max(8, int(round(s.get("celda", .0165) * u)))
    rows, cols = H // c + 3, W // c + 3
    yy, xx = np.mgrid[0:rows, 0:cols].astype(np.float32)
    t = i * .055
    pal = np.array([PE.hex2bgr(h) for h in s.get("colores", ["#ff2d4a", "#ff8a1f", "#3d3bff"])], np.float32)
    img = np.zeros((rows, cols, 3), np.float32)
    for q in range(len(pal)):                                 # manchas que fluyen
        cx, cy = cols * (.5 + .40 * math.sin(t * (.7 + q * .23) + q * 2.1)), rows * (.5 + .36 * math.cos(t * (.5 + q * .31) + q))
        rad = max(cols, rows) * .26
        d = np.exp(-(((xx - cx) / rad) ** 2 + ((yy - cy) / rad) ** 2))
        img += d[..., None] * pal[q]
    img *= (.80 + .20 * np.sin(yy * .9 - i * .7))[..., None]   # renglones de refresco
    pals = s.get("palabras", ["HOLA"])
    cada = s.get("cada", 14)
    n = min(len(pals) - 1, i // cada)
    loc = i - n * cada
    x0s, y0s, x1s, y1s = PE.area_segura(W, H)

    def letras(j):
        """La palabra muestreada en la retícula de la pantalla, con borde nítido."""
        def hace():
            ls = _parte(pals[j], 100, "Black", 1e9 if not v else 1, -.03)
            px = s.get("alto", .42 if not v else .36) * u
            px = min([px, (y1s - y0s) * H * .9 / (len(ls) * .92)] + [px * (x1s - x0s) * W / 1.12 / _anc(l, px, "Black", -.03) for l in ls])
            lay = np.zeros((rows * c, cols * c, 3), np.uint8)
            for q, l in enumerate(ls):
                _tx(lay, l, cols * c / 2.0, rows * c / 2.0 + (q - (len(ls) - 1) / 2.0) * px * .92, px, "Black", "#ffffff", -.03, None, "c")
            a = cv2.resize(lay[..., 0], (cols, rows), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
            return np.clip((a - .30) / .42, 0, 1)
        return _memo(("ledt", pals[j], s.get("alto"), c, W, H), hace)
    a = letras(n)
    if loc < 4 and n:                                         # la palabra nueva empuja a la anterior por renglones
        d = int(rows * (1 - PE.EASE["out"]((loc + 1) / 5.0)) * .5)
        a = np.roll(a, d, 0)
    tl = a[..., None] * np.array(PE.hex2bgr(s.get("color_texto", "#fff4e8")), np.float32)
    osc = cv2.GaussianBlur(a, (0, 0), 2.2)[..., None]         # la luz de fondo cede alrededor de las letras
    img = img * (1 - np.clip(osc * .85, 0, .8)) * .72 + tl
    r = _rng("led", k)
    img *= (.93 + .07 * r.rand(rows, cols).astype(np.float32))[..., None]          # cada LED con su brillo
    muertos = r.randint(0, rows * cols, 5)
    img.reshape(-1, 3)[muertos] *= .15
    col = s.get("colapsa", 8)                                 # al final todo cae a una franja horizontal que se cierra
    if i >= s["dur"] - col:
        e = PE.EASE["in"]((i - (s["dur"] - col) + 1) / float(col))
        alto = max(1, int(round(rows * (1 - e))))
        sq = cv2.resize(img, (cols, alto), interpolation=cv2.INTER_AREA)
        img = np.zeros_like(img)
        y0 = rows // 2 - alto // 2
        img[y0:y0 + alto] = sq * (1 + e * 2.2)
        if alto <= 2:
            x = np.abs(np.arange(cols) - cols / 2.0) / (cols / 2.0)
            img *= np.clip((1.15 - x) * 3, 0, 1)[None, :, None]
    # --- cada celda: tres barras (rojo, verde, azul) con separación negra; el resplandor une todo de lejos
    def celda():
        z = 6
        t_ = np.zeros((c * z, c * z, 3), np.uint8)
        w_, p = c * z / 3.0, .13 * c * z / 3.0
        for q, ch in enumerate((2, 1, 0)):
            m = np.zeros((c * z, c * z), np.float32)
            bw, bh = int(w_ - 2 * p), int(c * z * .84)
            m[int(c * z * .08):int(c * z * .08) + bh, int(q * w_ + p):int(q * w_ + p) + bw] = _mrr(bw, bh, bw // 2)
            t_[..., ch] = (m * 255).astype(np.uint8)
        t_ = cv2.resize(t_, (c, c), interpolation=cv2.INTER_AREA)
        return np.tile(t_, (rows, cols, 1))
    mask = _memo(("ledc", c, rows, cols), celda)
    im8 = np.clip(img * 1.25, 0, 255).astype(np.uint8)
    big = cv2.multiply(cv2.resize(im8, (cols * c, rows * c), interpolation=cv2.INTER_NEAREST), mask, scale=1 / 255.0)
    gl = cv2.resize(cv2.GaussianBlur(im8, (0, 0), .9), (cols * c, rows * c), interpolation=cv2.INTER_LINEAR)
    gl2 = cv2.resize(cv2.GaussianBlur(im8, (0, 0), 4.5), (cols * c, rows * c), interpolation=cv2.INTER_LINEAR)
    big = cv2.addWeighted(cv2.addWeighted(big, 1.25, gl, .42, 0), 1.0, gl2, .30, 0)
    ox, oy = (cols * c - W) // 2, (rows * c - H) // 2
    # --- macro: la cámara pasa inclinada sobre el panel, con foco al centro
    p = i / float(max(1, s["dur"] - 1))
    inc = s.get("inclina", 9)
    if inc:
        q = PE.quad(big.shape[1], big.shape[0], W, H, 1.16 + .05 * p, 0, 0, PE.lerp(-1.6, 1.2, p), inc * .35, PE.lerp(-inc, inc * .5, p), "cover", None)
        f = PE.warp(big, q, W, H, cv2.BORDER_CONSTANT)
        f = _enfoca(f, .9, .5, .5, .52)
    else:
        f = big[oy:oy + H, ox:ox + W].copy()
    return _alumbra(f, borde=.66, cy=.5, centro=1.06)


# ----------------------------------------------------------------------------- transiciones de interfaz
def is_scroll(A, B, i, n, p, seed):
    """La página corre: arranca lenta, vuela con barrido y frena sobre lo nuevo; entre las dos queda una junta con sombra."""
    H, W = B.shape[:2]
    e = PE.EASE["inout"]((i + 1) / float(n + 1))
    ea = PE.EASE["inout"](i / float(n + 1))
    g = int(p.get("junta", .02) * H)
    ban = np.zeros((g, W, 3), np.uint8); ban[:] = PE.hex2bgr(p.get("color", "#121215"))
    arr = p.get("hacia", "arriba") == "arriba"
    pila = np.vstack([A, ban, B] if arr else [B, ban, A])
    d = int(e * (H + g))
    f = pila[d:d + H] if arr else pila[H + g - d:2 * H + g - d]
    k = int(min(.22 * H, abs(e - ea) * H * .55)) | 1
    return cv2.blur(cv2.blur(f, (1, k)), (1, max(1, k // 3) | 1)) if k > 1 else f.copy()


def is_zoom(A, B, i, n, p, seed):
    """Se entra en un punto de A y B llega desde ahí mismo, con barrido radial."""
    H, W = B.shape[:2]
    e = PE.EASE["inout"]((i + 1) / float(n + 1))
    cx, cy = p.get("centro", (.5, .5))
    za = 1 + e * p.get("fuerza", 1.2)
    M = np.float32([[za, 0, cx * W * (1 - za)], [0, za, cy * H * (1 - za)]])
    a2 = cv2.warpAffine(A, M, (W, H), flags=cv2.INTER_LINEAR)
    zb = 1 + (1 - e) * .32
    Mb = np.float32([[zb, 0, cx * W * (1 - zb)], [0, zb, cy * H * (1 - zb)]])
    b2 = cv2.warpAffine(B, Mb, (W, H), flags=cv2.INTER_LINEAR)
    am = math.sin(math.pi * e) * .16
    m = PE.clamp((e - .22) / .56)
    f = cv2.addWeighted(a2, 1 - m, b2, m, 0)
    return PE.zoom_blur(f, am, 5, cx, cy)


def is_clic(A, B, i, n, p, seed):
    """El clic abre un iris: onda blanca que se adelgaza, B asoma asentándose."""
    H, W = B.shape[:2]
    e = (i + 1) / float(n + 1)
    u = min(W, H)
    cx, cy = p.get("centro", (.5, .5))
    r = PE.EASE["inout"](e) * math.hypot(max(cx, 1 - cx) * W, max(cy, 1 - cy) * H)
    m = np.zeros((H, W), np.uint8)
    c = (int(cx * W), int(cy * H))
    cv2.circle(m, c, int(r), 255, -1, cv2.LINE_AA)
    z = 1 + .10 * (1 - PE.EASE["out"](e))
    b = cv2.warpAffine(B, np.float32([[z, 0, cx * W * (1 - z)], [0, z, cy * H * (1 - z)]]), (W, H), flags=cv2.INTER_LINEAR)
    m3 = cv2.merge([m] * 3)
    f = cv2.add(cv2.multiply(b, m3, scale=1 / 255.0), cv2.multiply(cv2.convertScaleAbs(A, alpha=1 - .25 * e), 255 - m3, scale=1 / 255.0))
    g = max(2, int(.05 * u * (1 - e) + .004 * u))
    cv2.circle(f, c, int(r), PE.hex2bgr(p.get("color", "#ffffff")), g, cv2.LINE_AA)
    return cv2.convertScaleAbs(f, alpha=1, beta=26 * (1 - e))


def is_latigo(A, B, i, n, p, seed):
    """Látigo lateral entre paneles: arranca, barre y frena con un pasón mínimo."""
    H, W = B.shape[:2]
    e = PE.EASE["inout"]((i + 1) / float(n + 1))
    ea = PE.EASE["inout"](i / float(n + 1))
    izq = p.get("hacia", "izq") == "izq"
    d = int(e * W)
    f = np.hstack([A[:, d:], B[:, :d]]) if izq else np.hstack([B[:, W - d:], A[:, :W - d]])
    k = int(min(.30 * W, abs(e - ea) * W * .6)) | 1
    if k > 1:
        f = cv2.blur(cv2.blur(f, (k, 1)), (max(1, k // 3) | 1, 1))
        f = cv2.convertScaleAbs(f, alpha=1 + .10 * math.sin(math.pi * e))
    return f


SHOTS = {"is_recorrido": is_recorrido, "is_control": is_control, "is_editor": is_editor, "is_curva": is_curva, "is_mascara": is_mascara,
         "is_ventanas": is_ventanas, "is_diagrama": is_diagrama, "is_trama": is_trama, "is_entrar": is_entrar, "is_tutorial": is_tutorial, "is_led": is_led}
GFX = {}
TRANS = {"is_scroll": is_scroll, "is_zoom": is_zoom, "is_clic": is_clic, "is_latigo": is_latigo}
POST = {}
