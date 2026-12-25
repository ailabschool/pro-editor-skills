"""Escenas especiales «mma» del hipercorte editorial: lo que 13 videos de referencia hacen y la escena general no.

Todas aceptan las claves del plano que documenta mm_hipercorte_editorial (gi, gn, j, jn, tomas, textos, p) y además, en p:
  v        {…} valores que solo se usan en vertical
  cuadros  lista de tratamientos por cuadro al entrar ("", "neg", "blanco", "oscuro", "rojo", "solar"…); cola: igual, al salir
  trat     {"j": tratamiento} para un corte entero de la escena;  mapa/off: qué toma y desde qué cuadro usa cada corte (cortes de 1–2 cuadros de la misma toma)
Texto (bloque): modo bloque|uno|linea|karaoke|tecleo, x, y, an, tam, tams, est, ests, col, cols, sang, entra, rep, mezcla, parche, barra."""
import cv2, json, math, os, random, numpy as np
from PIL import ImageFont
PE = globals().get("PE")
_g = PE.PLUGIN_SHOTS["mm_metraje"].__globals__          # utilería de la escena general (se carga antes: orden alfabético)
for _k, _v in _g.items():
    if not _k.startswith("__") and _k not in ("PE", "SHOTS", "TRANS", "HERE", "_C", "cache"): globals()[_k] = _v
HERE = os.path.dirname(os.path.abspath(__file__)); FD = os.path.join(os.path.dirname(HERE), "fonts"); REC = os.path.join(os.path.dirname(HERE), "recursos", "mm")
_K, _KB = {}, [0]
def _peso(v): return v.nbytes if hasattr(v, "nbytes") else sum(map(_peso, v)) if isinstance(v, (list, tuple)) else 64
def cache(k, fn):
    """Memoria propia de lo quieto, con tope de 320 MB: al llenarse sale lo más viejo."""
    if k not in _K:
        v = fn(); n = _peso(v)
        while _K and _KB[0]+n > 320e6: _KB[0] -= _peso(_K.pop(next(iter(_K))))
        _K[k] = v; _KB[0] += n
    return _K[k]

# ───────── letra y bloque de texto ─────────
def letra(R, txt, px, col="#ffffff", est="sans", sombra=0., brillo=0., bcol=None):
    """Como T, con tres voces más: cursiva (serif itálica), alta (condensada estirada y espaciada) y bodoni."""
    px = max(8, int(px)); arch = {"cursiva": "InstrumentSerif-Italic.ttf", "alta": os.path.join("ce", "Anton-Regular.ttf"), "bodoni": "BodoniModa-var.ttf", "manual": "GochiHand-Regular.ttf"}.get(est)
    if not arch: return T(R, txt, px, col, est if est in TRK else "sans", sombra, brillo, bcol)
    key = "mma:"+est
    if (key, px) not in PE._font_cache: PE._font_cache[(key, px)] = ImageFont.truetype(os.path.join(FD, arch), px)
    r = PE.text_rgba(str(txt), px, key, col, {"cursiva": -.035, "alta": .42, "bodoni": -.03, "manual": 0}[est], sombra, brillo, bcol)
    return cv2.resize(r, (int(r.shape[1]*.72), int(r.shape[0]*1.12)), interpolation=cv2.INTER_AREA) if est == "alta" else r
