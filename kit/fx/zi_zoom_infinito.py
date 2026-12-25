"""zi_zoom_infinito — «zoom infinito» (cada plano se encoge hasta ser una foto chica dentro del siguiente), mosaico de
clips que se aleja y gira, cabeza parlante con texto grande, ícono que sube, grabación de pantalla de un chat dibujada
por código y palabra gigante entre comillas. Medido en el reel Dg3i1LDR2KE (1440×1080, 29.97 fps).

Escenas (SHOTS):  zi_zoom_infinito · zi_mosaico · zi_cabeza · zi_pantalla
Transiciones (TRANS): zi_latigo · zi_bloques · zi_destello
Gráfico (GFX): zi_bloque (un bloque de texto de esta skill sobre cualquier plano)

Todo el texto usa el mismo «bloque» (ver _bloque): líneas de palabras con su cuadro de entrada, tamaño por `size`
(fracción del alto) o por `ancho` (fracción del ancho: útil para que el mismo EDL sirva en 4:3 y 9:16)."""
import os, math, json
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
PE = globals().get("PE")   # lo inyecta el cargador

# ----------------------------------------------------------------------------- curvas medidas
# Zoom infinito: escala del plano que se encoge, por paso de 12 fps, normalizada en logaritmo (0 = pantalla completa,
# 1 = tamaño final de la foto interior). Medida en 4 transiciones del reel (idénticas): 1, .688, .465, .332, .251,
# .202, .174, .161, .159, .161, .160 para una foto final de 0.160 del ancho.
ZI_U = [0.0, 0.204, 0.418, 0.602, 0.754, 0.873, 0.954, 0.996, 1.003, 0.996, 1.0]
# Posición: fracción del camino del centro (pantalla → sitio de la foto interior). Arranca un paso tarde.
ZI_P = [0.0, 0.0125, 0.43, 0.68, 0.83, 0.92, 0.975, 1.0, 1.0, 1.0, 1.0]
# Mosaico (cuadros locales, 15 fps): escala de la celda central. Retroceso 1 → 0.36 (3×3), pausa con deriva, segundo
# retroceso → 0.22 (5×5), deriva a 0.20 y regreso a 1.0 en 14 cuadros.
ZI_MOSAICO_S = [[0, 1.0], [1, .794], [3, .502], [5, .413], [7, .377], [9, .363], [11, .361], [31, .357], [33, .354],
                [35, .346], [37, .327], [39, .272], [41, .238], [43, .227], [45, .223], [47, .220], [61, .218],
                [71, .212], [77, .204], [87, .200], [99, .199], [101, .205], [103, .224], [105, .267], [107, .357],
                [109, .614], [111, .869], [113, .959], [115, 1.0]]
ZI_MOSAICO_ROT = [[0, 0.0], [9, 0.0], [31, -1.4], [41, -1.8], [49, -2.1], [61, -2.1], [77, -1.4], [91, -0.5],
                  [97, 0.0], [115, 0.0]]

ZI_FASE = 0.3   # fase del patrón 2-3 medido (los pasos caen en +0, +2, +5, +7, +10, +12, +15, +17 cuadros)

_cache = {}
def _c(key, fn):
    if key not in _cache:
        if len(_cache) > 900:
            _cache.clear()
        _cache[key] = fn()
    return _cache[key]

def _ease_out(p, k=3.0):
    p = min(max(p, 0.0), 1.0)
    return 1 - (1 - p) ** k

def _ease_io(p):
    p = min(max(p, 0.0), 1.0)
    return p * p * (3 - 2 * p)

def _tabla(tab, x):
    """Interpola una tabla por índice fraccionario."""
    x = min(max(x, 0.0), len(tab) - 1.0)
    a = int(math.floor(x)); b = min(a + 1, len(tab) - 1)
    return tab[a] + (tab[b] - tab[a]) * (x - a)

def _claves(keys, f, log=False):
    """Interpola [[cuadro, valor], ...] (lineal, o en logaritmo si log=True)."""
    if f <= keys[0][0]:
        return keys[0][1]
    for (f0, v0), (f1, v1) in zip(keys, keys[1:]):
        if f <= f1:
            p = (f - f0) / max(f1 - f0, 1e-6)
            return math.exp(math.log(v0) + (math.log(v1) - math.log(v0)) * p) if log else v0 + (v1 - v0) * p
    return keys[-1][1]

def _paso(i, f0, fps, pfps):
    """Cuadro «a pasos»: desde f0 la imagen solo cambia pfps veces por segundo (12 = patrón 2-3 en 29.97)."""
    if not pfps or i < f0:
        return float(i)
    k = math.floor((i - f0) * pfps / fps + ZI_FASE)
    return f0 + k * fps / pfps

def _cubre(img, w, h, zoom=1.0, cx=0.5, cy=0.5):
    """Recorta y escala para cubrir w×h; zoom ≥ 1 cierra el encuadre alrededor de (cx, cy)."""
    ih, iw = img.shape[:2]
    k = max(w / iw, h / ih) * max(zoom, 1.0)
    cw, ch = w / k, h / k
    x0 = min(max(cx * iw - cw / 2, 0), iw - cw); y0 = min(max(cy * ih - ch / 2, 0), ih - ch)
    M = np.float32([[k, 0, -x0 * k], [0, k, -y0 * k]])
    return cv2.warpAffine(img, M, (int(w), int(h)), flags=cv2.INTER_AREA if k < 0.7 else cv2.INTER_LINEAR,
                          borderMode=cv2.BORDER_REPLICATE)

def _pega_rect(canvas, img, x0, y0, w, h):
    """Pega img en el rectángulo (x0, y0, w, h) del lienzo, con recorte. Grande: afín; chico: reducción por área."""
    H, W = canvas.shape[:2]
    if w < 2 or h < 2:
        return
    ih, iw = img.shape[:2]
    if w >= 0.8 * iw:
        M = np.float32([[w / iw, 0, x0], [0, h / ih, y0]])
        cv2.warpAffine(img, M, (W, H), dst=canvas, flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_TRANSPARENT)
        return
    wi, hi = int(round(w)), int(round(h))
    sm = cv2.resize(img, (wi, hi), interpolation=cv2.INTER_AREA)
    xi, yi = int(round(x0)), int(round(y0))
    a0, b0 = max(0, xi), max(0, yi); a1, b1 = min(W, xi + wi), min(H, yi + hi)
    if a1 > a0 and b1 > b0:
        canvas[b0:b1, a0:a1] = sm[b0 - yi:b1 - yi, a0 - xi:a1 - xi]

# ----------------------------------------------------------------------------- texto
def _ruta_fuente(nombre):
    if os.path.isabs(nombre) and os.path.exists(nombre):
        return nombre
    for d in (PE.FONTS, os.path.join(PE.FONTS, "zi")):
        p = os.path.join(d, nombre)
        if os.path.exists(p):
            return p
    return nombre

def _peso(fuente):
    """Nombre que entiende PE.font: 'Inter-Medium', peso de Montserrat ('ExtraBold') o ruta a .ttf."""
    f = str(fuente)
    return _ruta_fuente(f) if f.lower().endswith((".ttf", ".otf")) else f

def _ancho_txt(txt, px, fuente, tr):
    f = PE.font(_peso(fuente), px)
    return sum(f.getlength(ch) for ch in txt) + tr * px * max(len(txt) - 1, 0)

def _norm_lineas(b):
    out = []
    for ln in b.get("lineas", []):
        if ln and isinstance(ln[0], str):       # una sola palabra escrita como ["hola", 12]
            ln = [ln]
        fila = []
        for w in ln:
            o = w[2] if len(w) > 2 else {}
            fila.append((str(w[0]), w[1] if len(w) > 1 else 0, o))
        out.append(fila)
    return out

def _grad(stops, n):
    xs = np.linspace(0, 1, n)
    pos = [s[0] for s in stops]
    cols = np.array([PE.hex2bgr(s[1]) for s in stops], np.float32)
    return np.stack([np.interp(xs, pos, cols[:, c]) for c in range(3)], 1)

