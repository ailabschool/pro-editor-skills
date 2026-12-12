# F5-vida-vivida · DYT_3wBIJiM
- Enlace: https://www.instagram.com/reel/DYT_3wBIJiM/
- Nota del encargo: dia intencional
- Duración: None s · Vistas: None · Likes: 115

## Diagnóstico


- Enlace: https://www.instagram.com/reel/DYT_3wBIJiM/ · nota del encargo: día intencional
- Duración 24.5 s · 1080x1920 · 30 fps · formato: 9:16
- Planos: 14 · duración media 1.75 s · mediana 1.70 s · tempo detectado ~129 bpm

## Estructura
- **Gancho 0-3 s:** Invitacion directa 'pasa el día conmigo' sobre una escena tranquila de cama: promete compañía, no espectaculo.
- **Desarrollo:** Bloques horarios con 1-3 planos de 1.3-2.5 s; el producto aparece como objeto de uso, no como anuncio.
- **Remate / cierre:** Cierra en calma (sillon, cobija): el día 'intencional' termina en descanso.

## Texto
Sans blanca pequeña ~1.5 % con sombra suave, centrada en el tercio superior; formato 'hora- actividad'.

## Imagen
Tonos rosados y crema, luz natural difusa, sin grano; planos largos y estables.

## Sonido
Cancion suave con letra; cortes sin rejilla (R=0.19). Cortes vs golpes (medición propia): 23 % a <=80 ms de un golpe (azar 35 %); 62 % si se cuenta medio golpe (azar ~70 %).

## Por qué funciona
Aspiracional pero alcanzable; se guarda como inspiracion de rutina.

## Qué se puede copiar y qué no
Copiable: estructura 'pasa el día conmigo' + bloques horarios + producto en uso. No copiar: canción, marca del producto.

Archivos: `edl.json` (planos), `techniques.json` (técnicas reutilizables). Análisis de ritmo hecho con `beats.py` de la skill `reel-vida-vivida-montaje`.

## Técnicas

```json
{
 "video": "DYT_3wBIJiM",
 "familia": "F5",
 "techniques": [
  {
   "nombre": "invitación pasa el día conmigo",
   "categoria": "estructura",
   "t_inicio": 0,
   "t_fin": 3.5,
   "descripcion": "Frase de compañía en el primer plano.",
   "como_replicar": "Texto <6 palabras en el tercio superior durante 2-3 s.",
   "copiable": true
  },
  {
   "nombre": "producto en uso",
   "categoria": "imagen",
   "t_inicio": 3.5,
   "t_fin": 24.5,
   "descripcion": "El producto aparece en manos o sobre la mesa mientras se usa.",
   "como_replicar": "1 de cada 3 planos incluye el objeto; nunca a cámara con logo dominante.",
   "copiable": true
  },
  {
   "nombre": "planos de respiracion",
   "categoria": "ritmo",
   "t_inicio": 0,
   "t_fin": 24.5,
   "descripcion": "Planos de 1.3-2.5 s, ritmo lento.",
   "como_replicar": "2-4 golpes por plano a 100-130 bpm.",
   "copiable": true
  }
 ]
}
```

## EDL

