# F1-imagen-quieta-frase · DeRkT_ZR6zO
- Enlace: https://www.instagram.com/reel/DeRkT_ZR6zO/
- Nota del encargo: edit hopecore and the universe said
- Duración: None s · Vistas: None · Likes: 123390

## Diagnóstico


- Duración: 41.8 s · 1916x1078 a 24.0 fps · formato: banda horizontal 16:9 (entre barras en 9:16) con tarjetas negras
- Planos: 7 · duración media 5.97 s (cortes por detección de escena + revisión visual)
- Gancho 0–3 s: negro + «And the universe said…» en fuente pixel: promesa de un mensaje del universo; quien conoce el juego lo reconoce al instante.
- Desarrollo: cinco playas al atardecer con subtítulos de la narración (amor, sueño, despertar). Remate: «tú eres el jugador» y tarjeta negra final «despierta» que se desvanece.
- Texto: pixel, ≈2 % de alto, amarillo pálido #E8E86A, abajo centrado, cambia con cada frase.
- Imagen: 16:9, cámara quieta (Canon), atardeceres cálidos; sin grano añadido; mucho cielo.
- Sonido: piano ambiental + voz narrada calmada; la cola final baja a −45 dB.
- Por qué funciona: nostalgia de videojuego + mensaje de amor universal; se manda a quien jugó de niño.
- Copiable: estructura tarjeta-imágenes-tarjeta, subtítulo en fuente temática, planos iguales. No copiable: el texto del poema, la música, la marca del juego.
- Sub-variante: **banda horizontal + voz + subtítulos temáticos + tarjetas negras** (preset `tarjeta-negra-voz`).

## Técnicas

```json
{
 "video": "DeRkT_ZR6zO",
 "familia": "F1-imagen-quieta-frase",
 "techniques": [
  {
   "nombre": "tarjeta negra de apertura y cierre",
   "categoria": "estructura",
   "t_inicio": 0,
   "t_fin": 41.8,
   "descripcion": "Abre con una frase incompleta en negro («y el universo dijo…») y cierra con una orden en negro; las imágenes van en medio.",
   "como_replicar": "Tarjeta negra 3–4 s al inicio y 6–10 s al final; texto centrado ≈2 % alto; fade-out del texto en 1.5 s al final.",
   "copiable": true
  },
  {
   "nombre": "fuente pixel de videojuego",
   "categoria": "texto",
   "t_inicio": 0,
   "t_fin": 40,
   "descripcion": "Subtítulos en fuente pixel amarilla pálida que evocan el juego de origen y la nostalgia.",
   "como_replicar": "VT323/fuente pixel 40–48 px, #E8E86A, abajo (y≈88 % de la banda), sin caja, cambio por corte con la voz.",
   "copiable": true
  },
  {
   "nombre": "planos de 5.5 s",
   "categoria": "ritmo",
   "t_inicio": 4.25,
   "t_fin": 31.54,
   "descripcion": "Cinco paisajes de playa de duración casi idéntica (5.3–5.8 s).",
   "como_replicar": "Planos iguales de 5–6 s, cortes en el inicio de cada frase de voz.",
   "copiable": true
  },
  {
   "nombre": "texto/voz con derechos",
   "categoria": "sonido",
   "t_inicio": 4.25,
   "t_fin": 31.54,
   "descripcion": "La narración y la música son obras de terceros (poema final de un videojuego y su banda sonora).",
   "como_replicar": "No reutilizar: escribir un monólogo propio y música propia.",
   "copiable": false
  }
 ]
}
```

## EDL

```json
{
 "video": "DeRkT_ZR6zO",
 "duracion_s": 41.82,
 "resolucion": "1916x1078",
 "fps": 24.0,
 "formato": "banda horizontal 16:9 (entre barras en 9:16) con tarjetas negras",
 "planos": [
  {
   "n": 1,
   "inicio": 0.0,
   "fin": 4.25,
   "dur": 4.25,
   "imagen": "tarjeta negra",
   "camara": "—",
   "texto_en_pantalla": "And the universe said...",
   "audio": "silencio → entra música de piano ambiental",
   "transicion_entrada": "inicio en el cuadro 0"
  },
  {
   "n": 2,
   "inicio": 4.25,
   "fin": 9.88,
   "dur": 5.63,
   "imagen": "acantilado verde y playa con barandal",
   "camara": "quieta",
   "texto_en_pantalla": "[subtítulos de la narración en fuente pixel, una frase corta por vez]",
   "audio": "voz narrada suave (texto de un videojuego, con derechos) + piano ambiental",
   "transicion_entrada": "corte"
  },
  {
   "n": 3,
   "inicio": 9.88,
   "fin": 15.67,
   "dur": 5.79,
   "imagen": "pareja en silueta frente a atardecer en la playa",
   "camara": "quieta",
   "texto_en_pantalla": "[subtítulos de la narración en fuente pixel, una frase corta por vez]",
   "audio": "voz narrada suave (texto de un videojuego, con derechos) + piano ambiental",
   "transicion_entrada": "corte"
  },
  {
   "n": 4,
   "inicio": 15.67,
   "fin": 21.38,
   "dur": 5.71,
   "imagen": "playa con acantilados y gente lejos",
   "camara": "quieta",
   "texto_en_pantalla": "[subtítulos de la narración en fuente pixel, una frase corta por vez]",
   "audio": "voz narrada suave (texto de un videojuego, con derechos) + piano ambiental",
   "transicion_entrada": "corte"
  },
  {
   "n": 5,
   "inicio": 21.38,
   "fin": 26.71,
   "dur": 5.33,
   "imagen": "playa dorada con palmeras",
   "camara": "quieta",
   "texto_en_pantalla": "[subtítulos de la narración en fuente pixel, una frase corta por vez]",
   "audio": "voz narrada suave (texto de un videojuego, con derechos) + piano ambiental",
   "transicion_entrada": "corte"
  },
  {
   "n": 6,
   "inicio": 26.71,
   "fin": 31.54,
   "dur": 4.83,
   "imagen": "sol tocando el mar",
   "camara": "quieta",
   "texto_en_pantalla": "[subtítulos de la narración en fuente pixel, una frase corta por vez]",
   "audio": "voz narrada suave (texto de un videojuego, con derechos) + piano ambiental",
   "transicion_entrada": "corte"
  },
  {
   "n": 7,
   "inicio": 31.54,
   "fin": 41.82,
   "dur": 10.28,
   "imagen": "tarjeta negra",
   "camara": "—",
   "texto_en_pantalla": "[cierre: «despierta» en fuente pixel, se desvanece]",
   "audio": "última frase y cola de piano que se apaga a −45 dB",
   "transicion_entrada": "corte"
  }
 ]
}
```
