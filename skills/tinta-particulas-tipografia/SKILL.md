---
name: tinta-particulas-tipografia
description: "Úsala para editar por código una pieza en blanco y negro a 18 fps con un solo color: una persona filmada que se deshace en polvo, brochazos de tinta que dibujan y revelan una cara, trazo de tiza sobre su contorno, letra a máquina, bloque collage con tomas chicas, papel arrugado y frase serif que se dobla en anillo; en 16:9 o 9:16. Necesita Python (OpenCV, Pillow, NumPy, MediaPipe) y ffmpeg; trae ejemplo reproducible y verificador."
---

# Tinta, partículas y tipografía

> **Sin rayas.** En este repo está prohibido tachar, subrayar, encerrar o señalar con flecha para marcar algo: el motor ya no dibuja esas líneas aunque el EDL las pida (`tacha` no hace nada). Las imágenes de esta página son anteriores a la regla. Ver [REGLAS-VISUALES.md](../../docs/REGLAS-VISUALES.md).

Blanco y negro duro, **un solo color** y letra que se comporta como materia. Una persona a contraluz lleva la pieza de principio a fin: de espaldas, en silueta, en contorno, en polvo. Medida cuadro por cuadro en un reel (33.1 s, 1916×1080, **18 fps**). Solo imagen: no cubre voz ni sonido.

El ejemplo, «De mi abuelo recuerdo el sombrero» (450 cuadros, 25 s), cuenta una historia propia con las técnicas del reel. Sirve para poemas, memoria, cartas, aperturas y cierres de capítulo.

## Antes de usarla: para que te salga igual

Si eres un agente, no te saltes ningún paso ni entregues con una FALLA abierta.

1. **Instala lo que usa**: `pip install opencv-python numpy pillow mediapipe` y **ffmpeg** en el PATH (Python 3.9 o más nuevo). Las fuentes vienen en `scripts/kit/fonts`: no las cambies; si falta una, el motor se detiene y lo dice.
2. **Trae el material**: `python3 scripts/kit/material.py scripts/examples/tinta_particulas`. Baja 12 tramos de clips de Mixkit y hace 4 siluetas en tu máquina (tarda unos minutos). Los clips no vienen en el paquete porque su licencia no deja redistribuirlos sueltos.
3. **Comprueba tu máquina**: `python3 scripts/kit/verificar.py scripts/examples/tinta_particulas`. Debe terminar en «Todo listo». Si marca FALLA, el mensaje dice cómo corregirlo.
4. **Con tu contenido**: copia `build_edl.py` y cambia `TEXTO`, las tomas y sus encuadres. Tiempos y tamaños de letra están medidos: déjalos.
5. **Mira antes de renderizar todo**: `python3 scripts/kit/proedit.py tu_edl.json --sheet hoja.jpg --every 12 --escala 0.4` y compárala con `formatos.jpg`.

| Si pasa esto | Es por esto | Haz esto |
|---|---|---|
| «Falta el archivo de material…» | No corriste el paso 2 | `material.py` sobre la carpeta del ejemplo |
| A la silueta le falta el torso | Ropa negra contra fondo negro: el modelo no la ve | Dale claves a mano en `siluetas.json` (abajo) |
| Se ve un corte recto en el hombro | La persona ya salía del cuadro y el plano gira | `"derecha"` en `siluetas.json`: completa lo que sigue fuera |
| La letra se pierde entre las aves | Falta el hueco | `"despeja": [x0, y0, x1, y1, desde]` en `enjambre` |
| Todo se mueve el doble | Usaste `cam` en una escena `tp_` | La cámara de estas escenas es `camara`; `cam` es la del motor y se suma |
| El texto queda chico o cortado en vertical | Cambiaste `w`/`h` a mano | Genera el EDL con `build_edl.py --formato 9:16` |

## Lo que hace que funcione

