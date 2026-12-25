#!/usr/bin/env python3
"""Figura de palabras: pieza semanal de ritual (reel vertical 9:16 u horizontal 16:9).

Con "toma" (lo recomendado): una persona filmada a contraluz se llena de las letras de la frase de la semana. Las letras
van pegadas al cuerpo: si la cámara se acerca o la persona se mueve, se mueven con ella, y la luz de la ventana las enciende
por la orilla. La silueta viene calcada en un JSON (scripts/silueta.py la saca de tu toma).
Sin "toma": silueta dibujada (perfil o PNG) sobre una nebulosa hecha por código; sirve para probar sin internet.

Uso:
  python3 figura_palabras.py episodio.json hoja.jpg --hoja [--escala 0.5] [--formato 16:9]
  python3 figura_palabras.py episodio.json salida_video.mp4 [--escala 0.5] [--cuadro T img.jpg] [--formato 16:9]

Formato: "W"/"H" del episodio, o "formato": "16:9", o --formato (9:16 | 16:9 | 1:1 | 4:5 | ANCHOxALTO).
En vertical la figura va arriba y la frase debajo; en horizontal la figura va a la izquierda (caja
[0.12, 0.13, 0.33, 0.74]) y la frase a la derecha (x_frase 0.70, y_frase 0.40). "horizontal": {...} en el
episodio sustituye esos valores (silueta, x_frase, y_frase, cabecera…) solo en cuadro apaisado.
Escribe MP4 SOLO VIDEO; scripts/render.sh agrega música, loudnorm y entrega sin metadatos.

Línea de tiempo (claves en episodio.json -> "tiempos"):
  condensa  [0, 2.6]  las letras viajan desde la nebulosa y forman la figura (gancho)
  respira   [2.6, …]  titilan y una ola de luz recorre la figura de abajo arriba
  revela    t         las apariciones de la PALABRA CLAVE se encienden en dorado y el resto baja
  tarjetas            frase en 2–3 golpes de serif (corte seco); la última cambia al color de acento
"""
import json, math, os, subprocess, sys
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont

AQUI = os.path.dirname(os.path.abspath(__file__))
FUENTES = os.path.join(AQUI, "..", "assets", "fuentes")


FORMATOS = {"9:16": (1080, 1920), "16:9": (1920, 1080), "1:1": (1080, 1080), "4:5": (1080, 1350)}


def tam_formato(f):
    if f in FORMATOS:
        return FORMATOS[f]
    a, b = f.lower().split("x")
    return int(a), int(b)


def unidad(W, H):
    """Base del tamaño de texto: el alto en vertical; en horizontal, lado corto x 16/9."""
    return H if H > W else min(W, H) * 16 / 9


def hexrgb(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)], np.float32)


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def fuente(nombre, px):
    for c in (os.path.join(FUENTES, nombre), nombre, f"/usr/share/fonts/truetype/google-fonts/{nombre}"):
        if os.path.exists(c):
            return ImageFont.truetype(c, max(6, int(px)))
    return ImageFont.truetype(os.path.join(FUENTES, "AnonymousPro-Regular.ttf"), max(6, int(px)))


