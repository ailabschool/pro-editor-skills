"""Reconstrucción de «cabeza parlante con texto lateral y TV antigua» (ref. Dfa75PJgdta, 1916×1078, 23.976 fps).
Tramos del original con sus tiempos exactos: cuadros 0–520 (0–21.7 s) + 562–638 (cierre a cámara) = 596 cuadros, 24.8 s.
Material de dominio público en src/ (ver CREDITS.md); textos propios en español.

Uso:
  python3 build_edl.py            -> edl.json            (16:9, estilo del original)
  python3 build_edl.py --ailab    -> edl_ailab_9x16.json (9:16, versión AI Lab School: Montserrat, naranja, CTA)
  python3 build_edl.py --formato 9:16          -> edl_916.json       (el estilo del original en vertical)
  python3 build_edl.py --ailab --formato 16:9  -> edl_ailab_169.json (AI Lab School en horizontal)
  (agrega --previa para la mitad de resolución: edl_previa.json)
El formato solo cambia la tabla de medidas L (dónde va la persona, el texto «lateral», el televisor y los subtítulos);
la marca (--ailab) solo cambia fuente, color de acento y CTA.
  python3 ../../kit/proedit.py edl.json out.mp4          (o --still N out.png)
"""
import json, sys

AILAB = "--ailab" in sys.argv
PREVIA = "--previa" in sys.argv                     # mitad de resolución para revisar rápido
BANQ, MUJER = "src/persona_banquero.mp4", "src/persona_mujer.mp4"
NARANJA = "#ff7a1a"

FORMATO = sys.argv[sys.argv.index("--formato") + 1] if "--formato" in sys.argv else ("9:16" if AILAB else "16:9")
assert FORMATO in ("16:9", "9:16"), FORMATO
VERT = FORMATO == "9:16"
FUENTE = "Montserrat" if AILAB else None            # None = Inter (la más cercana a la grotesca apretada del original)
KIND = "montserrat" if AILAB else "bold"            # subtítulo con cc_texto
OUT = {(False, False): "edl.json", (False, True): "edl_916.json", (True, True): "edl_ailab_9x16.json",
       (True, False): "edl_ailab_169.json"}[(AILAB, VERT)]
if not VERT:
    W, H = 1920, 1080
    L = dict(                          # medidas del original (fracción del cuadro)
        lat=dict(x=.258, y=.375, size=.152), lat2=dict(x=.283, y=.315, size=.18), lat3=dict(x=.283, y=.33, size=.187),
        blo=dict(x=.477, y_ch=.24, y_gr=.335, s_ch=.085, s_gr=.177),
        est_a=[.71, .53, 1.25], est_b=[.62, .60, 1.75], est_c=[.86, .64, 1.0], ent=[.06, .56, 1.2],
        mesa_a=.80, mesa_c=.86, mesa_e=.93,
        sub_web=dict(y=.50, size=.043), sub_tv=dict(x=.411, y=.371, size=.054), sub_cerca=dict(y=.52, size=.092),
        tv=[.415, .60, .187], pivote=[.446, .495], per_tv=[.76, .90, 1.7],
        web=dict(s=1.45, ox=.02, oy=.16), cerca=dict(s=2.0, ox=.03, oy=.30))
    if AILAB:                          # Montserrat es más ancha que Inter: el texto lateral baja para no salirse por la izquierda
        L.update(lat=dict(x=.262, y=.375, size=.135), lat2=dict(x=.283, y=.315, size=.15), lat3=dict(x=.283, y=.33, size=.165),
                 blo=dict(x=.477, y_ch=.20, y_gr=.335, s_ch=.072, s_gr=.16), sub_cerca=dict(y=.52, size=.080))
else:
    W, H = 1080, 1920
    L = dict(                          # en vertical el «lateral» sube al tercio alto, sobre la pared libre
        lat=dict(x=.5, y=.20, size=.062), lat2=dict(x=.5, y=.20, size=.068), lat3=dict(x=.5, y=.20, size=.074),
        blo=dict(x=.5, y_ch=.165, y_gr=.215, s_ch=.034, s_gr=.07),
        est_a=[.50, .66, .95], est_b=[.46, .72, 1.25], est_c=[.56, .70, .85], ent=[.42, .72, 1.0],
        mesa_a=.865, mesa_c=.885, mesa_e=.97,
        sub_web=dict(y=.62, size=.030), sub_tv=dict(x=.5, y=.197, size=.032), sub_cerca=dict(y=.60, size=.046),
        tv=[.5, .36, .44], pivote=[.5, .20], per_tv=[.54, .93, .85],
        web=dict(s=1.5, ox=.02, oy=.18), cerca=dict(s=2.0, ox=.03, oy=.28))

