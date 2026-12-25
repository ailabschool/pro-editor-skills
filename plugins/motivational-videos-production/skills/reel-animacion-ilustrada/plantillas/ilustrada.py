#!/usr/bin/env python3
"""Motor de animación ilustrada 2D por código (reel vertical 9:16 u horizontal 16:9).

Uso:
  python3 ilustrada.py escena.json salida_video.mp4 [--escala 0.5] [--desde 0 --hasta 99] [--cuadro T img.jpg]
                       [--formato 9:16|16:9|1:1|4:5|ANCHOxALTO]

Formato: "W"/"H" de la escena, o "formato": "16:9", o --formato (que manda). Posiciones y personajes van en
fracción del cuadro; el texto se mide contra el alto en vertical y contra el lado corto x 16/9 en horizontal
(misma letra en los dos) y se encoge si una línea no cabe en el 92 % del ancho. Un texto o bloque puede traer
"horizontal": {"y": ..., "tam": ...}: valores que sustituyen a los suyos solo en cuadro apaisado.

Lee una escena JSON (ver escena_ejemplo.json) y escribe un MP4 SOLO VIDEO (sin audio).
El audio y la mezcla final los hace scripts/render.sh.

Bloques (lista "bloques", cada uno con t0/t1 en segundos):
  boceto_a_oleo : el paisaje objetivo se dibuja a lápiz, se lava en manchas y se pinta con
                  pinceladas de grueso a fino; al final se ilumina el empaste (óleo pesado).
  colina_nocturna: personaje luminoso que sube por un camino (usa el mismo paisaje como fondo).
  doodle_loop   : personaje doodle con contorno y relleno plano haciendo una acción en ciclo.
Capas globales: "textos" (manuscrito que se escribe o subtítulo fijo), papel/grano, viñeta.

Todo se dibuja con numpy + OpenCV + Pillow. Las poses se calculan con el reloj de dibujo
(draw_fps, 12 por defecto): el cuadro se repite entre dibujos, como animación a dos/tres.
"""
import json, math, os, subprocess, sys
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont

AQUI = os.path.dirname(os.path.abspath(__file__))
FUENTES = os.path.join(AQUI, "..", "assets", "fuentes")


# ----------------------------------------------------------------------------- utilidades
def hexrgb(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)], np.float32)


def ease(x, k="io"):
    x = min(1.0, max(0.0, x))
    if k == "in":
        return x * x
    if k == "out":
        return 1 - (1 - x) ** 2
    return x * x * (3 - 2 * x)


def ruido(h, w, escala, semilla, octavas=4):
    """Ruido de valor suave en [0,1] (rejillas aleatorias reescaladas)."""
    r = np.random.default_rng(semilla)
    acc = np.zeros((h, w), np.float32)
    amp, tot = 1.0, 0.0
    for o in range(octavas):
        gh, gw = max(2, int(h / escala * 2 ** o)), max(2, int(w / escala * 2 ** o))
        g = r.random((gh, gw)).astype(np.float32)
        acc += amp * cv2.resize(g, (w, h), interpolation=cv2.INTER_CUBIC)
        tot += amp
        amp *= 0.5
    acc /= tot
    return np.clip((acc - acc.min()) / (acc.max() - acc.min() + 1e-6), 0, 1)


FORMATOS = {"9:16": (1080, 1920), "16:9": (1920, 1080), "1:1": (1080, 1080), "4:5": (1080, 1350)}


def tam_formato(f):
    if f in FORMATOS:
        return FORMATOS[f]
    a, b = f.lower().split("x")
    return int(a), int(b)


def unidad(W, H):
    """Base del tamaño de texto: el alto en vertical; en horizontal, lado corto x 16/9."""
    return H if H > W else min(W, H) * 16 / 9


def fuente(nombre, px):
    cand = [os.path.join(FUENTES, nombre), nombre,
            f"/usr/share/fonts/truetype/google-fonts/{nombre}"]
    for c in cand:
        if os.path.exists(c):
            return ImageFont.truetype(c, int(px))
    return ImageFont.truetype(os.path.join(FUENTES, "Caveat.ttf"), int(px))


def tambalear(pts, amp, semilla, suave=3):
    """Desplaza vértices con ruido suave: el 'hervor' de la línea dibujada a mano."""
    pts = np.asarray(pts, np.float32)
    if amp <= 0 or len(pts) < 2:
        return pts
    r = np.random.default_rng(semilla)
    d = r.normal(0, 1, pts.shape).astype(np.float32)
    if len(pts) > suave * 2:
        k = np.ones(suave) / suave
        d = np.stack([np.convolve(d[:, i], k, mode="same") for i in (0, 1)], 1)
    return pts + d * amp


def linea_tinta(img, pts, grosor, color, semilla=0, amp=0.0, aa=True):
    """Trazo de tinta con grosor variable (presión) y tambaleo. img: float32 HxWx3 o HxW."""
    p = tambalear(pts, amp, semilla)
    r = np.random.default_rng(semilla + 7)
    col = tuple(float(c) for c in np.atleast_1d(color))
    if img.ndim == 2:
        col = float(np.atleast_1d(color)[0])
    for i in range(len(p) - 1):
        g = max(1, int(round(grosor * (0.75 + 0.5 * r.random()))))
        a = tuple(int(round(v)) for v in p[i]); b = tuple(int(round(v)) for v in p[i + 1])
        cv2.line(img, a, b, col, g, cv2.LINE_AA if aa else cv2.LINE_8)


def papel(h, w, semilla, color="#F3EBDD"):
    base = hexrgb(color)[None, None, :] * np.ones((h, w, 3), np.float32)
    n = ruido(h, w, 6, semilla, 3)[..., None]
    fib = ruido(h, w, 60, semilla + 1, 2)[..., None]
    return np.clip(base * (0.93 + 0.07 * n) * (0.97 + 0.03 * fib), 0, 1)


