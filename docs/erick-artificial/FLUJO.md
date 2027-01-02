# El flujo, paso a paso

Cada paso dice qué entra, qué skill se carga, qué sale y qué impide seguir. El motor es [`corto-neon-terminal`](../../skills/corto-neon-terminal/SKILL.md): un episodio es **un archivo de unas 60 líneas** que amarra escenas a frases de la voz.

```mermaid
flowchart LR
  A[1 Tema y dato] --> B[2 Guion] --> C[3 Voz y palabras] --> D[4 Montaje]
  D --> E[5 Material] --> F[6 Escenas] --> G[7 Hoja] --> H[8 Render]
  H --> I[9 Portada, copy, srt] --> J[10 Revisión y entrega]
  G -. se corrige aquí .-> F
```

| # | Paso | Skill | Sale | No sigas si… |
|---|---|---|---|---|
| 1 | Tema y dato | [`historia-con-evidencia`](../../skills/historia-con-evidencia/SKILL.md) para el criterio de prueba | una idea, una cifra, su fuente | la cifra no está en la fuente original, o la noticia tiene más de 2 semanas |
| 2 | Guion | [`estructuras-por-tipo-de-video`](../../skills/estructuras-por-tipo-de-video/SKILL.md) | 1,150 a 1,250 caracteres | hay dos conceptos, o falta la letra chiquita |
| 3 | Voz y palabras | [`revision-pronunciacion-voz`](../../skills/revision-pronunciacion-voz/SKILL.md) · [`voz-a-palabras-json`](../../skills/voz-a-palabras-json/SKILL.md) | `voz.mp3`, `palabras.json` | una marca o sigla se oye mal |
| 4 | Montaje | [MONTAJES.md](MONTAJES.md) · [MAPA-DE-SKILLS.md](MAPA-DE-SKILLS.md) | lista de frases con su escena | dos frases seguidas usan la misma escena |
| 5 | Material | [`licencias-de-clips`](../../skills/licencias-de-clips/SKILL.md) · [`laminas-tecnicas-y-planos-propios`](../../skills/laminas-tecnicas-y-planos-propios/SKILL.md) | carpeta de clips | un clip es de uso personal o se repite |
| 6 | Escenas | [`corto-neon-terminal`](../../skills/corto-neon-terminal/SKILL.md) y las del mapa | `episodio.py` | `edl` marca una frase que la voz no dice |
| 7 | Hoja | comandos `hoja` y `finales` | todo el video en una imagen | algo se sale, se tapa o queda vacío |
| 8 | Render y sonido | el mismo motor | `episodio.mp4` a −14 LUFS | la voz queda a menos de 12 dB sobre la música |
| 9 | Portada, copy, subtítulos | [`portadas-y-cierres`](../../skills/portadas-y-cierres/SKILL.md) | `.jpg`, `.txt`, `.srt` | la portada no se lee a 120 px de ancho |
| 10 | Revisión y entrega | [`revision-y-exportacion-final`](../../skills/revision-y-exportacion-final/SKILL.md) · [REVISION.md](REVISION.md) | archivo sin metadatos | queda una FALLA o falta el visto bueno de Erick |

## Antes del primer video

```bash
pip install opencv-python numpy pillow cairocffi mediapipe faster-whisper     # y ffmpeg y gcc en el sistema
cd docs/erick-artificial/plantilla
python3 episodio.py hoja prueba.jpg 12      # compárala con hoja.jpg
```

La primera vez calcula los planos propios (servidores, código, circuitos) y tarda varios minutos; después usa la caché.

## 1. Tema y dato

- Noticia de **2 semanas como máximo**, o un concepto que un negocio necesita.
- Abre la fuente original, no la nota que la cita, y copia la cifra exacta. Si la da la propia empresa, el guion lo dice.
- Prueba rápida: «parece A, pero es B, y en tu negocio pasa igual». Si no se puede completar, busca otro tema.
- No repitas un tema ni un concepto ya publicado.

## 2. Guion (65 a 80 segundos)

| Parte | Segundos | Qué dice |
|---|---|---|
| Gancho | 0–3 | Un hecho raro dicho como si nada |
| Qué pasó | 3–20 | Quién, dónde, cuándo y una cifra |
| La sorpresa | 20–40 | Lo que nadie esperaba |
| El concepto | 40–55 | «Eso se llama…», explicado para quien no programa |
| Letra chiquita | 3–5 s | Qué falta por comprobar |
| Tu negocio | 5–8 s | «En tu empresa pasa igual», con ventas, inventario o facturas |
| Remate | 2–3 s | Una frase que se pueda citar |
| Cierre | 8–10 s | Siempre igual, abajo |

