---
name: tecleo-matriz-de-puntos
description: Úsala para hacer por código una pieza de pura tipografía «tecleada» (frases con cursor sobre papel con líneas de barrido, letras en cajas inclinadas, caja de texto sobre capturas que cambian cada 0.2 s, pila de tarjetas, palabra enorme en matriz de celdas, ráfaga de pixeles, llamas, anillo de luces y cohete), en 16:9 o 9:16. Necesita Python (OpenCV, Pillow, NumPy) y ffmpeg; trae ejemplo reproducible y verificador.
---

# Tipografía tecleada con matriz de puntos

Estilo medido cuadro por cuadro en un video de 20 s (1920×1080, 60 fps, música a 150 pulsos por minuto) y rehecho con el
motor `proedit` + el plugin `tm_tecleo_matriz`. No usa video grabado: todo es texto, formas dibujadas y capturas de
sitios (en el ejemplo, 14 sitios inventados que dibuja el propio `build_edl.py`). Solo visual; la música va aparte.

**La idea**: una frase se «escribe» frente al espectador y cada idea fuerte se vuelve un golpe gráfico hecho con la misma
matriz de celdas. El papel con líneas de barrido es el reposo; el negro con color es el golpe.

## Antes de usarla: para que te salga igual

1. **Instala lo que usa**: `pip install opencv-python numpy pillow` y **ffmpeg** en el PATH (Python 3.9 o más nuevo). Las fuentes vienen en `scripts/kit/fonts`: no las cambies; si falta una, el motor se detiene y lo dice.
2. **Material del ejemplo**: viene completo dentro del paquete; no hay nada que bajar.
3. **Comprueba tu máquina**: `python3 scripts/kit/verificar.py scripts/examples/tecleo_matriz`. Debe terminar en «Todo listo». Si marca FALLA, el mensaje dice cómo corregirlo; no sigas hasta que pase.
4. **Mira antes de renderizar todo**: `python3 scripts/kit/proedit.py tu_edl.json --sheet hoja.jpg --every 12` y compárala con `formatos.jpg`.

| Si pasa esto | Es por esto | Haz esto |
|---|---|---|
| «Falta el archivo de material…» | El EDL nombra un clip o imagen que no está | Pon tu archivo con ese nombre o corrige la ruta (relativa al EDL) |
| «falta la fuente…» | Copiaste el kit sin `fonts/` | Vuelve a copiar la carpeta `scripts/kit` completa |
| «escena desconocida» o la transición no hace nada | Falta el plugin en `scripts/kit/fx/` | Copia el kit completo; el `type` se escribe tal cual aparece aquí |
| El texto queda chico o cortado en vertical | Cambiaste `w`/`h` a mano | Genera el EDL con `build_edl.py --formato 9:16` (o `16:9`) |

## Qué hay en la skill
- `scripts/kit/fx/tm_tecleo_matriz.py`: 9 escenas y 2 efectos (tabla abajo). `scripts/kit/proedit.py`: motor.
- `scripts/examples/tecleo_matriz/build_edl.py`: genera `edl.json` (16:9), `edl_916.json` (9:16) y la versión AI Lab
  School (`edl_ailab*.json`: Montserrat y naranja). Los 13 planos suman 1200 cuadros, con los cortes del original.
- `references/analisis.md`: medidas, línea de tiempo y lo que quedó distinto.

