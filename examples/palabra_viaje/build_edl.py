"""«La ventana»: palabra centrada sobre tomas de viaje (estilo de los reels DdNV-5dRAqI y Df_HqhsOl46).

Un viaje a la nieve contado por quien se dio cuenta de algo: hay gente que te deja la ventana. Gancho con bloque de
palabras de tamaños mezclados, luego una sola palabra al centro al paso de la voz, y al final regresa la toma del gancho
para que el bucle empate («déjale la ventana» -> «hay gente que te deja la ventana»).

  edl_169.json  edl_916.json  edl_DdNV.json (1:1, el formato de los reels)   edl.json = edl_916.json
  edl_Df_H_169.json  edl_Df_H_916.json  edl_Df_H.json   la misma pieza con letra y color de AI Lab School

Uso:  python3 build_edl.py [--formato 16:9|9:16|1:1]
      python3 ../../kit/proedit.py edl_169.json --still 200 prueba.png
Material: python3 ../../kit/material.py .  (clips de Mixkit; ver CREDITS.md). Texto propio.
"""
import json, os, re, argparse

HERE = os.path.dirname(os.path.abspath(__file__))
FPS = 24
FORMATOS = {"16:9": (1920, 1080), "9:16": (1080, 1920), "1:1": (1080, 1080)}
NEGRO = "#0b0d0c"

# ------------------------------------------------------------------------------------------------ voz
def silabas(w):
    w = re.sub(r"[^a-záéíóúüñ]", "", w.lower())
    w = re.sub(r"[aáeéoó][iuy]|[iu][aáeéoóiu]", "a", w)
    return max(1, len(re.findall(r"[aeiouáéíóúü]", w)))

def voz(t, frase, vel=5.4):
    """[(segundo, palabra)] a `vel` sílabas por segundo desde t. "·" = pausa de 0.3 s. Con voz grabada, usa sus tiempos."""
    out = []
    for w in frase.split():
        if w == "·":
            t += 0.3
            continue
        out.append((t, w))
        t += (silabas(w) + 0.35) / (vel + 0.9)
    return out

# ------------------------------------------------------------------------------------------------ cámara y color
def mira(W, H, u, v=0.5, s=1.0):
    """Encuadra el punto (u, v) de la toma al centro, con acercamiento s, sin enseñar la orilla. [desde, hasta] = paneo."""
    U, V, S = (list(a) if isinstance(a, (list, tuple)) else [a, a] for a in (u, v, s))
    xs, ys = [], []
    for u_, v_, s_ in zip(U, V, S):
        k = max(W / 16.0, H / 9.0) * s_
        bw, bh = 16 * k, 9 * k
        mx, my = max(0.0, (bw - W) / 2), max(0.0, (bh - H) / 2)
        xs.append(round(min(mx, max(-mx, (0.5 - u_) * bw)) / W, 4))
        ys.append(round(min(my, max(-my, (0.5 - v_) * bh)) / H, 4))
    return {"s": S, "x": xs, "y": ys, "auto_blur": False}

def pelicula(colores, W, H, **k):
    p = {"type": "pv_pelicula", "shadows": colores[0], "mids": colores[1], "highs": colores[2], "sat": 0.92, "tono": 0.25,
         "soft": 0.6 if W >= H else 0.35, "halation": 0.16, "bloom": 0.08, "grain": 0.005, "vignette": 0.12, "gamma": 1.0,
         "azules": 0.6}
    p.update(k)
    return p

NOCHE, NIEVE, BOSQUE, OCASO = (("#08130f", "#3a4a42", "#d6c694"), ("#0d1d18", "#8b937c", "#e2d8b6"),
                               ("#0a1712", "#5b6347", "#ddd2ae"), ("#0b130f", "#6d5c42", "#e6c896"))

