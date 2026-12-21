# 終日音声記録装置「Earwitness compact」の検討と設計の経過報告

- 作成日: 2026-12-21
- 対象期間: 2026-12-19〜2026-12-21（検討開始日は指示書による。本リポジトリ内の作業記録の日付は 2026-12-20 と 2026-12-21）
- 状態: 設計完了、未発注、未製造、未検証

---

## 0. この報告書の読み方

### 0.1 数値の種別

本文中の数値には、次のいずれかの種別を付ける。

| 種別 | 意味 |
|---|---|
| 公称 | メーカー、販売店、製造業者が公表している値（データシート、販売ページ、能力表、価格表） |
| 設計値 | 本プロジェクトの設計ファイル（KiCad 基板、スクリプト）から読み出した値 |
| 計算 | 公称値または設計値から計算した値。計算式を併記する |
| 見積もり | 製造業者から取得した見積もりの金額 |
| 推定 | 公表値も実測値もなく、作業者が前提を置いて見積もった値。前提を併記する |
| 未確認 | 確認していない事項。付録 B に一覧を置く |

**実機での実測値は 1 つも存在しない。** 基板は製造されていない。作業記録中の「実測」は、すべて基板データをスクリプトで数えた値を指す（本報告書では「設計値」と呼ぶ）。

### 0.2 日付の区別

| 日付の種類 | 表記 |
|---|---|
| 検討日（作業を行った日） | 「検討日」 |
| 見積もり取得日 | 「見積取得日」 |
| 外部資料の閲覧・照会日 | 「取得日」 |

外部の価格・在庫は、特記がない限り取得日 2026-12-20 の値で、その後変わりうる。

### 0.3 出典の表記

- 本リポジトリ内の作業記録は、ファイル名と章番号で示す（例: `earwitness/earwitness_prefab_check_20261220.md` §10）。一覧は付録 A.2。
- 外部資料は付録 A.1 に URL と取得日を置く。
- 本リポジトリに記録がなく、依頼者の指示書だけに書かれている事実は「指示書（2026-12-21、Takuma 提供）」と表記する。**見積書そのもの（3 社の見積もり画面や書面）は、本報告書の作成者は見ていない。** 見積もり金額は指示書と `README.md` の記載による。

---

## 1. 背景と目的

### 1.1 記録装置が必要になった理由

出典: 指示書（2026-12-21、Takuma 提供）。

- Takuma はタイムブロッキングと活動ロギングを行っており、その拡張として、自分の声と周囲の音を一日中記録する装置を検討した。
- 用途は後からの振り返り（バッチ処理）であり、リアルタイムの文字起こしではない。

### 1.2 求める記録の性質

| 項目 | 内容 | 出典 |
|---|---|---|
| 記録時間 | 終日 | 指示書 |
| 操作 | 録音のたびに開始・停止を判断しない | 指示書 |
| 対象 | 自分の発話と環境音（例: 電車の音） | 指示書 |
| 音質 | 発話と環境音が判別できればよい。高音質は求めない | 指示書 |
| 処理 | バッチ処理でよい。リアルタイム性は不要 | 指示書 |
| 欠落 | ある程度は許容する。少ない方を望む | 指示書 |

---

## 2. 制約条件

| # | 制約 | 内容 | 出典・取得日 |
|---|---|---|---|
| C1 | 月額料金 | 追加の月額料金が発生しないこと | 指示書 |
| C2 | 電池 | 終日（記録上の目安は 16 時間以上）録音できること | 指示書（終日）。16 時間の目安は `existing_board_study_20261220.md` §0、§2（候補 C の評価で「16 時間もたせるには」と使用） |
| C3 | 厚み | 12.2 mm 以下（カスタム基板トラックで用いた上限） | `existing_board_study_20261220.md` §0、§5 |
| C4 | 大きさ | 筐体外形 37.2 mm 角を仮定（カスタム基板トラックの上限 37.2 mm 角に合わせた） | `existing_board_study_20261220.md` §5、`earwitness/earwitness_circuit_20261220.md` §4.1 |
| C5 | 参照寸法 | reSpeaker Clip の公表寸法 35 × 36 × 11.7 mm（比較の基準として使用） | `docs/index.html`、`earwitness/earwitness_circuit_20261220.md` §1 |
| C6 | 目立たなさ | 数値条件の記録なし。ケース案（§4.9）で装着方法として扱った | — |
| C7 | 技適（日本の電波法） | 技術基準適合証明を取得済みの無線部を使うこと。候補ごとに番号を確認した | `existing_board_study_20261220.md` §2 ⑥ |
| C8 | 配送 | 日本へ届くこと。送料と輸入時の消費税（10%）は受取人の負担 | `earwitness/earwitness_prefab_check_20261220.md` §5.2（JLC の配送ページ、取得日 2026-12-20） |
| C9 | 予算 | 金額の上限は記録なし | — |
| C10 | 購入・発注 | 本検討では発注・購入をしない（検討と見積もりまで） | 各作業記録の冒頭 |

C3 と C4 は、Wi-Fi を含むカスタム基板トラック（§3.3.3）で置かれた数値で、Earwitness compact でも比較の基準として使い続けた。目立たなさ（C6）と予算（C9）に数値の条件は記録されていない。

---

## 3. 検討した選択肢と、その帰結

### 3.1 比較の基準

§2 の制約から、次の項目で比較した。

| 基準 | 対応する制約 |
|---|---|
| 終日録音できる電池時間 | C2 |
| 完成形の寸法・厚み | C3、C4、C5 |
| スマートフォンが無くても記録が途切れないか（本体に保存できるか） | 1.2「欠落」 |
| 月額料金の有無 | C1 |
| 技適 | C7 |
| 1 台の費用、入手までの手間 | C9、C10 |
| reSpeaker Clip 公開ファームウェアとの互換と、失われる機能 | 既存資産の再利用 |

### 3.2 選択肢の一覧

| 選択肢 | 主な仕様（記録にある範囲） | 価格（種別・日付） | 制約への適合 | 帰結 |
|---|---|---|---|---|
| Plaud NotePin | 本リポジトリの作業記録に検討記録なし（指示書で検討対象として挙げられている） | 記録なし | 記録なし | 記録なし（付録 B U-01） |
| Notta Memo | 同上 | 記録なし | 記録なし | 記録なし（付録 B U-02） |
| Soundcore Work | 同上 | 記録なし | 記録なし | 記録なし（付録 B U-03） |
| Zoom F2 | 同上 | 記録なし | 記録なし | 記録なし（付録 B U-04） |
| スマートフォンアプリによる記録 | 同上 | 記録なし | 記録なし | 記録なし（付録 B U-05） |
| Omi（完成品） | 設計（Omi Consumer）: nRF5340＋nRF7002、T5838 マイク 2 個、SD NAND 512 MB、電池 150 mAh、直径 25.5 mm のペンダント | 129 米ドル/台（指示書。取得日の記録なし） | 電池: 約 8〜10 時間（推定）で C2 を満たさない見込み。国内価格・在庫・技適・月額料金は未確認 | 購入していない。比較は §5.4 |
| Omi の基板設計の流用 | HDI（マイクロビア）、WLCSP、3 mil 配線、0201 部品で直径 21.0 mm 基板 | — | 工法がモジュール構成の通常基板と異なり、配置はそのまま持ち込めない | 電源回路の考え方（充電 IC＋降圧＋負荷スイッチ）を Earwitness compact に採用（§3.3.2） |
| reSpeaker Clip（完成品） | nRF5340＋nRF7002、PDM マイク 2 個、microSD、nPM1300、OLED、振動。公表寸法 35 × 36 × 11.7 mm | 記録なし | 在庫切れであることは本リポジトリに記録なし | 記録なし（付録 B U-06） |
| reSpeaker Clip の再現（カスタム基板トラック） | Fanstel WT02C40C（nRF5340＋nRF7002）＋nPM1300＋TPS63802 | 約 ¥18,000/台（5 台実装、推定） | 機能は Clip と同じ。配置・配線が未完了で、面積不足の問題があった | 本報告書の対象外として別に扱う（§3.3.3） |
| 既存基板の組み合わせ（案 A: XIAO nRF52840 Sense＋microSD＋LiPo） | PDM 1 個、BLE のみ、SD に常時保存 | 約 ¥7,000〜8,000/台（推定） | 約 17〜22 時間（推定）。厚み 16〜19 mm（推定）で C3 を超える | 採用せず（§3.3.4） |
| 既存基板の組み合わせ（案 B: Fanstel EV-WT02C40C 評価ボード） | カスタム基板トラックと同じモジュール | 約 ¥12,500〜13,700（計算、公称価格の合計） | 身に着けられない | 発注前の検証台として提案された。採否の記録なし |
| 既存基板（案 C: XIAO ESP32S3 Sense） | Wi-Fi・BLE、PDM 1 個、SD | ¥2,724（公称、売り切れ） | 300 mAh で約 4.2 時間（推定） | 不採用（電池） |
| **Earwitness compact** | nRF5340 モジュール＋PDM マイク 2 個＋microSD＋充電。Wi-Fi・OLED・振動なし。基板 33 × 33 mm | 見積もり 3 社（§5） | 約 19 時間（推定）、厚み約 11.95 mm（推定） | 設計完了。未発注 |

価格・仕様の出典は、各小節（§3.3）に置く。

### 3.3 各選択肢の詳細

#### 3.3.1 既製品とスマートフォンアプリ

Plaud NotePin、Notta Memo、Soundcore Work、Zoom F2、スマートフォンアプリによる記録は、指示書で検討対象として挙げられている。本リポジトリの作業記録には、これらの仕様、価格、検討結果、採用しなかった理由の記録がない。本報告書では仕様と理由を記載せず、付録 B の未確認事項（U-01〜U-05）として、Takuma からの補足を要する項目に挙げる。

