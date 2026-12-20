#!/usr/bin/env python3
"""Genera edl.json (16:9, reconstrucción medida) y edl_ailab.json (9:16, versión AI Lab School) del ejemplo perfil_biografico.
Uso:  python3 build_edl.py && python3 ../../kit/proedit.py edl.json salida.mp4
      python3 build_edl.py --formato 9:16   -> edl_916.json (base en vertical)
      python3 build_edl.py --formato 16:9   -> edl_ailab_169.json (AI Lab School en horizontal)
Texto propio: biografía ficticia de una idea («que una máquina aprenda»). Las personas del archivo llevan nombres ficticios."""
import json, sys

RETRATOS = ["src/retrato_00_cma125246.jpg", "src/tarjeta_a04_cma285671.jpg", "src/retrato_02_cma149423.jpg",
            "src/retrato_07_cma157105.jpg", "src/retrato_05_cma144976.jpg", "src/tarjeta_a03_cma169038.jpg",
            "src/retrato_06_cma152263.jpg", "src/retrato_10_cma155822.jpg", "src/tarjeta_a01_cma162786.jpg"]

def construir(vertical=False):
    W, H = (1080, 1920) if vertical else (1920, 1080)
    shots, caps = [], []
    t = [0]                                   # cuadro actual

    def plano(s, subs=()):
        """Agrega un plano y sus subtítulos. subs: (cuadro local, texto[, estilo[, extras]])."""
        s.setdefault("look", "none")
        for sb in subs:
            c = {"f": t[0] + sb[0], "t": sb[1]}
            if len(sb) > 2 and sb[2]:
                c["estilo"] = sb[2]
            if len(sb) > 3:
                c.update(sb[3])
            caps.append(c)
        shots.append(s)
        t[0] += s["dur"]

    def tinte(modo, **k):
        return [dict({"type": "pb_tinte", "modo": modo, "pre": True}, **k)]

    BAJO = {"y": .60 if vertical else .65}    # en los planos de diálogo el subtítulo baja para no tapar la cara
    cam = {"s": [1.0, 1.04]}
    quieto = {"s": [1.03, 1.03]}

    # 1 · gancho: columnas de tarjetas (medido 0.00-2.00 s, 48 cuadros, tarjeta nueva cada ~5.4 cuadros, blanco de 1 cuadro en 28)
    plano({"scene": "pb_columnas", "dur": 48, "srcs": RETRATOS, "paso": 5.4, "flash": 28, "filas": 2 if vertical else 1, "clean": True},
          [(2, "Esta es"), (19, "la historia"), (36, "de una idea")])
    # 2 · palabra grande con halo sobre paisaje (2.00-2.46 s, 11 cuadros)
    plano({"src": "src/tierra.mp4", "dur": 11, "in": .2, "cam": cam, "accent": ["white"],
           "post": tinte("azul_noche", contraste=1.0)}, [(1, "una idea", "grande")])
    # 3 · plano oscuro y título rojo gigante (3.09-3.38 s: 7 cuadros; 3.38-4.30 s: 22 cuadros)
    plano({"src": "src/crowd.mp4", "dur": 7, "in": .2, "cam": quieto, "post": tinte("bar")}, [(0, "que nadie"), (4, "quería")])
    plano({"src": "src/crowd.mp4", "dur": 22, "in": .5, "cam": quieto, "post": tinte("bar"),
           "gfx": [{"type": "pb_titulo_rojo", "text": "APRENDER", "w": .84 if not vertical else .92,
                    "alto": .50 if not vertical else .20, "dur": 22}]}, [(0, "")])
    # 4 · negativo cian de 4 cuadros (4.63-4.80 s)
    plano({"src": "src/joven2.mp4", "dur": 4, "in": .4, "cam": quieto, "post": tinte("negativo_cian")})
    # 5 · mosaico que se destapa con palabra grande (4.92-5.84 s, 22 cuadros)
    plano({"scene": "pb_mosaico", "dur": 22, "cols": 2 if vertical else 3, "rows": 3 if vertical else 2, "paso": 2, "orden": [0, 1, 2, 3, 5, 4],
           "srcs": ["src/joven.mp4", "src/mayor.mp4", "src/mujer.mp4", "src/camisa.mp4", "src/joven2.mp4", "src/computers.mp4"],
           "ins": [.3, .3, .3, .3, 1.2, .3]}, [(3, "con IA,", "grande")])
    # 6 · cortes de 5 cuadros con subtítulo normal (6.05-8.00 s)
    for src, a, b in (("src/computers.mp4", "Nació", None), ("src/rocket.mp4", "entre", "entre máquinas"),
                      ("src/factory.mp4", "enormes,", None), ("src/tierra.mp4", "lejos", "lejos de ti."),
                      ("src/camisa.mp4", "Hasta", "Hasta que"), ("src/crowd.mp4", "alguien", None)):
        plano({"src": src, "dur": 5, "in": .8, "cam": cam, "finish_": 0}, [(0, a)] + ([(3, b)] if b else []))
    # 7 · virado rojo (8.00-8.68 s, 16 cuadros)
    plano({"src": "src/mujer.mp4", "dur": 16, "in": .3, "cam": cam, "post": tinte("rojo")}, [(0, "la quiso"), (8, "probar.")])
    # 8 · ráfaga de fotos chicas + foto sobre blanco con haz de luz (9.93-11.50 s: 13 + 24 cuadros)
    marco = {"scene": "pb_marco_luz", "dur": 36, "src": "src/mayor.mp4", "in": .2, "fy": .45, "clean": True,
             "intro": [{"src": "src/retrato_10_cma155822.jpg"}, {"src": "src/retrato_02_cma149423.jpg"},
                       {"src": "src/retrato_05_cma144976.jpg", "negro": True}, {"src": "src/retrato_00_cma125246.jpg", "negro": True}]}
    if vertical:
        marco.update({"rect": [.09, .36, .91, .64], "luz": {"arriba": [[.0, .10], [1.0, .30]], "abajo": [[.0, .72], [1.0, .93]]}})
    plano(marco, [(0, "Y entre"), (6, "ellos"), (14, "estaba"), (24, "don Luis.")])
    # 9 · diálogo: subtítulo bajo con cursiva serif + palabra clave grande (14.5-21.9 s, condensado a 40 cuadros)
    plano({"src": "src/joven2.mp4", "dur": 14, "in": .6, "cam": quieto, "post": tinte("bar")},
          [(0, "_¿Cómo es_", None, BAJO), (5, "_¿Cómo es posible?_", None, BAJO), (10, "_que una_", None, BAJO)])
    plano({"src": "src/joven.mp4", "dur": 12, "in": .4, "cam": quieto, "post": tinte("bar")},
          [(0, "_que una_ MÁQUINA", None, BAJO), (7, "_aprenda_", None, BAJO)])
    plano({"src": "src/camisa.mp4", "dur": 14, "in": .9, "cam": quieto, "post": tinte("bar")}, [(0, "¿¿sola??", "grande", BAJO)])
    # 10 · virado verde (26.7-27.4 s, 17 cuadros)
    plano({"src": "src/computers.mp4", "dur": 17, "in": 1.0, "cam": {"s": [1.3, 1.5], "rz": [-18, -14]}, "post": tinte("verde")},
          [(0, "Él"), (5, "probó"), (11, "un caso")])
    # 11 · fotocopia ruidosa alternada con cuadros oscuros (28.49-29.90 s, 34 cuadros)
    plano({"scene": "pb_textura", "dur": 34, "srcs": ["src/mujer.mp4", "src/joven.mp4", "src/camisa.mp4"], "in": .5, "clean": True},
          [(0, "como analista."), (5, "Pero"), (13, "había"), (22, "un problema:")])
    # 12 · negro con halo + ojo macro (37.41-37.62 y 38.29-38.70 s)
    plano({"src": "black", "color": "#000000", "dur": 5, "clean": True}, [(0, "nadie")])
    plano({"src": "src/ojo.jpg", "dur": 10, "cam": {"s": [1.25, 1.34], "x": [-.02, -.02], "y": [.03, .03]},
           "post": [{"type": "pb_tinte", "modo": "bar", "pre": True, "contraste": 1.3}]}, [(0, "veía"), (5, "lo mismo.")])
    # 13 · plano claro con subtítulo negro (44.0-44.8 s) y palabra sola sobre blanco con figura (45.84-46.67 s, 21 cuadros)
    plano({"src": "src/rocket.mp4", "dur": 8, "in": 2.6, "cam": {"s": [1.5, 1.5], "y": [.2, .2]}, "fx": {"gain": [1.5, 1.5]}},
          [(0, "Su primer intento", "negro")])
    plano({"scene": "pb_palabra", "dur": 21, "text": "práctica", "sil": 7, "rayas": 7, "rayas_src": "src/factory.mp4", "clean": True,
           "size": .172 if not vertical else .085}, [(0, "fue pura", "negro"), (7, "")])
    # 14 · collage: recortes en blanco y negro sobre verde, cambian por corte (51.34-52.51 s) + verde claro (52.55-53.0 s)
    plano({"scene": "pb_collage", "dur": 35, "clean": True, "personas": [
        {"src": "src/joven2.mp4", "matte": "src/joven2_matte.mp4", "in": .3, "dur": 7, "fondo": "oscuro", "fondo_src": "src/retrato_07_cma157105.jpg", "x": .56},
        {"src": "src/mayor.mp4", "matte": "src/mayor_matte.mp4", "in": .3, "dur": 6, "fondo": "oscuro", "fondo_src": "src/retrato_07_cma157105.jpg", "x": .52},
        {"src": "src/mujer.mp4", "matte": "src/mujer_matte.mp4", "in": .3, "dur": 6, "x": .5},
        {"src": "src/camisa.mp4", "matte": "src/camisa_matte.mp4", "in": .3, "dur": 9, "x": .5},
        {"src": "src/joven.mp4", "matte": "src/joven_matte.mp4", "in": .3, "dur": 7, "x": .52}]},
          [(0, "Años preguntando"), (13, "a todos")])
    if vertical:
        for p in shots[-1]["personas"]:
            p["alto"] = .56
    plano({"src": "src/joven.mp4", "dur": 11, "in": 1.2, "cam": {"s": [1.5, 1.56]}, "post": tinte("verde_claro")}, [(0, "qué faltaba.")])
    # 15 · billetes: encuadre nuevo cada 2 cuadros, subtítulo negro (57.77-59.85 s, 50 cuadros)
    plano({"scene": "pb_billete", "dur": 50, "cada": 2, "zoom": [1.7, 2.9] if not vertical else [3.2, 5.0]},
          [(0, "No era", "negro"), (10, "dinero.", "negro"), (26, "Era tiempo", "negro"), (38, "bien usado.", "negro")])
    # 16 · carta con título rojo (63.60-64.86 s, 30 cuadros) y pantalla de tubo (64.86-66.07 s)
    carta = {"scene": "pb_carta", "dur": 30, "text": "TRUCO", "letra": "IA"}
    if vertical:
        carta.update({"cx": .24, "tx": .44, "alto": .11, "ancho_max": .50})
    plano(carta, [(0, "Ese es"), (4, "el"), (14, "practicar,")])
    plano({"src": "src/mujer.mp4", "dur": 20, "in": 1.0, "cam": {"s": [1.4, 1.4]}, "post": [{"type": "pb_tv", "pre": True}]},
          [(0, "practicar,"), (6, "una persona"), (14, "a la vez.")])
    # 17 · negro con halo y logo de rombos de luz (69.6-73.9 s: 26 cuadros gigante + 52 + fundido de 20)
    plano({"src": "black", "color": "#000000", "dur": 3, "clean": True}, [(0, "Toda la idea.")])
    plano({"scene": "pb_logo", "dur": 98, "grande": 26, "fundido": 20, "clean": True}, [(0, "")])

    for s in shots:
        s.pop("finish_", None)
    edl = {"w": W, "h": H, "fps": 24,
           "finish": {"vignette": .30, "grain": .03, "bloom": .12, "soft": .2, "ca": 0, "cap": 1.0, "contrast": 1.12, "saturation": 1.15},
           "shots": shots, "captions": [],
           "gfx": [{"type": "pb_sub", "start": 0, "dur": t[0], "over_finish": True, "caps": caps,
                    "size": .079 if not vertical else .036}]}
    return edl

