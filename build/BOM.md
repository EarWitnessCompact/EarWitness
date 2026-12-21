# Earwitness compact — parts list and cost

[日本語の組み立て手順](ASSEMBLY.ja.md) · [Assembly guide](ASSEMBLY.md) · [Safety and known limits](SAFETY.md) · [Licenses](LICENSES.md)

> [!IMPORTANT]
> Nothing here has been ordered, bought, printed or built. Stock and prices are JLCPCB/LCSC figures queried on 20–21 Dec 2026 and will have moved. Every cost below is a quote or an estimate, never an invoice.

## 1. On the board (assembled by the board maker)

The assembler fits all of these from the files in [`earwitness/hw/dfm/`](../earwitness/hw/dfm/). `bom_jlc.csv` carries the LCSC numbers; the PCBWay and NextPCB kits made by `make_upload_kits.py` carry maker and part number instead.

"Stock" is LCSC stock on the query date. **Low** means under 5,000, where an order of a few boards still works but a restock could take weeks.

| Ref | Part | Maker part number | LCSC | Stock | Alternative | If it runs out |
|---|---|---|---|---:|---|---|
| U1 | Bluetooth module, nRF5340 | Raytac MDBT53-1M | — (consigned) | — | **None on this footprint.** The board, the antenna keep-out and the firmware pin map are drawn for it | Buy from DigiKey (USD 7.00 each on 20 Dec, plus shipping about ¥4,600) and send it to the assembler, or pre-order it through JLC Global Sourcing (USD 14.93 each). See section 4 |
| MK1, MK2 | PDM microphone, bottom port | TDK InvenSense T3902 | C3171752 | 4,650 (low) | Another bottom-port PDM microphone with the same footprint and pin order. **Check the pin map against the datasheet before swapping**; none has been checked | DigiKey or Mouser stock the T3902 |
| U7 | 64 Mbit SPI NOR flash | Winbond W25Q64JVXGIQ | C2940195 | 4,010 (low) | Another 64 Mbit SPI NOR in WSON-8 4 × 4 mm. The firmware reads the JEDEC ID: change `jedec-id` in `trial_earwitness.overlay` to match (verification item F-01) | Or leave U7 off: the recorder works without the flash, but the firmware will log an error until it is removed from the devicetree |
| U2 | Li-ion charger | TI BQ25101YFPR | C478468 | 4,479 (low) | None checked. Other BQ2510x variants differ in charge voltage or features: check before swapping | DigiKey or Mouser |
| U4 | Load switch with output discharge (microSD) | TI TPS22916CYFPR | C2680319 | **27 (very low)** | TPS22916CNYFPR (C2655476, as U5 and U6): same footprint and pins, but no output discharge, so the card rail drains more slowly. The firmware already waits 20 ms before powering the card back on; measure the rail before relying on it | Order this part first, or buy it from DigiKey and consign it with U1 |
| U5, U6 | Load switch (microphones, flash) | TI TPS22916CNYFPR | C2655476 | 2,975 (low) | TPS22916CYFPR (with discharge) also fits | DigiKey or Mouser |
| U3 | 3.3 V buck converter | TI TPS628438DRLR | C38060243 | 4,471 (low) | None checked. The output voltage is set by R5 (249 kΩ) for this part only | DigiKey or Mouser |
| D2 | USB ESD protection | TI TPD2E2U06DCKR | C1855726 | **350 (low)** | Any 2-channel 5.5–6 V USB ESD diode in SOT-323 with the same pinout | DigiKey or Mouser |
| D1 | VBUS surge diode | Littelfuse SP1005-01ETG | C126835 | 8,704 | Any 5–6 V unidirectional TVS in 0402/SOD-882 | — |
| J1 | microSD socket | Molex 104031-0811 | C585350 | 35,382 | — | — |
| J2 | USB-C socket, mid-mount | Amphenol 12401948E412A | C3197899 | 3,880 (low) | None checked: the board notch is cut for this part | DigiKey or Mouser |
| J3 | Battery socket, 2-pin, 1.20 mm | Molex 78171-0002 (Pico-EZmate) | C505023 | 31,739 | — | — |
| Y1 | 32.768 kHz crystal, 7 pF | Epson X1A0000610006 | C99009 | 146,767 | Any 2.0 × 1.2 mm 32.768 kHz crystal with 7 pF load. The nRF5340 uses its internal load capacitors, set in the firmware | — |
| SW1 | Push switch, top-actuated, 5.1 × 5.1 × 1.5 mm | XKB TS-1187A-B-A-B | C318884 | 664,345 | Any 5.1 × 5.1 mm 4-pad SMD tact switch **1.5 mm tall**. A taller switch hits the front cover | — |
| L1, L2 | 10 µH 0603 | MWSD1608FE100KT | C2836050 | 3,866 (low) | Any 10 µH 0603 ferrite-core inductor rated ≥ 100 mA | — |
| L3 | 1 µH 0603 | Murata LQM18PN1R0MFRL | C307603 | 11,970 | Any 1 µH 0603 rated ≥ 0.9 A (the fitted part is rated 950 mA [N-LCSC]) | — |
| F1 | Fuse 0.5 A 0603 | Littelfuse 0467.500NRHF | C151138 | 37,814 | — | — |
| RT1 | NTC 10 kΩ, B 3380, 0402 | HNTC0402-103F3380FB | C49247681 | 181,170 | Any 10 kΩ NTC with B ≈ 3380–3435 | — |
| R4 | Charge current set, 1.5 kΩ 1 % | 0402WGF1501TCE | C25867 | 1,467,062 | 1.6 kΩ gives about 84 mA (see [SAFETY.md](SAFETY.md)) | — |
| R5, R8, R9, R18, R19 | 249 kΩ, 1 MΩ, 499 kΩ, 5.1 kΩ ×2, all 1 % | see `bom_jlc.csv` | — | > 220,000 | 1 % parts of the same value | — |
| D3, D4 | LED green, red, 0402 | LTST-C281KGKT, NCD0402R1 | C160479, C130719 | 47,369 / 254,509 | Any 0402 LEDs | — |
| C, R (other) | Capacitors and resistors 0402/0603 | see `bom_jlc.csv` | — | high | Same value, voltage and size | — |
| U5L | Optional LDO footprint (microphone rail) | — | — | — | **Not fitted** | — |

