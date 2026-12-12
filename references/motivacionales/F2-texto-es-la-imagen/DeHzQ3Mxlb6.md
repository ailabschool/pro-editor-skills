# F2-texto-es-la-imagen · DeHzQ3Mxlb6
- Enlace: https://www.instagram.com/reel/DeHzQ3Mxlb6/
- Nota del encargo: collage 3x3, centro negro con frase
- Duración: None s · Vistas: None · Likes: 184446

## Diagnóstico


- **Duración** 14.4 s · **formato** collage 3x3 en 4:3 (1440x1080; en la app queda con barras) · 9 «planos»: 1 de arranque + 8 celdas que se encienden cada 1.1 s.
- **Gancho 0–3 s**: frase base de afirmación en la celda central sobre negro + primera celda con rosas rojas; se entiende que se va a llenar.
- **Desarrollo**: celdas en espiral (abajo-izq → arriba → abajo-der), cada una con un pie que completa la frase central. **Remate** 10.6–14.4 s: collage lleno y quieto para leer/guardar; el último pie es el más largo.
- **Texto**: sans regular (tipo Inter/SF), blanca, minúsculas; frase central ≈ 3.5 % del ancho centrada; pies ≈ 2.4 % alineados a la izquierda en 2 renglones, sobre la imagen sin caja. Entran por corte con su celda.
- **Imagen**: 8 clips cotidianos (flores, cielo, edificio, calle, noche) con su movimiento propio, color natural, sin grano; hueco negro fino entre celdas.
- **Sonido**: canción pop suave (sin voz detectada); celdas en tiempos fuertes (~1.1 s ≈ 2 tiempos a 109 BPM).
- **Por qué funciona**: afirmación de valía personal en plural («mereces X, Y, Z»); se manda a una amiga y se guarda. El collage lleno es una lámina que se puede capturar.
- **Se puede copiar**: rejilla 3x3 con centro de texto, orden espiral, pie que completa la frase, ritmo de una celda por compás. **No**: clips ajenos, música.

## Técnicas

```json
{
 "video": "DeHzQ3Mxlb6",
 "familia": "F2",
 "techniques": [
  {
   "nombre": "collage 3x3 con centro negro",
   "categoria": "imagen",
   "t_inicio": 0,
   "t_fin": 14.42,
   "descripcion": "Rejilla de 9 celdas; la central queda negra con la frase base; las 8 restantes se van llenando.",
   "como_replicar": "rejilla columnas 3 filas 3, hueco 0.004, centro índice 4 vacío",
   "copiable": true
  },
  {
   "nombre": "una celda por tiempo",
   "categoria": "ritmo",
   "t_inicio": 1.9,
   "t_fin": 10.6,
   "descripcion": "Cada 1.1 s (2 tiempos a ~109 BPM) se enciende una celda nueva, por corte.",
   "como_replicar": "intervalo 1.1 (o 60/BPM*2), desde 1.9",
   "copiable": true
  },
  {
   "nombre": "frase central + pies que la completan",
   "categoria": "texto",
   "t_inicio": 0,
   "t_fin": 14.42,
   "descripcion": "La celda central dice el inicio («mereces…») y cada pie de celda es un complemento distinto: el espectador arma 8 frases.",
   "como_replicar": "pie sans blanca tam 0.034 del ancho, 1–4 palabras, partido en 2 renglones",
   "copiable": true
  },
  {
   "nombre": "orden en espiral",
   "categoria": "estructura",
   "t_inicio": 1.9,
   "t_fin": 10.6,
   "descripcion": "Empieza abajo-izquierda, sube, cruza arriba y baja por la derecha: lectura circular alrededor del centro.",
   "como_replicar": "orden [6,3,0,1,2,5,8,7]",
   "copiable": true
  },
  {
   "nombre": "clips cotidianos con color natural",
   "categoria": "color",
   "t_inicio": 1.9,
   "t_fin": 14.42,
   "descripcion": "Clips de celular sin gradación fuerte; el negro del centro da contraste.",
   "como_replicar": "Ken Burns 1.0→1.08 si son fotos",
   "copiable": true
  }
 ]
}
```

## EDL

