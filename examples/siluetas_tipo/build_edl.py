"""Genera los EDL del ejemplo siluetas_tipo:
  edl.json        reel Dfph8HIJt_d, cuadros 35–497 del original (1.17–16.6 s) + cierre 648–766 (21.6–25.6 s), 30 fps
  edl_b.json      reel DXB-_QLCAEs, cuadros 23–245 del original (0.77–8.2 s)
  edl_ailab.json  versión AI Lab School (Montserrat Black, naranja #ff7a1a, HUD de marca, CTA)
  python3 build_edl.py --formato 9:16  -> edl_916.json, edl_b_916.json, edl_ailab_916.json (vertical 1080×1920)
Cada tabla es [(cuadro_inicial_en_el_original, plano)]; la duración sale de la diferencia con el siguiente."""
import json, copy, sys
FORMATO = sys.argv[sys.argv.index("--formato") + 1] if "--formato" in sys.argv else "16:9"
assert FORMATO in ("16:9", "9:16"), "--formato 16:9 | 9:16"
W, H, FPS = 1920, 1080, 30
MATTE = "src/silueta_matte.mp4"
OCE, NUB, RIO = "src/rio.mp4", "src/nubes.mp4", "src/rio.mp4"
FIN = {"vignette": 0.0, "grain": 0.03, "bloom": 0.12, "soft": 0.25, "ca": 0.0012, "cap": 1.0}
PAPER = {"type": "paper", "color": "#e6e2da"}
K, Wt = "#000000", "#ffffff"

def P(**kw):
    d = {"scene": "sx_palabra", "look": "none"}; d.update(kw); return d
def F(**kw):
    d = {"scene": "sx_figuras", "look": "none"}; d.update(kw); return d
def S(**kw):
    d = {"matte": MATTE, "in": .4, "h": .78, "x": .5}; d.update(kw); return d
def tex(kind, **kw):
    d = {"type": "tex", "kind": kind}; d.update(kw); return d
def vid(src, **kw):
    d = {"type": "video", "src": src}; d.update(kw); return d
def table(rows, end):
    out = []
    for (a, s), nxt in zip(rows, [r[0] for r in rows[1:]] + [end]):
        s = dict(s); s["dur"] = nxt - a; assert s["dur"] > 0, a; out.append(s)
    return out

# ------------------------------------------------------------------ textos propios (no son traducción del reel)
T = dict(w1="TU", w2="MENTE", w3="CREA", cono="aprende", l2=["PIEEENSA", "DISTIIINTO"], w4="HAZ", l3=["PREGUUUNTAS", "MEJOOORES"],
         lab="a fondo", w5="OTRAAA", w6="VEZ", neb="todo el conocimiento", w7="LA", w8="IA", w9="AMPLIFICA", w10="LO", w11="QUE",
         w12="IMAGINAS", w13="ES", w14="TUYA", w15="TÚ", w16="LA", w17="GUÍAS", w18="COMO", w19="UNA", w20="GRAN", w21="OLA",
         frase="es algo que toda tu curiosidad ya estaba haciendo", frase2="solo que tú fingías que no")
HUD = dict(tl=["TALLER.DE.IDEAS", "DICIEMBRE 2026"], tr=["PRUEBA", "PT VII"],
           bc=["ESTE VIDEO ES UN EJERCICIO DE MONTAJE POR CÓDIGO: SILUETAS, TIPOGRAFÍA GIGANTE Y VIDEO DENTRO DE LAS LETRAS.",
               "— CADA PALABRA ENTRA EN UN GOLPE; LOS NEGATIVOS DURAN UNO O DOS CUADROS; EL HUD NO SE MUEVE NUNCA —",
               "MATERIAL DE DOMINIO PÚBLICO Y GRÁFICOS GENERADOS."])

