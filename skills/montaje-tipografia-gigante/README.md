# Montaje cinematográfico con tipografía gigante

Úsala para editar por código un montaje cinematográfico rápido en tungsteno con palabras rojas gigantes que llenan el cuadro una por golpe, detalles macro (ojo con reflejo, manos, pantallas de editor), destellos quemados de 1 cuadro, negativos y barridos; en 16:9 o 9:16.

## Así se ve

El mismo ejemplo en horizontal (16:9) y en vertical (9:16): «Solo van a oír la que sí salió».

<img src="../../docs/galeria/ligera/montaje-tipografia-gigante-formatos.webp" width="760" alt="montaje-tipografia-gigante en movimiento, 16:9 y 9:16">

▶ [Verlo con sonido](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/montaje-tipografia-gigante.mp4)

## Cuadro por cuadro

![Los mismos momentos en 16:9 y 9:16](formatos.jpg)

## Con qué embona

![Piezas de apoyo con esta misma piel, en 16:9 y 9:16](embona.jpg)

## Úsala

- **Instalarla en Claude:** descarga las partes ([1](../../dist/montaje-tipografia-gigante.skill.part00) · [2](../../dist/montaje-tipografia-gigante.skill.part01) · [3](../../dist/montaje-tipografia-gigante.skill.part02)) y júntalas: `cat montaje-tipografia-gigante.skill.part* > montaje-tipografia-gigante.skill`.
- **Guía completa:** [`SKILL.md`](SKILL.md).
- **Ejemplo editable:** [`examples/tipografia_gigante/edl_169.json`](../../examples/tipografia_gigante/edl_169.json) (16:9) · [`examples/tipografia_gigante/edl_916.json`](../../examples/tipografia_gigante/edl_916.json) (9:16)
- **Necesita:** Python (OpenCV, Pillow, NumPy) y ffmpeg; trae ejemplo reproducible y verificador.

[← Todas las skills](../../README.md)
