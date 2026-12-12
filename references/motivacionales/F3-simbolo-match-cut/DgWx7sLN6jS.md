# F3-simbolo-match-cut · DgWx7sLN6jS
- Enlace: https://www.instagram.com/reel/DgWx7sLN6jS/
- Nota del encargo: figura centrada, azul dominante, serif pequena espaciada
- Duración: None s · Vistas: None · Likes: 41951

## Diagnóstico

- Duración 12.01 s · 1344×896 (3:2) · 30 fps · ~78 planos (media 0.15 s).
- Gancho 0–3 s: huella dactilar → anillos de madera → colina estratificada en 0.5 s: la rima de forma se entiende al instante.
- Desarrollo: catálogo de patrones concéntricos (anillos, olas, terrazas, conchas, laberintos) con el centro siempre al centro. Remate: yema de dedo y huella en vidrio (11.4–12 s). Loop natural con el plano 1.
- Texto: ninguno. Nota: no coincide con la descripción del encargo (figura centrada azul con serif); se documenta lo que hay.
- Imagen: imágenes generadas con IA, look fotográfico, cámara quieta; paleta tierra con azules; sin grano marcado.
- Sonido: ambiental ~87 bpm, −14.1 LUFS; cortes en subdivisión rápida; sin efectos ni voz.
- Por qué funciona: revela un patrón oculto «llevamos el paisaje en el dedo»; se manda a quien le gusta la naturaleza/diseño, efecto «wow, nunca lo había visto».
- Copiable: rima de forma centrada, abrir y cerrar con el mismo símbolo, ráfaga de 4–5 cuadros.
- No copiable: imágenes del autor, música.

## Técnicas

```json
{
 "video": "DgWx7sLN6jS",
 "familia": "F3",
 "techniques": [
  {
   "nombre": "rima de forma (pattern match)",
   "categoria": "transicion",
   "t_inicio": 0.0,
   "t_fin": 12.01,
   "descripcion": "Todos los planos comparten el mismo motivo: curvas concéntricas cuyo centro cae cerca del centro del cuadro; cada corte rima con el anterior.",
   "como_replicar": "Centro del patrón en (0.5, 0.45–0.55); escala del primer anillo similar entre planos (±20 %); orientación de las curvas coherente (arco hacia arriba).",
   "copiable": true
  },
  {
   "nombre": "abre y cierra con el mismo objeto",
   "categoria": "estructura",
   "t_inicio": 0.0,
   "t_fin": 12.01,
   "descripcion": "Empieza con una huella dactilar y termina con una huella en vidrio: el viaje por la naturaleza vuelve al cuerpo.",
   "como_replicar": "Primer y último plano = mismo símbolo en distinto soporte; el último dura 2–3× más.",
   "copiable": true
  },
  {
   "nombre": "ráfaga de 4–5 cuadros",
   "categoria": "ritmo",
   "t_inicio": 0.0,
   "t_fin": 11.7,
   "descripcion": "Planos de 0.10–0.20 s; el contenido es irreconocible a propósito en algunos, lo que importa es la forma.",
   "como_replicar": "4–5 cuadros a 30 fps; subdivisión rápida del tempo (~1/4 de tiempo a 87 bpm).",
   "copiable": true
  },
  {
   "nombre": "escala humana escondida",
   "categoria": "imagen",
   "t_inicio": 5.2,
   "t_fin": 10.5,
   "descripcion": "Aparecen figuras humanas diminutas (rojas) dentro de laberintos y cráteres: dan escala y un punto de atención.",
   "como_replicar": "1 de cada 8 planos con figura pequeña (1–2 % del alto) en color de acento.",
   "copiable": true
  },
  {
   "nombre": "paleta tierra con acentos fríos",
   "categoria": "color",
   "t_inicio": 0.0,
   "t_fin": 12.01,
   "descripcion": "Rojos tierra, arena, verdes musgo, con azules puntuales (hielo, ágata, plato).",
   "como_replicar": "Mantener saturación media; un azul cada 2–3 s para respirar.",
   "copiable": true
  }
 ]
}
```

## EDL

