# F1-imagen-quieta-frase · DGpkF3-RUE4
- Enlace: https://www.instagram.com/reel/DGpkF3-RUE4/
- Nota del encargo: vintage Super 8/16
- Duración: None s · Vistas: None · Likes: 282899

## Diagnóstico


- Duración: 8.6 s · 1080x1920 a 24.0 fps · formato: marco (ventanilla Super 8 de esquinas redondeadas sobre negro)
- Planos: 37 · duración media 0.23 s (cortes por detección de escena + revisión visual)
- Gancho 0–3 s: frase existencial pequeñita desde el cuadro 0 + ventanilla de película + cortes de 4–8 cuadros. La pregunta implícita («¿cuál es el sentido de la vida?») la contesta el montaje: vivir, tocar, mirar.
- Desarrollo: rimas visuales (ojos, manos, agua, arena, pintura). No hay remate textual; el remate es el loop (vuelve a las manos bajo el agua).
- Texto: monoespaciada/manuscrita fina, minúsculas, ≈1.2 % de alto, blanco #EDEDED, centro de la ventanilla, fija, sin entrada ni salida.
- Imagen: ventanilla Super 8 de esquinas redondeadas sobre negro; B/N + color cálido; grano grueso, halación, flicker. Sin movimientos de cámara marcados.
- Sonido: instrumental grave y lento, sin voz ni efectos; los cortes no van a golpe, van a un pulso de corcheas.
- Por qué funciona: lo manda quien «quiere vivir más intenso / filmar su vida»; promete estética + sentido en 8 s y se repite solo.
- Copiable: ventanilla, frase fija, ritmo de 4–8 cuadros, loop, receta de grano. No copiable: tomas del autor, grade comercial.
- Sub-variante: **marco Super 8 + montaje relámpago + frase fija** (preset `super8-relampago`).

## Técnicas

```json
{
 "video": "DGpkF3-RUE4",
 "familia": "F1-imagen-quieta-frase",
 "techniques": [
  {
   "nombre": "ventanilla Super 8 redondeada",
   "categoria": "imagen",
   "t_inicio": 0,
   "t_fin": 8.57,
   "descripcion": "La imagen 4:3 vive dentro de una ventanilla con esquinas muy redondeadas y bordes suaves sobre negro, como proyección de película casera.",
   "como_replicar": "Lienzo 1080×1920 negro; ventanilla ~950×770 px centrada (y≈575); radio de esquina ~45 px; borde con desenfoque 6–8 px y viñeta interior 20 %.",
   "copiable": true
  },
  {
   "nombre": "frase fija de principio a fin",
   "categoria": "texto",
   "t_inicio": 0,
   "t_fin": 8.57,
   "descripcion": "Una sola frase corta en minúsculas no cambia nunca; el montaje cambia debajo y la frase le da sentido a todo.",
   "como_replicar": "Fuente monoespaciada o manuscrita fina, 22–26 px (≈1.2 % de la altura), tracking +200, blanco #EDEDED al 85 %, centrada en la ventanilla; sin animación.",
   "copiable": true
  },
  {
   "nombre": "montaje relámpago de 4–8 cuadros",
   "categoria": "ritmo",
   "t_inicio": 0.5,
   "t_fin": 8.0,
   "descripcion": "Unos 37 planos de 0.17–0.33 s: macro, cuerpo, agua, naturaleza; alterna B/N y color cálido.",
   "como_replicar": "Cortes cada 4–8 cuadros a 24 fps; agrupar por rima visual (ojo→gota→anillo; manos→arena→pintura).",
   "copiable": true
  },
  {
   "nombre": "loop perfecto",
   "categoria": "estructura",
   "t_inicio": 8.0,
   "t_fin": 8.57,
   "descripcion": "El último plano repite el primero, así el reel se ve en bucle sin costura.",
   "como_replicar": "Usa el mismo plano 0.5 s al inicio y al final; corta la música en un punto que empate con el arranque.",
   "copiable": true
  },
  {
   "nombre": "look Super 8/16 mixto",
   "categoria": "color",
   "t_inicio": 0,
   "t_fin": 8.57,
   "descripcion": "Mezcla de B/N contrastado y color cálido con halación roja, grano grueso y flicker leve.",
   "como_replicar": "Grano 16 mm (σ≈0.06, tamaño 1.5 px), halación: blur 25 px de altas luces teñido #FF5A2A al 25 %, flicker ±3 % de brillo por cuadro, gate weave ±1.5 px.",
   "copiable": true
  },
  {
   "nombre": "material de terceros",
   "categoria": "imagen",
   "t_inicio": 0,
   "t_fin": 8.57,
   "descripcion": "Las tomas son del autor (Super 8, Super 16, cámara digital).",
   "como_replicar": "No copiar tomas; reproducir solo la técnica con material propio.",
   "copiable": false
  }
 ]
}
```

