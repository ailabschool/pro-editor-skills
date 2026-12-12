# F5-vida-vivida · DNq68Nc2HkP
- Enlace: https://www.instagram.com/reel/DNq68Nc2HkP/
- Nota del encargo: montaje hopecore de cine
- Duración: None s · Vistas: None · Likes: 204669

## Diagnóstico


- Enlace: https://www.instagram.com/reel/DNq68Nc2HkP/ · nota del encargo: montaje hopecore de cine
- Duración 23.2 s · 1918x1080 · 30 fps · formato: banda horizontal (16:9)
- Planos: 17 · duración media 1.36 s · mediana 1.10 s · tempo detectado ~111 bpm

## Estructura
- **Gancho 0-3 s:** Primera frase del monologo con subtitulo grande amarillo + plano de cine reconocible.
- **Desarrollo:** Cada frase del monologo se ilustra con 1-2 planos de películas distintas; ritmo de ~1.4 s.
- **Remate / cierre:** Brazos en alto al final del monologo (catarsis).

## Texto
Sans medio amarillo #FFE14A ~2 % de alto, 1-4 palabras, centrado en la banda; cambia por frase.

## Imagen
16:9 horizontal, color de cine original; sin grano añadido.

## Sonido
Monologo (voz de serie) + música emotiva; el corte sigue la frase, no el golpe (R bajo). Cortes vs golpes (medición propia): 19 % a <=80 ms de un golpe (azar 28 %); 38 % si se cuenta medio golpe (azar ~55 %).

## Por qué funciona
Hopecore: dosis de animo; se manda a alguien triste.

## Qué se puede copiar y qué no
Copiable: estructura monologo + subtitulo amarillo + clímax. No copiar: clips de películas ni el monologo (derechos).

Archivos: `edl.json` (planos), `techniques.json` (técnicas reutilizables). Análisis de ritmo hecho con `beats.py` de la skill `reel-vida-vivida-montaje`.

## Técnicas

```json
{
 "video": "DNq68Nc2HkP",
 "familia": "F5",
 "techniques": [
  {
   "nombre": "subtitulo amarillo por frase",
   "categoria": "texto",
   "t_inicio": 0,
   "t_fin": 23.2,
   "descripcion": "Trozos de 1-4 palabras sincronizados a la voz.",
   "como_replicar": "Sans medium 1.9-2 % alto, #FFE14A, sombra 50 %, centro de la banda.",
   "copiable": true
  },
  {
   "nombre": "monologo que crece",
   "categoria": "sonido",
   "t_inicio": 0,
   "t_fin": 23.2,
   "descripcion": "La música sube hacia la frase final.",
   "como_replicar": "Musica -20 dB al inicio y +6 dB en el último tercio; voz constante.",
   "copiable": true
  },
  {
   "nombre": "arranque lento, cierre catártico",
   "categoria": "ritmo",
   "t_inicio": 0,
   "t_fin": 23.2,
   "descripcion": "Planos más largos al inicio y gesto de victoria al final.",
   "como_replicar": "Primeros 4 planos de 2-4 golpes; último plano con gesto amplio 1.5 s.",
   "copiable": true
  }
 ]
}
```

## EDL

