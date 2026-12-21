# Earwitness compact 配線前の確認と配線設計（2026-12-20）

> **追記（同日、製造前の確認の後）: この報告の配線は差し替えた。** 最新の状態は `earwitness_prefab_check_20261220.md`。主な変更点:
> - モジュールのフットプリントを Raytac 配布のライブラリと照合した。パッド 5 の向きを直した（4.4 節の「画素で読み取った座標」の懸念は解消）。
> - アンテナ禁止域を、モジュール幅＋左右 2 mm から**基板の全幅**に広げた（4.1 節の表の値は古い）。
> - In1 の信号 139 mm（4.3 節）は、配線し直して 87.5 mm になった。速い線は 0 mm。
> - 回路図ができ、ERC は 0 件（4.4 節の「回路図はまだ無い」は解消）。
> - `earwitness_routed.kicad_pcb` と `routed_*.png` は古い版。最新は `hw/pcb/earwitness.kicad_pcb` と `final_*.png`。

対象: Earwitness compact 構成（MDBT53-1M ＋ T3902 ×2 ＋ microSD ＋ BQ25101 充電）。購入・発注はしていない。
価格・在庫はすべて 2026-12-20 に照会したもので、変わる。

関連ファイル:
- `earwitness/hw/gen_pcb.py` … 基板生成スクリプト（部品・ネット・配置・設計ルール。KiCad 10 の Python で実行）
- `earwitness/hw/pcb/earwitness_routed.kicad_pcb` / `.kicad_pro` … 配線済みの基板（KiCad 10.0.9）
- `earwitness/hw/pcb/drc_routed.json` … DRC 結果
- `earwitness/hw/pcb/routed_{F,In1,In2,B}.png` … 各層の画像
- `earwitness/sourcing/jlc_*_20261220.json` … JLC 部品検索の生データ

## 1. 0.4 mm ピッチ部品（充電 IC・負荷スイッチ）の JLC 実装可否

**結論: Standard PCBA なら可。Economic PCBA では不可。** Earwitness compact は両面実装で、モジュールも Standard 専用なので、どのみち Standard で頼むことになる。

| 項目 | Economic PCBA | Standard PCBA | 出典 |
|---|---|---|---|
| 最小 BGA ピッチ | 0.5 mm（中心間） | **0.3 mm（中心間）** | JLC 組立能力ページ ※1 |
| 最小 IC ピン間隔 | 0.4 mm | 0.35 mm | 同上 |
| 最小部品 | 0402 | 01005 | 同上 |
| 層数 | 2・4・6 層 | 1〜32 層 | 同上 |
| X 線検査 | — | BGA・QFN・LGA は必須の検査工程 | 同上 |

- 対象部品: BQ25101YFPR（DSBGA-6、0.4 mm ピッチ、ボール 0.25 mm）、TPS22916CNYFPR ×3（DSBGA-4、0.4 mm ピッチ）。どちらも全ボールが外周なので、ビアインパッドも、ボール間を通す配線も要らない。配線でも使っていない（4 章）。
- JLC の BGA 設計ガイド ※2 の 4 層の最小値（ビア 0.15 / 0.25 mm、パッド 0.25 mm、線幅・間隔 0.09〜0.10 mm）の範囲で設計した。
- JLC の Q&A に「0.4 mm ピッチ BGA はできるか」という質問 ※3 はあるが、JLC の回答は載っていなかった。上の判断は能力表の数字だけに基づく。
- MDBT53-1M の JLC 部品ページ ※4 は「PCBA Type: Standard Only」「X-ray Inspection: Required」。

## 2. MDBT53-1M の調達ルート

JLC には在庫が無い（在庫 0、2026-12-20 照会 ※5）。取り得るルートは 3 つ。

| ルート | 単価（公称） | 在庫 | 納期（公称・目安） | 追加費用 | 出典 |
|---|---|---|---|---|---|
| A. DigiKey マーケットプレイス（販売元 Raytac）で買って JLC に委託（持ち込み） | US$7.00（1 個） | 25 | 注文後 約 14 日で出荷 ＋ JLC 香港倉庫までの輸送 ＋ JLC の価格審査 2 営業日 | DigiKey 送料 ¥4,643（JP）/ US$25（US）、JLC の委託手数料（申告額の 2%、最低 US$10、返金なし）、輸入関税・VAT 13% は預り金（返金あり） | ※6 ※7 |
| B. JLC の予約購入（pre-order） | US$14.93（1〜9 個）、US$14.57（10 個〜） | 0 | ページに記載なし | なし（単価に含む） | ※4 ※5 |
| C. JLC のグローバル調達（JLC が外部から買う） | 調達先の価格 | — | 9〜20 営業日 | モジュール類は 3〜30% の手数料が付くことがある | ※8 |

