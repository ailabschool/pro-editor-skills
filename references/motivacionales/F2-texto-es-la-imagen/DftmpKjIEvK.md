# F2-texto-es-la-imagen · DftmpKjIEvK
- Enlace: https://www.instagram.com/reel/DftmpKjIEvK/
- Nota del encargo: frase repetida arriba y abajo, diptico tipo libreta
- Duración: None s · Vistas: None · Likes: 43899

## Diagnóstico


- **Duración** 5.2 s · **formato** 9:16 (1440x2560) · un solo encuadre; ~40 cambios de página (cada 0.13 s), ciclo de 1.3 s repetido 4 veces.
- **Gancho 0–3 s**: la pared de texto repetido + el estrobo de fotos en la libreta; se lee la frase en el primer segundo y el resto es ritmo visual.
- **Desarrollo/remate**: no hay progresión; es un loop. La frase (contraste entre generar y crear) es la tesis completa.
- **Texto**: sans mayúsculas pequeña (≈1.6 % del ancho) tipo Helvetica/Inter, gris casi negro sobre papel #E8E8E8, centrada, ~25 renglones arriba y ~17 abajo; cada renglón tiene las dos mitades de la frase con un hueco. Quieto toda la pieza.
- **Imagen**: libreta de espiral abierta al centro (90 % del ancho), dos fotos editoriales B/N por página que cambian alternadas (izquierda, luego derecha) cada 4 cuadros. Fondo de papel con grano leve.
- **Sonido**: música ambiental sin voz; los cambios no van al beat, van al cuadro (estrobo).
- **Por qué funciona**: frase de identidad para creativos/directores de arte; se comparte como manifiesto. Corto y en loop: muchas repeticiones.
- **Se puede copiar**: patrón de frase repetida, díptico de espiral, estrobo alternado, loop exacto. **No**: las fotos (generadas por terceros) ni la frase literal.

## Técnicas

```json
{
 "video": "DftmpKjIEvK",
 "familia": "F2",
 "techniques": [
  {
   "nombre": "frase repetida como textura",
   "categoria": "texto",
   "t_inicio": 0,
   "t_fin": 5.23,
   "descripcion": "La frase (dos mitades separadas por un hueco) se repite en todos los renglones arriba y abajo del díptico: el texto es el fondo.",
   "como_replicar": "patron: sans mayúsculas tam 0.016 del ancho, interlineado 1.3, gris casi negro #2A2A2A sobre #E8E8E8",
   "copiable": true
  },
  {
   "nombre": "díptico tipo libreta",
   "categoria": "imagen",
   "t_inicio": 0,
   "t_fin": 5.23,
   "descripcion": "Dos fotos verticales lado a lado con un lomo de espiral; ocupa 90 % del ancho y ~27 % de la altura, centrado.",
   "como_replicar": "libreta caja [0.08,0.365,0.84,0.27], lomo 0.04, anillos 9",
   "copiable": true
  },
  {
   "nombre": "estrobo alternado de páginas",
   "categoria": "ritmo",
   "t_inicio": 0,
   "t_fin": 5.23,
   "descripcion": "Cada página cambia cada 4 cuadros y las dos están desfasadas 2 cuadros: siempre algo se mueve.",
   "como_replicar": "intervalo 0.13 s, desfase 0.065 s; secuencias de 10 imágenes B/N",
   "copiable": true
  },
  {
   "nombre": "loop de 1.3 s",
   "categoria": "estructura",
   "t_inicio": 0,
   "t_fin": 5.23,
   "descripcion": "La secuencia se repite cuatro veces; el video dura 5.2 s y se ve en bucle.",
   "como_replicar": "duración = múltiplo exacto del ciclo (n_imagenes x intervalo)",
   "copiable": true
  },
  {
   "nombre": "moodboard editorial B/N",
   "categoria": "color",
   "t_inicio": 0,
   "t_fin": 5.23,
   "descripcion": "Fotos de moda/objeto en blanco y negro o casi monocromas: coherencia por color, no por tema.",
   "como_replicar": "filtro bn, contraste 1.1",
   "copiable": true
  }
 ]
}
```

## EDL

