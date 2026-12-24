"""Ejemplo «piezas de unión»: tarjeta, puentes de seis formas, rótulo, ficha y cierre, uniendo estilos distintos. 24 fps.

    python3 build_edl.py [--formato 16:9|9:16]   →  edl.json / edl_169.json y edl_916.json
Paisajes de dominio público (CREDITS.md); nombres y textos inventados.
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))

def edl(formato="16:9"):
    W, H = (1920, 1080) if formato == "16:9" else (1080, 1920)
    P = lambda piel, dur, scene, **k: dict(scene=scene, piel=piel, dur=dur, clean=True, acabado=True, **k)
    U = lambda piel, dur, forma, texto=None, **k: dict(dict(scene="bl_puente", piel=piel, dur=dur, forma=forma, clean=True, **k), **({"texto": texto} if texto else {}))
    A, B, C = "src/rio_rapido_pinos.mp4", "src/canon_aereo_desert_view.mp4", "src/nubes_atardecer.mp4"
    toma = lambda src, dur, piel, **g: dict(src=src, dur=dur, look="none", cam={"s": [1.03, 1.1]}, finish={"grain": .03, "vignette": .3, "bloom": .15, "soft": .3, "ca": .001, "cap": .96}, **g)
    shots = [
        toma(A, 72, None, gfx=[dict(type="bl_rotulo", piel="ai-lab-school", nombre="Río Tronador", cargo="Lugar de ejemplo", start=6, dur=60, over_finish=True)]),
        U("montaje-collage-papel", 20, "rasgado", "mientras"),
        P("montaje-collage-papel", 66, "bl_tarjeta", imagen=dict(src=B), titulo="La primera *vista*", pie="Desde el mirador, sin prisa."),
        U("animacion-papel-rojo-negro", 18, "tinta", "entonces"),
        P("ensayo-visual-objetos-tipografia", 60, "bl_tarjeta", imagen=dict(src=A, look="bw"), titulo="Salió *movida*", pie="Y por eso se quedó.", lado="izq"),
        U("montaje-biografia-texto-grande", 16, "barras"),
        toma(C, 72, None, gfx=[dict(type="bl_ficha", piel="montaje-biografia-texto-grande", valor=2700, sufijo=" m", texto="de altura, dato de ejemplo", esquina="ad", start=6, dur=60, over_finish=True)]),
        U("portal-iris-zoom", 14, "circulo"),
        P("portal-iris-zoom", 54, "bl_cierre", texto="Mira *otra vez*", marca="Tu marca", cuenta="@tucuenta"),
        U("transicion-rectangulos-revelado", 16, "ventanas"),
        P("transicion-rectangulos-revelado", 54, "bl_cierre", texto="Sigue la *serie*", marca="Tu marca", cuenta="@tucuenta"),
        U("cinematic-text-behind-character", 20, "disolver", "hoy"),
        P("cinematic-text-behind-character", 60, "bl_cierre", toma=dict(src=C), texto="Comenta *YA*", marca="Tu marca", cuenta="@tucuenta"),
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
