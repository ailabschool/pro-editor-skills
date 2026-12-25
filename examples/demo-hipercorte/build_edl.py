#!/usr/bin/env python3
"""«El espejo de oro» — demo del documental de hipercorte con material moderno a color (NASA y ESA/Webb).
  python3 build_edl.py                    -> edl.json (16:9, 1920x1080)
  python3 build_edl.py --formato 9:16     -> edl_916.json (1080x1920): otro encuadre por plano, tarjetas apiladas, títulos y
                                             cifras dentro del área segura
Los planos se escriben en orden y cada subtítulo se ancla al plano donde arranca: para usar tu contenido cambia src, textos y
"in"; deja las duraciones y las curvas."""
import json, sys
FMT = sys.argv[sys.argv.index("--formato") + 1] if "--formato" in sys.argv else "16:9"
assert FMT in ("16:9", "9:16"), "--formato 16:9 | 9:16"
VERT = FMT == "9:16"
def hv(h, v): return v if VERT else h          # valor para horizontal / vertical
S, C, G = [], [], []
def at(): return sum(s["dur"] for s in S)
def shot(**k):
    if "ini" in k: k["in"] = k.pop("ini")
    S.append(k); return at() - k["dur"]
def cap(f, words, gaps, **k):
    for n, w in enumerate(words):
        d = {"f": f + sum(gaps[:n]), "w": w}
        if n == 0: d["new"] = True; d.update(k)
        C.append(d)
def clear(f): C.append({"f": f, "clear": True})
V = lambda n: f"src/{n}.mp4"
J = lambda n: f"src/{n}.jpg"
enc = lambda s0, s1, x=0, y=0, **k: {"s": [s0, s1], "x": [x, x], "y": [y, y], **k}      # cámara casi quieta

# ------------------------------------------------------------------ color: sombras azul petróleo, oro que no se quema
ORO = {"stops": [[0, "#02060d"], [.28, "#123044"], [.55, "#a9762f"], [.82, "#f3c877"], [1, "#fff3d8"]], "mix": .3}
FRIO = {"stops": [[0, "#02050b"], [.35, "#1a4258"], [.7, "#9fb9bd"], [1, "#fbf3e2"]], "mix": .42}
TINTA = {"stops": [[0, "#02060c"], [.4, "#175a6e"], [.75, "#8fc4bf"], [1, "#fff4dd"]], "mix": .8}
FUEGO = {"stops": [[0, "#080306"], [.4, "#6b2f14"], [.75, "#f0a23c"], [1, "#fff2cf"]], "mix": .4}

# 1. gancho: tarjeta luminosa que crece sobre un campo 3D de cifras del telescopio. El primer cuadro ya es la miniatura.
APER = dict(src=V("espejo_abierto"), foco=[.5, .44], zoom=1.06, dentro=ORO, corre=hv(.09, 0), detras=J("tarantula"), detras_luz=.5,
            campo=["6.5 m", "18 espejos", "λ = 0.6–28 µm", "−233 °C", "1 500 000 km", "48 g Au", "L2", "13 500 000 000", "E = hν",
                   "z > 10", "40 K", "25 · 12 · 2021", "λ′ = λ (1 + z)", "c = 299 792 km/s"], campo_luz=1.25)
shot(scene="ap_tarjeta", dur=44, desde=13, titulo=["El", "espejo", "de oro"], titulo_escala=hv(1.42, 1.3), ini=.1, **APER)
# 2. zambullida al centro del espejo; el contador nace girado y cruza el corte
a = shot(scene="ap_zambullida", dur=22, punto=[.47, .45], ini=.1 + 44 / 24, **APER)
G.append({"type": "contador_relieve", "start": a + 9, "dur": 13 + 26, "de": 1, "a": 18, "cuadros": 24, "persp": 13, "sufijo": "espejos", "sufijo_en": 26,
          "alto": hv(.32, .38), "x": hv(.46, .4)})