#### 3.3.2 Omi（完成品）と、その基板設計の流用

出典: `omi_consumer_circuit_review_20261220.md`（検討日 2026-12-20。対象は BasedHardware/omi の `omi/hardware/consumer`、MIT、main ブランチを 2026-12-20 に取得）。完成品の価格は指示書。

**完成品**

| 項目 | 値 | 種別 |
|---|---|---|
| 価格 | 129 米ドル/台 | 指示書（取得日の記録なし） |
| 電池 | 150 mAh（直径 16 mm、厚み 6.1 mm） | 設計値 |
| 録音時間 | 約 8〜10 時間 | 推定（Clip の公称録音時間から逆算した平均電流 13〜17 mA で計算） |
| 外形 | 約 28.6 mm 径・厚み約 11 mm 前後 | 推定（部品寸法から。公称値の掲載なし） |
| 保存先 | SD NAND 512 MB | 設計値 |
| 国内価格・在庫・技適・月額料金 | — | 未確認 |
| 129 米ドルの製品が Omi Consumer 設計と同一か | — | 未確認 |

**基板設計の流用可能性**

| 項目 | Omi 主基板（設計値） | Earwitness compact の前提 |
|---|---|---|
| 外形 | 直径 21.0 mm 円形 | 33 × 33 mm |
| 層・板厚 | 4 層、0.59 mm | 4 層、0.8 mm |
| ビア | レーザーマイクロビア、埋め込みビアを含む | 貫通ビアのみ |
| 最小配線幅 | 0.0762 mm（3 mil） | 0.10 mm |
| 主要 IC | nRF5340 を WLCSP-95 で直接実装 | nRF5340 モジュール（LGA-65） |
| 受動部品 | 0201 が 97 個 | 最小 0402 |

作業記録の判断（推定と明記されている）: Omi の寸法は HDI と WLCSP によるもので、モジュール構成の通常工法では配置をそのまま再現できない。借りられるのは回路の考え方と部品の選び方である（同 §2、§6）。

Earwitness compact が Omi から採用したもの（`earwitness/earwitness_circuit_20261220.md` §2.1）:
- 充電 IC BQ25101（リニア充電、パワーパスなし）
- 3.3 V 降圧 TPS628438
- 周辺電源を TPS22916 負荷スイッチで個別に切る構成
- 電池電圧の抵抗分圧（1 MΩ / 499 kΩ）を ADC で読む方式

Omi と変えた点は §4.2 の表に置く。

#### 3.3.3 reSpeaker Clip と、その再現設計（カスタム基板トラック）

reSpeaker Clip 完成品の在庫状況は、本リポジトリに記録がない（付録 B U-06）。公開ファームウェアが基板に要求する依存先は次のとおり（`existing_board_study_20261220.md` §1）。

| 依存先 | ファームウェア上の扱い |
|---|---|
| nPM1300（充電、燃料計、マイク電源 LDO1、SD 電源 LDO2） | 無条件でビルドされる |
| PDM 2ch（1 本のバスで L/R） | 2ch で取り込み、遅延を合わせて 1ch に合成 |
| nRF7002（QSPI） | `CONFIG_WIFI_NRF70=y` で常にビルドされる |
| CH1115 OLED | 無くても起動は続く |
| 振動モーター | Kconfig で無効にできる |
| SD と 8 MB SPI NOR | 両方とも必須 |

Clip の電池容量は資料間で食い違う（公開ファームと `hardware.md` は 240 mAh、Seeed wiki は「170 mAh "240" cell」）。240 mAh の場合の平均電流は 240 ÷ 18 h ＝ 13.3 mA（normal）、240 ÷ 14 h ＝ 17.1 mA（enhanced）（計算。同 §1）。

カスタム基板トラック（Wi-Fi を含む Clip の再現設計）は、本報告書の対象外として別に扱われた。比較のために記録されている内容のみを示す（`existing_board_study_20261220.md` §5、`omi_consumer_circuit_review_20261220.md` §4、§6）。

| 項目 | 記録された値 |
|---|---|
| 構成 | Fanstel WT02C40C（nRF5340＋nRF7002 モジュール）＋nPM1300＋TPS63802（昇降圧） |
| 1 台の費用 | 約 ¥18,000（5 台実装、電池と OLED 込み、筐体・送料・関税は別）。5 台で約 ¥90,000 |
| 完成形の寸法 | 筐体 37.04 mm 角（計算値）× 厚み 12.2 mm 以下 |
| 機能 | Clip と同じ（Wi-Fi、2 マイク、enhanced モード、OLED、振動、USB） |
| 技適 | モジュールの TELEC 201-240778/00（Fanstel 仕様書記載。総務省 DB とは未照合） |
| 状態（2026-12-20 時点） | 配置と配線が未完了。面積不足の問題が未解決 |

#### 3.3.4 既存基板の組み合わせ

出典: `existing_board_study_20261220.md`（検討日 2026-12-20。価格・在庫は同日に実ページで確認）。

| 案 | 構成 | ファーム互換 | 電池・記録時間 | 完成形の寸法 | 1 台の費用 | 技適 | 帰結 |
|---|---|---|---|---|---|---|---|
| A | XIAO nRF52840 Sense＋microSD 基板＋LiPo（AllDayRec ファーム） | Clip ファームは使えない。Wi-Fi、2 マイク、enhanced、OLED、振動、本家アプリ互換が失われる | 250〜320 mAh。平均 10.4〜13.4 mA（AllDayRec 作者の実測、LR-P3）で約 17〜22 時間（推定） | 重ね置き 約 37 × 25 × 16〜19 mm、平置き 約 45 × 35 × 10〜12 mm（推定） | 約 ¥7,000〜8,000（推定） | 211-220207 | 採用せず。以前に「BLE だけだとちょっとあかん」と判断した経緯があり、機能の劣化として示すにとどめた。厚みが 12.2 mm を超える |
| B | Fanstel EV-WT02C40C＋PDM マイク 2 個＋SD 基板 | カスタム基板と同じモジュールで、ファームはほぼそのまま | 検証中は USB 給電 | 身に着けられない | 約 ¥12,500〜13,700（計算）。デバッガ別 | TELEC 201-240778/00（モジュール）。評価ボードとしての扱いは未確認 | カスタム基板発注前の検証台として提案。採否は Takuma の判断とされ、結果の記録なし |
| C | XIAO ESP32S3 Sense＋大容量 LiPo | ESP-IDF で全面書き直し | 64.5 mA（Seeed 公称、マイク＋SD）。300 mAh で約 4.2 時間、16 時間には約 1,150 mAh が必要（推定） | 約 55 × 38 × 15 mm、40 g 前後（推定） | ¥2,724（公称、売り切れ）＋電池＋ケース | 217-230892 | 不採用（電池） |
| C' | M5Stack Capsule v1.1 | C と同じ | 250 mAh、約 3.5 時間（推定） | 40 × 24 × 16.2 mm（公称、本体） | ¥3,905（公称） | v1.1 は未確認 | 不採用（C と同じ理由） |
| D | Thingy:53＋nRF7002 EB | 一部変更 | 1,350/1,500 mAh（資料で食い違い） | 厚み 20 mm 超（推定） | ¥13,918（公称合計） | 未確認 | SD が無く、外付けフラッシュ 8 MB で約 35 分（計算）。スマートフォン不在時に途切れる |
| E | nRF7002 DK / nRF5340 Audio DK | ほぼそのまま | — | 身に着けられない | ¥10,952 / ¥31,909（公称） | 未確認 | 身に着けられない |
| F | XIAO nRF54LM20A Sense | 移植が必要 | 公称値は無線動作時平均 3.87 mA のみ | 21 × 17.8 mm（基板のみ） | 15.90 米ドル（公称）。国内取り扱いは見つからず | 217-263222 | SD が無い |

作業記録の結論（同 §0）: 既存の基板だけで「nRF5340＋nRF7002、PDM マイク 2 個、SD、充電、身に着けられる寸法」をすべて満たすものはない。Wi-Fi・2 マイク・ファーム互換・12.2 mm 以下の厚みを要件として残す限り、既存基板案はカスタム基板トラックの条件を満たさない。

#### 3.3.5 Earwitness compact（モジュール構成のカスタム基板）

Wi-Fi を除いた構成で、Omi の電源の考え方と reSpeaker Clip の公開ファームウェアを組み合わせた基板。詳細は §4。

### 3.4 判断の経緯