# tonos para material en B/N (con material propio a color usa "color": "natural" y quita estos tonos)
TONO_WEB = [[0, "#2a1c15"], [.3, "#7a5a48"], [.6, "#c9a58c"], [.85, "#ecd8c6"], [1, "#fbf3ea"]]        # cámara web: piel clara
TONO_WEB_FONDO = [[0, "#6e5236"], [.35, "#b89468"], [.7, "#e3c79a"], [1, "#f4e6c8"]]                    # pared de madera clara
TONO_TV = [[0, "#0b0c0e"], [.25, "#3a3b40"], [.55, "#9a9aa0"], [.85, "#dcdde2"], [1, "#f7f8fa"]]       # persona frente a la TV: neutro claro
TONO_EST = [[0, "#050506"], [.25, "#231d1b"], [.55, "#7f6657"], [.82, "#cfae98"], [1, "#f1e2d6"]]      # estudio: clave baja

shots, gfx = [], []
t0 = 0                                              # cuadro global donde empieza el plano que se está agregando

def add(d):
    global t0
    d.setdefault("look", "none")
    shots.append(d); t0 += d["dur"]

def estudio(dur, t_in, box, src=BANQ, **kw):
    d = {"scene": "tl_estudio", "src": src, "in": t_in, "box": box, "dur": dur, "tono": TONO_EST, "ganancia": .92}
    d.update(kw); add(d)

def cine(src, dur, t_in=0.0, cam=None, destello=False, look="none", **kw):
    d = {"src": src, "in": t_in, "dur": dur, "cam": cam or {"s": [1.04, 1.08]}, "look": look}
    if destello:                                    # destello=True o la fuerza (0.24 por defecto; baja a .1 en clips ya claros)
        d["post"] = [{"type": "tl_destello", "start": 0, "dur": 2, "pre": True, **({} if destello is True else {"fuerza": destello})}]
    d.update(kw); add(d)

def lateral(palabras, fin, lay, cola=None):
    """palabras = [(texto | {"marca": ..}, cuadro global)]; cada una dura hasta la siguiente; la última hasta `fin`."""
    st = palabras[0][1]
    items = []
    for j, (w, f) in enumerate(palabras):
        it = {"at": f - st, "until": (palabras[j + 1][1] if j + 1 < len(palabras) else fin) - st}
        it.update(w if isinstance(w, dict) else {"t": w})
        items.append(it)
    if cola:
        items[-1]["cola"] = cola
    g = {"type": "tl_lateral", "start": st, "dur": fin - st + (cola[0] if cola else 0), "items": items}
    g.update(lay)
    if FUENTE:
        g.update(fuente=FUENTE, tracking=-0.03, peso=700)
    gfx.append(g)

def sub(palabras, fin, lay):
    """Subtítulo blanco pequeño de 1–3 palabras (cc_texto del plugin cc_cabeza_cortes), cruza cortes."""
    st = palabras[0][1]
    items = []
    for j, (w, f) in enumerate(palabras):
        it = {"t": w, "at": f - st, "until": (palabras[j + 1][1] if j + 1 < len(palabras) else fin) - st,
              "x": lay.get("x", .5), "y": lay["y"], "size": lay["size"], "kind": KIND, "tracking": -0.05, "shadow": .06, "shadow_a": .45}
        if AILAB and w.startswith("*"):               # palabra de acento en naranja
            it.update(t=w[1:], color=NARANJA)
        items.append(it)
    gfx.append({"type": "cc_texto", "start": st, "dur": fin - st, "items": items})

