# Montaje cuadro a cuadro

Úsala para montar por código un video corto con acabado de cine cuando una plantilla o un EDL se queda corto: cada bloque es un módulo de Python con cuadro(n), con tomas reales en empuje continuo de 0.20, letra con peso que entra en la palabra dicha, texto detrás de la figura y uniones donde un elemento de una escena se vuelve la siguiente; corrige solo unos cuadros, une todo en una compresión y entrega sin metadatos. En 9:16 y 16:9.

## Así se ve

![El ejemplo en 9:16 y 16:9: palabra junto a la figura, la O de AMIGO que se abre a la toma siguiente, letra donde no hay cara y letras que pierden el piso](ejemplo.jpg)

## Úsala

- **Guía completa:** [`SKILL.md`](SKILL.md).
- **Instalarla en Claude:** descarga [`montaje-cuadro-a-cuadro.skill`](../../dist/montaje-cuadro-a-cuadro.skill).
- **Necesita:** Python (OpenCV, Pillow, NumPy) y ffmpeg.

[← Todas las skills](../../README.md)
