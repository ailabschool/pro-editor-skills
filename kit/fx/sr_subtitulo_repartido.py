"""sr_subtitulo_repartido: subtítulo «repartido» (referencias DdNV-5dRAqI y Df_HqhsOl46).

Cada frase de la voz se arma palabra por palabra como un bloque apretado de palabras de tamaños distintos
(chicas las de función, una fuerte por frase) que baja en cascada o en renglones que casi se tocan, y cada frase
cae en otra zona de la pantalla. Una palabra clave puede ciclar tipografías cada 2 cuadros.
Funciona en 16:9, 9:16, 1:1 y 4:5: todas las medidas van en fracción del lado corto del cuadro y el bloque se
acomoda dentro del área segura de cada formato.

Registra:
  GFX  sr_subtitulo   capa de subtítulo completa desde palabras.json (o lista de palabras con cuadros).

Dos maneras de acomodar cada frase:
  automática   "modo": cascada, renglones o alternar. Elige tamaños y sangrías por la frase (siempre salen iguales).
  compuesta    "acomodos": una composición por frase, escrita con una notación corta (ver lee_acomodo()). Es la que se
               ve de editor: tú dices qué palabra crece, dónde baja y en qué parte del cuadro cae; el plugin encaja cada
               renglón contra la tinta del de arriba hasta que casi se tocan.

Va con "over_finish": true (blanco o negro puro sobre el etalonaje), como en el original.
Usa las tipografías y el dibujado de palabra de pv_palabra_viaje.py.
"""
import os, sys, json, zlib, importlib.util, unicodedata
import numpy as np, cv2

PE = globals().get("PE")   # lo inyecta el cargador

def _pv():
    if "pv_palabra_viaje_lib" not in sys.modules:
        p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "pv_palabra_viaje.py")
        sp = importlib.util.spec_from_file_location("pv_palabra_viaje_lib", p)
        m = importlib.util.module_from_spec(sp)
        m.PE = PE
        sys.modules["pv_palabra_viaje_lib"] = m
        sp.loader.exec_module(m)
    return sys.modules["pv_palabra_viaje_lib"]

# palabras de función (van chicas): español e inglés
FUNC = set("""a al ante con de del desde e el en entre es la las le les lo los me mi mis ni no o para por que qué se si sí
sin su sus te tu tus tú un una unas uno unos y ya yo él más muy hay fue ser son era
the of to and in is it you your for on at as be by or an we he she they this that with from are was not but
""".split())

# ciclo medido en DdNV (2 cuadros por estado) y ciclo de marca (Montserrat + contraste). El contraste entre estados
# vecinos es lo que se nota: gruesa, finísima, píxel, símbolos, serif blanda, manuscrita gruesa.
CICLO = ["sans", "fina", "consola", "dingbat", "blanda", "rotulo"]
CICLO_AILAB = ["Montserrat-Black.ttf", "serif", "pixel", "Montserrat-BlackItalic.ttf", "slab", "mono"]

# área segura por formato (x0, y0, x1, y1) y zonas donde cae cada frase (ax, ay: 0 = pegado al inicio, 1 = al final)
def _formato(W, H):
    r = W / float(H)
    if r > 1.2:      # horizontal
        return (0.055, 0.08, 0.945, 0.88), [(0.0, 0.25), (1.0, 0.6), (0.08, 0.95), (0.95, 0.05), (0.5, 0.5)]
    if r < 0.7:      # vertical: fuera de la interfaz de la app (arriba 13 %, abajo 24 %)
        return (0.07, 0.13, 0.93, 0.76), [(0.0, 0.08), (1.0, 0.75), (0.3, 0.4), (0.9, 0.15), (0.0, 0.95)]
    if r < 0.9:      # 4:5
        return (0.06, 0.08, 0.94, 0.84), [(0.0, 0.1), (1.0, 0.8), (0.3, 0.45), (0.9, 0.15), (0.0, 0.95)]
    return (0.06, 0.07, 0.93, 0.82), [(0.0, 0.15), (1.0, 0.85), (0.4, 0.5), (0.9, 0.1), (0.0, 0.95)]

