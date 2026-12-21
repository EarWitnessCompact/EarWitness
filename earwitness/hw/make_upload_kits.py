#!/usr/bin/env python3
"""Upload kits for JLCPCB, PCBWay and NextPCB from dfm/out (nothing is uploaded).
  python3 -I make_upload_kits.py
PCBWay and NextPCB source parts themselves, so their BOM carries
manufacturer and MPN instead of LCSC numbers. Quantities are per panel (4 boards)."""
import csv, glob, json, os, shutil
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "dfm", "out")
KIT = os.path.join(HERE, "dfm", "upload")
db = {}
for f in glob.glob(os.path.join(HERE, "..", "sourcing", "jlc_*.json")):
    def walk(o):
        if isinstance(o, dict):
            if "componentCode" in o: db[o["componentCode"]] = o; return
            for v in o.values(): walk(v)
        elif isinstance(o, list):
            for v in o: walk(v)
    walk(json.load(open(f)))
rows = list(csv.DictReader(open(os.path.join(OUT, "bom_jlc.csv"))))
for k in ("jlcpcb", "pcbway", "nextpcb"):
    d = os.path.join(KIT, k); os.makedirs(d, exist_ok=True)
    shutil.copy(os.path.join(HERE, "dfm", "earwitness_gerbers_20261221.zip"), d)
    shutil.copy(os.path.join(OUT, "cpl_jlc.csv"), os.path.join(d, "cpl.csv"))
shutil.copy(os.path.join(OUT, "bom_jlc.csv"), os.path.join(KIT, "jlcpcb", "bom.csv"))
for k in ("pcbway", "nextpcb"):
    with open(os.path.join(KIT, k, "bom.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Item", "Designator", "Qty", "Manufacturer", "Mfg Part #", "Description", "Package", "Type", "Note"])
        for i, r in enumerate(rows, 1):
            refs = r["Designator"].split(",")
            code = r["JLCPCB Part #"]
            rec = db.get(code, {})
            if not code:   # consigned module
                mfr, mpn, desc, note = "Raytac", "MDBT53-1M", "nRF5340 BLE module", "Customer supplied (consigned)"
            else:
                mfr, mpn, desc, note = rec.get("componentBrandEn"), rec.get("componentModelEn"), (rec.get("describe") or "")[:80], f"LCSC {code}"
            w.writerow([i, ",".join(refs), len(refs), mfr, mpn, desc, r["Footprint"], "SMD", note])
print("kits in", KIT)
