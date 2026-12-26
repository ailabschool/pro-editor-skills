# Subtítulo con palabra que cambia de tipografía

Úsala para subtitular por código con el texto repartido en pantalla y, además, una palabra clave que cambia de tipografía cada 2 cuadros (sans, serif finísima, píxel, símbolos, serif blanda, manuscrita gruesa) mientras el resto queda quieto, y que se calma cuando la historia lo pide; desde palabras.json, en 16:9, 9:16 o 1:1.

## Así se ve

El mismo ejemplo en horizontal (16:9) y en vertical (9:16): «Hay un ruido que te calla la cabeza».

<img src="../../docs/galeria/ligera/subtitulo-palabra-cambia-tipografia-formatos.webp" width="760" alt="subtitulo-palabra-cambia-tipografia en movimiento, 16:9 y 9:16">

▶ [Verlo con sonido](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/subtitulo-palabra-cambia-tipografia.mp4)

## Cuadro por cuadro

![Los mismos momentos en 16:9 y 9:16](formatos.jpg)

## Con qué embona

![Piezas de apoyo con esta misma piel, en 16:9 y 9:16](embona.jpg)

## Úsala

- **Instalarla en Claude:** descarga las partes ([1](../../dist/subtitulo-palabra-cambia-tipografia.skill.part00) · [2](../../dist/subtitulo-palabra-cambia-tipografia.skill.part01) · [3](../../dist/subtitulo-palabra-cambia-tipografia.skill.part02)) y júntalas: `cat subtitulo-palabra-cambia-tipografia.skill.part* > subtitulo-palabra-cambia-tipografia.skill`.
- **Guía completa:** [`SKILL.md`](SKILL.md).
- **Ejemplo editable:** [`examples/subtitulo_repartido/edl_ciclo_169.json`](../../examples/subtitulo_repartido/edl_ciclo_169.json) (16:9) · [`examples/subtitulo_repartido/edl_ciclo_916.json`](../../examples/subtitulo_repartido/edl_ciclo_916.json) (9:16)
- **Necesita:** Python (OpenCV, Pillow, NumPy) y ffmpeg; trae ejemplo reproducible y verificador.

[← Todas las skills](../../README.md)