```json
{
 "video": "DgWx7sLN6jS",
 "duracion_s": 12.01,
 "resolucion": "1344x896",
 "fps": 30,
 "formato": "3:2 horizontal (en IG con barras)",
 "nota": "el encargo describe 'figura centrada, azul dominante, serif pequeña espaciada', pero este enlace es un montaje de patrones concéntricos sin texto; se analiza lo que realmente contiene",
 "planos": [
  {
   "n": 1,
   "inicio": 0.0,
   "fin": 0.2,
   "dur": 0.2,
   "imagen": "patrón de curvas concéntricas centrado: huella dactilar en tinta",
   "camara": "quieta (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista ambiental instrumental ~87 bpm, sin voz",
   "transicion_entrada": "inicio en frío"
  },
  {
   "n": 2,
   "inicio": 0.2,
   "fin": 0.333,
   "dur": 0.133,
   "imagen": "patrón de curvas concéntricas centrado: anillos de madera",
   "camara": "quieta (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista ambiental instrumental ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de forma"
  },
  {
   "n": 3,
   "inicio": 0.333,
   "fin": 0.5,
   "dur": 0.167,
   "imagen": "patrón de curvas concéntricas centrado: colina roja estratificada",
   "camara": "quieta (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista ambiental instrumental ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de forma"
  },
  {
   "n": 4,
   "inicio": 0.5,
   "fin": 0.633,
   "dur": 0.133,
   "imagen": "patrón de curvas concéntricas centrado: relieve de huella en barro",
   "camara": "quieta (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista ambiental instrumental ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de forma"
  },
  {
   "n": 5,
   "inicio": 0.633,
   "fin": 0.8,
   "dur": 0.167,
   "imagen": "patrón de curvas concéntricas centrado: concha",
   "camara": "quieta (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista ambiental instrumental ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de forma"
  },
  {
   "n": 6,
   "inicio": 0.8,
   "fin": 0.967,
   "dur": 0.167,
   "imagen": "patrón de curvas concéntricas centrado: colina con terrazas",
   "camara": "quieta (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista ambiental instrumental ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de forma"
  },
  {
   "n": 7,
   "inicio": 0.967,
   "fin": 1.1,
   "dur": 0.133,
   "imagen": "patrón de curvas concéntricas centrado: disco de vinilo",
   "camara": "quieta (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista ambiental instrumental ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de forma"
  },
  {
   "n": 8,
   "inicio": 1.1,
   "fin": 1.267,
   "dur": 0.167,
   "imagen": "patrón de curvas concéntricas centrado: cebolla morada cortada",
   "camara": "quieta (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista ambiental instrumental ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de forma"
  },
  {
   "n": 9,
   "inicio": 1.267,
   "fin": 1.4,
   "dur": 0.133,
   "imagen": "patrón de curvas concéntricas centrado: terrazas junto a río (aérea)",
   "camara": "quieta (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista ambiental instrumental ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de forma"
  },
  {
   "n": 10,
   "inicio": 1.4,
   "fin": 1.567,
   "dur": 0.167,
   "imagen": "patrón de curvas concéntricas centrado: hielo ondulado azul",
   "camara": "quieta (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista ambiental instrumental ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de forma"
  },
  {
   "n": 11,
   "inicio": 1.567,
   "fin": 1.767,
   "dur": 0.2,
   "imagen": "patrón de curvas concéntricas centrado: huella dorada sobre negro",
   "camara": "quieta (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista ambiental instrumental ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de forma"
  },
  {
   "n": 12,
   "inicio": 1.767,
   "fin": 1.833,
   "dur": 0.066,
   "imagen": "patrón de curvas concéntricas centrado: ondas en agua verde",
   "camara": "quieta (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista ambiental instrumental ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de forma"
  },
  {
   "n": 13,
   "inicio": 1.833,
   "fin": 2.0,
   "dur": 0.167,
   "imagen": "patrón de curvas concéntricas centrado: ágata azul",
   "camara": "quieta (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista ambiental instrumental ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de forma"
  },
  {
   "n": 14,
   "inicio": 2.0,
   "fin": 2.2,
   "dur": 0.2,
   "imagen": "patrón de curvas concéntricas centrado: árbol en colina",
   "camara": "quieta (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista ambiental instrumental ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de forma"
  },
  {
   "n": 15,
   "inicio": 2.2,
   "fin": 2.333,
   "dur": 0.133,
   "imagen": "patrón de curvas concéntricas centrado: arena roja ondulada",
   "camara": "quieta (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista ambiental instrumental ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de forma"
  },
  {
   "n": 16,
   "inicio": 2.333,
   "fin": 2.5,
   "dur": 0.167,
   "imagen": "patrón de curvas concéntricas centrado: croissant en plato",
   "camara": "quieta (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista ambiental instrumental ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de forma"
  },
  {
   "n": 17,
   "inicio": 2.5,
   "fin": 2.633,
   "dur": 0.133,
   "imagen": "patrón de curvas concéntricas centrado: jardín zen con piedra",
   "camara": "quieta (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista ambiental instrumental ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de forma"
  },
  {
   "n": 18,
   "inicio": 2.633,
   "fin": 2.8,
   "dur": 0.167,
   "imagen": "patrón de curvas concéntricas centrado: arrozales en terrazas",
   "camara": "quieta (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista ambiental instrumental ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de forma"
  },
  {
   "n": 19,
   "inicio": 2.8,
   "fin": 2.967,
   "dur": 0.167,
   "imagen": "patrón de curvas concéntricas centrado: trompa de elefante",
   "camara": "quieta (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista ambiental instrumental ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de forma"
  },
  {
   "n": 20,
   "inicio": 2.967,
   "fin": 3.1,
   "dur": 0.133,
   "imagen": "patrón de curvas concéntricas centrado: roca roja ondulada",
   "camara": "quieta (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista ambiental instrumental ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de forma"
  },
  {
   "n": 21,
   "inicio": 3.1,
   "fin": 3.267,
   "dur": 0.167,
   "imagen": "patrón de curvas concéntricas centrado: anillos de tronco cortado",
   "camara": "quieta (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista ambiental instrumental ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de forma"
  },
  {
   "n": 22,
   "inicio": 3.267,
   "fin": 3.4,
   "dur": 0.133,
   "imagen": "patrón de curvas concéntricas centrado: arco rojo",
   "camara": "quieta (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista ambiental instrumental ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de forma"
  },
  {
   "n": 23,
   "inicio": 3.4,
   "fin": 3.567,
   "dur": 0.167,
   "imagen": "patrón de curvas concéntricas centrado: concha nacarada",
   "camara": "quieta (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista ambiental instrumental ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de forma"
  },
  {
   "n": 24,
   "inicio": 3.567,
   "fin": 3.7,
   "dur": 0.133,
   "imagen": "patrón de curvas concéntricas centrado: anillo azul en el cielo",
   "camara": "quieta (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista ambiental instrumental ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de forma"
  },
  {
   "n": 25,
   "inicio": 3.7,
   "fin": 3.833,
   "dur": 0.133,
   "imagen": "patrón de curvas concéntricas centrado: duna con surcos",
   "camara": "quieta (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista ambiental instrumental ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de forma"
  },
  {
   "n": 26,
   "inicio": 3.833,
   "fin": 4.0,
   "dur": 0.167,
   "imagen": "patrón de curvas concéntricas centrado: huella iluminada",
   "camara": "quieta (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista ambiental instrumental ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de forma"
  },
  {
   "n": 27,
   "inicio": 4.0,
   "fin": 4.2,
   "dur": 0.2,
   "imagen": "patrón de curvas concéntricas centrado: silla de madera curva",
   "camara": "quieta (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista ambiental instrumental ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de forma"
  },
  {
   "n": 28,
   "inicio": 4.2,
   "fin": 4.333,
   "dur": 0.133,
   "imagen": "patrón de curvas concéntricas centrado: estratos de roca",
   "camara": "quieta (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista ambiental instrumental ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de forma"
  },
  {
   "n": 29,
   "inicio": 4.333,
   "fin": 4.467,
   "dur": 0.134,
   "imagen": "patrón de curvas concéntricas centrado: cesto en espiral",
   "camara": "quieta (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista ambiental instrumental ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de forma"
  },
  {
   "n": 30,
   "inicio": 4.467,
   "fin": 4.633,
   "dur": 0.166,
   "imagen": "patrón de curvas concéntricas centrado: cola de langosta",
   "camara": "quieta (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista ambiental instrumental ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de forma"
  },
  {
   "n": 31,
   "inicio": 4.633,
   "fin": 4.8,
   "dur": 0.167,
   "imagen": "patrón de curvas concéntricas centrado: pastel en capas",
   "camara": "quieta (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista ambiental instrumental ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de forma"
  },
  {
   "n": 32,
   "inicio": 4.8,
   "fin": 4.967,
   "dur": 0.167,
   "imagen": "patrón de curvas concéntricas centrado: anfiteatro de surcos con figura humana",
   "camara": "quieta (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista ambiental instrumental ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de forma"
  },
  {
   "n": 33,
   "inicio": 4.967,
   "fin": 5.1,
   "dur": 0.133,
   "imagen": "patrón de curvas concéntricas centrado: huella blanca",
   "camara": "quieta (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista ambiental instrumental ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de forma"
  },
  {
   "n": 34,
   "inicio": 5.1,
   "fin": 5.233,
   "dur": 0.133,
   "imagen": "patrón de curvas concéntricas centrado: hongo yesquero",
   "camara": "quieta (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista ambiental instrumental ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de forma"
  },
  {
   "n": 35,
   "inicio": 5.233,
   "fin": 5.4,
   "dur": 0.167,
   "imagen": "patrón de curvas concéntricas centrado: camino curvo en el pasto",
   "camara": "quieta (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista ambiental instrumental ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de forma"
  },
  {
   "n": 36,
   "inicio": 5.4,
   "fin": 5.567,
   "dur": 0.167,
   "imagen": "patrón de curvas concéntricas centrado: peine sobre arena",
   "camara": "quieta (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista ambiental instrumental ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de forma"
  },
  {
   "n": 37,
   "inicio": 5.567,
   "fin": 5.7,
   "dur": 0.133,
   "imagen": "patrón de curvas concéntricas centrado: col morada",
   "camara": "quieta (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista ambiental instrumental ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de forma"
  },
  {
   "n": 38,
   "inicio": 5.7,
   "fin": 5.833,
   "dur": 0.133,
   "imagen": "patrón de curvas concéntricas centrado: roca en nieve con surcos",
   "camara": "quieta (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista ambiental instrumental ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de forma"
  },
  {
   "n": 39,
   "inicio": 5.833,
   "fin": 6.0,
   "dur": 0.167,
   "imagen": "patrón de curvas concéntricas centrado: madera tallada",
   "camara": "quieta (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista ambiental instrumental ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de forma"
  },
  {
   "n": 40,
   "inicio": 6.0,
   "fin": 6.2,
   "dur": 0.2,
   "imagen": "patrón de curvas concéntricas centrado: malaquita",
   "camara": "quieta (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista ambiental instrumental ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de forma"
  },
  {
   "n": 41,
   "inicio": 6.2,
   "fin": 6.333,
   "dur": 0.133,
   "imagen": "patrón de curvas concéntricas centrado: cráter con figura roja",
   "camara": "quieta (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista ambiental instrumental ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de forma"
  },
  {
   "n": 42,
   "inicio": 6.333,
   "fin": 6.467,
   "dur": 0.134,
   "imagen": "patrón de curvas concéntricas centrado: cantera con figura",
   "camara": "quieta (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista ambiental instrumental ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de forma"
  },
  {
   "n": 43,
   "inicio": 6.467,
   "fin": 6.7,
   "dur": 0.233,
   "imagen": "patrón de curvas concéntricas centrado: plato de cerámica azul",
   "camara": "quieta (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista ambiental instrumental ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de forma"
  },
  {
   "n": 44,
   "inicio": 6.7,
   "fin": 6.8,
   "dur": 0.1,
   "imagen": "patrón de curvas concéntricas centrado: laberinto de pasto con figura roja",
   "camara": "quieta (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista ambiental instrumental ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de forma"
  },
  {
   "n": 45,
   "inicio": 6.8,
   "fin": 6.967,
   "dur": 0.167,
   "imagen": "patrón de curvas concéntricas centrado: roca en jardín zen",
   "camara": "quieta (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista ambiental instrumental ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de forma"
  },
  {
   "n": 46,
   "inicio": 6.967,
   "fin": 7.1,
   "dur": 0.133,
   "imagen": "patrón de curvas concéntricas centrado: charco con arcoíris",
   "camara": "quieta (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista ambiental instrumental ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de forma"
  },
  {
   "n": 47,
   "inicio": 7.1,
   "fin": 7.267,
   "dur": 0.167,
   "imagen": "patrón de curvas concéntricas centrado: teatro con balcones curvos",
   "camara": "quieta (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista ambiental instrumental ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de forma"
  },
  {
   "n": 48,
   "inicio": 7.267,
   "fin": 7.433,
   "dur": 0.166,
   "imagen": "patrón de curvas concéntricas centrado: relieve en pared verde",
   "camara": "quieta (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista ambiental instrumental ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de forma"
  },
  {
   "n": 49,
   "inicio": 7.433,
   "fin": 7.567,
   "dur": 0.134,
   "imagen": "patrón de curvas concéntricas centrado: ola oscura",
   "camara": "quieta (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista ambiental instrumental ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de forma"
  },
  {
   "n": 50,
   "inicio": 7.567,
   "fin": 7.7,
   "dur": 0.133,
   "imagen": "patrón de curvas concéntricas centrado: pan horneado",
   "camara": "quieta (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista ambiental instrumental ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de forma"
  },
  {
   "n": 51,
   "inicio": 7.7,
   "fin": 7.833,
   "dur": 0.133,
   "imagen": "patrón de curvas concéntricas centrado: gran domo con figura",
   "camara": "quieta (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista ambiental instrumental ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de forma"
  },
  {
   "n": 52,
   "inicio": 7.833,
   "fin": 8.0,
   "dur": 0.167,
   "imagen": "patrón de curvas concéntricas centrado: corte de roca blanca",
   "camara": "quieta (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista ambiental instrumental ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de forma"
  },
  {
   "n": 53,
   "inicio": 8.0,
   "fin": 8.2,
   "dur": 0.2,
   "imagen": "patrón de curvas concéntricas centrado: colina verde con terrazas",
   "camara": "quieta (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista ambiental instrumental ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de forma"
  },
  {
   "n": 54,
   "inicio": 8.2,
   "fin": 8.3,
   "dur": 0.1,
   "imagen": "patrón de curvas concéntricas centrado: tazón blanco",
   "camara": "quieta (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista ambiental instrumental ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de forma"
  },
  {
   "n": 55,
   "inicio": 8.3,
   "fin": 8.467,
   "dur": 0.167,
   "imagen": "patrón de curvas concéntricas centrado: casita roja en espiral de pasto",
   "camara": "quieta (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista ambiental instrumental ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de forma"
  },
  {
   "n": 56,
   "inicio": 8.467,
   "fin": 8.7,
   "dur": 0.233,
   "imagen": "patrón de curvas concéntricas centrado: rastrillo en arena",
   "camara": "quieta (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista ambiental instrumental ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de forma"
  },
  {
   "n": 57,
   "inicio": 8.7,
   "fin": 8.8,
   "dur": 0.1,
   "imagen": "patrón de curvas concéntricas centrado: piel rosada macro",
   "camara": "quieta (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista ambiental instrumental ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de forma"
  },
  {
   "n": 58,
   "inicio": 8.8,
   "fin": 8.967,
   "dur": 0.167,
   "imagen": "patrón de curvas concéntricas centrado: líneas curvas en plato",
   "camara": "quieta (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista ambiental instrumental ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de forma"
  },
  {
   "n": 59,
   "inicio": 8.967,
   "fin": 9.067,
   "dur": 0.1,
   "imagen": "patrón de curvas concéntricas centrado: estratos negros",
   "camara": "quieta (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista ambiental instrumental ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de forma"
  },
  {
   "n": 60,
   "inicio": 9.067,
   "fin": 9.267,
   "dur": 0.2,
   "imagen": "patrón de curvas concéntricas centrado: abanico de papel",
   "camara": "quieta (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista ambiental instrumental ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de forma"
  },
  {
   "n": 61,
   "inicio": 9.267,
   "fin": 9.433,
   "dur": 0.166,
   "imagen": "patrón de curvas concéntricas centrado: arcos de pasto",
   "camara": "quieta (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista ambiental instrumental ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de forma"
  },
  {
   "n": 62,
   "inicio": 9.433,
   "fin": 9.567,
   "dur": 0.134,
   "imagen": "patrón de curvas concéntricas centrado: vasija de barro",
   "camara": "quieta (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista ambiental instrumental ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de forma"
  },
  {
   "n": 63,
   "inicio": 9.567,
   "fin": 9.7,
   "dur": 0.133,
   "imagen": "patrón de curvas concéntricas centrado: círculos en tierra",
   "camara": "quieta (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista ambiental instrumental ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de forma"
  },
  {
   "n": 64,
   "inicio": 9.7,
   "fin": 9.833,
   "dur": 0.133,
   "imagen": "patrón de curvas concéntricas centrado: laberinto con figura roja",
   "camara": "quieta (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista ambiental instrumental ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de forma"
  },
  {
   "n": 65,
   "inicio": 9.833,
   "fin": 10.0,
   "dur": 0.167,
   "imagen": "patrón de curvas concéntricas centrado: huella en harina",
   "camara": "quieta (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista ambiental instrumental ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de forma"
  },
  {
   "n": 66,
   "inicio": 10.0,
   "fin": 10.2,
   "dur": 0.2,
   "imagen": "patrón de curvas concéntricas centrado: cañón rojo",
   "camara": "quieta (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista ambiental instrumental ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de forma"
  },
  {
   "n": 67,
   "inicio": 10.2,
   "fin": 10.3,
   "dur": 0.1,
   "imagen": "patrón de curvas concéntricas centrado: cuerda enrollada",
   "camara": "quieta (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista ambiental instrumental ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de forma"
  },
  {
   "n": 68,
   "inicio": 10.3,
   "fin": 10.467,
   "dur": 0.167,
   "imagen": "patrón de curvas concéntricas centrado: cuarzo rosa estratificado",
   "camara": "quieta (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista ambiental instrumental ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de forma"
  },
  {
   "n": 69,
   "inicio": 10.467,
   "fin": 10.633,
   "dur": 0.166,
   "imagen": "patrón de curvas concéntricas centrado: remolino con figura",
   "camara": "quieta (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista ambiental instrumental ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de forma"
  },
  {
   "n": 70,
   "inicio": 10.633,
   "fin": 10.8,
   "dur": 0.167,
   "imagen": "patrón de curvas concéntricas centrado: estela tras proa de bote",
   "camara": "quieta (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista ambiental instrumental ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de forma"
  },
  {
   "n": 71,
   "inicio": 10.8,
   "fin": 10.967,
   "dur": 0.167,
   "imagen": "patrón de curvas concéntricas centrado: colcha acolchada",
   "camara": "quieta (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista ambiental instrumental ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de forma"
  },
  {
   "n": 72,
   "inicio": 10.967,
   "fin": 11.067,
   "dur": 0.1,
   "imagen": "patrón de curvas concéntricas centrado: colina dorada",
   "camara": "quieta (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista ambiental instrumental ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de forma"
  },
  {
   "n": 73,
   "inicio": 11.067,
   "fin": 11.267,
   "dur": 0.2,
   "imagen": "patrón de curvas concéntricas centrado: placa grabada con buril",
   "camara": "quieta (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista ambiental instrumental ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de forma"
  },
  {
   "n": 74,
   "inicio": 11.267,
   "fin": 11.4,
   "dur": 0.133,
   "imagen": "patrón de curvas concéntricas centrado: huella en arena",
   "camara": "quieta (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista ambiental instrumental ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de forma"
  },
  {
   "n": 75,
   "inicio": 11.4,
   "fin": 11.567,
   "dur": 0.167,
   "imagen": "patrón de curvas concéntricas centrado: huracán visto desde el espacio",
   "camara": "quieta (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista ambiental instrumental ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de forma"
  },
  {
   "n": 76,
   "inicio": 11.567,
   "fin": 11.7,
   "dur": 0.133,
   "imagen": "patrón de curvas concéntricas centrado: yema de dedo macro",
   "camara": "quieta (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista ambiental instrumental ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de forma"
  },
  {
   "n": 77,
   "inicio": 11.7,
   "fin": 11.833,
   "dur": 0.133,
   "imagen": "patrón de curvas concéntricas centrado: niño con la mano en vidrio empañado",
   "camara": "quieta (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista ambiental instrumental ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de forma"
  },
  {
   "n": 78,
   "inicio": 11.833,
   "fin": 12.0,
   "dur": 0.167,
   "imagen": "patrón de curvas concéntricas centrado: huella en vidrio (final)",
   "camara": "quieta (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista ambiental instrumental ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de forma"
  }
 ]
}
```
