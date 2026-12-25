"""Ejemplo ensayo_gotico: «Y que te vean». Ensayo de 25 s (750 cuadros a 30 fps) sobre el miedo a que te vean fallar, con la
gramática medida en el reel DgXVKKvx6mW y tomas filmadas modernas (un bailarín solo bajo un reflector, un teatro vacío,
máscaras, trenes de noche). Texto propio. Las tomas no vienen en el repo: python3 ../../kit/material.py .

Uso:  python3 build_edl.py                          -> edl.json            9:16, el formato en que se midió el estilo
      python3 build_edl.py --formato 16:9           -> edl_169.json        1920×1080, encuadre y bloques recompuestos
      python3 build_edl.py --ailab [--formato 16:9] -> edl_ailab(_169).json  Montserrat, naranja y llamado final
Render: python3 ../../kit/proedit.py edl.json salida.mp4      Un cuadro: ... edl.json --still 60 f.png
"""
import json, sys

AILAB = "--ailab" in sys.argv
FORMATO = sys.argv[sys.argv.index("--formato") + 1] if "--formato" in sys.argv else "9:16"
assert FORMATO in ("9:16", "16:9"), "--formato 9:16 | 16:9"
HORIZ = FORMATO == "16:9"
CREMA = "#ffffff" if AILAB else "#c6beb2"
ROJO = "#ff7a1a" if AILAB else "#8f0f0a"
PESADA, SANS, GOTICA = ("black", "black", "inglesa") if AILAB else ("anton", "sans", "inglesa")
SUB = dict(font="semibold", color="#ffffff", size=.0235) if AILAB else dict(font="mono", color="#e6dba3", size=.0262)
if HORIZ:
    SUB["size"] *= .84                              # en horizontal la misma letra se ve más grande: baja a .035 del alto
else:
    SUB["y"] = .752                                 # en el reel va en .821; aquí sube para que no la tape la interfaz de Reels y TikTok

# ───────────── etalonaje: una sola intención (sombra verde-azul, luz crema) con poca mezcla, para no matar el color filmado
FRIA = {"stops": [[0, "#081a21"], [.2, "#143440"], [.5, "#477886"], [.78, "#b8cac3"], [1, "#fbf3dc"]], "mix": .68, "gamma": .88}
NOCHE = {"stops": [[0, "#0a171c"], [.25, "#162b31"], [.55, "#54706c"], [.82, "#cfbf95"], [1, "#fff2cf"]], "mix": .45, "gamma": .95}
VERDE = {"stops": [[0, "#030805"], [.3, "#18281a"], [.6, "#6d7a45"], [.85, "#d8cf95"], [1, "#f8f0c8"]], "mix": .62, "gamma": .95}
ORO = {"stops": [[0, "#070302"], [.35, "#4a2409"], [.7, "#c98427"], [1, "#ffe6a8"]], "mix": .35, "gamma": 1.0}
TEATRO = {"stops": [[0, "#101c1e"], [.3, "#183234"], [.65, "#7d9288"], [1, "#f6efd8"]], "mix": .30, "gamma": .85}
BN = {"stops": [[0, "#040404"], [.28, "#1c1c1c"], [.55, "#8c8c8a"], [.8, "#dededa"], [1, "#f6f6f2"]], "mix": 1, "gamma": .9}
CIUDAD = {"stops": [[0, "#020c0d"], [.3, "#0d3334"], [.62, "#4b8580"], [.88, "#cfd8b8"], [1, "#f6f0d2"]], "mix": .86, "gamma": .9}
OJOS = [None, BN, {"stops": [[0, "#04080c"], [.5, "#3d6d80"], [1, "#eaf2f0"]], "mix": .75},
        {"stops": [[0, "#0a0604"], [.5, "#7a5a20"], [1, "#f6e8c4"]], "mix": .6}]

shots, gfx, T = [], [], [0]


def add(dur, **s):
    s["dur"] = dur
    shots.append(s)
    T[0] += dur


