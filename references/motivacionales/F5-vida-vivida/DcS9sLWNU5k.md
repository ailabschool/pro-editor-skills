# F5-vida-vivida · DcS9sLWNU5k
- Enlace: https://www.instagram.com/reel/DcS9sLWNU5k/
- Nota del encargo: film your life, collage de momentos
- Duración: None s · Vistas: None · Likes: 9070

## Diagnóstico


- Enlace: https://www.instagram.com/reel/DcS9sLWNU5k/ · nota del encargo: film your life, collage de momentos
- Duración 18.0 s · 1440x1080 · 24 fps · formato: banda horizontal (4:3 original)
- Planos: 43 · duración media 0.42 s · mediana 0.33 s · tempo detectado ~203 bpm

## Estructura
- **Gancho 0-3 s:** Rotulo fijo de 3 palabras al centro y cortes cada 7-8 cuadros desde el principio: ritmo de golpe inmediato.
- **Desarrollo:** 42 planos en 18 s (mediana 0.33 s = 8 cuadros a 24 fps); duraciones en multiplos de un pulso de ~0.29-0.30 s (1, 2 y 3 pulsos). Mezcla color y blanco y negro.
- **Remate / cierre:** Termina en contraluz de atardecer en la calle: calidez como cierre.

## Texto
Sans bold blanca minúscula con punto final ~1.6 % de alto, centrada, fija todo el video.

## Imagen
Look de película: grano visible, negros levantados, calidez, algo de halación en luces; 4:3 horizontal.

## Sonido
Cancion con pulso claro (~100 bpm, corcheas ~200). El pulso de cortes es significativo (R=0.63 contra 0.47 del azar) y coincide con la corchea de la canción. Cortes vs golpes (medición propia): 69 % a <=80 ms de un golpe (azar 55 %); 98 % si se cuenta medio golpe (azar ~100 %).

## Por qué funciona
Manifiesto visual corto: se manda como inspiracion para grabar más la propia vida.

## Qué se puede copiar y qué no
Copiable: rotulo fijo mínimo, cortes a la corchea, look de película. No copiar: canción ni tomas.

Archivos: `edl.json` (planos), `techniques.json` (técnicas reutilizables). Análisis de ritmo hecho con `beats.py` de la skill `reel-vida-vivida-montaje`.

## Técnicas

```json
{
 "video": "DcS9sLWNU5k",
 "familia": "F5",
 "techniques": [
  {
   "nombre": "rotulo fijo mínimo",
   "categoria": "texto",
   "t_inicio": 0,
   "t_fin": 18,
   "descripcion": "Frase de 3 palabras en minúsculas con punto, fija al centro.",
   "como_replicar": "Sans semibold 1.5-1.6 % alto, blanca, sombra 35 %, centro exacto de la banda.",
   "copiable": true
  },
  {
   "nombre": "cortes a la corchea",
   "categoria": "ritmo",
   "t_inicio": 0,
   "t_fin": 18,
   "descripcion": "Cada plano dura 1, 2 o 3 pulsos de ~0.3 s.",
   "como_replicar": "Patron [1,1,1,2,1,1,2,1,1,3] en pulsos de 0.27-0.33 s, siempre en golpe o medio golpe.",
   "copiable": true
  },
  {
   "nombre": "look de película",
   "categoria": "color",
   "t_inicio": 0,
   "t_fin": 18,
   "descripcion": "Grano, negros levantados, calidez y halación.",
   "como_replicar": "Grano gaussiano 8-9 %, negros +10/255, R +6 %, B -5 %, viñeta 35 %.",
   "copiable": true
  },
  {
   "nombre": "mezcla color y blanco y negro",
   "categoria": "color",
   "t_inicio": 0,
   "t_fin": 18,
   "descripcion": "Algunos planos en blanco y negro rompen la monotonia.",
   "como_replicar": "1 de cada 5-6 planos desaturado al 0-10 %.",
   "copiable": true
  }
 ]
}
```

