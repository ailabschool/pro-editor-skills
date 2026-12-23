#!/usr/bin/env python3
"""QA del montaje: duracion/resolucion/fps, LUFS y pico, cuadricula de control y cortes contra golpes.

    python3 qa.py salida.mp4 [--plan salida_plan.json] [--golpes verdad.golpes.json] [--hoja cuadricula.jpg] [--umbral 0.035]
    (preset notas_celular / mosaico: usa --umbral 0.012, porque cada tesela nueva cambia solo una parte del cuadro)

Cortes contra golpes (lo importante de este formato):
  1. Detecta los cortes reales del MP4 (diferencia de cuadros, no lee el plan).
  2. Detecta los golpes en el AUDIO FINAL del MP4 con beats.py (o usa --golpes si la musica tiene tempo conocido).
  3. Compara cada corte con el golpe o medio golpe mas cercano y reporta el error en ms y en cuadros.
  Aprueba si >= 90 % de los cortes caen a <= 1 cuadro (33 ms a 30 fps) de la rejilla.
Imprime un JSON con todo; codigo de salida 1 si algo falla.
"""
import json, os, subprocess, sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import beats as B  # noqa: E402


def probe(p):
    r = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", p],
                                  capture_output=True, text=True).stdout)
    v = [s for s in r["streams"] if s["codec_type"] == "video"][0]
    a = [s for s in r["streams"] if s["codec_type"] == "audio"]
    n, d = map(int, v["r_frame_rate"].split("/"))
    return {"w": v["width"], "h": v["height"], "fps": n / d, "dur": float(r["format"]["duration"]),
            "audio": bool(a), "tags_formato": r["format"].get("tags", {}), "vcodec": v["codec_name"]}


def loudness(p):
    r = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-i", p, "-af", "loudnorm=print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    js = json.loads(r[r.rfind("{"):r.rfind("}") + 1])
    return float(js["input_i"]), float(js["input_tp"])


def cortes(p, W=72, H=128, umbral=0.035):
    """Cuadros donde hay corte (lee el video en flujo, poca memoria)."""
    pr = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-i", p, "-vf", f"scale={W}:{H}", "-f", "rawvideo",
                           "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    n = W * H * 3; prev = None; d = [0.0]
    while True:
        buf = pr.stdout.read(n)
        if len(buf) < n:
            break
        f = np.frombuffer(buf, np.uint8).astype(np.int16)
        if prev is not None:
            d.append(float(np.abs(f - prev).mean()) / 255)
        prev = f
    pr.wait()
    d = np.array(d)
    out = []
    for i in range(1, len(d)):
        lo, hi = max(0, i - 5), min(len(d), i + 6)
        loc = np.r_[d[lo:i], d[i + 1:hi]]
        if d[i] > umbral and d[i] >= d[lo:hi].max() and d[i] > 2.5 * np.median(loc) + umbral / 3.5:
            out.append(i)
    return out


def hoja(p, salida, cols=6, filas=4):
    dur = probe(p)["dur"]; n = cols * filas
    sel = "+".join(f"eq(n\\,{int(i * dur / n * 30)})" for i in range(n))
    _fd = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "fonts")   # fuente de la skill, ruta relativa
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", os.path.abspath(p), "-vf",
                    f"select='{sel}',scale=180:-2,drawtext=fontfile=Inter-Medium.otf:"
                    f"text='%{{pts\\:hms}}':x=4:y=4:fontsize=13:fontcolor=yellow:box=1:boxcolor=black@0.6,tile={cols}x{filas}",
                    "-frames:v", "1", "-vsync", "0", os.path.abspath(salida)], check=False, cwd=_fd)


