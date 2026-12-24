"""Ejemplo «datos sobre la imagen»: 8 planos, uno por técnica del plugin hd_hud_diagramas. 30 fps.

    python3 build_edl.py [--formato 16:9|9:16]   →  edl.json / edl_169.json y edl_916.json
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
D = 60
ROJO, AMBAR, VERDE, ROSA = "#ff4631", "#ffc83d", "#4dffa0", "#ff3d8f"

def P(c, ini=0.3, s=(1.0, 1.05), x=0, y=0, **k):
    """Plano de video. s: zoom de inicio y fin; x, y: encuadre fijo en fracción del cuadro."""
    d = {"src": "src/%s.mp4" % c, "dur": D, "in": ini, "look": "none", "cam": {"s": list(s), "x": [x, x], "y": [y, y], "ease": "linear"}}
    d.update(k)
    return d

def edl(formato="16:9"):
    W, H = (1920, 1080) if formato == "16:9" else (1080, 1920)
    v = formato != "16:9"
    G = lambda t, **k: dict({"type": t, "start": 0, "dur": D}, **k)
    e = lambda h, ver: ver if v else h                        # valor según formato
    grabado = [{"type": "hd_umbral", "pre": True}]
    shots = [
        # puntos a mano sobre las personas; "sigue" los pega a la imagen con flujo óptico
        P("acantilado_excursionistas", gfx=[G("hd_vigilancia", puntos=e([[.527, .275], [.62, .235], [.712, .2], [.59, .42], [.61, .68], [.725, .7]],
                                                                                 [[.547, .38], [.71, .35], [.885, .338], [.66, .485], [.70, .617], [.895, .622]]),
                                              caja=.155, sigue=True, rotulo="SENDERO NORTE", alerta="6 PERSONAS")]),
        P("canon_aereo_desert_view", 1.0, gfx=[G("hd_rastreo", auto=6, separa=.3, negativos=[28, 50], acento=ROJO)]),
        P("mujer", 0.2, s=e((1.3, 1.34), (1.0, 1.04)), x=e(-.06, .14), y=e(.15, 0), gfx=[G("hd_diagrama", x=e(.36, .47), y=e(.45, .34), radio=e(.27, .32), fondo="quemado", acento="#e0321f",
                                                                      figuras=["circulo", "ejes", "triangulo", "angulo", "espiral", "formula"], cada=7)]),
        P("banquero", 1.0, post=grabado, gfx=[G("hd_neon", forma="marco", ancho=e(.36, .66), alto=e(.57, .62), x=e(.515, .5), y=e(.36, .32), color=VERDE, quema=52),
                                              G("hd_neon", forma="texto", texto="ojo aquí", y=e(.82, .66), ancho=e(.5, .8), alto=e(.25, .28), color=AMBAR, start=13, dur=D - 13, quema=39)]),
        P("joven", 1.0, post=grabado, gfx=[G("hd_neon", forma="circulo", ancho=e(.25, .62), alto=e(.58, .72), x=e(.46, .47), y=e(.33, .3), color=ROSA),
                                           G("hd_neon", forma="flecha", ancho=e(.2, .34), alto=.24, x=e(.21, .25), y=e(.55, .6), color=ROSA, start=14, dur=D - 14)]),
        P("rio_rapido_pinos", gfx=[G("hd_cintillo", texto="El río creció dos metros en una noche y nadie durmió", fecha="24 DIC", seccion="ÚLTIMA HORA")]),
        {"scene": "hd_titulares", "dur": 36, "sub": "todos dijeron lo mismo", "resalta": ["noche", "agua"], "fotos": ["src/rio_rapido_pinos.mp4", "src/acantilado_excursionistas.mp4"],
         "titulares": ["El río amanece fuera de su cauce", "Vecinos pasan la noche en vela", "Cierran el puente por precaución", "La crecida más alta en veinte años",
                       "Piden no acercarse a la orilla", "Suspenden clases en tres escuelas", "El agua baja, el susto no", "Así se vivió la noche más larga",
                       "Qué sigue después de la crecida", "Nadie esperaba tanta agua", "Las cifras de una noche difícil", "El pueblo que no durmió"]},
        P("canon_aereo_desert_view", 2.0, s=(1.0, 1.0), gfx=[G("hd_testigo", src="src/rio_rapido_pinos.mp4", rotulo="MIENTRAS TANTO", esquina=e("abajo_der", "abajo"), ancho=e(.62, .8))]),
    ]
    return {"w": W, "h": H, "fps": 30, "finish": {"vignette": 0.12, "grain": 0.03, "bloom": 0, "soft": 0, "ca": 0, "cap": 1.0}, "shots": shots, "captions": [], "gfx": []}

if __name__ == "__main__":
    fm = sys.argv[sys.argv.index("--formato") + 1] if "--formato" in sys.argv else None
    def escribe(nombre, e):
        json.dump(e, open(os.path.join(HERE, nombre), "w"), ensure_ascii=False, indent=1)
    if fm in (None, "16:9"):
        escribe("edl.json", edl("16:9")); escribe("edl_169.json", edl("16:9"))
    if fm in (None, "9:16"):
        escribe("edl_916.json", edl("9:16"))
