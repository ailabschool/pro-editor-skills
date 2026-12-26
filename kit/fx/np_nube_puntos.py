"""Toma en nube de puntos: la toma filmada flota en negro como un relieve 3D hecho de bloques, el piso se extiende hacia
la cámara, el sujeto se levanta y la cámara la rodea despacio mientras el video sigue corriendo adentro.

Escena `np_relieve`. La profundidad no usa modelos pesados: plano de piso bajo el horizonte + máscara del sujeto
(selfie_segmenter para personas, GrabCut para cajas) parada sobre su base + lo que no es cielo arriba del horizonte sale
en columnas. Si tienes un mapa de profundidad propio (`prof`, blanco = cerca) se usa ese."""
import os
import numpy as np, cv2
PE = globals().get("PE")

_C = {}


def _lim(c, n=240):
    if len(c) > n:
        c.clear()


def _recorte(img, ar, foco, zoom):
    h, w = img.shape[:2]
    cw, ch = (h * ar, h) if w / h > ar else (w, w / ar)
    cw, ch = cw / zoom, ch / zoom
    x = min(max(foco[0] * w - cw / 2, 0), w - cw)
    y = min(max(foco[1] * h - ch / 2, 0), h - ch)
    return img[int(y):int(y + ch), int(x):int(x + cw)]


def _persona(img):
    """Reusa el recortador de personas del kit (bt_biografia_texto): mismo modelo, sin descargar dos veces."""
    global _BT
    if _BT is None:
        import importlib.util
        p = os.path.join(os.path.dirname(os.path.abspath(PE.__file__)), "fx", "bt_biografia_texto.py")
        spec = importlib.util.spec_from_file_location("_np_bt", p)
        _BT = importlib.util.module_from_spec(spec)
        _BT.PE = PE
        spec.loader.exec_module(_BT)
    m = _BT.persona(img, umbral=0.3, borde=1.0)
    # el modelo es de autorretrato: con dos personas o de lejos acierta más por mitades
    w = img.shape[1]
    for x0, x1 in ((0, int(w * .62)), (int(w * .38), w)):
        m[:, x0:x1] = np.maximum(m[:, x0:x1], _BT.persona(np.ascontiguousarray(img[:, x0:x1]), umbral=0.3, borde=1.0))
    return m


_BT = None


