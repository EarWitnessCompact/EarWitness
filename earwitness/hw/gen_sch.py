#!/usr/bin/env python3
"""Earwitness compact schematic generator (KiCad 10). Run with KiCad's bundled python.

  gen_sch.py sch   <board.kicad_pcb> <out.kicad_sch>   write the schematic
  gen_sch.py paths <board.kicad_pcb>                   link footprints to symbols

The schematic is generated from the same part table as the board (gen_pcb.PARTS),
so the two cannot drift apart silently: every footprint pad becomes a symbol pin,
every pin gets a net label or a no-connect flag, and pin electrical types follow
the datasheets so that ERC has something real to check. The board's footprints
are then linked to the symbols (KIID paths) so DRC can run the schematic parity
check.
"""
import os
import sys
import uuid

import pcbnew

sys.argv, _argv = sys.argv[:1], sys.argv
import gen_pcb as G  # noqa: E402
sys.argv = _argv

NS = uuid.UUID("6d656d69-0000-4000-8000-000000000000")
ROOT = str(uuid.uuid5(NS, "root-sheet"))
PROJECT = "earwitness"

def sym_uuid(ref):
    return str(uuid.uuid5(NS, "sym:" + ref))

# ------------------------------------------------------------ pin names ---
NAMES = {
    "U2": {"A1": "OUT", "A2": "IN", "B1": "TS", "B2": "ISET", "C1": "~{CHG}", "C2": "VSS"},
    "U3": {"1": "GND", "2": "VIN", "3": "VSET", "4": "EN", "5": "SW", "6": "VOS"},
    "U4": {"A1": "VOUT", "A2": "VIN", "B1": "GND", "B2": "ON"},
    "U5L": {"1": "OUT", "2": "GND", "3": "EN", "4": "IN", "5": "EP"},
    "U7": {"1": "~{CS}", "2": "DO", "3": "~{WP}", "4": "GND", "5": "DI", "6": "CLK",
           "7": "~{HOLD}", "8": "VCC", "9": "EP"},
    "J1": {"1": "DAT2", "2": "CD/DAT3", "3": "CMD", "4": "VDD", "5": "CLK", "6": "VSS",
           "7": "DAT0", "8": "DAT1", "9": "DET_A", "10": "DET_B", "SH": "SHIELD"},
    "MK": {"1": "DATA", "2": "SELECT", "3": "GND", "4": "CLK", "5": "VDD"},
    "D2": {"1": "IO1", "2": "IO2", "3": "GND"},
    "J0": {"1": "VBUS", "2": "D-", "3": "D+", "4": "GND"},
    "TP": {"1": "3V3", "2": "SWDIO", "3": "SWCLK", "4": "~{RESET}", "5": "GND", "6": "TX", "7": "RX"},
    "BT": {"+": "+", "-": "-"},
    "D": {"1": "K", "2": "A"},
}
NAMES["U5"] = NAMES["U6"] = NAMES["U4"]

def u1_name(num):
    n = int(num)
    return G.MDBT53_NAMES.get(n) or G.MDBT53_GPIO[n]

def pin_name(ref, num):
    if ref == "U1":
        return u1_name(num)
    if ref.startswith("MK"):
        return NAMES["MK"][num]
    if ref in ("D3", "D4"):
        return NAMES["D"][num]
    return NAMES.get(ref, {}).get(num, num)

# -------------------------------------------------- electrical types ---
def pin_type(ref, name):
    """KiCad pin electrical type from the datasheet role of the pin."""
    if ref == "U1":
        if name in ("GND", "VDD", "VDDH", "VBUS"):
            return "power_in"
        if name in ("DCC", "DECR", "DCCD", "DECD", "DCCH", "P0.00", "P0.01"):
            return "passive"          # internal regulator nodes, crystal
        if name == "SWCLK":
            return "input"
        return "bidirectional"        # GPIO, SWDIO, nRESET (pull-up), D+/D-
    if ref == "U2":
        return {"OUT": "power_out", "IN": "power_in", "VSS": "power_in", "TS": "input",
                "ISET": "passive", "~{CHG}": "open_collector"}[name]
    if ref == "U3":
        return {"GND": "power_in", "VIN": "power_in", "VSET": "passive", "EN": "input",
                "SW": "output", "VOS": "power_in"}[name]
    if ref in ("U4", "U5", "U6"):
        return {"VOUT": "power_out", "VIN": "power_in", "GND": "power_in", "ON": "input"}[name]
    if ref == "U5L":   # DNP alternative to U5 on the same output net: not a second driver
        return {"OUT": "passive", "GND": "power_in", "EN": "input", "IN": "power_in", "EP": "passive"}[name]
    if ref == "U7":
        return {"~{CS}": "input", "DO": "tri_state", "~{WP}": "input", "GND": "power_in",
                "DI": "input", "CLK": "input", "~{HOLD}": "input", "VCC": "power_in",
                "EP": "passive"}[name]
    if ref.startswith("MK"):
        return {"DATA": "tri_state", "SELECT": "input", "GND": "power_in", "CLK": "input",
                "VDD": "power_in"}[name]
    if ref == "J1":
        return {"VDD": "power_in", "VSS": "power_in"}.get(name, "passive")
    if ref == "D2" and name == "GND":
        return "passive"
    return "passive"

