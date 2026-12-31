# Lista de cargos que rueda

Úsala para que una lista larga ruede por código como créditos junto al retrato fijo de un personaje: acusaciones, defectos, pretextos o virtudes, en broma y en serio, con el último renglón quieto al centro en color de acento para que cambie el sentido; en 9:16 o 16:9.

## Así se ve

El mismo ejemplo en horizontal (16:9) y en vertical (9:16).

<img src="../../docs/galeria/ligera/lista-de-cargos-que-rueda-formatos.webp" width="760" alt="lista-de-cargos-que-rueda en movimiento, 16:9 y 9:16">

## Cuadro por cuadro

![Los mismos momentos en 16:9 y 9:16](formatos.jpg)

## Úsala

- **Instalarla en Claude:** viene dentro del paquete `retrato-de-personaje`, con toda la familia. Descarga las partes ([1](../../dist/retrato-de-personaje.skill.part00) · [2](../../dist/retrato-de-personaje.skill.part01) · [3](../../dist/retrato-de-personaje.skill.part02) · [4](../../dist/retrato-de-personaje.skill.part03)) y júntalas: `cat retrato-de-personaje.skill.part* > retrato-de-personaje.skill`.
- **Guía completa:** [`SKILL.md`](SKILL.md).
- **Ejemplo editable:** [`edl_169.json`](../../examples/personajes_retrato/edl_169.json) (16:9) · [`edl_916.json`](../../examples/personajes_retrato/edl_916.json) (9:16)
- **Necesita:** Python (OpenCV, Pillow, NumPy) y ffmpeg; trae ejemplo reproducible y verificador.

[← Todas las skills](../../README.md) · [Personajes de cine](../../docs/personajes-de-cine/README.md)
