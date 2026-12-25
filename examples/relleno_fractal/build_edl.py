"""«¿Qué ves cuando cierras los ojos?»: relleno fractal sobre gente filmada. Escribe edl_169.json, edl_916.json y edl.json (3:2).
  python3 ../../kit/material.py .            # baja y corta los clips (una vez)
  python3 build_edl.py                       # los tres formatos   ·   --formato 16:9 | 9:16 | 3:2 para uno
Cada plano se compone aparte para cada formato: `h(…, v=…)`. El ritmo de prendido y apagado es el medido en la referencia."""
import json, os, argparse
D = os.path.dirname(os.path.abspath(__file__))
FPS = 24
CICLO = ["R", "W", "L", "S", "C", "G", "P", "Z", "K"]          # mandala, marfil, cobre, abismo, cian, oro, lavanda, espiral, rosa

def patron(txt, fase=0):
    """'1111 00 111 0' -> estilo por cuadro: 1 = la siguiente textura del ciclo, 0 = apagado."""
    o, n = [], fase
    for c in txt.replace(" ", ""):
        o.append(CICLO[n % 9] if c == "1" else "-"); n += c == "1"
    return o

def hace(FMT):
    V = FMT == "9:16"
    v = lambda a, b: b if V else a
    W, H = {"3:2": (1620, 1080), "16:9": (1920, 1080), "9:16": (1080, 1920)}[FMT]
    px = v(.05, .033)
    planos = []
    def rel(txt, fase=0, **k):
        return dict({"secuencia": patron(txt, fase), "pluma": 1.0, "escala": 1.12}, **k)
    def txt(t, x, y, ini=0, dur=None, color="#f3efe6", **k):
        return dict({"type": "title", "text": t, "x": x, "y": y, "start": ini, "dur": dur or 999, "size": px, "weight": "Inter-Medium",
                     "tracking": -.02, "color": color, "fade_in": 2, "max_w": .84}, **k)
    def pon(dur, src, relleno=None, gfx=(), fin=None, **k):
        s = {"scene": "rf_toma", "dur": dur, "src": f"src/{src}.mp4", "look": "none", **k}
        if relleno: s["relleno"] = relleno
        s["gfx"] = [dict(g, dur=min(g["dur"], dur - g["start"])) for g in gfx]
        if fin: s["finish"] = fin
        planos.append(s)
    CLARO = {"vignette": 0, "grain": .018, "bloom": 0, "soft": .3, "ca": 0, "cap": 1}
    ROJO = {"stops": [[0, "#050101"], [.3, "#3a0e07"], [.62, "#a8482a"], [1, "#f6c9a2"]], "mix": .72, "gamma": 1.25}
    NOCHE = {"stops": [[0, "#03050b"], [.35, "#14283f"], [.7, "#4f7f9c"], [1, "#cfe6ea"]], "mix": .9, "gamma": 1.1}
    AZUL = {"stops": [[0, "#06080d"], [.3, "#12222e"], [.62, "#256478"], [1, "#4f9aa8"]], "mix": .93, "gamma": 1.0}
    MALVA = {"stops": [[0, "#08040a"], [.35, "#3a2233"], [.7, "#9a7280"], [1, "#e9d3cb"]], "mix": .8, "gamma": 1.0}
    # --- 1. el párpado (3 cuadros) y el ojo que se abre ya encendido
    ojo_en = dict(foco=[.58, .40], en=v([.46, .5], [.5, .46]))
    pon(3, "r_parpado", **{"in": .5}, encuadre={"foco": [.375, .305], "en": v([.46, .5], [.5, .46]), "zoom": v([4.4, 4.4], [2.7, 2.7])}, color=ROJO,
        sombra={"x": v(.36, .4), "y": .5, "r": .75, "k": 1.0}, mascara={"modo": "circulo", "cx": .5, "cy": .5, "r": .01})
    pon(33, "r_ojo", rel("1" * 33, 2, limbo={"k": .55, "px": 16}, escala=1.0), **{"in": 1.0, "speed": .8},
        mascara={"modo": "ojo", "cx": .58, "cy": .40, "r": .13, "pupila": .36}, encuadre=dict(ojo_en, zoom=v([2.0, 2.12], [1.28, 1.36])), color=ROJO,
        sombra={"x": v(.52, .46), "y": .5, "r": v(.62, .7), "k": 1.0}, gfx=[txt("¿Qué ves", .5, v(.87, .7), 10)])
    # --- 2. perfil sobre blanco
    pon(20, "r_perfil", rel("1" * 20, 5, pluma=1.6, borde={"color": "#fbf9fb", "k": .4, "px": 8}), **{"in": 2.45, "speed": .9}, fondo="#fbf9fb", sujeto="#0a0a0c",
        mascara={"modo": "umbral", "thr": 120, "inv": True, "mayor": 1, "zona": [.43, 0, 1, 1], "cierra": 6},
        encuadre={"foco": [.66, .5], "en": v([.6, .5], [.5, .6]), "zoom": v([.98, 1.0], [.5, .515])}, fin=CLARO,
        gfx=[txt("cuando cierras", v(.2, .5), v(.5, .24), 0, color="#17161a")])
    # --- 3. manos sobre negro
    pon(24, "r_manos", rel("1" * 24, 1), **{"in": 1.6}, fondo={"tipo": "estrellas", "cx": .5, "cy": .42, "brillo": 30}, sujeto="#050506",
        mascara={"modo": "umbral", "thr": 95, "inv": True, "mayor": 2}, encuadre={"foco": [.55, .62], "en": v([.5, .62], [.5, .6]), "zoom": v([1.0, 1.04], [.53, .55])},
        gfx=[txt("los ojos?", .5, v(.13, .2), 0)])
    # --- 4. la cara, sin efecto: respiro
    pon(34, "r_cara", **{"in": .4}, mascara={"modo": "multiclase", "clases": [1, 2, 3, 4], "mayor": 1, "afina": True},
        relleno=rel("0" * 34), encuadre={"foco": [.5, .45], "en": v([.5, .47], [.5, .45]), "zoom": v([1.12, 1.18], [1.0, 1.05])}, color=MALVA,
        gfx=[txt("Negro,", v(.2, .5), v(.5, .69), 4), txt("no es.", v(.82, .5), v(.5, .735), 14)])
    pon(26, "r_cara", rel("1111 0 11111 00 1111 0 111111111", 3), **{"in": 1.9}, mascara={"modo": "multiclase", "clases": [3], "mayor": 1, "afina": True, "cierra": 9},
        encuadre={"foco": [.5, .45], "en": v([.5, .47], [.5, .45]), "zoom": v([1.18, 1.22], [1.05, 1.08])}, color=MALVA)
    # --- 5. contraluz con el sol hecho luna: tiene nombre
    HALO = "111111111 0 1111 0 111 000 111 000 111 00000000"
    pon(42, "r_sol", rel(HALO, 0), **{"in": .3}, mascara={"modo": "umbral", "thr": 70, "inv": True, "mayor": 1, "zona": [.35, 0, 1, 1], "cierra": 4}, color=NOCHE,
        encuadre={"foco": [.5, .5], "en": [.5, .5], "foco_fin": v([.5, .5], [.56, .5]), "zoom": v([1.0, 1.05], [1.0, 1.04])},
        gfx=[txt("Se llaman", v(.24, .5), v(.87, .19), 2, 10, color="#ffffff"), txt("fosfenos.", v(.24, .5), v(.85, .19), 12, color="#ffffff", size=px * 2, weight="Inter-SemiBold")])
    # --- 6. el cuarto: no entra luz
    pon(48, "r_cuarto", rel("0" * 22 + "1111 00 11111 0 11111111", 4), **{"in": 1.0}, mascara={"modo": "multiclase", "clases": [1, 2, 3, 4, 5], "mayor": 1, "aclara": .55}, color=MALVA,
        encuadre={"foco": [.5, .5], "en": [.5, .5], "zoom": v([1.0, 1.06], [1.0, 1.05])},
        gfx=[txt("La luz no viene", v(.115, .74), v(.47, .17), 0, 23, color=v("#f3efe6", "#1a1118")), txt("de afuera.", v(.115, .74), v(.53, .205), 6, 17, color=v("#f3efe6", "#1a1118")),
             txt("La enciendes tú.", v(.115, .74), v(.5, .185), 24, color=v("#f3efe6", "#1a1118"))])
    # --- 7. ráfaga
    for k, (src, ini, m, enc, fo) in enumerate([
        ("r_corre", .8, {"modo": "umbral", "thr": 90, "inv": True, "mayor": 1}, {"foco": [.42, .5], "en": [.5, .5], "zoom": [1.0, 1.0]}, None),
        ("r_manos", 5.2, {"modo": "umbral", "thr": 95, "inv": True, "mayor": 2}, {"foco": [.5, .55], "en": [.5, .55], "zoom": v([1, 1], [.62, .62])}, "#050506"),
        ("r_perfil", 2.4, {"modo": "umbral", "thr": 120, "inv": True, "mayor": 1, "zona": [.43, 0, 1, 1], "cierra": 6}, {"foco": v([.72, .5], [.66, .5]), "en": [.5, .55], "zoom": v([1.0, 1.0], [.54, .54])}, "#fbf9fb"),
        ("r_manos", 9.0, {"modo": "umbral", "thr": 95, "inv": True, "mayor": 2}, {"foco": [.5, .6], "en": [.5, .6], "zoom": v([1, 1], [.62, .62])}, "#050506")]):
        x = {"fondo": fo} if fo else {"color": NOCHE}
        pon(6, src, rel("111111", k * 2), **{"in": ini}, mascara=m, encuadre=enc, fin=CLARO if fo == "#fbf9fb" else None, **x)
    # --- 8. destello de 1 cuadro y el campo: se van apagando
    campo = dict(mascara={"modo": "multiclase", "clases": [4], "mayor": 1, "cierra": 7}, color=AZUL)
    enc = {"foco": [.52, .5], "en": [.5, .5], "zoom": v([1.0, 1.0], [1.0, 1.0])}
    pon(1, "r_campo", **{"in": 2.95}, invierte=True, destello={"cx": .5, "cy": .45, "r": .1, "k": 1.0}, relleno=rel("0"), encuadre=enc, **campo)
    CAMPO = "1111 00 11111 00 1111 0000 11111 0000 1111 0000000 11111 00000000 111 00000000000 111 " + "0" * 37
    pon(117, "r_campo", rel(CAMPO, 7), **{"in": 3.0, "speed": 1.2}, encuadre=enc, gfx=[
        txt("Abres los ojos y se van.", .5, v(.09, .155), 14, 42), txt("Nadie más ha visto", .5, v(.09, .155), 68, 18), txt("los tuyos.", .5, v(.09, .155), 86)], **campo)
    edl = {"w": W, "h": H, "fps": FPS, "finish": {"vignette": .35, "grain": .03, "bloom": .12, "soft": .4, "ca": 0, "cap": .97}, "shots": planos}
    for s in planos:
        s["dur"] = int(s["dur"])
    n = {"3:2": "edl.json", "16:9": "edl_169.json", "9:16": "edl_916.json"}[FMT]
    json.dump(edl, open(os.path.join(D, n), "w"), indent=1, ensure_ascii=False)
    print(n, sum(s["dur"] for s in planos), "cuadros", round(sum(s["dur"] for s in planos) / FPS, 2), "s")

if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("--formato", choices=["3:2", "16:9", "9:16"]); f = a.parse_args().formato
    for x in [f] if f else ["16:9", "9:16", "3:2"]:
        hace(x)
