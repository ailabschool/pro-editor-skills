# F5-vida-vivida · DRsQrf2lAp9
- Enlace: https://www.instagram.com/reel/DRsQrf2lAp9/
- Nota del encargo: varias mujeres, momentos de vida, foto grupal
- Duración: None s · Vistas: None · Likes: 656

## Diagnóstico


- Enlace: https://www.instagram.com/reel/DRsQrf2lAp9/ · nota del encargo: varias mujeres, momentos de vida, foto grupal
- Duración 58.8 s · 1080x1920 · 30 fps · formato: 9:16
- Planos: 53 · duración media 1.11 s · mediana 1.10 s · tempo detectado ~140 bpm

## Estructura
- **Gancho 0-3 s:** Abre con la foto grupal (comunidad) y la voz arranca con 'es para la mujer que...'.
- **Desarrollo:** Anafora en la voz ('para la mujer que...') mientras pasan 50 planos de ~1.1 s de vida cotidiana con el producto puesto.
- **Remate / cierre:** La voz termina en 'si te suena a ti, es para ti' y la imagen cierra en la foto grupal de pie (sujetalibros con el inicio).

## Texto
Sin texto en pantalla: todo lo carga la voz.

## Imagen
Paleta monocroma de producto (terracota, chocolate, oxido) en todas las escenas; luz de día dura australiana, cielos azules; sin grano.

## Sonido
Voz en off femenina continua (manifiesto) + música suave debajo. Cortes cada ~1.07 s sin rejilla. Cortes vs golpes (medición propia): 37 % a <=80 ms de un golpe (azar 37 %); 65 % si se cuenta medio golpe (azar ~74 %).

## Por qué funciona
Retrata a la clienta como protagonista: se comparte entre amigas que se reconocen ('somos nosotras').

## Qué se puede copiar y qué no
Copiable: foto grupal de apertura y cierre, voz con anáfora, paleta de color única. No copiar: texto del manifiesto ni marca.

Archivos: `edl.json` (planos), `techniques.json` (técnicas reutilizables). Análisis de ritmo hecho con `beats.py` de la skill `reel-vida-vivida-montaje`.

## Técnicas

```json
{
 "video": "DRsQrf2lAp9",
 "familia": "F5",
 "techniques": [
  {
   "nombre": "foto grupal sujetalibros",
   "categoria": "estructura",
   "t_inicio": 0,
   "t_fin": 58.8,
   "descripcion": "Misma comunidad al inicio y al final.",
   "como_replicar": "Plano 1 y plano final = foto grupal; el final dura 1.5-2.5 s.",
   "copiable": true
  },
  {
   "nombre": "voz con anáfora",
   "categoria": "sonido",
   "t_inicio": 0,
   "t_fin": 58.8,
   "descripcion": "Cada frase empieza igual ('para la mujer que...').",
   "como_replicar": "Guion de 6-10 frases con la misma entrada; voz -16 LUFS sobre música con ducking 6-8 dB.",
   "copiable": true
  },
  {
   "nombre": "paleta de producto",
   "categoria": "color",
   "t_inicio": 0,
   "t_fin": 58.8,
   "descripcion": "Todo el material comparte 2-3 colores del producto.",
   "como_replicar": "Elegir tomas donde el color dominante sea el del producto; no corregir a otro tono.",
   "copiable": true
  },
  {
   "nombre": "detalle de logo como respiro",
   "categoria": "imagen",
   "t_inicio": 15.0,
   "t_fin": 16.0,
   "descripcion": "Un plano macro del logo a mitad del video.",
   "como_replicar": "1 plano de 1 s hacia el 25-30 %.",
   "copiable": true
  }
 ]
}
```

## EDL

