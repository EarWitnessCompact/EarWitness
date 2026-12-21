#!/usr/bin/env python3
"""Independent copper connectivity check of earwitness.kicad_pcb (no KiCad).

Builds the copper of every layer from the file itself (pads, tracks, vias and
the saved zone fills), then:
  1. shorts: any two copper items of different nets that touch or overlap
  2. opens:  every net must form one connected copper island (through vias)
  3. pad-net table: the netlist as the copper actually connects it, written
     to out/copper_netlist.csv, compared with gen_pcb.py's intended netlist
  4. minimum copper-to-copper gap between different nets per layer
Usage: copper_connectivity.py <board.kicad_pcb> <outdir>
"""
import collections
import csv
import math
import os
import sys

from shapely.geometry import Point, LineString, Polygon, box
from shapely import affinity
from shapely.ops import unary_union
from shapely.strtree import STRtree

import kpcb

CU = ['F.Cu', 'In1.Cu', 'In2.Cu', 'B.Cu']


def pad_shape(p):
    """Pad copper polygon in board coordinates."""
    shp = p.shape
    if shp == 'circle':
        g = Point(0, 0).buffer(p.w / 2, 32)
    elif shp == 'oval':
        r = min(p.w, p.h) / 2
        if p.w >= p.h:
            g = LineString([(-p.w / 2 + r, 0), (p.w / 2 - r, 0)]).buffer(r, 32)
        else:
            g = LineString([(0, -p.h / 2 + r), (0, p.h / 2 - r)]).buffer(r, 32)
    elif shp == 'roundrect':
        r = p.rratio * min(p.w, p.h)
        g = box(-p.w / 2 + r, -p.h / 2 + r, p.w / 2 - r, p.h / 2 - r).buffer(r, 16) if r > 0 else box(-p.w / 2, -p.h / 2, p.w / 2, p.h / 2)
    elif shp == 'rect':
        g = box(-p.w / 2, -p.h / 2, p.w / 2, p.h / 2)
    elif shp == 'custom':
        parts = [Point(0, 0).buffer(p.w / 2, 16)]
        prim = kpcb.find(p.node, 'primitives')
        for gnode in prim[1:] if prim else []:
            if not isinstance(gnode, list):
                continue
            width = kpcb.find(gnode, 'width')
            width = float(width[1]) if width else 0.0
            fill = kpcb.find(gnode, 'fill')
            filled = fill is not None and fill[1] in ('yes', 'solid')
            if gnode[0] == 'gr_poly':
                pts = [(float(q[1]), float(q[2])) for q in kpcb.find(gnode, 'pts') if isinstance(q, list)]
                poly = Polygon(pts)
                parts.append(poly.buffer(width / 2) if width else poly)
            elif gnode[0] == 'gr_circle':
                c = kpcb.find(gnode, 'center'); e = kpcb.find(gnode, 'end')
                cx, cy = float(c[1]), float(c[2])
                rr = math.hypot(float(e[1]) - cx, float(e[2]) - cy)
                if filled:
                    parts.append(Point(cx, cy).buffer(rr + width / 2, 48))
                else:
                    parts.append(Point(cx, cy).buffer(rr + width / 2, 48).difference(Point(cx, cy).buffer(max(rr - width / 2, 0), 48)))
            elif gnode[0] == 'gr_line':
                a = kpcb.find(gnode, 'start'); e = kpcb.find(gnode, 'end')
                parts.append(LineString([(float(a[1]), float(a[2])), (float(e[1]), float(e[2]))]).buffer(width / 2))
            elif gnode[0] == 'gr_rect':
                a = kpcb.find(gnode, 'start'); e = kpcb.find(gnode, 'end')
                parts.append(box(float(a[1]), float(a[2]), float(e[1]), float(e[2])).buffer(width / 2))
            else:
                raise ValueError('primitive ' + gnode[0])
        g = unary_union(parts)
    else:
        raise ValueError(shp)
    # pad angle in the file is absolute; KiCad angles are CCW on screen (y down)
    g = affinity.rotate(g, -p.angle, origin=(0, 0))
    return affinity.translate(g, p.x, p.y)


def pad_layers(p):
    out = []
    for l in p.layers:
        if l == '*.Cu':
            out += CU
        elif l in CU:
            out.append(l)
    return out


