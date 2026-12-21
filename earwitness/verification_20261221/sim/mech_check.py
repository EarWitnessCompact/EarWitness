#!/usr/bin/env python3
"""Earwitness compact mechanical interference check: board parts + cell vs. the case STL (2026-12-21).

Frame: docs/src/concepts.py (origin case centre, z = 0 at the board's back face,
board front face z = 0.8). The STL files are in print orientation; they are put
back into the assembly frame with the inverse of the transforms in concepts.py.

Part outlines: Fab-layer body outline of each footprint when present, else the
pad extent. Heights: table HEIGHT (source tags inside). For each part box, points
on a 0.1 mm grid are tested for being inside a case part (interference), and the
smallest distance from the box surface to the case surface is reported (clearance).
Run:  python mech_check.py  -> out/mech_check.md
"""
import math
import sys
import os
import numpy as np
import trimesh

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'scripts'))
import kpcb  # noqa: E402

ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
PCB = os.path.join(ROOT, 'earwitness/hw/pcb/earwitness.kicad_pcb')
STL = os.path.join(ROOT, 'docs/stl')
BOARD_T = 0.8

# heights above the copper surface, mm
HEIGHT = {
    'U1': (1.85, '[D] concepts.py / earwitness_circuit 4.4'),
    'J1': (1.42, '[D] concepts.py (Molex 104031 公称)'),
    'MK1': (0.98, '[D] concepts.py (T3902 公称)'), 'MK2': (0.98, '[D] 同左'),
    'U7': (0.80, '[A] WSON-8 4x4 最大値の一般値'),
    'SW1': (1.60, '[A] EVQPUC の高さ（データシート未再確認）'),
    'D2': (1.10, '[A] SC-70 最大'),
    'U3': (0.60, '[A] SOT-563 最大'),
    'Y1': (0.60, '[A] 2012 水晶'),
    'U2': (0.625, '[A] DSBGA'), 'U4': (0.50, '[A]'), 'U5': (0.50, '[A]'), 'U6': (0.50, '[A]'),
    'U5L': (0.40, '[A] X2SON（DNP）'),
    'TP': (0.05, '[D] パッド'),
    'J2': (2.23, '[N] Amphenol 12401948 図面: 基板上 2.23 / 基板下 1.23（中実装、z −0.43..3.03）'),
    'J3': (1.65, '[A] Pico-EZmate 嵌合高さ（Molex 図面 未照合）'),
}
MIDMOUNT = {'J2': (-0.43, 3.03)}   # z range of mid-mount parts (through the board)
LIB_HEIGHT = {'C_0402': 0.60, 'R_0402': 0.40, 'C_0603': 0.95, 'L_0603': 1.00, 'LED_0402': 0.50,
              'D_SOD-882': 0.50, 'Fuse_0603': 0.50}
BATT_SOLDER = 0.6   # [A] tab solder blob height on BT pads


def part_height(fp):
    if fp.ref in HEIGHT:
        return HEIGHT[fp.ref][0]
    for k, v in LIB_HEIGHT.items():
        if k in fp.lib:
            return v
    return 1.0


def fab_bbox(fp):
    """Body outline from *.Fab graphics in footprint coordinates, rotated to board coords."""
    pts = []
    for g in fp.graphics:
        if not (isinstance(g, list) and g and g[0] in ('fp_line', 'fp_rect', 'fp_poly', 'fp_circle')):
            continue
        lay = kpcb.find(g, 'layer')
        if not lay or not lay[1].endswith('Fab'):
            continue
        if g[0] == 'fp_poly':
            p = kpcb.find(g, 'pts')
            pts += [(float(q[1]), float(q[2])) for q in p if isinstance(q, list) and q[0] == 'xy']
        elif g[0] == 'fp_circle':
            c, e = kpcb.find(g, 'center'), kpcb.find(g, 'end')
            r = math.hypot(float(e[1]) - float(c[1]), float(e[2]) - float(c[2]))
            pts += [(float(c[1]) + dx * r, float(c[2]) + dy * r) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))]
        else:
            s, e = kpcb.find(g, 'start'), kpcb.find(g, 'end')
            pts += [(float(s[1]), float(s[2])), (float(e[1]), float(e[2]))]
    if not pts:
        return None
    out = [kpcb.rot(x, y, fp.rot) for x, y in pts]
    xs = [fp.x + p[0] for p in out]
    ys = [fp.y + p[1] for p in out]
    return min(xs), max(xs), min(ys), max(ys)


def pad_bbox(fp):
    xs, ys = [], []
    for p in fp.pads:
        r = max(p.w, p.h) / 2
        xs += [p.x - r, p.x + r]; ys += [p.y - r, p.y + r]
    return min(xs), max(xs), min(ys), max(ys)


def to_local(antenna_up):
    if antenna_up:
        return lambda bx, by: (bx - 16.5, 16.5 - by)
    return lambda bx, by: (16.5 - bx, by - 16.5)


