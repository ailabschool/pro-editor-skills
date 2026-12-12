# F8-comercial-ritmo · DVMF1g8iKBq
- Enlace: https://www.instagram.com/reel/DVMF1g8iKBq/
- Nota del encargo: split screen y match cuts de movimiento
- Duración: None s · Vistas: None · Likes: 143426

## Diagnóstico

- 90.3 s, 9:16 1088×1936 con banda 16:9 central dividida en dos mitades; titular del medio arriba; 30 fps. ~46 cortes detectados en la banda (muchos son relevos de una sola mitad), media ~2 s por cambio.
## Gancho 0–3 s
Dos atletas en mitades con la misma pose y ángulo: la pantalla dividida se entiende en el primer cuadro.
## Desarrollo
La regla es la continuidad: una mitad corta mientras la otra sigue (relevo); el gesto de un deporte sale por la costura y lo termina otro deporte del otro lado (voltereta playa → arena, patada → portero). A veces las mitades encajan en una sola imagen.
## Remate / cierre
Celebraciones con relevos más rápidos; negro con eslogan blanco condensado y una letra en rojo; logo.
## Texto
Titular fijo arriba (del medio que lo republica); subtítulos blancos bold ~2.5 % del alto dentro de la banda.
## Imagen
Material de archivo deportivo variado con color natural; el diseño está en el emparejamiento de movimiento.
## Sonido
Voz grave en primera persona plural con pausas; piano y cuerdas que crecen; solo ~17 % de cortes en golpe (siguen al movimiento).
## Por qué funciona
Cada par de clips es un mini truco de magia visual; se comparte como "mira esta edición".
## Copiable / no
Copiable: split de mitades, relevo, match a través de la costura. No: metraje, voz, eslogan, marca.

## Técnicas

```json
{
 "video": "DVMF1g8iKBq",
 "familia": "F8-comercial-ritmo",
 "techniques": [
  {
   "nombre": "split screen de dos mitades",
   "categoria": "imagen",
   "t_inicio": 0.0,
   "t_fin": 85.5,
   "descripcion": "La banda 16:9 se divide en dos mitades verticales con material distinto en cada lado.",
   "como_replicar": "Dos paneles de 50 % del ancho; costura de 0-4 px; cada mitad con su propio clip.",
   "copiable": true
  },
  {
   "nombre": "match de movimiento a través de la costura",
   "categoria": "transicion",
   "t_inicio": 15.0,
   "t_fin": 85.5,
   "descripcion": "La acción de una mitad continúa en la otra (voltereta en la playa → en la arena; patada → portero).",
   "como_replicar": "Elegir pares con la misma dirección y velocidad; el gesto sale por el borde interior de una mitad y entra por el de la otra en el mismo cuadro.",
   "copiable": true
  },
  {
   "nombre": "relevo de mitades",
   "categoria": "ritmo",
   "t_inicio": 5.0,
   "t_fin": 85.5,
   "descripcion": "Solo cambia una mitad por corte; la otra sigue: el ojo nunca pierde la continuidad.",
   "como_replicar": "Alternar el lado que corta; mínimo 0.5 s entre cambios del mismo lado.",
   "copiable": true
  },
  {
   "nombre": "unión en imagen completa",
   "categoria": "transicion",
   "t_inicio": 40.0,
   "t_fin": 60.0,
   "descripcion": "En momentos clave las dos mitades encajan y forman una sola imagen.",
   "como_replicar": "Alinear horizonte y escala de ambos clips; quitar la costura 1 s.",
   "copiable": true
  },
  {
   "nombre": "voz grave sobre piano",
   "categoria": "sonido",
   "t_inicio": 2.4,
   "t_fin": 77.0,
   "descripcion": "Manifiesto en primera persona plural con pausas; la música crece al final.",
   "como_replicar": "Frases de 4-8 palabras, 1-2 s de pausa, piano + cuerdas que suben.",
   "copiable": true
  },
  {
   "nombre": "eslogan con una letra en acento",
   "categoria": "texto",
   "t_inicio": 85.5,
   "t_fin": 89.3,
   "descripcion": "Eslogan blanco condensado y una sola letra en rojo.",
   "como_replicar": "Anton blanco, 1 letra #E01E1E, 5 % del alto.",
   "copiable": true
  }
 ]
}
```

## EDL

