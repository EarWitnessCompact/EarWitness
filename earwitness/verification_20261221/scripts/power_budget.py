#!/usr/bin/env python3
"""Earwitness compact power tree and current budget (desk calculation, 2026-12-21).

Every input value carries a source tag:
  [N-LCSC]  JLC/LCSC part record (earwitness/sourcing/*.json, queried 2026-12-20)
  [N-prev]  datasheet value quoted in an earlier work note of this repo
            (earwitness_prefab_check_20261220.md, earwitness_circuit_20261220.md); the
            datasheet itself could not be re-read in this session (vendor
            hosts outside the network allow-list)
  [D]       design value (KiCad board / gen_pcb.py / firmware build)
  [M-Clip]  measured on the reSpeaker Clip by Seeed (upstream docs/firmware/power.md)
  [A]       assumption made here; to be replaced by a measurement
Outputs markdown tables to stdout.
"""

# ---------------------------------------------------------------- inputs ---
VBAT_MIN, VBAT_MAX = 3.0, 4.2          # [A] cell end-of-discharge 3.0 V; [N-LCSC] BQ25101 4.2 V regulation
VBAT_FW_STOP = 3.1                     # [D] CONFIG_CLIP_BATTERY_SHUTDOWN_MV=3100 (2 min confirm)
VBAT_REC_LOCK = 3.45                   # [D] BATTERY_REC_MIN_MV 3450 in battery_simple.c
VOUT_SET = 3.3                         # [N-prev] VSET 249 kOhm -> 3.3 V (TPS62843 table 7-1)
R_100PCT = 0.25 + 0.35                 # [A] L3 DCR 0.25 Ohm [N-LCSC] + high-side switch 0.35 Ohm [A]
VBUS_NOM, VBUS_MAX = 5.0, 5.25         # [A] USB 2.0 nominal / +5 %
ICHG = 135 / 1500                      # [N-prev] KISET 135 A*Ohm typ / ISET 1.5 kOhm [D] (909 Ohm before 2026-12-21 B1)
ICHG_MAX = 145 / 1500                  # [N-prev] KISET max 145
# rails: name -> (min V, max V, source)
RANGES = {
    'nRF5340 VDD (normal voltage mode)': (1.7, 3.6, '[A] commonly given nRF5340 VDD range; PS not re-read'),
    'T3902 VDD': (1.65, 3.63, '[N-LCSC] 1.65V~3.63V'),
    'W25Q64JV VCC': (2.7, 3.6, '[N-LCSC] 2.7V~3.6V'),
    'microSD VDD': (2.7, 3.6, '[A] SD physical layer spec, 2.7-3.6 V'),
    'TPS22916 VIN': (1.0, 5.5, '[N-LCSC] 1V~5.5V'),
    'TPS628438 VIN': (1.8, 5.5, '[A] read from LCSC record "1.8V~3.6V ... 5.5V" as VIN up to 5.5 V; TI datasheet not re-read'),
    'BQ25101 IN (operating)': (3.5, 28.0, '[N-LCSC] 3.5V~28V; abs max 30 V [N-prev]'),
    'LED_R (NCD0402R1) Vf': (1.6, 2.6, '[N-LCSC]'),
}

# loads on +3V3, mA at 3.3 V
LOADS = {
    # name: (idle/BLE adv, recording to SD (avg), SD write burst, BLE transfer, System OFF uA)
    'nRF5340 app+net, BLE adv, DCDC': (0.35, None, None, None, None),
}


def v3v3(vbat, i_load_a):
    """+3V3 with the buck in regulation or, below headroom, in 100 % mode [A]."""
    return min(VOUT_SET, vbat - i_load_a * R_100PCT)


def tree():
    print('## 1.1 電源ツリーの電圧範囲（計算）\n')
    print('| VBAT [V] | 負荷 [mA] | +3V3 [V] | 判定 |')
    print('|---:|---:|---:|---|')
    for vb in (4.2, 3.7, 3.45, 3.3, 3.1, 3.0, 2.8):
        for il in (15, 120):
            v = v3v3(vb, il / 1000)
            bad = [k for k, (lo, hi, _) in RANGES.items() if k in ('nRF5340 VDD (normal voltage mode)', 'T3902 VDD', 'W25Q64JV VCC', 'microSD VDD') and not (lo <= v <= hi)]
            print(f'| {vb:.2f} | {il} | {v:.2f} | {"範囲外: " + ", ".join(bad) if bad else "全レール範囲内"} |')
    print()
    print('条件: 降圧 TPS628438 の 100 % デューティ動作を仮定（[A]、データシート未再確認）。100 % 時の直列抵抗 0.6 Ω（L3 の DCR 0.25 Ω [N-LCSC] ＋ スイッチ 0.35 Ω [A]）。'
          '負荷スイッチ（RON 60 mΩ [N-LCSC]）の電圧降下は 120 mA で 7 mV で、表には含めない。\n')


