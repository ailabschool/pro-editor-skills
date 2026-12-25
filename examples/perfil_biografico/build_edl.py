#!/usr/bin/env python3
"""Video-ensayo de perfil: «El del contrabajo». Hay uno al que nadie voltea a ver; quítalo y la canción se cae.
Uso:  python3 build_edl.py                  -> edl.json (16:9) y edl_ailab.json (9:16, acento naranja)
      python3 build_edl.py --formato 9:16   -> edl_916.json
      python3 build_edl.py --formato 16:9   -> edl_ailab_169.json
      python3 ../../kit/proedit.py edl.json --sheet hoja.jpg --every 8
24 cuadros por segundo. Todas las tomas son del mismo rodaje: la misma banda en la misma sala.
`plano(clip, dur, en, h, v, subs)`: h y v = (u, v, escala) del punto de la toma al que mira la cámara en horizontal y en vertical."""
import json, sys

CALIDO = {"stops": [[0, "#030101"], [.22, "#170806"], [.5, "#7d3c20"], [.78, "#e6a568"], [1, "#fff4de"]], "gamma": .80, "mix": .34}
FRIO = {"stops": [[0, "#020306"], [.3, "#121a28"], [.62, "#4c617c"], [.88, "#b9cbdc"], [1, "#f4f8ff"]], "gamma": .92, "mix": .94}


