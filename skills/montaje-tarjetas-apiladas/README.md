# Persona que cuenta algo, con tarjetas que se apilan

Úsala para editar por código un reel de persona sentada que cuenta algo (9:16 o 16:9) con tomas en movimiento que se acomodan sobre ella: gancho de 15 rostros con la cara en el mismo sitio y texto serif a dos columnas, pila de 16 tarjetas, una toma partida en ventanas sobre negro, lámina carmesí en zigzag y cartel de palabra gigante.

## Así se ve

El mismo ejemplo en horizontal (16:9) y en vertical (9:16): «Nadie sube el intento uno».

<img src="../../docs/galeria/ligera/montaje-tarjetas-apiladas-formatos.webp" width="760" alt="montaje-tarjetas-apiladas en movimiento, 16:9 y 9:16">

▶ [Verlo con sonido](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/montaje-tarjetas-apiladas.mp4)

## Cuadro por cuadro

![Los mismos momentos en 16:9 y 9:16](formatos.jpg)

## Con qué embona

![Piezas de apoyo con esta misma piel, en 16:9 y 9:16](embona.jpg)

## Úsala

- **Instalarla en Claude:** descarga las partes ([1](../../dist/montaje-tarjetas-apiladas.skill.part00) · [2](../../dist/montaje-tarjetas-apiladas.skill.part01) · [3](../../dist/montaje-tarjetas-apiladas.skill.part02)) y júntalas: `cat montaje-tarjetas-apiladas.skill.part* > montaje-tarjetas-apiladas.skill`.
- **Guía completa:** [`SKILL.md`](SKILL.md).
- **Ejemplo editable:** [`examples/tarjetas_cabeza/edl_169.json`](../../examples/tarjetas_cabeza/edl_169.json) (16:9) · [`examples/tarjetas_cabeza/edl.json`](../../examples/tarjetas_cabeza/edl.json) (9:16)
- **Necesita:** Python (OpenCV, Pillow, NumPy, MediaPipe) y ffmpeg; trae ejemplo reproducible y verificador.

[← Todas las skills](../../README.md)