# Nets fed from outside the board or through passives: PWR_FLAG marks the source.
PWR_FLAG_NETS = ["GND", "VBUS", "+3V3", "VBUS_MCU"]   # VBAT is driven by U2 OUT

# -------------------------------------------------------------- symbols ---
PITCH = 2.54

def q(v):
    return round(v / 1.27) * 1.27

def lib_symbol(lib_id, ref_prefix, pins, width, value, footprint):
    """pins: list of (num, name, type, side) side in 'L','R'. Returns (text,
    {num: (x, y, side)}) with pin tip coordinates in symbol space (y up)."""
    left = [p for p in pins if p[3] == "L"]
    right = [p for p in pins if p[3] == "R"]
    rows = max(len(left), len(right), 1)
    top = q((rows - 1) * PITCH / 2)
    w2 = q(width / 2)
    tips = {}
    out = [f'(symbol "{lib_id}" (pin_names (offset 0.508)) (exclude_from_sim no) (in_bom yes) (on_board yes)',
           f'  (property "Reference" "{ref_prefix}" (at 0 {top + 2.54:.2f} 0) (effects (font (size 1.27 1.27))))',
           f'  (property "Value" "{value}" (at 0 {-top - 2.54:.2f} 0) (effects (font (size 1.27 1.27))))',
           f'  (property "Footprint" "{footprint}" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))',
           f'  (property "Datasheet" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))',
           f'  (symbol "{lib_id.split(":")[1]}_0_1"',
           f'    (rectangle (start {-w2:.2f} {top + 1.27:.2f}) (end {w2:.2f} {-top - 1.27:.2f})'
           f' (stroke (width 0.254) (type default)) (fill (type background))))',
           f'  (symbol "{lib_id.split(":")[1]}_1_1"']
    for side, group in (("L", left), ("R", right)):
        for i, (num, name, typ, _s) in enumerate(group):
            y = q(top - i * PITCH)
            x = -w2 - PITCH if side == "L" else w2 + PITCH
            ang = 0 if side == "L" else 180
            tips[num] = (x, y, side)
            out.append(f'    (pin {typ} line (at {x:.2f} {y:.2f} {ang}) (length 2.54)'
                       f' (name "{name}" (effects (font (size 1.016 1.016))))'
                       f' (number "{num}" (effects (font (size 1.016 1.016)))))')
    out.append('  )')
    out.append('  (embedded_fonts no))')
    return "\n".join(out), tips, top

PWR_FLAG_SYM = '''(symbol "earwitness:PWR_FLAG" (power) (pin_numbers (hide yes)) (pin_names (offset 0) (hide yes)) (exclude_from_sim no) (in_bom yes) (on_board yes)
  (property "Reference" "#FLG" (at 0 1.905 0) (effects (font (size 1.27 1.27)) (hide yes)))
  (property "Value" "PWR_FLAG" (at 0 3.81 0) (effects (font (size 1.27 1.27))))
  (property "Footprint" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
  (property "Datasheet" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
  (symbol "PWR_FLAG_0_0" (pin power_out line (at 0 0 90) (length 0) (name "~" (effects (font (size 1.27 1.27)))) (number "1" (effects (font (size 1.27 1.27))))))
  (symbol "PWR_FLAG_0_1" (polyline (pts (xy 0 0) (xy 0 1.27) (xy -1.016 1.905) (xy 0 2.54) (xy 1.016 1.905) (xy 0 1.27)) (stroke (width 0) (type default)) (fill (type none))))
  (embedded_fonts no))'''

def side_for(ref, num, name, typ, idx, n):
    if ref == "U1":
        return "L" if int(num) <= 33 else "R"
    if typ in ("power_in", "power_out") and name in ("GND", "VSS"):
        return "R"
    return "L" if idx < (n + 1) // 2 else "R"

