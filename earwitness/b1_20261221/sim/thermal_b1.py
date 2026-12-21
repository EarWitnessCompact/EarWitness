#!/usr/bin/env python3
"""Earwitness compact, B1 layout: thermal model while charging and recording (2026-12-21).

Same method as verification_20261221/sim/thermal_fd.py (2.5-D finite differences, 0.5 mm
grid, backward Euler), changed for the B1 layout:
  - the cell no longer sits behind the board but beside it, in its own bay
    (board coordinates x 34.35..54.85, y -0.3..30.7; docs/src/case.py CELL, CELL_Y)
  - board and cell touch only through a gap pad: from RT1 (B side, (31.5, 15.0)) through a
    window in the 0.8 mm divider to the side face of the cell
  - case 59 x 37.2 x 7.0 mm, PETG, 8.2 g (STL volumes)
  - charge current about 90 mA (R4 1.5 kOhm)
Every value carries a source tag: [D] design data, [N] maker's figure, [A] assumption.
Run: python thermal_b1.py <outdir>  -> <outdir>/thermal_b1.md
"""
import json, sys
import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla

P = dict(
    dx=0.5,                               # mm
    board=(33.0, 33.0),                   # [D]
    board_ks=(2 * 35e-6 + 2 * 17.5e-6) * 0.6 * 390 + 0.74e-3 * 0.3,   # W/K per square [A] 60 % copper
    board_c=1.85e6 * 0.8e-3,              # J/(m2 K) [A]
    cell=(34.35, 54.85, -0.3, 30.7),      # [D] x0, x1, y0, y1 (board coordinates)
    cell_ks=20.0 * 4.3e-3,                # in-plane 20 W/mK x 4.3 mm [A]
    cell_c=3.8 / (31e-3 * 20.5e-3),       # 3.8 g [N] x 1000 J/kgK [A] over the cell area
    h_board_case=0.026 / 1.0e-3 + 5.5,    # board <-> case, ~1 mm air each side + radiation [A]
    board_faces=2,                        # both faces of the board see the case
    h_cell_case=1.0 / (1 / (0.026 / 0.35e-3) + 1.2e-3 / 0.2),  # 0.35 mm air + 1.2 mm PETG wall [A]
    cell_faces=2,
    ntc=(31.5, 15.0),                     # [D] RT1, B side
    pad_k=3.0, pad_w=2.8, pad_h=2.6, pad_len=2.85,   # [A] 3 W/mK, 2.8 x 2.6 mm section, 31.5 -> 34.35 mm
    case_area=2 * (59 * 37.2 + 59 * 7.0 + 37.2 * 7.0) * 1e-6,   # [D] m2
    h_out=10.0, h_out_rad=5.0,            # [A]
    case_c=8.2 * 1.3,                     # 8.2 g PETG x 1300 J/kgK [D]/[A]
    u2=(27.0, 24.4),                      # [D] BQ25101
    u2_rth_jb=40.0,                       # [A]
    nrf=(11.85, 21.15, 3.8, 13.3),        # [D] module body
    ichg=0.090, ichg_max=0.097,           # [D] R4 1.5 kOhm, KISET typ / max (power_budget.py)
    cap_ah=0.19,                          # [N] LP402030 typical
)


def build(p):
    d = p['dx']
    nx, ny = int(p['board'][0] / d), int(p['board'][1] / d)
    cx0, cx1, cy0, cy1 = p['cell']
    mx, my = int(round((cx1 - cx0) / d)), int(round((cy1 - cy0) / d))
    nb, nc = nx * ny, mx * my
    case = nb + nc; n = case + 1
    a = (d * 1e-3) ** 2
    r, c, v = [], [], []
    def link(i, j, g): r.extend([i, j, i, j]); c.extend([i, j, j, i]); v.extend([g, g, -g, -g])
    C = np.zeros(n); G = np.zeros(n)
    B = lambda i, j: i * ny + j
    Q = lambda i, j: nb + i * my + j
    for i in range(nx):
        for j in range(ny):
            C[B(i, j)] = p['board_c'] * a
            if i + 1 < nx: link(B(i, j), B(i + 1, j), p['board_ks'])
            if j + 1 < ny: link(B(i, j), B(i, j + 1), p['board_ks'])
            link(B(i, j), case, p['board_faces'] * p['h_board_case'] * a)
    for i in range(mx):
        for j in range(my):
            C[Q(i, j)] = p['cell_c'] * a
            if i + 1 < mx: link(Q(i, j), Q(i + 1, j), p['cell_ks'])
            if j + 1 < my: link(Q(i, j), Q(i, j + 1), p['cell_ks'])
            link(Q(i, j), case, p['cell_faces'] * p['h_cell_case'] * a)
    # gap pad: board cells under RT1's 2.8 mm square <-> cell cells along its left edge
    g_pad = p['pad_k'] * p['pad_w'] * p['pad_h'] * 1e-6 / (p['pad_len'] * 1e-3)
    bx, by = p['ntc']; h = p['pad_w'] / 2
    src = [B(i, j) for i in range(nx) for j in range(ny)
           if abs((i + .5) * d - bx) <= h and abs((j + .5) * d - by) <= h]
    dst = [Q(0, j) for j in range(my) if abs(cy0 + (j + .5) * d - by) <= h]
    for s in src:
        for t in dst: link(s, t, g_pad / (len(src) * len(dst)))
    C[case] = p['case_c']; G[case] = (p['h_out'] + p['h_out_rad']) * p['case_area']
    K = sp.csr_matrix((v, (r, c)), shape=(n, n)) + sp.diags(G)
    return K, C, G, dict(nx=nx, ny=ny, mx=mx, my=my, nb=nb, case=case, n=n, d=d, g_pad=g_pad)


