#!/usr/bin/env python3
"""Pone la 'firma de serie' sobre un clip grabado (tarjetita en el estudio, vela y cuaderno, POV de clase especial).

Uso:
  python3 titulo_serie.py clip.mp4 salida.mp4 --linea1 "Señales del" --linea2 "universo" \
      [--numero 14] [--usuario "@tucuenta"] [--evento "Taller de flores\n&\nPilates"] [--y 0.45] \
      [--dur 6] [--musica pista.wav] [--sin-audio-original] [--formato 9:16|16:9]

- Recorta a 1080×1920 (cubrir), 30 fps; con --formato 16:9, a 1920×1080 (las letras miden lo mismo que en vertical).
- Título en dos niveles (sans ligera + serif itálica 1.6× más grande), blanco con sombra suave, a ~45 % de alto.
- Numeración pequeña arriba («N.º 014») y usuario abajo (~87 % de alto). Todo fijo desde el cuadro 0, sin animación
  (así lo hacen las piezas de comunidad: se reconoce la serie al instante).
- Mezcla a −14 LUFS / −1 dBTP y entrega sin metadatos.
"""
import argparse, os, subprocess, tempfile
from PIL import Image, ImageDraw, ImageFilter, ImageFont

AQUI = os.path.dirname(os.path.abspath(__file__))
FUENTES = os.path.join(AQUI, "..", "assets", "fuentes")


def F(nombre, px):
    for c in (os.path.join(FUENTES, nombre), f"/usr/share/fonts/truetype/google-fonts/{nombre}", nombre):
        if os.path.exists(c):
            return ImageFont.truetype(c, int(px))
    raise SystemExit(f"No encuentro la fuente {nombre}")


def capa(a, W=1080, H=1920):
    U = H if H > W else min(W, H) * 16 / 9   # tamaños de letra: alto en vertical; lado corto x 16/9 en apaisado
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    txt = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(txt)
    def centro(t, f, y):
        w = d.textlength(t, font=f)
        d.text(((W - w) / 2, y), t, font=f, fill=255)
    y = a.y * H
    if a.linea1:
        f1 = F(a.fuente1, 0.032 * U)
        centro(a.linea1, f1, y); y += 0.036 * U
    if a.linea2:
        f2 = F(a.fuente2, 0.054 * U)
        centro(a.linea2, f2, y - 0.006 * U)
    if a.evento:
        fe = F(a.fuente1, 0.017 * U)
        yy = a.y_evento * H
        for ln in a.evento.replace("\\n", "\n").split("\n"):
            centro(ln, fe, yy); yy += 0.02 * U
    if a.numero:
        fn = F(a.fuente1, 0.016 * U)
        centro(" ".join(f"N.º {int(a.numero):03d}"), fn, 0.06 * H)
    if a.usuario:
        fu = F(a.fuente1, 0.024 * U)
        centro(a.usuario, fu, 0.865 * H)
    sombra = txt.filter(ImageFilter.GaussianBlur(10)).point(lambda v: int(v * 0.35))
    im.paste((0, 0, 0, 255), (0, 0), sombra)
    blanco = Image.new("RGBA", (W, H), (255, 255, 255, 255))
    im = Image.composite(blanco, im, txt.point(lambda v: int(v * 0.95)))
    return im


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("clip"); ap.add_argument("salida")
    ap.add_argument("--linea1", default=""); ap.add_argument("--linea2", default="")
    ap.add_argument("--fuente1", default="Poppins-Light.ttf"); ap.add_argument("--fuente2", default="CormorantGaramond.ttf")
    ap.add_argument("--numero", default=""); ap.add_argument("--usuario", default="")
    ap.add_argument("--evento", default=""); ap.add_argument("--y_evento", type=float, default=0.49)
    ap.add_argument("--y", type=float, default=None, help="altura del título (0.44 en vertical, 0.38 en horizontal)")
    ap.add_argument("--formato", default="9:16", help="9:16 (por defecto) | 16:9 | 1:1 | 4:5 | ANCHOxALTO")
    ap.add_argument("--solo-png", default="", help="guarda solo la capa de títulos en este PNG y termina (para revisar)")
    ap.add_argument("--dur", type=float, default=0)
    ap.add_argument("--musica", default=""); ap.add_argument("--sin-audio-original", action="store_true")
    a = ap.parse_args()
    FORMATOS = {"9:16": (1080, 1920), "16:9": (1920, 1080), "1:1": (1080, 1080), "4:5": (1080, 1350)}
    W, H = FORMATOS.get(a.formato) or tuple(int(v) for v in a.formato.lower().split("x"))
    if a.y is None:
        a.y = 0.44 if H > W else 0.38
    if H <= W and a.y_evento == 0.49:  # en apaisado el evento baja para no pisar el título
        a.y_evento = 0.60
    if a.solo_png:
        capa(a, W, H).save(a.solo_png); print(a.solo_png); return
    tmp = tempfile.mkdtemp()
    png = os.path.join(tmp, "titulo.png")
    capa(a, W, H).save(png)
    t = ["-t", str(a.dur)] if a.dur else []
    entradas = ["-i", a.clip, "-i", png]
    vf = f"[0:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps=30,format=rgba[b];[b][1:v]overlay=0:0,format=yuv420p[v]"
    if a.musica:
        entradas += ["-i", a.musica]
        if a.sin_audio_original:
            af = "[2:a]loudnorm=I=-14:TP=-1:LRA=11,aresample=48000[a]"
        else:
            af = "[0:a]volume=0.5[o];[2:a]volume=0.8[m];[o][m]amix=inputs=2:duration=first,loudnorm=I=-14:TP=-1:LRA=11,aresample=48000[a]"
    else:
        af = "[0:a]loudnorm=I=-14:TP=-1:LRA=11,aresample=48000[a]"
    cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error"] + entradas + t + [
        "-filter_complex", vf + ";" + af, "-map", "[v]", "-map", "[a]", "-shortest",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart",
        "-map_metadata", "-1", "-map_chapters", "-1", "-fflags", "+bitexact", "-flags:v", "+bitexact", "-flags:a", "+bitexact",
        a.salida]
    subprocess.run(cmd, check=True)
    print(a.salida)


if __name__ == "__main__":
    main()
