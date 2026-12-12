# F1-imagen-quieta-frase · DIkNv1fx-Bl
- Enlace: https://www.instagram.com/reel/DIkNv1fx-Bl/
- Nota del encargo: silueta junto al agua
- Duración: None s · Vistas: None · Likes: 57100

## Diagnóstico


- Duración: 65.3 s · 1080x1920 a 30.0 fps · formato: marco (ventanilla 4:3 redondeada sobre negro)
- Planos: 13 · duración media 5.02 s (cortes por detección de escena + revisión visual)
- Gancho 0–3 s: silueta frente al lago dentro de una ventanilla de película + voz grave y subtítulo amarillo con la primera palabra («Aprecia…»).
- Desarrollo: letanía de gratitud (aprecia el sol, la gente, el esfuerzo, las ideas de madrugada…). Reengancha cada ~10 s con una frase más personal; remate: «el lugar donde estás es donde debes estar» sobre pareja junto al lago.
- Texto: sans, ≈1.5 % de alto, amarillo #EDE35A, abajo dentro de la ventanilla, sincronizado frase a frase con la voz (traducción al español).
- Imagen: material de terceros/propio de bosque, café y montaña; grade sepia/oliva, viñeta, grano medio; planos fijos de 3–8 s.
- Sonido: voz al frente (−14 LUFS integrados, LRA 5.7), cama de piano/ambiental baja; silencios cortos entre frases.
- Por qué funciona: guion de gratitud identificable; se manda «para ti» a alguien querido.
- Copiable: estructura de gratitud, voz + subtítulos traducidos, ventanilla sepia. No copiable: la narración original (es de terceros), las tomas, la marca de agua.
- Sub-variante: **marco + voz + subtítulos** (preset `gratitud-voz-subtitulos`). Es la referencia del «guion de gratitud».

## Técnicas

```json
{
 "video": "DIkNv1fx-Bl",
 "familia": "F1-imagen-quieta-frase",
 "techniques": [
  {
   "nombre": "voz en inglés, subtítulos en español",
   "categoria": "texto",
   "t_inicio": 0,
   "t_fin": 65.3,
   "descripcion": "La narración original es en inglés y los subtítulos están traducidos al español: el público hispano lee, el audio conserva el tono.",
   "como_replicar": "Subtítulos de 1–2 líneas por frase de voz, sans 26–30 px (≈1.5 % alto), amarillo #EDE35A, dentro de la ventanilla abajo (y≈83 %), cambio por corte en cada pausa.",
   "copiable": true
  },
  {
   "nombre": "lista de gratitud",
   "categoria": "estructura",
   "t_inicio": 0,
   "t_fin": 65.3,
   "descripcion": "Guion en letanía: cada frase empieza con el mismo verbo (aprecia…) y avanza de lo pequeño (el sol, una sonrisa) a lo grande (estar aquí, el lugar donde estás).",
   "como_replicar": "Anáfora de 12–18 frases cortas; cierre con una frase que sitúe al espectador («donde estás es donde debes estar»).",
   "copiable": true
  },
  {
   "nombre": "ventanilla de proyector sepia",
   "categoria": "imagen",
   "t_inicio": 0,
   "t_fin": 65.3,
   "descripcion": "Imagen 4:3 de esquinas redondeadas sobre negro, grade sepia/verde oliva, viñeta fuerte y marca de agua discreta.",
   "como_replicar": "Ventanilla ~1000×780 en 1080×1920, radio 40 px; grade: sombras #2A2614, altas #F2DDA6, saturación −35 %, viñeta 40 %.",
   "copiable": true
  },
  {
   "nombre": "planos largos de 3–8 s",
   "categoria": "ritmo",
   "t_inicio": 0,
   "t_fin": 65.3,
   "descripcion": "Pocos cortes (≈13 en 65 s); cada imagen respira bajo la voz.",
   "como_replicar": "Un plano por 1–3 frases de voz; corta en las pausas de la narración.",
   "copiable": true
  }
 ]
}
```

## EDL