> ¿Pregunta que se contesta en cinco palabras?
> Sígueme. Los cursos de AI Lab School están en mi perfil, y para consultoría, escríbeme por mensaje directo.

**Para que la voz lo diga bien:** frases de 5 a 12 palabras, números con letra, siglas como suenan, puntos suspensivos para una pausa corta. Nada de «increíble» ni «no vas a creer».

## 3. Voz y palabras

1. Revisa si ya existe la voz de ese guion. **Una sola toma**: no se genera dos veces.
2. Si sobra una frase fuerte a la mitad, [`segundo-video-misma-voz`](../../skills/segundo-video-misma-voz/SKILL.md) saca otro video sin pagar otra voz.
3. Saca los tiempos: `python3 kit/palabras.py voz.mp3 -o palabras.json --guion guion.txt`
4. Compara lo que se oyó con el guion, sobre todo marcas, siglas y cifras.

## 4. Montaje

1. Escribe el guion en renglones, uno por idea.
2. Elige el montaje que se parece a tu tema en [MONTAJES.md](MONTAJES.md).
3. Para cada renglón, busca en [MAPA-DE-SKILLS.md](MAPA-DE-SKILLS.md) qué **hace** la frase, no de qué habla.
4. Decide la **escena protagonista**: una que solo sirva para esta historia. Si no existe, se dibuja (una lámina nueva son unas diez líneas).

## 5. Material

- Tomas filmadas antes que fotos. Ningún clip se repite dentro del video.
- `python3 kit/licencias.py --audita episodio.py --vetados vetados.json` antes del render y antes de entregar. Guarda el número del clip en el nombre del archivo; si no, la auditoría no lo ve.
- Un clip libre también se mira: gestos, logotipos, máscaras con dueño.
- Servidores, código, túneles y planetas casi siempre son de uso restringido: usa los planos propios (900001 a 900103).
- La persona del gancho **hace lo que dice la voz**. Nunca una cara cualquiera.

## 6. Escenas

Copia `plantilla/` a tu carpeta de trabajo, fuera del repo, y cambia las frases. Donde va un tiempo cabe una frase: la escena entra cuando la voz la dice.

```bash
export PRO_EDITOR=/ruta/a/pro-editor-skills
python3 episodio.py edl
```

## 7. Hoja antes del render

```bash
python3 episodio.py hoja hoja.jpg 12
python3 episodio.py finales finales.jpg
python3 episodio.py cuadros c.jpg 1.2 43.6
```

**Aquí se corrige casi todo**, en minutos. Mira sobre todo `finales`: la letra crece, y en el último cuadro es donde se sale o tapa algo.

## 8. Render y sonido

```bash
python3 episodio.py            # episodio/episodio.mp4
python3 episodio.py audio      # rehace solo el sonido
```

- Cada gesto suena a lo que es; el motor lo pone. Para agregar: `v.suena(("monedas", t))`.
- La música va baja. Mandan la voz y los efectos.
- Medio segundo de silencio antes de la frase importante.
- Si tarda demasiado: [`granja-render-por-tramos`](../../skills/granja-render-por-tramos/SKILL.md).

## 9. Portada, copy y subtítulos

- **Portada**: el lenguaje del gancho. Dos a cuatro palabras gigantes, el sujeto recortado que las tapa apenas, marca con cursor arriba. Todo dentro del recorte 3:4. No afirma más que la fuente: si «intentó», no dice «lo hizo».
- **Copy**: de 50 a 90 palabras, sin emojis: gancho distinto al del video, el dato, el remate, la misma pregunta, la fuente y el crédito del material.
- **Subtítulos**: `.srt` desde `palabras.json`, con las marcas bien escritas.

## 10. Revisión y entrega

```bash
python3 kit/destellos.py episodio/episodio.mp4
python3 kit/revisar.py episodio/episodio.mp4 --exportar EA-AAAAMMDD-NOMBRE01.mp4
python3 kit/sin_metadatos.py EA-AAAAMMDD-NOMBRE01.mp4 --revisa
```

Alguien lo **oye con audífonos y con el teléfono**, de corrido. Se entregan video, portada, copy y `.srt` con el mismo nombre. **Nada se publica ni se programa sin el visto bueno de Erick, video por video.**
