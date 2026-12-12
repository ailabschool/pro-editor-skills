# F1-imagen-quieta-frase · DdmKrMEN_b-
- Enlace: https://www.instagram.com/reel/DdmKrMEN_b-/
- Nota del encargo: silueta negra sobre rojo saturado
- Duración: None s · Vistas: None · Likes: 42624

## Diagnóstico


- **Duración** 8.78 s · **formato** 16:9 1920×1080 29.97 fps · **4 planos** (2 tomas × 2 gradaciones) + 6 ventanas de 5–7 cuadros; media por plano 2.2 s.
- **Gancho 0–3 s**: silueta negra pura de espaldas sobre rojo saturado (contraste máximo, lectura inmediata); en 1.93 s cuatro golpes tartamudeados abren ventanas rectangulares que descubren la versión natural.
- **Desarrollo**: primer plano natural (cielo azul) con el agudo de la música apagándose; 0.15 s de silencio y corte al plano general con brazos abiertos (4.07 s, mezcla completa).
- **Remate/cierre**: en 7.0 s otros cuatro golpes con ventanas rojas (cabeza, brazos, banda ancha) y todo el cuadro vuelve a rojo: cierra en espejo. Termina en 8.8 s sobre la imagen más fuerte (loop).
- **Texto**: ninguno.
- **Imagen**: gimbal casi quieto. Versión roja: sujeto (0,0,0), cielo rojo #C8000A–#E0101A con nubes en rojo oscuro, viñeta fuerte, halo claro detrás de la figura. Versión natural: cielo azul claro, sujeto azul muy oscuro. Ventanas: rectángulos duros sin borde ni pluma, 5 cuadros cada una (0.167 s), cada vez en otra posición y tamaño (columna angosta central / banda baja ancha / bloque arriba-derecha; luego cabeza / brazos / banda de ancho completo). Una ventana muestra el **negativo** (silueta blanca sobre azul marino).
- **Sonido** (−14.1 LUFS, pico −3.7 dBFS): música con graves; los cambios de versión llevan 4 golpes tartamudeados a semicorchea (1.91 / 2.07 / 2.23 / 2.39 s y 7.06 / 7.22 / 7.38 / 7.54 s) alineados con las ventanas (el audio adelanta ~25 ms); tras el cambio, barrido de pasa-bajos que apaga el agudo; silencios de 0.15 s en 3.9 s y 4.9 s antes de los cortes.
- **Por qué funciona**: «aura» en 9 s: transformación visual clara, contraste rojo/negro de póster y el golpe de ventanas que se siente como edición profesional. Se comparte entre gente que edita («¿cómo hiciste esto?»), de ahí el tutorial F1 siguiente.
- **Copiable**: look silueta + color sólido, ventanas rectangulares en tartamudeo, negativo de un golpe, receta de audio. **No copiable**: la toma, el modelo, la canción.

## Técnicas

```json
{
 "video": "DdmKrMEN_b-",
 "familia": "F1-imagen-quieta-frase",
 "techniques": [
  {
   "nombre": "silueta negra sobre color sólido",
   "categoria": "color",
   "t_inicio": 0.0,
   "t_fin": 2.436,
   "descripcion": "El sujeto queda negro puro (0,0,0) y el fondo se tiñe de un solo color saturado conservando la textura del cielo.",
   "como_replicar": "Máscara de sujeto → negro. Fondo: luminancia del fondo × color (#D0000A aprox.), con curva que lleva las altas a color pleno y las bajas a rojo oscuro (#3A0003); viñeta −35% en bordes.",
   "copiable": true
  },
  {
   "nombre": "ventanas rectangulares en tartamudeo",
   "categoria": "transicion",
   "t_inicio": 1.935,
   "t_fin": 2.436,
   "descripcion": "Antes de cambiar de versión aparecen 3 rectángulos sucesivos (5 cuadros cada uno, posiciones y tamaños distintos) que dejan ver la versión siguiente; en el cuarto golpe cambia todo el cuadro.",
   "como_replicar": "4 golpes a semicorchea (0.167 s a 90 bpm; 5 cuadros a 30 fps). Rectángulos duros, sin borde ni pluma: columna angosta central, banda baja ancha, bloque arriba-derecha. Uno de ellos puede mostrar el negativo.",
   "copiable": true
  },
  {
   "nombre": "negativo de un golpe",
   "categoria": "imagen",
   "t_inicio": 2.102,
   "t_fin": 2.269,
   "descripcion": "Una de las ventanas muestra la imagen invertida (silueta blanca sobre azul marino): destello de contraste máximo.",
   "como_replicar": "255 − RGB de la versión natural dentro de la ventana, sólo 5 cuadros.",
   "copiable": true
  },
  {
   "nombre": "golpes de audio tartamudeados",
   "categoria": "sonido",
   "t_inicio": 1.91,
   "t_fin": 2.44,
   "descripcion": "La música se corta en 4 fragmentos de ~0.16 s con silencios entre ellos, cada uno alineado con una ventana.",
   "como_replicar": "Repetir un fragmento de 80-120 ms de la música (o un golpe) 4 veces a semicorchea con gate; cada golpe 20-40 ms antes de su cuadro.",
   "copiable": true
  },
  {
   "nombre": "barrido de pasa-bajos y hueco antes del corte",
   "categoria": "sonido",
   "t_inicio": 2.44,
   "t_fin": 4.1,
   "descripcion": "Tras el cambio, el agudo se va apagando (pasa-bajos que baja de 16 kHz a ~1 kHz) y hay 0.15 s de silencio justo antes del corte al plano general, que entra con la mezcla completa.",
   "como_replicar": "Automatizar pasa-bajos 16k→1k en 1.5 s; silencio 120-180 ms; corte con música completa.",
   "copiable": true
  },
  {
   "nombre": "misma toma, dos gradaciones",
   "categoria": "estructura",
   "t_inicio": 0.0,
   "t_fin": 8.78,
   "descripcion": "Toda la pieza alterna entre la versión roja y la natural del mismo clip: rojo → natural (primer plano) y natural → rojo (plano general) cierran en espejo.",
   "como_replicar": "Renderizar la versión estilizada y la natural alineadas cuadro a cuadro y conmutar con máscaras.",
   "copiable": true
  }
 ]
}
```

