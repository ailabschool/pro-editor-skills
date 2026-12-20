#!/usr/bin/env python3
"""Genera edl.json de la demo. Los planos se escriben en orden y los subtítulos se anclan al plano donde arrancan.
  python3 build_edl.py                    -> edl.json (16:9, 1920x1080)
  python3 build_edl.py --formato 9:16     -> edl_916.json (1080x1920): títulos a la mitad (fracción del alto),
                                             tarjetas más anchas, tablero de datos apilado y cierre dentro del área segura"""
import json, sys
FMT = sys.argv[sys.argv.index("--formato") + 1] if "--formato" in sys.argv else "16:9"
assert FMT in ("16:9", "9:16"), "--formato 16:9 | 9:16"
VERT = FMT == "9:16"
def hv(h, v): return v if VERT else h          # valor para horizontal / vertical
S, C, G = [], [], []
def at(): return sum(s["dur"] for s in S)
def shot(**k): S.append(k); return at() - k["dur"]
def cap(f, words, gaps, **k):
    for n, w in enumerate(words):
        d = {"f": f + sum(gaps[:n]), "w": w}
        if n == 0: d["new"] = True; d.update(k)
        C.append(d)
V = lambda n: f"src/clip_{n}.mp4"

# 1. apertura: tarjeta luminosa que crece sobre un campo de fórmulas + título a la izquierda
shot(src="black", color="#000002", dur=44,
     gfx=[{"type": "textfield", "words": ["∫ f(x) dx", "E = mc²", "Δv = ve · ln(m0/m1)", "π", "∑", "1957", "1969", "F = ma", "λ", "2 3 5 7 11 13"]},
          {"type": "title", "text": "La", "size": hv(.045, .03), "weight": "SemiBold", "x": hv(.052, .104), "y": hv(.50, .575), "anchor": "l", "start": 2, "fade_in": 1},
          {"type": "title", "text": "carrera", "size": hv(.135, .09), "weight": "SemiBold", "x": hv(.05, .1), "y": hv(.585, .63), "anchor": "l", "start": 4, "fade_in": 1},
          {"type": "title", "text": "espacial", "size": hv(.055, .037), "weight": "SemiBold", "x": hv(.23, .42), "y": hv(.665, .685), "anchor": "l", "start": 14, "fade_in": 1}],
     cards=[{"src": V("02_earth"), "w": hv(.2, .34), "s": [1, 2.4], "x": hv(.12, 0), "y": hv(0, -.13), "border": 0, "shadow": 0, "pop": 1, "look": "cream"}])
# 2. empuje exponencial con giro + contador que sigue corriendo a través del corte
a = shot(src=V("02_earth"), dur=24, look="cream", cam={"s": [1.14, 7], "rz": [0, 30], "ease": "in_expo"})
G.append({"type": "counter", "start": a + 9, "dur": 41, "from": 1, "step": 2.4, "to": 66, "label": "años", "label_at": 27, "y": .48, "fade_in": 1, **({"x": .44} if VERT else {})})
shot(src=V("03_clouds"), dur=26, look="teal", cam={"s": [1.0, 1.12]})
# 3. cuadro blanco + tarjetas inclinadas a cadencia escalonada
a = shot(src=V("10_ocean"), dur=38, look="night", step=4, accent=["white"], cam={"s": [1.25, 1.1], "rz": [0, 8]}, fx={"zblur": .12},
         cards=[{"src": V("06_office"), "w": hv(.46, .66), "x": hv(-.22, -.13), "y": hv(-.2, -.27), "rz": [-14, -6], "look": "night"},
                {"src": V("09_computers"), "w": hv(.46, .66), "x": hv(.24, .14), "y": hv(-.12, -.12), "rz": [-14, -6], "look": "green", "start": 1},
                {"src": V("07_printing"), "w": hv(.5, .72), "x": .0, "y": hv(.3, .2), "rz": [-14, -6], "look": "cream", "start": 2}])
cap(a + 1, ["La", "IA", "tardó"], [6, 8])
# 4. tablero de fechas con negativo de 1 cuadro
a = shot(src="black", dur=20, accent=["invert"],
         gfx=[{"type": "flip", "per": 1.5, "values": [["ENE", "02"], ["FEB", "05"], ["MAR", "08"], ["MAY", "13"], ["JUN", "14"], ["AGO", "19"], ["SEP", "21"], ["OCT", "25"], ["NOV", "29"], ["DIC", "31"]]}])
cap(a + 1, ["doce", "meses"], [8])
C.append({"f": a + 20, "clear": True})
# 5. marca construida con puntos
shot(src="black", dur=17, clean=True, gfx=[{"type": "wordbuild", "text": "AI LAB", "size": .3, "color": "#ff7a1a"}])
# 6. corrida rápida con negativo solo del material a caballo del corte
a = shot(src=V("05_factory"), dur=14, look="teal", fx={"inv_tail": 1})
cap(a, ["en", "cambiar"], [5])
shot(src=V("08_bank"), dur=7, look="cream", cam={"s": [1.3, 1.36], "x": [-.05, .05], "rz": [-6, -2]}, fx={"mblur": .012, "inv_head": 1, "dof": {"strength": 1}})
a = shot(src=V("07_printing"), dur=8, look="cream", cam={"s": [1.05, 1.12]})
cap(a - 3, ["tu", "oficina"], [5])
shot(src=V("06_office"), dur=7, look="night")
# 7. retícula crema -> espera oscura -> empuje de aterrizaje
a = shot(src=V("02_earth"), dur=21, look="night", cam={"s": [.42, .42]}, fit="cover", tin={"type": "tiles", "frames": 6, "mode": "cream"})
cap(a, ["Pero", "casi", "nadie"], [3, 5])
a = shot(src=V("03_clouds"), dur=11, look="teal", cam={"s": [1, 4.5], "ease": "out_expo"}, **{"in": 2})
cap(a, ["lo", "notó"], [6])
# 8. ráfaga de un cuadro por clip, con etiqueta mono
shot(burst=[V(n) for n in ("05_factory", "11_crowd", "09_computers", "12_horses", "01_rocket", "08_bank", "10_ocean", "06_office", "07_printing", "03_clouds", "02_earth", "12_horses")],
     tags=["Fabrica-1952", "Multitud-plaza", "Radar-consola", "Rodeo-archivo", "Despegue-STS", "Cheque-banco", "Portaaviones", "Oficina-jefe", "Rotativa", "Huracan-orbita", "Tierra-limbo", "Rodeo-2"],
     dur=12, look="teal")
