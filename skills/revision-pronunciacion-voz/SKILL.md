---
name: revision-pronunciacion-voz
description: Úsala cuando una voz sintética diga raro una sigla o una marca, repita una sílaba («OpenAI» que suena «OpenAIAI») o antes de publicar cualquier locución hecha con IA, para oírla por fonemas, ver la repetición en una gráfica y quitarla sin regenerar la voz ni mover los tiempos del video. Necesita Python (allosaurus, praat-parselmouth, NumPy, SciPy, matplotlib) y ffmpeg.
---

# Revisar y arreglar la pronunciación de una voz

Caso real: el guion decía «Open Ei Ai» para que la voz pronunciara bien «OpenAI», y la voz dijo **«Open Ei Ai Ai»**. El transcriptor normal escribió «OpenAI» y nadie lo notó hasta oír el video terminado. Con esto se detecta en un minuto y se arregla sin gastar otra toma.

![Antes: F2 baja dos veces, dos «ai». Después: una sola, y lo que sigue no se movió](ejemplo.jpg)

La línea azul (F2) dice qué tan adelante va la lengua: en «i» sube, en «a» baja. **Cada valle es una «a».** Arriba hay dos (20.30 y 20.49 s); abajo, una.

```bash
K=<carpeta de esta skill>/scripts
python3 $K/fonemas.py voz.mp3 --palabras palabras.json --busca "Open Ei Ai" "Ei Ai Lab"      # qué suena de verdad
python3 $K/formantes.py --cuenta voz.mp3@20.10@0.56                                          # cuántas «a»
python3 $K/formantes.py antes.png "voz.mp3@19.6@1.15@OpenAI"                                 # la gráfica
python3 $K/arregla.py voz.mp3 voz_nueva.mp3 casos.json                                       # quita la sílaba de más
```

Cada tramo se escribe `archivo@inicio@duración@título`, en segundos.

## Antes de usarla

1. `pip install allosaurus praat-parselmouth numpy scipy matplotlib` y **ffmpeg** en el PATH. La primera vez, allosaurus baja su modelo.
2. `python3 scripts/prueba.py` debe terminar en «Todo listo». Fabrica por fórmula un «ei-ai-ai», lo detecta y lo arregla; no usa la voz de nadie ni allosaurus.
3. **Guarda la voz original aparte.** `arregla.py` no escribe encima de ella.

## Pasos

1. **Haz la lista de palabras de riesgo:** siglas, marcas, nombres en otro idioma, números y todo lo que el guion escriba «como suena».
2. **Oye los fonemas** con `fonemas.py`. No uses un transcriptor de palabras para esto: corrige con el contexto y esconde el error. En el caso real:

   | | Lo que sonó |
   |---|---|
   | Antes | `o p e n e ʝ a i a i s e` |
   | Después | `o p e n e a i s e` |

3. **Confírmalo en la gráfica.** El modelo de fonemas también se equivoca; dos valles de F2 donde debía haber uno, no.
4. **Escribe `casos.json`** leyendo los segundos en la gráfica:

   ```json
   [{"n": "OpenAI", "p1": 20.21, "p2": 20.38, "ini": 19.69, "fin": 20.665, "f": 1.10, "hueco": 20.665}]
   ```

   `p1` y `p2` son dos crestas de F2 seguidas: la boca está igual, así que el corte no se oye. `ini` y `fin` encierran la palabra; `hueco` es un silencio natural pegado a ella.
5. **Arregla.** El script busca el punto exacto donde las dos ondas coinciden, empalma en 10 ms, alarga un poco lo que queda (sin cambiar el tono) y completa con silencio en el hueco. **La voz dura lo mismo**: no hay que tocar `palabras.json`, el montaje ni los efectos.
6. **Vuelve a pasar `fonemas.py` y `--cuenta`** sobre el archivo nuevo, y óyelo con audífonos.
7. Une otra vez el audio al video. La imagen no cambia.

![La prueba incluida, con un sonido fabricado por fórmula](prueba.jpg)

## Si algo sale mal

| Si pasa esto | Es por esto | Haz esto |
|---|---|---|
| «parecido bajo» (menos de 0.60) | `p1` y `p2` no están en el mismo punto de la vuelta | Muévelos 10 ms hacia la cresta de F2. En el caso real dio 0.70 a 0.84 |
| Se oye un clic | El hueco no era silencio | Elige otro donde la gráfica esté en blanco |
| La palabra suena estirada | `f` muy alto | Déjalo entre 1.06 y 1.10; el resto que lo cubra el silencio |
| La palabra suena apurada | Se quitó mucho y no se alargó | Sube `f` a 1.10 |
| `fonemas.py` marca algo que suena bien | Hay una «a» antes de la palabra («sigue **a** Ei Ai») | Revisa la gráfica desde el inicio de la palabra |
| F2 salta por todos lados | Consonante, ruido o música debajo | Usa la voz sola, sin mezcla; mide solo la parte de vocales |
| Voz grave: F1 y F2 se confunden | El tope de 5200 Hz es para voz aguda | En `curvas`, `tope=5000` |
| El error es otra palabra, no una repetición | Esto solo quita lo que sobra | Regenera la frase con otra escritura en el guion |

## Para que no vuelva a pasar

- Escribe la sigla en el guion como suena y **prueba esa frase sola** antes de generar la voz completa.
- Prueba dos o tres escrituras («Open A I», «Open Ei Ai», «OpenAI») y quédate con la que tenga los fonemas correctos.
- En pantalla, siempre el nombre bien escrito.

## Límites

Arregla repeticiones de vocales y diptongos. No cambia acentos ni inventa sonidos que faltan. Úsala con voces tuyas o con permiso. allosaurus tiene licencia GPL-3.0: aquí se instala aparte y no se copia; `fonemas.py` carga su modelo aceptando solo tensores, sin ejecutar código ajeno.
