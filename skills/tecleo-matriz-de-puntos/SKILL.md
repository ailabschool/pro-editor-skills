---
name: tecleo-matriz-de-puntos
description: Úsala para hacer por código una pieza de pura tipografía «tecleada» (frases con cursor sobre papel con líneas de barrido, letras en cajas inclinadas, caja de texto sobre capturas que cambian cada 0.2 s, pila de tarjetas, palabra enorme en matriz de celdas, ráfaga de pixeles, llamas, anillo de luces y cohete), en 16:9 o 9:16. Necesita Python (OpenCV, Pillow, NumPy) y ffmpeg; trae ejemplo reproducible y verificador.
---

# Tipografía tecleada con matriz de puntos

Estilo medido cuadro por cuadro en un video de 20 s (1920×1080, 60 fps, música a 150 pulsos por minuto) y rehecho con el
motor `proedit` + el plugin `tm_tecleo_matriz`. No usa video grabado: todo es texto, formas dibujadas y capturas de
sitios (en el ejemplo, 16 sitios inventados que dibuja el propio `build_edl.py`). Solo visual; la música va aparte.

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
| `tm_tecleo` | Frase que se teclea sobre papel, negro o color; en negro lleva resplandor | `texto`, `cada` (cuadros por letra: 2; 4 para algo lento), `cursor` `"_"` o `"|"`, `cursor_fin`, `pausas`, `golpe`, `tam`, `renglones`, `alinea`, `deriva`, `brillo`, `fondo`, `rueda {en, a, viaje}` (dígitos que ruedan), `destellos [[cuadro, n]]`, `nubes`, `listo` |
| `tm_golpe` | Palabra blanca sobre negro, una caja inclinada por letra sobre un arco, guía punteada y coordenadas | `texto` (1 palabra, hasta 8 letras), `alto`, `curva`, `giro`, `sale` |
| `tm_caja` | Caja de texto inclinada sobre capturas borrosas que cambian en seco | `texto`, `fondos` (lista de imágenes), `cada_fondo` 12, `cada`, `etiquetas`, `claro`, `foco`, `ciclo` |
| `tm_pila` | Tarjetas que caen desde la cámara, llenan el cuadro y entierran la frase; termina en mosaico | `texto`, `tarjetas`, `cuantas` 30, `rompe` 16 |
| `tm_palabra` | Palabra enorme hecha de celdas; entra desde muy cerca y se deshace | `texto`, `alto`, `desde` 5, `entra`, `destello` 3, `cajas`, `separa`, `sale` |
| `tm_rafaga` | Ráfaga radial de pixeles con frase tecleada; la última palabra se desprende | `texto`, `colores`, `sube`, `baja [a, b]`, `cae {desde, dur, palabra, alto}` |
| `tm_llama` | Una o varias llamas en matriz con texto | `texto`, `llamas [{x, y, alto, ancho, en, tinte, crece}]`, `campo {cuantas, paletas}`, `chispas`, `destello`, `destello_fin` |
| `tm_anillo` | Anillo de puntos de luz que se dibuja y cambia de color | `texto`, `puntos` 18, `traza` 36, `cambia` 48, `colores_a`, `colores_b`, `destello` |
| `tm_cohete` | Cohete que despega; el humo llena el cuadro y aclara | `texto`, `texto2` (si empieza igual que `texto`, la primera palabra no se mueve), `despega`, `lleno`, `destello`, `semilla`; la salida a papel es automática |

Efectos por plano (`"post"`): `tm_matriz` pasa cualquier plano por la matriz de celdas (`celda`, `gana`, `mix`, `modo`: `"cuadros"`, `"trama"` o `"barras"`, `tope`, `satura`);
`tm_acabado` pone líneas de barrido y franja espectral (`ca`: 1 = 0.4 % del lado corto en la orilla; `scan`). Sirven sobre video de otras skills.

## Reglas medidas
- **Ritmo**: 60 fps. Los cortes caen cada 48 cuadros (2 pulsos) en el arranque y cada 12 cuadros (0.2 s) en la sección
  de capturas. Planos de golpe: 42–108 cuadros. Destellos de matriz: 4–5 cuadros. Golpe blanco al entrar: 3 cuadros.
