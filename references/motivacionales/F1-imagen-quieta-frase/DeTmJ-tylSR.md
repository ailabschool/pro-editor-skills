# F1-imagen-quieta-frase · DeTmJ-tylSR
- Enlace: https://www.instagram.com/reel/DeTmJ-tylSR/
- Nota del encargo: naturaleza entre barras, serif pequena a los lados
- Duración: None s · Vistas: None · Likes: 97790

## Diagnóstico


- Duración: 12.2 s · 2160x1216 a 60.0 fps · formato: banda horizontal 16:9 (entre barras en 9:16)
- Planos: 1 · duración media 12.15 s (cortes por detección de escena + revisión visual)
- Gancho 0–3 s: «por si nadie te lo ha dicho hoy» en el cuadro 0, abajo a la izquierda, con voz suave.
- Desarrollo: las palabras del elogio van apareciendo alrededor de la flor; luego dos bloques laterales. Remate: tu sonrisa le alegra el día a otros.
- Texto: serif minúsculas, ≈3 % del alto, blanco cálido #F4F1EA, posiciones alrededor del sujeto, entra con fundido sincronizado a la voz.
- Imagen: toma única macro, fondo oscuro, sin movimiento de cámara; verdes profundos y un acento rosa.
- Sonido: voz cálida en primer plano (armónico 0.55), música muy baja.
- Por qué funciona: cumplido directo; se manda a alguien para alegrarle el día.
- Copiable: texto que orbita al sujeto, fórmula de cumplido. No copiable: el texto literal completo.
- Sub-variante: **banda horizontal + palabras alrededor del sujeto** (modo de texto `orbita`).

## Técnicas

```json
{
 "video": "DeTmJ-tylSR",
 "familia": "F1-imagen-quieta-frase",
 "techniques": [
  {
   "nombre": "palabras alrededor del sujeto",
   "categoria": "texto",
   "t_inicio": 3.0,
   "t_fin": 6.6,
   "descripcion": "Cada palabra aparece en un punto distinto alrededor de la flor (arriba, izquierda, derecha, abajo) y la frase se arma en círculo.",
   "como_replicar": "Serif (Lora/EB Garamond) ≈3 % del alto, blanco #F4F1EA; cada palabra entra con fundido de 6 cuadros al ritmo de la voz; posiciones a 15–25 % del ancho alrededor del sujeto.",
   "copiable": true
  },
  {
   "nombre": "en caso de que nadie te lo haya dicho",
   "categoria": "estructura",
   "t_inicio": 0,
   "t_fin": 12.2,
   "descripcion": "Fórmula de cumplido directo en 2.ª persona; gancho de cuidado.",
   "como_replicar": "Frase 1 condicional («por si nadie te lo dijo hoy»), frase 2 elogio, frase 3 consecuencia en otros.",
   "copiable": true
  },
  {
   "nombre": "macro con mucho negro",
   "categoria": "imagen",
   "t_inicio": 0,
   "t_fin": 12.2,
   "descripcion": "Sujeto pequeño y brillante en fondo oscuro: espacio negativo para el texto.",
   "como_replicar": "Sujeto ≤15 % del cuadro, fondo −2 EV con bokeh; texto vive en el negro.",
   "copiable": true
  }
 ]
}
```

## EDL

```json
{
 "video": "DeTmJ-tylSR",
 "duracion_s": 12.15,
 "resolucion": "2160x1216",
 "fps": 60.0,
 "formato": "banda horizontal 16:9 (entre barras en 9:16)",
 "planos": [
  {
   "n": 1,
   "inicio": 0.0,
   "fin": 12.15,
   "dur": 12.15,
   "imagen": "flor rosa de mimosa sobre fondo verde oscuro desenfocado",
   "camara": "trípode, quieta (macro), la flor se mece",
   "texto_en_pantalla": "[palabras sueltas alrededor de la flor que completan el elogio]",
   "audio": "voz suave leyendo el texto + música tenue",
   "transicion_entrada": "inicio en el cuadro 0"
  }
 ]
}
```
