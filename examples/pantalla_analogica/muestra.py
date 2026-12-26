"""Muestra de la skill: «la memoria es una cinta». Un viaje que se gasta cada vez que se rebobina, hasta que alguien lo vuelve a contar. Solo usa el plugin ea_analogico.

    python3 muestra.py            →  muestra_169.json y muestra_916.json (van a kit/proedit.py como cualquier EDL)
    python3 muestra.py sonido video_mudo.mp4 salida.mp4      le pone sonido (kit/terminal/foley.py: CC0 y síntesis)
"""
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); KIT = os.path.join(HERE, "..", "..", "kit"); F = 24
# plano: (clip, cuadros, desde, velocidad, contador, modo, vhs, tubo, look, transición, frase [(palabra, cuadro)])
CINTA, CANAL, APAGA, MATRIZ = ("ea_cinta", 7), ("ea_canal", 7), ("ea_apaga", 9), ("ea_matriz", 12)
PLANOS = [
    dict(c="canon_aereo_desert_view", n=44, ini=.2, modo="PLAY", reloj=417, vhs=.55, tubo=.9, frase=[("la", 6), ("memoria", 10)]),
    dict(c="rio_rapido_pinos", n=42, ini=.8, modo="PLAY", reloj=419, vhs=.75, tubo=.9, luz=.6, tin=CINTA, frase=[("es", 8), ("una", 12), ("cinta", 16)]),
    dict(c="canon_aereo_desert_view", n=36, ini=3.1, vel=-1.9, modo="REW", reloj=402, vhs=1.35, tubo=1., tin=CANAL, frase=[("cada", 8), ("vez", 12), ("que", 15), ("la", 18), ("ves", 21)]),
    dict(c="acantilado_excursionistas", n=44, ini=.4, modo="PLAY", reloj=402, vhs=1.5, tubo=1., tin=CINTA, frase=[("se", 9), ("borra", 13), ("un", 19), ("poco", 22)]),
    dict(c="rio_rapido_pinos", n=40, ini=2.6, vel=.5, modo="PAUSA", reloj=402, vhs=2.3, tubo=1.1, look="bw", luz=.55, tin=CANAL, frase=[("hasta", 8), ("que", 13), ("no", 17), ("queda", 21), ("nada", 27)]),
    dict(c=None, n=22, tin=APAGA),
    dict(c="joven", n=72, ini=1., codigo=30, tin=MATRIZ, frase=[("o", 14), ("hasta", 18), ("que", 23), ("alguien", 28), ("/la", 44), ("vuelve", 48), ("a", 53), ("contar", 56)]),
    dict(c="canon_aereo_desert_view", n=58, ini=.6, vel=1.3, tin=("ea_matriz", 14), luz=1.12, limpio=True, frase=[("como", 16), ("si", 20), ("fuera", 23), ("ayer", 28)]),
]


def edl(v):
    shots, caps, g = [], [], 0
    for p in PLANOS:
        n = p["n"]; z = (1.10, 1.02) if p.get("limpio") else (1.0, 1.06)
        s = {"src": f"src/{p['c']}.mp4" if p["c"] else "black", "dur": n, "in": p.get("ini", 0), "speed": p.get("vel", 1), "look": p.get("look", "none"), "cam": {"s": list(z), "x": [0, 0], "y": [0, 0], "ease": "linear"}, "post": [], "fx": {"gain": [p.get("luz", .86)] * 2}}
        if "tin" in p: s["tin"] = {"type": p["tin"][0], "frames": p["tin"][1], **({"color": "#ff7a1a"} if p.get("limpio") else {})}
        if not p["c"]: s["accent"] = [None] * 6 + ["black"] * 3          # tras el punto de luz, negro limpio (ea_apaga aclara también un plano vacío)
        if "modo" in p: s["gfx"] = [{"type": "ea_osd", "start": 0, "dur": n, "modo": p["modo"], "fecha": "CINTA 03", "reloj": p["reloj"]}]
        if "vhs" in p: s["post"].append({"type": "ea_vhs", "fuerza": p["vhs"]})
        if "tubo" in p: s["post"].append({"type": "ea_tubo", "fuerza": p["tubo"], "curva": .05})
        if "codigo" in p: s["post"].append({"type": "ea_codigo", "color": "#40ff8c", "celda": 11, "resuelve": p["codigo"], "dur_res": 12})
        for j, (w, c) in enumerate(p.get("frase", [])): caps.append({"f": g + c, "w": w.lstrip("/"), **({"new": True} if j == 0 or w[0] == "/" else {}), **({"y": .74 if v else .82} if "codigo" in p else {})})
        if p.get("frase"): caps.append({"f": g + n, "w": "", "new": True})
        shots.append(s); g += n
    return {"w": 1080 if v else 1920, "h": 1920 if v else 1080, "fps": F, "finish": {"vignette": .2, "grain": .02, "bloom": .12, "soft": .1, "ca": .0008, "cap": .97}, "shots": shots, "captions": caps, "caption_style": {"size": .061 if v else .112, "weight": "SemiBold", "color": "#ffffff", "tracking": -.045, "x": .5, "y": .5, "shadow": .5, "max_w": .88}, "gfx": []}


