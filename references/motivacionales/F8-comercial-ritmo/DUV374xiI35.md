# F8-comercial-ritmo · DUV374xiI35
- Enlace: https://www.instagram.com/reel/DUV374xiI35/
- Nota del encargo: el sonido marca el ritmo antes de la imagen
- Duración: None s · Vistas: None · Likes: 20914

## Diagnóstico

- 60.05 s, 9:16, 24 fps. 81 planos, media 0.74 s (2 cuadros a 4.6 s).
## Gancho 0–3 s
Piernas en penumbra; el chasquido de tacos y la voz ("se oye antes de verse", parafraseado) llegan antes de que se revele la atleta (primer rostro a 2.88 s).
## Desarrollo
Voz grave en frases de 2-4 palabras con silencios; cada bloque se abre con el SFX firma (clic). Ráfaga de cortes de 2-3 cuadros a 28.5–30.6 s.
## Remate / cierre
Frase final "es una advertencia" (parafraseado), boca con logo, negro 1 s y logo blanco.
## Texto
Prácticamente ninguno; logo al final.
## Imagen
Teal oscuro, negros profundos, acento único verde neón en tacos y guantes; luz dura lateral; confeti, niebla, motion blur.
## Sonido
Voz grave pausada, SFX firma repetido, música que crece; ~22 % de cortes en golpe (los cortes siguen la voz y el SFX, no un beat).
## Por qué funciona
El sonido se vuelve marca; tono de amenaza que fans comparten como himno.
## Copiable / no
Copiable: SFX firma, audio adelantado, acento neón. No: voz, marca, metraje.

## Técnicas

```json
{
 "video": "DUV374xiI35",
 "familia": "F8-comercial-ritmo",
 "techniques": [
  {
   "nombre": "sonido antes de la imagen",
   "categoria": "sonido",
   "t_inicio": 0.0,
   "t_fin": 2.9,
   "descripcion": "La voz y el chasquido de tacos se oyen antes de ver a la atleta; la imagen tarda en revelar.",
   "como_replicar": "Empezar el SFX firma 0.3-1.0 s antes del primer plano revelador; voz sobre penumbra.",
   "copiable": true
  },
  {
   "nombre": "SFX firma como puntuación",
   "categoria": "sonido",
   "t_inicio": 6.0,
   "t_fin": 58.0,
   "descripcion": "Un mismo sonido (clic seco) se repite como motivo y marca los cambios de bloque.",
   "como_replicar": "Elegir 1 SFX corto (<120 ms) y repetirlo 4-6 veces en momentos clave.",
   "copiable": true
  },
  {
   "nombre": "acento verde neon",
   "categoria": "color",
   "t_inicio": 0.0,
   "t_fin": 60.0,
   "descripcion": "Gradación teal oscura; solo tacos y guantes en verde neón.",
   "como_replicar": "Sombras #0B1E22, saturación 60 %; dejar verde 90-150° a 100 %.",
   "copiable": true
  },
  {
   "nombre": "logo en la piel o boca",
   "categoria": "imagen",
   "t_inicio": 8.25,
   "t_fin": 57.0,
   "descripcion": "El logo aparece en elementos del atleta (dentadura) y en fundido.",
   "como_replicar": "Plano macro con logo integrado como remate.",
   "copiable": true
  },
  {
   "nombre": "voz grave pausada",
   "categoria": "sonido",
   "t_inicio": 1.4,
   "t_fin": 58.4,
   "descripcion": "Narración baja, frases de 2-4 palabras con silencios de 1-2 s.",
   "como_replicar": "Voz con pitch -2 st, compresión 4:1, pausas 0.8-2 s.",
   "copiable": true
  },
  {
   "nombre": "rafagas en clímax",
   "categoria": "ritmo",
   "t_inicio": 28.5,
   "t_fin": 30.6,
   "descripcion": "Cortes de 2-3 cuadros (0.08-0.12 s) en clímax.",
   "como_replicar": "Ráfaga de 8-12 planos de 2-3 cuadros.",
   "copiable": true
  },
  {
   "nombre": "cierre logo en negro con silencio",
   "categoria": "estructura",
   "t_inicio": 57.2,
   "t_fin": 60.0,
   "descripcion": "1 s negro y logo blanco pequeño.",
   "como_replicar": "Negro 0.5-1 s, logo 6 % del ancho 1.5 s.",
   "copiable": true
  }
 ]
}
```

