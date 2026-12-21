"""Scale drawings for the case concepts. 1 SVG unit = 1 mm in every drawing.
  python3 -I sheets.py <docs/media>
Writes compare.svg (front and side views of A-D next to the reSpeaker Clip's published
outline, one scale) and worn.svg (the four concepts on one body, one scale).

Case numbers are the ones concepts.py builds (37.2 mm square, R5.1, z -8.1..3.85).
reSpeaker Clip: 35 x 36 x 11.7 mm, published size; drawn as an outline only (its corner
radius and details are not known here, and it is not redrawn).
Body: AIST human dimension database 1991-92, young adult male means
  (https://www.airc.aist.go.jp/dhrt/91-92/data/list.html): biacromial breadth 397.5,
  head height 238.7, head breadth 161.9, neck root breadth 144.2 mm.
  Shirt pocket 115 x 135 mm is an assumption, not a measurement.
"""
import sys, os

OUT = sys.argv[1]
H, CR, ZF, ZB = 18.6, 5.1, 3.85, -8.1
FONT = 'font-family="-apple-system, BlinkMacSystemFont, Segoe UI, Helvetica, sans-serif"'
INK, MUTE, LINE = "#1d1d1f", "#6e6e73", "#8a8c91"
COL = {"A": ("#8c918d", "#2e3032"), "B": ("#c9c3b0", "#6f735a"),
       "C": ("#263142", "#263142"), "D": ("#b9b3a7", "#3b3d40")}

def rr(x, y, w, h, r, fill="none", stroke=INK, sw=0.35, dash=None, op=1):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return (f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" rx="{r}" fill="{fill}" '
            f'stroke="{stroke}" stroke-width="{sw}"{d} opacity="{op}"/>')

def txt(x, y, s, size=3.2, anchor="middle", fill=INK, weight=400):
    return f'<text x="{x:.2f}" y="{y:.2f}" font-size="{size}" text-anchor="{anchor}" fill="{fill}" font-weight="{weight}">{s}</text>'

def dim_h(x0, x1, y, label):
    return (f'<path d="M{x0:.2f},{y - 1.2:.2f}V{y + 1.2:.2f}M{x1:.2f},{y - 1.2:.2f}V{y + 1.2:.2f}M{x0:.2f},{y:.2f}H{x1:.2f}" '
            f'stroke="{LINE}" stroke-width="0.25" fill="none"/>' + txt((x0 + x1) / 2, y + 4.2, label, 2.8, fill=MUTE))

def dim_v(x, y0, y1, label):
    return (f'<path d="M{x - 1.2:.2f},{y0:.2f}H{x + 1.2:.2f}M{x - 1.2:.2f},{y1:.2f}H{x + 1.2:.2f}M{x:.2f},{y0:.2f}V{y1:.2f}" '
            f'stroke="{LINE}" stroke-width="0.25" fill="none"/>'
            f'<text x="{x + 2.2:.2f}" y="{(y0 + y1) / 2 + 1:.2f}" font-size="2.8" fill="{MUTE}">{label}</text>')

