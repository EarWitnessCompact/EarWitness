#!/usr/bin/env python3
"""Earwitness compact thermal model: board plane + battery plane + lumped case (2026-12-21).

Finite-difference, implicit (backward Euler), 0.5 mm grid.
Purpose: (1) peak temperatures while charging and recording,
(2) whether RT1 (NTC on the board back, (16.2,12.8), gap pad to the battery)
follows the battery temperature.

All parameters are listed in PARAMS with a source tag; most are assumptions [A]
because the cell, gap pad and case material are not chosen yet. Run:
  python thermal_fd.py            -> out/thermal_results.md
"""
import json
import sys
import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla

P = dict(
    dx=0.5e-3,
    board=(33.0, 33.0),                  # [D] outline 33 x 33 mm
    # board: 4 layers, 0.8 mm; copper 35/17.5/17.5/35 um at 60 % fill [A]
    board_ks=(2 * 35e-6 + 2 * 17.5e-6) * 0.6 * 390 + 0.74e-3 * 0.3,   # W/K per square
    board_c=1.85e6 * 0.8e-3,             # J/(m2 K) FR4 [A]
    batt=(1.5, 31.5, 5.6, 25.6),         # [D] x0,x1,y0,y1 mm (battery_check_20261221.md)
    batt_ks=20.0 * 5e-3,                 # in-plane 20 W/mK x 5 mm [A] (pouch cell, typical literature range 15-30)
    batt_c=5.5 / (30e-3 * 20e-3),        # 5.5 g x 1000 J/kgK spread over 30x20 mm [A]
    h_gap_air=0.026 / 1.6e-3 + 5.5,      # board back <-> battery, 1.6 mm air + radiation [A]
    pad=(16.2, 12.8, 4.0),               # gap pad centre/side mm; RT1 under it [D] position, [A] size 4 mm
    h_pad=3.0 / 1.1e-3,                  # 3 W/mK pad compressed to 1.1 mm [A]
    h_board_case=0.026 / 2.0e-3 + 5.5,   # board front <-> front cover, ~2 mm air [A]
    h_batt_case=1.0 / (1 / 130 + 1.5e-3 / 0.2),  # battery <-> rear wall: 0.2 mm air + 1.5 mm PLA [A]
    case_area=4.32e-3,                   # outer area 36x36x12 mm box [A] (from 11.95 mm stack)
    h_out=10.0,                          # still air natural convection + radiation ~12 total [A]
    h_out_rad=5.0,
    case_c=10.5,                         # ~7 g PLA x 1500 J/kgK [A]
    u2=(27.0, 24.4),                     # [D] BQ25101 position
    u2_rth_jb=40.0,                      # junction to board K/W for DSBGA on this board [A]
    nrf=(11.85, 21.15, 3.8, 13.3),       # MDBT53 body x0,x1,y0,y1 (MX=11.85, 9.3 wide) [D]; SoC heat spread over it [A]
)


def build(p, t_amb):
    nx = int(round(p['board'][0] / (p['dx'] * 1e3)))
    ny = int(round(p['board'][1] / (p['dx'] * 1e3)))
    dxm = p['dx'] * 1e3
    xs = (np.arange(nx) + 0.5) * dxm
    ys = (np.arange(ny) + 0.5) * dxm
    X, Y = np.meshgrid(xs, ys, indexing='ij')
    a = (p['dx']) ** 2
    nb = nx * ny
    bmask = (X >= p['batt'][0]) & (X <= p['batt'][1]) & (Y >= p['batt'][2]) & (Y <= p['batt'][3])
    bidx = -np.ones((nx, ny), int)
    bidx[bmask] = nb + np.arange(bmask.sum())
    n_batt = int(bmask.sum())
    case = nb + n_batt
    n = case + 1
    rows, cols, vals = [], [], []
    C = np.zeros(n)
    G_amb = np.zeros(n)

    def link(i, j, g):
        rows.extend([i, j, i, j]); cols.extend([i, j, j, i]); vals.extend([g, g, -g, -g])

    bi = lambda i, j: i * ny + j
    for i in range(nx):
        for j in range(ny):
            k = bi(i, j)
            C[k] = p['board_c'] * a
            if i + 1 < nx: link(k, bi(i + 1, j), p['board_ks'])
            if j + 1 < ny: link(k, bi(i, j + 1), p['board_ks'])
            link(k, case, p['h_board_case'] * a)
            q = bidx[i, j]
            if q >= 0:
                C[q] = p['batt_c'] * a
                if i + 1 < nx and bidx[i + 1, j] >= 0: link(q, bidx[i + 1, j], p['batt_ks'])
                if j + 1 < ny and bidx[i, j + 1] >= 0: link(q, bidx[i, j + 1], p['batt_ks'])
                link(q, case, p['h_batt_case'] * a)
                cx, cy, s = p['pad']
                on_pad = abs(X[i, j] - cx) <= s / 2 and abs(Y[i, j] - cy) <= s / 2
                link(k, q, (p['h_pad'] if on_pad else p['h_gap_air']) * a)
    C[case] = p['case_c']
    G_amb[case] = (p['h_out'] + p['h_out_rad']) * p['case_area']
    K = sp.csr_matrix((vals, (rows, cols)), shape=(n, n))
    K = K + sp.diags(G_amb)
    geo = dict(nx=nx, ny=ny, X=X, Y=Y, bmask=bmask, bidx=bidx, case=case, n=n)
    return K, C, G_amb, geo