def _norm(w):
    w = unicodedata.normalize("NFC", w).lower()
    return w.strip(" .,;:!?¡¿…\"'«»()[]—–-")

def _sigla(w):
    c = w.strip(" .,;:!?¡¿…\"'«»()[]—–-")
    return c.isupper() and 2 <= len(c) <= 5      # IA, SAT: ni se pasan a minúsculas ni se tratan como palabra chica

# ----------------------------------------------------------------------------- palabras y frases
def carga_palabras(g, R):
    """[{w, f (cuadro), fe (cuadro fin), fin (cierra frase), ...}] desde "palabras" (ruta a palabras.json de la voz
    con {w,s,e} en segundos, o la salida de faster-whisper con segments/words) o "words" ([[cuadro,"palabra"],...])."""
    fps = (R.fps if R else 24) or 24
    src = g.get("palabras", g.get("palabras_json"))
    out = []
    if isinstance(src, str):
        p = src if os.path.isabs(src) else os.path.join(R.base if R else ".", src)
        src = json.load(open(p, encoding="utf-8"))
    if isinstance(src, dict):
        if "words" in src:
            src = src["words"]
        else:
            src = [w for sg in src.get("segments", []) for w in sg.get("words", [])]
    if src:
        for w in src:
            t = (w.get("w") or w.get("word") or w.get("text") or "").strip()
            if not t:
                continue
            s = w.get("s", w.get("start", 0.0))
            e = w.get("e", w.get("end", s + 0.2))
            d = {k: v for k, v in w.items() if k not in ("w", "word", "text", "s", "e", "start", "end")}
            d.update(w=t, f=int(round(s * fps)), fe=int(round(e * fps)))
            out.append(d)
    for ev in g.get("words", []):
        d = dict(ev[2]) if len(ev) > 2 and isinstance(ev[2], dict) else {}
        d.update(w=str(ev[1]), f=int(ev[0]), fe=int(ev[0]) + 6)
        out.append(d)
    out.sort(key=lambda a: a["f"])
    return out

def parte_frases(pal, g, fps):
    """Corta en frases: pausa de voz, signo de cierre, coma con 4+ palabras o tope de palabras."""
    mx = int(g.get("max_palabras", 8))
    pausa = int(round(g.get("pausa", 0.4) * fps))
    frases, cur = [], []
    for i, w in enumerate(pal):
        if cur:
            prev = cur[-1]
            t = prev["w"].rstrip("\"'»)")
            corta = (prev.get("fin") or w.get("nueva") or w["f"] - prev["fe"] >= pausa or t.endswith((".", "!", "?", "…", ":"))
                     or (t.endswith((",", ";")) and len(cur) >= 4) or len(cur) >= mx)
            if corta:
                frases.append(cur)
                cur = []
        cur.append(w)
    if cur:
        frases.append(cur)
    # una palabra suelta al final de una frase larga se devuelve a la anterior (no dejar huérfanas)
    for i in range(len(frases) - 1, 0, -1):
        if len(frases[i]) == 1 and len(frases[i - 1]) < mx + 1 and frases[i][0]["f"] - frases[i - 1][-1]["fe"] < pausa:
            frases[i - 1] += frases.pop(i)
    return frases

