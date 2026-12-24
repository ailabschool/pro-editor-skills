---
name: transicion-rectangulos-revelado
description: "Úsala para editar por código la transición «revelado por rectángulos» de los edits de anime: el plano siguiente se asoma por ventanas de borde duro que saltan, se suman o se multiplican hasta cubrir, queda encogido con el anterior de marco y parpadea 1 cuadro; en video 9:16 o 16:9, a cuadro completo o en franja. Necesita Python (OpenCV, Pillow, NumPy) y ffmpeg; trae ejemplo reproducible y verificador."
---

# Transición «revelado por rectángulos»

Medida cuadro por cuadro en un edit de referencia (16.4 s, 392 cuadros a 24 fps, franja 16:9 sobre negro dentro de 9:16) y
reconstruida completa con paridad (HyperFrames: energy r = 0.90, lag 0, same_look). Solo visual.

**La idea**: el plano B no entra por corte. Se asoma por **rectángulos de borde duro** encima del plano A; cada rectángulo es
una ventana a B, que sigue corriendo debajo. La ventana salta de sitio o suma bloques cada 2–6 cuadros, a ratos se apaga, y
al final B queda «casi completo» (encogido, con A de marco) y parpadea A/B de a 1 cuadro. El corte al siguiente par es seco.

**Material**: la técnica es la transición y el montaje, no los dibujos. Nunca uses animación con copyright ni imites
personajes reconocibles. Usa material propio, de dominio público o generado por código; el look de celdas planas (`toon`)
lo da el plugin.

## Antes de usarla: para que te salga igual

Esta skill se midió sobre un ejemplo concreto. Para que tu resultado sea el de las imágenes (y no «algo parecido»), haz esto **antes** de editar. Si eres un agente, no te saltes ningún paso ni entregues con una FALLA abierta.

1. **Instala lo que usa**: `pip install opencv-python numpy pillow` y **ffmpeg** en el PATH (Python 3.9 o más nuevo). Las fuentes vienen en `scripts/kit/fonts`: no las cambies ni instales otras; si falta una, el motor se detiene y te lo dice (nunca la sustituye).
2. **Material del ejemplo**: viene completo en `src/` dentro del paquete; no hay nada que bajar.
3. **Comprueba que tu máquina reproduce la referencia**: `python3 scripts/kit/verificar.py scripts/examples/rectangulos_revelado`. Revisa librerías, ffmpeg, fuentes y material, renderiza unos cuadros de cada formato y los compara con la huella guardada (`esperado.json`). Debe terminar en «Todo listo». Si marca FALLA, el mismo mensaje dice cómo corregirlo; no sigas hasta que pase.
4. **Con tu propio contenido**: copia `build_edl.py` y cambia solo el contenido (textos, clips, tiempos, palabras). No cambies tamaños, posiciones, fuentes, colores ni duraciones de las reglas: son las medidas del video de referencia, y moverlas es la causa más común de que «no se parezca».
5. **Mira antes de renderizar todo**: `python3 scripts/kit/proedit.py tu_edl.json --sheet hoja.jpg --every 12` saca una hoja de cuadros en segundos. Compárala con `formatos.jpg`; el MP4 completo va al final.

| Si pasa esto | Es por esto | Haz esto |
|---|---|---|
| «Falta el archivo de material…» | El EDL nombra un clip que no está | `material.py` sobre la carpeta del ejemplo, o pon tu clip con ese nombre |
| «falta la fuente…» | Copiaste el kit sin `fonts/` o sin `fonts/sis/` | Vuelve a copiar la carpeta `scripts/kit` completa |
| `verificar.py` dice «sale distinto» | Cambiaste material, fuentes o medidas; o un modelo no bajó | Lee los mensajes de arriba; compara la imagen `verificar_*.png` con `formatos.jpg` |
| El texto se corta o queda chico en vertical | Cambiaste `w`/`h` a mano en un EDL hecho para otro formato | Genera el EDL con `build_edl.py --formato 9:16` (o `16:9`) |
| Las líneas de QA con `npx hyperframes` no corren | Es una herramienta aparte (Node) para medir contra el video original | Son opcionales: la comprobación que cuenta es `verificar.py` y la hoja de cuadros |

## Qué hay en la skill

