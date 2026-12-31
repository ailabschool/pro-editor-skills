---
name: rotoscopia-garabato
description: "Úsala para editar por código un videoclip dibujado encima, caótico y vivo: varias tomas filmadas (una banda, baile, patineta, deporte) impresas como fotocopia a dos tintas, cada una con su dibujo de crayón o plumón, que se turnan cada uno o dos dibujos a 12 por segundo sin pasar el límite de destellos; en 16:9 o 9:16. Necesita Python (OpenCV, Pillow, NumPy, MediaPipe) y ffmpeg; trae ejemplo reproducible y verificador."
---

# Rotoscopia con garabato

> **Sin rayas.** En este repo está prohibido tachar, subrayar, encerrar o señalar con flecha para marcar algo: el motor ya no dibuja esas líneas aunque el EDL las pida (el dibujo `tacha` no hace nada). Las imágenes de esta página son anteriores a la regla. Ver [REGLAS-VISUALES.md](../../docs/REGLAS-VISUALES.md).

Una noche contada por quince mundos de dibujo que se pelean el cuadro: la cantante en un disco azul, el bailarín dentro de una boca de plumón, la banda rayada, una calavera azul del tamaño de la guitarrista. Sirve para música, baile, deporte, patineta y cualquier cosa con energía. No sirve para explicar nada: se siente, no se lee.

Referencia medida: reel `DWzXqqbDmkm` (11 dibujos por segundo, 9.3 cambios de cuadro por segundo). La cuenta completa está en [PARTITURA.md](PARTITURA.md). Solo lo visual.

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

## Antes de usarla: para que te salga igual

Si eres un agente, no te saltes ningún paso ni entregues con una FALLA abierta.

1. **Instala**: `pip install opencv-contrib-python numpy pillow mediapipe` y **ffmpeg** en el PATH.
2. **Material del ejemplo**: `python3 scripts/kit/material.py scripts/examples/rotoscopia_garabato` baja y corta las doce tomas de Mixkit (no vienen en el paquete). Los dos grabados sí vienen.
3. **Comprueba tu máquina**: `python3 scripts/kit/verificar.py scripts/examples/rotoscopia_garabato` debe terminar en «Todo listo».
4. **Con tu contenido**: copia `build_edl.py`; cambia las tomas de `MUNDOS` y luego `ORDEN`.
5. **Mira antes de renderizar**: `python3 scripts/kit/proedit.py tu_edl.json --sheet hoja.jpg --every 2 --escala 0.3`.
6. **Mide los destellos cada vez que muevas el orden**: `python3 scripts/kit/destellos.py tu_edl.json`.

| Si pasa esto | Es por esto | Haz esto |
|---|---|---|
| Se ve ordenado y tierno | Un solo dibujo dura demasiado o los iconos son parejos | 1 o 2 dibujos por mundo; trazo largo que atraviese el cuadro; nada repetido en rejilla |
| Falla `destellos.py` | Un mundo claro quedó entre dos oscuros varias veces en el mismo segundo | Sube y baja por escalones: oscuro → color → claro → color → oscuro |
| Se ve como filtro de teléfono | Falta quemar los claros | Baja el segundo número de `niveles` (125 a 165) hasta que la piel se vaya a blanco |
| El recorte pierde a alguien de cabeza | El modelo de personas falla en poses raras | Cámara fija y `"placa": [de, a]`: recorta contra la mediana de la toma |
| El sujeto no se entiende en vertical | El recorte 9:16 cayó en la espalda o el vacío | Pon `foco_v` y `zoom_v` por mundo y míralos uno por uno |

## Reglas medidas
1. **12 dibujos por segundo** (24 cuadros, `cada` 2). Cada mundo entra con 1 o 2 dibujos, 3 como máximo.
2. **De 9 a 10 cambios de todo el cuadro por segundo, y 3 destellos como tope.** Se logra cambiando de tinta y de forma entre mundos de luz parecida. El reel llega a 5 destellos; aquí no se copia eso.
3. **Al menos 10 mundos**: cuatro o cinco oscuros, cuatro o cinco de color, cuatro o cinco claros. Cada uno con su toma, su tinta y su dibujo.
4. **Al volver, el mundo sigue donde se quedó**: la toma avanza y el dibujo es otro. Nunca regresa el mismo cuadro.
5. **Dos tintas por toma**, negro oliva, claros quemados a blanco rosado. Promedio de la pieza: luz 44, contraste 74, saturación 42.
6. **Trazo de un jalón**: 1 % del lado corto, firme, largo, con puntas redondas. Se equivoca en grande (dientes chuecos, dedos desiguales), no tiembla fino.
7. **El trazo invade**: sale del cuadro, cruza el disco, pasa por detrás de la persona.
8. **Una figura que no estaba en la toma** (grabado, estatua, animal) entintada y tan grande como el músico.
9. **Sin texto.**

