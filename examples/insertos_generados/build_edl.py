"""Ejemplo «insertos generados»: las 11 escenas, el estrobo y las 4 transiciones del plugin ig_insertos. 30 fps.

    python3 build_edl.py [--formato 16:9|9:16]   →  edl.json / edl_169.json y edl_916.json
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
C = lambda n: "src/%s.mp4" % n

def edl(formato="16:9"):
    W, H = (1920, 1080) if formato == "16:9" else (1080, 1920)
    cam = {"s": [1.0, 1.05], "x": [0, 0], "y": [0, 0], "ease": "linear"}
    v = formato != "16:9"
    shots = [
        {"scene": "ig_simbolico", "dur": 50, "modo": "trazos", "color": "#ff6a35", "sub": "algo empezó a crecer"},
        {"scene": "ig_simbolico", "dur": 44, "modo": "ojos", "color": "#ffc93d", "sub": "y todos voltearon"},
        {"scene": "ig_simbolico", "dur": 56, "modo": "dibujo", "figura": "casa", "color": "#ff7a3d", "sub": "primero fue una casa"},
        {"scene": "ig_pelicula", "dur": 33, "sub": "pasaron los años", "tin": {"type": "ig_motas", "frames": 9}},
        {"scene": "ig_rostro", "dur": 56, "src": C("joven"), "in": 1.0, "sub": "y él seguía ahí"},
        {"scene": "ig_materia", "dur": 36, "sub": "hasta que todo cambió de color"},
        {"scene": "ig_grano", "dur": 50, "texto": "RESPIRA", "tin": {"type": "ig_astillas", "frames": 9}},
        {"scene": "ig_doble", "dur": 60, "src": C("banquero"), "in": 1.0, "fondo": C("nubes_atardecer"), "relleno": C("rio_rapido_pinos"), "sub": "llevaba el río por dentro"},
        {"scene": "ig_aro", "dur": 50, "srcs": [C("canon_aereo_desert_view"), C("risco_redwall_cielo"), C("nubes_atardecer"), C("rio_rapido_pinos")], "cada": 10, "sub": "siempre la misma luz"},
        {"scene": "ig_metamorfosis", "dur": 54, "cada": 9, "sub": "que fue tomando forma", "tin": {"type": "ig_remolino", "frames": 12}},
        {"scene": "ig_pintura", "dur": 72, "src": C("canon_aereo_desert_view"), "in": 1.0, "forma": "estrella"},
        {"scene": "ig_fichas", "dur": 93, "cada": 18, "cada_mult": 13, "fichas": [
            {"a": "REVISAR", "icono": "bandeja", "b": "MENSAJES"}, {"a": "MANDAR", "icono": "avion", "b": "PROPUESTAS"}, {"a": "ARMAR", "icono": "caja", "b": "PEDIDOS"}],
         "remate": "DEMASIADO PARA UNA SOLA PERSONA"},
        {"scene": "ig_punta", "dur": 78, "texto": "así pesa menos"},
        {"src": C("banquero"), "dur": 54, "in": 4.0, "look": "none", "cam": cam, "tin": {"type": "ig_adelantado", "frames": 12},
         "post": [{"type": "ig_estrobo", "start": 34, "dur": 20}]},
    ]
    for s in shots:
        s["clean"] = True
    return {"w": W, "h": H, "fps": 30, "finish": {"vignette": 0, "grain": 0, "bloom": 0, "soft": 0, "ca": 0, "cap": 1.0}, "shots": shots, "captions": [], "gfx": []}

if __name__ == "__main__":
    fm = sys.argv[sys.argv.index("--formato") + 1] if "--formato" in sys.argv else None
    def escribe(nombre, e):
        json.dump(e, open(os.path.join(HERE, nombre), "w"), ensure_ascii=False, indent=1)
    if fm in (None, "16:9"):
        escribe("edl.json", edl("16:9")); escribe("edl_169.json", edl("16:9"))
    if fm in (None, "9:16"):
        escribe("edl_916.json", edl("9:16"))