## EDL

```json
{
 "video": "DGpkF3-RUE4",
 "duracion_s": 8.57,
 "resolucion": "1080x1920",
 "fps": 24.0,
 "formato": "marco (ventanilla Super 8 de esquinas redondeadas sobre negro)",
 "planos": [
  {
   "n": 1,
   "inicio": 0.0,
   "fin": 0.5,
   "dur": 0.5,
   "imagen": "manos bajo el agua, contraluz de sol, B/N, dentro de marco Super 8 redondeado",
   "camara": "quieta / ligera deriva",
   "texto_en_pantalla": "the meaning of life",
   "audio": "música instrumental grave y lenta (centroide ~380 Hz), sin voz; mezcla a −14 LUFS",
   "transicion_entrada": "inicio en el cuadro 0"
  },
  {
   "n": 2,
   "inicio": 0.5,
   "fin": 1.33,
   "dur": 0.83,
   "imagen": "túnel/círculo negro granulado (macro)",
   "camara": "quieta o handheld leve (material de archivo propio)",
   "texto_en_pantalla": "the meaning of life",
   "audio": "música instrumental grave y lenta (centroide ~380 Hz), sin voz; mezcla a −14 LUFS",
   "transicion_entrada": "corte"
  },
  {
   "n": 3,
   "inicio": 1.33,
   "fin": 1.5,
   "dur": 0.17,
   "imagen": "ojo en macro",
   "camara": "quieta o handheld leve (material de archivo propio)",
   "texto_en_pantalla": "the meaning of life",
   "audio": "música instrumental grave y lenta (centroide ~380 Hz), sin voz; mezcla a −14 LUFS",
   "transicion_entrada": "corte"
  },
  {
   "n": 4,
   "inicio": 1.5,
   "fin": 1.67,
   "dur": 0.17,
   "imagen": "gota sobre hoja verde",
   "camara": "quieta o handheld leve (material de archivo propio)",
   "texto_en_pantalla": "the meaning of life",
   "audio": "música instrumental grave y lenta (centroide ~380 Hz), sin voz; mezcla a −14 LUFS",
   "transicion_entrada": "corte"
  },
  {
   "n": 5,
   "inicio": 1.67,
   "fin": 1.83,
   "dur": 0.16,
   "imagen": "mano con anillo, rojo",
   "camara": "quieta o handheld leve (material de archivo propio)",
   "texto_en_pantalla": "the meaning of life",
   "audio": "música instrumental grave y lenta (centroide ~380 Hz), sin voz; mezcla a −14 LUFS",
   "transicion_entrada": "corte"
  },
  {
   "n": 6,
   "inicio": 1.83,
   "fin": 2.0,
   "dur": 0.17,
   "imagen": "hombre saltando entre rocas contra cielo",
   "camara": "quieta o handheld leve (material de archivo propio)",
   "texto_en_pantalla": "the meaning of life",
   "audio": "música instrumental grave y lenta (centroide ~380 Hz), sin voz; mezcla a −14 LUFS",
   "transicion_entrada": "corte"
  },
  {
   "n": 7,
   "inicio": 2.0,
   "fin": 2.17,
   "dur": 0.17,
   "imagen": "cuerpo en B/N",
   "camara": "quieta o handheld leve (material de archivo propio)",
   "texto_en_pantalla": "the meaning of life",
   "audio": "música instrumental grave y lenta (centroide ~380 Hz), sin voz; mezcla a −14 LUFS",
   "transicion_entrada": "corte"
  },
  {
   "n": 8,
   "inicio": 2.17,
   "fin": 2.33,
   "dur": 0.16,
   "imagen": "nadador bajo el agua en alberca",
   "camara": "quieta o handheld leve (material de archivo propio)",
   "texto_en_pantalla": "the meaning of life",
   "audio": "música instrumental grave y lenta (centroide ~380 Hz), sin voz; mezcla a −14 LUFS",
   "transicion_entrada": "corte"
  },
  {
   "n": 9,
   "inicio": 2.33,
   "fin": 2.67,
   "dur": 0.34,
   "imagen": "surfista en B/N",
   "camara": "quieta o handheld leve (material de archivo propio)",
   "texto_en_pantalla": "the meaning of life",
   "audio": "música instrumental grave y lenta (centroide ~380 Hz), sin voz; mezcla a −14 LUFS",
   "transicion_entrada": "corte"
  },
  {
   "n": 10,
   "inicio": 2.67,
   "fin": 2.83,
   "dur": 0.16,
   "imagen": "mujer junto a ventana, interior",
   "camara": "quieta o handheld leve (material de archivo propio)",
   "texto_en_pantalla": "the meaning of life",
   "audio": "música instrumental grave y lenta (centroide ~380 Hz), sin voz; mezcla a −14 LUFS",
   "transicion_entrada": "corte"
  },
  {
   "n": 11,
   "inicio": 2.83,
   "fin": 3.0,
   "dur": 0.17,
   "imagen": "mano tocando flor de loto",
   "camara": "quieta o handheld leve (material de archivo propio)",
   "texto_en_pantalla": "the meaning of life",
   "audio": "música instrumental grave y lenta (centroide ~380 Hz), sin voz; mezcla a −14 LUFS",
   "transicion_entrada": "corte"
  },
  {
   "n": 12,
   "inicio": 3.0,
   "fin": 3.33,
   "dur": 0.33,
   "imagen": "collar plateado sobre negro",
   "camara": "quieta o handheld leve (material de archivo propio)",
   "texto_en_pantalla": "the meaning of life",
   "audio": "música instrumental grave y lenta (centroide ~380 Hz), sin voz; mezcla a −14 LUFS",
   "transicion_entrada": "corte"
  },
  {
   "n": 13,
   "inicio": 3.33,
   "fin": 3.5,
   "dur": 0.17,
   "imagen": "arena en B/N",
   "camara": "quieta o handheld leve (material de archivo propio)",
   "texto_en_pantalla": "the meaning of life",
   "audio": "música instrumental grave y lenta (centroide ~380 Hz), sin voz; mezcla a −14 LUFS",
   "transicion_entrada": "corte"
  },
  {
   "n": 14,
   "inicio": 3.5,
   "fin": 3.67,
   "dur": 0.17,
   "imagen": "dial de cámara de cine",
   "camara": "quieta o handheld leve (material de archivo propio)",
   "texto_en_pantalla": "the meaning of life",
   "audio": "música instrumental grave y lenta (centroide ~380 Hz), sin voz; mezcla a −14 LUFS",
   "transicion_entrada": "corte"
  },
  {
   "n": 15,
   "inicio": 3.67,
   "fin": 3.83,
   "dur": 0.16,
   "imagen": "copas de árboles desde abajo",
   "camara": "quieta o handheld leve (material de archivo propio)",
   "texto_en_pantalla": "the meaning of life",
   "audio": "música instrumental grave y lenta (centroide ~380 Hz), sin voz; mezcla a −14 LUFS",
   "transicion_entrada": "corte"
  },
  {
   "n": 16,
   "inicio": 3.83,
   "fin": 4.0,
   "dur": 0.17,
   "imagen": "vidrio a contraluz",
   "camara": "quieta o handheld leve (material de archivo propio)",
   "texto_en_pantalla": "the meaning of life",
   "audio": "música instrumental grave y lenta (centroide ~380 Hz), sin voz; mezcla a −14 LUFS",
   "transicion_entrada": "corte"
  },
  {
   "n": 17,
   "inicio": 4.0,
   "fin": 4.17,
   "dur": 0.17,
   "imagen": "mujer en dunas blancas",
   "camara": "quieta o handheld leve (material de archivo propio)",
   "texto_en_pantalla": "the meaning of life",
   "audio": "música instrumental grave y lenta (centroide ~380 Hz), sin voz; mezcla a −14 LUFS",
   "transicion_entrada": "corte"
  },
  {
   "n": 18,
   "inicio": 4.17,
   "fin": 4.5,
   "dur": 0.33,
   "imagen": "flores con abeja",
   "camara": "quieta o handheld leve (material de archivo propio)",
   "texto_en_pantalla": "the meaning of life",
   "audio": "música instrumental grave y lenta (centroide ~380 Hz), sin voz; mezcla a −14 LUFS",
   "transicion_entrada": "corte"
  },
  {
   "n": 19,
   "inicio": 4.5,
   "fin": 4.67,
   "dur": 0.17,
   "imagen": "perfil en sombra B/N",
   "camara": "quieta o handheld leve (material de archivo propio)",
   "texto_en_pantalla": "the meaning of life",
   "audio": "música instrumental grave y lenta (centroide ~380 Hz), sin voz; mezcla a −14 LUFS",
   "transicion_entrada": "corte"
  },
  {
   "n": 20,
   "inicio": 4.67,
   "fin": 4.83,
   "dur": 0.16,
   "imagen": "mujer entre hojas grandes",
   "camara": "quieta o handheld leve (material de archivo propio)",
   "texto_en_pantalla": "the meaning of life",
   "audio": "música instrumental grave y lenta (centroide ~380 Hz), sin voz; mezcla a −14 LUFS",
   "transicion_entrada": "corte"
  },
  {
   "n": 21,
   "inicio": 4.83,
   "fin": 5.0,
   "dur": 0.17,
   "imagen": "hombre saltando (repetición)",
   "camara": "quieta o handheld leve (material de archivo propio)",
   "texto_en_pantalla": "the meaning of life",
   "audio": "música instrumental grave y lenta (centroide ~380 Hz), sin voz; mezcla a −14 LUFS",
   "transicion_entrada": "corte"
  },
  {
   "n": 22,
   "inicio": 5.0,
   "fin": 5.17,
   "dur": 0.17,
   "imagen": "manos pintando",
   "camara": "quieta o handheld leve (material de archivo propio)",
   "texto_en_pantalla": "the meaning of life",
   "audio": "música instrumental grave y lenta (centroide ~380 Hz), sin voz; mezcla a −14 LUFS",
   "transicion_entrada": "corte"
  },
  {
   "n": 23,
   "inicio": 5.17,
   "fin": 5.33,
   "dur": 0.16,
   "imagen": "pintura azul en remolino",
   "camara": "quieta o handheld leve (material de archivo propio)",
   "texto_en_pantalla": "the meaning of life",
   "audio": "música instrumental grave y lenta (centroide ~380 Hz), sin voz; mezcla a −14 LUFS",
   "transicion_entrada": "corte"
  },
  {
   "n": 24,
   "inicio": 5.33,
   "fin": 5.5,
   "dur": 0.17,
   "imagen": "macro cálido de mano",
   "camara": "quieta o handheld leve (material de archivo propio)",
   "texto_en_pantalla": "the meaning of life",
   "audio": "música instrumental grave y lenta (centroide ~380 Hz), sin voz; mezcla a −14 LUFS",
   "transicion_entrada": "corte"
  },
  {
   "n": 25,
   "inicio": 5.5,
   "fin": 5.67,
   "dur": 0.17,
   "imagen": "hombre sobre roca B/N",
   "camara": "quieta o handheld leve (material de archivo propio)",
   "texto_en_pantalla": "the meaning of life",
   "audio": "música instrumental grave y lenta (centroide ~380 Hz), sin voz; mezcla a −14 LUFS",
   "transicion_entrada": "corte"
  },
  {
   "n": 26,
   "inicio": 5.67,
   "fin": 6.0,
   "dur": 0.33,
   "imagen": "dedos en arena",
   "camara": "quieta o handheld leve (material de archivo propio)",
   "texto_en_pantalla": "the meaning of life",
   "audio": "música instrumental grave y lenta (centroide ~380 Hz), sin voz; mezcla a −14 LUFS",
   "transicion_entrada": "corte"
  },
  {
   "n": 27,
   "inicio": 6.0,
   "fin": 6.17,
   "dur": 0.17,
   "imagen": "hombre en roca con cámara",
   "camara": "quieta o handheld leve (material de archivo propio)",
   "texto_en_pantalla": "the meaning of life",
   "audio": "música instrumental grave y lenta (centroide ~380 Hz), sin voz; mezcla a −14 LUFS",
   "transicion_entrada": "corte"
  },
  {
   "n": 28,
   "inicio": 6.17,
   "fin": 6.33,
   "dur": 0.16,
   "imagen": "nubes al atardecer",
   "camara": "quieta o handheld leve (material de archivo propio)",
   "texto_en_pantalla": "the meaning of life",
   "audio": "música instrumental grave y lenta (centroide ~380 Hz), sin voz; mezcla a −14 LUFS",
   "transicion_entrada": "corte"
  },
  {
   "n": 29,
   "inicio": 6.33,
   "fin": 6.5,
   "dur": 0.17,
   "imagen": "silueta en boca de cueva frente al mar",
   "camara": "quieta o handheld leve (material de archivo propio)",
   "texto_en_pantalla": "the meaning of life",
   "audio": "música instrumental grave y lenta (centroide ~380 Hz), sin voz; mezcla a −14 LUFS",
   "transicion_entrada": "corte"
  },
  {
   "n": 30,
   "inicio": 6.5,
   "fin": 6.67,
   "dur": 0.17,
   "imagen": "mano con pintura roja",
   "camara": "quieta o handheld leve (material de archivo propio)",
   "texto_en_pantalla": "the meaning of life",
   "audio": "música instrumental grave y lenta (centroide ~380 Hz), sin voz; mezcla a −14 LUFS",
   "transicion_entrada": "corte"
  },
  {
   "n": 31,
   "inicio": 6.67,
   "fin": 6.83,
   "dur": 0.16,
   "imagen": "pintura azul",
   "camara": "quieta o handheld leve (material de archivo propio)",
   "texto_en_pantalla": "the meaning of life",
   "audio": "música instrumental grave y lenta (centroide ~380 Hz), sin voz; mezcla a −14 LUFS",
   "transicion_entrada": "corte"
  },
  {
   "n": 32,
   "inicio": 6.83,
   "fin": 7.0,
   "dur": 0.17,
   "imagen": "niebla sobre mar",
   "camara": "quieta o handheld leve (material de archivo propio)",
   "texto_en_pantalla": "the meaning of life",
   "audio": "música instrumental grave y lenta (centroide ~380 Hz), sin voz; mezcla a −14 LUFS",
   "transicion_entrada": "corte"
  },
  {
   "n": 33,
   "inicio": 7.0,
   "fin": 7.33,
   "dur": 0.33,
   "imagen": "mujer con brazos arriba en duna",
   "camara": "quieta o handheld leve (material de archivo propio)",
   "texto_en_pantalla": "the meaning of life",
   "audio": "música instrumental grave y lenta (centroide ~380 Hz), sin voz; mezcla a −14 LUFS",
   "transicion_entrada": "corte"
  },
  {
   "n": 34,
   "inicio": 7.33,
   "fin": 7.5,
   "dur": 0.17,
   "imagen": "ojo en macro, cálido",
   "camara": "quieta o handheld leve (material de archivo propio)",
   "texto_en_pantalla": "the meaning of life",
   "audio": "música instrumental grave y lenta (centroide ~380 Hz), sin voz; mezcla a −14 LUFS",
   "transicion_entrada": "corte"
  },
  {
   "n": 35,
   "inicio": 7.5,
   "fin": 7.83,
   "dur": 0.33,
   "imagen": "piernas en arena",
   "camara": "quieta o handheld leve (material de archivo propio)",
   "texto_en_pantalla": "the meaning of life",
   "audio": "música instrumental grave y lenta (centroide ~380 Hz), sin voz; mezcla a −14 LUFS",
   "transicion_entrada": "corte"
  },
  {
   "n": 36,
   "inicio": 7.83,
   "fin": 8.0,
   "dur": 0.17,
   "imagen": "textura de arena B/N",
   "camara": "quieta o handheld leve (material de archivo propio)",
   "texto_en_pantalla": "the meaning of life",
   "audio": "música instrumental grave y lenta (centroide ~380 Hz), sin voz; mezcla a −14 LUFS",
   "transicion_entrada": "corte"
  },
  {
   "n": 37,
   "inicio": 8.0,
   "fin": 8.57,
   "dur": 0.57,
   "imagen": "manos bajo el agua (regresa al inicio: loop)",
   "camara": "quieta o handheld leve (material de archivo propio)",
   "texto_en_pantalla": "the meaning of life",
   "audio": "música instrumental grave y lenta (centroide ~380 Hz), sin voz; mezcla a −14 LUFS",
   "transicion_entrada": "corte"
  }
 ]
}
```
