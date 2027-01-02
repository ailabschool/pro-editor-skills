#!/usr/bin/env python3
"""Deja un MP4 sin metadatos, sin volver a comprimir el video.

  python3 kit/sin_metadatos.py final.mp4 listo.mp4          # escribe la copia limpia y la comprueba
  python3 kit/sin_metadatos.py listo.mp4 --revisa           # solo dice si trae rastros; código 1 si los hay

`-map_metadata -1` no basta: quedan la firma de x264 dentro del video, la de Lavc dentro del AAC y la caja `udta`
con el nombre del programa. Aquí se quitan las tres. El audio se vuelve a codificar solo si trae esa firma."""
import argparse, json, os, re, subprocess, sys, tempfile

RASTROS = re.compile(rb"x264 - core|x265 \(build|Lavf\d|Lavc\d|FFmpeg|HandBrake|Adobe|CapCut|DaVinci|iMovie|mdirappl|<x:xmpmeta")
ETIQUETAS_NORMALES = {"major_brand", "minor_version", "compatible_brands", "language", "vendor_id", "handler_name"}

def corre(c): return subprocess.run(c, check=True, capture_output=True)

def probe(p): return json.loads(corre(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", p]).stdout)

def rastros(p):
    """lista de rastros: firmas de programas en los bytes y etiquetas que no son del contenedor"""
    d = open(p, "rb").read(); h = sorted({m.group().decode("latin1") for m in RASTROS.finditer(d)}); j = probe(p)
    for donde, t in [("archivo", j["format"].get("tags", {}))] + [(s["codec_type"], s.get("tags", {})) for s in j["streams"]]:
        h += [f"{donde}: {k}={v}" for k, v in t.items() if k.lower() not in ETIQUETAS_NORMALES]
        h += [f"{donde}: handler_name={t['handler_name']}"] if t.get("handler_name", "").strip() else []
    return h + (["capítulos"] if j.get("chapters") else [])

def vacia_udta(p):
    """cambia cada caja udta por `free` del mismo tamaño y borra su contenido: no mueve ni un byte del video"""
    d = bytearray(open(p, "rb").read()); n = 0
    def cajas(a, z):
        nonlocal n
        while a + 8 <= z:
            s = int.from_bytes(d[a:a + 4], "big"); t = bytes(d[a + 4:a + 8]); h = 8
            if s == 1: s = int.from_bytes(d[a + 8:a + 16], "big"); h = 16
            if s == 0: s = z - a
            if s < h or a + s > z: return
            if t == b"udta": d[a + 4:a + 8] = b"free"; d[a + h:a + s] = bytes(s - h); n += 1
            elif t in (b"moov", b"trak"): cajas(a + h, a + s)
            a += s
    cajas(0, len(d)); open(p, "wb").write(d); return n

def limpia(ent, sal, kbps=256):
    j = probe(ent); v = next(s for s in j["streams"] if s["codec_type"] == "video"); a = next((s for s in j["streams"] if s["codec_type"] == "audio"), None)
    sei = {"h264": "filter_units=remove_types=6", "hevc": "filter_units=remove_types=39-40"}.get(v["codec_name"])
    with tempfile.TemporaryDirectory() as tmp:
        c = ["ffmpeg", "-v", "error", "-y", "-i", ent]; m = ["-map", "0:v:0"]
        if a:
            w = os.path.join(tmp, "a.m4a"); corre(["ffmpeg", "-v", "error", "-y", "-i", ent, "-map", "0:a:0", "-c:a", "aac", "-b:a", f"{kbps}k", "-fflags", "+bitexact", "-flags:a", "+bitexact", "-map_metadata", "-1", w])
            c += ["-i", w]; m += ["-map", "1:a:0"]
        corre(c + m + ["-c", "copy", "-map_metadata", "-1", "-map_chapters", "-1", "-fflags", "+bitexact", "-empty_hdlr_name", "1", "-movflags", "+faststart"] + (["-bsf:v", sei] if sei else []) + [sal])
    vacia_udta(sal); q = probe(sal); n = next(s for s in q["streams"] if s["codec_type"] == "video")
    if v.get("nb_frames") != n.get("nb_frames"): raise SystemExit(f"FALLA: entraron {v.get('nb_frames')} cuadros y salieron {n.get('nb_frames')}")
    corre(["ffmpeg", "-v", "error", "-xerror", "-i", sal, "-f", "null", "-"])            # se puede leer completo
    return rastros(sal)

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("entrada"); p.add_argument("salida", nargs="?"); p.add_argument("--revisa", action="store_true"); p.add_argument("--kbps", type=int, default=256)
    a = p.parse_args()
    if not a.revisa and (not a.salida or os.path.abspath(a.salida) == os.path.abspath(a.entrada)): p.error("da un archivo de salida distinto al de entrada")
    r = rastros(a.entrada) if a.revisa else limpia(a.entrada, a.salida, a.kbps)
    print("\n".join(["Trae rastros:"] + ["  - " + x for x in r]) if r else "Sin metadatos: no queda firma de programa ni etiqueta.")
    sys.exit(1 if r else 0)
