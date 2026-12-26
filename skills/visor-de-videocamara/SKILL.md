---
name: visor-de-videocamara
description: "Úsala para editar por código un video visto en la pantallita abierta de una videocámara plateada de cinta de los 2000: la cámara se queda en el cuadro y el lugar cambia a ráfagas alumbrado con flash duro; adentro van tus tomas con STBY, REC, reloj, menú amarillo, azul de «sin señal» o visión nocturna; con negativo por bloques, luz quemada, batería de pixel, nieve, aviso y título rojo inflado. Para lanzamientos, eventos, marcas, detrás de cámaras o historias con misterio, en 16:9 o 9:16. Necesita Python (OpenCV, Pillow, NumPy) y ffmpeg; trae ejemplo reproducible y verificador."
---

# Visor de videocámara

La cámara es lo único que no cambia. Atrás pasan lugares que no combinan; en la pantallita, algo se repite. Quien mira arma la historia.

Referencia medida: reel `DWEyfffj-dd` (12.3 s, 4:3, 25 cuadros). Solo lo visual; la partitura completa está en [PARTITURA.md](PARTITURA.md).

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

## Antes de usarla: para que te salga igual

Si eres un agente, no te saltes ningún paso ni entregues con una FALLA abierta.

1. **Instala**: `pip install opencv-contrib-python numpy pillow` y **ffmpeg** en el PATH (Python 3.9 o más nuevo).
2. **Baja los clips** (licencia de Mixkit, no vienen en el repo): `python3 kit/material.py examples/visor_camara`. La cámara y los papeles sí vienen.
3. **Comprueba tu máquina**: `python3 kit/verificar.py examples/visor_camara` debe terminar en «Todo listo».
4. **Con tu contenido**: en `build_edl.py` cambia los clips, y en `arma_papeles.py` los textos de los papeles. La cámara (`src/vc_plata.png`) se queda.
5. **Mira antes del render**: `python3 kit/proedit.py edl.json --sheet hoja.jpg --every 7 --escala 0.4` y `python3 kit/destellos.py edl.json`.

| Si pasa esto | Es por esto | Haz esto |
|---|---|---|
| Parece comercial | Gente sonriendo, tomas bonitas | Cosas comunes fuera de lugar: basura, un camión vacío, un letrero, un animal que se repite |
| La cámara se ve pegada | Fondo tan claro o tan nítido como ella | `luz` del fondo en .20–.55 y `derrame` en .55 |
| Se siente lenta | Planos de más de medio segundo desde el arranque | Los primeros 3 s van en planos de 3 a 7 cuadros |
| `destellos.py` marca falla | Dos `golpes` muy juntos | Sepáralos 10 cuadros o más; máximo 3 por segundo |
| No se lee la pantallita | Plano general adentro | Un solo sujeto y `zoom` de 1.5 o más; el menú, con `alto` .40 o más |
| El flash deja todo gris | `golpes` arriba de 4.5 | Entre 2.2 y 3.4 en papel claro; hasta 4.5 si el plano es oscuro |

## Las reglas medidas
1. **Una sola cámara en todo el video**, con la pantalla en el mismo sitio: centro en x .55–.60, y .46–.62; vidrio al 30 % del alto en 16:9 y 60 % del ancho en 9:16.
2. **Ritmo**: 4.6 cambios bruscos por segundo en la referencia. Se junta al principio y se abre después del segundo 6.
3. **Los cambios se ven por luz**: dos o tres planos oscuros y uno quemado por el flash 2 o 3 cuadros. Oscuro contra oscuro casi no se siente como corte.
4. **Lugar a 10–15 de luz**, con el flash al centro y las orillas hundidas. Media del video: luz 23, contraste 55, saturación 19, calidez 0.
5. **La pantalla es lo más saturado del cuadro**: azul liso, naranja, verde nocturno.
6. **Cada falla sale una vez**: negativo con bloques, luz quemada, batería con nieve, aviso, franjas. Repetida se vuelve filtro.
7. **Papeles arrugados** como fondo: sirven para decir algo sin subtítulo.
8. **Después de tanto golpe, visión nocturna y calma**: ahí se cuenta lo importante.

## Receta
1. Escribe la historia en una línea y escoge lo que se repite en la pantalla (aquí, un gato negro que alguien busca).
2. Junta 8 a 12 clips comunes de 3 a 4 s y 2 o 3 papeles.
3. Arma siete tramos: ráfaga (3 s), negativo y bloques (1 s), quema y título (1.2 s), batería y aviso (1 s), respiro (3 s), noche (1.5 s), cierre (2 s).