def V(clip, dur, look=NOCHE, t=0.0, v=(.5, .5), h=(.5, .5), s=(1.0, 1.045), sh=None, alto=False, **k):
    """Un plano. "v" y "h": punto de la toma (x, y en 0–1) que queda al centro en cada formato; "s" zoom de a → b
    ("sh" si en horizontal va distinto); "t" segundo de entrada, o (vertical, horizontal) si cada formato usa otro
    momento de la toma; "alto" si la toma ya viene en vertical."""
    cx, cy = h if HORIZ else v
    t = t[HORIZ] if isinstance(t, tuple) else t
    z = (sh or s) if HORIZ else s
    kx, ky = ((1, 3.1605) if alto else (1, 1)) if HORIZ else ((1, 1) if alto else (3.1605, 1))
    cam = {"s": list(z), "x": [round((.5 - cx) * kx * q, 4) for q in z], "y": [round((.5 - cy) * ky * q, 4) for q in z]}
    if len(set(z)) == 1:
        cam = {"s": z[0], "x": cam["x"][0], "y": cam["y"][0]}
    add(dur, src=f"src/{clip}.mp4", **{"in": t}, look=look or "none", cam=cam, **k)


def fuga(*on, lado="der", tono="rojo", alcance=.55, fuerza=1.0, seed=1):
    """Fuga de luz sobre el plano, a golpes: on = (a, b) en cuadros del plano."""
    return [dict(type="eg_quemado", on=[list(q) for q in on], lado=lado, tono=tono, alcance=alcance, fuerza=fuerza, seed=seed, pre=True)]


def sub(texto, a, b):
    gfx.append(dict(type="eg_sub", text=texto, start=a, dur=b - a, over_finish=True, **SUB))


def S(t, f=None, **k):
    d = dict(t=t, font=k.pop("font", SANS), **k)
    return d if f is None else dict(d, f=f)


def G(t, f=None, **k):
    d = dict(t=t, font=GOTICA, **k)
    return d if f is None else dict(d, f=f)


def titular(a, b, rows, **k):
    if AILAB:                                       # Montserrat no se estira y va limpia: blanco y naranja puros
        rows = [dict({q: w for q, w in r.items() if q != "h"}, segs=[dict(x, h=x["h"] * .62, cond=1.0) if x.get("h") else x for x in r["segs"]]) for r in rows]
        k.update(over_finish=True, rugoso=0)
    gfx.append(dict(type="eg_titular", start=a, dur=b - a, rows=rows, color=CREMA, rojo=ROJO, **k))


# ═════════════ A · 0–80  Gancho: un solo plano, cuatro renglones que llegan con la voz
V("cono", 80, FRIA, .05, v=(.493, .5), h=(.30, .5), s=(1.0, 1.05), sh=(1.0, 1.05), fx={"gain": 1.12})
titular(0, 80, [
    {"f": 0, "h": .092, "segs": [S("“NO TE DA MIEDO", font=PESADA)], "gap": .016},
    {"f": 21, "segs": [G("fallar"), S(".", h=.105, cond=.9)], "sp": .010, "gap": .013},
    {"f": 42, "h": .092, "segs": [S("TE DA MIEDO QUE")], "gap": .014},
    {"f": 60, "segs": [S("TE", h=.092, font=PESADA), G("vean", 63, color=ROJO if AILAB else "#b3180f"), S(".”", 63, h=.092, cond=.9)], "sp": .024},
], x0=.139, x1=.862, y=.13, cx_h=.285, cy_h=.45, alto_h=.70)

