"""«Lo que saben tus manos»: video-ensayo de cabeza parlante con cortes de apoyo filmados (gramática medida en DbDyLzSRqMI).

Una persona conversa en un estudio de luz cálida (cuatro encuadres del mismo rodaje) y cada idea se corta a una toma real de
manos trabajando, de 0.25 a 1.2 s. El subtítulo es de 1 a 3 palabras, chico, y cambia de lugar: a los lados de la cara, sobre el
pecho, sobre la toma, apilado junto al grabado, en cursiva en el remate y acumulado alrededor de la cara en el cierre.

  python3 ../../kit/material.py .             baja y corta los clips (Mixkit, licencia gratuita; no vienen en el repo)
  python3 build_edl.py --formato 16:9         -> edl_169.json (1920×1080)
  python3 build_edl.py --formato 9:16         -> edl_916.json (1080×1920)
  python3 build_edl.py                        -> edl.json     (1440×1080, el 4:3 de la referencia)
  python3 ../../kit/proedit.py edl_169.json --sheet hoja.jpg --every 12

Para hacer el tuyo: cambia GUION (la lista de planos del final) y los clips de material.json. Lo demás son las medidas del estilo.
"""
import json, os, argparse
_ap = argparse.ArgumentParser(); _ap.add_argument("--formato", choices=["4:3", "16:9", "9:16"], default="4:3")
FMT = _ap.parse_args().formato
W, H = {"4:3": (1440, 1080), "16:9": (1920, 1080), "9:16": (1080, 1920)}[FMT]
OUT = {"4:3": "edl.json", "16:9": "edl_169.json", "9:16": "edl_916.json"}[FMT]
V = FMT == "9:16"

def F(h, v):
    """Valor según formato: apaisado o vertical."""
    return v if V else h

BLANCO, OSCURO, ROJO = "#ffffff", "#141414", "#dc2d21"
SUB = 0.084                    # subtítulo: fracción del alto en apaisado; en vertical, de 1.15 × ancho ("adapta")
Y_CAB = F(.735, .655)          # alto del subtítulo sobre el pecho de quien habla

# ------------------------------------------------------------------ luz: una sola intención para todos los clips
def luz(exp=1.0, temp=.10, sat=.92, contraste=1.14, **kw):
    d = {"type": "cc_etalon", "pre": True, "exp": round(exp * 1.12, 3), "temp": temp, "sat": sat, "contraste": contraste, "pivote": .34,
         "negro": .012, "sombras": "#16383f", "luces": "#ffc98a", "fuerza": .22}
    d.update(kw)
    return d

ELLA = dict(exp=1.40, temp=.02, sat=.96, contraste=1.04, negro=.018, hombro=.62)      # el estudio viene oscuro: se abre sin quemar la piel

# ------------------------------------------------------------------ ayudas
def encuadre(fx, fy, s=1.0, cx=.5, cy=None, asp=16 / 9):
    """Cámara que pone el punto (fx, fy) del material (proporción asp) en (cx, cy) del cuadro con zoom s, sin orillas vacías."""
    cy = fy if cy is None else cy
    kx = max(1.0, asp / (W / H)) * s; ky = max(1.0, (W / H) / asp) * s
    lim = lambda v, k: max(-(k - 1) / 2, min((k - 1) / 2, v))
    return round(lim(cx - (.5 + (fx - .5) * kx), kx), 4), round(lim(cy - (.5 + (fy - .5) * ky), ky), 4)

def T(t, at=0, until=None, x=.5, y=Y_CAB, size=SUB, color=BLANCO, kind="black", **kw):
    d = {"t": t, "at": at, "x": x, "y": y, "size": size, "color": color, "kind": kind}
    if until is not None:
        d["until"] = until
    if color == OSCURO:
        d.setdefault("shadow", 0)
    d.update(kw)
    return d

def sec(*words, **kw):
    """Subtítulo que se reemplaza en el mismo lugar: (texto, cuadro), …; cada uno dura hasta que entra el siguiente."""
    return [T(w, f, words[j + 1][1] if j + 1 < len(words) else None, **kw) for j, (w, f) in enumerate(words)]

