# F1-imagen-quieta-frase · DgeOKPcBZ21
- Enlace: https://www.instagram.com/reel/DgeOKPcBZ21/
- Nota del encargo: silueta mirando paisaje, subtitulo pequeno
- Duración: None s · Vistas: None · Likes: 228373

## Diagnóstico


- Duración: 42.5 s · 1440x1080 a 24.0 fps · formato: banda horizontal 16:9 (entre barras en 9:16)
- Planos: 15 · duración media 2.83 s (cortes por detección de escena + revisión visual)
- Gancho 0–3 s: comediante conocido + subtítulo con un trato hipotético (¿cambiarías todo por tener 25 otra vez?).
- Desarrollo: a los 10 s pasa a b-roll de paisajes y figuras de espaldas mientras la voz sigue; reengancha con el giro («eso es lo que tienes ahora»). Remate: tómate un momento para asombrarte; paneo látigo y negro.
- Texto: subtítulo minúsculo en caja translúcida, abajo centro.
- Imagen: 16:9 cálido con grano; mano sobre piedras como plano íntimo; montañas.
- Sonido: voz al frente, música suave.
- Por qué funciona: gratitud por el presente con autoridad cómica; se manda a quien se queja de su edad.
- Copiable: experimento mental, estructura pódcast→b-roll, salida en látigo. No copiable: entrevista y voz.
- Sub-variante: **podcast-broll** (igual que DfttkUqhw3-).

## Técnicas

```json
{
 "video": "DgeOKPcBZ21",
 "familia": "F1-imagen-quieta-frase",
 "techniques": [
  {
   "nombre": "experimento mental en voz",
   "categoria": "estructura",
   "t_inicio": 0,
   "t_fin": 40,
   "descripcion": "El hablante propone un trato imaginario (cambiar todo lo que tienes por volver a una edad) y lo resuelve: ya eres esa persona; aprecia ahora.",
   "como_replicar": "Gancho «imagina que…», pregunta, giro «ahora mismo eres eso», cierre de gratitud.",
   "copiable": true
  },
  {
   "nombre": "subtítulo en caja translúcida",
   "categoria": "texto",
   "t_inicio": 0,
   "t_fin": 40,
   "descripcion": "Igual que la otra pieza de la cuenta: minúsculas blancas en caja negra translúcida.",
   "como_replicar": "Ver DfttkUqhw3-.",
   "copiable": true
  },
  {
   "nombre": "salida en látigo",
   "categoria": "transicion",
   "t_inicio": 35.92,
   "t_fin": 40.33,
   "descripcion": "El último plano es un paneo rápido de árboles que borra la imagen antes del negro.",
   "como_replicar": "Paneo látigo 0.5–1 s o motion blur sintético (tblend/minterpolate) antes de fundido a negro de 0.5 s.",
   "copiable": true
  }
 ]
}
```

## EDL