## EDL

```json
{
 "video": "DcS9sLWNU5k",
 "duracion_s": 17.95,
 "resolucion": "1440x1080",
 "fps": 24.0,
 "formato": "banda horizontal (4:3 original)",
 "tempo_bpm_detectado": 203.4,
 "nota": "Cortes detectados por diferencia de cuadros (umbral adaptativo) y revisados en hoja de contacto; las descripciones se agrupan por tramo. Algunos 'planos' pueden ser cambios de texto o de encuadre dentro de la misma toma.",
 "planos": [
  {
   "n": 1,
   "inicio": 0.0,
   "fin": 0.5,
   "dur": 0.5,
   "imagen": "ciudad de noche, cisne en blanco y negro, taxi amarillo, chica en el piso de un cuarto, pedales de guitarra, concierto rojo",
   "cámara": "handheld, quietos breves",
   "texto_en_pantalla": "film your life.",
   "audio": "canción indie con pulso marcado",
   "transicion_entrada": "inicio"
  },
  {
   "n": 2,
   "inicio": 0.5,
   "fin": 0.792,
   "dur": 0.292,
   "imagen": "ciudad de noche, cisne en blanco y negro, taxi amarillo, chica en el piso de un cuarto, pedales de guitarra, concierto rojo",
   "cámara": "handheld, quietos breves",
   "texto_en_pantalla": "film your life.",
   "audio": "canción indie con pulso marcado",
   "transicion_entrada": "corte"
  },
  {
   "n": 3,
   "inicio": 0.792,
   "fin": 1.208,
   "dur": 0.416,
   "imagen": "ciudad de noche, cisne en blanco y negro, taxi amarillo, chica en el piso de un cuarto, pedales de guitarra, concierto rojo",
   "cámara": "handheld, quietos breves",
   "texto_en_pantalla": "film your life.",
   "audio": "canción indie con pulso marcado",
   "transicion_entrada": "corte"
  },
  {
   "n": 4,
   "inicio": 1.208,
   "fin": 1.542,
   "dur": 0.334,
   "imagen": "ciudad de noche, cisne en blanco y negro, taxi amarillo, chica en el piso de un cuarto, pedales de guitarra, concierto rojo",
   "cámara": "handheld, quietos breves",
   "texto_en_pantalla": "film your life.",
   "audio": "canción indie con pulso marcado",
   "transicion_entrada": "corte"
  },
  {
   "n": 5,
   "inicio": 1.542,
   "fin": 2.083,
   "dur": 0.541,
   "imagen": "ciudad de noche, cisne en blanco y negro, taxi amarillo, chica en el piso de un cuarto, pedales de guitarra, concierto rojo",
   "cámara": "handheld, quietos breves",
   "texto_en_pantalla": "film your life.",
   "audio": "canción indie con pulso marcado",
   "transicion_entrada": "corte"
  },
  {
   "n": 6,
   "inicio": 2.083,
   "fin": 2.417,
   "dur": 0.334,
   "imagen": "ciudad de noche, cisne en blanco y negro, taxi amarillo, chica en el piso de un cuarto, pedales de guitarra, concierto rojo",
   "cámara": "handheld, quietos breves",
   "texto_en_pantalla": "film your life.",
   "audio": "canción indie con pulso marcado",
   "transicion_entrada": "corte"
  },
  {
   "n": 7,
   "inicio": 2.417,
   "fin": 2.708,
   "dur": 0.291,
   "imagen": "ciudad de noche, cisne en blanco y negro, taxi amarillo, chica en el piso de un cuarto, pedales de guitarra, concierto rojo",
   "cámara": "handheld, quietos breves",
   "texto_en_pantalla": "film your life.",
   "audio": "canción indie con pulso marcado",
   "transicion_entrada": "corte"
  },
  {
   "n": 8,
   "inicio": 2.708,
   "fin": 3.042,
   "dur": 0.334,
   "imagen": "ciudad de noche, cisne en blanco y negro, taxi amarillo, chica en el piso de un cuarto, pedales de guitarra, concierto rojo",
   "cámara": "handheld, quietos breves",
   "texto_en_pantalla": "film your life.",
   "audio": "canción indie con pulso marcado",
   "transicion_entrada": "corte"
  },
  {
   "n": 9,
   "inicio": 3.042,
   "fin": 3.375,
   "dur": 0.333,
   "imagen": "ciudad de noche, cisne en blanco y negro, taxi amarillo, chica en el piso de un cuarto, pedales de guitarra, concierto rojo",
   "cámara": "handheld, quietos breves",
   "texto_en_pantalla": "film your life.",
   "audio": "canción indie con pulso marcado",
   "transicion_entrada": "corte"
  },
  {
   "n": 10,
   "inicio": 3.375,
   "fin": 3.792,
   "dur": 0.417,
   "imagen": "ciudad de noche, cisne en blanco y negro, taxi amarillo, chica en el piso de un cuarto, pedales de guitarra, concierto rojo",
   "cámara": "handheld, quietos breves",
   "texto_en_pantalla": "film your life.",
   "audio": "canción indie con pulso marcado",
   "transicion_entrada": "corte"
  },
  {
   "n": 11,
   "inicio": 3.792,
   "fin": 4.167,
   "dur": 0.375,
   "imagen": "ciudad de noche, cisne en blanco y negro, taxi amarillo, chica en el piso de un cuarto, pedales de guitarra, concierto rojo",
   "cámara": "handheld, quietos breves",
   "texto_en_pantalla": "film your life.",
   "audio": "canción indie con pulso marcado",
   "transicion_entrada": "corte"
  },
  {
   "n": 12,
   "inicio": 4.167,
   "fin": 4.458,
   "dur": 0.291,
   "imagen": "atardecer con torre, mesa con amigos, retratos en blanco y negro, celular en concierto, dueto acustico, puente, chelo",
   "cámara": "handheld",
   "texto_en_pantalla": "film your life.",
   "audio": "canción",
   "transicion_entrada": "corte"
  },
  {
   "n": 13,
   "inicio": 4.458,
   "fin": 4.833,
   "dur": 0.375,
   "imagen": "atardecer con torre, mesa con amigos, retratos en blanco y negro, celular en concierto, dueto acustico, puente, chelo",
   "cámara": "handheld",
   "texto_en_pantalla": "film your life.",
   "audio": "canción",
   "transicion_entrada": "corte"
  },
  {
   "n": 14,
   "inicio": 4.833,
   "fin": 5.375,
   "dur": 0.542,
   "imagen": "atardecer con torre, mesa con amigos, retratos en blanco y negro, celular en concierto, dueto acustico, puente, chelo",
   "cámara": "handheld",
   "texto_en_pantalla": "film your life.",
   "audio": "canción",
   "transicion_entrada": "corte"
  },
  {
   "n": 15,
   "inicio": 5.375,
   "fin": 5.667,
   "dur": 0.292,
   "imagen": "atardecer con torre, mesa con amigos, retratos en blanco y negro, celular en concierto, dueto acustico, puente, chelo",
   "cámara": "handheld",
   "texto_en_pantalla": "film your life.",
   "audio": "canción",
   "transicion_entrada": "corte"
  },
  {
   "n": 16,
   "inicio": 5.667,
   "fin": 6.208,
   "dur": 0.541,
   "imagen": "atardecer con torre, mesa con amigos, retratos en blanco y negro, celular en concierto, dueto acustico, puente, chelo",
   "cámara": "handheld",
   "texto_en_pantalla": "film your life.",
   "audio": "canción",
   "transicion_entrada": "corte"
  },
  {
   "n": 17,
   "inicio": 6.208,
   "fin": 6.5,
   "dur": 0.292,
   "imagen": "atardecer con torre, mesa con amigos, retratos en blanco y negro, celular en concierto, dueto acustico, puente, chelo",
   "cámara": "handheld",
   "texto_en_pantalla": "film your life.",
   "audio": "canción",
   "transicion_entrada": "corte"
  },
  {
   "n": 18,
   "inicio": 6.5,
   "fin": 7.375,
   "dur": 0.875,
   "imagen": "atardecer con torre, mesa con amigos, retratos en blanco y negro, celular en concierto, dueto acustico, puente, chelo",
   "cámara": "handheld",
   "texto_en_pantalla": "film your life.",
   "audio": "canción",
   "transicion_entrada": "corte"
  },
  {
   "n": 19,
   "inicio": 7.375,
   "fin": 7.667,
   "dur": 0.292,
   "imagen": "atardecer con torre, mesa con amigos, retratos en blanco y negro, celular en concierto, dueto acustico, puente, chelo",
   "cámara": "handheld",
   "texto_en_pantalla": "film your life.",
   "audio": "canción",
   "transicion_entrada": "corte"
  },
  {
   "n": 20,
   "inicio": 7.667,
   "fin": 8.25,
   "dur": 0.583,
   "imagen": "atardecer con torre, mesa con amigos, retratos en blanco y negro, celular en concierto, dueto acustico, puente, chelo",
   "cámara": "handheld",
   "texto_en_pantalla": "film your life.",
   "audio": "canción",
   "transicion_entrada": "corte"
  },
  {
   "n": 21,
   "inicio": 8.25,
   "fin": 8.792,
   "dur": 0.542,
   "imagen": "atardecer con torre, mesa con amigos, retratos en blanco y negro, celular en concierto, dueto acustico, puente, chelo",
   "cámara": "handheld",
   "texto_en_pantalla": "film your life.",
   "audio": "canción",
   "transicion_entrada": "corte"
  },
  {
   "n": 22,
   "inicio": 8.792,
   "fin": 9.083,
   "dur": 0.291,
   "imagen": "atardecer con torre, mesa con amigos, retratos en blanco y negro, celular en concierto, dueto acustico, puente, chelo",
   "cámara": "handheld",
   "texto_en_pantalla": "film your life.",
   "audio": "canción",
   "transicion_entrada": "corte"
  },
  {
   "n": 23,
   "inicio": 9.083,
   "fin": 9.375,
   "dur": 0.292,
   "imagen": "atardecer con torre, mesa con amigos, retratos en blanco y negro, celular en concierto, dueto acustico, puente, chelo",
   "cámara": "handheld",
   "texto_en_pantalla": "film your life.",
   "audio": "canción",
   "transicion_entrada": "corte"
  },
  {
   "n": 24,
   "inicio": 9.375,
   "fin": 9.708,
   "dur": 0.333,
   "imagen": "atardecer con torre, mesa con amigos, retratos en blanco y negro, celular en concierto, dueto acustico, puente, chelo",
   "cámara": "handheld",
   "texto_en_pantalla": "film your life.",
   "audio": "canción",
   "transicion_entrada": "corte"
  },
  {
   "n": 25,
   "inicio": 9.708,
   "fin": 10.25,
   "dur": 0.542,
   "imagen": "atardecer con torre, mesa con amigos, retratos en blanco y negro, celular en concierto, dueto acustico, puente, chelo",
   "cámara": "handheld",
   "texto_en_pantalla": "film your life.",
   "audio": "canción",
   "transicion_entrada": "corte"
  },
  {
   "n": 26,
   "inicio": 10.25,
   "fin": 10.542,
   "dur": 0.292,
   "imagen": "gato, básquet nocturno, chelista callejero, bosque, multitud, bastidores, tienda, retratos, labial, rio, ventana, flores, agua, concierto azul, caballo, atardecer",
   "cámara": "handheld",
   "texto_en_pantalla": "film your life.",
   "audio": "canción",
   "transicion_entrada": "corte"
  },
  {
   "n": 27,
   "inicio": 10.542,
   "fin": 10.833,
   "dur": 0.291,
   "imagen": "gato, básquet nocturno, chelista callejero, bosque, multitud, bastidores, tienda, retratos, labial, rio, ventana, flores, agua, concierto azul, caballo, atardecer",
   "cámara": "handheld",
   "texto_en_pantalla": "film your life.",
   "audio": "canción",
   "transicion_entrada": "corte"
  },
  {
   "n": 28,
   "inicio": 10.833,
   "fin": 11.417,
   "dur": 0.584,
   "imagen": "gato, básquet nocturno, chelista callejero, bosque, multitud, bastidores, tienda, retratos, labial, rio, ventana, flores, agua, concierto azul, caballo, atardecer",
   "cámara": "handheld",
   "texto_en_pantalla": "film your life.",
   "audio": "canción",
   "transicion_entrada": "corte"
  },
  {
   "n": 29,
   "inicio": 11.417,
   "fin": 12.292,
   "dur": 0.875,
   "imagen": "gato, básquet nocturno, chelista callejero, bosque, multitud, bastidores, tienda, retratos, labial, rio, ventana, flores, agua, concierto azul, caballo, atardecer",
   "cámara": "handheld",
   "texto_en_pantalla": "film your life.",
   "audio": "canción",
   "transicion_entrada": "corte"
  },
  {
   "n": 30,
   "inicio": 12.292,
   "fin": 12.583,
   "dur": 0.291,
   "imagen": "gato, básquet nocturno, chelista callejero, bosque, multitud, bastidores, tienda, retratos, labial, rio, ventana, flores, agua, concierto azul, caballo, atardecer",
   "cámara": "handheld",
   "texto_en_pantalla": "film your life.",
   "audio": "canción",
   "transicion_entrada": "corte"
  },
  {
   "n": 31,
   "inicio": 12.583,
   "fin": 12.875,
   "dur": 0.292,
   "imagen": "gato, básquet nocturno, chelista callejero, bosque, multitud, bastidores, tienda, retratos, labial, rio, ventana, flores, agua, concierto azul, caballo, atardecer",
   "cámara": "handheld",
   "texto_en_pantalla": "film your life.",
   "audio": "canción",
   "transicion_entrada": "corte"
  },
  {
   "n": 32,
   "inicio": 12.875,
   "fin": 13.167,
   "dur": 0.292,
   "imagen": "gato, básquet nocturno, chelista callejero, bosque, multitud, bastidores, tienda, retratos, labial, rio, ventana, flores, agua, concierto azul, caballo, atardecer",
   "cámara": "handheld",
   "texto_en_pantalla": "film your life.",
   "audio": "canción",
   "transicion_entrada": "corte"
  },
  {
   "n": 33,
   "inicio": 13.167,
   "fin": 13.5,
   "dur": 0.333,
   "imagen": "gato, básquet nocturno, chelista callejero, bosque, multitud, bastidores, tienda, retratos, labial, rio, ventana, flores, agua, concierto azul, caballo, atardecer",
   "cámara": "handheld",
   "texto_en_pantalla": "film your life.",
   "audio": "canción",
   "transicion_entrada": "corte"
  },
  {
   "n": 34,
   "inicio": 13.5,
   "fin": 14.042,
   "dur": 0.542,
   "imagen": "gato, básquet nocturno, chelista callejero, bosque, multitud, bastidores, tienda, retratos, labial, rio, ventana, flores, agua, concierto azul, caballo, atardecer",
   "cámara": "handheld",
   "texto_en_pantalla": "film your life.",
   "audio": "canción",
   "transicion_entrada": "corte"
  },
  {
   "n": 35,
   "inicio": 14.042,
   "fin": 14.375,
   "dur": 0.333,
   "imagen": "gato, básquet nocturno, chelista callejero, bosque, multitud, bastidores, tienda, retratos, labial, rio, ventana, flores, agua, concierto azul, caballo, atardecer",
   "cámara": "handheld",
   "texto_en_pantalla": "film your life.",
   "audio": "canción",
   "transicion_entrada": "corte"
  },
  {
   "n": 36,
   "inicio": 14.375,
   "fin": 14.708,
   "dur": 0.333,
   "imagen": "gato, básquet nocturno, chelista callejero, bosque, multitud, bastidores, tienda, retratos, labial, rio, ventana, flores, agua, concierto azul, caballo, atardecer",
   "cámara": "handheld",
   "texto_en_pantalla": "film your life.",
   "audio": "canción",
   "transicion_entrada": "corte"
  },
  {
   "n": 37,
   "inicio": 14.708,
   "fin": 15.5,
   "dur": 0.792,
   "imagen": "gato, básquet nocturno, chelista callejero, bosque, multitud, bastidores, tienda, retratos, labial, rio, ventana, flores, agua, concierto azul, caballo, atardecer",
   "cámara": "handheld",
   "texto_en_pantalla": "film your life.",
   "audio": "canción",
   "transicion_entrada": "corte"
  },
  {
   "n": 38,
   "inicio": 15.5,
   "fin": 15.792,
   "dur": 0.292,
   "imagen": "gato, básquet nocturno, chelista callejero, bosque, multitud, bastidores, tienda, retratos, labial, rio, ventana, flores, agua, concierto azul, caballo, atardecer",
   "cámara": "handheld",
   "texto_en_pantalla": "film your life.",
   "audio": "canción",
   "transicion_entrada": "corte"
  },
  {
   "n": 39,
   "inicio": 15.792,
   "fin": 16.333,
   "dur": 0.541,
   "imagen": "gato, básquet nocturno, chelista callejero, bosque, multitud, bastidores, tienda, retratos, labial, rio, ventana, flores, agua, concierto azul, caballo, atardecer",
   "cámara": "handheld",
   "texto_en_pantalla": "film your life.",
   "audio": "canción",
   "transicion_entrada": "corte"
  },
  {
   "n": 40,
   "inicio": 16.333,
   "fin": 16.875,
   "dur": 0.542,
   "imagen": "gato, básquet nocturno, chelista callejero, bosque, multitud, bastidores, tienda, retratos, labial, rio, ventana, flores, agua, concierto azul, caballo, atardecer",
   "cámara": "handheld",
   "texto_en_pantalla": "film your life.",
   "audio": "canción",
   "transicion_entrada": "corte"
  },
  {
   "n": 41,
   "inicio": 16.875,
   "fin": 17.417,
   "dur": 0.542,
   "imagen": "gato, básquet nocturno, chelista callejero, bosque, multitud, bastidores, tienda, retratos, labial, rio, ventana, flores, agua, concierto azul, caballo, atardecer",
   "cámara": "handheld",
   "texto_en_pantalla": "film your life.",
   "audio": "canción",
   "transicion_entrada": "corte"
  },
  {
   "n": 42,
   "inicio": 17.417,
   "fin": 17.75,
   "dur": 0.333,
   "imagen": "gato, básquet nocturno, chelista callejero, bosque, multitud, bastidores, tienda, retratos, labial, rio, ventana, flores, agua, concierto azul, caballo, atardecer",
   "cámara": "handheld",
   "texto_en_pantalla": "film your life.",
   "audio": "canción",
   "transicion_entrada": "corte"
  },
  {
   "n": 43,
   "inicio": 17.75,
   "fin": 17.951,
   "dur": 0.201,
   "imagen": "gato, básquet nocturno, chelista callejero, bosque, multitud, bastidores, tienda, retratos, labial, rio, ventana, flores, agua, concierto azul, caballo, atardecer",
   "cámara": "handheld",
   "texto_en_pantalla": "film your life.",
   "audio": "canción",
   "transicion_entrada": "corte"
  }
 ]
}
```
