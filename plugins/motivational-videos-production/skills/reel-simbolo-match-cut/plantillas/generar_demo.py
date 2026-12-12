#!/usr/bin/env python3
"""Material de demostración 100 % generado por código (CC0) para la plantilla de match cut:

  hilo/hilo_XX.png     paisajes/texturas con un hilo rojo que los cruza a altura y ángulo aleatorios
  circulos/c_XX.png    formas circulares de la naturaleza (anillos, onda, naranja, luna, cebolla, flor, sol, planeta)
                       en posición y tamaño aleatorios (la plantilla las alinea)
  taza/taza.png        taza cenital vacía (café) sobre mantel de cuadros
  logo.png             logotipo inventado (anillo + figura) con alfa
  latte/l_XXX.png      secuencia: el latte art se vierte y termina con la MISMA silueta del logotipo

  python3 generar_demo.py carpeta [--logo mi_logo.png]
Con --logo, la figura interior del latte art se toma del PNG dado (canal alfa) en vez de la figura demo.
"""
import math, os, random, sys
import cv2
import numpy as np

W, H = 1400, 2400
RNG = random.Random(11)


def ruido(h, w, escala, seed):
    r = np.random.default_rng(seed)
    a = r.random((h // escala + 3, w // escala + 3)).astype(np.float32)
    return cv2.resize(a, (w, h), interpolation=cv2.INTER_CUBIC)


def grad(c1, c2, h=H, w=W):
    t = np.linspace(0, 1, h, dtype=np.float32)[:, None, None]
    return (np.array(c1, np.float32) * (1 - t) + np.array(c2, np.float32) * t) * np.ones((1, w, 1), np.float32)


def grano(img, k=6, seed=0):
    return np.clip(img + np.random.default_rng(seed).normal(0, k, img.shape[:2])[..., None], 0, 255)


def bgr(rgb):
    return tuple(int(c) for c in rgb[::-1])


# ---------------------------------------------------------------- fondos para el hilo
def fondo_cielo(s):
    img = grad((120, 160, 210), (235, 200, 170))
    n = ruido(H, W, 120, s)
    img += (n[..., None] - 0.5) * 30
    return img


def fondo_dunas(s):
    img = grad((240, 190, 140), (200, 120, 70))
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    for k in range(5):
        cresta = H * (0.3 + 0.13 * k) + 60 * np.sin(x / (180 + 40 * k) + s + k)
        img[y > cresta] *= 0.93
    return img


def fondo_mar(s):
    img = grad((40, 70, 110), (10, 30, 50))
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    olas = np.sin(x / 23 + y / 9 + s) * np.sin(y / 31) * 12
    img += olas[..., None]
    img[: int(H * 0.35)] = grad((250, 200, 170), (160, 170, 200), int(H * 0.35))
    return img


def fondo_noche(s):
    img = grad((8, 10, 30), (30, 25, 60))
    r = np.random.default_rng(s)
    for _ in range(900):
        x, y = r.integers(0, W), r.integers(0, H)
        img[y, x] = 255 * r.uniform(0.4, 1)
    return cv2.GaussianBlur(img, (0, 0), 0.8)


def fondo_campo(s):
    img = grad((150, 190, 230), (230, 230, 210))
    hz = int(H * 0.42)
    y, x = np.mgrid[0:H - hz, 0:W].astype(np.float32)
    surcos = (np.sin((x - W / 2) / (y + 40) * 60 + s) > 0).astype(np.float32)
    campo = np.stack([60 + 30 * surcos, 120 + 40 * surcos, 50 + 10 * surcos], -1)
    img[hz:] = campo * (0.7 + 0.3 * y[..., None] / (H - hz))
    return img


def fondo_madera(s):
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    v = np.sin((x + 40 * ruido(H, W, 300, s) * 10) / 14) * 0.5 + 0.5
    return np.stack([90 + 60 * v, 55 + 40 * v, 30 + 20 * v], -1)


def fondo_hojas(s):
    img = grad((30, 60, 30), (60, 100, 40))
    r = np.random.default_rng(s)
    for _ in range(140):
        c = (int(r.integers(0, W)), int(r.integers(0, H)))
        ax = (int(r.integers(60, 160)), int(r.integers(25, 60)))
        col = (float(r.uniform(30, 70)), float(r.uniform(90, 160)), float(r.uniform(30, 70)))
        cv2.ellipse(img, c, ax, float(r.uniform(0, 180)), 0, 360, col, -1)
    return cv2.GaussianBlur(img, (0, 0), 2)


def fondo_ciudad(s):
    img = grad((200, 120, 150), (40, 40, 70))
    r = np.random.default_rng(s)
    x = 0
    while x < W:
        w = int(r.integers(80, 220)); h = int(r.integers(int(H * 0.2), int(H * 0.55)))
        cv2.rectangle(img, (x, H - h), (x + w, H), (float(30 + r.integers(0, 30)),) * 3, -1)
        for wy in range(H - h + 30, H, 60):
            for wx in range(x + 15, x + w - 15, 40):
                if r.random() < 0.4:
                    cv2.rectangle(img, (wx, wy), (wx + 14, wy + 22), (120, 200, 240), -1)
        x += w + 10
    return img


def hilo(img, s):
    r = random.Random(s)
    y0 = H * r.uniform(0.38, 0.62)
    ang = math.radians(r.uniform(-4, 4))
    pts = []
    for x in range(-20, W + 21, 10):
        caida = 18 * math.sin(math.pi * x / W) * r.uniform(0.3, 1.0)
        pts.append((x, y0 + (x - W / 2) * math.tan(ang) + caida + 2.5 * math.sin(x / 37)))
    pts = np.array(pts, np.int32)
    sombra = img.copy()
    cv2.polylines(sombra, [pts + [6, 10]], False, (0, 0, 0), 14, cv2.LINE_AA)
    img = img * 0.75 + cv2.GaussianBlur(sombra, (0, 0), 6) * 0.25
    cv2.polylines(img, [pts], False, (30, 25, 200), 13, cv2.LINE_AA)  # BGR rojo
    cv2.polylines(img, [pts - [0, 3]], False, (80, 80, 235), 4, cv2.LINE_AA)
    return img


# ---------------------------------------------------------------- formas circulares
def lienzo_circulo(fondo_rgb, seed):
    r = random.Random(seed)
    img = grad(fondo_rgb, tuple(c * 0.8 for c in fondo_rgb))[..., ::-1].copy()
    cx, cy = W / 2 + r.uniform(-140, 140), H / 2 + r.uniform(-260, 260)
    rad = r.uniform(270, 370)
    return img, int(cx), int(cy), int(rad)


def c_anillos(s):
    img, cx, cy, R = lienzo_circulo((235, 228, 214), s)
    for k in range(int(R), 0, -7):
        t = k / R
        col = (70 + 60 * t, 120 + 60 * t, 170 + 50 * t) if (k // 7) % 2 else (40 + 40 * t, 80 + 50 * t, 130 + 50 * t)
        cv2.circle(img, (cx, cy), k + int(3 * math.sin(k)), col, -1, cv2.LINE_AA)
    cv2.circle(img, (cx, cy), R, (30, 50, 80), 18, cv2.LINE_AA)
    return img


def c_naranja(s):
    img, cx, cy, R = lienzo_circulo((240, 236, 228), s)
    cv2.circle(img, (cx, cy), R, (20, 120, 240), -1, cv2.LINE_AA)
    cv2.circle(img, (cx, cy), int(R * 0.93), (170, 220, 250), -1, cv2.LINE_AA)
    for k in range(11):
        a0 = k * 360 / 11
        cv2.ellipse(img, (cx, cy), (int(R * 0.86), int(R * 0.86)), 0, a0 + 2, a0 + 360 / 11 - 2, (40, 140, 245), -1, cv2.LINE_AA)
    cv2.circle(img, (cx, cy), int(R * 0.08), (170, 220, 250), -1, cv2.LINE_AA)
    return img


def c_luna(s):
    img, cx, cy, R = lienzo_circulo((12, 14, 28), s)
    m = np.zeros(img.shape[:2], np.float32)
    cv2.circle(m, (cx, cy), R, 1, -1, cv2.LINE_AA)
    n = ruido(H, W, 40, s)
    for k in range(25):
        rr = random.Random(s * 100 + k)
        cv2.circle(n, (int(cx + rr.uniform(-R, R) * 0.7), int(cy + rr.uniform(-R, R) * 0.7)), int(rr.uniform(15, 70)), 0.2, -1)
    lun = (150 + 90 * n)[..., None] * np.array([0.95, 0.97, 1.0])
    img = img * (1 - m[..., None]) + lun * m[..., None]
    return img


def c_cebolla(s):
    img, cx, cy, R = lienzo_circulo((228, 220, 200), s)
    for k in range(R, 0, -24):
        cv2.circle(img, (cx, cy), k, (150, 60, 140), -1, cv2.LINE_AA)
        cv2.circle(img, (cx, cy), k - 6, (230, 210, 240), -1, cv2.LINE_AA)
    return img


def c_flor(s):
    img, cx, cy, R = lienzo_circulo((60, 90, 50), s)
    for k in range(16):
        a = k * 2 * math.pi / 16
        c = (int(cx + R * 0.5 * math.cos(a)), int(cy + R * 0.5 * math.sin(a)))
        cv2.ellipse(img, c, (int(R * 0.5), int(R * 0.17)), math.degrees(a), 0, 360, (210, 220, 245), -1, cv2.LINE_AA)
    cv2.circle(img, (cx, cy), int(R * 0.28), (30, 170, 230), -1, cv2.LINE_AA)
    return img


def c_sol(s):
    img, cx, cy, R = lienzo_circulo((90, 150, 250), s)
    img = grad((255, 160, 90), (120, 60, 90))[..., ::-1].copy()
    cv2.circle(img, (cx, cy), int(R * 1.25), (120, 200, 255), -1, cv2.LINE_AA)
    img = cv2.GaussianBlur(img, (0, 0), 40)
    cv2.circle(img, (cx, cy), R, (170, 235, 255), -1, cv2.LINE_AA)
    return img


def c_planeta(s):
    img, cx, cy, R = lienzo_circulo((5, 8, 15), s)
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt((x - cx) ** 2 + (y - cy) ** 2)
    m = np.clip(R - d, 0, 1)
    bandas = 0.5 + 0.5 * np.sin((y - cy) / 25 + 3 * ruido(H, W, 200, s))
    luz = np.clip(1.2 - ((x - cx + R * 0.5) ** 2 + (y - cy + R * 0.5) ** 2) / (2.2 * R * R), 0.15, 1)
    pl = np.stack([120 + 60 * bandas, 150 + 50 * bandas, 200 + 40 * bandas], -1) * luz[..., None]
    return img * (1 - m[..., None]) + pl * m[..., None]


def c_onda(s):  # textura a cuadro completo: ondas concéntricas en agua (método «circulo»)
    r = random.Random(s)
    cx, cy = W / 2 + r.uniform(-140, 140), H / 2 + r.uniform(-260, 260)
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt((x - cx) ** 2 + (y - cy) ** 2)
    R = r.uniform(270, 370)
    v = np.sin(d / 18) * np.exp(-np.abs(d - R) / 260) * 0.5 + 0.5
    img = np.stack([90 + 60 * v, 70 + 50 * v, 20 + 30 * v], -1)
    borde = np.exp(-((d - R) ** 2) / (2 * 9 ** 2))
    img += borde[..., None] * 90
    return img


# ---------------------------------------------------------------- taza, logo y latte
def mantel():
    y, x = np.mgrid[0:H, 0:W]
    a = ((x // 90) % 2).astype(np.float32); b = ((y // 90) % 2).astype(np.float32)
    v = (a + b) / 2
    img = np.stack([215 - 50 * v, 222 - 45 * v, 228 - 40 * v], -1).astype(np.float32)  # BGR beige
    return grano(img, 5, 3)


def figura_demo(n):
    """Figura interior demo: hoja/corazón apuntado (silueta) en lienzo n×n, uint8."""
    m = np.zeros((n, n), np.uint8)
    pts = []
    for k in range(200):
        t = k / 199 * 2 * math.pi
        x = 16 * math.sin(t) ** 3
        y = -(13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))
        pts.append((n / 2 + x * n / 40, n / 2 + y * n / 40 - n * 0.02))
    cv2.fillPoly(m, [np.array(pts, np.int32)], 255, cv2.LINE_AA)
    return m


def logo(ruta, n=1200, figura=None, color=(244, 238, 226)):
    """Anillo + figura interior; RGBA."""
    img = np.zeros((n, n, 4), np.uint8)
    cv2.circle(img, (n // 2, n // 2), int(n * 0.47), bgr(color) + (255,), int(n * 0.035), cv2.LINE_AA)
    f = figura if figura is not None else figura_demo(n)
    f = cv2.resize(f, (n, n))
    k = int(n * 0.55)
    fs = cv2.resize(f, (k, k))
    o = (n - k) // 2
    sub = img[o:o + k, o:o + k]
    a = fs.astype(np.float32) / 255
    for c in range(3):
        sub[..., c] = (sub[..., c] * (1 - a) + bgr(color)[c] * a).astype(np.uint8)
    sub[..., 3] = np.maximum(sub[..., 3], fs)
    cv2.imwrite(ruta, img)
    return f


def taza_y_latte(carpeta, figura, nframes=72):
    cx, cy, R = W // 2 + 60, H // 2 - 120, 330  # descentrada a propósito
    base = mantel()
    sombra = np.zeros(base.shape[:2], np.float32)
    cv2.circle(sombra, (cx + 30, cy + 45), int(R * 1.12), 1, -1)
    sombra = cv2.GaussianBlur(sombra, (0, 0), 30)
    base *= (1 - 0.35 * sombra[..., None])
    cv2.ellipse(base, (cx + int(R * 1.15), cy + 10), (int(R * 0.35), int(R * 0.14)), 0, 0, 360, (225, 232, 238), 38, cv2.LINE_AA)  # asa
    cv2.circle(base, (cx, cy), int(R * 1.1), (232, 238, 242), -1, cv2.LINE_AA)  # borde
    cv2.circle(base, (cx, cy), int(R * 1.1), (200, 205, 210), 3, cv2.LINE_AA)
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt((x - cx) ** 2 + (y - cy) ** 2)
    cafe_m = np.clip(R - d, 0, 1)[..., None]
    cafe = np.stack([40 + 30 * (d / R), 80 + 40 * (d / R), 130 + 50 * (d / R)], -1)  # crema ámbar (BGR)
    cafe = grano(cafe, 4, 9)
    vacia = base * (1 - cafe_m) + cafe * cafe_m
    os.makedirs(os.path.join(carpeta, "taza"), exist_ok=True)
    cv2.imwrite(os.path.join(carpeta, "taza", "taza.png"), vacia.astype(np.uint8))
    # el hilo llega desde la izquierda y abraza el borde de la taza (remate del hilo en un objeto)
    th = vacia.copy()
    pts = np.array([(x, cy + 6 * math.sin(x / 41)) for x in range(-20, cx - int(R * 1.1), 8)], np.int32)
    cv2.polylines(th, [pts + [5, 9]], False, (60, 70, 80), 14, cv2.LINE_AA)
    cv2.polylines(th, [pts], False, (30, 25, 200), 13, cv2.LINE_AA)
    cv2.circle(th, (cx, cy), int(R * 1.1) + 4, (30, 25, 200), 13, cv2.LINE_AA)
    cv2.circle(th, (cx, cy), int(R * 1.1) + 1, (80, 80, 235), 4, cv2.LINE_AA)
    cv2.imwrite(os.path.join(carpeta, "taza", "taza_hilo.png"), th.astype(np.uint8))
    # latte: mancha blanca que crece (0–45 %), luego la figura aparece desde el centro hacia afuera
    # la figura ocupa respecto al círculo de café la MISMA fracción que en el logotipo respecto a su anillo
    # (logo: figura 0.55 n / diámetro exterior del anillo 0.975 n = 0.564) -> el match cut cae exacto
    k = int(2 * R * 0.564)
    fig = cv2.resize(figura, (k, k)).astype(np.float32) / 255
    fullfig = np.zeros(base.shape[:2], np.float32)
    fullfig[cy - k // 2:cy - k // 2 + k, cx - k // 2:cx - k // 2 + k] = fig
    espuma_tex = 0.92 + 0.08 * ruido(H, W, 25, 4)
    os.makedirs(os.path.join(carpeta, "latte"), exist_ok=True)
    for i in range(nframes):
        p = i / (nframes - 1)
        if p < 0.45:  # vertido: círculo de espuma crece con borde irregular
            rr = R * 0.75 * (p / 0.45) ** 0.7
            ang = np.arctan2(y - cy, x - cx)
            borde = rr * (1 + 0.06 * np.sin(ang * 5 + p * 9))
            m = np.clip((borde - d) / 6, 0, 1) * 0.9
            m = m * (1 - np.clip((d - R * 0.4) / (R * 0.6), 0, 1) * 0.6)
        else:  # dibujo: la espuma se contrae hacia la figura
            q = (p - 0.45) / 0.55
            q = 1 - (1 - q) ** 2
            disco = np.clip((R * 0.75 - d) / 6, 0, 1) * 0.9
            m = disco * (1 - q) + cv2.GaussianBlur(fullfig, (0, 0), 3 + 8 * (1 - q)) * q
        m = np.clip(m, 0, 1)[..., None] * cafe_m
        espuma = np.array([215, 236, 248], np.float32) * espuma_tex[..., None]
        fr = vacia * (1 - m) + espuma * m
        cv2.imwrite(os.path.join(carpeta, "latte", f"l_{i:03d}.png"), fr.astype(np.uint8))


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "material"
    os.makedirs(os.path.join(out, "hilo"), exist_ok=True)
    os.makedirs(os.path.join(out, "circulos"), exist_ok=True)
    fondos = [fondo_cielo, fondo_dunas, fondo_mar, fondo_noche, fondo_campo, fondo_madera, fondo_hojas, fondo_ciudad]
    for i in range(12):
        f = fondos[i % len(fondos)]
        img = grano(f(i)[..., ::-1].copy(), 5, i)
        img = hilo(img, i)
        cv2.imwrite(os.path.join(out, "hilo", f"hilo_{i:02d}.png"), np.clip(img, 0, 255).astype(np.uint8))
    formas = [c_anillos, c_onda, c_naranja, c_luna, c_cebolla, c_flor, c_sol, c_planeta, c_anillos, c_naranja]
    for i, f in enumerate(formas):
        img = grano(f(100 + i), 5, 50 + i)
        cv2.imwrite(os.path.join(out, "circulos", f"c_{i:02d}.png"), np.clip(img, 0, 255).astype(np.uint8))
    fig = None
    if "--logo" in sys.argv:
        lg = cv2.imread(sys.argv[sys.argv.index("--logo") + 1], cv2.IMREAD_UNCHANGED)
        fig = lg[..., 3]
    fig = logo(os.path.join(out, "logo.png"), figura=fig)
    taza_y_latte(out, fig)
    print("listo:", out)