| 日付 | 出来事 | 判断の主体と理由 | 出典 |
|---|---|---|---|
| 2026-12-19 | 検討開始 | — | 指示書 |
| 2026-12-20 以前（日付の記録なし） | BLE のみの構成を「ちょっとあかん」と判断 | Takuma | `existing_board_study_20261220.md` §0 |
| 2026-12-20 | 既存基板の調査。既存基板だけで全要件を満たすものはないと結論 | 作業記録の分析 | `existing_board_study_20261220.md` |
| 2026-12-20 | Omi Consumer の回路の読み解き。配置の流用は不可、電源の考え方は流用可と結論 | 作業記録の分析（推定と明記） | `omi_consumer_circuit_review_20261220.md` |
| 2026-12-20 | **Wi-Fi を外す** | Takuma の判断。「Wi-Fiは不要と決めた」。公開ページの記載では、用途が記録（ログ）でありリアルタイム文字起こしではないため、録音はカードに置いて USB か BLE で取り出す | 作業セッションでの Takuma の指示（2026-12-20）、`docs/index.html`「Design decisions」 |
| 2026-12-20 | Earwitness compact 構成（nRF5340 モジュール＋PDM マイク 2 基＋microSD＋充電、Wi-Fi・OLED・振動なし）で設計を開始。カスタム基板トラックは別に検討する | Takuma の判断 | 作業セッションでの Takuma の指示（2026-12-20）、`earwitness/earwitness_circuit_20261220.md` 冒頭 |
| 2026-12-20 | **LDO を入れない**。差し替え用フットプリント（DNP）のみ置く | Takuma の判断。「LDOは入れなくてよい」 | `earwitness/earwitness_circuit_20261220.md` §1、§2.2 |
| 2026-12-20 | 配置・配線、KiCad DRC 0 件 | — | `earwitness/earwitness_routing_20261220.md` §4 |
| 2026-12-20 | 製造前の確認（1 回目）: フットプリント照合で 4 点修正、回路図生成と ERC 0 件、In1 層の規則変更、JLC 製造基準のローカル DRC | — | `earwitness/earwitness_prefab_check_20261220.md` §0〜§8 |
| 2026-12-20 | **モジュールを DigiKey で購入し JLC に持ち込む** | Takuma の判断（作業記録では、手間の少ない JLC 先行注文を推奨していた） | `earwitness/earwitness_prefab_check_20261220.md` §9 冒頭、`earwitness/earwitness_routing_20261220.md` §2 |
| 2026-12-20 | 回路レビュー。32.768 kHz 水晶を 7 pF 品へ変更 | — | `earwitness/earwitness_prefab_check_20261220.md` §9.4 |
| 2026-12-20 | U4（SD 用負荷スイッチ）、D1（VBUS の ESD）、NTC 配置を変更し再配線（v5） | Takuma の依頼 | `earwitness/earwitness_prefab_check_20261220.md` §10 |
| 2026-12-20 | 3 業者の DFM チェックと見積もり取得（8 台） | — | `README.md`「Status」、指示書 |
| 2026-12-21 | 電池位置の確認。重なりの指摘は座標系の読み違いで、重なりは無いと確認 | — | `earwitness/battery_check_20261221.md` |

---

## 4. Earwitness compact の設計

### 4.1 構成と、各要素の採否

| 要素 | 採否 | 理由・根拠 | 出典 |
|---|---|---|---|
| nRF5340 モジュール Raytac MDBT53-1M | 採用 | 無線認証付きのモジュールを使い、基板側の RF 設計をアンテナ禁止域の確保に限る。技適 201-210873/00（BLE、Raytac 仕様書記載。総務省 DB とは未照合）。公開ファームと同じ nRF5340 | `docs/index.html`、`existing_board_study_20261220.md` §2 |
| PDM マイク TDK T3902 × 2 | 採用 | 電源 1.65〜3.63 V（公称）で、3.3 V のまま MCU と直結できる。Clip と同じ 1 本のバスで L/R を分ける方式を使える | `earwitness/earwitness_circuit_20261220.md` §2.2、§3 |
| microSD（Molex 104031-0811） | 採用 | 本体に保存し、スマートフォンが無くても記録を続ける | `earwitness/earwitness_circuit_20261220.md` §4.3 |
| 8 MB NOR フラッシュ W25Q64 | 採用 | ファーム切り離し後のイメージ 411,620 B に対し、内蔵 1 MB に MCUboot と本体 2 面を収めると余裕が約 56 KB。本家のパーティション表をそのまま使うため外部フラッシュを残す | `earwitness/firmware_scope_20261220.md` §4 |
| 充電 IC BQ25101 | 採用 | Omi と同じ。4.2 V、最大 250 mA、パワーパスなし | `earwitness/earwitness_circuit_20261220.md` §2.1 |
| 3.3 V 降圧 TPS628438 | 採用 | 静止電流 275 nA（公称）。VSET 249 kΩ で 3.3 V | 同上 |
| 負荷スイッチ TPS22916 × 3 | 採用 | SD、マイク、外部フラッシュの電源を個別に切る | 同上 |
| Wi-Fi（nRF7002） | 不採用 | Takuma の判断（§3.4）。失われる機能は §4.5 | 作業セッションでの指示（2026-12-20） |
| OLED（CH1115） | 不採用 | Earwitness compact 構成の決定に含まれる（2026-12-20）。個別の理由の記録はない。代わりに 2 色 LED を置く | `earwitness/earwitness_circuit_20261220.md` 冒頭、`earwitness/firmware_scope_20261220.md` §5 |
| 振動モーター | 不採用 | 同上。個別の理由の記録はない | 同上 |
| nPM1300（PMIC） | 不採用 | 充電 IC＋降圧＋負荷スイッチで代替する（Omi の構成）。カスタム基板トラックでは nPM1300 の QFN32（5 × 5 mm）が面積の大部分を占め、パスコンが 5.7〜8 mm 離れていた（設計値） | `earwitness/earwitness_circuit_20261220.md` §2、`omi_consumer_circuit_review_20261220.md` §4 |
| 昇降圧（buck-boost、TPS63802） | 不採用 | カスタム基板トラックで Wi-Fi モジュール用に置かれていた部品。Earwitness compact 構成では Wi-Fi が無く、3.3 V は降圧 TPS628438 で作る。不採用の個別の理由文は記録にない | `earwitness/earwitness_circuit_20261220.md` 冒頭、`omi_consumer_circuit_review_20261220.md` §6 |
| マイク用 LDO | 不採用（DNP の差し替え枠のみ） | Takuma の判断「LDOは入れなくてよい」。T3902 の電源除去比 −97 dBFS（217 Hz、公称）。後から差し替えられるよう X2SON-4 のフットプリント U5L を未実装で置いた。候補は TPS7A0231（3.1 V） | `earwitness/earwitness_circuit_20261220.md` §2.2、`earwitness/earwitness_routing_20261220.md` §3 |
| レベル変換（TXS0104） | 不採用 | マイクを 3.3 V で動かすため不要 | `earwitness/earwitness_circuit_20261220.md` §2.2 |

### 4.2 Omi の電源構成から変えた点

| 項目 | Omi | Earwitness compact | 理由（作業記録） |
|---|---|---|---|
| マイク電源の LDO（1.8 V）と TXS0104 | あり | なし | T3902 は 3.3 V で動作する |
| 分圧の下側を GPIO で切る | あり | なし（常時接続） | 常時電流 4.2 V ÷ 1.5 MΩ ＝ 2.8 µA（計算）。Omi の方式では GPIO を切ったとき AIN にピン上限を超える電圧がかかる |
| SD と NOR の SPI バス | 共有 | 別々（SPI4 と SPI3） | 本家 Clip ファームの割り当てを保つ |
| 電源断 | — | nRF5340 の System OFF＋ボタン起床 | PMIC が無いため ship mode の代わり |

出典: `earwitness/earwitness_circuit_20261220.md` §2.2。

### 4.3 基板仕様

| 項目 | 値 | 種別 | 出典 |
|---|---|---|---|
| 外形 | 33 × 33 mm、角 R3 | 設計値 | `earwitness/earwitness_routing_20261220.md` §4.1 |
| 層構成 | 4 層（信号 / GND / +3V3・信号 / 信号） | 設計値 | 同上 |
| 板厚 | 0.8 mm | 設計値 | 同上 |
| 実装 | 両面 | 設計値 | `earwitness/earwitness_circuit_20261220.md` §4.1 |
| 最小受動部品 | 0402 | 設計値 | `README.md` |
| 線幅 / 間隔 | 0.10 / 0.10 mm | 設計値 | `earwitness/earwitness_routing_20261220.md` §4.1 |
| ビア | 穴 0.3 / 径 0.5 mm、貫通のみ、ビアインパッドなし | 設計値 | 同上 |
| アンテナ禁止域 | 基板の全幅 × 3.7 mm、全層 | 設計値（Raytac の推奨に合わせた） | `earwitness/earwitness_prefab_check_20261220.md` §1.1 |
| 面付け | 2 × 2、ミシン目、82 × 82 mm | 設計値 | 同上 §4.3 |
| 最小ピッチ部品 | BQ25101、TPS22916（0.4 mm ピッチ DSBGA） | 公称 | `earwitness/earwitness_routing_20261220.md` §1 |

**部品点数**は、作業記録の時点と数え方によって次の値がある。

| 値 | 数え方 | 出典（記録の順） |
|---|---|---|
| 54 点 | 最初の部品表（配置検討時） | `earwitness/earwitness_circuit_20261220.md` 冒頭 |
| 57 部品 | 自動生成した回路図の部品数（DNP の U5L などを含む） | `earwitness/earwitness_prefab_check_20261220.md` §0 |
| 53 部品 × 4 枚 ＝ 212 点 | 1 回目の部品配置データ（CPL） | 同上 §4.3 |
| 56 部品（配置）、33 品目 | 公開ページの記載（最新の構成） | `docs/index.html`「The board」 |
| 32 品目 → 33 品目 | BOM の品目数。U4 を別品目にして +1 | `earwitness/earwitness_prefab_check_20261220.md` §4.3、§10.5 |

### 4.4 電源構成と電池の想定

```
VBUS（ポゴ） ─ F1 ─┬─ BQ25101 IN ── OUT ═ VBAT ═ 電池（保護回路付きセル）
       ESD D1      │
                   └─ 2.2 Ω ─ nRF5340 VBUS（USB 用）
VBAT ─ TPS628438（降圧 3.3 V）─ +3V3 ─┬─ nRF5340 VDD / VDDH
                                     ├─ TPS22916 ─ +3V3_SD
                                     ├─ TPS22916 ─ +3V3_MIC
                                     └─ TPS22916 ─ +3V3_FLASH
VBAT ─ 1 MΩ ─ AIN0 ─ 499 kΩ ─ GND
```