```json
{
 "video": "DIkNv1fx-Bl",
 "duracion_s": 65.32,
 "resolucion": "1080x1920",
 "fps": 30.0,
 "formato": "marco (ventanilla 4:3 redondeada sobre negro)",
 "planos": [
  {
   "n": 1,
   "inicio": 0.0,
   "fin": 4.6,
   "dur": 4.6,
   "imagen": "silueta con bastón frente a lago con árboles muertos",
   "camara": "quieta",
   "texto_en_pantalla": "Aprecia todo",
   "audio": "voz masculina en inglés (lista de gratitud) + piano/ambiental suave debajo",
   "transicion_entrada": "inicio en el cuadro 0"
  },
  {
   "n": 2,
   "inicio": 4.6,
   "fin": 8.83,
   "dur": 4.23,
   "imagen": "bosque de pinos a contraluz",
   "camara": "quieta",
   "texto_en_pantalla": "Aprecia todo",
   "audio": "voz masculina en inglés (lista de gratitud) + piano/ambiental suave debajo",
   "transicion_entrada": "corte"
  },
  {
   "n": 3,
   "inicio": 8.83,
   "fin": 12.57,
   "dur": 3.74,
   "imagen": "dos personas junto al lago con mochila",
   "camara": "quieta",
   "texto_en_pantalla": "Aprecia todo",
   "audio": "voz masculina en inglés (lista de gratitud) + piano/ambiental suave debajo",
   "transicion_entrada": "corte"
  },
  {
   "n": 4,
   "inicio": 12.57,
   "fin": 15.17,
   "dur": 2.6,
   "imagen": "persona preparando café junto a ventana",
   "camara": "quieta",
   "texto_en_pantalla": "Aprecia todo",
   "audio": "voz masculina en inglés (lista de gratitud) + piano/ambiental suave debajo",
   "transicion_entrada": "corte"
  },
  {
   "n": 5,
   "inicio": 15.17,
   "fin": 16.37,
   "dur": 1.2,
   "imagen": "taza/cafetera en macro",
   "camara": "quieta",
   "texto_en_pantalla": "Aprecia todo",
   "audio": "voz masculina en inglés (lista de gratitud) + piano/ambiental suave debajo",
   "transicion_entrada": "corte"
  },
  {
   "n": 6,
   "inicio": 16.37,
   "fin": 21.8,
   "dur": 5.43,
   "imagen": "lago al atardecer con montaña",
   "camara": "quieta",
   "texto_en_pantalla": "Aprecia todo",
   "audio": "voz masculina en inglés (lista de gratitud) + piano/ambiental suave debajo",
   "transicion_entrada": "corte"
  },
  {
   "n": 7,
   "inicio": 21.8,
   "fin": 26.8,
   "dur": 5.0,
   "imagen": "dos personas sentadas de espaldas tomando café",
   "camara": "quieta",
   "texto_en_pantalla": "Aprecia todo",
   "audio": "voz masculina en inglés (lista de gratitud) + piano/ambiental suave debajo",
   "transicion_entrada": "corte"
  },
  {
   "n": 8,
   "inicio": 26.8,
   "fin": 30.07,
   "dur": 3.27,
   "imagen": "hongos en el bosque",
   "camara": "quieta",
   "texto_en_pantalla": "Aprecia todo",
   "audio": "voz masculina en inglés (lista de gratitud) + piano/ambiental suave debajo",
   "transicion_entrada": "corte"
  },
  {
   "n": 9,
   "inicio": 30.07,
   "fin": 34.97,
   "dur": 4.9,
   "imagen": "copas oscuras de árboles",
   "camara": "quieta",
   "texto_en_pantalla": "Aprecia todo",
   "audio": "voz masculina en inglés (lista de gratitud) + piano/ambiental suave debajo",
   "transicion_entrada": "corte"
  },
  {
   "n": 10,
   "inicio": 34.97,
   "fin": 51.9,
   "dur": 16.93,
   "imagen": "excursionista de chamarra amarilla en bosque; bosque de pinos; hongos en grupo",
   "camara": "quieta, cortes suaves",
   "texto_en_pantalla": "Aprecia todo",
   "audio": "voz masculina en inglés (lista de gratitud) + piano/ambiental suave debajo",
   "transicion_entrada": "corte"
  },
  {
   "n": 11,
   "inicio": 51.9,
   "fin": 56.13,
   "dur": 4.23,
   "imagen": "amigos sentados en tronco",
   "camara": "quieta",
   "texto_en_pantalla": "Aprecia todo",
   "audio": "voz masculina en inglés (lista de gratitud) + piano/ambiental suave debajo",
   "transicion_entrada": "corte"
  },
  {
   "n": 12,
   "inicio": 56.13,
   "fin": 59.33,
   "dur": 3.2,
   "imagen": "persona entre árboles",
   "camara": "quieta",
   "texto_en_pantalla": "Aprecia todo",
   "audio": "voz masculina en inglés (lista de gratitud) + piano/ambiental suave debajo",
   "transicion_entrada": "corte"
  },
  {
   "n": 13,
   "inicio": 59.33,
   "fin": 65.32,
   "dur": 5.99,
   "imagen": "pareja en silueta junto al lago entre troncos",
   "camara": "quieta",
   "texto_en_pantalla": "Aprecia todo",
   "audio": "voz masculina en inglés (lista de gratitud) + piano/ambiental suave debajo",
   "transicion_entrada": "corte"
  }
 ]
}
```
