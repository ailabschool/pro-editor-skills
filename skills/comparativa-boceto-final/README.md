# Comparativa «Boceto vs Video final» (storyboard ↔ plano terminado)

Úsala para editar por código un reel «Boceto vs Video final»: dos tarjetas fijas sobre fondo oscuro (boceto a lápiz generado desde el plano y su versión final animada) que cambian juntas por corte seco, con etiquetas pixel, zoom-out de entrada y versión AI Lab School; en 9:16 (tarjetas verticales) o 16:9 (apaisadas).

## Así se ve

El mismo ejemplo en horizontal (16:9) y en vertical (9:16): «Primero fue un rayón».

<img src="../../docs/galeria/ligera/comparativa-boceto-final-formatos.webp" width="760" alt="comparativa-boceto-final en movimiento, 16:9 y 9:16">

▶ [Verlo con sonido](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/comparativa-boceto-final.mp4)

## Cuadro por cuadro

![Los mismos momentos en 16:9 y 9:16](formatos.jpg)

## Con qué embona

![Piezas de apoyo con esta misma piel, en 16:9 y 9:16](embona.jpg)

## Úsala

- **Instalarla en Claude:** descarga las partes ([1](../../dist/comparativa-boceto-final.skill.part00) · [2](../../dist/comparativa-boceto-final.skill.part01) · [3](../../dist/comparativa-boceto-final.skill.part02)) y júntalas: `cat comparativa-boceto-final.skill.part* > comparativa-boceto-final.skill`.
- **Guía completa:** [`SKILL.md`](SKILL.md).
- **Ejemplo editable:** [`examples/boceto_final/edl_169.json`](../../examples/boceto_final/edl_169.json) (16:9) · [`examples/boceto_final/edl.json`](../../examples/boceto_final/edl.json) (9:16)
- **Necesita:** Python (OpenCV, Pillow, NumPy) y ffmpeg; trae ejemplo reproducible y verificador.

[← Todas las skills](../../README.md)
