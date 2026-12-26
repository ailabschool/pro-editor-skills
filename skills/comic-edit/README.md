# Edit estilo cómic

Úsala para editar por código un video con montaje estilo cómic (periódicos, viñetas con trama de puntos y recortes con contorno, cajas de texto, letras con video dentro, visor, láseres, retratos con tinte, glitch, mosaico) o un loop cenital de héroe a pluma con texto curvo y cambio de paleta; todo en 16:9 o 9:16.

## Así se ve

El mismo ejemplo en horizontal (16:9) y en vertical (9:16): «Nadie contesta esa cabina. Salvo ella».

<img src="../../docs/galeria/ligera/comic-edit-formatos.webp" width="760" alt="comic-edit en movimiento, 16:9 y 9:16">

▶ [Verlo con sonido](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/comic-edit.mp4)

## Cuadro por cuadro

![Los mismos momentos en 16:9 y 9:16](formatos.jpg)

## Con qué embona

![Piezas de apoyo con esta misma piel, en 16:9 y 9:16](embona.jpg)

## Úsala

- **Instalarla en Claude:** descarga las partes ([1](../../dist/comic-edit.skill.part00) · [2](../../dist/comic-edit.skill.part01) · [3](../../dist/comic-edit.skill.part02)) y júntalas: `cat comic-edit.skill.part* > comic-edit.skill`.
- **Guía completa:** [`SKILL.md`](SKILL.md).
- **Ejemplo editable:** [`examples/comic_edit/edl.json`](../../examples/comic_edit/edl.json) (16:9) · [`examples/comic_edit/edl_916.json`](../../examples/comic_edit/edl_916.json) (9:16)
- **Necesita:** Python (OpenCV, Pillow, NumPy) y ffmpeg; trae ejemplo reproducible y verificador.

[← Todas las skills](../../README.md)
