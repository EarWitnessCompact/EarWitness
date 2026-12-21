"""Earwitness compact cost estimate. Every input is labelled: N = JLC published price (nominal),
C = calculated from N, E = estimate (no published figure). Run: python3 -I estimate.py"""
BOARDS_PER_PANEL = 4
PANELS = 2                       # assemble 2 panels = 8 boards (>= the 5 wanted)
BOARDS = BOARDS_PER_PANEL * PANELS
JOINTS_PER_BOARD = 211           # C: pads of placed parts on earwitness_placed (F 154 + B 57)
BOM_LINES = 33                   # C: unique LCSC parts placed (7 basic, 26 extended); U4 split from U5/U6 (2026-12-20 2nd)
XRAY_PER_BOARD = 5               # C: U1 (LGA module) + U2, U4, U5, U6 (DSBGA)
PARTS_EX_MODULE_PER_BOARD = 21.04 - 7.00   # C: gen_fab bom_cost.csv (JLC qty-1 prices) minus the consigned module
rows = [
 ("PCB 4層 0.8mm 82x82mm パネル 5枚", "E", 8.0, 40.0),
 ("PCBA セットアップ（両面）", "N", 51.12, 51.12),
 ("ステンシル（両面）", "N", 16.42, 16.42),
 ("はんだ点 %d x $0.0016" % (JOINTS_PER_BOARD * BOARDS), "C", JOINTS_PER_BOARD * BOARDS * 0.0016, JOINTS_PER_BOARD * BOARDS * 0.0016),
 ("フィーダー装着 %d 品目 x $1.53" % BOM_LINES, "C", BOM_LINES * 1.53, BOM_LINES * 1.53),
 ("X線検査 %d 個 x $0.82" % (XRAY_PER_BOARD * BOARDS), "C", XRAY_PER_BOARD * BOARDS * 0.82, XRAY_PER_BOARD * BOARDS * 0.82),
 ("治具 2 個（両面、1-29 枚）", "N", 16.42, 16.42),
 ("梱包", "C", 0.50, 0.51),
 ("ハンドリング料（条件付き、0 か $14.93 以上）", "N", 0.0, 14.93),
 ("部品（MDBT53 以外、数量 1 単価 x %d 台）" % BOARDS, "C", PARTS_EX_MODULE_PER_BOARD * BOARDS * 0.8, PARTS_EX_MODULE_PER_BOARD * BOARDS),
 ("部品の端数・ロス分（JLC の最小購入数）", "E", 2.0, 10.0),
 ("送料（日本、DHL/OCS 等）", "E", 20.0, 45.0),
]
mod = {
 "B: JLC 先行注文 MDBT53-1M $14.93 x %d" % BOARDS: ("N", 14.9279 * BOARDS, 14.9279 * BOARDS),
 "A: DigiKey $7.00 x %d + 送料 ¥4,643 + 持ち込み手数料 最低 $10" % BOARDS: ("C/E", 7.0 * BOARDS + 4643 / 160 + 10, 7.0 * BOARDS + 4643 / 140 + 10),
}
lo = sum(r[2] for r in rows); hi = sum(r[3] for r in rows)
for r in rows:
    print(f"| {r[0]} | {r[1]} | {r[2]:.2f} | {r[3]:.2f} |")
print(f"| 小計（モジュール除く） | | {lo:.2f} | {hi:.2f} |")
for k, (t, a, b) in mod.items():
    print(f"| {k} | {t} | {a:.2f} | {b:.2f} | 合計 {lo + a:.0f}-{hi + b:.0f} USD, 1 台 {(lo + a) / BOARDS:.1f}-{(hi + b) / BOARDS:.1f} |")
