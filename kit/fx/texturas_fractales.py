"""Biblioteca de texturas fractales (relleno de máscara estilo reel DdRkI5hMu64).

API:
    ESTILOS                      -> lista en el orden del ciclo del original (1 cuadro c/u a 23.976 fps)
    textura(nombre, t=0.0, size=1024) -> BGR uint8 (size x size), cacheada en disco
    ciclo(i, offset=0)           -> nombre del estilo del cuadro i del ciclo
Plugin:
    GFX["textura_demo"]  {"type":"textura_demo","estilo":"cian"|"ciclo","x":0.5,"y":0.5,"size":0.6,
                          "anim":true,"offset":0, "mask":"circle"|"square"}
Todo procedural (numpy + OpenCV). t en segundos: rotación/zoom lentos.
"""
import os, hashlib
import numpy as np, cv2

PE = globals().get("PE")

# Orden medido cuadro a cuadro en el original (iris f4.., silueta f19.., manos f57..): periodo 9, 1 cuadro cada uno.
ESTILOS = ["mandala", "marfil", "cobre", "abismo", "cian", "oro", "lavanda", "espiral", "rosa"]
EXTRA = ["remolino"]            # azul/teal oscuro: no aparece en el ciclo medido, se deja como variante
TODOS = ESTILOS + EXTRA
VERSION = "v5"
CACHE = os.environ.get("TEXTURAS_CACHE",
                       os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".cache", "texturas"))


# ---------------------------------------------------------------- utilidades
def _grid(n, t=0.0, rot=0.05, zoom=0.03, z0=1.0):
    a = (np.arange(n, dtype=np.float32) + 0.5) / n * 2 - 1
    u, v = np.meshgrid(a, a)
    ang = rot * t
    s = z0 * (1.0 + zoom * np.sin(t * 0.35)) / (1.0 + 0.02 * t * zoom * 10)
    c, si = np.cos(ang), np.sin(ang)
    return (c * u - si * v) * s, (si * u + c * v) * s


def _polar(u, v):
    return np.sqrt(u * u + v * v), np.arctan2(v, u)


def _kaleido(u, v, n, phase=0.0):
    """Pliegue caleidoscópico con espejo: n sectores (simetría D_n)."""
    r, th = _polar(u, v)
    sec = 2 * np.pi / n
    th = np.mod(th + phase, sec)
    th = np.minimum(th, sec - th)
    return r * np.cos(th), r * np.sin(th)


def _pal(x, stops):
    """x en [0,1] -> BGR float (0..1). stops = [(pos, '#rrggbb'), ...]"""
    x = np.clip(x, 0, 1)
    pos = np.array([p for p, _ in stops], np.float32)
    cols = np.array([[int(h[5:7], 16), int(h[3:5], 16), int(h[1:3], 16)] for _, h in stops], np.float32) / 255
    out = np.empty(x.shape + (3,), np.float32)
    for ch in range(3):
        out[..., ch] = np.interp(x, pos, cols[:, ch])
    return out


def _relief(h, strength=6.0, light=(-0.5, -0.6, 0.62), shin=30.0):
    """Normales del campo de altura h -> (difusa, especular)."""
    gy, gx = np.gradient(h.astype(np.float32))
    nx, ny, nz = -gx * strength, -gy * strength, np.ones_like(h)
    inv = 1.0 / np.sqrt(nx * nx + ny * ny + nz * nz)
    nx, ny, nz = nx * inv, ny * inv, nz * inv
    L = np.array(light, np.float32); L /= np.linalg.norm(L)
    dif = np.clip(nx * L[0] + ny * L[1] + nz * L[2], 0, 1)
    Hh = L + np.array([0, 0, 1], np.float32); Hh /= np.linalg.norm(Hh)
    spe = np.clip(nx * Hh[0] + ny * Hh[1] + nz * Hh[2], 0, 1) ** shin
    return dif, spe


