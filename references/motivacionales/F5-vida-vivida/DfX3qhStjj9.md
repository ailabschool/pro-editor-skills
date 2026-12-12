# F5-vida-vivida · DfX3qhStjj9
- Enlace: https://www.instagram.com/reel/DfX3qhStjj9/
- Nota del encargo: escena nocturna intima, pregunta al publico
- Duración: None s · Vistas: None · Likes: 131438

## Diagnóstico


- Enlace: https://www.instagram.com/reel/DfX3qhStjj9/ · nota del encargo: escena nocturna íntima, pregunta al público
- Duración 60.3 s · 1916x1078 · 25 fps · formato: banda horizontal (16:9)
- Planos: 19 · duración media 3.17 s · mediana 2.64 s · tempo detectado ~198 bpm

## Estructura
- **Gancho 0-3 s:** Pregunta universal como título ('una decisión que te cambio la vida') sobre ciudad de noche.
- **Desarrollo:** Respuestas reales de desconocidos, intercaladas con planos de ciudad que dan respiro.
- **Remate / cierre:** La pregunta se devuelve al público en el pie de foto ('¿cual fue la tuya?').

## Texto
Titulo serif italica roja + serif blanca; subtitulos serif blancos pequeños (~1.4 %) abajo, en minúsculas.

## Imagen
Noche, luces calidas de edificios, poca profundidad, color teal-naranja suave.

## Sonido
Voces de entrevista + música ambiental; cortes sin rejilla. Cortes vs golpes (medición propia): 50 % a <=80 ms de un golpe (azar 52 %); 100 % si se cuenta medio golpe (azar ~100 %).

## Por qué funciona
Pregunta al público: genera comentarios con historias propias.

## Qué se puede copiar y qué no
Copiable: pregunta como título + respuestas + devolver la pregunta. No copiar: testimonios ni música.

Archivos: `edl.json` (planos), `techniques.json` (técnicas reutilizables). Análisis de ritmo hecho con `beats.py` de la skill `reel-vida-vivida-montaje`.

## Técnicas

```json
{
 "video": "DfX3qhStjj9",
 "familia": "F5",
 "techniques": [
  {
   "nombre": "pregunta al público",
   "categoria": "estructura",
   "t_inicio": 0,
   "t_fin": 60.3,
   "descripcion": "El video abre con una pregunta y la devuelve al final.",
   "como_replicar": "Titulo 3-5 s al inicio; último cuadro o pie de foto con la misma pregunta + flecha hacia comentarios.",
   "copiable": true
  },
  {
   "nombre": "ciudad nocturna como respiro",
   "categoria": "ritmo",
   "t_inicio": 0,
   "t_fin": 60.3,
   "descripcion": "Planos de ciudad entre respuestas.",
   "como_replicar": "1 plano general de 1.5-3 s cada 2-3 frases.",
   "copiable": true
  }
 ]
}
```

## EDL

