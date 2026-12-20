"""Reconstrucción del estilo «collage sobre papel» (referencia DfsWa0dpXb5) en 4 tramos con los tiempos medidos:
  A  0.00-12.50 s del original (cuadros 0-300): fotos que parpadean por palabra, marco que se encoge/crece,
     letra a mano, título a mano sobre video con falla, foto que se rompe en paneles, manchas blancas sobre caras,
     personaje dibujado con palabras alrededor, garabatos sobre foto en B/N y recorte rasgado.
  B 32.50-36.67 s (780-880): pantalla dividida en dos marcos verticales, letra a mano enorme, personaje en el papel con arbustos.
  C 57.46-59.96 s (1379-1439): panel de fieltro con vaso dibujado que se vacía y se vuelve a llenar.
  D 75.37-77.99 s (1807-1870): marco vertical con palabras sueltas alrededor y frase apilada ×3.
Todos los textos son propios (IA / aprender). Uso: python3 build_edl.py && python3 ../../kit/proedit.py edl.json out.mp4
     python3 build_edl.py --formato 16:9  -> edl_169.json (1920x1080)   |   --formato 9:16 -> edl_916.json (1080x1920)
Las medidas son las mismas en los tres: el plugin compone las capas sobre un lienzo centrado (ver SKILL.md, «Formatos»).
"""
import json, os, argparse
_ap = argparse.ArgumentParser(); _ap.add_argument("--formato", choices=["1:1", "16:9", "9:16"], default="1:1")
FMT = _ap.parse_args().formato
WH = {"1:1": (1080, 1080), "16:9": (1920, 1080), "9:16": (1080, 1920)}[FMT]
OUT = {"1:1": "edl.json", "16:9": "edl_169.json", "9:16": "edl_916.json"}[FMT]

S = "src/"
OFF, PRN, FAC, CRW, BNK, CMP, OCN = (S + "clip_06_office.mp4", S + "clip_07_printing.mp4", S + "clip_05_factory.mp4",
                                     S + "clip_11_crowd.mp4", S + "clip_08_bank.mp4", S + "clip_09_computers.mp4", S + "clip_10_ocean.mp4")
BOUTS, TINTO = S + "met_435761.jpg", S + "met_437822.jpg"
BIG, MED, SMALL = .145, .07, .062                      # tamaños medidos del subtítulo (fracción del alto)
SH = .045                                              # sombra suave del texto blanco sobre foto

def T(t, x, y, f0, f1, size=BIG, color="#ffffff", font="sans", **kw):
    d = {"tipo": "texto", "t": t, "x": x, "y": y, "f0": f0, "f1": f1, "size": size, "color": color, "font": font}
    if font == "sans" and color.lower() in ("#ffffff", "#fff"):
        d["shadow"] = SH
    d.update(kw)
    return d

def shot(dur, capas, fondo="papel", **kw):
    d = {"scene": "cp_collage", "dur": dur, "look": "none", "fondo": fondo, "capas": capas}
    d.update(kw)
    return d

shots = []
# ---------------------------------------------------------------- A (0-300)
# A1 0-23: una foto distinta cada 2 cuadros; el marco se encoge 1.0 -> 0.65 en línea recta
flick = [[OFF, 1], [PRN, 2], [CRW, 1], [BNK, 1], [BOUTS, 0], [FAC, 2], [FAC, 3.5], [CRW, 4], [CRW, 3], [FAC, 4], [BNK, 3], [PRN, 1]]
shots.append(shot(23, [
    {"tipo": "marco", "srcs": flick, "cada": 2, "x": .51, "y": .48, "w": .853, "h": .668, "s": [1, .65]},
    T("si", .49, .45, 0, 6),
    T("MAÑANA", .5, .45, 6, 14, size=.19, font="fino"),
    T("tu", .5, .47, 14, 18), T("jefe", .5, .47, 18, 20), T("te", .5, .47, 20, 23)]))
# A2 23-54: el marco crece 0.57 -> 1.0; a los 13 cuadros la foto se vuelve estática de cinta
shots.append(shot(31, [
    {"tipo": "marco", "src": FAC, "in": 2.5, "x": .5, "y": [.51, .47], "w": .813, "h": .593, "s": [.57, 1], "f1": 13},
    {"tipo": "marco", "ruido": True, "x": .5, "y": [.51, .47], "w": .813, "h": .593, "s": [.57, 1], "f0": 0, "f1": 31,
     "_desde": 13},
    T("pide", .5, .47, 1, 5, color="#111111"),
    T("UN AGENTE", .5, .47, 5, 19, size=.17, color="#8c0083", font="fino", grosor=1),
    T("para", .5, .47, 19, 27, color="#111111"), T("tu", .5, .47, 27, 31, color="#111111")]))
