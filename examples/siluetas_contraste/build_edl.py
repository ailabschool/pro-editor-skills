"""Ejemplo siluetas_contraste: «Medio segundo». 18 s (449 cuadros a 25 fps, el ritmo del reel) sobre lo que dura una patada y
todo lo que pasa antes. Une las dos familias del estilo: blanco y negro de 1 bit (De7QfA0T7fO) y silueta negra sobre rojo con
ventanas (DdpGgJpO6Gs). Tomas filmadas sobre negro; no vienen en el repo: python3 ../../kit/material.py .

Uso:  python3 build_edl.py [--formato 16:9] [--ailab]  -> edl.json · edl_169.json · edl_ailab.json · edl_ailab_169.json
"""
import json, sys

AILAB = "--ailab" in sys.argv
H = "16:9" in sys.argv
BANDA = [.3167, .6833]                                 # franja medida: los planos claros y los acercamientos, en vertical
ROJO = dict(rojo="#ff7a1a", tope="#ffa04a") if AILAB else dict(rojo="#cf121a", tope="#e2261f")
LETRA = "Bold" if AILAB else "fonts/kt/Archivo-var.ttf"
shots, gfx, T = [], [], [0]


def add(dur, **s):
    shots.append(dict(s, dur=dur, clean=True, look="none")); T[0] += dur


# caja de cada persona en su toma: centro x, arriba y pies (fracción), medidos con el mate
CAJA = {"el_patada": (.57, .41, .975), "ella_patada": (.712, .30, .934), "el_guardia": (.48, .375, .978), "ella_guardia": (.54, .45, .998),
        "el_saluda": (.485, .109, .995)}


def P(c, t, alto, x, pie, **k):
    """Persona de pie: `alto` de la persona y `pie` en fracción del lienzo; t: segundo o [[cuadro, segundo], …]."""
    cx, a, b = CAJA[c]
    q = {"tiempo": t} if isinstance(t, list) else {"in": t}
    return dict(src=f"src/{c}.mp4", alto=round(alto / (b - a), 4), ancla=[cx, b], x=x, y=pie, **q, **k)


def C(c, t, alto, x, y, ancla=(.5, .5), cierra=.07, **k):
    """Acercamiento: el cuadro de la toma mide `alto` veces el lienzo y su punto `ancla` cae en x, y."""
    return dict(src=f"src/{c}.mp4", **{"in": t}, alto=alto, ancla=list(ancla), x=x, y=y, mate=dict(cierra=cierra, tapa=1), **k)


def bit(dur, figs=(), fondo=0, llena=False, **k):
    """Plano de 1 bit. En vertical va en la franja; con `llena`, a cuadro completo."""
    if not H:
        k["banda"] = [0, 1] if llena else BANDA
    add(dur, scene="sa_figuras", fondo=fondo, figuras=list(figs), **k)


def rojo(dur, figs, patron, luna, suelo, cielo="cielo", t=1.0, **k):
    add(dur, scene="sa_silueta_reel", src=f"src/{cielo}.mp4", **{"in": t}, speed=.6, camara={"s": [1.05, 1.09]}, natural={"mapa": "cielo_gris"},
        curva=[2.45, .0135], figuras=figs, patron=patron, suelo=suelo, sol=dict(src="src/luna.mp4", disco=[.4766, .4102, .1954], **{"in": .2}, **luna), **ROJO, **k)


def V(x0, y0, x1, y1, dentro):
    return {"tipo": "rect", "x0": x0, "y0": y0, "x1": x1, "y1": y1, "dentro": dentro}


def txt(t, a, b, x=.5, y=None, negro=False, placa=False):
    if not H:
        x, negro = .5, False
    gfx.append(dict(type="sa_texto", text=t, start=a, dur=b - a, weight=LETRA, tracking=-.005, size=.050 if H else .0285,
                    **({"caja": "#000000"} if placa and H else {}), x=x, y=(y or .90) if H else .738, color="#0b0b0b" if negro else "#ffffff"))


# ═══ 0–58  Gancho en rojo: la pierna empieza a subir y no la dejamos llegar
if H:
    f, lu, su = [P("el_patada", [[0, .15], [43, .86], [57, .98]], .73, .64, .855)], dict(x=.31, y=.36, r=.20), dict(y=.835, curva=.03)
    vs = [V(.50, 0, .68, 1, "claro"), V(.44, .50, .90, 1, "negativo"), V(.52, .06, .92, .62, "color")]
else:
    f, lu, su = [P("el_patada", [[0, .15], [43, .86], [57, .98]], .52, .56, .705)], dict(x=.30, y=.245, r=.20), dict(y=.695, curva=.02)
    vs = [V(.36, 0, .66, 1, "claro"), V(.12, .46, .92, .80, "negativo"), V(.30, .14, .92, .47, "color")]
rojo(58, f, [[43, "silueta"]] + [[5, "silueta", v] for v in vs], lu, su)
txt("¿Cuánto dura una patada?", 5, 58, y=.905)

# ═══ 58–94  Tarjeta blanca: dos personas diminutas en guardia (las mismas que cierran bajo el sol)
LEJOS = (.27, .845) if H else (.155, .648)             # alto y pies en el cuadro completo
DX = (.435, .575) if H else (.35, .67)


def dos(t, card=False):
    al, pie = LEJOS
    if card and not H:
        al, pie = al / (BANDA[1] - BANDA[0]), (pie - BANDA[0]) / (BANDA[1] - BANDA[0])
    return [P("ella_guardia", t, al * .97, DX[0], pie, flip=True), P("el_guardia", t, al * 1.05, DX[1], pie)]


