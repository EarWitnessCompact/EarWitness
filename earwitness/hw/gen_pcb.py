#!/usr/bin/env python3
"""Earwitness compact PCB generator (KiCad 10 pcbnew). Run with KiCad's bundled python.

  gen_pcb.py place  out.kicad_pcb    board, stackup, rules, footprints, nets, zones
  gen_pcb.py dsn    in.kicad_pcb out.dsn
  gen_pcb.py ses    in.kicad_pcb in.ses out.kicad_pcb   import routes, refill zones

KiCad coordinates: mm, origin top-left of the board, y down.
Side "F" = front (A: module, power, UI). Side "B" = back (battery side:
microSD, NOR, mics, battery connector, test pads). USB-C J2 is mid-mount in a
notch on the left edge (2026-12-21: replaces the pogo pads J0).
"""
import json
import math
import os
import sys

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
FPLIB = os.environ.get("KICAD10_FOOTPRINT_DIR",
                       os.path.expanduser("~/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints"))
BW, BH, CR = 33.0, 33.0, 3.0
MM = pcbnew.FromMM

# ------------------------------------------------------------------ rules ---
TRACK, CLEAR = 0.1, 0.1              # JLC 4-layer standard min is 0.09/0.09
POWER_TRACK = 0.25
VIA_DRILL, VIA_DIA = 0.3, 0.5        # standard via, no via-in-pad, tented
EDGE_CLEAR = 0.3

# ------------------------------------------------------------- MDBT53 pads ---
def mdbt53_pads():
    """Pad centres and sizes (mm, module top-left origin, y down) from Raytac's
    own Eagle library MDBT53_230719.lbr (in "MDBT53 & MDBT53-P & MDBT53-U
    Footprint & Design Guide (241021)"), converted from its centre-origin,
    y-up frame. Checked 2026-12-20: pin names match, see verify/."""
    raw = json.load(open(os.path.join(HERE, "mdbt53_raytac_pads.json")))
    pads = {}
    for num, (x, y, dx, dy, rot) in raw.items():
        if rot in ("R90", "R270"):
            dx, dy = dy, dx
        pads[num] = (round(x + 4.65, 4), round(7.15 - y, 4), (dx, dy))
    assert len(pads) == 65
    return pads

MDBT53_NAMES = {1: "GND", 24: "GND", 42: "GND", 61: "GND", 38: "VDD", 41: "VDDH", 44: "VBUS",
                46: "D+", 48: "D-", 50: "DCCD", 52: "DECD", 54: "DCC", 58: "DECR", 40: "DCCH",
                2: "SWCLK", 4: "SWDIO", 6: "nRESET"}
MDBT53_GPIO = {3: "P1.08", 5: "P0.27", 7: "P0.26", 8: "P0.24", 9: "P0.25", 10: "P1.06", 11: "P1.04",
               12: "P0.21", 13: "P0.20", 14: "P0.19", 15: "P0.12", 16: "P0.18", 17: "P0.11",
               18: "P0.10", 19: "P0.09", 20: "P0.07", 21: "P0.13", 22: "P1.05", 23: "P0.15",
               25: "P0.22", 26: "P0.17", 27: "P0.14", 28: "P0.16", 29: "P0.08", 30: "P0.03",
               31: "P1.03", 32: "P0.02", 33: "P1.02", 34: "P0.00", 35: "P0.06", 36: "P0.01",
               37: "P0.04", 39: "P0.05", 43: "P1.01", 45: "P1.00", 47: "P1.15", 49: "P1.14",
               51: "P1.13", 53: "P1.12", 55: "P1.11", 56: "P0.31", 57: "P0.30", 59: "P1.10",
               60: "P0.28", 62: "P0.23", 63: "P1.07", 64: "P1.09", 65: "P0.29"}
U1PIN = {v: k for k, v in MDBT53_GPIO.items()}

# --------------------------------------------------------------- netlist ---
# ref: (footprint, side, x, y, rot, {pad: net}, value, dnp)
PARTS = {}
def part(ref, fp, side, x, y, rot, pins, value, dnp=False):
    PARTS[ref] = dict(fp=fp, side=side, x=x, y=y, rot=rot, pins=pins, value=value, dnp=dnp)

def u1(*gpio_net):
    m = {}
    for name, net in gpio_net:
        num = U1PIN.get(name) or {v: k for k, v in MDBT53_NAMES.items()}.get(name)
        m[str(num)] = net
    for n in (1, 24, 42, 61):
        m[str(n)] = "GND"
    return m

R0402 = "Resistor_SMD:R_0402_1005Metric"
C0402 = "Capacitor_SMD:C_0402_1005Metric"
C0603 = "Capacitor_SMD:C_0603_1608Metric"
L0603 = "Inductor_SMD:L_0603_1608Metric"

MX, MY = 16.5 - 9.3 / 2, 0.0     # module top-left on the board

part("U1", "custom:MDBT53", "F", MX, MY, 0, u1(
    ("VDD", "+3V3"), ("VDDH", "+3V3"), ("VBUS", "VBUS_MCU"), ("D+", "USB_DP"), ("D-", "USB_DM"),
    ("DCC", "DCC"), ("DECR", "DECR"), ("DCCD", "DCCD"), ("DECD", "DECD"),
    ("SWCLK", "SWCLK"), ("SWDIO", "SWDIO"), ("nRESET", "RESET"),
    ("P1.08", "LED_R"), ("P0.27", "EN_FLASH"), ("P0.26", "CHG_N"), ("P0.24", "NOR_MOSI"),
    ("P1.06", "LED_G"), ("P1.04", "UART_RX"), ("P0.21", "NOR_HOLD"), ("P0.20", "NOR_CS"),
    ("P0.19", "NOR_WP"), ("P0.09", "SD_CS"), ("P0.07", "SD_MISO"), ("P1.05", "UART_TX"),
    ("P0.22", "NOR_SCK"), ("P0.08", "SD_MOSI"), ("P0.00", "XL1"), ("P0.06", "SD_SCK_MCU"),
    ("P0.01", "XL2"), ("P0.04", "VBAT_SENSE"), ("P1.15", "BTN"), ("P1.14", "EN_MIC"),
    ("P1.11", "PDM_DIN"), ("P1.10", "PDM_CLK"), ("P0.23", "NOR_MISO"), ("P1.07", "EN_SD")),
    "MDBT53-1M")