## EDL

```json
{
 "video": "DdmKrMEN_b-",
 "duracion_s": 8.78,
 "resolucion": "1920x1080",
 "fps": 29.97,
 "formato": "16:9 horizontal",
 "planos": [
  {
   "n": 1,
   "inicio": 0.0,
   "fin": 2.436,
   "dur": 2.436,
   "imagen": "Primer plano de espaldas (cabeza y hombros), silueta negra pura sobre cielo rojo saturado con viñeta oscura",
   "camara": "gimbal casi quieto, leve deriva",
   "texto_en_pantalla": null,
   "audio": "música con graves",
   "transicion_entrada": "ninguna"
  },
  {
   "n": "1a",
   "inicio": 1.935,
   "fin": 2.102,
   "dur": 0.167,
   "imagen": "Ventana: columna vertical angosta al centro (≈18% del ancho, alto completo) con la versión natural desaturada",
   "camara": "igual",
   "texto_en_pantalla": null,
   "audio": "golpe tartamudeado 1",
   "transicion_entrada": "ventana rectangular dura"
  },
  {
   "n": "1b",
   "inicio": 2.102,
   "fin": 2.269,
   "dur": 0.167,
   "imagen": "Ventana: rectángulo ancho abajo al centro (x 15-85%, y 53-100%) con la versión en negativo (silueta blanca, cielo azul marino)",
   "camara": "igual",
   "texto_en_pantalla": null,
   "audio": "golpe 2",
   "transicion_entrada": "ventana dura"
  },
  {
   "n": "1c",
   "inicio": 2.269,
   "fin": 2.436,
   "dur": 0.167,
   "imagen": "Ventana: rectángulo arriba a la derecha (x 32-86%, y 6-61%) con la versión natural (cielo azul)",
   "camara": "igual",
   "texto_en_pantalla": null,
   "audio": "golpe 3",
   "transicion_entrada": "ventana dura"
  },
  {
   "n": 2,
   "inicio": 2.436,
   "fin": 4.071,
   "dur": 1.635,
   "imagen": "Mismo primer plano en su color natural: silueta azul oscuro contra cielo azul claro",
   "camara": "leve deriva",
   "texto_en_pantalla": null,
   "audio": "golpe 4 y luego barrido de pasa-bajos que apaga el agudo; silencio 0.15 s antes del corte",
   "transicion_entrada": "cambio completo de versión"
  },
  {
   "n": 3,
   "inicio": 4.071,
   "fin": 7.574,
   "dur": 3.503,
   "imagen": "Plano general: figura con brazos abiertos al centro, cielo nublado de tarde, versión natural",
   "camara": "quieta",
   "texto_en_pantalla": null,
   "audio": "mezcla completa; hueco de silencio corto ~4.9-5.1 s",
   "transicion_entrada": "corte"
  },
  {
   "n": "3a",
   "inicio": 7.007,
   "fin": 7.241,
   "dur": 0.234,
   "imagen": "Ventana roja sobre cabeza y hombros (x 33-71%, y 42-60%)",
   "camara": "quieta",
   "texto_en_pantalla": null,
   "audio": "golpe tartamudeado 1",
   "transicion_entrada": "ventana dura"
  },
  {
   "n": "3b",
   "inicio": 7.241,
   "fin": 7.407,
   "dur": 0.166,
   "imagen": "Ventana roja oscura a la altura de los brazos (x 14-86%, y 65-89%)",
   "camara": "quieta",
   "texto_en_pantalla": null,
   "audio": "golpe 2",
   "transicion_entrada": "ventana dura"
  },
  {
   "n": "3c",
   "inicio": 7.407,
   "fin": 7.574,
   "dur": 0.167,
   "imagen": "Banda roja de ancho completo (y 42-83%)",
   "camara": "quieta",
   "texto_en_pantalla": null,
   "audio": "golpe 3",
   "transicion_entrada": "ventana dura"
  },
  {
   "n": 4,
   "inicio": 7.574,
   "fin": 8.775,
   "dur": 1.201,
   "imagen": "Plano general completo en rojo: silueta negra, sol/halo rojo detrás, nubes rojas oscuras",
   "camara": "quieta",
   "texto_en_pantalla": null,
   "audio": "golpe 4 y barrido de pasa-bajos hacia el final",
   "transicion_entrada": "cambio completo de versión"
  }
 ]
}
```