# ------------------------------------------------------------------ 1 · estudio + texto lateral gris (0–28)
estudio(28, 0.6, L["est_a"], mesa=L["mesa_a"])
lateral([("¿Sabes", 0), ("por qué", 5), ({"marca": "la IA"}, 9), ("da miedo?", 17)], 28, L["lat"], cola=[1, "#ffffff", 1.0])
# ------------------------------------------------------------------ 2 · cortes de película (28–86): destello en 28 y 73
cine("src/sage_0330.mp4", 7, 0.8, {"s": [1.5, 1.62], "x": [.03, .03]}, destello=True)
cine("src/tierra.mp4", 4, 0.5, {"s": [1.0, 1.03]})
cine("src/sage_0150.mp4", 5, 1.0, {"s": [1.05, 1.08]}, look="teal")
cine("src/cohete.mp4", 29, 0.4, {"s": [1.02, 1.10], "rz": [0, -2]}, fx={"gain": .78})
cine("src/huracan.mp4", 13, 0.2, {"s": [1.3, 1.26], "y": [-.12, -.12]}, destello=.08, fx={"gain": .82})
# ------------------------------------------------------------------ 3 · entrevistadora + bloque blanco (86–123)
estudio(24, 0.3, L["ent"], src=MUJER, luz=.2, recorte=[0, 0, .62, 1], ganancia=.75, mesa=L["mesa_e"])
estudio(13, 3.4, L["est_c"], luz=.3, mesa=L["mesa_c"])
b = L["blo"]
blo = {"type": "tl_bloque", "start": 86, "dur": 38, "x": b["x"], "until": 37, "cola": [1, .5],
       "lineas": [{"size": b["s_gr"], "y": b["y_gr"] - (.02 if not VERT else .01), "palabras": [["Es solo", 0]], "until": 8},
                  {"size": b["s_gr"], "y": b["y_gr"], "palabras": [["hábito", 8]]},
                  {"size": b["s_ch"], "y": b["y_ch"], "peso": 600, "palabras": [["un", 13], ["nuevo", 21]]}]}
if FUENTE:
    blo.update(fuente=FUENTE, tracking=-0.03)
gfx.append(blo)
# ------------------------------------------------------------------ 4 · ráfaga de película (123–187): destello en 123
cine("src/fabrica.mp4", 10, 0.5, {"s": [1.25, 1.32], "x": [.0, -.06]}, destello=True, fx={"mblur": [.012, .004]})
cine("src/multitud.mp4", 4, 1.0, {"s": [1.1, 1.14]})
cine("src/imprenta.mp4", 8, 1.2, {"s": [1.0, 1.03]}, look="night")
cine("src/oceano.mp4", 12, 0.6, {"s": [1.3, 1.7], "x": [.0, .08], "ease": "in"}, fx={"mblur": [.0, .02]})
cine("src/cohete.mp4", 10, 2.6, {"s": [1.3, 1.5], "y": [.1, -.05]}, fx={"mblur": [.004, .016], "mblur_ang": 90})
cine("src/tierra.mp4", 20, 0.2, {"s": [1.0, 1.02]})
# ------------------------------------------------------------------ 5 · estudio + palabra grande (187–224)
estudio(18, 4.2, L["est_a"], mesa=L["mesa_a"])
estudio(19, 5.0, L["est_b"])
lateral([("la práctica", 187)], 205, L["lat2"])
lateral([("importa.", 205)], 224, L["lat3"], cola=[1, "#acc7db", .22])
# ------------------------------------------------------------------ 6 · película oscura (224–289) + 1 cuadro negro
NOCHE = {"stops": [[0, "#010203"], [.45, "#141a28"], [.8, "#56607a"], [1, "#aab4cc"]], "mix": 1, "gamma": 1.6}
cine("src/imprenta.mp4", 21, 2.5, {"s": [1.0, 1.04]}, look=NOCHE)
cine("src/sage_0330.mp4", 23, 2.2, {"s": [1.1, 1.14]}, look=NOCHE)
cine("src/oficina.mp4", 21, 1.0, {"s": [1.2, 1.24]}, look=NOCHE)
add({"src": "black", "color": "#000000", "dur": 1, "clean": True})
# ------------------------------------------------------------------ 7 · cámara web + subtítulo pequeño centrado (290–401)
w_ = L["web"]
add({"scene": "cc_cabeza", "src": BANQ, "in": 0.9, "s": w_["s"], "ox": w_["ox"], "oy": w_["oy"], "blur": .004, "dur": 27,
     "tono": TONO_WEB, "tono_fondo": TONO_WEB_FONDO, "fondo_gain": 1.25})
