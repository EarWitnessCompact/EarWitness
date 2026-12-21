#!/usr/bin/env python3
"""Minimal reader for KiCad 10 .kicad_pcb files (no pcbnew needed).

Gives footprints (ref, value, side, position, rotation), pads in board
coordinates (mm, y down) with their net, tracks, vias, arcs and zone fills.
Used by the Earwitness compact verification scripts (2026-12-21).
"""
import math
import re

_tok = re.compile(r'\(|\)|"(?:[^"\\]|\\.)*"|[^\s()"]+')


def parse_sexpr(text):
    stack, cur = [], []
    for m in _tok.finditer(text):
        t = m.group(0)
        if t == '(':
            stack.append(cur)
            cur = []
        elif t == ')':
            done = cur
            cur = stack.pop()
            cur.append(done)
        else:
            if t[0] == '"':
                t = t[1:-1].replace('\\"', '"')
            cur.append(t)
    return cur[0]


def find(node, key):
    for c in node:
        if isinstance(c, list) and c and c[0] == key:
            return c
    return None


def findall(node, key):
    return [c for c in node if isinstance(c, list) and c and c[0] == key]


def rot(x, y, deg):
    a = math.radians(deg)
    # KiCad: positive angle = counter-clockwise on screen (y down) -> use -a
    c, s = math.cos(a), math.sin(a)
    return x * c + y * s, -x * s + y * c


class Pad:
    def __init__(self, ref, num, x, y, w, h, angle, shape, layers, net, kind, drill):
        self.ref, self.num, self.x, self.y = ref, num, x, y
        self.w, self.h, self.angle, self.shape = w, h, angle, shape
        self.layers, self.net, self.kind, self.drill = layers, net, kind, drill

    def __repr__(self):
        return f"{self.ref}.{self.num}@({self.x:.3f},{self.y:.3f}) {self.net}"


class Footprint:
    pass


class Board:
    def __init__(self, path):
        self.tree = parse_sexpr(open(path, encoding="utf-8").read())
        self.nets = {}
        for n in findall(self.tree, 'net'):
            if len(n) >= 3:
                self.nets[n[1]] = n[2]
        self.footprints = []
        self.pads = []
        for f in findall(self.tree, 'footprint'):
            fp = Footprint()
            fp.lib = f[1]
            fp.layer = find(f, 'layer')[1]
            at = find(f, 'at')
            fp.x, fp.y = float(at[1]), float(at[2])
            fp.rot = float(at[3]) if len(at) > 3 else 0.0
            fp.props = {p[1]: p[2] for p in findall(f, 'property')}
            fp.ref = fp.props.get('Reference')
            fp.value = fp.props.get('Value')
            attr = find(f, 'attr')
            fp.attr = attr[1:] if attr else []
            fp.dnp = 'dnp' in fp.attr
            fp.side = 'B' if fp.layer == 'B.Cu' else 'F'
            fp.pads = []
            fp.graphics = f
            for p in findall(f, 'pad'):
                num, kind, shape = p[1], p[2], p[3]
                pat = find(p, 'at')
                px, py = float(pat[1]), float(pat[2])
                pang = float(pat[3]) if len(pat) > 3 else 0.0
                sz = find(p, 'size')
                w, h = float(sz[1]), float(sz[2])
                layers = find(p, 'layers')[1:]
                net = find(p, 'net')
                netname = None
                if net:
                    netname = net[2] if len(net) > 2 else self.nets.get(net[1], net[1])
                dr = find(p, 'drill')
                drill = None
                if dr:
                    vals = [v for v in dr[1:] if not isinstance(v, list) and v != 'oval']
                    drill = float(vals[0]) if vals else None
                # pad position: footprint rotation applies, side B is already
                # mirrored in the file (pad coords stored as placed)
                dx, dy = rot(px, py, fp.rot)
                pad = Pad(fp.ref, num, fp.x + dx, fp.y + dy, w, h, pang, shape,
                          layers, netname, kind, drill)
                pad.fp = fp
                pad.node = p
                rr = find(p, 'roundrect_rratio')
                pad.rratio = float(rr[1]) if rr else 0.0
                fp.pads.append(pad)
                self.pads.append(pad)
            self.footprints.append(fp)
        self.tracks = []
        for s in findall(self.tree, 'segment'):
            st, en = find(s, 'start'), find(s, 'end')
            net = find(s, 'net')
            self.tracks.append(dict(a=(float(st[1]), float(st[2])), b=(float(en[1]), float(en[2])),
                                    w=float(find(s, 'width')[1]), layer=find(s, 'layer')[1],
                                    net=self._netname(net)))
        self.arcs = []
        for s in findall(self.tree, 'arc'):
            st, md, en = find(s, 'start'), find(s, 'mid'), find(s, 'end')
            self.arcs.append(dict(a=(float(st[1]), float(st[2])), m=(float(md[1]), float(md[2])),
                                  b=(float(en[1]), float(en[2])), w=float(find(s, 'width')[1]),
                                  layer=find(s, 'layer')[1], net=self._netname(find(s, 'net'))))
        self.vias = []
        for v in findall(self.tree, 'via'):
            at = find(v, 'at')
            self.vias.append(dict(x=float(at[1]), y=float(at[2]), d=float(find(v, 'size')[1]),
                                  drill=float(find(v, 'drill')[1]),
                                  layers=find(v, 'layers')[1:], net=self._netname(find(v, 'net'))))
        self.zones = []
        for z in findall(self.tree, 'zone'):
            net = find(z, 'net_name')
            netname = net[1] if net else self._netname(find(z, 'net'))
            lay = find(z, 'layer')
            lays = find(z, 'layers')
            keep = find(z, 'keepout') is not None
            fills = []
            for fp_ in findall(z, 'filled_polygon'):
                layer = find(fp_, 'layer')[1]
                pts = [(float(q[1]), float(q[2])) for q in find(fp_, 'pts') if isinstance(q, list) and q[0] == 'xy']
                fills.append((layer, pts))
            outline = []
            pol = find(z, 'polygon')
            if pol:
                outline = [(float(q[1]), float(q[2])) for q in find(pol, 'pts') if isinstance(q, list) and q[0] == 'xy']
            self.zones.append(dict(net=netname, layer=lay[1] if lay else None,
                                   layers=lays[1:] if lays else None, keepout=keep,
                                   name=(find(z, 'name') or [None, None])[1],
                                   fills=fills, outline=outline))

    def _netname(self, net):
        if not net:
            return None
        if len(net) > 2:
            return net[2]
        return self.nets.get(net[1], net[1])

    def fp(self, ref):
        for f in self.footprints:
            if f.ref == ref:
                return f
        raise KeyError(ref)


if __name__ == '__main__':
    import sys
    b = Board(sys.argv[1])
    print(len(b.footprints), 'footprints', len(b.pads), 'pads', len(b.tracks), 'tracks',
          len(b.arcs), 'arcs', len(b.vias), 'vias', len(b.zones), 'zones')