1. **18 fps** y sin acabado del motor: `"finish": {"vignette":0,"grain":0,"bloom":0,"soft":0,"ca":0,"cap":1}`.
2. **Mucho blanco vacío.** En la tinta y el collage, más de la mitad del cuadro queda sola. No la llenes.
3. **Siempre hay alguien.** La misma persona vuelve en varios planos; cada técnica le pasa a ella, no es adorno.
4. **Un color y poco**: `#ae1935` en la tiza, `#7a2236` en el trazo fino, `#f80007` en la rejilla, `#c36c60` en el haz de luz. Dos planos a color rompen el blanco y negro a la mitad.
5. **Cada plano nace del anterior**: la persona se hace polvo y ese polvo dibuja la cara; el contorno de tiza es el borde real del plano que sigue; las fotos del anillo son cuadros del propio video.
6. **Ritmo**: planos de 1.4 a 2.6 s; en medio, 13 planos de uno o dos cuadros; el anillo, 4.3 s.
7. **Nada se funde en el collage**: un elemento nuevo cada 2 a 8 cuadros, de golpe.
8. **Grano de fotocopia suave**: fuerte en los grises, casi nada en negro y blanco. Si se vuelve puntos duros, se ve digital.

## Escenas (`"scene"`)

| Escena | Qué se ve | Claves |
|---|---|---|
| `tp_enjambre` | Persona a contraluz, bandada que gira y trazo fino | `toma{src,mate,in,enc}`, `placa`, `recorte_cielo`, `cerros`, `enjambre{n,emisor,centro,r,cierra,despeja}`, `trazo`, `textos`, `modo` (`bn` o `color`), `contorno` |
| `tp_tinta` | El plano anterior hecho polvo, brochazos y cara en grabado | `arena{hacia,boca}`, `trazos[{pts,w,start,frames}]`, `rostro{src,in,enc,ovalo,sigue,mate}`, `textos` |
| `tp_disolucion` | Silueta que se arma desde manchas; la cara se borra adentro | `figura`, `fondo`, `cara{espera,dur}`, `hueco`, `textos` |
| `tp_collage` | Bloque de palabras con tomas chicas vivas | `items[{t: txt, toma o linea}]`, `bloque`, `tinta_out`, `fondo` |
| `tp_papel` | Hojas arrugadas con retratos y rejilla de palabra | `hojas[{src,x,y,w,rot,modo,tacha}]`, `rejilla`, `fondo` |
| `tp_tiza` | Contorno real de la persona dibujado con tiza | `trazo{mate,in,enc,color,grosor,frames}`, `toma` |
| `tp_recorte` | Forma de color que tiembla detrás de la persona; con `rejas`, luz de ventana | `toma`, `mate`, `forma{pts,color,cada,rejas}`, `textos` |
| `tp_texto_curvo` | Frase con miniaturas que se dobla, gira y se hace polvo | `text`, `minis`, `cps`, `dobla`, `gira_desde`, `onda_desde`, `fin`, `radio` |

Transición `tp_liquido`; gráficos `tp_tiza` y `tp_maquina` para cualquier plano. Encuadre (`enc`): `w` es el ancho de la toma en cuadros, `ax`,`ay` el punto de la toma y `x`,`y` dónde cae. En `minis` van números de cuadro de tu propio EDL.

Letra (`font`): `sans`, `sans_m`, `sans_b` (Arimo), `serif`, `serif_g`, `serif_i` (EB Garamond), `pluma` (La Belle Aurore), `mano` (Reenie Beanie) o un peso de Montserrat.

## Receta

1. **Escribe la historia** en 8 a 10 frases de 2 a 6 palabras y una para el anillo (20 a 30 letras). Que una palabra se pueda repetir tres veces.
2. **Busca una persona a contraluz** con cielo detrás, en dos tomas del mismo rodaje: es la que más sale. Luego, una cara de frente bien iluminada, otra persona para el final y 5 o 6 tomas de apoyo. Anota todo en `CREDITS.md` y en `material.json`.
3. **Siluetas**: `python3 hacer_mate.py src/toma.mp4 src/toma_mate.mp4`. Si falla, agrega el clip a `siluetas.json`: polígonos de torso, cabeza y brazo cada 6 a 12 cuadros. Flojos contra el cielo, pegados contra lo oscuro; GrabCut afina la orilla.
4. Pon `emisor` en la cabeza, `CARA` en los ojos del retrato y `ALA` donde va el sombrero (o cambia `sombrero()` por otro dibujo de 3 o 4 brochazos).
5. Hoja de cuadros en los dos formatos, corrige y renderiza una sola vez.

## QA