AZUL = {"stops": [[0, "#03060a"], [.5, "#27405a"], [1, "#b4ccdc"]], "mix": 1, "gamma": 1.15}
cine("src/manos.mp4", 18, 0.5, {"s": [1.05, 1.08]}, look=AZUL)
cine("src/oficina.mp4", 31, 3.0, {"s": [1.35, 1.42], "x": [.1, .1]}, look=AZUL)
cine("src/imprenta.mp4", 7, 0.2, {"s": [1.5, 1.52]}, fx={"mblur": .02})
cine("src/imprenta.mp4", 28, 0.5, {"s": [1.25, 1.2]}, fx={"mblur": [.012, 0]}, look="sepia")
sub([("Nadie nace", 291), ("sabiendo", 310), ("usar IA.", 317), ("Se aprende", 339), ("probando.", 351),
     ("Un prompt malo", 366), ("también enseña.", 386)], 401, L["sub_web"])
# ------------------------------------------------------------------ 8 · TV antigua (401–520)
CARTEL_A = ["#1d3b8f", "#e2382d", "#f2b632", "#f4ead2"]
CARTEL_B = ["#27306b", "#d23f6a", "#f0a53a", "#bfe1ea"]
CARTEL_C = ["#12264f", "#2c6fb7", "#e2382d", "#f7efe0"]
add({"scene": "tl_tv", "dur": 119, "tv": L["tv"], "pivote": L["pivote"], "cam_s": [1.0, 1.21] if not VERT else [1.0, 1.1],
     "pantallas": [{"src": "src/sage_0330.mp4", "in": 0.2, "at": 0, "paleta": CARTEL_A},
                   {"src": "src/sage_radar.mp4", "in": 1.0, "at": 40, "paleta": CARTEL_B},
                   {"src": "src/sage_0150.mp4", "in": 0.5, "at": 50, "paleta": CARTEL_C},
                   {"src": "src/manos.mp4", "in": 2.0, "at": 64, "paleta": CARTEL_A},
                   {"color": NARANJA if AILAB else "#e2382d", "at": 105, "texto": "IA", "texto_size": .52,
                    **({"fuente": "Montserrat"} if AILAB else {})}],
     "persona": {"src": BANQ, "in": 2.0, "box": L["per_tv"], "tono": TONO_TV, "ganancia": 1.18}, "pared": "#272934"})
sub([("En los 50,", 401), ("la IA era", 419), ("ciencia", 426), ("de laboratorio.", 434), ("Hoy vive", 446),
     ("en tu celular", 460), ("y aprende", 471), ("contigo,", 483), ("cada día.", 506)], 520, L["sub_tv"])
# ------------------------------------------------------------------ 9 · cierre a cámara, subtítulo grande (520–596)
c_ = L["cerca"]
add({"scene": "cc_cabeza", "src": BANQ, "in": 0.2, "s": c_["s"], "ox": c_["ox"], "oy": c_["oy"], "blur": .004, "dur": 76,
     "tono": TONO_WEB, "tono_fondo": TONO_WEB_FONDO, "fondo_gain": 1.25})
if not AILAB:
    sub([("Para que conste,", 520), ("nadie", 538), ("es experto.", 545), ("Solo llevamos", 554), ("más intentos.", 577)], 596, L["sub_cerca"])
else:                                               # versión AI Lab School: CTA de comentar y seguir
    sub([("Para que conste,", 520), ("nadie es experto.", 538), ("Comenta", 554), ("*«IA»", 562), ("y sígueme.", 577)], 596, L["sub_cerca"])

assert t0 == 596, t0
if PREVIA:
    W, H, OUT = W // 2, H // 2, OUT.replace(".json", "_previa.json")
edl = {"w": W, "h": H, "fps": 24,
       "finish": {"vignette": .12, "grain": .012, "bloom": 0, "soft": 0, "ca": 0, "cap": 1.0, "contrast": 1.0, "saturation": 1.0},
       "shots": shots, "gfx": gfx}
json.dump(edl, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(OUT, len(shots), "planos,", t0, "cuadros,", round(t0 / 24, 2), "s")