def cell(geo, x, y):
    i = int(x / (P['dx'] * 1e3)); j = int(y / (P['dx'] * 1e3))
    return i * geo['ny'] + j


def heat_vector(geo, q_u2, q_nrf):
    Q = np.zeros(geo['n'])
    Q[cell(geo, *P['u2'])] += q_u2
    x0, x1, y0, y1 = P['nrf']
    m = (geo['X'] >= x0) & (geo['X'] <= x1) & (geo['Y'] >= y0) & (geo['Y'] <= y1)
    ids = np.flatnonzero(m.ravel())
    Q[ids] += q_nrf / len(ids)
    return Q


def charge_profile(t, vbus=5.0, ichg=0.1485, cap_ah=0.25):
    """Simple CC/CV profile [A]: VBAT 3.0->4.2 V linear in charge during CC, then exponential taper."""
    t_cc = 0.8 * cap_ah / ichg * 3600          # 80 % of capacity in CC [A]
    if t < t_cc:
        vb = 3.0 + 1.2 * t / t_cc * 0.95 + 0.0
        i = ichg
    else:
        vb = 4.2
        i = ichg * np.exp(-(t - t_cc) / (0.25 * 3600))   # tau 15 min [A]
        if i < 0.1 * ichg:
            i = 0.0
    return (vbus - vb) * i, vb, i


def stats(T, geo, t_amb):
    nb = geo['nx'] * geo['ny']
    tb = T[:nb]
    tbat = T[nb:geo['case']]
    cx, cy, s = P['pad']
    pad = (np.abs(geo['X'] - cx) <= 0.25) & (np.abs(geo['Y'] - cy) <= 0.25)
    rt1 = tb[np.flatnonzero(pad.ravel())].mean()
    return dict(board_max=tb.max(), board_u2=tb[cell(geo, *P['u2'])], rt1=rt1,
                batt_max=tbat.max(), batt_mean=tbat.mean(), batt_min=tbat.min(),
                case=T[geo['case']])


def run(t_amb, scenario, p=P, dt=5.0, t_end=3 * 3600):
    K, C, G_amb, geo = build(p, t_amb)
    A = (sp.diags(C / dt) + K).tocsc()
    lu = spla.splu(A)
    T = np.full(geo['n'], t_amb)
    hist = []
    peak = None
    for step in range(int(t_end / dt) + 1):
        t = step * dt
        if scenario == 'charge':
            q_u2, vb, i = charge_profile(t)
            q_nrf = 0.002                     # idle while charging [A]
        elif scenario == 'charge_5v25':
            q_u2, vb, i = charge_profile(t, vbus=5.25)
            q_nrf = 0.002
        elif scenario == 'record':
            q_u2 = 0.0
            q_nrf = 0.012 * 3.7               # whole device dissipation ~44 mW (power_budget.py) [A]
        Q = heat_vector(geo, q_u2, q_nrf) + G_amb * t_amb
        T = lu.solve(C / dt * T + Q)
        s = stats(T, geo, t_amb)
        s['t_min'] = t / 60
        s['q_u2'] = q_u2
        s['tj_u2'] = s['board_u2'] + q_u2 * p['u2_rth_jb']
        if step % int(600 / dt) == 0:
            hist.append(s)
        if peak is None or s['tj_u2'] > peak['tj_u2']:
            peak = dict(s)
    # worst lag between RT1 and battery
    return hist, peak


