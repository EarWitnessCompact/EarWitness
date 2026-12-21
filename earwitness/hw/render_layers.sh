#!/bin/sh
# Render each copper layer (with outline) of a board to PNG.
#   render_layers.sh <board.kicad_pcb> <outprefix>
# Uses kicad-cli for the PDF and pypdfium2/PIL (set PYTHON to a python that has them) to rasterise.
set -e
KC=${KICAD_CLI:-~/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli}
# any python with pypdfium2 and Pillow
PYR=${PYTHON:-python3}
B="$1"; O="$2"
for L in F.Cu In1.Cu In2.Cu B.Cu; do
  n=$(echo $L | cut -d. -f1)
  $KC pcb export pdf --layers "$L,Edge.Cuts" --mode-single -o "${O}_${n}.pdf" "$B" >/dev/null
  $PYR -I -c "
import sys, pypdfium2 as p
d = p.PdfDocument(sys.argv[1]); im = d[0].render(scale=6).to_pil().convert('RGB')
g = im.convert('L').point(lambda v: 255 if v < 250 else 0)
im.crop(g.getbbox()).save(sys.argv[2])
" "${O}_${n}.pdf" "${O}_${n}.png"
  rm "${O}_${n}.pdf"
done
echo rendered "${O}"_{F,In1,In2,B}.png
