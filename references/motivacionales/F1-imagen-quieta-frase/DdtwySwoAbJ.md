# F1-imagen-quieta-frase · DdtwySwoAbJ
- Enlace: https://www.instagram.com/reel/DdtwySwoAbJ/
- Nota del encargo: corteza con luz dorada, grano
- Duración: None s · Vistas: None · Likes: 116373

## Diagnóstico


- Duración: 18.0 s · 1440x1080 a 24.0 fps · formato: banda horizontal 4:3 (entre barras en 9:16)
- Planos: 21 · duración media 0.86 s (cortes por detección de escena + revisión visual)
- Gancho 0–3 s: «aprendí un término nuevo» (curiosidad) en el cuadro 0; a los 2 s llega la palabra y su significado.
- Desarrollo: catálogo de la misma luz en ~15 superficies; remate en el musgo verde (único plano saturado). Reengancha con el título (2 s) y con cada oleada musical.
- Texto: sans blanca; línea inicial ≈2 % de alto; título negrita ≈4 % con escritura original y traducción en cursiva ≈1.5 %; centrado; aparece por corte, se va a los 5 s.
- Imagen: planos fijos, luz dura de tarde, grade cálido cinematográfico, grano fino.
- Sonido: ambiental en oleadas; cortes alineados a los crecimientos.
- Por qué funciona: enseña una palabra que nombra algo que todos han visto → se comparte («¡esto es lo que te decía!»).
- Copiable: estructura palabra-definición + catálogo visual. No copiable: tomas y música.
- Sub-variante: **banda horizontal + definición** (preset `palabra-definicion`).

## Técnicas

```json
{
 "video": "DdtwySwoAbJ",
 "familia": "F1-imagen-quieta-frase",
 "techniques": [
  {
   "nombre": "aprendí una palabra nueva",
   "categoria": "estructura",
   "t_inicio": 0,
   "t_fin": 5.0,
   "descripcion": "Abre con una confesión de curiosidad y luego un título-definición: palabra + escritura original + traducción.",
   "como_replicar": "Plano 1–2: línea pequeña (≈2 % alto); planos 3–5: palabra en negrita (≈4 %), debajo escritura original y traducción en cursiva pequeña. Total 5 s; luego sin texto.",
   "copiable": true
  },
  {
   "nombre": "catálogo de superficies",
   "categoria": "ritmo",
   "t_inicio": 5.0,
   "t_fin": 18.0,
   "descripcion": "Tras el título, ~15 planos de 0.4–1.9 s de la misma luz moteada sobre superficies distintas (autos, muros, adoquines).",
   "como_replicar": "Un plano por superficie; duraciones irregulares 0.4–2 s; cortes en los picos de la música.",
   "copiable": true
  },
  {
   "nombre": "grade cine cálido",
   "categoria": "color",
   "t_inicio": 0,
   "t_fin": 18.0,
   "descripcion": "Teal-naranja suave, contraste medio, negros densos, grano fino.",
   "como_replicar": "Curva S suave, sombras hacia #1E3A40, altas hacia #FFD9A0, saturación −10 %, grano fino σ 0.03.",
   "copiable": true
  }
 ]
}
```

## EDL

