# F7-animacion-ilustrada · DedAtYJNDTx
- Enlace: https://www.instagram.com/reel/DedAtYJNDTx/
- Nota del encargo: personaje luminoso subiendo colina de noche, texto manuscrito
- Duración: None s · Vistas: None · Likes: 133429

## Diagnóstico


- **Duración y formato:** 8.7 s, 1080×1920, 25 fps, 9:16. **1 plano visual** fijo; el montaje lo hace el texto (5 bloques de frase, ~30 cambios de texto). LUFS −14.1. 133 k likes.
- **Gancho 0–3 s:** imagen misteriosa (figura que brilla cargando algo oscuro de noche) + texto que se arma palabra a palabra («Si / vas a / SOBREPENSAR» → «Hazlo»): giro en 2 s.
- **Desarrollo:** «también imaginando los escenarios / donde todo te sale…». **Remate:** ruleta de adjetivos cada vez mejores con tipografía distinta en cada pulso (5.1–8.7 s); el video corta en plena ruleta y el loop vuelve a «Si».
- **Texto:** manuscrita amarilla #F2D64B ~3.4 % de alto, centrada, apilada en y 0.24–0.42·H; palabras clave en otra tipografía y más grandes; entrada por corte seco en el pulso; marca de agua en la misma manuscrita abajo.
- **Imagen:** ilustración digital plana con textura de pincel suave; azul noche #13202B, tierra #2B1D14, glow amarillo #F7E27A; estrellas dibujadas como asteriscos; personaje caminando en el sitio a ~12 dibujos/s; cámara quieta. Mucho espacio negativo arriba para el texto.
- **Sonido:** sin voz; pulsos cortos que aceleran (0.56 → 0.23 s) bajo un fondo tenue; cada palabra cae en un pulso.
- **Por qué funciona:** reencuadre amable de un hábito ansioso (sobrepensar) con humor; se manda a la amiga que sobrepiensa. La ruleta final da risa y hace que se repita.
- **Copiable:** personaje luminoso con carga, caminar en el sitio, texto palabra a palabra al pulso, palabra clave en otra tipografía, ruleta de adjetivos que acelera.
- **No copiable:** el personaje y la ilustración concreta de la autora, su frase exacta, su música; diseñar figura propia y escribir texto propio.

## Técnicas

```json
{
 "video": "DedAtYJNDTx",
 "familia": "F7",
 "techniques": [
  {
   "nombre": "personaje luminoso con carga",
   "categoria": "imagen",
   "t_inicio": 0,
   "t_fin": 8.72,
   "descripcion": "Figura amarilla que emite luz (glow) mientras carga un costal oscuro cuesta arriba: metáfora visual de esfuerzo/pensamiento pesado; la luz está en la persona, no en el paisaje.",
   "como_replicar": "Cuerpo relleno #F7E27A con brillo aditivo (sigma 0.12h y 0.45h, 90 %/55 %); carga = óvalo oscuro #2A2018 con borde iluminado 3–5 px; fondo a 15–25 % de luminancia para que el glow mande.",
   "copiable": true
  },
  {
   "nombre": "caminar en el sitio sobre ladera",
   "categoria": "imagen",
   "t_inicio": 0,
   "t_fin": 8.72,
   "descripcion": "La cámara no se mueve y el personaje no avanza: camina en el sitio sobre una diagonal; da loop perfecto y deja todo el protagonismo al texto.",
   "como_replicar": "Diagonal del terreno a 25–35°; ciclo de paso de 0.8–1.2 s a 12 dibujos/s; personaje en el tercio inferior (cadera a ~0.68·H).",
   "copiable": true
  },
  {
   "nombre": "texto palabra a palabra al pulso",
   "categoria": "texto",
   "t_inicio": 0.24,
   "t_fin": 5.12,
   "descripcion": "Cada palabra aparece (corte seco, sin animación) sobre un pulso; se apilan en líneas cortas centradas; al cerrar la idea se limpia la pantalla.",
   "como_replicar": "Manuscrita amarilla #F2D64B, 3.2–3.6 % de la altura, centrada en y 0.24–0.42·H, una palabra por línea o dos; entrada en el pulso; limpia con 0.1–0.2 s de vacío antes de la siguiente frase.",
   "copiable": true
  },
  {
   "nombre": "palabra clave con otra tipografía",
   "categoria": "texto",
   "t_inicio": 1.28,
   "t_fin": 3.84,
   "descripcion": "La palabra que carga el sentido (sobrepensar, escenarios) sale en otra tipografía y 1.3–1.6× más grande que el resto.",
   "como_replicar": "Misma color, distinta familia (mayúsculas manuscritas o serif), 1.4× de tamaño; sólo una por frase.",
   "copiable": true
  },
  {
   "nombre": "ruleta de adjetivos que acelera",
   "categoria": "ritmo",
   "t_inicio": 5.12,
   "t_fin": 8.72,
   "descripcion": "La última palabra cambia en cada pulso por un sinónimo cada vez mejor, y cada cambio usa otra tipografía (manuscrita, sans negra, serif, itálica, condensada); los pulsos se aceleran de 0.40 a 0.24 s y el video termina en mitad de la ruleta (loop).",
   "como_replicar": "10–14 palabras; intervalos que bajan linealmente de 0.40 a 0.24 s; rota 5–6 fuentes; tamaño 3.6–4.2 % de alto; corta el video en el último cambio sin cierre.",
   "copiable": true
  },
  {
   "nombre": "marca de agua manuscrita",
   "categoria": "texto",
   "t_inicio": 0,
   "t_fin": 8.72,
   "descripcion": "Nombre de la cuenta en la misma manuscrita amarilla, pequeño, abajo al centro (~89 % de alto).",
   "como_replicar": "2 % de la altura, mismo color que el texto, y≈0.89·H.",
   "copiable": true
  },
  {
   "nombre": "sonido de pulsos que aceleran",
   "categoria": "sonido",
   "t_inicio": 0,
   "t_fin": 8.72,
   "descripcion": "La pista marca pulsos que se van acercando (0.56 s → 0.23 s) y el texto está montado sobre ellos; crea urgencia que contradice la calma visual.",
   "como_replicar": "Clics o notas cortas con intervalo decreciente; cada aparición de palabra en el pulso (±1 cuadro).",
   "copiable": true
  }
 ]
}
```

