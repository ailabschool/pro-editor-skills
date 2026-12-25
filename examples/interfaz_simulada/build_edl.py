"""Ejemplo «interfaces y pantallas simuladas». 30 fps, dos piezas:

  · «Ronda»: una historia de 22 s con un solo producto inventado, cinco escenas de is_interfaz y tomas filmadas de una cafetería.
  · Catálogo: las 11 escenas del plugin, una tras otra, para copiar la que necesites.

    python3 build_edl.py [--formato 16:9|9:16]   →  edl.json / edl_169.json / edl_916.json  y  edl_catalogo_169.json / edl_catalogo_916.json

Los clips de la cafetería los baja `python3 kit/material.py examples/interfaz_simulada` (su licencia no permite repartirlos).
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))

def catalogo(formato="16:9"):
    W, H = (1920, 1080) if formato == "16:9" else (1080, 1920)
    S = ["src/sitios/%02d.jpg" % n for n in (0, 2, 4, 6, 9)]
    RIO, CANON, NUBES, PARED = ["src/%s.mp4" % n for n in ("rio_rapido_pinos", "canon_aereo_desert_view", "nubes_atardecer", "acantilado_excursionistas")]
    shots = [
        {"scene": "is_recorrido", "dur": 174, "titulo": "Estudio de anuncios", "encabezado": "Nuevo anuncio", "archivo": "cabaña_río.jpg", "imagen": RIO,
         "campo": "un anuncio para mi cabaña junto al río, con reserva por mensaje", "resultado": "Listo: 3 versiones para elegir",
         "versiones": ["Duerme junto al río", "Quedan 2 fines de semana", "Aquí no hay señal"]},
        {"scene": "is_control", "dur": 108, "src": CANON, "in": .4, "tin": {"type": "is_scroll", "frames": 9}},
        {"scene": "is_editor", "dur": 144, "src": RIO, "textos": ["AGUA", "FRÍA", "TODO", "EL", "AÑO"], "tin": {"type": "is_latigo", "frames": 9},
         "pasos": [{"pista": "Video", "aviso": "Pon tu clip"}, {"pista": "Voz", "aviso": "Graba la voz"},
                   {"pista": "Texto", "aviso": "Una palabra por golpe"}, {"pista": "Música", "aviso": "Baja la música"}]},
        {"scene": "is_curva", "dur": 84, "src": PARED, "tin": {"type": "is_zoom", "frames": 9}},
        {"scene": "is_mascara", "dur": 96, "src": NUBES, "in": 1.6},
        {"scene": "is_ventanas", "dur": 90, "clic": 12, "tin": {"type": "is_clic", "frames": 7}},
        {"scene": "is_diagrama", "dur": 96, "titulo": "cómo responde", "cajas": ["Pregunta", "Busca", "Compara", "Responde"]},
        {"scene": "is_trama", "dur": 75, "capturas": S, "cada": 15, "palabras": ["MIRA", "ESTO", "SE", "HIZO", "SOLO"]},
        {"scene": "is_entrar", "dur": 72, "src": CANON, "in": 1.0},
        {"scene": "is_tutorial", "dur": 144, "src": NUBES, "proceso": RIO, "pregunta": "¿Cómo se graba esto?",
         "pregunta_cuadros": 48, "pasos": ["Cámara fija", "Hora dorada", "Una sola toma"]},
        {"scene": "is_led", "dur": 66, "palabras": ["ESTO", "ES", "TODO"], "cada": 18},
    ]
    for s in shots:
        s["clean"] = True
    return {"w": W, "h": H, "fps": 30, "finish": {"vignette": 0, "grain": 0, "bloom": 0, "soft": 0, "ca": 0, "cap": 1.0}, "shots": shots, "captions": [], "gfx": []}

# ---------------------------------------------------------------- «Ronda»: el anuncio de hoy, antes del primer cliente
CREMA, COBRE = "#f3ece1", "#c8743c"
CLARO = {"tema": "claro", "fondo": "#d9d1c5", "panel": "#faf7f1", "borde": "#ddd4c7", "tinta": "#241a14", "tenue": "#7f7267", "acento": COBRE}
OSCURO = {"tema": "oscuro", "fondo": "#120e0c", "panel": "#1f1916", "borde": "#382e28", "tinta": CREMA, "tenue": "#9c8d80", "acento": COBRE}
NOCHE = {"stops": [[0, "#080605"], [0.45, "#4a3a2f"], [1, "#f0e2cf"]], "mix": 0.38}      # un solo color para clips de rodajes distintos


def edl(formato="16:9"):
    v = formato == "9:16"
    W, H = (1080, 1920) if v else (1920, 1080)
    c = lambda n: "src/cafe_%s.mp4" % n
    toma = lambda n, dur, t, s0, s1, foco=0.0, **k: dict({"src": c(n), "in": t, "dur": dur, "look": NOCHE, "cam": {"s": [s0, s1], "x": [foco, foco], "ease": "linear"}}, **k)
    ui = lambda sc, dur, tema, **k: dict({"scene": sc, "dur": dur, "clean": True}, **tema, **k)
    shots = [
        toma("abre", 60, 1.0, 1.02, 1.07, .10 if v else 0),
        ui("is_entrar", 72, {}, src=c("filtro"), **{"in": .4}, dispositivo="laptop", ancho=.74 if v else .5, enciende=20, fondo="#17110e", metal="#7d7168"),
        ui("is_recorrido", 144, CLARO, titulo="Ronda", encabezado="Anuncio de hoy", menu=["Inicio", "Anuncios", "Fotos", "Horario"], archivo="barra_640am.mp4", imagen=c("latte"), **{"in": 4.2},
           campo="el primer café del día, sin prisa", pista_campo="¿Qué quieres contar hoy?", boton="Hacer anuncio", resultado="Listo. Elige uno.", accion="Usar este",
           versiones=["Hoy, sin prisa", "Ya huele a café", "Abrimos a las 7"], tin={"type": "is_zoom", "frames": 9}),
        toma("maquina", 36, 3.0, 1.03, 1.08, .02 if v else 0),
        ui("is_control", 84, OSCURO, src=c("latte"), **{"in": 1.0}, titulo="Luz",
           controles=[{"nombre": "Calidez", "clave": "calidez", "de": 0, "a": .30}, {"nombre": "Contraste", "clave": "contraste", "de": 1, "a": 1.16}, {"nombre": "Color", "clave": "sat", "de": 1, "a": .86}],
           tin={"type": "is_scroll", "frames": 9}),
        ui("is_editor", 87, OSCURO, mano=False, colores_pistas={"texto": "#e3c59a", "voz": "#8f9c87"}, src=c("taza"), **{"in": .5}, textos=["Hoy", "sin", "prisa"],
           pasos=[{"pista": "Video", "aviso": "La toma"}, {"pista": "Texto", "aviso": "Tres palabras"}, {"pista": "Voz", "aviso": "Tu voz"}], tin={"type": "is_latigo", "frames": 8}),
        ui("is_entrar", 60, {}, src=c("taza"), **{"in": 1.2}, dispositivo="celular", enciende=12, fondo="#17110e", metal="#6f655d"),
        {"src": c("taza"), "in": 3.4, "dur": 48, "look": NOCHE, "cam": {"s": [1.0, 1.05], "ease": "linear"}},
        toma("chorro_v" if v else "abre", 72, 1.4 if v else 3.0, 1.0 if v else 1.12, 1.04 if v else 1.16),
    ]
    ini, t = [], 0
    for s in shots:
        ini.append(t); t += s["dur"]
    cap = []

    def frase(plano, desde, hasta, *tandas, y=None):
        """Cada tanda es un renglón; las palabras llegan cada 5 cuadros."""
        f = ini[plano] + desde
        for ta in tandas:
            for q, w in enumerate(ta.split()):
                cap.append(dict({"f": f, "w": w, "new": q == 0}, **({"y": y} if y and q == 0 else {}))); f += 5
            f += 9
        cap.append({"f": ini[plano] + hasta, "clear": True})
    frase(0, 6, 58, "Faltan veinte minutos", "para abrir.", y=None if v else .66)
    frase(1, 6, 70, "Y el anuncio de hoy", "no existe.")
    frase(3, 2, 35, "Mientras calienta", "la máquina…")
    serif = {"type": "title", "weight": "fonts/InstrumentSerif-Regular.ttf", "shadow": 0, "fade_in": 10, "scale": [1.0, 1.02], "start": 4, "color": CREMA, "tracking": -.01}
    shots[7]["gfx"] = [dict(serif, dur=44, text="Hoy, sin prisa.", size=.062 if v else .125, y=.68 if v else .79, x=.5)]
    shots[8]["gfx"] = [dict(serif, dur=68, text="Ronda", size=.058 if v else .13, y=.42 if v else .45, x=.5)]
    frase(8, 12, 71, "El anuncio sale antes", "que el primer café.", y=None if v else .66)
    return {"w": W, "h": H, "fps": 30, "finish": {"vignette": .30, "grain": .03, "bloom": .10, "soft": .15, "ca": 0, "cap": 1.0},
            "caption_style": {"size": .030 if v else .050, "weight": "Inter-Medium", "color": CREMA, "tracking": -.025, "shadow": 0, "x": .5, "y": .70 if v else .84, "max_w": .84 if v else .8},
            "shots": shots, "captions": cap, "gfx": []}

if __name__ == "__main__":
    fm = sys.argv[sys.argv.index("--formato") + 1] if "--formato" in sys.argv else None
    def escribe(nombre, e):
        json.dump(e, open(os.path.join(HERE, nombre), "w"), ensure_ascii=False, indent=1); print(nombre, len(e["shots"]), "planos", sum(s["dur"] for s in e["shots"]), "cuadros")
    if fm in (None, "16:9"):
        escribe("edl.json", edl("16:9")); escribe("edl_169.json", edl("16:9")); escribe("edl_catalogo_169.json", catalogo("16:9"))
    if fm in (None, "9:16"):
        escribe("edl_916.json", edl("9:16")); escribe("edl_catalogo_916.json", catalogo("9:16"))
