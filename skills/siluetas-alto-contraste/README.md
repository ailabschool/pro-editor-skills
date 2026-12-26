# Siluetas de alto contraste

Úsala para editar por código un «edit» de siluetas en alto contraste con personas filmadas: blanco y negro de 1 bit con trama y resplandor, cortes de 7–18 cuadros, letreros que se suman y tablero con reloj; y silueta negra sobre cielo rojo con sol detrás, que alterna con el plano natural por ventanas rectangulares de 5 cuadros; en 9:16 o 16:9. Recorta sola a quien esté filmado sobre negro.

## Así se ve

El mismo ejemplo en horizontal (16:9) y en vertical (9:16): «¿Cuánto dura una patada?».

<img src="../../docs/galeria/ligera/siluetas-alto-contraste-formatos.webp" width="760" alt="siluetas-alto-contraste en movimiento, 16:9 y 9:16">

▶ [Verlo con sonido](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/siluetas-alto-contraste.mp4)

## Cuadro por cuadro

![Los mismos momentos en 16:9 y 9:16](formatos.jpg)

## Con qué embona

![Piezas de apoyo con esta misma piel, en 16:9 y 9:16](embona.jpg)

## Úsala

- **Instalarla en Claude:** descarga las partes ([1](../../dist/siluetas-alto-contraste.skill.part00) · [2](../../dist/siluetas-alto-contraste.skill.part01) · [3](../../dist/siluetas-alto-contraste.skill.part02)) y júntalas: `cat siluetas-alto-contraste.skill.part* > siluetas-alto-contraste.skill`.
- **Guía completa:** [`SKILL.md`](SKILL.md).
- **Ejemplo editable:** [`examples/siluetas_contraste/edl_169.json`](../../examples/siluetas_contraste/edl_169.json) (16:9) · [`examples/siluetas_contraste/edl.json`](../../examples/siluetas_contraste/edl.json) (9:16)
- **Necesita:** Python (OpenCV, Pillow, NumPy; MediaPipe para otros fondos) y ffmpeg; trae ejemplo reproducible y verificador.

[← Todas las skills](../../README.md)
