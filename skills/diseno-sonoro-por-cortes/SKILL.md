---
name: diseno-sonoro-por-cortes
description: Úsala cuando un video editado por código con Pro Editor está mudo o solo tiene voz, para ponerle diseño sonoro que sigue los cortes del EDL (tics, barridos, golpes, subidas, pops, cama), mezclar voz y música con la música bajando bajo la voz y dejarlo a −14 LUFS. Efectos sintetizados por código, sin archivos de terceros. Necesita Python (NumPy) y ffmpeg.
---

# Diseño sonoro por cortes

Las skills de estilo de Pro Editor son solo visuales: entregan un MP4 mudo. Esta skill lee el mismo EDL que produjo la imagen, decide qué corte merece sonido y lo sintetiza. No usa bibliotecas de efectos ni música de terceros, así que no hay licencias que revisar, y con la misma semilla el mismo EDL suena igual en cualquier máquina.

![Doce segundos de un montaje con los sonidos que puso la herramienta en cada corte](ejemplo.jpg)

**Límite que debes decir al entregar**: quien hizo esta skill no puede oír. Los niveles se comprobaron con medidores (volumen integrado, picos, duración), no de oído. Escucha siempre el resultado completo antes de publicar y ajusta `--vol-fx`.

## Antes de usarla

`pip install numpy` y **ffmpeg** en el PATH. Necesitas el `edl.json` exacto con el que se renderizó el video: si editaste el EDL después, vuelve a renderizar o los sonidos caerán fuera de los cortes.

## Pasos

1. **Mira qué sonaría, sin escribir nada**:
   `python3 scripts/kit/sonido.py edl.json --lista --estilo sobrio`
   Imprime cada sonido con su segundo. Si son más de tres por segundo de forma sostenida, baja de estilo.
2. **Elige el estilo por el tipo de pieza**:
   | Estilo | Qué pone | Para |
   |---|---|---|
   | `sobrio` | tic en cortes secos, barrido en transiciones animadas, golpe solo cuando entra un plano largo | ensayo, documental, cabeza parlante, explicativo |
   | `golpes` | golpe en cada plano de casi un segundo o más, subida de 1 s antes del golpe | motivacional, deportivo, comercial de ritmo |
   | `cine` | golpes graves y largos, barridos lentos, cama oscura continua | edits cinematográficos, texto detrás de la persona |
3. **Mezcla**:
   `python3 scripts/kit/sonido.py edl.json video.mp4 -o final.mp4 --estilo sobrio --voz voz.wav --musica musica.mp3`
   - La voz manda: se normaliza y los efectos ceden un poco mientras habla.
   - La música se repite o recorta a la duración, entra y sale con fundido y baja unos 11 dB bajo la voz.
   - Todo pasa por un limitador suave y sale a −14 LUFS con picos en −1.5 dB.
4. **Escucha completo con audífonos y con bocina de celular**. Ajusta y repite: `--vol-fx 0.6` si los efectos tapan la voz, `--vol-musica 0.2` si la música compite, `--texto` para un tic suave cada vez que entra un bloque de subtítulo.
5. **Guarda `final.sonido.json`** junto al video: es la lista de lo que sonó y cuándo.

## Cómo decide qué suena

- No suena cada corte. Con planos de medio segundo eso es una metralleta: los tics tienen una separación mínima y los golpes no se repiten antes de 1.2 s.
- Transición animada (`tin`/`tout` en el EDL) → barrido cuyo pico cae justo en el corte.
- Entra un plano largo → golpe; más fuerte cuanto más dura el plano.
- Ráfaga (`burst`) → tics repartidos dentro del plano.
- Gráfico que aparece (`gfx` con `start`) → pop.
- Tics y barridos alternan de lado; golpes y graves van al centro.

## Reglas

- La música la pones tú y es tu responsabilidad que tengas derecho a usarla. Sin `--musica` el resultado son efectos y voz.
- Para cortar al beat de una canción no uses esta skill al final: primero saca los beats y construye el EDL sobre ellos (lo hace `comercial-deportivo-ritmo`); luego esta skill solo agrega efectos con `--vol-fx` bajo.
- Si solo quieres la pista para mezclarla en otro editor: `--wav efectos.wav`.
- No cambies la semilla entre versiones de la misma pieza: así cada render suena idéntico y solo cambia lo que tú cambiaste.
