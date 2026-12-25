#!/usr/bin/env python3
"""Partitura → EDL: toma la estructura medida de un video (cortes, transiciones, cámara, color, sonido) y las escenas anotadas,
y arma un EDL nuevo con material y texto propios, completo, en 16:9 o 9:16.

  python3 kit/partitura.py partitura.json --lib carpeta_material --formato 16:9 -o edl.json [--p 720]
  python3 kit/partitura.py partitura.json --lib carpeta --formato 9:16 -o edl_916.json

La partitura trae: planos (cuadros, transición, cámara, color, sonido), escenas (rol, material pedido, textos) y voz_guion.
La carpeta de material trae indice.json: [{"f","tags","foco","color","persona","mate","dur"}]."""
import json, os, argparse, random, sys
HERE = os.path.dirname(os.path.abspath(__file__))
PERSONA = {"lateral", "titulo_detras", "muro", "editorial", "dossier", "papel"}          # roles que piden persona recortada
CLARO = {"tarjeta_blanca", "frase_foto", "fotos_flotantes", "chat", "papel", "documento", "objeto", "ventana_vertical", "odometro"}
SIN_SUB = {"tarjeta_blanca", "tarjeta_negra", "frase_foto", "lateral", "logo", "documento", "periodicos", "terminal", "objeto", "titulo_cine", "negro", "editorial", "papel", "palabra", "titulo_detras"}
TIN = {"barrido/zoom": ("mm_latigo", 5), "desenfoque": ("mm_empuje", 7), "suave": ("blurfade", 7), "destello": ("flash", 3), "negativo": ("mm_estrobo", 2), "negro": ("dip", 4)}
SUST = {"retrato_perfil": ["retrato"], "aula": ["oficina", "multitud"], "escenario": ["multitud"], "guerra_archivo": ["avion", "archivo_bn"], "periodico": ["maquina", "archivo_bn"], "mapa": ["textura", "espacio"], "calle_noche": ["ciudad"], "deporte": ["auto", "multitud"], "laboratorio": ["maquina"], "textura": ["fuego", "mar"], "dinero": ["oficina", "manos"]}

class Material:
    """Reparte clips sin repetir el mismo dentro de los últimos 14 usos y sin perder la etiqueta pedida."""
    def __init__(s, lib, seed, propias=()):
        s.lib = lib; s.L = json.load(open(os.path.join(lib, "indice.json"))); s.uso = {}; s.n = 0; s.r = random.Random(seed); s.r.shuffle(s.L); s.elenco = {}
    def pide(s, tags, persona=False, tomo=None):
        s.n += 1; c = [m for m in s.L if m.get("mate")] if persona else []
        if not c:
            for t in list(tags)+[x for t in tags for x in SUST.get(t, [])]:
                c += [m for m in s.L if t in m["tags"] and m not in c]
                if len(c) >= 6: break
        c = c or s.L; orden = {id(m): k for k, m in enumerate(c)}
        m = min(c, key=lambda m: (s.uso.get(m["f"], -99) > s.n-14, s.uso.get(m["f"], -99), orden[id(m)])); s.uso[m["f"]] = s.n
        return m
    def toma(s, m, dur=1., look=None):
        t = max(0, float(m.get("dur", 4))-dur-.2) if not m["f"].endswith((".jpg", ".png")) else 0
        o = {"src": os.path.join(s.lib, m["f"]), "in": round(s.r.uniform(0, t), 2), "foco": m.get("foco", [.5, .45])}
        if m.get("mate"): o["mate"] = os.path.join(s.lib, m["mate"])
        if look: o["look"] = look
        return o
def mirada(p):
    """El color de cada plano de la referencia como mapa de tres paradas; más saturado = menos mezcla."""
    if p["luma"][2]-p["luma"][0] < 30: return None
    return {"stops": [[0, p["pal"][0]], [.5, p["pal"][1]], [1, p["pal"][2]]], "mix": .8 if p["sat"] < .12 else round(max(.3, .62-.5*p["sat"]), 2)}