def _roles(fr, g, seed):
    """Tamaño relativo de cada palabra: función 0.42–0.58, normal 0.72–1.0, fuerte 1.25–1.45 (una por frase)."""
    rng = np.random.default_rng(seed)
    fuertes = set(_norm(x) for x in g.get("fuertes", []))
    cicla = set(_norm(x) for x in g.get("cicla", []))
    ns = [_norm(w["w"]) for w in fr]
    auto = None
    if not any(n in fuertes or n in cicla or w.get("cicla") or w.get("rol") == "fuerte" for n, w in zip(ns, fr)) \
            and g.get("fuerte_auto", True):
        cand = [(len(n), -i, i) for i, n in enumerate(ns) if n not in FUNC and len(n) >= 4]
        if cand:
            auto = max(cand)[2]
    # una palabra en serif dentro del bloque sans (en la referencia DdNV: «music» en serif entre sans negrita).
    # Solo en frases de 4 o más palabras y nunca la que cicla; se elige de forma estable por la frase.
    serif = g.get("serif")
    if serif and len(fr) >= 4:
        cand = [i for i, n in enumerate(ns) if i > 0 and n not in FUNC and len(n) >= 4 and n not in cicla
                and not fr[i].get("font") and i != auto]
        if cand:
            fr[cand[PE.hash_estable(" ".join(ns)) % len(cand)]]["font"] = serif
    for i, (w, n) in enumerate(zip(fr, ns)):
        rol = w.get("rol")
        if n in cicla:
            w["cicla"] = True
        if rol is None:
            rol = "fuerte" if (n in fuertes or i == auto or w.get("cicla")) else ("chica" if ((n in FUNC or len(n) <= 2) and not _sigla(w["w"])) else "normal")
        w["_rol"] = rol
        if "s" not in w:
            w["s"] = {"fuerte": rng.uniform(1.25, 1.45), "chica": rng.uniform(0.42, 0.58)}.get(rol, rng.uniform(0.72, 1.0))
        crudo = w["w"].strip(" .,;:!?¡¿…\"'«»()[]—–-")
        sigla = _sigla(w["w"])
        w["_t"] = n if (g.get("minusculas", True) and not sigla) else crudo
        if g.get("mayusculas"):
            w["_t"] = w["_t"].upper()

# ----------------------------------------------------------------------------- acomodo
ASC, DESC = 1.42, 0.34      # alto de ascendente y descendente en múltiplos del alto de x

def _estado(k, w, g):
    """(texto, tipografía) de un estado del ciclo: "dingbat" usa tus símbolos si diste "simbolos"."""
    return (g["simbolos"], "simbolos") if k == "dingbat" and g.get("simbolos") else (w["_t"], k)

def _ancho(w, g, fonts):
    """ancho de tinta en fracción del lado corto (si cicla, el mayor de todo el ciclo)."""
    pv = _pv()
    tr = w.get("tracking", g.get("tracking", -0.06))
    ks = fonts if w.get("cicla") else [w.get("font", g.get("font", "sans_xb"))]
    m = 0.0
    for k in ks:
        rg, a0, bl, a1 = pv.word_rgba(*_estado(k, w, g), w["_xh"] * 1000.0, "#ffffff", tr)
        m = max(m, (a1 - a0) / 1000.0)
    return m

