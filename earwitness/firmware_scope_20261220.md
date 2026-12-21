# Earwitness compact ファームウェア切り離し範囲（2026-12-20 確定版）

対象: reSpeaker Clip 公開ファームウェア（Zephyr / NCS v3.3.0、`applications/clip`）から
Wi-Fi（nRF7002）・OLED（CH1115）・振動モーター・nPM1300 の依存を外し、
Earwitness compact 構成（nRF5340 モジュール + PDM マイク 2 基 + microSD + BQ25101 充電）で動かす。

作業コピー: `earwitness/firmware/src/`（本家リポジトリの rsync コピー。本家側は無変更）
差分: `earwitness/firmware/patches/earwitness-feature-cut.patch`（13 ファイル、+718 / −13 行）

## 1. 結論

- **切り離しは「Kconfig スイッチ 3 個 + 置き換えファイル 3 個 + 既存ファイル 9 か所の条件分岐」で済む。** 本家の構造（イベント駆動、トランスポート抽象、AT コマンド表）には手を入れない。
- 既定値は全部 `y`（本家と同じビルド）。Earwitness compact では 3 個とも `n` にする。
  - `CONFIG_CLIP_FEAT_WIFI` … wifi.c / wifi_udp.c / transport_udp.c / udp_push.c → `stub_wifi.c`
  - `CONFIG_CLIP_FEAT_DISPLAY` … display.c / icons.c → `stub_display.c`
  - `CONFIG_CLIP_FEAT_NPM1300` … battery.c → `battery_simple.c`、マイク/SD 電源とシップモードの差し替え
  - 振動は本家に既にある `CONFIG_CLIP_HAPTIC_MOTOR_ENABLED=n` を使う（haptic.c はそのまま、関数は空振り）
- **ビルド確認済み（実機での動作確認はしていない）。** clip ボードに「Earwitness compact 相当のハード」を当てる overlay でビルドし、C コンパイラ警告 0 件。

| ビルド | app Flash | app RAM | 署名イメージ | 出典 |
|---|---|---|---|---|
| 本家（Wi-Fi・OLED あり、debug） | 約 915 KB | 約 437 KB（空き 2.3 KB） | 928,012 B | 本家 CLAUDE.md の記載値 / 以前の手元ビルド |
| Wi-Fi・OLED を外しただけ | 439,636 B | 299,720 B | 440,484 B | 実測（`build-nowifi.log`） |
| **Earwitness compact 切り離し全部** | **410,772 B** | **297,840 B** | **411,620 B** | 実測（`build-earwitness.log`） |

いずれも同じ手元環境（NCS v3.3.0、Zephyr SDK 0.17.0）でのビルド結果。RAM は静的確保分で、ヒープ 70,912 B（Opus + SpeexDSP 用）を含む。

## 2. 何が無くなるか（機能劣化として明記）

| 区分 | 無くなるもの | 代わりに残るもの |
|---|---|---|
| Wi-Fi | AP / STA、UDP ファイル転送、UDP での RTC ストリーム、LAN 同期サーバー（`AT+UDP`）、`AT+WIFI` `AT+WSTA` `AT+WSCAN` | BLE 転送、USB マスストレージ（SD をそのまま PC に見せる）、USB CDC の AT。各 Wi-Fi AT コマンドは失敗応答を返す（BLE を切らない）。**スマホアプリの Wi-Fi 高速同期は使えない。録音の取り出しは BLE（遅い）か USB。** |
| OLED | 画面表示全部（録音中表示、エラー表示、ペアリング案内、電池残量表示） | 状態管理は残る（`display_get_state()` は整合した値を返す）。LED 表示は未実装（後述 5. の残作業）。`AT+BRIGHTNESS` は受け付けるが効果なし |
| 振動 | ボタン操作・エラー時の振動 | なし |
| nPM1300 | クーロンカウンタ式の残量計（nRF Fuel Gauge）、電池温度の読み取り、充電フェーズ（トリクル/CC/CV）の報告、充電エラー解除、PMIC 割り込み | 電圧から残量を推定（精度は下がる）。充電中かどうかは BQ25101 の CHG ピン。電池温度による充電停止は BQ25101 が TS ピンで単独で行う（ファームは関与しない）。`AT+BATT` は `temp` が 0、`trickle`/`cv` が false 固定 |
| シップモード | nPM1300 の ship mode（電源を物理的に切る） | nRF5340 の System OFF（後述 3.4）。電池からの待機電流は増える見込み |

