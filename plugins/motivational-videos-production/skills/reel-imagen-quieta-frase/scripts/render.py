#!/usr/bin/env python3
"""Render de un reel «imagen casi quieta + frase» desde un proyecto JSON.

  python3 render.py proyecto.json [--borrador] [--salida x.mp4] [--sin-audio] [--formato 9:16|16:9]
  python3 render.py proyecto.json --hoja hoja.jpg [--cada 1.0]     # solo una hoja de cuadros, antes de renderizar

--borrador renderiza a la mitad (540×960 o 960×540) para iterar rápido (mismo encuadre, texto proporcional).
Cada plano o texto puede traer "vertical": {...} y "horizontal": {...}: lo que diga ahí pisa lo demás en ese formato.
--formato cambia el lienzo sin tocar el proyecto (9:16 | 16:9 | 1:1 | 4:5 | ANCHOxALTO); en el JSON es
"lienzo": "16:9" o "W"/"H". En horizontal la banda llena el cuadro (16:9) o lleva barras a los lados (4:3),
el marco y el cuadrado se ajustan al alto, las franjas van lado a lado y el texto que en vertical caía en
las barras se mete al cuadro. La letra mide lo mismo respecto al lado corto en los dos formatos.
El proyecto se mezcla sobre un preset de plantillas/presets.json ("preset": "nombre").
Salida: H.264 yuv420p, preset veryfast, CRF 20, AAC 192 kHz 48k, −14 LUFS, sin metadatos.
"""
import json, os, sys, subprocess, argparse, time, tempfile
import numpy as np, cv2
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
from look import Look
from gen import GENERADORES
from texto import Texto
import audio as AU

def merge(a, b):
    o = dict(a)
    for k, v in b.items():
        o[k] = merge(o[k], v) if isinstance(v, dict) and isinstance(o.get(k), dict) else v
    return o

def cargar(path):
    p = json.load(open(path)); base = os.path.dirname(os.path.abspath(path))
    if p.get("preset"):
        presets = json.load(open(os.path.join(AQUI, "..", "plantillas", "presets.json")))
        p = merge(presets[p["preset"]], {k: v for k, v in p.items() if k != "preset"})
    p["_base"] = base; return p

FORMATOS = {"9:16": (1080, 1920), "16:9": (1920, 1080), "1:1": (1080, 1080), "4:5": (1080, 1350)}

def tam_formato(f):
    if f in FORMATOS: return FORMATOS[f]
    a, b = f.lower().split("x"); return int(a), int(b)

