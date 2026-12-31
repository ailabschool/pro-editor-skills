# La frase rodea la imagen

Úsala para poner por código una frase alrededor de una imagen, un lado por golpe de voz: arriba, derecha girada, abajo e izquierda girada, cada lado ajustado al largo exacto de la imagen, con entrada en color de acento y remate en cursiva, mientras la toma de adentro cambia; en 9:16 o 16:9.

## Así se ve

El mismo ejemplo en horizontal (16:9) y en vertical (9:16).

<img src="../../docs/galeria/ligera/frase-que-rodea-la-imagen-formatos.webp" width="760" alt="frase-que-rodea-la-imagen en movimiento, 16:9 y 9:16">

## Cuadro por cuadro

![Los mismos momentos en 16:9 y 9:16](formatos.jpg)

## Úsala

- **Instalarla en Claude:** viene dentro del paquete `retrato-de-personaje`, con toda la familia. Descarga las partes ([1](../../dist/retrato-de-personaje.skill.part00) · [2](../../dist/retrato-de-personaje.skill.part01) · [3](../../dist/retrato-de-personaje.skill.part02) · [4](../../dist/retrato-de-personaje.skill.part03)) y júntalas: `cat retrato-de-personaje.skill.part* > retrato-de-personaje.skill`.
- **Guía completa:** [`SKILL.md`](SKILL.md).
- **Ejemplo editable:** [`edl_169.json`](../../examples/personajes_retrato/edl_169.json) (16:9) · [`edl_916.json`](../../examples/personajes_retrato/edl_916.json) (9:16)
- **Necesita:** Python (OpenCV, Pillow, NumPy) y ffmpeg; trae ejemplo reproducible y verificador.

[← Todas las skills](../../README.md) · [Personajes de cine](../../docs/personajes-de-cine/README.md)
