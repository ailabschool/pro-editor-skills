#!/usr/bin/env python3
"""Arma un montaje con bloques de distintas skills y revisa que embonen.

  python3 kit/bloques.py montaje.json --formato 16:9            # escribe montaje_169.json, listo para kit/proedit.py
  python3 kit/bloques.py montaje.json --formato 9:16 --render   # además lo renderiza a montaje_916.mp4
  python3 kit/bloques.py --continua montaje-collage-papel       # las piezas que siguen a esa skill, listas para pegar
  python3 kit/bloques.py --combina montaje-collage-papel        # con qué estilos pega, con cuáles necesita puente y con cuáles no
  python3 kit/bloques.py --combina skill-a skill-b              # solo esa pareja, con el porqué
  python3 kit/bloques.py --plantilla tutorial > montaje.json    # estructura de bloques por tipo de video (sin nombre: la lista)
  python3 kit/bloques.py --pieles                               # las pieles disponibles

montaje.json:
  {"piel": "montaje-biografia-texto-grande",          piel por defecto de las piezas
   "fps": 24,
   "bloques": [
     {"edl": "../biografia_texto/edl.json", "de": 0, "a": 124, "skill": "montaje-biografia-texto-grande"},
     {"pieza": "dato", "dur": 60, "valor": 40, "sufijo": "%", "texto": "menos *tiempo*"},
     {"puente": "pero", "dur": 18},
     {"pieza": "cita", "dur": 84, "texto": "...", "autor": "..."} ]}

Para encuadrar o acomodar distinto en un formato, cualquier parte del bloque acepta su ajuste: "toma": {"src": "a.mp4", "9:16": {"cam": {...}}}.
Un bloque con "edl" entra completo como un solo plano: conserva sus cuadros por segundo, subtítulos, gráficos y acabado, aunque
los demás sean distintos. Si apuntas al EDL de un formato y pides el otro, busca solo el hermano (edl_169.json / edl_916.json).
Cada bloque acepta "une": "corte" | nombre de transición | {"type", "frames"} para mandar tú en la unión; si no, se elige sola.
"""
import argparse, json, math, os, sys

KIT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, KIT)
TAM = {"16:9": (1920, 1080), "9:16": (1080, 1920), "1:1": (1080, 1080), "4:5": (1080, 1350)}
SUF = {"16:9": "169", "9:16": "916", "1:1": "11", "4:5": "45"}
CUADROS = {"flash": 4, "dip": 6, "fade": 7, "blurfade": 7, "streak": 6, "glitch": 6, "tiles": 5, "zoom": 5, "tg_iris": 6, "tg_fuga": 12,
           "tg_quemado": 8, "tg_rasgado": 18, "tg_mancha": 20, "tg_garabatos": 10, "tg_persiana": 12, "tg_radial": 9, "tg_tapa": 14, "tg_temblor": 12}
DESTELLO = ("flash", "tg_quemado", "tg_radial")
TEXTO = ("dato", "comparacion", "barras", "linea", "cita", "pregunta", "definicion", "capitulo", "lista", "cierre")
CPS = 17.0                                                     # letras por segundo que se alcanzan a leer en pantalla


def lee(p):
    with open(p, encoding="utf-8") as fh:
        return json.load(fh)


# ----------------------------------------------------------------------------- pieles y combinaciones
def pieles():
    return {k: v for k, v in lee(os.path.join(KIT, "pieles.json")).items() if not k.startswith("_")}


def piel(n, T=None):
    """Una piel por nombre, o a tu medida: {"como": "nombre", "acento": "#..."}."""
    T = T or pieles()
    if isinstance(n, dict):
        return dict(piel(n["como"], T) if n.get("como") else {}, **{k: v for k, v in n.items() if k != "como"})
    if n not in T:
        raise SystemExit(f"No conozco la piel «{n}». Las que hay: " + ", ".join(sorted(T)))
    p = T[n]
    return dict(piel(p["como"], T), **{k: v for k, v in p.items() if k != "como"}) if p.get("como") else p


