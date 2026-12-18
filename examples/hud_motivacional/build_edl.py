"""Genera los EDL del ejemplo hud_motivacional (referencia Instagram De9p0GAKVAV, 16:9, 24 fps):
  edl.json         reconstrucción de 24.75 s con las 8 técnicas del reel, con los tiempos medidos del original
  edl_ailab.json   versión 9:16 AI Lab School (Montserrat, naranja #ff7a1a / negro / blanco, CTA al final)
  mapa_ref.json    [cuadro_mío, cuadro_del_original, duración, paso] para comparar lado a lado
Uso: python3 build_edl.py [escala]   (escala 0.5 = previsualización a 960×540)
Cada tabla es [(cuadro_inicial_en_el_original, plano)]; la duración sale de la diferencia con el siguiente.
Texto propio en español sobre aprender IA; no se traduce ni se copia nada del reel."""
import json, sys, copy

ESC = float(sys.argv[1]) if len(sys.argv) > 1 else 1.0
FPS = 24
JOV, JOV_M = "src/mujer.mp4", "src/mujer_matte.mp4"            # tres cuartos, escribiendo (cabeza completa)
J2, J2_M = "src/joven2.mp4", "src/joven2_matte.mp4"            # de frente, mira a cámara
CAM = "src/camisa.mp4"                                         # hombre trabajando en su escritorio con lámpara
CIELO, FUEGO, FUEGO2 = "src/nubes_atardecer.mp4", "src/fuego_cerca.mp4", "src/fuego_bosque.mp4"
TARJ = ["src/retrato_01_cma127573.jpg", "src/retrato_03_cma153406.jpg", "src/retrato_04_cma122348.jpg",
        "src/retrato_06_cma152263.jpg", "src/retrato_08_cma97167.jpg", "src/retrato_11_cma119701.jpg",
        "src/retrato_12_cma302194.jpg", "src/retrato_13_cma97156.jpg", "src/tarjeta_a00_cma159467.jpg",
        "src/tarjeta_b00_cma313228.jpg", "src/tarjeta_b01_cma127571.jpg", "src/tarjeta_b02_cma153753.jpg",
        "src/tarjeta_b03_cma151298.jpg", "src/tarjeta_b05_cma135238.jpg", "src/tarjeta_b06_cma167142.jpg",
        "src/pintura_incendio_cma122351.jpg"]

# ------------------------------------------------------------------ looks (mapas de degradado sobre el material B/N)
ROSA = {"stops": [[0, "#160a18"], [.22, "#4a2440"], [.5, "#d84a66"], [.75, "#ff8f7a"], [1, "#ffe4d2"]], "mix": 1, "gamma": .8}
AZUL = {"stops": [[0, "#101a33"], [.3, "#2f4a78"], [.6, "#7f8fc0"], [.85, "#f0a8b4"], [1, "#ffe9e0"]], "mix": .9, "gamma": .75}
NIEVE = {"stops": [[0, "#1c2a30"], [.4, "#5f8a94"], [.75, "#cfeef2"], [1, "#ffffff"]], "mix": .9, "gamma": .7}
FINAL = {"stops": [[0, "#0a1418"], [.25, "#16444e"], [.5, "#b8401c"], [.75, "#f58a2a"], [1, "#ffd9a0"]], "mix": .95, "gamma": .85}
CUARTO = {"stops": [[0, "#030202"], [.35, "#2a1208"], [.7, "#b5632a"], [1, "#ffe2b0"]], "mix": 1, "gamma": 1.1}
ROSTRO = {"stops": [[0, "#020303"], [.35, "#0b0a0a"], [.7, "#77665c"], [1, "#f6e4d6"]], "mix": 1, "gamma": 1.3}
ROSTRO_CALIDO = {"stops": [[0, "#020202"], [.4, "#2a160e"], [.75, "#a86a48"], [1, "#ffd9b8"]], "mix": 1, "gamma": 1.8}

ROJO, MARCO = "#e63026", "#c93311"
FIN = {"vignette": .12, "grain": .022, "bloom": .10, "soft": .15, "ca": .0006, "cap": 1.0}


