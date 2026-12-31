"""Mini-biografía de 24 s (24 fps): la computadora, desde que nació con 27 toneladas hasta que duerme contigo.
Usa las técnicas medidas en el reel DfnpMzdP3nC con tema, texto y material propios (ver CREDITS.md).

  A   palabra gigante por golpe; las tiras son la foto en azul                             bt_palabra_gigante
  B   foto a pantalla, nombre y edad junto al sujeto                                              bt_foto + bt_etiqueta
  C   dos fotos en marco sobre negro con bloque                                            bt_foto + bt_bloque
  D   cuatro recortes entran uno por palabra, con el texto enorme detrás y una franja azul bt_recorte
  E   película de 1956 a color: el bloque cruza el corte                                   bt_foto (video) + bt_bloque
  F   marco que entra deslizando + edad                                           bt_foto + bt_etiqueta
  G   película del Apolo + bloque gris → blanco; corte y texto detrás del astronauta       bt_foto (video), bt_detras
  H   barra de carga y sitio antiguo                                                       bt_carga, bt_sitio
  I   tres tomas filmadas de hoy; el bloque se arma palabra por palabra y cruza cortes   bt_foto (video) + bt_bloque (raíz)
  J   tres planos de gente con rótulo al centro que cambia con el corte                    bt_foto (video) + bt_bloque
  K   mano filmada sobre blanco: en la pantalla del celular, la foto del principio         bt_croma + bt_bloque
  L   botón + cursor y cierre negro                                                        bt_boton, bt_cierre

Uso:  python3 ../../kit/material.py .               -> baja y corta las tomas de hoy (una sola vez)
      python3 build_edl.py                          -> edl.json        (1920x1080)
      python3 build_edl.py --formato 9:16           -> edl_916.json    (1080x1920)
      python3 build_edl.py --ailab [--formato 9:16] -> edl_ailab.json / edl_ailab_916.json
      python3 ../../kit/proedit.py edl.json out.mp4        (o --still 150 s.png)
Los tamaños (em) no cambian entre formatos: el plugin los mide contra el lado corto. Cambian posiciones, cajas y encuadres: F(16:9, 9:16).
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
AILAB = "--ailab" in sys.argv
FMT = sys.argv[sys.argv.index("--formato") + 1] if "--formato" in sys.argv else "16:9"
V = FMT == "9:16"
def F(h, v):                                           # valor para 16:9 / para 9:16
    return v if V else h

# ---- estilo
PESO = "ExtraBold" if AILAB else "Inter-Bold"          # Montserrat ExtraBold apretada / Inter Bold
TR = -0.06 if AILAB else -0.075                        # palabras gigantes
TRB = TR + 0.015                                       # bloques y etiquetas
ACENTO = "#ff7a1a" if AILAB else "#ffffff"             # etiquetas y palabras clave
K = 0.9 if AILAB else 1.0                              # Montserrat es más ancha: 10 % menos de cuerpo
LIMPIO = {"vignette": 0, "grain": 0, "bloom": 0, "soft": 0, "ca": 0, "cap": 1.0}
ARCHIVO = {"stops": [[0, "#0a0807"], [0.5, "#8b7a68"], [1, "#fbf3e4"]], "mix": 1, "gamma": 0.95}   # foto de archivo, papel cálido
NOCHE = {"stops": [[0, "#03050c"], [0.55, "#1c2c4c"], [1, "#b9c8e4"]], "mix": 0.72, "gamma": 1.15}  # azul noche: el texto manda
MARCO = [0.06, 0.15, 0.88, 0.36]                       # marco de foto en vertical (el bloque va debajo)

def base(**kw):
    d = {"look": "none", "finish": LIMPIO, "clean": True}
    d.update(kw)
    return d

def bloque(lineas, x, y, size, dur, start=0, **kw):
    d = {"type": "bt_bloque", "start": start, "dur": dur, "lineas": lineas, "x": x, "y": y, "size": round(size * K, 4),
         "paso": round(size * 0.89, 4), "peso": PESO, "tracking": TRB}
    d.update(kw)
    return d

shots = []
EM = F(0.092, 0.112)                                   # renglón medido en el reel: 9.2 % del alto (en celular, 11 % del ancho)
FILM = {"contraste": 1.16, "pivote": 70, "sat": .92}   # película a color: un punto más de contraste
HOY = {"stops": [[0, "#030509"], [0.5, "#4f5f78"], [1, "#eef2f8"]], "mix": 0.28, "contraste": 1.28, "pivote": 52, "sat": .95}   # tomas de hoy: una sola noche
CLARO = dict(HOY, contraste=1.12, pivote=120, mix=.22)

def video(src, dur, ini, rec=(0.5, 0.5, 1.0), empuje=(1.0, 1.05), look=HOY, **k):
    return base(scene="bt_foto", dur=dur, src="src/" + src, pantalla=True, look_foto=look, recorte=list(rec), empuje=list(empuje), **dict({"in": ini}, **k))

def centro(texto, dur, y=F(0.87, 0.70), size=None, start=0):   # rótulo corto centrado, bajo las caras (el reel encadena una frase así)
    size = size or F(0.085, 0.10)
    from PIL import ImageFont
    f = ImageFont.truetype(os.path.join(HERE, "..", "..", "kit", "fonts", "Montserrat-ExtraBold.ttf" if AILAB else "Inter-var.ttf"), 200)
    if not AILAB:
        f.set_variation_by_axes([14 if x.get("name") in (b"Optical Size", "Optical Size") else 700 for x in f.get_variation_axes()])
    an = (f.getlength(texto) / 200 + TRB * len(texto)) * size * K * (1080 if V else 1080) / (1080 if V else 1920)
    return bloque([texto], round(0.5 - an / 2, 4), y, size, dur, start, modo="palabras", ritmo=0)

# ---- A: el primer cuadro es la miniatura: palabra completa sobre la máquina en azul (6 cuadros); luego solo tiras
AL = 0.335 * K                                         # alto de mayúscula de la palabra larga (cabe en 0.86 del ancho sin aplastarse)
shots.append(base(scene="bt_palabra_gigante", dur=40, peso=PESO, tracking=TR, foto="src/eniac.jpg", foto_gamma=1.25,
    foco=F([0.5, 0.36], [0.70, 0.5]), suave=0.8,
    estados=[
        {"f": 0,  "texto": "Pesaba",     "alto": AL, "x": 0.07, "y": 0.50, "lleno": True},
        {"f": 6,  "texto": "Pesaba",     "alto": AL, "x": 0.07, "y": 0.50, "tiras": [[0.0, 0.31]]},
        {"f": 9,  "texto": "Pesaba",     "alto": AL, "x": 0.07, "y": 0.50, "tiras": [[0.72, 0.28]]},
        {"f": 12, "texto": "2",          "alto": 0.667 * K, "x": F(0.18, 0.09), "y": 0.50, "tiras": [[0.555, 0.07]], "plano": True},
        {"f": 15, "texto": "27",         "alto": 0.667 * K, "x": F(0.18, 0.09), "y": 0.50, "tiras": [[0.80, 0.20]]},
        {"f": 19, "texto": "27",         "alto": 0.667 * K, "x": F(0.18, 0.09), "y": 0.50, "tiras": [[0.0, 0.13]]},
        {"f": 22, "texto": "tone",       "alto": 0.25 * K, "x": 0.07, "y": 0.50, "tiras": [[0.60, 0.07]], "plano": True},
        {"f": 25, "texto": "tonela",     "alto": 0.25 * K, "x": 0.07, "y": 0.50, "tiras": [[0.0, 1.0, 0.86, 0.14]]},
        {"f": 28, "texto": "toneladas.", "alto": 0.25 * K, "x": 0.07, "y": 0.50, "tiras": [[0.0, 1.0, 0.0, 0.14]]},
        {"f": 34, "texto": "toneladas.", "alto": 0.25 * K, "x": 0.07, "y": 0.50, "tiras": [[0.88, 0.12]]},
    ]))
# ---- B: la protagonista a pantalla; la flecha y el nombre aparecen con el corte
shots.append(base(scene="bt_foto", dur=30, src="src/eniac.jpg", pantalla=True, look_foto=ARCHIVO,
    recorte=F([0.5, 0.42, 1.0], [0.36, 0.5, 1.0]), empuje=[1.0, 1.10], foco={"x": F(0.45, 0.5), "w": F(0.46, 0.62), "blur": 9}, velo={"lado": "abajo", "hasta": 0.5, "fuerza": 0.55},
    gfx=[{"type": "bt_etiqueta", "start": 0, "dur": 30, "de": F([0.31, 0.735], [0.36, 0.68]), "a": F([0.40, 0.47], [0.50, 0.50]), "comba": 0.30, "trazo": 2,
          "etiqueta": "ENIAC, 0 años", "size": EM * K, "et_x": F(0.14, 0.10), "et_y": F(0.84, 0.745), "peso": PESO, "tracking": TRB, "et_color": ACENTO}]))
# ---- C: dos detalles en marco sobre negro (corte seco) con su bloque
shots.append(base(scene="bt_foto", dur=24, src="src/eniac.jpg", look_foto=ARCHIVO, caja=F([0.32, 0.10, 0.60, 0.80], MARCO), rz=-0.6,
    recorte=F([0.79, 0.36, 2.0], [0.74, 0.36, 1.9]), empuje=[1.0, 1.10], velo=F({"lado": "izq", "hasta": 0.5, "fuerza": 0.7}, None),
    gfx=[bloque(["Nació en 1946", "con 18,000", "bulbos"], F(0.20, 0.06), F(0.60, 0.585), EM, 24, modo="palabras", ritmo=0)]))
shots.append(base(scene="bt_foto", dur=18, src="src/eniac.jpg", look_foto=ARCHIVO, caja=F([0.10, 0.07, 0.62, 0.84], MARCO), rz=0.7,
    recorte=F([0.50, 0.72, 2.3], [0.50, 0.72, 2.2]), empuje=[1.10, 1.0], velo=F({"lado": "abajo", "hasta": 0.45, "fuerza": 0.55}, None),
    gfx=[bloque(["y llenaba", "un cuarto."], F(0.60, 0.06), F(0.74, 0.585), EM, 18, modo="palabras", ritmo=0)]))
# ---- D: cada palabra trae a una persona con una pieza más chica; el azul, solo en una franja
shots.append(base(scene="bt_recorte", dur=32, src="src/partes.jpg", peso=PESO, tracking=TR, look_foto={"stops": [[0, "#07070b"], [0.5, "#85858c"], [1, "#ffffff"]], "mix": 1, "gamma": 0.92},
    mates=[{"mate": f"src/partes_{n + 1}.png", "f": f} for n, f in enumerate((2, 8, 14, 20))], sombra=0, franja=F([0.66, 0.27], [0.62, 0.30]),
    foto_caja=F([0.300, 0.105, 0.70], [-0.03, 0.50, 1.0]), size=F(0.15, 0.17) * K, empuje=[1.0, 1.07], seed=5, vela=0.62,
    lineas=F([{"f": 2, "texto": "cada", "x": 0.06, "y": 0.36}, {"f": 8, "texto": "año", "x": 0.06, "y": 0.49},
              {"f": 14, "texto": "más", "x": 0.06, "y": 0.62}, {"f": 20, "texto": "chica.", "x": 0.06, "y": 0.75}],
             [{"f": 2, "texto": "cada", "x": 0.07, "y": 0.185}, {"f": 8, "texto": "año", "x": 0.07, "y": 0.28},
              {"f": 14, "texto": "más", "x": 0.07, "y": 0.375}, {"f": 20, "texto": "chica.", "x": 0.07, "y": 0.47}])))
# ---- E: película a color de 1956; el bloque (raíz) funde y cruza el corte
shots.append(video("consola_radar.mp4", 18, 0.6, F((0.5, 0.52, 1.06), (0.60, 0.5, 1.0)), look=FILM))
shots.append(video("sala_radar.mp4", 30, 0.4, F((0.5, 0.50, 1.02), (0.36, 0.5, 1.0)), look=FILM, velo={"lado": "abajo", "hasta": 0.5, "fuerza": 0.5}))
# ---- F: el marco entra deslizando (lineal) y en el cuadro 14 llega la edad
shots.append(base(scene="bt_foto", dur=30, src="src/control.jpg", look_foto=ARCHIVO, caja=F([0.20, 0.059, 0.60, 0.88], [0.06, 0.15, 0.88, 0.50]), rz=1.0,
    recorte=F([0.5, 0.5, 1.0], [0.62, 0.6, 1.15]), empuje=[1.0, 1.07], velo={"lado": "abajo", "hasta": 0.45, "fuerza": 0.7},
    entra={"tipo": "desliza", "dx": F(-0.80, -0.95), "cuadros": 15, "curva": "linear"},
    gfx=[{"type": "bt_etiqueta", "start": 13, "dur": 17, "de": F([0.335, 0.75], [0.28, 0.655]), "a": F([0.47, 0.60], [0.50, 0.52]), "comba": 0.30, "trazo": 2,
          "etiqueta": "23 años", "size": EM * K, "et_x": F(0.255, 0.12), "et_y": F(0.86, 0.735), "peso": PESO, "tracking": TRB, "et_color": ACENTO}]))
# ---- G: el astronauta en película a color; bloque que funde de gris a blanco. Corte a la foto con el texto detrás del casco
shots.append(video("astronauta.mp4", 38, 0.2, F((0.5, 0.42, 1.0), (0.27, 0.5, 1.0)), look={"contraste": 1.1, "pivote": 90, "sat": .6}, velo={"lado": "abajo", "hasta": 0.62, "fuerza": 0.72},
    gfx=[bloque(["Con menos memoria", "que una foto", "de tu celular"], F(0.081, 0.07), F(0.68, 0.60), EM, 38, modo="fade", cuadros=14)]))
shots.append(base(scene="bt_detras", dur=24, src="src/luna.jpg", mascara="src/luna_mate.png", peso=PESO, tracking=TR, caja=[0.0, 0.0, 1.0, 1.0],
    recorte=F([0.60, 0.30, 1.18], [0.235, 0.33, 1.55]), empuje=[1.0, 1.08], size=F(0.2, 0.17) * K, paso=F(0.178, 0.151), x=F(0.40, 0.07), y0=F(0.235, 0.165),
    lineas=[{"f": 0, "texto": "llegó"}, {"f": 6, "texto": "a la Luna."}]))
# ---- H: barra de carga y una página de los noventa, dibujada por código (también hay estilos "tienda" y "portal")
shots.append(base(scene="bt_carga", dur=14, texto="CARGANDO", por_paso=14.5, **({"color": "#ff7a1a"} if AILAB else {})))
shots.append(base(scene="bt_sitio", dur=28, estilo="panel", titulo="Mi perfil", seed=9, caja=F([0.47, 0.06, 0.48, 0.88], [0.06, 0.15, 0.88, 0.42]), acento="#2a6f8f", alto_pagina=1.0,
    secciones=[{"titulo": "Datos", "renglones": ["Nombre", "Nací en", "Peso al nacer"], "campos": ["ENIAC", "1946", "27 toneladas"]},
               {"titulo": "Gustos", "renglones": ["Me gusta", "Me da miedo", "Mi sueño"], "campos": ["contar", "el café derramado", "caber en una bolsa"]},
               {"titulo": "Amistades", "renglones": ["Mejor amiga", "Me visita"], "campos": ["la calculadora", "quien me limpia"]}]))
# ---- I: tres tomas de hoy, solo manos y espaldas; el bloque (raíz) suma palabras y cruza los cortes
shots.append(video("juego_manos.mp4", 24, 0.4, F((0.5, 0.5, 1.0), (0.44, 0.5, 1.0))))
shots.append(video("programa.mp4", 18, 0.2, F((0.5, 0.5, 1.0), (0.42, 0.5, 1.0))))
shots.append(video("teclado.mp4", 24, 0.6, F((0.5, 0.5, 1.0), (0.48, 0.5, 1.0))))
# ---- J: rótulo corto al centro; cambia con el corte
shots.append(video("escalera.mp4", 16, 0.4, F((0.5, 0.45, 1.0), (0.45, 0.5, 1.0)), look=CLARO, velo={"lado": "abajo", "hasta": F(0.45, 0.6), "fuerza": 0.75}, gfx=[centro("Se hizo tan chiquita", 16)]))
shots.append(video("metro.mp4", 22, 0.4, F((0.5, 0.5, 1.0), (0.45, 0.5, 1.0)), look=CLARO, velo={"lado": "abajo", "hasta": F(0.45, 0.6), "fuerza": 0.75}, gfx=[centro("que viaja contigo", 22)]))
shots.append(video("cama.mp4", 32, 0.6, F((0.5, 0.5, 1.0), (0.46, 0.5, 1.0)), velo={"lado": "abajo", "hasta": F(0.45, 0.6), "fuerza": 0.75}, gfx=[centro("y duerme contigo.", 32)]))
# ---- K: mano filmada sobre blanco; adentro del celular está la foto del principio
shots.append(base(scene="bt_croma", dur=56, src="src/mano_celular.mp4", **{"in": 0.3}, flip=True, sigue=True, ancla=F([0.62, 0.5], [0.60, 0.5]), x=F(0.735, 0.56), y=F(0.50, 0.705), alto=F(1.02, 1.05),
    empuje=[1.0, 1.05], pantalla={"src": "src/eniac.jpg", "recorte": [0.40, 0.46, 1.0], "look_foto": ARCHIVO, "brillo": 1.06},
    gfx=[bloque(["Y hoy", "la traes", "en la mano."], F(0.085, 0.08), F(0.40, 0.235), F(0.115, 0.135), 56, modo="palabras", cuadros_palabra=[3, 8, 15, 20, 27, 31, 35],
                color="#0b0b0b", **({"resalta": {"mano": ACENTO}} if AILAB else {}))]))
# ---- L: botón + cursor (flecha → mano; clic) y cierre negro, texto pequeño centrado que cambia por corte
shots.append(base(scene="bt_boton", dur=13, texto="Seguir su historia", color="#ff7a1a" if AILAB else "#0d37f6", size=0.125,
    cursor={"puntos": F([[0, 0.60, 0.20], [9, 0.80, 0.60]], [[0, 0.52, 0.30], [9, 0.80, 0.435]]), "mano_desde": 2, "clic": 9, "alto": 0.13}))
textos = [{"f": 0, "texto": "¿Y qué va a ser" + F(" ", "\n") + "cuando sea grande?"},
          {"f": 26, "texto": "Comenta APRENDER y síguenos", "color": "#ff7a1a"} if AILAB else {"f": 26, "texto": "Eso lo decides tú."}]
shots.append(base(scene="bt_cierre", dur=48, textos=textos, size=F(0.054, 0.070), peso="SemiBold" if AILAB else "Inter-SemiBold"))

def inicio(cond):                                       # cuadro global donde empieza el primer plano que cumple
    n = 0
    for s in shots:
        if cond(s):
            return n
        n += s["dur"]
de = lambda nombre: inicio(lambda s: s.get("src") == "src/" + nombre)
gfx = [bloque(["A los 10 ya", "vigilaba el cielo."], F(0.081, 0.07), F(0.74, 0.62), EM, 44, start=de("consola_radar.mp4") + 4, modo="fade", cuadros=14),
       bloque(["A los 50", "se conectó."], F(0.085, 0.07), F(0.52, 0.66), F(0.105, 0.130), 26, start=inicio(lambda s: s.get("estilo") == "panel"),
              modo="palabras", cuadros_palabra=[0, 3, 6, 11, 15], **({"resalta": {"conectó": ACENTO}} if AILAB else {})),
       bloque(["Aprendió", "a jugar,", "a escribir", "y a no dormir."], F(0.081, 0.07), F(0.36, 0.30), EM, 66, start=de("juego_manos.mp4"), modo="palabras",
              cuadros_palabra=[3, 9, 13, 25, 29, 43, 46, 49, 53], **({"resalta": {"dormir": ACENTO}} if AILAB else {}))]

edl = {"w": F(1920, 1080), "h": F(1080, 1920), "fps": 24, "finish": LIMPIO, "shots": shots, "gfx": gfx, "captions": []}
SALIDA = ("edl_ailab" if AILAB else "edl") + F("", "_916") + ".json"
json.dump(edl, open(os.path.join(HERE, SALIDA), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(SALIDA + ":", sum(s["dur"] for s in shots), "cuadros;", "versión AI Lab School" if AILAB else "ejemplo")