# el marco de estática solo se ve desde el cuadro 13 (lo dibujamos encima del de foto)
shots[-1]["capas"][1]["f0"] = 13
shots[-1]["capas"][1]["s"] = [.57 + .43 * 13 / 30, 1]
shots[-1]["capas"][1]["y"] = [.51 - .04 * 13 / 30, .47]
# A3 54-66: solo papel y la palabra en negro
shots.append(shot(12, [T("equipo", .5, .46, 0, 12, size=.18, color="#111111")]))
# A4 66-108: título a mano (marcador negro) sobre un marco con video que falla
shots.append(shot(42, [
    {"tipo": "marco", "srcs": [[CMP, 1], [CRW, 2], [CMP, 2.5], [CRW, 3.2], [CMP, 3.6]], "cada": 9, "glitch": True,
     "x": .5, "y": .51, "w": .87, "h": .49},
    T("¿QUIÉN LO", .5, .36, 0, 42, size=.17, color="#141414", font="marcador", grosor=2),
    T("ARMARÍA", .52, .495, 0, 42, size=.12, color="#141414", font="marcador", grosor=2),
    T("POR TI?", .47, .645, 0, 42, size=.19, color="#141414", font="marcador", grosor=2)]))
# A5 108-156: retrato; a los 20 cuadros la foto se rompe en paneles y las palabras ocupan los huecos
celdas = [{"f0": 20, "f1": 34, "r": [0, 0, .49, .49]}, {"f0": 20, "f1": 34, "r": [.51, 0, 1, .49]},
          {"f0": 20, "f1": 48, "r": [.51, .51, 1, 1]}, {"f0": 34, "f1": 48, "r": [0, 0, .49, .49]}]
shots.append(shot(48, [
    {"tipo": "marco", "src": BOUTS, "x": .5, "y": .49, "w": .714, "h": .788, "zoom": 1.25, "cy": .42,
     "push": [1, 1.05], "celdas": celdas, "hueco": 14},
    T("qué", .47, .49, 0, 20),
    T("amigos", .33, .69, 20, 48, size=MED, color="#111111"),
    T("colegas", .51, .475, 34, 48, size=MED, color="#111111", anchor="l")]))
# A6 156-186: grupo; manchas blancas crecen sobre las caras a 12 fps, luego trazos sobre cuerpos y bandas en los ojos
tapar = {"d": "tapar", "caras": [[.26, .33, .065], [.79, .34, .06]], "crece": [2, 14],
         "cuerpos": [[.16, .40, .36, .80], [.70, .42, .90, .75]], "f_cuerpos": 17, "bandas_desde": 26}
shots.append(shot(30, [
    {"tipo": "marco", "src": OFF, "in": 1, "x": .5, "y": .50, "w": .82, "h": .555, "extras": [tapar]},
    T("gente que ya lo probó", .5, .505, 0, 30, size=SMALL)]))
# A7 186-233: personaje dibujado (original) con palabras alrededor; la frase pasa detrás de la cabeza y luego delante
shots.append(shot(47, [
    T("frente a una cámara", .5, .34, 18, 27, size=SMALL, color="#111111"),
    {"tipo": "personaje", "cual": "claqueta", "x": .47, "y": [1.0, 1.08], "s": 1.08, "ease": "out", "f0": 0, "f1": 47},
    T("podría", .24, .21, 0, 18, size=SMALL, color="#111111"),
    T("sentarse", .70, .15, 8, 18, size=SMALL, color="#111111"),
    T("aquí", .66, .43, 8, 18, size=SMALL, color="#111111"),
    T("frente a una cámara", .5, .34, 27, 47, size=SMALL, color="#111111")]))
# A8 233-280: foto en B/N que se encoge 1.0 -> 0.76; mancha roja, halo de puntos, espiral y recorte rasgado
extras = [{"d": "mancha", "x": .58, "y": .56, "r": .12, "color": "#ce625f", "f1": 9},
          {"d": "puntos", "x": .57, "y": .42, "r": .26, "color": "#89bdd4", "f0": 9, "f1": 30, "n": 10},
          {"d": "espiral", "x": .57, "y": .50, "r": .19, "color": "#d6cb4c", "f0": 27, "f1": 36}]
