# F5-vida-vivida · DeFXd2zCp6R
- Enlace: https://www.instagram.com/reel/DeFXd2zCp6R/
- Nota del encargo: boda bajo la lluvia, detalles
- Duración: None s · Vistas: None · Likes: 318238

## Diagnóstico


- Enlace: https://www.instagram.com/reel/DeFXd2zCp6R/ · nota del encargo: boda bajo la lluvia, detalles
- Duración 41.9 s · 1440x2560 · 30 fps · formato: barras negras (imagen ~60 % del alto)
- Planos: 1 · duración media 41.87 s · mediana 41.87 s · tempo detectado ~221 bpm

## Estructura
- **Gancho 0-3 s:** Imagen hipnótica (gota) + primera frase de la voz sobre esperar: calma inmediata.
- **Desarrollo:** Una sola escena; el texto manuscrito sigue la voz frase por frase.
- **Remate / cierre:** 'Lo practicas': cierre de la frase y fundido a negro con la última palabra.

## Texto
Manuscrita blanca fina ~1.3 % de alto, centrada sobre la imagen, aparece por frase.

## Imagen
Macro oscuro, verde-marron desaturado, borde inferior de la hoja ondulado; barras negras arriba y abajo.

## Sonido
Voz en off reflexiva continua; música ambiental baja. Sin cortes rítmicos. 

## Por qué funciona
Pausa contemplativa; se guarda para volver a escucharlo.

## Qué se puede copiar y qué no
Copiable: una sola imagen de naturaleza + texto manuscrito por frase. No copiar: texto de la voz. Nota: la nota del encargo dice 'boda bajo la lluvia', pero el enlace muestra gotas sobre una hoja sin boda.

Archivos: `edl.json` (planos), `techniques.json` (técnicas reutilizables). Análisis de ritmo hecho con `beats.py` de la skill `reel-vida-vivida-montaje`.

## Técnicas

```json
{
 "video": "DeFXd2zCp6R",
 "familia": "F5",
 "techniques": [
  {
   "nombre": "una imagen, muchas frases",
   "categoria": "estructura",
   "t_inicio": 0,
   "t_fin": 41.9,
   "descripcion": "Plano único mientras el texto cambia con la voz.",
   "como_replicar": "Plano 30-45 s, texto por frase 2-5 s, fundido 8 cuadros.",
   "copiable": true
  },
  {
   "nombre": "texto manuscrito por frase",
   "categoria": "texto",
   "t_inicio": 0,
   "t_fin": 41.9,
   "descripcion": "Tipografia de mano, pequeña, centrada.",
   "como_replicar": "Caveat (OFL) 1.3-1.8 % alto, blanca 90 %.",
   "copiable": true
  }
 ]
}
```

## EDL

```json
{
 "video": "DeFXd2zCp6R",
 "duracion_s": 41.87,
 "resolucion": "1440x2560",
 "fps": 30.0,
 "formato": "barras negras (imagen ~60 % del alto)",
 "tempo_bpm_detectado": 220.6,
 "nota": "Cortes detectados por diferencia de cuadros (umbral adaptativo) y revisados en hoja de contacto; las descripciones se agrupan por tramo. Algunos 'planos' pueden ser cambios de texto o de encuadre dentro de la misma toma.",
 "planos": [
  {
   "n": 1,
   "inicio": 0.0,
   "fin": 41.867,
   "dur": 41.867,
   "imagen": "macro de gotas de lluvia sobre una hoja oscura; las gotas cambian y caen",
   "cámara": "macro casi quieta, deriva lenta",
   "texto_en_pantalla": "frases manuscritas que cambian con la voz (p. ej. 'It is now')",
   "audio": "voz masculina reflexiva + música ambiental",
   "transicion_entrada": "inicio"
  }
 ]
}
```
