# Osciloscopio con mensaje

Úsala para hacer por código un video en el que un osciloscopio antiguo, filmado en un cuarto oscuro con la cámara en la mano, dicta un mensaje: un punto cian que viaja, recorre un dibujo, lo sostiene, lo repite en copias que bailan y termina en palabras, en dos pantallas chicas que alumbran perillas y metal; para avisos, felicitaciones, ganchos y cierres, en 16:9 o 9:16. Acepta cualquier palabra o trazo y tu propia toma.

## Así se ve

El mismo ejemplo en horizontal (16:9) y en vertical (9:16): «Mi mamá avisaba así de la cena».

<img src="../../docs/galeria/ligera/osciloscopio-mensaje-formatos.webp" width="760" alt="osciloscopio-mensaje en movimiento, 16:9 y 9:16">

▶ [Verlo con sonido](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/osciloscopio-mensaje.mp4)

## Cuadro por cuadro

![Los mismos momentos en 16:9 y 9:16](formatos.jpg)

## Úsala

- **Instalarla en Claude:** descarga [`osciloscopio-mensaje.skill`](../../dist/osciloscopio-mensaje.skill).
- **Guía completa:** [`SKILL.md`](SKILL.md).
- **Partitura:** [`PARTITURA.md`](PARTITURA.md), el video de referencia medido plano por plano.
- **Ejemplo editable:** [`examples/osciloscopio/edl.json`](../../examples/osciloscopio/edl.json) (16:9) · [`examples/osciloscopio/edl_916.json`](../../examples/osciloscopio/edl_916.json) (9:16)
- **Necesita:** Python (OpenCV, Pillow, NumPy) y ffmpeg; trae ejemplo reproducible y verificador.

[← Todas las skills](../../README.md)
