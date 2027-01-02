---
name: revision-y-exportacion-final
description: Úsala al terminar cualquier video hecho por código (Pro Editor, motivacionales o cualquier MP4) y antes de entregarlo o publicarlo, para revisarlo cuadro por cuadro y por audio (negro, congelado, texto pegado a la orilla, zonas de la interfaz en vertical, coincidencia con el EDL, volumen y picos) y exportar la versión para redes, siempre sin metadatos. Necesita Python (OpenCV, NumPy) y ffmpeg.
---

# Revisión y exportación final

Un render que «terminó sin errores» no es un video listo. Esta skill abre el MP4 y lo mide: lo que una máquina puede decidir lo marca como OK, AVISO o FALLA; lo que no puede decidir (si un trazo en la orilla es texto cortado, si tu texto cae bajo los botones de la app) lo deja en una imagen para que lo mires en un minuto.

![Reporte real: cuadros con algo en la orilla, zonas que tapa la app en rojo y la lista de avisos](ejemplo.jpg)

## Antes de usarla

`pip install opencv-python numpy` y **ffmpeg** (con `ffprobe`) en el PATH.

## Pasos

1. **Revisa**: `python3 scripts/kit/revisar.py final.mp4 --edl edl.json`
   Con `--edl` comprueba además que el archivo sea de verdad el render de ese EDL (tamaño, ritmo y duración). Sin EDL revisa cualquier MP4.
2. **Atiende cada línea**:
   | Marca | Qué significa | Qué haces |
   |---|---|---|
   | FALLA | no coincide con el EDL, no se puede leer o el audio está vacío | no lo entregues: corrige y renderiza de nuevo |
   | AVISO negro a media pieza | un tramo totalmente negro sin nada brillante | si no es un corte a negro a propósito, falta un clip |
   | AVISO empieza en negro | el primer cuadro es negro | el primer cuadro es la portada y el gancho: empieza con imagen |
   | AVISO sin movimiento | más de 2 s idénticos | dale movimiento mínimo de cámara, o un clip se congeló |
   | AVISO trazos en la orilla | algo de alto contraste toca el borde sobre fondo liso | abre la imagen: si es texto cortado, arréglalo; si es estilo, déjalo |
   | AVISO sin audio / volumen / pico | mudo, lejos de −14 LUFS o al límite | usa `diseno-sonoro-por-cortes` o `--exportar` |
3. **Abre `final.revision.jpg`**. Trae los cuadros sospechosos y, en vertical, tres cuadros con las zonas donde las apps ponen nombre, descripción y botones marcadas en rojo. Nada importante dentro de lo rojo. Las medidas son aproximadas: cada app usa las suyas y las cambia.
4. **Exporta cuando no queden FALLAS**:
   `python3 scripts/kit/revisar.py final.mp4 --edl edl.json --exportar listo.mp4`
   Escribe H.264 perfil alto, yuv420p, ritmo constante, color marcado como BT.709, audio AAC a −14 LUFS con picos en −1.5 dB y el índice al inicio para que empiece a reproducir de inmediato. La copia sale **sin metadatos**. Si hay FALLAS no exporta (se puede forzar con `--forzar`, no lo hagas para entregar).
5. **Si ya tienes el máster y no quieres recomprimirlo**, límpialo sin tocar el video:
   `python3 scripts/kit/sin_metadatos.py final.mp4 listo.mp4` · para comprobar cualquier archivo: `--revisa`.
   `-map_metadata -1` de ffmpeg no alcanza: deja la firma de x264 dentro del video, la de Lavc dentro del audio y la caja `udta`. Este comando quita las tres, cuenta los cuadros y lee el archivo completo. Solo vuelve a codificar el audio, a 256 kbps.
6. **Entrega con el reporte**: `final.revision.md` lista fallas, avisos y lo que está bien. Dile a quien recibe qué avisos quedaron y por qué.

## Lo que esta revisión no hace

- No lee el texto: no encuentra faltas de ortografía ni frases cortadas a media palabra. Lee tú los subtítulos una vez con el video en pausa.
- No juzga ritmo, gusto ni si el gancho funciona.
- No sabe los límites de duración o peso de cada red, que cambian; revísalos al subir.
- El detector de orilla da falsos positivos con estilos que cortan letras a propósito (tipografía gigante) y puede no ver texto cortado sobre fondos con mucha textura.

## Reglas

- Revisa el archivo final, no un borrador a menor tamaño.
- No escales el MP4 para llegar a 1080: cambia `w`/`h` en el EDL (o `build_edl.py --formato`) y renderiza.
- La entrega va siempre sin metadatos. Las apps pueden agregar los suyos al subirlo; eso ya no depende del archivo.
- Exporta una sola vez, desde el render original: cada recodificación pierde detalle.
