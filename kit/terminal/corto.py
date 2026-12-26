#!/usr/bin/env python3
"""CORTO NEÓN: de una voz y su palabras.json a un corto terminado (letra neón, recorte, ráfagas, monitores, cifras, cierre, música y efectos).

    from corto import *
    v = Corto("mi_corto", voz="voz.flac", palabras="palabras.json", lib="clips", golpe="veintiún segundos")
    v.recorta(0, "veintiún", [(0, "persona.mp4", .5)], [("CONTRASEÑA", "contraseña")])
    v.cifra("veintiún", "Ocho letras", 0, 21, pie="SEGUNDOS", clip="focos.mp4")
    v.cierre("¿Ya cambiaste", "Sígueme", [("s", "¿ya cambiaste"), ("N", "la tuya?")]); v.main()

    python3 mi_corto.py edl | hoja f.jpg [cada] | finales f.jpg | cuadros f.jpg 1.2 3.4 | audio | (nada) = mi_corto/mi_corto.mp4
    python3 mi_corto.py 16:9 …      lo mismo en horizontal, con su propia composición → mi_corto_169/

Los tiempos aceptan segundos de la pieza o una frase dicha: la escena entra cuando la voz la dice.
La marca sale de marca.json, junto a tu guion de escenas: {"marca", "cuenta", "acento", "luz", "gris", "campo", "seguir", "firma"}."""
import sys, os, re, json, subprocess, math
_aqui = os.path.dirname(os.path.abspath(sys.argv[0] or ".")); _f = os.environ.get("MARCA_JSON") or os.path.join(_aqui, "marca.json"); CFG = json.load(open(_f, encoding="utf-8")) if os.path.exists(_f) else {}
H169 = "16:9" in sys.argv or os.environ.get("FORMATO") == "16:9"; sys.argv = [a for a in sys.argv if a not in ("16:9", "9:16")]
# el lienzo, la marca y los colores se fijan ANTES de que las escenas los copien
import rutas
if H169: rutas.ROOT += "/h"; [os.makedirs(f"{rutas.ROOT}/{d}", exist_ok=True) for d in ("mk", "cine")]
import cine; _rgb = lambda h: tuple(int(h.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4))
if H169: cine.W, cine.H = 1920, 1080
for k_, n_ in (("acento", "NA"), ("luz", "HU"), ("gris", "GR")):
    if CFG.get(k_): setattr(cine, n_, _rgb(CFG[k_]))
cine.C.fila.__defaults__ = tuple(cine.W / 2 if d == 540 else d for d in cine.C.fila.__defaults__)      # el centro del renglón quedó fijado al ancho vertical
cine.MARCA = CFG.get("marca", cine.MARCA); ACENTO = "#%02x%02x%02x" % cine.NA
import trazo; trazo.NA = cine.NA
from terminal import *
import terminal, pieza, foley, numpy as np, sonido as syn, corto_escenas as ce, corto_musica
from corto_escenas import EST, COL, V
W, H = cine.W, cine.H; F = lambda t: int(round(t * FPS)); _db = lambda x: 10 ** (x / 20)
_t = pieza._t
TR_.update({"losetas": _t("tiles", 6), "bloques": _t("zi_bloques", 5), "latigo": _t("zi_latigo", 3), "quemado": _t("tg_quemado", 8, negativo=2), "fuga": _t("tg_fuga", 10, color=ACENTO), "iris": _t("tg_iris", 5, color=ACENTO), "persiana": _t("tg_persiana", 10), "radial": _t("tg_radial", 8), "tapa": _t("tg_tapa", 10), "temblor": _t("tg_temblor", 12), "rasgado": _t("tg_rasgado", 12)}); TR_["matrizn"] = pieza._t("ea_matriz", 11, color=ACENTO)
SON = {"losetas": ("whoosh", "ui"), "bloques": ("whoosh", "ui"), "latigo": ("whoosh",), "quemado": ("glitch", "whoosh_l"), "fuga": ("whoosh_l", "brillo"), "iris": ("swish", "obt"), "persiana": ("swish", "engrane"), "radial": ("whoosh", "tambor"), "tapa": ("obt", "whoosh"), "temblor": ("tambor", "glitch"), "rasgado": ("rasga", "swish"), "destello": ("hit",), "glitch": ("glitch",)}
WI, INV = ["white", "invert"], ["invert"]; LUZ = {"teal": 150, "night": 135, "amber": 150, "green": 140, "bw": 160, "none": 170}
MENOR = {"letra": 0, "ui": 1, "tecla": 1, "tic": 2, "interruptor": 2, "obt": 2, "swish": 3}
def _luz(src, inn, look):
    """ganancia para que un clip oscuro se vea en un teléfono: percentil 95 de la luz, ya con su look"""
    q = f"{rutas.ROOT}/luz.json"; M = json.load(open(q)) if os.path.exists(q) else {}; k = f"{src}|{inn}|{look}"
    if k not in M:
        import proedit; c = cv2.VideoCapture(src); p = []
        for j in (.1, .6, 1.1):
            c.set(cv2.CAP_PROP_POS_MSEC, (inn + j) * 1000); ok, f = c.read()
            if ok: p.append(float(np.percentile(cv2.cvtColor(proedit.grade(cv2.resize(f, (320, 240), interpolation=cv2.INTER_AREA), look), cv2.COLOR_BGR2GRAY), 95)))
        M[k] = round(sum(p) / len(p), 1) if p else 255; json.dump(M, open(q, "w"))
    return round(min(3., max(1., LUZ.get(look, 150) / max(M[k], 1))), 2)
