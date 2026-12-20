"""Reconstrucción completa (12.44 s, 311 cuadros a 25 fps, 1620x1080) del reel DcGS94iz3xD:
montaje rápido de detalles en tungsteno + palabras rojas gigantes una por golpe.
Uso:  python3 build_edl.py  &&  python3 ../../kit/proedit.py edl.json out.mp4
      python3 build_edl.py --formato 16:9  -> edl_169.json (1920x1080)   |   --formato 9:16 -> edl_916.json (1080x1920)
      (misma tabla de planos: el plugin ajusta la palabra al ancho y recorta las escenas generadas, ver SKILL.md)
Material: Prelinger / archive.org (dominio público, ver CREDITS.md) + escenas generadas por código (kit/fx/tg_tipografia_gigante.py).
"""
import json, os, argparse
_ap = argparse.ArgumentParser(); _ap.add_argument("--formato", choices=["3:2", "16:9", "9:16"], default="3:2")
FMT = _ap.parse_args().formato
WH = {"3:2": (1620, 1080), "16:9": (1920, 1080), "9:16": (1080, 1920)}[FMT]
OUT = {"3:2": "edl.json", "16:9": "edl_169.json", "9:16": "edl_916.json"}[FMT]

# ---------------------------------------------------------------- looks medidos (mapa de degradado sobre la luminancia)
TUNG = {"stops": [[0, "#030100"], [0.3, "#401204"], [0.6, "#b04614"], [0.85, "#e8843c"], [1, "#ffd09a"]], "mix": 0.92, "gamma": 1.0}
TUNG_OSC = {"stops": [[0, "#020000"], [0.35, "#2a0c03"], [0.7, "#8a3a14"], [1, "#e9a46a"]], "mix": 0.95, "gamma": 1.1}
BW = {"stops": [[0, "#0b0a09"], [0.5, "#77736c"], [1, "#ebe6dc"]], "mix": 1.0, "gamma": 0.95}
FRIO = {"stops": [[0, "#06070c"], [0.5, "#5a5e70"], [1, "#d8dbe8"]], "mix": 0.9, "gamma": 1.0}
EXT = {"stops": [[0, "#15160f"], [0.5, "#6c6d5f"], [0.85, "#c6c8b8"], [1, "#e0dfd0"]], "mix": 0.82, "gamma": 0.9}
AZUL = {"stops": [[0, "#02050c"], [0.5, "#27467a"], [1, "#a9c3ea"]], "mix": 1.0, "gamma": 1.0}
CLARO = {"stops": [[0, "#1a0e08"], [0.5, "#9c6c4a"], [1, "#ffeedd"]], "mix": 0.85, "gamma": 0.8}
NEUTRO = {"stops": [[0, "#0c0b0b"], [0.5, "#6d6460"], [1, "#e2dcd6"]], "mix": 0.9, "gamma": 0.9}
ROJO = {"stops": [[0, "#000000"], [0.45, "#6a0802"], [0.8, "#e0300c"], [1, "#ff8a50"]], "mix": 1.0, "gamma": 1.1}

FLASH_FIN = {"vignette": 0, "grain": 0.02, "bloom": 0, "soft": 0, "ca": 0, "cap": 1.0}

def plate(src, t_in, look=TUNG, s=(1.04, 1.07), x=(0, 0), y=(0, 0), gain=None, **kw):
    d = {"src": "src/" + src, "in": t_in, "look": look, "cam": {"s": list(s), "x": list(x), "y": list(y)}}
    if gain is not None:
        d.setdefault("fx", {})["gain"] = gain
    d.update(kw)
    return d

def scene(name, **kw):
    d = {"scene": name}; d.update(kw); return d

def ui(modo, **kw):
    d = scene("tg_ui", modo=modo, post=[{"type": "tg_lente", "pre": True, "r": kw.pop("lente", .6)}]); d.update(kw)
    d.setdefault("fx", {})["dof"] = {"strength": 1.4, "axis": "y", "focus": .5, "width": .35}
    return d

def latigo(d, amt=.14, ang=15, ca=0.0):
    d = dict(d); d["post"] = list(d.get("post", [])) + [{"type": "tg_latigo", "pre": True, "amt": amt, "ang": ang, "ca": ca}]
    return d