def _afina(img, m):
    """GrabCut sembrado con la máscara de persona: recupera piernas y faldas que el modelo de autorretrato se come."""
    cv2.setRNGSeed(7)
    w = 360
    h = max(int(w * img.shape[0] / img.shape[1]), 16)
    sm = cv2.resize(img, (w, h), interpolation=cv2.INTER_AREA)
    mm = cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA)
    seguro = cv2.erode((mm > 200).astype(np.uint8), np.ones((5, 5), np.uint8))
    if seguro.sum() < 60:
        return m
    zona = cv2.dilate((mm > 90).astype(np.uint8), np.ones((29, 7), np.uint8))
    g = np.where(zona > 0, cv2.GC_PR_BGD, cv2.GC_BGD).astype(np.uint8)
    g[mm > 90] = cv2.GC_PR_FGD
    g[seguro > 0] = cv2.GC_FGD
    cv2.grabCut(sm, g, None, np.zeros((1, 65)), np.zeros((1, 65)), 3, cv2.GC_INIT_WITH_MASK)
    out = (((g == 1) | (g == 3)) * 255).astype(np.uint8)
    out = cv2.morphologyEx(out, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
    return cv2.resize(out, (img.shape[1], img.shape[0]), interpolation=cv2.INTER_LINEAR)


def _cajas(img, cajas):
    """GrabCut dentro de cada caja [x0, y0, x1, y1] (fracción del encuadre). Sirve para animales, coches u objetos."""
    cv2.setRNGSeed(7)
    s = cv2.resize(img, (320, max(int(320 * img.shape[0] / img.shape[1]), 16)), interpolation=cv2.INTER_AREA)
    H, W = s.shape[:2]
    out = np.zeros((H, W), np.uint8)
    for x0, y0, x1, y1 in cajas:
        r = (int(max(x0, 0) * W), int(max(y0, 0) * H), int((min(x1, 1) - max(x0, 0)) * W) - 1, int((min(y1, 1) - max(y0, 0)) * H) - 1)
        if r[2] < 8 or r[3] < 8:
            continue
        m = np.zeros((H, W), np.uint8)
        cv2.grabCut(s, m, r, np.zeros((1, 65)), np.zeros((1, 65)), 3, cv2.GC_INIT_WITH_RECT)
        out[(m == 1) | (m == 3)] = 255
    return cv2.resize(out, (img.shape[1], img.shape[0]), interpolation=cv2.INTER_LINEAR)


def _renglon(im, hueco, desnivel=.02):
    """Rellena `hueco` (bool) con el fondo que hay a sus dos lados: toma la columna de la izquierda y la de la derecha, busca
    cuánto sube o baja una respecto a la otra (horizonte chueco) y las funde en diagonal. Cielo, sierra y piso siguen derecho."""
    out = im.astype(np.float32)
    h, w = hueco.shape
    xs, ys = np.nonzero(hueco.any(0))[0], np.nonzero(hueco.any(1))[0]
    if not len(xs):
        return out
    x0, x1 = int(xs[0]), int(xs[-1]) + 1
    izq = out[:, max(x0 - 7, 0):x0].mean(1) if x0 >= 3 else None
    der = out[:, x1:x1 + 7].mean(1) if x1 <= w - 3 else None
    if izq is None and der is None:
        return out
    izq, der = (der if izq is None else izq), (izq if der is None else der)
    gi, gd = np.gradient(cv2.blur(izq.mean(1)[:, None], (1, 5))[:, 0]), np.gradient(cv2.blur(der.mean(1)[:, None], (1, 5))[:, 0])
    r = max(int(round(h * desnivel)), 1)       # tope chico: con más, el horizonte brinca de un cuadro a otro
    v = np.arange(r, h - r)
    d = max(range(-r, r + 1), key=lambda q: float((gi[v] * gd[v + q]).sum()) - .02 * abs(q))
    p = np.clip((np.arange(x0, x1, dtype=np.float32) - x0) / max(x1 - x0, 1), 0, 1)[None, :]
    y = np.arange(h, dtype=np.float32)[:, None]
    toma = lambda c, yy: cv2.remap(c[:, None].astype(np.float32), np.zeros_like(yy), yy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    ya, yb = np.repeat(y, p.shape[1], 1) - p * d, np.repeat(y, p.shape[1], 1) + (1 - p) * d
    f = toma(izq, ya) * (1 - p[..., None]) + toma(der, yb) * p[..., None]
    z = hueco[:, x0:x1]
    out[:, x0:x1][z] = f[z]
    return out


def _mate_caja(img, caja, base, umbral=30.0, desnivel=.02):
    """Sujeto dentro de la caja que camina: lo que se despega del fondo continuado por renglones, más lo que halló GrabCut."""
    w = 480
    h = max(int(w * img.shape[0] / img.shape[1]), 16)
    s = cv2.resize(img, (w, h), interpolation=cv2.INTER_AREA)
    x0, y0, x1, y1 = [int(np.clip(v, 0, 1) * n) for v, n in zip(caja, (w, h, w, h))]
    hu = np.zeros((h, w), bool)
    hu[y0:y1, max(x0 - 3, 0):x1 + 3] = True
    if x0 < 3 and x1 > w - 3:
        return base
    d = np.abs(_renglon(s, hu, desnivel) - s.astype(np.float32)).max(2)
    m = ((d > umbral) & hu).astype(np.uint8) * 255
    piso = int(y0 + (y1 - y0) * .80)                     # abajo manda GrabCut: ahí la sombra también se despega
    m[piso:] = 0
    m = cv2.morphologyEx(cv2.max(m, cv2.resize(base, (w, h), interpolation=cv2.INTER_AREA)), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    cs, hi = cv2.findContours((m > 110).astype(np.uint8), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    for c, q in zip(cs, hi[0] if hi is not None else []):  # huecos chicos (rayos de la rueda, brazo y manubrio) se cierran
        if q[3] >= 0 and cv2.contourArea(c) < .05 * (x1 - x0) * (y1 - y0):
            cv2.drawContours(m, [c], -1, 255, -1)
    nl, lb, st, _ = cv2.connectedComponentsWithStats((m > 110).astype(np.uint8), 8)
    if nl < 2:
        return base
    may = st[1:, 4].max()
    m = (np.isin(lb, [c for c in range(1, nl) if st[c][4] > may * .025]) * 255).astype(np.uint8)
    return cv2.resize(m, (img.shape[1], img.shape[0]), interpolation=cv2.INTER_LINEAR)


def _profundidad(img, s, gw, gh, key):
    """Devuelve (z, sujeto) en la rejilla gw×gh. z en unidades de alto de ventana, positivo = hacia la cámara."""
    if key in _C:
        return _C[key]
    hz = float(s.get("horizonte", 0.55))
    A = float(s.get("piso", 0.85))
    v = ((np.arange(gh, dtype=np.float32) + .5) / gh)[:, None]
    u = ((np.arange(gw, dtype=np.float32) + .5) / gw)[None, :]
    n = np.clip((v - hz) / max(1 - hz, .05), 0, 1)
    cv = float(s.get("curva", 1.15))            # >1.15: el piso sale despacio junto a la pared y se dispara al frente
    z = np.repeat(A * n ** cv, gw, 1).astype(np.float32)
    g = cv2.resize(img, (gw, gh), interpolation=cv2.INTER_AREA)
    lab = cv2.cvtColor(g, cv2.COLOR_BGR2LAB).astype(np.float32)
    # arriba del horizonte: lo que no se parece al cielo de su renglón sale en columnas (árboles, casas, postes)
    alt = float(s.get("columnas", 0.30))
    if alt > 0:
        cielo = np.percentile(lab[: max(int(gh * hz * .8), 2), :, 0], 80)
        dif = np.clip((cielo - lab[..., 0] - float(s.get("umbral_col", 28))) / 90, 0, 1)
        dif = cv2.medianBlur((dif * 255).astype(np.uint8), 5).astype(np.float32) / 255
        if s.get("sigue"):                               # el sujeto no es paisaje: no cuenta como columna
            for x0, y0, x1, y1 in s["cajas"]:
                dif[max(int(y0 * gh) - 6, 0):int(y1 * gh) + 6, max(int(x0 * gw) - 8, 0):max(int(x1 * gw) + 8, 0)] = 0
        # solo lo que nace del horizonte: las nubes no son columnas
        nl0, lb0 = cv2.connectedComponents((dif > .1).astype(np.uint8), 8)
        r = int(np.clip(hz * gh, 2, gh - 1))
        toca = np.unique(lb0[max(r - 3, 0): r + 3])
        dif *= np.isin(lb0, toca[toca > 0]) | (v >= hz)
        lados = np.clip(np.abs(u - .5) * 2.0, 0, 1) ** 2.2
        arriba = (v < hz).astype(np.float32)
        z += alt * dif * (.18 + .82 * lados) * arriba
        z = np.maximum(z, alt * lados * np.clip((dif - .15) * 2, 0, 1) * np.clip(1 - (v - hz) * 4, 0, 1))
    # relieve fino del piso: los ladrillos no quedan a ras
    fino = lab[..., 0] - cv2.GaussianBlur(lab[..., 0], (0, 0), 3)
    z += float(s.get("grumo", 0.05)) * np.clip(fino / 40, -1, 1) * np.clip(n * 3, 0, 1)
    suj = np.zeros((gh, gw), np.uint8)
    # rollos: el piso ondula y la pared se enrosca hacia la cámara en las orillas, como cuando la profundidad se equivoca
    ro = float(s.get("rollo", 0))
    if ro > 0:
        lado = np.clip((np.abs(u - .5) * 2 - .62) / .38, 0, 1) ** 1.6
        z += ro * lado * (.55 + .45 * np.sin(v * 9 + float(key[1]) * 1.7 + u * 5)) * np.clip((v - .02) * 5, 0, 1) * np.clip((v - hz + .30) / .30, 0, 1)
    if s.get("mate") == "persona":
        suj = cv2.resize(_afina(img, _persona(img)), (gw, gh), interpolation=cv2.INTER_AREA)
    if s.get("cajas"):
        mc = _cajas(img, s["cajas"])
        if s.get("sigue"):
            mc = _mate_caja(img, s["cajas"][0], mc, float(s.get("despega", 30)), float(s.get("desnivel", .02)))
        suj = np.maximum(suj, cv2.resize(mc, (gw, gh), interpolation=cv2.INTER_AREA))
    b = suj > 110
    zf = z.copy()                    # el fondo sin sujeto: lo que queda detrás de él no se vuelve un agujero
    if b.any():
        nl, lbl, st, _ = cv2.connectedComponentsWithStats(b.astype(np.uint8), 8)
        dist = cv2.distanceTransform(b.astype(np.uint8), cv2.DIST_L2, 3)
        for k in range(1, nl):
            x, y, w, h, area = st[k]
            if area < gw * gh * .002:
                b[lbl == k] = False
                continue
            base = (y + h - .5) / gh
            zb = A * np.clip((base - hz) / max(1 - hz, .05), 0, 1) ** cv if base < .985 else A * float(s.get("base_suj", .6))
            m = lbl == k
            z[m] = zb + float(s.get("bulto", .09)) * np.clip(dist[m] / max(dist[m].max(), 1), 0, 1) ** .5
    if s.get("prof"):
        d = cv2.resize(cv2.cvtColor(PE_R.source(s["prof"]).frame(0), cv2.COLOR_BGR2GRAY), (gw, gh), interpolation=cv2.INTER_AREA)
        z = d.astype(np.float32) / 255 * A
        zf = z.copy()
    _lim(_C)
    _C[key] = (z, b, zf)
    return z, b, zf


PE_R = None


def np_relieve(R, s, i, k):
    """Plano: src, in, speed, dur; encuadre (foco, zoom, aspecto); horizonte, piso, columnas, umbral_col, mate|cajas|prof;
    luz (brillo de los bloques del piso), luz_suj, junta (negro entre hileras), ladrillo (true: alto real de la hilera), nitido (true: el sujeto entero, sin romperse), despega (cuánto debe distinguirse del fondo; súbelo con nubes), desnivel (cuánto puede subir el horizonte de un lado al otro, 0.02), curva (qué tan tarde se levanta el piso), relleno ("renglon": cielo y piso siguen derecho detrás del sujeto);
    rollo (la pared se enrosca en las orillas), ondas (lomas del piso), sigue [[seg, x0, y0, x1, y1]] caja que camina con el sujeto,
    foco_fin; rodea [[cuadro, yaw, pitch, acerca, cx, cy, ladeo]] recorrido libre, o cámara simple: yaw [de, a] y pitch [de, a] en grados, acerca [de, a], ancho (ventana / cuadro), cy; arma (cuadros),
    deshace [inicio, fin] (cuadros), celda (px a 1080 de lado corto)."""
    global PE_R
    PE_R = R
    W, H = R.W, R.H
    vert = PE.fmt(W, H) != "h"
    t = float(s.get("in", 0)) + i / R.fps * float(s.get("speed", 1))
    src = R.source(s["src"]).frame(t)
    ar = float(s.get("aspecto_v" if vert else "aspecto", .9 if vert else 16 / 9))
    foco = s.get("foco_v" if vert else "foco", s.get("foco", [.5, .5]))
    fin = s.get("foco_v_fin" if vert else "foco_fin")
    if fin:                                             # el encuadre de la toma persigue al sujeto
        pf = i / max(s["dur"] - 1, 1)
        foco = [round(foco[e] + (fin[e] - foco[e]) * pf, 4) for e in (0, 1)]
    img = _recorte(src, ar, foco, float(s.get("zoom", 1.0)))
    iw = 960 if ar >= 1 else 720
    fina_img = img
    img = cv2.resize(img, (iw, int(round(iw / ar))), interpolation=cv2.INTER_AREA)
    ih = img.shape[0]
    q = dict(s)
    if vert and "cajas_v" in s:
        q["cajas"] = s["cajas_v"]
    if s.get("sigue"):                                  # caja que camina con el sujeto, medida sobre la toma entera: [[segundo, x0, y0, x1, y1]…]
        ks = s["sigue"]
        cj = [float(np.interp(t, [c[0] for c in ks], [c[e] for c in ks])) for e in range(1, 5)]
        sh, sw = src.shape[:2]
        cw, ch = ((sh * ar, sh) if sw / sh > ar else (sw, sw / ar))
        cw, ch = cw / float(s.get("zoom", 1.0)), ch / float(s.get("zoom", 1.0))
        ox, oy = min(max(foco[0] * sw - cw / 2, 0), sw - cw), min(max(foco[1] * sh - ch / 2, 0), sh - ch)
        q["cajas"] = [[round((cj[0] * sw - ox) / cw, 4), round((cj[1] * sh - oy) / ch, 4), round((cj[2] * sw - ox) / cw, 4), round((cj[3] * sh - oy) / ch, 4)]]
    if vert and "horizonte_v" in s:
        q["horizonte"] = s["horizonte_v"]

    # rejilla: celdas anchas y bajas (ladrillo); el sujeto va al doble de densidad
    paso = float(s.get("celda", 7.0))
    gw = int(iw / paso) * 2
    gh = int(ih / (paso * .72)) * 2
    key = (s["src"], round(t, 3), W, H, repr([q.get(x) for x in ("horizonte", "piso", "columnas", "umbral_col", "cajas", "mate", "grumo", "bulto", "base_suj", "prof", "rollo", "curva", "despega", "desnivel")]), tuple(foco), ar, gw)
    z, suj, zf = _profundidad(img, q, gw, gh, key)
    col = cv2.resize(img, (gw, gh), interpolation=cv2.INTER_AREA)
    # detrás del sujeto: relleno de alrededor, muy difuminado y en penumbra con orilla ancha, para que
    # nunca se lea una segunda silueta
    fondo = img
    colf = col
    if suj.any():
        ch = 180
        cw = int(ch * ar)
        hueco_s = cv2.dilate(cv2.resize(suj.astype(np.uint8) * 255, (cw, ch), interpolation=cv2.INTER_NEAREST), np.ones((13, 13), np.uint8))
        rell = cv2.inpaint(cv2.resize(img, (cw, ch), interpolation=cv2.INTER_AREA), hueco_s, 5, cv2.INPAINT_TELEA)
        rell = cv2.convertScaleAbs(cv2.GaussianBlur(rell, (0, 0), 5), alpha=float(s.get("sombra", .5)))
        ancha = cv2.GaussianBlur(cv2.dilate(hueco_s, np.ones((13, 13), np.uint8)), (0, 0), 6)
        ancha = np.maximum(ancha, hueco_s)
        if s.get("relleno") == "renglon":               # cielo, horizonte y piso siguen derecho por detrás del sujeto: ni sombra ni silueta
            rell = cv2.resize(img, (cw, ch), interpolation=cv2.INTER_AREA).astype(np.float32)
            hh = cv2.dilate(hueco_s, np.ones((3, 9), np.uint8)) > 40
            rell = _renglon(rell, hh, float(s.get("desnivel", .02)))
            grano = np.random.default_rng(5).normal(0, 3.0, (ch, cw, 1))
            rell = np.clip(rell + grano * hh[..., None], 0, 255).astype(np.uint8)
            ancha = cv2.GaussianBlur(cv2.dilate(hueco_s, np.ones((3, 9), np.uint8)), (0, 0), 1.5)
        fondo = PE.mezcla(img, cv2.resize(rell, (iw, ih), interpolation=cv2.INTER_LINEAR), cv2.resize(ancha, (iw, ih), interpolation=cv2.INTER_LINEAR))
        colf = cv2.resize(fondo, (gw, gh), interpolation=cv2.INTER_AREA)

    p = i / max(s["dur"] - 1, 1)
    e = p * p * (3 - 2 * p) * .6 + p * .4
    lerp = lambda a: a[0] + (a[1] - a[0]) * e
    yaw = np.radians(lerp(s.get("yaw", [-13, 11])))
    pit = np.radians(lerp(s.get("pitch", [8, 6])))
    esc = float(s.get("ancho_v" if vert else "ancho", .84 if vert else .66)) * W / ar * lerp(s.get("acerca", [1.0, 1.06]))
    cx, cy = W * .5, H * float(s.get("cy_v" if vert else "cy", .49 if vert else .50))
    rol = 0.0
    ro = s.get("rodea_v" if vert else "rodea", s.get("rodea"))
    if ro:                                              # recorrido libre: [[cuadro, yaw, pitch, acerca, cx, cy, ladeo]…] con curva suave
        ks = np.float32([[float(x) for x in c] for c in ro])
        j = int(np.clip(np.searchsorted(ks[:, 0], i, "right") - 1, 0, len(ks) - 2))
        p0, p1, p2, p3 = ks[max(j - 1, 0)], ks[j], ks[j + 1], ks[min(j + 2, len(ks) - 1)]
        w = float(np.clip((i - p1[0]) / max(p2[0] - p1[0], 1), 0, 1))
        d1 = (p2 - p0) * (p2[0] - p1[0]) / max(p2[0] - p0[0], 1)
        d2 = (p3 - p1) * (p2[0] - p1[0]) / max(p3[0] - p1[0], 1)
        c = (2 * w**3 - 3 * w**2 + 1) * p1 + (w**3 - 2 * w**2 + w) * d1 + (3 * w**2 - 2 * w**3) * p2 + (w**3 - w**2) * d2
        yaw, pit, rol = np.radians(c[1]), np.radians(c[2]), np.radians(c[6])
        esc = float(s.get("ancho_v" if vert else "ancho", .84 if vert else .66)) * W / ar * c[3]
        cx, cy = W * c[4], H * c[5]
    ola = float(s.get("ondas", 0))
    D = float(s.get("dist", 2.5))
    A = float(q.get("piso", .85))
    pz = A * .25
    cr, sr = np.cos(rol), np.sin(rol)
    cyw, syw, cp, sp = np.cos(yaw), np.sin(yaw), np.cos(pit), np.sin(pit)

    def proy(x, y, zz, lomas=True):
        if ola > 0 and lomas:                                     # lomas: el piso cercano sube y baja, y se levanta en las orillas
            nz = np.clip(zz / max(A, .01), 0, 1)
            y = y - ola * nz * (.5 * np.sin(x * 3.1 + t * .9) + .35 * np.sin(x * 6.3 - zz * 5 + t * 1.6) + .9 * np.clip(np.abs(x) / (ar / 2) - .45, 0, 1) ** 1.5)
        zz = zz - pz
        x1 = x * cyw + zz * syw
        z1 = -x * syw + zz * cyw
        y1 = y * cp + z1 * sp            # mira un poco desde arriba: lo cercano baja
        z2 = -y * sp + z1 * cp + pz
        f = D / np.maximum(D - z2, .25) * esc
        return cx + (x1 * cr - y1 * sr) * f, cy + (x1 * sr + y1 * cr) * f, z2, f

    out = np.zeros((H, W, 3), np.uint8)

    # armado y deshecho
    seed = PE.hash_estable((s.get("semilla", 3), gw, gh)) % (2 ** 31)
    rk = "r%d_%d_%d" % (seed, gw, gh)
    if rk not in _C:
        rg = np.random.default_rng(seed)
        _C[rk] = rg.random((gh, gw, 3)).astype(np.float32)
    rnd = _C[rk]
    arma = float(s.get("arma", 0))
    a = 1.0 if arma <= 0 else min((i + arma * .2) / (arma * 1.2), 1.0)
    ds = s.get("deshace")
    d = 0.0 if not ds else float(np.clip((i - ds[0]) / max(ds[1] - ds[0], 1), 0, 1))

    u = ((np.arange(gw, dtype=np.float32) + .5) / gw - .5) * ar
    v = (np.arange(gh, dtype=np.float32) + .5) / gh - .5
    X = np.repeat(u[None, :], gh, 0)
    Y = np.repeat(v[:, None], gw, 1)
    liso = 0.012

    # 1) el fondo lejano va nítido, como un muro: la misma imagen proyectada, menos donde hay relieve
    if a > 0 and d < 1:
        esq = [(-ar / 2, -.5), (ar / 2, -.5), (ar / 2, .5), (-ar / 2, .5)]
        pts = np.float32([proy(np.float32(x), np.float32(y), np.float32(0))[:2] for x, y in esq])
        M = cv2.getPerspectiveTransform(np.float32([(0, 0), (iw, 0), (iw, ih), (0, ih)]), pts)
        muro = cv2.warpPerspective(fondo, M, (W, H), flags=cv2.INTER_LINEAR)
        mm = (zf < liso).astype(np.uint8) * 255
        mm = cv2.dilate(mm, np.ones((7, 7), np.uint8))       # la pared se mete tantito bajo los bloques: sin costura negra
        mm = cv2.resize(mm, (iw, ih), interpolation=cv2.INTER_LINEAR)
        mm = cv2.warpPerspective(mm, M, (W, H), flags=cv2.INTER_LINEAR)
        mm = cv2.convertScaleAbs(mm, alpha=max(min(a * 2.5, 1) * (1 - d * 1.6), 0))
        out = PE.mezcla(out, muro, mm)

    # 2) los bloques, de lejos a cerca
    zs_s = z
    idx_y, idx_x = np.mgrid[0:gh, 0:gw]
    gruesa = (idx_y % 2 == 0) & (idx_x % 2 == 0)
    capas = [(zf, colf, np.zeros_like(suj), (zf >= liso) | (d > 0))]
    nitido = bool(s.get("nitido")) and suj.any() and a >= 1 and d <= 0
    if suj.any() and not nitido:
        capas.append((z, col, suj, suj))
    for z, col, sj, vis in capas:
        n = np.clip(z / max(A, .01), 0, 1)
        fina = sj | (z >= liso) & (n < .22)        # cerca del horizonte y en el sujeto: celda fina
        bloque_fino = fina[::2, ::2].repeat(2, 0).repeat(2, 1)[:gh, :gw]
        vis = vis & np.where(bloque_fino, True, gruesa)
        if a < 1:
            vis &= rnd[..., 0] < np.clip(a * 1.9 - (1 - n) * .2, 0, 1)
        if d > 0:
            vis &= rnd[..., 1] > (d * 1.35 - .12 - (1 - n) * .12)
        jj, ii = np.nonzero(vis)
        if len(jj):
            fino = bloque_fino[jj, ii]
            size = np.where(fino, 1.0, 2.0).astype(np.float32)
            du, dv = ar / gw, 1.0 / gh
            x = X[jj, ii] + np.where(fino, 0, du / 2)
            y = Y[jj, ii] + np.where(fino, 0, dv / 2)
            # hileras de ladrillo corridas media celda
            x = x + np.where(~fino & ((jj // 2) % 2 == 1), du, 0)
            zz = z[jj, ii].copy()
            nn = n[jj, ii]
            if a < 1:
                ea = 1 - (1 - a) ** 3
                zz = zz * ea
                y = y + (1 - ea) * (rnd[jj, ii, 2] - .2) * .5
            if d > 0:
                dd = d ** 1.7
                r0, r1, r2 = rnd[jj, ii, 0] - .5, rnd[jj, ii, 1], rnd[jj, ii, 2] - .5
                y = y + dd * (.15 + .9 * r1 * r1)
                x = x + dd * r0 * .35
                zz = zz + dd * r2 * .6
            sx, sy, z2, f = proy(x, y, zz)
            hueco = np.clip(nn * 1.6, 0, 1)
            hueco = np.where(sj[jj, ii], hueco * .12, hueco)
            fx = 1.12 - .24 * hueco - .25 * d
            fy = 1.14 - float(s.get("junta", .52)) * hueco - .25 * d
            hw = np.maximum(du * size * fx * f * cyw / 2, .7)
            hh = np.maximum(dv * size * fy * f / 2, .7)
            if s.get("ladrillo"):                        # alto del ladrillo = lo que de verdad separa a esta hilera de la que sigue
                ps = np.where(fino, 1, 2)
                ab = np.minimum(jj + ps, gh - 1)
                zs = z[ab, ii] * (zz / np.maximum(z[jj, ii], 1e-4)) if a < 1 else z[ab, ii]
                sig = proy(x, y + dv * ps, np.where(np.abs(zs - zz) < .35, zs, zz))[1]
                hh = np.clip((sig - sy) * fy / 2, hh * .5, dv * size * f * 1.9)
                hh = np.maximum(hh, .7)
            # inclinación de la hilera por el giro de cámara
            ex, ey = proy(x + du, y, zz)[:2]
            pend = (ey - sy) / np.maximum(ex - sx, 1e-3)
            c = col[jj, ii].astype(np.float32) * np.where(sj[jj, ii], float(s.get("luz_suj", 1.0)), float(s.get("luz", 1.0)) ** np.clip((Y[jj, ii] + .5 - float(q.get("horizonte", .55))) / .12, 0, 1))[:, None]
            c *= (1.0 - .16 * hueco + .34 * hueco * (rnd[jj, ii, 2] - .5))[:, None]
            c = np.clip(c, 0, 255)
            orden = np.argsort(z2, kind="stable")
            dy = pend * hw
            q4 = np.stack([sx - hw, sy - hh - dy, sx + hw, sy - hh + dy, sx + hw, sy + hh + dy, sx - hw, sy + hh - dy], 1)
            dentro = (sx > -20) & (sx < W + 20) & (sy > -20) & (sy < H + 20)
            orden = orden[dentro[orden]]
            polys = np.round(q4[orden] * 4).astype(np.int32).reshape(-1, 4, 2)
            cols = c[orden].astype(np.uint8).tolist()
            fill = cv2.fillConvexPoly
            for poly, cc in zip(polys, cols):
                fill(out, poly, cc, cv2.LINE_8, 2)
    if nitido:
        # el sujeto va entero y con toda su definición, parado en su profundidad: lo que se rompe es el piso, no él
        nl, lbl, st, _ = cv2.connectedComponentsWithStats(suj.astype(np.uint8), 8)
        fh, fw = fina_img.shape[:2]
        if fw > 1600:
            fina_img = cv2.resize(fina_img, (1600, int(1600 * fh / fw)), interpolation=cv2.INTER_AREA)
            fh, fw = fina_img.shape[:2]
        orden = sorted(range(1, nl), key=lambda c: float(zs_s[lbl == c].mean()))
        if s.get("sigue") and nl > 2:                       # una sola caja = un solo sujeto: rueda y jinete no se separan
            may = max(orden, key=lambda c: st[c][4])
            lbl = np.where((lbl > 0) & (st[lbl][..., 4] >= gw * gh * .0015), may, 0)
            orden = [may]
        for c in orden:
            m = lbl == c
            if m.sum() < gw * gh * .002:
                continue
            zc = float(np.median(zs_s[m]))
            xc = (st[c][0] + st[c][2] / 2) / gw * ar - ar / 2
            nz = min(max(zc / max(A, .01), 0), 1)
            sube = ola * nz * (.5 * np.sin(xc * 3.1 + t * .9) + .35 * np.sin(xc * 6.3 - zc * 5 + t * 1.6))
            esq = [(-ar / 2, -.5), (ar / 2, -.5), (ar / 2, .5), (-ar / 2, .5)]
            pts = np.float32([proy(np.float32(x), np.float32(y - sube), np.float32(zc), False)[:2] for x, y in esq])
            M = cv2.getPerspectiveTransform(np.float32([(0, 0), (fw, 0), (fw, fh), (0, fh)]), pts)
            mk = cv2.resize(m.astype(np.uint8) * 255, (fw, fh), interpolation=cv2.INTER_CUBIC)
            kb = max(int(fw / gw * 2.2) | 1, 3)
            mk = cv2.convertScaleAbs(cv2.subtract(cv2.GaussianBlur(mk, (kb, kb), 0), 110), alpha=255 / 80.0)
            mk = cv2.warpPerspective(mk, M, (W, H), flags=cv2.INTER_LINEAR)
            fu = cv2.warpPerspective(cv2.convertScaleAbs(fina_img, alpha=float(s.get("luz_suj", 1.0))), M, (W, H), flags=cv2.INTER_LINEAR)
            out = PE.mezcla(out, fu, mk)
    return out


SHOTS = {"np_relieve": np_relieve}