# ═════════════ B · 80–206  Solo no pasa nada… hasta que entra alguien
V("perfil", 22, TEATRO, .15, v=(.70, .5), h=(.5, .5), s=(1.0, 1.02), fx={"gain": 1.45})
V("oro", 27, ORO, .3, v=(.525, .5), s=(1.0, 1.03), post=fuga((22, 27), lado="der", tono="ambar", alcance=.62, seed=4))
V("giro", 8, FRIA, .25, v=(.50, .5), s=(1.0, 1.02), fx={"gain": 1.05})
V("vuelo", 7, NOCHE, (1.66, .32), v=(.545, .5), s=(1.0, 1.02), fx={"gain": 1.2})
V("salto", 13, FRIA, .34, v=(.515, .5), h=(.5, .5), s=(1.0, 1.03), fx={"gain": 1.45})
V("elevador", 20, NOCHE, 1.15, v=(.53, .5), h=(.5, .5), s=(1.0, 1.02), fx={"gain": 1.1})
add(5, src="black")
V("silueta", 24, FRIA, 3.0, v=(.5, .5), s=(1.02, 1.10), speed=-1.6, fx={"gain": 1.25})
sub("Piénsalo.", 82, 102)
sub("A solas cantas.", 102, 129)
sub("A solas bailas.", 129, 157)
sub("Hasta que", 158, 182)
sub("entra alguien.", 182, 213)

# ═════════════ C · 206–233  Se acaba el rollo y todos los ojos encima
LIMPIO = {"vignette": .12, "grain": .05, "bloom": 0, "soft": .3, "ca": 0, "cap": 1.0, "saturation": .88}
add(9, scene="eg_cola", finish=LIMPIO, cuadros=["noche", "noche", "brasa", "fuego", "ambar", "hielo", "hielo", "hielo", "rosa"])
for j, (c, t, lk, z, vx, hx, fl) in enumerate([
        ("ojo", .75, 3, 1.0, (.50, .50), (.5, .5), 0), ("pupila", .7, 2, 1.15, (.50, .47), (.5, .47), 0), ("ojo", 1.2, 1, 1.22, (.50, .47), (.5, .47), 1),
        ("pupila", 1.1, 1, 1.5, (.50, .47), (.5, .47), 1), ("mirada", 1.4, 3, 1.35, (.485, .47), (.49, .47), 1), ("ojo", 1.6, 2, 1.45, (.50, .47), (.5, .47), 0)]):
    V(c, 3, OJOS[lk], t, v=vx, h=hx, s=(z, z), alto=c == "pupila", flip=bool(fl), fx={"gain": .66}, finish={"vignette": .45, "grain": .06, "bloom": .1, "soft": .4, "ca": .001, "cap": .82, "contrast": 1.1, "saturation": .72})
gfx.append(dict(type="eg_palabra", text="Te ven", font="inglesa", w=.64, x=.5, y=.80, rz=-6, arco=.10, rugoso=.18,
                color="#ff7a1a" if AILAB else "#d9d4ca", start=215, dur=18))

# ═════════════ D · 233–390  El razonamiento: tres bloques sobre un solo plano (el haz baja hasta encontrarlo)
V("haz", 157, FRIA, .15, v=(.503, .5), h=(.60, .52), s=(1.0, 1.06), sh=(1.36, 1.42), speed=1.36, fx={"gain": [1.6, 1.35]})
if not AILAB:
    BL = dict(x0=.059, x1=.939, cx_h=.64, cy_h=.45, alto_h=.76)
    titular(239, 313, [
        {"f": 0, "segs": [S("“SI", h=.110, font=PESADA), G("nadie", 6)], "sp": .036, "gap": .016},
        {"f": 14, "h": .113, "segs": [S("TE VE Y FALLAS,", font=PESADA)], "gap": .018},
        {"f": 38, "h": .140, "segs": [S("NO PASA")], "gap": .024},
        {"f": 50, "segs": [G("nada"), S(".", h=.113, cond=.9)], "sp": .012},
    ], y=.125, **BL)
    titular(313, 353, [
        {"f": 0, "h": .113, "segs": [S("ENTONCES", font=PESADA)], "gap": .016},
        {"f": 13, "h": .140, "segs": [S("NO ERA")], "gap": .022},
        {"f": 23, "segs": [G("miedo"), S(".", h=.113, cond=.9)], "sp": .012},
    ], y=.219, **BL)
    titular(353, 390, [
        {"f": 0, "h": .140, "segs": [S("ERA PURA")], "gap": .028},
        {"f": 13, "segs": [G("vergüenza"), S(".”", h=.082, cond=.9)], "sp": .010},
    ], y=.29, **BL)
