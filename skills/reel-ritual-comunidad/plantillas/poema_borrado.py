#!/usr/bin/env python3
"""Poema de borrado posicional (pieza de texto de la serie): cada línea conserva letras de la línea base
EN SU MISMA COLUMNA y borra el resto; los huecos dejan leer frases nuevas.

Uso:
  python3 poema_borrado.py poema.json salida.png [--video salida.mp4 --dur 8 --musica pista.wav]

poema.json:
{"base": "no tienes que tenerlo todo claro para empezar a caminar",
 "lineas": ["no tienes que       claro          caminar",   ← se buscan sus letras EN ORDEN dentro de la base
            "   tienes      todo           empezar",
            "e m p e z a r"],                               ← letras sueltas: se deletrea el remate
 "firma": "—@tucuenta", "lienzo": [1080, 1350], "fondo": "#FBFAF7", "tinta": "#1A1A1A",
 "fuente": "CormorantGaramond.ttf", "tam": 0.036}
Cada grupo de letras sin espacios se busca entero en la base (de izquierda a derecha); las letras sueltas
se buscan una a una. Cada carácter se dibuja en la x exacta que tenía en la base.
El lienzo por defecto es 4:5 (1080×1350); con --video se centra en 1080×1920 sobre el mismo fondo
(o en 1920×1080 con --formato 16:9: la lámina entra completa, sin recortar).
"""
import argparse, json, os, subprocess, tempfile
from PIL import Image, ImageDraw, ImageFont

AQUI = os.path.dirname(os.path.abspath(__file__))
FUENTES = os.path.join(AQUI, "..", "assets", "fuentes")


def posiciones(base, linea):
    """Índices de la base que forman la línea. Cada grupo sin espacios de más de una letra se busca
    entero (palabra o trozo contiguo); las letras sueltas se buscan una a una. Siempre de izquierda a derecha."""
    idx, j = [], 0
    toks = linea.split()
    sueltas = sum(1 for t in toks if len(t) == 1)
    vistas = 0
    for tok in toks:
        if len(tok) == 1 and sueltas > 2:  # deletreo: reparte las letras a lo ancho de la línea
            meta = int(len(base) * (vistas + 0.5) / sueltas)
            vistas += 1
            k = next((q for q in range(max(j, meta), len(base)) if base[q].lower() == tok.lower()), -1)
            if k < 0:
                k = next((q for q in range(j, len(base)) if base[q].lower() == tok.lower()), -1)
            if k < 0:
                raise SystemExit(f"La línea «{linea}» no cabe dentro de la base (falta «{tok}»).")
            idx.append(k); j = k + 1
            continue
        if len(tok) > 1:
            k = base.lower().find(tok.lower(), j)
            if k < 0:
                raise SystemExit(f"La línea «{linea}» no cabe dentro de la base (falta «{tok}» después de la columna {j}).")
            idx += list(range(k, k + len(tok))); j = k + len(tok)
        else:
            while j < len(base) and base[j].lower() != tok.lower():
                j += 1
            if j >= len(base):
                raise SystemExit(f"La línea «{linea}» no cabe dentro de la base (falta «{tok}»).")
            idx.append(j); j += 1
    return idx


def render(p):
    W, H = p.get("lienzo", [1080, 1350])
    im = Image.new("RGB", (W, H), p.get("fondo", "#FBFAF7"))
    d = ImageDraw.Draw(im)
    nombre = p.get("fuente", "CormorantGaramond.ttf")
    ruta = os.path.join(FUENTES, nombre) if os.path.exists(os.path.join(FUENTES, nombre)) else nombre
    base = p["base"]
    margen = p.get("margen", 0.065) * W
    tam = p.get("tam", 0.036) * H
    f = ImageFont.truetype(ruta, int(tam))
    while d.textlength(base, font=f) > W - 2 * margen:  # la base debe caber en una línea
        tam *= 0.96; f = ImageFont.truetype(ruta, int(tam))
    inter = tam * p.get("interlineado", 1.75)
    n = 1 + len(p["lineas"])
    y = (H - inter * n) / 2
    tinta = p.get("tinta", "#1A1A1A")
    d.text((margen, y), base, font=f, fill=tinta)
    for ln in p["lineas"]:
        y += inter
        for i in posiciones(base, ln):
            d.text((margen + d.textlength(base[:i], font=f), y), base[i], font=f, fill=tinta)
    if p.get("firma"):
        ff = ImageFont.truetype(ruta, int(tam * 0.6))
        w = d.textlength(p["firma"], font=ff)
        d.text((W - margen - w, H - tam * 1.6), p["firma"], font=ff, fill=tinta)
    return im


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("poema"); ap.add_argument("salida")
    ap.add_argument("--video", default=""); ap.add_argument("--dur", type=float, default=8.0)
    ap.add_argument("--musica", default="")
    ap.add_argument("--formato", default="9:16", help="lienzo del video: 9:16 (por defecto) | 16:9 | 1:1 | 4:5")
    a = ap.parse_args()
    VW, VH = {"9:16": (1080, 1920), "16:9": (1920, 1080), "1:1": (1080, 1080), "4:5": (1080, 1350)}[a.formato]
    p = json.load(open(a.poema))
    im = render(p)
    im.save(a.salida)
    if a.video:
        lienzo = Image.new("RGB", (VW, VH), p.get("fondo", "#FBFAF7"))
        s = min(VW / im.width, VH / im.height)   # la lámina entra completa
        im2 = im.resize((int(im.width * s), int(im.height * s)))
        lienzo.paste(im2, ((VW - im2.width) // 2, (VH - im2.height) // 2))
        tmp = tempfile.mkdtemp(); png = os.path.join(tmp, "p.png"); lienzo.save(png)
        if a.musica:
            aud = ["-i", a.musica]; af = ["-af", "loudnorm=I=-14:TP=-1:LRA=11,aresample=48000", "-c:a", "aac", "-b:a", "192k"]
        else:
            aud = ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo"]; af = ["-c:a", "aac", "-b:a", "192k"]
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-framerate", "30", "-i", png] + aud +
                       ["-t", str(a.dur), "-map", "0:v", "-map", "1:a", "-vf", "format=yuv420p", "-c:v", "libx264",
                        "-preset", "veryfast", "-crf", "20", "-tune", "stillimage"] + af +
                       ["-shortest", "-map_metadata", "-1", "-map_chapters", "-1", "-fflags", "+bitexact",
                        "-flags:v", "+bitexact", "-flags:a", "+bitexact", "-movflags", "+faststart", a.video], check=True)
    print(a.salida)


if __name__ == "__main__":
    main()
