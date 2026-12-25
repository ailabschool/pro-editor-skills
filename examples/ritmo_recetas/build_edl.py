"""«El mismo susto, dos veces»: la misma escena de miedo montada pareja y, luego, con las recetas de kit/ritmo.py. 24 fps, 20 s.

    python3 build_edl.py [--formato 16:9|9:16]   →  base.json / base_916.json    (los seis planos iguales, sin recetas)
                                                   edl.json / edl_169.json / edl_916.json  (la pieza: pareja → la sala se duerme → con recetas → la sala salta)
    python3 ../../kit/material.py .              →  trae las tomas (no viajan en el paquete)

El número de la esquina son los cuadros que dura cada plano: en la primera mitad no cambia; en la segunda es lo que hay que mirar.
"""
import json, os, sys, copy, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__))
sp = importlib.util.spec_from_file_location("ritmo", os.path.join(HERE, "..", "..", "kit", "ritmo.py"))
ritmo = importlib.util.module_from_spec(sp); sp.loader.exec_module(ritmo)
HUESO = "#fff6e6"
PELI = {"stops": [[0, "#030303"], [0.05, "#121211"], [0.22, "#77746f"], [0.5, "#d8d3ca"], [1, "#fffaf0"]], "mix": 1.0, "gamma": 0.95}      # película vieja: todo a gris cálido y con luz
SALA = {"stops": [[0, "#060509"], [0.3, "#4a4560"], [0.7, "#d2c8d0"], [1, "#ffffff"]], "mix": 0.35, "gamma": 1.0}
IGUAL = 20                                                    # los seis planos de la primera vuelta duran lo mismo

def tomas(v):
    """Las seis tomas de la escena (nombre: segundo de entrada, centro del recorte vertical) y las de la sala."""
    CX = {"habitacion": .47, "perfil": .57, "jardin": .47, "rostro": .68, "mascara": .60, "grito": .48, "dormidos": .53, "susto": .50, "susto_cerca": .68, "aplauso": .40}
    def t(c, dur, ini, s=(1.0, 1.04), y=0.0, dx=0.0, look=None):
        x = max(-1.08, min(1.08, (.5 - CX[c] - dx) * 3.16)) * s[0] if v else -dx
        return {"src": "src/%s.mp4" % c, "in": ini, "dur": dur, "look": look or (SALA if c in ("dormidos", "susto", "susto_cerca", "aplauso") else PELI),
                "cam": {"s": list(s), "x": [x, x], "y": [y, y], "ease": "linear"}}
    return t

def escena(v, d):
    """La misma escena con las duraciones d: habitación, perfil, jardín, rostro, máscara, grito."""
    t = tomas(v)
    return [t("habitacion", d[0], .6), t("perfil", d[1], .3), t("jardin", d[2], .4), t("rostro", d[3], 1.6), t("mascara", d[4], .4), t("grito", d[5], 1.2)]

def envuelve(shots, v, textos=(), cuenta=True):
    W, H = (1080, 1920) if v else (1920, 1080)
    e = lambda h, ver: ver if v else h
    G, f = [], 0
    for ini, dur, tx, *mas in textos:                         # la voz, como subtítulo de película
        G.append(dict({"type": "title", "text": tx, "start": ini, "dur": dur, "x": .5, "y": e(.86, .70), "size": e(.064, .034), "weight": "Inter-SemiBold", "tracking": -0.03, "color": HUESO, "glow": .14, "glow_color": "#0b0a09",
                       "fade_in": 1, "fade_out": 3, "max_w": .9}, **(mas[0] if mas else {})))
    for s in shots:
        if cuenta and s.get("src") != "black" and not s.pop("sin_cuenta", False):
            G.append({"type": "title", "text": "%d cuadros" % s["dur"] if s["dur"] != 1 else "1 cuadro", "start": f, "dur": s["dur"], "anchor": "l", "x": e(.055, .075), "y": e(.115, .15), "size": e(.056, .034),
                      "weight": "Inter-SemiBold", "tracking": -0.02, "color": HUESO, "glow": .14, "glow_color": "#0b0a09"})
        s.pop("sin_cuenta", None)
        f += s["dur"]
    return {"w": W, "h": H, "fps": 24, "finish": {"vignette": 0.16, "grain": 0.05, "bloom": 0.05, "soft": 0, "ca": 0, "cap": 1.0}, "shots": shots, "captions": [], "gfx": G}