def _lab(c):
    c = c.lstrip("#")
    v = [int(c[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    v = [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in v]
    x = (.4124 * v[0] + .3576 * v[1] + .1805 * v[2]) / .9505; y = .2126 * v[0] + .7152 * v[1] + .0722 * v[2]; z = (.0193 * v[0] + .1192 * v[1] + .9505 * v[2]) / 1.089
    f = lambda t: t ** (1 / 3) if t > .008856 else 7.787 * t + 16 / 116
    return 116 * f(y) - 16, 500 * (f(x) - f(y)), 200 * (f(y) - f(z))


def _tono(c):
    L, a, b = _lab(c)
    return math.degrees(math.atan2(b, a)) % 360, math.hypot(a, b)


def _estilo(p, que):
    """Luz, acento y paso con los que se compara un estilo con otro: «estilo» en kit/pieles.json; si no lo trae, los de la piel."""
    v = (p.get("estilo") or {}).get(que)
    return v if v else p["fondo"]["color"] if que == "luz" else p.get("paso", 1) if que == "paso" else p.get("acento", "#ffffff")


# qué texturas conviven: 2 = de la misma familia, 1 = se toleran, 0 = se pelean
_TEX = {frozenset(k.split("+")): v for k, v in {
    "pelicula+papel": 1, "pelicula+plano": 1, "pelicula+digital": 1, "pelicula+unbit": 2, "papel+plano": 1, "papel+digital": 0,
    "papel+unbit": 1, "plano+digital": 2, "plano+unbit": 1, "digital+unbit": 1}.items()}
_LET = {frozenset(k.split("+")): v for k, v in {
    "sans+serif": 2, "sans+mono": 2, "sans+gotica": 1, "sans+mano": 1, "sans+caligrafica": 2, "sans+didona": 1, "sans+redonda": 1, "sans+comica": 1,
    "serif+mano": 2, "serif+caligrafica": 1, "serif+didona": 1, "serif+gotica": 1, "serif+mono": 1, "serif+redonda": 0, "serif+comica": 0,
    "gotica+caligrafica": 0, "gotica+didona": 0, "gotica+mano": 0, "gotica+comica": 0, "gotica+mono": 1, "gotica+redonda": 0,
    "mano+comica": 1, "mano+caligrafica": 0, "mano+redonda": 1, "mano+didona": 0, "mano+mono": 0, "caligrafica+didona": 1, "caligrafica+comica": 0,
    "caligrafica+mono": 0, "caligrafica+redonda": 0, "didona+comica": 0, "didona+mono": 0, "didona+redonda": 0, "redonda+comica": 1, "mono+comica": 0, "mono+redonda": 0}.items()}
_TONO = {frozenset(k.split("+")): v for k, v in {
    "serio+calido": 2, "serio+intenso": 2, "serio+claro": 2, "serio+raro": 1, "serio+divertido": 0, "calido+intenso": 1, "calido+claro": 2, "calido+raro": 1,
    "calido+divertido": 1, "intenso+claro": 1, "intenso+raro": 2, "intenso+divertido": 1, "claro+raro": 1, "claro+divertido": 2, "raro+divertido": 1}.items()}


def combina(a, b, T=None):
    """Qué tan bien embonan dos estilos. -> {"nota" 0-100, "veredicto", "favor": [...], "contra": [...], "une"}"""
    T = T or pieles()
    A, B = piel(a, T), piel(b, T)
    favor, contra, n = [], [], 0.0
    # luz del fondo (la del reel de cada estilo, no la del fondo de sus piezas, que siempre es más sobrio)
    la, lb = _lab(_estilo(A, "luz"))[0], _lab(_estilo(B, "luz"))[0]
    dl = abs(la - lb)
    if dl < 14:
        n += 16; favor.append("fondos con la misma luz: el corte no deslumbra")
    elif dl < 45:
        n += 10
    else:
        n += 2
    # color de acento
    (ha, ca), (hb, cb) = _tono(_estilo(A, "acento")), _tono(_estilo(B, "acento"))
    d = min(abs(ha - hb), 360 - abs(ha - hb))
    if min(ca, cb) < 14:
        n += 16; favor.append("uno de los dos casi no usa color, así que el acento del otro manda")
    elif d < 28:
        n += 20; favor.append("comparten color de acento")
    elif d < 75:
        n += 12
    else:
        n += 3; contra.append("los acentos compiten: usa uno solo en todo el video")
    # textura, letra, tono
    for k, tab, w, si, no in (("textura", _TEX, 24, "misma textura", "texturas que se pelean"), ("letra", _LET, 18, "letras que se llevan", "letras con demasiada personalidad las dos"),
                              ("tono", _TONO, 16, "mismo tono", "cuentan con tonos opuestos")):
        x, y = A[k], B[k]
        v = 2 if x == y else tab.get(frozenset((x, y)), 1)
        n += w * v / 2
        nom = {"unbit": "blanco y negro puro", "pelicula": "película", "calido": "cálido", "gotica": "gótica", "caligrafica": "caligráfica", "comica": "de cómic", "mano": "a mano"}
        x, y = nom.get(x, x), nom.get(y, y)
        if v == 2 and x == y:
            favor.append(f"{si} ({x})")
        elif v == 0:
            contra.append(f"{no} ({x} y {y})")
    # energía y cadencia
    de = abs(A.get("energia", 3) - B.get("energia", 3))
    n += {0: 6, 1: 6, 2: 3}.get(de, 0)
    if de >= 3:
        contra.append("uno va muy rápido y el otro muy lento: baja o sube la energía en medio")
    if (_estilo(A, "paso") > 1) != (_estilo(B, "paso") > 1):
        contra.append("uno se mueve a pasos (12 cuadros) y el otro continuo: se nota el cambio")
        n -= 4
    if dl >= 45:                                               # al final: casi siempre se arregla con un puente
        contra.append("uno es claro y el otro oscuro: el corte seco deslumbra")
    favor.sort(key=lambda x: x.startswith("fondos"))           # lo que distingue a la pareja, primero
    n = int(max(0, min(100, round(n))))
    ver = "pega directo" if n >= 72 else "con puente" if n >= 48 else "no conviene"
    une = [x for x in A.get("une", ["corte"])]
    return dict(nota=n, veredicto=ver, favor=favor, contra=contra, une=une, dl=lb - la)


def cmd_combina(nom):
    T = pieles()
    if len(nom) == 2:
        r = combina(*nom, T=T)
        print(f"{nom[0]} + {nom[1]}: {r['veredicto']} ({r['nota']}/100)")
        for x in r["favor"]: print("  + " + x)
        for x in r["contra"]: print("  - " + x)
        if r["veredicto"] != "pega directo":
            print("  → mete entre los dos {\"puente\": \"palabra\"} o una pieza neutra (pregunta, dato) con la piel del primero")
        return
    piel(nom[0], T)
    f = sorted(((combina(nom[0], b, T), b) for b in T if b != nom[0] and not T[b].get("como") and T[nom[0]].get("como") != b), key=lambda x: -x[0]["nota"])
    for v in ("pega directo", "con puente", "no conviene"):
        g = [(r, b) for r, b in f if r["veredicto"] == v]
        print(f"\n{v.upper()}")
        for r, b in g:
            q = (r["favor"] if v == "pega directo" else r["contra"]) or r["favor"] or ["sin nada en contra, pero tampoco se parecen"]
            print(f"  {r['nota']:3d}  {b:42s} {'; '.join(q[:2])}")


def cmd_continua(n):
    C = lee(os.path.join(KIT, "continuaciones.json"))
    if n not in C["skills"]:
        raise SystemExit(f"No tengo continuaciones para «{n}». Las hay para: " + ", ".join(sorted(C["skills"])))
    c = C["skills"][n]
    print(f"Después de {n}:")
    for x in c["piezas"]:
        print(f"\n# {x['porque']}")
        print(json.dumps(dict(x["bloque"], piel=n), ensure_ascii=False))


def cmd_plantilla(n):
    C = lee(os.path.join(KIT, "continuaciones.json"))["plantillas"]
    if not n or n not in C:
        for k, v in C.items():
            print(f"{k:14s} {v['para']}")
        return
    v = C[n]
    print(json.dumps({"_para": v["para"], "_nota": v["nota"], "piel": v["piel"], "fps": 24, "bloques": v["bloques"]}, ensure_ascii=False, indent=1))


# ----------------------------------------------------------------------------- armar
def busca_formato(p, f):
    """El EDL del bloque en el formato pedido: el mismo, o su hermano. -> (ruta, ¿es el formato?)"""
    W, H = TAM[f]
    e = lee(p)
    ok = lambda x: abs(x.get("w", 1920) / x.get("h", 1080) - W / H) < .02
    if ok(e):
        return p, True
    d, b = os.path.split(p)
    r = os.path.splitext(b)[0]
    for s in ("_169", "_916", "_11", "_45"):
        if r.endswith(s):
            r = r[:-len(s)]
    for c in (f"{r}_{SUF[f]}.json", f"{r}.json"):
        q = os.path.join(d, c)
        if os.path.exists(q) and ok(lee(q)):
            return q, True
    return p, False


LEE = dict.fromkeys(("texto", "titulo", "respuesta", "palabra", "puntos", "nombre", "prefijo", "sufijo"), 1.0)   # lo que el público lee completo…
LEE.update(dict.fromkeys(("autor", "cargo", "nota", "silabas", "clase", "pie"), .4))                            # …y lo que mira de reojo


def _letras(b):
    """Letras que hay que alcanzar a leer en una pieza (sin rutas, colores ni ajustes)."""
    n = 0
    def rec(v, k=""):
        nonlocal n
        if isinstance(v, str):
            n += LEE.get(k, 0) * len(v.replace("*", "").replace("|", ""))
        elif isinstance(v, dict):
            for a, x in v.items():
                if a not in ("toma", "retrato", "imagen", "toma_respuesta", "logo"): rec(x, a)
        elif isinstance(v, list):
            for x in v: rec(x, k)
    rec({k: v for k, v in b.items() if not k.startswith("_")})
    return int(round(n))


ARCHIVOS = ("src", "imagen", "logo", "edl")                     # claves que llevan una ruta (a cualquier profundidad)


def _rutas(v, rel, k=""):
    """Copia de un bloque con todas sus rutas relativas al EDL de salida: toma, retrato, toma_respuesta, hitos[].toma, puntos[].toma, a.toma…"""
    if isinstance(v, dict): return {a: _rutas(x, rel, a) for a, x in v.items()}
    if isinstance(v, list): return [_rutas(x, rel, k) for x in v]
    return rel(v) if isinstance(v, str) and v and k in ARCHIVOS else v


def _formato(v, f):
    """Ajustes por formato: cualquier parte de un bloque puede llevar "9:16": {...} (o "16:9", "1:1", "4:5") con lo que cambia ahí."""
    if isinstance(v, list): return [_formato(x, f) for x in v]
    if not isinstance(v, dict): return v
    return {k: _formato(x, f) for k, x in dict({k: x for k, x in v.items() if k not in TAM}, **(v.get(f) or {})).items()}


def _tomas(v):
    """¿La pieza lleva alguna toma filmada o foto, aunque sea dentro de un punto o de un lado?"""
    if isinstance(v, dict): return any(a in ("toma", "retrato", "toma_respuesta", "imagen") and x or _tomas(x) for a, x in v.items() if a != "_start")
    return any(_tomas(x) for x in v) if isinstance(v, list) else False


def arma(m, base, sal, f, medir=True):
    """montaje -> (EDL, avisos)"""
    T = pieles()
    W, H = TAM[f]
    fps = m.get("fps", 24)
    seg = fps / 24.0
    avisos, planos = [], []
    rel = lambda p: os.path.relpath(os.path.join(base, p) if not os.path.isabs(p) else p, sal).replace(os.sep, "/")
    ult = m.get("piel")
    for j, b in enumerate(m["bloques"]):
        b = _formato(b, f)
        une = b.pop("une", None)
        nom = b.pop("nombre", None)
        if "edl" in b:
            p = b["edl"] if os.path.isabs(b["edl"]) else os.path.join(base, b["edl"])
            if not os.path.exists(p):
                raise SystemExit(f"Bloque {j + 1}: no encuentro {b['edl']} (se busca desde {base}).")
            q, bien = busca_formato(p, f)
            if not bien:
                avisos.append(f"bloque {j + 1}: {os.path.basename(p)} no existe en {f}; entra al centro sobre su propio fondo desenfocado. Genéralo con su build_edl.py --formato {f}")
            e = lee(q)
            tot = sum(s["dur"] for s in e["shots"])
            de, a = b.get("de", 0), min(b.get("a", tot), tot)
            if a <= de:
                raise SystemExit(f"Bloque {j + 1}: «a» ({a}) debe ser mayor que «de» ({de}); ese EDL dura {tot} cuadros.")
            v = b.get("velocidad", 1.0)
            dur = max(1, int(round((a - de) / e.get("fps", 24) * fps / v)))
            pl = b.get("skill") or b.get("piel") or ult
            s = {"scene": "bl_anidado", "edl": rel(q), "de": de, "a": a, "dur": dur, "clean": True}
            if v != 1.0: s["velocidad"] = v
            info = dict(tipo="edl", piel=pl, nombre=nom or (b.get("skill") or os.path.basename(os.path.dirname(q))))
            if b.get("rotulo"):                                # nombre y cargo encima de la toma
                g = dict(b["rotulo"], type="bl_rotulo"); g.setdefault("piel", pl); g.setdefault("start", int(8 * seg)); g.setdefault("dur", min(int(66 * seg), dur - g["start"]))
                s["gfx"] = s.get("gfx", []) + [dict(g, over_finish=True)]
            if b.get("ficha"):
                g = dict(b["ficha"], type="bl_ficha"); g.setdefault("piel", pl); g.setdefault("start", int(8 * seg)); g.setdefault("dur", min(int(66 * seg), dur - g["start"]))
                s["gfx"] = s.get("gfx", []) + [dict(g, over_finish=True)]
        elif "puente" in b:
            pl = b.pop("piel", None) or ult
            tx = b.pop("puente")
            s = dict({"scene": "bl_puente", "dur": int((18 if tx else 12) * seg), "clean": True, "piel": pl}, **b)
            if tx: s["texto"] = tx
            info = dict(tipo="puente", piel=pl, nombre=f"puente «{tx}»" if tx else "puente")
        elif "pieza" in b:
            z = b.pop("pieza")
            pl = b.pop("piel", None) or ult
            if not pl:
                raise SystemExit(f"Bloque {j + 1}: falta la piel. Ponla en el bloque o arriba, en \"piel\".")
            b = _rutas(b, rel)
            n = _letras(b)
            nec = (n / CPS + .5) * fps
            s = dict({"scene": "bl_" + z, "piel": pl, "clean": True, "acabado": True}, **b)
            if "dur" not in s:
                s["dur"] = int(max(nec, 30 * seg))
            elif s["dur"] < nec * .92:
                avisos.append(f"bloque {j + 1} ({z}): {n} letras en {s['dur'] / fps:.1f} s no se alcanzan a leer; dale {int(math.ceil(nec))} cuadros o quita texto")
            info = dict(tipo="pieza", pieza=z, piel=pl, nombre=nom or z)
        elif "src" in b:                                       # una toma tuya a pelo, con el etalonaje de la piel
            pl = b.pop("piel", None) or ult
            b["src"] = rel(b["src"])
            s = dict({"dur": int(48 * seg)}, **b)
            if pl:
                P = piel(pl, T); s.setdefault("look", (P.get("toma") or {}).get("look", "none")); s.setdefault("finish", P.get("finish", {}))
            info = dict(tipo="toma", piel=pl, nombre=nom or os.path.basename(b["src"]))
        else:
            raise SystemExit(f"Bloque {j + 1}: necesita \"edl\", \"pieza\", \"puente\" o \"src\".")
        ult = info["piel"] or ult                              # una piel a la medida ({"como": ...}) también se hereda
        if isinstance(info["piel"], dict):
            info["piel"] = info["piel"].get("como")
        if info["piel"] and info["piel"] not in T:
            ult = None if ult == info["piel"] else ult; info["piel"] = None
        planos.append((s, info, une))
    edl = {"w": W, "h": H, "fps": fps, "finish": {"grain": 0, "vignette": 0, "bloom": 0, "soft": 0, "ca": 0, "cap": 1}, "shots": [p[0] for p in planos]}
    med = mide(edl, sal) if medir else None
    uniones(planos, med, T, avisos, m, seg)
    revisa(planos, avisos, fps)
    return edl, avisos, planos, med


def mide(edl, base):
    """Luz, color y movimiento del primer y último cuadro de cada bloque (a baja resolución)."""
    import cv2, numpy as np
    import proedit as PE
    e = json.loads(json.dumps(edl))
    fal = PE.faltantes(e, base)
    if fal:
        raise SystemExit("Faltan archivos de material:\n  " + "\n  ".join(fal[:8]))
    R = PE.Render(e, base)
    out = []
    ch = lambda g: cv2.resize(R.frame(int(g)), (96, int(96 * R.H / R.W)), interpolation=cv2.INTER_AREA).astype(np.float32)
    for k, s in enumerate(R.shots):
        if s.get("scene") == "bl_puente":
            out.append(None)
            continue
        a, z = s["_start"], s["_start"] + s["dur"] - 1
        q = min(3, s["dur"] - 1)
        A, A2, Z2, Z = ch(a), ch(a + q), ch(z - q), ch(z)
        lum = lambda x: float((x @ np.float32([.114, .587, .299])).mean() / 255)
        out.append(dict(luz=(lum(A), lum(Z)), ini=A, fin=Z, mov=(float(np.abs(A2 - A).mean() / 255), float(np.abs(Z - Z2).mean() / 255))))
    return out


def uniones(planos, med, T, avisos, m, seg):
    """Elige cómo se une cada bloque con el anterior (si no lo dijo el montaje)."""
    try:
        import proedit as PE
        PE.load_plugins()
        hay = set(PE.PLUGIN_TRANS) | {"flash", "dip", "fade", "blurfade", "streak", "glitch", "tiles", "zoom"}
    except Exception:
        hay = {"flash", "dip", "fade", "blurfade", "streak", "glitch", "tiles", "zoom"}
    usadas = []
    for k in range(1, len(planos)):
        s, i, une = planos[k]
        s0, i0, _ = planos[k - 1]
        por = ""
        if "puente" in (i["tipo"], i0["tipo"]):
            t, por = None, "el puente ya une"
        elif une is not None:
            t = None if une == "corte" else une if isinstance(une, dict) else {"type": une}
            por = "la pediste tú"
        else:
            P0 = piel(i0["piel"], T) if i0["piel"] else {}
            P1 = piel(i["piel"], T) if i["piel"] else {}
            lista = [x for x in (P1.get("une") or []) + (P0.get("une") or []) if x == "corte" or x in hay]
            otra = next((x for x in lista if x != "corte" and x not in usadas[-1:]), None) or next((x for x in lista if x != "corte"), "fade")
            t, por = None, "corte seco"
            if med and med[k] and med[k - 1]:
                import numpy as np
                la, lb = med[k - 1]["luz"][1], med[k]["luz"][0]
                dif = float(np.abs(med[k - 1]["fin"] - med[k]["ini"]).mean() / 255)
                igual = i0["piel"] == i["piel"] and i0["tipo"] == i["tipo"] == "pieza"
                if lb - la > .42:
                    t = {"type": next((x for x in lista if x in ("flash", "tg_fuga", "tg_quemado")), "flash")}
                    por = f"de oscuro a claro (+{lb - la:.2f} de luz): el destello lo justifica"
                elif dif < .045 and not igual:
                    t, por = {"type": otra}, "los dos cuadros se parecen tanto que el corte parecería error"
                elif i0["piel"] and i["piel"] and i0["piel"] != i["piel"]:
                    c = combina(i0["piel"], i["piel"], T)
                    if c["veredicto"] == "pega directo":
                        por = "los estilos pegan: corte seco"
                    else:
                        t, por = {"type": otra}, f"cambia el estilo ({c['nota']}/100): la transición avisa el cambio"
                        if c["veredicto"] == "no conviene":
                            avisos.append(f"unión {k}→{k + 1}: {i0['nombre']} y {i['nombre']} no conviven bien ({c['nota']}/100: {'; '.join(c['contra'][:2])}). Mete un puente o viste el segundo con la piel del primero")
        if t:
            t = dict(t)
            if t["type"] not in hay:
                avisos.append(f"unión {k}→{k + 1}: falta la transición {t['type']} en kit/fx; se usa fade"); t = {"type": "fade"}
            t.setdefault("frames", max(2, int(round(CUADROS.get(t["type"], 8) * seg))))
            t["frames"] = min(t["frames"], max(2, s["dur"] // 3))
            s["tin"] = t
            usadas.append(t["type"])
        else:
            usadas.append("corte")
        i["union"], i["porque"] = (t["type"] if t else "corte"), por


def revisa(planos, avisos, fps):
    """Lo que un editor revisaría antes de renderizar."""
    ini, t = [], 0
    for s, i, _ in planos:
        ini.append(t); t += s["dur"]
    seg = lambda c: f"{c / fps:.1f} s"
    ult = None
    for k, (s, i, _) in enumerate(planos):
        if i.get("union") in DESTELLO:
            if ult is not None and (ini[k] - ult) / fps < 1.0:
                avisos.append(f"dos destellos a menos de un segundo ({seg(ult)} y {seg(ini[k])}): cansa y puede afectar a personas fotosensibles; cambia uno por corte")
            ult = ini[k]
        if i["tipo"] != "puente" and s["dur"] / fps < .4:
            avisos.append(f"bloque {k + 1} ({i['nombre']}): dura {seg(s['dur'])}; un bloque de menos de 0.4 s no se entiende solo, úsalo dentro de una ráfaga")
    tx = [i["tipo"] == "pieza" and i.get("pieza") in TEXTO for _, i, _ in planos]
    toma = [_tomas(s) for s, _, _ in planos]
    for k in range(2, len(planos)):
        if all(tx[k - 2:k + 1]) and not any(toma[k - 2:k + 1]):
            avisos.append(f"bloques {k - 1} a {k + 1}: tres piezas de puro texto seguidas; mete una toma, una tarjeta o ponle \"toma\" a una de ellas")
            break
    pz = [i.get("pieza") for _, i, _ in planos]
    for k in range(1, len(planos)):
        if pz[k] and pz[k] == pz[k - 1]:
            avisos.append(f"bloques {k} y {k + 1}: dos «{pz[k]}» seguidos; el segundo pierde fuerza")
    ps = [i["piel"] for _, i, _ in planos if i["piel"]]
    dis = list(dict.fromkeys(ps))
    if len(dis) > 3:
        avisos.append(f"{len(dis)} estilos distintos en {seg(t)}: el video pierde identidad. Quédate con uno que mande y máximo dos invitados")
    un = [i.get("union") for _, i, _ in planos[1:] if i.get("union") not in (None, "corte")]
    for a in range(len(un) - 2):
        if un[a] == un[a + 1] == un[a + 2]:
            avisos.append(f"la transición {un[a]} se repite tres veces seguidas: deja corte seco en una")
            break


def informe(planos, avisos, fps, med):
    t = 0
    print(f"{'#':>2}  {'entra':>6}  {'dura':>5}  {'bloque':34s} {'unión':12s} por qué")
    for k, (s, i, _) in enumerate(planos):
        print(f"{k + 1:2d}  {t / fps:5.1f}s  {s['dur'] / fps:4.1f}s  {i['nombre'][:34]:34s} {i.get('union', '—'):12s} {i.get('porque', '')}")
        t += s["dur"]
    print(f"Total: {t} cuadros, {t / fps:.1f} s")
    if avisos:
        print("\nRevisa antes de renderizar:")
        for a in avisos: print("  • " + a)
    else:
        print("\nLas uniones se ven bien: sin avisos.")


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("montaje", nargs="?")
    a.add_argument("--formato", default="16:9", choices=list(TAM))
    a.add_argument("-o", "--salida")
    a.add_argument("--rapido", action="store_true", help="no mide los cuadros de cada unión (elige solo por reglas)")
    a.add_argument("--render", action="store_true")
    a.add_argument("--combina", nargs="+", metavar="SKILL")
    a.add_argument("--continua", metavar="SKILL")
    a.add_argument("--plantilla", nargs="?", const="", metavar="TIPO")
    a.add_argument("--pieles", action="store_true")
    x = a.parse_args()
    if x.combina: return cmd_combina(x.combina[:2])
    if x.continua: return cmd_continua(x.continua)
    if x.plantilla is not None: return cmd_plantilla(x.plantilla)
    if x.pieles:
        for k, v in pieles().items():
            v = piel(k); print(f"{k:42s} {v['textura']:9s} {v['letra']:12s} {v['tono']:10s} energía {v['energia']}  {_estilo(v, 'luz')} {v['tinta']} {_estilo(v, 'acento')}")
        return
    if not x.montaje:
        a.error("falta el montaje.json (o usa --plantilla para empezar uno)")
    base = os.path.dirname(os.path.abspath(x.montaje))
    sal = x.salida or os.path.join(base, os.path.splitext(os.path.basename(x.montaje))[0] + f"_{SUF[x.formato]}.json")
    ds = os.path.dirname(os.path.abspath(sal))
    edl, avisos, planos, med = arma(lee(x.montaje), base, ds, x.formato, not x.rapido)
    with open(sal, "w", encoding="utf-8") as fh:
        json.dump(edl, fh, ensure_ascii=False, indent=1)
    informe(planos, avisos, edl["fps"], med)
    print("\nEDL:", os.path.relpath(sal))
    if x.render:
        import subprocess
        mp = os.path.splitext(sal)[0] + ".mp4"
        subprocess.check_call([sys.executable, os.path.join(KIT, "proedit.py"), sal, mp])


if __name__ == "__main__":
    main()
