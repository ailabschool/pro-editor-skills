"""«Un rollo trae doce fotos»: 19 s donde cada transición es un accidente del rollo y la frase dice cuál. 24 fps.

    python3 build_edl.py [--formato 16:9|9:16]   →  edl.json / edl_169.json y edl_916.json (la pieza)
                                                   y edl_catalogo_169.json / edl_catalogo_916.json (las diez, una tras otra)
    python3 ../../kit/material.py .              →  trae las tomas (no viajan en el paquete)
    python3 ../../kit/proedit.py edl.json salida.mp4

Para usar una transición en tu video copia el «tin» al plano que LLEGA.
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
HUESO, AMBAR = "#fff6e6", "#e6a344"
# las tomas de casa vienen planas y verdosas: contraste de película y blancos cremosos. La cámara solo lleva un poco.
CASA = {"stops": [[0, "#060505"], [0.10, "#15110e"], [0.34, "#73675a"], [0.62, "#dccdb4"], [1, "#fffaf0"]], "mix": 0.62, "gamma": 0.94}
BUENA = {"stops": [[0, "#070504"], [0.08, "#1a130e"], [0.28, "#7d6a57"], [0.52, "#e2cfb2"], [1, "#fffaf0"]], "mix": 0.5, "gamma": 0.86}      # la única que salió bien también es la única con luz
CAMARA = {"stops": [[0, "#050505"], [0.5, "#7d776d"], [1, "#fff8ec"]], "mix": 0.35, "gamma": 1.0}

ORILLA = {"glow": .14, "glow_color": "#14100c"}               # halo oscuro y corto: el texto se lee igual sobre la ventana quemada que sobre el negro

def edl(formato="16:9"):
    v = formato != "16:9"
    W, H = (1080, 1920) if v else (1920, 1080)
    e = lambda h, ver: ver if v else h
    P, G = [], []
    def en(): return sum(p["dur"] for p in P)
    pega = lambda t: (int(.14 * int(t * H) * 3) + 4) / float(W)      # el motor deja aire para el halo: se descuenta para que número y frase queden a plomo
    # encuadre vertical de cada toma: dónde queda el centro del recorte, en fracción del ancho de la toma
    CX = {"cam_capucha": .47, "cam_perilla": .47, "cam_dedo": .52, "saluda": .60, "ventana": .66, "balcon": .47, "dibuja": .56, "perfil": .58, "pinta": .42,
          "cocina": .36, "reflejo": .54, "cafe": .48, "piensa": .66, "cara": .54}
    def toma(c, dur, ini=0.0, s=(1.0, 1.04), x=0.0, y=0.0, tin=None, **k):
        if v:                                                 # la toma 16:9 mide 3.16 anchos de cuadro: se corre hasta su centro
            x = max(-1.08, min(1.08, (.5 - CX[c]) * 3.16)) + x
        d = {"src": "src/%s.mp4" % c, "in": ini, "dur": dur, "look": CAMARA if c.startswith("cam") else CASA, "cam": {"s": list(s), "x": [x, x], "y": [y, y], "ease": "linear"}}
        if tin:
            d["tin"] = tin
        d.update(k)
        P.append(d)
    def dice(t, ini, dur, sale=4, entra=3, y=None):                            # la frase, chica, abajo a la izquierda: no compite con la transición
        G.append({"type": "title", "text": t, "start": ini, "dur": dur, "anchor": "l", "x": e(.055, .075) - pega(e(.066, .032)), "y": y or e(.86, .715), "size": e(.066, .032), "weight": "Inter-SemiBold", "tracking": -0.03,
                  "color": HUESO, **ORILLA, "fade_in": entra, "fade_out": sale, "max_w": .86})
    def foto(n, ini, dur, y=None):                                    # número de cuadro, como el que trae impreso el rollo en la orilla
        G.append({"type": "title", "text": str(n), "start": ini, "dur": dur, "anchor": "l", "x": e(.055, .075) - pega(e(.050, .027)), "y": y or e(.785, .680), "size": e(.050, .027), "weight": "Inter-SemiBold", "tracking": 0,
                  "color": AMBAR, **ORILLA, "fade_in": 1, "fade_out": 1})

    # 0 · la cámara
    dice("un rollo trae doce fotos", 0, 40, entra=1)
    toma("cam_capucha", 42, 0.2)
    dice("las doce eran para mi abuelo", 42, 40)
    toma("cam_perilla", 42, 0.6)
    # 1 · movida: el temblor es la foto
    a = en(); foto(1, a, 44); dice("salió movida", a + 6, 36)
    toma("saluda", 44, 0.5, tin={"type": "tg_temblor", "frames": 22, "escala": .30, "giro": 4.0, "espejo": 0})
    # 2 · le entró luz: la fuga va dentro de la misma toma, entre dos momentos suyos
    toma("cam_dedo", 10, 0.6)
    a = en(); foto(2, a, 44); dice("le entró luz", a + 4, 38)
    toma("ventana", 18, 0.2)
    toma("ventana", 26, 2.0, s=(1.06, 1.10), tin={"type": "tg_fuga", "frames": 12, "color": "#ff7a3c", "color2": "#ffd9a0"})
    # 3 · se quemó: revienta la ventana y se lleva la foto
    a = en(); foto(3, a, 30); dice("se quemó", a + 6, 24)
    toma("balcon", 30, 0.5, s=(1.10, 1.16), y=e(.03, 0))
    toma("cam_dedo", 14, 1.4, tin={"type": "tg_quemado", "frames": 8, "negativo": 2})
    # 4 · la tapa: vuela, tapa, y la foto es negra
    a = en(); foto(4, a, 62); dice("se me olvidó quitarle la tapa", a + 16, 46)
    toma("dibuja", 26, 0.4)
    P.append({"src": "black", "color": "#050505", "dur": 36, "tin": {"type": "tg_tapa", "frames": 16, "cubre": .72}})
    # 5 · ésta la rompió él
    a = en(); foto(5, a, 34); dice("ésta la rompió él", a + 2, 34)
    toma("perfil", 30, 0.6)
    # 6–11 · otras seis: tachadas con lápiz graso y cada vez más rápido
    toma("pinta", 30, 0.3, tin={"type": "tg_rasgado", "frames": 20, "semilla": 3})
    foto(6, a + 44, 16); dice("otras seis, y nada", a + 46, 50)
    toma("cocina", 13, 0.4, tin={"type": "tg_garabatos", "frames": 8}); foto(7, en() - 13, 13)
    toma("reflejo", 13, 0.5, tin={"type": "tg_garabatos", "frames": 8}); foto(8, en() - 13, 13)
    for n, c, i in ((9, "cafe", .4), (10, "piensa", .4), (11, "saluda", 2.6)):
        toma(c, 8, i); foto(n, en() - 8, 8)
    # 12 · la que sirvió: el iris es el diafragma que abre
    a = en(); foto(12, a + 6, 80, e(None, .712)); dice("me quedé con una", a + 8, 36, y=e(None, .747)); dice("y con esa basta", a + 46, 42, 8, y=e(None, .747))
    abre = {"type": "tg_iris", "frames": 9, "color": "#0b0a09", "abre": .10, "centro": e([.60, .46], [.5, .41])}
    if not v:
        toma("cara", 88, 1.6, s=(1.0, 1.05), look=BUENA, tin=abre)
    else:                                                     # en vertical la cara no cabe a cuadro lleno: queda como la copia cuadrada, con su negro alrededor
        P.append({"src": "src/cara.mp4", "in": 1.6, "dur": 88, "look": BUENA, "cam": {"s": [.55, .56], "x": [-.21, -.21], "y": [-.085, -.085], "ease": "linear"}, "tin": abre})
    return {"w": W, "h": H, "fps": 24, "finish": {"vignette": 0.14, "grain": 0.045, "bloom": 0.04, "soft": 0, "ca": 0, "cap": 1.0}, "shots": P, "captions": [], "gfx": G}

def catalogo(formato="16:9"):
    """Las diez, una tras otra y con el mismo rodaje; el nombre va abajo para encontrarla rápido."""
    e = edl(formato)
    v = formato != "16:9"
    tomas = {}
    for p in e["shots"]:
        tomas.setdefault(p["src"].split("/")[-1][:-4], p)
    FILA = [("cam_capucha", .2, None, ""), ("cara", 2.0, dict(type="tg_iris", frames=9, color="#0b0a09", abre=.10, centro=[.5, .46] if v else [.60, .46]), "iris"),
            ("ventana", .4, dict(type="tg_fuga", frames=12, color="#ff7a3c", color2="#ffd9a0"), "fuga de luz"), ("cam_perilla", .5, dict(type="tg_quemado", frames=8, negativo=2), "quemado y negativo"),
            ("perfil", .8, dict(type="tg_mancha", frames=22, espuma=False, color="#efe2cc", desde="izq"), "revelador"), ("dibuja", .6, dict(type="tg_rasgado", frames=20, semilla=3), "papel rasgado"),
            ("cocina", .4, dict(type="tg_garabatos", frames=8), "lápiz graso"), ("balcon", .4, dict(type="tg_persiana", frames=10), "persiana"),
            ("saluda", .6, dict(type="tg_radial", frames=9, centro=[.5, .4]), "golpe de flash"), ("pinta", .4, dict(type="tg_temblor", frames=20, escala=.30, giro=4.0, espejo=0), "temblor"),
            ("cam_dedo", .4, dict(type="tg_tapa", frames=16, cubre=.72), "tapa de lente")]
    P, G, f = [], [], 0
    for n, (c, ini, tin, nombre) in enumerate(FILA):
        p = json.loads(json.dumps(tomas[c]))
        p.pop("tin", None)
        p.update({"in": ini, "dur": 26 if not n else 38})
        if tin:
            p["tin"] = tin
            G.append({"type": "title", "text": nombre, "start": f, "dur": 38, "anchor": "l", "x": .075 if v else .055, "y": .715 if v else .86, "size": .034 if v else .056, "weight": "Inter-SemiBold", "tracking": -0.03,
                      "color": HUESO, **ORILLA, "fade_in": 3, "fade_out": 3, "max_w": .86})
        P.append(p); f += p["dur"]
    return dict(e, shots=P, gfx=G)

if __name__ == "__main__":
    fm = sys.argv[sys.argv.index("--formato") + 1] if "--formato" in sys.argv else None
    def escribe(nombre, e):
        json.dump(e, open(os.path.join(HERE, nombre), "w"), ensure_ascii=False, indent=1); print(nombre, len(e["shots"]), "planos", round(sum(s["dur"] for s in e["shots"]) / e["fps"], 1), "s")
    if fm in (None, "16:9"):
        escribe("edl.json", edl("16:9")); escribe("edl_169.json", edl("16:9")); escribe("edl_catalogo_169.json", catalogo("16:9"))
    if fm in (None, "9:16"):
        escribe("edl_916.json", edl("9:16")); escribe("edl_catalogo_916.json", catalogo("9:16"))
