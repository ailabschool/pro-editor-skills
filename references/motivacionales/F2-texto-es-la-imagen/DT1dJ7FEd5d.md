# F2-texto-es-la-imagen · DT1dJ7FEd5d
- Enlace: https://www.instagram.com/reel/DT1dJ7FEd5d/
- Nota del encargo: ojo entre hojas, serif amarilla con contorno
- Duración: None s · Vistas: None · Likes: 100672

## Diagnóstico


- **Duración** 18.4 s · **formato** 9:16 (1080x1920, 60 fps) · 14 planos; tras el gancho, 4 ciclos idénticos de 3.63 s.
- **Gancho 0–2 s**: cuatro macros surreales (boca, oreja, mano, ojo) a ~0.5 s mientras se escribe el tema; la palabra clave cae en una etiqueta de cinta rosa.
- **Desarrollo**: cuatro preguntas de pensamiento crítico; cada una se arma palabra por palabra sobre papel, su palabra clave cambia de fuente y cierra con un inserto (foto de pradera + tarjeta con la pregunta). **Remate**: la última pregunta queda en la tarjeta; el ciclo repetido hace de loop.
- **Texto**: serif de libro tipo Cormorant/Garamond, altura ≈ 11 % del ancho, renglones cortos alineados a la izquierda con sangría irregular, interlineado ~0.95. Rosa #E58E9C sobre amarillo #E8D898; crema #F3D9A6 sobre rosa #C87878. Palabra clave: versal negra extendida, itálica, monoespaciada o manuscrita. Entrada por corte cada ~0.28 s.
- **Imagen**: fotos surreales de estudio y una foto de paisaje vintage (cian/verde) con tarjeta; papeles con textura real. Sin movimiento de cámara.
- **Sonido**: música lo-fi sin voz; palabras en corcheas a ~107 BPM; los insertos caen en el inicio de compás.
- **Por qué funciona**: herramienta útil (4 preguntas para no opinar sin pensar) con estética de zine; se guarda y se manda a quien «opina de todo».
- **Se puede copiar**: el ciclo pregunta→palabra clave→tarjeta, las texturas de papel, la inversión de color. **No**: las fotos surreales ni las preguntas literales.

## Técnicas

```json
{
 "video": "DT1dJ7FEd5d",
 "familia": "F2",
 "techniques": [
  {
   "nombre": "gancho de 4 macros surreales",
   "categoria": "estructura",
   "t_inicio": 0,
   "t_fin": 2.0,
   "descripcion": "Cuatro fotos surreales de partes del cuerpo cambian cada ~0.5 s mientras se escribe el título del tema.",
   "como_replicar": "4 planos de 0.2–0.8 s; título en serif pequeña a la izquierda, palabra clave en etiqueta de cinta rosa",
   "copiable": true
  },
  {
   "nombre": "papel como fondo",
   "categoria": "imagen",
   "t_inicio": 2.0,
   "t_fin": 18.42,
   "descripcion": "Dos texturas de papel (amarillo doblado #E8D898, rosa arrugado #C87878) se alternan con las palabras; el color del texto se invierte (rosa sobre amarillo, crema sobre rosa).",
   "como_replicar": "fondos textura doblado/arrugado, alternar=palabra o cada 1.2 s, color_por_fondo [#E58E9C, #F3D9A6]",
   "copiable": true
  },
  {
   "nombre": "serif de libro grande",
   "categoria": "texto",
   "t_inicio": 2.0,
   "t_fin": 18.42,
   "descripcion": "Serif de alto contraste tipo Garamond/Cormorant, altura ≈ 11 % del ancho, renglones de 1–2 palabras alineados a la izquierda con sangrías irregulares.",
   "como_replicar": "garamond tam 0.11, interlineado 0.95, caja [0.1,0.2,0.8,0.6]",
   "copiable": true
  },
  {
   "nombre": "palabra clave con cambio de fuente",
   "categoria": "texto",
   "t_inicio": 3.5,
   "t_fin": 16.0,
   "descripcion": "La palabra que carga la pregunta cambia 3–4 veces de fuente (versal negra extendida, itálica, monoespaciada, manuscrita) y vuelve a la base.",
   "como_replicar": "clave ciclo 0.28 s, variantes 4, vueltas 1, parar_en base",
   "copiable": true
  },
  {
   "nombre": "inserto en tarjeta sobre foto",
   "categoria": "transicion",
   "t_inicio": 5.05,
   "t_fin": 18.42,
   "descripcion": "Al terminar cada pregunta, corte a una foto de paisaje con la misma pregunta impresa en una tarjeta de papel rosa flotando al centro.",
   "como_replicar": "rect con textura arrugado [0.27,0.2,0.46,0.34] + texto tam 0.055 centrado; 0.6 s",
   "copiable": true
  },
  {
   "nombre": "ciclo fijo por pregunta",
   "categoria": "ritmo",
   "t_inicio": 2.0,
   "t_fin": 18.42,
   "descripcion": "Cada pregunta dura exactamente 3.63 s; las palabras entran cada ~0.28 s (corcheas a ~107 BPM).",
   "como_replicar": "aparicion beat bpm 107 subdivision 2",
   "copiable": true
  }
 ]
}
```

## EDL

