# F2-texto-es-la-imagen · Dd-ey9usUhT
- Enlace: https://www.instagram.com/reel/Dd-ey9usUhT/
- Nota del encargo: pared roja, serif blanca grande, mujer junto a ventana
- Duración: None s · Vistas: None · Likes: 756118

## Diagnóstico


- **Duración** 11.4 s · **formato** banda horizontal 16:9 (1072x608) centrada sobre negro · 38 «planos» de 0.30 s (cada uno = un cambio de fondo + una palabra) · 4 bloques de texto.
- **Gancho 0–3 s**: la pregunta se arma palabra por palabra en serif mayúsculas sobre la pared roja; el parpadeo foto/papel a corchea obliga a mirar.
- **Desarrollo**: pregunta (serif) → matiz (sans) → contra-pregunta (serif) → matiz (sans). **Remate**: termina en pregunta abierta; no hay cierre, el loop reengancha.
- **Texto**: serif editorial negrita tipo Playfair/Caslon en MAYÚSCULAS (alto de letra ≈ 6.5 % del ancho), interlineado 1.0, alineado a la izquierda (x≈10 %), arriba-izquierda de la banda. Sans regular tipo Inter para las frases 2 y 4. Blanco #FFFFFF sobre foto, carmesí #B81828 sobre papel #F8E8E8. Entra por corte, una palabra cada 0.30 s; nunca sale palabra a palabra, se corta el bloque completo.
- **Imagen**: foto quieta (mujer de espaldas, ventana a la ciudad), pared roja #481818 como espacio negativo, sin movimiento de cámara. Alterna con papel rayado claro y acuarela borgoña. Ni grano ni efectos.
- **Sonido**: pista musical (sin voz, la transcripción sale vacía); los ataques caen exactamente cada 0.30 s (≈100 BPM en corcheas) y cada cambio de fondo coincide con uno.
- **Por qué funciona**: es un dilema emocional universal (¿valió la pena aunque terminó mal?) que se manda «a quien pasó por eso» y pide responder en comentarios. El parpadeo rítmico retiene sin necesidad de video.
- **Se puede copiar**: banda, ritmo palabra=corchea, alternancia foto/papel con inversión de color, dupla serif/sans, estructura pregunta-matiz. **No**: el texto literal (cita corta: «WAS IT WORTH BEING HAPPY FOR A LITTLE BIT»), la foto ni la música.
- Skill: `02-skills/reel-texto-es-la-imagen` (preset pared + serif).

## Técnicas

```json
{
 "video": "Dd-ey9usUhT",
 "familia": "F2",
 "techniques": [
  {
   "nombre": "banda 16:9 sobre negro",
   "categoria": "imagen",
   "t_inicio": 0,
   "t_fin": 11.45,
   "descripcion": "Toda la pieza vive en una franja horizontal centrada (1072x608 dentro de 1080x1920); arriba y abajo negro.",
   "como_replicar": "marco banda alto 0.317 de la altura, centrada; el texto se mide contra la banda",
   "copiable": true
  },
  {
   "nombre": "palabra por palabra en rejilla de corchea",
   "categoria": "ritmo",
   "t_inicio": 0,
   "t_fin": 11.45,
   "descripcion": "Cada 0.30 s entra una palabra; la frase ya maquetada no se recoloca.",
   "como_replicar": "tiempos = desde + i*60/BPM/2 con BPM 100; layout calculado con la frase completa",
   "copiable": true
  },
  {
   "nombre": "fondo que parpadea con cada palabra",
   "categoria": "transicion",
   "t_inicio": 0,
   "t_fin": 11.45,
   "descripcion": "Con cada palabra el fondo salta entre la foto oscura y un papel claro; el color del texto se invierte (blanco sobre foto, carmesí sobre papel).",
   "como_replicar": "alternar=palabra, fondos [foto, papel #F8E8E8], color_por_fondo [#FFFFFF, #B81828]",
   "copiable": true
  },
  {
   "nombre": "dos voces tipográficas",
   "categoria": "texto",
   "t_inicio": 0,
   "t_fin": 11.45,
   "descripcion": "Las preguntas van en serif editorial negrita en mayúsculas (alto ~6.5 % del ancho); las respuestas en sans regular en minúsculas.",
   "como_replicar": "serif_bold mayus tam 0.065; sans tam 0.066; alineado a la izquierda, x=0.10 del ancho, arriba-izquierda de la banda",
   "copiable": true
  },
  {
   "nombre": "pared de color como lienzo",
   "categoria": "color",
   "t_inicio": 0,
   "t_fin": 3.6,
   "descripcion": "La foto aporta una pared roja lisa a la izquierda que funciona como espacio negativo para el texto; el sujeto queda a la derecha.",
   "como_replicar": "imagen con sujeto en el tercio derecho; si la pared no es roja, tinte #6E1A24 al 60 %",
   "copiable": true
  },
  {
   "nombre": "textura de acuarela para la contra",
   "categoria": "imagen",
   "t_inicio": 3.6,
   "t_fin": 6.0,
   "descripcion": "En las frases secundarias el fondo fotográfico se cambia por una acuarela del mismo tono.",
   "como_replicar": "textura acuarela #A23A4C",
   "copiable": true
  },
  {
   "nombre": "cuatro frases en pregunta-respuesta",
   "categoria": "estructura",
   "t_inicio": 0,
   "t_fin": 11.45,
   "descripcion": "Pregunta / matiz / contra-pregunta / matiz: dilema sin resolver que pide comentar.",
   "como_replicar": "4 bloques de 2.4–3.6 s; terminar en pregunta abierta",
   "copiable": true
  }
 ]
}
```

