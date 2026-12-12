# F2-texto-es-la-imagen · DgENRnqt53w
- Enlace: https://www.instagram.com/reel/DgENRnqt53w/
- Nota del encargo: texto palabra por palabra sobre negro con voz; palabra clave sobre imagen con tipografia que cambia
- Duración: None s · Vistas: None · Likes: 76424

## Diagnóstico


- **Duración** 45.5 s · **formato** 9:16 (716x1274) · 13 planos: 8 de texto sobre negro y 5 de imagen en tarjeta con palabra clave; media ≈ 3.5 s.
- **Gancho 0–3 s**: la primera palabra aparece con la voz en t=0.05 y el texto crece al ritmo de la locución; la frase del primer mito se corta antes del final (curiosidad).
- **Desarrollo**: 5 mitos (Ícaro, Sísifo, Faetón, Orfeo, Pandora) con la misma mecánica: frase palabra por palabra → corte a un dibujo en libreta → la palabra clave que completa la frase cambia de fuente. **Remate** 39.7–45.5 s: la palabra final (esperanza) queda sola, diminuta, sobre negro.
- **Texto**: grotesca condensada muy negra en MAYÚSCULAS tipo Anton, blanca, altura ≈ 13–15 % del ancho, arriba-izquierda, justificada a ambos lados (huecos grandes en renglones de 2 palabras), interlineado ~1.0. Palabra clave sobre imagen centrada, cicla manuscrita/gótica/versal cada ~0.25 s.
- **Imagen**: negro puro; imágenes en tarjeta redondeada (radio ≈ 4 %) al centro: dibujos a lápiz propios en libreta de espiral y una pintura de dominio público al final.
- **Sonido**: voz masculina en inglés, pausada (~140 ppm), con pausas antes de cada palabra clave; música instrumental suave; la entrada de cada imagen coincide con la pausa.
- **Por qué funciona**: frases célebres de mitología sobre fracasar con dignidad; el patrón se aprende al primer mito y el espectador anticipa la palabra clave. Se comparte entre artistas/estudiantes.
- **Se puede copiar**: sincronía palabra-voz, condensada justificada, frase cortada + palabra clave sobre imagen con cambio de fuente, cierre por vaciado. **No**: los dibujos, la locución, las citas literales (son de autores; parafrasear o atribuir).

## Técnicas

```json
{
 "video": "DgENRnqt53w",
 "familia": "F2",
 "techniques": [
  {
   "nombre": "palabra por palabra sincronizada con la voz",
   "categoria": "texto",
   "t_inicio": 0,
   "t_fin": 39.67,
   "descripcion": "Cada palabra aparece en el instante en que la voz la dice (Icarus 0.05, laughed 0.89, as 1.37…).",
   "como_replicar": "tiempos de words.json, adelanto 0–0.03 s, entrada por corte",
   "copiable": true
  },
  {
   "nombre": "grotesca condensada justificada",
   "categoria": "texto",
   "t_inicio": 0,
   "t_fin": 39.67,
   "descripcion": "Mayúsculas en grotesca condensada muy negra (tipo Anton/Bebas), blanca, arriba-izquierda, justificada a ambos lados: los espacios se abren mucho en renglones cortos.",
   "como_replicar": "condensada tam 0.13–0.15, modo justificado, caja [0.04,0.06,0.92,0.6], interlineado 1.0",
   "copiable": true
  },
  {
   "nombre": "la voz se interrumpe y la imagen completa la frase",
   "categoria": "estructura",
   "t_inicio": 5.03,
   "t_fin": 7.5,
   "descripcion": "La frase se corta justo antes de su palabra clave; corte a la imagen y la palabra clave aparece sobre ella.",
   "como_replicar": "escena de texto termina en la palabra anterior; nueva escena con imagen + palabra clave (1 sola palabra)",
   "copiable": true
  },
  {
   "nombre": "palabra clave con fuente que cambia",
   "categoria": "texto",
   "t_inicio": 5.03,
   "t_fin": 7.5,
   "descripcion": "Sobre la imagen, la palabra clave cicla cada ~0.25 s entre manuscrita, blackletter y versal serif, y se queda en una.",
   "como_replicar": "clave variantes [mano, gotica, serif_bold mayus], ciclo 0.2–0.25, vueltas 2",
   "copiable": true
  },
  {
   "nombre": "imagen en tarjeta redondeada",
   "categoria": "imagen",
   "t_inicio": 5.03,
   "t_fin": 42.3,
   "descripcion": "La imagen nunca llena la pantalla: tarjeta vertical con esquinas redondeadas (radio ≈ 4 % del ancho) centrada sobre negro.",
   "como_replicar": "imagen caja [0.1,0.24,0.8,0.52], radio 0.04",
   "copiable": true
  },
  {
   "nombre": "estructura de lista de mitos",
   "categoria": "estructura",
   "t_inicio": 0,
   "t_fin": 45.54,
   "descripcion": "5 mitos con la misma forma (frase → palabra clave sobre imagen); el último deja la palabra clave sola y pequeña: cierre por vaciado.",
   "como_replicar": "bloques de 5–9 s; último plano 3 s de palabra sola",
   "copiable": true
  }
 ]
}
```

## EDL

