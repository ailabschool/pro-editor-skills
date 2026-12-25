---
name: diseno-sonoro-partitura
description: Úsala para decidir qué debe sonar, cuándo y dónde callar en un video hecho por código con Pro Editor, siguiendo la relación entre transición y sonido medida en 30 videos, y luego ponerlo con música y efectos reales de Mixkit y la voz mezclada a −14 LUFS. Necesita Python (NumPy) y ffmpeg.
---

# Diseño sonoro por partitura

Dos pasos: `kit/sonido_partitura.py` lee el EDL y propone **qué suena y cuándo**; `kit/sonoriza.py` lo pone con **grabaciones reales**. Las proporciones salen de medir 30 videos con la voz separada; tabla completa en `references/hipercorte-editorial/SONIDO.md`.

![Los primeros 22 segundos de una pieza: imagen, qué suena y por qué, voz, efectos y música](ejemplo.jpg)

```bash
python3 kit/sonido_partitura.py edl.json --lista                       # propuesta: segundo, tipo de sonido y motivo
# pásala a un sonido.json con efectos reales (el formato está en la skill diseno-sonoro-por-cortes)
python3 kit/sonoriza.py mi_ejemplo --revisa --hoja sonido.jpg          # mide antes de escribir nada
python3 kit/sonoriza.py mi_ejemplo --video mudo.mp4 --voz voz.wav -o final.mp4
```

No uses la propuesta completa: quédate con la mitad que tenga motivo en la imagen. Para que sepa qué transición es cada una, cada plano lleva `"tr"`: `corte`, `barrido/zoom`, `desenfoque`, `suave`, `destello`, `negativo` o `negro` (`partitura.py` lo pone solo).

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

- **Dos de cada tres cortes secos no suenan.** Un efecto en cada corte delata a un principiante.
- **El soplo se adelanta:** empieza unos 190 ms antes y su punto más alto cae en el corte. El impacto cae 7 ms antes.
- **Densidad:** mediana de 68 efectos por minuto, casi todos muy por debajo de la voz.
- **Silencio:** 2.3 paros por minuto, de 0.32 s, antes de la frase que importa.
- **Música:** cede solo 0.8 dB bajo la voz, porque ya está escrita para dejarle espacio.
- **Compás:** con voz, los cortes caen en el golpe lo mismo que al azar. Sin voz, haz que caigan los importantes.

## Efectos con motivo

El odómetro suena a trinquete; la terminal, a teclas; el tablero, a papel y chinche; el reloj, a tictac; la palabra gigante, a impacto con cola grave; la tarjeta negra, a nada. Búscalos en [mixkit.co/free-sound-effects](https://mixkit.co/free-sound-effects/) y anota número y licencia.

## Borrador sin internet

`python3 kit/sonido_partitura.py edl.json mudo.mp4 -o borrador.mp4 --voz voz.wav --caracter tension` sintetiza efectos y música para probar tiempos (`tension`, `asombro`, `melancolia` o `impulso`; necesita `sonido.py` a un lado). Es un borrador: lo que se publica lleva sonido real.

## Límites

El nombre de cada efecto medido se dedujo por reglas espectrales, no de oído. **Escucha la mezcla antes de publicar.**
