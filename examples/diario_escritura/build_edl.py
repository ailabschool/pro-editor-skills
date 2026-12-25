"""Diario cinematográfico con letra manuscrita -> edl.json (9:16) / edl_169.json (16:9)
Uso:  python3 build_edl.py                          # vertical 1080×1920  -> edl.json
      python3 build_edl.py --formato 16:9           # horizontal 1920×1080 -> edl_169.json
      python3 build_edl.py --formato 16:9 --ailab   # acento naranja de AI Lab School -> edl_ailab_169.json
      python3 ../../kit/proedit.py edl.json --sheet hoja.jpg --every 12
Pieza: «Doce en punto». No te falta sueño: te sobran pendientes. Dáselos al papel.
24 cuadros por segundo. Cada plano dice en qué segundo del clip entra (`en`) y a qué punto de la toma mira (u, v = 0..1),
por separado para cada formato: así el encuadre vertical se decide, no se recorta."""
import json, sys

AILAB = "--ailab" in sys.argv
FORMATO = sys.argv[sys.argv.index("--formato") + 1] if "--formato" in sys.argv else "9:16"
assert FORMATO in ("16:9", "9:16"), "--formato 16:9 | 9:16"
V = FORMATO == "9:16"
W, H = (1080, 1920) if V else (1920, 1080)
ROJO = "#ff7a1a" if AILAB else "#f3380b"
BLANCO = "#fff6ec"

# ------------------------------------------------------------------ un solo color para todo el material
# Mapa sobre la luz de la toma: negro de verdad, medios rojo quemado, altas durazno. `mix` < 1 deja respirar la piel.
def look(gamma, mix=.92, alto="#ffc894", medio="#d0440f", bajo="#5c1204"):
    if AILAB:
        medio, bajo = "#c4560f", "#4a1c04"
    return {"stops": [[0, "#020000"], [.16, "#150302"], [.42, bajo], [.72, medio], [1, alto]], "gamma": gamma, "mix": mix}

NOCHE = look(.5)                                        # tomas a oscuras: se levantan los medios sin tocar el negro
PIEL = look(.54, .88, "#ffd2a4", "#d04e1a")
LAMPARA = look(.92, .82, "#ffd9a0", "#d2611c", "#5a1c06")   # ya hay luz en el cuarto: el rojo se vuelve ámbar
PAPEL = look(1.45, .8, "#ffd3a0", "#c25a20", "#4a1606")
FRIO = {"stops": [[0, "#010101"], [.2, "#0a0909"], [.5, "#5a3f33"], [.8, "#d8a988"], [1, "#fff0dc"]], "gamma": .72, "mix": .5}   # respiro: piel casi natural, para que mande la palabra roja
RELOJ = {"stops": [[0, "#020000"], [.3, "#3a0a04"], [.7, "#d8300c"], [1, "#ffd0b0"]], "gamma": 1.0, "mix": .3}

FIN = {"vignette": .5, "grain": .055, "bloom": .22, "soft": .45, "ca": .0014, "cap": 1.0, "contrast": 1.0, "saturation": 1.0}
HALO = {"type": "jw_halacion", "fuerza": .32, "umbral": 150, "pre": True}
REL = (3.1605, 1.0) if V else (1.0, 1.0)                 # cuánto mide una toma 16:9 respecto al cuadro (ancho, alto)

S = []
def cam(u, v, s, rel=REL, rz=0, ease="out"):
    """Cámara que mira al punto (u, v) de la toma. Cada valor puede ser fijo o [desde, hasta]. Nunca enseña el borde."""
    par = lambda a: a if isinstance(a, list) else [a, a]
    U, Y, Z = par(u), par(v), par(s)
    lim = lambda c, r, z: max(-(r * z - 1) / 2, min((r * z - 1) / 2, c)) if r * z > 1 else c
    x = [round(lim((.5 - U[j]) * rel[0] * Z[j], rel[0], Z[j]), 4) for j in (0, 1)]
    y = [round(lim((.5 - Y[j]) * rel[1] * Z[j], rel[1], Z[j]), 4) for j in (0, 1)]
    return {"s": Z, "x": x, "y": y, "rz": rz, "ease": ease}

def plano(src, dur, en=0, v=None, h=None, lk=NOCHE, rel=REL, **k):
    """v / h = (u, v, s) del encuadre vertical y del horizontal."""
    u, y, s = (v if V else h) or v or h
    p = {"src": f"src/{src}.mp4", "in": en, "dur": dur, "look": lk, "cam": cam(u, y, s, rel, k.pop("rz", 0), k.pop("ease", "linear")),
         "post": [dict(HALO)] + k.pop("post", [])}
    p.update(k)
    S.append(p)
    return p