Parts per board at the 1-piece price: **USD 22.23**, of which the module is USD 7.00 ([`bom_cost.csv`](../earwitness/hw/dfm/out/bom_cost.csv)).

## 2. Off the board (you buy these)

| # | Part | What to look for | Where | Price |
|---|---|---|---|---|
| 3 | Battery | EEMB **LP402030**: 3.7 V Li-polymer, 31 × 20.5 × 4.3 mm max, 180 mAh min, **with a protection circuit**. 3.8 g (maker's figure) | EEMB distributors, Akizuki and others in Japan | Not checked |
| — | Battery plug | Molex Pico-EZmate housing **78172-0002** (LCSC C505024) and 2 contacts **78172-0410** or **-0411** (C505105 / C565266, for 28–30 AWG wire) | LCSC | about USD 0.13 the set |
| 4 | Gap pad | Silicone thermal pad, about 3 W/mK, 2 mm thick, cut to 2.8 × 2.6 mm | Any electronics shop | small [A] |
| — | Microphone seals | Closed-cell foam (PORON or similar), 0.5 mm thick, two rings 2.2 mm outside / 0.9 mm inside | Craft or electronics shop; cut with leather punches | small [A] |
| 6 | Magnets | Neodymium disc **8 mm × 2 mm, grade N42**, nickel-plated. **6 per device**: 2 in the device, 2 in the clip plate, 2 in the keeper | Magnet shops, online | about ¥15–40 each [A] |
| 1, 5, 7, 8 | Case parts | Print in PETG from [`docs/stl/`](../docs/stl/) | Your printer or a print service | 14.2 g of PETG for all four parts [D], about ¥45 at ¥3/g [A] |
| — | Glue | Cyanoacrylate (for the magnets), and a little for the clip leaf if it creeps | — | — |

## 3. Cost per device, 8 devices

All figures in USD. The rate used for yen is ¥150 = USD 1 [A].

| Item | Per device | Source and conditions |
|---|---:|---|
| Board and assembly | 32.63 | JLCPCB quote of 20 Dec 2026 for 8 boards: PCB 84.45 + assembly 164.11 + DHL 12.50 (estimate) = 261.06. **That quote was for the board before the 21 Dec changes** (USB-C, battery socket, B1 layout). Not re-quoted |
| Board parts except the module | 15.23 | `bom_cost.csv`, 1-piece LCSC prices. JLC's quote for the earlier BOM was 110.13 / 8 = 13.77 |
| Module | 12.15 | DigiKey 7.00 + shipping ¥4,643 / 8 + consignment fee USD 10 / 8 (20 Dec 2026 estimate) |
| Battery | — | Price not checked |
| Battery plug and contacts | 0.13 | LCSC 1-piece prices, 21 Dec 2026 |
| Magnets ×6 | 0.60–1.60 | [A] ¥15–40 each |
| PETG, gap pad, foam, glue | about 0.50 | [A] |
| **Total, without the battery** | **about 61–62** | Plus import tax and the battery |

The earlier per-device estimate (20 Dec, before the quotes) was USD 48–62 with the module consigned: [estimate_20261220.md](../earwitness/sourcing/estimate/estimate_20261220.md).

## 4. If a part is hard to get

- **The module (U1) is the one part that cannot be swapped.** JLC does not stock it; order it from DigiKey and consign it, or pre-order it through JLC. Consigned parts have to reach the assembler before assembly starts; allow time for shipping [A].
- **U4 (TPS22916CYFPR) had 27 in stock.** Order it early, consign it, or fit the CN version (no discharge) and check the card rail.
- **D2 (TPD2E2U06) had 350 in stock.** Enough for a few panels; for more, use another SOT-323 USB ESD diode with the same pinout.
- PCBWay and NextPCB buy parts themselves from maker part numbers (`dfm/upload/pcbway/bom.csv`), so LCSC stock does not limit them.

The raw query results are in [`earwitness/sourcing/`](../earwitness/sourcing/) (`jlc_*.json`).
