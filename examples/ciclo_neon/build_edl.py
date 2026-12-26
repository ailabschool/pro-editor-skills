"""Ejemplo «tu nombre tiene muchas letras»: el mismo nombre cambia de tipografía según quién lo dice, hasta que lo dices tú. 6 planos, 24 fps.

    python3 build_edl.py [--formato 16:9|9:16]   →  edl.json (16:9) y edl_916.json

«Lucía» y el número de cliente son inventados. Los guiones naranjas terminan en la clave Morse real de cada palabra.
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))


def P(src, dur, ini=0., s=(1.0, 1.10), luz=1., x=0., **k): return {"src": f"src/{src}.mp4" if src else "black", "dur": dur, "in": ini, "look": "none", "fx": {"gain": [luz, luz]}, "cam": {"s": list(s), "x": [x, x], "y": [0, 0], "ease": "linear"}, **k}
def C(**k): return {"type": "ci_ciclo", "acerca": [1, 1.04], **k}


def edl(formato="16:9"):
    v = formato == "9:16"; W, H = (1080, 1920) if v else (1920, 1080)
    toma = dict(reticula=0, y_frase=.24, y_frase_v=.665, y=.52, y_v=.785, alto=.36, alto_v=.20, ancho=.42, ancho_v=.80, cuerpo=.10, guiones=False, acerca=[1, 1.02])
    shots = [
        # 1 · cifra que rueda, frase que sube y remate con nombre propio
        P(None, 66, gfx=[C(palabras=[["5", 0], ["letras", 13]], rueda=1, dura=11, guiones="morse", acumula=1, ancho=.56, alto=.42, alto_v=.27, remate={"texto": "LUCÍA", "en": 31, "ancho_v": .86})]),
        # 2 · tu mamá lo dice en cursiva
        P("retrato_14", 40, .5, (1.0, 1.07), .92, 0 if v else .13, gfx=[C(x=.27, x_v=.5, velo=.30, palabras=[["Lucía", 5]], rotulo="para tu mamá", fuentes=["pixel", "gotica", "serif"], cada=3, dura=9, queda="serif", negativo=False, **toma)]),
        # 3 · en la escuela, con gis
        P("aula_01", 40, .8, (1.0, 1.10), .95, .42 if v else .06, gfx=[C(x=.30, x_v=.5, velo=.30, palabras=[["Lucía", 5]], rotulo="en la escuela", fuentes=["mono", "pixel", "tiza"], cada=3, dura=9, queda="tiza", negativo=[4], **toma)]),
        # 4 · en el banco eres un número
        P("maquina_06", 44, .4, (1.0, 1.10), .9, 0, gfx=[C(velo=.52, palabras=[["No.40218", 4]], rotulo="para el banco", fuentes=["arcade", "mono", "pixel"], cada=3, dura=24, rueda=1, queda="mono", color="naranja", negativo=False, **{**toma, "ancho": .52, "guiones": "baila"})]),
        # 5 · cada letra con su propia voz
        P(None, 52, gfx=[C(palabras=[["LUCÍA", 0]], por_letra=1, cada=2, dura=36, queda="condensada", rotulo="¿cuál eres?", y_frase=.17, y_frase_v=.32, ancho=.70, ancho_v=.90, alto=.42, alto_v=.22, guiones="morse", negativo=[1])]),
        # 6 · la frase se dice palabra por palabra y remata
        P("retrato_perfil_02", 88, .4, (1.0, 1.14), 1., -.30 if v else .10, gfx=[C(x=.36, x_v=.5, palabras=[["la", 5], ["que", 12], ["dices", 19]], cada=2, dura=7, velo=.62, reticula=.7, alto=.36, alto_v=.24, negativo=[36], remate={"texto": "TÚ", "en": 33, "color": "naranja", "x": .36, "x_v": .5, "alto": .60, "alto_v": .42, "ancho_v": .86})]),
    ]
    return {"w": W, "h": H, "fps": 24, "finish": {"vignette": .16, "grain": .016, "bloom": .14, "soft": .12, "ca": .0008, "cap": 1.0}, "shots": shots, "captions": [], "gfx": []}


if __name__ == "__main__":
    fm = sys.argv[sys.argv.index("--formato") + 1] if "--formato" in sys.argv else None
    for n, f in (("edl.json", "16:9"), ("edl_916.json", "9:16")):
        if fm in (None, f): json.dump(edl(f), open(os.path.join(HERE, n), "w"), ensure_ascii=False, indent=1)
