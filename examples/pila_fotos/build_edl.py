"""Genera edl.json (16:9) y edl_916.json del ejemplo «pila que crece» (30 cuadros, sin texto que leer).

  python3 build_edl.py
  python3 ../../kit/proedit.py edl.json salida.mp4

La idea: «No mires al sol». 41 piezas de gente, bichos y aparatos que miran hacia arriba (grabados, fotos viejas, ojos de
medallón, calaveras, letras cortadas) se amontonan como en la mesa de quien arma un fanzine. Se van todas y queda lo que
estaban mirando: la placa del eclipse de 1883, un disco negro que también parece una pupila.
"""
import json, math, os, sys, zlib

HERE = os.path.dirname(os.path.abspath(__file__))
N, B, R, AZ, CI = "#08080a", "#f3f3f0", "#e3120f", "#1420c4", "#17c3d6"
ANT, ALF, BAR, PIR, BEB = "rd/Anton-Regular.ttf", "sx/AlfaSlabOne-Regular.ttf", "ct/BarlowSemiCondensed-ExtraBold.ttf", "mg/pirataone_PirataOne-Regular.ttf", "eg/BebasNeue-Regular.ttf"


def foto(**k):
    return dict({"tipo": "fotocopia", "tinta": N, "papel": B}, **k)


def P(src=None, ar=.8, **k):
    d = {"ar": ar}
    if src:
        d["src"] = f"src/{src}.jpg"
    if "c" in k:
        d["cx"], d["cy"] = k.pop("c")
    d.update(k)
    return d


def L(t, x=.5, y=.5, size=.5, font=ANT, color=B, **k):
    return dict({"t": t, "x": x, "y": y, "size": size, "font": font, "color": color}, **k)


def F(tipo, x=.5, y=.5, r=.2, color=R, **k):
    return dict({"tipo": tipo, "x": x, "y": y, "r": r, "color": color}, **k)