# module support: DC/DC (right side), VDD/VDDH and crystal (below)
part("L1", L0603, "F", 23.0, 8.0, 0, {"1": "DCC", "2": "DECR"}, "10uH MWSD1608FE100KT")
part("C1", C0402, "F", 22.9, 6.6, 0, {"1": "DECR", "2": "GND"}, "1uF")
part("L2", L0603, "F", 23.0, 10.6, 0, {"1": "DCCD", "2": "DECD"}, "10uH MWSD1608FE100KT")
part("C2", C0402, "F", 22.9, 9.3, 0, {"1": "DECD", "2": "GND"}, "1uF")
part("C3", C0603, "F", 19.6, 15.6, 0, {"1": "+3V3", "2": "GND"}, "4.7uF")
part("C4", C0402, "F", 19.8, 17.0, 0, {"1": "+3V3", "2": "GND"}, "100nF")
part("Y1", "Crystal:Crystal_SMD_2012-2Pin_2.0x1.2mm", "F", 16.6, 15.8, 0,
     {"1": "XL1", "2": "XL2"}, "32.768kHz 7pF X1A0000610006")
part("R1", R0402, "F", 23.0, 12.4, 0, {"1": "VBUS", "2": "VBUS_MCU"}, "2.2R")
part("C5", C0402, "F", 23.0, 13.6, 0, {"1": "VBUS_MCU", "2": "GND"}, "4.7uF 0402 10V")
part("R2", R0402, "F", 25.0, 12.4, 0, {"1": "USB_DP_C", "2": "USB_DP"}, "27R")
part("R3", R0402, "F", 25.0, 13.6, 0, {"1": "USB_DM_C", "2": "USB_DM"}, "27R")
part("R8", R0402, "F", 14.2, 16.4, 90, {"1": "VBAT", "2": "VBAT_SENSE"}, "1M 1%")
part("R9", R0402, "F", 13.1, 16.4, 90, {"1": "VBAT_SENSE", "2": "GND"}, "499k 1%")
part("C14", C0402, "F", 12.0, 16.4, 90, {"1": "VBAT_SENSE", "2": "GND"}, "100nF")

# button on the right edge (side push), LEDs lower left
# B1 shape (2026-12-21): the battery sits beside the right edge, so the side-push
# button gives way to a top-push 5.1 x 5.1 x 1.5 mm switch, pressed through the front cover
part("SW1", "Button_Switch_SMD:SW_Push_1P1T_XKB_TS-1187A", "F", 30.05, 12.0, 90,
     {"1": "BTN", "2": "GND"}, "TS-1187A-B-A-B")
part("D3", "LED_SMD:LED_0402_1005Metric", "F", 4.5, 26.0, 0, {"1": "LED_G", "2": "LED_G_A"}, "LED green")
part("R6", R0402, "F", 6.6, 26.0, 0, {"1": "+3V3", "2": "LED_G_A"}, "1k")
part("D4", "LED_SMD:LED_0402_1005Metric", "F", 4.5, 27.4, 0, {"1": "LED_R", "2": "LED_R_A"}, "LED red")
part("R7", R0402, "F", 6.6, 27.4, 0, {"1": "+3V3", "2": "LED_R_A"}, "1k")

# power input: USB-C J2 (left edge, mid-mount) -> F1 -> VBUS. 5 V sink only, no PD:
# CC1 / CC2 each pulled down with 5.1 k (Rd), so a compliant source offers 5 V only.
USB_YC = 18.3                       # J2 centre line (board y)
USB_NOTCH = 2.39                    # left edge recessed here so the mouth is flush with the case
part("J2", "Connector_USB:USB_C_Receptacle_Amphenol_12401948E412A", "F", USB_NOTCH + 1.36, USB_YC, -90,
     {"A1": "GND", "B12": "GND", "A12": "GND", "B1": "GND", "A4": "VBUS_IN", "B9": "VBUS_IN",
      "A9": "VBUS_IN", "B4": "VBUS_IN", "A5": "CC1", "B5": "CC2", "A6": "USB_DP_C", "B6": "USB_DP_C",
      "A7": "USB_DM_C", "B7": "USB_DM_C", "SH": "GND"}, "12401948E412A")
part("R18", R0402, "F", 10.75, 19.6, 90, {"1": "CC1", "2": "GND"}, "5.1k 1%")
part("R19", R0402, "F", 10.75, 22.0, 90, {"1": "CC2", "2": "GND"}, "5.1k 1%")
part("F1", "Fuse:Fuse_0603_1608Metric", "F", 11.4, 24.8, 90, {"1": "VBUS_IN", "2": "VBUS"}, "0.5A")
# VBUS ESD: 6.0 V working voltage (Littelfuse SP1005, bidirectional, SOD-882). Kept: with
# 5.1 k Rd and no PD the source stays at 5 V (USB-C max 5.5 V), below 6.0 V.
part("D1", "Diode_SMD:D_SOD-882", "F", 13.6, 24.8, 90, {"1": "VBUS", "2": "GND"}, "SP1005-01ETG")
part("D2", "Package_TO_SOT_SMD:SOT-323_SC-70", "F", 12.8, 20.8, 90,
     {"1": "USB_DP_C", "2": "USB_DM_C", "3": "GND"}, "TPD2E2U06DCKR")
part("U2", "Package_BGA:Texas_DSBGA-6_0.95x1.488mm_Layout2x3_P0.4mm", "F", 27.0, 24.4, 0,
     {"A1": "VBAT", "A2": "VBUS", "B1": "TS", "B2": "ISET", "C1": "CHG_N", "C2": "GND"}, "BQ25101YFPR")
part("C6", C0402, "F", 29.4, 24.4, 90, {"1": "VBUS", "2": "GND"}, "1uF 10V")
part("C7", C0402, "F", 24.6, 24.4, 90, {"1": "VBAT", "2": "GND"}, "2.2uF")
part("R4", R0402, "F", 27.0, 26.9, 0, {"1": "ISET", "2": "GND"}, "1k5 1%")   # ~90 mA, 0.5 C of LP402030
part("U3", "Package_TO_SOT_SMD:SOT-563", "F", 26.0, 19.2, 0,
     {"1": "GND", "2": "VBAT", "3": "VSET", "4": "VBAT", "5": "SW", "6": "+3V3"}, "TPS628438DRLR")
part("L3", L0603, "F", 26.0, 17.4, 0, {"1": "SW", "2": "+3V3"}, "1uH LQM18PN1R0MFRL")
part("C8", C0603, "F", 28.4, 19.2, 90, {"1": "VBAT", "2": "GND"}, "4.7uF")
part("C9", C0603, "F", 23.6, 19.2, 90, {"1": "+3V3", "2": "GND"}, "10uF")
part("R5", R0402, "F", 26.0, 21.0, 0, {"1": "VSET", "2": "GND"}, "249k 1%")
PICO = "Package_BGA:Texas_PicoStar_BGA-4_0.758x0.758mm_Layout2x2_P0.4mm"
part("U4", PICO, "F", 20.0, 21.0, 0, {"A1": "+3V3_SD", "A2": "+3V3", "B1": "GND", "B2": "EN_SD"},
     "TPS22916CYFPR")   # C version: quick output discharge for SD power cycling
part("U5", PICO, "F", 20.0, 24.0, 0, {"A1": "+3V3_MIC", "A2": "+3V3", "B1": "GND", "B2": "EN_MIC"},
     "TPS22916CNYFPR")
