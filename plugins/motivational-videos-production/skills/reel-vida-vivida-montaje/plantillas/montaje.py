#!/usr/bin/env python3
"""Montaje «vida vivida» al ritmo de cualquier cancion, con fotos y clips propios.

    python3 montaje.py proyecto.json               # analiza la cancion, planea, renderiza y mezcla
    python3 montaje.py proyecto.json --solo-plan   # solo escribe plan.json (EDL) para revisar
    python3 montaje.py proyecto.json --previa      # 540x960 (o 960x540) rapido para iterar
    python3 montaje.py proyecto.json --formato 16:9   # horizontal 1920x1080 (9:16 | 16:9 | 1:1 | 4:5 | ANCHOxALTO)
    python3 montaje.py proyecto.json --hoja hoja.jpg    # un cuadro por plano con look y texto (nada de video)
    python3 montaje.py proyecto.json --salida a.mp4 --crf 17   # otro nombre u otra calidad
    python3 montaje.py proyecto.json --conservar-mudo   # guarda <salida>_mudo.mp4 para remezclar
    python3 montaje.py proyecto.json --solo-mezcla      # rehace solo audio + entrega con el mudo y el plan guardados

Todo se controla desde el JSON (ver plantillas/ejemplos/*.json y referencias/parametros.md).
Presets: film_your_life | recap_meses | dia_timestamps | hopecore_cine | notas_celular
Formato: "ancho"/"alto" del JSON, o "formato": "16:9", o --formato (que manda). En horizontal la banda 16:9 llena
el cuadro y la 4:3 queda centrada con barras a los lados, la tarjeta se ajusta al alto, el tablero de recap pasa
de 2 columnas x 3 filas a 3 x 2 y la letra mide lo mismo respecto al lado corto que en vertical.
Regla de oro: cada corte cae en un golpe detectado de la pista (o en una subdivision exacta),
cuantizado al cuadro mas cercano. El plan nunca inventa cortes fuera de la rejilla.
"""
import copy, glob, json, math, os, random, re, subprocess, sys

import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont, ImageOps

AQUI = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(AQUI)
sys.path.insert(0, os.path.join(SKILL, "scripts"))
import beats as BEATS  # noqa: E402

FOTO_EXT = (".jpg", ".jpeg", ".png", ".webp", ".bmp")
VIDEO_EXT = (".mp4", ".mov", ".m4v", ".webm", ".mkv", ".avi")

_F = os.path.join(SKILL, "assets", "fonts")        # las fuentes van dentro de la skill: el texto sale igual en cualquier máquina
FUENTES = {
    "sans": [os.path.join(_F, "Inter-Medium.otf")],
    "sans_bold": [os.path.join(_F, "Inter-SemiBold.otf")],
    "sans_light": [os.path.join(_F, "Inter-Light.otf")],
    "serif": [os.path.join(_F, "CrimsonText-Regular.ttf")],
    "serif_italica": [os.path.join(_F, "CrimsonText-Italic.ttf")],
    "mono": [os.path.join(_F, "AnonymousPro-Regular.ttf")],
    "mano": [os.path.join(_F, "Caveat.ttf")],
}

FORMATOS = {"9:16": (1080, 1920), "16:9": (1920, 1080), "1:1": (1080, 1080), "4:5": (1080, 1350)}


def tam_formato(f):
    if f in FORMATOS:
        return FORMATOS[f]
    a, b = f.lower().split("x")
    return int(a), int(b)


def unidad(W, H):
    """Base del tamano de letra (alto_pct): el alto en vertical; en horizontal, el lado corto x 16/9."""
    return H if H > W else min(W, H) * 16 / 9


# ---------------------------------------------------------------- presets
BASE = {
    "preset": "film_your_life",
    "medios": "material/",            # carpeta o lista [{"ruta":..,"texto":..,"inicio":..,"periodo":..}]
    "orden": "nombre",                # nombre | fecha | aleatorio | lista
    "semilla": 3,
    "musica": "cancion.mp3",
    "musica_inicio": 0.0,             # segundo de la cancion donde empieza el reel
    "alinear_inicio": "compas",       # compas | golpe | no  (mueve musica_inicio al siguiente 1 del compas)
    "bpm": None,                      # forzar tempo si el detector duda (p. ej. 96)
    "duracion": None,                 # None = lo que pidan los medios; numero = segundos maximos
    "salida": "salida.mp4",
    "ancho": 1080, "alto": 1920, "fps": 30,
    "fondo": [0, 0, 0],
    "area": {"tipo": "completa"},     # completa | banda {aspect, y} | tarjeta
    "ritmo": {
        "pulso_min_s": 0.28, "pulso_max_s": 0.75,   # el pulso efectivo se ajusta a este rango
        "patron": [1, 1, 2, 1, 1, 1, 2],             # duraciones en pulsos (ciclico)
        "energia": True,                             # golpes fuertes acortan, flojos alargan
        "arranque_pulsos": [],                       # duraciones forzadas al inicio (p. ej. [4,2])
        "min_plano_s": 0.25, "max_plano_s": 3.5,
        "adelanto_cuadros": 0,                       # >0 corta N cuadros antes del golpe
        "lectura_s_por_caracter": 0.055,             # si el plano lleva texto, se alarga a pulsos enteros
    },
    "movimiento": {"zoom": [1.0, 1.06], "paneo": 0.03},
    "transiciones": {"tipo": "corte", "flash_en_compas": False, "golpe_zoom": 0.0},
    "look": {"grano": 0.0, "vineta": 0.0, "calidez": 0.0, "contraste": 1.0, "saturacion": 1.0,
              "negros": 0, "halo": 0.0, "temblor_px": 0.0, "marco": None},
    "textos": [],                     # capas fijas: {"texto","fuente","alto_pct","x","y","color","t0","t1","caja"}
    "texto_por_medio": {"estilo": None},  # etiqueta del medio: None | maquina | subtitulo | grande
    "cierre": None,                   # {"tipo":"foto_grupal","medio":"ruta","pulsos":8,"texto":..,"pregunta":..}
    "voz": None,                      # {"ruta":"voz.wav","estilo":"normal|nota_celular","inicio":0.0}; los subtitulos salen del "texto" de cada medio
    "mezcla": {"lufs": -14, "tp": -1.0, "fade_out_s": 0.8, "musica_db": 0},
}

