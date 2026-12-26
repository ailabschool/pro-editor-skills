# Subtítulo «palabra detrás»

Úsala para poner por código un subtítulo de UNA palabra en mayúsculas al centro que cambia con cada palabra de la voz (palabras.json de faster-whisper) y queda detrás de la persona filmada: fusión por diferencia medida en el reel más recorte real con MediaPipe, luz de penumbra que separa cuerpo y fondo, parpadeo entre dos tomas y final en que se apaga la luz, en 16:9 o 9:16.

## Así se ve

El mismo ejemplo en horizontal (16:9) y en vertical (9:16): «Aquí no te haces fuerte».

<img src="../../docs/galeria/ligera/subtitulo-palabra-detras-formatos.webp" width="760" alt="subtitulo-palabra-detras en movimiento, 16:9 y 9:16">

▶ [Verlo con sonido](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/subtitulo-palabra-detras.mp4)

## Cuadro por cuadro

![Los mismos momentos en 16:9 y 9:16](formatos.jpg)

## Con qué embona

![Piezas de apoyo con esta misma piel, en 16:9 y 9:16](embona.jpg)

## Úsala

- **Instalarla en Claude:** descarga las partes ([1](../../dist/subtitulo-palabra-detras.skill.part00) · [2](../../dist/subtitulo-palabra-detras.skill.part01) · [3](../../dist/subtitulo-palabra-detras.skill.part02)) y júntalas: `cat subtitulo-palabra-detras.skill.part* > subtitulo-palabra-detras.skill`.
- **Guía completa:** [`SKILL.md`](SKILL.md).
- **Ejemplo editable:** [`examples/palabra_detras/edl.json`](../../examples/palabra_detras/edl.json) (16:9) · [`examples/palabra_detras/edl_916.json`](../../examples/palabra_detras/edl_916.json) (9:16)
- **Necesita:** Python (OpenCV, Pillow, NumPy, MediaPipe) y ffmpeg; trae ejemplo reproducible y verificador.

[← Todas las skills](../../README.md)
