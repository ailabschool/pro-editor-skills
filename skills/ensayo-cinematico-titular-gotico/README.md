# Ensayo cinematográfico con titular gótico

Úsala para editar por código un ensayo cinematográfico oscuro con tomas filmadas (9:16 nativo, también 16:9): titulares apilados que llenan el ancho del bloque (sans condensada crema con tinta gastada + una palabra en gótica inglesa roja, renglón por renglón), subtítulo mono amarillo, colas de película, fugas de luz, pantalla de cinta, foto redondeada, palabra serif sola, sello con ojo que se abre y silueta que se enciende.

## Así se ve

El mismo ejemplo en horizontal (16:9) y en vertical (9:16): «Hazlo mal. Hazlo hoy. Y que te vean».

<img src="../../docs/galeria/ligera/ensayo-cinematico-titular-gotico-formatos.webp" width="760" alt="ensayo-cinematico-titular-gotico en movimiento, 16:9 y 9:16">

▶ [Verlo con sonido](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/ensayo-cinematico-titular-gotico.mp4)

## Cuadro por cuadro

![Los mismos momentos en 16:9 y 9:16](formatos.jpg)

## Con qué embona

![Piezas de apoyo con esta misma piel, en 16:9 y 9:16](embona.jpg)

## Úsala

- **Instalarla en Claude:** descarga las partes ([1](../../dist/ensayo-cinematico-titular-gotico.skill.part00) · [2](../../dist/ensayo-cinematico-titular-gotico.skill.part01) · [3](../../dist/ensayo-cinematico-titular-gotico.skill.part02)) y júntalas: `cat ensayo-cinematico-titular-gotico.skill.part* > ensayo-cinematico-titular-gotico.skill`.
- **Guía completa:** [`SKILL.md`](SKILL.md).
- **Ejemplo editable:** [`examples/ensayo_gotico/edl_169.json`](../../examples/ensayo_gotico/edl_169.json) (16:9) · [`examples/ensayo_gotico/edl.json`](../../examples/ensayo_gotico/edl.json) (9:16)
- **Necesita:** Python (OpenCV, Pillow, NumPy) y ffmpeg; trae ejemplo reproducible y verificador.

[← Todas las skills](../../README.md)
