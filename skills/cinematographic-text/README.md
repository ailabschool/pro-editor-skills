# Texto cinematográfico (neón) por código

Úsala para poner por código texto cinematográfico tipo neón sobre un video vertical u horizontal (9:16 o 16:9), con golpes de una palabra grande, bloque compuesto (serif cursiva chica + sans grande) que se arma palabra por palabra, frase serif con acentos en negrita cursiva y subtítulo pequeño con resplandor medido.

## Así se ve

El mismo ejemplo en horizontal (16:9) y en vertical (9:16): «La mayor migración animal, cada noche».

<img src="../../docs/galeria/ligera/cinematographic-text-formatos.webp" width="760" alt="cinematographic-text en movimiento, 16:9 y 9:16">

▶ [Verlo con sonido](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/cinematographic-text.mp4)

## Cuadro por cuadro

![Los mismos momentos en 16:9 y 9:16](formatos.jpg)

## Con qué embona

![Piezas de apoyo con esta misma piel, en 16:9 y 9:16](embona.jpg)

## Úsala

- **Instalarla en Claude:** descarga las partes ([1](../../dist/cinematographic-text.skill.part00) · [2](../../dist/cinematographic-text.skill.part01) · [3](../../dist/cinematographic-text.skill.part02) · [4](../../dist/cinematographic-text.skill.part03) · [5](../../dist/cinematographic-text.skill.part04) · [6](../../dist/cinematographic-text.skill.part05)) y júntalas: `cat cinematographic-text.skill.part* > cinematographic-text.skill`.
- **Guía completa:** [`SKILL.md`](SKILL.md).
- **Ejemplo editable:** [`examples/cinematographic_text/edl_169.json`](../../examples/cinematographic_text/edl_169.json) (16:9) · [`examples/cinematographic_text/edl.json`](../../examples/cinematographic_text/edl.json) (9:16)
- **Necesita:** Python (OpenCV, Pillow, NumPy) y ffmpeg; trae ejemplo reproducible y verificador.

[← Todas las skills](../../README.md)
