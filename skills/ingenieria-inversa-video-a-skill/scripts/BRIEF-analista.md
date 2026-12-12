# Brief: frame-accurate VISUAL reverse engineering of one segment

Reference video: /home/claude/ref/DgseSddIpQy.mp4 (1916x1078, 24 fps, 75.7 s). A fast-cut documentary-style edit:
archival/stock footage, teal-blue + cream grade, a tiny centered caption that builds word by word, big number
counters, tile-grid reveals, zoom-blur push-ins, flashes, inverts. IGNORE audio and voice entirely. Visual only.

Contact sheets (12 fps, 30 frames per sheet = 2.5 s each, timestamp burned top-left): /home/claude/work/sheets/s_NN.jpg
Sheet s_NN covers (NN-1)*2.5 s to NN*2.5 s. Look at EVERY sheet of your segment with the Read tool.

For detail, pull full-resolution frames yourself (put outputs under /home/claude/work/zoom/<your-seg>/):
  ffmpeg -v error -ss 11.10 -i /home/claude/ref/DgseSddIpQy.mp4 -frames:v 8 -vf "tile=4x2" out.jpg   # all 24fps frames of a transition
  ffmpeg -v error -ss 11.167 -i ... -frames:v 1 f.png   # single frame, then crop/measure with python3 (PIL, numpy installed)
Measure, do not guess: sample pixel colors (hex), count grid columns/rows, measure caption height in px / position,
count frames a transition lasts, estimate scale factors per frame for push-ins (so an easing curve can be fitted).

Goal: a spec precise enough that a coder can rebuild every effect by code (HTML/canvas/WebGL or Python+OpenCV+ffmpeg)
on OTHER footage. We do not care who or what is in the footage; describe footage only by type
(e.g. "macro banknote", "talking head interview", "newspaper scan", "abstract fluid").

Write your result to the file named in your task, in English, with exactly these sections:

## 1. Shot table
One row per shot: start s | end s | frames | footage type | source kind (stock video / still image with fake camera / screen capture / generated graphic / text card) | camera move (measured: scale from→to, pan dir, rotation) | grade (palette + hex samples) | texture layers (grain, vignette, blur, chromatic aberration, scanlines, halftone, light leaks...) | caption words visible | transition IN (type + frames).

## 2. Transition catalogue
Each distinct transition/effect in the segment: name, timestamps of every occurrence, frame-by-frame description
(what happens on frame 1, 2, 3...), measured parameters (grid cols x rows, tile order/randomness, blur direction and
strength, flash color and frames, invert, scale curve, RGB split px), and a pseudo-code recipe.

## 3. Caption system
Font look (geometric sans? weight? tracking), size as % of frame height, color, shadow/glow, exact position, how words
accumulate (when the line resets, max words), any per-word animation (fade frames, blur, scale), relation between
word appearance and cuts (does the cut land on a new word?). Note any LARGE typography (titles, counters, logos-as-type) separately with full specs.

## 4. Graphic / motion-design elements
Counters, grids, lines, HUD marks, charts, picture-in-picture cards, masks, split screens, duotone treatments, shapes. Specs + timing.

## 5. Rhythm
Shot lengths list in frames, median, shortest, longest; where the pace breathes; patterns (e.g. 3 quick + 1 hold).

## 6. Top rules
The 8-12 rules an editor must follow to make this segment look exactly like this. Concrete numbers.

Be dense and factual. No filler. Your final message back: just the output path and a 5-line summary.
