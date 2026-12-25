---
name: interfaz-simulada-recorrido
description: "Úsala para mostrar por código, sin grabar pantalla, un producto, un proceso o un antes y después con interfaces dibujadas: recorrido con cámara que sigue lo que se teclea, deslizadores que cambian la imagen, editor con pistas, curva de ajuste, ventana con tiradores, enjambre de ventanas, diagrama, capturas con trama, entrar en la pantalla, tutorial a dos paneles y pantalla LED; en 16:9 o 9:16. Necesita Python (OpenCV, Pillow, NumPy) y ffmpeg; trae ejemplo reproducible y verificador."
---

# Interfaces y pantallas simuladas

Skill general: 11 escenas y 4 transiciones para enseñar algo que pasa en una pantalla sin grabarla. Todo se dibuja por código y es genérico: ninguna escena copia una aplicación real.

```json
{"scene": "is_recorrido", "dur": 150, "titulo": "Estudio de anuncios", "campo": "un anuncio para mi cafetería", "resultado": "Listo: 3 versiones"}
```

## Antes de usarla: para que te salga igual

Si eres un agente, no te saltes ningún paso ni entregues con una FALLA abierta.

1. **Instala lo que usa**: `pip install opencv-python numpy pillow` y **ffmpeg** en el PATH (Python 3.9 o más nuevo). Las fuentes vienen en `scripts/kit/fonts`: no las cambies; si falta una, el motor se detiene y lo dice.
2. **Material del ejemplo**: viene completo dentro del paquete; no hay nada que bajar.
3. **Comprueba tu máquina**: `python3 scripts/kit/verificar.py scripts/examples/interfaz_simulada`. Debe terminar en «Todo listo». Si marca FALLA, el mensaje dice cómo corregirlo; no sigas hasta que pase.
4. **Mira antes de renderizar todo**: `python3 scripts/kit/proedit.py tu_edl.json --sheet hoja.jpg --every 12` y compárala con `formatos.jpg`.

| Si pasa esto | Es por esto | Haz esto |
|---|---|---|
| «Falta el archivo de material…» | El EDL nombra un clip o imagen que no está | Pon tu archivo con ese nombre o corrige la ruta (relativa al EDL) |
| «falta la fuente…» | Copiaste el kit sin `fonts/` | Vuelve a copiar la carpeta `scripts/kit` completa |
| «escena desconocida» o el gráfico no aparece | Falta el plugin en `scripts/kit/fx/` | Copia el kit completo; el nombre se escribe tal cual aparece aquí |
| El texto queda chico o cortado en vertical | Cambiaste `w`/`h` a mano | Genera el EDL con `build_edl.py --formato 9:16` (o `16:9`) |

## Escenas (`"scene"`)
| Escena | Qué se ve | Claves |
|---|---|---|
| `is_recorrido` | Aplicación inventada; la cámara sigue subir → escribir → botón → resultado y se aleja | `titulo`, `campo`, `resultado`, `menu`, `boton`, `pasos`, `tema` |
| `is_control` | Un cursor mueve deslizadores y la imagen cambia en la misma toma | `src`, `controles` [{`nombre`, `clave`, `de`, `a`}] |
| `is_editor` | Editor con pistas que se acumulan, cabezal fijo y avisos | `src`, `pasos` [{`pista`, `aviso`}] |
| `is_curva` | Curva de ajuste que se mueve y la imagen con ella | `src`, `de`, `a`, `mueve` |
| `is_mascara` | Ventana con tiradores que se arrastra y crece sobre el antes y después | `src`, `src2` o `ajuste`, `claves`, `rotulo_a`, `rotulo_b` |
| `is_ventanas` | Un clic y un enjambre de ventanas que se vuelven error | `cuantas`, `error_en`, `codigo_en` |
| `is_diagrama` | Cajas y conectores que aparecen dentro de una ventana | `titulo`, `cajas`, `cada` |
| `is_trama` | Tus capturas ampliadas con trama de puntos y una palabra por golpe | `capturas`, `palabras`, `cada` |
| `is_entrar` | Un dispositivo se enciende y la cámara entra en su pantalla | `src`, `dispositivo`, `enciende` |
| `is_tutorial` | Resultado en un panel, proceso en el otro, pregunta al inicio | `src`, `proceso`, `pregunta`, `pasos` |
| `is_led` | Macro de pantalla LED con palabras que cambian y colapsan | `palabras`, `cada`, `colores` |

`controles` acepta estas claves: `brillo`, `contraste`, `sat`, `calidez`.

