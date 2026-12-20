"""Reconstrucción completa de De7QfA0T7fO (8.92 s, 25 fps, 223 cuadros): mismos cortes cuadro a cuadro,
material propio (código + archivo de dominio público). Uso: python3 build_edl.py && python3 ../../kit/proedit.py edl.json out.mp4
python3 build_edl.py --formato 16:9 -> edl_169.json (1920×1080: la imagen llena el cuadro en vez de ir en franja; mismos cortes)"""
import json, sys
FORMATO = sys.argv[sys.argv.index("--formato") + 1] if "--formato" in sys.argv else "9:16"
assert FORMATO in ("16:9", "9:16"), "--formato 16:9 | 9:16"
U = {"contraste": 1.9, "pivote": 118, "bloom": 0.55, "radio": 0.028}
def P(scene, dur, **k):
    d = {"scene": scene, "dur": dur, "clean": True, "look": "none"}
    d.update(k); return d
def V(src, dur, t=0.0, niveles=None, **k):
    if niveles: k["niveles"] = niveles    # % de negro y blanco puros medidos en ese plano de la referencia
    return P("sa_plano", dur, src="src/" + src, **{"in": t}, **k)
shots = [
    P("sa_blanco", 7),                                                                    # 0   tarjeta blanca, 2 figuras diminutas
    P("sa_figura", 12, modo="cruz"),                                                      # 7   figura en cruz que brilla
    P("sa_contador", 15, base="0:15", base2="0:14", baja=13,                              # 19  contador: centésimas por cuadro
      escala=.82, dx=.03, dy=.0, sacudida={"px": 2, "cada": 1, "eje": "xy"}),
    V("cohete.mp4", 16, .2, niveles=[0.31, 0.44], sacudida={"deriva": [0, .6], "cada": 3},                      # 34  masa blanca; avanza «a treses»
      umbral={**U, "pivote": 185, "contraste": 2.4}),
    V("fabrica.mp4", 14, 1.3, niveles=[0.17, 0.54], speed=.5, camara={"s": [1.25, 1.25]}, umbral={**U, "pivote": 60, "gamma": .6},                       # 50  acción con golpes de cámara
      sacudida={"golpes": [[7, 0, 52, 2], [9, 41, 48, 2], [11, 28, 52, 1], [12, 16, 54, 2]]}),
    V("multitud.mp4", 17, .2, niveles=[0.31, 0.31], sacudida={"deriva": [0, -.35], "cada": 2}, umbral={**U, "pivote": 100}),   # 64
    V("nubes_atardecer.mp4", 14, .2, niveles=[0.18, 0.45], umbral={**U, "pivote": 70, "gamma": .7}),            # 81  cielo claro / suelo negro
    V("radar.mp4", 14, .2, niveles=[0.21, 0.07], umbral={**U, "pivote": 140, "contraste": 1.5}),                # 95  diagrama circular con medios tonos
    P("sa_letreros", 7, palabra="ALERTA", cuenta=[2, 2, 2, 4, 5, 5, 8]),                  # 109 letreros que se multiplican
    P("sa_espiral", 7),                                                                   # 116 remolino
    P("sa_figura", 6, modo="cruz", valor=210, umbral={**U, "bloom": .2}),                 # 123
    V("conferencista.mp4", 8, 1.0, niveles=[0.20, 0.29], camara={"s": [1.9, 1.9], "y": [.12, .12]}, umbral={**U, "pivote": 110, "contraste": 1.5}),  # 129 rostro
    V("conferencista.mp4", 6, 4.0, niveles=[0.31, 0.35], flip=True, camara={"s": [1.3, 1.3], "y": [.05, .05]}, umbral={**U, "pivote": 100}),          # 137
    P("sa_figura", 8, modo="busto"),                                                      # 143
    P("sa_ojo", 14),                                                                      # 151 ojo
    V("fabrica.mp4", 7, .5, niveles=[0.64, 0.06], umbral={**U, "pivote": 150}),                                 # 165 plano oscuro
    V("tierra.mp4", 7, .2, niveles=[0.43, 0.24], sacudida={"px": 1.5, "cada": 2}, umbral={**U, "pivote": 135}), # 172
    V("barco.mp4", 7, .3, niveles=[0.44, 0.31], umbral={**U, "pivote": 120}),                                   # 179
    P("sa_espiral", 9, modo="rayos", estrobo={"cada": 1, "gain": .35}),                   # 186 estrobo cuadro sí / cuadro no
    P("sa_esfera", 6),                                                                    # 195
    V("huracan.mp4", 7, .2, niveles=[0.46, 0.20], umbral={**U, "pivote": 125}),                                 # 201
    P("sa_figura", 8, modo="lejos"),                                                      # 208
    V("tierra.mp4", 6, 1.2, niveles=[0.37, 0.36], flip=True, camara={"s": [1.4, 1.4], "y": [-.3, -.3]},         # 216
      sacudida={"golpes": [[2, 0, 2, 4]]}, umbral={**U, "pivote": 150, "contraste": 2.4}),
    P("sa_blanco", 1),                                                                    # 222 vuelve al inicio (bucle)
]
assert sum(s["dur"] for s in shots) == 223
edl = {"w": 1080, "h": 1920, "fps": 25, "finish": {"vignette": 0, "grain": 0, "bloom": 0, "soft": 0, "ca": 0, "cap": 1},
       "shots": shots}
out = "edl.json"
if FORMATO == "16:9":                    # sin "banda" en los planos el plugin usa el cuadro completo en horizontal
    edl["w"], edl["h"], out = 1920, 1080, "edl_169.json"
json.dump(edl, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(out, sum(s["dur"] for s in shots), "cuadros")
