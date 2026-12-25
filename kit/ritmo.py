#!/usr/bin/env python3
"""ritmo.py: recetas de montaje que transforman un EDL ya armado (no tocan el material ni el formato).

Salen del desarrollo completo de los reels de referencia: son decisiones de RITMO, no efectos, así que sirven con
cualquier skill del kit y en 16:9, 9:16 o 1:1 (el EDL conserva su w/h).

  python3 kit/ritmo.py edl.json salida.json parpadeo  --a 2 --b 3 [--cuadros 16 --paso 2]
        alterna los planos a y b cada `paso` cuadros durante `cuadros` (medido: 1–2 cuadros, 0.5–0.6 s), justo antes de b
  python3 kit/ritmo.py edl.json salida.json contraplano --plano 4 --src otro.mp4 [--cada 24 --dura 5 --desde 0]
        mete insertos de `dura` cuadros de otro ángulo cada `cada` cuadros dentro de un plano largo (medido: 5 c cada 0.6–1.3 s)
  python3 kit/ritmo.py edl.json salida.json rafaga --plano 4 --srcs a.mp4 b.jpg c.mp4 ... [--dura 5]
        sustituye el arranque del plano por una ráfaga de 6–9 planos de 4–6 cuadros de la misma idea
  python3 kit/ritmo.py edl.json salida.json eco --de 0 --a 5 [--giro 11 --negativos 2]
        segunda vuelta: repite los planos de..a al final con giro de 10–12°, y un negativo de 1 cuadro en cada corte
  python3 kit/ritmo.py edl.json salida.json cierre --ganchos 0 1 2 [--dura 12 --final 120]
        cierre en eco: repite planos del gancho, cortos, y alarga el último plano `final` cuadros sin texto
  python3 kit/ritmo.py edl.json salida.json frases --palabras palabras.json [--min 18]
        mueve los cortes al inicio de cada frase de la voz (un plano por frase)

Los índices de plano empiezan en 0. Aviso: `parpadeo` destella rápido; úsalo una sola vez por pieza.
"""
import sys, json, copy, argparse


def _parte(s, desde, dur):
    """Tramo [desde, desde+dur) de un plano, sin transición de entrada si no empieza en 0."""
    t = copy.deepcopy(s)
    t["skip"] = s.get("skip", 0) + desde
    t["dur"] = dur
    if desde:
        t.pop("tin", None)
    for k in ("gfx", "accent", "tout"):
        if desde and k in t and k != "gfx":
            t.pop(k)
    return t


def _mover_captions(e, desde, delta):
    for c in e.get("captions", []):
        if c.get("f", 0) >= desde:
            c["f"] += delta


def _inicio(e, k):
    return sum(s["dur"] for s in e["shots"][:k])


def parpadeo(e, a, b, cuadros=16, paso=2):
    S = e["shots"]
    A, B = S[a], S[b]
    cuadros = min(cuadros, A["dur"] - 1, B["dur"] - 1)
    out, usadoA, usadoB = [], A["dur"] - cuadros, 0
    A2 = _parte(A, 0, A["dur"] - cuadros)
    n, turno = 0, 0
    while n < cuadros:
        d = min(paso, cuadros - n)
        if turno % 2 == 0:
            out.append(_parte(B, usadoB + n, d))
        else:
            out.append(_parte(A, usadoA + n, d))
        out[-1].pop("gfx", None)
        n += d
        turno += 1
    B2 = _parte(B, 0, B["dur"])
    B2.pop("tin", None)
    S[a:a + 1] = [A2] + out if b == a + 1 else [A2]
    if b != a + 1:
        k = S.index(B)
        S[k:k] = out
        S[S.index(B)] = B2
    else:
        S[S.index(B)] = B2
    return e


def contraplano(e, plano, src, cada=24, dura=5, desde=0, entrada=0.0, cam=None):
    """cam: encuadre del inserto (por defecto el del motor); en vertical ponle su "x"."""
    S = e["shots"]
    P = S[plano]
    out, f, n = [], 0, 0
    while f < P["dur"]:
        tramo = min(cada if f >= desde else desde or cada, P["dur"] - f)
        if P["dur"] - (f + tramo) < dura + cada:          # el final se queda largo: ahí se suelta la tensión
            tramo = P["dur"] - f
        out.append(_parte(P, f, tramo))
        f += tramo
        if f < P["dur"]:
            ins = {"src": src, "dur": dura, "in": entrada + n * 0.7, "look": P.get("look", "none"), "clean": P.get("clean", False)}
            if cam:
                ins["cam"] = copy.deepcopy(cam)
            for k in ("post", "finish", "fx"):
                if k in P:
                    ins[k] = copy.deepcopy(P[k])
            out.append(ins)
            f += dura
            n += 1
    for q, t in enumerate(out):
        if q and "gfx" in t:
            t.pop("gfx")
    S[plano:plano + 1] = out
    return e