def ailab(edl):
    """Versión AI Lab School (9:16 nativa; también 16:9): Montserrat, naranja #ff7a1a / negro / blanco, título en pantalla solo en el gancho,
    sin zooms repetidos (cámara quieta), CTA de comentar y seguir sobre el logo."""
    vertical = edl["h"] > edl["w"]
    g = edl["gfx"][0]
    g.update({"fuente": "ExtraBold", "tracking": -.035, "color_grande": "#ff7a1a", "gastado": 0})
    for s in edl["shots"]:
        if "cam" in s and s.get("src") != "src/ojo.jpg":
            s["cam"] = {"s": [1.04, 1.04]} if "rz" not in s["cam"] else s["cam"]
        for gx in s.get("gfx", []):
            if gx["type"] == "pb_titulo_rojo":
                gx.update({"color": "#ff7a1a", "crece": 0})
        if s.get("scene") == "pb_carta":
            s.update({"color": "#ff7a1a"})
        if s.get("scene") == "pb_logo":
            s.update({"texto": "AI LAB SCHOOL", "texto_size": .026 if vertical else .046, "texto_y": .64 if vertical else .80,
                      "escala": .50 if vertical else .62, "fundido": 12})
    # título solo en el gancho
    edl["shots"][0].setdefault("gfx", []).append(
        {"type": "title", "text": "BIOGRAFÍA DE UNA IDEA", "size": .022 if vertical else .034, "weight": "ExtraBold", "color": "#ff7a1a",
         "x": .5, "y": .435 if vertical else .36, "tracking": .08, "start": 2, "dur": 46, "shadow": .08})
    total = sum(s["dur"] for s in edl["shots"])
    yc = .74 if vertical else .90                # llamada a la acción bajo el logo
    g["caps"] += [{"f": total - 62, "t": "Comenta IDEA", "y": yc, "color": "#ff7a1a"},
                  {"f": total - 40, "t": "y síguenos", "y": yc}, {"f": total - 14, "t": ""}]
    g["caps"].sort(key=lambda c: c["f"])
    return edl

