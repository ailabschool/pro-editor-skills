# F4-ritual-cosmico · DTDfGnSFA1A
- Enlace: https://www.instagram.com/reel/DTDfGnSFA1A/
- Nota del encargo: dos amigas, vela, cuadernos
- Duración: None s · Vistas: None · Likes: 135

## Diagnóstico


- **Duración y formato:** 140.1 s, 720×1280, ~30 fps, 9:16. **21 planos** (media 6.7 s; talking head con saltos internos). LUFS −14.1. Publicado el 3 de enero: ritual de inicio de año.
- **Gancho 0–3 s:** dos anfitrionas + vela encendida + promesa en cajas («manifiesta el mejor año…») y saludo directo. Débil para frío, fuerte para su comunidad (la esperan).
- **Desarrollo:** «son cuatro partes» (9.7 s) → cada parte con frase plantilla, porqué y ejemplo; insertos de la página del diario al nombrar cada sección. Reengancha en 51.8 s (cambia de anfitriona) y en 99.8 s («ya viene la última sección, la más emocionante»). **Cierre:** frase de sellado («hecho está», 126 s) → insertos de producto → logo.
- **Texto:** portada con nombres en script itálica + condensada negra en caja crema; luego subtítulos por frase, sans blanca pequeña (~2 % de alto) a ~76 % de alto.
- **Imagen:** trípode, luz de día fría de ventanal + llama cálida al frente; blanco/gris/azul marino con acento naranja de la vela. Insertos handheld del diario.
- **Sonido:** voz en primer plano (dos voces femeninas, tono cálido y pausado), cama musical baja; sin efectos.
- **Por qué funciona:** da un ritual concreto y repetible justo cuando la audiencia lo busca (año nuevo); se guarda y se manda a la amiga con quien se hará la carta.
- **Copiable:** ritual en N partes con frase plantilla, altar de objetos en cuadro, insertos de la plantilla, cierre de producto.
- **No copiable:** el texto de la plantilla del producto de terceros, marcas y personas.

## Técnicas

```json
{
 "video": "DTDfGnSFA1A",
 "familia": "F4",
 "techniques": [
  {
   "nombre": "ritual guiado en partes",
   "categoria": "estructura",
   "t_inicio": 9.7,
   "t_fin": 130.1,
   "descripcion": "Tutorial de un ritual (carta al universo de año nuevo) dividido en 4 partes numeradas con una frase de arranque cada una; la audiencia lo repite en casa.",
   "como_replicar": "Anuncia «son N partes» antes de 12 s; cada parte = frase plantilla + por qué + ejemplo, 20–30 s por parte.",
   "copiable": true
  },
  {
   "nombre": "altar de objetos en primer plano",
   "categoria": "imagen",
   "t_inicio": 0,
   "t_fin": 140,
   "descripcion": "Vela encendida, diario y tarjetas en la mesa al frente del plano: el set mismo comunica ritual y calidez.",
   "como_replicar": "Vela con llama visible en el tercio inferior, luz de día fría de fondo + llama cálida al frente; objetos del ritual siempre en cuadro en los planos abiertos.",
   "copiable": true
  },
  {
   "nombre": "inserto de plantilla",
   "categoria": "ritmo",
   "t_inicio": 11.96,
   "t_fin": 76.6,
   "descripcion": "Cada vez que se nombra una sección, corte a un inserto del dedo señalando la frase en la página (2–3.5 s); da ritmo a un talking head largo.",
   "como_replicar": "Inserto de 2–3 s cada 20–25 s, sincronizado con la palabra que nombra la sección.",
   "copiable": true
  },
  {
   "nombre": "subtítulos por frase",
   "categoria": "texto",
   "t_inicio": 2,
   "t_fin": 130,
   "descripcion": "Subtítulos en minúsculas, sans blanca pequeña con sombra, 1–2 líneas, centrados a ~76 % de alto, cambian por frase hablada.",
   "como_replicar": "Sans Medium 2 % de la altura, blanco con sombra 0 1 px 4 px negro 60 %, máx. 32 caracteres por línea, y≈0.76·H.",
   "copiable": true
  },
  {
   "nombre": "título de portada en cajas",
   "categoria": "texto",
   "t_inicio": 0,
   "t_fin": 2,
   "descripcion": "Nombres de las invitadas en script itálica blanca + promesa en condensada negra mayúscula sobre cajas crema.",
   "como_replicar": "Script 4 % de la altura blanca; condensada (Anton/Bebas) 4.5 % de la altura negra sobre caja #F4EEDF con 12 px de margen; y≈0.72–0.82·H; dura 1.5–2.5 s.",
   "copiable": true
  },
  {
   "nombre": "cierre de producto y marca",
   "categoria": "estructura",
   "t_inicio": 130.1,
   "t_fin": 140.1,
   "descripcion": "Al terminar la explicación, 8 s de insertos de los objetos del ritual sin voz y logo final en fundido.",
   "como_replicar": "Insertos lentos 1.5–2.5 s cada uno; logo blanco sobre negro con fundido de 0.5 s.",
   "copiable": true
  }
 ]
}
```

