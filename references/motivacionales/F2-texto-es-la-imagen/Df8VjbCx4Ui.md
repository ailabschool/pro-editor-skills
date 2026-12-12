# F2-texto-es-la-imagen · Df8VjbCx4Ui
- Enlace: https://www.instagram.com/reel/Df8VjbCx4Ui/
- Nota del encargo: pregunta inicial sobre negro, primeros 10 s
- Duración: None s · Vistas: None · Likes: 14512

## Diagnóstico


- **Duración total** 99 s (se analiza 0–10 s) · **formato** 4:3 (1440x1080) en marco · 3 planos en los primeros 9 s; después vlog con 40+ cortes.
- **Gancho 0–3 s**: pregunta íntima («¿cuándo fue la última vez que…?») escrita completa sobre negro de proyector y leída por la voz en 2 s. Pide respuesta mental inmediata.
- **Desarrollo 4–9 s**: intertítulo «Primera (1) Pregunta» y carta del juego al centro con sus palabras apareciendo alrededor al ritmo de la voz; a los 9 s pasa a la escena real (mesa, vela, vino) con subtítulos dispersos.
- **Texto**: script/itálica de alto contraste para la primera palabra + serif condensada de cine para el resto, gris azulado #C9D3DA con halo, centrado, altura ≈ 7 % del ancho. Luego sans amarilla #F4E87A pequeña (≈ 3 %) en posiciones dispersas, una palabra por palabra de voz.
- **Imagen**: negro azulado #080818 con viñeta, rayas verticales y grano de película; leve parpadeo de exposición.
- **Sonido**: voz femenina cercana en español, ritmo conversacional; música suave debajo. El texto aparece completo al inicio de la frase hablada (no palabra a palabra) en el gancho y palabra a palabra después.
- **Por qué funciona**: pregunta que todos se hacen y nadie contesta; se manda a amigas «para jugar». El intertítulo promete más preguntas (retención).
- **Se puede copiar**: pregunta de apertura a pantalla completa, intertítulo numerado, textura de proyector, palabras dispersas alrededor de un objeto. **No**: la marca del juego, sus cartas ni las personas.

## Técnicas

```json
{
 "video": "Df8VjbCx4Ui",
 "familia": "F2",
 "techniques": [
  {
   "nombre": "pregunta de apertura sobre negro",
   "categoria": "estructura",
   "t_inicio": 0,
   "t_fin": 4.2,
   "descripcion": "Abre con una pregunta íntima escrita a pantalla completa y leída en voz a la vez: el espectador responde mentalmente antes de ver nada.",
   "como_replicar": "texto completo de golpe en t=0, voz que lo lee en ~2 s, quedarse 2 s más en silencio de imagen",
   "copiable": true
  },
  {
   "nombre": "script + serif condensada",
   "categoria": "texto",
   "t_inicio": 0,
   "t_fin": 6.0,
   "descripcion": "Primera palabra en script/itálica de alto contraste y el resto en serif condensada de cine; gris azulado #C9D3DA con halo.",
   "como_replicar": "{it}display_it + display, tam 0.07, halo 6 px, centrado",
   "copiable": true
  },
  {
   "nombre": "textura de proyector",
   "categoria": "imagen",
   "t_inicio": 0,
   "t_fin": 6.0,
   "descripcion": "Negro azulado #080818 con viñeta, rayas, grano y parpadeo de luz como película proyectada.",
   "como_replicar": "acabado grano 0.07, viñeta 0.55, parpadeo 0.04; fondo #15161D",
   "copiable": true
  },
  {
   "nombre": "título de capítulo numerado",
   "categoria": "texto",
   "t_inicio": 4.2,
   "t_fin": 6.0,
   "descripcion": "«Primera (1) Pregunta» como intertítulo de película muda.",
   "como_replicar": "script pequeña encima de serif grande; 1.8 s",
   "copiable": true
  },
  {
   "nombre": "palabras dispersas alrededor de un objeto",
   "categoria": "texto",
   "t_inicio": 6.0,
   "t_fin": 9.0,
   "descripcion": "La carta queda al centro y las palabras de la voz aparecen una a una alrededor, en sans amarilla #F4E87A, como constelación.",
   "como_replicar": "modo disperso alrededor de la caja central, una palabra con cada palabra de la voz (words.json)",
   "copiable": true
  }
 ]
}
```

## EDL

```json
{
 "video": "Df8VjbCx4Ui",
 "duracion_s": 99.23,
 "resolucion": "1440x1080",
 "fps": 30,
 "formato": "marco",
 "planos": [
  {
   "n": 1,
   "inicio": 0.0,
   "fin": 4.2,
   "dur": 4.2,
   "imagen": "fondo negro azulado de proyección con viñeta, rayas y grano de película (4:3)",
   "camara": "quieta con leve parpadeo",
   "texto_en_pantalla": "pregunta de 3 renglones: primera palabra en script/itálica, resto en serif condensada, gris azulado con halo",
   "audio": "voz en off lee la pregunta (0–2.1 s) y dice que es la primera pregunta; música suave",
   "transicion_entrada": "corte"
  },
  {
   "n": 2,
   "inicio": 4.2,
   "fin": 6.0,
   "dur": 1.8,
   "imagen": "mismo fondo de proyección",
   "camara": "quieta",
   "texto_en_pantalla": "título «Primera (1) Pregunta» en serif grande con script encima",
   "audio": "voz; música",
   "transicion_entrada": "corte"
  },
  {
   "n": 3,
   "inicio": 6.0,
   "fin": 9.0,
   "dur": 3.0,
   "imagen": "carta de juego blanca al centro sobre negro",
   "camara": "quieta",
   "texto_en_pantalla": "palabras sueltas amarillas en sans aparecen alrededor de la carta siguiendo la voz",
   "audio": "voz lee la carta palabra por palabra",
   "transicion_entrada": "corte"
  },
  {
   "n": 4,
   "inicio": 9.0,
   "fin": 15.87,
   "dur": 6.87,
   "imagen": "mesa con vela, copas de vino y cajita del juego (cálido, de noche)",
   "camara": "fija",
   "texto_en_pantalla": "subtítulos amarillos palabra por palabra dispersos + garabatos",
   "audio": "voz responde",
   "transicion_entrada": "corte"
  },
  {
   "n": 5,
   "inicio": 15.87,
   "fin": 26.0,
   "dur": 10.13,
   "imagen": "cartas de colores en cenital, luego tomas caleidoscópicas",
   "camara": "fija / espejo",
   "texto_en_pantalla": "subtítulos amarillos dispersos",
   "audio": "voz explica las cartas",
   "transicion_entrada": "corte"
  },
  {
   "n": 6,
   "inicio": 26.0,
   "fin": 99.23,
   "dur": 73.23,
   "imagen": "vlog-ensayo: retratos con amigas, B/N, stickers, toma nocturna, producto y logo final",
   "camara": "varias",
   "texto_en_pantalla": "subtítulos amarillos palabra por palabra; cierre con titular rosa",
   "audio": "voz en primera persona + música",
   "transicion_entrada": "corte"
  }
 ],
 "nota": "el encargo pide los primeros 10 s; del resto se anota solo la estructura gruesa (40+ cortes, publicidad integrada de un juego de cartas)"
}
```
