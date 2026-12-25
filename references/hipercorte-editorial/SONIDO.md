# Diseño sonoro medido en 30 videos (39.0 min, 3509 transiciones)

**Cómo se midió.** Voz separada con UVR‑MDX‑Net (modelo 9703, ONNX) y análisis solo sobre la pista sin voz; los cortes vienen de `an/`. **Medido:** tiempos, niveles, duraciones, tempo, paros y desfases. **Inferido por reglas espectrales (nadie lo oyó):** el nombre de cada efecto y si un golpe es efecto o batería. Un golpe que se repite a intervalo fijo se cuenta como música (`pulsos`), así que un efecto puesto exactamente sobre el pulso puede faltar. «Azar» = la misma cuenta con los sonidos corridos en el tiempo (20 veces): lo que coincide con un corte sin intención.

## 1 · Transición visual × sonido (% de transiciones con ese sonido encima; entre paréntesis lo esperado por azar)

| transición (n) | algún efecto | impacto | sub_bajada | barrido | subida | tic | golpe_seco | papel | metal | ding | glitch | tecleo | silencio |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| corte (1967) | 35 (30) | 10.9 (9.1) | 0.3 (0.3) | 21.0 (17.7) | 1.0 (1.2) | 2.2 (1.8) | 2.7 (1.6) | 0.2 (0.1) | 0.3 (0.1) | 0.3 (0.2) | 0.0 (0.0) | 0.1 (0.0) | 0.4 (1.0) |
| barrido/zoom (613) | 50 (32) | 18.8 (10.7) | 0.3 (0.2) | 31.3 (18.2) | 3.9 (1.0) | 2.8 (2.0) | 0.8 (1.4) | 1.0 (0.2) | 0.0 (0.0) | 0.0 (0.2) | 0.0 (0.0) | 0.0 (0.0) | 0.5 (1.1) |
| desenfoque (156) | 42 (28) | 17.3 (8.7) | 0.0 (0.3) | 23.1 (16.0) | 0.0 (0.9) | 4.5 (2.1) | 0.6 (1.8) | 0.0 (0.2) | 0.0 (0.2) | 0.0 (0.2) | 0.0 (0.0) | 1.3 (0.1) | 0.0 (1.2) |
| suave (109) | 32 (31) | 11.9 (9.3) | 0.0 (0.3) | 15.6 (18.1) | 1.8 (1.1) | 1.8 (2.1) | 2.8 (1.6) | 0.0 (0.1) | 0.0 (0.0) | 0.9 (0.1) | 0.0 (0.0) | 0.0 (0.0) | 0.0 (1.3) |
| destello (334) | 59 (30) | 24.6 (9.3) | 3.3 (0.2) | 40.1 (18.6) | 0.0 (1.2) | 1.8 (1.2) | 2.1 (1.1) | 0.0 (0.1) | 0.0 (0.0) | 0.9 (0.2) | 0.0 (0.0) | 0.0 (0.0) | 0.3 (0.9) |
| negativo (216) | 49 (31) | 16.7 (8.7) | 0.0 (0.4) | 35.6 (21.0) | 0.9 (1.3) | 0.5 (0.8) | 0.9 (1.1) | 0.0 (0.0) | 0.0 (0.0) | 0.0 (0.2) | 0.0 (0.0) | 0.0 (0.0) | 0.0 (0.9) |
| negro (114) | 32 (28) | 14.9 (10.1) | 0.0 (0.1) | 24.6 (15.5) | 0.9 (0.7) | 0.0 (0.4) | 0.9 (1.3) | 0.0 (0.2) | 0.0 (0.0) | 0.0 (0.1) | 0.0 (0.0) | 0.0 (0.0) | 0.0 (1.8) |
| TODAS (3509) | 41 (30) | 14.4 (9.4) | 0.5 (0.3) | 25.6 (18.0) | 1.4 (1.1) | 2.2 (1.7) | 2.1 (1.5) | 0.3 (0.1) | 0.2 (0.1) | 0.3 (0.2) | 0.0 (0.0) | 0.1 (0.0) | 0.3 (1.1) |

Conteos:

| transición | impacto | sub_bajada | barrido | subida | tic | golpe_seco | papel | metal | ding | glitch | tecleo | silencio |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| corte | 215 | 5 | 414 | 20 | 43 | 53 | 4 | 6 | 5 | 0 | 1 | 7 |
| barrido/zoom | 115 | 2 | 192 | 24 | 17 | 5 | 6 | 0 | 0 | 0 | 0 | 3 |
| desenfoque | 27 | 0 | 36 | 0 | 7 | 1 | 0 | 0 | 0 | 0 | 2 | 0 |
| suave | 13 | 0 | 17 | 2 | 2 | 3 | 0 | 0 | 1 | 0 | 0 | 0 |
| destello | 82 | 11 | 134 | 0 | 6 | 7 | 0 | 0 | 3 | 0 | 0 | 1 |
| negativo | 36 | 0 | 77 | 2 | 1 | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| negro | 17 | 0 | 28 | 1 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 |

Desfase real del acento contra el corte (veces sobre el azar, por ventana; >1.3 = intención):

- barrido: -375 ms ×0.88 · -325 ms ×0.97 · -275 ms ×0.69 · -225 ms ×1.01 · -175 ms ×0.91 · -125 ms ×1.27 · -75 ms ×1.53 · -25 ms ×2.23 · +25 ms ×2.29 · +75 ms ×1.32 · +125 ms ×1.23 · +175 ms ×0.94 · +225 ms ×1.13 · +275 ms ×0.78 · +325 ms ×0.82 · +375 ms ×0.83
- impacto: -188 ms ×1.29 · -162 ms ×1.19 · -138 ms ×1.44 · -113 ms ×1.48 · -88 ms ×1.78 · -63 ms ×1.74 · -38 ms ×1.68 · -13 ms ×1.85 · +12 ms ×1.65 · +37 ms ×1.35 · +62 ms ×1.03 · +87 ms ×1.15 · +112 ms ×1.18 · +137 ms ×0.91 · +162 ms ×0.88 · +187 ms ×0.79
- tic: -188 ms ×0.75 · -162 ms ×0.94 · -138 ms ×0.83 · -113 ms ×0.32 · -88 ms ×1.03 · -63 ms ×1.08 · -38 ms ×1.52 · -13 ms ×0.95 · +12 ms ×1.28 · +37 ms ×0.99 · +62 ms ×1.48 · +87 ms ×1.11 · +112 ms ×0.81 · +137 ms ×0.69 · +162 ms ×1.66 · +187 ms ×0.79

## 2 · Cada efecto

| efecto | total | por min | cae en corte % | desfase mediano ms (p25…p75) | duración med s | nivel med dB (contra la mezcla) |
|---|---|---|---|---|---|---|
| impacto | 1221 | 31.3 | 32 | -7 (-42…+26) | 0.09 | -2 |
| sub_bajada | 40 | 1.0 | 30 | -2 (-19…+18) | 0.78 | -2 |
| barrido | 804 | 20.6 | 66 | +1 (-62…+66) | 0.39 | -15 |
| subida | 49 | 1.3 | 49 | -23 (-90…-0) | 1.07 | -16 |
| tic | 284 | 7.3 | 22 | +10 (-38…+44) | 0.04 | -10 |
| golpe_seco | 243 | 6.2 | 25 | -6 (-36…+34) | 0.06 | -11 |
| papel | 19 | 0.5 | 37 | +31 (+3…+35) | 0.15 | -13 |
| metal | 13 | 0.3 | 31 | -26 (-64…+17) | 0.20 | -17 |
| ding | 24 | 0.6 | 25 | -12 (-23…+5) | 0.21 | -13 |
| glitch | 1 | 0.0 | 0 | +0 (+0…+0) | 0.07 | -12 |
| tecleo | 5 | 0.1 | 60 | -27 (-27…-1) | 0.67 | -9 |
| silencio | 88 | 2.3 | 11 | +30 (-30…+93) | 0.33 | -32 |

- Barrido en corte: empieza -192 ms (p25…p75 -309…-95) y su cima llega a +1 ms del corte.
- 27 % de las 49 subidas desembocan en un golpe (≤250 ms).
- 77 paros intermedios: 27 % regresan con golpe y 21 % regresan en un corte (±150 ms).
- Cortes a tempo dentro de tramos con pulso: 17 % (±45 ms) de 839.

## 3 · Entrada de escena por rol (anotaciones disponibles; % con ese sonido)