```json
{
 "video": "DVMF1g8iKBq",
 "duracion_s": 90.2,
 "resolucion": "1088x1936",
 "fps": 30.0,
 "formato": "banda 16:9 dividida en dos mitades (split screen vertical) con titular arriba, dentro de 9:16",
 "n_planos": 46,
 "dur_media_plano_s": 1.96,
 "metodo": "cortes por diferencia estructural cuadro a cuadro + similitud antes/después (descarta destellos); segmentos descritos a mano desde hojas de contacto",
 "planos": [
  {
   "n": 1,
   "inicio": 0.0,
   "fin": 5.333,
   "dur": 5.333,
   "imagen": "corredora y nadadora en mitades: la izquierda y la derecha comparten pose y ángulo",
   "camara": "media",
   "texto_en_pantalla": "titular fijo arriba + subtítulo blanco bold en la banda",
   "audio": "voz grave sobre piano",
   "transicion_entrada": "inicio"
  },
  {
   "n": 2,
   "inicio": 5.333,
   "fin": 9.533,
   "dur": 4.2,
   "imagen": "fan de beisbol / jugadores; atleta en silla de ruedas ↔ tenista: la acción cruza la línea central",
   "camara": "variada",
   "texto_en_pantalla": "subtítulo",
   "audio": "voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 3,
   "inicio": 9.533,
   "fin": 11.567,
   "dur": 2.034,
   "imagen": "fan de beisbol / jugadores; atleta en silla de ruedas ↔ tenista: la acción cruza la línea central",
   "camara": "variada",
   "texto_en_pantalla": "subtítulo",
   "audio": "voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 4,
   "inicio": 11.567,
   "fin": 14.067,
   "dur": 2.5,
   "imagen": "fan de beisbol / jugadores; atleta en silla de ruedas ↔ tenista: la acción cruza la línea central",
   "camara": "variada",
   "texto_en_pantalla": "subtítulo",
   "audio": "voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 5,
   "inicio": 14.067,
   "fin": 15.667,
   "dur": 1.6,
   "imagen": "salida de natación → velocistas; gimnasta en playa continúa la voltereta en la arena olímpica (match de movimiento a través de la costura)",
   "camara": "variada",
   "texto_en_pantalla": "subtítulo",
   "audio": "voz + golpe",
   "transicion_entrada": "destello/flash"
  },
  {
   "n": 6,
   "inicio": 15.667,
   "fin": 15.8,
   "dur": 0.133,
   "imagen": "salida de natación → velocistas; gimnasta en playa continúa la voltereta en la arena olímpica (match de movimiento a través de la costura)",
   "camara": "variada",
   "texto_en_pantalla": "subtítulo",
   "audio": "voz + golpe",
   "transicion_entrada": "corte"
  },
  {
   "n": 7,
   "inicio": 15.8,
   "fin": 19.633,
   "dur": 3.833,
   "imagen": "salida de natación → velocistas; gimnasta en playa continúa la voltereta en la arena olímpica (match de movimiento a través de la costura)",
   "camara": "variada",
   "texto_en_pantalla": "subtítulo",
   "audio": "voz + golpe",
   "transicion_entrada": "corte"
  },
  {
   "n": 8,
   "inicio": 19.633,
   "fin": 20.967,
   "dur": 1.334,
   "imagen": "salida de natación → velocistas; gimnasta en playa continúa la voltereta en la arena olímpica (match de movimiento a través de la costura)",
   "camara": "variada",
   "texto_en_pantalla": "subtítulo",
   "audio": "voz + golpe",
   "transicion_entrada": "corte"
  },
  {
   "n": 9,
   "inicio": 20.967,
   "fin": 22.7,
   "dur": 1.733,
   "imagen": "tenis ↔ futbol: patada en una mitad y portero lanzándose en la otra; básquet ↔ alberca",
   "camara": "variada",
   "texto_en_pantalla": "subtítulo",
   "audio": "voz, música crece",
   "transicion_entrada": "corte"
  },
  {
   "n": 10,
   "inicio": 22.7,
   "fin": 25.1,
   "dur": 2.4,
   "imagen": "tenis ↔ futbol: patada en una mitad y portero lanzándose en la otra; básquet ↔ alberca",
   "camara": "variada",
   "texto_en_pantalla": "subtítulo",
   "audio": "voz, música crece",
   "transicion_entrada": "destello/flash"
  },
  {
   "n": 11,
   "inicio": 25.1,
   "fin": 26.9,
   "dur": 1.8,
   "imagen": "tenis ↔ futbol: patada en una mitad y portero lanzándose en la otra; básquet ↔ alberca",
   "camara": "variada",
   "texto_en_pantalla": "subtítulo",
   "audio": "voz, música crece",
   "transicion_entrada": "corte"
  },
  {
   "n": 12,
   "inicio": 26.9,
   "fin": 28.233,
   "dur": 1.333,
   "imagen": "tenis ↔ futbol: patada en una mitad y portero lanzándose en la otra; básquet ↔ alberca",
   "camara": "variada",
   "texto_en_pantalla": "subtítulo",
   "audio": "voz, música crece",
   "transicion_entrada": "corte"
  },
  {
   "n": 13,
   "inicio": 28.233,
   "fin": 32.5,
   "dur": 4.267,
   "imagen": "surf ↔ skate ↔ BMX ↔ caballo: misma curva de movimiento en las dos mitades",
   "camara": "variada",
   "texto_en_pantalla": "subtítulo",
   "audio": "voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 14,
   "inicio": 32.5,
   "fin": 34.8,
   "dur": 2.3,
   "imagen": "surf ↔ skate ↔ BMX ↔ caballo: misma curva de movimiento en las dos mitades",
   "camara": "variada",
   "texto_en_pantalla": "subtítulo",
   "audio": "voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 15,
   "inicio": 34.8,
   "fin": 38.033,
   "dur": 3.233,
   "imagen": "surf ↔ skate ↔ BMX ↔ caballo: misma curva de movimiento en las dos mitades",
   "camara": "variada",
   "texto_en_pantalla": "subtítulo",
   "audio": "voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 16,
   "inicio": 38.033,
   "fin": 40.7,
   "dur": 2.667,
   "imagen": "surf ↔ skate ↔ BMX ↔ caballo: misma curva de movimiento en las dos mitades",
   "camara": "variada",
   "texto_en_pantalla": "subtítulo",
   "audio": "voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 17,
   "inicio": 40.7,
   "fin": 42.367,
   "dur": 1.667,
   "imagen": "atletas con cubrebocas, estadios vacíos, protestas: las mitades se unen en una sola imagen",
   "camara": "variada",
   "texto_en_pantalla": "subtítulo",
   "audio": "voz pausada",
   "transicion_entrada": "corte"
  },
  {
   "n": 18,
   "inicio": 42.367,
   "fin": 44.567,
   "dur": 2.2,
   "imagen": "atletas con cubrebocas, estadios vacíos, protestas: las mitades se unen en una sola imagen",
   "camara": "variada",
   "texto_en_pantalla": "subtítulo",
   "audio": "voz pausada",
   "transicion_entrada": "corte"
  },
  {
   "n": 19,
   "inicio": 44.567,
   "fin": 47.033,
   "dur": 2.466,
   "imagen": "atletas con cubrebocas, estadios vacíos, protestas: las mitades se unen en una sola imagen",
   "camara": "variada",
   "texto_en_pantalla": "subtítulo",
   "audio": "voz pausada",
   "transicion_entrada": "corte"
  },
  {
   "n": 20,
   "inicio": 47.033,
   "fin": 49.667,
   "dur": 2.634,
   "imagen": "atletas con cubrebocas, estadios vacíos, protestas: las mitades se unen en una sola imagen",
   "camara": "variada",
   "texto_en_pantalla": "subtítulo",
   "audio": "voz pausada",
   "transicion_entrada": "corte"
  },
  {
   "n": 21,
   "inicio": 49.667,
   "fin": 52.5,
   "dur": 2.833,
   "imagen": "atletas con cubrebocas, estadios vacíos, protestas: las mitades se unen en una sola imagen",
   "camara": "variada",
   "texto_en_pantalla": "subtítulo",
   "audio": "voz pausada",
   "transicion_entrada": "corte"
  },
  {
   "n": 22,
   "inicio": 52.5,
   "fin": 55.333,
   "dur": 2.833,
   "imagen": "atletas con cubrebocas, estadios vacíos, protestas: las mitades se unen en una sola imagen",
   "camara": "variada",
   "texto_en_pantalla": "subtítulo",
   "audio": "voz pausada",
   "transicion_entrada": "corte"
  },
  {
   "n": 23,
   "inicio": 55.333,
   "fin": 58.7,
   "dur": 3.367,
   "imagen": "montaje rápido de celebraciones; cada mitad cambia por turnos (relevo)",
   "camara": "variada",
   "texto_en_pantalla": "subtítulo",
   "audio": "clímax, cortes más cortos",
   "transicion_entrada": "corte"
  },
  {
   "n": 24,
   "inicio": 58.7,
   "fin": 60.033,
   "dur": 1.333,
   "imagen": "montaje rápido de celebraciones; cada mitad cambia por turnos (relevo)",
   "camara": "variada",
   "texto_en_pantalla": "subtítulo",
   "audio": "clímax, cortes más cortos",
   "transicion_entrada": "corte"
  },
  {
   "n": 25,
   "inicio": 60.033,
   "fin": 62.033,
   "dur": 2.0,
   "imagen": "montaje rápido de celebraciones; cada mitad cambia por turnos (relevo)",
   "camara": "variada",
   "texto_en_pantalla": "subtítulo",
   "audio": "clímax, cortes más cortos",
   "transicion_entrada": "destello/flash"
  },
  {
   "n": 26,
   "inicio": 62.033,
   "fin": 64.3,
   "dur": 2.267,
   "imagen": "montaje rápido de celebraciones; cada mitad cambia por turnos (relevo)",
   "camara": "variada",
   "texto_en_pantalla": "subtítulo",
   "audio": "clímax, cortes más cortos",
   "transicion_entrada": "corte"
  },
  {
   "n": 27,
   "inicio": 64.3,
   "fin": 65.533,
   "dur": 1.233,
   "imagen": "montaje rápido de celebraciones; cada mitad cambia por turnos (relevo)",
   "camara": "variada",
   "texto_en_pantalla": "subtítulo",
   "audio": "clímax, cortes más cortos",
   "transicion_entrada": "corte"
  },
  {
   "n": 28,
   "inicio": 65.533,
   "fin": 66.967,
   "dur": 1.434,
   "imagen": "montaje rápido de celebraciones; cada mitad cambia por turnos (relevo)",
   "camara": "variada",
   "texto_en_pantalla": "subtítulo",
   "audio": "clímax, cortes más cortos",
   "transicion_entrada": "corte"
  },
  {
   "n": 29,
   "inicio": 66.967,
   "fin": 68.6,
   "dur": 1.633,
   "imagen": "montaje rápido de celebraciones; cada mitad cambia por turnos (relevo)",
   "camara": "variada",
   "texto_en_pantalla": "subtítulo",
   "audio": "clímax, cortes más cortos",
   "transicion_entrada": "corte"
  },
  {
   "n": 30,
   "inicio": 68.6,
   "fin": 68.667,
   "dur": 0.067,
   "imagen": "montaje rápido de celebraciones; cada mitad cambia por turnos (relevo)",
   "camara": "variada",
   "texto_en_pantalla": "subtítulo",
   "audio": "clímax, cortes más cortos",
   "transicion_entrada": "corte"
  },
  {
   "n": 31,
   "inicio": 68.667,
   "fin": 68.967,
   "dur": 0.3,
   "imagen": "montaje rápido de celebraciones; cada mitad cambia por turnos (relevo)",
   "camara": "variada",
   "texto_en_pantalla": "subtítulo",
   "audio": "clímax, cortes más cortos",
   "transicion_entrada": "corte"
  },
  {
   "n": 32,
   "inicio": 68.967,
   "fin": 69.067,
   "dur": 0.1,
   "imagen": "montaje rápido de celebraciones; cada mitad cambia por turnos (relevo)",
   "camara": "variada",
   "texto_en_pantalla": "subtítulo",
   "audio": "clímax, cortes más cortos",
   "transicion_entrada": "corte"
  },
  {
   "n": 33,
   "inicio": 69.067,
   "fin": 72.333,
   "dur": 3.266,
   "imagen": "montaje rápido de celebraciones; cada mitad cambia por turnos (relevo)",
   "camara": "variada",
   "texto_en_pantalla": "subtítulo",
   "audio": "clímax, cortes más cortos",
   "transicion_entrada": "corte"
  },
  {
   "n": 34,
   "inicio": 72.333,
   "fin": 73.8,
   "dur": 1.467,
   "imagen": "montaje rápido de celebraciones; cada mitad cambia por turnos (relevo)",
   "camara": "variada",
   "texto_en_pantalla": "subtítulo",
   "audio": "clímax, cortes más cortos",
   "transicion_entrada": "corte"
  },
  {
   "n": 35,
   "inicio": 73.8,
   "fin": 73.933,
   "dur": 0.133,
   "imagen": "montaje rápido de celebraciones; cada mitad cambia por turnos (relevo)",
   "camara": "variada",
   "texto_en_pantalla": "subtítulo",
   "audio": "clímax, cortes más cortos",
   "transicion_entrada": "corte"
  },
  {
   "n": 36,
   "inicio": 73.933,
   "fin": 74.633,
   "dur": 0.7,
   "imagen": "montaje rápido de celebraciones; cada mitad cambia por turnos (relevo)",
   "camara": "variada",
   "texto_en_pantalla": "subtítulo",
   "audio": "clímax, cortes más cortos",
   "transicion_entrada": "corte"
  },
  {
   "n": 37,
   "inicio": 74.633,
   "fin": 76.133,
   "dur": 1.5,
   "imagen": "montaje rápido de celebraciones; cada mitad cambia por turnos (relevo)",
   "camara": "variada",
   "texto_en_pantalla": "subtítulo",
   "audio": "clímax, cortes más cortos",
   "transicion_entrada": "corte"
  },
  {
   "n": 38,
   "inicio": 76.133,
   "fin": 77.867,
   "dur": 1.734,
   "imagen": "montaje rápido de celebraciones; cada mitad cambia por turnos (relevo)",
   "camara": "variada",
   "texto_en_pantalla": "subtítulo",
   "audio": "clímax, cortes más cortos",
   "transicion_entrada": "corte"
  },
  {
   "n": 39,
   "inicio": 77.867,
   "fin": 79.033,
   "dur": 1.166,
   "imagen": "montaje rápido de celebraciones; cada mitad cambia por turnos (relevo)",
   "camara": "variada",
   "texto_en_pantalla": "subtítulo",
   "audio": "clímax, cortes más cortos",
   "transicion_entrada": "corte"
  },
  {
   "n": 40,
   "inicio": 79.033,
   "fin": 79.533,
   "dur": 0.5,
   "imagen": "montaje rápido de celebraciones; cada mitad cambia por turnos (relevo)",
   "camara": "variada",
   "texto_en_pantalla": "subtítulo",
   "audio": "clímax, cortes más cortos",
   "transicion_entrada": "corte"
  },
  {
   "n": 41,
   "inicio": 79.533,
   "fin": 80.267,
   "dur": 0.734,
   "imagen": "montaje rápido de celebraciones; cada mitad cambia por turnos (relevo)",
   "camara": "variada",
   "texto_en_pantalla": "subtítulo",
   "audio": "clímax, cortes más cortos",
   "transicion_entrada": "corte"
  },
  {
   "n": 42,
   "inicio": 80.267,
   "fin": 81.467,
   "dur": 1.2,
   "imagen": "montaje rápido de celebraciones; cada mitad cambia por turnos (relevo)",
   "camara": "variada",
   "texto_en_pantalla": "subtítulo",
   "audio": "clímax, cortes más cortos",
   "transicion_entrada": "corte"
  },
  {
   "n": 43,
   "inicio": 81.467,
   "fin": 81.733,
   "dur": 0.266,
   "imagen": "montaje rápido de celebraciones; cada mitad cambia por turnos (relevo)",
   "camara": "variada",
   "texto_en_pantalla": "subtítulo",
   "audio": "clímax, cortes más cortos",
   "transicion_entrada": "corte"
  },
  {
   "n": 44,
   "inicio": 81.733,
   "fin": 83.867,
   "dur": 2.134,
   "imagen": "montaje rápido de celebraciones; cada mitad cambia por turnos (relevo)",
   "camara": "variada",
   "texto_en_pantalla": "subtítulo",
   "audio": "clímax, cortes más cortos",
   "transicion_entrada": "corte"
  },
  {
   "n": 45,
   "inicio": 83.867,
   "fin": 85.5,
   "dur": 1.633,
   "imagen": "montaje rápido de celebraciones; cada mitad cambia por turnos (relevo)",
   "camara": "variada",
   "texto_en_pantalla": "subtítulo",
   "audio": "clímax, cortes más cortos",
   "transicion_entrada": "destello/flash"
  },
  {
   "n": 46,
   "inicio": 85.5,
   "fin": 90.2,
   "dur": 4.7,
   "imagen": "negro: eslogan blanco condensado con una letra en rojo, luego logo",
   "camara": "gráfico",
   "texto_en_pantalla": "YOU CAN'T STOP SPORT.",
   "audio": "cola",
   "transicion_entrada": "corte"
  }
 ]
}
```
