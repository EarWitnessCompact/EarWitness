<div align="center">

# Earwitness compact

**reSpeaker Clip をもとに、より小さく、より単純にした録音基板。<br>Bluetooth、マイク 2 基、microSD。要らないものは載せていません。**

<a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-0f1012?style=flat-square"></a>
<img alt="状態: 設計段階（未製作）" src="https://img.shields.io/badge/状態-設計段階（未製作）-b45309?style=flat-square">
<img alt="KiCad 10" src="https://img.shields.io/badge/KiCad-10-0f1012?style=flat-square">
<img alt="nRF5340" src="https://img.shields.io/badge/MCU-nRF5340-0f1012?style=flat-square">

[Web サイト（英語）](https://earwitnesscompact.github.io/EarWitness/) · [作り方](build/ASSEMBLY.ja.md) · [載っている部品](#載っている部品) · [現状](#現状) · [ファイルの作り直し方](#ファイルの作り直し方) · [English](README.md)

<br>

<img src="docs/media/board-top.png" width="300" alt="Earwitness compact の表面。上に nRF5340 モジュールのパッド、左辺の切り欠きに USB-C、右下に電源まわりの部品">
<img src="docs/media/board-bottom.png" width="300" alt="Earwitness compact の裏面。上の両角にマイク、下に microSD ソケット、右下に電池コネクタ">

<sub>33 × 33 mm の基板を KiCad で描画したもの（左が表、右が裏）。KiCad に 3D モデルが無い部品（モジュール、マイク、microSD ソケット、USB-C ソケット、電池コネクタ）は、パッドだけが見えています。</sub>

</div>

Earwitness compact は、身に着けて一日中録音するための基板です。[Seeed Studio の reSpeaker Clip](https://github.com/Seeed-Studio/reSpeaker_Clip) から核になる部分を引き継ぎました。nRF5340、デジタルマイク 2 基、microSD への録音、スマートフォンとの Bluetooth 接続です。Wi-Fi チップ、ディスプレイ、振動モーター、電源管理 IC は外しました。残ったのは、一般的な基板実装サービスで作れる 4 層基板、服にクリップで留めるか磁石で鋼板に付ける 59 × 37.2 × 7.0 mm のケース、公式ファームウェアをこの構成に合わせて削るパッチです。基板の注文から完成までは [組み立て手順](build/ASSEMBLY.ja.md)（[English](build/ASSEMBLY.md)）にまとめました。

> [!IMPORTANT]
> **これは設計データです。まだ 1 枚も作っていません。** 設計上の検査はすべて通り、ファームウェアのビルドも通り、見積もりに出せるファイルもそろっています。ただし基板は未製作で、実機での測定値はひとつもありません。以下の数値には、データシートの値・計算値・推測値の区別を付けています。

## 特長

- **頭脳は Clip と同じ。** nRF5340 モジュール（Raytac MDBT53-1M）を使います。電波法の認証を取得済みのモジュールなので、基板側の無線設計はアンテナまわりを空けておくだけで済みます。
- **マイク 2 基で 1 本のバスを共有。** TDK InvenSense の PDM マイク T3902 を 2 基使い、クロックとデータの線を共有して、左右のチャンネルに分けています。
- **microSD に録音。** カードの電源は、専用のスイッチで個別に切れます。このスイッチには放電機能があるので、電源を切ればカードが確実にリセットされます。
- **電源は単純に。** リニア充電 IC（TI BQ25101、約 90 mA）、3.3 V の降圧コンバーター（TI TPS628438）、負荷スイッチ 3 個（カード用、マイク用、フラッシュ用）。サーミスタをギャップパッドで電池の側面につなぎ、電池が熱すぎるときや冷たすぎるときは充電を止めます。
- **普通の工法で作れる。** 4 層、厚さ 0.8 mm、ビアは貫通のみ、最小の受動部品は 0402。マイクロビアもビアインパッドも使わないので、JLCPCB の標準の実装サービスに収まります。
- **手で描かず、スクリプトで生成。** 部品配置、回路図、面付け、製造ファイルは、すべて Python スクリプトから作ります。変えたいところを直して、もう一度実行するだけです。

### reSpeaker Clip から外したもの

部品を外した分、機能も減ります。何が無くなるかをまとめました。

| 外した部品 | 無くなる機能 | 残るもの |
|---|---|---|
| Wi-Fi（nRF7002） | Wi-Fi での高速ファイル同期、LAN へのストリーミング、Wi-Fi 関連の AT コマンド | Bluetooth（遅い）と USB マスストレージ |
| OLED ディスプレイ | 画面での状態表示すべて | LED 2 個（赤と緑） |
| 振動モーター | 振動での通知 | — |
| nPM1300（電源管理 IC） | 電流積算式の残量計、シップモード | 電圧から求める電池残量（精度は下がる）。シップモードの代わりに nRF5340 の System OFF |

## 載っている部品

| | 部品 | 補足 |
|---|---|---|
| **MCU・無線** | Raytac MDBT53-1M（nRF5340） | DigiKey で買って、実装業者に持ち込む前提 |
| **マイク** | TDK InvenSense T3902（PDM）× 2 | 底面に音孔があるタイプ。基板に音を通す穴を開けています |
| **記録** | microSD ソケット（SPI）と 8 MB の NOR フラッシュ（W25Q64） | それぞれ専用の負荷スイッチで電源を切れます |
| **充電** | TI BQ25101、約 90 mA（R4 = 1.5 kΩ、0.5 C） | サーミスタ（10 kΩ、B 定数 3380）をギャップパッドで電池の側面に |
| **3.3 V** | TI TPS628438（降圧、1 µH） | マイク電源に LDO を足せるよう、未実装のフットプリントを用意 |
| **負荷スイッチ** | TI TPS22916 × 3 | microSD 用は放電機能付き |
| **USB・電源入力** | USB-C（Amphenol 12401948E412A、中実装）。5 V のみ受ける: CC1・CC2 に 5.1 kΩ、USB PD なし。0.5 A ヒューズ、6 V の ESD 保護ダイオード（Littelfuse SP1005） | 2026-12-21 にポゴパッドから変更 |
| **電池** | EEMB LP402030（最大 31 × 20.5 × 4.3 mm、最小 180 mAh）。極性付きの Molex Pico-EZmate 2 ピンコネクタで接続 | 逆向きには挿さらない |
| **その他** | 前面から押すボタン 1 個（ケース越しに押す）、LED 2 個、32.768 kHz 水晶（7 pF）、SWD 用テストパッド | |

| 基板 | |
|---|---|
| 大きさ | 33 × 33 mm、角の丸み R3。**基板だけの寸法で、完成品の寸法ではありません。** |
| 層構成 | 4 層、0.8 mm：信号 / GND / 3.3 V / 信号 |
| 設計ルール | 配線幅・間隔 0.10 mm、ビア 0.3 / 0.5 mm |
| アンテナ周辺 | 基板の全幅 × 3.7 mm を、全層で銅箔なしにしています（Raytac の推奨どおり） |
| 実装 | 両面。2 × 2 の面付け（ミシン目）で 82 × 82 mm |
| 完成品 | 59.0 × 37.2 × 7.0 mm、電池は基板の横（積み上げの計算値。実測ではありません） |

## 現状

| 検査 | 結果 |
|---|---|
| KiCad の DRC | 違反 0、未接続 0 |
| 回路図と基板の一致 | 差異 0 |
| ERC | エラー 0 |
| JLCPCB の製造ルール（基板単体 / 2 × 2 パネル） | 0 / 0 |
| モジュール・フラッシュ・マイクのフットプリント | 各メーカーの図面と照合済み |
| 回路のレビュー | 部品ごとに、ピン配置と周辺回路をデータシートやリファレンス設計と照合済み |
| ファームウェア | NCS v3.3.0 でビルドが通り、警告なし。**実機では動かしていません。** |
| 業者の DFM チェックと見積もり | 実施済み（2026-12-20、下記） |
| ケース | 前カバー、背面シェル、クリップ板、キーパー。STL は `docs/stl/`。KiCad モデルとの干渉なし（3D 確認）。**印刷・組み込みは未実施** |
| B1 形状にしたあとの再検証 | DRC、ERC、銅箔、干渉、熱、音響、磁石: [`earwitness/b1_20261221/`](earwitness/b1_20261221/再検証_B1_20261221.md) |

**8 台実装の見積もり（2026-12-20 取得）。** 何も発注していません。見積もりは 12 月 21 日の変更（USB-C、電池コネクタ、B1 形状）の前の基板に対するもので、まだ取り直していません。1 台あたりの費用の内訳は [build/BOM.md](build/BOM.md) にあります。

| 業者 | 金額 | 条件 |
|---|---:|---|
| JLCPCB | $371.19 | 基板 $84.45、部品 $110.13、実装関連 $164.11、DHL $12.50（推定）。無線モジュール代と搭載費を除く |
| PCBWay | $198.52 ＋部品代 | 部品代はレビュー後に確定 |
| NextPCB | $421.50 ＋送料 | 部品代込み、無線モジュールを除く。レビュー中 |

見積もり取得前の私の試算（JLCPCB、モジュール持ち込み）は $385〜492 でした。内訳は[見積もり](earwitness/sourcing/estimate/estimate_20261220.md)にあります。

## ケース

B1 形状では、電池を基板の後ろではなく横に置きます。59.0 × 37.2 × 7.0 mm、約 17 g（推定）。マイクは上端、USB-C は左側面、microSD は下端に開いています。平らな背面に入れた φ8 × 2 mm の磁石 2 個で、鋼板に付くほか、クリップ板（ポケットや前立てを挟むばね付き）や、布の反対側に当てるキーパーと組み合わせます。

| 部品 | ファイル | 印刷 |
|---|---|---|
| 前カバー（ボタンを押す舌つき） | `docs/stl/earwitness_compact_front_cover.stl` | 表を下、PETG |
| 背面シェル（磁石の穴つき） | `docs/stl/earwitness_compact_back_shell.stl` | 背面を下 |
| クリップ板 | `docs/stl/earwitness_compact_clip.stl` | 横倒し |
| キーパー | `docs/stl/earwitness_compact_keeper.stl` | 平置き |

4 つとも `docs/src/case.py` で生成し、同じスクリプトで KiCad モデルとの干渉確認と画像の生成もしています。以前の重ねる配置の 4 案（A〜D、37.2 × 37.2 × 11.95 mm）と B1 を選んだ理由は [形状検討](earwitness/fix_20261221/形状検討_20261221.md) と [report/decision_log.md](report/decision_log.md) にあります。

### 基板が前提にしているファームウェアの設定

どれか 1 つでも欠けると、基板は正しく動きません。[`firmware_scope_20261220.md`](earwitness/firmware_scope_20261220.md) の 7 章にも同じものを載せています。

1. **32 kHz 水晶の負荷容量を、内蔵コンデンサの 7 pF にする。** 基板に外付けのコンデンサはありません。この設定が無いと、Zephyr は外付けがあるものとして扱い、水晶の周波数が高くずれます。[`trial_earwitness.overlay`](earwitness/firmware/trial_earwitness.overlay)（`load-capacitance-picofarad = <7>`）と [`trial_earwitness.conf`](earwitness/firmware/trial_earwitness.conf)（`CONFIG_CLIP_LFXO_INTCAP=2`。Clip アプリが起動後に INTCAP を書き直すため）の 2 か所で設定済みです。
2. 充電状態のピンとボタンのピンで、内部プルアップを有効にする。
3. 電池電圧を読む ADC の取得時間を 20 µs 以上にする（分圧抵抗の値が大きいため）。
4. microSD の電源を切ったら、10 ms 以上あけてから入れ直す。
5. microSD やフラッシュの電源を切っている間は、その信号線を Low にするか、入力のままにしておく。
6. LED を PWM で調光しない。

## ファイルの作り直し方

[KiCad 10](https://www.kicad.org/)、[Freerouting 2.6](https://github.com/freerouting/freerouting)、Java 25 の実行環境が必要です（Freerouting 2.6 はクラスファイル版 69）。Freerouting は `earwitness/hw/tools/` に置いてください。スクリプトは KiCad に同梱の Python で実行します。

```sh
cd earwitness/hw
PY=<KiCad 同梱の python3>   # macOS: KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3
$PY gen_pcb.py place pcb/earwitness_placed.kicad_pcb                                   # 部品・ネット・ゾーン・禁止域
$PY gen_pcb.py dsn   pcb/earwitness_placed.kicad_pcb pcb/earwitness.dsn --in1-static         # 自動配線用に書き出し
java -jar tools/freerouting-2.6.0.jar -de pcb/earwitness.dsn -do pcb/earwitness.ses -mp 60 -mt 4
$PY gen_pcb.py ses   pcb/earwitness_placed.kicad_pcb pcb/earwitness.ses pcb/earwitness.kicad_pcb   # 配線を取り込む
# 自動配線で残った接続（2026-12-21: TS、CHG_N）をグリッド配線で足す
$PY gen_pcb.py obstacles pcb/earwitness.kicad_pcb pcb/obstacles.json
VIACOST=120 python3 grid_route.py pcb/obstacles.json '[{"net":"TS","a":["B",16.71,12.8],"b":["F",26.8,24.4]},{"net":"CHG_N","a":["F",13.4,6.75],"b":["F",26.8,24.8]}]' pcb/hand_routes.json
# （リポジトリの hand_routes.json は、CHG_N の最初のビアを U1 の 7 番パッドから離すよう手で動かしてある）
$PY gen_pcb.py hand  pcb/earwitness.kicad_pcb pcb/hand_routes.json pcb/earwitness.kicad_pcb
$PY gen_sch.py sch   pcb/earwitness.kicad_pcb pcb/earwitness.kicad_sch                       # 基板から回路図を作る
kicad-cli sch export netlist --format kicadsexpr -o pcb/earwitness_sch.net pcb/earwitness.kicad_sch
$PY gen_sch.py paths pcb/earwitness.kicad_pcb pcb/earwitness_sch.net                         # シンボルとフットプリントを結び付ける
kicad-cli pcb drc --schematic-parity --refill-zones --save-board pcb/earwitness.kicad_pcb
$PY gen_panel.py pcb/earwitness.kicad_pcb dfm/panel/earwitness_panel.kicad_pcb               # 2 × 2 の面付け
$PY gen_fab.py   dfm/panel/earwitness_panel.kicad_pcb dfm/out                          # Gerber・ドリル・BOM・部品配置
```

ファームウェアは、[reSpeaker Clip の公式ファームウェア](https://github.com/Seeed-Studio/reSpeaker_Clip)に当てるパッチです。

```sh
git clone https://github.com/Seeed-Studio/reSpeaker_Clip earwitness/firmware/src
cd earwitness/firmware/src && patch -p1 < ../patches/earwitness-feature-cut.patch && cd ..
NCS_TOOLCHAIN=<ncs-v3.3.0、zephyr-sdk-0.17.0、venv が入ったフォルダ> \
  ./build_trial.sh earwitness clip/nrf5340/cpuapp \
  -DEXTRA_CONF_FILE=$PWD/trial_earwitness.conf -DEXTRA_DTC_OVERLAY_FILE=$PWD/trial_earwitness.overlay \
  -Dmcuboot_EXTRA_CONF_FILE=$PWD/mcuboot_earwitness.conf -Dmcuboot_EXTRA_DTC_OVERLAY_FILE=$PWD/mcuboot_earwitness.overlay
```

パッチは、公式リポジトリのコミット `ea4e9f2`（2026-12-18）にそのまま当たることを確認しています。その後の更新で当たらなくなったら、先に `git checkout ea4e9f2` してください。

## 分かっている制約

- 何も作っておらず、何も測っていません。電池の持ち、音質、水晶の精度は、試作するまで分かりません。
- ファームウェアは、reSpeaker Clip のボード定義に Earwitness compact 相当のハードを当てる overlay でビルドしています。Earwitness compact 専用のボード定義は、まだこれから書きます。
- Clip の OLED の代わりに、LED で状態を示します。ビルドしただけで、動かしてはいません。
- 充電中、サーミスタは電池より 2〜3 K 高く読みます（シミュレーション）。低温側の充電停止が遅れるので、5 °C くらいより寒い所では充電しないでください。
- Wi-Fi が無いので、録音の取り出しは Bluetooth（遅い）か USB です。
- microSD 用の放電機能付き負荷スイッチ（TPS22916CYFPR）は、2026-12-20 時点で JLCPCB の在庫が 27 個しかありませんでした。
- ケースはまだ印刷していません。前カバーははめ込みだけで、爪もねじもありません。
- 録音時間は計算で約 15 時間です。測った値はありません。一覧は [build/SAFETY.md](build/SAFETY.md)。

## リポジトリの構成

| パス | 内容 |
|---|---|
| `earwitness/hw/gen_pcb.py` | 基板の定義（部品、ネット、配置、ゾーン、ルール）と、自動配線との受け渡し |
| `earwitness/hw/gen_sch.py` | 基板から回路図を作り、両者を結び付ける |
| `earwitness/hw/gen_panel.py`、`gen_fab.py`、`make_upload_kits.py` | 2 × 2 の面付け、製造ファイル、JLCPCB・PCBWay・NextPCB 向けのアップロード一式 |
| `earwitness/hw/pcb/` | KiCad プロジェクト（基板、回路図と PDF、独自フットプリント、検査レポート） |
| `earwitness/hw/dfm/` | JLCPCB のルールファイル、Gerber、BOM、部品配置データ |
| `earwitness/hw/verify/` | 内層の解析と補助スクリプト |
| `earwitness/firmware/` | ファームウェアのパッチ、overlay、Kconfig の断片、ビルドスクリプト |
| `earwitness/sourcing/` | 部品の調査結果（JLCPCB、2026-12-20）と費用の見積もり |
| `earwitness/*.md` | 設計ノート（回路、配線、製造前の確認、ファームウェアの切り離し範囲） |
| `earwitness/verification_20261221/`、`earwitness/fix_20261221/`、`earwitness/b1_20261221/` | 設計の検証、それを受けた修正、B1 形状にしたあとの再検証。確認用のスクリプトつき |
| `build/` | 組み立て手順（日本語と英語）、部品と費用、安全と既知の制限、ライセンス |
| `report/` | 検討経過の正式レポートと、判断・試行錯誤の記録 |
| `docs/` | Web サイト（GitHub Pages）。`docs/stl/` はケースの部品、`docs/src/case.py` はケースとその画像・分解図を作るスクリプト |

## クレジット

- Seeed Studio の [reSpeaker Clip](https://github.com/Seeed-Studio/reSpeaker_Clip)（Apache-2.0）: このプロジェクトが削って使うファームウェアと、手本にした製品。
- Based Hardware の [Omi](https://github.com/BasedHardware/omi)（MIT）: 電源まわりの簡素化（充電 IC、降圧、負荷スイッチの構成）は、Omi のオープンハードウェアを参考にしました。
- [KiCad](https://www.kicad.org/) とそのライブラリ、[Freerouting](https://github.com/freerouting/freerouting)。

このプロジェクトは Seeed Studio とは関係がなく、承認も受けていません。reSpeaker は Seeed Technology の商標です。

## ライセンス

ハードウェアと文書は [MIT](LICENSE) © 2026 Takuma Masuda。`earwitness/firmware/patches/` のパッチは、元のコードと同じ Apache-2.0 です。詳細と reSpeaker Clip から来たもの: [build/LICENSES.md](build/LICENSES.md)。
