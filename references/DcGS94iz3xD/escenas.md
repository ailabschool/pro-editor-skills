# Fichas por técnica (DcGS94iz3xD → kit/fx/tg_tipografia_gigante.py)

## 1. Palabra roja gigante — GFX `tg_palabra`
- Global (`"gfx"` en la raíz), `start` en cuadros del video, cruza cortes. `over_finish: true` (rojo puro, sin grano ni viñeta).
- `{"type":"tg_palabra","w":"PALABRA","start":74,"dur":4,"color":"#fe0300","top":0.0,"bottom":0.992,"xscale":0.37,"tracking":-0.05,"maxw":0.985,"x":0.5,"over_finish":true}`
- Una palabra a la vez, 2–8 cuadros (media 4.6), sin animación. Palabras ≥5 letras chocan con los bordes (tope 0.985 del ancho).
- Tildes, ¿ y Ñ: con `acentos: true` (por defecto) la palabra se encoge para que la tilde quepa en el alto.
- `melt` (0.8 px) suaviza el borde como la compresión del original.

## 2. Destello quemado — POST `tg_pop`
- Plano de 1 cuadro con el mismo material + `post:[{"type":"tg_pop","pre":true}]` y `finish` sin tope (`cap 1`, sin viñeta) para que llegue a blanco.
- Ganancia por canal B,G,R = 4.5, 6.5, 8.0 y desplazamiento −22: el rojo satura primero, luego amarillo, luego blanco. `post: N` posteriza (opcional).
- Úsalo al inicio de un plano nuevo o como cuadro de transición (original: 20, 49, 54, 74, 198, 286).

## 3. Negativo de alto contraste — POST `tg_hicon`
- `lo`/`hi` estiran la luminancia (110–225 por defecto), azul en medios (`blue` 0.9), G y R desplazados `px` 0.006 y 0.012 del ancho → bordes amarillo/azul. `lente: true` añade borde redondeado y franjas de color (cuadros 0–1).
- Siempre 1–2 cuadros. El helper `hicon()` del ejemplo pone `look: none`.

## 4. Barrido — POST `tg_latigo`
- `amt` fracción del ancho (0.1–0.25) o rampa `[a, b]`, `ang` grados, `ca` aberración (0.02–0.025 del ancho). Con `start`/`dur` solo en los primeros cuadros del plano (entrada en barrido).

## 5. Velo claro — POST `tg_velo` (`color` #f3d7cf, `a` 0.6). 1 cuadro antes del plano final.

## 6. Interfaces — SHOTS `tg_ui`
- `modo`: `timeline` (`tc`, `cabezal`), `nodos`, `dock`, `vectorscopio`, `rueda` (`vals`), `ruedas` (`sat`), `scopes`, `curva`, `herramientas`, `celular` (`abrir`), `celular_lista` (sube sola).
- Siempre con `post tg_lente` (viñeta circular, `r` 0.5–0.62) y `fx.dof`; inclinación con `cam.rx`/`rz`. Sin marcas ni logotipos reales.

## 7. Ojo macro — SHOTS `tg_ojo`
- `ojo: {cx, cy, r_iris, x0, x1, hu, hl, apertura, reflejo, iris_bgr, pupila}`. Reflejo del editor en el iris por defecto.
- Tonos con `look`: cálido (`TUNG_OSC`), claro (`CLARO` + gain 1.25), neutro, azul (`AZUL`). Deriva mínima con `cam.s` 1.0→1.04.

## 8. Portada de libro — POST `tg_portada`
- Pone el plano (p. ej. el ojo) como foto de portada, título en Inter Light grande y subtítulo, sobre camisa a cuadros generada. `lines`, `small`, `ink`.

## 9. Escenas de relleno
- `tg_reloj`: despertador con plantas sobre la mesa (minutero que avanza, segundero rojo).
- `tg_noche`: casi negro con 4–9 luces desenfocadas y cabeza en contraluz.

## 10. Etalonaje (looks del ejemplo)
`TUNG` / `TUNG_OSC` (tungsteno), `EXT` (exteriores desaturados), `BW`, `FRIO` (1 cuadro frío), `AZUL`, `CLARO`, `NEUTRO`, `ROJO`. Acabado global: viñeta 0.45, grano 0.045, bloom 0.12, soft 0.35, ca 0.0015, cap 0.92, contraste 1.55 con pivote 8 (sube medios), saturación 0.86.
