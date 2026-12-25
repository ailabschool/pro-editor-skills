"""«El vecino del 4»: el máster limpio y su plan de looks analógicos, en 16:9 y 9:16.
  python3 ../../kit/material.py .                                              baja los clips (una vez)
  python3 build_edl.py                                                         edl_169.json, edl_916.json, plan_169.json, plan_916.json
  python3 ../../kit/proedit.py edl_169.json limpio.mp4
  node ../../skills/vhs-filtros-analogicos/scripts/vhs_filtros.mjs limpio.mp4 vecino.mp4 --plan plan_169.json"""
import json, os
D = os.path.dirname(os.path.abspath(__file__)); FPS = 24
# un look por punto de vista: quién está mirando
SEGURIDAD = "#B11+A08+E04+D09+C03?B11.sat=0.12&B11.gain=1.05&A08.snow=0.07&E04.closer=0&E04.depth=0.45&C03.distort=0.06&C03.grain=0.03"
NOTICIERO = "#A13+E01+D09+C08?A13.tape=0.3&A13.track=0&E01.closer=0&E01.depth=0.5&C08.grain=0.25&C08.dust=0&C08.sheet=0&C08.vignette=0.2&C08.flicker=0.1"
SALA = "#C08?C08.grain=0.45&C08.dust=0.1&C08.sheet=0&C08.vignette=0.25&C08.flicker=0.05"
CASERA = "#A13+E02+D10+C08+C10?A13.tape=0.6&A13.track=0.08&E02.closer=0&E02.depth=0.35&C08.grain=0.4&C08.dust=0.2&C08.sheet=0.05&C08.vignette=0.25&C08.flicker=0.15&C10.amount=0.6"

TIBIO = {"stops": [[0, "#120b08"], [0.5, "#8d6748"], [1, "#ffe9c6"]], "mix": 0.42, "gamma": 1.0}      # la cinta casera tira a ámbar

