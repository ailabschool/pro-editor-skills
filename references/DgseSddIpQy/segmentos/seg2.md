# Segment 2 — 15.0 s to 30.0 s (frames n = 0..359, t = 15 + n/24)

Method: full 24 fps extraction (360 frames), per-frame mean/diff for cuts, ORB + RANSAC similarity transforms between frames for scale/rotation/translation (values are full-res px), pixel sampling at 1916x1078 for hex, caption and box measurements. Working files are in /home/claude/work/zoom/seg2/ (t_*.jpg = 8-frame 24 fps strips, g/ = grid frames, cap*/wm*.png = caption and wordmark measurements).

## 1. Shot table

All times are the first frame. "f" is the frame count at 24 fps. Scale values are the measured per-frame factor; cum is the product across the shot.

| # | start | end | f | footage type | source kind | camera move (measured) | grade (hex: shadow / mid / high) | texture layers | caption words visible | transition IN |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | (14.x) 15.000 | 15.375 | 9 (tail) | lecture hall, wall of whiteboards, small figure | stock video | static (cum 0.994), no added move | #010105 / #8a948a / #afb4ac, cool grey-green | vignette, exposure flicker (mean Y 95→112→108 over 8 f) | "was never" → "was never going" (15.333) | from seg1 |
| 2 | 15.375 | 16.125 | 18 | handwritten manuscript page, macro, shallow DOF (edges soft) | still image or slow stock | static (cum 1.000, drift <5 px) | #5a584d / #797366 / #8a8476, sepia-cream | heavy vignette, flicker Y 107→128→117→127 (about ±9 %), soft focus falloff | "was never going" carries 3 f, then reset "to" 15.500, "to be" 15.583, "to be enough" 15.750 | hard cut |
| 3 | 16.125 | 16.875 | 18 | speaker at an exchange podium, big wordmark cropped at top of frame | stock video | static (cum 0.994) | #0e1b26 / #3d7e97 / #bdbcba; frame mean #477384 (teal-cyan) | visible luma grain (std about 1.1 at 8-bit after compression), strong vignette (corner Y 57 vs centre 123, i.e. 47 %), red/cyan fringe on white podium edge | reset "When" 16.167 (on the invert frame), "When [AI company A]" 16.333, "When [AI company A] went" 16.833 | FLASH-INVERT: 1 f white #fdfdfd (16.125) + 1 f inverted next shot (16.167, mean #b48577) |
| 4 | 16.875 | 17.458 | 14 | group standing behind the podium | stock video | static (cum 1.001) | #010004 / #1f4f62 / #bebbbd; mean #354f5a | grain, vignette, red fringe | "When [AI company A] went public" (17.000, 4 words max) | PAINT-BURST across the cut: overlay starts 1 f before the cut (16.833) and lasts to 16.958 (3 f) |
| 5 | 17.458 | 17.958 | 12 | WORDMARK CARD: dark navy logotype on warm cream | generated graphic / text card | logo push 1.108, 1.048, 1.033, 1.027 (ease-out), SNAP to 0.656 at 17.708, creep 1.005/f, slash grows 1.31 on the last frame | bg #b3afa5 centre, #a29f94 mean, corners #817f77 (vignette to about 74 %); ink #0a141b to #141e25 | RGB split on the ink: cyan/blue fringe about 8 px on the left edges (#5fafc1→#387aa9→#105281), oval vignette, slight blur | "they" 17.458, "they didn't" 17.583, "they didn't drop" 17.833. The caption sits HIGH (baseline about y 440) to clear the logo | hard cut; letters scramble in |
| 6 | 17.958 | 19.000 | 25 | talking head CU, interview, warm wood background | stock video | handheld micro only (rot ±2.6°, cum 1.033). No added push | #0b1624 / #845f44 / #a8a7a0, orange-teal | shallow DOF bokeh, mild vignette | "they didn't drop" (high position, carried 2 f), reset "a" 18.083 (centre), "a product" 18.167, "a product demo" 18.667 | SLASH-MASK REVEAL, 2 f (17.958, 18.000), full at 18.042 |
| 7 | 19.000 | 19.750 | 18 | screen capture of a video-player web page (player + sidebar of thumbnails) floating in black; inside: dark interview | screen capture placed on a 3D card + virtual camera | push-in ease-out: 1.089, 1.063, 1.043, 1.021, 1.020, 1.015, 1.008, 1.006, 1.0015, then creep 1.001→1.009 (cum 1.327). Player width 954 px (19.06) → 1165 px (19.5) | bg #000106 to #020308; player mid #2b2321 | tilt-shift DOF (sidebar and far edges blurred), oval vignette to black | reset "they" 19.000 (invert frame), "they dropped" 19.167, "they dropped fourteen" 19.583 | INVERT 1 f (19.000: inverted next shot, mean #f1eef2, caption shows dark) |
| 8 | 19.750 | 20.333 | 14 | scanned research paper page (serif text, section heading), inside the player | screen capture (inner cut) | ACCELERATING push: 1.012, 1.013, 1.018, 1.023, 1.028, 1.084, 1.066, 1.080, 1.074, 1.057, 1.042, 1.031, 1.024 (ease-in-out, peak about 8 %/f at 20.0; cum 1.706), drifting up-left | page teal #2a5a61 / #587b7e on black | DOF: the text plane focus falls off to the edges; motion blur at peak speed | "they dropped fourteen", "...minutes" 20.167 | inner hard cut (the player frame stays) |
| 9 | 20.333 | 21.000 | 16 | second paper page ("Details of learning"), closer | screen capture | push ease-out 1.015→1.000 (cum 1.077) | same teal page | DOF, bloom on page white | "minutes" line carried 2 f, reset "of" 20.417, "of film" 20.667 | inner cut, 1-frame overexposed blur at 20.333 (Y jumps 57→87) |
| 10 | 21.000 | 21.500 | 12 | scatter-plot chart (axes, dense dots) inside the player | screen capture | ACCELERATING pull-out 0.998, 0.997, 0.997, 0.996, 0.994, 0.992, 0.989, 0.983, 0.977, 0.968, 0.947 (cum 0.848), drift +down-right | teal page, dark-blue dots | DOF, increasing motion blur | "of film shot" 21.000 (the word lands on the cut) | inner cut |
| 11 | 21.500 | 21.667 | 4 | same player, swinging | virtual camera WHIP | 3D yaw swing with heavy directional blur, Y drops 56→28 | — | directional blur about 60–100 px | "of film shot" | continuous move |
| 12 | 21.667 | 22.583 | 22 | paper title page in the player, card yawed about 15–20° (the right side recedes), plus a CAMERA ICON with 2 frustum lines and the label "16mm" at the right; inner cut at 22.417 to a name title page | screen capture + generated line graphic in 3D | pull-out ease-out 0.978, 0.985, 0.986, 0.990, 0.993, 0.996, 0.996, 0.994, 0.997, 0.999 (cum 0.89); hold 2 f; then ACCELERATING push-in 1.002, 1.007, 1.010, 1.015, 1.024, 1.034, 1.043, 1.066, 1.091, 1.116 (cum about 1.45) into the cut | #000005 / #020207 / #6e8788 | DOF, vignette, motion blur on the last 3 f | "of film shot" holds to 22.458; reset "in" about 22.46 (1 f before the black) | whip continues |
| 13 | 22.583 | 22.625 | 1 | pure black #09060a | — | — | — | — | "in" | CUT TO BLACK 1 f |
| 14 | 22.625 | 23.667 | 25 | talking head 3/4 profile, warm tungsten bg, in a 4:3 window | stock video in a masked window | the window slides from top-left into place, ease-out: x0 = 170, 240, 277, 299, 312, 324, 335, 344, 350, 354, 352; y0 = 0, 1, 30, 48, 62, 65, 73, 75, 73, 73, 79, 80 (px). Content static | bg #09060a; image #090609 / #0b0b09 / #b79b8d, orange-red | 4x3 hairline grid over the image | "in" → "in 4:3" 22.750; reset "that" 23.500 | GRID TILE REVEAL (10 f), see §2 |
| 15 | 23.667 | 24.167 | 12 | woman, medium shot at a desk, window behind, 4:3 pillarbox full height | stock video | SLIDE-IN from the right: tx −46, −33, −26, −21, −12, −12, −17, −2 px/f (total about −170 px, ease-out); first frame ghosted/blurred | #000005 / #1d1f21 / #b9b4b2 | 4:3 pillar x 232–1687 (1455 px wide), soft feathered black edges, vignette | "that makes" 23.667 (lands on the cut), "that makes you" 23.917 | hard cut + slide |
| 16 | 24.167 | 24.708 | 13 | same woman, CU, 4:3 | stock video | static | #000005 / #1e1b1a / #927e69 | pillarbox, vignette | reset "walk" 24.000 (on shot 15), "walk away" 24.250, "walk away thinking" 24.500 | hard cut |
| 17 | 24.708 | 25.125 | 10 | macro abstract: blue fabric/skin, defocused, 4:3 | stock video | static | #000005 / #040a1b / #6c6e6d, deep blue | pillarbox, heavy defocus | "walk away thinking"; reset "they're" 25.000 | hard cut |
| 18 | 25.125 | 25.667 | 13 | extreme CU of eyes, 4:3 | stock video | slow push 1.002–1.008/f (cum 1.027), rot +0.2°/f | #000006 / #24191b / #767173 | pillarbox, vignette | "they're the" 25.167, "they're the only" 25.417 | hard cut |
| 19 | 25.667 | 26.042 | 9 | interviewee wide in an armchair, 4:3, with an in-footage lower third (gold italic serif name + tiny caps title, bottom-left) | stock video | static | #000006 / #182025 / #aaacab | pillarbox | "they're the only" 1 f, reset "adults" 25.750 | hard cut |
| 20 | 26.042 | 26.333 | 7 | same person, profile CU, 4:3 | stock video | slow pull 0.993/f (cum 0.976) | #000005 / #24232a / #bfb7b4 | pillarbox | "adults in" 26.167, "adults in the" 26.250 | hard cut |
| 21 | 26.333 | 26.708 | 9 | back to the wide (shot 19 framing, no lower third) | stock video | static | mean #343838 | pillarbox | "adults in the room" 26.417 | hard cut |
| 22 | 26.708 | 26.917 | 5 | chess pawns on a yellow/blue board, low angle, full 16:9 again | stock or CG video | static (cum 1.019) | #020308 / #3d5059 / #a6926d; yellow board about #c9b24a | HUD overlay (dashed arcs, coordinates), bloom, RGB fringe, thin cyan horizontal line | "adults in the room" 1 f, reset "And" 26.750 | hard cut (back to 16:9) |
| 23 | 26.917 | 27.625 | 17 | chess pieces, macro, very shallow DOF, blue-teal bokeh with yellow highlights | stock or CG video | static (cum 0.993) | #01040b / #032138 / #7e826e, mean #112f3e | HUD dashed arrows + "x: ### y: ###" labels, bloom | "And none" 27.000, "And none of" 27.167, "And none of that" 27.250 | hard cut |
| 24 | 27.625 | 28.292 | 16 | dark silhouette of a chess king, near-black teal | stock or CG video | slow push about 1.0015/f (cum 1.021) | #010309 / #01040b / #053b55, mean #010b14 | crushed blacks, vignette | reset "is" 27.667, "is an" 27.750, "is an accident" 27.917 | hard cut |
| 25 | 28.292 | 29.375 | 26 | keynote stage: presenter walking, crowd foreground, name on screen | stock video | static (cum 0.997) | #01040a / #0d1c28 / #b5ada6, mean #2c3439 | the on-screen name has a strong RGB split and glow (blue/purple), grain | reset "While" 28.333, "While [AI company B]" 28.583, "While [AI company B] spent" 29.250 | FLASH-INVERT: 1 f #fdfdfd (28.292) + 1 f invert (28.333, #cfc4c2) |
| 26 | 29.375 | 30.0+ | 15+ | presenter on a black stage, medium shot, headset mic | stock video | static (cum 0.989) | #05070e / #050b11 / #90736b, teal sweater | dark vignette, small lens flare dot bottom-left | reset "the" 29.500, "the last" 29.583, "the last two" 29.917 | hard cut |

