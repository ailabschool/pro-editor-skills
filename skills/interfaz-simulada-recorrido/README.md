# Interfaces y pantallas simuladas

Úsala para mostrar por código, sin grabar pantalla, un producto, un proceso o un antes y después con interfaces dibujadas: recorrido con cámara que sigue lo que se teclea, deslizadores que cambian la imagen, editor con pistas, curva de ajuste, ventana con tiradores, enjambre de ventanas, diagrama, capturas con trama, entrar en la pantalla, tutorial a dos paneles y pantalla LED; en 16:9 o 9:16.

## Así se ve

El mismo ejemplo en horizontal (16:9) y en vertical (9:16): «Un anuncio antes del primer café».

<img src="../../docs/galeria/ligera/interfaz-simulada-recorrido-formatos.webp" width="760" alt="interfaz-simulada-recorrido en movimiento, 16:9 y 9:16">

▶ [Verlo con sonido](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/interfaz-simulada-recorrido.mp4)

## Cuadro por cuadro

![Los mismos momentos en 16:9 y 9:16](formatos.jpg)

## Úsala

- **Instalarla en Claude:** descarga las partes ([1](../../dist/interfaz-simulada-recorrido.skill.part00) · [2](../../dist/interfaz-simulada-recorrido.skill.part01)) y júntalas: `cat interfaz-simulada-recorrido.skill.part* > interfaz-simulada-recorrido.skill`.
- **Guía completa:** [`SKILL.md`](SKILL.md).
- **Ejemplo editable:** [`examples/interfaz_simulada/edl_169.json`](../../examples/interfaz_simulada/edl_169.json) (16:9) · [`examples/interfaz_simulada/edl_916.json`](../../examples/interfaz_simulada/edl_916.json) (9:16)
- **Necesita:** Python (OpenCV, Pillow, NumPy) y ffmpeg; trae ejemplo reproducible y verificador.

[← Todas las skills](../../README.md)