def bcell(geo, x, y): return int(x / geo['d']) * geo['ny'] + int(y / geo['d'])


def charge(t, p, vbus=5.0, ichg=None):
    ichg = ichg or p['ichg']
    t_cc = 0.8 * p['cap_ah'] / ichg * 3600                     # [A] 80 % in CC
    if t < t_cc: vb, i = 3.0 + 1.2 * 0.95 * t / t_cc, ichg
    else:
        vb, i = 4.2, ichg * np.exp(-(t - t_cc) / 900)          # [A] tau 15 min
        if i < 0.1 * ichg: i = 0.0
    return (vbus - vb) * i, i


def run(p, t_amb, sc, dt=5.0, t_end=3 * 3600):
    K, C, G, geo = build(p)
    lu = spla.splu((sp.diags(C / dt) + K).tocsc())
    T = np.full(geo['n'], t_amb); hist = []; peak = None
    x0, x1, y0, y1 = p['nrf']; d = geo['d']
    nrf = [bcell(geo, (i + .5) * d, (j + .5) * d) for i in range(geo['nx']) for j in range(geo['ny'])
           if x0 <= (i + .5) * d <= x1 and y0 <= (j + .5) * d <= y1]
    for k in range(int(t_end / dt) + 1):
        t = k * dt
        if sc == 'record': q_u2, q_nrf, ich = 0.0, 0.012 * 3.7, 0.0
        else:
            vbus, ich = (5.25, p['ichg_max']) if sc == 'charge_worst' else (5.0, p['ichg'])
            q_u2, _ = charge(t, p, vbus, ich); q_nrf = 0.002
        Q = G * t_amb; Q[bcell(geo, *p['u2'])] += q_u2; Q[nrf] += q_nrf / len(nrf)
        T = lu.solve(C / dt * T + Q)
        tb, tc = T[:geo['nb']], T[geo['nb']:geo['case']]
        s = dict(t_min=t / 60, q_u2=q_u2, board_max=tb.max(), rt1=T[bcell(geo, *p['ntc'])],
                 cell_mean=tc.mean(), cell_max=tc.max(), case=T[geo['case']])
        s['tj_u2'] = T[bcell(geo, *p['u2'])] + q_u2 * p['u2_rth_jb']
        if k % int(600 / dt) == 0: hist.append(s)
        if peak is None or s['tj_u2'] > peak['tj_u2']: peak = dict(s)
    return hist, peak, geo


def main(out):
    L = ['# B1 熱シミュレーション（sim/thermal_b1.py の出力）', '',
         '方式は verification_20261221/sim/thermal_fd.py と同じ（2.5 次元差分、0.5 mm 格子、後退オイラー dt 5 s）。',
         'B1 の配置に合わせた: 電池は基板の横の別室、基板と電池は RT1 から仕切りの窓を通るギャップパッドだけでつながる。',
         '入力値と出典はスクリプト冒頭の P。大半は仮定 [A]。', '']
    res = {}
    for t_amb in (25.0, 35.0):
        for sc in ('charge', 'charge_worst', 'record'):
            hist, peak, geo = run(P, t_amb, sc)
            res[f'{sc}@{t_amb:.0f}'] = peak
            name = dict(charge='充電 5.0 V・90 mA', charge_worst='充電 5.25 V・97 mA（KISET 最大）', record='録音')[sc]
            L += [f'## {name}（周囲 {t_amb:.0f} °C）', '',
                  '| 時刻 [min] | U2 損失 [mW] | U2 接合部（推定） | 基板最高 | RT1 | 電池 平均 | 電池 最高 | ケース |',
                  '|---:|---:|---:|---:|---:|---:|---:|---:|']
            for h in hist:
                L.append(f"| {h['t_min']:.0f} | {h['q_u2']*1e3:.0f} | {h['tj_u2']:.1f} | {h['board_max']:.1f} | {h['rt1']:.1f} | {h['cell_mean']:.1f} | {h['cell_max']:.1f} | {h['case']:.1f} |")
            gap = max(abs(h['rt1'] - h['cell_mean']) for h in hist)
            L += ['', f"ピーク: U2 接合部 {peak['tj_u2']:.1f} °C（{peak['t_min']:.0f} 分）。|RT1 − 電池平均| の最大 {gap:.2f} K。", '']
    L += ['## 感度: ギャップパッドの熱伝導率（周囲 25 °C、充電 5.0 V）', '',
          '| パッド [W/mK] | |RT1 − 電池平均| 最大 [K] | 電池最高 [°C] |', '|---:|---:|---:|']
    for k in (1.0, 3.0, 6.0, 0.0):
        p = dict(P, pad_k=k if k else 1e-9)
        hist, peak, geo = run(p, 25.0, 'charge', dt=10.0, t_end=2 * 3600)
        L.append(f"| {k:g}{'（パッドなし）' if not k else ''} | {max(abs(h['rt1'] - h['cell_mean']) for h in hist):.2f} | {max(h['cell_max'] for h in hist):.1f} |")
    L.append('')
    g = P['pad_k'] * P['pad_w'] * P['pad_h'] * 1e-6 / (P['pad_len'] * 1e-3)
    L.append(f"パッドの熱コンダクタンス（3 W/mK）: {g*1e3:.1f} mW/K。RT1 は基板上にあり、U2 の発熱で基板ごと温まるため、電池より高めに読む（安全側。低温側の判定は遅れる）。")
    open(f'{out}/thermal_b1.md', 'w').write('\n'.join(L) + '\n')
    json.dump(res, open(f'{out}/thermal_b1_peaks.json', 'w'), indent=1, default=float)
    print('\n'.join(L))


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'out')
