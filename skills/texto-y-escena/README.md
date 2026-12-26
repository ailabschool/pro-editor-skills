# Texto que convive con la escena

Úsala cuando el texto de un video editado por código con Pro Editor tenga que convivir con la imagen y no solo ir encima: palabra detrás de la persona o del horizonte, letra hueca donde la cruza, frase que gira alrededor de la cabeza, palabra que no se deja leer hasta que se resuelve, lista que se junta entre cortes, tachado a pluma, palabra rellena de video, letras de recorte, fichas con icono, remate en cursiva o cielo liso para escribir; en 16:9 o 9:16.

## Así se ve

El mismo ejemplo en horizontal (16:9) y en vertical (9:16): «La palabra más difícil tiene seis letras».

<img src="../../docs/galeria/ligera/texto-y-escena-formatos.webp" width="760" alt="texto-y-escena en movimiento, 16:9 y 9:16">

▶ [Verlo con sonido](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/texto-y-escena.mp4)

## Cuadro por cuadro

![Los mismos momentos en 16:9 y 9:16](formatos.jpg)

## Úsala

- **Instalarla en Claude:** descarga las partes ([1](../../dist/texto-y-escena.skill.part00) · [2](../../dist/texto-y-escena.skill.part01) · [3](../../dist/texto-y-escena.skill.part02)) y júntalas: `cat texto-y-escena.skill.part* > texto-y-escena.skill`.
- **Guía completa:** [`SKILL.md`](SKILL.md).
- **Ejemplo editable:** [`examples/texto_escena/edl_169.json`](../../examples/texto_escena/edl_169.json) (16:9) · [`examples/texto_escena/edl_916.json`](../../examples/texto_escena/edl_916.json) (9:16)
- **Necesita:** Python (OpenCV, Pillow, NumPy y, solo para recortar personas a color, MediaPipe) y ffmpeg; trae ejemplo reproducible y verificador.

[← Todas las skills](../../README.md)
