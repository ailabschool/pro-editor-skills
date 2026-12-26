# Tipografía cinética de video-ensayo

Úsala para editar por código un video-ensayo de noticias con tipografía cinética sobre negro y sobre metraje (palabra por golpe, filas de palabras, cifras gigantes, texto detrás de la persona, video dentro de letras, texto circular, titulares, terminal, falla digital, gráfica, paneles con HUD), en 16:9 o 9:16.

## Así se ve

El mismo ejemplo en horizontal (16:9) y en vertical (9:16): «Dieciséis amaneceres al día».

<img src="../../docs/galeria/ligera/kinetic-typography-video-ensayo-formatos.webp" width="760" alt="kinetic-typography-video-ensayo en movimiento, 16:9 y 9:16">

▶ [Verlo con sonido](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/kinetic-typography-video-ensayo.mp4)

## Cuadro por cuadro

![Los mismos momentos en 16:9 y 9:16](formatos.jpg)

## Con qué embona

![Piezas de apoyo con esta misma piel, en 16:9 y 9:16](embona.jpg)

## Úsala

- **Instalarla en Claude:** descarga las partes ([1](../../dist/kinetic-typography-video-ensayo.skill.part00) · [2](../../dist/kinetic-typography-video-ensayo.skill.part01) · [3](../../dist/kinetic-typography-video-ensayo.skill.part02) · [4](../../dist/kinetic-typography-video-ensayo.skill.part03) · [5](../../dist/kinetic-typography-video-ensayo.skill.part04) · [6](../../dist/kinetic-typography-video-ensayo.skill.part05)) y júntalas: `cat kinetic-typography-video-ensayo.skill.part* > kinetic-typography-video-ensayo.skill`.
- **Guía completa:** [`SKILL.md`](SKILL.md).
- **Ejemplo editable:** [`examples/tipografia_cinetica/edl.json`](../../examples/tipografia_cinetica/edl.json) (16:9) · [`examples/tipografia_cinetica/edl_916.json`](../../examples/tipografia_cinetica/edl_916.json) (9:16)
- **Necesita:** Python (OpenCV, Pillow, NumPy, MediaPipe) y ffmpeg; trae ejemplo reproducible y verificador.

[← Todas las skills](../../README.md)