# ----------------------------------------------------------------- one concept, front + side
def front(k, cx, cy):
    """front view centred at (cx, cy); SVG y down, so local +y (up) is -y here."""
    f, b = COL.get(k, ("none", INK))
    g = []
    if k == "R":
        g.append(rr(cx - 17.5, cy - 18, 35, 36, 4, dash="1.2 0.8"))
        return "".join(g)
    if k in ("B", "D"):
        g.append(rr(cx - 5, cy - H - 5, 10, 8, 0.8, fill=b, stroke="none"))
        g.append(f'<circle cx="{cx}" cy="{cy - H - 2.2}" r="1.7" fill="#fff"/>')
    if k == "D":
        g.append(rr(cx - 29, cy + H - 8, 58, 90, 4, fill="#cfdbe0", stroke=LINE, op=0.85))
        g.append(rr(cx - 24, cy + H - 8 + 4 + 8, 48, 72, 2, fill="#f4f2ee", stroke=LINE, sw=0.2))
    g.append(rr(cx - H, cy - H, 2 * H, 2 * H, CR, fill=b, stroke="none"))
    g.append(rr(cx - H * 0.94, cy - H * 0.94, 2 * H * 0.94, 2 * H * 0.94, CR * 0.94, fill=f, stroke="none"))
    up = k != "A"
    sgn = 1 if up else -1                                     # board y -> screen
    for bx in (4.2, 28.8):
        x = (bx - 16.5) * (1 if up else -1); y = (5.0 - 16.5) * (1 if up else -1)
        g.append(f'<circle cx="{cx + x:.2f}" cy="{cy + y:.2f}" r="0.8" fill="#111"/>')
    x = (4.4 - 16.5) * (1 if up else -1); y = (26.75 - 16.5) * (1 if up else -1)
    g.append(f'<circle cx="{cx + x:.2f}" cy="{cy + y:.2f}" r="0.75" fill="#e9efe9" stroke="#111" stroke-width="0.2"/>')
    bxs = (33 - 16.5) * (1 if up else -1); bys = (12 - 16.5) * (1 if up else -1)
    g.append(rr(cx + bxs + (0 if up else -0.5), cy + bys - 4.5, 0.5, 9, 0.2, fill=b, stroke="none"))
    if k == "C":
        cid = f"band{int(cx)}_{int(cy)}"
        g.append(f'<clipPath id="{cid}">{rr(cx - H * 0.94, cy - H * 0.94, 2 * H * 0.94, 2 * H * 0.94, CR * 0.94)}</clipPath>')
        g.append(f'<rect x="{cx - H:.2f}" y="{cy - H:.2f}" width="{2 * H:.2f}" height="11" fill="#e2d9c6" clip-path="url(#{cid})"/>')
        g.append(rr(cx - 6, cy - H, 12, 28.2, 1.2, fill="#e2d9c6", stroke="#b8ae98", sw=0.3))
        for bx in (4.2, 28.8):
            g.append(f'<circle cx="{cx + bx - 16.5:.2f}" cy="{cy - 11.5:.2f}" r="0.8" fill="#111"/>')
    if k == "A":
        g.append(rr(cx - 6, cy - H, 12, 28.2, 1.2, dash="1 0.7", stroke=MUTE, sw=0.3))
    return "".join(g)

def side(k, cx, cy):
    """side view: z runs left (body side) to right (outward); centre of the body at cx."""
    f, b = COL.get(k, ("none", INK))
    g = []
    if k == "R":
        g.append(rr(cx - 11.7 / 2, cy - 18, 11.7, 36, 2, dash="1.2 0.8"))
        return "".join(g)
    zc = (ZF + ZB) / 2
    X = lambda z: cx + (z - zc)
    if k in ("B", "D"):
        g.append(rr(X(ZB), cy - H - 5, 4, 8, 0.8, fill=b, stroke="none"))
    if k == "D":
        g.append(rr(X(ZB), cy + H - 8, 2.6, 90, 0.6, fill="#cfdbe0", stroke=LINE, sw=0.2))
    g.append(rr(X(ZB), cy - H, 8.1, 2 * H, 1.0, fill=b, stroke="none"))
    t = 0.06 * H
    g.append(f'<path d="M{X(0):.2f},{cy - H:.2f}L{X(ZF):.2f},{cy - H + t:.2f}L{X(ZF):.2f},{cy + H - t:.2f}L{X(0):.2f},{cy + H:.2f}Z" fill="{f}"/>')
    if k == "A":
        g.append(rr(X(ZB - 1.8), cy - H, 1.85, 6.5, 0.3, fill=b, stroke="none"))
        g.append(rr(X(ZB - 3.2), cy - H, 1.4, 28.2, 0.5, fill=b, stroke="none"))
    if k == "C":
        g.append(rr(X(ZF), cy - H, 1.85, 6.5, 0.3, fill="#e2d9c6", stroke="none"))
        g.append(rr(X(ZF + 1.8), cy - H, 1.4, 28.2, 0.5, fill="#e2d9c6", stroke="none"))
    return "".join(g)