def parte_sub(P):
    """p.sub: varias tarjetas dentro de un plano que el medidor no cortó → un plano y una escena por tarjeta."""
    E2, Pl2, fps = [], [], P["fps"]; t0 = [0]
    for x in P["planos"]: t0.append(t0[-1]+x["n"])
    for E in P["escenas"]:
        S = (E.get("p") or {}).get("sub"); a = len(Pl2); G = P["planos"][E["a"]:E["b"]+1]
        if E["a"] == E["b"] and isinstance(S, list) and S and isinstance(S[0], dict) and "s" in S[0]:
            A, Z = t0[E["a"]], t0[E["b"]+1]; b = sorted({A, Z}|{min(Z, max(A, round(v["s"]*fps))) for v in S[1:]}); base = {k: v for k, v in E["p"].items() if k != "sub"}
            for j, (u, w) in enumerate(zip(b, b[1:])):
                if w-u < 3: continue
                v = S[min(j, len(S)-1)]; Pl2.append({**G[0], "n": w-u, "tin": G[0]["tin"] if not j else "corte", "son": G[0]["son"] if not j else ["tic"]}); E2.append({**E, "a": len(Pl2)-1, "b": len(Pl2)-1, "rol": v.get("rol", E["rol"]), "textos": v.get("textos") or [], "p": {**base, **(v.get("p") or {})}, "nota": v.get("nota", "")})
                if v.get("escena"): E2[-1]["escena"] = v["escena"]
        else: Pl2 += G; E2.append({**E, "a": a, "b": len(Pl2)-1})
    return {**P, "escenas": E2, "planos": Pl2}
def rutas(x, lib):
    """Nombres de clip escritos dentro de p (sin carpeta) → ruta dentro de la biblioteca."""
    if isinstance(x, dict): return {k: rutas(v, lib) for k, v in x.items()}
    if isinstance(x, list): return [rutas(v, lib) for v in x]
    if isinstance(x, str) and x.startswith("fonts/"): return os.path.join(HERE, x)
    if isinstance(x, str) and x.lower().endswith((".mp4", ".jpg", ".png")) and os.path.exists(os.path.join(lib, os.path.basename(x))): return os.path.join(lib, os.path.basename(x))
    r = os.path.join(HERE, "recursos", "mm", os.path.basename(x)) if isinstance(x, str) and x.lower().endswith((".jpg", ".png")) else ""
    return r if r and os.path.exists(r) else x
def dirige(p):
    """Material dirigido (p.clip, p.clips) que tu biblioteca no tiene: se quita, y la escena usa una toma con la misma etiqueta."""
    hay = lambda r: isinstance(r, str) and os.path.isabs(r) and os.path.exists(r)
    if p.get("clip") and not hay(p["clip"][0]): p.pop("clip")
    if isinstance(p.get("clips"), list):
        p["clips"] = [{k: v for k, v in c.items() if k != "mate" or hay(v)} for c in p["clips"] if hay(c.get("src"))]
        if not p["clips"]: p.pop("clips")
    return p
