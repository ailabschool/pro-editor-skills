"""«mañana.», 25 s a 30 fps: a quién le debes una llamada. Planos de noche, frase completa en sans negrita abajo y UNA palabra gótica
que se repite como estribillo («mañana.») hasta que cambia («hoy.»).
    python3 build_edl.py                          -> edl.json           (9:16, el nativo del estilo)
    python3 build_edl.py --formato 16:9           -> edl_169.json       (recompuesto)
    python3 build_edl.py --ailab [--formato 16:9] -> edl_ailab.json / edl_ailab_169.json  (corte de 13 s, palabra naranja y llamado)
    python3 ../../kit/proedit.py edl.json salida.mp4
Para tu video cambia clips, frases y la palabra que se repite. Tamaños, posiciones y duraciones son las medidas del estilo."""
import json, os, sys

AILAB = "--ailab" in sys.argv
FORMATO = sys.argv[sys.argv.index("--formato") + 1] if "--formato" in sys.argv else "9:16"
if FORMATO not in ("16:9", "9:16"):
    raise SystemExit("--formato 16:9 | 9:16")
H169 = FORMATO == "16:9"
KEY = "#ff7a1a" if AILAB else "#f6f4ee"
NEGRO, NEGRO2 = "#151311", "#1a1714"                 # el negro de las tarjetas no es 0

# un etalonaje para los dos mundos: verde botella en la sombra, ámbar en la piel
CABINA = {"stops": [[0, "#010403"], [.30, "#062a24"], [.58, "#3f6a4c"], [.82, "#d9a765"], [1, "#fff1d2"]], "mix": .22, "gamma": .84}
NOCHE = {"stops": [[0, "#010303"], [.32, "#08201f"], [.62, "#3d5a50"], [.85, "#b8a27c"], [1, "#f6ead2"]], "mix": .46, "gamma": .86}
AZULN = {"stops": [[0, "#010307"], [.35, "#0a2230"], [.7, "#4d7480"], [1, "#e2ece6"]], "mix": .50, "gamma": .88}
CALLA = {"stops": [[0, "#020303"], [.4, "#12201f"], [.75, "#5d716b"], [1, "#d3ddd4"]], "mix": .74, "gamma": 1.02}

FALLA = ["#0f6a58", "#f6ead2", "#d9a765", "#062a24", "#9fe6cf", "#c8502a", "#123c5a"]        # la falla usa los colores del rodaje, no un arcoíris

shots, gfx, T = [], [], [0]

def add(dur, **s):
    s["dur"] = dur
    if s.get("scene") == "mg_fuga":
        s.setdefault("clean", True)
    shots.append(s); T[0] += dur
    return s

def V(clip, dur, look=CABINA, cx=.5, s=(1.0, 1.04), vertical=False, y=0, ini=0.0, **k):
    """Plano filmado. cx = qué parte de la toma (0–1) queda al centro del cuadro vertical; en horizontal casi no se mueve."""
    f = 1920 * 1920 / 1080 / 1080 * s[0]             # ancho de la toma 16:9 en cuadros verticales
    x = 0 if (H169 or vertical) else round(-(cx - .5) * f, 3)
    return add(dur, src=f"src/{clip}.mp4", look=look, cam={"s": list(s), "x": x, "y": y}, **{"in": ini}, **k)

def gotica(text, start, dur, w=.72, y=.5, **k):
    gfx.append(dict(type="mg_gotica", text=text, start=start, dur=dur, w=w, y=y, color=k.pop("color", KEY), over_finish=True, **k))

def sub(text, start, end, **k):
    gfx.append(dict(type="mg_sub", text=text, start=start, dur=end - start, weight="SemiBold" if AILAB else "Inter-Bold", size=.0285 if AILAB else .0300,
                    over_finish=True, **({"maxw": .40, "y": .82} if H169 else {}), **k))

# 1 · gancho: ella en la cabina, bajo la lluvia, levanta los ojos. El destello turquesa enmarca el cuadro como película
V("c_gancho", 42, cx=.56, s=(1.0, 1.07), post=[{"type": "mg_marco", "on": [[15, 18], [36, 38]]}])
V("c_mano", 30, cx=.47, s=(1.0, 1.05), ini=.35, post=[{"type": "mg_marco", "on": [[9, 10], [23, 26]]}])
sub("¿A quién le debes\nuna llamada?", 0, T[0])

# el estribillo crece en cada vuelta y baja a la mitad del camino: la última vez pesa más que la primera (ancho 9:16, ancho 16:9, y)
VUELTAS = iter([(.70, .34, .5), (.80, .42, .5), (.93, .60, .66)] if AILAB else [(.70, .34, .5), (.80, .42, .5), (.88, .50, .66), (.93, .60, .66)])

def estribillo(start, dur):
    v, h, y = next(VUELTAS)
    gotica("mañana.", start, dur, h if H169 else v, y)

a = T[0]; add(26, src="black", color=NEGRO); estribillo(a, 26)