```json
{
 "video": "DdtwySwoAbJ",
 "duracion_s": 18.0,
 "resolucion": "1440x1080",
 "fps": 24.0,
 "formato": "banda horizontal 4:3 (entre barras en 9:16)",
 "planos": [
  {
   "n": 1,
   "inicio": 0.0,
   "fin": 1.0,
   "dur": 1.0,
   "imagen": "puerta de coche azul con sombras de hojas",
   "camara": "quieta",
   "texto_en_pantalla": "I've learned a new term this week",
   "audio": "música ambiental que crece y baja en oleadas (RMS de −54 a −12 dB), sin voz",
   "transicion_entrada": "inicio en el cuadro 0"
  },
  {
   "n": 2,
   "inicio": 1.0,
   "fin": 1.46,
   "dur": 0.46,
   "imagen": "pared y puerta con manijas, luz moteada",
   "camara": "quieta",
   "texto_en_pantalla": "I've learned a new term this week",
   "audio": "música ambiental que crece y baja en oleadas (RMS de −54 a −12 dB), sin voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 3,
   "inicio": 1.46,
   "fin": 1.83,
   "dur": 0.37,
   "imagen": "pared y puerta con manijas, luz moteada",
   "camara": "quieta",
   "texto_en_pantalla": "I've learned a new term this week",
   "audio": "música ambiental que crece y baja en oleadas (RMS de −54 a −12 dB), sin voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 4,
   "inicio": 1.83,
   "fin": 3.21,
   "dur": 1.38,
   "imagen": "muro con sombras de hojas",
   "camara": "quieta",
   "texto_en_pantalla": "[título: la palabra japonesa + kanji + su traducción entre comillas]",
   "audio": "música ambiental que crece y baja en oleadas (RMS de −54 a −12 dB), sin voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 5,
   "inicio": 3.21,
   "fin": 4.58,
   "dur": 1.37,
   "imagen": "roca con luz dorada",
   "camara": "quieta",
   "texto_en_pantalla": "[título: la palabra japonesa + kanji + su traducción entre comillas]",
   "audio": "música ambiental que crece y baja en oleadas (RMS de −54 a −12 dB), sin voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 6,
   "inicio": 4.58,
   "fin": 5.04,
   "dur": 0.46,
   "imagen": "cajuela de coche clásico",
   "camara": "quieta",
   "texto_en_pantalla": "[título: la palabra japonesa + kanji + su traducción entre comillas]",
   "audio": "música ambiental que crece y baja en oleadas (RMS de −54 a −12 dB), sin voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 7,
   "inicio": 5.04,
   "fin": 6.92,
   "dur": 1.88,
   "imagen": "esquina de edificio con luz rasante",
   "camara": "quieta",
   "texto_en_pantalla": null,
   "audio": "música ambiental que crece y baja en oleadas (RMS de −54 a −12 dB), sin voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 8,
   "inicio": 6.92,
   "fin": 8.08,
   "dur": 1.16,
   "imagen": "muro blanco con sombra",
   "camara": "quieta",
   "texto_en_pantalla": null,
   "audio": "música ambiental que crece y baja en oleadas (RMS de −54 a −12 dB), sin voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 9,
   "inicio": 8.08,
   "fin": 8.62,
   "dur": 0.54,
   "imagen": "señal roja y blanca",
   "camara": "quieta",
   "texto_en_pantalla": null,
   "audio": "música ambiental que crece y baja en oleadas (RMS de −54 a −12 dB), sin voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 10,
   "inicio": 8.62,
   "fin": 9.08,
   "dur": 0.46,
   "imagen": "muro amarillo con ventana",
   "camara": "quieta",
   "texto_en_pantalla": null,
   "audio": "música ambiental que crece y baja en oleadas (RMS de −54 a −12 dB), sin voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 11,
   "inicio": 9.08,
   "fin": 9.46,
   "dur": 0.38,
   "imagen": "cofre blanco con sombras",
   "camara": "quieta",
   "texto_en_pantalla": null,
   "audio": "música ambiental que crece y baja en oleadas (RMS de −54 a −12 dB), sin voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 12,
   "inicio": 9.46,
   "fin": 10.0,
   "dur": 0.54,
   "imagen": "portón blanco entre hiedra",
   "camara": "quieta",
   "texto_en_pantalla": null,
   "audio": "música ambiental que crece y baja en oleadas (RMS de −54 a −12 dB), sin voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 13,
   "inicio": 10.0,
   "fin": 10.54,
   "dur": 0.54,
   "imagen": "cofre rojo de auto deportivo con sombras",
   "camara": "quieta",
   "texto_en_pantalla": null,
   "audio": "música ambiental que crece y baja en oleadas (RMS de −54 a −12 dB), sin voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 14,
   "inicio": 10.54,
   "fin": 11.92,
   "dur": 1.38,
   "imagen": "ventana con persiana y azulejo",
   "camara": "quieta",
   "texto_en_pantalla": null,
   "audio": "música ambiental que crece y baja en oleadas (RMS de −54 a −12 dB), sin voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 15,
   "inicio": 11.92,
   "fin": 13.17,
   "dur": 1.25,
   "imagen": "banqueta con sombra de árbol",
   "camara": "quieta",
   "texto_en_pantalla": null,
   "audio": "música ambiental que crece y baja en oleadas (RMS de −54 a −12 dB), sin voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 16,
   "inicio": 13.17,
   "fin": 14.5,
   "dur": 1.33,
   "imagen": "adoquines con luz moteada",
   "camara": "quieta",
   "texto_en_pantalla": null,
   "audio": "música ambiental que crece y baja en oleadas (RMS de −54 a −12 dB), sin voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 17,
   "inicio": 14.5,
   "fin": 15.21,
   "dur": 0.71,
   "imagen": "fachada blanca con sombras",
   "camara": "quieta",
   "texto_en_pantalla": null,
   "audio": "música ambiental que crece y baja en oleadas (RMS de −54 a −12 dB), sin voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 18,
   "inicio": 15.21,
   "fin": 15.62,
   "dur": 0.41,
   "imagen": "corteza con luz",
   "camara": "quieta",
   "texto_en_pantalla": null,
   "audio": "música ambiental que crece y baja en oleadas (RMS de −54 a −12 dB), sin voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 19,
   "inicio": 15.62,
   "fin": 16.0,
   "dur": 0.38,
   "imagen": "muro con sombra de rama",
   "camara": "quieta",
   "texto_en_pantalla": null,
   "audio": "música ambiental que crece y baja en oleadas (RMS de −54 a −12 dB), sin voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 20,
   "inicio": 16.0,
   "fin": 16.46,
   "dur": 0.46,
   "imagen": "puerta de coche con sombras",
   "camara": "quieta",
   "texto_en_pantalla": null,
   "audio": "música ambiental que crece y baja en oleadas (RMS de −54 a −12 dB), sin voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 21,
   "inicio": 16.46,
   "fin": 18.0,
   "dur": 1.54,
   "imagen": "musgo verde con ramas caídas y luz",
   "camara": "quieta",
   "texto_en_pantalla": null,
   "audio": "música ambiental que crece y baja en oleadas (RMS de −54 a −12 dB), sin voz",
   "transicion_entrada": "corte"
  }
 ]
}
```