def sensitivity(t_amb=25.0):
    out = []
    for name, key, vals in (
        ('ギャップパッドの熱伝導率 (W/mK)', 'h_pad', [(k, k / 1.1e-3) for k in (1.0, 3.0, 6.0)]),
        ('ケース外の熱伝達 (W/m2K, 対流分)', 'h_out', [(v, v) for v in (5.0, 10.0, 15.0)]),
        ('電池の面内熱伝導 (W/mK)', 'batt_ks', [(v, v * 5e-3) for v in (5.0, 20.0, 30.0)]),
        ('基板の銅の残存率', 'board_ks', [(f, (2 * 35e-6 + 2 * 17.5e-6) * f * 390 + 0.74e-3 * 0.3) for f in (0.3, 0.6, 0.9)]),
    ):
        for label, v in vals:
            p = dict(P); p[key] = v
            hist, peak = run(t_amb, 'charge', p=p, dt=10.0, t_end=2 * 3600)
            gap = max(abs(h['rt1'] - h['batt_mean']) for h in hist)
            out.append((name, label, peak['tj_u2'], peak['board_max'], max(h['batt_max'] for h in hist), gap))
    return out


def main(outdir):
    lines = ['# 熱シミュレーション結果（sim/thermal_fd.py の出力）', '',
             '方式: 基板面（0.5 mm 格子）＋電池面＋ケース 1 節点の 2.5 次元差分、後退オイラー法 dt 5 s。',
             '入力値と出典はスクリプト冒頭の P を参照。大半は仮定 [A]（電池・熱パッド・ケース材が未選定のため）。', '']
    res = {}
    for t_amb in (25.0, 35.0):
        for sc in ('charge', 'charge_5v25', 'record'):
            hist, peak = run(t_amb, sc)
            res[f'{sc}@{t_amb}'] = dict(hist=hist, peak=peak)
            lines.append(f'## {sc}（周囲 {t_amb:.0f} °C）')
            lines.append('')
            lines.append('| 時刻 [min] | U2 損失 [mW] | U2 接合部（推定） | 基板最高 | RT1 | 電池 平均 | 電池 最高 | ケース |')
            lines.append('|---:|---:|---:|---:|---:|---:|---:|---:|')
            for h in hist:
                lines.append(f"| {h['t_min']:.0f} | {h['q_u2']*1000:.0f} | {h['tj_u2']:.1f} | {h['board_max']:.1f} | {h['rt1']:.1f} | {h['batt_mean']:.1f} | {h['batt_max']:.1f} | {h['case']:.1f} |")
            gap = max(h['rt1'] - h['batt_mean'] for h in hist)
            lines.append('')
            lines.append(f"ピーク: U2 接合部 {peak['tj_u2']:.1f} °C（{peak['t_min']:.0f} 分）。RT1 − 電池平均 の最大 {gap:+.2f} K。")
            lines.append('')
    lines.append('## 感度（周囲 25 °C、充電 5.0 V、2 時間）')
    lines.append('')
    lines.append('| パラメータ | 値 | U2 接合部ピーク | 基板最高 | 電池最高 | |RT1−電池平均| 最大 [K] |')
    lines.append('|---|---:|---:|---:|---:|---:|')
    for r in sensitivity():
        lines.append(f'| {r[0]} | {r[1]:g} | {r[2]:.1f} | {r[3]:.1f} | {r[4]:.1f} | {r[5]:.2f} |')
    lines.append('')
    open(f'{outdir}/thermal_results.md', 'w').write('\n'.join(lines) + '\n')
    json.dump({k: v['peak'] for k, v in res.items()}, open(f'{outdir}/thermal_peaks.json', 'w'), indent=1, default=float)
    print('\n'.join(lines))


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'out')