def negro(dur, **k):
    p = {"scene": "jw_negro", "dur": dur, "post": [], **k}
    S.append(p)
    return p

def sobre(plano_, pts, q=.08, rel=REL):
    """Pasa puntos de la toma (0..1) al cuadro ya encuadrado, para que un trazo caiga justo sobre la persona."""
    c = plano_["cam"]
    m = lambda a: a[0] + (a[1] - a[0]) * q
    z = m(c["s"])
    return [[round(.5 + (a - .5) * rel[0] * z + m(c["x"]), 4), round(.5 + (b - .5) * rel[1] * z + m(c["y"]), 4)] for a, b in pts]

roja = lambda *pal, **k: {"type": "jw_palabra", "color": ROJO, "peso": "SemiBold", "halo": .06, "palabras": [list(x) for x in pal], **k}
def pluma(texto, x, y, alto, start=0, **k):
    """Letra de diario: letra por letra con variación, a dos cuadros por dibujo."""
    return {"type": "jw_manuscrita", "texto": texto, "fuente": "pluma", "suelto": 1, "color": BLANCO, "x": x, "y": y, "alto": alto,
            "start": start, "vel": 20, "garabato": 2, **k}
def trazo(tipo, x, y, w, h, start=0, frames=10, **k):
    return {"type": "jw_trazo", "tipo": tipo, "x": x, "y": y, "w": w, "h": h, "start": start, "frames": frames, "color": BLANCO, **k}

# ================================================================== 1 · gancho: cuatro cortes en menos de un segundo
BORDE = {"type": "jw_vineta", "pre": True, "x": .5, "y": .5, "rx": .62 if V else .56, "ry": .2 if V else .26, "suave": .9}   # funde a negro el filo de la toma
plano("reloj", 9, .2, (.595, .42, [.86, .79]), (.60, .42, [1.7, 1.5]), RELOJ, rz=[-6, -3], ease="out", fx={"zblur": [.10, 0], "gain": 1.45}, post=[BORDE] if V else [])
plano("mirada", 7, 1.0, (.60, .40, [1.7, 1.95]), (.60, .40, [2.3, 2.6]), NOCHE)
S.append({"src": "black", "color": "#030100", "dur": 2, "post": []})
plano("reloj", 5, 1.95, (.60, .42, [1.75, 1.7]), (.60, .42, [3.2, 3.1]), RELOJ, rz=4, fx={"gain": [1.8, 1.1]},
      gfx=[{"type": "jw_garabatos", "gordo": True, "n": 3, "grosor": 3, "opacity": .9, "color": BLANCO, "region": [.3, .3, .7, .7], "seed": 7}])

# ================================================================== 2 · las doce: la pluma encierra la hora
plano("reloj", 38, 2.2, (.60, .42, [.60, .66]), (.60, .42, [1.0, 1.08]), RELOJ, fx={"gain": 1.5 if V else 1.2}, post=[BORDE] if V else [], gfx=[
    trazo("circulo", .5 if V else .56, .5 if V else .44, .8 if V else .42, .16 if V else .42, 3, 12, seed=4, fade_out=4, giro=-6),
    pluma("otra vez.", .5 if V else .5, .335 if V else .84, .074, 13, fade_out=5, seed=2, grosor=1)])

# ================================================================== 3 · la cama desde arriba: el plano más largo, casi quieto
plano("cama", 45, 1.5, (.60, .40, [1.12, 1.22]), (.56, .46, [1.06, 1.14]), NOCHE, gfx=[
    {"type": "jw_palabra", "modo": "acumula", "start": 8, "color": "#ffffff", "cap": .022, "x": .5, "y": .69 if V else .84, "halo": .25,
     "palabras": [[0, "NO"], [6, "TE"], [11, "FALTA"], [20, "SUEÑO."]]}])

# ================================================================== 4 · una palabra roja por idea, dos planos por palabra
AIRE = {"gain": 1.45}
def palabra(w, a, b_):
    """La palabra se queda quieta mientras el plano de abajo corta: así se lee y a la vez no se detiene."""
    for src, dur, en, v, h, lk in (a, b_):
        plano(src, dur, en, v, h, lk, fx={"gain": 2.0} if src == "abrazo" else dict(AIRE) if lk is FRIO else {}, gfx=[roja((0, w))])

palabra("TE SOBRAN", ("techo", 16, .55, (.47, .46, [1.04, 1.12]), (.5, .46, [1.04, 1.1]), FRIO),
        ("cenital", 11, 1.15, (.47, .42, [1.1, 1.14]), (.5, .46, [1.1, 1.14]), NOCHE))
palabra("CUENTAS", ("ventana", 14, 1.75, (.585, .44, [1.06, 1.0]), (.56, .46, [1.12, 1.06]), look(.44)),
        ("laptop", 10, .9, (.68, .6, [1.15, 1.2]), (.62, .56, [1.15, 1.2]), FRIO))
