"""Ejemplo «texto hecho de código»: un «te quiero» escrito en una consola se deshace en sus 72 bits, viaja y vuelve a ser palabra. 7 planos, 24 fps.

    python3 build_edl.py [--formato 16:9|9:16]   →  edl.json (16:9) y edl_916.json

Los bits son los de verdad: ocho por cada letra de TE QUIERO (con su espacio), en ASCII.
palabras.json trae tiempos de ejemplo; cámbialo por el de tu voz (skill voz-a-palabras-json).
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
FRASE = "TE QUIERO"
BITS = [f"{ord(c):08b}" for c in FRASE]


def P(src, dur, ini=0., s=(1.04, 1.12), x=0., x_v=None, v=False, y=0., **k):
    cx = x_v if v and x_v is not None else x
    return {"src": f"src/{src}.mp4" if src else "black", "dur": dur, "in": ini, "look": "none", "cam": {"s": list(s), "x": [cx, cx], "y": [y, y], "ease": "linear"}, **k}


def cortina(forma, n=14, **k): return {"type": "co_cortina", "frames": n, "forma": forma, **k}


def edl(formato="16:9"):
    v = formato == "9:16"; W, H = (1080, 1920) if v else (1920, 1080)
    te = {"texto": FRASE, "texto_v": ["TE", "QUIERO"], "ancho": .78}
    shots = [
        # 1 · alguien lo escribe, y lo escrito vuela a formar la palabra
        P(None, 62, gfx=[{"type": "co_consola", "acerca": [1, 1.04], "titulo": "mensaje nuevo", "cuerpo": .085, "cuerpo_v": .105, "margen": .17, "margen_v": .085, "y": .46, "y_v": .42, "cps": 22,
                          "lineas": [["$", 'enviar "te\u00a0quiero"', -4], [">", "enviado.", 22]], "remate": {**te, "en": 32, "dur": 15, "color": "blanco"}}]),
        # 2 · se deshace en sus bits y se cuentan
        P(None, 82, gfx=[{"type": "co_vuelve", "acerca": [1.04, 1.10], "signos": "01", "dur_cambio": 17, "pasos": [
            {**te, "color": "blanco"},
            {"texto": ["  ".join(BITS[j:j + 3]) for j in (0, 3, 6)], "texto_v": BITS, "fuente": "mono", "color": "verde", "ancho": .80, "ancho_v": .62, "alto": .5, "alto_v": .64, "sep": .07, "sep_v": .036, "en": 5},
            {"texto": "72 BITS", "texto_v": ["72", "BITS"], "color": "naranja", "ancho": .70, "ancho_v": .80, "en": 46}]}]),
        # 3 · ya en camino
        P("pasillo_codigo", 40, .3, tin=cortina("centro", 12, color="verde"),
          gfx=[{"type": "co_viva", "start": 5, "acerca": [1, 1.07], "texto": ["SIN", "VOZ"], "ancho": .46, "ancho_v": .78, "alto": .78, "color": "blanco", "entra": "onda", "dur_entra": 9, "solido": 19, "modo": "centro", "velo": .62}]),
        # 4 · la toma solo se ve dentro de la letra
        P("telefono_08", 48, 1., (1.05, 1.2), tin=cortina("lluvia", 12),
          post=[{"type": "co_persona", "color": "toma", "celda": 9, "texto": ["CEROS", "Y UNOS"], "texto_v": ["CEROS", "Y", "UNOS"], "modo": "dentro", "color_texto": "naranja", "ancho": .66, "ancho_v": .88, "alto": .82, "alto_v": .72, "sep": .05, "fondo": .16, "en": 8}]),
        # 5 · la frase entra con la voz
        P("retrato_09", 62, .4, (.74, .80) if v else (1.0, 1.10), 0, -.06, v, y=-.14 if v else 0, tin=cortina("ruido", 12, color="verde"),
          post=[{"type": "co_persona", "color": "verde", "celda": 9, "llueve": .5, "pre": True, **({"funde": {"abajo": [.54, .70]}} if v else {})}],
          gfx=[{"type": "co_descifra", "voz": {"archivo": "palabras.json", "de": 0, "a": 2.2}, "clave": "ninguno", "cuerpo": .115, "cuerpo_v": .135, "ancho": .5, "ancho_v": .8, "x": .29, "x_v": .5, "y": .5, "y_v": .745, "alinea": "izq", "alinea_v": "centro", "velo": .18}]),
        # 6 · la persona sale del código y tapa la palabra
        P("retrato_05", 54, .8, (.74, .80) if v else (1.0, 1.08), .04, 0, v, y=.15 if v else 0, tin=cortina("lluvia", 12, color="verde"),
          post=[{"type": "co_persona", "color": "verde", "celda": 9, "resuelve": 16, "dur_res": 14, "texto": "TÚ       SÍ", "texto_v": "TÚ SÍ", "modo": "detras", "mate": "src/retrato_05_matte.mp4", "color_texto": "blanco", "ancho": .92, "ancho_v": .90, "alto": .8, "y": .5, "y_v": .26, "alto_v": .4, "en": 12, "fondo": .5, **({"funde": {"arriba": [.30, .46]}} if v else {})}]),
        # 7 · y vuelve a ser palabra
        P(None, 72, tin=cortina("ruido", 12, color="verde"),
          gfx=[{"type": "co_lluvia", **te, "color": "naranja", "cuaja": 10, "dur_cuaja": 22, "solido": 36, "dur_solido": 7, "acerca": [1, 1.07]}]),
    ]
    return {"w": W, "h": H, "fps": 24, "finish": {"vignette": .22, "grain": .018, "bloom": .12, "soft": .15, "ca": .0008, "cap": .97}, "shots": shots, "captions": [], "gfx": []}


if __name__ == "__main__":
    fm = sys.argv[sys.argv.index("--formato") + 1] if "--formato" in sys.argv else None
    for n, f in (("edl.json", "16:9"), ("edl_916.json", "9:16")):
        if fm in (None, f): json.dump(edl(f), open(os.path.join(HERE, n), "w"), ensure_ascii=False, indent=1)
