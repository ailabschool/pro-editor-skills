"""comic-edit · loop cenital de un héroe de cómic (vertical 9:16). Usa ce_base.py.

Escena `ce_cenital`: una figura ORIGINAL (casco liso con visor en V y cresta; no copies personajes) dibujada con
trazo de tinta y rayado a pluma, vista desde arriba por una cámara que orbita 360° por ciclo y se aleja; su
«sombra» en el piso es un emblema propio (hexágono con rayo y picos); alrededor, dos palabras gigantes en un
muro cilíndrico que se deforman en arco y pasan de derecha a izquierda. Cada ciclo cambia la paleta por corte.

Mini-render 3D propio: esferas y cápsulas proyectadas (cv2.circle / cv2.line), piso por homografía y muro
de texto por trazado inverso de rayos a 1/4 de resolución + cv2.remap. Todo uint8.
"""
import os, sys, math, random
import numpy as np, cv2
PE = globals().get("PE")

def _base():
    if "ce_base" not in sys.modules:
        import importlib.util
        p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ce_base.py")
        sp = importlib.util.spec_from_file_location("ce_base", p)
        m = importlib.util.module_from_spec(sp); m.PE = PE
        sys.modules["ce_base"] = m; sp.loader.exec_module(m)
    return sys.modules["ce_base"]
B = _base()
_C = {}

PALETAS = {   # medidas del reel de referencia (fondo, figura, emblema, palabra 1, palabra 2)
    "comic": [
        {"fondo": "#000000", "figura": "#cf2a12", "emblema": "#dcdcdc", "texto1": "#e6e6e6", "texto2": "#d31107", "visor": "#f2f2f2", "tinta": "#000000", "acento": "#d31107"},
        {"fondo": "#d31107", "figura": "#1f63e6", "emblema": "#ffe3e1", "texto1": "#ffd9d6", "texto2": "#f58a84", "visor": "#f2f2f2", "tinta": "#000000", "acento": "#1f63e6"},
        {"fondo": "#2806de", "figura": "#f4f4f4", "emblema": "#dcd6ff", "texto1": "#d2ccff", "texto2": "#8f7dff", "visor": "#ffffff", "tinta": "#000000", "acento": "#f4f4f4"},
    ],
    "ailab": [   # negro/naranja · naranja/blanco · blanco/negro
        {"fondo": "#000000", "figura": "#ff7a1a", "emblema": "#e8e8e8", "texto1": "#f2f2f2", "texto2": "#ff7a1a", "visor": "#ffffff", "tinta": "#000000", "acento": "#ff7a1a"},
        {"fondo": "#ff7a1a", "figura": "#ffffff", "emblema": "#ffe9d6", "texto1": "#ffffff", "texto2": "#ffd2ad", "visor": "#111111", "tinta": "#000000", "acento": "#ffffff"},
        {"fondo": "#f4f1ea", "figura": "#151515", "emblema": "#ffb47a", "texto1": "#111111", "texto2": "#ff7a1a", "visor": "#ff7a1a", "tinta": "#000000", "acento": "#ff7a1a"},
    ],
}

def _ss(a, b, x):
    t = B.clamp((x - a) / (b - a))
    return t * t * (3 - 2 * t)

# ----------------------------------------------------------------------------- cámara
def _wr(W, H):
    """Ancho de referencia de trazos y rayados: el ancho en vertical; en apaisado o cuadrado, el de la focal (ver Cam)."""
    return W if PE is None or PE.fmt(W, H) == "v" else min(W, H * 9 / 16.0 * 1.3)