def toma(clip, dur, t, foco=(.5, .5), s=1.0, v=None, cy=None, cx=.5, foco1=None, items=(), lz=None, empuje=.018, asp=16 / 9, **kw):
    """Toma filmada. foco = punto del clip que manda en el encuadre; v = {foco, s, cy, cx} distintos en vertical;
    foco1 = punto que manda al final (la cámara acompaña a quien se mueve); empuje = cuánto crece por segundo (0.018 = 1.8 %/s:
    lo justo para que no esté quieta)."""
    o = dict(foco=foco, foco1=foco1, s=s, cy=cy, cx=cx)
    if V and v:
        o.update(v)
    s0, s1 = o["s"], o["s"] * (1 + empuje * dur / 24)
    x0, y0 = encuadre(*o["foco"], s0, o["cx"], o["cy"], asp); x1, y1 = encuadre(*(o["foco1"] or o["foco"]), s1, o["cx"], o["cy"], asp)
    d = {"src": f"src/{clip}" + ("" if "." in clip else ".mp4"), "in": t, "dur": dur, "look": "none", "post": [lz or luz()],
         "cam": {"s": [round(s0, 4), round(s1, 4)], "x": [x0, x1], "y": [y0, y1]}}
    if items:
        d["gfx"] = [{"type": "cc_texto", "start": 0, "items": list(items)}]
    d.update(kw)
    return d

# los cuatro encuadres de quien habla: dónde está la cara en cada clip, a qué alto queda y qué vaso blanco se apaga ("ventanas")
def cerca(dur, t, items=(), s=1.14, foco=(.60, .25), fin=None, **kw):
    return toma("ella_cerca", dur, t, foco, s, dict(s=1.0, cy=None), cy=.30, foco1=fin, items=items, lz=luz(**ELLA), **kw)
def mesa(dur, t, items=(), s=1.62, foco=(.545, .39), cy=.40, sv=1.28, fv=None, fin=None, vaso=None, **kw):
    vaso = F([[.5, 1.0, .16, .22, .55]], vaso or [[.5, .92, .36, .15, .45]])
    return toma("ella_mesa", dur, t, foco, s, dict(foco=fv or foco, s=sv, cy=.36), cy=cy, foco1=fin, items=items, lz=luz(**ELLA, ventanas=vaso), **kw)
def media(dur, t, items=(), s=1.30, **kw):
    vaso = F([[.5, 1.0, .16, .22, .55]], [[.47, .97, .34, .13, .5]])
    return toma("ella_media", dur, t, (.575, .35), s, dict(foco=(.565, .34), s=s * .82, cy=.33), cy=.39, items=items, lz=luz(**ELLA, ventanas=vaso), **kw)
def perfil(dur, t, items=(), s=1.0, **kw):
    return toma("ella_perfil", dur, t, (.44, .42), s, dict(foco=(.36, .42), s=1.0), items=items, lz=luz(1.36, .0, .95, 1.10), **kw)

IZQ, DER = F(.19, .19), F(.82, .80)      # palabras a los lados de la cara
YL = F(.43, .515)
OFICIO = dict(sat=.86, contraste=1.26, negro=.03)      # tomas de taller: menos color, sombra más honda
def barro(exp, x, y, **kw):
    """El torno viene parejo y gris: se calienta y se deja caer la luz alrededor de las manos."""
    return luz(exp, .20, .9, 1.34, negro=.045, tinte=.06, cae=[x, y, .50, .80], **kw)
GRAB = "grabado_taller_hd.jpg"
ASP_CARAV = 1.2876
XG = {"16:9": .655, "9:16": .07, "4:3": .13}[FMT]          # orilla izquierda del rótulo junto al grabado
PREGUNTA = [T("¿Qué", 0, x=F(.21, .17), y=F(.24, .17)), T("quieres", 7, x=F(.80, .78), y=F(.24, .17)),
            T("que", 16, x=F(.19, .14), y=F(.47, .46)), T("aprendan", 21, x=F(.82, .77), y=F(.47, .515))]