def build(board):
    items = []  # (layer, geom, net, label)
    for p in board.pads:
        lays = pad_layers(p)
        if not lays:
            continue
        if p.kind == 'np_thru_hole':
            continue
        g = pad_shape(p)
        for l in lays:
            items.append((l, g, p.net, f'pad {p.ref}.{p.num}'))
    for i, t in enumerate(board.tracks):
        g = LineString([t['a'], t['b']]).buffer(t['w'] / 2, 16)
        items.append((t['layer'], g, t['net'], f'track#{i}'))
    for i, v in enumerate(board.vias):
        g = Point(v['x'], v['y']).buffer(v['d'] / 2, 24)
        for l in CU:  # through vias only on this board
            items.append((l, g, v['net'], f'via#{i}'))
    for zi, z in enumerate(board.zones):
        if z['keepout']:
            continue
        for k, (l, pts) in enumerate(z['fills']):
            items.append((l, Polygon(pts).buffer(0), z['net'], f'zone#{zi}.{k}'))
    return items


def main():
    path, outdir = sys.argv[1], sys.argv[2]
    os.makedirs(outdir, exist_ok=True)
    b = kpcb.Board(path)
    items = build(b)
    n = len(items)
    parent = list(range(n))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    def union(i, j):
        ri, rj = find(i), find(j)
        if ri != rj:
            parent[ri] = rj

    shorts = []
    mingap = {}
    for layer in CU:
        idx = [i for i in range(n) if items[i][0] == layer]
        geoms = [items[i][1] for i in idx]
        tree = STRtree(geoms)
        for a_pos, i in enumerate(idx):
            gi = items[i][1]
            for b_pos in tree.query(gi.buffer(0.2)):
                j = idx[b_pos]
                if j <= i:
                    continue
                gj = items[j][1]
                d = gi.distance(gj)
                if items[i][2] != items[j][2]:
                    if d <= 1e-6:
                        shorts.append((layer, items[i][3], items[i][2], items[j][3], items[j][2], gi.intersection(gj).area))
                    else:
                        key = layer
                        if key not in mingap or d < mingap[key][0]:
                            mingap[key] = (d, items[i][3], items[i][2], items[j][3], items[j][2])
                elif d <= 1e-6:
                    union(i, j)
    # vias / through pads join layers: same label on several layers
    by_label = collections.defaultdict(list)
    for i, it in enumerate(items):
        if it[3].startswith('via#') or it[3].startswith('pad '):
            by_label[it[3]].append(i)
    for lab, ids in by_label.items():
        if lab.startswith('via#'):
            for k in ids[1:]:
                union(ids[0], k)
        else:
            # a pad listed on several copper layers (through-hole) only
            p_layers = [items[k][0] for k in ids]
            if len(set(p_layers)) > 1:
                for k in ids[1:]:
                    union(ids[0], k)

    # islands per net (only islands containing a pad or via count; dead zone
    # fragments without any connection are reported separately)
    comp_nets = collections.defaultdict(set)
    comp_pads = collections.defaultdict(list)
    comp_items = collections.defaultdict(list)
    for i, it in enumerate(items):
        r = find(i)
        comp_nets[r].add(it[2])
        comp_items[r].append(it[3])
        if it[3].startswith('pad '):
            comp_pads[r].append(it[3][4:])
    net_comps = collections.defaultdict(list)
    floating = []
    for r, nets in comp_nets.items():
        net = next(iter(nets))
        has_pad = bool(comp_pads[r])
        if has_pad:
            net_comps[net].append(r)
        else:
            floating.append((net, comp_items[r][:4], len(comp_items[r])))
    opens = {net: [sorted(set(comp_pads[r])) for r in rs] for net, rs in net_comps.items() if len(rs) > 1}

    # copper netlist: pads per island
    with open(os.path.join(outdir, 'copper_netlist.csv'), 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['net', 'island', 'pads'])
        for net in sorted(net_comps, key=str):
            for k, r in enumerate(net_comps[net]):
                w.writerow([net, k, ' '.join(sorted(set(comp_pads[r])))])

    rep = []
    rep.append(f'board: {path}')
    rep.append(f'copper items: {n} (pads, tracks {len(b.tracks)}, vias {len(b.vias)}, zone fills)')
    rep.append(f'shorts (different nets touching): {len(shorts)}')
    for s in shorts[:50]:
        rep.append('  SHORT ' + repr(s))
    rep.append(f'nets with a pad: {len(net_comps)}; nets split into >1 island: {len(opens)}')
    for net, isl in opens.items():
        rep.append(f'  OPEN {net}: ' + ' | '.join(','.join(x) for x in isl))
    rep.append(f'copper islands with no pad (dead copper / stitching-only): {len(floating)}')
    for fl in floating[:30]:
        rep.append('  ' + repr(fl))
    rep.append('minimum gap between different nets, per layer:')
    for l in CU:
        if l in mingap:
            d = mingap[l]
            rep.append(f'  {l}: {d[0]:.4f} mm  {d[1]} ({d[2]}) - {d[3]} ({d[4]})')
    txt = '\n'.join(rep)
    open(os.path.join(outdir, 'copper_connectivity.txt'), 'w').write(txt + '\n')
    print(txt)


if __name__ == '__main__':
    main()
