#!/usr/bin/env python3
"""Earwitness compact signal-integrity desk check (2026-12-21).

1. Track length per signal net and electrical length vs. rise time (lumped or not).
2. Reference-plane continuity: for every signal segment on F.Cu the reference is the
   In1.Cu GND fill; on B.Cu it is the In2.Cu +3V3 fill. Points every 0.05 mm along
   the segment centre line are tested against the filled polygons; runs not over
   the plane are reported (the "plane split" a return current must go around).
Run:  python si_check.py -> out/si_check.md
"""
import math
import os
import sys
from collections import defaultdict
from shapely.geometry import Polygon, Point
from shapely.ops import unary_union
from shapely.prepared import prep

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'scripts'))
import kpcb  # noqa: E402

PCB = os.path.abspath(os.path.join(HERE, '..', '..', 'hw', 'pcb', 'earwitness.kicad_pcb'))
TPD_PS_PER_MM = 6.0     # [A] outer-layer microstrip on FR4 (er_eff ~3.2); inner ~7.0
GROUPS = {
    'microSD (SPI4, 24 MHz 指定)': ['SD_SCK_MCU', 'SD_SCK', 'SD_MOSI', 'SD_MISO', 'SD_CS'],
    'NOR (SPI3, DT 240 MHz → SPIM3 上限 32 MHz)': ['NOR_SCK', 'NOR_MOSI', 'NOR_MISO', 'NOR_CS', 'NOR_WP', 'NOR_HOLD'],
    'PDM (1.28 MHz)': ['PDM_CLK', 'PDM_DIN'],
    'USB FS (12 Mbit/s)': ['USB_DP', 'USB_DM', 'USB_DP_C', 'USB_DM_C'],
    'SWD / UART': ['SWCLK', 'SWDIO', 'UART_TX', 'UART_RX', 'RESET'],
}
POWER = {'GND', '+3V3', '+3V3_SD', '+3V3_MIC', '+3V3_FLASH', 'VBAT', 'VBUS', 'VBUS_IN', 'VBUS_MCU', 'SW',
         'DCC', 'DCCD', 'DECD', 'DECR'}
# rise times assumed for the edge (10-90 %) [A]: nRF5340 GPIO standard drive into ~15 pF
TR_NS = {'microSD (SPI4, 24 MHz 指定)': 3.0, 'NOR (SPI3, DT 240 MHz → SPIM3 上限 32 MHz)': 3.0,
         'PDM (1.28 MHz)': 5.0, 'USB FS (12 Mbit/s)': 4.0, 'SWD / UART': 5.0}


def planes(b):
    out = {}
    for z in b.zones:
        if z['keepout'] or not z['fills']:
            continue
        polys = [Polygon(pts) for (lay, pts) in z['fills'] if len(pts) >= 3]
        u = unary_union([p.buffer(0) for p in polys])
        out[(z['layer'], z['net'])] = u
    return out