# en el orden en que caen: de una orilla a la otra
ORILLA = [
    P("cabeza_velo", .95, trata=foto(corte=.45), c=(.5, .42), zoom=1.35),
    P("ojos_hollar", 1.05, trata=foto(corte=.55), c=(.28, .5), zoom=1.05, formas=[F("rayo", .30, .5, .34)]),
    P("comete", 1.0, trata=foto(corte=.42), c=(.5, .5), zoom=1.2),
    P("mano_a", .85, trata=foto(tinta="#03262b", papel="#b8fff4", medio="#1fa79c", tipo="tinta", corte=.45), c=(.5, .46), zoom=1.45, formas=[F("barra", .5, .92, 0, N, w=1.0, h=.10)]),
    P("perfil_mira", .75, trata=foto(tipo="umbral", corte=.5), c=(.5, .34), zoom=1.15),
    P("luna_negra", .72, trata=foto(tinta="#06201f", papel="#d8fff8", corte=.55), c=(.42, .5), zoom=1.5, letras=[L("SOL", .22, .5, .52, BEB, B, giro=90)]),
    P(None, .92, papel="#c9c9d2", letras=[L("mira", .52, .27, .56, BAR, B), L("mira", .50, .24, .56, BAR, "#1b1b22")], formas=[F("mancha", .62, .92, .40, N)]),
    P("ciervo", .8, trata=foto(corte=.5, negativo=True), c=(.45, .35), zoom=1.3),
    P("polilla_c", 1.0, trata=foto(tinta=N, papel="#ffe60a", corte=.45, tipo="umbral"), c=(.5, .30), zoom=1.75),
    P("pinos", .74, trata=foto(tinta="#03130a", papel="#b9ff8e", medio="#1f7a35", tipo="tinta"), c=(.5, .5), zoom=1.25),
    P("craneo", 1.0, trata=foto(tinta="#5c0710", papel=R, corte=.5), c=(.52, .45), zoom=1.15),
    P("alga_a", .85, trata=foto(tipo="umbral", corte=.44, tinta="#0a0506", papel="#f3f3f0"), c=(.46, .45), zoom=1.5, formas=[F("mancha", .5, .80, .30, R)]),
    P("calavera_copa", .78, trata=foto(tipo="umbral", corte=.5), c=(.48, .45), zoom=1.05),
    P("ojo_negro", 1.25, trata=foto(corte=.5), c=(.5, .5), zoom=1.35),
    P("silueta", .78, trata=foto(tipo="umbral", corte=.42, tinta=N, papel=B), c=(.5, .5), zoom=1.12),
    P("autorretrato", .72, trata=foto(corte=.45, toner=.8), c=(.5, .36), zoom=1.15, formas=[F("barra", .5, .27, 0, R, w=.95, h=.13, giro=-4)]),
    P(None, .78, papel=B, letras=[L("NO", .5, .50, .92, ANT, "#0a9a22", estira=1.5)]),
    P("azul_a", .95, trata=foto(tinta="#0a2f63", papel="#dff1ff", medio="#2a72b5", tipo="tinta"), c=(.44, .45), zoom=1.45),
    P("ecorche", .84, trata=foto(tipo="trama", corte=.5, trama=.022), c=(.5, .45), zoom=1.15),
    P("ojo_medallon", 1.0, trata=dict(tipo="color", contraste=1.5, sat=1.0), c=(.5, .555), zoom=3.1, letras=[L("?", .42, .20, .80, ALF, N)]),
    P("calavera_pollo", .82, trata=foto(tipo="umbral", corte=.5, negativo=True), c=(.5, .42), zoom=1.2),
    P("cisne", 1.05, trata=foto(tinta="#111", papel="#5cb4f5", corte=.5), c=(.38, .45), zoom=1.35),
    P("luna", .80, trata=foto(tinta=N, papel=B, corte=.5), c=(.5, .47), zoom=1.12, formas=[F("aro", .5, .47, .47, R, grosor=.03)]),
    P("ojo_anillo", 1.0, trata=dict(tipo="color", contraste=1.35, sat=1.15, luz=-6), c=(.49, .45), zoom=3.0),
    P("durero", .74, trata=foto(corte=.5), c=(.5, .28), zoom=1.45, formas=[F("mancha", .5, .14, .26, R, multiplica=True)]),
    P(None, .74, papel="#0b0607", letras=[L("no mires", .28, .5, .34, BAR, "#ff2a1e", giro=90, resplandor=.035), L("arriba", .68, .52, .34, BAR, "#ff2a1e", giro=90, resplandor=.035)]),
    P("mano_b", .78, trata=foto(tipo="umbral", corte=.55), c=(.5, .5), zoom=1.1),
    P("ojo_anillo", 1.0, trata=foto(tinta="#22030c", papel="#ff9fb0", medio="#a51237", tipo="tinta", corte=.45), c=(.49, .45), zoom=3.3, espejo=True),
    P("alga_b", .82, trata=foto(tinta=N, papel=B, corte=.42), c=(.45, .45), zoom=1.4),
    P("mascara", .9, trata=foto(tipo="umbral", corte=.42), c=(.5, .42), zoom=1.3),
    P("polilla_b", 1.1, trata=foto(corte=.5), c=(.5, .30), zoom=1.6, formas=[F("barra", .5, .06, 0, R, w=1.0, h=.12)]),
    P("ojo_broche", 1.15, trata=dict(tipo="color", contraste=1.6, sat=1.1, luz=4), c=(.49, .487), zoom=4.3),
    P("telescopio", .95, trata=foto(corte=.55, tinta=AZ, papel=B, tipo="umbral"), c=(.74, .5), zoom=1.5),
    P("calavera_sombrero", .8, trata=foto(tipo="umbral", corte=.55), c=(.5, .4), zoom=1.05),
    P(None, .8, papel="#c40d0d", letras=[L("1883", .30, .5, .50, ANT, N, giro=90), L("1883", .74, .5, .50, ANT, "#ff5a48", giro=90)]),
    P("fayum", .88, trata=foto(corte=.45, tipo="trama", trama=.024), c=(.5, .34), zoom=1.7, formas=[F("disco", .35, .40, .13, N)]),
]
# grandes, al centro, al final de la caída
CENTRO = [
    (P("mano_a", .95, trata=foto(tinta="#04253d", papel="#c8fbff", medio="#0fb4dc", tipo="tinta", corrida=.18, corte=.42), c=(.5, .40), zoom=1.75), -.215, -.03, .215),
    (P(None, .98, papel="#e9e9ec", letras=[L("MIRA", .40, .20, .40, BAR, AZ), L("AL SOL", .5, .76, .335, BAR, B), L("6 V 1883", .27, .92, .085, "kt/IBMPlexMono-Medium.ttf", B, tracking=0)],
       formas=[F("barra", .5, .75, 0, AZ, w=1.0, h=.50), F("aro", .82, .20, .11, AZ, grosor=.035), F("rayo", .82, .20, .07, AZ)]), .215, .02, .245),
    (P("luna_negra", 1.02, trata=foto(tinta="#02040c", papel="#7fd6ff", medio="#0a4fb8", tipo="tinta", corte=.58), c=(.5, .5), zoom=1.25), -.01, -.11, .25),
    (P("calavera_dama", .88, trata=foto(tinta="#062c33", papel="#eafcff", tipo="umbral", corte=.5, corrida=.14), c=(.5, .4), zoom=1.1), -.165, .055, .22),
    (P("ojo_negro", .98, trata=foto(corte=.42, tinta="#050507", papel="#d9dfe6", tipo="tinta"), c=(.5, .30), zoom=1.75, formas=[F("rayo", .47, .80, .20)]), .03, .125, .24),
]
QUEDA = P("eclipse", 1.0, trata=foto(tinta="#040405", papel="#ffffff", tipo="tinta", corte=.40, toner=.25), c=(.486, .505), zoom=1.55)


