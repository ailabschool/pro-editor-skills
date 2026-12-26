---
name: pantalla-analogica-tubo-vhs-codigo
description: "Úsala para que un plano de un video editado por código con Pro Editor se vea en un monitor de tubo, en cinta VHS con contador y fecha, o hecho de símbolos de código que se vuelven video; trae además 4 transiciones (cambio de canal, tubo que se apaga, cinta que se desgarra, código que se vuelve la toma siguiente), en 16:9 o 9:16. Necesita Python (OpenCV, Pillow, NumPy) y ffmpeg; trae ejemplo reproducible y verificador."
---

# Pantalla de tubo, cinta VHS y código

Skill general: un plugin del motor (`ea_analogico`) que se pone plano por plano dentro del EDL, sin instalar nada más. Si quieres filtrar un MP4 ya terminado con muchos looks, usa `vhs-filtros-analogicos`, que corre otro motor.

```json
{"src": "src/clip.mp4", "dur": 36, "look": "none", "tin": {"type": "ea_canal", "frames": 7},
 "gfx": [{"type": "ea_osd", "start": 0, "dur": 36, "modo": "PLAY", "fecha": "01 ENE 2027"}],
 "post": [{"type": "ea_vhs", "fuerza": 0.9}]}
```

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

**Muestra con sonido**: [ver el video](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/pantalla-analogica-tubo-vhs-codigo.mp4) (15 s, «la memoria es una cinta»). Es `scripts/examples/pantalla_analogica/muestra_169.json`, armado por `muestra.py`; su sonido usa `kit/terminal` del repo completo.

## Antes de usarla: para que te salga igual

1. **Instala lo que usa**: `pip install opencv-python numpy pillow` y **ffmpeg** en el PATH. Las fuentes vienen en `scripts/kit/fonts`.
2. **Material del ejemplo**: viene completo; no hay nada que bajar.
3. **Comprueba tu máquina**: `python3 scripts/kit/verificar.py scripts/examples/pantalla_analogica`. Debe terminar en «Todo listo».
4. **Mira antes de renderizar todo**: `python3 scripts/kit/proedit.py tu_edl.json --sheet hoja.jpg --every 9` y compárala con `formatos.jpg`.

## Las piezas

| Nombre | Dónde va | Qué se ve | Claves |
|---|---|---|---|
| `ea_tubo` | `post` | Vidrio curvo, líneas de barrido, brillo de fósforo y una banda que rueda | `fuerza` 1, `curva` .05 (0 = plano) |
| `ea_vhs` | `post` | Color corrido, renglones que tiemblan, banda de seguimiento, polvo | `fuerza` 1, `banda` (sin ella pasa sola; `false` la quita; 0 a 1 la fija), `seed` |
| `ea_codigo` | `post` | El plano hecho de letras y símbolos que llueven | `color`, `celda` 18, `llueve` .7, `resuelve` = cuadro en que se vuelve video, `dur_res` 9 |
| `ea_osd` | `gfx` | Letras de videocasetera, contador y fecha | `modo` PLAY · REC · REW · FF · PAUSA, `fecha`, `reloj` en segundos |
| `ea_canal` | `tin`, 6–8 cuadros | Estática y salto vertical | |
| `ea_apaga` | `tin`, 8–10 | El plano se aplasta a una línea de luz y el siguiente se enciende | |
| `ea_cinta` | `tin`, 6–9 | La cinta se desgarra por renglones | |
| `ea_matriz` | `tin`, 10–14 | El plano se vuelve código y el código se vuelve el siguiente | `color` |

## Reglas
- **El orden importa**: primero la cinta y después el tubo (`post: [ea_vhs, ea_tubo]`). La cinta se ve *dentro* del monitor, no encima.
- **Texto chico, fuera**: `ea_vhs` rompe la letra chica. Los subtítulos van después o el plano lleva `"banda": false`.
- **Dos o tres transiciones de estas por video.** Si todas las uniones son estática, deja de sorprender.
- **`ea_codigo` pide una forma clara**: una cara o una silueta con contraste. Un paisaje parejo queda en ruido. `celda` de 14 a 18 para que se reconozca.
- `ea_canal` y `ea_apaga` destellan: no las pongas seguidas.
- La fecha del `ea_osd` se lee como dato: que sea la del video o una que no engañe.
- Cada pieza pide su sonido (estática, clic del tubo, motor): están en `kit/terminal/foley.py`, de `modo-terminal-y-monitores`.

## Con qué embona
- **Antes**: un plano limpio de medio segundo, para que se note que cambió la pantalla. **Después**: `modo-terminal-y-monitores` o `hud-y-diagramas-sobre-la-toma`.
- Le va a `glitch-onirico-terminal`, `ensayo-cinematico-titular-gotico` y `edit-motivacional-hud-palabras`.

## Cómo usarla
1. Arma tu EDL con la skill de estilo que toque o empieza de `scripts/examples/pantalla_analogica/build_edl.py` (`--formato 16:9` o `9:16`; sin la opción, los dos).
2. Para combinarla con otra skill del kit copia `scripts/kit/fx/ea_analogico.py` a su `scripts/kit/fx/` y las fuentes `gt/`, `pv/` y `ea/` a su `scripts/kit/fonts/`. En el repo completo ya están juntos.
3. Hoja de cuadros en los dos formatos y luego `python3 scripts/kit/proedit.py edl.json salida.mp4`.

**Nivel de paridad**: look propio hecho con código; no reproduce un reel medido.