- 単価差: A は B の約半額。ただし試作 5 台なら、A は送料と委託手数料（最低 US$10）で差がほぼ消える。計算: A = 7.00 × 5 ＋ 25 ＋ 10 = US$70（JP 送料なら ¥4,643 ＋ US$45）、B = 14.93 × 5 = US$74.65。どちらも JLC の組立費・基板代は含まない（見積もり）。
- 納期: A は DigiKey の出荷までに約 14 日、そこに国際輸送と JLC の受け入れが加わる。B は JLC が在庫を確保するまでの日数が書かれておらず、分からない。C は 9〜20 営業日（JLC の公称）。
- 委託（A）の注意 ※7: 委託した部品は、JLC が持つ同じ型番の在庫とは混ぜられない。取り出すときは申告額の 30%（最低 US$30）がかかる。保管は 3 年まで無料。
- 他の販売店: Mouser はページの取得がタイムアウトして確認できなかった。DigiKey の EU サイトの検索結果には約 €6.05・在庫 140 と出たが、ページ本体は確認していない（未確認値）。
- **推奨**: 試作 5 台程度なら B（JLC 予約購入）が手間が最も少なく、費用差も小さい。ただし入荷日が不明なので、日程を優先するなら A。最終判断は発注時の在庫と価格で決める（今回は発注しない）。

## 3. 後から EN 付き LDO に差し替えるためのフットプリント

**結論: TPS22916（DSBGA-4、0.78 mm 角、0.4 mm ピッチ）と同じフットプリントの EN 付き LDO は見つからなかった。代わりに、LDO 用フットプリントを負荷スイッチの隣に並べて同じネットにつなぎ、未実装（DNP）にしておく。**

- TI の EN 付き LDO で一番小さい DSBGA-4（TPS7A02 の YCH、TPS7A05 の YKA）は 0.35 mm ピッチ・約 0.64 mm 角で、TPS22916 とボール位置も合わない（TI データシート）。
- 負荷スイッチを SOT-23-5 に変えて、LDO と同じ足配置（IN・GND・EN・NC・OUT）にする手も探したが、確認できる品は見つからなかった。
- 採用した方式: U5（TPS22916、実装）の横に U5L（X2SON-4 1 × 1 mm、未実装）。U5L のピン: 1 OUT = +3V3_MIC、2 GND、3 EN = EN_MIC（P1.14）、4 IN = +3V3、裏の放熱パッド = GND。出力側に C20 1 µF を足した（LDO の安定に要る。負荷スイッチだけのときも害はない）。差し替えるときは U5 を外して U5L を載せる。ファームは同じ `mic_vdd` の EN 制御のままでよい。
- U5L に載せる候補（JLC 照会 2026-12-20）:

| 型番 | 出力 | LCSC | 在庫 | 単価 | 備考 |
|---|---|---|---|---|---|
| TPS7A0231PDQNR | 3.1 V | C2873235 | 111 | US$0.92 | 第一候補 |
| TPS7A0230PDQNR | 3.0 V | C2867950 | 30 | US$0.90 | 在庫少 |
| TLV70730PDQNR | 3.0 V | C2872115 | 294 | US$0.11 | 3.0 V なのでクロック入力の余裕が 0 V（下記） |

- 3.1 V を第一候補にした理由: T3902 のデジタル入力の上限は「VDD＋0.3 V と 3.63 V の小さい方」（T3902 データシート）。マイクを 3.0 V にすると上限が 3.3 V になり、MCU から来る 3.3 V のクロックがちょうど上限に乗る。3.1 V なら上限 3.4 V で 0.1 V の余裕がある（計算値）。降圧の 3.3 V が LDO の入力なので、LDO の電圧降下も 0.2 V 取れる。

## 4. 配線設計と DRC

**結果: KiCad 10.0.9 の DRC で違反 0 件（エラー・警告とも）、未接続 0 件。**（`hw/pcb/drc_routed.rpt`、2026-12-20 17:42）
これは自分で決めた設計ルール（下表）での DRC で、JLC の DFM チェックはまだ通していない。

