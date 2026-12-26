# Tipografía tecleada con matriz de puntos

Úsala para hacer por código una pieza de pura tipografía «tecleada» (frases con cursor sobre papel con líneas de barrido, letras en cajas inclinadas, caja de texto sobre capturas que cambian cada 0.2 s, pila de tarjetas, palabra enorme en matriz de celdas, ráfaga de pixeles, llamas, anillo de luces y cohete), en 16:9 o 9:16.

## Así se ve

El mismo ejemplo en horizontal (16:9) y en vertical (9:16): «Una idea bien cuidada vale por treinta».

<img src="../../docs/galeria/ligera/tecleo-matriz-de-puntos-formatos.webp" width="760" alt="tecleo-matriz-de-puntos en movimiento, 16:9 y 9:16">

▶ [Verlo con sonido](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/tecleo-matriz-de-puntos.mp4)

## Cuadro por cuadro

![Los mismos momentos en 16:9 y 9:16](formatos.jpg)

## Con qué embona

![Piezas de apoyo con esta misma piel, en 16:9 y 9:16](embona.jpg)

## Úsala

- **Instalarla en Claude:** descarga las partes ([1](../../dist/tecleo-matriz-de-puntos.skill.part00) · [2](../../dist/tecleo-matriz-de-puntos.skill.part01)) y júntalas: `cat tecleo-matriz-de-puntos.skill.part* > tecleo-matriz-de-puntos.skill`.
- **Guía completa:** [`SKILL.md`](SKILL.md).
- **Ejemplo editable:** [`examples/tecleo_matriz/edl_169.json`](../../examples/tecleo_matriz/edl_169.json) (16:9) · [`examples/tecleo_matriz/edl_916.json`](../../examples/tecleo_matriz/edl_916.json) (9:16)
- **Necesita:** Python (OpenCV, Pillow, NumPy) y ffmpeg; trae ejemplo reproducible y verificador.

[← Todas las skills](../../README.md)