# ------------------------------------------------------------------------------------------------ la pieza
# src = clip, en = segundo de entrada, dur = cuadros, dice = [(segundo dentro del plano, frase)]
# h / v / c = encuadre (u, v, acercamiento) en 16:9, 9:16 y 1:1. "negro": la palabra va en negro porque el centro es claro.
ALA = [{"camino": [[0, .80, .82], [140, .80, .82]], "tam": [.20, .22]}]        # matrícula del avión; abajo, la marca de la mochila
COCHE = [{"camino": [[0, .370, .662], [6, .383, .655], [16, .406, .643], [46, .505, .628]], "tam": [.034, .038]}]     # logotipo y placa de la camioneta
MOCHILA = [{"camino": [[0, 0.504, 0.696], [11, 0.488, 0.672], [22, 0.505, 0.666], [33, 0.501, 0.670], [44, 0.495, 0.664], [55, 0.505, 0.650], [66, 0.502, 0.650], [77, 0.504, 0.650], [87, 0.508, 0.653]],
            "tam": [.050, .100]},
           {"camino": [[0, 0.512, 0.785], [11, 0.493, 0.750], [22, 0.508, 0.735], [33, 0.504, 0.731], [44, 0.498, 0.719], [60, 0.504, 0.698], [87, 0.508, 0.694]], "tam": [.030, .040]}]
PLANOS = [
    {"src": "ventana", "en": 0.4, "dur": 84, "color": NOCHE, "h": (.5, .5, 1.0), "v": (.34, .5, 1.0), "c": (.40, .5, 1.0),
     "ajuste": {"tapa": ALA, "gamma": 1.25}},
    {"src": "curva", "en": 0.3, "dur": 66, "dice": [(0, "no lo dice · nomás se sienta en medio")], "color": NIEVE,
     "h": (.5, .5, 1.0), "v": (.40, .5, 1.0), "c": (.42, .5, 1.0), "ajuste": {"tapa": COCHE}},
    {"src": "bosque", "en": 0.4, "dur": 63, "dice": [(0, "y cuando aparece la nieve no mira la nieve")], "color": BOSQUE,
     "h": (.5, .5, 1.0), "v": (.60, .5, 1.0), "c": (.58, .5, 1.0)},
    {"src": "abrazo", "en": 0.5, "dur": 32, "dice": [(0, "te mira a ti")], "color": NIEVE,
     "h": (.66, .66, 1.45), "v": (.66, .5, 1.0), "c": (.66, .62, 1.2)},
    {"src": "cumbre", "en": 0.3, "dur": 74, "dice": [(0, "camina del lado del frío · trae guantes de más")], "color": NIEVE,
     "h": (.52, .43, 1.16), "v": (.60, .43, 1.16), "c": (.58, .43, 1.16), "ajuste": {"gamma": 0.88}},
    {"src": "espera", "en": 0.4, "dur": 42, "dice": [(0, "te espera en la subida")], "color": BOSQUE,
     "h": (.5, .5, 1.0), "v": (.52, .5, 1.0), "c": (.5, .5, 1.0)},
    {"src": "cabanas", "en": 0.2, "dur": 48, "dice": [(0, "y dice que se cansó")], "color": BOSQUE,
     "h": (.5, .5, 1.0), "v": (.60, .5, 1.0), "c": (.58, .5, 1.0), "ajuste": {"gamma": 1.1}},
    {"src": "fotos", "en": 0.7, "dur": 88, "dice": [(0, "y en las fotos del viaje casi no sale · porque las tomó")], "color": BOSQUE,
     "h": (.5, .445, 1.12), "v": (.50, .445, 1.12), "c": (.5, .445, 1.12), "ajuste": {"tapa": MOCHILA}},
    {"src": "luna", "en": 0.3, "dur": 30, "dice": [(0, "la próxima vez")], "color": OCASO,
     "h": (.5, .5, 1.0), "v": (.572, .5, 1.0), "c": (.53, .5, 1.0), "ajuste": {"azules": .15, "sat": .8, "gamma": .9}},
    {"src": "ventana", "en": 2.2, "dur": 54, "dice": [(0, "déjale la ventana")], "color": NOCHE, "h": (.5, .5, 1.0),
     "v": (.34, .5, 1.0), "c": (.40, .5, 1.0), "ajuste": {"tapa": ALA, "gamma": 1.25}},
]
# gancho: [palabra, x, línea base, alto de x] en lados cortos desde la esquina del bloque; la voz pone el cuadro
GANCHO = [["hay", 0, .092, .042], ["gente", .146, .092, .0728], ["que", .100, .180, .028], ["te", .200, .180, .028],
          ["deja", .260, .180, .0588], ["la", .030, .317, .028], ["ventana", .079, .317, .0868]]
