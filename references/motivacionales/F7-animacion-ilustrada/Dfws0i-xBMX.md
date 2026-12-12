# F7-animacion-ilustrada · Dfws0i-xBMX
- Enlace: https://www.instagram.com/reel/Dfws0i-xBMX/
- Nota del encargo: doodle dibujado a mano, chica haciendo pilates
- Duración: None s · Vistas: None · Likes: 3

## Diagnóstico


- **Duración y formato:** 12.1 s, 1080×1920, 30 fps, 9:16 completo. **1 plano** (sin cortes; cortes automáticos = 0). LUFS integrado −14.0.
- **Gancho 0–3 s:** la pierna ya está arriba en el cuadro 0 (acción en curso, sin introducción) + contraste foto real gris / doodle rosa + frase de identidad. Se entiende en <1 s.
- **Desarrollo:** ciclo de ejercicio de piso (elevación de pierna, patadas laterales) con el personaje relajado, ojos cerrados, audífonos. **Remate/cierre:** a los 11.2 s vuelve la pierna arriba = empata con el inicio; el loop es el cierre. Reengancha al repetirse.
- **Texto:** «I'm just a girl...» (frase corta de pantalla), sans negrita blanca, ~2.2 % de la altura, centrada a ~41 % de alto (sobre la ventana, zona sin detalle), fija desde el cuadro 0, sin entrada ni salida. No va sincronizada.
- **Imagen:** cámara quieta. Interior dibujado (contorno negro irregular 4–6 px, rellenos planos con textura de crayón/pincel seco, vetas de madera pintadas). Ventanal con foto real de ciudad bajo lluvia (gris desaturado, gotas). Paleta: rosas #C9578A/#E58FB5, turquesa #6FB5AE, verde oscuro #1F3B33, madera #4A2A1E. Animación a 2–3 cuadros (~12 dibujos/s) con hervor de línea sutil (1–2 px).
- **Sonido:** canción pop con pulso de corcheas a ~128 BPM, sin voz; dinámica estable (RMS −13 a −19 dB). No hay efectos sincronizados con la acción.
- **Por qué funciona:** identificación «literalmente yo» (caption) + estética «girly» cozy; se manda a la amiga que va a pilates. El loop corto multiplica vistas.
- **Copiable:** loop de acción cotidiana, doodle sobre foto, animación a dos/tres cuadros, hervor de línea, frase de identidad mínima, props que cuentan la vida.
- **No copiable:** el personaje y la ilustración concreta (estilo de autora), la canción. Diseñar un personaje propio.

## Técnicas

```json
{
 "video": "Dfws0i-xBMX",
 "familia": "F7",
 "techniques": [
  {
   "nombre": "doodle sobre foto real",
   "categoria": "imagen",
   "t_inicio": 0,
   "t_fin": 12.1,
   "descripcion": "Personaje e interior dibujados a mano (trazo negro irregular, relleno plano con textura de crayón) sobre un fondo fotográfico visto por la ventana; el contraste mundo real gris / doodle rosa es el chiste visual.",
   "como_replicar": "Capa 0: foto o render desaturado (sat 30–40 %, gris azulado). Capa 1: interior en colores planos (rosa #C9578A, verde #1F3B33, madera #4A2A1E) con contorno 4–6 px negro #1A1414. Capa 2: personaje. Grano de papel 3–5 % multiplicado.",
   "copiable": true
  },
  {
   "nombre": "animación a dos y tres cuadros",
   "categoria": "ritmo",
   "t_inicio": 0,
   "t_fin": 12.1,
   "descripcion": "El dibujo cambia cada 2–3 cuadros (≈12 dibujos/s a 30 fps); la diferencia entre cuadros iguales es cero, lo que da sensación de animación hecha a mano.",
   "como_replicar": "Calcula la pose en t_hold = floor(t*12)/12 y repite el cuadro; 12 fps de dibujo sobre 30 fps de entrega.",
   "copiable": true
  },
  {
   "nombre": "línea hirviente sutil",
   "categoria": "imagen",
   "t_inicio": 0,
   "t_fin": 12.1,
   "descripcion": "Contornos y textura de relleno se redibujan con ligera variación en cada dibujo (boil), sin que el personaje se mueva.",
   "como_replicar": "Desplaza cada vértice del contorno con ruido de amplitud 1.5–2.5 px (a 1080 px) y semilla = índice de dibujo; alterna 3 semillas en ciclo para que no tiemble demasiado.",
   "copiable": true
  },
  {
   "nombre": "loop de acción cotidiana",
   "categoria": "estructura",
   "t_inicio": 0,
   "t_fin": 12.1,
   "descripcion": "Una sola acción repetitiva (ejercicio en el piso) en bucle; el final empata con el inicio para que el reel se repita sin costura y sume reproducciones.",
   "como_replicar": "Diseña el ciclo de la acción en 2–4 s y repítelo 3–4 veces; último cuadro = primer cuadro. Duración total 10–13 s.",
   "copiable": true
  },
  {
   "nombre": "subtítulo identificable mínimo",
   "categoria": "texto",
   "t_inicio": 0,
   "t_fin": 12.1,
   "descripcion": "Una frase corta de identidad («soy solo una chica…») en sans negrita blanca pequeña con sombra suave, centrada a ~41 % de la altura, fija todo el video.",
   "como_replicar": "Sans bold (Inter/Poppins SemiBold) 2.0–2.4 % de la altura (≈40–46 px), blanco #FFFFFF, sombra 0 2 px 6 px negro 40 %, x centrado, y ≈ 0.41·H. Entra en el cuadro 0, sin animación.",
   "copiable": true
  },
  {
   "nombre": "detalles de vida en la escena",
   "categoria": "imagen",
   "t_inicio": 0,
   "t_fin": 12.1,
   "descripcion": "Objetos pequeños (mancuernas rosas, audífonos con cable, lámpara de lava, perro dormido) cuentan quién es el personaje sin texto extra; recompensan la segunda vista del loop.",
   "como_replicar": "Coloca 4–6 props propios del público objetivo; uno con movimiento secundario mínimo (respiración del perro, burbuja de lava) para dar vida.",
   "copiable": true
  }
 ]
}
```

## EDL

```json
{
 "video": "Dfws0i-xBMX",
 "duracion_s": 12.1,
 "resolucion": "1080x1920",
 "fps": 30,
 "formato": "9:16",
 "planos": [
  {
   "n": 1,
   "inicio": 0.0,
   "fin": 12.1,
   "imagen": "Plano único fijo: interior dibujado a mano (vigas, sofá rosa, mesa verde con lámpara de lava) con ventanal que deja ver una foto real de ciudad gris y lluviosa; abajo, chica doodle acostada de lado en tapete turquesa haciendo elevaciones de pierna en ciclo (pierna arriba 0–0.9 s, 1.7–2.7 s y 11.2–11.7 s; patadas laterales cortas entre 3 y 11 s). Perro dormido en el sofá.",
   "camara": "quieta (sin movimiento)",
   "texto_en_pantalla": "I'm just a girl...",
   "audio": "canción pop con pulso de corcheas (~128 BPM), sin voz en off",
   "transicion_entrada": "corte (inicio del loop)",
   "dur": 12.1
  }
 ]
}
```
