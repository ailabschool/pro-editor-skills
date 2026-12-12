# F5-vida-vivida · DdFrXIdN8In
- Enlace: https://www.instagram.com/reel/DdFrXIdN8In/
- Nota del encargo: montaje UGC lifestyle fotos y videos al ritmo
- Duración: None s · Vistas: None · Likes: 37112

## Diagnóstico


- Enlace: https://www.instagram.com/reel/DdFrXIdN8In/ · nota del encargo: montaje UGC lifestyle fotos y videos al ritmo
- Duración 12.4 s · 1440x2560 · 30 fps · formato: 9:16
- Planos: 22 · duración media 0.56 s · mediana 0.52 s · tempo detectado ~70 bpm

## Estructura
- **Gancho 0-3 s:** Cuadro 0 ya es un macro apetitoso (crema que escurre) con la canción arriba; sin texto que leer.
- **Desarrollo:** Catalogo de texturas en 0.3-0.8 s por plano: verter, salpicar, gotear. Acelera en el centro (0.27-0.4 s) y afloja al final (0.7-0.9 s).
- **Remate / cierre:** Rima visual: el plano 1 vuelve en 8.6 s y el último plano muestra por fin a la persona detras de la cámara (firma).

## Texto
Solo una marca de agua mínima '[ hire her ]' en mono gris claro ~0.8 % de la altura, centrada; el CTA real va en el pie de foto.

## Imagen
Macro limpio, fondo blanco o gris claro, luz suave de ventana, color natural saturado; sin grano. Cada plano tiene un pico de acción (chorro, salpicadura) y el corte cae justo después del pico.

## Sonido
Rap con letra (no copiar). Medicion: 14 % de los cortes a <=80 ms de un golpe contra 18 % al azar; el ritmo es de acción, no de rejilla. Tempo detectado ~69/139 bpm. Cortes vs golpes (medición propia): 14 % a <=80 ms de un golpe (azar 18 %); 33 % si se cuenta medio golpe (azar ~36 %).

## Por qué funciona
Portafolio que se ve como un antojo: se comparte entre creadores UGC y marcas como ejemplo de 'así se ve contratarme'.

## Qué se puede copiar y qué no
Copiable: estructura de catálogo de texturas, rima de apertura, firma final con la cara. No copiar: la canción, marcas visibles (latas, logos de cadenas).

Archivos: `edl.json` (planos), `techniques.json` (técnicas reutilizables). Análisis de ritmo hecho con `beats.py` de la skill `reel-vida-vivida-montaje`.

## Técnicas

```json
{
 "video": "DdFrXIdN8In",
 "familia": "F5",
 "techniques": [
  {
   "nombre": "catálogo de texturas",
   "categoria": "estructura",
   "t_inicio": 0,
   "t_fin": 11,
   "descripcion": "Secuencia de macros de una sola acción cada uno (verter, salpicar, gotear).",
   "como_replicar": "Planos de 0.3-0.8 s; un verbo por plano; cortar 2-4 cuadros después del pico de acción.",
   "copiable": true
  },
  {
   "nombre": "rima de apertura",
   "categoria": "estructura",
   "t_inicio": 8.3,
   "t_fin": 9.0,
   "descripcion": "El primer plano reaparece hacia el 70 % del video.",
   "como_replicar": "Repetir el plano 1 entre el 65 y 75 % de la duración, 0.6-0.8 s.",
   "copiable": true
  },
  {
   "nombre": "corte en pico de acción",
   "categoria": "ritmo",
   "t_inicio": 0,
   "t_fin": 12,
   "descripcion": "El corte no sigue la rejilla musical: sigue el clímax visual de cada clip.",
   "como_replicar": "Si el clip tiene un chorro o golpe, cortar en el cuadro de maximo movimiento + 2-4 cuadros; ajustar al golpe más cercano solo si queda a <=3 cuadros.",
   "copiable": true
  },
  {
   "nombre": "firma con encogimiento",
   "categoria": "transición",
   "t_inicio": 11.0,
   "t_fin": 12.4,
   "descripcion": "Ultimo plano con la cara de la autora; el cuadro se reduce a tarjeta redondeada sobre negro.",
   "como_replicar": "Escala 1.0->0.82 en 10 cuadros, radio 4 % del ancho, fondo negro.",
   "copiable": true
  },
  {
   "nombre": "marca de agua CTA",
   "categoria": "texto",
   "t_inicio": 0,
   "t_fin": 12.4,
   "descripcion": "Texto entre corchetes casi invisible al centro, funciona como sello.",
   "como_replicar": "Mono 0.8 % de alto, gris #DADADA al 60 %, centrado.",
   "copiable": true
  }
 ]
}
```

## EDL

