"""Escenas propias (no salen de ninguna referencia): lámina con cámara y rayos X, trama de 1 bit que se escanea, diálogo de teletipo.
Se combinan con las escenas mm_* para historias con evidencia (grabados, fotos, documentos)."""
import cv2, math, numpy as np
PE = globals().get("PE")
def L(): return PE.PLUGIN_SHOTS["mm_metraje"].__globals__

def _cam(im, W, H, x, y, z, rz=0, fondo=None):
    """x, y = punto de la lámina al centro (0–1); z = ancho del cuadro / ancho visible de la lámina."""
    h, w = im.shape[:2]; k = z*W/w; a = math.radians(rz); c, s = k*math.cos(a), k*math.sin(a)
    M = np.float32([[c, -s, W/2-(c*x*w-s*y*h)], [s, c, H/2-(s*x*w+c*y*h)]])
    return cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_AREA if k < .7 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT if fondo else cv2.BORDER_REPLICATE, borderValue=fondo or (0, 0, 0)), M

def lamina(R, s, i, k):
    """Grabado o documento con cámara: p.de/p.a = [x, y, z] (y p.de_v/p.a_v en vertical), tinta sobre papel o en negativo (p.neg),
    p.sigue=imagen alineada a la que se funde (puertas que se abren), p.vela=[x,y] luz que recorre, p.rx=trazos del cuerpo oculto."""
    G = L(); W, H, U, V, g, n, q, M, X, p = G["base"](R, s, i); im = R.source(M[0]["src"]).frame(0); A = p.get("de_v" if V else "de", p.get("de", [.5, .5, 1])); B = p.get("a_v" if V else "a", p.get("a", A)); e = {"io": G["io"], "out": G["out"], "expo": G["expo"]}.get(p.get("curva"), lambda t: t)(q)
    x, y = A[0]+(B[0]-A[0])*e, A[1]+(B[1]-A[1])*e; z = math.exp(math.log(A[2])+(math.log(B[2])-math.log(A[2]))*e); rz = p.get("rz", 0)*(q-.5); f, Mx = _cam(im, W, H, x, y, z, rz)
    if p.get("sigue"):
        t = G["io"]((q-p.get("cuando", .35))/.22); f = cv2.addWeighted(f, 1-t, _cam(R.source(p["sigue"]).frame(0), W, H, x, y, z, rz)[0], t, 0) if t > 0 else f
    if p.get("neg"): f = PE.grade(255-f, {"stops": [[0, "#07070a"], [.45, "#4a4640"], [1, "#fff4e4"]], "mix": 1})
    else: f = cv2.multiply(PE.grade(f, {"stops": [[0, "#15120f"], [.5, "#8b8074"], [1, "#f3ede2"]], "mix": 1}), G["papel"](R, W, H, "#ffffff", .42, False), scale=1/255)
    if p.get("vela"):
        a, b = p["vela"][0], p["vela"][-1]; u, v = (np.array(a)+(np.array(b)-np.array(a))*G["io"](q*1.15))*[im.shape[1], im.shape[0]]; c = Mx@np.float32([u, v, 1]); r = U*(.36+.02*math.sin(g*1.3)+.015*math.sin(g*2.9)); yy, xx = np.mgrid[0:H//4, 0:W//4].astype(np.float32); d = np.exp(-(((xx*4-c[0])/r)**2+((yy*4-c[1])/r)**2)); d = cv2.resize(d, (W, H))[..., None]; f = np.clip(f*(.1+.95*d)+d*np.float32([4, 26, 62]), 0, 255).astype(np.uint8)
    if p.get("rx"):
        t = G["cl"]((q-p.get("rx_en", .15))/.3); o = np.zeros((H, W, 3), np.uint8); z_ = float(np.hypot(Mx[0, 0], Mx[1, 0])); pt = lambda a: tuple(int(v) for v in Mx@np.float32([a[0]*im.shape[1], a[1]*im.shape[0], 1])); col = G["hx"](G["mm"](R)["acento"]); T_ = p["rx"]; tot = len(T_)
        for b, tr in enumerate(T_):
            u = G["cl"](t*tot-b)
            if u <= 0: continue
            P = [pt(a) for a in tr["l"]]; w = max(2, int(tr["w"]*im.shape[1]*z_))
            if len(P) == 1: cv2.circle(o, P[0], int(w*u), col, -1, cv2.LINE_AA); continue
            m = u*(len(P)-1)
            for c in range(len(P)-1):
                if m <= c: break
                v = min(1, m-c); cv2.line(o, P[c], tuple(int(P[c][h]+(P[c+1][h]-P[c][h])*v) for h in (0, 1)), col, w, cv2.LINE_AA)
        pul = .85+.15*math.sin(g*.35); f = cv2.convertScaleAbs(f, alpha=1-.35*t); m1 = cv2.max(cv2.max(o[..., 0], o[..., 1]), o[..., 2]); m1 = ((m1 > 60)*255).astype(np.uint8); d = max(2, int(U*.006)); bo = cv2.subtract(m1, cv2.erode(m1, np.ones((d, d), np.uint8))); bo = cv2.GaussianBlur(bo, (0, 0), 1.1)
        C = np.zeros_like(f); C[:] = col; bo = cv2.multiply(C, cv2.merge([bo]*3), scale=1/255); f = cv2.add(cv2.addWeighted(f, 1, o, .3*pul, 0), cv2.add(cv2.convertScaleAbs(bo, alpha=1.25), cv2.convertScaleAbs(G["desenfoca"](o, U*.03), alpha=.55*pul)))
    if X:
        a = p.get("texto", [.5, .5]); a = p.get("texto_v", [.5, .3]) if V else a; G["pila"](R, f, X, q, W*a[0], H*a[1], U, est=p.get("est", "sans"), col="#ffffff" if p.get("neg") or p.get("vela") or p.get("rx") else "#141416", tam=p.get("tam", .13), acento=p.get("color"), maxw=W*(.86 if V else p.get("ancho", .5)))
    return f

def trama(R, s, i, k):
    """Imagen de 1 bit: se escanea renglón por renglón (p.escaneo=[q0,q1]), con p.n puntos por lado; p.zoom=[z0,z1] entra hasta ver los puntos y p.cifras escribe 0/1 en cada uno."""
    G = L(); W, H, U, V, g, n, q, M, X, p = G["base"](R, s, i); N = int(p.get("n", 176)); t = g/R.fps
    a = cv2.cvtColor(G["toma"](R, {**M[0], "fijo": p.get("fijo", True)}, t, N, N, p.get("enc", 1.0), look=False), cv2.COLOR_BGR2GRAY); a = cv2.createCLAHE(2.5, (4, 4)).apply(a); um = p.get("umbral") or int(cv2.threshold(a, 0, 255, cv2.THRESH_OTSU)[0]); yy, xx = np.mgrid[0:N, 0:N]; pu = ((np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]])-7.5)*p.get("puntos", 7))[yy % 4, xx % 4]; b = (a.astype(np.float32) > um+pu).astype(np.uint8)*255
    e0, e1 = p.get("escaneo", [0, 0]); q1 = G["cl"]((q-e0)/max(1e-3, e1-e0)) if e1 > e0 else 1; z0, z1 = p.get("zoom", [1, 1]); z = math.exp(math.log(z0)+(math.log(z1)-math.log(z0))*G["io"](q)); lado = U*(.78 if not V else .86)*z; c = lado/N; ox, oy = p.get("punto", [.5, .5]); cy = H*(.5 if not V else .46); x0, y0 = W/2-ox*lado if z > 1.02 or z0 != z1 else W/2-lado/2, cy-oy*lado if z > 1.02 or z0 != z1 else cy-lado/2
    f = np.full((H, W, 3), (12, 10, 10), np.uint8); fil = int(q1*N*N); r_, co = divmod(fil, N); v = b.copy(); v[r_+1:] = 0
    if r_ < N: v[r_, co:] = 0
    im = cv2.warpAffine(cv2.merge([v]*3), np.float32([[c, 0, x0+c/2-.5], [0, c, y0+c/2-.5]]), (W, H), flags=cv2.INTER_NEAREST); im = PE.grade(im, {"stops": [[0, "#0a0a0c"], [1, p.get("tono", "#f4efe6")]], "mix": 1}); f = cv2.max(f, im)
    if c > 5:      # se alcanza a ver la retícula
        for a_ in range(max(0, int(-x0/c)), min(N, int((W-x0)/c)+1)+1): cv2.line(f, (int(x0+a_*c), 0), (int(x0+a_*c), H), (38, 34, 32), 1)
        for a_ in range(max(0, int(-y0/c)), min(N, int((H-y0)/c)+1)+1): cv2.line(f, (0, int(y0+a_*c)), (W, int(y0+a_*c)), (38, 34, 32), 1)
    if p.get("cifras") and c > 26:
        al = G["cl"]((c-26)/14)
        for yy in range(max(0, int(-y0/c)), min(N, int((H-y0)/c)+1)):
            for xx in range(max(0, int(-x0/c)), min(N, int((W-x0)/c)+1)):
                on = v[yy, xx] > 0; r = G["T"](R, "1" if on else "0", 40, "#15120f" if on else "#8a8580", "mono"); PE.blit(f, r, x0+(xx+.5)*c, y0+(yy+.5)*c, al, c*.62/40)
    if q1 < 1:     # la cabeza lectora
        y = int(y0+(r_+.5)*c); x = int(x0+co*c); ac = G["hx"](G["mm"](R)["acento"]); o = np.zeros_like(f); cv2.line(o, (int(x0), y), (int(x0+lado), y), ac, max(2, int(U*.004)), cv2.LINE_AA); cv2.circle(o, (int(x0+(math.sin(g*2.1)*.5+.5)*lado), y), int(U*.012), (255, 255, 255), -1, cv2.LINE_AA); f = cv2.add(cv2.add(f, o), G["desenfoca"](o, U*.02))
    if X:
        a = [.5, .84] if V else p.get("texto", [.5, .5]); G["pila"](R, f, X, q, W*a[0], H*a[1], U, tam=p.get("tam", .12), acento=p.get("color"), maxw=W*(.86 if V else p.get("ancho", .3)))
    return f

