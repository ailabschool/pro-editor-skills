# F2-texto-es-la-imagen · DeQfwv1z1-D
- Enlace: https://www.instagram.com/reel/DeQfwv1z1-D/
- Nota del encargo: pared borgona, telefono vintage, serif a la izquierda
- Duración: None s · Vistas: None · Likes: 363701

## Diagnóstico


- **Duración** 7.8 s · **formato** banda 16:9 sobre negro · 26 cambios de 0.30 s · 3 bloques de texto.
- **Gancho 0–3 s**: afirmación provocadora que se arma palabra por palabra en serif mayúsculas; el teléfono (símbolo de «llamar de más») ya cuenta la historia.
- **Desarrollo y remate**: razón en sans (3–6 s) y orden final de dos palabras en serif (6–7.8 s). El final seco invita a repetir y compartir.
- **Texto**: serif negrita en MAYÚSCULAS (alto ≈ 5 % del ancho), arriba-izquierda (x≈10 %, y≈12 % de la banda), interlineado 1.0; sans regular para la razón. Blanco sobre foto, carmesí #B81828 sobre papel claro. Una palabra por cambio de fondo.
- **Imagen**: bodegón quieto (teléfono crema, cable rojo, mesa de madera), pared #581808 con viñeta; alterna con papel rayado. Sin grano.
- **Sonido**: música sin voz; ataques cada ~0.28–0.30 s alineados con los cambios.
- **Por qué funciona**: frase de «autorrespeto» que la gente se reenvía como indirecta; corta (8 s) y se ve dos veces.
- **Se puede copiar**: el objeto-símbolo con pared lisa, el parpadeo foto/papel, la estructura tesis-razón-orden. **No**: la frase literal ni la foto.

## Técnicas

```json
{
 "video": "DeQfwv1z1-D",
 "familia": "F2",
 "techniques": [
  {
   "nombre": "bodegón con objeto-símbolo",
   "categoria": "imagen",
   "t_inicio": 0,
   "t_fin": 7.83,
   "descripcion": "El sujeto es un objeto (teléfono antiguo) abajo a la derecha; el resto es pared lisa para el texto.",
   "como_replicar": "objeto en el cuadrante inferior derecho, 30 % del ancho; pared #581808 con viñeta",
   "copiable": true
  },
  {
   "nombre": "fondo que parpadea con cada palabra",
   "categoria": "transicion",
   "t_inicio": 0,
   "t_fin": 7.83,
   "descripcion": "Igual que F2-01: foto/papel alternan a corchea y el texto invierte su color.",
   "como_replicar": "alternar=palabra; color_por_fondo [#FFFFFF, #B81828]",
   "copiable": true
  },
  {
   "nombre": "tres golpes: tesis, razón, orden",
   "categoria": "estructura",
   "t_inicio": 0,
   "t_fin": 7.83,
   "descripcion": "Afirmación tajante / explicación fría / orden de dos palabras.",
   "como_replicar": "3 bloques de 3.0, 3.0 y 1.8 s",
   "copiable": true
  },
  {
   "nombre": "serif mayúsculas pequeña arriba-izquierda",
   "categoria": "texto",
   "t_inicio": 0,
   "t_fin": 3.0,
   "descripcion": "Bloque de 4 renglones arriba-izquierda, tamaño menor que F2-01 porque la frase es más larga.",
   "como_replicar": "serif_bold tam 0.05, x 0.10, y 0.12 de la banda",
   "copiable": true
  }
 ]
}
```

## EDL

