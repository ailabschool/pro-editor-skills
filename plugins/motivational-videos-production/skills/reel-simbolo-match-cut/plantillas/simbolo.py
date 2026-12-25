#!/usr/bin/env python3
"""Plantilla «símbolo al centro y match cut al objeto final».

Cada plano es una imagen (o secuencia) en la que se detecta un símbolo (círculo, línea, mancha
de color, objeto, logotipo). El motor escala/traslada (y si se pide, rota) cada plano para que su
símbolo caiga EXACTAMENTE en el «ancla» de pantalla. Así los cortes rápidos se leen como un
solo símbolo que atraviesa mundos y el último corte aterriza en el logotipo u objeto final.

Uso:
  python3 simbolo.py proyecto.json                  # render -> video mudo + eventos
  python3 simbolo.py proyecto.json --preview 0.33   # baja resolución
  python3 simbolo.py proyecto.json --frame 3.2      # cuadro suelto
  python3 simbolo.py proyecto.json --hoja           # hoja de alineación (detección por plano + resultado alineado)
  python3 simbolo.py proyecto.json --medir          # cuántos px se mueve y cambia de tamaño el símbolo en cada corte
  python3 simbolo.py proyecto.json --cuadros 20     # hoja de cuadros ya compuestos
  python3 simbolo.py proyecto.json --formato 16:9   # horizontal 1920x1080 (9:16 | 16:9 | 1:1 | 4:5 | ANCHOxALTO)

Tomas filmadas: un plano puede ser {"video": "x.mp4", "desde": s, "vel": 1}. El símbolo se detecta en varios cuadros y se
le ajusta una trayectoria suave, así una luna que cruza el cuadro o un reloj al que la cámara se acerca quedan clavados.
"etiqueta": {...} imprime tu marca en un círculo (la etiqueta de un disco) que gira y frena derecha.

Formato: "salida": {"ancho", "alto"} o {"formato": "16:9"} o --formato (que manda). En horizontal el símbolo sigue al
centro (su tamaño es fracción del lado corto) y los textos pasan a los costados: los que iban arriba del símbolo, a
la columna izquierda; los de abajo, a la derecha, la izquierda un poco arriba del ancla y la derecha un poco abajo. Las imágenes verticales que no cubren el cuadro
se completan a los lados con su borde extendido y desenfocado (no con reflejo). Un texto con "x" propia o con
"horizontal": {"x", "y", "tam"} se queda donde diga.
Correcciones manuales: alineacion.json junto al proyecto ({"ruta.png": {"cx":..,"cy":..,"tam":..,"angulo":..}} en px).
"""
import glob, json, math, os, subprocess, sys
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from alinear import detectar, matriz, depurar  # noqa: E402

AQUI = os.path.dirname(os.path.abspath(__file__))
FUENTES = os.path.join(AQUI, "..", "assets", "fuentes")


def hex2rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def fuente(nombre, px):
    for c in (nombre, os.path.join(FUENTES, nombre)):
        if c and os.path.isfile(c):
            return ImageFont.truetype(c, px)
    return ImageFont.truetype(os.path.join(FUENTES, "InstrumentSerif-Regular.ttf"), px)


FORMATOS = {"9:16": (1080, 1920), "16:9": (1920, 1080), "1:1": (1080, 1080), "4:5": (1080, 1350)}


def tam_formato(f):
    if f in FORMATOS:
        return FORMATOS[f]
    a, b = f.lower().split("x")
    return int(a), int(b)


