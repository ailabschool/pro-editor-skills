#!/usr/bin/env python3
"""«Recomendación del día N» — reconstrucción de 23.4 s (561 cuadros a 24 fps) con todas las piezas del reel DPr3iaLjNdA.
Genera edl.json (estilo del original) y edl_ailab.json (versión AI Lab School).
    python3 hacer_cartel.py && python3 build_edl.py
    python3 build_edl.py --formato 16:9    →  edl_169.json y edl_ailab_169.json (1920×1080)
    python3 ../../kit/proedit.py edl.json salida.mp4
Material: «A Is for Atom» (1953), dominio público (ver CREDITS.md). Todos los tiempos en cuadros."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))

H169 = "--formato" in sys.argv and sys.argv[sys.argv.index("--formato") + 1] == "16:9"
ACABADO = {"vignette": 0, "grain": 0.012, "bloom": 0, "soft": 0, "ca": 0, "cap": 1.0, "contrast": 1.0, "saturation": 1.0}

def plano(src, dur, x=0.0, zoom=None, ini=0.0, y=0.0):
    """Plano de película: recorte 9:16 del material apaisado. x = desplazamiento del reencuadre (fracción del ancho;
    con material 3:4 el rango útil es ±0.16, con 16:9 ±1.08). zoom = [1, 1.045] para el empuje lento (solo 1 de cada 4 planos)."""
    return {"src": "src/%s.mp4" % src, "in": ini, "dur": dur, "look": "none",
            "cam": {"s": zoom or [1.0, 1.0], "x": [x, x], "y": [y, y], "ease": "linear"}}

def construir(ailab=False):
    shots = []
    # 1) GANCHO: 25 planos de 3 cuadros (un clip distinto cada 0.125 s) con el título que se arma palabra por corte
    for n in range(25):
        shots.append({"src": "src/rafaga.mp4", "in": n * 3 / 24, "dur": 3, "look": "none", "cam": {"s": [1.0, 1.0]}})
    # 2) segunda frase: un plano de 23 y otro de 41 cuadros
    shots.append(plano("fision", 23))
    shots.append(plano("avion", 41, x=0.05))
    # 3) tarjeta «DÍA N»
    t_dia = {"scene": "rd_tarjeta_dia", "dur": 42, "look": "none", "texto": "DÍA 3", "etiqueta": "CLASES ANIMADAS", "fuente_etiqueta": "serif", "linea": "#363535"}
    # 4) planos con subtítulo (duraciones del original: 23 25 28 38 26 24)
    cuerpo1 = [plano("atomo_rojo", 23), plano("profesor", 25, x=-0.04), plano("alfiletero", 28, zoom=[1.0, 1.03]),
               plano("sistema", 38, zoom=[1.0, 1.045]), plano("atomo_azul", 26), plano("estadio", 24)]
    # 5) tarjeta con el cartel (108 cuadros)
    t_cartel = {"scene": "rd_tarjeta_cartel", "dur": 108, "look": "none", "src": "src/cartel.png", "linea": "#363535"}
    if not H169:      # en vertical el cartel sube y crece menos: su orilla de abajo llega a y 0.71 y el subtítulo (0.74) cae sobre la retícula
        t_cartel.update({"ancho": [0.565, 0.64], "y": 0.44})
    # 6) más planos (37 32 39)
    cuerpo2 = [plano("mapa", 37, zoom=[1.0, 1.045]), plano("cubo", 32), plano("ciudad", 39)]
    titulo1 = {"type": "rd_titulo", "start": 0, "dur": 75, "y": 0.505, "over_finish": True, "lineas": [
        {"estilo": "serif", "palabras": [["esta", 3], ["es", 6], ["una", 9], ["de las", 12], ["clases", 15], ["más", 15], ["bonitas", 21, True]]},
        {"estilo": "serif2", "palabras": [["en", 39], ["animación", 48, True]]},
        {"estilo": "chica", "palabras": [["que", 63], ["he visto", 66]]}]}
    titulo2 = {"type": "rd_titulo", "start": 75, "dur": 64, "y": 0.495, "over_finish": True, "lineas": [
        {"estilo": "serif2", "palabras": [["pero", 6], ["casi", 9], ["nadie", 12], ["la", 15], ["conoce", 23, True]]},
        {"estilo": "serif2", "palabras": [["aunque", 37, True], ["es", 43], ["gratis", 47]]}]}
    bloques = [
        {"f": 0, "t": "Este es el día 3"}, {"f": 24, "t": "de compartir clases animadas"},
        {"f": 51, "t": "que vale la pena volver a ver."}, {"f": 83, "t": "Y la de hoy"},
        {"f": 105, "t": "no viene de una universidad"}, {"f": 132, "t": "ni de una plataforma de cursos."},
        {"f": 160, "t": "Viene de 1953"}, {"f": 182, "t": "y explica el átomo."},
        {"f": 206, "t": "Se llama"}, {"f": 223, "t": "«A de Átomo»"},
        {"f": 262, "t": "y dura apenas quince minutos."}, {"f": 292, "t": "Sin fórmulas,"},
        {"f": 314, "t": "sin tecnicismos:"}, {"f": 336, "t": "solo dibujos y metáforas"},
        {"f": 366, "t": "que cualquiera entiende."}, {"f": 391, "t": "Así se debería explicar la IA."}]
    subs = {"type": "rd_subtitulos", "start": 139, "dur": 422, "over_finish": True, "bloques": bloques, "sombra": 0.30, "sombra_a": 0.95, "sombra_color": "#0d0700"}
    edl = {"w": 1080, "h": 1920, "fps": 24, "finish": ACABADO}
    if ailab:
        # AI Lab School: Montserrat, naranja #ff7a1a / negro / blanco, título solo en el gancho, sin empujes repetidos, CTA al final
        for s in cuerpo1 + cuerpo2:
            s["cam"]["s"] = [1.0, 1.0]
        cuerpo1[3]["cam"]["s"] = [1.0, 1.045]          # un solo empuje en toda la pieza
        t_dia.update({"fuente_etiqueta": "etiqueta", "color": "#ff7a1a", "fondo": "#0b0b0b", "linea": "#262626", "fuente": "m-black", "tracking": -0.06, "estira": 1.0,
                      "etiqueta": "HERRAMIENTAS DE IA", "glow_etiqueta": "#ffffff", "ancho": [0.52, 0.80], "ancho_etiqueta": 0.62})
        t_cartel.update({"src": "src/cartel_ailab.png", "fondo": "#0b0b0b", "linea": "#262626", "borde": 3, "borde_color": "#ff7a1a"})
        est = {"serif": {"fuente": "m-semibold", "tam": 0.027, "color": "#ffffff", "tracking": -0.02},
               "serif2": {"fuente": "m-semibold", "tam": 0.037, "color": "#ffffff", "tracking": -0.02},
               "grande": {"fuente": "m-black", "tam": 0.0625, "color": "#ff7a1a", "tracking": -0.06},
               "chica": {"fuente": "m-medium", "tam": 0.024, "color": "#ffffff", "tracking": 0.0}}
        for t in (titulo1, titulo2):
            t.update({"estilos": est, "fuente_enfasis": "m-bolditalic", "escala_enfasis": 1.0, "glow_color": "#000000", "glow": 0.22, "glow_a": 0.65})
            for l in t["lineas"]:
                if l["estilo"] != "grande":
                    for p in l["palabras"]:
                        pass
        titulo1["lineas"][0]["palabras"] = [["esta", 3], ["es", 6], ["quizá", 9], ["la", 12], ["clase", 15], ["más", 15], ["clara", 21, True]]
        titulo1["lineas"][1]["estilo"] = "grande"
        titulo1["lineas"][1]["palabras"] = [["PARA", 39], ["EXPLICAR", 48]]
        titulo1["lineas"][2]["palabras"] = [["cualquier", 63], ["tema", 66]]
        subs.update({"fuente": "m-semibold", "tam": 0.021, "color": "#ffffff", "tracking": -0.01, "sombra_color": "#000000", "sombra_a": 0.9})
        bloques[1]["t"] = "de 30 ideas para explicar IA"
        bloques[2]["t"] = "sin aburrir a nadie."
        bloques[-1] = {"f": 391, "t": "Comenta CLASE y síguenos"}
        cta = {"type": "rd_titulo", "start": 139 + 391, "dur": 31, "y": 0.40, "over_finish": True, "estilos": est, "glow_color": "#000000",
               "glow": 0.22, "glow_a": 0.7, "lineas": [{"estilo": "grande", "palabras": [["AI", 0], ["LAB", 0], ["SCHOOL", 0]]}]}
    edl["shots"] = shots + [t_dia] + cuerpo1 + [t_cartel] + cuerpo2
    edl["gfx"] = [titulo1, titulo2, subs] + ([cta] if ailab else [])
    return edl

def a_169(e):
    """16:9 (1920×1080): el material ya es apaisado, así que los planos van a cuadro completo sin reencuadre lateral.
    El plugin mide título y subtítulo con el lado corto (mismos «tam»), baja el subtítulo a y 0.84 y ajusta las
    tarjetas al alto (DÍA N: ancho × lado corto, centro y 0.45; cartel: 70 % del alto, centro y 0.41)."""
    e["w"], e["h"] = 1920, 1080
    for s in e["shots"]:
        if "cam" in s and "x" in s["cam"]:
            s["cam"]["x"] = [0.0, 0.0]
    for g in e["gfx"]:
        if g["type"] == "rd_titulo":
            g["y"] = 0.46 if g["y"] > 0.45 else 0.36       # título un poco arriba del centro; CTA en el tercio alto
    return e

for nombre, flag in (("edl.json", False), ("edl_ailab.json", True)):
    e = construir(flag)
    if H169:
        e, nombre = a_169(e), nombre.replace(".json", "_169.json")
    json.dump(e, open(os.path.join(HERE, nombre), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(nombre, sum(s["dur"] for s in e["shots"]), "cuadros,", len(e["shots"]), "planos")
