# Pila que crece

Úsala para hacer por código un video sin texto en el que carteles, recortes, fotos o clips chicos caen sobre negro uno encima de otro, de un lado al otro, hasta formar una mancha redonda; luego se van de las orillas al centro y queda uno solo, el que importa. Convierte cualquier foto en fotocopia, umbral, trama o duotono para que parezca gráfica y no álbum; para portafolios, lanzamientos, fanzines, resúmenes del año o recuerdos; en 16:9 o 9:16.

## Así se ve

El mismo ejemplo en horizontal (16:9) y en vertical (9:16): «Todos miran arriba; al final, el eclipse».

<img src="../../docs/galeria/ligera/pila-de-fotos-que-crece-formatos.webp" width="760" alt="pila-de-fotos-que-crece en movimiento, 16:9 y 9:16">

▶ [Verlo con sonido](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/pila-de-fotos-que-crece.mp4)

## Cuadro por cuadro

![Los mismos momentos en 16:9 y 9:16](formatos.jpg)

## Úsala

- **Instalarla en Claude:** descarga las partes ([1](../../dist/pila-de-fotos-que-crece.skill.part00) · [2](../../dist/pila-de-fotos-que-crece.skill.part01)) y júntalas: `cat pila-de-fotos-que-crece.skill.part* > pila-de-fotos-que-crece.skill`.
- **Guía completa:** [`SKILL.md`](SKILL.md).
- **Partitura:** [`PARTITURA.md`](PARTITURA.md), el video de referencia medido plano por plano.
- **Ejemplo editable:** [`examples/pila_fotos/edl.json`](../../examples/pila_fotos/edl.json) (16:9) · [`examples/pila_fotos/edl_916.json`](../../examples/pila_fotos/edl_916.json) (9:16)
- **Necesita:** Python (OpenCV, Pillow, NumPy) y ffmpeg; trae ejemplo reproducible y verificador.

[← Todas las skills](../../README.md)
