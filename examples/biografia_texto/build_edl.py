"""Mini-biografía de 22 s (528 cuadros, 24 fps): la computadora, desde que nació con 27 toneladas hasta que cabe en tu mano.
Usa las técnicas medidas en el reel DfnpMzdP3nC con tema, texto y material propios (ver CREDITS.md).

  A   0–43    palabra gigante por golpe; las tiras y el fondo son la foto en azul          bt_palabra_gigante
  B  44–77    foto a pantalla, flecha + nombre y edad                                      bt_foto + bt_flecha
  C  78–123   dos fotos en marco sobre negro con bloque                                    bt_foto + bt_bloque
  D 124–179   cuatro recortes entran uno por palabra, con el texto enorme detrás           bt_recorte
  E 180–195   barra de carga retro                                                         bt_carga
  F 196–235   marco que entra deslizando + flecha + edad en círculo                        bt_foto + bt_flecha
  G 236–297   bloque gris → blanco; corte y palabras enormes detrás del astronauta         bt_foto + bt_bloque, bt_detras
  H 298–351   sitio web antiguo a pantalla y en ventanas                                   bt_sitio
  I 352–407   el bloque se arma palabra por palabra y cruza dos cortes                     video + bt_foto + bt_bloque (raíz)
  J 408–469   recorte sobre blanco + remate                                                bt_logo (con tu PNG) + bt_bloque
  K 470–483   botón + cursor                                                               bt_boton
  L 484–527   cierre negro                                                                 bt_cierre

Uso:  python3 build_edl.py                          -> edl.json        (1920x1080)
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
# ---- A: el primer cuadro es la miniatura: palabra completa sobre la máquina en azul. Luego una palabra por golpe; la tira salta.
AL = 0.335 * K                                         # alto de mayúscula de la palabra larga (cabe en 0.86 del ancho sin aplastarse)
shots.append(base(scene="bt_palabra_gigante", dur=44, peso=PESO, tracking=TR, foto="src/eniac.jpg", foto_gamma=1.15,
    foco=F([0.5, 0.36], [0.70, 0.5]), suave=0.8,
    estados=[
        {"f": 0,  "texto": "Pesaba",     "alto": AL, "x": 0.07, "y": 0.50, "lleno": True},
        {"f": 7,  "texto": "Pesaba",     "alto": AL, "x": 0.07, "y": 0.50, "tiras": [[0.0, 0.31]]},
        {"f": 10, "texto": "Pesaba",     "alto": AL, "x": 0.07, "y": 0.50, "tiras": [[0.72, 0.28]]},
        {"f": 13, "texto": "2",          "alto": 0.667 * K, "x": F(0.18, 0.09), "y": 0.50, "tiras": [[0.555, 0.07]], "plano": True},
        {"f": 16, "texto": "27",         "alto": 0.667 * K, "x": F(0.18, 0.09), "y": 0.50, "tiras": [[0.80, 0.20]]},
        {"f": 20, "texto": "27",         "alto": 0.667 * K, "x": F(0.18, 0.09), "y": 0.50, "tiras": [[0.0, 0.13]]},
        {"f": 23, "texto": "tone",       "alto": 0.25 * K, "x": 0.07, "y": 0.50, "tiras": [[0.60, 0.07]], "plano": True},
        {"f": 26, "texto": "tonela",     "alto": 0.25 * K, "x": 0.07, "y": 0.50, "tiras": [[0.0, 1.0, 0.78, 0.22]]},
        {"f": 29, "texto": "toneladas.", "alto": 0.25 * K, "x": 0.07, "y": 0.50, "tiras": [[0.0, 1.0, 0.0, 0.22]]},
        {"f": 34, "texto": "toneladas.", "alto": 0.25 * K, "x": 0.07, "y": 0.50, "tiras": [[0.0, 1.0, 0.0, 0.22], [0.0, 1.0, 0.78, 0.22]]},
        {"f": 39, "texto": "toneladas.", "alto": 0.25 * K, "x": 0.07, "y": 0.50, "lleno": True},
    ]))
# ---- B: la protagonista a pantalla; la flecha y el nombre aparecen con el corte
shots.append(base(scene="bt_foto", dur=34, src="src/eniac.jpg", pantalla=True, look_foto=ARCHIVO,
    recorte=F([0.5, 0.42, 1.0], [0.36, 0.5, 1.0]), empuje=[1.0, 1.10], foco={"x": F(0.45, 0.5), "w": F(0.46, 0.62), "blur": 9}, velo={"lado": "abajo", "hasta": 0.55, "fuerza": 0.6},
    gfx=[{"type": "bt_flecha", "start": 0, "dur": 34, "de": F([0.31, 0.71], [0.36, 0.68]), "a": F([0.40, 0.47], [0.50, 0.50]), "comba": 0.30, "trazo": 2,
          "etiqueta": "ENIAC, 0 años", "size": 0.112 * K, "et_x": F(0.085, 0.10), "et_y": F(0.835, 0.745), "peso": PESO, "tracking": TRB, "et_color": ACENTO}]))
# ---- C: dos detalles en marco sobre negro (corte seco) con su bloque
shots.append(base(scene="bt_foto", dur=26, src="src/eniac.jpg", look_foto=ARCHIVO, caja=F([0.32, 0.10, 0.60, 0.80], MARCO), rz=-0.6,
    recorte=F([0.79, 0.36, 2.0], [0.74, 0.36, 1.9]), empuje=[1.0, 1.10], velo=F({"lado": "izq", "hasta": 0.62, "fuerza": 0.8}, None),
    gfx=[bloque(["Nació en 1946", "con 18,000", "bulbos"], F(0.075, 0.06), F(0.53, 0.60), F(0.125, 0.135), 26, modo="palabras", ritmo=0)]))
shots.append(base(scene="bt_foto", dur=20, src="src/eniac.jpg", look_foto=ARCHIVO, caja=F([0.10, 0.07, 0.62, 0.84], MARCO), rz=0.7,
    recorte=F([0.50, 0.72, 2.3], [0.50, 0.72, 2.2]), empuje=[1.10, 1.0], velo=F({"lado": "abajo", "hasta": 0.5, "fuerza": 0.6}, None),
    gfx=[bloque(["y llenaba", "un cuarto."], F(0.50, 0.06), F(0.70, 0.60), F(0.125, 0.135), 20, modo="palabras", ritmo=0)]))
# ---- D: cada palabra trae a una persona con una pieza más chica; el texto queda detrás
shots.append(base(scene="bt_recorte", dur=56, src="src/partes.jpg", peso=PESO, tracking=TR, look_foto={"stops": [[0, "#07070b"], [0.5, "#85858c"], [1, "#ffffff"]], "mix": 1, "gamma": 0.92},
    mates=[{"mate": f"src/partes_{n + 1}.png", "f": f} for n, f in enumerate((4, 13, 22, 31))],
    caja=F([0, 0, 1, 1], [0.0, 0.12, 1.0, 0.80]), foto_caja=F([0.280, 0.105, 0.70], [-0.03, 0.445, 1.0]), size=F(0.27, 0.228) * K, empuje=[1.0, 1.07], seed=5, vela=0.62,
    lineas=F([{"f": 4, "texto": "cada", "x": 0.045, "y": 0.245}, {"f": 13, "texto": "año", "x": 0.045, "y": 0.475},
              {"f": 22, "texto": "más", "x": 0.045, "y": 0.705}, {"f": 31, "texto": "chica.", "x": 0.045, "y": 0.935}],
             [{"f": 4, "texto": "cada", "x": 0.06, "y": 0.165}, {"f": 13, "texto": "año", "x": 0.06, "y": 0.315},
              {"f": 22, "texto": "más", "x": 0.495, "y": 0.315}, {"f": 31, "texto": "chica.", "x": 0.06, "y": 0.465}])))
# ---- E: barra de carga retro
shots.append(base(scene="bt_carga", dur=16, texto="CARGANDO", por_paso=12.5, **({"color": "#ff7a1a"} if AILAB else {})))
# ---- F: el marco entra deslizando (24 cuadros, lineal) y en el cuadro 17 llega la edad
shots.append(base(scene="bt_foto", dur=40, src="src/control.jpg", look_foto=ARCHIVO, caja=F([0.20, 0.059, 0.60, 0.88], [0.06, 0.15, 0.88, 0.50]), rz=1.0,
    recorte=F([0.5, 0.5, 1.0], [0.62, 0.6, 1.15]), empuje=[1.0, 1.07], velo={"lado": "abajo", "hasta": 0.5, "fuerza": 0.8},
    entra={"tipo": "desliza", "dx": F(-0.80, -0.95), "cuadros": 20, "curva": "linear"},
    gfx=[{"type": "bt_flecha", "start": 17, "dur": 23, "de": F([0.33, 0.765], [0.30, 0.655]), "a": F([0.47, 0.60], [0.50, 0.52]), "comba": 0.30, "trazo": 2,
          "etiqueta": "23", "circulo": True, "size": 0.125 * K, "et_x": F(0.265, 0.13), "et_y": F(0.90, 0.745), "peso": PESO, "tracking": TRB, "et_color": ACENTO},
         {"type": "bt_bloque", "start": 21, "dur": 19, "modo": "palabras", "ritmo": 0, "lineas": ["años después"], "x": F(0.375, 0.33), "y": F(0.905, 0.748),
          "size": 0.105 * K, "paso": 0.1, "peso": PESO, "tracking": TRB}]))
# ---- G: bloque que funde de gris a blanco (16 cuadros) sobre la Luna; corte al detalle con las palabras detrás del astronauta
shots.append(base(scene="bt_foto", dur=36, src="src/luna.jpg", pantalla=True, recorte=F([0.5, 0.36, 1.0], [0.34, 0.5, 1.0]), empuje=[1.0, 1.10], velo={"lado": "abajo", "hasta": 0.62, "fuerza": 0.78},
    gfx=[bloque(["Con menos memoria", "que una foto", "de tu celular"], F(0.07, 0.07), F(0.70, 0.635), F(0.118, 0.118), 36, modo="fade", cuadros=14)]))
shots.append(base(scene="bt_detras", dur=26, src="src/luna.jpg", mascara="src/luna_mate.png", peso=PESO, tracking=TR, caja=[0.0, 0.0, 1.0, 1.0],
    recorte=F([0.62, 0.318, 1.30], [0.232, 0.31, 1.62]), empuje=[1.0, 1.08], size=F(0.36, 0.255 if AILAB else 0.30) * (1.0 if AILAB and V else K), paso=F(0.285, 0.245), x=F(0.235, 0.07), y0=F(0.33, 0.215),
    lineas=[{"f": 0, "texto": "llegó"}, {"f": 5, "texto": "a la"}, {"f": 11, "texto": "Luna."}]))
# ---- H: su página personal a pantalla y dos ventanas sobre negro (dibujadas por código, con sus propias fotos)
ALBUM = [{"src": "src/eniac.jpg", "foco": [0.72, 0.36], "zoom": 1.7, "look": ARCHIVO}, {"src": "src/partes.jpg", "foco": [0.5, 0.22], "zoom": 1.15},
         {"src": "src/luna.jpg", "foco": [0.40, 0.33], "zoom": 1.5}, {"src": "src/control.jpg", "foco": [0.6, 0.6], "zoom": 1.3}]
shots.append(base(scene="bt_sitio", dur=26, estilo="tienda", titulo="Mi primera página", seed=4, scroll=0.0030, y_ini=0.0, zoom_pagina=F(1.25, 2.0), desenfoque_izq=F(0.16, 0),
    fotos=ALBUM, secciones=[
        {"titulo": "Mi primer cuarto", "renglones": ["Lo llenaba yo sola.", "Hacía mucho calor.", "Todo eran cables."], "nota": "1946"},
        {"titulo": "Mis parientes", "renglones": ["La de la derecha", "ya cabía en una mano."], "nota": "Foto de familia"},
        {"titulo": "Cuando fui a la Luna", "renglones": ["Fui de copiloto."], "nota": "1969"}]))
shots.append(base(scene="bt_sitio", dur=14, estilo="portal", titulo="Foro de dudas", seed=7, caja=F([0.47, 0.06, 0.48, 0.88], [0.06, 0.15, 0.88, 0.42]), acento="#b0202a", alto_pagina=1.0,
    fotos=ALBUM, secciones=[
        {"titulo": "¿Qué es un correo?", "renglones": ["Es como carta", "pero llega ya", "y sin timbre"], "nota": "Nuevo"},
        {"titulo": "¿Se borra solo?", "renglones": ["Guarda siempre", "Otra vez: guarda", "En dos lugares"], "nota": "Urgente"},
        {"titulo": "Se quedó pasmada", "renglones": ["Espera tantito", "Apaga y prende", "Ya quedó"], "nota": "Resuelto"},
        {"titulo": "¿Dónde está la eñe?", "renglones": ["Junto a la ele", "Cambia el teclado"], "nota": "Resuelto"},
        {"titulo": "¿Cuelgo el teléfono?", "renglones": ["Sí, si navegas", "Avisa en casa"], "nota": "Nuevo"},
        {"titulo": "¿Qué es una arroba?", "renglones": ["Una a con cola", "Va en el correo"], "nota": "Nuevo"}]))
shots.append(base(scene="bt_sitio", dur=14, estilo="panel", titulo="Mi perfil", seed=9, caja=F([0.47, 0.06, 0.48, 0.88], [0.06, 0.15, 0.88, 0.42]), acento="#2a6f8f", alto_pagina=1.0,
    secciones=[{"titulo": "Datos", "renglones": ["Nombre", "Nací en", "Peso al nacer"], "campos": ["ENIAC", "1946", "27 toneladas"]},
               {"titulo": "Gustos", "renglones": ["Me gusta", "Me da miedo", "Mi sueño"], "campos": ["contar", "el café derramado", "caber en una bolsa"]},
               {"titulo": "Amistades", "renglones": ["Mejor amiga", "Me visita"], "campos": ["la calculadora", "quien me limpia"]}]))
# ---- I: dos planos; el bloque (raíz) cruza el corte y suma palabras
shots.append({"src": "src/placa_mano.mp4", "in": 0.4, "dur": 26, "look": NOCHE, "finish": LIMPIO, "cam": {"s": F([1.04, 1.08], [1.0, 1.04]), "x": F([0, 0], [0.0, 0.0])}})
shots.append(base(scene="bt_foto", dur=30, src="src/flotando.jpg", pantalla=True, look_foto=NOCHE, recorte=F([0.60, 0.40, 1.12], [0.53, 0.45, 1.0]), empuje=[1.0, 1.10]))
# ---- J: el recorte sobre blanco: la máquina de 27 toneladas, en la mano
shots.append(base(scene="bt_logo", dur=62, src="src/celular.png", x=F(0.700, 0.31), y=F(0.535, 0.706), alto=F(0.97, 1.08), empuje=[1.0, 1.05],
    gfx=[bloque(["Y hoy", "la traes", "en la mano."], F(0.075, 0.07), F(0.27, 0.200), F(0.165, 0.150), 62, modo="palabras", cuadros_palabra=[3, 9, 17, 23, 31, 35, 40],
                color="#0b0b0b", **({"resalta": {"mano": ACENTO}} if AILAB else {}))]))
# ---- K: botón + cursor (flecha → mano; llega en 9 cuadros; clic)
shots.append(base(scene="bt_boton", dur=14, texto="Seguir su historia", color="#ff7a1a" if AILAB else "#0d37f6", size=0.125,
    cursor={"puntos": F([[0, 0.60, 0.20], [9, 0.80, 0.60]], [[0, 0.52, 0.30], [9, 0.80, 0.435]]), "mano_desde": 2, "clic": 9, "alto": 0.13}))
# ---- L: cierre negro, texto pequeño centrado que cambia por corte
textos = [{"f": 0, "texto": "¿Y qué va a ser" + F(" ", "\n") + "cuando sea grande?"},
          {"f": 26, "texto": "Comenta APRENDER y síguenos", "color": "#ff7a1a"} if AILAB else {"f": 26, "texto": "Eso lo decides tú."}]
shots.append(base(scene="bt_cierre", dur=44, textos=textos, size=F(0.066, 0.078), peso="SemiBold" if AILAB else "Inter-SemiBold"))

def inicio(cond):                                       # cuadro global donde empieza el primer plano que cumple
    n = 0
    for s in shots:
        if cond(s):
            return n
        n += s["dur"]
ini = inicio(lambda s: s.get("src") == "src/placa_mano.mp4")
gfx = [bloque(["A los 50", "se conectó."], F(0.06, 0.07), F(0.52, 0.675), F(0.138, 0.165), 28, start=inicio(lambda s: s.get("estilo") == "portal"),
              modo="palabras", cuadros_palabra=[0, 3, 6, 11, 15], **({"resalta": {"conectó": ACENTO}} if AILAB else {})),
       bloque(["Se hizo", "tan chiquita", "que se fue", "a flotar."], F(0.075, 0.07), F(0.33, 0.30), F(0.135, 0.135), 56, start=ini, modo="palabras",
              cuadros_palabra=[2, 7, 13, 18, 26, 31, 36, 41, 45], **({"resalta": {"chiquita": ACENTO}} if AILAB else {}))]

edl = {"w": F(1920, 1080), "h": F(1080, 1920), "fps": 24, "finish": LIMPIO, "shots": shots, "gfx": gfx, "captions": []}
SALIDA = ("edl_ailab" if AILAB else "edl") + F("", "_916") + ".json"
json.dump(edl, open(os.path.join(HERE, SALIDA), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(SALIDA + ":", sum(s["dur"] for s in shots), "cuadros;", "versión AI Lab School" if AILAB else "ejemplo")