def charge():
    print('## 1.2 充電時の発熱（計算）\n')
    print('| VBUS [V] | VBAT [V] | 充電電流 [mA] | BQ25101 損失 [mW] |')
    print('|---:|---:|---:|---:|')
    rows = []
    for vbus in (VBUS_NOM, VBUS_MAX):
        for vb in (3.0, 3.6, 4.0, 4.2):
            i = ICHG if vb < 4.15 else ICHG * 0.3
            p = (vbus - vb) * i * 1000
            rows.append(p)
            print(f'| {vbus:.2f} | {vb:.1f} | {i*1000:.0f} | {p:.0f} |')
    print(f'\n最大損失（KISET 最大 145 A·Ω、VBUS 5.25 V、VBAT 3.0 V）: {(VBUS_MAX-3.0)*ICHG_MAX*1000:.0f} mW。'
          'CV 領域（4.2 V 近く）の電流 0.3×ICC は説明用の仮定 [A]。プリチャージ（3.0 V 未満）は含めない。\n')


def budget():
    # per-state current on +3V3 (mA) with sources
    st = {
        'System OFF': [
            ('nRF5340 System OFF', 0.002, '[A] 数 µA 未満（前回記録の推定）'),
            ('TPS628438 Iq', 0.000275, '[N-LCSC] 275 nA'),
            ('VBAT 分圧 1.5 MΩ', 0.0028, '[D] 4.2 V / 1.5 MΩ（VBAT 直、+3V3 ではない）'),
            ('負荷スイッチ 3 個のリーク', 0.003, '[A] 1 µA/個'),
            ('BQ25101 の電池リーク（VBUS 無し）', 0.001, '[A] 未確認'),
        ],
        'アイドル（BLE アドバタイズ、production ビルド）': [
            ('nRF5340＋BLE adv（Clip 実測を流用）', 0.35, '[M-Clip] 約 350 µA @3.7 V（OLED 込み）'),
            ('NOR フラッシュ待機', 0.01, '[A] 10 µA'),
        ],
        'アイドル（debug ビルド、UART コンソール有効）': [
            ('nRF5340＋BLE adv', 0.35, '[M-Clip]'),
            ('UART コンソールのリーク', 0.57, '[M-Clip] 約 570 µA'),
            ('NOR フラッシュ待機', 0.01, '[A]'),
        ],
        '録音（SD に Opus 32 kbps）平均': [
            ('nRF5340 CPU（PDM＋Opus＋FS）', 7.0, '[A] 64/128 MHz 連続動作の一部'),
            ('マイク 2 個（1.28 MHz）', 1.3, '[N-LCSC] 650 µA/個（最大級の値として）'),
            ('SD カード（平均、書き込み 4 KiB/1 s）', 3.0, '[A] カードに依存'),
            ('BLE 接続維持', 0.5, '[A]'),
            ('NOR 待機', 0.01, '[A]'),
        ],
        '録音中の SD 書き込みバースト（瞬時）': [
            ('nRF5340', 8.0, '[A]'),
            ('マイク 2 個', 1.3, '[N-LCSC]'),
            ('SD カード書き込み', 100.0, '[A] SD 規格の既定速度での上限級の値'),
        ],
        'BLE 転送（SD 読み出し＋送信）': [
            ('nRF5340＋無線（送受信）', 12.0, '[A]'),
            ('SD 読み出し', 30.0, '[A]'),
        ],
    }
    print('## 1.3 電流収支（計算・仮定を含む）\n')
    print('| 状態 | +3V3 合計 [mA] | 電池電流 @3.7 V [mA] | 主な内訳 |')
    print('|---|---:|---:|---|')
    eff = 0.88  # [A] buck efficiency at these loads
    out = {}
    for name, items in st.items():
        tot = sum(x[1] for x in items)
        if name == 'System OFF':
            ibat = tot  # small currents, quoted at the battery
        else:
            ibat = tot * 3.3 / (3.7 * eff)
        out[name] = (tot, ibat)
        detail = '; '.join(f'{a} {b:g} mA {c}' for a, b, c in items)
        print(f'| {name} | {tot:.3g} | {ibat:.3g} | {detail} |')
    print('\n降圧の効率 88 % は仮定 [A]。System OFF の行は電池側の値をそのまま足した。\n')
    return out


