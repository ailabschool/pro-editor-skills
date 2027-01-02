#!/usr/bin/env python3
"""Revisión final de un MP4 antes de publicarlo, y exportación lista para redes.

  python3 kit/revisar.py final.mp4                         # revisa y escribe final.revision.md + final.revision.jpg
  python3 kit/revisar.py final.mp4 --edl edl.json          # además compara tamaño, fps y duración con el EDL
  python3 kit/revisar.py final.mp4 --exportar listo.mp4    # si no hay FALLA, escribe la versión para subir, sin metadatos

Mira el archivo cuadro por cuadro y el audio, y reporta: OK, AVISO (míralo tú) o FALLA (no lo publiques así).
Lo que una máquina no puede juzgar sola (texto cortado en un borde, texto debajo de los botones de la app) lo deja
en una imagen con los cuadros sospechosos y las zonas de la interfaz marcadas, para que lo mires en un minuto.
"""
import os, sys, json, argparse, subprocess, shutil, re
import numpy as np

R = {"ok": [], "aviso": [], "falla": []}
def ok(t): R["ok"].append(t); print("  OK     " + t)
def aviso(t, que): R["aviso"].append((t, que)); print("  AVISO  " + t + "\n         → " + que)
def falla(t, que): R["falla"].append((t, que)); print("  FALLA  " + t + "\n         → " + que)


def probe(p):
    j = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", p],
                                  capture_output=True, text=True, check=True).stdout)
    v = next((s for s in j["streams"] if s["codec_type"] == "video"), None)
    a = next((s for s in j["streams"] if s["codec_type"] == "audio"), None)
    return j["format"], v, a

def tc(i, fps):
    return f"{i / fps:6.2f} s (cuadro {i})"

def rachas(mask, minimo):
    out, ini = [], None
    for i, m in enumerate(list(mask) + [False]):
        if m and ini is None: ini = i
        if not m and ini is not None:
            if i - ini >= minimo: out.append((ini, i - 1))
            ini = None
    return out


def contenedor(p, edl):
    fmt, v, a = probe(p)
    if v is None:
        falla("el archivo no tiene video", "vuelve a renderizar"); return None
    n, d = (int(x) for x in v.get("avg_frame_rate", "0/1").split("/"))
    fps = n / d if d else 0
    W, H, dur = int(v["width"]), int(v["height"]), float(fmt.get("duration", 0))
    rel = W / H
    nombre = "9:16 vertical" if abs(rel - 9 / 16) < 0.01 else "16:9 horizontal" if abs(rel - 16 / 9) < 0.01 else "1:1" if abs(rel - 1) < 0.01 else "4:5" if abs(rel - 0.8) < 0.01 else None
    (ok if nombre else lambda t: aviso(t, "no es 9:16, 16:9, 1:1 ni 4:5: las redes le pondrán barras o lo recortarán"))(f"{W}×{H} ({nombre or 'proporción poco común'}), {fps:.2f} cuadros/s, {dur:.2f} s")
    if min(W, H) < 1080:
        aviso(f"el lado corto mide {min(W, H)} px", "las redes esperan 1080; súbelo desde el EDL (\"w\"/\"h\"), no escalando el MP4")
    if v.get("codec_name") != "h264" or v.get("pix_fmt") != "yuv420p":
        aviso(f"video en {v.get('codec_name')} / {v.get('pix_fmt')}", "para redes conviene H.264 con yuv420p: usa --exportar")
    else:
        ok("H.264, yuv420p")
    r_n, r_d = (int(x) for x in v.get("r_frame_rate", "0/1").split("/"))
    if r_d and abs(r_n / r_d - fps) > 0.5:
        aviso("cuadros por segundo variables", "pásalo por --exportar para dejarlo a ritmo constante")
    if edl:
        e = json.load(open(edl, encoding="utf-8"))
        ef = float(e.get("fps", 24)); ed = sum(float(s.get("dur", 0)) for s in e.get("shots", [])) / ef
        if (e.get("w"), e.get("h")) != (W, H):
            falla(f"el EDL dice {e.get('w')}×{e.get('h')} y el video mide {W}×{H}", "no es el render de ese EDL, o se escaló después")
        elif abs(ed - dur) > 0.15 or abs(ef - fps) > 0.05:
            falla(f"el EDL dura {ed:.2f} s a {ef:g} cuadros/s y el video {dur:.2f} s a {fps:.2f}", "el render se cortó o es de otra versión: renderiza de nuevo")
        else:
            ok("coincide con el EDL (tamaño, ritmo y duración)")
    return dict(W=W, H=H, fps=fps or 24, dur=dur, audio=a)


