# F2-texto-es-la-imagen · DS5JwJEjAAD
- Enlace: https://www.instagram.com/reel/DS5JwJEjAAD/
- Nota del encargo: negro + tipografia crema escalonada
- Duración: None s · Vistas: None · Likes: 456025

## Diagnóstico


- **Duración** 8.5 s · **formato** 9:16 (720x1280) · sin cortes de imagen: 4 bloques de texto + 1 remate con cambio de fuente.
- **Gancho 0–3 s**: «Recuerda siempre…» aparece palabra a palabra en escalera, pequeño y al centro: hay que acercarse para leer.
- **Desarrollo**: dos frases entre comillas (lo que deberías decirte / lo que te dices) separadas por una transición con dos puntos. **Remate** 6.3–8.5 s: la palabra «yo» de la excusa cambia de fuente 6–7 veces y se queda en itálica manuscrita.
- **Texto**: mezcla de serif de libro tipo Garamond y grotesca negra tipo Helvetica Black, crema #F8F8D8 sobre negro #080808. Altura de letra 3–6 % del ancho, bloque centrado (≈ 40 % de la altura), interlineado negativo (~0.85) y cada renglón desplazado a la derecha. Entrada por corte cada ~0.27–0.30 s.
- **Imagen**: negro puro, sin grano, sin movimiento.
- **Sonido**: música instrumental (transcripción vacía, sin voz); el texto va a la rejilla del tempo.
- **Por qué funciona**: confronta una excusa común («así soy yo») en clave de crecimiento personal; se manda a alguien «que siempre dice eso». El juego tipográfico es la imagen.
- **Se puede copiar**: escalonado mixto serif/grotesca, el remate con cambio de fuente, el texto chico centrado. **No**: el texto literal (cita corta permitida: «así soy yo»), la música.

## Técnicas

```json
{
 "video": "DS5JwJEjAAD",
 "familia": "F2",
 "techniques": [
  {
   "nombre": "tipografía escalonada",
   "categoria": "texto",
   "t_inicio": 0,
   "t_fin": 8.48,
   "descripcion": "Cada palabra o renglón se coloca debajo y a la derecha del anterior, con interlineado negativo; el bloque queda pequeño al centro del cuadro (≈20 % del ancho).",
   "como_replicar": "modo escalonado, paso 0.04–0.07 del ancho por renglón, interlineado 0.82–0.92, bloque centrado",
   "copiable": true
  },
  {
   "nombre": "mezcla serif fina + grotesca negra",
   "categoria": "texto",
   "t_inicio": 0,
   "t_fin": 6.33,
   "descripcion": "Alterna una serif de libro (tipo Garamond, regular) con una grotesca negra condensada (tipo Helvetica Black) en la misma frase.",
   "como_replicar": "{g}garamond tam 0.035 / {s}sans_black tam 0.04 en 720 px de ancho; crema #F8F8D8 sobre #080808",
   "copiable": true
  },
  {
   "nombre": "palabra clave con cambio de fuente",
   "categoria": "texto",
   "t_inicio": 6.0,
   "t_fin": 8.48,
   "descripcion": "La última palabra (el yo de la excusa) cicla entre 4 estilos: negra grande, solo contorno, sans fina en mayúsculas e itálica manuscrita; se queda en la itálica.",
   "como_replicar": "clave.ciclo 0.27 s, variantes [sans_black grande, hueco, sans mayus, garamond_it], parar_en la itálica",
   "copiable": true
  },
  {
   "nombre": "texto chico al centro con mucho negro",
   "categoria": "imagen",
   "t_inicio": 0,
   "t_fin": 8.48,
   "descripcion": "El texto ocupa poco; el negro alrededor hace que se lea como cita íntima, no como cartel.",
   "como_replicar": "tam 0.035–0.05 del ancho; bloque en la zona 35–45 % de la altura",
   "copiable": true
  },
  {
   "nombre": "palabras a tempo",
   "categoria": "ritmo",
   "t_inicio": 0,
   "t_fin": 6.33,
   "descripcion": "Una palabra cada ~0.27–0.30 s, siempre por corte.",
   "como_replicar": "aparicion beat bpm ~105 subdivision 2",
   "copiable": true
  }
 ]
}
```

## EDL

```json
{
 "video": "DS5JwJEjAAD",
 "duracion_s": 8.48,
 "resolucion": "720x1280",
 "fps": 30,
 "formato": "9:16",
 "planos": [
  {
   "n": 1,
   "inicio": 0.0,
   "fin": 2.0,
   "dur": 2.0,
   "imagen": "negro liso",
   "camara": "quieta",
   "texto_en_pantalla": "bloque 1 escalonado (4 palabras, serif fina + grotesca negra)",
   "audio": "música instrumental suave",
   "transicion_entrada": "corte"
  },
  {
   "n": 2,
   "inicio": 2.0,
   "fin": 3.77,
   "dur": 1.77,
   "imagen": "negro liso",
   "camara": "quieta",
   "texto_en_pantalla": "bloque 2: frase entre comillas que se escalona a la derecha",
   "audio": "música",
   "transicion_entrada": "corte"
  },
  {
   "n": 3,
   "inicio": 3.77,
   "fin": 5.47,
   "dur": 1.7,
   "imagen": "negro liso",
   "camara": "quieta",
   "texto_en_pantalla": "bloque 3: frase de transición que termina en dos puntos",
   "audio": "música",
   "transicion_entrada": "corte"
  },
  {
   "n": 4,
   "inicio": 5.47,
   "fin": 6.33,
   "dur": 0.86,
   "imagen": "negro liso",
   "camara": "quieta",
   "texto_en_pantalla": "bloque 4: la frase-excusa en grotesca negra apilada",
   "audio": "música",
   "transicion_entrada": "corte"
  },
  {
   "n": 5,
   "inicio": 6.33,
   "fin": 8.48,
   "dur": 2.15,
   "imagen": "negro liso",
   "camara": "quieta",
   "texto_en_pantalla": "palabra clave final cambia de fuente cada ~0.27 s (negra, contorno, fina, itálica manuscrita)",
   "audio": "música",
   "transicion_entrada": "corte"
  }
 ],
 "nota": "no hay cortes de imagen: los 'planos' son bloques de texto; dentro de cada uno entra una palabra cada ~0.27–0.30 s"
}
```
