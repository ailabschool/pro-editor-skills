---
name: siluetas-alto-contraste
description: Úsala para editar por código un «edit» de siluetas en alto contraste: blanco y negro 1‑bit con punteado y resplandor, cortes de 6–16 cuadros, sacudidas, contador y letreros en franja horizontal; o la silueta negra sobre rojo que alterna con el plano a color, con máscara que barre y sol.
---

# Siluetas de alto contraste

Dos técnicas del mismo tipo de «edit» estilizado, medidas en dos referencias y reconstruidas con el motor `proedit`. Solo visual.

- **A · Edit 1‑bit** (reel de 8.9 s medido cuadro a cuadro): todo es blanco puro o negro puro; los grises se vuelven punteado; los
  blancos brillan; los cortes van al ritmo; la imagen vive en una franja horizontal dentro del cuadro vertical.
- **B · Silueta roja** (tutorial de CapCut): un sólido rojo multiplicado sobre el plano, la persona recortada y llevada a negro con la
  curva, y el corte alterna rápido entre el plano a color y la silueta; a veces una máscara revela la silueta por partes; un sol detrás.

La reconstrucción de A mide en HyperFrames **r = 0.946 con desfase 0**, luma 0.98 y contraste 1.00 contra el original.

## Qué hay en la skill
- `scripts/kit/proedit.py` — motor (EDL JSON → MP4). Referencia: `references/EDL.md`.
- `scripts/kit/fx/sa_siluetas_contraste.py` — plugin con todas las escenas `sa_*`.
- `scripts/examples/siluetas_contraste/` — `build_edl.py` (edit 1‑bit completo, 223 cuadros a 25 fps), `build_edl_roja.py`
  (demo de silueta roja de 6 s; con `ailab` sale la versión de marca), `hacer_matte.py`, `src/` (archivo de dominio público, 1.8 MB), `CREDITS.md`.
- `scripts/models/selfie_segmenter.tflite` — recorte de persona (MediaPipe).
- `references/analisis.md` y `escenas.md` (mediciones y ficha por técnica de A), `notas_tutorial.md` (pasos y valores de B).

## Reglas medidas — A · Edit 1‑bit
1. **Franja**: la imagen ocupa y = 31.7 %–68.3 % del alto (1080×704 en 1080×1920, ≈ 3:2). Arriba y abajo, negro puro. Sin texto.
2. **Umbral**: 38 % de negro puro y 31 % de blanco puro en promedio; el resto es punteado de ~1 px, no gris liso. El punteado es
   fijo (no hierve). Nunca dejes un plano en gris medio: cada plano se decide «casi negro» o «casi blanco».
3. **Contraste entre planos**: alterna planos oscuros (60–77 % negro) con planos claros (45–96 % blanco). El golpe del corte viene de ahí.
4. **Resplandor**: halo de 2.8 % del ancho solo alrededor de lo blanco; el halo también se puntea.
5. **Ritmo**: cortes secos. Arranque con planos de 12–17 cuadros (0.5–0.7 s a 25 fps); después ráfaga de 6–8 cuadros (0.24–0.32 s)
   con uno o dos respiros de 9–14. Media: 9.3 cuadros. Nada de disolvencias.
6. **Un cuadro = una imagen** en los momentos de alarma: letreros que se multiplican (7 cuadros, 7 acomodos), dígitos del contador
   que cambian cada cuadro, estrobo cuadro sí / cuadro no.
7. **Sacudida**: los planos quietos están quietos (0 px). El movimiento es a pasos: 1.5–2 px cada 2–3 cuadros, ±1–3 px por cuadro en
   el contador, y un golpe de 52 px vertical + 41 px horizontal que regresa en 2 pasos. No uses sacudida continua en todo.
8. **Bucle**: el último cuadro repite el primero (tarjeta blanca).

