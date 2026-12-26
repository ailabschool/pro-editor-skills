# Cabeza parlante con texto lateral y TV antigua (video-ensayo)

Úsala para editar por código un video-ensayo de cabeza parlante en estudio oscuro: palabras grandes gris translúcido en el espacio libre, bloque blanco a dos tamaños, cortes a tomas filmadas con destello, subtítulo chico que cruza los cortes y una tele antigua que cambia de canal con la persona recortada delante y se apaga al final; en 16:9 o 9:16.

## Así se ve

El mismo ejemplo en horizontal (16:9) y en vertical (9:16): «De noche, tu cabeza cambia de canal».

<img src="../../docs/galeria/ligera/cabeza-parlante-texto-lateral-tv-formatos.webp" width="760" alt="cabeza-parlante-texto-lateral-tv en movimiento, 16:9 y 9:16">

▶ [Verlo con sonido](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/cabeza-parlante-texto-lateral-tv.mp4)

## Cuadro por cuadro

![Los mismos momentos en 16:9 y 9:16](formatos.jpg)

## Con qué embona

![Piezas de apoyo con esta misma piel, en 16:9 y 9:16](embona.jpg)

## Úsala

- **Instalarla en Claude:** descarga las partes ([1](../../dist/cabeza-parlante-texto-lateral-tv.skill.part00) · [2](../../dist/cabeza-parlante-texto-lateral-tv.skill.part01) · [3](../../dist/cabeza-parlante-texto-lateral-tv.skill.part02)) y júntalas: `cat cabeza-parlante-texto-lateral-tv.skill.part* > cabeza-parlante-texto-lateral-tv.skill`.
- **Guía completa:** [`SKILL.md`](SKILL.md).
- **Ejemplo editable:** [`examples/texto_lateral_tv/edl.json`](../../examples/texto_lateral_tv/edl.json) (16:9) · [`examples/texto_lateral_tv/edl_916.json`](../../examples/texto_lateral_tv/edl_916.json) (9:16)
- **Necesita:** Python (OpenCV, Pillow, NumPy, MediaPipe) y ffmpeg; trae ejemplo reproducible y verificador.

[← Todas las skills](../../README.md)