def main(outdir):
    b = kpcb.Board(PCB)
    pl = planes(b)
    ref = {'F.Cu': pl.get(('In1.Cu', 'GND')), 'B.Cu': pl.get(('In2.Cu', '+3V3'))}
    refp = {k: prep(v) for k, v in ref.items() if v is not None}
    length = defaultdict(float)
    vias = defaultdict(int)
    gaps = defaultdict(list)   # net -> (run length, layer, start xy)
    for v in b.vias:
        vias[v['net']] += 1
    for t in b.tracks:
        n = t['net']
        L = math.dist(t['a'], t['b'])
        length[n] += L
        if n in POWER or t['layer'] not in refp:
            continue
        steps = max(1, int(L / 0.05))
        run, start = 0.0, None
        for i in range(steps + 1):
            f = i / steps
            x = t['a'][0] + (t['b'][0] - t['a'][0]) * f
            y = t['a'][1] + (t['b'][1] - t['a'][1]) * f
            over = refp[t['layer']].contains(Point(x, y))
            if not over:
                if start is None:
                    start = (x, y)
                run += L / steps
            elif start is not None:
                gaps[n].append((run, t['layer'], start)); run, start = 0.0, None
        if start is not None:
            gaps[n].append((run, t['layer'], start))
    lines = ['# 信号品質の机上確認（sim/si_check.py の出力）', '',
             f'電気長: {TPD_PS_PER_MM} ps/mm を仮定 [A]。臨界長 = 立ち上がり時間 / (2 × 伝搬遅延)。'
             '臨界長に対し配線長が 1/6 未満なら集中定数として扱える（反射は無視できる）目安。', '',
             '参照面: F.Cu の配線 → In1.Cu の GND 塗り、B.Cu の配線 → In2.Cu の +3V3 塗り。In1/In2 上の配線は対象外（両側に面がある）。', '']
    lines.append('## 1. 配線長と電気長')
    lines.append('')
    lines.append('| 群 | ネット | 配線長 [mm] | ビア | 片道遅延 [ps] | 立ち上がり [ns]（仮定） | 臨界長 [mm] | 比 | 判定 |')
    lines.append('|---|---|---:|---:|---:|---:|---:|---:|---|')
    for g, nets in GROUPS.items():
        for n in nets:
            L = length.get(n, 0.0)
            tr = TR_NS[g]
            crit = tr * 1000 / (2 * TPD_PS_PER_MM)
            r = L / crit
            lines.append(f'| {g} | {n} | {L:.1f} | {vias.get(n, 0)} | {L*TPD_PS_PER_MM:.0f} | {tr} | {crit:.0f} | {r:.2f} | {"集中定数で可" if r < 1/6 else "要注意"} |')
    lines.append('')
    sd = [length[n] for n in GROUPS['microSD (SPI4, 24 MHz 指定)']]
    lines.append(f'SD の SCK（MCU 側 + R16 後）合計 {length["SD_SCK_MCU"] + length["SD_SCK"]:.1f} mm、MOSI {length["SD_MOSI"]:.1f} mm、MISO {length["SD_MISO"]:.1f} mm。'
                 f'24 MHz の半周期 20.8 ns に対し、配線遅延は {max(sd)*TPD_PS_PER_MM/1000:.2f} ns 以下。')
    lines.append('')
    lines.append('## 2. 参照面の切れ目（信号ネットのみ）')
    lines.append('')
    lines.append('| ネット | 層 | 面の外を通る区間 [mm] | 開始点 (x, y) |')
    lines.append('|---|---|---:|---|')
    allg = []
    for n, gs in gaps.items():
        for run, lay, st in gs:
            if run >= 0.1:
                allg.append((run, n, lay, st))
    for run, n, lay, st in sorted(allg, reverse=True)[:40]:
        lines.append(f'| {n} | {lay} | {run:.2f} | ({st[0]:.2f}, {st[1]:.2f}) |')
    lines.append('')
    mx = max(allg) if allg else (0, '-', '-', (0, 0))
    lines.append(f'最長: {mx[1]}（{mx[2]}）{mx[0]:.2f} mm。0.1 mm 未満の区間（パッド際の離れ）は省略。')
    lines.append('')
    # In1 GND plane: area and largest hole
    g = ref['F.Cu']
    if g is not None:
        brd = Polygon([(0, 0), (33, 0), (33, 33), (0, 33)])
        lines.append(f'In1.Cu GND 塗りの面積: {g.area:.0f} mm²（基板 {brd.area:.0f} mm² の {g.area/brd.area*100:.0f} %、アンテナ禁止域を含む）。')
    p3 = ref['B.Cu']
    if p3 is not None:
        lines.append(f'In2.Cu +3V3 塗りの面積: {p3.area:.0f} mm²。B.Cu の信号は電源面を参照するため、帰路は近くのデカップリング容量経由になる。')
    lines.append('')
    open(os.path.join(outdir, 'si_check.md'), 'w').write('\n'.join(lines) + '\n')
    print('\n'.join(lines))


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'out'))
