# Segment 1 — 0.000 s to 15.000 s (frames 0–359 @ 24 fps, 1916x1078)

Measurement method: per-frame mean abs diff on a 480x270 proxy for cuts (`zoom/seg1/diffs.txt`), brute-force scale+rotation fit between consecutive frames for camera moves, pixel sampling on full-res PNGs. Frame index f = t*24. "±1f" means the onset was read from 12 fps sheets.

## 1. Shot table

| # | start s | end s | frames | footage type | source kind | camera move (measured) | grade (hex) | texture layers | caption words visible | transition IN |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 0.000 | 1.958 | 48 (f0–47) | 19th-c. sepia portrait photo shown as a small glowing "screen" card, over a dark background of floating, blurred math formulas | still with fake camera + generated bg | Card grows from ~390 px wide (20% W) at f0 to ~910 px (47% W) at f24, then ~1060 px at f40. Per-frame scale 1.00→1.03 (ease-in). Bg formulas drift and enlarge with parallax (slower than the card). No rotation | bg shadow #000002, bg mid #11171B; card highlights #F6F6F5 → #BCBABC; card is warm pink/peach #C9A8A0 with cool blue scratches | strong bloom/halation around the card (soft white glow ~40 px), heavy vignette (corner lum 2–20 vs center 115–130), R/B split 2–3 px at center/right, fine grain. **Face-patch glitch**: at 0.333, 0.75, 1.083, 1.25–1.333 s a cutout of the eyes/forehead is displaced 10–30 px and blown to white for 1–2 f | Title "The / [19th-c. mathematician] / Hypothesis" (large type, see §3), then stacked caption "stood"(1.5) | hard start |
| 2 | 2.000 | 2.958 | 24 (f48–71) | same portrait, now full frame | still with fake camera | Crash push-in on the eye. Per-frame scale: 1.14 (jump on f48), 1.07, 1.09, 1.10, 1.10, 1.12, 1.13, 1.14, 1.15, 1.19, 1.24, 1.34, ≥1.39… (exponential ease-in, saturates); rotation builds CCW +1°/f per frame (0,1,2,…,8°/f by f57); after f60 it is a looped/re-seeded zoom (content repeats, fit fails) | mid #AA9D88, warm-orange beard #C88A50, highlights #BCBABC (no pure white) | radial zoom blur growing to ~60–80 px streak length; spark/particle specks appear f60+ (teal-yellow dust); vignette | "stood/for/a" until 2.125, then none; big counter starts ~2.42 | continuous from #1 (scale jump 1.14 in one frame at f48 reads as a punch-in) |
| 3 | 3.000 | 4.083 | 27 (f72–98) | generated polar/conformal math grid (white-cyan curved grid, axis numbers −4…5, 2i, −2i) over dark blue nebula, with spiral motif right | generated graphic | slow push-in ~1.005/f; grid converges to center; particle streaks fly outward f72–80 | shadow #00080F, mid #061926, grid lines #CFE6E6, nebula accents orange #C8783A | vignette (corner 13 vs center 150), slight bloom on grid, grain | counter 93→167 + "years" | hard cut on a counter frame (counter keeps counting across the cut) |
| 4 | 4.125 | 4.125 | 1 (f99) | — | generated | — | pure white #FFFFFF (mean 253) | — | none | **white flash frame** |
| 5 | 4.167 | 5.792 | 40 (f100–139) | 3 tilted picture-in-picture cards (talking-head interview, green code/diff screenshot, handwritten math notes) floating over a dark rotating radial "tunnel" with warm lens flare | screen captures + stock video composited | cards enter rotated ≈ −14° and settle to ≈ −6° over ~8 f while the camera pulls back slightly (f100–108); then from ~5.0 s push-in toward the code card (scale/f ≈1.03–1.05), the other cards exit; motion blur on cards f100–106 | shadow #100C0F, mid #7A6F69, highlights #D0CED0; code card #9BB3A3 mint | defocus blur on cards nearest frame edge, flare, vignette; **frame cadence**: every 4th frame duplicated (dups at f105,109,113,118,122,126,131,135,139) = ~18 fps stepped motion | "This" → "This year" → "This year [AI company A]" → reset "cracked" (5.417) → "cracked it" (5.75) | white flash (1 f) + hard cut |
| 6 | 5.833 | 6.500 | 17 (f140–156) | full-screen code/README text (monospace, mint/grey page) | screen capture | slow drift right→left and down ~2 px/f, scale ~1.003/f; same 4-frame dup cadence (dups f144,148,152,156) | shadow #616A6C, mid #A8B5AD, hi #C9D4D0 (low contrast, lifted blacks) | strong edge blur (centre sharp, outer 15% blurred), vignette, grain | "cracked it" → reset "and" (5.917) → "and in the" → "and in the same" | hard cut (push from #5 continues into it) |
| 7 | 6.542 | 7.333 | 20 (f157–176) | split-flap / flip-board date display: month panel left, day panel right, giant condensed bold type | generated graphic (or stock) | locked camera (scale 1.00) | shadow #010407, mid #070A0D, letters #666D6E slate-blue grey | vertical motion blur on changing glyphs, ghost double-exposure of previous value, vignette | f157 inverted: "and in the same" (black text); then "twelve" (6.583), "twelve months" (6.917) | **1-frame full invert** (f157, incl. caption) + hard cut |
| 8 | 7.375 | 8.042 | 17 (f177–193) | logo wordmark built from orange dots + thin outline strokes on pure black | generated graphic | static; f192–193 horizontal whip blur (logo smears right, ~150 px) | bg #000000; dots #B05506 orange; outline #9A9AA8; fill #C3C2C1 | none except vignette; motion blur on exit | none | hard cut to black |
| 9 | 8.083 | 8.917 | 21 (f194–214) | logo symbol (interlaced knot) filled with a marble/rock texture, over aerial ocean waves | generated graphic over stock video | logo spins (rotation >8°/f, beyond fit range) with rotational blur; scales down to ~0.55 at f202–204 (8.42–8.5, reads as concentric rings) then back to 1.0 by f210; bg ocean spins with it (rotational blur), settles f210–214 | shadow #001723, mid #657274, hi #C2C5C4; logo fill #C49080 pink-brown | radial/rotational blur up to ~30°, vignette | "solved" (8.083) → "solved [math problem, word 1]" (8.417) → "solved [math problem]" (8.917) | hard cut |
| 10 | 9.000 | 9.542 | 14 (f216–229) | fluid-dynamics particle simulation window (cyan swirls on light grey, axes + tiny "FPS/Frame/Particles" header) | screen capture | locked, simulation animates | shadow #095874, mid #798E92, hi #CACFD1 | vignette, slight blur at edges | "solved [math problem]" → reset "for" (9.333) → "for the" (9.417) | 2-frame crossfade f214–215 (sim fades in over ocean/logo) then cut |
| 11 | 9.583 | 9.625 | 2 (f230–231) | f230 = sim inverted (orange on black); f231 = next shot (smoke) inverted (orange clouds) | effect | — | orange #C87A30 on #0A0A0A | — | "for the" (stays white, not inverted) | **2-frame footage-only invert straddling the cut** |
| 12 | 9.667 | 10.000 | 9 (f232–240) | blue smoke/cloud plume, warm amber highlights top-right | stock video | slow push 1.005/f | shadow #000206, mid #003C5C, hi #7E938D | vignette, grain | "for the same" (9.667) → reset "million" (10.0) | invert out (see 11) |
| 13 | 10.042 | 10.250 | 6 (f241–246) | macro banknote, engraved lettering, shallow DOF | stock video | fast diagonal slide (lower-left→upper-right) ~40 px/f + rotation ~1°/f | teal-washed #2E4A48 mid, hi #8FA8A0 | motion blur, vignette | "million" | hard cut (caption reset 1 f earlier at f240) |
| 14 | 10.292 | 10.583 | 8 (f247–254) | macro banknote portrait (engraved eye) | stock video | slow push 1.01/f, slight pan right | mid #4B4A46, hi #9A9188 (desaturated cream) | R/B split up to 5 px at left edge, grain, vignette | "million dollar" (10.417) | hard cut |
| 15 | 10.625 | 10.875 | 7 (f255–261) | stack of banknotes edge-on, black bg, two bokeh dots top | stock video | slow lateral slide | bg #000000, notes hi #A1A69E | bokeh, vignette | "million dollar prize" (10.75) | hard cut |
| 16 | 10.917 | 11.125 | 6 (f262–267) | very dark, blurred vault/money interior with one metallic highlight | stock video | slow drift | near black #01080A, teal #1E3A3A | heavy defocus | "million dollar prize" | hard cut |
| 17 | 11.167 | 12.458 | 32 (f268–299) | starfield with tiny Earth at frame centre (Earth ~45 px wide), then crash zoom into Earth's clouds | stock/CG video | f268–287 locked hold (lum ~6). Crash zoom f288–298: per-frame scale ≥1.39 (f288–293, saturated) then 1.31, 1.27, 1.22, 1.19, 1.20 (ease-out) | space #000409, Earth/clouds mid #9A9380, hi #CBC1B0 cream, shadows #082E41 teal | radial zoom blur during crash (~100 px), vignette | "But" (11.167, on the cut) → "But the" (11.25) → "But the world" (11.417) → reset "only" (12.0) → "only noticed" (12.25) | **8x4 tile-grid reveal** (6 f) |
| 18 | 12.500 | 13.125 | 16 (f300–315) | rapid montage of ~15 unrelated clips, ONE FRAME EACH: insect macro, black iris circle, petri dishes, flower macro, lake, micro-organism (inverted-blue), satellite/terrain, torn-paper garden, beetroot slice, person face in hands, light/prism, pixel-colour blocks, glitch landscape, pink microscopy, inverted face, speckled paper | stock video mash | none per clip (some carry their own motion) | each clip keeps its own palette but all are pushed toward teal shadows + cream highlights; blacks crushed | each clip has a faint monospace filename tag "\ Some-file-name \" centered behind caption; vignette | "only noticed" → reset "one" (12.75) → "one of" (12.833) → "one of them" (13.0) | f299 = blend frame, f300 black circle (iris) |
| 19 | 13.167 | 13.583 | 10 (f316–325) | macro hand writing chalk on blackboard | stock video | slight drift, chalk moves | shadow #06080C, mid #0C1A20, chalk #9A9C98 | vignette; exit via ink-blot matte f322–326 | reset "Because" (13.167, on the cut) → "Because cracking" (13.5) | hard cut |
| 20 | 13.625 | 13.667 | 2 (f327–328) | pure black (lum 1.3–1.7) | — | — | #000000 | — | "Because cracking" | ink-blot dissolve to black |
| 21 | 13.708 | 14.208 | 12 (f329–340) | LaTeX-style math formulas (C/2r, A=πr², L/w, agm(a,b) series, Γ(1/4)²/2√π) in cyan on dark teal | generated graphic | static camera; formulas swap every ~2–3 f with soft crossfade/blur morph | bg #000A0C, formula #2FB5A8 → hi #506C71 | soft radial vignette (lighter centre #0E2A30) | "Because cracking" → "Because cracking the" (14.0) → "…the math" (14.167) | hard cut from black (1 f pop-in at f329) |
| 22 | 14.250 | 14.417 | 5 (f342–346) | silhouette of a woman facing a wall-chart (pedigree diagram) | stock video | locked | shadow #000002, mid #00141D, hi #8CA5A6 | vignette, grain | "Because cracking the math" | hard cut |
| 23 | 14.458 | 14.917 | 12 (f347–358) | wide shot, man standing at long chalkboard in institutional room | stock video | slow push ~1.003/f | shadow #01070A, mid #202F2E, hi #58766B (green-teal) | vignette, grain | "…the math" → reset "was" (14.667) | hard cut; next cut at 14.958 (f359) |

