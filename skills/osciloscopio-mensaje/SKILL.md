---
name: osciloscopio-mensaje
description: "Úsala para hacer por código un video en el que un osciloscopio antiguo, filmado en un cuarto oscuro con la cámara en la mano, dicta un mensaje: un punto cian que viaja, recorre un dibujo, lo sostiene, lo repite en copias que bailan y termina en palabras, en dos pantallas chicas que alumbran perillas y metal; para avisos, felicitaciones, ganchos y cierres, en 16:9 o 9:16. Acepta cualquier palabra o trazo y tu propia toma. Necesita Python (OpenCV, Pillow, NumPy) y ffmpeg; trae ejemplo reproducible y verificador."
---

# Osciloscopio con mensaje

Alguien te habla desde un aparato viejo. Primero es un punto, luego un dibujo que se traza solo y al final una frase. Sirve para felicitar, avisar, abrir con intriga o cerrar con una broma.

Referencia medida: reel de Instagram `DW_6jpsmPpD` (35 s, 9:16, 30 fps, una sola toma). La cuenta completa está en [PARTITURA.md](PARTITURA.md). Solo lo visual.

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

**Muestra con música y efectos**: [ver el video](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/osciloscopio-mensaje.mp4) (720p). El motor entrega el video sin audio; el sonido se pone después con `diseno-sonoro-partitura` o `diseno-sonoro-por-cortes`.

## Antes de usarla: para que te salga igual

Si eres un agente, no te saltes ningún paso ni entregues con una FALLA abierta.

1. **Instala lo que usa**: `pip install opencv-contrib-python numpy pillow` y **ffmpeg** en el PATH (Python 3.9 o más nuevo).
2. **Material del ejemplo**: `python3 scripts/kit/material.py scripts/examples/osciloscopio` baja las dos tomas. La del aparato es CC BY 3.0: **da crédito al publicar** (ver `CREDITS.md`).
3. **Comprueba tu máquina**: `python3 scripts/kit/verificar.py scripts/examples/osciloscopio`. Debe terminar en «Todo listo».
4. **Con tu mensaje**: en `build_edl.py` cambia `FIGURAS` y el `letrero`.
5. **Mira antes de renderizar todo**: `python3 scripts/kit/proedit.py edl.json --sheet hoja.jpg --every 15 --escala 0.4`. El render final tarda cerca de un segundo por cuadro.

| Si pasa esto | Es por esto | Haz esto |
|---|---|---|
| Se nota que es foto | No hay toma, o la mano está quieta | Usa una toma filmada con cámara fija y deja `mano` en 1 |
| Se ve la señal original debajo | `vidrio` mal medido | Mide las 4 esquinas de la pantalla en pixeles de la toma y agranda 4 px por lado |
| El aparato sale chueco | `panel` mal medido | Son las 4 esquinas del frente: ↖ ↗ ↘ ↙ |
| El haz parece dibujo plano | Le falta quemarse | Sube `luz` de la figura (1.2 a 2) antes que `exposicion` |
| El cuarto compite con la pantalla | Demasiado ambiente | `ambiente` cerca de .21 y `cuarto.luz` debajo de .65 |
| La palabra se lee chica | Renglón largo | Renglones de 5 letras o menos |

## Reglas medidas
1. **Una toma, cero cortes.** Todo cambia dentro de las pantallas.
2. **Casi a oscuras**: luz media 6 de 100 (reel 5), contraste 18 (19), saturación 32 (30). Lo más brillante es el haz.
3. **Pantallas chicas**: el aparato ocupa 79 % del ancho en 9:16 y 38 % en 16:9; la pantalla, dos quintas partes de eso (el reel: 71 % y 27 % del cuadro).
4. **El haz es un punto que corre.** `vel` son vueltas por segundo: de .6 a 1.7 se ven la cabeza blanca y la cola; desde 12 la figura se sostiene sola.
5. **Dos fósforos**: arriba la cola dura .085 s y olvida; abajo .16 s y se queda el dibujo entero al 10 %.
6. **La figura se ensucia antes de cambiar** (`deforma` .03 → .16) y luego se parte en copias (`mosaico`).
7. **La mano**: 2 % del cuadro, menos de 1° de giro y una deriva lenta de 3 %. El foco se pierde dos o tres veces, un cuarto de segundo.
8. **La luz del haz pinta el metal** cerca de donde está el punto, y se mueve con él.
9. **Letrero**: dos renglones blancos quietos, letra de 4 % del lado corto. Dice la premisa; las pantallas dan el remate.

