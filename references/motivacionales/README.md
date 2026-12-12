# Referencias · videos motivacionales (84 reels, 9 familias + anexo de guion)

Ingeniería inversa de 83 reels de referencia, convertida en 10 skills de edición genéricas. Cada skill trae plantilla por código, scripts y un video de prueba. Fecha: 12 dic 2026.

Cada archivo `<familia>/<id>.md` junta el diagnóstico, las técnicas con tiempos y el EDL de un reel. Los videos no se guardan; el enlace está en cada archivo.

## Skills

| Skill | Familia | Qué produce | Prueba |
|---|---|---|---|
| `efecto-just-start` | F1 (prioridad) | Plano fijo; la palabra fija se queda y la de al lado cambia en cada pulso, con clic, respiro y remate centrado. Variante: silueta negra sobre color con ventanas. Incluye los pasos en CapCut. | ejemplo y `prueba_silueta`, comparadas lado a lado con la referencia |
| `reel-imagen-quieta-frase` | F1 | Imagen casi quieta + frase breve. 13 presets: vertical, banda entre barras, Super 8, marco cuadrado, gratitud con voz, franjas apiladas, etc. Además 9 looks de película. | ejemplo y `prueba_banda` |
| `reel-texto-es-la-imagen` | F2 | Frase editorial como imagen: pared de color + serif, texto escalonado, palabra por palabra sincronizada a un `words.json`, palabra clave que cambia de fuente, collage 3×3, díptico. | ejemplo con 5 variantes en 25 s |
| `reel-simbolo-match-cut` | F3 | Símbolo al centro alineado por código plano a plano (hilo, círculo, forma) hasta un match cut al logo u objeto final. Incluye latte art → logo. | ejemplo, cafetería inventada con 25 planos |
| `reel-ritual-comunidad` | F4 | Pieza semanal numerada: figura de perfil hecha de palabras sobre nebulosa, tarjetita del día, poema de borrado, POV de clase especial. Registro de serie que impide repetir frases. | ejemplo, episodio N.º 014 |
| `reel-vida-vivida-montaje` | F5 | Montaje con fotos y clips propios cortado a los golpes de cualquier canción. Presets: film your life, recap por bimestres, día con horas, hopecore, notas del celular. | ejemplo: 22 de 22 cortes en el golpe (error medio 2 ms) |
| `reel-flat-lay-producto` | F6 | Cenital sobre color sólido: objetos recortados que entran uno a uno, con sombras, texto secuencial, logo ancla y mosaico. | ejemplo, marca inventada de té |
| `reel-animacion-ilustrada` | F7 | Animación 2D por código: boceto que se vuelve óleo, personaje luminoso subiendo una colina, doodle con línea que hierve, texto manuscrito. | ejemplo, 15 s |
| `comercial-deportivo-ritmo` | F8 | Comercial de ritmo cortado a una rejilla de beats o a golpes. Efectos: flash invertido, destello, split, match cut de movimiento, speed ramp, acento de color. Diseño sonoro y tagline. Preset de disciplina gym. | ejemplo (archivo olímpico de 1924, dominio público) y `prueba_split` |
| `guion-reels-motivacionales` | Anexo (todas) | Guion o texto en pantalla de cualquier familia: gancho 0–3 s, reenganche antes de ~25 s, de identificable a compartible, 5 pasos por duración, palabras por segundo. Incluye un verificador automático. | `ejemplos.md`: 3 guiones; la v1 falló en 6 tarjetas y la v2 pasa |

Todas las skills de formato enlazan a `guion-reels-motivacionales` en su sección de guion.

## Estado de las referencias

80 de 83 bajadas y analizadas (EDL, técnicas, diagnóstico).

