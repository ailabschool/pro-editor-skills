# motivational-videos-production

Plugin de AI Lab School con 12 skills para producir reels motivacionales por código (Python + ffmpeg). Salen de la ingeniería inversa de 84 reels de referencia agrupados en 9 familias.

| Skill | Para qué |
|---|---|
| `reels-motivacionales` | Entrada: elige el formato y dice qué skills cargar. |
| `guion-reels-motivacionales` | Guion y texto en pantalla de cualquier familia, con verificador. |
| `reel-imagen-quieta-frase` | Imagen casi quieta + frase breve (13 presets, 9 looks de película). |
| `efecto-just-start` | Palabra que cambia en el pulso, clic y remate; variante silueta. |
| `reel-texto-es-la-imagen` | Tipografía editorial como imagen; palabra por palabra con voz. |
| `reel-ensayo-mixed-media` | Ensayo con voz, 15 layouts que rotan, insertos, VHS, marca integrada. |
| `reel-simbolo-match-cut` | Símbolo al centro alineado por código hasta un match cut al logo. |
| `reel-ritual-comunidad` | Pieza semanal numerada; figura de palabras en una nebulosa. |
| `reel-vida-vivida-montaje` | Montaje con material propio cortado al golpe de cualquier canción. |
| `reel-flat-lay-producto` | Cenital sobre color sólido con objetos que entran uno a uno. |
| `reel-animacion-ilustrada` | Animación 2D por código: boceto a óleo, doodle, personaje luminoso. |
| `comercial-deportivo-ritmo` | Comercial de ritmo: cortes al beat, flashes, split, tagline. |

**Vertical y horizontal:** todas producen 9:16 (1080×1920, valor por defecto) y 16:9 (1920×1080). El formato se pide con `--formato 16:9` en el script de cada skill (o con su clave en el JSON) y la composición se rehace para ese cuadro: texto del mismo tamaño respecto al lado corto, bloques que pasan de apilados a lado a lado, retículas que se acuestan. Cada SKILL.md lo detalla en «Formatos: 9:16 y 16:9»; `reels-motivacionales` pregunta o deduce el formato antes de producir.

Cada skill de video trae `referencias/busqueda-material.md` (qué material pide cada escena, búsquedas listas para Wikimedia Commons, Internet Archive, museos, NASA y Library of Congress, un prompt para un agente y las reglas de licencia) y `scripts/buscar_material.py` para correr esas búsquedas.

**Instalar en Claude Code:**

```
/plugin marketplace add ailabschool/pro-editor-skills
/plugin install motivational-videos-production@ailabschool-pro-editor
```

En la app de Claude: sube el archivo `.plugin` o instálalo desde el chat.

**Requisitos:** Python 3.10+, ffmpeg, numpy, Pillow y OpenCV. Algunas skills usan además faster-whisper (transcripción), rembg o mediapipe (recortar al sujeto); cada SKILL.md dice cuáles.

**Ejemplos visuales y análisis de las referencias:** están en el repo [ailabschool/pro-editor-skills](https://github.com/ailabschool/pro-editor-skills), en `skills/<skill>/ejemplos/` y `references/motivacionales/`. No van dentro del plugin para que pese menos.