def rafaga(e, plano, srcs, dura=5):
    """srcs: rutas, o [ruta, segundo] / [ruta, segundo, {"cam": {…}}] para elegir el instante y el encuadre de cada golpe."""
    S = e["shots"]
    P = S[plano]
    total = min(len(srcs) * dura, P["dur"] - 6)
    out = []
    for q, src in enumerate(srcs[: total // dura]):
        src, ini, mas = (list(src) + [0.2, {}][len(src) - 1:] if isinstance(src, (list, tuple)) else [src, 0.2, {}])
        t = {"src": src, "dur": dura, "in": ini, "look": P.get("look", "none"), "clean": P.get("clean", False),
             "cam": {"s": [1.08, 1.0] if q % 2 else [1.0, 1.08], "x": [0, 0], "y": [0, 0], "ease": "linear"}}
        t.update(copy.deepcopy(mas))
        for k in ("post", "finish"):
            if k in P:
                t[k] = copy.deepcopy(P[k])
        out.append(t)
    resto = _parte(P, len(out) * dura, P["dur"] - len(out) * dura)
    if "tin" in P and out:
        out[0]["tin"] = P["tin"]
    S[plano:plano + 1] = out + [resto]
    return e


def eco(e, de, a, giro=11.0, negativos=2):
    S = e["shots"]
    base = _inicio(e, len(S)) - _inicio(e, de)
    vuelta = []
    for q, s in enumerate(S[de:a + 1]):
        t = copy.deepcopy(s)
        cam = t.setdefault("cam", {})
        rz = cam.get("rz", [0, 0])
        g = giro if q % 2 == 0 else -giro
        cam["rz"] = [rz[0] + g, rz[1] + g]
        sc = cam.get("s", [1, 1])
        cam["s"] = [sc[0] * 1.22, sc[1] * 1.22]          # el giro descubre las esquinas: se amplía para taparlas
        if negativos:
            t["accent"] = ["invert"] * min(negativos, 2)
        vuelta.append(t)
    extra = [dict(c, f=c["f"] + base) for c in e.get("captions", []) if _inicio(e, de) <= c.get("f", 0) < _inicio(e, a + 1)]
    S.extend(vuelta)
    e.setdefault("captions", []).extend(extra)
    return e


def cierre(e, ganchos, dura=12, final=120):
    S = e["shots"]
    fin = _inicio(e, len(S))
    ult = S[-1]
    rep = []
    for g in ganchos:
        t = _parte(S[g], 0, min(dura, S[g]["dur"]))
        t.pop("gfx", None)
        t.pop("tin", None)
        rep.append(t)
    S[-1:] = rep + [ult]
    ult["dur"] = ult["dur"] + final
    e["captions"] = [c for c in e.get("captions", []) if c.get("f", 0) < fin - (ult["dur"] - final)]   # el final va sin texto
    return e


def frases(e, palabras, minimo=18):
    """Reparte los planos existentes: el corte k cae en el inicio de la frase k (punto, signo o pausa > 0.45 s)."""
    fps = e.get("fps", 24)
    ini, prev = [0], None
    for w in palabras:
        if prev is not None and (prev["w"].rstrip()[-1:] in ".?!…" or w["s"] - prev["e"] > 0.45):
            f = int(round(w["s"] * fps))
            if f - ini[-1] >= minimo:
                ini.append(f)
        prev = w
    total = max(_inicio(e, len(e["shots"])), int(round(palabras[-1]["e"] * fps)) + fps // 2)
    ini.append(total)
    S = e["shots"]
    out = []
    for k in range(len(ini) - 1):
        s = copy.deepcopy(S[k % len(S)])
        s["dur"] = ini[k + 1] - ini[k]
        out.append(s)
    e["shots"] = out
    return e


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("edl"); ap.add_argument("salida")
    ap.add_argument("receta", choices=["parpadeo", "contraplano", "rafaga", "eco", "cierre", "frases"])
    for n, k in (("--a", int), ("--b", int), ("--cuadros", int), ("--paso", int), ("--plano", int), ("--cada", int), ("--dura", int),
                 ("--desde", int), ("--de", int), ("--giro", float), ("--negativos", int), ("--final", int), ("--min", int)):
        ap.add_argument(n, type=k)
    ap.add_argument("--src"); ap.add_argument("--srcs", nargs="+"); ap.add_argument("--ganchos", nargs="+", type=int); ap.add_argument("--palabras")
    a = ap.parse_args()
    e = json.load(open(a.edl, encoding="utf-8"))
    antes = _inicio(e, len(e["shots"]))
    op = lambda **k: {x: y for x, y in k.items() if y is not None}
    if a.receta == "parpadeo":
        parpadeo(e, a.a, a.b, **op(cuadros=a.cuadros, paso=a.paso))
    elif a.receta == "contraplano":
        contraplano(e, a.plano, a.src, **op(cada=a.cada, dura=a.dura, desde=a.desde))
    elif a.receta == "rafaga":
        rafaga(e, a.plano, a.srcs, **op(dura=a.dura))
    elif a.receta == "eco":
        eco(e, a.de, a.a, **op(giro=a.giro, negativos=a.negativos))
    elif a.receta == "cierre":
        cierre(e, a.ganchos, **op(dura=a.dura, final=a.final))
    else:
        frases(e, json.load(open(a.palabras, encoding="utf-8")), **op(minimo=a.min))
    json.dump(e, open(a.salida, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("%s: %d planos, %d → %d cuadros" % (a.receta, len(e["shots"]), antes, _inicio(e, len(e["shots"]))))


if __name__ == "__main__":
    main()
