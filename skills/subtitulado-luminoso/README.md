# Subtitulado luminoso (capa gráfica de podcast)

Úsala para poner por código la capa luminosa de un clip de podcast o entrevista desde el palabras.json de la voz: subtítulo palabra por palabra con halo, palabra clave neón gigante, pastel con porcentajes, guías, tarjetas, rótulo de nombre y logo, en 9:16 o 16:9.

## Así se ve

El mismo ejemplo en horizontal (16:9) y en vertical (9:16): «Podcast con estudio, gráficas y palabra de neón».

<img src="../../docs/galeria/ligera/subtitulado-luminoso-formatos.webp" width="760" alt="subtitulado-luminoso en movimiento, 16:9 y 9:16">

▶ [Verlo con sonido](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/subtitulado-luminoso.mp4)

## Cuadro por cuadro

![Los mismos momentos en 16:9 y 9:16](formatos.jpg)

## Con qué embona

![Piezas de apoyo con esta misma piel, en 16:9 y 9:16](embona.jpg)

## Úsala

- **Instalarla en Claude:** descarga las partes ([1](../../dist/subtitulado-luminoso.skill.part00) · [2](../../dist/subtitulado-luminoso.skill.part01) · [3](../../dist/subtitulado-luminoso.skill.part02)) y júntalas: `cat subtitulado-luminoso.skill.part* > subtitulado-luminoso.skill`.
- **Guía completa:** [`SKILL.md`](SKILL.md).
- **Ejemplo editable:** [`examples/subtitulado_luminoso/edl_169.json`](../../examples/subtitulado_luminoso/edl_169.json) (16:9) · [`examples/subtitulado_luminoso/edl.json`](../../examples/subtitulado_luminoso/edl.json) (9:16)
- **Necesita:** Python (OpenCV, Pillow, NumPy) y ffmpeg; trae ejemplo reproducible y verificador.

[← Todas las skills](../../README.md)