def acomoda(fr, g, modo, maxw, seed, fonts):
    """Pone x (izquierda de la tinta), y (línea base) y _xh a cada palabra, en fracción del lado corto,
    con origen en la esquina del bloque. Devuelve (ancho, alto) del bloque."""
    rng = np.random.default_rng(seed)
    base = g.get("xh", 0.056)
    gap = g.get("gap", 0.012)
    for w in fr:
        w["_xh"] = base * w["s"]
        w["_w"] = _ancho(w, g, fonts)
    # si una palabra no cabe en el ancho, se reduce
    for w in fr:
        if w["_w"] > maxw:
            k = maxw / w["_w"]
            w["_xh"] *= k
            w["_w"] *= k
    if modo == "cascada":
        d, prev, lin0 = 1, None, None     # lin0 = primera palabra del renglón anterior
        for i, w in enumerate(fr):
            xh, ww = w["_xh"], w["_w"]
            if prev is None:
                w["x"], w["y"] = 0.0, xh * ASC
                lin0 = w
            else:
                pega = (w["_rol"] == "chica" and not w.get("cicla") and not prev.get("_pegada") and not prev.get("cicla")
                        and prev["x"] + prev["_w"] + gap + ww <= maxw and rng.random() < g.get("pegadas", 0.55))
                if pega:      # chica pegada a la anterior: a su altura de x (superíndice) o en su línea base
                    w["x"] = prev["x"] + prev["_w"] + gap
                    w["y"] = prev["y"] - (prev["_xh"] - xh) if rng.random() < 0.6 else prev["y"]
                    w["_pegada"] = True
                else:
                    if d > 0:
                        x = lin0["x"] + lin0["_w"] * rng.uniform(0.55, 1.0) + (gap if rng.random() < 0.4 else 0)
                        if x + ww > maxw:
                            d = -1
                            x = min(maxw - ww, lin0["x"] + lin0["_w"] - ww * rng.uniform(0.3, 0.8))
                    else:
                        x = lin0["x"] - rng.uniform(0.01, 0.09) - max(0.0, ww - lin0["_w"]) * 0.5
                        if x < 0:
                            d = 1
                            x = rng.uniform(0.0, 0.04)
                    x = float(np.clip(x, 0.0, max(0.0, maxw - ww)))
                    # paso de renglón: si no se encima en x con el renglón anterior se mete (0.8 del alto de x);
                    # si se encima, baja lo justo para que el ascendente roce la línea base anterior
                    ant = [a for a in fr[:i] if abs(a["y"] - lin0["y"]) < lin0["_xh"] * 1.2]
                    x1a = max(a["x"] + a["_w"] for a in ant)
                    x0a = min(a["x"] for a in ant)
                    libre = x >= x1a - 0.004 or x + ww <= x0a + 0.004
                    yb = max(a["y"] for a in ant)
                    w["x"], w["y"] = x, yb + (xh * 0.82 + 0.012 if libre else xh * (ASC + 0.06) + 0.004)
                    lin0 = w
            prev = w
    else:     # renglones: fluye en renglones apretados con sangría que cambia; chicas como superíndice
        x, y, lin = 0.0, 0.0, []
        def cierra(lin, y):
            hm = max(a["_xh"] for a in lin)
            bl = y + hm * ASC
            for a in lin:
                a["y"] = bl - (hm - a["_xh"]) if (a["_rol"] == "chica" and a["_xh"] < hm * 0.62 and a.get("_sup")) else bl
            return bl + hm * 0.42 + 0.006
        for w in fr:
            if lin and (x + w["_w"] > maxw or w.get("br")):
                y = cierra(lin, y)
                lin, x = [], rng.uniform(0.0, 0.07)
                if x + w["_w"] > maxw:
                    x = 0.0
            w["x"] = x
            w["_sup"] = rng.random() < 0.6
            x += w["_w"] + gap * (0.8 + w["s"])
            lin.append(w)
        if lin:
            cierra(lin, y)
    x0 = min(w["x"] for w in fr)
    y0 = min(w["y"] - w["_xh"] * ASC for w in fr)
    for w in fr:
        w["x"] -= x0
        w["y"] -= y0
    bw = max(w["x"] + w["_w"] for w in fr)
    bh = max(w["y"] + w["_xh"] * DESC for w in fr)
    return bw, bh

# ----------------------------------------------------------------------------- acomodo compuesto a mano
U = 1000.0            # resolución del encaje: 1000 px = lado corto

def _perfil(w, g, fonts):
    """Contorno de tinta de la palabra por columna: (ancho, techo[], piso[]) en milésimas del lado corto, con y = 0 en
    la línea base. Si la palabra cicla, el contorno es la suma de todas sus tipografías (así ninguna se encima)."""
    pv = _pv()
    tr = w.get("tracking", g.get("tracking", -0.06))
    ks = [w.get("font", g.get("font", "sans_xb"))] + (list(fonts) if w.get("cicla") else [])
    cols = {}
    ancho = 0
    for n, k in enumerate(ks):
        rg, a0, bl, a1 = pv.word_rgba(*_estado(k, w, g), w["_xh"] * U, "#ffffff", tr)
        m = rg[:, a0:a1 + 1, 3] > 90
        if n == 0:
            ancho = a1 - a0 + 1
        hay = m.any(0)
        te = np.where(hay, m.argmax(0) - bl, 10 ** 6)
        pi = np.where(hay, m.shape[0] - 1 - m[::-1].argmax(0) - bl, -10 ** 6)
        for c in range(m.shape[1]):
            t0, p0 = cols.get(c, (10 ** 6, -10 ** 6))
            cols[c] = (min(t0, te[c]), max(p0, pi[c]))
    L = max(cols) + 1
    te = np.array([cols.get(c, (10 ** 6, -10 ** 6))[0] for c in range(L)], np.float64)
    pi = np.array([cols.get(c, (10 ** 6, -10 ** 6))[1] for c in range(L)], np.float64)
    return ancho, te, pi

