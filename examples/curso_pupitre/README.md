# Ejemplos de `curso-pupitre-dilema`

Veinte piezas en 720p, 16:9, con sonido sintetizado por la propia skill. Cada una sale de un guion en JSON: ábrelo, cambia los textos y corre

```bash
python3 skills/curso-pupitre-dilema/scripts/largo.py skills/curso-pupitre-dilema/scripts/clips/clip-9-3-vacunas.json --out salida
```

Los que usan solo la toma `plano` corren sin Blender. Los que enseñan el pupitre, el aula o la sala piden renderizar antes las placas una vez (`placas.py`); no van en el repo porque pesan cientos de MB.

![Muestras](../../skills/curso-pupitre-dilema/muestra.jpg)

## Dilemas y escenarios

| Clip | Qué enseña | Escenas | Guion |
|---|---|---|---|
| [▶ clip-1-1-ocho-horas](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/examples/curso_pupitre/videos/clip-1-1-ocho-horas.mp4) | Dilema con cuenta regresiva: la otra Tierra crece, chocan y el reactivo espera respuesta | `choque`, `examen`, `abierto` | [json](../../skills/curso-pupitre-dilema/scripts/clips/clip-1-1-ocho-horas.json) |
| [▶ clip-1-5-cuantas-veces](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/examples/curso_pupitre/videos/clip-1-5-cuantas-veces.mp4) | Mundos que se deshacen uno por uno, con contador | `pantalla` `serie` | [json](../../skills/curso-pupitre-dilema/scripts/clips/clip-1-5-cuantas-veces.json) |
| [▶ clip-1-9-la-misma-decision](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/examples/curso_pupitre/videos/clip-1-9-la-misma-decision.mp4) | La misma decisión, dos desenlaces | `pantalla` `lista` | [json](../../skills/curso-pupitre-dilema/scripts/clips/clip-1-9-la-misma-decision.json) |
| [▶ clip-2-1-la-regla](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/examples/curso_pupitre/videos/clip-2-1-la-regla.mp4) | Rótulo y dos universos que se enciman | `rotulo`, `choque` | [json](../../skills/curso-pupitre-dilema/scripts/clips/clip-2-1-la-regla.json) |
| [▶ clip-3-2-la-palanca](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/examples/curso_pupitre/videos/clip-3-2-la-palanca.mp4) | El dilema del tren, y la versión en que no decidir no salva a nadie | `pantalla` `vias` | [json](../../skills/curso-pupitre-dilema/scripts/clips/clip-3-2-la-palanca.json) |
| [▶ clip-3-4-dos-reyes](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/examples/curso_pupitre/videos/clip-3-4-dos-reyes.mp4) | Dos deberes frente a frente | `pantalla` `lista` | [json](../../skills/curso-pupitre-dilema/scripts/clips/clip-3-4-dos-reyes.json) |
| [▶ clip-3-8-el-otro-namor](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/examples/curso_pupitre/videos/clip-3-8-el-otro-namor.mp4) | Dos mundos que se apuntan con la misma frase | `pantalla` `espejo` | [json](../../skills/curso-pupitre-dilema/scripts/clips/clip-3-8-el-otro-namor.json) |
| [▶ clip-4-1-las-cuentas-de-tony](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/examples/curso_pupitre/videos/clip-4-1-las-cuentas-de-tony.mp4) | Una casilla contra diez | `pantalla` `proporcion` | [json](../../skills/curso-pupitre-dilema/scripts/clips/clip-4-1-las-cuentas-de-tony.json) |
| [▶ clip-4-2-los-dos-peter](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/examples/curso_pupitre/videos/clip-4-2-los-dos-peter.mp4) | Dilema en el pupitre: la palanca va a A y regresa | `examen`, `palanca`, `banco` | [json](../../skills/curso-pupitre-dilema/scripts/clips/clip-4-2-los-dos-peter.json) |
| [▶ clip-4-5-que-planeta-merece](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/examples/curso_pupitre/videos/clip-4-5-que-planeta-merece.mp4) | La palanca duda entre B y A | `examen`, `palanca` | [json](../../skills/curso-pupitre-dilema/scripts/clips/clip-4-5-que-planeta-merece.json) |
| [▶ clip-5-el-volado](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/examples/curso_pupitre/videos/clip-5-el-volado.mp4) | La moneda sube, gira y cae | `pantalla` `volado` | [json](../../skills/curso-pupitre-dilema/scripts/clips/clip-5-el-volado.json) |
| [▶ clip-7-1-namor-siguio](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/examples/curso_pupitre/videos/clip-7-1-namor-siguio.mp4) | Ocho mundos deshechos | `pantalla` `serie` | [json](../../skills/curso-pupitre-dilema/scripts/clips/clip-7-1-namor-siguio.json) |
| [▶ clip-9-3-vacunas](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/examples/curso_pupitre/videos/clip-9-3-vacunas.mp4) | 1 de cada 4 contra 1 de cada 500 | `pantalla` `proporcion` | [json](../../skills/curso-pupitre-dilema/scripts/clips/clip-9-3-vacunas.json) |
| [▶ clip-9-4-pakistan](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/examples/curso_pupitre/videos/clip-9-4-pakistan.mp4) | Una cifra grande | `pantalla` `dato` | [json](../../skills/curso-pupitre-dilema/scripts/clips/clip-9-4-pakistan.json) |
| [▶ clip-10-2-alguien-alla](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/examples/curso_pupitre/videos/clip-10-2-alguien-alla.mp4) | Espejo y reactivo abierto | `espejo`, `abierto` | [json](../../skills/curso-pupitre-dilema/scripts/clips/clip-10-2-alguien-alla.json) |
| [▶ clip-alerta-incursion](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/examples/curso_pupitre/videos/clip-alerta-incursion.mp4) | Alerta en rojo: aula, pupitre, pantalla completa | `pantalla` `alerta` | [json](../../skills/curso-pupitre-dilema/scripts/clips/clip-alerta-incursion.json) |

## Formas de presentarlo

| Video | Qué enseña | Guion |
|---|---|---|
| [▶ video-en-pantalla-y-proyector](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/examples/curso_pupitre/videos/video-en-pantalla-y-proyector.mp4) | Un clip presentado en el tubo y proyectado en la sala | [json](../../skills/curso-pupitre-dilema/scripts/guion_video.json) |
| [▶ pantalla-completa](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/examples/curso_pupitre/videos/pantalla-completa.mp4) | Ocho escenas a cuadro completo, sin Blender | [json](../../skills/curso-pupitre-dilema/scripts/guion_plano.json) |
| [▶ dilema-pupitre-3d](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/examples/curso_pupitre/videos/dilema-pupitre-3d.mp4) | Un dilema de principio a fin en el pupitre | [json](../../skills/curso-pupitre-dilema/scripts/ejemplo/dilema.json) |
| [▶ incursion-dos-mundos](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/examples/curso_pupitre/videos/incursion-dos-mundos.mp4) | Dos mundos que chocan, vistos en el pupitre | [json](../../skills/curso-pupitre-dilema/scripts/choque.json) |

Los textos hablan de personajes de cómic para plantear los dilemas; las imágenes son diseño propio y no incluyen dibujos, logotipos ni recortes de ninguna obra. Créditos en [`CREDITS.md`](../../skills/curso-pupitre-dilema/CREDITS.md).
