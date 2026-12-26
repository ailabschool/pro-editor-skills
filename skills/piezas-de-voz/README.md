# Piezas de voz

Úsala cuando en un video editado por código con Pro Editor la frase importe más que la imagen: cita con autor, pregunta que se contesta después, lista en la que cada punto corta a su toma, definición de diccionario o separador de capítulo. El texto va chico y con aire encima de la toma, que sale de foco para cederle el cuadro, con la letra, el color y el movimiento de cualquiera de las skills de estilo, en 16:9, 9:16, 1:1 y 4:5.

## Así se ve

El mismo ejemplo en horizontal (16:9) y en vertical (9:16): «La frase manda y la imagen le cede».

<img src="../../docs/galeria/ligera/piezas-de-voz-formatos.webp" width="760" alt="piezas-de-voz en movimiento, 16:9 y 9:16">

▶ [Verlo con sonido](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/piezas-de-voz.mp4)

## Cuadro por cuadro

![Los mismos momentos en 16:9 y 9:16](formatos.jpg)

## Úsala

- **Instalarla en Claude:** descarga las partes ([1](../../dist/piezas-de-voz.skill.part00) · [2](../../dist/piezas-de-voz.skill.part01) · [3](../../dist/piezas-de-voz.skill.part02)) y júntalas: `cat piezas-de-voz.skill.part* > piezas-de-voz.skill`.
- **Guía completa:** [`SKILL.md`](SKILL.md).
- **Ejemplo editable:** [`examples/piezas_voz/edl_169.json`](../../examples/piezas_voz/edl_169.json) (16:9) · [`examples/piezas_voz/edl_916.json`](../../examples/piezas_voz/edl_916.json) (9:16)
- **Necesita:** Python (OpenCV, Pillow, NumPy) y ffmpeg; trae ejemplo reproducible y verificador.

[← Todas las skills](../../README.md)
