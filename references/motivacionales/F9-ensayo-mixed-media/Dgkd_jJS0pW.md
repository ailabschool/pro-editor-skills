# F9-ensayo-mixed-media · Dgkd_jJS0pW
- Enlace: https://www.instagram.com/reel/Dgkd_jJS0pW/
- Nota del encargo: ensayo con voz en off sobre no caber en una sola caja; tipografía palabra por palabra, layouts que rotan, insertos de imagen y marca patrocinada integrada (agregado el 11 dic 2026)
- Duración: 46.5 s · Likes: 2425

## Diagnóstico

**Duración** 46.5 s · **Formato** 4:3 (1440×1080, 30 fps), pensado para verse dentro del 9:16 con barras · **Planos** 31 en el EDL (≈40 cortes contando las dos ráfagas) · **Media** 1.5 s por plano (0.13 s en ráfagas, 4.3 s en la tarjeta final).

**Gancho 0–3 s.** Opinión en primera persona contra un hábito común («odio describir a la gente con una sola palabra»). Cuadro 0 ya con texto y un iris dorado que abre sobre una pintura azul. A los 3.2 s el fondo pasa a papel blanco con la lista de etiquetas: primer cambio fuerte de luz.

**Estructura del guion** (voz en off, ~3 palabras/s):
1. Gancho de opinión (0–3.2) → lista de etiquetas (3.2–5.0).
2. Tesis (5.0–7.4): no tenemos una sola identidad.
3. Ejemplos en pares contrastantes (7.4–14.6): dos películas, dos personajes, dos carreras. Cada par = un layout nuevo.
4. Generalización con número (14.6–18.1): «puedes ser 100 cosas y seguir siendo tú». Reenganche visual (columna de íconos).
5. Reformulación (18.1–22.6): eso es ser humano: probar, experimentar, tener gustos raros.
6. Puente a la categoría (22.6–29.3): «toma la comida, por ejemplo» + lista de 4 antojos (picante, ácido, crujiente, inesperado). Segundo reenganche.
7. Giro a la marca (29.3–37.8, al 63 % del video): «esa es la idea detrás de [marca]», revelación del producto en pantalla partida, ilustración del producto y 3 beneficios con producto en uso.
8. Cierre con callback (37.8–41.7): «ni tú ni tu gusto caben en una caja», la clave más grande del video entre corchetes.
9. Tarjeta de marca (42.2–46.5): logo + hashtag, sólo música.

**Texto.** Grotesca display en mayúsculas, compacta, tracking cerrado; clave en peso negro condensado, a veces con ligera itálica. Tamaños (altura de mayúscula sobre 1080): base 6 %, mediano 8 %, clave 11–12 %, clave de cierre ~20 %. Colores: blanco #F7F8FB y amarillo #F5D157 sobre negro #080808; rojo #D22024 (papel blanco #F8F8F8) y #C62017 (papel crema #E8E0B0); rojo claro #FA4244 sobre negro; azul sobre blanco para la variante «papel». Entrada por corte seco, palabra por palabra, nada se recoloca. **Sincronía medida** (aparición de texto vs. inicio de palabra en la transcripción): mediana +0.01 s, IQR −0.06…+0.08 s, o sea ±2 cuadros. Detalles: óvalo de contorno alrededor de la clave, corchetes [ ], chispa de 4 puntas, clave partida con guion, líneas conectoras rojas.

**Layouts.** 10 de texto que rotan + ilustración de marca + tarjeta final: (1) diagonal arriba-izq → clave abajo-der (estribillo, 5 veces), (2) centrado (con paréntesis gigantes en la apertura), (3) papel con conectores, (4) imagen a media pantalla tras barrido de panel inclinado, (5) tarjeta inclinada con respaldo de color sobre papel azul o rojo, (6) recorte circular con estrobo, (7) columna de íconos repetidos, (8) sticker con borde rasgado + estallido, (9) tarjeta-estampilla con ráfaga y círculo conector, (10) pantalla VHS azul con cuadro pop-art. Ninguna frase repite el layout de la anterior.