def _entradas(o):
    """segundos en que entra cada palabra de los renglones de una escena"""
    if isinstance(o, (list, tuple)):
        if len(o) >= 2 and isinstance(o[0], str) and isinstance(o[1], float) and " " not in o[0]: return [o[1]]
        return [x for q in o for x in _entradas(q)]
    return []
class Corto(Term):
    def __init__(s, nombre, voz=None, palabras=None, lib=".", musica="propia", golpe=None, bpm=120, estilo=None, subtitulo=None, grandes=()):
        b = lambda p: p if not isinstance(p, str) or os.path.isabs(p) else os.path.join(_aqui, p); super().__init__(nombre + ("_169" if H169 else ""), b(palabras), b(voz), None, estilo)
        s.pista, s.lib, s.bpm, s.yb = musica if musica in ("propia", None) else b(musica), b(lib), bpm, subtitulo or (.62 if V else .80); s.grandes = {pieza._norm(w) for w in grandes}; s.golpe = 0. if golpe is None else s.t(golpe); s.secs = [(0., "gancho"), (s.snap(s.golpe), "lleno")] if s.golpe else [(0., "lleno")]; s.dest = []; s.vend = s.words[-1]["e"] if s.words else 0
    # ── tiempos ──
    def t(s, x, t0=0.): return s.words[s.busca(x, t0)]["s"] if isinstance(x, str) else float(x)
    def _ab(s, t, fin): a = s.t(t); return s.snap(a), s.snap(s.t(fin, a))
    def fila(s, frase, t, y, tam=104, nar="", col=None):
        """renglón de apoyo que entra palabra por palabra con la voz; `nar` va en el color de acento. Se encoge si no cabe"""
        n = {pieza._norm(x) for x in nar.split()}; return ([(w, u) + (({"col": col or cine.NA},) if pieza._norm(w) in n else ()) for w, u in s.W(frase, s.t(t))], y, int(min(tam, cine.cabe(frase, "sb", W * .84))))
    def _filas(s, L, t): return [s.fila(q[0], t, *q[1:]) if isinstance(q[0], str) else q for q in L]
    def _r(s, x, t): return s.R(x, t) if isinstance(x, str) else float(x)
    def sec(s, t, tipo): s.secs.append((s.snap(s.t(t)), tipo))
    # ── planos ──
    def u(s, i, inn=0):
        if isinstance(i, str) and not os.path.isabs(i): i = next((p for p in (os.path.join(s.lib, i), os.path.join(s.lib, i + ".mp4"), os.path.join(_aqui, i)) if os.path.exists(p)), i)
        return super().u(i, inn)
    def at(s, t, **k):
        """nunca dos destellos a menos de 2 s: el que sobra se vuelve corte seco. Un clip oscuro se aclara solo"""
        if k.get("accent"):
            if any(abs(t - q) < 2. for q in s.dest): k.pop("accent")
            else: s.dest.append(t); s.ev("hit", t, -2)
        n = next((n for n in TR_ if TR_[n] == k.get("tin") and k.get("tin")), None); [s.ev(q, s.snap(t), -1) for q in SON.get(n, ())]; super().at(t, **k)
    def tipo(s, t, fin, f, *a, **k):
        a_, b_ = s._ab(t, fin); super().tipo(a_, b_, f, *a, **k); [s.ev("letra", a_ + x) for x in _entradas(list(a) + list(k.values()))]
    def clip(s, t, i, inn=.5, look=TEAL, alt=(), paso=4, titulo=None, sub=True, zoom=(1.05, 1.16), hasta=None, **k):
        """toma con subtítulo de la voz. alt=[(clip, segundo, look)] la alterna cada `paso` cuadros con otras (hasta = dónde deja de alternar)"""
        t = s.snap(s.t(t)); T_ = [(i, inn, look)] + list(alt); src = [s.u(q[0]) for q in T_]; nom = titulo or (re.sub(r"[_\d]+", " ", os.path.basename(str(i))) if isinstance(i, str) else __import__("propios").L[i][0]); n = 1
        if alt: n = max(1, int((s.snap(s.t(hasta, t)) - t) * FPS) // paso)
        for j in range(n):
            (_, a, lk), p = T_[j % len(T_)], src[j % len(T_)]; ini = a + j * paso / FPS; z = [zoom[0] + (zoom[1] - zoom[0]) * j / n, zoom[0] + (zoom[1] - zoom[0]) * (j + 1) / n] if alt else list(zoom)
            s.at(t + j * paso / FPS, **s._tin(dict(src=p, look=lk, cam={"s": z}, sub=sub, luz=a, **{"in": ini}, **(k if j == 0 else {q: v for q, v in k.items() if q not in ("tin", "accent")})), k.pop("tin", None) if j == 0 else None, k.pop("accent", None) if j == 0 else None)); j and s.ev("obt", t + j * paso / FPS, -6)
        [s.ev(a, t + r, g - 2, dur=1.4) for a, r, g in foley.para(nom)]
    def rafaga(s, t, fin, ids, paso=5, looks=(NIGHT, TEAL, BW, AMBER), sub=True, inn=.6):
        """planos seguidos de `paso` cuadros; el último llega hasta `fin`"""
        a, b = s._ab(t, fin); n = min(len(ids), max(1, int((b - a) * FPS) // paso))
        for j, i in enumerate(ids[:n]): s.clip(a + j * paso / FPS, i, inn + (j % 3) * .7, looks[j % len(looks)], sub=sub, zoom=(1.08, 1.17)); s.ev(("obt", "ui", "engrane")[j % 3], a + j * paso / FPS, -4)
    def relampago(s, t, ids, paso=3):
        """tres clips de 3 cuadros justo ANTES de un golpe: de rápido a quieto"""
        b = s.snap(s.t(t)); s.rafaga(b - paso * len(ids) / FPS, b, ids, paso); s.ev("swish", b, -1)
    # ── letra ──
    def recorta(s, t, fin, segs, palabras, filas=(), borra=None, contorno=None, **k):
        """segs: [(frase|t, clip, segundo[, escala, dx, dy])] · palabras: [(TEXTO, frase|t[, y, fuente, alto, color])]"""
        a, b = s._ab(t, fin); dy, dx, es, yp, sy = (0, 0, .72, .385, .20) if V else (0, .23, .98, .74, .50); R = [(s._r(q[0], a), s.u(q[1]), q[2], *(tuple(q[3:]) + (es, dx, dy)[len(q) - 3:])) for q in segs]; P = [(q[0], s._r(q[1], a), *(tuple(q[2:]) + (yp, "anton", sy, "luz")[len(q) - 2:])) for q in palabras]; P = [(*q[:5], COL.get(q[5], q[5])) for q in P]; bo = None if borra is None else s._r(borra, a)
        s.tipo(a, b, ce.recorte, R, P, s._filas(filas, a), borra=bo, contorno=COL.get(contorno, contorno), **k); [s.suena(("glitch", a + q[0]), ("rasga", a + q[0], -4), ("swish", a + q[0] + .1)) for q in R]; [s.suena(("hit", a + q[1]), ("tambor", a + q[1], -3)) for q in P]
        if bo is not None: s.suena(("glitch_l", a + bo, 2, {"dur": .5}), ("sub", a + bo))
    def bloque(s, t, fin, filas, clip=None, golpe=None, **k):
        """filas: ("s", "frase dicha") o ("A", "TEXTO", frase|t); una lista de esas en un mismo renglón las mezcla. La letra elige la tipografía: ver EST en corto_escenas.py"""
        a, b = s._ab(t, fin); R = []
        for q in filas:
            R.append([])
            for e, tx, *r in (q if isinstance(q, list) else [q]):
                ws = [(tx, s._r(r[0], a))] if r else s.W(tx, a); R[-1] += [(*w, e) for w in ws]; f = EST[e][0]; s.ev({"anton": "hit", "pix": "teclado", "mono": "teclado", "serif": "tono", "wide": "tambor", "got": "tambor"}.get(f, "swish"), a + ws[0][1], -3, dur=.5 if f in ("pix", "mono") else None)
        g = None if golpe is None else s._r(golpe, a)
        if g is not None: s.suena(("hit", a + g, 2), ("sub", a + g))
        s.tipo(a, b, ce.bloque, R, clip=s._cl(clip), golpe=g, **k)
    def _cl(s, c):
        """clip de fondo de una escena de letra: ruta, o (ruta, segundo, tono, ganancia)"""
        if not c: return None
        c = c if isinstance(c, (list, tuple)) else (c,); return (s.u(c[0]), *(tuple(c[1:]) + (.5, None, .5)[len(c) - 1:]))
    def cifra(s, t, fin, a_, b_, pie="", t0=0., d=.7, t_pie=None, filas=(), clip=None, nota=None, col=None, **k):
        """cuenta de a_ a b_ en d segundos y remata con `pie`. nota = (texto, frase|t): la fuente o el supuesto"""
        a, b = s._ab(t, fin); t0 = s._r(t0, a); t1 = t0 + d; tp = t1 if t_pie is None else s._r(t_pie, a); s.suena(("contador", a + t0, 1, {"dur": d}), ("hit", a + t1, 2), ("sub", a + t1), ("tambor", a + tp, -2)); s.tipo(a, b, ce.contador, a_, b_, t0, t1, pie, s._filas(filas, a), clip=s._cl(clip), t_pie=tp, col=COL.get(col, col), nota=nota and (nota[0], s._r(nota[1], a)), **k)
    def neon(s, t, fin, lineas, prende=0., filas=(), clip=None, traza=.45, **k): a, b = s._ab(t, fin); p = s._r(prende, a); s.suena(("trazo", a + p, 2, {"dur": traza}), ("neon", a + p + traza, 3), ("hit", a + p + traza, 1), ("energia", a + p, -2, {"dur": traza + .2})); s.tipo(a, b, ce.neon, lineas, p, s._filas(filas, a), clip=s._cl(clip), traza=traza, **k)
    def casillas(s, t, fin, clave, t0=0., d=.6, filas=(), tapa=None, nota=None, **k): a, b = s._ab(t, fin); t0 = s._r(t0, a); s.ev("teclado", a + t0, 2, dur=d + .1); s.ev("enter", a + t0 + d, 1); s.tipo(a, b, ce.casillas, clave, t0, d, s._filas(filas, a), tapa=None if tapa is None else s._r(tapa, a), nota=nota and (nota[0], s._r(nota[1], a)), **k)
    def combinaciones(s, t, fin, cifra, pie, t_cifra=0., t_pie=None, filas=(), **k): a, b = s._ab(t, fin); c = s._r(t_cifra, a); p = c if t_pie is None else s._r(t_pie, a); s.suena(("codigo_f", a, 2, {"dur": max(.5, c)}), ("whoosh_l", a + .2), ("hit", a + c, 1), ("sub", a + c), ("hit", a + p, 1)); s.tipo(a, b, ce.combinaciones, cifra, pie, c, p, s._filas(filas, a), **k)
    def ciclo(s, t, fin, frase, palabra, entra, rompe=None, **k): a, b = s._ab(t, fin); e = s._r(entra, a); r = None if rompe is None else s._r(rompe, a); [s.ev("ui", a + e + j * .125, -3) for j in range(int(((r or b - a) - e) * 8))]; r is not None and s.suena(("rasga", a + r, 1), ("mal", a + r)); s.tipo(a, b, ce.ciclo, s.W(frase, a) if frase else [], palabra, e, r, **k)
    def estira(s, t, fin, frase, palabra, entra, d=.7, **k): a, b = s._ab(t, fin); e = s._r(entra, a); s.suena(("sube", a + e, 0), ("riser", a + e + d, -3, {"dur": d}), ("hit", a + e + d, 2), ("subdrop", a + e + d)); s.tipo(a, b, ce.estira, s.W(frase, a) if frase else [], palabra, e, e + d, **k)
    # ── cierre ──
    def cierre(s, pregunta, sigue, filas, etiqueta="cuéntame", t_campo=None, campo=None, cuenta=None, tx=None, sub=None, clip=None, cola=.95):
        """pregunta → sígueme → firma. filas como en bloque(). Textos por omisión en marca.json"""
        a, b = s._ab(pregunta, sigue); s.sec(a, "cierre"); R = [(s.W(x, a), e) for e, x in filas]; tc = R[-1][0][0][1] + .05 if t_campo is None else s._r(t_campo, a); c = campo or CFG.get("campo", "mi respuesta es…"); s.tipo(a, b, ce.pregunta, etiqueta, R, tc, c, clip=s._cl(clip), accent=WI); s.suena(("teclado", a + tc + .2, 0, {"dur": min(.9, len(c) / 24)}), *[("hit" if EST[e][0] == "anton" else "swish", a + ws[0][1], -3) for ws, e in R])
        f = s.snap(max(s.vend + .12, b + .9)); s.tipo(b, f, ce.sigue, tx or CFG.get("sigue", "sígueme"), cuenta or CFG.get("cuenta", "@tucuenta"), tuple(CFG.get("seguir", ("seguir", "siguiendo"))), tin="iris"); s.suena(("neon", b + .1, 3), ("enter", b + .5, 2), ("aprobado", b + .54, 0))
        s.tipo(f, f + cola, ce.firma, None, CFG.get("firma", "") if sub is None else sub); s.suena(("teclado", f, 0, {"dur": .5}), ("tambor", f, -1), ("brillo", f + .3, -3)); s.fin(f + cola)
    # ── salida ──
    def edl(s):
        E = super().edl(); E.update(w=W, h=H, finish={"vignette": .42, "grain": .022, "bloom": .22, "soft": .3, "ca": .0014, "cap": .92, "contrast": 1.18, "saturation": 1.08}); f = 0; caps = []; fr_ = []
        for sh in E["shots"]:                                              # subtítulo: solo en tomas; 1 a 3 palabras, corte seco
            a, b = f, f + sh["dur"]; f = b
            if not sh.pop("sub", False): caps.append({"f": a, "t": ""}); fr_ = []; continue
            for w in s.words:
                x = F(w["s"])
                if a <= x < b:
                    g = pieza._norm(w["w"]) in s.grandes
                    if g or len(fr_) >= 3 or sum(map(len, fr_)) + len(w["w"]) > 16 or (fr_ and fr_[-1][-1] in ".?!:,"): fr_ = []
                    fr_.append(w["w"]); caps.append({"f": x, "t": " ".join(fr_).rstrip(".,:;"), "estilo": "grande" if g else "normal", "y": s.yb}); s.ev("letra", x / FPS); fr_ = [] if g else fr_
        E["gfx"] = [{"type": "pb_sub", "start": 0, "dur": f, "over_finish": True, "caps": caps, "size": .042 if V else .078}]; return E
    def _luces(s, E):
        """aclara los clips oscuros; va después de calcular los planos propios, para que el primer render salga igual que los demás"""
        for sh in E["shots"]:
            a, lk = sh.pop("luz", None), sh.get("look")
            if a is not None and lk in LUZ and os.path.exists(sh["src"]) and "gain" not in sh.get("fx", {}):
                g = _luz(sh["src"], a, lk)
                if g > 1.08: sh["fx"] = dict(sh.get("fx") or {}, gain=[g, g])
    def _eventos(s):
        """tope de 7 efectos por segundo; se callan primero los de detalle, y dos letras pegadas suenan una vez"""
        E = sorted(s.E, key=lambda e: e[1]); fijo = [e for e in E if e[0] not in MENOR]; T = [e[1] for e in fijo]; u = -9
        for e in sorted((e for e in E if e[0] in MENOR), key=lambda e: (-MENOR[e[0]], e[1])):
            if sum(abs(q - e[1]) < .5 for q in T) < 7 and all(abs(q - e[1]) > .06 for q in T): fijo.append(e); T.append(e[1])
        return sorted(fijo, key=lambda e: e[1])
    def mezcla(s, dur):
        SR = syn.SR; n = int(dur * SR); rms = lambda x: 20 * math.log10(math.sqrt(float((x ** 2).mean())) + 1e-9); V_ = np.zeros((n, 2), np.float32); hab = np.zeros(n, np.float32); suave = lambda g, d: np.convolve(g, np.ones(int(d * SR), np.float32) / int(d * SR), "same")
        if s.voz: v = syn.leer(s.voz)[:n]; V_[:len(v)] = v; hab = np.clip(suave((np.abs(V_).max(1) > .02).astype(np.float32), .3) * 4, 0, 1); V_ *= _db(-19 - rms(V_[hab > .5]))
        X = np.zeros((n, 2), np.float32); x = foley.mezcla(s._eventos(), dur)[:n]; X[:len(x)] = x; banda = lambda y: np.stack([syn._pasa(y[:, c].copy(), 300, 4000) for c in (0, 1)], 1); q = SR // 10; m = n // q; nivel = lambda y: np.sqrt((y[:m * q].reshape(m, q, 2) ** 2).mean((1, 2))) + 1e-9; vb = nivel(banda(V_)); activo = vb > _db(-36)
        def cede(y, margen, tope):
            """baja solo lo que choca con la voz (300–4000 Hz) hasta quedar `margen` dB abajo"""
            b = banda(y); g = np.where(activo, np.clip(margen - 20 * np.log10(vb / nivel(b)), 0, tope), 0); g = np.convolve(np.maximum(g, np.maximum(np.r_[g[1:], 0], np.r_[0, g[:-1]]) * .7), [.25, .5, .25], "same"); return y - b * (1 - _db(-np.interp(np.arange(n), (np.arange(m) + .5) * q, g)))[:, None].astype(np.float32)
        X = cede(X * (1 - .22 * hab[:, None]), 6, 8); M = np.zeros((n, 2), np.float32)
        if s.pista: M = corto_musica.pista(dur, s.golpe, s.secs, s.bpm)[:n] if s.pista == "propia" else syn.leer(s.pista, dur, True)[:n]; M = np.pad(M, ((0, n - len(M)), (0, 0))); M = cede(M * _db(-26 - rms(M)) * (1 - .4 * hab[:, None]), 12, 8)
        if s.voz: e = lambda y: round(float(np.median(20 * np.log10(vb[activo] / nivel(banda(y))[activo]))), 1); print(f"voz sobre la música: {e(M)} dB · sobre los efectos: {e(X)} dB (300–4000 Hz) · {len(s._eventos())} efectos, {len(s._eventos()) / dur:.1f} por segundo")
        return np.tanh((V_ + X + M) * 1.05) / 1.05
    def final(s, dur):
        """dos pasadas de sonoridad a −14 LUFS y techo comprobado sobre el archivo ya comprimido"""
        d = s.nombre; w = f"{d}/mezcla.wav"; syn.escribir_wav(w, s.mezcla(dur)); mide = lambda f, a: (lambda r: json.loads(r[r.rindex("{"):r.rindex("}") + 1]))(subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-i", f, "-af", a + "print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr); j = mide(w, "loudnorm=I=-14:TP=-1.5:LRA=11:"); g = -14 - float(j["input_i"])
        if not os.path.exists(f"{d}/mudo.mp4"): return print(f"{w}: solo la mezcla; todavía no hay video")
        tope = .78; out = f"{d}/{d}.mp4"
        for _ in range(7):
            subprocess.run(["ffmpeg", "-nostdin", "-y", "-v", "error", "-i", f"{d}/mudo.mp4", "-i", w, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", f"volume={g:.2f}dB,alimiter=limit={tope:.3f}:level=false:attack=1:release=60", "-ar", "48000", "-c:a", "aac", "-b:a", "224k", "-shortest", "-movflags", "+faststart", out], check=True); r = mide(out, "loudnorm=I=-14:"); i, p = float(r["input_i"]), float(r["input_tp"])
            if p <= -1.5 and abs(i + 14) < .4: break
            g += -14 - i; tope *= _db(min(0, -1.6 - p))
        print(f"listo: {out} · {i} LUFS · pico {p} dB")
    def main(s):
        a = sys.argv[1:] or [""]; os.makedirs(s.nombre, exist_ok=True); E = s.edl(); f = f"{s.nombre}/edl.json"; D = [x["dur"] for x in E["shots"]]; dur = sum(D) / FPS; print(f"{s.nombre}: {len(D)} planos · {dur:.2f} s · mediana {np.median(D):.0f} cuadros · el más largo {max(D) / FPS:.1f} s")
        if a[0] == "edl": k = 0; [print(f"  {k_ / FPS:6.2f}  {x['dur']:3d}  {os.path.basename(str(x.get('src', x.get('scene'))))}") for x, k_ in zip(E["shots"], np.cumsum([0] + D))]; return
        if a[0] == "audio": return s.final(dur)
        for i in s.faltan: import propios; propios.W, propios.H = W, H; print("calculando el plano propio", i, flush=True); propios.haz(i, propios.L[i][2])
        s._luces(E); g = open(f, "w"); json.dump(E, g, ensure_ascii=False, indent=1); g.close()
        cine.corre(int(os.environ.get("PROCESOS", 2))); run = lambda *c: subprocess.run([sys.executable, f"{KIT}/proedit.py", f, *c], check=True); C = np.cumsum([0] + D)
        if a[0] == "hoja": return run("--sheet", a[1], "--every", a[2] if len(a) > 2 else "12", "--escala", "0.4")
        if a[0] in ("finales", "cuadros"):                                  # finales: el último cuadro de cada escena dibujada, donde la letra ya creció
            Q = [int(C[j + 1]) - 2 for j, x in enumerate(E["shots"]) if "/cine/" in str(x.get("src"))] if a[0] == "finales" else [F(float(x)) for x in a[2:]]; P = [f"{s.nombre}/_{q}.png" for q in Q]; run(*[y for q, p in zip(Q, P) for y in ("--still", str(q), p)]); I = [cv2.resize(cv2.imread(p), (W // 3, H // 3), interpolation=cv2.INTER_AREA) for p in P]; [os.remove(p) for p in P]; c = 6 if V else 3; I += [I[0] * 0] * (-len(I) % c); cv2.imwrite(a[1], np.vstack([np.hstack(I[j:j + c]) for j in range(0, len(I), c)])); return
        run(f"{s.nombre}/mudo.mp4", "--crf", "18"); s.final(dur)