PRESETS = {
    # 4:3 dentro de 9:16, grano, calidez, rotulo fijo pequeno, cortes cada 1-2 pulsos (ref. F5 «film your life»)
    "film_your_life": {
        "area": {"tipo": "banda", "aspect": 4 / 3, "y": 0.5},
        "ritmo": {"patron": [1, 1, 1, 2, 1, 1, 2, 1, 1, 3], "arranque_pulsos": [2, 2], "pulso_min_s": 0.27, "pulso_max_s": 0.62},
        "look": {"grano": 0.085, "vineta": 0.35, "calidez": 0.06, "contraste": 1.06, "saturacion": 0.92,
                  "negros": 10, "halo": 0.18, "temblor_px": 0.7},
        "transiciones": {"tipo": "corte", "flash_en_compas": False, "golpe_zoom": 0.04},
        "textos": [{"texto": "filma tu vida.", "fuente": "sans_bold", "alto_pct": 1.55, "x": 0.5, "y": 0.5,
                     "color": [255, 255, 255], "sombra": 0.35}],
    },
    # tablero blanco con periodos; cada foto entra grande y la ultima de cada periodo se queda en su casilla
    "recap_meses": {
        "fondo": [250, 250, 248],
        "area": {"tipo": "tarjeta", "ancho_pct": 0.72},
        "ritmo": {"patron": [1], "energia": False, "arranque_pulsos": [2], "pulso_min_s": 0.45, "pulso_max_s": 0.75},
        "movimiento": {"zoom": [1.0, 1.0], "paneo": 0.0},
        "look": {"grano": 0.02},
        "cierre": {"tipo": "tablero", "pulsos": 4},
        "tablero": {"titulo": ["cómo cambiaron las cosas", "o no tanto"], "anio": "2026", "alto_pct": 1.4,
                     "periodos": ["enero – febrero", "marzo – abril", "mayo – junio",
                                  "julio – agosto", "septiembre – octubre", "noviembre – diciembre"]},
    },
    # clips a pantalla completa, etiqueta blanca tipo maquina de escribir con hora + actividad
    "dia_timestamps": {
        "area": {"tipo": "completa"},
        "ritmo": {"patron": [2, 2, 3, 2, 4], "energia": False, "pulso_min_s": 0.35, "pulso_max_s": 0.75},
        "movimiento": {"zoom": [1.0, 1.03], "paneo": 0.01},
        "texto_por_medio": {"estilo": "maquina", "y": 0.78, "alto_pct": 1.45, "cps": 32},
    },
    # 16:9 de cine, arranque lento, acelera hacia el pico, subtitulos amarillos de 1-4 palabras
    "hopecore_cine": {
        "area": {"tipo": "banda", "aspect": 16 / 9, "y": 0.5},
        "ritmo": {"patron": [2, 2, 1, 1, 2, 1, 1, 1], "arranque_pulsos": [4, 4, 4, 2], "pulso_min_s": 0.3, "pulso_max_s": 0.7},
        "look": {"grano": 0.05, "vineta": 0.3, "contraste": 1.08, "saturacion": 1.05, "halo": 0.15},
        "texto_por_medio": {"estilo": "subtitulo", "color": [255, 225, 70], "alto_pct": 1.9, "y": 0.5},
    },
    # chat/notas tecleado en mono sobre negro y luego mosaico con espejos y grano, subtitulos amarillos
    "notas_celular": {
        "area": {"tipo": "mosaico", "aspect": 4 / 3, "y": 0.5},
        "ritmo": {"patron": [1, 1, 2], "energia": True, "pulso_min_s": 0.3, "pulso_max_s": 0.7},
        "look": {"grano": 0.11, "vineta": 0.4, "calidez": 0.05, "contraste": 1.05, "saturacion": 0.85, "negros": 14},
        "chat": {"pulsos_por_linea": 2, "alto_pct": 1.75, "salto": 0.05, "lineas": [
            {"de": "yo", "texto": "Hola. Quiero cancelar."},
            {"de": "app", "texto": "¿Motivo?"},
            {"de": "yo", "texto": "Siento que solo veo la vida de los demás."},
            {"de": "app", "texto": "Solo podemos pausar tu cuenta."}]},
        "espejo_desde": 0.55,          # fraccion del montaje en la que el mosaico se vuelve espejo
        "texto_por_medio": {"estilo": "subtitulo", "color": [236, 214, 92], "alto_pct": 1.7, "y": 0.82, "fuente": "mono", "y_en_area": False},
    },
}


def fusionar(a, b):
    out = copy.deepcopy(a)
    for k, v in (b or {}).items():
        if isinstance(v, dict) and isinstance(out.get(k), dict):
            out[k] = fusionar(out[k], v)
        else:
            out[k] = copy.deepcopy(v)
    return out


def cargar_config(path):
    user = json.load(open(path))
    base_dir = os.path.dirname(os.path.abspath(path))
    cfg = fusionar(BASE, PRESETS.get(user.get("preset", BASE["preset"]), {}))
    cfg = fusionar(cfg, user)
    cfg["_dir"] = base_dir
    return cfg


def ruta(cfg, p):
    return p if os.path.isabs(p) else os.path.join(cfg["_dir"], p)


# ---------------------------------------------------------------- medios
def natural(s):
    return [int(t) if t.isdigit() else t.lower() for t in re.split(r"(\d+)", s)]


def fecha_exif(p):
    try:
        ex = Image.open(p).getexif()
        v = ex.get(36867) or ex.get(306)
        if v:
            return v
    except Exception:
        pass
    return "%015.3f" % os.path.getmtime(p)


def duracion_video(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                       capture_output=True, text=True)
    try:
        return float(r.stdout.strip())
    except ValueError:
        return 0.0


def listar_medios(cfg):
    m = cfg["medios"]
    items = []
    if isinstance(m, str):
        carpeta = ruta(cfg, m)
        lado = os.path.join(carpeta, "medios.json")  # opcional: textos/periodos por archivo
        extra = json.load(open(lado)) if os.path.exists(lado) else {}
        for p in glob.glob(os.path.join(carpeta, "**", "*"), recursive=True):
            if p.lower().endswith(FOTO_EXT + VIDEO_EXT):
                rel = os.path.relpath(p, carpeta)
                it = {"ruta": p, **extra.get(rel, extra.get(os.path.basename(p), {}))}
                sub = os.path.dirname(rel)
                if sub and "periodo" not in it:
                    it["periodo"] = sub  # subcarpetas = periodos (recap)
                items.append(it)
    else:
        items = [dict(x, ruta=ruta(cfg, x["ruta"])) for x in m]
    lado = "v" if cfg["alto"] > cfg["ancho"] else "h"     # "h"/"v": lo que cambia en cada formato (foco, inicio, acercar…)
    for it in items:
        it.update(it.get(lado, {}))
        if not os.path.exists(it["ruta"]):
            sys.exit(f"Falta el material {os.path.relpath(it['ruta'])}\n  Tráelo con: python3 {os.path.relpath(os.path.join(SKILL, 'scripts', 'material.py'))} {os.path.relpath(cfg['_dir'])}\n"
                     "  o pon ahí un clip o una foto tuya con ese nombre.")
        it["tipo"] = "video" if it["ruta"].lower().endswith(VIDEO_EXT) else "foto"
        it["dur"] = duracion_video(it["ruta"]) if it["tipo"] == "video" else None
    cierre = cfg.get("cierre") or {}
    if cierre.get("medio"):
        cm = os.path.abspath(ruta(cfg, cierre["medio"]))
        items = [it for it in items if os.path.abspath(it["ruta"]) != cm]
    orden = cfg["orden"]
    if orden == "nombre":
        items.sort(key=lambda x: natural(os.path.relpath(x["ruta"], cfg["_dir"])))
    elif orden == "fecha":
        items.sort(key=lambda x: fecha_exif(x["ruta"]))
    elif orden == "aleatorio":
        random.Random(cfg["semilla"]).shuffle(items)
    if not items:
        sys.exit("No encontre fotos ni videos en " + str(m))
    return items


# ---------------------------------------------------------------- musica y rejilla
def analizar_musica(cfg):
    mus = ruta(cfg, cfg["musica"])
    if not os.path.exists(mus):
        g = cfg.get("musica_prueba")
        if not g:
            sys.exit(f"Falta la canción {mus}. Pon la tuya con ese nombre o cambia \"musica\".")
        os.makedirs(os.path.dirname(mus), exist_ok=True)
        subprocess.run([sys.executable, os.path.join(SKILL, "scripts", "musica_prueba.py"), "--salida", mus] + [str(x) for x in g], check=True)
    r = BEATS.analizar(mus, bpm_forzado=cfg.get("bpm"))
    beats = np.array(r["beats"]); downs = np.array(r["downbeats"]); fuerza = np.array(r["fuerza"])
    t0 = float(cfg["musica_inicio"])
    if cfg["alinear_inicio"] in ("compas", "golpe"):
        ref = downs if cfg["alinear_inicio"] == "compas" else beats
        cand = ref[ref >= t0 - 0.02]
        if len(cand):
            t0 = float(cand[0])
    sel = beats >= t0 - 0.01
    rej = {"tempo": r["tempo"], "inicio_musica": t0, "golpes": beats[sel] - t0, "fuerza": fuerza[sel],
           "compases": downs[downs >= t0 - 0.01] - t0, "dur_musica": r["dur"] - t0, "ruta": mus}
    return rej


