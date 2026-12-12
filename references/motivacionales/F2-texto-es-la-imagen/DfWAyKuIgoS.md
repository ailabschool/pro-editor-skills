# F2-texto-es-la-imagen · DfWAyKuIgoS
- Enlace: https://www.instagram.com/reel/DfWAyKuIgoS/
- Nota del encargo: primeros segundos: banda crema, fotos B/N apiladas, serif italica
- Duración: None s · Vistas: None · Likes: 4230

## Diagnóstico


- **Duración** 46.3 s (foco en 0–7 s) · **formato** banda 16:9 (1440x810) centrada en 9:16 · ~45 cortes; media ≈ 1 s en la enumeración, 3–5 s en el resto.
- **Gancho 0–3 s**: sobre negro, una frase en serif pequeña se escribe con la voz y, al lado del cursor, un retrato histórico B/N cambia cada ~0.3 s: el texto «convoca» a los inventores.
- **Desarrollo**: 5.4 s corte a banda crema con una pila de fotos B/N que caen y la frase «constrúyelo»; luego archivo y fotos icónicas con subtítulos serif palabra por palabra; enumeración de verbos con un plano por verbo. **Remate**: tres preguntas con palabras dispersas y ficha final en versales.
- **Texto**: serif de libro condensada (tipo Cormorant/Caslon), blanca, pequeña (≈ 3–4 % del ancho), centrada; acento con la itálica de la misma familia en la última palabra; a veces una palabra en rojo. Entra palabra por palabra con la voz, por corte.
- **Imagen**: negro, crema #F4F2EE, archivo B/N con grano real, algunas fotos a color con cielo en movimiento; las fotos de la pila tienen sombra y rotación leve.
- **Sonido**: voz masculina calmada en inglés (~130 ppm) con pausas entre frases; piano/cuerdas suaves; cortes al inicio de palabra en la enumeración.
- **Por qué funciona**: pieza institucional que suena a manifiesto («alguien tiene que construirlo»); se comparte en entornos de tecnología/educación. El tipeo + retrato que salta es un gancho visual barato y elegante.
- **Se puede copiar**: tipeo con retrato que salta, pila de fotos B/N, itálica como acento, un plano por verbo, ficha final. **No**: las fotos de archivo con derechos, la marca del evento, la locución.

## Técnicas

```json
{
 "video": "DfWAyKuIgoS",
 "familia": "F2",
 "techniques": [
  {
   "nombre": "tipeo sincronizado con retrato que salta",
   "categoria": "texto",
   "t_inicio": 0,
   "t_fin": 5.43,
   "descripcion": "La frase se escribe palabra por palabra al ritmo de la voz en serif pequeña; a la derecha del cursor un retrato B/N de ~8 % del ancho cambia cada ~0.3 s.",
   "como_replicar": "texto garamond tam 0.035 centrado; imagen secuencia intervalo 0.25–0.3 en caja pequeña junto al texto, visible solo mientras se escribe",
   "copiable": true
  },
  {
   "nombre": "última palabra en itálica",
   "categoria": "texto",
   "t_inicio": 3.0,
   "t_fin": 5.43,
   "descripcion": "La palabra que cierra la frase cambia a la itálica de la misma familia: acento sin color.",
   "como_replicar": "{it}garamond_it en la última palabra",
   "copiable": true
  },
  {
   "nombre": "pila de fotos que caen",
   "categoria": "imagen",
   "t_inicio": 5.43,
   "t_fin": 7.0,
   "descripcion": "Sobre banda crema #F4F2EE, 3–4 fotos B/N caen una sobre otra (rotación ±7°, golpe de escala) y la frase corta queda encima.",
   "como_replicar": "capa pila intervalo 0.35, caída 0.14 s, escala 1.12→1, sombra",
   "copiable": true
  },
  {
   "nombre": "texto chico, mucho aire",
   "categoria": "texto",
   "t_inicio": 0,
   "t_fin": 46.28,
   "descripcion": "El texto nunca pasa del 3–4 % del ancho: la imagen respira y el texto se lee como subtítulo editorial.",
   "como_replicar": "tam 0.03–0.045",
   "copiable": true
  },
  {
   "nombre": "un verbo, un plano",
   "categoria": "ritmo",
   "t_inicio": 21.2,
   "t_fin": 26.0,
   "descripcion": "En la enumeración cada verbo de la voz tiene su propio plano y su palabra en itálica.",
   "como_replicar": "corte en el inicio de cada palabra de words.json",
   "copiable": true
  },
  {
   "nombre": "preguntas dispersas al cierre",
   "categoria": "estructura",
   "t_inicio": 36.5,
   "t_fin": 43.0,
   "descripcion": "Las tres preguntas finales reparten sus palabras por el cuadro en el orden de la voz.",
   "como_replicar": "modo disperso con posiciones a mano",
   "copiable": true
  },
  {
   "nombre": "ficha final en versales",
   "categoria": "estructura",
   "t_inicio": 43.0,
   "t_fin": 46.28,
   "descripcion": "Cierre sobrio en negro con versales serif centradas.",
   "como_replicar": "serif mayúsculas tam 0.035 + línea pequeña",
   "copiable": true
  }
 ]
}
```

