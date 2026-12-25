"""«Tu cabeza cambia de canal»: video-ensayo de cabeza parlante con texto lateral y TV antigua (gramática medida en Dfa75PJgdta).

Una persona en un estudio oscuro (tres encuadres del mismo rodaje), palabras grandes gris translúcido en el espacio libre, bloque
blanco a dos tamaños, cortes a tomas filmadas de noche con destello, plano cercano con subtítulo chico, una tele de consola que
cambia de canal mientras la persona habla delante y, al final, la tele que se apaga.

  python3 ../../kit/material.py .              baja y corta los clips (Mixkit, licencia gratuita) y arma src/set_tele.png
  python3 build_edl.py                         -> edl.json            (16:9)
  python3 build_edl.py --formato 9:16          -> edl_916.json        (vertical)
  python3 build_edl.py --ailab                 -> edl_ailab_9x16.json (vertical, versión AI Lab School: Montserrat, naranja, llamado)
  python3 build_edl.py --ailab --formato 16:9  -> edl_ailab_169.json
  (agrega --previa para la mitad de resolución; TIEMPOS=1 imprime el guion con sus segundos)

El formato solo cambia la tabla de medidas L; la marca solo cambia fuente, color de acento y llamado final.
"""
import json, os, sys
AILAB, PREVIA = "--ailab" in sys.argv, "--previa" in sys.argv
FORMATO = sys.argv[sys.argv.index("--formato") + 1] if "--formato" in sys.argv else ("9:16" if AILAB else "16:9")
assert FORMATO in ("16:9", "9:16"), FORMATO
VERT = FORMATO == "9:16"
NARANJA = "#ff7a1a"
FUENTE = "Montserrat" if AILAB else None            # None = Inter (la más cercana a la grotesca apretada del original)
KIND = "montserrat" if AILAB else "bold"
OUT = {(False, False): "edl.json", (False, True): "edl_916.json", (True, True): "edl_ailab_9x16.json", (True, False): "edl_ailab_169.json"}[(AILAB, VERT)]

if not VERT:
    W, H = 1920, 1080
    L = dict(                                       # fracción del cuadro
        lat=dict(x=.566, y=.255, size=.128), lat2=dict(x=.215, y=.40, size=.124),
        blo=dict(x=.215, y_ch=.345, y_gr=.44, s_ch=.078, s_gr=.152),
        abre=dict(s=1.22, fx=.40, fy=.42, cx=.31, cy=.47),                      # encuadre del plano general
        set_a=dict(box=[.738, .5, 1.0]), set_b=dict(box=[.800, .5, 1.0]),
        funde=dict(izq=.52), piensa=dict(s=1.62, fx=.415, fy=.42, cx=.27, cy=.45), lat3=dict(x=.655, y=.275, size=.135),
        sub=dict(y=.80, size=.054), sub_tv=dict(x=.262, y=.300, size=.060), sub_cerca=dict(y=.80, size=.092),
        cerca=dict(s=1.0, fx=.52, fy=.42, cx=.5, cy=.42), final=dict(s=1.14, fx=.49, fy=.42, cx=.5, cy=.45),
        tv=[.262, .585, .235], pivote=[.262, .56], per=dict(box=[.700, .5, 1.0]))
else:
    W, H = 1080, 1920
    L = dict(                                       # en vertical el «lateral» sube al tercio alto, sobre la pared libre
        lat=dict(x=.5, y=.150, size=.060, alpha=.85), lat2=dict(x=.5, y=.185, size=.062),
        blo=dict(x=.5, y_ch=.150, y_gr=.200, s_ch=.034, s_gr=.074),
        abre=dict(s=1.0, fx=.42, fy=.5, cx=.5, cy=.5),
        set_a=dict(box=[.24, .690, .75]), set_b=dict(box=[.45, .690, .75]),
        funde=dict(arr=.085), piensa=dict(s=1.30, fx=.43, fy=.46, cx=.5, cy=.56), lat3=dict(x=.5, y=.165, size=.066, alpha=.85),
        sub=dict(y=.71, size=.034), sub_tv=dict(x=.5, y=.158, size=.036), sub_cerca=dict(y=.735, size=.052),
        cerca=dict(s=1.0, fx=.515, fy=.5, cx=.5, cy=.5), final=dict(s=1.02, fx=.50, fy=.5, cx=.5, cy=.5),
        tv=[.5, .315, .50], pivote=[.5, .30], per=dict(box=[.44, .755, .60]))