class Cam:
    def __init__(self, W, H, az, el, dist, tgt, foco, cx=.5, cy=.45):
        self.W, self.H = W, H
        a, e = math.radians(az), math.radians(el)
        self.C = np.array(tgt, np.float64) + dist * np.array([math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)])
        fw = np.array(tgt, np.float64) - self.C; fw /= np.linalg.norm(fw)
        rt = np.cross(fw, [0, 0, 1.0]); rt /= np.linalg.norm(rt)
        up = np.cross(rt, fw)
        self.fw, self.rt, self.up = fw, rt, up
        # apaisado o cuadrado: la focal se mide contra un 9:16 con el alto del cuadro (x1.3: el héroe llena el alto) y no
        # contra el ancho; así el héroe entra completo y el piso y el texto curvo se abren a los lados
        self.f = foco * _wr(W, H)
        self.ox, self.oy = cx * W, cy * H

    def p(self, P):
        """Punto(s) 3D -> (x, y, profundidad)."""
        d = np.asarray(P, np.float64) - self.C
        z = d @ self.fw
        z = np.maximum(z, 1e-3)
        return self.ox + self.f * (d @ self.rt) / z, self.oy - self.f * (d @ self.up) / z, z

def camara(u, s, W, H):
    """Cámara en la fase u (0..1) del ciclo: cerca y de frente al inicio, lejos y por detrás a la mitad."""
    c = s.get("camara", {})
    w = _ss(c.get("aleja", [.10, .42])[0], c.get("aleja", [.10, .42])[1], u) * (1 - _ss(c.get("regresa", [.80, .98])[0], c.get("regresa", [.80, .98])[1], u))
    d0, d1 = c.get("dist", [1.55, 3.5]); e0, e1 = c.get("elev", [58, 52]); z0, z1 = c.get("mira_z", [1.50, .80])
    az = c.get("az0", 35) + 360 * u * c.get("vueltas", -1)
    return Cam(W, H, az, e0 + (e1 - e0) * w, d0 + (d1 - d0) * w, (0, 0, z0 + (z1 - z0) * w), c.get("foco", 1.25),
               c.get("cx", .5) - .10 * (1 - w) * math.cos(2 * math.pi * u * 2.2), c.get("cy", .44) - .06 * (1 - w))

# ----------------------------------------------------------------------------- héroe original (casco + visor)
def esqueleto(fase, amp=1.0):
    """Lista de piezas [(tipo, a, b, radio, parte)] en metros. Figura mirando a +x, z hacia arriba. `fase` = ciclo de paso."""
    sw = math.sin(2 * math.pi * fase) * amp
    P = []
    # piernas (cápsulas cadera→rodilla→pie) con paso corto
    for lado in (-1, 1):
        k = sw * lado
        cad = (0.0, .115 * lado, .92); rod = (.16 * k, .13 * lado, .50); pie = (.24 * k - .04, .135 * lado, .07 + .05 * max(-k, 0))
        P += [("cap", cad, rod, .105, "pierna"), ("cap", rod, pie, .085, "pierna"), ("cap", pie, (pie[0] + .16, pie[1], .05), .07, "bota")]
    # torso en V: cadera, cintura, pecho, hombros
    P += [("esf", (0, 0, .95), None, .19, "torso"), ("cap", (0, 0, 1.02), (.02, 0, 1.32), .185, "torso"),
          ("cap", (.02, -.20, 1.38), (.02, .20, 1.38), .145, "torso")]
    for lado in (-1, 1):
        k = -sw * lado
        hom = (.02, .30 * lado, 1.38); cod = (.02 + .10 * k, .37 * lado, 1.10); man = (.10 + .20 * k, .36 * lado, .86)
        P += [("cap", hom, cod, .085, "brazo"), ("cap", cod, man, .072, "brazo"), ("esf", man, None, .085, "guante")]
    # cuello y casco (esfera algo alargada hacia atrás + cresta)
    P += [("cap", (.02, 0, 1.46), (.03, 0, 1.56), .09, "torso"),
          ("esf", (.03, 0, 1.76), None, .245, "casco"), ("esf", (-.03, 0, 1.78), None, .235, "casco")]
    return P

def _visor_pts(cab=(.03, 0, 1.76), r=.25):
    """Polígono 3D del visor en V sobre el frente del casco (diseño geométrico propio)."""
    pts = []
    def S(lon, lat, k=1.0):
        lo, la = math.radians(lon), math.radians(lat)
        return (cab[0] + r * k * math.cos(la) * math.cos(lo), cab[1] + r * k * math.cos(la) * math.sin(lo), cab[2] + r * k * math.sin(la))
    arriba = [S(lo, 10 + abs(lo) * .30) for lo in range(-70, 71, 14)]          # ranura en V: baja al centro
    abajo = [S(lo, -16 + abs(lo) * .30) for lo in range(70, -71, -14)]
    return arriba + abajo

