#!/usr/bin/env python3
"""Convierte proyecto.json (marca + ritmo + clips + estructura) en timeline.json cortado a la rejilla.

Uso: python3 planificar.py proyecto.json timeline.json [--formato 9:16|16:9|1:1|4:5]
     (--formato cambia "salida.ancho/alto" del proyecto; sin él queda lo que diga el proyecto, 1080x1920 por defecto)

Rejilla:
  "ritmo": {"bpm": 120, "inicio": 0.0}          -> golpe cada 60/bpm s
  "ritmo": {"golpes": [0.0, 0.48, 0.97, ...]}  -> lista de golpes de sonido (irregular)
  "ritmo": {"audio": "pista.wav"}              -> detecta golpes fuertes de una pista propia
Cada sección dura N "beats" (= intervalos de la rejilla) y corta cada `corte` beats (0.25, 0.5, 1, 2...).
"""
import sys, json, os, glob, math
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comun import movimiento, fila_en, probe, tam_formato


def golpes_de_audio(path, umbral_pct=93, sep=0.12):
    import subprocess
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", "22050", "-f", "s16le", "-"], capture_output=True).stdout
    y = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
    hop = 512; n = len(y) // hop
    fr = np.lib.stride_tricks.sliding_window_view(y[: n * hop + 1024], 1024)[::hop][:n] * np.hanning(1024)
    S = np.abs(np.fft.rfft(fr, axis=1))
    flux = np.maximum(0, np.diff(np.log1p(S), axis=0)).sum(1)
    flux = np.concatenate([[0], flux]); thr = np.percentile(flux, umbral_pct)
    w = int(sep * 22050 / hop); out = []
    for k in range(1, len(flux) - 1):
        if flux[k] > thr and flux[k] == flux[max(0, k - w):k + w + 1].max():
            out.append(round(k * hop / 22050, 3))
    return out


class Rejilla:
    def __init__(self, ritmo, dur_min=120):
        if "golpes" in ritmo:
            g = list(ritmo["golpes"])
        elif "audio" in ritmo:
            g = golpes_de_audio(ritmo["audio"])
        else:
            p = 60.0 / ritmo.get("bpm", 120); t0 = ritmo.get("inicio", 0.0)
            g = [t0 + k * p for k in range(int(dur_min / p) + 2)]
        if g[0] > 0.001:
            g = [0.0] + g
        d = np.diff(g); last = float(np.median(d[-8:])) if len(d) else 0.5
        while g[-1] < dur_min:
            g.append(g[-1] + last)
        self.g = np.array(g)

    def t(self, b):
        k = int(math.floor(b)); f = b - k
        k = min(k, len(self.g) - 2)
        return float(self.g[k] + f * (self.g[k + 1] - self.g[k]))


def lista_clips(cfg):
    out = []
    for c in cfg:
        if "carpeta" in c:
            for p in sorted(glob.glob(os.path.join(c["carpeta"], "*.mp4")) + glob.glob(os.path.join(c["carpeta"], "*.mov"))):
                out.append({"src": p, "in": c.get("in", 0), "out": c.get("out"), "etiqueta": c.get("etiqueta", "")})
        else:
            out.append(dict(c))
    for c in out:
        c.setdefault("in", 0.0); pr = probe(c["src"]); c["out"] = min(c.get("out") or pr["dur"], pr["dur"] - 0.2); c["mov"] = movimiento(c["src"])
    return out


class Selector:
    """Elige clip + punto de entrada: alterna clips, prefiere tramos con mucha energía, evita repetir tramos."""
    def __init__(self, clips, semilla=7):
        self.c = clips; self.usado = {i: [] for i in range(len(clips))}; self.rng = np.random.default_rng(semilla); self.ultimo = -1; self.k = 0

    def libre(self, i, t, d):
        # no repetir tramos y no cruzar un corte que ya traiga el clip (material editado o de archivo)
        if any(r.get("corte") and t < r["t"] <= t + d + 0.1 for r in self.c[i]["mov"]["filas"]):
            return False
        return all(t + d < a or t > b for a, b in self.usado[i])

    def candidatos(self, d, preferir=None):
        cs = []
        for i, c in enumerate(self.c):
            if preferir and preferir not in c.get("etiqueta", ""):
                continue
            for r in c["mov"]["filas"]:
                t = r["t"]
                if t < c["in"] or t + d > c["out"] or not self.libre(i, t, d):
                    continue
                cs.append((i, t, r))
        return cs

    def elegir(self, d, preferir=None, match_dir=None, quieto=False):
        cs = self.candidatos(d, preferir) or self.candidatos(d) or [(0, self.c[0]["in"], fila_en(self.c[0]["mov"], self.c[0]["in"]))]
        def score(x):
            i, t, r = x
            e = r["energia"]
            s = (-e if quieto else e) + self.rng.uniform(0, 0.15)
            if i == self.ultimo:
                s -= 5
            s -= 0.3 * sum(1 for _ in self.usado[i])  # repartir
            if match_dir is not None:
                v = np.array(r["dir"]); m = np.array(match_dir)
                cos = float(v @ m / (np.linalg.norm(v) * np.linalg.norm(m) + 1e-6))
                s += 3 * cos
            return s
        i, t, r = max(cs, key=score)
        self.usado[i].append((t - 0.3, t + d + 0.3)); self.ultimo = i
        return i, t