### 4.1 基板と設計ルール
| 項目 | 値 | 根拠 |
|---|---|---|
| 外形 | 33 × 33 mm、角 R3 | 配置検討（`earwitness_circuit_20261220.md` 4 章） |
| 層構成 | 4 層、0.8 mm。F（部品・信号）/ In1（GND）/ In2（+3V3 プレーン・信号）/ B（部品・信号） | |
| 線幅 / 間隔 | 信号 0.10 / 0.10 mm、電源 0.25 mm | JLC 4 層の最小 0.09 / 0.09 mm（※2）に余裕 |
| ビア | 穴 0.3 / 径 0.5 mm、貫通のみ。ビアインパッドなし | JLC の標準ビア。0.45 mm 径も試したが、穴とほかの銅の距離が 0.175 mm になり、自分のルール（0.2 mm）を満たさなかったので戻した |
| 基板端からの銅 | 0.3 mm | |
| アンテナ禁止域 | モジュールのアンテナ端 3.7 mm × （幅 9.3 ＋ 左右 2 mm）を全層で銅禁止 | Raytac の考え方に合わせた仮の寸法（要確認） |
| マイク音孔 | 穴 φ0.6 mm、表面の 2.4 mm 角は銅・部品禁止 | |

### 4.2 進め方
1. `gen_pcb.py place`: 部品・ネット・ゾーン・禁止域を置いた基板を生成（カスタムフットプリント 5 種は `hw/pcb/earwitness.pretty` に保存）。
2. `gen_pcb.py dsn` → Freerouting 2.6.0（Java 25、自分の作業フォルダにコピーしたもの）で自動配線 → `gen_pcb.py ses` で取り込み。
3. 取り込み時に、外層の GND ベタ、手修正 2 か所（モジュールのパッド 1 の GND 接続、R4 の GND 側をベタに直結）、GND ステッチビア 68 本を足して、ベタを塗り直す。
4. `kicad-cli pcb drc` で確認。

### 4.3 In1（GND 層）の扱いと試行の経過
| 試行 | In1 の扱い | ビア | 自動配線の未接続 | 採否 |
|---|---|---|---|---|
| 1 | 自由に配線可 | 0.3 / 0.5 | 4 | 不採用: In1 に 266 mm の配線（電源線を含む）が入り、GND 層がずたずたになった |
| 2 | 全面で配線禁止 | 0.3 / 0.5 | 45 | 不採用: 配線しきれない |
| 3 | 全面で配線禁止 | 0.3 / 0.45 | 64（途中で停止） | 不採用 |
| 4 | モジュールの下と降圧回路の下だけ禁止 | 0.3 / 0.45 | 5 | 不採用: 穴と銅の距離の違反 90 件 |
| **5** | **モジュールの下と降圧回路の下だけ禁止** | **0.3 / 0.5** | **5（GND・+3V3 のプレーン接続分。DRC では未接続 0）** | **採用** |

試行 1・2 は信号線幅 0.127 mm、試行 3 以降は 0.10 mm。

採用した配線の In1 には信号が 139 mm 通っている（CHG_N 32 mm、USB_DP_C 23 mm、+3V3_FLASH 20 mm、LED_R 19 mm、USB_DM_C 17 mm、SD_CS 11 mm、EN_MIC 10 mm、SD_MOSI 7 mm）。モジュールの真下と降圧回路（U3・L3・C8・C9）の真下の In1 は切れ目のない GND のまま。

### 4.4 数字
| 項目 | 値 |
|---|---|
| 配線長（層別） | F 305 mm、In1 139 mm、In2 208 mm、B 205 mm |
| ビア | 172 本（うち GND ステッチ 68 本、手修正 1 本） |
| アンテナ禁止域の中の銅 | 0 mm²（全層、スクリプトで確認）、配線 0 本 |
| 0.4 mm ピッチ部品のボール間の配線 | なし |
| 電源線の細り | DECD（L2 → C2、計 0.72 mm）が 0.15 mm に細っている。nRF5340 内部の降圧出力で電流が小さいので許容とした |

### 4.5 この DRC で保証していないこと
- **モジュールのフットプリントはデータシートの図（p11）から画素で読み取った座標（±0.03 mm 程度）**。Raytac が配布しているフットプリントとの照合が終わるまで、製造には出せない。
- W25Q64JVXGIQ（XSON-8 4 × 4 mm）のピン配置と裏面パッドの寸法は SOIC 品と同じと仮定した。データシートで要確認。
- T3902 のランドパターンはデータシートの図 14 から作った。裏面実装なので左右反転の確認が要る。
- 電池パッド・ポゴパッド・テストパッドは仮の形（ケースと電池が決まっていない）。
- 回路図（KiCad の .kicad_sch）はまだ無く、ERC はしていない。ネットは `gen_pcb.py` の中に直接書いてある。
- 自動配線のままで、手で見直していない。USB の D+/D−（ポゴ → ESD → 27 Ω）が In1 を約 20 mm 通っている。フルスピード（12 Mbps）で長さも短いので問題は小さいと見ているが、推測。
- JLC の DFM チェック、部品の向き（CPL）・BOM の出力はまだ。

