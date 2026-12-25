---
name: voz-a-palabras-json
description: Úsala antes de cualquier skill de subtítulo o texto al ritmo de la voz, para convertir una voz grabada (mp3, wav o el propio video) en el palabras.json que piden ([{w, s, e}] en segundos), corregir su ortografía con el guion, repararlo o estimarlo sin modelo. Necesita Python, ffmpeg y faster-whisper (opcional).
---

# De la voz al `palabras.json`

Las skills de subtítulo (`subtitulo-repartido-en-pantalla`, `subtitulo-palabra-detras`, `subtitulado-luminoso`, `montaje-palabra-centrada-viaje` y otras) no escuchan la voz: leen un archivo con cada palabra y su tiempo. Si ese archivo está mal, el texto entra tarde, se encima o sale con faltas, aunque la skill de estilo esté perfecta. Esta skill produce ese archivo y lo deja comprobado.

![La onda de la voz con cada palabra en su segundo y el JSON que sale](ejemplo.jpg)

Formato que sale, en segundos desde el inicio del audio:

```json
[{"w": "Nadie", "s": 0.08, "e": 0.42}, {"w": "nace", "s": 0.50, "e": 0.66}]
```

## Antes de usarla

`pip install faster-whisper` y **ffmpeg** en el PATH. La primera vez baja el modelo de reconocimiento (necesita internet; si Hugging Face limita la descarga, espera un minuto o baja la carpeta del modelo a mano y pásala con `--modelo carpeta`). Sin faster-whisper sigue funcionando el modo `--sin-modelo`, que es aproximado.

## Pasos

1. **Transcribe y corrige con tu guion, siempre juntos**:
   `python3 scripts/kit/palabras.py voz.mp3 -o palabras.json --guion guion.txt`
   El reconocimiento escribe como suena: nombres, siglas y marcas salen mal («ia», «carroajes»). Con `--guion` las palabras quedan como tú las escribiste y solo los tiempos vienen de la voz. El guion es texto plano; lo que va entre corchetes o paréntesis se ignora (acotaciones).
2. **Lee lo que imprime**. Lista cada diferencia entre lo oído y el guion con su segundo. Pocas diferencias de ortografía es lo normal. Si avisa que más de una cuarta parte no coincide, ese guion no es el de esa toma: no sigas.
3. **Mira el resumen**: palabras por minuto, frases y sus tiempos. Una palabra de más de 1.6 s casi siempre trae un silencio pegado; ajústala a mano en el JSON.
4. **Entrégalo a la skill de estilo** con el nombre que ella pida (`palabras.json` junto a su `build_edl.py`).

## Sin modelo de reconocimiento

`python3 scripts/kit/palabras.py voz.mp3 -o palabras.json --guion guion.txt --sin-modelo`

Detecta los tramos con voz y reparte las palabras del guion según su largo. En una lectura de prueba de 20 s se desvió 0.2 s de mediana, 0.5 s en una de cada diez palabras y hasta 1 s. Alcanza para subtítulo por frase; **no** para palabra por palabra ni para texto que cae al golpe. Dilo al entregar si lo usaste.

## Reparar uno que ya tienes

`python3 scripts/kit/palabras.py --revisar palabras.json --audio voz.mp3`

Ordena, quita solapes y duraciones en cero, y avisa si el archivo termina después que el audio (suele ser de otra toma).

## Reglas

- El modelo `small` es el punto medio; `tiny` es rápido pero se equivoca más; `medium` para audio con ruido o acento marcado (`--modelo medium`). Otro idioma: `--idioma en`.
- Graba o exporta la voz **ya editada** (sin tomas falsas ni silencios largos) antes de transcribir: si recortas el audio después, todos los tiempos se corren.
- Si el video final lleva música, transcribe la voz sola, no la mezcla.
- No inventes tiempos a mano «a ojo» para un video completo: una voz de 30 s tiene unas 80 palabras.
