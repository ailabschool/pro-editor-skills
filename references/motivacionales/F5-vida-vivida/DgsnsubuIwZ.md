# F5-vida-vivida · DgsnsubuIwZ
- Enlace: https://www.instagram.com/reel/DgsnsubuIwZ/
- Nota del encargo: recap del ano por bimestres
- Duración: None s · Vistas: None · Likes: 38064

## Diagnóstico


- Enlace: https://www.instagram.com/reel/DgsnsubuIwZ/ · nota del encargo: recap del ano por bimestres
- Duración 9.9 s · 1440x2560 · 30 fps · formato: collage (tablero blanco)
- Planos: 16 · duración media 0.62 s · mediana 0.50 s · tempo detectado ~97 bpm

## Estructura
- **Gancho 0-3 s:** El tablero vacio con el título irónico ya plantea la pregunta (¿cambie o no?) y la primera foto entra en el cuadro 3.
- **Desarrollo:** 1 foto por golpe (~0.6 s a ~97 bpm); cada bimestre 2-3 fotos; la última se queda en su casilla y el tablero se llena como un calendario.
- **Remate / cierre:** El tablero completo funciona como resumen del año en una sola imagen; el pie de foto cierra con una pregunta/invitación.

## Texto
Mono pequeña negra (#222) ~1 % de alto: título en dos líneas desfasadas (izq/der), año al centro, etiquetas sobre cada casilla. Etiqueta grande del periodo en sans light blanca ~3 % sobre la foto activa.

## Imagen
Fondo blanco #FAFAF8, fotos de celular sin filtro, sombra leve. Disposicion 2 columnas x 3 filas.

## Sonido
Cancion pop con letra; cortes a 1 golpe aprox., sin rejilla estricta (R=0.31 en negra). Sin voz. Cortes vs golpes (medición propia): 33 % a <=80 ms de un golpe (azar 25 %); 47 % si se cuenta medio golpe (azar ~50 %).

## Por qué funciona
Formato de fin de año: se manda a las amigas que salen en las fotos ('mira, saliste en mayo').

## Qué se puede copiar y qué no
Copiable: tablero por periodos, foto que aterriza en casilla, título irónico. No copiar: fotos ni canción.

Archivos: `edl.json` (planos), `techniques.json` (técnicas reutilizables). Análisis de ritmo hecho con `beats.py` de la skill `reel-vida-vivida-montaje`.

## Técnicas

```json
{
 "video": "DgsnsubuIwZ",
 "familia": "F5",
 "techniques": [
  {
   "nombre": "tablero por periodos",
   "categoria": "estructura",
   "t_inicio": 0,
   "t_fin": 9.9,
   "descripcion": "Lienzo blanco con casillas etiquetadas por bimestre que se llenan.",
   "como_replicar": "2x3 casillas, margen 7 % del ancho, etiquetas mono 1 % alto, fondo #FAFAF8.",
   "copiable": true
  },
  {
   "nombre": "foto aterriza en casilla",
   "categoria": "transición",
   "t_inicio": 0.6,
   "t_fin": 9.9,
   "descripcion": "La última foto de cada periodo se queda en su casilla al cambiar de periodo.",
   "como_replicar": "Al primer cuadro del nuevo periodo, copiar la foto anterior escalada a la casilla (o deslizarla 6 cuadros).",
   "copiable": true
  },
  {
   "nombre": "una foto por golpe",
   "categoria": "ritmo",
   "t_inicio": 0,
   "t_fin": 9.9,
   "descripcion": "Cada foto dura un golpe de la canción.",
   "como_replicar": "Duración = 1 golpe (0.5-0.7 s); arrancar en el 1 del compas.",
   "copiable": true
  },
  {
   "nombre": "título irónico de dos líneas",
   "categoria": "texto",
   "t_inicio": 0,
   "t_fin": 9.9,
   "descripcion": "Afirmacion + negacion ('cambiaron las cosas / o no tanto').",
   "como_replicar": "Linea 1 a la izquierda, línea 2 a la derecha 2 % más abajo, mono 1-1.4 % alto.",
   "copiable": true
  },
  {
   "nombre": "etiqueta grande sobre la foto",
   "categoria": "texto",
   "t_inicio": 0,
   "t_fin": 9.9,
   "descripcion": "Nombre del periodo en grande sobre la foto activa.",
   "como_replicar": "Sans light blanca 3 % de alto con sombra 50 %, centrada en la foto.",
   "copiable": true
  }
 ]
}
```

## EDL

```json
{
 "video": "DgsnsubuIwZ",
 "duracion_s": 9.87,
 "resolucion": "1440x2560",
 "fps": 30.0,
 "formato": "collage (tablero blanco)",
 "tempo_bpm_detectado": 96.6,
 "nota": "Cortes detectados por diferencia de cuadros (umbral adaptativo) y revisados en hoja de contacto; las descripciones se agrupan por tramo. Algunos 'planos' pueden ser cambios de texto o de encuadre dentro de la misma toma.",
 "planos": [
  {
   "n": 1,
   "inicio": 0.0,
   "fin": 0.2,
   "dur": 0.2,
   "imagen": "tablero blanco con título y 6 etiquetas de bimestre; foto grande de ene-feb entra al centro",
   "cámara": "quieta, foto con entrada de escala",
   "texto_en_pantalla": "how things have changed / but not really; 2026; january - february...",
   "audio": "canción pop suave",
   "transicion_entrada": "inicio"
  },
  {
   "n": 2,
   "inicio": 0.2,
   "fin": 1.0,
   "dur": 0.8,
   "imagen": "tablero blanco con título y 6 etiquetas de bimestre; foto grande de ene-feb entra al centro",
   "cámara": "quieta, foto con entrada de escala",
   "texto_en_pantalla": "how things have changed / but not really; 2026; january - february...",
   "audio": "canción pop suave",
   "transicion_entrada": "corte"
  },
  {
   "n": 3,
   "inicio": 1.0,
   "fin": 1.5,
   "dur": 0.5,
   "imagen": "fotos de ene-feb y mar-abr se suceden grandes con etiqueta blanca encima; la última de cada bimestre aterriza en su casilla",
   "cámara": "quieta",
   "texto_en_pantalla": "jan - feb / mar - apr (etiqueta grande sobre la foto)",
   "audio": "canción",
   "transicion_entrada": "corte"
  },
  {
   "n": 4,
   "inicio": 1.5,
   "fin": 1.8,
   "dur": 0.3,
   "imagen": "fotos de ene-feb y mar-abr se suceden grandes con etiqueta blanca encima; la última de cada bimestre aterriza en su casilla",
   "cámara": "quieta",
   "texto_en_pantalla": "jan - feb / mar - apr (etiqueta grande sobre la foto)",
   "audio": "canción",
   "transicion_entrada": "corte"
  },
  {
   "n": 5,
   "inicio": 1.8,
   "fin": 2.4,
   "dur": 0.6,
   "imagen": "fotos de ene-feb y mar-abr se suceden grandes con etiqueta blanca encima; la última de cada bimestre aterriza en su casilla",
   "cámara": "quieta",
   "texto_en_pantalla": "jan - feb / mar - apr (etiqueta grande sobre la foto)",
   "audio": "canción",
   "transicion_entrada": "corte"
  },
  {
   "n": 6,
   "inicio": 2.4,
   "fin": 3.0,
   "dur": 0.6,
   "imagen": "may-jun, jul-ago, sep-oct: retratos, amigos, verano",
   "cámara": "quieta",
   "texto_en_pantalla": "may - june / july - aug / sept - oct",
   "audio": "canción",
   "transicion_entrada": "corte"
  },
  {
   "n": 7,
   "inicio": 3.0,
   "fin": 3.8,
   "dur": 0.8,
   "imagen": "may-jun, jul-ago, sep-oct: retratos, amigos, verano",
   "cámara": "quieta",
   "texto_en_pantalla": "may - june / july - aug / sept - oct",
   "audio": "canción",
   "transicion_entrada": "corte"
  },
  {
   "n": 8,
   "inicio": 3.8,
   "fin": 4.3,
   "dur": 0.5,
   "imagen": "may-jun, jul-ago, sep-oct: retratos, amigos, verano",
   "cámara": "quieta",
   "texto_en_pantalla": "may - june / july - aug / sept - oct",
   "audio": "canción",
   "transicion_entrada": "corte"
  },
  {
   "n": 9,
   "inicio": 4.3,
   "fin": 5.6,
   "dur": 1.3,
   "imagen": "may-jun, jul-ago, sep-oct: retratos, amigos, verano",
   "cámara": "quieta",
   "texto_en_pantalla": "may - june / july - aug / sept - oct",
   "audio": "canción",
   "transicion_entrada": "corte"
  },
  {
   "n": 10,
   "inicio": 5.6,
   "fin": 6.1,
   "dur": 0.5,
   "imagen": "may-jun, jul-ago, sep-oct: retratos, amigos, verano",
   "cámara": "quieta",
   "texto_en_pantalla": "may - june / july - aug / sept - oct",
   "audio": "canción",
   "transicion_entrada": "corte"
  },
  {
   "n": 11,
   "inicio": 6.1,
   "fin": 6.5,
   "dur": 0.4,
   "imagen": "nov-dic: elevador, vestidos, última foto; el tablero queda casi lleno",
   "cámara": "quieta",
   "texto_en_pantalla": "nov - dec",
   "audio": "canción, termina en frase",
   "transicion_entrada": "corte"
  },
  {
   "n": 12,
   "inicio": 6.5,
   "fin": 7.4,
   "dur": 0.9,
   "imagen": "nov-dic: elevador, vestidos, última foto; el tablero queda casi lleno",
   "cámara": "quieta",
   "texto_en_pantalla": "nov - dec",
   "audio": "canción, termina en frase",
   "transicion_entrada": "corte"
  },
  {
   "n": 13,
   "inicio": 7.4,
   "fin": 7.9,
   "dur": 0.5,
   "imagen": "nov-dic: elevador, vestidos, última foto; el tablero queda casi lleno",
   "cámara": "quieta",
   "texto_en_pantalla": "nov - dec",
   "audio": "canción, termina en frase",
   "transicion_entrada": "corte"
  },
  {
   "n": 14,
   "inicio": 7.9,
   "fin": 8.2,
   "dur": 0.3,
   "imagen": "nov-dic: elevador, vestidos, última foto; el tablero queda casi lleno",
   "cámara": "quieta",
   "texto_en_pantalla": "nov - dec",
   "audio": "canción, termina en frase",
   "transicion_entrada": "corte"
  },
  {
   "n": 15,
   "inicio": 8.2,
   "fin": 8.6,
   "dur": 0.4,
   "imagen": "nov-dic: elevador, vestidos, última foto; el tablero queda casi lleno",
   "cámara": "quieta",
   "texto_en_pantalla": "nov - dec",
   "audio": "canción, termina en frase",
   "transicion_entrada": "corte"
  },
  {
   "n": 16,
   "inicio": 8.6,
   "fin": 9.87,
   "dur": 1.27,
   "imagen": "nov-dic: elevador, vestidos, última foto; el tablero queda casi lleno",
   "cámara": "quieta",
   "texto_en_pantalla": "nov - dec",
   "audio": "canción, termina en frase",
   "transicion_entrada": "corte"
  }
 ]
}
```
