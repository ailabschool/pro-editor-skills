# Cómo suenan los reels de referencia

Medido el 25 de diciembre de 2026 en 10 reels (326 s, 394 cortes), con el audio completo, sin separar pistas. Los datos de efectos vienen de otra medición del repo, la de 30 videos con la voz separada: [SONIDO.md](../hipercorte-editorial/SONIDO.md). **Nadie escuchó estos reels para escribir esto: son números.** No guardamos su audio.

## Las medidas

| Reel | Dura | Cortes | Volumen | Rango | Pico real | Llega a su nivel en | Cortes en un golpe (al azar) | Último segundo |
|---|---|---|---|---|---|---|---|---|
| DS5JwJEjAAD | 8.5 s | 0 | −14.1 | 1.0 | −0.8 | 0.13 s | – | +0.3 dB |
| DXB-_QLCAEs | 13.9 s | 48 | −14.1 | 4.6 | −3.8 | 0 s | 56 % (66) | −5.4 dB |
| DdwyJtRKnIk | 33.1 s | 20 | −14.1 | 4.5 | −0.5 | 0.26 s | 85 % (88) | −1.7 dB |
| De9p0GAKVAV | 30.1 s | 25 | −14.2 | 5.2 | +4.3 | 0.62 s | 64 % (57) | −7.2 dB |
| DfFjNVpIR1A | 11.0 s | 12 | −14.1 | 0.6 | −5.3 | 0 s | 58 % (61) | +1.1 dB |
| DfnpMzdP3nC | 54.1 s | 37 | −14.1 | 5.2 | 0.0 | 0 s | 51 % (48) | +3.2 dB |
| Dfph8HIJt_d | 25.6 s | 88 | −14.1 | 3.8 | −1.2 | 0.04 s | 68 % (65) | −5.4 dB |
| DgiUvTtNNJ- | 41.8 s | 21 | −14.1 | 2.5 | +0.3 | 0 s | 48 % (44) | calla 3.6 s antes |
| Dgkd_jJS0pW | 46.5 s | 59 | −14.2 | 2.5 | +0.7 | 0.08 s | 54 % (54) | −2.7 dB |
| DgrNN8aPHGM | 61.2 s | 84 | −14.1 | 3.6 | −0.5 | 0.15 s | 63 % (58) | −8.5 dB |

Volumen en LUFS, rango en LU, pico en dBTP. Los niveles del cierre se comparan con la mediana de todo el reel. «Al azar» es lo que daría mover los mismos cortes a cualquier sitio de la misma música: sin ese número, el porcentaje engaña.

## Qué se saca de ahí

1. **Todos están a −14.1 o −14.2 LUFS.** Es el volumen al que entrega Instagram, no necesariamente el del editor. Entrega a −14 y no te lo cambian.
2. **El gancho entra de inmediato.** Nueve de diez llegan a su volumen antes de 0.3 s; cuatro, desde el primer cuadro. No hay fundido de entrada.
3. **El rango es corto:** mediana de 3.7 LU. En una pieza muda, donde el silencio cuenta algo, 5 a 8 funciona; más que eso se pierde en el celular.
4. **Casi nadie corta al compás.** Los cortes caen en un golpe de la música lo mismo que al azar (61 % contra 60 % de promedio). En 30 videos medidos aparte pasó igual: van con la voz. En una pieza sin voz sí conviene: es lo único que amarra la imagen.
5. **El cierre se corta, no se funde.** En ocho de diez hay sonido hasta la última décima. Los que bajan, bajan entre 5 y 9 dB en el último segundo.
6. **El barrido empieza unos 190 ms antes y su punto más alto cae en el corte** (+1 ms). El impacto cae 7 ms antes. Un barrido que empieza en el corte llega tarde.
7. **Alrededor de un efecto por segundo** (68 por minuto), casi todos muy por debajo de la voz. Dos de cada tres cortes secos no llevan nada.
8. **Callan poco y con intención:** 2.3 paros por minuto, de 0.32 s, antes de la frase que importa.

## Las reglas que usa `kit/sonoriza.py`

| Regla | Valor |
|---|---|
| Entrega | −14 LUFS, pico real de −1.5 dB o menos |
| Efectos | 0.5 a 1.7 por segundo; uno cada dos o tres cortes |
| Repetición | el mismo efecto no vuelve antes de 1 s, salvo que la imagen repita (teclas, tiras, ventanas) |
| Golpe | en el corte o hasta 10 ms después; el barrido empieza de 100 a 250 ms antes |
| Velocidad de la pista | entre 0.96 y 1.04; si no cae, busca otro tramo |
| Silencio | uno o dos por pieza, justo antes del golpe principal |
| Grave | todo golpe por debajo de 100 Hz lleva encima algo que se oiga en un celular |
| Campanas y tonos | en la tonalidad de la música: `vel` 1.0595 sube un semitono |

## Lo que falta

- No se separaron efectos y música de estos diez, así que aquí no hay efectos por segundo de cada reel: se usa la medición de los 30.
- Un ataque de la música y un efecto encima se ven igual en la mezcla.
- Que algo suene bien solo lo decide alguien escuchando.