## EDL

```json
{
 "video": "DfWAyKuIgoS",
 "duracion_s": 46.28,
 "resolucion": "1440x2560",
 "fps": 30,
 "formato": "banda horizontal",
 "planos": [
  {
   "n": 1,
   "inicio": 0,
   "fin": 5.43,
   "dur": 5.43,
   "imagen": "negro; junto al cursor de texto un retrato pequeño en B/N cambia cada ~0.3 s (personajes históricos)",
   "camara": "quieta / movimiento lento",
   "texto_en_pantalla": "serif pequeña blanca se escribe palabra por palabra al ritmo de la voz; última palabra en itálica",
   "audio": "voz masculina en off (inglés) + piano",
   "transicion_entrada": "corte"
  },
  {
   "n": 2,
   "inicio": 5.43,
   "fin": 7.0,
   "dur": 1.57,
   "imagen": "banda crema: pila de fotos B/N que caen una sobre otra con leve rotación",
   "camara": "quieta / movimiento lento",
   "texto_en_pantalla": "texto blanco en serif sobre la pila (frase corta, punto final)",
   "audio": "voz; golpe suave en cada foto",
   "transicion_entrada": "corte"
  },
  {
   "n": 3,
   "inicio": 7.0,
   "fin": 12.1,
   "dur": 5.1,
   "imagen": "foto de edificio universitario: primero B/N, luego a color con cielo en movimiento",
   "camara": "quieta / movimiento lento",
   "texto_en_pantalla": "subtítulo serif con palabra pequeña en itálica encima",
   "audio": "voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 4,
   "inicio": 12.1,
   "fin": 16.5,
   "dur": 4.4,
   "imagen": "archivo B/N: profesor en pizarrón, hangar, estructura de cohete",
   "camara": "quieta / movimiento lento",
   "texto_en_pantalla": "subtítulo serif palabra por palabra",
   "audio": "voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 5,
   "inicio": 16.5,
   "fin": 21.2,
   "dur": 4.7,
   "imagen": "banda crema con texto pequeño y una imagen chica que aparece junto a la palabra (cerebro, dibujo)",
   "camara": "quieta / movimiento lento",
   "texto_en_pantalla": "palabras dispersas en serif pequeña",
   "audio": "voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 6,
   "inicio": 21.2,
   "fin": 26.0,
   "dur": 4.8,
   "imagen": "ojo macro, persona en escritorio, proyector, planeta: un plano por verbo",
   "camara": "quieta / movimiento lento",
   "texto_en_pantalla": "un verbo en itálica por plano",
   "audio": "voz enumera verbos, cada uno con su corte",
   "transicion_entrada": "corte"
  },
  {
   "n": 7,
   "inicio": 26.0,
   "fin": 32.4,
   "dur": 6.4,
   "imagen": "archivo y fotos icónicas (retrato B/N, evolución, cohete, pizarrón)",
   "camara": "quieta / movimiento lento",
   "texto_en_pantalla": "frase en serif con palabra clave en itálica de color",
   "audio": "voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 8,
   "inicio": 32.4,
   "fin": 36.5,
   "dur": 4.1,
   "imagen": "Tierra y Luna en el espacio",
   "camara": "quieta / movimiento lento",
   "texto_en_pantalla": "palabras repartidas en el cuadro, algunas en rojo",
   "audio": "voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 9,
   "inicio": 36.5,
   "fin": 43.0,
   "dur": 6.5,
   "imagen": "paisajes: silueta en colina, ciudad nocturna, barco al atardecer",
   "camara": "quieta / movimiento lento",
   "texto_en_pantalla": "preguntas finales con palabras dispersas por el cuadro",
   "audio": "voz: tres preguntas",
   "transicion_entrada": "corte"
  },
  {
   "n": 10,
   "inicio": 43.0,
   "fin": 46.28,
   "dur": 3.28,
   "imagen": "negro",
   "camara": "quieta / movimiento lento",
   "texto_en_pantalla": "ficha final centrada en versales serif (evento, edición, fecha)",
   "audio": "música resuelve",
   "transicion_entrada": "corte"
  }
 ],
 "nota": "16:9 dentro de 9:16 (banda 1440x810 centrada). El encargo pide los primeros segundos (0–7 s); el resto se resume por bloques (~45 cortes)"
}
```
