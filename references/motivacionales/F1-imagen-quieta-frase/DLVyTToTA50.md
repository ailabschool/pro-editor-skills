# F1-imagen-quieta-frase · DLVyTToTA50
- Enlace: https://www.instagram.com/reel/DLVyTToTA50/
- Nota del encargo: luz moteada en paredes
- Duración: None s · Vistas: None · Likes: 1209278

## Diagnóstico


- Duración: 8.3 s · 1080x1920 a 30.0 fps · formato: 9:16 completo
- Planos: 7 · duración media 1.19 s (cortes por detección de escena + revisión visual)
- Gancho 0–3 s: luz moteada en pared (algo que todos han visto) + frase «fan de esto, como se llame» desde el cuadro 0.
- Desarrollo: interior → puerta → manos al sol → camino → mar. Remate: el plano abierto del mar. Loop natural de 8 s.
- Texto: serif fina, minúsculas, ≈1.7 % de alto, blanco, tercio superior (y≈15 %), fija.
- Imagen: celular vertical, quieta, color natural cálido, sin grano añadido; mucho espacio negativo (pared blanca).
- Sonido: canción suave; cortes regulares (~1.2 s) al pulso.
- Por qué funciona: nombra una sensación sin nombre; la gente contesta «se llama komorebi» (comentarios) y lo comparte con quien comparte ese gusto.
- Copiable: frase-pregunta implícita («¿cómo se llama esto?»), escala creciente, ritmo parejo. No copiable: la canción.
- Sub-variante: **9:16 completo + frase fija diminuta** (preset `vertical-frase-fija`).

## Técnicas

```json
{
 "video": "DLVyTToTA50",
 "familia": "F1-imagen-quieta-frase",
 "techniques": [
  {
   "nombre": "frase serif diminuta arriba",
   "categoria": "texto",
   "t_inicio": 0,
   "t_fin": 8.34,
   "descripcion": "Serif fina, minúsculas, muy pequeña en el tercio superior; deja la luz como protagonista.",
   "como_replicar": "Serif tipo Garamond/Lora 30–34 px (≈1.7 % del alto), blanco #FFFFFF 90 %, y≈15 % del alto, centrada, fija.",
   "copiable": true
  },
  {
   "nombre": "cortes regulares de 1.2 s",
   "categoria": "ritmo",
   "t_inicio": 0,
   "t_fin": 8.34,
   "descripcion": "Siete planos casi iguales en duración, como metrónomo lento sobre la música.",
   "como_replicar": "Duración por plano 1.1–1.3 s; corta en tiempos fuertes cada 2 beats (~100 BPM).",
   "copiable": true
  },
  {
   "nombre": "de lo doméstico a lo abierto",
   "categoria": "estructura",
   "t_inicio": 0,
   "t_fin": 8.34,
   "descripcion": "Empieza en la pared de la casa y termina en el mar: la misma luz crece de escala.",
   "como_replicar": "Ordena planos de interior→umbral→calle→paisaje.",
   "copiable": true
  }
 ]
}
```

## EDL

```json
{
 "video": "DLVyTToTA50",
 "duracion_s": 8.34,
 "resolucion": "1080x1920",
 "fps": 30.0,
 "formato": "9:16 completo",
 "planos": [
  {
   "n": 1,
   "inicio": 0.0,
   "fin": 1.07,
   "dur": 1.07,
   "imagen": "mancha de luz de sol en pared blanca",
   "camara": "quieta (celular)",
   "texto_en_pantalla": "a big fan of whatever this is called",
   "audio": "canción/música suave tonal; cortes cada ~1.2 s",
   "transicion_entrada": "inicio en el cuadro 0"
  },
  {
   "n": 2,
   "inicio": 1.07,
   "fin": 2.33,
   "dur": 1.26,
   "imagen": "pared con apagador y luz moteada de ventana",
   "camara": "quieta",
   "texto_en_pantalla": "a big fan of whatever this is called",
   "audio": "canción/música suave tonal; cortes cada ~1.2 s",
   "transicion_entrada": "corte"
  },
  {
   "n": 3,
   "inicio": 2.33,
   "fin": 3.5,
   "dur": 1.17,
   "imagen": "marco de puerta con luz moteada",
   "camara": "quieta",
   "texto_en_pantalla": "a big fan of whatever this is called",
   "audio": "canción/música suave tonal; cortes cada ~1.2 s",
   "transicion_entrada": "corte"
  },
  {
   "n": 4,
   "inicio": 3.5,
   "fin": 4.73,
   "dur": 1.23,
   "imagen": "mismo pasillo, más cerca",
   "camara": "quieta",
   "texto_en_pantalla": "a big fan of whatever this is called",
   "audio": "canción/música suave tonal; cortes cada ~1.2 s",
   "transicion_entrada": "corte"
  },
  {
   "n": 5,
   "inicio": 4.73,
   "fin": 5.87,
   "dur": 1.14,
   "imagen": "luz dorada sobre piedra; manga a cuadros y suéter rojo",
   "camara": "handheld",
   "texto_en_pantalla": "a big fan of whatever this is called",
   "audio": "canción/música suave tonal; cortes cada ~1.2 s",
   "transicion_entrada": "corte"
  },
  {
   "n": 6,
   "inicio": 5.87,
   "fin": 7.13,
   "dur": 1.26,
   "imagen": "camino arbolado con sombras",
   "camara": "handheld",
   "texto_en_pantalla": "a big fan of whatever this is called",
   "audio": "canción/música suave tonal; cortes cada ~1.2 s",
   "transicion_entrada": "corte"
  },
  {
   "n": 7,
   "inicio": 7.13,
   "fin": 8.34,
   "dur": 1.21,
   "imagen": "orilla de mar con rayos entre nubes",
   "camara": "handheld",
   "texto_en_pantalla": "a big fan of whatever this is called",
   "audio": "canción/música suave tonal; cortes cada ~1.2 s",
   "transicion_entrada": "corte"
  }
 ]
}
```
