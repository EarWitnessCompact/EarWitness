# Earwitness compact 部品表・ネット・配置チェック（earwitness_design.py の出力）

基板 33 x 33 mm、角 R3、4 層、0.8 mm 厚

## 部品

| Ref | 値 | 型番 | LCSC | パッケージ | 面 | 寸法注記 |
|---|---|---|---|---|---|---|
| U1 | nRF5340 module | MDBT53-1M | C5355663 (JLC在庫0) | LGA-65 14.3x9.3 | A | Raytac 図面 |
| L1 | 10uH | MWSD1608FE100KT | C2836050 | 0603 | A |  |
| L2 | 10uH | MWSD1608FE100KT | C2836050 | 0603 | A |  |
| C1 | 1uF | 0402 X5R 6.3V | basic | 0402 | A |  |
| C2 | 1uF | 0402 X5R 6.3V | basic | 0402 | A |  |
| C3 | 4.7uF | 0603 X5R 10V | basic | 0603 | A |  |
| C4 | 100nF | 0402 X7R | basic | 0402 | A |  |
| C5 | 4.7uF | 0603 X5R 10V | basic | 0603 | A |  |
| R1 | 2.2R | 0402 | basic | 0402 | A |  |
| R2 | 27R | 0402 | basic | 0402 | A |  |
| R3 | 27R | 0402 | basic | 0402 | A |  |
| Y1 | 32.768kHz | 1610/2012 水晶 (在庫品を別途選定) | - | SMD1610 | A | 仮: 2012 なら 2.6x1.7 |
| J0 | pogo pads x4 | 金めっきパッド (部品なし) | - | pad D2.4 x4 | B | 2x2, pitch 3.5 |
| F1 | 0.5A fuse | 0603 fuse | - | 0603 | A |  |
| D1 | ESD VBUS | ESD9B5.0ST5G | - | SOD-923 | A |  |
| D2 | ESD D+/D- | TPD2E2U06DCKR | - | SC-70-5 | A |  |
| U2 | charger 4.2V | BQ25101YFPR | C478468 | DSBGA-6 1.6x0.9 | A |  |
| C6 | 1uF | 0402 X5R 10V (IN) | basic | 0402 | A |  |
| C7 | 2.2uF | 0402 X5R 6.3V (OUT) | basic | 0402 | A |  |
| R4 | 909R 1% | 0402 (ISET=148mA) | basic | 0402 | A |  |
| U3 | buck 3.3V | TPS628438DRLR | C38060243 | SOT-563 | A |  |
| L3 | 1uH | LQM18PN1R0MFRL | C307603 | 0603 | A |  |
| C8 | 4.7uF | 0603 X5R 10V (Cin) | basic | 0603 | A |  |
| C9 | 10uF | 0603 X5R 6.3V (Cout) | basic | 0603 | A |  |
| R5 | 249k 1% | 0402 (VSET=3.3V) | basic | 0402 | A |  |
| U4 | load sw SD | TPS22916CNYFPR | C2655476 | DSBGA-4 0.78 | A |  |
| U5 | load sw MIC | TPS22916CNYFPR | C2655476 | DSBGA-4 0.78 | A |  |
| U6 | load sw FLASH | TPS22916CNYFPR | C2655476 | DSBGA-4 0.78 | A |  |
| C10 | 1uF | 0402 (load sw in) | basic | 0402 | A |  |
| R8 | 1M 1% | 0402 VBAT top | basic | 0402 | A |  |
| R9 | 499k 1% | 0402 VBAT bottom | basic | 0402 | A |  |
| C14 | 100nF | 0402 AIN | basic | 0402 | A |  |
| SW1 | button | TS3819ZJ (160gf) | C6386917 | SMD | A | assumed 3.7x2.9 本体 |
| D3 | LED green | 0402 LED | - | 0402 | A |  |
| D4 | LED red | 0402 LED | - | 0402 | A |  |
| R6 | 1k | 0402 | basic | 0402 | A |  |
| R7 | 1k | 0402 | basic | 0402 | A |  |
| J1 | microSD | Molex 104031-0811 | C585350 | SMD push-pull | B | 11.95x11.40 (販売店値) 開口を下辺に |
| C15 | 10uF | 0603 (SD VDD) | basic | 0603 | B |  |
| C16 | 100nF | 0402 (SD VDD) | basic | 0402 | B |  |
| R12 | 47k | 0402 SD pull-up | basic | 0402 | B |  |
| R13 | 47k | 0402 SD pull-up | basic | 0402 | B |  |
| R14 | 47k | 0402 SD pull-up | basic | 0402 | B |  |
| R15 | 47k | 0402 SD pull-up | basic | 0402 | B |  |
| R16 | 22R | 0402 SD CLK series | basic | 0402 | B |  |
| U7 | SPI NOR 8MB | W25Q64JVXGIQ | C2940195 | XSON-8 4x4 | B |  |
| C17 | 100nF | 0402 (NOR) | basic | 0402 | B |  |
| MK1 | PDM mic L | MMICT390200012 (T3902) | C3171752 | LGA 3.5x2.65 | B | bottom port: PCB 穴 0.6mm |
| MK2 | PDM mic R | MMICT390200012 (T3902) | C3171752 | LGA 3.5x2.65 | B | bottom port: PCB 穴 0.6mm |
| C18 | 100nF | 0402 (MK1) | basic | 0402 | B |  |
| C19 | 100nF | 0402 (MK2) | basic | 0402 | B |  |
| RT1 | NTC 10k B3380 | NCP15XH103F03RC | - | 0402 | B | 電池に密着 |
| BT | battery pads | B+ / B- はんだパッド | - | pad 2x3 x2 | B |  |
| TP | test pads | SWDIO SWCLK RESET VDD GND TX RX | - | pad D1.0 x7 | B | pitch 1.4 |