def table(rows, end):
    out = []
    for (a, s), nxt in zip(rows, [r[0] for r in rows[1:]] + [end]):
        s = dict(s); s["dur"] = nxt - a; assert s["dur"] > 0, a; out.append(s)
    return out


def reel(T, font="bold", rojo=ROJO, marco=MARCO, verde="#46cf85", verde2="#36bc65"):
    shots, mapa = [], []

    def add(rows, end, paso=1.0):
        g = sum(s["dur"] for s in shots)
        new = table(rows, end)
        shots.extend(new)
        mapa.append([g, rows[0][0], sum(s["dur"] for s in new), paso])

    cara = {"src": J2, "in": 1.6, "speed": .1, "s": 1.55, "x": .465, "y": .40}            # rostro al centro, y ≈ 0.40
    cara_p = dict(cara, matte=J2_M, cover=True)
    espalda = {"src": J2, "matte": J2_M, "in": .2, "speed": .5, "h": 1.5, "x": .31, "y": .86}
    perfil = {"src": JOV, "matte": JOV_M, "in": .2, "speed": .6, "zona": [0, 0, .70, 1]}

    # ---- 1 · silueta rellena sobre atardecer (original 0–28): el mate destella negro/blanco, se llena con otro clip o de rojo
    sil = {"scene": "hm_silueta", "fondo": {"src": CIELO, "look": ROSA, "s": 1.05, "speed": .5, "pre": 1.9}, "persona": espalda, "tono": .86,
           "eventos": [[3, 4, "negro"], [4, 5, "blanco"], [5, 6, "negro"], [6, 9, "clip", {"src": FUEGO2, "s": 1.3, "gain": 1.2}],
                       [11, 12, "blanco"], [12, 14, "negro"], [14, 17, "color", rojo],
                       [17, 20, "clip", {"src": TARJ[15], "s": 1.2}], [20, 21, "blanco"], [21, 23, "negro"],
                       [23, 26, "color", rojo, True], [26, 29, "clip", {"src": CIELO, "look": NIEVE, "s": 2.0}]],
           "palabra": {"t": T["gotica"], "font": T.get("font_gotica", "gotica"), "size": .12, "x": .215, "y": .80, "color": "#000000"}}
    add([(0, sil)], 29)
    # ---- perfil contra el cielo con estela (29–57): 3 cuadros barridos, 1 blanco, plano quieto, segundo plano con eco
    p1 = {"scene": "hm_silueta", "fondo": {"src": CIELO, "look": AZUL, "s": 2.4, "x": .35, "y": .30, "blur": .012, "speed": .4, "pre": 1.8},
          "persona": dict(perfil, h=1.9, x=.40, y=1.0), "tono": .82, "estela": {"x0": .40, "x1": .66, "y": .30, "v": .0012},
          "eventos": [[3, 4, "todo_blanco"]], "hm_mblur": [.02, .06], "hm_fx_frames": [0, 3]}
    p2 = {"scene": "hm_silueta", "fondo": {"src": CIELO, "look": NIEVE, "s": 2.0, "x": .6, "y": .35, "blur": .01},
          "persona": dict(perfil, h=1.7, x=.47, y=.95, flip=True), "tono": .45, "eco": {"frames": 4, "dx": -.035},
          "eventos": [[9, 10, "blanco"]]}
    add([(29, p1), (48, p2)], 58)
    # ---- 2 · persona en círculo sobre planos (58–106): cambia de fondo, color de disco y relleno cada 2–6 cuadros
    pc = dict(perfil, h=1.25, x=.50, y=.84)
    V = lambda **kw: dict({"scene": "hm_circulo", "persona": pc}, **kw)
    d_v = {"color": verde, "r": .365, "x": .475, "y": .585}
    d_v2 = {"color": verde2, "r": .40, "x": .50, "y": .54}
    d_w = {"color": "#f2f5fb", "r": .40, "x": .485, "y": .545, "suave": .004}
    add([(58, V(fondo="planos", semilla=1, disco=d_v, relleno="boceto")),
         (64, V(fondo="blanco", relleno="gris", contorno=False)),
         (66, V(fondo="pizarra", disco=dict(d_w, estilo="rayado"), relleno="fondo", tiembla=.002)),
         (72, V(fondo="planos", semilla=2, disco=d_v2, relleno="negro")),
         (78, V(fondo="pizarra", disco=d_w, relleno="boceto", contorno=False)),
         (80, {"scene": "hm_silueta", "fondo": {"src": CAM, "look": CUARTO, "s": 1.15, "x": .45, "y": .45},
               "persona": {"src": CAM, "matte": "src/camisa_matte.mp4", "cover": True, "s": 1.15, "x": .45, "y": .45},
               "persona_look": CUARTO, "eventos": [[0, 1, "blanco"]]}),
         (89, V(fondo="planos", semilla=1, disco=dict(d_v, x=.55, y=.50), relleno="blanco", contorno=False)),
         (91, V(fondo="planos", semilla=1, disco={"color": "#fcde02", "r": .36, "x": .51, "y": .49}, relleno="bn", hm_zblur=.45)),
         (92, V(fondo="planos", semilla=1, disco={"color": "#fcde02", "r": .36, "x": .51, "y": .49}, relleno="bn", contorno=False)),
         (94, V(fondo="pizarra", disco=dict(d_w, r=.395), relleno="bn", contorno=False)),
         (100, V(fondo="planos", semilla=2, disco={"color": "#00f9f7", "r": .362, "x": .508, "y": .486}, relleno="negro",
                 hm_blur=[.0, .012], hm_fx_frames=[4, 6])),
         (106, {"scene": "hm_silueta", "fondo": {"src": FUEGO, "s": 3.0, "blur": .02, "gain": 1.4}, "hm_mblur": .12})], 107)
    # ---- 3 · marco HUD con palabras rojas (107–239). Posiciones y tamaños finales medidos en el cuadro 200 del original.
    P = T["hud"]
    palabras = [
        {"t": P[0], "x": .339, "y": .412, "size": .022, "in": 0, "sale": 17, "desde": [.26, .245, .060], "viaje": 84, "curva": "s"},     # «own race»
        {"t": P[1], "x": .533, "y": .567, "size": .026, "in": 0, "sale": 17, "desde": [.67, .32, .070], "viaje": 84, "curva": "s"},     # «focus»
        {"t": P[2], "x": .420, "y": .675, "size": .031, "in": 0, "sale": 17, "desde": [.22, .67, .065], "viaje": 84, "curva": "s"},     # «ambition»
        {"t": P[3], "x": .572, "y": .407, "size": .022, "in": 0, "sale": 17, "desde": [.57, .68, .050], "viaje": 84, "curva": "s"},     # «own pace»
        {"t": P[4], "x": .741, "y": .755, "size": .051, "in": 21, "desde": [1.02, 1.02, .30], "viaje": 55},   # «burning» (128)
        {"t": P[5], "x": .813, "y": .135, "size": .053, "in": 17, "desde": [.10, -.02, .30], "viaje": 68, "curva": "s"},  # «desire»
        {"t": P[6], "x": .219, "y": .550, "size": .050, "in": 39, "desde": [-.06, 1.0, .26], "viaje": 34},    # «sacrifice» (146)
        {"t": P[7], "x": .286, "y": .137, "size": .054, "in": 43, "desde": [.0, -.04, .12], "viaje": 28},     # «own lane» (150)
    ]
    hud = {"scene": "hm_hud", "interior": {"src": CAM, "look": CUARTO, "speed": .45, "s": 1.05, "x": .5, "y": .47, "gain": 1.5},
           "ancho": [.7676, .6213], "ancho_intro": .80, "aspecto": 1.78, "centro": [.501, .495], "tau": 29, "intro": 17,
           "intro_patron": [0, .35, .8, .85, .6, .75, .45, .5, .95, .8, .55, .6, .7, .8, .55, .35, .06],
           "color_marco": marco, "color": T.get("rojo_hud", "#ff1f1f"), "font": font, "palabras": palabras,
           "destellos": [[71, 6, 3], [73, 7, 2], [75, 5, 2], [75, 2, 2], [77, 0, 2], [79, 3, 2]],
           "etiquetas": T["etiquetas"], "zoom": 13, "zoom_foco": [.80, .34]}
    add([(107, hud)], 240)
    # ---- 4 · calendario + fuego (240–351, aquí a 60 cuadros): empuje que acelera hacia la llama
    cal = {"scene": "hm_calendario", "pared": "#8a120e", "cal": dict(T["cal"], x=.52, y=.31, w=.37, h=.50),
           "persona": dict(perfil, h=1.05, x=.50, y=1.02), "llama": {"x": .50, "y": .68, "w": .42, "h": .50, "viento": .4},
           "cam": {"s": [1.0, 2.5], "x": [0, -.10], "y": [0, .12], "ease": "in"}, "tin": {"type": "zoom", "frames": 4, "amt": .5},
           "tout": {"type": "zoom", "frames": 4, "amt": .8}}
    add([(240, cal)], 300, paso=112 / 60)
    # ---- fogata con figura de espaldas (363–392)
    fog = {"scene": "hm_silueta", "fondo": {"src": FUEGO2, "s": 1.05, "gain": 1.15, "in": .3}, "persona": dict(espalda, x=.27, y=.95, h=1.7),
           "fijo": "negro", "tin": {"type": "streak", "frames": 2, "px": 220}}
    add([(363, fog)], 393)
    # ---- 5 · rostro en rebanadas (393–475): 12 cuadros de losetas 3×3 y 72 de franjas que se reacomodan
    reb = {"scene": "hm_rebanadas", "base": dict(cara, look=ROSTRO), "foco": [.5, .40], "desfase": 11,
           "tin": {"type": "hm_losetas", "frames": 11, "cols": 3, "rows": 3}}
    add([(393, reb)], 477)
    # ---- 6 · túnel de cuadros (477–555): destello del mate, cuadros lejanos que aparecen, vuelo, y pasa a blanco y negro
    tun = {"scene": "hm_tunel", "base": dict(cara, look=ROSTRO), "persona": cara_p, "persona_look": ROSTRO_CALIDO, "tarjetas": TARJ,
           "destello": 1, "arranque": 22, "bn_desde": 58, "oscuro": .55, "cols": 9, "filas": 5, "capas": 5, "paso_x": .78, "paso_y": .9, "alto": .56, "brillo": .6}
    add([(477, tun)], 556)
    # ---- 7 · rostro en blanco y negro con caja en los ojos (592–621) y parpadeo a código verde (622–650)
    cod = {"scene": "hm_cara_codigo", "base": dict(cara, s=2.3, x=.47, y=.33), "caja": {"x": .50, "y": .555, "w": .20, "h": .075},
           "verde": [[30, 36], [44, 59]], "ruido": [[40, 44]], "quemado": [[56, 59]], "codigo": T.get("codigo")}
    if cod["codigo"] is None:
        cod.pop("codigo")
    add([(592, cod)], 651)
    # ---- 8 · silueta negra sobre cielo de atardecer con estela (651–719, aquí 40 cuadros) y negro final
    fin = {"scene": "hm_silueta", "fondo": {"src": CIELO, "look": FINAL, "s": 1.5, "x": .42, "y": .36, "speed": .4, "pre": 1.9}, "cerros": .84,
           "persona": dict(espalda, h=1.3, x=.74, y=.84), "fijo": "negro",
           "estela": {"x0": .50, "x1": .705, "y": .165, "v": .0005}}
    add([(651, fin), (691, {"src": "black", "color": "#000000", "clean": True})], 692)
    return shots, mapa


