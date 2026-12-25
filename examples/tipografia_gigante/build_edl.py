"""«La que sí salió» (14.6 s, 351 cuadros a 24 fps): una noche de grabación contada con el montaje del reel DcGS94iz3xD,
ráfaga de detalles en tungsteno + una palabra roja gigante por golpe, con toma filmada y texto propio.

  python3 ../../kit/material.py .              # una vez: baja los clips de Mixkit (no se pueden repartir sueltos)
  python3 build_edl.py --formato 16:9  -> edl_169.json (1920x1080)   |   --formato 9:16 -> edl_916.json (1080x1920)
  python3 build_edl.py                 -> edl.json (3:2, 1620x1080, la proporción del reel)
Frase: «Nadie va a oír las cien tomas que tiraste. / Solo van a oír la que sí salió. / Otra vez.»
"""
import json, os, argparse
_ap = argparse.ArgumentParser(); _ap.add_argument("--formato", choices=["3:2", "16:9", "9:16"], default="3:2")
FMT = _ap.parse_args().formato
WH = {"3:2": (1620, 1080), "16:9": (1920, 1080), "9:16": (1080, 1920)}[FMT]
OUT = {"3:2": "edl.json", "16:9": "edl_169.json", "9:16": "edl_916.json"}[FMT]
V = FMT == "9:16"

# ---------------------------------------------------------------- una sola luz: tungsteno para el cuarto, verde apagado para la cabina
TUNG = {"stops": [[0, "#040100"], [0.28, "#3d1305"], [0.6, "#b04c18"], [0.85, "#e8934a"], [1, "#ffdcae"]], "mix": 0.5, "gamma": 0.8}
CABINA = {"stops": [[0, "#040504"], [0.4, "#33362c"], [0.75, "#a39a7c"], [1, "#efe4c8"]], "mix": 0.45, "gamma": 1.0}
OJO_CAL = {"stops": [[0, "#030000"], [0.4, "#3a0f04"], [0.75, "#a8481c"], [1, "#ffc98e"]], "mix": 0.82, "gamma": 0.7}
OJO_AZUL = {"stops": [[0, "#010409"], [0.45, "#173a66"], [0.8, "#5f93cc"], [1, "#d6e6fb"]], "mix": 0.9, "gamma": 0.7}
BW = {"stops": [[0, "#070706"], [0.45, "#7d7973"], [0.8, "#dcd7cd"], [1, "#f6f2e8"]], "mix": 1.0, "gamma": 1.2}
FLASH = {"vignette": 0, "grain": 0.02, "bloom": 0, "soft": 0, "ca": 0, "cap": 1.0}

def t(src, ini, look=TUNG, s=(1.03, 1.06), x=0, y=0, gain=None, v=None, **kw):
    """Toma. En vertical, «v» cambia lo que haga falta: otro clip filmado en vertical, otro encuadre (x es fracción del ancho)."""
    d = dict(src=src, ini=ini, s=s, x=x, y=y)
    if V and v: d.update(v)
    if not isinstance(d["s"], (list, tuple)): d["s"] = (d["s"], d["s"])
    o = {"src": f"src/{d['src']}.mp4", "in": d["ini"], "look": look, "cam": {"s": list(d["s"]), "x": d["x"], "y": d["y"]}}
    if gain: o["fx"] = {"gain": gain}
    o.update(kw); return o

def con(d, **p):
    d = dict(d); d["post"] = d.get("post", []) + [dict(p, pre=True)]; return d
def latigo(d, amt=.14, ang=12, ca=0.0, dur=1): return con(d, type="tg_latigo", amt=amt, ang=ang, ca=ca, start=0, dur=dur)
def lente(d, r=.86, soft=.34): return con(d, type="tg_lente", r=r, soft=soft)
def pop(d):
    d = con(d, type="tg_pop", gain=[2.6, 4.2, 6.0], off=14); d["finish"] = FLASH; return d
def hicon(d, **k):
    d = con(d, type="tg_hicon", **dict(dict(lo=45, hi=170, blue=1.5), **k)); d["look"] = "none"; return d

ancho = lambda i, **k: t("ancho", i, s=k.pop("s", 1.02), v=dict(src="ancho_v", ini=max(0, i * .6), s=1.02), **k)
def ojo(i, look, s, ex, ey, gain=None):
    """Ojo en macro llevado al centro: (ex, ey) = dónde está el ojo en la toma; en vertical la toma mide 3.16 anchos de cuadro."""
    if V: s = (s[0] * .8, s[1] * .8)
    lim = (s[0] - 1) / 2; y = max(-lim, min(lim, -(ey - .5) * s[0]))
    return lente(t("ojo", i, look, s=s, x=round((.47 if not V else .5) - .5 - (ex - .5) * s[0] * (3.16 if V else 1), 3), y=round(y, 3), gain=gain), r=1.12, soft=.85)

