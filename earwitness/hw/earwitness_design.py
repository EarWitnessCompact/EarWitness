#!/usr/bin/env python3
"""Earwitness compact board (2026-12-20): netlist, BOM and placement feasibility check.

One source for three outputs:
  earwitness_netlist.md     parts, nets, pin assignment (Japanese report tables)
  earwitness_placement.png  both board sides, courtyards and keep-outs
  printed report      overlaps, edge clearances, area use, net sanity

The placement is a feasibility study, not a layout: rectangles are courtyards
(body + pads + 0.25 mm), coordinates in mm, origin = board lower-left, side
"A" = front (faces outward, case front with mic holes), side "B" = back
(faces the battery). Footprint sizes marked "assumed" are not from a
drawing yet.
"""
import sys
from collections import defaultdict

BOARD_W, BOARD_H = 33.0, 33.0      # board outline (case 37.2 sq, wall 1.6, 0.5 play)
CORNER_R = 3.0
EDGE_MIN = 0.3                     # copper/part to board edge (JLC standard)
PART_GAP = 0.15                    # extra gap between courtyards (assembly)

# ---------------------------------------------------------------- parts ---
# ref: (value, part number, LCSC, package, side, cx, cy, w, h, size_note)
P = {}
def part(ref, value, mpn, lcsc, pkg, side, cx, cy, w, h, note=""):
    P[ref] = dict(value=value, mpn=mpn, lcsc=lcsc, pkg=pkg, side=side,
                  cx=cx, cy=cy, w=w, h=h, note=note, pins={})

C0402 = (1.6, 1.0)
C0603 = (2.3, 1.3)

# --- MCU module (side A, antenna end at the top edge) ---
part("U1", "nRF5340 module", "MDBT53-1M", "C5355663 (JLC在庫0)", "LGA-65 14.3x9.3", "A",
     16.5, 33.0 - 14.3 / 2, 9.8, 14.8, "Raytac 図面")
part("L1", "10uH", "MWSD1608FE100KT", "C2836050", "0603", "A", 12.4, 16.6, *C0603)
part("L2", "10uH", "MWSD1608FE100KT", "C2836050", "0603", "A", 15.0, 16.6, *C0603)
part("C1", "1uF", "0402 X5R 6.3V", "basic", "0402", "A", 12.4, 15.0, *C0402)
part("C2", "1uF", "0402 X5R 6.3V", "basic", "0402", "A", 15.0, 15.0, *C0402)
part("C3", "4.7uF", "0603 X5R 10V", "basic", "0603", "A", 17.8, 16.6, *C0603)
part("C4", "100nF", "0402 X7R", "basic", "0402", "A", 20.2, 16.6, *C0402)
part("C5", "4.7uF", "0603 X5R 10V", "basic", "0603", "A", 17.8, 15.0, *C0603)
part("R1", "2.2R", "0402", "basic", "0402", "A", 20.2, 15.0, *C0402)
part("R2", "27R", "0402", "basic", "0402", "A", 22.3, 16.6, *C0402)
part("R3", "27R", "0402", "basic", "0402", "A", 22.3, 15.0, *C0402)
part("Y1", "32.768kHz", "1610/2012 水晶 (在庫品を別途選定)", "-", "SMD1610", "A",
     9.9, 21.0, 2.0, 1.4, "仮: 2012 なら 2.6x1.7")

# --- power (side A, lower right) ---
part("J0", "pogo pads x4", "金めっきパッド (部品なし)", "-", "pad D2.4 x4", "B",
     27.75, 3.85, 6.3, 6.3, "2x2, pitch 3.5")
part("F1", "0.5A fuse", "0603 fuse", "-", "0603", "A", 30.0, 8.0, *C0603)
part("D1", "ESD VBUS", "ESD9B5.0ST5G", "-", "SOD-923", "A", 30.0, 10.2, 1.4, 1.0)
part("D2", "ESD D+/D-", "TPD2E2U06DCKR", "-", "SC-70-5", "A", 26.6, 8.0, 2.6, 2.6)
part("U2", "charger 4.2V", "BQ25101YFPR", "C478468", "DSBGA-6 1.6x0.9", "A",
     27.0, 12.4, 2.0, 1.3)