出典: `earwitness/earwitness_circuit_20261220.md` §2。

| 項目 | 値 | 種別・前提 | 出典 |
|---|---|---|---|
| 充電電流 | 135 AΩ ÷ 909 Ω ≈ 148〜149 mA | 計算（KISET 標準値 135 AΩ） | `earwitness/earwitness_circuit_20261220.md` §2.3、`earwitness/earwitness_prefab_check_20261220.md` §9.4.1 |
| 充電の温度範囲 | 0 °C 未満と 45 °C 超で停止（BQ25101 が単独で判断） | 公称 | `earwitness/earwitness_circuit_20261220.md` §2.3 |
| 電池 | 502030 級（20 × 30 × 5 mm）。セルは未選定、保護回路付きが前提 | 型番表記の公称 | `earwitness/battery_check_20261221.md`、指示書 |
| 電池容量 | 約 250 mAh | 一般的な販売表記（推定） | `earwitness/earwitness_circuit_20261220.md` §4.4、指示書 |
| 録音中の平均電流 | 約 13 mA | 推定（Clip の電池容量と公称録音時間からの逆算値を流用） | `earwitness/earwitness_circuit_20261220.md` §2.3、§4.4 |
| 録音時間 | 約 19 時間（250 mAh ÷ 13 mA） | 推定（目減りを考えない単純計算） | `earwitness/earwitness_circuit_20261220.md` §4.4 |
| System OFF 時の電池電流 | 10 µA 前後 | 推定（未測定） | `earwitness/firmware_scope_20261220.md` §3.4 |

**厚み（すべて推定。実物での確認なし）**

| 層 | 502030 級 | 402030 級 | 根拠 |
|---|---:|---:|---|
| 正面の壁 | 1.2 | 1.2 | 仮定 |
| 表面の最大高さ（モジュール） | 1.85 | 1.85 | Raytac 公称 |
| 基板 | 0.8 | 0.8 | 設計値 |
| 裏面部品＋すき間（microSD 1.42 が最大） | 1.6 | 1.6 | 販売店掲載値＋余裕 |
| 電池 | 5.0 | 4.0 | 型番表記の公称厚 |
| 背面の壁＋公差 | 1.5 | 1.5 | 仮定 |
| 合計 | 11.95（「約 12.0 mm」と表記） | 10.95（「約 11.0 mm」と表記） | 計算 |

出典: `earwitness/earwitness_circuit_20261220.md` §4.4、`earwitness/battery_check_20261221.md`。reSpeaker Clip の公表厚 11.7 mm に対し、502030 級で 0.25 mm 厚い（計算）。402030 級は容量約 200 mAh（一般的な表記、推定）。

**電池位置の確認（2026-12-21）**: 2026-12-20 の報告で「電池が充電パッドと約 1.6 mm 重なる」とした指摘は、配置検討用の座標系（y 上向き）を KiCad の座標系（y 下向き）として読んだ誤りだった。KiCad 座標で電池位置を y 5.6〜25.6 mm（x 1.5〜31.5 mm）に置くと、アンテナ禁止域まで 1.85 mm、充電パッドまで 0.75 mm 離れる（設計値）。基板・電池サイズ・端子位置は変更していない。電池とアンテナの距離に関する数値の推奨は Raytac のデータシートに無く、1.85 mm で通信距離に影響が出ないかは未検証（`earwitness/battery_check_20261221.md`）。

### 4.5 ファームウェアの削減内容と、失われた機能

出典: `earwitness/firmware_scope_20261220.md`（検討日 2026-12-20）。対象は reSpeaker Clip 公開ファームウェア（Zephyr / NCS v3.3.0）。

**変更の規模**: Kconfig スイッチ 3 個（`CONFIG_CLIP_FEAT_WIFI`、`CONFIG_CLIP_FEAT_DISPLAY`、`CONFIG_CLIP_FEAT_NPM1300`）、置き換えファイル 3 個（`stub_wifi.c`、`stub_display.c`、`battery_simple.c`）、既存ファイル 9 か所の条件分岐。差分は 13 ファイル、+718 / −13 行。振動は既存の `CONFIG_CLIP_HAPTIC_MOTOR_ENABLED=n` で無効化。

**ビルド結果（同一環境: NCS v3.3.0、Zephyr SDK 0.17.0）**

| ビルド | app Flash | app RAM | 署名イメージ | 種別 |
|---|---:|---:|---:|---|
| 本家（Wi-Fi・OLED あり、debug） | 約 915 KB | 約 437 KB | 928,012 B | 本家の記載値 / 以前の手元ビルド |
| Wi-Fi・OLED を外しただけ | 439,636 B | 299,720 B | 440,484 B | ビルドログ |
| Earwitness compact 切り離し全部 | 410,772 B | 297,840 B | 411,620 B | ビルドログ |

C コンパイラ警告 0 件。**実機での動作確認はしていない。** ビルドは clip ボードに Earwitness compact 相当のハードを当てる overlay で行った。

**失われる機能**

| 区分 | 失われるもの | 代わりに残るもの |
|---|---|---|
| Wi-Fi | AP / STA、UDP ファイル転送、UDP ストリーム、LAN 同期、Wi-Fi 関連 AT コマンド、スマートフォンアプリの Wi-Fi 高速同期 | BLE 転送、USB マスストレージ、USB CDC の AT。録音の取り出しは BLE か USB |
| OLED | 画面表示全部（録音中、エラー、ペアリング案内、電池残量） | 状態管理。LED 表示は未実装 |
| 振動 | ボタン操作・エラー時の振動 | なし |
| nPM1300 | クーロンカウンタ式の残量計、電池温度の読み取り、充電フェーズの報告、充電エラー解除、PMIC 割り込み | 電圧から残量を推定（精度は下がる）。充電状態は BQ25101 の CHG ピン。温度による充電停止は BQ25101 が単独で行う |
| シップモード | nPM1300 の ship mode（公称 sub-µA 級） | nRF5340 の System OFF（待機電流 10 µA 前後、推定） |

**ファームウェアの必須設定**（基板がこの前提で設計されている。同 §7）

| # | 設定 | 状態 |
|---|---|---|
| 1 | LFXO の内蔵負荷容量 7 pF | overlay に入れ、生成 DTS への反映を確認 |
| 2 | CHG_N と BTN の内部プルアップ | CHG は overlay 済み、BTN はボード定義作成時 |
| 3 | VBAT 測定の ADC 取得時間 20 µs 以上 | overlay は 40 µs |
| 4 | SD 電源のオフから再投入まで 10 ms 以上 | 未実装 |
| 5 | U4・U6 オフ中の SD・フラッシュ信号線を Low か Hi-Z | 未実装 |
| 6 | LED を PWM 調光しない | — |

### 4.6 設計上の既知の問題と対処

| # | 問題 | 発見の経緯 | 対処 | 状態 | 出典 |
|---|---|---|---|---|---|
| 1 | MDBT53 のパッド 5 の向きが Raytac 配布ライブラリと 90° 違っていた（0.4 × 0.55 mm を 0.55 × 0.4 mm に） | Raytac 配布の Eagle ライブラリとの照合 | Raytac の座標・寸法に置き換え | 済 | `earwitness/earwitness_prefab_check_20261220.md` §1.1 |
| 2 | アンテナ禁止域がモジュール幅＋左右 2 mm だけだった | Raytac の RF レイアウト推奨との照合 | 基板の全幅 × 3.7 mm に拡大し、再配線 | 済 | 同上 |
| 3 | W25Q64 の裏面パッドが 1.98 × 3.0 mm で、データシート最小 2.20 × 2.90 mm より小さい | Winbond データシート Rev. J との照合 | 2.2 × 3.0 mm に変更 | 済 | 同上 §1.2 |
| 4 | T3902 のメタルマスクがデータシート図 15 と違っていた | TDK データシートとの照合 | 図 15 どおりに修正 | 済 | 同上 §1.3 |
| 5 | 0.4 mm ピッチ DSBGA のソルダーレジスト幅 0.05 mm（JLC 最小 0.10 mm） | JLC 規則のローカル DRC（19 件） | 開口を 0.025 mm にし、0.10 / 0.12 mm に。位置ずれへの余裕は減る | 済 | 同上 §4.2 |
| 6 | U5L（DNP）のパッド間 0.12 mm（JLC 0.15 mm） | 同上 | 裏面パッドを φ0.48 mm に変更し約 0.17 mm（計算） | 済 | 同上 §9.1 |
| 7 | 32.768 kHz 水晶 X1A0000610002 の負荷容量 12.5 pF が、nRF5340 の上限 9 pF を超える | 回路レビュー | 同系列・同寸法の X1A0000610006（7 pF）に変更。ファームで内蔵 7 pF を設定 | 済 | 同上 §9.4.2、§10.3 |
| 8 | SD の負荷スイッチ U4（TPS22916CN）に放電機能が無く、電源の入れ直しでカードがリセットされないおそれ | 回路レビュー | 放電機能付き TPS22916CYFPR（放電 150 Ω typ）に変更。再投入まで 10 ms 以上あける | 済（JLC 在庫 27 個、取得日 2026-12-20） | 同上 §9.4.3、§10.1 |
| 9 | VBUS の ESD9B5.0 の動作電圧上限が 5.0 V | 回路レビュー | Littelfuse SP1005-01ETG（動作電圧 6.0 V）に変更 | 済 | 同上 §10.1 |
| 10 | 電池温度用 NTC（RT1）が電池の端にあり、基板の温度を測る | 回路レビュー | 電池の真下（16.2, 12.8）に移し、4.5 × 4.5 mm の部品禁止枠を設定。熱伝導ギャップパッドで電池と接触させる（品番未定） | 配置は済、パッドは未選定 | 同上 §10.2 |
| 11 | In1（GND 層）に速い信号と電源線が 77.9 mm 通っていた | 内層の解析スクリプト | In1 には変化の遅い信号だけを通す規則にし、v5 で In1 107.5 mm（すべて静的信号）、切れ目上の通過の最大 3.9 mm、In1 と In2 の重なり 0 か所 | 済 | 同上 §3、§10.4 |
| 12 | BQ25101 にパワーパスが無い。電池無しで USB 接続時の電源が不安定になるおそれ（推定）。録音しながら充電すると、システム負荷約 13 mA が終了判定（約 15 mA）に近く、充電が 10 時間の安全タイマーまで続く可能性（推定） | 回路設計・レビュー | 対処なし。実機で確認 | 未対処 | `earwitness/earwitness_circuit_20261220.md` §2.3、`earwitness/earwitness_prefab_check_20261220.md` §9.4.3 |
| 13 | 降圧 U3 の EN が VBAT に直結され常時オン。過放電防止は電池の保護回路とファームの低電圧停止のみ | 回路レビュー | 保護回路付き電池を前提とする | 前提条件として残る | 同上 |
| 14 | W25Q64 の /CS にプルアップが無い | 回路レビュー | 対処なし（実害は小さいと推定） | 未対処 | 同上 |
| 15 | `earwitness_netlist.md` で nRESET を P0.18 につないでいた | 自己点検 | モジュールの専用パッド 6 に修正（`gen_pcb.py` を正とする） | 済 | `earwitness/earwitness_circuit_20261220.md` §5 |

