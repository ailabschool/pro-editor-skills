# F8-comercial-ritmo · DW6rOrpDlpB
- Enlace: https://www.instagram.com/reel/DW6rOrpDlpB/
- Nota del encargo: oscuro, close-ups con luz roja
- Duración: None s · Vistas: None · Likes: 114986

## Diagnóstico

- 30.04 s, 9:16, 24 fps. 41 planos, media 0.73 s (0.08–4.8 s).
## Gancho 0–3 s
Suela del tenis girando en negro con luz roja rasante (1.9 s), luego pelaje de caballo en B/N: se plantea la metáfora (potencia animal) sin decirla.
## Desarrollo
Alterna atleta / producto / caballo / manómetro; a 8–10 s ráfaga de beats rápidos con tenis flotando; 18.4 s tira de cuadros sobre blanco (pantalla dividida); 20–24 s clímax rojo con caballos y tenis en motion blur.
## Remate / cierre
24.2–28.8 s tres tarjetas de texto rojo pequeño en negro (tagline de dos palabras, modelo, logo). Stinger de 1 s con caballo encabritado tras el logo.
## Texto
Sans condensada bold roja #E2231A, ~2 % del alto, centrada: pequeña a propósito.
## Imagen
Negros aplastados (luma media 30/255), un solo color (rojo). Macro extremo, viñeta, motion blur.
## Sonido
Sin voz; diseño sonoro + música electrónica ~123 bpm; 47 % de cortes en golpe. Respiraciones, cascos, resoplido.
## Por qué funciona
Imagen icónica y una idea (caballos de fuerza) → lo comparten fans de running y diseño.
## Copiable / no
Copiable: acento único, metáfora intercalada, tarjetas finales, stinger. No: marca, logo, metraje.

## Técnicas

```json
{
 "video": "DW6rOrpDlpB",
 "familia": "F8-comercial-ritmo",
 "techniques": [
  {
   "nombre": "un solo acento rojo",
   "categoria": "color",
   "t_inicio": 0.0,
   "t_fin": 30.0,
   "descripcion": "Todo negro/gris; solo el producto, la ropa y destellos son rojo saturado.",
   "como_replicar": "Desaturar todo menos rojos (hue 350-15°), negros aplastados a 5 %, luz roja rasante.",
   "copiable": true
  },
  {
   "nombre": "metafora visual de potencia",
   "categoria": "estructura",
   "t_inicio": 2.0,
   "t_fin": 30.0,
   "descripcion": "Caballo, manómetro y vapor se intercalan con el corredor: el producto como fuerza animal.",
   "como_replicar": "Intercalar 1 plano de metáfora cada 3-4 planos de atleta.",
   "copiable": true
  },
  {
   "nombre": "tira de cuadros sobre blanco",
   "categoria": "transicion",
   "t_inicio": 18.4,
   "t_fin": 19.1,
   "descripcion": "Pantalla dividida en tira horizontal con fotogramas sucesivos del corredor sobre blanco.",
   "como_replicar": "3-4 paneles 16:9 en fila al 30 % del alto, mismo clip desfasado 4 cuadros.",
   "copiable": true
  },
  {
   "nombre": "macro extremo en negro",
   "categoria": "imagen",
   "t_inicio": 0.0,
   "t_fin": 24.0,
   "descripcion": "Suela, tela, ojo y pelaje en macro con fondo negro.",
   "como_replicar": "Close-ups 2-3x, viñeta 40 %, fondo < 5 % de luma.",
   "copiable": true
  },
  {
   "nombre": "tagline en tres tarjetas",
   "categoria": "texto",
   "t_inicio": 24.2,
   "t_fin": 28.8,
   "descripcion": "Texto rojo pequeño centrado (~2 % alto) en negro: tagline, nombre de modelo, logo.",
   "como_replicar": "Sans condensada bold #E2231A, 2-3 % del alto, cada tarjeta 1.2-1.8 s.",
   "copiable": true
  },
  {
   "nombre": "stinger post-logo",
   "categoria": "estructura",
   "t_inicio": 28.8,
   "t_fin": 30.0,
   "descripcion": "Tras el logo aparece 1 s de imagen sorpresa (caballo).",
   "como_replicar": "1 s de plano icónico después del logo para el loop.",
   "copiable": true
  }
 ]
}
```

## EDL