P = [
    # ------------------------------------------------ 1. ráfaga: la noche empieza (0–69)
    (9,  t("ritual", .55, s=(1.12, 1.18), y=.06, gain=1.75, v=dict(s=(1.06, 1.1), x=.02, y=.02))),
    (6,  t("platos", .96, s=(1.1, 1.12))),
    (3,  t("pedal", 1.1, s=1.15, gain=1.5, v=dict(x=-.5))),
    (6,  latigo(t("mesa", 1.7, CABINA, s=(1.25, 1.3), x=.08, gain=1.25, v=dict(x=.55)), .12, 0)),
    (5,  t("mano", .42, s=(1.05, 1.16), v=dict(src="golpe_v", ini=.3, s=(1.05, 1.16)))),
    (4,  t("tarola", .66, BW, s=1.35, x=-.12, y=.06, v=dict(x=-.45))),
    (7,  lente(t("pantalla", 1.0, CABINA, s=(2.0, 2.08), x=.42, y=-.02, v=dict(x=1.25, s=(1.5, 1.56))))),
    (6,  t("lentes", .6, CABINA, s=(1.15, 1.18), x=-.04, y=.06, gain=1.5, v=dict(x=-.12))),
    (4,  latigo(t("platos", 3.7, s=1.15), .1, 30)),
    (4,  t("cristal", .5, s=1.02, v=dict(x=.42, s=1.0))),
    (2,  hicon(ojo(2.95, TUNG, (1.5, 1.5), .36, .61), lo=60, hi=210)),
    (13, ojo(3.0, OJO_CAL, (1.5, 1.58), .375, .61, 1.05)),
    # ------------------------------------------------ 2. «Nadie va a oír las cien tomas que tiraste» (69–119)
    (1,  pop(ancho(.4))),
    (9,  ancho(.45)),
    (8,  ancho(2.2)),
    (9,  ancho(3.4) if not V else t("cristal", 2.6, v=dict(x=.4, s=1.0))),
    (9,  ancho(5.6)),
    (4,  t("sena", 1.6, CABINA, s=1.06, gain=1.5, v=dict(x=-.8))),
    (10, t("lentes", 2.3, CABINA, s=(1.1, 1.12), y=.05, gain=1.35) if not V else t("golpe_v", 3.0, s=(1.03, 1.06), gain=1.25)),
    # ------------------------------------------------ 3. respiro sin texto: el mismo cuarto, visto desde afuera (119–143)
    (10, t("cristal", 1.4, s=1.02, v=dict(x=.42, s=1.0))),
    (7,  ancho(7.4)),
    (7,  t("cristal", 3.6, s=1.02, v=dict(x=.36, s=1.0))),
    # ------------------------------------------------ 4. «Solo van a oír la que sí salió» (143–196)
    (1,  pop(t("contraluz", .5, s=1.04, v=dict(src="contraluz_v", ini=.4)))),
    (13, t("contraluz", .55, s=1.04, v=dict(src="contraluz_v", ini=.45, s=1.03))),
    (9,  t("frente", .45, s=1.04, v=dict(src="frente_v", ini=.6, s=1.03))),
    (8,  t("contraluz", 2.2, s=1.08, v=dict(src="contraluz_v", ini=2.4, s=1.04))),
    (10, t("frente", 4.15, s=1.06, v=dict(src="frente_v", ini=3.7, s=1.03))),
    (12, t("contraluz", 5.2, s=(1.04, 1.06), v=dict(src="contraluz_v", ini=4.9, s=1.04))),
    # ------------------------------------------------ 5. ráfaga: la toma buena (196–282)
    (2,  latigo(t("retrato", 4.3, s=1.1, v=dict(src="retrato_v", ini=3.2)), .18, 15, dur=2)),
    (11, t("retrato", .9, s=(1.12, 1.16), x=-.03, y=.04, v=dict(src="retrato_v", ini=.7, s=(1.05, 1.09)))),
    (1,  hicon(t("retrato", 1.4, s=1.16, x=-.03, y=.04, v=dict(src="retrato_v", ini=1.2, s=1.09)))),
    (6,  t("tarola", .55, s=(1.12, 1.15), v=dict(x=-.35))),
    (4,  t("mano", 1.5, s=1.06, v=dict(src="golpe_v", ini=2.0))),
    (5,  lente(t("perillas", 2.6, CABINA, s=(1.5, 1.55), x=.3, y=-.02, gain=1.2, v=dict(x=1.2)))),
    (4,  t("pedal", 2.0, s=1.2, gain=1.5, v=dict(x=-.5))),
    (4,  t("tarola", 1.12, BW, s=1.35, x=-.12, y=.06, v=dict(x=-.45))),
    (7,  t("platos", 4.7, s=(1.06, 1.1))),
    (3,  latigo(lente(t("pantalla", 3.0, CABINA, s=2.3, x=.5, y=.1, v=dict(x=1.35, s=1.7))), .16, 25, .015)),
    (5,  lente(t("pantalla", 3.1, CABINA, s=(2.3, 2.36), x=.5, y=.1, v=dict(x=1.35, s=(1.7, 1.75))))),
    (7,  t("mano", 4.65, s=(1.05, 1.1), v=dict(src="golpe_v", ini=5.0, s=(1.03, 1.08)))),
    (6,  t("lentes", 4.6, CABINA, s=1.12, y=.05, gain=1.4, v=dict(x=-.2))),
    (9,  ojo(3.35, OJO_CAL, (1.55, 1.62), .42, .6, 1.05)),
    (2,  ojo(3.8, TUNG, (1.75, 1.75), .455, .59, 1.0)),
    (8,  ojo(3.9, OJO_AZUL, (1.75, 1.82), .465, .59, .85)),
    (2,  hicon(t("frente", 3.3, s=1.06, v=dict(src="frente_v", ini=1.7, s=1.03)))),
    # ------------------------------------------------ 6. «Otra vez» y se queda tocando (282–351)
    (1,  pop(t("frente", 3.35, s=1.06, v=dict(src="frente_v", ini=1.75, s=1.03)))),
    (12, t("frente", 3.4, s=1.06, v=dict(src="frente_v", ini=1.8, s=1.03))),
    (14, t("contraluz", 6.9, s=1.04, v=dict(src="contraluz_v", ini=2.5, s=1.04))),
    (40, t("ancho", 4.2, s=(1.02, 1.07), gain=1.1 if not V else 1.45, v=dict(src="frente_v", ini=4.4, s=(1.02, 1.07)), tout={"type": "fadeout", "frames": 9, "to": 1.0})),
    (2,  {"src": "black"}),
]

