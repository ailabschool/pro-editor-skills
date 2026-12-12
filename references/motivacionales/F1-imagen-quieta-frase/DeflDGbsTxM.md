# F1-imagen-quieta-frase · DeflDGbsTxM
- Enlace: https://www.instagram.com/reel/DeflDGbsTxM/
- Nota del encargo: banda horizontal entre barras negras
- Duración: None s · Vistas: None · Likes: 130197

## Diagnóstico


- Duración: 33.4 s · 1440x1080 a 24.0 fps · formato: banda horizontal 4:3 (entre barras en 9:16)
- Planos: 11 · duración media 3.03 s (cortes por detección de escena + revisión visual)
- Gancho 0–3 s: tesis completa dicha y escrita palabra por palabra sobre una persona frente a la bahía.
- Desarrollo: tres condicionales (cumbre/llegar/vivirlo) con paisajes que los ilustran (lluvia, retraso, casa de campaña). Reenganche a los ~10 s con «pero si la meta…». Remate: dato (casi nadie regresa decepcionado) + imperativo de 2 palabras.
- Texto: redondeada casual amarilla #F2E24A, ≈3 % de alto, palabra por palabra sincronizada a la voz, posiciones libres sobre el cielo/pasto.
- Imagen: 4:3, paisajes verdes saturados, cámara casi siempre quieta, algún travelling; color natural vivo.
- Sonido: voz cercana al frente; música baja continua.
- Por qué funciona: reencuadre de frustración en viaje; se manda al amigo de viajes.
- Copiable: subtítulo cinético, estructura de condicionales. No copiable: el guion exacto y las tomas.
- Sub-variante: **banda horizontal + voz + subtítulo cinético** (modo `cinetico`). Nota: no es «banda entre barras» dentro del archivo; el archivo es 4:3 y la app lo muestra entre barras.

## Técnicas

```json
{
 "video": "DeflDGbsTxM",
 "familia": "F1-imagen-quieta-frase",
 "techniques": [
  {
   "nombre": "subtítulo cinético palabra por palabra",
   "categoria": "texto",
   "t_inicio": 0,
   "t_fin": 33.4,
   "descripcion": "Cada palabra aparece justo cuando se dice y se queda hasta completar la frase; las palabras se acomodan libres sobre el paisaje, con ligera inclinación.",
   "como_replicar": "Fuente redondeada casual (tipo Comic Neue/Gaegu) ≈3 % alto, amarillo #F2E24A con sombra 50 %; aparición por corte duro en el inicio de cada palabra (tiempos de whisper); rotación ±4°.",
   "copiable": true
  },
  {
   "nombre": "si la meta es X / si la meta es Y",
   "categoria": "estructura",
   "t_inicio": 3.38,
   "t_fin": 24.3,
   "descripcion": "Paralelismo de tres condicionales y un giro («pero si la meta es solo vivirlo…»).",
   "como_replicar": "Tres frases con la misma plantilla + giro en la 4.ª; remate imperativo de 1–2 palabras.",
   "copiable": true
  },
  {
   "nombre": "remate imperativo grande",
   "categoria": "texto",
   "t_inicio": 30.71,
   "t_fin": 33.4,
   "descripcion": "El cierre son dos palabras imperativas, el doble de grandes.",
   "como_replicar": "Escala ×2, centrado, aparición palabra por palabra con 0.5 s entre ellas.",
   "copiable": true
  }
 ]
}
```

## EDL