def imagen(p, info, hoja):
    import cv2
    cap = cv2.VideoCapture(p)
    W, H, fps = info["W"], info["H"], info["fps"]
    sw = 320; sh = max(2, int(round(H * sw / W)))
    luz, dif, borde, prev, i = [], [], [], None, 0
    brillo = []
    while True:
        okk, f = cap.read()
        if not okk: break
        g = cv2.cvtColor(cv2.resize(f, (sw, sh), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY).astype(np.int16)
        luz.append(float(g.mean())); brillo.append(int(g.max()))
        dif.append(0.0 if prev is None else float(np.abs(g - prev).mean()))
        # trazos que tocan el borde: muchas alternancias fuertes a lo largo de la orilla sobre un fondo liso
        s = 0.0
        for linea, dentro in ((g[:, 0], g[:, 6]), (g[:, -1], g[:, -7]), (g[0, :], g[4, :]), (g[-1, :], g[-5, :])):
            saltos = int((np.abs(np.diff(linea)) > 70).sum())
            liso = float(np.median(np.abs(np.diff(dentro)))) < 3
            if saltos >= 4 and liso:
                s = max(s, saltos / len(linea))
        borde.append(s)
        prev = g; i += 1
    cap.release()
    n = len(luz)
    if n == 0:
        falla("no pude leer ningún cuadro", "el archivo está dañado: renderiza de nuevo"); return
    if abs(n / fps - info["dur"]) > 0.25:
        aviso(f"leí {n} cuadros ({n / fps:.2f} s) y el archivo dice {info['dur']:.2f} s", "puede haber cuadros repetidos o perdidos: usa --exportar")
    negro = rachas((np.array(luz) < 9) & (np.array(brillo) < 60), max(3, int(fps * 0.12)))   # negro de verdad: texto sobre negro no cuenta
    interior = [r for r in negro if r[0] > 2 and r[1] < n - int(fps * 0.5)]
    if interior:
        aviso(f"{len(interior)} tramo(s) en negro a media pieza: " + "; ".join(f"{tc(a, fps)} por {(b - a + 1) / fps:.2f} s" for a, b in interior[:4]),
              "si no es un corte a negro intencional, falta material o un plano quedó sin fuente")
    else:
        ok("sin tramos en negro inesperados")
    if negro and negro[0][0] <= 2 and negro[0][1] - negro[0][0] + 1 > fps * 0.3:
        aviso(f"empieza con {(negro[0][1] + 1) / fps:.2f} s en negro", "el primer cuadro es la portada y el gancho: empieza ya con imagen")
    quieto = rachas(np.array(dif[1:]) < 0.12, int(fps * 2.0))
    if quieto:
        aviso(f"{len(quieto)} tramo(s) sin ningún movimiento: " + "; ".join(f"{tc(a + 1, fps)} por {(b - a + 1) / fps:.1f} s" for a, b in quieto[:4]),
              "si es una imagen fija a propósito, dale un movimiento mínimo de cámara; si no, un clip se congeló")
    else:
        ok("sin tramos congelados")
    cortes = int((np.array(dif) > 18).sum())
    ok(f"unos {cortes} cortes (uno cada {info['dur'] / max(1, cortes):.1f} s en promedio)")
    # cuadros con trazos en la orilla, agrupados
    cand, ult = [], -999
    for k in np.argsort(borde)[::-1]:
        if borde[k] <= 0 or len(cand) >= 4: break
        if all(abs(k - c) > fps * 0.8 for c in cand): cand.append(int(k))
    if cand:
        aviso(f"{len(cand)} cuadro(s) con trazos pegados a la orilla: " + ", ".join(tc(c, fps).strip() for c in sorted(cand)),
              f"mira {os.path.basename(hoja)}: si es texto cortado, reduce su tamaño o usa build_edl.py --formato; si es parte del estilo, déjalo")
    else:
        ok("ningún trazo pegado a la orilla del cuadro")
    # hoja: sospechosos + tres cuadros con las zonas de la interfaz (solo vertical)
    cap = cv2.VideoCapture(p); celdas = []
    vertical = H > W
    for k, et in [(c, "orilla") for c in sorted(cand)] + [(int(n * q), "zonas") for q in (0.15, 0.5, 0.85)]:
        cap.set(cv2.CAP_PROP_POS_FRAMES, k); okk, f = cap.read()
        if not okk: continue
        th = 480; tw = int(round(W * th / H)); f = cv2.resize(f, (tw, th), interpolation=cv2.INTER_AREA)
        if et == "zonas" and vertical:                       # donde las apps ponen nombre, texto y botones
            o = f.copy()
            cv2.rectangle(o, (0, 0), (tw, int(th * 0.11)), (40, 40, 230), -1)
            cv2.rectangle(o, (0, int(th * 0.78)), (tw, th), (40, 40, 230), -1)
            cv2.rectangle(o, (int(tw * 0.86), int(th * 0.45)), (tw, int(th * 0.78)), (40, 40, 230), -1)
            f = cv2.addWeighted(o, 0.38, f, 0.62, 0)
        cv2.putText(f, f"{et} {k / fps:.1f}s", (6, 20), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 255, 255), 2)
        celdas.append(f)
    cap.release()
    if celdas:
        hh = max(c.shape[0] for c in celdas)
        cv2.imwrite(hoja, np.hstack([np.pad(c, ((0, hh - c.shape[0]), (0, 6), (0, 0))) for c in celdas]), [cv2.IMWRITE_JPEG_QUALITY, 85])
        if vertical:
            aviso("zonas de la interfaz: no puedo saber si tu texto cae debajo de los botones",
                  f"mira {os.path.basename(hoja)}: nada importante dentro de lo rojo (medidas aproximadas: cada app cambia las suyas)")


