# F6-flat-lay · DgpoYugKZt9
- Enlace: https://www.instagram.com/reel/DgpoYugKZt9/
- Nota del encargo: flat lay navideno sobre rojo solido
- Duración: None s · Vistas: None · Likes: 1148

## Diagnóstico

- Duración 13.77 s · 1080×1920 9:16 · 30 fps · 19 planos (media 0.72 s); cenital fija, mismo fondo, cortes secos.
- Gancho 0–3 s: galleta de jengibre sola sobre rojo (dice «Navidad» antes de mostrar producto) y luego 4 productos en 2.4 s, uno por golpe.
- Desarrollo: productos alternados con objetos navideños (regalo, suéter, bolas de espejo); remate: racimo de bolas de espejo (10 s), el plano más brillante. Cierre: tarjeta roja con texto pequeño + URL.
- Texto: solo logotipo blanco fijo abajo al centro (y≈91 %) y tarjeta final en sans condensada mayúsculas blanca, pequeña.
- Imagen: cenital, luz suave de difusor, sombras cortas abajo-derecha, rojo #851622 con viñeta #700B17, textura de papel; productos ámbar y blancos como contrapunto; sin grano añadido.
- Sonido: instrumental festiva ~100 bpm, −14.0 LUFS; corte en cada tiempo (0.6 s), planos de 2 tiempos en acentos; sin efectos.
- Por qué funciona: es una «vitrina de regalos» que se puede pausar; ritmo hipnótico y color de temporada. Se manda a quien está buscando qué regalar.
- Copiable: un producto por tiempo, fondo sólido de marca, logo ancla, repetición del objeto mascota, tarjeta final mínima.
- No copiable: productos, marca, logotipo, música.

## Técnicas

```json
{
 "video": "DgpoYugKZt9",
 "familia": "F6",
 "techniques": [
  {
   "nombre": "un objeto por tiempo",
   "categoria": "ritmo",
   "t_inicio": 0.0,
   "t_fin": 13.07,
   "descripcion": "Cada producto ocupa el centro durante exactamente un tiempo (≈0.6 s a 100 bpm) y se cambia en corte seco sobre el golpe.",
   "como_replicar": "Duración de plano = 60/bpm (0.6 s); algunos planos duran 2 tiempos para respirar (objeto grande o regalo).",
   "copiable": true
  },
  {
   "nombre": "lienzo de color sólido de marca",
   "categoria": "color",
   "t_inicio": 0.0,
   "t_fin": 13.77,
   "descripcion": "Fondo rojo navideño uniforme con textura fina de papel y viñeta muy leve; el producto es la única variación.",
   "como_replicar": "Rojo #851622 al centro, #700B17 en esquinas (viñeta 10–15 %), ruido monocromo 2–3 %.",
   "copiable": true
  },
  {
   "nombre": "logotipo ancla fijo",
   "categoria": "texto",
   "t_inicio": 0.0,
   "t_fin": 13.77,
   "descripcion": "El logotipo blanco no se mueve durante todo el video, abajo al centro: firma sin interrumpir.",
   "como_replicar": "Logotipo blanco ≈4 % del ancho, centrado en x, y≈91 %; opacidad 100 %.",
   "copiable": true
  },
  {
   "nombre": "ritmo con repetición",
   "categoria": "estructura",
   "t_inicio": 0.0,
   "t_fin": 13.07,
   "descripcion": "Objetos se repiten (galleta, frasco, jabón) en orden distinto: crea patrón y hace sentir más inventario del que hay.",
   "como_replicar": "Con 8–10 objetos, hacer 18 planos; repetir el objeto 'mascota' (galleta) al inicio, mitad y final.",
   "copiable": true
  },
  {
   "nombre": "escala variable para acentos",
   "categoria": "imagen",
   "t_inicio": 3.6,
   "t_fin": 10.6,
   "descripcion": "Objetos grandes (suéter, bolas de espejo) rompen la monotonía de los frascos chicos.",
   "como_replicar": "Objetos normales al 18–25 % del ancho; acentos al 55–70 %; un acento cada ~3 s.",
   "copiable": true
  },
  {
   "nombre": "tarjeta final mínima",
   "categoria": "estructura",
   "t_inicio": 13.07,
   "t_fin": 13.77,
   "descripcion": "Último tiempo: fondo vacío con texto pequeño en mayúsculas y la URL.",
   "como_replicar": "Sans condensada mayúsculas, ≈1.3 % del alto, blanco, centrada en y≈50 %, 3 líneas; 0.7–1.5 s.",
   "copiable": true
  }
 ]
}
```

## EDL