def lee_acomodo(t):
    """"alguien*.98 > está*1.45 |.28 escuchando*1.2 |.6 ^la*.5 canción*1.3" -> [{t, s, op, x, sup}].
    palabra*1.3   tamaño (1 = alto de x base)
    (espacio)     sigue en el mismo renglón, pegada a la anterior
    >             escalón: arranca donde terminó la anterior y baja lo justo
    |.28          renglón nuevo que arranca a 0.28 lados cortos del origen del bloque (| solo = 0)
    ^palabra      superíndice: sube hasta quedar a ras de la palabra grande del renglón"""
    out, op, x = [], None, 0.0
    for tk in t.split():
        if tk == ">":
            op = ">"
            continue
        if tk[0] == "|":
            op, x = "|", float(tk[1:] or 0)
            continue
        sup = tk[0] == "^"
        w, _, k = tk.lstrip("^").partition("*")
        out.append({"t": w, "s": float(k or 1), "op": op, "x": x, "sup": sup})
        op, x = None, 0.0
    return out

def compone(fr, a, g, fonts):
    """Coloca las palabras de una frase según su acomodo. x e y (línea base) en lados cortos desde la esquina de la
    tinta del bloque. Devuelve (ancho, alto)."""
    base = a.get("xh", g.get("xh", 0.056))
    aire = g.get("aire", 0.005) * U                  # hueco que queda entre la tinta de dos renglones
    gap = g.get("gap", 0.010) * U
    esp = g.get("espacio", 0.26)                     # espacio mínimo entre dos palabras del renglón, en tamaños de letra
    cuerpo = lambda w: w["_xh"] * U / _pv()._xratio(w.get("font", g.get("font", "sans_xb")))
    paso = g.get("paso_min", 0.80)                   # lo menos que baja un renglón, en altos de x (medido 0.8)
    OX, N = 1500, 6000
    piso = np.full(N, -1e9)                          # tinta más baja que hay en cada columna
    d = int(max(1, round(aire)))
    filas, cur = [], []
    for w, q in zip(fr, lee_acomodo(a["t"])):
        w["s"] = q["s"]
        w["_xh"] = base * q["s"]
        w["_an"], w["_te"], w["_pi"] = _perfil(w, g, fonts)
        w["_q"] = q
        if q["op"] and cur:
            filas.append(cur)
            cur = []
        cur.append(w)
    filas.append(cur)
    y_ant, fin = 0.0, float(OX)
    for n, fila in enumerate(filas):
        q0 = fila[0]["_q"]
        x = fin + gap if (q0["op"] == ">" and n) else OX + q0["x"] * U
        hm = max(w["_xh"] for w in fila) * U
        ym = -1e9
        for w, sig in zip(fila, fila[1:] + [None]):
            w["_x"] = x
            w["_dy"] = -(hm - w["_xh"] * U) if w["_q"]["sup"] else 0.0
            c0, L = int(round(x)), len(w["_te"])
            # piso con un margen horizontal de d columnas, para que las diagonales tampoco se rocen
            pz = np.max(np.lib.stride_tricks.sliding_window_view(piso[c0 - d:c0 + L + d], 2 * d + 1), axis=1)
            ok = w["_te"] < 1e5
            ym = max(ym, float(np.max((pz + aire - w["_te"])[ok])) - w["_dy"])
            # la más chica de las dos manda: dos chicas juntas ("ya no") necesitan un espacio que se note
            x += w["_an"] + max(gap * (0.6 + 0.5 * w["s"]), esp * cuerpo(min(w, sig, key=cuerpo)) if sig else 0)
        yb = 0.0 if n == 0 else max(ym, y_ant + paso * hm)
        for w in fila:
            w["_y"] = yb + w["_dy"]
            c0, L = int(round(w["_x"])), len(w["_pi"])
            piso[c0:c0 + L] = np.maximum(piso[c0:c0 + L], w["_pi"] + w["_y"])
        y_ant = yb
        fin = fila[-1]["_x"] + fila[-1]["_an"]
    x0 = min(w["_x"] for w in fr)
    y0 = min(float(w["_te"][w["_te"] < 1e5].min()) + w["_y"] for w in fr)
    x1 = max(w["_x"] + w["_an"] for w in fr)
    y1 = max(float(w["_pi"][w["_pi"] > -1e5].max()) + w["_y"] for w in fr)
    for w in fr:
        w["x"], w["y"] = (w["_x"] - x0) / U, (w["_y"] - y0) / U
        w["_w"] = w["_an"] / U
        w["_rol"] = w.get("rol") or ("fuerte" if w["s"] >= 1.2 else ("chica" if w["s"] < 0.65 else "normal"))
        for k in ("_te", "_pi", "_q", "_x", "_y", "_dy", "_an"):
            w.pop(k)
    return (x1 - x0) / U, (y1 - y0) / U

