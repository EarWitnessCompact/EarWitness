# Scripts behind the website, the case and the assembly guide

Everything in `docs/media/`, `docs/stl/`, `build/img/` and the two drawn figures in `docs/index.html` is made by the scripts in this folder. Nothing was drawn or retouched by hand.

| Script | Runs in | Makes |
|---|---|---|
| `case.py` | Blender 4.4 (`bpy`, Workbench engine) | The B1 case parts (front cover, back shell, clip, keeper) as printable solids; STL files; to-scale views; simple 3D scenes (pocket, keeper, steel wall); the 40-frame exploded sequence and its callout anchors; the assembly-step images; an interference check against the KiCad model |
| `build_figures.py` | Python 3 (standard library) | Inserts the exploded-view callouts and the to-scale section into `index.html`, between `<!--EXPLODE-->` and `<!--STACK-->` markers |
| `concepts.py`, `sheets.py` | Blender 4.4 / Python 3 | The earlier stacked concepts A–D (37.2 × 37.2 × 11.95 mm), before B1 was chosen. Not used by the current page. Kept because `earwitness/verification_20261221/` and `earwitness/fix_20261221/` read their coordinates |
| `measure.py` | Python 3 (standard library) | Measures the opaque bounding box of a PNG at a given px/mm; used to check that orthographic renders come out at true size |

## Rebuild, in order

```sh
KC=<kicad-cli>          # macOS: KiCad.app/Contents/MacOS/kicad-cli
BL=<blender>            # or a Python with the bpy 4.4 module: python case.py -- ...
T=$(mktemp -d)
PCB=earwitness/hw/pcb/earwitness.kicad_pcb

# 0. Board images and 3D model, straight from the KiCad design
$KC pcb render --side top    -w 1568 --height 1568 --quality high --background transparent -o docs/media/board-top.png    $PCB
$KC pcb render --side bottom -w 1568 --height 1568 --quality high --background transparent -o docs/media/board-bottom.png $PCB
$KC pcb export glb --subst-models --include-tracks --include-pads --include-zones --include-silkscreen --include-soldermask -f -o $T/board.glb $PCB

cd docs/src
# 1. Interference check first (expect "no interference")
$BL -b --factory-startup -P case.py -- check $T/board.glb
# 2. STL files (print orientation; prints non-manifold edge counts and masses, expect 0 edges)
$BL -b --factory-startup -P case.py -- stl ../stl
# 3. Views, scenes, exploded frames, assembly steps
$BL -b --factory-startup -P case.py -- renders $T/board.glb $T/r
$BL -b --factory-startup -P case.py -- scenes  $T/board.glb $T/r
$BL -b --factory-startup -P case.py -- explode $T/board.glb $T/ex 40
$BL -b --factory-startup -P case.py -- steps   $T/board.glb $T/steps
# 4. Encode for the web (WebP). Frames: docs/media/explode/f_NN.webp; labels: docs/media/explode_labels.json;
#    views and scenes: docs/media/views/; steps and the numbered exploded view: build/img/
for f in $T/ex/f_*.png; do cwebp -quiet -q 82 -alpha_q 85 $f -o ../media/explode/$(basename $f .png).webp; done
cp $T/ex/labels.json ../media/explode_labels.json
# 5. Page figures
python3 -I build_figures.py
```

Views and scenes are trimmed to their opaque area before encoding. The numbered `build/img/exploded.webp` is the last exploded frame with the callouts from `explode_labels.json` drawn on it.

## Where the numbers come from

- Board outline, part positions, magnet keep-outs: `earwitness/hw/gen_pcb.py` and `earwitness/hw/pcb/earwitness.kicad_pcb`. The coordinates `case.py` uses are listed in its docstring.
- Case outline and thickness stack (59.0 × 37.2 × 7.0 mm): `case.py` docstring and `earwitness/b1_20261221/再検証_B1_20261221.md`.
- Shape B1 itself: `earwitness/fix_20261221/形状検討_20261221.md`.
- Body and shirt in the scenes: simple shapes, not to any measured body. They are labelled "Simple 3D scenes" on the page.

## Decisions and dead ends

The reasoning behind the case and the website, including what was tried and dropped, is in [`report/decision_log.md`](../../report/decision_log.md).