def azar(*k):
    return (zlib.crc32(repr(k).encode()) % 10000) / 10000.0


def items(V):
    W, H = (1080, 1920) if V else (1920, 1080)
    K = 1080
    cx, cy = W / 2, H * (.45 if V else .5)
    A, Bv, m = (.53, .345, 1.2) if V else (.615, .335, 1.0)            # semiejes de los centros: el largo es el del barrido
    filas = [2, 3, 3, 4, 4, 4, 4, 4, 3, 3, 2]                          # columnas del barrido
    out, n = [], 0
    for c, q in enumerate(filas):
        u = -.95 + 1.9 * c / (len(filas) - 1)
        hv = max(math.sqrt(max(1 - (u * .93) ** 2, 0)), .36)
        orden = sorted(range(q), key=lambda j: azar("o", c, j))
        for j in orden:
            v = 0 if q == 1 else -hv + 2 * hv * j / (q - 1)
            v += (.09 if c % 2 else -.09) * (1 - abs(v) * .6)
            it = dict(ORILLA[n])
            a = u * A + (azar("x", n) - .5) * .045
            b = v * Bv + (azar("y", n) - .5) * .03
            w = (.182 + .045 * azar("w", n)) * m * (1.06 if it["ar"] > .95 else .97)
            x, y = (cx + b * K * 1.0, cy + a * K) if V else (cx + a * K, cy + b * K)
            it.update(x=round(x / W, 4), y=round(y / H, 4), w=round(w, 4))
            out.append(it)
            n += 1
    assert n == len(ORILLA), (n, len(ORILLA))
    for it, dx, dy, w in CENTRO:
        if V:
            dx, dy = dx * .95, dy * 1.5
        out.append(dict(it, x=round((cx + dx * K * m) / W, 4), y=round((cy + dy * K * m) / H, 4), w=round(w * m, 4)))
    out.append(dict(QUEDA, x=round(cx / W, 4), y=round((cy + .008 * K) / H, 4), w=round(.29 * m, 4)))
    return out


for V, nom in ((False, "edl.json"), (True, "edl_916.json")):
    it = items(V)
    s = {"scene": "pf_pila", "dur": 378, "items": it, "queda": -1, "centro": 5, "empieza": 2, "cada": 2.45, "quieto": 14, "retiro": "cerco",
         "gira": -1.6, "acerca": 2.35 if not V else 1.95, "acerca_dur": 42, "fundido": 14, "sombra": {"alfa": .28}, "look": "none"}
    e = {"formato": "9:16" if V else "16:9", "fps": 30, "finish": {"vignette": 0, "grain": 0.016, "bloom": 0, "soft": 0, "ca": 0, "cap": 1.0}, "shots": [s]}
    json.dump(e, open(os.path.join(HERE, nom), "w"), ensure_ascii=False, indent=1)
    sys.path.insert(0, os.path.join(HERE, "..", "..", "kit", "fx"))
    from pf_pila import _horario
    ent, sale, fin = _horario(s)
    print(nom, len(it), "piezas; última cae", ent[-1], "· empieza el retiro", min(sale), "· queda sola", fin, "· total", s["dur"])