def sonido(p, info):
    if info["audio"] is None:
        aviso("el video no tiene audio", "un video mudo se siente roto: agrega voz, música o al menos efectos (kit/sonido.py)")
        return
    out = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", p, "-map", "0:a:0", "-af", "ebur128=peak=true", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    res = out[out.rfind("Summary"):]
    I = re.search(r"I:\s+(-?[\d.]+) LUFS", res); P = re.search(r"Peak:\s+(-?[\d.]+) dBFS", res)
    if not I:
        aviso("no pude medir el volumen", "revisa que el audio se oiga"); return
    I, P = float(I.group(1)), float(P.group(1)) if P else 0.0
    if I < -40:
        falla(f"el audio está prácticamente en silencio ({I:.0f} LUFS)", "la pista está vacía: vuelve a mezclar")
    elif I < -17 or I > -11:
        aviso(f"volumen {I:.1f} LUFS (las redes trabajan cerca de −14)", "con --exportar se normaliza a −14")
    else:
        ok(f"volumen {I:.1f} LUFS")
    if P > -0.3:
        aviso(f"pico de {P:.1f} dBFS", "está al límite y puede distorsionar: con --exportar baja a −1.5")
    else:
        ok(f"pico {P:.1f} dBFS")
    a = info["audio"]
    if abs(float(a.get("duration", info["dur"])) - info["dur"]) > 0.3:
        aviso(f"el audio dura {float(a.get('duration', 0)):.2f} s y el video {info['dur']:.2f} s", "alinea la mezcla con el video antes de exportar")


def exportar(p, sal, info):
    cmd = ["ffmpeg", "-y", "-v", "error", "-i", p, "-map", "0:v:0", "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-profile:v", "high",
           "-pix_fmt", "yuv420p", "-r", f"{info['fps']:.3f}", "-vsync", "cfr", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709"]
    if info["audio"] is not None:
        cmd += ["-map", "0:a:0", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", "-c:a", "aac", "-b:a", "192k"]
    con = sal + ".tmp.mp4"; subprocess.run(cmd + ["-movflags", "+faststart", con], check=True)
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from sin_metadatos import limpia                       # la entrega sale siempre sin metadatos
    r = limpia(con, sal, 192); os.remove(con)
    print(f"\nExportado: {sal} ({os.path.getsize(sal) / 1e6:.1f} MB), H.264 yuv420p" + (", audio a −14 LUFS" if info["audio"] is not None else ", sin audio") + (", sin metadatos" if not r else "\nAVISO: quedan rastros: " + "; ".join(r)))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video"); ap.add_argument("--edl"); ap.add_argument("--exportar")
    ap.add_argument("--forzar", action="store_true", help="exporta aunque haya FALLA")
    a = ap.parse_args()
    if not os.path.exists(a.video):
        raise SystemExit(f"No encuentro {a.video}")
    if not shutil.which("ffprobe"):
        raise SystemExit("Falta ffmpeg/ffprobe en el PATH.")
    base = os.path.splitext(a.video)[0]
    print("Archivo"); info = contenedor(a.video, a.edl)
    if info:
        print("Imagen"); imagen(a.video, info, base + ".revision.jpg")
        print("Sonido"); sonido(a.video, info)
    with open(base + ".revision.md", "w", encoding="utf-8") as f:
        f.write(f"# Revisión de {os.path.basename(a.video)}\n\n")
        for k, tit in (("falla", "Fallas (no publicar así)"), ("aviso", "Avisos (míralos)")):
            if R[k]:
                f.write(f"## {tit}\n" + "".join(f"- {t}\n  - {q}\n" for t, q in R[k]) + "\n")
        f.write("## Bien\n" + "".join(f"- {t}\n" for t in R["ok"]))
    print(f"\n{len(R['ok'])} OK, {len(R['aviso'])} avisos, {len(R['falla'])} fallas.  Reporte: {os.path.basename(base)}.revision.md")
    if a.exportar and info:
        if R["falla"] and not a.forzar:
            print("No exporto: corrige las FALLAS primero (o usa --forzar).")
        else:
            exportar(a.video, a.exportar, info)
    sys.exit(1 if R["falla"] else 0)


if __name__ == "__main__":
    main()