## EDL

```json
{
 "video": "DUV374xiI35",
 "duracion_s": 60.04,
 "resolucion": "1080x1920",
 "fps": 24.0,
 "formato": "9:16",
 "n_planos": 81,
 "dur_media_plano_s": 0.74,
 "metodo": "cortes por diferencia estructural cuadro a cuadro + similitud antes/después (descarta destellos); segmentos descritos a mano desde hojas de contacto",
 "planos": [
  {
   "n": 1,
   "inicio": 0.0,
   "fin": 2.833,
   "dur": 2.833,
   "imagen": "piernas y botas en penumbra; aparecen tacos verde neón",
   "camara": "baja",
   "texto_en_pantalla": null,
   "audio": "el chasquido de tacos y la voz llegan antes de ver a la atleta",
   "transicion_entrada": "inicio"
  },
  {
   "n": 2,
   "inicio": 2.833,
   "fin": 5.958,
   "dur": 3.125,
   "imagen": "rostros de atletas en penumbra, luz dura lateral",
   "camara": "close-up",
   "texto_en_pantalla": null,
   "audio": "voz grave",
   "transicion_entrada": "corte"
  },
  {
   "n": 3,
   "inicio": 5.958,
   "fin": 7.333,
   "dur": 1.375,
   "imagen": "atleta caminando con capa en túnel",
   "camara": "frontal",
   "texto_en_pantalla": null,
   "audio": "click (golpe seco)",
   "transicion_entrada": "corte"
  },
  {
   "n": 4,
   "inicio": 7.333,
   "fin": 7.625,
   "dur": 0.292,
   "imagen": "boca con grillz, gesto rudo; logo se funde y destello blanco",
   "camara": "macro",
   "texto_en_pantalla": null,
   "audio": "golpe + destello",
   "transicion_entrada": "corte"
  },
  {
   "n": 5,
   "inicio": 7.625,
   "fin": 8.292,
   "dur": 0.667,
   "imagen": "boca con grillz, gesto rudo; logo se funde y destello blanco",
   "camara": "macro",
   "texto_en_pantalla": null,
   "audio": "golpe + destello",
   "transicion_entrada": "corte"
  },
  {
   "n": 6,
   "inicio": 8.292,
   "fin": 8.458,
   "dur": 0.166,
   "imagen": "boca con grillz, gesto rudo; logo se funde y destello blanco",
   "camara": "macro",
   "texto_en_pantalla": null,
   "audio": "golpe + destello",
   "transicion_entrada": "destello/flash"
  },
  {
   "n": 7,
   "inicio": 8.458,
   "fin": 8.625,
   "dur": 0.167,
   "imagen": "taco verde neón en negro",
   "camara": "producto",
   "texto_en_pantalla": null,
   "audio": "golpe",
   "transicion_entrada": "destello/flash"
  },
  {
   "n": 8,
   "inicio": 8.625,
   "fin": 9.875,
   "dur": 1.25,
   "imagen": "taco verde neón en negro",
   "camara": "producto",
   "texto_en_pantalla": null,
   "audio": "golpe",
   "transicion_entrada": "destello/flash"
  },
  {
   "n": 9,
   "inicio": 9.875,
   "fin": 10.0,
   "dur": 0.125,
   "imagen": "taco verde neón en negro",
   "camara": "producto",
   "texto_en_pantalla": null,
   "audio": "golpe",
   "transicion_entrada": "destello/flash"
  },
  {
   "n": 10,
   "inicio": 10.0,
   "fin": 14.208,
   "dur": 4.208,
   "imagen": "contrapicado de atleta con guantes verdes",
   "camara": "contrapicado, push",
   "texto_en_pantalla": null,
   "audio": "voz",
   "transicion_entrada": "destello/flash"
  },
  {
   "n": 11,
   "inicio": 14.208,
   "fin": 14.625,
   "dur": 0.417,
   "imagen": "contrapicado de atleta con guantes verdes",
   "camara": "contrapicado, push",
   "texto_en_pantalla": null,
   "audio": "voz",
   "transicion_entrada": "flash invertido"
  },
  {
   "n": 12,
   "inicio": 14.625,
   "fin": 15.167,
   "dur": 0.542,
   "imagen": "jugada: atleta con balón, lentes, cámara rápida",
   "camara": "handheld",
   "texto_en_pantalla": null,
   "audio": "voz + golpes",
   "transicion_entrada": "destello/flash"
  },
  {
   "n": 13,
   "inicio": 15.167,
   "fin": 16.375,
   "dur": 1.208,
   "imagen": "jugada: atleta con balón, lentes, cámara rápida",
   "camara": "handheld",
   "texto_en_pantalla": null,
   "audio": "voz + golpes",
   "transicion_entrada": "corte"
  },
  {
   "n": 14,
   "inicio": 16.375,
   "fin": 16.583,
   "dur": 0.208,
   "imagen": "jugada: atleta con balón, lentes, cámara rápida",
   "camara": "handheld",
   "texto_en_pantalla": null,
   "audio": "voz + golpes",
   "transicion_entrada": "corte"
  },
  {
   "n": 15,
   "inicio": 16.583,
   "fin": 16.917,
   "dur": 0.334,
   "imagen": "jugada: atleta con balón, lentes, cámara rápida",
   "camara": "handheld",
   "texto_en_pantalla": null,
   "audio": "voz + golpes",
   "transicion_entrada": "corte"
  },
  {
   "n": 16,
   "inicio": 16.917,
   "fin": 17.375,
   "dur": 0.458,
   "imagen": "jugada: atleta con balón, lentes, cámara rápida",
   "camara": "handheld",
   "texto_en_pantalla": null,
   "audio": "voz + golpes",
   "transicion_entrada": "corte"
  },
  {
   "n": 17,
   "inicio": 17.375,
   "fin": 17.792,
   "dur": 0.417,
   "imagen": "jugada: atleta con balón, lentes, cámara rápida",
   "camara": "handheld",
   "texto_en_pantalla": null,
   "audio": "voz + golpes",
   "transicion_entrada": "corte"
  },
  {
   "n": 18,
   "inicio": 17.792,
   "fin": 19.833,
   "dur": 2.041,
   "imagen": "jugada: atleta con balón, lentes, cámara rápida",
   "camara": "handheld",
   "texto_en_pantalla": null,
   "audio": "voz + golpes",
   "transicion_entrada": "corte"
  },
  {
   "n": 19,
   "inicio": 19.833,
   "fin": 21.583,
   "dur": 1.75,
   "imagen": "jugada: atleta con balón, lentes, cámara rápida",
   "camara": "handheld",
   "texto_en_pantalla": null,
   "audio": "voz + golpes",
   "transicion_entrada": "corte"
  },
  {
   "n": 20,
   "inicio": 21.583,
   "fin": 21.667,
   "dur": 0.084,
   "imagen": "jugada: atleta con balón, lentes, cámara rápida",
   "camara": "handheld",
   "texto_en_pantalla": null,
   "audio": "voz + golpes",
   "transicion_entrada": "destello/flash"
  },
  {
   "n": 21,
   "inicio": 21.667,
   "fin": 22.292,
   "dur": 0.625,
   "imagen": "jugada: atleta con balón, lentes, cámara rápida",
   "camara": "handheld",
   "texto_en_pantalla": null,
   "audio": "voz + golpes",
   "transicion_entrada": "destello/flash"
  },
  {
   "n": 22,
   "inicio": 22.292,
   "fin": 22.75,
   "dur": 0.458,
   "imagen": "jugada: atleta con balón, lentes, cámara rápida",
   "camara": "handheld",
   "texto_en_pantalla": null,
   "audio": "voz + golpes",
   "transicion_entrada": "destello/flash"
  },
  {
   "n": 23,
   "inicio": 22.75,
   "fin": 23.0,
   "dur": 0.25,
   "imagen": "atleta con velo blanco en estadio con confeti",
   "camara": "abierta",
   "texto_en_pantalla": null,
   "audio": "música crece",
   "transicion_entrada": "corte"
  },
  {
   "n": 24,
   "inicio": 23.0,
   "fin": 23.833,
   "dur": 0.833,
   "imagen": "atleta con velo blanco en estadio con confeti",
   "camara": "abierta",
   "texto_en_pantalla": null,
   "audio": "música crece",
   "transicion_entrada": "corte"
  },
  {
   "n": 25,
   "inicio": 23.833,
   "fin": 24.875,
   "dur": 1.042,
   "imagen": "atleta con velo blanco en estadio con confeti",
   "camara": "abierta",
   "texto_en_pantalla": null,
   "audio": "música crece",
   "transicion_entrada": "destello/flash"
  },
  {
   "n": 26,
   "inicio": 24.875,
   "fin": 26.125,
   "dur": 1.25,
   "imagen": "atleta con velo blanco en estadio con confeti",
   "camara": "abierta",
   "texto_en_pantalla": null,
   "audio": "música crece",
   "transicion_entrada": "corte"
  },
  {
   "n": 27,
   "inicio": 26.125,
   "fin": 27.042,
   "dur": 0.917,
   "imagen": "atleta con velo blanco en estadio con confeti",
   "camara": "abierta",
   "texto_en_pantalla": null,
   "audio": "música crece",
   "transicion_entrada": "corte"
  },
  {
   "n": 28,
   "inicio": 27.042,
   "fin": 27.583,
   "dur": 0.541,
   "imagen": "piernas, tacos, carrera con motion blur",
   "camara": "baja",
   "texto_en_pantalla": null,
   "audio": "voz: el sonido cambia",
   "transicion_entrada": "corte"
  },
  {
   "n": 29,
   "inicio": 27.583,
   "fin": 28.542,
   "dur": 0.959,
   "imagen": "piernas, tacos, carrera con motion blur",
   "camara": "baja",
   "texto_en_pantalla": null,
   "audio": "voz: el sonido cambia",
   "transicion_entrada": "corte"
  },
  {
   "n": 30,
   "inicio": 28.542,
   "fin": 28.625,
   "dur": 0.083,
   "imagen": "piernas, tacos, carrera con motion blur",
   "camara": "baja",
   "texto_en_pantalla": null,
   "audio": "voz: el sonido cambia",
   "transicion_entrada": "corte"
  },
  {
   "n": 31,
   "inicio": 28.625,
   "fin": 28.875,
   "dur": 0.25,
   "imagen": "piernas, tacos, carrera con motion blur",
   "camara": "baja",
   "texto_en_pantalla": null,
   "audio": "voz: el sonido cambia",
   "transicion_entrada": "corte"
  },
  {
   "n": 32,
   "inicio": 28.875,
   "fin": 28.958,
   "dur": 0.083,
   "imagen": "piernas, tacos, carrera con motion blur",
   "camara": "baja",
   "texto_en_pantalla": null,
   "audio": "voz: el sonido cambia",
   "transicion_entrada": "corte"
  },
  {
   "n": 33,
   "inicio": 28.958,
   "fin": 29.042,
   "dur": 0.084,
   "imagen": "piernas, tacos, carrera con motion blur",
   "camara": "baja",
   "texto_en_pantalla": null,
   "audio": "voz: el sonido cambia",
   "transicion_entrada": "corte"
  },
  {
   "n": 34,
   "inicio": 29.042,
   "fin": 29.375,
   "dur": 0.333,
   "imagen": "piernas, tacos, carrera con motion blur",
   "camara": "baja",
   "texto_en_pantalla": null,
   "audio": "voz: el sonido cambia",
   "transicion_entrada": "corte"
  },
  {
   "n": 35,
   "inicio": 29.375,
   "fin": 29.458,
   "dur": 0.083,
   "imagen": "piernas, tacos, carrera con motion blur",
   "camara": "baja",
   "texto_en_pantalla": null,
   "audio": "voz: el sonido cambia",
   "transicion_entrada": "corte"
  },
  {
   "n": 36,
   "inicio": 29.458,
   "fin": 29.583,
   "dur": 0.125,
   "imagen": "piernas, tacos, carrera con motion blur",
   "camara": "baja",
   "texto_en_pantalla": null,
   "audio": "voz: el sonido cambia",
   "transicion_entrada": "corte"
  },
  {
   "n": 37,
   "inicio": 29.583,
   "fin": 29.667,
   "dur": 0.084,
   "imagen": "piernas, tacos, carrera con motion blur",
   "camara": "baja",
   "texto_en_pantalla": null,
   "audio": "voz: el sonido cambia",
   "transicion_entrada": "destello/flash"
  },
  {
   "n": 38,
   "inicio": 29.667,
   "fin": 29.875,
   "dur": 0.208,
   "imagen": "piernas, tacos, carrera con motion blur",
   "camara": "baja",
   "texto_en_pantalla": null,
   "audio": "voz: el sonido cambia",
   "transicion_entrada": "destello/flash"
  },
  {
   "n": 39,
   "inicio": 29.875,
   "fin": 30.125,
   "dur": 0.25,
   "imagen": "piernas, tacos, carrera con motion blur",
   "camara": "baja",
   "texto_en_pantalla": null,
   "audio": "voz: el sonido cambia",
   "transicion_entrada": "corte"
  },
  {
   "n": 40,
   "inicio": 30.125,
   "fin": 30.333,
   "dur": 0.208,
   "imagen": "piernas, tacos, carrera con motion blur",
   "camara": "baja",
   "texto_en_pantalla": null,
   "audio": "voz: el sonido cambia",
   "transicion_entrada": "corte"
  },
  {
   "n": 41,
   "inicio": 30.333,
   "fin": 30.5,
   "dur": 0.167,
   "imagen": "piernas, tacos, carrera con motion blur",
   "camara": "baja",
   "texto_en_pantalla": null,
   "audio": "voz: el sonido cambia",
   "transicion_entrada": "corte"
  },
  {
   "n": 42,
   "inicio": 30.5,
   "fin": 30.583,
   "dur": 0.083,
   "imagen": "piernas, tacos, carrera con motion blur",
   "camara": "baja",
   "texto_en_pantalla": null,
   "audio": "voz: el sonido cambia",
   "transicion_entrada": "corte"
  },
  {
   "n": 43,
   "inicio": 30.583,
   "fin": 31.458,
   "dur": 0.875,
   "imagen": "piernas, tacos, carrera con motion blur",
   "camara": "baja",
   "texto_en_pantalla": null,
   "audio": "voz: el sonido cambia",
   "transicion_entrada": "corte"
  },
  {
   "n": 44,
   "inicio": 31.458,
   "fin": 32.417,
   "dur": 0.959,
   "imagen": "piernas, tacos, carrera con motion blur",
   "camara": "baja",
   "texto_en_pantalla": null,
   "audio": "voz: el sonido cambia",
   "transicion_entrada": "corte"
  },
  {
   "n": 45,
   "inicio": 32.417,
   "fin": 32.5,
   "dur": 0.083,
   "imagen": "piernas, tacos, carrera con motion blur",
   "camara": "baja",
   "texto_en_pantalla": null,
   "audio": "voz: el sonido cambia",
   "transicion_entrada": "corte"
  },
  {
   "n": 46,
   "inicio": 32.5,
   "fin": 32.75,
   "dur": 0.25,
   "imagen": "piernas, tacos, carrera con motion blur",
   "camara": "baja",
   "texto_en_pantalla": null,
   "audio": "voz: el sonido cambia",
   "transicion_entrada": "corte"
  },
  {
   "n": 47,
   "inicio": 32.75,
   "fin": 32.833,
   "dur": 0.083,
   "imagen": "piernas, tacos, carrera con motion blur",
   "camara": "baja",
   "texto_en_pantalla": null,
   "audio": "voz: el sonido cambia",
   "transicion_entrada": "corte"
  },
  {
   "n": 48,
   "inicio": 32.833,
   "fin": 33.375,
   "dur": 0.542,
   "imagen": "piernas, tacos, carrera con motion blur",
   "camara": "baja",
   "texto_en_pantalla": null,
   "audio": "voz: el sonido cambia",
   "transicion_entrada": "corte"
  },
  {
   "n": 49,
   "inicio": 33.375,
   "fin": 36.125,
   "dur": 2.75,
   "imagen": "carrera nocturna en niebla",
   "camara": "tracking",
   "texto_en_pantalla": null,
   "audio": "golpes",
   "transicion_entrada": "destello/flash"
  },
  {
   "n": 50,
   "inicio": 36.125,
   "fin": 37.25,
   "dur": 1.125,
   "imagen": "carrera nocturna en niebla",
   "camara": "tracking",
   "texto_en_pantalla": null,
   "audio": "golpes",
   "transicion_entrada": "destello/flash"
  },
  {
   "n": 51,
   "inicio": 37.25,
   "fin": 41.917,
   "dur": 4.667,
   "imagen": "estadio desde el aire, siluetas en el túnel",
   "camara": "dron / contraluz",
   "texto_en_pantalla": null,
   "audio": "voz grave",
   "transicion_entrada": "destello/flash"
  },
  {
   "n": 52,
   "inicio": 41.917,
   "fin": 43.875,
   "dur": 1.958,
   "imagen": "estadio desde el aire, siluetas en el túnel",
   "camara": "dron / contraluz",
   "texto_en_pantalla": null,
   "audio": "voz grave",
   "transicion_entrada": "destello/flash"
  },
  {
   "n": 53,
   "inicio": 43.875,
   "fin": 44.833,
   "dur": 0.958,
   "imagen": "estadio desde el aire, siluetas en el túnel",
   "camara": "dron / contraluz",
   "texto_en_pantalla": null,
   "audio": "voz grave",
   "transicion_entrada": "corte"
  },
  {
   "n": 54,
   "inicio": 44.833,
   "fin": 44.958,
   "dur": 0.125,
   "imagen": "estadio desde el aire, siluetas en el túnel",
   "camara": "dron / contraluz",
   "texto_en_pantalla": null,
   "audio": "voz grave",
   "transicion_entrada": "destello/flash"
  },
  {
   "n": 55,
   "inicio": 44.958,
   "fin": 45.083,
   "dur": 0.125,
   "imagen": "estadio desde el aire, siluetas en el túnel",
   "camara": "dron / contraluz",
   "texto_en_pantalla": null,
   "audio": "voz grave",
   "transicion_entrada": "destello/flash"
  },
  {
   "n": 56,
   "inicio": 45.083,
   "fin": 45.25,
   "dur": 0.167,
   "imagen": "estadio desde el aire, siluetas en el túnel",
   "camara": "dron / contraluz",
   "texto_en_pantalla": null,
   "audio": "voz grave",
   "transicion_entrada": "corte"
  },
  {
   "n": 57,
   "inicio": 45.25,
   "fin": 45.333,
   "dur": 0.083,
   "imagen": "estadio desde el aire, siluetas en el túnel",
   "camara": "dron / contraluz",
   "texto_en_pantalla": null,
   "audio": "voz grave",
   "transicion_entrada": "corte"
  },
  {
   "n": 58,
   "inicio": 45.333,
   "fin": 45.458,
   "dur": 0.125,
   "imagen": "atleta lista en la línea, equipo saliendo del túnel",
   "camara": "frontal",
   "texto_en_pantalla": null,
   "audio": "subida",
   "transicion_entrada": "corte"
  },
  {
   "n": 59,
   "inicio": 45.458,
   "fin": 47.292,
   "dur": 1.834,
   "imagen": "atleta lista en la línea, equipo saliendo del túnel",
   "camara": "frontal",
   "texto_en_pantalla": null,
   "audio": "subida",
   "transicion_entrada": "corte"
  },
  {
   "n": 60,
   "inicio": 47.292,
   "fin": 48.208,
   "dur": 0.916,
   "imagen": "atleta lista en la línea, equipo saliendo del túnel",
   "camara": "frontal",
   "texto_en_pantalla": null,
   "audio": "subida",
   "transicion_entrada": "corte"
  },
  {
   "n": 61,
   "inicio": 48.208,
   "fin": 48.75,
   "dur": 0.542,
   "imagen": "atleta lista en la línea, equipo saliendo del túnel",
   "camara": "frontal",
   "texto_en_pantalla": null,
   "audio": "subida",
   "transicion_entrada": "corte"
  },
  {
   "n": 62,
   "inicio": 48.75,
   "fin": 48.958,
   "dur": 0.208,
   "imagen": "atleta lista en la línea, equipo saliendo del túnel",
   "camara": "frontal",
   "texto_en_pantalla": null,
   "audio": "subida",
   "transicion_entrada": "corte"
  },
  {
   "n": 63,
   "inicio": 48.958,
   "fin": 49.042,
   "dur": 0.084,
   "imagen": "atleta lista en la línea, equipo saliendo del túnel",
   "camara": "frontal",
   "texto_en_pantalla": null,
   "audio": "subida",
   "transicion_entrada": "corte"
  },
  {
   "n": 64,
   "inicio": 49.042,
   "fin": 49.167,
   "dur": 0.125,
   "imagen": "atleta lista en la línea, equipo saliendo del túnel",
   "camara": "frontal",
   "texto_en_pantalla": null,
   "audio": "subida",
   "transicion_entrada": "corte"
  },
  {
   "n": 65,
   "inicio": 49.167,
   "fin": 49.292,
   "dur": 0.125,
   "imagen": "atleta lista en la línea, equipo saliendo del túnel",
   "camara": "frontal",
   "texto_en_pantalla": null,
   "audio": "subida",
   "transicion_entrada": "corte"
  },
  {
   "n": 66,
   "inicio": 49.292,
   "fin": 49.667,
   "dur": 0.375,
   "imagen": "atleta lista en la línea, equipo saliendo del túnel",
   "camara": "frontal",
   "texto_en_pantalla": null,
   "audio": "subida",
   "transicion_entrada": "corte"
  },
  {
   "n": 67,
   "inicio": 49.667,
   "fin": 51.042,
   "dur": 1.375,
   "imagen": "tacos, jugada, lentes, boca con logo en la dentadura",
   "camara": "macro",
   "texto_en_pantalla": null,
   "audio": "frase final",
   "transicion_entrada": "corte"
  },
  {
   "n": 68,
   "inicio": 51.042,
   "fin": 53.5,
   "dur": 2.458,
   "imagen": "tacos, jugada, lentes, boca con logo en la dentadura",
   "camara": "macro",
   "texto_en_pantalla": null,
   "audio": "frase final",
   "transicion_entrada": "corte"
  },
  {
   "n": 69,
   "inicio": 53.5,
   "fin": 53.792,
   "dur": 0.292,
   "imagen": "tacos, jugada, lentes, boca con logo en la dentadura",
   "camara": "macro",
   "texto_en_pantalla": null,
   "audio": "frase final",
   "transicion_entrada": "corte"
  },
  {
   "n": 70,
   "inicio": 53.792,
   "fin": 54.042,
   "dur": 0.25,
   "imagen": "tacos, jugada, lentes, boca con logo en la dentadura",
   "camara": "macro",
   "texto_en_pantalla": null,
   "audio": "frase final",
   "transicion_entrada": "destello/flash"
  },
  {
   "n": 71,
   "inicio": 54.042,
   "fin": 55.375,
   "dur": 1.333,
   "imagen": "tacos, jugada, lentes, boca con logo en la dentadura",
   "camara": "macro",
   "texto_en_pantalla": null,
   "audio": "frase final",
   "transicion_entrada": "corte"
  },
  {
   "n": 72,
   "inicio": 55.375,
   "fin": 55.583,
   "dur": 0.208,
   "imagen": "tacos, jugada, lentes, boca con logo en la dentadura",
   "camara": "macro",
   "texto_en_pantalla": null,
   "audio": "frase final",
   "transicion_entrada": "destello/flash"
  },
  {
   "n": 73,
   "inicio": 55.583,
   "fin": 55.792,
   "dur": 0.209,
   "imagen": "tacos, jugada, lentes, boca con logo en la dentadura",
   "camara": "macro",
   "texto_en_pantalla": null,
   "audio": "frase final",
   "transicion_entrada": "corte"
  },
  {
   "n": 74,
   "inicio": 55.792,
   "fin": 56.042,
   "dur": 0.25,
   "imagen": "tacos, jugada, lentes, boca con logo en la dentadura",
   "camara": "macro",
   "texto_en_pantalla": null,
   "audio": "frase final",
   "transicion_entrada": "flash invertido"
  },
  {
   "n": 75,
   "inicio": 56.042,
   "fin": 56.167,
   "dur": 0.125,
   "imagen": "tacos, jugada, lentes, boca con logo en la dentadura",
   "camara": "macro",
   "texto_en_pantalla": null,
   "audio": "frase final",
   "transicion_entrada": "destello/flash"
  },
  {
   "n": 76,
   "inicio": 56.167,
   "fin": 56.375,
   "dur": 0.208,
   "imagen": "tacos, jugada, lentes, boca con logo en la dentadura",
   "camara": "macro",
   "texto_en_pantalla": null,
   "audio": "frase final",
   "transicion_entrada": "destello/flash"
  },
  {
   "n": 77,
   "inicio": 56.375,
   "fin": 56.542,
   "dur": 0.167,
   "imagen": "tacos, jugada, lentes, boca con logo en la dentadura",
   "camara": "macro",
   "texto_en_pantalla": null,
   "audio": "frase final",
   "transicion_entrada": "destello/flash"
  },
  {
   "n": 78,
   "inicio": 56.542,
   "fin": 56.667,
   "dur": 0.125,
   "imagen": "tacos, jugada, lentes, boca con logo en la dentadura",
   "camara": "macro",
   "texto_en_pantalla": null,
   "audio": "frase final",
   "transicion_entrada": "destello/flash"
  },
  {
   "n": 79,
   "inicio": 56.667,
   "fin": 56.792,
   "dur": 0.125,
   "imagen": "tacos, jugada, lentes, boca con logo en la dentadura",
   "camara": "macro",
   "texto_en_pantalla": null,
   "audio": "frase final",
   "transicion_entrada": "flash invertido"
  },
  {
   "n": 80,
   "inicio": 56.792,
   "fin": 57.167,
   "dur": 0.375,
   "imagen": "tacos, jugada, lentes, boca con logo en la dentadura",
   "camara": "macro",
   "texto_en_pantalla": null,
   "audio": "frase final",
   "transicion_entrada": "flash invertido"
  },
  {
   "n": 81,
   "inicio": 57.167,
   "fin": 60.042,
   "dur": 2.875,
   "imagen": "negro, logo blanco centrado",
   "camara": "gráfico",
   "texto_en_pantalla": null,
   "audio": "silencio y golpe",
   "transicion_entrada": "corte"
  }
 ]
}
```
