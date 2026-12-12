# F3-simbolo-match-cut · DgS7wJDA2p1
- Enlace: https://www.instagram.com/reel/DgS7wJDA2p1/
- Nota del encargo: hilo rojo al centro, cine surrealista; hilo lleva a un objeto al final
- Duración: None s · Vistas: None · Likes: 301481

## Diagnóstico

- Duración 12.04 s · 1620×1080 (3:2, en 9:16 con barras) · 24 fps · ~74 planos (media 0.16 s; 4 cuadros); último plano ~0.5 s.
- Gancho 0–3 s: bastidor de bordado → cerillo → naranja → medusas en 1 s: el cerebro detecta la línea roja constante y se queda a ver «a dónde va».
- Desarrollo: ráfaga de mundos (naturaleza, cocina, espacio, ciudad) con el hilo siempre a media altura; reenganches con gags (pájaros, calcetines). Remate: dos manos de distinto tono de piel unidas por el hilo (11.5 s). Sin cierre extra: loop.
- Texto: ninguno en pantalla; la leyenda del hilo rojo va en el copy.
- Imagen: planos generados con IA, look de película (contraste suave, grano fino), cámara casi quieta; el hilo rojo saturado (#C8141E aprox.) es el único acento.
- Sonido: instrumental emotiva ~87 bpm, −14.1 LUFS; los cortes van en subdivisión rápida, no en cada golpe; sin efectos.
- Por qué funciona: concepto romántico conocido (el hilo rojo del destino) demostrado visualmente; se manda a la pareja o a la mejor amiga.
- Copiable: línea continua a altura fija, ráfaga de 3–5 cuadros, remate en objeto final con sentido. Adaptación del encargo: que el hilo termine en un objeto/producto.
- No copiable: las imágenes generadas del autor, la música.

## Técnicas

```json
{
 "video": "DgS7wJDA2p1",
 "familia": "F3",
 "techniques": [
  {
   "nombre": "línea continua entre planos",
   "categoria": "transicion",
   "t_inicio": 0.0,
   "t_fin": 12.04,
   "descripcion": "Un elemento (hilo rojo) cruza todos los planos a la misma altura y con el mismo grosor: el corte se esconde y el ojo sigue la línea.",
   "como_replicar": "Hilo a y=0.49–0.50 del alto (±2 %), grosor 0.6–1.5 % del alto, rojo saturado #C8141E; en cada plano alinear la línea antes de cortar.",
   "copiable": true
  },
  {
   "nombre": "ráfaga de 4 cuadros",
   "categoria": "ritmo",
   "t_inicio": 0.17,
   "t_fin": 11.5,
   "descripcion": "Planos de 0.12–0.21 s (3–5 cuadros a 24 fps): el contenido cambia tan rápido que lo único estable es la línea.",
   "como_replicar": "Duración de plano = 4 cuadros a 24 fps (≈ 1/4 de tiempo a 87 bpm); variar 3–5 cuadros para que no sea mecánico.",
   "copiable": true
  },
  {
   "nombre": "variedad máxima de mundos",
   "categoria": "imagen",
   "t_inicio": 0.0,
   "t_fin": 11.5,
   "descripcion": "Cada plano es un mundo distinto (fruta, espacio, ciudad, animal, cocina): la idea «todo está conectado» se demuestra por acumulación.",
   "como_replicar": "Alternar escala (macro / paisaje / espacio), temperatura (cálido / frío) y textura; ningún mundo se repite seguido.",
   "copiable": true
  },
  {
   "nombre": "el hilo actúa",
   "categoria": "imagen",
   "t_inicio": 1.08,
   "t_fin": 11.0,
   "descripcion": "De vez en cuando el hilo interactúa con el mundo (pájaros posados, calcetines colgados, tejido, telar): pequeño gag que premia al que mira.",
   "como_replicar": "Cada 2–3 s, un plano donde la línea es parte del objeto (cuerda de tender, cable, tejido).",
   "copiable": true
  },
  {
   "nombre": "remate en el objeto que da sentido",
   "categoria": "estructura",
   "t_inicio": 11.54,
   "t_fin": 12.04,
   "descripcion": "La ráfaga termina en dos manos unidas por el hilo: el símbolo se resuelve en el objeto final y el plano dura 3 veces más.",
   "como_replicar": "Último plano 0.5–1.5 s; el símbolo termina amarrado/insertado en el objeto final, alineado con su posición de toda la ráfaga.",
   "copiable": true
  },
  {
   "nombre": "color único sobre fotografía",
   "categoria": "color",
   "t_inicio": 0.0,
   "t_fin": 12.04,
   "descripcion": "Todo lo demás es fotografía de tonos variados; el rojo saturado del hilo es el único acento constante.",
   "como_replicar": "El símbolo es el único elemento de alta saturación; desaturar 10–20 % el resto si compite.",
   "copiable": true
  }
 ]
}
```

## EDL

```json
{
 "video": "DgS7wJDA2p1",
 "duracion_s": 12.04,
 "resolucion": "1620x1080",
 "fps": 24,
 "formato": "3:2 horizontal (en IG con barras negras arriba y abajo)",
 "nota": "cortes detectados por diferencia de cuadros y verificados en hoja de contactos; algunos planos se parten en dos por movimiento interno",
 "planos": [
  {
   "n": 1,
   "inicio": 0.0,
   "fin": 0.167,
   "dur": 0.167,
   "imagen": "hilo rojo horizontal a media altura (y≈0.49) atraviesa: bastidor de bordado",
   "camara": "quieta o empuje lento (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista instrumental emotiva (piano/cuerdas) ~87 bpm, sin voz",
   "transicion_entrada": "inicio en frío"
  },
  {
   "n": 2,
   "inicio": 0.167,
   "fin": 0.5,
   "dur": 0.333,
   "imagen": "hilo rojo horizontal a media altura (y≈0.49) atraviesa: cerillo encendido",
   "camara": "quieta o empuje lento (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista instrumental emotiva (piano/cuerdas) ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de línea"
  },
  {
   "n": 3,
   "inicio": 0.5,
   "fin": 0.625,
   "dur": 0.125,
   "imagen": "hilo rojo horizontal a media altura (y≈0.49) atraviesa: rodaja de naranja",
   "camara": "quieta o empuje lento (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista instrumental emotiva (piano/cuerdas) ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de línea"
  },
  {
   "n": 4,
   "inicio": 0.625,
   "fin": 0.792,
   "dur": 0.167,
   "imagen": "hilo rojo horizontal a media altura (y≈0.49) atraviesa: naranja a contraluz",
   "camara": "quieta o empuje lento (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista instrumental emotiva (piano/cuerdas) ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de línea"
  },
  {
   "n": 5,
   "inicio": 0.792,
   "fin": 0.958,
   "dur": 0.166,
   "imagen": "hilo rojo horizontal a media altura (y≈0.49) atraviesa: medusas",
   "camara": "quieta o empuje lento (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista instrumental emotiva (piano/cuerdas) ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de línea"
  },
  {
   "n": 6,
   "inicio": 0.958,
   "fin": 1.083,
   "dur": 0.125,
   "imagen": "hilo rojo horizontal a media altura (y≈0.49) atraviesa: medusas",
   "camara": "quieta o empuje lento (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista instrumental emotiva (piano/cuerdas) ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de línea"
  },
  {
   "n": 7,
   "inicio": 1.083,
   "fin": 1.25,
   "dur": 0.167,
   "imagen": "hilo rojo horizontal a media altura (y≈0.49) atraviesa: manos tejiendo",
   "camara": "quieta o empuje lento (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista instrumental emotiva (piano/cuerdas) ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de línea"
  },
  {
   "n": 8,
   "inicio": 1.25,
   "fin": 1.375,
   "dur": 0.125,
   "imagen": "hilo rojo horizontal a media altura (y≈0.49) atraviesa: manos tejiendo",
   "camara": "quieta o empuje lento (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista instrumental emotiva (piano/cuerdas) ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de línea"
  },
  {
   "n": 9,
   "inicio": 1.375,
   "fin": 1.542,
   "dur": 0.167,
   "imagen": "hilo rojo horizontal a media altura (y≈0.49) atraviesa: placa de circuito",
   "camara": "quieta o empuje lento (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista instrumental emotiva (piano/cuerdas) ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de línea"
  },
  {
   "n": 10,
   "inicio": 1.542,
   "fin": 1.75,
   "dur": 0.208,
   "imagen": "hilo rojo horizontal a media altura (y≈0.49) atraviesa: placa de circuito",
   "camara": "quieta o empuje lento (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista instrumental emotiva (piano/cuerdas) ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de línea"
  },
  {
   "n": 11,
   "inicio": 1.75,
   "fin": 1.833,
   "dur": 0.083,
   "imagen": "hilo rojo horizontal a media altura (y≈0.49) atraviesa: dibujo infantil a crayón",
   "camara": "quieta o empuje lento (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista instrumental emotiva (piano/cuerdas) ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de línea"
  },
  {
   "n": 12,
   "inicio": 1.833,
   "fin": 2.0,
   "dur": 0.167,
   "imagen": "hilo rojo horizontal a media altura (y≈0.49) atraviesa: dibujo infantil",
   "camara": "quieta o empuje lento (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista instrumental emotiva (piano/cuerdas) ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de línea"
  },
  {
   "n": 13,
   "inicio": 2.0,
   "fin": 2.167,
   "dur": 0.167,
   "imagen": "hilo rojo horizontal a media altura (y≈0.49) atraviesa: copa de vino y vela",
   "camara": "quieta o empuje lento (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista instrumental emotiva (piano/cuerdas) ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de línea"
  },
  {
   "n": 14,
   "inicio": 2.167,
   "fin": 2.333,
   "dur": 0.166,
   "imagen": "hilo rojo horizontal a media altura (y≈0.49) atraviesa: gato dormido sobre madera",
   "camara": "quieta o empuje lento (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista instrumental emotiva (piano/cuerdas) ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de línea"
  },
  {
   "n": 15,
   "inicio": 2.333,
   "fin": 2.5,
   "dur": 0.167,
   "imagen": "hilo rojo horizontal a media altura (y≈0.49) atraviesa: gato",
   "camara": "quieta o empuje lento (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista instrumental emotiva (piano/cuerdas) ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de línea"
  },
  {
   "n": 16,
   "inicio": 2.5,
   "fin": 2.625,
   "dur": 0.125,
   "imagen": "hilo rojo horizontal a media altura (y≈0.49) atraviesa: galaxia",
   "camara": "quieta o empuje lento (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista instrumental emotiva (piano/cuerdas) ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de línea"
  },
  {
   "n": 17,
   "inicio": 2.625,
   "fin": 2.792,
   "dur": 0.167,
   "imagen": "hilo rojo horizontal a media altura (y≈0.49) atraviesa: rodaja de kiwi",
   "camara": "quieta o empuje lento (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista instrumental emotiva (piano/cuerdas) ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de línea"
  },
  {
   "n": 18,
   "inicio": 2.792,
   "fin": 2.958,
   "dur": 0.166,
   "imagen": "hilo rojo horizontal a media altura (y≈0.49) atraviesa: kiwi",
   "camara": "quieta o empuje lento (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista instrumental emotiva (piano/cuerdas) ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de línea"
  },
  {
   "n": 19,
   "inicio": 2.958,
   "fin": 3.083,
   "dur": 0.125,
   "imagen": "hilo rojo horizontal a media altura (y≈0.49) atraviesa: reloj de arena",
   "camara": "quieta o empuje lento (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista instrumental emotiva (piano/cuerdas) ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de línea"
  },
  {
   "n": 20,
   "inicio": 3.083,
   "fin": 3.25,
   "dur": 0.167,
   "imagen": "hilo rojo horizontal a media altura (y≈0.49) atraviesa: escarcha azul",
   "camara": "quieta o empuje lento (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista instrumental emotiva (piano/cuerdas) ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de línea"
  },
  {
   "n": 21,
   "inicio": 3.25,
   "fin": 3.375,
   "dur": 0.125,
   "imagen": "hilo rojo horizontal a media altura (y≈0.49) atraviesa: escarcha",
   "camara": "quieta o empuje lento (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista instrumental emotiva (piano/cuerdas) ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de línea"
  },
  {
   "n": 22,
   "inicio": 3.375,
   "fin": 3.542,
   "dur": 0.167,
   "imagen": "hilo rojo horizontal a media altura (y≈0.49) atraviesa: guitarra",
   "camara": "quieta o empuje lento (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista instrumental emotiva (piano/cuerdas) ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de línea"
  },
  {
   "n": 23,
   "inicio": 3.542,
   "fin": 3.667,
   "dur": 0.125,
   "imagen": "hilo rojo horizontal a media altura (y≈0.49) atraviesa: pluma blanca",
   "camara": "quieta o empuje lento (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista instrumental emotiva (piano/cuerdas) ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de línea"
  },
  {
   "n": 24,
   "inicio": 3.667,
   "fin": 3.833,
   "dur": 0.166,
   "imagen": "hilo rojo horizontal a media altura (y≈0.49) atraviesa: pluma",
   "camara": "quieta o empuje lento (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista instrumental emotiva (piano/cuerdas) ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de línea"
  },
  {
   "n": 25,
   "inicio": 3.833,
   "fin": 4.0,
   "dur": 0.167,
   "imagen": "hilo rojo horizontal a media altura (y≈0.49) atraviesa: mano en rayos X",
   "camara": "quieta o empuje lento (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista instrumental emotiva (piano/cuerdas) ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de línea"
  },
  {
   "n": 26,
   "inicio": 4.0,
   "fin": 4.167,
   "dur": 0.167,
   "imagen": "hilo rojo horizontal a media altura (y≈0.49) atraviesa: plato de espagueti",
   "camara": "quieta o empuje lento (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista instrumental emotiva (piano/cuerdas) ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de línea"
  },
  {
   "n": 27,
   "inicio": 4.167,
   "fin": 4.333,
   "dur": 0.166,
   "imagen": "hilo rojo horizontal a media altura (y≈0.49) atraviesa: espagueti",
   "camara": "quieta o empuje lento (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista instrumental emotiva (piano/cuerdas) ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de línea"
  },
  {
   "n": 28,
   "inicio": 4.333,
   "fin": 4.458,
   "dur": 0.125,
   "imagen": "hilo rojo horizontal a media altura (y≈0.49) atraviesa: burbuja",
   "camara": "quieta o empuje lento (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista instrumental emotiva (piano/cuerdas) ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de línea"
  },
  {
   "n": 29,
   "inicio": 4.458,
   "fin": 4.792,
   "dur": 0.334,
   "imagen": "hilo rojo horizontal a media altura (y≈0.49) atraviesa: tres pájaros posados en el hilo",
   "camara": "quieta o empuje lento (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista instrumental emotiva (piano/cuerdas) ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de línea"
  },
  {
   "n": 30,
   "inicio": 4.792,
   "fin": 4.958,
   "dur": 0.166,
   "imagen": "hilo rojo horizontal a media altura (y≈0.49) atraviesa: bosque oscuro con gotas",
   "camara": "quieta o empuje lento (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista instrumental emotiva (piano/cuerdas) ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de línea"
  },
  {
   "n": 31,
   "inicio": 4.958,
   "fin": 5.083,
   "dur": 0.125,
   "imagen": "hilo rojo horizontal a media altura (y≈0.49) atraviesa: arena mojada",
   "camara": "quieta o empuje lento (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista instrumental emotiva (piano/cuerdas) ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de línea"
  },
  {
   "n": 32,
   "inicio": 5.083,
   "fin": 5.208,
   "dur": 0.125,
   "imagen": "hilo rojo horizontal a media altura (y≈0.49) atraviesa: arena",
   "camara": "quieta o empuje lento (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista instrumental emotiva (piano/cuerdas) ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de línea"
  },
  {
   "n": 33,
   "inicio": 5.208,
   "fin": 5.375,
   "dur": 0.167,
   "imagen": "hilo rojo horizontal a media altura (y≈0.49) atraviesa: máquina de escribir",
   "camara": "quieta o empuje lento (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista instrumental emotiva (piano/cuerdas) ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de línea"
  },
  {
   "n": 34,
   "inicio": 5.375,
   "fin": 5.542,
   "dur": 0.167,
   "imagen": "hilo rojo horizontal a media altura (y≈0.49) atraviesa: cara de perro",
   "camara": "quieta o empuje lento (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista instrumental emotiva (piano/cuerdas) ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de línea"
  },
  {
   "n": 35,
   "inicio": 5.542,
   "fin": 5.667,
   "dur": 0.125,
   "imagen": "hilo rojo horizontal a media altura (y≈0.49) atraviesa: fondo marino",
   "camara": "quieta o empuje lento (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista instrumental emotiva (piano/cuerdas) ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de línea"
  },
  {
   "n": 36,
   "inicio": 5.667,
   "fin": 5.833,
   "dur": 0.166,
   "imagen": "hilo rojo horizontal a media altura (y≈0.49) atraviesa: duna",
   "camara": "quieta o empuje lento (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista instrumental emotiva (piano/cuerdas) ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de línea"
  },
  {
   "n": 37,
   "inicio": 5.833,
   "fin": 6.0,
   "dur": 0.167,
   "imagen": "hilo rojo horizontal a media altura (y≈0.49) atraviesa: duna",
   "camara": "quieta o empuje lento (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista instrumental emotiva (piano/cuerdas) ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de línea"
  },
  {
   "n": 38,
   "inicio": 6.0,
   "fin": 6.167,
   "dur": 0.167,
   "imagen": "hilo rojo horizontal a media altura (y≈0.49) atraviesa: pies de bailarina en punta",
   "camara": "quieta o empuje lento (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista instrumental emotiva (piano/cuerdas) ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de línea"
  },
  {
   "n": 39,
   "inicio": 6.167,
   "fin": 6.333,
   "dur": 0.166,
   "imagen": "hilo rojo horizontal a media altura (y≈0.49) atraviesa: carámbanos",
   "camara": "quieta o empuje lento (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista instrumental emotiva (piano/cuerdas) ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de línea"
  },
  {
   "n": 40,
   "inicio": 6.333,
   "fin": 6.458,
   "dur": 0.125,
   "imagen": "hilo rojo horizontal a media altura (y≈0.49) atraviesa: panal",
   "camara": "quieta o empuje lento (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista instrumental emotiva (piano/cuerdas) ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de línea"
  },
  {
   "n": 41,
   "inicio": 6.458,
   "fin": 6.667,
   "dur": 0.209,
   "imagen": "hilo rojo horizontal a media altura (y≈0.49) atraviesa: cielo con nubes",
   "camara": "quieta o empuje lento (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista instrumental emotiva (piano/cuerdas) ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de línea"
  },
  {
   "n": 42,
   "inicio": 6.667,
   "fin": 6.792,
   "dur": 0.125,
   "imagen": "hilo rojo horizontal a media altura (y≈0.49) atraviesa: luna llena",
   "camara": "quieta o empuje lento (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista instrumental emotiva (piano/cuerdas) ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de línea"
  },
  {
   "n": 43,
   "inicio": 6.792,
   "fin": 6.958,
   "dur": 0.166,
   "imagen": "hilo rojo horizontal a media altura (y≈0.49) atraviesa: ciudad en niebla",
   "camara": "quieta o empuje lento (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista instrumental emotiva (piano/cuerdas) ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de línea"
  },
  {
   "n": 44,
   "inicio": 6.958,
   "fin": 7.083,
   "dur": 0.125,
   "imagen": "hilo rojo horizontal a media altura (y≈0.49) atraviesa: café y croissant cenital",
   "camara": "quieta o empuje lento (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista instrumental emotiva (piano/cuerdas) ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de línea"
  },
  {
   "n": 45,
   "inicio": 7.083,
   "fin": 7.25,
   "dur": 0.167,
   "imagen": "hilo rojo horizontal a media altura (y≈0.49) atraviesa: bosque nevado",
   "camara": "quieta o empuje lento (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista instrumental emotiva (piano/cuerdas) ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de línea"
  },
  {
   "n": 46,
   "inicio": 7.25,
   "fin": 7.417,
   "dur": 0.167,
   "imagen": "hilo rojo horizontal a media altura (y≈0.49) atraviesa: caracol en hoja",
   "camara": "quieta o empuje lento (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista instrumental emotiva (piano/cuerdas) ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de línea"
  },
  {
   "n": 47,
   "inicio": 7.417,
   "fin": 7.542,
   "dur": 0.125,
   "imagen": "hilo rojo horizontal a media altura (y≈0.49) atraviesa: hojas amarillas",
   "camara": "quieta o empuje lento (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista instrumental emotiva (piano/cuerdas) ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de línea"
  },
  {
   "n": 48,
   "inicio": 7.542,
   "fin": 7.667,
   "dur": 0.125,
   "imagen": "hilo rojo horizontal a media altura (y≈0.49) atraviesa: faro de noche",
   "camara": "quieta o empuje lento (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista instrumental emotiva (piano/cuerdas) ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de línea"
  },
  {
   "n": 49,
   "inicio": 7.667,
   "fin": 7.833,
   "dur": 0.166,
   "imagen": "hilo rojo horizontal a media altura (y≈0.49) atraviesa: pradera",
   "camara": "quieta o empuje lento (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista instrumental emotiva (piano/cuerdas) ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de línea"
  },
  {
   "n": 50,
   "inicio": 7.833,
   "fin": 8.0,
   "dur": 0.167,
   "imagen": "hilo rojo horizontal a media altura (y≈0.49) atraviesa: pradera",
   "camara": "quieta o empuje lento (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista instrumental emotiva (piano/cuerdas) ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de línea"
  },
  {
   "n": 51,
   "inicio": 8.0,
   "fin": 8.167,
   "dur": 0.167,
   "imagen": "hilo rojo horizontal a media altura (y≈0.49) atraviesa: pradera nocturna",
   "camara": "quieta o empuje lento (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista instrumental emotiva (piano/cuerdas) ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de línea"
  },
  {
   "n": 52,
   "inicio": 8.167,
   "fin": 8.292,
   "dur": 0.125,
   "imagen": "hilo rojo horizontal a media altura (y≈0.49) atraviesa: libro abierto",
   "camara": "quieta o empuje lento (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista instrumental emotiva (piano/cuerdas) ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de línea"
  },
  {
   "n": 53,
   "inicio": 8.292,
   "fin": 8.458,
   "dur": 0.166,
   "imagen": "hilo rojo horizontal a media altura (y≈0.49) atraviesa: vagón de metro",
   "camara": "quieta o empuje lento (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista instrumental emotiva (piano/cuerdas) ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de línea"
  },
  {
   "n": 54,
   "inicio": 8.458,
   "fin": 8.667,
   "dur": 0.209,
   "imagen": "hilo rojo horizontal a media altura (y≈0.49) atraviesa: vagón de metro",
   "camara": "quieta o empuje lento (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista instrumental emotiva (piano/cuerdas) ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de línea"
  },
  {
   "n": 55,
   "inicio": 8.667,
   "fin": 8.792,
   "dur": 0.125,
   "imagen": "hilo rojo horizontal a media altura (y≈0.49) atraviesa: horizonte con niebla rosa",
   "camara": "quieta o empuje lento (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista instrumental emotiva (piano/cuerdas) ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de línea"
  },
  {
   "n": 56,
   "inicio": 8.792,
   "fin": 8.958,
   "dur": 0.166,
   "imagen": "hilo rojo horizontal a media altura (y≈0.49) atraviesa: edificios",
   "camara": "quieta o empuje lento (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista instrumental emotiva (piano/cuerdas) ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de línea"
  },
  {
   "n": 57,
   "inicio": 8.958,
   "fin": 9.042,
   "dur": 0.084,
   "imagen": "hilo rojo horizontal a media altura (y≈0.49) atraviesa: campo de girasoles",
   "camara": "quieta o empuje lento (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista instrumental emotiva (piano/cuerdas) ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de línea"
  },
  {
   "n": 58,
   "inicio": 9.042,
   "fin": 9.25,
   "dur": 0.208,
   "imagen": "hilo rojo horizontal a media altura (y≈0.49) atraviesa: planeta y luna desde el espacio",
   "camara": "quieta o empuje lento (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista instrumental emotiva (piano/cuerdas) ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de línea"
  },
  {
   "n": 59,
   "inicio": 9.25,
   "fin": 9.542,
   "dur": 0.292,
   "imagen": "hilo rojo horizontal a media altura (y≈0.49) atraviesa: calcetines colgados del hilo",
   "camara": "quieta o empuje lento (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista instrumental emotiva (piano/cuerdas) ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de línea"
  },
  {
   "n": 60,
   "inicio": 9.542,
   "fin": 9.667,
   "dur": 0.125,
   "imagen": "hilo rojo horizontal a media altura (y≈0.49) atraviesa: río sinuoso aéreo",
   "camara": "quieta o empuje lento (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista instrumental emotiva (piano/cuerdas) ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de línea"
  },
  {
   "n": 61,
   "inicio": 9.667,
   "fin": 9.833,
   "dur": 0.166,
   "imagen": "hilo rojo horizontal a media altura (y≈0.49) atraviesa: hoja vista de cerca",
   "camara": "quieta o empuje lento (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista instrumental emotiva (piano/cuerdas) ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de línea"
  },
  {
   "n": 62,
   "inicio": 9.833,
   "fin": 10.0,
   "dur": 0.167,
   "imagen": "hilo rojo horizontal a media altura (y≈0.49) atraviesa: cascada",
   "camara": "quieta o empuje lento (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista instrumental emotiva (piano/cuerdas) ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de línea"
  },
  {
   "n": 63,
   "inicio": 10.0,
   "fin": 10.167,
   "dur": 0.167,
   "imagen": "hilo rojo horizontal a media altura (y≈0.49) atraviesa: hormigas sobre hoja",
   "camara": "quieta o empuje lento (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista instrumental emotiva (piano/cuerdas) ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de línea"
  },
  {
   "n": 64,
   "inicio": 10.167,
   "fin": 10.292,
   "dur": 0.125,
   "imagen": "hilo rojo horizontal a media altura (y≈0.49) atraviesa: hormigas sobre hoja",
   "camara": "quieta o empuje lento (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista instrumental emotiva (piano/cuerdas) ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de línea"
  },
  {
   "n": 65,
   "inicio": 10.292,
   "fin": 10.625,
   "dur": 0.333,
   "imagen": "hilo rojo horizontal a media altura (y≈0.49) atraviesa: aurora",
   "camara": "quieta o empuje lento (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista instrumental emotiva (piano/cuerdas) ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de línea"
  },
  {
   "n": 66,
   "inicio": 10.625,
   "fin": 10.792,
   "dur": 0.167,
   "imagen": "hilo rojo horizontal a media altura (y≈0.49) atraviesa: arco de piedra en niebla",
   "camara": "quieta o empuje lento (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista instrumental emotiva (piano/cuerdas) ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de línea"
  },
  {
   "n": 67,
   "inicio": 10.792,
   "fin": 10.958,
   "dur": 0.166,
   "imagen": "hilo rojo horizontal a media altura (y≈0.49) atraviesa: puente de piedra",
   "camara": "quieta o empuje lento (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista instrumental emotiva (piano/cuerdas) ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de línea"
  },
  {
   "n": 68,
   "inicio": 10.958,
   "fin": 11.042,
   "dur": 0.084,
   "imagen": "hilo rojo horizontal a media altura (y≈0.49) atraviesa: campo al atardecer",
   "camara": "quieta o empuje lento (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista instrumental emotiva (piano/cuerdas) ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de línea"
  },
  {
   "n": 69,
   "inicio": 11.042,
   "fin": 11.25,
   "dur": 0.208,
   "imagen": "hilo rojo horizontal a media altura (y≈0.49) atraviesa: cruce peatonal cenital con paraguas",
   "camara": "quieta o empuje lento (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista instrumental emotiva (piano/cuerdas) ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de línea"
  },
  {
   "n": 70,
   "inicio": 11.25,
   "fin": 11.375,
   "dur": 0.125,
   "imagen": "hilo rojo horizontal a media altura (y≈0.49) atraviesa: telar",
   "camara": "quieta o empuje lento (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista instrumental emotiva (piano/cuerdas) ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de línea"
  },
  {
   "n": 71,
   "inicio": 11.375,
   "fin": 11.542,
   "dur": 0.167,
   "imagen": "hilo rojo horizontal a media altura (y≈0.49) atraviesa: teclas de piano",
   "camara": "quieta o empuje lento (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista instrumental emotiva (piano/cuerdas) ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de línea"
  },
  {
   "n": 72,
   "inicio": 11.542,
   "fin": 11.667,
   "dur": 0.125,
   "imagen": "dos manos de distinto tono de piel unidas por el hilo; el hilo se anuda entre las muñecas",
   "camara": "quieta o empuje lento (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista instrumental emotiva (piano/cuerdas) ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de línea"
  },
  {
   "n": 73,
   "inicio": 11.667,
   "fin": 11.833,
   "dur": 0.166,
   "imagen": "manos unidas por el hilo; el hilo se anuda entre las muñecas",
   "camara": "quieta o empuje lento (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista instrumental emotiva (piano/cuerdas) ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de línea"
  },
  {
   "n": 74,
   "inicio": 11.833,
   "fin": 12.042,
   "dur": 0.209,
   "imagen": "manos unidas (final); el hilo se anuda entre las muñecas",
   "camara": "quieta o empuje lento (imágenes generadas con IA)",
   "texto_en_pantalla": null,
   "audio": "pista instrumental emotiva (piano/cuerdas) ~87 bpm, sin voz",
   "transicion_entrada": "corte duro con match de línea"
  }
 ]
}
```