**Transiciones** (`"tin"` del plano que llega): `is_scroll` (desplazamiento), `is_zoom` (acercamiento con disolvencia), `is_clic` (se abre desde el clic, con `centro`), `is_latigo` (látigo lateral). 6–10 cuadros a 30 fps.

## Para afinar

| Pieza | Parámetros para afinarla |
|---|---|
| `is_recorrido` | `imagen`, `in`, `encabezado`, `versiones`, `opciones`, `iconos`, `activo`, `listo`, `accion`, `pista_campo`, `rotulo_resultado` |
| `is_control` | `original`, `rotulo_original`, `titulo`, `controles[].rango` |
| `is_editor` | `pasos[].tipo` (video, voz, musica, texto, efecto), `pasos[].textos`, `textos`, `herramientas`, `avanza` |
| `is_curva` | `titulo`, `rotulo_x`, `rotulo_y` |
| `is_ventanas` | `icono`, `boton`, `error_titulo`, `error_texto`, `error_boton` |
| `is_diagrama` | `iconos`, `hierve`, `iris` |
| `is_trama` | `color_palabra` |
| `is_entrar` | `metal` |
| `is_led` | `color_texto`, `inclina`; `celda` baja a .0165 |

- El acento de fábrica es coral en los dos temas; cámbialo con `acento`.
- En `is_control`, el número que se ve es la distancia al valor neutro × 100.
- A cuadro completo (`is_curva`, `is_mascara`, el final de `is_entrar`) usa clips de 1080 o más; los del ejemplo son de 720 y se ven suaves.
- En vertical, `is_trama` pide una captura vertical; una horizontal sale cortada.

## Reglas
- **No imites una aplicación real** (colores, iconos, nombre). Si necesitas enseñar una, usa tus propias capturas en `is_trama` o `is_entrar`.
- Lo que promete el video debe ser cierto: la interfaz es simulada, así que no la presentes como captura de un producto que no hace eso.
- Una acción por toma. El cursor llega, hace clic y **después** cambia algo.
- Textos de interfaz de 2–5 palabras; la frase tecleada, hasta 32 letras.
- `is_ventanas` termina en destellos: una vez por pieza.

## Con qué embona
- **Antes**: `bl_pregunta` («¿Cómo se hace?»). **Después**: el resultado a cuadro completo y `bl_comparacion` con el tiempo que ahorró.
- Le va a `comparativa-boceto-final`, `tecleo-matriz-de-puntos`, `kinetic-typography-video-ensayo` y a la piel `ai-lab-school`.
- Con estilos de película o papel, ponla dentro de `is_entrar` o de una tarjeta (`bl_tarjeta`) para que la pantalla sea un objeto y no un cambio de mundo.

## Formatos: 16:9 y 9:16
`python3 build_edl.py --formato 16:9` o `--formato 9:16` (sin la opción, los dos). Los tamaños van en fracción del lado corto, el texto se queda en el área segura y las composiciones se reacomodan (lado a lado en horizontal, apiladas en vertical). `formatos.jpg` muestra los dos.

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

## Cómo usarla
1. Arma tu EDL con la skill de estilo que toque (o empieza de `scripts/examples/interfaz_simulada/build_edl.py`). **Para combinarla con otra skill del kit**, copia `scripts/kit/fx/is_interfaz.py` a la carpeta `scripts/kit/fx/` de esa skill, y a su `scripts/kit/fonts/` las fuentes que falten: el motor carga solo los plugins que encuentra ahí. En el repo completo ya están juntos.
2. Copia del ejemplo solo la entrada que necesitas y cambia textos, clips y tiempos.
3. Hoja de cuadros en los dos formatos; luego `python3 scripts/kit/proedit.py edl.json salida.mp4`.
4. Sonido con `diseno-sonoro-por-cortes` y revisión con `revision-y-exportacion-final`.

## Qué hay en la skill
- `scripts/kit/fx/is_interfaz.py`: el plugin; su encabezado resume los parámetros. `scripts/kit/proedit.py`: el motor.
- `scripts/examples/interfaz_simulada/`: ejemplo con todas las técnicas, en los dos formatos, con su huella (`esperado.json`) y `CREDITS.md`.
- `references/mina-referencias.md`: de qué reel salió cada técnica y en qué segundo. `references/EDL.md`: todo lo que acepta un EDL.

**Nivel de paridad**: son técnicas generales inspiradas en lo que hacen los reels de referencia, revisadas a ojo contra ellos con hojas de cuadros; no son una reconstrucción medida cuadro por cuadro.
