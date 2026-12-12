# F1-imagen-quieta-frase · DdpGgJpO6Gs
- Enlace: https://www.instagram.com/reel/DdpGgJpO6Gs/
- Nota del encargo: tutorial CapCut del efecto anterior
- Duración: None s · Vistas: None · Likes: 14679

## Diagnóstico


- **Duración** 127 s · **formato** 9:16 1440×2560 60 fps, grabación de pantalla de CapCut móvil · sin voz: 0–8 s resultado con «HOW TO DO THIS?», 8–116 s pasos en silencio con música baja (−31 dB), 116–127 s resultado. Edición: tramos de 2–8 s por paso, con mano animada que señala botones.
- **Pasos que enseña (en orden)**:
  1. Importar el clip y extraer su audio para ver los golpes en la línea de tiempo.
  2. Overlay → imagen sólida roja de la biblioteca; escalar a todo el cuadro y estirar a la duración del clip; abrir el menú de mezcla (Normal, Filter, Darken, Overlay, Lighten…) para teñir.
  3. Duplicar el clip y pasarlo a overlay encima del rojo → Remove BG → Auto removal.
  4. Adjust → Customize → Curves (canal blanco): arrastrar el punto superior derecho hasta abajo (salida 0) → el recorte queda negro puro: silueta.
  5. Cortar (Split) la capa roja y la silueta donde termina la versión estilizada.
  6. Duplicar de nuevo el clip original como capa superior y cortarlo en trozos cortos (~4–6 cuadros) en los golpes de la música.
  7. A cada trozo: Mask → Rectangle o Mirror (banda), sin pluma, en una posición distinta; Arrange layers para mandarlos al frente.
  8. A uno de los trozos: Filters → «Negative Effect».
  9. Repetir al revés para volver al rojo; exportar.
- **Orden de capas** (abajo → arriba): clip natural · color sólido · silueta negra · trozos naturales enmascarados.
- **Por qué funciona**: promete en 8 s un resultado vistoso y luego da la receta completa; se guarda para después (alto guardado/compartido entre editores).
- **Copiable**: el procedimiento (es técnica, no contenido). **No copiable**: el clip del samurái ni el del resultado, la música, la interfaz como material propio.

## Técnicas

```json
{
 "video": "DdpGgJpO6Gs",
 "familia": "F1-imagen-quieta-frase",
 "techniques": [
  {
   "nombre": "capa de color sólido con modo de mezcla",
   "categoria": "color",
   "t_inicio": 16.0,
   "t_fin": 24.0,
   "descripcion": "Imagen roja plana como overlay sobre el clip con modo de mezcla (oscurecer/multiplicar) para teñir el fondo.",
   "como_replicar": "Overlay 'Red' de la biblioteca, escala a cubrir, duración = clip, mezcla Darken/Multiply al 100%.",
   "copiable": true
  },
  {
   "nombre": "silueta por recorte + curva a cero",
   "categoria": "imagen",
   "t_inicio": 24.0,
   "t_fin": 40.0,
   "descripcion": "Duplicado del clip con quitar fondo automático; curva de luminancia con el punto blanco bajado a 0 deja el sujeto negro puro.",
   "como_replicar": "Remove BG → Auto removal; Adjust → Customize → Curves (blanco): punto superior derecho a salida 0.",
   "copiable": true
  },
  {
   "nombre": "trozos enmascarados en los golpes",
   "categoria": "transicion",
   "t_inicio": 40.0,
   "t_fin": 116.0,
   "descripcion": "Copia del clip original arriba de todo, cortada en trozos cortos sólo en los golpes; cada trozo con máscara rectangular o de banda en distinta posición; uno con filtro negativo.",
   "como_replicar": "Trozos de 4-6 cuadros; Mask → Rectangle/Mirror sin pluma; filtro Negative Effect en uno; el último golpe sin máscara (cuadro completo).",
   "copiable": true
  },
  {
   "nombre": "orden de capas",
   "categoria": "estructura",
   "t_inicio": 64.0,
   "t_fin": 116.0,
   "descripcion": "De abajo a arriba: clip principal (natural) → color sólido → silueta negra → trozos naturales enmascarados.",
   "como_replicar": "Arrange layers: los trozos al frente; rojo y silueta cortados donde termina la versión estilizada.",
   "copiable": true
  }
 ]
}
```

## EDL

```json
{
 "video": "DdpGgJpO6Gs",
 "duracion_s": 127.0,
 "resolucion": "1440x2560",
 "fps": 60,
 "formato": "9:16, grabación de pantalla de CapCut móvil (vista previa 16:9 arriba, línea de tiempo abajo)",
 "planos": [
  {
   "n": 1,
   "inicio": 0.0,
   "fin": 8.0,
   "dur": 8.0,
   "imagen": "Resultado del efecto (clip de referencia F1 silueta roja) en la vista previa, con título 'HOW TO DO THIS?'",
   "camara": "captura de pantalla",
   "texto_en_pantalla": "HOW TO DO THIS?",
   "audio": "la música del efecto a volumen alto",
   "transicion_entrada": "ninguna"
  },
  {
   "n": 2,
   "inicio": 8.0,
   "fin": 16.0,
   "dur": 8.0,
   "imagen": "Proyecto nuevo con un clip de ejemplo (samurái frente a sol rojo); se extrae el audio para ver los golpes",
   "camara": "captura",
   "texto_en_pantalla": null,
   "audio": "música de fondo baja (−31 dB), sin voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 3,
   "inicio": 16.0,
   "fin": 24.0,
   "dur": 8.0,
   "imagen": "Overlay → imagen sólida roja de la biblioteca, estirada a todo el cuadro y a todo el clip; menú de mezcla (Normal, Filter, Darken, Overlay, Lighten…)",
   "camara": "captura",
   "texto_en_pantalla": null,
   "audio": "igual",
   "transicion_entrada": "corte"
  },
  {
   "n": 4,
   "inicio": 24.0,
   "fin": 40.0,
   "dur": 16.0,
   "imagen": "Duplicar el clip, pasarlo a overlay encima del rojo, Remove BG → Auto removal (sujeto recortado); Adjust → Customize → Curves: el punto blanco se arrastra hasta abajo (salida 0) y el sujeto queda negro",
   "camara": "captura",
   "texto_en_pantalla": null,
   "audio": "igual",
   "transicion_entrada": "corte"
  },
  {
   "n": 5,
   "inicio": 40.0,
   "fin": 64.0,
   "dur": 24.0,
   "imagen": "Cortar (Split) la capa roja y la silueta en el punto del golpe; duplicar otra vez el clip original como capa superior y cortarlo en trozos de ~0.2 s en los golpes",
   "camara": "captura",
   "texto_en_pantalla": null,
   "audio": "igual",
   "transicion_entrada": "corte"
  },
  {
   "n": 6,
   "inicio": 64.0,
   "fin": 116.0,
   "dur": 52.0,
   "imagen": "A cada trozo: Mask → Mirror (banda) o Rectangle, colocado en otra parte del cuadro; Arrange layers para que quede arriba; a un trozo se le aplica el filtro 'Negative Effect'",
   "camara": "captura",
   "texto_en_pantalla": null,
   "audio": "igual",
   "transicion_entrada": "corte"
  },
  {
   "n": 7,
   "inicio": 116.0,
   "fin": 127.0,
   "dur": 11.0,
   "imagen": "Reproducción del resultado sobre el clip de ejemplo",
   "camara": "captura",
   "texto_en_pantalla": null,
   "audio": "música alta",
   "transicion_entrada": "corte"
  }
 ]
}
```
