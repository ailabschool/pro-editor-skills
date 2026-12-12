# F5-vida-vivida · DYReGXNzoWm
- Enlace: https://www.instagram.com/reel/DYReGXNzoWm/
- Nota del encargo: un outfit, muchas actividades, timestamps
- Duración: None s · Vistas: None · Likes: 3

## Diagnóstico


- Enlace: https://www.instagram.com/reel/DYReGXNzoWm/ · nota del encargo: un outfit, muchas actividades, timestamps
- Duración 39.6 s · 1080x1920 · 30 fps · formato: 9:16
- Planos: 54 · duración media 0.73 s · mediana 0.73 s · tempo detectado ~124 bpm

## Estructura
- **Gancho 0-3 s:** Promesa con número ('100 actividades con un solo outfit') tecleada letra por letra mientras se viste.
- **Desarrollo:** Cada bloque horario es una etiqueta nueva que se teclea; debajo, 2-5 clips de la misma actividad. El outfit es el hilo de continuidad.
- **Remate / cierre:** 'ME TIME' al final: recompensa emocional tras la lista de pendientes.

## Texto
Caja blanca de esquinas redondeadas con texto negro sans ~1.4 % de alto, abajo (~80 % de la altura) o arriba en tomas con piso; efecto maquina de escribir ~30 caracteres/s; la etiqueta persiste mientras dura la actividad.

## Imagen
Celular sin estabilizar, luz natural de casa, tonos neutros (café/crema) que combinan con el outfit. Planos de 0.5-1.2 s.

## Sonido
Cancion con letra; sin voz. Cortes sin rejilla (R=0.10). Cortes vs golpes (medición propia): 36 % a <=80 ms de un golpe (azar 34 %); 58 % si se cuenta medio golpe (azar ~68 %).

## Por qué funciona
Identificacion de mamás ocupadas + recomendacion de producto implicita (el conjunto). Se manda a la amiga 'esto es literal mi día'.

## Qué se puede copiar y qué no
Copiable: etiquetas horarias tecleadas, un outfit como hilo, cierre con 'tiempo para mi'. No copiar: canción, marcas (TV/streaming).

Archivos: `edl.json` (planos), `techniques.json` (técnicas reutilizables). Análisis de ritmo hecho con `beats.py` de la skill `reel-vida-vivida-montaje`.

## Técnicas

```json
{
 "video": "DYReGXNzoWm",
 "familia": "F5",
 "techniques": [
  {
   "nombre": "etiqueta horaria tecleada",
   "categoria": "texto",
   "t_inicio": 7.0,
   "t_fin": 39.6,
   "descripcion": "Caja blanca con hora + actividad que se escribe letra por letra.",
   "como_replicar": "Sans 1.4 % alto, negro #111 sobre blanco, radio 22 % del alto de letra, 30-35 caracteres/s, y=78 %.",
   "copiable": true
  },
  {
   "nombre": "un outfit como hilo",
   "categoria": "estructura",
   "t_inicio": 0,
   "t_fin": 39.6,
   "descripcion": "La misma ropa en todas las actividades da continuidad sin narración.",
   "como_replicar": "Grabar todas las tomas con el mismo vestuario; abrir mostrando cuando te lo pones.",
   "copiable": true
  },
  {
   "nombre": "promesa con número",
   "categoria": "estructura",
   "t_inicio": 0,
   "t_fin": 7.0,
   "descripcion": "Gancho con cifra exagerada que el video demuestra.",
   "como_replicar": "Una frase <12 palabras con número, tecleada en los primeros 2 s.",
   "copiable": true
  },
  {
   "nombre": "varios clips por etiqueta",
   "categoria": "ritmo",
   "t_inicio": 7.0,
   "t_fin": 39.6,
   "descripcion": "La etiqueta se mantiene y debajo se cortan 2-5 clips de la misma actividad.",
   "como_replicar": "Etiqueta nueva solo cuando cambia la hora; clips de 0.5-1.2 s.",
   "copiable": true
  },
  {
   "nombre": "recompensa final",
   "categoria": "estructura",
   "t_inicio": 37.0,
   "t_fin": 39.6,
   "descripcion": "Ultimo bloque = descanso propio.",
   "como_replicar": "Ultima etiqueta con 'tiempo para mi' sobre plano quieto 2 s.",
   "copiable": true
  }
 ]
}
```