if AILAB:                                           # Montserrat es más ancha que Inter
    for k in ("lat", "lat2", "lat3"): L[k]["size"] *= .86
    L["blo"]["s_gr"] *= .86; L["blo"]["s_ch"] *= .9; L["sub_cerca"]["size"] *= .88

# ------------------------------------------------------------------ luz: dos mundos, el estudio tibio y la noche fría
def luz(exp=1.0, temp=.0, sat=.9, contraste=1.10, **kw):
    d = {"type": "cc_etalon", "pre": True, "exp": exp, "temp": temp, "sat": sat, "contraste": contraste, "pivote": .32, "negro": .012,
         "sombras": "#12303c", "luces": "#ffc890", "fuerza": .16}
    d.update(kw); return d
def noche(exp, sat=.55, temp=-.16, contraste=1.18, **kw):
    return luz(exp, temp, sat, contraste, sombras="#0f2c44", luces="#cfe0ee", fuerza=.30, **kw)

def cama(x, y, exp=1.42, v=None):
    """El cuarto de noche: casi sin color, sombra honda y luz solo alrededor de la cara (x, y en apaisado; v en vertical)."""
    x, y = v if VERT and v else (x, y)
    return noche(exp, .42, -.10, 1.50, negro=.05, hombro=.46, cae=[x, y, .62 if VERT else .44, .88])

shots, gfx, guion = [], [], []
t0 = 0                                              # cuadro global donde empieza el plano que se está agregando
def add(d):
    global t0
    d.setdefault("look", "none"); shots.append(d); t0 += d["dur"]

def encuadre(s, fx, fy, cx, cy, asp=16 / 9):
    kx, ky = max(1.0, asp / (W / H)) * s, max(1.0, (W / H) / asp) * s
    lim = lambda v, k: max(-(k - 1) / 2, min((k - 1) / 2, v))
    return round(lim(cx - (.5 + (fx - .5) * kx), kx), 4), round(lim(cy - (.5 + (fy - .5) * ky), ky), 4)

def toma(src, dur, t_in, foco=(.5, .5), s=1.0, lz=None, fv=None, sv=None, empuje=.03, destello=0, cx=.5, cy=None, **kw):
    """Toma filmada a cuadro lleno. foco = punto del clip que manda (fv en vertical); destello = fuerza del golpe de luz en el corte."""
    fx, fy = (fv or foco) if VERT else foco; s0 = (sv or 1.0) if VERT else s; s1 = s0 * (1 + empuje * dur / 24)
    a, b = encuadre(s0, fx, fy, cx, fy if cy is None else cy), encuadre(s1, fx, fy, cx, fy if cy is None else cy)
    d = {"src": f"src/{src}.mp4", "in": t_in, "dur": dur, "cam": {"s": [round(s0, 4), round(s1, 4)], "x": [a[0], b[0]], "y": [a[1], b[1]]}, "post": [lz or noche(1.6)]}
    if destello:
        d["post"].append({"type": "tl_destello", "start": 0, "dur": 2, "pre": True, "fuerza": destello})
    d.update(kw); add(d)

def en_set(dur, t_in, lay, funde, lz, src="el_habla", **kw):
    """Persona en el estudio, corrida a un lado y con la pared abierta para el texto."""
    add({"scene": "tl_set", "src": f"src/{src}.mp4", "in": t_in, "dur": dur, "funde": funde, "pared": "#0d0f14", "luz": .5, "empuje": [1.0, 1 + .02 * dur / 24], "post": [lz], **lay, **kw})