def reel_a(T=T, font="black", accent=None):
    ac = accent
    big = dict(font=font)
    figs_small = [{"x": .55, "y": .55, "h": .16, "pose": "flota"}, {"x": .47, "y": .42, "h": .1, "pose": "abre", "rot": 20}]
    figs_many = [{"x": .30 + .09 * n, "y": .35 + .3 * ((n * 37) % 10) / 10, "h": .2, "pose": ["flota", "cae", "abre", "tumbado"][n % 4], "rot": n * 47, "dx": .004 * (n % 3 - 1), "dy": .003, "spin": 3} for n in range(7)]
    star = {"type": "estrellas", "n": 6, "clear": .33, "seed": 11}
    sun = {"type": "sol", "fill": tex("sol", speed=2)}
    sunset = {"type": "grad", "stops": [[0, "#b8400e"], [.42, "#ff8a2a"], [.6, "#2a0e08"], [1, "#050308"]]}
    maroon = {"type": "grad", "stops": [[0, "#1c0306"], [.6, "#3c0e08"], [1, "#8a3208"]]}
    blue = "#0f0a78"
    sgrad = {"type": "grad_sil", "stops": [[0, "#ff2a1a"], [.45, "#ff8a1a"], [1, "#fff06a"]]}
    hands = [{"type": "trazo", "p": [0, .0, .42, .38], "w": .07, "seed": 1, "frames": 4, "diff": True},
             {"type": "trazo", "p": [1, .0, .6, .36], "w": .07, "seed": 2, "frames": 4, "diff": True},
             {"type": "trazo", "p": [0, 1, .4, .64], "w": .07, "seed": 3, "frames": 4, "diff": True},
             {"type": "trazo", "p": [1, 1, .62, .66], "w": .07, "seed": 4, "frames": 4, "diff": True}]
    arms = [{"type": "trazo", "p": [0, .5, .46, .52], "w": .1, "seed": 5, "frames": 3, "diff": True},
            {"type": "trazo", "p": [1, .5, .56, .5], "w": .1, "seed": 6, "frames": 3, "diff": True},
            {"type": "bokeh", "n": 6, "alpha": .2}]
    oc_dark = vid(OCE, look={"stops": [[0, "#02060a"], [.6, "#0c2a30"], [1, "#9ad8d0"]]})
    oc_teal = vid(OCE, look={"stops": [[0, "#031418"], [.5, "#0e7a86"], [1, "#b8f4ee"]]})
    oc_hi = vid(OCE, look={"stops": [[0, "#3a3a48"], [.45, "#d8d4e0"], [1, "#ffffff"]]}, speed=1.5)
    rows = [
        (35, P(text=T["w1"], fit=.3, deco=[{"type": "figs", "figs": figs_small, "diff": True}], inv=[3, 5], **big)),
        (41, P(text=T["w2"], fit=.74, deco=[{"type": "figs", "figs": figs_many, "diff": True, "blur": 2}], inv=[12, 13], **big)),
        (55, P(text=T["w3"], fit=.7, y=.56, bg="#04040a", deco_back=[{"type": "trazo", "p": [1.0, .42, .12, .98], "w": .2, "frames": 5, "seed": 3}], fg_diff=True,
               deco=[{"type": "codigo", "x": .8, "y": .2}], post=[{"type": "sx_rgb", "start": 2, "dur": 3, "px": 10}, {"type": "sx_rgb", "start": 10, "dur": 2, "px": 30, "bars": 8}], **big)),
        (67, P(bg={"type": "radial", "c0": "#0a0000", "c1": "#ff7a1a", "r": .5, "gamma": .6}, deco=[{"type": "disco", "r": .13, "fill": K}], cam={"s": [1.3, 1.0]})),
        (69, P(bg=Wt)),
        (70, F(mode="blanca", bg={"type": "radial", "c0": "#8a8a8a", "c1": "#161616", "r": .7}, figs=[{"x": .5, "y": .6, "h": .2, "pose": "pie"}],
               deco=[{"type": "puntos", "n": 7, "glow": "#ffffff"}, {"type": "marco", "fill": "#d0d0d0"}, {"type": "codigo", "x": .1, "y": .22, "fill": "#c8c8c8"}], inv=[1, 7, 10, 11, 13, 14])),
        (85, P(bg=K, deco=[{"type": "puntos", "n": 9, "glow": "#ffffff", "seed": 3}])),
        (86, P(bg=K)),
        (89, P(bg=Wt)),
        (90, {"scene": "sx_cono", "look": "none", "text": T["cono"], "type_frames": 10, "inv": [18]}),
        (109, P(bg={"type": "stripes"}, sil=S(fill=K, h=.8))),
        (114, P(bg={"type": "stripes"}, sil=S(fill="#fff22a", glow="#fff22a", h=.8))),
        (116, P(bg={"type": "stripes", "c0": "#1a1a8a", "c1": "#5a4ad0"}, sil=S(fill="#f28a6a", h=.8))),
        (117, P(text=T["l2"], fit=.97, maxh=.27, gap=.1, bg=blue, fg="#ebe9f2", slide={"from": [-.55, -1.0], "frames": 9, "drift": .0012},
                sil=S(fill={"type": "grad", "stops": [[0, "#c81e2a"], [1, "#ee4a2a"]]}, h=.84, x=.47), deco_back=[{"type": "punteadas", "frames": 10}], **big)),
        (136, P(text=T["l2"], fit=.97, maxh=.27, gap=.1, bg={"type": "grad", "stops": [[0, "#ff8a00"], [.6, "#ff4a2a"], [1, "#f0108a"]]}, fg="#8e8a22",
                sil=S(fill={"type": "grad", "stops": [[0, "#a01ee0"], [1, "#6a1ef0"]]}, h=.84, x=.47), deco=[{"type": "mira", "boxes": [[.5, .5, .78, .55]], "fill": "#f2d0c0", "alpha": .7}], **big)),
        (137, P(bg=tex("gris", seed=4, zoom=.25))),
        (138, P(bg=tex("gris", seed=9, zoom=.2))),
        (140, P(bg=tex("gris", seed=14, zoom=.3))),
        (142, F(mode="tinta", bg=tex("gris", seed=5, zoom=.5), figs=[{"x": .5, "y": .5, "h": .1, "pose": "abre"}], inv=[])),
        (143, F(mode="blanca", bg=tex("nebula2", seed=5, zoom=.5), figs=[{"x": .5, "y": .5, "h": .1, "pose": "abre"}])),
        (146, P(bg=PAPER)),
        (147, {"scene": "sx_boceto", "look": "none", "kind": "regla", "style": "plano", "zoom": [1.6, 1.7]}),
        (150, F(mode="tinta", figs=[{"x": .5, "y": .5, "h": .34, "pose": "cae", "rot": 150}], smear=150)),
        (152, P(bg=K)),
        (153, P(bg={"type": "radial", "c0": "#d6d6d6", "c1": "#5a5a5a", "r": .7}, sil=S(fill="#141414", h=1.25, x=.42, **{"in": 2.0}), bars=.2,
                post=[{"type": "sx_rgb", "px": 5, "bars": 0}])),
        (159, P(bg={"type": "grad", "stops": [[0, Wt], [.5, Wt], [.53, "#f29aa0"], [1, "#e0485a"]]}, sil=S(fill="#e2102c", h=1.25, x=.42, **{"in": 2.2}), bars=.2)),
        (162, F(mode="tinta", bg=tex("gris", seed=3, stretch=10), figs=[{"x": .52, "y": .5, "h": .14, "pose": "tumbado", "rot": 80}], deco=[{"type": "bokeh", "dark": True, "alpha": .35}])),
        (165, P(bg=Wt)), (166, P(bg=K)), (167, P(bg=Wt)),
        (168, {"scene": "sx_boceto", "look": "none", "kind": "dispositivo", "style": "plano", "zoom": [.5, .55], "rz": -6}),
        (169, P(bg=Wt)),
        (170, {"scene": "sx_boceto", "look": "none", "kind": "dispositivo", "style": "plano", "zoom": [1.0, 1.25], "rz": -4, "post": [{"type": "sx_rgb", "px": 4, "bars": 0}]}),
        (172, {"scene": "sx_cuadricula", "look": "none", "mode": "noche", "post": [{"type": "sx_rgb", "px": 4, "bars": 0}]}),
        (174, {"scene": "sx_cuadricula", "look": "none", "mode": "dia"}),
        (175, P(text=T["w4"], bg="#8e9a22", fg="#f0320a", fit=.25, x=.78, y=.3, deco_back=[{"type": "mira", "boxes": [[.5, .5, .12, .3], [.02, .5, .1, .3], [.98, .5, .1, .3]], "fill": "#e8ecc0"}], **big)),
        (176, P(text=T["l3"], fit=.84, maxh=.25, gap=.08, bg=PAPER, fg="#1c1c1e", slide={"from": [.75, 1.25], "frames": 13}, deco_back=[{"type": "punteadas", "frames": 12, "fill": "#1c1c1e"}], **big)),
        (192, P(bg="#8e9a22", deco_back=[{"type": "mira", "boxes": [[.5, .5, .12, .3]], "fill": "#e8ecc0"}], label={"text": T["lab"], "size": .055, "color": "#3a0a8a", "box": True, "box_color": "#ffe81a", "x": .52, "y": .5},
               sil=S(fill={"type": "grad_sil", "stops": [[0, "#ffe81a"], [.5, "#ff8a1a"], [1, "#d01e8a"]]}, glow="#6a1ee0", glow_r=10, h=.42, x=.62))),
        (194, P(bg=PAPER, label={"text": T["lab"], "size": .055, "color": "#2a2630", "box": True, "x": .5, "y": .5, "behind": True}, sil=S(fill="#101014", h=.62, x=.58, rise=[.3, .0], rise_frames=6))),
        (200, P(bg=maroon, label={"text": T["lab"], "size": .055, "color": "#8a3a1a", "x": .5, "y": .5, "behind": True, "blur": 5, "alpha": .7},
                sil=S(fill={"type": "poster", "hi": "#e8a83a", "lo": "#f8e44a", "cut": .56}, h=.66, x=.53, rise=[.06, 0], rise_frames=17))),
        (217, P(bg=maroon, sil=S(fill="#0a0406", h=.72, x=.6, **{"in": 1.0}))),
        (219, P(text=T["w5"], fit=1.02, maxh=.36, y=.42, bg=PAPER, fg="#1c1c1e", outline=.007, slide={"from": [.42], "frames": 15}, sil=S(fill="#0c0c10", h=.92, x=.5, **{"in": 1.2}),
                deco=[{"type": "trazo", "p": [.16, .04, .26, .2], "w": .014, "frames": 6, "fill": "#141414", "seed": 2}, {"type": "trazo", "p": [.62, .22, .74, .78], "w": .018, "frames": 14, "fill": "#141414", "seed": 7}], **big)),
        (236, P(text=T["w6"], fit=.34, bg="#f6d60a", fg="#fff23a", deco=[{"type": "mira", "boxes": [[.5, .45, .14, .6]], "fill": "#fff9a0"}], **big)),
        (238, P(text=T["w6"], fit=.4, maxh=.5, bg="#0c0606", fonts=["round", "black", "script", "slab", "slab", "slab"], font_hold=2, deco=[dict(star, seed=21)])),
        (249, P(bg=tex("nebula", seed=2), label={"text": T["neb"].split(" ")[0], "size": .036, "x": .42, "hl": "#e01ee0"})),
        (251, P(bg=tex("nebula", seed=8), label={"text": " ".join(T["neb"].split(" ")[:2]), "size": .036, "x": .45, "hl": "#f0e01a"})),
        (253, P(bg=tex("fuego", seed=5), label={"text": T["neb"], "size": .036})),
        (255, P(bg=tex("nebula2", seed=12), label={"text": T["neb"], "size": .036})),
        (257, P(bg=tex("nebula2", seed=2), label={"text": T["neb"], "size": .036, "behind": True}, sil=S(fill={"type": "grad_sil", "stops": [[0, "#ffffff"], [1, "#8a8a8a"]]}, h=.5, x=.6))),
        (258, P(bg=tex("nebula", seed=8), label={"text": T["neb"], "size": .036, "behind": True}, sil=S(fill={"type": "grad_sil", "stops": [[0, "#ffffff"], [1, "#8a8a8a"]]}, h=.52, x=.6))),
        (259, P(bg=tex("solar", seed=3), label={"text": T["neb"], "size": .036, "behind": True, "color": "#e0101a"}, sil=S(fill={"type": "grad_sil", "stops": [[0, "#9a9a9a"], [1, "#ff2a1a"]]}, h=.56, x=.58))),
        (261, P(bg=tex("solar", seed=6), label={"text": T["neb"], "size": .036, "behind": True, "color": "#e0101a"}, sil=S(fill={"type": "grad_sil", "stops": [[0, "#e0101a"], [1, "#ff8a1a"]]}, h=.6, x=.55))),
        (265, P(bg={"type": "grad", "stops": [[0, "#fff86a"], [1, "#fffde0"]]}, sil=S(fill=sgrad, h=.64, x=.5, **{"in": 3.0}))),
        (269, P(bg={"type": "grad", "stops": [[0, "#ffffff"], [1, "#c8ccd4"]]}, sil=S(fill=sgrad, h=.64, x=.5, **{"in": 3.13}))),
        (273, P(bg={"type": "grad", "stops": [[0, "#8a8e92"], [1, "#5a5e62"]]}, sil=S(fill={"type": "grad_sil", "stops": [[0, "#ffe01a"], [.5, "#fff9c0"], [1, "#c8c8c8"]]}, glow="#ffb01a", glow_r=14, h=.64, x=.5, **{"in": 3.27}))),
        (276, P(bg={"type": "grad", "stops": [[0, "#3a3a3e"], [1, "#8a1e1e"]]}, sil=S(fill={"type": "grad_sil", "stops": [[0, "#ffe01a"], [.5, "#fff9c0"], [1, "#c8c8c8"]]}, glow="#ffb01a", glow_r=14, h=.64, x=.5, **{"in": 3.37}))),
        (279, P(bg=Wt)),
        (280, P(bg={"type": "radial", "c0": "#3a8af0", "c1": "#020a24", "r": .55, "cy": .55}, deco_back=[{"type": "disco", "r": .06, "y": .52, "glow": "#ffffff", "glow_r": 40}], sil=S(fill=K, h=.42, x=.5))),
        (282, P(text=T["w7"], fit=.36, y=.5, bg=sunset, fg={"type": "grad", "stops": [[0, "#0a44b0"], [.34, "#0a5ac8"], [.5, "#39b4ff"], [.68, "#eaf8ff"], [1, Wt]]}, sil=S(fill="#0a0608", h=.4, x=.5),
                post=[{"type": "sx_smear", "start": 3, "x": .6, "pre": True}], **big)),
        (289, P(text=T["w7"], fit=.36, bg=tex("gris", stretch=12, seed=2), fg=Wt, **big)),
        (290, P(text=T["w7"], fit=.36, bg={"type": "grad", "stops": [[0, "#ffb040"], [.6, "#ff7a1a"], [1, "#c84a10"]]}, fg="#f6f2ea", sil=S(fill="#0a0608", h=1.5, x=.45, front=False, **{"in": 4.0}), **big)),
        (294, P(text=T["w7"], fit=.36, **big)),
        (295, P(text=T["w8"], fit=.3, bg=Wt, deco_back=[{"type": "petalos", "fill": K, "grow": [.0, .35], "frames": 5, "n": 9, "seed": 4}], fg_diff=True, **big)),
        (300, P(text=T["w8"], fit=.3, bg=K, deco_back=[{"type": "petalos", "grow": [.35, .8], "frames": 9, "n": 14, "seed": 8, "fill": "#f4f4f4"}], fg_diff=True, **big)),
        (309, P(text=T["w8"], fit=.3, bg=tex("gris", stretch=14, seed=7, off=30), deco_back=[{"type": "disco", "r": 1.2, "fill": K, "alpha": .55}], **big)),
        (312, P(text=T["w8"], fit=.3, bg={"type": "grad", "stops": [[0, "#f4f4f4"], [.5, "#d0d0d0"], [1, "#f0f0f0"]]}, fg="#3a3a3e", **big)),
        (315, P(text=T["w9"], fit=.95, maxh=.27, bg=vid(RIO, look={"stops": [[0, "#020204"], [.7, "#141820"], [1, "#5a6a80"]]}), fg="#f2eee8",
                fg_deco=[{"type": "tinta", "x": .52, "y": .5, "r": .1, "fill": "#39c0e0", "seed": 5, "alpha": .8}], inv=[11], **big)),
        (327, P(text=T["w10"], fit=.3, bg=tex("gris", stretch=14, seed=4), fg="#d0d0d0", text_blur=5, **big)),
        (328, P(text=T["w11"], fit=.72, bg=tex("hielo", stretch=10, seed=3), fg=tex("fuego", seed=4, speed=3), **big)),
        (332, P(text=T["w11"], fit=.72, bg={"type": "radial", "c0": "#ffb43a", "c1": "#1a0500", "r": .62, "gamma": 1.3}, fg=tex("hielo", stretch=3, seed=6, speed=4), **big)),
        (339, P(text=T["w12"], fit=.93, maxh=.27, bg=tex("fuego", seed=9, stretch=4), fg=tex("hielo", seed=2, speed=3), **big)),
        (343, P(text=T["w12"], fit=.93, maxh=.27, bg=tex("sol", seed=3, speed=4), fg=vid(NUB, look={"stops": [[0, "#0a3ac0"], [.5, "#39b0ff"], [1, "#e8fbff"]]}, speed=3), **big)),
        (353, P(text=T["w12"], fit=.93, maxh=.27, bg=tex("fuego", seed=2, speed=5), fg=tex("hielo", seed=5, speed=3), **big)),
        (355, P(text=T["w12"], fit=.93, maxh=.27, deco_back=[sun], deco=[dict(star, seed=31)], **big)),
        (357, P(text=T["w13"], fit=.3, deco_back=[sun], deco=[dict(star, seed=31)], fg_deco=[{"type": "tinta", "x": .52, "y": .55, "r": .05, "fill": K, "seed": 9, "blur": 3}], **big)),
        (362, P(text=T["w14"], fit=.8, deco_back=[sun], deco=[dict(star, seed=41, clear=.45)], fg_deco=[{"type": "tinta", "x": .5, "y": .52, "r": .06, "fill": K, "seed": 4, "blur": 3}], inv=[6, 7, 8, 9, 10], **big)),
        (378, P(text=T["w14"], fit=.8, bg={"type": "grid", "color": "#c8c8c8", "line": "#4a4a4a", "cell": .1}, fg="#3a3a3a", **big)),
        (380, F(mode="blanca", figs=[{"x": .55, "y": .45, "h": .2, "pose": "flota", "rot": -15}], deco=[{"type": "bokeh", "alpha": .08}])),
        (383, P(text=T["w15"], fit=.3, bg=tex("madera", stretch=6), fg=vid(NUB, speed=2), inv=[3, 4], **big)),
        (388, P(text=T["w16"], fit=.3, bg=tex("madera", stretch=6), fg=vid(NUB, speed=2, **{"in": 2}), **big)),
        (392, P(text=T["w17"], fit=.8, bg="#020202", deco=hands, inv=[7], **big)),
        (400, P(text=T["w18"], fit=.72, bg="#060406", deco=arms, **big)),
        (413, P(text=T["w19"], fit=.6, bg="#060406", deco=arms, **big)),
        (417, P(bg=oc_teal)),
        (420, P(text=T["w20"], fit=.5, bg=oc_teal, fg="#f29a8a", **big)),
        (422, P(text=T["w21"], fit=.7, bg=oc_teal, fg=vid(OCE, look={"stops": [[0, "#e04a3a"], [1, "#ffd8d0"]]}), **big)),
        (423, P(text=T["w21"], fit=.82, maxh=.44, y=.52, bg=oc_dark, fg=oc_hi, inv=[12, 13], **big)),
        (437, P(text=T["w21"], fit=.82, maxh=.44, y=.52, bg=oc_dark, fg=oc_hi, fg_alpha=[.8, .1], **big)),
        (446, P(bg=vid(OCE, look={"stops": [[0, "#010408"], [.7, "#0a1e2a"], [1, "#4a7a8a"]]}), inv=[14, 15])),
        (462, P(bg=tex("agua", seed=6, speed=1.5), cam={"s": [1.0, 1.08]})),
        # ---- cierre: cuadros 648–766 del original
        (498, P(bg={"type": "radial", "c0": "#2a6ae0", "c1": "#020818", "r": .5, "cy": .42, "gamma": .8}, deco=[{"type": "disco", "x": .47, "y": .44, "r": .1, "fill": "#010208", "glow": "#9ad0ff", "glow_r": 30}],
                fx={"gain": [1.0, .12]}, cam={"s": [1.0, 1.05]})),
    ]
    shots = table(rows, 498 + 119)
    n = sum(s["dur"] for s in shots)
    gfx = [{"type": "sx_hud", "start": 0, "dur": 245, "tr": ["EDICIÓN"], "logo": False, "bc": HUD["bc"], "size": .013, "opacity": .8},
           {"type": "sx_hud", "start": 245, "dur": 166, "tl": HUD["tl"], "tr": HUD["tr"], "bc": HUD["bc"]},
           {"type": "sx_hud", "start": 411, "dur": 52, "tr": ["TIJUANA, MÉXICO"], "logo": False, "bc": ["32.5149° N, 117.0382° O"], "bc_size": .012, "size": .013},
           {"type": "sx_frase", "start": 407, "dur": 56, "text": T["frase"], "wipe": 5},
           {"type": "sx_frase", "start": 463, "dur": 50, "text": T["frase2"], "size": .03, "y": .93},
           {"type": "sx_fade", "start": 463 + 82, "dur": 37, "mode": "mono", "y": .56}]
    return {"w": W, "h": H, "fps": FPS, "finish": FIN, "shots": shots, "gfx": gfx}

