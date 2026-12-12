# F1-imagen-quieta-frase · DfKcjhsOWgg
- Enlace: https://www.instagram.com/reel/DfKcjhsOWgg/
- Nota del encargo: paisaje costero, serif centrada You can do.
- Duración: None s · Vistas: None · Likes: 77640

## Diagnóstico


- Duración: 43.4 s · 1412x1080 a 60.0 fps · formato: banda horizontal ~4:3 (entre barras en 9:16)
- Planos: 27 · duración media 1.61 s (cortes por detección de escena + revisión visual)
- Gancho 0–3 s: cara conocida de TV + subtítulo «pasamos la vida mirando sin ver»: autoridad cálida.
- Desarrollo: montaje de naturaleza de 1.1 s que «enseña a ver». Reengancha a los 25 s con texto que se escribe solo (barra diagonal). Remate: «You can do.» sobre persona frente a la bahía; cierre con 8 s de atardecer.
- Texto: subtítulos pequeños sans al inicio; luego serif condensada blanca ≈5 % de alto, centrada, letra por letra con barra cursora.
- Imagen: 4:3, cámara quieta, grade saturado turquesa-naranja, fauna y paisaje.
- Sonido: voz del clip sobre música; luego música sola; el plano final sostiene la cola.
- Por qué funciona: nostalgia + permiso («puedes»); se manda a quien quiere empezar a pintar/crear.
- Copiable: gancho con clip de autoridad, escritura con barra, ritmo 1.1 s, plano final largo. No copiable: clip y voz del programa, frases textuales del personaje.
- Sub-variante: **banda horizontal + clip de voz + montaje + texto final**.

## Técnicas

```json
{
 "video": "DfKcjhsOWgg",
 "familia": "F1-imagen-quieta-frase",
 "techniques": [
  {
   "nombre": "clip de autoridad como gancho",
   "categoria": "estructura",
   "t_inicio": 0,
   "t_fin": 5.08,
   "descripcion": "Abre con 5 s de un personaje conocido diciendo la frase-tesis, con subtítulos; luego la tesis se demuestra con imágenes propias.",
   "como_replicar": "Clip de 4–6 s (propio o con licencia) con subtítulo pequeño; corte a montaje propio cuando termina la idea.",
   "copiable": true
  },
  {
   "nombre": "montaje de 1.1 s al pulso",
   "categoria": "ritmo",
   "t_inicio": 5.08,
   "t_fin": 25.57,
   "descripcion": "Veinte planos de naturaleza de ~1.1 s, uno por compás.",
   "como_replicar": "Planos de 1.0–1.3 s; ordenar por color (turquesa→verde→ocre).",
   "copiable": true
  },
  {
   "nombre": "escritura con barra diagonal",
   "categoria": "texto",
   "t_inicio": 25.57,
   "t_fin": 32.32,
   "descripcion": "Las palabras se escriben letra por letra y una barra blanca diagonal funciona como cursor que va delante.",
   "como_replicar": "Serif condensada (Playfair/Didot condensada) ≈5 % alto, blanco; 1 letra cada 2 cuadros; barra «\\» blanca 2× la altura de la x, avanza con la última letra y desaparece al terminar.",
   "copiable": true
  },
  {
   "nombre": "grade turquesa-naranja saturado",
   "categoria": "color",
   "t_inicio": 5.08,
   "t_fin": 43.4,
   "descripcion": "Cian/turquesa en agua, naranjas intensos, alto contraste, viñeta.",
   "como_replicar": "Saturación +25 %, curva S fuerte, hue del cian hacia turquesa, naranjas +15 % de luminancia.",
   "copiable": true
  },
  {
   "nombre": "plano final largo sin texto",
   "categoria": "ritmo",
   "t_inicio": 34.98,
   "t_fin": 43.35,
   "descripcion": "8 s de un atardecer fijo para respirar y releer el caption.",
   "como_replicar": "Plano final 6–8 s, música baja −6 dB, fade a negro opcional.",
   "copiable": true
  },
  {
   "nombre": "clip de TV con derechos",
   "categoria": "imagen",
   "t_inicio": 0,
   "t_fin": 5.08,
   "descripcion": "El clip inicial y su voz pertenecen a terceros.",
   "como_replicar": "Sustituir por clip propio o de dominio público.",
   "copiable": false
  }
 ]
}
```

## EDL