本家の「Wi-Fi・充電器ベース・OLED が前提の操作説明」はそのまま使えない。ボタン操作（長押しで録音、ダブルクリックで一時停止）は残る。

## 3. 変更内容（ファイル別）

### 3.1 Wi-Fi

- 呼び出し元を調べた結果: wifi.c の公開関数 30 個のうち 29 個、transport_udp.c 17 個のうち 11 個、udp_push.c 11 個のうち 10 個が他ファイルから呼ばれている（at_commands.c が大半）。呼び出し元を直すより、**同じ API の空実装を 1 ファイルにまとめる方が変更が小さい**。
- `src/stub_wifi.c`（新規、216 行）: 全関数「停止中・未接続」を返す。要求系は `-ENOTSUP`。`transport_udp_get()` は NULL を返すので `transport_register()` が登録を拒否し、main.c はログを出して続行する（本家のコードがもともと「UDP は任意」扱い）。
  - 中身を残したのは 2 関数だけ: `wifi_heap_stats()`（AT 診断のヒープ表示）と `udp_push_device_id()`（チップ ID の文字列化）。
- `include/transport_udp.h` `include/udp_push.h`: `<sys/socket.h>` を Wi-Fi 有効時だけ読む。無効時は `struct sockaddr` の前方宣言と `socklen_t` だけ置く。
- `src/at_commands.c`: `<zephyr/net/net_ip.h>` と `AT+UDP=<ip>,<port>` の IP 解析（`net_addr_pton`）を条件分岐。Wi-Fi 無しでは常に使い方エラーを返す。
- `prj.conf` のネットワーク関連設定（約 40 項目）は「依存先が無いので無視された」警告になる。動作には無関係だが、本番の Earwitness compact ビルドでは prj.conf から Wi-Fi/ネットワーク部分を `wifi.conf` に切り出して既定では読まない形にする（残作業）。

### 3.2 OLED

- display.c の公開関数 20 個のうち 15 個が 11 ファイルから呼ばれている。Wi-Fi と同じ理由で `src/stub_display.c`（新規、66 行）に置き換え。録音開始/停止/一時停止の状態だけ追う。
- MCUboot 側は本家パッチ 0002 が `CONFIG_MCUBOOT_DISPLAY` で囲まれているので、`mcuboot.conf` で `n` にするだけ（パッチ自体は当てたままでよい）。

### 3.3 nPM1300（電源・充電・残量）

| 本家の参照箇所 | Earwitness compact での置き換え |
|---|---|
| audio.c: マイク電源 `npm1300_ldo1`（1.8 V） | `mic_vdd`（負荷スイッチの regulator-fixed、3.3 V）。マイクを 3.3 V で動かすのでレベル変換器 TXS0104E の有効化（P1.14 直書き）も外す |
| storage.c: SD 電源 `npm1300_ldo2` ×2 か所 | `sd_vdd`（負荷スイッチの regulator-fixed）。本家の SD 省電力（45 秒アイドルで電源断）の参照カウントの扱いはそのまま使える |
| clip_event.c: 電源断 `regulator_parent_ship_mode()` ×2 か所、残量計の状態保存 | `battery_power_off()`（3.4）。残量計の状態保存は不要なので外す |
| battery.c 全体（約 1,240 行。nPM1300 ドライバ、nRF Fuel Gauge、電池モデル） | `src/battery_simple.c`（新規、328 行）。同じ公開 API 8 関数 |
| prj.conf: `MFD` `NPM13XX_CHARGER` `NRF_FUEL_GAUGE` | 外す。`VOLTAGE_DIVIDER` `ADC` `POWEROFF` を入れる |
| MCUboot パッチ 0004: SD 消去コマンドが `npm1300_ldo2` を参照 | 1 行を `sd_vdd` に差し替える（パッチの改版が必要）|

`battery_simple.c` の動き:
- 60 秒ごとに VBAT を測る（分圧 1 MΩ / 499 kΩ → SAADC、Zephyr 標準の `voltage-divider` センサー）。
- 充電中 = VBUS あり かつ BQ25101 の CHG が Low。VBUS は nRF5340 の USB レギュレーター状態レジスタを 2 秒ごとに読む（nPM1300 の割り込みの代わり）。
- 残量 % は電圧から区分線形で推定（本家 battery.c に残っていた予備の式をそのまま流用。Earwitness compact の電池で測り直す必要あり）。充電中は内部抵抗分を引く（70 mV、**推測値**）。
- 本家の安全動作は残した: 3.45 V 以下で録音禁止のラッチ、3.1 V が 2 分続いたら自動電源断、残量 15% 以下で警告、BLE Battery Service の更新、VBUS ありなら録音可。
- 本家の表示用平滑化（時間あたり最大 3%）は省いた。表示は「電池駆動中は下がる方向だけ、充電中は上がる方向だけ」動く。

