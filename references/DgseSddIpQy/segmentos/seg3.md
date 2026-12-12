# Segment 3 — 30.0 s to 45.0 s (frames 720–1080 @ 24 fps)

Frame numbers are absolute frames (t = frame / 24). All measurements come from full-res 1916x1078 frames (zoom/seg3/F, index i = frame 718+i). Per-frame scale was measured with ORB features plus a RANSAC similarity fit, with the caption band masked out.

## 1. Shot table

| # | start s | end s | frames | footage type | source kind | camera move (measured) | grade (hex) | texture layers | caption words visible | transition IN |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 30.000 | 30.208 | 5 (continues from seg 2) | medium close-up of a keynote speaker on black | stock video | static | blacks #07080d, teal sweater #102e3b, skin #a2857d | none visible | "the last two" → "the last two years" ("years" at 30.167, f724) | (seg 2) |
| 2 | 30.208 | 31.583 | 33 | wide shot of a stage: tiny figure, big dark LED wall, audience silhouettes | stock video | static (scale 1.000 ±0.0005/f, jitter ≤3 px) | wall #07080d, audience #080409, truss #4a4444; teal-blue cast | light vignette | "the last two years" (to f732), then a new line with no cut: "chasing" f733 (30.542), "chasing everyone" f744 (31.000) | hard cut (f725) |
| — | 31.583 | 31.625 | 1 | WHITE FLASH #fdfdfd | generated | — | — | — | (caption hidden under the white) | — |
| 3 | 31.625 | 32.667 | 25 | 3D wall of image cards (paintings, portraits, AI-style images) | generated graphic (stills on a z-staggered card wall, fake 3D camera) | dolly-OUT: hero card width 826 px → about 180 px (scale 1→0.22), see T5 | bg near-black #0b0a0c to #121014; cards keep their own colors (no global grade) | depth of field (near cards blurred about 20–40 px), radial zoom/motion blur during the fast phase | "image" f759, "image generation" f765 (31.875) | white flash then hard cut |
| 4 | 32.667 | 33.333 | 16 | hand holding a phone showing a voice-assistant orb, over a table | stock video | push-in 1.000→1.045 (+0.28%/f, constant), content drifts left 3–6 px/f | warm: wall #866450, phone screen #a4a4a3, deep red prop #3e151f | slight chromatic fringe on the phone edge (blue/orange, about 2 px) | "voice" f784 (line starts on the cut) | hard cut |
| 5 | 33.333 | 33.917 | 14 | macro of a phone screen, steeply tilted: photo-feed grid scrolling, finger | stock video | scroll motion plus refocus (blur too strong to track); shallow DOF | teal/orange: tiles #728487, blacks #070406, warm surround #32342f | strong DOF blur at top and bottom | "anything" f800 (on the cut), "anything that" f809, "anything that would" f812 | hard cut |
| — | 33.917 | 34.000 | 2 | WHITE f814 (#fdfdfd), then NEGATIVE f815 (inverted INCOMING shot 6, lifted, mean 191; caption "go" shown BLACK) | generated | — | — | invert | "go" | — |
| 6 | 34.000 | 34.625 | 15 | second take of the tilted phone photo grid (different tiles) | stock video | scroll plus slight pull-out (0.973 over 14 f) | same teal/orange | DOF | "go" (from f815), "go viral" from about f818 (34.083) | white + negative flash |
| 7 | 34.625 | 36.042 | 34 | low-key: hand raising a hammer, then the worker's face, motion | stock video | in-clip swing; last 6 f are a fast pan/defocus (see T11) | near-monochrome charcoal #0e0f11 to #131315, mean RGB 14–17 | vignette (corners 49% of center), heavy defocus | "[AI company A]" f831/832 (on the cut), "[AI company A] was" f850 (35.417), "[AI company A] was quietly" f855 (35.625) | hard cut |
| 8 | 36.042 | 36.500 | 11 | wooden frame being built in a dark workshop | stock video | arrives defocused/motion-blurred (f864–867), sharp from f868; static after that | blacks #05090c, wood warm beige | defocus at the start | "[AI company A] was quietly" to f868, then a new line with no cut: "building" f869 (36.208) | defocus/whip blend (T11) |
| 9 | 36.500 | 37.333 | 20 | bicycle workshop, craftsman at a bench with a laptop | stock video | very slow push 1.000→1.013 (+0.06%/f) | teal-cyan: window #92a08f, blacks #000910, mids #0f2027 | none | "building" (carried over the cut), "building something" f879 (36.625), "building something else" f888 (37.000) | hard cut (the line continues across the cut) |
| — | 37.333 | 37.417 | 2 | WHITE f896, then NEGATIVE f897 = inverted OUTGOING shot 9 with the NEW word "Not" in black | generated | — | — | invert | "Not" | — |
| 10 | 37.417 | 39.417 | 48 | seated documentary interview, dark room, practical lamp | stock video | slow push of about +0.3%/f for the first 8 f, then handheld float (±1–2% scale, ±10–25 px) | deep navy/teal shadows #0a0e0f to #090e11, warm lamp orange-red | soft vignette (corners 78% of center) | "Not" f897, "Not the" f901, "Not the model" f904; new line with no cut: "The" f913, "The story" f918, "The story around" f931, "The story around it" f942 | white + negative flash |
| 11a | 39.417 | 41.625 | 53 | wall of UI screenshots/screens (product pages, model-name lists), TEAL DUOTONE, plus grayscale CUT-OUT HEADS of tech figures popping up from below | generated graphic (screen-capture tiles plus rotoscoped heads) | zoom-OUT, exponential ease-out: 1.0→0.652 over 52 f (table in T7); content drifts down-right 3–40 px/f, decaying | teal duotone: 2% #010206, 25% #032527, 50% #296b6a, 75% #4f968e, 98% #b1afa0; heads grayscale (mean saturation 11/255) #747b7a / #565759 | horizontal scanlines (period 5.0 px), local RGB split 3–4 px on glitch frames, slice/datamosh blocks | "And" f946 (on the cut), "And while" f948, "And while everyone's" f955, "…arguing" f967 (40.292); new line "about" f976 (40.667), "about whose" f983, "about whose model" f990 | hard cut |
| 11b | 41.625 | 42.208 | 14 | same head collage; BACKGROUND layer re-cut to other dark screens, heads persist and grow slightly | generated | heads layer push +0.5–1%/f (1.032 over 13 f) | as 11a, darker bg (mean 57,72,74) | scanlines, blue datamosh blocks on faces f1003–1008 | "is" f999 (lands ON the bg cut), "is smarter" f1003 (41.792) | background-only hard cut, foreground continues |
| — | 42.208 | 42.333 | 3 | NEGATIVE of 11b f1013 (teal → salmon red #d1c3c3), FLAT GREY #cbc7c8 f1014, BLACK #03070b with vignette f1015 | generated | — | — | invert | "every" appears on the grey frame f1014 (42.250) | — |
| 12 | 42.292 | 43.333 | 25 | STACKED WORDMARK TRIPTYCH: three horizontal bands. Top: chrome/teal retro product logo with orange star. Middle: black with a serif wordmark "[AI model name]". Bottom: dot-matrix "[AI brand name]" sign on a stone wall | generated graphic (logo stills, a text card, stock footage strip) | top band slides in from the left, expo-out (T6); middle wordmark blurs in; bottom band cut-in at f1032 | bg #03070b, cream serif #d5d0c5, logo chrome/teal plus orange | vignette, horizontal motion blur | "every" (low position, see §3), "every one" f1026, "every one of" f1029, "every one of them" f1031; new line "is" f1036 (43.167), "is heading" f1039 | negative + grey + black |
| 13 | 43.333 | 44.000 | 16 | INSET CARD: white horse running on black, teal-tinted, over a darker background of blurred horse silhouettes; tracking HUD overlay | stock video plus generated HUD | card jitters ±20–70 px per frame (shaky), slight push 1.14 total | card black #010005, horse #afbebe teal-white, bg sky #1d2731 to #0f191b | horizontal smear/scanline glitch on entry (2 f), HUD | "is heading" (carried over the cut), "is heading for" f1046 (43.583); new line "the" f1049 (43.708), "the same" f1054 | horizontal motion-blur exit of shot 12 (2 f), then hard cut |
| 14 | 44.000 | 44.792 | 19 | herd of galloping horses as flat POSTERIZED SILHOUETTES, 3-stop gradient map maroon → orange → cream | stock video plus gradient map | static (1.002) | top bg #550c27, horse body #bfa87f to #d8c49a, lower #935428 / #836840 | strong vignette (corners 45% of center), soft blur, pixelate + invert glitch f1070–1073 | "the same", "the same place" f1061 (44.208); "And" f1073 (44.708) | hard cut |
| 15 | 44.792 | 45.0+ | 6+ | robot hand and human hand reaching toward each other (creation-of-Adam pose) on black, rim light | stock/CG video | slight float | black #121015, cyan rim #041f2a to #2a2f39, amber/yellow edge light | glow on the rims | "And when" f1075 (the word lands ON the cut), new line "they" f1078, "they get" f1080 | hard cut |

## 2. Transition catalogue

**T1. Hard cut.** Frames 725, 784, 800, 831, 876, 946, 1040, 1056, 1075. No blending. A new caption LINE starts on the cut frame (or within ±1 f) at 759, 784, 800, 831/832, 946, 999. Some lines carry over a cut (36.5, 43.333, 44.792).

**T2. Single white flash.** At 31.583 (f758). f758 = pure white #fdfdfd (mean 253), full frame, caption hidden. f759 = incoming shot at full exposure (no fade-down). Recipe: `out[f_cut-1] = white`.

**T3. White + negative flash (2 frames).**
- 33.917: f814 white; f815 = INVERTED **incoming** frame, lifted (mean 191,187,195; looks like 1-x then about +15% exposure). The caption is part of the invert, so the new word "go" shows black.
- 37.333: f896 white; f897 = INVERTED **outgoing** frame (bike shop), mean 206,193,198, already carrying the next caption word "Not" in black.

Recipe:
```
frame[k]   = white
frame[k+1] = clamp((255 - composite(shot, caption)) * 0.85 + 40)   # shot = incoming or outgoing
then hard cut
```

**T4. Negative → grey → black (3 frames).** At 42.208: f1013 = inverted outgoing collage (teal turns salmon/red, black heads turn white); f1014 = flat warm grey #cbc7c8 with the new caption word "every"; f1015 = black #03070b with a faint elliptical vignette; f1016 onward: shot 12 builds from black. Recipe: `[invert(prev), solid(#cbc7c8), solid(#03070b)]`, caption drawn on top.

**T5. 3D card-wall pull-back (zoom-blur dolly-out).** 31.625–32.6 (f759–783).
- f759–760: the hero card fills about 43% of the width (826 px), defocused (gaussian about 12 px), and settles to sharp by f761.
- f761–764: nearly static (scale about 0.97). Out-of-focus near cards fly past the left edge with horizontal motion blur.
- f765–772: fast pull-back with radial zoom blur. Hero-card scale relative to f759: 765 0.83, 766 0.79, 767 0.72, 768 0.72, 769 0.49, 770 0.46, 771 0.40, 772 0.31.
- f773–777: settle to about 0.22. f778–783: slow drift.

Per-frame image difference peaks at f770 (40.5) and decays to 5 by f783. The curve is ease-in-out with most of the travel in 8 frames. Cards sit at 3+ depths (parallax: nearer cards move outward faster and stay blurred). Cards are axis-aligned, sharp-cornered, with no border or shadow, roughly 25 visible at the end and overlapping. Gaps show #0b0a0c.

Recipe:
```
cards[i] = {img, x, y, z ∈ [0.6, 3]}
cam_z(t) = lerp(z0, z1, easeInOutCubic(t))      # t over 24 f; most change between f6 and f14
draw each card at screen_scale = f / (z_i - cam_z)
radial blur strength ∝ d(scale)/dt (max about 40 px at the edges)
DOF blur ∝ |z_i - z_focus|
```

**T6. Horizontal slide-in, expo-out (wordmark band).** 42.333–42.917 (f1016–1030). Right edge of the top-band logo per frame: 57, 420, 653, 843, 981, 1097, 1193, 1271, 1335, 1384, 1420, 1448, 1464, 1472, 1475 (settled). Remaining distance shrinks by ×0.74–0.78 per frame: travel about 1420 px (74% of width) over 14 f, which is easeOutExpo/Quart. Strong horizontal motion blur while the speed is above about 100 px/f.

The middle "[AI model name]" serif appears at f1027 blurred and doubled (horizontal blur about 10 px) and is sharp by f1029. The bottom "[AI brand name]" band hard-appears at f1032.

Exit: f1038–1039 all bands get horizontal motion blur of about 40 px and drop 25 px vertically (smear), then a hard cut to shot 13.

**T7. Teal screen-wall zoom-out.** f946–998, measured cumulative scale:

| frames elapsed | 1 | 3 | 6 | 9 | 12 | 18 | 24 | 30 | 36 | 42 | 48 | 52 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| scale | 0.960 | 0.908 | 0.857 | 0.818 | 0.791 | 0.743 | 0.715 | 0.693 | 0.677 | 0.663 | 0.656 | 0.652 |

The per-frame factor goes from 0.960 to 0.9985, so it is expo-out. The zoom anchor is up-left of center (content drifts +x, +y). Fit: `s(t) = 0.64 + 0.36 * (1 - easeOutExpo(t / 60f))`, or `s *= 1 - 0.04 * 0.94^n` per frame.

**T8. Cut-out head pop-in.** Head 1 at f955–960 (39.79–40.0): it rises from below the frame, about 1/3 of the frame height per frame at first, with vertical motion blur and heavy defocus (about 15 px). On its first frame a horizontal slice glitch bar appears (a 20–30 px-tall strip offset sideways). It is sharp by f962 and keeps drifting up and growing slowly. Further heads: right side from f961 (enters from the bottom right, blurred, sharp by f967), left side from f967 (with a slice glitch block), more heads by f976 and f984. The final arrangement is a row of 5 heads overlapping, mid-frame to bottom, with the center head largest. Heads are grayscale with hard matte edges and a slight dark halo, set over the teal bg.

**T9. Glitch (RGB split, scanlines, datamosh blocks).** 41.00–41.17 (f984–988) and 41.79–42.04 (f1003–1009).
- Local horizontal channel offset of 3–4 px on head edges (global phase correlation is about 0 px, so it is NOT a full-frame shift).
- Small rectangular blocks (10–60 px) of displaced or blue-tinted pixels on the faces.
- Horizontal scanline texture throughout shot 11 (period 5 px, about 8% darkening).

Recipe: per glitch frame, pick 3–8 random rects in the subject area, shift them ±(5–30) px in x, tint some blue, and offset the R channel +3 px and the B channel -3 px inside a mask.

**T10. Pixelate / invert stutter.** 44.583–44.708 (f1070–1073), 4 frames:
1. f1070: mosaic with **128 px** square blocks (15 columns × 8.4 rows; edge spacing measured 129, 258, 387 px).
2. f1071: full NEGATIVE plus blur (maroon bg becomes mint #75bca6, horse becomes navy #0a1b4c).
3. f1072: 50/50 mix of negative and positive plus blur (bg mauve #8e405d, horses olive #7a683d).
4. f1073: mosaic with **16 px** blocks.

f1074 is clean, f1075 is the cut. The caption is NOT affected (it is drawn on top), and the caption changes to "And" on f1073.

**T11. Defocus / whip blend (hammer → wooden frame).** 35.79–36.17 (f859–868): the camera pans right and racks out of focus, a near-black defocused gap at f864–865, then the next subject (wooden frame) appears defocused at f866 and racks into focus by f868. Image difference is 6–19 per frame (no hard jump). Recipe: crossfade over 4 f with gaussian blur ramping 0→25→0 px and a horizontal offset of about 80 px per frame.

**T12. Inset-card entry smear.** f1040–1041: the horse card shows a horizontal row-displacement smear (stretched columns, scanline tearing), clean from f1042.

## 3. Caption system

- **Font:** neo-grotesk sans (Inter / SF Pro Display look), Medium–SemiBold, tight negative tracking (about -2% to -3%), lowercase as spoken (capitalized only where the sentence starts: "The", "Not", "And", "[AI company A]").
- **Size:** cap height 51 px = **4.7% of frame height**; x-height 37 px (3.4%); descender bottom about 14 px below the baseline.
- **Color:** pure white #ffffff. No visible shadow, glow or box (checked over a cream bg: no dark fringe).
- **Position:** one line, cap top y = 518, baseline y = 568 (x-height centered on about y 550, i.e. 51% of frame height). **Exception, shot 12:** the caption drops to baseline y = 687 (cap top 636) so it sits under the "[AI model name]" wordmark in the middle band.
- **Horizontal layout:** the line is laid out CENTERED for its FINAL full text, and words then reveal left to right in their final positions. The left edge stays fixed while the line grows. Examples: "chasing" starts at x 714 like "chasing everyone" (714–1202, center 958); "And while everyone's arguing" spans 550–1363 (center 956); "about whose model" 684–1235 (center 960); "the same place" 745–1167.
- **Word animation:** hard pop, 0 frames of fade, blur or scale (verified frame by frame on "it", f941→942).
- **Line reset:** the line is cleared and the next starts on the same frame. Maximum 4 words per line, usually 2–3. Line durations (frames): 25, 25, 16, 14, 16, 37, 27, 16, 33, 30, 23, 14, 22, 13, 24.
- **Cuts vs words:** about 60% of new lines start exactly on a cut or flash frame (759, 784, 800, 815, 832, 897, 946, 999, 1014). Others reset mid-shot (733, 869, 913, 976, 1036, 1049, 1078). Some lines continue across a cut ("building…" over 36.5, "is heading…" over 43.333, "And | when" over 44.792, where "when" lands on the cut). The caption is inverted along with the frame on negative flash frames.

**Large typography (shot 12, stacked wordmark):**
- Three equal horizontal bands of about 359 px (1078 / 3).
  - Band 1 (y 0–355): logo artwork on dark teal.
  - Band 2 (y 355–725): black #03070b holding the serif wordmark "[AI model name]". Transitional/old-style serif (Garamond/Sabon look), regular weight, cream #d5d0c5, cap top y 502, baseline y 574 (cap height 72 px = 6.7% H), centered at x 960, normal tracking. The small caption sits below it.
  - Band 3 (y 728–1078): dot-matrix LED "[AI brand name]" sign footage.
- Order: top band slides in (f1016–1030), middle wordmark blurs in (f1027–1029), bottom band cuts in (f1032), everything smears out (f1038–1039).

## 4. Graphic / motion-design elements

- **3D card wall** (shot 3): see T5. Mixed image content (classical paintings, color portraits, street photography), each card 0.06–0.45 of frame width, random positions on an approximate grid with overlaps, black gaps.
- **Teal duotone screen wall** (shot 11): about a 3×3 irregular grid of screen captures (widths about 25 / 35 / 25% plus partial tiles at the edges), separated by dark gutters 6–10 px wide (#03070a).
  - Gradient map: black #010206 → deep teal #032527 → teal #296b6a → light teal #4f968e → paper #b1afa0. Labels inside the tiles: "[chatbot name]" pill, "[model-name list]" serif list, a giant cropped "[product name]".
  - Foreground: grayscale cut-out heads (rotoscoped, hard alpha, contrast about 1.2, no teal tint).
  - Layers: bg wall zooms out (T7) while the heads layer drifts up and scales in; the bg layer can cut independently (f999).
  - Global horizontal scanlines (5 px period).
- **Tracking HUD** (shot 13), over an inset video card:
  - Card: x 570–1705 (59% W), y 185 to past the bottom, sharp edges, black inside. The surround is a separate dark blurred footage layer of horse silhouettes against a slate sky #1d2731, vignetted.
  - HUD elements: thin 1–2 px **red rectangles** (#4f0d28 on dark, reads crimson) around the subject and its sub-parts; **dashed white arcs and circles** (dash about 8 px, gap about 8 px) with chevron arrowheads; **monospace coordinate labels** "x: 123  y: 164" (cap height about 22 px, light grey-cyan #9cc4c6), placed at the box corners and updated EVERY frame with jittering values; small hollow squares on the joints.
- **Gradient-map silhouette** (shot 14): horse footage, luminance mapped through 3 stops: dark #550c27 → mid #935428 → light #d8c49a. Heavy gaussian blur (about 6 px) for flat, posterized-looking forms, plus an elliptical vignette (corners 45%).
- **Negative frames:** used as 1-frame accents only (f815, f897, f1013, f1071), always next to a white or grey flash or a pixelate glitch.
- **Pixelation:** 128 px and 16 px square mosaics (T10).
- **Grain:** none measurable (high-pass std < 1 on flat areas, compression only). Vignette strength varies per shot (none on the stage shot, strong on the hammer and horse shots).

## 5. Rhythm

Shot lengths in frames (flash frames counted separately):
5*, 33, [1], 25, 16, 14, [2], 15, 34, 11, 20, [2], 48, 53, 14, [3], 25, 16, 19, 6* (* cut off by the segment boundary).

- Full shots only: 33, 25, 16, 14, 15, 34, 11, 20, 48, 53, 14, 25, 16, 19. **Median 19.5 f (0.81 s)**, shortest 11 f (wooden frame), longest 53 f (teal collage; 48 f interview).
- Flashes (1–3 f) appear every 2–4 shots: 31.58, 33.92, 37.33, 42.21.
- **Pace breathes** at the interview (48 f, 37.4–39.4) and the teal collage (53+14 f, 39.4–42.2). These holds carry motion instead of cuts (slow push, expo zoom-out, heads popping in, glitches every 10–15 f).
- **Pattern:** quick run (16–14–15 f, phone shots) → flash → long hold → flash → graphic set-piece → quick 16–19 f run → glitch → cut. Inside the long holds something changes about every 7–14 frames (a new word or a new head).

## 6. Top rules

1. Caption: white neo-grotesk, cap height 4.7% of H, single line, baseline at 52.7% of H. Words pop in with 0-frame fades. Lay out each line centered for its final text and reveal words in place (left edge fixed).
2. At most 4 words per line. Reset lines on cuts when possible, but let a line run across a cut about 1 time in 3. The word of a cut lands on the cut frame.
3. Flash grammar: 1 white frame (#fdfdfd), then optionally 1 inverted frame (incoming or outgoing, caption included and inverted). For a section break use invert → flat grey #cbc7c8 → black, 1 frame each. Never more than 3 flash frames.
4. Median shot of 19–20 frames. Quick runs at 14–16 f, one 48–53 f hold every about 10 s, and the hold must move (push +0.3%/f, or expo zoom-out 1→0.65 over 52 f).
5. Stock footage gets a dark teal-navy base (blacks #05090c–#0a0e0f). Accent shots break the grade completely: warm pink (phone), teal duotone (collage), maroon/orange gradient map (silhouettes), amber/cyan rim light (hands).
6. Collage set-pieces: (a) 3D card wall pull-back, 1→0.22 scale in about 15 f, most travel in 8 f, radial blur plus DOF; (b) teal duotone screen wall with a 5 px scanline overlay, expo zoom-out, and grayscale cut-out heads rising from below with blur and a 1-frame slice glitch.
7. Stacked wordmark: three equal horizontal bands. Top logo slides in from the left with expo-out (about 1420 px over 14 f, remaining distance ×0.75 per frame, motion blur). Middle serif wordmark (cap height 6.7% H, cream #d5d0c5) blurs in over 2 f. Bottom band hard-cuts in. All smear out horizontally in 2 f. Move the caption down to y ≈ 687 under the serif.
8. Glitch accents last 2–5 frames and are local, not global: 3–4 px RGB split on edges, 10–60 px displaced or blue blocks, row smear on inset entry. Pixelate stutter = 128 px mosaic → negative → 50% negative → 16 px mosaic → clean.
9. HUD overlay on inset cards: 1–2 px crimson boxes, dashed white arcs with arrowheads, monospace "x: N  y: N" labels updated every frame, card jitter ±20–70 px.
10. No film grain. Use per-shot elliptical vignettes (corners 45–80% of center luminance) and depth-of-field blur rather than texture overlays.