class Proyecto:
    def __init__(self, ruta, escala=1.0, formato=None):
        self.ruta = os.path.abspath(ruta)
        self.base = os.path.dirname(self.ruta)
        self.cfg = json.load(open(ruta))
        s = self.cfg["salida"]
        if formato or s.get("formato"):  # --formato o "salida": {"formato": "16:9"} mandan sobre ancho/alto
            s["ancho"], s["alto"] = tam_formato(formato or s["formato"])
        self.W, self.H = int(s.get("ancho", 1080) * escala) // 2 * 2, int(s.get("alto", 1920) * escala) // 2 * 2
        self.horiz = self.W > self.H
        for k, v in self.cfg.get("horizontal" if self.horiz else "vertical", {}).items():   # "horizontal": {"ancla": {...}} pisa solo ahí
            self.cfg[k] = {**self.cfg.get(k, {}), **v} if isinstance(v, dict) else v
        self.U = self.H if not self.horiz else self.H * 16 / 9   # base del tamaño de texto (= alto en vertical)
        self.fps = s.get("fps", 30)
        r = self.cfg.get("ritmo", {})
        self.tb = 60.0 / r["bpm"] if r.get("bpm") else None
        # marco: imagen a pantalla completa o banda horizontal con barras
        m = self.cfg.get("marco", {"tipo": "completo"})
        if m.get("tipo") == "banda":
            bw = self.W
            bh = int(round(bw / m.get("aspecto", 1.5))) // 2 * 2
            if bh > self.H:  # cuadro más apaisado que la banda: barras a los lados
                bh = self.H; bw = int(round(bh * m.get("aspecto", 1.5))) // 2 * 2
            self.area = ((self.W - bw) // 2, (self.H - bh) // 2, bw, bh)
        else:
            self.area = (0, 0, self.W, self.H)
        self.color_marco = hex2rgb(m.get("color", "#000000"))
        self.manual = {}
        mp = os.path.join(self.base, "alineacion.json")
        if os.path.exists(mp):
            self.manual = json.load(open(mp))
        self.cache_img = {}
        self.cache_geo = {}
        for q in self.cfg["planos"]:      # "horizontal"/"vertical" dentro de un plano: otra toma o encuadre solo en ese formato
            extra = q.get("horizontal" if self.horiz else "vertical"); q.pop("horizontal", None); q.pop("vertical", None); q.update(extra or {})
        self._tiempos()
        self._grano = None
        self._textos_horizontal()

    def _textos_horizontal(self):
        """Horizontal: los textos que en vertical van arriba/abajo del símbolo pasan a las columnas izquierda/derecha,
        centrados a la altura del ancla y conservando en px la separación que tenían entre sí."""
        txs = self.cfg.get("textos", [])
        for tx in txs:
            extra = tx.pop("horizontal", None)
            if self.horiz and extra:
                tx.update(extra); tx["_fijo"] = True
        if not self.horiz or self.cfg["salida"].get("textos_a_los_lados", True) is False:
            return
        a = self.ancla({})
        izq, der = a["cx"] - a["tam"] / 2, a["cx"] + a["tam"] / 2
        cy_v = self.cfg.get("ancla", {}).get("cy", 0.5)
        for lado in (0, 1):
            g = [tx for tx in txs if "x" not in tx and not tx.get("_fijo") and (tx.get("y", 0.5) >= cy_v) == bool(lado)]
            if not g:
                continue
            ys = sorted(set(tx.get("y", 0.5) for tx in g)); ym = (ys[0] + ys[-1]) / 2
            x0, x1 = (0, izq) if lado == 0 else (der, self.W)
            for tx in g:
                tx["_xh"] = (x0 + x1) / 2
                # la columna izquierda sube y la derecha baja 0.17 del alto: no pisan un hilo que cruce por el ancla
                tx["_yh"] = a["cy"] + (0.17 if lado else -0.17) * self.H + (tx.get("y", 0.5) - ym) * self.U
                tx["_maxw"] = (x1 - x0) * 0.86

    # ---------------- tiempos
    def D(self, v):
        """duración: número (s), «4f» (cuadros) o «b0.5» (tiempos)."""
        if isinstance(v, str):
            if v.endswith("f"):
                return float(v[:-1]) / self.fps
            if v.startswith("b"):
                return float(v[1:]) * self.tb
        return float(v)

    def _tiempos(self):
        t = 0.0
        expand = []
        for p in self.cfg["planos"]:
            if "rafaga" in p:  # atajo: lista de imágenes con la misma duración y simbolo
                for img in sorted(sum([glob.glob(os.path.join(self.base, g)) for g in p["rafaga"]], [])):
                    q = {k: v for k, v in p.items() if k != "rafaga"}
                    q["imagen"] = os.path.relpath(img, self.base)
                    expand.append(q)
            else:
                expand.append(p)
        self.planos = expand
        for p in self.planos:
            p["_ini"] = t
            t += self.D(p.get("dur", "4f"))
            p["_fin"] = t
        self.dur = self.cfg["salida"].get("duracion", t)

    def T(self, v):
        """tiempo absoluto: número (s), «p12» (inicio del plano 12, base 1), «p12+0.3», «b8»."""
        if isinstance(v, str):
            if v.startswith("p"):
                partes = v[1:].replace("-", "+-").split("+")
                k = int(partes[0])
                base = self.planos[k - 1]["_ini"] if k <= len(self.planos) else self.planos[-1]["_fin"]
                return base + sum(float(x) for x in partes[1:] if x)
            if v.startswith("b"):
                return float(v[1:]) * self.tb + self.cfg.get("ritmo", {}).get("desfase", 0)
            if v == "fin":
                return self.dur
        return float(v)

    # ---------------- imágenes y símbolos
    def frames_de(self, p):
        if "secuencia" in p:
            return sorted(glob.glob(os.path.join(self.base, p["secuencia"])))
        if "video" in p:
            return [os.path.join(self.base, p["video"])]
        return [os.path.join(self.base, p["imagen"])]

    def leer(self, ruta, fondo=None):
        k = (ruta, fondo)
        if k not in self.cache_img:
            im = cv2.imread(ruta, cv2.IMREAD_UNCHANGED)
            if im is None:
                raise FileNotFoundError(ruta)
            if im.ndim == 2:
                im = cv2.cvtColor(im, cv2.COLOR_GRAY2BGR)
            self.cache_img[k] = im
            if len(self.cache_img) > 60:
                self.cache_img.pop(next(iter(self.cache_img)))
        return self.cache_img[k]

    # ---------------- tomas filmadas
    def abrir(self, ruta):
        if not hasattr(self, "_vid"):
            self._vid = {}
        if ruta not in self._vid:
            if not os.path.exists(ruta):
                raise SystemExit(f"Falta {ruta}. Si es el ejemplo de la skill, bájalo con: python3 scripts/bajar_material.py")
            c = cv2.VideoCapture(ruta)
            self._vid[ruta] = {"c": c, "fps": c.get(cv2.CAP_PROP_FPS) or 24, "n": int(c.get(cv2.CAP_PROP_FRAME_COUNT)), "k": -1, "f": None}
        return self._vid[ruta]

    def cuadro_video(self, ruta, k):
        v = self.abrir(ruta); k = max(0, min(v["n"] - 1, k))
        if k < v["k"] or k > v["k"] + 40:
            v["c"].set(cv2.CAP_PROP_POS_FRAMES, k); v["k"] = k - 1
        while v["k"] < k:
            ok, f = v["c"].read()
            if not ok:
                break
            v["f"] = f; v["k"] += 1
        return v["f"]

    def cuadro_de(self, p, u):
        """Número de cuadro del video que toca u segundos después de empezar el plano."""
        v = self.abrir(os.path.join(self.base, p["video"]))
        return max(0, min(v["n"] - 1, int((p.get("desde", 0) + u * p.get("vel", 1)) * v["fps"] + 1e-6)))

    def trayectoria(self, ruta, sim):
        """Detecta el símbolo en 14 cuadros de toda la toma y ajusta curvas suaves (grado 2) a su centro y su tamaño."""
        if not hasattr(self, "_tray"):
            self._tray = {}
        key = (ruta, json.dumps(sim, sort_keys=True))
        if key not in self._tray:
            v = self.abrir(ruta); s2 = dict(sim); met = s2.pop("metodo", "circulo")
            if s2.get("claves"):                                 # a mano: [[cuadro, cx, cy, tam], …] en px de la toma
                self._tray[key] = ("claves", np.array(s2["claves"], np.float64), None)
                return self._tray[key]
            a, b = s2.pop("tramo", [0, 1]); pts = []
            for k in np.linspace(a * (v["n"] - 1), b * (v["n"] - 1), 14).astype(int):
                g = detectar(self.cuadro_video(ruta, int(k)), met, **s2)
                if g:
                    pts.append([k, g["cx"], g["cy"], g["tam"]])
            if len(pts) < 5:
                raise RuntimeError(f"No pude seguir el símbolo en {ruta}: ajusta r_min/r_max o escribe \"claves\"")
            P = np.array(pts, np.float64); ok = np.ones(len(P), bool); K = P[:, 0] / v["n"]
            for _ in range(4):                                   # descarta detecciones que no siguen la curva
                C = [np.polyfit(K[ok], P[ok, j], 2) for j in (1, 2, 3)]
                e = np.sqrt(sum((np.polyval(C[j - 1], K) - P[:, j]) ** 2 for j in (1, 2, 3)))
                ok = e <= max(3.0, 2.5 * np.median(e[ok]))
                if ok.sum() < 5:
                    ok = np.argsort(e).argsort() < 5
            self._tray[key] = ("curva", C, P[ok])
        return self._tray[key]

    def geo_video(self, ruta, sim, k):
        t = self.trayectoria(ruta, sim)
        if t[0] == "claves":
            return {**{c: float(np.interp(k, t[1][:, 0], t[1][:, j])) for j, c in ((1, "cx"), (2, "cy"), (3, "tam"))}, "angulo": None, "metodo": "claves"}
        x = k / self.abrir(ruta)["n"]
        return {"cx": float(np.polyval(t[1][0], x)), "cy": float(np.polyval(t[1][1], x)), "tam": float(np.polyval(t[1][2], x)), "angulo": None, "metodo": sim.get("metodo", "circulo") + "+curva"}

    def medir(self):
        """Dónde queda el símbolo en el primer y el último cuadro de cada plano filmado, vuelto a detectar en la toma original."""
        peor = 0; vistos = set()
        for i, p in enumerate(self.planos):
            sim = p.get("simbolo", self.cfg.get("simbolo", {"metodo": "objeto"})); d = self.ancla(p)
            if "video" not in p or "claves" in sim:
                continue
            for et, u in (("entra", 0.0), ("sale", p["_fin"] - p["_ini"] - 1 / self.fps)):
                ruta = os.path.join(self.base, p["video"]); k = self.cuadro_de(p, u)
                if (ruta, k) in vistos:
                    continue
                vistos.add((ruta, k)); s2 = {a: b for a, b in sim.items() if a not in ("metodo", "tramo")}
                g = self.geo_video(ruta, sim, k); real = detectar(self.cuadro_video(ruta, k), sim.get("metodo", "circulo"), **s2)
                if real is None:
                    print(f"  plano {i+1:2d} {et}: sin detección directa"); continue
                e = d["tam"] / g["tam"]; ex = math.hypot(real["cx"] - g["cx"], real["cy"] - g["cy"]) * e; dt = (real["tam"] - g["tam"]) * e
                print(f"  plano {i+1:2d} {et:5s} {os.path.basename(p['video']):16s} centro {ex:4.1f} px   diámetro {dt:+5.1f} px de {d['tam']:.0f}")
                peor = max(peor, ex, abs(dt) / 2)
        print(f"peor desvío: {peor:.1f} px ({100 * peor / self.W:.2f} % del ancho)")

    def etiqueta(self, bgr, p, u, dst):
        """Imprime la marca en el círculo del ancla, girando y frenando derecha; conserva la luz de la foto."""
        e = p["etiqueta"]; D = 1000
        if not hasattr(self, "_etq"):
            self._etq = {}
        key = json.dumps(e, sort_keys=True)
        if key not in self._etq:
            im = Image.new("RGB", (D, D), hex2rgb(e.get("color", "#B4472E"))); d = ImageDraw.Draw(im); t = hex2rgb(e.get("tinta", "#F3E7D0"))
            d.ellipse((26, 26, D - 26, D - 26), outline=t, width=3)
            for tx in e.get("textos", []):
                f = fuente(tx.get("fuente", "InstrumentSerif-Regular.ttf"), int(tx["tam"] * D)); tr = tx.get("tracking", 0) * f.size
                w = sum(d.textlength(c, font=f) for c in tx["texto"]) + tr * (len(tx["texto"]) - 1); x = tx.get("x", 0.5) * D - w / 2
                for c in tx["texto"]:
                    d.text((x, tx["y"] * D), c, font=f, fill=t, anchor="ls"); x += d.textlength(c, font=f) + tr
            d.ellipse((D / 2 - 15, D / 2 - 15, D / 2 + 15, D / 2 + 15), fill=(22, 20, 19))
            a = np.asarray(im)[..., ::-1].astype(np.float32)
            a = a * (1 + cv2.GaussianBlur(np.random.default_rng(4).normal(0, 1, (D, D)).astype(np.float32), (0, 0), 1.2)[..., None] * 0.05)  # fibra del papel
            self._etq[key] = a.astype(np.float32)
        base = self._etq[key]; T = e.get("frena", 2.6); w0 = 360 * e.get("vueltas", 0.9)
        ang = lambda x: -w0 * T / 3 * max(0.0, 1 - x / T) ** 3    # desacelera hasta quedar derecha en t = T
        r = dst["tam"] / 2 * e.get("radio", 1.0); acc = 0
        for j in range(5):                                       # barrido del obturador
            M = cv2.getRotationMatrix2D((D / 2, D / 2), ang(u + j / (self.fps * 10)), 2 * r / D); M[0, 2] += dst["cx"] - D / 2; M[1, 2] += dst["cy"] - D / 2
            acc = acc + cv2.warpAffine(base, M, (self.W, self.H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        acc = acc / 5
        m = np.zeros((self.H, self.W), np.float32); cv2.circle(m, (int(dst["cx"] * 16), int(dst["cy"] * 16)), int(r * 16), 1.0, -1, cv2.LINE_AA, 4)
        m = cv2.GaussianBlur(m, (0, 0), max(0.8, self.W / 1400))[..., None]
        L = cv2.GaussianBlur(cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY).astype(np.float32), (0, 0), r / 6)
        L = np.clip(L / max(1, float(L[m[..., 0] > 0.5].mean())), 0.5, 1.4)[..., None]
        return np.clip(bgr * (1 - m) + acc * L * e.get("luz", 0.85) * m, 0, 255).astype(np.uint8)

    def geo(self, ruta, sim):
        rel = os.path.relpath(ruta, self.base)
        if rel in self.manual:
            g = dict(self.manual[rel]); g["metodo"] = "manual(json)"
            return g
        if sim.get("metodo") == "igual_que":  # misma cámara que otra imagen: reutiliza su geometría
            otra = os.path.join(self.base, sim["imagen"])
            return self.geo(otra, sim.get("simbolo", {"metodo": "objeto"}))
        k = (ruta, json.dumps(sim, sort_keys=True))
        if k not in self.cache_geo:
            sim2 = dict(sim)
            met = sim2.pop("metodo", "objeto")
            g = detectar(self.leer(ruta), met, **sim2)
            if g is None:
                raise RuntimeError(f"No se encontró el símbolo en {rel} con método {met}: corrige en alineacion.json")
            g.pop("mascara", None)
            self.cache_geo[k] = g
        return self.cache_geo[k]

    def ancla(self, p):
        a = dict(self.cfg.get("ancla", {}))
        a.update(p.get("ancla", {}))
        x0, y0, aw, ah = self.area
        lado = aw if not self.horiz else min(aw, ah)   # el tamaño del símbolo es fracción del lado corto
        return {"cx": x0 + a.get("cx", 0.5) * aw, "cy": y0 + a.get("cy", 0.5) * ah, "tam": a.get("tam", 0.5) * lado,
                "angulo": a.get("angulo", 0.0)}

    def plano_en(self, i, t):
        """Imagen RGB (H, W) del plano i en el tiempo absoluto t, ya alineada."""
        p = self.planos[i]
        frames = self.frames_de(p)
        u = t - p["_ini"]
        if len(frames) > 1:
            fs = p.get("fps_secuencia", self.fps)
            idx = min(len(frames) - 1, int(u * fs))
            if p.get("bucle"):
                idx = int(u * fs) % len(frames)
        else:
            idx = 0
        ruta = frames[idx]
        sim = p.get("simbolo", self.cfg.get("simbolo", {"metodo": "objeto"}))
        ref = frames[0] if p.get("detectar", "primero") == "primero" else ruta
        if "video" in p:
            k = self.cuadro_de(p, u); g = self.geo_video(ruta, sim, k); im = self.cuadro_video(ruta, k)
        else:
            g = self.geo(ref, sim); im = self.leer(ruta)
        dst = self.ancla(p)
        # deriva lenta opcional (empuje), alrededor del ancla para no romper el match en el corte
        z = p.get("zoom")
        if z:
            k = (u / max(1e-6, p["_fin"] - p["_ini"]))
            dst = dict(dst); dst["tam"] *= z[0] + (z[1] - z[0]) * k
        if sim.get("metodo") == "linea" or p.get("solo_vertical"):
            # para líneas importa la altura y el ángulo, no el tamaño: escala para cubrir el cuadro
            s = max(self.area[2] / im.shape[1], self.area[3] / im.shape[0]) * p.get("escala_extra", 1.0)
            a = (dst.get("angulo", 0) - (g.get("angulo") or 0)) if p.get("rotar", True) else 0
            M = cv2.getRotationMatrix2D((g["cx"], g["cy"]), -a, s)
            M[0, 2] += (self.area[0] + self.area[2] / 2) - g["cx"]
            M[1, 2] += dst["cy"] - g["cy"]
        else:
            M = matriz(g, dst, rotar=p.get("rotar", False))
        fondo = p.get("fondo")
        if im.shape[2] == 4:  # PNG con alfa (logotipo): se compone sobre su color de fondo
            col = hex2rgb(fondo or "#F2EDE4")[::-1]
            warped = cv2.warpAffine(im, M, (self.W, self.H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
            a = warped[..., 3:4].astype(np.float32) / 255
            base = np.empty((self.H, self.W, 3), np.float32); base[:] = col
            out = warped[..., :3] * a + base * (1 - a)
        else:
            modo = p.get("relleno", self.cfg.get("relleno", "reflejar"))
            msk = None
            if modo == "reflejar" and self.horiz:  # material vertical en cuadro apaisado: el reflejo duplicaría el símbolo
                msk = cv2.warpAffine(np.full(im.shape[:2], 255, np.uint8), M, (self.W, self.H))
            if modo == "reflejar" and msk is not None and msk.min() == 0:
                # «extender»: los costados se llenan con el borde de la imagen estirado y muy desenfocado
                out = cv2.warpAffine(im[..., :3], M, (self.W, self.H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
                lejos = cv2.GaussianBlur(out, (0, 0), self.W / 40)
                k = cv2.GaussianBlur(msk, (0, 0), self.W / 160).astype(np.float32)[..., None] / 255
                k = np.clip(k * 2 - 1, 0, 1)   # la imagen real queda intacta hasta su borde
                out = out * k + lejos * (1 - k)
            elif modo in ("reflejar", "espejo"):   # "espejo" refleja también en horizontal: para texturas sin objeto en la orilla
                out = cv2.warpAffine(im, M, (self.W, self.H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT_101)
            elif modo == "desenfoque":
                fondo_img = cv2.GaussianBlur(cv2.resize(im[..., :3], (self.W, self.H)), (0, 0), self.W / 30)
                warped = cv2.warpAffine(im, M, (self.W, self.H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0))
                msk = cv2.warpAffine(np.full(im.shape[:2], 255, np.uint8), M, (self.W, self.H))
                msk = cv2.GaussianBlur(msk, (0, 0), 3).astype(np.float32)[..., None] / 255
                out = warped * msk + fondo_img * (1 - msk)
            else:  # color
                col = hex2rgb(fondo or "#000000")[::-1]
                out = cv2.warpAffine(im[..., :3], M, (self.W, self.H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT, borderValue=col)
        out = np.clip(out, 0, 255).astype(np.uint8)[..., :3]
        if p.get("luz", 1) != 1 or p.get("color", 1) != 1:       # empareja exposición y color de tomas de distinto origen
            x = out.astype(np.float32) * p.get("luz", 1); gr = x.mean(2, keepdims=True); out = np.clip(gr + (x - gr) * p.get("color", 1), 0, 255).astype(np.uint8)
        if p.get("etiqueta"):
            out = self.etiqueta(out, p, u, dst)
        return cv2.cvtColor(out, cv2.COLOR_BGR2RGB)

    # ---------------- look
    def look(self, rgb, n):
        L = self.cfg.get("look", {})
        x = rgb.astype(np.float32)
        if L.get("desaturar"):
            g = x.mean(2, keepdims=True)
            x = x + (g - x) * L["desaturar"]
        if L.get("calidez"):
            x[..., 0] *= 1 + L["calidez"]; x[..., 2] *= 1 - L["calidez"]
        if L.get("negros"):
            x = L["negros"] * 255 + x * (1 - L["negros"])
        v = L.get("vineta", 0)
        if v:
            if not hasattr(self, "_vin"):
                y, xx = np.mgrid[0:self.H, 0:self.W].astype(np.float32)
                r = np.sqrt(((xx - self.W / 2) / (self.W / 2)) ** 2 + ((y - self.H / 2) / (self.H / 2)) ** 2) / math.sqrt(2)
                self._vin = (1 - v * np.clip(r, 0, 1) ** 2)[..., None]
            x *= self._vin
        gr = L.get("grano", 0)
        if gr:
            if self._grano is None:
                rng = np.random.default_rng(5)
                self._grano = [rng.normal(0, 255 * gr, (self.H // 2, self.W // 2)).astype(np.float32) for _ in range(6)]
            gtile = cv2.resize(self._grano[(n // L.get("grano_cada", 2)) % 6], (self.W, self.H), interpolation=cv2.INTER_LINEAR)
            x += gtile[..., None]
        return np.clip(x, 0, 255).astype(np.uint8)

    # ---------------- texto
    def texto(self, img, tx, t):
        W, H = self.W, self.H
        f = fuente(tx.get("fuente", "InstrumentSerif-Regular.ttf"), max(8, int(tx.get("tam", 0.02) * self.U)))
        d = ImageDraw.Draw(img)
        txt = tx["texto"].upper() if tx.get("mayusculas") else tx["texto"]
        lineas = txt.split("\n")
        xc, yc = tx.get("_xh", tx.get("x", 0.5) * W), tx.get("_yh", tx.get("y", 0.5) * H)
        maxw = tx.get("_maxw", W * 0.94 if self.horiz else None)
        if maxw:  # horizontal: si la línea no cabe en su columna, se encoge
            ancho = max(sum(d.textlength(c, font=f) for c in ln) + tx.get("tracking", 0.0) * f.size * max(0, len(ln) - 1) for ln in lineas)
            if ancho > maxw:
                f = fuente(tx.get("fuente", "InstrumentSerif-Regular.ttf"), max(8, int(f.size * maxw / ancho)))
        tr = tx.get("tracking", 0.0) * f.size
        asc, desc = f.getmetrics()
        lh = (asc + desc) * tx.get("interlineado", 1.1)
        y0 = yc - lh * len(lineas) / 2
        op = 1.0
        fd = tx.get("fundido", 0.25)
        if fd:
            op = max(0.0, min(1.0, (t - self.T(tx["inicio"])) / fd, (self.T(tx["fin"]) - t) / fd))
        capa = Image.new("RGBA", img.size, (0, 0, 0, 0))
        dc = ImageDraw.Draw(capa)
        c = tx.get("color", "auto")
        if c == "auto":  # elige tinta clara u oscura según la luminancia real detrás del texto
            y1, y2 = max(0, int(y0)), min(H, int(y0 + lh * len(lineas)))
            zx = (int(W * 0.15), int(W * 0.85)) if "_xh" not in tx else (max(0, int(xc - maxw / 2)), int(xc + maxw / 2))
            zona = np.asarray(img.convert("L"))[y1:y2, zx[0]:zx[1]]
            lum = float(zona.mean()) if zona.size else 0
            c = tx.get("color_oscuro", "#2A211C") if lum > 140 else tx.get("color_claro", "#F4EEE2")
            if lum > 140:
                tx = dict(tx, sombra=0)
        col = hex2rgb(c) + (int(255 * op),)
        for i, ln in enumerate(lineas):
            ancho = sum(dc.textlength(c, font=f) for c in ln) + tr * max(0, len(ln) - 1)
            x = xc - ancho / 2
            for c in ln:
                dc.text((x, y0 + i * lh), c, font=f, fill=col)
                x += dc.textlength(c, font=f) + tr
        if tx.get("velo") and tx.get("sombra", 0.3):             # oscurece un poco la toma detrás de la frase, sin caja
            yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); tx_an = max(d.textlength(ln, font=f) + tr * len(ln) for ln in lineas); rx, ry = (tx_an * 0.62 if self.horiz else W * 0.62), lh * len(lineas)   # en horizontal solo tapa su columna, no el símbolo
            v = tx["velo"] * op * np.exp(-((xx - xc) / rx) ** 2 - ((yy - yc) / ry) ** 2)
            vl = Image.new("RGBA", img.size, (0, 0, 0, 0)); vl.putalpha(Image.fromarray((v * 255).astype(np.uint8))); img.alpha_composite(vl)
        if tx.get("sombra", 0.3):
            a = capa.getchannel("A").filter(ImageFilter.GaussianBlur(max(1, self.U * 0.002)))
            sh = Image.new("RGBA", img.size, (0, 0, 0, 0)); sh.putalpha(a.point(lambda v: int(v * tx.get("sombra", 0.3))))
            img.alpha_composite(sh)
        img.alpha_composite(capa)

    # ---------------- cuadro
    def indice(self, t):
        for i, p in enumerate(self.planos):
            if p["_ini"] <= t < p["_fin"]:
                return i
        return len(self.planos) - 1

    def cuadro(self, t):
        n = int(round(t * self.fps))
        i = self.indice(t)
        rgb = self.plano_en(i, t)
        p = self.planos[i]
        tr = p.get("transicion", "corte")
        dtr = self.D(p.get("dur_transicion", "6f"))
        if i > 0 and tr != "corte" and t - p["_ini"] < dtr:
            k = (t - p["_ini"]) / dtr
            prev = self.plano_en(i - 1, self.planos[i - 1]["_fin"] - 1e-3)
            if tr == "disolver":
                rgb = (prev * (1 - k) + rgb * k).astype(np.uint8)
            elif tr == "iris":  # la nueva imagen se abre desde el ancla
                a = self.ancla(p)
                rmax = math.hypot(self.W, self.H)
                m = np.zeros((self.H, self.W), np.uint8)
                cv2.circle(m, (int(a["cx"]), int(a["cy"])), int(a["tam"] / 2 + (rmax - a["tam"] / 2) * k ** 2), 255, -1)
                m = cv2.GaussianBlur(m, (0, 0), 4)[..., None].astype(np.float32) / 255
                rgb = (prev * (1 - m) + rgb * m).astype(np.uint8)
            elif tr == "destello":  # flash blanco de 2–3 cuadros en el corte
                w = 1 - k
                rgb = np.clip(rgb.astype(np.float32) + 255 * w * 0.8, 0, 255).astype(np.uint8)
        rgb = self.look(rgb, n)
        # marco (barras)
        x0, y0, aw, ah = self.area
        if (aw, ah) != (self.W, self.H):
            rgb[:y0] = self.color_marco; rgb[y0 + ah:] = self.color_marco
            rgb[:, :x0] = self.color_marco; rgb[:, x0 + aw:] = self.color_marco
        img = Image.fromarray(rgb).convert("RGBA")
        for tx in self.cfg.get("textos", []):
            if self.T(tx["inicio"]) <= t < self.T(tx["fin"]):
                self.texto(img, tx, t)
        return img.convert("RGB")

    def eventos(self):
        ev = []
        for k, p in enumerate(self.planos):
            if k == 0:
                continue
            tipo = p.get("evento") or ("match" if p.get("final") else "corte")
            ev.append({"t": p["_ini"], "tipo": tipo})
        for tx in self.cfg.get("textos", []):
            ev.append({"t": self.T(tx["inicio"]), "tipo": "texto"})
        return sorted(ev, key=lambda e: e["t"])

    def hoja(self, salida):
        """Hoja de alineación: por plano, la detección sobre la imagen original y el cuadro alineado."""
        th = 200
        filas = []
        for i, p in enumerate(self.planos):
            ruta = self.frames_de(p)[0]
            sim = p.get("simbolo", self.cfg.get("simbolo", {"metodo": "objeto"}))
            dbg = os.path.join(self.base, "_dbg.jpg")
            if "video" in p:
                k = self.cuadro_de(p, 0); g = self.geo_video(ruta, sim, k); depurar(self.cuadro_video(ruta, k), g, dbg)
            else:
                g = self.geo(ruta, sim); depurar(self.leer(ruta), g, dbg)
            a = cv2.imread(dbg); os.remove(dbg)
            a = cv2.resize(a, (int(th * a.shape[1] / a.shape[0]), th))
            b = np.ascontiguousarray(np.array(self.cuadro(p["_ini"] + 1e-3))[..., ::-1])
            an = self.ancla(p)
            cv2.circle(b, (int(an["cx"]), int(an["cy"])), int(an["tam"] / 2), (0, 255, 0), max(2, self.W // 300))
            b = cv2.resize(b, (int(th * self.W / self.H), th))
            cv2.putText(a, f"{i+1} {g['metodo']}", (4, 18), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 255, 255), 2)
            fila = np.hstack([a, np.zeros((th, 6, 3), np.uint8), b])
            filas.append(fila)
        wmax = max(f.shape[1] for f in filas)
        filas = [np.hstack([f, np.zeros((th, wmax - f.shape[1], 3), np.uint8)]) for f in filas]
        cols = 3
        while len(filas) % cols:
            filas.append(np.zeros_like(filas[0]))
        grid = np.vstack([np.hstack(filas[k:k + cols]) for k in range(0, len(filas), cols)])
        cv2.imwrite(salida, grid, [cv2.IMWRITE_JPEG_QUALITY, 85])
        return salida

    def render(self, salida):
        n = int(round(self.dur * self.fps))
        cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{self.W}x{self.H}", "-r", str(self.fps),
               "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", str(self.cfg["salida"].get("crf", 18)), "-pix_fmt", "yuv420p", salida]
        pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        for k in range(n):
            pr.stdin.write(self.cuadro(k / self.fps).tobytes())
            if k % 60 == 0:
                print(f"  cuadro {k}/{n}", flush=True)
        pr.stdin.close(); pr.wait()
        json.dump(self.eventos(), open(os.path.splitext(salida)[0] + "_eventos.json", "w"), indent=1)


if __name__ == "__main__":
    esc = float(sys.argv[sys.argv.index("--preview") + 1]) if "--preview" in sys.argv else 1.0
    fmt = sys.argv[sys.argv.index("--formato") + 1] if "--formato" in sys.argv else None
    pr = Proyecto(sys.argv[1], esc, fmt)
    if "--frame" in sys.argv:
        t = float(sys.argv[sys.argv.index("--frame") + 1])
        out = os.path.join(pr.base, f"cuadro_{t:05.2f}.png"); pr.cuadro(t).save(out); print(out)
    elif "--medir" in sys.argv:
        pr.medir()
    elif "--cuadros" in sys.argv:
        N = int(sys.argv[sys.argv.index("--cuadros") + 1]); L = []
        for t in np.linspace(0.1, pr.dur - 0.1, N):
            q = np.array(pr.cuadro(t))[..., ::-1]; w = 420 if pr.horiz else 250; q = cv2.resize(q, (w, round(w * pr.H / pr.W)), interpolation=cv2.INTER_AREA)
            cv2.putText(q, f"{t:.1f}s", (5, 15), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 255, 255), 1, cv2.LINE_AA); L.append(q)
        c = 5 if pr.horiz else 8; L += [np.zeros_like(L[0])] * (-len(L) % c)
        out = os.path.join(pr.base, "hoja_cuadros.jpg"); cv2.imwrite(out, np.vstack([np.hstack(L[k:k + c]) for k in range(0, len(L), c)]), [1, 88]); print(out)
    elif "--hoja" in sys.argv:
        print(pr.hoja(os.path.join(pr.base, "hoja_alineacion.jpg")))
    else:
        out = os.path.abspath(sys.argv[sys.argv.index("--salida") + 1]) if "--salida" in sys.argv else os.path.join(pr.base, pr.cfg["salida"].get("video_mudo", "video_mudo.mp4"))
        pr.render(out); print(out, f"{pr.dur:.2f}s", len(pr.planos), "planos")
