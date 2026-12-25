---
name: recetas-de-ritmo-por-edl
description: "Úsala cuando un montaje hecho por código con Pro Editor se siente plano o parejo, para aplicarle recetas de ritmo que transforman el EDL (ráfaga de una idea, parpadeo de dos planos, contraplano relámpago, segunda vuelta en eco, cierre en eco del gancho, un plano por frase de la voz); sirve con cualquier skill del kit, en 16:9 o 9:16. Necesita Python (OpenCV, Pillow, NumPy) y ffmpeg; trae ejemplo reproducible y verificador."
---

# Recetas de ritmo por EDL

Skill general de montaje: no dibuja nada, reordena y parte los planos de un EDL que ya existe.

El ejemplo, «El mismo susto, dos veces» (20 s), monta **la misma escena de miedo dos veces con las mismas seis tomas**. En la primera todo dura 20 cuadros y la sala se duerme; en la segunda se aplican las recetas y la sala salta. El número de la esquina son los cuadros que dura cada plano: eso es lo que hay que mirar.

| Segundo | Receta | Qué hace ahí |
|---|---|---|
| 0–5 | ninguna (`base.json`) | Seis planos de 20 cuadros. Se entiende todo y no pasa nada |
| 6.7 | `rafaga` | Seis detalles de 4 cuadros y luego un plano quieto: primero te pierdes, después esperas |
| 9 | `contraplano` | Tres cuadros de la cosa en medio de un plano tranquilo: no sabes si la viste |
| 11.9 | `parpadeo` | Su cara y la cosa, dos cuadros cada una, hasta que gana la cosa |
| 13.4 | cinco cuadros en negro | No es una receta: es el silencio que hace que el grito pegue |
| 14.4 | `eco` | El grito vuelve ladeado, con un cuadro en negativo |
| 16.8 | `cierre` | Regresan los tres primeros golpes y el aplauso cierra; en «está en el corte», se corta |

## Antes de usarla: para que te salga igual

1. **Instala lo que usa**: `pip install opencv-python numpy pillow` y **ffmpeg** en el PATH (Python 3.9 o más nuevo). Las fuentes vienen en `scripts/kit/fonts`: no las cambies.
2. **Trae las tomas**: `python3 scripts/kit/material.py scripts/examples/ritmo_recetas` (internet y ffmpeg, unos minutos). Se usan dentro de un video pero no se reparten sueltas; por eso no vienen en el paquete.
3. **Comprueba tu máquina**: `python3 scripts/kit/verificar.py scripts/examples/ritmo_recetas`. Debe terminar en «Todo listo». Si marca FALLA, el mensaje dice cómo corregirlo; no sigas hasta que pase.
4. **Mira antes de renderizar todo**: `python3 scripts/kit/proedit.py tu_edl.json --sheet hoja.jpg --every 12` y compárala con `formatos.jpg`.

| Si pasa esto | Es por esto | Haz esto |
|---|---|---|
| «Falta el archivo de material…» | Falta el paso 2 o el EDL nombra un clip que no está | Corre `material.py`, o pon tu archivo con ese nombre |
| «falta la fuente…» | Copiaste el kit sin `fonts/` | Vuelve a copiar la carpeta `scripts/kit` completa |
| Una receta cayó en otro plano | La receta anterior cambió los índices | Busca el plano por su `src`, no por su número (así lo hace el ejemplo) |
| En vertical el inserto sale mal encuadrado | El inserto no hereda el encuadre | Pásale `cam` (ver abajo) |

## Las recetas (`python3 scripts/kit/ritmo.py entrada.json salida.json <receta> ...`)

