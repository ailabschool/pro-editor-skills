# F1-imagen-quieta-frase · DfioOp2OFbW
- Enlace: https://www.instagram.com/reel/DfioOp2OFbW/
- Nota del encargo: paisaje en franjas panoramicas apiladas
- Duración: None s · Vistas: None · Likes: 124141

## Diagnóstico


- Duración: 39.5 s · 1440x2560 a 24.0 fps · formato: banda 16:9 centrada en 9:16 + franjas panorámicas apiladas
- Planos: 12 · duración media 3.29 s (cortes por detección de escena + revisión visual)
- **Fuera de familia:** es un vlog/recap de viaje con amigos, diálogo y títulos grandes. Propuesta: **F5 (vida vivida, vlog/recap)**. Lo aprovechable para F1 es el formato de **franjas panorámicas apiladas**, que se incluye como preset de formato.
- Gancho 0–3 s: pregunta en voz y título grande («¿qué estamos haciendo?»).
- Texto: título display amarillo/rojo con contorno; nombre del lugar gigante detrás de las personas.
- Imagen: 16:9 en banda, franjas 2.39:1 apiladas, grade cálido de atardecer.
- Sonido: diálogo espontáneo + música alegre.
- Por qué funciona: plan de amigos; se manda al grupo «hay que ir».
- Copiable: franjas apiladas, título detrás del sujeto. No copiable: tomas, personas, música.

## Técnicas

```json
{
 "video": "DfioOp2OFbW",
 "familia": "F1-imagen-quieta-frase (propuesto mover a F5)",
 "techniques": [
  {
   "nombre": "franjas panorámicas apiladas",
   "categoria": "imagen",
   "t_inicio": 0,
   "t_fin": 25,
   "descripcion": "Dos o tres franjas 2.39:1 apiladas verticalmente, cada una con un plano distinto del mismo lugar.",
   "como_replicar": "Lienzo 1080×1920; franjas de 1080×452 con separación 8 px negra; entran desde los lados en 8 cuadros.",
   "copiable": true
  },
  {
   "nombre": "título detrás de las personas",
   "categoria": "texto",
   "t_inicio": 4,
   "t_fin": 8.79,
   "descripcion": "El nombre del lugar en letras gigantes recortado detrás de los amigos (máscara).",
   "como_replicar": "Segmentación de personas (rembg/mediapipe) y texto en capa intermedia.",
   "copiable": true
  }
 ]
}
```

## EDL

```json
{
 "video": "DfioOp2OFbW",
 "duracion_s": 39.5,
 "resolucion": "1440x2560",
 "fps": 24.0,
 "formato": "banda 16:9 centrada en 9:16 + franjas panorámicas apiladas",
 "planos": [
  {
   "n": 1,
   "inicio": 0.0,
   "fin": 8.79,
   "dur": 8.79,
   "imagen": "amigos en pradera del valle; título grande amarillo-rojo; franjas apiladas de paredes de granito y cascada",
   "camara": "handheld/gimbal",
   "texto_en_pantalla": "[nombre del parque en letras gigantes detrás de los amigos]",
   "audio": "diálogo de amigos en cámara + música alegre",
   "transicion_entrada": "inicio en el cuadro 0"
  },
  {
   "n": 2,
   "inicio": 8.79,
   "fin": 17.0,
   "dur": 8.21,
   "imagen": "paredes de granito, amigos en río",
   "camara": "gimbal",
   "texto_en_pantalla": null,
   "audio": "diálogo de amigos en cámara + música alegre",
   "transicion_entrada": "corte"
  },
  {
   "n": 3,
   "inicio": 17.0,
   "fin": 22.38,
   "dur": 5.38,
   "imagen": "amigos en rocas y pradera",
   "camara": "gimbal",
   "texto_en_pantalla": null,
   "audio": "diálogo de amigos en cámara + música alegre",
   "transicion_entrada": "corte"
  },
  {
   "n": 4,
   "inicio": 22.38,
   "fin": 25.21,
   "dur": 2.83,
   "imagen": "amigos en rocas y pradera",
   "camara": "gimbal",
   "texto_en_pantalla": null,
   "audio": "diálogo de amigos en cámara + música alegre",
   "transicion_entrada": "corte"
  },
  {
   "n": 5,
   "inicio": 25.21,
   "fin": 31.25,
   "dur": 6.04,
   "imagen": "tres amigos posando en cerca al atardecer",
   "camara": "quieta",
   "texto_en_pantalla": null,
   "audio": "diálogo de amigos en cámara + música alegre",
   "transicion_entrada": "corte"
  },
  {
   "n": 6,
   "inicio": 31.25,
   "fin": 32.62,
   "dur": 1.37,
   "imagen": "selfies y caminata; cierre con logo sobre negro",
   "camara": "handheld",
   "texto_en_pantalla": null,
   "audio": "diálogo de amigos en cámara + música alegre",
   "transicion_entrada": "corte"
  },
  {
   "n": 7,
   "inicio": 32.62,
   "fin": 33.42,
   "dur": 0.8,
   "imagen": "selfies y caminata; cierre con logo sobre negro",
   "camara": "handheld",
   "texto_en_pantalla": null,
   "audio": "diálogo de amigos en cámara + música alegre",
   "transicion_entrada": "corte"
  },
  {
   "n": 8,
   "inicio": 33.42,
   "fin": 35.46,
   "dur": 2.04,
   "imagen": "selfies y caminata; cierre con logo sobre negro",
   "camara": "handheld",
   "texto_en_pantalla": null,
   "audio": "diálogo de amigos en cámara + música alegre",
   "transicion_entrada": "corte"
  },
  {
   "n": 9,
   "inicio": 35.46,
   "fin": 36.54,
   "dur": 1.08,
   "imagen": "selfies y caminata; cierre con logo sobre negro",
   "camara": "handheld",
   "texto_en_pantalla": null,
   "audio": "diálogo de amigos en cámara + música alegre",
   "transicion_entrada": "corte"
  },
  {
   "n": 10,
   "inicio": 36.54,
   "fin": 37.5,
   "dur": 0.96,
   "imagen": "selfies y caminata; cierre con logo sobre negro",
   "camara": "handheld",
   "texto_en_pantalla": null,
   "audio": "diálogo de amigos en cámara + música alegre",
   "transicion_entrada": "corte"
  },
  {
   "n": 11,
   "inicio": 37.5,
   "fin": 38.54,
   "dur": 1.04,
   "imagen": "selfies y caminata; cierre con logo sobre negro",
   "camara": "handheld",
   "texto_en_pantalla": null,
   "audio": "diálogo de amigos en cámara + música alegre",
   "transicion_entrada": "corte"
  },
  {
   "n": 12,
   "inicio": 38.54,
   "fin": 39.5,
   "dur": 0.96,
   "imagen": "logo blanco sobre negro",
   "camara": "—",
   "texto_en_pantalla": null,
   "audio": "diálogo de amigos en cámara + música alegre",
   "transicion_entrada": "corte"
  }
 ]
}
```
