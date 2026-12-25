# Créditos del material (archivo_tipografico)

El material de `src/` es de la NASA y de su antecesora, la NACA (obra del gobierno de Estados Unidos, sin derechos de autor:
<https://www.nasa.gov/nasa-brand-center/images-and-media/>), más dos películas del archivo Prelinger declaradas de dominio público. Viene
completo en el repo, recortado, sin audio y comprimido. Nada sale de los reels de referencia: ni cuadros, ni personas, ni marcas, ni textos.

## Película de archivo en movimiento

| Archivo | Qué se ve | Ficha | Año | Enlace |
|---|---|---|---|---|
| `motor_color.mp4`, `manos_motor.mp4` | Técnicos conectan los tubos que miden la presión en un motor, a color | GRC-2014-CM-0141, «A Tunnel Through Time», 2:54 y 2:58 | años 50 | https://images.nasa.gov/details/GRC-2014-CM-0141 |
| `despega.mp4`, `nubes.mp4` | Un cuatrimotor rueda por la pista y luego vuela sobre las nubes | GRC-2014-CM-0141, 11:39 y 11:47 | años 40 | https://images.nasa.gov/details/GRC-2014-CM-0141 |
| `teclas_manos.mp4` | Manos sobre las teclas | «Basic Typing, Part I: Methods», película de la Marina de EE. UU., 14:06 | 1943–44 | https://archive.org/details/basic_typing_1 |
| `operadora_1.mp4`, `operadora_2.mp4` | Operadoras frente a la impresora de una computadora, a color | «On Guard! The Story of SAGE», 3:50 y 4:03 | 1956 | https://archive.org/details/OnGuard1956 |
| `avion.mp4` | El mismo cuatrimotor contra cielo liso (solo en `edl_tv`) | GRC-2014-CM-0141, 6:55 | años 40 | https://images.nasa.gov/details/GRC-2014-CM-0141 |

## Fotos y tomas de hoy

| Archivo | Ficha | Año | Enlace |
|---|---|---|---|
| `heroina.jpg`, `heroina_mate.png` | LRC-1953-B701_P-80435, cintas perforadas de manómetro para la calculadora de relés | 1953 | https://images.nasa.gov/details/LRC-1953-B701_P-80435 |
| `regla.jpg`, `regla_mate.png` | GRC-1951-C-27174, «NACA Computer» con regla y calculadora mecánica | 1951 | https://images.nasa.gov/details/GRC-1951-C-27174 |
| `microscopio.jpg` | LRC-1952-B701_P-74769, «Women Computer» con lector y calculadora | 1952 | https://images.nasa.gov/details/LRC-1952-B701_P-74769 |
| `manometro.jpg` | ARC-1943-AAL-4962, «Computers» leyendo el tablero de manómetros | 1943 | https://images.nasa.gov/details/ARC-1943-AAL-4962 |
| `consola.jpg` | LRC-1953-B701_P-80138, trabajadoras en la consola de un túnel (en `edl_tv`) | 1953 | https://images.nasa.gov/details/LRC-1953-B701_P-80138 |
| `telelector.jpg` | GRC-1952-C-29212, «NACA Computer» con el telelector | 1952 | https://images.nasa.gov/details/GRC-1952-C-29212 |
| `oficina.jpg` | GRC-1957-C-43712, oficina de computadoras del túnel de 8 × 6 pies | 1957 | https://images.nasa.gov/details/GRC-1957-C-43712 |
| `grupo.jpg`, `grupo_mate.png` | LRC-1959-B701_P-00007, «Women Scientists» | 1959 | https://images.nasa.gov/details/LRC-1959-B701_P-00007 |
| `gabinetes.jpg` | LRC-1947-B701_P-51532, calculadora de relés (de la versión anterior) | 1947 | https://images.nasa.gov/details/LRC-1947-B701_P-51532 |
| `consola_1955.jpg` | GRC-1955-C-39782, máquina calculadora, sin su rótulo (de la versión anterior) | 1955 | https://images.nasa.gov/details/GRC-1955-C-39782 |
| `mira.jpg`, `mira_mate.png` | LRC-1943-B701_P-33044, trabajadora del laboratorio | 1943 | https://images.nasa.gov/details/LRC-1943-B701_P-33044 |
| `placa_foco.mp4`, `placa_mano.mp4`, `racks.mp4` | ARC-20190821-AAV3214, tomas de apoyo del centro de supercómputo, 3:15, 2:57 y 1:18 | 2019 | https://images.nasa.gov/details/ARC-20190821-AAV3214-ModularSupercomputer-BRollResource-NASAWeb |
| `chip.jpg` | GRC-2015-C-00595, circuito de carburo de silicio | 2015 | https://images.nasa.gov/details/GRC-2015-C-00595 |
| `oblea.jpg` | NHQ201803280007, manos con una oblea (recorte sin rostro ni logotipo) | 2018 | https://images.nasa.gov/details/NHQ201803280007 |
| `pasillo.jpg` | GSFC_20171208_Archive_e002027, pasillo de supercómputo | 2017 | https://images.nasa.gov/details/GSFC_20171208_Archive_e002027 |

- **Datos en pantalla**: «computadora» como puesto y «unas 35 mujeres en una sola oficina» salen de la ficha GRC-1957-C-43712
  («approximately 35 women with advanced mathematical skills»). Si cambias el tema, cambia también el dato y su fuente.
- «Luego llegó la máquina» va sobre las operadoras de 1956: la imagen es de otra dependencia, no de la oficina de la foto. El video no dice
  que lo sea; si tu guion lo dice, busca la película que sí corresponde.
- **Personas**: varias fichas traen nombres. El video no nombra a nadie ni pone palabras en su boca; haz lo mismo.
- **Mates** (`*_mate.png`): hechos con `kit/mate_foto.py` (MediaPipe + GrabCut + filtro guiado).
- **Por código**: televisor, hoja con resaltado, letrero de ladrillo, etiquetas y palabra-logo (`kit/fx/da_archivo_tipografico.py`).
- **Fuentes**: Inter, Instrument Serif, Playfair Display, PT Serif, Montserrat y Liberation Serif, todas con licencia SIL OFL 1.1 en `kit/fonts`.
- La NASA pide no usar su logotipo ni sugerir que respalda tu pieza.
