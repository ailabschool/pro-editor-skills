# F1-imagen-quieta-frase · DfuhFHFRuPM
- Enlace: https://www.instagram.com/reel/DfuhFHFRuPM/
- Nota del encargo: siluetas azul nocturno, subtitulo centrado
- Duración: None s · Vistas: None · Likes: 40648

## Diagnóstico


- Duración: 72.1 s · 1080x1920 a 29.97 fps · formato: 9:16 completo (planos verticales con franjas laterales negras en algunos)
- Planos: 73 · duración media 0.99 s (cortes por detección de escena + revisión visual)
- **Fuera de familia (frontera):** es un ensayo con voz y montaje de cine/archivo de ~70 cortes (≈1 s por plano), no imagen casi quieta. Propuesta: **F5 (montaje de cine con voz)** o una familia nueva «ensayo con voz».
- Gancho 0–3 s: pregunta directa en voz y subtítulo («¿qué temes?») sobre calle de neón.
- Desarrollo: enumeración de miedos con estribillo, giro bíblico (Pedro en el mar), llamado («levántate»). Reenganches cada 10–15 s con palabra gótica gigante y destello blanco. Remate: tarjeta negra con oración en gótica.
- Texto: subtítulo pequeño centrado + palabras clave en blackletter gigantes.
- Imagen: archivo, cine, aéreas, semitono, glitch; grade frío y contrastado.
- Sonido: voz grave al frente (LRA 8), música épica por bloques; silencios breves antes de cada bloque.
- Por qué funciona: identidad de comunidad (fe) + tono desafiante; se manda «para el que tiene miedo».
- Copiable: estructura pregunta→estribillo→llamado, palabra gótica gigante, destellos entre bloques. No copiable: tomas, voz, música.

## Técnicas

```json
{
 "video": "DfuhFHFRuPM",
 "familia": "F1-imagen-quieta-frase (propuesto mover a F5)",
 "techniques": [
  {
   "nombre": "ensayo-sermón con montaje de archivo",
   "categoria": "estructura",
   "t_inicio": 0,
   "t_fin": 72,
   "descripcion": "Monólogo de 70 s en preguntas y respuestas (¿qué temes? → no temas → levántate), con un plano nuevo cada ~1 s.",
   "como_replicar": "Bloques de 10–15 s por idea; un plano por frase o por palabra clave; destellos blancos de 2 cuadros entre bloques.",
   "copiable": true
  },
  {
   "nombre": "palabra clave en gótica gigante",
   "categoria": "texto",
   "t_inicio": 10,
   "t_fin": 72,
   "descripcion": "Las palabras que cargan la idea aparecen enormes en blackletter; el resto va en subtítulo pequeño.",
   "como_replicar": "UnifrakturMaguntia ≈10 % alto, blanco, 1–1.5 s; subtítulo serif/sans ≈1.5 % alto centrado bajo el centro.",
   "copiable": true
  },
  {
   "nombre": "mensaje religioso y material ajeno",
   "categoria": "imagen",
   "t_inicio": 0,
   "t_fin": 72,
   "descripcion": "Usa tomas de películas, archivo y otros creadores; la voz no es propia.",
   "como_replicar": "No copiar tomas ni voz.",
   "copiable": false
  }
 ]
}
```

## EDL

