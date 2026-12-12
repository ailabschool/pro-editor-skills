# F1-imagen-quieta-frase · DfttkUqhw3-
- Enlace: https://www.instagram.com/reel/DfttkUqhw3-/
- Nota del encargo: paisaje costero con subtitulos, guion de gratitud
- Duración: None s · Vistas: None · Likes: 965620

## Diagnóstico


- Duración: 26.9 s · 1440x1080 a 24.0 fps · formato: banda horizontal 16:9 (entre barras en 9:16)
- Planos: 13 · duración media 2.07 s (cortes por detección de escena + revisión visual)
- Nota: el encargo describe «paisaje costero con subtítulos, guion de gratitud». Lo descargado es una entrevista de pódcast + paisajes costeros con subtítulos; el discurso es «vive ahora». La pieza de gratitud pura es `DIkNv1fx-Bl`.
- Gancho 0–3 s: cara reconocible + subtítulo «we all have two lives» (paradoja que obliga a esperar la segunda mitad).
- Desarrollo: la segunda mitad llega a los 7 s y la voz pasa a paisajes de gente de espaldas; remate: vive con pasión, valor y bondad; fundido a negro.
- Texto: sans minúsculas ≈1.5 % de alto, blanco en caja negra translúcida, abajo centro, sincronizado frase a frase.
- Imagen: 16:9, cálido, negros levantados, grano; planos fijos de 1.5–4.8 s; figuras de espaldas.
- Sonido: voz de la entrevista al frente; música que crece hacia el final.
- Por qué funciona: frase-paradoja + autoridad; se manda a quien «está esperando el momento».
- Copiable: estructura pódcast→b-roll, caja translúcida, figuras de espaldas. No copiable: la entrevista y su voz.
- Sub-variante: **banda horizontal + voz de entrevista + subtítulos** (preset `podcast-broll`).

## Técnicas

```json
{
 "video": "DfttkUqhw3-",
 "familia": "F1-imagen-quieta-frase",
 "techniques": [
  {
   "nombre": "pódcast → b-roll",
   "categoria": "estructura",
   "t_inicio": 0,
   "t_fin": 25.83,
   "descripcion": "7 s de entrevista con la idea central; luego la misma voz sigue sobre paisajes cinematográficos de espaldas.",
   "como_replicar": "Clip hablado 5–8 s con 1 contraplano; corte a b-roll en la pausa; la voz continúa 15–20 s.",
   "copiable": true
  },
  {
   "nombre": "subtítulo en caja translúcida",
   "categoria": "texto",
   "t_inicio": 0,
   "t_fin": 25.83,
   "descripcion": "Subtítulos pequeños en minúsculas, blancos, sobre caja negra translúcida, abajo al centro.",
   "como_replicar": "Sans 26–30 px, blanco, caja #000 al 45 % con padding 8/14 px, y≈85 % de la banda; frase de 2–5 palabras por vez.",
   "copiable": true
  },
  {
   "nombre": "figuras de espaldas",
   "categoria": "imagen",
   "t_inicio": 7.42,
   "t_fin": 25.83,
   "descripcion": "Siempre gente de espaldas o en silueta: el espectador se pone en su lugar.",
   "como_replicar": "Encuadres por detrás del sujeto, horizonte en el tercio superior, luz dorada.",
   "copiable": true
  },
  {
   "nombre": "look película cálida",
   "categoria": "color",
   "t_inicio": 0,
   "t_fin": 25.83,
   "descripcion": "Negros levantados, tonos crema, grano, saturación baja.",
   "como_replicar": "Lift de negros +6 %, curva suave, saturación −15 %, tinte cálido, grano σ 0.04.",
   "copiable": true
  },
  {
   "nombre": "voz de entrevista con derechos",
   "categoria": "sonido",
   "t_inicio": 0,
   "t_fin": 25.83,
   "descripcion": "La voz es de una entrevista pública con un actor conocido.",
   "como_replicar": "Usar voz propia o con licencia.",
   "copiable": false
  }
 ]
}
```

## EDL

