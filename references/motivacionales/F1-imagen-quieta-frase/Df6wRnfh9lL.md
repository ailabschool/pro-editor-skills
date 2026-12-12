# F1-imagen-quieta-frase · Df6wRnfh9lL
- Enlace: https://www.instagram.com/reel/Df6wRnfh9lL/
- Nota del encargo: PRIORIDAD efecto visual + sonido + texto just start: skill propia
- Duración: None s · Vistas: None · Likes: 10604

## Diagnóstico


- **Duración** 12.53 s · **formato** 4:3 horizontal 1440×1080 (24p dentro de 60p) · **1 plano fijo** en trípode; 8 tramos por estado del texto (media 1.6 s; las palabras duran 0.73–0.93 s).
- **Gancho 0–3 s**: el texto ya está en el cuadro 0 («start small»), el sujeto entra rodando por la derecha y la palabra cambia en cada pulso con un clic. La mente completa la lista antes de leerla.
- **Desarrollo**: 5 palabras en la ranura «start ___» (small, unsure, scared, messy, slow) mientras el sujeto actúa cada una (duda, se baja con una patada torpe, va lento).
- **Remate**: 0.6 s sin texto y luego «just start» centrado, cae en el tiempo fuerte (4.9 s) justo cuando el sujeto se da vuelta y echa a andar.
- **Cierre**: 4.8 s de plano limpio sin texto (lectura del caption + loop). Reengancha en 3.37 s (entra la música completa) y en 4.9 s (remate).
- **Texto**: neo-grotesca tipo Helvetica, minúsculas; palabra fija Bold, variable Regular, mismo tamaño (alto de ascendente ≈4.2% de la altura), blanco #FFFFFF sin sombra ni caja. Palabra fija anclada a la izquierda en x≈40.5% del ancho, línea base ≈51% de la altura; el remate va centrado. Cambios con corte duro; salida de la lista con fundido de 2 cuadros; el remate sale por corte. El texto va **encima** del sujeto (no detrás).
- **Imagen**: cámara inmóvil (desplazamiento < 0.4 px), sujeto pequeño en el tercio derecho, muro liso como espacio negativo. Grade de tarde naranja-azul: muro #C59E64, negros azul marino #010A1A, pista #022C3C; contraste alto, grano fino. Sin transiciones ni efectos de imagen: el «efecto» es la combinación ranura + pulso + sonido + acción.
- **Sonido** (−14.8 LUFS, pico +1.1 dBFS: viene clipeado): 0–2.45 s música adelgazada (sin graves, con siseo agudo, como radio); clic agudo 2–16 kHz 20–40 ms antes de cada cambio de palabra (0.75 / 1.58 / 2.47 / 3.37 s); en 2.47 s el agudo se corta en seco y queda casi silencio (−27 dB) 0.9 s; en 3.37 s (palabra 5) entra la mezcla completa con graves; en 4.85–4.9 s nuevo acorde bajo el remate. Pulso ≈72–75 bpm, acordes cada ~1.6 s. Sin voz.
- **Por qué funciona**: es un permiso. Se lo manda alguien a quien está posponiendo un proyecto («esto eres tú»). La lista nombra los miedos uno por uno y el remate los resuelve en dos palabras; la acción torpe del sujeto lo hace humano y gracioso.
- **Copiable**: estructura ranura → hueco → remate, tiempos, tipografía, receta de sonido, plano fijo con acción que ilustra la palabra. **No copiable**: el clip, la música (pista con derechos, sin crédito en metadatos) y la frase exacta como lema propio; escribe tu propia lista (otro verbo fijo, otro idioma).

## Técnicas

