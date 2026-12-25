---
name: ingenieria-inversa-video-a-skill
description: "Úsala cuando den un video de referencia (enlace o archivo) y pidan «editar exactamente así» o «crear skills para este estilo»: baja el video, lo mide cuadro por cuadro con analistas en paralelo, reconstruye las técnicas en el motor proedit y las guarda como skills en PRO EDITOR SKILLS. Solo visual."
---

# Ingeniería inversa de un video a skills

Convierte un video de referencia en (a) un análisis medido, (b) técnicas que funcionan en el motor de edición y (c) skills.

![De un video a su medición y a una edición nueva en el otro formato](ejemplo.jpg)

**Motor y repo.** El motor es `scripts/kit/proedit.py` de la skill `montaje-documental-hipercorte` (EDL JSON → MP4, con plugins en `scripts/kit/fx/`). Trabaja en una copia de esa carpeta `scripts/` como «repo» (o en el repo privado `ailabschool/pro-editor-skills`): ahí viven `kit/`, `examples/` y `references/`. En esta skill, `kit/...` quiere decir esa carpeta. Tiempo de pared medido en el primer caso (reel de 76 s): ~35 min.

## Pasos

0. **Herramientas**: `rea-video` (desarme automático: cortes, tipo de material, ritmo, cuadros clave; `rea-video --lang en decompose ref.mp4 -o rea`) y HyperFrames (`npm i hyperframes`; `npx hyperframes measure ...`, `diff`, `render`). Úsalas como segunda y tercera opinión junto a los analistas.
1. **Preparar** (2 min): `scripts/re_prepare.sh <url|archivo> <id>` baja el video, guarda `probe.txt`, saca hojas de contacto a 12 cuadros/s con el tiempo quemado (30 cuadros = 2.5 s por hoja) y una lista de cortes por detección de escena.
2. **Mirar tú 2–3 hojas** repartidas para saber qué pedir: qué recursos se ven, si hay texto, gráficos, pantallas partidas.
3. **Repartir analistas** (8–10 min, en paralelo): uno por cada 15 s de video, con `scripts/BRIEF-analista.md` y una línea de «pon atención a…» con lo que viste en ese tramo. Cada uno escribe `analysis/segN.md` con seis secciones: tabla de planos, catálogo de transiciones, subtítulo, gráficos, ritmo, reglas. Modelo fuerte: aquí se decide la precisión.
4. **Mientras tanto**: consigue material libre para la demo (un agente ligero) y revisa qué técnicas ya existen en `kit/EDL.md`.
5. **Resolver conflictos**: cuando dos analistas se contradicen, decide con píxeles (un cuadro a tamaño real), no por mayoría. Ejemplo real: uno dijo que el subtítulo se recentra; las posiciones medidas mostraron que las palabras nacen en su sitio final.
6. **Añadir al motor** solo lo que falta: una función por técnica, parámetros con los valores medidos como predeterminados, y su fila en `kit/EDL.md`.
7. **Demo**: un `build_edl.py` de 15–25 s con material libre y texto propio que use cada técnica nueva. Revisa con `--sheet` y `--still`; renderiza.
8. **Paridad escena por escena** (el paso que más sube el nivel, ~35 min): reparte el video en 6–8 tramos y lanza un agente por tramo con `scripts/BRIEF-paridad.md`. Cada uno reconstruye **cada escena** de su tramo con la misma duración en cuadros, encuadre, posiciones, curvas, color y transiciones, con contenido propio, en su plugin `kit/fx/<grupo>.py` (no tocan el núcleo; así trabajan en paralelo). Comparan lado a lado (original | suya) y además **miden** con HyperFrames:
   - `npx hyperframes measure look ref.mp4 --from A --to B --compare suyo.mp4 --compare-start 0` (brillo, contraste, saturación, calidez)
   - `npx hyperframes measure energy ref.mp4 suyo.mp4 --start A --yours-start 0 --seconds D` (¿se mueven en los mismos momentos?)
   - `npx hyperframes measure cuts suyo.mp4 --json` contra los cortes del original; `measure curve` para curvas; `measure ink` para tamaño y posición de texto.
   Cada escena queda IGUAL / CASI / FALTA en `references/<id>/escenas/<grupo>.md`. Las escenas difíciles de hacer en numpy (3D real con perspectiva, tipografía letra por letra, interfaces falsas) se arman en HyperFrames (HTML + CSS 3D + GSAP), se renderizan y entran al EDL como `src`.
