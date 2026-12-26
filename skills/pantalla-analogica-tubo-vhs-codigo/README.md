# Pantalla de tubo, cinta VHS y código

Úsala para que un plano de un video editado por código con Pro Editor se vea en un monitor de tubo, en cinta VHS con contador y fecha, o hecho de símbolos de código que se vuelven video; trae además 4 transiciones (cambio de canal, tubo que se apaga, cinta que se desgarra, código que se vuelve la toma siguiente), en 16:9 o 9:16. Necesita Python (OpenCV, Pillow, NumPy) y ffmpeg; trae ejemplo reproducible y verificador.

## Así se ve

La cinta se gasta cada vez que se rebobina, hasta que alguien la vuelve a contar. En horizontal (16:9) y en vertical (9:16).

<img src="../../docs/galeria/ligera/pantalla-analogica-tubo-vhs-codigo-formatos.webp" width="760" alt="pantalla-analogica-tubo-vhs-codigo en movimiento, 16:9 y 9:16">

▶ [Verlo con sonido](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/pantalla-analogica-tubo-vhs-codigo.mp4)

## Cuadro por cuadro

![Ejemplo de pantalla-analogica-tubo-vhs-codigo](formatos.jpg)

<!-- piezas -->
## Sus 8 piezas, una por una

<table>
<tr><td align="left" valign="top"><img src="../../docs/galeria/piezas/pantalla-analogica-tubo-vhs-codigo/vhs.webp" width="290" alt="Cinta VHS: color corrido, renglones que tiemblan y contador"><br><b>Cinta VHS</b><br><sub>Color corrido, renglones que tiemblan y contador.</sub></td><td align="left" valign="top"><img src="../../docs/galeria/piezas/pantalla-analogica-tubo-vhs-codigo/tubo.webp" width="290" alt="Monitor de tubo: vidrio curvo y líneas de barrido"><br><b>Monitor de tubo</b><br><sub>Vidrio curvo y líneas de barrido.</sub></td><td align="left" valign="top"><img src="../../docs/galeria/piezas/pantalla-analogica-tubo-vhs-codigo/codigo.webp" width="290" alt="Hecho de código: los símbolos llueven y se vuelven la toma"><br><b>Hecho de código</b><br><sub>Los símbolos llueven y se vuelven la toma.</sub></td></tr>
<tr><td align="left" valign="top"><img src="../../docs/galeria/piezas/pantalla-analogica-tubo-vhs-codigo/juntas.webp" width="290" alt="Cinta dentro del tubo: las dos capas juntas, con rec y fecha"><br><b>Cinta dentro del tubo</b><br><sub>Las dos capas juntas, con REC y fecha.</sub></td><td align="left" valign="top"><img src="../../docs/galeria/piezas/pantalla-analogica-tubo-vhs-codigo/cinta.webp" width="290" alt="Transición: cinta rota: la cinta se desgarra por renglones"><br><b>Transición: cinta rota</b><br><sub>La cinta se desgarra por renglones.</sub></td><td align="left" valign="top"><img src="../../docs/galeria/piezas/pantalla-analogica-tubo-vhs-codigo/canal.webp" width="290" alt="Transición: cambio de canal: estática y salto vertical"><br><b>Transición: cambio de canal</b><br><sub>Estática y salto vertical.</sub></td></tr>
<tr><td align="left" valign="top"><img src="../../docs/galeria/piezas/pantalla-analogica-tubo-vhs-codigo/matriz.webp" width="290" alt="Transición: matriz: el plano se vuelve código y luego otro plano"><br><b>Transición: matriz</b><br><sub>El plano se vuelve código y luego otro plano.</sub></td><td align="left" valign="top"><img src="../../docs/galeria/piezas/pantalla-analogica-tubo-vhs-codigo/apaga.webp" width="290" alt="Transición: tubo que se apaga: se aplasta a una línea y enciende el siguiente"><br><b>Transición: tubo que se apaga</b><br><sub>Se aplasta a una línea y enciende el siguiente.</sub></td><td></td></tr>
</table>

[▶ Las 8 en un solo video](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/piezas-pantalla-analogica-tubo-vhs-codigo.mp4)
<!-- /piezas -->

## Úsala

- **Instalarla en Claude:** descarga [`pantalla-analogica-tubo-vhs-codigo.skill`](../../dist/pantalla-analogica-tubo-vhs-codigo.skill).
- **Guía completa:** [`SKILL.md`](SKILL.md).
- **Ejemplo editable:** [`examples/pantalla_analogica`](../../examples/pantalla_analogica) · la muestra: [`muestra.py`](../../examples/pantalla_analogica/muestra.py).

[← Todas las skills](../../README.md)
