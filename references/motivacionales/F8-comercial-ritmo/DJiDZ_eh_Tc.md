# F8-comercial-ritmo · DJiDZ_eh_Tc
- Enlace: https://www.instagram.com/reel/DJiDZ_eh_Tc/
- Nota del encargo: 23 planos en 15 s
- Duración: None s · Vistas: None · Likes: 25951

## Diagnóstico

- 12.05 s, 9:16 1080×1920, 30 fps. 25 entradas en el EDL = 22 planos reales + 3 placas de barrido (whip). Media 0.48 s; mínima 4 cuadros.
- El detector automático marcaba falsos cortes dentro de los barridos y en el destello de f214; los cortes se verificaron cuadro a cuadro (hoja de 360 cuadros).
## Gancho 0–3 s
Plano holandés de la línea de salida (0.73 s) y ráfaga de macros de preparación (agujetas, tacos) de 6-20 cuadros, cada corte en un golpe de la pista.
## Desarrollo y remate
Respiro cenital de 1.27 s (3.73–5.0) antes del arranque; barrido → carrera con planos de 0.3-0.8 s; tres close-ups de corredoras (rosa, azul, rojo) y cierre en general. No hay tagline ni texto.
## Texto
Ninguno.
## Imagen
Paleta de dos colores: azul de pista + piel/uniformes rojos/rosas. Cenitales, holandeses, contrapicados. Motion blur natural y whip pans de 4 cuadros. Luz dura de tarde.
## Sonido
Pista hip-hop ~89 bpm con letra (no copiar). 54 % de cortes a <120 ms de un golpe; el corte llega ~1 cuadro después del golpe.
## Por qué funciona
Densidad: muestra 22 imágenes distintas en 12 s; se lo mandan entre filmmakers/atletas como "así se edita".
## Copiable / no
Copiable: ritmo, respiro, barridos, composición. No: canción, imágenes.

## Técnicas

```json
{
 "video": "DJiDZ_eh_Tc",
 "familia": "F8-comercial-ritmo",
 "techniques": [
  {
   "nombre": "rafaga de micro-planos",
   "categoria": "ritmo",
   "t_inicio": 0.73,
   "t_fin": 3.73,
   "descripcion": "6 planos de 6-15 cuadros (0.2-0.5 s) de preparación: agujetas, tacos, manos.",
   "como_replicar": "Planos de 6-15 cuadros a 30 fps; cada corte en golpe de la pista (±1 cuadro).",
   "copiable": true
  },
  {
   "nombre": "respiro largo antes del arranque",
   "categoria": "ritmo",
   "t_inicio": 3.73,
   "t_fin": 5.0,
   "descripcion": "Un plano cenital de 1.27 s (2.5x la media) congela la tensión justo antes de la salida.",
   "como_replicar": "Tras 6-8 planos cortos meter uno de 1.0-1.5 s quieto; luego barrido.",
   "copiable": true
  },
  {
   "nombre": "whip pan como transición",
   "categoria": "transicion",
   "t_inicio": 5.0,
   "t_fin": 5.27,
   "descripcion": "Barrido de pista con motion blur de 4 cuadros une dos planos de acción.",
   "como_replicar": "Insertar 3-5 cuadros de barrido (o blur direccional 60-120 px) entre planos; whoosh 150 ms antes.",
   "copiable": true
  },
  {
   "nombre": "planos holandeses e invertidos",
   "categoria": "imagen",
   "t_inicio": 0.0,
   "t_fin": 12.0,
   "descripcion": "La cámara se inclina 30-90° y usa cenitales; la pista azul y las líneas blancas hacen la composición gráfica.",
   "como_replicar": "Rotar 15-90°, cenital, contrapicado; mantener una paleta de 2 colores (azul pista + piel/uniforme).",
   "copiable": true
  },
  {
   "nombre": "corte al golpe",
   "categoria": "sonido",
   "t_inicio": 0.0,
   "t_fin": 12.0,
   "descripcion": "54 % de los cortes caen a menos de 120 ms de un golpe fuerte; mediana +35 ms (el sonido llega un cuadro antes).",
   "como_replicar": "Cortar en el golpe o 1 cuadro después; nunca antes.",
   "copiable": true
  },
  {
   "nombre": "cierre en general sin remate",
   "categoria": "estructura",
   "t_inicio": 10.97,
   "t_fin": 12.05,
   "descripcion": "Termina en un plano general de 1 s sin texto: pieza de portafolio, loop.",
   "como_replicar": "Último plano general de 1-1.5 s; si es comercial añadir tagline (no lo tiene).",
   "copiable": true
  }
 ]
}
```

