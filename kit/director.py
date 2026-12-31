#!/usr/bin/env python3
"""director.py: elige las skills de un retrato de personaje, tramo por tramo, sin repetir el video anterior.

  python3 kit/director.py nuevo mi_video/ --personaje "Nombre"     # ficha.json para llenar y qué ruta conviene esta vez
  python3 kit/director.py intenciones                              # qué puede hacer una frase y con qué se resuelve
  python3 kit/director.py plan mi_video/ficha.json                 # plan.md, plan.json y borrador en 9:16 y 16:9
  python3 kit/director.py plan mi_video/ficha.json --opciones 3    # tres montajes distintos del mismo guion, para escoger
  python3 kit/director.py cierra mi_video/ficha.json               # guarda el orden en el historial cuando el video se aprueba
  python3 kit/director.py retencion mi_video/ficha.json curva.csv  # lee la curva publicada (segundo,porcentaje) y aprende

Tú (o el agente) decides QUÉ hace cada frase; el director decide CON QUÉ se muestra. Elige con cuatro criterios: que la
pieza sirva para esa intención, que quepa en su tiempo y con sus tomas, que la atención se renueve a lo largo del video y
que el orden visual no se parezca al de episodios anteriores. Es determinista: la misma ficha con el mismo historial da
el mismo plan. No sabe si el guion es bueno ni predice vistas. Termina con código 1 si hay una FALLA."""
import argparse, difflib, json, os, re, subprocess, sys, unicodedata, zlib

KIT = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(KIT)
D = json.load(open(os.path.join(KIT, "director.json"), encoding="utf-8"))
PT, IT, RT, RI = D["patrones"], D["intenciones"], D["rutas"], D["ritmos"]
FIJOS = {"firma", "posdata"}                       # la serie se reconoce por ellos: no cuentan como repetición
QUIETOS = {"linea", "limpia", "escena"}            # la toma manda: tampoco cuentan
FPS, LEE, PPS = 24, .28, 2.6                       # cuadros, segundos por palabra al leer, palabras por segundo al hablar
FORMATO = (("916", 1080, 1920), ("169", 1920, 1080))


def llano(t):
    t = unicodedata.normalize("NFD", str(t).lower())
    return re.findall(r"[a-z0-9ñ]+", "".join(c for c in t if unicodedata.category(c) != "Mn"))


def limpio(t):
    """La frase como se dice, sin las marcas de énfasis."""
    return re.sub(r"\s+", " ", re.sub(r"[*_/]", " ", t)).replace(" .", ".").replace(" ,", ",").strip()


def lee(p):
    return json.load(open(p, encoding="utf-8"))


