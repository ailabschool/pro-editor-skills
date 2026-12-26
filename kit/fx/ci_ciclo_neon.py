"""ci_ciclo_neon: una palabra encendida al centro que se prueba tipografías, entra en bloques gruesos, late en negativo y remata en gigante.
Se apoya en co_texto_codigo (resplandor, falla, lectura de palabras.json).

GFX   ci_ciclo      todo el gesto: palabras + tipografías + pixelado + guiones + negativo + remate
POST  ci_negativo   solo el golpe en negativo, para cualquier plano                          en [cuadros], dur 1
GFX   ci_reticula   solo la retícula de puntos sobre negro

Tiempos en cuadros del plano; medidas sobre el lado corto. Las claves con `_v` mandan en vertical. Sirve en 16:9 y 9:16.

CANDADO DE DESTELLOS. Cada negativo es un destello de cuadro completo. El plugin junta los de TODO el video (los suyos y los acentos
white/invert/invert_pure del motor) y borra los que pasen de 3 en cualquier segundo; no se puede subir. Se baja o se apaga con
"negativos": 0, 1, 2 en la raíz del EDL, o "negativo": false en el gráfico. Revisa siempre el MP4 con kit/destellos.py.
"""
import glob, math, os, sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

PE = globals().get("PE")
_AQ = os.path.dirname(os.path.abspath(__file__))
if _AQ not in sys.path: sys.path.append(_AQ)
import co_texto_codigo as co

# nombre: (archivo, ejes, apretado). El orden de CICLO busca que dos vecinas no se parezcan
TIPOS = {"gotica": ("ManufacturingConsent-Regular.ttf", None, 0), "pixel": ("VT323-Regular.ttf", None, 0), "condensada": ("Anton-Regular.ttf", None, .004), "serif": ("InstrumentSerif-Italic.ttf", None, -.01), "mono": ("IBMPlexMono-Bold.ttf", None, -.02),
         "bloque": ("AlfaSlabOne-Regular.ttf", None, 0), "mano": ("PermanentMarker-Regular.ttf", None, 0), "arcade": ("PressStart2P-Regular.ttf", None, 0), "ancha": ("Archivo-var.ttf", {"Weight": 800, "Width": 125}, -.03), "sans": ("Inter-var.ttf", {"Optical Size": 32, "Weight": 680}, -.05),
         "fina": ("Montserrat-Regular.ttf", None, -.04), "garamond": ("EBGaramond-var.ttf", None, -.01), "tiza": ("CoveredByYourGrace.ttf", None, 0), "comic": ("Bangers-Regular.ttf", None, .01), "retro": ("Righteous-Regular.ttf", None, 0), "capital": ("Cinzel-var.ttf", {"Weight": 700}, 0)}
CICLO = ["gotica", "pixel", "condensada", "serif", "mono", "bloque", "arcade", "ancha"]
MORSE = dict(zip("ABCDEFGHIJKLMNÑOPQRSTUVWXYZ0123456789", ".- -... -.-. -.. . ..-. --. .... .. .--- -.- .-.. -- -. --.-- --- .--. --.- .-. ... - ..- ...- .-- -..- -.-- --.. ----- .---- ..--- ...-- ....- ..... -.... --... ---.. ----.".split()))
_LLANO = str.maketrans("ÁÉÍÓÚÜ", "AEIOUU")
TOPE = 3


def _ft(n, px):
    def abre():
        if n not in TIPOS: raise SystemExit(f"ci_ciclo: no conozco la tipografía «{n}». Hay: {', '.join(TIPOS)}")
        a, ejes, _ = TIPOS[n]; L = sorted(glob.glob(os.path.join(os.path.dirname(_AQ), "fonts", "**", a), recursive=True))
        if not L: raise SystemExit(f"ci_ciclo: falta la fuente {a} en kit/fonts. Copia la carpeta kit completa")
        f = ImageFont.truetype(L[0], px)
        if ejes: f.set_variation_by_axes([next((v for k, v in ejes.items() if k.lower() == (x["name"].decode() if isinstance(x["name"], bytes) else x["name"]).lower()), x["default"]) for x in f.get_variation_axes()])
        return f
    return co._guarda(("ci", n, px), abre)


def _tiene(n, t):
    """¿esa tipografía trae todas las letras del texto? (sin acentos o eñe, se salta)"""
    def ve():
        f = _ft(n, 40); nada = f.getmask("\uffff").getbbox(), bytes(f.getmask("\uffff")); return all(c == " " or (f.getmask(c).getbbox(), bytes(f.getmask(c))) != nada for c in set(t))
    return co._guarda(("tiene", n, "".join(sorted(set(t)))), ve)