def arma(P, lib, formato="16:9", alto=720, mm=None, voz=None, semilla=None):
    P = parte_sub(P); banco = {}; cp0 = rutas(P.get("caption") or {}, lib); w, h = {"16:9": (alto*16//9, alto), "9:16": (alto, alto*16//9), "4:3": (alto*4//3, alto)}[formato]; V = h > w; fps = P["fps"]; Pl = P["planos"]; Mt = Material(lib, semilla or P["id"]); shots = []; tapa = []; f = 0
    for ne, E in enumerate(P["escenas"]):
        G = Pl[E["a"]:E["b"]+1]; gn = sum(x["n"] for x in G); rol = E["rol"]; p = dirige(rutas(dict(E.get("p") or {}), lib)); tags = E.get("tags") or ["archivo_bn"]
        if rol == "otro": rol = "palabra" if E.get("textos") else "metraje"
        quiere = rol in PERSONA or (rol == "fotos_flotantes" and p.get("centro", "") != "texto" and not E.get("textos")); per = quiere and (rol in ("titulo_detras", "lateral") or any(t.startswith("retrato") for t in tags) or rol in ("editorial", "muro"))
        multi = rol in ("fotos_flotantes", "muro", "tablero", "periodicos", "panel", "frase_foto", "terminal", "dossier", "editorial"); T = []
        if per: T.append(Mt.toma(Mt.pide(tags, True), gn/fps, mirada(G[0])))
        if multi: T += [Mt.toma(Mt.pide([tags[b % len(tags)]]), 2) for b in range({"muro": 9, "terminal": 8, "panel": max(3, int(p.get("n") or 3)) if str(p.get("n") or 3).isdigit() else 3}.get(rol, 6))]
        c = f; clave = E.get("reusa"); T = banco.get((clave, "T"), T) if clave else T
        if clave: banco[(clave, "T")] = T
        for j, x in enumerate(G):
            if E.get("escena"): tm = T or banco.setdefault((clave or f"e{ne}", "propia"), ([Mt.toma(Mt.pide(["retrato"], True), gn/fps, mirada(G[0]))] if E.get("persona") else [])+[Mt.toma(Mt.pide([tags[b % len(tags)]]), 2.5) for b in range(int(E.get("n_tomas") or 6))])
            elif clave and (clave, j) in banco: tm = banco[(clave, j)]
            elif multi or per and rol not in ("papel",): tm = T
            elif rol in ("tarjeta_blanca", "tarjeta_negra", "negro", "logo", "odometro", "chat", "grafica", "documento") and p.get("fondo") != "borroso": tm = [None]
            else: tm = [Mt.toma(Mt.pide([tags[j % len(tags)]]+tags, per), x["n"]/fps, mirada(x))]
            if clave: banco[(clave, j)] = tm
            s = {"scene": E.get("escena") or "mm_"+rol, "dur": x["n"], "gi": f-c, "gn": gn, "j": j, "jn": len(G), "esc": ne, "tomas": tm, "textos": E.get("textos") or [], "p": p}
            if x.get("cam"): s["cm"] = x["cam"]
            t, n = TIN.get(x["tin"], (None, 0)); n = min(n, max(1, x["n"]-1)); previo = shots[-1] if shots else None
            misma = j and rol in ("tablero", "lateral", "chat", "grafica", "documento", "terminal", "titulo_detras")
            if rol == "rafaga": s["trat"] = {"negativo": "negativo", "destello": "quemado"}.get(x["tin"], ("natural", "duro", "natural", "color", "natural")[j % 5])
            if t and previo and not misma and n >= 1:
                s["tin"] = {"type": t, "frames": n}
                if t == "flash": s["tin"]["full"] = 1
            Tj = E.get("tins") or {}; tj = Tj[str(j)] if str(j) in Tj else (E.get("tin") if not j else None)      # transición escrita a mano para ese corte
            if tj is not None and previo: s["tin"] = {**tj, "frames": min(tj.get("frames", 3), max(1, x["n"]-1))} if tj else {}
            s["rol"] = E["rol"]; s["son"] = x.get("son", []); s["tr"] = x["tin"]
            if rol in CLARO and p.get("fondo") not in ("negro", "rojo"): s["finish"] = {"vignette": .12, "grain": .025, "bloom": 0, "soft": .15, "ca": .0012, "cap": .97}
            shots.append(s); f += x["n"]
        if E.get("sin_sub") or (cp0.get("oculto") or rol in SIN_SUB and E.get("textos")) and not E.get("con_sub"): tapa.append((c, f))
    pos = []; c = 0                                                                      # sub_pos por escena: {"x","y"} o con xv,yv para vertical
    for E in P["escenas"]:
        n_ = sum(x["n"] for x in Pl[E["a"]:E["b"]+1]); z = E.get("sub_pos") or {}; z = {k: z.get(k+("v" if V else "h"), z.get(k)) for k in ("x", "y")}; z = {k: v for k, v in z.items() if v is not None}
        if z: pos.append((c, c+n_, z))
        c += n_
    capt = []; cp = P.get("caption") or {}; ac = max(1, min(3, int(cp.get("acumula") or 2)))
    z_ = None; marca = []; c = 0
    for E in P["escenas"]:
        n_ = sum(x["n"] for x in Pl[E["a"]:E["b"]+1])
        if E["rol"] == "logo": marca.append((c, c+n_))
        c += n_
    for v in voz or P.get("voz_guion", []):
        ws = v["txt"].split(); tm = v.get("t"); a, b = v["s"]*fps, v["e"]*fps; L = [len(x)+2 for x in ws]; S = sum(L); k = 0
        for q, x in enumerate(ws):
            g = int(tm[q]*fps) if tm else int(a+(b-a)*k/S); k += L[q]
            if any(u <= g < z for u, z in tapa): 
                if capt and "w" in capt[-1]: capt.append({"f": g, "clear": True})
                continue
            z = next((y for u, w_, y in pos if u <= g < w_), None); nv = q % ac == 0 or not capt or "clear" in capt[-1] or z != z_; z_ = z
            if z is None and any(u <= g < w_ for u, w_ in marca): z = {"y": .74}      # la marca del cierre queda libre
            capt.append({"f": g, "w": x.upper() if cp.get("mayus") else x, "new": nv, **({k_: z[k_] for k_ in ("x", "y") if k_ in z} if nv and z else {})})
        capt.append({"f": int(b)+int(.3*fps), "clear": True})
    capt.sort(key=lambda c: (c["f"], "w" in c))
    for c in tapa: capt.append({"f": c[0], "clear": True})
    capt.sort(key=lambda c: (c["f"], "w" in c)); al = float(cp.get("alto") or .034); al = min(max(al, .024), .05); fu = (mm or {}).get("fuente", "Inter")
    # el subtítulo cruza blancos y negros: se funde por contraste en el propio motor (caption_style.auto)
    return {"w": w, "h": h, "fps": fps, "mm": mm or {}, "finish": {"vignette": .34, "grain": .035, "bloom": .1, "soft": .22, "ca": .0014, "cap": 1, "contrast": 1.06, "saturation": 1.05},
            "caption_style": {"size": round((.034 if V else max(al*1.5, .046)), 4), "weight": "Inter-SemiBold" if fu == "Inter" else "SemiBold", "color": "#ffffff", "tracking": -.045, "shadow": .06, "x": .5, "y": .6 if V else float(cp.get("y") or .5), "max_w": .86, "auto": True, **(cp.get("estilo") or {}), **(cp.get("estilo_v" if V else "estilo_h") or {})}, "shots": shots, "captions": capt, "gfx": P.get("gfx", [])}
def une(part, an):
    """Une la anotación (escenas) con la medición (planos) en un solo archivo de partitura."""
    P, A = json.load(open(part)), json.load(open(an)); P["fps"] = round(A["fps"]) if abs(A["fps"]-round(A["fps"])) < .1 else 24; P["dur"] = A["dur"]; P["formato"] = "9:16" if A["h"] > A["w"] else "4:3" if A["w"]/A["h"] < 1.5 else "16:9"
    P["medido"] = {k: A[k] for k in ("dur_plano", "transiciones", "cortes_por_10s")}; P["audio"] = A["audio"]; P["planos"] = [{k: s.get(k) for k in ("n", "tin", "cam", "luma", "sat", "pal", "son")} for s in A["shots"]]; return P
if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); a.add_argument("partitura"); a.add_argument("--lib"); a.add_argument("--medida", help="une la anotación con esta medición y guarda la partitura completa en -o"); a.add_argument("--formato", default=None); a.add_argument("--p", type=int, default=720); a.add_argument("--acento"); a.add_argument("--fuente"); a.add_argument("--marca"); a.add_argument("-o", required=True); a = a.parse_args()
    if a.medida: json.dump(une(a.partitura, a.medida), open(a.o, "w"), ensure_ascii=False, separators=(",", ":")); sys.exit()
    P = json.load(open(a.partitura)); mm = {k: v for k, v in (("acento", a.acento), ("fuente", a.fuente), ("marca", a.marca)) if v}
    E = arma(P, os.path.abspath(a.lib), a.formato or P["formato"], a.p, mm); json.dump(E, open(a.o, "w"), ensure_ascii=False); print(a.o, E["w"], E["h"], len(E["shots"]), "planos", sum(s["dur"] for s in E["shots"]), "cuadros")
