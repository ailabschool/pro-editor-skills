"""Duelo de ajedrez, 60 fps: una frase enorme DETRÁS de la persona, pegada a la pared mientras la cámara se mueve.
    python3 build_edl.py                    -> edl.json      (16:9)
    python3 build_edl.py --formato 9:16     -> edl_916.json  (9:16, recompuesto: la frase en dos renglones)
    python3 build_edl.py ailab [--formato 16:9]  -> edl_ailab.json / edl_ailab_169.json  (corte de 11 s, naranja y cierre con llamado)
    python3 ../../kit/proedit.py edl.json salida.mp4
Para tu video cambia solo PLANOS: clip, segundo de entrada, duración y frase. Lo demás son las medidas del estilo."""
import json, sys

NEUTRO = {"vignette": 0, "grain": 0, "bloom": 0, "soft": 0, "ca": 0, "cap": 1}      # el rojo llega puro
ROJO = "#ff0000"
LOOK = {"mix": .30, "exposicion": 1.03, "vineta": .42}                               # un solo etalonaje para todo el rodaje
LUZ = {"halo": .13, "borde": .42, "radio": .04}                                     # la letra alumbra pared y filo del pelo
MATE = {"modelo": "multiclase", "sombras": .55, "limpia": True, "tiempo": True, "contorno": .003, "umbral": .42, "rampa": .12, "suaviza": .001}

# arranque: la frase ya está en el cuadro 0 (sirve de portada), se apaga y vuelve con el parpadeo medido
PORTADA = [[9, "color", 1, 0], [2, "off", 0, 0], [1, "in", .3, .010], [1, "in", 1, .003], [1, "in", .25, .010], [1, "in", .55, .005],
           [1, "in", 1, 0], [5, "color", 1, 0], [6, "in", 1, 0], [0, "color", 1, 0]]
SECO = [[1, "in", .5, .008], [2, "in", 1, 0], [0, "color", 1, 0]]                   # palabras sueltas: un golpe blanco y ya

def didona(t, caja, **k):
    return dict({"texto": t, "fuente": "didona", "peso": 900, "optico": 11, "tracking": .05, "caja": caja, "color": ROJO}, **k)

def sans(t, caja, **k):
    return dict({"texto": t, "fuente": "sans", "caja": caja, "color": ROJO}, **k)

# lo que el modelo confunde con la persona porque también es negro: la estatua junto al brazo y el respaldo de la silla
FUERA = {"h_mano": [{"poli": [[.25, 0], [.45, 0], [.458, .25], [.43, .33], [.25, .35]], "a": 2.05},
                    {"poli": [[.25, 0], [.45, 0], [.458, .25], [.43, .33], [.25, .35]], "de": 2.78},
                    [[.585, 0], [.588, .20], [.603, .235], [.613, .28], [.632, .38], [.68, .47], [.705, .53], [.73, .60], [1, .60], [1, 0]]],
         "h_prisa": [[[.62, 0], [1, 0], [1, .52], [.62, .52]]],                     # ella está de espaldas, casi negra: la letra se queda a la vista
         "m_mesa": [[[.2, 0], [.545, 0], [.515, .09], [.505, .16], [.507, .24], [.515, .31], [.525, .36], [.50, .385], [.2, .385]]]}

def plano(src, dur, cam, zona=None, ini=0.0, frases=(), **k):
    p = {"scene": "tb_plano", "dur": dur, "src": f"src/{src}.mp4", "in": ini, "plate_cam": cam, "etalonaje": LOOK}
    if frases:
        p.update(ancla=1.0, luz=LUZ, mascara=dict(MATE, zona=zona, **({"quita": FUERA[src]} if src in FUERA else {}), **({"umbral": .56} if src == "h_mano" else {})), frases=list(frases))
    return dict(p, **k)