def build(board_path, out_path):
    board = pcbnew.LoadBoard(board_path)
    fps = {fp.GetReference(): fp for fp in board.GetFootprints()}
    libsyms, items = [], []
    x0, y0, col_w, row_gap = 30.48, 30.48, 55.88, 10.16
    cx, cy, row_h = x0, y0, 0
    order = list(G.PARTS.keys())
    order.remove("U1")
    order = ["U1"] + order
    for ref in order:
        p = G.PARTS[ref]
        fp = fps[ref]
        nums = []
        for pad in fp.Pads():
            n = pad.GetNumber()
            if n and n not in nums:
                nums.append(n)
        if ref == "U1":
            nums.sort(key=int)
        pins = []
        for i, n in enumerate(nums):
            name = pin_name(ref, n)
            typ = pin_type(ref, name)
            pins.append((n, name, typ, side_for(ref, n, name, typ, i, len(nums))))
        lib_id = f"earwitness:{ref}"
        width = 22.86 if ref == "U1" else (15.24 if len(nums) > 2 else 7.62)
        prefix = "".join(c for c in ref if c.isalpha())
        text, tips, top = lib_symbol(lib_id, prefix, pins, width, p["value"], p["fp"].replace("custom:", "earwitness:"))
        libsyms.append(text)
        h = 2 * top + 7.62
        if cy + h > 400:
            cy, cx = y0, cx + col_w * (2 if ref == "U1" else 1)
        if ref == "U1":
            sx, sy = q(cx + 30.48), q(cy + top + 5.08)
        else:
            sx, sy = q(cx + 20.32), q(cy + top + 5.08)
        su = sym_uuid(ref)
        dnp = "yes" if p["dnp"] else "no"
        items.append(
            f'(symbol (lib_id "{lib_id}") (at {sx:.2f} {sy:.2f} 0) (unit 1) (exclude_from_sim no)'
            f' (in_bom {"no" if p["dnp"] else "yes"}) (on_board yes) (dnp {dnp}) (uuid "{su}")\n'
            f'  (property "Reference" "{ref}" (at {sx:.2f} {sy - top - 3.81:.2f} 0) (effects (font (size 1.27 1.27))))\n'
            f'  (property "Value" "{p["value"]}" (at {sx:.2f} {sy + top + 3.81:.2f} 0) (effects (font (size 1.27 1.27))))\n'
            f'  (property "Footprint" "{p["fp"].replace("custom:", "earwitness:")}" (at {sx:.2f} {sy:.2f} 0) (effects (font (size 1.27 1.27)) (hide yes)))\n'
            f'  (property "Datasheet" "" (at {sx:.2f} {sy:.2f} 0) (effects (font (size 1.27 1.27)) (hide yes)))\n'
            + "".join(f'  (pin "{n}" (uuid "{uuid.uuid5(NS, "pin:" + ref + ":" + n)}"))\n' for n in nums)
            + f'  (instances (project "{PROJECT}" (path "/{ROOT}" (reference "{ref}") (unit 1)))))')
        for n, (px, py, side) in tips.items():
            tx, ty = sx + px, sy - py
            net = p["pins"].get(n)
            if net is None:
                items.append(f'(no_connect (at {tx:.2f} {ty:.2f}) (uuid "{uuid.uuid5(NS, "nc:" + ref + n)}"))')
                continue
            ex = tx - 2.54 if side == "L" else tx + 2.54
            items.append(f'(wire (pts (xy {tx:.2f} {ty:.2f}) (xy {ex:.2f} {ty:.2f})) (stroke (width 0) (type default))'
                         f' (uuid "{uuid.uuid5(NS, "w:" + ref + n)}"))')
            ang, just = (180, "right") if side == "L" else (0, "left")
            items.append(f'(global_label "{net}" (shape passive) (at {ex:.2f} {ty:.2f} {ang}) (effects (font (size 1.27 1.27)) (justify {just} bottom))'
                         f' (uuid "{uuid.uuid5(NS, "l:" + ref + n)}"))')
        cy += h + row_gap
    # power flags in a row at the bottom right
    libsyms.append(PWR_FLAG_SYM)
    fx, fy = 30.48, 15.24
    for i, net in enumerate(PWR_FLAG_NETS):
        x = q(fx + i * 15.24)
        ref = f"#FLG{i + 1:02d}"
        items.append(
            f'(symbol (lib_id "earwitness:PWR_FLAG") (at {x:.2f} {fy:.2f} 0) (unit 1) (exclude_from_sim no) (in_bom yes) (on_board yes) (dnp no)'
            f' (uuid "{uuid.uuid5(NS, "flag:" + net)}")\n'
            f'  (property "Reference" "{ref}" (at {x:.2f} {fy - 3:.2f} 0) (effects (font (size 1.27 1.27)) (hide yes)))\n'
            f'  (property "Value" "PWR_FLAG" (at {x:.2f} {fy - 4:.2f} 0) (effects (font (size 1.27 1.27))))\n'
            f'  (property "Footprint" "" (at {x:.2f} {fy:.2f} 0) (effects (font (size 1.27 1.27)) (hide yes)))\n'
            f'  (property "Datasheet" "" (at {x:.2f} {fy:.2f} 0) (effects (font (size 1.27 1.27)) (hide yes)))\n'
            f'  (pin "1" (uuid "{uuid.uuid5(NS, "flagpin:" + net)}"))\n'
            f'  (instances (project "{PROJECT}" (path "/{ROOT}" (reference "{ref}") (unit 1)))))')
        items.append(f'(wire (pts (xy {x:.2f} {fy:.2f}) (xy {x:.2f} {fy + 2.54:.2f})) (stroke (width 0) (type default))'
                     f' (uuid "{uuid.uuid5(NS, "fw:" + net)}"))')
        items.append(f'(global_label "{net}" (shape passive) (at {x:.2f} {fy + 2.54:.2f} 0) (effects (font (size 1.27 1.27)) (justify left bottom))'
                     f' (uuid "{uuid.uuid5(NS, "fl:" + net)}"))')
    doc = ['(kicad_sch (version 20250114) (generator "earwitness_gen_sch") (generator_version "10.0")',
           f'  (uuid "{ROOT}")',
           '  (paper "A2")',
           '  (title_block (title "Earwitness compact (nRF5340 voice logger)") (date "2026-12-20") (rev "A")'
           ' (comment 1 "Generated by hw/gen_sch.py from gen_pcb.PARTS - do not edit by hand"))',
           '  (lib_symbols',
           "\n".join(libsyms),
           '  )',
           "\n".join(items),
           f'  (sheet_instances (path "/" (page "1")))',
           '  (embedded_fonts no)',
           ')']
    open(out_path, "w").write("\n".join(doc) + "\n")
    d = os.path.dirname(os.path.abspath(out_path))
    lib = ['(kicad_symbol_lib (version 20241209) (generator "earwitness_gen_sch") (generator_version "10.0")']
    lib += [t.replace('(symbol "earwitness:', '(symbol "', 1) for t in libsyms]
    open(os.path.join(d, "earwitness.kicad_sym"), "w").write("\n".join(lib) + "\n)\n")
    open(os.path.join(d, "sym-lib-table"), "w").write(
        '(sym_lib_table\n  (version 7)\n  (lib (name "earwitness")(type "KiCad")(uri "${KIPRJMOD}/earwitness.kicad_sym")(options "")(descr "Earwitness compact symbols (generated)"))\n)\n')
    print("schematic", out_path, len(order), "symbols")

