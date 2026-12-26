# Ojo de pez con texto curvo

Úsala para editar por código el efecto «ojo de pez con texto curvo», con un plano que se abomba de tarjeta a disco con viñeta y aro de luz, palabras en arco sobre el borde (blancas con una clave de color) que entran una por una, fichas 1·2·3 sobre bokeh, gancho cómic y subtítulo de una palabra; en 16:9, 9:16 o el 4:3 del original.

## Así se ve

El mismo ejemplo en horizontal (16:9) y en vertical (9:16): «El miedo dobla la calle».

<img src="../../docs/galeria/ligera/ojo-pez-texto-curvo-formatos.webp" width="760" alt="ojo-pez-texto-curvo en movimiento, 16:9 y 9:16">

▶ [Verlo con sonido](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/ojo-pez-texto-curvo.mp4)

## Cuadro por cuadro

![Los mismos momentos en 16:9 y 9:16](formatos.jpg)

## Con qué embona

![Piezas de apoyo con esta misma piel, en 16:9 y 9:16](embona.jpg)

## Úsala

- **Instalarla en Claude:** descarga las partes ([1](../../dist/ojo-pez-texto-curvo.skill.part00) · [2](../../dist/ojo-pez-texto-curvo.skill.part01) · [3](../../dist/ojo-pez-texto-curvo.skill.part02)) y júntalas: `cat ojo-pez-texto-curvo.skill.part* > ojo-pez-texto-curvo.skill`.
- **Guía completa:** [`SKILL.md`](SKILL.md).
- **Ejemplo editable:** [`examples/ojo_pez/edl_169.json`](../../examples/ojo_pez/edl_169.json) (16:9) · [`examples/ojo_pez/edl_916.json`](../../examples/ojo_pez/edl_916.json) (9:16)
- **Necesita:** Python (OpenCV, Pillow, NumPy, MediaPipe) y ffmpeg; trae ejemplo reproducible y verificador.

[← Todas las skills](../../README.md)