```json
{
 "video": "DfX3qhStjj9",
 "duracion_s": 60.3,
 "resolucion": "1916x1078",
 "fps": 25.0,
 "formato": "banda horizontal (16:9)",
 "tempo_bpm_detectado": 197.7,
 "nota": "Cortes detectados por diferencia de cuadros (umbral adaptativo) y revisados en hoja de contacto; las descripciones se agrupan por tramo. Algunos 'planos' pueden ser cambios de texto o de encuadre dentro de la misma toma.",
 "planos": [
  {
   "n": 1,
   "inicio": 0.0,
   "fin": 5.2,
   "dur": 5.2,
   "imagen": "ciudad de noche junto al rio; título grande",
   "cámara": "planos generales nocturnos",
   "texto_en_pantalla": "I asked people \"What's One Decision That Changed...\" (rojo/blanco)",
   "audio": "música suave nocturna + voz",
   "transicion_entrada": "inicio"
  },
  {
   "n": 2,
   "inicio": 5.2,
   "fin": 7.32,
   "dur": 2.12,
   "imagen": "ciudad de noche junto al rio; título grande",
   "cámara": "planos generales nocturnos",
   "texto_en_pantalla": "I asked people \"What's One Decision That Changed...\" (rojo/blanco)",
   "audio": "música suave nocturna + voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 3,
   "inicio": 7.32,
   "fin": 8.2,
   "dur": 0.88,
   "imagen": "ciudad de noche junto al rio; título grande",
   "cámara": "planos generales nocturnos",
   "texto_en_pantalla": "I asked people \"What's One Decision That Changed...\" (rojo/blanco)",
   "audio": "música suave nocturna + voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 4,
   "inicio": 8.2,
   "fin": 9.12,
   "dur": 0.92,
   "imagen": "ciudad de noche junto al rio; título grande",
   "cámara": "planos generales nocturnos",
   "texto_en_pantalla": "I asked people \"What's One Decision That Changed...\" (rojo/blanco)",
   "audio": "música suave nocturna + voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 5,
   "inicio": 9.12,
   "fin": 10.72,
   "dur": 1.6,
   "imagen": "primer plano de una mujer respondiendo de noche; tomas de la ciudad",
   "cámara": "primer plano, poca profundidad de campo",
   "texto_en_pantalla": "subtitulos serif blancos minusculos abajo",
   "audio": "voz de la entrevistada",
   "transicion_entrada": "corte"
  },
  {
   "n": 6,
   "inicio": 10.72,
   "fin": 14.84,
   "dur": 4.12,
   "imagen": "primer plano de una mujer respondiendo de noche; tomas de la ciudad",
   "cámara": "primer plano, poca profundidad de campo",
   "texto_en_pantalla": "subtitulos serif blancos minusculos abajo",
   "audio": "voz de la entrevistada",
   "transicion_entrada": "corte"
  },
  {
   "n": 7,
   "inicio": 14.84,
   "fin": 16.84,
   "dur": 2.0,
   "imagen": "primer plano de una mujer respondiendo de noche; tomas de la ciudad",
   "cámara": "primer plano, poca profundidad de campo",
   "texto_en_pantalla": "subtitulos serif blancos minusculos abajo",
   "audio": "voz de la entrevistada",
   "transicion_entrada": "corte"
  },
  {
   "n": 8,
   "inicio": 16.84,
   "fin": 18.16,
   "dur": 1.32,
   "imagen": "primer plano de una mujer respondiendo de noche; tomas de la ciudad",
   "cámara": "primer plano, poca profundidad de campo",
   "texto_en_pantalla": "subtitulos serif blancos minusculos abajo",
   "audio": "voz de la entrevistada",
   "transicion_entrada": "corte"
  },
  {
   "n": 9,
   "inicio": 18.16,
   "fin": 24.76,
   "dur": 6.6,
   "imagen": "hombre responde; cortes a agua y edificios iluminados",
   "cámara": "primer plano y generales",
   "texto_en_pantalla": "subtitulos serif",
   "audio": "voz entrevistado",
   "transicion_entrada": "corte"
  },
  {
   "n": 10,
   "inicio": 24.76,
   "fin": 27.76,
   "dur": 3.0,
   "imagen": "hombre responde; cortes a agua y edificios iluminados",
   "cámara": "primer plano y generales",
   "texto_en_pantalla": "subtitulos serif",
   "audio": "voz entrevistado",
   "transicion_entrada": "corte"
  },
  {
   "n": 11,
   "inicio": 27.76,
   "fin": 38.52,
   "dur": 10.76,
   "imagen": "hombre responde; cortes a agua y edificios iluminados",
   "cámara": "primer plano y generales",
   "texto_en_pantalla": "subtitulos serif",
   "audio": "voz entrevistado",
   "transicion_entrada": "corte"
  },
  {
   "n": 12,
   "inicio": 38.52,
   "fin": 39.6,
   "dur": 1.08,
   "imagen": "hombre responde; cortes a agua y edificios iluminados",
   "cámara": "primer plano y generales",
   "texto_en_pantalla": "subtitulos serif",
   "audio": "voz entrevistado",
   "transicion_entrada": "corte"
  },
  {
   "n": 13,
   "inicio": 39.6,
   "fin": 41.08,
   "dur": 1.48,
   "imagen": "otra mujer responde (trabajo, mudanza a Londres); Big Ben; cierre en terraza nocturna",
   "cámara": "primer plano y generales",
   "texto_en_pantalla": "subtitulos serif",
   "audio": "voz + música",
   "transicion_entrada": "corte"
  },
  {
   "n": 14,
   "inicio": 41.08,
   "fin": 45.68,
   "dur": 4.6,
   "imagen": "otra mujer responde (trabajo, mudanza a Londres); Big Ben; cierre en terraza nocturna",
   "cámara": "primer plano y generales",
   "texto_en_pantalla": "subtitulos serif",
   "audio": "voz + música",
   "transicion_entrada": "corte"
  },
  {
   "n": 15,
   "inicio": 45.68,
   "fin": 48.32,
   "dur": 2.64,
   "imagen": "otra mujer responde (trabajo, mudanza a Londres); Big Ben; cierre en terraza nocturna",
   "cámara": "primer plano y generales",
   "texto_en_pantalla": "subtitulos serif",
   "audio": "voz + música",
   "transicion_entrada": "corte"
  },
  {
   "n": 16,
   "inicio": 48.32,
   "fin": 51.48,
   "dur": 3.16,
   "imagen": "otra mujer responde (trabajo, mudanza a Londres); Big Ben; cierre en terraza nocturna",
   "cámara": "primer plano y generales",
   "texto_en_pantalla": "subtitulos serif",
   "audio": "voz + música",
   "transicion_entrada": "corte"
  },
  {
   "n": 17,
   "inicio": 51.48,
   "fin": 53.44,
   "dur": 1.96,
   "imagen": "otra mujer responde (trabajo, mudanza a Londres); Big Ben; cierre en terraza nocturna",
   "cámara": "primer plano y generales",
   "texto_en_pantalla": "subtitulos serif",
   "audio": "voz + música",
   "transicion_entrada": "corte"
  },
  {
   "n": 18,
   "inicio": 53.44,
   "fin": 57.56,
   "dur": 4.12,
   "imagen": "otra mujer responde (trabajo, mudanza a Londres); Big Ben; cierre en terraza nocturna",
   "cámara": "primer plano y generales",
   "texto_en_pantalla": "subtitulos serif",
   "audio": "voz + música",
   "transicion_entrada": "corte"
  },
  {
   "n": 19,
   "inicio": 57.56,
   "fin": 60.304,
   "dur": 2.744,
   "imagen": "otra mujer responde (trabajo, mudanza a Londres); Big Ben; cierre en terraza nocturna",
   "cámara": "primer plano y generales",
   "texto_en_pantalla": "subtitulos serif",
   "audio": "voz + música",
   "transicion_entrada": "corte"
  }
 ]
}
```