def sch_unconnected(netlist_path):
    """(ref, pad) -> "unconnected-(...)" net names from a schematic netlist
    (kicad-cli sch export netlist --format kicadsexpr)."""
    import re
    s = open(netlist_path).read()
    s = s[s.index("(nets"):]
    out = {}
    for blk in re.split(r"\(net\s*\n", s)[1:]:
        name = re.search(r'\(name "([^"]*)"\)', blk).group(1)
        if name.startswith("unconnected-"):
            for r, p in re.findall(r'\(node\s*\(ref "([^"]+)"\)\s*\(pin "([^"]*)"\)', blk):
                out[(r, p)] = name
    return out

def link_paths(board_path, netlist_path=None):
    """Symbol paths, library ids and BOM flags on the footprints; with a
    netlist, also give no-connect pads the schematic's single-pin net names so
    that the schematic parity check compares like with like."""
    b = pcbnew.LoadBoard(board_path)
    unc = sch_unconnected(netlist_path) if netlist_path else {}
    for fp in b.GetFootprints():
        for pad in fp.Pads():
            name = unc.get((fp.GetReference(), pad.GetNumber()))
            if name and not pad.GetNetname():
                ni = b.FindNet(name)
                if ni is None:
                    ni = pcbnew.NETINFO_ITEM(b, name)
                    b.Add(ni)
                pad.SetNet(ni)
    for fp in b.GetFootprints():
        fp.SetPath(pcbnew.KIID_PATH("/" + sym_uuid(fp.GetReference())))
        lib, name = G.PARTS[fp.GetReference()]["fp"].replace("custom:", "earwitness:").split(":", 1)
        fp.SetFPID(pcbnew.LIB_ID(lib, name))
        if G.PARTS[fp.GetReference()].get("dnp"):
            fp.SetExcludedFromBOM(True)      # same as the symbol's in_bom no
    b.Save(board_path)
    print("linked", len(b.GetFootprints()), "footprints")

if __name__ == "__main__":
    if sys.argv[1] == "sch":
        build(sys.argv[2], sys.argv[3])
    elif sys.argv[1] == "paths":
        link_paths(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)