part("C6", "1uF", "0402 X5R 10V (IN)", "basic", "0402", "A", 29.8, 12.4, *C0402)
part("C7", "2.2uF", "0402 X5R 6.3V (OUT)", "basic", "0402", "A", 24.4, 12.4, *C0402)
part("R4", "909R 1%", "0402 (ISET=148mA)", "basic", "0402", "A", 27.0, 14.2, *C0402)
part("U3", "buck 3.3V", "TPS628438DRLR", "C38060243", "SOT-563", "A", 27.0, 18.4, 2.2, 2.2)
part("L3", "1uH", "LQM18PN1R0MFRL", "C307603", "0603", "A", 27.0, 21.2, *C0603)
part("C8", "4.7uF", "0603 X5R 10V (Cin)", "basic", "0603", "A", 30.0, 18.4, *C0603)
part("C9", "10uF", "0603 X5R 6.3V (Cout)", "basic", "0603", "A", 24.2, 18.4, *C0603)
part("R5", "249k 1%", "0402 (VSET=3.3V)", "basic", "0402", "A", 29.8, 16.2, *C0402)
part("U4", "load sw SD", "TPS22916CNYFPR", "C2655476", "DSBGA-4 0.78", "A", 24.0, 22.6, 1.2, 1.2)
part("U5", "load sw MIC", "TPS22916CNYFPR", "C2655476", "DSBGA-4 0.78", "A", 26.4, 24.2, 1.2, 1.2)
part("U6", "load sw FLASH", "TPS22916CNYFPR", "C2655476", "DSBGA-4 0.78", "A", 24.0, 25.6, 1.2, 1.2)
part("C10", "1uF", "0402 (load sw in)", "basic", "0402", "A", 28.6, 24.2, *C0402)
part("R8", "1M 1%", "0402 VBAT top", "basic", "0402", "A", 22.0, 12.4, *C0402)
part("R9", "499k 1%", "0402 VBAT bottom", "basic", "0402", "A", 22.0, 10.8, *C0402)
part("C14", "100nF", "0402 AIN", "basic", "0402", "A", 22.0, 9.2, *C0402)

# --- UI (side A, lower left) ---
part("SW1", "button", "TS3819ZJ (160gf)", "C6386917", "SMD", "A", 3.6, 15.0, 4.2, 3.4,
     "assumed 3.7x2.9 本体")
part("D3", "LED green", "0402 LED", "-", "0402", "A", 6.0, 8.0, *C0402)
part("D4", "LED red", "0402 LED", "-", "0402", "A", 6.0, 6.4, *C0402)
part("R6", "1k", "0402", "basic", "0402", "A", 8.2, 8.0, *C0402)
part("R7", "1k", "0402", "basic", "0402", "A", 8.2, 6.4, *C0402)

# --- side B: storage, mics, battery side ---
part("J1", "microSD", "Molex 104031-0811", "C585350", "SMD push-pull", "B",
     16.5, 6.0, 12.5, 12.0, "11.95x11.40 (販売店値) 開口を下辺に")
part("C15", "10uF", "0603 (SD VDD)", "basic", "0603", "B", 16.5, 13.4, *C0603)
part("C16", "100nF", "0402 (SD VDD)", "basic", "0402", "B", 19.0, 13.4, *C0402)
part("R12", "47k", "0402 SD pull-up", "basic", "0402", "B", 8.7, 9.0, *C0402)
part("R13", "47k", "0402 SD pull-up", "basic", "0402", "B", 8.7, 7.6, *C0402)
part("R14", "47k", "0402 SD pull-up", "basic", "0402", "B", 8.7, 6.2, *C0402)
part("R15", "47k", "0402 SD pull-up", "basic", "0402", "B", 8.7, 4.8, *C0402)
part("R16", "22R", "0402 SD CLK series", "basic", "0402", "B", 8.7, 11.0, *C0402)
part("U7", "SPI NOR 8MB", "W25Q64JVXGIQ", "C2940195", "XSON-8 4x4", "B", 6.0, 17.5, 4.6, 4.6)
part("C17", "100nF", "0402 (NOR)", "basic", "0402", "B", 9.3, 17.5, *C0402)
part("MK1", "PDM mic L", "MMICT390200012 (T3902)", "C3171752", "LGA 3.5x2.65", "B",
     4.0, 27.5, 4.0, 3.2, "bottom port: PCB 穴 0.6mm")
