# Director de personajes

Elige qué skill usar en cada tramo de un video de personaje. Le das el guion con una intención por frase y devuelve un plan con tiempos, varias opciones que se pueden ver y las skills en su orden. Recuerda los episodios anteriores para no repetir su orden visual.

## Así se ve

Tres personajes con la misma skill, en 16:9 y en 9:16: Sintel, el conejo de «Big Buck Bunny» y Spring. Cambian la letra, el color, el ritmo y el orden de las piezas.

<img src="../../docs/galeria/ligera/director-de-personajes-formatos.webp" width="960" alt="director-de-personajes: tres personajes en movimiento, 16:9 y 9:16">

Los tres salen de su ficha, sin montar nada a mano. Tomas: © Blender Foundation, CC BY ([créditos](../../examples/personajes_sintel/CREDITS.md)).

## Cuadro por cuadro

![Los tres casos cuadro por cuadro](formatos.jpg)

## Úsala

- **Instalarla en Claude:** viene dentro del paquete `retrato-de-personaje`, con toda la familia. Descarga las partes ([1](../../dist/retrato-de-personaje.skill.part00) · [2](../../dist/retrato-de-personaje.skill.part01) · [3](../../dist/retrato-de-personaje.skill.part02) · [4](../../dist/retrato-de-personaje.skill.part03)) y júntalas: `cat retrato-de-personaje.skill.part* > retrato-de-personaje.skill`.
- **Guía completa:** [`SKILL.md`](SKILL.md) · **El flujo de principio a fin:** [`FLUJO.md`](../../docs/personajes-de-cine/FLUJO.md)
- **Ejemplo editable:** [Sintel](../../examples/personajes_sintel/ficha.json) · [el conejo](../../examples/personajes_conejo/ficha.json) · [Spring](../../examples/personajes_spring/ficha.json)
- **El mismo guion con dos planes:** [plan 1](../../examples/personajes_director/plan.md) · [plan 2](../../examples/personajes_director/plan-2.md)
- **Necesita:** Python (OpenCV, Pillow, NumPy) y ffmpeg.

[← Todas las skills](../../README.md) · [Personajes de cine](../../docs/personajes-de-cine/README.md)