def pop(d, **kw):
    """Cuadro quemado: el mismo plano con ganancia por canal y acabado sin tope (llega a blanco)."""
    d = dict(d); d["post"] = list(d.get("post", [])) + [dict({"type": "tg_pop", "pre": True}, **kw)]
    d["finish"] = FLASH_FIN
    return d

def hicon(d, **kw):
    d = dict(d); d["post"] = list(d.get("post", [])) + [dict({"type": "tg_hicon", "pre": True}, **kw)]
    d["look"] = "none"
    return d

OJO = {"cx": .45, "cy": .47, "r_iris": .08, "x0": .18, "x1": .7, "hu": .13, "hl": .12}
ojo = lambda look=TUNG, gain=1.0, s=(1.0, 1.03), **kw: scene("tg_ojo", ojo=dict(OJO, **kw.pop("ojo", {})), look=look,
                                                            cam={"s": list(s), "x": [0, -.004]}, fx={"gain": gain}, **kw)

# ---------------------------------------------------------------- tabla de planos (cuadros medidos en el original)
oficina_ancho = lambda t, look=TUNG, **k: plate("oficina.mp4", t, look, s=(1.12, 1.12), y=(.02, .02), **k)
P = [
    (2,  hicon(plate("consola.mp4", 7.1, s=(1.15, 1.15), x=(-.05, -.05)), lente=True, lo=60, hi=200)),       # 0-1 negativo con borde de lente
    (5,  plate("oficina.mp4", 7.2, BW, s=(1.3, 1.3), x=(-.08, -.08))),                                 # 2-6 retrato B/N
    (4,  latigo(plate("consola.mp4", 7.2, TUNG, s=(1.2, 1.35), x=(.04, -.02), gain=1.1), amt=[.12, 0], ang=10)),  # 7-10 consola cálida con empuje
    (3,  plate("imprenta.mp4", 3.0, BW, s=(1.9, 1.9), x=(.1, .1), y=(.15, .15))),                        # 11-13 manos B/N macro
    (1,  ui("timeline")),                                                                              # 14 timeline
    (1,  latigo(ui("timeline"), .1, 0)),                                                               # 15 timeline barrido
    (4,  plate("consola.mp4", 2.0, TUNG, s=(1.25, 1.25), gain=.75)),                                   # 16-19 objeto en la mesa (osciloscopio)
    (1,  pop(plate("consola.mp4", 2.16, TUNG, s=(1.25, 1.25)))),                                       # 20 destello quemado
    (1,  plate("consola.mp4", 2.2, TUNG, s=(1.25, 1.25), gain=.75)),                                   # 21
    (1,  latigo(plate("consola.mp4", 2.24, TUNG, s=(1.25, 1.25), gain=.8), .18, 70)),                  # 22 barrido vertical
    (10, plate("manos_cheque.mp4", 1.0, TUNG, s=(1.1, 1.12), gain=.85, hold=2)),                       # 23-32 manos escribiendo
    (3,  ui("nodos", lente=.55)),                                                                     # 33-35 nodos
    (1,  latigo(ui("dock"), .12, 0)),                                                                  # 36 dock entra barrido
    (4,  ui("dock", cam={"s": [1.15, 1.15], "rx": [8, 8]})),                                          # 37-40 dock
    (1,  ui("nodos", seed=5, lente=.5)),                                                               # 41
    (2,  scene("tg_ui", modo="vectorscopio", fx={"dof": {"strength": 1.0, "axis": "x", "focus": .45, "width": .4}})),  # 42-43 vectorscopio
    (2,  plate("oficina.mp4", 1.0, TUNG, s=(1.8, 1.8), x=(.1, .1), y=(.1, .1), gain=.7)),               # 44-45 persona en el escritorio
    (3,  ui("nodos", seed=8, lente=.5)),                                                               # 46-48
    (1,  pop(scene("tg_reloj", look=TUNG))),                                                           # 49 destello
    (4,  scene("tg_reloj", look=TUNG, cam={"s": [1.0, 1.02]})),                                        # 50-53 reloj
    (1,  pop(oficina_ancho(.5))),                                                                      # 54 destello del cuarto
    (2,  oficina_ancho(.54, gain=.8)),                                                                 # 55-56 cuarto cálido
    (1,  oficina_ancho(.62, look=FRIO, gain=.9)),                                                      # 57 cuarto frío (1 cuadro)
    (2,  hicon(ojo(), blue=1.6)),                                                                      # 58-59 ojo en negativo
    (14, ojo(TUNG_OSC, 1.0, s=(1.0, 1.04))),                                                           # 60-73 ojo macro cálido
    (1,  pop(oficina_ancho(.9))),                                                                      # 74 destello + primera palabra
    (36, oficina_ancho(.94, gain=.72)),                                                                # 75-110 cuarto con palabras
    (6,  plate("exterior_bosque.mp4", 1.0, TUNG_OSC, s=(1.1, 1.1), gain=.6)),                          # 111-116 escritorio en el bosque, oscuro
    (20, oficina_ancho(2.4, gain=.85)),                                                                # 117-136 cuarto, sin texto
    (5,  oficina_ancho(4.2, gain=.8)),                                                                 # 137-141
    (7,  scene("tg_noche", seed=3)),                                                                   # 142-148 noche
    (14, plate("exterior_bosque.mp4", 3.3, EXT, s=(1.3, 1.36), x=(-.03, .02), gain=.9)),                           # 149-162 exterior árboles cámara en mano
    (1,  plate("exterior_lago.mp4", 4.0, EXT, s=(1.3, 1.3), gain=1.25)),                            # 163 sol entre árboles
    (2,  plate("exterior_lago.mp4", 4.1, EXT, s=(1.35, 1.35))),                                      # 164-165
    (1,  scene("tg_noche", seed=9, n=4)),                                                              # 166
    (11, scene("tg_noche", seed=11)),                                                                  # 167-177
    (11, plate("exterior_venados.mp4", .4, EXT, s=(1.15, 1.2))),                                      # 178-188 parque
    (3,  plate("exterior_edificio.mp4", 2.5, EXT, s=(1.2, 1.22))),                                     # 189-191
    (3,  plate("consola.mp4", 7.3, ROJO, s=(1.3, 1.3))),                                               # 192-194 cuarto rojo
    (3,  oficina_ancho(6.0, gain=.8)),                                                                 # 195-197
    (1,  pop(oficina_ancho(6.1))),                                                                     # 198 destello
    (2,  oficina_ancho(6.15, gain=.8)),                                                                # 199-200
    (2,  latigo(plate("consola.mp4", 7.5, TUNG, s=(1.3, 1.3)), .2, 20)),                               # 201-202 barrido
    (11, plate("oficina.mp4", 7.0, TUNG, s=(1.25, 1.28), x=(-.06, -.06), gain=.8, post=[{"type": "tg_latigo", "pre": True, "amt": .15, "ang": 20, "start": 0, "dur": 1}])),  # 203-213 cara
    (1,  hicon(plate("oficina.mp4", 7.45, s=(1.25, 1.25), x=(-.06, -.06)), blue=1.8)),                 # 214 negativo
    (3,  ui("rueda", vals=[0, 0, 0], lente=.5, cam={"s": [1.0, 1.04], "rz": [0, -2]})),               # 215-217 rueda
    (4,  ui("scopes", lente=.55, cam={"s": [1.1, 1.1], "rx": [10, 10]})),                             # 218-221 forma de onda
    (3,  ui("timeline", lente=.5, cam={"s": [1.3, 1.3], "x": [.1, .1], "rx": [12, 12]})),             # 222-224
    (1,  pop(ui("ruedas", sat=1.0), gain=[1.6, 1.6, 1.6], off=0, post=0)),                             # 225 ruedas saturadas
    (3,  ui("ruedas", lente=.55)),                                                                     # 226-228
    (2,  scene("tg_ui", modo="vectorscopio", seed=4)),                                                 # 229-230
    (3,  latigo(scene("tg_ui", modo="scopes"), .2, 30, .02)),                                          # 231-233 barrido con aberración
    (1,  ui("curva", lente=.5)),                                                                       # 234 curva
    (6,  ui("herramientas", lente=.6)),                                                                # 235-240 herramientas
    (2,  latigo(ui("herramientas"), .16, 35)),                                                         # 241-242
    (2,  ui("timeline", tc=True, lente=.5, cabezal=.5)),                                               # 243-244 timeline con tiempo
    (8,  scene("tg_ui", modo="celular", abrir=True, look=TUNG_OSC, fx={"gain": 1.1})),                 # 245-252 celular
    (1,  hicon(scene("tg_ui", modo="celular_lista"), blue=1.8)),                                       # 253 negativo
    (1,  latigo(scene("tg_ui", modo="celular_lista", look=TUNG_OSC), .25, 30, .025)),                  # 254 barrido con aberración
    (8,  scene("tg_ui", modo="celular_lista", look=TUNG_OSC, fx={"gain": 1.2})),                       # 255-262 lista que sube
    (8,  ojo(TUNG_OSC, 1.0, s=(1.03, 1.05))),                                                          # 263-270 ojo
    (2,  ojo(CLARO, 1.25, s=(1.25, 1.25), ojo={"reflejo": False, "iris_bgr": [50, 100, 140]})),        # 271-272 ojo claro frontal
    (3,  ojo(TUNG_OSC, 1.0, s=(1.25, 1.25), ojo={"reflejo": False}, post=[{"type": "tg_portada", "pre": True}])),  # 273-275 doble exposición
    (2,  ojo(NEUTRO, 1.1, s=(1.3, 1.3), ojo={"reflejo": False, "iris_bgr": [90, 90, 80]})),            # 276-277 ojo neutro
    (2,  plate("manos_cheque.mp4", 5.0, TUNG, s=(1.4, 1.4), gain=.9)),                                 # 278-279 manos
    (6,  ojo(AZUL, 1.0, s=(1.3, 1.32), ojo={"reflejo": False})),                                       # 280-285 ojo azul
    (1,  pop(plate("consola.mp4", 7.6, TUNG, s=(1.2, 1.2)))),                                          # 286 destello
    (10, plate("oficina.mp4", 7.3, TUNG, s=(1.2, 1.24), x=(-.06, -.04), gain=.8)),                     # 287-296 perfil
    (1,  plate("oficina.mp4", 7.7, TUNG, s=(1.2, 1.2), post=[{"type": "tg_velo", "pre": True}])),      # 297 velo claro
    (12, plate("oficina.mp4", 5.0, TUNG, s=(1.6, 1.62), x=(.12, .12), y=(.05, .05), gain=.9)),                                   # 298-309 persona en la consola
    (1,  {"src": "black"}),                                                                            # 310 negro
]