# 3. panal de luz sobre la nebulosa
shot(scene="panal", src=J("tarantula"), dur=26, luz=.95, reticula=.75, cam=enc(1.08, 1.2))
# 4. blanco + negativo: tres tarjetas sobre túnel; la cámara empuja hacia el oro
a = shot(scene="tarjetas_tunel", dur=32, accent=["white", "invert"], empuja=14,
         srcs=[{"src": V("tecnicos"), "in": 1.0, "look": ORO, "foco": [.5, .3], "zoom": 1.2}, {"src": V("espejo_noche"), "look": ORO, "in": .4}, {"src": V("oro_macro"), "zoom": 1.15}])
cap(a + 1, ["cubiertos", "con", "solo"], [6, 6])
a = shot(src=V("oro_macro"), dur=13, ini=.35, look="none", cam=enc(1.2, 1.26), fx={"inv_tail": 1})
cap(a, ["48", "gramos", "de oro"], [4, 4])
# 5. plegado
a = shot(src=V("espejo_doblado"), dur=15, look=ORO, cam=enc(1.0, 1.03))
cap(a, ["Doblado", "como"], [7])
a = shot(src=V("parasol_alto"), dur=11, look=FRIO, cam=enc(hv(1.12, 1.0), hv(1.12, 1.0), 0, hv(.05, 0)))
cap(a, ["origami"], [])
# 6. tablero de fechas con negativo de 1 cuadro -> trío de despegue con humo que fluye
a = shot(src="black", dur=18, accent=["invert"],
         gfx=[{"type": "flip", "per": 1.4, "color": "#8c999f", "values": [["ENE", "02"], ["MAR", "09"], ["ABR", "17"], ["MAY", "13"], ["JUN", "28"], ["AGO", "19"], ["SEP", "21"], ["OCT", "18"], ["NOV", "29"], ["DIC", "25"]]}])
cap(a + 1, ["y en", "Navidad"], [7])
HUMO = {"dir": [0, -.35], "amp": .05, "vel": 1.5, "desde": .42, "hasta": .62}
a = shot(scene="foto_viva", src=J("despegue_vias"), dur=17, look=TINTA | {"mix": .25}, s=[hv(1.1, 1.05), hv(1.22, 1.14)], x=hv(.47, .52), y=[hv(.335, .5), hv(.29, .47)], amp=.05, mov=[0, .02],
         flujo=HUMO, respira=.05, accent=["white"])
cap(a, ["despegó"], [])
shot(scene="foto_viva", src=J("despegue_fuego"), dur=8, look=FUEGO, s=[1.1, 1.22], x=hv(.5, .5), y=hv(.45, .5), amp=.05, flujo={"dir": [0, 1], "amp": .06, "vel": 2.4, "desde": .4, "hasta": .7}, respira=.09,
     chispas={"n": 70, "color": "#ffc46a", "sube": 1.6})
shot(scene="foto_viva", src=J("despegue_cielo"), dur=9, look=TINTA | {"mix": .35}, s=[1.0, 1.1], x=.5, y=[hv(.33, .5), hv(.29, .46)], amp=.03, flujo={"dir": [0, 1], "amp": .05, "vel": 2.4, "desde": .7, "hasta": .9}, fx={"inv_tail": 1})
# 7. retícula crema -> espera oscura: el telescopio, diminuto
a = shot(src=V("orbita"), dur=25, ini=.45, look="none", cam=enc(hv(1.25, 1.35), hv(1.38, 1.5), hv(-.03, -.09), .02), tin={"type": "tiles", "frames": 7, "mode": "cream", "color": "#e9dfc8"})
cap(a + 1, ["a un", "millón y medio", "de kilómetros"], [5, 9])
# 8. 344 puntos de rastreo reales sobre la toma aérea + conteo
a = shot(scene="rastreo_puntos", src=V("parasol_aereo"), dur=38, ini=.2, n=344, llena=30, look_toma=FRIO, fondo=.74, cam=enc(1.0, 1.0),
         etiquetas=hv(9, 6), tin={"type": "tiles", "frames": 4, "mode": "swap"})