**Imagen.** Fondo negro con scanlines (líneas claras cada ~22 px de 3 px, gris #353535) y reglas finas; bloques de color plano saturado (azul #0848E8, rojo #E82828, mostaza, verde); papel blanco y crema. Insertos: pósters y fotogramas de cine, grabados antiguos, foto de comida, producto. Cámara casi siempre quieta; el movimiento lo dan los cambios de imagen dentro de las tarjetas (estrobo 4–5 cuadros) y dos ráfagas (26.2–27.0 y 34.9–36.1 s).

**Sonido.** Voz masculina cercana, conversacional, sin pausas largas. Cama lo-fi suave (~105 BPM, medido en la cola) que sigue sola en la tarjeta final. Integrado −14.2 LUFS, LRA 2.5 LU, pico +0.7 dBTP (se pasa: en la versión propia limitar a −1 dBTP). Los cortes caen con el inicio de frase de la voz, no con el beat.

**Transcripción.** faster-whisper small se equivoca en el nombre de la marca, el nombre del producto, «weird taste» y la interjección final; para el análisis de sincronía sólo cuentan los tiempos.

**Por qué funciona.** Es un ensayo que valida al espectador («eres muchas cosas») con ejemplos pop reconocibles y un ritmo de layout que no deja descansar el ojo. Se manda a la amiga «que es de todo un poco». La marca entra como ejemplo de la tesis, no como anuncio, y por eso no se salta.

**Copiable:** estructura de 9 pasos, rotación de layouts, palabra por palabra con voz, paleta, scanlines, tipos de inserto, puente a la categoría, callback de cierre. **No copiable:** pósters y fotogramas de películas, personajes, la marca patrocinadora, su ilustración y su eslogan. Sustituir por retratos de estudio y cine mudo de dominio público, grabados antiguos, comida en foto de museo o CC0 y producto propio.

## Técnicas

```json
{
 "video": "Dgkd_jJS0pW",
 "familia": "F9-ensayo-mixed-media",
 "techniques": [
  {
   "nombre": "gancho de opinión en contra",
   "categoria": "estructura",
   "t_inicio": 0,
   "t_fin": 3.17,
   "descripcion": "Arranca con una opinión en primera persona contra algo que todos hacen (etiquetar a la gente con una palabra).",
   "como_replicar": "Primera frase de 8–12 palabras: «Odio cuando…/No soporto…» + hábito común. Texto en pantalla desde el cuadro 0.",
   "copiable": true
  },
  {
   "nombre": "iris de apertura",
   "categoria": "transicion",
   "t_inicio": 0,
   "t_fin": 0.3,
   "descripcion": "Un círculo con aro dorado se abre desde el centro y descubre el primer fondo.",
   "como_replicar": "Máscara circular de radio 0→diagonal en 8–10 cuadros con easing out; aro 6 px #D9A93A.",
   "copiable": true
  },
  {
   "nombre": "palabra por palabra con la voz",
   "categoria": "texto",
   "t_inicio": 0,
   "t_fin": 41.7,
   "descripcion": "Cada palabra aparece cuando la voz la dice; las anteriores se quedan. Desfase medido: mediana +0.01 s, IQR −0.06…+0.08 s (±2 cuadros).",
   "como_replicar": "Leer words.json y mostrar cada palabra en su start (adelanto 0–1 cuadro); entrada por corte seco, sin animación.",
   "copiable": true
  },
  {
   "nombre": "layout diagonal de base",
   "categoria": "texto",
   "t_inicio": 1.03,
   "t_fin": 42.17,
   "descripcion": "Layout «casa»: bloque chico apilado arriba-izquierda (blanco, cap 6 % de la altura) y palabra clave grande abajo-derecha (amarillo #F5D157, cap ~11–12 %). Vuelve 5 veces entre layouts distintos.",
   "como_replicar": "Bloque A en x 4 %, y 15 %, alineado a la izquierda, interlineado 0.95; clave alineada a la derecha en x 96 %, y 57–70 %. Una regla horizontal fina gris (#2A2A2A, 1 px) cruza el cuadro.",
   "copiable": true
  },
  {
   "nombre": "rotación de layouts",
   "categoria": "ritmo",
   "t_inicio": 1.03,
   "t_fin": 42.17,
   "descripcion": "Cada frase cambia de layout: diagonal, centrado, papel con conectores, media pantalla con imagen, tarjeta inclinada, recorte circular, columna de íconos, sticker con estallido, tarjeta-estampilla con ráfaga, pantalla VHS pop-art. 10 layouts de texto + ilustración de marca + tarjeta final; el diagonal hace de estribillo.",
   "como_replicar": "Plan de escenas por frase de la voz (1.0–2.5 s). No repetir el mismo layout dos frases seguidas, salvo el diagonal cada 3–5 frases.",
   "copiable": true
  },
  {
   "nombre": "palabra clave grande y de color",
   "categoria": "texto",
   "t_inicio": 1.03,
   "t_fin": 42.17,
   "descripcion": "La palabra que carga el sentido sale 2–3× más grande en amarillo (#F5D157) sobre negro o en rojo (#D22024/#C62017) sobre papel claro; a veces con óvalo de contorno o entre corchetes.",
   "como_replicar": "Clave: tamaño 2–3.5× del texto base; óvalo de contorno 3 px del mismo color, 115 % del ancho; corchetes [ ] en la misma fuente.",
   "copiable": true
  },
  {
   "nombre": "chispa de 4 puntas",
   "categoria": "imagen",
   "t_inicio": 0.3,
   "t_fin": 41.9,
   "descripcion": "Una estrellita blanca de 4 puntas parpadea junto a la clave al entrar (6–8 cuadros).",
   "como_replicar": "Estrella de 4 puntas 20–30 px, escala 0→1→0 en 0.25 s en una esquina de la clave.",
   "copiable": true
  },
  {
   "nombre": "scanlines VHS",
   "categoria": "imagen",
   "t_inicio": 0,
   "t_fin": 42.17,
   "descripcion": "Sobre el negro hay líneas horizontales claras cada ~22 px (48 en 1080), de 3 px y gris #353535, más franjas de color en la pantalla azul.",
   "como_replicar": "Overlay de líneas cada 2.1 % de la altura, opacidad 0.2, deriva vertical 1 px/cuadro; jitter horizontal de 1–2 px cada tanto.",
   "copiable": true
  },
  {
   "nombre": "papel con conectores",
   "categoria": "texto",
   "t_inicio": 3.17,
   "t_fin": 5.03,
   "descripcion": "En papel blanco o crema, palabras chicas centradas unidas por líneas rojas finas; la palabra opuesta en rojo itálica.",
   "como_replicar": "Fondo #F8F8F8 o #E8E0B0; texto #111 cap 3–4 %; conector 2 px #D22024 de 8–15 % del ancho.",
   "copiable": true
  },
  {
   "nombre": "barrido de panel inclinado",
   "categoria": "transicion",
   "t_inicio": 7.43,
   "t_fin": 9.67,
   "descripcion": "Un paralelogramo de color plano (azul #2F3BFF o rojo) barre el cuadro y deja una imagen a media pantalla.",
   "como_replicar": "Panel con inclinación 12–15°, entra en 6 cuadros, se queda como franja de 4 % en el borde de la imagen.",
   "copiable": true
  },
  {
   "nombre": "tarjeta inclinada con respaldo de color",
   "categoria": "imagen",
   "t_inicio": 9.67,
   "t_fin": 12.27,
   "descripcion": "Imagen o clip dentro de una tarjeta girada 4–8° con un rectángulo de color desplazado detrás (amarillo o gris), sobre fondo de papel saturado.",
   "como_replicar": "Tarjeta 35 % del ancho, giro −6°, respaldo desplazado (+14 px, +10 px) y girado +3°, sombra suave.",
   "copiable": true
  },
  {
   "nombre": "recorte circular con estrobo",
   "categoria": "imagen",
   "t_inicio": 12.27,
   "t_fin": 14.57,
   "descripcion": "Círculo grande con aro dorado fino; dentro cambian fotos cada 4–5 cuadros. Se espeja de lado en la segunda frase.",
   "como_replicar": "Diámetro 55–60 % de la altura, aro 3 px #C9A24A, imagen nueva cada 0.13–0.17 s.",
   "copiable": true
  },
  {
   "nombre": "columna de íconos repetidos",
   "categoria": "imagen",
   "t_inicio": 14.57,
   "t_fin": 16.33,
   "descripcion": "Columna vertical de íconos circulares iguales que sube lento sobre papel rojo, para ilustrar «cien cosas».",
   "como_replicar": "Íconos 9 % de la altura, separación 1.1×, velocidad 60 px/s, uno de cada 5 cambia de color.",
   "copiable": true
  },
  {
   "nombre": "clave partida con guion",
   "categoria": "texto",
   "t_inicio": 13.27,
   "t_fin": 14.57,
   "descripcion": "Palabra larga partida en dos renglones con guion (PHILO-/SOPHY) para que quepa grande.",
   "como_replicar": "Si la clave pasa del 45 % del ancho, partir por sílaba con guion.",
   "copiable": true
  },
  {
   "nombre": "sticker con borde rasgado y estallido",
   "categoria": "imagen",
   "t_inicio": 23.93,
   "t_fin": 25.47,
   "descripcion": "Recorte de imagen con borde irregular de papel y un estallido de puntas rojo detrás de la clave.",
   "como_replicar": "Contorno aleatorio de 14–20 puntos, borde blanco 8 px; estallido de 12 puntas #E2231A.",
   "copiable": true
  },
  {
   "nombre": "tarjeta-estampilla con ráfaga",
   "categoria": "ritmo",
   "t_inicio": 25.47,
   "t_fin": 27.57,
   "descripcion": "Foto en tarjeta con borde dentado de color; un círculo con objeto conecta por una línea con el texto; la foto cambia cada 4–5 cuadros y la tarjeta salta de lado.",
   "como_replicar": "Borde dentado 10 px (azul #1858F8 o rojo #D22024), ráfaga de 5–6 fotos a 0.14 s.",
   "copiable": true
  },
  {
   "nombre": "puente a la categoría",
   "categoria": "estructura",
   "t_inicio": 22.6,
   "t_fin": 29.33,
   "descripcion": "«Toma la comida, por ejemplo»: la tesis se aterriza en la categoría del producto con una lista de 4 variantes (picante, ácido, crujiente, inesperado).",
   "como_replicar": "Frase puente centrada + 3–4 ítems con la misma muletilla («algunos días…») y el último como sorpresa.",
   "copiable": true
  },
  {
   "nombre": "giro a la marca",
   "categoria": "estructura",
   "t_inicio": 29.33,
   "t_fin": 37.83,
   "descripcion": "«Esa es la idea detrás de [marca]»: revelación del producto a pantalla partida, ilustración del producto, luego tres beneficios con planos del producto en uso.",
   "como_replicar": "Revelación a 60–65 % del video; 3 beneficios × 1–1.5 s; el producto nunca habla de sí mismo antes del puente.",
   "copiable": true
  },
  {
   "nombre": "cierre con callback",
   "categoria": "estructura",
   "t_inicio": 37.83,
   "t_fin": 42.17,
   "descripcion": "Vuelve a la tesis del gancho («ni tú ni tu gusto caben en una caja») con la clave más grande del video entre corchetes.",
   "como_replicar": "Última frase retoma la palabra del gancho; clave al 20 % de la altura.",
   "copiable": true
  },
  {
   "nombre": "tarjeta de marca en silencio de voz",
   "categoria": "estructura",
   "t_inicio": 42.17,
   "t_fin": 46.51,
   "descripcion": "Logo chico y hashtag sobre negro 4.3 s, sólo música.",
   "como_replicar": "Fundido de entrada 0.4 s; logo 12 % del ancho; 3–4 s.",
   "copiable": true
  },
  {
   "nombre": "pop-art de pantalla azul VHS",
   "categoria": "color",
   "t_inicio": 37.83,
   "t_fin": 39.33,
   "descripcion": "Pantalla azul de reproductor con franjas; una imagen cuadrada en colores pop que alternan cada 3–4 cuadros.",
   "como_replicar": "Fondo #1828D8 con bandas de brillo; posterizar a 4 colores y rotar matiz 90° cada 0.12 s.",
   "copiable": true
  },
  {
   "nombre": "mezcla voz + cama",
   "categoria": "sonido",
   "t_inicio": 0,
   "t_fin": 46.51,
   "descripcion": "Voz al frente, cama musical suave (~105 BPM) que sube en la revelación y queda sola en la tarjeta final. Integrado −14.2 LUFS, LRA 2.5.",
   "como_replicar": "Música −18 dB bajo la voz con ducking; golpe corto en la clave; final −14 LUFS, pico ≤ −1 dBTP.",
   "copiable": true
  },
  {
   "nombre": "fotogramas y marca de terceros",
   "categoria": "imagen",
   "t_inicio": 7.43,
   "t_fin": 46.51,
   "descripcion": "Pósters y fotogramas de películas y la marca patrocinadora son de terceros.",
   "como_replicar": "No copiar: sustituir por retratos de dominio público, cine mudo y producto propio.",
   "copiable": false
  }
 ]
}
```

## EDL

```json
{
 "video": "Dgkd_jJS0pW",
 "duracion_s": 46.51,
 "resolucion": "1440x1080",
 "fps": 30,
 "formato": "4:3 horizontal (pensado para verse dentro del 9:16 con barras)",
 "nota": "Cortes verificados por diferencia de cuadros: 1.03, 3.17, 5.03, 7.43, 8.57 (barrido), 9.67, 11.53, 12.27, 13.27, 14.57, 16.33, 18.13, 19.67, 22.6 (cambio de layout sin cambio de fondo), 23.93, 25.47, 26.2–27.03 (ráfaga, ~6 cortes cada 4–5 cuadros), 27.57, 28.47, 29.33, 30.73, 32.73, 33.77, 34.87–36.13 (ráfaga), 36.13, 36.77, 37.83, 39.33 y 42.17 (entrada de la tarjeta final, fundido que la detección automática no marca). La lista del encargo era correcta; faltaban 8.57, 22.6 y 42.17.",
 "planos": [
  {
   "n": 1,
   "inicio": 0.0,
   "fin": 1.03,
   "dur": 1.03,
   "imagen": "Apertura en iris: círculo con borde dorado se abre sobre pintura azul texturizada; texto centrado entre paréntesis gigantes, chispa de 4 puntas",
   "camara": "quieta + iris de apertura",
   "texto_en_pantalla": "I / HATE / THE IDEA / OF (palabra por palabra, centrado, blanco)",
   "audio": "voz en off masculina, ritmo conversacional ~3 palabras/s, cama musical lo-fi suave debajo",
   "transicion_entrada": "iris circular desde el cuadro 0"
  },
  {
   "n": 2,
   "inicio": 1.03,
   "fin": 3.17,
   "dur": 2.14,
   "imagen": "Negro con scanlines VHS; bloque chico arriba-izquierda y palabra clave grande amarilla abajo-derecha (layout diagonal)",
   "camara": "quieta",
   "texto_en_pantalla": "DESCRIBING / PEOPLE … WITH JUST / ONE WORD. (clave amarilla con chispa)",
   "audio": "voz en off masculina, ritmo conversacional ~3 palabras/s, cama musical lo-fi suave debajo",
   "transicion_entrada": "corte a negro 2 cuadros"
  },
  {
   "n": 3,
   "inicio": 3.17,
   "fin": 5.03,
   "dur": 1.86,
   "imagen": "Papel blanco liso; palabras chicas negras centradas, la contraria en rojo itálica; líneas finas rojas conectan palabras",
   "camara": "quieta",
   "texto_en_pantalla": "INTROVERT EXTROVERT / ANGRY —— SWEET",
   "audio": "voz en off masculina, ritmo conversacional ~3 palabras/s, cama musical lo-fi suave debajo",
   "transicion_entrada": "corte"
  },
  {
   "n": 4,
   "inicio": 5.03,
   "fin": 7.43,
   "dur": 2.4,
   "imagen": "Negro VHS, layout diagonal; clave amarilla rodeada por óvalo de contorno",
   "camara": "quieta",
   "texto_en_pantalla": "BECAUSE / WE DON'T REALLY / HAVE JUST … ONE IDENTITY",
   "audio": "voz en off masculina, ritmo conversacional ~3 palabras/s, cama musical lo-fi suave debajo",
   "transicion_entrada": "corte a negro"
  },
  {
   "n": 5,
   "inicio": 7.43,
   "fin": 8.57,
   "dur": 1.14,
   "imagen": "Panel azul inclinado barre y deja póster de película a media pantalla izquierda; texto a la derecha: línea chica + clave amarilla",
   "camara": "barrido de panel inclinado",
   "texto_en_pantalla": "YOU CAN DO A / [clave: título de película]",
   "audio": "voz en off masculina, ritmo conversacional ~3 palabras/s, cama musical lo-fi suave debajo",
   "transicion_entrada": "barrido de paralelogramo azul"
  },
  {
   "n": 6,
   "inicio": 8.57,
   "fin": 9.67,
   "dur": 1.1,
   "imagen": "Panel rojo inclinado barre: segundo póster (retrato B/N) misma posición",
   "camara": "barrido",
   "texto_en_pantalla": "AND A / [clave: título de película]",
   "audio": "voz en off masculina, ritmo conversacional ~3 palabras/s, cama musical lo-fi suave debajo",
   "transicion_entrada": "barrido de paralelogramo rojo"
  },
  {
   "n": 7,
   "inicio": 9.67,
   "fin": 11.53,
   "dur": 1.86,
   "imagen": "Fondo papel azul #0848E8; tarjeta inclinada ~6° con respaldo amarillo desplazado; dentro corre un clip; palabra chica + clave arriba-izquierda, resto apilado a la derecha",
   "camara": "clip dentro de tarjeta",
   "texto_en_pantalla": "BE / [clave: personaje] … AND STILL ACT LIKE",
   "audio": "voz en off masculina, ritmo conversacional ~3 palabras/s, cama musical lo-fi suave debajo",
   "transicion_entrada": "corte"
  },
  {
   "n": 8,
   "inicio": 11.53,
   "fin": 12.27,
   "dur": 0.74,
   "imagen": "Mismo layout con fondo papel rojo #E82828 y tarjeta con respaldo gris; clave a todo lo ancho arriba",
   "camara": "quieta",
   "texto_en_pantalla": "[clave: personaje].",
   "audio": "voz en off masculina, ritmo conversacional ~3 palabras/s, cama musical lo-fi suave debajo",
   "transicion_entrada": "corte con cambio de color de fondo"
  },
  {
   "n": 9,
   "inicio": 12.27,
   "fin": 13.27,
   "dur": 1.0,
   "imagen": "Negro; recorte circular grande a la izquierda con aro fino dorado; dentro estroban fotos cada ~0.15 s; clave abajo-derecha",
   "camara": "estrobo dentro del círculo",
   "texto_en_pantalla": "STUDY / ENGINEERING",
   "audio": "voz en off masculina, ritmo conversacional ~3 palabras/s, cama musical lo-fi suave debajo",
   "transicion_entrada": "corte"
  },
  {
   "n": 10,
   "inicio": 13.27,
   "fin": 14.57,
   "dur": 1.3,
   "imagen": "Círculo pasa a la derecha (espejo), texto a la izquierda; estrobo de grabados y pinturas antiguas",
   "camara": "estrobo dentro del círculo",
   "texto_en_pantalla": "AND / STILL / LOVE / PHILO- / SOPHY (clave partida con guion)",
   "audio": "voz en off masculina, ritmo conversacional ~3 palabras/s, cama musical lo-fi suave debajo",
   "transicion_entrada": "corte espejo"
  },
  {
   "n": 11,
   "inicio": 14.57,
   "fin": 16.33,
   "dur": 1.76,
   "imagen": "Papel rojo; columna vertical de íconos circulares (semáforo peatonal) que sube; texto arriba-izquierda y número gigante abajo-derecha",
   "camara": "columna sube",
   "texto_en_pantalla": "YOU / CAN / BE A … 100 / DIFFERENT THINGS",
   "audio": "voz en off masculina, ritmo conversacional ~3 palabras/s, cama musical lo-fi suave debajo",
   "transicion_entrada": "corte"
  },
  {
   "n": 12,
   "inicio": 16.33,
   "fin": 18.13,
   "dur": 1.8,
   "imagen": "Negro VHS, layout diagonal; clave con óvalo",
   "camara": "quieta",
   "texto_en_pantalla": "AND / SOMEHOW / STILL … BE YOU",
   "audio": "voz en off masculina, ritmo conversacional ~3 palabras/s, cama musical lo-fi suave debajo",
   "transicion_entrada": "corte"
  },
  {
   "n": 13,
   "inicio": 18.13,
   "fin": 19.67,
   "dur": 1.54,
   "imagen": "Papel crema #E8E0B0; texto chico rojo a la izquierda, conector horizontal, clave roja grande con óvalo de contorno",
   "camara": "quieta",
   "texto_en_pantalla": "THAT IS / THE FUN / OF BEING —— HUMAN",
   "audio": "voz en off masculina, ritmo conversacional ~3 palabras/s, cama musical lo-fi suave debajo",
   "transicion_entrada": "corte"
  },
  {
   "n": 14,
   "inicio": 19.67,
   "fin": 22.6,
   "dur": 2.93,
   "imagen": "Negro VHS con líneas de regla; palabras medianas apiladas arriba-izquierda, clave abajo-derecha",
   "camara": "quieta",
   "texto_en_pantalla": "TRYING / THINGS / EXPERIMENTING … AND HAVING / WEIRD TASTE.",
   "audio": "voz en off masculina, ritmo conversacional ~3 palabras/s, cama musical lo-fi suave debajo",
   "transicion_entrada": "corte"
  },
  {
   "n": 15,
   "inicio": 22.6,
   "fin": 23.93,
   "dur": 1.33,
   "imagen": "Negro, texto mediano centrado (cambio de layout marca el puente)",
   "camara": "quieta",
   "texto_en_pantalla": "TAKE FOOD / FOR EXAMPLE",
   "audio": "voz en off masculina, ritmo conversacional ~3 palabras/s, cama musical lo-fi suave debajo",
   "transicion_entrada": "corte"
  },
  {
   "n": 16,
   "inicio": 23.93,
   "fin": 25.47,
   "dur": 1.54,
   "imagen": "Sticker recortado con borde rasgado (chile sobre papel ocre) a la derecha; estallido rojo de puntas detrás de la clave",
   "camara": "quieta",
   "texto_en_pantalla": "SOME DAYS / YOU WANT IT / SPICY!",
   "audio": "voz en off masculina, ritmo conversacional ~3 palabras/s, cama musical lo-fi suave debajo",
   "transicion_entrada": "corte"
  },
  {
   "n": 17,
   "inicio": 25.47,
   "fin": 26.2,
   "dur": 0.73,
   "imagen": "Tarjeta con borde de estampilla azul a la derecha; círculo de limón en el centro conecta con línea al texto",
   "camara": "ráfaga interna",
   "texto_en_pantalla": "SOME / DAYS / TANGY",
   "audio": "voz en off masculina, ritmo conversacional ~3 palabras/s, cama musical lo-fi suave debajo",
   "transicion_entrada": "corte"
  },
  {
   "n": 18,
   "inicio": 26.2,
   "fin": 27.03,
   "dur": 0.83,
   "imagen": "Ráfaga: la foto dentro de la tarjeta cambia cada 4–5 cuadros (5 fotos de comida); tarjeta salta a la izquierda con borde rojo",
   "camara": "ráfaga",
   "texto_en_pantalla": "SOME DAYS",
   "audio": "voz en off masculina, ritmo conversacional ~3 palabras/s, cama musical lo-fi suave debajo",
   "transicion_entrada": "cortes de ráfaga"
  },
  {
   "n": 19,
   "inicio": 27.03,
   "fin": 27.57,
   "dur": 0.54,
   "imagen": "Tarjeta izquierda borde rojo, comida crujiente; texto a la derecha",
   "camara": "ráfaga",
   "texto_en_pantalla": "SOME / DAYS / CRUNCHY",
   "audio": "voz en off masculina, ritmo conversacional ~3 palabras/s, cama musical lo-fi suave debajo",
   "transicion_entrada": "corte"
  },
  {
   "n": 20,
   "inicio": 27.57,
   "fin": 28.47,
   "dur": 0.9,
   "imagen": "Papel blanco, texto chico azul centrado",
   "camara": "quieta",
   "texto_en_pantalla": "AND SOME DAYS",
   "audio": "voz en off masculina, ritmo conversacional ~3 palabras/s, cama musical lo-fi suave debajo",
   "transicion_entrada": "corte con cambio de paleta"
  },
  {
   "n": 21,
   "inicio": 28.47,
   "fin": 29.33,
   "dur": 0.86,
   "imagen": "Negro, texto blanco mediano centrado",
   "camara": "quieta",
   "texto_en_pantalla": "SOMETHING / UNEXPECTED.",
   "audio": "voz en off masculina, ritmo conversacional ~3 palabras/s, cama musical lo-fi suave debajo",
   "transicion_entrada": "corte"
  },
  {
   "n": 22,
   "inicio": 29.33,
   "fin": 30.73,
   "dur": 1.4,
   "imagen": "Revelación de producto: pantalla partida, video de caja de producto a la izquierda, bloque mostaza a la derecha con texto blanco",
   "camara": "video handheld",
   "texto_en_pantalla": "THAT IS / THE / IDEA / BEHIND",
   "audio": "voz en off masculina, ritmo conversacional ~3 palabras/s, cama musical lo-fi suave debajo; la música sube",
   "transicion_entrada": "corte"
  },
  {
   "n": 23,
   "inicio": 30.73,
   "fin": 32.73,
   "dur": 2.0,
   "imagen": "Ilustración de marca a pantalla completa: pasto oscuro, manos dibujadas con utensilios, etiqueta y nombre del producto en script",
   "camara": "ilustración animada",
   "texto_en_pantalla": "[nombre de la marca] / [etiqueta del producto] / [nombre del producto]",
   "audio": "voz en off masculina, ritmo conversacional ~3 palabras/s, cama musical lo-fi suave debajo",
   "transicion_entrada": "corte"
  },
  {
   "n": 24,
   "inicio": 32.73,
   "fin": 33.77,
   "dur": 1.04,
   "imagen": "Botella del producto sobre panel verde inclinado a la izquierda; texto a la derecha",
   "camara": "quieta",
   "texto_en_pantalla": "DIFFERENT / COLD / PRESSED / OILS",
   "audio": "voz en off masculina, ritmo conversacional ~3 palabras/s, cama musical lo-fi suave debajo",
   "transicion_entrada": "corte"
  },
  {
   "n": 25,
   "inicio": 33.77,
   "fin": 34.87,
   "dur": 1.1,
   "imagen": "Split: manos en video a la izquierda, producto recortado sobre negro a la derecha",
   "camara": "video",
   "texto_en_pantalla": "COOL / SPICE / BLENDS",
   "audio": "voz en off masculina, ritmo conversacional ~3 palabras/s, cama musical lo-fi suave debajo",
   "transicion_entrada": "corte"
  },
  {
   "n": 26,
   "inicio": 34.87,
   "fin": 36.13,
   "dur": 1.26,
   "imagen": "Ráfaga de 3–4 planos de preparación (vaciar, mezclar) con bloque negro de texto a la izquierda",
   "camara": "ráfaga",
   "texto_en_pantalla": "DIFFERENT / WAYS TO / EXPERI- / MENT",
   "audio": "voz en off masculina, ritmo conversacional ~3 palabras/s, cama musical lo-fi suave debajo",
   "transicion_entrada": "cortes de ráfaga"
  },
  {
   "n": 27,
   "inicio": 36.13,
   "fin": 36.77,
   "dur": 0.64,
   "imagen": "Papel blanco, texto chico centrado, clave roja itálica",
   "camara": "quieta",
   "texto_en_pantalla": "WITH THE FOOD",
   "audio": "voz en off masculina, ritmo conversacional ~3 palabras/s, cama musical lo-fi suave debajo",
   "transicion_entrada": "corte"
  },
  {
   "n": 28,
   "inicio": 36.77,
   "fin": 37.83,
   "dur": 1.06,
   "imagen": "Negro, texto blanco centrado, clave roja itálica",
   "camara": "quieta",
   "texto_en_pantalla": "YOU / ALREADY / LOVE",
   "audio": "voz en off masculina, ritmo conversacional ~3 palabras/s, cama musical lo-fi suave debajo",
   "transicion_entrada": "corte"
  },
  {
   "n": 29,
   "inicio": 37.83,
   "fin": 39.33,
   "dur": 1.5,
   "imagen": "Pantalla VHS azul con franjas; cuadrado pop-art (corte de cerebro, colores que alternan) + recorte circular que estroba; texto a la derecha y abajo",
   "camara": "estrobo",
   "texto_en_pantalla": "BECAUSE YOU … AND YOUR TASTE",
   "audio": "voz en off masculina, ritmo conversacional ~3 palabras/s, cama musical lo-fi suave debajo",
   "transicion_entrada": "corte"
  },
  {
   "n": 30,
   "inicio": 39.33,
   "fin": 42.17,
   "dur": 2.84,
   "imagen": "Negro VHS, layout diagonal; clave gigante amarilla entre corchetes + interjección chica + chispa",
   "camara": "quieta",
   "texto_en_pantalla": "BOTH / ARE NOT / MEANT TO … FIT IN THE [BOX].",
   "audio": "voz en off masculina, ritmo conversacional ~3 palabras/s, cama musical lo-fi suave debajo",
   "transicion_entrada": "corte"
  },
  {
   "n": 31,
   "inicio": 42.17,
   "fin": 46.51,
   "dur": 4.34,
   "imagen": "Tarjeta de marca: logo chico y hashtag centrados sobre negro",
   "camara": "quieta con fundido de entrada 0.4 s",
   "texto_en_pantalla": "[logo] / #[eslogan de la marca]",
   "audio": "solo música (cola)",
   "transicion_entrada": "fundido desde negro"
  }
 ]
}
```