- [ ] La silueta está completa en todos los cuadros, sin cortes rectos.
- [ ] Cada frase queda completa al menos medio segundo y se lee; ninguna toca una foto.
- [ ] Los negativos son de un cuadro, alternados.
- [ ] El trazo de tiza cae sobre la persona al entrar el plano a color.
- [ ] No hay personas, marcas ni texto del reel de referencia, ni nombres o frases atribuidas a quienes salen.

## Versión AI Lab School

`python3 build_edl.py --ailab` (con o sin `--formato 9:16`): naranja `#ff7a1a` en lugar del rojo, Montserrat en las sans y 3 segundos de cierre con «COMENTA», «SÍGUENOS» y `@ailabschool`. La palabra clave se cambia al final de `build_edl.py`.

## Formatos: 16:9 y 9:16

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

**Muestra con música y efectos**: [ver el video](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/tinta-particulas-tipografia.mp4) (720p). El motor entrega el video sin audio; el sonido se pone después con `diseno-sonoro-partitura` o `diseno-sonoro-por-cortes`.

`python3 build_edl.py` → `edl.json` (1920×1080); con `--formato 9:16` → `edl_916.json` (1080×1920). El vertical no es un recorte: `F(horizontal, vertical)` guarda encuadre, posición y tamaño de cada cosa por separado. En horizontal la letra va junto a la cara; en vertical, debajo. Coordenadas en fracción del cuadro; tamaños de letra, sobre el lado corto.

## Qué cambió en esta versión

El ejemplo anterior usaba pinturas. Ahora son personas filmadas, con una historia y composición propia para cada formato. `tp_garabato` pasó a `tp_tiza` (sigue el contorno real) y `tp_cruz` a `tp_recorte`; un EDL viejo con esos nombres hay que actualizarlo. Mediciones del reel en `references/analisis.md` y `references/escenas.md`.

## Piezas que embonan

![Piezas de apoyo con esta misma piel, en 16:9 y 9:16](embona.jpg)

Esta skill es un **bloque**: se junta con otras en un mismo video. Antes le va bien una foto que valga la pena deshacer; después, blanco vacío un segundo antes de volver al color. Estas 3 piezas salen ya con su fondo, letra, color y movimiento:

1. **Definición.** Define la palabra que se acaba de deshacer.
   ```json
   {"pieza": "definicion", "dur": 96, "palabra": "huella", "clase": "sustantivo", "texto": "Lo que *queda* cuando algo ya se fue.", "piel": "tinta-particulas-tipografia"}
   ```
2. **Pregunta.** Una pregunta que se entinta sola.
   ```json
   {"pieza": "pregunta", "dur": 54, "texto": "¿Qué *dejas* tú?", "piel": "tinta-particulas-tipografia"}
   ```
3. **Puente sin palabra.** La mancha negra se come el cuadro y abre el siguiente.
   ```json
   {"puente": "", "dur": 14, "piel": "tinta-particulas-tipografia"}
   ```

Los textos y números son de relleno: pon los tuyos, con su fuente. Para armar el video, junta tus planos y estas piezas en un `montaje.json` y deja que el ensamblador elija las uniones y avise si algo no cuadra:

```json
{"piel": "tinta-particulas-tipografia", "fps": 24, "bloques": [{"edl": "scripts/examples/…/edl_169.json", "de": 0, "a": 96}, {"pieza": "…", "dur": 60}, {"src": "tu-toma.mp4", "dur": 72}]}
```

```bash
python3 scripts/kit/bloques.py montaje.json --formato 9:16 --render
python3 scripts/kit/bloques.py --continua tinta-particulas-tipografia
python3 scripts/kit/bloques.py --combina tinta-particulas-tipografia
```

- **Pega directo con**: `animacion-papel-rojo-negro`, `cuaderno-mapa-mental-dibujado`, `montaje-collage-papel`, `ensayo-visual-objetos-tipografia`, `kinetic-typography-video-ensayo`.
- **Con puente**: `montaje-tipografia-gigante`, `siluetas-alto-contraste`, `documental-filosofia-grabado`.
- **Evita juntarla con**: `motion-tipografia-retro-editorial`, `comparativa-boceto-final`, `recomendacion-dia-n-cartel`.

Más sobre esto en `montaje-por-bloques`, `que-estilos-combinan` y `como-encajar-bloques`.