part("U5L", "custom:X2SON-4_TI_DQN_EP0.48", "F", 22.6, 24.0, 0,
     {"1": "+3V3_MIC", "2": "GND", "3": "EN_MIC", "4": "+3V3", "5": "GND"},
     "TPS7A0231PDQNR (DNP: LDO option)", dnp=True)
part("U6", PICO, "F", 20.0, 27.0, 0, {"A1": "+3V3_FLASH", "A2": "+3V3", "B1": "GND", "B2": "EN_FLASH"},
     "TPS22916CNYFPR")
part("C10", C0402, "F", 18.0, 24.0, 90, {"1": "+3V3", "2": "GND"}, "1uF")
part("C20", C0402, "F", 22.6, 26.0, 0, {"1": "+3V3_MIC", "2": "GND"}, "1uF")

# ---- back side ----
part("J1", "Connector_Card:microSD_HC_Molex_104031-0811", "B", 16.5, 26.6, 0,
     {"1": "SD_DAT2", "2": "SD_CS", "3": "SD_MOSI", "4": "+3V3_SD", "5": "SD_SCK",
      "6": "GND", "7": "SD_MISO", "8": "SD_DAT1", "SH": "GND"}, "Molex 104031-0811")
part("C15", C0603, "B", 14.6, 18.9, 0, {"1": "+3V3_SD", "2": "GND"}, "10uF")
part("C16", C0402, "B", 17.4, 18.9, 0, {"1": "+3V3_SD", "2": "GND"}, "100nF")
# SD pull-ups and the SCK series resistor: a row on side F below the LEDs (B1, 2026-12-21:
# side B's bottom-left corner is kept free for magnet M1)
for i, (r, net) in enumerate((("R12", "SD_MOSI"), ("R13", "SD_MISO"), ("R14", "SD_CS"), ("R15", "SD_DAT1"),
                              ("R17", "SD_DAT2"))):
    part(r, R0402, "F", 11.2 + 1.2 * i, 30.8, 90, {"1": "+3V3_SD", "2": net}, "47k")
part("R16", R0402, "F", 10.0, 30.8, 90, {"1": "SD_SCK_MCU", "2": "SD_SCK"}, "22R")
part("U7", "Package_SON:WSON-8-1EP_4x4mm_P0.8mm_EP2.2x3mm", "B", 25.4, 14.2, 0,
     {"1": "NOR_CS", "2": "NOR_MISO", "3": "NOR_WP", "4": "GND", "5": "NOR_MOSI", "6": "NOR_SCK",
      "7": "NOR_HOLD", "8": "+3V3_FLASH", "9": "GND"}, "W25Q64JVXGIQ")
part("C17", C0402, "B", 25.4, 11.4, 0, {"1": "+3V3_FLASH", "2": "GND"}, "100nF")
part("MK1", "custom:T3902", "B", 4.2, 5.0, 0,
     {"1": "PDM_DIN", "2": "+3V3_MIC", "3": "GND", "4": "PDM_CLK", "5": "+3V3_MIC"}, "T3902 L")
part("MK2", "custom:T3902", "B", 28.8, 5.0, 0,
     {"1": "PDM_DIN", "2": "GND", "3": "GND", "4": "PDM_CLK", "5": "+3V3_MIC"}, "T3902 R")
part("C18", C0402, "B", 4.2, 8.8, 0, {"1": "+3V3_MIC", "2": "GND"}, "100nF")
part("C19", C0402, "B", 28.8, 8.8, 0, {"1": "+3V3_MIC", "2": "GND"}, "100nF")
# Battery NTC. B1 (2026-12-21): the cell lies beside the right edge, so the NTC sits on
# side B at that edge, in a 2.8 x 2.8 mm area with no other parts; a gap pad runs from it
# through a window in the case divider to the cell's side face.
NTC_PAD = (31.5, 15.0, 2.8)        # centre x, centre y, side
# magnets (B1): bottom corners of the board area, 10+ mm from L1-L3 and the module.
# M2 stops 1.2 mm short of the right edge: the battery wires run up that edge to J3
MAGNETS = ((4.7, 28.6), (27.9, 28.8))
part("RT1", R0402, "B", NTC_PAD[0], NTC_PAD[1], 0, {"1": "TS", "2": "GND"}, "NTC 10k B3380")
# Battery: polarised 2-pin Molex Pico-EZmate (1.2 mm pitch) outside the cell's outline, where
# J0 was. The housing only mates one way round, so the cell cannot be connected reversed.
# B1: moved up the right edge (y 21.0), next to the cell; the bottom-right corner is magnet M2's
part("J3", "Connector_Molex:Molex_Pico-EZmate_78171-0002_1x02-1MP_P1.20mm_Vertical", "B", 28.5, 21.0, 0,
     {"1": "VBAT", "2": "GND", "MP": "GND"}, "Molex 78171-0002")
part("TP", "custom:TP7", "B", 14.5, 16.4, 0,
     {"1": "+3V3", "2": "SWDIO", "3": "SWCLK", "4": "RESET", "5": "GND", "6": "UART_TX", "7": "UART_RX"},
     "test pads")

# Raytac "53 recommended RF layout" (241021): no-ground area 3.7 mm deep from
# the antenna end, "as wide as possible" -> full board width, all layers.
KEEPOUTS = [  # (x0, y0, x1, y1): no copper on any layer (antenna)
    (0.0, 0.0, BW, 3.7),
]
# Raytac Eagle library tRestrict "Toplayer no ground pad": 1.4 x 1.0 mm notch
# below the no-ground area, F.Cu only.
KEEPOUTS_F = [(MX + 2.55, 3.7, MX + 3.95, 4.7)]
# Raytac guide: GND vias "as many as possible, especially around the four
# corners", and GND under the module. Locked before routing.
MODULE_GND_VIAS = ([(MX - 0.95, 4.35), (MX + 9.3 + 0.6, 4.35), (MX - 0.5, 14.8), (MX + 9.8, 14.8)]
                   + [(MX + x, y) for x in (2.6, 4.0, 5.4, 6.8) for y in (6.9, 8.5, 10.1, 11.7)])
MODULE_INNER = (MX + 2.2, 6.25, MX + 7.4, 12.35)   # inside the inner pad ring: no F.Cu tracks
# (x0 MX + 2.2, not 2.0: CHG_N leaves U1 pad 7 for a via 0.125 mm clear of the pad)
IN1_SOLID = [(MX - 1.0, 0.0, MX + 9.3 + 1.0, 15.3),   # module
             (22.6, 16.4, 31.0, 23.6)]                # U3 / L3 / C8 / C9
MIC_HOLES = [(4.2, 5.0), (28.8, 5.0)]
MIC_RING_VIA_DX = 1.55   # ring OD 1.625 (T3902 Fig. 14); via edge 1.3 mm from the port