def load_case(concept, name):
    files = {'A': 'A_clip', 'B': 'B_tag', 'C': 'C_pocket', 'D': 'D_badge'}
    m = trimesh.load(os.path.join(STL, f'earwitness_compact_{files[concept]}_{name}.stl'))
    v = m.vertices.copy()
    if name == 'back_shell':
        v[:, 2] -= 8.1
    elif name == 'front_cover':
        zmax_orig = m.bounds[1][2] - 1.2       # the lip bottom (-1.2) maps to the STL top
        v[:, 1] = -v[:, 1]
        v[:, 2] = zmax_orig - v[:, 2]
        m = trimesh.Trimesh(v, m.faces, process=False)   # (x,-y,-z) is a rotation: winding unchanged
        return m
    return trimesh.Trimesh(v, m.faces, process=False)


def boxes(concept_up):
    b = kpcb.Board(PCB)
    L = to_local(concept_up)
    out = []
    for fp in b.footprints:
        bb = fab_bbox(fp) or pad_bbox(fp)
        h = part_height(fp)
        x0, y0 = L(bb[0], bb[2]); x1, y1 = L(bb[1], bb[3])
        if fp.ref in MIDMOUNT:
            z0, z1 = MIDMOUNT[fp.ref]
        elif fp.side == 'F':
            z0, z1 = BOARD_T, BOARD_T + h
        else:
            z0, z1 = -h, 0.0
        if fp.ref == 'J2':
            # Amphenol 12401948 rev B: shell 9.58 (+0.15) x 3.46, rear body 10.22 wide
            # (z 0.8..2.2 [A], read off the rear view), side legs 11.84 wide (z 0.8..1.3 [A]);
            # the shell runs from the mouth (board x -2.10) to the rear (x 8.97)
            yc = (bb[2] + bb[3]) / 2
            for name, bx0, hw, za, zb in (('J2', -2.10, 4.865, -0.43, 3.03), ('J2 rear', 2.39, 5.11, 0.8, 2.2),
                                          ('J2 legs', 2.39, 5.92, 0.8, 1.3)):
                xa, ya = L(bx0, yc - hw); xb, yb = L(8.97, yc + hw)
                out.append((name, (min(xa, xb), max(xa, xb), min(ya, yb), max(ya, yb), za, zb), fp.dnp))
            continue
        out.append((fp.ref, (min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), z0, z1), fp.dnp))
    return out


def extra_boxes(up, cell_dims=(31.0, 20.5, 4.3), swell=0.0, cell_xy=(1.0, 5.5)):
    # EEMB LP402030 at its maximum size, in the rib window x 1.0..32.0, y 5.5..26.5
    L = to_local(up)
    cx0, cy0 = cell_xy
    w, h, t = cell_dims
    x0, y0 = L(cx0, cy0); x1, y1 = L(cx0 + w, cy0 + h)
    cell = ('cell', (min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), -6.6, -6.6 + t + swell), False)
    # the board itself (R3 corners applied in check())
    brd = ('board', (-16.5, 16.5, -16.5, 16.5, 0.0, BOARD_T), False)
    return [cell, brd]


def grid_points(bx, step=0.15):
    """Grid that includes the box faces (inset 1 um), so clearances are exact at the faces."""
    x0, x1, y0, y1, z0, z1 = bx
    e = 1e-3
    ax = [np.linspace(a + e, b - e, max(2, int(math.ceil((b - a) / step)) + 1)) for a, b in ((x0, x1), (y0, y1), (z0, z1))]
    X, Y, Z = np.meshgrid(*ax, indexing='ij')
    return np.c_[X.ravel(), Y.ravel(), Z.ravel()]


def check(concept, up, parts, label=''):
    meshes = {n: load_case(concept, n) for n in ('back_shell', 'front_cover')}
    pq = {n: trimesh.proximity.ProximityQuery(m) for n, m in meshes.items()}
    rows = []
    for ref, bx, dnp in parts:
        pts = grid_points(bx)
        if ref == 'board':   # outline 33 x 33 with R3.0 corners (gen_pcb.py)
            ax, ay = np.abs(pts[:, 0]), np.abs(pts[:, 1]); c = 16.5 - 3.0
            pts = pts[~((ax > c) & (ay > c) & ((ax - c) ** 2 + (ay - c) ** 2 > 9.0))]
        if len(pts) > 12000:   # keep all face points, thin the interior
            x0, x1, y0, y1, z0, z1 = bx
            face = (np.isclose(pts[:, 0], x0 + 1e-3) | np.isclose(pts[:, 0], x1 - 1e-3) | np.isclose(pts[:, 1], y0 + 1e-3)
                    | np.isclose(pts[:, 1], y1 - 1e-3) | np.isclose(pts[:, 2], z0 + 1e-3) | np.isclose(pts[:, 2], z1 - 1e-3))
            inner = np.flatnonzero(~face)
            pick = np.random.default_rng(0).choice(inner, min(len(inner), 6000), replace=False)
            pts = np.r_[pts[face], pts[pick]]
        worst = None
        for n, m in meshes.items():
            sd = pq[n].signed_distance(pts)   # >0 inside the mesh
            inside = (sd > 1e-3).sum()
            depth = sd.max()
            if worst is None or depth > worst[2]:
                worst = (n, inside, depth)
        rows.append((ref, bx, dnp, worst))
    return rows