# 9. retícula desde negro y cambio por losetas a la versión con cajas de detección
a = shot(src=V("11_crowd"), dur=10, look="teal", tin={"type": "tiles", "frames": 5, "mode": "black", "seams": .3})
cap(a, ["Porque", "aprender"], [6])
shot(src=V("11_crowd"), dur=17, look="bw", tin={"type": "tiles", "frames": 3, "mode": "swap"}, gfx=[{"type": "boxes", "n": 60}], **{"in": 10 / 24})
# 10. tarjeta negra de énfasis: la línea crece 1 -> 1.62
a = shot(src="black", color="#010306", dur=26)
cap(a + 1, ["nunca", "fue", "suficiente"], [6, 8], grow=[1, 1.62])
# 11. blanco + negativo y trío de cohetes de 8 cuadros
a = shot(src=V("01_rocket"), dur=8, look="rocket", accent=["white", "invert"], cam={"s": [1, 1.03]})
cap(a + 1, ["Hay", "que", "construir"], [5, 5])
shot(src=V("01_rocket"), dur=8, look="rocket", cam={"s": [1.9, 1.96], "y": [.25, .22]}, **{"in": 2})
shot(src=V("01_rocket"), dur=9, look="amber", cam={"s": [1.3, 1.34], "y": [-.1, -.14]}, **{"in": 4})
# 12. siluetas con mapa de degradado + tartamudeo pixelado
shot(src=V("12_horses"), dur=22, look="maroon", cam={"s": [1.05, 1.1]}, tout={"type": "pixel"})
# 13. pantalla partida + título grande con banda de luz
a = shot(split=[{"src": V("06_office"), "cam": {"s": [1.6, 1.64], "x": [.2, .2]}}, {"src": V("09_computers"), "look": "night"}], dur=24, look="teal",
         gfx=[{"type": "title", "text": "inteligencia", "size": hv(.2, .1), "weight": "Bold", "y": hv(.56, .5), "start": 6, "fade_in": 1}, {"type": "band", "y0": .3, "y1": .45, "thick": hv(.12, .07), "alpha": .35}])
cap(a, ["con"], [])
C.append({"f": a + 6, "clear": True})
# 14. archivo con ojo de pez y ventana poligonal
shot(src=V("10_ocean"), dur=12, look="bw", fx={"barrel": .15})
shot(src=V("05_factory"), dur=14, look="amber", fx={"matte": [[.42, .0], [1.0, .0], [1.0, .78], [.62, .9], [.36, .62], [.3, .2]], "gain": [.3, 1.0]})
# 15. tablero de datos: barras blanco/naranja con líneas de barrido y telemetría
a = shot(src="black", color="#010003", dur=28, tin={"type": "streak", "frames": 1},
         gfx=[{"type": "bars", "values": [.92, .62, .81, .52, .92, .56], "colors": ["#bfbdbb", "#b16403"], "static": True, "scanlines": .04, "split": 5, "gap": 0, "x0": hv(.3, .12), "x1": hv(.5, .6), "base": hv(.98, .76), "height": hv(.6, .36)},
              {"type": "telemetry", "x": hv(.56, .12), "y": hv(.45, .22), "lines": ["alumnos activos  {a}", "empresas  {w}", "horas ahorradas  {b}", "{p}%  00:00:{s:02d}  {f}fps"]},
              {"type": "hud", "x": hv(.72, .78), "y": hv(.25, .58), "w": hv(.26, .28), "h": hv(.3, .2), "color": "#d08040"}])
cap(a + 2, ["Es", "lo", "que", "enseñamos"], [4, 4, 5])
# 16. llamada final, atenuación y cierre de marca que cruza el corte
a = shot(src=V("01_rocket"), dur=42, look="teal", cam={"s": [1.0, 1.06]}, tout={"type": "fadeout", "frames": 8, "to": .3}, **{"in": 1})
cap(a, ["Comenta", "IA"], [5])
cap(a + 18, ["y", "síguenos"], [4])
C.append({"f": a + 36, "clear": True})
G.append({"type": "sting", "start": a + 34, "dur": 8 + 40, "fade_out": 13, "frames": 11, "color": "#ff7a1a", "x": hv(.36, .17)})
G.append({"type": "title", "text": "AI Lab School", "size": hv(.09, .05), "weight": "Bold", "x": hv(.42, .28), "anchor": "l", "start": a + 40, "dur": 42, "fade_in": 6, "fade_out": 13})
shot(src=V("02_earth"), dur=27, look="night", fx={"gain": [.7, .0]})
shot(src="black", dur=13, clean=True)

json.dump({"w": hv(1920, 1080), "h": hv(1080, 1920), "fps": 24, "shots": S, "captions": C, "gfx": G}, open(hv("edl.json", "edl_916.json"), "w"), ensure_ascii=False, indent=1)
print(len(S), "planos,", at(), "cuadros,", round(at() / 24, 1), "s")