```json
{
 "video": "DgENRnqt53w",
 "duracion_s": 45.54,
 "resolucion": "716x1274",
 "fps": 30,
 "formato": "9:16",
 "planos": [
  {
   "n": 1,
   "inicio": 0.0,
   "fin": 2.2,
   "dur": 2.2,
   "imagen": "negro",
   "camara": "quieta",
   "texto_en_pantalla": "frase 1 del mito 1 palabra por palabra",
   "audio": "voz masculina leyendo (inglés), música instrumental épica suave",
   "transicion_entrada": "corte"
  },
  {
   "n": 2,
   "inicio": 2.2,
   "fin": 5.03,
   "dur": 2.83,
   "imagen": "negro",
   "camara": "quieta",
   "texto_en_pantalla": "frase 2 (se interrumpe antes de la palabra clave)",
   "audio": "voz masculina leyendo (inglés), música instrumental épica suave",
   "transicion_entrada": "corte"
  },
  {
   "n": 3,
   "inicio": 5.03,
   "fin": 7.5,
   "dur": 2.47,
   "imagen": "tarjeta redondeada con foto de dibujo a lápiz en libreta de espiral",
   "camara": "foto fija en tarjeta",
   "texto_en_pantalla": "palabra clave del mito 1 sobre el dibujo, cambia de fuente (manuscrita, gótica, versal) ",
   "audio": "voz masculina leyendo (inglés), música instrumental épica suave",
   "transicion_entrada": "corte"
  },
  {
   "n": 4,
   "inicio": 7.5,
   "fin": 12.27,
   "dur": 4.77,
   "imagen": "negro",
   "camara": "quieta",
   "texto_en_pantalla": "frase del mito 2 palabra por palabra (justificada)",
   "audio": "voz masculina leyendo (inglés), música instrumental épica suave",
   "transicion_entrada": "corte"
  },
  {
   "n": 5,
   "inicio": 12.27,
   "fin": 14.37,
   "dur": 2.1,
   "imagen": "negro",
   "camara": "quieta",
   "texto_en_pantalla": "frase corta de cierre del mito 2",
   "audio": "voz masculina leyendo (inglés), música instrumental épica suave",
   "transicion_entrada": "corte"
  },
  {
   "n": 6,
   "inicio": 14.37,
   "fin": 17.07,
   "dur": 2.7,
   "imagen": "tarjeta con dibujo (Sísifo)",
   "camara": "foto fija en tarjeta",
   "texto_en_pantalla": "palabra clave del mito 2 cambia de fuente",
   "audio": "voz masculina leyendo (inglés), música instrumental épica suave",
   "transicion_entrada": "corte"
  },
  {
   "n": 7,
   "inicio": 17.07,
   "fin": 22.6,
   "dur": 5.53,
   "imagen": "negro",
   "camara": "quieta",
   "texto_en_pantalla": "mito 3 palabra por palabra",
   "audio": "voz masculina leyendo (inglés), música instrumental épica suave",
   "transicion_entrada": "corte"
  },
  {
   "n": 8,
   "inicio": 22.6,
   "fin": 25.37,
   "dur": 2.77,
   "imagen": "tarjeta con dibujo",
   "camara": "foto fija en tarjeta",
   "texto_en_pantalla": "palabra clave del mito 3 cambia de fuente",
   "audio": "voz masculina leyendo (inglés), música instrumental épica suave",
   "transicion_entrada": "corte"
  },
  {
   "n": 9,
   "inicio": 25.37,
   "fin": 31.07,
   "dur": 5.7,
   "imagen": "negro",
   "camara": "quieta",
   "texto_en_pantalla": "mito 4 palabra por palabra",
   "audio": "voz masculina leyendo (inglés), música instrumental épica suave",
   "transicion_entrada": "corte"
  },
  {
   "n": 10,
   "inicio": 31.07,
   "fin": 33.93,
   "dur": 2.86,
   "imagen": "tarjeta con dibujo",
   "camara": "foto fija en tarjeta",
   "texto_en_pantalla": "palabra clave del mito 4 cambia de fuente",
   "audio": "voz masculina leyendo (inglés), música instrumental épica suave",
   "transicion_entrada": "corte"
  },
  {
   "n": 11,
   "inicio": 33.93,
   "fin": 39.67,
   "dur": 5.74,
   "imagen": "negro",
   "camara": "quieta",
   "texto_en_pantalla": "mito 5 palabra por palabra",
   "audio": "voz masculina leyendo (inglés), música instrumental épica suave",
   "transicion_entrada": "corte"
  },
  {
   "n": 12,
   "inicio": 39.67,
   "fin": 42.3,
   "dur": 2.63,
   "imagen": "pintura de dominio público en tarjeta",
   "camara": "foto fija en tarjeta",
   "texto_en_pantalla": "palabra clave final sobre la pintura",
   "audio": "voz masculina leyendo (inglés), música instrumental épica suave",
   "transicion_entrada": "corte"
  },
  {
   "n": 13,
   "inicio": 42.3,
   "fin": 45.54,
   "dur": 3.24,
   "imagen": "negro",
   "camara": "quieta",
   "texto_en_pantalla": "la palabra clave final queda sola, pequeña, sobre negro",
   "audio": "voz masculina leyendo (inglés), música instrumental épica suave",
   "transicion_entrada": "corte"
  }
 ]
}
```
