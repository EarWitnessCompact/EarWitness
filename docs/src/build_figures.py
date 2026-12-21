"""Insert the drawn figures into docs/index.html (rerunnable).
  python3 -I build_figures.py
1. Exploded-view callouts: numbered badges and leader lines over the last frame of the
   opening sequence, from the anchor points case.py projects from the 3D scene
   (media/explode_labels.json, written by `case.py explode`).
2. Section across the B1 body, drawn to scale from the stack in case.py
   (outline 59.0 x 7.0 mm, walls 1.8 mm, board bay 33.6, divider 0.8, cell bay 21.0)."""
import json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
DOCS = os.path.dirname(HERE)
RIGHT = ("cell", "pad")              # these parts sit right of the stack: badge on the right

def explode_svg():
    d = json.load(open(os.path.join(DOCS, "media", "explode_labels.json")))
    w, h = d["w"], d["h"]
    R, M, E = 20.0, 64.0, 6.0
    out = [f'<svg class="callouts" viewBox="0 0 {w} {h}" aria-hidden="true">']
    for l in d["labels"]:
        right = l["key"] in RIGHT
        ax = l["xr"] + E if right else l["x"] - E
        ay = l["y"]
        bx = w - M if right else M
        x0 = bx - R if right else bx + R
        out.append(f'<g class="callout"><line x1="{x0}" y1="{ay}" x2="{ax}" y2="{ay}"/>'
                   f'<circle class="dot" cx="{ax}" cy="{ay}" r="4.5"/>'
                   f'<circle cx="{bx}" cy="{ay}" r="{R}"/><text x="{bx}" y="{ay + 1}">{l["n"]}</text></g>')
    out.append("</svg>")
    return "\n      ".join(out)

def stack_svg():
    s = 14.0                         # px per mm, both axes (to scale)
    W_MM, T = 59.0, 7.0
    ox, oy = 240.0, 20.0             # room on the left for the labels
    X = lambda x: ox + x * s          # x from the left outer face, mm
    Y = lambda z: oy + (3.85 - z) * s # z as in case.py: front face 3.85, back face -3.15
    case, parts, board, cell = "#cdc8bf", "#a9acb0", "#2f6b4f", "#b9bec6"
    g = [f'<svg viewBox="0 0 {ox + W_MM * s + 30:.0f} {oy + T * s + 128:.0f}" role="img" '
         f'aria-label="Section across Earwitness compact, drawn to scale: 59.0 by 7.0 mm, board on the left, battery on the right">']
    def rect(x0, x1, z0, z1, fill, rx=0):
        g.append(f'<rect x="{X(x0):.1f}" y="{Y(z1):.1f}" width="{(x1 - x0) * s:.1f}" height="{(z1 - z0) * s:.1f}" rx="{rx}" fill="{fill}"/>')
    # shell: outer walls, front and back walls of the board bay, divider, cell bay walls
    rect(0, 1.8, -3.15, 3.85, case); rect(57.2, 59.0, -3.15, 3.85, case)
    rect(1.8, 35.4, 2.65, 3.85, case); rect(1.8, 35.4, -3.15, -1.75, case)
    rect(35.4, 36.2, -3.15, 3.85, case)
    rect(36.2, 57.2, 2.85, 3.85, case); rect(36.2, 57.2, -3.15, -2.15, case)
    # board (bay 1.8..35.4, board 2.1..35.1), module, back parts (J3 is the tallest)
    rect(2.1, 35.1, 0.0, 0.8, board)
    rect(13.9, 23.2, 0.8, 2.65, parts)
    rect(27.9, 33.1, -1.65, 0.0, parts)
    # cell, 20.5 x 4.3 max, in a 21.0 x 5.0 bay
    rect(36.45, 56.95, -2.15, 2.15, cell, 5)
    # labels on the left, each with a leader to its layer in the board bay
    layers = [("Front wall", 3.85, 2.65), ("Module and front parts", 2.65, 0.8), ("Board", 0.8, 0.0),
              ("Back parts and gap", 0.0, -1.75), ("Back wall", -1.75, -3.15)]
    for i, (name, z1, z0) in enumerate(layers):
        ly = oy + 6 + i * 21.0
        zy = Y((z0 + z1) / 2)
        g.append(f'<polyline points="{ox - 8:.1f},{ly:.1f} {ox - 2:.1f},{zy:.1f} {X(1.0):.1f},{zy:.1f}" fill="none" stroke="#8a8c91" stroke-width="1"/>')
        g.append(f'<text x="{ox - 12:.1f}" y="{ly + 4.5:.1f}" text-anchor="end">{z1 - z0:.2f} mm <tspan class="mut">{name}</tspan></text>')
    # dimensions below
    yb = Y(-3.15) + 26
    def dim(x0, x1, y, text):
        g.append(f'<line x1="{X(x0):.1f}" y1="{y:.1f}" x2="{X(x1):.1f}" y2="{y:.1f}" stroke="#8a8c91" stroke-width="1"/>')
        for x in (x0, x1):
            g.append(f'<line x1="{X(x):.1f}" y1="{y - 5:.1f}" x2="{X(x):.1f}" y2="{y + 5:.1f}" stroke="#8a8c91" stroke-width="1"/>')
        g.append(f'<text x="{(X(x0) + X(x1)) / 2:.1f}" y="{y + 18:.1f}" text-anchor="middle">{text}</text>')
    dim(1.8, 35.4, yb, "Board bay 33.6 mm")
    dim(36.2, 57.2, yb, "Battery bay 21.0 mm")
    dim(0, 59.0, yb + 40, "59.0 mm")
    g.append(f'<text x="{X(59.0) + 8:.1f}" y="{Y(0.35):.1f}" class="mut">7.0</text>')
    g.append(f'<text x="{X(46.7):.1f}" y="{Y(0) + 4.5:.1f}" text-anchor="middle" class="mut">LP402030, 4.3 max in 5.0</text>')
    g.append(f'<text x="{ox:.1f}" y="{yb + 84:.1f}" class="mut">Section across the body through the module. Scale 1 mm = {s:g} px. The 7.0 mm is a sum of part heights and clearances, not a measurement.</text>')
    g.append("</svg>")
    return "\n        ".join(g)

def insert(html, tag, content):
    pat = re.compile(rf"<!--{tag}-->.*?<!--/{tag}-->|<!--{tag}-->", re.S)
    assert pat.search(html), tag
    return pat.sub(lambda m: f"<!--{tag}-->\n      {content}\n      <!--/{tag}-->", html, count=1)

if __name__ == "__main__":
    p = os.path.join(DOCS, "index.html"); html = open(p).read()
    html = insert(html, "EXPLODE", explode_svg())
    html = insert(html, "STACK", stack_svg())
    open(p, "w").write(html)
    print("figures inserted")