# ------------------------------------------------------------ footprints ---
def V(x, y):
    return pcbnew.VECTOR2I(MM(x), MM(y))

def add_smd(fp, num, x, y, w, h, shape=pcbnew.PAD_SHAPE_RECT, layers="F"):
    p = pcbnew.PAD(fp)
    p.SetNumber(num)
    p.SetAttribute(pcbnew.PAD_ATTRIB_SMD)
    p.SetShape(shape)
    p.SetSize(pcbnew.VECTOR2I(MM(w), MM(h)))
    ls = pcbnew.LSET()
    ls.AddLayer(pcbnew.F_Cu); ls.AddLayer(pcbnew.F_Paste); ls.AddLayer(pcbnew.F_Mask)
    p.SetLayerSet(ls)
    p.SetFPRelativePosition(V(x, y))
    fp.Add(p)
    return p

def add_npth(fp, x, y, d):
    p = pcbnew.PAD(fp)
    p.SetAttribute(pcbnew.PAD_ATTRIB_NPTH)
    p.SetShape(pcbnew.PAD_SHAPE_CIRCLE)
    p.SetSize(pcbnew.VECTOR2I(MM(d), MM(d)))
    p.SetDrillSize(pcbnew.VECTOR2I(MM(d), MM(d)))
    p.SetLayerSet(pcbnew.PAD.UnplatedHoleMask())
    p.SetFPRelativePosition(V(x, y))
    fp.Add(p)

def add_courtyard(fp, x0, y0, x1, y1):
    for (a, b) in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
        s = pcbnew.PCB_SHAPE(fp)
        s.SetShape(pcbnew.SHAPE_T_SEGMENT)
        s.SetStart(V(*a)); s.SetEnd(V(*b))
        s.SetLayer(pcbnew.F_CrtYd)
        s.SetWidth(MM(0.05))
        fp.Add(s)

def custom_fp(board, name):
    if name == "X2SON-4_TI_DQN_EP0.48":
        # TPS7A02 DQN (U5L, DNP LDO option). KiCad's Texas_X2SON-4 footprint has a
        # 0.58 mm rounded-square thermal pad, 0.12 mm from the leads (JLC SMD
        # pad-to-pad minimum 0.15 mm). TI's example board layout (DQN0004A,
        # TPS7A02 datasheet) uses a 0.48 mm round thermal pad: about 0.17 mm.
        fp = pcbnew.FootprintLoad(os.path.join(FPLIB, "Package_SON.pretty"), "Texas_X2SON-4_1x1mm_P0.65mm")
        fp.SetFPID(pcbnew.LIB_ID("earwitness", name))
        ep = [p for p in fp.Pads() if p.GetNumber() == "5"][0]
        ep.SetShape(pcbnew.PAD_SHAPE_CIRCLE)
        ep.SetSize(V(0.48, 0.48))
        return fp
    fp = pcbnew.FOOTPRINT(board)
    fp.SetFPID(pcbnew.LIB_ID("earwitness", name))
    if name == "MDBT53":
        for num, (x, y, (w, h)) in mdbt53_pads().items():
            add_smd(fp, num, x, y, w, h)
        add_courtyard(fp, -0.25, -0.25, 9.55, 14.55)
    elif name == "T3902":
        # TDK DS-000357 fig. 3/14: ring (pin 3) centred on the port, pads below.
        # Top view: col -x = CLK(4)/VDD(5), col +x = SELECT(2)/DATA(1).
        for num, x, y in (("4", -0.8375, 1.252), ("2", 0.8375, 1.252),
                          ("5", -0.8375, 2.074), ("1", 0.8375, 2.074)):
            pd = add_smd(fp, num, x, y, 0.725, 0.522)
            pd.SetLocalSolderPasteMargin(MM(-0.05))     # fig. 15: 0.625 x 0.422
        ring = add_smd(fp, "3", 0.6625, 0.0, 0.3, 0.3, shape=pcbnew.PAD_SHAPE_CIRCLE)
        ring.SetShape(pcbnew.PAD_SHAPE_CUSTOM)
        ring.SetAnchorPadShape(pcbnew.F_Cu, pcbnew.PAD_SHAPE_CIRCLE)
        poly = pcbnew.SHAPE_POLY_SET()
        for rad, hole in ((0.8125, False), (0.5125, True)):
            ch = pcbnew.SHAPE_LINE_CHAIN()
            for i in range(48):
                a = 2 * math.pi * i / 48
                ch.Append(MM(-0.6625 + rad * math.cos(a)), MM(rad * math.sin(a)))
            ch.SetClosed(True)
            if hole:
                poly.AddHole(ch)
            else:
                poly.AddOutline(ch)
        ring.AddPrimitivePoly(pcbnew.F_Cu, poly, 0, True)
        rl = ring.GetLayerSet(); rl.RemoveLayer(pcbnew.F_Paste); ring.SetLayerSet(rl)
        # fig. 15 paste: ring OD 1.625 / ID 1.125 split into 4 by 0.1 mm gaps
        for q in range(4):
            pts = []
            for rad, rng in ((0.8125, range(0, 13)), (0.5625, range(12, -1, -1))):
                for i in rng:
                    a = math.radians(q * 90 + 90 * i / 12)
                    pts.append((rad * math.cos(a), rad * math.sin(a)))
            # pull each quarter 0.05 mm away from both gap centre lines
            c, sn = math.cos(math.radians(q * 90 + 45)), math.sin(math.radians(q * 90 + 45))
            off = 0.05 * math.sqrt(2)
            sh = pcbnew.PCB_SHAPE(fp); sh.SetShape(pcbnew.SHAPE_T_POLY)
            sh.SetPolyPoints([V(x + off * c, y + off * sn) for x, y in pts])
            sh.SetFilled(True); sh.SetWidth(0); sh.SetLayer(pcbnew.F_Paste)
            fp.Add(sh)
        add_npth(fp, 0, 0, 0.6)
        add_courtyard(fp, -1.575, -1.075, 1.575, 2.675)
    elif name == "BATPADS":
        add_smd(fp, "+", -1.6, 0, 2.0, 3.0)
        add_smd(fp, "-", 1.6, 0, 2.0, 3.0)
        add_courtyard(fp, -2.85, -1.75, 2.85, 1.75)
    elif name == "POGO4":
        for num, x, y in (("1", -1.75, -1.75), ("2", 1.75, -1.75), ("3", -1.75, 1.75), ("4", 1.75, 1.75)):
            add_smd(fp, num, x, y, 2.4, 2.4, shape=pcbnew.PAD_SHAPE_CIRCLE)
        add_courtyard(fp, -3.2, -3.2, 3.2, 3.2)
    elif name == "TP7":
        for i in range(7):
            add_smd(fp, str(i + 1), -4.2 + 1.4 * i, 0, 1.0, 1.0, shape=pcbnew.PAD_SHAPE_CIRCLE)
            fp.Pads()[-1].SetLayerSet(fp.Pads()[-1].GetLayerSet().RemoveLayer(pcbnew.F_Paste)) \
                if False else None
        add_courtyard(fp, -4.95, -0.75, 4.95, 0.75)
    return fp

