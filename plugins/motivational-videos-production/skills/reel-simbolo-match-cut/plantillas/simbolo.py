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


class Proyecto:
    def __init__(self, ruta, escala=1.0):
        self.ruta = os.path.abspath(ruta)
        self.base = os.path.dirname(self.ruta)
        self.cfg = json.load(open(ruta))
        s = self.cfg["salida"]
        self.W, self.H = int(s.get("ancho", 1080) * escala) // 2 * 2, int(s.get("alto", 1920) * escala) // 2 * 2
        self.fps = s.get("fps", 30)
        r = self.cfg.get("ritmo", {})
        self.tb = 60.0 / r["bpm"] if r.get("bpm") else None
        # marco: imagen a pantalla completa o banda horizontal con barras
        m = self.cfg.get("marco", {"tipo": "completo"})
        if m.get("tipo") == "banda":
            bw = self.W
            bh = int(round(bw / m.get("aspecto", 1.5))) // 2 * 2
            self.area = (0, (self.H - bh) // 2, bw, bh)
        else:
            self.area = (0, 0, self.W, self.H)
        self.color_marco = hex2rgb(m.get("color", "#000000"))
        self.manual = {}
        mp = os.path.join(self.base, "alineacion.json")
        if os.path.exists(mp):
            self.manual = json.load(open(mp))
        self.cache_img = {}
        self.cache_geo = {}
        self._tiempos()
        self._grano = None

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
        return {"cx": x0 + a.get("cx", 0.5) * aw, "cy": y0 + a.get("cy", 0.5) * ah, "tam": a.get("tam", 0.5) * aw,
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
        g = self.geo(ref, sim)
        im = self.leer(ruta)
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
            if modo == "reflejar":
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
        return cv2.cvtColor(np.clip(out, 0, 255).astype(np.uint8)[..., :3], cv2.COLOR_BGR2RGB)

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
        f = fuente(tx.get("fuente", "InstrumentSerif-Regular.ttf"), max(8, int(tx.get("tam", 0.02) * H)))
        d = ImageDraw.Draw(img)
        txt = tx["texto"].upper() if tx.get("mayusculas") else tx["texto"]
        tr = tx.get("tracking", 0.0) * f.size
        lineas = txt.split("\n")
        asc, desc = f.getmetrics()
        lh = (asc + desc) * tx.get("interlineado", 1.1)
        y0 = tx.get("y", 0.5) * H - lh * len(lineas) / 2
        op = 1.0
        fd = tx.get("fundido", 0.25)
        if fd:
            op = max(0.0, min(1.0, (t - self.T(tx["inicio"])) / fd, (self.T(tx["fin"]) - t) / fd))
        capa = Image.new("RGBA", img.size, (0, 0, 0, 0))
        dc = ImageDraw.Draw(capa)
        c = tx.get("color", "auto")
        if c == "auto":  # elige tinta clara u oscura según la luminancia real detrás del texto
            y1, y2 = max(0, int(y0)), min(H, int(y0 + lh * len(lineas)))
            zona = np.asarray(img.convert("L"))[y1:y2, int(W * 0.15):int(W * 0.85)]
            lum = float(zona.mean()) if zona.size else 0
            c = tx.get("color_oscuro", "#2A211C") if lum > 140 else tx.get("color_claro", "#F4EEE2")
            if lum > 140:
                tx = dict(tx, sombra=0)
        col = hex2rgb(c) + (int(255 * op),)
        for i, ln in enumerate(lineas):
            ancho = sum(dc.textlength(c, font=f) for c in ln) + tr * max(0, len(ln) - 1)
            x = tx.get("x", 0.5) * W - ancho / 2
            for c in ln:
                dc.text((x, y0 + i * lh), c, font=f, fill=col)
                x += dc.textlength(c, font=f) + tr
        if tx.get("sombra", 0.3):
            a = capa.getchannel("A").filter(ImageFilter.GaussianBlur(max(1, H * 0.002)))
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
            g = self.geo(ruta, sim)
            dbg = "/tmp/_dbg.jpg"
            depurar(self.leer(ruta), g, dbg)
            a = cv2.imread(dbg)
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
               "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", salida]
        pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        for k in range(n):
            pr.stdin.write(self.cuadro(k / self.fps).tobytes())
            if k % 60 == 0:
                print(f"  cuadro {k}/{n}", flush=True)
        pr.stdin.close(); pr.wait()
        json.dump(self.eventos(), open(os.path.splitext(salida)[0] + "_eventos.json", "w"), indent=1)


if __name__ == "__main__":
    esc = float(sys.argv[sys.argv.index("--preview") + 1]) if "--preview" in sys.argv else 1.0
    pr = Proyecto(sys.argv[1], esc)
    if "--frame" in sys.argv:
        t = float(sys.argv[sys.argv.index("--frame") + 1])
        out = os.path.join(pr.base, f"cuadro_{t:05.2f}.png"); pr.cuadro(t).save(out); print(out)
    elif "--hoja" in sys.argv:
        print(pr.hoja(os.path.join(pr.base, "hoja_alineacion.jpg")))
    else:
        out = os.path.join(pr.base, pr.cfg["salida"].get("video_mudo", "video_mudo.mp4"))
        pr.render(out); print(out, f"{pr.dur:.2f}s", len(pr.planos), "planos")