def base(formato):
    v = formato != "16:9"
    return envuelve(escena(v, [IGUAL] * 6), v)

def con_recetas(v):
    """La escena otra vez, con las mismas seis tomas."""
    t = tomas(v)
    e = {"fps": 24, "shots": escena(v, [42, 44, 22, 34, 20, 18]), "captions": []}
    # ráfaga: seis detalles de 4 cuadros antes de que el plano se quede quieto
    det = lambda c, ini, s, dx, y: ["src/%s.mp4" % c, ini, {"cam": t(c, 4, ini, s=(s, s * 1.05), dx=dx, y=y)["cam"]}]
    ritmo.rafaga(e, 0, [det("habitacion", 2.4, 2.3, .22, .02), det("perfil", .5, 1.9, .05 if v else -.1, .05), det("jardin", .2, 1.6, .1, .0), det("grito", .1, 1.5, .0, .12), det("rostro", .2, 2.0, .02 if v else -.22, -.25), det("jardin", 2.2, 2.0, .0, .08)], dura=4)
    # contraplano relámpago: lo que ella todavía no ve
    k = next(n for n, s in enumerate(e["shots"]) if s["src"].endswith("perfil.mp4") and s["dur"] == 44)
    ritmo.contraplano(e, k, "src/mascara.mp4", cada=15, dura=3, entrada=.8, cam=t("mascara", 3, .8, s=(1.25, 1.3))["cam"])
    # parpadeo: su cara y la cosa, dos cuadros cada una
    a = next(n for n, s in enumerate(e["shots"]) if s["src"].endswith("rostro.mp4") and s["dur"] == 34)
    ritmo.parpadeo(e, a, a + 1, cuadros=16, paso=2)
    # un silencio de cinco cuadros antes del grito
    k = len(e["shots"]) - 1
    e["shots"].insert(k, {"src": "black", "color": "#030303", "dur": 5})
    # segunda vuelta en eco: la cosa y el grito, ladeados y con un negativo en cada corte
    n = len(e["shots"])
    ritmo.eco(e, n - 1, n - 1, giro=9, negativos=1)
    e["shots"][-1]["dur"] = 9
    return e

def edl(formato="16:9"):
    v = formato != "16:9"
    t = tomas(v)
    P = escena(v, [IGUAL] * 6) + [t("dormidos", 40, .2)]
    corte = sum(s["dur"] for s in P)                          # aquí empieza la segunda vuelta
    e = con_recetas(v)
    e["shots"] += [t("susto", 26, .5, s=(1.10, 1.14)), t("susto_cerca", 22, .15), t("aplauso", 24, .8)]
    ritmo.cierre(e, [0, 1, 2], dura=5, final=14)              # cierre: vuelven los tres primeros golpes y el último plano se alarga
    # «está en el corte»: y ahí mismo se corta, a la cara de ella
    e["shots"].append(t("aplauso", 38, 3.9, s=(1.8, 1.86), y=-.12, dx=.36 if v else .38))
    fin = corte + sum(s["dur"] for s in e["shots"])
    P += e["shots"]
    tx = [(0, 38, "la misma escena, dos veces"), (42, 40, "primero, todo dura lo mismo"), (6 * IGUAL + 4, 34, "y la sala se duerme"),
          (corte + 26, 60, "las mismas tomas, con otro ritmo"),
          (fin - 70, 32, "el miedo no está en la toma"), (fin - 38, 38, "está en el corte", {"weight": "fonts/InstrumentSerif-Italic.ttf", "size": .125 if not v else .072, "fade_out": 0})]
    return envuelve(P, v, tx)

if __name__ == "__main__":
    fm = sys.argv[sys.argv.index("--formato") + 1] if "--formato" in sys.argv else None
    def escribe(nombre, e):
        json.dump(e, open(os.path.join(HERE, nombre), "w"), ensure_ascii=False, indent=1)
        n = sum(s["dur"] for s in e["shots"]); print(nombre, len(e["shots"]), "planos", n, "cuadros", round(n / e["fps"], 1), "s")
    if fm in (None, "16:9"):
        escribe("base.json", base("16:9")); escribe("edl.json", edl("16:9")); escribe("edl_169.json", edl("16:9"))
    if fm in (None, "9:16"):
        escribe("base_916.json", base("9:16")); escribe("edl_916.json", edl("9:16"))
