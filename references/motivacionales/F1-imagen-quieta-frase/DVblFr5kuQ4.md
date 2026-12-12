# F1-imagen-quieta-frase · DVblFr5kuQ4
- Enlace: https://www.instagram.com/reel/DVblFr5kuQ4/
- Nota del encargo: sombra de hojas
- Duración: None s · Vistas: None · Likes: 380521

## Diagnóstico


- Duración: 10.6 s · 1080x810 a 50.0 fps · formato: banda horizontal 4:3 (en la app queda entre barras negras)
- Planos: 2 · duración media 5.31 s (cortes por detección de escena + revisión visual)
- Gancho 0–3 s: pregunta abierta en el cuadro 0 sobre sombras de hojas; queda suspendida con «...».
- Desarrollo/remate: corte a la copa del árbol con la otra mitad de la pregunta (luz). El remate es el contraste sombra→luz; no hay CTA. Reengancha en el corte (3.4 s).
- Texto: sans redonda, minúsculas, ≈4 % de alto, crema #F3E6C4, centro, entra en el cuadro 0, cambia en el corte, sin animación.
- Imagen: celular, handheld casi quieto, color natural; grano nulo; espacio negativo en el cemento.
- Sonido: pieza instrumental suave continua; sin efectos.
- Por qué funciona: pregunta que obliga a responderse («¿yo me fijo en lo malo o en lo bueno?»); se manda a alguien que está pasando un mal rato.
- Copiable: pregunta partida en dos planos que la ilustran literalmente. No copiable: la frase exacta y el poema del pie de foto.
- Sub-variante: **banda horizontal + pregunta en dos tiempos**.

## Técnicas

```json
{
 "video": "DVblFr5kuQ4",
 "familia": "F1-imagen-quieta-frase",
 "techniques": [
  {
   "nombre": "pregunta partida en dos planos",
   "categoria": "estructura",
   "t_inicio": 0,
   "t_fin": 10.6,
   "descripcion": "La frase es una pregunta dividida: la mitad «sombra» va sobre el plano de sombra y la mitad «luz» sobre el plano de luz. El corte es la bisagra.",
   "como_replicar": "Plano 1 (3–3.5 s) con la primera mitad terminada en «...»; corte duro a plano 2 (resto) con la segunda mitad.",
   "copiable": true
  },
  {
   "nombre": "texto crema pequeño centrado",
   "categoria": "texto",
   "t_inicio": 0,
   "t_fin": 10.6,
   "descripcion": "Sans redonda en minúsculas, color crema cálido, 3 líneas centradas, sin caja.",
   "como_replicar": "Inter/DM Sans 500, ≈4 % del alto del cuadro, #F3E6C4, sombra 0 2 6 px negro 35 %; aparece en el cuadro 0, cambia en el corte.",
   "copiable": true
  },
  {
   "nombre": "acento de color mínimo",
   "categoria": "color",
   "t_inicio": 0,
   "t_fin": 3.38,
   "descripcion": "Una hoja amarilla diminuta en el gris del cemento atrae la mirada.",
   "como_replicar": "Busca o coloca un solo punto saturado (≤1 % del cuadro) en un plano casi monocromo.",
   "copiable": true
  }
 ]
}
```

## EDL

```json
{
 "video": "DVblFr5kuQ4",
 "duracion_s": 10.61,
 "resolucion": "1080x810",
 "fps": 50.0,
 "formato": "banda horizontal 4:3 (en la app queda entre barras negras)",
 "planos": [
  {
   "n": 1,
   "inicio": 0.0,
   "fin": 3.38,
   "dur": 3.38,
   "imagen": "sombras de hojas sobre banqueta de cemento, una hojita amarilla como acento",
   "camara": "handheld casi quieto",
   "texto_en_pantalla": "do you measure life by the shadows it casts...",
   "audio": "música suave tonal, sin voz",
   "transicion_entrada": "inicio en el cuadro 0"
  },
  {
   "n": 2,
   "inicio": 3.38,
   "fin": 10.61,
   "dur": 7.23,
   "imagen": "copa de árbol vista desde abajo, sol que se cuela",
   "camara": "handheld casi quieto, leve deriva",
   "texto_en_pantalla": "[segunda mitad de la pregunta: o por la luz que logra pasar]",
   "audio": "música suave tonal, sin voz",
   "transicion_entrada": "corte"
  }
 ]
}
```
