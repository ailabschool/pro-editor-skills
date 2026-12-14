# Créditos del material (comic_edit)

Nada de los reels de referencia (DduRKPCy5Bd, Dg229NFp1PX) se reutiliza: ni personajes, trajes, máscaras u ojos, ni emblemas,
ni telarañas como signo de un personaje, ni periódicos, nombres, logotipos o fotogramas de películas.
Todo eso se sustituyó por diseños propios generados por código y por película de archivo en dominio público.

| Archivo | Título | Autor / fuente | Licencia declarada | URL |
|---|---|---|---|---|
| `src/joven.mp4` (04:54.5–04:57.7), `src/joven2.mp4` (03:59.5–04:02.7), `src/mayor.mp4` (03:51–03:54.2), `src/mujer.mp4` (05:47–05:50.2), `src/camisa.mp4` (06:07–06:10.2) — 640×480, 24 fps, sin audio | Using the Bank (1947) | Encyclopaedia Britannica Films, Prelinger Archives (archive.org `Usingthe1947`) | `licenseurl`: creativecommons.org/licenses/publicdomain/ | https://archive.org/details/Usingthe1947 |
| `src/*_matte.mp4` | Mattes de persona de los cinco clips anteriores | Generados con `hacer_mattes.py` (MediaPipe selfie_segmenter, Apache-2.0) | Derivados del mismo material | — |
| `src/factory.mp4` (03:15–03:19), `src/crowd.mp4` (09:45–09:49) | Achievement USA (1955) | Sound Masters (General Motors), Prelinger Archives (`Achievem1955`) | `licenseurl`: creativecommons.org/licenses/publicdomain/ | https://archive.org/details/Achievem1955 |
| `src/computers.mp4` (04:30–04:34) | On Guard! The Story of SAGE (1956) | IBM Corporation, Military Products Division, Prelinger Archives (`OnGuard1956`) | `licenseurl`: creativecommons.org/licenses/publicdomain/ | https://archive.org/details/OnGuard1956 |
| `src/rocket.mp4` (00:53–00:57) | Space Shuttle Launch and Landing Highlights | NASA JSC (`SpaceShuttleLaunchAndLandingHighlights`) | `licenseurl`: creativecommons.org/publicdomain/mark/1.0/ | https://archive.org/details/SpaceShuttleLaunchAndLandingHighlights |

Generado por código (sin fuente externa, diseños propios):
- Héroe del loop cenital: figura con casco liso, cresta y visor en V, dibujada con trazo de tinta y rayado (`kit/fx/ce_cenital.py`).
- Emblema: hexágono con rayo y picos de estallido (`ce_base.emblema_mask`).
- Periódico «LA GACETA IA» (cabecera, titulares y columnas inventadas) (`ce_base.periodico`).
- Visor de dos lentes geométricas, estallido de rayos, láseres, aspas, mosaico en vitral, papel y papel arrugado, tramas de puntos.

Tipografías (SIL OFL 1.1): Anton (`kit/fonts/ce/Anton-OFL.txt`), Bangers (`kit/fonts/ce/Bangers-OFL.txt`), Montserrat (`kit/fonts/OFL.txt`).

Notas:
- Los títulos Prelinger se apoyan en la etiqueta de dominio público del propio archive.org; no se verificó cada película por separado.
- Las personas de la película de 1947 llevan nombres y oficios ficticios en el ejemplo («Diego, contador», «Ana, maestra», «Don Luis, dueño»); no se afirma nada real sobre ellas.
- Texto en pantalla: propio (IA y aprendizaje). No es traducción del guion de los reels.