def load_fp(board, spec):
    lib, name = spec.split(":")
    if lib == "custom":
        return custom_fp(board, name)
    fp = pcbnew.FootprintLoad(os.path.join(FPLIB, lib + ".pretty"), name)
    assert fp, spec
    return fp

# ----------------------------------------------------------------- board ---
def outline(board):
    def seg(a, b):
        s = pcbnew.PCB_SHAPE(board); s.SetShape(pcbnew.SHAPE_T_SEGMENT)
        s.SetStart(V(*a)); s.SetEnd(V(*b)); s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(MM(0.1)); board.Add(s)
    def arc(c, a, m, b):
        s = pcbnew.PCB_SHAPE(board); s.SetShape(pcbnew.SHAPE_T_ARC)
        s.SetArcGeometry(V(*a), V(*m), V(*b)); s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(MM(0.1)); board.Add(s)
    r, k = CR, CR * (1 - math.sqrt(0.5))
    # left edge: notch for J2 (x 0..USB_NOTCH, y USB_YC -+ 6.7); J2's footprint carries the
    # edge at x = USB_NOTCH and the cut-out for its body
    n0, n1 = USB_YC - 6.7, USB_YC + 6.7
    seg((r, 0), (BW - r, 0)); seg((BW, r), (BW, BH - r)); seg((BW - r, BH), (r, BH))
    seg((0, BH - r), (0, n1)); seg((0, n1), (USB_NOTCH, n1))
    seg((USB_NOTCH, n0), (0, n0)); seg((0, n0), (0, r))
    arc(None, (BW - r, 0), (BW - k, k), (BW, r))
    arc(None, (BW, BH - r), (BW - k, BH - k), (BW - r, BH))
    arc(None, (r, BH), (k, BH - k), (0, BH - r))
    arc(None, (0, r), (k, k), (r, 0))

def rules(board):
    ds = board.GetDesignSettings()
    ds.SetCopperLayerCount(4)
    board.SetCopperLayerCount(4)
    ds.m_TrackMinWidth = MM(0.1)
    ds.m_MinClearance = MM(CLEAR)
    ds.m_ViasMinSize = MM(0.45)
    ds.m_MinThroughDrill = MM(0.3)
    ds.m_CopperEdgeClearance = MM(EDGE_CLEAR)
    ds.m_HoleToHoleMin = MM(0.25)
    ds.m_SolderMaskMinWidth = MM(0.10)      # JLC "Soldermask bridge: 0.10mm"
    ds.SetBoardThickness(MM(0.8))
    nc = ds.m_NetSettings
    dflt = nc.GetDefaultNetclass()
    dflt.SetTrackWidth(MM(TRACK)); dflt.SetClearance(MM(CLEAR))
    dflt.SetViaDiameter(MM(VIA_DIA)); dflt.SetViaDrill(MM(VIA_DRILL))
    pw = pcbnew.NETCLASS("Power")
    pw.SetTrackWidth(MM(POWER_TRACK)); pw.SetClearance(MM(CLEAR))
    pw.SetViaDiameter(MM(VIA_DIA)); pw.SetViaDrill(MM(VIA_DRILL))
    nc.SetNetclass("Power", pw)
    for n in ("VBUS_IN", "VBUS", "VBAT", "+3V3", "SW", "DCC", "DCCD", "DECR", "DECD", "+3V3_SD"):
        nc.SetNetclassPatternAssignment(n, "Power")
    board.SetLayerName(pcbnew.In1_Cu, "In1.GND")
    board.SetLayerName(pcbnew.In2_Cu, "In2.PWR")

def zone(board, net, layer, pts, prio=0, keepout=False):
    z = pcbnew.ZONE(board)
    if keepout:
        z.SetIsRuleArea(True)
        z.SetDoNotAllowTracks(True); z.SetDoNotAllowVias(True); z.SetDoNotAllowZoneFills(True)
        z.SetDoNotAllowPads(False); z.SetDoNotAllowFootprints(False)
        ls = pcbnew.LSET.AllCuMask(4)
        z.SetLayerSet(ls)
    else:
        z.SetLayer(layer)
        z.SetNet(net)
        z.SetMinThickness(MM(0.15))
        z.SetLocalClearance(MM(0.2))
        z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
        z.SetThermalReliefGap(MM(0.2))
        z.SetThermalReliefSpokeWidth(MM(0.25))
        z.SetAssignedPriority(prio)
    o = z.Outline(); o.NewOutline()
    for x, y in pts:
        o.Append(MM(x), MM(y))
    board.Add(z)
    return z

def save_lib(board, pcb_path):
    """Write the custom footprints to <dir>/earwitness.pretty and register it in the
    project's fp-lib-table, so DRC can check board footprints against it."""
    d = os.path.dirname(os.path.abspath(pcb_path))
    lib = os.path.join(d, "earwitness.pretty")
    os.makedirs(lib, exist_ok=True)
    io = pcbnew.PCB_IO_MGR.FindPlugin(pcbnew.PCB_IO_MGR.KICAD_SEXP)
    for name in ("MDBT53", "T3902", "TP7", "X2SON-4_TI_DQN_EP0.48"):
        fp = custom_fp(board, name)
        fp.SetReference("REF**"); fp.SetValue(name)
        io.FootprintSave(lib, fp)
    std = sorted({p["fp"].split(":")[0] for p in PARTS.values()} - {"custom"})
    rows = ['  (lib (name "earwitness")(type "KiCad")(uri "${KIPRJMOD}/earwitness.pretty")(options "")(descr "Earwitness compact custom footprints"))']
    rows += [f'  (lib (name "{n}")(type "KiCad")(uri "${{KICAD10_FOOTPRINT_DIR}}/{n}.pretty")(options "")(descr "KiCad standard library"))' for n in std]
    open(os.path.join(d, "fp-lib-table"), "w").write("(fp_lib_table\n  (version 7)\n" + "\n".join(rows) + "\n)\n")

