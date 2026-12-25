"""Los planos del estudio, con su encuadre para 9:16 y para 16:9. Lo usan build_edl.py y build_edl_ailab.py.
  general()  mesa larga por capas (escena sl_estudio): deja libre la zona de los gráficos
  persona()  la conductora, FILMADA: es lo que hace que parezca un programa y no una lámina
  medio()    lo mismo armado con una foto recortada; solo por si no tienes clip (se nota quieto)"""

# clip: (cx, cy, escala) = punto de la toma que queda al centro, en 9:16 y en 16:9
ENCUADRE = {"medio":  ("src/conductora_medio.mp4",  (.49, .50, 1.00), (.44, .50, 1.00)),
            "cerca":  ("src/conductora_cerca.mp4",  (.52, .50, 1.00), (.40, .50, 1.00)),
            "sonrie": ("src/conductora_sonrie.mp4", (.52, .50, 1.00), (.36, .50, 1.12))}

def persona(dur, plano, ini=0.0, v169=False, empuje=.03, aprieta=1.0, **k):
    """Plano filmado de la conductora con la luz del reel: gris azulado, costados hundidos y el tercio de abajo en negro, que es
    donde vive el subtítulo. Escucha y reacciona: la voz es de fuera de cuadro. aprieta > 1 cierra el encuadre."""
    src, v, h = ENCUADRE[plano]
    cx, cy, z = h if v169 else v
    z *= aprieta
    W, H = (1920, 1080) if v169 else (1080, 1920)
    def xy(q):
        w, a = q * max(W, H * 16 / 9), q * max(H, W * 9 / 16)
        lx, ly = (w - W) / 2, (a - H) / 2
        return max(-lx, min(lx, (.5 - cx) * w)) / W, max(-ly, min(ly, (.5 - cy) * a)) / H
    a, b = xy(z), xy(z + empuje)
    s = {"src": src, "in": ini, "dur": dur, "look": "none", "cam": {"s": [z, z + empuje], "x": [a[0], b[0]], "y": [a[1], b[1]]},
         "post": [{"type": "sl_etalon", "pre": True, "saturacion": .62, "ganancia": .98 if v169 else (1.2 if plano == "medio" else 1.05), "negro": -9, "tinte": [1.07, 1.0, .95], "lateral": .52 if v169 else .34,
                   "abajo": [.62, 1.06] if v169 else [.50, .84], "abajo_min": .06}]}
    s["post"] += k.pop("post", [])
    s.update(k)
    return s

def general(dur, zoom, v169=False, **k):
    """Mesa larga con dos personas de perfil; el tercio de arriba (o la izquierda en 16:9) queda libre para los gráficos."""
    fig = lambda n, x, a, y, z, r: {"src": f"src/{n}.webp", "x": x, "y": y, "alto": a, "z": z, "refleja": r}
    if v169:
        capas = [fig("izquierda", .565, .25, .752, .5, .5), fig("derecha", .862, .25, .752, .5, .5), fig("mesa", .714, .215, .757, .55, .4)]
        s = {"scene": "sl_estudio", "dur": dur, "piso": .742, "cx": .62, "cy": .70, "capas": capas}
    else:
        capas = [fig("izquierda", .225, .150, .618, .5, .5), fig("derecha", .775, .150, .618, .5, .5), fig("mesa", .5, .130, .622, .55, .4)]
        s = {"scene": "sl_estudio", "dur": dur, "piso": .612, "cy": .5, "capas": capas}
    capas[0]["vaiven"], capas[1]["vaiven"] = .5, .45
    s.update(zoom=zoom, ease="out", post=[{"type": "sl_etalon", "pre": True, "saturacion": .8, "ganancia": 1.0, "negro": -3, "lateral": .30,
                                           **({"abajo": [.80, 1.0]} if v169 else {})}])
    s["post"] += k.pop("post", [])
    s.update(k)
    return s

def medio(dur, zoom=(1.0, 1.03), v169=False, cerca=False, **k):
    """Medio cuerpo con el micrófono en primer término. cerca=True: encuadre más cerrado para el remate."""
    per = {"src": "src/persona.webp", "z": .35, "respira": .0022, "luz": .66}
    mic = {"src": "src/micro.webp", "z": .95, "luz": .85, "vaiven": .12}
    if v169:
        per.update({"x": .80, "y": 1.34, "alto": 1.36} if not cerca else {"x": .775, "y": 1.62, "alto": 1.66})
        mic.update({"x": .165, "y": .86, "alto": .37} if not cerca else {"x": .115, "y": .99, "alto": .43})
    else:
        per.update({"x": .60, "y": .90, "alto": .91} if not cerca else {"x": .60, "y": 1.06, "alto": 1.09})
        mic.update({"x": -.46, "y": .545, "alto": .235} if not cerca else {"x": -.55, "y": .645, "alto": .27})
    s = {"scene": "sl_estudio", "plano": "medio", "dur": dur, "lado": .42 if v169 else .25, "zoom": list(zoom), "ease": "linear", "deriva": [-.012, .006],
         "cx": .62, "cy": .25, "capas": [per, mic], "polvo": .7,
         "post": [{"type": "sl_etalon", "pre": True, "saturacion": .92, "ganancia": .92, "lateral": .30, "abajo": [.80, 1.05] if v169 else [.50, .86]}]}
    s["post"] += k.pop("post", [])
    s.update(k)
    return s
