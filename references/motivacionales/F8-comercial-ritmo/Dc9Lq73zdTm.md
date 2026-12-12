# F8-comercial-ritmo · Dc9Lq73zdTm
- Enlace: https://www.instagram.com/reel/Dc9Lq73zdTm/
- Nota del encargo: retrato invernal oscuro, un acento de color, motion blur
- Duración: None s · Vistas: None · Likes: 94661

## Diagnóstico

- 7.55 s, 16:9 1916×1080, 24 fps. 8 planos, media 0.94 s.
## Gancho 0–3 s
Figura encapuchada en nieve, casi B/N; a 1.12 s pasa a negativo blanco 4 cuadros y a 1.42 s a "rayos X" azul: el flash invertido es el gancho.
## Desarrollo / cierre
Macros de cámara en negro con reflejos; figura en terraza nocturna; barrido de tráfico; ópera de noche con estrobo invertido y nombre de la ciudad escribiéndose letra a letra.
## Texto
Marca pequeña blanca; nombre de ciudad sans bold blanca ~8 % alto, aparece letra a letra.
## Imagen
Monocromo frío con un acento cálido (luces de ciudad). Motion blur en el puente. 9 cuadros invertidos.
## Sonido
Drone grave + golpes y whooshes alineados a los flashes; sin voz.
## Por qué funciona
Pieza de portafolio: el efecto (negativo en el golpe) se nota en 1 s.
## Copiable / no
Copiable: flash invertido, acento único, texto letra a letra. No: marcas, imágenes.

## Técnicas

```json
{
 "video": "Dc9Lq73zdTm",
 "familia": "F8-comercial-ritmo",
 "techniques": [
  {
   "nombre": "flash invertido",
   "categoria": "transicion",
   "t_inicio": 1.12,
   "t_fin": 5.6,
   "descripcion": "Negativo B/N de 2-5 cuadros en golpes (9 cuadros invertidos detectados).",
   "como_replicar": "negate + hue s=0 durante 2-4 cuadros en el golpe; opcional tinte azul (rayos X).",
   "copiable": true
  },
  {
   "nombre": "retrato frio con un acento",
   "categoria": "color",
   "t_inicio": 0.0,
   "t_fin": 4.5,
   "descripcion": "Escena casi monocroma fría; la luz cálida de la ciudad es el único acento.",
   "como_replicar": "Desaturar 85 %, sombras azules; dejar un rango de tono (naranja) a saturación completa.",
   "copiable": true
  },
  {
   "nombre": "macro de producto con barrido de luz",
   "categoria": "imagen",
   "t_inicio": 1.54,
   "t_fin": 3.08,
   "descripcion": "Piezas de cámara en negro con reflejos que viajan.",
   "como_replicar": "Producto en negro, gradiente de luz que recorre en 0.4 s.",
   "copiable": true
  },
  {
   "nombre": "texto que se escribe letra a letra",
   "categoria": "texto",
   "t_inicio": 5.6,
   "t_fin": 7.55,
   "descripcion": "Nombre de lugar aparece letra por letra, sans bold blanca.",
   "como_replicar": "1 letra cada 2 cuadros, tracking 10 %, 8 % del alto.",
   "copiable": true
  },
  {
   "nombre": "motion blur de calle",
   "categoria": "imagen",
   "t_inicio": 4.54,
   "t_fin": 4.83,
   "descripcion": "Plano de tráfico con desenfoque direccional como puente.",
   "como_replicar": "Blur direccional 80 px o obturación lenta.",
   "copiable": true
  }
 ]
}
```

## EDL

```json
{
 "video": "Dc9Lq73zdTm",
 "duracion_s": 7.54,
 "resolucion": "1916x1080",
 "fps": 24.0,
 "formato": "banda horizontal 16:9 (1916x1080)",
 "n_planos": 8,
 "dur_media_plano_s": 0.94,
 "metodo": "cortes por diferencia estructural cuadro a cuadro + similitud antes/después (descarta destellos); segmentos descritos a mano desde hojas de contacto",
 "planos": [
  {
   "n": 1,
   "inicio": 0.0,
   "fin": 1.54,
   "dur": 1.54,
   "imagen": "figura encapuchada de espaldas en paisaje nevado, B/N frío; pasa en negativo a 1.12 s y a rayos-X azul a 1.42",
   "camara": "quieta, leve push",
   "texto_en_pantalla": "marca de cámara pequeña",
   "audio": "drone grave, golpe a 1.12",
   "transicion_entrada": "inicio"
  },
  {
   "n": 2,
   "inicio": 1.54,
   "fin": 2.25,
   "dur": 0.71,
   "imagen": "piezas de cámara en negro, destellos de luz recorren el metal; logotipo se arma con glitch",
   "camara": "macro",
   "texto_en_pantalla": "logotipo",
   "audio": "whooshes",
   "transicion_entrada": "flash invertido (negativo B/N) de 2-5 cuadros"
  },
  {
   "n": 3,
   "inicio": 2.25,
   "fin": 2.46,
   "dur": 0.21,
   "imagen": "macros de lente y cuerpo de cámara en penumbra",
   "camara": "macro deslizante",
   "texto_en_pantalla": null,
   "audio": "golpes 2.0 y 3.0",
   "transicion_entrada": "corte"
  },
  {
   "n": 4,
   "inicio": 2.46,
   "fin": 2.71,
   "dur": 0.25,
   "imagen": "macros de lente y cuerpo de cámara en penumbra",
   "camara": "macro deslizante",
   "texto_en_pantalla": null,
   "audio": "golpes 2.0 y 3.0",
   "transicion_entrada": "corte"
  },
  {
   "n": 5,
   "inicio": 2.71,
   "fin": 3.08,
   "dur": 0.37,
   "imagen": "macros de lente y cuerpo de cámara en penumbra",
   "camara": "macro deslizante",
   "texto_en_pantalla": null,
   "audio": "golpes 2.0 y 3.0",
   "transicion_entrada": "corte"
  },
  {
   "n": 6,
   "inicio": 3.08,
   "fin": 4.54,
   "dur": 1.46,
   "imagen": "figura en terraza nocturna, luz cálida; flash invertido a 3.42",
   "camara": "abierta",
   "texto_en_pantalla": null,
   "audio": "golpe + riser",
   "transicion_entrada": "corte"
  },
  {
   "n": 7,
   "inicio": 4.54,
   "fin": 4.83,
   "dur": 0.29,
   "imagen": "calle con motion blur de tráfico (barrido)",
   "camara": "whip",
   "texto_en_pantalla": null,
   "audio": "whoosh",
   "transicion_entrada": "flash invertido (negativo B/N) de 2-5 cuadros"
  },
  {
   "n": 8,
   "inicio": 4.83,
   "fin": 7.542,
   "dur": 2.712,
   "imagen": "ópera iluminada de noche, estrobo invertido 5.17-5.6; nombre de la ciudad se escribe letra por letra",
   "camara": "abierta, quieta",
   "texto_en_pantalla": "SYDNEY",
   "audio": "golpes 4.9-5.9, cola",
   "transicion_entrada": "flash invertido (negativo B/N) de 2-5 cuadros"
  }
 ]
}
```
