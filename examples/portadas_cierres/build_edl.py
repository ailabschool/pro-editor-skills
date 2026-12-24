"""Ejemplo «portadas, carteles y cierres»: las 14 escenas del plugin pc_portadas_cierres, una tras otra. 30 fps.

    python3 build_edl.py [--formato 16:9|9:16]   →  edl.json / edl_169.json y edl_916.json
Marcas, títulos y textos son inventados; las imágenes son paisajes de dominio público (CREDITS.md).
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
C = lambda n: "src/%s.mp4" % n
TODOS = [C(n) for n in ("nubes_atardecer", "canon_aereo_desert_view", "rio_rapido_pinos", "risco_redwall_cielo", "canon_cielo_bruma",
                        "acantilado_excursionistas", "rio_vuelo_canon", "risco_redwall_sol", "rio_rapido_detalle")]

def edl(formato="16:9"):
    W, H = (1920, 1080) if formato == "16:9" else (1080, 1920)
    shots = [
        {"scene": "pc_apertura", "dur": 57, "lineas": ["TODO", "EMPIEZA", "AQUÍ"], "emblema": "estrella", "fondo": "#d8412a", "acento": "#ffd98a", "color": "#fff6e6"},
        {"scene": "pc_objeto3d", "dur": 75, "etiqueta": "EPISODIO 04", "sub": "bajar es opcional", "serie": "CUADERNO DE RUTA", "titulo": "El cañón de noche"},
        {"scene": "pc_cartel", "dur": 84, "marca": "CASA NORTE", "titulo": "rutas de invierno", "pie": "solo este mes", "imagenes": TODOS[1:5]},
        {"scene": "pc_diagonal", "dur": 81, "cada": 27, "variantes": [
            {"src": TODOS[2], "color": "#2f7d5b", "nombre": "RÍO", "lineas": ["Río", "agua fría, paso lento"]},
            {"src": TODOS[1], "color": "#c8642b", "nombre": "CAÑÓN", "lineas": ["Cañón", "todo el día de subida"]},
            {"src": TODOS[0], "color": "#33477f", "nombre": "CIELO", "lineas": ["Cielo", "la mejor hora: las seis"]}]},
        {"scene": "pc_tarjeta", "dur": 64, "linea": "lo único que te llevas", "palabras": ["TIEMPO", "CALMA", "VISTA", "GANAS"], "cada": 16, "pie": "CUADERNO DE RUTA"},
        {"scene": "pc_zigzag", "dur": 96, "items": [
            {"src": TODOS[2], "titulo": "1. El río", "texto": "empieza fácil y engaña"},
            {"src": TODOS[5], "titulo": "2. La pared", "texto": "aquí se queda la mitad"},
            {"src": TODOS[0], "titulo": "3. La cima", "texto": "llega antes de las seis"}]},
        {"scene": "pc_partida", "dur": 66, "srcs": [TODOS[q] for q in (3, 2, 1, 6, 4)], "palabras": ["NO", "ESTÁ", "LEJOS,", "ESTÁ", "ARRIBA"], "cada": 9},
        {"scene": "pc_revelado", "dur": 78, "titulo": "GUÍA", "sub": "volumen uno", "palabras": ["mapas", "rutas", "horarios", "consejos"]},
        {"scene": "pc_emblemas", "dur": 99, "formas": ["hexagono", "rayo", "estrella"], "rotulos": ["PLANEA", "SUBE", "LLEGA"], "cada": 33, "colores": ["#ff6a3d", "#ffc24a", "#ff4d6d"]},
        {"scene": "pc_muro", "dur": 72, "srcs": TODOS, "palabra": "RUTAS"},
        {"scene": "pc_triptico", "dur": 63, "src": TODOS[1], "lados": [TODOS[2], TODOS[0]], "rotulos": ["RÍO", "CAÑÓN", "CIELO"]},
        {"scene": "pc_hoja", "dur": 90, "src": TODOS[5], "src2": TODOS[2], "cabecera": "EL INFORME", "titulo": "Lo que nadie vio venir"},
        {"scene": "pc_matchcut", "dur": 66, "src": TODOS[6], "src2": TODOS[2], "rotulo": "el río de lejos", "rotulo2": "el río de cerca"},
        {"scene": "pc_cierre", "dur": 105, "marca": "CUADERNO DE RUTA", "lema": "nuevas rutas cada semana", "aliado": "CASA NORTE"},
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