```json
{
 "video": "DgeOKPcBZ21",
 "duracion_s": 42.52,
 "resolucion": "1440x1080",
 "fps": 24.0,
 "formato": "banda horizontal 16:9 (entre barras en 9:16)",
 "planos": [
  {
   "n": 1,
   "inicio": 0.0,
   "fin": 10.0,
   "dur": 10.0,
   "imagen": "comediante en pódcast hablando a cámara",
   "camara": "quieta",
   "texto_en_pantalla": "[subtítulos: imagina que alguien te ofrece cambiar tu vida por tener 25 años otra vez…]",
   "audio": "voz de entrevista + música suave",
   "transicion_entrada": "inicio en el cuadro 0"
  },
  {
   "n": 2,
   "inicio": 10.0,
   "fin": 12.62,
   "dur": 2.62,
   "imagen": "silueta en barandal frente a mar",
   "camara": "quieta",
   "texto_en_pantalla": "[subtítulos: imagina que alguien te ofrece cambiar tu vida por tener 25 años otra vez…]",
   "audio": "voz de entrevista + música suave",
   "transicion_entrada": "corte"
  },
  {
   "n": 3,
   "inicio": 12.62,
   "fin": 14.21,
   "dur": 1.59,
   "imagen": "campo de trigo",
   "camara": "quieta",
   "texto_en_pantalla": "[subtítulos: imagina que alguien te ofrece cambiar tu vida por tener 25 años otra vez…]",
   "audio": "voz de entrevista + música suave",
   "transicion_entrada": "corte"
  },
  {
   "n": 4,
   "inicio": 14.21,
   "fin": 18.12,
   "dur": 3.91,
   "imagen": "persona sentada en pasto dorado",
   "camara": "quieta",
   "texto_en_pantalla": "[subtítulos: imagina que alguien te ofrece cambiar tu vida por tener 25 años otra vez…]",
   "audio": "voz de entrevista + música suave",
   "transicion_entrada": "corte"
  },
  {
   "n": 5,
   "inicio": 18.12,
   "fin": 20.83,
   "dur": 2.71,
   "imagen": "persona en ventana de ferry",
   "camara": "quieta",
   "texto_en_pantalla": "[subtítulos: imagina que alguien te ofrece cambiar tu vida por tener 25 años otra vez…]",
   "audio": "voz de entrevista + música suave",
   "transicion_entrada": "corte"
  },
  {
   "n": 6,
   "inicio": 20.83,
   "fin": 22.42,
   "dur": 1.59,
   "imagen": "remador en niebla",
   "camara": "quieta",
   "texto_en_pantalla": "[subtítulos: imagina que alguien te ofrece cambiar tu vida por tener 25 años otra vez…]",
   "audio": "voz de entrevista + música suave",
   "transicion_entrada": "corte"
  },
  {
   "n": 7,
   "inicio": 22.42,
   "fin": 24.33,
   "dur": 1.91,
   "imagen": "montaña nevada con persona",
   "camara": "quieta",
   "texto_en_pantalla": "[subtítulos: imagina que alguien te ofrece cambiar tu vida por tener 25 años otra vez…]",
   "audio": "voz de entrevista + música suave",
   "transicion_entrada": "corte"
  },
  {
   "n": 8,
   "inicio": 24.33,
   "fin": 27.0,
   "dur": 2.67,
   "imagen": "persona caminando hacia montañas",
   "camara": "quieta",
   "texto_en_pantalla": "[subtítulos: imagina que alguien te ofrece cambiar tu vida por tener 25 años otra vez…]",
   "audio": "voz de entrevista + música suave",
   "transicion_entrada": "corte"
  },
  {
   "n": 9,
   "inicio": 27.0,
   "fin": 28.92,
   "dur": 1.92,
   "imagen": "mano abierta sobre piedritas",
   "camara": "quieta",
   "texto_en_pantalla": "[subtítulos: imagina que alguien te ofrece cambiar tu vida por tener 25 años otra vez…]",
   "audio": "voz de entrevista + música suave",
   "transicion_entrada": "corte"
  },
  {
   "n": 10,
   "inicio": 28.92,
   "fin": 32.5,
   "dur": 3.58,
   "imagen": "flores rojas y montaña",
   "camara": "quieta",
   "texto_en_pantalla": "[subtítulos: imagina que alguien te ofrece cambiar tu vida por tener 25 años otra vez…]",
   "audio": "voz de entrevista + música suave",
   "transicion_entrada": "corte"
  },
  {
   "n": 11,
   "inicio": 32.5,
   "fin": 34.33,
   "dur": 1.83,
   "imagen": "persona de espaldas frente a montaña",
   "camara": "quieta",
   "texto_en_pantalla": "[subtítulos: imagina que alguien te ofrece cambiar tu vida por tener 25 años otra vez…]",
   "audio": "voz de entrevista + música suave",
   "transicion_entrada": "corte"
  },
  {
   "n": 12,
   "inicio": 34.33,
   "fin": 35.92,
   "dur": 1.59,
   "imagen": "montaña con nubes",
   "camara": "quieta",
   "texto_en_pantalla": "[subtítulos: imagina que alguien te ofrece cambiar tu vida por tener 25 años otra vez…]",
   "audio": "voz de entrevista + música suave",
   "transicion_entrada": "corte"
  },
  {
   "n": 13,
   "inicio": 35.92,
   "fin": 38.33,
   "dur": 2.41,
   "imagen": "árboles barridos (látigo)",
   "camara": "paneo látigo",
   "texto_en_pantalla": "[subtítulos: imagina que alguien te ofrece cambiar tu vida por tener 25 años otra vez…]",
   "audio": "voz de entrevista + música suave",
   "transicion_entrada": "corte"
  },
  {
   "n": 14,
   "inicio": 38.33,
   "fin": 40.33,
   "dur": 2.0,
   "imagen": "árboles barridos (látigo)",
   "camara": "paneo látigo",
   "texto_en_pantalla": "[subtítulos: imagina que alguien te ofrece cambiar tu vida por tener 25 años otra vez…]",
   "audio": "voz de entrevista + música suave",
   "transicion_entrada": "corte"
  },
  {
   "n": 15,
   "inicio": 40.33,
   "fin": 42.52,
   "dur": 2.19,
   "imagen": "negro",
   "camara": "—",
   "texto_en_pantalla": null,
   "audio": "cola",
   "transicion_entrada": "corte"
  }
 ]
}
```
