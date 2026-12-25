"""«La palabra más difícil tiene seis letras»: 20 s donde cada técnica de te_texto_escena aparece cuando la frase la pide. 24 fps.

    python3 build_edl.py [--formato 16:9|9:16]   →  edl.json / edl_169.json y edl_916.json (la pieza)
                                                       y edl_catalogo_169.json / edl_catalogo_916.json (las otras técnicas)
    python3 ../../kit/material.py .              →  trae las tomas (no viajan en el paquete)
    python3 ../../kit/proedit.py edl.json salida.mp4
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
HUESO = "#fff6e4"
# noche: baja las luces del edificio (si no, la letra blanca se pierde encima) y deja la silueta en negro limpio
NOCHE = {"stops": [[0, "#010204"], [0.12, "#11293c"], [0.45, "#54432c"], [1, "#d3a561"]], "mix": 0.7, "gamma": 1.0}
SILUETA = {"mascara": "oscuro", "umbral": .04, "suave": .02, "piso": True}      # negro 0–3 de 255, cielo desde 18: el umbral va en medio

def T(c, dur, ini=0.0, s=(1.0, 1.04), x=0.0, y=0.0, vel=1.0, look=NOCHE, **k):
    """Toma filmada. s: acercamiento de inicio a fin; x, y: encuadre (fracción del cuadro); vel < 0 la corre al revés."""
    x, y = (list(q) if isinstance(q, (tuple, list)) else [q, q] for q in (x, y))
    d = {"src": "src/%s.mp4" % c, "in": ini, "dur": dur, "look": look, "cam": {"s": list(s), "x": x, "y": y, "ease": "linear"}}
    if vel != 1.0:
        d["speed"] = vel
    d.update(k)
    return d

def edl(formato="16:9"):
    v = formato != "16:9"
    W, H = (1080, 1920) if v else (1920, 1080)
    e = lambda h, ver: ver if v else h                        # valor según formato
    LETRA = {"color": HUESO, "fuente": "serif"}
    P = []                                                    # planos
    G = []                                                    # textos: cuadro de entrada y duración en el video, no en el plano
    def corta(*t): P.append(T(*t[:2], **(t[2] if len(t) > 2 else {})))
    def en(): return sum(p["dur"] for p in P)

    # 1 · la palabra que nadie dice: seis letras que no se dejan leer, detrás de los dos (sigue igual aunque cambie el plano)
    G.append(dict(LETRA, type="te_descifra", start=0, dur=66, texto="perdón", alto=e(.46, .38), x=e(.44, .5), y=e(.295, .275), ancho=e(.66, .86), cambia=4, semilla=3, entra=1,
                  abc="acegmnopqrsuvxyz", antes=e("la palabra más difícil tiene seis letras", "la palabra más difícil|tiene seis letras"), cada_antes=0, alto_antes=e(.048, .056), **SILUETA))
    corta("se_va", 38, dict(ini=0.55)) if not v else corta("v_hablan", 38, dict(ini=0.3))
    corta("barandal", 28, dict(ini=1.9, s=(1.06, 1.09), y=.03)) if not v else corta("barandal", 28, dict(ini=1.9, s=(1.0, 1.03), x=.08))
    # 2 · las que sí salen, tachadas
    a = en()
    tacha = dict(LETRA, type="te_tachado", start=a, cada_antes=0, alto_antes=e(.048, .052), alto=e(.25, .22), cada=1, prende=0, borra=False, tachada=.5, grosor=.045, **SILUETA)
    G.append(dict(tacha, dur=32, texto="te amo", antes="no es", x=e(.44, .5), y=e(.2, .195), raya=14))
    corta("discuten", 32, dict(ini=0.2)) if not v else corta("v_frentes", 32, dict(ini=0.0))
    a = en()
    G.append(dict(tacha, start=a, dur=34, texto="adiós", antes="tampoco", x=e(.5, .47), y=e(.225, .195), raya=16))
    corta("se_va", 34, dict(ini=2.9)) if not v else corta("v_separan", 34, dict(ini=2.3))
    # 3 · las que usamos en su lugar: la lista se junta sobre la espalda, aunque cambie el plano (negro sobre negro: se lee sola)
    a = en()
    G.append({"type": "te_lista", "start": a, "dur": 104, "lineas": ["la cambias por otras:", "“no fue para tanto”", "“tú también”", "“luego hablamos”"], "tiempos": [0, 28, 56, 78],
              "centro": e(.725, .5), "y": e(.59, .53), "alto": e(.052, .062), "color": HUESO, "fuente": "media", "velo": 0})
    corta("barandal", 40, dict(ini=0.1)) if not v else corta("v_apoya", 40, dict(ini=0.2))
    corta("frente", 32, dict(ini=0.2)) if not v else corta("frente", 32, dict(ini=0.2, x=-.62))
    corta("miran", 32, dict(ini=1.2, s=(1.14, 1.18), x=-.06, y=-.05)) if not v else corta("miran", 32, dict(ini=1.2, x=-.72))
    # 4 · la escribes, la borras: la frase le da vueltas en la cabeza
    a = en()
    an = {"type": "te_orbita", "modo": "anillo", "texto": "la escribes|la borras", "color": HUESO, "fuente": "media", "gira": 46, "entra": 12, **SILUETA}
    G.append(dict(an, start=a, dur=44, alto=e(.052, .060), radio=e(.25, .30), x=e(.215, .4), y=e(.50, .47)))
    corta("sola", 44, dict(ini=0.1)) if not v else corta("sola", 44, dict(ini=0.1, x=.62))
    G.append(dict(an, start=a + 44, dur=32, alto=e(.066, .072), radio=e(.325, .38), x=e(.30, .42), y=e(.51, .47), desde=84, entra=1, inicio=-9))
    corta("sola", 32, dict(ini=2.0, s=(1.32, 1.36), x=.06, y=.03)) if not v else corta("sola", 32, dict(ini=2.0, s=(1.28, 1.32), x=.75))
    # 5 · lo que crece mientras tanto: llena donde hay ciudad, hueca donde los cruza
    a = en()
    G.append(dict(LETRA, type="te_hueca", start=a, dur=50, texto="orgullo", antes="y mientras, crece el", cada_antes=2, alto_antes=e(.048, .052), alto=.5, ancho=e(.9, .79), y=e(.52, .47), crece=e(.16, .09), **SILUETA))
    corta("frente", 28, dict(ini=1.3)) if not v else corta("barandal", 28, dict(ini=0.6, x=.1))
    corta("discuten", 22, dict(ini=1.6)) if not v else corta("v_hablan", 22, dict(ini=2.4))
    # 6 · respiro sin texto
    corta("manos", 26, dict(ini=0.5)) if not v else corta("v_manos", 26, dict(ini=0.9))
    # 7 · amanece y por fin se deja leer (el único cambio de luz de la pieza)
    a = en()
    G.append(dict(LETRA, type="te_descifra", start=a, dur=54, texto="perdón", alto=e(.42, .38), y=e(.36, .37), ancho=e(.8, .84), cambia=3, semilla=8, desde=6, resuelve=12, velo=.1, **SILUETA))
    corta("alba", 54, dict(ini=0.4, look="none")) if not v else corta("alba", 54, dict(ini=0.4, look="none", x=-.1))
    # 8 · remate
    a = en()
    G.append({"type": "te_remate", "start": a, "dur": 58, "texto": "dila tú primero", "color": HUESO, "inicio": 6, "x": .5, "y": e(.17, .2), "alto": e(.058, .062), "oscurece": 0})
    corta("abrazo_alba", 58, dict(ini=1.6, look="none")) if not v else corta("abrazo_alba", 58, dict(ini=1.6, look="none", x=-.06))
    return {"w": W, "h": H, "fps": 24, "finish": {"vignette": 0.1, "grain": 0.025, "bloom": 0.05, "soft": 0, "ca": 0, "cap": 1.0}, "shots": P, "captions": [], "gfx": G}

def catalogo(formato="16:9"):
    """Las técnicas que la pieza principal no pide, con la misma luz y la misma idea: pedir perdón también tiene su lista."""
    v = formato != "16:9"
    W, H = (1080, 1920) if v else (1920, 1080)
    e = lambda h, ver: ver if v else h
    P, G = [], []
    def corta(*t): P.append(T(*t[:2], **(t[2] if len(t) > 2 else {})))
    def en(): return sum(p["dur"] for p in P)

    # te_rellena: el cielo corre dentro de la palabra
    G.append({"type": "te_rellena", "start": 0, "dur": 46, "texto": "volver", "relleno": "src/alba.mp4", "in": 0.3, "alto": e(.62, .5), "fuente": "serif", "tracking": -0.02, "oscurece": 0, "foco_y": .12, "niveles": [90, 250], "y": .47})
    P.append({"src": "black", "color": "#050608", "dur": 46})
    # te_cruza: el renglón crece y se recentra con cada palabra
    a = en()
    G.append({"type": "te_cruza", "start": a, "dur": 54, "texto": "también se pide acercando la mano", "color": HUESO, "cada": 6, "inicio": 3, "claves": ["acercando"], "y": e(.8, .68)})
    corta("borde", 54, dict(ini=0.2)) if not v else corta("borde", 54, dict(ini=0.2, x=.62))
    # te_enumera: un golpe de voz, un plano, una palabra
    a = en()
    G.append({"type": "te_enumera", "start": a, "dur": 66, "nombres": ["tarde", "torpe", "temblando", "da igual"], "tiempos": [0, 13, 26, 39], "color": HUESO, "parejo": False, "y": e(.74, .62)})
    corta("cerca", 13, dict(ini=2.0)) if not v else corta("v_ocaso", 13, dict(ini=0.4))
    corta("manos", 13, dict(ini=0.2)) if not v else corta("v_manos", 13, dict(ini=0.1))
    corta("dedos", 13, dict(ini=0.1)) if not v else corta("v_manos", 13, dict(ini=1.4))
    corta("frentes", 27, dict(ini=0.4)) if not v else corta("v_rozan", 27, dict(ini=0.4))
    # te_escalera: chico, artículo y golpe
    a = en()
    G.append({"type": "te_escalera", "start": a, "dur": 46, "niveles": ["a veces es", "un", "abrazo"], "tiempos": [1, 4, 7, 12, 18], "color": HUESO, "y": e(.42, .48)})
    corta("abrazo_alba", 46, dict(ini=1.4, look="none")) if not v else corta("abrazo_alba", 46, dict(ini=1.4, look="none", x=-.06))
    # te_orbita: la frase se queda alrededor de la cabeza
    a = en()
    G.append({"type": "te_orbita", "start": a, "dur": 50, "texto": "lo que callas también se oye", "color": HUESO, "cada": 4, "inicio": 2, "x": e(.225, .42), "y": e(.52, .47), "radio": e(.36, .38), "desde": -150})
    corta("sola", 50, dict(ini=1.2)) if not v else corta("sola", 50, dict(ini=1.2, x=.62))
    # te_recortes: papel sobre la espalda, con la paleta sacada de la toma
    a = en()
    G.append({"type": "te_recortes", "start": a, "dur": 46, "texto": "LO SIENTO", "cada": 3, "inicio": 2, "semilla": 4, "alto": e(.19, .2), "y": e(.72, .6), "velo": 0})
    corta("frente", 46, dict(ini=0.4)) if not v else corta("v_apoya", 46, dict(ini=0.2))
    # te_fichas: tres pasos, un icono cada uno
    a = en()
    G.append({"type": "te_fichas", "start": a, "dur": 66, "cada": 22, "inicio": 0, "y": e(.5, .47), "foco": 0, "acento": HUESO, "pasos": [
        {"palabra": "escribe", "iconos": ["mensaje"], "sub": "si no te sale la voz"},
        {"palabra": "llama", "iconos": ["reloj"], "sub": "aunque ya sea tarde"},
        {"palabra": "ve", "iconos": ["flecha"], "sub": "si todavía se puede"}]})
    OSC = dict(NOCHE, stops=[[0, "#010204"], [0.12, "#0a1722"], [0.45, "#2b2319"], [1, "#6e5636"]], mix=.88)
    corta("barandal", 66, dict(ini=0.2, look=OSC)) if not v else corta("v_separan", 66, dict(ini=0.2, look=OSC))
    # te_cielo: el cielo se vuelve papel
    a = en()
    G.append({"type": "te_cielo", "start": a, "dur": 48, "texto": "todavía hay tiempo", "color": "#e9dccb", "cada": 5, "inicio": 4, "alto": e(.17, .135), "y": e(.115, .18), **SILUETA})
    corta("separan", 48, dict(ini=0.6, look="none")) if not v else corta("separan", 48, dict(ini=0.6, look="none", x=.02))
    # te_barrido: la foto pasa y deja la frase
    P.append({"scene": "te_barrido", "src": "src/alba.mp4" if not v else "src/v_ocaso.mp4", "in": 1.6, "dur": 54, "texto": "empieza|tú", "barre": 22, "inicio": 1, "alto": e(.3, .32), "fondo": "#e9dccb", "ancho": e(.46, .86)})
    return {"w": W, "h": H, "fps": 24, "finish": {"vignette": 0.08, "grain": 0.025, "bloom": 0, "soft": 0, "ca": 0, "cap": 1.0}, "shots": P, "captions": [], "gfx": G}

if __name__ == "__main__":
    fm = sys.argv[sys.argv.index("--formato") + 1] if "--formato" in sys.argv else None
    def escribe(nombre, e):
        json.dump(e, open(os.path.join(HERE, nombre), "w"), ensure_ascii=False, indent=1); print(nombre, len(e["shots"]), "planos", round(sum(s["dur"] for s in e["shots"]) / e["fps"], 1), "s")
    if fm in (None, "16:9"):
        escribe("edl.json", edl("16:9")); escribe("edl_169.json", edl("16:9")); escribe("edl_catalogo_169.json", catalogo("16:9"))
    if fm in (None, "9:16"):
        escribe("edl_916.json", edl("9:16")); escribe("edl_catalogo_916.json", catalogo("9:16"))