```json
{
 "video": "DYT_3wBIJiM",
 "duracion_s": 24.5,
 "resolucion": "1080x1920",
 "fps": 30.0,
 "formato": "9:16",
 "tempo_bpm_detectado": 129.4,
 "nota": "Cortes detectados por diferencia de cuadros (umbral adaptativo) y revisados en hoja de contacto; las descripciones se agrupan por tramo. Algunos 'planos' pueden ser cambios de texto o de encuadre dentro de la misma toma.",
 "planos": [
  {
   "n": 1,
   "inicio": 0.0,
   "fin": 3.733,
   "dur": 3.733,
   "imagen": "cama, mujer escribe en su agenda",
   "cámara": "tripie fijo, plano abierto",
   "texto_en_pantalla": "Spend the day with me!",
   "audio": "canción suave con letra",
   "transicion_entrada": "inicio"
  },
  {
   "n": 2,
   "inicio": 3.733,
   "fin": 4.733,
   "dur": 1.0,
   "imagen": "insertos de producto: botella, agenda, mano escribiendo metas del día",
   "cámara": "cenital y detalle",
   "texto_en_pantalla": null,
   "audio": "canción",
   "transicion_entrada": "corte"
  },
  {
   "n": 3,
   "inicio": 4.733,
   "fin": 6.233,
   "dur": 1.5,
   "imagen": "insertos de producto: botella, agenda, mano escribiendo metas del día",
   "cámara": "cenital y detalle",
   "texto_en_pantalla": null,
   "audio": "canción",
   "transicion_entrada": "corte"
  },
  {
   "n": 4,
   "inicio": 6.233,
   "fin": 7.2,
   "dur": 0.967,
   "imagen": "pilates en reformer, selfie en espejo, plancha en casa",
   "cámara": "tripie y espejo",
   "texto_en_pantalla": "(parafraseado) 10:00 pilates",
   "audio": "canción",
   "transicion_entrada": "corte"
  },
  {
   "n": 5,
   "inicio": 7.2,
   "fin": 8.267,
   "dur": 1.067,
   "imagen": "pilates en reformer, selfie en espejo, plancha en casa",
   "cámara": "tripie y espejo",
   "texto_en_pantalla": "(parafraseado) 10:00 pilates",
   "audio": "canción",
   "transicion_entrada": "corte"
  },
  {
   "n": 6,
   "inicio": 8.267,
   "fin": 10.233,
   "dur": 1.966,
   "imagen": "pilates en reformer, selfie en espejo, plancha en casa",
   "cámara": "tripie y espejo",
   "texto_en_pantalla": "(parafraseado) 10:00 pilates",
   "audio": "canción",
   "transicion_entrada": "corte"
  },
  {
   "n": 7,
   "inicio": 10.233,
   "fin": 11.933,
   "dur": 1.7,
   "imagen": "pilates en reformer, selfie en espejo, plancha en casa",
   "cámara": "tripie y espejo",
   "texto_en_pantalla": "(parafraseado) 10:00 pilates",
   "audio": "canción",
   "transicion_entrada": "corte"
  },
  {
   "n": 8,
   "inicio": 11.933,
   "fin": 13.633,
   "dur": 1.7,
   "imagen": "pilates en reformer, selfie en espejo, plancha en casa",
   "cámara": "tripie y espejo",
   "texto_en_pantalla": "(parafraseado) 10:00 pilates",
   "audio": "canción",
   "transicion_entrada": "corte"
  },
  {
   "n": 9,
   "inicio": 13.633,
   "fin": 15.833,
   "dur": 2.2,
   "imagen": "cafetería con tareas; hornear galletas para la semana; temporizador",
   "cámara": "tripie y detalle",
   "texto_en_pantalla": "(parafraseado) café y tareas / 16:00 hornear algo dulce para la semana",
   "audio": "canción",
   "transicion_entrada": "corte"
  },
  {
   "n": 10,
   "inicio": 15.833,
   "fin": 17.2,
   "dur": 1.367,
   "imagen": "cafetería con tareas; hornear galletas para la semana; temporizador",
   "cámara": "tripie y detalle",
   "texto_en_pantalla": "(parafraseado) café y tareas / 16:00 hornear algo dulce para la semana",
   "audio": "canción",
   "transicion_entrada": "corte"
  },
  {
   "n": 11,
   "inicio": 17.2,
   "fin": 19.9,
   "dur": 2.7,
   "imagen": "cafetería con tareas; hornear galletas para la semana; temporizador",
   "cámara": "tripie y detalle",
   "texto_en_pantalla": "(parafraseado) café y tareas / 16:00 hornear algo dulce para la semana",
   "audio": "canción",
   "transicion_entrada": "corte"
  },
  {
   "n": 12,
   "inicio": 19.9,
   "fin": 21.8,
   "dur": 1.9,
   "imagen": "cafetería con tareas; hornear galletas para la semana; temporizador",
   "cámara": "tripie y detalle",
   "texto_en_pantalla": "(parafraseado) café y tareas / 16:00 hornear algo dulce para la semana",
   "audio": "canción",
   "transicion_entrada": "corte"
  },
  {
   "n": 13,
   "inicio": 21.8,
   "fin": 22.733,
   "dur": 0.933,
   "imagen": "noche: vela, agenda en la mesa, sillon con cobija",
   "cámara": "tripie",
   "texto_en_pantalla": "(parafraseado) de 17:00 en adelante, bajar el ritmo",
   "audio": "canción",
   "transicion_entrada": "corte"
  },
  {
   "n": 14,
   "inicio": 22.733,
   "fin": 24.5,
   "dur": 1.767,
   "imagen": "noche: vela, agenda en la mesa, sillon con cobija",
   "cámara": "tripie",
   "texto_en_pantalla": "(parafraseado) de 17:00 en adelante, bajar el ritmo",
   "audio": "canción",
   "transicion_entrada": "corte"
  }
 ]
}
```