def planificar(P):
    sal = P.get("salida", {}); fps = sal.get("fps", 30)
    R = Rejilla(P["ritmo"]); clips = lista_clips(P["clips"]) if any(s.get("tipo", "planos") == "planos" and not s.get("tomas") for s in P["estructura"]) else []; S = Selector(clips, P.get("semilla", 7))
    planos, eventos, secciones = [], [], []
    VERT = sal.get("alto", 1920) > sal.get("ancho", 1080)
    b = 0.0; ncorte = 0
    for sec in P["estructura"]:
        L = sec["beats"]; t0, t1 = R.t(b), R.t(b + L)
        INT = {"negro": 0.0, "tagline": 0.0}
        secciones.append({"nombre": sec["seccion"], "tipo": sec.get("tipo", "planos"), "t0": round(t0, 3), "t1": round(t1, 3),
                          "intensidad": sec.get("intensidad", INT.get(sec.get("tipo", "planos"), 0.7))})
        son = sec.get("sonido", [])
        son = [son] if isinstance(son, str) else son
        for s in son:
            eventos.append({"t": round(t0, 3), "t1": round(t1, 3), "tipo": s, "seccion": sec["seccion"]})
        tipo = sec.get("tipo", "planos")
        if tipo in ("negro", "tagline"):
            planos.append({"t0": round(t0, 3), "t1": round(t1, 3), "tipo": tipo, "seccion": sec["seccion"],
                           "tarjetas": sec.get("tarjetas"), "fx_entrada": sec.get("fx_entrada", [])})
            b += L; continue
        c = sec.get("corte", 1.0); n = max(1, int(round(L / c)))
        fxs = sec.get("fx_cortes", []); cada = sec.get("cada", 1)
        prev_dir = None
        tomas = sec.get("tomas")                 # montaje elegido a mano: una toma por corte, en orden
        if tomas:
            n = len(tomas)
            if abs(n * c - L) > 0.01:
                raise SystemExit(f"sección «{sec['seccion']}»: {n} tomas de {c} golpes no llenan {L} golpes")
        for j in range(n):
            ta, tb = R.t(b + j * c), R.t(b + (j + 1) * c)
            d = tb - ta
            ramp = sec.get("ramp")
            vel = sec.get("vel", 1.0)
            dsrc = d * (vel if not ramp else float(np.mean(ramp)) * vel) + 0.2
            if tomas:                            # [clip, segundo, x, y, zoom] y, si hace falta, un sexto con {"v": {...}, "fx": [...], "vel": 1.2}
                q = tomas[j]; ex = dict(q[5]) if len(q) > 5 else {}
                ex = {**{k: v for k, v in ex.items() if k not in ("h", "v")}, **ex.get("v" if VERT else "h", {})}
                src = next((x["src"] for x in P["clips"] if os.path.splitext(os.path.basename(x.get("src", "")))[0] == q[0]), None)
                if not src:
                    raise SystemExit(f"la toma «{q[0]}» no está en la lista de clips")
                pl = {"t0": round(ta, 3), "t1": round(tb, 3), "tipo": "clip", "seccion": sec["seccion"], "src": src, "in": ex.get("in", q[1]), "vel": ex.get("vel", vel),
                      "ramp": ramp, "sujeto_x": ex.get("x", q[2]), "sujeto_y": ex.get("y", q[3]), "zoom": ex.get("zoom", q[4]), "fx_entrada": ex.get("fx", []),
                      "empuje": ex.get("empuje", sec.get("empuje", 0.0)), "blur": sec.get("blur", False), "fondo_estrobo": sec.get("fondo_estrobo", False), "match": False}
                if sec.get("mitades") and j > 0:
                    pl["split"] = {"modo": "mitades", "lado": j % 2, "alto": 1.0, "costura": sec.get("costura", 0), "apiladas": VERT and sec.get("mitades_apiladas", True)}
                    planos[-1]["extender"] = round(planos[-1].get("extender", 0) + (tb - ta), 3)
                planos.append(pl)
                if j > 0 or ncorte > 0:
                    eventos.append({"t": round(ta, 3), "tipo": "corte", "fx": pl["fx_entrada"], "seccion": sec["seccion"]})
                ncorte += 1
                continue
            i, tin = S.elegir(dsrc, sec.get("etiqueta"), prev_dir if sec.get("match") else None, quieto=sec.get("quieto", False))
            mv = clips[i]["mov"]
            fil = [r for r in mv["filas"] if tin <= r["t"] <= tin + dsrc] or [fila_en(mv, tin)]
            cx = float(np.average([r["cx"] for r in fil], weights=[r["energia"] + 1e-3 for r in fil]))
            # match de movimiento: se eligió el tramo cuya dirección coincide con la del plano anterior y el
            # encuadre se centra en el sujeto (sujeto_x), así ambos planos quedan con el sujeto en el mismo lugar
            prev_dir = fil[-1]["dir"]
            fx = []
            if fxs and j > 0 and (j % cada == 0):
                fx = [fxs[(j // cada) % len(fxs)]]
            if j == 0 and sec.get("fx_entrada"):
                fx = list(sec["fx_entrada"])
            pl = {"t0": round(ta, 3), "t1": round(tb, 3), "tipo": "clip", "seccion": sec["seccion"], "src": clips[i]["src"],
                  "in": round(tin, 3), "vel": vel, "ramp": ramp, "sujeto_x": round(cx, 3), "zoom": sec.get("zoom", 1.0),
                  "fx_entrada": fx, "blur": sec.get("blur", False), "fondo_estrobo": sec.get("fondo_estrobo", False), "match": bool(sec.get("match")) and j > 0}
            if sec.get("split_en") and j in sec["split_en"]:
                pl["split"] = sec.get("split", {"n": 3, "desfase": 0.15, "modo": "franjas"})
            if sec.get("mitades") and j > 0:
                # split screen de dos mitades con relevo: cambia un lado por corte, el otro sigue con el plano anterior
                pl["split"] = {"modo": "mitades", "lado": j % 2, "alto": sec.get("mitades_alto", 1.0), "costura": sec.get("costura", 4)}
                pl["match"] = True
                planos[-1]["extender"] = round(planos[-1].get("extender", 0) + (tb - ta), 3)
            planos.append(pl)
            if j > 0 or ncorte > 0:
                eventos.append({"t": round(ta, 3), "tipo": "corte", "fx": fx, "seccion": sec["seccion"]})
            ncorte += 1
        b += L
    dur = R.t(b)
    textos = []
    for tx in P.get("textos", []):
        tx = {**{k: v for k, v in tx.items() if k not in ("h", "v")}, **tx.get("v" if VERT else "h", {})}
        s = next((x for x in secciones if x["nombre"] == tx.get("seccion")), None)
        a = s["t0"] if s else float(tx.get("desde", 0)); z = s["t1"] if s else (dur if tx.get("hasta", "fin") == "fin" else float(tx["hasta"]))
        if tx.get("desde_seccion"):
            a = next(x["t0"] for x in secciones if x["nombre"] == tx["desde_seccion"])
        if tx.get("hasta_seccion"):
            z = next(x["t0"] for x in secciones if x["nombre"] == tx["hasta_seccion"])
        textos.append(dict(tx, t0=round(a + tx.get("retraso", 0), 3), t1=round(z, 3)))
    # golpes de la rejilla dentro del video (para el diseño sonoro)
    golpes = [round(float(x), 3) for x in R.g if x < dur]
    return {"salida": {"ancho": sal.get("ancho", 1080), "alto": sal.get("alto", 1920), "fps": fps, "dur": round(dur, 3)},
            "marca": P.get("marca", {}), "estilo": P.get("estilo", {}), "sonido": P.get("sonido", {}),
            "ritmo": P["ritmo"] if "audio" not in P["ritmo"] else {"audio": P["ritmo"]["audio"]},
            "golpes": golpes, "secciones": secciones, "planos": planos, "eventos": eventos, "textos": textos}


if __name__ == "__main__":
    if "--formato" in sys.argv:
        i = sys.argv.index("--formato"); FORMATO = sys.argv[i + 1]; del sys.argv[i:i + 2]
    else:
        FORMATO = None
    P = json.load(open(sys.argv[1]))
    if FORMATO:
        P.setdefault("salida", {})["ancho"], P["salida"]["alto"] = tam_formato(FORMATO)
    base = os.path.dirname(os.path.abspath(sys.argv[1]))
    for c in P["clips"]:
        for k in ("src", "carpeta"):
            if k in c and not os.path.isabs(c[k]):
                c[k] = os.path.join(base, c[k])
    falta = [c["src"] for c in P["clips"] if "src" in c and not os.path.exists(c["src"])]
    if falta:
        raise SystemExit("Falta material:\n  " + "\n  ".join(os.path.relpath(x) for x in falta) + f"\nTráelo con: python3 {os.path.relpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'material.py'))} {os.path.relpath(base)}\no pon ahí clips tuyos con esos nombres.")
    T = planificar(P)
    json.dump(T, open(sys.argv[2], "w"), ensure_ascii=False, indent=1)
    np_ = [p for p in T["planos"] if p["tipo"] == "clip"]
    ds = [p["t1"] - p["t0"] for p in np_]
    print(f"timeline: {T['salida']['dur']} s, {len(T['planos'])} planos ({len(np_)} de clip), media {np.mean(ds):.2f} s, min {min(ds):.2f} s")