def hace(V):
    v = lambda a, b: b if V else a
    P, tramos, cortes = [], [], []; t = lambda: sum(p["dur"] for p in P) / FPS
    def di(txt, x=.5, y=None, ini=0, **k):
        return dict({"type": "title", "text": txt, "x": x, "y": v(.875, .735) if y is None else y, "start": ini, "dur": 999, "size": v(.062, .036), "weight": "SemiBold", "color": "#f4f1e8", "tracking": -.02, "fade_in": 2, "shadow": 1.0, "max_w": .86}, **k)
    def pon(dur, src, gfx=(), **k):
        s = {"scene": "vh_toma", "dur": dur, "src": f"src/{src}.mp4", "look": "none"}; s.update(k); s["gfx"] = [dict(g, dur=min(g.get("dur", 999), dur - g.get("start", 0)), start=g.get("start", 0)) for g in gfx]; P.append(s)
    def tramo(look, luz, corte, f):
        a = t(); f(); tramos.append({"de": round(a, 4), "a": round(t(), 4), "look": look, "luz": luz})
        if corte: cortes.append(round(a, 4))
    def cam(dia, hora):
        return {"type": "vh_osd", "alto": v(.046, .044), "lineas": [["CÁM 02  PASILLO", v(.06, .08), v(.07, .14)], [dia, v(.94, .92), v(.07, .14), "d"]], "reloj": {"desde": hora, "x": v(.94, .92), "y": v(.13, .17), "ancla": "d"}}
    def seguridad():
        pon(32, "v_sale", [cam("LUN", "19:02:04"), di("El vecino del 4")], **{"in": 1.7}, foco=v([.55, .5], [.45, .5]), en=[.5, .5], zoom=[1, 1], gana=[1.4, 2], paso=3)
        pon(22, "v_oscuro", [cam("MAR", "19:01:47"), di("sale todas las noches.")], **{"in": 5.2}, foco=[.5, .5], en=[.5, .5], zoom=[1, 1], gana=[1.95, 4], paso=3)
        pon(20, "v_sale", [cam("MIÉ", "19:02:31"), di("sale todas las noches.")], **{"in": 5.4}, foco=[.6, .4], en=[.5, .45], zoom=v([1.35, 1.35], [1.1, 1.1]), gana=[1.4, 2], paso=3)
        pon(30, "v_entra", [cam("JUE", "23:48:10"), di(v("Regresa casi a medianoche.", "Vuelve a medianoche."))], **{"in": 5.0}, foco=v([.45, .5], [.27, .5]), en=[.5, .5], zoom=[1, 1], gana=[1.95, 4], paso=3)
    tramo(SEGURIDAD, 1.35, False, seguridad)
    def noti():
        cin = lambda tt: {"type": "vh_cintillo", "arriba": "NOTAS DEL BARRIO", "titulo": tt, "y": v(.77, .665), "alto": v(.062, .066)}
        viv = {"type": "vh_osd", "alto": .042, "lineas": [["EN VIVO", v(.90, .86), v(.07, .14), "d"]], "rec": v([.925, .09], [.90, .152])}
        fo = {"src": "src/v_sale.mp4", "in": 0, "foco": [.45, .5], "en": v([.6, .5], [.5, .5]), "zoom": [1.1, 1.14], "gana": [2.0, 8]}
        P.append({"scene": "vh_noticia", "dur": 44, "look": "none", "src": "src/v_reportera.mp4", "in": .3, "foco": [.6, .5], "en": v([.42, .5], [.5, .5]), "zoom": v([1.0, 1.03], [1.0, 1.03]), "fondo": fo,
                  "gfx": [dict(cin(v(["¿A DÓNDE VA EL VECINO DEL 4?"], ["¿A DÓNDE VA", "EL VECINO DEL 4?"])), start=0, dur=44), dict(viv, start=0, dur=44)]})
        pon(22, "v_sale", [cin(["«NUNCA SALUDA»"]), viv], **{"in": 6.2}, foco=[.62, .34], en=[.5, .42], zoom=v([2.1, 2.3], [1.5, 1.6]), gana=[1.9, 6], paso=4)
        P.append({"scene": "vh_noticia", "dur": 28, "look": "none", "src": "src/v_reportera.mp4", "in": 2.4, "foco": [.555, .36], "en": v([.5, .42], [.5, .40]), "zoom": v([1.5, 1.55], [1.25, 1.3]), "fondo": dict(fo, zoom=[1.4, 1.4]),
                  "gfx": [dict(cin(["NADIE LO SABE."]), start=0, dur=28), dict(viv, start=0, dur=28)]})
    tramo(NOTICIERO, 1.12, True, noti)
    def sala():
        pon(26, "v_tele", [di(v("Él también lo está viendo.", "Él también lo ve."), ini=4)], **{"in": .5}, foco=v([.5, .5], [.62, .5]), en=[.5, .5], zoom=[1.0, 1.04], gana=[1.7, 2])
        pon(30, "v_control", [di("Y le apaga.", ini=8)], **{"in": 1.0}, foco=v([.5, .5], [.68, .5]), en=[.5, .5], zoom=[1.0, 1.05], gana=[2.1, 2])
    tramo(SALA, 1.1, True, sala)
    def casera():
        vcr = {"type": "vh_osd", "alto": .05, "lineas": [["PLAY", v(.06, .08), v(.07, .14)], ["SP", v(.94, .92), v(.07, .14), "d"]]}
        pon(24, "v_negro", [vcr], **{"in": 2.0}, foco=[.5, .5], en=[.5, .5], zoom=[1.0, 1.05], gana=[1.32, 6], look=TIBIO)
        pon(34, "v_pinta2", [vcr, di("Iba a clase", ini=2, dur=16), di("de dibujo.", ini=18)], **{"in": 3.4}, foco=v([.5, .5], [.55, .5]), en=[.5, .5], zoom=[1.0, 1.05], gana=[1.12, 5], look=TIBIO)
        pon(40, "v_pinta", [vcr, di("Su primer retrato", ini=6)], **{"in": 6.6}, foco=v([.55, .5], [.6, .5]), en=[.5, .5], zoom=v([1.25, 1.4], [1.0, 1.1]), gana=[1.12, 5], look=TIBIO)
    tramo(CASERA, 1.05, True, casera)
    def fin():
        if V:                                                   # la cara no cabe a lo ancho: el retrato arriba y él abajo
            P.append({"scene": "vh_par", "dur": 58, "look": "none", "a": {"src": "src/v_pinta.mp4", "in": 8.2, "foco": [.62, .40], "zoom": [1.0, 1.04], "gana": [1.25, 4]},
                      "b": {"src": "src/v_cara.mp4", "in": 1.0, "foco": [.56, .45], "zoom": [1.0, 1.04], "gana": [1.4, 4]}, "gfx": [dict(di("fue el suyo.", y=.535, ini=6), dur=52)]})
        else:
            pon(58, "v_cara", [di("fue el suyo.", ini=6)], **{"in": 1.0}, foco=v([.5, .45], [.55, .45]), en=[.5, .45], zoom=[1.0, 1.05], gana=[1.4, 4])
    tramo(SALA, 1.05, False, fin)
    n = v("169", "916"); o = os.path.join(D, "%s_" + n + ".json")
    fuga = [round(x, 4) for x in (tramos[3]["de"] + 24 / FPS, tramos[3]["de"] + 58 / FPS)]
    json.dump({"w": v(1920, 1080), "h": v(1080, 1920), "fps": FPS, "finish": {"vignette": .15, "grain": .01, "bloom": .05, "soft": .3, "ca": 0, "cap": 1}, "shots": P}, open(o % "edl", "w"), indent=1, ensure_ascii=False)
    json.dump({"tramos": tramos, "cortes": cortes, "fugas": fuga}, open(o % "plan", "w"), indent=1, ensure_ascii=False)
    print(n, sum(p["dur"] for p in P), "cuadros", round(t(), 2), "s", cortes, fuga)

if __name__ == "__main__":
    hace(False); hace(True)
