"""Plugin rr_rectangulos_revelado — revelado por rectángulos (referencia De6cEBiI2rx, 16.4 s, 392 cuadros a 24 fps).

La técnica: el plano siguiente (B) NO entra por corte ni por disolvencia. Se asoma por RECTÁNGULOS de borde duro
(sin marco, sin sombra, sin difuminado) que aparecen encima del plano actual (A), saltan de sitio cada 2–6 cuadros,
se suman hasta cubrir, y al final B queda «casi completo» (encogido al 84–97 %, con A asomando como marco) y
parpadea A/B de a 1 cuadro antes del corte seco. A y B siguen corriendo debajo: el rectángulo es una VENTANA a B.

Registros:
  SHOTS  rr_revelado      escena completa: plano A + plano B + lista de pasos medidos (o generados con "auto")
  TRANS  rr_rectangulos   la misma transición como `tin` entre dos planos cualesquiera del EDL
  GFX    rr_hud           panel HUD translúcido (filas de cifras que cambian + barra que parpadea)
  POST   rr_glitch        falla digital de barras desplazadas y bloques verdes/rojos (1–4 cuadros)

Plano de la escena:
  {"scene": "rr_revelado", "dur": 50,
   "franja": {"ar": 1.776, "cy": 0.5, "fondo": "#000000"},     # franja apaisada centrada en vertical; omitir = cuadro completo
   "a": {<placa>}, "b": {<placa>, "inset": [x0,y0,x1,y1], "grano": 0.10},
   "alts": {"nombre": {<placa>}},                               # variantes de A para destellos ("alt": "nombre")
   "pasos": [ {"f": 7, "rects": [[.52,.115,.746,.895]]},        # ventana registrada (B en su sitio final)
              {"f": 13, "rects": [...], "za": {"s": 1.25}},     # + golpe de zoom al plano A
              {"f": 28},                                        # A solo (la ventana se apaga)
              {"f": 40, "b": true},                             # B casi completo (encogido a "inset")
              {"f": 45}, {"f": 46, "b": true}, ... ] }          # estrobo A/B de 1 cuadro
  o "pasos": {"auto": "acumula" | "salta" | "tiras" | "cajas", "inicio": 8, "paso": 3, "estrobo": 4, "semilla": 1}

Placa: {"src": ..., "in": ..., "speed": ..., "cam": {...}, "look": ...}  (igual que un plano del motor) o
       {"gen": "luna" | "noche" | "color", ...}  (generada por código), más:
       "tono": {...}  etalonaje de cine para tomas filmadas (niveles, gamma, saturación y luz que cae hacia las orillas),
       "tapa": [...]  borra una marca chica que sale en la toma siguiendo puntos medidos en el clip,
       "respeta": "rojo"  deja vivo ese color debajo del look, "negativo": true  invierte la toma antes del look,
       "toon": {...}  look de celdas planas (posterizado + mapa de color + línea), "neon": {...} silueta oscura con
       contorno rojo, "lavado": {...} versión desaturada y clara, "caja": {"ar": 1.333, "fondo": "#222222"} ventana 4:3,
       "hud": {...} panel HUD, "grano": 0.05.
Rectángulo: [x0,y0,x1,y1] en fracción de la franja (ventana registrada), o dict
       {"r": [x0,y0,x1,y1], "de": [u0,v0,u1,v1]}            ventana REENCUADRADA: muestra ese recorte de B
       {"r": [x0,y0,x1,y1], "t": 1.25}                      ventana a OTRO INSTANTE: B congelada en ese segundo del clip
       {"c": [cx,cy], "w": .55, "h": .86, "rz": 33, "de": [...]}  recuadro girado (w en fracción del ancho, h del alto)
Claves de paso: "f", "rects", "b", "inset", "za" {s,x,y}, "gan" (ganancia + resplandor de A), "alt", "dx" [dx,dy]
       (desfase SOLO en el primer cuadro del paso: el «brinco» de 1 cuadro medido), "glitch": true, "zb" {s,x,y} zoom de B.
"""
import math
import numpy as np, cv2

PE = globals().get("PE")

# ----------------------------------------------------------------------------- medidas del original
INSET_STD = [0.051, 0.051, 0.949, 0.949]      # B «casi completo»: 89.8 % del cuadro, A asoma 5.1 % por lado
FRANJA_AR = 1080 / 608                        # franja apaisada medida: 1080x608 dentro de 1080x1920 (y 656..1263)


# ----------------------------------------------------------------------------- looks por código
_lutc = {}


def _lut(stops, niveles=0, gamma=1.0):
    key = (str(stops), niveles, gamma)
    if key not in _lutc:
        lut = PE.build_lut([(a, b) for a, b in stops], gamma)
        if niveles and niveles > 1:
            idx = (np.floor(np.arange(256) / 256.0 * niveles) + 0.5) / niveles * 255
            lut = lut[np.clip(idx, 0, 255).astype(np.uint8)]
        _lutc[key] = lut
    return _lutc[key]


