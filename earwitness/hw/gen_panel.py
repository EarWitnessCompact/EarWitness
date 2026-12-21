#!/usr/bin/env python3
"""Earwitness compact assembly panel (KiCad 10). Run with KiCad's bundled python.

  gen_panel.py <board.kicad_pcb> <panel.kicad_pcb>

JLC Standard PCBA needs a board or panel of at least 70 x 70 mm with edge rails
and fiducials (JLC PCB Assembly Capabilities). The Earwitness compact board is 33 x 33 mm with
R3 corners, so V-cut is not possible: 2 x 2 boards, milled gaps (2 mm, 3 mm between columns for the USB-C overhang), mouse-bite
tabs, 5 mm rails on all sides, 3 fiducials per side and 4 tooling holes.
Nets and references of copy k (k > 0) get the suffix "_k" so that the panel's
own DRC treats the four boards as separate circuits.
"""
import math
import sys

import pcbnew

MM = pcbnew.FromMM
V = lambda x, y: pcbnew.VECTOR2I(MM(x), MM(y))

BW = BH = 33.0
RAIL, GAP = 5.0, 2.0
GAPX = 3.0             # J2 (USB-C) overhangs the left board edge by 2.15 mm (courtyard 2.78)
NX = NY = 2
W = 2 * RAIL + (NX + 1) * GAPX + NX * BW
H = 2 * RAIL + (NY + 1) * GAP + NY * BH
TAB_W = 5.0            # JLC: "For breakaway with mouse-bites, the minimum width is 5mm"
BITE_D, BITE_PITCH, BITE_IN = 0.5, 0.75, 0.15   # JLC: 0.5-0.8 mm holes, 0.2-0.3 mm apart
N_BITES = 6
TOOL_D = 2.0            # JLC: "5 mm tooling edges, 2 mm tooling holes, 1 mm fiducials
FID_EDGE = 3.85         #  centered at 3.85 mm from the panel edges" (PCB capabilities page)
FID_CU, FID_MASK = 1.0, 2.0

# tab centres on each board edge, board coordinates (avoid microSD opening
# x 9.6-23.4 at the bottom, the side-push button y 8-16 on the right, corners,
# and the USB-C notch and overhang y 11.4-25.2 on the left edge, which faces the
# right tabs of the neighbouring board across the gap)
TABS = {"top": [6.0, 27.0], "bottom": [5.5, 27.5], "left": [5.5, 27.8], "right": [5.5, 27.8]}

def offsets():
    for j in range(NY):
        for i in range(NX):
            yield i + NX * j, RAIL + GAPX + i * (BW + GAPX), RAIL + GAP + j * (BH + GAP)

def rect_poly(x0, y0, x1, y1):
    ps = pcbnew.SHAPE_POLY_SET()
    ch = pcbnew.SHAPE_LINE_CHAIN()
    for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)):
        ch.Append(MM(x), MM(y))
    ch.SetClosed(True)
    ps.AddOutline(ch)
    return ps

def clone_board_into(panel, items, k, dx, dy, nets):
    """Copy the original board items (footprints, tracks, zones, drawings
    except Edge.Cuts) into the panel, moved by (dx, dy), with net and
    reference suffixes for k > 0."""
    sfx = "" if k == 0 else f"_{k}"
    def pnet(n):
        name = n.GetNetname()
        if not name:
            return None
        name = name + sfx
        if name not in nets:
            ni = pcbnew.NETINFO_ITEM(panel, name)
            panel.Add(ni)
            nets[name] = ni
        return nets[name]
    d = V(dx, dy)
    fps, tracks, zones, drawings = items
    for fp0 in fps:
        fp = pcbnew.FOOTPRINT(fp0)
        panel.Add(fp)
        fp.Move(d)
        fp.SetReference(fp0.GetReference() + sfx)
        # J2's footprint carries its own board slot on Edge.Cuts; the panel
        # outline already includes it (from GetBoardPolygonOutlines)
        for g in list(fp.GraphicalItems()):
            if g.GetLayer() == pcbnew.Edge_Cuts:
                fp.Remove(g)
        for p0, p in zip(fp0.Pads(), fp.Pads()):
            n = pnet(p0.GetNet())
            if n is not None:
                p.SetNet(n)
    for t0 in tracks:
        t = t0.Duplicate().Cast()
        panel.Add(t)
        t.Move(d)
        n = pnet(t0.GetNet())
        if n is not None:
            t.SetNet(n)
    for z0 in zones:
        z = pcbnew.ZONE(z0)
        panel.Add(z)
        z.Move(d)
        if not z0.GetIsRuleArea():
            n = pnet(z0.GetNet())
            if n is not None:
                z.SetNet(n)
    for dr0 in drawings:
        if dr0.GetLayer() == pcbnew.Edge_Cuts:
            continue
        dr = dr0.Duplicate().Cast()
        panel.Add(dr)
        dr.Move(d)

def edge_poly(panel, pts):
    s = pcbnew.PCB_SHAPE(panel)
    s.SetShape(pcbnew.SHAPE_T_POLY)
    s.SetPolyPoints([pcbnew.VECTOR2I(int(x), int(y)) for x, y in pts])
    s.SetFilled(False)
    s.SetLayer(pcbnew.Edge_Cuts)
    s.SetWidth(MM(0.05))
    panel.Add(s)

