# F8-comercial-ritmo · ZSGRnYWWW
- Enlace: https://vt.tiktok.com/ZSGRnYWWW/
- Nota del encargo: template de disciplina gym
- Duración: 14 s · Vistas: 652800 · Likes: 30000

## Diagnóstico

- 14.77 s, 16:9 1920×1080 (para pantalla vertical queda en banda), 30 fps. 18 planos, media 0.82 s (planos de 0.33–2.9 s).
## Gancho 0–3 s
Espalda del atleta en el gym; la palabra DISCIPLINE roja gigante aparece detrás de él con brillo (0.07 s) y el fondo empieza a estrobear en B/N a 1.6 s.
## Desarrollo
Ejercicios variados cortados cada 1–2 tiempos de una pista de ~160 bpm. Antes de casi cada corte, el sujeto se vuelve silueta blanca 3–4 cuadros (10 veces).
## Remate / cierre
Vuelve a la espalda con logo; las barras negras crecen y el fondo parpadea: loop.
## Texto
Una sola palabra, sans condensada negra (tipo Anton), rojo #E01E1E, ~35 % del alto, detrás del sujeto; solo en el gancho.
## Imagen
Teal oscuro, piel desaturada, contraste alto; rojo como único acento. Fondo reemplazado por fotos B/N en tramos.
## Sonido
Pista con beat duro ~160 bpm (tema con derechos: no usar). Destellos en golpes.
## Por qué funciona
Es una plantilla: cualquiera mete sus clips de gym y queda "de comercial". Se comparte entre gente de gym como identidad ("disciplina").
## Copiable / no
Copiable: estructura completa (es plantilla). No: la canción.

## Técnicas

```json
{
 "video": "ZSGRnYWWW",
 "familia": "F8-comercial-ritmo",
 "techniques": [
  {
   "nombre": "titulo detras del sujeto",
   "categoria": "texto",
   "t_inicio": 0.07,
   "t_fin": 2.94,
   "descripcion": "Palabra única roja gigante (sans condensada negra, ~35 % del alto) detrás del atleta recortado.",
   "como_replicar": "Máscara del sujeto (rembg/MediaPipe), texto Anton #E01E1E al 80-90 % del ancho, sujeto encima.",
   "copiable": true
  },
  {
   "nombre": "destello de silueta blanca",
   "categoria": "transicion",
   "t_inicio": 3.14,
   "t_fin": 13.73,
   "descripcion": "El sujeto recortado se llena de blanco puro 3-4 cuadros justo antes de cada corte (10 veces en 15 s).",
   "como_replicar": "Máscara del sujeto rellena #FFFFFF con glow 20 px durante 3 cuadros; coincide con golpe.",
   "copiable": true
  },
  {
   "nombre": "fondo estrobo B/N",
   "categoria": "imagen",
   "t_inicio": 1.6,
   "t_fin": 14.77,
   "descripcion": "El fondo alterna cada 2-3 cuadros con fotos B/N de alto contraste mientras el sujeto se mantiene.",
   "como_replicar": "Sustituir fondo con 3-5 stills B/N alternando cada 2 cuadros, solo en tramos de 0.5-1 s.",
   "copiable": true
  },
  {
   "nombre": "gradacion verde azulada",
   "categoria": "color",
   "t_inicio": 0.0,
   "t_fin": 14.77,
   "descripcion": "Teal oscuro en sombras, piel desaturada; el rojo del título es el único color cálido.",
   "como_replicar": "Curvas: sombras hacia #0E2A2A, saturación 70 %, contraste alto; un solo acento rojo.",
   "copiable": true
  },
  {
   "nombre": "corte a la rejilla rapida",
   "categoria": "ritmo",
   "t_inicio": 0.0,
   "t_fin": 14.77,
   "descripcion": "Planos de 0.3-1.1 s sobre pista de ~160 bpm (corte cada 1-2 tiempos).",
   "como_replicar": "Corte cada 2 tiempos a 160 bpm (0.75 s) y ráfagas de 1 tiempo.",
   "copiable": true
  },
  {
   "nombre": "letterbox que se cierra",
   "categoria": "estructura",
   "t_inicio": 13.8,
   "t_fin": 14.77,
   "descripcion": "Al final las barras negras crecen y el fondo parpadea: cierre de loop.",
   "como_replicar": "Barras de 0 a 18 % del alto en 0.8 s con ease-in.",
   "copiable": true
  }
 ]
}
```

## EDL

