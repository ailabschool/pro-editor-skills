"""Ejemplo «interfaces y pantallas simuladas»: 11 escenas del plugin is_interfaz, unidas con sus 4 transiciones. 30 fps.

    python3 build_edl.py [--formato 16:9|9:16]   →  edl.json / edl_169.json y edl_916.json
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))

def edl(formato="16:9"):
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

if __name__ == "__main__":
    fm = sys.argv[sys.argv.index("--formato") + 1] if "--formato" in sys.argv else None
    def escribe(nombre, e):
        json.dump(e, open(os.path.join(HERE, nombre), "w"), ensure_ascii=False, indent=1); print(nombre, len(e["shots"]), "planos", sum(s["dur"] for s in e["shots"]), "cuadros")
    if fm in (None, "16:9"):
        escribe("edl.json", edl("16:9")); escribe("edl_169.json", edl("16:9"))
    if fm in (None, "9:16"):
        escribe("edl_916.json", edl("9:16"))
