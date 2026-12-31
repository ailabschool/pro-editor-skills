# Interrupción: aviso y cargos

Úsala para romper por código el tono de un video serio con una interrupción: la señal se cae, entran barras de color y un aviso institucional por tarjetas que presenta a otra voz, o una lista de cargos que rueda como créditos junto a un retrato fijo; en 9:16 o 16:9, sin destellos peligrosos.

## Así se ve

El mismo ejemplo en horizontal (16:9) y en vertical (9:16).

<img src="../../docs/galeria/ligera/interrupcion-aviso-y-cargos-formatos.webp" width="760" alt="interrupcion-aviso-y-cargos en movimiento, 16:9 y 9:16">

## Cuadro por cuadro

![Los mismos momentos en 16:9 y 9:16](formatos.jpg)

## Úsala

- **Instalarla en Claude:** viene dentro del paquete `retrato-de-personaje`, con toda la familia. Descarga las partes ([1](../../dist/retrato-de-personaje.skill.part00) · [2](../../dist/retrato-de-personaje.skill.part01) · [3](../../dist/retrato-de-personaje.skill.part02)) y júntalas: `cat retrato-de-personaje.skill.part* > retrato-de-personaje.skill`.
- **Guía completa:** [`SKILL.md`](SKILL.md).
- **Ejemplo editable:** [`edl_169.json`](../../examples/personajes_retrato/edl_169.json) (16:9) · [`edl_916.json`](../../examples/personajes_retrato/edl_916.json) (9:16)
- **Necesita:** Python (OpenCV, Pillow, NumPy) y ffmpeg; trae ejemplo reproducible y verificador.

[← Todas las skills](../../README.md) · [Personajes de cine](../../docs/personajes-de-cine/README.md)
