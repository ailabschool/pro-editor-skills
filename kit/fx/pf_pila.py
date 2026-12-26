"""Pila que crece: sobre negro, piezas chicas (gráfica, fotos o clips) caen una encima de otra de un lado al otro hasta formar
una mancha redonda; se van de las orillas hacia el centro y queda una sola.

  SHOTS  pf_pila   items [{src, in, x, y, w, ar, cx, cy, zoom, giro, revela, piso, trata, formas, letras}] en el orden en que caen.
                   queda (índice de la pieza que se queda; 0 por defecto, -1 = la última en caer),
                   empieza, cada (cuadros entre caídas), quieto,
                   retiro ("cerco": orilla vieja, luego la nueva y al final el centro | "inverso" | "como_llegaron" | lista de índices),
                   salida [cuadros entre retiros; el último se repite], caida [escalas al aterrizar], sombra {alfa, dy, suave},
                   acerca (escala final de la que queda), acerca_dur, gira (grados que se ladea la que queda), fundido
  Gráfica por pieza (todo opcional, se dibuja una vez):
    trata  {tipo: fotocopia | umbral | trama | tinta | color, tinta, papel, medio, corte, negativo, corrida, trama, toner}
    formas [{tipo: disco | aro | cruz | rayo | barra | mancha, x, y, r, w, h, color, giro, grosor}]
    letras [{t, font, size, x, y, color, giro, resplandor, fila}]
    sin src: "papel": "#rrggbb" y encima formas y letras

x, y son fracción del cuadro; w es fracción del lado corto; ar = ancho / alto. Dentro de la pieza todo va en fracción de la pieza.
Medido en la referencia a 30 cuadros: 40 piezas, una cada 2–3 cuadros de izquierda a derecha y las 6 últimas grandes al centro;
mancha de 1.30 × 0.84 del alto; quieta 7 cuadros; salidas cada 6→15 cuadros por la orilla vieja y luego cada 2–5 por la otra.
"""
import numpy as np, cv2
PE = globals().get("PE")

SALIDA = [9, 9, 8, 8, 7, 7, 6, 6, 5, 5, 4, 4, 4, 3, 3, 3, 3, 3, 2]
CERCO = [6, 8, 8, 9, 10, 11, 14, 15, 14, 6, 5, 6, 4, 2, 3, 2, 2, 3, 4, 2, 2, 3, 2, 2, 2, 5, 4, 3, 6, 3, 3, 4, 3, 4, 3, 4, 3, 5]   # medido
_M = {}


def cuadros_de_salida(n, salida, desde):
    """Cuadro en que se va cada uno de los n − 1 retirados, en orden de retiro."""
    t, out = desde, []
    for j in range(n - 1):
        out.append(t)
        t += salida[min(j, len(salida) - 1)]
    return out


def _orden(s, n, q):
    """Índices en el orden en que se van (todos menos el que queda)."""
    r = s.get("retiro", "inverso")
    if isinstance(r, list):
        return [j for j in r if j != q]
    otros = [j for j in range(n) if j != q]
    if r == "inverso":
        return otros[::-1]
    if r == "como_llegaron":
        return otros
    nc = s.get("centro", 5)                                      # "cerco": las últimas nc (grandes, al centro) se van al final
    orilla, centro = otros[:-nc], otros[-nc:]
    a = max(int(len(orilla) * .26), 1)
    out, resto, nuevas = orilla[:a], orilla[a:], []
    for _ in range(a):
        if resto:
            nuevas.append(resto.pop())
    medio = []
    while resto:                                                 # lo de en medio, un poco de cada lado
        medio.append(resto.pop())
        if resto:
            medio.append(resto.pop(0))
    return out + nuevas + medio + centro


def _horario(s):
    n = len(s["items"])
    q = s.get("queda", 0) % n
    cada = s.get("cada", 2)
    entra = [int(s.get("empieza", 4) + j * cada) for j in range(n)]
    ultimo = entra[-1] + s.get("quieto", 36)
    cuando = cuadros_de_salida(n, s.get("salida", CERCO if s.get("retiro") == "cerco" else SALIDA), ultimo)
    sale = [10 ** 9] * n
    for t, j in zip(cuando, _orden(s, n, q)):
        sale[j] = t
    return entra, sale, (cuando[-1] if cuando else ultimo)