| rol (n) | impacto | sub_bajada | barrido | subida | tic | golpe_seco | papel | glitch | silencio |
|---|---|---|---|---|---|---|---|---|---|
| metraje (327) | 13 | 0 | 29 | 1 | 1 | 2 | 1 | 0 | 0 |
| palabra (287) | 17 | 1 | 20 | 2 | 2 | 3 | 0 | 0 | 1 |
| objeto (92) | 12 | 1 | 28 | 1 | 1 | 4 | 0 | 0 | 0 |
| tarjeta_blanca (77) | 25 | 1 | 32 | 0 | 6 | 1 | 0 | 0 | 0 |
| retrato (56) | 25 | 5 | 41 | 4 | 0 | 2 | 0 | 0 | 0 |
| ventana (42) | 17 | 0 | 26 | 2 | 5 | 5 | 0 | 0 | 2 |
| tarjeta_negra (42) | 21 | 2 | 21 | 0 | 2 | 2 | 0 | 0 | 0 |
| rafaga (41) | 17 | 2 | 34 | 2 | 2 | 0 | 0 | 0 | 0 |
| otro (39) | 15 | 0 | 31 | 0 | 10 | 10 | 0 | 0 | 0 |
| documento (22) | 36 | 0 | 32 | 5 | 0 | 0 | 0 | 0 | 0 |
| fotos_flotantes (16) | 12 | 0 | 6 | 0 | 6 | 0 | 0 | 0 | 0 |
| lateral (16) | 19 | 0 | 44 | 0 | 0 | 0 | 0 | 0 | 0 |
| logo (15) | 7 | 0 | 13 | 0 | 0 | 7 | 0 | 0 | 0 |
| dossier (13) | 31 | 0 | 38 | 0 | 0 | 0 | 0 | 0 | 0 |
| papel (12) | 33 | 0 | 50 | 0 | 0 | 0 | 0 | 0 | 0 |
| tablero (11) | 27 | 0 | 55 | 0 | 0 | 0 | 0 | 0 | 0 |
| odometro (10) | 20 | 0 | 30 | 10 | 0 | 10 | 0 | 0 | 0 |
| negro (10) | 20 | 0 | 40 | 0 | 0 | 0 | 0 | 0 | 0 |
| muro (9) | 22 | 0 | 22 | 0 | 0 | 0 | 0 | 0 | 0 |
| terminal (9) | 11 | 0 | 44 | 0 | 0 | 0 | 0 | 0 | 0 |
| frase_foto (7) | 14 | 0 | 43 | 0 | 0 | 0 | 0 | 0 | 0 |
| editorial (7) | 29 | 0 | 57 | 0 | 0 | 0 | 0 | 0 | 0 |
| panel (6) | 33 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| titulo_cine (4) | 50 | 25 | 50 | 0 | 0 | 0 | 0 | 0 | 0 |
| grafica (4) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| titulo_detras (4) | 75 | 0 | 25 | 0 | 0 | 0 | 0 | 0 | 0 |

## 4 · Música por video