```json
{
 "video": "DfuhFHFRuPM",
 "duracion_s": 72.15,
 "resolucion": "1080x1920",
 "fps": 29.97,
 "formato": "9:16 completo (planos verticales con franjas laterales negras en algunos)",
 "planos": [
  {
   "n": 1,
   "inicio": 0.0,
   "fin": 1.84,
   "dur": 1.84,
   "imagen": "calle de neón con figura; pantalla verde; foto de archivo de crack bursátil",
   "camara": "handheld/archivo",
   "texto_en_pantalla": "[subtítulos de la voz, frase por frase; palabras clave grandes en gótica («rise.»)]",
   "audio": "voz masculina tipo sermón/ensayo + música coral/épica que sube por bloques",
   "transicion_entrada": "inicio en el cuadro 0"
  },
  {
   "n": 2,
   "inicio": 1.84,
   "fin": 2.44,
   "dur": 0.6,
   "imagen": "calle de neón con figura; pantalla verde; foto de archivo de crack bursátil",
   "camara": "handheld/archivo",
   "texto_en_pantalla": "[subtítulos de la voz, frase por frase; palabras clave grandes en gótica («rise.»)]",
   "audio": "voz masculina tipo sermón/ensayo + música coral/épica que sube por bloques",
   "transicion_entrada": "corte"
  },
  {
   "n": 3,
   "inicio": 2.44,
   "fin": 3.4,
   "dur": 0.96,
   "imagen": "calle de neón con figura; pantalla verde; foto de archivo de crack bursátil",
   "camara": "handheld/archivo",
   "texto_en_pantalla": "[subtítulos de la voz, frase por frase; palabras clave grandes en gótica («rise.»)]",
   "audio": "voz masculina tipo sermón/ensayo + música coral/épica que sube por bloques",
   "transicion_entrada": "corte"
  },
  {
   "n": 4,
   "inicio": 3.4,
   "fin": 4.3,
   "dur": 0.9,
   "imagen": "calle de neón con figura; pantalla verde; foto de archivo de crack bursátil",
   "camara": "handheld/archivo",
   "texto_en_pantalla": "[subtítulos de la voz, frase por frase; palabras clave grandes en gótica («rise.»)]",
   "audio": "voz masculina tipo sermón/ensayo + música coral/épica que sube por bloques",
   "transicion_entrada": "corte"
  },
  {
   "n": 5,
   "inicio": 4.3,
   "fin": 5.34,
   "dur": 1.04,
   "imagen": "calle de neón con figura; pantalla verde; foto de archivo de crack bursátil",
   "camara": "handheld/archivo",
   "texto_en_pantalla": "[subtítulos de la voz, frase por frase; palabras clave grandes en gótica («rise.»)]",
   "audio": "voz masculina tipo sermón/ensayo + música coral/épica que sube por bloques",
   "transicion_entrada": "corte"
  },
  {
   "n": 6,
   "inicio": 5.34,
   "fin": 6.14,
   "dur": 0.8,
   "imagen": "destellos blancos, iglesia con procesión",
   "camara": "archivo",
   "texto_en_pantalla": "[subtítulos de la voz, frase por frase; palabras clave grandes en gótica («rise.»)]",
   "audio": "voz masculina tipo sermón/ensayo + música coral/épica que sube por bloques",
   "transicion_entrada": "corte"
  },
  {
   "n": 7,
   "inicio": 6.14,
   "fin": 6.71,
   "dur": 0.57,
   "imagen": "destellos blancos, iglesia con procesión",
   "camara": "archivo",
   "texto_en_pantalla": "[subtítulos de la voz, frase por frase; palabras clave grandes en gótica («rise.»)]",
   "audio": "voz masculina tipo sermón/ensayo + música coral/épica que sube por bloques",
   "transicion_entrada": "corte"
  },
  {
   "n": 8,
   "inicio": 6.71,
   "fin": 7.47,
   "dur": 0.76,
   "imagen": "destellos blancos, iglesia con procesión",
   "camara": "archivo",
   "texto_en_pantalla": "[subtítulos de la voz, frase por frase; palabras clave grandes en gótica («rise.»)]",
   "audio": "voz masculina tipo sermón/ensayo + música coral/épica que sube por bloques",
   "transicion_entrada": "corte"
  },
  {
   "n": 9,
   "inicio": 7.47,
   "fin": 8.81,
   "dur": 1.34,
   "imagen": "destellos blancos, iglesia con procesión",
   "camara": "archivo",
   "texto_en_pantalla": "[subtítulos de la voz, frase por frase; palabras clave grandes en gótica («rise.»)]",
   "audio": "voz masculina tipo sermón/ensayo + música coral/épica que sube por bloques",
   "transicion_entrada": "corte"
  },
  {
   "n": 10,
   "inicio": 8.81,
   "fin": 9.58,
   "dur": 0.77,
   "imagen": "destellos blancos, iglesia con procesión",
   "camara": "archivo",
   "texto_en_pantalla": "[subtítulos de la voz, frase por frase; palabras clave grandes en gótica («rise.»)]",
   "audio": "voz masculina tipo sermón/ensayo + música coral/épica que sube por bloques",
   "transicion_entrada": "corte"
  },
  {
   "n": 11,
   "inicio": 9.58,
   "fin": 10.58,
   "dur": 1.0,
   "imagen": "destellos blancos, iglesia con procesión",
   "camara": "archivo",
   "texto_en_pantalla": "[subtítulos de la voz, frase por frase; palabras clave grandes en gótica («rise.»)]",
   "audio": "voz masculina tipo sermón/ensayo + música coral/épica que sube por bloques",
   "transicion_entrada": "corte"
  },
  {
   "n": 12,
   "inicio": 10.58,
   "fin": 11.61,
   "dur": 1.03,
   "imagen": "destellos blancos, iglesia con procesión",
   "camara": "archivo",
   "texto_en_pantalla": "[subtítulos de la voz, frase por frase; palabras clave grandes en gótica («rise.»)]",
   "audio": "voz masculina tipo sermón/ensayo + música coral/épica que sube por bloques",
   "transicion_entrada": "corte"
  },
  {
   "n": 13,
   "inicio": 11.61,
   "fin": 12.88,
   "dur": 1.27,
   "imagen": "destellos blancos, iglesia con procesión",
   "camara": "archivo",
   "texto_en_pantalla": "[subtítulos de la voz, frase por frase; palabras clave grandes en gótica («rise.»)]",
   "audio": "voz masculina tipo sermón/ensayo + música coral/épica que sube por bloques",
   "transicion_entrada": "corte"
  },
  {
   "n": 14,
   "inicio": 12.88,
   "fin": 13.15,
   "dur": 0.27,
   "imagen": "personaje con manto colorido, hombre fumando con glitch, rostro en semitono",
   "camara": "archivo/cine",
   "texto_en_pantalla": "[subtítulos de la voz, frase por frase; palabras clave grandes en gótica («rise.»)]",
   "audio": "voz masculina tipo sermón/ensayo + música coral/épica que sube por bloques",
   "transicion_entrada": "corte"
  },
  {
   "n": 15,
   "inicio": 13.15,
   "fin": 14.91,
   "dur": 1.76,
   "imagen": "personaje con manto colorido, hombre fumando con glitch, rostro en semitono",
   "camara": "archivo/cine",
   "texto_en_pantalla": "[subtítulos de la voz, frase por frase; palabras clave grandes en gótica («rise.»)]",
   "audio": "voz masculina tipo sermón/ensayo + música coral/épica que sube por bloques",
   "transicion_entrada": "corte"
  },
  {
   "n": 16,
   "inicio": 14.91,
   "fin": 15.32,
   "dur": 0.41,
   "imagen": "personaje con manto colorido, hombre fumando con glitch, rostro en semitono",
   "camara": "archivo/cine",
   "texto_en_pantalla": "[subtítulos de la voz, frase por frase; palabras clave grandes en gótica («rise.»)]",
   "audio": "voz masculina tipo sermón/ensayo + música coral/épica que sube por bloques",
   "transicion_entrada": "corte"
  },
  {
   "n": 17,
   "inicio": 15.32,
   "fin": 15.72,
   "dur": 0.4,
   "imagen": "personaje con manto colorido, hombre fumando con glitch, rostro en semitono",
   "camara": "archivo/cine",
   "texto_en_pantalla": "[subtítulos de la voz, frase por frase; palabras clave grandes en gótica («rise.»)]",
   "audio": "voz masculina tipo sermón/ensayo + música coral/épica que sube por bloques",
   "transicion_entrada": "corte"
  },
  {
   "n": 18,
   "inicio": 15.72,
   "fin": 16.12,
   "dur": 0.4,
   "imagen": "personaje con manto colorido, hombre fumando con glitch, rostro en semitono",
   "camara": "archivo/cine",
   "texto_en_pantalla": "[subtítulos de la voz, frase por frase; palabras clave grandes en gótica («rise.»)]",
   "audio": "voz masculina tipo sermón/ensayo + música coral/épica que sube por bloques",
   "transicion_entrada": "corte"
  },
  {
   "n": 19,
   "inicio": 16.12,
   "fin": 16.42,
   "dur": 0.3,
   "imagen": "personaje con manto colorido, hombre fumando con glitch, rostro en semitono",
   "camara": "archivo/cine",
   "texto_en_pantalla": "[subtítulos de la voz, frase por frase; palabras clave grandes en gótica («rise.»)]",
   "audio": "voz masculina tipo sermón/ensayo + música coral/épica que sube por bloques",
   "transicion_entrada": "corte"
  },
  {
   "n": 20,
   "inicio": 16.42,
   "fin": 17.52,
   "dur": 1.1,
   "imagen": "personaje con manto colorido, hombre fumando con glitch, rostro en semitono",
   "camara": "archivo/cine",
   "texto_en_pantalla": "[subtítulos de la voz, frase por frase; palabras clave grandes en gótica («rise.»)]",
   "audio": "voz masculina tipo sermón/ensayo + música coral/épica que sube por bloques",
   "transicion_entrada": "corte"
  },
  {
   "n": 21,
   "inicio": 17.52,
   "fin": 17.82,
   "dur": 0.3,
   "imagen": "personaje con manto colorido, hombre fumando con glitch, rostro en semitono",
   "camara": "archivo/cine",
   "texto_en_pantalla": "[subtítulos de la voz, frase por frase; palabras clave grandes en gótica («rise.»)]",
   "audio": "voz masculina tipo sermón/ensayo + música coral/épica que sube por bloques",
   "transicion_entrada": "corte"
  },
  {
   "n": 22,
   "inicio": 17.82,
   "fin": 18.42,
   "dur": 0.6,
   "imagen": "personaje con manto colorido, hombre fumando con glitch, rostro en semitono",
   "camara": "archivo/cine",
   "texto_en_pantalla": "[subtítulos de la voz, frase por frase; palabras clave grandes en gótica («rise.»)]",
   "audio": "voz masculina tipo sermón/ensayo + música coral/épica que sube por bloques",
   "transicion_entrada": "corte"
  },
  {
   "n": 23,
   "inicio": 18.42,
   "fin": 19.02,
   "dur": 0.6,
   "imagen": "personaje con manto colorido, hombre fumando con glitch, rostro en semitono",
   "camara": "archivo/cine",
   "texto_en_pantalla": "[subtítulos de la voz, frase por frase; palabras clave grandes en gótica («rise.»)]",
   "audio": "voz masculina tipo sermón/ensayo + música coral/épica que sube por bloques",
   "transicion_entrada": "corte"
  },
  {
   "n": 24,
   "inicio": 19.02,
   "fin": 20.15,
   "dur": 1.13,
   "imagen": "personaje con manto colorido, hombre fumando con glitch, rostro en semitono",
   "camara": "archivo/cine",
   "texto_en_pantalla": "[subtítulos de la voz, frase por frase; palabras clave grandes en gótica («rise.»)]",
   "audio": "voz masculina tipo sermón/ensayo + música coral/épica que sube por bloques",
   "transicion_entrada": "corte"
  },
  {
   "n": 25,
   "inicio": 20.15,
   "fin": 22.76,
   "dur": 2.61,
   "imagen": "mar oscuro de noche, figura sobre el agua, tinta en negro, armadura",
   "camara": "cine",
   "texto_en_pantalla": "[subtítulos de la voz, frase por frase; palabras clave grandes en gótica («rise.»)]",
   "audio": "voz masculina tipo sermón/ensayo + música coral/épica que sube por bloques",
   "transicion_entrada": "corte"
  },
  {
   "n": 26,
   "inicio": 22.76,
   "fin": 25.83,
   "dur": 3.07,
   "imagen": "mar oscuro de noche, figura sobre el agua, tinta en negro, armadura",
   "camara": "cine",
   "texto_en_pantalla": "[subtítulos de la voz, frase por frase; palabras clave grandes en gótica («rise.»)]",
   "audio": "voz masculina tipo sermón/ensayo + música coral/épica que sube por bloques",
   "transicion_entrada": "corte"
  },
  {
   "n": 27,
   "inicio": 25.83,
   "fin": 26.36,
   "dur": 0.53,
   "imagen": "mar oscuro de noche, figura sobre el agua, tinta en negro, armadura",
   "camara": "cine",
   "texto_en_pantalla": "[subtítulos de la voz, frase por frase; palabras clave grandes en gótica («rise.»)]",
   "audio": "voz masculina tipo sermón/ensayo + música coral/épica que sube por bloques",
   "transicion_entrada": "corte"
  },
  {
   "n": 28,
   "inicio": 26.36,
   "fin": 26.86,
   "dur": 0.5,
   "imagen": "mar oscuro de noche, figura sobre el agua, tinta en negro, armadura",
   "camara": "cine",
   "texto_en_pantalla": "[subtítulos de la voz, frase por frase; palabras clave grandes en gótica («rise.»)]",
   "audio": "voz masculina tipo sermón/ensayo + música coral/épica que sube por bloques",
   "transicion_entrada": "corte"
  },
  {
   "n": 29,
   "inicio": 26.86,
   "fin": 28.09,
   "dur": 1.23,
   "imagen": "mar oscuro de noche, figura sobre el agua, tinta en negro, armadura",
   "camara": "cine",
   "texto_en_pantalla": "[subtítulos de la voz, frase por frase; palabras clave grandes en gótica («rise.»)]",
   "audio": "voz masculina tipo sermón/ensayo + música coral/épica que sube por bloques",
   "transicion_entrada": "corte"
  },
  {
   "n": 30,
   "inicio": 28.09,
   "fin": 28.4,
   "dur": 0.31,
   "imagen": "mar oscuro de noche, figura sobre el agua, tinta en negro, armadura",
   "camara": "cine",
   "texto_en_pantalla": "[subtítulos de la voz, frase por frase; palabras clave grandes en gótica («rise.»)]",
   "audio": "voz masculina tipo sermón/ensayo + música coral/épica que sube por bloques",
   "transicion_entrada": "corte"
  },
  {
   "n": 31,
   "inicio": 28.4,
   "fin": 28.73,
   "dur": 0.33,
   "imagen": "mar oscuro de noche, figura sobre el agua, tinta en negro, armadura",
   "camara": "cine",
   "texto_en_pantalla": "[subtítulos de la voz, frase por frase; palabras clave grandes en gótica («rise.»)]",
   "audio": "voz masculina tipo sermón/ensayo + música coral/épica que sube por bloques",
   "transicion_entrada": "corte"
  },
  {
   "n": 32,
   "inicio": 28.73,
   "fin": 29.23,
   "dur": 0.5,
   "imagen": "mar oscuro de noche, figura sobre el agua, tinta en negro, armadura",
   "camara": "cine",
   "texto_en_pantalla": "[subtítulos de la voz, frase por frase; palabras clave grandes en gótica («rise.»)]",
   "audio": "voz masculina tipo sermón/ensayo + música coral/épica que sube por bloques",
   "transicion_entrada": "corte"
  },
  {
   "n": 33,
   "inicio": 29.23,
   "fin": 30.0,
   "dur": 0.77,
   "imagen": "mar oscuro de noche, figura sobre el agua, tinta en negro, armadura",
   "camara": "cine",
   "texto_en_pantalla": "[subtítulos de la voz, frase por frase; palabras clave grandes en gótica («rise.»)]",
   "audio": "voz masculina tipo sermón/ensayo + música coral/épica que sube por bloques",
   "transicion_entrada": "corte"
  },
  {
   "n": 34,
   "inicio": 30.0,
   "fin": 30.56,
   "dur": 0.56,
   "imagen": "figura iluminada, tomas aéreas cenitales de ciudad, Biblia con subrayado",
   "camara": "aérea/archivo",
   "texto_en_pantalla": "[subtítulos de la voz, frase por frase; palabras clave grandes en gótica («rise.»)]",
   "audio": "voz masculina tipo sermón/ensayo + música coral/épica que sube por bloques",
   "transicion_entrada": "corte"
  },
  {
   "n": 35,
   "inicio": 30.56,
   "fin": 31.03,
   "dur": 0.47,
   "imagen": "figura iluminada, tomas aéreas cenitales de ciudad, Biblia con subrayado",
   "camara": "aérea/archivo",
   "texto_en_pantalla": "[subtítulos de la voz, frase por frase; palabras clave grandes en gótica («rise.»)]",
   "audio": "voz masculina tipo sermón/ensayo + música coral/épica que sube por bloques",
   "transicion_entrada": "corte"
  },
  {
   "n": 36,
   "inicio": 31.03,
   "fin": 31.46,
   "dur": 0.43,
   "imagen": "figura iluminada, tomas aéreas cenitales de ciudad, Biblia con subrayado",
   "camara": "aérea/archivo",
   "texto_en_pantalla": "[subtítulos de la voz, frase por frase; palabras clave grandes en gótica («rise.»)]",
   "audio": "voz masculina tipo sermón/ensayo + música coral/épica que sube por bloques",
   "transicion_entrada": "corte"
  },
  {
   "n": 37,
   "inicio": 31.46,
   "fin": 31.87,
   "dur": 0.41,
   "imagen": "figura iluminada, tomas aéreas cenitales de ciudad, Biblia con subrayado",
   "camara": "aérea/archivo",
   "texto_en_pantalla": "[subtítulos de la voz, frase por frase; palabras clave grandes en gótica («rise.»)]",
   "audio": "voz masculina tipo sermón/ensayo + música coral/épica que sube por bloques",
   "transicion_entrada": "corte"
  },
  {
   "n": 38,
   "inicio": 31.87,
   "fin": 33.03,
   "dur": 1.16,
   "imagen": "figura iluminada, tomas aéreas cenitales de ciudad, Biblia con subrayado",
   "camara": "aérea/archivo",
   "texto_en_pantalla": "[subtítulos de la voz, frase por frase; palabras clave grandes en gótica («rise.»)]",
   "audio": "voz masculina tipo sermón/ensayo + música coral/épica que sube por bloques",
   "transicion_entrada": "corte"
  },
  {
   "n": 39,
   "inicio": 33.03,
   "fin": 34.67,
   "dur": 1.64,
   "imagen": "figura iluminada, tomas aéreas cenitales de ciudad, Biblia con subrayado",
   "camara": "aérea/archivo",
   "texto_en_pantalla": "[subtítulos de la voz, frase por frase; palabras clave grandes en gótica («rise.»)]",
   "audio": "voz masculina tipo sermón/ensayo + música coral/épica que sube por bloques",
   "transicion_entrada": "corte"
  },
  {
   "n": 40,
   "inicio": 34.67,
   "fin": 36.14,
   "dur": 1.47,
   "imagen": "figura iluminada, tomas aéreas cenitales de ciudad, Biblia con subrayado",
   "camara": "aérea/archivo",
   "texto_en_pantalla": "[subtítulos de la voz, frase por frase; palabras clave grandes en gótica («rise.»)]",
   "audio": "voz masculina tipo sermón/ensayo + música coral/épica que sube por bloques",
   "transicion_entrada": "corte"
  },
  {
   "n": 41,
   "inicio": 36.14,
   "fin": 40.34,
   "dur": 4.2,
   "imagen": "figura iluminada, tomas aéreas cenitales de ciudad, Biblia con subrayado",
   "camara": "aérea/archivo",
   "texto_en_pantalla": "[subtítulos de la voz, frase por frase; palabras clave grandes en gótica («rise.»)]",
   "audio": "voz masculina tipo sermón/ensayo + música coral/épica que sube por bloques",
   "transicion_entrada": "corte"
  },
  {
   "n": 42,
   "inicio": 40.34,
   "fin": 44.44,
   "dur": 4.1,
   "imagen": "figura iluminada, tomas aéreas cenitales de ciudad, Biblia con subrayado",
   "camara": "aérea/archivo",
   "texto_en_pantalla": "[subtítulos de la voz, frase por frase; palabras clave grandes en gótica («rise.»)]",
   "audio": "voz masculina tipo sermón/ensayo + música coral/épica que sube por bloques",
   "transicion_entrada": "corte"
  },
  {
   "n": 43,
   "inicio": 44.44,
   "fin": 46.71,
   "dur": 2.27,
   "imagen": "figura iluminada, tomas aéreas cenitales de ciudad, Biblia con subrayado",
   "camara": "aérea/archivo",
   "texto_en_pantalla": "[subtítulos de la voz, frase por frase; palabras clave grandes en gótica («rise.»)]",
   "audio": "voz masculina tipo sermón/ensayo + música coral/épica que sube por bloques",
   "transicion_entrada": "corte"
  },
  {
   "n": 44,
   "inicio": 46.71,
   "fin": 46.98,
   "dur": 0.27,
   "imagen": "figura iluminada, tomas aéreas cenitales de ciudad, Biblia con subrayado",
   "camara": "aérea/archivo",
   "texto_en_pantalla": "[subtítulos de la voz, frase por frase; palabras clave grandes en gótica («rise.»)]",
   "audio": "voz masculina tipo sermón/ensayo + música coral/épica que sube por bloques",
   "transicion_entrada": "corte"
  },
  {
   "n": 45,
   "inicio": 46.98,
   "fin": 47.31,
   "dur": 0.33,
   "imagen": "nubes, eclipse naranja, ala blanca, sol",
   "camara": "archivo",
   "texto_en_pantalla": "[subtítulos de la voz, frase por frase; palabras clave grandes en gótica («rise.»)]",
   "audio": "voz masculina tipo sermón/ensayo + música coral/épica que sube por bloques",
   "transicion_entrada": "corte"
  },
  {
   "n": 46,
   "inicio": 47.31,
   "fin": 47.71,
   "dur": 0.4,
   "imagen": "nubes, eclipse naranja, ala blanca, sol",
   "camara": "archivo",
   "texto_en_pantalla": "[subtítulos de la voz, frase por frase; palabras clave grandes en gótica («rise.»)]",
   "audio": "voz masculina tipo sermón/ensayo + música coral/épica que sube por bloques",
   "transicion_entrada": "corte"
  },
  {
   "n": 47,
   "inicio": 47.71,
   "fin": 48.21,
   "dur": 0.5,
   "imagen": "nubes, eclipse naranja, ala blanca, sol",
   "camara": "archivo",
   "texto_en_pantalla": "[subtítulos de la voz, frase por frase; palabras clave grandes en gótica («rise.»)]",
   "audio": "voz masculina tipo sermón/ensayo + música coral/épica que sube por bloques",
   "transicion_entrada": "corte"
  },
  {
   "n": 48,
   "inicio": 48.21,
   "fin": 48.82,
   "dur": 0.61,
   "imagen": "nubes, eclipse naranja, ala blanca, sol",
   "camara": "archivo",
   "texto_en_pantalla": "[subtítulos de la voz, frase por frase; palabras clave grandes en gótica («rise.»)]",
   "audio": "voz masculina tipo sermón/ensayo + música coral/épica que sube por bloques",
   "transicion_entrada": "corte"
  },
  {
   "n": 49,
   "inicio": 48.82,
   "fin": 49.12,
   "dur": 0.3,
   "imagen": "nubes, eclipse naranja, ala blanca, sol",
   "camara": "archivo",
   "texto_en_pantalla": "[subtítulos de la voz, frase por frase; palabras clave grandes en gótica («rise.»)]",
   "audio": "voz masculina tipo sermón/ensayo + música coral/épica que sube por bloques",
   "transicion_entrada": "corte"
  },
  {
   "n": 50,
   "inicio": 49.12,
   "fin": 50.62,
   "dur": 1.5,
   "imagen": "nubes, eclipse naranja, ala blanca, sol",
   "camara": "archivo",
   "texto_en_pantalla": "[subtítulos de la voz, frase por frase; palabras clave grandes en gótica («rise.»)]",
   "audio": "voz masculina tipo sermón/ensayo + música coral/épica que sube por bloques",
   "transicion_entrada": "corte"
  },
  {
   "n": 51,
   "inicio": 50.62,
   "fin": 51.79,
   "dur": 1.17,
   "imagen": "nubes, eclipse naranja, ala blanca, sol",
   "camara": "archivo",
   "texto_en_pantalla": "[subtítulos de la voz, frase por frase; palabras clave grandes en gótica («rise.»)]",
   "audio": "voz masculina tipo sermón/ensayo + música coral/épica que sube por bloques",
   "transicion_entrada": "corte"
  },
  {
   "n": 52,
   "inicio": 51.79,
   "fin": 52.12,
   "dur": 0.33,
   "imagen": "nubes, eclipse naranja, ala blanca, sol",
   "camara": "archivo",
   "texto_en_pantalla": "[subtítulos de la voz, frase por frase; palabras clave grandes en gótica («rise.»)]",
   "audio": "voz masculina tipo sermón/ensayo + música coral/épica que sube por bloques",
   "transicion_entrada": "corte"
  },
  {
   "n": 53,
   "inicio": 52.12,
   "fin": 52.59,
   "dur": 0.47,
   "imagen": "nubes, eclipse naranja, ala blanca, sol",
   "camara": "archivo",
   "texto_en_pantalla": "[subtítulos de la voz, frase por frase; palabras clave grandes en gótica («rise.»)]",
   "audio": "voz masculina tipo sermón/ensayo + música coral/épica que sube por bloques",
   "transicion_entrada": "corte"
  },
  {
   "n": 54,
   "inicio": 52.59,
   "fin": 55.46,
   "dur": 2.87,
   "imagen": "nubes, eclipse naranja, ala blanca, sol",
   "camara": "archivo",
   "texto_en_pantalla": "[subtítulos de la voz, frase por frase; palabras clave grandes en gótica («rise.»)]",
   "audio": "voz masculina tipo sermón/ensayo + música coral/épica que sube por bloques",
   "transicion_entrada": "corte"
  },
  {
   "n": 55,
   "inicio": 55.46,
   "fin": 55.96,
   "dur": 0.5,
   "imagen": "nubes, eclipse naranja, ala blanca, sol",
   "camara": "archivo",
   "texto_en_pantalla": "[subtítulos de la voz, frase por frase; palabras clave grandes en gótica («rise.»)]",
   "audio": "voz masculina tipo sermón/ensayo + música coral/épica que sube por bloques",
   "transicion_entrada": "corte"
  },
  {
   "n": 56,
   "inicio": 55.96,
   "fin": 56.76,
   "dur": 0.8,
   "imagen": "nubes, eclipse naranja, ala blanca, sol",
   "camara": "archivo",
   "texto_en_pantalla": "[subtítulos de la voz, frase por frase; palabras clave grandes en gótica («rise.»)]",
   "audio": "voz masculina tipo sermón/ensayo + música coral/épica que sube por bloques",
   "transicion_entrada": "corte"
  },
  {
   "n": 57,
   "inicio": 56.76,
   "fin": 58.06,
   "dur": 1.3,
   "imagen": "nubes, eclipse naranja, ala blanca, sol",
   "camara": "archivo",
   "texto_en_pantalla": "[subtítulos de la voz, frase por frase; palabras clave grandes en gótica («rise.»)]",
   "audio": "voz masculina tipo sermón/ensayo + música coral/épica que sube por bloques",
   "transicion_entrada": "corte"
  },
  {
   "n": 58,
   "inicio": 58.06,
   "fin": 60.06,
   "dur": 2.0,
   "imagen": "nubes, eclipse naranja, ala blanca, sol",
   "camara": "archivo",
   "texto_en_pantalla": "[subtítulos de la voz, frase por frase; palabras clave grandes en gótica («rise.»)]",
   "audio": "voz masculina tipo sermón/ensayo + música coral/épica que sube por bloques",
   "transicion_entrada": "corte"
  },
  {
   "n": 59,
   "inicio": 60.06,
   "fin": 60.56,
   "dur": 0.5,
   "imagen": "crucifijo en semitono, destellos blancos, corona de espinas luminosa, tarjeta final con oración en gótica",
   "camara": "archivo",
   "texto_en_pantalla": "[subtítulos de la voz, frase por frase; palabras clave grandes en gótica («rise.»)]",
   "audio": "voz masculina tipo sermón/ensayo + música coral/épica que sube por bloques",
   "transicion_entrada": "corte"
  },
  {
   "n": 60,
   "inicio": 60.56,
   "fin": 60.83,
   "dur": 0.27,
   "imagen": "crucifijo en semitono, destellos blancos, corona de espinas luminosa, tarjeta final con oración en gótica",
   "camara": "archivo",
   "texto_en_pantalla": "[subtítulos de la voz, frase por frase; palabras clave grandes en gótica («rise.»)]",
   "audio": "voz masculina tipo sermón/ensayo + música coral/épica que sube por bloques",
   "transicion_entrada": "corte"
  },
  {
   "n": 61,
   "inicio": 60.83,
   "fin": 62.6,
   "dur": 1.77,
   "imagen": "crucifijo en semitono, destellos blancos, corona de espinas luminosa, tarjeta final con oración en gótica",
   "camara": "archivo",
   "texto_en_pantalla": "[subtítulos de la voz, frase por frase; palabras clave grandes en gótica («rise.»)]",
   "audio": "voz masculina tipo sermón/ensayo + música coral/épica que sube por bloques",
   "transicion_entrada": "corte"
  },
  {
   "n": 62,
   "inicio": 62.6,
   "fin": 63.2,
   "dur": 0.6,
   "imagen": "crucifijo en semitono, destellos blancos, corona de espinas luminosa, tarjeta final con oración en gótica",
   "camara": "archivo",
   "texto_en_pantalla": "[subtítulos de la voz, frase por frase; palabras clave grandes en gótica («rise.»)]",
   "audio": "voz masculina tipo sermón/ensayo + música coral/épica que sube por bloques",
   "transicion_entrada": "corte"
  },
  {
   "n": 63,
   "inicio": 63.2,
   "fin": 63.53,
   "dur": 0.33,
   "imagen": "crucifijo en semitono, destellos blancos, corona de espinas luminosa, tarjeta final con oración en gótica",
   "camara": "archivo",
   "texto_en_pantalla": "[subtítulos de la voz, frase por frase; palabras clave grandes en gótica («rise.»)]",
   "audio": "voz masculina tipo sermón/ensayo + música coral/épica que sube por bloques",
   "transicion_entrada": "corte"
  },
  {
   "n": 64,
   "inicio": 63.53,
   "fin": 64.03,
   "dur": 0.5,
   "imagen": "crucifijo en semitono, destellos blancos, corona de espinas luminosa, tarjeta final con oración en gótica",
   "camara": "archivo",
   "texto_en_pantalla": "[subtítulos de la voz, frase por frase; palabras clave grandes en gótica («rise.»)]",
   "audio": "voz masculina tipo sermón/ensayo + música coral/épica que sube por bloques",
   "transicion_entrada": "corte"
  },
  {
   "n": 65,
   "inicio": 64.03,
   "fin": 64.93,
   "dur": 0.9,
   "imagen": "crucifijo en semitono, destellos blancos, corona de espinas luminosa, tarjeta final con oración en gótica",
   "camara": "archivo",
   "texto_en_pantalla": "[subtítulos de la voz, frase por frase; palabras clave grandes en gótica («rise.»)]",
   "audio": "voz masculina tipo sermón/ensayo + música coral/épica que sube por bloques",
   "transicion_entrada": "corte"
  },
  {
   "n": 66,
   "inicio": 64.93,
   "fin": 65.53,
   "dur": 0.6,
   "imagen": "crucifijo en semitono, destellos blancos, corona de espinas luminosa, tarjeta final con oración en gótica",
   "camara": "archivo",
   "texto_en_pantalla": "[subtítulos de la voz, frase por frase; palabras clave grandes en gótica («rise.»)]",
   "audio": "voz masculina tipo sermón/ensayo + música coral/épica que sube por bloques",
   "transicion_entrada": "corte"
  },
  {
   "n": 67,
   "inicio": 65.53,
   "fin": 65.83,
   "dur": 0.3,
   "imagen": "crucifijo en semitono, destellos blancos, corona de espinas luminosa, tarjeta final con oración en gótica",
   "camara": "archivo",
   "texto_en_pantalla": "[subtítulos de la voz, frase por frase; palabras clave grandes en gótica («rise.»)]",
   "audio": "voz masculina tipo sermón/ensayo + música coral/épica que sube por bloques",
   "transicion_entrada": "corte"
  },
  {
   "n": 68,
   "inicio": 65.83,
   "fin": 66.53,
   "dur": 0.7,
   "imagen": "crucifijo en semitono, destellos blancos, corona de espinas luminosa, tarjeta final con oración en gótica",
   "camara": "archivo",
   "texto_en_pantalla": "[subtítulos de la voz, frase por frase; palabras clave grandes en gótica («rise.»)]",
   "audio": "voz masculina tipo sermón/ensayo + música coral/épica que sube por bloques",
   "transicion_entrada": "corte"
  },
  {
   "n": 69,
   "inicio": 66.53,
   "fin": 66.83,
   "dur": 0.3,
   "imagen": "crucifijo en semitono, destellos blancos, corona de espinas luminosa, tarjeta final con oración en gótica",
   "camara": "archivo",
   "texto_en_pantalla": "[subtítulos de la voz, frase por frase; palabras clave grandes en gótica («rise.»)]",
   "audio": "voz masculina tipo sermón/ensayo + música coral/épica que sube por bloques",
   "transicion_entrada": "corte"
  },
  {
   "n": 70,
   "inicio": 66.83,
   "fin": 67.63,
   "dur": 0.8,
   "imagen": "crucifijo en semitono, destellos blancos, corona de espinas luminosa, tarjeta final con oración en gótica",
   "camara": "archivo",
   "texto_en_pantalla": "[subtítulos de la voz, frase por frase; palabras clave grandes en gótica («rise.»)]",
   "audio": "voz masculina tipo sermón/ensayo + música coral/épica que sube por bloques",
   "transicion_entrada": "corte"
  },
  {
   "n": 71,
   "inicio": 67.63,
   "fin": 68.9,
   "dur": 1.27,
   "imagen": "crucifijo en semitono, destellos blancos, corona de espinas luminosa, tarjeta final con oración en gótica",
   "camara": "archivo",
   "texto_en_pantalla": "[subtítulos de la voz, frase por frase; palabras clave grandes en gótica («rise.»)]",
   "audio": "voz masculina tipo sermón/ensayo + música coral/épica que sube por bloques",
   "transicion_entrada": "corte"
  },
  {
   "n": 72,
   "inicio": 68.9,
   "fin": 71.6,
   "dur": 2.7,
   "imagen": "crucifijo en semitono, destellos blancos, corona de espinas luminosa, tarjeta final con oración en gótica",
   "camara": "archivo",
   "texto_en_pantalla": "[subtítulos de la voz, frase por frase; palabras clave grandes en gótica («rise.»)]",
   "audio": "voz masculina tipo sermón/ensayo + música coral/épica que sube por bloques",
   "transicion_entrada": "corte"
  },
  {
   "n": 73,
   "inicio": 71.6,
   "fin": 72.15,
   "dur": 0.55,
   "imagen": "crucifijo en semitono, destellos blancos, corona de espinas luminosa, tarjeta final con oración en gótica",
   "camara": "archivo",
   "texto_en_pantalla": "[subtítulos de la voz, frase por frase; palabras clave grandes en gótica («rise.»)]",
   "audio": "voz masculina tipo sermón/ensayo + música coral/épica que sube por bloques",
   "transicion_entrada": "corte"
  }
 ]
}
```