palabra("PENDIENTES", ("telefono", 13, 2.5, (.68, .5, [1.0, 1.06]), (.60, .5, [1.06, 1.12]), FRIO),
        ("almohada", 10, .7, (.62, .42, [1.12, 1.16]), (.56, .36, [1.22, 1.26]), look(.72, .9)))
palabra("DISCULPAS", ("mirada", 16, 1.9, (.585, .46, [1.02, 1.08]), (.54, .48, [1.04, 1.1]), PIEL),
        ("manos_cara", 11, .5, (.56, .42, [1.12, 1.18]), (.54, .44, [1.12, 1.18]), look(.52, .7)))
palabra("MIEDOS", ("abrazo", 12, .7, (.78, .45, [1.1, 1.16]), (.64, .46, [1.12, 1.18]), FRIO),
        ("perfil", 15, 1.75, (.48, .46, [1.0, 1.05]), (.52, .5, [1.03, 1.08]), look(.5, .7)))
# segunda vuelta en eco: los mismos planos, más cerca y de tres cuadros
for j, (c, en, u, y, w, lk) in enumerate([("ventana", 2.2, .60, .40, "CUENTAS", look(.44)), ("telefono", 3.3, .66, .42, "PENDIENTES", FRIO),
                                          ("mirada", 3.0, .60, .42, "DISCULPAS", PIEL), ("perfil", 2.3, .50, .42, "MIEDOS", look(.5, .7))]):
    plano(c, 3, en, (u, y, 1.5 + .12 * j), (u, y, 1.7 + .14 * j), lk, rz=[-3, 3][j % 2], fx={"zblur": .05 + .03 * j, "gain": 1.45 if lk is FRIO else 1.1}, gfx=[roja((0, w))])
S.append({"src": "black", "color": "#020000", "dur": 4, "post": []})

# ================================================================== 5 · deja el celular y prende la luz: dos parpadeos y se queda
VELA = look(1.05, .9, "#ffd9a8", "#c9591a", "#4a1606")
prende = [(2, [.5, .9]), (3, [.03, .02]), (2, [1.05, .9]), (2, [.05, .03]), (19, [1.08, 1.0])]
t = .35
for n, g in prende:
    plano("buro", n, round(t, 3), (.5, .5, [1.0, 1.0]), (.5, .565, [.42, .42]), VELA, rel=(1.0, 1.0) if V else (1.0, 3.1605), fx={"gain": g},
          post=[] if V else [{"type": "tc_piso", "pre": True, "lado": "der", "y0": .595, "y1": .70, "color": "#030100"},
                             {"type": "tc_piso", "pre": True, "lado": "izq", "y0": .405, "y1": .30, "color": "#030100"}])   # apaisado: la lámpara entera, sola en lo negro
    t += n / 24
if V:
    plano("sala_v", 17, 1.0, v=(.5, .5, [1.0, 1.05]), lk=look(.72, .72, "#ffd9a0", "#c9591a", "#541a06"), rel=(1.0, 1.0))
else:
    plano("sala_h", 17, 4.6, h=(.47, .5, [1.06, 1.12]), lk=look(.72, .72, "#ffd9a0", "#c9591a", "#541a06"))
S[-1]["gfx"] = []

# ================================================================== 6 · la frase en columna sobre la silueta
PERFIL = [(.406, .015), (.391, .077), (.385, .139), (.378, .2), (.356, .244), (.334, .275), (.327, .29), (.332, .312), (.347, .327), (.345, .347), (.336, .375),
          (.345, .398), (.334, .417), (.341, .44), (.341, .478), (.347, .509), (.378, .528), (.412, .552), (.43, .602), (.456, .671), (.477, .733),
          (.479, .775), (.46, .833), (.443, .926), (.431, .99)]                  # frente, nariz, labios, cuello: medido sobre la toma
col = plano("lampara", 78, 2.2, (.415, .5, [1.0, 1.07]), (.5, .5, [1.0, 1.06]), LAMPARA)
col["gfx"] = [
    {"type": "jw_trazo", "tipo": "puntos", "puntos": sobre(col, PERFIL), "frames": 13, "dur": 22, "borra": 7, "color": BLANCO, "grosor": .003, "seed": 6},
    {"type": "jw_columna", "palabras": ["TU", "CABEZA", "REPITE", "LO QUE", "TEME", "OLVIDAR"], "entradas": [17, 24, 32, 42, 49, 57],
     "y0": .15 if V else .12, "paso": .128 if V else .152, "cap": .0208, "x": .56 if V else .53}]