def _elige(L, t):
    q = [n for n in L if _tiene(n, t)]; return q or ["sans"]


def _tinta_de(t, n, px):
    """máscara recortada a la tinta"""
    f = _ft(n, px); k = TIPOS[n][2] * px; X = [f.getlength(t[:j]) + k * j for j in range(len(t))]; im = Image.new("L", (int(f.getlength(t) + abs(k) * len(t) + px * 1.6), int(px * 2.4))); d = ImageDraw.Draw(im)
    for x, c in zip(X, t): d.text((px * .8 + x, px * .6), c, font=f, fill=255)
    a = np.array(im); y, x = np.where(a.max(1) > 24)[0], np.where(a.max(0) > 24)[0]; return a[y[0]:y[-1] + 1, x[0]:x[-1] + 1] if len(y) else np.zeros((2, 2), np.uint8)


def _cabe(t, n, an, al, sy=1.):
    """la palabra llena el ancho sin pasar del alto; todas las tipografías quedan del mismo tamaño a la vista"""
    def haz():
        a = _tinta_de(t, n, 200); k = min(an / a.shape[1], al / (a.shape[0] * sy)); a = _tinta_de(t, n, max(8, int(200 * k))); return cv2.resize(a, None, fx=1, fy=sy, interpolation=cv2.INTER_LINEAR) if sy != 1 else a
    return co._guarda(("cabe", t, n, int(an), int(al), sy), haz)


def _letra(c, n, cap):
    """una letra con la altura de mayúscula pareja entre tipografías → (máscara, cuánto sube sobre el renglón)"""
    def haz():
        px = max(8, int(200 * cap / _tinta_de("H" if _tiene(n, "H") else c, n, 200).shape[0])); f = _ft(n, px); im = Image.new("L", (int(px * 2.4), int(px * 2.6))); ImageDraw.Draw(im).text((px * .5, px * 1.7), c, font=f, fill=255, anchor="ls"); a = np.array(im); y, x = np.where(a.max(1) > 24)[0], np.where(a.max(0) > 24)[0]
        return (a[y[0]:y[-1] + 1, x[0]:x[-1] + 1], int(px * 1.7) - y[0]) if len(y) else (np.zeros((2, 2), np.uint8), 0)
    return co._guarda(("letra", c, n, int(cap)), haz)


def _bloques(a, b):
    """pixela: cada bloque queda lleno o vacío, con orilla dura"""
    if b < 2: return a
    H, W = a.shape; h, w = max(1, round(H / b)), max(1, round(W / b)); q = cv2.resize(a, (w, h), interpolation=cv2.INTER_AREA); q = np.where(q > 104, 255, 0).astype(np.uint8); return cv2.resize(q, (W, H), interpolation=cv2.INTER_NEAREST)


def _pega(m, a, cx, cy, s=1., al=1.):
    """suma la máscara a en m, centrada"""
    if s != 1: a = cv2.resize(a, None, fx=s, fy=s, interpolation=cv2.INTER_LINEAR)
    H, W = m.shape; h, w = a.shape; x, y = int(round(cx - w / 2)), int(round(cy - h / 2)); X0, Y0, X1, Y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if X1 > X0 and Y1 > Y0: q = a[Y0 - y:Y1 - y, X0 - x:X1 - x]; m[Y0:Y1, X0:X1] = np.maximum(m[Y0:Y1, X0:X1], cv2.convertScaleAbs(q, alpha=al) if al < 1 else q)


def _prende(f, m, col, halo=.8):
    """tubo encendido: resplandor detrás, cara de color y el centro del trazo casi blanco"""
    if not m.any(): return
    q = min(f.shape[:2]) / 1080; co._halo(f, co._tinta(m, col), halo); co._tapa(f, m, tuple(int(v * .95) for v in col)); n = max(3, int(11 * q)) | 1; c = cv2.GaussianBlur(cv2.erode(m, np.ones((n, n), np.uint8)), (0, 0), max(.8, 6 * q)); co._suma(f, co._tinta(cv2.min(c, m), (255, 255, 255), .16))


