# Scripts behind the website and the case

Everything in `docs/media/`, `docs/stl/` and the two drawn figures in `docs/index.html` is made by the scripts in this folder. Nothing was drawn or retouched by hand.

| Script | Runs in | Makes |
|---|---|---|
| `concepts.py` | Blender 4.4 (`-b --factory-startup -P`) | Case concepts A–D as printable solids; STL files; Workbench renders; the 36-frame exploded sequence and its callout anchors; an interference check against the KiCad model |
| `sheets.py` | Python 3 (standard library) | `media/compare.svg` (front and side views at one scale, with the reSpeaker Clip's published outline dashed over each) and `media/worn.svg` (the four concepts on one body, to scale) |
| `build_figures.py` | Python 3 (standard library) | Inserts the exploded-view callouts and the to-scale section into `index.html`, between `<!--EXPLODE-->` and `<!--STACK-->` markers |
| `measure.py` | Python 3 (standard library) | Measures the opaque bounding box of a PNG at a given px/mm; used to check that orthographic renders come out at true size |

## Rebuild, in order

```sh
KC=<kicad-cli>          # macOS: KiCad.app/Contents/MacOS/kicad-cli
BL=<blender>            # macOS: /Applications/Blender.app/Contents/MacOS/Blender
T=$(mktemp -d)

# 0. Board images and 3D model, straight from the KiCad design
$KC pcb render --side top    --width 1600 --height 1600 --quality high --background transparent -o docs/media/board-top.png    demi/hw/pcb/demi.kicad_pcb
$KC pcb render --side bottom --width 1600 --height 1600 --quality high --background transparent -o docs/media/board-bottom.png demi/hw/pcb/demi.kicad_pcb
$KC pcb export glb --subst-models --include-tracks --include-pads --include-soldermask --include-silkscreen -o $T/demi.glb demi/hw/pcb/demi.kicad_pcb

cd docs/src
# 1. Case: interference check first (expect "no interference" for A, B, C, D)
$BL -b --factory-startup -P concepts.py -- check $T/demi.glb ABCD
# 2. STL files (print orientation; prints non-manifold edge counts, expect 0)
$BL -b --factory-startup -P concepts.py -- stl ../stl
# 3. Renders: concept cards, hero line-up, exploded frames
$BL -b --factory-startup -P concepts.py -- renders $T
$BL -b --factory-startup -P concepts.py -- lineup  $T ABC
$BL -b --factory-startup -P concepts.py -- explode $T/demi.glb $T/ex 36 A
# 4. Encode for the web (cwebp from libwebp)
for f in $T/concept_*.png; do cwebp -quiet -q 84 -resize 600 600 $f -o ../media/concepts/$(basename $f .png).webp; done
magick $T/lineup.png -trim -bordercolor none -border 60x50 $T/lineup_t.png && cwebp -quiet -q 86 -alpha_q 90 $T/lineup_t.png -o ../media/hero.webp
for f in $T/ex/f_*.png; do cwebp -quiet -q 82 -alpha_q 85 $f -o ../media/explode/$(basename $f .png).webp; done
cp $T/ex/labels.json ../media/explode_labels.json
# 5. Drawings and page figures
python3 -I sheets.py ../media
python3 -I build_figures.py
```

The Blender steps use the Workbench engine (no ray tracing): the whole set renders in about two minutes on a laptop.

## Where the numbers come from

- Board outline, part positions, keep-outs: `demi/hw/pcb/demi.kicad_pcb` (read with pcbnew). The coordinates `concepts.py` uses are listed in its docstring.
- Thickness stack (11.95 mm): `demi/demi_circuit_20261220.md` 4.4.
- Battery position: `demi/battery_check_20261221.md`.
- reSpeaker Clip size 35 × 36 × 11.7 mm: published size. It is drawn as an outline only.
- Body dimensions in `worn.svg`: AIST human dimension database 1991–92, young adult male means. The shirt pocket size is an assumption.

## Decisions and dead ends

The reasoning behind the case and the website, including what was tried and dropped, is in [`report/decision_log.md`](../../report/decision_log.md).
