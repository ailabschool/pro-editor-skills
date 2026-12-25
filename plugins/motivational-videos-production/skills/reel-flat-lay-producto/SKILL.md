---
name: reel-flat-lay-producto
description: "Úsala para producir por código un reel cenital de producto sobre color sólido: objetos recortados que entran uno a uno, texto secuencial, logotipo ancla y mosaico. Necesita Python (OpenCV, NumPy, Pillow) y ffmpeg; trae sus fuentes y plantilla de ejemplo."
---

# Reel flat lay · producto como objeto cotidiano

## Antes de usarla: para que te salga igual

Si eres un agente, sigue estos pasos en orden y no entregues sin haber revisado los cuadros contra la imagen de referencia.

1. **Instala lo que usa**: `pip install opencv-python numpy pillow` y **ffmpeg** en el PATH (Python 3.9 o más nuevo).
2. **Fuentes**: vienen dentro de la skill (`assets/fuentes/`). No las cambies por las de tu sistema: si falta una, el script se detiene y lo dice, porque con otra fuente el texto cambia de tamaño y de lugar.
3. **Copia la skill completa** (`scripts/`, `plantillas/`, `assets/`, `referencias/`): los scripts se buscan entre sí con rutas relativas.
4. **Empieza por la plantilla de ejemplo sin tocarla** y saca una previa o unos cuadros sueltos (los comandos están más abajo). Compáralos con `formatos.jpg`: así sabes que tu instalación produce lo mismo antes de meter tu contenido.
5. **Con tu contenido** cambia textos, clips y música en el JSON; no cambies tamaños, tiempos de la rejilla ni colores del look salvo que la skill lo indique: son las medidas del formato.
6. **Aquí no hay nada que bajar**: los ocho objetos del ejemplo vienen ya recortados en `plantillas/objetos/`. Son fotos del Cleveland Museum of Art publicadas en CC0 (dominio público), con su ficha en `assets/CREDITOS.md`.

## El ejemplo: «lo que se arregla se vuelve a estrenar»

Un taller de reparación inventado, Taller Remedio. Abre con un plato de plata roto: «no está roto. / le falta un pedazo de historia.» Luego cada cosa con lo que le falta: *al reloj, cuerda. a las tijeras, filo. a la brújula, norte. al broche, una fiesta.* Ráfaga de cuatro objetos, uno por tiempo, y al final todo junto alrededor de la frase.

**Lo que hace que se vea caro, y lo que lo echa a perder:**
- **Objetos con historia, fotografiados de verdad**, con sus rayones. Un limón o una galleta dibujados se ven a catálogo gratis.
- **Un solo color, oscuro y con luz de lado** (`#22332A`, `luz_lateral` 0.22, viñeta 0.30, textura `tela`). Dos fondos saturados que se alternan abaratan.
- **Un objeto a la vez y grande**, 60 a 75 % del lado corto, con un giro que casi no se nota (`giro` 1–2° por segundo) y cayendo sobre su sombra (`entrada: "caer"`). Sin «hervor» de stop-motion cuando buscas lujo.
- **Letra al lado del objeto**, no encima: 5 % del alto para que se lea en el celular, dos renglones, el segundo es el remate.
- **Sombra corta y oscura**, siempre hacia el mismo lado que la luz.
- **En el acomodo final, objetos cortados por la orilla** y ninguno toca la frase; en horizontal se vuelven a acomodar (`"horizontal": {…}` en cada objeto).

Formato: toma **cenital fija** sobre un **color sólido** (o tela lisa); los objetos **aparecen uno a uno** (stop-motion, deslizamiento o caída) mientras un **texto corto cambia por trozos**, o un producto distinto ocupa el centro **en cada tiempo de la música**. Termina en una tarjeta mínima con marca. Sirve para cualquier producto o marca porque todo sale de PNG con alfa compuestos por código.

