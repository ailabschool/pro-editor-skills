# Zoom infinito + mosaico (persona a cámara, texto grande y demo en pantalla)

Úsala para editar por código un reel de «zoom infinito» (cada plano se encoge a foto chica dentro del siguiente, sin corte), mosaico de clips que se aleja y gira, texto grande palabra por palabra, ícono que sube, chat en pantalla dibujado y palabra gigante entre comillas; en 16:9, 9:16 o 4:3, con versión AI Lab School.

## Así se ve

El mismo ejemplo en horizontal (16:9) y en vertical (9:16): «Así se aprende: un paso dentro de otro».

<img src="../../docs/galeria/ligera/zoom-infinito-mosaico-formatos.webp" width="760" alt="zoom-infinito-mosaico en movimiento, 16:9 y 9:16">

▶ [Verlo con sonido](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/zoom-infinito-mosaico.mp4)

## Cuadro por cuadro

![Los mismos momentos en 16:9 y 9:16](formatos.jpg)

## Con qué embona

![Piezas de apoyo con esta misma piel, en 16:9 y 9:16](embona.jpg)

## Úsala

- **Instalarla en Claude:** descarga las partes ([1](../../dist/zoom-infinito-mosaico.skill.part00) · [2](../../dist/zoom-infinito-mosaico.skill.part01) · [3](../../dist/zoom-infinito-mosaico.skill.part02)) y júntalas: `cat zoom-infinito-mosaico.skill.part* > zoom-infinito-mosaico.skill`.
- **Guía completa:** [`SKILL.md`](SKILL.md).
- **Ejemplo editable:** [`examples/zoom_infinito/edl_169.json`](../../examples/zoom_infinito/edl_169.json) (16:9) · [`examples/zoom_infinito/edl_916.json`](../../examples/zoom_infinito/edl_916.json) (9:16)
- **Necesita:** Python (OpenCV, Pillow, NumPy) y ffmpeg; trae ejemplo reproducible y verificador.

[← Todas las skills](../../README.md)
