# Créditos del material — «Dieciséis amaneceres»

Todo es de la NASA: moderno, a color y de **dominio público** ([pautas de uso](https://www.nasa.gov/nasa-brand-center/images-and-media/)). La NASA no respalda este ejemplo.
Los clips van sin audio, a 24 cuadros/s; se eligieron tramos sin rótulos ni logotipos. Las tomas de la Tierra están giradas 180° (la cámara las grabó con el suelo arriba).

## Video
| Archivo | Ficha en images.nasa.gov | Desde | Qué es |
|---|---|---|---|
| `amanece.mp4` | [Earth from Space in 4K – Expedition 65 Edition](https://images.nasa.gov/details/jsc2022m000172_Earth_in_4K_Expedition_65_Edition) | 27:42.6 | ciudades de noche y el Sol que sale (cámara rápida) |
| `costa.mp4` | [Earth in 4K – Expedition 67-68 Edition](https://images.nasa.gov/details/jsc2023m000111_Earth_in_4K_Space_Station_Expedition_67_68_Edition) | 42:52.2 | ciudades de una costa, de noche (aclarada) |
| `aurora.mp4` | la misma | 8:42.5 | aurora verde y roja |
| `nubes.mp4` | la misma | 21:48.1 | mar y nubes |
| `desierto.mp4` | la misma | 10:10 | desierto |
| `sol.mp4` | la misma | 49:33 | el Sol sobre la Tierra, con un panel solar |
| `caja.mp4`, `noche.mp4`, `azul.mp4`, `saludo.mp4` | [Spacewalk 101](https://images.nasa.gov/details/jsc2026m000932_Spacewalk_101_AVAIL1080p) | 0:49.7 · 0:43.8 · 0:08.4 · 3:12.4 | caminatas espaciales |

## Foto
| Archivo | Ficha | Cambios |
|---|---|---|
| `astronauta.jpg`, `astronauta_m.png` | [iss075e0263935](https://images.nasa.gov/details/iss075e0263935) | recorte; bandera y parches sin color, para no identificar a la persona (lleva el visor abajo) |
| `estacion_foto.jpg`, `estacion_m.png` | [iss066e080432](https://images.nasa.gov/details/iss066e080432) | la estación desde una nave que la rodeó en 2021; recorte por luz |
| `am_01.jpg` … `am_16.jpg` | [iss073e0988954](https://images.nasa.gov/details/iss073e0988954), [iss072e487315](https://images.nasa.gov/details/iss072e487315), [iss074e0779393](https://images.nasa.gov/details/iss074e0779393), [iss073e1068530](https://images.nasa.gov/details/iss073e1068530), [iss074e0796544](https://images.nasa.gov/details/iss074e0796544), [iss071e001425](https://images.nasa.gov/details/iss071e001425), [iss066e152098](https://images.nasa.gov/details/iss066e152098), [iss074e0784492](https://images.nasa.gov/details/iss074e0784492), [iss071e092499](https://images.nasa.gov/details/iss071e092499), [iss067e124188](https://images.nasa.gov/details/iss067e124188), [iss071e487194](https://images.nasa.gov/details/iss071e487194), [iss069e023948](https://images.nasa.gov/details/iss069e023948), [iss061e123468](https://images.nasa.gov/details/iss061e123468), [iss067e189024](https://images.nasa.gov/details/iss067e189024), [iss072e030246](https://images.nasa.gov/details/iss072e030246), [iss072e010164](https://images.nasa.gov/details/iss072e010164) | dieciséis **amaneceres** en órbita, de días distintos (así los describe cada ficha); encuadre cerrado sobre el Sol |
| `horizonte_m.png` | — | calculada por código desde `amanece.mp4` |

Los recortes se rehacen con `hacer_recortes.py` (dice qué originales bajar).

## Datos en pantalla y su fuente
- 16 vueltas, 16 amaneceres en 24 horas; una vuelta cada 90 minutos, aprox.; 5 millas por segundo (8 km/s); habitada sin pausa desde noviembre de 2000; 109 m de punta a punta; 15 países: [NASA, Space Station Facts and Figures](https://www.nasa.gov/international-space-station/space-station-facts-and-figures/).
- Usa la hora universal (UTC), elegida para todos los socios; vuela a unos 400 km de altura: [ESA, 20 questions for 20 years](https://blogs.esa.int/alexander-gerst/2018/11/21/spacestationfaqs/).
- La línea día/noche y los dos soles de puntos son dibujos, no una medición.

No se usa nada del reel de referencia: ni personas, ni marcas, ni textos.

Tipografías (todas OFL, en `kit/fonts/`): Inter, Archivo (`kt/Archivo-OFL.txt`), IBM Plex Mono (`kt/IBMPlexMono-OFL.txt`), PT Serif, Montserrat.