### 4.7 検査の結果

**ローカル検査（設計ファイルに対する検査、最新版 v5、検討日 2026-12-20）**

| 検査 | 結果 | 出典 |
|---|---|---|
| KiCad DRC | 違反 0、未接続 0 | `earwitness/earwitness_prefab_check_20261220.md` §10.4 |
| 回路図と基板の一致 | 0 件 | 同上 |
| ERC | 0 件 | 同上 |
| JLC の公表製造能力値で作った DRC 規則（基板 / 2 × 2 パネル） | 0 / 0 | 同上 |
| アンテナ禁止域の銅 | 0 | 同上 |

JLC 規則の DRC は、作業者が JLC の能力ページの値を KiCad の規則ファイルに書き写したもので、JLC 自身の DFM ではない。

**業者の DFM チェック**

- 3 業者（JLCPCB、PCBWay、NextPCB）での DFM チェックは 2026-12-20 に実施された（`README.md`「Status」、指示書）。
- **警告の件数と内容は本リポジトリに記録されていない。** このため、警告を「製造能力内だが DFM 基準では警告となる項目」と「発注前に確認すべき項目」に切り分けることは、本報告書ではできない（付録 B U-07）。
- 補足: `earwitness/earwitness_prefab_check_20261220.md` §9.3 と §10.6 には「外部の DFM と見積もりは未実施（ブラウザ操作の手段が無かった）」と書かれている。これは同ファイル作成時点の状態で、その後に実施された（`README.md`）。

**作業記録から分かる範囲での区別**

| 区分 | 項目 | 根拠 |
|---|---|---|
| 公表された製造能力の範囲内 | 0.4 mm ピッチ DSBGA（JLC Standard PCBA は最小 0.3 mm、Economic は 0.5 mm で不可） | `earwitness/earwitness_routing_20261220.md` §1 |
| 同上 | 線幅・間隔 0.10 mm（JLC 4 層最小 0.09 mm） | `earwitness/earwitness_prefab_check_20261220.md` §4.2 |
| 同上 | ビア 0.3 / 0.5 mm（割高条件「外径 0.45 mm 未満」に当たらない） | 同上 |
| 同上 | 面付け 82 × 82 mm（Standard PCBA 最小 70 × 70 mm）、レール 5 mm、治具穴、フィデューシャル、ミシン目 | 同上 §4.3 |
| 範囲内だが余裕が小さい | DSBGA 周りのレジスト幅 0.10 mm（U2）は JLC 最小値と同じ | 同上 §4.2 |
| 範囲内だが余裕が小さい | U5L のパッド間 約 0.17 mm（基準 0.15 mm）、DNP | 同上 §9.1 |
| 発注前に確認が要る | 部品の回転（CPL）。KiCad と JLC で 0° の向きが違うことがある | 同上 §4.4 |
| 発注前に確認が要る | 0.8 mm 4 層の層構成（JLC の能力ページに記載なし）、インピーダンス非管理 | 同上 |
| 発注前に確認が要る | 表面処理（ENIG の要否と追加料金） | 同上 |
| 発注前に確認が要る | PCBWay と NextPCB が Y 座標が負の CPL を読めるか | 同上 §9.3 |
| 発注前に確認が要る | DSBGA が X 線検査の対象になるか（見積もりの前提） | 同上 §5.2 |

### 4.8 調達

| 部品 | 経路・状況（取得日 2026-12-20） | 出典 |
|---|---|---|
| MDBT53-1M（U1） | Takuma の判断で DigiKey マーケットプレイス（販売元 Raytac、7.00 米ドル/個、在庫 25）から購入し JLC に持ち込む。JLC 在庫 0、JLC 先行注文は 14.93 米ドル/個 | `earwitness/earwitness_routing_20261220.md` §2、`earwitness/earwitness_prefab_check_20261220.md` §9.2 |
| 持ち込みの条件 | JLC の委託手数料（申告額の 2%、最低 10 米ドル、返金なし）、輸入関税・VAT 13% の預り金（返金あり）。委託品は JLC の同型番在庫と混ぜられない。取り出しは申告額の 30%（最低 30 米ドル） | `earwitness/earwitness_routing_20261220.md` §2 |
| 納期 | DigiKey は注文後約 14 日で出荷（公称）。その後 JLC への国際輸送、JLC の価格審査 2 営業日 | 同上 |
| TPS22916CYFPR（U4） | JLC 在庫 27 個。8 台で 8 個使用 | `earwitness/earwitness_prefab_check_20261220.md` §10.1 |
| TPD2E2U06（USB D± の ESD） | JLC 在庫 350 個 | 同上 §5.1 |

### 4.9 ケースの案

基板と 502030 級電池から、本体は 37.2 × 37.2 × 11.95 mm（推定）とした。装着方法の異なる 4 案を印刷用データ（STL）として作成した。**どの案にするかは決まっていない。** 印刷・試着はしていない（`README.md`「Case」、`docs/index.html`「Wearing it」）。

| 案 | 装着方法 | マイクの向き | 記録された未解決点 |
|---|---|---|---|
| A Clip | 背面のクリップで服の縁に留める | 常に外向き | クリップの力、PETG のクリープ |
| B Tag | 紐で首から下げる | 回転すると内向きになりうる | 擦れる音 |
| C Pocket | 胸ポケットに入れ、上部 11 mm を出す | ポケットの縁より上 | ポケットが要る。LED が隠れる |
| D Badge | 社員証入れの上部 | 裏返ると内向きになりうる | 社員証を着ける場面に限られる |

STL と KiCad モデルの干渉は、4 案とも 145,768 頂点で 0（スクリプトで確認）。ただし 3D モデルの無い部品（モジュール、マイク、microSD ソケット、フラッシュ）は、外形とデータシート上の高さの箱で代用している（`earwitness/battery_check_20261221.md`）。

---

## 5. 費用

### 5.1 3 業者の見積もり（見積取得日 2026-12-20、8 台）

出典: 指示書（2026-12-21、Takuma 提供）、`README.md`。見積書そのものは本報告書の作成者は見ていない。

| 項目 | JLCPCB | PCBWay | NextPCB |
|---|---|---|---|
| 見積額 | 371.19 米ドル | 198.52 米ドル＋部品代 | 421.50 米ドル＋送料 |
| 内訳 | PCB 84.45＋部品 110.13＋実装関連 164.11＋DHL 12.50 | 部品代以外の内訳は記録なし | 記録なし |
| 部品代 | 含む（U1 を除く） | 含まない。レビュー後に確定 | 含む（U1 を除く） |
| U1（MDBT53）の扱い | 部品代と搭載費を除く（持ち込み） | 記録なし（BOM では「Customer supplied」と記載して準備） | 除く |
| 送料 | DHL 12.50（推定値として見積もりに含む） | 記録なし | 含まない |
| 納期 | 記録なし | 記録なし | 記録なし |
| レビュー待ちの項目 | 記録なし | 部品代 | 見積もり全体（レビュー中） |
| 確定状況 | 下記の注を参照 | 部品代が未確定 | レビュー中 |

公開ページ（`docs/index.html`「Status」）には「3 社のうち 1 社は確定、2 社はレビュー中」とあり、確定した社名は明記されていない。PCBWay と NextPCB の条件にレビュー待ちの記載があることから、確定しているのは JLCPCB と読めるが、記録上の明記はない。

JLCPCB の内訳の合計は 84.45＋110.13＋164.11＋12.50＝371.19 米ドルで、見積額と一致する（計算）。PCBWay の BOM での U1 の扱いは `earwitness/earwitness_prefab_check_20261220.md` §9.3。

各社の公表情報（取得日 2026-12-20。基板ファイルを入れない状態での記載）として、組立の納期は JLC「4 日以上」、PCBWay「24 時間から数週間」、NextPCB「部品がそろってから約 7 営業日」（別の表では 14 営業日以上と記載が食い違う）、日本への DHL は PCBWay 3〜7 営業日、NextPCB 2〜4 営業日とされている（`earwitness/earwitness_prefab_check_20261220.md` §9.3）。これらは今回の見積もりの納期ではない。