def ratings(out):
    print('## 1.4 定格との比較\n')
    burst = out['録音中の SD 書き込みバースト（瞬時）'][0]
    print('| 部品・経路 | 最大電流（計算） | 定格 | 余裕 | 出典 |')
    print('|---|---:|---:|---:|---|')
    rows = [
        ('TPS628438 出力', burst, 600, '[N-LCSC] 600 mA'),
        ('L3 LQM18PN1R0MFRL', burst, 950, '[N-LCSC] 950 mA'),
        ('U4 TPS22916C（SD）', 100, 2000, '[N-LCSC] 2 A'),
        ('L1/L2 MWSD1608FE100KT（nRF 内部 DC/DC）', 25, 280, '[N-LCSC] 280 mA。nRF 内部の電流は [A]'),
        ('F1 0467.500（VBUS）', ICHG_MAX * 1000 + 10, 500, '[N-LCSC] 500 mA'),
        ('電池 LP402030 180 mAh 最小（1 C 放電を仮定）', burst * 3.3 / (3.0 * 0.85), 180, '[N] EEMB LP402030（2026-12-21 修正で決定）'),
        ('BQ25101 充電電流', ICHG_MAX * 1000, 250, '[N-LCSC] 250 mA'),
    ]
    for n, i, r, s in rows:
        print(f'| {n} | {i:.0f} mA | {r} mA | {r/i:.1f} 倍 | {s} |')
    print()


def inrush():
    print('## 1.5 突入電流（計算）\n')
    print('| 事象 | 容量 | 立ち上がり時間 | 平均突入電流 | 前提 |')
    print('|---|---:|---:|---:|---|')
    for name, c_uf, tr_us, note in (
        ('U4 オン（+3V3_SD）', 10.1, 1000, '立ち上がり 1 ms は [A]（TPS22916C のデータシート未再確認）'),
        ('U4 オン（+3V3_SD）、速い場合', 10.1, 100, '[A] 100 µs'),
        ('U5 オン（+3V3_MIC）', 1.2, 1000, '[A]'),
        ('U6 オン（+3V3_FLASH）', 0.1, 1000, '[A]'),
        ('電池接続時の VBAT（C7 2.2＋C8 4.7 µF）', 6.9, 1, '[A] 1 µs（はんだ付け・コネクタ接触）。電池と配線の抵抗で実際は制限される'),
    ):
        i = c_uf * 1e-6 * 3.3 / (tr_us * 1e-6)
        print(f'| {name} | {c_uf} µF | {tr_us} µs | {i*1000:.0f} mA | {note} |')
    print('\nmicroSD の挿入時は、+3V3_SD が既にオンならカード内部の容量が直接つながる。カード側容量は未確認。\n')


def runtime(out):
    print('## 1.6 電池時間（計算）\n')
    for cap in (190, 180):   # EEMB LP402030 typ / min [N]
        for name in ('録音（SD に Opus 32 kbps）平均',):
            ibat = out[name][1]
            print(f'- {cap} mAh、{name}: {cap/ibat:.1f} h（電池電流 {ibat:.1f} mA、容量の 100 % を使う単純計算）')
    so = out['System OFF'][1]
    print(f'- System OFF: 電池電流 {so*1000:.1f} µA → 180 mAh で {180/so/24/365:.1f} 年（自己放電を含まない）')
    print(f'- 充電電流 {ICHG*1000:.0f} mA（KISET 最大で {ICHG_MAX*1000:.0f} mA）は LP402030 の 180 mAh に対して {ICHG*1000/180:.2f}〜{ICHG_MAX*1000/180:.2f} C')
    print('- 参考: 本家の推定（前回記録）は録音中の平均 約 13 mA（Clip の容量と公称録音時間からの逆算）。上の積み上げは 1 桁目まで仮定に依存する。\n')


if __name__ == '__main__':
    print('# Earwitness compact 電源・電流の机上計算（power_budget.py の出力）\n')
    print('入力値の出典は各行の記号を参照（スクリプト冒頭に定義）。\n')
    print('### 各レールの許容範囲\n')
    print('| 対象 | 最小 | 最大 | 出典 |')
    print('|---|---:|---:|---|')
    for k, (lo, hi, s) in RANGES.items():
        print(f'| {k} | {lo} | {hi} | {s} |')
    print()
    tree()
    charge()
    o = budget()
    ratings(o)
    inrush()
    runtime(o)