## 2. Transition catalogue

**T1 — Accelerating crash push-in with rotation + zoom blur** (1.958–2.958, into the eye; 12.0–12.458, into the Earth).
- Portrait: frames f47→f60 per-frame scale 1.05, 1.14, 1.07, 1.09, 1.10, 1.10, 1.12, 1.13, 1.14, 1.15, 1.19, 1.24, 1.34, 1.39+; rotation velocity ramps +1°/f each frame up to ~8°/f (CCW). After saturating it keeps "zooming" by looping/re-seeding (infinite-zoom feel) for ~12 f while the counter runs.
- Earth: f288–293 ≥1.39/f, then decelerates 1.31, 1.27, 1.22, 1.19 (ease-out into cloud texture), no rotation.
- Zoom blur: radial streaks, length ∝ per-frame scale (≈ (s−1)*R; ~60–100 px at saturation). Particle dust (small teal/yellow specks) added on top in the portrait version.
- Recipe: `s_cum(t) = exp(k * t^2)` (ease-in) for the portrait, `exp(k*(1-(1-t)^2))` for the Earth; `rot(t) = 0.5*a*t^2`; per frame render N=8 sub-samples between s(t−1) and s(t) about centre and average (radial blur).

**T2 — White flash frame** (4.125, f99). One frame pure #FFFFFF between outgoing and incoming shots. No ramp. Incoming shot starts at full brightness next frame.

