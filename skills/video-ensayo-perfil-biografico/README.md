# Video-ensayo «perfil»

Úsala para editar por código un video-ensayo de perfil (una persona, un oficio o una idea) con cortes rápidos y subtítulo de 1 a 3 palabras con halo que cambia con la voz: ráfaga de apertura, título rojo gigante, ficha sobre blanco con haz de luz, virados por plano, apagón a negro y mosaico que se arma; trae también collage, billetes, carta y logo de luz. En 16:9 o 9:16.

## Así se ve

El mismo ejemplo en horizontal (16:9) y en vertical (9:16): «Hay uno que nadie voltea a ver».

<img src="../../docs/galeria/ligera/video-ensayo-perfil-biografico-formatos.webp" width="760" alt="video-ensayo-perfil-biografico en movimiento, 16:9 y 9:16">

▶ [Verlo con sonido](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/video-ensayo-perfil-biografico.mp4)

## Cuadro por cuadro

![Los mismos momentos en 16:9 y 9:16](formatos.jpg)

## Con qué embona

![Piezas de apoyo con esta misma piel, en 16:9 y 9:16](embona.jpg)

## Úsala

- **Instalarla en Claude:** descarga las partes ([1](../../dist/video-ensayo-perfil-biografico.skill.part00) · [2](../../dist/video-ensayo-perfil-biografico.skill.part01) · [3](../../dist/video-ensayo-perfil-biografico.skill.part02)) y júntalas: `cat video-ensayo-perfil-biografico.skill.part* > video-ensayo-perfil-biografico.skill`.
- **Guía completa:** [`SKILL.md`](SKILL.md).
- **Ejemplo editable:** [`examples/perfil_biografico/edl.json`](../../examples/perfil_biografico/edl.json) (16:9) · [`examples/perfil_biografico/edl_916.json`](../../examples/perfil_biografico/edl_916.json) (9:16)
- **Necesita:** Python (OpenCV, Pillow, NumPy) y ffmpeg; trae ejemplo reproducible y verificador.

[← Todas las skills](../../README.md)