Referencias analizadas (en `references/motivacionales/F6-flat-lay/`):
- **F6-01** acumulación cozy: lienzo vacío → 4 objetos que entran en la palabra clave del texto (6 s).
- **F6-02** showcase de branding: mockups sobre sólidos de la paleta unidos por un **mosaico de celdas** (12.6 s, loop).
- **F6-03** vitrina de temporada: **un objeto por tiempo** a 100 bpm sobre rojo, logotipo fijo abajo, tarjeta final (13.8 s).
Detalle de técnicas y tiempos: `referencias/tecnicas_f6.md`.

## Cuándo usarla y cuándo no
- **Sí:** lanzamientos, catálogos de temporada, «lo que llevo en la bolsa», rituales («mi mañana en 5 objetos»), showcase de identidad de marca, regalos, kits, cualquier producto que se entienda visto desde arriba.
- **Sí:** cuando solo tienes fotos de producto recortables (o renders) y ningún video.
- **No:** productos que necesitan uso, textura en movimiento o escala humana (ropa puesta, comida que se sirve, apps): usa formato de demostración o vida vivida (F5).
- **No:** si los objetos no se leen desde arriba (botellas altas de frente): fotografíalos acostados o usa mockup en ángulo con sombra (variante «mockup»).

## Tres variantes (elige una o combínalas en escenas)
| Variante | Modo en el JSON | Ritmo | Uso |
|---|---|---|---|
| A · Acumular | `"modo":"acumular"` | 1 objeto cada 0.75–0.9 s, empieza tras 30–40 % de lienzo vacío | historia personal, ritual, texto que «nombra» objetos |
| B · Uno por tiempo | `"modo":"uno_por_tiempo"` | 1 objeto por tiempo (0.55–0.65 s a 92–110 bpm); acentos de 2 tiempos | catálogo, temporada, inventario |
| C · Mosaico de marca | `"transicion":{"tipo":"mosaico"}` entre escenas | pasos de celda cada 4 cuadros (7.5/s), transición 0.8–1.4 s | identidad visual, variantes de color, del producto a la aplicación |

## Estructura temporal tipo (13–15 s, 9:16)
| Segundo | Qué pasa | Por qué |
|---|---|---|
| 0.0–0.1 | Texto legible desde el cuadro 0 sobre el lienzo vacío (A) o primer objeto «mascota» que dice el tema (B: galleta navideña, hoja, taza) | el gancho se gana en tres canales: imagen + texto + golpe |
| 0–2.5 | A: lienzo vacío + 2 trozos de texto que plantean la tensión («no era cansancio…»). B: 3–4 objetos, uno por golpe | la espera del primer objeto retiene |
| 2.5–6 | A: cada objeto entra **en la palabra que lo nombra**. B: alterna producto / objeto de ambiente | imagen = palabra; reenganche cada < 1 s |
| 6–7 | Cambio de escena: mosaico a otro color de la paleta, o un objeto grande que rompe la escala | segundo gancho antes del 25 % final |
| 7–11.5 | Producto(s) héroe, logotipo ancla fijo abajo | marca sin interrumpir |
| 11.5–13.5 | Tarjeta mínima (frase + llamada) o vuelta al plano 1 para loop | cierre limpio; el loop sube el tiempo visto |

Variantes de duración: 6–8 s (solo A, sin tarjeta, loop), 13–15 s (A+C+B), 20–30 s (catálogo B con 2 cambios de fondo).