```json
{
 "video": "DNq68Nc2HkP",
 "duracion_s": 23.2,
 "resolucion": "1918x1080",
 "fps": 30.0,
 "formato": "banda horizontal (16:9)",
 "tempo_bpm_detectado": 111.4,
 "nota": "Cortes detectados por diferencia de cuadros (umbral adaptativo) y revisados en hoja de contacto; las descripciones se agrupan por tramo. Algunos 'planos' pueden ser cambios de texto o de encuadre dentro de la misma toma.",
 "planos": [
  {
   "n": 1,
   "inicio": 0.0,
   "fin": 1.267,
   "dur": 1.267,
   "imagen": "fragmentos de películas: mujer camina por calle, robot animado, profesor en aula, hombre baila en muelle",
   "cámara": "cine",
   "texto_en_pantalla": "subtitulos amarillos de 1-4 palabras",
   "audio": "monologo hablado (de una serie) + piano/cuerdas",
   "transicion_entrada": "inicio"
  },
  {
   "n": 2,
   "inicio": 1.267,
   "fin": 2.4,
   "dur": 1.133,
   "imagen": "fragmentos de películas: mujer camina por calle, robot animado, profesor en aula, hombre baila en muelle",
   "cámara": "cine",
   "texto_en_pantalla": "subtitulos amarillos de 1-4 palabras",
   "audio": "monologo hablado (de una serie) + piano/cuerdas",
   "transicion_entrada": "corte"
  },
  {
   "n": 3,
   "inicio": 2.4,
   "fin": 3.567,
   "dur": 1.167,
   "imagen": "fragmentos de películas: mujer camina por calle, robot animado, profesor en aula, hombre baila en muelle",
   "cámara": "cine",
   "texto_en_pantalla": "subtitulos amarillos de 1-4 palabras",
   "audio": "monologo hablado (de una serie) + piano/cuerdas",
   "transicion_entrada": "corte"
  },
  {
   "n": 4,
   "inicio": 3.567,
   "fin": 4.667,
   "dur": 1.1,
   "imagen": "fragmentos de películas: mujer camina por calle, robot animado, profesor en aula, hombre baila en muelle",
   "cámara": "cine",
   "texto_en_pantalla": "subtitulos amarillos de 1-4 palabras",
   "audio": "monologo hablado (de una serie) + piano/cuerdas",
   "transicion_entrada": "corte"
  },
  {
   "n": 5,
   "inicio": 4.667,
   "fin": 5.833,
   "dur": 1.166,
   "imagen": "fragmentos de películas: mujer camina por calle, robot animado, profesor en aula, hombre baila en muelle",
   "cámara": "cine",
   "texto_en_pantalla": "subtitulos amarillos de 1-4 palabras",
   "audio": "monologo hablado (de una serie) + piano/cuerdas",
   "transicion_entrada": "corte"
  },
  {
   "n": 6,
   "inicio": 5.833,
   "fin": 10.467,
   "dur": 4.634,
   "imagen": "pareja caminando, hombre hablando en sala, baile en plaza, figura en fuente",
   "cámara": "cine",
   "texto_en_pantalla": "subtitulos amarillos",
   "audio": "monologo + música que crece",
   "transicion_entrada": "corte"
  },
  {
   "n": 7,
   "inicio": 10.467,
   "fin": 11.4,
   "dur": 0.933,
   "imagen": "pareja caminando, hombre hablando en sala, baile en plaza, figura en fuente",
   "cámara": "cine",
   "texto_en_pantalla": "subtitulos amarillos",
   "audio": "monologo + música que crece",
   "transicion_entrada": "corte"
  },
  {
   "n": 8,
   "inicio": 11.4,
   "fin": 12.233,
   "dur": 0.833,
   "imagen": "pareja caminando, hombre hablando en sala, baile en plaza, figura en fuente",
   "cámara": "cine",
   "texto_en_pantalla": "subtitulos amarillos",
   "audio": "monologo + música que crece",
   "transicion_entrada": "corte"
  },
  {
   "n": 9,
   "inicio": 12.233,
   "fin": 13.3,
   "dur": 1.067,
   "imagen": "pareja caminando, hombre hablando en sala, baile en plaza, figura en fuente",
   "cámara": "cine",
   "texto_en_pantalla": "subtitulos amarillos",
   "audio": "monologo + música que crece",
   "transicion_entrada": "corte"
  },
  {
   "n": 10,
   "inicio": 13.3,
   "fin": 14.2,
   "dur": 0.9,
   "imagen": "abrazo en el mar, persona con flores, banca frente al lago, atardecer, pianista en azul, brazos en alto",
   "cámara": "cine",
   "texto_en_pantalla": "subtitulos amarillos",
   "audio": "monologo + clímax musical",
   "transicion_entrada": "corte"
  },
  {
   "n": 11,
   "inicio": 14.2,
   "fin": 15.2,
   "dur": 1.0,
   "imagen": "abrazo en el mar, persona con flores, banca frente al lago, atardecer, pianista en azul, brazos en alto",
   "cámara": "cine",
   "texto_en_pantalla": "subtitulos amarillos",
   "audio": "monologo + clímax musical",
   "transicion_entrada": "corte"
  },
  {
   "n": 12,
   "inicio": 15.2,
   "fin": 16.267,
   "dur": 1.067,
   "imagen": "abrazo en el mar, persona con flores, banca frente al lago, atardecer, pianista en azul, brazos en alto",
   "cámara": "cine",
   "texto_en_pantalla": "subtitulos amarillos",
   "audio": "monologo + clímax musical",
   "transicion_entrada": "corte"
  },
  {
   "n": 13,
   "inicio": 16.267,
   "fin": 17.333,
   "dur": 1.066,
   "imagen": "abrazo en el mar, persona con flores, banca frente al lago, atardecer, pianista en azul, brazos en alto",
   "cámara": "cine",
   "texto_en_pantalla": "subtitulos amarillos",
   "audio": "monologo + clímax musical",
   "transicion_entrada": "corte"
  },
  {
   "n": 14,
   "inicio": 17.333,
   "fin": 18.6,
   "dur": 1.267,
   "imagen": "abrazo en el mar, persona con flores, banca frente al lago, atardecer, pianista en azul, brazos en alto",
   "cámara": "cine",
   "texto_en_pantalla": "subtitulos amarillos",
   "audio": "monologo + clímax musical",
   "transicion_entrada": "corte"
  },
  {
   "n": 15,
   "inicio": 18.6,
   "fin": 20.933,
   "dur": 2.333,
   "imagen": "abrazo en el mar, persona con flores, banca frente al lago, atardecer, pianista en azul, brazos en alto",
   "cámara": "cine",
   "texto_en_pantalla": "subtitulos amarillos",
   "audio": "monologo + clímax musical",
   "transicion_entrada": "corte"
  },
  {
   "n": 16,
   "inicio": 20.933,
   "fin": 22.033,
   "dur": 1.1,
   "imagen": "abrazo en el mar, persona con flores, banca frente al lago, atardecer, pianista en azul, brazos en alto",
   "cámara": "cine",
   "texto_en_pantalla": "subtitulos amarillos",
   "audio": "monologo + clímax musical",
   "transicion_entrada": "corte"
  },
  {
   "n": 17,
   "inicio": 22.033,
   "fin": 23.2,
   "dur": 1.167,
   "imagen": "abrazo en el mar, persona con flores, banca frente al lago, atardecer, pianista en azul, brazos en alto",
   "cámara": "cine",
   "texto_en_pantalla": "subtitulos amarillos",
   "audio": "monologo + clímax musical",
   "transicion_entrada": "corte"
  }
 ]
}
```
