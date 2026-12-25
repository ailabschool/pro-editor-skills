---
name: montaje-racimo-palabra-exacta
description: Úsala para editar por código un explicativo o noticia con voz en off donde cada palabra aparece en pantalla justo cuando se dice, en racimo chico junto al sujeto, con ventanas de video, una palabra enorme cada dos o tres escenas, lienzos que alternan (toma, negro, papel, color) y una idea visual dibujada por frase, en 9:16 o 16:9. Cada escena es una función de Python. Necesita Python (OpenCV, Pillow, NumPy) y ffmpeg; trae motor, ejemplo reproducible y verificador.
---

# Montaje en racimo con la palabra exacta

Aquí no hay EDL: **cada escena es una función** que dibuja un cuadro y sabe en qué segundo se dice cada palabra. Sirve cuando la frase pide una imagen que no existe («se salieron de su caja», «24 a 48 por ciento») y hay que inventarla.

![Salida del ejemplo en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

```bash
K=<carpeta de esta skill>/scripts
python3 $K/ver.py $K/ejemplo/luna.py --lista                          # escenas, segundo de entrada y transición
python3 $K/ver.py $K/ejemplo/luna.py hoja.jpg 0 1.3 2.5 3.8 5.6       # cuadros sueltos, en segundos
python3 $K/ver.py $K/ejemplo/luna.py hoja.jpg --cada 10 --cols 10     # hoja de todo el video
python3 $K/verifica.py $K/ejemplo/luna.py                             # reglas y comparación con la huella
python3 $K/ver.py $K/ejemplo/luna.py video.mp4                        # render completo, sin audio
```

Agrega `--formato 16:9` a cualquiera para horizontal.

## Antes de usarla

1. `pip install opencv-python numpy pillow` y **ffmpeg** en el PATH. Las fuentes (Montserrat e IBM Plex Mono, OFL) vienen en `scripts/fonts`.
2. **Material del ejemplo:** seis clips y fotos de NASA que ya están en `material/hipercorte` del repo. Si instalaste solo la skill, baja esa carpeta y apunta `RACIMO_MATERIAL` a ella.
3. **Comprueba tu máquina:** `python3 scripts/verifica.py scripts/ejemplo/luna.py` debe terminar en «Todo listo». Repite con `--formato 16:9`.
4. **Ten la voz ya editada y su `palabras.json`** (`[{"w","s","e"}]`, en segundos). Lo hace `voz-a-palabras-json`. El ejemplo trae uno de ritmo fijo, sin voz.

## Cómo se escribe tu video

Copia `ejemplo/luna.py`. Una función por escena y al final `arma()`:

```python
def g2(c):                                             # llevaban una computadora
    c.f = negro(); c.cam(z=(1.0, 1.07))                # lienzo y cámara que nunca se detiene
    c.ventana('computadora_04', 540, 560, 900, 620, t=0, modo='y', z=(1.35, 1.1))
    c.bloque(112, 1330, [('llevaban una', 1, '500'), ('computadora', 1.75, '700', -4)], tam=74)

def arma():
    d = Doc('luna', AQUI); E = d.E                     # AQUI = carpeta con palabras.json
    E(0, g0); E('@las naves', g1, 'zoom'); E('@llevaban', g2, 'parches')
    return d.cierra(.9)                                # .9 s después de la última palabra
```

- `'@frase'` entra cuando se dice esa frase (busca a partir de la escena anterior); `'@frase-3'`, tres cuadros antes.
- `c.bloque` busca solo el segundo de cada palabra: escribe en pantalla **lo mismo que dice la voz**, sin sinónimos. Si una palabra no está en la voz, entra 0.07 s después de la anterior.
- `c.v('encendió')` da el segundo en que se dice, para que un dibujo se dispare ahí.
- `c.t` segundos de la escena, `c.i` cuadros, `c.q` de 0 a 1.

| Pieza | Qué hace | Opciones que más cambian |
|---|---|---|
| `c.toma(clip, …)` | Video o foto a cuadro lleno | `i` segundo inicial, `z` acercamiento, `fo` punto de interés, `look` (`cine` `frio` `calido` `nat` `noche` `bn` o lista de colores), `luz` |
| `c.ventana(clip, x, y, w, h, …)` | Ventana que se abre y sigue acercándose por dentro | `t`, `modo` (`y` `x` `c` `arriba` `abajo` `izq` `der`), `trat=trama` |
| `c.bloque(x, y, renglones, …)` | El racimo. Renglón: `(texto, escala, estilo, sangría, color)` | `tam`, `al` (`l` `c` `r`), `modo` (`gris` `sube` `bloque` `tecla` `zoom` `corte`) |
| `c.gigante(txt, x, y, px, …)` | Palabra o cifra enorme | `est='200'`, `rz=90` vertical, `dif=True` invierte lo que pisa |
| `c.persona()` | La persona de la última toma, encima del texto | necesita `clip_matte.mp4` (`preparar-material-propio`) |
| `c.recorte(png, x, y, h)` | PNG con transparencia | `trat=trama`, `sombra` |
| `letra_video(c, txt, …)` | El metraje corre dentro de la palabra | lista de clips, `cada` cuadros |
| `c.linea` · `c.rect` · `c.marco` · `c.micro` · `halo` · `tira` | Trazo que se dibuja, bloque, visor, renglón tecleado, luz, línea del año | `t`, `dur` |
| `papel()` · `negro()` · `liso(color)` | Lienzos | |
| Transiciones | `latigo` `zoom` `parches` `tiras` `neg` `flash` `funde` | `('latigo', {'eje': 'y', 'dir': 1})` |

Las que dicen «idea propia» son dibujos de 5 a 15 líneas escritos para esa frase. De eso depende el nivel.

## Reglas

1. **Una idea visual por frase.** Pregunta qué se ve si esa frase fuera cine, no qué texto ponerle. Al menos 4 ideas dibujadas por video, que se entiendan sin leer.
2. **Texto chico, apretado y en minúsculas**; una sola palabra del racimo crece 1.6 a 2.6 veces, en itálica ligera (`'300i'`) o negrita (`'700'`).
3. **Una palabra enorme cada 2 o 3 escenas**, no en todas.
4. **Los lienzos alternan.** Nunca más de dos iguales seguidos; el color pleno, una vez por video.
5. **Metraje a color natural.** Monocromo o trama solo como golpe.
6. **Ritmo en dos velocidades:** ráfagas de 3 a 6 cuadros y luego un plano que se sostiene 1.5 a 3 s.
7. **La mitad de los cortes van secos** o con `parches`/`neg`. Antes de la frase que importa, negro y texto chico al centro.
8. **Cuadro 0 con imagen fuerte.** Es la miniatura.
9. **Zona segura en 9:16:** texto entre x 70–1000 e y 230–1560; abajo tapan las apps. Nada que deba leerse mide menos de 30 px.
10. **Ningún número en pantalla que la voz o tu fuente no digan.**

## Formatos: 16:9 y 9:16

El lienzo es 1080×1920 o 1920×1080 y **las coordenadas son absolutas**: cada escena se compone para los dos. En el ejemplo, `V(vertical, horizontal)` elige la medida. No escales un formato al otro: en horizontal la imagen y el texto van lado a lado; en vertical, uno sobre otro.

## Si algo sale mal

| Si pasa esto | Es por esto | Haz esto |
|---|---|---|
| «no encuentro «…» desde 4.20» | La frase de `'@…'` no está en la voz o ya pasó | Copia las palabras tal cual del `palabras.json`; respeta el orden |
| «No encuentro el material…» | El clip no está en ninguna carpeta | Ponlo en tu carpeta y apunta `RACIMO_MATERIAL` |
| `verifica.py`: «se sale del cuadro» | Palabra larga con escala alta | Baja `tam` o la escala de ese renglón |
| «solo se queda 0.20 s» | La escena siguiente entra encima de la última palabra | Retrasa el corte (`'@frase+4'`) o pasa la palabra a la otra escena |
| Texto blanco sobre fondo claro | El color automático mira solo lo que hay detrás en ese cuadro | Fija `col=HUE` y baja `luz` a 0.8 |
| La foto se repite en espejo en la orilla | El acercamiento no alcanza a llenar el cuadro | Sube `z`, o dibuja con `encuadra(…, borde=cv2.BORDER_CONSTANT)` |
| Se siente plano aunque todo se mueve | Todas las escenas duran lo mismo | Regla 6: junta tres cortes rápidos y sostén el siguiente |
| El render tarda | Cada cuadro cuesta 0.2 a 0.5 s por núcleo | `granja-render-por-tramos`: en paralelo y reanudable |

## Qué sigue

Render con `granja-render-por-tramos`; música con `musica-original-ace-step`; efectos con `diseno-sonoro-partitura`; si una sigla suena repetida, `revision-pronunciacion-voz`; al final, `revision-y-exportacion-final`.

## Créditos

El ejemplo usa material de NASA ([origen de cada clip](../../material/hipercorte/CREDITS.md)). El dato de 72 KB es la memoria fija de la computadora de guía del Apolo: 36,864 palabras de 16 bits. La lámina de catorce escenas es una muestra en miniatura; ese metraje no viene en el repo.
