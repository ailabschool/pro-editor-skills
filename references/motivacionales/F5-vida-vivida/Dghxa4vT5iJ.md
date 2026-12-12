# F5-vida-vivida · Dghxa4vT5iJ
- Enlace: https://www.instagram.com/reel/Dghxa4vT5iJ/
- Nota del encargo: entrenar con la amiga y cafe despues
- Duración: None s · Vistas: None · Likes: 322

## Diagnóstico


- Enlace: https://www.instagram.com/reel/Dghxa4vT5iJ/ · nota del encargo: entrenar con la amiga y café después
- Duración 23.2 s · 1080x1920 · 30 fps · formato: 9:16
- Planos: 10 · duración media 2.32 s · mediana 1.67 s · tempo detectado ~95 bpm

## Estructura
- **Gancho 0-3 s:** Definicion identificable ('la amistad adulta es...') fija desde el cuadro 0.
- **Desarrollo:** Dos actos: entrenar (2.4-16 s) y café (16-23 s); planos largos de 2-3 s.
- **Remate / cierre:** El café es la recompensa; termina caminando juntas.

## Texto
Sans bold blanca ~1.8 % con sombra, 4 líneas centradas a media altura, fija todo el video, comillas para el diálogo.

## Imagen
Interior cálido con luces de color (estudio) y luego exterior verde; selfie y celular apoyado.

## Sonido
R&B con letra; los cortes siguen la negra a ~95 bpm (R=0.85, 9 cortes) pero caen ~6 cuadros antes del golpe detectado: cortan en el contratiempo/anticipacion, no sobre el bombo. Cortes vs golpes (medición propia): 0 % a <=80 ms de un golpe (azar 25 %); 78 % si se cuenta medio golpe (azar ~50 %).

## Por qué funciona
Se manda a la amiga con la que haces exactamente eso: es una invitación.

## Qué se puede copiar y qué no
Copiable: definición 'X adulta es...', dos actos (actividad + recompensa). No copiar: canción, marcas de ropa.

Archivos: `edl.json` (planos), `techniques.json` (técnicas reutilizables). Análisis de ritmo hecho con `beats.py` de la skill `reel-vida-vivida-montaje`.

## Técnicas

```json
{
 "video": "Dghxa4vT5iJ",
 "familia": "F5",
 "techniques": [
  {
   "nombre": "definición identificable fija",
   "categoria": "texto",
   "t_inicio": 0,
   "t_fin": 23.2,
   "descripcion": "Frase 'la amistad adulta es...' con diálogo entre comillas.",
   "como_replicar": "Sans bold 1.8 % alto, blanca con sombra 40 %, centrada, todo el video.",
   "copiable": true
  },
  {
   "nombre": "actividad + recompensa",
   "categoria": "estructura",
   "t_inicio": 0,
   "t_fin": 23.2,
   "descripcion": "Primero el esfuerzo, después el premio compartido.",
   "como_replicar": "60 % del tiempo actividad, 40 % recompensa; cambio de acto en un 1 de compas.",
   "copiable": true
  },
  {
   "nombre": "cortes en negra lenta",
   "categoria": "ritmo",
   "t_inicio": 0,
   "t_fin": 23.2,
   "descripcion": "Planos de 3-4 golpes que caen en la negra.",
   "como_replicar": "3-4 golpes por plano a ~95 bpm.",
   "copiable": true
  }
 ]
}
```

## EDL

```json
{
 "video": "Dghxa4vT5iJ",
 "duracion_s": 23.2,
 "resolucion": "1080x1920",
 "fps": 30.0,
 "formato": "9:16",
 "tempo_bpm_detectado": 95.0,
 "nota": "Cortes detectados por diferencia de cuadros (umbral adaptativo) y revisados en hoja de contacto; las descripciones se agrupan por tramo. Algunos 'planos' pueden ser cambios de texto o de encuadre dentro de la misma toma.",
 "planos": [
  {
   "n": 1,
   "inicio": 0.0,
   "fin": 1.967,
   "dur": 1.967,
   "imagen": "selfie en espejo de tres amigas en el estudio con luces",
   "cámara": "selfie con flash",
   "texto_en_pantalla": "adult friendship is \"I miss you, Let's workout together and get coffee after\"",
   "audio": "R&B con letra",
   "transicion_entrada": "inicio"
  },
  {
   "n": 2,
   "inicio": 1.967,
   "fin": 4.433,
   "dur": 2.466,
   "imagen": "clase: ejercicios en tapete, pelota, risas a cámara",
   "cámara": "celular en el piso / selfie",
   "texto_en_pantalla": "(mismo texto)",
   "audio": "R&B",
   "transicion_entrada": "corte"
  },
  {
   "n": 3,
   "inicio": 4.433,
   "fin": 13.4,
   "dur": 8.967,
   "imagen": "clase: ejercicios en tapete, pelota, risas a cámara",
   "cámara": "celular en el piso / selfie",
   "texto_en_pantalla": "(mismo texto)",
   "audio": "R&B",
   "transicion_entrada": "corte"
  },
  {
   "n": 4,
   "inicio": 13.4,
   "fin": 14.5,
   "dur": 1.1,
   "imagen": "clase: ejercicios en tapete, pelota, risas a cámara",
   "cámara": "celular en el piso / selfie",
   "texto_en_pantalla": "(mismo texto)",
   "audio": "R&B",
   "transicion_entrada": "corte"
  },
  {
   "n": 5,
   "inicio": 14.5,
   "fin": 16.467,
   "dur": 1.967,
   "imagen": "clase: ejercicios en tapete, pelota, risas a cámara",
   "cámara": "celular en el piso / selfie",
   "texto_en_pantalla": "(mismo texto)",
   "audio": "R&B",
   "transicion_entrada": "corte"
  },
  {
   "n": 6,
   "inicio": 16.467,
   "fin": 17.8,
   "dur": 1.333,
   "imagen": "cafetería: dos vasos de café sobre la barra, brindis",
   "cámara": "frontal",
   "texto_en_pantalla": "(mismo texto)",
   "audio": "R&B",
   "transicion_entrada": "corte"
  },
  {
   "n": 7,
   "inicio": 17.8,
   "fin": 18.9,
   "dur": 1.1,
   "imagen": "cafetería: dos vasos de café sobre la barra, brindis",
   "cámara": "frontal",
   "texto_en_pantalla": "(mismo texto)",
   "audio": "R&B",
   "transicion_entrada": "corte"
  },
  {
   "n": 8,
   "inicio": 18.9,
   "fin": 20.267,
   "dur": 1.367,
   "imagen": "cafetería: dos vasos de café sobre la barra, brindis",
   "cámara": "frontal",
   "texto_en_pantalla": "(mismo texto)",
   "audio": "R&B",
   "transicion_entrada": "corte"
  },
  {
   "n": 9,
   "inicio": 20.267,
   "fin": 20.867,
   "dur": 0.6,
   "imagen": "cafetería: dos vasos de café sobre la barra, brindis",
   "cámara": "frontal",
   "texto_en_pantalla": "(mismo texto)",
   "audio": "R&B",
   "transicion_entrada": "corte"
  },
  {
   "n": 10,
   "inicio": 20.867,
   "fin": 23.198,
   "dur": 2.331,
   "imagen": "caminando por la calle con los cafes, selfie final",
   "cámara": "handheld",
   "texto_en_pantalla": "(mismo texto)",
   "audio": "R&B",
   "transicion_entrada": "corte"
  }
 ]
}
```