def ruido(h, w, escala, semilla, octavas=5):
    r = np.random.default_rng(semilla)
    acc = np.zeros((h, w), np.float32); amp, tot = 1.0, 0.0
    for o in range(octavas):
        gh, gw = max(2, int(h / escala * 2 ** o)), max(2, int(w / escala * 2 ** o))
        acc += amp * cv2.resize(r.random((gh, gw)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
        tot += amp; amp *= 0.5
    acc /= tot
    return np.clip((acc - acc.min()) / (acc.max() - acc.min() + 1e-6), 0, 1)


# ----------------------------------------------------------------------------- silueta
# perfil mirando a la derecha y un poco hacia arriba (x, y en una caja unitaria)
PERFIL = [(0.02, 1.00), (0.06, 0.88), (0.16, 0.80), (0.24, 0.74), (0.27, 0.66), (0.23, 0.57), (0.19, 0.46),
          (0.19, 0.34), (0.25, 0.22), (0.35, 0.13), (0.48, 0.08), (0.60, 0.09), (0.70, 0.15), (0.76, 0.24),
          (0.775, 0.29), (0.765, 0.315), (0.80, 0.36), (0.86, 0.425), (0.905, 0.465), (0.885, 0.48),
          (0.82, 0.495), (0.835, 0.525), (0.80, 0.545), (0.825, 0.57), (0.79, 0.60), (0.775, 0.625),
          (0.79, 0.66), (0.755, 0.69), (0.66, 0.70), (0.59, 0.715), (0.575, 0.80), (0.64, 0.87),
          (0.86, 0.93), (0.98, 1.00)]


def chaikin(p, it=3):
    p = np.asarray(p, np.float32)
    for _ in range(it):
        q = np.empty((len(p) * 2, 2), np.float32)
        q[0::2] = 0.75 * p + 0.25 * np.roll(p, -1, 0)
        q[1::2] = 0.25 * p + 0.75 * np.roll(p, -1, 0)
        p = q
    return p


def mascara_silueta(cfg, W, H):
    """Máscara float [0,1] de la figura. cfg: {"tipo":"perfil"|"png", "archivo", "caja":[x,y,w,h], "giro", "espejo"}"""
    caja = cfg.get("caja", [0.14, 0.24, 0.72, 0.50])
    x0, y0, bw, bh = caja[0] * W, caja[1] * H, caja[2] * W, caja[3] * H
    m = np.zeros((H, W), np.float32)
    if cfg.get("tipo", "perfil") == "png":
        im = Image.open(cfg["archivo"]).convert("RGBA")
        a = np.asarray(im, np.float32)
        al = a[..., 3] / 255.0 if a[..., 3].min() < 250 else 1 - a[..., :3].mean(2) / 255.0  # alfa o negro sobre blanco
        s = min(bw / al.shape[1], bh / al.shape[0])
        al = cv2.resize(al, (int(al.shape[1] * s), int(al.shape[0] * s)), interpolation=cv2.INTER_AREA)
        ox, oy = int(x0 + (bw - al.shape[1]) / 2), int(y0 + (bh - al.shape[0]) / 2)
        m[oy:oy + al.shape[0], ox:ox + al.shape[1]] = al
    else:
        p = np.array(PERFIL, np.float32)
        p[-1, 1] = p[0, 1] = 1.0
        p = np.vstack([p, [[0.95, 1.08], [0.05, 1.08]]])
        p = chaikin(p, 2)
        if cfg.get("espejo", False):
            p[:, 0] = 1 - p[:, 0]
        g = math.radians(cfg.get("giro", -8))
        c = np.array([0.5, 0.6], np.float32)
        R = np.array([[math.cos(g), -math.sin(g)], [math.sin(g), math.cos(g)]], np.float32)
        p = (p - c) @ R.T + c
        pts = np.stack([x0 + p[:, 0] * bw, y0 + p[:, 1] * bh], 1).astype(np.int32)
        cv2.fillPoly(m, [pts], 1.0, cv2.LINE_AA)
        m[int(y0 + bh * 1.0):] = 0  # corte limpio abajo (busto)
    return m


# ----------------------------------------------------------------------------- nebulosa
class Nebulosa:
    def __init__(self, cfg, W, H, semilla):
        self.W, self.H = W, H
        pal = cfg.get("paleta", {})
        self.c_fondo = hexrgb(pal.get("fondo", "#07061A"))
        self.c1 = hexrgb(pal.get("nube1", "#3B2A8C"))
        self.c2 = hexrgb(pal.get("nube2", "#B5487F"))
        self.c3 = hexrgb(pal.get("filamento", "#5FB3E8"))
        self.deriva = cfg.get("deriva_px_s", 6)
        M = int(0.12 * W)
        self.M = M
        Hh, Ww = H + 2 * M, W + 2 * M
        e = min(W, H) / 1080
        n1 = ruido(Hh, Ww, 700 * e, semilla, 5) ** 1.5
        n2 = ruido(Hh, Ww, 420 * e, semilla + 1, 5)
        fil = (1 - np.abs(2 * ruido(Hh, Ww, 380 * e, semilla + 2, 6) - 1)) ** 8
        img = self.c_fondo + n1[..., None] * self.c1 * 0.9 + (n2 ** 3)[..., None] * self.c2 * 0.55 + fil[..., None] * self.c3 * 0.35 * n1[..., None] * 2
        self.base = np.clip(img, 0, 1).astype(np.float32)
        r = np.random.default_rng(semilla + 3)
        n = int(cfg.get("estrellas", 900) * W * H / (1080 * 1920))
        est = np.stack([r.random(n) * Ww, r.random(n) * Hh, r.random(n) ** 3, r.random(n) * 6.28], 1)
        self.lum = cv2.cvtColor(self.base, cv2.COLOR_RGB2GRAY)
        # estrellas precalculadas en 4 grupos de titileo (mucho más rápido que dibujarlas en cada cuadro)
        self.grupos = []
        for g in range(4):
            lay = np.zeros((Hh, Ww), np.float32)
            for x, y, k, ph in est[g::4]:
                xx, yy, v = int(x), int(y), 0.35 + 0.65 * k
                if k > 0.93:
                    L = int((6 + 10 * k) * e)
                    cv2.line(lay, (xx - L, yy), (xx + L, yy), v * 0.5, 1, cv2.LINE_AA)
                    cv2.line(lay, (xx, yy - L), (xx, yy + L), v * 0.5, 1, cv2.LINE_AA)
                    cv2.circle(lay, (xx, yy), 2, v, -1, cv2.LINE_AA)
                else:
                    lay[yy, xx] = max(lay[yy, xx], v)
            self.grupos.append((cv2.GaussianBlur(lay, (0, 0), 0.7) * 2.2, 1.5 + g * 0.9, g * 1.7))

    def cuadro(self, t):
        ox = int(self.M + math.sin(t * 0.07) * self.M * 0.4 + t * self.deriva * 0.3) % (self.M * 2 - 1)
        oy = int(self.M - t * self.deriva * 0.5) % (self.M * 2 - 1)
        img = self.base[oy:oy + self.H, ox:ox + self.W]
        lay = np.zeros((self.H, self.W), np.float32)
        for capa, w, ph in self.grupos:
            lay += capa[oy:oy + self.H, ox:ox + self.W] * (0.7 + 0.3 * math.sin(t * w + ph))
        return 1 - (1 - img) * (1 - np.clip(lay, 0, 1)[..., None] * 0.95), (ox, oy)


# ----------------------------------------------------------------------------- letras
class Letras:
    def __init__(self, ep, mascara, neb, W, H, esc):
        self.W, self.H = W, H
        cfg = ep.get("figura", {})
        px = cfg.get("tam_letra", 0.0165) * (H if H > W else unidad(W, H) * 0.78)  # apaisado: mismas filas que en vertical
        self.f = fuente(cfg.get("fuente", "AnonymousPro-Bold.ttf"), px)
        cw = self.f.getlength("M")
        ch = px * cfg.get("interlineado", 1.08)
        frase = ep["frase_tinta"] if "frase_tinta" in ep else ep["frase"].replace("\n", " ")
        flujo = (frase.strip() + cfg.get("separador", " · ")).upper() if cfg.get("mayusculas", True) else frase.strip() + cfg.get("separador", " · ")
        clave = ep.get("palabra_clave", "").upper() if cfg.get("mayusculas", True) else ep.get("palabra_clave", "")
        self.celdas = []  # (x, y, char, es_clave)
        k = 0
        filas = np.arange(ch * 0.5, H, ch)
        for y in filas:
            fila = mascara[int(y)]
            x = cw * 0.5
            # tramos dentro de la máscara: el flujo continúa de un tramo al siguiente
            while x < W - cw * 0.5:
                if fila[int(x)] > 0.5:
                    self.celdas.append([x, y, flujo[k % len(flujo)], k % len(flujo)])
                    k += 1
                x += cw
        # marcar las posiciones que pertenecen a la palabra clave dentro del flujo
        idx_clave = set()
        if clave:
            p = flujo.find(clave)
            while p >= 0:
                idx_clave.update(range(p, p + len(clave)))
                p = flujo.find(clave, p + 1)
        for c in self.celdas:
            c[3] = c[3] in idx_clave
        self.n = len(self.celdas)
        # atlas de glifos
        self.glifos = {}
        for c in set(cc[2] for cc in self.celdas):
            im = Image.new("L", (int(cw * 1.6) + 2, int(px * 1.6) + 2), 0)
            ImageDraw.Draw(im).text((1, 1), c, font=self.f, fill=255)
            self.glifos[c] = np.asarray(im, np.float32) / 255.0
        self.gw, self.gh = int(cw * 1.6) + 2, int(px * 1.6) + 2
        r = np.random.default_rng(ep.get("semilla", 1) + 9)
        xy = np.array([[c[0], c[1]] for c in self.celdas], np.float32)
        self.xy = xy
        # luz: borde frontal + luz de arriba a la derecha + luminancia de la nebulosa
        mb = cv2.GaussianBlur(mascara, (0, 0), W * 0.03)
        gx = cv2.Sobel(mb, cv2.CV_32F, 1, 0, ksize=5); gy = cv2.Sobel(mb, cv2.CV_32F, 0, 1, ksize=5)
        luz_dir = np.array(cfg.get("luz", [0.75, -0.65]), np.float32)
        rim = np.clip(-(gx * luz_dir[0] + gy * luz_dir[1]) * 25, 0, 1)
        dist = cv2.distanceTransform((mascara > 0.5).astype(np.uint8), cv2.DIST_L2, 5)
        dist = dist / (dist.max() + 1e-6)
        yy = np.clip(xy[:, 1].astype(int), 0, H - 1); xx = np.clip(xy[:, 0].astype(int), 0, W - 1)
        nl = neb.lum[yy + neb.M, xx + neb.M]
        self.luz = np.clip(0.55 + 0.6 * rim[yy, xx] + 0.25 * (1 - dist[yy, xx]) + 0.5 * nl, 0.35, 1.0)
        self.color = neb.base[yy + neb.M, xx + neb.M] * 0.35 + 0.65  # tinta casi blanca teñida por la nebulosa
        self.es_clave = np.array([c[3] for c in self.celdas], bool)
        self.fase = r.random(self.n).astype(np.float32) * 6.28
        self.vel = (1.0 + 2.0 * r.random(self.n)).astype(np.float32)
        # origen de la condensación: puntos dispersos por toda la pantalla
        self.orig = np.stack([r.random(self.n) * W, r.random(self.n) * H], 1).astype(np.float32)
        cen = xy.mean(0)
        d = np.linalg.norm(xy - cen, axis=1)
        self.retraso = (d / (d.max() + 1e-6)) * 0.40 - 0.10 + r.random(self.n) * 0.25  # algunas ya vuelan en el cuadro 0

    def capa(self, t, T, acento, c_tinta):
        """Devuelve (rgb, alfa) de la capa de letras."""
        rgb = np.zeros((self.H, self.W, 3), np.float32)
        al = np.zeros((self.H, self.W), np.float32)
        c0, c1 = T.get("condensa", [0.0, 2.6])
        u = (t - c0) / max(1e-3, c1 - c0)
        rev = T.get("revela", 1e9)
        kr = ease((t - rev) / 0.6)
        ola_y = self.H * (1.1 - ((t - c1) * 0.18 % 1.4))
        tinta = hexrgb(c_tinta) if c_tinta else None
        for i in range(self.n):
            ui = ease((u - self.retraso[i]) / 0.55) if u < 1.6 else 1.0
            if u - self.retraso[i] < -0.25:
                continue
            x, y = self.orig[i] * (1 - ui) + self.xy[i] * ui
            a = self.luz[i] * (0.78 + 0.22 * math.sin(t * self.vel[i] + self.fase[i]))
            a *= 1 + 0.55 * math.exp(-((y - ola_y) / (self.H * 0.06)) ** 2)
            a *= (0.85 + 0.15 * ui)
            col = self.color[i] if tinta is None else tinta
            if self.es_clave[i]:
                col = col * (1 - kr) + acento * kr
                a = a * (1 - kr) + min(1.0, a * 1.6 + 0.35) * kr
            else:
                a *= 1 - 0.30 * kr
            g = self.glifos[self.celdas[i][2]]
            xi, yi = int(x - self.gw * 0.3), int(y - self.gh * 0.45)
            if xi < 0 or yi < 0 or xi + self.gw > self.W or yi + self.gh > self.H:
                continue
            ga = g * min(1.0, a)
            sl = (slice(yi, yi + self.gh), slice(xi, xi + self.gw))
            al[sl] = np.maximum(al[sl], ga)
            rgb[sl] = rgb[sl] * (1 - ga[..., None]) + col[None, None, :] * ga[..., None]
        return rgb, al


# ----------------------------------------------------------------------------- textos
def bloque_texto(W, H, lineas, f, color, y, inter=1.18, sombra=True, x=0.5, ancho=0.92):
    """Líneas centradas en x (fracción del ancho); si una no cabe en `ancho`, se encoge el bloque."""
    m = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(m)
    mx = max(d.textlength(ln, font=f) for ln in lineas)
    if mx > ancho * W:
        f = f.font_variant(size=max(8, int(f.size * ancho * W / mx)))
    px = f.size
    yy = y * H
    for ln in lineas:
        w = d.textlength(ln, font=f)
        d.text((x * W - w / 2, yy), ln, font=f, fill=255)
        yy += px * inter
    return np.asarray(m, np.float32) / 255.0


class Toma:
    """Persona filmada a contraluz, llena de palabras."""
    def __init__(self, ep, base, W, H, horiz):
        c = ep["toma"]; self.c, self.W, self.H, self.ep = c, W, H, ep
        ruta = lambda x: x if os.path.isabs(x) else os.path.join(base, x)
        if not os.path.exists(ruta(c["video"])):
            raise SystemExit(f"Falta {ruta(c['video'])}. Si es el ejemplo de la skill, bájalo con: python3 scripts/bajar_material.py")
        self.v = cv2.VideoCapture(ruta(c["video"])); self.fps = self.v.get(5) or 24; self.n = int(self.v.get(7)); self.k = -1; self.buf = {}
        self.w0, self.h0 = int(self.v.get(3)), int(self.v.get(4))
        S = json.load(open(ruta(c["silueta"]))); self.cl = S["claves"]; self.K = np.array([q["k"] for q in self.cl], np.float64)
        e = c.get("horizontal" if horiz else "vertical", {}); self.s = max(W / self.w0, H / self.h0) * e.get("zoom", 1.0)
        self.x0 = (self.w0 * self.s - W) * e.get("centro_x", 0.5); self.y0 = (self.h0 * self.s - H) * e.get("centro_y", 0.5)
        # escala y lugar del cuerpo en cada silueta: ancho de hombros, eje y coronilla, con curvas suaves
        q = []
        for m in self.cl:
            P = np.array(m["p"]) * [self.w0, self.h0]; top = P[:, 1].min(); alto = self.h0 - top
            to = P[(P[:, 1] > top + 0.30 * alto) & (P[:, 1] < top + 0.55 * alto)]; q.append([to[:, 0].max() - to[:, 0].min(), (to[:, 0].max() + to[:, 0].min()) / 2, top])
        q = np.array(q); kk = self.K / self.n; self.fit = [np.polyfit(kk, q[:, j], 3) for j in range(3)]
        ok = np.ones(len(kk), bool)                                # coronilla: descarta calcos que se fugaron hacia arriba (marco, poste)
        for _ in range(5):
            e = q[:, 2] - np.polyval(np.polyfit(kk[ok], q[ok, 2], 2), kk); ok = e > -max(0.004 * self.h0, np.median(np.abs(e[ok])))
        self.fit[2] = np.polyfit(kk[ok], q[ok, 2], 2); self.sdf = {}
        # hoja de letras: rejilla monoespaciada fija, en unidades del ancho de hombros
        f = ep.get("figura", {}); filas = f.get("filas", 46); self.R = 900      # px de la hoja por ancho de hombros
        px = int(self.R / f.get("letras_por_hombros", 26) / 0.545); ft = fuente(f.get("fuente", "AnonymousPro-Bold.ttf"), px); cw = ft.getlength("M"); ch = px * f.get("interlineado", 1.0)
        fr = (ep.get("frase_tinta", ep["frase"]).replace("\n", " ").strip() + f.get("separador", " · ")).upper(); cla = ep.get("palabra_clave", "").upper()
        en = set(); i = fr.find(cla) if cla else -1
        while i >= 0:
            en.update(range(i, i + len(cla))); i = fr.find(cla, i + 1)
        self.A, self.B = int(self.R * 1.9), int(self.R * 3.3); im = [Image.new("L", (self.A, self.B), 0) for _ in range(2)]; d = [ImageDraw.Draw(x) for x in im]
        nc, nf = int(self.A / cw), int(self.B / ch); rng = np.random.default_rng(ep.get("semilla", 1))
        self.fase = rng.random((nf, nc)).astype(np.float32) * 6.28
        ic = fr.find(cla) if cla else 0; hom = f.get("letras_por_hombros", 26); c0 = int(nc / 2 - hom / 2)
        for y in range(nf):
            # cada renglón arranca en otro punto de la frase; en dos de cada tres la palabra clave cae entera dentro del cuerpo
            q = int(rng.integers(c0 + 3, max(c0 + 4, c0 + hom - len(cla) - 2))) if y % 3 != 1 else int(rng.integers(0, nc)); k = ic - q
            for x in range(nc):
                j = (k + x) % len(fr); d[1 if j in en else 0].text((x * cw, y * ch), fr[j], font=ft, fill=255)
        self.ini = np.clip(0.55 * np.arange(nf)[:, None] / nf + rng.random((nf, nc)) * 0.45, 0, 1).astype(np.float32)   # se escriben de la cabeza hacia abajo
        self.cel = (cw, ch); self.hojas = [np.asarray(x) for x in im]
        self.n_letras = nc * nf

    def crudo(self, k):
        k = max(0, min(self.n - 1, k))
        while self.k < k:
            ok, f = self.v.read()
            if not ok:
                break
            self.k += 1; self.buf[self.k] = f
            for z in [z for z in self.buf if z < self.k - 2]:
                self.buf.pop(z)
        if k not in self.buf and k < self.k - 2:
            self.v.set(cv2.CAP_PROP_POS_FRAMES, k); self.k = k - 1; self.buf = {}; return self.crudo(k)
        return self.buf.get(k, self.buf[max(self.buf)])

    def distancia(self, i):
        if i not in self.sdf:
            h, w = self.H // 2, self.W // 2; P = (np.array(self.cl[i]["p"]) * [self.w0, self.h0] * self.s - [self.x0, self.y0]) / 2
            m = np.zeros((h, w), np.uint8); cv2.fillPoly(m, [np.round(P * 16).astype(np.int32)], 1, cv2.LINE_8, 4)
            self.sdf[i] = cv2.distanceTransform(m, cv2.DIST_L2, 5) - cv2.distanceTransform(1 - m, cv2.DIST_L2, 5)
            for z in [z for z in self.sdf if abs(z - i) > 2]:
                self.sdf.pop(z)
        return self.sdf[i]

    def cuadro(self, t):
        fr = self.c.get("frena")                                   # [a, b]: el acercamiento se va frenando entre a y b (s) y casi se detiene
        if fr and t > fr[0]:
            a, b = fr; q = min(t, b) - a; t = a + q - 0.45 * q * q / (b - a) + 0.1 * max(0.0, t - b)
        x = min(self.n - 1.001, t * self.c.get("vel", 1.0) * self.fps); k = int(x); u = x - k
        a = self.crudo(k); b = self.crudo(k + 1); im = cv2.addWeighted(a, 1 - u, b, u, 0) if u > 0.02 else a
        im = cv2.warpAffine(im, np.float32([[self.s, 0, -self.x0], [0, self.s, -self.y0]]), (self.W, self.H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        g = cv2.cvtColor(im, cv2.COLOR_BGR2RGB).astype(np.float32) / 255; L = (g @ np.array([.30, .59, .11], np.float32))[..., None]
        c = self.c; g = L + (g - L) * c.get("saturacion", 0.6); g = np.clip((g - 0.5) * c.get("contraste", 1.1) + 0.5, 0, 1) * c.get("exposicion", 0.7)
        g = g * (1 - L) * np.array(c.get("tinte_sombras", [0.92, 1.0, 1.08]), np.float32) + g * L * np.array(c.get("tinte_altas", [1.05, 1.0, 0.90]), np.float32)
        i = int(np.clip(np.searchsorted(self.K, x, side="right") - 1, 0, len(self.K) - 2)); q = float(np.clip((x - self.K[i]) / (self.K[i + 1] - self.K[i]), 0, 1))
        d = cv2.resize(self.distancia(i) * (1 - q) + self.distancia(i + 1) * q, (self.W, self.H), interpolation=cv2.INTER_LINEAR) * 2
        return g, d, x / self.n

    def letras(self, t, d, z, T, acento, tinta):
        ho, cx, top = (np.polyval(f, z) for f in self.fit); s = ho * self.s / self.R
        M = np.float32([[s, 0, cx * self.s - self.x0 - s * self.A / 2], [0, s, top * self.s - self.y0 - s * self.R * 0.03]])
        N, C = (cv2.warpAffine(h, M, (self.W, self.H), flags=cv2.INTER_AREA).astype(np.float32) / 255 for h in self.hojas)
        cw, ch = self.cel; Mc = M @ np.float32([[cw, 0, 0], [0, ch, 0], [0, 0, 1]]); Mc[:, 2] += Mc[:, :2] @ np.float32([0.5, 0.5]) - 0
        ini = cv2.warpAffine(self.ini, Mc, (self.W, self.H), flags=cv2.INTER_NEAREST); fa = cv2.warpAffine(self.fase, Mc, (self.W, self.H), flags=cv2.INTER_NEAREST)
        c0, c1 = T.get("condensa", [0.0, 2.6]); sale = np.clip(((t - c0) / max(1e-3, c1 - c0) + 0.12 - ini * 0.9) / 0.16, 0, 1)
        U = min(self.W, self.H); dentro = np.clip(d / (U * 0.004), 0, 1)
        orilla = np.exp(-np.maximum(d, 0) / (U * 0.035)); y = np.arange(self.H, dtype=np.float32)[:, None] / self.H; f = self.ep.get("figura", {})
        dentro = dentro * np.clip((y * self.H - (top * self.s - self.y0) - U * 0.010) / (U * 0.006), 0, 1)
        y0, y1 = f.get("desvanece", [0.80, 1.02]); baja = np.clip((y1 - y) / (y1 - y0), 0, 1)
        ola = np.exp(-((y - (1.15 - ((t - c1) * 0.16) % 1.5)) / 0.07) ** 2) if t > c1 else 0
        luz = (f.get("luz_base", 0.50) + 0.50 * orilla + 0.35 * ola) * (0.86 + 0.14 * np.sin(t * 1.7 + fa))
        kr = ease((t - T.get("revela", 1e9)) / 0.7); a = dentro * sale * baja
        aN = np.clip(N * luz * (1 - f.get("baja_al_revelar", 0.62) * kr), 0, 1) * a; aC = np.clip(C * (luz * (1 - kr) + 1.0 * kr), 0, 1) * a
        al = np.maximum(aN, aC); col = tinta * (1 - kr) + acento * kr
        return (aN[..., None] * tinta + aC[..., None] * col) / np.maximum(aN + aC, 1e-4)[..., None], al


class Motor:
    def __init__(self, ep, escala=1.0, base="."):
        self.ep = ep
        if ep.get("formato"):  # "formato": "16:9" manda sobre W/H
            ep["W"], ep["H"] = tam_formato(ep["formato"])
        self.W = int(ep.get("W", 1080) * escala) // 2 * 2
        self.H = int(ep.get("H", 1920) * escala) // 2 * 2
        self.horiz = self.W > self.H * 1.2
        extra = ep.pop("horizontal", {})
        if self.horiz:  # figura a la izquierda, frase a la derecha
            if ep.get("silueta"):
                ep["silueta"] = dict(ep["silueta"], caja=[0.12, 0.13, 0.33, 0.74])
            ep["x_frase"], ep["y_frase"] = 0.70, 0.40
            ep.update(extra)
        self.fps = ep.get("fps", 30)
        self.dur = ep["duracion"]
        sem = ep.get("semilla", 1)
        self.toma = Toma(ep, base, self.W, self.H, self.horiz) if ep.get("toma") else None
        self.neb = None if self.toma else Nebulosa(ep.get("nebulosa", {}), self.W, self.H, sem)
        if not self.toma:
            self._figura_dibujada(ep, escala)
        self._textos(ep)

    def _figura_dibujada(self, ep, escala):
        self.masc = mascara_silueta(ep.get("silueta", {}), self.W, self.H)
        self.letras = Letras(ep, self.masc, self.neb, self.W, self.H, escala)
        print(f"letras en la figura: {self.letras.n}", file=sys.stderr)
        self.halo = cv2.GaussianBlur(self.masc, (0, 0), min(self.W, self.H) * 0.06)  # halo de la figura (fijo)

    def _textos(self, ep):
        self.acento = hexrgb(ep.get("color_acento", "#FFD27A"))
        S = unidad(self.W, self.H)  # = alto en vertical
        xf = ep.get("x_frase", 0.5)
        self.tarjetas = []
        for tj in ep.get("tarjetas", []):
            f = fuente(tj.get("fuente", ep.get("fuente_frase", "CrimsonText-SemiBold.ttf")), tj.get("tam", 0.034) * ep.get("escala_frase", 1) * S)
            m = bloque_texto(self.W, self.H, tj["texto"].split("\n"), f, None, tj.get("y", ep.get("y_frase", 0.79)), x=xf, ancho=0.92 if not self.horiz else 2 * min(xf, 1 - xf) - 0.06)
            self.tarjetas.append((tj, m))
        cab = ep.get("cabecera", {})
        self.cab = []
        if cab:
            f1 = fuente(cab.get("fuente", "Poppins-Light.ttf"), cab.get("tam", 0.0175) * S)
            txt = cab.get("serie", "SEÑAL") + "  ·  N.º " + str(ep.get("numero", 1)).zfill(3)
            txt = " ".join(txt)  # tracking abierto
            self.cab.append((bloque_texto(self.W, self.H, [txt], f1, None, cab.get("y", 0.06)), hexrgb(cab.get("color", "#E9E4FF")), cab.get("opacidad", 0.85)))
            if cab.get("sub"):
                f2 = fuente(cab.get("fuente_sub", "CormorantGaramond.ttf"), cab.get("tam_sub", 0.022) * S)
                self.cab.append((bloque_texto(self.W, self.H, [cab["sub"]], f2, None, cab.get("y", 0.06) + 0.028 * S / self.H), hexrgb(cab.get("color", "#E9E4FF")), 0.7))
        pie = ep.get("pie")
        self.pie = None
        if pie:
            f3 = fuente("Poppins-Light.ttf", ep.get("tam_pie", 0.016) * S)
            self.pie = bloque_texto(self.W, self.H, [pie], f3, None, ep.get("y_pie", 0.935), x=ep.get("x_pie", 0.5))
        y = np.linspace(0, 1, self.H, dtype=np.float32)[:, None]
        yf = ep.get("y_frase", 0.79)
        self.velo = (np.exp(-((y - (yf + 0.03)) / 0.10) ** 2) * 0.45)  # oscurece detrás de la frase
        if self.horiz:  # en apaisado el velo es una mancha detrás de la columna de la frase, no una franja
            x = np.linspace(0, 1, self.W, dtype=np.float32)[None, :]
            self.velo = np.exp(-((y - (yf + 0.07)) / 0.20) ** 2) * np.exp(-((x - xf) / 0.24) ** 2) * ep.get("velo_frase", 0.45)
        self.velo_cab = np.exp(-(y / (cab.get("y", 0.06) + 0.06)) ** 2) * cab.get("velo", 0) if cab else None  # cielo claro detrás de la cabecera

    def cuadro(self, i):
        t = i / self.fps
        T = self.ep.get("tiempos", {})
        if self.toma:
            img, d, z = self.toma.cuadro(t)
            rgb, al = self.toma.letras(t, d, z, T, self.acento, hexrgb(self.ep.get("figura", {}).get("color_tinta") or "#EDE6D6"))
            return self._componer(img, rgb, al, t, i, T)
        img, _ = self.neb.cuadro(t)
        halo = self.halo
        k_cond = ease((t - T.get("condensa", [0, 2.6])[0]) / 2.0)
        img = img * (1 - self.ep.get("oscurecer_figura", 0.55) * self.masc[..., None] * k_cond) + halo[..., None] * hexrgb(self.ep.get("color_halo", "#6B5BD6")) * 0.35 * k_cond
        rgb, al = self.letras.capa(t, T, self.acento, self.ep.get("figura", {}).get("color_tinta"))
        return self._componer(img, rgb, al, t, i, T)

    def _componer(self, img, rgb, al, t, i, T):
        # brillo de las letras (glow aditivo a media resolución)
        sm = cv2.resize(al, (self.W // 2, self.H // 2), interpolation=cv2.INTER_AREA)
        smc = cv2.resize(rgb * al[..., None], (self.W // 2, self.H // 2), interpolation=cv2.INTER_AREA)
        c = min(self.W, self.H)
        glow = cv2.GaussianBlur(smc, (0, 0), c * 0.004) * 0.9 + cv2.GaussianBlur(smc, (0, 0), c * 0.015) * 0.6
        glow = cv2.resize(glow, (self.W, self.H), interpolation=cv2.INTER_LINEAR)
        img = img + glow * self.ep.get("brillo", 1.0)
        img = img * (1 - al[..., None]) + rgb * al[..., None]
        # velo para la frase + tarjetas con corte seco
        if self.tarjetas:
            img = img * (1 - self.velo[..., None])
        if self.velo_cab is not None:
            img = img * (1 - self.velo_cab[..., None])
        for tj, m in self.tarjetas:
            if tj["t0"] <= t < tj["t1"]:
                col = hexrgb(tj.get("color", self.ep.get("color_frase", "#C9C2FF")))
                sh = cv2.GaussianBlur(m, (0, 0), min(self.W, self.H) * 0.006)
                img = img * (1 - 0.6 * sh[..., None])
                img = img * (1 - m[..., None]) + col * m[..., None]
        for m, col, op in self.cab:
            k = ease(t / 0.25) * op  # la serie se reconoce desde el cuadro 0
            img = img * (1 - m[..., None] * k) + col * m[..., None] * k
        if self.pie is not None:
            k = self.ep.get("opacidad_pie", 0.7) * ease((t - T.get("pie", 0)) / 0.5)
            if k > 0:
                img = img * (1 - 0.6 * k * cv2.GaussianBlur(self.pie, (0, 0), min(self.W, self.H) * 0.006)[..., None])
            img = img * (1 - self.pie[..., None] * k) + self.pie[..., None] * k * hexrgb(self.ep.get("color_pie", "#E9E4FF"))
        g = self.ep.get("grano", 0.02)
        if g:
            r = np.random.default_rng(i)
            gr = cv2.resize(r.normal(0, 1, (self.H // 2, self.W // 2)).astype(np.float32), (self.W, self.H))
            img = img + gr[..., None] * g
        return np.clip(img, 0, 1)


def main():
    a = sys.argv[1:]
    ep = json.load(open(a[0]))
    if "--formato" in a:
        ep["formato"] = a[a.index("--formato") + 1]
    esc = float(a[a.index("--escala") + 1]) if "--escala" in a else 1.0
    mot = Motor(ep, esc, os.path.dirname(os.path.abspath(a[0])))
    if "--hoja" in a:
        L = []
        for t in np.arange(0.1, mot.dur, mot.dur / 12):
            q = (mot.cuadro(int(t * mot.fps))[..., ::-1] * 255).astype(np.uint8); w = 480 if mot.horiz else 300; q = cv2.resize(q, (w, round(w * mot.H / mot.W)), interpolation=cv2.INTER_AREA)
            cv2.putText(q, f"{t:.1f}s", (6, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 255, 255), 1, cv2.LINE_AA); L.append(q)
        c = 4 if mot.horiz else 6; cv2.imwrite(a[1], np.vstack([np.hstack(L[k:k + c]) for k in range(0, 12, c)]), [1, 88]); return
    if "--cuadro" in a:
        T = float(a[a.index("--cuadro") + 1])
        Image.fromarray((mot.cuadro(int(T * mot.fps)) * 255).astype(np.uint8)).save(a[1])
        return
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{mot.W}x{mot.H}",
           "-r", str(mot.fps), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", str(ep.get("crf", 18)), "-pix_fmt", "yuv420p", a[1]]
    pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(int(mot.dur * mot.fps)):
        pr.stdin.write((mot.cuadro(i) * 255).astype(np.uint8).tobytes())
        if i % 30 == 0:
            print(f"  {i / mot.fps:5.1f}s", file=sys.stderr, flush=True)
    pr.stdin.close(); pr.wait()


if __name__ == "__main__":
    main()
