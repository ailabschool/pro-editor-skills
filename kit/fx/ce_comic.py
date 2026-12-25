"""comic-edit · escenas del montaje estilo cómic (nativo 16:9; en 9:16 los tamaños se miden contra el ancho: B.unidad). Usa ce_base.py.

Escenas (SHOTS):
  ce_periodicos   apertura: páginas de periódico inventado en 3D con luz cálida que crece
  ce_emblema      emblema propio que se enciende sobre negro
  ce_pagina       página de cómic: viñetas con trama de puntos, recortes con contorno grueso, cajas de texto; cámara por claves
  ce_tarjeta_gira página/tarjeta que gira en 3D y aterriza sobre fondo plano
  ce_tipo_video   bloques de letras gigantes apiladas con video dentro, inclinadas en 3D, sobre rojo con rayos
  ce_visor        visor geométrico (dos lentes) que se abre con núcleo blanco
  ce_laser        líneas láser blancas que barren
  ce_palabra_luz  palabra enorme que cruza el cuadro y se quema en blanco
  ce_retrato      retrato con tinte de color plano, sombra desplazada y etiqueta de nombre
  ce_glitch       fondo a dos tintas + aspas + etiqueta que se descifra + fallas de bandas
  ce_mosaico      mosaico de fotos en vitral con bordes blancos
  ce_titulo_detras título con degradado DETRÁS de la persona
  ce_cierre       logotipo en tarjeta de papel sobre collage de periódicos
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
ROJO = "#e5322a"

def _persona(R, s, t, W, H, zoom=1.0, cx=.5, cy=.5, flip=False):
    """(cuadro, matte) de la fuente y su matte, con el mismo encuadre. Sin matte: máscara vacía."""
    fr = B.cuadro_src(R, s["src"], s.get("in", 0) + t, W, H, flip, zoom, cx, cy)
    if s.get("matte"):
        mt = B.cuadro_src(R, s["matte"], s.get("in", 0) + t, W, H, flip, zoom, cx, cy)
        mt = B.limpia_matte(cv2.cvtColor(mt, cv2.COLOR_BGR2GRAY))
    else:
        mt = np.zeros((H, W), np.uint8)
    return fr, mt

def _contraste(img, a=1.25, b=-18):
    return cv2.convertScaleAbs(img, alpha=a, beta=b)

def _duotono(img, lo, hi):
    """Sujeto en dos tintas (película en blanco y negro → color de cómic)."""
    g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY) if img.ndim == 3 else img
    key = ("duo", lo, hi)
    if key not in _C:
        a, b = np.array(B.hexc(lo), np.float32), np.array(B.hexc(hi), np.float32)
        t = (np.arange(256, dtype=np.float32) / 255)[:, None]
        _C[key] = np.clip(a * (1 - t) + b * t, 0, 255).astype(np.uint8)
    lut = _C[key]
    return cv2.merge([cv2.LUT(g, np.ascontiguousarray(lut[:, c])) for c in range(3)])

def _luz_calida(W, H, lado="der"):
    key = ("luz", W, H, lado)
    if key not in _C:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        x = xx / W if lado == "der" else 1 - xx / W
        g = np.clip((x - .35) / .65, 0, 1) ** 1.6 * (1 - .35 * np.abs(yy / H - .35))
        _C[key] = np.clip(g[..., None] * np.array([150, 215, 255], np.float32), 0, 255).astype(np.uint8)
    return _C[key]

def _grado_calido(f, fuerza=1.0):
    """Etalonaje ámbar de la apertura: sombras café, luces crema."""
    key = ("gc",)
    if key not in _C:
        t = np.arange(256, dtype=np.float32) / 255
        _C[key] = [np.clip(v * 255, 0, 255).astype(np.uint8) for v in (t ** 1.55 * .78, t ** 1.12 * .93, t ** .86 * 1.06)]
    g = cv2.merge([cv2.LUT(f[..., c], _C[key][c]) for c in range(3)])
    return g if fuerza >= 1 else cv2.addWeighted(g, fuerza, f, 1 - fuerza, 0)

def _foto(R, src, t=0.5, w=640, h=400):
    return B.cuadro_src(R, src, t, w, h) if src else None

# ----------------------------------------------------------------------------- 1. apertura de periódicos
def _con_trama(f, k):
    """Fondo de color impreso: puntos más oscuros que crecen hacia las orillas y fibra de papel. k 0 = liso (como antes)."""
    if not k:
        return f.copy()
    H, W = f.shape[:2]; key = ("fct", W, H, k, f[H // 2, W // 2].tobytes())
    if key not in _C:
        y, x = np.mgrid[0:H, 0:W].astype(np.float32); U = B.unidad(W, H)
        d = np.sqrt(((x / W - .5) * 1.1) ** 2 + ((y / H - .5) * 1.1) ** 2)
        m = B.trama(np.clip(255 - (30 + 300 * d) * k * 1.4, 0, 255).astype(np.uint8), 14 * U / 1080, 45)
        g = f.copy(); B.over(g, cv2.multiply(f, (.68, .68, .68, 0)), m)
        _C[key] = cv2.multiply(g, B.papel(W, H, "#ffffff", 9, fibra=.14), scale=1 / 248.0)
    return _C[key].copy()

def ce_periodicos(R, s, i, k):
    """Claves: paginas [{cabecera, titular, foto, x, y, s, rz, rx, ry, dx, dy, ds, drz}], luz [de, a], fondo, lado."""
    W, H = R.W, R.H
    p = i / max(s["dur"] - 1, 1)
    f = B.papel(W, H, s.get("fondo", "#2a1a12"), 7, fibra=.25).copy()
    for n, pg in enumerate(s.get("paginas", [{}])):
        tex = B.periodico(cabecera=pg.get("cabecera", "LA GACETA IA"), titular=pg.get("titular", "LA IA YA ESTÁ AQUÍ"),
                          foto=_foto(R, pg.get("foto"), pg.get("t", .5)), seed=pg.get("seed", n + 1))
        sc = (pg.get("s", .78) + pg.get("ds", .05) * p) * B.unidad(W, H) / tex.shape[0]
        q = B.quad3d(tex.shape[1], tex.shape[0], W, H, pg.get("x", .55) + pg.get("dx", 0) * p, pg.get("y", .55) + pg.get("dy", 0) * p,
                     sc, pg.get("rz", -10) + pg.get("drz", 0) * p, pg.get("rx", 22), pg.get("ry", -8))
        a = np.full(tex.shape[:2], 255, np.uint8)
        wb, wa = B.warp_capa(tex, a, q, W, H)
        sh = cv2.GaussianBlur(B.desplaza(wa, int(.012 * W), int(.02 * H)), (0, 0), 14)
        B.over_color(f, (8, 6, 5), cv2.multiply(sh, .6))
        B.over(f, wb, wa)
    f = _grado_calido(f)
    l0, l1 = s.get("luz", [.25, .85])
    lz = l0 + (l1 - l0) * p
    cv2.addWeighted(f, 1, _luz_calida(W, H, s.get("lado", "der")), lz, 0, dst=f)
    # sombra del lado opuesto: el original entra desde negro por la izquierda
    key = ("osc", W, H, s.get("lado", "der"))
    if key not in _C:
        x = np.linspace(0, 1, W, dtype=np.float32)
        if s.get("lado", "der") != "der":
            x = x[::-1]
        m = np.clip(.12 + x / .34, 0, 1) ** 1.4
        _C[key] = np.repeat(np.repeat((m * 255).astype(np.uint8)[None, :], H, 0)[..., None], 3, 2)
    f = cv2.multiply(f, _C[key], scale=1 / 255.0)
    return PE.tilt_dof(f, s.get("dof", 1.2), "y", .55, .3)

# ----------------------------------------------------------------------------- 2. emblema que se enciende
def ce_emblema(R, s, i, k):
    """Claves: color (resplandor), enciende [cuadro_ini, cuadro_fin], tam (fracción del alto), zoom [a, b]."""
    W, H = R.W, R.H
    p = i / max(s["dur"] - 1, 1)
    e0, e1 = s.get("enciende", [0, int(s["dur"] * .7)])
    on = B.ease((i - e0) / max(e1 - e0, 1), "inout")
    key = ("glow", W, H, s.get("color", "#36718a"))
    if key not in _C:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        d = np.sqrt(((xx - W / 2) / (W * .46)) ** 2 + ((yy - H * .58) / (H * .85)) ** 2)
        g = np.clip(1 - d, 0, 1) ** 1.25
        c = np.array(B.hexc(s.get("color", "#36718a")), np.float32)
        halo = np.clip(g[..., None] * c * 1.7, 0, 255).astype(np.uint8)
        d2 = np.sqrt(((xx - W / 2) / (W * .10)) ** 2 + ((yy - H * .70) / (H * .26)) ** 2)
        core = (np.clip(1 - d2, 0, 1) ** 1.4 * 255).astype(np.uint8)
        _C[key] = (halo, cv2.merge([core, core, core]))
    halo, core = _C[key]
    f = cv2.addWeighted(halo, on * 1.25, core, on ** 2 * 1.0, 0)
    sz = int(s.get("tam", .52) * B.unidad(W, H) * (s.get("zoom", [1.0, 1.06])[0] + (s.get("zoom", [1.0, 1.06])[1] - s.get("zoom", [1.0, 1.06])[0]) * p))
    em = cv2.resize(B.emblema_mask(900), (sz, sz), interpolation=cv2.INTER_AREA)
    B.pega(f, (6, 5, 3), em, W / 2 - sz / 2, H * .51 - sz / 2)
    # polvo y rayones finos que solo se ven con la luz
    rnd = random.Random(31)
    dust = np.zeros((H, W), np.uint8)
    for _ in range(46):
        x, y = rnd.uniform(.2, .8) * W, rnd.uniform(.25, .95) * H
        a = rnd.uniform(0, math.pi); L = rnd.uniform(4, 40)
        cv2.line(dust, (int(x), int(y)), (int(x + L * math.cos(a)), int(y + L * math.sin(a))), rnd.randint(60, 150), 1, cv2.LINE_AA)
    B.over_color(f, (230, 235, 225), cv2.multiply(dust, on * .55))
    return f

# ----------------------------------------------------------------------------- 3. página de cómic con viñetas
def _vineta(R, v, t, pw, ph):
    """Dibuja una viñeta (pw×ph): fondo en trama, recorte con contornos, borde negro."""
    zoom = v.get("zoom", 1.0)
    fr, mt = _persona(R, v, t, pw, ph, zoom, v.get("cx", .5), v.get("cy", .5), v.get("flip", False))
    fondo = v.get("fondo", "bn")
    celda = v.get("celda", max(pw // 70, 8))
    if fondo == "bn":
        out = B.comic_bn(fr, celda, (38, 30, 36), (232, 228, 224), gamma=v.get("gamma", .9))
    else:
        out = B.tinte_plano(fr, B.hexc(fondo), celda, v.get("osc", .22))
    if v.get("matte"):
        cols = v.get("contorno", ["#e8201a"])
        gro = v.get("grosor", .030) * ph
        for n, c in enumerate(cols[::-1]):
            kk = len(cols) - n
            m = B.contorno(mt, gro * kk)
            if v.get("desfase") and kk == len(cols):
                m = B.desplaza(m, int(v["desfase"][0] * pw), int(v["desfase"][1] * ph))
            B.over_color(out, B.hexc(c), m)
        suj = _duotono(fr, *v["sujeto"]) if v.get("sujeto") else _contraste(fr)
        B.over(out, suj, mt)
    return out

def _pagina(R, s, t):
    PW, PH = s.get("pagina", [2880, 1620])
    pg = B.papel(PW, PH, s.get("papel", "#fdf6c7"), 3, fibra=.16).copy()
    for v in s["vinetas"]:
        x0, y0, x1, y1 = v["rect"]
        px0, py0, pw, ph = int(x0 * PW), int(y0 * PH), int((x1 - x0) * PW), int((y1 - y0) * PH)
        im = _vineta(R, v, t, pw, ph)
        # la viñeta es un cuadrilátero algo irregular con borde negro grueso
        rnd = random.Random(int(x0 * 977 + y0 * 131))
        j = v.get("irregular", .02) * ph
        quad = np.array([[rnd.uniform(0, j), rnd.uniform(0, j)], [pw - rnd.uniform(0, j), rnd.uniform(0, j)],
                         [pw - rnd.uniform(0, j), ph - rnd.uniform(0, j)], [rnd.uniform(0, j), ph - rnd.uniform(0, j)]], np.int32)
        a = np.zeros((ph, pw), np.uint8)
        cv2.fillPoly(a, [quad], 255, cv2.LINE_AA)
        cv2.polylines(im, [quad], True, (30, 22, 28), max(int(v.get("borde", .012) * PH), 3), cv2.LINE_AA)
        B.pega(pg, im, a, px0, py0)
    return pg

def _cam_claves(claves, i):
    """Interpola claves [{f, cx, cy, s, rz, rx, ry}] con ease-out entre una y la siguiente."""
    ks = sorted(claves, key=lambda c: c["f"])
    if i <= ks[0]["f"]:
        return dict(ks[0]), 0.0
    for a, b in zip(ks, ks[1:]):
        if a["f"] <= i <= b["f"]:
            u = (i - a["f"]) / max(b["f"] - a["f"], 1)
            e = B.ease(u, b.get("ease", "inout"))
            e_prev = B.ease(max(u - 1 / max(b["f"] - a["f"], 1), 0), b.get("ease", "inout"))
            out = {key: a.get(key, 0) + (b.get(key, a.get(key, 0)) - a.get(key, 0)) * e for key in ("cx", "cy", "s", "rz", "rx", "ry")}
            vel = math.hypot(b.get("cx", 0) - a.get("cx", 0), b.get("cy", 0) - a.get("cy", 0)) * (e - e_prev)
            return out, vel
    return dict(ks[-1]), 0.0

def ce_pagina(R, s, i, k):
    """Página de cómic con viñetas y cajas de texto, vista por una cámara con claves.
    Claves: vinetas [{rect, src, matte, in, fondo 'bn'|hex, contorno [hex], grosor, sujeto [lo, hi], desfase, cajas}],
            cajas [{txt, x, y (fracción de la PÁGINA), rz, px, f (cuadro en que aparece), fill}],
            camara [{f, cx, cy, s, rz, rx, ry, ease}] (no uses la clave `cam`: es del motor), cada (cadencia de la imagen interior: 2 = a doses), dof."""
    W, H = R.W, R.H
    PW, PH = s.get("pagina", [2880, 1620])
    cada = s.get("cada", 2)
    ti = (i // cada * cada) / R.fps
    key = ("pag", k, i // cada)
    if _C.get("pag_key") != key:
        _C["pag_key"] = key; _C["pag"] = _pagina(R, s, ti)
    pg = _C["pag"].copy()
    for c in s.get("cajas", []):
        f0 = c.get("f", 0)
        if i < f0:
            continue
        u = B.ease((i - f0) / 5.0, "back")
        box = B.caja_texto(c["txt"], int(c.get("px", .05) * PH), c.get("fill", "#f6a31c"), fnt=c.get("fnt", "Bangers"))
        B.pon_caja(pg, box, c["x"], c["y"], c.get("rz", -6), .55 + .45 * u)
    cam, vel = _cam_claves(s.get("camara", [{"f": 0, "cx": .5, "cy": .5, "s": 1, "rz": 0}]), i)
    sc = cam.get("s", 1.0) * B.unidad(W, H) / PH
    # la página se centra en (cx, cy): desplazo sus esquinas respecto de ese punto
    cx, cy = cam.get("cx", .5) * PW, cam.get("cy", .5) * PH
    pts = np.array([[-cx, -cy, 0], [PW - cx, -cy, 0], [PW - cx, PH - cy, 0], [-cx, PH - cy, 0]], np.float64) * sc
    a, b, c_ = math.radians(cam.get("rx", 0)), math.radians(cam.get("ry", 0)), math.radians(cam.get("rz", 0))
    Rx = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
    Ry = np.array([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]])
    Rz = np.array([[math.cos(c_), -math.sin(c_), 0], [math.sin(c_), math.cos(c_), 0], [0, 0, 1]])
    p3 = pts @ (Ry @ Rx @ Rz).T
    fo = 1.6 * max(W, H); kk = fo / (fo + p3[:, 2])
    q = np.stack([p3[:, 0] * kk + W / 2, p3[:, 1] * kk + H / 2], 1).astype(np.float32)
    M = cv2.getPerspectiveTransform(np.float32([[0, 0], [PW, 0], [PW, PH], [0, PH]]), q)
    f = cv2.warpPerspective(pg, M, (W, H), flags=cv2.INTER_AREA if sc < .8 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
    if vel * sc * PW > 6:
        f = PE.dir_blur(f, min(vel * sc * PW * .8, W * .12), s.get("barrido_ang", 0))
    if s.get("dof", 1.0) > 0:
        f = PE.tilt_dof(f, s.get("dof", 1.0), "y", .5, .32)
    return f

# ----------------------------------------------------------------------------- 4. tarjeta/página que gira
def ce_tarjeta_gira(R, s, i, k):
    """Claves: cabecera, titular, foto, fondo, de {x, y, s, rz, rx, ry}, a {…}, llega (cuadro), blur."""
    W, H = R.W, R.H
    f = _con_trama(B.fondo_plano(W, H, s.get("fondo", ROJO)), s.get("trama", 0))
    tex = B.periodico(cabecera=s.get("cabecera", "LA GACETA IA"), titular=s.get("titular", "APRENDE HOY"),
                      foto=_foto(R, s.get("foto")), seed=s.get("seed", 4), **{q: s[q] for q in ("sub", "columnas") if s.get(q)})
    de = {"x": 1.0, "y": .0, "s": 1.05, "rz": -118, "rx": 10, "ry": 30}; de.update(s.get("de", {}))
    a_ = {"x": .56, "y": .56, "s": .82, "rz": -6, "rx": 14, "ry": -6}; a_.update(s.get("a", {}))
    n = s.get("llega", int(s["dur"] * .7))
    u = B.ease(i / max(n, 1), "out")
    u0 = B.ease(max(i - 1, 0) / max(n, 1), "out")
    v = {key_: de[key_] + (a_[key_] - de[key_]) * u for key_ in de}
    drift = max(i - n, 0) / max(s["dur"] - n, 1)
    sc = (v["s"] + .07 * drift) * B.unidad(W, H) / tex.shape[0]
    q = B.quad3d(tex.shape[1], tex.shape[0], W, H, v["x"], v["y"], sc, v["rz"] + 4 * drift, v["rx"], v["ry"])
    wb, wa = B.warp_capa(tex, np.full(tex.shape[:2], 255, np.uint8), q, W, H)
    wb = cv2.addWeighted(wb, .92, np.full_like(wb, (120, 160, 235)), .08, 0)        # el papel toma el calor del fondo
    sh = cv2.GaussianBlur(B.desplaza(wa, int(.01 * W), int(.018 * H)), (0, 0), 16)
    B.over_color(f, (20, 16, 90), cv2.multiply(sh, .55))
    B.over(f, wb, wa)
    sp = abs(u - u0)
    if sp > .012:
        f = PE.rot_blur(f, min(sp * 110, 14))
    B.brillo(f, cv2.subtract(f, (150, 150, 150, 0)), 30, s.get("resplandor", .5))
    return f

# ----------------------------------------------------------------------------- 5. letras gigantes con video dentro
def _capa_tipo(R, st, t, ancho):
    m = B.bloque_tipo(st["lineas"], ancho, st.get("fnt", "Anton"), st.get("gap", .035))
    h, w = m.shape
    if st.get("src"):
        vid = B.cuadro_src(R, st["src"], st.get("in", 0) + t, w, h, zoom=st.get("zoom", 1.0))
        vid = _contraste(vid, 1.2, -10)
        if st.get("estira"):                                      # material oscuro: abre el rango para que la letra no se apague
            a, b = np.percentile(vid, (4, 97)); vid = cv2.convertScaleAbs(cv2.subtract(vid, (float(a),) * 3 + (0,)), alpha=255 / max(b - a, 20)); vid = cv2.LUT(vid, (255 * (np.arange(256) / 255) ** .6).astype(np.uint8))
        if st.get("tinte"):
            vid = _duotono(vid, *st["tinte"])
    else:
        vid = np.full((h, w, 3), B.hexc(st.get("color", "#111111")), np.uint8)
    return vid, m

def ce_tipo_video(R, s, i, k):
    """Bloques de 2–3 líneas en mayúsculas condensadas, justificadas al ancho, con video o textura dentro.
    Claves: bloques [{lineas, src, in, tinte [lo, hi], ancho (fracción del ancho), claves [{f, x, y, s, rz, rx, ry, a}]}],
            rayos {f, cx, cy, seed}, fondo, cada (2 = animado a doses)."""
    W, H = R.W, R.H
    cada = s.get("cada", 2)
    j = i // cada * cada
    f = _con_trama(B.fondo_plano(W, H, s.get("fondo", ROJO)), s.get("trama", 0))
    ry_ = s.get("rayos")
    if ry_ and j >= ry_.get("f", 0):
        u = B.clamp((j - ry_["f"]) / 8.0)
        m = B.rayos_estallido(W, H, ry_.get("cx", .72), ry_.get("cy", .45), ry_.get("n", 11), 2, ry_.get("seed", 5), 3,
                              giro=.002 * (j - ry_["f"]), escala=.55 + .1 * u)
        B.luz_lineas(f, cv2.multiply(m, u * .9), (150, 170, 255), 10, .9)
    for st in s["bloques"]:
        ks = sorted(st["claves"], key=lambda c: c["f"])
        if j < ks[0]["f"]:
            continue
        v, _ = _cam_claves([dict(c, cx=c.get("x", .5), cy=c.get("y", .5)) for c in ks], j)
        al = None
        for a_, b_ in zip(ks, ks[1:]):
            if a_["f"] <= j <= b_["f"]:
                al = a_.get("a", 1) + (b_.get("a", 1) - a_.get("a", 1)) * (j - a_["f"]) / max(b_["f"] - a_["f"], 1)
        if al is None:
            al = ks[-1].get("a", 1)
        ancho = int(st.get("ancho", .30) * W)
        vid, m = _capa_tipo(R, st, j / R.fps, ancho)
        q = B.quad3d(m.shape[1], m.shape[0], W, H, v["cx"], v["cy"], v.get("s", 1) or 1, v.get("rz", 0), v.get("rx", 0), v.get("ry", 0), foco=1.1)
        wb, wa = B.warp_capa(vid, m, q, W, H)
        if al < 1:
            wa = cv2.multiply(wa, float(al))
        B.over(f, wb, wa)
    return f

# ----------------------------------------------------------------------------- 6. visor que se abre
def _lente(W, H, cx, cy, w, h, lado, abre):
    """Lente geométrica (hexágono rasgado hacia la sien). Devuelve (marco, núcleo) como máscaras."""
    marco = np.zeros((H, W), np.uint8); nuc = np.zeros((H, W), np.uint8)
    base = [(-.50, -.10), (-.18, -.50), (.42, -.42), (.52, .02), (.20, .50), (-.36, .34)]
    def P(k, ky=1.0):
        return np.array([[cx * W + lado * x * w * k, cy * H + y * h * k * ky] for x, y in base], np.int32)
    cv2.fillPoly(marco, [P(1.0)], 255, cv2.LINE_AA)
    cv2.fillPoly(nuc, [P(.70, max(abre, .04))], 255, cv2.LINE_AA)
    return marco, nuc

def ce_visor(R, s, i, k):
    """Dos lentes de visor (diseño geométrico propio) que crecen y se abren con núcleo blanco y resplandor.
    Claves: abre [cuadro_ini, cuadro_fin], escala [a, b], rayos {f}, fondo, color_marco, separa."""
    W, H = R.W, R.H
    f = _con_trama(B.fondo_plano(W, H, s.get("fondo", ROJO)), s.get("trama", 0))
    a0, a1 = s.get("abre", [2, int(s["dur"] * .75)])
    u = B.ease((i - a0) / max(a1 - a0, 1), "out")
    e0, e1 = s.get("escala", [.55, 1.0])
    sc = e0 + (e1 - e0) * u + .03 * i / max(s["dur"], 1)
    ry_ = s.get("rayos", {"f": int(s["dur"] * .55)})
    if i >= ry_.get("f", 0):
        v = B.clamp((i - ry_["f"]) / 8.0)
        m = B.rayos_estallido(W, H, .5, .5, 12, 2, ry_.get("seed", 9), 3, escala=.5 + .08 * v)
        B.luz_lineas(f, cv2.multiply(m, v * .85), (150, 170, 255), 10, .8)
    sep = s.get("separa", .155) * sc
    w, h = .30 * B.unidad(W, H) * sc * 1.25, .30 * B.unidad(W, H) * sc
    marco = np.zeros((H, W), np.uint8); nuc = np.zeros((H, W), np.uint8)
    for lado in (-1, 1):
        m_, n_ = _lente(W, H, .5 - lado * sep, s.get("y", .5), w, h, lado, .25 + .75 * u)
        marco = cv2.max(marco, m_); nuc = cv2.max(nuc, n_)
    cm = np.array(B.hexc(s.get("color_marco", "#4a1420")), np.float32)
    rojo = np.array(B.hexc(s.get("fondo", ROJO)), np.float32)
    col = tuple(int(v_) for v_ in rojo * (1 - (.25 + .75 * u)) * .8 + cm * (.25 + .75 * u))
    B.over_color(f, col, cv2.multiply(marco, .55 + .45 * u))
    luz = cv2.multiply(nuc, .45 + .55 * u)
    B.over_color(f, (245, 250, 255), luz)
    B.brillo(f, cv2.merge([cv2.multiply(luz, .55), cv2.multiply(luz, .75), luz]), 26, .35 + .9 * u)
    return f

# ----------------------------------------------------------------------------- 7. láseres que barren
def ce_laser(R, s, i, k):
    """Líneas de luz blancas, quebradas, que giran alrededor de un pivote hasta quedar horizontales.
    Claves: lineas [{pivote [x, y], ang [de, a] grados, f [ini, fin], largo}], fondo, cada."""
    W, H = R.W, R.H
    f = _con_trama(B.fondo_plano(W, H, s.get("fondo", ROJO)), s.get("trama", 0))
    m = np.zeros((H, W), np.uint8)
    cada = s.get("cada", 2)
    for n, ln in enumerate(s.get("lineas", [{"pivote": [.0, .98], "ang": [-82, -3], "f": [0, s["dur"] - 1]}])):
        f0, f1 = ln.get("f", [0, s["dur"] - 1])
        if i < f0:
            continue
        u = B.ease((i - f0) / max(f1 - f0, 1), ln.get("ease", "inout"))
        a = math.radians(ln["ang"][0] + (ln["ang"][1] - ln["ang"][0]) * u)
        px, py = ln["pivote"][0] * W, ln["pivote"][1] * H
        L = ln.get("largo", 2.4) * W
        p0 = (px - L * math.cos(a), py - L * math.sin(a)); p1 = (px + L * math.cos(a), py + L * math.sin(a))
        B.linea_laser(m, p0, p1, seed=n * 100 + i // cada, quiebre=ln.get("quiebre", 5), grosor=ln.get("grosor", 4), segs=90)
    B.luz_lineas(f, m, (140, 170, 255), 12, 1.2)
    return f

# ----------------------------------------------------------------------------- 8. palabra con barrido de luz
def ce_palabra_luz(R, s, i, k):
    """Palabra enorme que cruza el cuadro de derecha a izquierda entre dos láseres; a partir de `quema` va en blanco quemado.
    Claves: txt, fnt, alto (fracción), color, borde, y, quema (cuadro), vel (anchos de pantalla por segundo), pausa [a, b]."""
    W, H = R.W, R.H
    f = _con_trama(B.fondo_plano(W, H, s.get("fondo", ROJO)), s.get("trama", 0))
    q = s.get("quema", int(s["dur"] * .7))
    pa = s.get("pausa", [q - 8, q])
    hot = i >= q
    tm = B.texto_mask(s.get("txt", "IMPARABLE"), 400, s.get("fnt", "Black"), s.get("tracking", .04))
    th = int(s.get("alto", .42) * B.unidad(W, H))
    tm = cv2.resize(tm, (int(tm.shape[1] * th / tm.shape[0]), th), interpolation=cv2.INTER_AREA)
    tw = tm.shape[1]
    lm = np.zeros((H, W), np.uint8)
    y = s.get("y", .40) * H
    for n, dy in enumerate((-.30, .30) if not hot else (-.34, .34)):
        yy = y + dy * H + (8 * math.sin(i * .7 + n))
        B.linea_laser(lm, (-20, yy + 6), (W + 20, yy - 6), seed=n * 50 + i // 2, quiebre=4, grosor=4, segs=80)
    if not (pa[0] <= i < pa[1]):
        j = i if not hot else i - q
        n_ = pa[0] if not hot else s["dur"] - q
        if not hot:
            x = -(j / max(n_, 1)) * (tw - W)                       # primera pasada: recorre la palabra completa
        else:
            x = W * .35 - (j / max(n_, 1)) * (tw - W * .35)        # segunda pasada: entra por la derecha ya quemada
        x0, y0 = int(x), int(y - th / 2)
        if not hot:
            bd = cv2.dilate(tm, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (int(th * .06) | 1, int(th * .06) | 1)))
            B.pega(f, B.hexc(s.get("borde", "#3b3fd0")), bd, x0, y0)
            B.pega(f, B.hexc(s.get("color", "#4fb0b5")), tm, x0, y0)
            f = PE.dir_blur(f, W * .012, 0)
        else:
            capa = np.zeros((H, W), np.uint8)
            xa, xb = max(x0, 0), min(x0 + tw, W)
            if xb > xa:
                capa[max(y0, 0):y0 + th, xa:xb] = tm[max(-y0, 0):, xa - x0:xb - x0][:H - max(y0, 0)]
            B.over_color(f, (255, 255, 255), capa)
            B.brillo(f, cv2.merge([cv2.multiply(capa, .6), cv2.multiply(capa, .8), capa]), 30, 1.1)
            # barrido: franja de luz vertical que cruza
            bx = int(W * (1.1 - 1.3 * j / max(n_, 1)))
            band = np.zeros((H, W), np.uint8)
            cv2.line(band, (bx + int(.1 * H), 0), (bx - int(.1 * H), H), 255, int(W * .05))
            B.brillo(f, cv2.bitwise_and(band, capa), 20, .9)
    B.luz_lineas(f, lm, (140, 170, 255), 12, 1.2)
    return f

# ----------------------------------------------------------------------------- 9. retrato con tinte plano y etiqueta
def ce_retrato(R, s, i, k):
    """Claves: src, matte, in, tinte (hex del fondo) | bn true, sombra (hex de la silueta desplazada), desfase [dx, dy],
            etiqueta {txt, x, y, fill, rz, px, f}, entra (cuadros de desenfoque), sale, zoom, cx, cy, celda, pixel [ini, fin]."""
    W, H = R.W, R.H
    dur = s["dur"]
    en, sa = s.get("entra", 6), s.get("sale", 4)
    q_in = 1 - B.clamp(i / max(en, 1)); q_out = B.clamp((i - (dur - sa)) / max(sa, 1)) if sa else 0
    z = s.get("zoom", 1.0) * (1 + .22 * q_in ** 2 + .10 * q_out ** 2) + .02 * i / dur
    fr, mt = _persona(R, s, i / R.fps, W, H, z, s.get("cx", .5), s.get("cy", .5), s.get("flip", False))
    if s.get("bn"):
        f = B.comic_bn(fr, s.get("celda", 9), (22, 20, 24), (240, 240, 238), gamma=.8)
    else:
        f = B.tinte_plano(fr, B.hexc(s.get("tinte", "#1a1ad8")), s.get("celda", 9), s.get("osc", .30))
    if s.get("matte"):
        dx, dy = s.get("desfase", [.035, -.012])
        somb = B.desplaza(B.contorno(mt, .012 * B.unidad(W, H)), int(dx * W), int(dy * H))
        B.over_color(f, B.hexc(s.get("sombra", "#d070e8")), somb)
        suj = _duotono(fr, *s["sujeto"]) if s.get("sujeto") else _contraste(fr, 1.15, -8)
        B.over(f, suj, mt)
    et = s.get("etiqueta")
    if et and i >= et.get("f", en - 2):
        u = B.ease((i - et.get("f", en - 2)) / 5.0, "back")
        box = B.caja_texto(et["txt"], int(et.get("px", .058) * B.unidad(W, H)), et.get("fill", "#f6a31c"), fnt=et.get("fnt", "Bangers"))
        B.pon_caja(f, box, et.get("x", .68), et.get("y", .48), et.get("rz", -3), .6 + .4 * u)
    px = s.get("pixel")
    if px and px[0] <= i < px[1]:                                   # disolvencia en bloques sobre el sujeto
        rnd = np.random.default_rng(i)
        b = 12
        sm = cv2.resize(f, (W // b, H // b), interpolation=cv2.INTER_AREA)
        sel = (rnd.random((H // b, W // b)) < .45).astype(np.uint8) * 255
        sel = cv2.bitwise_and(cv2.resize(sel, (W, H), interpolation=cv2.INTER_NEAREST), mt)
        blk = cv2.resize(np.roll(sm, 3, 1), (W, H), interpolation=cv2.INTER_NEAREST)
        B.over(f, blk, sel)
    bl = max(q_in, q_out)
    if bl > 0.02:
        f = cv2.GaussianBlur(f, (0, 0), 1 + 22 * bl ** 1.5)
        f = PE.rgb_split(f, int(10 * bl))
    return f

# ----------------------------------------------------------------------------- 10. glitch a dos tintas con aspas
def _bandas_glitch(f, seed, fuerza=1.0):
    H, W = f.shape[:2]
    rnd = random.Random(seed)
    out = f.copy()
    for _ in range(int(14 * fuerza)):
        y0 = rnd.randrange(0, H - 8); hh = rnd.randrange(6, int(H * .09)); dx = int(rnd.uniform(-.16, .16) * W * fuerza)
        out[y0:y0 + hh] = np.roll(f[y0:y0 + hh], dx, 1)
        if rnd.random() < .5:                                       # embarrado horizontal: una columna se estira
            x0 = rnd.randrange(0, W - 4); ww = rnd.randrange(int(W * .05), int(W * .3))
            out[y0:y0 + hh, x0:min(x0 + ww, W)] = out[y0:y0 + hh, x0:x0 + 1]
    b, g, r = cv2.split(out)
    sh = int(.012 * W * fuerza)
    return cv2.merge([np.roll(b, -sh, 1), g, np.roll(r, sh, 1)])

def ce_glitch(R, s, i, k):
    """Claves: src, matte, tinta/papel (dos tintas del fondo), aspas {f, color, borde}, etiqueta {txt, f_descifra, fill, x, y},
            fallas [[ini, fin], …] (cuadros con bandas desplazadas), umbral."""
    W, H = R.W, R.H
    fr, mt = _persona(R, s, i / R.fps, W, H, s.get("zoom", 1.0) + .04 * i / s["dur"], s.get("cx", .5), s.get("cy", .5))
    g = cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY)
    g = cv2.equalizeHist(g)
    pap, tin = B.hexc(s.get("papel", "#12c416")), B.hexc(s.get("tinta", "#041a06"))
    f = np.full((H, W, 3), pap, np.uint8)
    B.over_color(f, tin, B.trama(cv2.convertScaleAbs(g, alpha=1.5, beta=-60), s.get("celda", 7), 45, False))
    asp = s.get("aspas")
    if asp and i >= asp.get("f", 8):
        u = B.ease((i - asp["f"]) / 7.0, "out")
        m = np.zeros((H, W), np.uint8); bd = np.zeros((H, W), np.uint8)
        gro = int(asp.get("grosor", .13) * B.unidad(W, H))
        for sg in (-1, 1):
            c0 = (int(W / 2 - sg * W * .5), int(H * .46 - H * .62)); c1 = (int(W / 2 + sg * W * .5), int(H * .46 + H * .62))
            mid = (W // 2, int(H * .46))
            for end in (c0, c1):                                    # cada brazo crece desde el centro
                e = (int(mid[0] + (end[0] - mid[0]) * u), int(mid[1] + (end[1] - mid[1]) * u))
                cv2.line(bd, mid, e, 255, gro + int(.04 * H)); cv2.line(m, mid, e, 255, gro)
        B.over_color(f, B.hexc(asp.get("borde", "#e8201a")), bd)
        B.over_color(f, B.hexc(asp.get("color", "#f7e215")), m)
    if s.get("matte"):
        B.over(f, cv2.convertScaleAbs(fr, alpha=.32, beta=0), mt)
    et = s.get("etiqueta")
    if et:
        txt = et["txt"]; fd = et.get("f_descifra", int(s["dur"] * .55))
        n_ok = int(B.clamp((i - fd) / max(et.get("dur", 10), 1)) * len(txt) + .5) if i >= fd else 0
        rnd = random.Random(i // 2)
        show = "".join(ch if (n < n_ok or ch == " ") else rnd.choice("XXXXMW#") for n, ch in enumerate(txt))
        box = B.caja_texto(show, int(et.get("px", .075) * B.unidad(W, H)), et.get("fill", "#f7e215"), fnt=et.get("fnt", "Bangers"), irregular=0)
        B.pon_caja(f, box, et.get("x", .5), et.get("y", .27), et.get("rz", 0), 1.0)
    for a_, b_ in s.get("fallas", []):
        if a_ <= i < b_:
            f = _bandas_glitch(f, i * 7 + k, s.get("fuerza", 1.0))
    return f

# ----------------------------------------------------------------------------- 11. mosaico en vitral
def _mosaico(R, s, k):
    W, H = R.W, R.H
    MW, MH = int(W * 1.3), int(H * 1.3)
    rng = np.random.default_rng(s.get("seed", 4))
    n = s.get("celdas", 22)
    sw, sh = MW // 4, MH // 4
    # semillas en anillos alrededor de un centro desplazado (lectura de «vitral» que estalla desde un punto)
    cx, cy = s.get("centro", [.42, .42])
    pts = [[cx * sw, cy * sh]]
    for ring, cnt in ((.16, 6), (.34, 9), (.58, 12)):
        for j in range(cnt):
            a = 2 * math.pi * (j + rng.uniform(-.25, .25)) / cnt + ring * 3
            pts.append([cx * sw + math.cos(a) * ring * sw * rng.uniform(.85, 1.15), cy * sh + math.sin(a) * ring * sw * rng.uniform(.85, 1.15)])
    pts = np.array(pts[:max(n, 8)], np.float32)
    yy, xx = np.mgrid[0:sh, 0:sw].astype(np.float32)
    idx = np.argmin((xx[..., None] - pts[:, 0]) ** 2 + (yy[..., None] - pts[:, 1]) ** 2, -1).astype(np.int32)
    idx = cv2.resize(idx.astype(np.float32), (MW, MH), interpolation=cv2.INTER_NEAREST).astype(np.int32)
    out = np.zeros((MH, MW, 3), np.uint8)
    srcs = s["srcs"]
    for c in range(len(pts)):
        m = (idx == c).astype(np.uint8) * 255
        x, y, w, h = cv2.boundingRect(m)
        if w < 4 or h < 4:
            continue
        sp = srcs[c % len(srcs)]
        src, t = (sp, .3 + .37 * c) if isinstance(sp, str) else (sp["src"], sp.get("t", .5))
        im = B.cuadro_src(R, src, t % 2.5, w, h, flip=bool(c % 2))
        im = _duotono(im, *s["tintes"][c % len(s["tintes"])]) if s.get("tintes") else im
        roi = out[y:y + h, x:x + w]
        B.over(roi, im, np.ascontiguousarray(m[y:y + h, x:x + w]))
    ed = (cv2.Laplacian(idx.astype(np.float32), cv2.CV_32F) != 0).astype(np.uint8) * 255
    ed = cv2.dilate(ed, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
    # borde rasgado: se quiebra con ruido
    nz = B.ruido(MW, MH, 10, 5, 2)
    ed = cv2.bitwise_and(cv2.dilate(ed, np.ones((5, 5), np.uint8)), cv2.threshold(nz, 96, 255, cv2.THRESH_BINARY)[1]) | cv2.erode(ed, np.ones((3, 3), np.uint8))
    ed = cv2.GaussianBlur(ed, (0, 0), 1.0)
    B.over_color(out, (250, 248, 246), ed)
    return out

def ce_mosaico(R, s, i, k):
    """Claves: srcs [rutas o {src, t}], celdas, centro, tintes [[lo, hi], …], giro [de, a], escala [de, a], fuga (hex), entra_glitch."""
    W, H = R.W, R.H
    key = ("mos", k)
    if key not in _C:
        _C[key] = _mosaico(R, s, k)
    mo = _C[key]
    p = i / max(s["dur"] - 1, 1)
    g0, g1 = s.get("giro", [4, -5]); e0, e1 = s.get("escala", [1.02, .86])
    q = B.quad3d(mo.shape[1], mo.shape[0], W, H, .5, .5, e0 + (e1 - e0) * p, g0 + (g1 - g0) * p, s.get("rx", 8), s.get("ry", -14))
    M = cv2.getPerspectiveTransform(np.float32([[0, 0], [mo.shape[1], 0], [mo.shape[1], mo.shape[0]], [0, mo.shape[0]]]), q)
    f = cv2.warpPerspective(mo, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
    f = PE.tilt_dof(f, 1.4, "x", .40, .30)
    key = ("fuga", W, H, s.get("fuga", "#2f6cf0"))
    if key not in _C:
        x = np.linspace(0, 1, W, dtype=np.float32)
        m = np.clip((x - .52) / .48, 0, 1) ** 1.3
        c = np.array(B.hexc(s.get("fuga", "#2f6cf0")), np.float32)
        _C[key] = np.clip(np.repeat((m[None, :, None] * c), H, 0), 0, 255).astype(np.uint8)
    cv2.addWeighted(f, 1, _C[key], .95, 0, dst=f)
    if i < s.get("entra_glitch", 2):
        f = _bandas_glitch(cv2.addWeighted(f, .6, np.full_like(f, 235), .4, 0), i + 3, 1.4)
    return f

# ----------------------------------------------------------------------------- 12. título detrás de la persona
def ce_titulo_detras(R, s, i, k):
    """Claves: src, matte, txt, fnt, alto, y, degradado [arriba, abajo] del texto, fondo [arriba, abajo], piso (hex de la luz en trama),
            entra (cuadros de desenfoque del texto), cambia {f, fondo [..], degradado [..]}, zoom, cx, cy, sujeto [lo, hi]."""
    W, H = R.W, R.H
    cam = s.get("cambia")
    alt = bool(cam and i >= cam["f"])
    fo = (cam.get("fondo") if alt else None) or s.get("fondo", ["#0a0626", "#1b1170"])
    dg = (cam.get("degradado") if alt else None) or s.get("degradado", ["#a58cff", "#5a3fd0"])
    key = ("grad", W, H, tuple(fo), s.get("piso", "#f4eaff"))
    if key not in _C:
        t = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
        a, b = np.array(B.hexc(fo[0]), np.float32), np.array(B.hexc(fo[1]), np.float32)
        bg = np.repeat(np.clip(a * (1 - t) + b * t, 0, 255).astype(np.uint8), W, 1)
        ramp = np.repeat((np.clip((np.linspace(0, 1, H, dtype=np.float32) - .58) / .40, 0, 1) ** 1.2 * 255).astype(np.uint8)[:, None], W, 1)
        dots = B.trama(cv2.bitwise_not(ramp), 11, 45)                # luz del piso en trama de puntos
        B.over_color(bg, B.hexc(s.get("piso", "#f4eaff")), dots)
        _C[key] = bg
    f = _C[key].copy()
    tm = B.texto_mask(s.get("txt", "IMPARABLE"), 400, s.get("fnt", "Anton"), s.get("tracking", .01))
    th = int(s.get("alto", .25) * B.unidad(W, H))
    tm = cv2.resize(tm, (int(tm.shape[1] * th / tm.shape[0]), th), interpolation=cv2.INTER_AREA)
    if tm.shape[1] > W * .92:
        tm = cv2.resize(tm, (int(W * .92), th), interpolation=cv2.INTER_AREA)
    t = np.linspace(0, 1, th, dtype=np.float32)[:, None, None]
    a, b = np.array(B.hexc(dg[0]), np.float32), np.array(B.hexc(dg[1]), np.float32)
    col = np.repeat(np.clip(a * (1 - t) + b * t, 0, 255).astype(np.uint8), tm.shape[1], 1)
    en = s.get("entra", 6)
    if i < en:
        q = 1 - i / en
        tm = cv2.GaussianBlur(tm, (0, 0), 1 + 16 * q)
    x0, y0 = W / 2 - tm.shape[1] / 2, s.get("y", .5) * H - th / 2
    B.pega(f, col, tm, x0, y0)
    fr, mt = _persona(R, s, i / R.fps, W, H, s.get("zoom", 1.0) + .03 * i / s["dur"], s.get("cx", .5), s.get("cy", .5), s.get("flip", False))
    if s.get("matte"):
        B.over_color(f, (12, 8, 30), B.desplaza(B.contorno(mt, .008 * B.unidad(W, H)), 0, 0))
        suj = _duotono(fr, *s["sujeto"]) if s.get("sujeto") else _contraste(fr, 1.2, -10)
        B.over(f, suj, mt)
    if alt and i - cam["f"] < 2:
        f = cv2.addWeighted(f, .55, np.full_like(f, 255), .45, 0)
    return f

# ----------------------------------------------------------------------------- 13. cierre con logotipo sobre periódicos
def ce_cierre(R, s, i, k):
    """Claves: titulo, sub, color (del título), sombra (hex), paginas (n), fotos [rutas], zoom [de, a], oscurece (cuadros finales)."""
    W, H = R.W, R.H
    key = ("cierre", k)
    if key not in _C:
        CW, CH = int(W * 1.2), int(H * 1.2)
        bg = B.papel(CW, CH, "#3a2416", 9, fibra=.3).copy()
        rnd = random.Random(s.get("seed", 12))
        fotos = s.get("fotos", [])
        n = s.get("paginas", 11)
        for j in range(n):
            tex = B.periodico(cabecera=s.get("cabecera", "LA GACETA IA"), titular=rnd.choice(s.get("titulares", ["APRENDE HOY", "EL FUTURO ES AHORA", "LA IA YA ESTÁ AQUÍ"])),
                              foto=_foto(R, fotos[j % len(fotos)], .4 + .3 * j) if fotos else None, seed=20 + j)
            a = 2 * math.pi * j / n + rnd.uniform(-.3, .3)
            rr = rnd.uniform(.30, .48)
            q = B.quad3d(tex.shape[1], tex.shape[0], CW, CH, .5 + rr * math.cos(a) * 1.15, .5 + rr * math.sin(a), rnd.uniform(.42, .6) * CH / tex.shape[0],
                         rnd.uniform(-40, 40), 0, 0)
            wb, wa = B.warp_capa(tex, np.full(tex.shape[:2], 255, np.uint8), q, CW, CH)
            B.over_color(bg, (10, 8, 6), cv2.multiply(cv2.GaussianBlur(B.desplaza(wa, 14, 20), (0, 0), 12), .6))
            B.over(bg, wb, wa)
        bg = _grado_calido(bg)
        # tarjeta central de papel rasgado con el logotipo
        cwf, chf = s.get("tarjeta", [.40, .25] if PE.fmt(W, H) == "h" else [.74, .15])    # vertical: tarjeta a lo ancho
        cw, ch = int(CW * cwf), int(CH * chf)
        card = B.papel(cw, ch, "#f4efe4", 2, fibra=.1).copy()
        ca = np.full((ch, cw), 255, np.uint8)
        nz = B.ruido(cw, ch, 14, 8, 2)
        edge = np.zeros((ch, cw), np.uint8); cv2.rectangle(edge, (10, 10), (cw - 11, ch - 11), 255, -1)
        ca = cv2.bitwise_or(edge, cv2.bitwise_and(ca, cv2.threshold(nz, 128, 255, cv2.THRESH_BINARY)[1]))
        tm = B.texto_mask(s.get("titulo", "COMIC EDIT"), 300, s.get("fnt", "Bangers"), .03)
        sc = min(cw * .84 / tm.shape[1], ch * .50 / tm.shape[0])
        tm = cv2.resize(tm, None, fx=sc, fy=sc, interpolation=cv2.INTER_AREA)
        tx, ty = cw / 2 - tm.shape[1] / 2, ch * .42 - tm.shape[0] / 2
        B.pega(card, B.hexc(s.get("sombra", "#2440c8")), tm, tx + ch * .03, ty + ch * .03)
        B.pega(card, B.hexc(s.get("color", "#e8201a")), tm, tx, ty)
        sm = B.texto_mask(s.get("sub", "EDICIÓN POR CÓDIGO"), int(ch * .09), "ExtraBold", .22)
        B.pega(card, (40, 170, 240), sm, cw / 2 - sm.shape[1] / 2, ch * .78)
        q = B.quad3d(cw, ch, CW, CH, .5, .46, 1, -3, 0, 0)
        wb, wa = B.warp_capa(card, ca, q, CW, CH)
        B.over_color(bg, (10, 8, 6), cv2.multiply(cv2.GaussianBlur(B.desplaza(wa, 10, 16), (0, 0), 10), .7))
        B.over(bg, wb, wa)
        em = cv2.resize(B.emblema_mask(900), (int(CH * .15), int(CH * .15)), interpolation=cv2.INTER_AREA)
        B.pega(bg, (30, 26, 150), em, CW * .5 - em.shape[1] / 2, CH * .66)
        _C[key] = bg
    bg = _C[key]
    p = i / max(s["dur"] - 1, 1)
    z0, z1 = s.get("zoom", [1.0, .9])
    q = B.quad3d(bg.shape[1], bg.shape[0], W, H, .5, .5, (z0 + (z1 - z0) * B.ease(p, "out")) * max(H, W * 9 / 16.0) / bg.shape[0] * 1.0, s.get("rz", 2) * (1 - p), 0, 0)
    M = cv2.getPerspectiveTransform(np.float32([[0, 0], [bg.shape[1], 0], [bg.shape[1], bg.shape[0]], [0, bg.shape[0]]]), q)
    f = cv2.warpPerspective(bg, M, (W, H), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REFLECT_101)
    cv2.addWeighted(f, 1, _luz_calida(W, H, "der"), s.get("luz", .55) * (1 - .5 * p), 0, dst=f)
    osc = s.get("oscurece", 0)
    if osc and i >= s["dur"] - osc:
        f = cv2.convertScaleAbs(f, alpha=1 - (i - (s["dur"] - osc) + 1) / osc)
    return f

# ----------------------------------------------------------------------------- 14. viñeta a golpes
def rotulo(txt, px, fill="#f2ead2", tinta="#17110f", fnt="Bangers", borde=.07, sombra=.10, tracking=.02):
    """Onomatopeya: letra con contorno de tinta y sombra dura. Devuelve (bgr, alfa)."""
    key = ("rot", txt, int(px), fill, tinta, fnt, borde, sombra)
    if key not in _C:
        m = B.texto_mask(txt, px, fnt, tracking); b, d = max(int(px * borde), 2), int(px * sombra); g = b + d + 4
        t = cv2.copyMakeBorder(m, g, g, g, g, cv2.BORDER_CONSTANT); c = B.contorno(t, 2 * b); a = cv2.max(c, B.desplaza(c, d, d))
        im = np.full(t.shape + (3,), B.hexc(tinta), np.uint8); B.over_color(im, B.hexc(fill), t); _C[key] = (im, a)
    return _C[key]

def ce_vineta(R, s, i, k):
    """Una viñeta que cambia de golpe sin cortar el plano (el reel cambia de imagen 3.5 veces por segundo).
    Claves: las de una viñeta de ce_pagina (src, matte, in, fondo 'bn'|hex, contorno, desfase, sujeto, cx, cy, zoom, celda, osc),
            golpes [{f, …cualquiera de esas claves}] desde el cuadro f, marco (margen de papel, fracción del lado corto; 0 = a sangre),
            papel, giro (grados), cajas [{txt, x, y, px, rz, f, hasta, fill}], rotulos [{txt, x, y, px, rz, f, hasta, fill, tiembla}],
            cada (2 = a doses), entra (cuadros de golpe de escala), golpe (cuánto crece al cambiar)."""
    W, H = R.W, R.H; U = B.unidad(W, H); cada = s.get("cada", 2); j = i // cada * cada
    v = {q: s[q] for q in ("src", "matte", "in", "fondo", "contorno", "desfase", "grosor", "sujeto", "cx", "cy", "zoom", "celda", "osc", "gamma", "flip") if q in s}
    f0 = 0
    for g in s.get("golpes", []):
        if i >= g["f"]:
            v.update({q: x for q, x in g.items() if q != "f"}); f0 = g["f"]
    if not v.get("matte"):
        v.pop("matte", None)
    v.setdefault("celda", 11 * U / 1080)
    v["zoom"] = v.get("zoom", 1.0) * (1 + s.get("golpe", .05) * (1 - B.ease((i - f0) / s.get("entra", 5))))
    im = _vineta(R, v, j / R.fps, W, H)
    if s.get("tinte_todo"):
        im = cv2.multiply(im, np.full_like(im, B.hexc(s["tinte_todo"])), scale=1 / 255.0)
    im = cv2.multiply(im, cv2.cvtColor(B.papel(W, H, "#ffffff", 5, fibra=.10), cv2.COLOR_BGR2RGB), scale=1 / 250.0)   # se ve impreso
    mg = s.get("marco", .0) * U
    if mg:
        rnd = random.Random(k * 7 + 3); q = lambda: rnd.uniform(-.25, .25) * mg
        dst = np.float32([[mg + q(), mg + q()], [W - mg + q(), mg + q()], [W - mg + q(), H - mg + q()], [mg + q(), H - mg + q()]])
        c = math.radians(s.get("giro", 0)); cc = np.float32([W / 2, H / 2]); dst = (dst - cc) @ np.float32([[math.cos(c), math.sin(c)], [-math.sin(c), math.cos(c)]]) + cc
        a = np.zeros((H, W), np.uint8); cv2.fillPoly(a, [dst.astype(np.int32)], 255, cv2.LINE_AA)
        f = B.papel(W, H, s.get("papel", "#efe6c8"), 3, fibra=.16).copy(); B.over(f, im, a)
        cv2.polylines(f, [dst.astype(np.int32)], True, (24, 18, 22), max(int(.009 * U), 3), cv2.LINE_AA)
    else:
        f = im
    for c in s.get("rotulos", []):
        if c.get("f", 0) <= i < c.get("hasta", 9999):
            u = B.ease((i - c.get("f", 0)) / 4.0, "back"); t = c.get("tiembla", 0); r = random.Random(k * 31 + j)
            B.pon_caja(f, rotulo(c["txt"], c.get("px", .2) * U, c.get("fill", "#f2ead2"), fnt=c.get("fnt", "Bangers")), c["x"] + r.uniform(-t, t), c["y"] + r.uniform(-t, t),
                       c.get("rz", -6) + r.uniform(-t, t) * 200, .6 + .4 * u)
    for c in s.get("cajas", []):
        if c.get("f", 0) <= i < c.get("hasta", 9999):
            u = B.ease((i - c.get("f", 0)) / 4.0, "back")
            B.pon_caja(f, B.caja_texto(c["txt"], int(c.get("px", .062) * U), c.get("fill", "#d9992b"), fnt=c.get("fnt", "Bangers")), c["x"], c["y"], c.get("rz", -3), .6 + .4 * u)
    return f

SHOTS = {"ce_vineta": ce_vineta, "ce_periodicos": ce_periodicos, "ce_emblema": ce_emblema, "ce_pagina": ce_pagina, "ce_tarjeta_gira": ce_tarjeta_gira,
         "ce_tipo_video": ce_tipo_video, "ce_visor": ce_visor, "ce_laser": ce_laser, "ce_palabra_luz": ce_palabra_luz,
         "ce_retrato": ce_retrato, "ce_glitch": ce_glitch, "ce_mosaico": ce_mosaico, "ce_titulo_detras": ce_titulo_detras,
         "ce_cierre": ce_cierre}
GFX, TRANS, POST = {}, {}, {}