## EDL

```json
{
 "video": "DedAtYJNDTx",
 "duracion_s": 8.72,
 "resolucion": "1080x1920",
 "fps": 25,
 "formato": "9:16",
 "planos": [
  {
   "n": 1,
   "inicio": 0.0,
   "fin": 1.76,
   "imagen": "Plano fijo ilustrado: cielo azul noche (#13202B) con estrellitas dibujadas tipo asterisco; ladera café oscura en diagonal; figura luminosa amarilla con sombrero y una estrella encima, cargando un costal oscuro enorme, sube caminando en el sitio (ciclo corto).",
   "camara": "quieta",
   "texto_en_pantalla": "palabra a palabra: «Si» (0.24) / «Vas a» (0.72) / «SOBREPENSAR» en mayúsculas más grandes (1.28)",
   "audio": "pulsos suaves cada ~0.5 s",
   "transicion_entrada": "corte (inicio)",
   "dur": 1.76
  },
  {
   "n": 2,
   "inicio": 1.76,
   "fin": 2.08,
   "imagen": "mismo plano (la ilustración no cambia; sólo el texto)",
   "camara": "quieta",
   "texto_en_pantalla": "«Hazlo» sola",
   "audio": "pulso",
   "transicion_entrada": "corte de texto",
   "dur": 0.32
  },
  {
   "n": 3,
   "inicio": 2.08,
   "fin": 3.84,
   "imagen": "mismo plano (la ilustración no cambia; sólo el texto)",
   "camara": "quieta",
   "texto_en_pantalla": "vacío 0.16 s; «también» (2.24) / «imaginando» (2.64) / «los» (3.04) / «escenarios» en serif más grande (3.44)",
   "audio": "pulsos a ~0.42 s",
   "transicion_entrada": "corte de texto",
   "dur": 1.76
  },
  {
   "n": 4,
   "inicio": 3.84,
   "fin": 5.12,
   "imagen": "mismo plano (la ilustración no cambia; sólo el texto)",
   "camara": "quieta",
   "texto_en_pantalla": "«donde» (3.84) / «todo» (4.16) / «te» (4.40) / «sale» (~4.9)",
   "audio": "pulsos a ~0.35 s",
   "transicion_entrada": "corte de texto",
   "dur": 1.28
  },
  {
   "n": 5,
   "inicio": 5.12,
   "fin": 8.72,
   "imagen": "mismo plano (la ilustración no cambia; sólo el texto)",
   "camara": "quieta",
   "texto_en_pantalla": "4.ª línea que cambia de adjetivo y de tipografía en cada pulso: bien → fenomenal → espectacular → brillante → sobresaliente → Sublime → inolvidable → impresionante → maravilloso → destacable → fenomenal → hermoso → impecable",
   "audio": "pulsos que aceleran de 0.40 a 0.24 s",
   "transicion_entrada": "corte de texto",
   "dur": 3.6
  }
 ]
}
```
