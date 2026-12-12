# F5-vida-vivida · DMfj2yxSnp2
- Enlace: https://www.instagram.com/reel/DMfj2yxSnp2/
- Nota del encargo: documentar todo como pelicula
- Duración: None s · Vistas: None · Likes: 94685

## Diagnóstico


- Enlace: https://www.instagram.com/reel/DMfj2yxSnp2/ · nota del encargo: documentar todo como película
- Duración 11.7 s · 720x1280 · 30 fps · formato: barras negras (banda panoramica)
- Planos: 7 · duración media 1.67 s · mediana 1.20 s · tempo detectado ~104 bpm

## Estructura
- **Gancho 0-3 s:** Banda de cine sobre negro + POV en serif: en 1 s ya se entiende el formato 'película'.
- **Desarrollo:** 7 planos de ~1.7 s; la figura humana siempre pequeña frente al paisaje (escala).
- **Remate / cierre:** Termina corriendo hacia la cascada: movimiento hacia adelante, loop fácil.

## Texto
Serif blanca pequeña ~1.4 % centrada justo encima de la banda; fija.

## Imagen
Banda ~2.35:1 centrada (alto ~35 % del cuadro), negro arriba y abajo; gradación teal/naranja, contraste alto.

## Sonido
Musica cinemática; 67 % de cortes a <=80 ms de un golpe contra 27 % al azar (pocos cortes, tendencia a cortar en golpe). Cortes vs golpes (medición propia): 67 % a <=80 ms de un golpe (azar 27 %); 83 % si se cuenta medio golpe (azar ~54 %).

## Por qué funciona
Aspiracional de viaje; se guarda y se manda como plan ('hagamos esto').

## Qué se puede copiar y qué no
Copiable: banda de cine con POV encima, figura pequeña en paisaje. No copiar: música.

Archivos: `edl.json` (planos), `techniques.json` (técnicas reutilizables). Análisis de ritmo hecho con `beats.py` de la skill `reel-vida-vivida-montaje`.

## Técnicas

```json
{
 "video": "DMfj2yxSnp2",
 "familia": "F5",
 "techniques": [
  {
   "nombre": "banda de cine con POV encima",
   "categoria": "texto",
   "t_inicio": 0,
   "t_fin": 11.7,
   "descripcion": "Texto serif pequeño sobre la banda, en el negro.",
   "como_replicar": "Banda 2.35:1 (alto 459 px en 1080x1920), serif 1.4 % alto, 1.5 % arriba de la banda.",
   "copiable": true
  },
  {
   "nombre": "figura pequeña en paisaje",
   "categoria": "imagen",
   "t_inicio": 0,
   "t_fin": 11.7,
   "descripcion": "Persona ocupa <10 % del cuadro frente a montaña o cascada.",
   "como_replicar": "Plano general, sujeto en tercio inferior, horizonte bajo.",
   "copiable": true
  },
  {
   "nombre": "cortes en golpe",
   "categoria": "ritmo",
   "t_inicio": 0,
   "t_fin": 11.7,
   "descripcion": "Planos de 2-3 golpes que caen en el golpe.",
   "como_replicar": "2-3 golpes a ~104 bpm.",
   "copiable": true
  }
 ]
}
```

## EDL

```json
{
 "video": "DMfj2yxSnp2",
 "duracion_s": 11.68,
 "resolucion": "720x1280",
 "fps": 30.0,
 "formato": "barras negras (banda panoramica)",
 "tempo_bpm_detectado": 104.3,
 "nota": "Cortes detectados por diferencia de cuadros (umbral adaptativo) y revisados en hoja de contacto; las descripciones se agrupan por tramo. Algunos 'planos' pueden ser cambios de texto o de encuadre dentro de la misma toma.",
 "planos": [
  {
   "n": 1,
   "inicio": 0.0,
   "fin": 3.667,
   "dur": 3.667,
   "imagen": "montaña nevada con figura pequeña de espaldas; prado con lago",
   "cámara": "plano general quieto/paneo lento",
   "texto_en_pantalla": "POV: You film your life like a movie",
   "audio": "música cinemática",
   "transicion_entrada": "inicio"
  },
  {
   "n": 2,
   "inicio": 3.667,
   "fin": 5.933,
   "dur": 2.266,
   "imagen": "hombre corre por el prado; pico nevado; cascada con dos figuras",
   "cámara": "general, seguimiento",
   "texto_en_pantalla": "POV: You film your life like a movie",
   "audio": "música cinemática",
   "transicion_entrada": "corte"
  },
  {
   "n": 3,
   "inicio": 5.933,
   "fin": 7.133,
   "dur": 1.2,
   "imagen": "hombre corre por el prado; pico nevado; cascada con dos figuras",
   "cámara": "general, seguimiento",
   "texto_en_pantalla": "POV: You film your life like a movie",
   "audio": "música cinemática",
   "transicion_entrada": "corte"
  },
  {
   "n": 4,
   "inicio": 7.133,
   "fin": 8.267,
   "dur": 1.134,
   "imagen": "hombre corre por el prado; pico nevado; cascada con dos figuras",
   "cámara": "general, seguimiento",
   "texto_en_pantalla": "POV: You film your life like a movie",
   "audio": "música cinemática",
   "transicion_entrada": "corte"
  },
  {
   "n": 5,
   "inicio": 8.267,
   "fin": 9.733,
   "dur": 1.466,
   "imagen": "hombre corre por el prado; pico nevado; cascada con dos figuras",
   "cámara": "general, seguimiento",
   "texto_en_pantalla": "POV: You film your life like a movie",
   "audio": "música cinemática",
   "transicion_entrada": "corte"
  },
  {
   "n": 6,
   "inicio": 9.733,
   "fin": 10.567,
   "dur": 0.834,
   "imagen": "figura sentada en colina con nubes; dos corren hacia cascada",
   "cámara": "general",
   "texto_en_pantalla": "POV: You film your life like a movie",
   "audio": "música cinemática",
   "transicion_entrada": "corte"
  },
  {
   "n": 7,
   "inicio": 10.567,
   "fin": 11.681,
   "dur": 1.114,
   "imagen": "figura sentada en colina con nubes; dos corren hacia cascada",
   "cámara": "general",
   "texto_en_pantalla": "POV: You film your life like a movie",
   "audio": "música cinemática",
   "transicion_entrada": "corte"
  }
 ]
}
```