bit(36, dos(.1, True), 253, silueta=True)
txt("Menos que esta pregunta.", 61, 94, negro=True, y=.93 if H else None)

# ═══ 94–190  Lo de antes: negro, blanco, negro…
S = .66 if H else .5                                   # en horizontal la persona va a un lado y la frase al otro
L = .24
bit(16, [C("manos", .85, 1.0, S, .5, (.52, .5))], 0, tono=[14, 120, .75])
bit(14, [C("ella_saluda", .5, 1.04, .5 if H else .5, .5, (.5, .49))], 253, tono=[10, 130, .75])
bit(14, fondo={"src": "src/onda.mp4", "in": 1.45, "niveles": [.10, .42]})
txt("Lo largo es lo de antes.", 97, 110, L, .5)
txt("Lo largo es lo de antes.", 110, 138, .5, .90, placa=True)
bit(18, [P("el_saluda", .45, .84, S, .95) if H else P("el_saluda", .45, .62, .5, .70)], 0, llena=True, tono=[8, 135, .85])
txt("El saludo.", 139, 156, L, .5)
bit(16, fondo={"src": "src/nubes.mp4", "in": .3, "speed": 2.0, "niveles": [.10, .50]})
txt("El aire.", 157, 172, .5, .90, placa=True)
bit(18, [C("distancia", .55, 1.0, .5, .5, (.36, .5))], 0, tono=[8, 135, .85])
txt("La distancia.", 173, 190, .74 if H else .5, .28)

# ═══ 190–263  Aguantar: la mirada quieta contra todo lo que empuja
bit(14, [C("puno", .05, 1.35, S, .55, (.50, .45))], 0, tono=[10, 95, .8])
txt("Y no moverte", 191, 204, L, .5)
LT = dict(scene="sa_letreros", palabra="YA", acumula=True, cada=2)
if not H:
    LT["banda"] = BANDA
add(7, **LT, de=0, max=4)
bit(10, [C("puno", .30, 3.4, .5, .5, (.495, .385))], 0, tono=[8, 85, .8])
bit(8, fondo={"src": "src/onda.mp4", "in": .75, "niveles": [.05, .55]})
txt("cuando todo te empuja.", 221, 253, .5, .90, placa=True)
bit(8, [C("manos", .1, 3.4, .5, .5, (.5, .345))], 0, tono=[8, 95, .8])
add(7, **LT, de=3, max=9)
bit(9, fondo={"src": "src/onda.mp4", "in": 1.02, "niveles": [.10, .45]})
add(10, scene="sa_contador", cuenta=[0, 0], rotulo="TIEMPO REAL", **({} if H else {"banda": BANDA}))

# ═══ 263–276  La patada, a su velocidad: 13 cuadros
bit(13, [P("ella_patada", [[0, 1.24], [12, 1.74]], .74 if H else .60, .5, .80 if H else .69)], 0, llena=True, tono=[8, 125, .8])
gfx.append(dict(type="sa_reloj", start=263, dur=24, corre=13, cuenta=[0, 50], x=.5, y=.905 if H else .738, size=.050 if H else .030))

# ═══ 276–336  Rojo: el mismo instante, detenido
if H:
    f = [P("ella_patada", [[0, 1.74], [59, 1.90]], .67, .275, .85), P("el_patada", [[0, 1.24], [59, 1.72]], .80, .73, .86)]
    lu, su = dict(x=.50, y=.30, r=[.215, .235]), dict(y=.835, curva=.03)
    vs = [V(.40, 0, .60, .82, "claro"), V(.10, .34, .52, 1, "negativo"), V(.46, .04, .97, .74, "color")]
else:
    f = [P("ella_patada", [[0, 1.74], [59, 1.90]], .335, .235, .70), P("el_patada", [[0, 1.24], [59, 1.72]], .39, .74, .705)]
    lu, su = dict(x=.47, y=.285, r=[.23, .25]), dict(y=.695, curva=.02)
    vs = [V(.34, 0, .66, 1, "claro"), V(.02, .42, .60, .80, "negativo"), V(.40, .22, .98, .62, "color")]
rojo(60, f, [[45, "silueta"]] + [[5, "silueta", v] for v in vs], lu, su, t=2.6)
txt("Medio segundo.", 287, 336, y=.905)

# ═══ 336–449  Lejos: el cielo como es, ventanas, rojo otra vez
al, pie = LEJOS
lu, su = (dict(x=.505, y=.40, r=.13), dict(y=pie - .008, curva=.02)) if H else (dict(x=.51, y=.33, r=.17), dict(y=pie - .004, curva=.012))
vs = [V(.40, .55, .61, .90, "silueta"), V(.24, .38, .78, .95, "silueta"), V(0, .22, 1, .86, "silueta")] if H else \
     [V(.26, .47, .76, .67, "silueta"), V(.10, .38, .92, .76, "silueta"), V(0, .22, 1, .84, "silueta")]
rojo(113, dos(.1), [[49, "color"]] + [[5, "color", v] for v in vs] + [[49, "silueta"]], lu, su, t=.2)
txt("Y otra vez," if not AILAB else "Comenta «YA»", 344, 366, y=.93)
txt("quietos." if not AILAB else "y síguenos.", 366, 396, y=.93)

assert T[0] == 449, T[0]
edl = {"w": 1920 if H else 1080, "h": 1080 if H else 1920, "fps": 25, "finish": {"vignette": 0, "grain": 0, "bloom": 0, "soft": 0, "ca": 0, "cap": 1},
       "shots": shots, "gfx": gfx}
out = ("edl_ailab" if AILAB else "edl") + ("_169" if H else "") + ".json"
json.dump(edl, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(out, T[0], "cuadros", round(T[0] / 25, 2), "s")