| video | s | cortes | efectos/min | tramos con pulso (bpm) | % con pulso | nivel dB | cede bajo voz dB | paros | tono (confianza) | sub/grave/medio/agudo dB |
|---|---|---|---|---|---|---|---|---|---|---|
| DZaSDottv8a | 99 | 145 | 50 | 133, 125 | 32 | -20.0 | 1.2 | 1 | La mayor (0.74) | -5/-6/-5/-15 |
| DaIoeJuhUOE | 94 | 71 | 45 | 123, 88 | 47 | -8.1 | 1.1 | 1 | Do mayor (0.76) | -2/-10/-14/-22 |
| DfNWN82R0wR | 110 | 274 | 64 | 91, 130, 96, 128, 129, 129, 129, 129 | 47 | -6.4 | -0.6 | 1 | La menor (0.49) | -2/-10/-15/-20 |
| DM5EqooNNOP | 49 | 33 | 42 | — | 0 | -14.2 | 0.1 | 2 | Do mayor (0.76) | -1/-9/-14/-24 |
| DgK4AA8heJV | 73 | 177 | 76 | 134, 88, 87 | 33 | -5.2 | 2.3 | 4 | Do mayor (0.78) | -2/-13/-18/-21 |
| DclpjyxhKF6 | 78 | 97 | 54 | 123, 88 | 37 | -8.4 | 0.8 | 0 | Do mayor (0.8) | -2/-10/-12/-21 |
| Dc803cWhYln | 104 | 173 | 101 | 134, 102, 102 | 31 | -10.8 | 0.1 | 6 | Do mayor (0.71) | -2/-10/-14/-18 |
| DaDhP4JNAq9 | 70 | 118 | 61 | 119, 126 | 37 | -12.7 | 0.2 | 2 | Do mayor (0.77) | -3/-7/-8/-18 |
| DfFsUfUx0dZ | 80 | 189 | 52 | 102, 101, 102, 102, 102, 102, 102, 102, 88 | 50 | -8.5 | 1.5 | 1 | Do mayor (0.78) | -2/-11/-15/-23 |
| DdHKc5GBqT- | 95 | 214 | 71 | 102, 102, 88, 88, 113 | 23 | -8.1 | 0.9 | 5 | Do mayor (0.82) | -2/-10/-13/-21 |
| DXo87Pvj3Q6 | 103 | 86 | 118 | 125, 131, 131, 131, 131, 131, 86, 85, 87, 126 | 41 | -7.0 | 3.2 | 16 | La menor (0.69) | -2/-13/-19/-23 |
| DT7-oUKAWHj | 103 | 91 | 134 | — | 0 | -11.3 | -0.1 | 8 | Re menor (0.77) | -4/-7/-7/-12 |
| DSSabF0CL1W | 54 | 107 | 60 | — | 0 | -8.1 | 1.1 | 1 | La menor (0.89) | -2/-9/-14/-22 |
| Dasq8-6tbt9 | 75 | 92 | 83 | 85, 85, 124 | 59 | -8.8 | 2.1 | 2 | La menor (0.74) | -2/-7/-16/-18 |
| DRmh_HjCOo6 | 55 | 112 | 49 | — | 0 | -13.2 | 0.6 | 0 | Do mayor (0.86) | -4/-7/-6/-19 |
| DfxH1gUoKlp | 89 | 240 | 73 | — | 0 | -9.6 | 1.3 | 3 | Si menor (0.65) | -2/-12/-16/-20 |
| DZX6oZmtadq | 116 | 77 | 43 | — | 0 | -17.6 | 0.4 | 3 | Sol mayor (0.75) | -4/-7/-6/-18 |
| Dee-mp9BJqG | 119 | 115 | 83 | 95 | 6 | -7.6 | 0.8 | 0 | La menor (0.77) | -2/-9/-15/-19 |
| Df2Q7Gso5UL | 97 | 156 | 73 | 89, 130, 130 | 27 | -7.7 | 1.5 | 4 | La menor (0.65) | -2/-11/-16/-21 |
| DXJ91GVhakc | 51 | 34 | 80 | 118, 94, 118, 117 | 19 | -14.2 | 0.0 | 4 | La mayor (0.66) | -2/-10/-18/-22 |
| DOvSTHYiFup | 41 | 106 | 101 | — | 0 | -8.9 | -1.6 | 2 | Re mayor (0.67) | -3/-9/-9/-14 |
| DhDnRoxxzit | 84 | 194 | 54 | 133 | 32 | -9.6 | 0.1 | 1 | Do mayor (0.84) | -2/-10/-12/-16 |
| Df41qjAIlmG | 110 | 75 | 24 | 98, 98 | 12 | -15.6 | 0.4 | 0 | Re mayor (0.76) | -2/-10/-14/-32 |
| DL5D1W2CX2r | 46 | 41 | 91 | — | 0 | -17.3 | 2.1 | 4 | Do menor (0.71) | -3/-9/-7/-14 |
| Dg-fjk4o3X1 | 81 | 237 | 66 | 88 | 20 | -7.3 | 1.3 | 2 | Do mayor (0.8) | -2/-11/-14/-25 |
| DM2gpnuNibz | 50 | 25 | 40 | 134, 101 | 29 | -12.9 | 1.1 | 2 | La# menor (0.64) | -9/-9/-2/-18 |
| Ddy9H_LIZgr | 65 | 53 | 97 | — | 0 | -21.7 | 0.6 | 4 | La menor (0.84) | -2/-12/-16/-28 |
| DOqWXP8iO3l | 45 | 51 | 120 | — | 0 | -5.5 | 0.1 | 1 | Re menor (0.64) | -2/-8/-13/-21 |
| DgdeNj9R-Kg | 29 | 27 | 59 | — | 0 | -8.5 | 2.7 | 2 | Do mayor (0.57) | -2/-9/-15/-21 |
| Da5jDu6twVc | 71 | 99 | 96 | 120, 120, 120 | 12 | -14.8 | 0.4 | 6 | La menor (0.66) | -2/-11/-15/-13 |

