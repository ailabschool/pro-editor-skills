# Rotoscopia con garabato

Úsala para editar por código un videoclip dibujado encima, caótico y vivo: varias tomas filmadas (una banda, baile, patineta, deporte) impresas como fotocopia a dos tintas, cada una con su dibujo de crayón o plumón, que se turnan cada uno o dos dibujos a 12 por segundo sin pasar el límite de destellos; en 16:9 o 9:16.

## Así se ve

El mismo ejemplo en horizontal (16:9) y en vertical (9:16): «Una tocada en quince mundos de crayón».

<img src="../../docs/galeria/ligera/rotoscopia-garabato-formatos.webp" width="760" alt="rotoscopia-garabato en movimiento, 16:9 y 9:16">

▶ [Verlo con sonido](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/rotoscopia-garabato.mp4)

## Cuadro por cuadro

![Los mismos momentos en 16:9 y 9:16](formatos.jpg)

## Úsala

- **Instalarla en Claude:** descarga las partes ([1](../../dist/rotoscopia-garabato.skill.part00) · [2](../../dist/rotoscopia-garabato.skill.part01)) y júntalas: `cat rotoscopia-garabato.skill.part* > rotoscopia-garabato.skill`.
- **Guía completa:** [`SKILL.md`](SKILL.md).
- **Partitura:** [`PARTITURA.md`](PARTITURA.md), el video de referencia medido plano por plano.
- **Ejemplo editable:** [`examples/rotoscopia_garabato/edl.json`](../../examples/rotoscopia_garabato/edl.json) (16:9) · [`examples/rotoscopia_garabato/edl_916.json`](../../examples/rotoscopia_garabato/edl_916.json) (9:16)
- **Necesita:** Python (OpenCV, Pillow, NumPy, MediaPipe) y ffmpeg; trae ejemplo reproducible y verificador.

[← Todas las skills](../../README.md)
