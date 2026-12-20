#!/usr/bin/env python3
"""Renderiza timeline.json a video (sin audio). El audio lo hace sonido.py y se une con mezclar.py.

Uso: python3 render.py timeline.json salida_video.mp4 [--escala 0.5] [--desde 0 --hasta 99] [--formato 16:9]

Formato: sale del timeline ("salida": ancho/alto); --formato 9:16|16:9|1:1|4:5 lo cambia sin replanificar.
En horizontal los textos se miden contra el lado corto x 16/9 (misma letra que en vertical), el split de
franjas pasa a columnas y el subtítulo baja a y 0.86.

Efectos por plano (fx_entrada del plano que entra):
  flash_blanco     2 cuadros: blanco 100 % y 50 % sobre el plano nuevo
  flash_invertido  2-3 cuadros en negativo B/N al entrar (en el golpe)
  silueta          los 3 últimos cuadros del plano que SALE: el sujeto se llena de blanco con glow
  barrido          whip: 3 cuadros de salida y 4 de entrada con desplazamiento + blur direccional
  estrobo          alterna normal/negativo cada cuadro durante 6 cuadros
Planos: vel (cámara lenta <1), ramp [v0, v1, v2] (speed ramp), blur (motion blur por mezcla de cuadros),
split {n, desfase, modo: franjas|tira}, match (corte de movimiento: el encuadre sigue al sujeto).
"""
import sys, os, json, argparse, subprocess
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comun import leer_tramo, texto_rgba, pegar_rgba, hex2bgr, mascara_persona, movimiento, fila_en, tam_formato, unidad

ap = argparse.ArgumentParser()
ap.add_argument("timeline"); ap.add_argument("salida")
ap.add_argument("--escala", type=float, default=1.0)
ap.add_argument("--desde", type=float, default=0.0); ap.add_argument("--hasta", type=float, default=1e9)
ap.add_argument("--crf", default="20")
ap.add_argument("--formato", default=None, help="9:16 | 16:9 | 1:1 | 4:5 | ANCHOxALTO; por defecto el del timeline")
A = ap.parse_args()
T = json.load(open(A.timeline))
if A.formato:
    T["salida"]["ancho"], T["salida"]["alto"] = tam_formato(A.formato)
W = int(T["salida"]["ancho"] * A.escala) // 2 * 2; H = int(T["salida"]["alto"] * A.escala) // 2 * 2
U = unidad(W, H)          # base de tamaños de texto (= H en vertical)
HORIZ = W > H * 1.2
FPS = T["salida"]["fps"]; DUR = T["salida"]["dur"]
E = {"grade": "oscuro_acento", "acento_modo": "conservar", "negro": 0.06, "gamma": 1.1, "contraste": 1.2, "saturacion": 0.25,
     "grano": 0.05, "vineta": 0.45, "letterbox": 0.0, "tinte_sombras": "#0B1A1E", "luz_lateral": 0.55}
E.update(T.get("estilo", {}))
M = T.get("marca", {}); ACENTO = M.get("acento", "#E3131B"); AC = hex2bgr(ACENTO)
rng = np.random.default_rng(3)


