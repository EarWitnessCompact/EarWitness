#!/usr/bin/env python3
"""Earwitness compact: acoustic path of the mic ports (lumped model) and thickness stack-up (2026-12-21).

Acoustic path (concepts.py + earwitness.kicad_pcb):
  outside -> cover hole d0.8 x 0.9 mm (+ counterbore d1.6 x 0.3) -> air gap between
  cover inner face (z 2.65) and board front (z 0.8), 1.85 mm high, open to the whole
  front cavity -> board hole d0.6 x 0.8 mm -> T3902 bottom port.
The cover hole and the board hole are on the same axis but nothing seals the 1.85 mm
gap between them, so the front cavity hangs on the path as a side volume.

Lumped elements (impedance analogy, SI units). p_mic / p_out is computed for:
  case 1: as drawn (side volume = front cavity, optionally + back cavity via edge gaps)
  case 2: a gasket ring seals the cover hole to the board around the board hole
2026-12-21 (fix): the cover now has a boss (bore d0.9, z 1.1..2.65) and a 0.5 mm foam ring
  compressed to 0.3 mm between boss and board. Modelled as one d0.9 x 1.85 mm tube; a
  leak of the ring is a radial slit (r 0.45..1.1 mm, height h_leak) into the front cavity.
Run: python acoustic_stack.py -> out/acoustic_stack.md
"""
import math
import os
import sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
RHO, C0, MU = 1.204, 343.0, 1.81e-5


def tube(d, L, flanged_ends=2):
    """inertance and viscous resistance of a short circular tube (Poiseuille, + end correction)."""
    r = d / 2
    a = math.pi * r * r
    leff = L + flanged_ends * 0.85 * r * 0.5 * 2 / 2   # 0.85 r per flanged end
    M = RHO * leff / a
    R = 8 * MU * L / (math.pi * r ** 4)
    return M, R


def response(freqs, V_side, V_mic=1.0e-9, slit=True, bore=None, leak_h=None):
    Mc1, Rc1 = tube(0.8e-3, 0.9e-3)        # cover hole
    Mc2, Rc2 = tube(1.6e-3, 0.3e-3, 1)     # counterbore
    Mb, Rb = tube(0.6e-3, 0.8e-3)          # board hole
    Cs = V_side / (RHO * C0 ** 2)
    Cm = V_mic / (RHO * C0 ** 2)
    # radial slit from the hole edge (r0 0.4 mm) into the 1.85 mm gap, out to ~8 mm
    h, r0, r1 = 1.85e-3, 0.4e-3, 8e-3
    if leak_h:                              # leak under the gasket ring instead of the open gap
        h, r0, r1 = leak_h, 0.45e-3, 1.1e-3
    Ms = RHO / (2 * math.pi * h) * math.log(r1 / r0) if slit else 0.0
    Rs = 6 * MU / (math.pi * h ** 3) * math.log(r1 / r0) if slit else 0.0
    if bore:                                # boss bore + gasket hole, in series with the cover hole
        Mt, Rt = tube(*bore)
        Mc1, Rc1 = Mc1 + Mt, Rc1 + Rt
    out = []
    for f in freqs:
        w = 2 * math.pi * f
        Zin = (Rc1 + Rc2) + 1j * w * (Mc1 + Mc2)
        Zside = Rs + 1j * w * Ms + 1 / (1j * w * Cs) if V_side > 0 else np.inf
        Zmic = Rb + 1j * w * Mb + 1 / (1j * w * Cm)
        Zp = 1 / (1 / Zside + 1 / Zmic) if (V_side > 0 and slit) else Zmic
        pJ = Zp / (Zin + Zp)
        pm = pJ * (1 / (1j * w * Cm)) / Zmic
        out.append(abs(pm))
    return np.array(out)


def stack():
    # (name, nominal, minus, plus, source)
    items = [
        ('前面壁（ケース）', 1.20, 0.10, 0.10, '[D] concepts.py ZF−Z_ROOF; 公差 FDM ±0.1 [A]'),
        ('前面部品（MDBT53-1M）', 1.85, 0.10, 0.10, '[D] 公称; 公差 [A]'),
        ('はんだ厚（モジュール下）', 0.00, 0.00, 0.08, '[A] 0〜0.08'),
        ('基板', 0.80, 0.08, 0.08, '[D] 0.8; 公差 ±10 % [A]'),
        ('裏面すき間（電池上面まで）', 2.60, 0.00, 0.00, '[D] 結果として決まる値（下で評価）'),
        ('電池 EEMB LP402030', 4.00, 0.00, 0.30, '[N] 最大 4.3（EEMB 一覧表、PDF 未照合）'),
        ('背面壁（ケース）', 1.50, 0.10, 0.10, '[D] Z_FLOOR−ZB; 公差 [A]'),
    ]
    nom = sum(i[1] for i in items)
    wc_max = sum(i[1] + i[3] for i in items)
    wc_min = sum(i[1] - i[2] for i in items)
    rss = math.sqrt(sum(((i[2] + i[3]) / 2) ** 2 for i in items))
    # internal fit: case internal height Z_ROOF - Z_FLOOR = 9.25 (+0.15 relief over U1)
    internal_nom = 2.65 - (-6.6)
    contents = 1.85 + 0.80 + 2.60 + 4.00
    return items, nom, wc_min, wc_max, rss, internal_nom, contents