if __name__ == "__main__":
    fmt = sys.argv[sys.argv.index("--formato") + 1] if "--formato" in sys.argv else None
    assert fmt in (None, "16:9", "9:16"), "--formato 16:9 | 9:16"
    e = construir(False)
    v = ailab(construir(True))
    if fmt == "9:16":       # la base en vertical (el AI Lab School ya es 9:16)
        e = construir(True)
        json.dump(e, open("edl_916.json", "w"), ensure_ascii=False, indent=1)
        print("edl_916.json", sum(s["dur"] for s in e["shots"]), "cuadros")
        sys.exit()
    if fmt == "16:9":       # AI Lab School en horizontal (la base ya es 16:9)
        v = ailab(construir(False))
        json.dump(v, open("edl_ailab_169.json", "w"), ensure_ascii=False, indent=1)
        print("edl_ailab_169.json", sum(s["dur"] for s in v["shots"]), "cuadros")
        sys.exit()
    json.dump(e, open("edl.json", "w"), ensure_ascii=False, indent=1)
    json.dump(v, open("edl_ailab.json", "w"), ensure_ascii=False, indent=1)
    print("edl.json", sum(s["dur"] for s in e["shots"]), "cuadros ·", "edl_ailab.json", sum(s["dur"] for s in v["shots"]), "cuadros")
