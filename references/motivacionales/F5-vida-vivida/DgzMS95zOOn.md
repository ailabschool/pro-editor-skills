# F5-vida-vivida · DgzMS95zOOn
- Enlace: https://www.instagram.com/reel/DgzMS95zOOn/
- Nota del encargo: historia narrada
- Duración: None s · Vistas: None · Likes: 507

## Diagnóstico


- Enlace: https://www.instagram.com/reel/DgzMS95zOOn/ · nota del encargo: historia narrada
- Duración 67.0 s · 1916x1078 · 30 fps · formato: banda horizontal (16:9)
- Planos: 101 · duración media 0.66 s · mediana 0.47 s · tempo detectado ~121 bpm

## Estructura
- **Gancho 0-3 s:** Imagen espacial + primera frase de historia ('en 1977 enviamos...') con palabras que aparecen una a una.
- **Desarrollo:** Historia de la humanidad contada con match cuts por forma (circulos) y archivo; palabra clave en pantalla por cada golpe de voz.
- **Remate / cierre:** Del disco de oro a las historias de hoy en pantallas; CTA de marca.

## Texto
Sans blanca ~1.6 % de alto, 1-3 palabras al centro, sincronizadas a la voz.

## Imagen
Archivo granulado, viñeta, tonos frios; 100 cortes en 67 s (0.67 s promedio).

## Sonido
Voz masculina grave + música orquestal; cortes guiados por la voz (R bajo con la rejilla). Cortes vs golpes (medición propia): 30 % a <=80 ms de un golpe (azar 33 %); 59 % si se cuenta medio golpe (azar ~66 %).

## Por qué funciona
Historia grande y conmovedora con remate de marca; se comparte por el dato.

## Qué se puede copiar y qué no
Copiable: match cuts por forma, palabra por golpe de voz, arco de historia. No copiar: clips de películas/creadores.

Archivos: `edl.json` (planos), `techniques.json` (técnicas reutilizables). Análisis de ritmo hecho con `beats.py` de la skill `reel-vida-vivida-montaje`.

## Técnicas

```json
{
 "video": "DgzMS95zOOn",
 "familia": "F5",
 "techniques": [
  {
   "nombre": "match cut por forma circular",
   "categoria": "transición",
   "t_inicio": 5.0,
   "t_fin": 9.0,
   "descripcion": "Objetos circulares alineados en el mismo lugar del cuadro.",
   "como_replicar": "Centro del circulo en la misma posición (+-3 % del ancho) en planos de 0.3-0.5 s.",
   "copiable": true
  },
  {
   "nombre": "palabra por golpe de voz",
   "categoria": "texto",
   "t_inicio": 0,
   "t_fin": 67,
   "descripcion": "Solo la palabra clave de cada frase aparece al centro.",
   "como_replicar": "Sans 1.6 % alto, blanca, entra en el cuadro de la silaba tonica.",
   "copiable": true
  }
 ]
}
```

## EDL