def lateral(palabras, fin, lay, cola=None):
    """palabras = [(texto, cuadro global)]; cada una sustituye a la anterior en el mismo sitio."""
    st = palabras[0][1]
    items = [{"t": w, "at": f - st, "until": (palabras[j + 1][1] if j + 1 < len(palabras) else fin) - st} for j, (w, f) in enumerate(palabras)]
    if cola:
        items[-1]["cola"] = cola
    g = {"type": "tl_lateral", "start": st, "dur": fin - st + (cola[0] if cola else 0), "items": items, "alpha": .62, **lay}
    if FUENTE:
        g.update(fuente=FUENTE, tracking=-0.03, peso=700)
    gfx.append(g); guion.extend((f, w) for w, f in palabras)

def sub(palabras, fin, lay):
    """Subtítulo blanco de 1–3 palabras; cruza cortes. Con * al inicio va en color de acento."""
    st = palabras[0][1]; items = []
    for j, (w, f) in enumerate(palabras):
        it = {"t": w.lstrip("*"), "at": f - st, "until": (palabras[j + 1][1] if j + 1 < len(palabras) else fin) - st, "x": lay.get("x", .5), "y": lay["y"],
              "size": lay["size"], "kind": KIND, "tracking": -0.05, "shadow": .07, "shadow_a": .55}
        if w.startswith("*"):
            it["color"] = NARANJA
        items.append(it)
    gfx.append({"type": "cc_texto", "start": st, "dur": fin - st, "items": items}); guion.extend((f, w) for w, f in palabras)

ESTUDIO = luz(1.55, .02, .92, 1.08, hombro=.66)
HABLA = luz(1.62, .02, .90, 1.10, hombro=.66)
if VERT:                                            # en vertical la sombra cierra las esquinas: la orilla del fundido no se ve
    HABLA["cae"] = [.60, .60, .58, .92]
CERCA_SET = dict(ESTUDIO, cae=[.52, .62, .62, .92]) if VERT else ESTUDIO
# ------------------------------------------------------------------ 1 · plano general + texto lateral gris
a = L["abre"]
toma("estudio_tele", 34, .35, (a["fx"], a["fy"]), a["s"], luz(1.50, .02, .90, 1.10, hombro=.6, ventanas=[] if VERT else [[.90, .32, .17, .24, .45]]), fv=(a["fx"], a["fy"]), sv=a["s"], cx=a["cx"], cy=a["cy"], empuje=.02)
lateral([("¿Sabes", 0), ("por qué", 7), ("no te", 14), ("duermes?", 20)], t0, L["lat"], cola=[1, "#ffffff", 1.0])
# ------------------------------------------------------------------ 2 · la noche: destello y cinco tomas sin texto
toma("cama_cara", 12, .85, (.42, .45), 1.12, cama(.47, .42, v=(.5, .40)), fv=(.42, .45), destello=.26)
toma("ciudad", 6, .5, (.20, .82), 2.15, noche(1.3, .8), fv=(.27, .5))
toma("cama_vuelta", 10, .15, (.45, .55), 1.15, cama(.42, .52, v=(.45, .55)), fv=(.42, .5))
toma("reloj", 11, .4, (.55, .45), 1.1, noche(.62, .4), fv=(.60, .45))
toma("cama_cenital", 12, .35, (.55, .45), 1.0, cama(.50, .32, 1.6, v=(.5, .30)), fv=(.55, .5))
# ------------------------------------------------------------------ 3 · estudio + bloque blanco, dos encuadres
b = L["blo"]; g0 = t0
en_set(20, .55, L["set_a"], L["funde"], HABLA)
en_set(16, 8.52, L["set_b"], dict(L["funde"], hueco=.06, izq=.36) if not VERT else L["funde"], CERCA_SET, src="el_cerca")
blo = {"type": "tl_bloque", "start": g0, "dur": 37, "x": b["x"], "until": 36, "cola": [1, .5],
       "lineas": [{"size": b["s_gr"] * .9, "y": b["y_gr"] - .02 * (1 if not VERT else .5), "palabras": [["Tu día", 0]], "until": 11},
                  {"size": b["s_ch"], "y": b["y_ch"], "peso": 600, "palabras": [["sigue", 11]]},
                  {"size": b["s_gr"], "y": b["y_gr"], "palabras": [["abierto", 17]]}]}
