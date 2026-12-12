# F1-imagen-quieta-frase · DePlLtas3AL
- Enlace: https://www.instagram.com/reel/DePlLtas3AL/
- Nota del encargo: agua oscura, texto en espanol
- Duración: None s · Vistas: None · Likes: 90830

## Diagnóstico


- Duración: 11.7 s · 1440x2560 a 30.0 fps · formato: 9:16 completo
- Planos: 1 · duración media 11.67 s (cortes por detección de escena + revisión visual)
- Gancho 0–3 s: frase completa legible en el cuadro 0, manuscrita amarilla sobre mar oscuro; nada más compite.
- Desarrollo/remate: no hay; el reel es la frase. Se vuelve a leer (loop de 11.7 s).
- Texto: manuscrita tipo marcador, ≈2.5 % de alto por línea, amarillo #F2E04B, 4 líneas centradas (y≈42 %), fija.
- Imagen: toma única de agua gris azulada, sin grano añadido, desaturada; espacio negativo total.
- Sonido: música suave continua; sin voz ni efectos.
- Por qué funciona: confesión de gratitud que muchos sienten («ya vivo lo que antes soñaba»); se manda con «esto».
- Copiable: toma única + manuscrita amarilla + confesión antes/ahora. No copiable: la frase exacta.
- Sub-variante: **9:16 completo + frase fija manuscrita** (preset `vertical-frase-fija`, fuente manuscrita).

## Técnicas

```json
{
 "video": "DePlLtas3AL",
 "familia": "F1-imagen-quieta-frase",
 "techniques": [
  {
   "nombre": "toma única de agua",
   "categoria": "imagen",
   "t_inicio": 0,
   "t_fin": 11.67,
   "descripcion": "Un solo plano de mar oscuro llena el cuadro; su movimiento es el único ritmo.",
   "como_replicar": "Toma fija 10–15 s de agua o textura natural, desaturada (−50 %), exposición −0.5 EV.",
   "copiable": true
  },
  {
   "nombre": "manuscrita amarilla de 4 líneas",
   "categoria": "texto",
   "t_inicio": 0,
   "t_fin": 11.67,
   "descripcion": "Frase-confesión en 4 líneas manuscritas, centradas un poco arriba del centro, fija todo el video.",
   "como_replicar": "Caveat/manuscrita 60–70 px (≈2.5 % alto), #F2E04B, interlineado 1.3, centro x, y≈42 %; sin animación.",
   "copiable": true
  },
  {
   "nombre": "confesión en primera persona",
   "categoria": "estructura",
   "t_inicio": 0,
   "t_fin": 11.67,
   "descripcion": "Texto tipo nota del celular: «a veces se me olvida que ya vivo lo que antes quería». Se lee en 4 s y el resto es para releer.",
   "como_replicar": "Una oración de 12–16 palabras que cambia de perspectiva (antes/ahora). Duración = 2.5× el tiempo de lectura.",
   "copiable": true
  }
 ]
}
```

## EDL

```json
{
 "video": "DePlLtas3AL",
 "duracion_s": 11.67,
 "resolucion": "1440x2560",
 "fps": 30.0,
 "formato": "9:16 completo",
 "planos": [
  {
   "n": 1,
   "inicio": 0.0,
   "fin": 11.67,
   "dur": 11.67,
   "imagen": "superficie de mar oscuro, gris azulado, oleaje fino",
   "camara": "quieta (toma continua)",
   "texto_en_pantalla": "A veces se me olvida",
   "audio": "canción/música tonal suave, sin voz hablada",
   "transicion_entrada": "inicio en el cuadro 0"
  }
 ]
}
```
