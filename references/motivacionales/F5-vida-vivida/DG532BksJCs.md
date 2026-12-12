# F5-vida-vivida · DG532BksJCs
- Enlace: https://www.instagram.com/reel/DG532BksJCs/
- Nota del encargo: recap en primera persona
- Duración: None s · Vistas: None · Likes: 220421

## Diagnóstico


- Enlace: https://www.instagram.com/reel/DG532BksJCs/ · nota del encargo: recap en primera persona
- Duración 44.0 s · 1080x1920 · 30 fps · formato: collage (formatos mezclados sobre negro)
- Planos: 24 · duración media 1.83 s · mediana 1.28 s · tempo detectado ~134 bpm

## Estructura
- **Gancho 0-3 s:** La voz plantea un deseo universal ('¿y si pudieras ver una película de tu vida?') sobre una imagen de pantalla de TV.
- **Desarrollo:** Recap personal de momentos altos y bajos; cada clip conserva su formato original flotando sobre negro (collage de formatos).
- **Remate / cierre:** Conclusion humana: 'sobrevivimos y lo hicimos', cierre de espaldas caminando hacia la luz.

## Texto
Sin texto en pantalla (el pie de foto explica).

## Imagen
Material crudo de celular y pantallas grabadas; tamaños distintos centrados sobre negro; sin corrección unificada.

## Sonido
Voz propia improvisada, íntima; música suave debajo. Cortes sin rejilla. Cortes vs golpes (medición propia): 35 % a <=80 ms de un golpe (azar 38 %); 83 % si se cuenta medio golpe (azar ~75 %).

## Por qué funciona
Vulnerabilidad de una figura publica; se comparte por identificación ('a todas nos pasa').

## Qué se puede copiar y qué no
Copiable: voz en primera persona sobre material crudo, formatos mezclados sobre negro, cierre de espaldas. No copiar: clips de películas/series.

Archivos: `edl.json` (planos), `techniques.json` (técnicas reutilizables). Análisis de ritmo hecho con `beats.py` de la skill `reel-vida-vivida-montaje`.

## Técnicas

```json
{
 "video": "DG532BksJCs",
 "familia": "F5",
 "techniques": [
  {
   "nombre": "formatos mezclados sobre negro",
   "categoria": "imagen",
   "t_inicio": 0,
   "t_fin": 44,
   "descripcion": "Cada clip se coloca a su tamaño/proporción original sobre negro.",
   "como_replicar": "Escalar al 100 % del ancho sin recortar; fondo #000.",
   "copiable": true
  },
  {
   "nombre": "voz en primera persona improvisada",
   "categoria": "sonido",
   "t_inicio": 0,
   "t_fin": 44,
   "descripcion": "Narracion sin guion rigido, como nota de voz.",
   "como_replicar": "Grabar 2-3 tomas hablando natural; dejar respiraciones; ducking 8 dB.",
   "copiable": true
  },
  {
   "nombre": "cierre de espaldas hacia la luz",
   "categoria": "estructura",
   "t_inicio": 40,
   "t_fin": 44,
   "descripcion": "Ultimo plano: caminando de espaldas al atardecer.",
   "como_replicar": "Plano 3-4 s, sujeto de espaldas, contraluz.",
   "copiable": true
  }
 ]
}
```

## EDL