```json
{
 "video": "DfKcjhsOWgg",
 "duracion_s": 43.35,
 "resolucion": "1412x1080",
 "fps": 60.0,
 "formato": "banda horizontal ~4:3 (entre barras en 9:16)",
 "planos": [
  {
   "n": 1,
   "inicio": 0.0,
   "fin": 5.08,
   "dur": 5.08,
   "imagen": "pintor famoso de TV frente a su lienzo (clip de archivo de terceros)",
   "camara": "quieta",
   "texto_en_pantalla": "[subtítulos del clip: pasamos la vida mirando sin ver]",
   "audio": "voz del clip de archivo (pintor) + música suave",
   "transicion_entrada": "inicio en el cuadro 0"
  },
  {
   "n": 2,
   "inicio": 5.08,
   "fin": 6.3,
   "dur": 1.22,
   "imagen": "costa rocosa turquesa",
   "camara": "quieta",
   "texto_en_pantalla": null,
   "audio": "voz del clip de archivo (pintor) + música suave",
   "transicion_entrada": "corte"
  },
  {
   "n": 3,
   "inicio": 6.3,
   "fin": 7.38,
   "dur": 1.08,
   "imagen": "valle con árboles secos y flores moradas",
   "camara": "quieta",
   "texto_en_pantalla": null,
   "audio": "voz del clip de archivo (pintor) + música suave",
   "transicion_entrada": "corte"
  },
  {
   "n": 4,
   "inicio": 7.38,
   "fin": 8.5,
   "dur": 1.12,
   "imagen": "lagartija en tronco",
   "camara": "quieta",
   "texto_en_pantalla": null,
   "audio": "voz del clip de archivo (pintor) + música suave",
   "transicion_entrada": "corte"
  },
  {
   "n": 5,
   "inicio": 8.5,
   "fin": 9.83,
   "dur": 1.33,
   "imagen": "hojas de palma a contraluz",
   "camara": "quieta",
   "texto_en_pantalla": null,
   "audio": "voz del clip de archivo (pintor) + música suave",
   "transicion_entrada": "corte"
  },
  {
   "n": 6,
   "inicio": 9.83,
   "fin": 10.93,
   "dur": 1.1,
   "imagen": "árbol solitario en llanura",
   "camara": "quieta",
   "texto_en_pantalla": null,
   "audio": "voz del clip de archivo (pintor) + música suave",
   "transicion_entrada": "corte"
  },
  {
   "n": 7,
   "inicio": 10.93,
   "fin": 12.03,
   "dur": 1.1,
   "imagen": "montaña azul y llanura",
   "camara": "quieta",
   "texto_en_pantalla": null,
   "audio": "voz del clip de archivo (pintor) + música suave",
   "transicion_entrada": "corte"
  },
  {
   "n": 8,
   "inicio": 12.03,
   "fin": 13.18,
   "dur": 1.15,
   "imagen": "sapo sobre piedras",
   "camara": "quieta",
   "texto_en_pantalla": null,
   "audio": "voz del clip de archivo (pintor) + música suave",
   "transicion_entrada": "corte"
  },
  {
   "n": 9,
   "inicio": 13.18,
   "fin": 14.2,
   "dur": 1.02,
   "imagen": "planta con gotas",
   "camara": "quieta",
   "texto_en_pantalla": null,
   "audio": "voz del clip de archivo (pintor) + música suave",
   "transicion_entrada": "corte"
  },
  {
   "n": 10,
   "inicio": 14.2,
   "fin": 15.2,
   "dur": 1.0,
   "imagen": "cascada con hombre de espaldas",
   "camara": "quieta",
   "texto_en_pantalla": null,
   "audio": "voz del clip de archivo (pintor) + música suave",
   "transicion_entrada": "corte"
  },
  {
   "n": 11,
   "inicio": 15.2,
   "fin": 16.27,
   "dur": 1.07,
   "imagen": "fauna y paisajes de costa (canguro, playa, rocas)",
   "camara": "quieta",
   "texto_en_pantalla": null,
   "audio": "voz del clip de archivo (pintor) + música suave",
   "transicion_entrada": "corte"
  },
  {
   "n": 12,
   "inicio": 16.27,
   "fin": 17.92,
   "dur": 1.65,
   "imagen": "fauna y paisajes de costa (canguro, playa, rocas)",
   "camara": "quieta",
   "texto_en_pantalla": null,
   "audio": "voz del clip de archivo (pintor) + música suave",
   "transicion_entrada": "corte"
  },
  {
   "n": 13,
   "inicio": 17.92,
   "fin": 19.2,
   "dur": 1.28,
   "imagen": "fauna y paisajes de costa (canguro, playa, rocas)",
   "camara": "quieta",
   "texto_en_pantalla": null,
   "audio": "voz del clip de archivo (pintor) + música suave",
   "transicion_entrada": "corte"
  },
  {
   "n": 14,
   "inicio": 19.2,
   "fin": 20.28,
   "dur": 1.08,
   "imagen": "fauna y paisajes de costa (canguro, playa, rocas)",
   "camara": "quieta",
   "texto_en_pantalla": null,
   "audio": "voz del clip de archivo (pintor) + música suave",
   "transicion_entrada": "corte"
  },
  {
   "n": 15,
   "inicio": 20.28,
   "fin": 21.48,
   "dur": 1.2,
   "imagen": "fauna y paisajes de costa (canguro, playa, rocas)",
   "camara": "quieta",
   "texto_en_pantalla": null,
   "audio": "voz del clip de archivo (pintor) + música suave",
   "transicion_entrada": "corte"
  },
  {
   "n": 16,
   "inicio": 21.48,
   "fin": 22.48,
   "dur": 1.0,
   "imagen": "fauna y paisajes de costa (canguro, playa, rocas)",
   "camara": "quieta",
   "texto_en_pantalla": null,
   "audio": "voz del clip de archivo (pintor) + música suave",
   "transicion_entrada": "corte"
  },
  {
   "n": 17,
   "inicio": 22.48,
   "fin": 23.5,
   "dur": 1.02,
   "imagen": "fauna y paisajes de costa (canguro, playa, rocas)",
   "camara": "quieta",
   "texto_en_pantalla": null,
   "audio": "voz del clip de archivo (pintor) + música suave",
   "transicion_entrada": "corte"
  },
  {
   "n": 18,
   "inicio": 23.5,
   "fin": 24.55,
   "dur": 1.05,
   "imagen": "fauna y paisajes de costa (canguro, playa, rocas)",
   "camara": "quieta",
   "texto_en_pantalla": null,
   "audio": "voz del clip de archivo (pintor) + música suave",
   "transicion_entrada": "corte"
  },
  {
   "n": 19,
   "inicio": 24.55,
   "fin": 25.57,
   "dur": 1.02,
   "imagen": "fauna y paisajes de costa (canguro, playa, rocas)",
   "camara": "quieta",
   "texto_en_pantalla": null,
   "audio": "voz del clip de archivo (pintor) + música suave",
   "transicion_entrada": "corte"
  },
  {
   "n": 20,
   "inicio": 25.57,
   "fin": 26.83,
   "dur": 1.26,
   "imagen": "acantilado con mar",
   "camara": "quieta",
   "texto_en_pantalla": "[palabras serif que se escriben con una barra: el talento es interés + práctica]",
   "audio": "música sola, crece",
   "transicion_entrada": "corte"
  },
  {
   "n": 21,
   "inicio": 26.83,
   "fin": 28.32,
   "dur": 1.49,
   "imagen": "playa desde la arena",
   "camara": "quieta",
   "texto_en_pantalla": "[palabras serif que se escriben con una barra: el talento es interés + práctica]",
   "audio": "música sola, crece",
   "transicion_entrada": "corte"
  },
  {
   "n": 22,
   "inicio": 28.32,
   "fin": 29.9,
   "dur": 1.58,
   "imagen": "rocas naranjas en mar turquesa",
   "camara": "quieta",
   "texto_en_pantalla": "[palabras serif que se escriben con una barra: el talento es interés + práctica]",
   "audio": "música sola, crece",
   "transicion_entrada": "corte"
  },
  {
   "n": 23,
   "inicio": 29.9,
   "fin": 30.92,
   "dur": 1.02,
   "imagen": "acantilado verde en silueta con caminante",
   "camara": "quieta",
   "texto_en_pantalla": "[palabras serif que se escriben con una barra: el talento es interés + práctica]",
   "audio": "música sola, crece",
   "transicion_entrada": "corte"
  },
  {
   "n": 24,
   "inicio": 30.92,
   "fin": 32.32,
   "dur": 1.4,
   "imagen": "hombre de espaldas frente a bahía",
   "camara": "quieta",
   "texto_en_pantalla": "You can do.",
   "audio": "música sola, crece",
   "transicion_entrada": "corte"
  },
  {
   "n": 25,
   "inicio": 32.32,
   "fin": 33.45,
   "dur": 1.13,
   "imagen": "calle de barrio al atardecer con hojas",
   "camara": "quieta",
   "texto_en_pantalla": null,
   "audio": "música sola, crece",
   "transicion_entrada": "corte"
  },
  {
   "n": 26,
   "inicio": 33.45,
   "fin": 34.98,
   "dur": 1.53,
   "imagen": "lago naranja con señal reflejada",
   "camara": "quieta",
   "texto_en_pantalla": null,
   "audio": "música sola, crece",
   "transicion_entrada": "corte"
  },
  {
   "n": 27,
   "inicio": 34.98,
   "fin": 43.35,
   "dur": 8.37,
   "imagen": "atardecer naranja con siluetas y botes",
   "camara": "quieta, plano final largo",
   "texto_en_pantalla": null,
   "audio": "música de cierre sobre plano fijo",
   "transicion_entrada": "corte"
  }
 ]
}
```
