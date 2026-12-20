"""Reel completo «silueta roja con ventanas» (referencia DdmKrMEN_b-): 263 cuadros a 29.97 fps, 1920×1080, sin texto.
python3 build_edl_reel.py           -> edl_reel.json        (rojo medido, igual que la referencia)
python3 build_edl_reel.py ailab     -> edl_reel_ailab.json  (naranja #ff7a1a, palabra del gancho y CTA en Montserrat)
python3 build_edl_reel.py vertical  -> edl_reel_vertical.json (1080×1920, mismos tiempos; se puede combinar con ailab)
python3 build_edl_reel.py --formato 9:16   es lo mismo que `vertical` (y --formato 16:9, lo mismo que no poner nada)

Tiempos, ventanas y acabados son los medidos cuadro a cuadro. La persona se dibuja por código (`figura`) y el cielo son dos
fotos de dominio público pasadas por el mapa de degradado del plano natural. Para usar una toma propia: quita `figura`,
pon tu clip en `src` y su máscara en `matte` (python3 hacer_matte.py clip.mp4 clip_matte.mp4)."""
import json, sys
ailab, vertical = "ailab" in sys.argv[1:], "vertical" in sys.argv[1:]
if "--formato" in sys.argv:
    assert sys.argv[sys.argv.index("--formato") + 1] in ("16:9", "9:16"), "--formato 16:9 | 9:16"
    vertical = vertical or sys.argv[sys.argv.index("--formato") + 1] == "9:16"
V = lambda x0, y0, x1, y1, **kw: {"tipo": "rect", "x0": x0, "y0": y0, "x1": x1, "y1": y1, **kw}

# ── Plano 1 · busto de espaldas (cuadros 0–121): rojo → 3 ventanas → natural
p1 = [
    [58, "silueta"],                                                                       # 0–57   silueta sobre rojo; la cabeza sube 17.8 % del alto
    [5, "silueta", V(.4094, 0, .5906, 1, dentro="claro")],                                 # 58–62  franja vertical 18.1 % del ancho: persona sobre blanco
    [5, "silueta", V(.1458, .5231, .8542, 1, dentro="negativo",
                     filo={"lado": "arriba", "px": [2, 2], "color": "#e9e6f2"})],          # 63–67  rect 70.8 % × 47.7 % abajo: negativo de luminancia
    [5, "silueta", V(.3172, .0583, .8635, .6231, dentro="color", gain=.9)],                # 68–72  rect 54.6 % × 56.5 % arriba a la derecha: natural
    [49, "color"],                                                                         # 73–121 plano natural completo
]
# ── Plano 2 · figura lejos con brazos abiertos (cuadros 122–262): natural → 3 ventanas rojas → rojo
p2 = [
    [88, "color"],                                                                         # 122–209 natural; los brazos suben de 52° a 16° bajo la horizontal
    [7, "silueta", V(.3245, .4139, .7083, .6056)],                                         # 210–216 rect 38.4 % × 19.2 % sobre la cabeza
    [5, "silueta", V(.1396, .6296, .8615, .8759,
                     filo={"lado": "arriba", "px": [4, 8], "color": "#000000"})],          # 217–221 rect 72.2 % × 24.6 % sobre los brazos
    [5, "silueta", V(0, .4213, 1, .8315)],                                                 # 222–226 franja horizontal 100 % × 41 %
    [36, "silueta"],                                                                       # 227–262 rojo a cuadro completo
]
color = "#ff7a1a" if ailab else "#ff0000"
tope = "#ffd9a8" if ailab else "#fe0025"
comun = {"scene": "sa_silueta_reel", "clean": True, "look": "none", "rojo": color, "tope": tope}
s1 = {**comun, "dur": sum(p[0] for p in p1), "src": "src/cielo_liso.jpg", "recorte": [.0, .14, .60, .60], "flip_v": True, "suave": 14,
      "natural": {"mapa": "cielo_azul"}, "curva": [3.181, 0.0113], "vineta": 0,
      "figura": {"modo": "busto", "sube": [[0, .178], [14, .105], [29, .054], [57, 0], [121, -.018]]}, "patron": p1}
s2 = {**comun, "dur": sum(p[0] for p in p2), "src": "src/cielo_nubes.jpg", "recorte": [.10, .22, .90, .79], "suave": 3.2,
      "natural": {"mapa": "cielo_gris"}, "curva": [2.663, 0.0139], "vineta": .124,
      "figura": {"modo": "abierto", "brazos": [[0, 52], [43, 29], [87, 16], [105, 8], [140, 0]]}, "patron": p2}
if vertical:                                                                               # mismo montaje en 9:16: figura más chica y ventanas movidas con ella
    def a_vertical(s, e, oy):
        s["figura"].update({"escala": e, "y": oy})
        u = e * 1920 / 1080                                                                # px de 1920×1080 → px del cuadro vertical
        for pz in s["patron"]:
            if len(pz) > 2:
                m = pz[2]
                for kx in ("x0", "x1"):
                    m[kx] = round(min(max(.5 + (m[kx] - .5) * 1920 * u / 1080, 0), 1), 4)
                for ky in ("y0", "y1"):
                    m[ky] = round(min(max(.5 + (m[ky] - .5) * 1080 * u / 1920 + oy, 0), 1), 4)
    a_vertical(s1, .60, .06)
    a_vertical(s2, .5625, .09)
    s1["recorte"], s2["recorte"] = [.0, .0, .5, 1.0], [.30, .0, .75, .80]
if ailab:
    s1["gfx"] = [{"type": "sa_texto", "text": "APRENDE", "size": .12 if not vertical else .075, "weight": "Black", "color": "#ffffff",
                  "x": .5, "y": .1 if not vertical else .2, "start": 0, "dur": 58, "pop": 5}]
    s2["gfx"] = [{"type": "sa_texto", "text": "Comenta IA y síguenos", "size": .05 if not vertical else .03, "weight": "Bold", "color": "#0a0a0a",
                  "caja": "#ff7a1a", "x": .5, "y": .9, "start": s2["dur"] - 36, "dur": 36, "pop": 5}]
W, H = (1080, 1920) if vertical else (1920, 1080)
edl = {"w": W, "h": H, "fps": 29.97, "finish": {"vignette": 0, "grain": 0, "bloom": 0, "soft": 0, "ca": 0, "cap": 1}, "shots": [s1, s2]}
out = "edl_reel" + ("_ailab" if ailab else "") + ("_vertical" if vertical else "") + ".json"
json.dump(edl, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(out, s1["dur"] + s2["dur"], "cuadros")
