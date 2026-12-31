"""Ejemplo «Apagas las velas»: por qué un olor te regresa a la infancia. 24 fps, 22 s; el último cuadro empata con el primero.

    python3 build_edl.py [--formato 16:9|9:16]   →  edl.json / edl_169.json y edl_916.json

Un olor no se puede filmar, y ahí entran los insertos del plugin ig_insertos: humo, dibujo de crayón, película de casa, nervios
que se encienden, aro de luz, doble exposición, página de diccionario y papel que se quema. Cada uno dura de 1.5 a 3 s y sale donde lo pide la frase.
Las tomas son de Mixkit y no vienen en el repo: python3 ../../kit/material.py . las baja y las corta.
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
C = lambda n: "src/%s.mp4" % n
# un solo etalonaje: negro café, piel de vela, luces cremosas; el rojo del rodaje baja de color
def look(mix=.46, gamma=1.0):
    return {"stops": [[0, "#050303"], [.26, "#2a120d"], [.60, "#a65a33"], [1, "#ffe6bd"]], "mix": mix, "gamma": gamma}
MECHAS = [[.384, .372], [.497, .372], [.632, .366]]          # dónde está cada mecha en la toma del pastel

def edl(formato="16:9"):
    v = formato != "16:9"
    W, H = (1080, 1920) if v else (1920, 1080)
    e = lambda h, ver: ver if v else h

    def frase(t, x=None, y=None, an=None, **k):
        g = dict({"type": "ig_frase", "texto": t, "start": 0, "fuente": "serif", "alto": e(.044, .055), "color": "#f6e7cb", "tr": -.005, "escala_clave": 1.12}, **k)
        g["x"], g["y"], g["an"] = x if x is not None else .5, y if y is not None else e(.86, .70), an or "c"
        g.setdefault("ancho", e(.6, .82))
        return g

    def toma(src, dur, ini=0.0, s=(1.04, 1.0), x=0.0, y=0.0, mix=.46, **k):
        d = {"src": C(src), "dur": dur, "in": ini, "look": look(mix), "cam": {"s": list(s), "x": x if isinstance(x, list) else [x, x], "y": y if isinstance(y, list) else [y, y], "ease": "linear"}}
        d.update(k)
        return d

    pastel = {"foco": e([.5, .5], [.505, .5]), "zoom": e(1.12, 1.0)}
    velas = [{"src": C("pastel"), "in": .2, "foco": [.497, .335]}, {"src": C("copa"), "in": .25, "foco": [.470, .405]}, {"src": C("ojos"), "in": 2.3, "foco": [.524, .302]}]
    aro = [e({"src": C("vaso"), "in": .1, "foco": [.489, .345]}, {"src": C("vaso_v"), "in": .2, "foco": [.485, .270]})] + velas
    shots = [
        # 1. las velas se apagan solas al final del plano
        dict(toma("pastel", 48, 1.02, (e(1.12, 1.0),) * 2, x=e(0, -.01)), gfx=[frase("Apagas las velas", tiempos=[-3, -3, -3])]),
        # 2. humo: sale de las mismas tres mechas
        {"scene": "ig_humo", "dur": 42, "src": C("pastel"), "in": 3.02, "focos": MECHAS, "look": "none", "sube": e(.56, .34), **pastel,
         "gfx": [frase("y el humo te alcanza.", cada=3)]},
        toma("respira", 28, .1, (1.03, 1.08), x=e(0, .205), gfx=[frase("Cierras los ojos.", e(.07, .5), None, e("l", "c"), cada=4)]),
        # 3. dibujo de crayón a la luz de la vela
        {"scene": "ig_simbolico", "modo": "dibujo", "dur": 54, "look": "none", "gfx": [frase("La casa de tu *abuela.*", start=6, dur=48, cada=3, y=e(.88, .775), sombra=.95)]},
        # 4. película de casa
        {"scene": "ig_pelicula", "dur": 40, "src": C("camina"), "in": .2, "zoom": e(1.0, 1.0), "foco": e([.5, .5], [.49, .5]), "empalmes": [0, 23], "look": "none", "gfx": [frase(e("Tienes|siete años.", "Tienes siete años."), e(.90, .5), e(.5, .785), e("r", "c"), cada=4, sombra=e(.55, 1.0))]},
        # 5. la fila y el que entra directo
        {"scene": "ig_simbolico", "modo": "ramas", "dur": 74, "enciende_en": 47, "rotulos": ["vista", "oído", "tacto", "gusto"], "rotulo_directo": "olfato", "look": "none",
         "gfx": [frase("Los otros sentidos hacen fila.", e(.07, .5), e(.88, .655), e("l", "c"), dur=40, sale=3, ancho=e(.5, .82), sombra=e(.6, 1.0)), frase("El olfato entra *directo*", e(.07, .5), e(.88, .655), e("l", "c"), start=42, dur=32, cada=3, sombra=e(.6, 1.0))]},
        # 6. el aro no se mueve; cambian las tomas
        {"scene": "ig_aro", "dur": 48, "cada": 12, "srcs": aro, "look": look(.40), "gfx": [frase("a donde guardas lo que *sentiste.*", y=e(.88, .72), cada=4)]},
        # 7. doble exposición: el recuerdo se revela dentro de ella
        {"scene": "ig_doble", "dur": 58, "src": C("perfil"), "in": .3, "foco": e([.5, .5], [.462, .5]), "origen": e([.552, .400], [.815, .415]), "hilo": e([.86, 1.02], [.98, .92]), "relleno": C("pastel"), "in_relleno": .1,
         "relleno_en": e([.325, .405], [.325, .400]), "zoom_relleno": e(.80, .60), "relleno_hasta": e(.545, .525), "relleno_luz": .92, "entra": 25, "look": look(.36), "gfx": [frase("Por eso no lo recuerdas:|*regresas.*", e(.93, .5), e(.30, .74), e("r", "c"), tiempos=[8, 11, 14, 17, 20, 32])]},
        # 8. la palabra existe
        {"scene": "ig_diccionario", "dur": 58, "texto": "efecto Proust", "look": "none"},
        # 9. la página se quema y ella abre los ojos
        dict(toma("ojos", 44, .3, (1.0, 1.05), x=e(0, .16)), tin={"type": "ig_quema", "frames": 27, "origen": e([.66, .60], [.62, .56])}),
        # 10. al revés: las velas se vuelven a encender y el video empata con su primer cuadro
        dict(toma("pastel", 46, 3.22, (e(1.12, 1.0),) * 2, x=e(0, -.01)), speed=-1.0, gfx=[frase("*Otra vez.*", start=16, dur=30, cada=3)]),
    ]
    g0 = sum(s["dur"] for s in shots[:9])
    gfx = [frase(e("Dura lo que dura el humo.", "Dura lo|que dura|el humo."), .93, e(.86, .60), "r", start=g0 + 17, dur=27, cada=2)]
    return {"w": W, "h": H, "fps": 24, "finish": {"vignette": .18, "grain": .040, "bloom": .16, "soft": .22, "ca": .0008, "cap": .985, "contrast": 1.08, "pivot": 18}, "shots": shots, "captions": [], "gfx": gfx}

def catalogo(formato="16:9"):
    """Los insertos que no caben en la historia y las transiciones de recorte, con las mismas tomas."""
    v = formato != "16:9"
    W, H = (1080, 1920) if v else (1920, 1080)
    e = lambda h, ver: ver if v else h
    sub = {"fuente": "serif", "sub_alto": e(.044, .055)}
    velas = [[C("vaso"), .1], [C("copa"), .2], [C("pastel"), .2], [C("respira"), .3]]
    toma = lambda src, dur, ini=0.0, **k: dict({"src": C(src), "dur": dur, "in": ini, "look": look(.46), "cam": {"s": [1.04, 1.0], "x": [k.pop("x", 0)] * 2, "y": [0, 0], "ease": "linear"}}, **k)
    shots = [
        {"scene": "ig_simbolico", "modo": "ojos", "dur": 54, "src": C("ojos"), "in": 1.9, "ojos": [.255, .245, .575, .385], "sub": "Todos voltean a verte.", "look": look(.55), **sub},
        {"scene": "ig_rostro", "dur": 52, "src": C("mesa"), "in": .2, "sub": "Hay olores que no perdonan.", "sub_estilo": "maquina", "look": "none"},
        {"scene": "ig_pelicula", "dur": 27, "sub": "Pasaron los años.", "look": "none", "paleta": ["#1c1512", "#241b16", "#15100e"]},
        toma("mesa", 34, .2, tin={"type": "ig_motas", "frames": 12}),
        {"scene": "ig_materia", "dur": 40, "cada": 5, "sub": "Papel, pintura, tinta, fuego.", "sub_estilo": "maquina", "look": "none"},
        toma("album", 34, .2, x=e(0, .1), tin={"type": "ig_astillas", "frames": 12}),
        {"scene": "ig_simbolico", "modo": "dibujo", "figura": "foco", "dur": 48, "look": "none"},
        {"scene": "ig_grano", "dur": 48, "texto": "Respira hondo", "look": "none"},
        toma("copa", 34, .2, x=e(0, 0), tin={"type": "ig_remolino", "frames": 14}),
        {"scene": "ig_metamorfosis", "dur": 60, "cada": 10, "srcs": velas, "in": .1, "color": "#ffc27a", "sub": "Una llama nunca es la misma.", "look": "none", **sub},
        {"scene": "ig_pintura", "dur": 66, "src": C("camina"), "in": .2, "forma": "gota", "look": "none"},
        {"scene": "ig_fichas", "dur": 81, "cada": 18, "cada_mult": 15, "fichas": [{"a": "primero", "icono": "vela", "b": "una"}, {"a": "luego", "icono": "vela", "b": "otra"}], "remate": "y un día ya no caben en el pastel", "look": "none"},
        toma("perfil", 48, .2, x=e(0, -.05), tin={"type": "ig_adelantado", "frames": 14}, post=[{"type": "ig_estrobo", "start": 30, "dur": 18}]),
    ]
    return {"w": W, "h": H, "fps": 24, "finish": {"vignette": .18, "grain": .040, "bloom": .16, "soft": .22, "ca": .0008, "cap": .985, "contrast": 1.08, "pivot": 18}, "shots": shots, "captions": [], "gfx": []}

if __name__ == "__main__":
    fm = sys.argv[sys.argv.index("--formato") + 1] if "--formato" in sys.argv else None
    def escribe(nombre, x):
        json.dump(x, open(os.path.join(HERE, nombre), "w"), ensure_ascii=False, indent=1)
    if fm in (None, "16:9"):
        escribe("edl.json", edl("16:9")); escribe("edl_169.json", edl("16:9")); escribe("edl_catalogo_169.json", catalogo("16:9"))
    if fm in (None, "9:16"):
        escribe("edl_916.json", edl("9:16")); escribe("edl_catalogo_916.json", catalogo("9:16"))