## Parámetros
- **Formato:** 1080×1920, 30 fps; horizontal 1920×1080 con `--formato 16:9` (ver «Formatos»). Para showcase 4:3/1:1, cambia `salida.ancho/alto` (luego se presenta dentro del 9:16).
- **Fondo:** un sólido por escena, de la paleta de la marca; textura `papel` (ruido 2–3 %) o `tela`; viñeta 10–15 %. Ejemplos: rojo temporada `#851622`, salvia `#B7C4AE`, terracota `#C2683F`, turquesa `#4892A1`, beige `#D9C49A`.
- **Luz/sombras:** dirección única para todos (`luz.angulo` 110–135° = sombra hacia abajo-derecha), sombra de caída blur ≈ 1 % del alto, opacidad 35–45 %, desplazada ≈ 1 % del alto; sombra de contacto blur 0.3 %, opacidad 50–60 %; color = fondo oscurecido (`tono` 0.25–0.3), nunca negro puro.
- **Objetos:** 3–6 en la variante A (ancho 15–55 % del cuadro, rotaciones −15…+35°, uno o dos cortados por el borde, centro libre para el texto); 6–10 distintos repetidos hasta 12–18 planos en B (ancho 30–55 %, acentos grandes 55–70 % cada ~3 s).
- **Stop-motion:** animación cuantizada a 12 fps (`fps_animacion`), «hervor» de 1–1.5 px, sin interpolación suave: eso es lo que lo hace sentir hecho a mano.
- **Entradas:** `pop` (0 s), `deslizar` (0.4–0.5 s con rebote leve, desde el borde más cercano), `caer` (0.3 s: escala 1.10→1, sombra lejana→pegada), `girar` (0.4 s).
- **Texto secuencial:** serif condensada de alto contraste (Instrument Serif, OFL, incluida), tamaño 0.046–0.052 del alto (por debajo de 0.04 no se lee en el celular), centrado en y = 0.50, **corte seco** entre trozos, 1–5 palabras por trozo, 0.6–1.25 s por trozo. Color con contraste ≥ 4.5:1 sobre el fondo: blanco sobre sólidos oscuros, tinta oscura (`#26301F`) sobre claros.
- **Logotipo ancla:** PNG blanco o del color de la marca, 8–22 % del ancho, centrado, y = 0.90–0.91, fijo; aparece después del primer cambio de escena.
- **Tarjeta final:** frase en serif 0.05 del alto + línea en sans condensada mayúsculas (Oswald, OFL) 0.018 con tracking 0.2; 1.5–2 s.
- **Grano/color:** no hace falta grano de película; la textura del fondo basta. No metas filtros: el color de la marca manda.

## Plantilla de guion / texto en pantalla
Pasa primero por la skill de guion (`../guion-reels-motivacionales/SKILL.md`: gancho 0–3 s, reenganche, identificable → compartible). Para este formato:
```
[0.0]  NEGACIÓN O TENSIÓN (2–4 palabras)      «no era cansancio»
[1.2]  GIRO / NECESIDAD (2–4 palabras)         «solo me faltaba»
[2.5]  OBJETO 1 (1–3 palabras, entra el objeto) «una taza»
[3.1]  OBJETO 2                                 «un limón»
[3.7]  OBJETO 3                                 «algo dulce»
[4.4]  CIERRE EMOCIONAL (el último objeto)      «y una pausa»
[6–11] (sin texto) productos por tiempo + logotipo
[11.9] FRASE DE MARCA + LLAMADA                 «té de hojas enteras» / «PEDIDOS EN EL PERFIL»
```
Regla: cada sustantivo del texto tiene un objeto que entra en ese cuadro. Nunca uses letra de canción como texto (aunque la referencia lo haga): escribe la tuya.

## Receta de sonido
- **Música:** instrumental de 92–110 bpm con golpe claro en cada tiempo (pluck/marimba + bombo suave). `scripts/musica.py --estilo pluck` (o `festivo` para temporada). Si usas una pista con licencia, pon su bpm en `ritmo.bpm` y mide su primer golpe en `ritmo.desfase`.
- **Corte = golpe:** todos los tiempos de la escena B y las entradas de A se escriben en compases (`"b6"` = tiempo 6) para que caigan exactos.
- **Efectos (automáticos desde `*_eventos.json`):** `pop` → «toc» de madera corto; `deslizar` → roce de papel 0.35 s que empieza 50 ms antes; `caer` → golpe sordo al aterrizar; `mosaico` → tic agudo por paso. Volumen de efectos −12 a −18 dB bajo la música: se sienten, no se oyen.
- **Silencio:** opcional 0.3–0.5 s de música en silencio antes del primer objeto (`--sin_musica_hasta`) para que el primer «toc» pegue más.
- **Voz:** el formato no la necesita. Si hay voz, pásala como 4.º argumento de `mezcla.sh` (la música baja por sidechain).
- **Mezcla final:** `scripts/mezcla.sh` → loudnorm dos pasadas a **−14 LUFS integrados**, limitador para **pico ≤ −1 dBTP** (queda ≈ −1.5), AAC 192 k.

