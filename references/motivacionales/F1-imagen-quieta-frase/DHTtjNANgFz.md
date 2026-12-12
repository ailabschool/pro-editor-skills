# F1-imagen-quieta-frase · DHTtjNANgFz
- Enlace: https://www.instagram.com/reel/DHTtjNANgFz/
- Nota del encargo: silueta sobre azul, marco cuadrado, serif crema
- Duración: None s · Vistas: None · Likes: 59714

## Diagnóstico


- Duración: 9.9 s · 1080x1920 a 30.0 fps · formato: marco cuadrado 1:1 centrado sobre negro
- Planos: 28 · duración media 0.35 s (cortes por detección de escena + revisión visual)
- Gancho 0–3 s: palabra por palabra en serif crema sobre silueta azul, con susurro que dice lo mismo (texto + voz + imagen alineados).
- Desarrollo: a los 2.8 s explota el montaje (27 planos de 0.2–0.6 s) con soles, ojos y siluetas; la música sube. Remate: no hay texto final; el montaje es la prueba de la frase. Loop a los 9.9 s.
- Texto: serif display, ≈4.5 % de alto, crema #F3EBD8, centrado en el cuadrado, una palabra a la vez, emoji amarillo en la «o».
- Imagen: cuadrado 1:1 sobre negro; grano grueso, polvo, azul profundo vs naranja; material de varios creadores (créditos en el pie).
- Sonido: susurro + cama baja que crece al terminar la frase.
- Por qué funciona: paciencia/constancia en 10 s; se manda a quien está empezando algo.
- Copiable: estructura frase→montaje, marco cuadrado, palabra por palabra, susurro. No copiable: tomas de otros creadores.
- Sub-variante: **marco cuadrado + palabra por palabra + montaje** (preset `cuadrado-palabra-montaje`).

## Técnicas

```json
{
 "video": "DHTtjNANgFz",
 "familia": "F1-imagen-quieta-frase",
 "techniques": [
  {
   "nombre": "palabra por palabra en serif display",
   "categoria": "texto",
   "t_inicio": 0.2,
   "t_fin": 2.8,
   "descripcion": "La frase aparece una palabra a la vez, grande y centrada, sobre el primer plano; una «o» se cambia por un emoji amarillo.",
   "como_replicar": "Serif display (DM Serif Display/Playfair 600) ≈4.5 % alto, crema #F3EBD8; cada palabra 0.4 s, la última se sostiene 1 s; corte duro entre palabras.",
   "copiable": true
  },
  {
   "nombre": "marco cuadrado",
   "categoria": "imagen",
   "t_inicio": 0,
   "t_fin": 9.9,
   "descripcion": "Todo vive en un cuadrado 1:1 de ~700 px centrado; el resto es negro: se siente foto de álbum.",
   "como_replicar": "Cuadrado 700×700 en 1080×1920 (y centrado), sin borde, esquinas rectas.",
   "copiable": true
  },
  {
   "nombre": "frase → montaje relámpago",
   "categoria": "estructura",
   "t_inicio": 2.8,
   "t_fin": 9.9,
   "descripcion": "Tras la frase, ~27 planos de 0.2–0.6 s (soles, ojos, siluetas) que «prueban» la frase.",
   "como_replicar": "Cortes cada 6–18 cuadros; alterna azul frío y naranja cálido; repite motivo del sol 4–5 veces.",
   "copiable": true
  },
  {
   "nombre": "susurro que duplica el texto",
   "categoria": "sonido",
   "t_inicio": 0,
   "t_fin": 2.0,
   "descripcion": "Una voz susurra la misma frase mientras aparece.",
   "como_replicar": "Voz susurrada a −24 dBFS RMS con reverb corta; música entra fuerte al terminar la frase (+8 dB).",
   "copiable": true
  },
  {
   "nombre": "grano y color tipo película expirada",
   "categoria": "color",
   "t_inicio": 0,
   "t_fin": 9.9,
   "descripcion": "Azules profundos, naranjas quemados, grano grueso y polvo.",
   "como_replicar": "Grano σ 0.07, tamaño 2 px; split-tone sombras #0E2A6B, altas #FFB070; polvo y rayas 1–2 por segundo.",
   "copiable": true
  }
 ]
}
```

## EDL

