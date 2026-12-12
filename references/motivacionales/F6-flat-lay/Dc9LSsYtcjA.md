# F6-flat-lay · Dc9LSsYtcjA
- Enlace: https://www.instagram.com/reel/Dc9LSsYtcjA/
- Nota del encargo: showcase de branding sobre color solido
- Duración: None s · Vistas: None · Likes: 23091

## Diagnóstico

- Duración 12.61 s · 1440×1080 (4:3 horizontal) · 30 fps · 9 «planos» unidos por transiciones de mosaico (media 1.4 s); sin cortes secos.
- Gancho 0–3 s: producto héroe quieto 0.8 s; a los 0.27 s aparece la cuadrícula y a 0.8 s empieza a «voltearse» en celdas rojas: el ojo sigue el patrón.
- Desarrollo: variantes de color → piezas gráficas → logo central → patrón → aplicación en tienda. Remate: la tienda (la marca en el mundo). Cierre: regresa al plano 1 (loop). Reengancha cada ~1.2 s con una nueva transición.
- Texto: no hay texto sobreimpreso; toda la tipografía es parte del diseño del producto.
- Imagen: renders 3D/mockups quietos, sin movimiento de cámara; paleta turquesa #4892A1, rojo #9B1E1E, beige #D9C49A, azul marino; sombras suaves; cuadrícula negra fina al ~35 %.
- Transición clave: mosaico aleatorio de celdas en pasos de 4 cuadros (7.5 pasos/s).
- Sonido: pista instrumental ligera ~150 bpm, −14.2 LUFS; sin efectos; los pasos de celda siguen la subdivisión del tempo.
- Por qué funciona: muestra un sistema de marca completo en segundos y la transición es satisfactoria; lo comparte el gremio de diseño y quien busca diseñadora.
- Copiable: mosaico de celdas, variantes por fondo sólido, sombra de mockup, orden héroe→sistema→aplicación→héroe.
- No copiable: la marca, ilustraciones, logotipo y música.

## Técnicas

```json
{
 "video": "Dc9LSsYtcjA",
 "familia": "F6",
 "techniques": [
  {
   "nombre": "transición por mosaico de celdas",
   "categoria": "transicion",
   "t_inicio": 0.8,
   "t_fin": 11.5,
   "descripcion": "Una cuadrícula visible divide el cuadro; las celdas pasan de la imagen A a la B en orden aleatorio, en pasos de 4 cuadros, hasta completar.",
   "como_replicar": "Cuadrícula 10×8 (celda ≈ 10 % del ancho), línea 1–2 px negra al 35 %; 6–10 celdas por paso cada 4 cuadros (0.133 s), transición total 0.8–1.4 s; orden aleatorio con semilla y sesgo hacia una esquina.",
   "copiable": true
  },
  {
   "nombre": "variantes de color por fondo sólido",
   "categoria": "color",
   "t_inicio": 0.8,
   "t_fin": 4.2,
   "descripcion": "La misma pieza cambia de color y su fondo cambia con ella (turquesa → rojo → beige): muestra la paleta de la marca.",
   "como_replicar": "Paleta de 3–4 sólidos de la marca; cada variante dura 0.8–1.8 s.",
   "copiable": true
  },
  {
   "nombre": "mockup con sombra de contacto",
   "categoria": "imagen",
   "t_inicio": 0.0,
   "t_fin": 12.61,
   "descripcion": "Producto recortado, inclinado ~20°, con sombra suave desplazada hacia abajo: se lee como objeto real sobre papel de color.",
   "como_replicar": "Sombra: alfa del recorte desenfocado 25–40 px, opacidad 35–45 %, desplazada 2–4 % del alto hacia abajo; sombra de contacto más dura (blur 6 px, 60 %) pegada a la base.",
   "copiable": true
  },
  {
   "nombre": "del objeto al sistema",
   "categoria": "estructura",
   "t_inicio": 0.0,
   "t_fin": 12.61,
   "descripcion": "Recorre producto → piezas (estampillas, etiquetas) → patrón → aplicación en tienda → producto: cuenta el sistema de marca en 12 s.",
   "como_replicar": "Orden: héroe, variantes, piezas sueltas, logo al centro, patrón, aplicación real, héroe (loop).",
   "copiable": true
  },
  {
   "nombre": "loop perfecto",
   "categoria": "ritmo",
   "t_inicio": 10.9,
   "t_fin": 12.61,
   "descripcion": "Termina con el mismo encuadre del inicio para que la repetición no se note.",
   "como_replicar": "Último plano = primer plano (mismo encuadre); dura ≥1.5 s.",
   "copiable": true
  },
  {
   "nombre": "cambios en corcheas",
   "categoria": "ritmo",
   "t_inicio": 0.8,
   "t_fin": 11.5,
   "descripcion": "Los pasos de celda caen en subdivisiones del tempo (~150 bpm → 0.4 s por tiempo, celdas cada 1/3 de tiempo).",
   "como_replicar": "Paso de celda = 60/bpm/3 s; arrancar transiciones en tiempo fuerte.",
   "copiable": true
  }
 ]
}
```

