# Interfaces y pantallas simuladas

Úsala para mostrar por código, sin grabar pantalla, un producto, un proceso o un antes y después con interfaces dibujadas: recorrido con cámara que sigue lo que se teclea, deslizadores que cambian la imagen, editor con pistas, curva de ajuste, ventana con tiradores, enjambre de ventanas, diagrama, capturas con trama, entrar en la pantalla, tutorial a dos paneles y pantalla LED; en 16:9 o 9:16.

## Así se ve

El mismo ejemplo en horizontal (16:9) y en vertical (9:16): «Un anuncio antes del primer café».

<img src="../../docs/galeria/ligera/interfaz-simulada-recorrido-formatos.webp" width="760" alt="interfaz-simulada-recorrido en movimiento, 16:9 y 9:16">

▶ [Verlo con sonido](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/interfaz-simulada-recorrido.mp4)

## Cuadro por cuadro

![Los mismos momentos en 16:9 y 9:16](formatos.jpg)

<!-- piezas -->
## Sus 11 piezas, una por una

<table>
<tr><td align="left" valign="top"><img src="../../docs/galeria/piezas/interfaz-simulada-recorrido/recorrido.webp" width="290" alt="Recorrido: la cámara sigue lo que se escribe"><br><b>Recorrido</b><br><sub>La cámara sigue lo que se escribe.</sub></td><td align="left" valign="top"><img src="../../docs/galeria/piezas/interfaz-simulada-recorrido/control.webp" width="290" alt="Deslizadores: mueves un control y cambia la foto"><br><b>Deslizadores</b><br><sub>Mueves un control y cambia la foto.</sub></td><td align="left" valign="top"><img src="../../docs/galeria/piezas/interfaz-simulada-recorrido/editor.webp" width="290" alt="Editor de video: pistas, cortes y reproducción"><br><b>Editor de video</b><br><sub>Pistas, cortes y reproducción.</sub></td></tr>
<tr><td align="left" valign="top"><img src="../../docs/galeria/piezas/interfaz-simulada-recorrido/curva.webp" width="290" alt="Curva de ajuste: mueves un punto y cambia el tono"><br><b>Curva de ajuste</b><br><sub>Mueves un punto y cambia el tono.</sub></td><td align="left" valign="top"><img src="../../docs/galeria/piezas/interfaz-simulada-recorrido/mascara.webp" width="290" alt="Ventana con tiradores: recorta y ajusta la imagen"><br><b>Ventana con tiradores</b><br><sub>Recorta y ajusta la imagen.</sub></td><td align="left" valign="top"><img src="../../docs/galeria/piezas/interfaz-simulada-recorrido/ventanas.webp" width="290" alt="Enjambre de ventanas: se abren hasta llenar la pantalla"><br><b>Enjambre de ventanas</b><br><sub>Se abren hasta llenar la pantalla.</sub></td></tr>
<tr><td align="left" valign="top"><img src="../../docs/galeria/piezas/interfaz-simulada-recorrido/diagrama.webp" width="290" alt="Diagrama: cajas y flechas que se conectan"><br><b>Diagrama</b><br><sub>Cajas y flechas que se conectan.</sub></td><td align="left" valign="top"><img src="../../docs/galeria/piezas/interfaz-simulada-recorrido/trama.webp" width="290" alt="Captura con trama: la pantalla hecha de puntos"><br><b>Captura con trama</b><br><sub>La pantalla hecha de puntos.</sub></td><td align="left" valign="top"><img src="../../docs/galeria/piezas/interfaz-simulada-recorrido/entrar.webp" width="290" alt="Entrar en la pantalla: la cámara cruza el monitor"><br><b>Entrar en la pantalla</b><br><sub>La cámara cruza el monitor.</sub></td></tr>
<tr><td align="left" valign="top"><img src="../../docs/galeria/piezas/interfaz-simulada-recorrido/tutorial.webp" width="290" alt="Tutorial a dos paneles: el paso y su resultado"><br><b>Tutorial a dos paneles</b><br><sub>El paso y su resultado.</sub></td><td align="left" valign="top"><img src="../../docs/galeria/piezas/interfaz-simulada-recorrido/led.webp" width="290" alt="Pantalla LED: texto hecho de focos"><br><b>Pantalla LED</b><br><sub>Texto hecho de focos.</sub></td><td></td></tr>
</table>

[▶ Las 11 en un solo video](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/piezas-interfaz-simulada-recorrido.mp4)
<!-- /piezas -->

## Úsala

- **Instalarla en Claude:** descarga las partes ([1](../../dist/interfaz-simulada-recorrido.skill.part00) · [2](../../dist/interfaz-simulada-recorrido.skill.part01)) y júntalas: `cat interfaz-simulada-recorrido.skill.part* > interfaz-simulada-recorrido.skill`.
- **Guía completa:** [`SKILL.md`](SKILL.md).
- **Ejemplo editable:** [`examples/interfaz_simulada/edl_169.json`](../../examples/interfaz_simulada/edl_169.json) (16:9) · [`examples/interfaz_simulada/edl_916.json`](../../examples/interfaz_simulada/edl_916.json) (9:16)
- **Necesita:** Python (OpenCV, Pillow, NumPy) y ffmpeg; trae ejemplo reproducible y verificador.

[← Todas las skills](../../README.md)