## ネット

| ネット | 接続 |
|---|---|
| VBUS_IN | J0.1 F1.1 |
| VBUS | F1.2 D1.1 U2.IN C6.1 R1.1 |
| VBUS_MCU | R1.2 C5.1 U1.VBUS |
| USB_DP_C | J0.3 D2.IO1 R2.1 |
| USB_DM_C | J0.2 D2.IO2 R3.1 |
| USB_DP | R2.2 U1.D+ |
| USB_DM | R3.2 U1.D- |
| VBAT | U2.OUT C7.1 BT.B+ U3.VIN C8.1 U3.EN R8.1 |
| ISET | U2.ISET R4.1 |
| TS | U2.TS RT1.1 |
| CHG_N | U2.CHG U1.P0.26 |
| SW | U3.SW L3.1 |
| +3V3 | L3.2 U3.VOS C9.1 U1.VDD U1.VDDH C3.1 C4.1 U4.VIN U5.VIN U6.VIN C10.1 R6.1 R7.1 TP.VDD |
| VSET | U3.VSET R5.1 |
| DCC | U1.DCC L1.1 |
| DECR | L1.2 U1.DECR C1.1 |
| DCCD | U1.DCCD L2.1 |
| DECD | L2.2 U1.DECD C2.1 |
| XL1 | U1.P0.00 Y1.1 |
| XL2 | U1.P0.01 Y1.2 |
| VBAT_SENSE | R8.2 R9.1 C14.1 U1.P0.04 |
| +3V3_SD | U4.VOUT J1.VDD C15.1 C16.1 R12.1 R13.1 R14.1 R15.1 |
| +3V3_MIC | U5.VOUT MK1.VDD MK2.VDD C18.1 C19.1 MK1.SELECT |
| +3V3_FLASH | U6.VOUT U7.VCC C17.1 |
| EN_SD | U4.ON U1.P1.07 |
| EN_MIC | U5.ON U1.P1.14 |
| EN_FLASH | U6.ON U1.P0.27 |
| PDM_CLK | U1.P1.10 MK1.CLK MK2.CLK |
| PDM_DIN | U1.P1.11 MK1.DATA MK2.DATA |
| SD_SCK_MCU | U1.P0.06 R16.1 |
| SD_SCK | R16.2 J1.CLK |
| SD_MOSI | U1.P0.08 J1.CMD R12.2 |
| SD_MISO | U1.P0.07 J1.DAT0 R13.2 |
| SD_CS | U1.P0.09 J1.DAT3 R14.2 |
| SD_DAT1 | J1.DAT1 R15.2 |
| SD_DAT2 | J1.DAT2 R15.2 |
| NOR_SCK | U1.P0.22 U7.CLK |
| NOR_MOSI | U1.P0.24 U7.DI |
| NOR_MISO | U1.P0.23 U7.DO |
| NOR_CS | U1.P0.20 U7.CS |
| NOR_WP | U1.P0.19 U7.WP |
| NOR_HOLD | U1.P0.21 U7.HOLD |
| BTN | U1.P1.15 SW1.1 |
| LED_G | U1.P1.06 D3.K |
| LED_G_A | D3.A R6.2 |
| LED_R | U1.P1.08 D4.K |
| LED_R_A | D4.A R7.2 |
| SWDIO | U1.SWDIO TP.SWDIO |
| SWCLK | U1.SWDCLK TP.SWCLK |
| RESET | U1.P0.18 TP.RESET |
| UART_TX | U1.P1.05 TP.TX |
| UART_RX | U1.P1.04 TP.RX |
| GND | J0.4 D1.2 D2.GND U2.VSS R4.2 C6.2 C7.2 BT.B- U3.GND C8.2 C9.2 R5.2 C3.2 C4.2 C5.2 C1.2 C2.2 U1.GND U4.GND U5.GND U6.GND C10.2 R9.2 C14.2 SW1.2 J1.VSS C15.2 C16.2 U7.GND C17.2 MK1.GND MK2.GND MK2.SELECT C18.2 C19.2 RT1.2 TP.GND |