## 5. 残っている確認・作業

1. Raytac 配布のフットプリントと `earwitness.pretty/MDBT53` の照合（必須）。アンテナ禁止域の寸法も Raytac の推奨で確認。
2. W25Q64JVXGIQ と T3902 のフットプリントの確認（4.5）。
3. 回路図を起こして ERC、ネットを回路図からの生成に切り替える。
4. 配線の手直し: USB 差動を外層にまとめる、In1 の信号を減らす。
5. JLC の DFM チェック、BOM・CPL の作成。0.4 mm DSBGA と LGA があるので Standard PCBA を選ぶ。
6. MDBT53-1M の調達ルートを決める（2 章。発注はしない）。
7. 電池とケースを決めて、電池パッド・ポゴパッドの形を確定。

## 6. 自己点検

- 1 章の表の数値は JLC 組立能力ページ（※1）の値と一致。0.4 mm DSBGA を Standard で可、Economic で不可とした判断は、表の 0.3 mm / 0.5 mm と矛盾しない。
- 2 章の単価・在庫は JLC API の応答（※5）と DigiKey ページ（※6）の値。5 台分の比較（US$70 と US$74.65）は表の数字から計算した値で、組立費・基板代は含まない。
- 3 章の LDO 候補の在庫・単価は JLC 照会（`jlc_ldo_20261220.json`）の値。3.1 V の理由の 3.4 V は T3902 データシートの入力上限から計算した値。
- 4 章の DRC 結果（違反 0 件・未接続 0 件）は `hw/pcb/drc_routed.rpt` と一致。配線長・ビア数・In1 の内訳は `earwitness_routed.kicad_pcb` から集計した値。
- 試行表の未接続数は Freerouting のログ（`hw/pcb/fr_run1〜5.log`）の値。試行 3 は 64 本未接続の時点で止めた。
- 公称値（データシート・販売ページ）、計算値、推測を分けて書いた。実測値は無い。
- 基板寸法（33 × 33 mm）を完成品の寸法としては書いていない。

## 出典

- ※1 JLCPCB PCB Assembly Capabilities https://jlcpcb.com/capabilities/pcb-assembly-capabilities
- ※2 JLCPCB BGA Design Guidelines https://jlcpcb.com/help/article/BGA-Design-Guidelines---PCB-Layout-Recommendations-for-BGA-packages
- ※3 JLCPCB Q&A「196 BGA 0.4 mm pitch can you do it」 https://jlcpcb.com/help/answers/detail/196-BGA-0.4-mm-pitch-can-you-do-it
- ※4 JLCPCB 部品ページ MDBT53-1M（C5355663） https://jlcpcb.com/partdetail/RAYTAC-MDBT531M/C5355663
- ※5 JLCPCB 部品検索 API の応答（`earwitness/sourcing/jlc_power_20261220.json`）。在庫 0、単価 14.9279（1〜9 個）/ 14.5697（10 個〜）US$
- ※6 DigiKey MDBT53-1M https://www.digikey.jp/ja/products/detail/raytac/MDBT53-1M/16603005 、https://www.digikey.com/en/products/detail/raytac/MDBT53-1M/16603005 （マーケットプレイス品。円価格はページに出なかった）
- ※7 JLCPCB How to consign parts https://jlcpcb.com/help/article/how-to-consign-parts-to-jlcpcb 、PCBA parts sourcing instruction https://jlcpcb.com/help/article/pcba-parts-sourcing-instruction
- ※8 JLCPCB Global Sourcing https://jlcpcb.com/help/article/how-to-use-jlcpcb-global-sourcing-parts-service
- TI データシート: BQ25101 https://www.ti.com/lit/ds/symlink/bq25101.pdf 、TPS62843 https://www.ti.com/lit/ds/symlink/tps62843.pdf 、TPD2E2U06 https://www.ti.com/lit/ds/symlink/tpd2e2u06.pdf
- TDK T3902 データシート（LCSC C3171752 掲載の PDF）
- Raytac MDBT53 データシート https://www.raytac.com/product/ins.php?index_id=139