```json
{"scene": "vc_cinta", "dur": 6, "look": "none",
 "placa": {"src": "src/vc_plata.png", "vidrio": [[212, 430], [736, 430], [736, 824], [212, 824]]},
 "camara": {"x": 0.545, "y": 0.60, "alto": 0.30, "giro": 0},
 "fondo": {"src": "src/vc_basura.mp4", "c": [0.35, 0.5], "zoom": 1.35, "luz": 0.5, "latigo": [0.6, -0.1]},
 "pantalla": {"src": "src/vc_gato_cama.mp4", "zoom": 1.5, "tinte": "fria", "osd": "STBY", "reloj": 444, "resta": "38min"},
 "golpes": [[0, 3, 3.4]]}
```

## Parámetros de `vc_cinta`
| Clave | Qué hace |
|---|---|
| `placa` | PNG con transparencia de la cámara y las 4 esquinas de su vidrio, en pixeles de la placa. `arma_camara.py` hace la del ejemplo |
| `camara` | `x`, `y` (centro del vidrio), `alto` (fracción del cuadro), `giro`; en vertical `x_v`, `y_v`, `escala_v` (la batería también lleva `y_v`) |
| `fondo` | `src`, `in`, `vel`, `c`/`c_v`, `zoom`/`zoom_v`, `giro`, `luz`, `sat`, `tono` (B, G, R), `desenfoque`, `latigo` (barrido: cuadros por segundo en x, y) |
| `pantalla` | igual que en `vc_visor`, más `modo`: `video` · `azul` · `negro` · `noche`; `menu` {`titulo`, `opciones`, `elige` [[cuadro, renglón]]}, `sin_datos`, `resta`, `cambios` |
| `golpes` | flash: [[desde, hasta, fuerza]]; `expo` lo deja fijo |
| `negativo`, `bloques` | `true` o [de, a]; cuadros en que lo anterior se va por bloques |
| `parte` | medio cuadro se queda en el plano anterior: {`x`, `corre`, `y`} |
| `aplasta` | {`de`} tres franjas comprimidas que se acomodan |
| `quema` | {`de`, `a`, `tope`, `baja`} fuga de luz roja a blanca |
| `titulo` | {`t`, `de`, `a`, `x`, `y`} letra roja inflada con su sombra blanca |
| `bateria` | {`de`, `barras`, `cada`, `aplasta`, `x`, `y`, `u`} |
| `ventanas`, `aviso` | recuadros con nieve; pantalla completa {`titulo`, `lineas`, `lineas_v`} |

### La otra escena: `vc_visor`
Sirve cuando tienes una toma filmada de una cámara en tripié: sigue las 4 esquinas de su pantalla y deja que la toma salga a llenar el cuadro.
Claves: `placa` {`src`, `pantalla`, `silueta`, `encuadre`}, `pantalla`, `fondo`, `sale` {`en`, `dur`, `vuelve`}, `falla`, `mano`, `derrame`, `luz_camara`.

## Hacer tu propia cámara
`examples/visor_camara/arma_camara.py` parte de una foto libre de una videocámara sobre blanco: recorta, borra marcas y rótulos, la pasa de negro a plata,
la gira como la ve quien graba y le modela el marco de la pantalla. Con otra foto cambia el polígono, la bisagra (`bis`) y las cajas de los rótulos.

## Errores comunes
- Mostrar en la pantalla algo mejor filmado que el lugar: ahí adentro todo va recortado y con poca resolución.
- Poner el título al principio: necesita que ya se haya entendido la cámara.
- Usar las fallas como transición de cada corte.
- Subtítulos encima: compiten con los datos de la pantalla.

## Formatos: 16:9 y 9:16
`python3 build_edl.py` escribe `edl.json` y `edl_916.json`. En vertical el vidrio ocupa 44 a 60 % del ancho, la cámara se sale por la derecha, el título llena el ancho y
el aviso se parte en renglones cortos (`lineas_v`).

![formatos](formatos.jpg)

**Muestra con música y efectos**: [ver el video](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/visor-de-videocamara.mp4) (720p). El motor entrega el video sin audio; el sonido se pone después con `diseno-sonoro-partitura` o `diseno-sonoro-por-cortes`.

**Nivel de paridad**: hoja lado a lado con el reel: 4.0 cambios por segundo contra 4.6, luz 21 / 23, contraste 62 / 55, saturación 22 / 19, calidez 1 / 0. Por debajo: el cuerpo de la cámara sale de una foto fija (no cambia de reflejos al moverse), no hay mano que la sostenga, y los lugares son clips de banco, no una noche filmada con la misma cámara.
