# Subtítulo repartido en pantalla

Úsala para subtitular por código un video con el texto repartido en distintas partes de la pantalla: cada frase de la voz se arma palabra por palabra como un bloque apretado de palabras de tamaños mezclados, compuesto a mano o en automático, y cae en el hueco que deja la toma (cielo, piedra, sombra); desde palabras.json, en 16:9, 9:16 o 1:1.

## Así se ve

El mismo ejemplo en horizontal (16:9) y en vertical (9:16): «Entre dos, la pared mide la mitad».

<img src="../../docs/galeria/ligera/subtitulo-repartido-en-pantalla-formatos.webp" width="760" alt="subtitulo-repartido-en-pantalla en movimiento, 16:9 y 9:16">

▶ [Verlo con sonido](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/subtitulo-repartido-en-pantalla.mp4)

## Cuadro por cuadro

![Los mismos momentos en 16:9 y 9:16](formatos.jpg)

## Con qué embona

![Piezas de apoyo con esta misma piel, en 16:9 y 9:16](embona.jpg)

## Úsala

- **Instalarla en Claude:** descarga las partes ([1](../../dist/subtitulo-repartido-en-pantalla.skill.part00) · [2](../../dist/subtitulo-repartido-en-pantalla.skill.part01) · [3](../../dist/subtitulo-repartido-en-pantalla.skill.part02)) y júntalas: `cat subtitulo-repartido-en-pantalla.skill.part* > subtitulo-repartido-en-pantalla.skill`.
- **Guía completa:** [`SKILL.md`](SKILL.md).
- **Ejemplo editable:** [`examples/subtitulo_repartido/edl_169.json`](../../examples/subtitulo_repartido/edl_169.json) (16:9) · [`examples/subtitulo_repartido/edl_916.json`](../../examples/subtitulo_repartido/edl_916.json) (9:16)
- **Necesita:** Python (OpenCV, Pillow, NumPy) y ffmpeg; trae ejemplo reproducible y verificador.

[← Todas las skills](../../README.md)