| Pieza | Dónde |
|---|---|
| Motor de edición (EDL JSON → MP4) | `scripts/kit/proedit.py` (referencia: `references/EDL.md`) |
| Plugin | `scripts/kit/fx/rr_rectangulos_revelado.py`: escena `rr_revelado`, transición `rr_rectangulos`, gráfico `rr_hud`, post `rr_glitch` |
| Ejemplo (reconstrucción fiel y AI Lab 9:16) | `scripts/examples/rectangulos_revelado/build_edl.py` (+ `src/` de dominio público, `CREDITS.md`) |
| Mediciones y fichas | `references/analisis.md` (línea de tiempo completa), `references/escenas.md` |

```bash
pip install opencv-python numpy pillow          # y ffmpeg en el PATH
cd scripts/examples/rectangulos_revelado
python3 build_edl.py                                                  # escribe edl.json y edl_ailab.json
python3 ../../kit/proedit.py edl.json --still 114 prueba.png          # un cuadro (acumulación en L)
python3 ../../kit/proedit.py edl.json salida.mp4                      # fiel: 1080x1920, franja 16:9, 16.3 s
python3 ../../kit/proedit.py edl_ailab.json ailab.mp4                 # AI Lab School, 9:16 a cuadro completo, 11.2 s
```

## Reglas medidas (no las cambies sin motivo)

| Regla | Valor |
|---|---|
| Borde de la ventana | **duro**: sin difuminado, sin marco, sin sombra, sin desfase de color |
| «Borde de color» | es el plano A asomando: B casi completo ocupa **0.051–0.949** del cuadro (89.8 %); variantes 84 % y 97 % |
| Registro | la ventana enseña el trozo de B que quedará ahí al final (B no se mueve al revelarse). Excepción: tiras y retratos chicos **reencuadran** (recorte más cerrado de B) |
| Cada estado dura | 1–8 cuadros; lo normal **3–4** (a 24 fps). Nunca animes el tamaño: la ventana cambia por corte |
| A limpio antes de la 1.ª ventana | 2–9 cuadros |
| Revelado completo | 18–33 cuadros desde la 1.ª ventana hasta B casi completo |
| Apagones | 1–6 cuadros de A solo en medio del revelado |
| Estrobo final | 5–13 alternancias A/B de **1 cuadro**; las últimas 4 pueden llevar falla digital |
| Brinco | en su primer cuadro la ventana puede ir corrida 0.01–0.05 del ancho (`dx`) |
| Golpe de zoom | A salta de escala ×1.12–1.6 al cambiar de ventana (`za`); sin zoom continuo |
| Giro | solo como remate: recuadro 0.55 × 0.86 girado **33.5°**, con el contenido girado |
| Grano | ventanas de B con grano 0.09–0.12; cajitas 0.30; A limpio |
| Acabado | sin viñeta, sin bloom, sin aberración: `finish` todo en 0 y `cap` 1.0 |
| Franja | 1080×608 (razón 1.776) centrada sobre negro en 1080×1920; o cuadro completo |
| Look | colores planos saturados y negros profundos (luma 29, contraste 55, saturación 0.16) |

## Técnicas → función / EDL

Plano: `{"scene": "rr_revelado", "dur": N, "franja": {"ar": 1.776}, "a": {placa}, "b": {placa, "inset": [...], "grano": .1}, "pasos": [...]}`.
Una placa es un plano normal del motor (`src`, `in`, `speed`, `cam`, `look`) o `{"gen": "luna" | "noche" | "color"}`, más
`toon`, `neon`, `lavado`, `caja`, `hud`, `gan`, `grano`. Coordenadas en fracción de la franja; `f` es el cuadro local.

