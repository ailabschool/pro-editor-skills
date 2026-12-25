---
name: recetas-de-ritmo-por-edl
description: Úsala cuando un montaje hecho por código con Pro Editor se siente plano o parejo, para aplicarle recetas de ritmo que transforman el EDL (ráfaga de una idea, parpadeo de dos planos, contraplano relámpago, segunda vuelta en eco, cierre en eco del gancho, un plano por frase de la voz); sirve con cualquier skill del kit, en 16:9 o 9:16. Necesita Python (OpenCV, Pillow, NumPy) y ffmpeg; trae ejemplo reproducible y verificador.
---

# Recetas de ritmo por EDL

Skill general de montaje: no dibuja nada nuevo, reordena y parte los planos de un EDL que ya existe. Las seis recetas
salen de lo que los reels de referencia hacen **después** del gancho, que era justo lo que los ejemplos no cubrían.

## Antes de usarla: para que te salga igual

1. **Instala lo que usa**: `pip install opencv-python numpy pillow` y **ffmpeg** en el PATH (Python 3.9 o más nuevo). Las fuentes vienen en `scripts/kit/fonts`: no las cambies; si falta una, el motor se detiene y lo dice.
2. **Material del ejemplo**: viene completo dentro del paquete; no hay nada que bajar.
3. **Comprueba tu máquina**: `python3 scripts/kit/verificar.py scripts/examples/ritmo_recetas`. Debe terminar en «Todo listo». Si marca FALLA, el mensaje dice cómo corregirlo; no sigas hasta que pase.
4. **Mira antes de renderizar todo**: `python3 scripts/kit/proedit.py tu_edl.json --sheet hoja.jpg --every 12` y compárala con `formatos.jpg`.

| Si pasa esto | Es por esto | Haz esto |
|---|---|---|
| «Falta el archivo de material…» | El EDL nombra un clip o imagen que no está | Pon tu archivo con ese nombre o corrige la ruta (relativa al EDL) |
| «falta la fuente…» | Copiaste el kit sin `fonts/` | Vuelve a copiar la carpeta `scripts/kit` completa |
| «escena desconocida» o la transición no hace nada | Falta el plugin en `scripts/kit/fx/` | Copia el kit completo; el `type` se escribe tal cual aparece aquí |
| El texto queda chico o cortado en vertical | Cambiaste `w`/`h` a mano | Genera el EDL con `build_edl.py --formato 9:16` (o `16:9`) |

## Las recetas (`python3 scripts/kit/ritmo.py entrada.json salida.json <receta> ...`)
| Receta | Qué hace | Medido en la referencia | Cuándo |
|---|---|---|---|
| `rafaga --plano N --srcs a b c ...` | Abre el plano con 6–9 planos de 4–6 cuadros de la misma idea | 6–9 planos, 4–6 cuadros cada uno | Para decir «hay muchos de estos» sin enumerar |
| `parpadeo --a N --b M` | Alterna dos planos cada 1–2 cuadros justo antes de quedarse en el segundo | 0.5–0.6 s en total | Comparar o confundir dos cosas; una vez por pieza |
| `contraplano --plano N --src otro` | Insertos de 5 cuadros de otro ángulo dentro de un plano largo, y el final se queda largo | 5 cuadros cada 0.6–1.3 s | Clímax sobre una toma larga |
| `eco --de N --a M` | Repite un tramo al final con giro de 10–12° y un negativo en cada corte | giro 10–12° | Segunda mitad que «responde» a la primera |
| `cierre --ganchos 0 1 2` | Repite planos del gancho, cortos, y deja el último plano largo y sin texto | 3–5 planos, final de 4–5 s | Cerrar para que el bucle empate |
| `frases --palabras palabras.json` | Mueve los cortes al inicio de cada frase de la voz | un plano por frase | Voz en off sobre material de apoyo |

Todas conservan `w`, `h`, `fps` y el resto del EDL, y pueden encadenarse (el ejemplo aplica cinco seguidas).
También se pueden llamar desde Python: `import ritmo; ritmo.rafaga(edl, 1, [...])`.

## Reglas
- Aplica las recetas **al final**, con el montaje ya aprobado: cambian los índices de plano.
- `rafaga`, `parpadeo` y `contraplano` no cambian la duración total; `eco` y `cierre` la alargan (lo imprime al terminar).
- Los subtítulos no se mueven salvo en `eco` (se copian a la vuelta) y `cierre` (el final queda sin texto).
- `parpadeo` destella rápido: no lo uses más de una vez ni más de 0.6 s.
- Después de una receta, vuelve a sacar la hoja de cuadros: es la única forma de ver si el ritmo mejoró.

## Formatos: 16:9 y 9:16
`python3 build_edl.py --formato 16:9` o `--formato 9:16`. Las recetas no dependen del formato: transforman el EDL que les des. `formatos.jpg` muestra los dos.

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

## Ejemplo
`scripts/examples/ritmo_recetas/`: `base.json` (6 planos largos, 366 cuadros) y `edl.json` (el mismo montaje con ráfaga,
parpadeo, contraplano, eco y cierre: 28 planos, 477 cuadros). Renderiza los dos y compáralos.

Origen de cada receta: `references/mina-referencias.md`.