else:                                               # AI Lab School: título solo en el gancho; aquí el mismo ritmo va en el subtítulo
    for t, a, b in [("Si nadie te ve y fallas,", 239, 277), ("no pasa nada.", 277, 313), ("Entonces no era miedo.", 313, 353), ("Era pura vergüenza.", 353, 390)]:
        sub(t, a, b)

# ═════════════ E · 390–415  Ráfaga de caras, se corta la cinta
for c, t, lk, vx, z, g in [("elevador", 1.9, BN, (.64, .5), 1.1, .62), ("oro", 1.6, BN, (.53, .5), 1.0, 1.0), ("fija", .9, TEATRO, (.487, .46), 2.0, .85),
                        ("cara", 2.6, BN, (.50, .5), 1.3, 1.0), ("susurro", .95, TEATRO, (.42, .45), 1.35, .95)]:
    V(c, 2, lk, t, v=vx, h=(vx[0], .45), s=(z, z), fx={"gain": g})
add(4, scene="eg_cola", finish=LIMPIO, cuadros=["azul", "oro", "cian", "aqua"])
add(8, scene="eg_vhs", clean=True, text="SIN TESTIGOS", w=.88)
V("nieve", 3, BN, .5, s=(1.0, 1.0), fx={"gain": .42}, finish={"vignette": .3, "grain": .05, "saturation": 0})

# ═════════════ F · 415–616  Lo que dice la vergüenza contra lo que pasa
V("susurro", 32, TEATRO, .35, v=(.535, .5), s=(1.0, 1.03), fx={"gain": 1.1})
V("circulo", 26, FRIA, .5, v=(.53, .52), s=(1.0, 1.03), fx={"gain": 1.05})
V("nuca", 32, FRIA, .3, v=(.485, .5), s=(1.0, 1.05), fx={"gain": 1.2}, post=fuga((10, 13), (26, 32), lado="arriba", tono="azul", alcance=.60, fuerza=.86, seed=2))
V("fija", 17, TEATRO, .35, v=(.49, .47), h=(.49, .46), s=(1.18, 1.22), fx={"gain": 1.5})
V("mascara", 17, TEATRO, .35, v=(.33, .5), h=(.42, .48), s=(1.0, 1.03), sh=(1.15, 1.18), fx={"gain": 1.35})
V("cara", 24, NOCHE, .75, v=(.50, .5), s=(1.0, 1.02), fx={"gain": 1.05})
V("camion", 14, NOCHE, .2, v=(.735, .5), h=(.56, .5), s=(1.0, 1.02), sh=(1.12, 1.14), fx={"gain": .82})
V("tren", 14, VERDE, .3, v=(.70, .5), s=(1.0, 1.02), fx={"gain": .95}, post=fuga((0, 4), lado="izq", tono="rojo", alcance=.75, seed=6))
V("asa", 13, VERDE, .4, v=(.50, .5), s=(1.0, 1.02), fx={"gain": .82})
V("agua", 14, FRIA, .3, v=(.47, .5), h=(.5, .5), s=(1.0, 1.03), fx={"gain": 1.0})
sub("La vergüenza te dice", 416, 448)
sub("que traes encima", 448, 472)
sub("un reflector.", 473, 503)
sub("Que todos te miran.", 505, 537)
sub("Pero voltea.", 540, 561)
sub("Cada quien va cuidando", 562, 597)
sub("el suyo.", 597, 617)

# ═════════════ G · 618–657  Foto redondeada sobre negro
add(39, scene="eg_foto", caja=[.093, .283, .906, .705], radio=.055, img="src/niebla.mp4", **{"in": .2}, look_img=FRIA, cam_img={"s": [1.9, 2.05], "y": [.02, .02]}, alto_h=.62, cy_h=.42,
    finish={"vignette": 0, "grain": .035, "bloom": .1, "cap": 1})
sub("Nadie se va a acordar.", 620, 656)