def _corta(f, tw, th, it):
    H0, W0 = f.shape[:2]
    k = max(tw / W0, th / H0) * it.get("zoom", 1.0)
    w, h = tw / k, th / k
    x = int(np.clip(it.get("cx", .5) * W0 - w / 2, 0, W0 - w))
    y = int(np.clip(it.get("cy", .5) * H0 - h / 2, 0, H0 - h))
    return cv2.resize(f[y:y + int(h), x:x + int(w)], (tw, th), interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC)


def _rgb(c):
    c = c.lstrip("#")
    c = "".join(x * 2 for x in c) if len(c) == 3 else c
    return np.float32([int(c[4:6], 16), int(c[2:4], 16), int(c[0:2], 16)])


def _ruido(h, w, celda, sem):
    r = np.random.default_rng(sem)
    a = r.random((max(h // celda, 2) + 1, max(w // celda, 2) + 1)).astype(np.float32)
    return cv2.resize(a, (w, h), interpolation=cv2.INTER_CUBIC) - .5


def _trata(img, d, sem):
    """Fotocopia, umbral, trama, duotono: convierte cualquier foto en pieza gráfica de alto contraste."""
    h, w = img.shape[:2]
    tipo = d.get("tipo", "fotocopia")
    g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(np.float32)
    lo, hi = np.percentile(g, (2, 98))
    g = np.clip((g - lo) / max(hi - lo, 1), 0, 1)
    if d.get("negativo"):
        g = 1 - g
    if tipo == "color":
        k = d.get("contraste", 1.35)
        x = np.clip((img.astype(np.float32) - 118) * k + 118 + d.get("luz", 0), 0, 255)
        gr = x.mean(2, keepdims=True)
        return np.clip(gr + (x - gr) * d.get("sat", 1.2), 0, 255).astype(np.uint8)
    c = d.get("corte", .5)
    fino, gordo = _ruido(h, w, 2, sem), _ruido(h, w, max(w // 7, 3), sem + 1)
    toner = d.get("toner", .5)
    if tipo == "umbral":                                         # quemado a dos tintas, con la orilla comida
        g = np.clip((g + fino * .22 * toner + gordo * .16 * toner - c) / .10 + .5, 0, 1)
    elif tipo == "trama":                                        # punto de periódico
        p, a = max(w * d.get("trama", .026), 3.0), np.radians(28)
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        u, v = (xx * np.cos(a) + yy * np.sin(a)) * 2 * np.pi / p, (-xx * np.sin(a) + yy * np.cos(a)) * 2 * np.pi / p
        g = np.clip((g + (np.cos(u) + np.cos(v)) * .23 - c) / .20 + .5, 0, 1)
    else:
        n = cv2.GaussianBlur(g, (0, 0), max(w * .02, 1))
        g = g + (g - n) * .7                                     # la copiadora marca las orillas
        dur = 5.5 if tipo == "fotocopia" else 2.6
        g = 1 / (1 + np.exp(-dur * 1.6 * (g - c)))
        g = np.clip(g + fino * .30 * toner + gordo * .10 * toner, 0, 1)
        mota = _ruido(h, w, 3, sem + 2) + _ruido(h, w, max(w // 5, 3), sem + 3) * .35      # polvo del cristal, en manchones
        g[mota > .60 - .03 * toner] = 0 if c < .5 else 1
    co = d.get("corrida", 0)
    if co:                                                       # la hoja que se movió en el cristal
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        y = yy / h
        dx = np.where(y > d.get("corrida_y", .55), (y - d.get("corrida_y", .55)) ** 1.0 * co * w * 2.2, 0) + np.sin(y * 9 + sem) * co * w * .10
        g = cv2.remap(g, xx - dx.astype(np.float32), yy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    t, p = _rgb(d.get("tinta", "#0b0b0d")), _rgb(d.get("papel", "#f1f1ee"))
    g = g[:, :, None]
    if "medio" in d:
        m = _rgb(d["medio"])
        out = np.where(g < .5, t + (m - t) * g * 2, m + (p - m) * (g * 2 - 1))
    else:
        out = t + (p - t) * g
    return np.clip(out, 0, 255).astype(np.uint8)


def _formas(img, L, sem):
    h, w = img.shape[:2]
    for n, q in enumerate(L):
        m = np.zeros((h, w), np.uint8)
        x, y, r = q.get("x", .5) * w, q.get("y", .5) * h, q.get("r", .2) * w
        gr = max(int(q.get("grosor", .02) * w), 1)
        P = lambda pts: np.int32(np.round(np.float32(pts) * 16))
        a = np.radians(q.get("giro", 0))
        gira = lambda px, py: (x + px * np.cos(a) - py * np.sin(a), y + px * np.sin(a) + py * np.cos(a))
        t = q["tipo"]
        if t == "disco":
            cv2.circle(m, (int(x * 16), int(y * 16)), int(r * 16), 255, -1, cv2.LINE_AA, 4)
        elif t == "aro":
            cv2.circle(m, (int(x * 16), int(y * 16)), int(r * 16), 255, gr, cv2.LINE_AA, 4)
        elif t == "barra":
            ww, hh = q.get("w", .3) * w / 2, q.get("h", .05) * h / 2
            cv2.fillPoly(m, [P([gira(-ww, -hh), gira(ww, -hh), gira(ww, hh), gira(-ww, hh)])], 255, cv2.LINE_AA, 4)
        elif t == "cruz":
            for u in ((1, 0), (0, 1)):
                cv2.line(m, tuple(int(v) for v in gira(-r * u[0], -r * u[1])), tuple(int(v) for v in gira(r * u[0], r * u[1])), 255, gr, cv2.LINE_AA)
        elif t == "rayo":                                        # destello de 4 picos
            pts = [gira(*(np.float32([np.cos(z), np.sin(z)]) * (r if e % 2 == 0 else r * .13))) for e, z in enumerate(np.arange(8) * np.pi / 4)]
            cv2.fillPoly(m, [P(pts)], 255, cv2.LINE_AA, 4)
        elif t == "mancha":                                      # tinta: disco comido por ruido
            yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
            d = np.hypot(xx - x, (yy - y) * q.get("alto", 1.0)) / max(r, 1) + _ruido(h, w, max(w // 9, 3), sem + 40 + n) * 1.1 + _ruido(h, w, 3, sem + 60 + n) * .25
            m = (np.clip((1 - d) / .06, 0, 1) * 255).astype(np.uint8)
        c = np.full_like(img, _rgb(q.get("color", "#e01414")).astype(np.uint8))
        if q.get("multiplica"):
            c = (img.astype(np.float32) * c / 255).astype(np.uint8)
        img = PE.mezcla(img, c, cv2.convertScaleAbs(m, alpha=q.get("alfa", 1.0)))
    return img


def _letras(img, L):
    import os
    h, w = img.shape[:2]
    for q in L:
        fo = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "fonts", q.get("font", "Inter-var.ttf"))
        r = PE.text_rgba(q["t"], max(int(q.get("size", .3) * w), 6), fo, q.get("color", "#ffffff"), q.get("tracking", -.05), 0.0)
        a = q.get("giro", 0)
        if a:
            k = {90: cv2.ROTATE_90_COUNTERCLOCKWISE, -90: cv2.ROTATE_90_CLOCKWISE, 180: cv2.ROTATE_180}.get(a)
            if k is not None:
                r = cv2.rotate(r, k)
            else:
                hh, ww = r.shape[:2]
                z = int(np.hypot(hh, ww)) + 2
                M = cv2.getRotationMatrix2D((ww / 2, hh / 2), a, 1)
                M[:, 2] += ((z - ww) / 2, (z - hh) / 2)
                r = cv2.warpAffine(r, M, (z, z))
        if q.get("estira"):
            r = cv2.resize(r, None, fx=1, fy=q["estira"], interpolation=cv2.INTER_LINEAR)
        for f in range(q.get("fila", 1)):
            y = (q.get("y", .5) + f * q.get("paso", .25)) * h
            if q.get("resplandor"):                              # letrero encendido
                capa = np.zeros_like(img)
                PE.blit(capa, r, q.get("x", .5) * w, y)
                g = cv2.GaussianBlur(capa, (0, 0), max(q["resplandor"] * w, 1))
                img = cv2.add(img, cv2.convertScaleAbs(g, alpha=1.5))
            PE.blit(img, r, q.get("x", .5) * w, y)
    return img


def _grafica(S, tw, th, it, j):
    """La pieza se arma al doble y se baja una vez: orilla y letra finas aunque mida 180 px."""
    W2, H2 = tw * 2, th * 2
    sem = PE.hash_estable(("pf", it.get("src"), j)) % 100000
    if S is None:
        img = np.full((H2, W2, 3), _rgb(it.get("papel", "#f1f1ee")).astype(np.uint8), np.uint8)
        if it.get("trata", {}).get("toner", .5) and it.get("grano", True):
            n = (_ruido(H2, W2, 2, sem) * 22 + _ruido(H2, W2, max(W2 // 6, 3), sem + 1) * 18)[:, :, None]
            img = np.clip(img + n, 0, 255).astype(np.uint8)
    else:
        img = _corta(S.img if S.is_img else S.frame(it.get("in", 0)), W2, H2, it)
        if it.get("espejo"):
            img = cv2.flip(img, 1)
        if it.get("trata"):
            img = _trata(img, it["trata"], sem)
    img = _formas(img, it.get("formas", []), sem)
    img = _letras(img, it.get("letras", []))
    return cv2.resize(img, (tw, th), interpolation=cv2.INTER_AREA)


def _cuadros(R, j, it, tw, th, segundos):
    """Los cuadros del recorte a 15 por segundo, leídos una sola vez y de corrido."""
    key = ("v", j, it.get("src"), it.get("in", 0), tw, th)
    if key not in _M:
        S = R.source(it["src"]) if it.get("src") else None
        if S is None or "trata" in it or "formas" in it or "letras" in it:
            _M[key] = [_grafica(S, tw, th, it, j)]
        elif S.is_img:
            _M[key] = [_corta(S.img, tw, th, it)]
        else:
            cap = cv2.VideoCapture(S.path)
            fps = cap.get(cv2.CAP_PROP_FPS) or 24
            a = int(it.get("in", 0) * fps)
            if a:
                cap.set(cv2.CAP_PROP_POS_FRAMES, a)
            L, cur, ult = [], -1, None
            for q in range(int(segundos * 15)):
                obj = int(round(q / 15 * fps))
                while cur < obj:
                    ok, f = cap.read()
                    if not ok:
                        break
                    cur, ult = cur + 1, f
                if cur < obj or ult is None:
                    break
                L.append(_corta(ult, tw, th, it))
            cap.release()
            if not L:
                raise SystemExit(f"pf_pila: no pude leer {it['src']}")
            _M[key] = [_revela(x, L[0], it) for x in L]
    return _M[key]


def _revela(img, primero, it):
    """Copia de álbum: niveles estirados (los mismos en todo el clip) y un poco más de color, para que sobre negro no se apaguen."""
    if not it.get("revela", True):
        return img
    g = cv2.cvtColor(primero, cv2.COLOR_BGR2GRAY)
    lo, hi = np.percentile(g, (1, 99))
    lo = min(lo, 40)
    hi = max(hi, 150)
    gan = min(245 / (hi - lo), 1.55)
    img = cv2.LUT(img, np.clip((np.arange(256) - lo) * gan + 4, 0, 255).astype(np.uint8)[None])
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    hsv[:, :, 1] = cv2.convertScaleAbs(hsv[:, :, 1], alpha=1.18)
    img = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)
    p = it.get("piso", 0)                                        # negro levantado: la orilla de la copia no se pierde en el fondo
    return cv2.convertScaleAbs(img, alpha=1 - p / 255, beta=p) if p else img


def _pega(f, img, cx, cy, somb, giro=0.0):
    H, W = f.shape[:2]
    h, w = img.shape[:2]
    a = None
    if giro:
        rad = np.radians(giro)
        W2, H2 = int(abs(w * np.cos(rad)) + abs(h * np.sin(rad))) + 2, int(abs(w * np.sin(rad)) + abs(h * np.cos(rad))) + 2
        G = cv2.getRotationMatrix2D((w / 2, h / 2), giro, 1.0)
        G[:, 2] += ((W2 - w) / 2, (H2 - h) / 2)
        a = cv2.warpAffine(np.full((h, w), 255, np.uint8), G, (W2, H2))
        img = cv2.warpAffine(img, G, (W2, H2))
        h, w = H2, W2
    x, y = int(round(cx - w / 2)), int(round(cy - h / 2))
    # sombra
    alfa, dy, suave = somb
    if alfa > 0:
        p = int(suave * 2) + 2
        key = ("s", w, h, p, suave)
        if key not in _M:
            m = np.zeros((h + 2 * p, w + 2 * p), np.uint8)
            m[p:p + h, p:p + w] = 255
            _M[key] = cv2.GaussianBlur(m, (0, 0), max(suave, .5))
        m = _M[key]
        sx, sy = x - p, y - p + int(dy)
        xa, ya, xb, yb = max(sx, 0), max(sy, 0), min(sx + m.shape[1], W), min(sy + m.shape[0], H)
        if xb > xa and yb > ya:
            q = 255 - cv2.convertScaleAbs(m[ya - sy:yb - sy, xa - sx:xb - sx], alpha=alfa)
            f[ya:yb, xa:xb] = cv2.multiply(f[ya:yb, xa:xb], cv2.merge([q, q, q]), scale=1 / 255)
    xa, ya, xb, yb = max(x, 0), max(y, 0), min(x + w, W), min(y + h, H)
    if xb <= xa or yb <= ya:
        return
    trozo = img[ya - y:yb - y, xa - x:xb - x]
    if a is None:
        f[ya:yb, xa:xb] = trozo
    else:
        f[ya:yb, xa:xb] = PE.mezcla(f[ya:yb, xa:xb], trozo, a[ya - y:yb - y, xa - x:xb - x])


def pf_pila(R, s, i, k):
    W, H = R.W, R.H
    K = min(W, H)
    f = np.zeros((H, W, 3), np.uint8)
    items = s["items"]
    entra, sale, fin = _horario(s)
    queda = s.get("queda", 0) % len(items)
    caida = s.get("caida", [1.10, 1.03])
    sb = s.get("sombra", {})
    somb = (sb.get("alfa", .45), sb.get("dy", .008) * K, sb.get("suave", .009) * K)
    fps = R.fps
    for j, it in enumerate(items):
        if i < entra[j] or i >= sale[j]:
            continue
        edad = i - entra[j]
        tw = max(int(round(it["w"] * K)), 4)
        th = max(int(round(tw / it.get("ar", 1.0))), 4)
        ac = 1.0
        if j == queda and i > fin:                                   # el que queda se acerca despacio
            p = min(1.0, (i - fin) / max(s.get("acerca_dur", 60), 1))
            ac = 1 + (s.get("acerca", 1.22) - 1) * PE.EASE["inout"](p)
        big = s.get("acerca", 1.22) if j == queda else 1.0
        dur_vida = (min(sale[j], s["dur"]) - entra[j]) / fps
        L = _cuadros(R, j, it, int(tw * big), int(th * big), dur_vida + .1 if j == queda else min(dur_vida + .1, 4.0))
        q = int(edad / fps * 15)
        n = len(L)
        if q >= n and n > 1:                                     # ida y vuelta si el clip se acaba
            q = q % (2 * n - 2)
            q = q if q < n else 2 * n - 2 - q
        img = L[min(q, n - 1)]
        giro = it.get("giro", 0.0)
        if j == queda and s.get("gira"):                         # se ladea mientras los demás se van
            a0 = min(v for v in sale)
            giro += s["gira"] * PE.EASE["inout"](min(max((i - a0) / max(fin - a0, 1), 0), 1))
        esc = caida[edad] if edad < len(caida) else 1.0
        ww, hh = int(tw * ac * esc), int(th * ac * esc)
        if (ww, hh) != (img.shape[1], img.shape[0]):
            img = cv2.resize(img, (ww, hh), interpolation=cv2.INTER_AREA if ww < img.shape[1] else cv2.INTER_LINEAR)
        _pega(f, img, it["x"] * W, it["y"] * H, somb, giro)
    fd = s.get("fundido", 20)
    if fd and i >= s["dur"] - fd:
        f = cv2.convertScaleAbs(f, alpha=max(0.0, (s["dur"] - 1 - i) / fd))
    return f


SHOTS = {"pf_pila": pf_pila}