**T3 — Full-frame invert, 1 frame** (6.542, f157). First frame of the incoming shot rendered as `255 − rgb` including the caption (caption shows black on white). Next frame normal.

**T4 — Footage-only invert straddling the cut, 2 frames** (9.583–9.625, f230–231). Last frame of outgoing (blue sim → orange on black) and first frame of incoming (blue smoke → orange clouds) are inverted; caption is NOT inverted (stays white). Grade is applied before invert, so teal becomes orange #C87A30.

**T5 — Tile-grid reveal** (11.167–11.375, f268–273).
- Grid: 8 cols x 4 rows, each tile 239.5 x 269.5 px, separated by ~2 px darker gap lines (#2A2A2A, ~60% of tile lum).
- Tile fill: flat cream-grey #B7B6AF at centre with the global vignette on top (corner tiles lum 140, centre 180).
- Incoming shot (starfield) is underneath; tiles are removed in random order:
  - f268: 26/32 tiles opaque (6 already open — a contiguous "S"-shaped hole around centre where the caption and Earth sit).
  - f269: all remaining tiles dim to ~62% (lum 180→110) — a global flicker.
  - f270: 2 tiles drop to ~40%.
  - f271: ~8 tiles at ~40%, 10 open.
  - f272: ~12 tiles still at 40–100%, rest open.
  - f273: ~6 tiles at ~40% (lum ~50).
  - f274: all gone.
- Each tile's life: 100% → ~40% (1 f) → 0. Order random (not radial/scan), centre tiles open first.
- Recipe: `for tile in shuffle(tiles, centre-weighted): t_off = rand(0..5)f; alpha = 1 until t_off, 0.4 at t_off, 0 after`; multiply all alphas by 0.62 on frame 2; draw tile rects at 1916/8 x 1078/4 with 2 px gaps; composite over incoming footage.

**T6 — Crossfade into screen capture** (f213–215, 8.875–8.958). 2–3 frame dissolve; fluid sim fades in over the spinning-logo/ocean shot.

**T7 — Spin-out logo transition** (8.083–8.75). Symbol plus background rotate together with rotational motion blur (>8°/f), scale 1.0→0.55 (f202–204)→1.0 (f210). The blur turns the knot into concentric rings at peak speed. Recipe: `angle(t)` ease-in-out to ~360°+ over 16 f; scale `1 - 0.45*sin(pi*t)`; rotational blur with 12 angular sub-samples spanning the per-frame angle.

**T8 — Horizontal whip/smear exit** (f192–193, 8.0–8.042). Wordmark smears horizontally (directional blur ~150 px, offset right), with orange dot trails; next frame hard cut.

**T9 — Rapid one-frame montage** (f300–315). 16 consecutive frames = 15–16 different clips, 1 frame each, no transitions between them. Preceded by a blend frame f299 (Earth clouds 50% + next clip) and an iris-like black circle frame f300.

**T10 — Ink-blot luma dissolve to black** (f322–327, 13.417–13.625). Organic dark blobs (ink-in-water matte, blob size 80–250 px) grow over the chalk shot and fill to black in ~4 f; 2 f of pure black; next shot pops in (no fade). Recipe: threshold an animated low-frequency noise/ink texture with threshold sweeping 0→1 over 4 f; multiply shot by mask.

**T11 — Punch-in jump within a shot** (f48, 2.0). A single-frame 1.14x scale jump inside the same still (reads as a cut-in), then the accelerating push.

**T12 — Push into a PIP card that becomes full-frame** (5.0–5.833). Camera pushes into the code card (cards exit frame), then hard cut to the full-screen version of that screenshot (pre-scaled so the content matches approximately).

## 3. Caption system

**Standard caption (from 4.167 on)**
- Font: neo-grotesque sans (Inter / Helvetica Neue look), Medium/Semibold (~500–600), slightly tight tracking (≈ −1% to −2%), lower-case except first word/proper nouns.
- Size: ascender/cap height 51 px (4.7% of H), x-height 37 px (3.4% H). That is ~68 px font size at 1078 p.
- Colour: near-white #ECF5FA (cool white; the grade tints it). No visible drop-shadow or stroke; a very slight soft glow (bloom of the whole frame).
- Position: single line, horizontally centred on frame centre (x = 958); top of ascenders at y = 517, baseline y = 567 (line centred on y ≈ 542, i.e. frame centre). The line re-centres every time a word is added (it grows symmetrically).
- Accumulation: words are added one by one to one line; the line resets when a phrase ends. Max seen 5 words ("Because cracking the math"). Phrase lengths: 3,2,4,2,3,3,3,3,2,3,4,1+.
- Per-word animation: none — words pop on in a single frame (no fade, no blur, no scale).
- Cut relation: line RESETS land on a cut (±1 f): "This" f100 (cut f100), "twelve" f158 (cut f157), "solved" f194 (cut f194), "million" f240 (cut f241), "But" f268 (cut f268), "Because" f316 (cut f316), "was" f352 (inside shot 23). Mid-phrase words are NOT synced to cuts.
- Caption sits above everything, including the tile grid and the PIP cards; it is excluded from footage-only inverts (T4) but inverted in the full-frame invert (T3).
- Word onset times: This 4.167 · year 4.417 · [AI company A] 4.75 | cracked 5.417 · it 5.75 | and 5.917 · in the 6.083 · same 6.25 | twelve 6.583 · months 6.917 | (no caption 7.375–8.042) | solved 8.083 · [math problem, word 1] 8.417 · [math problem, word 2] 8.917 | for 9.333 · the 9.417 · same 9.667 | million 10.0 · dollar 10.417 · prize 10.75 | But 11.167 · the 11.25 · world 11.417 | only 12.0 · noticed 12.25 | one 12.75 · of 12.833 · them 13.0 | Because 13.167 · cracking 13.5 · the 14.0 · math 14.167 | was 14.667.

**Monospace filename tags (12.5–13.125)**: centred at the caption position, behind the caption, monospaced (Courier/IBM Plex Mono look), ~18 px cap height, light grey ~60% opacity, format `\ Name-with-hyphens \` (backslashes with spaces). Change every frame with the clip.

**Stacked opening caption (1.5–2.125)**: same font, ascender ~42 px (~0.85x standard), left-aligned at x = 1297, words stacked vertically one per line, leading 60 px, first line top y ≈ 430: "stood" 1.5, "for" 1.833, "a" 2.0. Positioned inside the portrait card, right of the face; screen-fixed (does not follow the push). Disappears at 2.167.

**LARGE TYPE**
- Title lockup (0.083–1.458): "The" (small, cap height ~45 px) stacked directly above "[19th-c. mathematician]" (big, cap height ~104 px = 9.6% H, bold/semibold neo-grotesque, tight tracking −3%), "Hypothesis" (small, cap ~45 px) tucked under the right end of "[19th-c. mathematician]", overlapping it slightly. Lockup left edge x ≈ 100, "[19th-c. mathematician]" baseline y ≈ 662. White #FFFFFF. Words pop on: The f2, [19th-c. mathematician] f4, Hypothesis f14. Static (the card grows behind it). Removed on a single frame at 1.5.
- Counter (2.42–4.083): digits light grey #D0D0D4 with soft bevel/inner shadow (embossed, slightly 3D), digit height ~294 px (27% H), heavy-medium weight neo-grotesque, tabular. Number block x 585–1205, centred ~y 515 (just above frame centre). Linear count ≈ +4.64 per frame: 23, 37, 42, 46, 51, 56, 60, 65, 70, 74, 79, 83 | 93, 97, 102, 107, 111, 116, 121, 125, 130, 135, 139, 144, 148, 153, 158, 162, 167 (reaches 167 at f88 = 3.667, holds 11 f). No easing at the end. During the portrait push the counter is rendered in perspective with the camera (tilted/rotating with the image); on the grid shot it is flat. Suffix "years" in standard caption font (white, x-height ~37 px, ~1.0x caption size) appears at f86 (3.583), left edge 10 px right of the last digit, baseline ≈ y 540.
- Date flip-board (6.542–7.333): giant condensed bold grotesque, cap height ≈ 640 px (~60% H), month left (3 letters, x 0–860) and 2-digit day right (x 1000–1916), slate grey #666D6E on near-black panels with a vertical seam at x ≈ 960. Values change every 1–2 frames with vertical roll blur and a ghosted previous value: MAY 02, MAY 02, JUN 03, JUN 05, JUL 08, JUL 08, JUL 08, AUG 19, AUG 13, AUG 13, SEP 14, SEP 14, OCT 16, OCT 19, NOV 19, NOV 29, NOV 21, DEC 22, DEC 25 (accelerating toward the end date).
- Dot-matrix wordmark build (7.375–7.917): on black; f178 orange dots (#B05506, ~14 px diameter, many in pairs) scattered in the rough letter positions; f179–181 more dots join in; f182 thin double outline strokes (1.5 px, #9A9AA8) of the first letter appear, connected through the dots; f184–187 outlines of the other letters complete left→right; f188–191 white fill (#C3C2C1) floods letters left→right (first letter fully filled f188, all by f191); dots stay on top. f192–193 whip smear (T8). Wordmark width ≈ 1450 px (x 80–1530), cap height ≈ 230 px, centred y ≈ 520.

## 4. Graphic / motion-design elements

- **Glowing "CRT" portrait card** (shot 1): rectangle, no border, slightly rounded corners (~6 px), bright warm content with a 30–50 px bloom; scales up over the formula bg (2.3x in 1 s). Bg = blurred math formulas (tg, ∫, dx sin, f(x)=, ζ(s)=0, Re(s)=½, s=σ+it, 2,3,5,7,11,13,17,19…) in cyan-grey #3A5A6A at 30–40% opacity, in 2–3 depth layers with parallax, enlarging slower than the card.
- **Face-patch glitch**: an eye/forehead cutout of the portrait is lifted, offset and blown to white for 1–2 frames at ~0.33, 0.75, 1.08, 1.25–1.33 s.
- **Counter** (see §3), over T1 push then over the polar grid.
- **Polar/conformal grid**: cyan-white 1.5 px curved lines, axis numerals in serif (−4…5, 2i, −2i), dense centre (pinch to a pole at centre), spiral glyph at right; a horizontal axis line at y ≈ 539 brighter #E0F0E0.
- **PIP cards** (shot 5): 3 cards, each ~45–55% W, rotated −14°→−6°, hard edges, soft shadow, layout: talking head top-left, code card top-right, notes bottom-centre; tunnel bg rotates ~1°/f with flare. Cards slide/settle with motion blur for the first 6 f.
- **Wordmark build** + **textured symbol** (shot 9): flat symbol filled with a stone/marble texture, laid over the ocean video at ~70% frame height.
- **Tile grid** 8x4 (T5).
- **Monospace filename tags** in the montage.
- **LaTeX formulas** cyan #2FB5A8 on dark teal, serif math italic, ~110 px cap height, swapping every 2–3 f near the caption so they overlap it.
- No HUD marks, charts or split screens in this segment.

## 5. Rhythm

Shot lengths in frames (counting effects frames separately; 1-frame montage = 16 x 1):
48, 24, 27, 1(flash), 40, 17, 20, 17, 21, 14, 2(invert), 9, 6, 8, 7, 6, 32, 16x1, 10, 2(black), 12, 5, 12.
- Excluding the 1-frame montage: median 12 f (0.5 s); shortest real shot 5 f (shot 22), longest 48 f (opening title).
- Including the montage: median 1–2 f; 38 distinct images in 15 s.
- Pace curve: slow opening (0–3 s, 2 shots, pushes), medium (3–7.4 s, 17–40 f holds with one-frame accents), logo beat (7.4–9 s), then acceleration: 14, 9, 6, 8, 7, 6 f (money run) → breath on the starfield hold (20 f static at lum 6) → crash zoom → 16 one-frame clips → back to 10–12 f shots.
- Pattern: every major section change is marked by a 1–2 frame accent (white flash, invert, black, grid) and a caption reset on the same frame. Breaths are dark, near-static holds (starfield 11.4–12.0, black 13.62–13.67).

## 6. Top rules

1. Grade everything to crushed blacks (#000000–#01080A) and capped highlights (#BCBABC–#D0CED0; only the caption and flash frames reach white); shadows/mids lean teal (#061926, #003C5C, #202F2E), highlights lean cream (#CBC1B0).
2. Add a heavy vignette on every shot: corner luminance 5–30% of centre. Add fine grain and 0–5 px radial R/B split at the frame edges.
3. Caption: Inter/Helvetica Medium, cap height 4.7% H (51 px @1078), #ECF5FA, centred on the frame centre, one line, words pop on with no animation, line re-centres, max ~5 words, reset on a cut (±1 f).
4. Every section boundary gets a one-frame accent: pure white frame, full invert (caption included), or footage-only invert across 2 frames (caption stays white).
5. Pushes are exponential: per-frame scale ramps 1.05→1.4 over ~12 f with radial zoom blur; add a rotation ramp of +1°/f² up to 8°/f for the "dive" version; ease-out (1.39→1.19/f) when landing on texture.
6. Big counters: light-grey embossed digits at 27% H, linear count (+4.6/f), stop dead on the target and hold ~11 f; unit word in caption font next to the last digit; let the count run across a cut.
7. Tile reveal: 8x4 grid, cream #B7B6AF tiles with 2 px gaps, opening in random centre-first order over 6 f, each tile 100%→40%→0, with a global 62% dim on frame 2.
8. Montage bursts: 1 frame per clip, 15+ clips, each with a centred monospace `\ file-name \` tag at ~60% opacity behind the caption.
9. Logo/brand moments: build from orange #B05506 dots → thin outlines → white fill left→right over ~14 f on pure black; exit with a 2-frame horizontal smear; follow with a spinning textured symbol (rotational blur, scale dip to 0.55).
10. Screen captures are never flat: tilt PIP cards −14°→−6°, push into the one that matters, cut to its full-screen version with blurred edges; run that section at an ~18 fps stepped cadence (duplicate every 4th frame).
11. Sentence-start shots hold 0.5–1.7 s; mid-sentence material is 5–9 f; breathe with dark, near-static holds before a crash zoom.
12. Use generated math graphics (formula fields, polar grids, cyan LaTeX on dark teal) as connective backgrounds between footage; swap formulas every 2–3 f.