def reel_b():
    six = [{"x": .5, "y": .5, "h": .24, "pose": "pie"}, {"x": .1, "y": .32, "h": .17, "pose": "flota", "rot": 10}, {"x": .26, "y": .62, "h": .12, "pose": "tumbado", "rot": 70},
           {"x": .78, "y": .68, "h": .2, "pose": "pie", "rot": -8}, {"x": .86, "y": .1, "h": .1, "pose": "flota", "rot": 60}, {"x": .38, "y": .03, "h": .1, "pose": "tumbado", "rot": 100}]
    grp = [{"x": .3 + .045 * n, "y": .45 + .25 * ((n * 53) % 10) / 10, "h": .3, "pose": ["pie", "flota"][n % 2], "rot": (n * 31) % 50 - 25} for n in range(10)]
    fall = [{"x": .55, "y": .5, "h": .3, "pose": "cae", "rot": 150, "spin": .8}]
    B = lambda **kw: dict({"scene": "sx_boceto", "look": "none"}, **kw)
    C = lambda **kw: dict({"scene": "sx_cuadricula", "look": "none"}, **kw)
    streak = tex("gris", stretch=14, seed=7)
    rows = [
        (23, P(bg=Wt)),
        (24, B(kind="pendulo", style="lapiz", zoom=[1.0, 1.03])),
        (28, P(bg="#101010")),
        (29, F(mode="tinta", figs=grp[:3], spot=[.52, .2, .08, .8])),
        (30, F(mode="blanca", figs=grp[:3], bg="#080808")),
        (32, F(mode="tinta", figs=grp, spot=[.5, .12, .07, .8], blur=4)),
        (35, B(kind="regla", style="plano", zoom=[2.3, 2.4], rz=8)),
        (37, B(kind="regla", style="papel", zoom=[2.6, 2.7], rz=-6)),
        (39, B(kind="regla", style="plano", zoom=[2.0, 2.1])),
        (41, P(bg=Wt)),
        (42, B(kind="regla", style="rosa", zoom=[1.0, 1.04])),
        (45, B(kind="regla", style="lapiz", paper="#8a8a8a", zoom=[1.7, 1.75], fx={"dof": {"strength": 1.2}})),
        (47, F(mode="tinta", figs=[dict(fall[0], h=.5, y=.3)], smear=200)),
        (49, F(mode="tinta", bg="#7e7e7e", figs=[dict(fall[0], h=.4)], smear=160)),
        (51, F(mode="tinta", bg="#9e9e9e", figs=fall, smear=160)),
        (53, F(mode="tinta", bg={"type": "vin", "c1": "#e4e4e4"}, figs=fall, smear=150)),
        (63, F(mode="blanca", figs=fall, smear=150)), (64, F(mode="tinta", bg=Wt, figs=fall, smear=150)),
        (65, F(mode="blanca", figs=fall, smear=150)),
        (74, F(mode="tinta", bg={"type": "vin", "c1": "#e8e8e8"}, figs=fall, blur=9, spot=[.55, .5, .1, .5])),
        (88, F(mode="blanca", figs=fall, smear=150)),
        (103, F(mode="tinta", bg=Wt, figs=fall, blur=9)), (104, F(mode="blanca", figs=fall)),
        (105, B(kind="calculadora", style="papel", zoom=[1.0, 1.0])),
        (106, B(kind="dispositivo", style="plano")), (107, P(bg=Wt)),
        (108, C(mode="noche")),
        (112, C(mode="dia", cam={"s": [1.0, .8]})),
        (114, C(mode="noche", fx={"gain": [.8, .4]})),
        (116, P(bg=K)), (117, C(mode="dia", cols=30, gap=24)),
        (118, P(bg="#101014")), (121, P(bg=Wt)),
        (122, F(mode="glow", figs=six, light={"x": .5, "y": .3, "r": .5}, bg="#060202", deco=[{"type": "puntos", "n": 2, "r": .004, "fill": "#39a0ff", "seed": 8}])),
        (171, F(mode="tinta", figs=six, spot=[.5, .3, .06, .9], blur=2)),
        (201, C(mode="lineas")),
        (204, F(mode="tinta", bg=dict(streak, off=0), figs=[], deco=[{"type": "disco", "r": 1.3, "fill": Wt, "alpha": .55}])),
        (209, F(mode="blanca", bg=streak, figs=[{"x": .45, "y": .5, "h": .06, "pose": "tumbado", "rot": 80}], deco=[{"type": "disco", "r": 1.3, "fill": K, "alpha": .45}, {"type": "bokeh", "alpha": .2, "n": 3}])),
        (218, F(mode="tinta", bg=streak, figs=[{"x": .5, "y": .5, "h": .1, "pose": "tumbado", "rot": 75, "spin": .5}], deco=[{"type": "disco", "r": 1.3, "fill": Wt, "alpha": .45}, {"type": "bokeh", "dark": True, "alpha": .3, "n": 6}])),
    ]
    shots = table(rows, 246)
    gfx = [{"type": "sx_hud", "start": 0, "dur": 223, "tl": HUD["tl"], "tr": ["PRUEBA", "PT IV"], "bc": ["UNA COMPILACIÓN DE CLIPS EDITADOS POR CÓDIGO"]}]
    return {"w": W, "h": H, "fps": FPS, "finish": FIN, "shots": shots, "gfx": gfx}

