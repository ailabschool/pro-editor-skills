# Frase apilada con tipografías mezcladas

Úsala para hacer por código un reel de frase sobre fondo liso que se arma palabra por palabra en un bloque chico apilado y escalonado (serif chica + sans negrita apretada), con reemplazo de bloque en seco y una palabra final que cicla tipografías cada ~8 cuadros; en 9:16 o 16:9.

## Así se ve

El mismo ejemplo en horizontal (16:9) y en vertical (9:16): «Primero copias. Luego aparece tu voz».

<img src="../../docs/galeria/ligera/frase-apilada-tipografias-formatos.webp" width="760" alt="frase-apilada-tipografias en movimiento, 16:9 y 9:16">

▶ [Verlo con sonido](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/frase-apilada-tipografias.mp4)

## Cuadro por cuadro

![Los mismos momentos en 16:9 y 9:16](formatos.jpg)

## Con qué embona

![Piezas de apoyo con esta misma piel, en 16:9 y 9:16](embona.jpg)

## Úsala

- **Instalarla en Claude:** descarga [`frase-apilada-tipografias.skill`](../../dist/frase-apilada-tipografias.skill).
- **Guía completa:** [`SKILL.md`](SKILL.md).
- **Ejemplo editable:** [`examples/frase_apilada/edl_169.json`](../../examples/frase_apilada/edl_169.json) (16:9) · [`examples/frase_apilada/edl.json`](../../examples/frase_apilada/edl.json) (9:16)
- **Necesita:** Python (OpenCV, Pillow, NumPy) y ffmpeg; trae ejemplo reproducible y verificador.

[← Todas las skills](../../README.md)