# ---------------------------------------------------------------- palabras: (cuadro de entrada, duración, palabra)
FRASE = [(69, 6, "NADIE"), (75, 3, "VA"), (78, 3, "A"), (81, 6, "OÍR"), (87, 4, "LAS"), (91, 6, "CIEN"), (97, 7, "TOMAS"),
         (105, 4, "QUE"), (109, 10, "TIRASTE"),
         (143, 6, "SOLO"), (149, 4, "VAN"), (153, 3, "A"), (156, 6, "OÍR"), (163, 4, "LA"), (167, 4, "QUE"), (171, 8, "SÍ"), (180, 14, "SALIÓ"),
         (282, 9, "OTRA"), (292, 14, "VEZ")]
PAL = {"type": "tg_palabra", "color": "#fe0300", "top": 0.0, "bottom": 0.992, "xscale": 0.37, "tracking": -0.05, "maxw": 0.985, "over_finish": True}

AIRE = {"top": .045, "bottom": .95}      # en vertical las cortas con tilde o a todo el ancho rozan la orilla: 8 % menos
shots = [dict(sp, dur=dur) for dur, sp in P]
total = sum(s["dur"] for s in shots)
edl = {"w": WH[0], "h": WH[1], "fps": 24,
       "finish": {"vignette": 0.38, "grain": 0.045, "bloom": 0.14, "soft": 0.25, "ca": 0.0012, "cap": 0.95, "contrast": 1.2, "pivot": 40, "saturation": 1.05},
       "shots": shots, "gfx": [dict(PAL, w=w, start=f0, dur=d, **(AIRE if V and w in ("OÍR", "SÍ", "VEZ") else {})) for f0, d, w in FRASE]}
json.dump(edl, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), OUT), "w"), ensure_ascii=False, indent=1)
ac = 0; marcas = []
for s in shots: marcas.append(ac); ac += s["dur"]
print(OUT + ":", len(shots), "planos,", total, "cuadros,", len(FRASE), "palabras; bloques en", marcas)
