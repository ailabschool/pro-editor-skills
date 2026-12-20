"""Demo propia de la técnica «silueta roja» del tutorial DdpGgJpO6Gs (6 s, 24 fps).
python3 build_edl_roja.py          -> edl_roja.json   (rojo #e60000, como el tutorial)
python3 build_edl_roja.py ailab    -> edl_ailab.json  (naranja #ff7a1a, palabra del gancho en Montserrat, CTA)
python3 build_edl_roja.py [ailab] --formato 16:9 -> edl_roja_169.json / edl_ailab_169.json (1920×1080, plano a cuadro completo)"""
import json, sys
ailab = "ailab" in sys.argv[1:]
FORMATO = sys.argv[sys.argv.index("--formato") + 1] if "--formato" in sys.argv else "9:16"
assert FORMATO in ("16:9", "9:16"), "--formato 16:9 | 9:16"
color = "#ff7a1a" if ailab else "#e60000"
sol = {"x": .7, "y": .24, "r": .15, "color": "#ffb37a" if ailab else "#ff5a4a"}
# ritmo medido en el tutorial: piezas de ~0.17 s (4 cuadros a 24 fps) cuando alterna; planos largos entre ráfagas
patron = [
    [30, "color"],
    [4, "silueta"], [4, "color"], [4, "silueta"], [4, "color"],                                   # ráfaga de alternancia
    [8, "silueta", {"tipo": "franja", "de": .5, "a": .5, "ancho": .2}],                           # franja vertical fija (máscara espejo girada)
    [8, "silueta", {"tipo": "lineal", "de": 0, "a": 1, "ease": "out"}],                           # borde que barre de izq. a der.
    [16, "silueta"],
    [4, "color"], [4, "silueta", {"tipo": "rect", "x": .5, "y": .56, "w": .6, "h": .2}],          # rectángulo a la altura del pecho
    [4, "silueta", {"tipo": "rect", "x": .5, "y": .56, "w": .9, "h": .34}],
    [6, "silueta", {"tipo": "lineal", "ang": 90, "de": 0, "a": 1}],                               # barre de arriba a abajo
    [4, "color"], [4, "silueta"], [4, "color"],
    [36, "silueta"],
]
dur = sum(p[0] for p in patron)
shot = {"scene": "sa_silueta_roja", "dur": dur, "clean": True, "look": "none", "src": "src/conferencista.mp4", "matte": "src/conferencista_matte.mp4",
        "in": 0.2, "camara": {"s": [1.0, 1.05]}, "rojo": color, "sol": sol, "patron": patron, "banda": [0.29, 0.71]}
if ailab:
    shot["gfx"] = [
        {"type": "sa_texto", "text": "APRENDE", "size": .075, "weight": "Black", "color": "#ffffff", "x": .5, "y": .2, "start": 0, "dur": 30, "pop": 5},
        {"type": "sa_texto", "text": "Comenta IA y síguenos", "size": .03, "weight": "Bold", "color": "#0a0a0a", "caja": "#ff7a1a", "x": .5, "y": .8, "start": dur - 36, "dur": 36, "pop": 5},
    ]
edl = {"w": 1080, "h": 1920, "fps": 24, "finish": {"vignette": 0, "grain": 0, "bloom": 0, "soft": 0, "ca": 0, "cap": 1}, "shots": [shot]}
out = "edl_ailab.json" if ailab else "edl_roja.json"
if FORMATO == "16:9":                    # horizontal: sin franja (cuadro completo), sol más chico y texto en fracción del alto
    edl["w"], edl["h"], out = 1920, 1080, out.replace(".json", "_169.json")
    shot["banda"] = [0.0, 1.0]
    shot["sol"] = dict(sol, r=.11)
    for g, (size, y) in zip(shot.get("gfx", []), ((.12, .12), (.05, .88))):
        g.update(size=size, y=y)
json.dump(edl, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(out, dur, "cuadros")
