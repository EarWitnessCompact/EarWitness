#!/usr/bin/env python3
"""Quantify what the signal tracks on In1 (GND layer) do to the board.
Run with KiCad's bundled python:  analyze_in1.py <board.kicad_pcb> <out.json>

Reports
  1. In1 tracks per net with their signal class
  2. In1 GND fill: number of separate copper pieces, area, area lost to tracks
  3. For every outer-layer track of a fast net: length that runs over a gap in
     its reference plane (F.Cu -> In1 GND, B.Cu -> In2 +3V3)
  4. In1 / In2 tracks that run on top of each other (broadside coupling), by
     net pair and overlap length
"""
import json
import sys

import pcbnew

MM = pcbnew.FromMM
TOMM = pcbnew.ToMM

FAST = {  # net: (what, edge or clock note)
    "USB_DP": "USB FS 12 Mbps", "USB_DM": "USB FS 12 Mbps",
    "USB_DP_C": "USB FS 12 Mbps", "USB_DM_C": "USB FS 12 Mbps",
    "PDM_CLK": "PDM clock ~1-3 MHz", "PDM_DIN": "PDM data",
    "SD_SCK": "SD SPI clock", "SD_SCK_MCU": "SD SPI clock", "SD_MOSI": "SD SPI", "SD_MISO": "SD SPI",
    "SD_CS": "SD SPI", "NOR_SCK": "NOR SPI clock", "NOR_MOSI": "NOR SPI", "NOR_MISO": "NOR SPI",
    "NOR_CS": "NOR SPI", "NOR_WP": "NOR SPI", "NOR_HOLD": "NOR SPI", "XL1": "32 kHz crystal",
    "XL2": "32 kHz crystal", "SW": "buck switch node", "DCC": "nRF DC/DC switch", "DCCD": "nRF DC/DC switch",
    "SWCLK": "debug", "SWDIO": "debug", "UART_TX": "UART", "UART_RX": "UART",
}
STATIC = {"CHG_N": "status (static)", "LED_R": "LED (static)", "LED_G": "LED (static)",
          "EN_MIC": "enable (static)", "EN_SD": "enable (static)", "EN_FLASH": "enable (static)",
          "BTN": "button (static)", "RESET": "reset (static)", "VBAT_SENSE": "ADC (slow)"}

def cls(net):
    if net in FAST:
        return "fast", FAST[net]
    if net in STATIC:
        return "static", STATIC[net]
    if net.startswith("+") or net in ("VBAT", "VBUS", "VBUS_IN", "VBUS_MCU", "GND", "DECR", "DECD"):
        return "power", "supply"
    return "other", ""

def track_poly(t):
    ps = pcbnew.SHAPE_POLY_SET()
    t.TransformShapeToPolygon(ps, t.GetLayer(), 0, MM(0.005), pcbnew.ERROR_INSIDE)
    return ps

def main(path, out):
    b = pcbnew.LoadBoard(path)
    pcbnew.ZONE_FILLER(b).Fill(b.Zones())
    outline = pcbnew.SHAPE_POLY_SET()
    b.GetBoardPolygonOutlines(outline, False)
    board_area = outline.Area() / 1e12
    fills = {}
    for z in b.Zones():
        if z.GetIsRuleArea():
            continue
        for lay in z.GetLayerSet().Seq():
            fp = z.GetFilledPolysList(lay).CloneDropTriangulation()
            fills.setdefault(lay, pcbnew.SHAPE_POLY_SET()).BooleanAdd(fp)
    res = {"board": path}
    # 1. In1 tracks
    in1 = {}
    for t in b.GetTracks():
        if t.GetClass() == "PCB_VIA" or t.GetLayer() != pcbnew.In1_Cu:
            continue
        in1[t.GetNetname()] = in1.get(t.GetNetname(), 0) + TOMM(t.GetLength())
    res["in1_tracks"] = [{"net": n, "mm": round(l, 1), "class": cls(n)[0], "what": cls(n)[1]}
                         for n, l in sorted(in1.items(), key=lambda kv: -kv[1])]
    res["in1_total_mm"] = round(sum(in1.values()), 1)
    # 2. In1 plane integrity
    g = fills.get(pcbnew.In1_Cu)
    res["in1_gnd_pieces"] = g.OutlineCount()
    res["in1_gnd_area_mm2"] = round(g.Area() / 1e12, 1)
    res["board_area_mm2"] = round(board_area, 1)
    lost = pcbnew.SHAPE_POLY_SET()
    for t in b.GetTracks():
        if t.GetClass() != "PCB_VIA" and t.GetLayer() == pcbnew.In1_Cu:
            ps = pcbnew.SHAPE_POLY_SET()
            t.TransformShapeToPolygon(ps, pcbnew.In1_Cu, MM(0.2), MM(0.005), pcbnew.ERROR_OUTSIDE)
            lost.BooleanAdd(ps)
    res["in1_area_taken_by_tracks_mm2"] = round(lost.Area() / 1e12, 1)
    # 3. outer tracks over reference-plane gaps
    refs = {pcbnew.F_Cu: pcbnew.In1_Cu, pcbnew.B_Cu: pcbnew.In2_Cu}
    over = {}
    for t in b.GetTracks():
        if t.GetClass() == "PCB_VIA" or t.GetLayer() not in refs:
            continue
        n = t.GetNetname()
        c = cls(n)[0]
        if c not in ("fast",):
            continue
        ref = fills.get(refs[t.GetLayer()])
        ps = track_poly(t)
        a0 = ps.Area()
        ps.BooleanSubtract(ref)
        w = TOMM(t.GetWidth())
        gap_mm = ps.Area() / 1e12 / w if w else 0
        if gap_mm > 0.05:
            key = (n, b.GetLayerName(t.GetLayer()))
            over[key] = over.get(key, 0) + gap_mm
    res["fast_over_gap"] = [{"net": k[0], "layer": k[1], "mm_over_gap": round(v, 2), "what": FAST[k[0]]}
                            for k, v in sorted(over.items(), key=lambda kv: -kv[1])]
    # 4. In1 / In2 broadside overlap
    in2 = [t for t in b.GetTracks() if t.GetClass() != "PCB_VIA" and t.GetLayer() == pcbnew.In2_Cu]
    pairs = {}
    for t1 in b.GetTracks():
        if t1.GetClass() == "PCB_VIA" or t1.GetLayer() != pcbnew.In1_Cu:
            continue
        p1 = track_poly(t1)
        for t2 in in2:
            if t2.GetNetname() == t1.GetNetname():
                continue
            p = p1.CloneDropTriangulation()
            p.BooleanIntersection(track_poly(t2))
            a = p.Area() / 1e12
            if a > 0:
                w = min(TOMM(t1.GetWidth()), TOMM(t2.GetWidth()))
                k = tuple(sorted((t1.GetNetname(), t2.GetNetname())))
                pairs[k] = pairs.get(k, 0) + a / w
    res["in1_in2_overlap"] = [{"nets": list(k), "mm": round(v, 2)} for k, v in sorted(pairs.items(), key=lambda kv: -kv[1]) if v > 0.2]
    json.dump(res, open(out, "w"), indent=1, ensure_ascii=False)
    print(json.dumps({k: res[k] for k in ("in1_total_mm", "in1_gnd_pieces", "in1_gnd_area_mm2", "board_area_mm2",
                                          "in1_area_taken_by_tracks_mm2")}))
    for r in res["in1_tracks"]:
        print("  In1", r)
    for r in res["fast_over_gap"]:
        print("  gap", r)
    for r in res["in1_in2_overlap"]:
        print("  ovl", r)

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