# ---------------------------------------------------------------- palabras: (cuadro de entrada, duración, palabra)
FRASE = [(74, 4, "¿Y"), (78, 3, "SI"), (81, 3, "HOY"), (84, 4, "POR"), (88, 5, "FIN"), (93, 5, "APRENDES"),
         (99, 3, "A"), (102, 5, "USAR"), (107, 4, "LA"), (111, 6, "IA?"),
         (137, 5, "LA"), (142, 3, "IA"), (145, 7, "TRABAJA"), (152, 8, "CONTIGO"), (160, 3, "SOLO"),
         (164, 2, "SI"), (167, 3, "TÚ"), (170, 7, "PRACTICAS"), (177, 5, "CADA"), (182, 7, "DÍA"),
         (190, 5, "EMPIEZA"), (195, 6, "HOY")]
PAL = {"type": "tg_palabra", "color": "#fe0300", "top": 0.0, "bottom": 0.992, "xscale": 0.37, "tracking": -0.05, "maxw": 0.985, "over_finish": True}

shots = []
for dur, sp in P:
    sp = dict(sp); sp["dur"] = dur; shots.append(sp)
assert sum(s["dur"] for s in shots) == 311, sum(s["dur"] for s in shots)

edl = {"w": WH[0], "h": WH[1], "fps": 25,
       "finish": {"vignette": 0.45, "grain": 0.045, "bloom": 0.12, "soft": 0.35, "ca": 0.0015, "cap": 0.92, "contrast": 1.55, "pivot": 8, "saturation": 0.86},
       "shots": shots,
       "gfx": [dict(PAL, w=w, start=f0, dur=d) for f0, d, w in FRASE]}
json.dump(edl, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), OUT), "w"), ensure_ascii=False, indent=1)
print(OUT + ":", len(shots), "planos,", sum(s["dur"] for s in shots), "cuadros,", len(FRASE), "palabras")
