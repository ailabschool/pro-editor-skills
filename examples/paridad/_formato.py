"""Formato de salida de los tramos de paridad: --formato 16:9 (el nativo, edl.json) o 9:16 (edl_916.json).
Las escenas de plugin (kit/fx/a_..g_) se recomponen solas según w/h; aquí se adapta lo que vive en el EDL:
tamaño del subtítulo, títulos, ventanas 4:3, rótulos y el encuadre de los planos de material 16:9."""
import sys, json, copy

TAM = {"16:9": (1920, 1080), "9:16": (1080, 1920)}


def formato_arg(argv=None):
    """Lee --formato de la línea de comandos (None si no viene). Lo quita de argv."""
    argv = sys.argv if argv is None else argv
    if "--formato" in argv:
        k = argv.index("--formato")
        f = argv[k + 1]
        del argv[k:k + 2]
        if f not in TAM:
            raise SystemExit("--formato 16:9 | 9:16")
        return f
    return None


def nombre(fmt, base="edl"):
    """edl.json para el nativo (16:9), edl_916.json para vertical."""
    return base + ("_916" if fmt == "9:16" else "") + ".json"


def adaptar(edl, fmt):
    """Devuelve el EDL en el formato pedido. 16:9 o None = sin cambios."""
    if fmt in (None, "16:9"):
        return edl
    e = copy.deepcopy(edl)
    W0, H0 = e.get("w", 1920), e.get("h", 1080)
    W, H = TAM[fmt]
    e["w"], e["h"] = W, H
    k = min(W, H) / H * H0 / min(W0, H0)                 # tamaños en fracción del alto: mismo tamaño sobre el lado corto
    cs = e.setdefault("caption_style", {})
    cs["size"] = round(cs.get("size", .064) * k, 4)
    cs["max_w"] = .86                                     # dentro del área segura de Reels/TikTok/Shorts
    for c in e.get("captions", []):
        if c.get("big"):
            c["big"] = round(c["big"] * k, 4)
    kx = (H / W) * (W0 / H0)                              # cuánto más ancho queda el material 16:9 al cubrir 9:16 (3.16)

    def gfx(lst):
        for g in lst:
            if g.get("type") == "title" and "size" in g:
                g["size"] = round(g["size"] * k, 4)
            if g.get("type") == "rotulo_43":              # rótulo dentro de la ventana vertical
                g["x"], g["y"] = .1, .72
    gfx(e.get("gfx", []))
    for s in e["shots"]:
        gfx(s.get("gfx", []))
        if s.get("window") and s["window"].get("ar", 1.33) > 1:     # ventana 4:3 -> 4:5 de 0.85 W
            s["window"] = dict(s["window"], ar=.8, h=.6)
        cam = s.get("cam")
        if cam and s.get("src") not in (None, "black") and not s.get("scene") and "x" in cam:
            sc = cam.get("s", [1, 1.06])
            lim = (max(sc if isinstance(sc, list) else [sc]) * kx - 1) / 2      # sin asomar el borde del material
            f = lambda v: round(max(-lim, min(lim, v * kx)), 4)
            cam["x"] = [f(v) for v in cam["x"]] if isinstance(cam["x"], list) else f(cam["x"])
    return e