### 3.4 電源断（シップモードの代わり）

nPM1300 の ship mode は PMIC が電源を物理的に切る。Earwitness compact には PMIC が無いので、
**負荷スイッチ 3 本（マイク・SD・外部フラッシュ）を切ってから nRF5340 を System OFF にし、ボタンを起床要因にする**。起床はリセット扱いで、本家の ship mode 復帰と同じ。

- VBUS があると System OFF はすぐ起きてしまうので、VBUS 中は電源断を断る（本家も PMIC が VBUS 中の ship mode を断るため、ボタン側で同じ判定をしている。button.c は変更不要）。
- 電池から流れ続ける電流（**推測、未測定**）: nRF5340 System OFF 数 µA 未満 + 降圧 TPS628438 の静止電流 0.275 µA（データシート公称）+ VBAT 分圧 2.8 µA（4.2 V / 1.5 MΩ、計算値）+ 負荷スイッチのリーク + 電池保護回路。合計で 10 µA 前後と見込む。300 mAh なら単純計算で 3 年以上もつが、nPM1300 の ship mode（公称 sub-µA 級）より大きい。

## 4. ボード定義（Earwitness compact 用に作るもの）

今回は clip ボードに overlay を当てて確認した（`patches/trial_earwitness.overlay`, `patches/trial_earwitness.conf`）。
**その overlay のピン番号は仮置き**で、Earwitness compact 回路図が確定したら `boards/<vendor>/earwitness/` を clip ボードから派生させて作る。

| 項目 | clip ボード | Earwitness compact |
|---|---|---|
| I2C1 + nPM1300 | あり | 削除 |
| I2C2 + CH1115 OLED、oled_vdd | あり | 削除 |
| QSPI + nRF7002、PTA 共存ピン 4 本、rfsw_vdd | あり | 削除。`Kconfig.sysbuild` の `WIFI_NRF70 default y` も外す |
| マイク電源 | nPM1300 LDO1 1.8 V + TXS0104E | `mic_vdd` regulator-fixed（負荷スイッチ EN） |
| SD 電源 | nPM1300 LDO2 3.3 V | `sd_vdd` regulator-fixed（負荷スイッチ EN） |
| 外部フラッシュ電源 `flash_vdd`（P0.27） | あり | そのまま |
| VBAT 測定 | nPM1300 内蔵 | SAADC + 分圧 `vbat`（voltage-divider） |
| 充電状態 | nPM1300 | `zephyr,user` の `chg-gpios`（プルアップ、Low=充電中） |
| PDM（P1.10 CLK / P1.11 DIN）、SPI3 フラッシュ、SPI4 SD、UART0、USB、ボタン P1.15 | あり | そのまま（ピン番号もそのまま使える。MDBT53 に全部出ている） |
| 32 MHz / 32.768 kHz 水晶 | 内蔵負荷容量で調整 | 32 MHz はモジュール内蔵。32.768 kHz は外付け（モジュールの推奨に従う）。容量値は本家 tests/clip の `lfxo`/`hfxo` シェルで実機調整 |
| DC/DC インダクタ（vregmain / vregradio を DCDC モード） | あり | あり（MDBT53 は外付け 10 µH ×2 が必要） |
| MCUboot overlay | nPM1300、OLED を有効化 | nPM1300・OLED を外し `sd_vdd` を有効化。`CONFIG_MCUBOOT_DISPLAY=n`、`MFD`/`REGULATOR_NPM13XX` を外す |
| USB VID/PID・製品名 | Seeed（0x2886） | 自作機で Seeed の ID と名前を名乗らない形に変える（ID の取り方は別途判断） |

### フラッシュ配置

- 切り離し後の app 署名イメージは 411,620 B。内蔵 1 MB に「MCUboot 88 KB + 本体 2 面」を収めると 1 面あたり約 468 KB で、余裕が 56 KB しかない。ネットワークコアのイメージも 2 面目が要る。**外部 SPI NOR を残し、本家のパーティション表（pm_static）をそのまま使うのを推奨。** 8 MB（W25Q64 級）なら表は無変更。2 MB 品にするなら LittleFS（設定保存）領域を縮める変更が要る。
- 本家の「SN ページ 0xFE000 を越えない」制約（950,272 B 以下）は、イメージが半分以下になったので問題にならない。