```json
{
 "video": "DdFrXIdN8In",
 "duracion_s": 12.38,
 "resolucion": "1440x2560",
 "fps": 30.0,
 "formato": "9:16",
 "tempo_bpm_detectado": 69.5,
 "nota": "Cortes detectados por diferencia de cuadros (umbral adaptativo) y revisados en hoja de contacto; las descripciones se agrupan por tramo. Algunos 'planos' pueden ser cambios de texto o de encuadre dentro de la misma toma.",
 "planos": [
  {
   "n": 1,
   "inicio": 0.0,
   "fin": 0.133,
   "dur": 0.133,
   "imagen": "macro de bebidas: frappe con crema, vaso con chorro, salpicadura de leche",
   "cámara": "macro quieta, acción dentro del cuadro",
   "texto_en_pantalla": "[ hire her ] (marca de agua mini al centro)",
   "audio": "rap con letra, entra fuerte desde el cuadro 0",
   "transicion_entrada": "inicio"
  },
  {
   "n": 2,
   "inicio": 0.133,
   "fin": 0.533,
   "dur": 0.4,
   "imagen": "macro de bebidas: frappe con crema, vaso con chorro, salpicadura de leche",
   "cámara": "macro quieta, acción dentro del cuadro",
   "texto_en_pantalla": "[ hire her ] (marca de agua mini al centro)",
   "audio": "rap con letra, entra fuerte desde el cuadro 0",
   "transicion_entrada": "corte"
  },
  {
   "n": 3,
   "inicio": 0.533,
   "fin": 1.067,
   "dur": 0.534,
   "imagen": "macro de bebidas: frappe con crema, vaso con chorro, salpicadura de leche",
   "cámara": "macro quieta, acción dentro del cuadro",
   "texto_en_pantalla": "[ hire her ] (marca de agua mini al centro)",
   "audio": "rap con letra, entra fuerte desde el cuadro 0",
   "transicion_entrada": "corte"
  },
  {
   "n": 4,
   "inicio": 1.067,
   "fin": 2.1,
   "dur": 1.033,
   "imagen": "producto en mano (lata), vaso con hielo, leche vertida sobre granola, botella con etiqueta",
   "cámara": "macro quieta / producto a cámara",
   "texto_en_pantalla": "[ hire her ]",
   "audio": "rap",
   "transicion_entrada": "corte"
  },
  {
   "n": 5,
   "inicio": 2.1,
   "fin": 2.5,
   "dur": 0.4,
   "imagen": "producto en mano (lata), vaso con hielo, leche vertida sobre granola, botella con etiqueta",
   "cámara": "macro quieta / producto a cámara",
   "texto_en_pantalla": "[ hire her ]",
   "audio": "rap",
   "transicion_entrada": "corte"
  },
  {
   "n": 6,
   "inicio": 2.5,
   "fin": 2.867,
   "dur": 0.367,
   "imagen": "producto en mano (lata), vaso con hielo, leche vertida sobre granola, botella con etiqueta",
   "cámara": "macro quieta / producto a cámara",
   "texto_en_pantalla": "[ hire her ]",
   "audio": "rap",
   "transicion_entrada": "corte"
  },
  {
   "n": 7,
   "inicio": 2.867,
   "fin": 3.433,
   "dur": 0.566,
   "imagen": "producto en mano (lata), vaso con hielo, leche vertida sobre granola, botella con etiqueta",
   "cámara": "macro quieta / producto a cámara",
   "texto_en_pantalla": "[ hire her ]",
   "audio": "rap",
   "transicion_entrada": "corte"
  },
  {
   "n": 8,
   "inicio": 3.433,
   "fin": 3.767,
   "dur": 0.334,
   "imagen": "texturas: espuma, tinta verde de matcha en agua, gotas, copa rosa, avena, fruta del dragon, labios con popote",
   "cámara": "macro quieta, cámara lenta en algunos chorros",
   "texto_en_pantalla": "[ hire her ]",
   "audio": "rap",
   "transicion_entrada": "corte"
  },
  {
   "n": 9,
   "inicio": 3.767,
   "fin": 4.233,
   "dur": 0.466,
   "imagen": "texturas: espuma, tinta verde de matcha en agua, gotas, copa rosa, avena, fruta del dragon, labios con popote",
   "cámara": "macro quieta, cámara lenta en algunos chorros",
   "texto_en_pantalla": "[ hire her ]",
   "audio": "rap",
   "transicion_entrada": "corte"
  },
  {
   "n": 10,
   "inicio": 4.233,
   "fin": 4.567,
   "dur": 0.334,
   "imagen": "texturas: espuma, tinta verde de matcha en agua, gotas, copa rosa, avena, fruta del dragon, labios con popote",
   "cámara": "macro quieta, cámara lenta en algunos chorros",
   "texto_en_pantalla": "[ hire her ]",
   "audio": "rap",
   "transicion_entrada": "corte"
  },
  {
   "n": 11,
   "inicio": 4.567,
   "fin": 4.833,
   "dur": 0.266,
   "imagen": "texturas: espuma, tinta verde de matcha en agua, gotas, copa rosa, avena, fruta del dragon, labios con popote",
   "cámara": "macro quieta, cámara lenta en algunos chorros",
   "texto_en_pantalla": "[ hire her ]",
   "audio": "rap",
   "transicion_entrada": "corte"
  },
  {
   "n": 12,
   "inicio": 4.833,
   "fin": 5.633,
   "dur": 0.8,
   "imagen": "texturas: espuma, tinta verde de matcha en agua, gotas, copa rosa, avena, fruta del dragon, labios con popote",
   "cámara": "macro quieta, cámara lenta en algunos chorros",
   "texto_en_pantalla": "[ hire her ]",
   "audio": "rap",
   "transicion_entrada": "corte"
  },
  {
   "n": 13,
   "inicio": 5.633,
   "fin": 6.0,
   "dur": 0.367,
   "imagen": "texturas: espuma, tinta verde de matcha en agua, gotas, copa rosa, avena, fruta del dragon, labios con popote",
   "cámara": "macro quieta, cámara lenta en algunos chorros",
   "texto_en_pantalla": "[ hire her ]",
   "audio": "rap",
   "transicion_entrada": "corte"
  },
  {
   "n": 14,
   "inicio": 6.0,
   "fin": 6.367,
   "dur": 0.367,
   "imagen": "texturas: espuma, tinta verde de matcha en agua, gotas, copa rosa, avena, fruta del dragon, labios con popote",
   "cámara": "macro quieta, cámara lenta en algunos chorros",
   "texto_en_pantalla": "[ hire her ]",
   "audio": "rap",
   "transicion_entrada": "corte"
  },
  {
   "n": 15,
   "inicio": 6.367,
   "fin": 6.867,
   "dur": 0.5,
   "imagen": "texturas: espuma, tinta verde de matcha en agua, gotas, copa rosa, avena, fruta del dragon, labios con popote",
   "cámara": "macro quieta, cámara lenta en algunos chorros",
   "texto_en_pantalla": "[ hire her ]",
   "audio": "rap",
   "transicion_entrada": "corte"
  },
  {
   "n": 16,
   "inicio": 6.867,
   "fin": 7.567,
   "dur": 0.7,
   "imagen": "texturas: espuma, tinta verde de matcha en agua, gotas, copa rosa, avena, fruta del dragon, labios con popote",
   "cámara": "macro quieta, cámara lenta en algunos chorros",
   "texto_en_pantalla": "[ hire her ]",
   "audio": "rap",
   "transicion_entrada": "corte"
  },
  {
   "n": 17,
   "inicio": 7.567,
   "fin": 8.3,
   "dur": 0.733,
   "imagen": "texturas: espuma, tinta verde de matcha en agua, gotas, copa rosa, avena, fruta del dragon, labios con popote",
   "cámara": "macro quieta, cámara lenta en algunos chorros",
   "texto_en_pantalla": "[ hire her ]",
   "audio": "rap",
   "transicion_entrada": "corte"
  },
  {
   "n": 18,
   "inicio": 8.3,
   "fin": 8.867,
   "dur": 0.567,
   "imagen": "regresa el frappe del inicio (rima), crema de cacahuate, café con leche en remolino",
   "cámara": "macro quieta",
   "texto_en_pantalla": "[ hire her ]",
   "audio": "rap",
   "transicion_entrada": "corte"
  },
  {
   "n": 19,
   "inicio": 8.867,
   "fin": 9.767,
   "dur": 0.9,
   "imagen": "regresa el frappe del inicio (rima), crema de cacahuate, café con leche en remolino",
   "cámara": "macro quieta",
   "texto_en_pantalla": "[ hire her ]",
   "audio": "rap",
   "transicion_entrada": "corte"
  },
  {
   "n": 20,
   "inicio": 9.767,
   "fin": 10.467,
   "dur": 0.7,
   "imagen": "regresa el frappe del inicio (rima), crema de cacahuate, café con leche en remolino",
   "cámara": "macro quieta",
   "texto_en_pantalla": "[ hire her ]",
   "audio": "rap",
   "transicion_entrada": "corte"
  },
  {
   "n": 21,
   "inicio": 10.467,
   "fin": 11.067,
   "dur": 0.6,
   "imagen": "regresa el frappe del inicio (rima), crema de cacahuate, café con leche en remolino",
   "cámara": "macro quieta",
   "texto_en_pantalla": "[ hire her ]",
   "audio": "rap",
   "transicion_entrada": "corte"
  },
  {
   "n": 22,
   "inicio": 11.067,
   "fin": 12.378,
   "dur": 1.311,
   "imagen": "cierre: la creadora bebe con popote; el cuadro se encoge a tarjeta con esquinas redondeadas sobre negro",
   "cámara": "frontal, zoom out de la tarjeta",
   "texto_en_pantalla": "[ hire her ]",
   "audio": "rap hasta el final",
   "transicion_entrada": "corte + encogimiento"
  }
 ]
}
```
