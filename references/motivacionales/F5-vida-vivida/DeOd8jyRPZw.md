# F5-vida-vivida · DeOd8jyRPZw
- Enlace: https://www.instagram.com/reel/DeOd8jyRPZw/
- Nota del encargo: collage con grano y espejos, voz de notas del celular
- Duración: None s · Vistas: None · Likes: 94052

## Diagnóstico


- Enlace: https://www.instagram.com/reel/DeOd8jyRPZw/ · nota del encargo: collage con grano y espejos, voz de notas del celular
- Duración 112.1 s · 1440x1080 · 24 fps · formato: banda horizontal (4:3) + collage
- Planos: 67 · duración media 1.67 s · mediana 0.83 s · tempo detectado ~136 bpm

## Estructura
- **Gancho 0-3 s:** Interfaz de chat conocida (cancelar una suscripcion) que en realidad habla de la vida: curiosidad sin imagen.
- **Desarrollo:** Ensayo en voz: mosaico -> caleidoscopio como metáfora de vivir de lo que se ve en pantalla; luego metraje propio con subtitulos.
- **Remate / cierre:** Giro a la infancia ('pero hubo un tiempo...'): video casero real como prueba de que antes si se creaba.

## Texto
Mono pequeña (~1.2 % de alto) blanca y amarilla #ECD65C; chat alineado a la izquierda; subtitulos centrados abajo (~88 %).

## Imagen
Grano fuerte, negros levantados, color cálido desaturado; collage con teselas de tamaños distintos y espejo simétrico.

## Sonido
Voz narradora íntima + diálogo actuado al inicio; música que entra con el mosaico y crece. Cortes sin rejilla (ensayo guiado por la voz). Cortes vs golpes (medición propia): 29 % a <=80 ms de un golpe (azar 39 %); 67 % si se cuenta medio golpe (azar ~78 %).

## Por qué funciona
Nombra una sensacion común (ser público de la vida ajena); se comparte con 'esto me dolio'.

## Qué se puede copiar y qué no
Copiable: chat tecleado como gancho, mosaico->caleidoscopio, subtitulo mono amarillo, giro a video de infancia. No copiar: guion del ensayo.

Archivos: `edl.json` (planos), `techniques.json` (técnicas reutilizables). Análisis de ritmo hecho con `beats.py` de la skill `reel-vida-vivida-montaje`.

## Técnicas

```json
{
 "video": "DeOd8jyRPZw",
 "familia": "F5",
 "techniques": [
  {
   "nombre": "chat tecleado como gancho",
   "categoria": "texto",
   "t_inicio": 0,
   "t_fin": 18.5,
   "descripcion": "Conversacion tipo soporte en mono sobre negro, línea por línea.",
   "como_replicar": "Mono 1.2-1.8 % alto; usuario #EBEBEB, app #ECD65C; una línea cada 2 golpes; cursor parpadeante 2.2 Hz.",
   "copiable": true
  },
  {
   "nombre": "mosaico a caleidoscopio",
   "categoria": "imagen",
   "t_inicio": 18.5,
   "t_fin": 30.0,
   "descripcion": "Fotos se apilan en rejilla irregular y luego se reflejan en espejo.",
   "como_replicar": "Rejilla 4x4 con jitter, teselas 1.15-1.7 celdas; espejo izquierda->derecha y arriba->abajo al 55 %.",
   "copiable": true
  },
  {
   "nombre": "subtitulo mono amarillo",
   "categoria": "texto",
   "t_inicio": 21,
   "t_fin": 96,
   "descripcion": "Frases cortas en mono amarillo abajo.",
   "como_replicar": "Mono 1.6-1.7 % alto, #ECD65C, y=82-88 %, 1 frase por plano.",
   "copiable": true
  },
  {
   "nombre": "giro a video de infancia",
   "categoria": "estructura",
   "t_inicio": 96,
   "t_fin": 112,
   "descripcion": "El remate usa video casero de cuando era niña.",
   "como_replicar": "Ultimos 10-15 % con material casero tembloroso y saturado.",
   "copiable": true
  }
 ]
}
```

## EDL