- **Tecleo**: 1 letra cada 2 cuadros en frases; 1 cada 4 en el reloj inicial. El cursor se queda parpadeando al final.
- **Papel**: gris claro al centro, más oscuro hacia las esquinas, con vetas horizontales finas; franja de color azul hacia afuera y roja hacia adentro.
- **Texto**: sans de peso normal, tinta casi negra, alto de mayúscula ≈ 9 % del lado corto; blanco en negrita sobre negro.
- **Matriz**: tres dibujos de celda medidos (cuadros, trama y barras); la celda se achica sola si la palabra es larga. El brillo decide el dibujo de la celda, no su color.
- **Color de las capturas**: son fondo, no protagonistas. Todas pasan por la misma tinta (papel gris, hueso y noche) y el único acento
  es la brasa de la llama; `_etalona()` de `build_edl.py` les deja 16 a 62 % de su saturación y sin blancos ni negros puros. Con
  capturas a todo color (amarillo, magenta, azul de botón) la pila parece un muestrario: pásalas por la misma función.
- **Una idea por plano** y nunca dos golpes del mismo tipo seguidos.

## Formatos: 16:9 y 9:16
`python3 build_edl.py --formato 16:9` o `--formato 9:16`. Los tamaños van en fracción del lado corto y el texto se reduce solo si no cabe en el área segura; en vertical el golpe va a una palabra por arco, la caja se sale por la derecha como en el original y el cohete despega a la izquierda. `formatos.jpg` muestra los dos.

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

**Muestra con música y efectos**: [ver el video](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/tecleo-matriz-de-puntos.mp4) (720p). El motor entrega el video sin audio; el sonido se pone después con `diseno-sonoro-partitura` o `diseno-sonoro-por-cortes`.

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

## Piezas que embonan

![Piezas de apoyo con esta misma piel, en 16:9 y 9:16](embona.jpg)

Esta skill es un **bloque**: se junta con otras en un mismo video. Antes le va bien una frase sobre papel gris; después, el resultado real en pantalla. Estas 3 piezas salen ya con su fondo, letra, color y movimiento:

1. **Lista.** Qué entregó la caja después de teclear.
   ```json
   {"pieza": "lista", "dur": 110, "titulo": "En *diez* minutos", "puntos": ["Una página", "Tres versiones", "Cero reuniones"], "piel": "tecleo-matriz-de-puntos"}
   ```
2. **Comparación.** Cuánto tardaba antes.
   ```json
   {"pieza": "comparacion", "dur": 84, "a": {"valor": 3, "sufijo": " semanas", "texto": "con agencia"}, "b": {"valor": 1, "sufijo": " tarde", "texto": "con esto"}, "piel": "tecleo-matriz-de-puntos"}
   ```
3. **Cierre.** Llamado que también se teclea.
   ```json
   {"pieza": "cierre", "dur": 60, "texto": "Pruébalo *hoy*", "marca": "Tu marca", "cuenta": "@tucuenta", "piel": "tecleo-matriz-de-puntos"}
   ```

Los textos y números son de relleno: pon los tuyos, con su fuente. Para armar el video, junta tus planos y estas piezas en un `montaje.json` y deja que el ensamblador elija las uniones y avise si algo no cuadra:

```json
{"piel": "tecleo-matriz-de-puntos", "fps": 24, "bloques": [{"edl": "scripts/examples/…/edl_169.json", "de": 0, "a": 96}, {"pieza": "…", "dur": 60}, {"src": "tu-toma.mp4", "dur": 72}]}
```

```bash
python3 scripts/kit/bloques.py montaje.json --formato 9:16 --render
python3 scripts/kit/bloques.py --continua tecleo-matriz-de-puntos
python3 scripts/kit/bloques.py --combina tecleo-matriz-de-puntos
```

- **Pega directo con**: `montaje-biografia-texto-grande`, `comparativa-boceto-final`, `kinetic-typography-video-ensayo`, `frase-apilada-tipografias`, `ensayo-visual-objetos-tipografia`.
- **Con puente**: `montaje-relleno-fractal`, `glitch-onirico-terminal`, `ai-lab-school`.
- **Evita juntarla con**: `documental-filosofia-grabado`, `comic-edit`, `cinematic-text-behind-character`.

Más sobre esto en `montaje-por-bloques`, `que-estilos-combinan` y `como-encajar-bloques`.