def place(out):
    board = pcbnew.BOARD()
    rules(board)
    outline(board)
    nets = {}
    def net(name):
        if name not in nets:
            n = pcbnew.NETINFO_ITEM(board, name); board.Add(n); nets[name] = n
        return nets[name]
    for ref, p in PARTS.items():
        fp = load_fp(board, p["fp"])
        fp.SetReference(ref)
        fp.SetValue(p["value"])
        board.Add(fp)
        if p["fp"].startswith("custom:MDBT53"):
            fp.SetPosition(V(p["x"], p["y"]))   # origin = module top-left
        else:
            fp.SetPosition(V(p["x"], p["y"]))
        fp.SetOrientationDegrees(p["rot"])
        if p["side"] == "B":
            fp.Flip(fp.GetPosition(), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
        if p["dnp"]:
            fp.SetDNP(True)
        for pad in fp.Pads():
            n = pad.GetNumber()
            if n in p["pins"]:
                pad.SetNet(net(p["pins"][n]))
        fp.Reference().SetVisible(False)
    # battery polarity on B.Silkscreen next to J3's pins (+ = VBAT, - = GND), mirrored for side B
    for pad in board.FindFootprintByReference("J3").Pads():
        if pad.GetNumber() in ("1", "2"):
            t = pcbnew.PCB_TEXT(board)
            t.SetText("+" if pad.GetNumber() == "1" else "-")
            t.SetLayer(pcbnew.B_SilkS); t.SetMirrored(True)
            t.SetTextSize(pcbnew.VECTOR2I(MM(1.0), MM(1.0))); t.SetTextThickness(MM(0.15))
            t.SetPosition(pad.GetPosition() + V(0, -1.2)); board.Add(t)
    t = pcbnew.PCB_TEXT(board); t.SetText("BAT"); t.SetLayer(pcbnew.B_SilkS); t.SetMirrored(True)
    t.SetTextSize(pcbnew.VECTOR2I(MM(0.8), MM(0.8))); t.SetTextThickness(MM(0.15))
    t.SetPosition(V(25.1, 21.0)); board.Add(t)
    for txt, y in (("Earwitness", 30.4), ("compact", 31.6)):
        t = pcbnew.PCB_TEXT(board); t.SetText(txt); t.SetLayer(pcbnew.B_SilkS); t.SetMirrored(True)
        t.SetTextSize(pcbnew.VECTOR2I(MM(0.8), MM(0.8))); t.SetTextThickness(MM(0.15))
        t.SetPosition(V(4.9, y)); board.Add(t)
    full = [(0.2, 0.2), (BW - 0.2, 0.2), (BW - 0.2, BH - 0.2), (0.2, BH - 0.2)]
    # planes: In1 = GND, In2 = +3V3. Outer GND pours are added after routing.
    zone(board, net("GND"), pcbnew.In1_Cu, full)
    zone(board, net("+3V3"), pcbnew.In2_Cu, full)
    # In1 = GND. Tracks are kept off it under the module (RF/ground reference)
    # and under the buck converter's switching loop; elsewhere the router may
    # use it (a fully solid In1 left 40-64 connections unrouted).
    for (x0, y0, x1, y1) in IN1_SOLID:
        z = zone(board, None, None, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], keepout=True)
        il = pcbnew.LSET(); il.AddLayer(pcbnew.In1_Cu); z.SetLayerSet(il)
        z.SetDoNotAllowVias(False); z.SetDoNotAllowZoneFills(False)
    for k in KEEPOUTS:
        zone(board, None, None, [(k[0], k[1]), (k[2], k[1]), (k[2], k[3]), (k[0], k[3])], keepout=True)
    for (x0, y0, x1, y1) in KEEPOUTS_F:
        z = zone(board, None, None, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], keepout=True)
        fl = pcbnew.LSET(); fl.AddLayer(pcbnew.F_Cu); z.SetLayerSet(fl)
    x0, y0, x1, y1 = MODULE_INNER
    z = zone(board, None, None, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], keepout=True)
    fl = pcbnew.LSET(); fl.AddLayer(pcbnew.F_Cu); z.SetLayerSet(fl)
    z.SetDoNotAllowVias(False); z.SetDoNotAllowZoneFills(False)
    gnd = net("GND")
    for (x, y) in MODULE_GND_VIAS:
        v = pcbnew.PCB_VIA(board)
        v.SetPosition(V(x, y)); v.SetDrill(MM(VIA_DRILL)); v.SetWidth(MM(VIA_DIA))
        v.SetNet(gnd); v.SetLocked(True); board.Add(v)
    u1 = board.FindFootprintByReference("U1")
    for num, (x, y) in (("1", MODULE_GND_VIAS[0]),):
        pad = [p for p in u1.Pads() if p.GetNumber() == num][0]
        t = pcbnew.PCB_TRACK(board)
        t.SetStart(pad.GetPosition()); t.SetEnd(V(x, y)); t.SetWidth(MM(0.2))
        t.SetLayer(pcbnew.F_Cu); t.SetNet(gnd); t.SetLocked(True); board.Add(t)
    for (x, y) in MIC_HOLES:   # front side stays clear around the acoustic port
        r = 1.2
        z = zone(board, None, None, [(x - r, y - r), (x + r, y - r), (x + r, y + r), (x - r, y + r)], keepout=True)
        fl = pcbnew.LSET(); fl.AddLayer(pcbnew.F_Cu); z.SetLayerSet(fl)
        z.SetDoNotAllowFootprints(True)
    # 0.4 mm pitch DSBGA: KiCad's library footprints open the mask 0.05 mm
    # around each pad, leaving a 0.05 mm web; JLC's minimum soldermask bridge
    # is 0.10 mm. 0.025 mm gives 0.10 (U2, 0.25 pads) and 0.12 (U4-U6, 0.23).
    for ref in ("U2", "U4", "U5", "U6"):
        board.FindFootprintByReference(ref).SetLocalSolderMaskMargin(MM(0.025))
    # gap-pad area around the battery NTC: no other footprints on side B,
    # outline on B.Silkscreen for assembly
    # magnets M1 / M2 (8 x 2 mm, in the back shell under the board): no footprints on side B
    for (mx, my) in MAGNETS:
        z = zone(board, None, None, [(mx - 4.3, my - 4.3), (mx + 4.3, my - 4.3), (mx + 4.3, my + 4.3),
                                     (mx - 4.3, my + 4.3)], keepout=True)
        bl = pcbnew.LSET(); bl.AddLayer(pcbnew.B_Cu); z.SetLayerSet(bl)
        z.SetDoNotAllowTracks(False); z.SetDoNotAllowVias(False); z.SetDoNotAllowPads(False)
        z.SetDoNotAllowZoneFills(False); z.SetDoNotAllowFootprints(True)
        z.SetZoneName("MAGNET")
    cx, cy, a_ = NTC_PAD
    h, iw, ih = a_ / 2, 1.1, 0.7          # frame around the area, RT1 (0402) in the middle
    for x0, y0, x1, y1 in ((cx - h, cy - h, cx + h, cy - ih), (cx - h, cy + ih, cx + h, cy + h),
                           (cx - h, cy - ih, cx - iw, cy + ih), (cx + iw, cy - ih, cx + h, cy + ih)):
        z = zone(board, None, None, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], keepout=True)
        bl = pcbnew.LSET(); bl.AddLayer(pcbnew.B_Cu); z.SetLayerSet(bl)
        z.SetDoNotAllowTracks(False); z.SetDoNotAllowVias(False); z.SetDoNotAllowPads(False)
        z.SetDoNotAllowZoneFills(False); z.SetDoNotAllowFootprints(True)
        z.SetZoneName("NTC_GAP_PAD")
    r_ = pcbnew.PCB_SHAPE(board); r_.SetShape(pcbnew.SHAPE_T_RECT)
    r_.SetStart(V(cx - a_ / 2 + 0.2, cy - a_ / 2 + 0.2)); r_.SetEnd(V(cx + a_ / 2 - 0.2, cy + a_ / 2 - 0.2))
    r_.SetLayer(pcbnew.B_SilkS); r_.SetWidth(MM(0.15)); board.Add(r_)
    # Mic sound-port rings (GND, on B.Cu): one locked GND via each, 1.55 mm
    # out from the port (outside the F.Cu keepout), joined to the ring before
    # routing. Without it the router may box a ring in with PDM traces.
    for (x, y), side in zip(MIC_HOLES, (-1, 1)):
        vx = x + side * MIC_RING_VIA_DX
        v = pcbnew.PCB_VIA(board)
        v.SetPosition(V(vx, y)); v.SetDrill(MM(VIA_DRILL)); v.SetWidth(MM(VIA_DIA))
        v.SetNet(gnd); v.SetLocked(True); board.Add(v)
        t = pcbnew.PCB_TRACK(board)
        t.SetStart(V(x + side * 0.66, y)); t.SetEnd(V(vx, y)); t.SetWidth(MM(0.25))
        t.SetLayer(pcbnew.B_Cu); t.SetNet(gnd); t.SetLocked(True); board.Add(t)
    board.Save(out)
    write_pro(out)
    save_lib(board, out)
    print("saved", out, len(PARTS), "parts", len(nets), "nets")