def _bloque_px(b, W, H, esc=1.0):
    """Tamaño de letra en px: `size` (fracción del alto) o `ancho` (la línea más larga mide esa fracción del ancho)."""
    if "ancho" in b:
        key = ("anchoref", b["_k"])
        ref = _c(key, lambda: max(sum(_ancho_txt(w[0], 200, w[2].get("fuente", b.get("fuente", "Inter-Medium")),
                                                 b.get("tracking", -0.05)) for w in ln)
                                  + 200 * b.get("espacio", 0.17) * (len(ln) - 1) for ln in _norm_lineas(b)))
        return max(4, int(round(200 * b["ancho"] * W * esc / ref)))
    return max(4, int(round(b.get("size", 0.11) * H * esc)))

def _bloque(b, px, vis):
    """BGRA del bloque con las palabras visibles `vis` (tupla de tuplas de bool). Todas ocupan su sitio final."""
    fu, tr = b.get("fuente", "Inter-Medium"), b.get("tracking", -0.05)
    col, esp, inter = b.get("color", "#ffffff"), b.get("espacio", 0.17) * px, b.get("interlinea", 0.80) * px
    lineas = _norm_lineas(b)
    anchos, pos = [], []
    for ln in lineas:
        x, fila = 0.0, []
        for (t, f, o) in ln:
            fila.append(x)
            x += _ancho_txt(t, px, o.get("fuente", fu), o.get("tracking", tr)) + esp
        anchos.append(x - esp); pos.append(fila)
    bw = max(anchos) if anchos else 1
    pad = int(px * 0.45) + 6
    asc = int(px * 1.25)
    cw, ch = int(bw) + 2 * pad, int(inter * (len(lineas) - 1) + asc) + 2 * pad
    out = np.zeros((ch, cw, 4), np.float32)
    al = b.get("ancla", "c")
    for li, ln in enumerate(lineas):
        off = 0 if al == "l" else (bw - anchos[li]) if al == "r" else (bw - anchos[li]) / 2
        for wi, (t, f, o) in enumerate(ln):
            if not vis[li][wi]:
                continue
            im = PE.text_rgba(t, px, weight=_peso(o.get("fuente", fu)), color=o.get("color", col),
                              tracking=o.get("tracking", tr)).astype(np.float32)
            x0 = int(round(pad + off + pos[li][wi])) - 4
            y0 = int(round(pad + li * inter + o.get("dy", 0) * px)) - 4
            h, w = im.shape[:2]
            a0, b0 = max(0, x0), max(0, y0); a1, b1 = min(cw, x0 + w), min(ch, y0 + h)
            if a1 <= a0 or b1 <= b0:
                continue
            src = im[b0 - y0:b1 - y0, a0 - x0:a1 - x0]
            a = src[..., 3:4] / 255
            roi = out[b0:b1, a0:a1]
            roi[..., :3] = roi[..., :3] * (1 - a) + src[..., :3] * a
            roi[..., 3:4] = np.maximum(roi[..., 3:4], src[..., 3:4])
    if b.get("degradado"):                       # color por posición horizontal (título de color)
        g = _grad(b["degradado"], cw - 2 * pad)
        full = np.concatenate([np.repeat(g[:1], pad, 0), g, np.repeat(g[-1:], pad, 0)], 0)
        ang = b.get("degradado_ang", 0.0)
        if ang:
            yy = (np.arange(ch)[:, None] * ang).astype(np.int32)
            idx = np.clip(np.arange(cw)[None, :] + yy, 0, cw - 1)
            out[..., :3] = full[idx]
        else:
            out[..., :3] = full[None, :, :]
    if b.get("rugoso"):                          # borde comido, como tinta (palabra gigante)
        rng = np.random.default_rng(b.get("seed", 3))
        n = cv2.resize(rng.random((ch // 6 + 2, cw // 6 + 2)).astype(np.float32), (cw, ch), interpolation=cv2.INTER_CUBIC)
        a = cv2.GaussianBlur(out[..., 3], (0, 0), max(px * 0.012, 0.8))
        out[..., 3] = np.clip((a - 255 * (0.32 + 0.30 * b["rugoso"] * (n - 0.5))) * 6, 0, 255)
    som = b.get("sombra", 0.18)
    if som > 0:
        s = cv2.GaussianBlur(out[..., 3], (0, 0), max(px * b.get("sombra_r", 0.06), 1.0)) * som
        a = out[..., 3:4] / 255
        out[..., :3] *= a                        # fuera del texto queda negro (la sombra)
        out[..., 3] = np.maximum(out[..., 3], s)
        m = out[..., 3:4] > 0
        out[..., :3] = np.where(m, out[..., :3] * 255 / np.maximum(out[..., 3:4], 1), 0)
    res = np.clip(out, 0, 255).astype(np.uint8)
    return res, bw, pad

def _prep_bloque(b):
    if "_k" not in b:
        b["_k"] = json.dumps({k: v for k, v in b.items() if not k.startswith("_")}, sort_keys=True, ensure_ascii=False)
    return b

def dibuja_bloques(canvas, bloques, f, T=(1.0, 0.5, 0.5), fps=30.0):
    """Dibuja bloques de texto en el cuadro `f`. T = (escala, cx, cy): dónde está en pantalla el plano que los lleva
    (fracciones). Las coordenadas x, y del bloque son fracciones de ESE plano, así el texto se encoge con él."""
    H, W = canvas.shape[:2]
    s, tcx, tcy = T
    for b in bloques or []:
        _prep_bloque(b)
        lineas = _norm_lineas(b)
        if not lineas:
            continue
        if b.get("una"):                         # una sola palabra a la vez (subtítulo de una palabra)
            pal = [w for ln in lineas for w in ln]
            act = [w for w in pal if w[1] <= f]
            if not act or (b.get("hasta") is not None and f >= b["hasta"]):
                continue
            w = act[-1]
            if not w[0]:
                continue
            bb = dict(b); bb.pop("una"); bb["lineas"] = [[[w[0], 0, w[2]]]]; bb.pop("_k", None)
            sub = dict(bb); sub.pop("ancho", None)
            dibuja_bloques(canvas, [sub], f, T, fps)
            continue
        vis = tuple(tuple(w[1] <= f for w in ln) for ln in lineas)
        if not any(any(v) for v in vis) or (b.get("hasta") is not None and f >= b["hasta"]):
            continue
        alpha = b.get("opacidad", 1.0)
        if b.get("sale"):                        # [cuadro, duración] desvanecido de salida
            alpha *= 1 - min(max((f - b["sale"][0]) / max(b["sale"][1], 1), 0), 1)
        if b.get("entra"):                       # [cuadro, duración] desvanecido de entrada
            alpha *= min(max((f - b["entra"][0] + 1) / max(b["entra"][1], 1), 0), 1)
        if alpha <= 0.01:
            continue
        esc = s * b.get("escala", 1.0)
        px = _bloque_px(b, W, H, esc)
        if px < 5:
            continue
        key = ("blq", b["_k"], px, vis)
        rgba, bw, pad = _c(key, lambda: _bloque(b, px, vis))
        x, y = b.get("x", 0.5), b.get("y", 0.5)
        if b.get("desliza"):                     # {"de": [dx, dy], "f": cuadro, "frames": n}: llega deslizándose
            d = b["desliza"]
            q = 1 - _ease_out((f - d.get("f", 0)) / max(d.get("frames", 8), 1))
            x += d["de"][0] * q; y += d["de"][1] * q
        sx = (tcx + s * (x - 0.5)) * W; sy = (tcy + s * (y - 0.5)) * H
        al = b.get("ancla", "c")
        cx = sx + bw / 2 if al == "l" else sx - bw / 2 if al == "r" else sx
        PE.blit(canvas, rgba, cx, sy, alpha=alpha)

def g_zi_bloque(frame, g, lf, W, H, seed, R):
    """Gráfico: un bloque de texto de esta skill sobre cualquier plano. Los cuadros de las palabras son locales."""
    dibuja_bloques(frame, [g.get("bloque", g)], lf, (1.0, 0.5, 0.5), R.fps if R else 30.0)

# ----------------------------------------------------------------------------- material
def _expo(img, e):
    """Exposición del material antes del texto: e = [ganancia, gamma] (el texto se queda en blanco puro)."""
    if not e:
        return img
    lut = _c(("expo", e[0], e[1]), lambda: np.clip(255 * (np.arange(256) / 255.0) ** e[1] * e[0], 0, 255).astype(np.uint8))
    return cv2.LUT(img, lut)

def _tono(img, spec):
    """Iguala una toma con las demás: "tono": [saturación, ganancia] en el nivel, la celda o el plano (1 = como viene)."""
    t = spec.get("tono") if isinstance(spec, dict) else None
    if not t:
        return img
    g = cv2.cvtColor(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR)
    return cv2.addWeighted(img, t[0] * t[1], g, (1 - t[0]) * t[1], 0)

def _fuente_cuadro(R, spec, f):
    """Cuadro de una fuente (video o imagen) en el cuadro f de la escena."""
    if spec.get("src") in (None, "black"):
        return np.full((R.H, R.W, 3), PE.hex2bgr(spec.get("color", "#101010")), np.uint8)
    return _tono(R.source(spec["src"]).frame(spec.get("in", 0) + f / R.fps * spec.get("speed", 1.0)), spec)

def _clip_mem(R, src, w, h, cx=0.5, cy=0.5, tono=None):
    """Clip corto completo en memoria, ya recortado a w×h (para las celdas del mosaico: se reproduce en vaivén)."""
    key = ("mem", src, w, h, str(tono))
    if key not in _cache:
        S = R.source(src)
        if S.is_img:
            fr = [_cubre(S.img, w, h, 1.0, cx, cy)]
        else:
            fr, n = [], min(S.n if S.n > 0 else 96, 120)
            for j in range(n):
                fr.append(_tono(_cubre(S.frame(j / S.sfps), w, h, 1.0, cx, cy), {"tono": tono}).copy())
        _cache[key] = (fr, getattr(S, "sfps", 24))
    return _cache[key]

def _vaiven(fr, sfps, t):
    n = len(fr)
    if n == 1:
        return fr[0]
    j = int(t * sfps) % (2 * n - 2)
    return fr[j if j < n else 2 * n - 2 - j]

# ----------------------------------------------------------------------------- ZOOM INFINITO
def zoom_estado(niveles, f, fps, pfps=12, pasos=8):
    """→ lista [(índice de nivel, escala, cx, cy)] de afuera hacia adentro para el cuadro f.
    El nivel j (j ≥ 1) trae `f` (primer cuadro en que el nivel anterior ya se ve encogido) y `caja` [cx, cy, s]:
    dónde y de qué tamaño queda el nivel anterior dentro de él."""
    j = 0
    for n, nv in enumerate(niveles):
        if n and nv["f"] <= f:
            j = n
    if j == 0:
        return [(0, 1.0, 0.5, 0.5)]
    nv = niveles[j]
    bx, by, bs = nv["caja"]
    k = math.floor((f - nv["f"]) * pfps / fps + ZI_FASE) + 1
    kk = k * 8.0 / nv.get("pasos", pasos)
    u, p = _tabla(ZI_U, kk), _tabla(ZI_P, kk)
    s_in = math.exp(u * math.log(bs))
    cx, cy = 0.5 + (bx - 0.5) * p, 0.5 + (by - 0.5) * p
    s_out = s_in / bs
    est = [(j, s_out, cx - s_out * (bx - 0.5), cy - s_out * (by - 0.5)), (j - 1, s_in, cx, cy)]
    m = j - 1
    while m >= 1:                                # fotos dentro de la foto
        bx2, by2, bs2 = niveles[m]["caja"]
        _, s0, x0, y0 = est[-1]
        est.append((m - 1, s0 * bs2, x0 + s0 * (bx2 - 0.5), y0 + s0 * (by2 - 0.5)))
        m -= 1
    return est

def render_zoom(R, s, i, W=None, H=None):
    W, H = W or R.W, H or R.H
    niveles = s["niveles"]
    fps, pfps = R.fps, s.get("paso_fps", 12)
    f1 = niveles[1]["f"] if len(niveles) > 1 else 10 ** 9
    fs = _paso(i, f1, fps, pfps)                 # desde la primera transición todo va a 12 fps
    est = zoom_estado(niveles, i, fps, pfps, s.get("pasos", 8))
    canvas = np.zeros((H, W, 3), np.uint8)
    marco = s.get("marco")
    for (n, sc, cx, cy) in est:
        if sc * W < 5:
            break
        nv = niveles[n]
        va = 1.0                                 # "queda": false en un nivel: la foto chica se disuelve en cuanto se acomoda, y el plano queda limpio
        if n != est[0][0] and niveles[est[0][0]].get("queda", True) is False:
            va = 1 - min(max(((fs - niveles[est[0][0]]["f"]) * pfps / fps - 6) / 4.0, 0), 1)
            if va <= 0: break
            bajo = canvas.copy()
        img = _fuente_cuadro(R, nv, fs)
        z = 1.0
        if nv.get("zoom"):                       # deriva del encuadre: [z0, z1] entre los cuadros `zoom_f` [a, b]
            a, b = nv.get("zoom_f", [0, f1])
            z = nv["zoom"][0] + (nv["zoom"][1] - nv["zoom"][0]) * _ease_out((fs - a) / max(b - a, 1), nv.get("zoom_k", 2.2))
        w_, h_ = sc * W, sc * H
        base = _cubre(img, min(W, max(int(w_), 8)), min(H, max(int(h_), 8)), z, nv.get("cx", 0.5), nv.get("cy", 0.5))
        base = _expo(base, s.get("expo"))
        x0, y0 = (cx - sc / 2) * W, (cy - sc / 2) * H
        if marco and sc < 0.999:
            m = marco.get("px", 2) * max(sc / 0.16, 1.0)
            cv2.rectangle(canvas, (int(x0 - m), int(y0 - m)), (int(x0 + w_ + m), int(y0 + h_ + m)),
                          PE.hex2bgr(marco.get("color", "#ffffff")), -1)
        _pega_rect(canvas, base, x0, y0, w_, h_)
        dibuja_bloques(canvas, nv.get("textos"), i if n == 0 and i < f1 else fs, (sc, cx, cy), fps)
        if va < 1:
            canvas = cv2.addWeighted(canvas, va, bajo, 1 - va, 0)
    return canvas

def zi_zoom_infinito(R, s, i, k):
    return render_zoom(R, s, i)

# ----------------------------------------------------------------------------- MOSAICO
def _mask_redonda(w, h, r):
    key = ("mr", w, h, r)
    def mk():
        m = np.zeros((h * 2, w * 2), np.uint8)
        rr = int(r * 2)
        cv2.rectangle(m, (rr, 0), (w * 2 - rr - 1, h * 2 - 1), 255, -1)
        cv2.rectangle(m, (0, rr), (w * 2 - 1, h * 2 - rr - 1), 255, -1)
        for (x, y) in ((rr, rr), (w * 2 - rr - 1, rr), (rr, h * 2 - rr - 1), (w * 2 - rr - 1, h * 2 - rr - 1)):
            cv2.circle(m, (x, y), rr, 255, -1)
        return cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA)
    return _c(key, mk)

def zi_mosaico(R, s, i, k):
    """Cuadrícula de clips: la celda central es el plano principal a pantalla completa cuando la escala vale 1."""
    W, H, fps = R.W, R.H, R.fps
    pfps = s.get("paso_fps", 15)
    fs = _paso(i, 0, fps, pfps)
    n = s["dur"]
    ks = s.get("claves_s"); kr = s.get("claves_rot")
    if ks is None:                               # tabla medida, estirada a la duración del plano
        e = (s.get("curva_dur", n) - 1) / 115.0
        ks = [[a * e, b] for a, b in ZI_MOSAICO_S]
    if kr is None:
        e = (s.get("curva_dur", n) - 1) / 115.0
        kr = [[a * e, b] for a, b in ZI_MOSAICO_ROT]
    sc = _claves(ks, fs, log=True)
    rot = _claves(kr, fs)
    gap, radio = s.get("separacion", 0.03), s.get("radio", 0.035)
    fondo = PE.hex2bgr(s.get("fondo", "#050505"))
    cols, rows = s.get("cols", 7), s.get("rows", 7)
    px_, py_ = 1 + gap, 1 + gap * W / H          # paso entre celdas, en anchos / altos de celda
    cen = s["centro"]
    hero = _expo(_fuente_cuadro(R, cen, s.get("f0", 0) + fs), s.get("expo"))
    z = 1.0
    if cen.get("zoom"):
        z = cen["zoom"][0] + (cen["zoom"][1] - cen["zoom"][0]) * (fs / max(n - 1, 1))
    canvas = np.full((H, W, 3), fondo, np.uint8)
    if sc >= 0.999:
        canvas = _cubre(hero, W, H, z, cen.get("cx", 0.5), cen.get("cy", 0.5))
        dibuja_bloques(canvas, s.get("textos"), s.get("f0", 0) + i, (1.0, 0.5, 0.5), fps)
        return canvas
    cw = s.get("celda_px", 400 if W >= H else 300)
    cw = int(cw // 4 * 4); ch = int(round(cw * H / W / 2) * 2)
    nvx = min(cols, int(math.ceil(1 / (sc * px_))) + 2) | 1
    nvy = min(rows, int(math.ceil(1 / (sc * py_))) + 2) | 1
    pw, ph = int(round(cw * px_)), int(round(ch * py_))
    sheet = np.zeros((ph * nvy, pw * nvx, 3), np.uint8)
    mask = _mask_redonda(cw, ch, radio * cw)
    m3 = _c(("m3", cw, ch, radio), lambda: cv2.merge([mask, mask, mask]))
    celdas = s["celdas"]
    t = s.get("f0", 0) / fps + fs / fps
    hero_c = _cubre(hero, cw, ch, z, cen.get("cx", 0.5), cen.get("cy", 0.5))
    for r in range(nvy):
        for c in range(nvx):
            dr, dc = r - nvy // 2, c - nvx // 2
            if dr == 0 and dc == 0:
                cel = hero_c
            else:
                spec = celdas[(dc * s.get("salto_c", 1) + dr * s.get("salto_r", 3) + 700) % len(celdas)]
                if isinstance(spec, str):
                    spec = {"src": spec}
                fr, sfps = _clip_mem(R, spec["src"], cw, ch, spec.get("cx", 0.5), spec.get("cy", 0.5), spec.get("tono"))
                cel = _expo(_vaiven(fr, sfps, t + (r * 7 + c * 3) * 0.37), s.get("expo"))
            x0 = c * pw + (pw - cw) // 2; y0 = r * ph + (ph - ch) // 2
            sheet[y0:y0 + ch, x0:x0 + cw] = cv2.multiply(cel, m3, scale=1 / 255.0)
    kx = sc * W / cw
    M = cv2.getRotationMatrix2D((sheet.shape[1] / 2, sheet.shape[0] / 2), -rot, kx)
    M[0, 2] += W / 2 - sheet.shape[1] / 2; M[1, 2] += H / 2 - sheet.shape[0] / 2
    if fondo != (0, 0, 0):
        sheet = np.where(sheet.sum(2, keepdims=True) == 0, np.uint8(fondo), sheet).astype(np.uint8)
    cv2.warpAffine(sheet, M, (W, H), dst=canvas, flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_TRANSPARENT)
    if sc * W > cw * 1.15:                       # la celda central se dibuja aparte, nítida
        w_, h_ = int(round(sc * W)), int(round(sc * H))
        big = _cubre(hero, w_, h_, z, cen.get("cx", 0.5), cen.get("cy", 0.5))
        mk = _mask_redonda(w_, h_, radio * w_)
        rgba = np.dstack([big, mk])
        if abs(rot) > 0.05:
            Mr = cv2.getRotationMatrix2D((w_ / 2, h_ / 2), -rot, 1.0)
            rgba = cv2.warpAffine(rgba, Mr, (w_, h_), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
        PE.blit(canvas, rgba, W / 2, H / 2)
    dibuja_bloques(canvas, s.get("textos"), s.get("f0", 0) + i, (sc, 0.5, 0.5), fps)
    return canvas

# ----------------------------------------------------------------------------- CABEZA PARLANTE
def _icono(lado, p):
    """Ícono de app inventado: cuadro redondeado de color con un glifo dibujado (destello de 4 puntas, letras o burbuja)."""
    key = ("ico", lado, json.dumps(p, sort_keys=True))
    def mk():
        S = lado * 3
        im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        c1 = PE.hex2bgr(p.get("color", "#5b4bdb"))[::-1]
        d.rounded_rectangle([0, 0, S - 1, S - 1], radius=int(S * p.get("radio", 0.235)), fill=c1 + (255,))
        g = p.get("glifo", "destello")
        blanco = PE.hex2bgr(p.get("tinta", "#ffffff"))[::-1] + (255,)
        if g == "destello":
            cx = cy = S / 2; a, b = S * 0.33, S * 0.075
            pts = []
            for q in range(8):
                ang = math.pi / 4 * q
                rr = a if q % 2 == 0 else b
                pts.append((cx + rr * math.sin(ang), cy - rr * math.cos(ang)))
            d.polygon(pts, fill=blanco)
            d.ellipse([S * 0.68, S * 0.2, S * 0.78, S * 0.3], fill=blanco)
        elif g == "burbuja":
            d.rounded_rectangle([S * 0.2, S * 0.24, S * 0.8, S * 0.66], radius=int(S * 0.12), fill=blanco)
            d.polygon([(S * 0.32, S * 0.62), (S * 0.3, S * 0.82), (S * 0.5, S * 0.64)], fill=blanco)
        else:                                    # letras
            f = ImageFont.truetype(_ruta_fuente(p.get("fuente", "Montserrat-ExtraBold.ttf")), int(S * p.get("letra", 0.46)))
            tw = d.textlength(g, font=f)
            d.text(((S - tw) / 2, S * 0.5 - int(S * p.get("letra", 0.46)) * 0.62), g, font=f, fill=blanco)
        im = im.resize((lado, lado), Image.LANCZOS)
        a = np.array(im)
        return np.dstack([a[..., 2], a[..., 1], a[..., 0], a[..., 3]])
    return _c(key, mk)

def _cursor(canvas, x, y, k):
    pts = np.array([[0, 0], [0, 17], [4.5, 13], [7.5, 20], [10, 19], [7, 12], [12.5, 12]], np.float32) * k
    pts[:, 0] += x; pts[:, 1] += y
    cv2.fillPoly(canvas, [pts.astype(np.int32)], (20, 20, 20), cv2.LINE_AA)
    cv2.polylines(canvas, [pts.astype(np.int32)], True, (255, 255, 255), max(1, int(k * 1.2)), cv2.LINE_AA)

def dibuja_iconos(canvas, iconos, f, fps):
    H, W = canvas.shape[:2]
    for ic in iconos or []:
        f0 = ic.get("f", 0)
        if f < f0 or (ic.get("hasta") is not None and f >= ic["hasta"]):
            continue
        fs = _paso(f, f0, fps, ic.get("paso_fps", 15))
        lado = int(ic.get("lado", 0.167) * H) // 2 * 2
        x, y = ic.get("x", 0.5), ic.get("y", 0.5)
        if ic.get("sube"):                       # entra desde abajo: lineal y frena al final (22 cuadros medidos)
            q = (fs - f0) / ic["sube"]
            y = y + (1.0 + ic.get("lado", 0.167) / 2 - y) * (1 - _ease_out(q, 1.7))
        esc = 1.0
        if ic.get("pop"):                        # aparece creciendo en `pop` cuadros
            esc = 0.6 + 0.4 * _ease_out((fs - f0 + 1) / ic["pop"], 2.5)
        if ic.get("mueve"):                      # [cuadro, x nueva, cuadros]
            m = ic["mueve"]
            x = x + (m[1] - x) * _ease_out((fs - m[0]) / max(m[2] if len(m) > 2 else 4, 1), 2.0) if fs >= m[0] else x
        rgba = _icono(lado, {kk: v for kk, v in ic.items() if kk in ("color", "glifo", "tinta", "radio", "fuente", "letra")})
        if ic.get("gira"):
            Mr = cv2.getRotationMatrix2D((lado / 2, lado / 2), ic["gira"], 0.86)
            rgba = cv2.warpAffine(rgba, Mr, (lado, lado), flags=cv2.INTER_LINEAR)
        if ic.get("sombra", True):
            sh = np.zeros((lado + 40, lado + 40, 4), np.uint8)
            sh[20:-20, 20:-20, 3] = rgba[..., 3] // 3
            sh[..., 3] = cv2.GaussianBlur(sh[..., 3], (0, 0), 9)
            PE.blit(canvas, sh, x * W, y * H + lado * 0.06, scale=esc)
        PE.blit(canvas, rgba, x * W, y * H, scale=esc)
        if ic.get("cursor"):
            c0, c1 = ic["cursor"] if isinstance(ic["cursor"], list) else (f0, f0 + 40)
            if c0 <= f < c1:
                _cursor(canvas, x * W + lado * 0.12, y * H + lado * 0.12, H / 1080 * 1.5)

def dibuja_gigante(canvas, g, f, fps):
    """Palabra gigante entre comillas (CTA): aparece en 4 cuadros de trazo fino a lleno; encima, una palabra chica serif."""
    H, W = canvas.shape[:2]
    if not g or f < g.get("f", 0):
        return
    b = {"lineas": [[[("“" + g["t"] + "”") if g.get("comillas", True) else g["t"], 0]]], "fuente": g.get("fuente", "Inter-Bold"),
         "tracking": g.get("tracking", -0.055), "x": g.get("x", 0.5), "y": g.get("y", 0.535), "rugoso": g.get("rugoso", 1.0),
         "degradado": g.get("degradado", [[0, "#35c22e"], [0.38, "#5fd12c"], [0.5, "#f2c81e"], [0.62, "#5fd12c"], [1, "#2fbd2f"]]),
         "sombra": g.get("sombra", 0.25), "sombra_r": 0.05}
    if "ancho" in g:
        b["ancho"] = g["ancho"]
    else:
        b["size"] = g.get("size", 0.2)
    _prep_bloque(b)
    px = _bloque_px(b, W, H)
    rgba, bw, pad = _c(("gig", b["_k"], px), lambda: _bloque(b, px, ((True,),)))
    n = g.get("frames", 4)
    q = (f - g["f"] + 1) / n
    if q < 1:                                    # trazo fino que engorda: se erosiona la máscara
        a = rgba[..., 3]
        kpx = max(3, int(px * 0.2 * (1 - q)) | 1)
        er = cv2.erode(a, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (kpx, kpx)))
        rgba = rgba.copy()
        rgba[..., 3] = cv2.subtract(cv2.dilate(er, np.ones((3, 3), np.uint8)), 0) if q > 0.3 else cv2.subtract(a, cv2.erode(a, np.ones((kpx // 2 * 2 + 1, kpx // 2 * 2 + 1), np.uint8)))
        cols = int(rgba.shape[1] * min(1.0, 0.45 + q))
        rgba[:, cols:, 3] = 0
    PE.blit(canvas, rgba, b["x"] * W, b["y"] * H)
    if g.get("encima"):
        e = dict(g["encima"])
        e.setdefault("fuente", "PTSerif-Bold.ttf"); e.setdefault("tracking", -0.01); e.setdefault("size", 0.036)
        e.setdefault("x", b["x"]); e.setdefault("y", b["y"] - 0.052)
        e["lineas"] = [[[e.pop("t"), e.pop("f", 0)]]]
        dibuja_bloques(canvas, [e], f, (1.0, 0.5, 0.5), fps)

def zi_cabeza(R, s, i, k):
    """Persona a cámara con deriva lenta de encuadre, bloques de texto, palabra chica al centro, íconos y palabra gigante."""
    W, H, fps = R.W, R.H, R.fps
    img = _fuente_cuadro(R, s, i)
    z = 1.0
    if s.get("zoom"):
        z = s["zoom"][0] + (s["zoom"][1] - s["zoom"][0]) * _ease_out(i / max(s["dur"] - 1, 1), s.get("zoom_k", 1.0))
    f = _expo(_cubre(img, W, H, z, s.get("cx", 0.5), s.get("cy", 0.5)), s.get("expo"))
    if s.get("detras"):                          # íconos y texto antes del gigante
        dibuja_gigante(f, s.get("gigante"), i, fps)
    dibuja_bloques(f, s.get("textos"), i, (1.0, 0.5, 0.5), fps)
    dibuja_iconos(f, s.get("iconos"), i, fps)
    if not s.get("detras"):
        dibuja_gigante(f, s.get("gigante"), i, fps)
    return f

# ----------------------------------------------------------------------------- GRABACIÓN DE PANTALLA (chat dibujado)
def _pil_font(nombre, px):
    return _c(("pf", nombre, px), lambda: ImageFont.truetype(_ruta_fuente(nombre), px))

def _rr(d, box, r, fill=None, outline=None, width=1):
    d.rounded_rectangle([int(v) for v in box], radius=int(r), fill=fill, outline=outline, width=width)

def _rgb(h):
    return PE.hex2bgr(h)[::-1]

def _escritorio(R, s, VW, VH):
    UI_ = s.get("ui", 1.35); U = VH * UI_
    """Fondo del escritorio: degradado oscuro, barra de menú, dock y un montón de miniaturas al centro."""
    key = ("esc", VW, VH, UI_, json.dumps(s.get("miniaturas", []), sort_keys=True), s.get("acento", ""))
    def mk():
        yy, xx = np.mgrid[0:VH, 0:VW].astype(np.float32)
        d2 = ((xx - VW * 0.5) / VW) ** 2 + ((yy - U * 0.5) / VH) ** 2
        v = np.clip(22 - d2 * 34, 8, 30)
        bg = np.dstack([v * 0.9, v * 0.95, v * 1.05]).astype(np.uint8)
        rng = np.random.default_rng(5)
        minis = s.get("miniaturas", [])
        for j in range(min(len(minis) * 2, 18)):                 # collage desordenado al centro
            src = minis[j % len(minis)]
            w = int(VW * rng.uniform(0.07, 0.12)); h = int(w * rng.uniform(0.7, 1.25))
            fr, _ = _clip_mem(R, src if isinstance(src, str) else src["src"], 320, 240)
            th = _cubre(fr[(j * 11) % len(fr)], w, h)
            x = int(VW * (0.5 + rng.uniform(-0.15, 0.15))) - w // 2; y = int(VH * (0.52 + rng.uniform(-0.12, 0.12))) - h // 2
            bg[y:y + h, x:x + w] = th
        im = Image.fromarray(bg[..., ::-1].copy())
        d = ImageDraw.Draw(im, "RGBA")
        d.rectangle([0, 0, VW, int(U * 0.022)], fill=(14, 14, 16, 235))
        f = _pil_font("Inter-var.ttf", int(U * 0.011))
        x = VW * 0.012
        for t in s.get("menu", ["Lumen", "Archivo", "Edición", "Ver", "Ventana", "Ayuda"]):
            d.text((x, U * 0.005), t, font=f, fill=(225, 225, 225, 255)); x += d.textlength(t, font=f) + VW * 0.012
        d.text((VW * 0.93, U * 0.005), "Lun 9:41", font=f, fill=(225, 225, 225, 255))
        dw = U * 0.15; dx = VW * 0.5 - dw / 2; dy = VH - UI_ * U * 0.047
        _rr(d, [dx, dy, dx + dw, dy + U * 0.036], U * 0.011, fill=(44, 44, 48, 215), outline=(80, 80, 84, 255))
        for j, col in enumerate(s.get("dock", ["#2d7ff9", "#1c1c3a", s.get("acento", "#7a5cff"), "#8a8a8a"])):
            bx = dx + U * 0.011 + j * U * 0.034
            _rr(d, [bx, dy + U * 0.005, bx + U * 0.026, dy + U * 0.031], U * 0.007, fill=_rgb(col) + (255,))
        return np.array(im)[..., ::-1].copy()
    return _c(key, mk)

def _ventana(d, box, titulo, U, borde=(70, 70, 72, 255), fondo=(30, 30, 31, 255)):
    x0, y0, x1, y1 = box
    _rr(d, [x0, y0, x1, y1], U * 0.012, fill=fondo, outline=borde, width=2)
    for j, c in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        cx = x0 + U * 0.018 + j * U * 0.016; cy = y0 + U * 0.016
        d.ellipse([cx - U * 0.0048, cy - U * 0.0048, cx + U * 0.0048, cy + U * 0.0048], fill=c + (255,))
    f = _pil_font("Inter-var.ttf", int(U * 0.0105))
    d.text(((x0 + x1) / 2 - d.textlength(titulo, font=f) / 2, y0 + U * 0.009), titulo, font=f, fill=(150, 150, 150, 255))

def _envuelve(d, txt, f, ancho):
    out, cur = [], ""
    for w in txt.split(" "):
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) > ancho and cur:
            out.append(cur); cur = w
        else:
            cur = t
    out.append(cur)
    return out

def zi_pantalla(R, s, i, k):
    """Grabación de pantalla falsa de una app de chat oscura: saludo serif, explorador con archivos que se seleccionan y
    se arrastran, miniaturas adjuntas, prompt que se escribe, respuesta por pasos con palomitas, archivo de resultado y
    una ventana de vista previa. La cámara recorre la pantalla con `camara` [[cuadro, zoom, cx, cy], ...].
    Tiempos en `t` (cuadros locales): chat, explorador, seleccion, arrastre, adjuntos, escribe [a, b], envia, pasos [..],
    listo, vista."""
    W, H, fps = R.W, R.H, R.fps
    VS = s.get("lienzo", 1.5)
    VW, VH = int(W * VS), int(H * VS)
    U = VH * s.get("ui", 1.35)
    t = {"chat": 9, "explorador": 33, "seleccion": [52, 64], "arrastre": [68, 90], "adjuntos": 92, "escribe": [98, 128],
         "envia": 132, "pasos": [143, 152, 163, 172], "listo": 182, "vista": 192}
    t.update(s.get("t", {}))
    ac = _rgb(s.get("acento", "#7a5cff"))
    base = _escritorio(R, s, VW, VH)
    im = Image.fromarray(base[..., ::-1].copy())
    d = ImageDraw.Draw(im, "RGBA")
    serif = s.get("fuente_saludo", "InstrumentSerif-Regular.ttf")
    cur = [0.62, 0.9]                            # cursor (fracción del lienzo)
    pegar = []                                   # (bgr, x, y) imágenes a pegar después de PIL
    # ---------------- ventana de chat
    cx0, cy0, cx1, cy1 = s.get("caja_chat", [0.27, 0.06, 0.95, 0.88])
    if i >= t["chat"]:
        q = _ease_out((i - t["chat"] + 1) / 6.0)
        mx, my = (cx0 + cx1) / 2, (cy0 + cy1) / 2
        e = 0.92 + 0.08 * q
        bx = [VW * (mx + (cx0 - mx) * e), VH * (my + (cy0 - my) * e), VW * (mx + (cx1 - mx) * e), VH * (my + (cy1 - my) * e)]
        _ventana(d, bx, s.get("titulo", "Nuevo chat"), U, fondo=(31, 31, 32, int(255 * q)))
        enviado = i >= t["envia"]
        bw_ = bx[2] - bx[0]
        fch = _pil_font("Inter-var.ttf", int(U * 0.0125))
        fmini = _pil_font("Inter-var.ttf", int(U * 0.0105))
        adj = s.get("adjuntos", [])
        prompt = s.get("prompt", "Quiero un video con el efecto de zoom infinito con mis clips. Ordénalos, anida cada "
                                 "plano dentro del siguiente y revisa los cuadros clave antes de exportar.")
        if q >= 1 and not enviado:
            # saludo
            fs_ = _pil_font(serif, int(U * 0.03))
            sal = s.get("saludo", "Buenas tardes, Ana")
            tw = d.textlength(sal, font=fs_)
            gx = (bx[0] + bx[2]) / 2 - tw / 2 + U * 0.014
            d.text((gx, bx[1] + (bx[3] - bx[1]) * 0.20), sal, font=fs_, fill=(214, 210, 200, 255))
            sx, sy = gx - U * 0.026, bx[1] + (bx[3] - bx[1]) * 0.20 + U * 0.02
            for a in range(4):
                ang = math.pi / 4 * a
                d.line([sx - math.cos(ang) * U * 0.0095, sy - math.sin(ang) * U * 0.0095,
                        sx + math.cos(ang) * U * 0.0095, sy + math.sin(ang) * U * 0.0095], fill=ac + (255,), width=max(2, int(U * 0.003)))
            # caja de entrada
            ix0, ix1 = bx[0] + bw_ * 0.12, bx[2] - bw_ * 0.12
            iy0 = bx[1] + (bx[3] - bx[1]) * 0.34
            con_adj = i >= t["adjuntos"] and adj
            nch = int(len(prompt) * min(max((i - t["escribe"][0]) / max(t["escribe"][1] - t["escribe"][0], 1), 0), 1))
            lineas = _envuelve(d, prompt[:nch], fch, ix1 - ix0 - U * 0.03) if nch else []
            alto = U * 0.075 + (U * 0.052 if con_adj else 0) + max(len(lineas) - 1, 0) * U * 0.0165
            _rr(d, [ix0, iy0, ix1, iy0 + alto], U * 0.012, fill=(40, 40, 41, 255), outline=(66, 66, 68, 255), width=2)
            ty = iy0 + U * 0.012
            if con_adj:
                for j, a in enumerate(adj):
                    fr, _ = _clip_mem(R, a if isinstance(a, str) else a["src"], 320, 240)
                    tw_, th_ = int(U * 0.052), int(U * 0.04)
                    pegar.append((_cubre(fr[len(fr) // 2], tw_, th_), int(ix0 + U * 0.014 + j * (tw_ + U * 0.006)), int(ty)))
                ty += U * 0.05
            if not lineas:
                d.text((ix0 + U * 0.016, ty), s.get("placeholder", "¿En qué te ayudo hoy?"), font=fch, fill=(120, 120, 122, 255))
            for li, ln in enumerate(lineas):
                d.text((ix0 + U * 0.016, ty + li * U * 0.0165), ln, font=fch, fill=(228, 228, 226, 255))
            by = iy0 + alto - U * 0.03
            d.text((ix0 + U * 0.016, by), "+", font=fch, fill=(150, 150, 150, 255))
            mod = s.get("modelo", "Lumen 2")
            d.text((ix1 - U * 0.052 - d.textlength(mod, font=fmini), by + U * 0.003), mod, font=fmini, fill=(150, 150, 150, 255))
            _rr(d, [ix1 - U * 0.04, by - U * 0.004, ix1 - U * 0.014, by + U * 0.022], U * 0.006, fill=ac + (255,))
            d.polygon([(ix1 - U * 0.027, by + U * 0.002), (ix1 - U * 0.033, by + U * 0.011), (ix1 - U * 0.021, by + U * 0.011)], fill=(255, 255, 255, 255))
            d.rectangle([ix1 - U * 0.0285, by + U * 0.009, ix1 - U * 0.0255, by + U * 0.017], fill=(255, 255, 255, 255))
            boton = ((ix1 - U * 0.027) / VW, (by + U * 0.012) / VH)
            entrada = ((ix0 + ix1) / 2 / VW, (iy0 + U * 0.04) / VH)
            if i >= t["escribe"][0]:
                qq = _ease_io((i - t["escribe"][1] + 10) / 12.0)
                cur = [entrada[0] + 0.03 + (boton[0] - entrada[0] - 0.03) * qq + 0.004, entrada[1] + 0.03 + (boton[1] - entrada[1] - 0.03) * qq + 0.004]
            else:
                cur = [entrada[0] + 0.03, entrada[1] + 0.03]
            s["_entrada"] = entrada
        elif enviado:
            # burbuja del mensaje arriba a la derecha (sube desde la caja en 8 cuadros)
            qb = _ease_out((i - t["envia"] + 1) / 8.0)
            mw = bw_ * 0.56
            mx1 = bx[2] - bw_ * 0.05; mx0 = mx1 - mw
            my0 = bx[1] + (bx[3] - bx[1]) * (0.34 + (0.075 - 0.34) * qb)
            lineas = _envuelve(d, prompt, fmini, mw - U * 0.03)[:2]
            if len(_envuelve(d, prompt, fmini, mw - U * 0.03)) > 2:
                lineas[1] = lineas[1][:-3] + "…"
            _rr(d, [mx0, my0, mx1, my0 + U * 0.088], U * 0.011, fill=(44, 44, 45, 255))
            for j, a in enumerate(adj):
                fr, _ = _clip_mem(R, a if isinstance(a, str) else a["src"], 320, 240)
                tw_, th_ = int(U * 0.04), int(U * 0.03)
                pegar.append((_cubre(fr[len(fr) // 2], tw_, th_), int(mx0 + U * 0.012 + j * (tw_ + U * 0.005)), int(my0 + U * 0.01)))
            for li, ln in enumerate(lineas):
                d.text((mx0 + U * 0.013, my0 + U * 0.048 + li * U * 0.015), ln, font=fmini, fill=(220, 220, 218, 255))
            # respuesta por pasos
            rx, ry = bx[0] + bw_ * 0.06, bx[1] + (bx[3] - bx[1]) * 0.27
            if i >= t["envia"] + 8:
                for a in range(4):
                    ang = math.pi / 4 * a + (i * 0.2 if i < t["listo"] else 0)
                    d.line([rx - math.cos(ang) * U * 0.008, ry - math.sin(ang) * U * 0.008,
                            rx + math.cos(ang) * U * 0.008, ry + math.sin(ang) * U * 0.008], fill=ac + (255,), width=max(2, int(U * 0.0026)))
            pasos = s.get("pasos_txt", ["Importando los 7 clips al proyecto", "Armando una composición por toma",
                                        "Anidando cada plano dentro del siguiente", "Exportando el resultado"])
            for j, (tp, txt) in enumerate(zip(t["pasos"], pasos)):
                if i < tp:
                    continue
                hecho = (j + 1 < len(t["pasos"]) and i >= t["pasos"][j + 1]) or i >= t["listo"]
                yy_ = ry + U * 0.03 + j * U * 0.024
                colt = (150, 150, 150, 255) if hecho else (225, 225, 225, int(255 * min((i - tp + 1) / 3.0, 1)))
                if hecho:
                    d.line([rx, yy_ + U * 0.008, rx + U * 0.004, yy_ + U * 0.012, rx + U * 0.011, yy_ + U * 0.003],
                           fill=(120, 190, 120, 255), width=max(2, int(U * 0.0022)))
                else:
                    d.ellipse([rx + U * 0.002, yy_ + U * 0.004, rx + U * 0.009, yy_ + U * 0.011], outline=(150, 150, 150, 255))
                d.text((rx + U * 0.02, yy_), txt, font=fmini, fill=colt)
            chip = None
            if i >= t["listo"]:
                yy_ = ry + U * 0.03 + len(pasos) * U * 0.024 + U * 0.012
                d.text((rx, yy_), s.get("listo_txt", "Listo, este es el resultado:"), font=fch, fill=(228, 228, 226, 255))
                chip = [rx, yy_ + U * 0.028, rx + bw_ * 0.34, yy_ + U * 0.068]
                _rr(d, chip, U * 0.008, fill=(44, 44, 45, 255), outline=(70, 70, 72, 255))
                _rr(d, [chip[0] + U * 0.008, chip[1] + U * 0.008, chip[0] + U * 0.036, chip[3] - U * 0.008], U * 0.004, fill=(70, 110, 90, 255))
                d.text((chip[0] + U * 0.046, chip[1] + U * 0.006), s.get("archivo", "zoom-infinito.mp4"), font=fmini, fill=(228, 228, 226, 255))
                d.text((chip[0] + U * 0.046, chip[1] + U * 0.021), s.get("archivo_sub", "Video · 4 s"), font=_pil_font("Inter-var.ttf", int(U * 0.009)), fill=(140, 140, 140, 255))
            # caja «Responder…» abajo
            _rr(d, [bx[0] + bw_ * 0.12, bx[3] - U * 0.06, bx[2] - bw_ * 0.12, bx[3] - U * 0.022], U * 0.01, fill=(40, 40, 41, 255), outline=(62, 62, 64, 255))
            d.text((bx[0] + bw_ * 0.12 + U * 0.014, bx[3] - U * 0.05), "Responder…", font=fmini, fill=(120, 120, 122, 255))
            if chip:
                qq = _ease_io((i - t["listo"]) / 9.0)
                cur = [0.66 + ((chip[0] + chip[2]) / 2 / VW - 0.66) * qq, 0.55 + ((chip[1] + chip[3]) / 2 / VH + 0.012 - 0.55) * qq]
            else:
                cur = [0.66, 0.55]
    # ---------------- explorador de archivos
    ex = s.get("caja_explorador", [0.02, 0.2, 0.5, 0.56])
    if t["explorador"] <= i < t["adjuntos"] + 4:
        q = _ease_out((i - t["explorador"] + 1) / 6.0) * (1 - min(max((i - t["adjuntos"] + 2) / 5.0, 0), 1))
        e = 0.94 + 0.06 * q
        mx, my = (ex[0] + ex[2]) / 2, (ex[1] + ex[3]) / 2
        bxe = [VW * (mx + (ex[0] - mx) * e), VH * (my + (ex[1] - my) * e), VW * (mx + (ex[2] - mx) * e), VH * (my + (ex[3] - my) * e)]
        al = int(255 * q)
        _rr(d, bxe, U * 0.012, fill=(34, 34, 36, al), outline=(74, 74, 76, al), width=2)
        if q > 0.6:
            _ventana(d, bxe, s.get("carpeta", "clips para el video"), U, fondo=(34, 34, 36, 255))
            fmini = _pil_font("Inter-var.ttf", int(U * 0.0105))
            sbw = (bxe[2] - bxe[0]) * 0.24
            d.rectangle([bxe[0] + 2, bxe[1] + U * 0.032, bxe[0] + sbw, bxe[3] - 3], fill=(28, 28, 30, 255))
            for j, tt in enumerate(s.get("lateral", ["Recientes", "Escritorio", "Documentos", "Descargas", "Videos", "Imágenes", "Proyectos"])):
                d.text((bxe[0] + U * 0.014, bxe[1] + U * 0.045 + j * U * 0.022), tt, font=fmini, fill=(170, 170, 170, 255))
            lx = bxe[0] + sbw + U * 0.012
            d.text((lx, bxe[1] + U * 0.04), "Nombre", font=fmini, fill=(130, 130, 130, 255))
            d.text((bxe[2] - U * 0.2, bxe[1] + U * 0.04), "Fecha", font=fmini, fill=(130, 130, 130, 255))
            d.text((bxe[2] - U * 0.075, bxe[1] + U * 0.04), "Tamaño", font=fmini, fill=(130, 130, 130, 255))
            filas = s.get("archivos", ["clip-01-bosque.mp4", "clip-02-costa.mp4", "clip-03-niebla.mp4", "clip-04-sendero.mp4",
                                       "clip-05-rayos.mp4", "clip-06-tronco.mp4", "clip-07-rio.mp4"])
            nsel = int(len(filas) * min(max((i - t["seleccion"][0]) / max(t["seleccion"][1] - t["seleccion"][0], 1), 0), 1) + 0.999) if i >= t["seleccion"][0] else 0
            for j, nm in enumerate(filas):
                yy_ = bxe[1] + U * 0.062 + j * U * 0.0215
                if j < nsel:
                    d.rectangle([bxe[0] + sbw + 2, yy_ - U * 0.003, bxe[2] - 3, yy_ + U * 0.0182], fill=(38, 92, 214, 255))
                elif j % 2 == 0:
                    d.rectangle([bxe[0] + sbw + 2, yy_ - U * 0.003, bxe[2] - 3, yy_ + U * 0.0182], fill=(40, 40, 42, 255))
                d.text((lx + U * 0.012, yy_), nm, font=fmini, fill=(232, 232, 232, 255))
                d.text((bxe[2] - U * 0.2, yy_), f"{9 + j} dic 2026", font=fmini, fill=(170, 170, 170, 255))
                d.text((bxe[2] - U * 0.075, yy_), f"{18 + j * 7} MB", font=fmini, fill=(170, 170, 170, 255))
            fila0 = ((lx + U * 0.1) / VW, (bxe[1] + U * 0.07) / VH)
            filaN = ((lx + U * 0.1) / VW, (bxe[1] + U * 0.07 + (len(filas) - 1) * U * 0.0215) / VH)
            if i < t["seleccion"][0]:
                qq = _ease_io((i - t["explorador"] - 4) / max(t["seleccion"][0] - t["explorador"] - 4, 1))
                cur = [cur[0] + (fila0[0] - cur[0]) * qq, cur[1] + (fila0[1] - cur[1]) * qq]
            elif i < t["arrastre"][0]:
                qq = min((i - t["seleccion"][0]) / max(t["seleccion"][1] - t["seleccion"][0], 1), 1)
                cur = [fila0[0], fila0[1] + (filaN[1] - fila0[1]) * qq]
            else:
                qq = _ease_io((i - t["arrastre"][0]) / max(t["arrastre"][1] - t["arrastre"][0], 1))
                ent = s.get("_entrada", (0.61, 0.38))
                cur = [filaN[0] + (ent[0] - filaN[0]) * qq, filaN[1] + (ent[1] - filaN[1]) * qq]
                adj = s.get("adjuntos", [])
                if adj and i < t["adjuntos"]:    # fantasma del arrastre: miniatura con contador
                    fr, _ = _clip_mem(R, adj[0] if isinstance(adj[0], str) else adj[0]["src"], 320, 240)
                    pegar.append((_cubre(fr[len(fr) // 2], int(U * 0.05), int(U * 0.038)), int(cur[0] * VW + 10), int(cur[1] * VH + 8)))
                    pegar.append(("badge", int(cur[0] * VW + 10 + U * 0.05), int(cur[1] * VH + 8), str(len(adj))))
    arr = np.array(im)[..., ::-1].copy()
    for p in pegar:
        if isinstance(p[0], str):
            cv2.circle(arr, (p[1], p[2]), int(U * 0.009), (60, 60, 235), -1, cv2.LINE_AA)
            cv2.putText(arr, p[3], (p[1] - int(U * 0.004), p[2] + int(U * 0.004)), cv2.FONT_HERSHEY_SIMPLEX, U / 2600, (255, 255, 255), 2, cv2.LINE_AA)
            continue
        th, x, y = p
        h, w = th.shape[:2]
        if 0 <= x and x + w <= VW and 0 <= y and y + h <= VH:
            arr[y:y + h, x:x + w] = th
    # ---------------- ventana de vista previa con el resultado
    if i >= t["vista"] and s.get("vista"):
        v = s["vista"]
        vb = v.get("caja", [0.2, 0.14, 0.57, 0.80])
        q = _ease_out((i - t["vista"] + 1) / 6.0)
        e = 0.9 + 0.1 * q
        mx, my = (vb[0] + vb[2]) / 2, (vb[1] + vb[3]) / 2
        b_ = [int(VW * (mx + (vb[0] - mx) * e)), int(VH * (my + (vb[1] - my) * e)), int(VW * (mx + (vb[2] - mx) * e)), int(VH * (my + (vb[3] - my) * e))]
        cv2.rectangle(arr, (b_[0] - 2, b_[1] - int(U * 0.022)), (b_[2] + 2, b_[3] + 2), (46, 44, 44), -1)
        cv2.rectangle(arr, (b_[0] - 2, b_[1] - int(U * 0.022)), (b_[2] + 2, b_[3] + 2), (84, 82, 82), 2)
        for j, c in enumerate([(86, 95, 255), (46, 189, 255), (63, 201, 39)]):
            cv2.circle(arr, (b_[0] + int(U * 0.012) + j * int(U * 0.014), b_[1] - int(U * 0.011)), int(U * 0.0045), c, -1, cv2.LINE_AA)
        w_, h_ = b_[2] - b_[0], b_[3] - b_[1]
        if v.get("niveles"):
            sub = {"niveles": v["niveles"], "paso_fps": v.get("paso_fps", 12)}
            pv = render_zoom(R, sub, (i - t["vista"]) + v.get("f0", 0), W=max(w_ // 2 * 2, 16), H=max(h_ // 2 * 2, 16))
        else:
            pv = _cubre(_fuente_cuadro(R, v, i - t["vista"]), w_, h_)
        arr[b_[1]:b_[3], b_[0]:b_[2]] = cv2.resize(pv, (w_, h_), interpolation=cv2.INTER_AREA)
        cur = [vb[2] + 0.03, vb[3] - 0.1]
    _cursor(arr, cur[0] * VW, cur[1] * VH, U / 1080 * 1.25)
    # ---------------- cámara
    cam = s.get("camara", [[0, 1.0, 0.5, 0.5]])
    z, ccx, ccy = cam[0][1:4]
    for a, b in zip(cam, cam[1:]):
        if i >= a[0]:
            p = _ease_io((i - a[0]) / max(b[0] - a[0], 1)) if (len(b) < 5 or b[4] != "corte") else float(i >= b[0])
            z, ccx, ccy = a[1] + (b[1] - a[1]) * p, a[2] + (b[2] - a[2]) * p, a[3] + (b[3] - a[3]) * p
    if i >= cam[-1][0]:
        z, ccx, ccy = cam[-1][1:4]
    out = _cubre(arr, W, H, z, ccx, ccy)
    dibuja_bloques(out, s.get("textos"), i, (1.0, 0.5, 0.5), fps)
    return out

# ----------------------------------------------------------------------------- transiciones
def tr_zi_latigo(A, B, i, n, p, seed):
    """Látigo: n cuadros (3) del plano que entra barrido en horizontal, cada vez menos."""
    H, W = B.shape[:2]
    amt = p.get("px", 0.42) * (1 - 0.28 * i / max(n - 1, 1))
    kx = max(3, int(W * amt)) | 1
    sm = cv2.resize(B, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    sm = cv2.blur(sm, (max(3, kx // 4) | 1, 1), borderType=cv2.BORDER_REFLECT_101)
    sm = cv2.blur(sm, (max(3, kx // 10) | 1, 3), borderType=cv2.BORDER_REFLECT_101)
    return cv2.resize(sm, (W, H), interpolation=cv2.INTER_LINEAR)

def tr_zi_bloques(A, B, i, n, p, seed):
    """El plano que entra se asoma por rectángulos grandes que se van sumando (5 cuadros)."""
    H, W = B.shape[:2]
    rng = np.random.default_rng(p.get("seed", 11))
    out = A.copy()
    rects = p.get("rects")
    if rects is None:
        rects = [[0.0, 0.0, 0.36, 0.33], [0.36, 0.0, 0.42, 0.33], [0.78, 0.0, 0.22, 0.6], [0.0, 0.33, 0.33, 0.67],
                 [0.33, 0.6, 0.67, 0.4], [0.33, 0.33, 0.45, 0.27]]
    k = int(math.ceil(len(rects) * (i + 1) / n))
    for (x, y, w, h) in rects[:k]:
        x0, y0, x1, y1 = int(x * W), int(y * H), int(min(x + w, 1) * W), int(min(y + h, 1) * H)
        out[y0:y1, x0:x1] = B[y0:y1, x0:x1]
    return out

def tr_zi_destello(A, B, i, n, p, seed):
    """Destello: A se quema con una fuga de luz de color y aparece B todavía lavado (5 cuadros, corte en `corte`)."""
    H, W = B.shape[:2]
    corte = p.get("corte", 2)
    fu = [0.80, 0.55, 0.42, 0.22, 0.09, 0.04]
    k = fu[min(i, len(fu) - 1)] * p.get("fuerza", 1.0)
    base = A if i < corte else B
    if i >= corte and i < corte + 2:
        base = cv2.GaussianBlur(base, (0, 0), 6 - 3 * (i - corte))
    luz = _c(("luz", W, H, p.get("color", "#d8f0a0")), lambda: _fuga(W, H, p.get("color", "#d8f0a0")))
    return cv2.addWeighted(base, 1 - k * 0.55, luz, k, 0)

def _fuga(W, H, color):
    yy, xx = np.mgrid[0:H // 8, 0:W // 8].astype(np.float32)
    g = np.clip(1.1 - np.hypot((xx - W / 8 * 0.85) / (W / 8), (yy - H / 8 * 0.2) / (H / 8)) * 0.9, 0.35, 1.0)
    c = np.array(PE.hex2bgr(color), np.float32)
    im = (g[..., None] * c[None, None, :] + (1 - g[..., None]) * 250).clip(0, 255).astype(np.uint8)
    return cv2.resize(im, (W, H), interpolation=cv2.INTER_LINEAR)

SHOTS = {"zi_zoom_infinito": zi_zoom_infinito, "zi_mosaico": zi_mosaico, "zi_cabeza": zi_cabeza, "zi_pantalla": zi_pantalla}
GFX = {"zi_bloque": g_zi_bloque}
TRANS = {"zi_latigo": tr_zi_latigo, "zi_bloques": tr_zi_bloques, "zi_destello": tr_zi_destello}
POST = {}