def _frases_de_acomodos(pal, acs):
    """Reparte la voz en frases según los acomodos y comprueba que digan lo mismo, palabra por palabra."""
    frases, i = [], 0
    for n, a in enumerate(acs):
        ws = [q["t"] for q in lee_acomodo(a["t"])]
        fr = [dict(w) for w in pal[i:i + len(ws)]]
        if [_norm(w["w"]) for w in fr] != [_norm(t) for t in ws]:
            raise SystemExit("sr_subtitulo: el acomodo %d no dice lo mismo que la voz.\n  acomodo: %s\n  voz:     %s\n"
                             "  Corrige \"acomodos\" o palabras.json: llevan las mismas palabras en el mismo orden."
                             % (n + 1, " ".join(ws), " ".join(w["w"] for w in fr)))
        for w, t in zip(fr, ws):
            w["_t"] = t                               # se ve lo escrito en el acomodo (mayúsculas y signos incluidos)
        frases.append(fr)
        i += len(ws)
    if i < len(pal):
        raise SystemExit("sr_subtitulo: a los acomodos les faltan %d palabras de la voz, desde «%s»." % (len(pal) - i, pal[i]["w"]))
    return frases

def _prepara_compuesto(g, W, H, R):
    pal = carga_palabras(g, R)
    acs = g["acomodos"]
    frases = _frases_de_acomodos(pal, acs)
    safe, zonas = _formato(W, H)
    safe = g.get("area", safe)
    D = float(min(W, H))
    fonts = g.get("ciclo", CICLO)
    cicla = set(_norm(x) for x in g.get("cicla", []))
    ini = [a.get("f", fr[0]["f"]) for a, fr in zip(acs, frases)]
    bloques = []
    for n, (fr, a) in enumerate(zip(frases, acs)):
        propia = set(_norm(x) for x in a.get("cicla", []))
        for w in fr:
            if _norm(w["w"]) in cicla | propia:
                w["cicla"] = True
                if a.get("cicla_dur"):                # cuadros que cicla en esta frase; luego se asienta
                    w["cicla_dur"] = int(a["cicla_dur"])
            if a.get("quieta"):                       # en esta frase nada cicla aunque la palabra esté en la lista
                w.pop("cicla", None)
        bw, bh = compone(fr, a, g, fonts)
        if "en" in a:
            ox, oy = a["en"][0] * W, a["en"][1] * H
        else:
            z = a.get("zona", zonas[n % len(zonas)])
            ox = safe[0] * W + z[0] * ((safe[2] - safe[0]) * W - bw * D)
            oy = safe[1] * H + z[1] * ((safe[3] - safe[1]) * H - bh * D)
        q = n + 1 + int(a.get("queda", 0))            # "queda": cuántas frases más se queda en pantalla
        f1 = ini[q] if q < len(frases) else fr[-1]["fe"] + int(g.get("cola", 18))
        if a.get("hasta") is not None:                # o hasta un cuadro fijo del video (por ejemplo, el del corte)
            f1 = int(a["hasta"])
        if ox < safe[0] * W - 2 or oy < safe[1] * H - 2 or ox + bw * D > safe[2] * W + 2 or oy + bh * D > safe[3] * H + 2:
            print("aviso sr_subtitulo: la frase %d («%s…») se sale del área segura: x %.3f–%.3f, y %.3f–%.3f (área %s)" %
                  (n + 1, " ".join(w["_t"] for w in fr[:3]), ox / W, (ox + bw * D) / W, oy / H, (oy + bh * D) / H, safe), file=sys.stderr)
        bloques.append({"fr": fr, "k": 1.0, "ox": ox, "oy": oy, "bw": bw * D, "bh": bh * D, "f0": ini[n], "f1": f1, "D": D,
                        "color": a.get("color"), "colores": a.get("colores"), "shadow": a.get("shadow")})
    return bloques

