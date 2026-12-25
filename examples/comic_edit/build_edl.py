"""comic-edit · «La que contesta»: montaje estilo cómic con gente filmada (24 fps, 18 s).
  python3 ../../kit/material.py .                       baja los clips y calcula los mates (una vez)
  python3 build_edl.py [--ailab] [--formato 16:9|9:16]  -> edl.json · edl_916.json · edl_ailab.json · edl_ailab_916.json (sin argumentos, los cuatro)
Cada formato se compone aparte: `d(horizontal, vertical)`."""
import json, os, sys
D = os.path.dirname(os.path.abspath(__file__))

def hace(AILAB, FMT):
    V = FMT == "9:16"; d = lambda a, b: b if V else a
    ROJO, AZUL, OCRE, TEAL, CREMA = ("#c9560f", "#1c1a19", "#f2ead8", "#7d6a55", "#efe6d4") if AILAB else ("#b3221c", "#1c3f8a", "#d9992b", "#1f6a6e", "#efe6c8")
    CAJA, FT, FR, FX = ("#fff6e6", "Black", "ExtraBold", "Black") if AILAB else ("#d9992b", "Anton", "Bangers", "Bangers")
    s = lambda n: f"src/{n}.mp4"; m = lambda n: f"src/{n}_matte.mp4"
    def caja(t, x, y, f=0, hasta=9999, rz=-3, px=.062, fill=None):
        return {"txt": t, "x": x, "y": y, "f": f, "hasta": hasta, "rz": rz, "px": px * d(1, .92), "fill": fill or CAJA, "fnt": FR}
    def rot(t, x, y, f=0, hasta=9999, rz=-8, px=.24, fill="#f2ead2", tiembla=.004):
        return {"txt": t, "x": x, "y": y, "f": f, "hasta": hasta, "rz": rz, "px": px, "fill": fill, "fnt": FX, "tiembla": tiembla}
    def vin(dur, src, matte=True, **k):
        e = {"scene": "ce_vineta", "dur": dur, "src": s(src), "contorno": [ROJO], "marco": .035, **k}
        if matte: e["matte"] = m(src)
        return e
    def g(f, src=None, matte=True, **k):
        e = {"f": f, **k}
        if src: e["src"] = s(src); e["matte"] = m(src) if matte else None; e.setdefault("in", 0)
        return e
    CER, CER2 = d("c_cabina", "c_cerca2"), d("c_frente2", "c_cerca2")
    P = []
    # 1 · suena
    P.append(vin(26, "c_telefono", False, fondo=OCRE, osc=.12, zoom=1.0, cx=d(.5, .50), cy=.5, giro=-1, golpes=[
        g(6, fondo=AZUL, zoom=1.12), g(12, fondo=ROJO, osc=.10, zoom=1.24), g(18, fondo=OCRE, zoom=1.4), g(22, fondo="bn", zoom=1.5)],
        rotulos=[rot("RIIING", d(.30, .5), d(.30, .24), 0, px=d(.27, .30)), rot("RIIING", d(.70, .54), d(.74, .70), 15, rz=5, px=d(.20, .22), fill=OCRE if not AILAB else "#ff7a1a")]))
    # 2 · dónde y a qué hora
    P.append(vin(22, "c_letrero", False, fondo="bn", cx=.5, cy=d(.13, .5), zoom=1.0, golpes=[g(8, fondo=AZUL, zoom=1.12), g(15, "c_cabina", fondo=TEAL, cy=d(.42, .5))],
        cajas=[caja("3:12 A.M.", d(.2, .33), d(.82, .74), 2)]))
    # 3 · nadie
    P.append(vin(18, "c_telefono", False, fondo="bn", zoom=1.1, cx=.55, cy=.45, giro=1.2, golpes=[g(6, fondo=ROJO, osc=.10, zoom=1.3), g(12, fondo=AZUL, zoom=1.55)],
        cajas=[caja("NADIE CONTESTA.", d(.32, .5), d(.2, .24), 3, rz=-5)]))
    # 4 · ella
    P.append(vin(34, "c_frente", fondo=ROJO, contorno=[OCRE], osc=.16, cx=d(.60, .53), cy=d(.47, .5), zoom=d(1.45, 1.0), desfase=[-.02, 0], golpes=[
        g(6, fondo=AZUL, contorno=[ROJO], zoom=d(1.55, 1.15)), g(12, fondo="bn", contorno=[ROJO], zoom=d(1.66, 1.3)), g(17, "c_oido", fondo=OCRE, contorno=[AZUL], zoom=1.15, cx=d(.5, .50), cy=.5), g(23, fondo=TEAL, contorno=[ROJO], zoom=1.3, **{"in": .6}), g(29, fondo=AZUL, contorno=[OCRE], zoom=1.45)],
        cajas=[caja("SALVO ELLA.", d(.8, .5), d(.82, .74), 8, rz=3)]))
    # 5 · página: lo que no hace
    cen = [(.26, .26), (.745, .26), (.26, .74), (.745, .74)]; z = d(2.0, 3.55)
    cam = []
    for n, (x, y) in enumerate(cen):
        cam += [{"f": n * 20, "cx": x, "cy": y, "s": z, "rz": [-3, 4, 3, -4][n], "rx": 6, "ease": "out"}, {"f": n * 20 + 15, "cx": x + .008, "cy": y + .01, "s": z * 1.07, "rz": [-4, 6, 5, -5][n], "rx": 6, "ease": "linear"}]
    cam += [{"f": 90, "cx": .5, "cy": .5, "s": d(1.0, 1.9), "rz": 0, "rx": 0, "ease": "inout"}, {"f": 96, "cx": .5, "cy": .5, "s": d(.98, 1.86), "rz": 0, "rx": 0}]
    r4 = [[.03, .04, .49, .48], [.52, .04, .97, .48], [.03, .52, .49, .96], [.52, .52, .97, .96]]
    P.append({"scene": "ce_pagina", "dur": 97, "pagina": d([2880, 1620], [1620, 2880]), "papel": CREMA, "cada": 2, "dof": 0, "vinetas": [
        {"rect": r4[0], "src": s("c_baja"), "matte": m("c_baja"), "in": 0, "fondo": AZUL, "celda": 15, "contorno": [ROJO], "cx": .5, "cy": .5, "zoom": 1.1, "borde": .008},
        {"rect": r4[1], "src": s("c_frente2"), "matte": m("c_frente2"), "fondo": "bn", "celda": 15, "contorno": [ROJO], "cx": d(.5, .53), "cy": .5, "zoom": 1.05, "borde": .008},
        {"rect": r4[2], "src": s(CER), **({"matte": m(CER)} if V else {}), "fondo": OCRE, "celda": 15, "contorno": [AZUL], "cx": .5, "cy": d(.36, .4), "zoom": 1.0, "borde": .008},
        {"rect": r4[3], "src": s("c_oido"), "matte": m("c_oido"), "in": 1.4, "fondo": ROJO, "osc": .14, "celda": 15, "contorno": [OCRE], "cx": d(.5, .52), "cy": .5, "zoom": 1.1, "borde": .008}],
        "cajas": [caja("NO VUELA.", .16, d(.43, .42), 3, px=d(.036, .026)), caja("NO LEVANTA COCHES.", d(.84, .745), d(.43, .42), 23, rz=3, px=d(.036, .024)),
                  caja("NADIE LE PIDE FOTOS.", d(.36, .26), d(.91, .90), 43, rz=-4, px=d(.036, .022)), caja("PERO CONTESTA.", d(.84, .745), d(.91, .90), 63, rz=3, px=d(.040, .027), fill="#f2ead2")],
        "camara": cam})
    # 6 · quién llama
    for src, c, sb, t, cx, dx, ini in (("c_llama1", ROJO, AZUL, "NO PUEDE DORMIR", .34, .03, .4), ("c_llama2", AZUL, OCRE, "SE MUDÓ SOLO", .45, -.03, .3), ("c_llama3", TEAL, ROJO, "YA NO AGUANTA", .55, .03, .2)):
        P.append({"scene": "ce_retrato", "dur": 15, "src": s(src), "matte": m(src), "in": ini, "tinte": c, "osc": .16, "sombra": sb, "desfase": [dx, -.01], "cx": cx, "cy": .4, "zoom": d(1.2, 1.0),
                  "celda": 11, "entra": 4, "sale": 3, "etiqueta": {"txt": t, "x": d(.72 if cx < .5 else .24, .5), "y": d(.74, .72), "fill": CAJA, "fnt": FR, "f": 3, "px": d(.066, .07)}, "cam": {"s": [1.0, 1.05]}})
    # 7 · letras con ella dentro
    an = d(.52, .80)
    P.append({"scene": "ce_tipo_video", "dur": 66, "fondo": ROJO, "trama": .5, "cada": 2, "bloques": [
        {"lineas": ["NO TE DA", "CONSEJOS"], "fnt": FT, "src": s("c_frente"), "estira": 1, "tinte": ["#96786a", "#fff4dc"], "ancho": an, "claves": [
            {"f": 0, "x": d(.62, .5), "y": .62, "s": 1, "rz": -3}, {"f": 5, "x": d(.62, .5), "y": .5, "s": 1, "rz": -4, "ease": "out"}, {"f": 19, "x": d(.62, .5), "y": .49, "s": 1.05, "rz": -6, "ease": "linear"},
            {"f": 26, "x": d(.18, -.1), "y": .45, "s": .8, "rz": 12, "ry": 150, "a": .55, "ease": "inout"}, {"f": 44, "x": d(.12, -.3), "y": .46, "s": .8, "rz": 16, "ry": 156, "a": .5, "ease": "linear"}, {"f": 50, "x": -.4, "y": .5, "s": .8, "rz": 16, "ry": 160, "a": .3}]},
        {"lineas": ["NO TE", "INTERRUMPE"], "fnt": FT, "src": s("c_mira"), "estira": 1, "tinte": ["#6f8bc9", "#eaf1ff"], "ancho": an, "claves": [
            {"f": 21, "x": 1.3, "y": .7, "s": 1, "rz": 24, "ry": -50}, {"f": 27, "x": d(.55, .5), "y": .54, "s": 1, "rz": 7, "ry": -14, "ease": "out"}, {"f": 41, "x": d(.53, .5), "y": .54, "s": 1.06, "rz": 9, "ry": -10, "ease": "linear"},
            {"f": 48, "x": d(.16, -.1), "y": .6, "s": .8, "rz": 20, "ry": 145, "a": .55, "ease": "inout"}, {"f": 65, "x": d(.1, -.3), "y": .62, "s": .8, "rz": 22, "ry": 150, "a": .45}]},
        {"lineas": ["SE QUEDA", "EN LA LÍNEA"], "fnt": FT, "src": s("c_oido"), "estira": 1, "tinte": ["#c08f48", "#ffe6ae"], "ancho": an * 1.05, "claves": [
            {"f": 43, "x": 1.3, "y": .8, "s": 1, "rz": -26, "ry": -50}, {"f": 49, "x": d(.58, .5), "y": .52, "s": 1, "rz": -5, "ry": -8, "ease": "out"}, {"f": 65, "x": d(.58, .5), "y": .5, "s": 1.1, "rz": -7, "ry": -4, "ease": "linear"}]}]})
    # 8 · ráfaga: quien habla y quien oye
    R = [("c_llama1", ROJO, AZUL, .34), ("c_oido", "bn", ROJO, .5), ("c_llama2", AZUL, OCRE, .45), ("c_frente2", OCRE, AZUL, .5), ("c_llama3", TEAL, ROJO, .55), ("c_frente", ROJO, OCRE, .52), (CER2, AZUL, ROJO, .5)]
    P.append(vin(len(R) * 4 + 4, R[0][0], fondo=R[0][1], contorno=[R[0][2]], cx=R[0][3], cy=.42, zoom=1.15, golpe=.08, golpes=[
        g(4 * n, a, fondo=b, contorno=[c], cx=x, zoom=1.15 + .05 * n, **{"in": .5}) for n, (a, b, c, x) in enumerate(R) if n]))
    # 9 · su poder
    P.append({"scene": "ce_titulo_detras", "dur": 46, "src": s("c_frente2"), "matte": m("c_frente2"), "txt": "ESCUCHAR", "fnt": FT, "alto": d(.36, .25), "y": d(.27, .215), "cx": d(.5, .63), "cy": .5, "zoom": 1.0,
              "fondo": ["#0a0d1c", AZUL], "piso": CREMA, "degradado": ["#f2ead2", "#c9b98f"], "cambia": {"f": 24, "fondo": ["#2a0806", ROJO], "degradado": ["#f3d38a", OCRE]},
              "cam": {"s": [1.0, 1.05]}, "gfx": []})
    # 10 · el periódico
    P.append({"scene": "ce_tarjeta_gira", "dur": 32, "fondo": ROJO, "trama": .5, "cabecera": "AI LAB SCHOOL" if AILAB else "LA GACETA DE NOCHE", "titular": "NADIE SABE SU NOMBRE", "foto": s("c_vidrio"), "sub": "ÚLTIMA EDICIÓN · 3:12 A.M.", "llega": 15, "columnas": ["LA LLAMADA", "OTRA NOCHE", "SIN FOTO", "SE BUSCA"],
              "de": {"rz": -200, "s": .3, "x": .5, "y": .5}, "a": {"x": .5, "y": d(.72, .5), "s": d(1.28, 1.25), "rz": -5, "rx": 10, "ry": -4}, "resplandor": .15})
    # 11 · te toca
    P.append(vin(64, CER2, fondo="bn", contorno=[ROJO], cx=.5, cy=d(.38, .5), zoom=1.0, golpes=[
        g(10, fondo=AZUL, zoom=1.1), g(20, "c_telefono", False, fondo=ROJO, osc=.10, zoom=1.1, cx=.5, cy=.5), g(26, fondo="bn", zoom=1.25), g(30, fondo=AZUL, zoom=1.4),
        g(34, "c_oido", fondo=ROJO, contorno=[OCRE], osc=.14, zoom=1.1, cx=.5, cy=.5, **{"in": 2.4})],
        cajas=[caja("LA PRÓXIMA VEZ", d(.25, .5), d(.2, .22), 2, 34, rz=-4), caja("QUE SUENE,", d(.76, .5), d(.82, .74), 12, 34, rz=3)],
        rotulos=[rot("CONTESTA.", .5, d(.80, .73), 36, rz=-4, px=d(.24, .25), tiembla=0)]))
    edl = {"w": d(1920, 1080), "h": d(1080, 1920), "fps": 24, "finish": {"vignette": .22, "grain": .035, "bloom": .10, "soft": .35, "ca": .0010, "cap": 1.0}, "shots": [dict(p, look="none") for p in P]}
    n = ("edl_ailab" if AILAB else "edl") + ("_916" if V else "") + ".json"
    json.dump(edl, open(os.path.join(D, n), "w"), ensure_ascii=False, indent=1); t = sum(p["dur"] for p in P); print(n, t, "cuadros", round(t / 24, 1), "s")

if __name__ == "__main__":
    f = sys.argv[sys.argv.index("--formato") + 1] if "--formato" in sys.argv else None
    for a in ([True] if "--ailab" in sys.argv else [False] if f else [False, True]):
        for x in ([f] if f else ["16:9", "9:16"]):
            hace(a, x)