| Técnica | Paso / clave |
|---|---|
| Ventana registrada | `{"f": 7, "rects": [[x0, y0, x1, y1]]}` |
| Varias ventanas / acumulación | `"rects": [r1, r2, ...]` en un mismo paso; cada paso reemplaza al anterior |
| Apagón (A solo) | `{"f": 28}` |
| B casi completo | `{"f": 40, "b": true}` (usa `b.inset`, o `"inset"` en el paso) |
| Estrobo A/B | pasos de 1 cuadro alternando `{}` y `{"b": true}` (helper `estrobo(f0, n)` en `build_edl.py`) |
| Ventana reencuadrada | `{"r": [x0,y0,x1,y1], "de": [u0,v0,u1,v1]}` (recorte de B; cuida que tenga la misma proporción) |
| Recuadro girado | `{"c": [cx, cy], "w": .55, "h": .86, "rz": 33.5, "de": [.18, 0, .82, 1]}` |
| Brinco de 1 cuadro | `"dx": [.04, 0]` en el paso |
| Golpe de zoom en A / en B | `"za": {"s": 1.25, "x": 0, "y": .07}` · `"zb": {...}` |
| A que se enciende | `"gan": 1.25 … 2.3` por paso (ganancia + halo) |
| Inserto de A alterado | `"alts": {"destello": {placa}}` + `{"f": 32, "alt": "destello"}` |
| Falla digital | `"glitch": true` en el paso, o post `{"type": "rr_glitch", "start": 0, "dur": 2}` en cualquier plano |
| Patrones automáticos | `"pasos": {"auto": "acumula" | "salta" | "tiras" | "cajas", "inicio": 8, "cuadros": 26, "paso": 3, "estrobo": 4, "semilla": 1}` |
| Como transición entre dos planos cualesquiera | en el plano entrante: `"tin": {"type": "rr_rectangulos", "frames": 18, "patron": "acumula", "paso": 3, "estrobo": 4, "grano": .08}` (+ `"franja": {"ar": 1.776}` si ambos planos traen franja) |
| Look de celdas planas | `"toon": {"stops": [[0,"#05103a"],[.35,"#1e56c8"],[.7,"#5ab4f5"],[1,"#b8ecff"]], "niveles": 5, "linea": "#3a1a8c"}` |
| Silueta oscura con contorno de color | `"neon": {"fondo": "#02030a", "borde": "#ff2a3a", "borde2": "#19c8b8"}` (A y B con el mismo `src` e `in`) |
| Mismo plano lavado (cajitas) | `"lavado": {"sat": .2, "sube": 78, "gan": .72}`, `"grano": .30`, `"inset": [0,0,1,1]` |
| Ventana 4:3 sobre gris | `"caja": {"ar": 1.333, "fondo": "#222222"}` |
| HUD translúcido | `"hud": {"box": [0,.03,.37,.97], "color": "#ff3b4a", "alpha": .42, "turquesa": [9, 23]}` o gfx `rr_hud` |

## Receta

1. **Parejas**: ordena el material en pares A → B. Funciona mejor cuando A y B chocan en color (frío/cálido, oscuro/claro) y
   comparten encuadre (dos caras al centro, el mismo plano con dos tratamientos).
2. **Patrón por par**: no repitas el mismo dos veces seguidas. Orden del original: salta → silueta que se enciende → acumula →
   tira + cuadritos + estrobo con falla → columna que vuelve → L → cajitas → tiras + giro.
3. **Ritmo**: 2–9 cuadros de A limpio, primera ventana chica, estados de 3–4 cuadros, 1–2 apagones, B casi completo 3–7
   cuadros, estrobo. Cada par dura 1.4–2.2 s. Si hay música, pon la primera ventana y el B completo en golpes.
4. **Coloca las ventanas sobre lo importante de B** (ojos, manos, el objeto): la ventana es un encuadre, no un adorno.
5. Empieza con `"pasos": {"auto": ...}`, revisa una hoja (`--sheet hoja.jpg --every 2`) y pasa a pasos a mano donde haga falta.
6. Render final: `python3 kit/proedit.py edl.json salida.mp4`.

## QA

- Ampliar un borde de ventana ×3: debe ser un escalón de 1 px, sin halo ni sombra.
- En «B casi completo» se ve A en los cuatro lados (o tres si el inset llega a un borde).
- Ningún estado dura más de 8 cuadros salvo el A inicial y el B final; el estrobo alterna de a 1 cuadro exacto.
- La ventana registrada no «salta» de contenido al pasar a B completo (mismo trozo, mismo sitio).
- Negro de la franja en 0: `finish` sin grano ni viñeta.
- Paridad contra una referencia: `npx hyperframes measure energy REF.mp4 TUYO.mp4` (r ≥ 0.85, lag 0) y `measure look REF.mp4 --compare TUYO.mp4`.

## Formatos: 16:9 y 9:16

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

Arriba, tres momentos del ejemplo en 16:9; abajo, los mismos momentos en 9:16. Si tu material es otro, revisa el encuadre de cada plano igual: una hoja de cuadros por formato antes de renderizar.
- **Cómo pedirlo:** `python3 build_edl.py` → `edl.json` (franja 16:9 dentro de 1080×1920) y `edl_ailab.json` (9:16 a
  cuadro completo); `python3 build_edl.py --formato 16:9` → `edl_169.json` y `edl_ailab_169.json` (1920×1080).
