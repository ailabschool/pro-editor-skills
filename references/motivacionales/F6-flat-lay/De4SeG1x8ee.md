# F6-flat-lay · De4SeG1x8ee
- Enlace: https://www.instagram.com/reel/De4SeG1x8ee/
- Nota del encargo: cenital cozy, objetos entran uno a uno con texto secuencial
- Duración: None s · Vistas: None · Likes: 45887

## Diagnóstico

- Duración 6.11 s · 1440×2560 9:16 · 30 fps · 1 toma cenital fija, 5 estados de stop-motion (media 1.22 s por estado).
- Gancho 0–3 s: superficie vacía + texto que cambia cada ~0.7–1 s; a los 2.33 s entra el primer objeto (recompensa) y a 3.07 el segundo.
- Desarrollo: un objeto por trozo de texto; remate: la composición se completa con el último objeto rojo (único acento de color). Cierre: corta en seco, sin CTA; el loop vuelve al lienzo vacío y reengancha.
- Texto: serif condensada de alto contraste (tipo Instrument Serif), blanco, ~2.6 % del alto, centrado en y≈50 %, corte seco por trozo, sincronizado con la letra cantada.
- Imagen: cenital fija, luz de ventana suave, blancos fríos (#959EAE en sombra), objetos cálidos (café, libro otoñal), acento rojo al final; sin grano ni transición.
- Sonido: canción pop cantada a ~109 bpm, −14.1 LUFS; sin efectos; la entrada de cada objeto cae en la palabra clave de la letra.
- Por qué funciona: es un «autorretrato con objetos» identificable (mal día → pequeños placeres); se manda a la amiga que «necesita un poquito de esto». Dura 6 s y se repite.
- Copiable: estructura lienzo vacío → objetos uno a uno, objeto = palabra, tipografía y composición diagonal.
- No copiable: la canción y su letra (el texto en pantalla ES la letra), la portada del libro.

## Técnicas

```json
{
 "video": "De4SeG1x8ee",
 "familia": "F6",
 "techniques": [
  {
   "nombre": "lienzo vacío primero",
   "categoria": "estructura",
   "t_inicio": 0.0,
   "t_fin": 2.33,
   "descripcion": "Los primeros 2.3 s muestran solo la superficie vacía: el ojo espera a que algo entre y el texto carga el gancho.",
   "como_replicar": "Fondo vacío 35–40 % de la duración; texto activo desde el cuadro 0.",
   "copiable": true
  },
  {
   "nombre": "entrada por pop de stop-motion",
   "categoria": "imagen",
   "t_inicio": 2.33,
   "t_fin": 4.83,
   "descripcion": "Cada objeto aparece de golpe, sin mano ni movimiento, en la misma toma cenital.",
   "como_replicar": "Corte seco en un cuadro: capa del objeto pasa de opacidad 0 a 1; sin desplazamiento; sombra aparece al mismo tiempo.",
   "copiable": true
  },
  {
   "nombre": "objeto = palabra",
   "categoria": "ritmo",
   "t_inicio": 2.33,
   "t_fin": 6.11,
   "descripcion": "Cada objeto entra justo cuando cambia el trozo de texto ('this' / 'that'): imagen y letra se señalan mutuamente.",
   "como_replicar": "Alinear la entrada del objeto con el cambio de texto (±1 cuadro); intervalo 0.75–0.9 s (≈ un tiempo y medio a 109 bpm).",
   "copiable": true
  },
  {
   "nombre": "texto secuencial por trozos",
   "categoria": "texto",
   "t_inicio": 0.0,
   "t_fin": 6.11,
   "descripcion": "Trozos de 1–5 palabras centrados que se reemplazan en corte seco, sin animación.",
   "como_replicar": "Serif condensada alto contraste (p. ej. Instrument Serif), blanco #FFFFFF, altura de mayúscula ≈ 2.6 % del alto, centrado en y≈50 %, sombra muy suave 0–2 px.",
   "copiable": true
  },
  {
   "nombre": "composición diagonal acumulativa",
   "categoria": "imagen",
   "t_inicio": 2.33,
   "t_fin": 6.11,
   "descripcion": "Los objetos se ordenan sobre una diagonal de arriba-derecha a abajo-izquierda y se salen del cuadro por los bordes: se siente real, no catálogo.",
   "como_replicar": "Colocar 4 objetos en un zigzag; 1–2 recortados por el borde; dejar el centro libre para el texto.",
   "copiable": true
  },
  {
   "nombre": "superficie textil cálida",
   "categoria": "color",
   "t_inicio": 0.0,
   "t_fin": 6.11,
   "descripcion": "Sábana blanca arrugada con luz natural lateral: textura sin color que no compite con objetos.",
   "como_replicar": "Fondo blanco roto #E8EAEE con sombras azuladas; luz suave desde arriba-izquierda.",
   "copiable": true
  }
 ]
}
```

## EDL

```json
{
 "video": "De4SeG1x8ee",
 "duracion_s": 6.11,
 "resolucion": "1440x2560",
 "fps": 30,
 "formato": "9:16",
 "planos": [
  {
   "n": 1,
   "inicio": 0.0,
   "fin": 2.33,
   "dur": 2.33,
   "imagen": "sábana blanca arrugada vacía, luz de ventana suave y fría",
   "camara": "cenital fija",
   "texto_en_pantalla": "(letra de la canción, 1–3 palabras, cambia a 0.67 y 1.67 s)",
   "audio": "canción pop cantada (voz femenina); el texto en pantalla sigue su letra",
   "transicion_entrada": "inicio en frío"
  },
  {
   "n": 2,
   "inicio": 2.33,
   "fin": 3.07,
   "dur": 0.74,
   "imagen": "aparece una taza con café con leche arriba al centro (stop-motion: un cuadro sin taza, el siguiente con taza)",
   "camara": "cenital fija en tripié (sin movimiento)",
   "texto_en_pantalla": "(letra: 'bit of this')",
   "audio": "canción pop cantada (voz femenina); el texto en pantalla sigue su letra",
   "transicion_entrada": "pop de stop-motion"
  },
  {
   "n": 3,
   "inicio": 3.07,
   "fin": 4.0,
   "dur": 0.93,
   "imagen": "aparece un libro en diagonal a la derecha, parcialmente fuera de cuadro",
   "camara": "cenital fija en tripié (sin movimiento)",
   "texto_en_pantalla": "(letra: 'little bit of that')",
   "audio": "canción pop cantada (voz femenina); el texto en pantalla sigue su letra",
   "transicion_entrada": "pop de stop-motion"
  },
  {
   "n": 4,
   "inicio": 4.0,
   "fin": 4.83,
   "dur": 0.83,
   "imagen": "aparece un separador de libro estampado a la izquierda",
   "camara": "cenital fija en tripié (sin movimiento)",
   "texto_en_pantalla": "(letra: 'little bit of this')",
   "audio": "canción pop cantada (voz femenina); el texto en pantalla sigue su letra",
   "transicion_entrada": "pop de stop-motion"
  },
  {
   "n": 5,
   "inicio": 4.83,
   "fin": 6.11,
   "dur": 1.28,
   "imagen": "aparecen parches de ojos rojos abajo a la derecha; composición completa en diagonal",
   "camara": "cenital fija en tripié (sin movimiento)",
   "texto_en_pantalla": "(letra: 'and little bit of that')",
   "audio": "canción pop cantada (voz femenina); el texto en pantalla sigue su letra",
   "transicion_entrada": "pop de stop-motion"
  }
 ]
}
```