```json
{
 "video": "DftmpKjIEvK",
 "duracion_s": 5.23,
 "resolucion": "1440x2560",
 "fps": 30,
 "formato": "9:16",
 "planos": [
  {
   "n": 1,
   "inicio": 0.0,
   "fin": 0.13,
   "dur": 0.13,
   "imagen": "papel crema; al centro libreta de espiral abierta con dos fotos editoriales B/N (moda, objetos, retratos); cambia una página alternando izquierda/derecha",
   "camara": "quieta",
   "texto_en_pantalla": "frase repetida en ~25 renglones arriba y ~17 abajo, sans mayúsculas pequeña",
   "audio": "música ambiental (sin voz)",
   "transicion_entrada": "corte"
  },
  {
   "n": 2,
   "inicio": 0.13,
   "fin": 0.26,
   "dur": 0.13,
   "imagen": "papel crema; al centro libreta de espiral abierta con dos fotos editoriales B/N (moda, objetos, retratos); cambia una página alternando izquierda/derecha",
   "camara": "quieta",
   "texto_en_pantalla": "frase repetida en ~25 renglones arriba y ~17 abajo, sans mayúsculas pequeña",
   "audio": "música ambiental (sin voz)",
   "transicion_entrada": "corte"
  },
  {
   "n": 3,
   "inicio": 0.26,
   "fin": 0.39,
   "dur": 0.13,
   "imagen": "papel crema; al centro libreta de espiral abierta con dos fotos editoriales B/N (moda, objetos, retratos); cambia una página alternando izquierda/derecha",
   "camara": "quieta",
   "texto_en_pantalla": "frase repetida en ~25 renglones arriba y ~17 abajo, sans mayúsculas pequeña",
   "audio": "música ambiental (sin voz)",
   "transicion_entrada": "corte"
  },
  {
   "n": 4,
   "inicio": 0.39,
   "fin": 0.52,
   "dur": 0.13,
   "imagen": "papel crema; al centro libreta de espiral abierta con dos fotos editoriales B/N (moda, objetos, retratos); cambia una página alternando izquierda/derecha",
   "camara": "quieta",
   "texto_en_pantalla": "frase repetida en ~25 renglones arriba y ~17 abajo, sans mayúsculas pequeña",
   "audio": "música ambiental (sin voz)",
   "transicion_entrada": "corte"
  },
  {
   "n": 5,
   "inicio": 0.52,
   "fin": 0.65,
   "dur": 0.13,
   "imagen": "papel crema; al centro libreta de espiral abierta con dos fotos editoriales B/N (moda, objetos, retratos); cambia una página alternando izquierda/derecha",
   "camara": "quieta",
   "texto_en_pantalla": "frase repetida en ~25 renglones arriba y ~17 abajo, sans mayúsculas pequeña",
   "audio": "música ambiental (sin voz)",
   "transicion_entrada": "corte"
  },
  {
   "n": 6,
   "inicio": 0.65,
   "fin": 0.78,
   "dur": 0.13,
   "imagen": "papel crema; al centro libreta de espiral abierta con dos fotos editoriales B/N (moda, objetos, retratos); cambia una página alternando izquierda/derecha",
   "camara": "quieta",
   "texto_en_pantalla": "frase repetida en ~25 renglones arriba y ~17 abajo, sans mayúsculas pequeña",
   "audio": "música ambiental (sin voz)",
   "transicion_entrada": "corte"
  },
  {
   "n": 7,
   "inicio": 0.78,
   "fin": 0.91,
   "dur": 0.13,
   "imagen": "papel crema; al centro libreta de espiral abierta con dos fotos editoriales B/N (moda, objetos, retratos); cambia una página alternando izquierda/derecha",
   "camara": "quieta",
   "texto_en_pantalla": "frase repetida en ~25 renglones arriba y ~17 abajo, sans mayúsculas pequeña",
   "audio": "música ambiental (sin voz)",
   "transicion_entrada": "corte"
  },
  {
   "n": 8,
   "inicio": 0.91,
   "fin": 1.04,
   "dur": 0.13,
   "imagen": "papel crema; al centro libreta de espiral abierta con dos fotos editoriales B/N (moda, objetos, retratos); cambia una página alternando izquierda/derecha",
   "camara": "quieta",
   "texto_en_pantalla": "frase repetida en ~25 renglones arriba y ~17 abajo, sans mayúsculas pequeña",
   "audio": "música ambiental (sin voz)",
   "transicion_entrada": "corte"
  },
  {
   "n": 9,
   "inicio": 1.04,
   "fin": 1.17,
   "dur": 0.13,
   "imagen": "papel crema; al centro libreta de espiral abierta con dos fotos editoriales B/N (moda, objetos, retratos); cambia una página alternando izquierda/derecha",
   "camara": "quieta",
   "texto_en_pantalla": "frase repetida en ~25 renglones arriba y ~17 abajo, sans mayúsculas pequeña",
   "audio": "música ambiental (sin voz)",
   "transicion_entrada": "corte"
  },
  {
   "n": 10,
   "inicio": 1.17,
   "fin": 1.3,
   "dur": 0.13,
   "imagen": "papel crema; al centro libreta de espiral abierta con dos fotos editoriales B/N (moda, objetos, retratos); cambia una página alternando izquierda/derecha",
   "camara": "quieta",
   "texto_en_pantalla": "frase repetida en ~25 renglones arriba y ~17 abajo, sans mayúsculas pequeña",
   "audio": "música ambiental (sin voz)",
   "transicion_entrada": "corte"
  },
  {
   "n": 11,
   "inicio": 1.3,
   "fin": 1.43,
   "dur": 0.13,
   "imagen": "papel crema; al centro libreta de espiral abierta con dos fotos editoriales B/N (moda, objetos, retratos); cambia una página alternando izquierda/derecha",
   "camara": "quieta",
   "texto_en_pantalla": "frase repetida en ~25 renglones arriba y ~17 abajo, sans mayúsculas pequeña",
   "audio": "música ambiental (sin voz)",
   "transicion_entrada": "corte"
  },
  {
   "n": 12,
   "inicio": 1.43,
   "fin": 1.56,
   "dur": 0.13,
   "imagen": "papel crema; al centro libreta de espiral abierta con dos fotos editoriales B/N (moda, objetos, retratos); cambia una página alternando izquierda/derecha",
   "camara": "quieta",
   "texto_en_pantalla": "frase repetida en ~25 renglones arriba y ~17 abajo, sans mayúsculas pequeña",
   "audio": "música ambiental (sin voz)",
   "transicion_entrada": "corte"
  },
  {
   "n": 13,
   "inicio": 1.56,
   "fin": 1.69,
   "dur": 0.13,
   "imagen": "papel crema; al centro libreta de espiral abierta con dos fotos editoriales B/N (moda, objetos, retratos); cambia una página alternando izquierda/derecha",
   "camara": "quieta",
   "texto_en_pantalla": "frase repetida en ~25 renglones arriba y ~17 abajo, sans mayúsculas pequeña",
   "audio": "música ambiental (sin voz)",
   "transicion_entrada": "corte"
  },
  {
   "n": 14,
   "inicio": 1.69,
   "fin": 1.82,
   "dur": 0.13,
   "imagen": "papel crema; al centro libreta de espiral abierta con dos fotos editoriales B/N (moda, objetos, retratos); cambia una página alternando izquierda/derecha",
   "camara": "quieta",
   "texto_en_pantalla": "frase repetida en ~25 renglones arriba y ~17 abajo, sans mayúsculas pequeña",
   "audio": "música ambiental (sin voz)",
   "transicion_entrada": "corte"
  },
  {
   "n": 15,
   "inicio": 1.82,
   "fin": 1.95,
   "dur": 0.13,
   "imagen": "papel crema; al centro libreta de espiral abierta con dos fotos editoriales B/N (moda, objetos, retratos); cambia una página alternando izquierda/derecha",
   "camara": "quieta",
   "texto_en_pantalla": "frase repetida en ~25 renglones arriba y ~17 abajo, sans mayúsculas pequeña",
   "audio": "música ambiental (sin voz)",
   "transicion_entrada": "corte"
  },
  {
   "n": 16,
   "inicio": 1.95,
   "fin": 2.08,
   "dur": 0.13,
   "imagen": "papel crema; al centro libreta de espiral abierta con dos fotos editoriales B/N (moda, objetos, retratos); cambia una página alternando izquierda/derecha",
   "camara": "quieta",
   "texto_en_pantalla": "frase repetida en ~25 renglones arriba y ~17 abajo, sans mayúsculas pequeña",
   "audio": "música ambiental (sin voz)",
   "transicion_entrada": "corte"
  },
  {
   "n": 17,
   "inicio": 2.08,
   "fin": 2.21,
   "dur": 0.13,
   "imagen": "papel crema; al centro libreta de espiral abierta con dos fotos editoriales B/N (moda, objetos, retratos); cambia una página alternando izquierda/derecha",
   "camara": "quieta",
   "texto_en_pantalla": "frase repetida en ~25 renglones arriba y ~17 abajo, sans mayúsculas pequeña",
   "audio": "música ambiental (sin voz)",
   "transicion_entrada": "corte"
  },
  {
   "n": 18,
   "inicio": 2.21,
   "fin": 2.34,
   "dur": 0.13,
   "imagen": "papel crema; al centro libreta de espiral abierta con dos fotos editoriales B/N (moda, objetos, retratos); cambia una página alternando izquierda/derecha",
   "camara": "quieta",
   "texto_en_pantalla": "frase repetida en ~25 renglones arriba y ~17 abajo, sans mayúsculas pequeña",
   "audio": "música ambiental (sin voz)",
   "transicion_entrada": "corte"
  },
  {
   "n": 19,
   "inicio": 2.34,
   "fin": 2.47,
   "dur": 0.13,
   "imagen": "papel crema; al centro libreta de espiral abierta con dos fotos editoriales B/N (moda, objetos, retratos); cambia una página alternando izquierda/derecha",
   "camara": "quieta",
   "texto_en_pantalla": "frase repetida en ~25 renglones arriba y ~17 abajo, sans mayúsculas pequeña",
   "audio": "música ambiental (sin voz)",
   "transicion_entrada": "corte"
  },
  {
   "n": 20,
   "inicio": 2.47,
   "fin": 2.6,
   "dur": 0.13,
   "imagen": "papel crema; al centro libreta de espiral abierta con dos fotos editoriales B/N (moda, objetos, retratos); cambia una página alternando izquierda/derecha",
   "camara": "quieta",
   "texto_en_pantalla": "frase repetida en ~25 renglones arriba y ~17 abajo, sans mayúsculas pequeña",
   "audio": "música ambiental (sin voz)",
   "transicion_entrada": "corte"
  },
  {
   "n": 21,
   "inicio": 2.6,
   "fin": 2.73,
   "dur": 0.13,
   "imagen": "papel crema; al centro libreta de espiral abierta con dos fotos editoriales B/N (moda, objetos, retratos); cambia una página alternando izquierda/derecha",
   "camara": "quieta",
   "texto_en_pantalla": "frase repetida en ~25 renglones arriba y ~17 abajo, sans mayúsculas pequeña",
   "audio": "música ambiental (sin voz)",
   "transicion_entrada": "corte"
  },
  {
   "n": 22,
   "inicio": 2.73,
   "fin": 2.86,
   "dur": 0.13,
   "imagen": "papel crema; al centro libreta de espiral abierta con dos fotos editoriales B/N (moda, objetos, retratos); cambia una página alternando izquierda/derecha",
   "camara": "quieta",
   "texto_en_pantalla": "frase repetida en ~25 renglones arriba y ~17 abajo, sans mayúsculas pequeña",
   "audio": "música ambiental (sin voz)",
   "transicion_entrada": "corte"
  },
  {
   "n": 23,
   "inicio": 2.86,
   "fin": 2.99,
   "dur": 0.13,
   "imagen": "papel crema; al centro libreta de espiral abierta con dos fotos editoriales B/N (moda, objetos, retratos); cambia una página alternando izquierda/derecha",
   "camara": "quieta",
   "texto_en_pantalla": "frase repetida en ~25 renglones arriba y ~17 abajo, sans mayúsculas pequeña",
   "audio": "música ambiental (sin voz)",
   "transicion_entrada": "corte"
  },
  {
   "n": 24,
   "inicio": 2.99,
   "fin": 3.12,
   "dur": 0.13,
   "imagen": "papel crema; al centro libreta de espiral abierta con dos fotos editoriales B/N (moda, objetos, retratos); cambia una página alternando izquierda/derecha",
   "camara": "quieta",
   "texto_en_pantalla": "frase repetida en ~25 renglones arriba y ~17 abajo, sans mayúsculas pequeña",
   "audio": "música ambiental (sin voz)",
   "transicion_entrada": "corte"
  },
  {
   "n": 25,
   "inicio": 3.12,
   "fin": 3.25,
   "dur": 0.13,
   "imagen": "papel crema; al centro libreta de espiral abierta con dos fotos editoriales B/N (moda, objetos, retratos); cambia una página alternando izquierda/derecha",
   "camara": "quieta",
   "texto_en_pantalla": "frase repetida en ~25 renglones arriba y ~17 abajo, sans mayúsculas pequeña",
   "audio": "música ambiental (sin voz)",
   "transicion_entrada": "corte"
  },
  {
   "n": 26,
   "inicio": 3.25,
   "fin": 3.38,
   "dur": 0.13,
   "imagen": "papel crema; al centro libreta de espiral abierta con dos fotos editoriales B/N (moda, objetos, retratos); cambia una página alternando izquierda/derecha",
   "camara": "quieta",
   "texto_en_pantalla": "frase repetida en ~25 renglones arriba y ~17 abajo, sans mayúsculas pequeña",
   "audio": "música ambiental (sin voz)",
   "transicion_entrada": "corte"
  },
  {
   "n": 27,
   "inicio": 3.38,
   "fin": 3.51,
   "dur": 0.13,
   "imagen": "papel crema; al centro libreta de espiral abierta con dos fotos editoriales B/N (moda, objetos, retratos); cambia una página alternando izquierda/derecha",
   "camara": "quieta",
   "texto_en_pantalla": "frase repetida en ~25 renglones arriba y ~17 abajo, sans mayúsculas pequeña",
   "audio": "música ambiental (sin voz)",
   "transicion_entrada": "corte"
  },
  {
   "n": 28,
   "inicio": 3.51,
   "fin": 3.64,
   "dur": 0.13,
   "imagen": "papel crema; al centro libreta de espiral abierta con dos fotos editoriales B/N (moda, objetos, retratos); cambia una página alternando izquierda/derecha",
   "camara": "quieta",
   "texto_en_pantalla": "frase repetida en ~25 renglones arriba y ~17 abajo, sans mayúsculas pequeña",
   "audio": "música ambiental (sin voz)",
   "transicion_entrada": "corte"
  },
  {
   "n": 29,
   "inicio": 3.64,
   "fin": 3.77,
   "dur": 0.13,
   "imagen": "papel crema; al centro libreta de espiral abierta con dos fotos editoriales B/N (moda, objetos, retratos); cambia una página alternando izquierda/derecha",
   "camara": "quieta",
   "texto_en_pantalla": "frase repetida en ~25 renglones arriba y ~17 abajo, sans mayúsculas pequeña",
   "audio": "música ambiental (sin voz)",
   "transicion_entrada": "corte"
  },
  {
   "n": 30,
   "inicio": 3.77,
   "fin": 3.9,
   "dur": 0.13,
   "imagen": "papel crema; al centro libreta de espiral abierta con dos fotos editoriales B/N (moda, objetos, retratos); cambia una página alternando izquierda/derecha",
   "camara": "quieta",
   "texto_en_pantalla": "frase repetida en ~25 renglones arriba y ~17 abajo, sans mayúsculas pequeña",
   "audio": "música ambiental (sin voz)",
   "transicion_entrada": "corte"
  },
  {
   "n": 31,
   "inicio": 3.9,
   "fin": 4.03,
   "dur": 0.13,
   "imagen": "papel crema; al centro libreta de espiral abierta con dos fotos editoriales B/N (moda, objetos, retratos); cambia una página alternando izquierda/derecha",
   "camara": "quieta",
   "texto_en_pantalla": "frase repetida en ~25 renglones arriba y ~17 abajo, sans mayúsculas pequeña",
   "audio": "música ambiental (sin voz)",
   "transicion_entrada": "corte"
  },
  {
   "n": 32,
   "inicio": 4.03,
   "fin": 4.16,
   "dur": 0.13,
   "imagen": "papel crema; al centro libreta de espiral abierta con dos fotos editoriales B/N (moda, objetos, retratos); cambia una página alternando izquierda/derecha",
   "camara": "quieta",
   "texto_en_pantalla": "frase repetida en ~25 renglones arriba y ~17 abajo, sans mayúsculas pequeña",
   "audio": "música ambiental (sin voz)",
   "transicion_entrada": "corte"
  },
  {
   "n": 33,
   "inicio": 4.16,
   "fin": 4.29,
   "dur": 0.13,
   "imagen": "papel crema; al centro libreta de espiral abierta con dos fotos editoriales B/N (moda, objetos, retratos); cambia una página alternando izquierda/derecha",
   "camara": "quieta",
   "texto_en_pantalla": "frase repetida en ~25 renglones arriba y ~17 abajo, sans mayúsculas pequeña",
   "audio": "música ambiental (sin voz)",
   "transicion_entrada": "corte"
  },
  {
   "n": 34,
   "inicio": 4.29,
   "fin": 4.42,
   "dur": 0.13,
   "imagen": "papel crema; al centro libreta de espiral abierta con dos fotos editoriales B/N (moda, objetos, retratos); cambia una página alternando izquierda/derecha",
   "camara": "quieta",
   "texto_en_pantalla": "frase repetida en ~25 renglones arriba y ~17 abajo, sans mayúsculas pequeña",
   "audio": "música ambiental (sin voz)",
   "transicion_entrada": "corte"
  },
  {
   "n": 35,
   "inicio": 4.42,
   "fin": 4.55,
   "dur": 0.13,
   "imagen": "papel crema; al centro libreta de espiral abierta con dos fotos editoriales B/N (moda, objetos, retratos); cambia una página alternando izquierda/derecha",
   "camara": "quieta",
   "texto_en_pantalla": "frase repetida en ~25 renglones arriba y ~17 abajo, sans mayúsculas pequeña",
   "audio": "música ambiental (sin voz)",
   "transicion_entrada": "corte"
  },
  {
   "n": 36,
   "inicio": 4.55,
   "fin": 4.68,
   "dur": 0.13,
   "imagen": "papel crema; al centro libreta de espiral abierta con dos fotos editoriales B/N (moda, objetos, retratos); cambia una página alternando izquierda/derecha",
   "camara": "quieta",
   "texto_en_pantalla": "frase repetida en ~25 renglones arriba y ~17 abajo, sans mayúsculas pequeña",
   "audio": "música ambiental (sin voz)",
   "transicion_entrada": "corte"
  },
  {
   "n": 37,
   "inicio": 4.68,
   "fin": 4.81,
   "dur": 0.13,
   "imagen": "papel crema; al centro libreta de espiral abierta con dos fotos editoriales B/N (moda, objetos, retratos); cambia una página alternando izquierda/derecha",
   "camara": "quieta",
   "texto_en_pantalla": "frase repetida en ~25 renglones arriba y ~17 abajo, sans mayúsculas pequeña",
   "audio": "música ambiental (sin voz)",
   "transicion_entrada": "corte"
  },
  {
   "n": 38,
   "inicio": 4.81,
   "fin": 4.94,
   "dur": 0.13,
   "imagen": "papel crema; al centro libreta de espiral abierta con dos fotos editoriales B/N (moda, objetos, retratos); cambia una página alternando izquierda/derecha",
   "camara": "quieta",
   "texto_en_pantalla": "frase repetida en ~25 renglones arriba y ~17 abajo, sans mayúsculas pequeña",
   "audio": "música ambiental (sin voz)",
   "transicion_entrada": "corte"
  },
  {
   "n": 39,
   "inicio": 4.94,
   "fin": 5.07,
   "dur": 0.13,
   "imagen": "papel crema; al centro libreta de espiral abierta con dos fotos editoriales B/N (moda, objetos, retratos); cambia una página alternando izquierda/derecha",
   "camara": "quieta",
   "texto_en_pantalla": "frase repetida en ~25 renglones arriba y ~17 abajo, sans mayúsculas pequeña",
   "audio": "música ambiental (sin voz)",
   "transicion_entrada": "corte"
  },
  {
   "n": 40,
   "inicio": 5.07,
   "fin": 5.2,
   "dur": 0.13,
   "imagen": "papel crema; al centro libreta de espiral abierta con dos fotos editoriales B/N (moda, objetos, retratos); cambia una página alternando izquierda/derecha",
   "camara": "quieta",
   "texto_en_pantalla": "frase repetida en ~25 renglones arriba y ~17 abajo, sans mayúsculas pequeña",
   "audio": "música ambiental (sin voz)",
   "transicion_entrada": "corte"
  },
  {
   "n": 41,
   "inicio": 5.2,
   "fin": 5.23,
   "dur": 0.03,
   "imagen": "papel crema; al centro libreta de espiral abierta con dos fotos editoriales B/N (moda, objetos, retratos); cambia una página alternando izquierda/derecha",
   "camara": "quieta",
   "texto_en_pantalla": "frase repetida en ~25 renglones arriba y ~17 abajo, sans mayúsculas pequeña",
   "audio": "música ambiental (sin voz)",
   "transicion_entrada": "corte"
  }
 ],
 "nota": "cada página cambia cada ~0.13 s (4 cuadros), izquierda y derecha desfasadas 2 cuadros; ciclo de 1.3 s que se repite 4 veces (loop perfecto)"
}
```
