#!/usr/bin/env python3
"""«El espejo de oro» — demo del documental de hipercorte con gente filmada (NASA) e imágenes del Webb (ESA/Webb).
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
def penumbra(fuerza=.42, w=.42, h=.13):
    """Menos luz en la toma solo detrás del renglón: el subtítulo blanco se lee sobre oro sin caja ni sombra en la letra."""
    return [{"type": "sombra_texto", "y": hv(.505, .5), "w": hv(w, min(w * 2, .9)), "h": hv(h, h * .62), "fuerza": fuerza}]
V = lambda n: f"src/{n}.mp4"
J = lambda n: f"src/{n}.jpg"
def enc(cx, cy, s0, s1=None, v=None):
    """Cámara que deja el punto (cx, cy) de la toma al centro del cuadro, sin salirse de ella. s0→s1 = escala en 16:9;
    v = (cx, cy, s0, s1) en 9:16 (ahí una toma 16:9 ya se recorta 3.16 veces: casi siempre basta 1.0 y elegir bien cx)."""
    s1 = s1 or s0
    if VERT and v:
        cx, cy, s0, s1 = (list(v) + [None])[:4] if len(v) == 3 else v
        s1 = s1 or s0
    W, H = hv((1920, 1080), (1080, 1920))
    def xy(s):
        w, h = s * max(W, H * 16 / 9), s * max(H, W * 9 / 16)
        lx, ly = (w - W) / 2, (h - H) / 2
        return max(-lx, min(lx, (.5 - cx) * w)) / W, max(-ly, min(ly, (.5 - cy) * h)) / H
    a, b = xy(s0), xy(s1)
    return {"s": [s0, s1], "x": [a[0], b[0]], "y": [a[1], b[1]]}

# ------------------------------------------------------------------ color: una sola intención para todo el material.
# Sombras azul petróleo, medios apagados y el oro como ámbar, nunca amarillo de catálogo.
ORO = {"stops": [[0, "#02060c"], [.28, "#132f3f"], [.55, "#97682f"], [.82, "#e6bd7c"], [1, "#fbead0"]], "mix": .64, "gamma": 1.14}
FRIO = {"stops": [[0, "#02050a"], [.35, "#173b4e"], [.7, "#8fabb1"], [1, "#f3ecdc"]], "mix": .62, "gamma": 1.16}
SALA = {"stops": [[0, "#010408"], [.32, "#102f3b"], [.68, "#7f9c9c"], [1, "#f1ecdc"]], "mix": .5, "gamma": 1.2}      # personas: la piel se queda
TINTA = {"stops": [[0, "#02060c"], [.4, "#175a6e"], [.75, "#8fc4bf"], [1, "#fff4dd"]], "mix": .8}
FUEGO = {"stops": [[0, "#080306"], [.4, "#5e2c16"], [.75, "#dc9440"], [1, "#ffe9c2"]], "mix": .5}
NEB = {"stops": [[0, "#02040a"], [.35, "#17394b"], [.68, "#b98552"], [1, "#fdf0d8"]], "mix": .4, "gamma": 1.2}          # nebulosas: menos caramelo

# 1. gancho: tarjeta luminosa que crece sobre un campo 3D de cifras del telescopio. El primer cuadro ya es la miniatura:
#    una persona en la grúa roja, diminuta frente al espejo.
APER = dict(src=V("grua_abierto"), foco=[.5, .44], zoom=1.0, dentro=dict(ORO, mix=.3), corre=hv(.09, 0), detras=J("tarantula"), detras_luz=.2,
            campo=["6.5 m", "18 espejos", "λ = 0.6–28 µm", "−233 °C", "1 500 000 km", "48 g Au", "L2", "13 500 000 000", "E = hν",
                   "z > 10", "40 K", "25 · 12 · 2021", "λ′ = λ (1 + z)", "c = 299 792 km/s"], campo_luz=.62,
            campo_libre=hv([0, .3, .47, .8], [0, .3, 1, .8]))
a = shot(scene="ap_tarjeta", dur=44, desde=13, ini=0, **APER)
G.append({"type": "titulo_apertura", "titulo": ["El", "espejo", "de oro"], "escala": hv(1.3, 1.24), "separa": hv(.022, .012), "start": a, "dur": 44, "over_finish": True})
# 2. zambullida al centro del espejo; el contador nace girado y cruza el corte
a = shot(scene="ap_zambullida", dur=20, punto=[.545, .37], ini=44 / 24, chispas=["#6f9aa6", "#c98a4a"], **APER)
G.append({"type": "contador_relieve", "start": a + 8, "dur": 12 + 24, "de": 1, "a": 18, "cuadros": 23, "persp": 12, "sufijo": "espejos", "sufijo_en": 24,
          "alto": hv(.28, .36), "x": hv(.46, .4)})
# 3. panal de luz sobre el espejo, casi a oscuras: la cifra manda
shot(scene="panal", src=V("espejo_noche"), ini=.5, dur=24, luz=.5, reticula=.42, color="#a9ccd2", look_toma=ORO, cam=enc(.5, .5, 1.3, 1.42, (.5, .5, 1.1, 1.2)))
# 4. blanco + negativo: tres tarjetas con manos y gente sobre túnel; la cámara empuja hacia el oro
a = shot(scene="tarjetas_tunel", dur=30, accent=["white", "invert"], empuja=14, colores=["#7a4c2e", "#33505c"], borde=0,
         srcs=[{"src": V("guantes"), "in": .2, "look": dict(ORO, mix=.45), "foco": [.62, .5], "zoom": 1.15}, {"src": V("grua_cerca"), "look": dict(ORO, mix=.25), "in": .2, "foco": [.4, .42], "zoom": 1.2},
               {"src": V("giran_oro"), "in": 0, "look": ORO, "zoom": 1.12}])
cap(a + 1, ["cubiertos", "con", "solo"], [6, 6])
a = shot(src=V("giran_oro"), dur=19, ini=30 / 24, look=dict(ORO, mix=.8), cam=enc(.52, .52, 1.16, 1.2, (.62, .52, 1.0, 1.04)), fx={"gain": .74}, gfx=penumbra(.45))
cap(a, ["48", "gramos", "de oro"], [5, 5])
# 5. plegado: el espejo, las manos y el parasol
a = shot(src=V("espejo_doblado"), dur=12, look=ORO, cam=enc(.5, .5, 1.0, 1.03), fx={"gain": .86})
cap(a, ["Doblado", "como"], [7])
shot(src=V("arnes"), dur=8, look=ORO, cam=enc(.6, .5, 1.05, 1.08, (.62, .5, 1.0, 1.03)), fx={"gain": .82})
a = shot(src=V("parasol_alto"), dur=11, look=FRIO, cam=enc(.5, .5, 1.1, 1.12, (.5, .5, 1.0)), fx={"gain": .8, "inv_tail": 1}, gfx=penumbra(.55, .3))
cap(a, ["origami"], [])
# 6. tablero de fechas: letras casi negras, la frase cae en el hueco -> trío de despegue con humo que fluye
a = shot(scene="bt_flap", dur=22, accent=["invert"], condensa=.42, hueco=[752, 1158])
cap(a + 1, ["y en", "Navidad"], [7])
HUMO = {"dir": [0, -.35], "amp": .05, "vel": 1.5, "desde": .42, "hasta": .62}
a = shot(scene="foto_viva", src=J("despegue_vias"), dur=16, look=TINTA | {"mix": .5}, s=[hv(1.1, 1.05), hv(1.22, 1.14)], x=hv(.45, .43), y=[hv(.335, .5), hv(.29, .47)], amp=.05, mov=[0, .02],
         flujo=HUMO, respira=.05, accent=["white"], fx={"gain": .82})
cap(a, ["despegó"], [])
shot(scene="foto_viva", src=J("despegue_fuego"), dur=7, look=FUEGO, s=[1.45, 1.6], x=hv(.3, .35), y=hv(.45, .5), amp=.05, flujo={"dir": [0, 1], "amp": .06, "vel": 2.4, "desde": .4, "hasta": .7}, respira=.05,
     chispas={"n": 70, "color": "#ffc46a", "sube": 1.6}, fx={"gain": .8})
shot(src=V("companeros"), dur=9, look=SALA, cam=enc(.5, .5, 1.0, 1.02, (.36, .5, 1.0, 1.02)), fx={"gain": .9})
# 7. retícula crema -> espera oscura: el telescopio, diminuto y arriba de la frase
a = shot(src=V("orbita"), dur=22, ini=.45, look="none", cam=enc(.575, .66, 1.45, 1.58, (.565, .6, 1.18, 1.28)), tin={"type": "tiles", "frames": 7, "mode": "cream", "color": "#cfc6b2"})
cap(a + 1, ["a un", "millón y medio", "de kilómetros"], [5, 8], **hv({}, {"y": .62}))
# 8. 344 puntos de rastreo reales sobre la toma aérea + conteo
a = shot(scene="rastreo_puntos", src=V("parasol_aereo"), dur=33, ini=.2, n=344, llena=28, look_toma=FRIO, fondo=hv(.56, .5), color="#c9dde2", acento="#d9843c", cam=enc(.5, .5, 1.0),
         etiquetas=hv(7, 5), tin={"type": "tiles", "frames": 4, "mode": "swap"})
clear(a)
G.append({"type": "contador_relieve", "start": a + 2, "dur": 31, "de": 1, "a": 344, "cuadros": 26, "alto": hv(.27, .31), "x": .5, "y": hv(.40, .42)})
cap(a + 6, ["cosas", "podían", "fallar"], [6, 6], y=hv(.63, .55))
# 9. tarjeta negra de énfasis
a = shot(src="black", color="#010306", dur=26)
cap(a + 1, ["y nadie", "podía", "repararlo"], [6, 6], grow=[1, hv(1.62, 1.4)])
# 10. la espera tiene cara: sala de control en ventana con bordes suaves (así salen las entrevistas del reel)
VENT = hv({"ar": 1.5, "h": 1.0, "feather": 5}, None)
def cara(src, dur, cam, **k):
    if VENT: k["window"] = VENT
    return shot(src=V(src), dur=dur, look=SALA, cam=cam, **k)
a = cara("sala_control", 10, enc(.5, .5, 1.02, 1.04, (.5, .5, 1.0, 1.02)), accent=["white", "invert"], fx={"gain": .8})
clear(a + 1)
a = cara("audifono", 14, enc(.46, .5, 1.02, 1.05, (.44, .5, 1.0, 1.03)), ini=.55)
cap(a, ["Dos", "semanas"], [4])
a = cara("mirada", 10, enc(.44, .52, 1.1, 1.13, (.45, .5, 1.05, 1.08)))
cap(a, ["después"], [])
# 11. se abre, y el equipo lo celebra: 8 de enero de 2022, la toma real de ese momento. Sin texto: el plano respira
a = shot(src=V("parasol_vuelo"), dur=8, ini=.8, look=FRIO, cam=enc(.5, .5, 1.0, 1.02), fx={"gain": .82})
cap(a, ["se", "abrió"], [8])
shot(src=V("espejo_abierto"), dur=11, ini=.3, look=ORO, cam=enc(.5, .5, 1.0, 1.04, (.46, .5, 1.0, 1.04)), fx={"gain": .76, "inv_tail": 1}, gfx=penumbra(.5, .32))
a = shot(src=V("aplauso"), dur=20, look=SALA | {"mix": .55}, cam=enc(.6, .5, 1.04, 1.07, (.62, .5, 1.0, 1.03)), accent=["white"], fx={"gain": .96})
clear(a)
shot(src=V("aplauso_manos"), dur=12, ini=.2, look=SALA | {"mix": .55}, cam=enc(.66, .5, 1.1, 1.13, (.8, .5, 1.0, 1.02)), fx={"gain": .96})
# 12. match cut de círculos: la cámara de pruebas ya es un círculo; de ahí, 14 imágenes con la misma apertura
OC = [("camara_redonda", .5, .49, .45, .1), ("rueda", .635, .475, .40, 0), ("camara_redonda", .5, .49, .45, .3), ("anillo", .235, .5, .36, 0), ("tarantula", .57, .56, .5, 0), ("espejo_noche", .5, .5, .62, .4),
      ("rho", .52, .66, .34, 0), ("audifono", .42, .5, .46, .4), ("campo_profundo", .5, .5, .4, 0), ("mirada", .42, .5, .46, .2), ("acantilados", .4, .4, .4, 0), ("anillo", .235, .5, .36, 0), ("rueda", .635, .475, .34, 0), ("anillo", .765, .5, .34, 0)]
a = shot(scene="ocular_propio", dur=27, diam=[hv(1.6, 1.5), hv(.92, .94)], giro=10, look_toma=NEB, gfx=penumbra(.4, .3),
         discos=[{"src": (J if n in ("rueda", "anillo", "tarantula", "rho", "campo_profundo", "acantilados") else V)(n), "c": [x, y], "r": r, "in": t} for n, x, y, r, t in OC])
cap(a + 1, ["Y", "miró en"], [11])
# 13. la palabra que completa la frase cruza el corte: cámara térmica -> nube helada
a = shot(src=V("tecnicos"), dur=12, ini=1.2, look="none", cam=enc(.5, .5, 1.05, 1.1), post=[{"type": "termico", "sube": 1.5, "pre": True}], accent=["white"])
clear(a)
shot(scene="foto_viva", src=J("rho"), dur=12, look=NEB, s=[1.1, 1.2], x=.5, y=[.62, .58], amp=.04, mov=[.03, 0], chispas={"n": 40, "color": "#cfe3ff", "sube": .3}, fx={"gain": .55})
G.append({"type": "title", "text": "infrarrojo", "size": hv(.15, .084), "weight": "Inter-Medium", "tracking": -.045, "y": hv(.52, .47), "start": a, "dur": 24, "over_finish": True})
G.append({"type": "band", "y0": .22, "y1": .74, "thick": hv(.1, .06), "alpha": .3, "start": a + 8, "dur": 16})
# 14. muro de imágenes: retroceso 1 -> 0.22, con la gente entre las nebulosas
a = shot(scene="muro_tarjetas", dur=20, seed=11, look="none", tin={"type": "invert", "frames": 1},
         srcs=[J("acantilados"), [V("audifono"), .3, SALA], J("rueda"), [V("grua_cerca"), .3, ORO], J("pilares"), [V("guantes"), .4, ORO], J("rho"), [V("aplauso"), .3, SALA], J("campo_profundo"), [V("grua_abierto"), .4, ORO], J("anillo"), J("tarantula")])
cap(a, ["luz", "de hace"], [7])
# 15. campo profundo: empuje suave
a = shot(scene="foto_viva", src=J("campo_profundo"), dur=20, look=NEB, s=[1.0, 1.42], x=.46, y=.48, amp=.0, ease="in", chispas={"n": 50, "color": "#ffe0b0", "sube": .2}, fx={"gain": .82})
cap(a, ["13 mil", "millones", "de años"], [5, 5])
# 16. contraplano: quien mira y lo que vio
a = shot(src=V("grua_cerca"), dur=12, ini=.3, look=ORO, cam=enc(.4, .5, 1.12, 1.15, (.42, .5, 1.0, 1.03)), accent=["white", "invert"], fx={"gain": .78})
cap(a + 3, ["Esto", "fue"], [5])
a = shot(scene="foto_viva", src=J("acantilados"), dur=22, look=NEB, s=[hv(1.24, 1.16), hv(1.06, 1.0)], x=[hv(.46, .3), hv(.54, .4)], y=[.55, .5], amp=.09, mov=[-.05, .03],
         flujo={"dir": [.6, -.5], "amp": .022, "vel": .6, "zona": "todo"}, chispas={"n": 60, "color": "#ffcf9a", "sube": .5}, respira=.03, fx={"gain": .8})
cap(a, ["lo que", "vio"], [6])
# 17. corrida final 8/8
a = shot(scene="foto_viva", src=J("pilares"), dur=8, look=NEB, s=[1.05, 1.16], x=.55, y=[hv(.3, .5), hv(.26, .47)], amp=.07, flujo={"dir": [.4, -.6], "amp": .02, "vel": .8, "zona": "todo"}, fx={"gain": .82})
clear(a)
shot(scene="foto_viva", src=J("rueda"), dur=8, look=NEB, s=[hv(1.0, 1.1), hv(1.12, 1.22)], x=hv(.52, .62), y=.47, amp=.02, mov=[.03, 0], fx={"gain": .82}, tout={"type": "tiles_in", "frames": 4, "color": "#cfc6b2"})
# 18. llamada final: la persona, la grúa y el espejo de perfil; la frase cae en el aire oscuro que hay entre ellos
a = shot(src=V("grua_lado"), dur=42, look=dict(ORO, mix=.35), fx={"gain": 1.45}, cam=enc(.46, .6, 1.2, 1.26, (.42, .5, 1.0, 1.05)), tin={"type": "tiles", "frames": 5, "mode": "cream", "color": "#cfc6b2"},
         tout={"type": "fadeout", "frames": 12, "to": 1.0})
cap(a, ["Comenta", "ESPEJO"], [5], x=hv(.33, .5), y=hv(.69, .63))
cap(a + 17, ["y", "síguenos"], [4], x=hv(.33, .5), y=hv(.69, .63))
clear(a + 32)
G.append({"type": "logo_cierre", "start": a + 34, "dur": 8 + 32, "fade_start": 28, "fade": 12})
shot(src="black", dur=32, clean=True)

EDL = {"w": hv(1920, 1080), "h": hv(1080, 1920), "fps": 24,
       "finish": {"vignette": .55, "grain": .032, "bloom": .34, "soft": .55, "ca": .0022, "cap": .88, "saturation": .96},
       "caption_style": {"size": hv(.064, .037), "weight": "Inter-Medium", "color": "#ffffff", "tracking": -.03, "shadow": 0, "x": .5, "y": hv(.505, .5), "max_w": hv(.9, .84)},
       "shots": S, "captions": C, "gfx": G}
json.dump(EDL, open(hv("edl.json", "edl_916.json"), "w"), ensure_ascii=False, indent=1)
print(len(S), "planos,", at(), "cuadros,", round(at() / 24, 1), "s")