```json
{
 "video": "DgzMS95zOOn",
 "duracion_s": 67.0,
 "resolucion": "1916x1078",
 "fps": 29.97,
 "formato": "banda horizontal (16:9)",
 "tempo_bpm_detectado": 120.5,
 "nota": "Cortes detectados por diferencia de cuadros (umbral adaptativo) y revisados en hoja de contacto; las descripciones se agrupan por tramo. Algunos 'planos' pueden ser cambios de texto o de encuadre dentro de la misma toma.",
 "planos": [
  {
   "n": 1,
   "inicio": 0.0,
   "fin": 0.234,
   "dur": 0.234,
   "imagen": "planeta, hilo de luz, figura prehistorica, mapa estelar, horizonte terrestre, rueda de piedra -> timon -> llanta de avion -> ventana de cohete",
   "cámara": "archivo y stock, match cuts circulares",
   "texto_en_pantalla": "palabras sueltas blancas al centro",
   "audio": "voz masculina narrativa + música",
   "transicion_entrada": "inicio"
  },
  {
   "n": 2,
   "inicio": 0.234,
   "fin": 0.934,
   "dur": 0.7,
   "imagen": "planeta, hilo de luz, figura prehistorica, mapa estelar, horizonte terrestre, rueda de piedra -> timon -> llanta de avion -> ventana de cohete",
   "cámara": "archivo y stock, match cuts circulares",
   "texto_en_pantalla": "palabras sueltas blancas al centro",
   "audio": "voz masculina narrativa + música",
   "transicion_entrada": "match cut"
  },
  {
   "n": 3,
   "inicio": 0.934,
   "fin": 2.436,
   "dur": 1.502,
   "imagen": "planeta, hilo de luz, figura prehistorica, mapa estelar, horizonte terrestre, rueda de piedra -> timon -> llanta de avion -> ventana de cohete",
   "cámara": "archivo y stock, match cuts circulares",
   "texto_en_pantalla": "palabras sueltas blancas al centro",
   "audio": "voz masculina narrativa + música",
   "transicion_entrada": "match cut"
  },
  {
   "n": 4,
   "inicio": 2.436,
   "fin": 2.97,
   "dur": 0.534,
   "imagen": "planeta, hilo de luz, figura prehistorica, mapa estelar, horizonte terrestre, rueda de piedra -> timon -> llanta de avion -> ventana de cohete",
   "cámara": "archivo y stock, match cuts circulares",
   "texto_en_pantalla": "palabras sueltas blancas al centro",
   "audio": "voz masculina narrativa + música",
   "transicion_entrada": "match cut"
  },
  {
   "n": 5,
   "inicio": 2.97,
   "fin": 3.47,
   "dur": 0.5,
   "imagen": "planeta, hilo de luz, figura prehistorica, mapa estelar, horizonte terrestre, rueda de piedra -> timon -> llanta de avion -> ventana de cohete",
   "cámara": "archivo y stock, match cuts circulares",
   "texto_en_pantalla": "palabras sueltas blancas al centro",
   "audio": "voz masculina narrativa + música",
   "transicion_entrada": "match cut"
  },
  {
   "n": 6,
   "inicio": 3.47,
   "fin": 5.005,
   "dur": 1.535,
   "imagen": "planeta, hilo de luz, figura prehistorica, mapa estelar, horizonte terrestre, rueda de piedra -> timon -> llanta de avion -> ventana de cohete",
   "cámara": "archivo y stock, match cuts circulares",
   "texto_en_pantalla": "palabras sueltas blancas al centro",
   "audio": "voz masculina narrativa + música",
   "transicion_entrada": "match cut"
  },
  {
   "n": 7,
   "inicio": 5.005,
   "fin": 5.272,
   "dur": 0.267,
   "imagen": "planeta, hilo de luz, figura prehistorica, mapa estelar, horizonte terrestre, rueda de piedra -> timon -> llanta de avion -> ventana de cohete",
   "cámara": "archivo y stock, match cuts circulares",
   "texto_en_pantalla": "palabras sueltas blancas al centro",
   "audio": "voz masculina narrativa + música",
   "transicion_entrada": "match cut"
  },
  {
   "n": 8,
   "inicio": 5.272,
   "fin": 5.506,
   "dur": 0.234,
   "imagen": "planeta, hilo de luz, figura prehistorica, mapa estelar, horizonte terrestre, rueda de piedra -> timon -> llanta de avion -> ventana de cohete",
   "cámara": "archivo y stock, match cuts circulares",
   "texto_en_pantalla": "palabras sueltas blancas al centro",
   "audio": "voz masculina narrativa + música",
   "transicion_entrada": "match cut"
  },
  {
   "n": 9,
   "inicio": 5.506,
   "fin": 5.772,
   "dur": 0.266,
   "imagen": "planeta, hilo de luz, figura prehistorica, mapa estelar, horizonte terrestre, rueda de piedra -> timon -> llanta de avion -> ventana de cohete",
   "cámara": "archivo y stock, match cuts circulares",
   "texto_en_pantalla": "palabras sueltas blancas al centro",
   "audio": "voz masculina narrativa + música",
   "transicion_entrada": "match cut"
  },
  {
   "n": 10,
   "inicio": 5.772,
   "fin": 6.173,
   "dur": 0.401,
   "imagen": "planeta, hilo de luz, figura prehistorica, mapa estelar, horizonte terrestre, rueda de piedra -> timon -> llanta de avion -> ventana de cohete",
   "cámara": "archivo y stock, match cuts circulares",
   "texto_en_pantalla": "palabras sueltas blancas al centro",
   "audio": "voz masculina narrativa + música",
   "transicion_entrada": "match cut"
  },
  {
   "n": 11,
   "inicio": 6.173,
   "fin": 6.507,
   "dur": 0.334,
   "imagen": "planeta, hilo de luz, figura prehistorica, mapa estelar, horizonte terrestre, rueda de piedra -> timon -> llanta de avion -> ventana de cohete",
   "cámara": "archivo y stock, match cuts circulares",
   "texto_en_pantalla": "palabras sueltas blancas al centro",
   "audio": "voz masculina narrativa + música",
   "transicion_entrada": "match cut"
  },
  {
   "n": 12,
   "inicio": 6.507,
   "fin": 6.84,
   "dur": 0.333,
   "imagen": "planeta, hilo de luz, figura prehistorica, mapa estelar, horizonte terrestre, rueda de piedra -> timon -> llanta de avion -> ventana de cohete",
   "cámara": "archivo y stock, match cuts circulares",
   "texto_en_pantalla": "palabras sueltas blancas al centro",
   "audio": "voz masculina narrativa + música",
   "transicion_entrada": "match cut"
  },
  {
   "n": 13,
   "inicio": 6.84,
   "fin": 7.608,
   "dur": 0.768,
   "imagen": "planeta, hilo de luz, figura prehistorica, mapa estelar, horizonte terrestre, rueda de piedra -> timon -> llanta de avion -> ventana de cohete",
   "cámara": "archivo y stock, match cuts circulares",
   "texto_en_pantalla": "palabras sueltas blancas al centro",
   "audio": "voz masculina narrativa + música",
   "transicion_entrada": "match cut"
  },
  {
   "n": 14,
   "inicio": 7.608,
   "fin": 7.841,
   "dur": 0.233,
   "imagen": "planeta, hilo de luz, figura prehistorica, mapa estelar, horizonte terrestre, rueda de piedra -> timon -> llanta de avion -> ventana de cohete",
   "cámara": "archivo y stock, match cuts circulares",
   "texto_en_pantalla": "palabras sueltas blancas al centro",
   "audio": "voz masculina narrativa + música",
   "transicion_entrada": "match cut"
  },
  {
   "n": 15,
   "inicio": 7.841,
   "fin": 8.442,
   "dur": 0.601,
   "imagen": "planeta, hilo de luz, figura prehistorica, mapa estelar, horizonte terrestre, rueda de piedra -> timon -> llanta de avion -> ventana de cohete",
   "cámara": "archivo y stock, match cuts circulares",
   "texto_en_pantalla": "palabras sueltas blancas al centro",
   "audio": "voz masculina narrativa + música",
   "transicion_entrada": "match cut"
  },
  {
   "n": 16,
   "inicio": 8.442,
   "fin": 8.842,
   "dur": 0.4,
   "imagen": "planeta, hilo de luz, figura prehistorica, mapa estelar, horizonte terrestre, rueda de piedra -> timon -> llanta de avion -> ventana de cohete",
   "cámara": "archivo y stock, match cuts circulares",
   "texto_en_pantalla": "palabras sueltas blancas al centro",
   "audio": "voz masculina narrativa + música",
   "transicion_entrada": "match cut"
  },
  {
   "n": 17,
   "inicio": 8.842,
   "fin": 9.843,
   "dur": 1.001,
   "imagen": "pinturas rupestres, aviones antiguos, carreta, mar picado, montañistas, Mona Lisa, discurso histórico, libros antiguos, Tierra, Jupiter",
   "cámara": "archivo",
   "texto_en_pantalla": "palabras sueltas",
   "audio": "voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 18,
   "inicio": 9.843,
   "fin": 10.177,
   "dur": 0.334,
   "imagen": "pinturas rupestres, aviones antiguos, carreta, mar picado, montañistas, Mona Lisa, discurso histórico, libros antiguos, Tierra, Jupiter",
   "cámara": "archivo",
   "texto_en_pantalla": "palabras sueltas",
   "audio": "voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 19,
   "inicio": 10.177,
   "fin": 10.611,
   "dur": 0.434,
   "imagen": "pinturas rupestres, aviones antiguos, carreta, mar picado, montañistas, Mona Lisa, discurso histórico, libros antiguos, Tierra, Jupiter",
   "cámara": "archivo",
   "texto_en_pantalla": "palabras sueltas",
   "audio": "voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 20,
   "inicio": 10.611,
   "fin": 10.844,
   "dur": 0.233,
   "imagen": "pinturas rupestres, aviones antiguos, carreta, mar picado, montañistas, Mona Lisa, discurso histórico, libros antiguos, Tierra, Jupiter",
   "cámara": "archivo",
   "texto_en_pantalla": "palabras sueltas",
   "audio": "voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 21,
   "inicio": 10.844,
   "fin": 12.446,
   "dur": 1.602,
   "imagen": "pinturas rupestres, aviones antiguos, carreta, mar picado, montañistas, Mona Lisa, discurso histórico, libros antiguos, Tierra, Jupiter",
   "cámara": "archivo",
   "texto_en_pantalla": "palabras sueltas",
   "audio": "voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 22,
   "inicio": 12.446,
   "fin": 12.679,
   "dur": 0.233,
   "imagen": "pinturas rupestres, aviones antiguos, carreta, mar picado, montañistas, Mona Lisa, discurso histórico, libros antiguos, Tierra, Jupiter",
   "cámara": "archivo",
   "texto_en_pantalla": "palabras sueltas",
   "audio": "voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 23,
   "inicio": 12.679,
   "fin": 13.08,
   "dur": 0.401,
   "imagen": "pinturas rupestres, aviones antiguos, carreta, mar picado, montañistas, Mona Lisa, discurso histórico, libros antiguos, Tierra, Jupiter",
   "cámara": "archivo",
   "texto_en_pantalla": "palabras sueltas",
   "audio": "voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 24,
   "inicio": 13.08,
   "fin": 13.313,
   "dur": 0.233,
   "imagen": "pinturas rupestres, aviones antiguos, carreta, mar picado, montañistas, Mona Lisa, discurso histórico, libros antiguos, Tierra, Jupiter",
   "cámara": "archivo",
   "texto_en_pantalla": "palabras sueltas",
   "audio": "voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 25,
   "inicio": 13.313,
   "fin": 14.147,
   "dur": 0.834,
   "imagen": "pinturas rupestres, aviones antiguos, carreta, mar picado, montañistas, Mona Lisa, discurso histórico, libros antiguos, Tierra, Jupiter",
   "cámara": "archivo",
   "texto_en_pantalla": "palabras sueltas",
   "audio": "voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 26,
   "inicio": 14.147,
   "fin": 14.448,
   "dur": 0.301,
   "imagen": "pinturas rupestres, aviones antiguos, carreta, mar picado, montañistas, Mona Lisa, discurso histórico, libros antiguos, Tierra, Jupiter",
   "cámara": "archivo",
   "texto_en_pantalla": "palabras sueltas",
   "audio": "voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 27,
   "inicio": 14.448,
   "fin": 14.915,
   "dur": 0.467,
   "imagen": "pinturas rupestres, aviones antiguos, carreta, mar picado, montañistas, Mona Lisa, discurso histórico, libros antiguos, Tierra, Jupiter",
   "cámara": "archivo",
   "texto_en_pantalla": "palabras sueltas",
   "audio": "voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 28,
   "inicio": 14.915,
   "fin": 15.916,
   "dur": 1.001,
   "imagen": "pinturas rupestres, aviones antiguos, carreta, mar picado, montañistas, Mona Lisa, discurso histórico, libros antiguos, Tierra, Jupiter",
   "cámara": "archivo",
   "texto_en_pantalla": "palabras sueltas",
   "audio": "voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 29,
   "inicio": 15.916,
   "fin": 17.017,
   "dur": 1.101,
   "imagen": "pinturas rupestres, aviones antiguos, carreta, mar picado, montañistas, Mona Lisa, discurso histórico, libros antiguos, Tierra, Jupiter",
   "cámara": "archivo",
   "texto_en_pantalla": "palabras sueltas",
   "audio": "voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 30,
   "inicio": 17.017,
   "fin": 17.784,
   "dur": 0.767,
   "imagen": "pinturas rupestres, aviones antiguos, carreta, mar picado, montañistas, Mona Lisa, discurso histórico, libros antiguos, Tierra, Jupiter",
   "cámara": "archivo",
   "texto_en_pantalla": "palabras sueltas",
   "audio": "voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 31,
   "inicio": 17.784,
   "fin": 18.819,
   "dur": 1.035,
   "imagen": "pinturas rupestres, aviones antiguos, carreta, mar picado, montañistas, Mona Lisa, discurso histórico, libros antiguos, Tierra, Jupiter",
   "cámara": "archivo",
   "texto_en_pantalla": "palabras sueltas",
   "audio": "voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 32,
   "inicio": 18.819,
   "fin": 19.086,
   "dur": 0.267,
   "imagen": "pinturas rupestres, aviones antiguos, carreta, mar picado, montañistas, Mona Lisa, discurso histórico, libros antiguos, Tierra, Jupiter",
   "cámara": "archivo",
   "texto_en_pantalla": "palabras sueltas",
   "audio": "voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 33,
   "inicio": 19.086,
   "fin": 20.153,
   "dur": 1.067,
   "imagen": "pinturas rupestres, aviones antiguos, carreta, mar picado, montañistas, Mona Lisa, discurso histórico, libros antiguos, Tierra, Jupiter",
   "cámara": "archivo",
   "texto_en_pantalla": "palabras sueltas",
   "audio": "voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 34,
   "inicio": 20.153,
   "fin": 21.421,
   "dur": 1.268,
   "imagen": "pinturas rupestres, aviones antiguos, carreta, mar picado, montañistas, Mona Lisa, discurso histórico, libros antiguos, Tierra, Jupiter",
   "cámara": "archivo",
   "texto_en_pantalla": "palabras sueltas",
   "audio": "voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 35,
   "inicio": 21.421,
   "fin": 21.989,
   "dur": 0.568,
   "imagen": "pinturas rupestres, aviones antiguos, carreta, mar picado, montañistas, Mona Lisa, discurso histórico, libros antiguos, Tierra, Jupiter",
   "cámara": "archivo",
   "texto_en_pantalla": "palabras sueltas",
   "audio": "voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 36,
   "inicio": 21.989,
   "fin": 22.289,
   "dur": 0.3,
   "imagen": "pinturas rupestres, aviones antiguos, carreta, mar picado, montañistas, Mona Lisa, discurso histórico, libros antiguos, Tierra, Jupiter",
   "cámara": "archivo",
   "texto_en_pantalla": "palabras sueltas",
   "audio": "voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 37,
   "inicio": 22.289,
   "fin": 22.689,
   "dur": 0.4,
   "imagen": "pinturas rupestres, aviones antiguos, carreta, mar picado, montañistas, Mona Lisa, discurso histórico, libros antiguos, Tierra, Jupiter",
   "cámara": "archivo",
   "texto_en_pantalla": "palabras sueltas",
   "audio": "voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 38,
   "inicio": 22.689,
   "fin": 22.923,
   "dur": 0.234,
   "imagen": "pinturas rupestres, aviones antiguos, carreta, mar picado, montañistas, Mona Lisa, discurso histórico, libros antiguos, Tierra, Jupiter",
   "cámara": "archivo",
   "texto_en_pantalla": "palabras sueltas",
   "audio": "voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 39,
   "inicio": 22.923,
   "fin": 23.257,
   "dur": 0.334,
   "imagen": "pinturas rupestres, aviones antiguos, carreta, mar picado, montañistas, Mona Lisa, discurso histórico, libros antiguos, Tierra, Jupiter",
   "cámara": "archivo",
   "texto_en_pantalla": "palabras sueltas",
   "audio": "voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 40,
   "inicio": 23.257,
   "fin": 23.524,
   "dur": 0.267,
   "imagen": "pinturas rupestres, aviones antiguos, carreta, mar picado, montañistas, Mona Lisa, discurso histórico, libros antiguos, Tierra, Jupiter",
   "cámara": "archivo",
   "texto_en_pantalla": "palabras sueltas",
   "audio": "voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 41,
   "inicio": 23.524,
   "fin": 23.857,
   "dur": 0.333,
   "imagen": "pinturas rupestres, aviones antiguos, carreta, mar picado, montañistas, Mona Lisa, discurso histórico, libros antiguos, Tierra, Jupiter",
   "cámara": "archivo",
   "texto_en_pantalla": "palabras sueltas",
   "audio": "voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 42,
   "inicio": 23.857,
   "fin": 24.958,
   "dur": 1.101,
   "imagen": "pinturas rupestres, aviones antiguos, carreta, mar picado, montañistas, Mona Lisa, discurso histórico, libros antiguos, Tierra, Jupiter",
   "cámara": "archivo",
   "texto_en_pantalla": "palabras sueltas",
   "audio": "voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 43,
   "inicio": 24.958,
   "fin": 28.161,
   "dur": 3.203,
   "imagen": "disco de oro de la sonda, ballenas, risa, beso, latido, sondas Voyager, planetas",
   "cámara": "archivo",
   "texto_en_pantalla": "palabras sueltas",
   "audio": "voz + música que crece",
   "transicion_entrada": "corte"
  },
  {
   "n": 44,
   "inicio": 28.161,
   "fin": 28.695,
   "dur": 0.534,
   "imagen": "disco de oro de la sonda, ballenas, risa, beso, latido, sondas Voyager, planetas",
   "cámara": "archivo",
   "texto_en_pantalla": "palabras sueltas",
   "audio": "voz + música que crece",
   "transicion_entrada": "corte"
  },
  {
   "n": 45,
   "inicio": 28.695,
   "fin": 29.83,
   "dur": 1.135,
   "imagen": "disco de oro de la sonda, ballenas, risa, beso, latido, sondas Voyager, planetas",
   "cámara": "archivo",
   "texto_en_pantalla": "palabras sueltas",
   "audio": "voz + música que crece",
   "transicion_entrada": "corte"
  },
  {
   "n": 46,
   "inicio": 29.83,
   "fin": 30.43,
   "dur": 0.6,
   "imagen": "disco de oro de la sonda, ballenas, risa, beso, latido, sondas Voyager, planetas",
   "cámara": "archivo",
   "texto_en_pantalla": "palabras sueltas",
   "audio": "voz + música que crece",
   "transicion_entrada": "corte"
  },
  {
   "n": 47,
   "inicio": 30.43,
   "fin": 31.198,
   "dur": 0.768,
   "imagen": "disco de oro de la sonda, ballenas, risa, beso, latido, sondas Voyager, planetas",
   "cámara": "archivo",
   "texto_en_pantalla": "palabras sueltas",
   "audio": "voz + música que crece",
   "transicion_entrada": "corte"
  },
  {
   "n": 48,
   "inicio": 31.198,
   "fin": 32.199,
   "dur": 1.001,
   "imagen": "disco de oro de la sonda, ballenas, risa, beso, latido, sondas Voyager, planetas",
   "cámara": "archivo",
   "texto_en_pantalla": "palabras sueltas",
   "audio": "voz + música que crece",
   "transicion_entrada": "corte"
  },
  {
   "n": 49,
   "inicio": 32.199,
   "fin": 33.934,
   "dur": 1.735,
   "imagen": "disco de oro de la sonda, ballenas, risa, beso, latido, sondas Voyager, planetas",
   "cámara": "archivo",
   "texto_en_pantalla": "palabras sueltas",
   "audio": "voz + música que crece",
   "transicion_entrada": "corte"
  },
  {
   "n": 50,
   "inicio": 33.934,
   "fin": 35.035,
   "dur": 1.101,
   "imagen": "disco de oro de la sonda, ballenas, risa, beso, latido, sondas Voyager, planetas",
   "cámara": "archivo",
   "texto_en_pantalla": "palabras sueltas",
   "audio": "voz + música que crece",
   "transicion_entrada": "corte"
  },
  {
   "n": 51,
   "inicio": 35.035,
   "fin": 35.602,
   "dur": 0.567,
   "imagen": "disco de oro de la sonda, ballenas, risa, beso, latido, sondas Voyager, planetas",
   "cámara": "archivo",
   "texto_en_pantalla": "palabras sueltas",
   "audio": "voz + música que crece",
   "transicion_entrada": "corte"
  },
  {
   "n": 52,
   "inicio": 35.602,
   "fin": 35.969,
   "dur": 0.367,
   "imagen": "disco de oro de la sonda, ballenas, risa, beso, latido, sondas Voyager, planetas",
   "cámara": "archivo",
   "texto_en_pantalla": "palabras sueltas",
   "audio": "voz + música que crece",
   "transicion_entrada": "corte"
  },
  {
   "n": 53,
   "inicio": 35.969,
   "fin": 36.336,
   "dur": 0.367,
   "imagen": "disco de oro de la sonda, ballenas, risa, beso, latido, sondas Voyager, planetas",
   "cámara": "archivo",
   "texto_en_pantalla": "palabras sueltas",
   "audio": "voz + música que crece",
   "transicion_entrada": "corte"
  },
  {
   "n": 54,
   "inicio": 36.336,
   "fin": 37.137,
   "dur": 0.801,
   "imagen": "disco de oro de la sonda, ballenas, risa, beso, latido, sondas Voyager, planetas",
   "cámara": "archivo",
   "texto_en_pantalla": "palabras sueltas",
   "audio": "voz + música que crece",
   "transicion_entrada": "corte"
  },
  {
   "n": 55,
   "inicio": 37.137,
   "fin": 38.539,
   "dur": 1.402,
   "imagen": "disco de oro de la sonda, ballenas, risa, beso, latido, sondas Voyager, planetas",
   "cámara": "archivo",
   "texto_en_pantalla": "palabras sueltas",
   "audio": "voz + música que crece",
   "transicion_entrada": "corte"
  },
  {
   "n": 56,
   "inicio": 38.539,
   "fin": 39.673,
   "dur": 1.134,
   "imagen": "disco de oro de la sonda, ballenas, risa, beso, latido, sondas Voyager, planetas",
   "cámara": "archivo",
   "texto_en_pantalla": "palabras sueltas",
   "audio": "voz + música que crece",
   "transicion_entrada": "corte"
  },
  {
   "n": 57,
   "inicio": 39.673,
   "fin": 39.94,
   "dur": 0.267,
   "imagen": "disco de oro de la sonda, ballenas, risa, beso, latido, sondas Voyager, planetas",
   "cámara": "archivo",
   "texto_en_pantalla": "palabras sueltas",
   "audio": "voz + música que crece",
   "transicion_entrada": "corte"
  },
  {
   "n": 58,
   "inicio": 39.94,
   "fin": 40.274,
   "dur": 0.334,
   "imagen": "disco de oro de la sonda, ballenas, risa, beso, latido, sondas Voyager, planetas",
   "cámara": "archivo",
   "texto_en_pantalla": "palabras sueltas",
   "audio": "voz + música que crece",
   "transicion_entrada": "corte"
  },
  {
   "n": 59,
   "inicio": 40.274,
   "fin": 40.774,
   "dur": 0.5,
   "imagen": "disco de oro de la sonda, ballenas, risa, beso, latido, sondas Voyager, planetas",
   "cámara": "archivo",
   "texto_en_pantalla": "palabras sueltas",
   "audio": "voz + música que crece",
   "transicion_entrada": "corte"
  },
  {
   "n": 60,
   "inicio": 40.774,
   "fin": 42.176,
   "dur": 1.402,
   "imagen": "disco de oro de la sonda, ballenas, risa, beso, latido, sondas Voyager, planetas",
   "cámara": "archivo",
   "texto_en_pantalla": "palabras sueltas",
   "audio": "voz + música que crece",
   "transicion_entrada": "corte"
  },
  {
   "n": 61,
   "inicio": 42.176,
   "fin": 44.044,
   "dur": 1.868,
   "imagen": "disco de oro de la sonda, ballenas, risa, beso, latido, sondas Voyager, planetas",
   "cámara": "archivo",
   "texto_en_pantalla": "palabras sueltas",
   "audio": "voz + música que crece",
   "transicion_entrada": "corte"
  },
  {
   "n": 62,
   "inicio": 44.044,
   "fin": 44.511,
   "dur": 0.467,
   "imagen": "disco de oro de la sonda, ballenas, risa, beso, latido, sondas Voyager, planetas",
   "cámara": "archivo",
   "texto_en_pantalla": "palabras sueltas",
   "audio": "voz + música que crece",
   "transicion_entrada": "corte"
  },
  {
   "n": 63,
   "inicio": 44.511,
   "fin": 45.445,
   "dur": 0.934,
   "imagen": "disco de oro de la sonda, ballenas, risa, beso, latido, sondas Voyager, planetas",
   "cámara": "archivo",
   "texto_en_pantalla": "palabras sueltas",
   "audio": "voz + música que crece",
   "transicion_entrada": "corte"
  },
  {
   "n": 64,
   "inicio": 45.445,
   "fin": 45.879,
   "dur": 0.434,
   "imagen": "disco de oro de la sonda, ballenas, risa, beso, latido, sondas Voyager, planetas",
   "cámara": "archivo",
   "texto_en_pantalla": "palabras sueltas",
   "audio": "voz + música que crece",
   "transicion_entrada": "corte"
  },
  {
   "n": 65,
   "inicio": 45.879,
   "fin": 46.213,
   "dur": 0.334,
   "imagen": "disco de oro de la sonda, ballenas, risa, beso, latido, sondas Voyager, planetas",
   "cámara": "archivo",
   "texto_en_pantalla": "palabras sueltas",
   "audio": "voz + música que crece",
   "transicion_entrada": "corte"
  },
  {
   "n": 66,
   "inicio": 46.213,
   "fin": 46.813,
   "dur": 0.6,
   "imagen": "disco de oro de la sonda, ballenas, risa, beso, latido, sondas Voyager, planetas",
   "cámara": "archivo",
   "texto_en_pantalla": "palabras sueltas",
   "audio": "voz + música que crece",
   "transicion_entrada": "corte"
  },
  {
   "n": 67,
   "inicio": 46.813,
   "fin": 47.481,
   "dur": 0.668,
   "imagen": "disco de oro de la sonda, ballenas, risa, beso, latido, sondas Voyager, planetas",
   "cámara": "archivo",
   "texto_en_pantalla": "palabras sueltas",
   "audio": "voz + música que crece",
   "transicion_entrada": "corte"
  },
  {
   "n": 68,
   "inicio": 47.481,
   "fin": 48.382,
   "dur": 0.901,
   "imagen": "disco de oro de la sonda, ballenas, risa, beso, latido, sondas Voyager, planetas",
   "cámara": "archivo",
   "texto_en_pantalla": "palabras sueltas",
   "audio": "voz + música que crece",
   "transicion_entrada": "corte"
  },
  {
   "n": 69,
   "inicio": 48.382,
   "fin": 49.049,
   "dur": 0.667,
   "imagen": "disco de oro de la sonda, ballenas, risa, beso, latido, sondas Voyager, planetas",
   "cámara": "archivo",
   "texto_en_pantalla": "palabras sueltas",
   "audio": "voz + música que crece",
   "transicion_entrada": "corte"
  },
  {
   "n": 70,
   "inicio": 49.049,
   "fin": 49.95,
   "dur": 0.901,
   "imagen": "disco de oro de la sonda, ballenas, risa, beso, latido, sondas Voyager, planetas",
   "cámara": "archivo",
   "texto_en_pantalla": "palabras sueltas",
   "audio": "voz + música que crece",
   "transicion_entrada": "corte"
  },
  {
   "n": 71,
   "inicio": 49.95,
   "fin": 50.484,
   "dur": 0.534,
   "imagen": "televisores con pantallas, ojo, redes sociales, creadores de contenido, likes, cohete, cielo, cierre con logo",
   "cámara": "archivo y pantallas",
   "texto_en_pantalla": "palabras sueltas",
   "audio": "voz + CTA",
   "transicion_entrada": "corte"
  },
  {
   "n": 72,
   "inicio": 50.484,
   "fin": 50.784,
   "dur": 0.3,
   "imagen": "televisores con pantallas, ojo, redes sociales, creadores de contenido, likes, cohete, cielo, cierre con logo",
   "cámara": "archivo y pantallas",
   "texto_en_pantalla": "palabras sueltas",
   "audio": "voz + CTA",
   "transicion_entrada": "corte"
  },
  {
   "n": 73,
   "inicio": 50.784,
   "fin": 51.185,
   "dur": 0.401,
   "imagen": "televisores con pantallas, ojo, redes sociales, creadores de contenido, likes, cohete, cielo, cierre con logo",
   "cámara": "archivo y pantallas",
   "texto_en_pantalla": "palabras sueltas",
   "audio": "voz + CTA",
   "transicion_entrada": "corte"
  },
  {
   "n": 74,
   "inicio": 51.185,
   "fin": 51.618,
   "dur": 0.433,
   "imagen": "televisores con pantallas, ojo, redes sociales, creadores de contenido, likes, cohete, cielo, cierre con logo",
   "cámara": "archivo y pantallas",
   "texto_en_pantalla": "palabras sueltas",
   "audio": "voz + CTA",
   "transicion_entrada": "corte"
  },
  {
   "n": 75,
   "inicio": 51.618,
   "fin": 52.019,
   "dur": 0.401,
   "imagen": "televisores con pantallas, ojo, redes sociales, creadores de contenido, likes, cohete, cielo, cierre con logo",
   "cámara": "archivo y pantallas",
   "texto_en_pantalla": "palabras sueltas",
   "audio": "voz + CTA",
   "transicion_entrada": "corte"
  },
  {
   "n": 76,
   "inicio": 52.019,
   "fin": 52.386,
   "dur": 0.367,
   "imagen": "televisores con pantallas, ojo, redes sociales, creadores de contenido, likes, cohete, cielo, cierre con logo",
   "cámara": "archivo y pantallas",
   "texto_en_pantalla": "palabras sueltas",
   "audio": "voz + CTA",
   "transicion_entrada": "corte"
  },
  {
   "n": 77,
   "inicio": 52.386,
   "fin": 52.853,
   "dur": 0.467,
   "imagen": "televisores con pantallas, ojo, redes sociales, creadores de contenido, likes, cohete, cielo, cierre con logo",
   "cámara": "archivo y pantallas",
   "texto_en_pantalla": "palabras sueltas",
   "audio": "voz + CTA",
   "transicion_entrada": "corte"
  },
  {
   "n": 78,
   "inicio": 52.853,
   "fin": 53.353,
   "dur": 0.5,
   "imagen": "televisores con pantallas, ojo, redes sociales, creadores de contenido, likes, cohete, cielo, cierre con logo",
   "cámara": "archivo y pantallas",
   "texto_en_pantalla": "palabras sueltas",
   "audio": "voz + CTA",
   "transicion_entrada": "corte"
  },
  {
   "n": 79,
   "inicio": 53.353,
   "fin": 53.62,
   "dur": 0.267,
   "imagen": "televisores con pantallas, ojo, redes sociales, creadores de contenido, likes, cohete, cielo, cierre con logo",
   "cámara": "archivo y pantallas",
   "texto_en_pantalla": "palabras sueltas",
   "audio": "voz + CTA",
   "transicion_entrada": "corte"
  },
  {
   "n": 80,
   "inicio": 53.62,
   "fin": 54.054,
   "dur": 0.434,
   "imagen": "televisores con pantallas, ojo, redes sociales, creadores de contenido, likes, cohete, cielo, cierre con logo",
   "cámara": "archivo y pantallas",
   "texto_en_pantalla": "palabras sueltas",
   "audio": "voz + CTA",
   "transicion_entrada": "corte"
  },
  {
   "n": 81,
   "inicio": 54.054,
   "fin": 54.388,
   "dur": 0.334,
   "imagen": "televisores con pantallas, ojo, redes sociales, creadores de contenido, likes, cohete, cielo, cierre con logo",
   "cámara": "archivo y pantallas",
   "texto_en_pantalla": "palabras sueltas",
   "audio": "voz + CTA",
   "transicion_entrada": "corte"
  },
  {
   "n": 82,
   "inicio": 54.388,
   "fin": 54.821,
   "dur": 0.433,
   "imagen": "televisores con pantallas, ojo, redes sociales, creadores de contenido, likes, cohete, cielo, cierre con logo",
   "cámara": "archivo y pantallas",
   "texto_en_pantalla": "palabras sueltas",
   "audio": "voz + CTA",
   "transicion_entrada": "corte"
  },
  {
   "n": 83,
   "inicio": 54.821,
   "fin": 55.122,
   "dur": 0.301,
   "imagen": "televisores con pantallas, ojo, redes sociales, creadores de contenido, likes, cohete, cielo, cierre con logo",
   "cámara": "archivo y pantallas",
   "texto_en_pantalla": "palabras sueltas",
   "audio": "voz + CTA",
   "transicion_entrada": "corte"
  },
  {
   "n": 84,
   "inicio": 55.122,
   "fin": 55.355,
   "dur": 0.233,
   "imagen": "televisores con pantallas, ojo, redes sociales, creadores de contenido, likes, cohete, cielo, cierre con logo",
   "cámara": "archivo y pantallas",
   "texto_en_pantalla": "palabras sueltas",
   "audio": "voz + CTA",
   "transicion_entrada": "corte"
  },
  {
   "n": 85,
   "inicio": 55.355,
   "fin": 55.622,
   "dur": 0.267,
   "imagen": "televisores con pantallas, ojo, redes sociales, creadores de contenido, likes, cohete, cielo, cierre con logo",
   "cámara": "archivo y pantallas",
   "texto_en_pantalla": "palabras sueltas",
   "audio": "voz + CTA",
   "transicion_entrada": "corte"
  },
  {
   "n": 86,
   "inicio": 55.622,
   "fin": 55.956,
   "dur": 0.334,
   "imagen": "televisores con pantallas, ojo, redes sociales, creadores de contenido, likes, cohete, cielo, cierre con logo",
   "cámara": "archivo y pantallas",
   "texto_en_pantalla": "palabras sueltas",
   "audio": "voz + CTA",
   "transicion_entrada": "corte"
  },
  {
   "n": 87,
   "inicio": 55.956,
   "fin": 56.19,
   "dur": 0.234,
   "imagen": "televisores con pantallas, ojo, redes sociales, creadores de contenido, likes, cohete, cielo, cierre con logo",
   "cámara": "archivo y pantallas",
   "texto_en_pantalla": "palabras sueltas",
   "audio": "voz + CTA",
   "transicion_entrada": "corte"
  },
  {
   "n": 88,
   "inicio": 56.19,
   "fin": 56.69,
   "dur": 0.5,
   "imagen": "televisores con pantallas, ojo, redes sociales, creadores de contenido, likes, cohete, cielo, cierre con logo",
   "cámara": "archivo y pantallas",
   "texto_en_pantalla": "palabras sueltas",
   "audio": "voz + CTA",
   "transicion_entrada": "corte"
  },
  {
   "n": 89,
   "inicio": 56.69,
   "fin": 57.724,
   "dur": 1.034,
   "imagen": "televisores con pantallas, ojo, redes sociales, creadores de contenido, likes, cohete, cielo, cierre con logo",
   "cámara": "archivo y pantallas",
   "texto_en_pantalla": "palabras sueltas",
   "audio": "voz + CTA",
   "transicion_entrada": "corte"
  },
  {
   "n": 90,
   "inicio": 57.724,
   "fin": 58.792,
   "dur": 1.068,
   "imagen": "televisores con pantallas, ojo, redes sociales, creadores de contenido, likes, cohete, cielo, cierre con logo",
   "cámara": "archivo y pantallas",
   "texto_en_pantalla": "palabras sueltas",
   "audio": "voz + CTA",
   "transicion_entrada": "corte"
  },
  {
   "n": 91,
   "inicio": 58.792,
   "fin": 59.493,
   "dur": 0.701,
   "imagen": "televisores con pantallas, ojo, redes sociales, creadores de contenido, likes, cohete, cielo, cierre con logo",
   "cámara": "archivo y pantallas",
   "texto_en_pantalla": "palabras sueltas",
   "audio": "voz + CTA",
   "transicion_entrada": "corte"
  },
  {
   "n": 92,
   "inicio": 59.493,
   "fin": 59.86,
   "dur": 0.367,
   "imagen": "televisores con pantallas, ojo, redes sociales, creadores de contenido, likes, cohete, cielo, cierre con logo",
   "cámara": "archivo y pantallas",
   "texto_en_pantalla": "palabras sueltas",
   "audio": "voz + CTA",
   "transicion_entrada": "corte"
  },
  {
   "n": 93,
   "inicio": 59.86,
   "fin": 60.194,
   "dur": 0.334,
   "imagen": "televisores con pantallas, ojo, redes sociales, creadores de contenido, likes, cohete, cielo, cierre con logo",
   "cámara": "archivo y pantallas",
   "texto_en_pantalla": "palabras sueltas",
   "audio": "voz + CTA",
   "transicion_entrada": "corte"
  },
  {
   "n": 94,
   "inicio": 60.194,
   "fin": 60.727,
   "dur": 0.533,
   "imagen": "televisores con pantallas, ojo, redes sociales, creadores de contenido, likes, cohete, cielo, cierre con logo",
   "cámara": "archivo y pantallas",
   "texto_en_pantalla": "palabras sueltas",
   "audio": "voz + CTA",
   "transicion_entrada": "corte"
  },
  {
   "n": 95,
   "inicio": 60.727,
   "fin": 61.195,
   "dur": 0.468,
   "imagen": "televisores con pantallas, ojo, redes sociales, creadores de contenido, likes, cohete, cielo, cierre con logo",
   "cámara": "archivo y pantallas",
   "texto_en_pantalla": "palabras sueltas",
   "audio": "voz + CTA",
   "transicion_entrada": "corte"
  },
  {
   "n": 96,
   "inicio": 61.195,
   "fin": 61.628,
   "dur": 0.433,
   "imagen": "televisores con pantallas, ojo, redes sociales, creadores de contenido, likes, cohete, cielo, cierre con logo",
   "cámara": "archivo y pantallas",
   "texto_en_pantalla": "palabras sueltas",
   "audio": "voz + CTA",
   "transicion_entrada": "corte"
  },
  {
   "n": 97,
   "inicio": 61.628,
   "fin": 61.995,
   "dur": 0.367,
   "imagen": "televisores con pantallas, ojo, redes sociales, creadores de contenido, likes, cohete, cielo, cierre con logo",
   "cámara": "archivo y pantallas",
   "texto_en_pantalla": "palabras sueltas",
   "audio": "voz + CTA",
   "transicion_entrada": "corte"
  },
  {
   "n": 98,
   "inicio": 61.995,
   "fin": 62.996,
   "dur": 1.001,
   "imagen": "televisores con pantallas, ojo, redes sociales, creadores de contenido, likes, cohete, cielo, cierre con logo",
   "cámara": "archivo y pantallas",
   "texto_en_pantalla": "palabras sueltas",
   "audio": "voz + CTA",
   "transicion_entrada": "corte"
  },
  {
   "n": 99,
   "inicio": 62.996,
   "fin": 63.363,
   "dur": 0.367,
   "imagen": "televisores con pantallas, ojo, redes sociales, creadores de contenido, likes, cohete, cielo, cierre con logo",
   "cámara": "archivo y pantallas",
   "texto_en_pantalla": "palabras sueltas",
   "audio": "voz + CTA",
   "transicion_entrada": "corte"
  },
  {
   "n": 100,
   "inicio": 63.363,
   "fin": 64.064,
   "dur": 0.701,
   "imagen": "televisores con pantallas, ojo, redes sociales, creadores de contenido, likes, cohete, cielo, cierre con logo",
   "cámara": "archivo y pantallas",
   "texto_en_pantalla": "palabras sueltas",
   "audio": "voz + CTA",
   "transicion_entrada": "corte"
  },
  {
   "n": 101,
   "inicio": 64.064,
   "fin": 67.0,
   "dur": 2.936,
   "imagen": "televisores con pantallas, ojo, redes sociales, creadores de contenido, likes, cohete, cielo, cierre con logo",
   "cámara": "archivo y pantallas",
   "texto_en_pantalla": "palabras sueltas",
   "audio": "voz + CTA",
   "transicion_entrada": "corte"
  }
 ]
}
```
