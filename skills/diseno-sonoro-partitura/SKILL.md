---
name: diseno-sonoro-partitura
description: Úsala para ponerle diseño sonoro y música original a un video hecho por código con Pro Editor, siguiendo la relación entre transición y sonido medida en 30 videos (qué suena, cuánto antes del corte, dónde callar), con mezcla de voz a −14 LUFS. Necesita Python (NumPy) y ffmpeg.
---

# Diseño sonoro por partitura

`kit/sonido_partitura.py` lee el EDL, decide qué suena y cuándo, sintetiza efectos y música (sin muestras ni melodías de terceros) y mezcla la voz. Las proporciones salen de medir 30 videos con la voz separada; tabla completa en `references/hipercorte-editorial/SONIDO.md`.

![Los primeros 22 segundos de una pieza: imagen, qué suena y por qué, voz, efectos y música](ejemplo.jpg)

```bash
python3 kit/sonido_partitura.py edl.json mudo.mp4 -o final.mp4 --voz voz.wav --caracter tension   # tension | asombro | melancolia | impulso
python3 kit/sonido_partitura.py edl.json --lista                                                  # qué sonaría, sin escribir nada
python3 kit/sonido_partitura.py edl.json mudo.mp4 -o final.mp4 --voz voz.wav --efectos references/hipercorte-editorial/sonido/<id>.json
```

## Antes de usarla

1. `pip install numpy` y **ffmpeg** en el PATH. SciPy es opcional: sin él sale el mismo audio.
2. Comprueba tu máquina con el EDL de ejemplo; debe terminar en «escrito prueba.wav», sin errores:
   `python3 kit/sonido_partitura.py examples/hipercorte_editorial/edl.json --wav prueba.wav`
3. Deja `sonido.py` junto a `sonido_partitura.py`: lo usa para leer y escribir audio.

Para que sepa qué transición es cada una, cada plano lleva `"tr"`: `corte`, `barrido/zoom`, `desenfoque`, `suave`, `destello`, `negativo` o `negro` (`partitura.py` lo pone solo).

## Lo que se midió

| Transición | Lleva algún efecto | Por azar sería |
|---|---|---|
| destello | 59 % | 30 % |
| barrido o zoom | 50 % | 32 % |
| negativo | 49 % | 31 % |
| desenfoque | 42 % | 28 % |
| corte seco | 35 % | 30 % |
| disolvencia | 32 % | 31 % |
| negro | 32 % | 28 % |

- **Dos de cada tres cortes secos no suenan.** Poner un efecto en cada corte delata a un principiante.
- **El soplo se adelanta:** empieza unos 190 ms antes y su punto más alto cae en el corte (+1 ms). El impacto cae 7 ms antes.
- **Densidad:** mediana de 68 efectos por minuto, casi todos muy por debajo de la voz.
- **Silencio:** 2.3 paros por minuto, de 0.32 s. Van antes de la frase que importa.
- **Música:** cede solo 0.8 dB bajo la voz, porque ya está escrita para dejarle espacio. Los cortes no van a tempo más que por azar: van con la voz.

## Efectos con motivo

El odómetro suena a trinquete; la terminal, a teclas; el tablero, a papel y chinche; el reloj, a tictac; la palabra gigante, a impacto con cola grave; la tarjeta negra, a nada.

## Límites

Óyelo terminado en `examples/historia_con_evidencia/videos/` (tres piezas con voz, efectos y música hechos con esto).

El nombre de cada efecto se dedujo por reglas espectrales, no de oído; papel, metal, campana y tecleo aparecieron pocas veces. **Escucha la mezcla antes de publicar.** Si la voz se pierde, baja la música con `--caracter melancolia` o revisa que la voz venga limpia.