```json
{
 "video": "DRsQrf2lAp9",
 "duracion_s": 58.77,
 "resolucion": "1080x1920",
 "fps": 30.0,
 "formato": "9:16",
 "tempo_bpm_detectado": 139.5,
 "nota": "Cortes detectados por diferencia de cuadros (umbral adaptativo) y revisados en hoja de contacto; las descripciones se agrupan por tramo. Algunos 'planos' pueden ser cambios de texto o de encuadre dentro de la misma toma.",
 "planos": [
  {
   "n": 1,
   "inicio": 0.0,
   "fin": 0.067,
   "dur": 0.067,
   "imagen": "foto grupal: cinco mujeres con el mismo conjunto sentadas, rien",
   "cámara": "quieta",
   "texto_en_pantalla": null,
   "audio": "voz femenina tipo manifiesto + música suave",
   "transicion_entrada": "inicio"
  },
  {
   "n": 2,
   "inicio": 0.067,
   "fin": 1.633,
   "dur": 1.566,
   "imagen": "foto grupal: cinco mujeres con el mismo conjunto sentadas, rien",
   "cámara": "quieta",
   "texto_en_pantalla": null,
   "audio": "voz femenina tipo manifiesto + música suave",
   "transicion_entrada": "corte"
  },
  {
   "n": 3,
   "inicio": 1.633,
   "fin": 3.133,
   "dur": 1.5,
   "imagen": "momentos de vida: café, carriola, cruce peatonal, laptop, playa, caminar con amigas",
   "cámara": "handheld y tripie, luz de día",
   "texto_en_pantalla": null,
   "audio": "voz manifiesto",
   "transicion_entrada": "corte"
  },
  {
   "n": 4,
   "inicio": 3.133,
   "fin": 4.633,
   "dur": 1.5,
   "imagen": "momentos de vida: café, carriola, cruce peatonal, laptop, playa, caminar con amigas",
   "cámara": "handheld y tripie, luz de día",
   "texto_en_pantalla": null,
   "audio": "voz manifiesto",
   "transicion_entrada": "corte"
  },
  {
   "n": 5,
   "inicio": 4.633,
   "fin": 6.133,
   "dur": 1.5,
   "imagen": "momentos de vida: café, carriola, cruce peatonal, laptop, playa, caminar con amigas",
   "cámara": "handheld y tripie, luz de día",
   "texto_en_pantalla": null,
   "audio": "voz manifiesto",
   "transicion_entrada": "corte"
  },
  {
   "n": 6,
   "inicio": 6.133,
   "fin": 7.333,
   "dur": 1.2,
   "imagen": "momentos de vida: café, carriola, cruce peatonal, laptop, playa, caminar con amigas",
   "cámara": "handheld y tripie, luz de día",
   "texto_en_pantalla": null,
   "audio": "voz manifiesto",
   "transicion_entrada": "corte"
  },
  {
   "n": 7,
   "inicio": 7.333,
   "fin": 8.633,
   "dur": 1.3,
   "imagen": "momentos de vida: café, carriola, cruce peatonal, laptop, playa, caminar con amigas",
   "cámara": "handheld y tripie, luz de día",
   "texto_en_pantalla": null,
   "audio": "voz manifiesto",
   "transicion_entrada": "corte"
  },
  {
   "n": 8,
   "inicio": 8.633,
   "fin": 9.633,
   "dur": 1.0,
   "imagen": "momentos de vida: café, carriola, cruce peatonal, laptop, playa, caminar con amigas",
   "cámara": "handheld y tripie, luz de día",
   "texto_en_pantalla": null,
   "audio": "voz manifiesto",
   "transicion_entrada": "corte"
  },
  {
   "n": 9,
   "inicio": 9.633,
   "fin": 11.133,
   "dur": 1.5,
   "imagen": "momentos de vida: café, carriola, cruce peatonal, laptop, playa, caminar con amigas",
   "cámara": "handheld y tripie, luz de día",
   "texto_en_pantalla": null,
   "audio": "voz manifiesto",
   "transicion_entrada": "corte"
  },
  {
   "n": 10,
   "inicio": 11.133,
   "fin": 12.333,
   "dur": 1.2,
   "imagen": "momentos de vida: café, carriola, cruce peatonal, laptop, playa, caminar con amigas",
   "cámara": "handheld y tripie, luz de día",
   "texto_en_pantalla": null,
   "audio": "voz manifiesto",
   "transicion_entrada": "corte"
  },
  {
   "n": 11,
   "inicio": 12.333,
   "fin": 13.633,
   "dur": 1.3,
   "imagen": "momentos de vida: café, carriola, cruce peatonal, laptop, playa, caminar con amigas",
   "cámara": "handheld y tripie, luz de día",
   "texto_en_pantalla": null,
   "audio": "voz manifiesto",
   "transicion_entrada": "corte"
  },
  {
   "n": 12,
   "inicio": 13.633,
   "fin": 14.833,
   "dur": 1.2,
   "imagen": "momentos de vida: café, carriola, cruce peatonal, laptop, playa, caminar con amigas",
   "cámara": "handheld y tripie, luz de día",
   "texto_en_pantalla": null,
   "audio": "voz manifiesto",
   "transicion_entrada": "corte"
  },
  {
   "n": 13,
   "inicio": 14.833,
   "fin": 15.867,
   "dur": 1.034,
   "imagen": "detalle del logo en el tapete, pesas, estiramiento, jugo verde, dunas, grupo bailando",
   "cámara": "handheld",
   "texto_en_pantalla": null,
   "audio": "voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 14,
   "inicio": 15.867,
   "fin": 17.2,
   "dur": 1.333,
   "imagen": "detalle del logo en el tapete, pesas, estiramiento, jugo verde, dunas, grupo bailando",
   "cámara": "handheld",
   "texto_en_pantalla": null,
   "audio": "voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 15,
   "inicio": 17.2,
   "fin": 18.4,
   "dur": 1.2,
   "imagen": "detalle del logo en el tapete, pesas, estiramiento, jugo verde, dunas, grupo bailando",
   "cámara": "handheld",
   "texto_en_pantalla": null,
   "audio": "voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 16,
   "inicio": 18.4,
   "fin": 19.5,
   "dur": 1.1,
   "imagen": "detalle del logo en el tapete, pesas, estiramiento, jugo verde, dunas, grupo bailando",
   "cámara": "handheld",
   "texto_en_pantalla": null,
   "audio": "voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 17,
   "inicio": 19.5,
   "fin": 20.5,
   "dur": 1.0,
   "imagen": "detalle del logo en el tapete, pesas, estiramiento, jugo verde, dunas, grupo bailando",
   "cámara": "handheld",
   "texto_en_pantalla": null,
   "audio": "voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 18,
   "inicio": 20.5,
   "fin": 22.2,
   "dur": 1.7,
   "imagen": "detalle del logo en el tapete, pesas, estiramiento, jugo verde, dunas, grupo bailando",
   "cámara": "handheld",
   "texto_en_pantalla": null,
   "audio": "voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 19,
   "inicio": 22.2,
   "fin": 23.3,
   "dur": 1.1,
   "imagen": "detalle del logo en el tapete, pesas, estiramiento, jugo verde, dunas, grupo bailando",
   "cámara": "handheld",
   "texto_en_pantalla": null,
   "audio": "voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 20,
   "inicio": 23.3,
   "fin": 24.4,
   "dur": 1.1,
   "imagen": "detalle del logo en el tapete, pesas, estiramiento, jugo verde, dunas, grupo bailando",
   "cámara": "handheld",
   "texto_en_pantalla": null,
   "audio": "voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 21,
   "inicio": 24.4,
   "fin": 25.6,
   "dur": 1.2,
   "imagen": "detalle del logo en el tapete, pesas, estiramiento, jugo verde, dunas, grupo bailando",
   "cámara": "handheld",
   "texto_en_pantalla": null,
   "audio": "voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 22,
   "inicio": 25.6,
   "fin": 26.6,
   "dur": 1.0,
   "imagen": "detalle del logo en el tapete, pesas, estiramiento, jugo verde, dunas, grupo bailando",
   "cámara": "handheld",
   "texto_en_pantalla": null,
   "audio": "voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 23,
   "inicio": 26.6,
   "fin": 27.6,
   "dur": 1.0,
   "imagen": "detalle del logo en el tapete, pesas, estiramiento, jugo verde, dunas, grupo bailando",
   "cámara": "handheld",
   "texto_en_pantalla": null,
   "audio": "voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 24,
   "inicio": 27.6,
   "fin": 28.633,
   "dur": 1.033,
   "imagen": "detalle del logo en el tapete, pesas, estiramiento, jugo verde, dunas, grupo bailando",
   "cámara": "handheld",
   "texto_en_pantalla": null,
   "audio": "voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 25,
   "inicio": 28.633,
   "fin": 29.533,
   "dur": 0.9,
   "imagen": "detalle del logo en el tapete, pesas, estiramiento, jugo verde, dunas, grupo bailando",
   "cámara": "handheld",
   "texto_en_pantalla": null,
   "audio": "voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 26,
   "inicio": 29.533,
   "fin": 30.033,
   "dur": 0.5,
   "imagen": "detalle del logo en el tapete, pesas, estiramiento, jugo verde, dunas, grupo bailando",
   "cámara": "handheld",
   "texto_en_pantalla": null,
   "audio": "voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 27,
   "inicio": 30.033,
   "fin": 31.033,
   "dur": 1.0,
   "imagen": "más momentos: parque, playa, comida, pilates en grupo, llamadas, perro, carriola",
   "cámara": "handheld",
   "texto_en_pantalla": null,
   "audio": "voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 28,
   "inicio": 31.033,
   "fin": 32.167,
   "dur": 1.134,
   "imagen": "más momentos: parque, playa, comida, pilates en grupo, llamadas, perro, carriola",
   "cámara": "handheld",
   "texto_en_pantalla": null,
   "audio": "voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 29,
   "inicio": 32.167,
   "fin": 33.167,
   "dur": 1.0,
   "imagen": "más momentos: parque, playa, comida, pilates en grupo, llamadas, perro, carriola",
   "cámara": "handheld",
   "texto_en_pantalla": null,
   "audio": "voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 30,
   "inicio": 33.167,
   "fin": 34.267,
   "dur": 1.1,
   "imagen": "más momentos: parque, playa, comida, pilates en grupo, llamadas, perro, carriola",
   "cámara": "handheld",
   "texto_en_pantalla": null,
   "audio": "voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 31,
   "inicio": 34.267,
   "fin": 35.267,
   "dur": 1.0,
   "imagen": "más momentos: parque, playa, comida, pilates en grupo, llamadas, perro, carriola",
   "cámara": "handheld",
   "texto_en_pantalla": null,
   "audio": "voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 32,
   "inicio": 35.267,
   "fin": 36.267,
   "dur": 1.0,
   "imagen": "más momentos: parque, playa, comida, pilates en grupo, llamadas, perro, carriola",
   "cámara": "handheld",
   "texto_en_pantalla": null,
   "audio": "voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 33,
   "inicio": 36.267,
   "fin": 37.267,
   "dur": 1.0,
   "imagen": "más momentos: parque, playa, comida, pilates en grupo, llamadas, perro, carriola",
   "cámara": "handheld",
   "texto_en_pantalla": null,
   "audio": "voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 34,
   "inicio": 37.267,
   "fin": 38.367,
   "dur": 1.1,
   "imagen": "más momentos: parque, playa, comida, pilates en grupo, llamadas, perro, carriola",
   "cámara": "handheld",
   "texto_en_pantalla": null,
   "audio": "voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 35,
   "inicio": 38.367,
   "fin": 39.467,
   "dur": 1.1,
   "imagen": "más momentos: parque, playa, comida, pilates en grupo, llamadas, perro, carriola",
   "cámara": "handheld",
   "texto_en_pantalla": null,
   "audio": "voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 36,
   "inicio": 39.467,
   "fin": 40.467,
   "dur": 1.0,
   "imagen": "más momentos: parque, playa, comida, pilates en grupo, llamadas, perro, carriola",
   "cámara": "handheld",
   "texto_en_pantalla": null,
   "audio": "voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 37,
   "inicio": 40.467,
   "fin": 41.733,
   "dur": 1.266,
   "imagen": "más momentos: parque, playa, comida, pilates en grupo, llamadas, perro, carriola",
   "cámara": "handheld",
   "texto_en_pantalla": null,
   "audio": "voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 38,
   "inicio": 41.733,
   "fin": 42.933,
   "dur": 1.2,
   "imagen": "más momentos: parque, playa, comida, pilates en grupo, llamadas, perro, carriola",
   "cámara": "handheld",
   "texto_en_pantalla": null,
   "audio": "voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 39,
   "inicio": 42.933,
   "fin": 43.933,
   "dur": 1.0,
   "imagen": "más momentos: parque, playa, comida, pilates en grupo, llamadas, perro, carriola",
   "cámara": "handheld",
   "texto_en_pantalla": null,
   "audio": "voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 40,
   "inicio": 43.933,
   "fin": 44.933,
   "dur": 1.0,
   "imagen": "más momentos: parque, playa, comida, pilates en grupo, llamadas, perro, carriola",
   "cámara": "handheld",
   "texto_en_pantalla": null,
   "audio": "voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 41,
   "inicio": 44.933,
   "fin": 45.933,
   "dur": 1.0,
   "imagen": "más momentos: parque, playa, comida, pilates en grupo, llamadas, perro, carriola",
   "cámara": "handheld",
   "texto_en_pantalla": null,
   "audio": "voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 42,
   "inicio": 45.933,
   "fin": 46.933,
   "dur": 1.0,
   "imagen": "más momentos: parque, playa, comida, pilates en grupo, llamadas, perro, carriola",
   "cámara": "handheld",
   "texto_en_pantalla": null,
   "audio": "voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 43,
   "inicio": 46.933,
   "fin": 47.933,
   "dur": 1.0,
   "imagen": "más momentos: parque, playa, comida, pilates en grupo, llamadas, perro, carriola",
   "cámara": "handheld",
   "texto_en_pantalla": null,
   "audio": "voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 44,
   "inicio": 47.933,
   "fin": 49.067,
   "dur": 1.134,
   "imagen": "más momentos: parque, playa, comida, pilates en grupo, llamadas, perro, carriola",
   "cámara": "handheld",
   "texto_en_pantalla": null,
   "audio": "voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 45,
   "inicio": 49.067,
   "fin": 50.167,
   "dur": 1.1,
   "imagen": "más momentos: parque, playa, comida, pilates en grupo, llamadas, perro, carriola",
   "cámara": "handheld",
   "texto_en_pantalla": null,
   "audio": "voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 46,
   "inicio": 50.167,
   "fin": 51.167,
   "dur": 1.0,
   "imagen": "más momentos: parque, playa, comida, pilates en grupo, llamadas, perro, carriola",
   "cámara": "handheld",
   "texto_en_pantalla": null,
   "audio": "voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 47,
   "inicio": 51.167,
   "fin": 52.267,
   "dur": 1.1,
   "imagen": "más momentos: parque, playa, comida, pilates en grupo, llamadas, perro, carriola",
   "cámara": "handheld",
   "texto_en_pantalla": null,
   "audio": "voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 48,
   "inicio": 52.267,
   "fin": 53.233,
   "dur": 0.966,
   "imagen": "más momentos: parque, playa, comida, pilates en grupo, llamadas, perro, carriola",
   "cámara": "handheld",
   "texto_en_pantalla": null,
   "audio": "voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 49,
   "inicio": 53.233,
   "fin": 54.233,
   "dur": 1.0,
   "imagen": "más momentos: parque, playa, comida, pilates en grupo, llamadas, perro, carriola",
   "cámara": "handheld",
   "texto_en_pantalla": null,
   "audio": "voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 50,
   "inicio": 54.233,
   "fin": 55.433,
   "dur": 1.2,
   "imagen": "más momentos: parque, playa, comida, pilates en grupo, llamadas, perro, carriola",
   "cámara": "handheld",
   "texto_en_pantalla": null,
   "audio": "voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 51,
   "inicio": 55.433,
   "fin": 56.433,
   "dur": 1.0,
   "imagen": "más momentos: parque, playa, comida, pilates en grupo, llamadas, perro, carriola",
   "cámara": "handheld",
   "texto_en_pantalla": null,
   "audio": "voz",
   "transicion_entrada": "corte"
  },
  {
   "n": 52,
   "inicio": 56.433,
   "fin": 57.433,
   "dur": 1.0,
   "imagen": "foto grupal final de pie: las cinco mujeres",
   "cámara": "quieta",
   "texto_en_pantalla": null,
   "audio": "voz cierra con la frase de marca",
   "transicion_entrada": "corte"
  },
  {
   "n": 53,
   "inicio": 57.433,
   "fin": 58.771,
   "dur": 1.338,
   "imagen": "foto grupal final de pie: las cinco mujeres",
   "cámara": "quieta",
   "texto_en_pantalla": null,
   "audio": "voz cierra con la frase de marca",
   "transicion_entrada": "corte"
  }
 ]
}
```