# 2 · tres pretextos, el mismo estribillo
def pretexto(frase, planos, fondo):
    a = T[0]
    for p in planos: V(**p)
    sub(frase, a, T[0])
    a = T[0]; V(**fondo); estribillo(a, fondo["dur"])

pretexto("Saliste tarde.", [dict(clip="x_autos", dur=15, look=NOCHE, vertical=True, fx={"mblur": .016 if H169 else .022, "mblur_ang": 82}, y=-.02 if not H169 else .66), dict(clip="x_edificio", dur=10, look=NOCHE, vertical=True, y=0 if not H169 else .52),
                            dict(clip="x_luces", dur=12, look=NOCHE, cx=.62, fx={"gain": .8})],
         dict(clip="x_tunel", dur=24, look=NOCHE, cx=.49, s=(1.0, 1.05)))
if not AILAB:
    pretexto("Estás cansado.", [dict(clip="x_cena", dur=14, look=NOCHE, cx=.27), dict(clip="x_sofa", dur=12, look=NOCHE, cx=.40), dict(clip="x_frente", dur=14, look=NOCHE, cx=.55)],
             dict(clip="x_noche", dur=24, look=AZULN, cx=.48, fx={"gain": 1.5}))
# la última excusa entra con el estribillo en fotocopia: umbral con grano, 7 cuadros
pretexto("Y no sabes ni qué decirle.", [dict(clip="x_piso", dur=15, look=NOCHE, cx=.42), dict(clip="x_manos", dur=14, look=NOCHE, cx=.53, fx={"gain": .85}), dict(clip="x_rezo", dur=16, look=NOCHE, cx=.52)],
         dict(clip="x_ventana", dur=28, look=NOCHE, cx=.60, s=(1.0, 1.05), fx={"gain": .78}, post=[{"type": "mg_umbral", "thr": 88, "grano": .9, "contraste": 1.3, "on": [[0, 3], [5, 7]], "pre": True}]))
add(7, scene="mg_fuga", cuadros=["azul_naranja", "negro_naranja", "azul", "quemado", "blanco", "blanco", "negro"])

# 3 · un día marcas
if not AILAB:
    a = T[0]; V("c_teclas", 42, cx=.51, s=(1.10, 1.20), y=-.02); sub("Un día por fin marcas.", a, T[0])
    a = T[0]; V("c_oido", 21, cx=.42); V("c_ruega", 21, cx=.36, ini=.3); V("c_calla", 21, cx=.46)
    sub("Suena.", a, a + 18); sub("Suena.", a + 21, a + 39); sub("Suena.", a + 42, a + 60)
    a = T[0]; V("c_gotas", 50, look=CALLA, cx=.52, ini=.7, s=(1.0, 1.03)); sub("Y ya no hay quien conteste.", a, T[0])
    V("c_vacia2", 36, look=CALLA, cx=.52, s=(1.10, 1.06), post=[{"type": "mg_barras", "y0": .70, "on": [[30, 34]], "pre": True, "paleta": FALLA}, {"type": "mg_barras", "y0": .42, "blanco": .9, "on": [[34, 36]], "pre": True, "paleta": FALLA}])                                       # silencio: sin una sola letra
add(2, scene="mg_fuga", cuadros=["blanco"])

# 4 · el giro
a = T[0]; V("c_espera", 32, cx=.60, s=(1.05, 1.12), fx={"gain": .82}); gotica("hoy.", a, 32, .27 if H169 else .62, **({"x": .27} if H169 else {"y": .665}))
a = T[0]; V("c_llega", 40, cx=.24, s=(1.0, 1.05), ini=.15); V("c_abrazo", 30, cx=.40, ini=.3)
if not AILAB:
    V("c_abrazo2", 26, cx=.42)
sub("Hoy todavía contesta.", a, T[0])
if not AILAB:
    a = T[0]; V("c_afuera", 40, cx=.62, s=(1.0, 1.05)); sub("Deja este video.", a, T[0])

# 5 · cierre: la frase entera en gótica sobre negro
a = T[0]
if AILAB:
    add(75, src="black", color=NEGRO2)
    gotica(["Márcale hoy."], a, 75, .38 if H169 else .80, y=.42, color="#f6f4ee"); sub("Comenta «IA»\ny síguenos: AI Lab School", a + 14, a + 75, **({} if H169 else {"y": .60}))
else:
    add(74, src="black", color=NEGRO2)
    gotica(["Márcale", "antes de que", "sea mañana."], a, 74, .42 if H169 else .74, y=.49, leading=1.12, **({"maxh": .62} if H169 else {}))

edl = {"w": 1920 if H169 else 1080, "h": 1080 if H169 else 1920, "fps": 30,
       "finish": {"vignette": .30, "grain": .050, "bloom": .14, "soft": .15, "ca": 0, "cap": 1.0, "contrast": 1.08, "pivot": .30}, "shots": shots, "gfx": gfx}
out = ("edl_ailab" if AILAB else "edl") + ("_169" if H169 else "") + ".json"
json.dump(edl, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), out), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(out, T[0], "cuadros", round(T[0] / 30, 2), "s")