## Implementación por código
```
plantillas/flatlay.py              motor (Pillow + numpy → ffmpeg)
plantillas/escena_ejemplo.json     el ejemplo: Taller Remedio
plantillas/objetos/                ocho objetos reales recortados (CC0)
plantillas/generar_objetos_demo.py objetos cenitales y logotipo de marca inventada, por código
scripts/recortar.py                foto sobre fondo liso → recorte con alfa, sin la sombra original
scripts/musica.py                  música + efectos por eventos
scripts/mezcla.sh                  normalización, mux y entrega sin metadatos
scripts/qa.py                      verificación + cuadrícula de control
scripts/render.sh                  todo en un comando
```
Flujo:
```bash
cd mi_proyecto
python3 <skill>/scripts/recortar.py foto_frasco.jpg objetos/frasco.webp --ver revision.jpg      # por cada producto
cp <skill>/plantillas/escena_ejemplo.json escena.json                        # editar: objetos, tiempos, textos, colores
python3 <skill>/plantillas/flatlay.py escena.json --preview 0.4 --hoja hoja.jpg --cada 1   # y otra vez con --formato 16:9
bash <skill>/scripts/render.sh escena.json pluck 57                          # render + música + mezcla + QA
```
Claves del JSON (todas opcionales salvo `salida`, `escenas`):
- `ritmo`: `bpm`, `desfase`, `stopmotion`, `fps_animacion`, `hervor_px`. Tiempos como número (s) o `"bN"` (tiempo N).
- `fondo` / `luz`: globales; cada escena puede sobreescribirlos.
- `objetos`: `{"id": "ruta.png"}`. En cada escena: `id, x, y` (0–1, centro), `ancho` (fracción del ancho), `rot`, `entra`, `sale`, `entrada` (`pop|deslizar|caer|girar`), `desde`, `dur_entrada`, `z`, `giro` (grados por segundo), `dur_salida` + `hacia` (sale resbalando).
- Escena: `empuje` `[1, 1.02]` acerca la cámara muy despacio. Fondo: `luz_lateral` oscurece hacia la esquina contraria a la ventana.
- Escena `uno_por_tiempo`: `secuencia` de `{id, ancho, rot, tiempos}`, `paso` (`"b1"`), `y_objeto`.
- `transicion`: `{"tipo":"mosaico","dur":0.8,"columnas":8,"semilla":5,"sesgo":[0.7,-0.5],"reticula_alfa":0.25}`.
- `textos` globales (secuenciales) y `textos` por escena (tarjeta): `texto, y, tam, fuente, color, sombra, tracking, fundido` (0 = corte seco).
- `logo`: `png` o `texto`, `ancho`, `y`, `inicio`.

Rendimiento medido: 13.5 s a 1080×1920 ≈ 40 s en 2 núcleos (las rotaciones se cachean).

## Material: dónde buscarlo

En [`referencias/busqueda-material.md`](referencias/busqueda-material.md) está qué tipo de imagen, pintura o video pide cada escena de este formato, las búsquedas listas para Wikimedia Commons, Internet Archive, Art Institute, The Met, NASA, Library of Congress, Openverse y Flickr Commons, un prompt para que un agente haga la búsqueda y las reglas de licencia. Para correr todas las búsquedas de un jalón y elegir en una hoja de contacto:

```bash
python3 scripts/buscar_material.py --lote plantillas/busquedas_material.json --salida material/candidatos
```

## Formatos: 9:16 y 16:9

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

Arriba, seis momentos del ejemplo en 16:9; abajo, los mismos en 9:16, con su propia composición. Si tu material es otro, revisa el encuadre de cada plano igual: una hoja de cuadros por formato antes de renderizar.

Por defecto 1080×1920. Horizontal 1920×1080:

