# Reel «recomendación del día N» con tarjeta y cartel

Úsala para editar por código un reel «recomendación del día N» (película, libro, herramienta), con gancho en ráfaga de planos de 3 cuadros y título palabra por corte, tarjeta «DÍA N» sobre retícula, tarjeta con cartel y fotogramas con subtítulo serif amarillo por bloques; en 9:16 o 16:9.

## Así se ve

El mismo ejemplo en horizontal (16:9) y en vertical (9:16): «La clase animada que casi nadie conoce».

<img src="../../docs/galeria/ligera/recomendacion-dia-n-cartel-formatos.webp" width="760" alt="recomendacion-dia-n-cartel en movimiento, 16:9 y 9:16">

▶ [Verlo con sonido](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/recomendacion-dia-n-cartel.mp4)

## Cuadro por cuadro

![Los mismos momentos en 16:9 y 9:16](formatos.jpg)

## Con qué embona

![Piezas de apoyo con esta misma piel, en 16:9 y 9:16](embona.jpg)

## Úsala

- **Instalarla en Claude:** descarga las partes ([1](../../dist/recomendacion-dia-n-cartel.skill.part00) · [2](../../dist/recomendacion-dia-n-cartel.skill.part01) · [3](../../dist/recomendacion-dia-n-cartel.skill.part02) · [4](../../dist/recomendacion-dia-n-cartel.skill.part03)) y júntalas: `cat recomendacion-dia-n-cartel.skill.part* > recomendacion-dia-n-cartel.skill`.
- **Guía completa:** [`SKILL.md`](SKILL.md).
- **Ejemplo editable:** [`examples/recomendacion_dia/edl_169.json`](../../examples/recomendacion_dia/edl_169.json) (16:9) · [`examples/recomendacion_dia/edl.json`](../../examples/recomendacion_dia/edl.json) (9:16)
- **Necesita:** Python (OpenCV, Pillow, NumPy) y ffmpeg; trae ejemplo reproducible y verificador.

[← Todas las skills](../../README.md)