```json
{
 "video": "DG532BksJCs",
 "duracion_s": 43.96,
 "resolucion": "1080x1920",
 "fps": 30.0,
 "formato": "collage (formatos mezclados sobre negro)",
 "tempo_bpm_detectado": 134.3,
 "nota": "Cortes detectados por diferencia de cuadros (umbral adaptativo) y revisados en hoja de contacto; las descripciones se agrupan por tramo. Algunos 'planos' pueden ser cambios de texto o de encuadre dentro de la misma toma.",
 "planos": [
  {
   "n": 1,
   "inicio": 0.0,
   "fin": 2.267,
   "dur": 2.267,
   "imagen": "pantalla de TV con escena antigua, videos caseros pequeños flotando sobre negro",
   "cámara": "grabado de pantalla / celular",
   "texto_en_pantalla": null,
   "audio": "voz propia en primera persona + piano suave",
   "transicion_entrada": "inicio"
  },
  {
   "n": 2,
   "inicio": 2.267,
   "fin": 5.7,
   "dur": 3.433,
   "imagen": "pantalla de TV con escena antigua, videos caseros pequeños flotando sobre negro",
   "cámara": "grabado de pantalla / celular",
   "texto_en_pantalla": null,
   "audio": "voz propia en primera persona + piano suave",
   "transicion_entrada": "corte"
  },
  {
   "n": 3,
   "inicio": 5.7,
   "fin": 8.367,
   "dur": 2.667,
   "imagen": "pantalla de TV con escena antigua, videos caseros pequeños flotando sobre negro",
   "cámara": "grabado de pantalla / celular",
   "texto_en_pantalla": null,
   "audio": "voz propia en primera persona + piano suave",
   "transicion_entrada": "corte"
  },
  {
   "n": 4,
   "inicio": 8.367,
   "fin": 11.367,
   "dur": 3.0,
   "imagen": "familia en la sala, selfie con amigos, cara pegada a la cámara, monitor de rodaje, escenas de series",
   "cámara": "celular, formatos 16:9 y 4:3 sobre negro",
   "texto_en_pantalla": null,
   "audio": "voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 5,
   "inicio": 11.367,
   "fin": 12.433,
   "dur": 1.066,
   "imagen": "familia en la sala, selfie con amigos, cara pegada a la cámara, monitor de rodaje, escenas de series",
   "cámara": "celular, formatos 16:9 y 4:3 sobre negro",
   "texto_en_pantalla": null,
   "audio": "voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 6,
   "inicio": 12.433,
   "fin": 15.767,
   "dur": 3.334,
   "imagen": "familia en la sala, selfie con amigos, cara pegada a la cámara, monitor de rodaje, escenas de series",
   "cámara": "celular, formatos 16:9 y 4:3 sobre negro",
   "texto_en_pantalla": null,
   "audio": "voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 7,
   "inicio": 15.767,
   "fin": 18.3,
   "dur": 2.533,
   "imagen": "familia en la sala, selfie con amigos, cara pegada a la cámara, monitor de rodaje, escenas de series",
   "cámara": "celular, formatos 16:9 y 4:3 sobre negro",
   "texto_en_pantalla": null,
   "audio": "voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 8,
   "inicio": 18.3,
   "fin": 18.833,
   "dur": 0.533,
   "imagen": "familia en la sala, selfie con amigos, cara pegada a la cámara, monitor de rodaje, escenas de series",
   "cámara": "celular, formatos 16:9 y 4:3 sobre negro",
   "texto_en_pantalla": null,
   "audio": "voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 9,
   "inicio": 18.833,
   "fin": 19.167,
   "dur": 0.334,
   "imagen": "familia en la sala, selfie con amigos, cara pegada a la cámara, monitor de rodaje, escenas de series",
   "cámara": "celular, formatos 16:9 y 4:3 sobre negro",
   "texto_en_pantalla": null,
   "audio": "voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 10,
   "inicio": 19.167,
   "fin": 19.467,
   "dur": 0.3,
   "imagen": "familia en la sala, selfie con amigos, cara pegada a la cámara, monitor de rodaje, escenas de series",
   "cámara": "celular, formatos 16:9 y 4:3 sobre negro",
   "texto_en_pantalla": null,
   "audio": "voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 11,
   "inicio": 19.467,
   "fin": 19.867,
   "dur": 0.4,
   "imagen": "familia en la sala, selfie con amigos, cara pegada a la cámara, monitor de rodaje, escenas de series",
   "cámara": "celular, formatos 16:9 y 4:3 sobre negro",
   "texto_en_pantalla": null,
   "audio": "voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 12,
   "inicio": 19.867,
   "fin": 20.4,
   "dur": 0.533,
   "imagen": "familia en la sala, selfie con amigos, cara pegada a la cámara, monitor de rodaje, escenas de series",
   "cámara": "celular, formatos 16:9 y 4:3 sobre negro",
   "texto_en_pantalla": null,
   "audio": "voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 13,
   "inicio": 20.4,
   "fin": 21.267,
   "dur": 0.867,
   "imagen": "viaje religioso nocturno, hospital (beso a la madre), fiesta, pantalla de cine",
   "cámara": "celular",
   "texto_en_pantalla": null,
   "audio": "voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 14,
   "inicio": 21.267,
   "fin": 21.8,
   "dur": 0.533,
   "imagen": "viaje religioso nocturno, hospital (beso a la madre), fiesta, pantalla de cine",
   "cámara": "celular",
   "texto_en_pantalla": null,
   "audio": "voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 15,
   "inicio": 21.8,
   "fin": 23.633,
   "dur": 1.833,
   "imagen": "viaje religioso nocturno, hospital (beso a la madre), fiesta, pantalla de cine",
   "cámara": "celular",
   "texto_en_pantalla": null,
   "audio": "voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 16,
   "inicio": 23.633,
   "fin": 24.433,
   "dur": 0.8,
   "imagen": "viaje religioso nocturno, hospital (beso a la madre), fiesta, pantalla de cine",
   "cámara": "celular",
   "texto_en_pantalla": null,
   "audio": "voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 17,
   "inicio": 24.433,
   "fin": 25.733,
   "dur": 1.3,
   "imagen": "viaje religioso nocturno, hospital (beso a la madre), fiesta, pantalla de cine",
   "cámara": "celular",
   "texto_en_pantalla": null,
   "audio": "voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 18,
   "inicio": 25.733,
   "fin": 26.8,
   "dur": 1.067,
   "imagen": "viaje religioso nocturno, hospital (beso a la madre), fiesta, pantalla de cine",
   "cámara": "celular",
   "texto_en_pantalla": null,
   "audio": "voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 19,
   "inicio": 26.8,
   "fin": 29.4,
   "dur": 2.6,
   "imagen": "viaje religioso nocturno, hospital (beso a la madre), fiesta, pantalla de cine",
   "cámara": "celular",
   "texto_en_pantalla": null,
   "audio": "voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 20,
   "inicio": 29.4,
   "fin": 30.733,
   "dur": 1.333,
   "imagen": "alfombra roja, boda, grupo celebrando, cierre caminando por calle de piedra al atardecer",
   "cámara": "celular y archivo",
   "texto_en_pantalla": null,
   "audio": "voz cierra con 'sobrevivimos y nos divertimos'",
   "transicion_entrada": "corte"
  },
  {
   "n": 21,
   "inicio": 30.733,
   "fin": 31.767,
   "dur": 1.034,
   "imagen": "alfombra roja, boda, grupo celebrando, cierre caminando por calle de piedra al atardecer",
   "cámara": "celular y archivo",
   "texto_en_pantalla": null,
   "audio": "voz cierra con 'sobrevivimos y nos divertimos'",
   "transicion_entrada": "corte"
  },
  {
   "n": 22,
   "inicio": 31.767,
   "fin": 33.033,
   "dur": 1.266,
   "imagen": "alfombra roja, boda, grupo celebrando, cierre caminando por calle de piedra al atardecer",
   "cámara": "celular y archivo",
   "texto_en_pantalla": null,
   "audio": "voz cierra con 'sobrevivimos y nos divertimos'",
   "transicion_entrada": "corte"
  },
  {
   "n": 23,
   "inicio": 33.033,
   "fin": 36.5,
   "dur": 3.467,
   "imagen": "alfombra roja, boda, grupo celebrando, cierre caminando por calle de piedra al atardecer",
   "cámara": "celular y archivo",
   "texto_en_pantalla": null,
   "audio": "voz cierra con 'sobrevivimos y nos divertimos'",
   "transicion_entrada": "corte"
  },
  {
   "n": 24,
   "inicio": 36.5,
   "fin": 43.957,
   "dur": 7.457,
   "imagen": "alfombra roja, boda, grupo celebrando, cierre caminando por calle de piedra al atardecer",
   "cámara": "celular y archivo",
   "texto_en_pantalla": null,
   "audio": "voz cierra con 'sobrevivimos y nos divertimos'",
   "transicion_entrada": "corte"
  }
 ]
}
```