def grano(h, w, semilla, fuerza):
    r = np.random.default_rng(semilla)
    g = r.normal(0, 1, (h // 2, w // 2)).astype(np.float32)
    g = cv2.resize(g, (w, h), interpolation=cv2.INTER_LINEAR)
    return g[..., None] * fuerza


def vineta(h, w, fuerza):
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    d = np.sqrt(((x - w / 2) / (w / 2)) ** 2 + ((y - h / 2) / (h / 2)) ** 2)
    return (1 - fuerza * np.clip(d - 0.55, 0, 1) ** 1.5)[..., None]


def suma_brillo(base, capa_mascara, color, sigmas, fuerzas, esc=0.5):
    """Glow aditivo: desenfoca una máscara a media resolución y la suma en color."""
    h, w = capa_mascara.shape
    sm = cv2.resize(capa_mascara, (int(w * esc), int(h * esc)), interpolation=cv2.INTER_AREA)
    tot = np.zeros_like(sm)
    for s, f in zip(sigmas, fuerzas):
        tot += f * cv2.GaussianBlur(sm, (0, 0), max(0.5, s * esc))
    tot = cv2.resize(tot, (w, h), interpolation=cv2.INTER_LINEAR)
    return base + tot[..., None] * hexrgb(color)[None, None, :]


def pantalla(a, b):
    return 1 - (1 - a) * (1 - b)


# ----------------------------------------------------------------------------- paisaje objetivo
class Paisaje:
    """Paisaje nocturno procedural: cielo, luna, colinas, camino y árbol solitario en la cima.
    Devuelve una imagen 'pintable' (objetivo del óleo) y el camino en coordenadas de pantalla."""

    def __init__(self, cfg, W, H):
        self.W, self.H, self.cfg = W, H, cfg
        s = cfg.get("semilla", 3)
        r = np.random.default_rng(s)
        pal = cfg.get("paleta", {})
        self.c_cielo_alto = hexrgb(pal.get("cielo_alto", "#0B1030"))
        self.c_cielo_bajo = hexrgb(pal.get("cielo_bajo", "#3A3F86"))
        self.c_colina_lejos = hexrgb(pal.get("colina_lejos", "#1E2559"))
        self.c_colina = hexrgb(pal.get("colina", "#121A3F"))
        self.c_camino = hexrgb(pal.get("camino", "#5A5FA0"))
        self.c_luna = hexrgb(pal.get("luna", "#F6E7B8"))
        # colina principal: sube de abajo-izquierda a la cima arriba-derecha
        cima = cfg.get("cima", [0.70, 0.40])
        self.cima = (cima[0] * W, cima[1] * H)
        xs = np.linspace(-0.05 * W, 1.05 * W, 60)
        cx, cy = self.cima
        ys = cy + (H * 0.55) * (np.abs(xs - cx) / W) ** 1.35 * np.where(xs < cx, 1.0, 1.6)
        self.perfil = np.stack([xs, ys], 1)
        # camino serpenteante desde abajo-izquierda hasta la cima
        t = np.linspace(0, 1, 80)
        px = 0.12 * W + (cx - 0.12 * W) * t + 0.10 * W * np.sin(t * math.pi * 2.2) * (1 - t)
        py = 0.97 * H + (cy - 0.97 * H) * (t ** 0.9)
        self.camino = np.stack([px, py], 1)
        self.estrellas = np.stack([r.random(260) * W, (r.random(260) ** 1.6) * H * 0.62,
                                   r.random(260)], 1)
        luna = cfg.get("luna", [0.26, 0.17, 0.055])
        self.luna = (luna[0] * W, luna[1] * H, luna[2] * W)
        # las estrellas viven en el cielo: ninguna sobre las colinas, el árbol ni la luna
        tapa = np.maximum(*self.mascaras())
        for dx, dy, rr in ((0.05, -0.133, 0.055), (0.02, -0.107, 0.045), (0.08, -0.110, 0.045), (0.05, -0.05, 0.03)):
            cv2.circle(tapa, (int(cx + min(W, H) * dx), int(cy + min(W, H) * dy)), int(min(W, H) * rr), 1.0, -1)
        cv2.circle(tapa, (int(self.luna[0]), int(self.luna[1])), int(self.luna[2] * 1.3), 1.0, -1)
        e = self.estrellas
        self.estrellas = e[tapa[np.clip(e[:, 1].astype(int), 0, H - 1), np.clip(e[:, 0].astype(int), 0, W - 1)] < 0.5]

    def mascaras(self):
        W, H = self.W, self.H
        m = np.zeros((H, W), np.float32)
        poly = np.vstack([self.perfil, [[W * 1.05, H * 1.1], [-0.05 * W, H * 1.1]]]).astype(np.int32)
        cv2.fillPoly(m, [poly], 1.0)
        lejos = np.zeros((H, W), np.float32)
        xs = np.linspace(-0.05 * W, 1.05 * W, 40)
        ys = H * 0.50 + H * 0.05 * np.sin(xs / W * 5.3 + 1.2) + H * 0.03 * np.sin(xs / W * 13)
        poly2 = np.vstack([np.stack([xs, ys], 1), [[W * 1.05, H * 1.1], [-0.05 * W, H * 1.1]]]).astype(np.int32)
        cv2.fillPoly(lejos, [poly2], 1.0)
        return m, lejos

    def objetivo(self):
        """Imagen final 'pintada' (sin trazos), base del óleo y del fondo."""
        W, H = self.W, self.H
        y = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
        img = self.c_cielo_alto * (1 - y ** 0.8) + self.c_cielo_bajo * (y ** 0.8)
        img = img * np.ones((1, W, 1), np.float32)
        # halo de luna
        lx, ly, lr = self.luna
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        d = np.sqrt((xx - lx) ** 2 + (yy - ly) ** 2)
        img += (np.exp(-(d / (lr * 4.5)) ** 2) * 0.28)[..., None] * self.c_luna
        disco = np.clip((lr - d) / 2.0, 0, 1)[..., None]
        img = img * (1 - disco) + self.c_luna * disco
        # nubes suaves
        n = ruido(H, W, 220, 11, 4)
        nub = np.clip((n - 0.55) * 3, 0, 1) * (1 - y[..., 0] * 1.4).clip(0, 1)
        img = img * (1 - 0.35 * nub[..., None]) + 0.35 * nub[..., None] * (self.c_cielo_bajo * 1.25)
        m, lejos = self.mascaras()
        img = img * (1 - lejos[..., None]) + lejos[..., None] * self.c_colina_lejos
        # colina principal con degradado y textura
        sh = (0.85 + 0.3 * ruido(H, W, 90, 5, 3))[..., None]
        img = img * (1 - m[..., None]) + m[..., None] * self.c_colina * sh
        # camino
        cam = np.zeros((H, W), np.float32)
        for i in range(len(self.camino) - 1):
            g = int(6 + 34 * (1 - i / len(self.camino)))
            cv2.line(cam, tuple(self.camino[i].astype(int)), tuple(self.camino[i + 1].astype(int)), 1.0, g, cv2.LINE_AA)
        cam = cv2.GaussianBlur(cam, (0, 0), 3)
        img = img * (1 - 0.8 * cam[..., None]) + 0.8 * cam[..., None] * self.c_camino
        # árbol solitario en la cima
        cx, cy = self.cima
        arb = np.zeros((H, W), np.float32)
        B = min(W, H)  # el árbol se mide con el lado corto: el mismo árbol, con tronco, en los dos formatos
        cv2.line(arb, (int(cx + B * 0.05), int(cy + 8)), (int(cx + B * 0.05), int(cy - B * 0.107)), 1.0, max(3, round(B / 105)))
        for k, (dx, dy, rr) in enumerate([(0, -0.133, 0.045), (-0.03, -0.107, 0.035), (0.03, -0.110, 0.035)]):
            cv2.circle(arb, (int(cx + B * (0.05 + dx)), int(cy + B * dy)), int(B * rr), 1.0, -1, cv2.LINE_AA)
        img = img * (1 - arb[..., None]) + arb[..., None] * (self.c_colina * 0.6)
        return np.clip(img, 0, 1)

    def punto_camino(self, u):
        """Posición y pendiente a lo largo del camino por longitud de arco (u en 0..1)."""
        seg = np.linalg.norm(np.diff(self.camino, axis=0), axis=1)
        acum = np.concatenate([[0], np.cumsum(seg)])
        s = u * acum[-1]
        i = int(np.clip(np.searchsorted(acum, s) - 1, 0, len(seg) - 1))
        f = (s - acum[i]) / (seg[i] + 1e-6)
        p = self.camino[i] * (1 - f) + self.camino[i + 1] * f
        d = self.camino[i + 1] - self.camino[i]
        return p, math.atan2(d[1], d[0]), 1 - i / len(seg)


# ----------------------------------------------------------------------------- boceto a óleo
class BocetoOleo:
    def __init__(self, objetivo, cfg, semilla=1, escala=1.0):
        self.obj = objetivo.astype(np.float32)
        H, W = objetivo.shape[:2]
        self.H, self.W = H, W
        r = np.random.default_rng(semilla)
        # 1) contornos del boceto (Canny sobre el objetivo suavizado)
        lum = cv2.cvtColor((self.obj * 255).astype(np.uint8), cv2.COLOR_RGB2GRAY)
        # se ecualiza la luminancia para encontrar bordes también en escenas oscuras
        eq = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8, 8)).apply(cv2.GaussianBlur(lum, (0, 0), 2.0))
        ed = cv2.Canny(eq, cfg.get("canny_bajo", 20), cfg.get("canny_alto", 60))
        cnts, _ = cv2.findContours(ed, cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE)
        cnts = [c[::3, 0, :].astype(np.float32) for c in cnts if len(c) > 40 * escala]
        cnts.sort(key=lambda c: (c[:, 1].mean() // (H / 6), c[:, 0].mean()))  # de arriba a abajo
        self.contornos = cnts
        self.len_acum = np.cumsum([len(c) for c in cnts]) if cnts else np.array([0])
        # rayado de sombra: trazos diagonales cortos donde la imagen es oscura
        hat = []
        oscuro = eq < cfg.get("umbral_rayado", 90)
        paso = int(26 * escala) or 8
        for yy in range(0, H, paso):
            for xx in range(0, W, paso):
                if oscuro[yy, xx] and r.random() < 0.55:
                    L = paso * (0.8 + r.random())
                    hat.append(np.array([[xx, yy], [xx + L * 0.7, yy - L * 0.7]], np.float32))
        r.shuffle(hat)
        self.rayado = hat
        # 2) pinceladas de grueso a fino (pintura por error, estilo Hertzmann simplificado)
        radios = [int(round(v * escala)) for v in cfg.get("radios", [34, 17, 9, 5])]
        self.trazos = self._pinceladas([max(2, x) for x in radios], cfg.get("umbral_error", 0.045), r)

    def _pinceladas(self, radios, umbral, r):
        H, W = self.H, self.W
        lienzo = np.ones_like(self.obj) * self.obj.mean((0, 1))
        trazos = []
        for nivel, rad in enumerate(radios):
            ref = cv2.GaussianBlur(self.obj, (0, 0), rad * 0.6)
            lumr = cv2.cvtColor(ref, cv2.COLOR_RGB2GRAY)
            gx = cv2.Sobel(lumr, cv2.CV_32F, 1, 0, ksize=3)
            gy = cv2.Sobel(lumr, cv2.CV_32F, 0, 1, ksize=3)
            dif = np.linalg.norm(lienzo - ref, axis=2)
            paso = max(2, int(rad * 0.9))
            celdas = []
            for y0 in range(0, H, paso):
                for x0 in range(0, W, paso):
                    p = dif[y0:y0 + paso, x0:x0 + paso]
                    if nivel == 0 or p.mean() > umbral:  # la primera capa cubre todo el lienzo
                        iy, ix = np.unravel_index(int(p.argmax()), p.shape)
                        celdas.append((y0 + iy, x0 + ix))
            r.shuffle(celdas)
            capa = []
            for (y, x) in celdas:
                col = ref[y, x].copy()
                pts = [(x, y)]
                cx, cy, pdx, pdy = float(x), float(y), 0.0, 0.0
                largo = int(r.integers(3, 8))
                for k in range(largo):
                    iy, ix = int(cy), int(cx)
                    g0, g1 = gx[iy, ix], gy[iy, ix]
                    n = math.hypot(g0, g1)
                    if n < 1e-4:
                        dx, dy = (pdx, pdy) if k else (math.cos(r.random() * 6.28), math.sin(r.random() * 6.28))
                    else:
                        dx, dy = -g1 / n, g0 / n
                    if k and dx * pdx + dy * pdy < 0:
                        dx, dy = -dx, -dy
                    if k:
                        dx, dy = 0.6 * dx + 0.4 * pdx, 0.6 * dy + 0.4 * pdy
                        nn = math.hypot(dx, dy) + 1e-6
                        dx, dy = dx / nn, dy / nn
                    cx, cy = cx + rad * dx, cy + rad * dy
                    if not (0 <= cx < W and 0 <= cy < H):
                        break
                    if k >= 2 and np.abs(ref[int(cy), int(cx)] - col).sum() > np.abs(lienzo[int(cy), int(cx)] - col).sum():
                        break
                    pts.append((cx, cy))
                    pdx, pdy = dx, dy
                jit = (r.random(3).astype(np.float32) - 0.5) * 0.06
                col = np.clip(col + jit, 0, 1)
                arr = np.array(pts, np.int32)
                cv2.polylines(lienzo, [arr], False, tuple(float(c) for c in col), max(1, rad * 2), cv2.LINE_AA)
                if len(pts) == 1:
                    cv2.circle(lienzo, (x, y), rad, tuple(float(c) for c in col), -1, cv2.LINE_AA)
                capa.append((arr, rad, col, float(r.random())))
            trazos += capa
        return trazos

    # --- dibujo progresivo (estado persistente: se llama con t creciente)
    def reiniciar(self, base):
        self.papel = base.copy()
        self.lapiz = np.zeros((self.H, self.W), np.float32)
        # imprimatura: el objetivo muy desenfocado sobre el papel = fase de 'lavado' en manchas
        lav = cv2.GaussianBlur(self.obj, (0, 0), max(8, self.W * 0.035))
        self.pint = base * 0.08 + lav * 0.92  # poco papel: si una esquina se queda sin pincelada, no brilla
        self.altura = np.zeros((self.H, self.W), np.float32)
        self.n_cont = 0; self.n_ray = 0; self.n_traz = 0

    def avanzar(self, f_lapiz, f_ray, f_traz, cuadro):
        # contornos a lápiz por longitud acumulada
        meta = int(f_lapiz * self.len_acum[-1]) if len(self.contornos) else 0
        while self.n_cont < len(self.contornos) and self.len_acum[self.n_cont] <= meta:
            c = self.contornos[self.n_cont]
            cv2.polylines(self.lapiz, [tambalear(c, 0.8, self.n_cont).astype(np.int32)], False, 0.85, max(2, round(min(self.W, self.H) / 270)), cv2.LINE_AA)
            self.n_cont += 1
        if self.n_cont < len(self.contornos) and len(self.contornos):
            c = self.contornos[self.n_cont]
            prev = self.len_acum[self.n_cont - 1] if self.n_cont else 0
            k = int(np.clip(meta - prev, 0, len(c)))
            if k > 1:
                cv2.polylines(self.lapiz, [c[:k].astype(np.int32)], False, 0.85, max(2, round(min(self.W, self.H) / 270)), cv2.LINE_AA)
        meta = int(f_ray * len(self.rayado))
        while self.n_ray < meta:
            cv2.polylines(self.lapiz, [self.rayado[self.n_ray].astype(np.int32)], False, 0.45, max(1, round(min(self.W, self.H) / 540)), cv2.LINE_AA)
            self.n_ray += 1
        meta = int(f_traz * len(self.trazos))
        while self.n_traz < meta:
            arr, rad, col, hv = self.trazos[self.n_traz]
            th = max(1, rad * 2)
            cv2.polylines(self.pint, [arr], False, tuple(float(c) for c in col), th, cv2.LINE_AA)
            # cerdas: líneas finas paralelas más claras/oscuras
            if rad >= 4 and len(arr) > 1:
                for off, sh in ((-0.5, 0.92), (0.45, 1.08)):
                    d = arr[-1] - arr[0]; n = np.array([-d[1], d[0]], np.float32)
                    n = n / (np.linalg.norm(n) + 1e-6) * rad * off
                    cv2.polylines(self.pint, [(arr + n).astype(np.int32)], False,
                                  tuple(float(c) for c in np.clip(col * sh, 0, 1)), max(1, int(rad * 0.35)), cv2.LINE_AA)
            cv2.polylines(self.altura, [arr], False, 0.4 + 0.6 * hv, th, cv2.LINE_AA)
            self.n_traz += 1

    def imagen(self, mezcla_pintura, relieve):
        lap = self.lapiz[..., None]
        boceto = self.papel * (1 - lap * 0.78) + lap * 0.78 * np.array([0.23, 0.21, 0.19], np.float32)
        img = boceto * (1 - mezcla_pintura) + self.pint * mezcla_pintura
        if mezcla_pintura > 0 and mezcla_pintura < 1:
            # el lápiz se trasluce bajo la pintura fina
            img = img * (1 - lap * 0.25 * (1 - mezcla_pintura))
        if relieve > 0:
            hb = cv2.GaussianBlur(self.altura, (0, 0), 1.6)
            gx = cv2.Sobel(hb, cv2.CV_32F, 1, 0, ksize=3)
            gy = cv2.Sobel(hb, cv2.CV_32F, 0, 1, ksize=3)
            luz = 1 + relieve * (-0.7 * gx - 0.7 * gy) * 1.6
            img = img * np.clip(luz, 0.6, 1.5)[..., None]
        return np.clip(img, 0, 1)


# ----------------------------------------------------------------------------- personaje (rig 2D)
def dirv(a):
    a = math.radians(a)
    return np.array([math.sin(a), math.cos(a)], np.float32)


def pose_caminar(fase, inclinacion=12):
    s = math.sin(fase)
    return {"torso": inclinacion, "cabeza": -6,
            "pierna_i": [24 * s, -38 * max(0, math.sin(fase + 1.4))],
            "pierna_d": [-24 * s, -38 * max(0, math.sin(fase + 1.4 + math.pi))],
            "brazo_i": [-22 * s + inclinacion, 18], "brazo_d": [22 * s + inclinacion, 18],
            "rebote": -0.025 * abs(math.cos(fase))}


def interp_pose(claves, u):
    """claves: lista de poses (dicts) en ciclo; u en [0,1)."""
    n = len(claves)
    x = (u % 1.0) * n
    i = int(x) % n; j = (i + 1) % n; f = ease(x - int(x))
    out = {}
    for k in claves[i]:
        a, b = claves[i][k], claves[j][k]
        if isinstance(a, list):
            out[k] = [a[m] * (1 - f) + b[m] * f for m in range(len(a))]
        else:
            out[k] = a * (1 - f) + b * f
    return out


def esqueleto(pose, cadera, h, giro=0.0, espejo=1):
    """Devuelve segmentos [(p0,p1,grosor_rel)] y cabeza (centro, radio) en pantalla."""
    rot = math.radians(giro)
    R = np.array([[math.cos(rot), -math.sin(rot)], [math.sin(rot), math.cos(rot)]], np.float32)
    E = np.array([espejo, 1], np.float32)
    def P(v):
        return cadera + (R @ (v * E))
    Lt, Lb, La, Lp = 0.33 * h, 0.12 * h, 0.17 * h, 0.23 * h
    reb = pose.get("rebote", 0) * h
    o = np.array([0, reb], np.float32)
    cuello = o + dirv(180 + pose["torso"]) * Lt
    cabeza = cuello + dirv(180 + pose["torso"] + pose["cabeza"]) * Lb
    seg = [(P(o), P(cuello), 0.16)]
    for lado in ("brazo_i", "brazo_d"):
        a1, a2 = pose[lado]
        codo = cuello + dirv(a1) * La; mano = codo + dirv(a1 + a2) * La
        seg += [(P(cuello), P(codo), 0.065), (P(codo), P(mano), 0.06)]
    for lado in ("pierna_i", "pierna_d"):
        a1, a2 = pose[lado]
        rod = o + dirv(a1) * Lp; pie = rod + dirv(a1 + a2) * Lp
        seg += [(P(o), P(rod), 0.08), (P(rod), P(pie), 0.07)]
    return seg, (P(cabeza), 0.105 * h)


def dibujar_personaje(H, W, seg, cab, h, semilla, amp, estilo):
    """Devuelve (relleno_rgb o None, máscara) a tamaño completo."""
    m = np.zeros((H, W), np.float32)
    lin = np.zeros((H, W), np.float32)
    for k, (a, b, g) in enumerate(seg):
        pts = tambalear(np.linspace(a, b, 6), amp, semilla + k)
        linea_tinta(m, pts, g * h, 1.0, semilla + k, 0)
        if estilo == "doodle":
            linea_tinta(lin, pts, g * h + 0.035 * h, 1.0, semilla + k, 0)
    c, r = cab
    cv2.circle(m, tuple(int(v) for v in c), int(r), 1.0, -1, cv2.LINE_AA)
    if estilo == "doodle":
        cv2.circle(lin, tuple(int(v) for v in c), int(r + 0.018 * h), 1.0, -1, cv2.LINE_AA)
    return m, lin


# ----------------------------------------------------------------------------- texto
def tiempos_ruleta(t0, t1, n, i0=0.40, i1=0.24):
    """Instantes de cambio de una ruleta de n palabras con intervalo que baja de i0 a i1 (s)."""
    ts, t = [], t0
    for k in range(n):
        ts.append(round(t, 3))
        t += i0 + (i1 - i0) * (k / max(1, n - 1))
    return [x for x in ts if x < t1]


class TextoEventos:
    """Modo 'palabras': cada evento {t, txt, linea, fuente?, escala?} aparece de golpe en su pulso y
    se queda hasta t1 del bloque.  Modo 'ruleta': una sola línea que cambia de palabra y de fuente
    en cada pulso, con intervalos que se aceleran."""

    def __init__(self, cfg, W, H):
        self.cfg, self.W, self.H = cfg, W, H
        self.px = cfg.get("tam", 0.034) * unidad(W, H)
        self.color = hexrgb(cfg.get("color", "#F2D64B"))
        self.modo = cfg["modo"]
        if self.modo == "ruleta":
            pals = cfg["palabras"]
            ts = cfg.get("tiempos") or tiempos_ruleta(cfg["t0"], cfg["t1"], len(pals), *cfg.get("intervalos", [0.40, 0.24]))
            fuentes = cfg.get("fuentes", ["Caveat.ttf"])
            self.eventos = [{"t": t, "txt": (w if isinstance(w, str) else w["w"]), "linea": 0,
                             "fuente": (fuentes[k % len(fuentes)] if isinstance(w, str) else w.get("fuente", fuentes[0])),
                             "escala": cfg.get("escala", 1.0), "reemplaza": True} for k, (w, t) in enumerate(zip(pals, ts))]
        else:
            self.eventos = cfg["eventos"]
        self.cache = {}

    def _render(self, visibles):
        clave = tuple(id(e) for e in visibles)
        if clave in self.cache:
            return self.cache[clave]
        m = Image.new("L", (self.W, self.H), 0)
        d = ImageDraw.Draw(m)
        y0 = self.cfg.get("y", 0.25) * self.H
        inter = self.cfg.get("interlineado", 1.25)
        porlinea = {}
        for e in visibles:
            if e.get("reemplaza"):
                porlinea[e["linea"]] = [e]
            else:
                porlinea.setdefault(e["linea"], []).append(e)
        for ln, evs in porlinea.items():
            partes = []
            for e in evs:
                f = fuente(e.get("fuente", self.cfg.get("fuente", "Caveat.ttf")), self.px * e.get("escala", 1.0))
                partes.append((e["txt"], f))
            esp = self.px * 0.28
            ancho = sum(d.textlength(t, font=f) for t, f in partes) + esp * (len(partes) - 1)
            if ancho > 0.92 * self.W:  # la línea no cabe: se encoge hasta el 92 % del ancho
                k = 0.92 * self.W / ancho
                partes = [(t, f.font_variant(size=max(8, int(f.size * k)))) for t, f in partes]
                esp *= k
                ancho = sum(d.textlength(t, font=f) for t, f in partes) + esp * (len(partes) - 1)
            x = (self.W - ancho) / 2
            y = y0 + ln * self.px * inter
            for t, f in partes:
                asc = f.getmetrics()[0]
                d.text((x, y + self.px * 0.9 - asc), t, font=f, fill=255)
                x += d.textlength(t, font=f) + esp
        arr = np.asarray(m, np.float32) / 255.0
        if len(self.cache) > 64:
            self.cache.clear()
        self.cache[clave] = arr
        self.mask = arr
        return arr

    def capa(self, t, cuadro_dibujo):
        c = self.cfg
        if t < c["t0"] or t > c["t1"]:
            return None
        vis = [e for e in self.eventos if e["t"] <= t]
        if not vis:
            return None
        if self.modo == "ruleta":
            vis = [vis[-1]]
        m = self._render(vis)
        sal = c.get("salida", 0.0)
        alfa = 1.0 if (not sal or t < c["t1"] - sal) else max(0, (c["t1"] - t) / sal)
        if c.get("hervor", 0) > 0:
            dx, dy = np.random.default_rng(cuadro_dibujo).integers(-1, 2, 2) * c.get("hervor", 1.0)
            m = np.roll(m, (int(dy), int(dx)), (0, 1))
        return m * alfa


class Texto:
    def __init__(self, cfg, W, H):
        self.cfg = cfg
        px = cfg.get("tam", 0.05) * unidad(W, H)
        self.f = fuente(cfg.get("fuente", "Caveat.ttf"), px)
        self.lineas = cfg["texto"].split("\n")
        ancho = max(self.f.getlength(l) for l in self.lineas)
        if ancho > 0.92 * W:  # la línea más larga no cabe: se encoge todo el bloque
            px *= 0.92 * W / ancho
            self.f = fuente(cfg.get("fuente", "Caveat.ttf"), px)
        self.color = hexrgb(cfg.get("color", "#FFF4D6"))
        self.modo = cfg.get("modo", "escritura")
        self.y = cfg.get("y", 0.2) * H
        self.ali = cfg.get("alinear", "centro")
        self.W, self.H = W, H
        self.px = px
        # máscara completa
        m = Image.new("L", (W, H), 0)
        d = ImageDraw.Draw(m)
        self.cajas = []
        y = self.y
        for ln in self.lineas:
            w = d.textlength(ln, font=self.f)
            x = (W - w) / 2 if self.ali == "centro" else cfg.get("x", 0.08) * W
            d.text((x, y), ln, font=self.f, fill=255)
            self.cajas.append((x, y, w))
            y += px * cfg.get("interlineado", 1.15)
        self.mask = np.asarray(m, np.float32) / 255.0
        self.nchar = [max(1, len(l)) for l in self.lineas]

    def capa(self, t, cuadro_dibujo):
        c = self.cfg
        t0, t1 = c["t0"], c["t1"]
        if t < t0 or t > t1:
            return None
        sal = c.get("salida", 0.4)
        alfa = 1.0 if (sal <= 0 or t < t1 - sal) else max(0, (t1 - t) / sal)
        if self.modo == "fijo":
            return self.mask * alfa
        # escritura: revela línea por línea, de izquierda a derecha, a velocidad por carácter
        vel = c.get("cps", 14)  # caracteres por segundo
        trans = (t - t0) * vel
        rev = np.zeros_like(self.mask)
        acc = 0
        pluma = None
        for i, (x, y, w) in enumerate(self.cajas):
            n = self.nchar[i]
            f = np.clip((trans - acc) / n, 0, 1)
            acc += n + c.get("pausa_chars", 4)
            if f <= 0:
                break
            y0, y1 = int(y - self.px * 0.2), int(y + self.px * 1.35)
            xe = x + f * (w + self.px * 0.4)
            pluma = (xe, y + self.px * 0.6) if f < 1 else pluma
            pluma_ancho = self.px * 0.35
            xs = np.arange(self.W, dtype=np.float32)
            ramp = np.clip((xe - xs) / pluma_ancho, 0, 1)
            rev[max(0, y0):min(self.H, y1)] = ramp[None, :]
        m = self.mask * rev
        if c.get("hervor", 1.0) > 0:
            dx, dy = np.random.default_rng(cuadro_dibujo).integers(-1, 2, 2) * c.get("hervor", 1.0)
            m = np.roll(m, (int(dy), int(dx)), (0, 1))
        return m * alfa


# ----------------------------------------------------------------------------- render
class Motor:
    def __init__(self, esc, escala=1.0):
        self.e = esc
        if esc.get("formato"):  # "formato": "16:9" manda sobre W/H
            esc["W"], esc["H"] = tam_formato(esc["formato"])
        self.W = int(esc.get("W", 1080) * escala) // 2 * 2
        self.H = int(esc.get("H", 1920) * escala) // 2 * 2
        # "horizontal": {...} dentro de un texto o bloque = valores que solo aplican cuando el cuadro es apaisado
        for d in esc.get("textos", []) + esc.get("bloques", []):
            extra = d.pop("horizontal", {})
            if self.W > self.H:
                d.update(extra)
        self.esc = escala
        self.fps = esc.get("fps", 30)
        self.dfps = esc.get("draw_fps", 12)
        self.dur = esc["duracion"]
        self.paisaje = Paisaje(esc.get("paisaje", {}), self.W, self.H)
        self.obj = self.paisaje.objetivo()
        self.papel = papel(self.H, self.W, 4, esc.get("papel", "#F1E8D8"))
        self.textos = [TextoEventos(t, self.W, self.H) if t.get("modo") in ("palabras", "ruleta")
                       else Texto(t, self.W, self.H) for t in esc.get("textos", [])]
        self.oleo = None
        for b in esc["bloques"]:
            if b["tipo"] == "boceto_a_oleo":
                print("preparando pinceladas…", file=sys.stderr)
                self.oleo = BocetoOleo(self.obj, b, b.get("semilla", 1), escala)
                self.oleo.reiniciar(self.papel)
                self.b_oleo = b
                print(f"  contornos {len(self.oleo.contornos)} · rayado {len(self.oleo.rayado)} · pinceladas {len(self.oleo.trazos)}", file=sys.stderr)
        self.fondo_pintado = None
        self.cache = {}

    def bloque(self, t):
        for b in self.e["bloques"]:
            if b["t0"] <= t < b["t1"]:
                return b
        return self.e["bloques"][-1]

    def cuadro_oleo(self, b, t):
        u = (t - b["t0"]) / (b["t1"] - b["t0"])
        f = b.get("fases", [0.0, 0.28, 0.40, 0.88, 1.0])  # lápiz, lavado, pintura, relieve
        f_lap = ease((u - f[0]) / (f[1] - f[0]), "out")
        f_ray = ease((u - f[1] * 0.6) / (f[2] - f[1] * 0.6))
        f_traz = ease((u - f[1]) / (f[3] - f[1]), "io") ** 0.85
        mez = ease((u - f[1]) / (f[2] - f[1]))
        rel = ease((u - f[3]) / (f[4] - f[3])) * b.get("relieve", 0.9)
        self.oleo.avanzar(f_lap, f_ray, f_traz, 0)
        img = self.oleo.imagen(mez, rel)
        # empuje lento de cámara
        z = 1 + b.get("zoom", 0.06) * ease(u)
        if z > 1.001:
            M = cv2.getRotationMatrix2D((self.W / 2, self.H * 0.55), 0, z)
            img = cv2.warpAffine(img, M, (self.W, self.H), borderMode=cv2.BORDER_REFLECT)
        if u >= 0.999 or t >= b["t1"] - 1.0 / self.fps:
            self.fondo_pintado = self.oleo.imagen(1, b.get("relieve", 0.9))
        return img

    def fondo_noche(self, b, cd):
        if self.fondo_pintado is None and self.oleo is not None:
            self.oleo.avanzar(1, 1, 1, 0)
            self.fondo_pintado = self.oleo.imagen(1, self.b_oleo.get("relieve", 0.9))
        if self.fondo_pintado is not None and b.get("fondo", "pintado") == "pintado":
            base = self.fondo_pintado * b.get("oscurecer", 0.85)
        else:
            base = self.obj.copy()
        # estrellas que titilan (cambian por dibujo)
        r = np.random.default_rng(cd)
        lay = np.zeros((self.H, self.W), np.float32)
        for (x, y, k) in self.paisaje.estrellas:
            if y > self.paisaje.perfil[:, 1].min() + 0.0:
                pass
            v = 0.35 + 0.65 * ((k + 0.25 * r.random()) % 1)
            cv2.circle(lay, (int(x), int(y)), max(1, round((1.0 if k < 0.85 else 1.9) * unidad(self.W, self.H) / 620)), v, -1, cv2.LINE_AA)
        z = b.get("sin_estrellas")  # [x0, y0, x1, y1]: cielo limpio detrás de la letra, con orilla suave
        if z:
            if "limpio" not in self.cache:
                c = np.ones((self.H, self.W), np.float32)
                c[int(z[1] * self.H):int(z[3] * self.H), int(z[0] * self.W):int(z[2] * self.W)] = 0
                self.cache["limpio"] = cv2.GaussianBlur(c, (0, 0), unidad(self.W, self.H) * 0.012)
            lay *= self.cache["limpio"]
        img = pantalla(base, lay[..., None] * np.array([1.0, 0.97, 0.88], np.float32))
        return img

    def personaje(self, b, t, cd, img):
        u = (t - b["t0"]) / (b["t1"] - b["t0"])
        ini, fin = b.get("recorrido", [0.05, 0.98])
        pos = ini + (fin - ini) * ease(min(1, u / b.get("llega_en", 0.85)), "io")
        p, ang, esc_persp = self.paisaje.punto_camino(pos)
        h = unidad(self.W, self.H) * b.get("altura_personaje", 0.075) * (0.7 + 0.3 * esc_persp)
        llegado = u >= b.get("llega_en", 0.85)
        fase = cd / self.dfps * b.get("pasos_por_s", 1.6) * math.pi
        pose = pose_caminar(0 if llegado else fase, 0 if llegado else b.get("inclinacion", 12))
        if llegado:
            pose["brazo_i"] = [150, 10]; pose["brazo_d"] = [-150, -10]; pose["cabeza"] = -14
        sent = ease((t - b["se_sienta"]) / 0.5) if "se_sienta" in b else 0.0  # ya arriba, baja los brazos y se sienta a ver la luna
        if llegado and sent > 0:
            fin_p = {"torso": 8, "cabeza": -10, "pierna_i": [78, -62], "pierna_d": [66, -40], "brazo_i": [-24, 14], "brazo_d": [34, 30], "rebote": 0.0}
            pose = {k: ([v[m] * (1 - sent) + fin_p[k][m] * sent for m in range(2)] if isinstance(v, list) else v * (1 - sent) + fin_p[k] * sent) for k, v in pose.items()}
            p = p + np.array([0, 0.40 * h * sent], np.float32)
        espejo = 1 if math.cos(ang) >= 0 else -1
        cadera = p - np.array([0, 0.46 * h], np.float32)
        seg, cab = esqueleto(pose, cadera, h, 0, espejo)
        m, _ = dibujar_personaje(self.H, self.W, seg, cab, h, cd % 3 * 17, b.get("hervor", 1.2) * self.esc, "luminoso")
        if b.get("carga", False):  # costal oscuro a la espalda con borde iluminado
            cuello = seg[0][1]
            atras = -espejo
            cen = cuello + np.array([atras * 0.17 * h, 0.06 * h], np.float32)
            if llegado:  # deja el costal en el suelo, a su lado
                q = ease((t - b["t0"] - b.get("llega_en", 0.85) * (b["t1"] - b["t0"])) / 0.35, "in")
                suelo = self.paisaje.punto_camino(pos)[0] + np.array([atras * 0.52 * h, -0.17 * h], np.float32)
                cen = cen * (1 - q) + suelo * q
            ejes = (int(0.19 * h * b.get("tam_carga", 1.0)), int(0.25 * h * b.get("tam_carga", 1.0)))
            sm = np.zeros((self.H, self.W), np.float32)
            cv2.ellipse(sm, tuple(cen.astype(int)), ejes, -atras * 25, 0, 360, 1.0, -1, cv2.LINE_AA)
            sm = np.clip(sm - m, 0, 1)
            img = img * (1 - sm[..., None]) + sm[..., None] * hexrgb(b.get("color_carga", "#2A2018"))
            borde = np.clip(cv2.dilate(m, np.ones((5, 5), np.uint8)) * sm, 0, 1)
            borde = cv2.GaussianBlur(borde, (0, 0), max(1, h * 0.03))
            img = img + borde[..., None] * hexrgb(b.get("color_brillo", "#FFC46B")) * 0.8
        if b.get("estrella", False):  # estrellita sobre la cabeza que titila
            c0, rr = cab
            st = np.zeros((self.H, self.W), np.float32)
            pc = (int(c0[0]), int(c0[1] - rr * 2.2))
            tam = int(rr * (0.35 + 0.15 * ((cd * 7) % 3)))
            for a in range(0, 180, 45):
                v = dirv(a) * tam
                cv2.line(st, (int(pc[0] - v[0]), int(pc[1] - v[1])), (int(pc[0] + v[0]), int(pc[1] + v[1])), 1.0, max(1, int(rr * 0.12)), cv2.LINE_AA)
            img = suma_brillo(img + st[..., None] * 0.9, st, b.get("color_brillo", "#FFC46B"), [rr * 0.3, rr * 1.2], [1.0, 0.6])
        nucleo = hexrgb(b.get("color_nucleo", "#FFF7DF"))
        img = img * (1 - m[..., None]) + m[..., None] * nucleo
        brillo = 1.0 + (0.8 * ease((u - b.get("llega_en", 0.85)) / 0.1) if llegado else 0)
        img = suma_brillo(img, m, b.get("color_brillo", "#FFC46B"),
                          [h * 0.12, h * 0.45, h * 1.6], [0.9 * brillo, 0.55 * brillo, 0.35 * brillo])
        # estela de chispas detrás del personaje
        r = np.random.default_rng(cd)
        ch = np.zeros((self.H, self.W), np.float32)
        for k in range(b.get("chispas", 18)):
            q = max(0.0, pos - 0.004 * (k + 1) * r.random() * 3)
            pp, _, _ = self.paisaje.punto_camino(q)
            off = r.normal(0, h * 0.25, 2) - np.array([0, h * (0.2 + 0.6 * r.random())])
            cv2.circle(ch, tuple((pp + off).astype(int)), max(1, int(h * 0.02)), float(0.4 + 0.6 * r.random()), -1, cv2.LINE_AA)
        img = suma_brillo(img, ch, b.get("color_brillo", "#FFC46B"), [h * 0.05, h * 0.2], [1.2, 0.5])
        return img

    def doodle(self, b, t, cd):
        img = self.papel.copy() if b.get("fondo", "papel") == "papel" else self.obj.copy()
        u = (t - b["t0"]) * b.get("ciclos_por_s", 0.4)
        claves = b.get("poses") or [pose_caminar(0), pose_caminar(math.pi)]
        pose = interp_pose(claves, u)
        # props: formas simples con relleno plano y contorno que hierve
        for k, pr in enumerate(b.get("props", [])):
            pts = self._forma(pr)
            pj = tambalear(pts, b.get("hervor", 2.0) * self.esc, cd % 3 * 13 + k, suave=5)
            if pr.get("relleno"):
                cap = np.zeros((self.H, self.W), np.float32)
                cv2.fillPoly(cap, [pj.astype(np.int32)], 1.0, cv2.LINE_AA)
                img = img * (1 - cap[..., None]) + cap[..., None] * hexrgb(pr["relleno"])
            cerrar = pr.get("tipo") != "linea"
            arr = np.vstack([pj, pj[:1]]) if cerrar else pj
            linea_tinta(img, arr, pr.get("grosor", 5) * self.esc, hexrgb(b.get("tinta", "#1A1414")), cd % 3 + k, 0)
        h = self.H * b.get("altura_personaje", 0.3)
        cad = np.array([b.get("x", 0.5) * self.W, b.get("y", 0.62) * self.H], np.float32)
        seg, cab = esqueleto(pose, cad, h, b.get("giro", 0), b.get("espejo", 1))
        m, lin = dibujar_personaje(self.H, self.W, seg, cab, h, cd % 3 * 31, b.get("hervor", 2.0) * self.esc, "doodle")
        tinta = hexrgb(b.get("tinta", "#1A1414"))
        img = img * (1 - lin[..., None]) + lin[..., None] * tinta
        img = img * (1 - m[..., None]) + m[..., None] * hexrgb(b.get("relleno", "#E58FB5"))
        if b.get("cara", True):  # ojos cerrados contentos + mejillas: lee 'tranquila' a tamaño celular
            c, r = cab
            ink = hexrgb(b.get("tinta", "#1A1414"))
            esp = b.get("espejo", 1)
            for dx in (-0.38, 0.22):
                cx = c[0] + esp * dx * r
                arco = [(cx - 0.16 * r + 0.32 * r * k / 6, c[1] - 0.05 * r + 0.07 * r * math.sin(math.pi * k / 6)) for k in range(7)]
                linea_tinta(img, arco, max(2, 0.07 * r), ink, cd % 3, 0.4 * self.esc)
            sonrisa = [(c[0] + esp * (-0.15 * r + 0.3 * r * k / 6), c[1] + 0.32 * r + 0.08 * r * math.sin(math.pi * k / 6)) for k in range(7)]
            linea_tinta(img, sonrisa, max(2, 0.06 * r), ink, cd % 3 + 5, 0.4 * self.esc)
            for dx in (-0.5, 0.42):
                cv2.circle(img, (int(c[0] + esp * dx * r), int(c[1] + 0.2 * r)), max(2, int(0.12 * r)),
                           tuple(float(v) for v in np.clip(hexrgb(b.get("relleno", "#E58FB5")) * 0.82 + np.array([0.12, 0, 0]), 0, 1)), -1, cv2.LINE_AA)
        return img

    def _forma(self, pr):
        W, H = self.W, self.H
        if pr["tipo"] == "rect":
            x, y, w, h = pr["x"] * W, pr["y"] * H, pr["w"] * W, pr["h"] * H
            lados = [np.linspace([x, y], [x + w, y], 12), np.linspace([x + w, y], [x + w, y + h], 12),
                     np.linspace([x + w, y + h], [x, y + h], 12), np.linspace([x, y + h], [x, y], 12)]
            return np.vstack(lados).astype(np.float32)
        if pr["tipo"] == "circulo":
            a = np.linspace(0, 2 * math.pi, 40, endpoint=False)
            return np.stack([pr["x"] * W + pr["r"] * min(W, H) * np.cos(a), pr["y"] * H + pr["r"] * min(W, H) * np.sin(a)], 1).astype(np.float32)
        pts = np.array(pr["puntos"], np.float32) * np.array([W, H], np.float32)
        out = [np.linspace(pts[i], pts[i + 1], 10) for i in range(len(pts) - 1)]
        return np.vstack(out).astype(np.float32)

    def render_cuadro(self, i):
        t = i / self.fps
        cd = int(math.floor(t * self.dfps))  # reloj de dibujo
        b = self.bloque(t)
        if b["tipo"] == "boceto_a_oleo":
            img = self.cuadro_oleo(b, t)
        elif b["tipo"] == "colina_nocturna":
            img = self.fondo_noche(b, cd)
            img = self.personaje(b, t, cd, img)
            ac = b.get("acercar")  # {"t0", "t1", "z"}: empuje muy lento hacia la cima para cerrar
            if ac and t > ac["t0"]:
                z = 1 + (ac.get("z", 1.1) - 1) * ease((t - ac["t0"]) / (ac["t1"] - ac["t0"]))
                c = self.paisaje.punto_camino(1.0)[0]
                M = np.float32([[z, 0, (1 - z) * c[0]], [0, z, (1 - z) * c[1]]])
                img = cv2.warpAffine(img, M, (self.W, self.H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        elif b["tipo"] == "doodle_loop":
            img = self.doodle(b, t, cd)
        else:
            img = self.obj.copy()
        # fundido de entrada del bloque
        fi = b.get("fundido_entrada", 0)
        if fi and t - b["t0"] < fi and hasattr(self, "ultimo"):
            a = (t - b["t0"]) / fi
            img = self.ultimo * (1 - a) + img * a
        for tx in self.textos:
            m = tx.capa(t, cd)
            if m is not None:
                if tx.cfg.get("brillo", True):
                    img = suma_brillo(img, m, tx.cfg.get("color_brillo", "#FFB45E"), [self.px_s(6), self.px_s(22)], [0.5, 0.3])
                if tx.cfg.get("sombra", False):
                    sh = cv2.GaussianBlur(m, (0, 0), self.px_s(4))
                    img = img * (1 - 0.45 * np.roll(sh, int(self.px_s(3)), 0)[..., None])
                col = tx.color
                if "color_sobre_oscuro" in tx.cfg:  # tinta que se adapta: oscura sobre papel, clara sobre pintura
                    ys = np.nonzero(m.max(1) > 0)[0]
                    lum = img[ys.min():ys.max() + 1].mean() if len(ys) else 1.0
                    k = float(np.clip((0.62 - lum) / 0.20, 0, 1))
                    col = tx.color * (1 - k) + hexrgb(tx.cfg["color_sobre_oscuro"]) * k
                img = img * (1 - m[..., None]) + m[..., None] * col
        g = self.e.get("grano", 0.035)
        if g:
            img = img + grano(self.H, self.W, cd, g)
        v = self.e.get("vineta", 0.35)
        if v:
            img = img * vineta(self.H, self.W, v)
        if b["tipo"] != "boceto_a_oleo" or t >= b["t1"] - 2.0 / self.fps:
            self.ultimo = img
        else:
            self.ultimo = img
        return np.clip(img, 0, 1)

    def px_s(self, v):
        return v * self.esc


def main():
    a = sys.argv[1:]
    esc = json.load(open(a[0]))
    salida = a[1]
    if "--formato" in a:
        esc["formato"] = a[a.index("--formato") + 1]
    escala = float(a[a.index("--escala") + 1]) if "--escala" in a else 1.0
    desde = float(a[a.index("--desde") + 1]) if "--desde" in a else 0.0
    hasta = float(a[a.index("--hasta") + 1]) if "--hasta" in a else esc["duracion"]
    mot = Motor(esc, escala)
    if "--cuadro" in a:  # un solo cuadro de control (renderiza en orden hasta T por el estado del óleo)
        T = float(a[a.index("--cuadro") + 1])
        for i in range(0, int(T * mot.fps) + 1, max(1, int(mot.fps / mot.dfps))):
            img = mot.render_cuadro(i)
        Image.fromarray((img * 255).astype(np.uint8)).save(salida)
        return
    n0, n1 = int(desde * mot.fps), int(hasta * mot.fps)
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{mot.W}x{mot.H}", "-r", str(mot.fps), "-i", "-",
           "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", salida]
    pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    ultimo_cd, buf = None, None
    for i in range(n0, n1):
        t = i / mot.fps
        cd = int(math.floor(t * mot.dfps))
        b = mot.bloque(t)
        # animación a dos/tres: sólo se redibuja cuando cambia el reloj de dibujo
        # (el bloque de óleo se dibuja a 30 fps para que el trazo fluya)
        if b["tipo"] == "boceto_a_oleo" or cd != ultimo_cd or buf is None:
            buf = (mot.render_cuadro(i) * 255).astype(np.uint8).tobytes()
            ultimo_cd = cd
        pr.stdin.write(buf)
        if i % 30 == 0:
            print(f"  {t:5.1f}s", file=sys.stderr, flush=True)
    pr.stdin.close(); pr.wait()


if __name__ == "__main__":
    main()
