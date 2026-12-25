"""«La foto que falta» (20.1 s, 241 cuadros a 12 fps): quien toma las fotos nunca sale. Ensayo visual de objetos + tipografía con el estilo del reel DUpVZZSDI-L,
texto propio y fotos de verdad en las instantáneas, el visor, el rollo y la estela.

  python3 ../../kit/material.py .          # una vez: saca las fotos de los clips de Mixkit
  python3 build_edl.py                     # edl.json (1348x1080, el tamaño del reel) y edl_ailab.json
  python3 build_edl.py --formato 16:9      # edl_169.json y edl_ailab_169.json
  python3 build_edl.py --formato 9:16      # edl_916.json y edl_ailab_916.json (recompuesto: ver «v()»)
Los objetos (celular, rollo, cámara) se dibujan por código en kit/fx/vo_objetos_tipo.py.
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
FORMATO = sys.argv[sys.argv.index("--formato") + 1] if "--formato" in sys.argv else "nativo"
TAM = {"nativo": (1348, 1080, ""), "16:9": (1920, 1080, "_169"), "9:16": (1080, 1920, "_916")}
if FORMATO not in TAM:
    raise SystemExit("--formato nativo | 16:9 | 9:16")
W, H, SUF = TAM[FORMATO]
V = FORMATO == "9:16"
N54 = FORMATO == "nativo"
v = lambda h_, v_: v_ if V else h_          # valor apaisado / valor vertical
NEGRO, SANS, ITAL = "#101010", "intertight:%d", "intertight-italic:700"
F = lambda n, x=.5, y=.5, zoom=1.0: {"src": f"src/{n}.jpg", "x": x, "y": y, "zoom": zoom}
ABUELOS, PAREJA, GATO, PERRO = F("abuelos", .42, .45), F("pareja", .52, .5), F("gato"), F("perro", .45)
ATARDECER, ALBERCA, VELA = F("atardecer", .5, .55), F("alberca", .5, .42), F("vela")

def plano(scene, dur, **kw):
    return dict({"scene": scene, "dur": dur, "look": "none", "clean": True, "post": [{"type": "vo_acabado"}]}, **kw)

def T(text, size, x, y, peso=500, **kw):
    return dict({"text": text, "size": size, "x": x, "y": y, "font": SANS % peso, "ifont": ITAL, "tracking": -.06}, **kw)

def construir(acento, cierre, ev_cierre, u_cierre):
    b = {"color": "#ffffff"}
    shots = [
        # 1 (0-35) abre la mesa: un cajón de fotos; corte al plano inclinado sobre el pie
        plano("vo_mesa", 36, lado=v(.46, .56), corte=v(23, 25),
              fotos=[{"f": 0, "x": .5, "y": v(.47, .44), "rz": -3, "foto": ABUELOS}, {"f": 2, "x": v(.2, .12), "y": v(.34, .22), "rz": 11, "foto": PERRO, "tono": "bn"},
                     {"f": 4, "x": v(.82, .9), "y": v(.22, .19), "rz": -13, "foto": PAREJA}, {"f": 6, "x": v(.83, .88), "y": v(.86, .72), "rz": -8, "foto": ATARDECER},
                     {"f": 8, "x": v(.17, .1), "y": v(.92, .74), "rz": 7, "foto": VELA, "tono": "bn"}, {"f": 10, "x": .5, "y": v(1.12, .93), "rz": 4, "foto": GATO}],
              pie=T("Aquí falta\nalguien.", v(.07, .08), 0, 0, 500, leading=.88, ev=[11, 13, 15], enter="none")),
        # 2 (36-59) titular negro + la instantánea que nunca se reveló
        plano("vo_titular", 24, u=v(1, 1.12), bg="#f0f0f0",
              obj={"tipo": "foto", "foto": "vacia", "h": .27 if N54 else v(.34, .42), "path": [[0, .5, .5, -40], [1, .6, .56, -26], [2, .72, .62, -14], [3, .82, .7, -4], [4, v(.835, .74), v(.75, .94), 9], [6, v(.83, .72), v(.735, .93), 6]]},
              textos=[T("quien\ntomó todas\nlas demás.", v(.2, .185), v(.075, .08), v(.085, -.12), 900, leading=.84, tracking=-.07, ev=[1, 3, 5, 7, 8])]),
        # 3 (60-93) la cámara, sola, sobre negro
        plano("vo_camara", 34, u=v(1, 1.35), acento="#b5452f", foto=PAREJA, flash=[13, 3], blur=16,
              textos=[T("Siempre estaba\n*de* *este* *lado.*", .08, .5, .42, 500, anchor="c", leading=.95, ev=[18, 20, 22, 23, 24], out=[32, 32, 33, 33, 33], ital_at=27,
                        glow={"r": .03, "a": .9, "decay": 8, "start": 18, "min": .4}, **b)]),
        # 4 (94-135) el rollo: midió, contuvo el aire… y la pausa es ese aire
        plano("vo_rollo", 42, u=v(1, 1.3), pausa=31, pausa_limpia=True, acento="#d9cf3c", etiqueta="24 EXP", desliza=[13, 16, .5, v(.79, .72)],
              fotos=[ABUELOS, PERRO, GATO, PAREJA, VELA, ATARDECER],
              textos=[T("Contaba tres\ny aguantaba\nel aire.", v(.112, .098), v(.055, .09), v(.33, 1.045), 700, leading=.9, ev=[14, 16, 19, 21, 24, 25])]),
        # 5 (136-147) cuántas
        plano("vo_contador", 12, u=v(1, 1.5), font=SANS % 500, simbolos=["1", "3", "9", "24", "57", "96", "140", "188", "231", "264", "264", "264"], cifra="", pelota=None),
        # 6 (148-175) una tras otra, y en ninguna
        plano("vo_estela", 28, u=v(1, 1.25), ev=[0, 2, 4, 6, 8, 10, 12, 14, 16, 18, 20], fotos=[PAREJA, PERRO, ATARDECER, ABUELOS, GATO, VELA],
              textos=[{"text": "fotos\nde todos\ny ninguna\nsuya", "size": .066, "x": .325, "y": 0, "sigue": True, "dy": .06, "anchor": "r", "font": "vt323", "tracking": 0,
                       "leading": .66, "space": .42, "color": "#e6e6e6", "enter": "none", "ev": [2, 5, 7, 11, 13, 17]}]),
        # 7 (176-202) el celular cambia de manos; empuje al botón
        plano("vo_celular", 27, u=v(1, 1.12), acento=acento, foto=ALBERCA, tap=16, push=20,
              textos=[T("Pásame\nla\ncámara", .28, v(.10, .055), .055, 700, color="#b4b4b4", leading=.93, capa="detras", ev=[7, 10, 12])]),
        # 8 (203-210) destello de color desde el punto
        plano("vo_luz", 8, u=v(1, 1.45)),
        # 9 (211-240) cierre: la instantánea vacía por fin se revela
        plano("vo_titular", 30, u=u_cierre, bg=NEGRO, dim=[25, 5, .2],
              obj={"tipo": "foto", "foto": ALBERCA, "h": .4, "revela": [2, 9], "path": [[0, .5, .38, -9], [1, .5, .4, -5], [2, .5, .4, -4]]},
              textos=[T(cierre, .085, .5, .75, 400, anchor="c", leading=1.0, ev=ev_cierre, glow={"r": .05, "a": .9, "decay": 6, "start": 0}, **b)]),
    ]
    return {"w": W, "h": H, "fps": 12, "finish": {"vignette": 0, "grain": 0, "bloom": 0, "soft": 0, "ca": 0, "cap": 1}, "shots": shots}

if __name__ == "__main__":
    edl = construir("#e9f01a", "Hoy sales *tú.*", [6, 8, 13], v(1.1, 1.5))
    ai = construir("#e07a2a", "Comenta *FOTOS*\ny te mando la guía.", [1, 3, 7, 8, 9, 10, 11], v(1.0, 1.3))
    for name, m in (("edl%s.json" % SUF, edl), ("edl_ailab%s.json" % SUF, ai)):
        json.dump(m, open(os.path.join(HERE, name), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("listo: edl%s.json, edl_ailab%s.json ·" % (SUF, SUF), sum(s["dur"] for s in edl["shots"]), "cuadros")