```json
{
 "video": "Df6wRnfh9lL",
 "familia": "F1-imagen-quieta-frase",
 "techniques": [
  {
   "nombre": "ranura de palabra (palabra fija + palabra que cambia)",
   "categoria": "texto",
   "t_inicio": 0.0,
   "t_fin": 4.317,
   "descripcion": "La palabra fija en negrita se queda en el mismo lugar (alineada a la izquierda) y sólo cambia la segunda palabra, en peso regular. El ojo lee una lista sin que el texto se mueva.",
   "como_replicar": "Ancla x de la palabra fija en 40.5% del ancho, línea base a 51% de la altura; palabra fija Bold, variable Regular, mismo tamaño (alto de ascendente ≈4.2% de la altura en 4:3), blanco #FFFFFF sin sombra; separación = un espacio normal. Cambio de palabra con corte duro.",
   "copiable": true
  },
  {
   "nombre": "cambio de palabra en el pulso",
   "categoria": "ritmo",
   "t_inicio": 0.733,
   "t_fin": 3.383,
   "descripcion": "Cada palabra dura un pulso de la música (~0.83-0.93 s, ≈70-75 bpm); 5 palabras = 5 pulsos.",
   "como_replicar": "Duración por palabra = 60/bpm s (0.8 s a 75 bpm). Primer cambio a 0.73 s (la primera palabra puede ser un poco más corta para arrancar ya en movimiento).",
   "copiable": true
  },
  {
   "nombre": "clic de cambio",
   "categoria": "sonido",
   "t_inicio": 0.733,
   "t_fin": 3.383,
   "descripcion": "Un transiente agudo y seco (banda 2-16 kHz) cae 20-40 ms antes de cada cambio de palabra.",
   "como_replicar": "Clic de 25-40 ms (ruido filtrado pasa-altos 2 kHz con envolvente exponencial, o tick de máquina) a −10 dB respecto a la música, 1 cuadro antes del cambio.",
   "copiable": true
  },
  {
   "nombre": "intro adelgazada → caída con graves",
   "categoria": "sonido",
   "t_inicio": 0.0,
   "t_fin": 3.383,
   "descripcion": "La música arranca sin graves y con siseo (como radio vieja); en la palabra 4 el agudo se corta en seco y queda casi silencio ~0.9 s; en la palabra 5 entra la mezcla completa con graves.",
   "como_replicar": "Intro: pasa-altos 250-300 Hz + pasa-bajos 3 kHz + siseo rosa −32 dB. Hueco: −27 dB 0.9 s. Caída: música completa en el pulso 5.",
   "copiable": true
  },
  {
   "nombre": "respiro y remate centrado en el tiempo fuerte",
   "categoria": "estructura",
   "t_inicio": 4.317,
   "t_fin": 7.717,
   "descripcion": "La lista se apaga (fundido de 2 cuadros), 0.6 s sin texto, y el remate aparece centrado (no en la ranura) sobre el siguiente acorde; dura ~2.8 s.",
   "como_replicar": "Hueco = 0.6 s (≈3/4 de pulso). Remate centrado horizontal, misma línea base, primera palabra Bold y segunda Regular. Duración 2.8 s (≈3.5 pulsos). Sale por corte.",
   "copiable": true
  },
  {
   "nombre": "la acción ilustra la palabra",
   "categoria": "imagen",
   "t_inicio": 0.0,
   "t_fin": 7.717,
   "descripcion": "El sujeto actúa cada palabra (duda, se baja torpe, va lento) y arranca a caminar justo con el remate.",
   "como_replicar": "Escribir la lista con verbos/adjetivos que el material pueda mostrar; cortar el clip para que el movimiento decisivo empiece en el remate.",
   "copiable": true
  },
  {
   "nombre": "plano fijo general con mucho aire",
   "categoria": "imagen",
   "t_inicio": 0.0,
   "t_fin": 12.533,
   "descripcion": "Trípode, sujeto pequeño (~25% de la altura), muro liso como espacio negativo donde vive el texto.",
   "como_replicar": "Encuadre fijo, sujeto en el tercio derecho; texto sobre la zona lisa a la altura del pecho del sujeto. Si la fuente se mueve, estabilizar o usar imagen fija con movimiento leve del sujeto.",
   "copiable": true
  },
  {
   "nombre": "grade naranja-azul de tarde",
   "categoria": "color",
   "t_inicio": 0.0,
   "t_fin": 12.533,
   "descripcion": "Muro dorado #C59E64, sombras azul marino #010A1A, pista turquesa #022C3C; contraste alto, saturación media, grano fino.",
   "como_replicar": "Curvas: sombras hacia azul (+B en negros), altas hacia ámbar; saturación 1.1; grano 3-4%.",
   "copiable": true
  },
  {
   "nombre": "cola limpia para loop",
   "categoria": "estructura",
   "t_inicio": 7.717,
   "t_fin": 12.533,
   "descripcion": "4.8 s de plano sin texto mientras el sujeto se va: deja leer el caption y relanza el loop.",
   "como_replicar": "Cola sin texto de 4-5 s; el video total 12-13 s.",
   "copiable": true
  }
 ]
}
```

