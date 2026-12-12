---
name: pro-editor-router
description: Úsala al empezar cualquier edición de video por código que deba verse como la de un editor profesional (reels, documentales cortos, explicativos de corte rápido), para elegir el estilo y cargar las skills de técnica del repo PRO EDITOR SKILLS.
---

# Pro Editor: por dónde empezar

1. **¿Hay un video de referencia nuevo?** Carga `ingenieria-inversa-video-a-skill` y conviértelo en skills antes de editar.
2. **¿El pedido se parece a un estilo ya medido?** Carga la skill de estilo; ella dice qué técnicas usar.
3. **¿Solo falta una técnica?** Carga la skill de técnica.

| Si piden… | Carga |
|---|---|
| editar un video completo con este montaje (todo en uno, instalable) | `montaje-documental-hipercorte` |
| siluetas, ojos, manos o caminantes rellenos de texturas fractales que cambian cada cuadro (estilo «relleno fractal», ref. DdRkI5hMu64) | `montaje-relleno-fractal` |
| collage sobre papel crema: fotos y video en marcos que cambian por corte, letra a mano, garabatos, recortes rasgados, personajes de papel (ref. DfsWa0dpXb5) | `montaje-collage-papel` |
| «como el reel de la carrera de la IA», documental de corte rápido con archivo, texto mínimo al centro, 16:9 o 9:16 | `edit-documental-hipercorte` |
| subtítulo de una línea que se arma palabra por palabra | `subtitulo-acumulativo-centrado` |
| destellos, negativos, losetas, empujes, pixelado, disolvencias | `transiciones-de-impacto` |
| color por plano, duotonos, viñeta, acabado | `look-duotono-por-plano` |
| mover cámara sobre fotos, capturas o documentos; tarjetas; pantalla partida | `camara-virtual-y-tarjetas` |
| contador, fechas gigantes, logotipo que se construye, HUD, barras, cierre | `graficos-contador-marca-datos` |
| una escena concreta: campo 3D de fórmulas, tarjeta CRT, zambullida, túnel con tarjetas, split-flap, símbolo que gira, pantalla virtual 3D, muro de tarjetas, muro duotono con recortes, match cut de círculos, tarjeta con esquinas, HUD, tablero | `escenas-hipercorte-catalogo` |
| reel motivacional: imagen casi quieta con una frase, grano, banda entre barras, Super 8 | `reel-imagen-quieta-frase` |
| efecto «just start»: una palabra fija y otra que cambia en el pulso, remate centrado; silueta sobre color | `efecto-just-start` |
| la frase es la imagen: tipografía editorial, palabra por palabra con voz, collage 3×3, díptico | `reel-texto-es-la-imagen` |
| ensayo con voz en off, texto palabra por palabra que cambia de layout en cada frase, insertos (tarjeta inclinada, círculo, sticker, estampilla), VHS, marca o producto integrado; también ensayo vertical con subtítulo y palabra gótica | `reel-ensayo-mixed-media` |
| símbolo al centro que lleva por match cut a un logo u objeto (hilo, círculo, latte art) | `reel-simbolo-match-cut` |
| pieza recurrente de una comunidad, serie numerada, figura hecha de palabras | `reel-ritual-comunidad` |
| montaje de vida vivida, recap, vlog, film your life, cortado al golpe de una canción | `reel-vida-vivida-montaje` |
| flat lay o producto cenital sobre color sólido | `reel-flat-lay-producto` |
| animación ilustrada 2D: boceto que pasa a óleo, doodle, personaje luminoso, texto manuscrito | `reel-animacion-ilustrada` |
| comercial deportivo o de gym de ritmo: cortes al beat, flashes, split, tagline | `comercial-deportivo-ritmo` |
| guion o texto en pantalla de cualquier reel motivacional | `guion-reels-motivacionales` |
| dónde buscar imágenes, pinturas o video libres para un reel motivacional (Commons, Internet Archive, museos, NASA) | la guía `referencias/busqueda-material.md` de la skill del formato, o el índice `references/motivacionales/BUSQUEDA-MATERIAL.md` |

## Estilos medidos

| Id de referencia | Estilo | Skill | Análisis |
|---|---|---|---|
| `DgseSddIpQy` | Documental de hipercorte, 16:9, 75.7 s, 137 planos | `edit-documental-hipercorte` | `references/DgseSddIpQy/SINTESIS.md` |
| `motivacionales` (84 reels) | 9 familias de reels motivacionales + anexo de guion | las 11 de la tabla de arriba, de `reel-imagen-quieta-frase` a `guion-reels-motivacionales` | `references/motivacionales/README.md` |

Al añadir un estilo, agrega su fila aquí.

## Reglas fijas

- Las skills de videos motivacionales son la excepción: cada una edita con sus propias `plantillas/` y `scripts/` y trae su receta de sonido.
- Se edita con `kit/proedit.py` y un EDL (`kit/EDL.md`). Si una técnica no existe en el motor, se añade al motor y a su skill; no se resuelve con un script suelto.
- Antes de enseñar nada: hoja de contacto (`--sheet`) y 6–8 cuadros a tamaño real (`--still`).
- Paridad con números: HyperFrames `measure energy` (mismo movimiento en los mismos cuadros) y `measure look` (contraste, saturación) contra la referencia.
- El material decide el nivel final: fotos y video reales en HD. Lo dibujado por código o el archivo de 480p dejan la escena en «casi».
- No se copian personas, marcas, logotipos ni textos del video de referencia.