SITIO = {"h": ([0, 0], .125, .14), "v": ([.5, .21], .09, .12), "c": ([0, 0], .09, .12)}     # ancla, x, y del bloque

def arma(W, H, letra):
    f = "v" if H > W else ("c" if H == W else "h")
    shots, words, t = [], [], 0
    for a in PLANOS:
        shots.append({"src": "src/%s.mp4" % a["src"], "dur": a["dur"], "in": a["en"], "speed": 1.0, "look": "none", "clean": True,
                      "cam": mira(W, H, *a[f]), "post": [pelicula(a["color"], W, H, **a.get("ajuste", {}))]})
        for s0, fr in a.get("dice", []):
            for s, w in voz(s0, fr):
                words.append([t + int(round(s * FPS)) - PLANOS[0]["dur"], w] + ([NEGRO] if a.get("negro") else []))
        t += a["dur"]
    ancla, x0, y0 = SITIO[f]
    k = letra.get("k", 1.0)
    cu = [int(round(s * FPS)) for s, _ in voz(0.08, " ".join(p[0] for p in GANCHO))]
    nota = {"type": "pv_nota", "over_finish": True, "color": "#ffffff", "font": letra["font"], "tracking": letra["nota"],
            "shadow": [0.011, 0.18], "ancla": ancla,
            "words": [dict({"w": w, "f": c, "x": round(x0 + x, 4), "y": round(y0 + y, 4), "xh": round(xh * k, 4)},
                           **({"color": letra["clave"]} if letra.get("clave") and w == "ventana" else {}))
                      for c, (w, x, y, xh) in zip(cu, GANCHO)]}
    shots[0]["gfx"] = [nota]
    if letra.get("clave"):
        words = [w[:2] + [letra["clave"]] if w[1] == "ventana" else w for w in words]
    return {"w": W, "h": H, "fps": FPS, "finish": {"vignette": 0, "grain": 0, "bloom": 0, "soft": 0, "ca": 0, "cap": 1},
            "shots": shots, "captions": [],
            "gfx": [{"type": "pv_palabra", "over_finish": True, "start": PLANOS[0]["dur"], "dur": t - PLANOS[0]["dur"], "words": words,
                     "xh": 0.058 * k, "y": 0.502, "font": letra["font"], "tracking": letra["track"], "color": "#ffffff",
                     "shadow": [0.011, 0.28], "max_w": 0.86}]}

INTER = {"font": "sans_xb", "nota": -0.07, "track": -0.065}
AILAB = {"font": "Montserrat-ExtraBold.ttf", "nota": -0.07, "track": -0.05, "k": 0.9, "clave": "#ff7a1a"}

def guarda(n, e):
    json.dump(e, open(os.path.join(HERE, n), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(n, e["w"], "x", e["h"], round(sum(s["dur"] for s in e["shots"]) / FPS, 1), "s")

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--formato", choices=list(FORMATOS))
    fmt = ap.parse_args().formato
    for f, (W, H) in FORMATOS.items():
        if fmt and f != fmt:
            continue
        tag = {"16:9": "169", "9:16": "916", "1:1": ""}[f]
        guarda("edl_%s.json" % (tag or "DdNV"), arma(W, H, INTER))
        guarda("edl_Df_H%s.json" % ("_" + tag if tag else ""), arma(W, H, AILAB))
        if f == "9:16":
            guarda("edl.json", arma(W, H, INTER))