POWER_NETS = ("VBUS_IN", "VBUS", "VBAT", "+3V3", "SW", "DCC", "DCCD", "DECR", "DECD",
              "+3V3_SD", "+3V3_MIC", "+3V3_FLASH", "VBUS_MCU", "GND")

def write_pro(pcb_path):
    """Project file next to the board: kicad-cli DRC and the DSN export read
    the net classes and constraints from it."""
    cls = lambda name, tw: {"name": name, "clearance": CLEAR, "track_width": tw,
                            "via_diameter": VIA_DIA, "via_drill": VIA_DRILL,
                            "microvia_diameter": 0.3, "microvia_drill": 0.1,
                            "diff_pair_width": 0.2, "diff_pair_gap": 0.25, "diff_pair_via_gap": 0.25,
                            "wire_width": 6, "bus_width": 12, "line_style": 0, "pcb_color": "rgba(0, 0, 0, 0.000)",
                            "schematic_color": "rgba(0, 0, 0, 0.000)", "priority": 2147483647 if name == "Default" else 0}
    pro = {
        "board": {"design_settings": {"rules": {
            "min_clearance": CLEAR, "min_copper_edge_clearance": EDGE_CLEAR, "min_hole_clearance": 0.2,
            "min_hole_to_hole": 0.25, "min_through_hole_diameter": VIA_DRILL, "min_track_width": 0.1,
            "min_via_annular_width": 0.1, "min_via_diameter": 0.45, "min_microvia_diameter": 0.2,
            "min_microvia_drill": 0.1, "min_silk_clearance": 0.0, "min_text_height": 0.6,
            "min_text_thickness": 0.08, "solder_mask_to_copper_clearance": 0.0,
            "use_height_for_length_calcs": True, "allow_blind_buried_vias": False, "allow_microvias": False}}},
        "net_settings": {"classes": [cls("Default", TRACK), cls("Power", POWER_TRACK)],
                         "meta": {"version": 4},
                         "netclass_patterns": [{"netclass": "Power", "pattern": n} for n in POWER_NETS]},
        "meta": {"filename": os.path.basename(pcb_path)[:-10] + ".kicad_pro", "version": 3},
    }
    json.dump(pro, open(pcb_path[:-10] + ".kicad_pro", "w"), indent=1)

def refill(board):
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())

def fixups(board):
    """Hand fixes after autorouting.
    - R4 (ISET to GND) sits between U2 and C6; its GND pad gets a solid zone
      connection because thermal spokes cannot reach it."""
    board.FindFootprintByReference("R4").SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
    # U1 pad 61 (GND, antenna-end corner): the hand-routed CHG_N hop (grid_route.py) passes
    # next to it, leaving room for one spoke only. Pad 42 (GND, B1 routing 2026-12-21):
    # the autorouted tracks beside it leave room for one spoke as well
    for pad in board.FindFootprintByReference("U1").Pads():
        if pad.GetNumber() in ("61", "42"):
            pad.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
    # USB-C shell: slotted PTH legs, too long for four thermal spokes to reach
    for pad in board.FindFootprintByReference("J2").Pads():
        if pad.GetNumber() == "SH":
            pad.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
    # mic GND pads (sound-port ring, MK2 SELECT) join the B.Cu pour solid:
    # the small pads leave room for only one thermal spoke
    for ref, nums in (("MK1", ("3",)), ("MK2", ("2", "3"))):
        for pad in board.FindFootprintByReference(ref).Pads():
            if pad.GetNumber() in nums:
                pad.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
    # the autorouter necks a track down next to a pad now and then; bring it
    # back to the 0.10 mm minimum (DRC checks the clearance that results)
    for t in board.GetTracks():
        if t.GetClass() == "PCB_TRACK" and t.GetWidth() < MM(TRACK):
            t.SetWidth(MM(TRACK))
    # JLC silkscreen "Minimum Line Width: >=0.15mm" (KiCad library default is 0.12)
    for fp in board.GetFootprints():
        for g in fp.GraphicalItems():
            if g.GetLayer() in (pcbnew.F_SilkS, pcbnew.B_SilkS) and g.GetClass() != "PCB_TEXT" \
                    and 0 < g.GetWidth() < MM(0.15):
                g.SetWidth(MM(0.15))

def stitch(board, pitch=1.6):
    """GND stitching vias on a grid, only where a via disk fits inside the GND
    fill of F, In1 and B and inside the +3V3 fill of In2 (so it keeps the zone
    clearance from every other copper item). Zones must be filled first."""
    gnd = board.FindNet("GND")
    r = MM(VIA_DIA / 2 + 0.05)
    fills = {}
    for z in board.Zones():
        if z.GetIsRuleArea():
            continue
        for lay in z.GetLayerSet().Seq():
            ps = z.GetFilledPolysList(lay).CloneDropTriangulation()
            ps.Deflate(r, pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, MM(0.01))
            fills.setdefault(lay, []).append(ps)
    def inside(lay, pt):
        return any(ps.Contains(pt) for ps in fills.get(lay, []))
    n = 0
    y = 1.0
    while y < BH - 0.5:
        x = 1.0
        while x < BW - 0.5:
            pt = V(x, y)
            if all(inside(l, pt) for l in (pcbnew.F_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu, pcbnew.B_Cu)):
                v = pcbnew.PCB_VIA(board)
                v.SetPosition(pt); v.SetDrill(MM(VIA_DRILL)); v.SetWidth(MM(VIA_DIA))
                v.SetNet(gnd); board.Add(v); n += 1
            x += pitch
        y += pitch
    return n