```json
{
 "video": "DgpoYugKZt9",
 "duracion_s": 13.77,
 "resolucion": "1080x1920",
 "fps": 30,
 "formato": "9:16",
 "planos": [
  {
   "n": 1,
   "inicio": 0.0,
   "fin": 0.6,
   "dur": 0.6,
   "imagen": "sobre rojo sólido texturizado (papel), galleta de jengibre pequeña al centro; sombra suave abajo-derecha",
   "camara": "cenital fija",
   "texto_en_pantalla": "logotipo «M» blanco fijo abajo al centro",
   "audio": "pista instrumental festiva ~100 bpm, golpe marcado en cada tiempo",
   "transicion_entrada": "inicio en frío"
  },
  {
   "n": 2,
   "inicio": 0.6,
   "fin": 1.13,
   "dur": 0.53,
   "imagen": "sobre rojo sólido texturizado (papel), frasco de crema blanco con etiqueta tipográfica; sombra suave abajo-derecha",
   "camara": "cenital fija",
   "texto_en_pantalla": "logotipo «M» blanco fijo abajo al centro",
   "audio": "pista instrumental festiva ~100 bpm, golpe marcado en cada tiempo",
   "transicion_entrada": "corte en el tiempo"
  },
  {
   "n": 3,
   "inicio": 1.13,
   "fin": 1.67,
   "dur": 0.54,
   "imagen": "sobre rojo sólido texturizado (papel), frasco ámbar de crema; sombra suave abajo-derecha",
   "camara": "cenital fija",
   "texto_en_pantalla": "logotipo «M» blanco fijo abajo al centro",
   "audio": "pista instrumental festiva ~100 bpm, golpe marcado en cada tiempo",
   "transicion_entrada": "corte en el tiempo"
  },
  {
   "n": 4,
   "inicio": 1.67,
   "fin": 2.33,
   "dur": 0.66,
   "imagen": "sobre rojo sólido texturizado (papel), botella ámbar con dosificador; sombra suave abajo-derecha",
   "camara": "cenital fija",
   "texto_en_pantalla": "logotipo «M» blanco fijo abajo al centro",
   "audio": "pista instrumental festiva ~100 bpm, golpe marcado en cada tiempo",
   "transicion_entrada": "corte en el tiempo"
  },
  {
   "n": 5,
   "inicio": 2.33,
   "fin": 3.0,
   "dur": 0.67,
   "imagen": "sobre rojo sólido texturizado (papel), caja de regalo blanca con moño rojo; sombra suave abajo-derecha",
   "camara": "cenital fija",
   "texto_en_pantalla": "logotipo «M» blanco fijo abajo al centro",
   "audio": "pista instrumental festiva ~100 bpm, golpe marcado en cada tiempo",
   "transicion_entrada": "corte en el tiempo"
  },
  {
   "n": 6,
   "inicio": 3.0,
   "fin": 3.6,
   "dur": 0.6,
   "imagen": "sobre rojo sólido texturizado (papel), frasco de base/serum blanco; sombra suave abajo-derecha",
   "camara": "cenital fija",
   "texto_en_pantalla": "logotipo «M» blanco fijo abajo al centro",
   "audio": "pista instrumental festiva ~100 bpm, golpe marcado en cada tiempo",
   "transicion_entrada": "corte en el tiempo"
  },
  {
   "n": 7,
   "inicio": 3.6,
   "fin": 4.8,
   "dur": 1.2,
   "imagen": "sobre rojo sólido texturizado (papel), suéter verde/azul doblado con gotero encima (objeto grande); sombra suave abajo-derecha",
   "camara": "cenital fija",
   "texto_en_pantalla": "logotipo «M» blanco fijo abajo al centro",
   "audio": "pista instrumental festiva ~100 bpm, golpe marcado en cada tiempo",
   "transicion_entrada": "corte en el tiempo"
  },
  {
   "n": 8,
   "inicio": 4.8,
   "fin": 5.27,
   "dur": 0.47,
   "imagen": "sobre rojo sólido texturizado (papel), frasco blanco con etiqueta (variante girada); sombra suave abajo-derecha",
   "camara": "cenital fija",
   "texto_en_pantalla": "logotipo «M» blanco fijo abajo al centro",
   "audio": "pista instrumental festiva ~100 bpm, golpe marcado en cada tiempo",
   "transicion_entrada": "corte en el tiempo"
  },
  {
   "n": 9,
   "inicio": 5.27,
   "fin": 5.73,
   "dur": 0.46,
   "imagen": "sobre rojo sólido texturizado (papel), jabón verde con cordón de yute; sombra suave abajo-derecha",
   "camara": "cenital fija",
   "texto_en_pantalla": "logotipo «M» blanco fijo abajo al centro",
   "audio": "pista instrumental festiva ~100 bpm, golpe marcado en cada tiempo",
   "transicion_entrada": "corte en el tiempo"
  },
  {
   "n": 10,
   "inicio": 5.73,
   "fin": 6.33,
   "dur": 0.6,
   "imagen": "sobre rojo sólido texturizado (papel), botella alta ámbar de espuma; sombra suave abajo-derecha",
   "camara": "cenital fija",
   "texto_en_pantalla": "logotipo «M» blanco fijo abajo al centro",
   "audio": "pista instrumental festiva ~100 bpm, golpe marcado en cada tiempo",
   "transicion_entrada": "corte en el tiempo"
  },
  {
   "n": 11,
   "inicio": 6.33,
   "fin": 6.93,
   "dur": 0.6,
   "imagen": "sobre rojo sólido texturizado (papel), galleta de jengibre; sombra suave abajo-derecha",
   "camara": "cenital fija",
   "texto_en_pantalla": "logotipo «M» blanco fijo abajo al centro",
   "audio": "pista instrumental festiva ~100 bpm, golpe marcado en cada tiempo",
   "transicion_entrada": "corte en el tiempo"
  },
  {
   "n": 12,
   "inicio": 6.93,
   "fin": 7.67,
   "dur": 0.74,
   "imagen": "sobre rojo sólido texturizado (papel), frasco blanco; sombra suave abajo-derecha",
   "camara": "cenital fija",
   "texto_en_pantalla": "logotipo «M» blanco fijo abajo al centro",
   "audio": "pista instrumental festiva ~100 bpm, golpe marcado en cada tiempo",
   "transicion_entrada": "corte en el tiempo"
  },
  {
   "n": 13,
   "inicio": 7.67,
   "fin": 8.87,
   "dur": 1.2,
   "imagen": "sobre rojo sólido texturizado (papel), frasco ámbar (dos estados: etiqueta y tapa giradas); sombra suave abajo-derecha",
   "camara": "cenital fija",
   "texto_en_pantalla": "logotipo «M» blanco fijo abajo al centro",
   "audio": "pista instrumental festiva ~100 bpm, golpe marcado en cada tiempo",
   "transicion_entrada": "corte en el tiempo"
  },
  {
   "n": 14,
   "inicio": 8.87,
   "fin": 9.9,
   "dur": 1.03,
   "imagen": "sobre rojo sólido texturizado (papel), caja de regalo con moño; sombra suave abajo-derecha",
   "camara": "cenital fija",
   "texto_en_pantalla": "logotipo «M» blanco fijo abajo al centro",
   "audio": "pista instrumental festiva ~100 bpm, golpe marcado en cada tiempo",
   "transicion_entrada": "corte en el tiempo"
  },
  {
   "n": 15,
   "inicio": 9.9,
   "fin": 10.6,
   "dur": 0.7,
   "imagen": "sobre rojo sólido texturizado (papel), bolas de espejo plateadas en racimo; sombra suave abajo-derecha",
   "camara": "cenital fija",
   "texto_en_pantalla": "logotipo «M» blanco fijo abajo al centro",
   "audio": "pista instrumental festiva ~100 bpm, golpe marcado en cada tiempo",
   "transicion_entrada": "corte en el tiempo"
  },
  {
   "n": 16,
   "inicio": 10.6,
   "fin": 11.4,
   "dur": 0.8,
   "imagen": "sobre rojo sólido texturizado (papel), frasco ámbar; sombra suave abajo-derecha",
   "camara": "cenital fija",
   "texto_en_pantalla": "logotipo «M» blanco fijo abajo al centro",
   "audio": "pista instrumental festiva ~100 bpm, golpe marcado en cada tiempo",
   "transicion_entrada": "corte en el tiempo"
  },
  {
   "n": 17,
   "inicio": 11.4,
   "fin": 12.3,
   "dur": 0.9,
   "imagen": "sobre rojo sólido texturizado (papel), galleta de jengibre; sombra suave abajo-derecha",
   "camara": "cenital fija",
   "texto_en_pantalla": "logotipo «M» blanco fijo abajo al centro",
   "audio": "pista instrumental festiva ~100 bpm, golpe marcado en cada tiempo",
   "transicion_entrada": "corte en el tiempo"
  },
  {
   "n": 18,
   "inicio": 12.3,
   "fin": 13.07,
   "dur": 0.77,
   "imagen": "sobre rojo sólido texturizado (papel), jabón con cordón; sombra suave abajo-derecha",
   "camara": "cenital fija",
   "texto_en_pantalla": "logotipo «M» blanco fijo abajo al centro",
   "audio": "pista instrumental festiva ~100 bpm, golpe marcado en cada tiempo",
   "transicion_entrada": "corte en el tiempo"
  },
  {
   "n": 19,
   "inicio": 13.07,
   "fin": 13.77,
   "dur": 0.7,
   "imagen": "fondo rojo vacío con textura de papel",
   "camara": "cenital fija",
   "texto_en_pantalla": "logotipo «M» blanco fijo abajo al centro + texto pequeño en mayúsculas centrado (invitación a la tienda y URL)",
   "audio": "pista instrumental festiva ~100 bpm, golpe marcado en cada tiempo",
   "transicion_entrada": "corte en el tiempo"
  }
 ]
}
```