def area_de(fmt, W, H):
    """Rectángulo (x, y, w, h) donde vive la imagen dentro del lienzo."""
    t = fmt.get("tipo", "vertical")
    if t == "vertical": return (0, 0, W, H)
    if W > H:   # lienzo horizontal: las mismas áreas, ajustadas al alto
        if t == "banda":   # 16:9 llena el cuadro; 4:3 o 5:4 quedan centradas con barras a los lados
            a, b = map(float, fmt.get("aspecto", "4:3").split(":")); h = min(H, int(round(W*b/a/2)*2)); w = min(W, int(round(h*a/b/2)*2))
            return ((W-w)//2, int((H-h)*fmt.get("y", 0.5))//2*2, w, h)
        if t == "marco":
            a, b = map(float, fmt.get("aspecto", "5:4").split(":")); h = int(H*fmt.get("ancho", 0.88))//2*2; w = min(int(W*0.9), int(h*a/b))//2*2
            return ((W-w)//2, int((H-h)*fmt.get("y", 0.5))//2*2, w, h)
        if t == "cuadrado":
            w = int(H*fmt.get("ancho", 0.65))//2*2; return ((W-w)//2, int((H-w)*fmt.get("y", 0.5))//2*2, w, w)
    if t == "banda":
        a, b = map(float, fmt.get("aspecto", "4:3").split(":")); w = W; h = int(round(W*b/a/2)*2)
        return (0, int((H-h)*fmt.get("y", 0.5))//2*2, w, h)
    if t == "marco":
        w = int(W*fmt.get("ancho", 0.88))//2*2; a, b = map(float, fmt.get("aspecto", "5:4").split(":")); h = int(w*b/a)//2*2
        return ((W-w)//2, int((H-h)*fmt.get("y", 0.5))//2*2, w, h)
    if t == "cuadrado":
        w = int(W*fmt.get("ancho", 0.65))//2*2; return ((W-w)//2, int((H-w)*fmt.get("y", 0.5))//2*2, w, w)
    if t == "franjas":
        return (0, 0, W, H)
    raise ValueError(t)

def mascara_marco(w, h, radio, borde):
    m = np.zeros((h, w), np.float32); r = int(radio)
    cv2.rectangle(m, (r, 0), (w-r, h), 1, -1); cv2.rectangle(m, (0, r), (w, h-r), 1, -1)
    for cx, cy in ((r, r), (w-r, r), (r, h-r), (w-r, h-r)): cv2.circle(m, (cx, cy), r, 1, -1, cv2.LINE_AA)
    if borde > 0: m = cv2.GaussianBlur(m, (0, 0), borde)
    return m[..., None]

class Fuente:
    """Una fuente de imagen para un plano: generador, imagen fija o video."""
    def __init__(self, spec, w, h, base, escala_gen=0.5, seed=0):
        self.w, self.h = w, h; f = spec["fuente"]; self.kind = None; self.centro = spec.get("centro", [0.5, 0.5])
        if f.startswith("gen:"):
            g = GENERADORES[f[4:]]; gw, gh = max(32, int(w*escala_gen)), max(32, int(h*escala_gen))
            self.g = g(gw, gh, seed=spec.get("seed", seed), **spec.get("params", {})); self.kind = "gen"
        else:
            path = f if os.path.isabs(f) else os.path.join(base, f)
            if not os.path.exists(path):
                raise SystemExit(f"Falta {path}. Si es el ejemplo de la skill, bájalo con: python3 scripts/bajar_material.py")
            ext = os.path.splitext(path)[1].lower()
            if ext in (".jpg", ".jpeg", ".png", ".webp", ".tif", ".tiff", ".bmp"):
                im = cv2.cvtColor(cv2.imread(path), cv2.COLOR_BGR2RGB).astype(np.float32)/255
                self.img = self._cover(im, 1.15); self.kind = "img"
            else:
                self.cap = cv2.VideoCapture(path); self.cap.set(cv2.CAP_PROP_POS_MSEC, spec.get("desde", 0)*1000)
                self.vfps = self.cap.get(cv2.CAP_PROP_FPS) or 30; self.last = None; self.kind = "vid"; self.vt = -1
        self.viento = spec.get("viento", 0)            # fotos: mece la sombra de las hojas (px a 1080; 5-9)
        self.vel = spec.get("vel", 1.0)
        m = spec.get("mov", {}); self.z = m.get("zoom", [1.0, 1.0]); self.pan = m.get("pan", [[0, 0], [0, 0]])
        self.dur = spec["dur"]
    def _cover(self, im, extra=1.0):
        H, W = im.shape[:2]; s = max(self.w/W, self.h/H)*extra
        im = cv2.resize(im, (int(W*s+0.5), int(H*s+0.5)), interpolation=cv2.INTER_AREA)
        y = int((im.shape[0]-int(self.h*extra))*self.centro[1]); x = int((im.shape[1]-int(self.w*extra))*self.centro[0])
        return im[max(0, y):max(0, y)+int(self.h*extra), max(0, x):max(0, x)+int(self.w*extra)]
    def _mecer(self, im, t):
        """Viento sobre una foto de sombras: ondas lentas y desfasadas; arriba se mueve más que abajo, como una rama."""
        h, w = im.shape[:2]
        if not hasattr(self, "_xy"): self._xy = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
        X, Y = self._xy; k = 2*np.pi/min(w, h); a = self.viento*min(w, h)/1080
        r = 0.55 + 0.45*np.sin(0.31*t*2 + 0.6)                                    # ráfagas
        dx = a*r*(np.sin(Y*k*0.7 + t*1.1) + 0.5*np.sin(X*k*1.6 + Y*k*0.9 - t*1.9))
        dy = a*r*0.45*(np.sin(X*k*0.9 - t*1.3) + 0.4*np.sin(Y*k*1.9 + t*2.3))
        return cv2.remap(im, (X + dx).astype(np.float32), (Y + dy).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    def frame(self, t):
        if self.kind == "gen":
            f = cv2.resize(self.g.frame(t), (self.w, self.h), interpolation=cv2.INTER_CUBIC)
        elif self.kind == "img":
            f = self._mecer(self.img, t) if self.viento else self.img
        else:
            want = int(t*self.vel*self.vfps + 1e-6)
            while self.vt < want:
                ok, fr = self.cap.read()
                if not ok: break
                self.last = cv2.cvtColor(fr, cv2.COLOR_BGR2RGB).astype(np.float32)/255; self.vt += 1
            f = self._cover(self.last if self.last is not None else np.zeros((self.h, self.w, 3), np.float32), 1.0)
        # movimiento lento (push / deriva): ease in-out
        u = min(1, max(0, t/self.dur)); u = u*u*(3-2*u)
        z = self.z[0] + (self.z[1]-self.z[0])*u
        px = self.pan[0][0] + (self.pan[1][0]-self.pan[0][0])*u; py = self.pan[0][1] + (self.pan[1][1]-self.pan[0][1])*u
        h, w = f.shape[:2]
        if z != 1.0 or px or py or (h, w) != (self.h, self.w):
            s = z*max(self.w/w, self.h/h)
            M = np.float32([[s, 0, self.w/2 - s*w/2 + px*self.w], [0, s, self.h/2 - s*h/2 + py*self.h]])
            f = cv2.warpAffine(f, M, (self.w, self.h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        return f

def por_formato(d, clave):
    d = dict(d); e = d.pop(clave, None); d.pop("vertical" if clave == "horizontal" else "horizontal", None)
    return merge(d, e) if e else d

def render(p, borrador=False, salida=None, sin_audio=False, formato=None, hoja=None, cada=1.0):
    W, H, fps = p.get("W", 1080), p.get("H", 1920), p.get("fps", 30)
    if formato or p.get("lienzo"): W, H = tam_formato(formato or p["lienzo"])
    if borrador: W, H = W//2, H//2
    cl = "horizontal" if W > H else "vertical"; p = por_formato(p, cl)
    p["planos"] = [por_formato(x, cl) for x in p["planos"]]
    p["texto"] = [por_formato({**x, **({"bloques": [por_formato(y, cl) for y in x["bloques"]]} if "bloques" in x else {})}, cl) for x in p.get("texto", [])]
    fmt = p.get("formato", {"tipo": "vertical"}); ax, ay, aw, ah = area_de(fmt, W, H)
    planos = p["planos"]; dur = p.get("duracion") or sum(pl["dur"] for pl in planos)
    starts = np.cumsum([0] + [pl["dur"] for pl in planos])
    eg = 0.5 if not borrador else 1.0
    fr = fmt.get("tipo") == "franjas"
    if fr:   # franjas apiladas: cada franja es su propia área
        n = fmt.get("franjas", 2); sep = int(fmt.get("sep", 0.008)*H); a, b = map(float, fmt.get("aspecto", "2.39:1").split(":"))
        fh = int(W*b/a)//2*2; tot = n*fh + (n-1)*sep; y0 = (H-tot)//2
        rects = [(0, y0 + i*(fh+sep), W, fh) for i in range(n)]
        if W > H:   # horizontal: las franjas van lado a lado (columnas) en vez de apiladas
            sep = int(fmt.get("sep", 0.008)*W); fw = int((W*0.94 - (n-1)*sep)/n)//2*2; fh = min(int(H*0.80), int(fw*1.5))//2*2
            x0 = (W - n*fw - (n-1)*sep)//2; rects = [(x0 + i*(fw+sep), (H-fh)//2, fw, fh) for i in range(n)]
    else: rects = [(ax, ay, aw, ah)]
    looks = {}
    def get_look(name, w, h):
        k = (json.dumps(name, sort_keys=True), w, h)
        if k not in looks: looks[k] = Look(name, w, h, fps, seed=p.get("seed", 7))
        return looks[k]
    fuentes = {}
    def get_fuente(i, j, r):
        if (i, j) not in fuentes:
            spec = dict(planos[i]); caps = spec.get("capas")
            if caps: spec = {**spec, **caps[j % len(caps)]}
            fuentes[(i, j)] = Fuente(spec, r[2], r[3], p["_base"], eg, seed=i*10+j)
            for k in [k for k in fuentes if k[0] < i-1]: fuentes.pop(k)
        return fuentes[(i, j)]
    mask = None
    if fmt.get("tipo") == "marco": mask = mascara_marco(aw, ah, fmt.get("radio", 0.05)*aw, fmt.get("borde", 0.006)*aw)
    if fmt.get("tipo") == "cuadrado" and fmt.get("borde", 0): mask = mascara_marco(aw, ah, 2, fmt["borde"]*aw)
    est = p.get("estilo_texto", {})
    bloques = [{**b, "estilo": {**est, **b.get("estilo", {})}} for b in p.get("texto", [])]
    txt = Texto(bloques, W, H, (ax, ay, aw, ah))
    # registro de cajas de texto para QA de zonas seguras
    out = salida or os.path.join(p["_base"], p.get("salida", "salida.mp4"))
    tmpdir = tempfile.mkdtemp(prefix="rqf_"); vtmp = os.path.join(tmpdir, "v.mp4")
    ff = None if hoja else subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-",
                           "-c:v", "libx264", "-preset", "veryfast", "-crf", str(p.get("crf", 20)), "-pix_fmt", "yuv420p", vtmp], stdin=subprocess.PIPE)
    avisos = []
    N = int(round(dur*fps)); t0 = time.time(); fondo = np.array(p.get("fondo", [0, 0, 0]), np.float32)/255
    muestras = []
    for k in (range(int(fps*cada/2), N, max(1, int(fps*cada))) if hoja else range(N)):
        t = k/fps; i = int(np.searchsorted(starts, t, side="right")-1); i = min(i, len(planos)-1); lt = t - starts[i]
        canvas = np.empty((H, W, 3), np.float32); canvas[:] = fondo
        for j, r in enumerate(rects):
            f = get_fuente(i, j, r).frame(lt)
            tr = planos[i].get("transicion", "corte"); xf = planos[i].get("trans_dur", 0.35)
            if i > 0 and lt < xf and tr in ("fundido", "negro"):
                u = lt/xf
                if tr == "fundido":
                    prev = get_fuente(i-1, j, r).frame(planos[i-1]["dur"] - xf + lt); f = prev*(1-u) + f*u
                else:   # pasa por negro: sale el anterior, entra el nuevo
                    if u < 0.5: f = get_fuente(i-1, j, r).frame(planos[i-1]["dur"])*(1-2*u)
                    else: f = f*(2*u-1)
            lk = planos[i].get("look", p.get("look", "limpio"))
            f = get_look(lk, r[2], r[3]).apply(f, k)
            if mask is not None: f = f*mask
            canvas[r[1]:r[1]+r[3], r[0]:r[0]+r[2]] = f if mask is None else canvas[r[1]:r[1]+r[3], r[0]:r[0]+r[2]]*(1-mask) + f
        fade = p.get("fundido_final", 0)
        if fade and t > dur-fade: canvas *= max(0, (dur-t)/fade)
        # control de legibilidad: contraste fondo/texto cuando cada texto aparece
        nuevo_plano = k == 0 or i != int(np.searchsorted(starts, (k-1)/fps, side="right")-1)
        for (a_, x0_, y0_, ta, tb, _, _) in txt.items:
            if (ta <= t < ta + 1.0/fps) or (nuevo_plano and ta <= t < tb):
                ys, xs = slice(max(0, y0_), max(0, y0_+a_.shape[0])), slice(max(0, x0_), max(0, x0_+a_.shape[1]))
                al = a_[:canvas[ys, xs].shape[0], :canvas[ys, xs].shape[1], 3] > 0.5
                if al.any():
                    bg = canvas[ys, xs][al]; Lb = float(np.percentile(bg @ np.array([0.2126, 0.7152, 0.0722]), 90)) * (1 - 0.5*est.get("sombra", 0.35))   # la sombra de la letra oscurece lo que tiene detrás
                    col = a_[..., :3][a_[..., 3] > 0.9]; Lt = float(np.median(col @ np.array([0.2126, 0.7152, 0.0722]))) if len(col) else 1.0
                    lin = lambda v: ((v+0.055)/1.055)**2.4
                    cr = (max(lin(Lt), lin(Lb))+0.05)/(min(lin(Lt), lin(Lb))+0.05)
                    if cr < 3.0: avisos.append(f"contraste bajo {cr:.1f}:1 en t={t:.2f}s (fondo claro bajo el texto): mueve el texto o cambia color")
        canvas = txt.aplicar(canvas, t)
        if hoja:
            m8 = (np.clip(canvas, 0, 1)*255+0.5).astype(np.uint8)[..., ::-1].copy(); m8 = cv2.resize(m8, (480, round(480*H/W)) if W > H else (300, round(300*H/W)), interpolation=cv2.INTER_AREA)
            cv2.putText(m8, f"{t:.1f}s", (6, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 255, 255), 1, cv2.LINE_AA); muestras.append(m8); continue
        ff.stdin.write((np.clip(canvas, 0, 1)*255+0.5).astype(np.uint8).tobytes())
        if k % (fps*2) == 0: print(f"  cuadro {k}/{N}  {time.time()-t0:.0f}s", flush=True)
    if hoja:
        c = 4 if W > H else 7; muestras += [np.zeros_like(muestras[0])]*(-len(muestras) % c)
        cv2.imwrite(hoja, np.concatenate([np.concatenate(muestras[i:i+c], 1) for i in range(0, len(muestras), c)], 0), [1, 88])
        for av in avisos: print("AVISO:", av)
        print("hoja:", hoja); return hoja
    ff.stdin.close(); ff.wait()
    for av in avisos: print("AVISO:", av)
    json.dump(dict(W=W, H=H, area=[ax, ay, aw, ah], cajas_texto=txt.cajas, avisos=avisos), open(out + ".texto.json", "w"))
    if sin_audio:
        os.replace(vtmp, out); return out
    araw = os.path.join(tmpdir, "a_raw.wav"); anorm = os.path.join(tmpdir, "a.wav")
    AU.mezclar(p.get("audio", {}), dur, araw); AU.loudnorm(araw, anorm)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", vtmp, "-i", anorm, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-bsf:v", "filter_units=remove_types=6",
                    "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest",
                    "-map_metadata", "-1", "-map_chapters", "-1", "-fflags", "+bitexact", "-flags:v", "+bitexact", "-flags:a", "+bitexact",
                    "-movflags", "+faststart", out], check=True)
    print("listo:", out, f"{time.time()-t0:.0f}s"); return out

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("proyecto"); ap.add_argument("--borrador", action="store_true")
    ap.add_argument("--salida"); ap.add_argument("--sin-audio", action="store_true")
    ap.add_argument("--formato", default=None, help="9:16 | 16:9 | 1:1 | 4:5 | ANCHOxALTO (por defecto el del proyecto: 1080x1920)")
    ap.add_argument("--hoja", default=None, help="guarda una hoja de cuadros y termina"); ap.add_argument("--cada", type=float, default=1.0)
    a = ap.parse_args()
    render(cargar(a.proyecto), a.borrador, a.salida, a.sin_audio, a.formato, a.hoja, a.cada)