```json
{
 "video": "DfttkUqhw3-",
 "duracion_s": 26.92,
 "resolucion": "1440x1080",
 "fps": 24.0,
 "formato": "banda horizontal 16:9 (entre barras en 9:16)",
 "planos": [
  {
   "n": 1,
   "inicio": 0.0,
   "fin": 2.12,
   "dur": 2.12,
   "imagen": "entrevista de pódcast: invitado hablando",
   "camara": "quieta",
   "texto_en_pantalla": "[subtítulos de la entrevista: tenemos dos vidas; vive ahora; con pasión, valor y bondad]",
   "audio": "voz de la entrevista (terceros) + piano/cuerdas suaves que crecen",
   "transicion_entrada": "inicio en el cuadro 0"
  },
  {
   "n": 2,
   "inicio": 2.12,
   "fin": 3.0,
   "dur": 0.88,
   "imagen": "contraplano del conductor",
   "camara": "quieta",
   "texto_en_pantalla": "[subtítulos de la entrevista: tenemos dos vidas; vive ahora; con pasión, valor y bondad]",
   "audio": "voz de la entrevista (terceros) + piano/cuerdas suaves que crecen",
   "transicion_entrada": "corte"
  },
  {
   "n": 3,
   "inicio": 3.0,
   "fin": 7.42,
   "dur": 4.42,
   "imagen": "invitado hablando",
   "camara": "quieta",
   "texto_en_pantalla": "[subtítulos de la entrevista: tenemos dos vidas; vive ahora; con pasión, valor y bondad]",
   "audio": "voz de la entrevista (terceros) + piano/cuerdas suaves que crecen",
   "transicion_entrada": "corte"
  },
  {
   "n": 4,
   "inicio": 7.42,
   "fin": 8.33,
   "dur": 0.91,
   "imagen": "persona sentada en pasto dorado de espaldas",
   "camara": "quieta",
   "texto_en_pantalla": "[subtítulos de la entrevista: tenemos dos vidas; vive ahora; con pasión, valor y bondad]",
   "audio": "voz de la entrevista (terceros) + piano/cuerdas suaves que crecen",
   "transicion_entrada": "corte"
  },
  {
   "n": 5,
   "inicio": 8.33,
   "fin": 10.12,
   "dur": 1.79,
   "imagen": "persona sentada en pasto dorado de espaldas",
   "camara": "quieta",
   "texto_en_pantalla": "[subtítulos de la entrevista: tenemos dos vidas; vive ahora; con pasión, valor y bondad]",
   "audio": "voz de la entrevista (terceros) + piano/cuerdas suaves que crecen",
   "transicion_entrada": "corte"
  },
  {
   "n": 6,
   "inicio": 10.12,
   "fin": 11.62,
   "dur": 1.5,
   "imagen": "dos amigos de espaldas frente a costa",
   "camara": "quieta",
   "texto_en_pantalla": "[subtítulos de la entrevista: tenemos dos vidas; vive ahora; con pasión, valor y bondad]",
   "audio": "voz de la entrevista (terceros) + piano/cuerdas suaves que crecen",
   "transicion_entrada": "corte"
  },
  {
   "n": 7,
   "inicio": 11.62,
   "fin": 13.12,
   "dur": 1.5,
   "imagen": "dos amigos de espaldas frente a costa",
   "camara": "quieta",
   "texto_en_pantalla": "[subtítulos de la entrevista: tenemos dos vidas; vive ahora; con pasión, valor y bondad]",
   "audio": "voz de la entrevista (terceros) + piano/cuerdas suaves que crecen",
   "transicion_entrada": "corte"
  },
  {
   "n": 8,
   "inicio": 13.12,
   "fin": 14.83,
   "dur": 1.71,
   "imagen": "costa con playa y rocas",
   "camara": "quieta",
   "texto_en_pantalla": "[subtítulos de la entrevista: tenemos dos vidas; vive ahora; con pasión, valor y bondad]",
   "audio": "voz de la entrevista (terceros) + piano/cuerdas suaves que crecen",
   "transicion_entrada": "corte"
  },
  {
   "n": 9,
   "inicio": 14.83,
   "fin": 16.62,
   "dur": 1.79,
   "imagen": "pasto y rocas en la playa al atardecer",
   "camara": "quieta",
   "texto_en_pantalla": "[subtítulos de la entrevista: tenemos dos vidas; vive ahora; con pasión, valor y bondad]",
   "audio": "voz de la entrevista (terceros) + piano/cuerdas suaves que crecen",
   "transicion_entrada": "corte"
  },
  {
   "n": 10,
   "inicio": 16.62,
   "fin": 18.42,
   "dur": 1.8,
   "imagen": "flores rojas y montaña nevada",
   "camara": "quieta",
   "texto_en_pantalla": "[subtítulos de la entrevista: tenemos dos vidas; vive ahora; con pasión, valor y bondad]",
   "audio": "voz de la entrevista (terceros) + piano/cuerdas suaves que crecen",
   "transicion_entrada": "corte"
  },
  {
   "n": 11,
   "inicio": 18.42,
   "fin": 21.0,
   "dur": 2.58,
   "imagen": "persona de espaldas frente a montañas; selfie al anochecer",
   "camara": "handheld",
   "texto_en_pantalla": "[subtítulos de la entrevista: tenemos dos vidas; vive ahora; con pasión, valor y bondad]",
   "audio": "voz de la entrevista (terceros) + piano/cuerdas suaves que crecen",
   "transicion_entrada": "corte"
  },
  {
   "n": 12,
   "inicio": 21.0,
   "fin": 25.83,
   "dur": 4.83,
   "imagen": "persona en silueta frente a montaña dorada",
   "camara": "quieta",
   "texto_en_pantalla": "[subtítulos de la entrevista: tenemos dos vidas; vive ahora; con pasión, valor y bondad]",
   "audio": "voz de la entrevista (terceros) + piano/cuerdas suaves que crecen",
   "transicion_entrada": "corte"
  },
  {
   "n": 13,
   "inicio": 25.83,
   "fin": 26.92,
   "dur": 1.09,
   "imagen": "fundido a negro",
   "camara": "—",
   "texto_en_pantalla": null,
   "audio": "cola",
   "transicion_entrada": "corte"
  }
 ]
}
```
