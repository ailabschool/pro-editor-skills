# F4-ritual-cosmico · DPj1AiXEVqt
- Enlace: https://www.instagram.com/reel/DPj1AiXEVqt/
- Nota del encargo: perfil humano en nebulosa; base para figura fija hecha de palabras tipo ASCII
- Duración: None s · Vistas: None · Likes: 77113

## Diagnóstico


- **Duración y formato:** 20.4 s, 1080×1920, 24 fps, **banda horizontal** 16:9 (y 655–1262) sobre fondo #161015. **3 planos** (cortes en 8.0 y 13.67 s), media 6.8 s. LUFS −14.0. 77 k likes.
- **Gancho 0–3 s:** figura diminuta frente a un cielo estrellado + frase que contradice una idea común (no estamos «en» el universo…). Abre una pregunta.
- **Desarrollo:** push-in hasta el rostro; la frase 2 afirma. Hueco de 0.75 s sin texto. **Remate (7.75 s):** frase 3 en otro color justo cuando el pecho se enciende en dorado. **Cierre:** pull-out con la galaxia girando y 3 s sin texto.
- **Texto:** serif semibold (tipo Crimson/Cormorant) ~3.2 % de alto, centrada en el bloque negro de arriba; lavanda #B4AEFF → crema #FCF5A5 en el remate; entra y sale con corte seco.
- **Imagen:** animación 3D generada por IA (estilo de estudio de animación), violeta-azul con acento dorado; glow aditivo, partículas, constelaciones; movimientos de cámara lentos.
- **Sonido:** música ambiental cinemática (pad + piano), sin voz, nivel estable; ningún golpe sincronizado.
- **Por qué funciona:** asombro + consuelo («no eres pequeño»); se manda a quien está pasando un mal momento o le gusta lo espiritual. El cambio de color marca el clímax sin palabras extra.
- **Copiable:** banda horizontal con texto arriba, frase en 3 golpes con hueco, color del texto que cambia con la luz, arco pequeño→luz→universo, cola sin texto.
- **No copiable:** la cita de autor de terceros, la imagen 3D concreta (y su parecido con estudios de animación). **Adaptación pedida:** figura fija al centro hecha de palabras (ASCII) con brillo cósmico — ver skill `reel-ritual-comunidad`.

## Técnicas

```json
{
 "video": "DPj1AiXEVqt",
 "familia": "F4",
 "techniques": [
  {
   "nombre": "banda horizontal con texto arriba",
   "categoria": "imagen",
   "t_inicio": 0,
   "t_fin": 20.4,
   "descripcion": "Clip 16:9 centrado (31.6 % de la altura) sobre fondo casi negro; el texto vive en el bloque negro superior, nunca sobre la imagen.",
   "como_replicar": "Fondo #161015; banda 1080×607 con borde superior en y=655; texto centrado en y≈0.24–0.30·H.",
   "copiable": true
  },
  {
   "nombre": "frase en tres golpes con corte seco",
   "categoria": "texto",
   "t_inicio": 0,
   "t_fin": 17.2,
   "descripcion": "La frase se parte en 3 tarjetas que aparecen y desaparecen sin animación; entre la 2 y la 3 hay 0.75 s de vacío que crea expectativa.",
   "como_replicar": "Serif semibold (Crimson Text/Cormorant SemiBold) 3.2 % de la altura, 1–2 líneas de ≤ 30 caracteres; 3–4 s por tarjeta; corte seco; hueco de 0.5–0.8 s antes de la frase que remata.",
   "copiable": true
  },
  {
   "nombre": "cambio de color del texto con el giro",
   "categoria": "color",
   "t_inicio": 0,
   "t_fin": 17.2,
   "descripcion": "Las dos primeras frases van en lavanda (#B4AEFF) como el cielo; la frase de remate cambia a crema-amarillo (#FCF5A5) cuando la imagen se vuelve dorada.",
   "como_replicar": "Toma el color dominante de la imagen para las frases de planteamiento y el color del acento (la luz que aparece) para la de remate.",
   "copiable": true
  },
  {
   "nombre": "texto que se adelanta al corte",
   "categoria": "ritmo",
   "t_inicio": 7.75,
   "t_fin": 8.0,
   "descripcion": "La frase de remate entra 0.25 s antes del corte de imagen que la ilustra.",
   "como_replicar": "Entrada de texto 6 cuadros (a 24 fps) antes del corte.",
   "copiable": true
  },
  {
   "nombre": "figura cósmica que se enciende",
   "categoria": "imagen",
   "t_inicio": 0,
   "t_fin": 20.4,
   "descripcion": "Arco visual en 3 planos: humano pequeño bajo las estrellas → la luz nace en el pecho → el cuerpo es una constelación y el universo gira detrás.",
   "como_replicar": "Plano 1 push-in 8 s; plano 2 detalle del encendido 5–6 s; plano 3 pull-out 6–7 s con galaxia. Por código: partículas que convergen y glow aditivo.",
   "copiable": true
  },
  {
   "nombre": "cola sin texto",
   "categoria": "estructura",
   "t_inicio": 17.2,
   "t_fin": 20.4,
   "descripcion": "Los últimos 3 s quedan sin texto para contemplar y que el loop reinicie limpio.",
   "como_replicar": "Deja 2.5–3.5 s finales de imagen sola con la música.",
   "copiable": true
  }
 ]
}
```

## EDL

```json
{
 "video": "DPj1AiXEVqt",
 "duracion_s": 20.42,
 "resolucion": "1080x1920",
 "fps": 24,
 "formato": "banda horizontal",
 "planos": [
  {
   "n": 1,
   "inicio": 0.0,
   "fin": 8.0,
   "imagen": "Banda 16:9 (y 655–1262 px) sobre fondo casi negro: figura femenina 3D estilizada de pie en una pradera bajo cielo estrellado violeta; la cámara se acerca de plano general a primer plano de perfil/rostro mirando arriba; en la piel aparecen puntitos de estrellas.",
   "camara": "push-in continuo y lento + leve tilt",
   "texto_en_pantalla": "0–3.7 s: frase 1 (We are not 'in' the universe…); 4.0–7.0 s: frase 2 (We Are the universe,)",
   "audio": "música ambiental/cinemática suave (pad + piano), sin voz",
   "transicion_entrada": "corte (inicio)",
   "dur": 8.0
  },
  {
   "n": 2,
   "inicio": 8.0,
   "fin": 13.67,
   "imagen": "Primer plano: el pecho de la figura se enciende con luz dorada; filamentos dorados y partículas la rodean y forman constelaciones; aparece un remolino galáctico detrás.",
   "camara": "casi quieta, ligera deriva",
   "texto_en_pantalla": "7.75–17.2 s: frase 3 en crema-amarillo (expressing itself as a human for a little while.)",
   "audio": "la música sigue, ligera subida",
   "transicion_entrada": "corte",
   "dur": 5.67
  },
  {
   "n": 3,
   "inicio": 13.67,
   "fin": 20.42,
   "imagen": "Plano medio más abierto: la figura con constelaciones doradas en el cuerpo al centro, galaxia espiral girando detrás.",
   "camara": "pull-out lento",
   "texto_en_pantalla": "frase 3 hasta 17.2 s; 17.2–20.4 s sin texto",
   "audio": "música, cola",
   "transicion_entrada": "corte",
   "dur": 6.75
  }
 ]
}
```
