"""Insert the two drawn figures into docs/index.html (rerunnable).
  python3 -I build_figures.py
1. Exploded-view callouts: numbered badges and leader lines over the last frame of the
   opening sequence, from the anchor points that scene.py projects from the 3D scene
   (media/explode_labels.json, written by concepts.py explode).
2. Section through the module, drawn to scale from the thickness stack in
   demi/demi_circuit_20261220.md 4.4 and the case outline (37.2 mm, walls 1.8 mm)."""
import json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
DOCS = os.path.dirname(HERE)

def explode_svg():
    d = json.load(open(os.path.join(DOCS, "media", "explode_labels.json")))
    w, h = d["w"], d["h"]
    k = w / 1400                    # badge size scales with the frame
    R, M, E = round(26 * k, 1), round(110 * k, 1), round(8 * k, 1)
    out = [f'<svg class="callouts" viewBox="0 0 {w} {h}" aria-hidden="true">']
    for l in d["labels"]:
        ax, ay = l["x"], l["y"]
        right = l["key"] == "button"
        bx = round(w - M if right else M, 1)
        x_end = ax + E if right else ax - E
        out.append(f'<g class="callout"><line x1="{bx + (-R if right else R)}" y1="{ay}" x2="{x_end}" y2="{ay}"/>'
                   f'<circle class="dot" cx="{ax}" cy="{ay}" r="{round(5 * k + 1, 1)}"/>'
                   f'<circle cx="{bx}" cy="{ay}" r="{R}"/><text x="{bx}" y="{ay + 1}">{l["n"]}</text></g>')
    out.append("</svg>")
    return "\n      ".join(out)

def stack_svg():
    s = 20.0                        # px per mm, both axes (to scale)
    ox, oy = 10.0, 16.0
    case_w, wall = 37.2, 1.8
    layers = [  # (label, thickness mm, kind)
        ("Front wall", 1.2, "case"),
        ("Module and front parts", 1.85, "parts"),
        ("Board", 0.8, "board"),
        ("Back parts and gap (microSD socket 1.42)", 2.6, "gap"),
        ("Battery, EEMB LP402030 (4.3 max)", 4.0, "cell"),
        ("Back wall and tolerance", 1.5, "case"),
    ]
    total = sum(t for _, t, _ in layers)
    W = ox + case_w * s + 310; H = oy + total * s + 40
    x0 = ox; xin0 = ox + wall * s; xin1 = ox + (case_w - wall) * s; x1 = ox + case_w * s
    col = {"case": "#cdc8bf", "parts": "#a9acb0", "board": "#2f6b4f", "gap": "none", "cell": "#b9bec6"}
    g = [f'<svg viewBox="0 0 {W:.0f} {H:.0f}" role="img" aria-label="Cross-section of Demi Clip drawn to scale, {total:.2f} mm in total">']
    # side walls
    g.append(f'<rect x="{x0}" y="{oy}" width="{wall * s}" height="{total * s}" fill="#cdc8bf"/>')
    g.append(f'<rect x="{xin1}" y="{oy}" width="{wall * s}" height="{total * s}" fill="#cdc8bf"/>')
    z = 0.0
    # board coordinates inside the case: board x 0..33 sits at case x 2.1..35.1
    bx = lambda xb: ox + (xb + 2.1) * s
    for name, t, kind in layers:
        y = oy + z * s; hgt = t * s
        if kind == "case":
            g.append(f'<rect x="{x0}" y="{y:.1f}" width="{case_w * s}" height="{hgt:.1f}" fill="#cdc8bf"/>')
        elif kind == "parts":
            g.append(f'<rect x="{bx(11.75):.1f}" y="{y:.1f}" width="{9.5 * s:.1f}" height="{hgt:.1f}" fill="#a9acb0"/>')
        elif kind == "board":
            g.append(f'<rect x="{bx(0):.1f}" y="{y:.1f}" width="{33 * s:.1f}" height="{hgt:.1f}" fill="#2f6b4f"/>')
        elif kind == "cell":
            g.append(f'<rect x="{bx(1.0):.1f}" y="{y:.1f}" width="{31 * s:.1f}" height="{hgt:.1f}" rx="6" fill="#b9bec6"/>')
        # label with leader
        ly = y + hgt / 2
        g.append(f'<line x1="{x1 + 6:.1f}" y1="{ly:.1f}" x2="{x1 + 26:.1f}" y2="{ly:.1f}" stroke="#8a8c91" stroke-width="1"/>')
        g.append(f'<text x="{x1 + 32:.1f}" y="{ly + 4.5:.1f}">{t:g} mm <tspan class="mut">{name}</tspan></text>')
        z += t
    # total dimension on the left
    g.append(f'<text x="{ox:.1f}" y="{oy + total * s + 28:.1f}" class="mut">Total {total:.2f} mm, case {case_w} mm wide. Section through the module; scale 1 mm = {s:g} px.</text>')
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
