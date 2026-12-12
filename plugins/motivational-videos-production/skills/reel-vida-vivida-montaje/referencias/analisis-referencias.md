# Análisis de las referencias F5 · vida vivida

Carpeta: `references/motivacionales/F5-vida-vivida/`. Cada video tiene `edl.json`, `techniques.json` y `diagnostico.md`.
15 de 16 videos analizados; F5-16 («días lentos, café, libro», DRzeXDukand) no se pudo bajar sin sesión (ver su `diagnostico.md`).

## Método de medición del ritmo

- Cortes: diferencia de cuadros a 72×128 con umbral adaptativo (máximo local y 3× la mediana vecina), revisados en hojas de contacto.
- Golpes: `scripts/beats.py` sobre el audio del reel.
- Tres pruebas: (a) % de cortes a ≤ 80 ms de un golpe contra el mismo % con cortes al azar; (b) concentración de fase R de los cortes respecto a la rejilla; (c) búsqueda del pulso de cortes que maximiza R comparado con 60 permutaciones de los intervalos (nulo al 95 %).

## Tabla resumen

| Ref | Qué es | Dur | Planos | Mediana | Ritmo medido | Lo que se lleva la skill |
|---|---|---|---|---|---|---|
| F5-01 | UGC portafolio de bebidas, macros | 12.4 s | 22 | 0.52 s | sin rejilla (14 % vs 18 % azar); corta en el pico de acción | catálogo de texturas, rima del plano 1, firma final |
| F5-02 | recap por bimestres en tablero blanco | 9.9 s | 16 | 0.50 s | ~1 golpe por foto, sin rejilla estricta | preset `recap_meses` |
| F5-03 | un outfit, muchas actividades con horas | 39.6 s | ~33 reales | 0.73 s | sin rejilla; el texto manda | preset `dia_timestamps` |
| F5-04 | día intencional con producto | 24.5 s | 14 | 1.70 s | lento, sin rejilla | bloques horarios, producto en uso |
| F5-05 | comunidad de marca, voz manifiesto | 58.8 s | 53 | 1.10 s | cortes cada ~1.07 s, sin rejilla | foto grupal de apertura y cierre, anáfora |
| F5-06 | POV de comunidad (pilates al aire libre) | 17.8 s | 3 | — | plano casi único | POV de cambio de círculo |
| F5-07 | entrenar con la amiga y café | 23.2 s | 10 | 1.67 s | planos de 3–4 golpes en la negra (R = 0.85), ~6 cuadros antes del golpe | actividad + recompensa, `adelanto_cuadros` |
| F5-08 | «film your life» en banda 2.35:1 | 11.7 s | 7 | 1.20 s | 67 % en golpe (27 % azar) | banda de cine con POV encima |
| F5-09 | «film your life» rápido 4:3 | 18.0 s | 43 | 0.33 s | pulso de cortes real (R 0.63 > 0.47), corchea de ~100 bpm | preset `film_your_life` |
| F5-10 | recap en primera persona con voz | 44.0 s | 24 | 1.28 s | guiado por la voz | formatos mezclados sobre negro |
| F5-11 | chat de cancelar + mosaico + espejos + grano | 112 s | 67 | 0.83 s | guiado por la voz | preset `notas_celular` |
| F5-12 | hopecore de cine con monólogo | 23.2 s | 17 | 1.10 s | guiado por la frase | preset `hopecore_cine` |
| F5-13 | gotas sobre hoja + texto manuscrito + voz | 41.9 s | 1 | — | sin cortes | una imagen, muchas frases (Caveat) |
| F5-14 | entrevistas nocturnas, pregunta al público | 60.3 s | 19 | 2.64 s | guiado por la voz | pregunta que vuelve al final |
| F5-15 | historia narrada con archivo y match cuts | 67.0 s | 101 | 0.47 s | guiado por la voz | palabra por golpe de voz, match cut por forma |

## Conclusiones que se volvieron reglas

1. Solo el formato «film your life» rápido corta en rejilla; el resto corta por acción, por texto o por voz. La skill corta siempre en rejilla, pero cambia la duración por energía y por lectura para no sonar a metrónomo.
2. Con planos de 3+ golpes, la sincronía exacta importa más (se nota cualquier desfase).
3. Varias referencias cortan **antes** del golpe (anticipación): `adelanto_cuadros` 1–2 en planos lentos.
4. El texto se dimensiona en % de la altura: 1–1.6 % para rótulos y tableros, 1.4 % para etiquetas, 1.9–2 % para subtítulos, 3 % para la etiqueta grande del recap.
5. Los cierres que más se comparten: foto grupal (comunidad) o pregunta directa (comentarios).

## Qué no se copia

Letras de canciones, monólogos de películas o series, clips con derechos (F5-10, F5-12, F5-15 usan material de terceros), marcas y logotipos de las cuentas.