shots.append(shot(47, [
    {"tipo": "marco", "src": TINTO, "bw": True, "bw_contraste": 1.7, "grade": [1.15, 25], "zoom": 2.6, "cx": .47, "cy": .19, "x": .49, "y": .50, "w": .823, "h": .625,
     "s": [1, .70], "extras": extras, "rasgado": {"f0": 36, "tiras": [.30, .30, .40, .12]}},
    {"tipo": "recorte", "x": .80, "y": .56, "r": .045, "color": "#b4998c", "f0": 38, "mov": [-.002, 0]},
    T("y", .5, .44, 0, 7, color="#111111"), T("contar", .5, .44, 7, 13, color="#111111"),
    T("la", .5, .44, 13, 19, color="#111111"), T("historia", .5, .44, 19, 31, color="#111111"),
    T("de", .5, .44, 31, 35, color="#111111"), T("ti", .5, .47, 35, 47, color="#111111")]))
# A9 280-300: marco fijo grande, frase chica blanca
shots.append(shot(20, [
    {"tipo": "marco", "src": OCN, "in": 1, "x": .51, "y": .50, "w": .90, "h": .765},
    T("lo sé, suena raro", .5, .50, 0, 20, size=SMALL)]))
# ---------------------------------------------------------------- B (780-880)
L_, R_ = .291, .706
split = [{"tipo": "marco", "src": CRW, "in": 0.5, "x": L_, "y": .50, "w": .402, "h": .712, "cx": .3},
         {"tipo": "marco", "src": CRW, "in": 2.5, "x": R_, "y": .50, "w": .402, "h": .712, "cx": .7}]
shots.append(shot(25, split + [
    T("en la vida", L_, .47, 0, 13, size=.055), T("ahora mismo", R_, .47, 0, 13, size=.055),
    T("a veces", L_, .47, 13, 25, size=.055), T("me siento", R_, .47, 13, 25, size=.055)]))
split2 = [dict(c, **{"in": c["in"] + 25 / 24}) for c in split]
shots.append(shot(24, split2 + [
    T("MUY", .40, .30, 0, 24, size=.27, font="fino"), T("OCUPADO", .5, .62, 0, 24, size=.24, font="fino")]))
shots.append(shot(51, [
    T("nervioso", .22, .46, 0, 51, size=.052, color="#111111"),
    T("por empezar", .70, .46, 0, 51, size=.052, color="#111111"),
    {"tipo": "personaje", "cual": "sudadera", "x": .5, "y": 1.0, "s": [.55, .72], "f0": 0, "f1": 51},
    {"tipo": "arbustos", "y": 1.0, "f0": 2},
    {"tipo": "recorte", "x": .93, "y": .0, "r": .02, "color": "#7f8fa6", "f0": 6, "mov": [0, .0025], "seed": 3}]))
# ---------------------------------------------------------------- C (1379-1439)
shots.append(shot(60, [
    {"tipo": "recorte", "x": .03, "y": .11, "r": .05, "color": "#d9b9a8", "f0": 0, "f1": 6, "mov": [-.006, 0]},
    {"tipo": "vaso", "x": .49, "y": .52, "h": .34, "s": [1, .9], "nivel": [[0, .72], [50, .22], [60, .45]]},
    T("solemos compartir solo eso", .5, .505, 0, 26, size=.046),
    T("cuando ya", .5, .505, 26, 39, size=.075),
    T("lo superamos", .5, .505, 47, 60, size=.092)], fondo="fieltro", panel=[.031, .05, .954, .949]))
# ---------------------------------------------------------------- D (1807-1870)
shots.append(shot(63, [
    {"tipo": "marco", "src": FAC, "in": .5, "x": .5, "y": .50, "w": .446, "h": .79, "f1": 22},
    {"tipo": "marco", "src": FAC, "in": 1.4, "x": .5, "y": .50, "w": .446, "h": .79, "zoom": 1.45, "cy": .35, "f0": 22},
    T("si", .045, .23, 0, 22, size=.055, color="#111111", anchor="l"),
    T("ellos", .735, .385, 6, 22, size=.055, color="#111111", anchor="l"),
    T("no", .2, .49, 11, 22, size=.055, color="#111111"),
    T("tuvieran que", .735, .65, 17, 22, size=.055, color="#111111", anchor="l"),
    {"tipo": "apilado", "t": "lo filtraran con ánimo", "x": .45, "y": .53, "size": .05, "color": "#111111",
     "n": 3, "cada": 3, "dx": .009, "dy": .045, "f0": 22}]))

edl = {"w": WH[0], "h": WH[1], "fps": 24,
       "finish": {"vignette": 0, "grain": 0.012, "bloom": 0, "soft": 0, "ca": 0, "cap": 1.0, "scanlines": 0},
       "shots": shots, "captions": []}
json.dump(edl, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), OUT), "w"), ensure_ascii=False, indent=1)
print(OUT, "cuadros:", sum(s["dur"] for s in shots))
