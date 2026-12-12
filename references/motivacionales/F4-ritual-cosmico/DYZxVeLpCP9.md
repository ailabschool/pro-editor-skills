# F4-ritual-cosmico · DYZxVeLpCP9
- Enlace: https://www.instagram.com/reel/DYZxVeLpCP9/
- Nota del encargo: poesia nocturna, calle mojada, motion blur
- Duración: None s · Vistas: None · Likes: 3

## Diagnóstico


- **Duración y formato:** 8.0 s, 1080×830 (horizontal; IG la muestra en marco), 30 fps. **1 plano**, imagen estática (diferencia entre cuadros ≈ 0). LUFS −14.0.
- **Nota:** el encargo describía «poesía nocturna, calle mojada, motion blur»; el enlace descargado es un poema de borrado sobre blanco. Se analiza lo que trae el enlace.
- **Gancho 0–3 s:** una frase completa arriba y debajo un dibujo de huecos que pide ser descifrado; el cerebro busca las palabras escondidas.
- **Desarrollo:** cada línea es la línea 1 con letras borradas; aparecen frases nuevas que contradicen o responden a la primera. **Remate:** las dos últimas líneas deletrean dos palabras opuestas letra por letra (la caption las repite). No hay cierre aparte: el loop invita a releer.
- **Texto:** serif de libro (tipo Garamond) negra #1A1A1A sobre blanco hueso, ~3.8 % del alto del lienzo, alineación por columnas exactas de la línea base, interlineado ~1.8; firma abajo a la derecha. Sin animación.
- **Imagen:** ninguna fotografía; el espacio en blanco es la imagen. Sin grano ni color.
- **Sonido:** fragmento de canción melancólica; sin voz ni efectos.
- **Por qué funciona:** juego mental + frase de desamor; se manda a quien «entiende» o a la expareja; los comentarios se llenan de lecturas propias (69 comentarios con 3 likes visibles: mucha conversación). Formato de serie de la cuenta: el público espera el siguiente poema.
- **Copiable:** el mecanismo de borrado posicional, la tipografía de libro, la duración = lectura, la firma.
- **No copiable:** el poema concreto y la canción. Escribir frases base propias.
- **Conexión con la skill:** el borrado posicional es la base de la «figura de palabras»: una frase que se vuelve imagen.

## Técnicas

```json
{
 "video": "DYZxVeLpCP9",
 "familia": "F4",
 "techniques": [
  {
   "nombre": "poema de borrado posicional",
   "categoria": "texto",
   "t_inicio": 0,
   "t_fin": 8.0,
   "descripcion": "Todas las líneas salen de la línea 1: se conservan letras en su columna original y se borra el resto; los espacios en blanco se vuelven parte del poema y la última línea deletrea la idea final letra a letra.",
   "como_replicar": "Escribe la frase base; para cada línea nueva elige un subconjunto de caracteres de la base (índices crecientes) y dibújalos en la x exacta que tenían en la base (medir con font.getlength del prefijo). 10–16 líneas; las últimas 2–3 con 4–6 letras sueltas.",
   "copiable": true
  },
  {
   "nombre": "tipografía de libro sobre papel",
   "categoria": "texto",
   "t_inicio": 0,
   "t_fin": 8.0,
   "descripcion": "Serif de libro (tipo Garamond/EB Garamond) negra sobre blanco hueso, interlineado amplio, márgenes de página.",
   "como_replicar": "Serif regular 3.5–4 % del alto del lienzo, color #1A1A1A sobre #FBFAF7; interlineado 1.8; margen lateral 6.5 %.",
   "copiable": true
  },
  {
   "nombre": "imagen fija + canción",
   "categoria": "ritmo",
   "t_inicio": 0,
   "t_fin": 8.0,
   "descripcion": "Ni un movimiento: la duración (8 s) alcanza para una lectura; la gente pausa o vuelve a ver para descifrar.",
   "como_replicar": "Duración = tiempo de lectura de la línea 1 + 0.4 s por línea, tope 10 s; sin animación.",
   "copiable": true
  },
  {
   "nombre": "firma pequeña de autora",
   "categoria": "texto",
   "t_inicio": 0,
   "t_fin": 8.0,
   "descripcion": "Firma con guion largo y usuario en serif pequeña abajo a la derecha: la pieza viaja como captura con autoría.",
   "como_replicar": "Serif 2 % del alto, alineada a la derecha con margen 7 %, y≈0.97·H del lienzo.",
   "copiable": true
  }
 ]
}
```

## EDL

```json
{
 "video": "DYZxVeLpCP9",
 "duracion_s": 8.01,
 "resolucion": "1080x830",
 "fps": 30,
 "formato": "marco (imagen horizontal 1080×830, Instagram la muestra con márgenes)",
 "planos": [
  {
   "n": 1,
   "inicio": 0.0,
   "fin": 8.01,
   "imagen": "Imagen fija: poema de borrado sobre fondo blanco hueso. La primera línea es una frase completa; cada línea siguiente conserva sólo algunas letras en la MISMA columna que en la línea 1, de modo que los huecos dejan leer frases nuevas, hasta terminar en dos palabras sueltas deletreadas letra por letra. Firma de la cuenta abajo a la derecha.",
   "camara": "quieta (imagen estática; sin cambios entre cuadros)",
   "texto_en_pantalla": "Poema de 15 líneas (línea 1: «Never force me to learn how to survive…»)",
   "audio": "fragmento de canción melancólica, sin voz en off",
   "transicion_entrada": "corte (inicio)",
   "dur": 8.01
  }
 ]
}
```