## EDL

```json
{
 "video": "Dc9LSsYtcjA",
 "duracion_s": 12.61,
 "resolucion": "1440x1080",
 "fps": 30,
 "formato": "4:3 horizontal (en IG se ve con barras)",
 "planos": [
  {
   "n": 1,
   "inicio": 0.0,
   "fin": 0.8,
   "dur": 0.8,
   "imagen": "mockup 3D de una lata de sardinas inclinada sobre fondo turquesa, sombra suave abajo",
   "camara": "quieta (render)",
   "texto_en_pantalla": null,
   "audio": "pista electrónica ligera ~150 bpm (marimba/plucks), sin voz",
   "transicion_entrada": "inicio en frío"
  },
  {
   "n": 2,
   "inicio": 0.8,
   "fin": 2.6,
   "dur": 1.8,
   "imagen": "cuadrícula de ~10×8 celdas se superpone; celdas cambian al azar a fondo rojo y lata dorada",
   "camara": "quieta",
   "texto_en_pantalla": null,
   "audio": "pista electrónica ligera ~150 bpm (marimba/plucks), sin voz",
   "transicion_entrada": "mosaico de celdas (cuadrícula)"
  },
  {
   "n": 3,
   "inicio": 2.6,
   "fin": 3.4,
   "dur": 0.8,
   "imagen": "celdas cambian a beige; la lata pasa a variante amarilla",
   "camara": "quieta",
   "texto_en_pantalla": null,
   "audio": "pista electrónica ligera ~150 bpm (marimba/plucks), sin voz",
   "transicion_entrada": "mosaico de celdas"
  },
  {
   "n": 4,
   "inicio": 3.4,
   "fin": 4.2,
   "dur": 0.8,
   "imagen": "lata abierta; aparecen estampillas ilustradas de la marca sobre turquesa",
   "camara": "quieta",
   "texto_en_pantalla": null,
   "audio": "pista electrónica ligera ~150 bpm (marimba/plucks), sin voz",
   "transicion_entrada": "mosaico de celdas"
  },
  {
   "n": 5,
   "inicio": 4.2,
   "fin": 8.1,
   "dur": 3.9,
   "imagen": "etiqueta cuadrada con el logo al centro; se arma alrededor un patrón de etiquetas y estampillas",
   "camara": "quieta",
   "texto_en_pantalla": null,
   "audio": "pista electrónica ligera ~150 bpm (marimba/plucks), sin voz",
   "transicion_entrada": "mosaico de celdas"
  },
  {
   "n": 6,
   "inicio": 8.1,
   "fin": 9.0,
   "dur": 0.9,
   "imagen": "lata vista desde arriba con su tapa separada, sobre turquesa",
   "camara": "quieta",
   "texto_en_pantalla": null,
   "audio": "pista electrónica ligera ~150 bpm (marimba/plucks), sin voz",
   "transicion_entrada": "mosaico de celdas"
  },
  {
   "n": 7,
   "inicio": 9.0,
   "fin": 10.0,
   "dur": 1.0,
   "imagen": "patrón diagonal de cintas con el logotipo repetido",
   "camara": "quieta",
   "texto_en_pantalla": null,
   "audio": "pista electrónica ligera ~150 bpm (marimba/plucks), sin voz",
   "transicion_entrada": "mosaico de celdas"
  },
  {
   "n": 8,
   "inicio": 10.0,
   "fin": 10.9,
   "dur": 0.9,
   "imagen": "aplicación en tienda: fachada con vitrina y vegetación",
   "camara": "quieta",
   "texto_en_pantalla": null,
   "audio": "pista electrónica ligera ~150 bpm (marimba/plucks), sin voz",
   "transicion_entrada": "mosaico de celdas"
  },
  {
   "n": 9,
   "inicio": 10.9,
   "fin": 12.61,
   "dur": 1.71,
   "imagen": "vuelve el mockup inicial de la lata sobre turquesa (loop)",
   "camara": "quieta",
   "texto_en_pantalla": null,
   "audio": "pista electrónica ligera ~150 bpm (marimba/plucks), sin voz",
   "transicion_entrada": "mosaico de celdas"
  }
 ]
}
```