part("MK2", "PDM mic R", "MMICT390200012 (T3902)", "C3171752", "LGA 3.5x2.65", "B",
     29.0, 27.5, 4.0, 3.2, "bottom port: PCB 穴 0.6mm")
part("C18", "100nF", "0402 (MK1)", "basic", "0402", "B", 4.0, 24.9, *C0402)
part("C19", "100nF", "0402 (MK2)", "basic", "0402", "B", 29.0, 24.9, *C0402)
part("RT1", "NTC 10k B3380", "NCP15XH103F03RC", "-", "0402", "B", 20.0, 20.0, *C0402,
     "電池に密着")
part("BT", "battery pads", "B+ / B- はんだパッド", "-", "pad 2x3 x2", "B", 27.0, 13.0, 6.0, 3.5)
part("TP", "test pads", "SWDIO SWCLK RESET VDD GND TX RX", "-", "pad D1.0 x7", "B",
     12.0, 22.0, 9.8, 2.6, "pitch 1.4")

# Battery behind side B (not on the board): kept clear of the antenna zone
# and of the pogo pads. 502030 class pouch (5.0 x 20 x 30 mm) = 250 mAh class
# by typical listings (to be confirmed with the chosen cell).
BATTERY = (1.5, 7.5, 31.5, 28.0)   # x0, y0, x1, y1
BATTERY_NAME = "電池 502030 級 (20x30x5.0, 板から 1.6 mm 浮かせる)"

# Keep-outs: (name, side or "AB", x0, y0, x1, y1)
KEEPOUT = [
    # Raytac: no copper/parts under the antenna area + side clearance (all layers)
    ("antenna", "AB", 16.5 - 9.3 / 2 - 2.0, 33.0 - 3.7, 16.5 + 9.3 / 2 + 2.0, 33.0),
    # acoustic holes: front side must stay open around the mic ports
    ("mic1 hole", "A", 4.0 - 1.2, 27.5 - 1.2, 4.0 + 1.2, 27.5 + 1.2),
    ("mic2 hole", "A", 29.0 - 1.2, 27.5 - 1.2, 29.0 + 1.2, 27.5 + 1.2),
]

# ----------------------------------------------------------------- nets ---
NETS = defaultdict(list)
def net(name, *pins):
    NETS[name] += list(pins)

# power
net("VBUS_IN", "J0.1", "F1.1")
net("VBUS", "F1.2", "D1.1", "U2.IN", "C6.1", "R1.1")
net("VBUS_MCU", "R1.2", "C5.1", "U1.VBUS")
net("USB_DP_C", "J0.3", "D2.IO1", "R2.1")
net("USB_DM_C", "J0.2", "D2.IO2", "R3.1")
net("USB_DP", "R2.2", "U1.D+")
net("USB_DM", "R3.2", "U1.D-")
net("VBAT", "U2.OUT", "C7.1", "BT.B+", "U3.VIN", "C8.1", "U3.EN", "R8.1")
net("ISET", "U2.ISET", "R4.1")
net("TS", "U2.TS", "RT1.1")
net("CHG_N", "U2.CHG", "U1.P0.26")
net("SW", "U3.SW", "L3.1")
net("+3V3", "L3.2", "U3.VOS", "C9.1", "U1.VDD", "U1.VDDH", "C3.1", "C4.1",
    "U4.VIN", "U5.VIN", "U6.VIN", "C10.1", "R6.1", "R7.1", "TP.VDD")