# ----------------------------------------------------------------------------- preparación (una vez)
def _prepara(g, W, H, R):
    if g.get("acomodos"):
        return _prepara_compuesto(g, W, H, R)
    fps = (R.fps if R else 24) or 24
    pal = carga_palabras(g, R)
    frases = parte_frases(pal, g, fps)
    safe, zonas = _formato(W, H)
    safe = g.get("area", safe)
    zonas = g.get("zonas", zonas)
    D = float(min(W, H))
    sw, sh = (safe[2] - safe[0]) * W / D, (safe[3] - safe[1]) * H / D     # área segura en lados cortos
    maxw = min(g.get("ancho", 0.88), sw)
    modos = g.get("modo", "cascada")
    fonts = g.get("ciclo", CICLO)
    seed0 = g.get("semilla", 7)
    bloques = []
    for n, fr in enumerate(frases):
        seed = zlib.crc32((" ".join(w["w"] for w in fr) + str(seed0)).encode()) % 100000
        _roles(fr, g, seed)
        modo = fr[0].get("modo") or (modos if isinstance(modos, str) and modos != "alternar"
                                     else (modos[n % len(modos)] if isinstance(modos, list) else ("cascada", "renglones")[n % 2]))
        mw = maxw
        for intento in range(4):           # si el bloque queda más alto que el área segura, se ensancha y reintenta
            bw, bh = acomoda(fr, g, modo, mw, seed + intento, fonts)
            if bh <= sh or mw >= sw - 1e-6:
                break
            mw = min(sw, mw * 1.25)
        k = min(1.0, sw / bw, sh / bh)
        z = fr[0].get("zona") or zonas[n % len(zonas)]
        ox = safe[0] * W + z[0] * (sw - bw * k) * D
        oy = safe[1] * H + z[1] * (sh - bh * k) * D
        f0 = fr[0]["f"]
        f1 = frases[n + 1][0]["f"] if n + 1 < len(frases) else fr[-1]["fe"] + int(g.get("cola", 18))
        tope = g.get("max_cola")
        if tope is not None:
            f1 = min(f1, fr[-1]["fe"] + int(tope))
        bloques.append({"fr": fr, "k": k, "ox": ox, "oy": oy, "bw": bw * k * D, "bh": bh * k * D, "f0": f0, "f1": f1, "D": D})
    return bloques