def horizontal():
    cal = lambda t, x, y, en, **k: dict({"texto": t, "estilo": "caligrafica", "x": x, "y": y, "alto": .09, "grosor": .008, "start": en, "estados": "sub", "detras": False}, **k)   # la frase va detrás; el renglón chico, delante: se lee entero
    fina = lambda t, x, y, en: {"texto": t, "estilo": "sans", "x": x, "y": y, "alto": .05, "detras": False, "start": en, "estados": [[4, "in", .4, .004], [3, "in", 1, 0], [3, "off", 0, 0], [0, "in", 1, 0]]}
    return [
        # la cabeza cae en el hueco entre las dos palabras: cada una es una frase aparte, con la misma escala de letra
        plano("h_mano", 204, {"s": [1.10, 1.14], "x": -.045, "y": .05}, [.24, 0, .76, .92], .25, [
            didona("NADIE", [.045, .085, .395, .545], start=0, dur=204, estados=PORTADA, sub=cal("en la última jugada", .047, .63, 62)),
            didona("PIERDE", [.55, .085, .96, .545], start=0, dur=204, estados=PORTADA)]),
        plano("mano_pieza", 44, {"s": [1.0, 1.05]}, ini=.35),
        plano("reloj", 26, {"s": [1.12, 1.16]}),
        plano("m_retrato", 170, {"s": [1.02, 1.06], "x": -.245}, [.12, 0, 1, 1], .45, [
            didona("SE", [.055, .10, .175, .57], start=10, dur=160, estados="auto"),
            didona("PIERDE", [.555, .10, .96, .57], start=10, dur=160, estados="auto", sub=cal("mucho antes", .56, .66, 46))], sombra_x=[.65, .84]),
        plano("mano_alfil", 46, {"s": [1.08, 1.14]}, ini=.55),
        plano("h_prisa", 138, {"s": [1.0, 1.03]}, [0, 0, 1, 1], .3, [
            sans("LA", [.05, .13, .275, .46], start=4, dur=134, estados="golpe", sub=fina("JUEGA EN TU CONTRA.", .055, .545, 30)),
            sans("PRISA", [.435, .13, .95, .46], start=4, dur=134, estados="golpe")]),      # sin la P se leería «la risa»
        plano("h_ojos", 92, {"s": [1.0, 1.04]}, ini=.55),
        plano("m_mesa", 176, {"s": [1.08, 1.12], "x": .11, "y": .04}, [.27, 0, .80, .94], 1.0, [
            didona("EL QUE ESPERA", [.055, .085, .93, .55], start=14, dur=162, estados="tras_hueco", sub=cal("también está jugando", .056, .64, 44))]),
        plano("m_piensa", 38, {"s": [1.0, 1.02]}, [.12, 0, 1, 1], .1, [sans("MIRA", [.05, .14, .93, .56], start=0, dur=38, estados=SECO)]),
        plano("h_perfil", 38, {"s": [1.0, 1.02]}, [.05, 0, 1, 1], 2.0, [sans("PIENSA", [.04, .16, .95, .50], start=0, dur=38, estados=SECO)]),
        plano("m_mueve", 48, {"s": [1.0, 1.03]}, [0, 0, 1, 1], .6, [sans("MUEVE", [.195, .15, .73, .48], start=0, dur=48, estados=SECO)]),
        plano("mano_reloj", 34, {"s": [1.06, 1.12]}, ini=.35),
        plano("h_turno", 152, {"s": [1.0, 1.0]}, [0, 0, .8, 1], .5, [
            didona("TU TURNO", [.075, .09, .925, .60], start=12, dur=140, estados="auto")]),
        {"scene": "tb_cierre", "dur": 96, "clean": True, "lineas": [{"texto": "AI LAB SCHOOL", "fuente": "ExtraBold", "x": .5, "y": .517, "alto": .032, "start": 1, "cada": 1.8}]},
    ]