net("VSET", "U3.VSET", "R5.1")
net("DCC", "U1.DCC", "L1.1"); net("DECR", "L1.2", "U1.DECR", "C1.1")
net("DCCD", "U1.DCCD", "L2.1"); net("DECD", "L2.2", "U1.DECD", "C2.1")
net("XL1", "U1.P0.00", "Y1.1"); net("XL2", "U1.P0.01", "Y1.2")
net("VBAT_SENSE", "R8.2", "R9.1", "C14.1", "U1.P0.04")
net("+3V3_SD", "U4.VOUT", "J1.VDD", "C15.1", "C16.1", "R12.1", "R13.1", "R14.1", "R15.1")
net("+3V3_MIC", "U5.VOUT", "MK1.VDD", "MK2.VDD", "C18.1", "C19.1", "MK1.SELECT")
net("+3V3_FLASH", "U6.VOUT", "U7.VCC", "C17.1")
net("EN_SD", "U4.ON", "U1.P1.07")
net("EN_MIC", "U5.ON", "U1.P1.14")
net("EN_FLASH", "U6.ON", "U1.P0.27")
# mics: one PDM bus, L/R by SELECT
net("PDM_CLK", "U1.P1.10", "MK1.CLK", "MK2.CLK")
net("PDM_DIN", "U1.P1.11", "MK1.DATA", "MK2.DATA")
# SD on SPI4 (own bus)
net("SD_SCK_MCU", "U1.P0.06", "R16.1"); net("SD_SCK", "R16.2", "J1.CLK")
net("SD_MOSI", "U1.P0.08", "J1.CMD", "R12.2")
net("SD_MISO", "U1.P0.07", "J1.DAT0", "R13.2")
net("SD_CS", "U1.P0.09", "J1.DAT3", "R14.2")
net("SD_DAT1", "J1.DAT1", "R15.2")
net("SD_DAT2", "J1.DAT2", "R15.2")   # DAT1/DAT2 share one pull-up (unused in SPI mode)
# NOR on SPI3 (own bus)
net("NOR_SCK", "U1.P0.22", "U7.CLK"); net("NOR_MOSI", "U1.P0.24", "U7.DI")
net("NOR_MISO", "U1.P0.23", "U7.DO"); net("NOR_CS", "U1.P0.20", "U7.CS")
net("NOR_WP", "U1.P0.19", "U7.WP"); net("NOR_HOLD", "U1.P0.21", "U7.HOLD")
# UI, debug
net("BTN", "U1.P1.15", "SW1.1")
net("LED_G", "U1.P1.06", "D3.K"); net("LED_G_A", "D3.A", "R6.2")
net("LED_R", "U1.P1.08", "D4.K"); net("LED_R_A", "D4.A", "R7.2")
net("SWDIO", "U1.SWDIO", "TP.SWDIO"); net("SWCLK", "U1.SWDCLK", "TP.SWCLK")
net("RESET", "U1.P0.18", "TP.RESET")
net("UART_TX", "U1.P1.05", "TP.TX"); net("UART_RX", "U1.P1.04", "TP.RX")
net("GND", "J0.4", "D1.2", "D2.GND", "U2.VSS", "R4.2", "C6.2", "C7.2", "BT.B-",
    "U3.GND", "C8.2", "C9.2", "R5.2", "C3.2", "C4.2", "C5.2", "C1.2", "C2.2",
    "U1.GND", "U4.GND", "U5.GND", "U6.GND", "C10.2", "R9.2", "C14.2", "SW1.2",
    "J1.VSS", "C15.2", "C16.2", "U7.GND", "C17.2", "MK1.GND", "MK2.GND",
    "MK2.SELECT", "C18.2", "C19.2", "RT1.2", "TP.GND")

# MCU pin use (Clip firmware pin numbers kept where the function exists)
PINMAP = [
    ("P1.10", "PDM_CLK", "Clip と同じ"), ("P1.11", "PDM_DIN", "Clip と同じ"),
    ("P0.22/P0.24/P0.23", "SPI3 SCK/MOSI/MISO (NOR)", "Clip と同じ"),
    ("P0.20/P0.19/P0.21", "NOR CS/WP/HOLD", "Clip と同じ"),
    ("P0.27", "EN_FLASH (flash_vdd)", "Clip と同じ"),
    ("P0.06/P0.08/P0.07", "SPI4 SCK/MOSI/MISO (SD)", "Clip と同じ"),
    ("P0.09", "SD CS", "Clip と同じ"), ("P1.15", "ボタン", "Clip と同じ"),
    ("P1.05/P1.04", "UART0 TX/RX (テストパッド)", "Clip と同じ"),
    ("P0.00/P0.01", "32.768 kHz 水晶", "Clip と同じ"),
    ("P1.14", "EN_MIC (mic_vdd)", "Clip ではレベル変換器 EN"),
    ("P1.07", "EN_SD (sd_vdd)", "新規"), ("P0.04 (AIN0)", "VBAT_SENSE", "Clip では I2C1 SDA"),
    ("P0.26", "CHG_N (BQ25101)", "新規"), ("P1.06", "LED 緑", "Clip では振動"),
    ("P1.08", "LED 赤", "Clip では oled_vdd"),
]

