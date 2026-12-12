# F1-imagen-quieta-frase · DeRWa3toz1p
- Enlace: https://www.instagram.com/reel/DeRWa3toz1p/
- Nota del encargo: interior de coche, luz de atardecer
- Duración: None s · Vistas: None · Likes: 233903

## Diagnóstico


- Duración: 61.4 s · 1920x1080 a 30.0 fps · formato: banda horizontal 16:9 (entre barras en 9:16)
- Planos: 2 · duración media 30.71 s (cortes por detección de escena + revisión visual)
- **Ojo:** la nota del encargo dice «interior de coche, luz de atardecer», pero el archivo bajado con ese ID es agua violeta con palabras sueltas. Se analiza lo descargado; conviene confirmar el enlace.
- Gancho 0–3 s: afirmación contraintuitiva dicha y escrita palabra por palabra en el centro.
- Desarrollo: nombra un concepto («convicción solitaria») y lo explica; reengancha a los ~3.5 s con «hay un concepto en psicología…». Remate: casi siempre la gente se equivoca de quién está loco (parafraseo); destello blanco al final.
- Texto: manuscrita redondeada amarilla #E8C64A, ≈4 % de alto, una palabra a la vez, centro.
- Imagen: toma única de agua con tinte violeta; sin cortes; sin grano.
- Sonido: voz al frente (armónico 0.54), cama suave.
- Por qué funciona: valida al que cree en algo sin pruebas aún; se manda al amigo emprendedor.
- Copiable: palabra-a-palabra sobre fondo hipnótico, estructura de concepto nombrado. No copiable: el texto del ensayo.
- Sub-variante: **banda horizontal + palabra a palabra + voz** (modo `palabra`).

## Técnicas

```json
{
 "video": "DeRWa3toz1p",
 "familia": "F1-imagen-quieta-frase",
 "techniques": [
  {
   "nombre": "una palabra a la vez",
   "categoria": "texto",
   "t_inicio": 0,
   "t_fin": 60,
   "descripcion": "Solo existe en pantalla la palabra que se está diciendo; aparece con fundido corto y desaparece al llegar la siguiente.",
   "como_replicar": "Manuscrita redondeada (tipo Gaegu/Caveat) ≈4 % alto, amarillo #E8C64A, centro exacto; fade-in 3 cuadros, fade-out 3 cuadros; tiempos por palabra de whisper.",
   "copiable": true
  },
  {
   "nombre": "fondo único hipnótico",
   "categoria": "imagen",
   "t_inicio": 0,
   "t_fin": 60,
   "descripcion": "Un minuto entero de la misma textura de agua: nada distrae de la voz.",
   "como_replicar": "Toma de 60 s (o loop sin costura) de agua/nubes; tinte monocromo #5A5A9A; contraste bajo.",
   "copiable": true
  },
  {
   "nombre": "ensayo de 60 s con concepto nombrado",
   "categoria": "estructura",
   "t_inicio": 0,
   "t_fin": 60,
   "descripcion": "Abre con una afirmación, nombra un concepto de psicología y lo explica con ejemplos.",
   "como_replicar": "Afirmación (3 s) → «hay un concepto llamado…» (4 s) → explicación → ejemplo → frase de cierre.",
   "copiable": true
  }
 ]
}
```

## EDL

```json
{
 "video": "DeRWa3toz1p",
 "duracion_s": 61.42,
 "resolucion": "1920x1080",
 "fps": 30.0,
 "formato": "banda horizontal 16:9 (entre barras en 9:16)",
 "planos": [
  {
   "n": 1,
   "inicio": 0.0,
   "fin": 60.0,
   "dur": 60.0,
   "imagen": "superficie de agua ondulada con tinte violeta",
   "camara": "toma continua, quieta",
   "texto_en_pantalla": "[una sola palabra a la vez, sincronizada con la voz; primera palabra «Most»]",
   "audio": "voz masculina tranquila (ensayo sobre creer antes de tener pruebas) + cama suave",
   "transicion_entrada": "inicio en el cuadro 0"
  },
  {
   "n": 2,
   "inicio": 60.0,
   "fin": 61.42,
   "dur": 1.42,
   "imagen": "destello blanco",
   "camara": "—",
   "texto_en_pantalla": null,
   "audio": "cierre",
   "transicion_entrada": "corte"
  }
 ]
}
```
