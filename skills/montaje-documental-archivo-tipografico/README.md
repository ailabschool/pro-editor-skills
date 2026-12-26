# Montaje «documental de archivo tipográfico»

Úsala para editar por código un mini-documental que mezcla foto y película de archivo con macros modernos: virado por plano (oro, rojo, menta, sepia, crema), una palabra por golpe de voz en tipografías mezcladas, palabra gigante detrás de la persona recortada, foto fija separada en capas, número que se completa y frase cursiva sobre crema; en 16:9 o 9:16.

## Así se ve

El mismo ejemplo en horizontal (16:9) y en vertical (9:16).

<img src="../../docs/galeria/ligera/montaje-documental-archivo-tipografico-formatos.webp" width="760" alt="montaje-documental-archivo-tipografico en movimiento, 16:9 y 9:16">

▶ [Verlo con sonido](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/montaje-documental-archivo-tipografico.mp4)

## Cuadro por cuadro

![Los mismos momentos en 16:9 y 9:16](formatos.jpg)

## Con qué embona

![Piezas de apoyo con esta misma piel, en 16:9 y 9:16](embona.jpg)

## Úsala

- **Instalarla en Claude:** descarga las partes ([1](../../dist/montaje-documental-archivo-tipografico.skill.part00) · [2](../../dist/montaje-documental-archivo-tipografico.skill.part01) · [3](../../dist/montaje-documental-archivo-tipografico.skill.part02) · [4](../../dist/montaje-documental-archivo-tipografico.skill.part03)) y júntalas: `cat montaje-documental-archivo-tipografico.skill.part* > montaje-documental-archivo-tipografico.skill`.
- **Guía completa:** [`SKILL.md`](SKILL.md).
- **Ejemplo editable:** [`examples/archivo_tipografico/edl.json`](../../examples/archivo_tipografico/edl.json) (16:9) · [`examples/archivo_tipografico/edl_916.json`](../../examples/archivo_tipografico/edl_916.json) (9:16)
- **Necesita:** Python (OpenCV, Pillow, NumPy; MediaPipe solo para recortar material nuevo) y ffmpeg; trae ejemplo reproducible y verificador.

[← Todas las skills](../../README.md)