## 5. 残作業（ファームウェア）

1. Earwitness compact ボード定義（`boards/<vendor>/earwitness/`）を回路図確定後に作る。MCUboot の overlay と conf も。
2. MCUboot パッチ 0004 の SD 電源参照を `sd_vdd` に（1 行）。
3. prj.conf の Wi-Fi/ネットワーク部分を別ファイルへ切り出し、Kconfig の「値が効かない」警告 40 件を消す。
4. OLED の代わりの LED 表示を `stub_display.c` に実装（録音中・エラー・電池低下・ペアリング待ちの 4 状態程度）。回路側には 2 色 LED を置く。
5. 実機で測るもの: 電圧→残量の曲線、充電中の電圧補正値、System OFF 時の電池電流、32.768 kHz の負荷容量。
6. 本家テスト群（`applications/clip/tests`）のうち Wi-Fi / UDP / OLED を前提にした項目を外して回す。

## 6. 自己点検

- 表の数値は 1. のビルド表と本文で一致していることを確認（411,620 B、410,772 B、297,840 B）。
- 「動く」とは書いていない。**ビルドが通り、警告が出ないところまでを確認した。**
- 推測値は「推測」と書いた（充電中の補正 70 mV、System OFF の電池電流 10 µA 前後）。

## 7. 必須設定（2026-12-20 追記。基板がこの前提で設計されている）

この節の項目は、守らないと基板が正しく動かない。Earwitness compact 用のボード定義を作るときは、全部を入れること。

| # | 設定 | 値 | 理由 | 現在の状態 |
|---|---|---|---|---|
| 1 | LFXO の負荷容量 | `&lfxo { load-capacitors = "internal"; load-capacitance-picofarad = <7>; };` | 水晶は Epson FC-12M（X1A0000610006）、CL 7 pF。基板に外付けのコンデンサは無い。この設定が無いと、Zephyr は外付けとみなす（`zephyr/soc/nordic/nrf53/soc.c`）。その場合、水晶にはピンと配線の容量しかかからず、周波数が高くずれる。 | `trial_earwitness.overlay` に入れた。ビルドが通り、生成された DTS に反映されたことを確認した（`build-earwitness/clip/zephyr/zephyr.dts` 114〜115 行）。 |
| 2 | CHG_N と BTN | 内部プルアップを有効にする | 基板にプルアップ抵抗が無い | CHG は overlay に入れた。BTN はボード定義を作るときに入れる。 |
| 3 | VBAT_SENSE の ADC | 取得時間を 20 µs 以上にする | 分圧抵抗が 1 MΩ と 499 kΩ と高い（C14 100 nF で補っている） | overlay は 40 µs |
| 4 | SD 電源（U4 = TPS22916C、放電機能付き）の再投入 | オフにしてから再びオンにするまで、10 ms 以上あける | 放電抵抗は 150 Ω（TI のデータシートの typ）。+3V3_SD の容量は 10.1 µF。時定数は約 1.5 ms、0.3 V まで下がるのに約 3.6 ms（計算）。10 ms は余裕をみた値。 | 未実装（SD ドライバの電源制御） |
| 5 | U4・U6 がオフの間の信号線 | SD とフラッシュの信号線を Low か入力（Hi-Z）にする | 電源の切れたデバイスへ、信号線から電流が回り込むのを防ぐ | 未実装 |
| 6 | LED | PWM 調光しない | 回路の前提 | — |

1 の補足:
- Nordic の仕様書（nRF5340 Product Specification、docs.nordicsemi.com、2026-05-21 版）を原文で確認した。
  - 負荷容量 CL_LFXO: typ 7 pF、max 9 pF。
  - 内蔵コンデンサ: 6、7、9 pF から選ぶ。
  - 内蔵の値は、ピン容量を含むが、基板の浮遊容量を含まない。
- このため、実際の負荷容量は 7 pF に浮遊容量を足したものになり、周波数は少し低めになる。
  - 浮遊容量を 0.2〜1 pF と見ると（推測）、ずれは約 −9〜−46 ppm（計算。FC-12M の C1 6.4 fF と C0 1.3 pF から、感度 約 46 ppm/pF）。
  - Bluetooth LE の要求は ±500 ppm なので、通信には影響しない。時計として使うと、1 日に 1〜4 秒遅れる程度。
  - 試作品で測って、−20 ppm より遅ければ 6 pF に下げる。
