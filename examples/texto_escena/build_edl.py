"""Ejemplo «texto que convive con la escena»: 17 muestras de 1.8 s del plugin te_texto_escena. 30 fps.

    python3 build_edl.py [--formato 16:9|9:16]   →  edl.json / edl_169.json y edl_916.json
    python3 ../../kit/proedit.py edl.json salida.mp4

Para usar una técnica en tu video copia su entrada de "gfx" al plano que quieras. Los planos con "mascara": "persona"
necesitan MediaPipe; cámbiala por "oscuro", "claro", "cielo" o "abajo:0.6" si no lo tienes.
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
D = 54
CREMA, ROJO, AMBAR = "#fff3d9", "#ff4631", "#ffc83d"          # una sola paleta para toda la pieza

def P(c, ini=0.3, s=(1.0, 1.05), x=0, y=0, dur=D, **k):
    """Plano de video. s: zoom de inicio y fin; x, y: encuadre fijo en fracción del cuadro."""
    d = {"src": "src/%s.mp4" % c, "dur": dur, "in": ini, "look": "none", "cam": {"s": list(s), "x": [x, x], "y": [y, y], "ease": "linear"}}
    d.update(k)
    return d

def edl(formato="16:9"):
    W, H = (1920, 1080) if formato == "16:9" else (1080, 1920)
    v = formato != "16:9"
    G = lambda t, **k: dict({"type": t, "start": 0, "dur": D}, **k)
    e = lambda h, ver: ver if v else h                        # valor según formato
    shots = [
        P("joven", 1.0, gfx=[G("te_hueca", texto="AHORRA", mascara="persona", y=e(.56, .37), alto=e(.5, .52))]),
        P("banquero", 1.0, gfx=[G("te_detras", texto="CONFÍA", mascara="persona", y=e(.42, .245), alto=.56, color=CREMA)]),
        P("nubes_atardecer", 0.3, s=e((1.02, 1.08), (1.12, 1.16)), y=e(-.24, -.055), gfx=[G("te_detras", texto="LEJOS", mascara="cielo", y=e(.58, .68), alto=.6, color=CREMA, velo=.1)]),
        P("mujer", 0.2, s=e((1.34, 1.4), (1.0, 1.04)), x=e(.12, .165), y=e(.17, 0), gfx=[G("te_orbita", texto="todo lo que hoy te rodea alguien lo decidió antes", cada=4, inicio=3, claves=["decidió"], acento=AMBAR,
                                                                      x=.5, y=e(.5, .335), radio=e(.36, .4))]),
        P("canon_aereo_desert_view", gfx=[G("te_rellena", texto="CAÑÓN", relleno=[ROJO, AMBAR, "#fff1c2"], alto=.62)]),
        {"src": "black", "color": "#efe7d8", "dur": D, "gfx": [G("te_rellena", texto="RÍO", relleno="src/rio_rapido_pinos.mp4", alto=.86, oscurece=0, sombra=.22, foco_y=.62)]},
        P("acantilado_excursionistas", gfx=[G("te_cruza", texto="el paisaje no cambia, cambia quien lo mira", cada=5, inicio=3, claves=["quien"], acento=AMBAR)]),
        P("risco_redwall_cielo", gfx=[G("te_escalera", niveles=["esto no es", "un", "MURO"], cada=6, inicio=3, y=e(.17, .2), acento=ROJO)]),
        P("joven", 4.0, s=e((1.38, 1.42), (1.0, 1.04)), x=e(.185, 0), y=e(.13, 0), gfx=[G("te_lista", lineas=["abrir la cuenta", "guardar cada semana", "no tocarla", "esperar"], cada=11, inicio=3, y=e(.33, .53), alto=e(.076, .082), acento=AMBAR)]),
        # un nombre por plano: el gráfico va en "gfx" del EDL y cruza los cuatro cortes
        P("canon_aereo_desert_view", 2.6, dur=14), P("risco_redwall_cielo", 2.0, dur=14, s=(1.2, 1.24)), P("acantilado_excursionistas", 1.6, dur=13, s=(1.3, 1.34)), P("rio_rapido_pinos", 1.0, dur=13),
        P("banquero", 4.0, gfx=[G("te_tachado", texto="nadie te lo va a explicar", cada=5, inicio=2, sale=16, acento=ROJO)]),
        P("canon_aereo_desert_view", 1.4, s=(1.3, 1.36), gfx=[G("te_descifra", texto="PACIENCIA", resuelve=20, inicio=2, cambia=4, acento=AMBAR)]),
        P("rio_rapido_pinos", 2.0, gfx=[G("te_recortes", texto="SIN PRISA", cada=3, inicio=2, semilla=4)]),
        {"src": "black", "color": "#0b0b0f", "dur": D, "gfx": [G("te_fichas", cada=17, inicio=1, acento=ROJO, pasos=[
            {"palabra": "IDEA", "iconos": ["foco", "rayo"], "sub": "primero se te ocurre"},
            {"palabra": "PRUEBA", "iconos": ["engrane", "ojo", "flecha"], "sub": "luego la pones a trabajar"},
            {"palabra": "HÁBITO", "iconos": ["corazon", "reloj"], "sub": "y al final ya es tuya"}])]},
        P("nubes_atardecer", 3.6, s=(1.0, 1.03), y=e(-.2, 0), gfx=[G("te_cielo", texto="MIRA ARRIBA", color="#efe6d2", cada=6, inicio=6)]),
        {"scene": "te_barrido", "src": "src/acantilado_excursionistas.mp4", "dur": D, "texto": "todo|camino|empieza|quieto", "barre": 26, "inicio": 2, "fondo": "#f4f1ea"},
        P("joven", 7.0, s=(1.0, 1.0), gfx=[G("te_remate", antes="no era suerte,", texto="era constancia", coletilla="CADA SEMANA", inicio=10, crece=10, acento=CREMA)]),
    ]
    ini = sum(s["dur"] for s in shots[:9])
    glob = [{"type": "te_enumera", "start": ini, "dur": D, "nombres": ["Arizona", "Utah", "Nevada", "Colorado"], "tiempos": [0, 14, 28, 41], "acento": AMBAR}]
    return {"w": W, "h": H, "fps": 30, "finish": {"vignette": 0.12, "grain": 0.03, "bloom": 0, "soft": 0, "ca": 0, "cap": 1.0}, "shots": shots, "captions": [], "gfx": glob}

if __name__ == "__main__":
    fm = sys.argv[sys.argv.index("--formato") + 1] if "--formato" in sys.argv else None
    def escribe(nombre, e):
        json.dump(e, open(os.path.join(HERE, nombre), "w"), ensure_ascii=False, indent=1); print(nombre, len(e["shots"]), "planos")
    if fm in (None, "16:9"):
        escribe("edl.json", edl("16:9")); escribe("edl_169.json", edl("16:9"))
    if fm in (None, "9:16"):
        escribe("edl_916.json", edl("9:16"))
