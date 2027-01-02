---
name: segundo-video-misma-voz
description: Úsala cuando ya hay una voz grabada o generada y quieres otro video con ella sin volver a generarla: encuentra la frase más fuerte, la pasa al inicio cortando solo en pausas, recalcula el tiempo exacto de cada palabra y guía el cambio de imagen, título y portada para que no sea el mismo video repetido. Necesita Python (NumPy) y ffmpeg.
---

# Segundo video con la misma voz

Una buena voz suele traer dos ganchos: el del inicio y una frase más fuerte enterrada a la mitad. Aquí esa frase abre otro video, sin gastar un crédito.

![La misma voz en dos órdenes: la frase naranja, que estaba a la mitad, abre el segundo video](ejemplo.jpg)

## Pasos

1. **Busca el gancho enterrado** en la transcripción: una frase que se entienda sola, que tome partido o dé risa, y que no dependa de «él», «eso» o «por eso» de la frase anterior.
2. **Mira dónde se puede cortar**:
   `python3 scripts/kit/reordena_voz.py voz.wav palabras.json --pausas`
   Lista las pausas de la más larga a la más corta. Corta al centro de una pausa, nunca entre dos palabras pegadas.
3. **Reordena**:
   `python3 scripts/kit/reordena_voz.py voz.wav palabras.json --orden 53.78-63.92 0-53.70 63.92-fin --sale otro/`
   Sale `otro/voz.wav`, `otro/palabras.json` con los tiempos nuevos y `otro/orden.json` con el segundo donde empieza cada parte. Si un corte parte una palabra, se detiene; si algo queda fuera o se repite, avisa.
4. **Oye cada unión.** El programa dice en qué segundos están. Revisa tono, respiración y que la idea siga: si el inicio viejo decía «y por eso», ya no funciona ahí.
5. **Rehaz la música**: el acento cae en la palabra fuerte del gancho nuevo. Mover la voz sobre la mezcla vieja deja los golpes en cualquier lado.
6. **Cambia la imagen, no solo el orden.** En cada frase cambia al menos una de estas tres: técnica, toma o encuadre. Con `montaje-cuadro-a-cuadro` o con otro plan de `director-de-personajes` (`--opciones 3`).
7. **Título y portada propios**, hechos desde el gancho nuevo. Con el mismo título, los dos videos compiten entre sí.

## Revisión

- El gancho se entiende sin haber visto el primer video.
- Nada del primer cuadro coincide con el del primer video.
- La transcripción del audio final, hecha otra vez, trae todas las frases.
- Publícalos separados, no el mismo día.

## Si algo sale mal

| Si pasa esto | Haz esto |
|---|---|
| «el corte parte la palabra…» | mueve el corte a la pausa que te enseña `--pausas` |
| Se oye un clic en la unión | no es el corte (lleva fundido de 6 ms): la pausa trae una respiración; muévelo antes o después de ella |
| El gancho suena a mitad de idea | la frase cuelga de la anterior: escoge otra |
| Las palabras van corridas | `palabras.json` era de otra toma de voz: sácalo de esta con `voz-a-palabras-json` |

## Lo que no hace

No genera ni corrige voz, no elige la frase por ti y no juzga si suena natural: eso hay que oírlo.