def toon(img, t):
    """Look de celdas planas: suaviza, posteriza la luminancia en N niveles, la pasa por un mapa de color saturado
    y dibuja la línea oscura. t: {"stops": [[0,"#.."],...], "niveles": 5, "linea": "#1a0a24", "grosor": 2, "gamma": 1}"""
    h, w = img.shape[:2]
    sm = cv2.resize(img, (w // 2, h // 2), interpolation=cv2.INTER_AREA)
    sm = cv2.bilateralFilter(sm, 7, 45, 7)
    g = cv2.cvtColor(sm, cv2.COLOR_BGR2GRAY)
    g = cv2.normalize(g, None, t.get("lo", 6), t.get("hi", 250), cv2.NORM_MINMAX)
    g = cv2.medianBlur(g, 5)
    out = cv2.LUT(cv2.merge([g, g, g]), _lut(t["stops"], t.get("niveles", 5), t.get("gamma", 1.0)))
    out = cv2.resize(out, (w, h), interpolation=cv2.INTER_LINEAR)
    if t.get("linea", "#12081c"):
        gb = cv2.GaussianBlur(g, (0, 0), 1.2)
        ed = cv2.adaptiveThreshold(gb, 255, cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY_INV, 9, t.get("umbral", 7))
        ed = cv2.medianBlur(ed, 3)
        ed = cv2.resize(ed, (w, h), interpolation=cv2.INTER_LINEAR)
        if t.get("grosor", 2) > 2:
            ed = cv2.dilate(ed, np.ones((2, 2), np.uint8))
        col = np.full_like(out, PE.hex2bgr(t.get("linea", "#12081c")))
        m = cv2.merge([ed, ed, ed])
        out = cv2.add(cv2.multiply(out, 255 - m, scale=1 / 255), cv2.multiply(col, m, scale=1 / 255))
    return out


def neon(img, t):
    """Silueta oscura con contorno de color: casi negro azulado + bordes rojos (y algunos turquesa).
    t: {"fondo": "#03040c", "borde": "#ff2a3a", "borde2": "#19c8b8", "nivel": 0.16, "grosor": 3}"""
    h, w = img.shape[:2]
    g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    g = cv2.GaussianBlur(g, (0, 0), 2.2)
    ed = cv2.Canny(g, t.get("c1", 30), t.get("c2", 80))
    n, lab, st, _ = cv2.connectedComponentsWithStats(ed, connectivity=8)
    keep = np.zeros(n, np.uint8)
    keep[1:][st[1:, cv2.CC_STAT_AREA] > t.get("min", 60)] = 255       # solo contornos largos: figuras, no textura
    ed = keep[lab]
    ed = cv2.dilate(ed, np.ones((t.get("grosor", 3),) * 2, np.uint8))
    ed = cv2.GaussianBlur(ed, (0, 0), 0.8)
    base = cv2.LUT(cv2.merge([g, g, g]), _lut([[0, t.get("fondo", "#03040c")], [1, t.get("alto", "#16303a")]]))
    base = cv2.convertScaleAbs(base, alpha=t.get("nivel", 0.9))
    xs = np.linspace(0, 1, w, dtype=np.float32)[None, :]
    right = np.repeat((np.clip((xs - .62) / .1, 0, 1) * 255).astype(np.uint8), h, 0)   # a la derecha el contorno es turquesa
    e3 = cv2.merge([ed, ed, ed])
    c1 = np.full_like(img, PE.hex2bgr(t.get("borde", "#ff2a3a")))
    c2 = np.full_like(img, PE.hex2bgr(t.get("borde2", "#19c8b8")))
    r3 = cv2.merge([right, right, right])
    col = cv2.add(cv2.multiply(c1, 255 - r3, scale=1 / 255), cv2.multiply(c2, r3, scale=1 / 255 * t.get("mezcla2", .55)))
    return cv2.add(base, cv2.multiply(col, e3, scale=1 / 255))


def lavado(img, t):
    """Versión desaturada, clara y lavada del mismo plano (cajas de seguimiento). t: {"sat": .25, "sube": 70, "gan": .75}"""
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    hsv[..., 1] = cv2.convertScaleAbs(hsv[..., 1], alpha=t.get("sat", .25))
    f = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)
    return cv2.convertScaleAbs(f, alpha=t.get("gan", .75), beta=t.get("sube", 70))


_tono_lut, _tono_luz = {}, {}


def tono(img, t):
    """Etalonaje de cine para una toma filmada, por placa y en uint8. Es lo que vuelve «del mismo editor» a clips de distinto
    origen: negros de verdad, color un paso más hondo y una luz con centro que cae hacia las orillas (así un fondo liso de
    estudio deja de verse plano). t: {"negro": .03, "blanco": .94, "gamma": 1.1, "sat": 1.15,
    "luz": {"x": .5, "y": .42, "r": .35, "hasta": 1.0, "caida": .8, "orilla": "#3a0a18"},
    "halo": {"k": .5, "umbral": 170, "color": "#3d8bff", "radio": .03}}
    negro, blanco: niveles de entrada (0 a 1). gamma > 1 oscurece los medios. luz: dentro de "r" (en lados cortos) la toma
    queda igual; de ahí a "hasta" se multiplica poco a poco por el color "orilla", con fuerza "caida". halo: lo que pasa de
    "umbral" sangra luz del color dado (neón, disco encendido); va dentro de la placa, así que no ablanda la orilla de la ventana."""
    h, w = img.shape[:2]
    k = (t.get("negro", 0.0), t.get("blanco", 1.0), t.get("gamma", 1.0))
    if k != (0.0, 1.0, 1.0):
        if k not in _tono_lut:
            x = np.clip((np.arange(256) / 255.0 - k[0]) / max(k[1] - k[0], 1e-3), 0, 1) ** k[2]
            _tono_lut[k] = np.round(x * 255).astype(np.uint8)
        img = cv2.LUT(img, _tono_lut[k])
    s = t.get("sat", 1.0)
    if s != 1.0:
        img = cv2.transform(img, np.float32([[.114, .587, .299]] * 3) * (1 - s) + np.eye(3, dtype=np.float32) * s)
    lz = t.get("luz")
    if lz:
        key = (w, h, str(sorted(lz.items())))
        if key not in _tono_luz:
            yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
            d = np.hypot(xx - lz.get("x", .5) * w, yy - lz.get("y", .45) * h) / min(w, h)
            r0, r1 = lz.get("r", .35), lz.get("hasta", 1.0)
            m = np.clip((d - r0) / max(r1 - r0, 1e-3), 0, 1)
            m = m * m * (3 - 2 * m) * lz.get("caida", .7)
            o = np.float32(PE.hex2bgr(lz.get("orilla", "#000000"))) / 255.0
            _tono_luz[key] = np.dstack([np.round(255 * (1 - m * (1 - v))).astype(np.uint8) for v in o])
        img = cv2.multiply(img, _tono_luz[key], scale=1 / 255)
    hl = t.get("halo")
    if hl:
        q = cv2.resize(img, (w // 8, h // 8), interpolation=cv2.INTER_AREA)
        g = cv2.subtract(cv2.cvtColor(q, cv2.COLOR_BGR2GRAY), hl.get("umbral", 170))
        g = cv2.GaussianBlur(g, (0, 0), max(hl.get("radio", .03) * min(w, h) / 8, 1))
        col = PE.hex2bgr(hl.get("color", "#ffffff"))
        e = hl.get("k", .5) * 255.0 / max(255 - hl.get("umbral", 170), 1) / 255.0
        q = cv2.merge([cv2.convertScaleAbs(g, alpha=e * c) for c in col])
        img = cv2.add(img, cv2.resize(q, (w, h), interpolation=cv2.INTER_LINEAR))
    return img


def respeta(con_look, sin_look, color):
    """Deja vivo un color del clip debajo del look: "rojo", "verde" o "azul" (una calavera encendida en una calle azulada).
    Donde ese canal manda sobre los otros dos vuelve el color original."""
    b, g, r = cv2.split(sin_look)
    manda, otro1, otro2 = {"rojo": (r, g, b), "verde": (g, r, b), "azul": (b, g, r)}[color]
    m = cv2.GaussianBlur(cv2.convertScaleAbs(cv2.subtract(manda, cv2.max(otro1, otro2)), alpha=4), (0, 0), 2)
    m = cv2.merge([m] * 3)
    return cv2.add(cv2.multiply(con_look, 255 - m, scale=1 / 255), cv2.multiply(sin_look, m, scale=1 / 255))


def tapa(R, f, spec, i, dur):
    """Borra una marca o un letrero chico que sale en la toma. Dentro de una mancha de orilla suave cierra los trazos finos
    (oscuros sobre claro, o al revés con "modo": "claro") con el material de alrededor, así que no se nota el parche.
    spec["tapa"]: [{"p": [[segundo, x, y], ...], "w": .07, "h": .05, "g": .012, "modo": "oscuro"}] — segundos del clip;
    posición, ancho y alto en fracción del ANCHO de la toma (y en fracción de su alto): la mancha sigue a la cosa filmada."""
    h, w = f.shape[:2]
    src = R.source(spec["src"])
    sh, sw = (src.img if src.is_img else src.last).shape[:2]
    cam = spec.get("cam", {})
    p = PE.EASE[cam.get("ease", "linear")](PE.clamp(i / max(dur - 1, 1)))
    q = PE.quad(sw, sh, w, h, PE.kf(cam.get("s", [1.0, 1.06]), p), PE.kf(cam.get("x", 0), p), PE.kf(cam.get("y", 0), p),
                PE.kf(cam.get("rz", 0), p), PE.kf(cam.get("rx", 0), p), PE.kf(cam.get("ry", 0), p), spec.get("fit", "cover"))
    esc = float(np.linalg.norm(q[1] - q[0]))                  # ancho de la toma ya en pantalla
    seg = spec.get("in", 0) + i / R.fps * spec.get("speed", 1.0)
    for m in spec["tapa"]:
        P = np.array(m["p"], np.float32)
        x, y = float(np.interp(seg, P[:, 0], P[:, 1])), float(np.interp(seg, P[:, 0], P[:, 2]))
        c = q[0] + (q[1] - q[0]) * (1 - x if spec.get("flip") else x) + (q[3] - q[0]) * y
        rw, rh, g = m.get("w", .07) * esc / 2, m.get("h", .05) * esc / 2, max(int(m.get("g", .012) * esc), 3)
        x0, y0 = int(max(c[0] - rw - g, 0)), int(max(c[1] - rh - g, 0))
        x1, y1 = int(min(c[0] + rw + g, w)), int(min(c[1] + rh + g, h))
        if x1 - x0 < 6 or y1 - y0 < 6:
            continue
        reg = f[y0:y1, x0:x1]
        ker = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (g * 2 + 1, g * 2 + 1))
        lim = cv2.GaussianBlur(cv2.morphologyEx(reg, cv2.MORPH_OPEN if m.get("modo") == "claro" else cv2.MORPH_CLOSE, ker), (0, 0), g * .7)
        mk = np.zeros(reg.shape[:2], np.uint8)
        cv2.ellipse(mk, (int(c[0]) - x0, int(c[1]) - y0), (max(int(rw), 2), max(int(rh), 2)), m.get("rz", 0), 0, 360, 255, -1)
        mk = cv2.merge([cv2.GaussianBlur(mk, (0, 0), g * .6)] * 3)
        f[y0:y1, x0:x1] = cv2.add(cv2.multiply(reg, 255 - mk, scale=1 / 255), cv2.multiply(lim, mk, scale=1 / 255))
    return f


_grain = {}


def grano(f, amt, seed):
    """Grano fino uint8 (4 campos pregenerados por tamaño)."""
    if amt <= 0:
        return f
    h, w = f.shape[:2]
    if (h, w) not in _grain:
        rng = np.random.default_rng(11)
        _grain[(h, w)] = [cv2.merge([rng.normal(128, 42, (h, w)).clip(0, 255).astype(np.uint8)] * 3) for _ in range(4)]
    return cv2.addWeighted(f, 1, _grain[(h, w)][seed % 4], amt, -128 * amt)


def resplandor(f, gan):
    """Ganancia + halo: el plano oscuro que «se enciende» antes del revelado."""
    if gan == 1:
        return f
    h, w = f.shape[:2]
    g = cv2.GaussianBlur(cv2.resize(f, (w // 4, h // 4), interpolation=cv2.INTER_AREA), (0, 0), 7)
    g = cv2.resize(g, (w, h), interpolation=cv2.INTER_LINEAR)
    return cv2.addWeighted(cv2.convertScaleAbs(f, alpha=gan), 1, g, max(gan - 1, 0) * 0.9, 0)


def glitch(f, seed, amt=1.0):
    """Falla digital: barras horizontales corridas + bloques de ruido verde/rojo (datamosh)."""
    f = f.copy()
    h, w = f.shape[:2]
    rng = np.random.default_rng(seed)
    for _ in range(int(12 * amt)):
        y = int(rng.integers(0, h - 8)); hh = int(rng.integers(max(h // 100, 4), max(h // 14, 8)))
        f[y:y + hh] = np.roll(f[y:y + hh], int(rng.integers(-w // 4, w // 4)), 1)
    for j in range(int(10 * amt)):
        bw_ = int(rng.integers(w // 8, w // 2)); bh_ = int(rng.integers(max(h // 60, 6), max(h // 6, 12)))
        x = int(rng.integers(-w // 8, w - bw_ // 2)); y = int(rng.integers(0, h - bh_))
        x0, x1 = max(x, 0), min(x + bw_, w)
        nz = rng.integers(0, 255, (bh_ // 3 + 1, (x1 - x0) // 3 + 1)).astype(np.uint8)
        nz = cv2.resize(nz, (x1 - x0, bh_), interpolation=cv2.INTER_NEAREST)
        col = [(20, 230, 40), (30, 40, 235), (10, 200, 190), (0, 0, 0)][int(rng.integers(0, 4)) if j else 0]
        blk = cv2.merge([cv2.convertScaleAbs(nz, alpha=c / 255) for c in col])
        m = cv2.merge([((nz > 70) * 255).astype(np.uint8)] * 3)
        reg = f[y:y + bh_, x0:x1]
        f[y:y + bh_, x0:x1] = cv2.add(cv2.multiply(reg, 255 - m, scale=1 / 255), cv2.multiply(blk, m, scale=1 / 255))
    return f


def hud(f, g, i, seed=0):
    """Panel HUD translúcido: filas de cifras que cambian cada 3 cuadros, barra clara que salta y bloque turquesa
    que destella. g: {"box": [x0,y0,x1,y1], "color": "#ff3b4a", "alpha": .42, "turquesa": [9, 20, 36]}"""
    h, w = f.shape[:2]
    x0, y0, x1, y1 = g.get("box", [0.0, 0.03, 0.37, 0.97])
    X0, Y0, X1, Y1 = int(x0 * w), int(y0 * h), int(x1 * w), int(y1 * h)
    col = PE.hex2bgr(g.get("color", "#ff3b4a"))
    ov = f.copy()
    cv2.rectangle(ov, (X0, Y0), (X1, Y1), col, -1)
    hdr = int((Y1 - Y0) * .12)
    cv2.rectangle(ov, (X0, Y0), (X1, Y0 + hdr), tuple(min(c + 60, 255) for c in col), -1)
    rng = np.random.default_rng(seed * 131 + i // 3)
    fs = h / 1500.0
    rows, cols = 9, 5
    for r in range(rows):
        for c in range(cols):
            if rng.random() < .25:
                continue
            tx = f"{int(rng.integers(0, 255)):02X}"
            px = X0 + int((c + .35) * (X1 - X0) / cols); py = Y0 + hdr + int((r + .9) * (Y1 - Y0 - hdr) / rows)
            cv2.putText(ov, tx, (px, py), cv2.FONT_HERSHEY_SIMPLEX, fs, (235, 225, 255), max(int(h / 500), 1), cv2.LINE_AA)
    by = Y0 + hdr + int(rng.integers(0, rows - 1)) * (Y1 - Y0 - hdr) // rows
    cv2.rectangle(ov, (X0, by), (X0 + int((X1 - X0) * .8), by + int((Y1 - Y0) * .07)), (150, 225, 255), -1)
    a = g.get("alpha", .42)
    cv2.addWeighted(ov, a, f, 1 - a, 0, f)
    for tq in g.get("turquesa", []):
        if tq <= i < tq + 2:
            big = (i == tq)
            c2 = PE.hex2bgr("#27d6a8")
            ov2 = f.copy()
            if big:
                cv2.rectangle(ov2, (X0 + int(.04 * w), Y0 + int(.1 * h)), (X1, Y0 + int(.56 * h)), c2, -1)
            cv2.rectangle(ov2, (X0 + int(.04 * w), Y0 + int(.62 * h)), (X1, Y0 + int((.72 if big else .66) * h)), c2, -1)
            cv2.addWeighted(ov2, .8, f, .2, 0, f)
    return f


# ----------------------------------------------------------------------------- placas generadas por código
_gen_cache = {}


def _nubes(w, h, seed, esc=1.0):
    k = ("nubes", w, h, seed)
    if k not in _gen_cache:
        rng = np.random.default_rng(seed)
        acc = np.zeros((h, w), np.float32)
        for o, amp in ((6, 1.0), (12, .6), (24, .35), (48, .2), (96, .1)):
            n = rng.random((max(int(o * h / w * 1.6), 2), o)).astype(np.float32)
            acc += cv2.resize(n, (w, h), interpolation=cv2.INTER_CUBIC) * amp
        acc = (acc - acc.min()) / (acc.max() - acc.min())
        _gen_cache[k] = acc
    return _gen_cache[k]


def _figura(w, h, cx, base_y, alto):
    """Silueta propia: torre-antena estilizada (triángulo + mástil + plato). Devuelve máscara uint8."""
    m = np.zeros((h, w), np.uint8)
    a = alto * h
    X = lambda u: int(cx * w + u * a)
    Y = lambda v: int(base_y * h - v * a)
    cv2.fillPoly(m, [np.array([[X(-.17), Y(0)], [X(-.05), Y(.55)], [X(.05), Y(.55)], [X(.17), Y(0)]], np.int32)], 255, cv2.LINE_AA)
    cv2.fillPoly(m, [np.array([[X(-.028), Y(.5)], [X(-.012), Y(1.0)], [X(.012), Y(1.0)], [X(.028), Y(.5)]], np.int32)], 255, cv2.LINE_AA)
    cv2.ellipse(m, (X(.0), Y(.66)), (int(.13 * a), int(.045 * a)), -28, 0, 360, 255, -1, cv2.LINE_AA)
    cv2.fillPoly(m, [np.array([[X(-.09), Y(.3)], [X(-.2), Y(.42)], [X(-.07), Y(.4)]], np.int32)], 255, cv2.LINE_AA)
    return m


def gen_luna(w, h, i, p):
    """Luna enorme que se sale por arriba, halo azul, horizonte y una figura pequeña a contraluz."""
    k = ("luna", w, h)
    if k not in _gen_cache:
        f = np.zeros((h, w, 3), np.uint8)
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        cx, cy, r = w * .5, h * .13, h * .56
        d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
        halo = np.clip(1 - (d - r) / (h * .5), 0, 1) ** 2.2
        f[..., 0] = (38 + 190 * halo).clip(0, 255); f[..., 1] = (16 + 110 * halo).clip(0, 255); f[..., 2] = (6 + 40 * halo).clip(0, 255)
        tex = _nubes(w, h, 5)
        disc = np.clip((r - d) / 2.0, 0, 1)
        lum = (.86 + .14 * tex)
        moon = np.dstack([255 * np.ones_like(lum), 244 * lum + 8, 215 * lum ** 1.6 + 10]).clip(0, 255)
        f = (f * (1 - disc[..., None]) + moon * disc[..., None]).astype(np.uint8)
        cv2.ellipse(f, (w // 2, int(h * 1.03)), (int(w * .38), int(h * .07)), 0, 0, 360, (4, 2, 0), -1, cv2.LINE_AA)
        _gen_cache[k] = f
    f = _gen_cache[k].copy()
    m = _figura(w, h, .5 + .004 * math.sin(i * .5), .965, p.get("alto", .30))
    grad = np.zeros((h, w, 3), np.uint8)
    ys = np.linspace(0, 1, h, dtype=np.float32)[:, None]
    grad[..., 0] = (60 + 180 * ys).clip(0, 255); grad[..., 1] = (230 - 150 * ys).clip(0, 255); grad[..., 2] = (190 * (1 - ys) ** 2 + 30).clip(0, 255)
    m3 = cv2.merge([m, m, m])
    return cv2.add(cv2.multiply(f, 255 - m3, scale=1 / 255), cv2.multiply(grad, m3, scale=1 / 255))


def gen_noche(w, h, i, p):
    """Cielo nocturno de nubes pizarra con una estrella y la misma figura en ROJO plano (silueta roja)."""
    k = ("noche", w, h)
    if k not in _gen_cache:
        t = _nubes(w, h, 9)
        g = (np.clip((t - .35) * 1.6, 0, 1) * 255).astype(np.uint8)
        _gen_cache[k] = cv2.LUT(cv2.merge([g, g, g]), _lut([[0, "#0b0f18"], [.5, "#1c2733"], [1, "#33414e"]], 6))
    f = _gen_cache[k].copy()
    sx, sy = int(w * .47), int(h * .1)
    for L, th in ((int(h * .035), 1), (int(h * .014), 2)):
        cv2.line(f, (sx - L, sy), (sx + L, sy), (235, 225, 150), th, cv2.LINE_AA)
        cv2.line(f, (sx, sy - L), (sx, sy + L), (235, 225, 150), th, cv2.LINE_AA)
    m = _figura(w, h, .5, 1.0, p.get("alto", .62))
    f[m > 127] = PE.hex2bgr(p.get("rojo", "#f2103c"))
    return f


def gen_color(w, h, i, p):
    return np.full((h, w, 3), PE.hex2bgr(p.get("color", "#111111")), np.uint8)


GEN = {"luna": gen_luna, "noche": gen_noche, "color": gen_color}


# ----------------------------------------------------------------------------- placa (fuente + look)
def _zoom(f, z):
    """Golpe de zoom/desplazamiento sobre una placa ya dibujada. z: {"s": 1.2, "x": 0, "y": 0} (x, y en fracción)."""
    if not z:
        return f
    h, w = f.shape[:2]
    s = z.get("s", 1.0)
    M = np.float32([[s, 0, w / 2 * (1 - s) + z.get("x", 0) * w], [0, s, h / 2 * (1 - s) + z.get("y", 0) * h]])
    return cv2.warpAffine(f, M, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)


def placa(R, spec, i, dur, w, h, seed=0):
    box = spec.get("caja")
    pw, ph = w, h
    if box:                                   # ventana 4:3 (u otra) sobre fondo liso dentro de la franja
        ph = int(h * box.get("h", 1.0)); pw = int(ph * box.get("ar", 4 / 3))
    if spec.get("gen"):
        f = GEN[spec["gen"]](pw, ph, i, spec)
    else:
        sp = dict(spec); sp.setdefault("cam", {"s": [1.0, 1.04]})
        f = R.plate(sp, i, dur, W=pw, H=ph)
        if spec.get("tapa"):
            f = tapa(R, f, sp, i, dur)
    if spec.get("tono"):
        f = tono(f, spec["tono"])
    if spec.get("negativo"):
        f = cv2.bitwise_not(f)
    if spec.get("toon"):
        f = toon(f, spec["toon"])
    elif spec.get("neon"):
        f = neon(f, spec["neon"])
    elif spec.get("look"):
        f = respeta(PE.grade(f, spec["look"]), f, spec["respeta"]) if spec.get("respeta") else PE.grade(f, spec["look"])
    if spec.get("lavado"):
        f = lavado(f, spec["lavado"])
    if spec.get("gan"):
        f = resplandor(f, spec["gan"])
    if spec.get("hud"):
        f = hud(f, spec["hud"], i, seed)
    f = grano(f, spec.get("grano", 0), i + seed)
    if box:
        bg = np.full((h, w, 3), PE.hex2bgr(box.get("fondo", "#222222")), np.uint8)
        bg = grano(bg, box.get("grano", .03), i)
        x0 = int((w - pw) * box.get("x", .5)); y0 = (h - ph) // 2
        bg[y0:y0 + ph, x0:x0 + pw] = f
        f = bg
    return f


# ----------------------------------------------------------------------------- composición de un paso
def _quad_rect(rc, w, h):
    """Esquinas destino (px) de un rectángulo: lista [x0,y0,x1,y1] o dict con r | c,w,h,rz."""
    if isinstance(rc, dict) and "c" in rc:
        cx, cy = rc["c"][0] * w, rc["c"][1] * h
        hw, hh = rc["w"] * w / 2, rc["h"] * h / 2
        a = math.radians(rc.get("rz", 0))
        ca, sa = math.cos(a), math.sin(a)
        pts = [(-hw, -hh), (hw, -hh), (hw, hh), (-hw, hh)]
        return np.float32([[cx + x * ca - y * sa, cy + x * sa + y * ca] for x, y in pts])
    r = rc["r"] if isinstance(rc, dict) else rc
    return np.float32([[r[0] * w, r[1] * h], [r[2] * w, r[1] * h], [r[2] * w, r[3] * h], [r[0] * w, r[3] * h]])


def componer(A, B, paso, li, inset=None, instante=None):
    """A y B del mismo tamaño. Devuelve A con las ventanas de B del paso. B se muestra encogido a `inset`
    (registrado: cada ventana enseña el trozo de B que quedará ahí al final) salvo en rectángulos con "de".
    `instante(t)` devuelve B congelada en el segundo t (rectángulos con "t")."""
    if not (paso.get("b") or paso.get("rects")):
        return A
    h, w = A.shape[:2]
    ins = paso.get("inset") or inset or INSET_STD
    sx, sy = ins[2] - ins[0], ins[3] - ins[1]
    M = np.float32([[sx, 0, ins[0] * w], [0, sy, ins[1] * h]])
    Bin = cv2.warpAffine(B, M, (w, h), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REFLECT_101)
    out = A.copy()
    dx = dy = 0
    if li == 0 and paso.get("dx"):
        dx, dy = int(paso["dx"][0] * w), int(paso["dx"][1] * h)
    if paso.get("b"):
        X0, Y0, X1, Y1 = int(round(ins[0] * w)), int(round(ins[1] * h)), int(round(ins[2] * w)), int(round(ins[3] * h))
        out[Y0:Y1, X0:X1] = Bin[Y0:Y1, X0:X1]
    for rc in paso.get("rects", []):
        simple = not isinstance(rc, dict) or ("r" in rc and "de" not in rc and not rc.get("rz"))
        Bt, Bti = B, Bin
        if isinstance(rc, dict) and rc.get("t") is not None and instante:
            Bt = instante(rc["t"])
            Bti = cv2.warpAffine(Bt, M, (w, h), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REFLECT_101) if simple or not rc.get("de") else None
        if simple:
            r = rc["r"] if isinstance(rc, dict) else rc
            X0, Y0 = max(int(round(r[0] * w)) + dx, 0), max(int(round(r[1] * h)) + dy, 0)
            X1, Y1 = min(int(round(r[2] * w)) + dx, w), min(int(round(r[3] * h)) + dy, h)
            if X1 > X0 and Y1 > Y0:
                out[Y0:Y1, X0:X1] = Bti[Y0:Y1, X0:X1]
            continue
        dst = _quad_rect(rc, w, h) + np.float32([dx, dy])
        if rc.get("de"):
            u0, v0, u1, v1 = rc["de"]
            src = np.float32([[u0 * w, v0 * h], [u1 * w, v0 * h], [u1 * w, v1 * h], [u0 * w, v1 * h]])
            P = cv2.getPerspectiveTransform(src, dst)
            img = cv2.warpPerspective(Bt, P, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
        else:
            img = Bti
        m = np.zeros((h, w), np.uint8)
        cv2.fillConvexPoly(m, np.round(dst).astype(np.int32), 255, cv2.LINE_8 if not rc.get("rz") else cv2.LINE_AA)
        m3 = cv2.merge([m, m, m])
        out = cv2.add(cv2.multiply(out, 255 - m3, scale=1 / 255), cv2.multiply(img, m3, scale=1 / 255))
    return out


# ----------------------------------------------------------------------------- pasos automáticos
def pasos_auto(n, patron="acumula", inicio=0, paso=3, estrobo=4, semilla=1, sostener=True):
    """Genera la lista de pasos con las reglas medidas. n = cuadros totales del revelado (incluye el estrobo).
    acumula: una ventana que suma bloques vecinos cada `paso` cuadros hasta cubrir (97–144 del original)
    salta:   una sola ventana que brinca de sitio y de formato, con apagones de 1–2 cuadros (0–49)
    tiras:   tiras horizontales que suben y bajan, luego recuadro girado (345–391)
    cajas:   cajitas que se multiplican y terminan en una tira sólida (293–344)"""
    rnd = np.random.default_rng(semilla)
    P = []
    fin = inicio + n - (estrobo if estrobo else 0)
    cuerpo = max(fin - inicio, paso)
    if patron == "acumula":
        cols = [0.0, .33, .68, 1.0]; rows = [0.0, .5, 1.0]
        cells = [(c, r) for r in range(2) for c in range(3)]
        cur = [cells[int(rnd.integers(0, 6))]]
        k = max(int(math.ceil(cuerpo / paso)), 2)
        f = inicio
        for j in range(k - 1):
            rects = [[cols[c], rows[r], cols[c + 1], rows[r + 1]] for c, r in cur]
            P.append({"f": f, "rects": rects})
            f += paso if j else paso * 2
            need = max(int(round(6 * (j + 2) / k)) - len(cur), 1)
            for _ in range(need):
                cand = [x for x in cells if x not in cur and any(abs(x[0] - y[0]) + abs(x[1] - y[1]) == 1 for y in cur)]
                if cand:
                    cur.append(cand[int(rnd.integers(0, len(cand)))])
        P.append({"f": min(f, fin - 1), "b": True})
    elif patron == "salta":
        formas = [[.52, .115, .746, .895], [.256, .115, .504, .895], [.252, .105, .761, .618], [.243, .487, .752, .979],
                  [.027, .347, .969, .637], [.030, .623, .972, .947]]
        f = inicio; j = 0
        while f < fin - paso:
            P.append({"f": f, "rects": [formas[j % len(formas)]], "za": {"s": 1.0 + .12 * (j % 3)}})
            f += int(rnd.integers(max(paso, 3), paso + 4)); j += 1
            if j >= 4 and f < fin - paso:
                P.append({"f": f}); f += int(rnd.integers(1, 3))
        P.append({"f": min(f, fin - 1), "b": True})
    elif patron == "tiras":
        ys = [(.35, .63), (.60, .87), (.25, .53), (.44, .72)]
        xs = [(.355, .925), (.34, .91), (.125, .70), (.15, .72)]
        f = inicio; j = 0
        while f < fin - 2 * paso:
            P.append({"f": f, "rects": [{"r": [xs[j % 4][0], ys[j % 4][0], xs[j % 4][1], ys[j % 4][1]],
                                          "de": [.1, .22 + .08 * (j % 3), .9, .22 + .08 * (j % 3) + .39]}], "dx": [.04, 0] if j % 2 else None})
            f += paso; j += 1
        P.append({"f": f, "rects": [{"c": [.805, .82], "w": .55, "h": .86, "rz": 33.5, "de": [.08, .0, .92, 1.0]}]})
        P.append({"f": min(f + paso, fin - 1), "rects": [{"c": [.605, .60], "w": .55, "h": .86, "rz": 33.5, "de": [.08, .0, .92, 1.0]}]})
    elif patron == "cajas":
        top = [[0, .355, .133, .461], [.144, .336, .278, .43], [.357, .354, .487, .449], [.581, .336, .709, .431], [.837, .336, .961, .421],
               [.276, .474, .333, .531], [.513, .434, .57, .495], [.785, .428, .837, .474], [.933, .419, 1, .507]]
        bot = [[0, .46, .274, .645], [.243, .474, .415, .664], [.496, .5, .67, .666], [.756, .513, .933, .696]]
        f = inicio
        P += [{"f": f, "rects": top}, {"f": f + 1}, {"f": f + 2, "rects": top}, {"f": f + 3}, {"f": f + 4, "rects": top}]
        f += 4 + paso
        for j in range(len(bot)):
            if f >= fin - paso:
                break
            P.append({"f": f, "rects": top + bot[:j + 1]}); f += paso
        P.append({"f": min(f, fin - 1), "rects": [[.014, .336, .985, .724]]})
    if estrobo:
        last = P[-1]
        for j in range(estrobo):
            P.append({"f": fin + j, **({} if j % 2 == 0 else {k_: v for k_, v in last.items() if k_ != "f"})})
    if sostener and estrobo:
        P.append({"f": inicio + n, **{k_: v for k_, v in P[-estrobo - 1].items() if k_ != "f"}})
    return [{k_: v for k_, v in p.items() if v is not None} for p in P]


def _paso_activo(pasos, i):
    cur, f0 = {}, 0
    for p in pasos:
        if p["f"] <= i:
            cur, f0 = p, p["f"]
        else:
            break
    return cur, i - f0


def _caja_franja(W, H, fr):
    """(bw, bh, bx, by) de la franja dentro de un cuadro W×H. Ocupa el ancho ("w") y toma el alto de su proporción;
    si así no cabe de alto (franja 9:16 o 4:3 en un cuadro 16:9, franja 16:9 en 16:9), se ajusta al alto y queda
    centrada con bandas a los lados. Una franja que casi llena el cuadro (±1 %) lo llena."""
    bw = int(W * fr.get("w", 1.0))
    bh = int(round(bw / fr.get("ar", FRANJA_AR) / 2)) * 2
    if bh > H:
        bh = H - H % 2
        bw = min(W, int(round(bh * fr.get("ar", FRANJA_AR) / 2)) * 2)
        if bw >= W * 0.99:
            bw = W
        return bw, bh, (W - bw) // 2, (H - bh) // 2
    return bw, bh, (W - bw) // 2, min(max(int(H * fr.get("cy", .5) - bh / 2), 0), H - bh)


def _franja(R, s):
    fr = s.get("franja")
    if not fr:
        return R.W, R.H, 0, 0
    return _caja_franja(R.W, R.H, fr)


_inst = {}


def _instante(R, spec, t, w, h, seed):
    """B congelada en el segundo t de su clip (con su cámara inicial y su etalonaje). Se dibuja una vez y se guarda."""
    key = (spec.get("src"), t, w, h, seed)
    if key not in _inst:
        if len(_inst) > 24:
            _inst.clear()
        cam = {c: (v[0] if isinstance(v, list) else v) for c, v in spec.get("cam", {"s": 1.0}).items()}
        _inst[key] = placa(R, {**spec, "in": t, "speed": 0, "cam": cam}, 0, 2, w, h, seed)
    return _inst[key]


# ----------------------------------------------------------------------------- escena
def rr_revelado(R, s, i, k):
    bw, bh, bx, by = _franja(R, s)
    dur = s["dur"]
    pasos = s.get("pasos", [])
    if isinstance(pasos, dict):
        key = "_rr_pasos"
        if key not in s:
            a = pasos
            s[key] = pasos_auto(a.get("cuadros", dur - a.get("inicio", 8)), a.get("auto", "acumula"), a.get("inicio", 8),
                                a.get("paso", 3), a.get("estrobo", 4), a.get("semilla", k + 1))
        pasos = s[key]
    paso, li = _paso_activo(pasos, i)
    aspec = s["a"]
    if paso.get("alt"):
        aspec = s.get("alts", {})[paso["alt"]]
    A = placa(R, aspec, i, dur, bw, bh, k)
    A = _zoom(A, paso.get("za"))
    if paso.get("gan"):
        A = resplandor(A, paso["gan"])
    f = A
    if paso.get("b") or paso.get("rects"):
        bspec = s["b"]
        B = placa(R, bspec, i - s.get("b_desde", 0), dur, bw, bh, k + 7)
        B = _zoom(B, paso.get("zb"))
        f = componer(A, B, paso, li, bspec.get("inset"), lambda t: _instante(R, bspec, t, bw, bh, k + 7))
    if paso.get("glitch"):
        f = glitch(f, k * 1000 + i, paso["glitch"] if isinstance(paso["glitch"], (int, float)) and paso["glitch"] is not True else 1.0)
    if (bw, bh) == (R.W, R.H):
        return f
    out = np.full((R.H, R.W, 3), PE.hex2bgr((s.get("franja") or {}).get("fondo", "#000000")), np.uint8)
    out[by:by + bh, bx:bx + bw] = f
    return out


# ----------------------------------------------------------------------------- transición del motor
_tr_cache = {}


def rr_rectangulos(A, B, i, n, p, seed):
    """`"tin": {"type": "rr_rectangulos", "frames": 18, "patron": "acumula", "paso": 3, "estrobo": 4,
               "inset": [..], "grano": .08, "franja": {"ar": 1.776}}`
    A = plano saliente (sigue corriendo), B = plano entrante. Al terminar `frames` B queda completo."""
    key = (seed, n, p.get("patron", "acumula"), p.get("paso", 3), p.get("estrobo", 4), p.get("semilla", seed))
    if key not in _tr_cache:
        _tr_cache[key] = pasos_auto(n, key[2], 0, key[3], key[4], key[5], sostener=False)
    paso, li = _paso_activo(_tr_cache[key], i)
    h, w = A.shape[:2]
    fr = p.get("franja")
    if fr:                                   # ambos planos ya traen la franja: se compone solo dentro de ella
        bw, bh, bx, by = _caja_franja(w, h, fr)
        out = A.copy()
        Bb = grano(B[by:by + bh, bx:bx + bw], p.get("grano", .08), i)
        out[by:by + bh, bx:bx + bw] = componer(np.ascontiguousarray(A[by:by + bh, bx:bx + bw]), Bb, paso, li, p.get("inset"))
        return out
    return componer(A, grano(B, p.get("grano", .08), i), paso, li, p.get("inset"))


def rr_hud_gfx(frame, g, lf, W, H, seed, R):
    hud(frame, g, lf, seed)


def rr_glitch_post(frame, p, i, s, R):
    return glitch(frame, 977 * i + 13, p.get("amt", 1.0))


SHOTS = {"rr_revelado": rr_revelado}
GFX = {"rr_hud": rr_hud_gfx}
TRANS = {"rr_rectangulos": rr_rectangulos}
POST = {"rr_glitch": rr_glitch_post}