## 2. Transition catalogue

### T1 FLASH-INVERT (white frame + negative frame)
At 16.125 (frames 27–28) and 28.292 (frames 319–320). Variant without the white frame at 19.000 (frame 96).
- f1: pure white #fdfdfd over the whole frame, caption included (the caption is invisible).
- f2: the INCOMING shot, colour-inverted (RGB → 255−RGB), caption included (white text becomes black). Mean colour #b48577 or #cfc4c2, because a teal grade inverts to salmon.
- f3: the incoming shot, normal.
- Variant (19.000): f1 is already the inverted incoming dark shot (mean #f1eef2, reads as near-white), then normal.
- The caption resets to the first word of a new line on the invert frame: every flash-invert starts a new sentence ("When", "they", "While").
```
cut at frame c: out[c] = white; out[c+1] = 255 - comp(incoming[c+1] incl. caption); out[c+2..] = incoming
variant: out[c] = 255 - comp(incoming[c]); out[c+1..] = incoming
```

### T2 PAINT/INK BURST across a cut
At 16.833–16.958 (frames 44–46).
- f1 (last frame of the outgoing shot): an organic paint/ink cloud (pink-magenta #c86a8a and cream particles) enters from the left and right edges. It is screen/lighten blended and tints the subject red. Mean luma +14.
- f2: hard cut to the incoming shot, with the burst still over the left third and lower-right corner.
- f3: the burst is thinner (left edge only).
- f4: clear (diff 15.8 at 16.958).
- Recipe: a stock "ink/paint transition" plate, alpha or screen blend at 60–80 % opacity, 3–4 f long, centred on the cut (1 f before, 2–3 f after).

### T3 WORDMARK BUILD (scramble + RGB split + push + snap)
At 17.458–17.917 (frames 59–70).
- f1 (17.458): only the first glyphs exist, small and left of centre (first letter + slash), with heavy horizontal motion ghosting (2–3 copies about 15 px apart).
- f2 (17.500): "letter + random glyph + slash": wrong/random glyphs in the middle positions.
- f3 (17.542): "5 glyphs (one random) + slash": more glyphs resolved, one still random.
- f4 (17.583): full word, big (about 72 % of frame width), ghosting fading.
- f5–f6: scale-push 1.108 → 1.048 → 1.033 → 1.027 per frame (ease-out).
- f7 (17.708): SNAP DOWN to 0.656x. Final size: cap height 94 px (8.7 % H), width 905 px (47 % W), centred x 504–1409, y 482–576. Then a slow creep of 1.003–1.009/f.
- f9 (17.833): the backslash glyph fills into a solid skewed parallelogram (a wider block).
- f10 (17.917): the parallelogram stretches horizontally (scale jump 1.31) and becomes the mask of T4.
- Fixed throughout: an RGB split on the dark ink, cyan/blue fringe on the left edges about 6–8 px. Cream bg #b3afa5 with an oval vignette (edge Y 135, centre 173).
- Recipe: per-letter random-glyph decode over 3 f (letters lock left→right); copies of the text layer at x offsets of −30, −15, 0 px and alpha 0.3, 0.5, 1 for the first 3 f; scale keyframes as above; chromatic offset R +3 px, B −3 px.

### T4 SHAPE-MASK REVEAL (glyph becomes a window)
At 17.958–18.042 (frames 71–73).
- f1: the next shot shows through a horizontal skewed band. The band is about 25–69 % of frame height (y about 270–745), its top edge is slanted, its bottom edge is a soft concave curve, and it spans about 75 % of the width. The cream card is still around it.
- f2: the band covers about 90 %. The remaining cream is a soft, blurred curved sliver at the top-centre and the bottom edge.
- f3: full frame.
- The mask edges are feathered about 20–40 px and motion-blurred.
- Recipe: animate a parallelogram (skew about 15°) from the slash's bbox, scaling it on y by ×4 then ×10 with ease-in over 2 frames. Use it as the alpha of the incoming clip and add a 30 px feather.

### T5 VIRTUAL-SCREEN CAMERA (screen capture on a 3D card)
Runs 19.042–22.583. The page is placed on a plane in black space. Inner content changes by hard cuts at 19.750, 20.333, 21.000, 21.667 and 22.417, while the camera keeps moving:
- push ease-out 1.089→1.0015/f (9 f);
- accelerating push peaking at 1.084/f;
- push ease-out 1.015→1.000;
- accelerating pull 0.998→0.947/f;
- 4 f whip with 3D yaw and directional blur;
- the card yawed about 15–20°, pull-out ease-out 0.978→1.0, hold 2 f, accelerating push 1.002→1.116/f into a 1-frame black.

Always on:
- DOF falloff: the focus plane is on the page and the sidebar thumbnails are blurred by a Gaussian of about 4–8 px.
- Black bg #000106 with an oval vignette.
- The page is graded teal (paper white becomes #587b7e to #6e8788, ink dark teal).

```
plane = quad(page_img); cam.z(t) from scale curve; cam.yaw: 0 until 21.5, swing −20° over 4f with motion blur, then −15°
render with DOF: blur = k*|depth - focus|; composite on #000106; vignette
```

### T6 CAMERA-FRUSTUM HUD
21.667–22.540. Two straight lines (1–2 px, white, about 70 % opacity) run from the top-right and bottom-right corners of the tilted page to an apex at about x 1700 of 1916, y 540. At the apex sits a small line-art film-camera icon (about 60x45 px, light grey). The text label "16mm" (tiny sans, about 10 px) sits just left of the apex. It moves with the 3D card, so it is attached to the same scene.

### T7 CUT TO BLACK
At 22.583, 1 frame, #09060a (the brand near-black, slightly purple). There are no other dips in this segment. All other cuts are hard cuts, flash-inverts or reveals. The caption stays on the black frame.

### T8 GRID TILE REVEAL into a 4:3 window
22.625–23.040 (frames 184–194), then held.
- The final window is 1212x909 px (exactly 4:3), x 352–1564, y 80–990 (84 % of H), centred horizontally, on #09060a.
- Grid: 4 cols x 3 rows of SQUARE tiles, 303x303 px.
- Hairlines 1 px plus anti-aliasing, white at about 45 % opacity (they lift the image to about #c4ada0 over orange), drawn on the inner tile boundaries and the outer border.
- Tile order: reading order (row 1 left→right, then row 2, then row 3), about 1 tile per frame, sometimes 2:

| frame | tiles shown (rows 1/2/3) |
|---|---|
| 22.625 | #... / .... / .... |
| 22.667 | ##.. |
| 22.708 | ###. |
| 22.750 | #### |
| 22.792 | #### / #... |
| 22.833 | #### / ##.. |
| 22.875 | #### / ###. |
| 22.917 | #### / #### |
| 22.958 | row 3: #... |
| 23.000 | row 3: ###. |
| 23.042 | all 12 |

- Tiles pop at full opacity, with no fade.
- At the same time, the WHOLE WINDOW slides with ease-out from offset (−182, −80) px to rest over 10 f. Measured x0: 170, 240, 277, 299, 312, 324, 335, 344, 350, 354, 352. Each frame covers about 30 % of the remaining distance.
- The grid lines stay for the whole hold (to 23.667).
- Caption: "in" → "in 4:3" lands at tile 4 (22.750). The format change matches what the words say.
```
for k in 0..11: show tile k at frame start + round(k*0.85)
win_offset(f) = (-182,-80) * 0.7^f
draw image cropped to the window, mask = union(shown tiles); stroke grid rgba(255,255,255,.45) 1px
```

### T9 4:3 PILLARBOX MODE + SLIDE-IN
23.667–26.708. All shots are full-height 4:3 (1455x1078, x 232–1687), with feathered dark edges (vignette into black #000106).
- The first shot enters with a horizontal slide from the right: about 170 px total, ease-out over 8 f (−46, −33, −26, −21, −12, −12, −17, −2 px/f). Frame 1 is ghosted (a 2-frame blend or motion blur).
- Later cuts inside 4:3 are hard cuts.
- 16:9 returns on a hard cut to the chess shot (26.708).

### T10 HUD DATA OVERLAY (on chess shots)
26.708–27.625.
- Dashed curved arcs: white, about 60 % opacity, 1.5 px, dash 6/5, with small chevron arrowheads.
- Coordinate labels "x: 440  y: 323" in small monospace (about 11 px, light grey), each with a tiny square marker (about 8 px outline).
- Thin horizontal cyan lines across the frame at about y 660 (scanner-like).
- The arcs change or redraw every 2–4 f, the coordinates change with them, and the labels sit at the arc endpoints.

### T11 1-frame overexposure pop
At 20.333 (doc2 start): Y jumps +30 on the first frame and then settles over 3 f (87→78→77→70). Recipe: exposure +0.5 stop on frame 1 of an inner cut, decaying over 3 f.

## 3. Caption system
- Font: neo-grotesque/geometric sans similar to Inter or SF Pro Display, Medium (about 500), tight tracking (about −2 %), lowercase as spoken (proper nouns capitalised). Colour pure #ffffff. No visible shadow, glow or box, even on the cream card (low contrast is accepted).
- Size, measured on "is an accident" at 27.95:
  - ascender top y 517, x-height top 530, baseline 567;
  - x-height 37 px (3.4 % H), ascender 50 px (4.6 % H);
  - font size about 68 px (about 6.3 % H at 1078).
- Position:
  - Horizontally centred: the full line's centre is at x 959.5 (frame centre 958).
  - Vertically: the default x-height centre is at y about 549 (51 % H), baseline at y 567 (52.6 %).
  - Exception: while a large central graphic exists (the wordmark card, 17.458–18.04), the line moves UP to a baseline of about y 440 (41 %). It stays up for 2 f into the next shot and then resets to centre with the next line.
- Accumulation:
  - Words appear one by one, hard pop on one frame (no fade, blur or scale), synced to the voice.
  - The line is LEFT-ANCHORED at a start x precomputed so the FINISHED line is centred. Words never shift when new words arrive. Example: the left edge of "is an" stays at the same x when "accident" appears.
  - Lines: 1–4 words (max 4), one phrase per line ("When [AI company A] went public", "they dropped fourteen minutes", "And none of that", "is an accident"). On reset, the old line disappears and the first word of the new line appears in the same frame. There is no blank frame between lines, except a few frames when the voice pauses.
  - Word-to-word gap is 2–7 frames, typically 2–4 f (0.08–0.17 s).
- Relation to cuts:
  - Every flash-invert starts a new line (the reset word lands on the invert frame).
  - About half of the hard cuts land exactly on a new word: 21.000 "shot", 23.667 "makes", 25.125 "the", 16.167 "When", 28.333 "While".
  - Elsewhere the line reset lags the cut by 1–3 f (15.375 cut, "to" at 15.500; 20.333 cut, "of" at 20.417; 26.708 cut, "And" at 26.750), or leads it by 1 f ("in" at 22.46 before the black at 22.583).
  - So a line typically spans 1–3 shots.
- LARGE typography in this segment:
  - The wordmark logotype card (T3): wide geometric caps with a slash glyph, navy #0a141b on cream, cap height 8.7 % H, width 47 % W, centred slightly below centre (y 482–576), RGB split.
  - In-footage names on screens/backdrops ("[executive name]", the big exchange wordmark) get the same treatment as footage, plus a strong chromatic glow.
  - A documentary lower third in the footage at 25.667–26.04 (gold italic serif name about 22 px plus tiny tracked caps title, bottom-left of the 4:3 window) is part of the source.

## 4. Graphic / motion-design elements
- Wordmark card (T3, T4): cream #b3afa5 plate, oval vignette to #817f77 corners, navy ink with a cyan/blue left fringe of 6–8 px.
- Screen-capture 3D card (T5): web page of a video player (main video plus a right column of 4–5 thumbnails, progress text "0:00 / 14:40", title row below). Placed on a plane in black, about 50 % W at entry, pushed to over 150 %. DOF on the thumbnails, teal grade on the page.
- Camera frustum line graphic with a camera icon and a "16mm" label (T6).
- 4x3 square-tile grid with hairlines on a 4:3 window (T8). The window stays 4:3 through 26.708 (T9).
- HUD on chess (T10): dashed curved arrows, monospace coordinates, square markers, horizontal cyan scan line.
- Paint/ink burst plate (T2).
- Duotone-ish grade: cyan-teal shadows/mids everywhere except the warm talking heads (orange skin kept) and the sepia manuscript. Paper scans are pushed to teal (#2a5a61 mid).

## 5. Rhythm
Full shot lengths in frames, in order, with tails excluded and flash frames counted with the incoming shot:
18 (manuscript), 18 (podium, incl. 2 flash), 14 (group), 12 (wordmark), 25 (talking head), 18 (screen/interview, incl. invert), 14 (doc1), 16 (doc2), 12 (chart), 4 (whip), 18 (tilted paper + frustum), 4 (title page), 1 (black), 25 (grid 4:3), 12, 13, 10, 13, 9, 7, 9 (4:3 block), 5, 17, 16 (chess block), 26 (keynote). Tails: 9 (whiteboard), 15+ (presenter on black).
- Median 13 f (0.54 s). Shortest 1 f (black), then 4 f (whip and title). Longest 26 f (keynote) and 25 f (talking head, grid reveal).
- Breathing: holds of 25–26 f come right after a "graphic event" (wordmark → talking head 25 f; grid reveal 25 f; flash-invert → keynote 26 f). The 4:3 block is the fastest run (12, 13, 10, 13, 9, 7, 9: about 0.45 s average). Then the chess trio 5, 17, 16.
- Pattern: [graphic event, about 0.5 s] → [long hold on a person, about 1 s] → [3–7 quick cuts at 7–14 f]. Inner cuts inside a continuously moving virtual camera (19.04–22.58, 85 f) count as cuts visually but keep motion continuity.
- About 1 cut every 0.55 s. The rhythm is driven by phrase boundaries: a new line usually starts within ±3 f of a cut.

## 6. Top rules
1. Caption: white #fff Inter/SF Medium, about 68 px at 1080 (x-height 3.4 % H), centred at 51 % H, no shadow. Words pop hard one at a time. The line is pre-centred for its final length, so words never shift. Max 4 words per line. The new line replaces the old in the same frame.
2. Move the caption up to about 41 % H whenever a big central graphic (logo card) is on screen.
3. Every sentence start gets a FLASH-INVERT: 1 f #fdfdfd, then 1 f of the incoming shot inverted (caption inverted too), then normal. Use about every 6 s.
4. Logo cards: cream #b3afa5 with an oval vignette (corners about 74 % luminance), navy ink #0a141b, 6–8 px cyan/blue chromatic fringe. Build the wordmark with a 3 f glyph scramble plus horizontal ghosting. Push it 1.108 → 1.027/f, then snap to 0.656x and hold. Exit by turning a glyph into a skewed parallelogram mask that reveals the next shot in 2 f.
5. Never animate the video footage itself (cum scale 0.99–1.03). All camera motion goes on graphic/screen material.
6. Screen captures and paper scans go on a 3D plane in black (#000106) with DOF falloff and a teal grade. Use a virtual camera with fast ease-out push-ins (first frame +9 %, settling in about 9 f), accelerating pushes peaking at about 8 %/f, accelerating pull-outs to about −5 %/f, 4 f whips with yaw and motion blur, and a 15–20° yaw on later frames. Cut the inner content while the camera keeps moving.
7. Use a 1-frame pure black (#09060a) only before a format change.
8. Format change: a 4x3 grid of square tiles in a 4:3 window (84 % H). Tiles appear in reading order, about 1/frame, with 45 %-white 1 px hairlines. The window slides into place from (−182, −80) px with a 0.7^f ease. Then run 4:3 full-height pillarbox shots with feathered edges for about 3 s, the first entering with a 170 px right-to-left slide over 8 f.
9. Grade: teal-cyan mids (#3d7e97 / #1f4f62), crushed blue-black shadows (#000106 to #0e1b26). Skin keeps warm orange. Archival paper is sepia (#797366) unless placed in the screen card (then teal). Add a strong oval vignette (corners 45–75 % of centre luminance) on every shot and ±9 % exposure flicker on archival stills.
10. Add an organic paint/ink burst (3–4 f, screen blend, pink-cream) across some cuts. Add a HUD (dashed arcs, monospace "x: y:" labels, cyan scan line) on abstract/CG plates.
11. Shot lengths: median 13 f, fast runs at 7–13 f, one 25 f hold after each graphic event, a 4–5 f flash shot now and then. Land about half of the cuts exactly on a new caption word.