def pulso_efectivo(rej, ritmo):
    g = rej["golpes"]; f = rej["fuerza"]
    if len(g) < 4:
        sys.exit("La pista no tiene golpes claros: fuerza el tempo con \"bpm\" o usa otra cancion.")
    P = float(np.median(np.diff(g)))
    paso = 1.0
    while P * paso < ritmo["pulso_min_s"] - 1e-6:
        paso *= 2
    while P * paso > ritmo["pulso_max_s"] + 1e-6 and paso > 0.25:
        paso /= 2
    if paso >= 1:
        k = int(paso)
        # arrancar en un compas para que el pulso doble caiga en 1 y 3
        fase = 0
        if len(rej["compases"]):
            fase = int(np.argmin(np.abs(g - rej["compases"][0]))) % k
        idx = np.arange(fase, len(g), k)
        return g[idx], f[idx], P * paso, paso
    # subdividir: insertar puntos intermedios exactos entre golpes
    n = int(round(1 / paso))
    t = np.concatenate([g[i] + (g[i + 1] - g[i]) * np.arange(n) / n for i in range(len(g) - 1)] + [g[-1:]])
    ff = np.concatenate([[f[i]] + [f[i] * 0.6] * (n - 1) for i in range(len(g) - 1)] + [f[-1:]])
    return t, ff, P * paso, paso


# ---------------------------------------------------------------- plan (EDL)
def lectura(texto, ritmo):
    return 0.6 + len(texto or "") * ritmo["lectura_s_por_caracter"]


def planear(cfg, medios, rej):
    ritmo = cfg["ritmo"]; fps = cfg["fps"]
    pulsos, fuerza, P, paso = pulso_efectivo(rej, ritmo)
    if pulsos[0] > 0.05:  # el video arranca antes del primer golpe: el primer plano va de 0 al golpe
        pulsos = np.r_[0.0, pulsos]; fuerza = np.r_[fuerza[0], fuerza]
    durmax = cfg["duracion"] or 1e9
    durmax = min(durmax, rej["dur_musica"] - 0.3)
    q = np.percentile(fuerza, [33, 80]) if len(fuerza) > 3 else (0, 1)
    patron = ritmo["patron"]; arranque = list(ritmo["arranque_pulsos"])
    planos = []
    k = 0  # indice de pulso actual
    pi = 0  # indice del patron
    preset = cfg["preset"]
    chat = cfg.get("chat") if preset == "notas_celular" else None
    if chat:
        n = len(chat["lineas"]) * chat["pulsos_por_linea"] + 2
        planos.append({"tipo": "chat", "k0": 0, "k1": n})
        k = n
    cierre = cfg.get("cierre") or None
    reserva = int((cierre or {}).get("pulsos", 0))
    prev_txt = None
    for j, m in enumerate(medios):
        fijo = m.get("pulsos")               # duración elegida a mano, en pulsos: no la mueven ni la energía ni el texto
        if fijo:
            npul = int(fijo)
        elif arranque:
            npul = arranque.pop(0)
        else:
            npul = patron[pi % len(patron)]; pi += 1
            if ritmo["energia"] and k < len(fuerza):
                if fuerza[k] >= q[1] and npul > 1:
                    npul -= 1
                elif fuerza[k] <= q[0]:
                    npul += 1
        # textos: alargar a pulsos enteros para que se alcancen a leer (solo si el texto cambia)
        txt = m.get("texto")
        if txt and not fijo and txt != prev_txt and cfg["texto_por_medio"].get("estilo"):
            need = lectura(txt, ritmo)
            while npul * P < need:
                npul += 1
        prev_txt = txt
        # limites en segundos
        while npul * P < ritmo["min_plano_s"]:
            npul += 1
        while npul > 1 and npul * P > ritmo["max_plano_s"]:
            npul -= 1
        # videos cortos: no estirar mas alla del clip
        if m["tipo"] == "video" and m["dur"]:
            disp = m["dur"] - float(m.get("inicio", 0))
            while npul > 1 and npul * P > disp:
                npul -= 1
        if k + npul + reserva >= len(pulsos) or pulsos[min(k + npul + reserva, len(pulsos) - 1)] > durmax:
            break
        planos.append({"tipo": "medio", "medio": j, "k0": k, "k1": k + npul})
        k += npul
    es_compas = lambda kk: kk < len(pulsos) and len(rej["compases"]) and np.min(np.abs(rej["compases"] - pulsos[kk])) < 0.03
    if cierre and planos and planos[-1]["tipo"] == "medio":
        # el cierre entra en el 1 del compas: alargar el ultimo plano hasta 3 pulsos si hace falta
        ext = 0
        while not es_compas(k) and ext < 3 and k + 1 + reserva < len(pulsos):
            k += 1; ext += 1
        planos[-1]["k1"] = k
    if cierre:
        k1 = min(k + reserva, len(pulsos) - 1)
        while not es_compas(k1) and k1 + 1 < len(pulsos) and k1 - k < reserva + 4 / max(paso, 0.25):
            k1 += 1
        planos.append({"tipo": "cierre", "k0": k, "k1": k1})
        k = k1
    # pasar a tiempos y cuadros
    adel = int(ritmo["adelanto_cuadros"])
    edl = []
    for n, p in enumerate(planos):
        t0 = float(pulsos[p["k0"]]); t1 = float(pulsos[min(p["k1"], len(pulsos) - 1)])
        f0 = max(0, int(round(t0 * fps)) - (adel if n else 0)); f1 = int(round(t1 * fps)) - adel
        e = dict(p, n=n + 1, inicio=round(t0, 3), fin=round(t1, 3), f0=f0, f1=f1, pulsos=p["k1"] - p["k0"],
                 fuerte=bool(p["k0"] < len(fuerza) and fuerza[p["k0"]] >= q[1]),
                 en_compas=bool(np.min(np.abs(rej["compases"] - t0)) < 0.03) if len(rej["compases"]) else False)
        if p["tipo"] == "medio":
            m = medios[p["medio"]]
            e.update(foco=m.get("foco", [0.5, 0.5]), acercar=m.get("acercar", 1.0), alto_pct=m.get("alto_pct"), ruta=m["ruta"], medio_tipo=m["tipo"], texto=m.get("texto"), periodo=m.get("periodo"),
                     sub_inicio=float(m.get("inicio", 0.0)))
        edl.append(e)
    total_f = edl[-1]["f1"] if edl else 0
    return {"tempo": rej["tempo"], "pulso_s": P, "golpes_por_pulso": paso, "inicio_musica": rej["inicio_musica"],
            "fps": fps, "cuadros": total_f, "duracion": total_f / fps, "planos": edl,
            "golpes": [round(float(x), 3) for x in rej["golpes"] if x <= total_f / fps + 0.01]}


# ---------------------------------------------------------------- utilidades de imagen
def fuente(nombre, px):
    for c in FUENTES.get(nombre, [nombre]):
        try:
            return ImageFont.truetype(c, max(8, int(px)))
        except OSError:
            continue
    raise SystemExit(f"No encuentro la fuente «{nombre}». Copia la skill completa (carpeta assets/fonts) o usa la ruta de un .ttf que exista; "
                     "no se sustituye por otra para que el texto no cambie de tamaño.")