Medianas: 68 efectos/min · música -9 dB contra la mezcla · cede 0.8 dB bajo la voz · 2.3 paros/min de 0.32 s · pulso claro en 19/30 videos (cuartiles [95.0, 107.0, 129.0] bpm) · 14 cambian de pista (tempo) a media pieza.

## 5 · Diez reglas de diseño sonoro (con números)

1. **No suena cada corte.** 41 % de las transiciones lleva algo encima y 30 % saldría por pura casualidad: el efecto puesto a propósito está en 1 de cada 6 cortes aproximadamente. En el corte seco casi no se distingue del azar (35 % contra 30 %).
2. **El sonido premia a la transición vistosa.** Llevan sonido: destello 59 %, barrido/zoom 50 %, negativo 49 %, desenfoque 42 %, corte seco 35 %. La disolvencia suave (32 %) y el paso a negro (32 %) quedan al nivel del azar: ahí se deja respirar.
3. **Destello = barrido + golpe.** 40 % lleva barrido (azar 19 %) y 25 % impacto (azar 9 %); es también donde caen casi todas las sub-bajadas ligadas a corte (3.3 % contra 0.2 %).
4. **La cima del barrido va EN el corte.** Mediana +1 ms; la ventana de ±50 ms junta 2.3 veces lo esperado por azar y a más de 125 ms ya no hay intención. El soplo empieza ~190 ms antes (entre 95 y 310) y dura 0.39 s de mediana.
5. **El impacto entra justo o un pelo antes, nunca tarde.** El exceso sobre el azar está entre −100 y +25 ms (×1.65–1.85) y desaparece después de +50 ms.
6. **Jerarquía de niveles** (contra la mezcla completa): impacto −2 dB, sub-bajada −2, tic −10, golpe seco −11, barrido −15, subida −16. El barrido se siente; no se anuncia.
7. **Lo grave manda en la base.** La música tiene su energía en 20–90 Hz (−2 dB del total), y baja a −10 en graves, −14 en medios y −21 en agudos: el lugar de la voz queda libre de origen.
8. **Casi no hay ducking.** La base cede 0.8 dB (mediana) en 250–5000 Hz bajo la voz. La claridad sale del reparto de frecuencias (la voz queda ~12–15 dB arriba en 300–4000 Hz en los dos videos comprobados), no de un bombeo.
9. **Silencios cortos y contados.** 2.3 paros por minuto de 0.32 s de mediana. Solo 27 % regresa con golpe: el vacío es puntuación, no siempre preparación. Las subidas son escasas (1.3 por minuto, ~1.1 s) y 27 % desemboca en un golpe.
10. **La música cambia con el bloque y el corte no obedece al compás.** 19 de 30 videos tienen tramos con pulso claro (cuartiles 95, 107 y 129 bpm) y 14 cambian de tempo a media pieza. Los cortes caen a tempo 17 % de las veces, igual que el azar (17 %): el montaje sigue a la voz y a la idea.

**Corrección a lo medido antes sobre la mezcla con voz:** los «tics en dos de cada tres cortes» eran sobre todo eses de la voz. Sin la voz quedan 7.3 tics por minuto y solo 2.2 % de los cortes lleva uno (azar 1.7 %). Las notas `sonido` de `part/` que hablan de tics por palabra no se sostienen; los efectos fuera de corte tampoco siguen el inicio de palabra (39 % contra 40 % de azar).

**Límites.** Un sonido real de los clips (motor, multitud, agua) puede quedar clasificado como barrido o papel. Papel, metal, campana, glitch y tecleo suman 62 casos en 39 min: son indicios, no estadística. La batería irregular puede contarse como impacto; por eso 68 % de los impactos no cae en corte. La voz de archivo que el separador no reconoce puede quedar en la pista.

## 6 · Coincidencia del motor con la referencia

`kit/sonido_partitura.py --efectos <id>.json`, medido con el mismo detector en 12 videos: el **78 % de los efectos reaparece a ±60 ms** (72–84 %; por azar, 9–31 %) y el 70 % además con la misma familia de sonido (62–76 %; azar 3–13 %). La curva de energía por segundo correlaciona 0.81–0.95. En la partitura los tiempos son exactos: lo que falta es lo que el detector ya no distingue bajo la música (sin música, en el video probado, recupera 88 %). Modo por reglas, probado en un EDL real: 18 % de los cortes con impacto (referencia 18 %) y 34 % con barrido (referencia 27 %).