## EDL

```json
{
 "video": "DYReGXNzoWm",
 "duracion_s": 39.64,
 "resolucion": "1080x1920",
 "fps": 30.0,
 "formato": "9:16",
 "tempo_bpm_detectado": 124.4,
 "nota": "Cortes detectados por diferencia de cuadros (umbral adaptativo) y revisados en hoja de contacto; las descripciones se agrupan por tramo. Algunos 'planos' pueden ser cambios de texto o de encuadre dentro de la misma toma.",
 "planos": [
  {
   "n": 1,
   "inicio": 0.0,
   "fin": 0.833,
   "dur": 0.833,
   "imagen": "vestidor: se maquilla y se pone el conjunto (el outfit del día)",
   "cámara": "celular en mano / tripie, plano medio",
   "texto_en_pantalla": "How one outfit gets me through 100 different activities... (se teclea)",
   "audio": "canción pop con letra",
   "transicion_entrada": "inicio"
  },
  {
   "n": 2,
   "inicio": 0.833,
   "fin": 1.333,
   "dur": 0.5,
   "imagen": "vestidor: se maquilla y se pone el conjunto (el outfit del día)",
   "cámara": "celular en mano / tripie, plano medio",
   "texto_en_pantalla": "How one outfit gets me through 100 different activities... (se teclea)",
   "audio": "canción pop con letra",
   "transicion_entrada": "corte"
  },
  {
   "n": 3,
   "inicio": 1.333,
   "fin": 1.867,
   "dur": 0.534,
   "imagen": "vestidor: se maquilla y se pone el conjunto (el outfit del día)",
   "cámara": "celular en mano / tripie, plano medio",
   "texto_en_pantalla": "How one outfit gets me through 100 different activities... (se teclea)",
   "audio": "canción pop con letra",
   "transicion_entrada": "corte"
  },
  {
   "n": 4,
   "inicio": 1.867,
   "fin": 2.6,
   "dur": 0.733,
   "imagen": "vestidor: se maquilla y se pone el conjunto (el outfit del día)",
   "cámara": "celular en mano / tripie, plano medio",
   "texto_en_pantalla": "How one outfit gets me through 100 different activities... (se teclea)",
   "audio": "canción pop con letra",
   "transicion_entrada": "corte"
  },
  {
   "n": 5,
   "inicio": 2.6,
   "fin": 3.4,
   "dur": 0.8,
   "imagen": "vestidor: se maquilla y se pone el conjunto (el outfit del día)",
   "cámara": "celular en mano / tripie, plano medio",
   "texto_en_pantalla": "How one outfit gets me through 100 different activities... (se teclea)",
   "audio": "canción pop con letra",
   "transicion_entrada": "corte"
  },
  {
   "n": 6,
   "inicio": 3.4,
   "fin": 4.2,
   "dur": 0.8,
   "imagen": "vestidor: se maquilla y se pone el conjunto (el outfit del día)",
   "cámara": "celular en mano / tripie, plano medio",
   "texto_en_pantalla": "How one outfit gets me through 100 different activities... (se teclea)",
   "audio": "canción pop con letra",
   "transicion_entrada": "corte"
  },
  {
   "n": 7,
   "inicio": 4.2,
   "fin": 5.067,
   "dur": 0.867,
   "imagen": "vestidor: se maquilla y se pone el conjunto (el outfit del día)",
   "cámara": "celular en mano / tripie, plano medio",
   "texto_en_pantalla": "How one outfit gets me through 100 different activities... (se teclea)",
   "audio": "canción pop con letra",
   "transicion_entrada": "corte"
  },
  {
   "n": 8,
   "inicio": 5.067,
   "fin": 5.933,
   "dur": 0.866,
   "imagen": "vestidor: se maquilla y se pone el conjunto (el outfit del día)",
   "cámara": "celular en mano / tripie, plano medio",
   "texto_en_pantalla": "How one outfit gets me through 100 different activities... (se teclea)",
   "audio": "canción pop con letra",
   "transicion_entrada": "corte"
  },
  {
   "n": 9,
   "inicio": 5.933,
   "fin": 6.733,
   "dur": 0.8,
   "imagen": "vestidor: se maquilla y se pone el conjunto (el outfit del día)",
   "cámara": "celular en mano / tripie, plano medio",
   "texto_en_pantalla": "How one outfit gets me through 100 different activities... (se teclea)",
   "audio": "canción pop con letra",
   "transicion_entrada": "corte"
  },
  {
   "n": 10,
   "inicio": 6.733,
   "fin": 7.333,
   "dur": 0.6,
   "imagen": "6:15 vestir a los niños y bajar; 6:45 despertar la casa y dar de comer",
   "cámara": "handheld, seguimiento de espalda",
   "texto_en_pantalla": "(etiquetas parafraseadas) 6:15 vestir a los niños / 6:45 despertar la casa y dar de comer",
   "audio": "canción",
   "transicion_entrada": "corte"
  },
  {
   "n": 11,
   "inicio": 7.333,
   "fin": 8.033,
   "dur": 0.7,
   "imagen": "6:15 vestir a los niños y bajar; 6:45 despertar la casa y dar de comer",
   "cámara": "handheld, seguimiento de espalda",
   "texto_en_pantalla": "(etiquetas parafraseadas) 6:15 vestir a los niños / 6:45 despertar la casa y dar de comer",
   "audio": "canción",
   "transicion_entrada": "corte"
  },
  {
   "n": 12,
   "inicio": 8.033,
   "fin": 8.733,
   "dur": 0.7,
   "imagen": "6:15 vestir a los niños y bajar; 6:45 despertar la casa y dar de comer",
   "cámara": "handheld, seguimiento de espalda",
   "texto_en_pantalla": "(etiquetas parafraseadas) 6:15 vestir a los niños / 6:45 despertar la casa y dar de comer",
   "audio": "canción",
   "transicion_entrada": "corte"
  },
  {
   "n": 13,
   "inicio": 8.733,
   "fin": 9.467,
   "dur": 0.734,
   "imagen": "6:15 vestir a los niños y bajar; 6:45 despertar la casa y dar de comer",
   "cámara": "handheld, seguimiento de espalda",
   "texto_en_pantalla": "(etiquetas parafraseadas) 6:15 vestir a los niños / 6:45 despertar la casa y dar de comer",
   "audio": "canción",
   "transicion_entrada": "corte"
  },
  {
   "n": 14,
   "inicio": 9.467,
   "fin": 10.2,
   "dur": 0.733,
   "imagen": "6:15 vestir a los niños y bajar; 6:45 despertar la casa y dar de comer",
   "cámara": "handheld, seguimiento de espalda",
   "texto_en_pantalla": "(etiquetas parafraseadas) 6:15 vestir a los niños / 6:45 despertar la casa y dar de comer",
   "audio": "canción",
   "transicion_entrada": "corte"
  },
  {
   "n": 15,
   "inicio": 10.2,
   "fin": 11.3,
   "dur": 1.1,
   "imagen": "6:15 vestir a los niños y bajar; 6:45 despertar la casa y dar de comer",
   "cámara": "handheld, seguimiento de espalda",
   "texto_en_pantalla": "(etiquetas parafraseadas) 6:15 vestir a los niños / 6:45 despertar la casa y dar de comer",
   "audio": "canción",
   "transicion_entrada": "corte"
  },
  {
   "n": 16,
   "inicio": 11.3,
   "fin": 11.833,
   "dur": 0.533,
   "imagen": "6:15 vestir a los niños y bajar; 6:45 despertar la casa y dar de comer",
   "cámara": "handheld, seguimiento de espalda",
   "texto_en_pantalla": "(etiquetas parafraseadas) 6:15 vestir a los niños / 6:45 despertar la casa y dar de comer",
   "audio": "canción",
   "transicion_entrada": "corte"
  },
  {
   "n": 17,
   "inicio": 11.833,
   "fin": 12.2,
   "dur": 0.367,
   "imagen": "6:15 vestir a los niños y bajar; 6:45 despertar la casa y dar de comer",
   "cámara": "handheld, seguimiento de espalda",
   "texto_en_pantalla": "(etiquetas parafraseadas) 6:15 vestir a los niños / 6:45 despertar la casa y dar de comer",
   "audio": "canción",
   "transicion_entrada": "corte"
  },
  {
   "n": 18,
   "inicio": 12.2,
   "fin": 12.733,
   "dur": 0.533,
   "imagen": "6:15 vestir a los niños y bajar; 6:45 despertar la casa y dar de comer",
   "cámara": "handheld, seguimiento de espalda",
   "texto_en_pantalla": "(etiquetas parafraseadas) 6:15 vestir a los niños / 6:45 despertar la casa y dar de comer",
   "audio": "canción",
   "transicion_entrada": "corte"
  },
  {
   "n": 19,
   "inicio": 12.733,
   "fin": 13.267,
   "dur": 0.534,
   "imagen": "6:15 vestir a los niños y bajar; 6:45 despertar la casa y dar de comer",
   "cámara": "handheld, seguimiento de espalda",
   "texto_en_pantalla": "(etiquetas parafraseadas) 6:15 vestir a los niños / 6:45 despertar la casa y dar de comer",
   "audio": "canción",
   "transicion_entrada": "corte"
  },
  {
   "n": 20,
   "inicio": 13.267,
   "fin": 14.033,
   "dur": 0.766,
   "imagen": "6:15 vestir a los niños y bajar; 6:45 despertar la casa y dar de comer",
   "cámara": "handheld, seguimiento de espalda",
   "texto_en_pantalla": "(etiquetas parafraseadas) 6:15 vestir a los niños / 6:45 despertar la casa y dar de comer",
   "audio": "canción",
   "transicion_entrada": "corte"
  },
  {
   "n": 21,
   "inicio": 14.033,
   "fin": 14.8,
   "dur": 0.767,
   "imagen": "8:00 tenis, coche, parque con los niños, café",
   "cámara": "handheld",
   "texto_en_pantalla": "(parafraseado) 8:00 cansarlos en el parque",
   "audio": "canción",
   "transicion_entrada": "corte"
  },
  {
   "n": 22,
   "inicio": 14.8,
   "fin": 15.4,
   "dur": 0.6,
   "imagen": "8:00 tenis, coche, parque con los niños, café",
   "cámara": "handheld",
   "texto_en_pantalla": "(parafraseado) 8:00 cansarlos en el parque",
   "audio": "canción",
   "transicion_entrada": "corte"
  },
  {
   "n": 23,
   "inicio": 15.4,
   "fin": 16.067,
   "dur": 0.667,
   "imagen": "8:00 tenis, coche, parque con los niños, café",
   "cámara": "handheld",
   "texto_en_pantalla": "(parafraseado) 8:00 cansarlos en el parque",
   "audio": "canción",
   "transicion_entrada": "corte"
  },
  {
   "n": 24,
   "inicio": 16.067,
   "fin": 16.867,
   "dur": 0.8,
   "imagen": "8:00 tenis, coche, parque con los niños, café",
   "cámara": "handheld",
   "texto_en_pantalla": "(parafraseado) 8:00 cansarlos en el parque",
   "audio": "canción",
   "transicion_entrada": "corte"
  },
  {
   "n": 25,
   "inicio": 16.867,
   "fin": 17.633,
   "dur": 0.766,
   "imagen": "8:00 tenis, coche, parque con los niños, café",
   "cámara": "handheld",
   "texto_en_pantalla": "(parafraseado) 8:00 cansarlos en el parque",
   "audio": "canción",
   "transicion_entrada": "corte"
  },
  {
   "n": 26,
   "inicio": 17.633,
   "fin": 18.1,
   "dur": 0.467,
   "imagen": "12:00 siesta de los niños y entrenamiento en casa (reformer, costal); 12:45 respiro junto a la alberca",
   "cámara": "tripie gran angular",
   "texto_en_pantalla": "(parafraseado) 12:00 siesta y entrenamiento en casa / 12:45 un respiro",
   "audio": "canción",
   "transicion_entrada": "corte"
  },
  {
   "n": 27,
   "inicio": 18.1,
   "fin": 18.6,
   "dur": 0.5,
   "imagen": "12:00 siesta de los niños y entrenamiento en casa (reformer, costal); 12:45 respiro junto a la alberca",
   "cámara": "tripie gran angular",
   "texto_en_pantalla": "(parafraseado) 12:00 siesta y entrenamiento en casa / 12:45 un respiro",
   "audio": "canción",
   "transicion_entrada": "corte"
  },
  {
   "n": 28,
   "inicio": 18.6,
   "fin": 19.6,
   "dur": 1.0,
   "imagen": "12:00 siesta de los niños y entrenamiento en casa (reformer, costal); 12:45 respiro junto a la alberca",
   "cámara": "tripie gran angular",
   "texto_en_pantalla": "(parafraseado) 12:00 siesta y entrenamiento en casa / 12:45 un respiro",
   "audio": "canción",
   "transicion_entrada": "corte"
  },
  {
   "n": 29,
   "inicio": 19.6,
   "fin": 20.4,
   "dur": 0.8,
   "imagen": "12:00 siesta de los niños y entrenamiento en casa (reformer, costal); 12:45 respiro junto a la alberca",
   "cámara": "tripie gran angular",
   "texto_en_pantalla": "(parafraseado) 12:00 siesta y entrenamiento en casa / 12:45 un respiro",
   "audio": "canción",
   "transicion_entrada": "corte"
  },
  {
   "n": 30,
   "inicio": 20.4,
   "fin": 21.033,
   "dur": 0.633,
   "imagen": "12:00 siesta de los niños y entrenamiento en casa (reformer, costal); 12:45 respiro junto a la alberca",
   "cámara": "tripie gran angular",
   "texto_en_pantalla": "(parafraseado) 12:00 siesta y entrenamiento en casa / 12:45 un respiro",
   "audio": "canción",
   "transicion_entrada": "corte"
  },
  {
   "n": 31,
   "inicio": 21.033,
   "fin": 21.7,
   "dur": 0.667,
   "imagen": "12:00 siesta de los niños y entrenamiento en casa (reformer, costal); 12:45 respiro junto a la alberca",
   "cámara": "tripie gran angular",
   "texto_en_pantalla": "(parafraseado) 12:00 siesta y entrenamiento en casa / 12:45 un respiro",
   "audio": "canción",
   "transicion_entrada": "corte"
  },
  {
   "n": 32,
   "inicio": 21.7,
   "fin": 22.567,
   "dur": 0.867,
   "imagen": "12:00 siesta de los niños y entrenamiento en casa (reformer, costal); 12:45 respiro junto a la alberca",
   "cámara": "tripie gran angular",
   "texto_en_pantalla": "(parafraseado) 12:00 siesta y entrenamiento en casa / 12:45 un respiro",
   "audio": "canción",
   "transicion_entrada": "corte"
  },
  {
   "n": 33,
   "inicio": 22.567,
   "fin": 23.233,
   "dur": 0.666,
   "imagen": "12:00 siesta de los niños y entrenamiento en casa (reformer, costal); 12:45 respiro junto a la alberca",
   "cámara": "tripie gran angular",
   "texto_en_pantalla": "(parafraseado) 12:00 siesta y entrenamiento en casa / 12:45 un respiro",
   "audio": "canción",
   "transicion_entrada": "corte"
  },
  {
   "n": 34,
   "inicio": 23.233,
   "fin": 23.967,
   "dur": 0.734,
   "imagen": "12:00 siesta de los niños y entrenamiento en casa (reformer, costal); 12:45 respiro junto a la alberca",
   "cámara": "tripie gran angular",
   "texto_en_pantalla": "(parafraseado) 12:00 siesta y entrenamiento en casa / 12:45 un respiro",
   "audio": "canción",
   "transicion_entrada": "corte"
  },
  {
   "n": 35,
   "inicio": 23.967,
   "fin": 25.067,
   "dur": 1.1,
   "imagen": "12:00 siesta de los niños y entrenamiento en casa (reformer, costal); 12:45 respiro junto a la alberca",
   "cámara": "tripie gran angular",
   "texto_en_pantalla": "(parafraseado) 12:00 siesta y entrenamiento en casa / 12:45 un respiro",
   "audio": "canción",
   "transicion_entrada": "corte"
  },
  {
   "n": 36,
   "inicio": 25.067,
   "fin": 25.6,
   "dur": 0.533,
   "imagen": "1:00-2:30 ropa, correos, comida; 3:30 super con los niños",
   "cámara": "handheld y tripie",
   "texto_en_pantalla": "(parafraseado) 13:00-14:30 lista: ropa, correos, comida / 15:30 super",
   "audio": "canción",
   "transicion_entrada": "corte"
  },
  {
   "n": 37,
   "inicio": 25.6,
   "fin": 26.6,
   "dur": 1.0,
   "imagen": "1:00-2:30 ropa, correos, comida; 3:30 super con los niños",
   "cámara": "handheld y tripie",
   "texto_en_pantalla": "(parafraseado) 13:00-14:30 lista: ropa, correos, comida / 15:30 super",
   "audio": "canción",
   "transicion_entrada": "corte"
  },
  {
   "n": 38,
   "inicio": 26.6,
   "fin": 27.033,
   "dur": 0.433,
   "imagen": "1:00-2:30 ropa, correos, comida; 3:30 super con los niños",
   "cámara": "handheld y tripie",
   "texto_en_pantalla": "(parafraseado) 13:00-14:30 lista: ropa, correos, comida / 15:30 super",
   "audio": "canción",
   "transicion_entrada": "corte"
  },
  {
   "n": 39,
   "inicio": 27.033,
   "fin": 27.6,
   "dur": 0.567,
   "imagen": "1:00-2:30 ropa, correos, comida; 3:30 super con los niños",
   "cámara": "handheld y tripie",
   "texto_en_pantalla": "(parafraseado) 13:00-14:30 lista: ropa, correos, comida / 15:30 super",
   "audio": "canción",
   "transicion_entrada": "corte"
  },
  {
   "n": 40,
   "inicio": 27.6,
   "fin": 28.133,
   "dur": 0.533,
   "imagen": "1:00-2:30 ropa, correos, comida; 3:30 super con los niños",
   "cámara": "handheld y tripie",
   "texto_en_pantalla": "(parafraseado) 13:00-14:30 lista: ropa, correos, comida / 15:30 super",
   "audio": "canción",
   "transicion_entrada": "corte"
  },
  {
   "n": 41,
   "inicio": 28.133,
   "fin": 28.733,
   "dur": 0.6,
   "imagen": "1:00-2:30 ropa, correos, comida; 3:30 super con los niños",
   "cámara": "handheld y tripie",
   "texto_en_pantalla": "(parafraseado) 13:00-14:30 lista: ropa, correos, comida / 15:30 super",
   "audio": "canción",
   "transicion_entrada": "corte"
  },
  {
   "n": 42,
   "inicio": 28.733,
   "fin": 29.3,
   "dur": 0.567,
   "imagen": "1:00-2:30 ropa, correos, comida; 3:30 super con los niños",
   "cámara": "handheld y tripie",
   "texto_en_pantalla": "(parafraseado) 13:00-14:30 lista: ropa, correos, comida / 15:30 super",
   "audio": "canción",
   "transicion_entrada": "corte"
  },
  {
   "n": 43,
   "inicio": 29.3,
   "fin": 29.933,
   "dur": 0.633,
   "imagen": "1:00-2:30 ropa, correos, comida; 3:30 super con los niños",
   "cámara": "handheld y tripie",
   "texto_en_pantalla": "(parafraseado) 13:00-14:30 lista: ropa, correos, comida / 15:30 super",
   "audio": "canción",
   "transicion_entrada": "corte"
  },
  {
   "n": 44,
   "inicio": 29.933,
   "fin": 30.567,
   "dur": 0.634,
   "imagen": "1:00-2:30 ropa, correos, comida; 3:30 super con los niños",
   "cámara": "handheld y tripie",
   "texto_en_pantalla": "(parafraseado) 13:00-14:30 lista: ropa, correos, comida / 15:30 super",
   "audio": "canción",
   "transicion_entrada": "corte"
  },
  {
   "n": 45,
   "inicio": 30.567,
   "fin": 31.333,
   "dur": 0.766,
   "imagen": "1:00-2:30 ropa, correos, comida; 3:30 super con los niños",
   "cámara": "handheld y tripie",
   "texto_en_pantalla": "(parafraseado) 13:00-14:30 lista: ropa, correos, comida / 15:30 super",
   "audio": "canción",
   "transicion_entrada": "corte"
  },
  {
   "n": 46,
   "inicio": 31.333,
   "fin": 32.433,
   "dur": 1.1,
   "imagen": "1:00-2:30 ropa, correos, comida; 3:30 super con los niños",
   "cámara": "handheld y tripie",
   "texto_en_pantalla": "(parafraseado) 13:00-14:30 lista: ropa, correos, comida / 15:30 super",
   "audio": "canción",
   "transicion_entrada": "corte"
  },
  {
   "n": 47,
   "inicio": 32.433,
   "fin": 33.133,
   "dur": 0.7,
   "imagen": "1:00-2:30 ropa, correos, comida; 3:30 super con los niños",
   "cámara": "handheld y tripie",
   "texto_en_pantalla": "(parafraseado) 13:00-14:30 lista: ropa, correos, comida / 15:30 super",
   "audio": "canción",
   "transicion_entrada": "corte"
  },
  {
   "n": 48,
   "inicio": 33.133,
   "fin": 33.933,
   "dur": 0.8,
   "imagen": "1:00-2:30 ropa, correos, comida; 3:30 super con los niños",
   "cámara": "handheld y tripie",
   "texto_en_pantalla": "(parafraseado) 13:00-14:30 lista: ropa, correos, comida / 15:30 super",
   "audio": "canción",
   "transicion_entrada": "corte"
  },
  {
   "n": 49,
   "inicio": 33.933,
   "fin": 34.667,
   "dur": 0.734,
   "imagen": "1:00-2:30 ropa, correos, comida; 3:30 super con los niños",
   "cámara": "handheld y tripie",
   "texto_en_pantalla": "(parafraseado) 13:00-14:30 lista: ropa, correos, comida / 15:30 super",
   "audio": "canción",
   "transicion_entrada": "corte"
  },
  {
   "n": 50,
   "inicio": 34.667,
   "fin": 35.467,
   "dur": 0.8,
   "imagen": "4:30 cena; 6:15 baño; 7:00 niños a dormir / tiempo para mi (pies frente a chimenea y TV)",
   "cámara": "handheld",
   "texto_en_pantalla": "(parafraseado) 16:30 cena / 18:15 baño / 19:00 a dormir y tiempo para mi",
   "audio": "canción hasta el final",
   "transicion_entrada": "corte"
  },
  {
   "n": 51,
   "inicio": 35.467,
   "fin": 36.333,
   "dur": 0.866,
   "imagen": "4:30 cena; 6:15 baño; 7:00 niños a dormir / tiempo para mi (pies frente a chimenea y TV)",
   "cámara": "handheld",
   "texto_en_pantalla": "(parafraseado) 16:30 cena / 18:15 baño / 19:00 a dormir y tiempo para mi",
   "audio": "canción hasta el final",
   "transicion_entrada": "corte"
  },
  {
   "n": 52,
   "inicio": 36.333,
   "fin": 37.567,
   "dur": 1.234,
   "imagen": "4:30 cena; 6:15 baño; 7:00 niños a dormir / tiempo para mi (pies frente a chimenea y TV)",
   "cámara": "handheld",
   "texto_en_pantalla": "(parafraseado) 16:30 cena / 18:15 baño / 19:00 a dormir y tiempo para mi",
   "audio": "canción hasta el final",
   "transicion_entrada": "corte"
  },
  {
   "n": 53,
   "inicio": 37.567,
   "fin": 38.567,
   "dur": 1.0,
   "imagen": "4:30 cena; 6:15 baño; 7:00 niños a dormir / tiempo para mi (pies frente a chimenea y TV)",
   "cámara": "handheld",
   "texto_en_pantalla": "(parafraseado) 16:30 cena / 18:15 baño / 19:00 a dormir y tiempo para mi",
   "audio": "canción hasta el final",
   "transicion_entrada": "corte"
  },
  {
   "n": 54,
   "inicio": 38.567,
   "fin": 39.638,
   "dur": 1.071,
   "imagen": "4:30 cena; 6:15 baño; 7:00 niños a dormir / tiempo para mi (pies frente a chimenea y TV)",
   "cámara": "handheld",
   "texto_en_pantalla": "(parafraseado) 16:30 cena / 18:15 baño / 19:00 a dormir y tiempo para mi",
   "audio": "canción hasta el final",
   "transicion_entrada": "corte"
  }
 ]
}
```
