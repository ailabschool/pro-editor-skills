# F3-simbolo-match-cut · DdWX9WJzTIM
- Enlace: https://www.instagram.com/reel/DdWX9WJzTIM/
- Nota del encargo: cenital minimalista de cafe, luz calida y grano
- Duración: None s · Vistas: None · Likes: 264587

## Diagnóstico

- Duración 14.1 s · 1916×1078 (16:9, en IG con barras) · 30 fps · 5 planos (4 estados de stop-motion de ~0.5 s + 1 plano de 12 s).
- Gancho 0–3 s: taza con leche que en 2 s se convierte en café con hielo (stop-motion), luego entra la música con el reproductor.
- Desarrollo: plano contemplativo de 12 s; los hielos giran, la barra del reproductor avanza. Remate: ninguno; es «ambiente», funciona como loop.
- Texto: solo la interfaz de reproductor (título de la canción) abajo a la izquierda, sans pequeña blanca.
- Imagen: cenital, mesa oscura con viñeta y grano, luz cálida lateral, taza azul esmaltada como acento; audífonos con cable en lazo.
- Sonido: −17.1 LUFS (más bajo que el resto); ~2 s de casi silencio y luego una canción conocida.
- Por qué funciona: estética «momento con mi canción favorita»; se manda a quien comparte el gusto musical.
- Copiable: preparación del objeto en stop-motion, entrada de música con el corte, composición con espacio negativo. Sirve de base para el plano cenital de café (latte art → logotipo).
- No copiable: la canción, la interfaz de una app real (diseñar una propia, genérica), marca de los audífonos.

## Técnicas

```json
{
 "video": "DdWX9WJzTIM",
 "familia": "F3",
 "techniques": [
  {
   "nombre": "preparación en stop-motion",
   "categoria": "estructura",
   "t_inicio": 0.0,
   "t_fin": 2.13,
   "descripcion": "La misma taza cambia de estado cada ~0.5 s (leche → espresso → crema → hielo): micro-historia de un objeto.",
   "como_replicar": "4 estados × 0.5 s, mismo encuadre exacto, corte seco en el golpe.",
   "copiable": true
  },
  {
   "nombre": "reproductor como texto",
   "categoria": "texto",
   "t_inicio": 2.13,
   "t_fin": 14.1,
   "descripcion": "En vez de frase, una interfaz de reproductor musical falsa dice qué suena: el texto es la canción.",
   "como_replicar": "Tarjeta UI blanca semitransparente abajo a la izquierda: título 1.6 % del alto, barra de progreso que avanza en tiempo real, 5 iconos.",
   "copiable": true
  },
  {
   "nombre": "símbolo descentrado con espacio negativo",
   "categoria": "imagen",
   "t_inicio": 0.0,
   "t_fin": 14.1,
   "descripcion": "Taza a la derecha, mitad izquierda vacía (después la ocupan audífonos y UI): composición editorial.",
   "como_replicar": "Objeto en el tercio derecho, 30 % del alto; el resto, superficie con viñeta.",
   "copiable": true
  },
  {
   "nombre": "look cálido con grano",
   "categoria": "color",
   "t_inicio": 0.0,
   "t_fin": 14.1,
   "descripcion": "Mesa gris verdosa, luz cálida de un lado, viñeta fuerte y grano fino.",
   "como_replicar": "Viñeta 35–45 %, grano 4–6 %, balance cálido +8 en rojo, negros levantados.",
   "copiable": true
  },
  {
   "nombre": "la música entra con el plano abierto",
   "categoria": "sonido",
   "t_inicio": 2.13,
   "t_fin": 14.1,
   "descripcion": "Los primeros 2 s son casi silencio; la canción entra justo cuando aparece el reproductor.",
   "como_replicar": "Música a 0 hasta el corte; entrada en seco en el primer tiempo de la canción.",
   "copiable": true
  }
 ]
}
```

## EDL

```json
{
 "video": "DdWX9WJzTIM",
 "duracion_s": 14.1,
 "resolucion": "1916x1078",
 "fps": 30,
 "formato": "16:9 horizontal (en IG con barras)",
 "planos": [
  {
   "n": 1,
   "inicio": 0,
   "fin": 0.53,
   "dur": 0.53,
   "imagen": "taza azul esmaltada cenital con leche, a la derecha del cuadro sobre mesa oscura con viñeta cálida",
   "camara": "cenital fija",
   "texto_en_pantalla": null,
   "audio": "silencio/ambiente",
   "transicion_entrada": "inicio en frío"
  },
  {
   "n": 2,
   "inicio": 0.53,
   "fin": 1.0,
   "dur": 0.47,
   "imagen": "misma taza: entra el espresso (stop-motion)",
   "camara": "cenital fija",
   "texto_en_pantalla": null,
   "audio": "ambiente",
   "transicion_entrada": "corte de estado"
  },
  {
   "n": 3,
   "inicio": 1.0,
   "fin": 1.6,
   "dur": 0.6,
   "imagen": "café con crema",
   "camara": "cenital fija",
   "texto_en_pantalla": null,
   "audio": "ambiente",
   "transicion_entrada": "corte de estado"
  },
  {
   "n": 4,
   "inicio": 1.6,
   "fin": 2.13,
   "dur": 0.53,
   "imagen": "hielos dentro del café",
   "camara": "cenital fija",
   "texto_en_pantalla": null,
   "audio": "ambiente",
   "transicion_entrada": "corte de estado"
  },
  {
   "n": 5,
   "inicio": 2.13,
   "fin": 14.1,
   "dur": 11.97,
   "imagen": "plano abierto: taza con hielos que giran + audífonos con cable en lazo + interfaz de reproductor de música abajo a la izquierda (título de la canción, barra de progreso, botones)",
   "camara": "cenital fija",
   "texto_en_pantalla": "interfaz de reproductor (título de canción)",
   "audio": "canción de rock acústico conocida (con derechos), entra con el plano abierto",
   "transicion_entrada": "corte con entrada de música"
  }
 ]
}
```
