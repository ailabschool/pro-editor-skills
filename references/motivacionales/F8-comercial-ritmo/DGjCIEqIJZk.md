# F8-comercial-ritmo · DGjCIEqIJZk
- Enlace: https://www.instagram.com/reel/DGjCIEqIJZk/
- Nota del encargo: texto recurrente y montaje al beat
- Duración: None s · Vistas: None · Likes: 155905

## Diagnóstico

- 30.07 s, 9:16, 29.97 fps. 21 planos, media 1.43 s.
## Gancho 0–3 s
Negro con la frase fija pequeña ("work harder.") y voz de discurso "nadie va a venir" (parafraseado); a 0.77 s espalda con capucha a contraluz.
## Desarrollo
0–14 s: plano / negro / plano mientras habla la voz. 14 s: entra beat ~89 bpm y los cortes se aceleran a 1-2 s.
## Cierre
Vuelve a la espalda con logo sentada (espejo del inicio).
## Texto
Dos palabras minúsculas con punto, sans tipo Inter Medium, blanco, ~3 % del alto, centro exacto, fijas los 30 s.
## Imagen
Gym oscuro, contraluces, piel cálida; sin efectos.
## Sonido
Discurso motivacional (de terceros) + beat. Negros coinciden con pausas de la voz.
## Por qué funciona
El mantra fijo hace de la pieza un recordatorio que la gente guarda.
## Copiable / no
Copiable: mantra fijo, negros de respiro, cambio voz→beat. No: discurso, música.

## Técnicas

```json
{
 "video": "DGjCIEqIJZk",
 "familia": "F8-comercial-ritmo",
 "techniques": [
  {
   "nombre": "texto recurrente fijo",
   "categoria": "texto",
   "t_inicio": 0.0,
   "t_fin": 30.0,
   "descripcion": "La misma frase de dos palabras en minúsculas, blanca y pequeña, fija al centro durante todo el video.",
   "como_replicar": "Sans (Inter Medium) 3 % del alto, #FFFFFF, centro exacto, sin animación.",
   "copiable": true
  },
  {
   "nombre": "tarjetas negras de respiro",
   "categoria": "ritmo",
   "t_inicio": 0.0,
   "t_fin": 14.0,
   "descripcion": "Negros de ~0.8 s intercalados con planos durante el discurso.",
   "como_replicar": "Alternar plano 2-3 s / negro 0.8 s mientras habla la voz.",
   "copiable": true
  },
  {
   "nombre": "voz de discurso y luego beat",
   "categoria": "sonido",
   "t_inicio": 0.0,
   "t_fin": 30.0,
   "descripcion": "Primera mitad: discurso motivacional; segunda: música con beat, cortes cada 2-4 tiempos.",
   "como_replicar": "Voz 0-14 s con pausas; a 14 s entra beat y los cortes pasan al beat.",
   "copiable": true
  },
  {
   "nombre": "cierre en espejo",
   "categoria": "estructura",
   "t_inicio": 27.0,
   "t_fin": 30.0,
   "descripcion": "Termina con la espalda con logo como al inicio: loop.",
   "como_replicar": "Mismo encuadre al principio y al final.",
   "copiable": true
  }
 ]
}
```

## EDL

