# Earwitness compact 製造前検証（2026-12-21）— 再現手順

このフォルダの成果物:

| ファイル | 内容 |
|---|---|
| `検証報告書_20261221.md` | 報告書本体。冒頭に、潰せた問題・残る問題・実機でしか確認できない項目の一覧 |
| `問題一覧_20261221.md` | 問題を重大度別に並べた表（修正案と他項目への影響つき。修正は未実施） |
| `通電テスト手順書_20261221.md` | 初回通電の手順（電流制限電源での段階印加、各レールの期待値、切り分け順、電池接続前の確認） |
| `scripts/` | 机上検証（電気・ファーム）のスクリプト |
| `sim/` | 物理シミュレーション（熱・機械・音響と厚さ・信号品質）のスクリプト |
| `out/` | 上のスクリプトの出力（このセッションで実行した結果そのもの） |

## 版

| 対象 | 版 |
|---|---|
| 基板 | `earwitness/hw/pcb/earwitness.kicad_pcb`（KiCad 10 形式）。意図したネットリストは `earwitness/hw/gen_pcb.py` の `PARTS` |
| BOM / CPL | `hw/dfm/out/bom_jlc.csv`、`hw/dfm/out/cpl_jlc.csv` |
| ケース | `docs/stl/*.stl`（`docs/src/concepts.py` から生成） |
| ファーム | 上流 reSpeaker Clip `ea4e9f2` ＋ `earwitness/firmware/patches/earwitness-feature-cut.patch` ＋ `earwitness/firmware/trial_earwitness.conf` / `trial_earwitness.overlay` |
| SDK | nRF Connect SDK v3.3.0（Zephyr 4.3 系）、Zephyr SDK 0.17.0、上流の MCUboot パッチ 0001〜0005 を NCS の mcuboot に適用 |
| Python | 3.12、numpy 2.5.5、scipy 1.18.1、shapely、trimesh（rtree 付き） |

## 実行方法

pcbnew（KiCad の Python）は使わない。`scripts/kpcb.py` が `.kicad_pcb` を直接読む。

```bash
cd earwitness/verification_20261221
python3 -m venv .venv && . .venv/bin/activate && pip install numpy scipy shapely trimesh rtree

# 電気（机上）
python scripts/copper_connectivity.py ../hw/pcb/earwitness.kicad_pcb out   # 短絡・断線・最小間隔（銅箔の形から独立に）
python scripts/netlist_compare.py out/copper_netlist.csv            # gen_pcb.py の意図したネットリストとの比較
python scripts/dfm_triage.py ../hw/pcb/earwitness.kicad_pcb out > out/dfm_measures.txt   # DFM の測定（out/dfm_measures.json も出る）
python scripts/power_budget.py > out/power_budget.md                 # 電源ツリー・電流収支・突入・充電損失

# ファーム（ビルドとピン照合。約 6 GB、初回は 30〜60 分）
WORK=$HOME/earwitness-work bash scripts/build_fw.sh

# 物理
python sim/thermal_fd.py out          # 熱（充電・録音、RT1 の追従）約 30 秒
python sim/mech_check.py out          # 機械干渉（4 案 × 全部品、電池の公差と膨張）約 5 分
python sim/acoustic_stack.py out      # 音孔の周波数特性と厚さの積み上げ
python sim/si_check.py out            # 配線長・電気長・参照面の切れ目
```

## 入力値の出典記号（全スクリプト共通）

| 記号 | 意味 |
|---|---|
| [D] | 設計データ（基板ファイル、gen_pcb.py、concepts.py、ファームのビルド結果）から読んだ値 |
| [N-LCSC] | JLC/LCSC の部品データ（`earwitness/sourcing/*.json`、2026-12-20 取得）の説明文 |
| [N-prev] | このリポジトリの過去の作業記録（`earwitness_prefab_check_20261220.md` など）に引用されたデータシートの値 |
| [M-Clip] | 上流 Clip の実測値（上流 `docs/firmware/power.md`） |
| [A] | ここで置いた仮定。実測か部品選定で置き換える |

**データシート原文の再確認はできていない。** このセッションのネットワークでは www.ti.com、invensense.tdk.com、www.winbond.com、docs.nordicsemi.com、www.raytac.com、wmsc.lcsc.com に届かなかった（許可外）。[N-prev] の値は過去の記録に書かれた引用で、今回は原文と照合していない。照合するには、上のホストを環境の許可リストに足して再実行する。

## このセッションで実行したこと・しなかったこと

- 実行した: 上の全スクリプト、ファームのビルド（終了コード 0）。
- しなかった（範囲外）: 基板の発注、部品の購入、ケースの印刷、GitHub への push、設計の修正。
- できなかった: 実機・開発ボードでの実行（手元に無い）。nRF5340 のエミュレーション実行（理由は報告書 0 章と 2.4 節）。