def construir(vertical=False, ailab=False):
    W, H = (1080, 1920) if vertical else (1920, 1080)
    V = vertical
    ROJO = "#ef6f14" if ailab else "#dd1119"
    rw = 3.1605 if V else 1.0
    shots, caps, t = [], [], [0]

    def agrega(s, subs=()):
        for sb in subs:                                  # (cuadro local, texto[, estilo[, extras]])
            c = {"f": t[0] + sb[0], "t": sb[1]}
            if len(sb) > 2 and sb[2]:
                c["estilo"] = sb[2]
            if len(sb) > 3:
                c.update(sb[3])
            caps.append(c)
        shots.append(s)
        t[0] += s["dur"]
        return s

    def plano(clip, dur, en, h, v, subs=(), look=CALIDO, luz=1.22, crece=.035, suave=0, marca=None, **k):
        u, y, z = v if V else h
        par = lambda a: a if isinstance(a, list) else [a, a]
        z = z if isinstance(z, list) else [z, z * (1 + crece)]
        def lim(c, r, s_):
            m = max((r * s_ - 1) / 2, 0)
            return round(max(-m, min(m, c)), 4)
        x = [lim((.5 - par(u)[j]) * rw * z[j], rw, z[j]) for j in (0, 1)]
        yy = [lim((.5 - par(y)[j]) * z[j], 1, z[j]) for j in (0, 1)]
        fx = {"gain": luz, **k.pop("fx", {})}
        limpia = {"type": "pb_limpia", "pre": True, "azul": .25 if look is CALIDO else 0, "suave": suave}
        if marca:                                        # [[cuadro, u, v], ...] en la toma -> al cuadro ya encuadrado
            i = lambda a, q: a[0] + (a[1] - a[0]) * q
            limpia["tapa"] = [[f, round(.5 + (a - .5) * rw * i(z, f / dur) + i(x, f / dur), 4), round(.5 + (b - .5) * i(z, f / dur) + i(yy, f / dur), 4),
                               round(.036 * rw * z[0], 4), round(.045 * z[0], 4)] for f, a, b in marca]
        k["post"] = ([limpia] if limpia["azul"] or suave or marca else []) + list(k.get("post", []))
        return agrega({"src": f"src/{clip}.mp4", "in": en, "dur": dur, "look": look, "fx": fx,
                       "cam": {"s": z, "x": x, "y": yy}, **k}, subs)

    tinte = lambda modo, **k: [dict({"type": "pb_tinte", "modo": modo, "pre": True}, **k)]
    NEGRO = lambda dur, subs=(): agrega({"src": "black", "color": "#000000", "dur": dur, "clean": True, "look": "none"}, subs)
    AB = {"y": .60 if V else .66}                        # cuando la cara está al centro, el subtítulo baja
    IT = {"size": .047 if V else .085, "halo": 1.5, "color": "#fffdf8"}   # la cursiva es fina: un poco más grande y con más luz

    # 1 · gancho: la banda en ráfaga; cada palabra cae con quien la toca
    ALTO = {"y": .245} if V else {}                      # en vertical, sobre la cortina oscura
    plano("banda", 13, .3, (.5, .5, 1.02), (.62, .5, 1.0), [(0, "Mira", None, ALTO), (5, "a la banda.", None, ALTO)], suave=.45,
          marca=[[0, .6115, .887], [6, .5948, .8852], [12, .576, .8796]])
    plano("cantante", 13, .3, (.5, .5, 1.02), (.52, .45, 1.0), [(0, "Ves a"), (5, "la cantante,", None, AB)])
    plano("sax", 9, .5, (.5, .5, 1.02), (.50, .45, 1.0), [(0, "al del sax,", None, AB if V else {"x": .345, "y": .66})])
    plano("teclas", 8, .6, (.45, .5, 1.05), (.50, .5, 1.02), [(0, "al del piano,")], luz=.92)
    plano("platillo", 9, .4, (.5, .5, 1.05), (.52, .5, 1.02), [(0, "al de atrás.")], luz=1.0)
    # 2 · la cámara deja a la cantante y llega a él: el plano que cuenta la idea sin decirla
    plano("paneo", 58, .35, (.5, .5, 1.0), ([.56, .47], .5, 1.0),
          [(0, ""), (8, "Pero hay _uno_"), (22, "que nadie"), (34, "voltea a ver.", None, AB), (52, "")], speed=1.55, crece=.03, suave=.25)
    # 3 · negativo y título rojo gigante
    plano("rostro", 3, 1.0, (.45, .5, 1.25), (.32, .5, 1.1), post=tinte("negativo_cian"))
    plano("abajo", 23, .5, (.45, .5, 1.02), (.36, .5, 1.0), [(0, "")], luz=.80,
          gfx=[{"type": "pb_titulo_rojo", "text": "EL BAJO", "color": ROJO, "w": .84 if not V else .88, "alto": .50 if not V else .22, "dur": 23, "plano": True}])
    # 4 · la ficha: marco sobre blanco con haz de luz
    marco = {"scene": "pb_marco_luz", "dur": 30, "src": "src/rostro.mp4", "in": .9, "foco": [.45, .5], "clean": True, "contraste": 1.3, "look": "none"}
    if V:
        marco.update({"rect": [.09, .30, .91, .66], "foco": [.36, .5], "luz": {"arriba": [[.0, .08], [1.0, .26]], "abajo": [[.0, .74], [1.0, .95]]}})
    AN = {"y": .735 if V else .905}
    agrega(marco, [(2, "Toca", "negro", AN), (9, "el contrabajo.", "negro", AN)])
    # 5 · lo que no tiene
    plano("voz", 12, .4, (.52, .5, 1.02), (.42, .48, 1.0), [(0, "No lleva"), (6, "la melodía.")])
    plano("mano", 8, .4, (.5, .5, 1.04), (.52, .5, 1.02), [(0, "la melodía.")])
    plano("solo", 11, .5, (.5, .5, 1.02), (.60, .45, 1.0), [(0, "No tiene", None, AB), (6, "_el solo._", None, {**AB, **IT})], post=tinte("rojo") if not ailab else [])
    plano("cuerdas", 10, 1.2, (.5, .5, 1.02), (.50, .5, 1.0), [(0, "Nadie")])
    plano("perfil", 9, .2, (.5, .5, 1.04), (.42, .5, 1.02), [(0, "tararea")])
    plano("cuerpo", 12, .5, (.5, .5, 1.04), (.50, .5, 1.02), [(0, "su parte.")])
    # 6 · la prueba: se le apaga la luz
    if V:
        plano("dos", 22, .3, (0, 0, 1), (.82, .5, 1.0), [(0, "Haz"), (5, "una prueba:"), (17, "")], suave=.45)
        plano("dos", 14, 1.22, (0, 0, 1), (.82, .5, 1.03), [(0, "quítalo.", "grande")], luz=.10, crece=.01, suave=.45)
    else:
        plano("dos", 22, .3, (.62, .48, 1.28), None, [(0, "Haz", None, {"y": .80}), (5, "una prueba:", None, {"y": .80}), (17, "")], suave=.45)
        plano("dos", 14, 1.22, (.62, .48, 1.325), None, [(0, "quítalo.", "grande", {"x": .725, "halo": .6})], crece=.01, luz=.95, suave=.45,
              post=[{"type": "tc_piso", "pre": True, "lado": "der", "y0": .43, "y1": .54, "color": "#000000"}])
    NEGRO(13, [(0, "")])
    # 7 · sin él: los mismos músicos, en frío y con aire de más
    plano("pianista", 17, .5, (.45, .5, 1.02), (.50, .5, 1.0), [(0, "El piano"), (8, "suena solo.")], look=FRIO, luz=1.3)
    plano("canta", 18, 1.0, (.5, .5, 1.02), (.60, .48, 1.0), [(0, "La voz", None, AB), (9, "flota.", None, AB)], look=FRIO, luz=1.3)
    plano("pie", 10, .6, (.5, .5, 1.02), (.45, .5, 1.0), [(0, "El ritmo")], look=FRIO, luz=1.3, marca=[[0, .659, .198]])
    plano("redoble", 9, .8, (.5, .5, 1.02), (.42, .5, 1.0), [(0, "pierde")], look=FRIO, luz=1.3)
    NEGRO(9, [(0, "el piso.")])
    NEGRO(6, [(0, "")])
    # 8 · vuelve: golpe de color y todo cae en su lugar
    plano("cuerdas", 11, 2.4, (.52, .5, 1.05), (.52, .5, 1.02), [(0, ""), (3, "Regresa")], accent=["white"], luz=1.35)
    plano("mano", 8, 1.6, (.5, .5, 1.10), (.54, .5, 1.05), [(0, "y todo")])
    agrega({"scene": "pb_mosaico", "dur": 24, "cols": 2 if V else 3, "rows": 3 if V else 2, "paso": 2, "orden": [4, 0, 1, 5, 2, 3] if V else [4, 0, 2, 5, 1, 3], "look": CALIDO, "fx": {"gain": 1.12}, "post": [{"type": "pb_limpia", "pre": True, "azul": .25}],
            "srcs": ["src/cantante.mp4", "src/platillo.mp4", "src/sax.mp4", "src/teclas.mp4", "src/medio.mp4", "src/nota.mp4"],
            "ins": [.8, 1.0, 1.2, 1.4, .6, .5]}, [(0, "cae", "negro"), (7, "en su lugar.", "grande")])
    # 9 · y ahora no hablamos de música
    plano("ronda", 14, .3, (.5, .5, 1.02), (.33, .5, 1.0), [(0, "En cada"), (7, "equipo")], suave=.3)
    plano("medio", 14, .3, (.45, .5, 1.03), (.40, .45, 1.0), [(0, "hay", None, AB), (4, "_uno así._", None, {**AB, **IT})], luz=1.08)
    foto = {"scene": "pb_marco_luz", "dur": 24, "src": "src/banda.mp4", "in": .2, "foco": [.30, .5], "zoom": 1.5, "clean": True, "contraste": 1.3, "look": "none"}
    if V:
        foto.update({"rect": [.09, .30, .91, .66], "foco": [.24, .5], "zoom": 1.4, "luz": {"arriba": [[.0, .08], [1.0, .26]], "abajo": [[.0, .74], [1.0, .95]]}})
    agrega(foto, [(0, "No sale", "negro", AN), (9, "en la foto.", "negro", AN)])
    plano("perfil", 10, 1.4, (.5, .5, 1.06), (.44, .5, 1.03), [(0, "Sostiene")])
    plano("abajo", 13, 1.8, (.45, .5, 1.02), (.36, .5, 1.0), [(0, "todo.", "grande")])
    # 10 · cierre: la cámara, por fin, se queda con él
    FIN = {"y": .70} if V else {"x": .21, "y": .56}      # vertical: bajo la boca; apaisado: a un lado, sobre la pared
    plano("rostro", 52, .1, (.45, .5, [1.0, 1.10]), ([.385, .40], .50, [1.0, 1.07]), [(0, ""), (10, "Voltea", None, FIN), (20, "_a verlo._", None, {**FIN, **IT}), (46, "")],
          tout={"type": "fadeout", "frames": 9, "to": 1.0})

    g = {"type": "pb_sub", "start": 0, "dur": t[0], "over_finish": True, "caps": caps, "size": .076 if not V else .038, "gastado": 0}
    if ailab:
        g.update({"fuente": "ExtraBold", "tracking": -.035, "color_grande": "#ff7a1a"})
    return {"w": W, "h": H, "fps": 24,
            "finish": {"vignette": .34, "grain": .035, "bloom": .20, "soft": .25, "ca": .0008, "cap": 1.0, "contrast": 1.16, "pivot": 84, "saturation": 1.08},
            "shots": shots, "captions": [], "gfx": [g]}


def guarda(nombre, e):
    json.dump(e, open(nombre, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    n = sum(s["dur"] for s in e["shots"])
    print(f"{nombre}: {n} cuadros, {len(e['shots'])} planos, {n / 24:.1f} s")


if __name__ == "__main__":
    fmt = sys.argv[sys.argv.index("--formato") + 1] if "--formato" in sys.argv else None
    assert fmt in (None, "16:9", "9:16"), "--formato 16:9 | 9:16"
    if fmt == "9:16":
        guarda("edl_916.json", construir(True))
    elif fmt == "16:9":
        guarda("edl_ailab_169.json", construir(False, True))
    else:
        guarda("edl.json", construir(False))
        guarda("edl_ailab.json", construir(True, True))