### 5.2 見積もり取得前の作業者の試算（JLC、8 台）

出典: `earwitness/sourcing/estimate/estimate.py`（2026-12-20 22:41 更新版の出力）。種別は estimate.py の記号に従う（N＝公称、C＝計算、E＝推定）。

| 項目 | 種別 | 下限 | 上限 |
|---|---|---:|---:|
| PCB 4 層 0.8 mm、82 × 82 mm パネル 5 枚 | E | 8.00 | 40.00 |
| PCBA セットアップ（両面） | N | 51.12 | 51.12 |
| ステンシル（両面） | N | 16.42 | 16.42 |
| はんだ点 1,688 × 0.0016 | C | 2.70 | 2.70 |
| フィーダー装着 33 品目 × 1.53 | C | 50.49 | 50.49 |
| X 線検査 40 個 × 0.82 | C | 32.80 | 32.80 |
| 治具 2 個（両面） | N | 16.42 | 16.42 |
| 梱包 | C | 0.50 | 0.51 |
| ハンドリング料（条件付き） | N | 0.00 | 14.93 |
| 部品（MDBT53 以外）× 8 台 | C | 89.86 | 112.32 |
| 部品の端数・ロス分 | E | 2.00 | 10.00 |
| 送料（日本） | E | 20.00 | 45.00 |
| 小計（モジュール除く） | | 290.31 | 392.71 |
| モジュール経路 A: DigiKey 7.00 × 8＋送料 ¥4,643＋持ち込み手数料最低 10 | C/E | 95.02 | 99.16 |
| **合計（経路 A）** | | **385.33** | **491.87** |

前提: PCB はパネル 5 枚（JLC 最小枚数）、組立はパネル 2 枚。為替は 1 米ドル 140〜160 円（推定）。輸入時の消費税と通関手数料、電池、ケースは含まない（`earwitness/earwitness_prefab_check_20261220.md` §5.2）。

### 5.3 固定費が総額に占める割合（作業者の試算による）

この割合は §5.2 の作業者の試算から計算したもので、見積もりの内訳ではない。JLCPCB の見積もりの「実装関連 164.11 米ドル」は、本リポジトリで項目別に分解されていない。

| 固定費の範囲 | 金額 | 経路 A 下限 385.33 に対する割合 | 経路 A 上限 491.87 に対する割合 |
|---|---:|---:|---:|
| セットアップ 51.12＋ステンシル 16.42＋フィーダー 50.49＋治具 16.42 | 134.45 | 34.9% | 27.3% |
| 上記＋X 線検査 32.80 | 167.25 | 43.4% | 34.0% |

計算式: 割合 ＝ 固定費の合計 ÷ 経路 A の合計 × 100。X 線検査は「40 個 × 0.82 米ドル」で台数に比例するが、指示書の区分に合わせて含めた行も示した。

### 5.4 Omi 購入との比較

| 項目 | Earwitness compact（JLCPCB 見積もり） | Omi（完成品） |
|---|---|---|
| 台数 | 8 | 1 |
| 支出総額 | 371.19 米ドル（U1、U1 搭載費、電池、ケース、輸入時の消費税を除く） | 129 米ドル（送料・税・月額料金の有無は未確認） |
| 1 台あたり | 46.40 米ドル（371.19 ÷ 8、計算） | 129 米ドル |
| U1 を経路 A で加えた 1 台あたり | 58.28〜58.79 米ドル（(371.19＋95.02〜99.16) ÷ 8、計算。見積額と作業者試算の合算で、U1 搭載費・電池・ケース・消費税を除く） | — |
| 状態 | 未製造・未検証 | 完成品 |
| 電池・録音時間 | 約 250 mAh、約 19 時間（推定） | 150 mAh、約 8〜10 時間（推定） |

計算から導かれる事実:
- 1 台あたりの金額は Earwitness compact の方が低い（46.40 米ドル、U1 込みで 58.28〜58.79 米ドル、いずれも除外項目あり）。
- 支出総額は Earwitness compact の方が高い（JLCPCB 見積もりだけで Omi 1 台の 2.88 倍、371.19 ÷ 129）。Earwitness compact は最小でも 8 台分の支出が発生する。
- Omi の録音時間の推定値（約 8〜10 時間）は、終日（記録上の目安 16 時間以上）に届かない。Earwitness compact の約 19 時間も推定で、実測はない。
- この比較の後に、どちらを選ぶかの判断は記録されていない。発注・購入はしていない。

---

## 6. 現在の状態と残された課題

### 6.1 現在の状態（2026-12-21 時点）

| 段階 | 状態 |
|---|---|
| 回路・配置・配線・回路図 | 完了（DRC / ERC / 一致検査 0 件） |
| ファームウェア | ビルドのみ完了。実機での実行なし。Earwitness compact 用ボード定義と LED 表示は未作成 |
| 業者の DFM と見積もり | 3 社から取得（2 社はレビュー中） |
| 発注 | していない |
| 製造 | していない |
| 実機検証 | していない |
| ケース | 4 案の STL。未選定、未印刷、未試着 |

### 6.2 発注前に必要な確認

| # | 項目 | 内容 | 出典 |
|---|---|---|---|
| P1 | DFM 警告の切り分け | 3 社の警告の件数と内容を記録し、製造能力内の警告と対処が要る警告に分ける | §4.7 |
| P2 | 電池の選定 | 502030 級の保護回路付きセルの型番。NTC（RT1）が電池の下に入るかの確認 | `earwitness/earwitness_prefab_check_20261220.md` §10.2 |
| P3 | 放熱（熱伝導ギャップ）パッドの選定 | 約 1.1 mm の隙間（計算）に入れる 1.5 mm 厚程度（推定）の品番 | 同上 |
| P4 | 部品在庫 | U4 TPS22916CYFPR（JLC 在庫 27）、TPD2E2U06（在庫 350）、MDBT53（DigiKey 在庫 25） | §4.8 |
| P5 | U1 支給の物流 | DigiKey での購入、JLC 香港倉庫への輸送、委託手数料と預り金、価格審査。PCBWay・NextPCB への支給方法 | §4.8 |
| P6 | ケースと取り付け方法 | 4 案からの選択、印刷と試着、microSD の切り欠き、ポゴピンのガイド | §4.9 |
| P7 | 製造条件 | CPL の回転確認、表面処理（ENIG）、0.8 mm 4 層の層構成 | §4.7 |
| P8 | PCBWay の部品代と NextPCB のレビュー結果 | 総額と納期の確定 | §5.1 |
| P9 | 輸入時の費用 | 消費税 10% と通関手数料 | §2 C8 |

### 6.3 実機でしか確認できない事項

| # | 項目 | 確認方法（作業記録の記載） | 出典 |
|---|---|---|---|
| H1 | 録音ノイズ | 無音時のノイズ量を測る。v4 では PDM_DIN と LED_R の 11 mm の重なりが懸念とされた（v5 で内層の重なりは 0 か所、切れ目上の通過は最大 3.9 mm） | `earwitness/earwitness_prefab_check_20261220.md` §3.3、§10.4 |
| H2 | アンテナ | 通信距離（RSSI）を電池あり・なしで比べる。電池とアンテナ禁止域の距離 1.85 mm の影響 | `earwitness/battery_check_20261221.md` |
| H3 | 水晶の周波数偏差 | 浮遊容量 0.2〜1 pF（推定）で −9〜−46 ppm（計算）。−20 ppm より遅ければ内蔵容量を 6 pF に下げる | `earwitness/firmware_scope_20261220.md` §7 |
| H4 | SD の再起動 | U4 の放電で +3V3_SD が下がり、カードがリセットされるか（時定数約 1.5 ms、0.3 V まで約 3.6 ms、計算） | 同上 |
| H5 | 充電と温度 | 録音中の充電終了判定、電池無し USB 接続時の挙動、NTC の温度追従 | `earwitness/earwitness_circuit_20261220.md` §2.3、`earwitness/earwitness_prefab_check_20261220.md` §9.4.3、§10.7 |
| H6 | 電池時間 | 録音中の平均電流、System OFF 時の電流、電圧と残量の対応曲線、充電中の電圧補正値（70 mV は推定） | `earwitness/firmware_scope_20261220.md` §3.3、§5 |
| H7 | マイクの遅延合わせ | 間隔 25 mm で Clip と同じパラメータが使えるか | `earwitness/earwitness_circuit_20261220.md` §3 |

---

## 付録 A 出典一覧

### A.1 外部資料

取得日は各作業記録の記載による。作業記録に個別の日付がないものは、その作業記録の検討日（2026-12-20）を取得日とした。

**価格・在庫（取得日 2026-12-20）**