def teletipo(R, s, i, k):
    """Diálogo en papel continuo: textos = ["TÚ: …", "ELIZA: …"]; p.en = cuadro en que empieza cada línea; lo que dice la máquina va en color. El papel sube un renglón por línea."""
    G = L(); W, H, U, V, g, n, q, M, X, p = G["base"](R, s, i); esc = p.get("neg", True); f = G["papel"](R, W, H, "#0b0b0d" if esc else "#efe9dc", .45, not esc); en = p.get("en") or [int(b*n*.8/len(X)) for b in range(len(X))]; px = U*(.08 if V else p.get("px", .08)); lh = px*1.55; act = max([b for b, a in enumerate(en) if g >= a] or [0]); mx = W*(.86 if V else .78); LN = []
    for b, l in enumerate(X):
        maq = l.startswith("ELIZA:"); cu, c = [], ""
        for w in l.split():
            if (len(c)+len(w)+1)*px*.6 > mx and c: cu.append(c); c = w
            else: c = (c+" "+w).strip()
        LN += [(t, b, maq, a) for a, t in enumerate(cu+[c])]
    up = sum(1 for t in LN if t[1] < act); un = sum(1 for t in LN if t[1] == act); e = G["expo"]((g-en[act]+1)/8); pos = up+(un-1)/2 if act == 0 else (lambda a, b: a+(b-a)*e)(sum(1 for t in LN if t[1] < act-1)+(sum(1 for t in LN if t[1] == act-1)-1)/2, up+(un-1)/2); y0 = H*(.44 if V else .5)-pos*lh; x = (W-mx)/2; cont = {}
    if not esc:
        for a in range(-1, int(H/lh)+2):
            y = int((a*lh+y0 % lh)); [cv2.circle(f, (int(xx), y), int(px*.17), (150, 160, 170), -1, cv2.LINE_AA) for xx in (W*.03, W*.97)]
    for a, (t, b, maq, _) in enumerate(LN):
        y = y0+a*lh
        if g < en[b] or y < -lh or y > H+lh: cont[b] = cont.get(b, 0)+len(t); continue
        v = t[:max(0, int((g-en[b])*p.get("vel", 1.6))-cont.get(b, 0))]; cont[b] = cont.get(b, 0)+len(t)
        if not v: continue
        cu = "█" if b == act and (len(v) < len(t) or g//7 % 2) and a == max(z for z, q_ in enumerate(LN) if q_[1] == b) else ""; col = G["mm"](R)["acento"] if maq else ("#f4efe6" if esc else "#1a1815"); G["pega"](f, G["T"](R, v+cu, px, col, "mono", brillo=.08 if esc else 0), x, y, 1 if b == act else .42, an="l")
    z = 1+.05*q; f = cv2.warpAffine(f, np.float32([[z, 0, W/2*(1-z)], [0, z, H/2*(1-z)]]), (W, H), borderMode=cv2.BORDER_REPLICATE)
    if esc: f[::3] = cv2.convertScaleAbs(f[::3], alpha=.86)
    return f
_som = {}
def sombra(f, g, lf, W, H, seed=0, R=None):
    """Sombra de base (gfx "mmo_sombra"): la parte baja de la imagen cae a oscuro con curva suave para que el subtítulo se lea sin sombra ni caja.
    a = cuánto oscurece (0–1), y0 = dónde empieza, y1 = dónde llega al máximo (fracción del alto)."""
    k = (W, H, g.get("a", .72), g.get("y0", .5), g.get("y1", .82))
    if k not in _som:
        t = np.clip((np.arange(H, dtype=np.float32)/H-k[3])/max(1e-3, k[4]-k[3]), 0, 1); m = 1-k[2]*t*t*(3-2*t); _som[k] = cv2.merge([np.repeat((m*255).astype(np.uint8)[:, None], W, 1)]*3)
    f[:] = cv2.multiply(f, _som[k], scale=1/255)
GFX = {"mmo_sombra": sombra}
SHOTS = {"mmo_lamina": lamina, "mmo_trama": trama, "mmo_teletipo": teletipo}