# ------------------------------------------------------------------ textos propios
T = dict(gotica="Hoy",
         hud=["tu ritmo", "enfoque", "práctica", "paso a paso", "constancia", "disciplina", "paciencia", "tu carril"],
         etiquetas={"tc": [3, 57, 54, 0], "rec": 27, "clip": "CLASE 07", "tarjeta": ["25", "min"], "formato": "IA · 4K",
                    "vivo": "Vista en vivo:"},
         cal={"titulo": "2026 · diciembre", "dias": "L M M J V S D", "inicio": 1, "n": 31})


# ------------------------------------------------------------------ versión 9:16 AI Lab School
NAR, NEG, BLA = "#ff7a1a", "#000000", "#ffffff"
CIELO_AL = {"stops": [[0, "#0a0604"], [.3, "#3a1a08"], [.6, "#c95a12"], [.85, "#ff9a4a"], [1, "#fff0e0"]], "mix": .95, "gamma": .8}
CUARTO_AL = {"stops": [[0, "#030202"], [.4, "#241006"], [.75, "#c06a2a"], [1, "#fff0dc"]], "mix": 1, "gamma": 1.3}


def ailab():
    """1080×1920, 16 s. Título solo en el gancho, un solo empuje (la salida del HUD), CTA de comentar y seguir."""
    cara = {"src": J2, "in": 1.6, "speed": .1, "s": 1.0, "x": .465, "y": .42}
    per = {"src": J2, "matte": J2_M, "in": .2, "speed": .5, "h": .62, "x": .52, "y": .70}
    perf = {"src": JOV, "matte": JOV_M, "in": .2, "speed": .6, "zona": [0, 0, .70, 1], "h": .56, "x": .50, "y": .62}
    V = lambda **kw: dict({"scene": "hm_circulo", "persona": perf}, **kw)
    disco = {"color": NAR, "r": .185, "x": .5, "y": .50}
    rows = [
        (0, {"scene": "hm_silueta", "fondo": {"src": CIELO, "look": CIELO_AL, "s": 1.0, "x": .55, "pre": 1.9, "speed": .5}, "persona": per,
             "tono": .88, "eventos": [[6, 7, "blanco"], [7, 9, "negro"], [12, 15, "color", NAR], [18, 19, "blanco"], [19, 21, "negro"],
                                     [24, 36, "color", NAR, True]],
             "palabra": {"t": "HOY", "font": "mont", "size": .050, "x": .50, "y": .74, "color": NEG, "tr": -.02},
             "gfx": [{"type": "title", "text": "Aprender IA", "size": .052, "weight": "Black", "x": .5, "y": .15, "start": 0, "dur": 36, "fade_in": 1},
                     {"type": "title", "text": "no es talento", "size": .052, "weight": "Black", "color": NAR, "x": .5, "y": .21,
                      "start": 8, "dur": 28, "fade_in": 1}]}),
        (36, V(fondo="planos", semilla=1, disco=disco, relleno="boceto")),
        (42, V(fondo="blanco", relleno="gris", contorno=False)),
        (44, V(fondo="pizarra", disco=dict(disco, color="#f2f5fb", estilo="rayado"), relleno="fondo", tiembla=.001)),
        (50, V(fondo="planos", semilla=2, disco=disco, relleno="negro")),
        (56, V(fondo="pizarra", disco=dict(disco, color="#f2f5fb", suave=.003), relleno="bn", contorno=False)),
        (62, V(fondo="planos", semilla=1, disco=disco, relleno="bn", contorno=False)),
        (72, {"scene": "hm_hud", "interior": {"src": CAM, "look": CUARTO_AL, "speed": .45, "s": 1.0, "x": .42, "y": .5},
              "ancho": [.92, .84], "ancho_intro": .96, "aspecto": .8, "centro": [.5, .47], "intro": 12, "tau": 24, "asienta": 70,
              "intro_patron": [0, .4, .85, .6, .8, .45, .95, .7, .55, .8, .5, .1], "intro_lente": [],
              "color_marco": NAR, "color": NAR, "font": "mont", "etq_size": .0125, "etq_font": "montm",
              "palabras": [
                  {"t": "práctica", "x": .34, "y": .44, "size": .017, "in": 0, "sale": 12, "desde": [.30, .36, .034], "viaje": 70, "curva": "s"},
                  {"t": "enfoque", "x": .62, "y": .53, "size": .019, "in": 0, "sale": 12, "desde": [.68, .40, .038], "viaje": 70, "curva": "s"},
                  {"t": "paso a paso", "x": .46, "y": .62, "size": .015, "in": 0, "sale": 12, "desde": [.36, .66, .030], "viaje": 70, "curva": "s"},
                  {"t": "constancia", "x": .66, "y": .705, "size": .028, "in": 18, "desde": [1.1, .95, .16], "viaje": 46},
                  {"t": "disciplina", "x": .70, "y": .205, "size": .030, "in": 14, "desde": [.2, .06, .15], "viaje": 60, "curva": "s"},
                  {"t": "paciencia", "x": .22, "y": .56, "size": .028, "in": 34, "desde": [-.2, .9, .14], "viaje": 34},
                  {"t": "tu carril", "x": .27, "y": .205, "size": .030, "in": 40, "desde": [-.1, .05, .08], "viaje": 28}],
              "destellos": [[66, 5, 3], [69, 4, 2], [72, 3, 2], [75, 0, 2]],
              "etiquetas": {"tc": [0, 25, 0, 0], "rec": 12, "clip": "AI LAB SCHOOL", "tarjeta": ["25", "min"], "formato": "IA · 9:16",
                            "vivo": "En vivo:"}, "zoom": 12, "zoom_foco": [.5, .45]}),
        (192, {"scene": "hm_rebanadas", "base": dict(cara, look=ROSTRO), "foco": [.5, .42], "desfase": 9,
               "tin": {"type": "hm_losetas", "frames": 9, "cols": 3, "rows": 3}}),
        (252, {"scene": "hm_tunel", "base": dict(cara, look=ROSTRO), "persona": dict(cara, matte=J2_M, cover=True), "persona_look": ROSTRO_CALIDO,
               "tarjetas": TARJ, "destello": 1, "arranque": 16, "bn_desde": 44, "oscuro": .55, "cols": 7, "filas": 9, "capas": 5,
               "paso_x": 1.0, "paso_y": .55, "alto": .30, "brillo": .72, "hueco": .22, "cy": .42}),
        (306, {"scene": "hm_cara_codigo", "base": dict(cara, s=1.5, y=.36), "caja": {"x": .50, "y": .51, "w": .36, "h": .045},
               "verde": [[12, 16], [22, 30]], "ruido": [[18, 22]],
               "tono_codigo": [[0, "#050302"], [.45, "#5a2a08"], [.8, "#ff9a4a"], [1, "#fff3e6"]], "color_codigo": "#ffd9b8", "cod_size": .014}),
        (336, {"src": "black", "color": NEG, "clean": True,
               "gfx": [{"type": "title", "text": "Comenta «IA»", "size": .050, "weight": "Black", "color": NAR, "x": .5, "y": .43, "start": 2, "fade_in": 2, "over_finish": True},
                       {"type": "title", "text": "y sígueme para más", "size": .030, "weight": "SemiBold", "x": .5, "y": .49, "start": 10, "fade_in": 2, "over_finish": True},
                       {"type": "title", "text": "AI LAB SCHOOL", "size": .016, "weight": "Bold", "tracking": .2, "x": .5, "y": .90, "start": 14, "fade_in": 3, "over_finish": True}]}),
    ]
    return table(rows, 384)


def escala(edl, k):
    edl["w"], edl["h"] = int(edl["w"] * k) // 2 * 2, int(edl["h"] * k) // 2 * 2
    for s in edl["shots"]:
        if s.get("tin", {}).get("px"):
            s["tin"]["px"] = int(s["tin"]["px"] * k)
    return edl


def main():
    shots, mapa = reel(T)
    edl = {"w": 1920, "h": 1080, "fps": FPS, "finish": FIN, "shots": shots}
    json.dump(escala(edl, ESC), open("edl.json", "w"), ensure_ascii=False, indent=1)
    json.dump(mapa, open("mapa_ref.json", "w"))
    al = {"w": 1080, "h": 1920, "fps": FPS, "finish": dict(FIN, vignette=.1), "shots": ailab()}
    json.dump(escala(al, ESC), open("edl_ailab.json", "w"), ensure_ascii=False, indent=1)
    print("edl.json:", sum(s["dur"] for s in shots), "cuadros")


if __name__ == "__main__":
    main()