def _escape(z, c, iters, bail=256.0, want_angle=False):
    """Iteración z^2+c vectorizada. Devuelve mu suave (nan = interior) y min|z| (orbit trap)."""
    z = z.astype(np.complex64); c = np.broadcast_to(c, z.shape).astype(np.complex64)
    mu = np.full(z.shape, np.nan, np.float32)
    ang = np.zeros(z.shape, np.float32); angf = ang.ravel()
    trap = np.full(z.shape, 1e9, np.float32)
    idx = np.arange(z.size)
    zf, cf = z.ravel().copy(), c.ravel().copy()
    muf, trf = mu.ravel(), trap.ravel()
    for k in range(iters):
        zf = zf * zf + cf
        a = np.abs(zf)
        trf[idx] = np.minimum(trf[idx], a)
        out = a > bail
        if out.any():
            ao = a[out]
            muf[idx[out]] = k + 1 - np.log2(np.log(ao))
            angf[idx[out]] = np.angle(zf[out])
            keep = ~out
            zf, cf, idx = zf[keep], cf[keep], idx[keep]
            if idx.size == 0:
                break
    if want_angle:
        return mu, trap, ang
    return mu, trap


def _lightning(n, seeds, seed=0, steps=60, step=0.018, jitter=0.55, branch=0.09, width=2.0, val=1.0):
    """Relámpagos ramificados (caminata aleatoria con ramas). seeds = [(x,y,ang)] en [0,1]."""
    S = 2; N = n * S
    img = np.zeros((N, N), np.float32)
    rng = np.random.default_rng(seed)
    stack = [(x * N, y * N, a, width * S, steps) for x, y, a in seeds]
    while stack:
        x, y, a, w, st = stack.pop()
        for _ in range(st):
            a += rng.normal(0, jitter)
            nx, ny = x + np.cos(a) * step * N, y + np.sin(a) * step * N
            cv2.line(img, (int(x), int(y)), (int(nx), int(ny)), val, max(1, int(round(w))), cv2.LINE_AA)
            x, y = nx, ny
            if rng.random() < branch and w > 0.6:
                stack.append((x, y, a + rng.choice([-1, 1]) * rng.uniform(0.5, 1.1), w * 0.6, int(st * 0.5)))
            w *= 0.985
    return cv2.resize(img, (n, n), interpolation=cv2.INTER_AREA)