# ---------------------------------------------------------------- checks ---
def rect(p):
    return (p["cx"] - p["w"] / 2, p["cy"] - p["h"] / 2, p["cx"] + p["w"] / 2, p["cy"] + p["h"] / 2)

def overlap(a, b, gap=0.0):
    return not (a[2] + gap <= b[0] or b[2] + gap <= a[0] or a[3] + gap <= b[1] or b[3] + gap <= a[1])

def corner_ok(r):
    """Inside the rounded-corner outline with EDGE_MIN clearance."""
    import math
    R = CORNER_R
    for (x, y) in [(r[0], r[1]), (r[0], r[3]), (r[2], r[1]), (r[2], r[3])]:
        cx = min(max(x, R), BOARD_W - R)
        cy = min(max(y, R), BOARD_H - R)
        if (x < R or x > BOARD_W - R) and (y < R or y > BOARD_H - R):
            if math.hypot(x - cx, y - cy) > R - EDGE_MIN:
                return False
    return True

def check():
    errs = []
    # edge-mounted parts may touch their edge (SD opening, antenna end)
    edge_ok = {"U1": "top", "J1": "bottom"}
    for ref, p in P.items():
        r = rect(p)
        lim = [EDGE_MIN, EDGE_MIN, BOARD_W - EDGE_MIN, BOARD_H - EDGE_MIN]
        if edge_ok.get(ref) == "top":
            lim[3] = BOARD_H
        if edge_ok.get(ref) == "bottom":
            lim[1] = 0.0
        if r[0] < lim[0] or r[1] < lim[1] or r[2] > lim[2] or r[3] > lim[3] or not corner_ok(r):
            if not (ref in edge_ok):
                errs.append(f"{ref}: outside board / edge clearance {r}")
    refs = list(P)
    for i, a in enumerate(refs):
        for b in refs[i + 1:]:
            if P[a]["side"] == P[b]["side"] and overlap(rect(P[a]), rect(P[b]), PART_GAP):
                errs.append(f"{a} x {b}: courtyard overlap (side {P[a]['side']})")
    for name, sides, *k in KEEPOUT:
        for ref, p in P.items():
            if ref == "U1" and name == "antenna":
                continue
            if p["side"] in sides and overlap(rect(p), k):
                errs.append(f"{ref} in keep-out '{name}'")
    for name, sides, *k in KEEPOUT:
        if name == "antenna" and overlap(BATTERY, k):
            errs.append("battery overlaps the antenna keep-out")
    if overlap(BATTERY, rect(P["J0"])):
        errs.append("battery covers the pogo pads")
    # nets: every pin's ref exists, every net >= 2 pins, no pin on two nets
    seen = {}
    for n, pins in NETS.items():
        if len(pins) < 2:
            errs.append(f"net {n}: single pin")
        for pin in pins:
            ref = pin.split(".")[0]
            if ref not in P:
                errs.append(f"net {n}: unknown part {ref}")
            if pin in seen and pin not in ("R15.2",):
                errs.append(f"pin {pin} on {seen[pin]} and {n}")
            seen[pin] = n
    for ref in P:
        if not any(pin.split(".")[0] == ref for pins in NETS.values() for pin in pins):
            errs.append(f"{ref}: not connected")
    return errs

def area_report():
    import math
    board = BOARD_W * BOARD_H - (4 - math.pi) * CORNER_R ** 2
    out = {}
    for side in "AB":
        used = sum(p["w"] * p["h"] for p in P.values() if p["side"] == side)
        ko = sum((k[2] - k[0]) * (k[3] - k[1]) for n, s, *k in KEEPOUT if side in s)
        out[side] = (used, ko, board)
    return out