clear(a)
G.append({"type": "contador_relieve", "start": a + 2, "dur": 36, "de": 1, "a": 344, "cuadros": 28, "alto": hv(.3, .33), "x": .5, "y": hv(.42, .42)})
cap(a + 6, ["cosas", "podían", "fallar"], [6, 6], y=hv(.66, .56))
# 9. tarjeta negra de énfasis
a = shot(src="black", color="#010306", dur=28)
cap(a + 1, ["y nadie", "podía", "repararlo"], [6, 7], grow=[1, hv(1.62, 1.4)])
# 10. blanco + negativo y trío de 8 cuadros: se abre
a = shot(src=V("parasol_vuelo"), dur=9, ini=.8, look=FRIO, accent=["white", "invert"], cam=enc(1.0, 1.02))
cap(a + 2, ["Pero", "se", "abrió"], [7, 6])
shot(src=V("espejo_noche"), dur=8, ini=.2, look=ORO, cam=enc(1.0, 1.02))
shot(src=V("espejo_abierto"), dur=13, ini=.3, look=ORO, cam=enc(1.0, 1.04, hv(0, .02)), fx={"inv_tail": 1})
# 11. match cut de círculos: 14 imágenes, la misma apertura
OC = [("espejo_abierto", .43, .43, .42, .2), ("rueda", .635, .475, .40, 0), ("tecnicos", .5, .1, .5, 1.4), ("anillo", .235, .5, .36, 0), ("tarantula", .57, .56, .5, 0), ("espejo_noche", .5, .5, .62, .4),
      ("rho", .52, .66, .34, 0), ("oro_macro", .5, .5, .5, .3), ("campo_profundo", .5, .5, .4, 0), ("espejo_doblado", .5, .5, .3, .6), ("acantilados", .4, .4, .4, 0), ("anillo", .765, .5, .36, 0), ("rueda", .635, .475, .34, 0), ("anillo", .235, .5, .34, 0)]
a = shot(scene="ocular_propio", dur=30, diam=[hv(1.6, 1.5), hv(.92, .94)], giro=10,
         discos=[{"src": (V if n in ("espejo_abierto", "tecnicos", "espejo_noche", "oro_macro", "espejo_doblado") else J)(n), "c": [x, y], "r": r, "in": t} for n, x, y, r, t in OC])
cap(a + 1, ["Y", "miró"], [13])
# 12. título de una palabra que cruza el corte: cámara térmica -> nube helada
a = shot(src=V("tecnicos"), dur=13, ini=1.2, look="none", cam=enc(1.05, 1.1), post=[{"type": "termico", "sube": 1.75, "pre": True}], accent=["white"])
clear(a)
shot(scene="foto_viva", src=J("rho"), dur=13, look="none", s=[1.1, 1.2], x=.5, y=[.62, .58], amp=.04, mov=[.03, 0], chispas={"n": 40, "color": "#cfe3ff", "sube": .3}, fx={"gain": .62})
G.append({"type": "title", "text": "infrarrojo", "size": hv(.235, .098), "weight": "Bold", "y": hv(.52, .47), "start": a, "dur": 26, "over_finish": True})
G.append({"type": "band", "y0": .22, "y1": .74, "thick": hv(.1, .06), "alpha": .4, "start": a + 8, "dur": 18})
# 13. muro de imágenes: retroceso 1 -> 0.22
a = shot(scene="muro_tarjetas", dur=25, seed=11, look="none", tin={"type": "invert", "frames": 1},
         srcs=[J("acantilados"), J("pilares"), J("rueda"), J("tarantula"), [V("espejo_abierto"), .4, ORO], J("rho"), J("campo_profundo"), J("anillo"), [V("tecnicos"), 1.2, ORO], J("acantilados"), J("pilares"), J("tarantula")])