def _cresta_pts(cab=(-.0, 0, 1.77), r=.25):
    return [(cab[0] + r * 1.02 * math.cos(math.radians(a)), 0.0, cab[2] + r * 1.02 * math.sin(math.radians(a))) for a in range(25, 176, 10)]

def dibuja_heroe(f, cam, pal, fase, tick, s):
    """Dibuja la figura con contorno de tinta por pieza, sombra propia rayada y visor. Devuelve la máscara de la figura."""
    H, W = f.shape[:2]
    tinta = B.hexc(pal["tinta"]); col = B.hexc(pal["figura"]); ac = B.hexc(pal.get("acento", pal["figura"]))
    piezas = []
    for tipo, a, b, r, parte in (s.get("piezas") or esqueleto(fase, s.get("paso_amp", .8))):   # `piezas`: pose propia (opcional)
        xa, ya, za = cam.p(a)
        if tipo == "esf":
            piezas.append((za, tipo, (xa, ya), None, r * cam.f / za, r * cam.f / za, parte))
        else:
            xb, yb, zb = cam.p(b)
            piezas.append(((za + zb) / 2, tipo, (xa, ya), (xb, yb), r * cam.f / za, r * cam.f / zb, parte))
    piezas.sort(key=lambda q: -q[0])                       # de lejos a cerca
    mask = np.zeros((H, W), np.uint8)
    gro = max(int(s.get("trazo", .0065) * _wr(W, H) * (2.6 / max(piezas[-1][0], 1.2)) ** .5), 3)
    def forma(img, q, extra, color):
        _, tipo, pa, pb, ra, rb, _ = q
        if tipo == "esf":
            cv2.circle(img, (int(pa[0]), int(pa[1])), int(ra + extra), color, -1, cv2.LINE_AA)
        else:
            # cápsula cónica: polígono envolvente de dos círculos
            cv2.circle(img, (int(pa[0]), int(pa[1])), int(ra + extra), color, -1, cv2.LINE_AA)
            cv2.circle(img, (int(pb[0]), int(pb[1])), int(rb + extra), color, -1, cv2.LINE_AA)
            dx, dy = pb[0] - pa[0], pb[1] - pa[1]; L = math.hypot(dx, dy) + 1e-6
            nx, ny = -dy / L, dx / L
            poly = np.array([[pa[0] + nx * (ra + extra), pa[1] + ny * (ra + extra)], [pb[0] + nx * (rb + extra), pb[1] + ny * (rb + extra)],
                             [pb[0] - nx * (rb + extra), pb[1] - ny * (rb + extra)], [pa[0] - nx * (ra + extra), pa[1] - ny * (ra + extra)]], np.int32)
            cv2.fillPoly(img, [poly], color, cv2.LINE_AA)
    for q in piezas:
        forma(f, q, gro, tinta)
        c = ac if q[6] in ("bota", "guante") and pal.get("botas") else col
        forma(f, q, 0, c)
        forma(mask, q, gro, 255)
    # sombra propia: la figura menos ella misma desplazada hacia la luz -> negro pleno + franja rayada
    lx, ly = s.get("luz", [-.55, -.83])
    esc = cam.f / piezas[-1][0]
    m1 = cv2.bitwise_and(mask, cv2.bitwise_not(B.desplaza(mask, int(lx * .10 * esc), int(ly * .10 * esc))))
    m2 = cv2.bitwise_and(mask, cv2.bitwise_not(B.desplaza(mask, int(lx * .21 * esc), int(ly * .21 * esc))))
    B.over_color(f, tinta, m1)
    ray = B.rayado(cv2.multiply(m2, .62), s.get("rayado_paso", 9) * _wr(W, H) / 1080, -38, fase=(tick * 3) % 9)
    B.over_color(f, tinta, cv2.bitwise_and(ray, cv2.bitwise_and(m2, cv2.bitwise_not(m1))))
    # visor y cresta: solo si el frente del casco mira a la cámara
    cab = np.array((.03, 0, 1.76))
    frente = np.array([1.0, 0, 0]) @ (cam.C - cab)
    vp = _visor_pts()
    xs, ys, zs = cam.p(np.array(vp))
    vis = [(np.array(v) - cab) @ (cam.C - cab) > 0 for v in vp]
    if frente > 0 and sum(vis) >= len(vp) * .55:
        poly = np.stack([xs, ys], 1).astype(np.int32)
        cv2.fillPoly(f, [poly], B.hexc(pal["visor"]), cv2.LINE_AA)
        cv2.polylines(f, [poly], True, tinta, gro, cv2.LINE_AA)
        vm = np.zeros((H, W), np.uint8); cv2.fillPoly(vm, [poly], 255)
        rv = B.rayado(np.full((H, W), 70, np.uint8), 7 * W / 1080, -38, fase=(tick * 2) % 7)
        B.over_color(f, tinta, cv2.bitwise_and(cv2.bitwise_and(rv, vm), B.desplaza(vm, int(-lx * .05 * esc), int(-ly * .05 * esc)) ^ vm))
    cp = _cresta_pts()
    xs, ys, zs = cam.p(np.array(cp))
    seg = [(int(x), int(y)) for (x, y, v) in zip(xs, ys, cp) if (np.array(v) - cab) @ (cam.C - cab) > -.01]
    if len(seg) > 2:
        cv2.polylines(f, [np.array(seg, np.int32)], False, tinta, max(gro - 1, 2), cv2.LINE_AA)
    # costuras del casco y del pecho (líneas de construcción: dan el dibujo a pluma)
    for zc, rr in ((1.70, .243), (1.86, .215)):
        ring = [(cab[0] + rr * math.cos(math.radians(a)), rr * math.sin(math.radians(a)), zc) for a in range(0, 361, 12)]
        xs, ys, _ = cam.p(np.array(ring))
        pts = [(int(x), int(y)) if (np.array(v) - cab) @ (cam.C - cab) > .02 and abs(math.atan2(v[1], v[0] - cab[0])) > 1.25 else None for x, y, v in zip(xs, ys, ring)]
        run = []
        for pt in pts + [None]:
            if pt is None:
                if len(run) > 1:
                    cv2.polylines(f, [np.array(run, np.int32)], False, tinta, max(gro // 2, 2), cv2.LINE_AA)
                run = []
            else:
                run.append(pt)
    return mask

# ----------------------------------------------------------------------------- piso con emblema y muro de texto
def _piso_tex(pal, s, tick):
    key = ("piso", pal["emblema"], s.get("emblema_tam", 1.0))
    if key not in _C:
        T = 1024
        # en el piso el emblema va MACIZO y con picos largos: hexágono lleno, rayo calado y 6 puntas de estallido
        m = np.zeros((T, T), np.uint8)
        c, Rr = T / 2, T * .17
        hx, hi, ry = B.emblema_pts()
        P = lambda pts, kk=1.0: np.array([[c + x * Rr * kk, c + y * Rr * kk] for x, y in pts], np.int32)
        for j in range(6):
            a_ = math.radians(60 * j - 60)
            L = 2.35 if j % 2 == 0 else 1.9
            tri = [(.80 * math.cos(a_ - .34), .80 * math.sin(a_ - .34)), (L * math.cos(a_ + .10), L * math.sin(a_ + .10)), (.80 * math.cos(a_ + .34), .80 * math.sin(a_ + .34))]
            cv2.fillPoly(m, [P(tri)], 255, cv2.LINE_AA)
        cv2.fillPoly(m, [P(hx)], 255, cv2.LINE_AA)
        cv2.fillPoly(m, [P(ry, .80)], 0, cv2.LINE_AA)
        _C[key] = cv2.GaussianBlur(m, (0, 0), 1.0)
    return _C[key]

def dibuja_piso(f, cam, pal, s, tick, fase):
    H, W = f.shape[:2]
    S = s.get("piso_lado", 3.0)
    em = _piso_tex(pal, s, tick)
    T = em.shape[0]
    # sombra arrojada de la figura dentro del emblema (mancha del color del fondo)
    em = em.copy()
    k = T / (2 * S)
    cv2.ellipse(em, (int(T / 2 + .45 * k), int(T / 2 - .2 * k)), (int(.62 * k), int(.26 * k)), -25, 0, 360, 0, -1, cv2.LINE_AA)
    rot = math.radians(s.get("emblema_giro", 20))
    cs, sn = math.cos(rot), math.sin(rot)
    esq = [(-S, S), (S, S), (S, -S), (-S, -S)]              # textura (0,0)=(-S,+S): x a la derecha, y hacia abajo
    w3 = np.array([[x * cs - y * sn, x * sn + y * cs, 0.0] for x, y in esq])
    xs, ys, zs = cam.p(w3)
    if zs.min() < .05:
        return np.zeros((H, W), np.uint8)
    M = cv2.getPerspectiveTransform(np.float32([[0, 0], [T, 0], [T, T], [0, T]]), np.stack([xs, ys], 1).astype(np.float32))
    E = cv2.warpPerspective(em, M, (W, H), flags=cv2.INTER_LINEAR)
    # rayado a pluma que muerde los bordes del emblema + tinta gastada (cambia a 12 fps)
    sm = cv2.GaussianBlur(cv2.resize(E, (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), 7)
    tono = cv2.subtract(np.full((H, W), 205, np.uint8), cv2.resize(sm, (W, H)))
    ray = B.rayado(cv2.multiply(tono, 1.25), s.get("rayado_paso", 9) * _wr(W, H) / 1080, -38, fase=(tick * 2) % 9)
    E = cv2.bitwise_and(E, cv2.bitwise_not(ray))
    tx = B.tinta_textura(W, H, 3 + tick % 2, .16)
    E = cv2.multiply(E, tx, scale=1 / 255.0)
    B.over_color(f, B.hexc(pal["emblema"]), E)
    return E

def _muro_tex(s, pal):
    """Textura 360° del muro: dos palabras en lados opuestos (BGR + alfa)."""
    t1, t2 = s.get("palabras", ["INTELIGENCIA", "ARTIFICIAL"])
    key = ("muro", t1, t2, pal["texto1"], pal["texto2"], s.get("fnt", "Anton"), s.get("arco", 150))
    if key not in _C:
        TW, TH = 4096, 420
        bgr = np.zeros((TH, TW, 3), np.uint8); a = np.zeros((TH, TW), np.uint8)
        span = int(TW * s.get("arco", 150) / 360)
        for n, (t, c) in enumerate(((t1, pal["texto1"]), (t2, pal["texto2"]))):
            m = B.texto_mask(t, 500, s.get("fnt", "Anton"), .0)
            m = cv2.resize(m, (span, TH - 20), interpolation=cv2.INTER_AREA)
            xc = TW // 4 + n * TW // 2                         # centros a 90° y 270° de la costura
            x0 = xc - span // 2
            a[10:TH - 10, x0:x0 + span] = m
            bgr[:, x0 - 4:x0 + span + 4] = B.hexc(c)
        _C[key] = (bgr, a)
    return _C[key]

def dibuja_muro(f, cam, pal, s, tick):
    """Texto en un muro cilíndrico (cara interior lejana) por trazado inverso de rayos a 1/4 de resolución."""
    H, W = f.shape[:2]
    Rm = s.get("muro_radio", 2.35); zb, zt = s.get("muro_z", [.30, 1.75])
    q = 4
    w, h = W // q, H // q
    xx, yy = np.meshgrid((np.arange(w, dtype=np.float32) + .5) * q, (np.arange(h, dtype=np.float32) + .5) * q)
    dx = (xx - cam.ox) / cam.f; dy = -(yy - cam.oy) / cam.f
    D = dx[..., None] * cam.rt.astype(np.float32) + dy[..., None] * cam.up.astype(np.float32) + cam.fw.astype(np.float32)
    Cx, Cy, Cz = [np.float32(v) for v in cam.C]
    a = D[..., 0] ** 2 + D[..., 1] ** 2
    b = 2 * (Cx * D[..., 0] + Cy * D[..., 1])
    c = Cx * Cx + Cy * Cy - Rm * Rm
    disc = np.maximum(b * b - 4 * a * c, 0)
    t = (-b + np.sqrt(disc)) / (2 * a + 1e-9)                 # intersección lejana
    px, py, pz = Cx + D[..., 0] * t, Cy + D[..., 1] * t, Cz + D[..., 2] * t
    bgr, al = _muro_tex(s, pal)
    TH, TW = al.shape
    ang = np.arctan2(py, px) + math.radians(s.get("muro_giro", 90))
    u = (ang / (2 * math.pi)) % 1.0
    mapx = (1 - u) * TW                                       # se lee de izquierda a derecha visto desde dentro
    mapy = (zt - pz) / (zt - zb) * TH
    mapy[(disc <= 0) | (t <= 0)] = -10
    cost = np.zeros(u.shape, np.uint8)                        # costura del muro (u salta de 1 a 0): no se interpola a través de ella
    cost[:, 1:][np.abs(np.diff(u, axis=1)) > .5] = 255
    cost[1:, :][np.abs(np.diff(u, axis=0)) > .5] = 255
    mapy[cv2.dilate(cost, np.ones((3, 3), np.uint8)) > 0] = -10
    mapx = cv2.resize(mapx.astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR)
    mapy = cv2.resize(mapy.astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR)
    A = cv2.remap(al, mapx, mapy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    Cc = cv2.remap(bgr, mapx, mapy, cv2.INTER_NEAREST, borderMode=cv2.BORDER_REPLICATE)
    # tinta gastada + rayado fino en la base de las letras
    tx = B.tinta_textura(W, H, 6 + tick % 2, .22)
    A = cv2.multiply(A, tx, scale=1 / 255.0)
    ray = B.rayado(np.full((H, W), 60, np.uint8), 6 * W / 1080, -38, fase=(tick * 2) % 6)
    A = cv2.bitwise_and(A, cv2.bitwise_not(cv2.bitwise_and(ray, cv2.threshold(tx, 236, 255, cv2.THRESH_BINARY_INV)[1])))
    B.over(f, Cc, A)

def ce_cenital(R, s, i, k):
    """Loop cenital. Claves: ciclo (cuadros por vuelta, 100 a 30 fps), paletas ('comic' | 'ailab' | lista de dicts),
    palabras [a, b], fnt, camara {dist, elev, mira_z, az0, aleja, regresa, foco}, textura_fps (12), arrugas (0–1), pasos (por ciclo)."""
    W, H = R.W, R.H
    ciclo = s.get("ciclo", 100)
    pals = s.get("paletas", "comic")
    pals = PALETAS[pals] if isinstance(pals, str) else pals
    pal = pals[(i // ciclo) % len(pals)]
    u = (i % ciclo) / ciclo
    tick = int(i / R.fps * s.get("textura_fps", 12))
    f = np.full((H, W, 3), B.hexc(pal["fondo"]), np.uint8)
    cam = camara(u, s, W, H)
    dibuja_piso(f, cam, pal, s, tick, u)
    dibuja_muro(f, cam, pal, s, tick)
    dibuja_heroe(f, cam, pal, u * s.get("pasos", 2), tick, s)
    arr = s.get("arrugas", .8)
    if arr > 0:
        key = ("arr", W, H, arr)
        if key not in _C:
            _C[key] = B.papel(W, H, "#ffffff", 11, fibra=.06, arrugas=arr)
        f = cv2.multiply(f, _C[key], scale=1 / 255.0)
    return f

SHOTS = {"ce_cenital": ce_cenital}
GFX, TRANS, POST = {}, {}, {}