def cubrir(img, w, h, extra=1.0):
    ih, iw = img.shape[:2]
    s = max(w / iw, h / ih) * extra
    return cv2.resize(img, (max(w, int(iw * s + 0.5)), max(h, int(ih * s + 0.5))), interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC)


def leer_foto(p):
    im = ImageOps.exif_transpose(Image.open(p)).convert("RGB")
    return np.asarray(im)


class Clip:
    """Lee el clip en orden, cuadro por cuadro: un plano de 3 s ya no ocupa medio giga."""

    def __init__(self, p, t0, dur, w, h, fps, foco=(0.5, 0.5), acercar=1.0):
        W2, H2 = int(math.ceil(w * acercar / 2) * 2), int(math.ceil(h * acercar / 2) * 2)
        vf = f"fps={fps},scale={W2}:{H2}:force_original_aspect_ratio=increase:flags=bicubic,format=rgb24,crop={w}:{h}:(iw-{w})*{foco[0]}:(ih-{h})*{foco[1]}"
        self.t = w * h * 3; self.f = (h, w, 3); self.n = -1; self.im = None
        self.p = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "fatal", "-threads", "1", "-ss", str(max(0, t0)), "-i", p, "-t", str(dur + 0.2), "-vf", vf,
                                   "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE, bufsize=self.t)

    def cuadro(self, i):
        while self.n < i:
            b = self.p.stdout.read(self.t); self.n += 1
            if len(b) == self.t:
                self.im = np.frombuffer(b, np.uint8).reshape(self.f)
            else:
                break
        if self.im is None:
            sys.exit("no pude leer un clip: revisa que no esté dañado (scripts/material.py … --ver)")
        return self.im

    def cerrar(self):
        self.p.kill(); self.p.wait()