def main(outdir):
    lines = ['# 機械干渉の確認（sim/mech_check.py の出力）', '',
             '座標: docs/src/concepts.py の組立座標（ケース中心、基板裏面 z=0、基板表面 z=0.8）。',
             '判定量: 部品箱内の点（0.15 mm 以下の格子。箱の 6 面は必ず含める。大きな部品は内部点を 6000 点に間引く）がケース部品の内側に入る深さ。負の値は最小すき間（mm）。', '']
    concepts = {'A': False, 'B': True, 'C': True, 'D': True}
    summary = []
    for c, up in concepts.items():
        parts = boxes(up) + extra_boxes(up)
        rows = check(c, up, parts)
        lines.append(f'## 案 {c}')
        lines.append('')
        lines.append('| 部品 | 箱 x0..x1, y0..y1, z0..z1 [mm] | 最も近いケース部品 | 侵入点数 | 侵入深さ(+)/すき間(−) [mm] | 判定 |')
        lines.append('|---|---|---|---:|---:|---|')
        for ref, bx, dnp, (n, inside, depth) in sorted(rows, key=lambda r: -r[3][2]):
            verdict = '干渉' if depth > 0.02 else ('接触（0.02 mm 以内）' if depth > -0.02 else ('すき間 0.2 mm 未満' if depth > -0.2 else 'OK'))
            box = ', '.join(f'{v:.2f}' for v in bx)
            lines.append(f'| {ref}{" (DNP)" if dnp else ""} | {box} | {n} | {inside} | {depth:+.3f} | {verdict} |')
            if verdict != 'OK':
                summary.append((c, ref, n, depth, verdict))
        lines.append('')
    # cell tolerance / swelling, concept A (all concepts share the cavity)
    lines.append('## 電池の寸法公差と膨張（案 A、ケース部品と基板裏面部品に対して）')
    lines.append('')
    lines.append('| 条件 | 電池 箱 | 最も近いケース部品 | 侵入深さ(+)/すき間(−) | 基板裏面部品との最小 z すき間 |')
    lines.append('|---|---|---|---:|---|')
    up = False
    back = [p for p in boxes(up) if p[1][4] < 0.0 and p[0] not in ('TP',)]
    for label, dims, swell, xy in (
        ('LP402030 公称 30×20×4.0（窓の中央）', (30.0, 20.0, 4.0), 0.0, (1.5, 6.0)),
        ('LP402030 最大 31×20.5×4.3', (31.0, 20.5, 4.3), 0.0, (1.0, 5.5)),
        ('最大＋膨張 +8 %（+0.34 mm）', (31.0, 20.5, 4.3), 0.34, (1.0, 5.5)),
        ('最大＋膨張 +10 %（+0.43 mm）', (31.0, 20.5, 4.3), 0.43, (1.0, 5.5)),
        ('最大、リブの片側に寄せた場合（y +0.5）', (31.0, 20.5, 4.3), 0.0, (1.0, 6.0)),
    ):
        cell = extra_boxes(up, dims, swell, xy)[0]
        r = check('A', up, [cell])[0]
        cb = cell[1]
        gaps = []
        for ref, bx, dnp in back:
            ov = not (bx[1] <= cb[0] or bx[0] >= cb[1] or bx[3] <= cb[2] or bx[2] >= cb[3])
            if ov:
                gaps.append((bx[4] - cb[5], ref))
        gaps.sort()
        g = ', '.join(f'{ref} {gz:+.2f}' for gz, ref in gaps[:4])
        lines.append(f'| {label} | {", ".join(f"{v:.2f}" for v in cb)} | {r[3][0]} | {r[3][2]:+.3f} | {g} |')
    lines.append('')
    lines.append('「基板裏面部品との最小 z すき間」: 平面で電池と重なる裏面部品の下端と電池上面の差（負なら干渉）。'
                 '電池上面は z = −6.6 + 電池厚（LP402030 最大で −2.3）。熱パッド（RT1 上）は意図した接触なので除外していない — RT1 の行は熱パッドの圧縮代を示す。')
    lines.append('')
    lines.append('## 要注意の一覧')
    lines.append('')
    for s in summary:
        lines.append(f'- 案 {s[0]}: {s[1]} ↔ {s[2]}: {s[3]:+.3f} mm（{s[4]}）')
    lines.append('')
    lines.append('部品高さの出典: ' + '; '.join(f'{k} {v[0]} {v[1]}' for k, v in HEIGHT.items()) +
                 f'; 汎用: {LIB_HEIGHT} [A]')
    open(os.path.join(outdir, 'mech_check.md'), 'w').write('\n'.join(lines) + '\n')
    print('\n'.join(lines))


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'out'))