# ------------------------------------------------------------------ color
def grade(img):
    x = img.astype(np.float32) / 255.0
    if E["grade"] == "ninguno":
        return img.astype(np.float32)
    lum = x @ np.array([0.114, 0.587, 0.299], np.float32)
    # curva: negros aplastados + gamma + contraste en S
    def curva(v):
        v = np.clip((v - E["negro"]) / (1 - E["negro"]), 0, 1) ** E["gamma"]
        c = E["contraste"]; return np.clip(0.5 + (v - 0.5) * c, 0, 1)
    modo = E["acento_modo"]
    acc = AC / 255.0
    if modo == "conservar":
        # conserva el tono del acento a saturación completa y apaga el resto
        hsv = cv2.cvtColor((x * 255).astype(np.uint8), cv2.COLOR_BGR2HSV).astype(np.float32)
        hac = cv2.cvtColor(AC.reshape(1, 1, 3).astype(np.uint8), cv2.COLOR_BGR2HSV)[0, 0, 0]
        dh = np.minimum(np.abs(hsv[..., 0] - hac), 180 - np.abs(hsv[..., 0] - hac))
        keep = np.clip(1 - (dh - 8) / 10, 0, 1) * np.clip((hsv[..., 1] - 60) / 60, 0, 1)
        s = E["saturacion"] + (1 - E["saturacion"]) * keep
        gray = lum[..., None]
        y = gray + (x - gray) * s[..., None] * 1.15
        y = curva(y)
        sh = hex2bgr(E["tinte_sombras"]) / 255.0
        y = y + sh * (1 - curva(lum)[..., None]) ** 3 * 0.8
    elif modo == "duotono":
        l = curva(lum)[..., None]
        sh = hex2bgr(E["tinte_sombras"]) / 255.0
        y = np.where(l < 0.5, sh + (acc * 0.85 - sh) * (l / 0.5), acc * 0.85 + (1 - acc * 0.85) * ((l - 0.5) / 0.5))
    else:  # luz_lateral: B/N oscuro con una luz de color del acento entrando de un lado (material B/N o sin acento propio)
        l = curva(lum)
        h_, w_ = l.shape
        lado = E.get("lado_luz", "izq")
        gx = np.linspace(1, 0, w_, dtype=np.float32) if lado == "izq" else np.linspace(0, 1, w_, dtype=np.float32)
        gx = (gx[None, :] ** 2.2) * E["luz_lateral"]
        sh = hex2bgr(E["tinte_sombras"]) / 255.0
        base = l[..., None] * (1 - gx[..., None] * 0.35)             # el lado de la luz pierde un poco de blanco...
        luz = gx[..., None] * acc[None, None, :] * np.clip(l[..., None] * 1.8 - 0.15, 0, 1)  # ...y gana color en medios/altas
        y = base * (1 - gx[..., None] * 0.5) + luz + sh * (1 - l[..., None]) ** 3 * 0.8
    return np.clip(y, 0, 1) * 255.0


