"""Ejemplo «piezas de datos»: cifra, comparación, barras y línea de tiempo, cada una con la piel de un estilo distinto. 24 fps.

    python3 build_edl.py [--formato 16:9|9:16]   →  edl.json / edl_169.json y edl_916.json
Los números son inventados para el ejemplo: en tu video van los tuyos, con su fuente.
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
EJ = "Dato de ejemplo"

def edl(formato="16:9"):
    W, H = (1920, 1080) if formato == "16:9" else (1080, 1920)
    P = lambda piel, dur, scene, **k: dict(scene=scene, piel=piel, dur=dur, clean=True, acabado=True, **k)
    shots = [
        P("ai-lab-school", 60, "bl_dato", valor=73, sufijo="%", texto="de los equipos ya *usa IA* cada semana", grafica="barra", etiqueta="Adopción", fuente=EJ),
        P("subtitulado-luminoso", 60, "bl_dato", valor=38, sufijo="%", texto="ya cambió *cómo trabaja*", grafica="anillo", fuente=EJ),
        P("kinetic-typography-video-ensayo", 72, "bl_dato", valor=62, sufijo="%", texto="lo prueba *una vez* y lo deja", grafica="puntos", fuente=EJ),
        P("animacion-papel-rojo-negro", 54, "bl_dato", valor=1200, prefijo="$", texto="al mes *en nada*", fuente=EJ),
        P("cinematographic-text", 84, "bl_comparacion", a=dict(valor=6, sufijo=" h", texto="cada reporte, a mano"), b=dict(valor=40, sufijo=" min", texto="con un agente")),
        P("montaje-collage-papel", 84, "bl_barras", titulo="Dónde se va *la semana*", fuente=EJ,
          items=[dict(texto="Correo", valor=11, sufijo=" h", clave=True), dict(texto="Juntas", valor=8, sufijo=" h"), dict(texto="Trabajo real", valor=5, sufijo=" h")]),
        P("montaje-biografia-texto-grande", 132, "bl_linea", titulo="Historia corta", hitos=[
            dict(cuando="1956", texto="Se le pone nombre a la *inteligencia artificial*"), dict(cuando="1997", texto="Una máquina gana al campeón de ajedrez"),
            dict(cuando="2022", texto="Cualquiera puede *platicar* con una")]),
        P("comic-edit", 60, "bl_comparacion", a=dict(valor=3, texto="intentos"), b=dict(valor=1, texto="victoria")),
    ]
    return {"w": W, "h": H, "fps": 24, "finish": {"grain": 0, "vignette": 0, "bloom": 0, "soft": 0, "ca": 0, "cap": 1}, "shots": shots}

if __name__ == "__main__":
    fs = [sys.argv[sys.argv.index("--formato") + 1]] if "--formato" in sys.argv else ["16:9", "9:16"]
    for f in fs:
        e = edl(f)
        for n in (["edl_169.json", "edl.json"] if f == "16:9" else ["edl_916.json"]):
            with open(os.path.join(HERE, n), "w", encoding="utf-8") as fh:
                json.dump(e, fh, ensure_ascii=False, indent=1)
        print(f, sum(s["dur"] for s in e["shots"]), "cuadros")