def kenburns(img, w, h, u, zoom, paneo, semilla):
    rng = random.Random(semilla)
    z = zoom[0] + (zoom[1] - zoom[0]) * u
    dx = (rng.random() - 0.5) * 2 * paneo; dy = (rng.random() - 0.5) * 2 * paneo
    ih, iw = img.shape[:2]
    cw, ch = iw / z, ih / z
    cx = iw / 2 + dx * iw * (u - 0.5); cy = ih / 2 + dy * ih * (u - 0.5)
    x0 = min(max(0, cx - cw / 2), iw - cw); y0 = min(max(0, cy - ch / 2), ih - ch)
    M = np.array([[w / cw, 0, -x0 * w / cw], [0, h / ch, -y0 * h / ch]], np.float32)
    return cv2.warpAffine(img, M, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


class Look:
    def __init__(self, look, W, H, fps, semilla=1):
        self.l = look; self.W, self.H = W, H
        x = np.arange(256, dtype=np.float32) / 255
        c = look.get("contraste", 1.0); neg = look.get("negros", 0) / 255.0; cal = look.get("calidez", 0.0)
        y = np.clip((x - 0.5) * c + 0.5, 0, 1)
        y = neg + y * (1 - neg)
        self.lut = np.stack([np.clip(y * (1 + cal), 0, 1), y, np.clip(y * (1 - cal * 0.8), 0, 1)], 1)
        self.lut = (self.lut * 255).astype(np.uint8)
        self.sat = look.get("saturacion", 1.0)
        rng = np.random.default_rng(semilla)
        g = look.get("grano", 0.0)
        self.grano = []
        if g > 0:
            for _ in range(6):
                n = rng.standard_normal((H // 2 + 1, W // 2 + 1)).astype(np.float32)
                n = cv2.resize(n, (W, H), interpolation=cv2.INTER_LINEAR)[:H, :W]
                self.grano.append((n * g * 255).astype(np.int16))
        v = look.get("vineta", 0.0)
        self.vin = None
        if v > 0:
            yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
            r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) / math.sqrt(2)
            self.vin = (1 - v * np.clip(r, 0, 1) ** 2.2)[..., None].astype(np.float32)
        self.halo = look.get("halo", 0.0)

    def aplicar(self, img, i):
        """img uint8 HxWx3 (del tamano del area de imagen)."""
        out = np.empty_like(img)
        for c in range(3):
            out[..., c] = cv2.LUT(img[..., c], self.lut[:, c])
        if self.sat != 1.0:
            gris = cv2.cvtColor(out, cv2.COLOR_RGB2GRAY)[..., None].astype(np.float32)
            out = np.clip(gris + (out.astype(np.float32) - gris) * self.sat, 0, 255).astype(np.uint8)
        if self.halo > 0:
            br = cv2.GaussianBlur(np.clip(out.astype(np.int16) - 170, 0, 255).astype(np.uint8), (0, 0), 9)
            out = cv2.add(out, (br.astype(np.float32) * self.halo * np.array([1.0, 0.55, 0.35])).astype(np.uint8))
        h, w = out.shape[:2]
        if self.vin is not None:
            v = self.vin if self.vin.shape[:2] == (h, w) else cv2.resize(self.vin, (w, h))[..., None]
            out = (out.astype(np.float32) * v).astype(np.uint8)
        if self.grano:
            g = self.grano[i % len(self.grano)]
            g = g[:h, :w] if g.shape[0] >= h and g.shape[1] >= w else cv2.resize(g, (w, h))
            out = np.clip(out.astype(np.int16) + g[..., None], 0, 255).astype(np.uint8)
        return out


class Texto:
    """Cache de capas de texto RGBA (PIL) -> numpy."""
    def __init__(self, W, H):
        self.W, self.H = W, H; self.cache = {}

    def capa(self, txt, nombre, alto_pct, color, x, y, ancho_max=0.86, caja=None, sombra=0.0, alinear="centro",
             interlineado=1.18):
        key = (txt, nombre, alto_pct, tuple(color), x, y, ancho_max, json.dumps(caja), sombra, alinear)
        if key in self.cache:
            return self.cache[key]
        px = alto_pct / 100 * unidad(self.W, self.H)
        f = fuente(nombre, px)
        lineas = envolver(txt, f, ancho_max * self.W)
        asc, desc = f.getmetrics(); lh = int((asc + desc) * interlineado)
        tw = max([f.getlength(l) for l in lineas] + [1]); th = lh * len(lineas)
        pad = int(px * 0.45) if caja else 0
        im = Image.new("RGBA", (int(tw + 2 * pad + 8), int(th + 2 * pad + 8)), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        if caja:
            d.rounded_rectangle([0, 0, im.width - 8, im.height - 8], radius=int(px * caja.get("radio", 0.25)),
                                fill=tuple(caja.get("color", [255, 255, 255])) + (int(255 * caja.get("opacidad", 1.0)),))
        for i, l in enumerate(lineas):
            lw = f.getlength(l)
            lx = pad + (tw - lw) / 2 if alinear == "centro" else pad
            ly = pad + i * lh
            if sombra:
                d.text((lx + 2, ly + 2), l, font=f, fill=(0, 0, 0, int(255 * sombra)))
            d.text((lx, ly), l, font=f, fill=tuple(color) + (255,))
        if sombra:
            pass
        arr = np.asarray(im).astype(np.float32)
        cx = x * self.W; cy = y * self.H
        x0 = int(cx - (im.width - 8) / 2) if alinear == "centro" else int(cx)
        y0 = int(cy - (im.height - 8) / 2)
        self.cache[key] = (arr, x0, y0)
        return self.cache[key]


def _envolver_codicioso(txt, f, maxw):
    out = []
    for par in str(txt).split("\n"):
        pal = par.split(" "); cur = ""
        for p in pal:
            t = (cur + " " + p).strip()
            if f.getlength(t) <= maxw or not cur:
                cur = t
            else:
                out.append(cur); cur = p
        out.append(cur)
    return out


def envolver(txt, f, maxw):
    """Envuelve y equilibra: mismo numero de lineas pero lo mas parejas posible (sin palabra huerfana)."""
    base = _envolver_codicioso(txt, f, maxw)
    if len(base) < 2 or "\n" in str(txt):
        return base
    lo, hi = maxw * 0.4, maxw
    for _ in range(14):
        mid = (lo + hi) / 2
        if len(_envolver_codicioso(txt, f, mid)) > len(base):
            lo = mid
        else:
            hi = mid
    return _envolver_codicioso(txt, f, hi)


def pegar(lienzo, capa, alpha=1.0):
    arr, x0, y0 = capa
    h, w = arr.shape[:2]; H, W = lienzo.shape[:2]
    xa, ya = max(0, x0), max(0, y0); xb, yb = min(W, x0 + w), min(H, y0 + h)
    if xb <= xa or yb <= ya:
        return
    a = arr[ya - y0:yb - y0, xa - x0:xb - x0]
    al = a[..., 3:4] / 255.0 * alpha
    reg = lienzo[ya:yb, xa:xb].astype(np.float32)
    lienzo[ya:yb, xa:xb] = (reg * (1 - al) + a[..., :3] * al).astype(np.uint8)


# ---------------------------------------------------------------- render
class Fuente:
    def __init__(self, plano, w, h, fps, mov, semilla, extra=1.0):
        self.p = plano; self.w, self.h = w, h; self.mov = mov; self.sem = semilla
        dur = (plano["f1"] - plano["f0"]) / fps
        if plano["medio_tipo"] == "foto":
            img = leer_foto(plano["ruta"])
            self.img = cubrir(img, w, h, max(1.0, mov["zoom"][1]) * 1.02 * extra)
            self.frames = None
        else:
            self.frames = Clip(plano["ruta"], plano["sub_inicio"], dur, w, h, fps, plano.get("foco", (0.5, 0.5)), plano.get("acercar", 1.0))
        self.n = max(1, plano["f1"] - plano["f0"])

    def get(self, i):
        u = i / max(1, self.n - 1)
        if self.frames is None:
            return kenburns(self.img, self.w, self.h, u, self.mov["zoom"], self.mov["paneo"], self.sem)
        return self.frames.cuadro(i)


def geometria_area(cfg, W, H):
    a = cfg["area"]
    if W > H:  # lienzo horizontal: mismas areas, ajustadas al alto y centradas
        if a["tipo"] in ("banda", "mosaico"):
            bh = min(H, int(round(W / a["aspect"] / 2) * 2)); bw = min(W, int(round(bh * a["aspect"] / 2) * 2))
            return (W - bw) // 2, int(a.get("y", 0.5) * H - bh / 2), bw, bh
        if a["tipo"] == "tarjeta":
            bh = int(H * 0.62) // 2 * 2; bw = int(bh / 0.75) // 2 * 2
            return (W - bw) // 2, (H - bh) // 2, bw, bh
        return 0, 0, W, H
    if a["tipo"] in ("banda", "mosaico"):
        bw = W; bh = int(round(W / a["aspect"] / 2) * 2)
        y0 = int(a.get("y", 0.5) * H - bh / 2)
        return 0, y0, bw, bh
    if a["tipo"] == "tarjeta":
        bw = int(W * a.get("ancho_pct", 0.72)); bh = int(bw * 0.75)
        return (W - bw) // 2, (H - bh) // 2, bw, bh
    return 0, 0, W, H


def render(cfg, plan, medios, salida_video, escala=1.0):
    W = int(cfg["ancho"] * escala) // 2 * 2; H = int(cfg["alto"] * escala) // 2 * 2; fps = cfg["fps"]
    ax, ay, aw, ah = geometria_area(cfg, W, H)
    look = Look(cfg["look"], aw, ah, fps)
    tx = Texto(W, H)
    fondo = np.array(cfg["fondo"], np.uint8)
    ff = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
                           "-s", f"{W}x{H}", "-r", str(fps), "-i", "-", "-c:v", "libx264", "-preset", "veryfast",
                           "-crf", str(cfg.get("crf", 20)), "-pix_fmt", "yuv420p", salida_video], stdin=subprocess.PIPE)
    planos = plan["planos"]
    tpm = cfg["texto_por_medio"]
    estado = {"tablero": {}, "mosaico": [], "ultimo_texto": None, "texto_t0": 0}
    rng = random.Random(cfg["semilla"])
    tab = cfg.get("tablero")
    total = plan["cuadros"]
    for pl in planos:
        n = pl["f1"] - pl["f0"]
        if n <= 0:
            continue
        src = None
        if pl["tipo"] == "medio":
            src = Fuente(pl, aw, ah, fps, cfg["movimiento"], cfg["semilla"] * 100 + pl["n"])
        elif pl["tipo"] == "cierre" and cfg["cierre"].get("tipo") == "tablero":
            src = None
        elif pl["tipo"] == "cierre":
            c = cfg["cierre"]
            rr = ruta(cfg, c["medio"]) if c.get("medio") else medios[-1]["ruta"]
            fake = {"medio_tipo": "video" if rr.lower().endswith(VIDEO_EXT) else "foto", "ruta": rr,
                    "sub_inicio": float(c.get("inicio", 0)), "foco": c.get("foco", (0.5, 0.5)), "f0": pl["f0"], "f1": pl["f1"]}
            src = Fuente(fake, aw, ah, fps, {"zoom": c.get("zoom", [1.0, 1.07]), "paneo": 0.0}, 7)
        txt = pl.get("texto")
        if txt != estado["ultimo_texto"]:
            estado["ultimo_texto"] = txt; estado["texto_t0"] = pl["f0"]
        for i in range(n):
            gi = pl["f0"] + i
            lienzo = np.empty((H, W, 3), np.uint8); lienzo[:] = fondo
            # ---- imagen
            if pl["tipo"] == "chat":
                dibujar_chat(lienzo, cfg, plan, pl, gi, tx, H)
            elif cfg["area"]["tipo"] == "mosaico" and pl["tipo"] == "medio":
                img = look.aplicar(src.get(i), gi)
                # una tesela nueva en cada pulso del plano (no solo al cambiar de medio)
                marcas = {int(round(j * n / max(1, pl["pulsos"]))) for j in range(max(1, pl["pulsos"]))}
                if i in marcas:
                    estado["mosaico"].append(nueva_tesela(img, aw, ah, rng, len(estado["mosaico"])))
                else:
                    estado["mosaico"][-1]["img"] = img
                prog = (pl["k0"] - planos[0]["k1"]) / max(1, planos[-1]["k1"] - planos[0]["k1"])
                comp = componer_mosaico(estado["mosaico"], aw, ah, espejo=prog >= cfg.get("espejo_desde", 0.55))
                lienzo[ay:ay + ah, ax:ax + aw] = comp
            elif pl["tipo"] == "cierre" and cfg["cierre"].get("tipo") == "tablero":
                if i == 0 and estado.get("anterior") is not None:
                    estado["tablero"][estado["anterior"]["pidx"]] = estado["anterior"]["img"]
                dibujar_tablero(lienzo, cfg, tab, estado, {"periodo": None}, i, None, tx, W, H, ax, ay, aw, ah, planos)
            elif pl["tipo"] in ("medio", "cierre"):
                img = src.get(i)
                # golpe de zoom en cortes fuertes
                gz = cfg["transiciones"].get("golpe_zoom", 0.0)
                if gz and pl["tipo"] == "medio" and pl.get("fuerte") and i < 5:
                    s = 1 + gz * (1 - i / 5)
                    img = cv2.warpAffine(img, cv2.getRotationMatrix2D((aw / 2, ah / 2), 0, s), (aw, ah),
                                         borderMode=cv2.BORDER_REFLECT)
                img = look.aplicar(img, gi)
                tm = cfg["look"].get("temblor_px", 0)
                if tm:
                    dx = math.sin(gi * 1.7) * tm * escala; dy = math.cos(gi * 1.3) * tm * escala
                    img = cv2.warpAffine(img, np.float32([[1, 0, dx], [0, 1, dy]]), (aw, ah), borderMode=cv2.BORDER_REFLECT)
                if cfg["area"]["tipo"] == "tarjeta":
                    dibujar_tablero(lienzo, cfg, tab, estado, pl, i, img, tx, W, H, ax, ay, aw, ah, planos)
                else:
                    lienzo[ay:ay + ah, ax:ax + aw] = img
            # ---- flash en compas
            if cfg["transiciones"].get("flash_en_compas") and pl.get("en_compas") and i < 2 and pl["n"] > 1:
                a = 0.55 if i == 0 else 0.2
                lienzo[:] = (lienzo.astype(np.float32) * (1 - a) + 255 * a).astype(np.uint8)
            # ---- textos fijos
            for t in cfg["textos"]:
                t0 = t.get("t0", 0); t1 = t.get("t1", 1e9)
                if t0 <= gi / fps < t1 and not (pl["tipo"] == "chat" and t.get("ocultar_en_chat", True)) \
                        and not (pl["tipo"] == "cierre" and t.get("ocultar_en_cierre", True)):
                    yy = t["y"]
                    if t.get("relativo_area"):
                        yy = (ay + t["y"] * ah) / H
                    pegar(lienzo, tx.capa(t["texto"], t.get("fuente", "sans"), t.get("alto_pct", 2) * escala ** 0,
                                          t.get("color", [255, 255, 255]), t.get("x", 0.5), yy,
                                          caja=t.get("caja"), sombra=t.get("sombra", 0.0)))
            # ---- texto del medio
            if txt and tpm.get("estilo") and pl["tipo"] == "medio":
                dibujar_texto_medio(lienzo, tpm, txt, gi - estado["texto_t0"], fps, tx, pl, gi, cfg)
            # ---- cierre: texto / pregunta
            if pl["tipo"] == "cierre":
                c = cfg["cierre"]
                u = i / max(1, n - 1)
                if c.get("texto"):
                    if c.get("x"):       # mismo lugar y letra que las horas
                        L_ = "v" if H > W else "h"
                        esquina(lienzo, tx, c["texto"], c.get("fuente", "sans"), (c.get("alto_pct_v") if L_ == "v" else None) or c.get("alto_pct", 2.6), c["x"][L_], c["y"][L_], 0.3, 0.5, min(1, max(0, u * 6 - 1)))
                    else:
                        pegar(lienzo, tx.capa(c["texto"], c.get("fuente", "serif_italica"), c.get("alto_pct", 2.6),
                                              c.get("color", [255, 255, 255]), 0.5, c.get("y", 0.2), sombra=0.4),
                              min(1, u * 4))
                if c.get("pregunta") and u > 0.35:
                    a = min(1, (u - 0.35) * 5)
                    pegar(lienzo, tx.capa(c["pregunta"], "sans_bold", c.get("pregunta_alto_pct", 2.1), [20, 20, 20],
                                          0.5, c.get("pregunta_y", 0.83), ancho_max=0.78,
                                          caja={"color": [255, 255, 255], "radio": 0.5, "opacidad": 0.94}), a)
                fo = cfg["cierre"].get("fundido_negro_s", 0.0)
                rest = (total - gi) / fps
                if fo and rest < fo:
                    lienzo[:] = (lienzo.astype(np.float32) * max(0, rest / fo)).astype(np.uint8)
            ff.stdin.write(lienzo.tobytes())
        if src is not None and src.frames is not None:
            src.frames.cerrar()
        src = None
    ff.stdin.close(); ff.wait()


_som = {}


def esquina(lienzo, tx, txt, fuente_, alto, x, y, sombra, suave, alpha=1.0):
    """Texto alineado a la izquierda con una sombra ancha y difusa debajo: se lee sobre pasto o cielo sin caja ni contorno."""
    H, W = lienzo.shape[:2]; k = (W, H, x, y, suave)
    if suave and k not in _som:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); d = np.hypot((xx - W * (x + 0.16)) / (W * 0.62), (yy - H * y) / (H * 0.26))
        _som[k] = (1 - suave * np.clip(1 - d, 0, 1) ** 1.3)[..., None]
    if suave:
        lienzo[:] = (lienzo * (1 - alpha + alpha * _som[k])).astype(np.uint8)
    pegar(lienzo, tx.capa(txt, fuente_, alto, [255, 255, 255], x, y, ancho_max=0.84, sombra=sombra, alinear="izq"), alpha)