```json
{
 "video": "DeHzQ3Mxlb6",
 "duracion_s": 14.42,
 "resolucion": "1440x1080",
 "fps": 30,
 "formato": "collage",
 "planos": [
  {
   "n": 1,
   "inicio": 0.0,
   "fin": 1.9,
   "dur": 1.9,
   "imagen": "negro; la celda central muestra la frase base (2 palabras) que se completa en 0–1 s",
   "camara": "quieta",
   "texto_en_pantalla": "frase base al centro",
   "audio": "música pop suave",
   "transicion_entrada": "corte"
  },
  {
   "n": 2,
   "inicio": 1.9,
   "fin": 3.0,
   "dur": 1.1,
   "imagen": "aparece la celda abajo-izquierda: clip de video cotidiano (rosas, cielo, edificio, calle) con su pie",
   "camara": "clip con movimiento propio",
   "texto_en_pantalla": "pie corto en sans blanca que completa la frase central",
   "audio": "música; cada celda entra en un tiempo fuerte (~1.1 s)",
   "transicion_entrada": "corte"
  },
  {
   "n": 3,
   "inicio": 3.0,
   "fin": 4.1,
   "dur": 1.1,
   "imagen": "aparece la celda centro-izquierda: clip de video cotidiano (rosas, cielo, edificio, calle) con su pie",
   "camara": "clip con movimiento propio",
   "texto_en_pantalla": "pie corto en sans blanca que completa la frase central",
   "audio": "música; cada celda entra en un tiempo fuerte (~1.1 s)",
   "transicion_entrada": "corte"
  },
  {
   "n": 4,
   "inicio": 4.1,
   "fin": 5.2,
   "dur": 1.1,
   "imagen": "aparece la celda arriba-izquierda: clip de video cotidiano (rosas, cielo, edificio, calle) con su pie",
   "camara": "clip con movimiento propio",
   "texto_en_pantalla": "pie corto en sans blanca que completa la frase central",
   "audio": "música; cada celda entra en un tiempo fuerte (~1.1 s)",
   "transicion_entrada": "corte"
  },
  {
   "n": 5,
   "inicio": 5.2,
   "fin": 6.3,
   "dur": 1.1,
   "imagen": "aparece la celda arriba-centro: clip de video cotidiano (rosas, cielo, edificio, calle) con su pie",
   "camara": "clip con movimiento propio",
   "texto_en_pantalla": "pie corto en sans blanca que completa la frase central",
   "audio": "música; cada celda entra en un tiempo fuerte (~1.1 s)",
   "transicion_entrada": "corte"
  },
  {
   "n": 6,
   "inicio": 6.3,
   "fin": 7.4,
   "dur": 1.1,
   "imagen": "aparece la celda arriba-derecha: clip de video cotidiano (rosas, cielo, edificio, calle) con su pie",
   "camara": "clip con movimiento propio",
   "texto_en_pantalla": "pie corto en sans blanca que completa la frase central",
   "audio": "música; cada celda entra en un tiempo fuerte (~1.1 s)",
   "transicion_entrada": "corte"
  },
  {
   "n": 7,
   "inicio": 7.4,
   "fin": 8.5,
   "dur": 1.1,
   "imagen": "aparece la celda centro-derecha: clip de video cotidiano (rosas, cielo, edificio, calle) con su pie",
   "camara": "clip con movimiento propio",
   "texto_en_pantalla": "pie corto en sans blanca que completa la frase central",
   "audio": "música; cada celda entra en un tiempo fuerte (~1.1 s)",
   "transicion_entrada": "corte"
  },
  {
   "n": 8,
   "inicio": 8.5,
   "fin": 9.6,
   "dur": 1.1,
   "imagen": "aparece la celda abajo-derecha: clip de video cotidiano (rosas, cielo, edificio, calle) con su pie",
   "camara": "clip con movimiento propio",
   "texto_en_pantalla": "pie corto en sans blanca que completa la frase central",
   "audio": "música; cada celda entra en un tiempo fuerte (~1.1 s)",
   "transicion_entrada": "corte"
  },
  {
   "n": 9,
   "inicio": 9.6,
   "fin": 14.42,
   "dur": 4.82,
   "imagen": "aparece la celda abajo-centro: clip de video cotidiano (rosas, cielo, edificio, calle) con su pie",
   "camara": "clip con movimiento propio",
   "texto_en_pantalla": "pie corto en sans blanca que completa la frase central",
   "audio": "música; cada celda entra en un tiempo fuerte (~1.1 s)",
   "transicion_entrada": "corte"
  }
 ],
 "nota": "collage 3x3 en 4:3; en la app se ve con barras. Las celdas se encienden en sentido horario empezando abajo-izquierda"
}
```