def _fold_sample(src, ku, kv, scale=1.0):
    """Muestrea src (n x n, coords [-1,1]) en coordenadas plegadas (caleidoscopio)."""
    n = src.shape[0]
    mx = ((ku / scale) * 0.5 + 0.5) * n
    my = ((kv / scale) * 0.5 + 0.5) * n
    return cv2.remap(src, mx.astype(np.float32), my.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def _kaliset(u, v, c, iters=14):
    """Fractal de pliegues p=|p|/|p|^2 - c: filamentos tipo relámpago (suma de huellas)."""
    x, y = u.copy(), v.copy()
    acc = np.zeros_like(u); mn = np.full_like(u, 1e9)
    for _ in range(iters):
        x, y = np.abs(x), np.abs(y)
        d = x * x + y * y + 1e-6
        x, y = x / d - c[0], y / d - c[1]
        m = np.abs(x * x + y * y)
        acc += np.exp(-m * 3.0)
        mn = np.minimum(mn, np.abs(x) * np.abs(y))
    return acc, mn


def _noise(n, scale, seed=0, octaves=4):
    rng = np.random.default_rng(seed)
    out = np.zeros((n, n), np.float32); amp = 1.0; tot = 0
    for o in range(octaves):
        k = max(2, int(scale * 2 ** o))
        g = rng.random((k, k)).astype(np.float32)
        out += cv2.resize(g, (n, n), interpolation=cv2.INTER_CUBIC) * amp
        tot += amp; amp *= 0.5
    return out / tot


def _u8(img):
    return np.clip(img * 255 + 0.5, 0, 255).astype(np.uint8)


def _vignette(n, inner=0.2, outer=1.4, lo=0.55):
    u, v = _grid(n)
    r = np.sqrt(u * u + v * v)
    return np.clip(1 - (r - inner) / (outer - inner) * (1 - lo), lo, 1)[..., None]


# ---------------------------------------------------------------- estilos
def _mandala(n, t):
    """Mandala rojo-oro: 8 radios dorados ornamentados con eje vertical, relámpagos blancos ramificados (D8) sobre granate."""
    u, v = _grid(n, t, rot=0.04)
    r, th = _polar(u, v)
    nz = _noise(n, 3, 11)
    base = _pal(0.3 + 0.35 * np.clip(r, 0, 1.2) + 0.3 * nz,
                [(0, "#2a0a08"), (0.35, "#5e1712"), (0.6, "#7e2a20"), (0.85, "#8e4a3e"), (1, "#6a4038")])
    # relámpagos: se dibujan en un sector y se pliegan con simetría D8
    src = _lightning(n, [(0.5, 0.5, a) for a in (-0.2, 0.25)], seed=7, steps=60, step=0.013,
                     jitter=0.45, branch=0.07, width=2.4)
    ku, kv = _kaleido(u, v, 8)
    fil = np.clip(_fold_sample(src, ku, kv, 1.0) * 1.6, 0, 1)
    glow = cv2.GaussianBlur(fil, (0, 0), 2.5)
    sec = np.pi / 4
    d = np.abs(np.mod(th + sec / 2, sec) - sec / 2) * r
    orn = 0.5 + 0.5 * np.cos(r * 70.0)
    w = 0.020 + 0.012 * orn
    spoke = np.clip((w - d) / 0.004, 0, 1) * (r > 0.03)
    inner = np.clip((w * 0.45 - d) / 0.003, 0, 1)
    edge = np.clip(1 - np.abs(d - w) / 0.003, 0, 1) * (r > 0.03)
    gold = _pal(0.5 + 0.5 * np.sin(r * 55), [(0, "#6b5a2c"), (0.5, "#a08a4c"), (1, "#d6c48c")])
    out = base * (1 - spoke[..., None]) + gold * spoke[..., None]
    out = out * (1 - 0.5 * inner[..., None]) + inner[..., None] * np.array([0.25, 0.45, 0.55], np.float32)
    out = out * (1 - fil[..., None]) + fil[..., None] * np.array([0.93, 0.95, 1.0], np.float32)
    out = out + glow[..., None] * np.array([0.35, 0.35, 0.45], np.float32) + edge[..., None] * 0.6
    ring = sum(np.clip(1 - np.abs(r - rr) / 0.004, 0, 1) for rr in (0.05, 0.085, 0.12))
    out = out + ring[..., None] * np.array([0.45, 0.75, 0.85], np.float32)
    return out


def _marfil(n, t):
    """Filamentos de luz marfil con círculos sobre fondo gris-pardo oscuro (rayos + anillos + chispas)."""
    u, v = _grid(n, t, rot=0.03)
    r, th = _polar(u, v)
    nz = _noise(n, 4, 21)
    base = _pal(0.25 + 0.5 * nz + 0.2 * (1 - r), [(0, "#1d1a17"), (0.5, "#3b352d"), (1, "#6d6253")])
    out = base.copy()
    S = 2; N = n * S
    lay = np.zeros((N, N), np.float32)
    rng = np.random.default_rng(5)
    cx, cy = N * 0.45, N * 0.55
    # rayos finos desde un foco
    for k in range(70):
        a = rng.uniform(0, 2 * np.pi); L = rng.uniform(0.3, 1.2) * N
        p2 = (int(cx + np.cos(a) * L), int(cy + np.sin(a) * L))
        cv2.line(lay, (int(cx), int(cy)), p2, float(rng.uniform(0.25, 0.8)), 1, cv2.LINE_AA)
    # círculos y arcos (familias concéntricas tipo "órbitas")
    for k in range(26):
        c = (int(rng.uniform(0.1, 0.9) * N), int(rng.uniform(0.1, 0.95) * N))
        rad = int(rng.uniform(0.02, 0.22) * N)
        cv2.circle(lay, c, rad, float(rng.uniform(0.3, 0.9)), S, cv2.LINE_AA)
        if rng.random() < 0.6:
            cv2.circle(lay, c, int(rad * 0.55), float(rng.uniform(0.2, 0.7)), 1, cv2.LINE_AA)
            for j in range(8):
                a = j * np.pi / 4
                cv2.line(lay, c, (int(c[0] + np.cos(a) * rad), int(c[1] + np.sin(a) * rad)), 0.5, 1, cv2.LINE_AA)
    for k in range(10):   # grandes arcos
        c = (int(rng.uniform(-0.3, 1.3) * N), int(rng.uniform(-0.3, 1.3) * N))
        cv2.ellipse(lay, c, (int(rng.uniform(0.3, 0.9) * N),) * 2, 0, rng.uniform(0, 360), rng.uniform(0, 360) + 90,
                    float(rng.uniform(0.3, 0.7)), 1, cv2.LINE_AA)
    lay = cv2.resize(lay, (n, n), interpolation=cv2.INTER_AREA)
    if t:
        M = cv2.getRotationMatrix2D((n / 2, n / 2), np.degrees(0.03 * t), 1 + 0.01 * np.sin(t * 0.35))
        lay = cv2.warpAffine(lay, M, (n, n))
    # filamentos fractales tenues (kaliset) para el polvo luminoso
    acc, mn = _kaliset(u * 1.3 + 0.2, v * 1.3, (0.65, 0.58), 14)
    dust = np.clip(np.exp(-mn * 400.0), 0, 1) * 0.6
    sp = (rng.random((n, n)) > 0.9985).astype(np.float32)
    sp = cv2.GaussianBlur(sp, (0, 0), 1.2) * 6
    light = np.clip(lay * 1.6 + dust + sp, 0, 1.5)
    glow = cv2.GaussianBlur(light, (0, 0), 6) * 0.8
    col = np.array([0.80, 0.93, 1.0], np.float32)
    out = out + (light + glow)[..., None] * col
    return out


def _cobre(n, t):
    """String art cobre: túnel de cuadrados torcidos al centro + abanicos de hilos (envolventes curvas) sobre café rosado."""
    S = 2; N = n * S
    u, v = _grid(n, t)
    r, _ = _polar(u, v)
    nz = _noise(n, 3, 13)
    base = _pal(0.25 + 0.5 * np.clip(r, 0, 1) + 0.25 * nz, [(0, "#1e0c08"), (0.35, "#4a2218"), (0.7, "#8a4a38"), (1, "#b47058")])
    base *= np.clip(0.15 + r * 2.0, 0, 1)[..., None]
    lay = np.zeros((N, N), np.float32)
    ang0 = 0.05 * t
    cx = cy = N / 2
    for k in range(34):
        s = N * 0.03 * (1.09 ** k)
        a = ang0 + k * 0.07
        pts = np.array([[cx + s * np.cos(a + j * 2 * np.pi / 3), cy + s * np.sin(a + j * 2 * np.pi / 3)] for j in range(3)])
        cv2.polylines(lay, [pts.astype(np.int32)], True, 0.25, S, cv2.LINE_AA)
    rng = np.random.default_rng(4)
    for fam in range(7):
        # abanico: hilos entre dos segmentos que se cruzan -> envolvente parabólica
        c0 = rng.uniform(0.15, 0.85, 2) * N
        a1, a2 = rng.uniform(0, 2 * np.pi), 0
        a2 = a1 + rng.uniform(0.7, 1.6)
        L = rng.uniform(0.5, 0.9) * N
        m = 46
        for i in range(m):
            f = i / (m - 1)
            p = c0 + np.array([np.cos(a1), np.sin(a1)]) * L * f
            q = c0 + np.array([np.cos(a2), np.sin(a2)]) * L * (1 - f)
            cv2.line(lay, tuple(p.astype(int)), tuple(q.astype(int)), 0.6, S, cv2.LINE_AA)
    lay = cv2.resize(lay, (n, n), interpolation=cv2.INTER_AREA)
    lay = cv2.GaussianBlur(lay, (0, 0), 0.6)
    lay = np.clip(lay * 1.8, 0, 1.3)
    col = _pal(np.clip(0.5 + 0.5 * v, 0, 1), [(0, "#ffe2c0"), (0.5, "#ffbe96"), (1, "#f0947a")])
    shade = cv2.GaussianBlur(lay, (0, 0), 18)
    out = base * (0.55 + 1.6 * shade[..., None]) + lay[..., None] * col * 0.9
    return out


def _abismo(n, t):
    """Mandelbrot en el borde del bulbo de periodo 2 con descomposición binaria (escamas en abanico, relieve):
    disco azul marino abajo, escamas magenta/naranja, brillo cian."""
    u, v = _grid(n, t, rot=0.02, zoom=0.04)
    zc = complex(-1.0, 0.25)
    w = 0.17
    c = (zc + u * w - 1j * (v * w) + 0.08j).astype(np.complex64)
    mu, trap, ang = _escape(np.zeros_like(c), c, 260, 1e6, want_angle=True)
    inside = np.isnan(mu)
    m = np.where(inside, 0, mu)
    lm = np.log1p(m)
    # escamas: bandas de potencial x sectores del ángulo externo (descomposición binaria suavizada)
    band = np.mod(m * 2.0, 1.0)
    sect = 0.5 + 0.5 * np.cos(ang * 4.0)
    bump = np.sin(np.pi * band) * (0.35 + 0.65 * sect)
    h = cv2.GaussianBlur((bump * 0.6 + lm * 0.4).astype(np.float32), (0, 0), 0.7)
    dif, spe = _relief(h, strength=22, shin=16)
    x = np.mod(lm * 0.9 + 0.15 * sect, 1.0)
    col = _pal(x, [(0, "#3a1650"), (0.3, "#9a2c5c"), (0.55, "#d85a6a"), (0.72, "#f2a46e"), (0.88, "#b0386a"), (1, "#3a1650")])
    gap = np.clip(bump * 1.6, 0, 1)
    out = col * (0.25 + 0.95 * dif[..., None]) * (0.35 + 0.65 * gap[..., None]) + spe[..., None] * np.array([0.5, 0.75, 1.0], np.float32) * 0.6
    tr = np.clip(trap, 0, 1)
    pat = 0.5 + 0.5 * np.cos(tr * 60)
    inn = _pal(tr * 1.6, [(0, "#4a2a70"), (0.35, "#1c1640"), (1, "#0b0b1e")]) * (0.8 + 0.3 * pat[..., None])
    out = np.where(inside[..., None], inn, out)
    r, _ = _polar(u * 0.8, v - 1.05)
    cy = np.clip(1 - r / 0.75, 0, 1) ** 2 * (~inside)
    out = out * (1 - 0.6 * cy[..., None]) + cy[..., None] * np.array([0.95, 0.88, 0.40], np.float32)
    return out


def _cian(n, t):
    """Julia c=-0.8+0.156i: cian satinado con remolinos negros (relieve + especular)."""
    u, v = _grid(n, t, rot=0.03, zoom=0.04)
    z = (u * 0.62 + 0.02 + 1j * (v * 0.62)).astype(np.complex64)
    c = np.complex64(complex(-0.8, 0.156))
    mu, trap = _escape(z, c, 220, 1e3)
    inside = np.isnan(mu)
    m = np.where(inside, 220, mu)
    lm = np.log1p(m)
    h = cv2.GaussianBlur(lm.astype(np.float32), (0, 0), 2.4)
    dif, spe = _relief(h, strength=26, shin=10)
    x = np.clip((lm - 1.0) / 4.2, 0, 1) ** 1.3
    col = _pal(x, [(0, "#3ae6ff"), (0.3, "#22cbea"), (0.55, "#0e8ea6"), (0.78, "#06404c"), (1, "#010608")])
    out = col * (0.6 + 0.55 * dif[..., None]) + spe[..., None] * np.array([0.8, 1.0, 1.0], np.float32) * 0.45
    return out


def _oro(n, t):
    """Oro metálico: anillos concéntricos con filigrana fina abajo + escamas onduladas arriba; relieve especular."""
    u, v = _grid(n, t, rot=0.04)
    yo = 0.3
    r, th = _polar(u, v - yo)
    nz = _noise(n, 8, 31); nz2 = _noise(n, 40, 32, 2)
    rings = np.sin(r * 55 + 0.8 * np.sin(th * 3) + 2 * nz)
    filig = np.sin(r * 300 + 14 * np.sin(th * 30 + r * 20)) * np.sin(th * 90 + r * 80)
    ringz = np.tanh(rings * 3) * 0.8 + 0.35 * filig * (np.abs(rings) < 0.6) + 0.3 * nz2
    a = u * 14 + 2.2 * np.sin(v * 4 + 0.5 * t) + 3 * nz
    b = v * 11 + 1.6 * np.sin(u * 3.5) + 2 * nz
    scales = np.tanh((np.abs(np.sin(a)) * np.abs(np.sin(b)) - 0.15) * 6)
    wgt = np.clip((r - 0.62) / 0.25, 0, 1)
    h = (1 - wgt) * ringz + wgt * scales
    h = cv2.GaussianBlur(h.astype(np.float32), (0, 0), 1.1)
    dif, spe = _relief(h, strength=10, shin=16)
    x = np.clip(0.1 + 0.95 * dif, 0, 1)
    col = _pal(x, [(0, "#140d04"), (0.3, "#3e2c0c"), (0.55, "#8c6a22"), (0.8, "#d2ac56"), (1, "#fbeab0")])
    out = col + spe[..., None] * np.array([0.55, 0.85, 1.0], np.float32) * 0.8
    return out


def _lavanda(n, t):
    """Flor/engrane lavanda: 8 pétalos blancos con filigrana, anillo dentado, centro violeta ondulado."""
    u, v = _grid(n, t, rot=0.05)
    yo = 0.25
    r, th = _polar(u, v - yo)
    k = 8
    ph = np.mod(th + np.pi / k, 2 * np.pi / k) - np.pi / k     # -pi/k..pi/k
    # pétalo: borde blanco brillante; interior lila oscuro
    pet_w = 0.55 * np.pi / k * np.clip((r - 0.32) / 0.6, 0.2, 1.4)
    edge = np.abs(np.abs(ph) - pet_w)
    pet_in = (np.abs(ph) < pet_w) & (r > 0.36)
    base = _pal(np.clip(r * 0.7, 0, 1), [(0, "#a79acb"), (0.5, "#d9d2f0"), (1, "#f0ecfb")])
    inner = _pal(np.clip((r - 0.36) * 1.2, 0, 1), [(0, "#3b3366"), (0.6, "#5e5592"), (1, "#8a83b8")])
    out = np.where(pet_in[..., None], inner, base)
    out = out + np.clip(1 - edge * r / 0.012, 0, 1)[..., None] * 0.9
    # filigrana: kaliset suave en los fondos claros
    ku, kv = _kaleido(u, v - yo, k)
    acc, mn = _kaliset(ku * 1.8, kv * 1.8, (0.7, 0.62), 12)
    fil = np.clip(np.exp(-mn * 300), 0, 1)
    out = out - (fil * 0.35 * (~pet_in))[..., None] * np.array([0.25, 0.35, 0.2], np.float32)
    # anillo dentado (engrane) y bandas finas
    gear = (r > 0.22) & (r < 0.36)
    teeth = (np.cos(th * 120) > 0.2) & (r > 0.30) & (r < 0.345)
    bands = 0.5 + 0.5 * np.cos(r * 300)
    ringc = _pal(bands, [(0, "#4c4580"), (1, "#c8c0ee")])
    out = np.where(gear[..., None], ringc, out)
    out = np.where(teeth[..., None], np.array([0.98, 0.96, 0.96], np.float32), out)
    # centro violeta con borde ondulado
    rw = 0.18 + 0.012 * np.sin(th * 14)
    cen = r < rw
    cc = _pal(r / 0.2, [(0, "#2a2050"), (0.7, "#4a3a7c"), (1, "#9a68c8")])
    out = np.where(cen[..., None], cc, out)
    out = out + np.clip(1 - np.abs(r - rw) / 0.006, 0, 1)[..., None] * np.array([0.9, 0.55, 0.8], np.float32)
    return out


def _espiral(n, t):
    """Espiral rosa-roja con centro verde: malla moiré de líneas finas en espiral logarítmica."""
    u, v = _grid(n, t, rot=0.15)
    xo, yo = -0.1, 0.35
    r, th = _polar(u - xo, v - yo)
    lr = np.log(r + 1e-3)
    arm = np.mod((th - 1.6 * lr) / (2 * np.pi), 1.0)
    hatch1 = 0.5 + 0.5 * np.cos((th * 60 - lr * 30))
    hatch2 = 0.5 + 0.5 * np.cos((th * 45 + lr * 110))
    mesh = (hatch1 ** 6 + hatch2 ** 6)
    tone = 0.5 + 0.5 * np.cos(arm * 2 * np.pi)
    col = _pal(tone, [(0, "#d42a52"), (0.5, "#f86a6e"), (1, "#ffb08a")])
    g = np.clip(1 - r / 0.55, 0, 1) ** 0.8 * (0.55 + 0.45 * np.cos(arm * 2 * np.pi * 2))
    green = _pal(tone, [(0, "#40d050"), (0.5, "#a8f060"), (1, "#f4f070")])
    col = col * (1 - g[..., None]) + green * g[..., None]
    core = np.clip(1 - r / 0.1, 0, 1)
    col = col * (1 - core[..., None]) + np.array([0.95, 0.45, 1.0], np.float32) * core[..., None]
    out = col * (0.8 + 0.3 * mesh[..., None]) - 0.22 * (hatch1 ** 12)[..., None] * np.array([0.6, 0.8, 0.3], np.float32)
    shade = 0.8 + 0.2 * np.cos(arm * 2 * np.pi + 0.8)
    return out * shade[..., None]


def _rosa(n, t):
    """Caleidoscopio rosa/magenta con filamentos blancos en zigzag (espejo vertical), hueco central oscuro."""
    u, v = _grid(n, t, rot=0.02)
    src = _lightning(n, [(x, y, a) for x, y, a in np.random.default_rng(9).uniform([0, 0, -3], [1, 1, 3], (8, 3))],
                     seed=9, steps=40, step=0.02, jitter=0.9, branch=0.08, width=2.6)
    ku = np.abs(u); kv = v
    a1 = _fold_sample(src, ku * 1.2, kv * 0.9, 1.0)
    ku2, kv2 = _kaleido(u * 1.3, v * 1.3 - 0.4, 6)
    a2 = _fold_sample(src.T.copy(), ku2, kv2, 1.0)
    fil = np.clip(np.maximum(a1, a2 * 0.8) * 1.5, 0, 1)
    acc, mn = _kaliset(np.abs(u) * 1.3 + 0.3, v * 1.3, (0.58, 0.52), 10)
    mott = np.clip(acc / (acc.max() + 1e-6), 0, 1)
    r, _ = _polar(u, (v - 0.25) * 1.1)
    base = _pal(0.35 + 0.35 * mott + 0.15 * np.clip(r, 0, 1),
                [(0, "#5a1034"), (0.4, "#a8285c"), (0.7, "#d84a80"), (1, "#ec74a0")])
    hole = np.clip(1 - r / 0.5, 0, 1) ** 1.4
    base = base * (1 - 0.6 * hole[..., None])
    fil = fil * (1 - hole * 0.9)
    glow = cv2.GaussianBlur(fil, (0, 0), 3)
    out = base * (1 - fil[..., None]) + fil[..., None] * np.array([1.0, 0.92, 1.0], np.float32) + glow[..., None] * np.array([0.35, 0.2, 0.45], np.float32)
    return out


def _remolino(n, t):
    """Remolino azul/teal oscuro (variante, fuera del ciclo medido)."""
    u, v = _grid(n, t, rot=0.1)
    r, th = _polar(u, v)
    tw = th + 3.0 / (r + 0.25) + 0.4 * _noise(n, 3, 41)
    h = np.sin(tw * 5) * np.exp(-r * 0.8)
    dif, spe = _relief(cv2.GaussianBlur(h.astype(np.float32), (0, 0), 1.5), strength=25)
    col = _pal(0.5 + 0.5 * np.sin(tw * 5), [(0, "#020814"), (0.5, "#0b3a55"), (1, "#26a0a8")])
    return col * (0.4 + 0.8 * dif[..., None]) + spe[..., None] * 0.4


GEN = {"mandala": _mandala, "marfil": _marfil, "cobre": _cobre, "abismo": _abismo, "cian": _cian,
       "oro": _oro, "lavanda": _lavanda, "espiral": _espiral, "rosa": _rosa, "remolino": _remolino}
_MEM = {}


def textura(nombre, t=0.0, size=1024):
    """Textura cuadrada BGR uint8. Cache en memoria y en disco (TEXTURAS_CACHE)."""
    if nombre not in GEN:
        raise KeyError("estilo desconocido: %s (hay %s)" % (nombre, TODOS))
    t = round(float(t), 3)
    key = (nombre, t, size)
    if key in _MEM:
        return _MEM[key]
    fn = os.path.join(CACHE, "%s_%s_%d_%s.png" % (VERSION, nombre, size, ("%.3f" % t).replace(".", "p")))
    img = cv2.imread(fn) if os.path.exists(fn) else None
    if img is None:
        img = _u8(GEN[nombre](size, t))
        try:
            os.makedirs(CACHE, exist_ok=True); cv2.imwrite(fn, img)
        except OSError:
            pass
    if len(_MEM) > 64:
        _MEM.clear()
    _MEM[key] = img
    return img


def ciclo(i, offset=0):
    return ESTILOS[(i + offset) % len(ESTILOS)]


# ---------------------------------------------------------------- plugin
def textura_demo(frame, g, lf, W, H, seed, R):
    est = g.get("estilo", "ciclo")
    if est == "ciclo":
        est = ciclo(lf, g.get("offset", 0))
    fps = getattr(R, "fps", 23.976) if R is not None else 23.976
    side = int(g.get("size", 0.6) * min(W, H))
    side = max(8, side)
    tex = textura(est, (lf / fps) if g.get("anim", True) else 0.0, 1024)
    tex = cv2.resize(tex, (side, side), interpolation=cv2.INTER_AREA)
    cx, cy = int(g.get("x", 0.5) * W), int(g.get("y", 0.5) * H)
    x0, y0 = cx - side // 2, cy - side // 2
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + side), min(H, y0 + side)
    if xb <= xa or yb <= ya:
        return frame
    sub = tex[ya - y0:yb - y0, xa - x0:xb - x0].astype(np.float32)
    if g.get("mask", "circle") == "circle":
        m = np.zeros((side, side), np.float32)
        cv2.circle(m, (side // 2, side // 2), side // 2 - 1, 1.0, -1, cv2.LINE_AA)
        m = m[ya - y0:yb - y0, xa - x0:xb - x0, None]
    else:
        m = np.ones(sub.shape[:2] + (1,), np.float32)
    roi = frame[ya:yb, xa:xb].astype(np.float32)
    frame[ya:yb, xa:xb] = np.clip(roi * (1 - m) + sub * m, 0, 255).astype(np.uint8)
    return frame


SHOTS = {}
GFX = {"textura_demo": textura_demo}
TRANS = {}
POST = {}


# ----------------------------------------------------------------------------- paleta de marca
def textura_paleta(nombre, colores=("#050505", "#8a3a06", "#ff7a1a", "#fff3e6"), t=0.0, size=1024, mezcla=1.0):
    """Misma textura recoloreada con un degradado propio (por defecto marca AI Lab School: negro, naranja, blanco).
    Conserva el detalle (luma) y cambia la paleta. mezcla=1 -> solo la paleta; 0.5 -> mitad original."""
    img = textura(nombre, t=t, size=size)
    g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    g = cv2.equalizeHist(g)
    cols = [tuple(int(c.lstrip("#")[k:k + 2], 16) for k in (4, 2, 0)) for c in colores]
    xs = np.linspace(0, 255, len(cols))
    lut = np.zeros((256, 1, 3), np.uint8)
    for ch in range(3):
        lut[:, 0, ch] = np.interp(np.arange(256), xs, [c[ch] for c in cols]).astype(np.uint8)
    out = cv2.LUT(cv2.merge([g, g, g]), lut)
    return out if mezcla >= 1 else cv2.addWeighted(out, mezcla, img, 1 - mezcla, 0)
