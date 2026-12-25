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


def alto_de(f, t):
    """(arriba, abajo) de la tinta de un renglón respecto a la y con que se dibuja."""
    b = f.getbbox(t); return b[1], b[3]


def disponer(a, W=1080, H=1920):
    """Calcula dónde va cada renglón y devuelve [(nombre, texto, fuente, y, arriba, abajo)]. El evento arranca debajo del
    título, medido con la altura real de sus letras; --y_evento lo fija a mano. Si algo se encima, se detiene y lo dice."""
    U = H if H > W else min(W, H) * 16 / 9
    R = []
    def pon(n, t, f, y):
        x0, x1 = alto_de(f, t); R.append((n, t, f, y, y + x0, y + x1)); return y + x1
    y = a.y * H; fin = y
    if a.linea1:
        fin = pon("linea1", a.linea1, F(a.fuente1, 0.032 * U), y); y += 0.036 * U
    if a.linea2:
        f2 = F(a.fuente2, 0.054 * U); y2 = y - 0.006 * U
        if a.linea1:      # si la primera línea tiene j, g o y, la segunda baja lo justo para no tocarla
            y2 = max(y2, fin + 0.004 * U - alto_de(f2, a.linea2)[0])
        fin = max(fin, pon("linea2", a.linea2, f2, y2))
    if a.evento:
        fe = F(a.fuente1, 0.017 * U); ls = a.evento.replace("\\n", "\n").split("\n")
        yy = a.y_evento * H if a.y_evento is not None else fin + 0.022 * U - alto_de(fe, ls[0])[0]
        for i, ln in enumerate(ls):
            pon(f"evento {i+1}", ln, fe, yy); yy += 0.024 * U
    if a.numero:
        pon("numero", " ".join(f"N.º {int(a.numero):03d}"), F(a.fuente1, 0.016 * U), 0.06 * H)
    if a.usuario:
        pon("usuario", a.usuario, F(a.fuente1, 0.024 * U), 0.865 * H)
    return R


def revisar(R, W, H):
    """Problemas de la composición: renglones encimados, fuera del cuadro o más anchos que él."""
    P = []; O = sorted(R, key=lambda r: r[4])
    for p, q in zip(O, O[1:]):
        if q[4] < p[5] + 0.002 * H:
            P.append(f"«{q[1]}» ({q[0]}) se encima con «{p[1]}» ({p[0]})")
    for n, t, f, y, y0, y1 in R:
        if y0 < 0 or y1 > H: P.append(f"«{t}» se sale del cuadro")
        if f.getlength(t) > 0.94 * W: P.append(f"«{t}» es más ancho que el cuadro: pártelo en dos renglones")
    return P


def capa(a, W=1080, H=1920):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    txt = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(txt)
    R = disponer(a, W, H); mal = revisar(R, W, H)
    if mal:
        raise SystemExit("No lo renderizo así:\n - " + "\n - ".join(mal) + "\nQuita --y_evento para que se acomode solo, o cambia --y.")
    for _, t, f, y, _, _ in R:
        d.text(((W - d.textlength(t, font=f)) / 2, y), t, font=f, fill=255)
    sombra = txt.filter(ImageFilter.GaussianBlur(10)).point(lambda v: int(v * 0.35))
    im.paste((0, 0, 0, 255), (0, 0), sombra)
    blanco = Image.new("RGBA", (W, H), (255, 255, 255, 255))
    im = Image.composite(blanco, im, txt.point(lambda v: int(v * 0.95)))
    return im


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("clip", nargs="?"); ap.add_argument("salida", nargs="?")
    ap.add_argument("--linea1", default=""); ap.add_argument("--linea2", default="")
    ap.add_argument("--fuente1", default="Poppins-Light.ttf"); ap.add_argument("--fuente2", default="CormorantGaramond.ttf")
    ap.add_argument("--numero", default=""); ap.add_argument("--usuario", default="")
    ap.add_argument("--evento", default=""); ap.add_argument("--y_evento", type=float, default=None, help="altura fija del evento (0 a 1); por defecto va justo debajo del título")
    ap.add_argument("--y", type=float, default=None, help="altura del título (0.44 en vertical, 0.38 en horizontal)")
    ap.add_argument("--formato", default="9:16", help="9:16 (por defecto) | 16:9 | 1:1 | 4:5 | ANCHOxALTO")
    ap.add_argument("--solo-png", default="", help="guarda solo la capa de títulos en este PNG y termina (para revisar)")
    ap.add_argument("--probar", action="store_true", help="revisa la composición en 5 formatos sin renderizar")
    ap.add_argument("--dur", type=float, default=0)
    ap.add_argument("--musica", default=""); ap.add_argument("--sin-audio-original", action="store_true")
    a = ap.parse_args()
    if not a.probar and not (a.clip and a.salida):
        ap.error("faltan clip y salida")
    FORMATOS = {"9:16": (1080, 1920), "16:9": (1920, 1080), "1:1": (1080, 1080), "4:5": (1080, 1350)}
    W, H = FORMATOS.get(a.formato) or tuple(int(v) for v in a.formato.lower().split("x"))
    if a.y is None:
        a.y = 0.44 if H > W else 0.38
    if a.probar:      # la misma composición en todos los formatos, con títulos de una y dos líneas
        n = 0
        for w, h in [(1080, 1920), (1920, 1080), (1080, 1080), (1080, 1350), (720, 1280)]:
            for l1, l2 in [(a.linea1 or "Señales del", a.linea2 or "universo"), ("", "gigantes y jóvenes"), ("La tarjeta del", "lunes")]:
                b = argparse.Namespace(**{**vars(a), "linea1": l1, "linea2": l2, "evento": a.evento or "Taller de flores\n&\nPilates", "y": 0.44 if h > w else 0.38, "y_evento": None, "numero": a.numero or "14", "usuario": a.usuario or "@tucuenta"})
                R = disponer(b, w, h); mal = revisar(R, w, h); n += bool(mal)
                sep = min(r[4] for r in R if r[0] == "evento 1") - max(r[5] for r in R if r[0].startswith("linea"))
                print(f"{w}x{h}  «{l1} {l2}»  del título al evento: {sep:.0f} px  {'; '.join(mal) or 'bien'}")
        raise SystemExit(1 if n else 0)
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