def sonido(mudo, sale):
    import numpy as np
    sys.path[:0] = [os.path.join(KIT, "terminal"), KIT]; import foley, sonido as syn
    P = [0]; [P.append(P[-1] + p["n"]) for p in PLANOS]; fin = P[-1] / F; E = []; SR = 48000
    def ev(t, c, db=0., dur=None): E.append((t, c / F, db, dur))
    ev("casete", 0, 4); ev("crt_on", 1, 2)
    for j, p in enumerate(PLANOS):
        if "vhs" in p: ev("vhs", P[j] + 3, -3 + 4 * p["vhs"], p["n"] / F - .1); ev("crt_zumba", P[j], 3, p["n"] / F)
        t = p.get("tin", ("",))[0]
        if t: ev({"ea_cinta": "vhs", "ea_canal": "canal", "ea_apaga": "crt_off", "ea_matriz": "codigo_f"}[t], P[j], 5, .8)
        for w, c in p.get("frase", []): ev("tecla", P[j] + c, 1)
    ev("robot", P[2] + 2, 2, 1.3); ev("glitch_l", P[4] + 4, 3, 1.3); ev("subdrop", P[5] + 1, 2); ev("riser", P[6] + 30, 0, .9); ev("brillo", P[6] + 33, 3); ev("hit", P[7] + 5, 2); ev("sub", P[7] + 5, 2)
    fx = foley.mezcla(E, fin); n = int(fin * SR); fx = fx[:n]; t = np.arange(n) / SR; x = np.zeros((n, 2), np.float32)
    for a, b, N in ((0, P[2], (45, 52, 57, 60)), (P[2], P[4], (41, 53, 57, 60)), (P[4], P[5] + 3, (40, 52, 56, 59)), (P[6] + 6, P[7], (41, 53, 57, 64)), (P[7], P[8] + 20, (48, 55, 60, 64, 67))):          # la menor que se gasta → do mayor
        i0, i1 = int(a / F * SR), min(n, int((b + 8) / F * SR)); q = t[i0:i1] - t[i0]; env = np.minimum(1, q / .3) * np.clip((q[-1] - q) / .35, 0, 1); gasta = .02 if a >= P[6] else .10 + .25 * a / P[5]
        for j, m in enumerate(N): f = 440 * 2 ** ((m - 69) / 12) * (1 + gasta * .06 * np.sin(2 * np.pi * .7 * q + j)); y = np.sin(2 * np.pi * np.cumsum(f) / SR) + .3 * np.sin(4 * np.pi * np.cumsum(f) / SR); x[i0:i1] += (y * env * .055)[:, None]          # el lloro de la cinta crece con cada pasada
        for k, c in enumerate(np.arange(a, min(b, P[8]), 6)):
            i = int(c / F * SR); d = np.arange(int(1.1 * SR)) / SR; m = N[1 + (k * 2) % (len(N) - 1)] + 12; g = np.sin(2 * np.pi * 440 * 2 ** ((m - 69) / 12) * d * (1 + gasta * .02 * np.sin(5 * d))) * np.exp(-d * 5) * .10; e = min(n, i + len(d)); pan = .5 + .3 * np.sin(k * 2.); x[i:e, 0] += g[:e - i] * (1 - pan) * 1.5; x[i:e, 1] += g[:e - i] * pan * 1.5
    x *= np.interp(t * F, [P[8] - 26, P[8] - 1], [1, 0])[:, None]; fx *= np.interp(t * F, [P[8] - 14, P[8] - 1], [1, 0])[:, None]; m = np.tanh((fx * 1.4 + x) * 1.3) / 1.3; syn.escribir_wav(sale + ".wav", m)
    subprocess.run(["ffmpeg", "-nostdin", "-y", "-v", "error", "-i", mudo, "-i", sale + ".wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", "loudnorm=I=-14:TP=-2:LRA=11,apad", "-t", str(fin), "-ar", "48000", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", sale], check=True); os.remove(sale + ".wav"); print("listo:", sale)


if __name__ == "__main__":
    if sys.argv[1:2] == ["sonido"]: sonido(*sys.argv[2:4])
    else: [json.dump(edl(v), open(os.path.join(HERE, n), "w"), ensure_ascii=False, indent=1) for n, v in (("muestra_169.json", False), ("muestra_916.json", True))]
