# Insertos generados

Úsala cuando la voz de un video dice algo que no se puede filmar (un olor, un recuerdo, los nervios, los años): genera por código insertos de 1 a 3 s que parecen planos rodados: humo que sube de una mecha, dibujo de crayón que se llena de color, película de casa, señales que encienden una red de nervios, aro de luz, doble exposición, lápiz que subraya un diccionario, rostro en positivo y negativo, papel rasgado, pintura, tinta y fuego, más 5 transiciones (papel que se quema, recorte, motas); en 16:9 o 9:16.

## Así se ve

El mismo ejemplo en horizontal (16:9) y en vertical (9:16): «Lo que no se puede filmar, filmado».

<img src="../../docs/galeria/ligera/insertos-generados-formatos.webp" width="760" alt="insertos-generados en movimiento, 16:9 y 9:16">

▶ [Verlo con sonido](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/insertos-generados.mp4)

## Cuadro por cuadro

![Los mismos momentos en 16:9 y 9:16](formatos.jpg)

## Úsala

- **Instalarla en Claude:** descarga las partes ([1](../../dist/insertos-generados.skill.part00) · [2](../../dist/insertos-generados.skill.part01)) y júntalas: `cat insertos-generados.skill.part* > insertos-generados.skill`.
- **Guía completa:** [`SKILL.md`](SKILL.md).
- **Ejemplo editable:** [`examples/insertos_generados/edl_169.json`](../../examples/insertos_generados/edl_169.json) (16:9) · [`examples/insertos_generados/edl_916.json`](../../examples/insertos_generados/edl_916.json) (9:16)
- **Necesita:** Python (OpenCV, Pillow, NumPy, MediaPipe) y ffmpeg; trae ejemplo reproducible y verificador.

[← Todas las skills](../../README.md)
