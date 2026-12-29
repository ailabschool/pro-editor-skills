# Monitor de fósforo ámbar (a puro código)

Úsala para animar a puro código, sin video, créditos, aperturas, cortinillas o explicativos dentro de un monitor de tubo de un solo color (ámbar): figuras dibujadas por código hechas de barras verticales encendidas, contornos punteados y texto de matriz de puntos que se teclea solo. Las figuras suben con peso, aparecen barridas a chispazos, se deslizan dejando estela, giran, se acercan, flotan y cambian de pose; la pantalla se llena de luz y se apaga en una estrella. Trae la óptica del tubo: vidrio curvo, halo, foco suave, viñeta, luz en el bisel y grano. En 16:9, 9:16 o 4:3, a 24 cuadros/s.

## Así se ve

El mismo ejemplo en horizontal (16:9) y en vertical (9:16): figuras dibujadas por código y texto tecleado, sin video.

<img src="../../docs/galeria/ligera/monitor-fosforo-ambar-formatos.webp" width="760" alt="monitor-fosforo-ambar en movimiento, 16:9 y 9:16">

## Cuadro por cuadro

![Los mismos momentos en 16:9 y 9:16](formatos.jpg)

## Úsala

- **Instalarla en Claude:** descarga [`monitor-fosforo-ambar.skill`](../../dist/monitor-fosforo-ambar.skill).
- **Guía completa:** [`SKILL.md`](SKILL.md).
- **Partitura:** [`PARTITURA.md`](PARTITURA.md), el tramo de referencia medido plano por plano.
- **Ejemplo editable:** [`examples/monitor_ambar/edl.json`](../../examples/monitor_ambar/edl.json) (16:9) · [`edl_916.json`](../../examples/monitor_ambar/edl_916.json) (9:16) · [`edl_43.json`](../../examples/monitor_ambar/edl_43.json) (4:3)
- **Necesita:** Python (OpenCV, Pillow, NumPy) y ffmpeg; trae ejemplo reproducible y verificador.

[← Todas las skills](../../README.md)
