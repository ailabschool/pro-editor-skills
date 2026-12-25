"""Receta suelta de la silueta roja (tutorial DdpGgJpO6Gs): un solo plano de 6 s que alterna color y silueta en piezas cortas,
con franja que revela, ventanas y sol detrás. Usa la misma patada del ejemplo principal.
Uso:  python3 build_edl_roja.py [--formato 16:9]  -> edl_roja.json · edl_roja_169.json"""
import json, sys

H = "16:9" in sys.argv
al, x, pie = (.73, .60, .855) if H else (.56, .50, .705)
fig = dict(src="src/el_patada.mp4", tiempo=[[0, .15], [60, .95], [84, 1.26], [144, 1.76]], alto=round(al / .565, 4), ancla=[.57, .975], x=x, y=pie)
patron = [[34, "silueta"], [4, "color"], [4, "silueta"], [4, "color"], [14, "silueta"],
          [8, "silueta", {"tipo": "franja", "de": .2, "a": .8, "ancho": .2}], [5, "color"], [31, "silueta"],
          [5, "silueta", {"tipo": "rect", "x0": .40, "y0": 0, "x1": .72, "y1": 1, "dentro": "claro"}],
          [5, "silueta", {"tipo": "rect", "x0": .20, "y0": .40, "x1": .90, "y1": .80, "dentro": "negativo"}], [36, "color"]]
s = dict(scene="sa_silueta_reel", dur=150, clean=True, look="none", src="src/cielo.mp4", **{"in": 1.0}, speed=.6, camara={"s": [1.05, 1.09]},
         natural={"mapa": "cielo_gris"}, curva=[2.45, .0135], rojo="#cf121a", tope="#e2261f", figuras=[fig], patron=patron,
         suelo=dict(y=pie - .015, curva=.025), sol=dict(src="src/luna.mp4", **{"in": .2}, disco=[.4766, .4102, .1954], x=.24 if H else .32, y=.32 if H else .24, r=.2))
assert sum(p[0] for p in patron) == 150
edl = {"w": 1920 if H else 1080, "h": 1080 if H else 1920, "fps": 25, "finish": {"vignette": 0, "grain": 0, "bloom": 0, "soft": 0, "ca": 0, "cap": 1}, "shots": [s], "gfx": []}
out = "edl_roja" + ("_169" if H else "") + ".json"
json.dump(edl, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1); print(out)