- **Rectángulos, `inset`, `de`, HUD y patrones `auto`** son fracción de la franja (o del cuadro): no cambian con el formato.
- **Franja:** ocupa el ancho (`"w"`) y toma el alto de su `ar`. Si así no cabe de alto, se ajusta al alto y queda
  centrada con bandas a los lados: la franja 16:9 del ejemplo **llena** un cuadro 16:9, y una franja vertical
  (`"ar": 0.5625`) o 4:3 dentro de 16:9 queda como columna centrada de 608×1080 / 1440×1080. Igual en `tin` `rr_rectangulos`.
- **Cuadro completo:** omite `franja`; el material se recorta al cuadro (cover) y las ventanas se estiran con él.
  En vertical usa bloques más altos que anchos o tiras a lo ancho; en horizontal, columnas y bloques apaisados.
- **Títulos** (gráfico `title` del motor, tamaño = fracción del alto): en 16:9 multiplica `size` × 1.6 y separa los
  renglones (0.05/0.062 en y 0.80/0.855 → 0.08/0.099 en y 0.775/0.885); lo hace `a_169` en `build_edl.py`.

## Versión AI Lab School

`edl_ailab.json` (función `ailab()` de `build_edl.py`): 1080×1920 a cuadro completo, sin franja.

- **Color**: solo naranja `#ff7a1a`, negro `#050505` y blanco. A en blanco y negro (`toon` gris) y B en naranja, o al revés;
  la silueta del gancho lleva contorno naranja y blanco.
- **Tipografía**: Montserrat Black. **Título en pantalla solo en el gancho** (dos líneas, la palabra clave en naranja, abajo
  para no tapar la cara); el resto del video va sin texto hasta el cierre.
- **Sin zooms repetidos**: cada placa lleva un solo empuje lento (`cam.s` 1.0 → 1.03); no uses `za` ni el patrón `salta`.
- **Ventanas en vertical**: usa bloques más altos que anchos o tiras a lo ancho; inset 0.04–0.96.
- **Cierre**: tarjeta negra que entra con `tin: rr_rectangulos` y el CTA «COMENTA «IA»» + «y sigue a AI Lab School».
- Texto de ejemplo propio sobre IA; cámbialo por el del guion.

## Piezas que embonan

![Piezas de apoyo con esta misma piel, en 16:9 y 9:16](embona.jpg)

Esta skill es un **bloque**: se junta con otras en un mismo video. Antes le va bien plano fijo del personaje; después, la acción a cuadro completo. Estas 3 piezas salen ya con su fondo, letra, color y movimiento:

1. **Dato.** Presenta al personaje con dato.
   ```json
   {"pieza": "dato", "dur": 48, "valor": 17, "sufijo": "", "texto": "peleas, *cero* huidas", "fuente": "Dato de ejemplo: pon el tuyo y su fuente", "piel": "transicion-rectangulos-revelado"}
   ```
2. **Comparación.** Contra quién va.
   ```json
   {"pieza": "comparacion", "dur": 66, "a": {"valor": 1, "sufijo": "", "texto": "contra"}, "b": {"valor": 20, "sufijo": "", "texto": "rivales"}, "piel": "transicion-rectangulos-revelado"}
   ```
3. **Puente sin palabra.** Encadena otra ventana, sin palabra.
   ```json
   {"puente": "", "dur": 12, "piel": "transicion-rectangulos-revelado"}
   ```

Los textos y números son de relleno: pon los tuyos, con su fuente. Para armar el video, junta tus planos y estas piezas en un `montaje.json` y deja que el ensamblador elija las uniones y avise si algo no cuadra:

```json
{"piel": "transicion-rectangulos-revelado", "fps": 24, "bloques": [{"edl": "scripts/examples/…/edl_169.json", "de": 0, "a": 96}, {"pieza": "…", "dur": 60}, {"src": "tu-toma.mp4", "dur": 72}]}
```

```bash
python3 scripts/kit/bloques.py montaje.json --formato 9:16 --render
python3 scripts/kit/bloques.py --continua transicion-rectangulos-revelado
python3 scripts/kit/bloques.py --combina transicion-rectangulos-revelado
```

- **Pega directo con**: `recomendacion-dia-n-cartel`, `siluetas-tipografia-experimental`, `kinetic-typography-video-ensayo`, `ai-lab-school`, `subtitulado-luminoso`.
- **Con puente**: `motion-tipografia-retro-editorial`, `comparativa-boceto-final`, `montaje-relleno-fractal`.
- **Evita juntarla con**: `ensayo-cinematico-titular-gotico`, `montaje-collage-papel`, `cuaderno-mapa-mental-dibujado`.

Más sobre esto en `montaje-por-bloques`, `que-estilos-combinan` y `como-encajar-bloques`.