## Figuras (`figuras[]`, `f` = cuadro en que entra)

| `tipo` | Qué hace | Claves |
|---|---|---|
| `punto` | punto caliente que vaga | `vaga` |
| `trazo` | tu dibujo como polilíneas en −1…1 (y hacia abajo) | `trazos` |
| `texto` | letra de un solo trazo (A–Z, Ñ, acentos, cifras, signos) | `t` (renglones), `ancho`, `alto` |
| `xy` | figura XY: suma de vueltas | `x`, `y`: [[frecuencia, radio, fase]…] |

Todas: `vel`, `luz`, `tam`, `deforma`, `giro`, `mosaico` [columnas, renglones], `baila`, `cambio` (cuadros de desorden al entrar).

## La escena `os_rack`
`src`, `panel`, `vidrio`, `aparatos` [{`in`, `x`, `y`, `esc`, `cola`, `memoria`, `luz`, `techo`, `mesa`}], `cuarto` {`src`, `lampara`, `luz`, `borroso`, `foco`}, `encuadre` / `encuadre_v` {`x`, `y`, `ancho`, `gira`, `pica`, `rz`}, `deriva` [[avance, x, y, zoom]…], `mano`, `desenfoques` [{`t`, `px`, `dura`}], `leds`, `cables`, `polvo`, `ruido`, `letrero`.
Si solo tienes una foto frontal de un aparato, sigue disponible `os_escena` (ver `kit/EDL.md`), con menos realismo.

## Receta con tu mensaje
1. Escribe la premisa en dos renglones (el letrero) y el remate en una o dos palabras (la pantalla).
2. Entre los dos, un dibujo de una línea que cualquiera reconozca en medio segundo.
3. Punto (0.8 s) → recorrido lento (2.5 s) → figura fija (2.5 s) → copias (2.3 s) → segundo dibujo (2 s) → palabra (2 s) → punto.
4. **Tu propia toma**: cámara fija, aparato casi de frente, cuarto con poca luz, 15 s o más. Mide `panel` y `vidrio`.
5. Renderiza una vez: `python3 scripts/kit/proedit.py edl.json salida.mp4`.

**Antes de entregar**: la palabra se lee en el teléfono, nada queda bajo la interfaz en vertical y el crédito de la toma va en la descripción.

## Errores comunes
- Acercarse hasta que la pantalla llene el cuadro: se pierde el cuarto y se nota el truco.
- Cambiar de figura cada medio segundo: se vuelve ruido.
- Usar verde puro: el fósforo del reel es cian con centro blanco.
- Poner el mensaje en el letrero: entonces ya nadie mira la pantalla.

**Nivel de paridad**: en 9:16 iguala luz (6/5), contraste (18/19) y saturación (32/30) del reel, con un poco menos de movimiento (0.8/1.1), y se lee como la misma clase de toma. Por debajo: la toma del aparato es de 640×480 y 9 cuadros por segundo, así que las perillas se ven suaves; y los dos aparatos son el mismo modelo filmado, no dos distintos.

## Formatos: 16:9 y 9:16
`python3 build_edl.py` escribe `edl.json` y `edl_916.json`. En vertical el letrero va arriba y los aparatos al centro; en horizontal los aparatos van a la derecha y el letrero a la izquierda.
