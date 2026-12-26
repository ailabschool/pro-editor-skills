# Montaje «palabra centrada sobre tomas de viaje»

Úsala para editar por código un reel de viaje con una palabra al centro: gancho de 3–4 s con bloque de palabras apretadas de tamaños mezclados, luego una sola palabra blanca centrada al ritmo de la voz sobre tomas quietas con etalonaje de película, y final que regresa a la toma del gancho para el bucle; en 16:9, 9:16 o 1:1.

## Así se ve

El mismo ejemplo en horizontal (16:9) y en vertical (9:16): «Hay gente que te deja la ventana».

<img src="../../docs/galeria/ligera/montaje-palabra-centrada-viaje-formatos.webp" width="760" alt="montaje-palabra-centrada-viaje en movimiento, 16:9 y 9:16">

▶ [Verlo con sonido](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/montaje-palabra-centrada-viaje.mp4)

## Cuadro por cuadro

![Los mismos momentos en 16:9 y 9:16](formatos.jpg)

## Con qué embona

![Piezas de apoyo con esta misma piel, en 16:9 y 9:16](embona.jpg)

## Úsala

- **Instalarla en Claude:** descarga las partes ([1](../../dist/montaje-palabra-centrada-viaje.skill.part00) · [2](../../dist/montaje-palabra-centrada-viaje.skill.part01) · [3](../../dist/montaje-palabra-centrada-viaje.skill.part02)) y júntalas: `cat montaje-palabra-centrada-viaje.skill.part* > montaje-palabra-centrada-viaje.skill`.
- **Guía completa:** [`SKILL.md`](SKILL.md).
- **Ejemplo editable:** [`examples/palabra_viaje/edl_169.json`](../../examples/palabra_viaje/edl_169.json) (16:9) · [`examples/palabra_viaje/edl_916.json`](../../examples/palabra_viaje/edl_916.json) (9:16)
- **Necesita:** Python (OpenCV, Pillow, NumPy) y ffmpeg; trae ejemplo reproducible y verificador.

[← Todas las skills](../../README.md)