ITEMS = [("A", "A · Clip", "37.2 × 37.2 × 11.95", "+ 3.2 clip behind"),
         ("B", "B · Tag", "37.2 × 42.2 × 11.95", "lug on top"),
         ("C", "C · Pocket", "37.2 × 37.2 × 11.95", "+ 3.2 clip in front"),
         ("D", "D · Badge", "58 × 124.2 × 11.95", "card sleeve")]

REF = '<g fill="none" stroke="#c2410c" stroke-width="0.35" stroke-dasharray="1.1 0.7">{}</g>'

def compare():
    """One row: for each concept the front view, then its side view. The reSpeaker Clip's
    published outline (35 x 36 x 11.7 mm) is laid over each body as a dashed reference."""
    g = []; x = 8
    cy = 38 + H + 6                                   # centre line of the bodies
    for k, name, size, note in ITEMS:
        fw = 58 if k == "D" else 38
        fcx = x + fw / 2; scx = x + fw + 14
        g.append(txt(x, 16, name, 4.2, "start", weight=650))
        g.append(txt(x, 21.5, size + " mm", 3.0, "start", fill=MUTE))
        g.append(txt(x, 26, note, 2.6, "start", fill=MUTE))
        g.append(front(k, fcx, cy))
        g.append(side(k, scx, cy))
        # reference: same top edge, centred
        g.append(REF.format(f'<rect x="{fcx - 17.5:.2f}" y="{cy - H:.2f}" width="35" height="36" rx="4"/>'
                            f'<rect x="{scx - 11.7 / 2 + 0.125:.2f}" y="{cy - H:.2f}" width="11.7" height="36" rx="2"/>'))
        wd = 58 if k == "D" else 37.2
        yb = cy + (124.2 - H - 5 if k == "D" else H) + 5
        g.append(dim_h(fcx - wd / 2, fcx + wd / 2, yb, f"{wd:g}"))
        g.append(dim_h(scx - 11.95 / 2, scx + 11.95 / 2, cy + H + 5, "11.95"))
        x += fw + 34
    W = x
    Ht = cy + 124.2 - H + 6
    g.append(f'<path d="M8,{Ht - 6}h20" stroke="{INK}" stroke-width="0.5"/>' + txt(18, Ht - 8.5, "20 mm", 2.8))
    g.append(REF.format(f'<path d="M8,6.5h8"/>') + txt(18, 7.6, "reSpeaker Clip, published size 35 × 36 × 11.7 mm (outline only)", 2.8, "start", fill="#c2410c"))
    g.append(f'<rect x="{W * 0.55:.1f}" y="4.6" width="6" height="4" rx="0.8" fill="#8c918d"/>' + txt(W * 0.55 + 8, 7.6, "Earwitness compact concept, front view then side view", 2.8, "start", fill=MUTE))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W:.0f} {Ht:.0f}" {FONT} role="img" '
            f'aria-label="Front and side views of four case concepts, each overlaid with the reSpeaker Clip outline, all at one scale">'
            + "".join(g) + "</svg>")

# ----------------------------------------------------------------- worn sheet
def smooth(pts):
    d = f"M{pts[0][0]:.1f},{pts[0][1]:.1f}"
    for i in range(len(pts) - 1):
        p0 = pts[i - 1] if i else pts[i]; p1, p2 = pts[i], pts[i + 1]; p3 = pts[i + 2] if i + 2 < len(pts) else p2
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d += f" C{c1[0]:.1f},{c1[1]:.1f} {c2[0]:.1f},{c2[1]:.1f} {p2[0]:.1f},{p2[1]:.1f}"
    return d