```json
{
 "video": "DGjCIEqIJZk",
 "duracion_s": 30.03,
 "resolucion": "1080x1920",
 "fps": 29.97,
 "formato": "9:16",
 "n_planos": 21,
 "dur_media_plano_s": 1.43,
 "metodo": "cortes por diferencia estructural cuadro a cuadro + similitud antes/después (descarta destellos); segmentos descritos a mano desde hojas de contacto",
 "planos": [
  {
   "n": 1,
   "inicio": 0.0,
   "fin": 0.767,
   "dur": 0.767,
   "imagen": "negro con texto chico",
   "camara": "—",
   "texto_en_pantalla": "work harder.",
   "audio": "voz de discurso empieza",
   "transicion_entrada": "inicio"
  },
  {
   "n": 2,
   "inicio": 0.767,
   "fin": 3.437,
   "dur": 2.67,
   "imagen": "espalda con capucha en el gym, contraluz",
   "camara": "quieta",
   "texto_en_pantalla": "work harder.",
   "audio": "voz",
   "transicion_entrada": "destello/flash"
  },
  {
   "n": 3,
   "inicio": 3.437,
   "fin": 4.238,
   "dur": 0.801,
   "imagen": "negro",
   "camara": "—",
   "texto_en_pantalla": "work harder.",
   "audio": "voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 4,
   "inicio": 4.238,
   "fin": 5.472,
   "dur": 1.234,
   "imagen": "atleta con audífonos gritando en máquina",
   "camara": "frontal",
   "texto_en_pantalla": "work harder.",
   "audio": "voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 5,
   "inicio": 5.472,
   "fin": 6.34,
   "dur": 0.868,
   "imagen": "atleta con audífonos gritando en máquina",
   "camara": "frontal",
   "texto_en_pantalla": "work harder.",
   "audio": "voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 6,
   "inicio": 6.34,
   "fin": 7.107,
   "dur": 0.767,
   "imagen": "negro",
   "camara": "—",
   "texto_en_pantalla": "work harder.",
   "audio": "voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 7,
   "inicio": 7.107,
   "fin": 8.375,
   "dur": 1.268,
   "imagen": "atleta en camiseta de tirantes, remo y aperturas",
   "camara": "lateral",
   "texto_en_pantalla": "work harder.",
   "audio": "voz",
   "transicion_entrada": "destello/flash"
  },
  {
   "n": 8,
   "inicio": 8.375,
   "fin": 10.043,
   "dur": 1.668,
   "imagen": "atleta en camiseta de tirantes, remo y aperturas",
   "camara": "lateral",
   "texto_en_pantalla": "work harder.",
   "audio": "voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 9,
   "inicio": 10.043,
   "fin": 10.811,
   "dur": 0.768,
   "imagen": "negro",
   "camara": "—",
   "texto_en_pantalla": "work harder.",
   "audio": "voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 10,
   "inicio": 10.811,
   "fin": 13.213,
   "dur": 2.402,
   "imagen": "grupo gritando en rack rojo",
   "camara": "abierta",
   "texto_en_pantalla": "work harder.",
   "audio": "voz remata",
   "transicion_entrada": "destello/flash"
  },
  {
   "n": 11,
   "inicio": 13.213,
   "fin": 13.981,
   "dur": 0.768,
   "imagen": "negro",
   "camara": "—",
   "texto_en_pantalla": "work harder.",
   "audio": "silencio / transición a música",
   "transicion_entrada": "corte"
  },
  {
   "n": 12,
   "inicio": 13.981,
   "fin": 14.882,
   "dur": 0.901,
   "imagen": "espalda con logo, perfil con gorra",
   "camara": "close-up",
   "texto_en_pantalla": "work harder.",
   "audio": "beat entra",
   "transicion_entrada": "destello/flash"
  },
  {
   "n": 13,
   "inicio": 14.882,
   "fin": 15.849,
   "dur": 0.967,
   "imagen": "espalda con logo, perfil con gorra",
   "camara": "close-up",
   "texto_en_pantalla": "work harder.",
   "audio": "beat entra",
   "transicion_entrada": "destello/flash"
  },
  {
   "n": 14,
   "inicio": 15.849,
   "fin": 16.683,
   "dur": 0.834,
   "imagen": "espalda con logo, perfil con gorra",
   "camara": "close-up",
   "texto_en_pantalla": "work harder.",
   "audio": "beat entra",
   "transicion_entrada": "corte"
  },
  {
   "n": 15,
   "inicio": 16.683,
   "fin": 18.752,
   "dur": 2.069,
   "imagen": "contraluz en ventana, chico gritando",
   "camara": "media",
   "texto_en_pantalla": "work harder.",
   "audio": "beat",
   "transicion_entrada": "corte"
  },
  {
   "n": 16,
   "inicio": 18.752,
   "fin": 20.354,
   "dur": 1.602,
   "imagen": "jalón, físico de frente, atleta con audífonos",
   "camara": "variada",
   "texto_en_pantalla": "work harder.",
   "audio": "beat a ~89 bpm (corchea)",
   "transicion_entrada": "corte"
  },
  {
   "n": 17,
   "inicio": 20.354,
   "fin": 21.855,
   "dur": 1.501,
   "imagen": "jalón, físico de frente, atleta con audífonos",
   "camara": "variada",
   "texto_en_pantalla": "work harder.",
   "audio": "beat a ~89 bpm (corchea)",
   "transicion_entrada": "corte"
  },
  {
   "n": 18,
   "inicio": 21.855,
   "fin": 23.49,
   "dur": 1.635,
   "imagen": "jalón, físico de frente, atleta con audífonos",
   "camara": "variada",
   "texto_en_pantalla": "work harder.",
   "audio": "beat a ~89 bpm (corchea)",
   "transicion_entrada": "corte"
  },
  {
   "n": 19,
   "inicio": 23.49,
   "fin": 25.292,
   "dur": 1.802,
   "imagen": "perfil de chico concentrado, físico en el espejo",
   "camara": "close-up",
   "texto_en_pantalla": "work harder.",
   "audio": "beat",
   "transicion_entrada": "corte"
  },
  {
   "n": 20,
   "inicio": 25.292,
   "fin": 26.96,
   "dur": 1.668,
   "imagen": "perfil de chico concentrado, físico en el espejo",
   "camara": "close-up",
   "texto_en_pantalla": "work harder.",
   "audio": "beat",
   "transicion_entrada": "corte"
  },
  {
   "n": 21,
   "inicio": 26.96,
   "fin": 30.03,
   "dur": 3.07,
   "imagen": "espalda con logo sentada en banco (vuelve al inicio)",
   "camara": "trasera, quieta",
   "texto_en_pantalla": "work harder.",
   "audio": "beat sigue",
   "transicion_entrada": "corte"
  }
 ]
}
```