def main():
    p = sys.argv[1]
    arg = lambda k: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else None
    info = probe(p)
    rep = {"archivo": os.path.basename(p), **{k: info[k] for k in ("w", "h", "fps", "dur", "audio", "vcodec")}}
    rep["metadatos_formato"] = {k: v for k, v in info["tags_formato"].items() if k not in ("major_brand", "minor_version", "compatible_brands")}
    fallas = []
    res = [tuple(int(x) for x in arg("--res").lower().split("x"))] if arg("--res") else [(1080, 1920), (1920, 1080)]
    if (info["w"], info["h"]) not in res:  # vertical u horizontal; --res ANCHOxALTO para otra (p. ej. previa)
        fallas.append(f"resolucion {info['w']}x{info['h']} (se espera {' o '.join(f'{w}x{h}' for w, h in res)})")
    if info["audio"]:
        I, TP = loudness(p)
        rep["lufs"], rep["pico_dbtp"] = I, TP
        if abs(I + 14) > 1.0:
            fallas.append(f"LUFS {I} (objetivo -14 +/-1)")
        if TP > -0.9:
            fallas.append(f"pico {TP} dBTP (maximo -1)")
    fps = info["fps"]
    cs = cortes(p, umbral=float(arg("--umbral") or 0.035))
    plan = json.load(open(arg("--plan"))) if arg("--plan") else None
    if plan:
        esperados = [pl["f0"] for pl in plan["planos"][1:]]
        casan = [c for c in cs if any(abs(e - c) <= 2 for e in esperados)]
        extra = [c for c in cs if c not in casan]
        rep["cortes_del_plan_encontrados_pct"] = round(100 * np.mean([any(abs(e - c) <= 2 for c in cs) for e in esperados]), 1) if esperados else None
        rep["cortes_no_planeados"] = [{"t": round(c / fps, 3), "plano": next((pl["n"] for pl in plan["planos"] if pl["f0"] <= c < pl["f1"]), None)} for c in extra]
        if extra:
            rep["aviso"] = "Hay cortes dentro de algun clip (el material trae empalmes propios): mueve su 'inicio' o recortalo."
        cs = casan
    tc = np.array(cs) / fps
    if arg("--golpes"):
        g = np.array(json.load(open(arg("--golpes")))["golpes"])
        ini = 0.0
        if arg("--plan"):
            ini = json.load(open(arg("--plan"))).get("inicio_musica", 0.0)
        g = g[g >= ini - 0.01] - ini
        rep["golpes_fuente"] = "verdad conocida (--golpes)"
    else:
        tmp = p + ".wav"
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", p, "-vn", "-ac", "1", tmp], check=True)
        g = np.array(B.analizar(tmp)["beats"]); os.remove(tmp)
        rep["golpes_fuente"] = "detectados en el audio final"
    rej = np.sort(np.r_[g, (g[:-1] + g[1:]) / 2]) if len(g) > 1 else g
    if len(tc) and len(rej):
        err = np.array([t - rej[np.argmin(np.abs(rej - t))] for t in tc])
        ok = np.abs(err) <= 1.0 / fps + 0.004
        rep["cortes"] = len(tc)
        rep["cortes_en_rejilla_pct"] = round(100 * ok.mean(), 1)
        rep["error_medio_ms"] = round(1000 * float(np.mean(err)), 1)
        rep["error_max_ms"] = round(1000 * float(np.max(np.abs(err))), 1)
        rep["cortes_fuera"] = [round(float(t), 3) for t, o in zip(tc, ok) if not o]
        golpe_entero = np.array([np.min(np.abs(g - t)) <= 1.0 / fps + 0.004 for t in tc])
        rep["cortes_en_golpe_entero_pct"] = round(100 * golpe_entero.mean(), 1)
        if ok.mean() < 0.9:
            fallas.append(f"solo {rep['cortes_en_rejilla_pct']} % de cortes en la rejilla")
    if arg("--hoja"):
        hoja(p, arg("--hoja"))
        rep["hoja"] = arg("--hoja")
    rep["fallas"] = fallas
    print(json.dumps(rep, indent=1, ensure_ascii=False))
    sys.exit(1 if fallas else 0)


if __name__ == "__main__":
    main()
