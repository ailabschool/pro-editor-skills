# Montaje por bloques

Úsala para armar un solo video con partes de varias skills de Pro Editor: pega planos de distintos estilos y piezas de apoyo (datos, voz, unión) aunque tengan otros cuadros por segundo, elige la transición de cada unión midiendo los cuadros que se tocan y avisa antes de renderizar si algo no embona (deslumbra, no se alcanza a leer, demasiados estilos, destellos seguidos); en 16:9, 9:16, 1:1 y 4:5.

## Así se ve

El mismo ejemplo en horizontal (16:9) y en vertical (9:16): «Tres estilos, un solo video».

<img src="../../docs/galeria/ligera/montaje-por-bloques-formatos.webp" width="760" alt="montaje-por-bloques en movimiento, 16:9 y 9:16">

▶ [Verlo con sonido](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/montaje-por-bloques.mp4)

## Cuadro por cuadro

![Los mismos momentos en 16:9 y 9:16](formatos.jpg)

## Úsala

- **Instalarla en Claude:** descarga las partes ([1](../../dist/montaje-por-bloques.skill.part00) · [2](../../dist/montaje-por-bloques.skill.part01) · [3](../../dist/montaje-por-bloques.skill.part02)) y júntalas: `cat montaje-por-bloques.skill.part* > montaje-por-bloques.skill`.
- **Guía completa:** [`SKILL.md`](SKILL.md).
- **Ejemplo editable:** [`examples/montaje_bloques/edl_169.json`](../../examples/montaje_bloques/edl_169.json) (16:9) · [`examples/montaje_bloques/edl_916.json`](../../examples/montaje_bloques/edl_916.json) (9:16)
- **Necesita:** Python (OpenCV, Pillow, NumPy) y ffmpeg; trae ejemplo reproducible y verificador.

[← Todas las skills](../../README.md)