| # | 資料 | URL |
|---|---|---|
| 1 | スイッチサイエンス XIAO nRF52840 Sense（¥3,069、在庫 87） | https://www.switch-science.com/products/8146 |
| 2 | スイッチサイエンス XIAO ESP32S3 Sense（¥2,724、売り切れ） | https://www.switch-science.com/products/8969 |
| 3 | スイッチサイエンス XIAO nRF54L15 Sense（¥3,069、在庫 14） | https://www.switch-science.com/products/10703 |
| 4 | Seeed XIAO nRF54LM20A Sense（USD 15.90） | https://www.seeedstudio.com/Seeed-Studio-XIAO-nRF54LM20A-Sense-p-6840.html |
| 5 | スイッチサイエンス M5Capsule v1.1（¥3,905、在庫 53） | https://www.switch-science.com/products/11252 |
| 6 | DigiKey JP EV-WT02C40C（¥9,670.10、在庫 19） | https://www.digikey.jp/en/products/detail/fanstel-corp/EV-WT02C40C/26639088 |
| 7 | DigiKey JP WT02C40C（¥3,908.30、在庫 623） | https://www.digikey.jp/ja/products/detail/fanstel-corp/WT02C40C/26639091 |
| 8 | DigiKey JP THINGY53（¥11,898.70、在庫 39） | https://www.digikey.jp/ja/products/detail/nordic-semiconductor-asa/THINGY53/15211700 |
| 9 | DigiKey JP nRF7002 DK（¥10,951.60） | https://www.digikey.jp/ja/products/detail/nordic-semiconductor-asa/NRF7002-DK/17748188 |
| 10 | DigiKey JP nRF5340 DK（¥9,050.80） | https://www.digikey.jp/ja/products/detail/nordic-semiconductor-asa/NRF5340-DK/13544603 |
| 11 | Tindie Raytac AN7002Q-DB-5340（$27.88） | https://www.tindie.com/products/bluetooth-wifi-module-store/nrf7002nrf5340-wifi-bluetooth-module-devkit/ |
| 12 | スイッチサイエンス Adafruit PDM マイク（¥1,210、在庫 4） | https://www.switch-science.com/products/5892 |
| 13 | スイッチサイエンス microSD 基板（¥671、在庫 25） | https://www.switch-science.com/products/8826 |
| 14 | スイッチサイエンス Conta microSD（¥440、在庫 56） | https://www.switch-science.com/products/10770 |
| 15 | Amazon.co.jp EEMB 502030 250 mAh（¥1,199） | https://www.amazon.co.jp/dp/B08FD3V6TF |
| 16 | Amazon.co.jp EEMB 402535 320 mAh（¥999） | https://www.amazon.co.jp/dp/B086STRBQ1 |
| 17 | DigiKey MDBT53-1M（US$7.00、在庫 25、マーケットプレイス） | https://www.digikey.jp/ja/products/detail/raytac/MDBT53-1M/16603005 、https://www.digikey.com/en/products/detail/raytac/MDBT53-1M/16603005 |
| 18 | JLCPCB 部品ページ MDBT53-1M（C5355663、在庫 0、US$14.93） | https://jlcpcb.com/partdetail/RAYTAC-MDBT531M/C5355663 |

**消費電流・技術資料（取得日 2026-12-20）**

| # | 資料 | URL |
|---|---|---|
| 19 | Seeed wiki XIAO ESP32S3（64.5 mA） | https://wiki.seeedstudio.com/xiao_esp32s3_getting_started/ |
| 20 | AllDayRec（10.4、13.4、27.3 mA の実測、LR-P3 の寸法） | https://github.com/suyiiyii/alldayrec |
| 21 | nRF5340 データシート 消費電流の章 | https://docs.nordicsemi.com/r/bundle/ps_nrf5340/page/chapters/current_consumption/doc/current_consumption.html |
| 22 | nRF5340 Product Specification（2026-05-21 版。LFXO の負荷容量 typ 7 / max 9 pF） | docs.nordicsemi.com（作業記録に個別 URL の記載なし） |
| 23 | Raytac MDBT53 データシート | https://www.raytac.com/product/ins.php?index_id=139 |
| 24 | Raytac MDBT53 Footprint & Design Guide (241021) | https://www.raytac.com/document/act.php?act=1&index_id=74 |
| 25 | Winbond W25Q64JV データシート Rev. J | https://www.winbond.com/resource-files/w25q64jv%20revj%2003272018%20plus.pdf |
| 26 | TDK InvenSense T3902 データシート DS-000357 Rev 1.0（LCSC 掲載版） | https://wmsc.lcsc.com/wmsc/upload/file/pdf/v2/lcsc/2401291125_TDK-InvenSense-MMICT390200012_C3171752.pdf |
| 27 | TI BQ25101 データシート | https://www.ti.com/lit/ds/symlink/bq25101.pdf |
| 28 | TI TPS62843 データシート | https://www.ti.com/lit/ds/symlink/tps62843.pdf |
| 29 | TI TPD2E2U06 データシート | https://www.ti.com/lit/ds/symlink/tpd2e2u06.pdf |
| 30 | Littelfuse TVS カタログ（SP1005）、Epson FC-12M 資料、TI TPS22916 / TPS7A02 データシート | 作業記録に URL の記載なし（`earwitness/hw/verify/ds2/` に保存と記載） |

**技適（取得日 2026-12-20。総務省 DB とは未照合）**

| # | 資料 | URL |
|---|---|---|
| 31 | 211-220207（XIAO nRF52840 Sense） | https://files.seeedstudio.com/Seeed_Certificate/documents_certificate/102010469-TELEC.pdf |
| 32 | 217-230892（XIAO ESP32S3 Sense） | https://files.seeedstudio.com/Seeed_Certificate/documents_certificate/113991115-TELEC.pdf |
| 33 | 217-263222（XIAO nRF54LM20A Sense） | https://files.seeedstudio.com/Seeed_Certificate/documents_certificate/100018440-TELEC.pdf |
| 34 | WT02C40C 仕様書 v0.99（TELEC 201-240778/00） | https://static1.squarespace.com/static/561459a2e4b0b39f5cefa12e/t/675c09dfd31bf94dcb0d39fd/1734085096189/WT02C40C+Product+Specifications.pdf |
| 35 | MDBT53 仕様書（201-210873/00） | https://cdn.sparkfun.com/assets/9/7/0/8/6/_nRF5340__MDBT53-1M___MDBT53-P1M_Spec__Ver.D_.pdf |

**製造業者の公表情報（取得日 2026-12-20）**

| # | 資料 | URL |
|---|---|---|
| 36 | JLCPCB PCB Assembly Capabilities | https://jlcpcb.com/capabilities/pcb-assembly-capabilities |
| 37 | JLCPCB PCB Capabilities | https://jlcpcb.com/capabilities/pcb-capabilities |
| 38 | JLCPCB BGA Design Guidelines | https://jlcpcb.com/help/article/BGA-Design-Guidelines---PCB-Layout-Recommendations-for-BGA-packages |
| 39 | JLCPCB Q&A「196 BGA 0.4 mm pitch can you do it」 | https://jlcpcb.com/help/answers/detail/196-BGA-0.4-mm-pitch-can-you-do-it |
| 40 | JLCPCB PCB Assembly Price（ページの更新日 2026-10-22） | https://jlcpcb.com/help/article/pcb-assembly-price |
| 41 | JLCPCB 4 Layer PCB | https://jlcpcb.com/features/4-layer-pcb |
| 42 | JLCPCB Shipping Methods and Delivery Time | https://jlcpcb.com/help/article/Shipping-Methods-and-Delivery-Time |
| 43 | JLCPCB How to consign parts / PCBA parts sourcing instruction | https://jlcpcb.com/help/article/how-to-consign-parts-to-jlcpcb 、https://jlcpcb.com/help/article/pcba-parts-sourcing-instruction |
| 44 | JLCPCB Global Sourcing | https://jlcpcb.com/help/article/how-to-use-jlcpcb-global-sourcing-parts-service |
| 45 | JLCDFM | https://jlcdfm.com/ |
| 46 | PCBWay PCB Assembly / Assembly Capabilities / Panel Requirements / Shipping | https://www.pcbway.com/pcb-assembly.html 、https://www.pcbway.com/assembly-capabilities.html 、https://www.pcbway.com/pcb_prototype/Panel_Requirements_for_Assembly.html 、https://www.pcbway.com/shipping_method_guide.aspx |
| 47 | NextPCB PCB Assembly Services / Shipment | https://www.nextpcb.com/pcb-assembly-services 、https://www.nextpcb.com/shipment |
| 48 | pcbtools.eu PCB price comparison（第三者） | https://pcbtools.eu/pcb-price-comparison |
| 49 | JLCPCB 部品検索 API の応答（部品の在庫・単価） | `earwitness/sourcing/jlc_*_20261220.json` に保存 |

**オープン設計・ファームウェア**

| # | 資料 | URL・取得日 |
|---|---|---|
| 50 | Omi Consumer ハードウェア文書 | https://docs.omi.me/doc/hardware/consumer （2026-12-20） |
| 51 | BasedHardware/omi `omi/hardware/consumer`（MIT） | https://github.com/BasedHardware/omi （main ブランチ、2026-12-20 取得） |
| 52 | reSpeaker Clip 公開ファームウェア（Apache-2.0） | https://github.com/Seeed-Studio/reSpeaker_Clip （パッチの基準コミット ea4e9f2、2026-12-18） |

**依頼者からの情報**

| # | 資料 | 内容 |
|---|---|---|
| 53 | 指示書（2026-12-21、Takuma 提供） | 目的・制約、3 社の見積もり金額（見積取得日 2026-12-20）、Omi 完成品 129 米ドル、DFM 実施、電池の想定。見積書の原本は本報告書の作成者は見ていない |
| 54 | 作業セッションでの Takuma の指示（2026-12-20） | Wi-Fi を外す判断、LDO を入れない判断、モジュールの DigiKey 購入と JLC への持ち込み、カスタム基板トラックの別扱い |

### A.2 本リポジトリ内の作業記録

