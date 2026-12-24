"""Ejemplo «piezas de voz»: cita, pregunta con respuesta, lista, definición y capítulo, cada una con la piel de un estilo distinto. 24 fps.

    python3 build_edl.py [--formato 16:9|9:16]   →  edl.json / edl_169.json y edl_916.json
Frases y nombres inventados para el ejemplo.
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))

def edl(formato="16:9"):
    W, H = (1920, 1080) if formato == "16:9" else (1080, 1920)
    P = lambda piel, dur, scene, **k: dict(scene=scene, piel=piel, dur=dur, clean=True, acabado=True, **k)
    shots = [
        P("edit-motivacional-palabra-gotica", 72, "bl_pregunta", texto="¿A qué le tienes *miedo*?", respuesta="a nada", cuando=50),
        P("montaje-documental-archivo-tipografico", 96, "bl_cita", texto="La herramienta no te reemplaza. Te *reemplaza* quien sí la usa.", autor="Voz de ejemplo", cargo="cambia el nombre por el real"),
        P("comparativa-boceto-final", 110, "bl_lista", titulo="Tres reglas para *empezar*", puntos=["Una sola tarea", "Un ejemplo bueno", "Revisa antes de enviar"]),
        P("documental-filosofia-grabado", 96, "bl_definicion", palabra="criterio", clase="sustantivo", texto="Saber qué *no* hacer aunque se pueda.", nota="definición propia"),
        P("montaje-tarjetas-apiladas", 60, "bl_capitulo", numero=2, de=4, titulo="El *primer* error", etiqueta="Parte"),
        P("cuaderno-mapa-mental-dibujado", 110, "bl_lista", titulo="Lo que *falta*", puntos=["Preguntar mejor", "Borrar la mitad", "Firmarlo"]),
        P("montaje-relleno-fractal", 60, "bl_pregunta", texto="¿Lo ves *tú* o lo ve la máquina?"),
        P("ensayo-visual-objetos-tipografia", 84, "bl_cita", texto="Casi nunca lo piensas *dos veces*.", autor="Voz de ejemplo"),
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