## MCU ピン割り当て

| nRF5340 ピン | 用途 | 本家 Clip との関係 |
|---|---|---|
| P1.10 | PDM_CLK | Clip と同じ |
| P1.11 | PDM_DIN | Clip と同じ |
| P0.22/P0.24/P0.23 | SPI3 SCK/MOSI/MISO (NOR) | Clip と同じ |
| P0.20/P0.19/P0.21 | NOR CS/WP/HOLD | Clip と同じ |
| P0.27 | EN_FLASH (flash_vdd) | Clip と同じ |
| P0.06/P0.08/P0.07 | SPI4 SCK/MOSI/MISO (SD) | Clip と同じ |
| P0.09 | SD CS | Clip と同じ |
| P1.15 | ボタン | Clip と同じ |
| P1.05/P1.04 | UART0 TX/RX (テストパッド) | Clip と同じ |
| P0.00/P0.01 | 32.768 kHz 水晶 | Clip と同じ |
| P1.14 | EN_MIC (mic_vdd) | Clip ではレベル変換器 EN |
| P1.07 | EN_SD (sd_vdd) | 新規 |
| P0.04 (AIN0) | VBAT_SENSE | Clip では I2C1 SDA |
| P0.26 | CHG_N (BQ25101) | 新規 |
| P1.06 | LED 緑 | Clip では振動 |
| P1.08 | LED 赤 | Clip では oled_vdd |

## 配置チェック結果

- 部品数 54、ネット数 53
- 面 A: 部品の占有（コートヤード合計）235 mm² + キープアウト 61 mm² / 基板 1081 mm² = 27%
- 面 B: 部品の占有（コートヤード合計）302 mm² + キープアウト 49 mm² / 基板 1081 mm² = 32%
- 違反: 0 件