def vertical():
    """Mismo rodaje, otra composición: la toma baja, arriba nace del negro y la frase va en UN renglón con las letras igual de altas y
    angostas que en horizontal; la cabeza le tapa el pie. Con la persona llenando el ancho, la frase al centro sería invisible."""
    cal = lambda t, en, **k: dict({"texto": t, "estilo": "caligrafica", "x": .5, "ancla": "c", "y": .725, "alto": .046, "grosor": .008, "start": en, "estados": "sub", "detras": False}, **k)
    fina = lambda t, en: {"texto": t, "estilo": "sans", "x": .5, "ancla": "c", "y": .715, "alto": .024, "detras": False, "start": en, "estados": [[4, "in", .4, .004], [3, "in", 1, 0], [3, "off", 0, 0], [0, "in", 1, 0]]}
    C, S = [.06, .135, .94, .305], [.02, .28]
    return [
        plano("h_mano", 204, {"s": [1.0, 1.04], "x": .0, "y": .165}, [.24, 0, .76, .92], .25, [
            didona("NADIE PIERDE", C, start=0, dur=204, estados=PORTADA, sub=cal("en la última jugada", 62))], sombra=S),
        plano("mano_pieza", 44, {"s": [1.0, 1.05], "x": .25}, ini=.35),
        plano("reloj", 26, {"s": [1.0, 1.04]}),
        plano("m_retrato", 170, {"s": [1.0, 1.04], "x": -.26, "y": .20}, [.12, 0, 1, 1], .45, [
            didona("SE PIERDE", C, start=10, dur=160, estados="auto", sub=cal("mucho antes", 46, x=.71, y=.70))], sombra=S),
        plano("mano_alfil", 46, {"s": [1.0, 1.05]}, ini=.55),
        plano("h_prisa", 138, {"s": [1.0, 1.03], "x": .46, "y": .12}, [0, 0, 1, 1], .3, [
            sans("LA PRISA", [.06, .145, .94, .275], start=4, dur=134, estados="golpe", sub=fina("JUEGA EN TU CONTRA.", 30))], sombra=S),
        plano("h_ojos", 92, {"s": [1.0, 1.04], "x": .1}, ini=.55),
        plano("m_mesa", 176, {"s": [1.0, 1.04], "x": -.22, "y": .165}, [.27, 0, .80, .94], 1.0, [
            didona("EL QUE ESPERA", C, start=14, dur=162, estados="tras_hueco", sub=cal("también está jugando", 44))], sombra=S),
        plano("m_piensa", 38, {"s": [1.0, 1.02], "x": -.12, "y": .255}, [.12, 0, 1, 1], .1, [sans("MIRA", [.07, .135, .93, .285], start=0, dur=38, estados=SECO)], sombra=[.08, .36]),
        plano("h_perfil", 38, {"s": [1.0, 1.02], "x": -.10, "y": .20}, [.05, 0, 1, 1], 2.0, [sans("PIENSA", [.06, .14, .94, .295], start=0, dur=38, estados=SECO)], sombra=S),
        plano("m_mueve", 48, {"s": [1.0, 1.03], "x": -.78, "y": .18}, [0, 0, 1, 1], .6, [sans("MUEVE", [.06, .14, .94, .30], start=0, dur=48, estados=SECO)], sombra=S),
        plano("mano_reloj", 34, {"s": [1.0, 1.05], "x": .1}, ini=.35),
        plano("h_turno", 152, {"s": [1.0, 1.0], "x": .30, "y": .06}, [0, 0, .8, 1], .5, [
            didona("TU TURNO", [.06, .135, .94, .33], start=12, dur=140, estados="auto")], sombra=[0, .2]),
        {"scene": "tb_cierre", "dur": 96, "clean": True, "lineas": [{"texto": "AI LAB SCHOOL", "fuente": "ExtraBold", "x": .5, "y": .51, "alto": .018, "start": 1, "cada": 1.8}]},
    ]

def edl(formato="16:9", ailab=False):
    v = formato == "9:16"
    sh = vertical() if v else horizontal()
    if ailab:                                                   # corte corto: gancho, giro, mirada y llamado; naranja en lugar de rojo
        N = "#ff7a1a"
        sh = json.loads(json.dumps([sh[0], sh[1], sh[2], sh[3], sh[6]]).replace(ROJO, N))
        sh.append({"scene": "tb_cierre", "dur": 150, "clean": True, "lineas": [
            {"texto": "COMENTA «IA»", "fuente": "black", "x": .5, "y": .47 if v else .49, "alto": .03 if v else .053, "color": N, "start": 1, "cada": 2.6},
            {"texto": "y síguenos: AI Lab School", "fuente": "SemiBold", "x": .5, "y": .52 if v else .58, "alto": .014 if v else .025, "start": 40, "cada": 1.5}]})
    return {"w": 1080 if v else 1920, "h": 1920 if v else 1080, "fps": 60, "finish": NEUTRO, "shots": sh}

if __name__ == "__main__":
    f = sys.argv[sys.argv.index("--formato") + 1] if "--formato" in sys.argv else None
    if "ailab" in sys.argv:
        e, out = edl(f or "9:16", True), "edl_ailab_169.json" if f == "16:9" else "edl_ailab.json"
    else:
        e, out = edl(f or "16:9"), "edl_916.json" if f == "9:16" else "edl.json"
    json.dump(e, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1); print(out)