## Receta
1. Junta de 8 a 12 tomas de la misma energía. Revuelve encuadres: perfil, manos, plano abierto, cuerpo entero en el aire.
2. Por cada una escribe tinta + fondo + dibujo. Que no haya dos iguales.
3. Arma `ORDEN` por segundos (12 nombres por renglón), por escalones de luz.
4. Mide destellos en los dos formatos, corrige y renderiza.

```json
{"scene": "gb_mundos", "dur": 288, "cada": 2, "look": "none", "clean": true,
 "mundos": {"boca": {"src": "src/salto.mp4", "in": 4, "vel": 1.7, "placa": [0, 9], "tinta": "cruda", "fondo": "papel", "dibujos": [{"t": "boca", "color": "#d3122e"}]},
            "banda": {"src": "src/banda.mp4", "tinta": "azul", "niveles": [20, 165], "dibujos": [{"t": "rayones", "n": 10}]}},
 "orden": "banda banda boca boca banda"}
```

## Parámetros de cada mundo (`gb_mundos`)
`src`, `in`, `vel`, `foco`, `zoom`, `espejo`, `tinta` (`cian` · `azul` · `noche` · `magenta` · `morada` · `rosa` · `rojo` · `quemada` · `cruda` · `hueso` · `calle`), `niveles` [negro, blanco], `barrido` (toma corrida), `fondo` (`papel` · `rayos` · otra toma), `disco` {`c`, `r`, `fuera`}, `figuras` [{`src` PNG con alfa, `x`, `y`, `h`, `mapa`}], `fotos` [{`src`, `x`, `y`, `w`, `h`, `giro`, `tinta`, `desde`}], `placa` + `umbral`. Casi todas aceptan su versión vertical con `_v`.

| Dibujo (`t`) | Qué hace | Claves propias |
|---|---|---|
| `rayones` · `rafagas` | zigzags y rayas sueltas de todos tamaños · rayas de velocidad | `n` · `n`, `ang` |
| `boca` | el cuadro es una boca con dientes chuecos y garganta | `alto`, `o` |
| `manos` | público con manos desiguales | `n`, `y`, `sube`, `relleno` |
| `ondas` | grito en arcos quebrados | `o`, `ang`, `abre`, `n` |
| `halo` · `llamas` · `cerco` | púas, lumbre o contorno alrededor de la persona | `d`, `amp` · `alto` · `pasadas` |
| `corona` · `confeti` · `estallido` | sobre la cabeza · motas y rayitas · golpe | `ancho` · `n` · `o`, `r`, `largo` |
| `cable` · `aro` · `marco_mano` · `tacha` | cable enredado · vueltas de crayón · borde · tapar una zona | `y` · `c`, `r`, `vueltas` · `margen` · `zona` |

Todos: `color`, `grosor`, `alfa`, `atras`, y `solo` + `de` para que salgan en unos dibujos sí y en otros no.
Para una sola persona y planos de 1.6 a 2.2 s sigue la escena `gb_toma` (contorno, eco, alas, palabra a mano): sus claves están en `kit/EDL.md`.

## Errores comunes
- Ordenar los garabatos en rejilla o repetir el mismo icono: se vuelve papel tapiz.
- Mezclar tomas tranquilas: sin cuerpos en acción el ritmo se siente falso.
- Dejar un mundo más de 3 dibujos seguidos.
- Usar tomas con marcas grandes al fondo: el entintado no las borra.

**Nivel de paridad**: contra el mismo tramo del reel, 9.3 cambios por segundo contra 9.3; luz 44/48, contraste 74/70, saturación 42/35, calidez −2/−8. Por debajo: allá un artista pinta a mano cada hoja y sus manchas de color tienen intención; aquí las figuras salen de una regla con azar fijo y, vistas en pausa, las manos y los dientes se parecen entre sí.

## Formatos: 16:9 y 9:16
`python3 build_edl.py` escribe `edl.json` y `edl_916.json` con el mismo orden y encuadre propio por mundo.

![16:9 y 9:16](formatos.jpg)

**Muestra con música y efectos**: [ver el video](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/rotoscopia-garabato.mp4) (720p). El motor entrega el video sin audio; el sonido se pone después con `diseno-sonoro-partitura` o `diseno-sonoro-por-cortes`.