def dibujar_texto_medio(lienzo, tpm, txt, k, fps, tx, pl, gi, cfg):
    est = tpm["estilo"]
    if est == "maquina":
        cps = tpm.get("cps", 32)
        nch = min(len(txt), int(k / fps * cps) + 1)
        vis = txt[:nch]
        pegar(lienzo, tx.capa(vis, tpm.get("fuente", "sans"), tpm.get("alto_pct", 1.45), [17, 17, 17], 0.5,
                              tpm.get("y", 0.78), ancho_max=0.62,
                              caja={"color": [255, 255, 255], "radio": 0.22, "opacidad": 1.0}))
    elif est == "subtitulo":
        # el texto del medio puede traer varios trozos separados por "|": se reparten dentro del plano
        partes = [p.strip() for p in txt.split("|") if p.strip()]
        n = max(1, pl["f1"] - pl["f0"]); idx = min(len(partes) - 1, int((gi - pl["f0"]) / n * len(partes)))
        y = tpm.get("y", 0.5)
        if cfg["area"]["tipo"] in ("banda",) and tpm.get("y_en_area", True):
            H = lienzo.shape[0]; ax, ay, aw, ah = geometria_area(cfg, lienzo.shape[1], H)
            y = (ay + y * ah) / H
        pegar(lienzo, tx.capa(partes[idx], tpm.get("fuente", "sans"), tpm.get("alto_pct", 1.9),
                              tpm.get("color", [255, 225, 70]), 0.5, y, ancho_max=0.8, sombra=0.5))
    elif est == "hora":                  # hora y frase corta, blancas, abajo a la izquierda; entran de golpe con el corte
        L_ = "v" if cfg["alto"] > cfg["ancho"] else "h"
        esquina(lienzo, tx, txt, tpm.get("fuente", "sans"), pl.get("alto_pct") or (tpm.get("alto_pct_v") if L_ == "v" else None) or tpm.get("alto_pct", 2.3), tpm.get("x_" + L_, 0.06), tpm.get("y_" + L_, 0.86),
                tpm.get("sombra", 0.3), (tpm.get("sombra_suave_v") if L_ == "v" else None) or tpm.get("sombra_suave", 0.5))
    elif est == "grande":
        pegar(lienzo, tx.capa(txt, tpm.get("fuente", "sans_light"), tpm.get("alto_pct", 4.0), [255, 255, 255], 0.5,
                              tpm.get("y", 0.5), sombra=0.45))