```bash
python3 plantillas/flatlay.py escena.json --formato 16:9 [--preview 0.33 | --frame 4.2]   # también 1:1, 4:5, ANCHOxALTO
FORMATO=16:9 bash scripts/render.sh carpeta/escena.json                                  # render + música + QA
```
o en el JSON: `"salida": {"ancho": 1920, "alto": 1080}` o `"salida": {"formato": "16:9"}`.

Qué cambia en horizontal:
- **Disposición transpuesta:** los objetos colocados a mano intercambian `x` e `y`, así lo que rodeaba al texto arriba y abajo lo rodea a izquierda y derecha y nadie se encima. `"salida": {"transponer": false}` lo apaga; un objeto o texto con `"horizontal": {"x": ..., "y": ..., "ancho": ...}` usa esos valores.
- **Tamaños:** `ancho` de objetos y logo es fracción del lado corto (0.55 → 594 px en ambos) y ningún objeto pasa del 62 % del alto (uno acostado sí puede: `"alto_max": 0.98` en el objeto). Texto y sombras se miden igual que en vertical (`tam` 0.038 → 73 px).
- **Mosaico:** `columnas` cuenta el lado corto: 8×14 celdas en vertical, 14×8 en horizontal, siempre casi cuadradas.
- **`uno_por_tiempo`:** el objeto sigue al centro (`y_objeto`), el logo en `y` 0.9.

`qa.py` acepta 1080×1920 y 1920×1080 (`--res ANCHOxALTO` para otra). En vertical, texto entre 13 % y 76 % del alto; el logo ancla a `y` 0.9 queda bajo la interfaz de Reels: súbelo a 0.74 si debe leerse siempre.

## Lista de verificación final
- [ ] Texto legible en el cuadro 0; contraste ≥ 4.5:1; ningún objeto lo tapa (centro libre en A).
- [ ] Todas las sombras van hacia el mismo lado y tienen sombra de contacto; ningún objeto «flota» salvo durante `caer`.
- [ ] Cada entrada cae en su palabra o en el golpe (revisa 2–3 entradas cuadro a cuadro).
- [ ] Hay un cambio fuerte (mosaico, color o escala) antes de los 7 s.
- [ ] El logotipo no aparece encima del mosaico de transición (ponle `inicio` después de la transición).
- [ ] Bordes de recorte limpios sobre el color (sin halo blanco del fondo original).
- [ ] `qa.py` en verde: 1080×1920 (o 1920×1080), 24 o 30 fps, −14 ±1 LUFS, TP ≤ −1, duración, sin metadatos; mirar `cuadricula.jpg`.

## Errores conocidos (y su arreglo)
- **Texto claro sobre fondo claro** (pasó en la prueba): sobre salvia/beige usa tinta oscura y `sombra: 0`.
- **Deslizamiento invisible:** si el objeto arranca muy lejos, con stop-motion a 12 fps solo se ven 1–2 pasos. La plantilla ya calcula la distancia justa al borde; no subas `dur_entrada` de 0.6 s.
- **Halo en recortes:** recorta con `--margen` mayor o pinta el borde; revisa el PNG sobre un color saturado.
- **Rotaciones finas que tiemblan:** la caché redondea a 0.5°; el hervor de stop-motion es intencional (bájalo a 0 para un look «render limpio»).
- **Pico verdadero > −1 dBTP tras AAC:** `mezcla.sh` ya limita a 0.78 lineal y re-mide; no saltes el script.
- **`hash()` de Python** no es estable entre procesos: la plantilla usa `zlib.crc32` para que `--frame` y el render den el mismo hervor.

## Entrega sin metadatos
`mezcla.sh` reescribe sin etiquetas globales ni de pista (`-map_metadata -1 -map_metadata:s -1 -map_chapters -1 -fflags +bitexact`) y quita el SEI de x264 (`filter_units=remove_types=6`). `qa.py` falla si queda alguna etiqueta o la firma del codificador.

## Qué no copiar de las referencias
Productos, marcas, ilustraciones y logotipos ajenos; canciones y sus letras (F6-01 usa la letra como texto); portadas de libros u objetos con diseño de terceros visibles en primer plano.