```json
{
 "video": "DHTtjNANgFz",
 "duracion_s": 9.9,
 "resolucion": "1080x1920",
 "fps": 30.0,
 "formato": "marco cuadrado 1:1 centrado sobre negro",
 "planos": [
  {
   "n": 1,
   "inicio": 0.0,
   "fin": 2.8,
   "dur": 2.8,
   "imagen": "silueta de pareja bailando en colina sobre azul profundo, grano fuerte",
   "camara": "quieta",
   "texto_en_pantalla": "All good things take time.",
   "audio": "susurro de la misma frase + cama baja (RMS −24 dB)",
   "transicion_entrada": "inicio en el cuadro 0"
  },
  {
   "n": 2,
   "inicio": 2.8,
   "fin": 3.0,
   "dur": 0.2,
   "imagen": "luna sobre ciudad",
   "camara": "quieta / handheld leve",
   "texto_en_pantalla": null,
   "audio": "música crece (−16 dB) bajo el montaje",
   "transicion_entrada": "corte"
  },
  {
   "n": 3,
   "inicio": 3.0,
   "fin": 3.2,
   "dur": 0.2,
   "imagen": "luna en niebla",
   "camara": "quieta / handheld leve",
   "texto_en_pantalla": null,
   "audio": "música crece (−16 dB) bajo el montaje",
   "transicion_entrada": "corte"
  },
  {
   "n": 4,
   "inicio": 3.2,
   "fin": 3.4,
   "dur": 0.2,
   "imagen": "sol bajo sobre mar rojizo",
   "camara": "quieta / handheld leve",
   "texto_en_pantalla": null,
   "audio": "música crece (−16 dB) bajo el montaje",
   "transicion_entrada": "corte"
  },
  {
   "n": 5,
   "inicio": 3.4,
   "fin": 3.6,
   "dur": 0.2,
   "imagen": "sol rojo enorme",
   "camara": "quieta / handheld leve",
   "texto_en_pantalla": null,
   "audio": "música crece (−16 dB) bajo el montaje",
   "transicion_entrada": "corte"
  },
  {
   "n": 6,
   "inicio": 3.6,
   "fin": 3.8,
   "dur": 0.2,
   "imagen": "ojo en macro",
   "camara": "quieta / handheld leve",
   "texto_en_pantalla": null,
   "audio": "música crece (−16 dB) bajo el montaje",
   "transicion_entrada": "corte"
  },
  {
   "n": 7,
   "inicio": 3.8,
   "fin": 4.4,
   "dur": 0.6,
   "imagen": "silueta con tabla de surf",
   "camara": "quieta / handheld leve",
   "texto_en_pantalla": null,
   "audio": "música crece (−16 dB) bajo el montaje",
   "transicion_entrada": "corte"
  },
  {
   "n": 8,
   "inicio": 4.4,
   "fin": 4.8,
   "dur": 0.4,
   "imagen": "jinete a caballo en playa al atardecer",
   "camara": "quieta / handheld leve",
   "texto_en_pantalla": null,
   "audio": "música crece (−16 dB) bajo el montaje",
   "transicion_entrada": "corte"
  },
  {
   "n": 9,
   "inicio": 4.8,
   "fin": 5.0,
   "dur": 0.2,
   "imagen": "ojo azul en macro",
   "camara": "quieta / handheld leve",
   "texto_en_pantalla": null,
   "audio": "música crece (−16 dB) bajo el montaje",
   "transicion_entrada": "corte"
  },
  {
   "n": 10,
   "inicio": 5.0,
   "fin": 5.2,
   "dur": 0.2,
   "imagen": "figura diminuta en arena",
   "camara": "quieta / handheld leve",
   "texto_en_pantalla": null,
   "audio": "música crece (−16 dB) bajo el montaje",
   "transicion_entrada": "corte"
  },
  {
   "n": 11,
   "inicio": 5.2,
   "fin": 5.6,
   "dur": 0.4,
   "imagen": "surfista en contraluz",
   "camara": "quieta / handheld leve",
   "texto_en_pantalla": null,
   "audio": "música crece (−16 dB) bajo el montaje",
   "transicion_entrada": "corte"
  },
  {
   "n": 12,
   "inicio": 5.6,
   "fin": 6.0,
   "dur": 0.4,
   "imagen": "silueta en grieta de cueva",
   "camara": "quieta / handheld leve",
   "texto_en_pantalla": null,
   "audio": "música crece (−16 dB) bajo el montaje",
   "transicion_entrada": "corte"
  },
  {
   "n": 13,
   "inicio": 6.0,
   "fin": 6.2,
   "dur": 0.2,
   "imagen": "dos siluetas bajo sol naranja",
   "camara": "quieta / handheld leve",
   "texto_en_pantalla": null,
   "audio": "música crece (−16 dB) bajo el montaje",
   "transicion_entrada": "corte"
  },
  {
   "n": 14,
   "inicio": 6.2,
   "fin": 6.4,
   "dur": 0.2,
   "imagen": "mariposa sobre rostro",
   "camara": "quieta / handheld leve",
   "texto_en_pantalla": null,
   "audio": "música crece (−16 dB) bajo el montaje",
   "transicion_entrada": "corte"
  },
  {
   "n": 15,
   "inicio": 6.4,
   "fin": 6.6,
   "dur": 0.2,
   "imagen": "manos que casi se tocan",
   "camara": "quieta / handheld leve",
   "texto_en_pantalla": null,
   "audio": "música crece (−16 dB) bajo el montaje",
   "transicion_entrada": "corte"
  },
  {
   "n": 16,
   "inicio": 6.6,
   "fin": 6.8,
   "dur": 0.2,
   "imagen": "cabello y sol",
   "camara": "quieta / handheld leve",
   "texto_en_pantalla": null,
   "audio": "música crece (−16 dB) bajo el montaje",
   "transicion_entrada": "corte"
  },
  {
   "n": 17,
   "inicio": 6.8,
   "fin": 7.0,
   "dur": 0.2,
   "imagen": "pescador al atardecer",
   "camara": "quieta / handheld leve",
   "texto_en_pantalla": null,
   "audio": "música crece (−16 dB) bajo el montaje",
   "transicion_entrada": "corte"
  },
  {
   "n": 18,
   "inicio": 7.0,
   "fin": 7.4,
   "dur": 0.4,
   "imagen": "parvada sobre cielo naranja",
   "camara": "quieta / handheld leve",
   "texto_en_pantalla": null,
   "audio": "música crece (−16 dB) bajo el montaje",
   "transicion_entrada": "corte"
  },
  {
   "n": 19,
   "inicio": 7.4,
   "fin": 7.6,
   "dur": 0.2,
   "imagen": "carretera en bosque",
   "camara": "quieta / handheld leve",
   "texto_en_pantalla": null,
   "audio": "música crece (−16 dB) bajo el montaje",
   "transicion_entrada": "corte"
  },
  {
   "n": 20,
   "inicio": 7.6,
   "fin": 8.0,
   "dur": 0.4,
   "imagen": "hombre de gorro en bosque",
   "camara": "quieta / handheld leve",
   "texto_en_pantalla": null,
   "audio": "música crece (−16 dB) bajo el montaje",
   "transicion_entrada": "corte"
  },
  {
   "n": 21,
   "inicio": 8.0,
   "fin": 8.2,
   "dur": 0.2,
   "imagen": "ventanas de edificio de noche",
   "camara": "quieta / handheld leve",
   "texto_en_pantalla": null,
   "audio": "música crece (−16 dB) bajo el montaje",
   "transicion_entrada": "corte"
  },
  {
   "n": 22,
   "inicio": 8.2,
   "fin": 8.4,
   "dur": 0.2,
   "imagen": "sol amarillo",
   "camara": "quieta / handheld leve",
   "texto_en_pantalla": null,
   "audio": "música crece (−16 dB) bajo el montaje",
   "transicion_entrada": "corte"
  },
  {
   "n": 23,
   "inicio": 8.4,
   "fin": 8.6,
   "dur": 0.2,
   "imagen": "sol rojo",
   "camara": "quieta / handheld leve",
   "texto_en_pantalla": null,
   "audio": "música crece (−16 dB) bajo el montaje",
   "transicion_entrada": "corte"
  },
  {
   "n": 24,
   "inicio": 8.6,
   "fin": 8.8,
   "dur": 0.2,
   "imagen": "cabeza en silueta",
   "camara": "quieta / handheld leve",
   "texto_en_pantalla": null,
   "audio": "música crece (−16 dB) bajo el montaje",
   "transicion_entrada": "corte"
  },
  {
   "n": 25,
   "inicio": 8.8,
   "fin": 9.0,
   "dur": 0.2,
   "imagen": "agua dorada",
   "camara": "quieta / handheld leve",
   "texto_en_pantalla": null,
   "audio": "música crece (−16 dB) bajo el montaje",
   "transicion_entrada": "corte"
  },
  {
   "n": 26,
   "inicio": 9.0,
   "fin": 9.2,
   "dur": 0.2,
   "imagen": "pájaros",
   "camara": "quieta / handheld leve",
   "texto_en_pantalla": null,
   "audio": "música crece (−16 dB) bajo el montaje",
   "transicion_entrada": "corte"
  },
  {
   "n": 27,
   "inicio": 9.2,
   "fin": 9.4,
   "dur": 0.2,
   "imagen": "surfista",
   "camara": "quieta / handheld leve",
   "texto_en_pantalla": null,
   "audio": "música crece (−16 dB) bajo el montaje",
   "transicion_entrada": "corte"
  },
  {
   "n": 28,
   "inicio": 9.4,
   "fin": 9.9,
   "dur": 0.5,
   "imagen": "hombre de perfil",
   "camara": "quieta / handheld leve",
   "texto_en_pantalla": null,
   "audio": "música crece (−16 dB) bajo el montaje",
   "transicion_entrada": "corte"
  }
 ]
}
```