# ═════════════ H · 657–684  Blanco y negro: una palabra sola
ALTO = {"vignette": .4, "grain": .085, "bloom": .2, "soft": .6, "ca": 0, "cap": 1.0, "contrast": 1.3, "pivot": 80, "saturation": 0}
V("espejo", 8, BN, .2, v=(.5, .42), h=(.5, .40), s=(1.12, 1.15), alto=True, finish=ALTO)
V("butacas", 13, BN, .3, v=(.20, .72), h=(.219, .785), s=(1.55, 1.58), sh=(2.30, 2.33), fx={"gain": 1.7}, finish=ALTO)
V("metro", 6, BN, .4, v=(.45, .5), s=(1.0, 1.02), finish=ALTO)
gfx.append(dict(type="eg_palabra", text="NADIE.", font="bold" if AILAB else "serif", w=.47, x=.5, y=.374, color="#ffffff", start=665, dur=13, over_finish=True))

# ═════════════ I · 684–750  El sello: el ojo tachado se abre; al final, la silueta se enciende
SANGRE = "#f07018" if AILAB else "#c4150e"
for j, (c, t, d, vx, hx, z, rojo, alto) in enumerate([
        ("luces", .3, 7, (.40, .5), (.385, .5), 1.35 if HORIZ else 1.0, 0, False), ("corredor", .3, 6, (.5, .5), (.5, .5), 1.05, 0, False), ("contraluz", .4, 6, (.52, .5), (.5, .5), 1.0, .36, False),
        ("cristal", .2, 7, (.42, .5), (.45, .5), 1.0, 0, False), ("torres", .3, 6, (.70, .5), (.60, .5), 1.0, .22, False), ("anden", .3, 7, (.32, .5), (.42, .5), 1.05, 0, False)]):
    x = {"post": [dict(type="eg_rojo", forma="cielo", umbral=rojo, suave=.10, color=SANGRE, pre=True)]} if rojo else {}
    V(c, d, CIUDAD, t, v=vx, h=hx, s=(z, z * 1.01), alto=alto, fx={"gain": {"torres": 1.35, "luces": .55, "anden": .62}.get(c, 1.05)}, **x)
gfx.append(dict(type="eg_sello", start=684, dur=39, x=.5, y=.4266, r=.355, vel=-.5, text="HAZLO MAL · HAZLO HOY · ", marca="ojo", abre=22,
                color="#ff7a1a" if AILAB else "#f1efe8", over_finish=True))
sub("Hazlo mal.", 686, 704)
sub("Hazlo hoy.", 705, 723)
V("arco", 27, FRIA, .35, v=(.509, .5), h=(.519, .465), s=(1.0, 1.03), sh=(1.08, 1.11), fx={"gain": 1.15},
  post=[dict(type="eg_luz", desde=9, sube=3, semilla=[.5, .96], umbral=.075, pre=True)])
if AILAB:
    gfx.append(dict(type="eg_sub", text="Comenta «HOY» y síguenos", start=723, dur=27, over_finish=True, font="bold", color="#ffffff", size=.030, y=.88 if HORIZ else .80))
else:
    sub("Y que te vean.", 724, 733)
    gfx.append(dict(type="eg_sub", text="Y que te vean.", start=733, dur=17, over_finish=True, **dict(SUB, color="#0d2a36", sombra=1.7, difumina=.42, sombra_color="#e4f3ff")))   # ya sobre la luz: tinta con halo claro

assert T[0] == 750, T[0]
edl = {"w": 1920 if HORIZ else 1080, "h": 1080 if HORIZ else 1920, "fps": 30,
       "finish": {"vignette": .38, "grain": .055, "bloom": .28, "soft": .5, "ca": .0012, "cap": 1.0, "contrast": 1.10, "pivot": 40,
                  "saturation": .92 if AILAB else .80},
       "shots": shots, "gfx": gfx}
out = ("edl_ailab" if AILAB else "edl") + ("_169" if HORIZ else "") + ".json"
json.dump(edl, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(out, T[0], "cuadros", round(T[0] / 30, 2), "s")