def dibujar_chat(lienzo, cfg, plan, pl, gi, tx, H):
    ch = cfg["chat"]; fps = cfg["fps"]
    golpes = np.array(plan["golpes"]); t = gi / fps
    ppl = ch["pulsos_por_linea"] * plan["golpes_por_pulso"]
    y = 0.36
    for j, ln in enumerate(ch["lineas"]):
        idx = int(round(1 + j * ppl))
        if idx >= len(golpes):
            break
        t0 = golpes[idx]
        if t < t0:
            break
        cps = ch.get("cps", 28)
        nch = min(len(ln["texto"]), int((t - t0) * cps) + 1)
        col = [235, 235, 235] if ln["de"] == "yo" else [236, 214, 92]
        cursor = "_" if (nch < len(ln["texto"]) or j == len(ch["lineas"]) - 1) and int(t * 2.2) % 2 == 0 else ""
        pegar(lienzo, tx.capa(ln["texto"][:nch] + cursor, "mono", ch.get("alto_pct", 1.35), col, 0.08, y,
                              ancho_max=0.84, alinear="izq"))
        y += ch.get("salto", 0.05)


def nueva_tesela(img, aw, ah, rng, i, cols=4, filas=4):
    """Teselas sobre una rejilla con jitter: las primeras grandes al centro, luego llenan celdas al azar."""
    cw, chh = aw / cols, ah / filas
    if i == 0:
        w = int(aw * 0.46); h = int(w * img.shape[0] / img.shape[1])
        return {"img": img, "x": (aw - w) // 2, "y": (ah - h) // 2, "w": w, "h": h}
    celda = (i * 7 + rng.randint(0, cols * filas - 1)) % (cols * filas)
    c, r = celda % cols, celda // cols
    w = int(cw * rng.uniform(1.15, 1.7)); h = int(w * img.shape[0] / img.shape[1])
    x = int(c * cw + rng.uniform(-0.25, 0.1) * cw); y = int(r * chh + rng.uniform(-0.25, 0.1) * chh)
    return {"img": img, "x": x, "y": y, "w": w, "h": h}


def componer_mosaico(teselas, aw, ah, espejo=False):
    comp = np.zeros((ah, aw, 3), np.uint8)
    for t in teselas[-40:]:
        im = cv2.resize(t["img"], (t["w"], t["h"]), interpolation=cv2.INTER_AREA)
        x0, y0 = t["x"], t["y"]; xa, ya = max(0, x0), max(0, y0)
        xb, yb = min(aw, x0 + t["w"]), min(ah, y0 + t["h"])
        if xb > xa and yb > ya:
            comp[ya:yb, xa:xb] = im[ya - y0:yb - y0, xa - x0:xb - x0]
    if espejo:  # caleidoscopio: se suma el cuadro con sus reflejos (aclarar) y queda simetrico en 4 direcciones
        comp = np.maximum(np.maximum(comp, comp[:, ::-1]), np.maximum(comp[::-1], comp[::-1, ::-1]))
    return comp


def tx_ancho(tx, txt, nombre, alto_pct):
    return fuente(nombre, alto_pct / 100 * unidad(tx.W, tx.H)).getlength(txt)


def dibujar_tablero(lienzo, cfg, tab, estado, pl, i, img, tx, W, H, ax, ay, aw, ah, planos):
    """Tablero de recap: titulo, casillas por periodo y la foto actual grande encima."""
    per = tab["periodos"]; nper = len(per)
    cols = 2; filas = (nper + 1) // 2
    mx = 0.07 * W; top = 0.20 * H; gy = 0.62 * H / filas
    sw = (W - 2 * mx - 0.05 * W) / 2; sh = sw * 0.75
    u = unidad(W, H)   # = H en vertical
    if W > H:  # horizontal: la reticula se acuesta (2 x 3 -> 3 x 2) y las casillas se miden por el alto
        filas = 2; cols = (nper + 1) // 2
        top = 0.24 * H; gy = 0.70 * H / filas
        sh = gy - 0.075 * H; sw = sh / 0.75
        mx = (W - cols * sw - (cols - 1) * 0.05 * W) / 2
    gris = [40, 40, 40]
    t0 = 0.07; tp = tab.get("alto_pct", 1.4)
    for j, l in enumerate(tab.get("titulo", [])):  # linea 1 a la izquierda, linea 2 a la derecha y un poco abajo
        x = 0.07 if j % 2 == 0 else 0.93 - tx_ancho(tx, l, "mono", tp) / W
        pegar(lienzo, tx.capa(l, "mono", tp, gris, x, t0 + 0.022 * j, alinear="izq"))
    if tab.get("anio"):
        pegar(lienzo, tx.capa(tab["anio"], "mono", tp, gris, 0.5, t0 + 0.06))
    # periodo del plano actual
    actual = pl.get("periodo")
    pidx = per.index(actual) if actual in per else None
    if pidx is None and actual:
        # subcarpetas tipo "01_ene-feb": usar orden de aparicion
        orden = []
        for p in planos:
            if p.get("periodo") and p["periodo"] not in orden:
                orden.append(p["periodo"])
        pidx = orden.index(actual) if actual in orden else 0
    pidx = pidx if pidx is not None else 0
    # al primer cuadro de un plano: la foto anterior se guarda en su casilla si cambia el periodo
    if i == 0:
        ant = estado.get("anterior")
        if ant is not None and ant["pidx"] != pidx:
            estado["tablero"][ant["pidx"]] = ant["img"]
    for j, l in enumerate(per):
        c, r = j % cols, j // cols
        x = mx + c * (sw + 0.05 * W); y = top + r * gy
        pegar(lienzo, tx.capa(l, "mono", tp * 0.85, gris, (x) / W, (y - 0.014 * u) / H, alinear="izq"))
        if j in estado["tablero"]:
            th = cv2.resize(estado["tablero"][j], (int(sw), int(sh)), interpolation=cv2.INTER_AREA)
            yy, xx = int(y + 0.008 * u), int(x)
            lienzo[yy:yy + th.shape[0], xx:xx + th.shape[1]] = th
    if img is None:  # cierre de tablero: solo casillas llenas
        return
    # foto actual grande: entrada rapida (escala 0.9 -> 1 en 4 cuadros) + etiqueta grande
    s = 0.9 + 0.1 * min(1, i / 4)
    w2, h2 = int(aw * s), int(ah * s)
    im2 = cv2.resize(img, (w2, h2), interpolation=cv2.INTER_AREA)
    x0 = (W - w2) // 2; y0 = int(ay + (ah - h2) / 2 + 0.03 * H)
    sombra = lienzo[y0 + 10:y0 + h2 + 10, x0 + 8:x0 + w2 + 8].astype(np.float32)
    lienzo[y0 + 10:y0 + h2 + 10, x0 + 8:x0 + w2 + 8] = (sombra * 0.82).astype(np.uint8)
    lienzo[y0:y0 + h2, x0:x0 + w2] = im2
    pegar(lienzo, tx.capa(per[pidx] if pidx < nper else str(actual), "sans_light", 3.0, [255, 255, 255], 0.5,
                          (y0 + h2 / 2) / H, sombra=0.5))
    estado["anterior"] = {"pidx": pidx, "img": img}


# ---------------------------------------------------------------- audio y entrega
def mezclar(cfg, plan, video_mudo, salida):
    mz = cfg["mezcla"]; dur = plan["duracion"]
    t0 = plan["inicio_musica"]; fo = mz["fade_out_s"]
    tmp = salida + ".audio.wav"
    filtros = f"[0:a]atrim=start={t0:.3f}:duration={dur:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.03," \
              f"afade=t=out:st={max(0, dur - fo):.3f}:d={fo:.3f},volume={mz['musica_db']}dB[m]"
    ins = ["-i", ruta(cfg, cfg["musica"])]
    salida_f = "[m]"
    v = cfg.get("voz")
    if v and v.get("ruta"):
        ins += ["-i", ruta(cfg, v["ruta"])]
        vf = "highpass=f=300,lowpass=f=3400,acompressor=threshold=-20dB:ratio=4" if v.get("estilo") == "nota_celular" \
            else "highpass=f=80,acompressor=threshold=-18dB:ratio=3"
        filtros += f";[1:a]adelay={int(v.get('inicio', 0) * 1000)}|{int(v.get('inicio', 0) * 1000)},{vf},asplit=2[v][vs]" \
                   f";[m][vs]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=350[md];[md][v]amix=inputs=2:normalize=0[mix]"
        salida_f = "[mix]"
    base = ["ffmpeg", "-nostdin", "-v", "error", "-y"] + ins
    # pasada 1: medir
    r = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-v", "info", "-y"] + ins + ["-filter_complex", filtros + f";{salida_f}loudnorm=I={mz['lufs']}:TP={mz['tp']}:LRA=11:print_format=json[o]",
                               "-map", "[o]", "-f", "null", "-"], capture_output=True, text=True)
    txt = r.stderr; js = json.loads(txt[txt.rfind("{"):txt.rfind("}") + 1])
    ln = (f"loudnorm=I={mz['lufs']}:TP={mz['tp']}:LRA=11:measured_I={js['input_i']}:measured_TP={js['input_tp']}:"
          f"measured_LRA={js['input_lra']}:measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true")
    techo = mz["tp"] - 1.0  # margen inicial: el AAC sube los picos ~1 dB
    for intento in range(3):
        subprocess.run(base + ["-filter_complex", filtros + f";{salida_f}{ln},aresample=192000,alimiter=limit={10 ** (techo / 20):.4f}"
                               f":attack=1:release=60:level=false,aresample=48000[o]", "-map", "[o]",
                               "-t", f"{dur:.3f}", "-c:a", "pcm_s16le", tmp], check=True)
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", video_mudo, "-i", tmp, "-map", "0:v", "-map", "1:a",
                        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart",
                        "-map_metadata", "-1", "-map_chapters", "-1", "-fflags", "+bitexact",
                        "-flags:v", "+bitexact", "-flags:a", "+bitexact", salida], check=True)
        r = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-i", salida, "-map", "0:a", "-af", "loudnorm=print_format=json",
                            "-f", "null", "-"], capture_output=True, text=True).stderr
        tp = float(json.loads(r[r.rfind("{"):r.rfind("}") + 1])["input_tp"])
        if tp <= mz["tp"] - 0.1:
            break
        techo -= (tp - mz["tp"]) + 0.3  # bajar el techo lo que se paso y repetir
    os.remove(tmp)


