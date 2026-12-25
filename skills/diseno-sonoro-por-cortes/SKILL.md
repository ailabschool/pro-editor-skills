---
name: diseno-sonoro-por-cortes
description: Úsala cuando un video editado por código con Pro Editor está mudo o solo tiene voz, para ponerle música y efectos reales de Mixkit que caen en los cortes del EDL, escritos en un sonido.json, mezclar tu voz con la música bajando debajo y dejarlo a −14 LUFS con pico de −1.5 dB. Baja los archivos solo y comprueba niveles. Necesita Python (NumPy), ffmpeg e internet la primera vez.
---

# Diseño sonoro por cortes

El motor entrega un MP4 mudo. `kit/sonoriza.py` le pega música y efectos **grabados de verdad**, escritos en un `sonido.json` junto al EDL: qué pista, desde qué segundo, qué efecto cae en qué segundo y a qué volumen.

![Doce segundos de un montaje con los sonidos de cada corte](ejemplo.jpg)

**Dilo al entregar:** esto se comprueba con medidores, no de oído. Escucha la pieza completa antes de publicarla.

## Oye uno terminado

```bash
pip install numpy pillow          # y ffmpeg en el PATH
python3 kit/sonoriza.py examples/palabra_gotica --lista                       # qué suena y cuándo, sin escribir nada
python3 kit/sonoriza.py examples/palabra_gotica --video mudo.mp4 -o final.mp4 # sin --video, renderiza primero
```

La primera vez baja los archivos de Mixkit a `.cache/sonido/`, que git ignora. Si no hay red, se detiene y dice qué archivo falta y dónde ponerlo.

## El tuyo, en seis pasos

1. **Termina la imagen.** Si después cambias el EDL, los golpes se corren.
2. **Escribe una frase con la idea del sonido.** Por ejemplo: «una campana que crece en cada vuelta y un segundo de silencio antes de *hoy*». Si no te sale la frase, todavía no elijas pista.
3. **Elige una sola pista** en [mixkit.co/free-stock-music](https://mixkit.co/free-stock-music/), por tema y no por volumen, y busca el tramo que cae en tus cortes:
   `python3 kit/sonoriza.py --casa pista.mp3 --edl edl.json`
4. **Copia el `sonido.json` de un ejemplo parecido** y cambia los segundos. Los cortes salen con `--lista`.
5. **Revisa sin escribir video:** `--revisa --hoja sonido.jpg`. Te dice cuántos cortes caen en un golpe contra lo que daría el azar, qué efecto se repite, cuál solo se oye con audífonos, y dibuja el espectrograma con los cortes encima.
6. **Mezcla y escucha** con audífonos y con la bocina del celular.

## `sonido.json`

```json
{
 "idea": "Al soltar la barra, la música se va con ella",
 "musica": {"titulo": "…", "autor": "…", "url": "https://assets.mixkit.co/music/679/679.mp3",
  "tramos": [{"de": 0, "a": 12.5, "ini": 47.67, "vel": 1.008, "vol": 0},
             {"de": 12.5, "a": 14.5, "vol": -6, "agudos": 700}]},
 "efectos": [{"s": 2.02, "url": "https://assets.mixkit.co/active_storage/sfx/2116/2116.wav", "vol": -3, "pan": 0.2, "pico": 1.11, "antes": 0.06, "cola": 0.7}],
 "calla": [[15.27, 16.24]]
}
```

- `s` es el segundo del **golpe**, no el del inicio. `pico` dice en qué segundo del archivo está ese golpe.
- Un tramo sin `ini` sigue la misma pista: así la bajas, la tapas (`agudos`) o le quitas el bajo (`graves`) sin perder el compás.
- `vel` cambia velocidad y tono. En la música, entre 0.96 y 1.04.
- `baja` hace que la música ceda esos decibeles mientras suena el efecto.

Para el vertical con otros tiempos, agrega `sonido_916.json`; si los cortes son los mismos, sirve uno para los dos.

## Reglas

- **No suena cada corte.** Un efecto cada dos o tres.
- El barrido empieza de 100 a 250 ms antes y su punto más alto cae en el corte. El golpe cae en el corte.
- **Un silencio antes del momento principal** vale más que otro golpe.
- El efecto sale de lo que se ve: tijera, interruptor, lápiz, motor. Un «whoosh» genérico es el último recurso.
- No repitas un efecto antes de un segundo, salvo que la imagen también repita.
- Un golpe muy grave no existe en un celular: ponle encima algo más agudo.
- Campanas y tonos van en la tonalidad de la música, o suenan a error.

De dónde salen los números: [references/generales/sonido.md](../../references/generales/sonido.md).

## Con voz

`--voz voz.wav`: la voz manda y la música baja debajo. Los subtítulos siguen saliendo de la voz, no de la música.

## Licencia

Revisa cada pista por su número. La música «Free» de Mixkit vale en redes y web, también comercial; no en TV, radio, discos ni videojuegos. Los efectos sí valen ahí. Ninguno se reparte suelto, y por eso los archivos no vienen en el repo: solo sus direcciones, con autor y licencia en el `CREDITS-sonido.md` de cada ejemplo.

## Sin internet

`kit/sonido.py` sigue ahí como borrador: sintetiza tics y barridos para probar tiempos. No lo publiques como versión final.
