---
name: reels-motivacionales
description: Úsala al empezar cualquier reel motivacional, inspiracional o de frase (o un comercial corto de ritmo) para elegir el formato y cargar la skill de producción, el guion y la búsqueda de material.
---

# Reels motivacionales: por dónde empezar

![Un cuadro de cada familia de reel motivacional, con el nombre de su skill](ejemplo.jpg)

1. Escribe primero el texto con `guion-reels-motivacionales`: gancho de 0–3 s, reenganche, identificable → compartible y la estructura de 5 pasos.
2. Elige el estilo con la tabla y carga su skill; define también si sale vertical (9:16) u horizontal (16:9). Cada una trae plantilla por código, receta de sonido (−14 LUFS, pico ≤ −1 dBTP), QA y entrega sin metadatos.
3. Consigue el material con `referencias/busqueda-material.md` de esa skill. Para correr todas sus búsquedas de un jalón: `python3 scripts/buscar_material.py --lote plantillas/busquedas_material.json --salida material/candidatos`.

| Si piden… | Carga |
|---|---|
| imagen casi quieta con una frase corta, luz moteada, agua, atardecer, Super 8, banda entre barras, marco | `reel-imagen-quieta-frase` |
| efecto «just start»: una palabra fija y otra que cambia en el pulso, clic, remate centrado; silueta negra sobre color | `efecto-just-start` |
| la frase es la imagen: serif sobre pared de color, texto escalonado, palabra por palabra con voz, collage 3×3, díptico | `reel-texto-es-la-imagen` |
| ensayo con voz en off, texto que cambia de layout en cada frase, insertos (tarjeta, círculo, sticker), VHS, marca o producto integrado | `reel-ensayo-mixed-media` |
| símbolo al centro (hilo, círculo, espiral, latte art) que lleva por match cut a un logo u objeto | `reel-simbolo-match-cut` |
| pieza semanal de una comunidad, serie numerada, figura hecha de palabras en una nebulosa, tarjetita del día | `reel-ritual-comunidad` |
| montaje de vida vivida, recap del año, vlog, «film your life», día con horas, cortado al golpe de una canción | `reel-vida-vivida-montaje` |
| flat lay o producto cenital sobre color sólido, objetos que entran uno a uno | `reel-flat-lay-producto` |
| animación ilustrada 2D: boceto que pasa a óleo, doodle, personaje luminoso, texto manuscrito | `reel-animacion-ilustrada` |
| comercial deportivo o de gym: cortes al beat, flashes, split screen, match cuts de movimiento, tagline | `comercial-deportivo-ritmo` |
| solo el guion o el texto en pantalla | `guion-reels-motivacionales` |

## Reglas fijas

- Formato: pregunta dónde se va a publicar, o dedúcelo. Reels, TikTok, Shorts o «para el cel» = vertical 9:16 (1080×1920), que es el valor por defecto; YouTube, pantalla, proyección, curso o «horizontal» = 16:9 (1920×1080). Pásalo a la skill de producción con su `--formato 16:9` (cada una lo explica en «Formatos: 9:16 y 16:9») y al guion como `"formato"`. Las dos versiones se rinden por separado: la composición se rehace, no se recorta ni se mete en una caja.
- Material: propio, generado por código o libre (dominio público, CC0, CC BY con crédito en `assets/CREDITOS.md`). Nunca fotogramas de películas, letras de canciones, marcas o personajes de terceros.
- Voz: si el proyecto ya tiene una toma de voz, se reutiliza. No se gastan créditos de voz dos veces en la misma locución.
- Antes de entregar: mira la cuadrícula de control y 6 a 8 cuadros sueltos, mide LUFS y pico, y quita los metadatos.
