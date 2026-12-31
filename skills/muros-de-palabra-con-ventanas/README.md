# Muros de palabra con ventanas

Úsala para llenar el cuadro por código con una palabra repetida en filas o con una frase de renglones que corren de lado, y soltar encima ventanas de video al ritmo de la voz (rectas o con borde de tijera dentada): para una idea que se repite, una multitud, una insistencia o un trámite; en 9:16 o 16:9.

## Así se ve

El mismo ejemplo en horizontal (16:9) y en vertical (9:16).

<img src="../../docs/galeria/ligera/muros-de-palabra-con-ventanas-formatos.webp" width="760" alt="muros-de-palabra-con-ventanas en movimiento, 16:9 y 9:16">

## Cuadro por cuadro

![Los mismos momentos en 16:9 y 9:16](formatos.jpg)

## Úsala

- **Instalarla en Claude:** viene dentro del paquete `retrato-de-personaje`, con toda la familia. Descarga las partes ([1](../../dist/retrato-de-personaje.skill.part00) · [2](../../dist/retrato-de-personaje.skill.part01) · [3](../../dist/retrato-de-personaje.skill.part02) · [4](../../dist/retrato-de-personaje.skill.part03)) y júntalas: `cat retrato-de-personaje.skill.part* > retrato-de-personaje.skill`.
- **Guía completa:** [`SKILL.md`](SKILL.md).
- **Ejemplo editable:** [`edl_169.json`](../../examples/personajes_retrato/edl_169.json) (16:9) · [`edl_916.json`](../../examples/personajes_retrato/edl_916.json) (9:16)
- **Necesita:** Python (OpenCV, Pillow, NumPy) y ffmpeg; trae ejemplo reproducible y verificador.

[← Todas las skills](../../README.md) · [Personajes de cine](../../docs/personajes-de-cine/README.md)