cap(a, ["luz", "de hace"], [8])
# 14. campo profundo: empuje suave
a = shot(scene="foto_viva", src=J("campo_profundo"), dur=24, look="none", s=[1.0, 1.42], x=.46, y=.48, amp=.0, ease="in", chispas={"n": 50, "color": "#ffe0b0", "sube": .2})
cap(a, ["13 mil", "millones", "de años"], [6, 6])
# 15. blanco + negativo -> la imagen: acantilados en 2.5D, gas que fluye
a = shot(scene="foto_viva", src=J("acantilados"), dur=40, look="none", s=[hv(1.24, 1.16), hv(1.06, 1.0)], x=[hv(.46, .3), hv(.54, .4)], y=[.55, .5], amp=.09, mov=[-.05, .03],
         flujo={"dir": [.6, -.5], "amp": .022, "vel": .6, "zona": "todo"}, chispas={"n": 80, "color": "#ffcf9a", "sube": .5}, respira=.03, accent=["white", "invert"])
cap(a + 3, ["Esto", "fue", "lo que vio"], [6, 5])
# 16. corrida final 8/8/8
a = shot(scene="foto_viva", src=J("pilares"), dur=9, look="none", s=[1.05, 1.16], x=.55, y=[hv(.3, .5), hv(.26, .47)], amp=.07, flujo={"dir": [.4, -.6], "amp": .02, "vel": .8, "zona": "todo"})
clear(a)
shot(scene="foto_viva", src=J("rueda"), dur=8, look="none", s=[hv(1.0, 1.1), hv(1.12, 1.22)], x=hv(.52, .62), y=.47, amp=.02, mov=[.03, 0])
shot(scene="foto_viva", src=J("tarantula"), dur=8, look="none", s=[1.16, 1.05], x=.56, y=.5, amp=.05, tout={"type": "tiles_in", "frames": 4, "color": "#e9dfc8"})
# 17. llamada final, atenuación y cierre de marca que cruza el corte
a = shot(scene="foto_viva", src=J("pilares"), dur=42, look="none", s=[hv(1.02, 1.2), hv(1.14, 1.32)], x=hv(.5, .5), y=[hv(.36, .33), hv(.28, .29)], amp=.07, flujo={"dir": [.4, -.6], "amp": .02, "vel": .6, "zona": "todo"},
         chispas={"n": 80, "color": "#ffd9a6", "sube": .5}, tin={"type": "tiles", "frames": 5, "mode": "cream", "color": "#e9dfc8"}, tout={"type": "fadeout", "frames": 10, "to": .55})
cap(a, ["Comenta", "ESPEJO"], [5])
cap(a + 17, ["y", "síguenos"], [4])
clear(a + 33)
G.append({"type": "logo_cierre", "start": a + 32, "dur": 10 + 40, "fade_start": 37, "fade": 13})
shot(scene="foto_viva", src=J("campo_profundo"), dur=27, look="none", s=[1.2, 1.3], x=.5, y=.5, amp=0, fx={"gain": [.4, .0]})
shot(src="black", dur=13, clean=True)

EDL = {"w": hv(1920, 1080), "h": hv(1080, 1920), "fps": 24,
       "finish": {"vignette": .42, "grain": .03, "bloom": .32, "soft": .35, "ca": .002, "cap": .93, "contrast": 1.12, "saturation": 1.08},
       "caption_style": {"size": hv(.064, .037), "weight": "SemiBold", "color": "#ffffff", "tracking": -0.035, "shadow": .06, "x": .5, "y": hv(.505, .5), "max_w": hv(.9, .84)},
       "shots": S, "captions": C, "gfx": G}
json.dump(EDL, open(hv("edl.json", "edl_916.json"), "w"), ensure_ascii=False, indent=1)
print(len(S), "planos,", at(), "cuadros,", round(at() / 24, 1), "s")