## EDL

```json
{
 "video": "Dd-ey9usUhT",
 "duracion_s": 11.45,
 "resolucion": "1080x1920",
 "fps": 30,
 "formato": "banda horizontal",
 "planos": [
  {
   "n": 1,
   "inicio": 0.0,
   "fin": 0.3,
   "dur": 0.3,
   "imagen": "foto de mujer de espaldas junto a ventana, pared roja oscura (banda 16:9) — banda centrada sobre negro",
   "camara": "quieta",
   "texto_en_pantalla": "pregunta 1 en serif mayúsculas (se arma palabra por palabra)",
   "audio": "pista musical suave, cada corte cae en corchea (~100 BPM)",
   "transicion_entrada": "corte"
  },
  {
   "n": 2,
   "inicio": 0.3,
   "fin": 0.6,
   "dur": 0.3,
   "imagen": "papel rosa pálido con rayado vertical fino — banda centrada sobre negro",
   "camara": "quieta",
   "texto_en_pantalla": "pregunta 1 en serif mayúsculas (se arma palabra por palabra) · sigue sumando una palabra",
   "audio": "pista musical suave, cada corte cae en corchea (~100 BPM)",
   "transicion_entrada": "corte"
  },
  {
   "n": 3,
   "inicio": 0.6,
   "fin": 0.9,
   "dur": 0.3,
   "imagen": "foto de mujer de espaldas junto a ventana, pared roja oscura (banda 16:9) — banda centrada sobre negro",
   "camara": "quieta",
   "texto_en_pantalla": "pregunta 1 en serif mayúsculas (se arma palabra por palabra) · sigue sumando una palabra",
   "audio": "pista musical suave, cada corte cae en corchea (~100 BPM)",
   "transicion_entrada": "corte"
  },
  {
   "n": 4,
   "inicio": 0.9,
   "fin": 1.2,
   "dur": 0.3,
   "imagen": "papel rosa pálido con rayado vertical fino — banda centrada sobre negro",
   "camara": "quieta",
   "texto_en_pantalla": "pregunta 1 en serif mayúsculas (se arma palabra por palabra) · sigue sumando una palabra",
   "audio": "pista musical suave, cada corte cae en corchea (~100 BPM)",
   "transicion_entrada": "corte"
  },
  {
   "n": 5,
   "inicio": 1.2,
   "fin": 1.5,
   "dur": 0.3,
   "imagen": "foto de mujer de espaldas junto a ventana, pared roja oscura (banda 16:9) — banda centrada sobre negro",
   "camara": "quieta",
   "texto_en_pantalla": "pregunta 1 en serif mayúsculas (se arma palabra por palabra) · sigue sumando una palabra",
   "audio": "pista musical suave, cada corte cae en corchea (~100 BPM)",
   "transicion_entrada": "corte"
  },
  {
   "n": 6,
   "inicio": 1.5,
   "fin": 1.8,
   "dur": 0.3,
   "imagen": "papel rosa pálido con rayado vertical fino — banda centrada sobre negro",
   "camara": "quieta",
   "texto_en_pantalla": "pregunta 1 en serif mayúsculas (se arma palabra por palabra) · sigue sumando una palabra",
   "audio": "pista musical suave, cada corte cae en corchea (~100 BPM)",
   "transicion_entrada": "corte"
  },
  {
   "n": 7,
   "inicio": 1.8,
   "fin": 2.1,
   "dur": 0.3,
   "imagen": "foto de mujer de espaldas junto a ventana, pared roja oscura (banda 16:9) — banda centrada sobre negro",
   "camara": "quieta",
   "texto_en_pantalla": "pregunta 1 en serif mayúsculas (se arma palabra por palabra) · sigue sumando una palabra",
   "audio": "pista musical suave, cada corte cae en corchea (~100 BPM)",
   "transicion_entrada": "corte"
  },
  {
   "n": 8,
   "inicio": 2.1,
   "fin": 2.4,
   "dur": 0.3,
   "imagen": "papel rosa pálido con rayado vertical fino — banda centrada sobre negro",
   "camara": "quieta",
   "texto_en_pantalla": "pregunta 1 en serif mayúsculas (se arma palabra por palabra) · sigue sumando una palabra",
   "audio": "pista musical suave, cada corte cae en corchea (~100 BPM)",
   "transicion_entrada": "corte"
  },
  {
   "n": 9,
   "inicio": 2.4,
   "fin": 2.7,
   "dur": 0.3,
   "imagen": "foto de mujer de espaldas junto a ventana, pared roja oscura (banda 16:9) — banda centrada sobre negro",
   "camara": "quieta",
   "texto_en_pantalla": "pregunta 1 en serif mayúsculas (se arma palabra por palabra) · sigue sumando una palabra",
   "audio": "pista musical suave, cada corte cae en corchea (~100 BPM)",
   "transicion_entrada": "corte"
  },
  {
   "n": 10,
   "inicio": 2.7,
   "fin": 3.0,
   "dur": 0.3,
   "imagen": "papel rosa pálido con rayado vertical fino — banda centrada sobre negro",
   "camara": "quieta",
   "texto_en_pantalla": "pregunta 1 en serif mayúsculas (se arma palabra por palabra) · sigue sumando una palabra",
   "audio": "pista musical suave, cada corte cae en corchea (~100 BPM)",
   "transicion_entrada": "corte"
  },
  {
   "n": 11,
   "inicio": 3.0,
   "fin": 3.3,
   "dur": 0.3,
   "imagen": "foto de mujer de espaldas junto a ventana, pared roja oscura (banda 16:9) — banda centrada sobre negro",
   "camara": "quieta",
   "texto_en_pantalla": "pregunta 1 en serif mayúsculas (se arma palabra por palabra) · sigue sumando una palabra",
   "audio": "pista musical suave, cada corte cae en corchea (~100 BPM)",
   "transicion_entrada": "corte"
  },
  {
   "n": 12,
   "inicio": 3.3,
   "fin": 3.6,
   "dur": 0.3,
   "imagen": "papel rosa pálido con rayado vertical fino — banda centrada sobre negro",
   "camara": "quieta",
   "texto_en_pantalla": "pregunta 1 en serif mayúsculas (se arma palabra por palabra) · sigue sumando una palabra",
   "audio": "pista musical suave, cada corte cae en corchea (~100 BPM)",
   "transicion_entrada": "corte"
  },
  {
   "n": 13,
   "inicio": 3.6,
   "fin": 3.9,
   "dur": 0.3,
   "imagen": "textura de acuarela borgoña — banda centrada sobre negro",
   "camara": "quieta",
   "texto_en_pantalla": "frase 2 en sans (minúsculas)",
   "audio": "pista musical suave, cada corte cae en corchea (~100 BPM)",
   "transicion_entrada": "corte"
  },
  {
   "n": 14,
   "inicio": 3.9,
   "fin": 4.2,
   "dur": 0.3,
   "imagen": "papel rosa pálido con rayado vertical fino — banda centrada sobre negro",
   "camara": "quieta",
   "texto_en_pantalla": "frase 2 en sans (minúsculas) · sigue sumando una palabra",
   "audio": "pista musical suave, cada corte cae en corchea (~100 BPM)",
   "transicion_entrada": "corte"
  },
  {
   "n": 15,
   "inicio": 4.2,
   "fin": 4.5,
   "dur": 0.3,
   "imagen": "textura de acuarela borgoña — banda centrada sobre negro",
   "camara": "quieta",
   "texto_en_pantalla": "frase 2 en sans (minúsculas) · sigue sumando una palabra",
   "audio": "pista musical suave, cada corte cae en corchea (~100 BPM)",
   "transicion_entrada": "corte"
  },
  {
   "n": 16,
   "inicio": 4.5,
   "fin": 4.8,
   "dur": 0.3,
   "imagen": "papel rosa pálido con rayado vertical fino — banda centrada sobre negro",
   "camara": "quieta",
   "texto_en_pantalla": "frase 2 en sans (minúsculas) · sigue sumando una palabra",
   "audio": "pista musical suave, cada corte cae en corchea (~100 BPM)",
   "transicion_entrada": "corte"
  },
  {
   "n": 17,
   "inicio": 4.8,
   "fin": 5.1,
   "dur": 0.3,
   "imagen": "textura de acuarela borgoña — banda centrada sobre negro",
   "camara": "quieta",
   "texto_en_pantalla": "frase 2 en sans (minúsculas) · sigue sumando una palabra",
   "audio": "pista musical suave, cada corte cae en corchea (~100 BPM)",
   "transicion_entrada": "corte"
  },
  {
   "n": 18,
   "inicio": 5.1,
   "fin": 5.4,
   "dur": 0.3,
   "imagen": "papel rosa pálido con rayado vertical fino — banda centrada sobre negro",
   "camara": "quieta",
   "texto_en_pantalla": "frase 2 en sans (minúsculas) · sigue sumando una palabra",
   "audio": "pista musical suave, cada corte cae en corchea (~100 BPM)",
   "transicion_entrada": "corte"
  },
  {
   "n": 19,
   "inicio": 5.4,
   "fin": 5.7,
   "dur": 0.3,
   "imagen": "textura de acuarela borgoña — banda centrada sobre negro",
   "camara": "quieta",
   "texto_en_pantalla": "frase 2 en sans (minúsculas) · sigue sumando una palabra",
   "audio": "pista musical suave, cada corte cae en corchea (~100 BPM)",
   "transicion_entrada": "corte"
  },
  {
   "n": 20,
   "inicio": 5.7,
   "fin": 6.0,
   "dur": 0.3,
   "imagen": "papel rosa pálido con rayado vertical fino — banda centrada sobre negro",
   "camara": "quieta",
   "texto_en_pantalla": "frase 2 en sans (minúsculas) · sigue sumando una palabra",
   "audio": "pista musical suave, cada corte cae en corchea (~100 BPM)",
   "transicion_entrada": "corte"
  },
  {
   "n": 21,
   "inicio": 6.0,
   "fin": 6.3,
   "dur": 0.3,
   "imagen": "foto de mujer de espaldas junto a ventana, pared roja oscura (banda 16:9) — banda centrada sobre negro",
   "camara": "quieta",
   "texto_en_pantalla": "pregunta 3 en serif mayúsculas",
   "audio": "pista musical suave, cada corte cae en corchea (~100 BPM)",
   "transicion_entrada": "corte"
  },
  {
   "n": 22,
   "inicio": 6.3,
   "fin": 6.6,
   "dur": 0.3,
   "imagen": "papel rosa pálido con rayado vertical fino — banda centrada sobre negro",
   "camara": "quieta",
   "texto_en_pantalla": "pregunta 3 en serif mayúsculas · sigue sumando una palabra",
   "audio": "pista musical suave, cada corte cae en corchea (~100 BPM)",
   "transicion_entrada": "corte"
  },
  {
   "n": 23,
   "inicio": 6.6,
   "fin": 6.9,
   "dur": 0.3,
   "imagen": "foto de mujer de espaldas junto a ventana, pared roja oscura (banda 16:9) — banda centrada sobre negro",
   "camara": "quieta",
   "texto_en_pantalla": "pregunta 3 en serif mayúsculas · sigue sumando una palabra",
   "audio": "pista musical suave, cada corte cae en corchea (~100 BPM)",
   "transicion_entrada": "corte"
  },
  {
   "n": 24,
   "inicio": 6.9,
   "fin": 7.2,
   "dur": 0.3,
   "imagen": "papel rosa pálido con rayado vertical fino — banda centrada sobre negro",
   "camara": "quieta",
   "texto_en_pantalla": "pregunta 3 en serif mayúsculas · sigue sumando una palabra",
   "audio": "pista musical suave, cada corte cae en corchea (~100 BPM)",
   "transicion_entrada": "corte"
  },
  {
   "n": 25,
   "inicio": 7.2,
   "fin": 7.5,
   "dur": 0.3,
   "imagen": "foto de mujer de espaldas junto a ventana, pared roja oscura (banda 16:9) — banda centrada sobre negro",
   "camara": "quieta",
   "texto_en_pantalla": "pregunta 3 en serif mayúsculas · sigue sumando una palabra",
   "audio": "pista musical suave, cada corte cae en corchea (~100 BPM)",
   "transicion_entrada": "corte"
  },
  {
   "n": 26,
   "inicio": 7.5,
   "fin": 7.8,
   "dur": 0.3,
   "imagen": "papel rosa pálido con rayado vertical fino — banda centrada sobre negro",
   "camara": "quieta",
   "texto_en_pantalla": "pregunta 3 en serif mayúsculas · sigue sumando una palabra",
   "audio": "pista musical suave, cada corte cae en corchea (~100 BPM)",
   "transicion_entrada": "corte"
  },
  {
   "n": 27,
   "inicio": 7.8,
   "fin": 8.1,
   "dur": 0.3,
   "imagen": "foto de mujer de espaldas junto a ventana, pared roja oscura (banda 16:9) — banda centrada sobre negro",
   "camara": "quieta",
   "texto_en_pantalla": "pregunta 3 en serif mayúsculas · sigue sumando una palabra",
   "audio": "pista musical suave, cada corte cae en corchea (~100 BPM)",
   "transicion_entrada": "corte"
  },
  {
   "n": 28,
   "inicio": 8.1,
   "fin": 8.4,
   "dur": 0.3,
   "imagen": "papel rosa pálido con rayado vertical fino — banda centrada sobre negro",
   "camara": "quieta",
   "texto_en_pantalla": "pregunta 3 en serif mayúsculas · sigue sumando una palabra",
   "audio": "pista musical suave, cada corte cae en corchea (~100 BPM)",
   "transicion_entrada": "corte"
  },
  {
   "n": 29,
   "inicio": 8.4,
   "fin": 8.7,
   "dur": 0.3,
   "imagen": "foto de mujer de espaldas junto a ventana, pared roja oscura (banda 16:9) — banda centrada sobre negro",
   "camara": "quieta",
   "texto_en_pantalla": "pregunta 3 en serif mayúsculas · sigue sumando una palabra",
   "audio": "pista musical suave, cada corte cae en corchea (~100 BPM)",
   "transicion_entrada": "corte"
  },
  {
   "n": 30,
   "inicio": 8.7,
   "fin": 9.0,
   "dur": 0.3,
   "imagen": "textura de acuarela borgoña — banda centrada sobre negro",
   "camara": "quieta",
   "texto_en_pantalla": "frase 4 en sans",
   "audio": "pista musical suave, cada corte cae en corchea (~100 BPM)",
   "transicion_entrada": "corte"
  },
  {
   "n": 31,
   "inicio": 9.0,
   "fin": 9.3,
   "dur": 0.3,
   "imagen": "papel rosa pálido con rayado vertical fino — banda centrada sobre negro",
   "camara": "quieta",
   "texto_en_pantalla": "frase 4 en sans · sigue sumando una palabra",
   "audio": "pista musical suave, cada corte cae en corchea (~100 BPM)",
   "transicion_entrada": "corte"
  },
  {
   "n": 32,
   "inicio": 9.3,
   "fin": 9.6,
   "dur": 0.3,
   "imagen": "textura de acuarela borgoña — banda centrada sobre negro",
   "camara": "quieta",
   "texto_en_pantalla": "frase 4 en sans · sigue sumando una palabra",
   "audio": "pista musical suave, cada corte cae en corchea (~100 BPM)",
   "transicion_entrada": "corte"
  },
  {
   "n": 33,
   "inicio": 9.6,
   "fin": 9.9,
   "dur": 0.3,
   "imagen": "papel rosa pálido con rayado vertical fino — banda centrada sobre negro",
   "camara": "quieta",
   "texto_en_pantalla": "frase 4 en sans · sigue sumando una palabra",
   "audio": "pista musical suave, cada corte cae en corchea (~100 BPM)",
   "transicion_entrada": "corte"
  },
  {
   "n": 34,
   "inicio": 9.9,
   "fin": 10.2,
   "dur": 0.3,
   "imagen": "textura de acuarela borgoña — banda centrada sobre negro",
   "camara": "quieta",
   "texto_en_pantalla": "frase 4 en sans · sigue sumando una palabra",
   "audio": "pista musical suave, cada corte cae en corchea (~100 BPM)",
   "transicion_entrada": "corte"
  },
  {
   "n": 35,
   "inicio": 10.2,
   "fin": 10.5,
   "dur": 0.3,
   "imagen": "papel rosa pálido con rayado vertical fino — banda centrada sobre negro",
   "camara": "quieta",
   "texto_en_pantalla": "frase 4 en sans · sigue sumando una palabra",
   "audio": "pista musical suave, cada corte cae en corchea (~100 BPM)",
   "transicion_entrada": "corte"
  },
  {
   "n": 36,
   "inicio": 10.5,
   "fin": 10.8,
   "dur": 0.3,
   "imagen": "textura de acuarela borgoña — banda centrada sobre negro",
   "camara": "quieta",
   "texto_en_pantalla": "frase 4 en sans · sigue sumando una palabra",
   "audio": "pista musical suave, cada corte cae en corchea (~100 BPM)",
   "transicion_entrada": "corte"
  },
  {
   "n": 37,
   "inicio": 10.8,
   "fin": 11.1,
   "dur": 0.3,
   "imagen": "papel rosa pálido con rayado vertical fino — banda centrada sobre negro",
   "camara": "quieta",
   "texto_en_pantalla": "frase 4 en sans · sigue sumando una palabra",
   "audio": "pista musical suave, cada corte cae en corchea (~100 BPM)",
   "transicion_entrada": "corte"
  },
  {
   "n": 38,
   "inicio": 11.1,
   "fin": 11.4,
   "dur": 0.3,
   "imagen": "textura de acuarela borgoña — banda centrada sobre negro",
   "camara": "quieta",
   "texto_en_pantalla": "frase 4 en sans · sigue sumando una palabra",
   "audio": "pista musical suave, cada corte cae en corchea (~100 BPM)",
   "transicion_entrada": "corte"
  },
  {
   "n": 39,
   "inicio": 11.4,
   "fin": 11.45,
   "dur": 0.05,
   "imagen": "papel rosa pálido con rayado vertical fino — banda centrada sobre negro",
   "camara": "quieta",
   "texto_en_pantalla": "frase 4 en sans · sigue sumando una palabra",
   "audio": "pista musical suave, cada corte cae en corchea (~100 BPM)",
   "transicion_entrada": "corte"
  }
 ],
 "nota": "cada plano dura 0.30 s (9 cuadros): el fondo alterna foto/papel (o acuarela/papel) y se suma una palabra en cada cambio"
}
```