## Reglas medidas — B · Silueta roja
1. Capas, de abajo hacia arriba: plano a color → sólido rojo (#e60000, opacidad 100, mezcla que multiplica) → la misma toma con el
   fondo quitado y la curva bajada a (255, 0): persona negra pura.
2. **Alternancia**: piezas de ~0.17 s (4 cuadros a 24 fps) en ráfagas de 3–5 cambios; entre ráfagas, tramos de 1–3.5 s en un solo estado.
3. **Máscara**: franja vertical del 15–20 % del ancho, rectángulo de ~60 % × 20 % que crece, o borde lineal que barre; la silueta
   solo aparece dentro de la máscara y el resto sigue a color.
4. **Sol**: círculo de ~15 % del ancho detrás de la persona (nunca encima), arriba a un lado.
5. El sujeto necesita un contorno legible (perfil, brazos abiertos, sombrero, capa): si la silueta no se entiende en negro, cambia de toma.

## Técnicas → escena y claves
| Técnica | Escena / clave | Ejemplo mínimo |
|---|---|---|
| Material real a 1 bit | `sa_plano` | `{"scene":"sa_plano","dur":14,"src":"src/tierra.mp4","in":0.2,"niveles":[0.43,0.24],"clean":true,"look":"none"}` |
| Niveles automáticos (% de negro y de blanco) | `niveles: [negro, blanco]` | `[0.6, 0.1]` plano oscuro · `[0.15, 0.5]` plano claro |
| Umbral manual, punteado y resplandor | `umbral` | `{"contraste":1.9,"pivote":118,"bloom":0.55,"radio":0.028,"grano":1,"suave":0.55}` |
| Sacudida a pasos / deriva / golpe | `sacudida` | `{"px":2,"cada":3}` · `{"deriva":[0,0.6],"cada":3}` · `{"golpes":[[7,0,52,2],[9,41,48,2]]}` |
| Estrobo | `estrobo` | `{"cada":1,"gain":0.35}` |
| Franja (letterbox vertical) | `banda` | `[0.3167,0.6833]` (por defecto) |
| Tarjeta blanca de arranque/bucle | `sa_blanco` | `{"scene":"sa_blanco","dur":7}` |
| Figura de brazos abiertos | `sa_figura` | `modo`: `cruz` · `busto` · `lejos` |
| Contador digital | `sa_contador` | `{"base":"0:15","base2":"0:14","baja":13,"rz":17,"escala":0.82}` |
| Letreros que se multiplican | `sa_letreros` | `{"palabra":"ALERTA","cuenta":[2,2,2,4,5,5,8],"rz":-68}` |
| Remolino / rayos | `sa_espiral` | `{"brazos":5}` · `{"modo":"rayos"}` |
| Ojo | `sa_ojo` | |
| Esfera de retícula | `sa_esfera` | |
| Silueta negra sobre color | `sa_silueta_roja` | `{"src":…,"matte":…,"rojo":"#e60000","sol":{"x":0.7,"y":0.24,"r":0.15},"patron":[…]}` |
| Alternancia color / silueta | `patron` | `[[30,"color"],[4,"silueta"],[4,"color"],[4,"silueta"]]` |
| Máscara que barre | 3.er elemento de la pieza | `{"tipo":"lineal","de":0,"a":1}` · `{"tipo":"franja","de":0.5,"a":0.5,"ancho":0.2}` · `{"tipo":"rect","x":0.5,"y":0.56,"w":0.6,"h":0.2}` |
| Palabra del gancho / CTA | gfx `sa_texto` | `{"type":"sa_texto","text":"APRENDE","size":0.075,"weight":"Black","y":0.2,"start":0,"dur":30,"pop":5}` |

En todas las escenas `sa_*`: `"clean": true` y `"look": "none"` (el acabado del motor mancharía el blanco y el negro puros). No uses las
claves `hold` ni `step` en estos planos; la cámara de una fuente va en `camara` (no en `cam`).

## Receta
1. **Lista de planos** con su duración en cuadros (copia el patrón de `build_edl.py` o usa 12–16 al inicio y 6–8 después). Decide para
   cada uno si es oscuro o claro y altérnalos.
2. **Material**: archivo de dominio público con formas grandes y fondo limpio (cielos, máquinas, multitudes, personas a contraluz).
   Para lo que no exista en archivo (contador, letreros, figura, ojo, espiral) usa las escenas por código con **tu propio texto**.
3. `cd scripts/examples/siluetas_contraste && python3 build_edl.py` → `edl.json`.
4. **Stills primero**: `python3 ../../kit/proedit.py edl.json --still 40 /tmp/s.png` y hoja: `--sheet /tmp/h.jpg --every 5`.
   Ajusta `niveles` hasta que cada plano tenga la proporción de negro/blanco que quieres.
5. Render: `python3 ../../kit/proedit.py edl.json salida.mp4 --crf 14` (el punteado pide CRF bajo; con CRF alto se empasta).
6. **Silueta roja**: hornea la máscara una vez (`SA_MODELOS=../../models python3 hacer_matte.py src/clip.mp4 src/clip_matte.mp4`,
   necesita `mediapipe`), escribe el `patron` y renderiza `edl_roja.json`. Sin `matte`, la escena calcula la máscara en vivo.

## QA
- Histograma dentro de la franja: negro puro 35–45 %, blanco puro 28–42 %. Si los medios pasan de 35 %, el plano se ve gris: sube el contraste o usa `niveles`.
- Ningún plano de material real dura más de 17 cuadros en A; los cortes caen en el cuadro exacto de la lista.
- Barras negras en 0 (sin grano ni viñeta): revisa que el plano tenga `clean`.
- El punteado no debe hervir en planos quietos (compara dos cuadros seguidos).
- En B: la persona es negro puro (0) y el sol queda detrás de ella; revisa un cuadro de cada tipo de máscara; el borde del recorte no debe parpadear.
- HyperFrames: `npx hyperframes measure energy REF.mp4 TUYO.mp4` (r ≥ 0.9, lag 0) y `measure look REF.mp4 --compare TUYO.mp4` (luma y contraste 0.9–1.1).
- Nada con derechos: ni fotogramas de los reels de referencia ni personajes de animación. Todo el material en `CREDITS.md`.

## Versión AI Lab School
- **Color**: rojo → **naranja #ff7a1a** (`"rojo": "#ff7a1a"`), sol en naranja claro `#ffb37a`; el resto negro y blanco. En A se queda en blanco y negro puro.
- **Tipografía**: Montserrat Black. **Una sola palabra** en el gancho (primeros 30 cuadros, `sa_texto` con `pop` de 5 cuadros); después, sin título en pantalla.
- **Sin zooms repetidos**: la cámara casi no se mueve (1.0→1.05 en todo el plano); el ritmo lo dan la alternancia y los cortes.
- **Cierre**: placa naranja con texto negro, «Comenta IA y síguenos» (comentar y seguir), últimos 36 cuadros.
- Textos de ejemplo sobre IA y aprendizaje: contador «TIEMPO RESTANTE», letreros «ALERTA», gancho «APRENDE».
- Listo para usar: `python3 build_edl_roja.py ailab && python3 ../../kit/proedit.py edl_ailab.json salida.mp4`.
