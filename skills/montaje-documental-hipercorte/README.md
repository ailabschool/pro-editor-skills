# Montaje documental de hipercorte

Úsala para editar por código un video con montaje de documental de hipercorte (archivo y stock en cortes de medio segundo, subtítulo mínimo palabra por palabra, destellos y negativos de 1 cuadro, retícula de losetas, campo 3D de fórmulas, collages, giros, match cuts, pantalla virtual 3D, HUD, cierre de marca), en 16:9 o 9:16, de guion o voz a MP4.

## Así se ve

El mismo ejemplo en horizontal (16:9) y en vertical (9:16): «El telescopio que casi no abre, en 24 segundos».

<img src="../../docs/galeria/ligera/montaje-documental-hipercorte-formatos.webp" width="760" alt="montaje-documental-hipercorte en movimiento, 16:9 y 9:16">

▶ [Verlo con sonido](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/montaje-documental-hipercorte.mp4)

## Cuadro por cuadro

![Los mismos momentos en 16:9 y 9:16](formatos.jpg)

## Con qué embona

![Piezas de apoyo con esta misma piel, en 16:9 y 9:16](embona.jpg)

## Úsala

- **Instalarla en Claude:** descarga las partes ([1](../../dist/montaje-documental-hipercorte.skill.part00) · [2](../../dist/montaje-documental-hipercorte.skill.part01) · [3](../../dist/montaje-documental-hipercorte.skill.part02) · [4](../../dist/montaje-documental-hipercorte.skill.part03) · [5](../../dist/montaje-documental-hipercorte.skill.part04) · [6](../../dist/montaje-documental-hipercorte.skill.part05) · [7](../../dist/montaje-documental-hipercorte.skill.part06)) y júntalas: `cat montaje-documental-hipercorte.skill.part* > montaje-documental-hipercorte.skill`.
- **Guía completa:** [`SKILL.md`](SKILL.md).
- **Ejemplo editable:** [`examples/demo-hipercorte/edl.json`](../../examples/demo-hipercorte/edl.json) (16:9) · [`examples/demo-hipercorte/edl_916.json`](../../examples/demo-hipercorte/edl_916.json) (9:16)
- **Necesita:** Python (OpenCV, Pillow, NumPy) y ffmpeg; trae ejemplo reproducible y verificador.

[← Todas las skills](../../README.md)