def body(ox):
    r = 144.2 / 2
    R = [(r + 4, -36), (112, -24), (160, -12), (397.5 / 2 + 6, -2), (228, 22), (241, 70), (242, 130), (238, 330)]
    L = [(-x, y) for x, y in reversed(R)]
    pts = [(x + ox, y) for x, y in L + R]
    shirt = smooth(pts) + f" L{238 + ox},340 L{-238 + ox},340 Z"
    neck = smooth([(-r + 2 + ox, -30), (-56 + ox, -80), (-54 + ox, -117), (54 + ox, -117), (56 + ox, -80), (r - 2 + ox, -30)]) + " Z"
    g = [f'<path d="{neck}" fill="#ddd7cc"/>',
         f'<ellipse cx="{ox}" cy="{-135 - 238.7 / 2:.2f}" rx="{161.9 / 2:.2f}" ry="{238.7 / 2:.2f}" fill="#ddd7cc"/>',
         f'<path d="{shirt}" fill="#e9e6df" stroke="#c9c4b8" stroke-width="1"/>',
         f'<path d="M{ox - r - 4},-36 C{ox - 40},-4 {ox + 40},-4 {ox + r + 4},-36" fill="none" stroke="#c9c4b8" stroke-width="2"/>',
         f'<path d="M{ox},-14 V340" stroke="#d3cec3" stroke-width="1.2"/>']
    # pocket on the wearer's left chest (viewer's right): 115 x 135, assumed
    g.append(rr(ox + 50, 95, 115, 135, 3, fill="none", stroke="#c9c4b8", sw=1.2))
    return "".join(g)

def device(k, cx, cy, hidden_below=None):
    """front view of concept k at true size; hidden_below: y of the pocket rim (C)."""
    s = front(k, cx, cy)
    if hidden_below is None:
        return f'<g filter="url(#sh)">{s}</g>'
    clip_id = f"clip{k}"
    return (f'<clipPath id="{clip_id}"><rect x="{cx - 40}" y="{cy - 40}" width="80" height="{hidden_below - cy + 40}"/></clipPath>'
            f'<g clip-path="url(#{clip_id})">{s}</g>'
            f'{rr(cx - H, cy - H, 2 * H, 2 * H, CR, dash="2 1.5", stroke="#9a958a", sw=0.6)}'
            f'{rr(cx - 6, cy - H, 12, 28.2, 1.2, fill="#e2d9c6", stroke="#b8ae98", sw=0.3)}')

def worn():
    PW = 520; g = []
    panels = [("A", "A · Clip", "on the pocket rim or a placket edge; 11.95 mm proud of the shirt"),
              ("B", "B · Tag", "on a cord at the sternum; 11.95 mm, can turn round"),
              ("C", "C · Pocket", "in a chest pocket; only the top 11 mm and the clip show"),
              ("D", "D · Badge", "on a lanyard with an ID card")]
    for i, (k, name, note) in enumerate(panels):
        ox = PW * i + PW / 2
        g.append(body(ox))
        if k == "A":
            g.append(device("A", ox + 107.5, 95 + H))
        if k == "B":
            g.append(f'<path d="M{ox - 52},-40 Q{ox - 30},90 {ox},{170 - H - 2.2} Q{ox + 30},90 {ox + 52},-40" fill="none" stroke="#6f735a" stroke-width="1.6"/>')
            g.append(device("B", ox, 170))
        if k == "C":
            g.append(device("C", ox + 107.5, 95 - 11 + H, hidden_below=95))
        if k == "D":
            g.append(f'<path d="M{ox - 52},-40 Q{ox - 30},80 {ox},{150 - H - 2.2} Q{ox + 30},80 {ox + 52},-40" fill="none" stroke="#3b3d40" stroke-width="1.6"/>')
            g.append(device("D", ox, 150))
        g.append(txt(ox, 372, name, 20, weight=650))
        g.append(txt(ox, 398, note, 12, fill=MUTE))
    W = PW * 4
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 -410 {W} 830" {FONT} role="img" '
            f'aria-label="The four case concepts worn on one body, drawn to scale">'
            f'<defs><filter id="sh" x="-20%" y="-20%" width="140%" height="140%"><feDropShadow dx="0.8" dy="1.6" stdDeviation="1.2" flood-opacity="0.35"/></filter></defs>'
            + "".join(g) + "</svg>")

open(os.path.join(OUT, "compare.svg"), "w").write(compare())
open(os.path.join(OUT, "worn.svg"), "w").write(worn())
print("sheets written: 1 unit = 1 mm; device 37.2 / shoulders 397.5 =", round(37.2 / 397.5, 4))
