#!/usr/bin/env python3
"""Fabrication outputs for JLC from the panel (KiCad 10). Run with KiCad's python.

  gen_fab.py <panel.kicad_pcb> <outdir>

Writes gerbers/ (Gerber X2 + Excellon), bom_jlc.csv, cpl_jlc.csv and
bom_cost.csv (unit prices from the JLC part search saved in earwitness/sourcing).
Nothing is uploaded anywhere.
"""
import csv
import json
import os
import subprocess
import sys

import pcbnew

KC = os.environ.get("KICAD_CLI", os.path.expanduser("~/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli"))
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "sourcing")

# LCSC part per board reference (chosen 2026-12-20 from the JLC part search;
# "base" = JLC basic part). None = not placed by JLC.
LCSC = {
    "U1": "CONSIGN", "U2": "C478468", "U3": "C38060243", "U4": "C2680319", "U5": "C2655476",
    "U6": "C2655476", "U5L": None, "U7": "C2940195", "MK1": "C3171752", "MK2": "C3171752",
    "J1": "C585350", "SW1": "C318884", "Y1": "C99009", "D1": "C126835", "D2": "C1855726",
    "D3": "C160479", "D4": "C130719", "F1": "C151138", "L1": "C2836050", "L2": "C2836050",
    "L3": "C307603", "RT1": "C49247681",
    "R1": "C25101", "R2": "C25100", "R3": "C25100", "R4": "C25867", "R5": "C163476",
    "R6": "C11702", "R7": "C11702", "R8": "C26083", "R9": "C2998054",
    "R12": "C25792", "R13": "C25792", "R14": "C25792", "R15": "C25792", "R17": "C25792", "R16": "C25092",
    "C1": "C14445", "C2": "C14445", "C6": "C14445", "C10": "C14445", "C20": "C14445",
    "C3": "C1705", "C8": "C1705", "C9": "C19702", "C15": "C19702",
    "C4": "C1525", "C14": "C1525", "C16": "C1525", "C17": "C1525", "C18": "C1525", "C19": "C1525",
    "C5": "C23733", "C7": "C107369",
    "TP": None,
    # 2026-12-21: USB-C J2 replaces the pogo pads; J3 is the polarised battery socket
    "J2": "C3197899", "J3": "C505023", "R18": "C25905", "R19": "C25905",
}

def part_db():
    db = {}
    for f in os.listdir(SRC):
        if not (f.startswith("jlc_") and f.endswith(".json")):
            continue
        d = json.load(open(os.path.join(SRC, f)))
        def walk(o):
            if isinstance(o, dict):
                if "componentCode" in o and "stockCount" in o:
                    db[o["componentCode"]] = o
                for v in o.values():
                    walk(v)
            elif isinstance(o, list):
                for v in o:
                    walk(v)
        walk(d)
    return db

def base_ref(ref):
    return ref.rsplit("_", 1)[0] if "_" in ref and ref.rsplit("_", 1)[1].isdigit() else ref

def main(panel, outdir):
    os.makedirs(os.path.join(outdir, "gerbers"), exist_ok=True)
    g = os.path.join(outdir, "gerbers")
    layers = "F.Cu,In1.Cu,In2.Cu,B.Cu,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,F.Mask,B.Mask,Edge.Cuts"
    subprocess.run([KC, "pcb", "export", "gerbers", "--layers", layers, "--subtract-soldermask",
                    "-o", g + "/", panel], check=True, capture_output=True)
    subprocess.run([KC, "pcb", "export", "drill", "--format", "excellon", "--excellon-separate-th",
                    "--generate-map", "--map-format", "gerberx2", "-o", g + "/", panel], check=True, capture_output=True)
    pos = os.path.join(outdir, "pos_kicad.csv")
    subprocess.run([KC, "pcb", "export", "pos", "--format", "csv", "--units", "mm", "--side", "both",
                    "--exclude-dnp", "-o", pos, panel], check=True, capture_output=True)
    b = pcbnew.LoadBoard(panel)
    db = part_db()
    # CPL in JLC column names
    rows = list(csv.DictReader(open(pos)))
    with open(os.path.join(outdir, "cpl_jlc.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Designator", "Mid X", "Mid Y", "Layer", "Rotation"])
        n = 0
        for r in rows:
            if LCSC.get(base_ref(r["Ref"])) is None:
                continue
            w.writerow([r["Ref"], r["PosX"] + "mm", r["PosY"] + "mm",
                        "Top" if r["Side"] == "top" else "Bottom", r["Rot"]])
            n += 1
    # BOM grouped by LCSC part
    groups = {}
    for fp in b.GetFootprints():
        ref = fp.GetReference()
        code = LCSC.get(base_ref(ref))
        if code is None or fp.IsDNP():
            continue
        g_ = groups.setdefault(code, {"refs": [], "value": fp.GetValue(), "fp": fp.GetFPID().GetLibItemName().wx_str()})
        g_["refs"].append(ref)
    with open(os.path.join(outdir, "bom_jlc.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Comment", "Designator", "Footprint", "JLCPCB Part #"])
        for code, g_ in sorted(groups.items(), key=lambda kv: kv[1]["refs"][0]):
            # consigned parts (bought elsewhere and sent to JLC) carry no LCSC number
            w.writerow([g_["value"] + (" (consigned: DigiKey MDBT53-1M)" if code == "CONSIGN" else ""),
                        ",".join(sorted(g_["refs"])), g_["fp"], "" if code == "CONSIGN" else code])
    # cost table, per board (refs without suffix) and per panel
    with open(os.path.join(outdir, "bom_cost.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["LCSC", "model", "library", "stock", "qty_per_board", "unit_usd_qty1", "line_usd_per_board"])
        total = 0.0
        ext = 0
        for code, g_ in sorted(groups.items()):
            q1 = len([r for r in g_["refs"] if base_ref(r) == r])
            rec = db.get(code, {}) if code != "CONSIGN" else {
                "componentModelEn": "MDBT53-1M (DigiKey, consigned)", "componentLibraryType": "consigned",
                "stockCount": None, "componentPrices": [{"productPrice": 7.00}]}
            pr = (rec.get("componentPrices") or [{}])[0].get("productPrice")
            lib = rec.get("componentLibraryType")
            ext += lib not in ("base", "consigned")
            line = (pr or 0) * q1
            total += line
            w.writerow([code, rec.get("componentModelEn"), lib, rec.get("stockCount"), q1, pr, round(line, 4)])
    print(f"cpl rows {n}, bom lines {len(groups)}, extended lines {ext}, parts per board ${total:.2f}")

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
