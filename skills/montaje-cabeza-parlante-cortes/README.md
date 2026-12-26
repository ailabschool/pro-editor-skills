# Montaje «cabeza parlante con cortes de apoyo» (video-ensayo)

Úsala para editar por código un video-ensayo de cabeza parlante con cortes de apoyo filmados: una persona a cámara en varios encuadres del mismo rodaje, tomas de 0.25 a 1.4 s que ilustran cada idea, subtítulo de 1–3 palabras que cambia de lugar, una palabra roja, un remate en cursiva y etalonaje que hace que clips de distinto origen parezcan del mismo día; en 16:9, 9:16 o 4:3.

## Así se ve

El mismo ejemplo en horizontal (16:9) y en vertical (9:16): «Lo que saben tus manos y no puedes explicar».

<img src="../../docs/galeria/ligera/montaje-cabeza-parlante-cortes-formatos.webp" width="760" alt="montaje-cabeza-parlante-cortes en movimiento, 16:9 y 9:16">

▶ [Verlo con sonido](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/montaje-cabeza-parlante-cortes.mp4)

## Cuadro por cuadro

![Los mismos momentos en 16:9 y 9:16](formatos.jpg)

## Con qué embona

![Piezas de apoyo con esta misma piel, en 16:9 y 9:16](embona.jpg)

## Úsala

- **Instalarla en Claude:** descarga las partes ([1](../../dist/montaje-cabeza-parlante-cortes.skill.part00) · [2](../../dist/montaje-cabeza-parlante-cortes.skill.part01) · [3](../../dist/montaje-cabeza-parlante-cortes.skill.part02)) y júntalas: `cat montaje-cabeza-parlante-cortes.skill.part* > montaje-cabeza-parlante-cortes.skill`.
- **Guía completa:** [`SKILL.md`](SKILL.md).
- **Ejemplo editable:** [`examples/cabeza_cortes/edl_169.json`](../../examples/cabeza_cortes/edl_169.json) (16:9) · [`examples/cabeza_cortes/edl_916.json`](../../examples/cabeza_cortes/edl_916.json) (9:16)
- **Necesita:** Python (OpenCV, Pillow, NumPy) y ffmpeg; trae ejemplo reproducible y verificador.

[← Todas las skills](../../README.md)