```json
{
 "video": "ZSGRnYWWW",
 "duracion_s": 14.77,
 "resolucion": "1920x1080",
 "fps": 29.932,
 "formato": "banda horizontal 16:9 (1920x1080)",
 "n_planos": 18,
 "dur_media_plano_s": 0.82,
 "metodo": "cortes por diferencia estructural cuadro a cuadro + similitud antes/después (descarta destellos); segmentos descritos a mano desde hojas de contacto",
 "planos": [
  {
   "n": 1,
   "inicio": 0.0,
   "fin": 2.94,
   "dur": 2.94,
   "imagen": "espalda del atleta en el gym, título rojo enorme DISCIPLINE detrás de él; fondo alterna con fotos B/N tipo estrobo",
   "camara": "quieta",
   "texto_en_pantalla": "DISCIPLINE",
   "audio": "entrada de beat; aparece con brillo a 0.07 s",
   "transicion_entrada": "destello de silueta blanca (el sujeto recortado se llena de blanco 3-4 cuadros) antes del corte"
  },
  {
   "n": 2,
   "inicio": 2.94,
   "fin": 3.27,
   "dur": 0.33,
   "imagen": "misma espalda, sin texto",
   "camara": "quieta",
   "texto_en_pantalla": null,
   "audio": "beat",
   "transicion_entrada": "corte"
  },
  {
   "n": 3,
   "inicio": 3.27,
   "fin": 3.8,
   "dur": 0.53,
   "imagen": "elevaciones con mancuernas",
   "camara": "frontal",
   "texto_en_pantalla": null,
   "audio": "golpe + destello silueta",
   "transicion_entrada": "destello de silueta blanca (el sujeto recortado se llena de blanco 3-4 cuadros) antes del corte"
  },
  {
   "n": 4,
   "inicio": 3.8,
   "fin": 4.34,
   "dur": 0.54,
   "imagen": "elevaciones laterales, gym cálido",
   "camara": "trasera",
   "texto_en_pantalla": null,
   "audio": "beat",
   "transicion_entrada": "destello de silueta blanca (el sujeto recortado se llena de blanco 3-4 cuadros) antes del corte"
  },
  {
   "n": 5,
   "inicio": 4.34,
   "fin": 4.84,
   "dur": 0.5,
   "imagen": "general sentado en máquina",
   "camara": "abierta",
   "texto_en_pantalla": null,
   "audio": "beat",
   "transicion_entrada": "destello de silueta blanca (el sujeto recortado se llena de blanco 3-4 cuadros) antes del corte"
  },
  {
   "n": 6,
   "inicio": 4.84,
   "fin": 5.95,
   "dur": 1.11,
   "imagen": "espalda con logo, fondo parpadea a B/N",
   "camara": "quieta",
   "texto_en_pantalla": null,
   "audio": "beat",
   "transicion_entrada": "corte"
  },
  {
   "n": 7,
   "inicio": 5.95,
   "fin": 7.08,
   "dur": 1.13,
   "imagen": "remo en polea, cara de esfuerzo",
   "camara": "lateral",
   "texto_en_pantalla": null,
   "audio": "beat",
   "transicion_entrada": "corte"
  },
  {
   "n": 8,
   "inicio": 7.08,
   "fin": 7.75,
   "dur": 0.67,
   "imagen": "remo en polea, cara de esfuerzo",
   "camara": "lateral",
   "texto_en_pantalla": null,
   "audio": "beat",
   "transicion_entrada": "destello de silueta blanca (el sujeto recortado se llena de blanco 3-4 cuadros) antes del corte"
  },
  {
   "n": 9,
   "inicio": 7.75,
   "fin": 8.62,
   "dur": 0.87,
   "imagen": "mancuernas en close-up",
   "camara": "lateral",
   "texto_en_pantalla": null,
   "audio": "beat",
   "transicion_entrada": "corte"
  },
  {
   "n": 10,
   "inicio": 8.62,
   "fin": 8.95,
   "dur": 0.33,
   "imagen": "general del gym",
   "camara": "abierta",
   "texto_en_pantalla": null,
   "audio": "beat",
   "transicion_entrada": "destello de silueta blanca (el sujeto recortado se llena de blanco 3-4 cuadros) antes del corte"
  },
  {
   "n": 11,
   "inicio": 8.95,
   "fin": 9.59,
   "dur": 0.64,
   "imagen": "piernas en penumbra",
   "camara": "baja",
   "texto_en_pantalla": null,
   "audio": "beat",
   "transicion_entrada": "destello de silueta blanca (el sujeto recortado se llena de blanco 3-4 cuadros) antes del corte"
  },
  {
   "n": 12,
   "inicio": 9.59,
   "fin": 9.99,
   "dur": 0.4,
   "imagen": "general frente al espejo",
   "camara": "abierta",
   "texto_en_pantalla": null,
   "audio": "beat",
   "transicion_entrada": "destello de silueta blanca (el sujeto recortado se llena de blanco 3-4 cuadros) antes del corte"
  },
  {
   "n": 13,
   "inicio": 9.99,
   "fin": 10.66,
   "dur": 0.67,
   "imagen": "disco/mancuerna en macro",
   "camara": "macro",
   "texto_en_pantalla": null,
   "audio": "beat",
   "transicion_entrada": "corte"
  },
  {
   "n": 14,
   "inicio": 10.66,
   "fin": 11.79,
   "dur": 1.13,
   "imagen": "curl lateral, fondo parpadea",
   "camara": "lateral",
   "texto_en_pantalla": null,
   "audio": "beat",
   "transicion_entrada": "corte"
  },
  {
   "n": 15,
   "inicio": 11.79,
   "fin": 12.53,
   "dur": 0.74,
   "imagen": "press sentado",
   "camara": "frontal",
   "texto_en_pantalla": null,
   "audio": "beat",
   "transicion_entrada": "corte"
  },
  {
   "n": 16,
   "inicio": 12.53,
   "fin": 13.06,
   "dur": 0.53,
   "imagen": "curl con disco",
   "camara": "frontal",
   "texto_en_pantalla": null,
   "audio": "beat",
   "transicion_entrada": "destello de silueta blanca (el sujeto recortado se llena de blanco 3-4 cuadros) antes del corte"
  },
  {
   "n": 17,
   "inicio": 13.06,
   "fin": 13.8,
   "dur": 0.74,
   "imagen": "general con siluetas blancas",
   "camara": "abierta",
   "texto_en_pantalla": null,
   "audio": "beat",
   "transicion_entrada": "destello de silueta blanca (el sujeto recortado se llena de blanco 3-4 cuadros) antes del corte"
  },
  {
   "n": 18,
   "inicio": 13.8,
   "fin": 14.767,
   "dur": 0.967,
   "imagen": "espalda con logo; barras negras crecen y fondo B/N parpadea",
   "camara": "quieta",
   "texto_en_pantalla": null,
   "audio": "remate del loop",
   "transicion_entrada": "corte"
  }
 ]
}
```