```json
{
 "video": "DW6rOrpDlpB",
 "duracion_s": 30.04,
 "resolucion": "1080x1920",
 "fps": 24.0,
 "formato": "9:16",
 "n_planos": 41,
 "dur_media_plano_s": 0.73,
 "metodo": "cortes por diferencia estructural cuadro a cuadro + similitud antes/después (descarta destellos); segmentos descritos a mano desde hojas de contacto",
 "planos": [
  {
   "n": 1,
   "inicio": 0.0,
   "fin": 1.917,
   "dur": 1.917,
   "imagen": "suela del tenis en negro, luz roja rasante",
   "camara": "macro, giro lento",
   "texto_en_pantalla": null,
   "audio": "silencio + respiración/pisada",
   "transicion_entrada": "inicio"
  },
  {
   "n": 2,
   "inicio": 1.917,
   "fin": 3.042,
   "dur": 1.125,
   "imagen": "pelaje y músculo de caballo en B/N",
   "camara": "macro",
   "texto_en_pantalla": null,
   "audio": "golpe grave",
   "transicion_entrada": "destello/flash"
  },
  {
   "n": 3,
   "inicio": 3.042,
   "fin": 4.167,
   "dur": 1.125,
   "imagen": "caballo blanco caminando hacia cámara en negro",
   "camara": "frontal",
   "texto_en_pantalla": null,
   "audio": "cascos",
   "transicion_entrada": "corte"
  },
  {
   "n": 4,
   "inicio": 4.167,
   "fin": 5.125,
   "dur": 0.958,
   "imagen": "camiseta roja con logo, tela",
   "camara": "macro",
   "texto_en_pantalla": null,
   "audio": "golpe",
   "transicion_entrada": "corte"
  },
  {
   "n": 5,
   "inicio": 5.125,
   "fin": 5.792,
   "dur": 0.667,
   "imagen": "camiseta roja con logo, tela",
   "camara": "macro",
   "texto_en_pantalla": null,
   "audio": "golpe",
   "transicion_entrada": "corte"
  },
  {
   "n": 6,
   "inicio": 5.792,
   "fin": 7.042,
   "dur": 1.25,
   "imagen": "atleta en top rojo con brazos en jarra, fondo negro",
   "camara": "frontal, quieta",
   "texto_en_pantalla": null,
   "audio": "pulso",
   "transicion_entrada": "corte"
  },
  {
   "n": 7,
   "inicio": 7.042,
   "fin": 8.292,
   "dur": 1.25,
   "imagen": "tenis rojo pisando línea amarilla, motion blur",
   "camara": "baja",
   "texto_en_pantalla": null,
   "audio": "whoosh",
   "transicion_entrada": "corte"
  },
  {
   "n": 8,
   "inicio": 8.292,
   "fin": 8.458,
   "dur": 0.166,
   "imagen": "corredor de negro en la noche",
   "camara": "frontal",
   "texto_en_pantalla": null,
   "audio": "beat",
   "transicion_entrada": "corte"
  },
  {
   "n": 9,
   "inicio": 8.458,
   "fin": 8.958,
   "dur": 0.5,
   "imagen": "corredor de negro en la noche",
   "camara": "frontal",
   "texto_en_pantalla": null,
   "audio": "beat",
   "transicion_entrada": "corte"
  },
  {
   "n": 10,
   "inicio": 8.958,
   "fin": 9.875,
   "dur": 0.917,
   "imagen": "tenis rojo flotando, suela turquesa, pisada",
   "camara": "producto en negro",
   "texto_en_pantalla": null,
   "audio": "beats rápidos 9.1-10.0",
   "transicion_entrada": "corte"
  },
  {
   "n": 11,
   "inicio": 9.875,
   "fin": 10.75,
   "dur": 0.875,
   "imagen": "tenis rojo flotando, suela turquesa, pisada",
   "camara": "producto en negro",
   "texto_en_pantalla": null,
   "audio": "beats rápidos 9.1-10.0",
   "transicion_entrada": "corte"
  },
  {
   "n": 12,
   "inicio": 10.75,
   "fin": 11.25,
   "dur": 0.5,
   "imagen": "luz roja borrosa, corredor de perfil",
   "camara": "tracking",
   "texto_en_pantalla": null,
   "audio": "beat",
   "transicion_entrada": "corte"
  },
  {
   "n": 13,
   "inicio": 11.25,
   "fin": 11.875,
   "dur": 0.625,
   "imagen": "luz roja borrosa, corredor de perfil",
   "camara": "tracking",
   "texto_en_pantalla": null,
   "audio": "beat",
   "transicion_entrada": "corte"
  },
  {
   "n": 14,
   "inicio": 11.875,
   "fin": 11.958,
   "dur": 0.083,
   "imagen": "rostro de corredor sudado",
   "camara": "close-up",
   "texto_en_pantalla": null,
   "audio": "respiración",
   "transicion_entrada": "destello/flash"
  },
  {
   "n": 15,
   "inicio": 11.958,
   "fin": 12.667,
   "dur": 0.709,
   "imagen": "rostro de corredor sudado",
   "camara": "close-up",
   "texto_en_pantalla": null,
   "audio": "respiración",
   "transicion_entrada": "destello/flash"
  },
  {
   "n": 16,
   "inicio": 12.667,
   "fin": 13.083,
   "dur": 0.416,
   "imagen": "tela roja ondeando / piernas corriendo",
   "camara": "macro",
   "texto_en_pantalla": null,
   "audio": "beat",
   "transicion_entrada": "corte"
  },
  {
   "n": 17,
   "inicio": 13.083,
   "fin": 13.583,
   "dur": 0.5,
   "imagen": "tela roja ondeando / piernas corriendo",
   "camara": "macro",
   "texto_en_pantalla": null,
   "audio": "beat",
   "transicion_entrada": "corte"
  },
  {
   "n": 18,
   "inicio": 13.583,
   "fin": 13.667,
   "dur": 0.084,
   "imagen": "tela roja ondeando / piernas corriendo",
   "camara": "macro",
   "texto_en_pantalla": null,
   "audio": "beat",
   "transicion_entrada": "corte"
  },
  {
   "n": 19,
   "inicio": 13.667,
   "fin": 14.042,
   "dur": 0.375,
   "imagen": "tela roja ondeando / piernas corriendo",
   "camara": "macro",
   "texto_en_pantalla": null,
   "audio": "beat",
   "transicion_entrada": "corte"
  },
  {
   "n": 20,
   "inicio": 14.042,
   "fin": 14.125,
   "dur": 0.083,
   "imagen": "vapor y ojo de caballo en macro B/N",
   "camara": "macro",
   "texto_en_pantalla": null,
   "audio": "resoplido",
   "transicion_entrada": "destello/flash"
  },
  {
   "n": 21,
   "inicio": 14.125,
   "fin": 14.333,
   "dur": 0.208,
   "imagen": "vapor y ojo de caballo en macro B/N",
   "camara": "macro",
   "texto_en_pantalla": null,
   "audio": "resoplido",
   "transicion_entrada": "destello/flash"
  },
  {
   "n": 22,
   "inicio": 14.333,
   "fin": 14.75,
   "dur": 0.417,
   "imagen": "vapor y ojo de caballo en macro B/N",
   "camara": "macro",
   "texto_en_pantalla": null,
   "audio": "resoplido",
   "transicion_entrada": "corte"
  },
  {
   "n": 23,
   "inicio": 14.75,
   "fin": 15.125,
   "dur": 0.375,
   "imagen": "destellos rojos, siluetas en niebla",
   "camara": "abierta",
   "texto_en_pantalla": null,
   "audio": "golpe",
   "transicion_entrada": "corte"
  },
  {
   "n": 24,
   "inicio": 15.125,
   "fin": 15.542,
   "dur": 0.417,
   "imagen": "destellos rojos, siluetas en niebla",
   "camara": "abierta",
   "texto_en_pantalla": null,
   "audio": "golpe",
   "transicion_entrada": "corte"
  },
  {
   "n": 25,
   "inicio": 15.542,
   "fin": 15.792,
   "dur": 0.25,
   "imagen": "manómetro analógico (potencia)",
   "camara": "macro",
   "texto_en_pantalla": null,
   "audio": "tic metálico",
   "transicion_entrada": "destello/flash"
  },
  {
   "n": 26,
   "inicio": 15.792,
   "fin": 17.0,
   "dur": 1.208,
   "imagen": "manómetro analógico (potencia)",
   "camara": "macro",
   "texto_en_pantalla": null,
   "audio": "tic metálico",
   "transicion_entrada": "corte"
  },
  {
   "n": 27,
   "inicio": 17.0,
   "fin": 18.333,
   "dur": 1.333,
   "imagen": "perfil de atleta con trenzas",
   "camara": "close-up",
   "texto_en_pantalla": null,
   "audio": "pulso",
   "transicion_entrada": "destello/flash"
  },
  {
   "n": 28,
   "inicio": 18.333,
   "fin": 19.167,
   "dur": 0.834,
   "imagen": "mano sobre el pelaje del caballo; luego tira de cuadros de corredor sobre blanco (pantalla dividida)",
   "camara": "macro / gráfico",
   "texto_en_pantalla": null,
   "audio": "beat",
   "transicion_entrada": "corte"
  },
  {
   "n": 29,
   "inicio": 19.167,
   "fin": 20.042,
   "dur": 0.875,
   "imagen": "corredor de perfil en la noche",
   "camara": "tracking",
   "texto_en_pantalla": null,
   "audio": "beat",
   "transicion_entrada": "destello/flash"
  },
  {
   "n": 30,
   "inicio": 20.042,
   "fin": 20.333,
   "dur": 0.291,
   "imagen": "corredor de perfil en la noche",
   "camara": "tracking",
   "texto_en_pantalla": null,
   "audio": "beat",
   "transicion_entrada": "corte"
  },
  {
   "n": 31,
   "inicio": 20.333,
   "fin": 20.875,
   "dur": 0.542,
   "imagen": "caballos en luz roja, polvo; tenis rojo con motion blur",
   "camara": "abierta",
   "texto_en_pantalla": null,
   "audio": "subida",
   "transicion_entrada": "corte"
  },
  {
   "n": 32,
   "inicio": 20.875,
   "fin": 21.5,
   "dur": 0.625,
   "imagen": "caballos en luz roja, polvo; tenis rojo con motion blur",
   "camara": "abierta",
   "texto_en_pantalla": null,
   "audio": "subida",
   "transicion_entrada": "corte"
  },
  {
   "n": 33,
   "inicio": 21.5,
   "fin": 22.083,
   "dur": 0.583,
   "imagen": "caballos en luz roja, polvo; tenis rojo con motion blur",
   "camara": "abierta",
   "texto_en_pantalla": null,
   "audio": "subida",
   "transicion_entrada": "corte"
  },
  {
   "n": 34,
   "inicio": 22.083,
   "fin": 22.25,
   "dur": 0.167,
   "imagen": "caballos en luz roja, polvo; tenis rojo con motion blur",
   "camara": "abierta",
   "texto_en_pantalla": null,
   "audio": "subida",
   "transicion_entrada": "corte"
  },
  {
   "n": 35,
   "inicio": 22.25,
   "fin": 22.333,
   "dur": 0.083,
   "imagen": "caballos en luz roja, polvo; tenis rojo con motion blur",
   "camara": "abierta",
   "texto_en_pantalla": null,
   "audio": "subida",
   "transicion_entrada": "corte"
  },
  {
   "n": 36,
   "inicio": 22.333,
   "fin": 28.792,
   "dur": 6.459,
   "imagen": "pantallas de texto rojo pequeño centrado sobre negro: tagline, nombre del modelo, logo",
   "camara": "gráfico",
   "texto_en_pantalla": "FULL HORSEPOWER",
   "audio": "silencio relativo / cola",
   "transicion_entrada": "corte"
  },
  {
   "n": 37,
   "inicio": 28.792,
   "fin": 28.917,
   "dur": 0.125,
   "imagen": "remate post-logo: caballo encabritado al atardecer y silueta",
   "camara": "abierta",
   "texto_en_pantalla": null,
   "audio": "relincho",
   "transicion_entrada": "flash invertido"
  },
  {
   "n": 38,
   "inicio": 28.917,
   "fin": 29.375,
   "dur": 0.458,
   "imagen": "remate post-logo: caballo encabritado al atardecer y silueta",
   "camara": "abierta",
   "texto_en_pantalla": null,
   "audio": "relincho",
   "transicion_entrada": "flash invertido"
  },
  {
   "n": 39,
   "inicio": 29.375,
   "fin": 29.5,
   "dur": 0.125,
   "imagen": "remate post-logo: caballo encabritado al atardecer y silueta",
   "camara": "abierta",
   "texto_en_pantalla": null,
   "audio": "relincho",
   "transicion_entrada": "flash invertido"
  },
  {
   "n": 40,
   "inicio": 29.5,
   "fin": 29.75,
   "dur": 0.25,
   "imagen": "remate post-logo: caballo encabritado al atardecer y silueta",
   "camara": "abierta",
   "texto_en_pantalla": null,
   "audio": "relincho",
   "transicion_entrada": "flash invertido"
  },
  {
   "n": 41,
   "inicio": 29.75,
   "fin": 30.042,
   "dur": 0.292,
   "imagen": "remate post-logo: caballo encabritado al atardecer y silueta",
   "camara": "abierta",
   "texto_en_pantalla": null,
   "audio": "relincho",
   "transicion_entrada": "flash invertido"
  }
 ]
}
```