# ------------------------------------------------------------------ GUION: un renglón por plano
GUION = [
    # gancho
    cerca(20, 1.18, [T("Tus", 0, x=IZQ, y=YL), T("manos", 0, x=F(.83, .76), y=YL)], s=1.10, foco=(.585, .25), fin=(.64, .25)),
    toma("masa", 10, .4, (.45, .5), 1.0, items=[T("saben")], lz=luz(1.22, .14, contraste=1.25, cae=[.45, .55, .55, .75])),
    toma("guitarra", 11, .9, (.62, .55), 1.05, dict(foco=(.60, .55), s=1.05), items=[T("algo", x=F(.36, .5), y=F(.30, .26))], lz=luz(1.3, .06)),
    media(10, .50, [T("que tú")]),
    media(11, .50 + 10 / 24, [T("no puedes")], s=1.50),
    media(16, .50 + 21 / 24, [T("explicar.", size=F(.135, .14), y=F(.745, .69))], s=1.86),
    # ráfaga: seis oficios en un segundo y medio, sin una palabra
    toma("piano", 6, .6, (.6, .5), 1.0, dict(foco=(.62, .5)), lz=luz(1.1, .0)),
    toma("cuchillo", 6, .5, (.55, .5), 1.25, dict(foco=(.6, .5), s=1.1), lz=luz(.86, .20, .55, 1.3, negro=.03, cae=[.55, .5, .45, .8])),
    toma("vidrio", 6, .5, (.55, .5), 1.0, dict(foco=(.60, .5)), lz=luz(.62, .10, .9, 1.35, negro=.03, cae=[.52, .5, .5, .75])),
    toma("dibujo", 6, .4, (.45, .55), 1.1, dict(foco=(.36, .55)), lz=luz(.74, .24, .8, 1.3, negro=.04, cae=[.45, .5, .5, .8])),
    toma("mano_moto", 6, .5, (.45, .5), 1.0, dict(foco=(.45, .5)), lz=luz(1.25, -.02)),
    toma("cafe", 7, .4, (.55, .5), 1.0, dict(foco=(.52, .5)), lz=luz(.76, .14, .8, 1.25, negro=.03, cae=[.52, .5, .5, .7])),
    # la prueba
    mesa(24, .40, [T("Haz", 0, x=IZQ, y=YL), T("la prueba:", 6, x=F(.82, .765), y=YL)]),
    toma("nudo", 15, .5, (.55, .42), 1.0, dict(foco=(.53, .42)), items=[T("explícame")], lz=luz(.80, .22, .85, 1.3, negro=.04, cae=[.52, .45, .48, .85])),
    toma("nudo", 14, 4.6, (.55, .44), 1.75, dict(foco=(.55, .44), s=1.5), cy=.45, items=[T("un nudo")], lz=luz(.80, .22, .85, 1.3, negro=.04, cae=[.5, .45, .5, .8])),
    mesa(33, 2.50, [T("sin mover", 0, None, x=F(.17, .5), y=F(YL, .60)), T("las manos.", 13, x=F(.83, .5), y=F(YL, .655))], s=1.16, foco=(.555, .38), cy=.38, sv=1.0, vaso=[[.55, .85, .32, .22, .42]]),
    cerca(17, .02, [T("¿Ves?", 3)], foco=(.475, .30), fin=(.485, .30)),
    # el nombre: el grabado de cerca, y luego sobre papel con la palabra en rojo
    toma(GRAB, 12, 0, (.90, .47), 2.4, dict(foco=(.905, .47), s=2.0, cy=.42), cy=.46, asp=1.338, items=[T("Se llama", y=F(.74, .655))], lz=luz(.72, .16, .8, 1.3, negro=.03, cae=[.5, .5, .5, .8])),
    toma(GRAB, 12, 0, (.57, .56), 2.1, dict(foco=(.575, .55), s=1.9, cy=.45), cy=.5, asp=1.338, items=[T("memoria", y=F(.74, .655))], lz=luz(.72, .16, .8, 1.3, negro=.03, cae=[.5, .5, .5, .8])),
    {"scene": "cc_papel", "dur": 28, "look": "none", "papel": "#d9d3c8", "arruga": .35, "cam_s": [1.0, 1.02],
     "capas": [{"img": "src/" + GRAB, "crop": [.025, .03, .972, .905], "box": F([.335, .5, .755, None], [.5, .36, .90, None]) if FMT != "4:3" else [.5, .39, .74, None], "sombra": .30}],
     "gfx": [{"type": "cc_texto", "start": 0, "items": [
         T("memoria", 0, x=XG, y=F(.46, .60) if FMT != "4:3" else .845, color=OSCURO, anchor="l"),
         T("procedimental.", 3, x=XG, y=F(.555, .655) if FMT != "4:3" else .935, size=F(.080, .098), color=ROJO, shadow=0, anchor="l")]}]},
    # tres oficios
    toma("panadero", 18, .3, (.52, .35), 1.0, dict(foco=(.55, .4)), items=[T("La del panadero")], lz=luz(1.45, .16, negro=.03)),
    toma("masa_golpe", 18, .45, (.6, .5), 1.05, dict(foco=(.68, .5)), items=[T("que ya no mide.", x=F(.29, .5), y=F(.74, .70))], lz=luz(1.2, .16, contraste=1.25, cae=[.6, .55, .5, .75])),
    toma("mecanico", 17, .4, (.5, .5), 1.0, dict(foco=(.45, .5)), items=[T("La del mecánico", y=F(.5, .5))], lz=luz(1.5, .0)),
    toma("mano_moto2", 8, .3, (.5, .5), 1.1, dict(foco=(.48, .5)), items=[T("que oye", y=F(.5, .5))], lz=luz(1.3, .0)),
    toma("faro", 15, .45, (.42, .5), 1.0, dict(foco=(.41, .5)), items=[T("la falla.", x=F(.80, .5), y=F(.20, .20))], lz=luz(.92, .10, .85, 1.25)),
    toma("pintura_musicos_caravaggio.jpg", 8, 0, (.29, .62), 1.9, dict(foco=(.25, .62), s=1.5, cy=.48), cy=.48, asp=ASP_CARAV, items=[T("La de quien toca")], lz=luz(.95, .06, .95, 1.1)),
    toma("piano_cerca", 11, .4, (.5, .4), 1.0, items=[T("La de quien toca")], lz=luz(1.05, .0)),
    toma("bateria", 18, .1, (.42, .45), 1.0, dict(foco=(.36, .45)), items=[T("sin mirar.", x=F(.62, .5), y=F(.24, .30))], lz=luz(1.3, .05)),
    # el giro
    perfil(26, .9, [T("Y eso", 0, 9, x=F(.72, .5), y=F(.26, Y_CAB)), T("no se aprende", 9, x=F(.72, .5), y=F(.26, Y_CAB))]),
    toma("celular", 17, .3, (.52, .5), 1.0, dict(foco=(.55, .5)), items=[T("mirando.", x=F(.80, .5), y=F(.80, .74))], lz=luz(1.05, .06)),
    # la escalera: mal, menos mal, sola
    toma("barro_mal", 12, .5, (.60, .42), 1.0, dict(foco=(.57, .45)), items=[T("Primero", x=F(.30, .5), y=F(.36, .66))], lz=barro(1.22, .58, .4)),
    toma("barro_lucha", 17, .7, (.56, .45), 1.25, dict(foco=(.56, .45), s=1.1), items=[T("sale mal.")], lz=barro(.96, .55, .45)),
    toma("taller_barro", 10, 1.0, (.50, .5), 1.0, dict(foco=(.50, .5)), items=[T("Luego,")], lz=luz(1.05, .16, .85, 1.25, negro=.03)),
    toma("barro_abre", 14, .7, (.60, .55), 1.1, dict(foco=(.60, .55), s=1.05), items=[T("menos mal.", x=F(.25, .5))], lz=barro(1.0, .52, .5)),
    toma("barro_cilindro", 15, .4, (.54, .5), 1.0, dict(foco=(.54, .5)), items=[T("Y un día", y=F(.5, .5))], lz=barro(.86, .52, .5)),
    toma("cuello_vasija", 38, .9, (.55, .45), 1.12, dict(foco=(.57, .45), s=1.0), items=[
        T("sale", 0, x=F(.22, .27), y=F(.60, .575)), T("sola.", 10, x=F(.29, .5), y=F(.79, .67), size=F(.34, .36), kind="script", shadow=.02)], lz=barro(.86, .58, .42)),
    # cierre: la pregunta se queda alrededor de la cara; un corte a manos y regreso para la última
    mesa(21, 5.0, PREGUNTA[:3], s=1.30, foco=(.612, .43), fin=(.632, .435), cy=.42, sv=1.04, vaso=[[.40, .85, .42, .26, .40]]),
    toma("guitarra", 13, .15, (.60, .55), 1.35, dict(foco=(.525, .55), s=1.05), items=[T("aprendan")], lz=luz(1.3, .06)),
    mesa(37, 5.0 + 34 / 24, [dict(q, at=0) for q in PREGUNTA] + [T("tus manos?", 0, y=F(.755, .665), size=F(.115, .125))],
         s=1.52, foco=(.650, .44), fin=(.685, .45), cy=.42, sv=1.20, vaso=[[.40, .87, .46, .27, .38]]),
]

shots = GUION
for sh in shots:
    for g in sh.get("gfx", []):
        g["shadow_a"] = .34                 # sombra apenas: que no se vea en la ropa negra
        if FMT != "4:3":
            g["adapta"] = True

edl = {"w": W, "h": H, "fps": 24,
       "finish": {"vignette": .22, "grain": .022, "bloom": .10, "soft": 0, "ca": 0, "cap": 1.0, "scanlines": 0, "saturation": 1.0, "contrast": 1.0},
       "shots": shots, "captions": [], "gfx": []}
json.dump(edl, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), OUT), "w"), ensure_ascii=False, indent=1)
n = sum(s["dur"] for s in shots)
print(OUT, "cuadros:", n, f"({n / 24:.1f} s)", "planos:", len(shots), f"({len(shots) / (n / 24):.2f} por segundo)")
if __name__ == "__main__" and os.environ.get("TIEMPOS"):
    g = 0
    for s in shots:
        print(f"{g / 24:6.2f}  {s['dur']:3d}  {s.get('src', s.get('scene'))[4:]:22s} ", " / ".join(i["t"] for gx in s.get("gfx", []) for i in gx.get("items", [])))
        g += s["dur"]