def gfx_subtitulo(frame, g, lf, W, H, seed, R):
    """{"type":"sr_subtitulo","over_finish":true,"start":0,"dur":N,
        "palabras":"palabras.json" | "words":[[cuadro,"palabra"],...],
        "modo":"cascada"|"renglones"|"alternar"|[lista por frase], "xh":0.056 (alto de x base, fracción del lado corto),
        "ancho":0.88 (ancho máximo del bloque en lados cortos), "max_palabras":8, "pausa":0.4,
        "zonas":[[ax,ay],...] (dónde cae cada frase dentro del área segura), "area":[x0,y0,x1,y1],
        "font":"sans_xb","tracking":-0.06,"color":"#ffffff"|"auto","shadow":[0.011,0.25],
        "fuertes":["palabra",...],"color_fuerte":"#ff7a1a","fuerte_auto":true,
        "cicla":["palabra",...],"ciclo":[fuentes],"cycle_frames":2,"cicla_dur":0 (0 = todo el tiempo),"cicla_fin":fuente,"simbolos":"≋✱✕∿♪",
        "minusculas":true,"cola":18}
    Compuesto a mano: "acomodos":[{"t":"el*.5 miedo*1.35 |.1 pesa ^más*.5 > abajo*1.5","en":[0.06,0.12] | "zona":[ax,ay],
        "xh":0.06,"color":"#0b0d0c","colores":[[0,"#0b0d0c"],[34,"#ffffff"]] (cambia de color en ese cuadro de la frase),"queda":1 (frases que se queda),"hasta":cuadro,"cicla":["miedo"],"cicla_dur":50 (cuadros que cicla; luego se queda quieta),"quieta":true}, ...],
        "aire":0.005 (hueco entre renglones),"gap":0.010 (entre palabras),"espacio":0.26 (mínimo, en tamaños de letra de la más chica),"paso_min":0.8. Notación en lee_acomodo().
    Por palabra (en palabras.json o como tercer elemento de words): "rol":"fuerte|normal|chica","s":tamaño relativo,
    "cicla":true,"color","font","fin":true (cierra frase),"nueva":true (abre frase),"zona":[ax,ay],"modo"."""
    key = "_sr_%dx%d" % (W, H)
    if key not in g:
        g[key] = _prepara(g, W, H, R)
    for blq in g[key]:
        if blq["f0"] <= lf < blq["f1"]:
            _dibuja(frame, g, blq, lf, W, H)

def _dibuja(frame, g, blq, lf, W, H):
    pv = _pv()
    col = blq.get("color") or g.get("color", "#ffffff")
    for c in blq.get("colores") or []:                # [[cuadro desde que empieza la frase, color], ...]: cambia en el corte
        if lf - blq["f0"] >= c[0]:
            col = c[1]
    sh = list(blq.get("shadow") or g.get("shadow", [0.011, 0.25]))
    if col == "auto":      # negro sin sombra sobre fondo claro, blanco con sombra sobre lo demás (se decide una vez por frase)
        if "col" not in blq:
            x0, y0 = int(max(0, blq["ox"])), int(max(0, blq["oy"]))
            roi = frame[y0:int(min(H, blq["oy"] + blq["bh"])) or 1, x0:int(min(W, blq["ox"] + blq["bw"])) or 1]
            luma = float(cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY).mean()) if roi.size else 0.0
            blq["col"] = ("#0b0d0c", [0, 0]) if luma > g.get("umbral_claro", 165) else ("#ffffff", sh)
        col, sh = blq["col"]
    elif not blq.get("shadow") and np.mean(PE.hex2bgr(col)) < 90:
        sh = [0, 0]        # texto oscuro: sin sombra
    tr = g.get("tracking", -0.06)
    cyc = g.get("ciclo", CICLO)
    cf = max(1, int(g.get("cycle_frames", 2)))
    D, k = blq["D"], blq["k"]
    for w in blq["fr"]:
        if lf < w["f"]:
            continue
        font = w.get("font", g.get("font", "sans_xb"))
        if w.get("cicla"):
            n = (lf - w["f"]) // cf
            cdur = int(w.get("cicla_dur", g.get("cicla_dur", 0)))
            font = g.get("cicla_fin", font) if (cdur and lf - w["f"] >= cdur) else cyc[n % len(cyc)]
        c = w.get("color") or (g.get("color_cicla") if w.get("cicla") else None) or (g.get("color_fuerte") if w["_rol"] == "fuerte" and g.get("color_fuerte") else col)
        xh = w["_xh"] * k * D
        rg, a0, bl, a1 = pv.word_rgba(*_estado(font, w, g), xh, c, w.get("tracking", tr), sh[0] * D, sh[1], sh[0] * D * 0.25)
        pv._paste(frame, rg, blq["ox"] + w["x"] * k * D - a0, blq["oy"] + w["y"] * k * D - bl)

SHOTS = {}
GFX = {"sr_subtitulo": gfx_subtitulo}
TRANS = {}
POST = {}
