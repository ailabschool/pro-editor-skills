# Piezas de unión

Úsala para unir partes distintas de un video editado por código con Pro Editor como en un documental: rótulo de lugar o de nombre sin placa, dato en la esquina de una toma que sigue corriendo, puente que lleva de un plano a otro con una palabra (disolvencia, luz, negro, círculo, ventanas, barras, papel rasgado o tinta), tarjeta con tu foto o clip y su pie, y cierre con la última frase; con la letra, el color y el movimiento de cualquiera de las skills de estilo, en 16:9, 9:16, 1:1 y 4:5.

## Así se ve

El mismo ejemplo en horizontal (16:9) y en vertical (9:16): «Una palabra lleva de un plano a otro».

<img src="../../docs/galeria/ligera/piezas-de-union-formatos.webp" width="760" alt="piezas-de-union en movimiento, 16:9 y 9:16">

▶ [Verlo con sonido](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/piezas-de-union.mp4)

## Cuadro por cuadro

![Los mismos momentos en 16:9 y 9:16](formatos.jpg)

## Úsala

- **Instalarla en Claude:** descarga las partes ([1](../../dist/piezas-de-union.skill.part00) · [2](../../dist/piezas-de-union.skill.part01) · [3](../../dist/piezas-de-union.skill.part02)) y júntalas: `cat piezas-de-union.skill.part* > piezas-de-union.skill`.
- **Guía completa:** [`SKILL.md`](SKILL.md).
- **Ejemplo editable:** [`examples/piezas_union/edl_169.json`](../../examples/piezas_union/edl_169.json) (16:9) · [`examples/piezas_union/edl_916.json`](../../examples/piezas_union/edl_916.json) (9:16)
- **Necesita:** Python (OpenCV, Pillow, NumPy) y ffmpeg; trae ejemplo reproducible y verificador.

[← Todas las skills](../../README.md)