_vig = {}
def acabado(img, t):
    if E["vineta"] > 0:
        key = img.shape[:2]
        if key not in _vig:
            yy, xx = np.mgrid[0:key[0], 0:key[1]].astype(np.float32)
            r = np.sqrt(((xx / key[1]) - 0.5) ** 2 + ((yy / key[0]) - 0.5) ** 2 * 0.6) / 0.62
            _vig[key] = (1 - E["vineta"] * np.clip(r, 0, 1) ** 2)[..., None]
        img = img * _vig[key]
    if E["grano"] > 0:
        n = rng.normal(0, 255 * E["grano"], (img.shape[0] // 2, img.shape[1] // 2, 1)).astype(np.float32)
        img = img + cv2.resize(n, (img.shape[1], img.shape[0]))[..., None]
    if E.get("letterbox", 0) > 0:
        b = int(H * E["letterbox"]); img[:b] = 0; img[H - b:] = 0
    return np.clip(img, 0, 255)


# ------------------------------------------------------------------ encuadre
def cubrir(f, sx, zoom=1.0, w=None, h=None):
    w = w or W; h = h or H
    fh, fw = f.shape[:2]
    s = max(w / fw, h / fh) * zoom
    cw, ch = w / s, h / s
    x0 = np.clip(sx * fw - cw / 2, 0, fw - cw); y0 = (fh - ch) / 2
    crop = f[int(y0):int(y0 + ch), int(x0):int(x0 + cw)]
    return cv2.resize(crop, (w, h), interpolation=cv2.INTER_LINEAR)


class Fuente:
    """Buffer de cuadros de un plano con mapeo tiempo de salida -> tiempo de fuente (vel/ramp)."""
    def __init__(self, p):
        self.p = p; d = p["t1"] - p["t0"]
        self.ramp = p.get("ramp"); self.vel = p.get("vel", 1.0)
        self.dsrc = self.src_t(d) + 0.3 + p.get("extender", 0) * (self.vel or 1)
        self.frames, self.fps = leer_tramo(p["src"], p["in"], self.dsrc)

    def velocidad(self, u):
        d = self.p["t1"] - self.p["t0"]
        if not self.ramp:
            return self.vel
        xs = np.linspace(0, d, len(self.ramp)); return float(np.interp(u, xs, self.ramp)) * self.vel

    def src_t(self, u):
        if not self.ramp:
            return u * self.vel
        us = np.linspace(0, u, 24); return float(np.trapezoid([self.velocidad(x) for x in us], us)) if u > 0 else 0.0

    def cuadro(self, u, blur=False):
        s = self.src_t(u); k = s * self.fps
        if blur:
            v = self.velocidad(u); n = 4
            ks = [k + v * self.fps / FPS * i / n for i in range(n)]
            fr = [self.frames[min(len(self.frames) - 1, int(x))].astype(np.float32) for x in ks]
            return (sum(fr) / n).astype(np.uint8)
        return self.frames[min(len(self.frames) - 1, int(round(k)))]


def blur_dir(img, largo, ang=0.0):
    largo = int(max(1, largo)) | 1
    k = np.zeros((largo, largo), np.float32); k[largo // 2, :] = 1.0 / largo
    if ang:
        k = cv2.warpAffine(k, cv2.getRotationMatrix2D((largo / 2, largo / 2), ang, 1), (largo, largo))
        k /= k.sum() + 1e-6
    return cv2.filter2D(img, -1, k)


def imagen_plano(p, F, u, Fpar=None, upar=0.0):
    blur = p.get("blur", False)
    if p.get("split"):
        sp = p["split"]; n = sp.get("n", 3); modo = sp.get("modo", "franjas")
        if modo == "mitades":  # dos mitades verticales; Fpar = plano anterior que sigue corriendo en el otro lado
            out = np.zeros((H, W, 3), np.float32); hb = int(H * sp.get("alto", 1.0)) // 2 * 2; y0 = (H - hb) // 2
            hw = W // 2; c = sp.get("costura", 4)
            lado = sp.get("lado", 1)
            nuevo = grade(cubrir(F.cuadro(u, blur), p["sujeto_x"], p.get("zoom", 1.0), hw, hb))
            viejo = grade(cubrir(Fpar.cuadro(upar, blur), Fpar.p["sujeto_x"], Fpar.p.get("zoom", 1.0), hw, hb)) if Fpar else nuevo
            izq, der = (viejo, nuevo) if lado == 1 else (nuevo, viejo)
            out[y0:y0 + hb, :hw] = izq; out[y0:y0 + hb, hw:hw * 2] = der
            if c:
                out[y0:y0 + hb, hw - c // 2:hw + c // 2] = 0
            return out, None
        if modo == "tira":  # tira de cuadros sobre blanco (paneles 16:9 en fila)
            out = np.full((H, W, 3), 245, np.float32)
            pw = int(W * 0.92 / n) - 8; ph = int(pw * 9 / 16) * 2
            for i in range(n):
                f = F.cuadro(max(0, u - i * sp.get("desfase", 0.12)), blur)
                tile = grade(cubrir(f, p["sujeto_x"], 1.0, pw, ph))
                x = int(W * 0.04) + i * (pw + 8); y = H // 2 - ph // 2
                out[y:y + ph, x:x + pw] = tile
            return out, None
        if HORIZ:  # en horizontal las franjas van lado a lado (columnas) con la línea de acento vertical
            out = np.zeros((H, W, 3), np.float32); bw = W // n; g = max(4, W // 300)
            for i in range(n):
                f = F.cuadro(max(0, u - i * sp.get("desfase", 0.12)), blur)
                out[:, i * bw:i * bw + bw - g] = grade(cubrir(f, p["sujeto_x"], 1.0, bw - g, H))
                if i < n - 1:
                    out[:, i * bw + bw - g:i * bw + bw] = AC[None, None, :] if sp.get("linea_acento", True) else 0
            return out, None
        out = np.zeros((H, W, 3), np.float32); bh = H // n; g = max(4, H // 300)
        for i in range(n):
            f = F.cuadro(max(0, u - i * sp.get("desfase", 0.12)), blur)
            tile = grade(cubrir(f, p["sujeto_x"], 1.0, W, bh - g))
            out[i * bh:i * bh + bh - g] = tile
            if i < n - 1:
                out[i * bh + bh - g:i * bh + bh] = AC[None, None, :] if sp.get("linea_acento", True) else 0
        return out, None
    f = F.cuadro(u, blur)
    raw = cubrir(f, p["sujeto_x"], p.get("zoom", 1.0))
    return grade(raw), raw


# ------------------------------------------------------------------ texto
_tx = {}
_yauto = {}
def tx_img(clave, *a, **k):
    if clave not in _tx:
        _tx[clave] = texto_rgba(*a, **k)
    return _tx[clave]


FIJOS = ("recurrente", "subtitulo")


def textos_en(t, img, raw, mascara_fn, capa="imagen"):
    for tx in T.get("textos", []):
        if not (tx["t0"] <= t < tx["t1"]):
            continue
        if (tx.get("estilo", "recurrente") in FIJOS) != (capa == "fijos"):
            continue
        est = tx.get("estilo", "recurrente"); u = t - tx["t0"]
        col = tx.get("color", "#FFFFFF" if est in ("recurrente", "subtitulo") else ACENTO)
        if est == "recurrente":
            a = tx_img(("r", tx["texto"], H), tx["texto"], "texto", U * tx.get("tam", 0.022), col, ancho_max=W * 0.9)
            pegar_rgba(img, a, W / 2, H * tx.get("y", 0.5))
        elif est == "subtitulo":
            a = tx_img(("s", tx["texto"], H), tx["texto"], "texto_bold", U * tx.get("tam", 0.02), col, ancho_max=W * 0.9)
            pegar_rgba(img, a, W / 2, H * tx.get("y", 0.86 if HORIZ else 0.78))
        elif est == "titulo_detras" and raw is not None:
            a = tx_img(("t", tx["texto"], W), tx["texto"], "titulo", U * tx.get("tam", 0.2) if not HORIZ else min(U * tx.get("tam", 0.2), H * 0.27), col, ancho_max=W * tx.get("ancho", 0.94))
            m = mascara_fn()
            yy = tx.get("y", "auto")
            if yy == "auto":  # busca la altura donde el sujeto tapa ~15 % del título: se lee y queda "detrás"
                if id(tx) not in _yauto:
                    hh, ww = a.shape[:2]; x0 = int(W / 2 - ww / 2); best = None
                    ymin = 0.12 if not HORIZ else max(0.12, hh / 2 / H + 0.05)   # en horizontal la palabra no se sale por arriba
                    for yc in np.linspace(ymin, 0.62, 26):
                        y0 = int(H * yc - hh / 2); band = m[max(0, y0):y0 + hh, max(0, x0):x0 + ww]
                        cov = float((band * (a[:band.shape[0], :band.shape[1], 3] > 0)).sum() / ((a[..., 3] > 0).sum() + 1))
                        sc = abs(cov - tx.get("tapado", 0.15)) + 0.1 * abs(yc - 0.38)
                        best = min(best or (9, yc), (sc, yc))
                    _yauto[id(tx)] = best[1]
                yy = _yauto[id(tx)]
            capa = img.copy(); pegar_rgba(capa, a, W / 2, H * yy)
            if u < 3 / FPS:  # entra con destello
                capa = capa + 80 * (1 - u * FPS / 3)
            m = m[..., None]
            img[:] = capa * (1 - m) + img * m
        elif est == "golpe":  # una palabra por golpe/segmento
            pal = tx["texto"].split("|"); seg = (tx["t1"] - tx["t0"]) / len(pal); k = min(len(pal) - 1, int(u / seg))
            uu = u - k * seg; esc = 1.0 + 0.18 * max(0, 1 - uu * FPS / 3)
            a = tx_img(("g", pal[k], H), pal[k], "titulo", U * tx.get("tam", 0.11), col, ancho_max=W * 0.9)
            if esc != 1.0:
                a = cv2.resize(a, (int(a.shape[1] * esc), int(a.shape[0] * esc)))
            pegar_rgba(img, a, W / 2, H * tx.get("y", 0.5))
    return img


def tarjetas(p, t):
    img = np.zeros((H, W, 3), np.float32)
    tj = p.get("tarjetas") or []
    if not tj:
        return img
    d = (p["t1"] - p["t0"]) / len(tj); k = min(len(tj) - 1, int((t - p["t0"]) / d))
    c = tj[k]
    if isinstance(c, str):
        c = {"texto": c}
    tam = c.get("tam", E.get("tagline_tam", 0.045))
    col = c.get("color", ACENTO)
    a = tx_img(("tj", c["texto"], tam, col), c["texto"], c.get("fuente", "titulo"), U * tam, col, ancho_max=W * 0.86, tracking=c.get("tracking", 0.02))
    pegar_rgba(img, a, W / 2, H * c.get("y", 0.5))
    return img


# ------------------------------------------------------------------ main loop
def main():
    planos = T["planos"]
    t_ini, t_fin = max(0, A.desde), min(DUR, A.hasta)
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-c:v", "libx264", "-preset", "veryfast", "-crf", A.crf, "-pix_fmt", "yuv420p", "-an", A.salida]
    pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    nf = int(round((t_fin - t_ini) * FPS))
    fuentes = {}
    for fi in range(nf):
        t = t_ini + (fi + 0.5) / FPS
        k = next((i for i, p in enumerate(planos) if p["t0"] <= t < p["t1"]), len(planos) - 1)
        p = planos[k]; u = t - p["t0"]; resto = p["t1"] - t
        nxt = planos[k + 1] if k + 1 < len(planos) else None
        for kk in list(fuentes):
            if kk < k - 1:
                del fuentes[kk]
        raw = None
        if p["tipo"] == "clip":
            if k not in fuentes:
                fuentes[k] = Fuente(p)
            Fpar, upar = None, 0.0
            if p.get("split", {}).get("modo") == "mitades" and k > 0 and planos[k - 1]["tipo"] == "clip":
                if k - 1 not in fuentes:
                    fuentes[k - 1] = Fuente(planos[k - 1])
                Fpar, upar = fuentes[k - 1], t - planos[k - 1]["t0"]
            img, raw = imagen_plano(p, fuentes[k], u, Fpar, upar)
        elif p["tipo"] == "tagline":
            img = tarjetas(p, t)
        else:
            img = np.zeros((H, W, 3), np.float32)
        _m = {}
        def mascara():
            if "m" not in _m:
                _m["m"] = mascara_persona(raw.astype(np.uint8)) if raw is not None else np.zeros((H, W), np.float32)
            return _m["m"]
        if p.get("fondo_estrobo") and raw is not None and int(u * FPS) % 4 < 2:
            # el fondo parpadea a negativo B/N de alto contraste mientras el sujeto se queda
            m = mascara()[..., None]; l = img @ np.array([0.114, 0.587, 0.299], np.float32)
            bg = np.clip((255 - l - 128) * 1.8 + 128, 0, 255)[..., None].repeat(3, 2)
            img = img * m + bg * (1 - m)
        img = textos_en(t, img, raw, mascara)
        # --- efectos de salida (anticipan el corte)
        if nxt is not None and raw is not None:
            fxn = nxt.get("fx_entrada", [])
            if "silueta" in fxn and resto <= 3.0 / FPS:
                m = mascara(); glow = cv2.GaussianBlur(m, (0, 0), U / 90)[..., None]; m = m[..., None]
                img = img * (1 - np.clip(m + glow * 0.8, 0, 1)) + 255 * np.clip(m + glow * 0.8, 0, 1)
            if "barrido" in fxn and resto <= 3.0 / FPS:
                q = 1 - resto * FPS / 3; img = np.roll(blur_dir(img, 15 + 140 * q), int(-W * 0.25 * q), axis=1)
        # --- efectos de entrada
        fx = p.get("fx_entrada", []); fe = u * FPS
        if "barrido" in fx and fe < 4:
            q = 1 - fe / 4; img = np.roll(blur_dir(img, 15 + 160 * q), int(W * 0.3 * q), axis=1)
        if "flash_invertido" in fx and fe < 2.5:
            l = img @ np.array([0.114, 0.587, 0.299], np.float32); img = (255 - l)[..., None].repeat(3, 2)
        if "estrobo" in fx and fe < 6 and int(fe) % 2 == 0:
            l = img @ np.array([0.114, 0.587, 0.299], np.float32); img = (255 - l)[..., None].repeat(3, 2)
        if "flash_blanco" in fx and fe < 2:
            a = 1.0 if fe < 1 else 0.5; img = img * (1 - a) + 255 * a
        img = textos_en(t, img, raw, mascara, capa="fijos")  # encima de destellos/barridos: queda nítido y fijo
        img = acabado(img, t)
        pr.stdin.write(img.astype(np.uint8).tobytes())
        if fi % 60 == 0:
            print(f"  {t:6.2f}/{t_fin:.2f} s", flush=True)
    pr.stdin.close(); pr.wait()
    print("video:", A.salida)


main()