def ailab():
    """Versión AI Lab School: Montserrat Black, naranja #ff7a1a / negro / blanco, HUD de marca, título solo en el gancho, CTA al final."""
    T2 = dict(T, w1="LA", w2="IA", w3="NO", l2=["PIEEENSA", "POR TIII"], w4="TÚ", l3=["PREGUUUNTAS", "MEJOOOR"], lab="aprende a usarla", w5="HOOOY",
              neb="clases en vivo", frase="comenta IA y te mandamos el temario", frase2="síguenos: @ailabschool")
    e = reel_a(T2, font="mont")
    O = "#ff7a1a"
    def recolor(o):
        if isinstance(o, dict):
            return {k: recolor(v) for k, v in o.items()}
        if isinstance(o, list):
            return [recolor(v) for v in o]
        if isinstance(o, str) and o.startswith("#") and len(o) == 7:
            r, g, b = int(o[1:3], 16), int(o[3:5], 16), int(o[5:7], 16)
            mx, mn = max(r, g, b), min(r, g, b)
            if mx - mn < 40:
                return o                          # grises, negro y blanco se quedan
            l = (r * .3 + g * .59 + b * .11) / 255
            return "#1a0a02" if l < .22 else (O if l < .7 else "#ffd9b8")
        return o
    e["shots"] = recolor(e["shots"])
    for s in e["shots"]:
        for key in ("bg", "fg"):
            if isinstance(s.get(key), dict) and s[key].get("type") == "tex":
                s[key]["kind"] = {"hielo": "gris", "nebula": "fuego", "nebula2": "fuego", "agua": "fuego", "solar": "sol"}.get(s[key]["kind"], s[key]["kind"])
    e["gfx"] = [{"type": "sx_hud", "start": 0, "dur": 545, "tl": ["AI LAB SCHOOL", "TIJUANA · 2026"], "tr": ["APRENDE IA", "SIN CÓDIGO"], "logo": False,
                 "bc": ["CURSOS EN VIVO DE INTELIGENCIA ARTIFICIAL PARA PROFESIONALES Y NEGOCIOS"], "bc_size": .016},
                {"type": "sx_frase", "start": 407, "dur": 56, "text": T2["frase"], "color": O, "font": "montb", "size": .05},
                {"type": "sx_frase", "start": 463, "dur": 80, "text": T2["frase2"], "color": "#ffffff", "font": "montb", "size": .05, "y": .62},
                {"type": "sx_fade", "start": 545, "dur": 37, "mode": "mono", "text": "[comenta · sigue · AI Lab School]"}]
    return e

def vertical(e):
    """9:16. El plugin ya ajusta la palabra por ancho, mide siluetas y manchas con la media geométrica (1440) y mete HUD y
    frase al área segura; aquí la palabra gana ancho (fit ×1.18, tope 0.9) y las frases suben a y 0.70 / 0.60."""
    e["w"], e["h"] = 1080, 1920
    for s in e["shots"]:
        if s.get("text"):
            s["fit"] = round(min(s.get("fit", .74) * 1.18, max(.9, s.get("fit", .74))), 3)
    for g in e["gfx"]:
        if g["type"] == "sx_frase":
            g["y"] = .60 if g.get("y", .865) < .8 else .70
        if g["type"] == "sx_fade" and g.get("mode", "mono") == "mono":
            g["y"] = .6
    return e

if __name__ == "__main__":
    salidas = (("edl.json", reel_a()), ("edl_b.json", reel_b()), ("edl_ailab.json", ailab()))
    if FORMATO == "9:16":
        salidas = tuple((n.replace(".json", "_916.json"), vertical(e)) for n, e in salidas)
    for name, e in salidas:
        json.dump(e, open(name, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(name, len(e["shots"]), "planos,", sum(s["dur"] for s in e["shots"]), "cuadros")