def guarda(p, d):
    json.dump(d, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def historial(ruta):
    for p in ([ruta] if ruta else []) + [os.path.join(RAIZ, "docs/personajes-de-cine/historial.json"), os.path.join(RAIZ, "..", "references", "historial.json")]:
        if os.path.exists(p):
            return p, lee(p)["episodios"]
    return ruta or "historial.json", []


def firma_visual(orden):
    """Lo que el ojo recuerda de un episodio: sus piezas en orden, sin las fijas de la serie ni las tomas quietas."""
    return [p for p in orden if p not in FIJOS | QUIETOS]


def parecido(a, b):
    """0 a 1: qué parte del orden visual se comparte (subsecuencia común más larga sobre la más corta)."""
    a, b = firma_visual(a), firma_visual(b)
    if not a or not b:
        return 0.0
    T = [[0] * (len(b) + 1) for _ in range(len(a) + 1)]
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            T[i + 1][j + 1] = T[i][j] + 1 if x == y else max(T[i][j + 1], T[i + 1][j])
    return T[-1][-1] / float(min(len(a), len(b)))


# ------------------------------------------------------------------ tiempos
def tiempos(f, base):
    """Pone inicio y duración a cada tramo desde palabras.json; sin voz, los estima y lo dice."""
    T, W = f["tramos"], None
    if f.get("palabras"):
        W = [(q, w["s"], w["e"]) for w in lee(os.path.join(base, f["palabras"])) for q in (llano(w["w"]) or [""])[:1]]
    t, k, malas = 0.0, 0, []
    for n, x in enumerate(T):
        ws = llano(limpio(x.get("frase", "")))
        x["_anclas"] = []
        if W and ws:
            m = difflib.SequenceMatcher(None, [w[0] for w in W[k:k + len(ws) * 2 + 12]], ws, autojunk=False)
            B = [b for b in m.get_matching_blocks() if b.size]
            if sum(b.size for b in B) >= .6 * len(ws):
                x["_t"] = W[k + B[0].a][1]
                x["_anclas"] = [(ws[b.b + q], W[k + b.a + q][1]) for b in B for q in range(b.size)]
                k += B[-1].a + B[-1].size
            else:
                malas.append(n + 1)
                x["_t"] = t
        else:
            x["_t"] = t
            t += x.get("segundos") or max(1.4, len(ws) * .8 / PPS + .75)
            if ws:
                x["_anclas"] = [(w, x["_t"] + q * .58 / PPS) for q, w in enumerate(ws)]    # sin voz el texto termina antes: la última palabra se tiene que quedar
    if W:                                            # los tramos sin voz ocupan el hueco que dejan los vecinos
        for n, x in enumerate(T):
            if not llano(limpio(x.get("frase", ""))):
                x["_t"] = max((w[2] for w in W if n + 1 < len(T) and w[2] <= T[n + 1]["_t"]), default=0) if n + 1 < len(T) else W[-1][2]
        T[0]["_t"] = 0.0
    fin = f.get("dura") or (max(W[-1][2] + .8, T[-1]["_t"] + T[-1].get("segundos", 0)) if W else t)
    for n, x in enumerate(T):
        x["_dur"] = (T[n + 1]["_t"] if n + 1 < len(T) else fin) - x["_t"]
    return fin, bool(W), malas


# ------------------------------------------------------------------ elección
def cabe(p, x):
    """None si la pieza se puede usar en este tramo; si no, por qué no."""
    q, n = PT[p], PT[p]["necesita"]
    pa, to = len(x.get("partes", [])), len(x.get("tomas", []))
    if x["_dur"] < q["min"] * .85:
        return f"pide {q['min']} s"
    if n.get("partes", 0) > pa:
        return f"pide {n['partes']} partes"
    if n.get("tomas", 0) > max(to, 1) + 1:           # una toma que falta se consigue; tres, no
        return f"pide {n['tomas']} tomas"
    if n.get("palabra") and not x.get("palabra"):
        return "pide `palabra`"
    if n.get("autor") and not x.get("autor"):
        return "pide `autor`"
    if n.get("figura") and x.get("sin_figura"):
        return "pide una figura recortable"


def aprende(eps):
    """Ajuste por retención propia: solo con 3 mediciones o más de una pieza."""
    m = {}
    for e in eps:
        for p, v in e.get("retencion", []):
            m.setdefault(p, []).append(v)
    return {p: max(-.8, min(.8, -sum(v) / len(v))) for p, v in m.items() if len(v) >= 3}


def elige(f, eps):
    T, ri = f["tramos"], RI[f["identidad"].get("ritmo", "medio")]
    total = sum(x["_dur"] for x in T)
    previos = [firma_visual(e["orden"]) for e in eps]
    ganchos = [p[0] for p in previos[-3:] if p]
    tercias = {tuple(p[i:i + 3]) for p in previos for i in range(len(p) - 2)}
    pares = {tuple(p[i:i + 2]) for p in previos[-4:] for i in range(len(p) - 1)}
    reciente = {}
    for k, p in enumerate(previos[-3:]):
        for q in set(p):
            reciente[q] = reciente.get(q, 0) + .25 * (k + 1)
    ap = aprende(eps)
    H = [([], [], 0.0, 0.0)]                         # (patrones, orden visual, costo, último momento nuevo)
    for n, x in enumerate(T):
        C = [x["fija"]] if x.get("fija") else IT[x["intencion"]]["candidatos"]
        ok = [(r, c) for r, c in enumerate(C) if x.get("fija") or c in FIJOS or not cabe(c, x)]
        if not ok:
            ok = [(6, "gigante" if n == 0 else "linea")]
        elif n and x["intencion"] != "golpe" and not x.get("fija") and "linea" not in C and x["intencion"] not in ("firma", "llamado", "respira", "escena"):
            ok.append((16 if len(x.get("partes", [])) > 2 else 10, "linea"))                  # salida de emergencia: la toma con texto chico
        N = []
        for L, V, c0, ult in H:
            for r, p in ok:
                q, c = PT[p], c0 + .35 * r
                a = PT[L[-1]] if L else None
                if p not in QUIETOS | FIJOS:
                    c += 4.0 * V.count(p)            # dentro del video, cada pieza sale una vez
                    c += 1.2 * sum(1 for o in V if PT[o]["skill"] == q["skill"])
                    c += reciente.get(p, 0) + ap.get(p, 0)
                    if not V and p in ganchos:
                        c += 3.0
                    if tuple(V[-2:] + [p]) in tercias:
                        c += 5.0
                    if tuple(V[-1:] + [p]) in pares:
                        c += 1.5
                if a:
                    if a["energia"] == 3 and q["energia"] == 3:
                        c += 2.5                     # dos golpes seguidos se anulan
                    if a["fondo"] == q["fondo"] and a["lugar"] == q["lugar"] and p not in FIJOS:
                        c += 1.2                     # que el corte se note: otro fondo u otro lugar del texto
                    if len(L) > 1 and max(PT[o]["energia"] for o in L[-2:]) < 1 and q["energia"] < 1:
                        c += 2.0
                    if {p, L[-1]} == {"neon", "collage"} or len(L) > 1 and {p, L[-2]} == {"neon", "collage"}:
                        c += 4.0                     # regla de las propias skills: papel y neón, separados
                if x["_dur"] > q["max"] * 1.15:
                    c += .8
                viv = sum(T[i]["_dur"] for i, o in enumerate(L + [p]) if PT[o]["energia"] >= 2) / total
                c += 6 * max(0, viv - ri["vistosos"])
                nuevo_ = q["energia"] >= 2 or IT[x["intencion"]]["renueva"]
                hueco = (x["_t"] if nuevo_ else x["_t"] + x["_dur"]) - ult
                c += max(0, hueco - ri["evento"]) * .6   # que nunca pase mucho sin algo nuevo
                N.append((L + [p], V + ([] if p in QUIETOS | FIJOS else [p]), c, x["_t"] if nuevo_ else ult))
        H = sorted(N, key=lambda h: (round(h[2], 6), h[0]))[:400]
    # entre los finalistas gana el que menos se parece a algún episodio anterior
    return min(H, key=lambda h: (h[2] + 25 * max([0] + [parecido(h[0], e["orden"]) - .5 for e in eps]), h[0]))[0]


def variantes(f, L, eps):
    """De cada pieza, la composición menos usada; el nombre del personaje decide los empates."""
    usos = {}
    for e in eps:
        for p, v in e.get("variantes", []):
            usos[(p, v)] = usos.get((p, v), 0) + 1
    O = []
    for p in L:
        V = PT[p]["variantes"]
        g = zlib.crc32((f["personaje"] + p).encode()) % len(V)
        v = min(range(len(V)), key=lambda i: (usos.get((p, V[i]["n"]), 0), (i - g) % len(V)))
        usos[(p, V[v]["n"])] = usos.get((p, V[v]["n"]), 0) + 1
        O.append(V[v])
    return O


# ------------------------------------------------------------------ revisión
def revisa(f, L, fin, voz, malas, eps):
    T, ri = f["tramos"], RI[f["identidad"].get("ritmo", "medio")]
    M, A = [], []
    I = [x["intencion"] for x in T]
    pc = lambda x: 100 * x["_t"] / fin
    if malas:
        M.append(f"tramos {malas}: la frase no aparece en palabras.json; corrige el texto o el mapeo")
    if not voz:
        A.append("sin voz: los tiempos son estimados a 2.6 palabras por segundo. Repite el plan con palabras.json antes de montar")
    # gancho
    if not IT[I[0]]["renueva"]:
        M.append(f"abre con «{I[0]}», que no promete nada: empieza por contradice, pregunta, golpe, acusa o escena")
    if len(T) > 1 and T[1]["_t"] > 3.2 and len(T[0].get("partes", [])) < 2 and len(T[0].get("tomas", [])) < 2:
        M.append("nada cambia antes del segundo 3: dale dos tomas o dos partes al primer tramo")
    # atención a lo largo del video
    ult, ev = 0.0, []
    for x, p in zip(T, L):
        if PT[p]["energia"] >= 2 or IT[x["intencion"]]["renueva"]:
            if x["_t"] - ult > ri["evento"] * 1.25:
                M.append(f"de {ult:.0f} a {x['_t']:.0f} s no pasa nada nuevo (límite para este ritmo: {ri['evento']} s): mete un detalle, un golpe o la escena")
            ult = x["_t"]
            ev.append(ult)
    for q in range(4):
        a, b = fin * q / 4, fin * (q + 1) / 4
        if not any(a <= x["_t"] < b and IT[x["intencion"]]["renueva"] for x in T):
            A.append(f"el {q + 1}.º cuarto ({a:.0f}–{b:.0f} s) no abre nada: ahí se va la gente")
    P = f.get("pregunta", {})
    if P.get("abre") and P.get("cierra"):
        c = pc(T[P["cierra"] - 1])
        if c < 60:
            M.append(f"la pregunta se contesta al {c:.0f} %: guarda la respuesta para después del 60 %")
        if P["abre"] > 3:
            A.append("la pregunta se abre tarde: que quede planteada en los tres primeros tramos")
    else:
        A.append("falta `pregunta` {abre, cierra}: qué duda mantiene a la gente hasta el final")
    G = [n for n, x in enumerate(T) if x.get("gesto")]
    if len(G) != 1:
        A.append("marca con `gesto: true` el único recurso que solo puede ser de este personaje")
    elif not 30 <= pc(T[G[0]]) <= 80:
        A.append(f"el gesto propio cae al {pc(T[G[0]]):.0f} %: rinde más entre el 35 y el 75 %")
    # estructura
    for i, t in (("escena", "deja que la obra hable una vez, de 3 a 7 s"), ("a_ti", "pasa del personaje a quien mira"), ("firma", "falta la firma")):
        if i not in I:
            A.append(t)
    if "firma" in I and "llamado" in I and I.index("llamado") < I.index("firma"):
        M.append("el llamado va antes de la firma")
    if "firma" in I and T[I.index("firma")]["_dur"] < 2.5:
        M.append(f"la firma tiene {T[I.index('firma')]['_dur']:.1f} s: deja en la voz un segundo de silencio antes y otro después")
    if "llamado" in I and T[I.index("llamado")]["_dur"] > 12:
        A.append("el llamado pasa de 12 s: recórtalo")
    # piezas
    for n, (x, p) in enumerate(zip(T, L)):
        q = PT[p]
        w = f"tramo {n + 1} ({x['_t']:.1f} s, {p})"
        if x["_dur"] > q["max"] * 1.4:
            A.append(f"{w}: dura {x['_dur']:.1f} s y la pieza rinde hasta {q['max']}; pártelo en dos intenciones")
        if n and p == L[n - 1] and p not in QUIETOS:
            M.append(f"{w}: la misma pieza dos veces seguidas")
        if n and q["energia"] == 3 and PT[L[n - 1]]["energia"] == 3:
            A.append(f"{w}: dos golpes seguidos; quita uno o mete una toma sola")
        fal = max(q["necesita"].get("tomas", 0), 1 if q["fondo"] == "toma" else 0) - len(x.get("tomas", []))
        if fal > 0:
            A.append(f"{w}: falta{'n' if fal > 1 else ''} {fal} toma{'s' if fal > 1 else ''}")
        tx = " ".join(y if isinstance(y, str) else y["t"] for y in x.get("partes", [])) if p in ("marco", "escalera", "franjas", "casillas") else ""
        if tx and len(llano(tx)) * LEE > x["_dur"]:
            M.append(f"{w}: {len(llano(tx))} palabras en {x['_dur']:.1f} s no se alcanzan a leer")
        if L.count(p) > 1 and p not in QUIETOS and L.index(p) == n:
            A.append(f"{p} sale {L.count(p)} veces: solo si la segunda contradice a la primera")
    # contra los anteriores
    R = sorted(((parecido(L, e["orden"]), e["episodio"]) for e in eps), reverse=True)
    if R and R[0][0] > .6:
        M.append(f"el orden visual se parece {R[0][0]:.0%} al de {R[0][1]} (límite 60 %): cambia una intención o fija otra pieza")
    V = firma_visual(L)
    if V and [1 for e in eps[-3:] if firma_visual(e["orden"])[:1] == V[:1]]:
        A.append(f"abre con «{V[0]}», igual que uno de los tres últimos")
    if f.get("ruta") and f["ruta"] in [e.get("ruta") for e in eps[-2:]]:
        A.append(f"la ruta «{f['ruta']}» ya se usó en los dos últimos episodios")
    u = eps[-1].get("identidad") if eps else None
    if u and all(u.get(k) == f["identidad"].get(k) for k in ("piel", "acento", "fuerte")):
        A.append("mismo fondo, acento y letra que el episodio anterior")
    return M, A, R, ev


# ------------------------------------------------------------------ borrador que se puede ver
def _cuadro(x, seg):
    return max(0, int(round((seg - x["_t"]) * FPS)))


def _entradas(x, textos, reserva=.8):
    """Cuadro en que se dice cada parte; si no se encuentra en la voz, se reparte parejo."""
    n, d, o, k = len(textos), int(x["_dur"] * FPS), [], 0
    for q, t in enumerate(textos):
        w = (llano(t) or [""])[0]
        j = next((j for j in range(k, len(x["_anclas"])) if x["_anclas"][j][0] == w), None)
        if j is not None:
            k = j + 1
            o.append(_cuadro(x, x["_anclas"][j][1]))
        else:
            o.append(int(d * reserva * q / max(1, n)))
    for q in range(1, n):
        o[q] = max(o[q], o[q - 1] + 4)
    return [min(v, max(0, d - 12)) for v in o]


def _parte(t, n):
    """Parte una frase en n renglones parecidos; el último lleva lo que pega."""
    w = t.split()
    n = min(n, max(1, len(w)))
    c = [round(len(w) * q / n) for q in range(n + 1)]
    return [" ".join(w[a:b]) for a, b in zip(c, c[1:]) if b > a]


PLANOS = ("banda", "bandabaja", "ventana", "ventanabaja", "lomo")


def _letrero(x, q, v):
    """Texto con marcas y tiempos: en la ficha `*` es lo que importa y `_` lo que además lleva acento; la letra la pone la pieza."""
    le, te = q.get("letra") or "*", [_cuadro(x, a[1]) for a in x["_anclas"]]
    if x.get("titular"):                              # escrito a mano, con todas las marcas de pj_titular
        return x["titular"], te
    fr = x.get("frase", "")
    if le == "+":
        o, w = [""], limpio(fr).split()
        for z in w:
            if len(o[-1]) + len(z) > 24:
                o.append("")
            o[-1] = (o[-1] + " " + z).strip()
        return " / ".join(f"+{z}+" for z in o), te
    if not re.search(r"[*_]", fr):                    # sin marcas: pesa la palabra clave o la más larga
        w = x.get("palabra") or max(re.findall(r"[^\W\d_]+", fr) or [""], key=len)
        fr = re.sub(rf"(?i)\b({re.escape(w)})\b", r"*\1*", fr, count=1) if w else fr
    ce = "".join({"[": "]", "{": "}"}.get(c, c) for c in reversed(le))
    if all(c in "^-=" for c in le):
        le, ce = le + "*", "*" + ce
    P = [[t, g] for t, g in ((m.group(0), m.group(0)[0] if m.group(0)[0] in "*_" else "") for m in re.finditer(r"\*[^*]+\*|_[^_]+_|[^*_]+", fr)) if t.strip(" *_")]
    F = []
    for q_, (t, g) in enumerate(P):
        t = t.strip("*_ ") if g else t.strip()
        if not g and F and re.match(r"^[.,;:!?…]", t):  # la puntuación se queda con la palabra que cierra
            m = re.match(r"^[.,;:!?…]+", t).group(0)
            F[-1][0] += m if m not in (",",) else ""
            t = t[len(m):].strip()
        tope, ren = (11 if g else 24), [""]
        for w in t.split():
            if ren[-1] and len(ren[-1]) + len(w) + 1 > tope:
                ren.append("")
            ren[-1] = (ren[-1] + " " + w).strip()
        F += [[r, g] for r in ren if r]
    la, ca = ("*", "*") if "-" in le else (le, ce)      # lo que se desmiente se apaga; el acento es la corrección
    return " / ".join(r if not g else (f"_{la}{r}{ca}_" if g == "_" else f"{le}{r}{ce}") for r, g in F), te


ENTRA = ("barrido", "foco", "sube", "parpadeo")


def borrador(f, L, V, base, w, h):
    idn, M, vert = f["identidad"], f.get("material", {}), h > w
    piel = {k: idn[k] for k in ("piel", "acento", "fuerte", "suave", "fondo", "tinta", "mayus", "sombra", "textura") if idn.get(k) is not None}
    ac = idn.get("acento") or "#d9152c"
    ri = RI[idn.get("ritmo", "medio")]
    S, G, t0, uso = [], [], 0, {}

    def toma(k):
        if k in M:
            m = dict(M[k])
        else:
            m = {"src": "pendiente.mp4", "in": 0}
        m.pop("que", None)
        m.setdefault("in", 0)
        return m

    for n, (x, p, v) in enumerate(zip(f["tramos"], L, V)):
        fin = int(round((x["_t"] + x["_dur"]) * FPS))
        d = max(8, fin - t0)
        TO = [toma(k) for k in x.get("tomas", [])] or [toma(None)]
        for m in TO:                                  # una toma que vuelve entra en otro segundo
            uso[m["src"]] = uso.get(m["src"], -1) + 1
        pa = [y if isinstance(y, dict) else {"t": y} for y in x.get("partes", [])]
        en = _entradas(x, [y.get("dice", y["t"]) for y in pa])
        pon, q = dict(v["pon"]), PT[p]
        b, fr = q["borrador"], x.get("texto") or limpio(x.get("frase", ""))
        ciclo = lambda k: dict(TO[k % len(TO)])
        s = None
        if b.startswith("pj_"):
            s = dict(piel, scene=b, dur=d, clean=True)
            if p == "marco":
                od = pon.pop("orden")
                r = pa[4] if len(pa) > 4 else pa[3] if len(pa) == 4 and x.get("remate") else None
                s.update(srcs=TO, cambia=max(20, d // max(1, len(TO))), lados=[dict({"lado": od[k], "t": y["t"].upper(), "en": en[k]}, **({"acento": True} if k == min(len(pa), 4) - 1 else {})) for k, y in enumerate(pa[:4]) if y is not r])
                if r:
                    s["remate"] = {"t": r["t"], "en": en[pa.index(r)]}
            elif p == "escalera":
                pr = pon.pop("primero")
                s["llena"] = True
                s["items"] = [dict({"src": ciclo(k), "t": y["t"], "en": max(0, en[k] - 4), "t_en": en[k], "lado": pr if k % 2 == 0 else {"izq": "der", "der": "izq"}[pr]}, **({"voz": "acento"} if y.get("acento") else {})) for k, y in enumerate(pa[:4])]
            elif p in ("franjas", "compara"):
                if len(pa) < 2:
                    pa = [{"t": z} for z in _parte(fr, 2)]
                    en = _entradas(x, [y["t"] for y in pa])
                s["items"] = [dict(src=ciclo(k), t=y["t"], en=en[k] if k else 0, cada=4, acento=bool(y.get("acento"))) for k, y in enumerate(pa[:4])]
                s["entran"] = True
            elif p == "casillas":
                s["titulo"] = (x.get("palabra") or pa[0]["t"]).upper()
                R = pa if x.get("palabra") else pa[1:]
                E = en if x.get("palabra") else en[1:]
                I = [dict(src=ciclo(k)) for k in range(4)]
                for k, (y, e_) in enumerate(zip(R[:2], E)):
                    I[(1, 2)[k]].update(t=y["t"], antes=y.get("antes", ""), en=max(8, e_), acento=k == len(R[:2]) - 1)
                s["items"] = I
                s.update(entran=True, deriva=True)
            elif p == "muro":
                xs, ys = pon.pop("xs"), pon.pop("ys")
                s.update(palabra=x["palabra"].upper(), ventanas=[dict(src=ciclo(k), en=8 + int((d - 20) * k / 4), x=xs[k] if vert else .24 + .25 * k, y=ys[k] if vert else (.32, .5, .38)[k]) for k in range(min(3, len(TO)))])
            elif p == "corrido":
                s["filas"] = [dict({"t": y["t"].upper(), "en": en[k]}, **dict({"src": ciclo(k // 2), "x": (.74, .24, .68)[(k // 2) % 3]} if k % 2 == 0 and k // 2 < len(TO) else {}, **({"acento": True} if k == len(pa) - 1 else {}))) for k, y in enumerate(pa[:6])]
            elif p == "cargos":
                s.update({"srcs": TO} if len(TO) > 1 else {"src": TO[0]}, rotulo=x.get("rotulo", f["personaje"]), lista=[y["t"] for y in pa], marca=[len(pa) - 1], vivo=True, tiempos=[0] + [max(e_, 8 * (k + 1)) for k, e_ in enumerate(en[1:len(pa)])])
            elif p == "firma":
                fr_ = fr.split() or ["yo", "soy", "ese."]
                sil = _entradas(x, fr_)[0] if x["_anclas"] and _cuadro(x, x["_anclas"][0][1]) > 12 else min(24, d // 3)
                s.update(src=TO[0], silencio=sil, frase=fr_, tiempos=[sil + 6 * k for k in range(len(fr_))])
            elif p == "posdata":
                for k in ("fondo", "tinta"):
                    s.pop(k, None)
                s.update(piel="papel", ah="Ah,", teclea=x.get("teclea", "antes de que|se me olvide…"), cambio=min(46, d // 3), red=x.get("red", "Tu canal"), cuenta=x.get("cuenta", ["NOMBRE DE", "LA SERIE"]), promesa=x.get("promesa", "MÁS|PERSONAJES"), miniaturas=TO[:3])
            s.update(pon)
            if pon.get("piel"):                       # la composición pide otro fondo: se olvidan los colores propios
                for k_ in ("fondo", "tinta"):
                    s.pop(k_, None)
            S.append(s)
        elif b == "rafaga":                            # una palabra por golpe; los monosílabos se pegan a la que sigue
            ws, A_ = [], [_cuadro(x, a_[1]) for a_ in x["_anclas"]]
            for q_, m_ in enumerate(re.finditer(r"\S+", x.get("frase", ""))):
                w_ = m_.group(0)
                t_ = w_.strip("*_.,;:¿?¡!")
                e_ = A_[q_] if q_ < len(A_) else (A_[-1] + 6 if A_ else q_ * 8)
                if ws and len(llano(ws[-1]["t"].split("|")[-1])[0] if llano(ws[-1]["t"].split("|")[-1]) else "") <= 3 and "|" not in ws[-1]["t"]:
                    ws[-1]["t"] += "|" + t_
                    ws[-1]["acento"] = ws[-1]["acento"] or "_" in w_
                else:
                    ws.append({"t": t_, "en": e_, "acento": "_" in w_})
            ws[0]["en"] = min(ws[0]["en"], 3)
            for q_ in range(1, len(ws)):
                ws[q_]["en"] = max(ws[q_]["en"], ws[q_ - 1]["en"] + 6)
            s = dict(piel, **{"scene": "pj_rafaga", "dur": d, "palabras": ws, "planos": [ciclo(z) for z in range(len(ws))], "cam0": n, **pon})
            S.append(s)
        elif b in ("mosaico", "pila"):
            tx, te = _letrero(x, q, v)
            s = dict(piel, **{"scene": "pj_" + b, "dur": d, "clean": True, "texto": tx, "tiempos": te, **pon})
            if pon.get("piel"):
                s.pop("fondo", None), s.pop("tinta", None)
            if b == "pila":
                m = max(5, min(7, d // 7))
                s["fotos"] = [dict(ciclo(z), en=int(d * .62 * z / m), **({"zoom": ciclo(z).get("zoom", 1) * 1.3} if z >= len(TO) else {})) for z in range(m)]
            else:
                s["planos"] = TO
            S.append(s)
        else:                                         # tomas que cambian solas y un titular en la plantilla de la variante
            cad = pon.pop("rafaga", None) or max(9, int(ri["toma"] * FPS * (1.0 if q["energia"] > 1 else 1.15)))
            if n == 0:                                # el gancho nunca sostiene una sola toma: corta como ritmo medio aunque el video sea calmado
                cad = min(cad, int(.85 * FPS))
            k = max(2 if n == 0 and d >= 36 else 1, min(round(d / cad), len(TO) * 2))             # una toma puede volver una vez, más cerca y desde otro segundo
            ac_ = pon.pop("acerca", 1.0)
            pl = []
            for z in range(k):
                m = ciclo(z)
                m["zoom"] = m.get("zoom", 1.0) * ac_ * (1.0 if z < len(TO) else 1.35)
                m["in"] = m["in"] + (.5 if z >= len(TO) else 0)
                pl.append(m)
            cor = [int(round(d * z / k)) for z in range(k + 1)]         # los cortes buscan la palabra más cercana
            for z in range(1, k):
                c_ = min((_cuadro(x, a_[1]) for a_ in x["_anclas"]), key=lambda v_: abs(v_ - cor[z]), default=cor[z])
                if abs(c_ - cor[z]) <= 5 and cor[z - 1] + 8 <= c_ <= d - 8:
                    cor[z] = c_
            for z in range(k):
                pl[z]["dur"] = max(6, cor[z + 1] - cor[z])
            mudo, solo, todo, lomo = pon.pop("mudo", False), pon.pop("solo", None), pon.pop("todo", None), pon.pop("lomo", None)
            le = pon.pop("letra", q.get("letra"))
            tx, te = _letrero(x, dict(q, letra=le), v)
            if solo:
                w_ = (x.get("palabra") or max(llano(limpio(fr)), key=len)).upper()
                an = next((_cuadro(x, a_[1]) for a_ in x["_anclas"] if llano(w_) and a_[0] == llano(w_)[0]), 0)
                tx, te = f"{todo}{w_}{todo[::-1]}", [min(an, d // 3)]
            if b == "orbita":
                mudo = True
                G.append({"type": "te_orbita", "texto": fr, "acento": ac, "radio": pon.pop("radio", .3), "start": t0, "dur": d, "over_finish": True})
            s = dict({k_: v_ for k_, v_ in piel.items() if not (pon.get("piel") and k_ in ("fondo", "tinta"))}, **{"scene": "pj_titular", "dur": d, "planos": pl, "cam0": n * 3, "entra": ENTRA[(n + len(f["personaje"])) % len(ENTRA)], **pon})
            if s.get("plantilla") in PLANOS:
                s["clean"] = True
            if lomo:
                t_ = x.get("autor") if lomo == "autor" else x.get("palabra")
                if t_:
                    s["lomo"] = {"t": t_, "en": 4}
                elif s["plantilla"] == "lomo":
                    s["plantilla"] = "ventana"
            if not mudo and fr:
                s.update(texto=tx, tiempos=te)
            if n == 0 and f.get("obra"):
                s["obra"] = f["obra"].upper()
            S.append(s)
        S[-1].update(S[-1].pop("9:16" if vert else "16:9", {}))   # lo que la variante pide sólo en un formato
        S[-1].pop("16:9" if vert else "9:16", None)
        if x.get("ajusta"):                           # retoque a mano, por formato si hace falta
            aj = dict(x["ajusta"])
            S[-1].update(aj.pop("9:16" if vert else "16:9", {}))
            aj.pop("16:9" if vert else "9:16", None)
            S[-1].update(aj)
        if S[-1]["scene"] in ("pj_titular", "pj_mosaico", "pj_pila") and "look" in S[-1]:
            S[-1]["vira"] = S[-1].pop("look")         # el look tiñe la toma, no el letrero
        if f.get("etiquetas", True):
            G.append({"type": "title", "text": f"{n + 1} · {q['skill'] or 'sin skill'} · {v['n']}", "size": .012 if vert else .021, "weight": "SemiBold", "tracking": 0, "x": .5, "y": .965 if vert else .955, "color": "#8c8c8c", "start": t0, "dur": d, "over_finish": True})
        t0 += d
    U, usadas, lig = D.get("uniones", {}), set(), len(f["personaje"])
    for n in range(1, len(S)):                         # uniones: una fuerte por tipo, ligeras salteadas, y lo demás a corte
        if "tin" in S[n] or f.get("uniones") is False:
            continue
        for u_ in U.get("fuertes", []):
            if L[n] in u_["a"] and u_["tin"]["type"] not in usadas and (len(usadas) < 3 or L[n] == "firma") and S[n - 1]["dur"] >= 24:
                usadas.add(u_["tin"]["type"])
                S[n]["tin"] = dict(u_["tin"])
                break
        else:
            if n % 2 == lig % 2 and U.get("ligeras") and PT[L[n]]["energia"] > 0 and L[n] != "firma":
                lg = [t_ for t_ in U["ligeras"] if idn.get("ritmo") != "calma" or t_["type"] in ("blurfade", "slide", "mm_latigo")]
                S[n]["tin"] = dict(lg[(lig + n // 2) % len(lg)])
    return {"w": w, "h": h, "fps": FPS, "shots": S, "gfx": G}


# ------------------------------------------------------------------ órdenes
def plan(a):
    f, base = lee(a.ficha), os.path.dirname(os.path.abspath(a.ficha))
    hp, eps = historial(a.historial or (os.path.join(base, f["historial"]) if f.get("historial") else None))
    eps = [e for e in eps if e["episodio"] != f["personaje"]]
    for n, x in enumerate(f["tramos"]):
        if x.get("intencion") not in IT:
            raise SystemExit(f"tramo {n + 1}: intención «{x.get('intencion')}» desconocida. Las que hay: " + ", ".join(IT))
        if x.get("fija") and x["fija"] not in PT:
            raise SystemExit(f"tramo {n + 1}: pieza «{x['fija']}» desconocida. Las que hay: " + ", ".join(PT))
    va = [n + 1 for n, x in enumerate(f["tramos"]) if not llano(limpio(x.get("frase", ""))) and not x.get("segundos") and x["intencion"] not in ("escena", "respira")]
    if va:
        raise SystemExit(f"faltan frases en los tramos {va}: escribe lo que dice la voz, o `segundos` si no se habla")
    fin, voz, malas = tiempos(f, base)
    peor = 0
    for k in range(1, a.opciones + 1):
        L, V, mal = _opcion(a, f, base, eps, fin, voz, malas, "" if k == 1 else f"-{k}")
        peor |= mal
        eps = eps + [{"episodio": f"la opción {k}", "ruta": None, "orden": L, "variantes": [[p, v["n"]] for p, v in zip(L, V)]}]
    sys.exit(peor)


def _opcion(a, f, base, eps, fin, voz, malas, suf):
    L = elige(f, eps)
    V = variantes(f, L, eps)
    M, A, R, ev = revisa(f, L, fin, voz, malas, eps)
    sk, falta = [], []
    for p in L:
        if PT[p]["skill"] and PT[p]["skill"] not in sk:
            sk.append(PT[p]["skill"])
    i, ri = f["identidad"], RI[f["identidad"].get("ritmo", "medio")]
    o = [f"# Plan visual · {f['personaje']}", ""]
    if f.get("idea"):
        o += [f"**Idea:** parece {f['idea'].get('parece', '…')}, pero {f['idea'].get('en_realidad', '…')}; por eso a ti {f['idea'].get('por_eso_a_ti', '…')}.", ""]
    o += [f"**{fin:.0f} s** · {len(L)} tramos · ruta «{f.get('ruta', 'libre')}» · ritmo {i.get('ritmo', 'medio')}: cambia de toma cada {ri['toma']:g} s más o menos · tiempos {'de la voz' if voz else 'ESTIMADOS'}", "",
          "| # | Seg. | Dura | La voz | Qué hace | Se muestra con | Composición | Skill |", "|---|---|---|---|---|---|---|---|"]
    for n, (x, p, v) in enumerate(zip(f["tramos"], L, V)):
        fr = limpio(x.get("frase", "")) or "(sin voz)"
        o.append(f"| {n + 1} | {x['_t']:.1f} | {x['_dur']:.1f} | {fr[:70] + ('…' if len(fr) > 70 else '')} | {x['intencion']}{' ★' if x.get('gesto') else ''}{' ↻' if IT[x['intencion']]['renueva'] else ''} | {PT[p]['pieza']}: {PT[p]['que']} | {v['n']} | {'`' + PT[p]['skill'] + '`' if PT[p]['skill'] else '—'} |")
    o += ["", "↻ renueva la atención · ★ gesto propio del episodio", "", "## Por qué esta y no otra", ""]
    for n, (x, p) in enumerate(zip(f["tramos"], L)):
        if x.get("fija") or x["intencion"] in ("firma", "llamado", "respira", "escena"):
            continue
        C = IT[x["intencion"]]["candidatos"]
        no = [f"{c} {cabe(c, x)}" for c in C if cabe(c, x)]
        ot = [c for c in C if c != p and not cabe(c, x)]
        o.append(f"- **{n + 1} · {p}.**" + (f" También sirve: {', '.join(ot[:3])}." if ot else "") + (f" No cupo: {'; '.join(no)}." if no else ""))
    o += ["", "## Atención", "", "Momentos nuevos en: " + ", ".join(f"{t:.0f}" for t in ev) + " s.", "", "```", barra(f, L, fin), "```", "", "## Contra los episodios anteriores", ""]
    o += [f"- {e}: {r:.0%} del orden visual en común" for r, e in R[:3]] or ["- Sin historial."]
    o += ["", "## Skills que cargar, en este orden", "", "1. " + " · ".join(f"`{s}`" for s in ["preparar-material-propio", "voz-a-palabras-json"]), "2. " + " · ".join(f"`{s}`" for s in sk), "3. `montaje-por-bloques` · `diseno-sonoro-partitura` · `revision-y-exportacion-final`"]
    falta = [f"tramo {n + 1}: {k}" for n, x in enumerate(f["tramos"]) for k in x.get("tomas", []) if k not in f.get("material", {})]
    if falta:
        o += ["", "## Tomas por conseguir", ""] + [f"- {k}" for k in falta]
    if M or A:
        o += ["", "## Por corregir", ""] + [f"- **FALLA** {m}" for m in M] + [f"- {m}" for m in A]
    open(os.path.join(base, f"plan{suf}.md"), "w", encoding="utf-8").write("\n".join(o) + "\n")
    guarda(os.path.join(base, f"plan{suf}.json"), {"episodio": f["personaje"], "ruta": f.get("ruta"), "ritmo": i.get("ritmo", "medio"), "identidad": i, "orden": L, "variantes": [[p, v["n"]] for p, v in zip(L, V)],
           "tramos": [[round(x["_t"], 2), round(x["_dur"], 2), p] for x, p in zip(f["tramos"], L)]})
    if not a.sin_borrador:
        if not os.path.exists(os.path.join(base, "pendiente.mp4")) and ("pendiente.mp4" in json.dumps(borrador(f, L, V, base, 1080, 1920))):
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=c=0x33383d:s=640x640:r=24:d=12", "-pix_fmt", "yuv420p", os.path.join(base, "pendiente.mp4")])
        for n, w, h in FORMATO:
            guarda(os.path.join(base, f"borrador{suf}_{n}.json"), borrador(f, L, V, base, w, h))
    print(f"{f['personaje']}: {fin:.0f} s, {len(L)} tramos, {len(sk)} skills. Orden: " + " → ".join(L))
    if R:
        print(f"  Lo más parecido: {R[0][1]}, {R[0][0]:.0%} del orden visual.")
    for m in M:
        print("  FALLA  " + m)
    for m in A:
        print("  aviso  " + m)
    print(f"  Escrito en {base}: plan{suf}.md, plan{suf}.json" + ("" if a.sin_borrador else f", borrador{suf}_916.json, borrador{suf}_169.json"))
    return L, V, 1 if M else 0


def barra(f, L, fin):
    """Energía del video a lo largo del tiempo, cuatro renglones."""
    c = 72
    F = [[" "] * c for _ in range(4)]
    for x, p in zip(f["tramos"], L):
        a, b = int(x["_t"] / fin * c), max(int(x["_t"] / fin * c) + 1, int((x["_t"] + x["_dur"]) / fin * c))
        for e in range(PT[p]["energia"] + 1):
            for k in range(a, min(b, c)):
                F[3 - e][k] = "█" if (b - a < 2 or k < b - 1) else "▏"
    return "\n".join(n + " " + "".join(r) for n, r in zip(("golpe  ", "vistoso", "calma  ", "quieto "), F)) + f"\n        0 s{'':{c - 9}}{fin:.0f} s"


def nuevo(a):
    os.makedirs(a.carpeta, exist_ok=True)
    p = os.path.join(a.carpeta, "ficha.json")
    if os.path.exists(p):
        raise SystemExit(f"{p} ya existe: no lo piso")
    hp, eps = historial(a.historial)
    if not a.historial:                              # el historial vive con la serie, no dentro del kit
        serie = os.path.join(os.path.dirname(os.path.abspath(a.carpeta.rstrip("/\\"))), "historial.json")
        if os.path.exists(serie):
            eps = lee(serie)["episodios"]
        else:
            guarda(serie, dict(lee(hp) if os.path.exists(hp) else {}, episodios=eps))
        hp = serie
    us = [e.get("ruta") for e in eps]
    r = min(RT, key=lambda k: (us.count(k) + (2 if k in us[-2:] else 0), list(RT).index(k)))
    guarda(p, {"personaje": a.personaje, "obra": "", "idea": {"parece": "", "en_realidad": "", "por_eso_a_ti": ""}, "ruta": r,
               "identidad": {"ritmo": "medio", "piel": "noche", "acento": "#d9152c", "fuerte": "condensada", "suave": "cursiva"}, "palabras": None, "historial": os.path.relpath(hp, a.carpeta).replace(os.sep, "/"),
               "pregunta": {"abre": 1, "cierra": max(1, len(RT[r]["orden"]) - 2)}, "material": {}, "tramos": [{"intencion": k, "frase": "", "tomas": []} for k in RT[r]["orden"] + ["llamado"]]})
    print(f"{p}\n  Ruta sugerida: {r}: {RT[r]['que']}. Las últimas fueron: {', '.join(str(u) for u in us[-3:]) or 'ninguna'}.\n  Historial de la serie: {hp}")


def intenciones(a):
    for k, v in IT.items():
        print(f"{k:11s} {'↻' if v['renueva'] else ' '} la voz {v['cuando']}. {v['ejemplo']}\n              → {', '.join(v['candidatos'])}")
    print("\nRutas:")
    for k, v in RT.items():
        print(f"{k:16s} {v['que']}: {' → '.join(v['orden'])}")


def cierra(a):
    base = os.path.dirname(os.path.abspath(a.ficha))
    f = lee(a.ficha)
    hp, eps = historial(a.historial or (os.path.join(base, f["historial"]) if f.get("historial") else None))
    p = lee(os.path.join(base, "plan.json" if a.opcion == 1 else f"plan-{a.opcion}.json"))
    v = next((e for e in eps if e["episodio"] == p["episodio"]), None)
    if v and v.get("retencion"):
        p["retencion"] = v["retencion"]
    d = lee(hp) if os.path.exists(hp) else {}
    d["episodios"] = [e for e in eps if e["episodio"] != p["episodio"]] + [p]
    guarda(hp, d)
    print(f"{p['episodio']} guardado en {hp} ({len(d['episodios'])} episodios). El siguiente plan ya no puede repetir este orden.")


def retencion(a):
    base = os.path.dirname(os.path.abspath(a.ficha))
    f = lee(a.ficha)
    hp, eps = historial(a.historial or (os.path.join(base, f["historial"]) if f.get("historial") else None))
    e = next((x for x in eps if x["episodio"] == f["personaje"]), None)
    if not e or not e.get("tramos"):
        raise SystemExit("primero cierra el episodio: python3 kit/director.py cierra ficha.json")
    C = []
    for r in open(a.curva, encoding="utf-8-sig"):
        n = re.findall(r"-?\d+(?:\.\d+)?", r)
        if len(n) >= 2 and not re.search(r"[A-Za-z]", r):
            C.append((float(n[0]), float(n[1])))
    C.sort()
    if len(C) < 5:
        raise SystemExit("la curva necesita al menos 5 renglones: segundo,porcentaje")

    def en(t):
        for (a0, b0), (a1, b1) in zip(C, C[1:]):
            if a0 <= t <= a1:
                return b0 + (b1 - b0) * (t - a0) / max(1e-9, a1 - a0)
        return C[0][1] if t < C[0][0] else C[-1][1]
    fin = min(C[-1][0], e["tramos"][-1][0] + e["tramos"][-1][1])
    X = []
    for t, d, p in e["tramos"]:
        if t < 3 or t + d > fin + .5 or d < 1:        # los 3 primeros segundos caen siempre: se miran aparte
            continue
        X.append(((en(t + d) - en(t)) / d, t, d, p))
    if len(X) < 3:
        raise SystemExit("la curva no cubre suficientes tramos del plan")
    me = sorted(x[0] for x in X)[len(X) // 2]
    e["retencion"] = [[p, round(v - me, 3)] for v, _, _, p in X]
    d = lee(hp)
    d["episodios"] = eps
    guarda(hp, d)
    print(f"{f['personaje']}: al segundo 3 queda {en(3):.0f} %, a la mitad {en(fin / 2):.0f} %, al final {en(fin):.0f} %. Lo normal en este video es {me:+.2f} puntos por segundo.")
    print("  Donde más gente se va (contra lo normal del mismo video):")
    for v, t, du, p in sorted(X)[:3]:
        print(f"    {t:5.1f}–{t + du:.1f} s  {p:12s} {v - me:+.2f} puntos por segundo")
    print("  Donde mejor aguanta:")
    for v, t, du, p in sorted(X)[::-1][:3]:
        print(f"    {t:5.1f}–{t + du:.1f} s  {p:12s} {v - me:+.2f}")
    print("  Mira esos tramos antes de culpar a la pieza: puede ser el guion. El director solo ajusta una pieza con 3 mediciones o más.")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="orden", required=True)
    for n, fn in (("nuevo", nuevo), ("intenciones", intenciones), ("plan", plan), ("cierra", cierra), ("retencion", retencion)):
        q = sp.add_parser(n)
        q.set_defaults(fn=fn)
        q.add_argument("--historial", help="otro historial.json (por omisión, el que dice la ficha; si no dice, el del repo)")
        if n == "nuevo":
            q.add_argument("carpeta")
            q.add_argument("--personaje", required=True)
        elif n != "intenciones":
            q.add_argument("ficha")
        if n == "plan":
            q.add_argument("--sin-borrador", action="store_true")
            q.add_argument("--opciones", type=int, default=1, help="cuántos montajes distintos del mismo guion quieres comparar")
        if n == "cierra":
            q.add_argument("--opcion", type=int, default=1, help="cuál de las opciones se montó")
        if n == "retencion":
            q.add_argument("curva")
    a = ap.parse_args()
    a.fn(a)
