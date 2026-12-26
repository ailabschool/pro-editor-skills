# Montaje «relleno fractal en máscara»

Úsala para editar por código el efecto «relleno fractal en máscara»: un sujeto (iris de un ojo, silueta, persona, manos, alguien caminando) se rellena con texturas fractales psicodélicas que cambian cada cuadro en un ciclo de 9 estilos, con ritmo de prendido/apagado; incluye recorte automático con MediaPipe, encuadre por formato y biblioteca de texturas; funciona sobre tus tomas en 16:9, 9:16 y 3:2.

## Así se ve

El mismo ejemplo en horizontal (16:9) y en vertical (9:16): «Lo que ves con los ojos cerrados».

<img src="../../docs/galeria/ligera/montaje-relleno-fractal-formatos.webp" width="760" alt="montaje-relleno-fractal en movimiento, 16:9 y 9:16">

▶ [Verlo con sonido](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/montaje-relleno-fractal.mp4)

## Cuadro por cuadro

![Los mismos momentos en 16:9 y 9:16](formatos.jpg)

## Con qué embona

![Piezas de apoyo con esta misma piel, en 16:9 y 9:16](embona.jpg)

## Úsala

- **Instalarla en Claude:** descarga las partes ([1](../../dist/montaje-relleno-fractal.skill.part00) · [2](../../dist/montaje-relleno-fractal.skill.part01) · [3](../../dist/montaje-relleno-fractal.skill.part02) · [4](../../dist/montaje-relleno-fractal.skill.part03)) y júntalas: `cat montaje-relleno-fractal.skill.part* > montaje-relleno-fractal.skill`.
- **Guía completa:** [`SKILL.md`](SKILL.md).
- **Ejemplo editable:** [`examples/relleno_fractal/edl_169.json`](../../examples/relleno_fractal/edl_169.json) (16:9) · [`examples/relleno_fractal/edl_916.json`](../../examples/relleno_fractal/edl_916.json) (9:16)
- **Necesita:** Python (OpenCV, Pillow, NumPy, MediaPipe) y ffmpeg; trae ejemplo reproducible y verificador.

[← Todas las skills](../../README.md)