if FUENTE:
    blo.update(fuente=FUENTE, tracking=-0.03)
gfx.append(blo); guion += [(g0, "Tu día"), (g0 + 11, "sigue"), (g0 + 17, "abierto.")]
# ------------------------------------------------------------------ 4 · ráfaga: el día entero en segundo y medio
toma("tren", 8, .75, (.6, .5), 1.0, noche(1.7, .6), fv=(.60, .5), destello=.20)
toma("correo", 5, .3, (.55, .5), 1.1, noche(.72, .4), fv=(.55, .5))
toma("coche", 9, .3, (.5, .5), 1.0, noche(1.5, .8), fv=(.45, .5), empuje=.10)
toma("lluvia", 7, .3, (.5, .5), 1.0, noche(1.35, .8), fv=(.62, .5))
toma("celular_noche", 11, .3, (.40, .45), 1.0, cama(.44, .45, 1.25, v=(.5, .45)), fv=(.42, .5))
# ------------------------------------------------------------------ 5 · estudio + palabra grande gris
g0 = t0
en_set(20, 12.55, L["set_a"], L["funde"], HABLA)
c = L["piensa"]
toma("estudio_tele", 20, 3.2, (c["fx"], c["fy"]), c["s"], luz(1.50, .02, .90, 1.10, hombro=.6, ventanas=[] if VERT else [[.98, .36, .18, .30, .40]]), fv=(c["fx"], c["fy"]), sv=c["s"], cx=c["cx"], cy=c["cy"], empuje=.02)
lateral([("Lo pendiente", g0)], g0 + 20, L["lat2"])
lateral([("no se calla.", g0 + 20)], g0 + 40, L["lat3"], cola=[1, "#acc7db", .25])
# ------------------------------------------------------------------ 6 · noche cerrada + 1 cuadro negro
toma("cama_vuelta", 16, 1.75, (.45, .50), 1.0, cama(.42, .40, v=(.45, .42)), fv=(.42, .5))
toma("cama_abraza", 16, .9, (.62, .55), 1.12, cama(.52, .42, 1.6, v=(.45, .42)), fv=(.66, .5))
toma("ciudad_aire", 16, .5, (.5, .5), 1.0, noche(1.5, .5), fv=(.5, .5), empuje=.08)
add({"src": "black", "color": "#000000", "dur": 1, "clean": True})
# ------------------------------------------------------------------ 7 · plano cercano + subtítulo chico que cruza los cortes
c = L["cerca"]; g0 = t0
toma("el_cerca", 11, .5, (c["fx"], c["fy"]), c["s"], ESTUDIO, fv=(c["fx"], c["fy"]), sv=c["s"], cx=c["cx"], cy=c["cy"], empuje=.012)
toma("apaga_luz", 18, .42, (.42, .5), 1.0, luz(1.15, .02, .85, 1.12), fv=(.36, .5))          # la lámpara se apaga de verdad a media toma
toma("cama_cara", 15, .10, (.42, .5), 1.05, cama(.47, .5, v=(.5, .48)), fv=(.42, .5))
toma("estatica", 6, .3, (.5, .5), 1.0, noche(.85, .5))
sub([("Apagas la luz", g0 + 1), ("y tu cabeza", g0 + 29), ("prende la tele.", g0 + 44)], t0, L["sub"])
# ------------------------------------------------------------------ 8 · la tele cambia de canal
g0 = t0
P = lambda src, t, at, **kw: {"src": f"src/{src}.mp4", "in": t, "at": at, **kw}
EST = lambda at, t=.2: P("estatica", t, at)
VIVO = {"stops": [[0, "#07060c"], [.5, "#8a6a5a"], [1, "#fff3e0"]], "mix": .16, "gamma": .85}
def tele(dur, pantallas, en_t, cam):
    add({"scene": "tl_tv", "dur": dur, "tv": L["tv"], "pivote": L["pivote"], "cam_s": cam, "halo": .42, "brillo": 1.18, "cadencia": 1, "esquinas": 6.5,
         "set": {"img": "src/set_tele.png", "pantalla": [.3985, .657, .5305, .859], "luz": 1.18, "reflejo": .14, "apagada": .36, "pared": "#07070a"},
         "pantallas": pantallas,
         "persona": {"src": "src/el_habla.mp4", "in": en_t, "color": "natural", "recorte": [.36, 0, 1, 1], "recorte_pluma": .16, "encoge": 2, "pluma": 1.8, "nitidez": 0, "ganancia": 1.5, "luz_tele": .55, **L["per"]},
         "post": [luz(1.0, .02, .92, 1.08, hombro=.72)]})
