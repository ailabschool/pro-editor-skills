---
name: licencias-de-clips
description: "Úsala antes de renderizar o entregar un video con clips de Mixkit, para saber cuáles permiten uso comercial y cuáles son solo de uso personal, encontrar clips repetidos y detener los vetados (gestos ofensivos, logotipos, máscaras con dueño); revisa un EDL o un guion de escenas completo con un comando. Necesita solo Python y curl."
---

# Licencias de clips: libre no es lo mismo que gratis

![Lo que dice la auditoría de un EDL con dos clips que no se pueden usar](muestra.jpg)

## La lección
**Mixkit tiene dos licencias y en el buscador se ven igual.** La *Stock Video Free License* permite uso comercial. La *Restricted License* es solo de uso personal: no sirve para la cuenta de una marca, ni en un anuncio, ni en el video de un cliente. De unos 1,550 clips que revisamos, 745 eran restringidos, y ya estaban metidos en doce videos terminados.

**La señal**: el clip libre se puede bajar en 1080; el restringido solo en 720 (1080 responde 403). Se comprobó con 12 clips cuya ficha dice la licencia. Es una señal, no un contrato: en un trabajo importante, abre la ficha y lee.

## Úsala así
```bash
python3 scripts/kit/licencias.py 41650 7284                       # la licencia de esos clips
python3 scripts/kit/licencias.py --audita edl.json                # todos los de un EDL: licencia, repetidos y vetados
python3 scripts/kit/licencias.py --audita escenas.py --vetados vetados.json
```

- Encuentra los clips por su ruta: `mk/123.mp4`, `mixkit-123.mp4`, `mixkit-nombre-123-large.mp4` o su dirección. **Un clip que renombraste no lo ve**: guarda siempre el número en el nombre.
- Guarda lo ya comprobado en `.cache/licencias.json` y no vuelve a preguntar.
- Sale con error si algo no pasa. Ponlo antes del render: `python3 scripts/kit/licencias.py --audita edl.json && python3 scripts/kit/proedit.py edl.json video.mp4`.
- `?` quiere decir que no se pudo saber: trátalo como restringido hasta leer la ficha.

## Un clip libre también se mira
La licencia no revisa lo que sale en la toma. Vetados reales, todos con licencia libre: una mano con una seña obscena y dos personas con la máscara de una película, que tiene dueño. Antes de aceptar un clip busca gestos, logotipos, marcas en la ropa, máscaras y personajes, y pantallas con datos de alguien. Lo que no pase va a `vetados.json`, con su motivo:

```json
{"41646": "seña obscena", "50745": "máscara de película con dueño"}
```

## Si no hay clip libre
Servidores, código, túneles y planetas casi siempre son restringidos. Hazlos: `laminas-tecnicas-y-planos-propios` trae 42. O busca en dominio público (NASA, NOAA, Parques Nacionales, Prelinger).

## Reglas
- Mixkit deja usar sus clips libres *dentro* de un video, no repartirlos sueltos: no los subas a un repositorio ni los metas en un paquete.
- Escribe el crédito después de pasar la auditoría, no antes.
- También cuentan los clips dentro de una escena dibujada (en un monitor, dentro de una letra).