```json
{
 "video": "DT1dJ7FEd5d",
 "duracion_s": 18.42,
 "resolucion": "1080x1920",
 "fps": 60,
 "formato": "9:16",
 "planos": [
  {
   "n": 1,
   "inicio": 0.0,
   "fin": 0.18,
   "dur": 0.18,
   "imagen": "macro de boca con lengua de pétalos (surreal)",
   "camara": "quieta",
   "texto_en_pantalla": "«el» en serif blanca pequeña a la izquierda",
   "audio": "música lo-fi suave",
   "transicion_entrada": "corte"
  },
  {
   "n": 2,
   "inicio": 0.18,
   "fin": 0.65,
   "dur": 0.47,
   "imagen": "oreja con hongo de cerámica",
   "camara": "quieta",
   "texto_en_pantalla": "suma «HÁBITO» (versalitas espaciadas)",
   "audio": "música",
   "transicion_entrada": "corte"
  },
  {
   "n": 3,
   "inicio": 0.65,
   "fin": 1.17,
   "dur": 0.52,
   "imagen": "mano con hojas verdes pintadas",
   "camara": "quieta",
   "texto_en_pantalla": "suma «de»",
   "audio": "música",
   "transicion_entrada": "corte"
  },
  {
   "n": 4,
   "inicio": 1.17,
   "fin": 2.0,
   "dur": 0.83,
   "imagen": "ojo azul entre fresas/hojas",
   "camara": "quieta",
   "texto_en_pantalla": "palabra clave en cursiva sobre cinta rosa (etiqueta)",
   "audio": "música",
   "transicion_entrada": "corte"
  },
  {
   "n": 5,
   "inicio": 2.0,
   "fin": 3.43,
   "dur": 1.43,
   "imagen": "papel amarillo doblado en cuatro",
   "camara": "quieta",
   "texto_en_pantalla": "pregunta 1 en serif rosa, palabra por palabra",
   "audio": "música",
   "transicion_entrada": "corte"
  },
  {
   "n": 6,
   "inicio": 3.43,
   "fin": 5.05,
   "dur": 1.62,
   "imagen": "papel rosa arrugado",
   "camara": "quieta",
   "texto_en_pantalla": "pregunta 1 completa en crema; la palabra clave cambia de fuente (versal negra, itálica, monoespaciada)",
   "audio": "música",
   "transicion_entrada": "corte"
  },
  {
   "n": 7,
   "inicio": 5.05,
   "fin": 5.63,
   "dur": 0.58,
   "imagen": "foto: pradera con mujer acostada; tarjeta de papel rosa flotando con la pregunta 1 en pequeño",
   "camara": "quieta",
   "texto_en_pantalla": "pregunta 1 en la tarjeta",
   "audio": "música",
   "transicion_entrada": "corte"
  },
  {
   "n": 8,
   "inicio": 5.63,
   "fin": 7.07,
   "dur": 1.44,
   "imagen": "papel amarillo → rosa (alterna con cada palabra)",
   "camara": "quieta",
   "texto_en_pantalla": "pregunta 2 palabra por palabra",
   "audio": "música",
   "transicion_entrada": "corte"
  },
  {
   "n": 9,
   "inicio": 7.07,
   "fin": 8.68,
   "dur": 1.61,
   "imagen": "papel rosa arrugado",
   "camara": "quieta",
   "texto_en_pantalla": "palabra clave de la pregunta 2 cambia de fuente",
   "audio": "música",
   "transicion_entrada": "corte"
  },
  {
   "n": 10,
   "inicio": 8.68,
   "fin": 9.27,
   "dur": 0.59,
   "imagen": "pradera + tarjeta rosa con la pregunta 2",
   "camara": "quieta",
   "texto_en_pantalla": "pregunta 2 en la tarjeta",
   "audio": "música",
   "transicion_entrada": "corte"
  },
  {
   "n": 11,
   "inicio": 9.27,
   "fin": 12.32,
   "dur": 3.05,
   "imagen": "papel rosa / amarillo",
   "camara": "quieta",
   "texto_en_pantalla": "pregunta 3 palabra por palabra; palabra clave cambia (sans bold, manuscrita)",
   "audio": "música",
   "transicion_entrada": "corte"
  },
  {
   "n": 12,
   "inicio": 12.32,
   "fin": 12.9,
   "dur": 0.58,
   "imagen": "pradera + tarjeta",
   "camara": "quieta",
   "texto_en_pantalla": "pregunta 3 en la tarjeta",
   "audio": "música",
   "transicion_entrada": "corte"
  },
  {
   "n": 13,
   "inicio": 12.9,
   "fin": 15.95,
   "dur": 3.05,
   "imagen": "papel rosa / amarillo",
   "camara": "quieta",
   "texto_en_pantalla": "pregunta 4 palabra por palabra; palabra clave final cambia (versal, minúscula, negra)",
   "audio": "música",
   "transicion_entrada": "corte"
  },
  {
   "n": 14,
   "inicio": 15.95,
   "fin": 18.42,
   "dur": 2.47,
   "imagen": "pradera + tarjeta con la pregunta 4 / cierre",
   "camara": "quieta",
   "texto_en_pantalla": "pregunta 4 en la tarjeta",
   "audio": "música, baja al final",
   "transicion_entrada": "corte"
  }
 ],
 "nota": "ciclo exacto de 3.63 s por pregunta (13 corcheas de ~0.28 s): armado palabra por palabra, palabra clave que cambia de fuente, inserto en tarjeta"
}
```
