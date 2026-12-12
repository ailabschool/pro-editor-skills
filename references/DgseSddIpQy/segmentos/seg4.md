# Segment 4 — 45.0 s to 60.0 s (frames 1080–1439 @24 fps)

Method: all 360 frames decoded and diffed (mean-abs-diff on a 480 px proxy, cut threshold 25). Caption extents tracked per frame on a 1916x120 strip. Tile grid, card, eyepiece and title measured on full-res 1916x1078 PNGs. Proxies and tiles are in /home/claude/work/zoom/seg4/. "f#" means frame index from 45.000 s (f0 = 45.000, f24 = 46.000).

## 1. Shot table

| # | start s | end s | fr | footage type | source kind | camera move (measured) | grade (hex) | texture | caption visible | transition IN |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | <45.000 | 45.917 | 23 (+1 inv) | robot hand + human hand reaching (Creation-of-Adam pose), black bg | stock/CG video | no usable scale lock (few features). Light ramps up: mean luma 19→33 (+70 %) over 23 fr. Glow on fingertips grows | black #020308, mids #1a2c3f, warm highlights #aa8e58 (yellow-cream rim light on teal skin) | bloom on highlights, grain, vignette | "they get" → "they get there" → reset "the" → "the technology" | (from seg 3) |
| 2 | 45.958 | 46.375 | 1 inv + 9 | factory robot arms over a parts tray, shallow DOF | stock video | static (s=0.999, drift −6 px x, −9 px y over 8 fr) | teal mono: #000d1b / #08516e / #337388, cream window #7d8e85 | heavy DOF blur, grain, vignette | "the technology" | INVERT FLASH, 2 fr (f23 outgoing inverted, f24 incoming inverted) |
| 3 | 46.417 | 47.042 | 16 (+1 inv) | night city skyline, bokeh windows | stock video | slow drift (scale unreliable, ~1.0) | very dark navy #00060e / #020b16, window light #1a4b60, rare orange points | soft focus, grain | "the technology" → "the technology stops" → reset "being" | hard cut |
| 4 | 47.083 | 47.958 | 4 inv + 17 | CPU chip held in gloved fingers, macro | stock video, 12 fps step (pairs of identical frames) | tilt/rotate of chip in hand (footage), no added scale (s=1.002) | black #00050b, glove teal #377188, gold chip #a7946f | bloom on gold, DOF, grain | "being" → "being the" → "being the advantage" | INVERT FLASH: f50 (last city frame) + f51–54 (first 4 chip frames) inverted |
| 5 | 48.000 | 48.750 | 19 | SPLIT SCREEN: two talking-head interview clips side by side | 2 stock/interview videos composited | each half static; divider drifts x 953→962 | left panel warm-dark, right teal; #06090d / #1a4253 / skin #9a8176 | grain, vignette | reset "Two" → "Two companies" | TILE GRID reveal (out phase, 6 fr) |
| 6 | 48.792 | 49.625 | 21 | banknote flicked/spinning, extreme motion blur | stock video 24 fps (every frame different) | footage spin; motion blur streaks at ~30° (lower-left→upper-right), rotation ~4° over the shot | natural color, desaturated: #3f4336 / #757261 / #a7a594, green seal ~#3a7a55 | baked motion blur, grain | "Two companies spending" (word lands on cut) → reset "hundreds" | hard cut |
| 7 | 49.667 | 50.958 | 32 | banknote stack being counted/flipped, macro of portrait bill | stock video, 12 fps step (every image held 2 fr) | footage motion (bills flip), no added move | DUOTONE flicker: shadows #001527, teal mids #014260–#156583, cream-yellow highlights #9b8657 (peaks visibly yellow ~#d8bc60). Some steps pure cyan mono (no yellow) | grain, vignette, some steps have black top band (bill edge) | "hundreds" → "hundreds of" → "hundreds of billions" → reset "of" → "of dollars" | hard cut |
| 8 | 51.000 | 51.708 | 18 | white faceless mannequin/3D head + shoulders, black bg | CG stock video | static, then IN-SHOT STEP PUNCH-IN at 51.458 (+~13 %: silhouette width 652→748 px), 0-frame | neutral grey: #020308 / #737474 / #bcbbb8 | soft glow, grain | reset "to" → "to build" | hard cut |
| 9 | 51.750 | 52.167 | 11 | robot face, orange under-light on eyes/nose, black bg | CG stock video | static (s=1.001); luma fades up 10.6→16.4 | black #000005, orange #ac390b (nose), dark brown #1e0d09 | glow, grain | BIG TITLE "intelligence" (small caption hidden) | hard cut, title lands on cut |
| 10 | 52.208 | 52.542 | 9 | same type robot face, cyan, with HORIZONTAL LIGHT BAND across eyes | CG stock video (+ band) | static (s=0.999) | blue-grey #001a26 / #1a2a36 / #61787f, face cyan #085d7e, band warm white #a3a39c | band = soft gaussian, grain | BIG TITLE "intelligence" (unchanged) | hard cut (title persists across cut) |
| 11 | 52.583 | 53.583 | 25 | talking-head interview, wide, seated, table lamp right | interview video | static (s=1.005) | near-black teal #040509 / #06131a, warm lamp/skin #936f59, lamp base deep red | grain, vignette | reset "And" → "And one" → "And one of" → "And one of them" → reset "already" | hard cut, word lands on cut |
| 12 | 53.625 | 54.375 | 19 | same interview, tight close-up (punch ~1.9x, softer = digital crop or 2nd cam) | interview video | slow push s=1.029 over 11 fr (≈0.26 %/fr) | #040509 / #05131a / skin #9b725e | grain, vignette | "already knows" (1 fr after cut) → "already knows that" → reset "the" → "the most" | hard cut (punch-in) |
| 13 | 54.417 | 55.042 | 16 | two people at laptop in front of giant aquarium window | stock video, PILLARBOXED 4:3 inset x 252–1664 (1412 px wide, full height) | static | #010002 bars, aquarium #001423 / #0a3544, warm skin | grain, vignette | "the most" → "the most valuable" | TILE GRID (in on shot 12, out on this shot) |
| 14 | 55.083 | 55.375 | 8 | man in suit conducting / gesturing in wood-panel concert hall, warm downlights | stock video, PILLARBOXED 4:3, same inset | static | #04060a / wood #2c211d / warm #9d7f5f, faint cyan math scribbles overlaid in-footage | grain | "the most valuable" → "the most valuable thing" (1 fr after cut) | hard cut |
| 15 | 55.417 | 56.292 | 22 | wood plank being planed, flying shavings (high-speed) | stock video (slow motion) | static (s=0.975, drift) | dark teal #0d1216, wood #6f5c4a, shavings cream #b1a38b | DOF, grain | reset "they'll" → "they'll ever" → "they'll ever build" → reset "isn't" (1 fr before cut) | hard cut |
| 16 | 56.333 | 56.792 | 12 | EYEPIECE MONTAGE: 12 different circular images, 1 frame each (orbit engravings, star chart, illustrated celestial map, armillary rings, blue orbital blueprint, eclipse corona, sun-face woodcut, polygon manuscript, radial diagram…) | still images composited into a fixed telescope-eyepiece ring | aperture shrinks: diameter 1660→1627→1590→…→1265 px (scale 1.00→0.76 over 12 fr, decelerating ~−37→−25 px/fr); center ≈ (962, 540) | each image keeps own palette (cream paper #c9bfa4, blueprint #0a2c42, gold sun #b4770d); ring black #020106 | ~2 px chromatic fringe on aperture edge, grain, ring has dark ribs | "isn't" → "isn't the" → "isn't the model" | hard cut (circle → circle match) |
| 17 | 56.833 | 57.208 | 10 | moon surface macro in the same eyepiece ring | still image + ring composite | hold 6 fr (aperture 1265 px, moon zoom s≈1.09 drift), then 57.083–57.208 ring+image slide DOWN out of frame and fade to black (luma 48→35→21→5→4.5) | moon greys #353e44 / #4d565a / #777f7f | grain | "isn't the model" → reset "It's" → "It's the" | hard cut (last circle) |
| 18 | 57.250 | 57.875 | 16 | daytime crescent moon in teal sky over cream clouds | stock video/still | f294–295: out-of-focus eyepiece rim (dark, cream edge) passes downward revealing sky (tilt-up exit); then slow push (luma 99.7→103) | sky #14485f / #1b5d76 / #217292, clouds cream #afa69b | strong vignette, grain, soft | "It's the" → "It's the story" | 2-fr "rim wipe" (eyepiece exits downward) |
| 19 | 57.917 | 57.958 | 2 | WHITE FLASH | generated | — | f310 pure #fcfcfd; f311 = inverted incoming office shot (reads near-white, #edeef3 mids, dark windows) | — | caption invisible (white on white) | flash |
| 20 | 58.000 | 58.667 | 17 | night office building facade, lit windows | stock video | static until 58.375, then SHRINKS INTO CARD (see §2) | black #010000, warm windows #846c59 / #e8b080 | VERTICAL SMEAR GLITCH f315–319 and f326–328, grain | reset "And" → "And most" → "And most companies" | white flash + 1 inverted frame |
| 21 | 58.708 | 58.875 | 5 | CPU die top-down, square package, gold core | stock/CG still | inside the card (790x790, slightly keystoned), static | navy #06070c, chip cyan/gold, pins grey #848b8b | grain | "And most companies" → reset "in" | hard cut inside card |
| 22 | 58.917 | 58.958 | 2 | abstract swirling fluid / rotational blur (f334 green-teal-cream, f335 red-pink-teal) | stock texture video | rotational blur | #4a252e / #6a4d58 / #a1b0a0 | heavy blur, grain | "in" → "in tech" (lands f335) | hard cut |
| 23 | 59.000 | 59.333 | 9 | dark storm clouds, glowing sun disc with tiny HUD label text beside it | stock video + small HUD text (yellow-white, 3 short lines ~8 px) | slow drift (s≈0.95 unreliable) | navy #070d18 / #0e273d, sun glow orange #874731 | grain, vignette | "in tech" → "in tech and" | hard cut (swirl) |
| 24 | 59.375 | 59.625 | 7 | GREEN BAR CHART: ~22 giant glowing vertical bars behind a figure leaning on a car (headlights green) | CG / generated 3D scene | static (s=0.997) | green-monochrome: #012936 shadows, #207469 / #2a8977 bars, near-black sky #020308 | glow, grain, vignette | "in tech and finance" (1 fr after cut) | hard cut |
| 25 | 59.667 | >60.0 | 8+ | same green bars behind a rooftop/platform | CG | static | #01202c / #1e7162 / #288c71 | glow, grain | "in tech and finance" | hard cut |

## 2. Transition catalogue

### A. Invert flash (photographic negative)
Occurrences: 45.958–46.000 (f23–24), 47.083–47.250 (f50–54), 57.958 (f311, after white flash).
- Frame-by-frame (A1): f22 normal hands → f23 hands inverted (RGB 255−x) → f24 incoming factory inverted → f25 incoming normal. Symmetric 1+1 around the cut.
- A2: f49 normal city → f50 city inverted → f51, 52, 53, 54 chip inverted (the chip footage is 12 fps, so 2 unique images) → f55 chip normal. 1 + 4.
- A3: f310 white → f311 incoming inverted → f312 normal.
- Parameters: full negative of the already graded frame. Teal/cream grade inverts to cream-white bg #cec4c2, salmon-orange mids #a65f4b, navy darks #2c3454. Mean luma jumps 33→171. Caption is NOT inverted (stays #ffffff and sits on top). No blur, no scale change.
- Recipe: `if f in invertFrames: frame = 255 - graded(frame)`, then draw the caption. Put 1 inverted frame on the outgoing side and 1–4 on the incoming side.

### B. Tile grid reveal (8x4 opaque grey tiles)
Occurrences: IN 47.792–47.958 then OUT on cut 48.000–48.167; IN 54.167–54.375 then OUT on cut 54.417–54.583.
- Grid: 8 cols x 4 rows. Tile = 239.5 x 269.5 px (exact frame divisions; measured edges at x=236,476,720,962,1204,1444,1686 and y=272,543,814). 1–2 px dark seam between tiles (the image shows through).
- Fill: flat warm light grey #bbb9b3–#c2c0bc (measured 187,185,179 center; 194,192,188 brighter frame). The global vignette sits ON TOP of the tiles (corner tiles read ~#7d7b77, a 37 % falloff).
- Tiles snap on at full opacity, 1 frame each, in random order. No per-tile fade or scale.
- IN coverage per frame (instance 2, counted): f220 ~4/32 → f221 ~14 → f222 ~20 → f223 ~27 (84 %) → hold f224–225 at 27–28/32. Instance 1: 2 → 9 → 15 → 21+edge tiles (~70 %), hold 1 fr. Never 100 %: 4–6 holes stay open so the old shot peeks through.
- OUT: the cut happens under the tiles. On the cut frame the remaining tiles drop to ~55 % opacity (new shot visible through, washed toward grey) and about 30 % of them vanish. They then vanish at random: coverage per frame ~55 % → 40 % → 25 % → 10 % → 0 over 4–5 frames (f72–77 and f226–231). Luma trace: 138 → 82 → 80 → 69 → 56 → 41 → 35.
- Caption stays on top, white over the grey tiles (low contrast is accepted). A new caption word lands on the first IN frame (instance 2: "the" at f220) or on the cut (instance 1: "Two" at f72).
- Recipe:
```
order = shuffle(range(32)); inCounts = [4,14,20,27,27,27]   # per frame
for k,f in enumerate(IN): draw first inCounts[k] tiles of order, alpha 1
cut to next shot
outAlive = random subset 70% of shown; per frame remove ~25% of original; alpha 0.55
apply vignette after tiles; caption last
```

### C. Split screen (two portraits)
48.000–48.750. Two clips side by side, each cropped to a half-frame (~958 px) and roughly centered on the face. Divider: vertical light line 3–5 px wide at x≈955–962 that drifts slowly (±5 px over the shot). Divider color pale greenish/blue-grey #a8bba2–#a8b3c8, luma 158–187, with a slight glow. Left panel shows a darker, warmer interior; right panel a teal bg. The split appears from under the tile grid (B, OUT phase).

### D. Hard cut with baked motion blur (banknote spin)
48.792. Hard cut straight into footage that already carries extreme directional blur (~30° diagonal, streak length ~200–300 px) and a slow rotation. Each of the 21 frames is unique. No added effect.

### E. 12 fps step-print + duotone flicker (banknote counting)
49.667–50.958. Every image is held 2 frames (frame diffs alternate ~1 / 20–70). Per 2-frame step the grade jumps between:
- cream/yellow-on-teal duotone (yellow-pixel share 8–32 %)
- pure cyan monotone (yellow share 0–2 %).
Measured yellow share per step: .13 .13 .32 .08 .08 .02 .00 .10 .12 .09 .02 .02 .00 .05 .04 .09. Recipe: duotone map (shadow #001527 → mid #156583 → highlight #9b8657/#d8bc60); per step pick highlightMix ∈ {0, 0.3, 0.6, 1} at random. Step = 2 frames.

### F. Big title over a face + horizontal light band
51.750–52.542 (20 frames, 2 shots). The title snaps on at the cut (0 → full in 1 frame) and stays static, the same size and position across the cut to the second face shot. It disappears on the cut at 52.583, where the small caption returns. Light band (shot 10): a full-width horizontal gaussian band, peak at y≈400 (37 % H), FWHM ≈260 px (24 % H), peak luma ~175 on a bg of 32–45. Color warm white #a3a39c, screen/add blend, static for 9 frames, passes across the eyes. Recipe: `band = exp(-((y-400)/155)^2) * 0.62; out = screen(frame, band*#a3a39c)`.

### G. Eyepiece circle match-cut montage → moon → sky
56.333–57.333 (24 frames).
- f272–283: fixed black ribbed telescope-eyepiece ring. Inside the aperture a different circular image every frame (12 images, 1 frame each). Each image is chosen so that its main circle fills the aperture and is centered → reads as a continuous circle.
- Aperture diameter per frame (row 540): 1660, 1627, 1590, (dark), (dark), 1491, 1430, 1416, 1399, 1354, 1314, 1265 → then steady 1265 (56.833–57.042). Scale 1.00 → 0.76, decelerating. Center x≈962, y≈540; at large sizes the circle overflows top and bottom.
- f284–289: moon held in the aperture (6 fr).
- f290–293: ring and moon slide DOWN and fade (aperture top y: 24 → 210 → 691 → off; luma 46→35→21→5→4.5) = tilt-up out of the telescope.
- f294–295: blurred eyepiece rim (dark disc with a cream-lit edge) moves down across the frame and reveals the sky.
- f296: clean sky with crescent moon (moon → moon match).
- ~2 px chromatic fringe on the aperture edge.
- Recipe: `for i,img in enumerate(circleImgs): r = lerp(830,632,easeOut(i/11)); draw img masked by circle(962,540,r); draw ring overlay`. Then hold the moon 6 fr, then translateY(+0, +190, +650, +1000 px) with brightness ×(1, .7, .4, .1). Then a 2-fr blurred rim wipe → sky.

### H. White flash
57.917 (f310): 1 frame of pure white #fcfcfd (luma 253) covers everything, including the caption. f311 = incoming shot inverted (near-white) → f312 incoming normal. In effect a 2-frame white-to-negative flash on the cut, where a new caption phrase starts ("And").

### I. Vertical smear glitch (luminance streaks)
Office shot f315–319 (58.125–58.292, 5 fr) and inside the card f326–328 (58.583–58.667).
- Ramp: frame diffs 11 → 26 → 33 → 39 → 30 → 3.
- Bright windows smear vertically into streaks up to ~300 px long, with random column blocks and slight horizontal offsets. Dark areas stay dark. Then the frame snaps back sharp.
- Recipe: per column block (w 8–40 px), `streak = max-filter/vertical blur of pixels with luma>0.5, length L∈[60,300]*envelope(t)`, with envelope 0.3, 0.7, 1, 0.8, 0.3.

### J. Shrink-to-card with corner markers
58.375–58.667, then content swap inside the card at 58.708.
- The full-frame shot scales down into a centered card with 4 light-grey square corner markers (27x27 px, ~#c8c8c8, placed just outside the image corners).
- Top-left marker positions per frame: (~0,0 offscreen) → (422,164) → (456,184) → (478,198) → (491,207) → (499,210). Exponential ease-out, step ratio ≈0.6. Converges near scale 0.47 (card ~920x650, centered ~958,540).
- Bg around the card: near-black navy #06070c with a faint lighter plate.
- Glitch I runs inside the card. Hard cut inside the card to a square chip image: markers at TL(571,147) TR(1343,147) BL(564,932) BR(1356,944) = 790x790 with a slight keystone (bottom ~13 px wider). Held 5 fr.
- Recipe: `s(f) = 0.47 + 0.53*0.6^f; draw clip scaled s centered; draw 4 squares at the corners ±14 px`.

### K. Swirl blur transition
58.917–58.958: 2 full-frame frames of abstract swirling fluid/ink with rotational blur (green-teal-cream, then red-pink-teal) between the card and the sun shot. A caption word lands on the 2nd frame.

### L. In-shot step punch-ins
51.458 (mannequin +13 %, 0 frames) and 53.625 (interview wide → tight, ~1.9x, softer). These are hard scale jumps that keep the same subject.

## 3. Caption system
- Font: neo-grotesk / Inter or SF Pro Display Medium (500). Tight tracking (~−2 to −3 %). Pure white #ffffff. No stroke. No visible shadow (bg luma unchanged right next to the glyphs). Antialiased only.
- Size: ascender top y≈517–520, baseline y≈566–569, descenders to ≈583. Ascender-to-baseline ≈49 px = 4.5 % of frame height (cap height ≈46 px ≈4.3 %).
- Position: baseline at ~52.6 % H (slightly below center). The line is horizontally centered on the WHOLE PHRASE's final width. Words then appear in place, so the left edge stays fixed while words are added. Examples: "they get"/"they get there" both start at x≈763; "the"/"the technology stops" start at x≈664 (final span 664–1250, center 957). "in"/"in tech and finance" start at x≈700 (final 700–1221, center 960).
- The whole line wobbles ±3–5 px (slow drift, e.g. 768→758 over 8 fr).
- Accumulation: phrases of 1–4 words. Max seen: 4 ("And one of them", "being the advantage", "they'll ever build", "in tech and finance"). The line resets on the next phrase (the old phrase is cleared and the new first word appears alone).
- Per-word animation: none. Hard pop in 1 frame (max pixel 5→255 between consecutive frames).
- Word onsets (s): 45.250 there | 45.583 the(reset) | 45.708 technology | 46.542 stops | 46.958 being(reset) | 47.167 the | 47.292 advantage (=cut) | 48.000 Two(reset, =cut) | 48.250 companies | 48.792 spending (=cut) | 49.292 hundreds(reset) | 49.833 of | 50.042 billions | 50.500 of(reset) | 50.667 dollars | 51.083 to(reset) | 51.333 build | 51.750 TITLE (=cut) | 52.583 And(reset, =cut) | 52.792 one | 52.958 of | 53.000 them | 53.292 already(reset) | 53.667 knows (cut+1) | 54.042 that | 54.167 the(reset, =tile start) | 54.333 most | 54.667 valuable | 55.125 thing (cut+1) | 55.375 they'll(reset, cut−1) | 55.625 ever | 55.917 build | 56.292 isn't(reset, cut−1) | 56.542 the | 56.667 model | 57.083 It's(reset) | 57.208 the | 57.417 story | 58.000 And(reset, =cut after flash) | 58.083 most | 58.333 companies | 58.833 in(reset) | 58.958 tech | 59.250 and | 59.417 finance (cut+1).
- Cut relation: about half of the phrase resets and ~40 % of all word onsets land on a cut or within ±1 frame of one. Cuts also fall mid-phrase without a new word (e.g. 46.417, 49.667, 52.208).
- Caption sits above everything: not inverted by A, drawn over the tiles (B). Only the white flash (H) hides it.

LARGE TYPE — "intelligence" title (51.750–52.542):
- Same family, Bold/Semibold (~700), tracking ≈ −4 %, white #ffffff, no shadow.
- Bbox x 570–1361 (791 px = 41.3 % W), centered x≈966. Ascender top y=500, x-height top ≈535, baseline ≈632, descender ≈666.
- Ascender height 132 px = 12.2 % H; x-height ≈97 px = 9.0 % H (≈2.7x the caption).
- Baseline at 58.6 % H, 65 px lower than the caption baseline, over the nose/mouth zone of the face below the glowing eyes.
- Static: snaps on at the cut, persists across the next cut, disappears at the next cut. It replaces the small caption during that time.

## 4. Graphic / motion-design elements
- Tile grid 8x4, #bbb9b3, 1–2 px seams (see B).
- Split-screen divider: 3–5 px pale line at x≈958 (see C).
- Horizontal light band: gaussian, y≈400, FWHM 260 px, #a3a39c screen (see F).
- Telescope eyepiece ring mask with a shrinking circular aperture, Ø1660→1265 px (see G).
- PiP card with 4 corner square markers (27 px, light grey), ease-out shrink to ~0.47 scale, slight keystone on the second content (see J).
- Pillarbox 4:3 insets: x 252–1664 (1412x1078) with pure-black bars #010002, used for 2 consecutive shots (54.417–55.375).
- Duotone treatments: teal/cream (most shots), cyan↔yellow flicker on bills (E), full negative (A), green monochrome on the bar-chart CG (#012936 → #2a8977).
- Green bar chart: ~22 glowing vertical bars with fine vertical ribs, heights ~35–90 % of H, filling the width behind the subject. Static (no grow animation). Two angles, 7 + 8 fr.
- Tiny HUD label beside the sun (59.0–59.33): 3 short lines of small yellow-white text, ~8 px glyphs.
- Global layers: vignette (center 185 → mid-right edge 150 → bottom-right corner 115 on a flat tile = −19 % edges, −37 % corners, flat out to r≈0.55); fine film grain on all shots; mild 1–3 px edge chromatic fringing; highlight bloom on bright sources.

## 5. Rhythm
Shot lengths in frames (in order; the 2-fr flash and swirl count as shots; the 12 eyepiece inserts count as one block of 12):
24*, 10, 17, 21, 19, 21, 32, 18, 11, 9, 25, 19, 16, 8, 22, 12 (12x1), 10, 16, 2, 17, 5, 2, 9, 7, 8* (*segment edges)
- Median 16 fr (0.67 s). Shortest real shot 5 fr (chip card), 1-fr inserts in the eyepiece montage, 2-fr flash and swirl. Longest 32 fr (bills, 1.33 s), then 25 (wide interview).
- Pattern: 15–25 fr holds broken by a burst device every ~1.5–3 s: invert (45.96, 47.08), tiles (47.79, 54.17), split (48.0), title (51.75), eyepiece burst (56.33), white flash (57.92), glitch/card (58.1–58.7), swirl (58.92).
- Pace breathes on 49.67–50.96 (bills, though the 12 fps step and flicker keep it busy) and 52.58–53.58 (wide interview, the calmest shot).
- Densest stretch: 56.33–59.42 (3 s, 14 cuts/inserts + flash + glitch + card + swirl).

## 6. Top rules
1. Hard cuts only, with no dissolves. Shots are 8–25 frames (median 16 @24 fps). Every 1.5–3 s, add a "device": invert, tile grid, white flash, glitch, card shrink or swirl.
2. Invert flash = a pure RGB negative of the graded frame on 1 frame before the cut + 1–4 frames after it. Never invert the caption.
3. Tile grid = exactly 8x4 tiles of 239.5x269.5 px, #bbb9b3, 1–2 px dark seams, random order. In: 4 frames to ~85 % (never 100 %), hold 1–2 frames. Cut under the tiles, then the rest drop to ~55 % opacity and vanish at random over 4–5 frames. Vignette goes on top of the tiles.
4. Caption: white Inter/SF Medium, ascender-to-baseline 4.5 % of H, baseline at 52.6 % H, tight tracking, no shadow. Center it on the FULL phrase and pop words in place (0 fades). 1–4 words per phrase, then reset. Wobble ±4 px.
5. Land phrase resets on cuts or device starts (±1 frame). It's fine for a cut to happen mid-phrase.
6. Big title moment: one word, Bold, x-height 9 % H (2.7x the caption), baseline 58.6 % H, centered over a face below the eyes. It snaps on at a cut, survives the next cut, and replaces the caption for ~20 frames.
7. Grade everything into teal shadows/mids (#001527–#156583) with warm cream/orange highlights (#aa8e58–#9b8657), blacks near #020308. Allow per-shot exceptions only for monochrome device shots: green CG #2a8977, orange robot #ac390b, natural-color blur.
8. Money/stock footage: step-print to 12 fps (hold each image 2 frames) and flicker the duotone highlight (yellow share 0–30 %) every step.
9. Circle match-cut: a fixed eyepiece ring with 1-frame swaps of circular images, aperture shrinking Ø1660→1265 px (ease-out) over 12 frames. Land on the moon, hold 6, tilt out downward over 4 frames to black, then do a 2-frame blurred rim wipe into a sky with a moon.
10. Card device: ease-out shrink to ~0.47 scale (step ratio 0.6/frame) with four 27 px light-grey corner squares. Run a vertical luminance-smear glitch (streaks ≤300 px, 3–5 frames) before and inside the card. Swap the content inside the card, then exit with a 2-frame swirl.
11. Split screen: two portraits, each half-width, with a 4 px pale divider at center that drifts ±5 px. Reveal it from under the tile grid.
12. Global finish: vignette −19 % at the edges / −37 % at the corners (flat to r 0.55), fine grain, highlight bloom, 1–3 px edge chromatic fringe. Pillarbox occasional shots to 4:3 (1412 px wide) on pure black.