def hoja(cfg, plan, salida):
    """Un cuadro por plano (a los dos tercios), con look y texto: para revisar encuadres antes de renderizar."""
    W, H = int(cfg["ancho"] * 0.4) // 2 * 2, int(cfg["alto"] * 0.4) // 2 * 2; ax, ay, aw, ah = geometria_area(cfg, W, H)
    look = Look(cfg["look"], aw, ah, cfg["fps"]); tx = Texto(W, H); L = []
    for pl in plan["planos"]:
        c = cfg.get("cierre") or {}
        if pl["tipo"] == "cierre":
            pl = dict(pl, ruta=ruta(cfg, c["medio"]), medio_tipo="video", sub_inicio=c.get("inicio", 0), foco=c.get("foco", (0.5, 0.5)))
        if "ruta" not in pl:
            continue
        n = pl["f1"] - pl["f0"]; u = {"medio_tipo": "video", **pl, "f1": pl["f0"] + 1, "sub_inicio": pl["sub_inicio"] + n * 0.66 / cfg["fps"]}
        q = np.empty((H, W, 3), np.uint8); q[:] = np.array(cfg["fondo"], np.uint8)
        q[ay:ay + ah, ax:ax + aw] = look.aplicar(Fuente(u, aw, ah, cfg["fps"], cfg["movimiento"], 1).get(0).copy(), 0)
        if pl.get("texto") and pl["tipo"] == "medio":
            dibujar_texto_medio(q, cfg["texto_por_medio"], pl["texto"], 999, cfg["fps"], tx, pl, pl["f0"], cfg)
        elif pl["tipo"] == "cierre" and c.get("texto"):
            L_ = "v" if H > W else "h"
            esquina(q, tx, c["texto"], c.get("fuente", "sans"), (c.get("alto_pct_v") if L_ == "v" else None) or c.get("alto_pct", 2.6), c["x"][L_], c["y"][L_], 0.3, 0.5) if c.get("x") else pegar(q, tx.capa(c["texto"], c.get("fuente", "serif_italica"), c.get("alto_pct", 2.6), c.get("color", [255, 255, 255]), 0.5, c.get("y", 0.2), sombra=0.4))
        w = 300 if W > H else 170; q = cv2.cvtColor(cv2.resize(q, (w, round(H * w / W)), interpolation=cv2.INTER_AREA), cv2.COLOR_RGB2BGR)
        cv2.putText(q, f"{pl['inicio']:.1f}", (4, 13), 0, 0.4, (0, 210, 255), 1, cv2.LINE_AA); L.append(q)
    c = 6 if W > H else 11; L += [np.zeros_like(L[0])] * (-len(L) % c)
    cv2.imwrite(salida, np.concatenate([np.concatenate(L[i:i + c], 1) for i in range(0, len(L), c)], 0), [1, 88]); print("hoja:", salida)


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    cfg = cargar_config(sys.argv[1])
    fmt = sys.argv[sys.argv.index("--formato") + 1] if "--formato" in sys.argv else cfg.get("formato")
    if fmt:
        cfg["ancho"], cfg["alto"] = tam_formato(fmt)
    previa = "--previa" in sys.argv
    medios = listar_medios(cfg)
    rej = analizar_musica(cfg)
    plan = planear(cfg, medios, rej)
    if "--crf" in sys.argv:
        cfg["crf"] = int(sys.argv[sys.argv.index("--crf") + 1])
    out = os.path.abspath(sys.argv[sys.argv.index("--salida") + 1]) if "--salida" in sys.argv else ruta(cfg, cfg["salida"])
    if previa:
        out = out.replace(".mp4", "_previa.mp4")
    json.dump(plan, open(out.replace(".mp4", "_plan.json"), "w"), indent=1, ensure_ascii=False)
    print(f"tempo {plan['tempo']:.1f} bpm | pulso {plan['pulso_s']:.3f} s ({plan['golpes_por_pulso']} golpes) | "
          f"{len(plan['planos'])} planos | {plan['duracion']:.2f} s | musica desde {plan['inicio_musica']:.2f} s")
    if "--solo-plan" in sys.argv:
        return
    if "--hoja" in sys.argv:
        hoja(cfg, plan, sys.argv[sys.argv.index("--hoja") + 1]); return
    mudo = out.replace(".mp4", "_mudo.mp4")
    if "--solo-mezcla" in sys.argv and os.path.exists(mudo):
        plan = json.load(open(out.replace(".mp4", "_plan.json")))
    else:
        render(cfg, plan, medios, mudo, escala=0.5 if previa else 1.0)
    mezclar(cfg, plan, mudo, out)
    if "--conservar-mudo" not in sys.argv and "--solo-mezcla" not in sys.argv:
        os.remove(mudo)
    print("listo:", out)


if __name__ == "__main__":
    main()