```json
{
 "video": "DeOd8jyRPZw",
 "duracion_s": 112.13,
 "resolucion": "1440x1080",
 "fps": 24.0,
 "formato": "banda horizontal (4:3) + collage",
 "tempo_bpm_detectado": 136.0,
 "nota": "Cortes detectados por diferencia de cuadros (umbral adaptativo) y revisados en hoja de contacto; las descripciones se agrupan por tramo. Algunos 'planos' pueden ser cambios de texto o de encuadre dentro de la misma toma.",
 "planos": [
  {
   "n": 1,
   "inicio": 0.0,
   "fin": 29.458,
   "dur": 29.458,
   "imagen": "pantalla negra con chat tecleado: alguien pide cancelar y el 'soporte' responde",
   "cámara": "texto sobre negro",
   "texto_en_pantalla": "Hi. I'm looking to cancel. (y el resto del chat, parafraseado: motivo, solo se puede pausar, ¿deseas continuar?)",
   "audio": "dos voces leen el chat + ambiente",
   "transicion_entrada": "inicio"
  },
  {
   "n": 2,
   "inicio": 29.458,
   "fin": 30.042,
   "dur": 0.584,
   "imagen": "mosaico de fotos que crece sobre negro y se vuelve caleidoscopio (espejos)",
   "cámara": "collage animado",
   "texto_en_pantalla": "(subtitulo amarillo: la idea de ser un mosaico de lo que amas, parafraseado)",
   "audio": "voz narradora",
   "transicion_entrada": "aparición de teselas"
  },
  {
   "n": 3,
   "inicio": 30.042,
   "fin": 30.458,
   "dur": 0.416,
   "imagen": "metraje de película granulado: olas, maquillaje, canal, fiesta, cerveza, pastel, ventana con montañas, árbol de navidad",
   "cámara": "handheld cinematográfico",
   "texto_en_pantalla": "subtitulos mono amarillos abajo",
   "audio": "voz + música que crece",
   "transicion_entrada": "corte"
  },
  {
   "n": 4,
   "inicio": 30.458,
   "fin": 31.125,
   "dur": 0.667,
   "imagen": "metraje de película granulado: olas, maquillaje, canal, fiesta, cerveza, pastel, ventana con montañas, árbol de navidad",
   "cámara": "handheld cinematográfico",
   "texto_en_pantalla": "subtitulos mono amarillos abajo",
   "audio": "voz + música que crece",
   "transicion_entrada": "corte"
  },
  {
   "n": 5,
   "inicio": 31.125,
   "fin": 32.083,
   "dur": 0.958,
   "imagen": "metraje de película granulado: olas, maquillaje, canal, fiesta, cerveza, pastel, ventana con montañas, árbol de navidad",
   "cámara": "handheld cinematográfico",
   "texto_en_pantalla": "subtitulos mono amarillos abajo",
   "audio": "voz + música que crece",
   "transicion_entrada": "corte"
  },
  {
   "n": 6,
   "inicio": 32.083,
   "fin": 32.583,
   "dur": 0.5,
   "imagen": "metraje de película granulado: olas, maquillaje, canal, fiesta, cerveza, pastel, ventana con montañas, árbol de navidad",
   "cámara": "handheld cinematográfico",
   "texto_en_pantalla": "subtitulos mono amarillos abajo",
   "audio": "voz + música que crece",
   "transicion_entrada": "corte"
  },
  {
   "n": 7,
   "inicio": 32.583,
   "fin": 34.542,
   "dur": 1.959,
   "imagen": "metraje de película granulado: olas, maquillaje, canal, fiesta, cerveza, pastel, ventana con montañas, árbol de navidad",
   "cámara": "handheld cinematográfico",
   "texto_en_pantalla": "subtitulos mono amarillos abajo",
   "audio": "voz + música que crece",
   "transicion_entrada": "corte"
  },
  {
   "n": 8,
   "inicio": 34.542,
   "fin": 36.958,
   "dur": 2.416,
   "imagen": "metraje de película granulado: olas, maquillaje, canal, fiesta, cerveza, pastel, ventana con montañas, árbol de navidad",
   "cámara": "handheld cinematográfico",
   "texto_en_pantalla": "subtitulos mono amarillos abajo",
   "audio": "voz + música que crece",
   "transicion_entrada": "corte"
  },
  {
   "n": 9,
   "inicio": 36.958,
   "fin": 38.708,
   "dur": 1.75,
   "imagen": "metraje de película granulado: olas, maquillaje, canal, fiesta, cerveza, pastel, ventana con montañas, árbol de navidad",
   "cámara": "handheld cinematográfico",
   "texto_en_pantalla": "subtitulos mono amarillos abajo",
   "audio": "voz + música que crece",
   "transicion_entrada": "corte"
  },
  {
   "n": 10,
   "inicio": 38.708,
   "fin": 39.25,
   "dur": 0.542,
   "imagen": "metraje de película granulado: olas, maquillaje, canal, fiesta, cerveza, pastel, ventana con montañas, árbol de navidad",
   "cámara": "handheld cinematográfico",
   "texto_en_pantalla": "subtitulos mono amarillos abajo",
   "audio": "voz + música que crece",
   "transicion_entrada": "corte"
  },
  {
   "n": 11,
   "inicio": 39.25,
   "fin": 39.583,
   "dur": 0.333,
   "imagen": "metraje de película granulado: olas, maquillaje, canal, fiesta, cerveza, pastel, ventana con montañas, árbol de navidad",
   "cámara": "handheld cinematográfico",
   "texto_en_pantalla": "subtitulos mono amarillos abajo",
   "audio": "voz + música que crece",
   "transicion_entrada": "corte"
  },
  {
   "n": 12,
   "inicio": 39.583,
   "fin": 40.417,
   "dur": 0.834,
   "imagen": "metraje de película granulado: olas, maquillaje, canal, fiesta, cerveza, pastel, ventana con montañas, árbol de navidad",
   "cámara": "handheld cinematográfico",
   "texto_en_pantalla": "subtitulos mono amarillos abajo",
   "audio": "voz + música que crece",
   "transicion_entrada": "corte"
  },
  {
   "n": 13,
   "inicio": 40.417,
   "fin": 40.75,
   "dur": 0.333,
   "imagen": "metraje de película granulado: olas, maquillaje, canal, fiesta, cerveza, pastel, ventana con montañas, árbol de navidad",
   "cámara": "handheld cinematográfico",
   "texto_en_pantalla": "subtitulos mono amarillos abajo",
   "audio": "voz + música que crece",
   "transicion_entrada": "corte"
  },
  {
   "n": 14,
   "inicio": 40.75,
   "fin": 41.25,
   "dur": 0.5,
   "imagen": "metraje de película granulado: olas, maquillaje, canal, fiesta, cerveza, pastel, ventana con montañas, árbol de navidad",
   "cámara": "handheld cinematográfico",
   "texto_en_pantalla": "subtitulos mono amarillos abajo",
   "audio": "voz + música que crece",
   "transicion_entrada": "corte"
  },
  {
   "n": 15,
   "inicio": 41.25,
   "fin": 41.583,
   "dur": 0.333,
   "imagen": "metraje de película granulado: olas, maquillaje, canal, fiesta, cerveza, pastel, ventana con montañas, árbol de navidad",
   "cámara": "handheld cinematográfico",
   "texto_en_pantalla": "subtitulos mono amarillos abajo",
   "audio": "voz + música que crece",
   "transicion_entrada": "corte"
  },
  {
   "n": 16,
   "inicio": 41.583,
   "fin": 41.875,
   "dur": 0.292,
   "imagen": "metraje de película granulado: olas, maquillaje, canal, fiesta, cerveza, pastel, ventana con montañas, árbol de navidad",
   "cámara": "handheld cinematográfico",
   "texto_en_pantalla": "subtitulos mono amarillos abajo",
   "audio": "voz + música que crece",
   "transicion_entrada": "corte"
  },
  {
   "n": 17,
   "inicio": 41.875,
   "fin": 43.542,
   "dur": 1.667,
   "imagen": "metraje de película granulado: olas, maquillaje, canal, fiesta, cerveza, pastel, ventana con montañas, árbol de navidad",
   "cámara": "handheld cinematográfico",
   "texto_en_pantalla": "subtitulos mono amarillos abajo",
   "audio": "voz + música que crece",
   "transicion_entrada": "corte"
  },
  {
   "n": 18,
   "inicio": 43.542,
   "fin": 43.833,
   "dur": 0.291,
   "imagen": "metraje de película granulado: olas, maquillaje, canal, fiesta, cerveza, pastel, ventana con montañas, árbol de navidad",
   "cámara": "handheld cinematográfico",
   "texto_en_pantalla": "subtitulos mono amarillos abajo",
   "audio": "voz + música que crece",
   "transicion_entrada": "corte"
  },
  {
   "n": 19,
   "inicio": 43.833,
   "fin": 46.583,
   "dur": 2.75,
   "imagen": "metraje de película granulado: olas, maquillaje, canal, fiesta, cerveza, pastel, ventana con montañas, árbol de navidad",
   "cámara": "handheld cinematográfico",
   "texto_en_pantalla": "subtitulos mono amarillos abajo",
   "audio": "voz + música que crece",
   "transicion_entrada": "corte"
  },
  {
   "n": 20,
   "inicio": 46.583,
   "fin": 46.875,
   "dur": 0.292,
   "imagen": "metraje de película granulado: olas, maquillaje, canal, fiesta, cerveza, pastel, ventana con montañas, árbol de navidad",
   "cámara": "handheld cinematográfico",
   "texto_en_pantalla": "subtitulos mono amarillos abajo",
   "audio": "voz + música que crece",
   "transicion_entrada": "corte"
  },
  {
   "n": 21,
   "inicio": 46.875,
   "fin": 47.5,
   "dur": 0.625,
   "imagen": "metraje de película granulado: olas, maquillaje, canal, fiesta, cerveza, pastel, ventana con montañas, árbol de navidad",
   "cámara": "handheld cinematográfico",
   "texto_en_pantalla": "subtitulos mono amarillos abajo",
   "audio": "voz + música que crece",
   "transicion_entrada": "corte"
  },
  {
   "n": 22,
   "inicio": 47.5,
   "fin": 48.125,
   "dur": 0.625,
   "imagen": "metraje de película granulado: olas, maquillaje, canal, fiesta, cerveza, pastel, ventana con montañas, árbol de navidad",
   "cámara": "handheld cinematográfico",
   "texto_en_pantalla": "subtitulos mono amarillos abajo",
   "audio": "voz + música que crece",
   "transicion_entrada": "corte"
  },
  {
   "n": 23,
   "inicio": 48.125,
   "fin": 48.833,
   "dur": 0.708,
   "imagen": "metraje de película granulado: olas, maquillaje, canal, fiesta, cerveza, pastel, ventana con montañas, árbol de navidad",
   "cámara": "handheld cinematográfico",
   "texto_en_pantalla": "subtitulos mono amarillos abajo",
   "audio": "voz + música que crece",
   "transicion_entrada": "corte"
  },
  {
   "n": 24,
   "inicio": 48.833,
   "fin": 52.25,
   "dur": 3.417,
   "imagen": "metraje de película granulado: olas, maquillaje, canal, fiesta, cerveza, pastel, ventana con montañas, árbol de navidad",
   "cámara": "handheld cinematográfico",
   "texto_en_pantalla": "subtitulos mono amarillos abajo",
   "audio": "voz + música que crece",
   "transicion_entrada": "corte"
  },
  {
   "n": 25,
   "inicio": 52.25,
   "fin": 56.917,
   "dur": 4.667,
   "imagen": "metraje de película granulado: olas, maquillaje, canal, fiesta, cerveza, pastel, ventana con montañas, árbol de navidad",
   "cámara": "handheld cinematográfico",
   "texto_en_pantalla": "subtitulos mono amarillos abajo",
   "audio": "voz + música que crece",
   "transicion_entrada": "corte"
  },
  {
   "n": 26,
   "inicio": 56.917,
   "fin": 57.458,
   "dur": 0.541,
   "imagen": "metraje de película granulado: olas, maquillaje, canal, fiesta, cerveza, pastel, ventana con montañas, árbol de navidad",
   "cámara": "handheld cinematográfico",
   "texto_en_pantalla": "subtitulos mono amarillos abajo",
   "audio": "voz + música que crece",
   "transicion_entrada": "corte"
  },
  {
   "n": 27,
   "inicio": 57.458,
   "fin": 58.292,
   "dur": 0.834,
   "imagen": "metraje de película granulado: olas, maquillaje, canal, fiesta, cerveza, pastel, ventana con montañas, árbol de navidad",
   "cámara": "handheld cinematográfico",
   "texto_en_pantalla": "subtitulos mono amarillos abajo",
   "audio": "voz + música que crece",
   "transicion_entrada": "corte"
  },
  {
   "n": 28,
   "inicio": 58.292,
   "fin": 58.708,
   "dur": 0.416,
   "imagen": "metraje de película granulado: olas, maquillaje, canal, fiesta, cerveza, pastel, ventana con montañas, árbol de navidad",
   "cámara": "handheld cinematográfico",
   "texto_en_pantalla": "subtitulos mono amarillos abajo",
   "audio": "voz + música que crece",
   "transicion_entrada": "corte"
  },
  {
   "n": 29,
   "inicio": 58.708,
   "fin": 59.333,
   "dur": 0.625,
   "imagen": "metraje de película granulado: olas, maquillaje, canal, fiesta, cerveza, pastel, ventana con montañas, árbol de navidad",
   "cámara": "handheld cinematográfico",
   "texto_en_pantalla": "subtitulos mono amarillos abajo",
   "audio": "voz + música que crece",
   "transicion_entrada": "corte"
  },
  {
   "n": 30,
   "inicio": 59.333,
   "fin": 60.833,
   "dur": 1.5,
   "imagen": "metraje de película granulado: olas, maquillaje, canal, fiesta, cerveza, pastel, ventana con montañas, árbol de navidad",
   "cámara": "handheld cinematográfico",
   "texto_en_pantalla": "subtitulos mono amarillos abajo",
   "audio": "voz + música que crece",
   "transicion_entrada": "corte"
  },
  {
   "n": 31,
   "inicio": 60.833,
   "fin": 61.667,
   "dur": 0.834,
   "imagen": "metraje de película granulado: olas, maquillaje, canal, fiesta, cerveza, pastel, ventana con montañas, árbol de navidad",
   "cámara": "handheld cinematográfico",
   "texto_en_pantalla": "subtitulos mono amarillos abajo",
   "audio": "voz + música que crece",
   "transicion_entrada": "corte"
  },
  {
   "n": 32,
   "inicio": 61.667,
   "fin": 62.375,
   "dur": 0.708,
   "imagen": "metraje de película granulado: olas, maquillaje, canal, fiesta, cerveza, pastel, ventana con montañas, árbol de navidad",
   "cámara": "handheld cinematográfico",
   "texto_en_pantalla": "subtitulos mono amarillos abajo",
   "audio": "voz + música que crece",
   "transicion_entrada": "corte"
  },
  {
   "n": 33,
   "inicio": 62.375,
   "fin": 62.833,
   "dur": 0.458,
   "imagen": "metraje de película granulado: olas, maquillaje, canal, fiesta, cerveza, pastel, ventana con montañas, árbol de navidad",
   "cámara": "handheld cinematográfico",
   "texto_en_pantalla": "subtitulos mono amarillos abajo",
   "audio": "voz + música que crece",
   "transicion_entrada": "corte"
  },
  {
   "n": 34,
   "inicio": 62.833,
   "fin": 64.667,
   "dur": 1.834,
   "imagen": "metraje de película granulado: olas, maquillaje, canal, fiesta, cerveza, pastel, ventana con montañas, árbol de navidad",
   "cámara": "handheld cinematográfico",
   "texto_en_pantalla": "subtitulos mono amarillos abajo",
   "audio": "voz + música que crece",
   "transicion_entrada": "corte"
  },
  {
   "n": 35,
   "inicio": 64.667,
   "fin": 67.625,
   "dur": 2.958,
   "imagen": "metraje de película granulado: olas, maquillaje, canal, fiesta, cerveza, pastel, ventana con montañas, árbol de navidad",
   "cámara": "handheld cinematográfico",
   "texto_en_pantalla": "subtitulos mono amarillos abajo",
   "audio": "voz + música que crece",
   "transicion_entrada": "corte"
  },
  {
   "n": 36,
   "inicio": 67.625,
   "fin": 70.333,
   "dur": 2.708,
   "imagen": "metraje de película granulado: olas, maquillaje, canal, fiesta, cerveza, pastel, ventana con montañas, árbol de navidad",
   "cámara": "handheld cinematográfico",
   "texto_en_pantalla": "subtitulos mono amarillos abajo",
   "audio": "voz + música que crece",
   "transicion_entrada": "corte"
  },
  {
   "n": 37,
   "inicio": 70.333,
   "fin": 73.333,
   "dur": 3.0,
   "imagen": "placas negras con texto, oficina, ciudad, tren, amigas, ventana con lluvia",
   "cámara": "handheld",
   "texto_en_pantalla": "subtitulos mono amarillos",
   "audio": "voz",
   "transicion_entrada": "corte / negro"
  },
  {
   "n": 38,
   "inicio": 73.333,
   "fin": 74.792,
   "dur": 1.459,
   "imagen": "placas negras con texto, oficina, ciudad, tren, amigas, ventana con lluvia",
   "cámara": "handheld",
   "texto_en_pantalla": "subtitulos mono amarillos",
   "audio": "voz",
   "transicion_entrada": "corte / negro"
  },
  {
   "n": 39,
   "inicio": 74.792,
   "fin": 76.417,
   "dur": 1.625,
   "imagen": "placas negras con texto, oficina, ciudad, tren, amigas, ventana con lluvia",
   "cámara": "handheld",
   "texto_en_pantalla": "subtitulos mono amarillos",
   "audio": "voz",
   "transicion_entrada": "corte / negro"
  },
  {
   "n": 40,
   "inicio": 76.417,
   "fin": 78.25,
   "dur": 1.833,
   "imagen": "placas negras con texto, oficina, ciudad, tren, amigas, ventana con lluvia",
   "cámara": "handheld",
   "texto_en_pantalla": "subtitulos mono amarillos",
   "audio": "voz",
   "transicion_entrada": "corte / negro"
  },
  {
   "n": 41,
   "inicio": 78.25,
   "fin": 80.75,
   "dur": 2.5,
   "imagen": "placas negras con texto, oficina, ciudad, tren, amigas, ventana con lluvia",
   "cámara": "handheld",
   "texto_en_pantalla": "subtitulos mono amarillos",
   "audio": "voz",
   "transicion_entrada": "corte / negro"
  },
  {
   "n": 42,
   "inicio": 80.75,
   "fin": 81.042,
   "dur": 0.292,
   "imagen": "placas negras con texto, oficina, ciudad, tren, amigas, ventana con lluvia",
   "cámara": "handheld",
   "texto_en_pantalla": "subtitulos mono amarillos",
   "audio": "voz",
   "transicion_entrada": "corte / negro"
  },
  {
   "n": 43,
   "inicio": 81.042,
   "fin": 82.708,
   "dur": 1.666,
   "imagen": "placas negras con texto, oficina, ciudad, tren, amigas, ventana con lluvia",
   "cámara": "handheld",
   "texto_en_pantalla": "subtitulos mono amarillos",
   "audio": "voz",
   "transicion_entrada": "corte / negro"
  },
  {
   "n": 44,
   "inicio": 82.708,
   "fin": 83.125,
   "dur": 0.417,
   "imagen": "placas negras con texto, oficina, ciudad, tren, amigas, ventana con lluvia",
   "cámara": "handheld",
   "texto_en_pantalla": "subtitulos mono amarillos",
   "audio": "voz",
   "transicion_entrada": "corte / negro"
  },
  {
   "n": 45,
   "inicio": 83.125,
   "fin": 83.583,
   "dur": 0.458,
   "imagen": "placas negras con texto, oficina, ciudad, tren, amigas, ventana con lluvia",
   "cámara": "handheld",
   "texto_en_pantalla": "subtitulos mono amarillos",
   "audio": "voz",
   "transicion_entrada": "corte / negro"
  },
  {
   "n": 46,
   "inicio": 83.583,
   "fin": 89.375,
   "dur": 5.792,
   "imagen": "placas negras con texto, oficina, ciudad, tren, amigas, ventana con lluvia",
   "cámara": "handheld",
   "texto_en_pantalla": "subtitulos mono amarillos",
   "audio": "voz",
   "transicion_entrada": "corte / negro"
  },
  {
   "n": 47,
   "inicio": 89.375,
   "fin": 91.208,
   "dur": 1.833,
   "imagen": "placas negras con texto, oficina, ciudad, tren, amigas, ventana con lluvia",
   "cámara": "handheld",
   "texto_en_pantalla": "subtitulos mono amarillos",
   "audio": "voz",
   "transicion_entrada": "corte / negro"
  },
  {
   "n": 48,
   "inicio": 91.208,
   "fin": 94.042,
   "dur": 2.834,
   "imagen": "placas negras con texto, oficina, ciudad, tren, amigas, ventana con lluvia",
   "cámara": "handheld",
   "texto_en_pantalla": "subtitulos mono amarillos",
   "audio": "voz",
   "transicion_entrada": "corte / negro"
  },
  {
   "n": 49,
   "inicio": 94.042,
   "fin": 96.417,
   "dur": 2.375,
   "imagen": "placas negras con texto, oficina, ciudad, tren, amigas, ventana con lluvia",
   "cámara": "handheld",
   "texto_en_pantalla": "subtitulos mono amarillos",
   "audio": "voz",
   "transicion_entrada": "corte / negro"
  },
  {
   "n": 50,
   "inicio": 96.417,
   "fin": 97.583,
   "dur": 1.166,
   "imagen": "video casero de infancia: niña dibuja, trampolin, disfraces, niña corre por la calle",
   "cámara": "cámara casera temblorosa",
   "texto_en_pantalla": "(subtitulo parafraseado: pero hubo un tiempo...)",
   "audio": "voz + música nostálgica",
   "transicion_entrada": "corte"
  },
  {
   "n": 51,
   "inicio": 97.583,
   "fin": 98.583,
   "dur": 1.0,
   "imagen": "video casero de infancia: niña dibuja, trampolin, disfraces, niña corre por la calle",
   "cámara": "cámara casera temblorosa",
   "texto_en_pantalla": "(subtitulo parafraseado: pero hubo un tiempo...)",
   "audio": "voz + música nostálgica",
   "transicion_entrada": "corte"
  },
  {
   "n": 52,
   "inicio": 98.583,
   "fin": 99.083,
   "dur": 0.5,
   "imagen": "video casero de infancia: niña dibuja, trampolin, disfraces, niña corre por la calle",
   "cámara": "cámara casera temblorosa",
   "texto_en_pantalla": "(subtitulo parafraseado: pero hubo un tiempo...)",
   "audio": "voz + música nostálgica",
   "transicion_entrada": "corte"
  },
  {
   "n": 53,
   "inicio": 99.083,
   "fin": 99.708,
   "dur": 0.625,
   "imagen": "video casero de infancia: niña dibuja, trampolin, disfraces, niña corre por la calle",
   "cámara": "cámara casera temblorosa",
   "texto_en_pantalla": "(subtitulo parafraseado: pero hubo un tiempo...)",
   "audio": "voz + música nostálgica",
   "transicion_entrada": "corte"
  },
  {
   "n": 54,
   "inicio": 99.708,
   "fin": 100.333,
   "dur": 0.625,
   "imagen": "video casero de infancia: niña dibuja, trampolin, disfraces, niña corre por la calle",
   "cámara": "cámara casera temblorosa",
   "texto_en_pantalla": "(subtitulo parafraseado: pero hubo un tiempo...)",
   "audio": "voz + música nostálgica",
   "transicion_entrada": "corte"
  },
  {
   "n": 55,
   "inicio": 100.333,
   "fin": 100.958,
   "dur": 0.625,
   "imagen": "video casero de infancia: niña dibuja, trampolin, disfraces, niña corre por la calle",
   "cámara": "cámara casera temblorosa",
   "texto_en_pantalla": "(subtitulo parafraseado: pero hubo un tiempo...)",
   "audio": "voz + música nostálgica",
   "transicion_entrada": "corte"
  },
  {
   "n": 56,
   "inicio": 100.958,
   "fin": 102.0,
   "dur": 1.042,
   "imagen": "video casero de infancia: niña dibuja, trampolin, disfraces, niña corre por la calle",
   "cámara": "cámara casera temblorosa",
   "texto_en_pantalla": "(subtitulo parafraseado: pero hubo un tiempo...)",
   "audio": "voz + música nostálgica",
   "transicion_entrada": "corte"
  },
  {
   "n": 57,
   "inicio": 102.0,
   "fin": 102.417,
   "dur": 0.417,
   "imagen": "video casero de infancia: niña dibuja, trampolin, disfraces, niña corre por la calle",
   "cámara": "cámara casera temblorosa",
   "texto_en_pantalla": "(subtitulo parafraseado: pero hubo un tiempo...)",
   "audio": "voz + música nostálgica",
   "transicion_entrada": "corte"
  },
  {
   "n": 58,
   "inicio": 102.417,
   "fin": 102.833,
   "dur": 0.416,
   "imagen": "video casero de infancia: niña dibuja, trampolin, disfraces, niña corre por la calle",
   "cámara": "cámara casera temblorosa",
   "texto_en_pantalla": "(subtitulo parafraseado: pero hubo un tiempo...)",
   "audio": "voz + música nostálgica",
   "transicion_entrada": "corte"
  },
  {
   "n": 59,
   "inicio": 102.833,
   "fin": 103.375,
   "dur": 0.542,
   "imagen": "video casero de infancia: niña dibuja, trampolin, disfraces, niña corre por la calle",
   "cámara": "cámara casera temblorosa",
   "texto_en_pantalla": "(subtitulo parafraseado: pero hubo un tiempo...)",
   "audio": "voz + música nostálgica",
   "transicion_entrada": "corte"
  },
  {
   "n": 60,
   "inicio": 103.375,
   "fin": 103.667,
   "dur": 0.292,
   "imagen": "video casero de infancia: niña dibuja, trampolin, disfraces, niña corre por la calle",
   "cámara": "cámara casera temblorosa",
   "texto_en_pantalla": "(subtitulo parafraseado: pero hubo un tiempo...)",
   "audio": "voz + música nostálgica",
   "transicion_entrada": "corte"
  },
  {
   "n": 61,
   "inicio": 103.667,
   "fin": 104.5,
   "dur": 0.833,
   "imagen": "video casero de infancia: niña dibuja, trampolin, disfraces, niña corre por la calle",
   "cámara": "cámara casera temblorosa",
   "texto_en_pantalla": "(subtitulo parafraseado: pero hubo un tiempo...)",
   "audio": "voz + música nostálgica",
   "transicion_entrada": "corte"
  },
  {
   "n": 62,
   "inicio": 104.5,
   "fin": 105.542,
   "dur": 1.042,
   "imagen": "video casero de infancia: niña dibuja, trampolin, disfraces, niña corre por la calle",
   "cámara": "cámara casera temblorosa",
   "texto_en_pantalla": "(subtitulo parafraseado: pero hubo un tiempo...)",
   "audio": "voz + música nostálgica",
   "transicion_entrada": "corte"
  },
  {
   "n": 63,
   "inicio": 105.542,
   "fin": 106.167,
   "dur": 0.625,
   "imagen": "video casero de infancia: niña dibuja, trampolin, disfraces, niña corre por la calle",
   "cámara": "cámara casera temblorosa",
   "texto_en_pantalla": "(subtitulo parafraseado: pero hubo un tiempo...)",
   "audio": "voz + música nostálgica",
   "transicion_entrada": "corte"
  },
  {
   "n": 64,
   "inicio": 106.167,
   "fin": 107.417,
   "dur": 1.25,
   "imagen": "video casero de infancia: niña dibuja, trampolin, disfraces, niña corre por la calle",
   "cámara": "cámara casera temblorosa",
   "texto_en_pantalla": "(subtitulo parafraseado: pero hubo un tiempo...)",
   "audio": "voz + música nostálgica",
   "transicion_entrada": "corte"
  },
  {
   "n": 65,
   "inicio": 107.417,
   "fin": 108.583,
   "dur": 1.166,
   "imagen": "video casero de infancia: niña dibuja, trampolin, disfraces, niña corre por la calle",
   "cámara": "cámara casera temblorosa",
   "texto_en_pantalla": "(subtitulo parafraseado: pero hubo un tiempo...)",
   "audio": "voz + música nostálgica",
   "transicion_entrada": "corte"
  },
  {
   "n": 66,
   "inicio": 108.583,
   "fin": 109.458,
   "dur": 0.875,
   "imagen": "video casero de infancia: niña dibuja, trampolin, disfraces, niña corre por la calle",
   "cámara": "cámara casera temblorosa",
   "texto_en_pantalla": "(subtitulo parafraseado: pero hubo un tiempo...)",
   "audio": "voz + música nostálgica",
   "transicion_entrada": "corte"
  },
  {
   "n": 67,
   "inicio": 109.458,
   "fin": 112.131,
   "dur": 2.673,
   "imagen": "video casero de infancia: niña dibuja, trampolin, disfraces, niña corre por la calle",
   "cámara": "cámara casera temblorosa",
   "texto_en_pantalla": "(subtitulo parafraseado: pero hubo un tiempo...)",
   "audio": "voz + música nostálgica",
   "transicion_entrada": "corte"
  }
 ]
}
```
