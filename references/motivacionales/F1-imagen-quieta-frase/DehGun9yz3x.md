# F1-imagen-quieta-frase · DehGun9yz3x
- Enlace: https://www.instagram.com/reel/DehGun9yz3x/
- Nota del encargo: sombras de hojas, quietud domestica
- Duración: None s · Vistas: None · Likes: 509517

## Diagnóstico


- Duración: 19.5 s · 1348x1078 a 23.98 fps · formato: banda horizontal 5:4 (entre barras en 9:16)
- Planos: 7 · duración media 2.79 s (cortes por detección de escena + revisión visual)
- Gancho 0–3 s: sombras que se mueven solas sobre una banca; ninguna palabra. Funciona por calma y textura (riesgo: poco gancho para quien no sigue la cuenta).
- Desarrollo: siete planos fijos de ~3 s, cada uno una superficie distinta; remate: el sol en estrella entre las hojas y la oscuridad.
- Texto: ninguno.
- Imagen: trípode, 5:4, color cálido natural, ligera desaturación; espacio negativo en muros.
- Sonido: pieza tonal con timbre de campanitas, constante; sin voz ni efectos.
- Por qué funciona: ASMR visual; se manda a quien «necesita calmarse». 509 k likes con cero texto.
- Copiable: planos fijos de sombras + sonido de carillón. No copiable: la pieza musical.
- Sub-variante: **sin texto / ambiente** (preset `ambiente-sin-texto`).

## Técnicas

```json
{
 "video": "DehGun9yz3x",
 "familia": "F1-imagen-quieta-frase",
 "techniques": [
  {
   "nombre": "sin texto, la frase va en el pie",
   "categoria": "estructura",
   "t_inicio": 0,
   "t_fin": 19.5,
   "descripcion": "No hay texto en pantalla: la idea (hojas como campanitas) está en el caption; el video es pura contemplación.",
   "como_replicar": "Deja el cuadro limpio; escribe la frase en el caption de 3–5 palabras.",
   "copiable": true
  },
  {
   "nombre": "trípode y sombras vivas",
   "categoria": "imagen",
   "t_inicio": 0,
   "t_fin": 19.5,
   "descripcion": "Cámara fija; lo único que se mueve son las sombras de las hojas por el viento.",
   "como_replicar": "Planos fijos de ~3 s; exposición para altas luces; nada de movimiento de cámara.",
   "copiable": true
  },
  {
   "nombre": "sonido que reinterpreta la imagen",
   "categoria": "sonido",
   "t_inicio": 0,
   "t_fin": 19.5,
   "descripcion": "El audio tonal (campanitas) hace que el movimiento de sombras se «oiga».",
   "como_replicar": "Pad + campanitas aleatorias (pentatónica, decaimiento 2–4 s) a −20 dBFS; sin percusión.",
   "copiable": true
  }
 ]
}
```

## EDL

```json
{
 "video": "DehGun9yz3x",
 "duracion_s": 19.53,
 "resolucion": "1348x1078",
 "fps": 23.98,
 "formato": "banda horizontal 5:4 (entre barras en 9:16)",
 "planos": [
  {
   "n": 1,
   "inicio": 0.0,
   "fin": 3.21,
   "dur": 3.21,
   "imagen": "banca de concreto con sombras de hojas",
   "camara": "trípode, quieta",
   "texto_en_pantalla": null,
   "audio": "pieza tonal tipo campanitas/carillón (armónico 0.99), sin voz; nivel parejo",
   "transicion_entrada": "inicio en el cuadro 0"
  },
  {
   "n": 2,
   "inicio": 3.21,
   "fin": 6.13,
   "dur": 2.92,
   "imagen": "montón de ladrillos y tierra con sombras moviéndose",
   "camara": "trípode",
   "texto_en_pantalla": null,
   "audio": "pieza tonal tipo campanitas/carillón (armónico 0.99), sin voz; nivel parejo",
   "transicion_entrada": "corte"
  },
  {
   "n": 3,
   "inicio": 6.13,
   "fin": 9.01,
   "dur": 2.88,
   "imagen": "piso de tierra con pétalos y sombras",
   "camara": "trípode",
   "texto_en_pantalla": null,
   "audio": "pieza tonal tipo campanitas/carillón (armónico 0.99), sin voz; nivel parejo",
   "transicion_entrada": "corte"
  },
  {
   "n": 4,
   "inicio": 9.01,
   "fin": 11.93,
   "dur": 2.92,
   "imagen": "pared/puertas doradas con sombras de hojas",
   "camara": "trípode",
   "texto_en_pantalla": null,
   "audio": "pieza tonal tipo campanitas/carillón (armónico 0.99), sin voz; nivel parejo",
   "transicion_entrada": "corte"
  },
  {
   "n": 5,
   "inicio": 11.93,
   "fin": 14.6,
   "dur": 2.67,
   "imagen": "panel de piedra labrada",
   "camara": "trípode",
   "texto_en_pantalla": null,
   "audio": "pieza tonal tipo campanitas/carillón (armónico 0.99), sin voz; nivel parejo",
   "transicion_entrada": "corte"
  },
  {
   "n": 6,
   "inicio": 14.6,
   "fin": 16.1,
   "dur": 1.5,
   "imagen": "flor de plumeria sobre tierra",
   "camara": "trípode",
   "texto_en_pantalla": null,
   "audio": "pieza tonal tipo campanitas/carillón (armónico 0.99), sin voz; nivel parejo",
   "transicion_entrada": "corte"
  },
  {
   "n": 7,
   "inicio": 16.1,
   "fin": 19.53,
   "dur": 3.43,
   "imagen": "copa de árboles a contraluz, sol en estrella y luego hojas oscuras",
   "camara": "trípode",
   "texto_en_pantalla": null,
   "audio": "pieza tonal tipo campanitas/carillón (armónico 0.99), sin voz; nivel parejo",
   "transicion_entrada": "corte"
  }
 ]
}
```
