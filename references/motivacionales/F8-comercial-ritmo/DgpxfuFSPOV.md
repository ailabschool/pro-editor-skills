# F8-comercial-ritmo · DgpxfuFSPOV
- Enlace: https://www.instagram.com/reel/DgpxfuFSPOV/
- Nota del encargo: desglose: fast cut hook e inverted flash
- Duración: None s · Vistas: None · Likes: 3651

## Diagnóstico

- 175.5 s, 9:16. 0–10.6 s: el edit terminado en una banda; luego el creador explica frente a cámara con la línea de tiempo arriba.
## El edit (0–10.6 s)
- 0–0.5 s: seis planos de 2 cuadros (números 1-6) = fast cut hook.
- 0.5 s flash blanco → texto rojo en negro, cambio de ritmo de rápido a lento.
- Flashes invertidos en los golpes; vibración hecha con depth map invertido + blur direccional con keyframes aleatorios.
- Ojo en macro (iris modificado con IA según el autor), carrera en B/N con tilt, tenis con máscara y glow rojo, silueta blanca brillante duplicada en espiral, negro.
## Técnicas explicadas por el autor (parafraseadas)
Recorte con máscara + nodo de brillo al máximo = figura blanca; duplicar y transformar copias; blur direccional con keyframes = vibración; transición de flash con bola/blur; overlays de barridos.
## Sonido
Voz de videojuego al inicio, golpes en cada flash; después voz explicativa.
## Copiable / no
Copiable: todas las técnicas (son genéricas). No: su metraje ni la voz.

## Técnicas

```json
{
 "video": "DgpxfuFSPOV",
 "familia": "F8-comercial-ritmo",
 "techniques": [
  {
   "nombre": "fast cut hook con numeros",
   "categoria": "ritmo",
   "t_inicio": 0.0,
   "t_fin": 0.5,
   "descripcion": "Seis planos de 2 cuadros con números 1-6.",
   "como_replicar": "6 planos x 2 cuadros a 24 fps.",
   "copiable": true
  },
  {
   "nombre": "flash invertido",
   "categoria": "transicion",
   "t_inicio": 1.33,
   "t_fin": 6.0,
   "descripcion": "Inversión breve en golpes.",
   "como_replicar": "negate 2 cuadros en el golpe.",
   "copiable": true
  },
  {
   "nombre": "cambio de ritmo rapido a lento",
   "categoria": "ritmo",
   "t_inicio": 0.58,
   "t_fin": 1.33,
   "descripcion": "Tras la ráfaga, texto quieto 0.75 s.",
   "como_replicar": "Ráfaga → plano quieto de 0.6-1 s.",
   "copiable": true
  },
  {
   "nombre": "vibracion por blur direccional",
   "categoria": "imagen",
   "t_inicio": 1.83,
   "t_fin": 3.5,
   "descripcion": "Depth map invertido + blur direccional con keyframes aleatorios.",
   "como_replicar": "Blur 20-60 px con ángulo aleatorio cada 2 cuadros.",
   "copiable": true
  },
  {
   "nombre": "silueta blanca brillante",
   "categoria": "imagen",
   "t_inicio": 8.0,
   "t_fin": 10.0,
   "descripcion": "Sujeto recortado con brillo al máximo + glow, duplicado.",
   "como_replicar": "Máscara, curves a blanco, glow 30 px; 5 copias rotadas.",
   "copiable": true
  },
  {
   "nombre": "ojo macro con detalle",
   "categoria": "imagen",
   "t_inicio": 3.5,
   "t_fin": 5.5,
   "descripcion": "Macro de ojo como pausa.",
   "como_replicar": "Close-up ojo 0.5-2 s.",
   "copiable": true
  }
 ]
}
```

## EDL