# ------------------------------------------------------------------ fondo
def _reticula(f, g, i):
    a = g.get("velo", 1.)
    if a > 0: cv2.convertScaleAbs(f, dst=f, alpha=1 - a); co._suma(f, np.full_like(f, np.array([5 * a, 4 * a, 4 * a], np.uint8)))
    r = g.get("reticula", 1.)
    if r > 0:
        H, W = f.shape[:2]
        def haz():
            p = min(W, H) / 1080 * 62; z = np.zeros((H, W), np.float32); d = max(1, int(round(min(W, H) / 540)))
            for y in np.arange((H / 2) % p, H, p):
                for x in np.arange((W / 2) % p, W, p): z[int(y):int(y) + d, int(x):int(x) + d] = 1
            yy, xx = np.mgrid[0:H, 0:W]; z *= np.clip(1.15 - np.hypot((xx / W - .5) * 1.5, (yy / H - .5) * 1.5), .15, 1); return (z * 92).astype(np.uint8)
        co._suma(f, co._tinta(co._guarda(("ret", W, H), haz), (255, 250, 240), r))


# ------------------------------------------------------------------ guiones
def _guiones(m, t, i, ancho, cx, y, modo, q, quieto):
    """renglón de rayitas: baila = cambia cada 2 cuadros · morse = baila y se queda en la clave Morse real de la palabra"""
    h = max(2, int(9 * q)); p = 30 * q
    if modo == "morse" and quieto:
        S = [MORSE.get(c, "") for c in t.upper().translate(_LLANO)]; S = [s for s in S if s]; L = []; x = 0
        for s in S:
            for c in s: L.append((x, 1 if c == "." else 3)); x += (1 if c == "." else 3) + 1
            x += 2
        tot = x - 3; u = min(p * .62, ancho / max(1, tot)); x0 = cx - tot * u / 2
        for a, w in L: cv2.rectangle(m, (int(x0 + a * u), int(y)), (int(x0 + (a + w) * u) - 1, int(y) + h), 255, -1)
        return
    r = np.random.RandomState(i // 2 + 31); n = max(4, int(ancho / p)); x0 = cx - n * p / 2
    for k in range(n):
        if r.rand() > .5: cv2.rectangle(m, (int(x0 + k * p), int(y)), (int(x0 + k * p + 22 * q), int(y) + h), 255, -1)


# ------------------------------------------------------------------ candado de destellos
def _pide(g, desde):
    """cuadros (del video) en que un ci_ciclo quiere negativo"""
    n = g.get("negativo", "auto"); r = g.get("remate"); v = max(1, min(3, g.get("dur_negativo", 1)))
    if n is False or n == 0: return []
    L = [] if n == "auto" else list(n) if isinstance(n, (list, tuple)) else [n]
    if n == "auto": L = [1] + ([r["en"] + 3] if r else [])
    return [(desde + x, v) for x in L]


def _permitidos(R):
    """{cuadro: 1} de los negativos que sí salen, contando todo el video"""
    if R is None: return None
    if getattr(R, "_ci_ok", None) is None:
        tope = R.e.get("negativos", TOPE); tope = TOPE if tope is True else max(0, min(TOPE, int(tope))); F = []
        for s in R.shots:
            a = s["_start"]
            for j, x in enumerate(s.get("accent") or []):
                if x in ("white", "invert", "invert_pure"): F.append((a + j, 1, False))
            for g in s.get("gfx", []):
                if g.get("type") == "ci_ciclo": F += [(c, v, True) for c, v in _pide(g, a + g.get("start", 0))]
            for p in s.get("post", []):
                if p.get("type") == "ci_negativo": F += [(a + c, max(1, min(3, p.get("dur", 1))), True) for c in p.get("en", [0])]
        for g in R.e.get("gfx", []):
            if g.get("type") == "ci_ciclo": F += [(c, v, True) for c, v in _pide(g, g.get("start", 0))]
        ok, T = {}, sorted(c for c, _, mio in F if not mio); fps = R.fps; quita = 0
        for c, v, _ in sorted(x for x in F if x[2]):
            Q = sorted(T + [c]); peor = max(sum(a <= y < a + fps for y in Q) for a in Q)
            if peor > tope or any(abs(c - y) < 4 for y in T) and T: quita += 1; continue
            T.append(c); ok.update({c + j: 1 for j in range(v)})
        if quita and not getattr(R, "_ci_aviso", 0): R._ci_aviso = 1; print(f"ci_ciclo: {quita} negativo(s) quitados por el candado ({tope} por segundo como máximo en todo el video)", file=sys.stderr)
        R._ci_ok = ok
    return R._ci_ok


def _toca(R, c): ok = _permitidos(R); return ok is None or c in ok


# ------------------------------------------------------------------ la palabra
def _baraja(t, n, r): return "".join(str(r.randint(10)) if c.isdigit() and n else c for c in t)


def _centro(g, t, n, i, W, H, q, L, cy, dura, an, al, ult):
    """una palabra n cuadros después de entrar → máscara"""
    m = np.zeros((H, W), np.uint8); cada = max(1, g.get("cada", 3)); T = _elige(L, t); fin = g.get("queda", T[0]); fin = fin if _tiene(fin, t) else T[0]; vivo = n < dura
    if g.get("rueda") and any(c.isdigit() for c in t): k = int(n / max(1, dura) * (len(t) + 1)); r = np.random.RandomState(i * 7 + 1); t = t[:k] + _baraja(t[k:], 1, r) if vivo else t       # la cifra se detiene de izquierda a derecha
    if g.get("por_letra"):                                                  # cada letra con su tipografía; se asientan una por una
        C = []; paso = dura / max(1, len(t)); A = [c for c in t if c != " "]
        for j, c in enumerate(A): qd = n >= (j + 1) * paso; k = 0 if qd else (n // cada * 3 + j * 5 + 1); LL = _elige(L, c); C.append(_letra(c, fin if qd else LL[k % len(LL)], al * .8))
        w = [a.shape[1] for a, _ in C]; hu = .04 * min(W, H); e = min(1, (an - hu * (len(C) - 1)) / sum(w)); x = W * g.get("x", .5) - (sum(w) * e + hu * (len(C) - 1)) / 2; base = cy + al * .4 * e
        for (a, sube), v in zip(C, w): a = cv2.resize(a, None, fx=e, fy=e, interpolation=cv2.INTER_AREA) if e < 1 else a; _pega(m, a, x + v * e / 2, base - sube * e + a.shape[0] / 2); x += v * e + hu
    else: a = _cabe(t, T[(n // cada) % len(T)] if vivo else fin, an, al); _pega(m, a, W * g.get("x", .5), cy, min(1 + .002 * n, max(1, an * 1.05 / a.shape[1])))
    P = g.get("pixela", [34, 18]); sal = ult - n                                 # entra en bloques gruesos que se afinan; con `pixela_sale` se rompe igual al irse
    b = P[n] if n < len(P) else 0
    if g.get("pixela_sale") and 0 <= sal < len(P): b = max(b, P[sal])
    if b:
        y, x = np.where(m.max(1) > 0)[0], np.where(m.max(0) > 0)[0]
        if len(y): z = m[y[0]:y[-1] + 1, x[0]:x[-1] + 1]; m[y[0]:y[-1] + 1, x[0]:x[-1] + 1] = _bloques(z, b * q)
    return m


def _linea(f, P, i, cx, y, px, W, q, col):
    """la frase ya dicha, chica en letra de pixel y subrayada con rayitas"""
    if not P: return
    ft = _ft("pixel", px); hu = px * .42; an = [ft.getlength(w) for w, _ in P]; tot = sum(an) + hu * (len(P) - 1); k = min(1, W * .86 / tot); H = f.shape[0]
    if k < 1: return _linea(f, P, i, cx, y, max(8, int(px * k)), W, q, col)
    im = Image.new("L", (W, H)); d = ImageDraw.Draw(im); m = np.zeros((H, W), np.uint8); x = cx - tot / 2
    for (w, n), a in zip(P, an):
        d.text((x, y), w, font=ft, fill=255, anchor="ls")
        if n < 22: r = np.random.RandomState(i // 2 + 5); [cv2.rectangle(m, (int(x + j * 22 * q), int(y + 30 * q)), (int(x + j * 22 * q + 16 * q), int(y + 38 * q)), 255, -1) for j in range(int(a // (22 * q))) if r.rand() > .35]
        x += a + hu
    _prende(f, cv2.max(np.array(im), m), col, .7)


def ci_ciclo(f, g, i, W, H, k, R):
    """palabras [[palabra, cuadro]…], o texto + tiempos, o voz {archivo, de, a}.
    fuentes (lista de TIPOS), cada 3, dura 15 (cuadros que cicla), queda; pixela [34, 18], pixela_sale; guiones baila · morse · false, color_guiones; negativo auto · [cuadros] · false, dur_negativo 1
    variantes: acumula (lo dicho sube a un renglón) · rueda (cifra) · por_letra (nombre propio) · rotulo (renglón chico fijo arriba)
    remate {texto, en, color, fuente, ancho, alto}; velo 1, reticula 1, color, ancho, alto, x, y, acerca"""
    g0 = g; g = co._p(g, W, H); v = W < H; q = min(W, H) / 1080; _reticula(f, g, i); D = [[w, t] for w, t in g["palabras"]] if g.get("palabras") else [[w, t] for w, t, _ in co._dice(g, R)]; rm = g.get("remate"); col = co._bgr(g.get("color"), "blanco"); cg = co._bgr(g.get("color_guiones"), "naranja"); L = g.get("fuentes", CICLO); dura = g.get("dura", 15); cx = g.get("x", .5) * W; cy = g.get("y", .5) * H
    an, al = g.get("ancho", .84 if v else .62) * W, g.get("alto", .24 if v else .40) * H; en = rm["en"] if rm else 10 ** 9; h = i - en; chico = int(g.get("cuerpo", .115) * min(W, H)); arriba = g.get("y_frase", .30 if v else .20) * H
    dichas = [d for d in D if i >= d[1]]
    if h < 0 and dichas:
        w, t0 = dichas[-1]; n = i - t0; sig = next((t for _, t in D if t > t0), min(en, g.get("dur", 10 ** 6))); m = _centro(g, w, n, i, W, H, q, L, cy, dura, an, al, sig - t0 - 1); _prende(f, m, col); mo = g.get("guiones", "baila")
        if mo and m.any():
            yy = np.where(m.max(1) > 0)[0][-1]; z = np.zeros((H, W), np.uint8); wq = min(an, W * .84); _guiones(z, w, i, wq * .92, cx, min(H * .93, max(yy + 46 * q, cy + al * .5 + 26 * q)), mo, q, n >= dura)
            if n < dura + 6 or mo == "morse": _prende(f, z, cg, .7)
        if g.get("acumula") and len(dichas) > 1: _linea(f, [(x, i - t) for x, t in dichas[:-1]], i, cx, arriba, chico, W, q, col)
    if g.get("rotulo") and h < 0: _linea(f, [(x, i) for x in g["rotulo"].split()], i, cx, arriba, chico, W, q, co._bgr(g.get("color_rotulo"), "blanco"))
    if h >= 0:                                                              # remate: la frase sube chica y la palabra entra desde abajo
        r = co._p({"fuente": "condensada", "color": "blanco", "ancho": .90 if v else .74, "alto": .36 if v else .52, **rm}, W, H); e = 1 - 2 ** (-10 * min(1, (h + 1) / 7)); y1 = r.get("y", .56 if v else .60) * H
        if D and g.get("frase", 1): _linea(f, [(x, h) for x, _ in D], i, cx, cy + (arriba - cy) * e, chico, W, q, col)
        n = r["fuente"] if _tiene(r["fuente"], r["texto"]) else "sans"; a = _tinta_de(r["texto"], n, 200); hh = min(r["alto"] * H, a.shape[0] * r["ancho"] * W / a.shape[1] * r.get("estira", 1.45 if v else 1.12)); sy = max(1., hh / (a.shape[0] * min(r["ancho"] * W / a.shape[1], hh / a.shape[0])))
        m = np.zeros((H, W), np.uint8); _pega(m, _cabe(r["texto"], n, r["ancho"] * W, hh, sy), r.get("x", .5) * W, y1 + (1 - e) * H * .5, 1 + .0011 * max(0, h - 6)); _prende(f, m, co._bgr(r["color"]), .72 + .5 * math.exp(-max(0, h - 4) / 3))
        if h < 3: co._golpe(f, h, 14, .9)
    co._acerca(f, g, i, g.get("dur", 72))
    if any(c <= i < c + d for c, d in _pide(g0, 0)) and _toca(R, _abs(g0, i, k, R)): cv2.bitwise_not(f, dst=f)


def _abs(g, i, k, R):
    """cuadro del video: los gráficos de un plano cuentan desde el plano; los de la raíz, desde el inicio"""
    raiz = R is None or any(x is g for x in R.e.get("gfx", [])); b = 0 if raiz else R.shots[k]["_start"]; return b + g.get("start", 0) + i


def ci_negativo(f, p, i, s, R):
    """en: cuadros del plano en que el cuadro entero se invierte; dur 1 (máx. 3)"""
    d = max(1, min(3, p.get("dur", 1))); return cv2.bitwise_not(f) if any(c <= i < c + d for c in p.get("en", [0])) and _toca(R, s["_start"] + i) else f


def ci_reticula(f, g, i, W, H, k, R): _reticula(f, co._p(g, W, H), i)


SHOTS = {}
GFX = {"ci_ciclo": ci_ciclo, "ci_reticula": ci_reticula}
POST = {"ci_negativo": ci_negativo}
TRANS = {}