def _lis(v, a, d): return (v[min(a, len(v)-1)] if isinstance(v, (list, tuple)) and v else v) if v not in (None, []) else d
_MT = ("uno", "linea", "karaoke", "tecleo", "bloque")
def _mo(p): return p.get("tmodo") or (p["modo"] if p.get("modo") in _MT else "bloque")          # el modo del texto; muchas escenas usan p.modo para otra cosa
def maqueta(R, X, p, col):
    """Coloca cada palabra del bloque una sola vez: [(imagen, x izquierda, y, renglón)], ya ajustado al ancho y al área segura."""
    W, H = R.W, R.H; U = PE.corto(W, H); V = PE.fmt(W, H) == "v"; key = ("mq", W, H, json.dumps([X, {k: v for k, v in p.items() if k in ("x", "y", "an", "tam", "tams", "est", "ests", "col", "cols", "sang", "inter", "modo", "tmodo", "ancho", "maxw", "brillo", "sombra")}], sort_keys=True), col, mm(R)["fuente"])
    def mk():
        modo = _mo(p); tam = p.get("tam", .1); maxw = W*(min(.9, p.get("maxw", .86)) if V else p.get("maxw", .92)); clara = col.lower() not in ("#141416", "#17171a", "#111111"); L = []
        def im(w, px, a):
            e = _lis(p.get("ests") or p.get("est"), a, "sans"); cu = len(w) > 2 and w[0] == "*"; w, e, px = (w.replace("*", ""), "cursiva", px*1.12) if cu else (w, e, px); c = _lis(p.get("cols") or p.get("col"), a, col); return letra(R, w, px, c, e, p.get("sombra", .04 if clara and c.lower() == "#ffffff" else 0), p.get("brillo", 0))
        def esp(px, a): return px*{"mono": .5, "alta": .5, "cursiva": .2}.get(_lis(p.get("ests") or p.get("est"), a, "sans"), .2)
        if modo == "linea":
            ws = list(X) if p.get("juntas") else " ".join(X).split(); px = U*tam*(1.3 if V and not p.get("juntas") else 1); I = [im(w, px, 0) for w in ws]; tot = sum(i.shape[1] for i in I); an = W*p.get("ancho", .5)
            filas = [list(range(len(ws)))] if tot+px*.4*len(ws) < W*.86 else [list(range((len(ws)+1)//2)), list(range((len(ws)+1)//2, len(ws)))]; out_ = []
            for a, fi in enumerate(filas):
                tw = sum(I[b].shape[1] for b in fi); h = max(px*.5, (max(an, 0)-tw)/max(1, len(fi)-1)) if len(fi) > 1 else 0; h = min(h, max(px*.3, (W*.86-tw)/max(1, len(fi)-1))) if len(fi) > 1 else 0; x = W*p.get("x", .5)-(tw+h*(len(fi)-1))/2
                k_ = 1.
                for b in fi: out_.append((I[b], x, H*p.get("y", .5)+(a-(len(filas)-1)/2)*px*1.3, a)); x += I[b].shape[1]+h
            return out_
        for a, l in enumerate(X):
            px = U*tam*_lis(p.get("tams"), a, 1.); I = [im(w, px, a) for w in l.split()] or [im(" ", px, a)]; pad = 2*int(max(p.get("sombra", .04 if clara and (_lis(p.get("cols") or p.get("col"), a, col) or "").lower() == "#ffffff" else 0), p.get("brillo", 0))*px*3)+9; e = esp(px, a); L.append([I, px, sum(i.shape[1]-pad for i in I)+e*(len(I)-1), e, pad])
        an = p.get("an", "c"); sg = [_lis(p.get("sang"), a, 0)*L[a][1] if isinstance(p.get("sang"), list) else 0 for a in range(len(L))]; ancho_ = max(l[2]+abs(z) for l, z in zip(L, sg)); ren = [l[1]*p.get("inter", .86)*(1.3 if _lis(p.get("ests") or p.get("est"), a, "sans") == "alta" else 1) for a, l in enumerate(L)]; alto_ = sum(ren); k = min(1., maxw/max(1, ancho_), H*.62/max(1, alto_))
        if modo == "uno": k = 1.
        out_ = []; y = H*p.get("y", .5)-(0 if modo == "uno" else alto_*k/2); x0 = W*p.get("x", .5); m0, m1 = (.07, .93) if V else (.035, .965)
        if an != "c" and modo != "uno": x0 = min(max(x0, W*m0+(ancho_*k if an == "r" else 0)), W*m1-(ancho_*k if an == "l" else 0))
        elif modo != "uno": x0 = min(max(x0, W*m0+ancho_*k/2), W*m1-ancho_*k/2) if ancho_*k < W*(m1-m0) else W/2
        for a, (I, px, w, e, pad) in enumerate(L):
            q = k if modo != "uno" else min(1., maxw/max(1, w)); h = ren[a]*q; x = (x0-w*q/2 if an == "c" else x0-w*q if an == "r" else x0)+sg[a]*q; x = min(max(x, W*m0), W*m1-w*q) if w*q <= W*(m1-m0) else W/2-w*q/2 if an == "c" else x; yy = y if modo == "uno" else y+h/2
            for i in I:
                r = cv2.resize(i, None, fx=q, fy=q, interpolation=cv2.INTER_AREA) if q < .995 else i; out_.append((r, x-pad/2*q, yy, a)); x += (i.shape[1]-pad+e)*q
            if modo != "uno": y += h
        return out_
    return cache(key, mk)
def bloque(R, f, X, p, g, n, col="#ffffff"):
    """Escribe el texto de la escena según p y devuelve el cuadro (ver lista de ajustes en la cabecera)."""
    if not X or not any(X): return f
    W, H = R.W, R.H; U = PE.corto(W, H); modo = _mo(p); t0 = int(p.get("t0", 0)*n); g -= t0; n = max(1, n-t0)      # lo que falta de la escena: así alcanzan a entrar todos los renglones
    if g < 0: return f
    if isinstance(p.get("cambia"), list):          # varios bloques que se reemplazan: cuántos renglones trae cada uno
        c = p["cambia"]; tt = p.get("tiempos") or [b/len(c) for b in range(len(c))]; b = max(0, sum(1 for t in tt if g >= t*n)-1); a = sum(c[:b]); X = X[a:a+c[b]]; g -= int(tt[b]*n); n = int(((tt+[1])[b+1]-tt[b])*n); p = {**p, **{k: p[k][a:a+c[b]] for k in ("tams", "ests", "cols", "sang") if isinstance(p.get(k), list) and len(p[k]) == sum(c)}}
    if modo == "tecleo":
        a = min(len(X)-1, int(max(0, g)/max(1, n)*len(X))); d = n/len(X); l = X[a]; v = min(len(l), int((g-a*d+1)*p.get("vel", max(1., len(l)/(d*.6))))); px = U*p.get("tam", .06); est = p.get("est", "sans"); full = letra(R, l, px, p.get("col", col), est); maxw = W*.86; px *= min(1, maxw/full.shape[1]); w = min(full.shape[1], maxw); cu = p.get("cursor", "_") if (v < len(l) or g//6 % 2) else ""
        pega(f, letra(R, l[:v]+cu, px, p.get("col", col), est, brillo=p.get("brillo", 0)), W*p.get("x", .5)-(w/2 if p.get("an", "c") == "c" else 0), H*p.get("y", .5), an="l"); return f
    I = maqueta(R, X, p, col); 
    if modo == "karaoke":
        ws = " ".join(X).split(); I = maqueta(R, renglones_txt(R, ws, U*p.get("tam", .045), W*.86), {**p, "tmodo": "bloque", "inter": 1.2}, "#c2c1c4"); N = maqueta(R, renglones_txt(R, ws, U*p.get("tam", .045), W*.86), {**p, "tmodo": "bloque", "inter": 1.2}, col); a = min(len(I)-1, int(g/max(1, n)*len(I)))
        for b, (r, x, y, _) in enumerate(I): pega(f, N[b][0] if b == a else r, x, y, an="l")
        return f
    if modo == "uno": a = min(len(X)-1, int(g/max(1, n)*len(X))); sel = [z for z in I if z[3] == a]; g = g-int(a*n/len(X)); d = n/len(X)
    else: sel, d = I, n
    N = max(1, len(sel)); rep = p.get("rep", .55); mz = p.get("mezcla"); c = np.zeros_like(f) if mz in ("diferencia", "suma") else f; ent = p.get("entra", "desenfoque"); parche = None; ult = -1; tz = 1+p.get("crece", 0)*g/max(1, n)
    for b, (r, x, y, a) in enumerate(sel):
        t = p["t"][a]*n if isinstance(p.get("t"), list) and a < len(p["t"]) else rep*d*b/N; e = g-int(t)
        if e < 0: continue
        if e < 4 and p.get("parche"): parche = (y, r.shape[0], e)
        ult = a; al = 1.; esc_ = tz
        if tz != 1: x = W/2+(x-W/2)*tz; y = H/2+(y-H/2)*tz
        if ent == "desenfoque" and e < 3: q = (.13, .06, .025)[e]*r.shape[0]; al = (.5, .8, .95)[e]; r = borra(r, q)
        elif ent == "zoom" and e < 6: esc_ *= 1+.5*(1-expo((e+1)/6)); x -= r.shape[1]*(esc_-tz)/2; al = min(1, .4+.2*e)
        elif ent == "gris": al = min(1, .35+.12*e)
        elif ent == "vuela" and e < 8: q = 1-expo((e+1)/8); x += (b-N/2+.5)*W*.2*q; y += math.sin(b*2.1)*H*.4*q; r = gira(r, 90*q*(1 if b % 2 else -1)); al = 1-.3*q
        if p.get("barra") is not None and a in ([p["barra"]] if isinstance(p["barra"], int) else p["barra"]) and b == min(k for k, z in enumerate(sel) if z[3] == a): caja(c, sel, a, p.get("bcol", "#f3f1ec"), expo((e+1)/6))
        pega(c, r, x, y, al*p.get("alfa", 1), esc_, an="l")
    if mz == "diferencia": f = cv2.absdiff(f, c)
    elif mz == "suma": f = cv2.add(f, c)
    if parche and parche[2] < 3: y, h, e = parche; w = W*(.55 if p.get("parche") is True else p["parche"]); x0 = int(W*(.5+(.12, -.1, .05)[e])-w/2); y0 = int(y-h*.42); f[max(0, y0):y0+int(h*.84), max(0, x0):x0+int(w)] = 255-f[max(0, y0):y0+int(h*.84), max(0, x0):x0+int(w)]
    return f
def renglones_txt(R, ws, px, maxw): return [" ".join(a) for a in renglones(R, " ".join(ws), px, "sans", maxw)]
def caja(f, sel, a, col, e):
    z = [q for q in sel if q[3] == a]; x0 = min(q[1] for q in z); x1 = max(q[1]+q[0].shape[1] for q in z); y = z[0][2]; h = z[0][0].shape[0]; m = h*.16; cv2.rectangle(f, (int(x0-m), int(y-h*.42)), (int(x0-m+(x1-x0+2*m)*e), int(y+h*.42)), hx(col), -1)
def borra(r, s):
    if s < .7: return r
    k = 3*int(s)+2; r = cv2.copyMakeBorder(r, k, k, k, k, cv2.BORDER_CONSTANT); a = r[..., 3:4].astype(np.float32)/255; q = np.dstack([r[..., :3]*a, r[..., 3].astype(np.float32)]); q = cv2.GaussianBlur(q, (0, 0), s); r = np.dstack([np.clip(q[..., :3]/np.maximum(q[..., 3:4]/255, .004), 0, 255), q[..., 3]]).astype(np.uint8); return r[:, k:-k]
def gira(r, an):
    h, w = r.shape[:2]; d = int(math.hypot(h, w))+2; M = cv2.getRotationMatrix2D((w/2, h/2), an, 1); M[0, 2] += (d-w)/2; M[1, 2] += (d-h)/2; return cv2.warpAffine(r, M, (d, d))

# ───────── tratamientos y toma de base ─────────
def trata(R, f, t):
    """Tratamiento de un cuadro entero por nombre."""
    if not t: return f
    H, W = f.shape[:2]
    if t == "neg": return 255-f
    if t == "negduro": return 255-cv2.convertScaleAbs(cv2.cvtColor(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR), alpha=1.7, beta=-40)
    if t == "oscuro": return cv2.convertScaleAbs(f, alpha=.1)
    if t == "sombra": return cv2.convertScaleAbs(f, alpha=.35)
    if t == "quemado": return cv2.convertScaleAbs(f, alpha=1.9, beta=55)
    if t == "blanco": return np.full_like(f, 250)
    if t == "negro": return np.zeros_like(f)
    if t == "rojo": return np.full_like(f, hx(mm(R)["acento"]))
    if t == "bn": return cv2.merge([cv2.convertScaleAbs(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), alpha=1.12, beta=-8)]*3)
    if t == "duro": return cv2.merge([cv2.convertScaleAbs(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), alpha=2.3, beta=-110)]*3)
    if t == "umbral": return cv2.merge([cv2.threshold(cv2.GaussianBlur(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), (0, 0), 1.5), 118, 255, cv2.THRESH_BINARY)[1]]*3)
    if t == "trama": return PE.grade(trama(f), {"stops": [(0, "#0c1622"), (1, "#c9d3dc")], "mix": 1})
    if t == "bordes": e = cv2.morphologyEx(cv2.GaussianBlur(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), (0, 0), 1.2), cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)); return cv2.merge([cv2.convertScaleAbs(e, alpha=5, beta=-25)]*3)
    if t == "pixel": z = max(4, W//42); return cv2.resize(cv2.resize(f, (z, max(3, z*H//W)), interpolation=cv2.INTER_AREA), (W, H), interpolation=cv2.INTER_NEAREST)
    if t == "solar":
        q = cv2.convertScaleAbs(f, alpha=2.4, beta=-20); d = max(3, W//110); b, g, r = cv2.split(q); M = lambda x: np.float32([[1, 0, x], [0, 1, 0]]); o = cv2.merge([cv2.warpAffine(b, M(-d), (W, H), borderMode=cv2.BORDER_REPLICATE), g, cv2.warpAffine(r, M(d), (W, H), borderMode=cv2.BORDER_REPLICATE)]); hsv = cv2.cvtColor(o, cv2.COLOR_BGR2HSV); hsv[..., 1] = cv2.convertScaleAbs(hsv[..., 1], alpha=1.9); return cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)
    if t == "rgb": return PE.rgb_split(f, W*.012)
    if t == "vhs": return vhs(f, 3)
    if t.startswith("#"): return PE.grade(f, {"stops": [(0, "#050507"), (.6, t), (1, "#f6f4f0")], "mix": .85})
    return f
def vhs(f, g):
    H, W = f.shape[:2]; f = PE.rgb_split(cv2.GaussianBlur(f, (0, 0), .8), W*.0035); f[::3] = cv2.convertScaleAbs(f[::3], alpha=.72); y = int((g*H*.021) % H); f[y:y+H//40] = cv2.convertScaleAbs(np.roll(f[y:y+H//40], W//60, 1), alpha=1.2, beta=12); return f
def duotono(f, d): return PE.grade(f, {"stops": [(0, d[0]), (1, d[-1])] if len(d) < 3 else [(0, d[0]), (.5, d[1]), (1, d[2])], "mix": 1})
def con(fn):
    """Envoltura común: valores de vertical, escena con cortes cortos y tratamientos por cuadro."""
    def h(R, s, i, k):
        p = s.get("p") or {}; V = PE.fmt(R.W, R.H) == "v"
        if V and isinstance(p.get("v"), dict): p = {**p, **p["v"]}; s = {**s, "p": p}
        if p.get("clip") and s.get("tomas") and s["tomas"][0]:          # material dirigido: [archivo, foco] ocupa el lugar de la primera toma (con su mate si existe)
            c0, fo = p["clip"]; d_ = os.path.dirname(s["tomas"][0]["src"]); r_ = os.path.join(d_, c0); mt = os.path.splitext(r_)[0]+"_matte.mp4"; t0 = s["tomas"][0]
            if cache(("hay", r_), lambda: os.path.exists(r_)): s = {**s, "tomas": [{"src": r_, "in": p.get("clip_in", .3), "foco": fo, **({"mate": mt} if cache(("hay", mt), lambda: os.path.exists(mt)) else {}), **({"look": t0["look"]} if t0.get("look") else {})}]+s["tomas"][1:]}
        f = fn(R, s, i, k); g = s.get("gi", 0)+i; n = s.get("gn", s["dur"]); c, z = p.get("cuadros") or [], p.get("cola") or []
        if p.get("bandas"): b = int(R.H*(p["bandas"] if p["bandas"] is not True else .06)); f[:b] = 0; f[R.H-b:] = 0
        t = (p.get("trat") or {}).get(str(s.get("j", 0))) if isinstance(p.get("trat"), dict) else None
        if t: f = trata(R, f, t)
        if g < len(c): f = trata(R, f, c[g])
        elif g >= n-len(z): f = trata(R, f, z[min(len(z)-1, g-(n-len(z)))]) if z else f
        return f
    h.__doc__ = fn.__doc__; return h
def grupo(s, i, p):
    """(índice de toma, cuadros que lleva esa toma, cuadros totales): junta los cortes de 1–2 cuadros que son la misma toma."""
    j = s.get("j", 0); mp = p.get("mapa")
    if not mp: return j, i, s["dur"]
    return mp[min(j, len(mp)-1)], i+p["off"][min(j, len(mp)-1)], p["lar"][min(j, len(mp)-1)]
def lente(p, q, s=None, i=0):
    """Cámara escrita en p.cam {"z":[a,b],"x":[..],"y":[..],"rz":[..],"ease"} o la medida del plano."""
    c = p.get("cam")
    if c:
        e = {"io": io, "out": out, "expo": expo}.get(c.get("ease"), cl)(q); v = lambda k, d: (lambda a: a if not isinstance(a, list) else a[0]+(a[-1]-a[0])*e)(c.get(k, d)); return v("z", 1.03), v("x", 0), v("y", 0), v("rz", 0)
    return camara(s, i) if s else (1.02+.04*q, 0, 0, 0)
def ojos(R, m, ancho_=2.1):
    """(x, y, zoom) para encuadrar los ojos: se deducen del mate (tope de la cabeza y su ancho); sin mate, del foco."""
    def mk():
        im = R.source(m["src"]).frame(m.get("in", .4)); h, w = im.shape[:2]
        if m.get("mate"):
            a = R.source(m["mate"]).frame(m.get("in", .4))[..., 0]; a = cv2.resize(a, (w, h)) > 140; ys = np.where(a.sum(1) > w*.02)[0]
            if len(ys): t = ys[0]; an = [a[min(h-1, t+int(h*z))] for z in (.1, .14, .18)]; hw = float(np.median([b.sum() for b in an])); xs = np.where(an[1])[0]; cx = (xs[0]+xs[-1])/2/w if len(xs) else .5; hw = min(max(hw, w*.1), w*.34); return cx, min(.8, (t+.74*hw)/h), w/(ancho_*hw)
        fx, fy = m.get("foco", (.5, .4)); return fx, max(.1, fy-.05), 2.
    return cache(("ojosde", m["src"], m.get("in", 0)), mk)
def vista(R, s, i, p, W=None, H=None):
    """La toma (o el fondo) de la escena a W×H, con cámara, color de la referencia y tratamientos fijos."""
    W, H = W or R.W, H or R.H; M = s.get("tomas") or [None]; fo = p.get("fondo", "toma"); g = s.get("gi", 0)+i; n = max(1, s.get("gn", s["dur"]))
    if fo not in ("toma", "borroso") or not M[0]: return liso(R, fo, g/n, W, H)
    a, t, d = grupo(s, i, p); m = M[a % len(M)]; lk = p.get("looks"); m = {**m, "look": lk[a % len(lk)]} if lk and lk[a % len(lk)] else m; z, dx, dy, rz = lente(p, (g/n if p.get("cam") and not p.get("cam", {}).get("corte") else t/max(1, d-1)), None if p.get("mapa") else s, i)
    if p.get("cam_j"):          # un encuadre [zoom, x, y] por corte de la misma foto; al cambiar, látigo de 4 cuadros
        J = p["cam_j"]; A, Z = J[max(0, a-1) % len(J)], J[a % len(J)]; e = expo((t+1)/5) if p.get("latigo") and a else 1; z, dx, dy = (A[b]+(Z[b]-A[b])*e for b in range(3)); dx, dy, z = dx*(1+.06*t/max(1, d)), dy, z*(1+.04*t/max(1, d)); f = toma(R, m, .3, W, H, z, dx, dy); return PE.dir_blur(f, W*.3*(1-e)) if e < .96 else f
    if p.get("ojos"): o = ojos(R, m); f = toma(R, {**m, "foco": o[:2]}, t/R.fps, W, H, z*o[2]*p["ojos"], dx, dy, rz)
    else: f = toma(R, m, t/R.fps, W, H, z*(1.06 if rz else 1), dx, dy, rz)
    if p.get("bn"): f = trata(R, f, "bn")
    if p.get("duo"): f = duotono(f, p["duo"])
    if p.get("vhs"): f = vhs(f, g)
    if p.get("apaga"): f = cv2.convertScaleAbs(f, alpha=1-(1-p["apaga"][1])*cl((g/n-p["apaga"][0])/(1-p["apaga"][0])))
    if p.get("alfa_toma"): f = cv2.convertScaleAbs(f, alpha=p["alfa_toma"])
    return f
def liso(R, c, q, W, H):
    """Fondos sin toma: papel, negro, rojo, gris con haz de luz, fieltro."""
    if c == "haz":
        def mk():
            yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); return yy/H, xx/W
        yy, xx = cache(("hazm", W, H), mk); d = xx-.25-.5*yy+.05*math.sin(q*2); a = np.exp(-(d/(.2+.16*yy))**4); f = 160+88*a; return cv2.merge([np.clip(f+2, 0, 255).astype(np.uint8), np.clip(f, 0, 255).astype(np.uint8), np.clip(f+1, 0, 255).astype(np.uint8)])
    if c in ("toma", "borroso"): c = "negro"
    return fondo(R, c, None, 0, W, H)

# ───────── texto sobre toma: la escena más usada ─────────
def texto(R, s, i, k):
    """Toma o fondo liso + bloque de texto medido (sitio, tamaño, letra, reparto, diferencia, parche negativo, karaoke, tecleo, detrás de la persona) que no se mueve en los cortes. p.velo oscurece; p.recuadro encoge la toma."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i); rc = p.get("recuadro")
    if rc:
        e = expo((g+1)/8) if rc.get("entra", True) else 1; bg = p.get("marco", "negro"); f = cv2.convertScaleAbs(desenfoca(trata(R, vista(R, s, i, {**p, "cam": {"z": 1.7}}), "bn"), U*.05), alpha=.9, beta=30) if bg == "borroso" else liso(R, bg, q, W, H); z = lente({"cam": {"z": rc.get("z", [.96, 1.02])}}, q)[0]; w = W*rc.get("w", .55); h = H*rc.get("h", .55)
        if V: w, h = W*rc.get("vw", .88), H*rc.get("vh", .4)
        if rc.get("ar"): w = min(w, W*.92); h = w/rc["ar"]; 
        if h > H*.9: w *= H*.9/h; h = H*.9
        im = vista(R, s, i, p, int(w), int(h)); c = redonda(im, U*rc.get("r", 0)) if rc.get("r") else tarjeta(im, int(U*rc.get("borde", 0)), rz=rc.get("rz", 0)*(1-.4*q), sombra=claro(f)); pega(f, c, W*rc.get("x", .5), H*rc.get("y", .5 if not V else .45), min(1, .3+e), z*(.9+.1*e))
    else: f = vista(R, s, i, p)
    if p.get("velo"): f = cv2.convertScaleAbs(f, alpha=1-p["velo"])
    osc = p.get("osc", not claro(f) if p.get("fondo", "toma") != "toma" or rc and rc.get("texto") == "fuera" else True); col = p.get("tinta") or ("#ffffff" if osc else "#141416")
    if p.get("trazo") and X: trazo(R, f, p["trazo"], cl(g/max(6, n*.6)), W*p.get("x", .5), H*p.get("y", .5), U*p.get("ttam", .34))
    if p.get("fondo", "toma") == "toma" and X and col == "#ffffff" and not p.get("mezcla") and not rc:      # sobre toma clara, baja la luz lo justo para que el blanco se lea
        l = float(f[int(H*.3):int(H*.7):9, int(W*.15):int(W*.85):9].mean()); f = cv2.convertScaleAbs(f, alpha=1-.5*cl((l-120)/110)) if l > 120 else f
    d = next((m for m in M if m and m.get("mate")), None) if p.get("detras") else None
    if d:
        a = mate(R, d, i/R.fps if not p.get("mapa") else 0, *([W, H]), *lente(p, q, s, i)) if grupo(s, i, p)[0] % len(M) == M.index(d) else None; f0 = f.copy() if a is not None else None; f = bloque(R, cv2.convertScaleAbs(f, alpha=.86), X, p, g, n, col); return mezcla(f, f0, a) if a is not None else f
    return bloque(R, f, X, p, g, n, col)
def redonda(im, r):
    h, w = im.shape[:2]; r = int(max(2, min(r, h/2, w/2)))
    def mk():
        a = np.zeros((h, w), np.uint8); cv2.rectangle(a, (r, 0), (w-r-1, h-1), 255, -1); cv2.rectangle(a, (0, r), (w-1, h-r-1), 255, -1)
        for c in ((r, r), (w-r-1, r), (r, h-r-1), (w-r-1, h-r-1)): cv2.circle(a, c, r, 255, -1, cv2.LINE_AA)
        return a
    return np.dstack([im, cache(("red", h, w, r), mk)])
def trazo(R, f, cual, e, x, y, d):
    """Dibujo de línea blanca fina que se traza solo detrás de la palabra: isla, engrane, resorte, carátula, gema."""
    t = np.linspace(0, 2*math.pi, 200); c = str(cual).lower(); L = []
    if "engr" in c: r = 1+.13*np.sign(np.sin(t*12)); L = [np.stack([np.cos(t)*r, np.sin(t)*r], 1), np.stack([np.cos(t)*.42, np.sin(t)*.42], 1)]
    elif "resor" in c: u = np.linspace(0, 11*math.pi, 420); r = .15+.85*u/u[-1]; L = [np.stack([np.cos(u)*r, np.sin(u)*r], 1)]
    elif "car" in c: L = [np.stack([np.cos(t), np.sin(t)], 1), np.stack([np.cos(t)*.9, np.sin(t)*.9], 1)]+[np.array([[math.cos(a)*.74, math.sin(a)*.74], [math.cos(a)*.86, math.sin(a)*.86]]) for a in t[::17]]+[np.array([[0, 0], [.3, -.42]]), np.array([[0, 0], [-.62, -.2]])]
    elif "gema" in c: P = lambda *a: np.array(a, float); L = [P((-1, -.35), (-.55, -.8), (.55, -.8), (1, -.35), (0, 1), (-1, -.35)), P((-1, -.35), (1, -.35)), P((-.55, -.8), (-.35, -.35), (0, 1), (.35, -.35), (.55, -.8)), P((-.35, -.35), (0, -.8), (.35, -.35))]
    else: r = 1+.16*np.sin(3*t+1)+.1*np.sin(7*t)+.05*np.sin(13*t+2); L = [np.stack([np.cos(t)*r*1.75, np.sin(t)*r*.62], 1)]
    for l in L: a = max(2, int(len(l)*e)); cv2.polylines(f, [(l[:a]*d/2+[x, y]).astype(np.int32)], False, (240, 240, 240), max(1, int(d*.008)), cv2.LINE_AA)

# ───────── transiciones ─────────
def t_neg3(A, B, i, n, p, seed): return 255-A if i == 0 else B if i == 1 else cv2.convertScaleAbs(B, alpha=.1)
def t_mosaico1(A, B, i, n, p, seed):
    """1–2 cuadros de rectángulos irregulares (~6×4) con los colores medios de las dos tomas."""
    H, W = B.shape[:2]; r = random.Random(seed*31+i); f = B.copy(); V = H > W; xs = sorted({0, W, *(int(W*r.random()) for _ in range(4 if V else 6))}); ys = sorted({0, H, *(int(H*r.random()) for _ in range(6 if V else 3))})
    for x0, x1 in zip(xs, xs[1:]):
        for y0, y1 in zip(ys, ys[1:]):
            q = r.random(); S = A if r.random() < .5 else B
            if q < .62 and x1-x0 > 2 and y1-y0 > 2: f[y0:y1, x0:x1] = cv2.convertScaleAbs(np.uint8(S[y0:y1, x0:x1].reshape(-1, 3)[::37].mean(0)).reshape(1, 1, 3), alpha=1.25, beta=12)
            elif q < .8: f[y0:y1, x0:x1] = A[y0:y1, x0:x1]
    return f
def t_falla3(A, B, i, n, p, seed):
    """Falla de rebanadas: sobreexpuesta, bloques corridos con bordes naranja y cian."""
    H, W = B.shape[:2]; r = random.Random(seed*17+i); S = cv2.convertScaleAbs(A if i == 0 else B, alpha=1.7 if i == 0 else 1.25, beta=30 if i == 0 else 0); f = S.copy(); y = 0
    while y < H:
        h = r.randint(max(2, H//60), H//7); d = int(r.uniform(-.16, .16)*W*(1-i/(n+1))); f[y:y+h] = np.roll(S[y:y+h], d, 1)
        if r.random() < .45: x = r.randrange(W); w = r.randint(W//12, W//3); z = f[y:y+h, x:x+w]; z[:] = cv2.addWeighted(z, .45, np.full_like(z, (40, 140, 255) if r.random() < .5 else (255, 225, 60)), .55, 0)
        y += h
    return f
def t_solar(A, B, i, n, p, seed): return trata(None, B, "solar") if i < n-1 or n == 1 else cv2.convertScaleAbs(B, alpha=1.4, beta=15)
def t_reventado(A, B, i, n, p, seed):
    """Desenfoque reventado: sale A con gaussiano grande y altas luces quemadas; entra B desde el mismo desenfoque."""
    q = (i+1)/(n+1); H = B.shape[0]; return cv2.convertScaleAbs(desenfoca(A, H*(.012+.04*q)), alpha=1.2+1.3*q, beta=12) if q < .5 else cv2.convertScaleAbs(desenfoca(B, H*.045*(1-q)), alpha=1+1.1*(1-q))
def t_disuelve(A, B, i, n, p, seed): q = io((i+1)/(n+1)); return cv2.addWeighted(A, 1-q, B, q, 0)
def t_sorting(A, B, i, n, p, seed):
    """Pixel sorting vertical: columnas arrastradas desde los bordes con luz, saturadas."""
    H, W = B.shape[:2]; S = cv2.addWeighted(A, .6, B, .4, 0) if i == 0 else B; r = np.random.default_rng(seed+i); c = max(2, W//180); y0 = np.repeat(np.clip(np.cumsum(r.normal(0, .06, W//c+1))+.42, .1, .85), c)[:W]*H; yy = np.arange(H)[:, None]; up = r.random(W//c+1).repeat(c)[:W] < .5; m = np.where(up, np.maximum(yy, y0), np.minimum(yy, y0)).astype(np.float32); f = cv2.remap(S, np.broadcast_to(np.arange(W, dtype=np.float32), (H, W)).copy(), m, cv2.INTER_LINEAR); h = cv2.cvtColor(f, cv2.COLOR_BGR2HSV); h[..., 1] = cv2.convertScaleAbs(h[..., 1], alpha=1.6); return cv2.cvtColor(h, cv2.COLOR_HSV2BGR)
def t_oclusion(A, B, i, n, p, seed):
    """Un cuerpo oscuro desenfocado barre el lente: el corte queda escondido detrás."""
    H, W = B.shape[:2]; q = (i+1)/(n+1); x = np.linspace(0, 1, W, dtype=np.float32); c = -.45+1.9*q; a = np.clip(1.25-np.abs(x-c)/.42, 0, 1)*3; a = np.clip(a, 0, 1)[None, :, None]; f = np.where((x < c)[None, :, None], B, A).astype(np.float32); return (f*(1-a)+np.float32([10, 12, 15])*a).astype(np.uint8)
def t_crece(A, B, i, n, p, seed):
    """B entra como ventana al centro que crece hasta cubrir."""
    H, W = B.shape[:2]; z = .22+.78*expo((i+1)/(n+1)); w, h = int(W*z), int(H*z); f = A.copy(); f[(H-h)//2:(H-h)//2+h, (W-w)//2:(W-w)//2+w] = cv2.resize(B, (w, h), interpolation=cv2.INTER_AREA); return f
def t_parpadeo(A, B, i, n, p, seed): return B if i % 2 == 0 else A
def t_atraviesa(A, B, i, n, p, seed):
    """La cámara cae girando hacia el centro de A y B llega del fondo, girada, desde un punto."""
    H, W = B.shape[:2]; q = (i+1)/(n+1)
    if q < .5: z = 1+7*q*q; M = cv2.getRotationMatrix2D((W/2, H*.44), 60*q, z); return PE.zoom_blur(cv2.warpAffine(A, M, (W, H), borderMode=cv2.BORDER_REFLECT_101), .22*q, 5)
    e = expo((q-.5)*2); M = cv2.getRotationMatrix2D((W/2, H/2), -45*(1-e), .1+.9*e); return PE.zoom_blur(cv2.warpAffine(B, M, (W, H), borderValue=(8, 8, 10)), .12*(1-e), 4)
TRANS = {"mma_neg3": t_neg3, "mma_mosaico1": t_mosaico1, "mma_falla3": t_falla3, "mma_solar": t_solar, "mma_reventado": t_reventado, "mma_disuelve": t_disuelve, "mma_sorting": t_sorting, "mma_oclusion": t_oclusion, "mma_crece": t_crece, "mma_parpadeo": t_parpadeo, "mma_atraviesa": t_atraviesa}

# ───────── utilería de lienzo ─────────
def solido(n, px, tono=None, desen=0):
    """Objeto de porcelana prerenderizado (kit/recursos/mm/mma_*.png) a px de alto, con virado y desenfoque."""
    def mk():
        im = cv2.imread(os.path.join(REC, f"mma_{n}.png"), cv2.IMREAD_UNCHANGED)
        if im is None: im = np.dstack([np.full((60, 60, 3), 210, np.uint8), np.full((60, 60), 255, np.uint8)])
        r = cv2.resize(im, (int(px), int(px)), interpolation=cv2.INTER_AREA if px < im.shape[0] else cv2.INTER_CUBIC)
        if tono: r[..., :3] = PE.grade(r[..., :3].copy(), {"stops": [(0, tono[0]), (.55, tono[1]), (1, tono[2])], "mix": 1})
        return borra(r, desen) if desen else r
    return cache(("sol", n, int(px), str(tono), round(desen, 1)), mk)
def halo(f, k=.35, s=.03): return cv2.addWeighted(f, 1, desenfoca(f, PE.corto(f.shape[1], f.shape[0])*s), k, 0)
def acerca(f, z, x=.5, y=.5, rz=0., borde=cv2.BORDER_REFLECT_101, val=(0, 0, 0)):
    H, W = f.shape[:2]; M = cv2.getRotationMatrix2D((W*x, H*y), rz, z); return cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=borde, borderValue=val)
def persp(im, Q, W, H, borde=cv2.BORDER_CONSTANT):
    h, w = im.shape[:2]; M = cv2.getPerspectiveTransform(np.float32([[0, 0], [w, 0], [w, h], [0, h]]), np.float32(Q)); return cv2.warpPerspective(im, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=borde)
def pon(f, im, x0, y0):
    H, W = f.shape[:2]; h, w = im.shape[:2]; x0, y0 = int(x0), int(y0); a, b, c, d = max(0, x0), max(0, y0), min(W, x0+w), min(H, y0+h)
    if c > a and d > b: f[b:d, a:c] = im[b-y0:d-y0, a-x0:c-x0]
def persona(M): return next((m for m in M if m and m.get("mate")), None)
def recorte(R, m, t, z, dx, dy, bn=False, borde=0):
    """(imagen, alfa) de la persona a cuadro, con filo blanco opcional."""
    W, H = R.W, R.H; a = mate(R, m, t, W, H, z, dx, dy); c = toma(R, m, t, W, H, z, dx, dy); c = trata(R, c, "bn") if bn else c
    if borde and a is not None: b = cv2.dilate(a, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2*borde+1,)*2)); c = mezcla(np.full_like(c, 245), c, a); a = b
    return c, a if a is not None else np.zeros((H, W), np.uint8)
def estrellas(R, W, H, q, sem="e", n=170):
    f = np.zeros((H, W, 3), np.uint8); r = rnd("mmaest", sem)
    for _ in range(n): x, y, b = r.random(), r.random(), r.randint(40, 210); z = 1+.08*q; cv2.circle(f, (int((x-.5)*z*W+W/2), int((y-.5)*z*H+H/2)), 1 if b < 180 else 2, (b, b, b), -1, cv2.LINE_AA)
    return f
def pt(x, y): return int(round(x)), int(round(y))

# ───────── revelados y recortes ─────────
def mosaico_revela(R, s, i, k):
    """Una foto entra pixelada y se enfoca celda por celda (retícula 4×3 con líneas oscuras, de arriba-izquierda a abajo-derecha, 0.1→1.4 s; zoom 1→1.11)."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i); f = vista(R, s, i, {**p, "cam": {"z": [1, 1.11]}}); c, r = (3, 4) if V else (4, 3); o = f.copy(); fin = cl((q-.82)/.1)
    for a in range(c*r):
        x, y = a % c, a//c; e = cl((q-.06-.7*(a/(c*r)))/.12); x0, x1, y0, y1 = W*x//c, W*(x+1)//c, H*y//r, H*(y+1)//r; z = o[y0:y1, x0:x1]
        if e < 1: b = max(2, int((x1-x0)/(5+26*e*e))); f[y0:y1, x0:x1] = cv2.GaussianBlur(cv2.resize(cv2.resize(z, (max(2, (x1-x0)//b), max(2, (y1-y0)//b)), interpolation=cv2.INTER_AREA), (x1-x0, y1-y0), interpolation=cv2.INTER_NEAREST if e < .75 else cv2.INTER_LINEAR), (0, 0), 2)
        if fin < 1 and q > .05: cv2.rectangle(f, (x0, y0), (x1, y1), tuple(int(v) for v in np.uint8(z[::9, ::9].mean((0, 1))*.3)), max(1, int(U*.003*(1-fin))+1))
    return bloque(R, f, X, p, g, n)
def recorte_fijo(R, s, i, k):
    """Recorte con filo blanco que no se mueve mientras el fondo cambia por una retícula 3×3: una celda blanca salta cada 4 cuadros y revela lo que toca; la palabra grande pasa por detrás. p.paso: arma (la foto se prende), apaga (el resto cae a negro) o fondo."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i); m = persona(M); j = s.get("j", 0); paso = _lis(p.get("paso"), j, "fondo"); z = p.get("z", .92 if not V else 1.); dx = p.get("dx", 0); dy = p.get("dy", .06); r = rnd("rf", s.get("esc", k)); orden = list(range(9)); r.shuffle(orden); vis = min(9, int(g/2.2)) if j == 0 else 9; D = trata(R, toma(R, elige(M, 1), g/R.fps, W, H, 1.02+.05*q), p.get("trat_fondo", ""))
    if m: c, a = recorte(R, m, g/R.fps, z*(1+.02*q), dx, dy, p.get("bn", False), 0 if paso == "arma" else max(2, int(U*.006)))
    ant = cv2.convertScaleAbs(desenfoca(D, U*.03), alpha=.62) if paso == "arma" else cv2.convertScaleAbs(toma(R, elige(M, 2), 0, W, H, 1.05), alpha=.85)
    if paso == "arma" and m: D = mezcla(D, c, a)
    if paso == "apaga": D = cv2.convertScaleAbs(D, alpha=.24); vis = 9
    f = ant.copy() if vis < 9 else D.copy()
    for b in range(9):
        x, y = orden[b] % 3, orden[b]//3; x0, x1, y0, y1 = W*x//3, W*(x+1)//3, H*y//3, H*(y+1)//3
        if b < vis: f[y0:y1, x0:x1] = D[y0:y1, x0:x1]
        elif b == vis: f[y0:y1, x0:x1] = 244
    if vis < 9 or q < .5 or paso != "fondo":
        for a_ in (1, 2): cv2.line(f, (W*a_//3, 0), (W*a_//3, H), (16, 16, 18), 1); cv2.line(f, (0, H*a_//3), (W, H*a_//3), (16, 16, 18), 1)
    if p.get("detras", True): f = bloque(R, f, X, p, g, n)
    if m and paso != "arma": f = mezcla(f, c, a)
    return f if p.get("detras", True) else bloque(R, f, X, p, g, n)
def cabeza_abre(R, s, i, k):
    """Gag de recorte: corte horizontal a media frente, la tapa sube con rebote (~8 cuadros) y del hueco salen 3–5 recortes apilados; lo demás no se mueve. p.corte = altura del corte."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i); m = persona(M) or M[0]; bn = p.get("bn_desde") is not None and s.get("j", 0) >= p["bn_desde"]; z = p.get("z", .84)*(1+.16*q if bn else 1+.02*q); dy = p.get("dy", .27); c, a = recorte(R, m, 0, z, 0, dy, bn); fo = trata(R, desenfoca(toma(R, elige(M, 1), 0, W, H, 1.1), U*.02), "bn" if bn else ""); fo = cv2.convertScaleAbs(fo, alpha=.7); ys = np.where(a.max(1) > 120)[0]; top = ys[0] if len(ys) else H*.1; y0 = int(top+(H*.5 if not V else H*.3)*z*p.get("corte", .2)); g0 = g-int(p.get("t_abre", .22)*n); e = 0 if g0 < 0 else expo((g0+1)/8)+.12*math.sin(min(1, (g0+1)/10)*math.pi*2)*(1-cl(g0/10)); up = int(U*.2*e)
    f = fo; b = a.copy(); b[:y0] = 0; xs = np.where(a[min(H-1, y0)] > 120)[0]; cx = int(xs.mean()) if len(xs) else W//2; wh = (xs[-1]-xs[0]) if len(xs) else U*.3; f = mezcla(f, c, b)
    if e > .02: cv2.ellipse(f, (cx, y0+2), (int(wh*.47), max(2, int(U*.02))), 0, 0, 360, (26, 24, 30), -1, cv2.LINE_AA)
    for d in range(int(p.get("n", 4))):
        u = expo((g0-d*2)/9)
        if g0 > d*2: w = wh*(.5+.1*(d % 2)); im = tarjeta(foto(R, elige(M, d+1), 0, w, w*.66) if d % 2 == 0 else hoja_papel(R, w, w*.66, (p.get("papel") or ["nota", "idea"])[d//2 % 2], d, True), int(U*.006), rz=(-9, 7, -3, 11)[d % 4]); f_ = f.copy(); pega(f_, im, cx+(d-1.5)*wh*.13, y0-u*U*(.05+.05*d)+w*.2*(1-u), 1, .5+.5*u); f[:y0+int(U*.012)] = f_[:y0+int(U*.012)]
    t = a.copy(); t[y0:] = 0; M_ = np.float32([[1, 0, 0], [0, 1, -up]]); f = mezcla(f, cv2.warpAffine(c, M_, (W, H)), cv2.warpAffine(t, M_, (W, H)))
    return bloque(R, f, X, p, g, n)
def rendija(R, s, i, k):
    """Rostro partido por la mitad: la parte de arriba sube, la de abajo baja y en el hueco (18 % del alto) corre un mosaico de clips; texto grande encima."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i); m = persona(M) or M[0]; z = 1.35-.2*q; f0 = toma(R, m, g/R.fps, W, H, z); e = io(cl(q*1.5)); a = int(H*.09*e*p.get("abre", 1)); c = int(H*(m.get("foco", [.5, .4])[1]*.25+.36)); f = np.zeros_like(f0); f[:c-a] = f0[a:c]; f[c+a:] = f0[c:H-a]
    if a > 2:
        h = 2*a; N = 5 if V else 8; w = W//N+1; fi = 3 if V else 2; ch = max(4, h//fi+1); B = np.zeros((h, W, 3), np.uint8)
        for x in range(N):
            for y in range(fi): pon(B, foto(R, elige(M, 1+x+y*N), g/R.fps, w, ch), x*w, y*ch)
        f[c-a:c+a] = B
        for y in (c-a, c+a): cv2.line(f, (0, y), (W, y), (10, 10, 12), max(1, U//400))
    return bloque(R, f, X, {**p, "y": p.get("y", c/H)}, g, n)
def losetas(R, s, i, k):
    """Persona recortada sobre negro que se descubre por cuadros blancos y grises en 3 columnas; etiqueta de color con el nombre; 3 cuadros en negativo en el segundo corte."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i); m = persona(M) or M[0]; f = np.full((H, W, 3), 9, np.uint8); c, a = recorte(R, m, g/R.fps, .95+.05*q, 0, .06, True); f = mezcla(f, c, a); C, F = (3, 6) if V else (6, 4); r = rnd("los", s.get("esc", k)); o = list(range(C*F)); r.shuffle(o); v = int(cl(g/7)*C*F)
    for b in o[v:]: x, y = b % C, b//C; cv2.rectangle(f, pt(W*x/C, H*y/F), pt(W*(x+1)/C, H*(y+1)/F), (240,)*3 if b % 3 == 0 else (9,)*3 if b % 3 == 1 else (150,)*3, -1)
    for b, l in enumerate(X[:2]): e = expo((g-3-b*4)/6); t = T(R, l, U*.1, "#ffffff", "negra", maxw=W*.8); y = H*(.66 if V else .74)+b*U*.12; w = t.shape[1]*1.08; cv2.rectangle(f, pt(W/2-w/2, y-t.shape[0]*.42), pt(W/2-w/2+w*max(0, e), y+t.shape[0]*.42), hx(p.get("color") or mm(R)["acento"]), -1); pega(f, t, W/2, y, cl(e*2-1))
    return f
def multitud_umbral(R, s, i, k):
    """La toma aparece por umbral: siluetas blancas sobre negro → franjas verticales de píxeles arrastrados que barren de izquierda a derecha → normal en B/N."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i); f = trata(R, toma(R, M[0], g/R.fps, W, H, 1.05), "bn"); u = 255-trata(R, f, "umbral"); a = cl(g/max(1, n*.35)); b = cl((g-n*.3)/max(1, n*.45)); o = u.copy(); x1, x0 = int(W*a), int(W*b); r = np.random.default_rng(4); fila = np.repeat(r.integers(0, H, W//3+1), 3)[:W]
    if x1 > x0: L = np.clip(u[fila, np.arange(W)].astype(np.int32)+r.integers(-60, 20, W)[:, None], 0, 255).astype(np.uint8); o[:, x0:x1] = cv2.max(u[:, x0:x1], np.broadcast_to(L[None, x0:x1], (H, x1-x0, 3)))
    o[:, :x0] = f[:, :x0]; return bloque(R, o, X, p, g, n)
def senal(R, s, i, k):
    """Pérdida de señal de cinta: 1 cuadro en B/N desgarrado en horizontal, 2 negro, 1 más comprimido, y negro."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i); f = np.full((H, W, 3), (14, 5, 4), np.uint8)
    if g in (0, 3):
        t = trata(R, toma(R, M[0], .3, W, H), "bn"); y = np.arange(H); r = np.random.default_rng(g); d = (np.repeat(r.normal(0, 1, H//6+1), 6)[:H]*W*.09+np.sin(y/H*9)*W*.05); mx = (np.arange(W)[None]+d[:, None]).astype(np.float32); my = np.repeat((y*(1 if g == 0 else 2.6))[:, None], W, 1).astype(np.float32); f = cv2.remap(t, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    elif g > 4: cv2.rectangle(f, (0, 0), (int(W*.12), H), (60, 58, 60), -1); f[:, :int(W*.12)] = cv2.convertScaleAbs(f[:, :int(W*.12)], alpha=max(0, 1-(g-4)/4))
    return f

# ───────── túneles, planos de pantallas ─────────
def tunel(R, s, i, k):
    """Zoom sin fin hacia el centro. p.modo: vortice (rayitas en espiral con nebulosa), iris (ojo macro que se abre y deja ver la toma) o remolino (túnel circular en duotono con siluetas que caen)."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i); mo = p.get("modo", "vortice"); d = int(math.hypot(W, H))+2
    if mo == "iris":
        m = M[-1]; f = toma(R, elige(M, 0), g/R.fps, W, H, 1.3-.25*expo(q*1.6)); r = U*(.1+.95*expo(cl(q*1.35-.12))**3); cx, cy = W/2, H*.48
        def ojo():
            yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); rr = np.hypot(xx-cx, yy-cy)/(U*.42); th = np.arctan2(yy-cy, xx-cx); r0 = np.random.default_rng(3); L = cv2.GaussianBlur(r0.random((1, 720)).astype(np.float32), (0, 0), 1.2)[0]; fib = L[((th+math.pi)/(2*math.pi)*719).astype(int)]; I = np.clip(.25+1.3*fib*np.clip(rr-.25, 0, 1)*np.clip(3*(1.02-rr), 0, 1), 0, 1.2); col = np.stack([I*150, I*120, I*78], -1); piel = np.clip(1.15-abs((yy-cy)/(U*.52))**2.2, 0, 1)[..., None]*np.float32([165, 168, 182]); w = np.clip((1.02-rr)*18, 0, 1)[..., None]; return np.clip(col*w+piel*(1-w)*.8, 0, 255).astype(np.uint8)
        o = cache(("ojo", W, H), ojo); z = 1+5.5*expo(cl(q*1.35-.12))**3; o = acerca(o, z, .5, .48, 60*q*q); a = np.zeros((H, W), np.uint8); cv2.circle(a, pt(cx, cy), int(r*.95), 255, -1, cv2.LINE_AA); a = cv2.GaussianBlur(a, (0, 0), max(1, U*.008)); f = mezcla(o, f, a); return bloque(R, f, X, p, g, n)
    def pol():
        r = np.random.default_rng(7); a, b = 512, 512; t = np.zeros((b, a), np.float32)
        for _ in range(520): x, y, l = r.integers(a), r.integers(b), r.integers(8, 60); cv2.line(t, (int(x), int(y)), (int(x+l*.35), int(y+l)), float(r.uniform(.3, 1)), 1 if r.random() < .7 else 2, cv2.LINE_AA)
        yy, xx = np.mgrid[0:H//2, 0:W//2].astype(np.float32); xx = xx*2-W/2; yy = yy*2-H/2; rr = np.hypot(xx, yy); return t, np.log(rr/U+.02), (np.arctan2(yy, xx)/(2*math.pi)+.5)*a, rr/U
    t, lr, th, rr = cache(("pol", W, H), pol)
    if mo == "vortice":
        o = cv2.remap(t, (th+lr*60+g*3) % 511, (lr*150-g*26) % 511, cv2.INTER_LINEAR); neb = np.clip(1-abs(rr-.35)*1.6, 0, 1); w = np.clip(1.6-rr*1.1, 0, 1); f = np.stack([o*255+neb*90, o*250+neb*26, o*250+neb*(40+60*np.sin(th/80))], -1)*w[..., None]; f = cv2.resize(np.clip(f, 0, 255).astype(np.uint8), (W, H)); e = cl((q-.35)/.65)
        c = trata(R, foto(R, elige(M, 1), 0, W*.7, H*.7), "bn"); z = .03+.97*e**2.4; pega(f, tarjeta(c, rz=-140*(1-e), sombra=False), W/2, H/2, min(1, .5+e), max(.03, z*1.25)); f = PE.zoom_blur(f, .1+.12*q, 4); b = 1-cl(g/3); return cv2.addWeighted(f, 1, np.full_like(f, 255), b*.5, 0)
    f = toma(R, elige(M, s.get("j", 0)), g/R.fps, W, H, 1.2, 0, 0, 0, look=False); o = cv2.remap(cv2.cvtColor(cv2.resize(f, (512, 512)), cv2.COLOR_BGR2GRAY), (th*1.+lr*30+g*2.2) % 511, (abs(((lr*170-g*5)/511) % 2-1)*511).astype(np.float32), cv2.INTER_LINEAR).astype(np.float32); an = np.exp(-((rr-.33)/.07)**2)*150+np.exp(-(rr/.07)**2)*220; f = np.clip(o*.62*np.clip(rr*2.1, .25, 1)+an, 0, 255).astype(np.uint8); f = duotono(cv2.resize(cv2.merge([f]*3), (W, H)), p.get("duo") or ["#0a1428", "#7f92ab", "#eef3f8"]); r = rnd("cae")
    for b in range(9): a = r.random()*6.28+g*.025; u = (r.random()+1-g/R.fps*.22) % 1; x, y = W/2+math.cos(a)*U*.75*u, H/2+math.sin(a)*U*.6*u; mono_(f, x, y, U*.11*(.25+u), a*57+g*3, b)
    return bloque(R, halo(f, .25), X, p, g, n)
def mono_(f, x, y, d, an, b, col=(16, 12, 10)):
    """Figurita humana cayendo: cabeza, tronco y cuatro extremidades gruesas."""
    a = math.radians(an); u = lambda p: pt(x+(p[0]*math.cos(a)-p[1]*math.sin(a))*d, y+(p[0]*math.sin(a)+p[1]*math.cos(a))*d); w = max(1, int(d*.13)); h = math.sin(b*2.3)*.18; cv2.circle(f, u((0, -.42)), max(1, int(d*.12)), col, -1, cv2.LINE_AA)
    for A, B, z in (((0, -.28), (0, .1), 1.7), ((0, -.24), (.34, -.3+h), 1), ((0, -.24), (-.34, -.2-h), 1), ((0, .1), (.2, .5), 1.1), ((0, .1), (-.22, .42+h), 1.1)): cv2.line(f, u(A), u(B), col, max(1, int(w*z)), cv2.LINE_AA)
def mesa_pantallas(R, s, i, k):
    """Plano 3D enorme cubierto de pantallas en movimiento. p.modo: aleja2x2 (cuatro tomas muy de cerca que se alejan con placa al centro y al final se inclinan), muro (la toma se aleja y era el recuadro central de una pared 4×4; al final se vuelve tarjeta blanca) o vuelo (cámara rasante con látigos que aterriza en una pantalla)."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i); mo = p.get("modo", "vuelo")
    if mo == "vuelo":
        C, F = 6, 6; cw, ch = 256, 160; per = max(1, min(4, len(M)))
        def mk():
            B = np.full((F*(ch+14), C*(cw+14), 3), 5, np.uint8)
            for a in range(C*F): b_ = a % len(M); im = cache(("mini", M[b_]["src"], cw), lambda: foto(R, M[b_], 0, cw, ch)); im = cv2.convertScaleAbs(im, alpha=.95); im[-int(ch*.13):] = cv2.convertScaleAbs(im[-int(ch*.13):], alpha=.4); pon(B, im, a % C*(cw+14)+7, a//C*(ch+14)+7)
            return cv2.resize(B, None, fx=1.5, fy=1.5, interpolation=cv2.INTER_LINEAR)
        B = cache(("mesa", s.get("esc", k), W, H), mk); h, w = B.shape[:2]; P = [(.3, .75, 38, 26, 1.6), (.62, .55, 48, -30, 1.9), (.35, .3, 44, 22, 1.7), (.5833, .4166, 0, 0, 0)]; u = cl(q)*3; a = min(2, int(u)); e = io(u-a) if a < 2 else expo((u-a)*1.05); A, Z = P[a], P[a+1]; zf = W/(cw*1.5)*(1 if not V else 1.9); L = [A[b]+(Z[b]-A[b])*e for b in range(4)]; z = (A[4] or zf)+((Z[4] or zf)-(A[4] or zf))*e
        rx, rz = math.radians(L[2]), math.radians(L[3]); cx, cy = L[0]*w, L[1]*h; fo = W*1.1; c = np.float32([[0, 0], [w, 0], [w, h], [0, h]]); x, y = (c[:, 0]-cx)*z, (c[:, 1]-cy)*z; x, y = x*math.cos(rz)-y*math.sin(rz), x*math.sin(rz)+y*math.cos(rz)
        T3 = np.float32([[1, 0, 0], [0, math.cos(rx), 0], [0, -math.sin(rx)/fo, 1]]); K = np.float32([[1, 0, W/2], [0, 1, H/2], [0, 0, 1]]); A2 = np.float32([[z*math.cos(rz), -z*math.sin(rz), -cx*z*math.cos(rz)+cy*z*math.sin(rz)], [z*math.sin(rz), z*math.cos(rz), -cx*z*math.sin(rz)-cy*z*math.cos(rz)], [0, 0, 1]]); f = cv2.warpPerspective(B, K@T3@A2, (W, H), flags=cv2.INTER_LINEAR); v = math.hypot(Z[0]-A[0], Z[1]-A[1])*z*w/n*3*(1-abs(2*(u-a)-1) if u < 3 else 0)
        if a == 2 and e > .9: f = cv2.addWeighted(f, 1-cl((e-.9)*10), toma(R, elige(M, 2*C+3), g/R.fps, W, H, 1.02), cl((e-.9)*10), 0)
        if v > U*.012 and e < .97: f = PE.dir_blur(f, min(v, U*.12), -L[3])
        return bloque(R, PE.tilt_dof(f, .9*(1-e if a == 2 else 1), "y", .5, .4), X, p, g, n)
    if mo == "muro":
        e = io(cl(q*1.9)); z = 2.15-1.15*e; cw, ch = W/2*z*.5*(1 if not V else 1.5), H/2*z*.5; f = np.full((H, W, 3), 14, np.uint8); r = rnd("mr", s.get("esc", k))
        for a in range(16):
            x, y = a % 4, a//4; xx, yy = W/2+(x-1.5)*cw, H/2+(y-1.5)*ch
            if x in (1, 2) and y in (1, 2) or abs(xx-W/2) > W/2+cw/2 or abs(yy-H/2) > H/2+ch/2: continue
            h_ = p.get("hueco", .985)*(1-.1*(a % 3)*(p.get("hueco", 1) < .95)); pon(f, cv2.convertScaleAbs(foto(R, elige(M, a+1), g/R.fps+((a+1) % len(M))*.2, cw*h_, ch*h_), alpha=.8), xx-cw*h_/2, yy-ch*h_/2)
        b = cl((q-p.get("t_blanco", .72))*14); im = toma(R, M[0], g/R.fps, max(8, int(cw*1.98)), max(8, int(ch*1.98)), 1.03)
        if b > 0 and p.get("t_blanco", .72) < 1: im = cv2.addWeighted(im, 1-b, np.full_like(im, 246), b, 0)
        pon(f, im, W/2-im.shape[1]/2, H/2-im.shape[0]/2); X1, X2 = (X[:1], X[1:]) if p.get("t_blanco", .72) < 1 else (X, []); f = bloque(R, f, X1, {"tam": .16, **p}, g, int(n*.7)) if b <= 0 else f
        return bloque(R, f, X2, {"tmodo": "linea", "ancho": .34, "tam": .045, "rep": .7}, int(g-n*p.get("t_blanco", .72)), int(n*.28), "#141416") if b > 0 else f
    e = io(cl((q-.12)/.5)); z = p.get("z0", 2.4)-(p.get("z0", 2.4)-1.0)*e; cw, ch = W*.5*z, H*.5*z; f = np.zeros((H, W, 3), np.uint8); pr = cl((q-.1)/.12)
    for a in range(4):
        xx, yy = W/2+(a % 2-.5)*cw, H/2+(a//2-.5)*ch; pon(f, cv2.convertScaleAbs(foto(R, elige(M, a), g/R.fps, cw*.99, ch*.985, 1.05), alpha=.95*pr), xx-cw*.495, yy-ch*.4925)
    cv2.line(f, (W//2, 0), (W//2, H), (22, 22, 24), 1); cv2.line(f, (0, H//2), (W, H//2), (22, 22, 24), 1); t = T(R, " ".join(X), U*.075, "#ffffff", "fina", brillo=.12, maxw=W*.7); w, h = t.shape[1]*.62+U*.1, U*.1
    if pr > .3: cv2.rectangle(f, pt(W/2-w/2, H/2-h/2), pt(W/2+w/2, H/2+h/2), (8, 8, 10), -1)
    pega(f, t, W/2, H/2, expo(g/8), .8); u = io((q-.72)/.28) if p.get("inclina", True) else 0
    if u > 0: Q = PE.quad(W, H, W, H, 1-.3*u, 0, 0, -8*u, 44*u, 0); f = persp(f, Q, W, H); f = PE.tilt_dof(f, u, "y", .55, .35)
    return f

# ───────── tarjetas, fotos y celdas ─────────
def fotos(R, s, i, k):
    """Fotos sobre fondo liso según p.forma: dos_x_dos (una por cuadro, marco blanco en negativo al nacer, giro leve), pila (cada foto tapa a la anterior y asoman los bordes), orillas (recuadros cortados por los bordes alrededor de la frase), grande (una grande con marco y 6 chicas detrás y delante), hondo (retratos en profundidad que nacen como rectángulo blanco; dolly) o abanico (disco de 20 fotos que gira y crece)."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i); fo = p.get("fondo", "blanco"); osc = fo in ("negro", "toma"); f = liso(R, fo, q, W, H) if fo != "toma" else cv2.convertScaleAbs(toma(R, M[0], g/R.fps, W, H), alpha=.3); F = p.get("forma", "orillas"); r = rnd("fot", s.get("esc", k)); N = int(p.get("n") or 6); bn = p.get("bn"); im = lambda b, w, h: trata(R, foto(R, elige(M, b), g/R.fps, w, h, 1.03+.05*q), "bn" if bn else ""); paso = p.get("paso", 2)
    if F == "dos_x_dos":
        w, h = (W*.42, W*.5) if V else (H*.52, H*.42); z = p.get("z", [1.1, .96]); z = z[0]+(z[1]-z[0])*out(q); rz = p.get("rz", 4)*(1-out(q*2)); 
        for o, b in enumerate((2, 1, 0, 3)):
            e = g-1-o*p.get("paso", 1)
            if e < 0: continue
            x, y = (b % 2-.5)*w*1.05*z, (b//2-.5)*h*1.05*z; a = math.radians(rz); c = im(b, w, h); c = 255-c if e == 0 else c; pega(f, tarjeta(c, int(U*.007) if e < 2 or p.get("borde") else 0, rz=-rz, sombra=not osc), W/2+x*math.cos(a)-y*math.sin(a), H*(.46 if V else .5)+x*math.sin(a)+y*math.cos(a), 1, z)
    elif F == "pila":
        d = n/N if s.get("jn", 1) < 2 else 0; v = int(g/d) if d else s.get("j", 0); w, h = (W*.66, W*.78) if V else (H*.7, H*.62)
        for b in range(max(0, v-2), v+1): e = expo((g-b*d+1)/5) if b == v and d else 1; cr = 1 if not p.get("de_a") else p["de_a"][0]+(p["de_a"][1]-p["de_a"][0])*b/max(1, (s.get("jn", 1) if not d else N)-1); pega(f, tarjeta(im(b, w*cr*(.92+.1*((b*3) % 5)/5), h*cr), int(U*.006), rz=(((b*47) % 15)-7)*(1 if cr < 1.2 else 0)), W*(.5+.03*math.sin(b*2.4)), H*(.47 if V else .5)+U*.02*math.cos(b*1.7), 1, 1.12-.12*e)
    elif F == "orillas":
        P = [(.12, .2, .3), (.88, .16, .32), (.1, .84, .33), (.9, .82, .3), (.5, .06, .26), (.55, .95, .26)] if not V else [(.2, .16, .56), (.82, .24, .5), (.18, .72, .52), (.84, .8, .56), (.5, .92, .5), (.5, .05, .46)]
        for b, (x, y, w) in enumerate(P[:N]):
            e = expo((g-b*paso+1)/8); z = 1+p.get("abre", .12)*q
            if g < b*paso: continue
            c = tarjeta(im(b, W*w, W*w*.64), 0, sombra=False); c = borra(c, U*.02*(1-e)) if e < .8 else c; pega(f, c, W*(.5+(x-.5)*z*p.get("radio", 1)*(1.35-.35*e)), H*(.5+(y-.5)*z*p.get("radio", 1)*(1.35-.35*e)), e, 1.02+.05*q)
    elif F == "grande":
        P = [(-.34, -.26), (.36, -.3), (-.38, .2), (.38, .22), (-.1, -.4), (.16, .4)]
        for b in range(N-1):
            if b == 3: w = W*(.74 if V else .52); pega(f, tarjeta(im(0, w, w*.66), int(U*.012), rz=1), W/2, H/2, 1, 1+.06*q)
            x, y = P[b % 6]; y *= 1 if not V else .8; e = expo((g-b+2)/7); w = W*(.34 if V else .17)*r.uniform(.8, 1.2); pega(f, tarjeta(im(b+1, w, w*.72), int(U*.005), rz=r.uniform(-8, 8)), W/2+x*W*(1+.1*q), H/2+y*H*(1+.1*q), e)
        if q < .12: f = desenfoca(f, U*.05*(1-q/.12))
    elif F == "hondo":
        z = 1+.29*q; o = sorted(range(N), key=lambda b: (b*7) % N)
        for v, b in enumerate(o):
            zd = .55+1.1*v/N; e = g-1-int(b*2.4)
            if e < 0: continue
            an = b*2.4+.5; w = U*(.3+.16*zd)*(1.12 if V else 1.05); x, y = math.cos(an)*(.3+.2*(b % 3)/2), math.sin(an)*.36; c = np.full((int(w*1.1), int(w), 3), 245, np.uint8) if e == 0 else im(b, w, w*1.1); c = tarjeta(c, sombra=False); bl = U*.012*max(0, zd-1.05)*2.2+U*.006*max(0, .8-zd); c = borra(c, bl) if bl > 1 else c; pega(f, c, W/2+x*W*(1+(z-1)*zd*1.6), H/2+y*H*(1+(z-1)*zd*1.6), 1 if zd > .8 else .75, 1+(z-1)*zd)
    else:
        N = 20; v = min(N, 1+int(g*1.2)); ra = U*(.36 if V else .33)*(1+.08*q)
        for b in range(v): a = 2*math.pi*b/N+math.radians(23*q); w = U*(.24+.05*((b*7) % 3)/2); pega(f, tarjeta(im(b, w, w*.72), 0, rz=-math.degrees(a)+((b*5) % 7)-3, sombra=False), W/2+math.cos(a)*ra, H*(.46 if V else .5)+math.sin(a)*ra, 1)
        cv2.circle(f, pt(W/2, H*(.46 if V else .5)), int(ra*.62), (250, 250, 250) if not osc else (8, 8, 10), -1, cv2.LINE_AA)
    return bloque(R, f, X, {"y": .46 if V and F in ("dos_x_dos", "abanico") else .5, **p}, g, n, p.get("tinta") or ("#ffffff" if osc or F in ("dos_x_dos", "pila", "grande", "hondo") else "#141416"))
def ventanas_viajan(R, s, i, k):
    """Recuadros (~50 %) sobre negro: la cámara salta de uno al siguiente; el que sale gira hacia arriba-izquierda y el que entra llega de abajo-derecha y se endereza."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i); f = np.zeros((H, W, 3), np.uint8); N = int(p.get("n", 2)); u = q*N; a = min(N-1, int(u)); fr = u-a; e = expo(cl((fr-.72)/.28)) if a < N-1 else 0; w, h = (W*.86, W*.6) if V else (W*.55, H*.58)
    for b, d in ((a, e), (a+1, e-1)):
        if b >= N or abs(d) >= 1: continue
        c = tarjeta(foto(R, elige(M, b), g/R.fps, w, h, 1.05), sombra=False, rz=22*d); c = borra(c, U*.03*abs(d)) if abs(d) > .12 else c; pega(f, c, W/2-d*W*.62, H/2-d*H*.7, 1, 1+.03*fr)
    return bloque(R, f, X, p, g, n)
def celdas(R, s, i, k):
    """Retícula de tomas vivas con líneas finas: nace celda por celda como rectángulo blanco de 1 cuadro (p.nace "blanco"), y la cámara entra a la celda p.foco[j] a cuadro completo y regresa. p.forma: 2x2, dos, tres, piramide, franjas, y. p.rot: etiquetas fijas por celda."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i); F = p.get("forma", "2x2"); j = s.get("j", 0); f = np.zeros((H, W, 3), np.uint8)
    C = {"2x3": [(.3+.2*(b % 2), .13+.245*(b//2), .2, .245) for b in range(6)] if not V else [(.24+.26*(b % 2), .24+.13*(b//2), .26, .13) for b in range(6)], "2x2": [(0, 0, .5, .5), (.5, 0, .5, .5), (0, .5, .5, .5), (.5, .5, .5, .5)], "dos": [(0, 0, 1, .5), (0, .5, 1, .5)] if V else [(0, 0, .5, 1), (.5, 0, .5, 1)], "tres": [(0, b/3, 1, 1/3) for b in range(3)] if V else [(b/3, 0, 1/3, 1) for b in range(3)], "franjas": [(0, b/3, 1, 1/3) for b in range(3)], "piramide": [(.05, .2, .44, .16), (.51, .2, .44, .16), (.2, .5, .6, .2)] if V else [(.08, .06, .415, .42), (.505, .06, .415, .42), (.2925, .52, .415, .42)]}[F]; N = len(C); orden = p.get("orden") or list(range(N)); nace = p.get("nace"); paso = p.get("paso", 2)
    fo = p.get("foco"); fc = _lis(fo, j, None) if isinstance(fo, list) else fo; prev = _lis(fo, j-1, None) if isinstance(fo, list) and j else None; e = expo((i+1)/9) if isinstance(fo, list) and j else 1.
    def cam(c): return (.5, .5, 1.) if c is None or c < 0 else (C[c][0]+C[c][2]/2, C[c][1]+C[c][3]/2, max(1/C[c][2], 1/C[c][3]))
    if p.get("viaje"): v = p["viaje"]; u = q*len(v); a_ = min(len(v)-1, int(u)); e = expo((u-a_)*3); A, Z = cam(v[a_-1] if a_ else None), cam(v[a_]); fc = v[a_] if v[a_] is not None and v[a_] >= 0 else None
    else: A, Z = cam(prev), cam(fc)
    x, y, z = (A[b]+(Z[b]-A[b])*e for b in range(3)); sep = p.get("sep", .003)
    for o, c in enumerate(orden):
        cx, cy, cw, ch = C[c]; t = g-(o*paso if nace else 0); x0, y0, w, h = W*(.5+(cx-x)*z), H*(.5+(cy-y)*z), W*cw*z, H*ch*z
        if t < 0 or x0 > W or y0 > H or x0+w < 0 or y0+h < 0: continue
        d = U*sep; 
        if w*h > W*H*1.6: vx0, vy0, vx1, vy1 = max(0, x0), max(0, y0), min(W, x0+w), min(H, y0+h); im = toma(R, elige(M, c), g/R.fps, max(8, int(w/2)), max(8, int(h/2)), 1.04); im = cv2.resize(im, (int(w), int(h)))
        else: im = toma(R, elige(M, c), g/R.fps, max(8, int(w-d)), max(8, int(h-d)), 1.04+.04*q)
        if nace == "blanco" and t == 0: im[:] = 246
        elif nace == "quema" and t < 2: im = cv2.convertScaleAbs(im, alpha=2, beta=90-40*t)
        elif p.get("sale") and n-g <= (N-o)*2: im[:] = 246
        pon(f, im, x0+d/2, y0+d/2)
        if p.get("rot") and c < len(p["rot"]) and (fc is None or fc == c) and t > 3: r = T(R, p["rot"][c], U*p.get("rtam", .075), "#ffffff", p.get("rest", "sans"), sombra=.05, maxw=min(w*.86, W*.8)); pega(f, r, min(max(x0+w/2, r.shape[1]/2+U*.03), W-r.shape[1]/2-U*.03) if fc is None else W/2, min(max(y0+h/2, H*.13), H*.82), 1)
    return bloque(R, f, X, p, g, n)
def tarjetas_apiladas(R, s, i, k):
    """Dos tarjetas redondeadas apiladas sobre negro (85 %×37 %): arriba lo viejo en B/N, abajo lo nuevo a color; el texto de la segunda aparece 0.4 s antes de que se prenda. p.arriba/p.abajo: renglones {txt, est, tam}; p.t2 = cuándo empieza la segunda; p.abajo_planeta mete el estribillo de planetas."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i); f = np.full((H, W, 3), (4, 3, 3), np.uint8); w, h = (W*.85, H*.37) if V else (W*.44, H*.62); P = [(W/2, H*.275), (W/2, H*.71)] if V else [(W*.265, H*.5), (W*.735, H*.5)]; t2 = p.get("t2", .55); j = s.get("j", 0)
    for b, (x, y) in enumerate(P):
        t0 = 0 if b == 0 else t2*n; te = t0+(0 if b == 0 else .4*R.fps); e = expo((g-te+1)/7)
        if g >= te:
            im = planeta_(R, int(w), int(h), q, "card") if b and p.get("abajo_planeta") else trata(R, foto(R, elige(M, b*3+(int(q*p.get("cambios", 1)) if not b else 0)), g/R.fps, w, h, 1.03+.04*q), "bn" if b == 0 or p.get("bn2") else ""); c = redonda(cv2.convertScaleAbs(im, alpha=.86), U*.055); pega(f, c, x, y, 1 if b == 0 else .4+.6*e, 1)
        L = p.get("arriba" if b == 0 else "abajo") or []
        if L and g >= t0: f = bloque(R, f, [l[0] for l in L], {"ests": [l[1] for l in L], "tams": [l[2] for l in L], "tam": 1, "x": (x+(L[0][3] if len(L[0]) > 3 else 0)*w)/W, "y": y/H, "maxw": w*.86/W, "rep": .6, "inter": .9, "an": p.get("an", "c"), "sang": p.get("sang2") if b else None}, g-int(t0), max(8, int((n*(t2 if b == 0 else 1-t2))*.8)))
    return bloque(R, f, X, {"y": .4925 if V else .9, **p}, g, n)
def ficha(R, s, i, k):
    """Toma con marcador incrustado abajo (dos filas con banderín de color, cifras y año): da el dato que la voz no dice. textos: una ficha por corte, campos separados por «|»."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i); f = vista(R, s, i, p); l = str(elige(X, s.get("j", 0))).split("|"); col = hx(_lis(p.get("cols"), s.get("j", 0), p.get("color", "#1c3a69"))); e = expo((i+1)/9); h = U*.07; w = W*(.84 if V else .6); x, y = (W*.08, H*.645) if V else (W*.2, H*.755); o = f.copy(); cv2.rectangle(o, pt(x, y), pt(x+w*.34*e, y+h*.8), hx("#e8c64a"), -1); cv2.rectangle(o, pt(x, y+h*.85), pt(x+w*e, y+h*1.85), col, -1); cv2.rectangle(o, pt(x, y+h*1.9), pt(x+w*e, y+h*2.9), col, -1); f = cv2.addWeighted(o, .93, f, .07, 0)
    if e > .8:
        pega(f, T(R, l[0], h*.62, "#17171a", "negra", maxw=w*.32), x+h*.2, y+h*.4, an="l")
        for b in (1, 2):
            if len(l) > b: a, _, c = l[b].partition("="); yy = y+h*(1.35+1.05*(b-1)); pega(f, T(R, a.strip(), h*.6, "#ffffff", "sans", maxw=w*.62), x+h*.5, yy, an="l"); cv2.rectangle(f, pt(x+h*.12, yy-h*.3), pt(x+h*.32, yy+h*.3), hx(mm(R)["acento"]) if b == 1 else (235, 235, 235), -1); pega(f, T(R, c.strip(), h*.66, "#ffffff", "negra", maxw=w*.3), x+w-h*.3, yy, an="r")
    return f
def tele(R, s, i, k):
    """La toma corre dentro de una tele de tubo en cuarto oscuro (p.modo "cuarto") o ya es la pantalla casi a cuadro (p.modo "pantalla"); p.gira endereza de 18° a 0°; p.color tiñe el cuarto."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i); mo = _lis(p.get("modos"), s.get("j", 0), "cuarto"); w, h = (1.1, .84) if mo == "pantalla" else (.76, .58); w, h = U*w*(1 if not V else .92), U*h*(1 if not V else .92); w = min(w, W*.94); h = w*.76
    if p.get("vertical"): h = H*(.86 if not V else .6); w = h*.6
    im = vista(R, s, i, {**p, "fondo": "toma"}, int(w), int(h)); im = tubo(im); im = vhs(im, g) if p.get("vhs", True) else im
    if X: im = bloque_en(R, im, X, p, g, n)
    f = np.full((H, W, 3), (9, 8, 9), np.uint8)
    def cuarto():
        c = np.zeros((H, W, 3), np.float32); yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); d = np.hypot((xx-W/2)/(W*.62), (yy-H*.5)/(H*.66)); c[:] = np.array(hx(p.get("color", "#3a2114")), np.float32)*np.clip(1-d, 0, 1)[..., None]*1.1; c = np.clip(c, 0, 255).astype(np.uint8); m = U*.055; r = lambda a, b, col: cv2.rectangle(c, pt(W/2-w/2-a, H*.5-h/2-b), pt(W/2+w/2+a+U*.0, H*.5+h/2+b), col, -1)
        if mo != "pantalla": cv2.rectangle(c, pt(W/2-w/2-m*1.3, H/2-h/2-m), pt(W/2+w/2+m*3.6, H/2+h/2+m*1.5), (52, 64, 82), -1); cv2.rectangle(c, pt(W/2-w/2-m*1.3, H/2-h/2-m), pt(W/2+w/2+m*3.6, H/2-h/2-m*.6), (86, 102, 126), -1); r(m*.6, m*.5, (14, 14, 16)); [cv2.circle(c, pt(W/2+w/2+m*2.2, H/2-h*.25+b*m*1.6), int(m*.55), (70, 78, 88), -1, cv2.LINE_AA) for b in (0, 1)]; [cv2.line(c, pt(W/2+w/2+m*1.4, H/2+h*.16+b*m*.45), pt(W/2+w/2+m*3, H/2+h*.16+b*m*.45), (18, 20, 24), 2) for b in range(7)]
        return cv2.GaussianBlur(c, (0, 0), 1)
    if not p.get("vertical"): f = cache(("cuarto", W, H, mo, p.get("color")), cuarto).copy()
    pega(f, redonda(im, h*(.025 if p.get("vertical") else .09)), W/2, H/2); f = halo(f, .3, .04); e = 1-expo(g/18); f = acerca(f, 1.02+.05*q+(.12*e if p.get("gira") else 0), rz=p.get("gira", 0)*e, borde=cv2.BORDER_REPLICATE)
    return bloque(R, f, p.get("lados") or [], {"tmodo": "linea", "juntas": True, "ancho": p.get("lancho", .82), "tam": .055 if not V else .08, "y": p.get("ly", .5)}, g, n) if p.get("lados") else f
def tubo(im):
    """Curvatura suave de tele de tubo con caída de luz en las orillas (sin recortar en óvalo)."""
    h, w = im.shape[:2]
    def mk(): yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); x, y = xx/w*2-1, yy/h*2-1; r = x*x+y*y; k = (1+.07*r)/1.07; return (x*k+1)*w/2, (y*k+1)*h/2, cv2.merge([(255*np.clip(1.12-.2*r, 0, 1)).astype(np.uint8)]*3)
    a, b, v = cache(("tubo", w, h), mk); return cv2.multiply(cv2.remap(im, a, b, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE), v, scale=1/255)
class _R:
    """Render de bolsillo para dibujar un bloque dentro de un lienzo de otro tamaño."""
    def __init__(s, R, W, H): s.W, s.H, s.e, s.fps, s.source = W, H, R.e, R.fps, R.source
def bloque_en(R, f, X, p, g, n, col="#ffffff"): return bloque(_R(R, f.shape[1], f.shape[0]), f, X, p, g, n, col)

# ───────── nombres, números y contadores ─────────
def rueda_nombres(R, s, i, k):
    """Lista vertical que sube un renglón por paso con inercia y desenfoque. p.modo "rueda": el activo en blanco con halo y ◀ fijo, los demás casi negros, y a la izquierda una pila de fotos que suma una por nombre; "tambor": el activo al centro y los vecinos al 25 % borrosos sobre la toma."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i); tb = p.get("modo") == "tambor"; N = len(X); d = n/max(1, N); a = min(N-1, int(g/d)); fr = expo((g-a*d+1)/5); pos = a-1+fr if a else 0; vel = (1-fr) if a else 0
    if tb: f = cv2.convertScaleAbs(vista(R, s, i, p), alpha=.62)
    else:
        f = liso(R, "negro", q, W, H); h = np.zeros_like(f)
        for b in range(5): x = W*((b*.27+q*.12) % 1.1); cv2.line(h, pt(x, 0), pt(x-W*.25, H), (60, 44, 34), int(U*.05), cv2.LINE_AA)
        f = cv2.add(f, desenfoca(h, U*.07)); w = U*(.42 if not V else .5); cx, cy = (W*.21, H*.5) if not V else (W*.5, H*.29)
        for b in range(max(0, a-5), a+1): c = tarjeta(PE.grade(trata(R, foto(R, elige(M, b), 0, w, w*(1.15 if b % 2 else .8)), "bn"), {"stops": [(0, "#05080f"), (1, "#c3d2ea")], "mix": .8}), int(U*.006), rz=((b*41) % 13)-6); e = fr if b == a else 1; pega(f, c, cx+U*.02*math.sin(b*2), cy+U*.02*math.cos(b*3)+(1-e)*U*.3, e)
    px = U*p.get("tam", .17 if tb else .105); lh = px*(1.12 if tb else 1.25); x, y = (W*.5, H*.5) if tb else ((W*.4, H*.5) if not V else (W*.12, H*.62)); S = np.zeros((H, W, 3), np.uint8); 
    for b, l in enumerate(X):
        o = b-pos
        if abs(o) > (1.4 if tb else 2.4 if V else 4): continue
        act = abs(o) < .5; c = "#ffffff" if act else ("#8f8f95" if tb else "#1c2a4a"); r = T(R, l, px, c, "negra", brillo=.1 if act and not tb else 0, sombra=.03 if tb and act else 0, maxw=W*(.86 if tb else .54 if not V else .76)); r = borra(r, px*.05*abs(o)) if tb and abs(o) > .3 else r; al = 1 if act else .35 if tb else 1
        pega(f, r, x, y+o*lh, al, 1, "c" if tb else "l")
    if not tb: z = px*.28; xx = W*(.955 if not V else .9); cv2.fillPoly(f, [np.array([pt(xx-z, y), pt(xx, y-z*.7), pt(xx, y+z*.7)])], (240, 240, 240), cv2.LINE_AA)
    if vel > .15: m = PE.dir_blur(f[:, :] if tb else f, vel*px*.6, 90); f = m
    return f
def contador(R, s, i, k):
    """Contadores mecánicos. p.modo: fichero (tarjetas de escritorio que caen hacia adelante, B/N con viñeta, con frenado en p.para), laminas (split-flap sobre muro de pantallas, giran las últimas cifras), rodillos (cilindros metálicos día/mes/fecha con la cifra grande delante) o cuenta (cifra serif que sube contando sobre retícula de fotos que se aleja)."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i); mo = p.get("modo", "fichero"); X = X or ["1865"]
    if mo == "fichero":
        N = len(X); P = p.get("tiempos") or [b/N for b in range(N)]; a = max(0, sum(1 for t in P if q >= t)-1); e = cl((g-P[a]*n+1)/5) if a else 1; w, h = (W*.84, W*.56) if V else (H*1.12, H*.66); y0 = H*.5-h*.5
        def tar(l):
            c = papel(R, int(w), int(h), "#e6e5e3", .5, False); cv2.rectangle(c, (0, int(h*.93)), (int(w), int(h)), (120, 120, 122), -1); pega(c, T(R, l, h*.6, "#161618", "condensada", maxw=w*.8), w/2, h*.5); 
            for x in (.3, .7): cv2.rectangle(c, pt(w*(x-.045), h*.86), pt(w*(x+.045), h), (22, 22, 24), -1)
            return c
        f = np.full((H, W, 3), 26, np.uint8); cv2.rectangle(f, pt(W/2-w*.56, H/2-h*.62), pt(W/2+w*.56, H/2+h*.66), (52, 52, 54), -1); cv2.rectangle(f, pt(W/2-w*.53, H/2-h*.57), pt(W/2+w*.53, H/2+h*.6), (16, 16, 18), -1); pon(f, cache(("fic", X[a], int(w)), lambda: tar(X[a])), W/2-w/2, y0)
        if e < 1 and a:
            t = cache(("fic", X[a-1], int(w)), lambda: tar(X[a-1])); an = e*math.pi*.52; hh = h*math.cos(an); m = w*.14*math.sin(an); Q = [(W/2-w/2-m, y0+h-hh+hh*.0+h*.25*math.sin(an)), (W/2+w/2+m, y0+h-hh+h*.25*math.sin(an)), (W/2+w/2, y0+h), (W/2-w/2, y0+h)]; t = PE.dir_blur(t, h*.1*e, 90); f = mezcla(f, persp(cv2.convertScaleAbs(t, alpha=1-.5*e), Q, W, H), persp(np.full_like(t, 255), Q, W, H)[..., 0])
        for x in (.3, .7): cv2.ellipse(f, pt(W/2-w/2+w*x, y0+h*1.0), pt(w*.02, h*.12), 0, 0, 360, (150, 150, 154), max(3, U//120), cv2.LINE_AA)
        f = acerca(f, 1.12+.06*q, borde=cv2.BORDER_REPLICATE); return cv2.multiply(f, vineta(W, H, .75), scale=1/255)
    if mo == "laminas":
        f = np.zeros((H, W, 3), np.uint8); C, F = (3, 5) if V else (4, 3)
        for a in range(C*F): pon(f, cv2.convertScaleAbs(foto(R, elige(M, a), g/R.fps+(a % len(M))*.3, W/C*.93, H/F*.9), alpha=.6), W/C*(a % C+.035), H/F*(a//C+.05))
        f = desenfoca(f, U*.004); t = X[0]; cw = min(U*.13, W*.9/len(t)); ch = cw*1.5; x = W/2-cw*(len(t)-1)/2; cv2.rectangle(f, pt(x-cw*.8, H/2-ch*.68), pt(x+cw*(len(t)-.2), H/2+ch*.68), (18, 16, 15), -1)
        for b, c in enumerate(t):
            if c == " ": continue
            giro = b >= len(t)-3; v = str((int(c)+max(0, int((1-out(q*1.1))*14))) % 10) if giro and c.isdigit() else c; cel = np.full((int(ch), int(cw*.92), 3), (52, 44, 38), np.uint8); cel[:len(cel)//2] = (64, 54, 47); pega(cel, T(R, v, ch*.82, "#f3f1ea", "condensada", maxw=cw*.8), cw*.46, ch*.5); cv2.line(cel, (0, len(cel)//2), (cel.shape[1], len(cel)//2), (14, 12, 11), max(2, U//240)); pon(f, cel, x+b*cw-cw*.46, H/2-ch/2)
        return acerca(halo(f, .2), 1.02+.07*q)
    if mo == "rodillos":
        f = np.full((H, W, 3), 30, np.uint8); cv2.rectangle(f, pt(W*.04, H*.2), pt(W*.96, H*.8), (58, 60, 62), -1); cv2.rectangle(f, pt(W*.07, H*.25), pt(W*.93, H*.75), (12, 12, 13), -1); mes = "ENE FEB MAR ABR MAY JUN JUL AGO SEP OCT NOV DIC".split(); cols = [[str(b) for b in range(1, 32)], mes, [str(b) for b in range(1, 32)]]
        for c, L in enumerate(cols):
            w, h = W*.27, H*.5; r = np.zeros((int(h), int(w), 3), np.uint8); r[:] = (np.clip(1-np.linspace(-1, 1, int(h))**2*.85, 0, 1)[:, None, None]*np.float32([172, 176, 178])).astype(np.uint8); v = (1-out(q*.9))*18+c*3
            for b in range(-1, 3): o = b-(v % 1); pega(r, T(R, L[int(v+b) % len(L)], h*.24, "#1a1a1c", "condensada", maxw=w*.8), w/2, h*(.5+o*.36), 1)
            r = cv2.blur(r, (1, max(1, int((1-out(q*.9))*h*.14)))); pon(f, r, W*(.085+c*.285), H*.25)
        f = PE.barrel(PE.rgb_split(f, W*.006*(1-q)), .14); return bloque(R, f, X, {"tam": .42, "tams": [1, .3], "x": .5, "entra": "zoom", **p}, g, n)
    f = np.zeros((H, W, 3), np.uint8); C, F = (2, 3) if V else (3, 2); z = 1.25-.4*out(q); w, h = W/C*.94*z, H/F*.94*z
    for a in range(C*F): pon(f, cv2.convertScaleAbs(trata(R, foto(R, elige(M, a), g/R.fps, w, h), "bn"), alpha=.75), W/2+(a % C-(C-1)/2)*W/C*z-w/2, H/2+(a//C-(F-1)/2)*H/F*z-h/2)
    f = acerca(f, 1.15, rz=16*(1-out(q*1.4))); num = X[-1]; d = int("".join(c for c in num if c.isdigit()) or 0); v = int(d*out(q*1.15)); t = f"{v:,}".replace(",", " "); return bloque(R, f, X[:-1]+[t], {"tam": .16, "tams": [.5, 1.], "est": "cursiva", "entra": "seco", "rep": .1, **p}, g, n)
def vineta(W, H, k=.6):
    def mk(): yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); d = np.hypot((xx-W/2)/(W/2), (yy-H/2)/(H/2))/1.414; return cv2.merge([(255*np.clip(1-k*np.clip(d-.2, 0, 1)**1.4*1.5, 0, 1)).astype(np.uint8)]*3)
    return cache(("vin", W, H, k), mk)
def regla_tiempo(R, s, i, k):
    """Regla de años sobre blanco con viñeta: el plano se encoge a tarjeta redondeada, la regla de marcas corre con estela y llega otra tarjeta con el año debajo. p.montaje: arranca con fotos encimadas que caen por golpe y la cámara se aleja ×6."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i); f = cv2.multiply(np.full((H, W, 3), 255, np.uint8), vineta(W, H, .42), scale=1/255); t0 = p.get("montaje", 0); dr = -1 if p.get("atras", False) else 1; X = X or ["1865", "1969"]
    y = H*(.42 if V else .43)
    if t0 and q < t0:
        u = q/t0; z = 1-.62*io(cl((u-.6)/.4)); N = 8; r = rnd("rt", 1); f = desenfoca(f, 0)
        for b in range(min(N, 1+int(u*N*1.5))): e = expo((g-b*n*t0/N/1.5+1)/5); x, yy = (r.uniform(-.24, .24)*W*(1.1 if V else 1), r.uniform(-.24, .24)*H*(.7 if V else 1)); w = U*r.uniform(.5, .66); pega(f, tarjeta(foto(R, elige(M, b), g/R.fps, w, w*.66), 0, rz=r.uniform(-3, 3)), W/2+x*z, y+(H*.07+yy)*z, 1, (1.25-.25*e)*z)
        if g < 2: f = trata(R, f, "quemado")
        return bloque(R, f, p.get("frase") or [], {"tmodo": "linea", "tam": .05, "ancho": .2}, g, int(n*t0), "#ffffff")
    u = cl((q-t0)/(1-t0)); e = io(cl((u-.18)/.55)); v = abs(io(cl((u-.18)/.55+.02))-e); w = U*(.72 if V else .62); h = w*.58; paso = W*(1.25 if V else 1.05); c0 = 1+(W/w*1.02-1)*(1-expo(cl(u/.16)))*(0 if t0 else 1); x = W/2-dr*e*paso
    ry = y+h*.5+U*.17
    for b in range(-60, 120): xx = x+b*paso/40; m = b % 10 == 0; 0 <= xx < W and cv2.line(f, pt(xx, ry-(U*.035 if m else U*.02)), pt(xx, ry+U*.02), (70, 68, 68) if m else (185, 183, 183), max(1, U//(260 if m else 520)), cv2.LINE_AA)
    if v > .003: f = PE.dir_blur(f, min(W*.12, v*W*2.2), 0)
    for b, a in ((0, 0), (1, 1)):
        xx = x+dr*b*paso; z = c0 if b == 0 else 1
        if xx+w*z/2 < 0 or xx-w*z/2 > W: continue
        im = redonda(toma(R, elige(M, -1 if b == 0 else 0), g/R.fps, int(w*min(z, 1.9)), int(h*min(z, 1.9)), 1.04), U*.04); im = borra(im, U*.02*min(1, v*30)) if v > .006 else im; pega(f, im, xx, y+(H/2-y)*(z-1)/max(.01, W/w*1.02-1), 1, max(1, z/1.9)); pega(f, T(R, X[b], U*.085, "#1b1b1f", "sans"), xx, ry+U*.09, cl((1.2-c0)*5))
    return f
def fieltro_(R, W, H, q, adornos=True):
    def mk():
        r = np.random.default_rng(9); U = min(W, H); f = np.full((H, W, 3), hx("#1f7a3c"), np.float32); f += cv2.resize(r.normal(0, 1, (H//2, W//2)).astype(np.float32), (W, H))[..., None]*7; f = np.clip(f, 0, 255).astype(np.uint8); f = cv2.multiply(f, vineta(W, H, .5), scale=1/255)
        if adornos:
            for n_, x, y, z, a in (("placa", .05, .12, .34, 10), ("frasco", .95, .1, .36, 30), ("notas", .96, .82, .4, -20), ("frasco", .04, .85, .32, -40), ("placa", .52, 1.0, .26, 0), ("notas", .5, -.02, .24, 25)):
                t = {"placa": ("#0e2a30", "#9cc3bd", "#f2fbf7"), "frasco": ("#2c1608", "#b06a2c", "#fbe6c8"), "notas": ("#5a4a08", "#ecd24a", "#fff9d8")}[n_]; pega(f, borra(sombra_(gira(solido(n_, U*z, t), a), U*.02), U*.0035), x*W, y*H)
        return f
    return acerca(cache(("fieltro", W, H, adornos), mk), 1.02+.2*q, rz=4*q-1)
def sombra_(r, d):
    a = r[..., 3]; s = cv2.GaussianBlur(np.roll(a, int(d*.6), 0), (0, 0), max(1, d*.6)); A = a[..., None]/255.; return np.dstack([(r[..., :3]*A).astype(np.uint8), np.maximum(a, (s*.55).astype(np.uint8))])
def fichita(R, l, w, col="#d8161c", rz=0):
    """Ficha o carta propia: papel blanco redondeado con símbolo dibujado."""
    def mk():
        h = int(w*1.34); c = np.full((h, int(w), 3), 248, np.uint8); u = str(l); pega(c, T(R, u, w*.42, col, "negra", maxw=w*.8), w/2, h/2); pega(c, T(R, u[:1], w*.17, col, "negra"), w*.14, h*.1); return sombra_(cv2.copyMakeBorder(redonda(c, w*.09), 12, 12, 12, 12, cv2.BORDER_CONSTANT), w*.06)
    return gira(cache(("fch", l, int(w), col), mk), rz)
def fieltro(R, s, i, k):
    """Mesa vista desde arriba. p.modo: capitulo (número y título serif cursiva con dos fichas que giran lento, siempre igual), titulo (rótulo enorme semitransparente y 3 cartas que se avientan una por una cada 8 cuadros), papel (hoja cuadriculada gris; p.que "fotos": 4 instantáneas que caen, "iconos": 4 fichas redondas con dibujo en las esquinas) o cierre (llamado en verde luminoso con sombras de ventana)."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i); mo = p.get("modo", "capitulo")
    if mo == "papel":
        def mk():
            f = papel(R, W, H, "#dcdcde", .35, False); G = U//8
            for x in range(0, W, G): cv2.line(f, (x, 0), (x, H), (202, 200, 200), 1)
            for y in range(0, H, G): cv2.line(f, (0, y), (W, y), (202, 200, 200), 1)
            return f
        f = acerca(cache(("cuad", W, H), mk), 1+.14*q); z = 1+.12*q; ic = p.get("iconos") or ["C16", "H2O", "NaCl", "pH"]
        for b in range(4):
            t = b*n*(.09 if p.get("que") == "fotos" else .14); e = expo((g-t+1)/7)
            if g < t: continue
            if p.get("que", "fotos") == "fotos": w = U*.3; x, y = ((b % 2)-.5)*w*1.12+math.sin(b*2)*w*.12, (b//2-.5)*w*1.2+math.cos(b*3)*w*.1; im = cv2.copyMakeBorder(foto(R, elige(M, b), g/R.fps, w*.88, w*.88), int(w*.06), int(w*.17), int(w*.06), int(w*.06), cv2.BORDER_CONSTANT, value=(244, 246, 246)); pega(f, tarjeta(im, 0, rz=(-7, 5, 4, -5)[b]), W/2+x*z, H*.47+y*z, 1, (1.5-.5*e)*z)
            else: d = U*.2; c = np.full((int(d), int(d), 3), 250, np.uint8); pega(c, T(R, ic[b], d*.3, ("#c23b22", "#2b5f9e", "#22222a", "#1d7a45")[b], "negra", maxw=d*.8), d/2, d/2); pega(f, sombra_(cv2.copyMakeBorder(redonda(c, d/2), 14, 14, 14, 14, cv2.BORDER_CONSTANT), U*.02), W/2+(b % 2-.5)*W*(.44 if not V else .56)*z, H/2+(b//2-.5)*H*(.5 if not V else .34)*z, e, 1.25-.25*e)
        return bloque(R, f, X, {"est": "cursiva", "tam": .13, "inter": .8, **p}, g, n, "#3a393d")
    f = fieltro_(R, W, H, q*(.6 if mo == "cierre" else 1))
    if mo == "titulo":
        f = bloque(R, f, X, {"est": "cursiva", "tam": .36, "alfa": .55, "entra": "seco", "rep": 0, "y": .46, "maxw": .96, **p}, g, n)
        for b in range(3):
            t = 4+b*8; e = expo((g-t+1)/8)
            if g >= t: pega(f, fichita(R, ("1", "2", "3")[b], U*.13, ("#17171a", "#d8161c", "#17171a")[b], (-14, 3, 17)[b]+50*(1-e)), W/2+(b-1)*U*.13+(1-e)*W*.4, H*.57+(1-e)*H*.4, 1)
        return f
    if mo == "cierre":
        def som():
            m = np.full((H, W), 1., np.float32); cv2.fillPoly(m, [np.array([pt(0, H*.1), pt(W, H*.45), pt(W, H*.62), pt(0, H*.3)]), np.array([pt(0, H*.62), pt(W, H*.92), pt(W, H*1.2), pt(0, H*.86)])], .38); return cv2.merge([(cv2.GaussianBlur(m, (0, 0), U*.03)*225).astype(np.uint8)]*3)
        f = cv2.multiply(f, cache(("som", W, H), som), scale=1/255); return bloque(R, f, X, {"tam": .19, "tams": [.55, 1.], "col": "#5cf5bd", "brillo": .05, "rep": .5, **p}, g, n)
    for x, l, c, z in ((-.5, "?", "#17171a", 1), (.5, "!", "#d8161c", -1)): pega(f, fichita(R, l, U*.12, c, z*(18-26*q)), W/2+x*W*(.62 if not V else .72), H*(.36 if x < 0 else .6) if not V else H*(.26 if x < 0 else .68), 1)
    return bloque(R, f, X, {"est": "cursiva", "tam": .24, "tams": [.55]+[1]*5, "inter": .8, "rep": .3, "col": "#dcebdc", **p}, g, n)
def haz_mesas(R, s, i, k):
    """Negro total: se enciende un punto abajo al centro y su haz verde en abanico barre de izquierda a derecha y revela tres mesas idénticas en perspectiva. Dos segundos sin corte."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i); col = np.float32(hx(p.get("color", "#1fae4c"))); ox, oy = W/2, H*(.88 if not V else .74); s_ = 2
    def malla(): yy, xx = np.mgrid[0:H//s_, 0:W//s_].astype(np.float32)*s_; return np.arctan2(xx-ox, oy-yy), np.hypot(xx-ox, yy-oy)/U
    an, d = cache(("hz", W, H), malla); on = expo((g-3)/10); c = -.75+1.05*io(cl((q-.12)/.55)); ab = .1+.95*io(cl((q-.4)/.4)); c = c*(1-io(cl((q-.55)/.3))); w = np.clip((ab-np.abs(an-c))/.05, 0, 1)*np.clip(1.25-d*.95, 0, 1); f = np.zeros((H//s_, W//s_, 3), np.float32); f += w[..., None]*col*.36*on
    def mesas():
        a = np.zeros((H//s_, W//s_, 3), np.uint8)
        for x, y, z in ((-.46, .5, 1), (.0, .34, 1.12), (.46, .54, .96)):
            cx, cy, r = (ox+x*U*(.95 if not V else .72))/s_, (oy-y*U*.86)/s_, U*.17*z/s_; cv2.line(a, pt(cx, cy), pt(cx, cy+r*.9), (70, 78, 74), max(3, int(r*.1))); cv2.ellipse(a, pt(cx, cy+r*.9), pt(r*.4, r*.1), 0, 0, 360, (60, 66, 62), -1, cv2.LINE_AA); cv2.ellipse(a, pt(cx, cy+r*.08), pt(r, r*.36), 0, 0, 360, (26, 40, 66), -1, cv2.LINE_AA); cv2.ellipse(a, pt(cx, cy), pt(r, r*.36), 0, 0, 360, (40, 62, 96), -1, cv2.LINE_AA); cv2.ellipse(a, pt(cx, cy), pt(r*.9, r*.31), 0, 0, 360, (46, 118, 62), -1, cv2.LINE_AA); cv2.ellipse(a, pt(cx, cy), pt(r*.8, r*.27), 0, 0, 360, (150, 200, 165), 1, cv2.LINE_AA); [cv2.circle(a, pt(cx+r*.4*b, cy-r*.02), max(1, int(r*.05)), (190, 200, 205), -1, cv2.LINE_AA) for b in (-1, 0, 1)]
        return a.astype(np.float32)
    f += cache(("hzm", W, H), mesas)*.72*np.clip(w*2.6+.02, 0, 1.25)[..., None]*on; f = cv2.resize(np.clip(f, 0, 255).astype(np.uint8), (W, H)); cv2.ellipse(f, pt(ox, oy), pt(U*.045*on, U*.022*on), 0, 0, 360, (245, 255, 248), -1, cv2.LINE_AA); return bloque(R, halo(f, .2, .02), X, p, g, n)
def mesa_cenital(R, s, i, k):
    """Mesa verde cenital en cuarto negro con sombras de ventana y una silla por lado; cada respaldo lleva rotulado un invitado (la de abajo, la marca). p.a: a qué silla salta la cámara en cada corte (-1 = general, 0 arriba, 1 derecha, 2 izquierda)."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i); a = _lis(p.get("a") or [-1, 0, 1, -1], s.get("j", 0), -1); S = int(max(W, H)*1.35); X = (X+["", "", ""])[:3]
    def mk():
        f = np.full((S, S, 3), 13, np.uint8); c = S/2; m = U*.27; rw, rh = (m*.82, m*1.2) if V else (m*1.25, m*.72)
        def silla(x, y, rz, t):
            w, h = m*.5, m*.42; z = np.zeros((int(h), int(w), 4), np.uint8); q_ = redonda(np.full((int(h), int(w), 3), 46, np.uint8), m*.1); b = redonda(np.full((int(h*.42), int(w), 3), 66, np.uint8), m*.06); z = q_; pega_ = np.zeros((int(h), int(w), 3), np.uint8); im = q_[..., :3].copy(); im[:b.shape[0]] = b[..., :3]; pega(im, T(R, t, h*.2, "#e8eae8", "sans", maxw=w*.86), w/2, h*.21); r = np.dstack([im, q_[..., 3]]); r = gira(cv2.copyMakeBorder(r, 6, 6, 6, 6, cv2.BORDER_CONSTANT), rz); pega(f, r, x, y)
        silla(c, c-rh-m*.18, 0, X[0]); silla(c+rw+m*.18, c, -90, X[1]); silla(c-rw-m*.18, c, 90, X[2]); silla(c, c+rh+m*.18, 0, mm(R)["marca"])
        o = np.zeros((S, S), np.uint8); r_ = int(min(rw, rh)*.96)
        for col, e in (((30, 26, 24), 1.08), ((58, 70, 96), 1.03), (hx("#0c8f5a"), .95)):
            z = redonda(np.zeros((int(2*rh*e), int(2*rw*e), 3), np.uint8)+np.uint8(col), r_*e); pega(f, z, c, c)
        cv2.ellipse(f, pt(c, c), pt(rw*.62, rh*.62), 0, 0, 360, (120, 205, 150), max(1, U//360), cv2.LINE_AA)
        for b, (x, y, l) in enumerate(((-.5, -.2, "?"), (-.4, .1, "1"), (.45, .15, "2"), (.3, -.3, "!"))): pega(f, fichita(R, l, m*.13, "#17171a" if b % 2 else "#d8161c", b*37-20), c+x*rw, c+y*rh)
        pega(f, T(R, mm(R)["marca"], m*.09, "#d6f5e4", "negra"), c, c+rh*.36); L = np.zeros((S, S), np.float32); cv2.ellipse(L, pt(c, c), pt(rw*1.3, rh*1.6), 0, 0, 360, 1., -1); L = cv2.GaussianBlur(cv2.resize(L, (S//8, S//8)), (0, 0), m/22); L = cv2.resize(L, (S, S))*.95+.12; k_ = np.ones((S, S), np.float32); [cv2.fillPoly(k_, [np.array([pt(0, S*y), pt(S, S*(y+.3)), pt(S, S*(y+.37)), pt(0, S*(y+.07))])], .55) for y in (.18, .36, .54)]; return np.clip(f*(L*cv2.GaussianBlur(k_, (0, 0), m*.04))[..., None], 0, 255).astype(np.uint8)
    B = cache(("mesac", W, H, tuple(X)), mk); m = U*.27; rw, rh = (m*.82, m*1.2) if V else (m*1.25, m*.72); cx, cy, z = [(0, 0, 1.0 if not V else 1.4), (0, -rh-m*.05, 1.9), (rw+m*.02, 0, 1.8), (-rw, 0, 1.8)][a+1 if a >= 0 else 0]; z *= 1.02+.07*i/max(1, s["dur"]-1); f = cv2.warpAffine(B, np.float32([[z, 0, W/2-(S/2+cx)*z], [0, z, H/2-(S/2+cy)*z]]), (W, H), borderValue=(10, 10, 10)); r = rnd("pol", 1)
    if a < 0: [cv2.circle(f, pt(r.random()*W, r.random()*H), 1, (120, 190, 150), -1) for b in range(int(24*q))]
    return halo(f, .22)

# ───────── objetos con volumen, planetas, globos ─────────
def pieza(R, s, i, k):
    """Objeto de porcelana con volumen flotando. p.solido (planeador, timon, tunel, torre, rey, vaina, bidon, frasco, notas, placa); p.modo: caida (gira y se aleja sobre negro con gotas de cristal; entra en negativo), pantalla (la toma se vuelve pantalla desenfocada que se aleja y la pieza sube en primer plano), nicho (sobre tarima en nicho cálido con haz cenital) o blanco (solo, sobre blanco puro; p.cuantos por corte)."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i); mo = p.get("modo", "caida"); so = p.get("solido", "vaina"); so = so if isinstance(so, list) else [so]; j = s.get("j", 0)
    if mo == "caida":
        f = np.zeros((H, W, 3), np.uint8); r = rnd("got", 1); z = p.get("z", 1.15)-.35*out(q); 
        for b in range(9): x, y = r.random()*W, (r.random()+q*.14)*H % H; d = U*r.uniform(.02, .07); c = np.zeros((int(d*2.4),)*2+(3,), np.uint8); m = c.shape[0]/2; cv2.circle(c, pt(m, m), int(d), (90, 60, 40), -1, cv2.LINE_AA); cv2.circle(c, pt(m-d*.3, m-d*.3), int(d*.35), (255, 235, 220), -1, cv2.LINE_AA); cv2.ellipse(c, pt(m, m), pt(d, d), 0, 20, 150, (120, 90, 235), max(1, int(d*.1)), cv2.LINE_AA); cv2.ellipse(c, pt(m, m), pt(d, d), 0, 190, 300, (230, 200, 90), max(1, int(d*.1)), cv2.LINE_AA); c = cv2.GaussianBlur(c, (0, 0), max(.8, d*.08)); y0, x0 = int(y-m), int(x-m); a, b_, c_, d_ = max(0, x0), max(0, y0), min(W, x0+c.shape[1]), min(H, y0+c.shape[0]); c_ > a and d_ > b_ and f[b_:d_, a:c_].__setitem__(slice(None), cv2.add(f[b_:d_, a:c_], c[b_-y0:d_-y0, a-x0:c_-x0]))
        pega(f, gira(solido(so[0], U*.95, p.get("tono")), p.get("rz", 14)*(1-out(q))-8), W/2+U*.02, H*(.44 if V else .5)+U*.06*q, 1, z); f = halo(f, .45, .03)
        if p.get("neg", True) and g < 5: b = 255-f; y = H*.5; h = H*(.02+.1*g); b[int(y-h):int(y+h)] = f[int(y-h):int(y+h)]; f = b
        return bloque(R, f, X, p, g, n)
    if mo == "pantalla":
        e = io(cl(q*1.6)); osc = p.get("osc_pantalla"); z = 1.0-.22*e; f = np.full((H, W, 3), 6, np.uint8); w, h = W*z, H*z; im = np.full((int(h), int(w), 3), (24, 20, 18), np.uint8) if osc else foto(R, M[0], g/R.fps, w, h, 1.04)
        if osc and X:
            b = expo((q-.42)/.2); t = T(R, " ".join(X[:1]).upper(), U*.12, "#eef3f7", "fina", brillo=.14, maxw=w*.8); pega(im, t, w/2, h*.42, max(0, b)); X = X[1:]; c = int(U*.05*max(0, b)); [cv2.line(im, pt(w*x, h*.42-U*.09), pt(w*x, h*.42+U*.09), (90, 90, 92), 1) for x in (.06, .94)]
        im = desenfoca(im, U*.016*e) if not osc else im; pon(f, im, W/2-w/2, H/2-h/2); so_ = solido(so[0], U*1.05, p.get("tono") or (["#050506", "#26262a", "#b9bcc4"] if not osc else ["#3a3a3e", "#d8dade", "#ffffff"]), U*.012*(1-e) if not osc else U*.004); y = H*(1.35-.52*expo(cl(q*2.2))) if not osc else H*(.86+.5*io(cl((q-.7)/.3))); pega(f, so_, W*(p.get("x_pieza", .5)), y-(U*.12 if osc else 0), 1, 1 if not osc else .9); return bloque(R, f, X, {"y": .5, **p}, g, n)
    if mo == "nicho":
        def mk():
            f = np.zeros((H, W, 3), np.float32); yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); c = np.float32(hx(p.get("color", "#b0562c"))); a = W*(.5-.36) if not V else W*.1; b = W-a; t, d = (H*.14, H*.82) if not V else (H*.26, H*.68); f[:] = c*.16; r = np.random.default_rng(2); v = cv2.GaussianBlur(np.repeat(r.normal(0, 1, (H, 1)), W, 1).astype(np.float32), (0, 0), 3)*30; f[int(t):int(d), int(a):int(b)] = c*.36; f += (v*.35)[..., None]; w = np.clip(1-np.abs(xx-W/2)/(U*(.1+.34*np.clip((yy-t)/(d-t), 0, 1))), 0, 1)*np.clip((yy-t)/(U*.05), 0, 1)*(yy < d)*np.clip(1.25-(yy-t)/(d-t)*.55, 0, 1.2); f += w[..., None]*np.float32([110, 170, 235])*.36; f[int(d):] = np.where((np.abs(xx-W/2)[int(d):] < U*.5)[..., None], c*.55, c*.2); return cv2.GaussianBlur(np.clip(f, 0, 255).astype(np.uint8), (0, 0), 2)
        f = cache(("nicho", W, H, p.get("color")), mk).copy(); d = H*(.82 if not V else .68); cv2.ellipse(f, pt(W/2, d-U*.02), pt(U*.2, U*.035), 0, 0, 360, (12, 22, 40), -1, cv2.LINE_AA); pega(f, solido(so[0], U*.42, p.get("tono") or ["#1c0a04", "#8a3c1a", "#f3bd84"]), W/2, d-U*.185); r = rnd("polvo", 2); [cv2.circle(f, pt(W/2+(r.random()-.5)*U*.5, H*(.2+.6*((r.random()+q*.1) % 1))), 1, (150, 200, 245), -1) for _ in range(46)]
        f = acerca(halo(f, .3), lente(p, q)[0] if p.get("cam") else 1+.6*io(q), .5, .62); return bloque(R, f, X, p, g, n)
    c = int(_lis(p.get("cuantos"), j, 1)); f = np.full((H, W, 3), 253, np.uint8); e = expo((i+2)/5); z = _lis(p.get("ztam"), j, .55); dx = _lis(p.get("dxs"), j, 0)
    for b in range(c): x = W/2+dx*W+(b-(c-1)/2)*U*.6*(1 if not V else .7); pega(f, sombra_(solido(so[(b+int(_lis(p.get("cual"), j, 0))) % len(so)], U*z, _lis(p.get("tonos"), b+int(_lis(p.get("cual"), j, 0)), None)), U*.02), x+(1-e)*U*.1*(1 if b else -1), H*(.46 if V else .5), 1, .9+.1*e)
    return bloque(R, f, X, p, g, n, "#141416") if j >= p.get("texto_desde", 0) else f
def piezas_numeradas(R, s, i, k):
    """Tres piezas de porcelana numeradas flotando en negro, cada una con su halo de color y rótulo mono: sirven de índice. p.de y p.a: vista de salida y de llegada de la cámara (0 = las tres, 1, 2, 3); entre una y otra vuela con desenfoque. p.entrada "gris": nace en negativo gris."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i); N = p.get("nombres") or ["Planeador", "Control", "Túnel"]; S = p.get("solidos") or ["planeador", "timon", "tunel"]; C = p.get("cols3") or ["#e6dc9a", "#e8a9a9", "#c8d2e6"]; P = [(-.62, .1, .62), (.66, .22, .5), (0, -.04, 1.)] if not V else [(-.1, -.62, .7), (.12, .68, .6), (0, 0, 1.)]; vis = [(0, 0, .82), (P[0][0], P[0][1]+(.02 if not V else 0), 1.75), (P[1][0], P[1][1], 2.), (P[2][0], P[2][1], 1.15)]
    A, Z = vis[p.get("de", 0)], vis[p.get("a", 0)]; e = io(cl(q*1.5)) if p.get("de", 0) != p.get("a", 0) else 0; x, y, z = (A[b]+(Z[b]-A[b])*e for b in range(3)); z *= 1.12-.12*out(q) if p.get("de", 0) == 0 == p.get("a", 0) else 1+.03*q; f = np.zeros((H, W, 3), np.uint8); L = U*(1 if not V else .8); act = p.get("a", 0) if e > .5 or p.get("de", 0) == p.get("a", 0) else p.get("de", 0)
    for b in (0, 1, 2):
        px = L*.84*P[b][2]*z; xx, yy = W/2+(P[b][0]*(1 if not V else 1)-x)*L*z*1.02, H*(.5 if not V else .45)+(P[b][1]-y)*L*z*.82+math.sin(g*.06+b*2)*U*.008
        if abs(xx-W/2) > W/2+px or abs(yy-H/2) > H/2+px: continue
        fo = (act and act != b+1); bl = U*.013 if fo else 0; pq = max(40, int(min(px, U*1.2)/60)*60); r = solido(S[b], pq, ["#050507", "#%02x%02x%02x" % tuple(int(v*.62) for v in hx(C[b])[::-1]), C[b]], bl); pega(f, r, xx, yy, .75 if fo else 1, px/pq); tx = xx+px*.42; al = 0 if fo else 1
        if al: t = T(R, str(b+1), U*.05*max(.8, z*.7), C[b], "mono", brillo=.2); tx = min(tx, W*.93-U*.05); pega(f, t, tx, yy-px*.3, 1, an="l"); act == b+1 and (lambda l, r_: pega(f, r_, min(tx, W*.95-r_.shape[1]), yy-px*.3+U*.075, 1, an="l"))(0, T(R, N[b][:max(0, int((g-n*.35)/1.5))+0] or " ", U*.062, C[b], "mono", brillo=.18))
    v = abs(io(cl((q+.02)*1.5))-e)*math.hypot(Z[0]-A[0], Z[1]-A[1])*L*z if e else 0; f = PE.dir_blur(f, min(U*.14, v*1.1), math.degrees(math.atan2(-(Z[1]-A[1]), Z[0]-A[0]))) if v > U*.012 else f; f = halo(f, .3, .025)
    if p.get("entrada") == "gris" and q < .25: u = cl(q/.25); f = cv2.addWeighted(cv2.convertScaleAbs(255-f, alpha=.62), 1-u**3, f, u**3, 0)
    return f
def planeta_(R, W, H, q, sem=""):
    """Dos planetas en B/N con grano: uno asoma arriba-izquierda y otro abajo con filo muy luminoso."""
    s_ = 2; w, h = max(8, W//s_), max(8, H//s_)
    def mk(): yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); return xx/w, yy/h, np.random.default_rng(3).normal(0, 1, (h, w)).astype(np.float32)
    xx, yy, r = cache(("plm", w, h), mk); ar = h/w; f = np.zeros((h, w), np.float32)
    k = .62 if ar > 1 else .55; cy2 = 1.06+(.75 if ar > 1 else 1.15)/ar*.62; R2 = 1.12 if ar > 1 else 1.3; d = np.hypot(xx-.62-.02*q, (yy-(.61+.01*q if ar > 1 else .74))*ar-R2); f = np.where(d < R2, np.clip(1.06-(R2-d)/(.42 if ar > 1 else .2), 0, 1)**1.25*np.clip(1.5-abs(xx-.4)*.9, .3, 1.3), np.exp(-(d-R2)*38)*.16)
    R1 = .95 if ar > 1 else 1.2; d1 = np.hypot(xx-.15+.02*q, (yy-(.40-.008*q if ar > 1 else .24))*ar+R1); f = np.maximum(f, np.where(d1 < R1, np.clip(1-(R1-d1)/.62, 0, 1)*np.clip(1.05-xx*.95, 0, 1)*.78, 0)); f = np.clip(f*255+r*2.2*(f > .02), 0, 255).astype(np.uint8); return cv2.resize(cv2.merge([f]*3), (W, H), interpolation=cv2.INTER_LINEAR)
def planetas(R, s, i, k):
    """Estribillo: dos planetas en B/N con filo luminoso, deriva muy lenta, y el texto chico en el hueco. p.cometas: un planeta y tres trazos con punta redonda que caen en diagonal casi quietos y al final arman el logo de tres barras."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i)
    if not p.get("cometas"): return bloque(R, planeta_(R, W, H, q), X, {"tmodo": "uno", "y": .5, "tam": .054, "est": "fina", "entra": "seco", **p}, g, n)
    f = planeta_(R, W, H, q); f[:int(H*.42)] = 0; t = cl((q-p.get("t_logo", .77))/.09); L = [(.80, .17), (.90, .25), (.98, .2)] if V else [(.68, .12), (.78, .2), (.86, .14)]; e = io(t); col = (240, 240, 240)
    for b, (x, y) in enumerate(L):
        x, y = W*(x-.12*q), H*(y+.07*q); tx, ty = W/2+(b-1)*U*.05, H*(.44 if V else .4); x, y = x+(tx-x)*e, y+(ty-y)*e; l, w = U*(.13-.06*e), max(1.5, U*(.003+.017*e)); a = math.radians(60-15*e); dx, dy = math.cos(a)*l, -math.sin(a)*l; N = 14
        for z in range(N): u = z/N; c = (1-u)*(1-e)+e; cv2.line(f, pt(x+dx*u, y+dy*u), pt(x+dx*(u+1/N), y+dy*(u+1/N)), tuple(int(v*c) for v in col), max(1, int(w)), cv2.LINE_AA)
        if e < .6: cv2.circle(f, pt(x, y), max(2, int(U*.006)), (255, 255, 255), -1, cv2.LINE_AA)
    if e > .9: pega(f, T(R, mm(R)["marca"], U*.045, "#f4f4f4", "sans"), W/2, H*(.5 if V else .53), cl((q-.88)*12))
    return bloque(R, f, X, {"tmodo": "uno", "y": .5, "tam": .054, "est": "fina", "entra": "seco", **p}, g, int(n*p.get("t_logo", .77))) if e <= 0 else f
def globo(R, s, i, k):
    """Globo terráqueo. p.modo alambre: esfera de líneas verdes que gira sobre negro con palabras de distinto tamaño alrededor; trama: globo de puntos azules sobre papel con una palabra enorme encima; planeta: punto azul muy chico entre estrellas con texto mono."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i); mo = p.get("modo", "alambre"); cx, cy = W*p.get("cx", .5), H*p.get("cy", .5 if not V else .44)
    if mo == "planeta":
        e = expo(g/8); f = estrellas(R, W, H, q); r = U*(.05+.55*(1-e)); t = np.zeros((max(8, int(2*r)),)*2+(3,), np.uint8); yy, xx = np.mgrid[-1:1:complex(0, t.shape[0]), -1:1:complex(0, t.shape[1])].astype(np.float32); lo = xx*2.1+g*.01; ti = np.sin(lo*2.3+yy*3)+np.sin(lo*4.1-yy*2+1)*.7+np.cos(yy*6+lo)*.4; nu = np.sin(lo*7+yy*11+np.sin(lo*5)*2)*np.cos(yy*9-lo*3); t = np.where((ti > .55)[..., None], np.float32([62, 104, 96]), np.float32([168, 96, 36])); t = np.where((nu > .45)[..., None], 236, t); a = np.clip((1-np.hypot(xx, yy))*r*.7, 0, 1); im = np.clip(t*np.clip(1.25-.7*(xx*.6+yy*.4+.3), .1, 1.3)[..., None]*np.float32([1.1, 1., .95]), 0, 255); pega(f, np.dstack([im, a*255]).astype(np.uint8), W/2, H*(.43 if not V else .42)); return bloque(R, halo(f, .35, .01), X, {"tmodo": "tecleo", "est": "mono", "y": .6 if not V else .5, "tam": .045, **p}, g, n)
    r = U*p.get("r", .26 if mo == "alambre" else .4)*(1.5-.5*out(q*2) if mo == "alambre" else 1+.05*q); gi = g*.05
    if mo == "trama":
        f = liso(R, "blanco", q, W, H); d = max(5, int(U*.013)); rr = int(r/d)
        for y in range(-rr, rr+1):
            for x in range(-rr, rr+1):
                h = (x*x+y*y)*d*d/r/r
                if h < 1: zz = math.sqrt(1-h); lo = math.atan2(x*d/r, zz)+gi; la = y*d/r; t = math.sin(lo*2+la*3)+math.sin(lo*3.3-la*2+1)*.8+math.cos(la*5+lo)*.5; c = (190, 90, 30) if t > .25 else (232, 178, 120); cv2.circle(f, pt(cx+x*d, cy+y*d), max(1, int(d*(.46 if t > .25 else .3)*(.55+.45*zz))), c, -1, cv2.LINE_AA)
        return bloque(R, f, X, p, g, n, "#101013")
    f = np.zeros((H, W, 3), np.uint8); col = hx(p.get("color", "#12c46a")); c = np.zeros_like(f); th = max(1, U//500); u = np.linspace(-math.pi/2, math.pi/2, 40); ti = .35
    def tr(la, lo): x, y, z = np.cos(la)*np.sin(lo), np.sin(la), np.cos(la)*np.cos(lo); y, z = y*math.cos(ti)-z*math.sin(ti), y*math.sin(ti)+z*math.cos(ti); return np.stack([cx+x*r, cy-y*r], 1).astype(np.int32), z
    for b in range(12): P, z = tr(u, np.full_like(u, b*math.pi/6+gi)); [cv2.line(c, tuple(P[a]), tuple(P[a+1]), tuple(int(v*(1 if z[a] > 0 else .3)) for v in col), th, cv2.LINE_AA) for a in range(39)]
    v = np.linspace(0, 2*math.pi, 60)
    for la in np.linspace(-1.2, 1.2, 7): P, z = tr(np.full_like(v, la), v+gi); [cv2.line(c, tuple(P[a]), tuple(P[a+1]), tuple(int(w*(1 if z[a] > 0 else .3)) for w in col), th, cv2.LINE_AA) for a in range(59)]
    cv2.circle(c, pt(cx, cy), int(r), col, th*2, cv2.LINE_AA); f = halo(cv2.add(f, c), 1.1, .02); L = p.get("sitios") or [(.2, .22, .07), (.22, .36, .05), (.76, .32, .19), (.77, .53, .19), (.2, .72, .07), (.48, .82, .06)]
    if V: L = [(.36, .165, .09), (.5, .165, .09), (.5, .24, .2), (.5, .63, .2), (.32, .7, .09), (.64, .7, .09)]
    f = acerca(f, 1, rz=-17*(1-out(q*2)))
    if q < .3 and p.get("neg", True) and g > 0: z = cv2.convertScaleAbs(255-f, alpha=.7); f = z if q < .24 else cv2.addWeighted(z, .4, f, .6, 0)
    for b, w in enumerate(" ".join(X).split()[:len(L)]):
        e = g-n*.75*b/len(L)
        if e >= 0: x, y, t = L[b]; tr_ = T(R, w, U*t, "#ffffff" if q >= .24 else "#101013", "negra" if t > .1 else "sans", sombra=0, maxw=W*(.46 if not V else .84)); pega(f, borra(tr_, max(0, 3-e)*U*.004), x*W, y*H, min(1, .5+e*.2))
    return f

# ───────── retículas, lentes, líneas ─────────
def reticula3d(R, s, i, k):
    """Retícula en perspectiva verde grisácea con figuras de alambre rojo en los bordes; el cuadro central late en blanco, luego se vuelve rojo translúcido o tarjeta (p.centro: blanco|rojo|tarjeta); palabras mono en casillas o en escalera roja; la cámara endereza ~21°."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i); ce = p.get("centro", "blanco"); C, F = (5, 7) if V else (7, 5); c = int(U/(3.4 if V else 2.9)); BW, BH = C*c, F*c
    def mk():
        f = np.zeros((BH, BW, 3), np.uint8); r = rnd("ret", 1)
        for a in range(C*F): x, y = a % C, a//C; b = r.randint(-7, 7); cv2.rectangle(f, (x*c, y*c), ((x+1)*c, (y+1)*c), (104+b, 104+b, 88+b) if (x+y) % 2 else (72+b, 70+b, 58+b), -1)
        for x in range(C+1): cv2.line(f, (x*c, 0), (x*c, BH), (150, 152, 136), 1, cv2.LINE_AA)
        for y in range(F+1): cv2.line(f, (0, y*c), (BW, y*c), (150, 152, 136), 1, cv2.LINE_AA)
        rj = (70, 60, 225); mx, my = C//2, F//2; E = [(mx-(1 if V else 2), my+(2 if V else 1), "torre"), (mx+(1 if V else 2), my-(2 if V else 1), "planeador"), (mx-(1 if V else 2), my-(2 if V else 1), "timon"), (mx+(1 if V else 2), my+(2 if V else 1), "tunel")]
        for x, y, so in E: a = solido(so if so != "torre" else "tunel", c*.6)[..., 3]; b = solido(so if so != "torre" else "planeador", c*.6); gg = cv2.morphologyEx(cv2.cvtColor(b[..., :3], cv2.COLOR_BGR2GRAY), cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)); al = cv2.max(cv2.morphologyEx(b[..., 3], cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)), cv2.convertScaleAbs(gg, alpha=4)); pega(f, np.dstack([np.full(b.shape[:2]+(3,), rj, np.uint8), al]), (x+.5)*c, (y+.5)*c)
        return f
    f = cache(("ret3", W, H), mk).copy(); mx, my = C//2, F//2; x0, y0 = mx*c, my*c; la = .75+.25*math.sin(g*.5); cc = p.get("color", "#e01818")
    if ce == "blanco" or ce == "rojo" and q < .45: cv2.rectangle(f, (x0, y0), (x0+c, y0+c), tuple(int(250*la) for _ in range(3)), -1)
    elif ce == "rojo": z = f[y0:y0+c, x0:x0+c]; z[:] = cv2.addWeighted(z, .5, np.full_like(z, (150, 160, 240)), .5, 0); cv2.rectangle(f, (x0, y0), (x0+c, y0+c), hx(cc), 3)
    elif ce == "tarjeta": e = expo((g+1)/8); w = int(c*(1+3*(1-e))); t = np.full((w, w, 3), hx("#0d2039"), np.uint8); pega(t, T(R, X[0], w*.3, "#ffffff", "negra", maxw=w*.86), w/2, w/2); pon(f, t, x0+c/2-w/2, y0+c/2-w/2)
    ws = X if ce != "tarjeta" else []; L = {"rojo": [(-1, -1), (0, -1), (-1, 0), (0, 0), (0, .36)], "blanco": [(.75, -1.05), (.8, -.66), (.85, -.27), (.9, .12)]}.get(ce, []); L = L if not V else {"rojo": [(-1, -2), (0, -2), (0, -1), (0, 0), (0, .36)], "blanco": [(-.5, -2.0), (-.5, -1.68), (-.5, -1.36), (-.5, -1.04)]}.get(ce, [])
    for b, w in enumerate(ws[:len(L)]):
        t = b*n*.6/len(ws)
        if g < t or (ce == "blanco" and g-t < 4 and g % 2): continue
        rj = ce == "blanco" or b >= 3; pega(f, T(R, w, c*(.34 if ce == "blanco" else .2 if b < 3 else .2), cc if rj else "#f4f4f4", "mono" if ce != "blanco" else "condensada", brillo=.06, maxw=c*(1.6 if ce == "blanco" else .92)), x0+c*(L[b][0]+.5)+(c*.5 if ce == "blanco" else 0), y0+c*(L[b][1]+(.5 if b < 3 or ce == "blanco" else .32)))
    e = out(q*1.5); Q = PE.quad(BW, BH, W, H, 1.02*(1+.1*q if ce == "rojo" else 1.12-.1*e), 0, 0, p.get("giro", 21)*(1-e)+2, 16-6*e, 6*(1-e), box=(BW, BH)); f = PE.warp(f, Q, W, H); return cv2.multiply(PE.tilt_dof(halo(f, .16), .5, "y", .5, .5), vineta(W, H, .5), scale=1/255)
def lente_barril(R, s, i, k):
    """Texto que se teclea dentro de un círculo claro con viñeta negra y lente de barril: al centro va normal y hacia los bordes se ensancha; el último carácter deja estela. p.antes: tarjeta azul con la cifra y un trazo ámbar durante esa fracción."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i); t0 = p.get("antes", 0)
    if t0 and q < t0:
        f = duotono(cv2.merge([np.tile(np.linspace(60, 120, W).astype(np.uint8), (H, 1))]*3), ["#0c1c30", "#3a5876"]); f = bloque(R, f, X[:1], {"tam": .2, "entra": "zoom"}, g, int(n*t0)); e = io(cl(q/t0*1.6)); P = np.array([pt(W/2+U*.2*(2*u-1), H/2+U*(.13+.05*math.sin(math.pi*u))) for u in np.linspace(0, max(.02, e), 30)]); cv2.polylines(f, [P], False, (30, 160, 245), int(U*.014), cv2.LINE_AA); return f
    X = X[1:] if t0 else X; g0 = g-int(n*t0); n0 = n*(1-t0); rojo = p.get("fondo") == "rojo"; l = X[0]; v = min(len(l), int(g0*max(.5, len(l)/(n0*.55)))+1)
    def fon(): yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); d = np.hypot((xx-W/2)/(W*(.58 if not V else .66)), (yy-H/2)/(H*(.76 if not V else .5))); a = np.clip((1.02-d)*9, 0, 1)*np.clip(1.08-.6*d**2, 0, 1.01); return np.clip(a[..., None]*np.float32(hx(p.get("color", "#e00a14")) if rojo else (247, 247, 247)), 0, 255).astype(np.uint8)
    f = cache(("lenf", W, H, rojo), fon).copy()
    if p.get("aro") and g0 < 4: f = np.full_like(f, (20, 10, 8)); cv2.circle(f, pt(W/2, H/2), int(U*(.3+.12*g0)), hx("#e00a14"), int(U*.05), cv2.LINE_AA); return cv2.GaussianBlur(f, (0, 0), U*.01)
    px = U*p.get("tam", .1); Ls = [l] if not V or len(l) < 14 else [" ".join(a) for a in renglones(R, l, px, "sans", W*.7)]; lay = np.zeros((H, W, 3), np.uint8); c = 0; mw = W*(.46 if len(l) > 12 or V else .72)
    for b, z in enumerate(Ls):
        a = z[:max(0, v-c)]; c += len(z)+1; q_ = min(1, mw/max(1, T(R, z, px, est="sans").shape[1]))
        if a: r = T(R, a+("|" if v < len(l) and b == len(Ls)-1 or g0//5 % 2 and v >= len(l) and b == len(Ls)-1 else ""), px*q_, "#ffffff", "sans"); full = T(R, z, px*q_, "#ffffff", "sans").shape[1]; x = W/2-(r.shape[1] if not p.get("fijo") else full)/2; pega(lay, r, x, H/2+(b-(len(Ls)-1)/2)*px*1.15, an="l")
    def mapa(): yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); x = (xx-W/2)/(W*.5); return ((x*(1-.5*np.abs(x)**1.5))*W*.5+W/2), yy
    mxx, myy = cache(("lenm", W, H), lambda: tuple(v.astype(np.float32) for v in mapa())); lay = cv2.remap(lay, mxx, myy, cv2.INTER_LINEAR)
    if g0 < n0*.6: lay = cv2.addWeighted(lay, 1, PE.dir_blur(lay, U*.07, 0), .5, 0)
    return cv2.add(cv2.multiply(f, 255-lay, scale=1/255), cv2.convertScaleAbs(lay, alpha=.045))
def plano_tecnico(R, s, i, k):
    """Planos técnicos de línea fina centrados con cotas propias: N cuadros en negro sobre blanco y 1 en blanco sobre negro (p.ritmo 4+1); cada corte cambia la vista. p.inicia "negro" invierte; p.codigo pone renglones de código detrás."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i); j = s.get("j", 0); a = grupo(s, i, p)[0] if p.get("mapa") else j; neg = (p.get("inicia") == "negro") ^ (s["dur"] <= 2 and j % 2 == 1); so = ["planeador", "timon", "tunel"][a % 3]
    def mk():
        f = np.full((H, W, 3), 250, np.uint8); d = int(U*(.78 if a % 2 == 0 else .62)); b = solido(so, d); lin = cv2.adaptiveThreshold(cv2.GaussianBlur(cv2.cvtColor(b[..., :3], cv2.COLOR_BGR2GRAY), (0, 0), .8), 255, cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY_INV, 9, 3); lin = cv2.max(cv2.bitwise_and(lin, b[..., 3]), cv2.morphologyEx(b[..., 3], cv2.MORPH_GRADIENT, np.ones((2, 2), np.uint8))); 
        if a % 2: lin = lin[:, ::-1]
        L = lambda x0, y0, x1, y1, w=1: cv2.line(f, pt(x0, y0), pt(x1, y1), (60, 58, 56), w, cv2.LINE_AA); cx, cy = W/2, H*(.5 if not V else .46); pega(f, np.dstack([np.full(lin.shape+(3,), 24, np.uint8), lin]), cx, cy); r = d*.5; TT = lambda t, x, y, z=.028: pega(f, T(R, t, U*z, "#2a2a2c", "mono"), x, y)
        L(cx-r, cy+r*.86, cx+r, cy+r*.86); L(cx-r, cy+r*.8, cx-r, cy+r*.92); L(cx+r, cy+r*.8, cx+r, cy+r*.92); TT(("12.3 m", "2.7 m", "1.8 m")[a % 3], cx, cy+r*.94); L(cx+r*1.08, cy-r*.6, cx+r*1.08, cy+r*.6); TT(("1.9 m", "3.1 m", "0.4 m")[a % 3], cx+r*1.08+U*.07, cy); cv2.circle(f, pt(cx, cy), int(r*.93), (190, 188, 186), 1, cv2.LINE_AA)
        for z in np.linspace(-1.1, 1.1, 9): L(cx+z*r*.04, cy-r*1.02+abs(z)*3, cx+z*r*.04, cy-r*.97, 1); L(cx-r*1.1, cy+z*r*.7, cx-r*1.06, cy+z*r*.7)
        x, y = W*.06, H*(.86 if not V else .74); cv2.rectangle(f, pt(x, y), pt(x+U*.42, y+U*.1), (60, 58, 56), 1); TT("VISTA "+"ABC"[a % 3]+"  1:40", x+U*.2, y+U*.034); TT(("PLANEADOR", "TIMÓN DOBLE", "TÚNEL")[a % 3], x+U*.2, y+U*.072); return f
    f = cache(("plt", a, W, H), mk); z = 1.02+.04*q if a < 4 else 1.02-.3*cl(i/12); f = acerca(f, z, borde=cv2.BORDER_REPLICATE)
    if p.get("codigo"):
        B = np.full((H, W, 3), (20, 17, 15), np.uint8); r = rnd("cod", 1); [pega(B, T(R, " "*r.randint(0, 6)+r.choice(["alfa = ala.angulo", "if empuje > peso:", "for k in costillas:", "sube += k * vel**2", "return perfil(x)", "tunel.mide(ala[3])"]), U*.034, r.choice(["#7fb7d9", "#d9b27f", "#8fd99a", "#d97f9b"]), "mono"), W*.05+(b % 2)*W*.45, U*.05*(b//2)+U*.03, an="l") for b in range(2*int(H/(U*.05)))]; w = int(U*.62); im = cv2.resize(f, None, fx=w/H if not V else w/W, fy=w/H if not V else w/W, interpolation=cv2.INTER_AREA); yc = int(im.shape[0]*(.46 if V else .5)); im = im[max(0, yc-w//2):yc+w//2, max(0, im.shape[1]//2-w//2):im.shape[1]//2+w//2]; pega(B, tarjeta(im), W/2, H/2); f = B
    f = 255-f if neg else f; return bloque(R, f, X, p, g, n, "#ffffff" if neg else "#141416")
def lineas(R, s, i, k):
    """Figuras de línea fina. p.modo: marana (red nerviosa roja y blanca que tiembla), nodos (red con nodos y empuje a túnel), radial (aro de cientos de líneas con hueco negro) o emblema (hélice en tubo de luz roja con rayos en ángulo recto)."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i); mo = p.get("modo", "marana"); f = np.zeros((H, W, 3), np.uint8); cx, cy = W/2, H/2; ac = hx(p.get("color") or mm(R)["acento"]); r = rnd("lin", s.get("esc", k)); t = g//2
    if mo == "marana":
        rr = rnd("lin", t//2)
        for b in range(230): a, d = r.random()*6.28, r.random()**.5; P = [pt(cx+math.cos(a+u*r.uniform(.5, 1.6))*U*.62*d*(1.35 if not V else .75)+rr.uniform(-1, 1)*U*.012, cy+math.sin(a+u*r.uniform(.5, 1.6))*U*.62*d*(1 if not V else 1.3)+rr.uniform(-1, 1)*U*.012) for u in np.linspace(0, .16+.3*r.random(), r.randint(3, 6))]; P = [(x+r.randint(-U//26, U//26), y+r.randint(-U//26, U//26)) for x, y in P]; c = ac if b % 5 < 2 else (225, 225, 230) if b % 5 == 2 else (90, 88, 96); cv2.polylines(f, [np.array(P)], False, c, 1 if b % 4 else 2, cv2.LINE_AA)
    elif mo == "nodos":
        z = 1+1.2*io(q); P = [(cx+math.cos(a)*U*d*z*(1.2 if not V else .8), cy+math.sin(a)*U*d*z) for a, d in ((r.random()*6.28, .14+.6*r.random()) for _ in range(80))]; [cv2.line(f, pt(cx+math.cos(a)*U*.16*z, cy+math.sin(a)*U*.16*z), pt(cx+math.cos(a)*U*1.1*z, cy+math.sin(a)*U*1.1*z), (96, 96, 100), max(2, U//200), cv2.LINE_AA) for a in np.arange(0, 6.28, .3927)]
        for a, b in enumerate(P): 
            for c in sorted(P, key=lambda o: math.hypot(o[0]-b[0], o[1]-b[1]))[1:4]: cv2.line(f, pt(*b), pt(*c), (150, 150, 154), 1, cv2.LINE_AA)
            cv2.rectangle(f, pt(b[0]-U*.012, b[1]-U*.012), pt(b[0]+U*.012, b[1]+U*.012), (225, 225, 228), -1 if a % 3 else 1)
        for b in range(1, 7): cv2.circle(f, pt(cx, cy), int(U*.12*b*z*(1+.1*q)), (150, 150, 156), max(2, U//170), cv2.LINE_AA)
    elif mo == "radial":
        z = 1+.5*q; N = 420
        for b in range(N): a = 6.2832*b/N+q*.25; r1, r2 = U*.12*z, U*(.3+.34*r.random()**2)*z; l = r.uniform(.25, 1); cv2.line(f, pt(cx+math.cos(a)*r1, cy+math.sin(a)*r1), pt(cx+math.cos(a+.05)*r2, cy+math.sin(a+.05)*r2), tuple(int(225*l) for _ in range(3)), 1, cv2.LINE_AA)
        for b in (.3, .45, .62): cv2.ellipse(f, pt(cx, cy), pt(U*b*z, U*b*z), 0, g*3*b, g*3*b+230, (170, 170, 172), 1, cv2.LINE_AA)
    else:
        cl_ = ac if g > 1 else (240, 240, 60); f[:] = 255 if g < 2 else 0; e = expo((g-1)/8); y = H*(.45 if not V else .43); d = U*.22; tw = max(2, int(U*.008)); 
        for sg in (1, -1): P = np.array([pt(cx+sg*(d*u*math.cos(.5)-d*.24*math.sin(math.pi*u)**.8*b*math.sin(.5)), y-sg*(d*u*math.sin(.5)+d*.24*math.sin(math.pi*u)**.8*b*math.cos(.5))) for b in (1, -.35) for u in (np.linspace(.08, 1, 20) if b == 1 else np.linspace(1, .08, 20))]); cv2.fillPoly(f, [P], cl_, cv2.LINE_AA) if q > .4 else cv2.polylines(f, [P], True, cl_, tw, cv2.LINE_AA)
        cv2.circle(f, pt(cx, y), int(U*.028), cl_, tw, cv2.LINE_AA)
        if q > .3:
            pega(f, T(R, X[0] if X else "", U*.075, "#%02x%02x%02x" % cl_[::-1], "sans"), cx, y+U*.29, e); u = cl((q-.45)/.4)
            for b in range(8): x0 = cx+(b-3.5)*U*.06; y1 = y+U*.36+U*.1*min(1, u*2); x1 = x0+(b-3.5)*U*.2*max(0, 2*u-1); u > 0 and cv2.polylines(f, [np.array([pt(x0, y+U*.36), pt(x0, y1), pt(x1, y1)])], False, cl_, max(1, tw//3), cv2.LINE_AA)
        return halo(f, .9, .02) if g > 1 else f
    f = halo(f, .45, .012); return bloque(R, f, X, p, g, n)
def figura_puntos(R, s, i, k):
    """Figuras hechas de puntos de luz. p.modo: silueta (contorno de partículas que se deshace a la izquierda y parpadea cuadro a cuadro con negro, código de barras y blanco), manos (dos manos de puntos que se acercan), esfera (puntos con agujas y rayos; cambia de polaridad por corte), polvo (nube blanca que explota desde el centro), focos (anillo de luces con rayos) o lluvia (cuadritos que se ordenan en cruz con mira roja)."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i); mo = p.get("modo", "silueta"); cx, cy = W/2, H/2; f = np.zeros((H, W, 3), np.uint8); r = np.random.default_rng(PE.hash_estable(str(s.get("esc", k))+mo) % 9999); tin = ["#02040c", "#8fa6cc", "#ffffff"]
    def puntos(x, y, b, z=1):
        L = np.zeros((H, W), np.uint8); x, y = x.astype(int), y.astype(int); o = (x >= 1) & (x < W-2) & (y >= 1) & (y < H-2); x, y, b = x[o], y[o], np.clip(b[o]*255, 0, 255).astype(np.uint8); L[y, x] = np.maximum(L[y, x], b); return cv2.dilate(L, np.ones((z, z), np.uint8)) if z > 1 else L
    z1 = max(2, U//360)
    if mo == "silueta":
        pa = p.get("guion") or ["fig", "fig", "negro", "barras", "negro", "fig", "blanco", "negro", "fig", "ruido"]; st = pa[min(len(pa)-1, int(q*len(pa)*1.0))] if not p.get("seguido") else "fig"
        if q > p.get("fin", .8): st = "negro"
        if st == "blanco": f[:] = 250
        elif st == "barras":
            x = 0; 
            while x < W: w = int(r.integers(2, max(4, W//24))); f[:, x:x+w] = 245 if r.random() < .5 else 0; x += w
        elif st != "negro":
            m = persona(M); a = cache(("sil", str(m and m["src"]), W, H), lambda: np.stack(np.where(cv2.morphologyEx(cv2.resize(mate(R, m, 0, W, H, .8, 0, .06), (W//2, H//2)), cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)) > 90), 1)*2) if m else np.zeros((1, 2)); N = 9000; P = a[r.integers(0, len(a), N)]; d = np.abs(r.normal(0, 1, N)); x = P[:, 1]+r.normal(0, 1, N)*U*.008-d*np.clip((W*.52-P[:, 1])/W*3, 0, 1)*U*.16*(1+q)+np.sin(g+d*5)*U*.004; y = P[:, 0]+r.normal(0, 1, N)*U*.008; L = puntos(x, y, 1.1-.35*d, z1); f = cv2.merge([L]*3); yy = int(H*(.2+.5*((g*.13) % 1))); xx = int(W*(.3+.5*((g*.21) % 1))); f[yy:yy+2] = 150; f[:, xx:xx+2] = 150
            if st == "ruido": f = cv2.max(f, np.repeat(np.random.default_rng(g).integers(0, 90, (H//3+1, W//3+1, 1)), 3, 2).astype(np.uint8).repeat(3, 0).repeat(3, 1)[:H, :W])
        return bloque(R, halo(f, .5, .01) if st != "blanco" else f, X, p, g, n, "#141416" if st == "blanco" else "#ffffff")
    if mo == "manos":
        def mano():
            m = np.zeros((300, 520), np.uint8); L = lambda a, b, w: cv2.line(m, a, b, 255, w, cv2.LINE_AA); L((0, 190), (190, 170), 96); cv2.ellipse(m, (225, 165), (92, 66), -8, 0, 360, 255, -1)
            for a, b, c, w in (((270, 128), (370, 108), (468, 122), 27), ((290, 152), (390, 146), (450, 170), 26), ((286, 178), (372, 184), (424, 212), 25), ((268, 200), (340, 214), (380, 240), 22), ((205, 120), (262, 74), (330, 66), 27)): L(a, b, w); L(b, c, w-5)
            return m
        m = cache("manomma", mano); e = 1-expo(q*1.1); P = 9 if U < 900 else 11; z = U*.0021*(1.6 if V else 1.9); w_, h_ = int(520*z), int(300*z); a = cv2.resize(m, (w_//P, h_//P), interpolation=cv2.INTER_AREA); S = cv2.GaussianBlur(a, (0, 0), 2)
        for lado in (0, 1):
            b, sg = (a, S) if not lado else (a[:, ::-1], S[:, ::-1]); yy, xx = np.where(b > 80); bri = (sg[yy, xx]/255.)**1.5*(.55+.45*np.sin(xx*.35+yy*.6+g*.12)); x = xx*P+(W*.47-w_-e*W*.25 if not lado else W*.53+e*W*.25); y = yy*P+H*.5-h_*.55+(U*.05 if lado else -U*.02)+np.where(r.random(len(yy)) < .05, q*U*.12, 0); f = cv2.max(f, cv2.merge([puntos(x, y, .3+bri, max(3, P//2+1))]*3))
        f = duotono(halo(f, .35, .012), tin); return bloque(R, f, X, p, g, n)
    if mo == "esfera":
        N = 900; ph = np.arccos(1-2*(np.arange(N)+.5)/N); th = np.pi*(1+5**.5)*np.arange(N)+q*.9; ra = U*.23*p.get("z", 1)*(1.15-.2*q); x, y, zz = np.sin(ph)*np.cos(th), np.cos(ph), np.sin(ph)*np.sin(th); o = zz > -.1; L = np.zeros((H, W), np.uint8)
        for a in range(0, 70): an = a*.0898+q*.2; l = ra*(1.35+1.3*((a*37) % 11)/11); cv2.line(L, pt(cx, cy), pt(cx+math.cos(an)*l*1.7, cy+math.sin(an)*l*1.7), 46+((a*53) % 60), max(1, U//360), cv2.LINE_AA)
        L = cv2.GaussianBlur(L, (0, 0), U*.004); cv2.circle(L, pt(cx, cy), int(ra), 16, -1, cv2.LINE_AA)
        for a, b, c in zip(x[o], y[o], zz[o]): cv2.circle(L, pt(cx+a*ra, cy+b*ra), max(1, int(U*.0075*(.4+.6*max(0, c)))), int(90+165*max(0, c)), -1, cv2.LINE_AA)
        f = halo(cv2.merge([L]*3), .5, .02); inv = _lis(p.get("polos"), s.get("j", 0), 0); f = cv2.convertScaleAbs(255-f, alpha=.78) if inv else f; T_ = p.get("por_corte"); X = _lis(T_, s.get("j", 0), X) if T_ else X; return bloque(R, f, X, {"tmodo": "linea", "ancho": .62, "tam": .05, **p}, i if T_ else g, s["dur"] if T_ else n, "#17171a" if inv else "#ffffff")
    if mo == "lluvia":
        N = 130; e = io(cl(q*1.7)); x0, y0 = r.random(N)*W, r.random(N)*H; h = np.arange(N) % 2 == 0; t = r.random(N); x1, y1 = np.where(h, t*W, cx), np.where(h, cy*1.16, t*H); f = vista(R, s, i, p) if M[0] else f; f = cv2.convertScaleAbs(f, alpha=.6)
        for a in range(N): d = U*.008*(1.8-e); x, y = x0[a]+(x1[a]-x0[a])*e, y0[a]+(y1[a]-y0[a]+(1-e)*0)*e; cv2.rectangle(f, pt(x-d/2, y-d/2), pt(x+d/2, y+d/2), (235, 225, 220), -1)
        f = cv2.addWeighted(f, e, desenfoca(f, U*.012), 1-e, 0) if e < 1 else f; b = cl((q-.45)/.2); c = np.zeros_like(f); cv2.circle(c, pt(cx, cy*1.16), int(U*.02*b), (70, 110, 255), -1, cv2.LINE_AA); f = cv2.add(f, cv2.add(c, cv2.convertScaleAbs(desenfoca(c, U*.045), alpha=4)))
        if b > 0: w = U*(.2-.12*b); [(cv2.line(f, pt(cx+sx*w, cy*1.16+sy*w), pt(cx+sx*w*.5, cy*1.16+sy*w), (240, 240, 245), 2), cv2.line(f, pt(cx+sx*w, cy*1.16+sy*w), pt(cx+sx*w, cy*1.16+sy*w*.5), (240, 240, 245), 2)) for sx in (-1, 1) for sy in (-1, 1)]
        return bloque(R, f, X, {"tmodo": "linea", "ancho": .5, "tam": .05, **p}, g, n)
    if mo == "focos" or (mo == "polvo" and p.get("focos_hasta") and q < p["focos_hasta"]):
        L = np.zeros((H//2, W//2), np.float32); c = (W//4, H//4); z = .75+.5*q
        for a in range(8): an = a*.785+q*.9; x, y = c[0]+math.cos(an)*U*.19*z, c[1]+math.sin(an)*U*.19*z; cv2.ellipse(L, pt(x, y), pt(U*.032*z, U*.013*z), math.degrees(an), 0, 360, 1., -1, cv2.LINE_AA)
        f = cv2.merge([np.clip(L*255, 0, 255).astype(np.uint8)]*3); o = f.copy(); 
        for a in range(6): f = cv2.addWeighted(f, 1, acerca(o, 1+.14*(a+1), borde=cv2.BORDER_CONSTANT), .55*(1-a/6), 0)
        f = duotono(cv2.resize(cv2.GaussianBlur(f, (0, 0), 2), (W, H)), tin); return bloque(R, f, X, p, g, n)
    N = 15000; t0 = p.get("focos_hasta", 0); u = (q-t0)/(1-t0); an = r.random(N)*6.283; v = r.random(N)**.55; w = 1+.5*np.sin(an*3+2)+.35*np.sin(an*7); rr = U*(.06+.62*out(u*1.2))*v*w; x, y = cx+np.cos(an+.5*v)*rr*(1 if V else 1.25)+np.sin(rr*.03+an*4)*U*.02, cy+np.sin(an+.5*v)*rr+np.cos(rr*.025+an*3)*U*.02; L = puntos(x, y, (1.15-v)*(1.05-.3*u), z1); f = cv2.merge([L]*3); f = duotono(halo(f, 1.1, .015), tin); f0 = bloque(R, f.copy(), X, p, g, n); return cv2.addWeighted(f0, .8, cv2.max(f0, f), .2, 0)
def rejilla_luces(R, s, i, k):
    """Rejilla de luces que se aleja: mosaico blanco (2 cuadros) → barras (1) → retícula (1) → 5×3 ventanitas que lanzan rayos volumétricos hacia afuera sobre negro."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i); C, F = (3, 5) if V else (5, 3); z = {0: 9., 1: 5., 2: 3.4, 3: 2.2}.get(g, 1.12-.22*q); f = np.zeros((H//2, W//2, 3), np.uint8); w, h = W/2, H/2; r = rnd("rej", 2)
    for a in range(C*F): d = U*(.032 if (a+a//C) % 2 else .05)*z*.5; x, y = w/2+(a % C-(C-1)/2)*w*.225*z*(1 if not V else 1.35), h/2+(a//C-(F-1)/2)*h*(.34 if not V else .2)*z; l = r.randint(170, 255) if g > 3 else 255; cv2.rectangle(f, pt(x-d, y-d if g != 2 else -9), pt(x+d, y+d if g != 2 else h+9), (l, l, int(l*.96)), -1)
    if g < 4: return cv2.resize(f, (W, H))
    o = cv2.GaussianBlur(f, (0, 0), 1.2); acc = o.astype(np.float32)
    for a in range(9): acc += acerca(o, 1+.045*(a+1), borde=cv2.BORDER_CONSTANT).astype(np.float32)*.2*(1-a/9)
    f = np.clip(acc*np.float32([1., .95, .82]), 0, 255).astype(np.uint8); f = cv2.resize(cv2.GaussianBlur(f, (0, 0), .8), (W, H)); return bloque(R, halo(f, .35, .03), X, p, g, n)
def tinta_crece(R, s, i, k):
    """Masa blanca de filamentos que nace al centro sobre negro y extiende hilos ramificados hasta los bordes en 3 s; el texto negro va encima de lo blanco."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i); w, h = W//2, H//2
    def mk():
        t = np.full((h, w), 9., np.float32); r = np.random.default_rng(12); c = (w/2, h/2); st = [(c[0]+math.cos(a)*U*.05, c[1]+math.sin(a)*U*.05, a+r.normal(0, .2), .08, 7.) for a in np.linspace(0, 6.283, 34, endpoint=False)]
        while st:
            x, y, a, d, e = st.pop(); vivo = True
            while vivo and d < 1.15:
                a += r.normal(0, .16); nx, ny = x+math.cos(a)*7, y+math.sin(a)*7; an = max(1, int(e*(1.15-d))); m = np.zeros_like(t); x0, y0, x1, y1 = [int(v) for v in (min(x, nx)-an-2, min(y, ny)-an-2, max(x, nx)+an+3, max(y, ny)+an+3)]; x0, y0, x1, y1 = max(0, x0), max(0, y0), min(w, x1), min(h, y1)
                if x1 <= x0 or y1 <= y0: break
                z = np.full((y1-y0, x1-x0), 0, np.uint8); cv2.line(z, pt(x-x0, y-y0), pt(nx-x0, ny-y0), 255, an, cv2.LINE_AA); t[y0:y1, x0:x1] = np.where(z > 60, np.minimum(t[y0:y1, x0:x1], d), t[y0:y1, x0:x1]); x, y = nx, ny; d += 7/(U*.52)*r.uniform(.8, 1.1)
                if r.random() < .075 and e > 1.6 and len(st) < 200: st.append((x, y, a+r.choice((-1, 1))*r.uniform(.4, .9), d, e*.62))
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); no = cv2.resize(cv2.GaussianBlur(r.normal(0, 1, (h//6, w//6)).astype(np.float32), (0, 0), 2)*4, (w, h)); d = np.hypot(xx-w/2, yy-h/2)/(U*.5); t = np.minimum(t, np.where(d < .75, d*1.05+no*.09, 9)); tx = cv2.GaussianBlur(np.abs(cv2.resize(r.normal(0, 1, (h//2, w//2)).astype(np.float32), (w, h))), (0, 0), 1.2); return t, tx
    t, tx = cache(("tinta", W, H), mk); u = .1+.62*q**.8; a = np.clip((u-t)*26, 0, 1); L = a*np.clip(.62+.42*np.clip((u-t)*2.5, 0, 1)-tx*.2, 0, 1.02)*255; f = cv2.resize(np.clip(L, 0, 255).astype(np.uint8), (W, H), interpolation=cv2.INTER_CUBIC); f = duotono(halo(acerca(cv2.merge([f]*3), 1+.15*q), .3, .02), p.get("duo") or ["#03060f", "#f4f6fb"]); return bloque(R, f, X, {"tmodo": "uno", "tam": .08, "maxw": .5, **p}, g, n, "#0a0a0d")
def constelacion(R, s, i, k):
    """Punto luminoso central con estrellas que se encienden al nombrarlas (p.modo puntos) o esferas translúcidas en niebla gris con la central brillante (esferas)."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i); cx, cy = W/2, H*(.5 if not V else .44); r = rnd("cons", 3)
    if p.get("modo") == "esferas":
        yy = np.linspace(0, 1, H, dtype=np.float32)[:, None]; f = cv2.merge([np.broadcast_to((14+44*np.exp(-((yy-.55)/.35)**2)), (H, W)).astype(np.uint8)]*3)
        for b in range(9): d = U*(.11 if b == 0 else r.uniform(.05, .1)); x, y = (cx, cy) if b == 0 else (W*r.uniform(.08, .92), H*r.uniform(.16, .84)); z = 1.12-.12*q; c = np.zeros((int(2.6*d),)*2+(4,), np.uint8); m = c.shape[0]//2; yy_, xx_ = np.mgrid[-1.3:1.3:complex(0, c.shape[0]), -1.3:1.3:complex(0, c.shape[0])]; dd = np.hypot(xx_, yy_); l = np.clip(.35+.65*np.clip(-(xx_*.5+yy_*.7), 0, 1)+(1. if b == 0 else 0), 0, 1); c[..., :3] = (l*250)[..., None].astype(np.uint8); c[..., 3] = (np.clip((1-dd)*d*.4, 0, 1)*(235 if b == 0 else 130)+np.clip(1.3-dd, 0, 1)*(150 if b == 0 else 0)*(dd >= 1)).astype(np.uint8); pega(f, c, cx+(x-cx)*z, cy+(y-cy)*z, 1, z)
        return bloque(R, halo(f, .35), X, p, g, n)
    f = np.zeros((H, W, 3), np.uint8); e = io(cl(q*2)); ra = U*(.24-.17*e); cv2.circle(f, pt(cx, cy), int(ra), (255, 255, 255), -1, cv2.LINE_AA); f = halo(f, .9, .05); N = int(p.get("n") or 9)
    for b in range(N*6):
        if q > .3+.6*(b/(N*6)): a, d = r.random()*6.28, U*r.uniform(.14, .55); c = 255 if b < N else r.randint(60, 150); cv2.circle(f, pt(cx+math.cos(a)*d, cy+math.sin(a)*d*(1.3 if V else .8)), max(1, int(U*(.007 if b < N else .002))), (c, c, c), -1, cv2.LINE_AA)
    return bloque(R, f, X, p, g, n)
def visor(R, s, i, k):
    """Vista de visor. p.modo: dial (brújula circular abajo a la izquierda y anillo de menú al centro; cada corte cambia de modo de imagen: p.imagen = lista de tratamientos), cajas (cajas de seguimiento con números que cambian) o laminas (láminas técnicas azules en marco reticulado)."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i); mo = p.get("modo", "dial"); t = _lis(p.get("imagen"), s.get("j", 0), ""); f = vista(R, s, i, {**p, "cam": p.get("cam") or {"z": [1.05, 1.25]}}); f = trata(R, f, t) if t and t != "verde" else duotono(f, p.get("duo") or ["#02201f", "#17a39a", "#c9fff2"]) if t == "verde" else f; th = max(1, U//500); w_ = (225, 235, 232)
    if mo == "cajas":
        if p.get("color"): f = PE.grade(f, {"stops": [(0, "#0a0406"), (.55, p["color"]), (1, "#ffdcd6")], "mix": .85})
        r = rnd("caj", s.get("esc", k)); r2 = rnd("caj2", g//2)
        for b in range(26): x, y, d = r.random()*W, H*(.3+.6*r.random()), U*r.uniform(.03, .09); x += math.sin(g*.1+b)*U*.01; cv2.rectangle(f, pt(x, y), pt(x+d*.7, y+d), (235, 230, 232), 1); pega(f, T(R, str(r2.randint(6200, 6299)), U*.02, "#f3eef0", "mono"), x, y-U*.014, .9, an="l")
        return bloque(R, f, X, p, g, n)
    if mo == "laminas":
        f = np.full((H, W, 3), (14, 6, 3), np.uint8); G = U//14; [cv2.line(f, (x, 0), (x, H), (44, 26, 16), 1) for x in range(0, W, G)]; [cv2.line(f, (0, y), (W, y), (44, 26, 16), 1) for y in range(0, H, G)]; j = s.get("j", 0); L = [(b, .28) for b in range(3)] if j == 0 else [(j % 3, .8)]
        for a, (b, z) in enumerate(L):
            px = U*z*(1.05+.2*q)*(1 if j or not V else .95); r = solido(("planeador", "tunel", "timon")[b], px); im = cv2.cvtColor(r[..., :3], cv2.COLOR_BGR2GRAY); ed = cv2.morphologyEx(cv2.GaussianBlur(im, (0, 0), 1), cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)); g_ = cv2.add(cv2.convertScaleAbs(im, alpha=.3), cv2.convertScaleAbs(ed, alpha=3)); g_ = cv2.convertScaleAbs(ed, alpha=5) if j >= 2 else g_; c = PE.grade(cv2.merge([g_]*3), {"stops": [(0, "#050d1c"), (.5, "#5b7fbe"), (1, "#eaf2ff")], "mix": 1}); x, y = (W/2+(a-1)*U*.36*(1 if not V else 0), H/2+((a-1)*U*.34 if V else 0)) if j == 0 else (W/2, H/2); pega(f, np.dstack([c, r[..., 3]]), x, y); j == 0 and cv2.rectangle(f, pt(x-U*.165, y-U*.165), pt(x+U*.165, y+U*.165), (150, 120, 90), 1)
        return bloque(R, halo(f, .4), X, p, g, n)
    x, y, r = (W*.17, H*.79, U*.12) if not V else (W*.22, H*.7, U*.13); o = f.copy(); cv2.circle(o, pt(x, y), int(r), (10, 14, 14), -1, cv2.LINE_AA); f = cv2.addWeighted(o, .55, f, .45, 0); cv2.circle(f, pt(x, y), int(r), w_, th, cv2.LINE_AA); a0 = math.radians(20*math.sin(g*.07))
    for b in range(36): a = b*math.pi/18+a0; l = .86 if b % 3 else .76; cv2.line(f, pt(x+math.cos(a)*r*l, y+math.sin(a)*r*l), pt(x+math.cos(a)*r*.95, y+math.sin(a)*r*.95), w_, th, cv2.LINE_AA)
    for b, c in enumerate("NESO"): a = b*math.pi/2-math.pi/2+a0; pega(f, T(R, c, r*.24, "#eef6f3", "sans"), x+math.cos(a)*r*.6, y+math.sin(a)*r*.6)
    cv2.fillPoly(f, [np.array([pt(x, y-r*.36), pt(x-r*.12, y+r*.16), pt(x+r*.12, y+r*.16)])], (60, 80, 240), cv2.LINE_AA)
    if q < .62: c = (W/2, H*.48); [cv2.ellipse(f, pt(*c), pt(U*z, U*z), b*90+8+g, 0, 74, w_, max(1, int(U*.012*(1.2-z))), cv2.LINE_AA) for z in (.13, .165) for b in range(4)]
    for b, l in enumerate(X[:2]): yy = H*(.14 if not V else .17)+b*U*.055; pega(f, T(R, l, U*.036, "#e6f5ef", "mono"), W*(.93 if not V else .9), yy, an="r"); cv2.rectangle(f, pt(W*(.93 if not V else .9)-U*.22, yy+U*.022), pt(W*(.93 if not V else .9)-U*.22+U*.22*(.5+.4*math.sin(g*.08+b*2)), yy+U*.028), w_, -1)
    return f

# ───────── papel, libros, páginas ─────────
def mural(R, s, i, k):
    """Mural de papel blanco lleno de grabados a tinta (ala, poleas, balanza, ojo, montaña, columna, árbol, engranes, manuscrito) con una palabra cursiva enorme; la cámara atraviesa la palabra y llega a una carpeta chica. p.inverso lo recorre al revés y termina en «?» gigante con parpadeo."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i); inv = p.get("inverso"); w_, h_ = int(W*1.25), int(H*1.25)
    def mk():
        f = papel(R, w_, h_, "#efeeec", .3, False); r = rnd("mur", 4); C = (52, 50, 50); L = lambda P, c=False, w=1: cv2.polylines(f, [np.array([pt(*a) for a in P])], c, C, w, cv2.LINE_AA)
        def som(P, d): [L([(P[0]+d*z, P[1]+d*z*.3), (P[0]+d*z+d*.35, P[1]+d*.55+d*z*.3)]) for z in np.linspace(0, 1, 9)]
        def dib(t, x, y, d):
            if t == 0: [L([(x-d, y+z), (x-d*.3, y-d*.35+z*.9), (x+d*.5, y-d*.28+z*.8), (x+d, y+d*.05+z*.4)]) for z in np.linspace(0, d*.4, 7)]; [L([(x-d+2*d*z, y-d*.2+d*.1*z), (x-d+2*d*z+d*.05, y+d*.3)]) for z in np.linspace(.1, .9, 9)]
            elif t == 1: cv2.circle(f, pt(x, y), int(d*.42), C, 2, cv2.LINE_AA); [cv2.circle(f, pt(x, y), int(d*z), C, 1, cv2.LINE_AA) for z in (.36, .1)]; [L([(x+math.cos(a)*d*.1, y+math.sin(a)*d*.1), (x+math.cos(a)*d*.36, y+math.sin(a)*d*.36)]) for a in np.linspace(0, 6.28, 9)]; L([(x-d*.42, y), (x-d*.42, y+d)]); L([(x+d*.42, y), (x+d*.42, y+d*.8)]); cv2.rectangle(f, pt(x+d*.28, y+d*.8), pt(x+d*.56, y+d*1.05), C, 1)
            elif t == 2: L([(x, y-d*.6), (x, y+d*.7)], w=2); L([(x-d*.7, y-d*.42), (x+d*.7, y-d*.5)], w=2); [(L([(x+a*d*.7, y-d*.46), (x+a*d*.7-d*.25, y+d*.15), (x+a*d*.7+d*.25, y+d*.15)], True), cv2.ellipse(f, pt(x+a*d*.7, y+d*.15), pt(d*.27, d*.1), 0, 0, 180, C, 1, cv2.LINE_AA)) for a in (-1, 1)]; L([(x-d*.3, y+d*.7), (x+d*.3, y+d*.7)], w=2)
            elif t == 3: [cv2.ellipse(f, pt(x, y+d*.3), pt(d*.75, d*.55), 0, 205, 335, C, 2, cv2.LINE_AA), cv2.ellipse(f, pt(x, y-d*.3), pt(d*.75, d*.55), 0, 25, 155, C, 2, cv2.LINE_AA)]; cv2.circle(f, pt(x, y), int(d*.24), C, 2, cv2.LINE_AA); cv2.circle(f, pt(x, y), int(d*.1), C, -1, cv2.LINE_AA); [L([(x+math.cos(a)*d*.1, y+math.sin(a)*d*.1), (x+math.cos(a)*d*.23, y+math.sin(a)*d*.23)]) for a in np.linspace(0, 6.28, 22)]
            elif t == 4: P = [(-1, .5), (-.6, -.05), (-.45, .1), (-.05, -.65), (.2, -.2), (.35, -.38), (1, .5)]; L([(x+a*d, y+b*d) for a, b in P], w=2); [L([(x+a*d, y+b*d), (x+a*d+d*.16+z*d*.05, y+b*d+d*(.3+z*.1))]) for a, b in P[1:6] for z in range(5)]
            elif t == 5: [cv2.rectangle(f, pt(x-d*a, y+b*d), pt(x+d*a, y+(b+c)*d), C, 1) for a, b, c in ((.42, -.7, .1), (.34, -.6, .08), (.34, .6, .08), (.44, .68, .12))]; [L([(x+z*d, y-d*.52), (x+z*d*1.08, y+d*.6)]) for z in np.linspace(-.27, .27, 8)]
            elif t == 6: L([(x-d*.08, y+d*.8), (x-d*.05, y), (x-d*.3, y-d*.4)], w=3); L([(x-d*.05, y), (x+d*.3, y-d*.45)], w=2); [cv2.circle(f, pt(x+r.uniform(-.5, .5)*d, y-d*.4+r.uniform(-.35, .3)*d), int(d*r.uniform(.05, .14)), C, 1, cv2.LINE_AA) for _ in range(34)]
            elif t == 7: a = np.linspace(0, 6.283, 145); ra = d*(.5+.07*np.sign(np.sin(a*12))); L(list(zip(x+np.cos(a)*ra, y+np.sin(a)*ra)), True, 2); cv2.circle(f, pt(x, y), int(d*.15), C, 2, cv2.LINE_AA); a = np.linspace(0, 6.283, 97); ra = d*(.28+.05*np.sign(np.sin(a*8))); L(list(zip(x+d*.72+np.cos(a)*ra, y+d*.32+np.sin(a)*ra)), True, 1)
            elif t == 8: [cv2.ellipse(f, pt(x, y), pt(d*.6, d*.6*z), 20, 0, 360, C, 1, cv2.LINE_AA) for z in (1, .3, .62)]; cv2.circle(f, pt(x+d*.5, y-d*.22), int(d*.08), C, -1, cv2.LINE_AA)
            else:
                for b in range(6):
                    xx = x-d; P = []
                    while xx < x+d*r.uniform(.6, 1): P.append((xx, y+b*d*.24+math.sin(xx*.6/d*20)*d*.05*r.uniform(.3, 1.4))); xx += d*.035
                    L(P)
        C2, F2 = (4, 7) if V else (7, 4); o = [9, 0, 2, 9, 1, 3, 7, 8, 4, 9, 5, 6, 9, 7]
        for a in range(C2*F2): x, y = (a % C2+.5)/C2*w_, (a//C2+.5)/F2*h_; dib(o[a % len(o)], x+r.uniform(-.2, .2)*w_/C2, y+r.uniform(-.2, .2)*h_/F2, min(w_/C2, h_/F2)*r.uniform(.5, .74))
        return f
    B = cache(("mural", W, H), mk); u = 1-q if inv else q; te = .5
    if inv and q > .62:
        e = expo((q-.62)/.2); f = acerca(cv2.resize(B, (W, H), interpolation=cv2.INTER_AREA), 1.05); f = bloque(R, f, ["?"], {"est": "prensa", "tam": 1.1, "entra": "seco"}, g, n, "#0b0b0c"); j = int((q-.62)*n); f = 255-f if j in (0, 2, 4) else f; return cv2.multiply(f, vineta(W, H, .4+1.1*cl((q-.78)/.22)), scale=1/255) if q > .78 else f
    z = 1+.16*cl(u/te) if u < te else 1.16+.45*expo((u-te)/.16)+.35*(u-te); f = cv2.warpAffine(B, np.float32([[z/1.25, 0, W/2-w_/2*z/1.25], [0, z/1.25, H/2-h_/2*z/1.25]]), (W, H), flags=cv2.INTER_AREA if z < 1.2 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
    c = cl((u-.12)/.1)*U*(.045*z/1.1+.02); fo = np.full((max(4, int(c*2)), max(4, int(c*1.6)), 3), hx("#c9a368"), np.uint8); cv2.rectangle(fo, (0, 0), (int(c*.8), max(1, int(c*.18))), hx("#e0be88"), -1); pega(f, tarjeta(fo), W/2, H/2) if c > 3 else None
    if X:
        zw = 1+.05*u/te if u < te else 1+60*cl((u-te)/.14)**3
        if zw < 34: r = letra(R, X[0], U*min(1.4, (.4 if not V else .34)*min(zw, 3.2)), "#0d0d0f", "cursiva"); r = PE.fit_w(r, W*.86) if zw < 1.2 else r; zz = max(1, zw/3.2); e = expo((g+1)/8) if not inv else 1; (pega(f, r, W/2, H/2, e) if zz == 1 else pega(f, r, W/2+U*.2*(zz-1), H/2, 1, min(zz, 6))) if zz < 6 else None
    return PE.zoom_blur(f, .16, 5) if te < u < te+.1 else f
def carpeta(R, s, i, k):
    """Carpeta manila con clip abierta en 3D: a la izquierda la tapa con texto apilado, a la derecha hoja con bocetos y una foto montada que contiene video. p.mov: abre, entra (gira y se mete en la foto hasta llenar el cuadro) o sale (al revés)."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i); mo = p.get("mov", "abre"); LW, LH = (int(W*1.0), int(H*.96)) if not V else (W, H); fw, fh, fx, fy = (.36, .43, .72, .47) if not V else (.7, .24, .5, .36)
    def mk():
        f = np.full((LH, LW, 3), (228, 230, 231), np.uint8); r = np.random.default_rng(5); C = np.float32(hx("#c9a872")); a = np.ones((LH, LW, 3), np.float32)*C; a += cv2.GaussianBlur(r.normal(0, 1, (LH, LW)).astype(np.float32), (0, 0), 1)[..., None]*9; sh = np.linspace(-1, 1, LW, dtype=np.float32)[None, :, None]; a *= 1-.35*np.exp(-(sh/.05)**2) if not V else 1; f = np.clip(a, 0, 255).astype(np.uint8); x0, x1, y0, y1 = ((.52, .96, .05, .95) if not V else (.07, .93, .16, .97)); hj = papel(R, int(LW*(x1-x0)), int(LH*(y1-y0)), "#f0ede4", .12, False); h2, w2 = hj.shape[:2]; k_ = (120, 118, 116)
        cv2.ellipse(hj, pt(w2*.2, h2*.88), pt(U*.06, U*.06), 0, 0, 360, k_, 1, cv2.LINE_AA); [cv2.ellipse(hj, pt(w2*.2, h2*.88), pt(U*.06*z, U*.06), 0, 0, 360, k_, 1, cv2.LINE_AA) for z in (.3, .65)]; [cv2.polylines(hj, [np.array([pt(w2*(.42+.012*t), h2*(.8+b*.03)+math.sin(t*1.7+b)*U*.005) for t in range(int(38-6*b))])], False, k_, 1, cv2.LINE_AA) for b in range(5)]; [cv2.line(hj, pt(w2*(.1+.07*b), h2*.04), pt(w2*(.12+.07*b), h2*.075), k_, 1, cv2.LINE_AA) for b in range(11)]
        t = tarjeta(hj); pega(f, t, LW*(x0+x1)/2, LH*(y0+y1)/2); cv2.ellipse(f, pt(LW*(x0+.05), LH*y0+U*.02), pt(U*.012, U*.045), 0, 0, 360, (150, 152, 156), max(2, U//200), cv2.LINE_AA); return f
    f = cache(("carp", W, H), mk).copy(); w, h = int(LW*fw), int(LH*fh); im = foto(R, M[0], g/R.fps, w, h, 1.03); pega(f, tarjeta(im, int(U*.008), (232, 232, 230)), LW*fx, LH*fy)
    zf = max(W/w, H/h)*1.01; e = {"abre": 0, "entra": expo(cl((q-.3)/.7))**1.4, "sale": 1-expo(cl(q*2.4))}[mo]; rz = 0 if mo == "abre" else 15*math.sin(math.pi*min(1, e*1.0)) if mo == "entra" else 9*math.sin(math.pi*e); z = 1.04+(.12*q if mo == "abre" else 0)+(zf-1.04)*e if mo != "sale" else (1.04+(zf-1.04)*e)*(1-.3*cl((q-.55)/.45)); cx, cy = LW*(.5+(fx-.5)*min(1, e*1.6)), LH*(.5+(fy-.5)*min(1, e*1.6)); M_ = cv2.getRotationMatrix2D((cx, cy), rz, z); M_[0, 2] += W/2-cx; M_[1, 2] += H/2-cy; f = cv2.warpAffine(f, M_, (W, H), flags=cv2.INTER_LINEAR, borderValue=(226, 226, 227)); f = cv2.multiply(f, vineta(W, H, .4), scale=1/255)
    if mo == "abre" and q < .2: u = 1-expo(q/.2); f = cv2.addWeighted(f, 1-u, np.full_like(f, 232), u, 0); pega(f, tarjeta(np.full((int(H*.5*(1+.5*q*5)), int(H*.38), 3), hx("#c9a872"), np.uint8)), W/2, H/2, u)
    return bloque(R, f, X, {"an": "l", "x": .13, "y": .5, "tam": .085, "inter": .84, **({"col": "#1a1a1d", "sombra": 0} if V and mo != "entra" else {}), **({"x": .12, "y": .62} if V else {}), **p}, g, n)
def libro(R, s, i, k):
    """Libro. p.modo cerrado: cuaderno rojo con grabado dorado propio sobre escritorio con planos, dos etiquetas blancas en caja negra que saltan una bajo otra; abierto: libro viejo con la foto impresa y palabras separadas a los lados."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i)
    if p.get("modo") == "abierto":
        f = liso(R, "blanco", q, W, H); w = U*(.56 if not V else .74); h = w*.72; b = np.zeros((int(h), int(w), 3), np.uint8); b[:] = hx("#4a2c17"); m = int(w*.03); pg = papel(R, int(w-2*m), int(h-2*m), "#dcc9a0", .4); pon(b, pg, m, m); im = trata(R, foto(R, M[0], g/R.fps, w*.72, h*.7), "#8a6a3c"); pon(b, im, w*.14, h*.15); x = np.abs(np.linspace(-1, 1, int(w))); b = (b*(1-.6*np.exp(-(x/.05)**2))[None, :, None]).astype(np.uint8); e = expo((g+1)/9); pega(f, tarjeta(b), W/2, H*(.5 if not V else .45), e, (.9+.1*e)*(1+.05*q)); ws = " ".join(X).split(); a = (len(ws)+1)//2; A, B = ws[:a], ws[a:]
        if V: f = bloque(R, f, A, {"tmodo": "linea", "y": .24, "ancho": .5, "tam": .062}, g, n//2, "#17171a"); return bloque(R, f, B, {"tmodo": "linea", "y": .64, "ancho": .5, "tam": .062, "rep": .5}, g-n//3, n//2, "#17171a")
        f = bloque(R, f, A, {"tmodo": "linea", "x": .16, "ancho": .2, "tam": .05}, g, n//2, "#17171a"); return bloque(R, f, B, {"tmodo": "linea", "x": .84, "ancho": .2, "tam": .05}, g-n//3, n//2, "#17171a")
    def mk():
        f = papel(R, W, H, "#b59a6c", .7, False); r = rnd("lib", 1); [cv2.line(f, pt(r.random()*W, r.random()*H), pt(r.random()*W, r.random()*H), (92, 118, 142), 1, cv2.LINE_AA) for _ in range(26)]; [pega(f, tarjeta(hoja_papel(R, U*.5, U*.6, ("PLANO 7", "COTAS", "ALTURA")[b], b, False), rz=(12, -9, 20)[b]), W*(.08, .92, .8)[b], H*(.8, .2, .9)[b], .9) for b in range(3)]; w, h = int(U*.62), int(U*.86); c = papel(R, w, h, "#9e1414", .45, False); o = hx("#e2b45a"); cv2.rectangle(c, pt(w*.07, h*.05), pt(w*.93, h*.95), o, 2, cv2.LINE_AA); pega(c, T(R, p.get("titulo", "COMPUERTA"), h*.07, "#e2b45a", "prensa", maxw=w*.78), w/2, h*.17); x0, y0 = w*.24, h*.36; cv2.rectangle(c, pt(x0, y0), pt(w-x0, h*.72), o, 2); [cv2.rectangle(c, pt(x0+b*(w-2*x0)/4+5, y0+8), pt(x0+(b+1)*(w-2*x0)/4-5, h*.72-8), o, 1) for b in range(4)]; [cv2.polylines(c, [np.array([pt(w*.16+t*w*.017, h*(.78+b*.03)+math.sin(t*.7+b)*h*.007) for t in range(41)])], False, o, 1, cv2.LINE_AA) for b in range(3)]; pega(f, tarjeta(c, rz=-7), W*(.33 if not V else .5), H*(.5 if not V else .4)); P = gira(np.dstack([np.full((int(U*.022), int(U*.6), 3), (40, 34, 30), np.uint8), np.full((int(U*.022), int(U*.6)), 255, np.uint8)]), 38); pega(f, sombra_(P, U*.02), W*(.16 if not V else .24), H*.62); yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); l = np.clip(1.25-np.hypot((xx-W*.35)/(W*.75), (yy-H*.3)/(H*.95)), .12, 1.1); return np.clip(f*l[..., None], 0, 255).astype(np.uint8)
    f = acerca(cache(("libro", W, H, p.get("titulo")), mk), 1.02+.22*q, .4, .5, 1.5*q); 
    for b, l in enumerate(X[:3]):
        t = b*n*.42; e = expo((g-t+1)/5)
        if g >= t: r = T(R, l, U*.085, "#ffffff", "sans"); x, y = (W*.56, H*(.45+b*.15)) if not V else (W*.12, H*(.62+b*.07)); cv2.rectangle(f, pt(x, y-r.shape[0]*.44), pt(x+(r.shape[1]+U*.03)*e, y+r.shape[0]*.44), (12, 12, 14), -1); pega(f, r, x+U*.015, y, cl(e*2-1), an="l")
    return f
_VOC = "la obra del río se midió cada tarde con regla y paciencia hasta que el agua subió otra vez sobre los muelles nadie quiso firmar aquel plano porque costaba demasiado pero el pueblo guardó copia de cada nota y con los años las cifras hablaron solas entre papeles viejos cartas mapas pruebas y un cuaderno lleno de dudas".split()
def prosa(R, f, x, y, w, px, clave, col="#8f8d8d", est="prensa"):
    """Un renglón de texto corrido propio (gris) de ancho w; la misma clave da siempre las mismas palabras."""
    def mk():
        r = rnd("prosa", clave); px_ = int(max(9, px)); fuente(R, est, px_); t = ""; 
        while True:
            z = (t+" "+r.choice(_VOC)).strip()
            if ancho(R, z, est)/60*px_ > w: break
            t = z
        return T(R, t or "y", px_, col, est)
    r = cache(("prosa", clave, int(w), int(px), col, est), mk); pega(f, r, x-4, y, an="l")
def pagina(R, s, i, k):
    """Página impresa o web propia. p.modo: ancla (la frase clave resaltada no se mueve y 5–6 documentos distintos cambian a su alrededor cada ~5 cuadros), busqueda (lista de resultados que baja a saltos con la cifra en amarillo), articulo (titular grande, firma, botones y párrafos), scroll (texto serif que sube y frena, resaltador de renglón y medio) o recibo (tarjeta blanca que crece: círculo que se traza, renglón grande nítido, renglón borroso con resaltador). p.negro invierte."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i); mo = p.get("modo", "articulo"); f = liso(R, p.get("papel", "#f3f2f0") if mo != "articulo" else "#fbfbfb", q, W, H); am = hx(p.get("color", "#f4d01f")); r = rnd("pag", s.get("esc", k)); neg = p.get("negro"); tin = "#17171a"
    cta = [0]
    def ren(f, x, y, w, px, c=(150, 148, 148), clave=None, est="prensa"):
        cta[0] += 1; prosa(R, f, x, y, w, px, (s.get("esc", k), clave if clave is not None else cta[0]), "#%02x%02x%02x" % tuple(c[::-1]), est)
    if mo == "ancla":
        cla = X[-1]; te = .42; N = int(p.get("n", 6)); ests = ("prensa", "sans", "serif", "condensada", "mono", "negra"); a = -1 if q < te else min(N-1, int((q-te)/(1-te)*N)); est = ests[a % 6] if a >= 0 else "sans"; px = U*(.075 if not V else .066); t = T(R, cla, px, tin, est, maxw=W*(.6 if not V else .8)); x, y = W*(.5 if V else .58), H/2
        if a >= 0:
            r = rnd("pag", a); z = r.uniform(.8, 1.5); 
            for b in range(-7, 8):
                if b: ren(f, W*r.uniform(-.05, .08), y+b*px*1.35*z, W*r.uniform(.8, 1.05), px*.95*z, (112, 110, 110), (a, b), ests[a % 6] if ests[a % 6] != "condensada" else "sans")
            f = desenfoca(f, U*.005); r2 = rnd("pag2", a); ren(f, W*.02, y, x-t.shape[1]/2-W*.05, px*.95, (60, 58, 58), (a, "i"), est); ren(f, x+t.shape[1]/2+U*.03, y, W, px*.95, (60, 58, 58), (a, "d"), est)
        e = expo((q-te+.12)/.12); v = cl((q-te+.12)*20); cv2.rectangle(f, pt(x-t.shape[1]/2-U*.01, y-t.shape[0]*.4), pt(x-t.shape[1]/2-U*.01+(t.shape[1]+U*.02)*max(0, e), y+t.shape[0]*.4), hx(p.get("color", "#8fc4e8")), -1) if v else None; pega(f, t, x, y, v)
        if a < 0 and X[:-1]: dx = (W*.2*(1-q/te) if not V else 0); f = bloque(R, f, [" ".join(X[:-1])], {"tam": .062, "x": (.21 if not V else .5)+dx/W, "y": .5 if not V else .41, "maxw": .3 if not V else .8, "rep": .6}, g, int(n*te), tin)
        return f
    if mo == "busqueda":
        px = U*(.082 if not V else .07); N = len(X); u = q*N; a = min(N-1, int(u)); e = expo((u-a)*2.2); pos = (a-1+e if a else 0); paso = px*5.6; B = f
        for b in range(-2, N+3):
            y = H*.46+(b-pos)*paso
            if y < -paso or y > H+paso: continue
            l = X[b % N]; A, _, C = l.partition("|"); C, _, D = C.partition("|"); x = W*.07; pega(B, T(R, "archivo.ejemplo › nota-%d" % (b+7), px*.42, "#6b6b70", "fina"), x, y-px*.85, an="l"); r1 = T(R, A.strip(), px, "#3a27a8", "sans"); r2 = T(R, C.strip(), px, "#3a27a8", "sans"); r3 = T(R, D.strip(), px, "#3a27a8", "sans"); tw = r1.shape[1]+r2.shape[1]+r3.shape[1]; xx = x if tw < W*.86 else min(x, W*.86-r1.shape[1]-r2.shape[1]); pega(B, r1, xx, y, an="l"); x2 = xx+r1.shape[1]; w = cl(e*1.6-.4) if b == a else 1 if b < a else 0; cv2.rectangle(B, pt(x2, y-px*.55), pt(x2+r2.shape[1]*w, y+px*.55), am, -1); pega(B, r2, x2, y, an="l"); pega(B, r3, x2+r2.shape[1], y, an="l"); r = rnd("bus", b); [ren(B, x, y+px*(1+.62*c), W*r.uniform(.6, .84), px*.5, (120, 118, 118), (b, c), "fina") for c in range(2)]
        f = PE.dir_blur(B, (1-e)*paso*.35, 90) if a and e < .93 else B; return cv2.multiply(f, vineta(W, H, .35), scale=1/255)
    if mo == "recibo":
        u = expo(cl(q*2.2)); f = liso(R, "#f6f6f7", q, W, H); cv2.ellipse(f, pt(W/2, H*.26), pt(U*.1, U*.1), -90, 0, int(360*io(cl(q*1.8))), (170, 120, 60), max(2, int(U*.008)), cv2.LINE_AA)
        if q > .3: P = np.array([pt(W/2-U*.045, H*.26), pt(W/2-U*.01, H*.26+U*.035), pt(W/2+U*.05, H*.26-U*.035)]); cv2.polylines(f, [P], False, (170, 120, 60), max(2, int(U*.01)), cv2.LINE_AA)
        for b, (y, z) in enumerate(((.47, .1), (.59, .062), (.7, .05))):
            if b < len(X):
                t = T(R, X[b], U*z, ("#4a4a50", "#85858c", "#3a78b8")[b], "fina", maxw=W*.84); yy = H*(y if not V else .3+(y-.26)*.75)
                if b == 2: e = io(cl((q-.55)/.4)); cv2.rectangle(f, pt(W/2-t.shape[1]/2, yy-t.shape[0]*.4), pt(W/2-t.shape[1]/2+t.shape[1]*e, yy+t.shape[0]*.4), am, -1)
                pega(f, borra(t, U*.006) if b == 1 else t, W/2, yy)
        return acerca(f, .86+.14*u if False else 1.35-.33*u, borde=cv2.BORDER_REPLICATE)
    if mo == "scroll":
        px = U*.038; lh = px*1.62; cla = X[0]; L = renglones(R, cla, px*1.05, "prensa", W*.84); e = out(cl(q*2.2)); y0 = H*.44+(1-e)*H*.9; 
        for b in range(-14, 26):
            y = y0+b*lh
            if y < 0 or y > H or 0 <= b < len(L) or b % 6 == 4: continue
            ren(f, W*.08, y, W*.84 if b % 6 != 3 else W*.5, px, (140, 138, 138), b)
        h = cl((q-.45)/.3)*len(L)
        for b, l in enumerate(L): t = T(R, " ".join(l), px*1.05, "#232326", "prensa"); y = y0+b*lh; cv2.rectangle(f, pt(W*.08, y-px*.7), pt(W*.08+t.shape[1]*cl(h-b), y+px*.7), am, -1); pega(f, t, W*.08, y, an="l")
        return cv2.multiply(PE.dir_blur(f, (1-e)*H*.1, 90) if e < .9 else f, vineta(W, H, .6), scale=1/255)
    e = expo((g+1)/7); px = U*p.get("px", .088 if not V else .092); y = H*p.get("y0", .13 if not V else .2)+(1-e)*H*.5; x = W*.07; L = [z for l in X for z in renglones(R, l, px, p.get("est", "negra"), W*.86)]; cla = p.get("clave", ""); t0 = int(n*.3)
    for l in L:
        t = " ".join(l)
        if cla and cla in t: a = t.index(cla); fo = fuente(R, p.get("est", "negra"), int(px)); an = lambda z: PE._font_cache[(fo, int(px))].getlength(z)+TRK[p.get("est", "negra")]*px*len(z); x0 = x+an(t[:a]); T(R, t, px, tin, p.get("est", "negra")); cv2.rectangle(f, pt(x0-px*.06, y-px*.52), pt(x0+an(cla)*io(cl((g-t0)/12))+px*.06, y+px*.56), am, -1)
        elif not cla and p.get("resalta", True): w = T(R, t, px, tin, p.get("est", "negra")).shape[1]; b = L.index(l); cv2.rectangle(f, pt(x, y-px*.52), pt(x+w*io(cl((q*1.4-b/len(L))*1.6)), y+px*.56), am, -1)
        pega(f, T(R, t, px, tin, p.get("est", "negra")), x-3, y, an="l"); y += px*1.12
    y += px*.35; pega(f, T(R, "Por Redacción AI Lab", U*.034, "#4c4c52", "sans"), x, y, an="l"); pega(f, T(R, "Archivo · lectura de 4 min", U*.03, "#8b8b92", "fina"), x, y+U*.05, an="l"); y += U*.12
    for b, l in enumerate(("Guardar", "Compartir")): cv2.rectangle(f, pt(x+b*U*.21, y-U*.026), pt(x+b*U*.21+U*.18, y+U*.026), (205, 203, 203), 1, cv2.LINE_AA); pega(f, T(R, l, U*.03, "#3a3a40", "fina"), x+b*U*.21+U*.09, y)
    y += U*.1
    while y < H*(.97 if not V else .95): r_ = r.random(); ren(f, x, y, W*.8*(1 if r_ > .2 else .5), U*.036, (70, 68, 68)); y += U*.058 if r_ > .2 else U*.1
    f = PE.dir_blur(f, (1-e)*H*.2, 90) if e < .9 else f; f = acerca(f, 1+.03*q, .3, .3, borde=cv2.BORDER_REPLICATE); dx = p.get("desliza", 0); f = cv2.warpAffine(f, np.float32([[1, 0, dx*(q-.25)*W], [0, 1, 0]]), (W, H), borderMode=cv2.BORDER_REFLECT_101) if dx else f
    if neg: h = cv2.cvtColor(255-f, cv2.COLOR_BGR2HSV); h[..., 0] = (h[..., 0].astype(int)+90) % 180; f = cv2.convertScaleAbs(cv2.cvtColor(h, cv2.COLOR_HSV2BGR), alpha=.92); f = PE.tilt_dof(f, 1, "y", .3, .3)
    return f
def tendencia(R, s, i, k):
    """La misma hoja de «OLA / GIGANTE» seguida hacia la derecha-abajo: una línea roja fina baja y las palabras caen en escalera sobre ella. En el primer corte (p.paso hoja) son dos palabras negras enormes en diagonal con una foto chica entre ellas."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i); f = liso(R, "blanco", q, W, H); G = p.get("grandes") or X[:2]; hoja = p.get("paso") == "hoja"; o = 0 if hoja else expo((g+1)/12); ox, oy = -W*.62*o, -H*.52*o
    if V: ox, oy = -W*.3*o, -H*.42*o
    w = U*.34; pos = [(W*(.36 if not V else .5), H*(.25 if not V else .3)), (W*(.63 if not V else .5), H*(.77 if not V else .62))]
    for b, l in enumerate(G):
        e = expo((g-b*6+1)/7) if hoja else 1
        if e > 0: b == 1 and pega(f, tarjeta(foto(R, M[0], g/R.fps, w, w*1.1)), W/2+ox, H*(.5 if not V else .46)+oy, e); pega(f, T(R, l, U*(.36 if not V else .32), "#0e0e10", "condensada", maxw=W*(.62 if not V else .84)), pos[b][0]+ox, pos[b][1]+oy+(1-e)*U*.2*(1 if b else -1), min(1, e*1.4))
    if hoja: return acerca(f, 1+.03*q, borde=cv2.BORDER_REPLICATE)
    P = np.array([(.1, .3), (.22, .28), (.3, .42), (.42, .4), (.5, .56), (.6, .55), (.7, .72), (.8, .78)])*[W, H]; e = io(cl(q*1.3))*(len(P)-1); a = int(e); L = P[:a+1].tolist()+([(P[a]+(P[a+1]-P[a])*(e-a)).tolist()] if a < len(P)-1 else []); cv2.polylines(f, [np.array(L).astype(np.int32)], False, hx(p.get("color", "#ff3030")), max(2, int(U*.004)), cv2.LINE_AA)
    ws = X if not hoja else []
    for b, l in enumerate(ws): e = g-n*.7*b/len(ws); e >= 0 and pega(f, T(R, l, U*.085, "#141416", "sans"), W*(.34+.14*b if not V else .3+.18*b), H*(.27+.15*b if not V else .3+.1*b), min(1, .5+.25*e))
    return f
def expediente(R, s, i, k):
    """Expediente en cámara: retrato enorme que se aleja (z .64) sobre fondo oscuro con código, corchetes de enfoque, REC y batería; dos fichas con borde y etiqueta roja unidas por línea roja; subtítulo mono en caja negra que se teclea; al final se abre un rectángulo negro con la palabra siguiente."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i); f = np.full((H, W, 3), (14, 15, 12), np.uint8); r = rnd("exp", 5); ac = hx(p.get("color", "#d01818")); G = (90, 200, 90)
    for b in range(24): t = "".join(r.choice("01ABCDEF<>/=;{}") for _ in range(r.randint(10, 34))); pega(f, T(R, t, U*.022, "#3f9a52" if b % 5 else "#b02a2a", "mono"), W*(.03 if b % 2 else .66), H*(.05+.038*b), .8, an="l")
    z = 1.9-.9*expo(q*1.7); m = persona(M) or M[0]; c, a = recorte(R, m, g/R.fps, z*(1.45 if not V else 1.0), 0, .16*z-.02); f = mezcla(f, c, a) if m.get("mate") else c; th = max(2, U//300); w = U*.62*z*.8; cx, cy = W/2, H*.44
    for x, y in ((-1, -1), (1, -1), (-1, 1), (1, 1)): cv2.line(f, pt(cx+x*w/2, cy+y*w/2), pt(cx+x*w*.34, cy+y*w/2), (235, 235, 235), th, cv2.LINE_AA); cv2.line(f, pt(cx+x*w/2, cy+y*w/2), pt(cx+x*w/2, cy+y*w*.34), (235, 235, 235), th, cv2.LINE_AA)
    P = [(W*.17, H*(.72 if not V else .68)), (W*.83, H*(.24 if not V else .2))]; cv2.polylines(f, [np.array([pt(*P[0]), pt(cx-w*.5, cy+w*.2), pt(cx+w*.5, cy-w*.25), pt(*P[1])])], False, ac, th, cv2.LINE_AA)
    for b, (x, y) in enumerate(P):
        w2 = U*.24*(.8+.2*z); im = tarjeta(PE.grade(trata(R, foto(R, elige(M, b+1), g/R.fps, w2, w2*.85), "bn"), {"stops": [(0, "#140404"), (1, "#f3cfc8")], "mix": .8}), max(2, int(U*.005)), ac); pega(f, im, x, y); 
        if b+1 < len(X): t = T(R, X[b+1], U*.034, "#ffffff", "mono"); cv2.rectangle(f, pt(x-w2/2, y-w2*.43-t.shape[0]), pt(x-w2/2+t.shape[1]+8, y-w2*.43), ac, -1); pega(f, t, x-w2/2+4, y-w2*.43-t.shape[0]/2, an="l")
    y = H*(.07 if not V else .14); g % 14 < 9 and cv2.circle(f, pt(W*.05, y), int(U*.012), (40, 40, 235), -1, cv2.LINE_AA); pega(f, T(R, "REC", U*.034, "#f2f2f2", "mono"), W*.07, y, an="l"); cv2.rectangle(f, pt(W*.9, y-U*.016), pt(W*.95, y+U*.016), (235, 235, 235), 1); cv2.rectangle(f, pt(W*.905, y-U*.01), pt(W*.935, y+U*.01), (235, 235, 235), -1)
    if X: t = T(R, X[0], U*.066, "#ffffff", "mono", maxw=W*.8); v = X[0][:max(1, int(q*2.1*len(X[0])))]; t2 = T(R, v, U*.066*min(1, W*.8/max(1, T(R, X[0], U*.066, est="mono").shape[1])), "#ffffff", "mono"); yy = H*(.62 if not V else .56); cv2.rectangle(f, pt(W/2-t.shape[1]/2-6, yy-t.shape[0]*.5), pt(W/2-t.shape[1]/2+t2.shape[1]+6, yy+t.shape[0]*.5), (6, 6, 7), -1); pega(f, t2, W/2-t.shape[1]/2, yy, an="l")
    u = expo((q-.86)/.14)
    if u > 0 and p.get("sigue"): w, h = W*.7*u, H*.3*u; cv2.rectangle(f, pt(W/2-w/2, H/2-h/2), pt(W/2+w/2, H/2+h/2), (5, 5, 6), -1); pega(f, T(R, p["sigue"], U*.19, "#ffffff", "condensada", maxw=W*.8), W/2, H/2, u)
    return f
def collage_rojo(R, s, i, k):
    """Collage que llega girado 45° y se endereza: persona en B/N con filo blanco, recortes de prensa desenfocados al fondo, 5–6 cuadros en duotono rojo con detalles y palabras blancas en dos esquinas opuestas."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i); ac = p.get("color") or mm(R)["acento"]
    def mk():
        f = np.full((H, W, 3), 58, np.uint8); r = rnd("cor", 2); [pega(f, tarjeta(hoja_papel(R, U*.6, U*.5, r.choice(["EXTRA", "PUEBLO", "MURO", "COSTA"]), b, False), rz=r.uniform(-25, 25)), r.random()*W, r.random()*H, .85) for b in range(9)]; f = desenfoca(cv2.convertScaleAbs(trata(R, f, "bn"), alpha=.75), U*.008)
        for b in range(6): x, y = [(.08, .2), (.92, .16), (.12, .78), (.9, .72), (.34, .06), (.7, .94)][b]; w = U*r.uniform(.2, .34); im = PE.grade(trata(R, foto(R, elige(M, b+1), 0, w, w*r.uniform(.7, 1.2)), "duro"), {"stops": [(0, "#160203"), (1, ac)], "mix": 1}); pega(f, tarjeta(im), x*W, y*H)
        return f
    e = expo((g+2)/11); f = cache(("crj", s.get("esc", k), W, H), mk).copy(); m = persona(M)
    if m: c, a = recorte(R, m, 0, 1.2, 0, .14, True, max(3, int(U*.008))); f = mezcla(f, c, a)
    f = acerca(f, .55+.45*e+.05*q, rz=45*(1-e)); L = [(.27, .2), (.72, .8)] if not V else [(.36, .2), (.6, .68)]
    for b, l in enumerate(X[:2]): u = expo((g-4-b*5)/6); u > 0 and pega(f, gira(T(R, l, U*.2, "#ffffff", "negra", sombra=.05, maxw=W*(.55 if not V else .8)), -5 if b == 0 else 4), W*L[b][0], H*L[b][1], u, 1.2-.2*u)
    return f
def silueta_roja(R, s, i, k):
    """Rojo pleno con siluetas negras recortadas en acción (ola contra un muro, figura que corre) y cifras blancas muy separadas a lo ancho; acercamiento."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i); f = np.full((H, W, 3), hx(p.get("color") or mm(R)["acento"]), np.uint8); y = H*(.8 if not V else .74); x = np.linspace(0, W, 90); K = (10, 8, 12); o = [(0, H)]+[(a, y-U*.42*math.exp(-((a-W*.3)/(W*.13))**2)+math.sin(a*.05)*U*.012) for a in x if a < W*.58]+[(W*.58, H)]; cv2.fillPoly(f, [np.array([pt(*a) for a in o])], K, cv2.LINE_AA)
    for b in range(5): cv2.ellipse(f, pt(W*.33+b*U*.028, y-U*(.36-.03*b)), pt(U*(.13-.018*b), U*(.1-.014*b)), 0, 190, 380, K, max(2, int(U*.02)), cv2.LINE_AA)
    r = rnd("got2", 1); [cv2.circle(f, pt(W*.42+r.gauss(0, 1)*U*.12, y-U*.38+r.gauss(0, 1)*U*.08), r.randint(1, max(2, U//110)), K, -1, cv2.LINE_AA) for _ in range(46)]; cv2.rectangle(f, pt(W*.6, y-U*.34), pt(W*.68, H), K, -1); [cv2.rectangle(f, pt(W*.6-U*.012, y-U*(.34-.1*b)), pt(W*.6, y-U*(.3-.1*b)), K, -1) for b in range(3)]; cv2.rectangle(f, pt(0, y+U*.06), pt(W, H), K, -1); a = math.sin(g*.7); cx, cy, d = W*(.8+.04*q), y-U*.1, U*.26
    cv2.circle(f, pt(cx+d*.1, cy-d*.44), int(d*.11), K, -1, cv2.LINE_AA)
    for A, B, w in (((.05, -.32), (-.02, .05), .15), ((.05, -.27), (.28, -.12+.1*a), .07), ((.05, -.27), (-.22, -.18-.1*a), .07), ((-.02, .05), (.2, .25-.1*a), .1), ((.2, .25-.1*a), (.12, .6), .08), ((-.02, .05), (-.2, .3), .1), ((-.2, .3), (-.42, .38+.1*a), .08)): cv2.line(f, pt(cx+A[0]*d, cy+A[1]*d), pt(cx+B[0]*d, cy+B[1]*d), K, max(2, int(d*w)), cv2.LINE_AA)
    f = acerca(f, 1+.14*q, borde=cv2.BORDER_REPLICATE); N = len(X); an = .74 if not V else .7
    for b, l in enumerate(X): pega(f, T(R, l, U*.3, "#ffffff", "condensada"), W*(.5+an*((b+.5)/N-.5)*1.15), H*.42, 1)
    return f
def escalera(R, s, i, k):
    """Tarjeta blanca: primero palabras chicas separadas y luego una palabra enorme en gris claro repetida en escalera diagonal (6–8 copias, dos columnas); una franja móvil hace visible la letra negra solo dentro de ella."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i); f = liso(R, "blanco", q, W, H); t0 = p.get("t0", .55)
    if q < t0: return bloque(R, f, [p.get("antes", "")], {"tmodo": "linea", "ancho": .34, "tam": .05}, g, int(n*t0), "#17171a")
    u = (q-t0)/(1-t0); px = U*.27; L = [(b*.13-.1-.25*u, .06+b*.155) for b in range(8)]; A = np.zeros((H, W), np.uint8); r = T(R, X[0], px, "#ffffff", "sans", maxw=W*.8)
    for x, y in L:
        for c in (0, 1): xx, yy = x*W+c*(r.shape[1]*1.08), y*H; h, w = r.shape[:2]; x0, y0 = int(xx), int(yy-h/2); a, b_, c_, d = max(0, x0), max(0, y0), min(W, x0+w), min(H, y0+h); c_ > a and d > b_ and A[b_:d, a:c_].__setitem__(slice(None), np.maximum(A[b_:d, a:c_], r[b_-y0:d-y0, a-x0:c_-x0, 3]))
    y = H*(1.15-1.3*u); m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [np.array([pt(0, y+U*.16), pt(W, y-U*.3), pt(W, y+U*.02), pt(0, y+U*.48)])], 255, cv2.LINE_AA); N = cv2.multiply(A, m, scale=1/255); f = mezcla(f, np.full_like(f, 206), A); return mezcla(f, np.full_like(f, 16), N)
def marco_ilustrado(R, s, i, k):
    """Escena de recortes sobre papel en tres tiempos sin corte: figura sentada con lámpara, mueble y planta; la cámara se aleja y la escena queda dentro de un marco dorado al que se asoma otra persona de espaldas; todo se va a blanco y entra el logo."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i); f = liso(R, "blanco", q, W, H); Bk = (34, 32, 30)
    def esc():
        w, h = int(U*1.5), int(U*1.0); c = papel(R, w, h, "#ededec", .1, False); P = lambda *a: np.array([pt(x*h, y*h) for x, y in a]); F = lambda pts, col: cv2.fillPoly(c, [pts], hx(col), cv2.LINE_AA); L = lambda a, b, col, z: cv2.line(c, pt(a[0]*h, a[1]*h), pt(b[0]*h, b[1]*h), hx(col), max(1, int(z*h)), cv2.LINE_AA)
        F(P((.04, .62), (.44, .62), (.44, .84), (.04, .84)), "#8a4a24"); F(P((.04, .62), (.44, .62), (.44, .65), (.04, .65)), "#a65f33"); L((.24, .65), (.24, .84), "#6d3819", .006); [L(a, b, "#5c3017", .016) for a, b in (((.08, .84), (.07, .92)), ((.4, .84), (.41, .92)))]; F(P((.18, .5), (.28, .5), (.26, .62), (.2, .62)), "#d9d4c8"); [cv2.ellipse(c, pt(.23*h+math.cos(a)*.1*h, .41*h+math.sin(a)*.1*h), pt(.06*h, .022*h), math.degrees(a), 0, 360, hx("#5e7a55" if b % 2 else "#7c9a6c"), -1, cv2.LINE_AA) for b, a in enumerate(np.linspace(3.4, 6.1, 9))]
        L((1.28, .2), (1.28, .9), "#26262a", .011); L((1.28, .2), (1.13, .15), "#26262a", .011); F(P((1.02, .24), (1.1, .12), (1.18, .16), (1.16, .27)), "#26262a"); cv2.ellipse(c, pt(1.28*h, .91*h), pt(.09*h, .014*h), 0, 0, 360, hx("#26262a"), -1, cv2.LINE_AA)
        [L(a, b, "#9a4f2a", .018) for a, b in (((.98, .32), (.92, .92)), ((.92, .64), (.68, .66)), ((.68, .66), (.64, .92)), ((.98, .32), (.94, .64)), ((.94, .5), (.7, .52)))]; F(P((.8, .3), (.93, .32), (.94, .63), (.76, .62)), "#5a6a49"); F(P((.76, .56), (.93, .56), (.94, .66), (.6, .67), (.56, .6)), "#c3a878"); F(P((.6, .58), (.68, .6), (.6, .87), (.53, .86)), "#c3a878"); F(P((.62, .6), (.7, .61), (.5, .78), (.46, .73)), "#b3986a"); F(P((.5, .86), (.61, .87), (.6, .91), (.46, .91)), "#4a2f1e"); F(P((.42, .72), (.5, .77), (.47, .82), (.38, .77)), "#4a2f1e")
        L((.83, .38), (.7, .5), "#4d5c3e", .05); L((.7, .5), (.62, .45), "#e0a988", .03); F(P((.57, .4), (.62, .39), (.64, .46), (.59, .47)), "#1c1c20"); L((.86, .3), (.86, .26), "#e0a988", .05); cv2.ellipse(c, pt(.85*h, .2*h), pt(.055*h, .07*h), 8, 0, 360, hx("#e8b594"), -1, cv2.LINE_AA); cv2.ellipse(c, pt(.87*h, .165*h), pt(.066*h, .05*h), 10, 170, 380, hx("#2d1c14"), -1, cv2.LINE_AA); F(P((.88, .15), (.93, .17), (.92, .25), (.885, .22)), "#2d1c14"); return c
    E = cache(("esc", U), esc); ta, tb = .2, .63; e = io(cl((q-ta)/.2)); z = (1.12 if not V else .62)*(1-.02*q)+((.3 if not V else .34)-(1.12 if not V else .62))*e; cx, cy = W/2+U*.02, H*(.52 if not V else .46)+(H*(-.12 if not V else -.07))*e
    if q < tb+.08:
        mw = cl((e-.25)*3); w, h = E.shape[1]*z, E.shape[0]*z; im = cv2.resize(E, (max(4, int(w)), max(4, int(h))), interpolation=cv2.INTER_AREA)
        if mw > 0:
            cw = int(h*1.0); a = max(0, (im.shape[1]-cw)//2); im = im[:, a:a+cw]; b = int(h*.13); T1 = cv2.copyMakeBorder(im, b, b, b, b, cv2.BORDER_CONSTANT, value=hx("#b98a2e")); [cv2.rectangle(T1, (int(b*o), int(b*o)), (T1.shape[1]-int(b*o)-1, T1.shape[0]-int(b*o)-1), hx(col), max(1, int(b*.12)), cv2.LINE_AA) for o, col in ((.08, "#e9c66a"), (.35, "#8a5f16"), (.6, "#f0d58a"), (.9, "#6b480f"))]; pega(f, tarjeta(T1), cx, cy, mw); 
            hx_, hy, d = cx+h*.52, cy+h*(.95+(1-mw)*.8), h*1.5; Q = lambda x, y: pt(hx_+x*d, hy+y*d); G = lambda pts, col: cv2.fillPoly(f, [np.array([Q(*a) for a in pts])], hx(col), cv2.LINE_AA); G([(-.09, .02), (.1, .02), (.09, .55), (.02, .55), (0, .2), (-.03, .55), (-.1, .55)], "#7a5230"); G([(-.13, -.33), (.12, -.34), (.13, .06), (-.12, .06)], "#3f6fa8"); G([(-.13, -.33), (-.05, -.33), (-.16, -.02), (-.21, -.05)], "#36629a"); G([(.05, -.34), (.12, -.34), (.2, -.05), (.15, -.02)], "#36629a"); cv2.ellipse(f, Q(-.01, -.43), (int(d*.07), int(d*.085)), 0, 0, 360, hx("#d9a27e"), -1, cv2.LINE_AA); cv2.ellipse(f, Q(-.01, -.46), (int(d*.08), int(d*.07)), 0, 175, 365, hx("#2f4a72"), -1, cv2.LINE_AA)
        else: pega(f, np.dstack([im, np.full(im.shape[:2], 255, np.uint8)]), cx, cy); 
        if e < .3 and X: f = bloque(R, f, [X[0]], {"tam": .13, "x": .3 if not V else .5, "y": .17 if not V else .2, "maxw": .5 if not V else .86}, g, int(n*ta), "#2c2c30")
        elif mw > .6 and len(X) > 2: f = bloque(R, f, [X[1]], {"tam": .052, "x": .2 if not V else .5, "y": .5 if not V else .23, "maxw": .3 if not V else .86}, g-int(n*(ta+.12)), int(n*.2), "#17171a"); f = bloque(R, f, [X[2]], {"tam": .052, "x": .83 if not V else .5, "y": .5 if not V else .71, "maxw": .28 if not V else .86}, g-int(n*(ta+.24)), int(n*.15), "#17171a")
        w = cl((q-tb)/.08); f = cv2.addWeighted(f, 1-w, np.full_like(f, 243), w, 0)
    if q > tb+.03: f = cv2.min(f, cv2.convertScaleAbs(logo(R, {"gi": int((q-tb-.03)*n), "gn": max(1, int(n*(.97-tb))), "dur": 99, "p": {"fondo": "blanco"}, "textos": [], "tomas": [None]}, 0, 0), alpha=1.12, beta=6))
    return f
def marca_(R, g, n, z=1., txt=None):
    """El logo general (tres barras que se arman y el nombre) sobre negro, para sumarlo o restarlo de cualquier fondo."""
    s = {"gi": g, "gn": max(1, n), "dur": max(1, n), "p": {}, "textos": [txt] if txt else [], "tomas": [None]}; f = cv2.convertScaleAbs(logo(R, s, 0, 0), alpha=1.05, beta=-14); return acerca(f, z, borde=cv2.BORDER_CONSTANT) if z != 1 else f
def cierre(R, s, i, k):
    """Logo propio sobre fondo vivo. p.fondo: toma (con p.cine: oscura y desenfocada, a negro en p.a_negro), azul (el último plano se tiñe y sube a azul pleno), metal (símbolo con degradado y brillo que lo recorre), papel (marca de agua gris y nombre muy espaciado) o barras (tres trazos sobre el último plano)."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i); fo = p.get("fondo", "toma"); L = marca_(R, g, n, p.get("z", 1.))
    if fo == "papel":
        f = liso(R, "blanco", q, W, H); m = acerca(cv2.merge([cv2.convertScaleAbs(cv2.cvtColor(marca_(R, g+30, n), cv2.COLOR_BGR2GRAY), alpha=1.4)]*3), 3.2, .5, .46, borde=cv2.BORDER_CONSTANT); y = int(H*.62); m[y:] = 0; f = cv2.subtract(f, cv2.convertScaleAbs(m, alpha=.1)); t = "      ".join("  ".join(w) for w in (X[0] if X else mm(R)["marca"]).split()); f = bloque(R, f, [t], {"tmodo": "linea", "juntas": True, "tam": .042, "est": "sans", "maxw": .8}, g, n, "#1c1c20"); d = cl((q-.8)/.2); return cv2.convertScaleAbs(f, alpha=1-.35*d)
    if fo == "metal":
        a = cv2.cvtColor(L, cv2.COLOR_BGR2GRAY); yy = np.linspace(1, .45, H, dtype=np.float32)[:, None]; xx = np.linspace(0, 1, W, dtype=np.float32)[None]; l = np.clip(yy*1.05+.9*np.exp(-((xx-(-.2+1.5*q)+.25*(yy-.5))/.05)**2), 0, 1.2); f = np.clip(a[..., None]*l[..., None]*np.float32([1, .99, .97]), 0, 255).astype(np.uint8); return halo(acerca(f, 1.9+.05*q, .5, .47, borde=cv2.BORDER_CONSTANT), .25)
    if fo == "azul":
        e = io(cl(q*3.2)); A = np.full((H, W, 3), hx(p.get("color", "#0555c2")), np.uint8); A = cv2.multiply(A, vineta(W, H, .45), scale=1/255); f = cv2.addWeighted(PE.grade(toma(R, M[0], g/R.fps, W, H, 1.05), {"stops": [(0, "#02112a"), (1, "#8fc0ff")], "mix": 1}), 1-e, A, e, 0); f = cv2.add(f, L); d = cl((q-.84)/.12); f = cv2.convertScaleAbs(f, alpha=1-.65*d); return bloque(R, f, X, {"tam": .05, "y": .74 if not V else .62, "rep": .2}, g-int(n*.35), n)
    f = toma(R, elige(M, 0), g/R.fps, W, H, 1.1-.08*q); f = PE.grade(f, {"stops": [(0, "#050308"), (1, p.get("color", "#b9b3c4"))], "mix": .7}) if p.get("color") else f; f = cv2.convertScaleAbs(desenfoca(f, U*p.get("desen", .006)), alpha=p.get("luz", .5)); an = p.get("a_negro"); f = cv2.convertScaleAbs(f, alpha=1-cl((q-an)/.08)) if an else f
    if p.get("borde"): h = int(H*.09); [cv2.rectangle(f, pt(b*W/12, y), pt((b+1)*W/12, y+h*.45), hx(p["borde"]) if b % 2 else (225, 225, 225), -1) for b in range(12) for y in (int(H*.1), int(H*.86))]
    if fo == "barras":
        c = 0
        for b, (x0, y0, x1, y1) in enumerate(((0, .12, .3, .3), (0, .78, .26, .62), (1, .78, .7, .6))): e = expo((g-b*3+1)/9); e > 0 and cv2.line(f, pt(x0*W, y0*H), pt((x0+(x1-x0)*e)*W, (y0+(y1-y0)*e)*H), (246, 246, 246), max(3, int(U*.03)), cv2.LINE_AA)
        return f
    if p.get("neg1") and g == 0: f = 255-f
    return bloque(R, cv2.add(f, PE.rgb_split(L, W*.002)), X, {"tam": .05, "y": .72 if not V else .62, "rep": .4, **p}, g-int(n*.4), n) if X else cv2.add(f, PE.rgb_split(L, W*.002))
def cuarto3d(R, s, i, k):
    """Cuarto oscuro en 3D: cada pared es una foto casi negra y la cámara, dentro del cubo, va con látigo de una a otra (izquierda, derecha, piso); en cada una se teclea un renglón mono con brillo y cursor de flecha."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i); N = len(X); u = q*N; a = min(N-1, int(u)); fr = u-a; Y = [(-38, 0), (38, 4), (6, -40)]; A, Z = Y[(a-1) % 3] if a else Y[0], Y[a % 3]; e = expo(fr*3.4) if a else 1; ya, pi = math.radians(A[0]+(Z[0]-A[0])*e+3*fr), math.radians(A[1]+(Z[1]-A[1])*e); S = 380; fo = W*(.62 if not V else 1.0); f = np.zeros((H, W, 3), np.uint8)
    def par(b): im = trata(R, foto(R, elige(M, b), 0, S, S), "bn"); im = cv2.convertScaleAbs(im, alpha=.36); cv2.rectangle(im, (0, 0), (S-1, S-1), (16, 16, 17), 5); return im
    Rm = np.array([[math.cos(ya), 0, -math.sin(ya)], [0, 1, 0], [math.sin(ya), 0, math.cos(ya)]]); Rx = np.array([[1, 0, 0], [0, math.cos(pi), math.sin(pi)], [0, -math.sin(pi), math.cos(pi)]]); K = np.array([[fo, 0, W/2], [0, fo, H/2], [0, 0, 1]])
    for b, (o, ux, uy) in enumerate((((-1, -.8, 1), (2, 0, 0), (0, 1.6, 0)), ((-1, -.8, -1), (0, 0, 2), (0, 1.6, 0)), ((1, -.8, 1), (0, 0, -2), (0, 1.6, 0)), ((-1, .8, 1), (2, 0, 0), (0, 0, -2)), ((-1, -.8, -1), (2, 0, 0), (0, 0, 2)))):
        P = Rx@Rm@np.stack([np.array(ux)/S, np.array(uy)/S, np.array(o, float)], 1); Hh = K@P; im = cache(("par", s.get("esc", k), b, S), lambda b=b: par(b)); c = np.array([[0, 0, 1], [S, 0, 1], [S, S, 1], [0, S, 1]]).T; w = (Hh@c)[2]
        if (w > .02).all(): m = cv2.warpPerspective(np.full((S, S), 255, np.uint8), Hh, (W, H)); f = mezcla(f, cv2.warpPerspective(im, Hh, (W, H)), m); continue
        yy, xx = cache(("cz", W, H), lambda: np.mgrid[0:H:2, 0:W:2].astype(np.float32)); I = np.linalg.inv(Hh); z = 1e-9+ I[2, 0]*xx+I[2, 1]*yy+I[2, 2]; mx = (I[0, 0]*xx+I[0, 1]*yy+I[0, 2])/z; my = (I[1, 0]*xx+I[1, 1]*yy+I[1, 2])/z; d = 1/z; ok = (d > 0) & (mx >= 0) & (mx < S) & (my >= 0) & (my < S); r = cv2.remap(im, mx.astype(np.float32), my.astype(np.float32), cv2.INTER_LINEAR); r = cv2.resize(r, (W, H)); ok = cv2.resize(ok.astype(np.uint8), (W, H), interpolation=cv2.INTER_NEAREST) > 0; f[ok] = r[ok]
    v = 1-e; f = PE.dir_blur(f, U*.16*v, 0 if a % 3 != 2 else 60) if v > .08 and a else f; f = cv2.multiply(f, vineta(W, H, .5), scale=1/255); y = (.5, .44, .62)[a % 3]; f = bloque(R, f, [X[a]], {"tmodo": "tecleo", "est": "mono", "tam": .072, "y": y, "brillo": .12, "col": "#f3f3f0"}, int(fr*n/N), int(n/N)) if e > .85 else f; c = U*.0026; cx, cy = W*(.5+.1*math.cos(q*7)), H*(y+.12)+U*.03*math.sin(q*9); P = (np.float32([(0, 0), (0, 17), (4, 13), (7, 19), (9.5, 18), (7, 12), (12, 12)])*c+[cx, cy]).astype(np.int32); cv2.polylines(f, [P], True, (240, 240, 240), max(1, U//500), cv2.LINE_AA); return f
def tiras_ojos(R, s, i, k):
    """Retrato B/N con giro borroso de fondo; entran tres tiras horizontales con ojos a color, escalonadas (abajo-izquierda, medio-derecha, arriba-centro), y el renglón grande cae sobre la de en medio."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i); z = 1.25-.14*q; f = trata(R, toma(R, elige(M, 0), g/R.fps, W, H, z), "bn"); f = desenfoca(PE.rot_blur(cv2.resize(f, (W//2, H//2)), 7, 5), U*.004); f = cv2.resize(f, (W, H)); P = [(.38, .76, 0), (.64, .5, 1), (.5, .22, 2)] if not V else [(.42, .62, 0), (.58, .46, 1), (.5, .3, 2)]
    for b, (x, y, m) in enumerate(P):
        e = expo((g-b*4+1)/7)
        if g < b*4: continue
        w, h = (W*.56, H*.2) if not V else (W*.82, H*.11); t = elige([a for a in M if a and a.get("persona", a.get("mate"))] or M, m); o_ = ojos(R, t); im = toma(R, {**t, "foco": o_[:2]}, g/R.fps, int(w), int(h), max(1.02, o_[2]*.84)); pega(f, tarjeta(im, int(U*.008)), W*x+(1-e)*W*(-.6 if b % 2 == 0 else .6), H*y, 1)
    return bloque(R, f, X, p, g, n)
def grupo_sube(R, s, i, k):
    """Fondo azul de plano técnico con dibujo blanco que baja; personas en B/N recortadas suben una tras otra desde abajo y se acomodan en grupo, cada una con etiqueta negra de nombre."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i); az = p.get("color", "#1d57b0")
    def mk():
        f = np.full((int(H*1.3), W, 3), hx(az), np.uint8); G = U//12; h = f.shape[0]; [cv2.line(f, (x, 0), (x, h), tuple(int(v*1.12) for v in hx(az)), 1) for x in range(0, W, G)]; [cv2.line(f, (0, y), (W, y), tuple(int(v*1.12) for v in hx(az)), 1) for y in range(0, h, G)]
        for so, x, y, z in (("planeador", .5, .24, .8), ("tunel", .16, .5, .45), ("timon", .86, .46, .45)): b = solido(so, U*z); e = cv2.morphologyEx(cv2.cvtColor(b[..., :3], cv2.COLOR_BGR2GRAY), cv2.MORPH_GRADIENT, np.ones((2, 2), np.uint8)); pega(f, np.dstack([np.full(b.shape[:2]+(3,), 245, np.uint8), cv2.max(cv2.convertScaleAbs(e, alpha=4), cv2.morphologyEx(b[..., 3], cv2.MORPH_GRADIENT, np.ones((2, 2), np.uint8)))]), x*W, y*h)
        return f
    B = cache(("azul", W, H, az), mk); y = int(H*.28*(1-out(q))); f = B[y:y+H].copy(); P = [m for m in M if m and m.get("mate")]; N = len(X) or 3; o = [0, 2, 1] if N == 3 else list(range(N)); X0 = [.22, .78, .5] if not V else [.24, .76, .5]
    for a, b in enumerate(o):
        e = expo((g-6-a*n*.16)/12)
        if e <= 0 or not P: continue
        m = {**P[b % len(P)], "in": P[b % len(P)].get("in", .4)+b*.7}; m["espejo"] = b >= len(P); c, al = cache(("gs", s.get("esc", k), b, W, H), lambda: recorte(R, {**m, "fijo": True}, 0, .72 if not V else .5, X0[b]-.5, .2 if not V else .16+.03*(b % 2), True)); d = int((1-e)*H*.9); M_ = np.float32([[1, 0, 0], [0, 1, d]]); f = mezcla(f, cv2.warpAffine(c, M_, (W, H)), cv2.warpAffine(al, M_, (W, H)))
        t = T(R, X[b], U*.045, "#ffffff", "sans"); x, yy = W*X0[b], H*(.86 if not V else .7+.03*(b % 2))+d; cv2.rectangle(f, pt(x-t.shape[1]/2-6, yy-t.shape[0]*.45), pt(x+t.shape[1]/2+6, yy+t.shape[0]*.45), (12, 12, 14), -1); pega(f, t, x, yy)
    return f
def compu(R, s, i, k):
    """Computadora vieja de tubo de frente: el texto se teclea en verde dentro de su pantalla (p.modo compu) o página dividida estilo computadora antigua con ojo en pixeles, bloque rojo tecleado y párrafo (p.modo pagina)."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i)
    if p.get("modo") == "pagina":
        f = np.full((H, W, 3), (214, 222, 226), np.uint8); c = hx(p.get("color", "#e2573f")); m = int(U*.03); A = (m, m, int(W*.6), int(H*.62)) if not V else (m, int(H*.1), W-m, int(H*.42)); o_ = ojos(R, M[0]); im = toma(R, {**M[0], "foco": (o_[0]-.05, o_[1])}, g/R.fps, A[2]-A[0], A[3]-A[1], o_[2]*1.7); z = max(3, U//90); im = cv2.resize(cv2.resize(trata(R, im, "bn"), (im.shape[1]//z, im.shape[0]//z), interpolation=cv2.INTER_AREA), (im.shape[1], im.shape[0]), interpolation=cv2.INTER_NEAREST); im = im//52*52; pon(f, im, A[0], A[1]); B = (int(W*.6)+m, m, W-m, int(H*.3)) if not V else (m, int(H*.42)+m, int(W*.46), int(H*.56)); pon(f, cv2.convertScaleAbs(foto(R, elige(M, 1), g/R.fps, B[2]-B[0], B[3]-B[1])//40*40, alpha=1.05), B[0], B[1]); D = (int(W*.6)+m, int(H*.3)+m, W-m, H-m) if not V else (int(W*.46)+m, int(H*.42)+m, W-m, int(H*.74)); cv2.rectangle(f, D[:2], D[2:], c, -1); t = " ".join(X); v = t[:int(q*1.7*len(t))]; ln = []; w = D[2]-D[0]; px = U*(.085 if not V else .09); a = 0
        for l in X: b = v[a:a+len(l)]; a += len(l)+1; ln.append(b)
        for b, l in enumerate(ln): l and pega(f, T(R, l+("_" if b == max(0, sum(1 for z in ln if z)-1) else ""), px, "#fff6ec", "mono", maxw=w*.86), D[0]+w*.07, D[1]+px*(1.1+1.15*b), an="l")
        y = int(H*.62)+2*m if not V else int(H*.56)+2*m; x1 = int(W*.6) if not V else int(W*.46); r = rnd("pp", 1)
        while y < (H-m if not V else H*.74): x = m; [cv2.rectangle(f, pt(x+(a_*(x1-m)/7), y-U*.006), pt(x+(a_*(x1-m)/7)+(x1-m)/7*r.uniform(.5, .9), y+U*.006), c, -1) for a_ in range(7)]; y += int(U*.035)
        return cv2.addWeighted(f, 1-.9*(1-cl(g/3)), np.full_like(f, 255), .9*(1-cl(g/3)), 0)
    def mk():
        f = np.zeros((H, W, 3), np.uint8); yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); r = np.random.default_rng(8); pa = 74+18*cv2.GaussianBlur(r.normal(0, 1, (H, W)).astype(np.float32), (0, 0), U*.012)*6; x0, x1 = (W*.13, W*.87) if not V else (0, W); f[:] = np.clip(pa[..., None]*np.float32([.92, 1.02, .96])*np.where((xx > x0) & (xx < x1), 1, 0)[..., None], 0, 255).astype(np.uint8); [cv2.line(f, pt(x0, y), pt(x1, y), (52, 58, 55), 2) for y in np.arange(H*.05, H, U*.24)]; w, h = U*.7, U*.54; cx, cy = W/2, H*(.36 if not V else .4); C = (140, 162, 168)
        pega(f, tarjeta(np.dstack([np.full((int(h*1.14), int(w), 3), C, np.uint8)])[..., :3], rz=0), cx, cy); cv2.rectangle(f, pt(cx-w*.43, cy-h*.49), pt(cx+w*.43, cy+h*.37), (132, 152, 158), -1); pega(f, redonda(np.full((int(h*.76), int(w*.78), 3), (30, 44, 24), np.uint8), U*.04), cx, cy-h*.06); cv2.rectangle(f, pt(cx+w*.3, cy+h*.46), pt(cx+w*.4, cy+h*.5), (60, 190, 240), -1); cv2.rectangle(f, pt(cx-w*.25, cy+h*.57), pt(cx+w*.25, cy+h*.68), (140, 160, 166), -1); kx, ky, kw, kh = cx, cy+h*.9, w*1.12, h*.27; cv2.fillPoly(f, [np.array([pt(kx-kw*.47, ky-kh/2), pt(kx+kw*.47, ky-kh/2), pt(kx+kw*.52, ky+kh/2), pt(kx-kw*.52, ky+kh/2)])], C, cv2.LINE_AA)
        for a in range(4): [cv2.rectangle(f, pt(kx-kw*.45+b*kw*.9/16, ky-kh*.4+a*kh*.2), pt(kx-kw*.45+(b+.86)*kw*.9/16, ky-kh*.4+(a+.8)*kh*.2), (168, 188, 194), -1) for b in range(16)]
        return f, (cx, cy-h*.06, w*.78, h*.76)
    B, (cx, cy, w, h) = cache(("compu", W, H), mk); f = B.copy(); t = " ".join(X); v = int(q*1.45*len(t)); a = 0; px = h*.105; L = X
    for b, l in enumerate(L): z = l[:max(0, v-a)]; a += len(l)+1; z and pega(f, T(R, z+("█" if v < a else ""), px, p.get("color", "#8dffb0"), "mono", brillo=.12, maxw=w*.86), cx-w*.42, cy-h*.3+b*px*1.6, an="l")
    c = np.zeros_like(f); cv2.circle(c, pt(cx+w*.05, cy-h*.36), int(U*.03), (150, 170, 150), -1, cv2.LINE_AA); f = cv2.add(f, desenfoca(c, U*.015)); return acerca(halo(f, .2), 1+.1*q, .5, cy/H)
def gis(R, s, i, k):
    """Pizarra: diagrama de gis al centro y flechas, números y letras que se trazan solos en desorden alrededor. p.fondo "azul": dibujo científico de tiza (planta o vaina) sobre azul oscuro con la toma en transparencia; entra girado."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i); az = p.get("fondo") == "azul"; f = (np.full((H, W, 3), (46, 26, 12), np.uint8) if az else liso(R, "#141416", q, W, H)); r = rnd("gis", s.get("esc", k)); L = np.zeros((H, W), np.uint8); cx, cy = W/2, H/2
    if az and M[0]: f = cv2.addWeighted(f, .8, PE.grade(trata(R, toma(R, M[0], g/R.fps, W, H, 1.1), "bn"), {"stops": [(0, "#050a18"), (1, "#40609a")], "mix": 1}), .4, 0)
    def tz(P, u, w=None): P = np.array(P); a = max(2, int(len(P)*cl(u))); cl(u) > 0 and cv2.polylines(L, [(P[:a]).astype(np.int32)], False, 235, w or max(2, U//260), cv2.LINE_AA)
    def curva(fn, N=60): return [fn(t) for t in np.linspace(0, 1, N)]
    if az:
        d = U*.36; e = cl(q*3+.45); 
        for o in (1, .82): tz(curva(lambda t: (cx+math.cos(t*6.283)*d*1.25*o, cy*.98+math.sin(t*6.283)*d*.42*o+math.cos(t*6.283)**2*d*.2)), e)
        for b in range(6): tz(curva(lambda t: (cx+(b-2.5)*d*.36+math.cos(t*6.283)*d*.15, cy*1.0+math.sin(t*6.283)*d*.17)), e*1.3-b*.05); [tz([(cx+(b-2.5)*d*.36-d*.1+c*d*.05, cy-d*.08), (cx+(b-2.5)*d*.36-d*.04+c*d*.05, cy+d*.1)], e*1.4-.3, 1) for c in range(4)]
        for sg in (-1, 1): [tz(curva(lambda t: (cx+sg*d*(1.2+.3*t), cy+(b-1)*d*.3*t-d*.1+math.sin(t*9)*d*.05)), e) for b in range(3)]; tz(curva(lambda t: (cx+sg*d*(.3+.9*t), cy-sg*d*(.75+.12*math.sin(t*5)))), e); [tz(curva(lambda t: (cx+sg*d*.9+math.cos(t*6.283)*d*.32, cy-sg*d*(.95+.1*b)+math.sin(t*6.283)*d*.13)), e) for b in range(2)]
        FT = (("Aa × Aa", .22, .17), ("3 : 1", .76, .82), ("fig. 7", .8, .2), ("P. sativum", .24, .84)) if not p.get("formulas") else (("AA  Aa", .24, .16), ("Aa  aa", .24, .21), ("¾ + ¼ = 1", .68, .15), ("n = 7324", .7, .24), ("5474 : 1850", .3, .33), ("p² + 2pq + q²", .56, .7), ("2.96 : 1", .24, .78), ("F1 → F2", .74, .8), ("½ · ½", .8, .34), ("a × a", .2, .66), ("x = 28 000", .5, .88))
        for t, x, y in FT: z = T(R, t, U*.05, "#ffffff", "mano"); x0, y0 = int(x*W-z.shape[1]/2), int(y*H-z.shape[0]/2); x0 >= 0 and y0 >= 0 and x0+z.shape[1] < W and L[y0:y0+z.shape[0], x0:x0+z.shape[1]].__setitem__(slice(None), np.maximum(L[y0:y0+z.shape[0], x0:x0+z.shape[1]], (z[..., 3]*.7).astype(np.uint8)))
    else:
        d = U*.24; e = cl(q*2.2+.2)
        for b in range(9): tz([(cx-d, cy-d+b*d/4), (cx+d, cy-d+b*d/4)], e, 1); tz([(cx-d+b*d/4, cy-d), (cx-d+b*d/4, cy+d)], e, 1)
        tz(curva(lambda t: (cx-d*1.1+2.2*d*t, cy+d*.2-math.sin(t*3.1)*d*.55*(1-t*.4))), e, max(3, U//150))
        for b in range(26):
            u = cl((q-.12-.03*b)/.12); a = r.random()*6.28; x, y = cx+math.cos(a)*U*r.uniform(.36, .8)*(1.1 if not V else .55), cy+math.sin(a)*U*r.uniform(.33, .5)*(1 if not V else 1.5)
            if u <= 0: continue
            if b % 3 == 0: tz([(x, y), (x+(cx-x)*.35*u, y+(cy-y)*.35*u)], 1); 
            else: z = letra(R, r.choice([str(X[0]) if X else "20", "12°", "x²", "L/D", "0.52", "a+b", "≠", "14", "N", "½"]), U*r.uniform(.09, .21), "#ffffff", "manual"); x0, y0 = int(x), int(y); x1, y1 = min(W, x0+z.shape[1]), min(H, y0+z.shape[0]); x0 > 0 and y0 > 0 and x1 > x0 and y1 > y0 and L[y0:y1, x0:x1].__setitem__(slice(None), np.maximum(L[y0:y1, x0:x1], (z[:y1-y0, :x1-x0, 3]*u).astype(np.uint8)))
    no = cache(("tiza", W, H), lambda: (np.clip(cv2.GaussianBlur(np.random.default_rng(1).normal(0, 1, (H, W)).astype(np.float32), (0, 0), .9)*1.3+.72, .15, 1)*255).astype(np.uint8)); L = cv2.multiply(L, no, scale=1/255); f = cv2.add(f, cv2.merge([L, L, cv2.convertScaleAbs(L, alpha=.95)])); a = p.get("gira", 8)*(1-out(q*1.8)) if az else p.get("gira", 8)*q; z = (1.5-.42*out(q*1.8)) if az else 1.25-.22*q; f = acerca(f, z, rz=-a); f = cv2.multiply(f, vineta(W, H, .5), scale=1/255); return bloque(R, f, X if az else [], p, g, n)
def rotulo_vivo(R, s, i, k):
    """Rótulo de película con indicadores de videocasetera (PLAY, SP, contador): mayúsculas con resplandor que ondulan letra por letra; en el último corte las letras vuelan desordenadas y arman la palabra en arco."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i); f = vhs(cv2.convertScaleAbs(vista(R, s, i, {**p, "cam": {"z": [1.02, 1.12]}}), alpha=.72), g); N = len(X); T_ = p.get("tiempos") or [b/N for b in range(N)]; a = max(0, sum(1 for t in T_ if q >= t)-1); t0 = T_[a]*n; d = ((T_+[1])[a+1])*n-t0; h = g-t0; l = X[a]; fin = a == N-1; px = U*(.1 if fin else .07); r = [T(R, c, px, "#fbf7ef", "sans", brillo=.14) for c in l]; an = [ancho(R, c, "sans")/60*px+px*.02 for c in l]; tot = sum(an); z = min(1, W*.86/tot); y0 = H*(.68 if not V else .6); x = W/2-tot*z/2; vis = len(l) if fin else int(h/max(1, d*.55)*len(l))+1
    for b, c in enumerate(r[:vis]):
        xx = x+an[b]*z/2; u = (b+.5)/len(l)-.5; yy = y0+(math.sin(h*.22+b*.55)*U*.006 if not fin else U*.09*(4*u*u)); e = expo((h-b*.8+2)/10) if fin else 1; q_ = rnd("vl", b); pega(f, gira(c, (1-e)*q_.uniform(-160, 160)-(u*22 if fin else 0)), xx+(1-e)*q_.uniform(-.4, .4)*W, yy+(1-e)*q_.uniform(-.5, .2)*H, min(1, .3+e), z); x += an[b]*z
    y = H*(.08 if not V else .14); [pega(f, T(R, t, U*.036, "#dfe6ea", "mono"), xx, yy, .75, an="l") for t, xx, yy in (("PLAY ▶", W*.06, y), ("SP", W*.06, H*(.92 if not V else .8)), ("0:%02d:%02d" % (g//R.fps % 60, g % R.fps), W*.78, H*(.92 if not V else .8)))]; return f
def pantallas_verdes(R, s, i, k):
    """Pantallas verdes de barrido repartidas sobre negro con línea láser roja; entran enormes y se alejan con salto. p.modo texto: renglones verdes de archivos que suben a los lados y atrás de una computadora."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i); f = np.zeros((H, W, 3), np.uint8); r = rnd("ver", 2)
    if p.get("modo") == "texto":
        ls = ["ala_%02d.dat" % b for b in range(9)]+["cruza 12 x 34", "vaina.lisa 5474", "vaina.rug 1850", "gen A dominante", "razon 2.96 : 1", "copia ok", "leer ../huerto", "total 7324"]; px = U*.028
        for c in range(3 if V else 5): [pega(f, T(R, ls[(b*7+c*5) % len(ls)], px, ("#7dfc9a", "#4fbf6c", "#a9ffc0")[(b+c) % 3], "mono"), W*(c/(3 if V else 5))+U*.02, (b*px*1.5-g*(2+c % 2)*U*.002) % (H+px*2)-px, .85, an="l") for b in range(int(H/(px*1.5))+2)]
        w = U*(.62 if V else .56); im = PE.barrel(PE.grade(foto(R, M[0], g/R.fps, w, w*.78), {"stops": [(0, "#031208"), (1, "#a8ffbe")], "mix": .85}), .12); pega(f, tarjeta(im, int(U*.02), (60, 78, 66)), W/2, H*.5); return bloque(R, halo(f, .3), X, p, g, n)
    z = 2.4-1.5*expo(q*1.6)+(.12 if g > n*.6 else 0)
    for b in range(int(p.get("n") or 6)): x, y = [(-.33, -.4), (.02, -.36), (.36, -.22), (-.3, .05), (.18, .3), (-.2, .42)][b % 6]; w = U*(.3, .28, .26, .24, .44, .3)[b % 6]*z; im = PE.grade(trata(R, foto(R, elige(M, b), g/R.fps, w, w*.72), "bn"), {"stops": [(0, "#041a10"), (1, p.get("color", "#8fe0a8"))], "mix": 1}); im[::4] = im[::4]//2; pega(f, tarjeta(im, sombra=False), W/2+x*W*z*(1 if V else .8), H/2+y*H*z*.8)
    cv2.line(f, pt(0, H*(.3+.4*q)), pt(W, H*(.34+.4*q)), (40, 30, 235), 2, cv2.LINE_AA); return bloque(R, halo(f, .45), X, p, g, n)
def diagrama_blanco(R, s, i, k):
    """Único plano blanco: escritorio de diseño con ventanas grises, cuadro de selección con asas, círculo azul, tira binaria y microtexto; la palabra clave en mayúsculas dentro de una barra negra que se abre letra por letra."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i)
    def mk():
        f = liso(R, "#f4f4f3", 0, W, H); r = rnd("dia", 1); A = hx(p.get("color", "#1f6fe0")); [cv2.line(f, (x, 0), (x, H), (232, 231, 230), 1) for x in range(0, W, U//16)]; [cv2.line(f, (0, y), (W, y), (232, 231, 230), 1) for y in range(0, H, U//16)]
        for x, y, w, h in ((.06, .12, .4, .16), (.58, .68, .36, .13), (.1, .74, .3, .12)): x, y, w, h = x*W, y*H, w*W, h*H; cv2.rectangle(f, pt(x, y), pt(x+w, y+h), (214, 213, 212), -1); cv2.rectangle(f, pt(x, y), pt(x+w, y+U*.028), (182, 180, 180), -1); [cv2.rectangle(f, pt(x+U*.02, y+U*(.05+.022*b)), pt(x+U*.02+w*r.uniform(.3, .8), y+U*(.058+.022*b)), (168, 166, 166), -1) for b in range(int(h/(U*.022))-3)]
        cv2.circle(f, pt(W*.52, H*.5), int(U*.27), A, max(1, U//400), cv2.LINE_AA); a = (W*.5-U*.2, H*.5-U*.2, W*.5+U*.2, H*.5+U*.2); cv2.rectangle(f, pt(*a[:2]), pt(*a[2:]), A, 1); [(cv2.rectangle(f, pt(x-5, y-5), pt(x+5, y+5), (255, 255, 255), -1), cv2.rectangle(f, pt(x-5, y-5), pt(x+5, y+5), A, 1)) for x in (a[0], (a[0]+a[2])/2, a[2]) for y in (a[1], (a[1]+a[3])/2, a[3])]; pega(f, T(R, "".join(r.choice("01") for _ in range(90)), U*.026, "#333338", "mono"), W*.03, H*.36, an="l"); [pega(f, T(R, t, U*.02, "#55555c", "mono"), W*x, H*y, an="l") for t, x, y in (("w 412  h 412", .62, .31), ("capa 3 / foco", .08, .66), ("x .50 y .50", .64, .61))]; return f
    f = acerca(cache(("diag", W, H), mk), 1.02+.03*q); f = bloque(R, f, X[:1], {"tam": .085, "y": .44 if not V else .46}, g, int(n*.5), "#17171a"); t0 = n*.3; e = cl((g-t0)/(n*.3)); l = X[1] if len(X) > 1 else ""
    if e > 0: r = T(R, l, U*.13, "#ffffff", "negra", maxw=W*.8); v = l[:max(1, int(len(l)*e))]; c = int(r.shape[1]*ancho(R, v, "negra")/ancho(R, l, "negra")); y = H*(.56 if not V else .52); x = W/2-r.shape[1]/2; cv2.rectangle(f, pt(x-U*.015, y-r.shape[0]*.42), pt(x+c+U*.015, y+r.shape[0]*.42), (10, 10, 12), -1); pega(f, r[:, :c], x, y, an="l")
    return f

def tapete(R, s, i, k):
    """Tapete de corte verde con retícula: foto con borde blanco al centro, signo arriba y frase bajo la foto; dos recortes con chincheta a los lados que salen de cuadro al acercarse recto (1→2.1)."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i); z = 1+1.1*io(q) if not p.get("notas") else 1.24-.24*out(q)
    def mk():
        f = np.full((H, W, 3), hx("#0f7a55"), np.uint8); G = U/11
        for a in range(-20, 40):
            for x in (W/2+(a-10)*G,): cv2.line(f, pt(x, 0), pt(x, H), (140, 190, 130), 2 if a % 5 == 0 else 1, cv2.LINE_AA); cv2.line(f, pt(0, H/2+(a-10)*G), pt(W, H/2+(a-10)*G), (140, 190, 130), 2 if a % 5 == 0 else 1, cv2.LINE_AA)
        for sg in (1, -1): cv2.line(f, pt(W/2-sg*H, -H*.5), pt(W/2+sg*H, H*1.5), (140, 190, 130), 1, cv2.LINE_AA)
        for x, y, rz, b in ((.13, .3, -7, 0), (.87, .68, 5, 1)):
            if V: x, y = (.24, .2) if b == 0 else (.76, .76)
            if p.get("notas"): break
            w = U*.32; c = papel(R, int(w), int(w*1.15), "#f3f2ee", .08, False); pega(c, T(R, ("El Diario", "Editorial")[b], w*.11, "#17171a", "prensa"), w*.1, w*.14, an="l"); [prosa(R, c, w*.1, w*(.28+.085*a), w*.8, w*.052, ("tap", b, a), "#77757a") for a in range(9)]; pega(f, tarjeta(c, rz=rz), x*W, y*H); cv2.circle(f, pt(x*W, y*H-w*.52), int(U*.016), (40, 36, 215), -1, cv2.LINE_AA); cv2.circle(f, pt(x*W-2, y*H-w*.52-3), int(U*.005), (200, 190, 255), -1, cv2.LINE_AA)
        if p.get("notas"):
            r = rnd("notas", 3); L_ = [(.07, .16), (.24, .07), (.45, .05), (.66, .08), (.86, .13), (.95, .4), (.91, .72), (.74, .93), (.5, .96), (.27, .93), (.09, .8), (.05, .47)]; N_ = p.get("etiquetas") or ["muelle", "15.5 m", "1896", "1933", "ola", "costo", "plano", "voto", "obra", "puerto", "escuela", "río"]; pn = []
            for b, (x, y) in enumerate(L_): w = U*r.uniform(.17, .25); c = papel(R, int(w), int(w*r.uniform(.7, 1.05)), ("#f4b8c4", "#f3df7a", "#f1eee4", "#e9d8b4")[b % 4], .1, False); pega(c, T(R, N_[b % len(N_)], w*.2, "#2a2a30", "mano", maxw=w*.84), w/2, w*.24); [cv2.line(c, pt(w*.12, w*(.42+.1*a)), pt(w*r.uniform(.5, .88), w*(.42+.1*a)), (150, 146, 144), 1, cv2.LINE_AA) for a in range(3)]; pega(f, tarjeta(c, rz=r.uniform(-14, 14)), x*W, y*H); pn.append((x*W, y*H-w*.3))
            for a, b in zip(pn, pn[1:]+pn[:1]): cv2.line(f, pt(a[0]+2, a[1]+4), pt(b[0]+2, b[1]+4), (30, 60, 40), max(1, U//360), cv2.LINE_AA); cv2.line(f, pt(*a), pt(*b), (150, 60, 90), max(1, U//360), cv2.LINE_AA)
            for a in pn: cv2.circle(f, pt(*a), int(U*.013), (190, 70, 110), -1, cv2.LINE_AA); cv2.circle(f, pt(a[0]-2, a[1]-3), int(U*.004), (240, 200, 220), -1, cv2.LINE_AA)
        return f
    if p.get("notas"):
        f = acerca(cache(("tapeten", W, H, "n"), mk), z); w = U*.5*z; v = min(len(M)*2, 1+g//5)
        for b in range(max(0, v-3), v): m = elige(M, b); pega(f, tarjeta(trata(R, foto(R, m, g/R.fps, w*(1 if b % 2 else .72), w*.72), "bn" if b < v-1 and b % 2 == 0 else ""), max(2, int(w*.014)), rz=((b*37) % 11)-5), W/2+U*.012*math.sin(b*2), H/2+U*.012*math.cos(b*3))
        f = bloque(R, f, [X[0]] if X else [], {"tam": .06, "y": .5, "rep": .3}, g, n); return cv2.multiply(f, vineta(W, H, .5), scale=1/255)
    f = acerca(cache(("tapete", W, H), mk), z); w = U*.4*z*(1 if not V else 1.0); w = min(w, W*.9); h = w*.62; e = expo((g+1)/7); pega(f, tarjeta(foto(R, M[0], g/R.fps, w, h, 1.03), max(2, int(w*.018))), W/2, H/2, e); pega(f, T(R, X[0] if X else "?", w*.26, "#ffffff", "negra"), W/2, H/2-h*.5-w*.14, e)
    if len(X) > 1: f = bloque(R, f, [X[1]], {"tam": .05+.02*q, "y": min(.93 if not V else .74, .5+(h*.5+U*.06)/H), "rep": .5, "maxw": .86}, g, n)
    return cv2.multiply(f, vineta(W, H, .45), scale=1/255)
def cuaderno(R, s, i, k):
    """Cuaderno de espiral color kraft con cinta y título a mano: crece y gira apenas con palabras negras a cada lado; p.abre = cuándo la cubierta gira hacia la izquierda; p.entra = cuándo la cámara entra a la hoja crema hasta llenar el cuadro con el texto (chico, enorme, chico)."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i); f = liso(R, "#f4f4f5", q, W, H); w, h = int(U*.37), int(U*.52); ta, te = p.get("abre", 2), p.get("entra", 2); ab = io((q-ta)/.2); en = expo((q-te)/.25) if q > te else 0; e = expo((g+1)/9) if ta > .1 else 1; z = (1.1+.3*q)*(1+(1.25*max(W/w, H/h)-1)*en**1.5) if te < 2 or ta < 2 else 1+.18*q; z *= .7+.3*e; cx, cy = W/2+w*.5*ab*z*(1-en), H*(.5 if not V else .43)+(H*.07*en if V else 0)
    def tapa():
        c = papel(R, w, h, "#c98f4e", .25, False); cv2.rectangle(c, pt(w*.62, h*.1), pt(w*.98, h*.17), hx("#e6cfa3"), -1); t = gira(np.dstack([papel(R, int(w*.8), int(h*.24), "#d7a566", .1, False), np.full((int(h*.24), int(w*.8)), 255, np.uint8)]), 6); pega(c, t, w*.54, h*.4); r = gira(letra(R, p.get("titulo", "TERCOS"), h*.15, "#1a1614", "mano"), 6); pega(c, PE.fit_w(r, w*.78), w*.54, h*.4); cv2.line(c, pt(w*.22, h*.55), pt(w*.86, h*.5), hx("#c4281f"), max(2, int(h*.012)), cv2.LINE_AA); cv2.circle(c, pt(w*.76, h*.8), int(w*.12), hx("#f2c12e"), -1, cv2.LINE_AA); L = lambda *a: cv2.polylines(c, [np.array([pt(w*(.76+x), h*.8+w*y) for x, y in a])], False, (26, 22, 20), max(1, int(w*.012)), cv2.LINE_AA); L((0, .08), (-.03, .03), (-.03, -.04), (0, -.09), (.03, -.04), (.03, .03), (0, .08)); L((-.03, .02), (-.06, .07)); L((.03, .02), (.06, .07)); return c
    pg = papel(R, w, h, p.get("hoja", "#ead9bf"), .1, False); pega(f, tarjeta(pg, rz=0), cx, cy, 1, z) if en < .98 else f.__setitem__(slice(None), hx(p.get("hoja", "#ead9bf")))
    if ab < 1:
        c = cache(("tapacu", w, h, p.get("titulo")), tapa) if ab < .5 else np.full((h, w, 3), hx("#b98247"), np.uint8); a = ab*math.pi*.96; x0 = cx-w*z/2; ww = math.cos(a)*w*z; sk = math.sin(a)*h*z*.1; y0 = cy-h*z/2; Q = [(x0, y0), (x0+ww, y0-sk), (x0+ww, y0+h*z+sk), (x0, y0+h*z)]
        if abs(ww) > 3: f = mezcla(f, persp(cv2.convertScaleAbs(c, alpha=1-.3*math.sin(a)), Q, W, H), persp(np.full((h, w), 255, np.uint8), Q, W, H))
    if en < .9:
        for b in range(14): y = cy-h*z/2+h*z*(b+.6)/14.2; x = cx-w*z/2; cv2.ellipse(f, pt(x, y), pt(w*.05*z, h*.009*z), 0, 0, 360, (40, 38, 40), max(2, int(U*.005*min(z, 3))), cv2.LINE_AA)
    if ta >= .5: f = acerca(f, 1, rz=3-4*q, borde=cv2.BORDER_REPLICATE)
    if te < 2: return bloque(R, f, X, {"tam": .27, "tams": [.4]+[1]+[.3]*5, "inter": .92, "x": .5, "y": .47, "rep": .6, **p}, g-int(n*(te+.1)), int(n*(.9-te)), "#3a3836")
    ws = " ".join(X).split(); a = (len(ws)+1)//2
    if V: f = bloque(R, f, [" ".join(ws[:a])], {"tam": .07, "y": .2}, g, n//2, "#1a1a1d"); return bloque(R, f, [" ".join(ws[a:])], {"tam": .07, "y": .68, "rep": .7}, g-int(n*.45), n//2, "#1a1a1d")
    f = bloque(R, f, [" ".join(ws[:a])], {"tam": .056, "x": .5-(w*z*.5+U*.06)/W, "an": "r", "maxw": .3}, g, n//2, "#1a1a1d"); return bloque(R, f, [" ".join(ws[a:])], {"tam": .056, "x": .5+(w*z*.5+U*.05)/W, "an": "l", "maxw": .3, "rep": .8}, g-int(n*.45), n//2, "#1a1a1d")
def boceto(R, s, i, k):
    """Bocetos amarillos de trazo suelto sobre negro en un recuadro que deja franjas blancas laterales; cada corte lo ensancha hasta llenar el cuadro (50→80→100 %) y la hoja se desliza."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i); j = s.get("j", 0); a = (.5, .8, 1.)[min(2, j)]; c = hx(p.get("color", "#e8d23a")); f = np.full((H, W, 3), 246, np.uint8); L = np.full((H, W, 3), (10, 12, 12), np.uint8); r = rnd("boc", g//3); d = U*(.62+.12*j)*(1 if not V else 1.1); cx, cy = W/2+(q-.5)*U*.12, H*(.48 if not V else .44); rz = math.radians((-18, 12, -78)[j % 3])
    def tz(P, w=2):
        P = np.array(P, float)*d; P = np.stack([P[:, 0]*math.cos(rz)-P[:, 1]*math.sin(rz), P[:, 0]*math.sin(rz)+P[:, 1]*math.cos(rz)], 1)+[cx, cy]
        for b in range(3): cv2.polylines(L, [(P+[(r.gauss(0, U*.0035), r.gauss(0, U*.0035)) for _ in P]).astype(np.int32)], False, tuple(int(v*(1, .7, .5)[b]) for v in c), w if b == 0 else 1, cv2.LINE_AA)
    N = np.linspace(0, 1, 14); tz([(-.62+.32*(1-(1-t)**2)*1.0, -.13*math.sin(t*1.57)) for t in N], 3); tz([(-.62+.32*(1-(1-t)**2)*1.0, .13*math.sin(t*1.57)) for t in N], 3); tz([(-.3, -.13), (.42, -.13), (.42, .13), (-.3, .13)], 3); tz([(-.3, -.13), (-.3, .13)]); tz([(.22, -.13), (.42, -.32), (.56, -.32), (.42, -.13)], 3); tz([(.22, .13), (.42, .32), (.56, .32), (.42, .13)], 3); tz([(.42, -.08), (.54, -.12), (.54, .12), (.42, .08)], 3); [tz([(.56, y), (.56+r.uniform(.12, .24), y*1.5)]) for y in np.linspace(-.1, .1, 6)]; tz([(-.2, 0), (.36, 0)]); [tz([(-.12+.12*b+.05*math.cos(t*6.28), .05*math.sin(t*6.28)) for t in N]) for b in range(3)]; [tz([(x, -.13), (x+.07, .13)], 1) for x in np.linspace(-.28, .34, 12)]
    x0 = int(W*(1-a)/2); f[:, x0:W-x0] = L[:, x0:W-x0]; return bloque(R, halo(f, .15, .01) if a < 1 else halo(f, .3, .01), X, {"tam": .05, **p}, g, n)

def corcho(R, s, i, k):
    """Tablero de corcho en una sola toma larga: arranca en la etiqueta oscura con el año, la cámara sigue el hilo rojo de hoja en hoja (muy cerca, desenfoque entre paradas) y el resaltador se pinta al llegar. Hojas: 1 titular y foto, 2 encabezado azul oscuro, 3 rasgada con titular resaltado."""
    W, H, U, V, g, n, q, M, X, p = base(R, s, i); X = (X+["…"]*4)[:4]; CW, CH = int(W*2.5), int(H*2.0); dw = U*(.86 if not V else .8); dh = dw*1.12; P = [(.17, .26), (.4, .33), (.73, .6), (.3, .74)] if not V else [(.3, .16), (.34, .38), (.68, .6), (.32, .82)]
    def mk():
        r = np.random.default_rng(21); f = np.ones((CH, CW, 3), np.float32)*np.array(hx("#b5854f"), np.float32); a = cv2.resize(r.normal(0, 1, (CH//2, CW//2)).astype(np.float32), (CW, CH)); b = cv2.resize(cv2.GaussianBlur(r.normal(0, 1, (CH//4, CW//4)).astype(np.float32), (0, 0), 1.3), (CW, CH)); f = np.clip(f+(a*15+b*34)[..., None], 0, 255).astype(np.uint8); O = []; pins = []
        for t, x, y, z, c in (("tubo", .56, .2, .2, "#7a2222"), ("1100", .86, .3, .15, "#2a4a7a"), ("ABC", .5, .86, .17, "#8a5a1a"), ("0 1", .08, .62, .16, "#33663a")): e = np.zeros((int(U*z), int(U*z*1.6), 3), np.uint8)+np.uint8(hx("#e9d8b4")); pega(e, T(R, t, U*z*.55, c, "negra"), e.shape[1]/2, e.shape[0]/2); pega(f, sombra_(gira(cv2.copyMakeBorder(redonda(e, U*z*.5), 8, 8, 8, 8, cv2.BORDER_CONSTANT), 12*(1 if x > .5 else -1)), U*.02), x*CW, y*CH)
        e = np.full((int(U*.2), int(U*.46), 3), (32, 30, 30), np.uint8); pega(e, T(R, X[0], U*.15, "#f3f1ea", "negra", maxw=U*.4), U*.23, U*.1); pega(f, tarjeta(e, rz=-1), P[0][0]*CW, P[0][1]*CH); pins.append((P[0][0]*CW, P[0][1]*CH-U*.07)); L = f.copy()
        for d in (1, 2, 3):
            rz = (4, -4, 3)[d-1]; dos = []
            for con_ in (0, 1):
                c = papel(R, int(dw), int(dh if d < 3 else dh*.62), "#f5f3ee", .07, False); w, h = c.shape[1], c.shape[0]; m = w*.08; y = h*(.135 if d < 3 else .17); osc = d == 2
                if osc: cv2.rectangle(c, (0, 0), (w, int(h*.36)), hx("#14264a"), -1)
                for l in renglones(R, X[d], w*.082, "sans", w*.84)[:3]:
                    t = T(R, " ".join(l), w*.082, "#f4f4f6" if osc else "#17171a", "sans")
                    if con_ and d == 3: cv2.rectangle(c, pt(m, y-w*.045), pt(m+t.shape[1], y+w*.05), hx("#f2b632"), -1)
                    pega(c, t, m, y, an="l"); y += w*.098
                y += w*.01; ini = y
                if osc: y += 0; [(con_ and cv2.rectangle(c, pt(m, y+b*w*.05-w*.02), pt(m+w*(.8, .56)[b], y+b*w*.05+w*.024), hx("#efe3a8"), -1), prosa(R, c, m, y+b*w*.05, w*(.8, .56)[b], w*.036, ("cor", d, "e", b), "#17171a" if con_ else "#cfd6e4", "sans")) for b in (0, 1)]; y = h*.44
                j = 0
                while y < h-m*.6:
                    con_ and d == 1 and j < 2 and cv2.rectangle(c, pt(m, y-w*.022), pt(m+w*(.84, .5)[j], y+w*.024), hx("#f2b632"), -1); prosa(R, c, m, y, w*(.84 if j % 7 != 6 else .4), w*.038, ("cor", d, j), "#3b3a40", "sans" if d != 3 else "prensa"); y += w*.055; j += 1
                    if d == 1 and j == 7: im = foto(R, M[0], 0, w*.84, w*.3); pon(c, im, m, y); y += w*.35
                dos.append(c)
            if d == 3: a_ = np.zeros(dos[0].shape[:2], np.uint8); rr = rnd("rasg", 1); w, h = a_.shape[1], a_.shape[0]; cv2.fillPoly(a_, [np.array([(x, rr.randint(0, 5)) for x in range(0, w+1, 14)]+[(w-rr.randint(0, 8), y) for y in range(0, h, 12)]+[(x, h-rr.randint(4, 22)) for x in range(w, -1, -11)]+[(rr.randint(0, 6), y) for y in range(h, 0, -14)])], 255)
            for f_, c in ((f, dos[0]), (L, dos[1])): t = tarjeta(c, rz=rz); pega(f_, t, P[d][0]*CW, P[d][1]*CH)
            pins.append((P[d][0]*CW+dw*.46*(1 if d < 3 else -1), P[d][1]*CH-(dh if d < 3 else dh*.62)*.45)); x, y = P[d][0]*CW, P[d][1]*CH; O.append((int(max(0, x-dw*.62)), int(max(0, y-dh*.7)), int(min(CW, x+dw*.62)), int(min(CH, y+dh*.7))))
        for f_ in (f, L):
            for a, b in zip(pins, pins[1:]): c = ((a[0]+b[0])/2, (a[1]+b[1])/2+U*.1); Q = np.array([[(1-t)**2*a[z]+2*t*(1-t)*c[z]+t*t*b[z] for z in (0, 1)] for t in np.linspace(0, 1, 40)], np.int32); cv2.polylines(f_, [Q+[4, 9]], False, (30, 48, 72), max(3, int(U*.007)), cv2.LINE_AA); cv2.polylines(f_, [Q], False, (34, 28, 178), max(3, int(U*.0075)), cv2.LINE_AA); cv2.polylines(f_, [Q-[0, 1]], False, (80, 70, 225), max(1, int(U*.002)), cv2.LINE_AA)
            for a in pins: cv2.circle(f_, pt(a[0]+5, a[1]+9), int(U*.024), (30, 44, 66), -1, cv2.LINE_AA); cv2.circle(f_, pt(*a), int(U*.024), (30, 26, 190), -1, cv2.LINE_AA); cv2.circle(f_, pt(a[0]-4, a[1]-5), int(U*.008), (190, 180, 250), -1, cv2.LINE_AA)
        return f, L, O
    B, L, O = cache(("corcho", s.get("esc", k), W, H), mk); C = [(P[0][0], P[0][1], 1.25), (P[1][0], P[1][1]-(.05 if not V else .02), 1.0), (P[2][0], P[2][1]-(.05 if not V else .02), 1.0), (P[3][0], P[3][1], 1.12)]; tt = p.get("paradas") or [0, .14, .44, .72]
    def cam(q_): a = max(0, sum(1 for t in tt if q_ >= t)-1); e = io((q_-tt[a])/.085) if a else 1; A, Z = C[max(0, a-1)], C[a]; u = (q_-tt[a]); return [A[b]+(Z[b]-A[b])*e for b in range(3)], a, u
    (x, y, z), a, u = cam(q); (x2, y2, _), _, _ = cam(max(0, q-1/n)); z *= (1.5-.5*out(q/.08) if q < .08 else 1)*(1+.35*u); x += .02*u; w, h = W/z, H/z
    if a: x0, y0, x1, y1 = O[a-1]; c = int((x1-x0)*io(cl((u-.09)/.1))); f_ = np.ascontiguousarray(B[y0:y1, x0:x1]); f_ = f_.copy(); f_[:, :c] = L[y0:y1, x0:x1][:, :c]
    cx, cy = min(max(x*CW, w/2), CW-w/2), min(max(y*CH, h/2), CH-h/2); sx, sy = int(cx-w/2), int(cy-h/2); R_ = B[max(0, sy):sy+int(h)+1, max(0, sx):sx+int(w)+1].copy()
    if a: X0, Y0 = max(x0, sx), max(y0, sy); X1, Y1 = min(x1, sx+R_.shape[1]), min(y1, sy+R_.shape[0]); X1 > X0 and Y1 > Y0 and R_[Y0-sy:Y1-sy, X0-sx:X1-sx].__setitem__(slice(None), f_[Y0-y0:Y1-y0, X0-x0:X1-x0])
    f = cv2.resize(R_, (W, H), interpolation=cv2.INTER_LINEAR if z > 1 else cv2.INTER_AREA); v = math.hypot((x-x2)*CW, (y-y2)*CH)*z; f = PE.dir_blur(f, min(v*.8, U*.16), -math.degrees(math.atan2((y-y2)*CH, (x-x2)*CW))) if v > U*.012 else f; return cv2.multiply(PE.tilt_dof(f, .5, "y", .5, .55), vineta(W, H, .6), scale=1/255)
def g_progreso(f, gx, lf, W, H, seed, R):
    """Barra de avance de todo el video: línea blanca fina al pie que crece de 0 a 100 % con una pastilla blanca y el símbolo en la punta."""
    U = PE.corto(W, H); q = min(1, (gx.get("start", 0)+lf)/max(1, R.total)); y = int(H-U*.006) if W > H else int(H*.985); x = int(W*q); cv2.rectangle(f, (0, y), (x, y+max(2, int(U*.005))), (245, 245, 245), -1); r = int(U*.022); cv2.circle(f, (x, y-int(r*.4)), r, (250, 250, 250), -1, cv2.LINE_AA)
    for b in (-1, 0, 1): cv2.line(f, (int(x+b*r*.38-r*.12), int(y-r*.05)), (int(x+b*r*.38+r*.16), int(y-r*.75)), (20, 20, 22) if b < 1 else hx(mm(R)["acento"]), max(1, int(r*.2)), cv2.LINE_AA)
GFX = {"mma_progreso": g_progreso}

_S = {"corcho": corcho, "tapete": tapete, "cuaderno": cuaderno, "boceto": boceto, "texto": texto, "mosaico_revela": mosaico_revela, "recorte_fijo": recorte_fijo, "cabeza_abre": cabeza_abre, "rendija": rendija, "losetas": losetas, "multitud_umbral": multitud_umbral, "senal": senal, "tunel": tunel, "mesa_pantallas": mesa_pantallas, "fotos": fotos, "ventanas_viajan": ventanas_viajan, "celdas": celdas, "tarjetas_apiladas": tarjetas_apiladas, "ficha": ficha, "tele": tele,
      "rueda_nombres": rueda_nombres, "contador": contador, "regla_tiempo": regla_tiempo, "fieltro": fieltro, "haz_mesas": haz_mesas, "mesa_cenital": mesa_cenital, "pieza": pieza, "piezas_numeradas": piezas_numeradas, "planetas": planetas, "globo": globo,
      "reticula3d": reticula3d, "lente_barril": lente_barril, "plano_tecnico": plano_tecnico, "lineas": lineas, "figura_puntos": figura_puntos, "rejilla_luces": rejilla_luces, "tinta_crece": tinta_crece, "constelacion": constelacion, "visor": visor,
      "mural": mural, "carpeta": carpeta, "libro": libro, "pagina": pagina, "tendencia": tendencia, "expediente": expediente, "collage_rojo": collage_rojo, "silueta_roja": silueta_roja, "escalera": escalera, "marco_ilustrado": marco_ilustrado, "cierre": cierre, "cuarto3d": cuarto3d, "tiras_ojos": tiras_ojos, "grupo_sube": grupo_sube, "compu": compu, "gis": gis, "rotulo_vivo": rotulo_vivo, "pantallas_verdes": pantallas_verdes, "diagrama_blanco": diagrama_blanco}
SHOTS = {"mma_"+k: con(v) for k, v in _S.items()}