| ファイル | 内容 | 検討日 |
|---|---|---|
| `existing_board_study_20261220.md`（非公開） | 既存基板の比較、カスタム基板トラックとの比較 | 2026-12-20 |
| `omi_consumer_circuit_review_20261220.md`（非公開） | Omi Consumer の回路の読み解き | 2026-12-20 |
| `earwitness/earwitness_circuit_20261220.md` | Earwitness compact の構成、部品選定、配置、厚み | 2026-12-20 |
| `earwitness/earwitness_routing_20261220.md` | 配線、JLC の実装能力、モジュールの調達経路 | 2026-12-20 |
| `earwitness/earwitness_prefab_check_20261220.md` | 製造前の確認、回路レビュー、部品変更、試算 | 2026-12-20（同日 3 回の追補） |
| `earwitness/firmware_scope_20261220.md` | ファームウェアの切り離し範囲、必須設定 | 2026-12-20 |
| `earwitness/battery_check_20261221.md` | 電池位置の確認 | 2026-12-21 |
| `earwitness/sourcing/estimate/estimate.py` | 試算の計算スクリプト（2026-12-20 22:41 更新） | 2026-12-20 |
| `earwitness/sourcing/estimate/estimate_20261220.md` | 試算の出力（2026-12-20 21:34 時点。estimate.py より古い） | 2026-12-20 |
| `README.md` | 状態表、見積もり表、ケース | 2026-12-21 時点の内容 |
| `docs/index.html` | 公開ページ（ケース案 A〜D、設計判断、図） | 2026-12-21 時点の内容 |

（非公開）の 2 件は、別に進めているカスタム基板の検討に触れるため、リポジトリに含めていない。本文に引用した値は、この 2 件の記載をそのまま写したものである。

### A.3 作業記録間の食い違い

| 項目 | 記載 A | 記載 B | 扱い |
|---|---|---|---|
| 試算のフィーダー品目数と部品代 | `estimate_20261220.md`（21:34）: 32 品目 48.96、部品 91.46〜114.32、経路 B 合計 410〜513 | `estimate.py`（22:41）の出力: 33 品目 50.49、部品 89.86〜112.32、経路 B 合計 410〜512 | 新しい estimate.py の出力を本文に使用。経路 A の合計 385〜492 は両方で同じ |
| 経路 A の 1 台あたり | `earwitness_prefab_check` §5.2 表: 48〜51 / 61〜64（経路 A・B をまとめた行） | 同 §9.2 と estimate.py: 48〜62（48.2〜61.5） | 経路 A は 48.2〜61.5 |
| 業者 DFM の実施 | `earwitness_prefab_check` §9.3、§10.6: 未実施 | `README.md`: 2026-12-20 に実施済み | 前者は作成時点の状態。後者が新しい |
| 部品点数 | 54 / 57 / 53 / 56 | — | §4.3 の表に併記 |
| 充電電流 | `earwitness_circuit` §2.3: 約 148 mA | `earwitness_prefab_check` §9.4.1: 約 149 mA | 同じ式（135 ÷ 909 ＝ 148.5）の丸めの違い |
| 筐体の外形 | カスタム基板トラック: 37.04 mm 角（計算値） | Earwitness compact: 37.2 mm 角 | 別の設計の値 |
| reSpeaker Clip の電池容量 | 240 mAh（公開ファーム、hardware.md） | 170 mAh "240" cell（Seeed wiki） | 未確定のまま両方を記載 |

---

## 付録 B 推定値・未確認事項の一覧

### B.1 推定値

| # | 値 | 本文の箇所 | 種別 | 前提・確認方法 |
|---|---|---|---|---|
| E-01 | 電池容量 約 250 mAh（502030 級） | §4.4 | 推定 | 一般的な販売表記。セル選定後にデータシートで確認 |
| E-02 | 厚み 11.95 mm（約 12.0 mm） | §4.4、§4.9 | 推定 | 壁厚 1.2 / 1.5 mm は仮定、部品高さは公称。試作品で実測 |
| E-03 | 録音中の平均電流 約 13 mA | §4.4、§4.6 #12 | 推定 | Clip の 240 mAh ÷ 18 h を流用。試作品で電流測定 |
| E-04 | 録音時間 約 19 時間 | §3.2、§4.4、§5.4 | 推定 | 250 mAh ÷ 13 mA、容量の目減りなし。試作品で連続録音試験 |
| E-05 | System OFF 時の電池電流 10 µA 前後 | §4.4、§4.5 | 推定 | 部品の公称値の合計。試作品で測定 |
| E-06 | 充電中の電圧補正 70 mV | §6.3 H6 | 推定 | 本家ファームの予備の式。実機で測り直す |
| E-07 | 水晶の偏差 −9〜−46 ppm | §6.3 H3 | 推定（浮遊容量 0.2〜1 pF を仮定した計算） | 試作品で周波数を測定 |
| E-08 | NTC と電池の隙間 約 1.1 mm、パッド厚 1.5 mm 程度 | §6.2 P3 | 計算・推定 | RT1 の高さは LCSC 掲載値からの推定。電池・パッド選定後に確認 |
| E-09 | 試算の PCB 費 8〜40 米ドル、送料 20〜45 米ドル、端数 2〜10 米ドル、為替 140〜160 円 | §5.2 | 推定 | 公表値なし。見積もりで置き換え |
| E-10 | 部品の数量割引 0.8 倍 | §5.2 | 推定 | 試算の部品下限に適用 |
| E-11 | Omi の録音時間 約 8〜10 時間 | §3.3.2、§5.4 | 推定 | 150 mAh ÷ 13〜17 mA |
| E-12 | Omi の外形 約 28.6 mm 径・厚み約 11 mm | §3.3.2 | 推定 | 部品寸法から |
| E-13 | 既存基板案 A の記録時間 約 17〜22 時間、寸法、費用 ¥7,000〜8,000 | §3.2、§3.3.4 | 推定 | 電流は他者の別基板での実測。XIAO での実測なし |
| E-14 | 既存基板案 C の記録時間 約 4.2 時間、必要容量 約 1,150 mAh | §3.3.4 | 推定 | Seeed 公称 64.5 mA、使用可能容量 90% |
| E-15 | カスタム基板トラックの 1 台 約 ¥18,000 | §3.2、§3.3.3 | 推定 | 5 台実装、電池と OLED 込み |
| E-16 | 電池無し USB 接続時の電源不安定、録音中充電の終了判定 | §4.6 #12 | 推定 | データシートの記述から。実機で確認 |
| E-17 | JLC 見積もりの DHL 12.50 米ドル | §5.1 | 見積もり内の推定値 | 見積もりに推定として記載 |

### B.2 未確認事項

| # | 事項 | 本文の箇所 | 種別 | 前提・確認方法 |
|---|---|---|---|---|
| U-01 | Plaud NotePin の仕様・価格・検討結果・採用しなかった理由 | §3.2、§3.3.1 | 未確認 | 本リポジトリに記録なし。Takuma からの補足が必要 |
| U-02 | Notta Memo の同上 | 同上 | 未確認 | 同上 |
| U-03 | Soundcore Work の同上 | 同上 | 未確認 | 同上 |
| U-04 | Zoom F2 の同上 | 同上 | 未確認 | 同上 |
| U-05 | スマートフォンアプリによる記録の同上 | 同上 | 未確認 | 同上 |
| U-06 | reSpeaker Clip 完成品の在庫切れ（時期、確認先）と価格 | §3.2、§3.3.3 | 未確認 | 同上 |
| U-07 | 3 社の DFM 警告の件数と内容 | §4.7、§6.2 P1 | 未確認 | 本リポジトリに記録なし。各社の DFM 結果を保存して切り分ける |
| U-08 | 3 社の見積もりの納期、PCBWay の部品代と U1 の扱い、NextPCB の送料とレビュー結果 | §5.1 | 未確認 | 見積書で確認 |
| U-09 | Omi 完成品 129 米ドルの取得日・送料・税・月額料金・技適・国内在庫、Omi Consumer 設計との同一性 | §3.3.2、§5.4 | 未確認 | 販売ページで確認 |
| U-10 | 技適番号と総務省 DB の照合（MDBT53 201-210873/00 ほか） | §3.3.4、§4.1 | 未確認 | 総務省の技適 DB で照合 |
| U-11 | アンテナ性能と、電池までの 1.85 mm の影響 | §4.4、§6.3 H2 | 未確認 | 試作品で RSSI を電池あり・なしで比較 |
| U-12 | 録音ノイズ | §6.3 H1 | 未確認 | 試作品で無音時ノイズを測定 |
| U-13 | SD の電源再投入でのカードのリセット | §6.3 H4 | 未確認 | 試作品で確認 |
| U-14 | NTC の温度追従と充電停止 | §6.3 H5 | 未確認 | 試作品で確認 |
| U-15 | 電池の型番、熱伝導パッドの品番 | §6.2 P2、P3 | 未確認 | 選定 |
| U-16 | microSD ソケットとボタンのメーカー図面での外形 | §4.1 | 未確認 | メーカー図面で確認 |
| U-17 | DSBGA が JLC の X 線検査の対象になるか | §4.7 | 未確認 | JLC に確認 |
| U-18 | CPL の部品回転、0.8 mm 4 層の層構成、ENIG の追加料金 | §4.7、§6.2 P7 | 未確認 | 各社の見積もり画面・問い合わせ |
| U-19 | U4 TPS22916CYFPR の発注時点の在庫（取得日の在庫 27 個） | §4.8、§6.2 P4 | 未確認 | 発注時に再照会 |
| U-20 | ファームウェアの実機動作（Earwitness compact 用ボード定義、LED 表示は未作成） | §4.5 | 未確認 | ボード定義作成後に実機で確認 |
| U-21 | 目立たなさと予算の数値条件 | §2 C6、C9 | 未確認 | 記録なし。Takuma からの補足が必要 |
| U-22 | ケース案の選択、印刷と試着 | §4.9 | 未確認 | 印刷して試着 |
| U-23 | マイク間隔 25 mm での遅延合わせのパラメータ | §6.3 H7 | 未確認 | 試作品で確認 |
| U-24 | BLE でのデータ取り出し速度（Wi-Fi を外したことによる影響） | §4.5 | 未確認 | 実効速度を測定。作業記録では BLE の実効速度は見積もれないとされている |