## Escenas (`"scene": ...`)
| Escena | Qué hace | Claves principales |
|---|---|---|
| `tm_tecleo` | Frase que se teclea sobre papel, negro o color | `texto`, `cada` (cuadros por letra: 2; 4 para algo lento), `cursor` `"_"` o `"|"`, `tam`, `fondo`, `rueda {en, a}` (dígitos que ruedan), `destellos [[cuadro, n]]`, `nubes`, `listo` |
| `tm_golpe` | Palabra blanca sobre negro, una caja inclinada por letra sobre un arco, guía punteada y coordenadas | `texto` (1 palabra, hasta 8 letras), `alto`, `curva`, `giro`, `sale` |
| `tm_caja` | Caja de texto inclinada sobre capturas borrosas que cambian en seco | `texto`, `fondos` (lista de imágenes), `cada_fondo` 12, `cada`, `etiquetas` |
| `tm_pila` | Tarjetas que entran volando hasta enterrar la frase; termina en mosaico | `texto`, `tarjetas`, `cuantas` 30, `rompe` 16 |
| `tm_palabra` | Palabra enorme hecha de celdas; entra desde muy cerca y se deshace | `texto`, `alto`, `desde` 5, `entra`, `destello` 3, `cajas`, `separa`, `sale` |
| `tm_rafaga` | Ráfaga radial de pixeles con frase tecleada; la última palabra se desprende | `texto`, `colores`, `sube`, `baja [a, b]`, `cae {desde, dur, palabra, alto}` |
| `tm_llama` | Una o varias llamas en matriz con texto | `texto`, `llamas [{x, y, alto, ancho, en}]`, `destello` |
| `tm_anillo` | Anillo de puntos de luz que se dibuja y cambia de color | `texto`, `puntos` 18, `traza` 36, `cambia` 48, `colores_a`, `colores_b` |
| `tm_cohete` | Cohete que despega; el humo llena el cuadro y aclara | `texto`, `texto2`, `despega`, `lleno` |

Efectos por plano (`"post"`): `tm_matriz` pasa cualquier plano por la matriz de celdas (`celda`, `gana`, `mix`);
`tm_acabado` pone líneas de barrido y franja de color (`ca`, `scan`). Sirven sobre video de otras skills.

## Reglas medidas
- **Ritmo**: 60 fps. Los cortes caen cada 48 cuadros (2 pulsos) en el arranque y cada 12 cuadros (0.2 s) en la sección
  de capturas. Planos de golpe: 42–108 cuadros. Destellos de matriz: 4–5 cuadros. Golpe blanco al entrar: 3 cuadros.
- **Tecleo**: 1 letra cada 2 cuadros en frases; 1 cada 4 en el reloj inicial. El cursor se queda parpadeando al final.
- **Papel**: gris claro `#d8dad7` al centro, 27 % más oscuro en las esquinas; líneas de barrido cada 0.8 % del lado corto.
- **Texto**: sans de peso normal, tinta casi negra, alto de mayúscula ≈ 9 % del lado corto; blanco en negrita sobre negro.
- **Matriz**: celdas de 1.15 % del lado corto (12–13 px a 1080). El brillo decide el dibujo de la celda, no su color.
- **Una idea por plano** y nunca dos golpes del mismo tipo seguidos.

## Formatos: 16:9 y 9:16
`python3 build_edl.py --formato 16:9` o `--formato 9:16`. Los tamaños van en fracción del lado corto y el texto se reduce solo si no cabe en el área segura; en vertical la caja de texto ocupa el 86 % del ancho, la llama única baja al centro y el cohete despega al centro. `formatos.jpg` muestra los dos.

## Cómo usarla con tu contenido
1. Escribe 8–12 frases de 2–5 palabras (máximo ~26 letras por frase) y marca 3–4 palabras de golpe.
2. Copia `build_edl.py`, cambia solo los textos y, si quieres, las capturas (`src/sitios/`: usa las tuyas, de tus propios sitios).
3. Con música: pon cada corte en un pulso (a 150 pulsos por minuto y 60 fps, un pulso = 24 cuadros).
4. Hoja de cuadros, luego `python3 scripts/kit/proedit.py edl.json salida.mp4`.

## Control de calidad
- Ninguna frase toca la orilla ni queda por debajo de 4 % del lado corto en vertical.
- No se repite el mismo tipo de golpe en planos seguidos.
- No uses nombres, marcas ni capturas de sitios de terceros sin permiso.
- Lo que quedó distinto del original está en `references/analisis.md` (sección «Paridad»): léelo antes de prometer «idéntico».