```json
{
 "video": "DgpxfuFSPOV",
 "duracion_s": 175.5,
 "resolucion": "1080x1920",
 "fps": 24.0,
 "formato": "9:16 desglose: edit en banda 16:9 sobre el creador hablando",
 "n_planos": 21,
 "dur_media_plano_s": 8.36,
 "metodo": "cortes por diferencia estructural cuadro a cuadro + similitud antes/después (descarta destellos); segmentos descritos a mano desde hojas de contacto",
 "planos": [
  {
   "n": 1,
   "inicio": 0.0,
   "fin": 0.083,
   "dur": 0.083,
   "imagen": "números esténcil 1-6, uno cada 2 cuadros (fast cut hook)",
   "camara": "macro",
   "texto_en_pantalla": "how to make this",
   "audio": "voz de videojuego",
   "transicion_entrada": "inicio"
  },
  {
   "n": 2,
   "inicio": 0.083,
   "fin": 0.167,
   "dur": 0.084,
   "imagen": "números esténcil 1-6, uno cada 2 cuadros (fast cut hook)",
   "camara": "macro",
   "texto_en_pantalla": "how to make this",
   "audio": "voz de videojuego",
   "transicion_entrada": "corte"
  },
  {
   "n": 3,
   "inicio": 0.167,
   "fin": 0.25,
   "dur": 0.083,
   "imagen": "números esténcil 1-6, uno cada 2 cuadros (fast cut hook)",
   "camara": "macro",
   "texto_en_pantalla": "how to make this",
   "audio": "voz de videojuego",
   "transicion_entrada": "corte"
  },
  {
   "n": 4,
   "inicio": 0.25,
   "fin": 0.333,
   "dur": 0.083,
   "imagen": "números esténcil 1-6, uno cada 2 cuadros (fast cut hook)",
   "camara": "macro",
   "texto_en_pantalla": "how to make this",
   "audio": "voz de videojuego",
   "transicion_entrada": "corte"
  },
  {
   "n": 5,
   "inicio": 0.333,
   "fin": 0.417,
   "dur": 0.084,
   "imagen": "números esténcil 1-6, uno cada 2 cuadros (fast cut hook)",
   "camara": "macro",
   "texto_en_pantalla": "how to make this",
   "audio": "voz de videojuego",
   "transicion_entrada": "destello/flash"
  },
  {
   "n": 6,
   "inicio": 0.417,
   "fin": 0.5,
   "dur": 0.083,
   "imagen": "números esténcil 1-6, uno cada 2 cuadros (fast cut hook)",
   "camara": "macro",
   "texto_en_pantalla": "how to make this",
   "audio": "voz de videojuego",
   "transicion_entrada": "destello/flash"
  },
  {
   "n": 7,
   "inicio": 0.5,
   "fin": 0.583,
   "dur": 0.083,
   "imagen": "flash blanco con texto rojo",
   "camara": "gráfico",
   "texto_en_pantalla": null,
   "audio": "golpe",
   "transicion_entrada": "destello/flash"
  },
  {
   "n": 8,
   "inicio": 0.583,
   "fin": 1.33,
   "dur": 0.747,
   "imagen": "texto rojo sobre negro, cambio de ritmo (rápido → lento)",
   "camara": "gráfico",
   "texto_en_pantalla": null,
   "audio": "pausa",
   "transicion_entrada": "destello/flash"
  },
  {
   "n": 9,
   "inicio": 1.33,
   "fin": 1.42,
   "dur": 0.09,
   "imagen": "flash invertido y mano, partículas",
   "camara": "macro",
   "texto_en_pantalla": null,
   "audio": "golpe",
   "transicion_entrada": "destello/flash"
  },
  {
   "n": 10,
   "inicio": 1.42,
   "fin": 1.83,
   "dur": 0.41,
   "imagen": "flash invertido y mano, partículas",
   "camara": "macro",
   "texto_en_pantalla": null,
   "audio": "golpe",
   "transicion_entrada": "destello/flash"
  },
  {
   "n": 11,
   "inicio": 1.83,
   "fin": 3.5,
   "dur": 1.67,
   "imagen": "silueta con depth map invertido vibrando (blur direccional con keyframes)",
   "camara": "media",
   "texto_en_pantalla": "texto blanco pequeño",
   "audio": "vibración",
   "transicion_entrada": "corte"
  },
  {
   "n": 12,
   "inicio": 3.5,
   "fin": 5.5,
   "dur": 2.0,
   "imagen": "ojo en macro, parpadeo, iris cambiado",
   "camara": "macro",
   "texto_en_pantalla": null,
   "audio": "golpe",
   "transicion_entrada": "corte"
  },
  {
   "n": 13,
   "inicio": 5.5,
   "fin": 5.75,
   "dur": 0.25,
   "imagen": "flash invertido",
   "camara": "—",
   "texto_en_pantalla": null,
   "audio": "golpe",
   "transicion_entrada": "corte"
  },
  {
   "n": 14,
   "inicio": 5.75,
   "fin": 6.33,
   "dur": 0.58,
   "imagen": "carrera en B/N, tilt",
   "camara": "abierta",
   "texto_en_pantalla": null,
   "audio": "whoosh",
   "transicion_entrada": "corte"
  },
  {
   "n": 15,
   "inicio": 6.33,
   "fin": 6.92,
   "dur": 0.59,
   "imagen": "carrera en B/N, tilt",
   "camara": "abierta",
   "texto_en_pantalla": null,
   "audio": "whoosh",
   "transicion_entrada": "corte"
  },
  {
   "n": 16,
   "inicio": 6.92,
   "fin": 7.83,
   "dur": 0.91,
   "imagen": "tenis con máscara y brillo rojo",
   "camara": "baja",
   "texto_en_pantalla": null,
   "audio": "golpe",
   "transicion_entrada": "corte"
  },
  {
   "n": 17,
   "inicio": 7.83,
   "fin": 9.0,
   "dur": 1.17,
   "imagen": "silueta con textura y glow amarillo-rojo",
   "camara": "media",
   "texto_en_pantalla": null,
   "audio": "subida",
   "transicion_entrada": "corte"
  },
  {
   "n": 18,
   "inicio": 9.0,
   "fin": 9.08,
   "dur": 0.08,
   "imagen": "copias de la silueta blanca girando en espiral",
   "camara": "gráfico",
   "texto_en_pantalla": null,
   "audio": "golpe",
   "transicion_entrada": "corte"
  },
  {
   "n": 19,
   "inicio": 9.08,
   "fin": 9.92,
   "dur": 0.84,
   "imagen": "copias de la silueta blanca girando en espiral",
   "camara": "gráfico",
   "texto_en_pantalla": null,
   "audio": "golpe",
   "transicion_entrada": "corte"
  },
  {
   "n": 20,
   "inicio": 9.92,
   "fin": 10.58,
   "dur": 0.66,
   "imagen": "negro",
   "camara": "—",
   "texto_en_pantalla": null,
   "audio": "silencio",
   "transicion_entrada": "corte"
  },
  {
   "n": 21,
   "inicio": 10.58,
   "fin": 175.5,
   "dur": 164.92,
   "imagen": "el creador explica frente a cámara con la línea de tiempo arriba",
   "camara": "quieta",
   "texto_en_pantalla": "subtítulos",
   "audio": "voz explicativa",
   "transicion_entrada": "corte"
  }
 ]
}
```
