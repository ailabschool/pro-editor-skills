# F2-texto-es-la-imagen · Ddo6K8TIyZ-
- Enlace: https://www.instagram.com/reel/Ddo6K8TIyZ-/
- Nota del encargo: cita sobre plano quieto urbano
- Duración: None s · Vistas: None · Likes: 313145

## Diagnóstico


- **Duración** 11.2 s · **formato** banda horizontal 1080x612 sobre negro · 1 plano continuo.
- **Gancho 0–3 s**: imagen urbana invertida (rojo/rosa infrarrojo) y la primera línea de la cita entrando desde abajo; se lee como subtítulo de película extraña.
- **Desarrollo**: la cita de 3 frases sube a velocidad constante; la frase-golpe (la del artista que critica a los que sí hacen) llega en el último tercio. **Remate**: el texto sale por arriba y quedan 2 s de imagen sola → reenganche al loop.
- **Texto**: serif de lectura regular tipo Georgia/Lora, blanca, centrada, altura ≈ 2.8 % del ancho, interlineado ~1.15, 8–9 renglones, sombra suave. Sin animación más que la subida (~60 px/s).
- **Imagen**: travelling lateral desde un auto, de noche, colores invertidos con dominante roja #380808–#B84848; un camión azul cruza a mitad (único acento frío). Sin grano añadido.
- **Sonido**: música ambiental grave sin voz; sin acentos ligados a la imagen.
- **Por qué funciona**: cita psicológica atribuida (autoayuda «profunda») que interpela al que no crea; se manda como indirecta o se guarda. El crawl obliga a leer completo.
- **Se puede copiar**: crawl en banda, imagen invertida con tinte, cita centrada. **No**: la cita literal es de un autor (citar con atribución y de forma breve), la grabación ni la música.

## Técnicas

```json
{
 "video": "Ddo6K8TIyZ-",
 "familia": "F2",
 "techniques": [
  {
   "nombre": "crawl de cita",
   "categoria": "texto",
   "t_inicio": 0,
   "t_fin": 11.22,
   "descripcion": "La cita completa (8–9 renglones) sube a velocidad constante por la banda: entra por abajo y sale por arriba en 11 s.",
   "como_replicar": "modo crawl, desde 0.75 hasta -1.1 de la altura de banda; ~60 px/s en una banda de 612 px",
   "copiable": true
  },
  {
   "nombre": "serif de lectura centrada",
   "categoria": "texto",
   "t_inicio": 0,
   "t_fin": 11.22,
   "descripcion": "Serif tipo Georgia/Lora regular, blanca, centrada, interlineado 1.15, altura de letra ≈ 2.8 % del ancho.",
   "como_replicar": "serif tam 0.045, alinear centro, sombra suave 5 px",
   "copiable": true
  },
  {
   "nombre": "imagen invertida infrarroja",
   "categoria": "color",
   "t_inicio": 0,
   "t_fin": 11.22,
   "descripcion": "Video urbano con colores invertidos y tinte rojo: lo cotidiano se vuelve extraño y deja el texto como protagonista.",
   "como_replicar": "filtro invertir + tinte #FF5A6E al 55 %, contraste 1.2",
   "copiable": true
  },
  {
   "nombre": "banda horizontal sobre negro",
   "categoria": "imagen",
   "t_inicio": 0,
   "t_fin": 11.22,
   "descripcion": "La imagen ocupa una franja central de 612 px; arriba y abajo negro.",
   "como_replicar": "marco banda alto 0.32",
   "copiable": true
  },
  {
   "nombre": "un solo plano en movimiento",
   "categoria": "ritmo",
   "t_inicio": 0,
   "t_fin": 11.22,
   "descripcion": "Sin cortes: el movimiento lateral del travelling y la subida del texto dan todo el ritmo.",
   "como_replicar": "video de 11 s sin cortes o foto con Ken Burns 1.15→1.0",
   "copiable": true
  }
 ]
}
```

## EDL

```json
{
 "video": "Ddo6K8TIyZ-",
 "duracion_s": 11.22,
 "resolucion": "1080x1920",
 "fps": 30,
 "formato": "banda horizontal",
 "planos": [
  {
   "n": 1,
   "inicio": 0.0,
   "fin": 11.22,
   "dur": 11.22,
   "imagen": "plano urbano nocturno desde un auto en marcha (árboles, calle, un camión que pasa) con colores invertidos/infrarrojos: rojos y rosas, cielo casi negro; banda 1080x612 centrada",
   "camara": "travelling lateral continuo",
   "texto_en_pantalla": "cita larga entre comillas en serif blanca centrada que sube como crawl de abajo hacia arriba y sale por arriba",
   "audio": "música ambiental grave (sin voz)",
   "transicion_entrada": "corte"
  }
 ]
}
```