| Receta | Qué hace | Se ve bien | La echa a perder |
|---|---|---|---|
| `rafaga --plano N --srcs a b c …` | Abre el plano con golpes muy cortos de la misma idea | 6–9 golpes de 4–6 cuadros y después 18 o más de quietud. Alterna tamaños: abierto, ojo, mano | Golpes que se parecen; no dejar quietud después |
| `contraplano --plano N --src otro` | Insertos de otro ángulo dentro de un plano largo | 3–5 cuadros, uno o dos por plano, dentro de una toma casi inmóvil | Que duren más de 8: deja de ser relámpago |
| `parpadeo --a N --b M` | Alterna dos planos antes de quedarse en el segundo | 16 cuadros en total, de 2 en 2, entre dos planos de tamaño parecido | Usarlo dos veces |
| `eco --de N --a M` | Repite un tramo al final, girado y con negativo en el corte | `giro` 9–12, un solo plano y corto | Repetir media pieza |
| `cierre --ganchos 0 1 2` | Repite golpes del gancho y alarga el último plano | `dura` 5–12, `final` 50–120 | Terminar en el momento fuerte sin dejar ver la reacción |
| `frases --palabras palabras.json` | Mueve los cortes al inicio de cada frase de la voz | Voz en off sobre material de apoyo | Escenas donde manda la acción |

Desde Python hay dos claves más, útiles para elegir el instante y para vertical:

```python
import ritmo
ritmo.rafaga(edl, 0, ["src/a.mp4", ["src/b.mp4", 2.4], ["src/c.mp4", 0.2, {"cam": {"s": [2.0, 2.1], "x": [0.2, 0.2], "y": [0, 0]}}]], dura=4)
ritmo.contraplano(edl, 6, "src/cosa.mp4", cada=15, dura=3, entrada=0.8, cam={"s": [1.25, 1.3], "x": [0, 0], "y": [0, 0]})
```

Un detalle de la ráfaga puede salir de la misma toma: con `s` entre 1.6 y 2.3 un plano abierto da un ojo, una mano o una cortina.

## Reglas
- Primero el montaje parejo y aprobado; las recetas van **al final**.
- **El contraste es el ritmo**: por cada tramo de planos cortos deja uno que dure cuatro veces más. En el ejemplo, 24 cuadros de ráfaga van seguidos de 18 y 15 sin cortar.
- Antes del momento fuerte, quita: 5 cuadros en negro valen más que otro efecto.
- Muestra la reacción. El susto se entiende por la sala, no por el monstruo.
- `rafaga`, `parpadeo` y `contraplano` no cambian la duración total; `eco` y `cierre` la alargan (lo imprime al terminar).
- Los subtítulos (`captions`) no se mueven salvo en `eco` y `cierre`. Si usas textos en `gfx`, colócalos después de aplicar las recetas.
- `parpadeo` y `eco` destellan: una vez por pieza y menos de 0.7 s.

## Formatos: 16:9 y 9:16
`python3 build_edl.py --formato 16:9` o `--formato 9:16` (sin la opción, los dos). Los cortes son los mismos; lo que cambia es el encuadre de cada toma (tabla `CX` del ejemplo) y el tamaño del texto. `formatos.jpg` muestra los dos.

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

**Muestra con música y efectos**: [ver el video](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/recetas-de-ritmo-por-edl.mp4) (720p). El motor entrega el video sin audio; el sonido se pone después con `diseno-sonoro-partitura` o `diseno-sonoro-por-cortes`.

## Cómo usarla
1. Saca tu montaje parejo y míralo completo. Anota dónde te aburriste: ahí va una receta, no en todos lados.
2. Aplica una, saca la hoja de cuadros y decide si mejoró. Luego la siguiente.
3. Sonido con `diseno-sonoro-por-cortes`: en la ráfaga un tic por corte; en el negro, nada.

## Qué hay en la skill
- `scripts/kit/ritmo.py`: las recetas. `scripts/kit/proedit.py`: el motor.
- `scripts/examples/ritmo_recetas/`: `base.json` y `base_916.json` (la escena pareja, 6 planos y 120 cuadros), `edl_169.json` y `edl_916.json` (la pieza: 38 planos, 490 cuadros), `material.json`, `esperado.json` y `CREDITS.md`.
- `references/mina-referencias.md`: de qué reel salió cada receta.

**Qué cambió en esta versión**: el ejemplo ahora enseña el antes y el después con una escena filmada; `rafaga` acepta instante y encuadre por golpe y `contraplano` acepta `cam`. Las llamadas anteriores siguen funcionando igual.
