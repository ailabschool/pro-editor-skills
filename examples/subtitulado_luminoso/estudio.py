"""Los dos planos del estudio (escena sl_estudio), con su encuadre para 9:16 y para 16:9. Lo usan build_edl.py y build_edl_ailab.py."""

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