```json
{
 "video": "DeflDGbsTxM",
 "duracion_s": 33.37,
 "resolucion": "1440x1080",
 "fps": 24.0,
 "formato": "banda horizontal 4:3 (entre barras en 9:16)",
 "planos": [
  {
   "n": 1,
   "inicio": 0.0,
   "fin": 3.38,
   "dur": 3.38,
   "imagen": "persona sentada sobre colina frente a bahía",
   "camara": "quieta",
   "texto_en_pantalla": "Everything is a win when the goal is to experience.",
   "audio": "voz masculina reflexiva en primer plano + música suave",
   "transicion_entrada": "inicio en el cuadro 0"
  },
  {
   "n": 2,
   "inicio": 3.38,
   "fin": 7.08,
   "dur": 3.7,
   "imagen": "persona de pie con brazos arriba bajo lluvia, colina verde",
   "camara": "quieta",
   "texto_en_pantalla": "[frases de la voz palabra por palabra: la meta cambia cómo vives la lluvia, el retraso, el error]",
   "audio": "voz masculina reflexiva en primer plano + música suave",
   "transicion_entrada": "corte"
  },
  {
   "n": 3,
   "inicio": 7.08,
   "fin": 10.08,
   "dur": 3.0,
   "imagen": "valle con niebla",
   "camara": "travelling lento",
   "texto_en_pantalla": "[frases de la voz palabra por palabra: la meta cambia cómo vives la lluvia, el retraso, el error]",
   "audio": "voz masculina reflexiva en primer plano + música suave",
   "transicion_entrada": "corte"
  },
  {
   "n": 4,
   "inicio": 10.08,
   "fin": 13.38,
   "dur": 3.3,
   "imagen": "sendero con banca y cielo dramático",
   "camara": "quieta",
   "texto_en_pantalla": "[frases de la voz palabra por palabra: la meta cambia cómo vives la lluvia, el retraso, el error]",
   "audio": "voz masculina reflexiva en primer plano + música suave",
   "transicion_entrada": "corte"
  },
  {
   "n": 5,
   "inicio": 13.38,
   "fin": 17.54,
   "dur": 4.16,
   "imagen": "persona mirando la bahía desde arriba",
   "camara": "quieta",
   "texto_en_pantalla": "[frases de la voz palabra por palabra: la meta cambia cómo vives la lluvia, el retraso, el error]",
   "audio": "voz masculina reflexiva en primer plano + música suave",
   "transicion_entrada": "corte"
  },
  {
   "n": 6,
   "inicio": 17.54,
   "fin": 20.0,
   "dur": 2.46,
   "imagen": "casas de colores frente al puerto",
   "camara": "quieta",
   "texto_en_pantalla": "[frases de la voz palabra por palabra: la meta cambia cómo vives la lluvia, el retraso, el error]",
   "audio": "voz masculina reflexiva en primer plano + música suave",
   "transicion_entrada": "corte"
  },
  {
   "n": 7,
   "inicio": 20.0,
   "fin": 21.67,
   "dur": 1.67,
   "imagen": "casa de campaña en el pasto",
   "camara": "quieta",
   "texto_en_pantalla": "[frases de la voz palabra por palabra: la meta cambia cómo vives la lluvia, el retraso, el error]",
   "audio": "voz masculina reflexiva en primer plano + música suave",
   "transicion_entrada": "corte"
  },
  {
   "n": 8,
   "inicio": 21.67,
   "fin": 24.29,
   "dur": 2.62,
   "imagen": "sendero de rocas",
   "camara": "quieta",
   "texto_en_pantalla": "[frases de la voz palabra por palabra: la meta cambia cómo vives la lluvia, el retraso, el error]",
   "audio": "voz masculina reflexiva en primer plano + música suave",
   "transicion_entrada": "corte"
  },
  {
   "n": 9,
   "inicio": 24.29,
   "fin": 28.21,
   "dur": 3.92,
   "imagen": "colinas con persona sentada",
   "camara": "quieta",
   "texto_en_pantalla": "[frases de la voz palabra por palabra: la meta cambia cómo vives la lluvia, el retraso, el error]",
   "audio": "voz masculina reflexiva en primer plano + música suave",
   "transicion_entrada": "corte"
  },
  {
   "n": 10,
   "inicio": 28.21,
   "fin": 30.71,
   "dur": 2.5,
   "imagen": "acantilados y mar",
   "camara": "aérea lenta",
   "texto_en_pantalla": "[frases de la voz palabra por palabra: la meta cambia cómo vives la lluvia, el retraso, el error]",
   "audio": "voz masculina reflexiva en primer plano + música suave",
   "transicion_entrada": "corte"
  },
  {
   "n": 11,
   "inicio": 30.71,
   "fin": 33.37,
   "dur": 2.66,
   "imagen": "ladera verde con borrego",
   "camara": "quieta",
   "texto_en_pantalla": "[cierre en grande: ve, explora]",
   "audio": "voz masculina reflexiva en primer plano + música suave",
   "transicion_entrada": "corte"
  }
 ]
}
```