## EDL

```json
{
 "video": "Df6wRnfh9lL",
 "duracion_s": 12.53,
 "resolucion": "1440x1080",
 "fps": 60,
 "fps_origen": "24p dentro de contenedor 60p (cadencia 3:2)",
 "formato": "4:3 horizontal (en el feed se ve como banda; adaptar a 9:16 lleno o banda)",
 "nota": "Un solo plano fijo en trípode (escala y posición constantes ±0.4 px). Los 'planos' de abajo son tramos del mismo plano separados por cambios de texto.",
 "planos": [
  {
   "n": 1,
   "inicio": 0.0,
   "fin": 0.733,
   "dur": 0.733,
   "imagen": "Plano general fijo: muro beige al sol de tarde, puerta oscura a la izquierda, silla plegable, pista azul-verde abajo. El sujeto entra por la derecha en bici.",
   "camara": "quieta (trípode)",
   "texto_en_pantalla": "start small",
   "audio": "intro de música adelgazada (sin graves, con siseo agudo) + golpe agudo que cae sobre el cambio siguiente",
   "transicion_entrada": "ninguna: el texto ya está en el cuadro 0"
  },
  {
   "n": 2,
   "inicio": 0.733,
   "fin": 1.567,
   "dur": 0.834,
   "imagen": "Sigue rodando hacia la izquierda, frena",
   "camara": "quieta",
   "texto_en_pantalla": "start unsure",
   "audio": "clic/transiente agudo en 0.75 s; intro adelgazada",
   "transicion_entrada": "cambio duro de palabra (0 cuadros de fundido)"
  },
  {
   "n": 3,
   "inicio": 1.567,
   "fin": 2.467,
   "dur": 0.9,
   "imagen": "Se detiene y duda junto a la bici",
   "camara": "quieta",
   "texto_en_pantalla": "start scared",
   "audio": "clic en 1.58 s; el siseo agudo empieza a apagarse",
   "transicion_entrada": "cambio duro de palabra"
  },
  {
   "n": 4,
   "inicio": 2.467,
   "fin": 3.383,
   "dur": 0.916,
   "imagen": "Se baja de la bici con una patada torpe (la acción ilustra la palabra)",
   "camara": "quieta",
   "texto_en_pantalla": "start messy",
   "audio": "clic en 2.47 s y corte seco del agudo: casi silencio (−27 dB) hasta 3.3 s",
   "transicion_entrada": "cambio duro de palabra"
  },
  {
   "n": 5,
   "inicio": 3.383,
   "fin": 4.317,
   "dur": 0.934,
   "imagen": "Acomoda la bici despacio",
   "camara": "quieta",
   "texto_en_pantalla": "start slow",
   "audio": "entra la música completa con graves en 3.37 s (la 'caída' del filtro) justo con la palabra",
   "transicion_entrada": "cambio duro de palabra"
  },
  {
   "n": 6,
   "inicio": 4.317,
   "fin": 4.9,
   "dur": 0.583,
   "imagen": "Plano limpio, sujeto de espaldas junto a la bici",
   "camara": "quieta",
   "texto_en_pantalla": null,
   "audio": "música completa, acorde sostenido",
   "transicion_entrada": "texto sale con fundido de 1-2 cuadros (≈33 ms)"
  },
  {
   "n": 7,
   "inicio": 4.9,
   "fin": 7.717,
   "dur": 2.817,
   "imagen": "El sujeto se da vuelta y empieza a caminar hacia la izquierda",
   "camara": "quieta",
   "texto_en_pantalla": "just start",
   "audio": "nuevo acorde/subida de la música en 4.85-4.9 s (el remate cae en el tiempo fuerte)",
   "transicion_entrada": "aparición dura (centrado, ya no alineado a la ranura)"
  },
  {
   "n": 8,
   "inicio": 7.717,
   "fin": 12.533,
   "dur": 4.816,
   "imagen": "Camina hasta la puerta, se queda de pie de espaldas; plano limpio sin texto",
   "camara": "quieta",
   "texto_en_pantalla": null,
   "audio": "música sigue, acordes cada ~1.6 s (6.45, 8.0, 9.6, 11.2 s); final abierto para loop",
   "transicion_entrada": "texto desaparece por corte"
  }
 ]
}
```