def main(outdir):
    L = ['# 音響と厚さ積み上げ（sim/acoustic_stack.py の出力）', '']
    freqs = np.array([100, 200, 300, 500, 700, 1000, 1500, 2000, 3000, 4000, 6000, 8000])
    V_front = (33.6 ** 2 - 9.5 * 14.6) * 1.85e-9 * 0.9      # front cavity minus module, 10 % for parts [A]
    V_all = V_front + (33.6 ** 2 * 6.6 - 30 * 20 * 5.0) * 1e-9 * 0.8   # + back cavity, if the edge gaps connect it [A]
    B = (0.9e-3, 1.85e-3)
    cases = [('修正前（前面空洞 {:.2f} cm³ が側室）'.format(V_front * 1e6), V_front, {}),
             ('修正前（前面＋背面 {:.2f} cm³）'.format(V_all * 1e6), V_all, {}),
             ('修正後: ボス＋ガスケット（漏れなし）', V_front, dict(slit=False, bore=B)),
             ('修正後: ガスケットに 20 µm の漏れ', V_front, dict(bore=B, leak_h=20e-6)),
             ('修正後: ガスケットに 50 µm の漏れ', V_front, dict(bore=B, leak_h=50e-6))]
    L.append('## 1. マイク音孔の周波数特性（集中定数モデル）')
    L.append('')
    L.append('| f [Hz] | ' + ' | '.join(c[0] for c in cases) + ' |')
    L.append('|---:|' + '---:|' * len(cases))
    resp = [20 * np.log10(response(freqs, v, **kw)) for _, v, kw in cases]
    for k, f in enumerate(freqs):
        L.append(f'| {f} | ' + ' | '.join(f'{r[k]:+.1f} dB' for r in resp) + ' |')
    L.append('')
    fine = np.logspace(1.7, 4.2, 600)
    for (name, v, kw) in cases:
        r = 20 * np.log10(response(fine, v, **kw))
        i = int(np.argmax(r))
        below = fine[np.argmax(r < -3)] if (r < -3).any() else None
        L.append(f'- {name}: ピーク {r[i]:+.1f} dB @ {fine[i]:.0f} Hz、−3 dB 点 {below:.0f} Hz' if below else
                 f'- {name}: ピーク {r[i]:+.1f} dB @ {fine[i]:.0f} Hz、−3 dB 点なし（〜16 kHz）')
    L.append('')
    L.append('前提: 空気の粘性は管（Poiseuille）とすき間（平行平板の放射流）だけで入れた [A]。熱損失、吸音材、ケースの漏れは無視。'
             'マイク前室 1 mm³ は仮定 [A]（T3902 の内部容積は未確認）。ピークの高さは損失に強く依存するため、周波数（共振位置）を主な結果とする。')
    L.append('')
    items, nom, wcmin, wcmax, rss, inner, contents = stack()
    L.append('## 2. 厚さの積み上げ')
    L.append('')
    L.append('| 要素 | 公称 [mm] | − | + | 出典 |')
    L.append('|---|---:|---:|---:|---|')
    for i in items:
        L.append(f'| {i[0]} | {i[1]:.2f} | {i[2]:.2f} | {i[3]:.2f} | {i[4]} |')
    L.append('')
    L.append(f'外形の厚さ: 公称 {nom:.2f} mm、最悪 {wcmin:.2f}〜{wcmax:.2f} mm、RSS ±{rss:.2f} mm（{nom-rss:.2f}〜{nom+rss:.2f}）。')
    L.append('')
    L.append(f'内部の収まり: ケース内高 {inner:.2f} mm（Z_ROOF 2.65 − Z_FLOOR −6.6）に対し、モジュール＋基板＋すき間＋電池の公称 {contents:.2f} mm。'
             '電池を EEMB LP402030（最大 31 × 20.5 × 4.3 mm）に決めた。基板裏面で最も低い J1（1.42 mm）と平面で重なる。'
             '電池上面と J1 下面のすき間 = 9.25 − 1.85 − 0.8 − 1.42 − 電池厚。')
    L.append('')
    L.append('| 条件 | 電池厚 [mm] | 内高の減り [mm] | 電池上面と J1 下面のすき間 [mm] |')
    L.append('|---|---:|---:|---:|')
    base = 9.25 - 1.85 - 0.8 - 1.42
    for label, t, dz in (('公称（4.0）', 4.0, 0.0), ('最大寸法（4.3）', 4.3, 0.0),
                         ('最大寸法＋内高 −0.2（基板・壁の公差）', 4.3, 0.2),
                         ('最大寸法＋膨張 +10 %（+0.43）', 4.73, 0.0),
                         ('最大寸法＋膨張 +10 %＋内高 −0.2', 4.73, 0.2),
                         ('参考: 修正前 502030 公称 5.0', 5.0, 0.0),
                         ('参考: 502030 最大 5.3（EEMB LP502030）', 5.3, 0.0)):
        L.append(f'| {label} | {t:.2f} | {dz:.2f} | {base - t - dz:+.2f} |')
    L.append('')
    open(os.path.join(outdir, 'acoustic_stack.md'), 'w').write('\n'.join(L) + '\n')
    print('\n'.join(L))


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'out'))