# Nets allowed on In1 (GND layer): static or slow ones only. Everything else
# is kept on F / In2 / B so that In1 stays an unbroken reference plane.
IN1_OK = {"BTN", "CHG_N", "EN_FLASH", "EN_MIC", "EN_SD", "ISET", "LED_G", "LED_G_A", "SWDIO", "SWCLK",
          "LED_R", "LED_R_A", "RESET", "TS", "VBAT_SENSE", "VSET", "GND"}

def restrict_in1(dsn_path):
    """Move every net not in IN1_OK into a DSN class with
    (use_layer F.Cu In2.Cu B.Cu). Rewrites the class section in place."""
    import re
    s = open(dsn_path).read()
    out_classes = []
    def repl(m):
        name, body = m.group(1), m.group(2)
        nets_txt = body[:body.index("(circuit")]
        rest = body[body.index("(circuit"):]
        nets = nets_txt.split()
        keep = [n for n in nets if n in IN1_OK]
        move = [n for n in nets if n not in IN1_OK]
        txt = ""
        if keep:
            txt += f"(class {name} {' '.join(keep)}\n      {rest.rstrip()}\n    )"
        if move:
            rest2 = rest.replace("(circuit", "(circuit\n        (use_layer F.Cu In2.Cu B.Cu)", 1)
            txt += ("\n    " if keep else "") + f"(class {name}_noIn1 {' '.join(move)}\n      {rest2.rstrip()}\n    )"
        out_classes.append((name, len(keep), len(move)))
        return txt
    s2 = re.sub(r"\(class (\S+) ((?:[^()]|\((?:[^()]|\([^()]*\))*\))*?)\)(?=\s*(?:\(class|\)\s*\(wiring))",
                repl, s, flags=re.S)
    open(dsn_path, "w").write(s2)
    return out_classes

LAYMAP = {"F": pcbnew.F_Cu, "In1": pcbnew.In1_Cu, "In2": pcbnew.In2_Cu, "B": pcbnew.B_Cu}

def export_obstacles(b, path):
    """Copper outlines per layer and net, holes, rule areas and the outline, for grid_route.py."""
    out = {"items": [], "rules": [], "edge": [], "pads": {}}
    def poly(ps):
        return [[(pcbnew.ToMM(o.CPoint(j).x), pcbnew.ToMM(o.CPoint(j).y)) for j in range(o.PointCount())]
                for o in (ps.Outline(i) for i in range(ps.OutlineCount()))]
    def add(item, net):
        for name, l in LAYMAP.items():
            if item.IsOnLayer(l):
                ps = pcbnew.SHAPE_POLY_SET()
                item.TransformShapeToPolygon(ps, l, 0, MM(0.005), pcbnew.ERROR_OUTSIDE)
                out["items"].append({"layer": name, "net": net, "poly": poly(ps)})
    for t in b.GetTracks():
        add(t, t.GetNetname())
    for fp in b.GetFootprints():
        for p in fp.Pads():
            add(p, p.GetNetname())
            out["pads"][f"{fp.GetReference()}.{p.GetNumber()}"] = [pcbnew.ToMM(p.GetPosition().x), pcbnew.ToMM(p.GetPosition().y), p.GetNetname()]
            if p.GetDrillSize().x > 0:
                ps = pcbnew.SHAPE_POLY_SET()
                p.TransformHoleToPolygon(ps, 0, MM(0.005), pcbnew.ERROR_OUTSIDE)
                for name in LAYMAP:
                    out["items"].append({"layer": name, "net": "__hole__" + p.GetNetname(), "poly": poly(ps)})
    for z in b.Zones():
        if z.GetIsRuleArea():
            out["rules"].append({"layers": [n for n, l in LAYMAP.items() if z.IsOnLayer(l)], "tracks": not z.GetDoNotAllowTracks(),
                                 "vias": not z.GetDoNotAllowVias(), "poly": poly(z.Outline())})
    ps = pcbnew.SHAPE_POLY_SET(); b.GetBoardPolygonOutlines(ps, False); out["edge"] = poly(ps)
    json.dump(out, open(path, "w"))

def add_hand_routes(b, routes):
    """Tracks (0.10 mm) and vias (0.5 / 0.3) from grid_route.py output."""
    n = 0
    for r in routes:
        net = b.FindNet(r["net"]); pts = r["path"]
        for a, c in zip(pts, pts[1:]):
            if a[0] == c[0]:
                t = pcbnew.PCB_TRACK(b); t.SetStart(V(a[1], a[2])); t.SetEnd(V(c[1], c[2]))
                t.SetWidth(MM(TRACK)); t.SetLayer(LAYMAP[a[0]]); t.SetNet(net); b.Add(t); n += 1
            else:
                v = pcbnew.PCB_VIA(b); v.SetPosition(V(a[1], a[2])); v.SetDrill(MM(VIA_DRILL)); v.SetWidth(MM(VIA_DIA))
                v.SetNet(net); b.Add(v); n += 1
    return n

if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "place":
        place(sys.argv[2])
    elif cmd == "dsn":
        b = pcbnew.LoadBoard(sys.argv[2])
        print("dsn", pcbnew.ExportSpecctraDSN(b, sys.argv[3]))
        if "--in1-static" in sys.argv:
            print("classes", restrict_in1(sys.argv[3]))
    elif cmd == "ses":
        b = pcbnew.LoadBoard(sys.argv[2])
        print("ses", pcbnew.ImportSpecctraSES(b, sys.argv[3]))
        gnd = b.FindNet("GND")
        full = [(0.2, 0.2), (BW - 0.2, 0.2), (BW - 0.2, BH - 0.2), (0.2, BH - 0.2)]
        for lay in (pcbnew.F_Cu, pcbnew.B_Cu):
            zone(b, gnd, lay, full, prio=0)
        fixups(b)
        refill(b)
        print("stitch vias", stitch(b))
        refill(b)
        b.Save(sys.argv[4])
        write_pro(sys.argv[4])
    elif cmd == "obstacles":
        export_obstacles(pcbnew.LoadBoard(sys.argv[2]), sys.argv[3])
    elif cmd == "hand":
        b = pcbnew.LoadBoard(sys.argv[2])
        print("hand", add_hand_routes(b, json.load(open(sys.argv[3]))))
        fixups(b)
        refill(b)
        b.Save(sys.argv[4])
        write_pro(sys.argv[4])
    elif cmd == "fill":
        b = pcbnew.LoadBoard(sys.argv[2]); refill(b); b.Save(sys.argv[3])