| Familia | Videos | Analizados | Sin bajar |
|---|---|---|---|
| F1 imagen quieta + frase | 26 | 25 (3 en `efecto-just-start`) | `DZ5BR0tM46`: el enlace parece incompleto (10 caracteres, debería tener 11) |
| F2 texto es la imagen | 10 | 10 | — |
| F3 símbolo + match cut | 5 | 5 | — |
| F4 ritual cósmico | 5 | 5 | — |
| F5 vida vivida | 16 | 15 | `DRzeXDukand`: Instagram pide sesión |
| F6 flat lay | 3 | 3 | — |
| F7 animación ilustrada | 3 | 2 | `DeZQqdsK8ht` (de boceto a óleo): Instagram pide sesión |
| F8 comercial de ritmo | 12 | 12 | — |
| Anexo guion | 3 | 3 | — |
| F9 ensayo mixed media (agregada el 12 dic 2026) | 1 (+3 de F1/F2 como referencias secundarias) | 1 | — |

Los no bajados tienen su `diagnostico.md`. Para recuperarlos hay que bajarlos con sesión (`yt-dlp --cookies-from-browser`) y correr el análisis.

### Enlaces cuyo video no coincide con la nota del encargo
- F1 `DeRWa3toz1p`: la nota dice «interior de coche», pero el video es agua violeta con una palabra a la vez.
- F1 `DfttkUqhw3-`: la nota dice «guion de gratitud», pero es una entrevista de pódcast. La pieza de gratitud es la de `[cuenta]`.
- F1 `DGMSuWIRNCN` es el mismo edit que `DIkNv1fx-Bl`.
- F3 `DgWx7sLN6jS`: son patrones concéntricos sin texto, no una «figura centrada con serif».
- F4 `DYZxVeLpCP9`: es un poema de borrado sobre blanco, no «poesía nocturna con calle mojada».
- F5 `DeFXd2zCp6R`: son gotas sobre una hoja con voz, no una boda.

### Videos que se proponen para otra familia (no se movieron)
- De F1 a F5: `DejajCtybK_` (sad edit en collage), `DZLyhexNIho` (collage hopecore) y `DfioOp2OFbW` (vlog de viaje; de este solo se usó el formato de franjas apiladas).
- `DfuhFHFRuPM` y `DgXVKKvx6mW`: ensayos con voz y un corte por segundo. Podrían formar una familia nueva de «ensayo con voz».

## Hallazgos que vale la pena recordar
- **F8:** el de los «23 planos en 15 s» dura 12 s y tiene 22 planos más 3 barridos, con 0.48 s de media. El corte cae en el golpe o un cuadro después, nunca antes. Antes del tagline hay 0.5 s de silencio.
- **F5:** solo el «film your life» rápido corta en una rejilla real de corcheas. Los montajes UGC y los recaps cortan por acción, texto o voz. Por eso la skill corta en el golpe, pero la duración de cada plano depende de la energía de la canción y del tiempo de lectura.
- **Just start:** cuatro cambios de palabra a unos 70 bpm, cada uno con un clic justo antes. La música suena filtrada, casi se calla en la penúltima palabra y entra completa en el remate. Después vienen 4.8 s de plano limpio para el loop.

## Pendientes
- Ninguna prueba usó voz real, para no gastar créditos de ElevenLabs. El ducking y la sincronía por palabra están implementados, pero solo se probaron con tiempos simulados.
- Las pruebas de F1, F6 y F7 usan imágenes generadas por código. Para publicar conviene usar tomas reales; `reel-imagen-quieta-frase` trae `grade_video.py` para darles el look.
- `efecto-just-start`: las rutas de `plantillas/config_*.json` apuntan a `03-pruebas`; hay que cambiarlas al usarla en otro proyecto.
- `comercial-deportivo-ritmo`: la silueta y la palabra detrás del sujeto necesitan mediapipe y un modelo que se baja con `scripts/bajar_modelo.sh`. El render 1080×1920 en CPU tarda unos 20 min.
- `reel-simbolo-match-cut`: la plantilla ya renueva el grano cada 2 cuadros para que el archivo pese menos, pero la prueba (66 MB) se hizo antes de ese cambio.
- Las transcripciones salen de faster-whisper `small` y pueden incluir letra de canciones. No están revisadas a mano.

## Dónde conseguir material

Ver [BUSQUEDA-MATERIAL.md](BUSQUEDA-MATERIAL.md) y la guía `referencias/busqueda-material.md` de cada skill.