```json
{
 "video": "DeQfwv1z1-D",
 "duracion_s": 7.83,
 "resolucion": "1080x1920",
 "fps": 30,
 "formato": "banda horizontal",
 "planos": [
  {
   "n": 1,
   "inicio": 0,
   "fin": 0.3,
   "dur": 0.3,
   "imagen": "teléfono vintage crema sobre mesa, pared borgoña con viñeta (banda 16:9) — banda centrada",
   "camara": "quieta",
   "texto_en_pantalla": "afirmación en serif mayúsculas",
   "audio": "música, golpes cada ~0.28–0.30 s",
   "transicion_entrada": "corte"
  },
  {
   "n": 2,
   "inicio": 0.3,
   "fin": 0.6,
   "dur": 0.3,
   "imagen": "papel rosa pálido con rayado vertical fino — banda centrada",
   "camara": "quieta",
   "texto_en_pantalla": "afirmación en serif mayúsculas · suma una palabra",
   "audio": "música, golpes cada ~0.28–0.30 s",
   "transicion_entrada": "corte"
  },
  {
   "n": 3,
   "inicio": 0.6,
   "fin": 0.9,
   "dur": 0.3,
   "imagen": "teléfono vintage crema sobre mesa, pared borgoña con viñeta (banda 16:9) — banda centrada",
   "camara": "quieta",
   "texto_en_pantalla": "afirmación en serif mayúsculas · suma una palabra",
   "audio": "música, golpes cada ~0.28–0.30 s",
   "transicion_entrada": "corte"
  },
  {
   "n": 4,
   "inicio": 0.9,
   "fin": 1.2,
   "dur": 0.3,
   "imagen": "papel rosa pálido con rayado vertical fino — banda centrada",
   "camara": "quieta",
   "texto_en_pantalla": "afirmación en serif mayúsculas · suma una palabra",
   "audio": "música, golpes cada ~0.28–0.30 s",
   "transicion_entrada": "corte"
  },
  {
   "n": 5,
   "inicio": 1.2,
   "fin": 1.5,
   "dur": 0.3,
   "imagen": "teléfono vintage crema sobre mesa, pared borgoña con viñeta (banda 16:9) — banda centrada",
   "camara": "quieta",
   "texto_en_pantalla": "afirmación en serif mayúsculas · suma una palabra",
   "audio": "música, golpes cada ~0.28–0.30 s",
   "transicion_entrada": "corte"
  },
  {
   "n": 6,
   "inicio": 1.5,
   "fin": 1.8,
   "dur": 0.3,
   "imagen": "papel rosa pálido con rayado vertical fino — banda centrada",
   "camara": "quieta",
   "texto_en_pantalla": "afirmación en serif mayúsculas · suma una palabra",
   "audio": "música, golpes cada ~0.28–0.30 s",
   "transicion_entrada": "corte"
  },
  {
   "n": 7,
   "inicio": 1.8,
   "fin": 2.1,
   "dur": 0.3,
   "imagen": "teléfono vintage crema sobre mesa, pared borgoña con viñeta (banda 16:9) — banda centrada",
   "camara": "quieta",
   "texto_en_pantalla": "afirmación en serif mayúsculas · suma una palabra",
   "audio": "música, golpes cada ~0.28–0.30 s",
   "transicion_entrada": "corte"
  },
  {
   "n": 8,
   "inicio": 2.1,
   "fin": 2.4,
   "dur": 0.3,
   "imagen": "papel rosa pálido con rayado vertical fino — banda centrada",
   "camara": "quieta",
   "texto_en_pantalla": "afirmación en serif mayúsculas · suma una palabra",
   "audio": "música, golpes cada ~0.28–0.30 s",
   "transicion_entrada": "corte"
  },
  {
   "n": 9,
   "inicio": 2.4,
   "fin": 2.7,
   "dur": 0.3,
   "imagen": "teléfono vintage crema sobre mesa, pared borgoña con viñeta (banda 16:9) — banda centrada",
   "camara": "quieta",
   "texto_en_pantalla": "afirmación en serif mayúsculas · suma una palabra",
   "audio": "música, golpes cada ~0.28–0.30 s",
   "transicion_entrada": "corte"
  },
  {
   "n": 10,
   "inicio": 2.7,
   "fin": 3.0,
   "dur": 0.3,
   "imagen": "papel rosa pálido con rayado vertical fino — banda centrada",
   "camara": "quieta",
   "texto_en_pantalla": "afirmación en serif mayúsculas · suma una palabra",
   "audio": "música, golpes cada ~0.28–0.30 s",
   "transicion_entrada": "corte"
  },
  {
   "n": 11,
   "inicio": 3.0,
   "fin": 3.3,
   "dur": 0.3,
   "imagen": "teléfono vintage crema sobre mesa, pared borgoña con viñeta (banda 16:9) — banda centrada",
   "camara": "quieta",
   "texto_en_pantalla": "respuesta en sans",
   "audio": "música, golpes cada ~0.28–0.30 s",
   "transicion_entrada": "corte"
  },
  {
   "n": 12,
   "inicio": 3.3,
   "fin": 3.6,
   "dur": 0.3,
   "imagen": "papel rosa pálido con rayado vertical fino — banda centrada",
   "camara": "quieta",
   "texto_en_pantalla": "respuesta en sans · suma una palabra",
   "audio": "música, golpes cada ~0.28–0.30 s",
   "transicion_entrada": "corte"
  },
  {
   "n": 13,
   "inicio": 3.6,
   "fin": 3.9,
   "dur": 0.3,
   "imagen": "teléfono vintage crema sobre mesa, pared borgoña con viñeta (banda 16:9) — banda centrada",
   "camara": "quieta",
   "texto_en_pantalla": "respuesta en sans · suma una palabra",
   "audio": "música, golpes cada ~0.28–0.30 s",
   "transicion_entrada": "corte"
  },
  {
   "n": 14,
   "inicio": 3.9,
   "fin": 4.2,
   "dur": 0.3,
   "imagen": "papel rosa pálido con rayado vertical fino — banda centrada",
   "camara": "quieta",
   "texto_en_pantalla": "respuesta en sans · suma una palabra",
   "audio": "música, golpes cada ~0.28–0.30 s",
   "transicion_entrada": "corte"
  },
  {
   "n": 15,
   "inicio": 4.2,
   "fin": 4.5,
   "dur": 0.3,
   "imagen": "teléfono vintage crema sobre mesa, pared borgoña con viñeta (banda 16:9) — banda centrada",
   "camara": "quieta",
   "texto_en_pantalla": "respuesta en sans · suma una palabra",
   "audio": "música, golpes cada ~0.28–0.30 s",
   "transicion_entrada": "corte"
  },
  {
   "n": 16,
   "inicio": 4.5,
   "fin": 4.8,
   "dur": 0.3,
   "imagen": "papel rosa pálido con rayado vertical fino — banda centrada",
   "camara": "quieta",
   "texto_en_pantalla": "respuesta en sans · suma una palabra",
   "audio": "música, golpes cada ~0.28–0.30 s",
   "transicion_entrada": "corte"
  },
  {
   "n": 17,
   "inicio": 4.8,
   "fin": 5.1,
   "dur": 0.3,
   "imagen": "teléfono vintage crema sobre mesa, pared borgoña con viñeta (banda 16:9) — banda centrada",
   "camara": "quieta",
   "texto_en_pantalla": "respuesta en sans · suma una palabra",
   "audio": "música, golpes cada ~0.28–0.30 s",
   "transicion_entrada": "corte"
  },
  {
   "n": 18,
   "inicio": 5.1,
   "fin": 5.4,
   "dur": 0.3,
   "imagen": "papel rosa pálido con rayado vertical fino — banda centrada",
   "camara": "quieta",
   "texto_en_pantalla": "respuesta en sans · suma una palabra",
   "audio": "música, golpes cada ~0.28–0.30 s",
   "transicion_entrada": "corte"
  },
  {
   "n": 19,
   "inicio": 5.4,
   "fin": 5.7,
   "dur": 0.3,
   "imagen": "teléfono vintage crema sobre mesa, pared borgoña con viñeta (banda 16:9) — banda centrada",
   "camara": "quieta",
   "texto_en_pantalla": "respuesta en sans · suma una palabra",
   "audio": "música, golpes cada ~0.28–0.30 s",
   "transicion_entrada": "corte"
  },
  {
   "n": 20,
   "inicio": 5.7,
   "fin": 6.0,
   "dur": 0.3,
   "imagen": "papel rosa pálido con rayado vertical fino — banda centrada",
   "camara": "quieta",
   "texto_en_pantalla": "respuesta en sans · suma una palabra",
   "audio": "música, golpes cada ~0.28–0.30 s",
   "transicion_entrada": "corte"
  },
  {
   "n": 21,
   "inicio": 6.0,
   "fin": 6.3,
   "dur": 0.3,
   "imagen": "teléfono vintage crema sobre mesa, pared borgoña con viñeta (banda 16:9) — banda centrada",
   "camara": "quieta",
   "texto_en_pantalla": "orden final en serif mayúsculas",
   "audio": "música, golpes cada ~0.28–0.30 s",
   "transicion_entrada": "corte"
  },
  {
   "n": 22,
   "inicio": 6.3,
   "fin": 6.6,
   "dur": 0.3,
   "imagen": "papel rosa pálido con rayado vertical fino — banda centrada",
   "camara": "quieta",
   "texto_en_pantalla": "orden final en serif mayúsculas · suma una palabra",
   "audio": "música, golpes cada ~0.28–0.30 s",
   "transicion_entrada": "corte"
  },
  {
   "n": 23,
   "inicio": 6.6,
   "fin": 6.9,
   "dur": 0.3,
   "imagen": "teléfono vintage crema sobre mesa, pared borgoña con viñeta (banda 16:9) — banda centrada",
   "camara": "quieta",
   "texto_en_pantalla": "orden final en serif mayúsculas · suma una palabra",
   "audio": "música, golpes cada ~0.28–0.30 s",
   "transicion_entrada": "corte"
  },
  {
   "n": 24,
   "inicio": 6.9,
   "fin": 7.2,
   "dur": 0.3,
   "imagen": "papel rosa pálido con rayado vertical fino — banda centrada",
   "camara": "quieta",
   "texto_en_pantalla": "orden final en serif mayúsculas · suma una palabra",
   "audio": "música, golpes cada ~0.28–0.30 s",
   "transicion_entrada": "corte"
  },
  {
   "n": 25,
   "inicio": 7.2,
   "fin": 7.5,
   "dur": 0.3,
   "imagen": "teléfono vintage crema sobre mesa, pared borgoña con viñeta (banda 16:9) — banda centrada",
   "camara": "quieta",
   "texto_en_pantalla": "orden final en serif mayúsculas · suma una palabra",
   "audio": "música, golpes cada ~0.28–0.30 s",
   "transicion_entrada": "corte"
  },
  {
   "n": 26,
   "inicio": 7.5,
   "fin": 7.8,
   "dur": 0.3,
   "imagen": "papel rosa pálido con rayado vertical fino — banda centrada",
   "camara": "quieta",
   "texto_en_pantalla": "orden final en serif mayúsculas · suma una palabra",
   "audio": "música, golpes cada ~0.28–0.30 s",
   "transicion_entrada": "corte"
  },
  {
   "n": 27,
   "inicio": 7.8,
   "fin": 7.83,
   "dur": 0.03,
   "imagen": "teléfono vintage crema sobre mesa, pared borgoña con viñeta (banda 16:9) — banda centrada",
   "camara": "quieta",
   "texto_en_pantalla": "orden final en serif mayúsculas · suma una palabra",
   "audio": "música, golpes cada ~0.28–0.30 s",
   "transicion_entrada": "corte"
  }
 ]
}
```