## EDL

```json
{
 "video": "DJiDZ_eh_Tc",
 "duracion_s": 12.0,
 "resolucion": "1080x1920",
 "fps": 30.0,
 "formato": "9:16",
 "n_planos": 25,
 "dur_media_plano_s": 0.48,
 "metodo": "cortes por diferencia estructural cuadro a cuadro + similitud antes/después (descarta destellos); segmentos descritos a mano desde hojas de contacto",
 "planos": [
  {
   "n": 1,
   "inicio": 0.0,
   "fin": 0.733,
   "dur": 0.733,
   "imagen": "general vertical inclinada: atletas en la línea de salida, cielo azul",
   "camara": "quieta, holandesa",
   "texto_en_pantalla": null,
   "audio": "música hip-hop entra; golpe a 0.74 s",
   "transicion_entrada": "inicio"
  },
  {
   "n": 2,
   "inicio": 0.733,
   "fin": 1.0,
   "dur": 0.267,
   "imagen": "close-up de tenis/zapatillas y manos amarrando agujetas",
   "camara": "macro, leve push-in",
   "texto_en_pantalla": null,
   "audio": "golpe en el corte",
   "transicion_entrada": "corte"
  },
  {
   "n": 3,
   "inicio": 1.0,
   "fin": 1.367,
   "dur": 0.367,
   "imagen": "close-up de tenis/zapatillas y manos amarrando agujetas",
   "camara": "macro, leve push-in",
   "texto_en_pantalla": null,
   "audio": "golpe en el corte",
   "transicion_entrada": "corte"
  },
  {
   "n": 4,
   "inicio": 1.367,
   "fin": 2.033,
   "dur": 0.666,
   "imagen": "cenital de atletas agachadas en los tacos",
   "camara": "quieta",
   "texto_en_pantalla": null,
   "audio": "música",
   "transicion_entrada": "corte"
  },
  {
   "n": 5,
   "inicio": 2.033,
   "fin": 2.4,
   "dur": 0.367,
   "imagen": "close-ups de pie en el taco de salida (dos ángulos)",
   "camara": "macro baja",
   "texto_en_pantalla": null,
   "audio": "golpes cortos 2.07/2.37/2.72",
   "transicion_entrada": "corte"
  },
  {
   "n": 6,
   "inicio": 2.4,
   "fin": 2.667,
   "dur": 0.267,
   "imagen": "close-ups de pie en el taco de salida (dos ángulos)",
   "camara": "macro baja",
   "texto_en_pantalla": null,
   "audio": "golpes cortos 2.07/2.37/2.72",
   "transicion_entrada": "corte"
  },
  {
   "n": 7,
   "inicio": 2.667,
   "fin": 2.867,
   "dur": 0.2,
   "imagen": "close-ups de pie en el taco de salida (dos ángulos)",
   "camara": "macro baja",
   "texto_en_pantalla": null,
   "audio": "golpes cortos 2.07/2.37/2.72",
   "transicion_entrada": "corte"
  },
  {
   "n": 8,
   "inicio": 2.867,
   "fin": 3.233,
   "dur": 0.366,
   "imagen": "piernas y mano apoyada en la pista azul",
   "camara": "baja, quieta",
   "texto_en_pantalla": null,
   "audio": "música",
   "transicion_entrada": "corte"
  },
  {
   "n": 9,
   "inicio": 3.233,
   "fin": 3.733,
   "dur": 0.5,
   "imagen": "piernas y mano apoyada en la pista azul",
   "camara": "baja, quieta",
   "texto_en_pantalla": null,
   "audio": "música",
   "transicion_entrada": "corte"
  },
  {
   "n": 10,
   "inicio": 3.733,
   "fin": 5.0,
   "dur": 1.267,
   "imagen": "plano largo cenital de los carriles con todas las corredoras (respiro de 1.27 s)",
   "camara": "dron cenital lento",
   "texto_en_pantalla": null,
   "audio": "pre-salida",
   "transicion_entrada": "corte"
  },
  {
   "n": 11,
   "inicio": 5.0,
   "fin": 5.133,
   "dur": 0.133,
   "imagen": "barrido de pista y cuerpos borrosos",
   "camara": "whip pan",
   "texto_en_pantalla": null,
   "audio": "whoosh / salida",
   "transicion_entrada": "whip pan (barrido con motion blur de pista)"
  },
  {
   "n": 12,
   "inicio": 5.133,
   "fin": 5.267,
   "dur": 0.134,
   "imagen": "barrido de pista y cuerpos borrosos",
   "camara": "whip pan",
   "texto_en_pantalla": null,
   "audio": "whoosh / salida",
   "transicion_entrada": "whip pan / blur"
  },
  {
   "n": 13,
   "inicio": 5.267,
   "fin": 5.633,
   "dur": 0.366,
   "imagen": "cenital cercano de corredoras arrancando",
   "camara": "handheld",
   "texto_en_pantalla": null,
   "audio": "música",
   "transicion_entrada": "corte"
  },
  {
   "n": 14,
   "inicio": 5.633,
   "fin": 6.433,
   "dur": 0.8,
   "imagen": "general a ras de pista, las corredoras entran a cuadro",
   "camara": "baja, paneo",
   "texto_en_pantalla": null,
   "audio": "música",
   "transicion_entrada": "corte"
  },
  {
   "n": 15,
   "inicio": 6.433,
   "fin": 6.767,
   "dur": 0.334,
   "imagen": "travelling lateral del grupo corriendo",
   "camara": "tracking lateral",
   "texto_en_pantalla": null,
   "audio": "música",
   "transicion_entrada": "corte"
  },
  {
   "n": 16,
   "inicio": 6.767,
   "fin": 7.133,
   "dur": 0.366,
   "imagen": "sombras de piernas sobre la pista, motion blur",
   "camara": "baja, rápida",
   "texto_en_pantalla": null,
   "audio": "música",
   "transicion_entrada": "corte"
  },
  {
   "n": 17,
   "inicio": 7.133,
   "fin": 7.767,
   "dur": 0.634,
   "imagen": "general frontal de las corredoras",
   "camara": "teleobjetivo",
   "texto_en_pantalla": null,
   "audio": "música",
   "transicion_entrada": "destello/flash"
  },
  {
   "n": 18,
   "inicio": 7.767,
   "fin": 8.133,
   "dur": 0.366,
   "imagen": "piernas en close-up corriendo",
   "camara": "baja",
   "texto_en_pantalla": null,
   "audio": "música",
   "transicion_entrada": "corte"
  },
  {
   "n": 19,
   "inicio": 8.133,
   "fin": 8.433,
   "dur": 0.3,
   "imagen": "barrido de líneas de la pista",
   "camara": "whip pan",
   "texto_en_pantalla": null,
   "audio": "whoosh",
   "transicion_entrada": "whip pan (barrido de pista)"
  },
  {
   "n": 20,
   "inicio": 8.433,
   "fin": 9.133,
   "dur": 0.7,
   "imagen": "general alta de la recta",
   "camara": "alta, quieta",
   "texto_en_pantalla": null,
   "audio": "música",
   "transicion_entrada": "corte tras barrido"
  },
  {
   "n": 21,
   "inicio": 9.133,
   "fin": 9.4,
   "dur": 0.267,
   "imagen": "corredora de rosa en close-up",
   "camara": "tracking",
   "texto_en_pantalla": null,
   "audio": "golpe",
   "transicion_entrada": "corte"
  },
  {
   "n": 22,
   "inicio": 9.4,
   "fin": 9.8,
   "dur": 0.4,
   "imagen": "corredora de azul",
   "camara": "tracking",
   "texto_en_pantalla": null,
   "audio": "golpe",
   "transicion_entrada": "corte"
  },
  {
   "n": 23,
   "inicio": 9.8,
   "fin": 10.467,
   "dur": 0.667,
   "imagen": "contrapicado de corredora de rojo contra el cielo",
   "camara": "contrapicado",
   "texto_en_pantalla": null,
   "audio": "música",
   "transicion_entrada": "corte"
  },
  {
   "n": 24,
   "inicio": 10.467,
   "fin": 10.967,
   "dur": 0.5,
   "imagen": "contrapicado de corredora de rojo contra el cielo",
   "camara": "contrapicado",
   "texto_en_pantalla": null,
   "audio": "música",
   "transicion_entrada": "corte"
  },
  {
   "n": 25,
   "inicio": 10.967,
   "fin": 12.0,
   "dur": 1.033,
   "imagen": "general de gradas y pista: cierre",
   "camara": "quieta",
   "texto_en_pantalla": null,
   "audio": "música sigue (sin remate)",
   "transicion_entrada": "corte"
  }
 ]
}
```