## EDL

```json
{
 "video": "DTDfGnSFA1A",
 "duracion_s": 140.13,
 "resolucion": "720x1280",
 "fps": 29.94,
 "formato": "9:16",
 "planos": [
  {
   "n": 1,
   "inicio": 0,
   "fin": 9.72,
   "imagen": "Plano a dos en sofá blanco: dos anfitrionas, mesa con vela encendida de tres mechas, caja y tarjetas del producto, diario abierto",
   "camara": "quieta (trípode), leve zoom digital",
   "texto_en_pantalla": "Nombres (script itálica) + «MANIFIESTA EL MEJOR AÑO CON TU CARTA AL UNIVERSO» (condensada negra sobre caja crema); subtítulos",
   "audio": "voz de anfitriona A presentando + cama musical suave",
   "transicion_entrada": "corte (inicio)",
   "dur": 9.72
  },
  {
   "n": 2,
   "inicio": 9.72,
   "fin": 11.96,
   "imagen": "Plano medio de anfitriona A con diario",
   "camara": "quieta",
   "texto_en_pantalla": "subtítulo",
   "audio": "voz A: «consiste en cuatro partes»",
   "transicion_entrada": "corte",
   "dur": 2.24
  },
  {
   "n": 3,
   "inicio": 11.96,
   "fin": 15.43,
   "imagen": "Inserto: dedo recorriendo la página del diario (plantilla impresa de la carta)",
   "camara": "handheld cerrado",
   "texto_en_pantalla": "subtítulo",
   "audio": "voz A",
   "transicion_entrada": "corte",
   "dur": 3.47
  },
  {
   "n": 4,
   "inicio": 15.43,
   "fin": 19.47,
   "imagen": "Plano medio A",
   "camara": "quieta",
   "texto_en_pantalla": "subtítulo",
   "audio": "voz A",
   "transicion_entrada": "corte",
   "dur": 4.04
  },
  {
   "n": 5,
   "inicio": 19.47,
   "fin": 22.81,
   "imagen": "Plano abierto a dos con lámpara y vela",
   "camara": "quieta",
   "texto_en_pantalla": "subtítulo",
   "audio": "voz A",
   "transicion_entrada": "corte",
   "dur": 3.34
  },
  {
   "n": 6,
   "inicio": 22.81,
   "fin": 25.35,
   "imagen": "Plano medio A",
   "camara": "quieta",
   "texto_en_pantalla": "subtítulo",
   "audio": "voz A: primera parte",
   "transicion_entrada": "corte",
   "dur": 2.54
  },
  {
   "n": 7,
   "inicio": 25.35,
   "fin": 27.19,
   "imagen": "Inserto diario",
   "camara": "handheld cerrado",
   "texto_en_pantalla": "subtítulo",
   "audio": "voz A",
   "transicion_entrada": "corte",
   "dur": 1.84
  },
  {
   "n": 8,
   "inicio": 27.19,
   "fin": 51.77,
   "imagen": "Plano medio A explica la parte de agradecer (plano largo, gesticula)",
   "camara": "quieta con saltos de corte internos",
   "texto_en_pantalla": "subtítulo",
   "audio": "voz A",
   "transicion_entrada": "corte",
   "dur": 24.58
  },
  {
   "n": 9,
   "inicio": 51.77,
   "fin": 53.51,
   "imagen": "Plano medio anfitriona B con diario",
   "camara": "quieta",
   "texto_en_pantalla": "subtítulo",
   "audio": "voz B: segunda sección",
   "transicion_entrada": "corte",
   "dur": 1.74
  },
  {
   "n": 10,
   "inicio": 53.51,
   "fin": 56.08,
   "imagen": "Inserto diario",
   "camara": "handheld",
   "texto_en_pantalla": "subtítulo",
   "audio": "voz B",
   "transicion_entrada": "corte",
   "dur": 2.57
  },
  {
   "n": 11,
   "inicio": 56.08,
   "fin": 71.44,
   "imagen": "Plano medio B",
   "camara": "quieta",
   "texto_en_pantalla": "subtítulo",
   "audio": "voz B",
   "transicion_entrada": "corte",
   "dur": 15.36
  },
  {
   "n": 12,
   "inicio": 71.44,
   "fin": 73.75,
   "imagen": "Plano a dos",
   "camara": "quieta",
   "texto_en_pantalla": "subtítulo",
   "audio": "voz A: tercera parte",
   "transicion_entrada": "corte",
   "dur": 2.31
  },
  {
   "n": 13,
   "inicio": 73.75,
   "fin": 76.62,
   "imagen": "Inserto diario",
   "camara": "handheld",
   "texto_en_pantalla": "subtítulo",
   "audio": "voz A",
   "transicion_entrada": "corte",
   "dur": 2.87
  },
  {
   "n": 14,
   "inicio": 76.62,
   "fin": 99.83,
   "imagen": "Plano a dos, A explica acciones",
   "camara": "quieta",
   "texto_en_pantalla": "subtítulo",
   "audio": "voz A",
   "transicion_entrada": "corte",
   "dur": 23.21
  },
  {
   "n": 15,
   "inicio": 99.83,
   "fin": 104.57,
   "imagen": "Plano a dos (otro encuadre)",
   "camara": "quieta",
   "texto_en_pantalla": "subtítulo",
   "audio": "voz A: «ya viene la última sección»",
   "transicion_entrada": "corte",
   "dur": 4.74
  },
  {
   "n": 16,
   "inicio": 104.57,
   "fin": 110.95,
   "imagen": "Plano general del sofá",
   "camara": "quieta",
   "texto_en_pantalla": "subtítulo",
   "audio": "voz B: cuarta parte",
   "transicion_entrada": "corte",
   "dur": 6.38
  },
  {
   "n": 17,
   "inicio": 110.95,
   "fin": 119.07,
   "imagen": "Plano a dos",
   "camara": "quieta",
   "texto_en_pantalla": "subtítulo",
   "audio": "voz B",
   "transicion_entrada": "corte",
   "dur": 8.12
  },
  {
   "n": 18,
   "inicio": 119.07,
   "fin": 125.41,
   "imagen": "Plano general",
   "camara": "quieta",
   "texto_en_pantalla": "subtítulo",
   "audio": "voz B",
   "transicion_entrada": "corte",
   "dur": 6.34
  },
  {
   "n": 19,
   "inicio": 125.41,
   "fin": 130.12,
   "imagen": "Plano a dos",
   "camara": "quieta",
   "texto_en_pantalla": "subtítulo",
   "audio": "voz B: cierre «hecho está»",
   "transicion_entrada": "corte",
   "dur": 4.71
  },
  {
   "n": 20,
   "inicio": 130.12,
   "fin": 138.04,
   "imagen": "Insertos de producto: tarjeta con afirmación, caja, vela de tres mechas, diario con carta manuscrita",
   "camara": "handheld lento",
   "texto_en_pantalla": "ninguno",
   "audio": "cama musical",
   "transicion_entrada": "corte",
   "dur": 7.92
  },
  {
   "n": 21,
   "inicio": 138.04,
   "fin": 140.13,
   "imagen": "Logo de la revista sobre negro (entra en fundido sobre el inserto)",
   "camara": "quieta",
   "texto_en_pantalla": "logo",
   "audio": "cama musical, final",
   "transicion_entrada": "fundido",
   "dur": 2.09
  }
 ]
}
```