tele(118, [EST(0), P("pelea", .7, 14, s=1.35, look=VIVO), EST(36, .5), P("fiesta", .4, 38, s=1.12, look=VIVO), EST(56, .9),
           P("correo", .4, 58, s=1.1, look=VIVO), EST(80, .3), P("gas", .8, 82, crop=[.34, .52, .82, 1], look=VIVO), EST(100, .7), P("banda", .5, 102, s=1.1, look=VIVO)], 4.4, [1.0, 1.10])
sub([("prende la tele.", g0), ("Lo que dijiste", g0 + 14), ("en 2016.", g0 + 38), ("El correo", g0 + 58), ("que no mandaste.", g0 + 69), ("¿Cerraste el gas?", g0 + 82), ("Esa canción.", g0 + 102)], t0, L["sub_tv"])
# ------------------------------------------------------------------ 9 · cierre a cámara
c = L["final"]; g0 = t0
kw = dict(fv=(c["fx"], c["fy"]), sv=c["s"], cx=c["cx"], cy=c["cy"], empuje=.012)
toma("el_cerca", 20, 5.25, (c["fx"], c["fy"]), c["s"], ESTUDIO, **kw)
toma("escribe", 17, .02, (.62, .45), 1.2, luz(.92, .12, .8, 1.2, negro=.03, cae=[.55, .55, .5, .8]), fv=(.62, .5))
toma("el_cerca", 44, 6.50, (c["fx"], c["fy"]), c["s"], ESTUDIO, **kw)
if not AILAB:
    sub([("Escríbelo", g0), ("en papel.", g0 + 20), ("Ya no tienes", g0 + 37), ("que cuidarlo.", g0 + 55)], g0 + 81, L["sub_cerca"])
else:
    sub([("Escríbelo", g0), ("en papel.", g0 + 20), ("Comenta", g0 + 37), ("*DORMIR", g0 + 49), ("y sígueme.", g0 + 63)], g0 + 81, L["sub_cerca"])
# ------------------------------------------------------------------ 10 · y la tele se apaga
g0 = t0
tele(40, [P("banda", 1.2, 0, s=1.1, look=VIVO), {"apaga": True, "at": 14}], 10.2, [1.10, 1.115])
sub([("Y apágale.", g0)], g0 + 26, L["sub_tv"])
shots[-1]["tout"] = {"type": "fadeout", "frames": 12, "to": 1.0}

if PREVIA:
    W, H, OUT = W // 2, H // 2, OUT.replace(".json", "_previa.json")
edl = {"w": W, "h": H, "fps": 24,
       "finish": {"vignette": .16, "grain": .018, "bloom": .10, "soft": 0, "ca": 0, "cap": 1.0, "contrast": 1.0, "saturation": 1.0},
       "shots": shots, "gfx": gfx}
json.dump(edl, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), OUT), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(OUT, len(shots), "planos,", t0, "cuadros,", round(t0 / 24, 2), "s,", round(len(shots) / (t0 / 24), 2), "por segundo")
if os.environ.get("TIEMPOS"):
    for f, w in guion: print(f"{f / 24:6.2f}  {w}")
    g = 0
    for s in shots: print(f"   {g / 24:6.2f}  {s['dur']:3d}  {s.get('src', s.get('scene'))}"); g += s["dur"]
