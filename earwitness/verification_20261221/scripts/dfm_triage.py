#!/usr/bin/env python3
"""Measure, from earwitness.kicad_pcb, the geometric quantities behind the JLC DFM
'Danger' categories (track width, pad to board edge, pad spacing, solder mask
bridge, lead/pad to hole) and list every instance below a set of thresholds,
so the reported counts can be matched and each instance classified.

usage: dfm_triage.py <board.kicad_pcb> <outdir>
"""
import collections
import json
import os
import sys

from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

import kpcb
from copper_connectivity import pad_shape, pad_layers

b = kpcb.Board(sys.argv[1])
out = sys.argv[2]
os.makedirs(out, exist_ok=True)
BW = BH = 33.0
CR = 3.0
outline = box(CR, 0, BW - CR, BH).union(box(0, CR, BW, BH - CR))
for cx, cy in ((CR, CR), (BW - CR, CR), (CR, BH - CR), (BW - CR, BH - CR)):
    outline = outline.union(Point(cx, cy).buffer(CR, 64))
edge = outline.exterior

res = {}
# 1. track widths
w = collections.Counter(round(t['w'], 3) for t in b.tracks)
res['track_width_hist'] = dict(sorted(w.items()))
# track segments at the minimum width, by net class
narrow = [t for t in b.tracks if t['w'] <= 0.1001]
res['narrow_tracks_0.10'] = len(narrow)
res['narrow_tracks_by_layer'] = dict(collections.Counter(t['layer'] for t in narrow))

# 2. pad to board edge (copper pads, both sides)
pe = []
for p in b.pads:
    if not pad_layers(p) or p.kind == 'np_thru_hole':
        continue
    d = pad_shape(p).distance(edge)
    pe.append((round(d, 3), f'{p.ref}.{p.num}', p.net))
pe.sort()
res['pad_edge_lt'] = {th: [x for x in pe if x[0] < th] for th in (0.3, 0.4, 0.5)}
# NPTH to edge
res['npth_edge'] = sorted((round(Point(p.x, p.y).distance(edge) - p.drill / 2, 3), f'{p.ref}', p.drill) for p in b.pads if p.kind == 'np_thru_hole')

# 3. pad to pad spacing (different pads, same layer), any net
pads_by_layer = collections.defaultdict(list)
for p in b.pads:
    for l in pad_layers(p):
        pads_by_layer[l].append((p, pad_shape(p)))
pp = []
for l, lst in pads_by_layer.items():
    for i in range(len(lst)):
        for j in range(i + 1, len(lst)):
            pi, gi = lst[i]
            pj, gj = lst[j]
            if pi.ref == pj.ref and pi.num == pj.num:
                continue
            d = gi.distance(gj)
            if d < 0.25:
                same = pi.net == pj.net and pi.net is not None
                pp.append((round(d, 3), l, f'{pi.ref}.{pi.num}', f'{pj.ref}.{pj.num}', 'same-net' if same else 'diff-net'))
pp.sort()
res['pad_pad_lt_0.25'] = pp
res['pad_pad_counts'] = {th: sum(1 for x in pp if x[0] < th) for th in (0.12, 0.15, 0.2, 0.25)}
res['pad_pad_by_ref_lt_0.2'] = dict(collections.Counter('-'.join(sorted({x[2].split('.')[0], x[3].split('.')[0]})) for x in pp if x[0] < 0.2))

# 4. solder mask web between mask openings (per side). Opening = pad grown by
# its mask margin; KiCad default board margin 0 unless set per pad/footprint.
def mask_margin(p):
    n = kpcb.find(p.node, 'solder_mask_margin')
    if n:
        return float(n[1])
    fpn = kpcb.find(p.fp.graphics, 'solder_mask_margin')
    return float(fpn[1]) if fpn else 0.0

mb = []
for side, cu, mk in (('F', 'F.Cu', 'F.Mask'), ('B', 'B.Cu', 'B.Mask')):
    ops = []
    for p in b.pads:
        if mk in p.layers or '*.Mask' in p.layers:
            ops.append((p, pad_shape(p).buffer(mask_margin(p), 8)))
    for i in range(len(ops)):
        for j in range(i + 1, len(ops)):
            pi, gi = ops[i]
            pj, gj = ops[j]
            if pi is pj:
                continue
            d = gi.distance(gj)
            if d < 0.15:
                mb.append((round(d, 3), side, f'{pi.ref}.{pi.num}', f'{pj.ref}.{pj.num}'))
mb.sort()
res['mask_web_lt_0.15'] = mb
res['mask_web_counts'] = {th: sum(1 for x in mb if x[0] < th) for th in (0.05, 0.08, 0.1, 0.12, 0.15)}
res['mask_web_by_ref_lt_0.1'] = dict(collections.Counter('-'.join(sorted({x[2].split('.')[0], x[3].split('.')[0]})) for x in mb if x[0] < 0.1))
res['mask_web_by_ref_lt_0.15'] = dict(collections.Counter('-'.join(sorted({x[2].split('.')[0], x[3].split('.')[0]})) for x in mb))

# 5. pad (SMD lead) to hole: via drill and NPTH holes vs pads
holes = [(Point(v['x'], v['y']).buffer(v['drill'] / 2, 16), 'via', v['net']) for v in b.vias]
holes += [(Point(p.x, p.y).buffer(p.drill / 2, 16), f'NPTH {p.ref}', None) for p in b.pads if p.kind == 'np_thru_hole']
ph = []
for p in b.pads:
    if not pad_layers(p) or p.kind == 'np_thru_hole':
        continue
    g = pad_shape(p)
    for h, kind, net in holes:
        d = g.distance(h)
        if d < 0.3:
            ph.append((round(d, 3), f'{p.ref}.{p.num}', p.net, kind, net))
ph.sort()
res['pad_hole_lt_0.3'] = ph
res['pad_hole_counts'] = {th: sum(1 for x in ph if x[0] < th) for th in (0.15, 0.2, 0.25, 0.3)}
# via ring: annular ring and via to via
res['via'] = dict(drill=sorted({v['drill'] for v in b.vias}), dia=sorted({v['d'] for v in b.vias}), count=len(b.vias))

json.dump(res, open(os.path.join(out, 'dfm_measures.json'), 'w'), indent=1, default=str)
print(json.dumps({k: v for k, v in res.items() if k.endswith('counts') or k in ('track_width_hist', 'narrow_tracks_0.10', 'narrow_tracks_by_layer', 'via', 'mask_web_by_ref_lt_0.1', 'pad_pad_by_ref_lt_0.2')}, indent=1, default=str))
print('pad-edge <0.5:', res['pad_edge_lt'][0.5])
print('npth-edge:', res['npth_edge'])
print('pad-hole <0.3:', ph[:40])