# ================================================================== 7 · látigo de cuadernos y la mano que escribe, ya bajo la lámpara
NOCTURNA = look(.92, .94, "#ffd9a8", "#cf5f1f", "#521806")
def lampara(src, dur, en, enc, poza, rel=REL, **k):
    p = {"scene": "jw_bajo_lampara", "src": f"src/{src}.mp4", "in": en, "dur": dur, "encuadre": cam(*enc, rel), "poza": poza, "look": NOCTURNA,
         "post": [dict(HALO)] + k.pop("post", []), **k}
    S.append(p)
    return p

plano("pluma", 5, 1.0, ([.75, .55], .6, 1.25), ([.7, .5], .6, 1.5), look(1.3, .94, "#ffd3a0", "#c25a20", "#4a1606"), fx={"mblur": [.14, .02]})
lampara("resorte", 7, .8, (.60, .42, [1.05, 1.1]) if V else (.58, .45, [1.05, 1.1]), [.45, .5, .75, .42] if V else [.5, .45, .5, .7])
lampara("renglones", 5, .1, ([.60, .66], .5, 1.3) if V else ([.55, .62], .5, 1.3), [.5, .5, .8, .45] if V else [.55, .5, .5, .7])
if V:
    lampara("diario_v", 46, .6, (.5, .5, [1.0, 1.08]), [.52, .64, .85, .40], (1.0, 1.0))
else:
    lampara("diario_h", 46, .6, (.36, .92, [2.3, 2.45]), [.48, .62, .55, .75])
S[-1]["gfx"] = [roja((0, "ASÍ QUE"), (13, "DÁSELO"), (25, "AL PAPEL."), y=.42 if V else .24)]
lampara("renglones", 18, 1.4, (.55, .5, [1.0, 1.06]) if V else (.62, .5, [1.0, 1.06]), [.5, .48, .8, .42] if V else [.6, .5, .5, .7])

# ================================================================== 8 · la lista: se anota y se tacha
lista = negro(54)
G = lista["gfx"] = []
ys = [.265, .40, .535, .67] if V else [.19, .40, .61, .82]
xs = [.42, .53, .46, .58] if V else [.36, .55, .42, .62]
an = [.54, .80, .70, .50] if V else [.22, .33, .29, .21]
for j, w in enumerate(["cuentas", "pendientes", "disculpas", "miedos"]):
    G.append(pluma(w, xs[j], ys[j], .092, j * 7, vel=44, garabato=2, seed=11 + j, fade_out=4, grosor=1))
    G.append(trazo("tacha", xs[j], ys[j], an[j], .045 if V else .08, 33 + j * 4, 5, color=ROJO, grosor=.0038, seed=3 + j, fade_out=4))
G.append({"type": "jw_garabatos", "start": 2, "dur": 26, "n": 2, "opacity": .3, "color": BLANCO, "region": [.08, .16, .92, .8], "seed": 5})

# ================================================================== 9 · firma: la misma palabra en varias manos, y se cierran los ojos
negro(40, gfx=[{"type": "jw_firma", "texto": "suéltalo", "fuente": "pluma", "suelto": 1, "seed": 5, "alto": .118, "y": .47, "acento": ROJO, "color": BLANCO,
                "guion": [["garabato", 4], ["fina", 12], ["fina", 2, "firma", 1.9], ["fina", 2, "mano", 1.15], ["tenue", 2], ["fina", 2, "rapida", 1.5],
                          ["roja", 2, "firma", 2.6], ["fina", 2, "mano", 1.4], ["fina", 12]]},
               {"type": "jw_garabatos", "start": 4, "dur": 32, "n": 2, "opacity": .4, "color": BLANCO, "region": [.08, .22, .92, .78], "seed": 9}])
S[-1]["post"] = [{"type": "jw_tinta", "start": a, "dur": 2, "papel": "#e0641a" if AILAB else "#d2400f"} for a in (16, 24)]
plano("cierra", 52, 1.9, (.555, [.5, .62], [1.06, 1.2]), (.53, [.5, .58], [1.06, 1.16]), look(.62, .72, "#ffd9a8", "#c25f24", "#4a1808"), ease="inout",
      tout={"type": "fadeout", "frames": 9, "to": 1.0}, gfx=[
    pluma("buenas noches.", .5, .72 if V else .84, .066, 10, vel=18, seed=21, fade_out=8, grosor=1)])

edl = {"w": W, "h": H, "fps": 24, "finish": FIN, "shots": S}
out = "edl.json" if V else "edl_ailab_169.json" if AILAB else "edl_169.json"
if V and AILAB:
    out = "edl_ailab.json"
json.dump(edl, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(out + ":", sum(s["dur"] for s in S), "cuadros,", len(S), "planos,", round(sum(s["dur"] for s in S) / 24, 1), "s")