8b. **Los dos formatos** (obligatorio antes de empaquetar): el reel se midió en un solo formato, pero la skill debe editar en 16:9 y en 9:16. En el plugin, todo tamaño va en fracción del lado corto (`PE.corto(W, H)`) o ajustado al ancho (`PE.fit_w`), el texto dentro de `PE.area_segura(W, H)` y la composición se ramifica con `PE.fmt(W, H)` (`"h"`, `"v"`, `"c"`) cuando hay que recolocar (lado a lado ↔ apilado, retículas). `build_edl.py` acepta `--formato 16:9|9:16` y deja en el ejemplo el EDL del formato que el reel no tenía (`edl_169.json` o `edl_916.json`). Mira una hoja de cuadros de cada formato: nada cortado, nada minúsculo, y el formato del reel idéntico a como quedó en la paridad. El `SKILL.md` lleva su sección «Formatos: 16:9 y 9:16».
8c. **Que cualquiera la reproduzca** (obligatorio antes de empaquetar): la skill tiene que dar el mismo resultado en otra máquina, no solo en la tuya.
   - Nada de rutas de tu máquina (`/home/...`) ni fuentes del sistema: las fuentes van en `kit/fonts` (o `kit/fonts/sis`, vía `PE.fsis("Nombre.ttf")`) y el material en `src/` del ejemplo, con rutas relativas.
   - Nada de `hash()` ni azar sin semilla: usa `PE.hash_estable(x)` o un generador con semilla fija. Dos corridas deben dar el mismo cuadro.
   - Si un clip no se puede redistribuir, escribe su `material.json` (ficha, segundo inicial, duración) para que `kit/material.py` lo traiga, y dilo en `CREDITS.md`.
   - Corre `python3 kit/verificar.py examples/<ejemplo> --crear` para guardar la huella (`esperado.json`) y luego prueba el paquete **en frío**: descomprímelo en una carpeta vacía, sigue solo lo que dice su `SKILL.md` y confirma que `verificar.py` termina en «Todo listo».
   - El `SKILL.md` abre con «Antes de usarla: para que te salga igual» (requisitos, material, verificación, tabla de fallas) y su descripción dice qué necesita.
9. **Síntesis**: `references/<id>/SINTESIS.md` (ficha, gramática, línea de tiempo, catálogo sin duplicados, paleta, ritmo, lo no medido) y los segmentos, sin nombres de personas ni marcas.
10. **Skills**: empaqueta el estilo nuevo como skill propia (`montaje-<estilo>`) con el mismo esqueleto que `montaje-documental-hipercorte`: `SKILL.md` con gramática, curva de ritmo, flujo y control de calidad; `references/` con catálogo de escenas y técnicas; `scripts/kit` con el motor y los plugins nuevos. Si las técnicas sirven a varios estilos, súmalas al motor compartido en vez de duplicarlas.
11. **Guardar**: commit al repo `ailabschool/pro-editor-skills` con el id de referencia en el mensaje.

## Qué se le pide medir a cada analista

- Cortes exactos por diferencia cuadro a cuadro; duración de cada plano en cuadros.
- Curvas de cámara: escala por cuadro, giro, desplazamiento.
- Colores en hex muestreados: sombra, medio, luz; viñeta (esquina contra centro).
- Retículas: columnas × filas, tamaño de loseta, orden y cuadros.
- Texto: altura en píxeles y % del alto, posición, peso, tracking, cuándo entra cada palabra.
- Cada transición descrita cuadro por cuadro y una receta en pseudocódigo.

## Reglas

- No guardes el video de referencia en el repo ni copies su texto, personas, marcas o logotipos.
- Lo que no se pudo medir se escribe como estimación, no como dato.
- Si el video es vertical, las hojas van a 10×3 (el script lo detecta).
- Audio fuera de alcance salvo que lo pidan.

## Archivos

- `scripts/re_prepare.sh` — descarga, sondeo, hojas de contacto y cortes.
- `scripts/BRIEF-analista.md` — encargo para cada analista (cambia las rutas y la descripción de una línea del video).
- `scripts/BRIEF-paridad.md` — encargo para los agentes de paridad escena por escena (sustituye `<trabajo>`, `<repo>`, `<material>`, `<hyperframes>`).