# ---------------------------------------------------------------- output ---
def draw(path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import FancyBboxPatch, Rectangle
    fig, axs = plt.subplots(1, 2, figsize=(12, 6.4))
    for ax, side in zip(axs, "AB"):
        ax.add_patch(FancyBboxPatch((0, 0), BOARD_W, BOARD_H, boxstyle=f"round,pad=0,rounding_size={CORNER_R}",
                                    fc="#f4f1e8", ec="#333", lw=1.2))
        for name, sides, *k in KEEPOUT:
            if side in sides:
                ax.add_patch(Rectangle((k[0], k[1]), k[2] - k[0], k[3] - k[1], fc="none", ec="#c0392b",
                                       hatch="///", lw=0.8))
                ax.text((k[0] + k[2]) / 2, k[3] - 0.6, name, ha="center", va="top", fontsize=6, color="#c0392b")
        if side == "B":
            # battery footprint stacked behind side B (not a part on the board)
            b = BATTERY
            ax.add_patch(Rectangle((b[0], b[1]), b[2] - b[0], b[3] - b[1], fc="none", ec="#2471a3", ls="--", lw=1.0))
            ax.text((b[0] + b[2]) / 2, b[3] - 0.5, BATTERY_NAME, ha="center", va="top", fontsize=6,
                    color="#2471a3", fontname="Hiragino Sans")
        for ref, p in P.items():
            if p["side"] != side:
                continue
            r = rect(p)
            big = p["w"] * p["h"] > 20
            ax.add_patch(Rectangle((r[0], r[1]), p["w"], p["h"], fc="#d6e4f0" if big else "#e8e8e8",
                                   ec="#1f3a5f", lw=0.6))
            ax.text(p["cx"], p["cy"], ref, ha="center", va="center", fontsize=7 if big else 4.5)
        ax.set_xlim(-2, BOARD_W + 2); ax.set_ylim(-4, BOARD_H + 2); ax.set_aspect("equal")
        ax.set_title(f"side {side} ({'front' if side == 'A' else 'back, battery side'}) — "
                     f"view from {'front' if side == 'A' else 'back (mirrored x)'}", fontsize=9)
        if side == "B":
            ax.invert_xaxis()
        ax.grid(True, lw=0.2)
    fig.tight_layout()
    fig.savefig(path, dpi=160)

def write_md(path, errs, areas):
    L = ["# Earwitness compact 部品表・ネット・配置チェック（earwitness_design.py の出力）", "",
         f"基板 {BOARD_W:.0f} x {BOARD_H:.0f} mm、角 R{CORNER_R:.0f}、4 層、0.8 mm 厚", ""]
    L += ["## 部品", "", "| Ref | 値 | 型番 | LCSC | パッケージ | 面 | 寸法注記 |", "|---|---|---|---|---|---|---|"]
    for ref, p in P.items():
        L.append(f"| {ref} | {p['value']} | {p['mpn']} | {p['lcsc']} | {p['pkg']} | {p['side']} | {p['note']} |")
    L += ["", "## ネット", "", "| ネット | 接続 |", "|---|---|"]
    for n, pins in NETS.items():
        L.append(f"| {n} | {' '.join(pins)} |")
    L += ["", "## MCU ピン割り当て", "", "| nRF5340 ピン | 用途 | 本家 Clip との関係 |", "|---|---|---|"]
    for a, b, c in PINMAP:
        L.append(f"| {a} | {b} | {c} |")
    L += ["", "## 配置チェック結果", ""]
    L += [f"- 部品数 {len(P)}、ネット数 {len(NETS)}"]
    for s, (u, k, b) in areas.items():
        L.append(f"- 面 {s}: 部品の占有（コートヤード合計）{u:.0f} mm² + キープアウト {k:.0f} mm² / 基板 {b:.0f} mm² = {100*(u+k)/b:.0f}%")
    L += [f"- 違反: {len(errs)} 件"] + [f"  - {e}" for e in errs]
    open(path, "w").write("\n".join(L) + "\n")

if __name__ == "__main__":
    outdir = sys.argv[1] if len(sys.argv) > 1 else "."
    errs = check()
    areas = area_report()
    for e in errs:
        print("ERR", e)
    for s, (u, k, b) in areas.items():
        print(f"side {s}: parts {u:.0f} + keepout {k:.0f} of {b:.0f} mm2 ({100*(u+k)/b:.0f}%)")
    print(len(P), "parts", len(NETS), "nets", len(errs), "violations")
    draw(f"{outdir}/earwitness_placement.png")
    write_md(f"{outdir}/earwitness_netlist.md", errs, areas)