def npth(panel, x, y, d, ref):
    fp = pcbnew.FOOTPRINT(panel)
    fp.SetReference(ref)
    fp.Reference().SetVisible(False)
    fp.Value().SetVisible(False)
    fp.SetAttributes(pcbnew.FP_EXCLUDE_FROM_POS_FILES | pcbnew.FP_EXCLUDE_FROM_BOM | pcbnew.FP_BOARD_ONLY)
    p = pcbnew.PAD(fp)
    p.SetAttribute(pcbnew.PAD_ATTRIB_NPTH)
    p.SetShape(pcbnew.PAD_SHAPE_CIRCLE)
    p.SetSize(V(d, d))
    p.SetDrillSize(V(d, d))
    p.SetLayerSet(pcbnew.PAD.UnplatedHoleMask())
    fp.Add(p)
    fp.SetPosition(V(x, y))
    panel.Add(fp)

def fiducial(panel, x, y, ref, back):
    fp = pcbnew.FOOTPRINT(panel)
    fp.SetReference(ref)
    fp.Reference().SetVisible(False)
    fp.Value().SetVisible(False)
    fp.SetAttributes(pcbnew.FP_EXCLUDE_FROM_POS_FILES | pcbnew.FP_EXCLUDE_FROM_BOM | pcbnew.FP_BOARD_ONLY)
    p = pcbnew.PAD(fp)
    p.SetNumber("1")
    p.SetAttribute(pcbnew.PAD_ATTRIB_SMD)
    p.SetShape(pcbnew.PAD_SHAPE_CIRCLE)
    p.SetSize(V(FID_CU, FID_CU))
    ls = pcbnew.LSET(); ls.AddLayer(pcbnew.F_Cu); ls.AddLayer(pcbnew.F_Mask)
    p.SetLayerSet(ls)
    p.SetLocalSolderMaskMargin(MM((FID_MASK - FID_CU) / 2))
    fp.Add(p)
    fp.SetPosition(V(x, y))
    panel.Add(fp)
    if back:
        fp.Flip(fp.GetPosition(), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)

def build(src_path, out_path):
    panel = pcbnew.LoadBoard(src_path)          # keeps stack-up, rules, net classes
    items = (list(panel.GetFootprints()), list(panel.GetTracks()), list(panel.Zones()), list(panel.GetDrawings()))
    bo = pcbnew.SHAPE_POLY_SET()
    panel.GetBoardPolygonOutlines(bo, False)
    nets = {}
    outline = pcbnew.SHAPE_POLY_SET()
    for k, dx, dy in offsets():
        b = bo.CloneDropTriangulation()
        b.Move(V(dx, dy))
        outline.BooleanAdd(b)
        clone_board_into(panel, items, k, dx, dy, nets)
    for group in items:
        for it in group:
            panel.Remove(it)
    # milled area = inside of the rails, minus boards, minus tabs
    cut = rect_poly(RAIL, RAIL, W - RAIL, H - RAIL)
    cut.BooleanSubtract(outline)
    tabs = pcbnew.SHAPE_POLY_SET()
    bites = []
    for k, dx, dy in offsets():
        for side, pos in TABS.items():
            for c in pos:
                if side in ("top", "bottom"):
                    x = dx + c
                    ye = dy if side == "top" else dy + BH
                    sgn = -1 if side == "top" else 1
                    tabs.BooleanAdd(rect_poly(x - TAB_W / 2, min(ye, ye + sgn * GAP) - 0.01,
                                              x + TAB_W / 2, max(ye, ye + sgn * GAP) + 0.01))
                    for i in range(N_BITES):
                        bites.append((x + (i - (N_BITES - 1) / 2) * BITE_PITCH, ye - sgn * BITE_IN))
                else:
                    y = dy + c
                    xe = dx if side == "left" else dx + BW
                    sgn = -1 if side == "left" else 1
                    tabs.BooleanAdd(rect_poly(min(xe, xe + sgn * GAPX) - 0.01, y - TAB_W / 2,
                                              max(xe, xe + sgn * GAPX) + 0.01, y + TAB_W / 2))
                    for i in range(N_BITES):
                        bites.append((xe - sgn * BITE_IN, y + (i - (N_BITES - 1) / 2) * BITE_PITCH))
    cut.BooleanSubtract(tabs)
    # outer frame
    edge_poly(panel, [(0, 0), (MM(W), 0), (MM(W), MM(H)), (0, MM(H))])
    for o in range(cut.OutlineCount()):
        ch = cut.Outline(o)
        edge_poly(panel, [(ch.CPoint(i).x, ch.CPoint(i).y) for i in range(ch.PointCount())])
    for i, (x, y) in enumerate(bites):
        npth(panel, x, y, BITE_D, f"MB{i + 1}")
    for i, (x, y) in enumerate(((2.5, 2.5), (W - 2.5, 2.5), (2.5, H - 2.5), (W - 2.5, H - 2.5))):  # rail corners
        npth(panel, x, y, TOOL_D, f"TH{i + 1}")
    fids = ((W / 2 - 10, FID_EDGE), (W / 2 + 10, H - FID_EDGE), (FID_EDGE, H / 2 + 8))
    for i, (x, y) in enumerate(fids):
        fiducial(panel, x, y, f"FID{i + 1}", back=False)
        fiducial(panel, x, y, f"FID{i + 4}", back=True)
    panel.BuildConnectivity()
    pcbnew.ZONE_FILLER(panel).Fill(panel.Zones())
    panel.BuildConnectivity()
    panel.Save(out_path)
    print(f"panel {W:.1f} x {H:.1f} mm, boards {NX * NY}, tabs {len(bites) // N_BITES}, nets {len(nets)}")

if __name__ == "__main__":
    build(sys.argv[1], sys.argv[2])
