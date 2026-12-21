"""Earwitness compact case concepts A-D: printable parts, STL export and quick renders.
Blender 4.4, Workbench engine (no ray tracing; a frame takes about a second).

  Blender -b --factory-startup -P concepts.py -- renders <outdir>
  Blender -b --factory-startup -P concepts.py -- stl     <outdir>
  Blender -b --factory-startup -P concepts.py -- explode <board.glb> <outdir> <frames> [concept]

The pictures and the STL files are made from the same meshes.

Frame: 1 unit = 1 mm. Origin at the case centre, +y up when worn, +z away from the body.
Board data (earwitness/hw/pcb/earwitness.kicad_pcb, KiCad coordinates, y down, antenna strip y 0..3.75):
  mic ports (holes in the board)  (4.2, 5.0), (28.8, 5.0)
  status LEDs D3 / D4             (4.4, 26.05) / (4.4, 27.45)
  side switch SW1 (EVQPUC02K)     right edge, y 8.1..16.0, actuator to x 33.22
  microSD J1 (Molex 104031)       card enters at the y 33 edge, x 9.7..23.4, z -1.42..0
  USB-C J2 (Amphenol 12401948E412A, mid-mount in a notch at the left edge, x 2.39)
                                  centre y 18.3, mouth face at x -2.1 (flush with the case side),
                                  shell z -0.43..3.03 (2.23 above / 1.23 below a 0.8 mm board)
  battery plug J3 (Molex 78171-0002) back face, x 25.4..30.6, y 26.6..32.5
  NTC RT1 + 4.5 mm gap pad        (16.2, 12.8)
  cell EEMB LP402030, max 31 x 20.5 x 4.3 window x 1.0..32.0, y 5.5..26.5 (fix_20261221)
Stack (earwitness_circuit_20261220.md 4.4): front wall 1.2, front parts 1.85, board 0.8,
  back gap 1.6, cell 5.0, back wall 1.5  -> 11.95 mm. Board bottom face is z = 0.
  2026-12-21: the cell is 4.3 max (LP402030), so 0.88 mm is left under the microSD socket.
"""
import bpy, bmesh, math, sys, json, os
from mathutils import Vector, Matrix
from bpy_extras.object_utils import world_to_camera_view

argv = sys.argv[sys.argv.index("--") + 1:]
MODE = argv[0]

CASE, CR = 37.2, 5.1
CAV, CAV_R = 33.6, 3.3              # board 33 x 33, corner R3.0 (gen_pcb.py), + 0.3 each side
ZF, ZB = 3.85, -8.1                 # outer front / back faces
Z_ROOF = 2.65                       # inside of the front wall (module top)
Z_FLOOR = -6.6                      # inside of the back wall
LIP = 1.2                           # front cover lip depth into the back shell
USB_Y = 18.3                        # USB-C J2 centre line, board y (gen_pcb.py USB_YC)
H = CASE / 2

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

# --------------------------------------------------------------------------- helpers
def mat(name, hexrgb, alpha=1.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    c = [int(hexrgb[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    m.diffuse_color = (*c, alpha); m.roughness = 0.5
    return m

def rrect(w, h, r, seg=10):
    pts = []
    for cx, cy, a0 in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90),
                       (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)):
        for i in range(seg + 1):
            a = math.radians(a0 + 90 * i / seg)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts

def prism(name, pts, z0, z1, m=None, at=(0, 0), top_scale=1.0, bevel=0.0):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    lo = [bm.verts.new((at[0] + x, at[1] + y, z0)) for x, y in pts]
    hi = [bm.verts.new((at[0] + x * top_scale, at[1] + y * top_scale, z1)) for x, y in pts]
    bm.faces.new(lo[::-1]); bm.faces.new(hi)
    for i in range(len(pts)):
        j = (i + 1) % len(pts); bm.faces.new((lo[i], lo[j], hi[j], hi[i]))
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    if m: o.data.materials.append(m)
    if bevel:
        b = o.modifiers.new("b", "BEVEL"); b.width = bevel; b.segments = 3
        b.limit_method = "ANGLE"; b.angle_limit = math.radians(35)
        apply(o)
    return o

def box(name, x0, x1, y0, y1, z0, z1, m=None, bevel=0.0):
    x0, x1 = sorted((x0, x1)); y0, y1 = sorted((y0, y1))
    return prism(name, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z0, z1, m, bevel=bevel)

def cyl(name, x, y, z0, z1, r, m=None, seg=32):
    pts = [(r * math.cos(2 * math.pi * i / seg), r * math.sin(2 * math.pi * i / seg)) for i in range(seg)]
    return prism(name, pts, z0, z1, m, at=(x, y))

def apply(o):
    bpy.context.view_layer.objects.active = o
    for n in [md.name for md in o.modifiers]:
        bpy.ops.object.modifier_apply(modifier=n)

def boolean(t, tool, op="DIFFERENCE"):
    md = t.modifiers.new("x", "BOOLEAN"); md.operation = op; md.object = tool; md.solver = "EXACT"
    apply(t); bpy.data.objects.remove(tool)

def sub(t, *tools):
    for x in tools: boolean(t, x)

def add(t, *tools):
    for x in tools: boolean(t, x, "UNION")

def clear():
    for o in list(sc.objects): bpy.data.objects.remove(o)
    for me in list(bpy.data.meshes): bpy.data.meshes.remove(me)

def board_xy(antenna_up):
    """board (bx, by) in KiCad mm -> local (x, y)"""
    if antenna_up: return lambda bx, by: (bx - 16.5, 16.5 - by)
    return lambda bx, by: (16.5 - bx, by - 16.5)

# --------------------------------------------------------------------------- concepts
CONCEPTS = {
 "A": dict(name="Clip", antenna_up=False,   # clip root at the top = the board's microSD edge
           colors=dict(front="#8c918d", back="#2e3032", accent="#17181a", clip="#2e3032")),
 "B": dict(name="Tag", antenna_up=True,
           colors=dict(front="#c9c3b0", back="#6f735a", accent="#3d3f31", clip="#6f735a")),
 "C": dict(name="Pocket", antenna_up=True,
           colors=dict(front="#263142", back="#263142", accent="#121821", clip="#263142", band="#e2d9c6")),
 "D": dict(name="Badge", antenna_up=True,
           colors=dict(front="#b9b3a7", back="#3b3d40", accent="#1b1c1e", clip="#3b3d40", sleeve="#cfdbe0")),
}

def parts(k):
    """Build the printable parts of concept k. Returns {part name: object}."""
    p = CONCEPTS[k]; col = {n: mat(f"{k}_{n}", v, 0.45 if n == "sleeve" else 1.0) for n, v in p["colors"].items()}
    B = board_xy(p["antenna_up"])
    out = {}

    # ---- front cover: z 0..3.85, a slight taper (top 92 %) so the side reads thinner
    fc = prism("front_cover", rrect(CASE, CASE, CR), 0.0, ZF, col["front"], top_scale=0.94, bevel=0.7)
    lip = prism("lip", rrect(CASE - 2.3, CASE - 2.3, CR - 1.15), -LIP, 0.01)
    sub(lip, prism("lip_in", rrect(CAV, CAV, CAV_R), -LIP - 1, 1))
    add(fc, lip)
    sub(fc, prism("cav_f", rrect(CAV, CAV, CAV_R), -LIP - 1, Z_ROOF))
    # clamps on the board's front edges, where side F has no parts (checked in the board file):
    # left edge y 5..30 (D3/D4 start at x 3.33), right edge y 17..26 (C6 ends at x 29.94)
    # (left edge split round the USB-C notch, y 11.6..25.0)
    for (bx0, by0, bx1, by1) in ((-0.3, 5.0, 1.2, 11.0), (-0.3, 25.6, 1.2, 30.0), (31.6, 17.0, 33.3, 26.0)):
        (xa, ya), (xb, yb) = B(bx0, by0), B(bx1, by1)
        add(fc, box("clamp", xa, xb, ya, yb, 0.8, Z_ROOF + 0.1))
    # 0.15 mm relief over the module (MDBT53-1M top is 2.65 = the roof, i.e. zero clearance)
    (xa, ya), (xb, yb) = B(11.4, -0.5), B(21.6, 14.8)
    sub(fc, box("u1_relief", xa, xb, ya, yb, Z_ROOF - 0.5, Z_ROOF + 0.15))
    # mic ports 0.8 mm, with a 1.6 mm counterbore outside
    for bx in (4.2, 28.8):
        x, y = B(bx, 5.0)
        sub(fc, cyl("mic", x, y, Z_ROOF - 1, ZF + 1, 0.4), cyl("mic_cb", x, y, ZF - 0.3, ZF + 1, 0.8))
    # LED: a 1.5 mm window (fill with clear resin or leave open)
    x, y = B(4.4, 26.75); sub(fc, cyl("led", x, y, Z_ROOF - 1, ZF + 1, 0.75))
    # button: a flexure tab in the side wall over SW1, hinged at one end, with a nub inside
    x, y = B(33.0, 12.0); sx = 1 if x > 0 else -1
    xin, xout = sx * (CAV / 2 - 0.05), sx * (H + 1)
    y0, y1 = y - 4.5, y + 4.5
    sub(fc, box("slot_top", xin, xout, y0, y1, 2.35, 2.85),            # free edge along the top
        box("slot_end", xin, xout, y1, y1 + 0.5, -LIP - 1, 2.85),     # free end
        box("slot_lip", xin - sx * 1.2, xout, y0, y1 + 0.5, -LIP - 1, 0.0))   # no lip under the tab
    add(fc, box("nub", sx * (CAV / 2 - 0.25), sx * (CAV / 2 + 0.1), y + 1.5, y + 3.5, 0.6, 2.1),
        box("ridge", sx * (H - 0.2), sx * (H + 0.35), y + 0.5, y + 4.0, 0.6, 2.1, bevel=0.15))
    # mic port bosses: a tube from the roof down to 0.3 mm above the board; a 0.5 mm foam ring
    # (OD 2.2 / ID 0.9, compressed to 0.3) seals it to the board around the port (A-01)
    for bx in (4.2, 28.8):
        x, y = B(bx, 5.0)
        bos = cyl("boss", x, y, 0.8 + 0.3, Z_ROOF + 0.05, 1.1); sub(bos, cyl("boss_in", x, y, 0, ZF, 0.45))
        add(fc, bos)
    # USB-C J2: the clamp and lip stop short of it, the roof is pocketed over its shell
    # (top z 3.03, +0.15 tolerance -> pocket to 3.23, front wall 0.62 there), and a land keeps the side
    # vertical round the opening so the mouth is flush with the outside
    (xa, ya), (xb, yb) = B(-2.1, USB_Y - 7.0), B(0.0, USB_Y + 7.0)
    sx = 1 if xa > 0 else -1
    add(fc, box("usb_land", sx * (CAV / 2), sx * H, ya, yb, 0.0, ZF - 0.45))
    (xa, ya), (xb, yb) = B(-2.2, USB_Y - 5.1), B(9.2, USB_Y + 5.1)
    sub(fc, box("usb_roof", xa, xb, ya, yb, -LIP - 1, 3.23))
    out["front_cover"] = fc

    # ---- back shell: z -8.1..0
    bs = prism("back_shell", rrect(CASE, CASE, CR), ZB, 0.0, col["back"], bevel=0.7)
    sub(bs, prism("cav_b", rrect(CAV, CAV, CAV_R), Z_FLOOR, 1),
        prism("counterbore", rrect(CASE - 2.1, CASE - 2.1, CR - 1.05), -LIP - 0.05, 1))
    # rails the board rests on, where side B has no parts: the antenna edge (keep-out on
    # every layer, so no parts; plastic is fine), and the left and right edges (nearest parts
    # MK1 at x 2.65, MK2 ends at x 30.45). Above the cell (z -1.6..0).
    for (bx0, by0, bx1, by1) in ((3.5, -0.3, 29.5, 1.5), (-0.3, 4.0, 1.5, 11.0), (-0.3, 25.6, 1.5, 30.0),
                                 (31.5, 4.0, 33.3, 30.0)):
        (xa, ya), (xb, yb) = B(bx0, by0), B(bx1, by1)
        add(bs, box("rail", xa, xb, ya, yb, -1.6, -0.05))
    # microSD slot through the wall at the seam
    xa, ya = B(9.4, 33.0); xb, _ = B(23.7, 33.0); sy = 1 if ya > 0 else -1
    slot = lambda n: box(n, xa, xb, sy * (CAV / 2 - 0.5), sy * (H + 1), -1.9, 0.5)
    sub(bs, slot("sd_b")); sub(fc, slot("sd_f"))
    # USB-C opening through the side wall at the seam: shell 9.58 x 3.46 (each +-0.15,
    # Amphenol drawing 12401948 rev B) + 0.2 all round = 10.2 x 3.86
    (xa, ya), (xb, yb) = B(-4.0, USB_Y - 5.1), B(2.5, USB_Y + 5.1)
    for part_, nm in ((bs, "usb_b"), (fc, "usb_f")):
        sub(part_, box(nm, xa, xb, ya, yb, -0.63, 3.23))
    # cell stop ribs: 21.0 mm apart (LP402030 width 20.5 max + 0.5); the cell sits at y 5.5..26.5
    for by in (5.1, 26.9):
        x0, y0 = B(3.0, by); x1, y1 = B(30.0, by)
        add(bs, box("rib", x0, x1, y0 - 0.4, y1 + 0.4, Z_FLOOR - 0.1, Z_FLOOR + 1.5))
    out["back_shell"] = bs

    # ---- attachments
    if k == "A":
        # Back clip, root at the top (the board's microSD edge, away from the antenna, so a
        # steel leaf is possible later). 12 mm wide, 1.8 mm gap for the fabric, PETG leaf 1.4 mm.
        clip = box("clip", -6, 6, H - 6.5, H, ZB - 1.8, ZB + 0.01, col["clip"], bevel=0.3)
        add(clip, box("leaf", -6, 6, -H + 9.0, H, ZB - 3.2, ZB - 1.8, bevel=0.3),
            cyl("tip", 0, -H + 10.5, ZB - 1.85, ZB - 1.0, 1.2))
        out["clip"] = clip
    if k == "C":
        # Front clip, like a pen's: the leaf goes over the outside of the pocket. Root at the
        # antenna edge, so it stays plastic. Leaf runs between the two mic ports (x +-12.3).
        clip = box("clip", -6, 6, H - 6.5, H, ZF - 0.01, ZF + 1.8, col["band"], bevel=0.3)
        add(clip, box("leaf", -6, 6, -H + 9.0, H, ZF + 1.8, ZF + 3.2, bevel=0.3),
            cyl("tip", 0, -H + 10.5, ZF + 1.0, ZF + 1.85, 1.2))
        out["clip"] = clip
    if k in ("B", "D"):
        lug = box("lug", -5, 5, H - 3.0, H + 5.0, ZB, ZB + 4.0, bevel=0.8)
        sub(lug, cyl("hole", 0, H + 2.2, ZB - 1, ZB + 5, 1.7))
        add(bs, lug)
    if k == "C":
        # only the top 11 mm shows above the pocket; it carries the mics and the LED.
        band = prism("band", rrect(CASE * 0.94, CASE * 0.94, CR * 0.94), ZF - 0.4, ZF, col["band"])
        sub(band, box("band_cut", -30, 30, -30, H - 11.0, ZF - 1, ZF + 1))
        for bx in (4.2, 28.8):
            x, y = B(bx, 5.0); sub(band, cyl("mic_b", x, y, ZF - 1, ZF + 1, 0.8))
        sub(fc, prism("band_recess", rrect(CASE * 0.94 + 0.2, CASE * 0.94 + 0.2, CR * 0.94), ZF - 0.4, ZF + 1))
        x, y = B(4.4, 26.75)
        out["band"] = band
    if k == "D":
        # sleeve for an ID-1 card (85.6 x 54 mm), hangs under the device
        w, h = 58.0, 90.0
        sl = prism("sleeve", rrect(w, h, 4.0), ZB, ZB + 2.6, col["sleeve"], at=(0, -H - h / 2 + 8.0), bevel=0.3)
        sub(sl, box("card_slot", -27.3, 27.3, -H - h + 9.0, -H + 6.0, ZB + 0.7, ZB + 1.9),
            box("window", -24, 24, -H - h + 12.0, -H - 4.0, ZB + 1.8, ZB + 3))
        out["sleeve"] = sl
    for o in out.values():
        for poly in o.data.polygons: poly.use_smooth = False
    return out

# --------------------------------------------------------------------------- board (for the exploded view)
def board(glb, antenna_up):
    before = set(sc.objects)
    bpy.ops.import_scene.gltf(filepath=glb)
    objs = [o for o in sc.objects if o not in before]
    root = bpy.data.objects.new("board", None); sc.collection.objects.link(root)
    for o in objs:
        if o.parent is None:
            o.parent = root
    root.scale = (1000, 1000, 1000)
    bpy.context.view_layer.update()
    g = [o for o in objs if o.type == "MESH"]
    grey = mat("shield", "#a7aaae"); dark = mat("dark", "#222326")
    extra = [box("U1", 11.75, 21.25, -14.4, 0.1, 0.8, 2.65, grey, 0.15),            # MDBT53-1M placeholder
             box("J1", 9.8, 23.2, -33.2, -20.2, -1.42, 0.0, grey, 0.1),             # microSD socket
             box("U7", 23.4, 27.4, -16.2, -12.2, -0.75, 0.0, dark, 0.05),           # flash
             box("J2", -2.1, 8.97, -23.165, -13.435, -0.43, 3.03, grey, 0.1),       # USB-C shell 9.58+0.15 wide
             box("J2r", 2.39, 8.97, -23.41, -13.19, 0.8, 2.2, grey, 0.02),          # rear body 10.22 wide
             box("J2w", 2.39, 8.97, -24.22, -12.38, 0.8, 1.3, grey, 0.02),          # side legs 11.84 wide
             box("J3", 25.4, 30.6, -32.4, -26.6, -1.65, 0.0, dark, 0.05)]           # battery plug
    for n, x in (("MK1", 4.2), ("MK2", 28.8)):
        extra.append(box(n, x - 1.75, x + 1.75, -7.4, -4.75, -0.98, 0.0, grey, 0.08))
    piv = bpy.data.objects.new("board_local", None); sc.collection.objects.link(piv)
    root.parent = piv
    for o in extra: o.parent = piv
    # GLB frame: x 0..33, y -33..0 (KiCad y negated). Map to the local frame.
    piv.matrix_world = (Matrix.Translation((-16.5, 16.5, 0)) if antenna_up else
                        Matrix.Rotation(math.pi, 4, "Z") @ Matrix.Translation((-16.5, 16.5, 0)))
    return piv

def cell_and_pad(antenna_up):
    B = board_xy(antenna_up)
    (xa, ya), (xb, yb) = B(1.0, 5.5), B(32.0, 26.5)   # LP402030 at its maximum size
    cell = prism("cell", rrect(31, 20.5, 1.0, 8), -6.6, -6.6 + 4.3, mat("cell", "#b8bdc4"),
                 at=((xa + xb) / 2, (ya + yb) / 2), bevel=0.5)
    x, y = B(16.2, 12.8)
    pad = box("pad", x - 2.25, x + 2.25, y - 2.25, y + 2.25, -6.6 + 4.3, -0.5, mat("pad", "#c46a5a"), 0.2)
    return cell, pad

# --------------------------------------------------------------------------- render
def bbox(objs):
    bpy.context.view_layer.update()
    lo = Vector((1e9,) * 3); hi = Vector((-1e9,) * 3)
    for o in objs:
        for ob in [o] + list(o.children_recursive):
            if ob.type != "MESH" or ob.hide_render: continue
            for v in ob.bound_box:
                w = ob.matrix_world @ Vector(v); lo = Vector(map(min, lo, w)); hi = Vector(map(max, hi, w))
    return lo, hi

def camera(loc, look, scale):
    cam = bpy.data.cameras.get("cam") or bpy.data.cameras.new("cam")
    o = sc.objects.get("cam") or bpy.data.objects.new("cam", cam)
    if o.name not in sc.collection.objects: sc.collection.objects.link(o)
    o.location = loc; o.rotation_euler = (Vector(look) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    cam.type = "ORTHO"; cam.ortho_scale = scale; cam.clip_start = 1; cam.clip_end = 5000; sc.camera = o
    return o

def shoot(path, w, h):
    sc.render.engine = "BLENDER_WORKBENCH"
    s = sc.display.shading
    s.light = "STUDIO"; s.color_type = "MATERIAL"; s.show_shadows = True; s.shadow_intensity = 0.3
    s.show_cavity = True; s.cavity_type = "BOTH"; s.cavity_ridge_factor = 0.6; s.cavity_valley_factor = 0.8
    sc.display.render_aa = "16"
    sc.render.film_transparent = True
    sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.view_settings.view_transform = "Standard"
    sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_mode = "RGBA"
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)

def project(p):
    bpy.context.view_layer.update()
    co = world_to_camera_view(sc, sc.camera, Vector(p))
    return (co.x * sc.render.resolution_x, (1 - co.y) * sc.render.resolution_y)

# 3/4 views; the same direction for every concept so they compare
FRONT_DIR = Vector((0.42, -0.55, 0.72)).normalized()
BACK_DIR = Vector((-0.42, 0.5, -0.76)).normalized()

if MODE == "renders":
    out = argv[1]; info = {}
    for k in "ABCD":
        clear(); objs = list(parts(k).values())
        lo, hi = bbox(objs); ctr = (lo + hi) / 2
        info[k] = dict(name=CONCEPTS[k]["name"], size=[round(v, 2) for v in (hi - lo)])
        print("CONCEPT", k, info[k])
        scale = 62 if k != "D" else 132
        for view, d in (("front", FRONT_DIR), ("back", BACK_DIR)):
            camera(tuple(ctr + d * 400), tuple(ctr), scale)
            shoot(f"{out}/concept_{k}_{view}.png", 900, 900)
    json.dump(info, open(f"{out}/concepts.json", "w"), indent=1)
    # hero: concept A from the side, so the clip shows
    clear(); objs = list(parts("A").values()); lo, hi = bbox(objs); ctr = (lo + hi) / 2
    hv = [float(v) for v in os.environ.get("HERO_DIR", "0.78,-0.5,-0.06").split(",")]
    camera(tuple(ctr + Vector(hv).normalized() * 400), tuple(ctr), 58)
    shoot(f"{out}/hero_A.png", 1600, 1100)

elif MODE == "stl":
    out = argv[1]; os.makedirs(out, exist_ok=True)
    for k in "ABCD":
        clear(); ps = parts(k)
        for n, o in ps.items():
            # print orientation: front cover and band face down, everything else back down,
            # the clip on its side so the leaf's layers run along its length
            if n in ("front_cover", "band"): o.matrix_world = Matrix.Rotation(math.pi, 4, "X") @ o.matrix_world
            if n == "clip": o.matrix_world = Matrix.Rotation(math.pi / 2, 4, "Y") @ o.matrix_world  # on its side
            bpy.context.view_layer.update()
            lo, hi = bbox([o]); o.location -= Vector((0, 0, lo.z)); bpy.context.view_layer.update()
            bpy.ops.object.select_all(action="DESELECT"); o.select_set(True)
            bpy.context.view_layer.objects.active = o
            path = f"{out}/earwitness_compact_{k}_{CONCEPTS[k]['name'].lower()}_{n}.stl"
            bpy.ops.wm.stl_export(filepath=path, export_selected_objects=True, apply_modifiers=True)
            lo, hi = bbox([o])
            bm = bmesh.new(); bm.from_mesh(o.data)
            bad = sum(1 for e in bm.edges if not e.is_manifold); bm.free()
            print("STL", os.path.basename(path), "size", [round(v, 2) for v in (hi - lo)], "non-manifold edges", bad)

elif MODE == "explode":
    glb, out, N = argv[1], argv[2], int(argv[3]); k = argv[4] if len(argv) > 4 else "A"
    os.makedirs(out, exist_ok=True)
    up = CONCEPTS[k]["antenna_up"]
    ps = parts(k); brd = board(glb, up); cell, pad = cell_and_pad(up)
    # the board stays put; the front lifts, the rest drops away (mm along z), the clip slides back
    moves = [("1", "front", ps["front_cover"], (0, 0, 28.0)), ("2", "board", brd, (0, 0, 0)),
             ("3", "pad", pad, (0, 0, -13.0)), ("4", "cell", cell, (0, 0, -24.0)),
             ("5", "back", ps["back_shell"], (0, 0, -42.0))]
    if "clip" in ps: moves.append(("6", "clip", ps["clip"], (0, -30.0, -58.0)))
    base = {key: o.matrix_world.copy() for _, key, o, _ in moves}
    def pose(t):
        e = t * t * (3 - 2 * t)
        for _, key, o, dz in moves:
            o.matrix_world = Matrix.Translation(Vector(dz) * e) @ base[key]
        bpy.context.view_layer.update()
    W, Hh = 1050, 1350
    sc.render.resolution_x, sc.render.resolution_y = W, Hh
    pose(1.0)
    lo, hi = bbox([o for _, _, o, _ in moves]); ctr = (lo + hi) / 2
    camera(tuple(ctr + FRONT_DIR * 600), tuple(ctr), 128)
    labels = []
    for num, key, o, _ in moves:
        a, b = bbox([o])
        top = [project((x, y, b.z)) for x in (a.x, b.x) for y in (a.y, b.y)]
        anc = min(top)
        labels.append(dict(n=num, key=key, x=round(anc[0], 1), y=round(anc[1], 1),
                           size_mm=[round(v, 2) for v in (b - a)]))
    json.dump(dict(w=W, h=Hh, labels=labels), open(f"{out}/labels.json", "w"), indent=1)
    for i in range(N):
        pose(i / (N - 1)); shoot(f"{out}/f_{i:02d}.png", W, Hh)
    print("EXPLODE done", N)

elif MODE == "check":
    # Interference check: is any vertex of the board (KiCad GLB plus placeholders), the cell
    # or the gap pad inside the solid of a case part? Ray-parity test against each part.
    from mathutils.bvhtree import BVHTree
    glb = argv[1]
    for k in (argv[2] if len(argv) > 2 else "ABCD"):
        clear()
        up = CONCEPTS[k]["antenna_up"]
        ps = parts(k); brd = board(glb, up); cell, pad = cell_and_pad(up)
        dg = bpy.context.evaluated_depsgraph_get()
        trees = {n: (o, BVHTree.FromObject(o, dg)) for n, o in ps.items()}
        inner = [o for o in [cell, pad] + list(brd.children_recursive) if o.type == "MESH"]
        hits = {}; nv = 0
        for o in inner:
            name = o.name.split(".")[0]
            for v in o.data.vertices:
                w = o.matrix_world @ v.co; nv += 1
                for n, (po, t) in trees.items():
                    lp = po.matrix_world.inverted() @ w
                    # count crossings along +x, nudged off the axes to avoid edge grazes
                    org = lp + Vector((0, 1e-4, 2e-4)); c = 0
                    while True:
                        loc, nrm, i, d = t.ray_cast(org, Vector((1, 0, 0)))
                        if loc is None: break
                        c += 1; org = loc + Vector((1e-4, 0, 0))
                    if c % 2 == 1:
                        hits.setdefault((n, name), []).append(tuple(round(x, 2) for x in w))
        print(f"CHECK {k}: {nv} vertices tested;", "no interference" if not hits else "")
        for (n, name), pts in sorted(hits.items()):
            print(f"  {name} inside {n}: {len(pts)} vertices, e.g. {pts[:2]}")

elif MODE == "hero":
    # wide shot: concept k twice, front and back, side by side on one ground
    out = argv[1]; k = argv[2] if len(argv) > 2 else "A"
    a = list(parts(k).values())
    b = []
    for o in a:
        c = o.copy(); c.data = o.data.copy(); sc.collection.objects.link(c); b.append(c)
    piv = bpy.data.objects.new("turn", None); sc.collection.objects.link(piv)
    for c in b: c.parent = piv
    # the copy turned round (about y) so its back, and the clip, face the camera
    piv.matrix_world = Matrix.Translation((50, 6, 0)) @ Matrix.Rotation(math.pi, 4, "Y") @ Matrix.Rotation(math.radians(-25), 4, "Z")
    lo, hi = bbox(a + b); ctr = (lo + hi) / 2
    camera(tuple(ctr + Vector((0.25, -0.62, 0.74)).normalized() * 500), tuple(ctr), 118)
    shoot(f"{out}/hero_{k}.png", 2000, 1100)

elif MODE == "lineup":
    # wide shot: concepts in a row (default A, B, C), one scale, tilted front view
    out = argv[1]
    allobjs = []; x = 0.0
    for k in (argv[2] if len(argv) > 2 else "ABC"):
        ps = list(parts(k).values())
        piv = bpy.data.objects.new(f"at_{k}", None); sc.collection.objects.link(piv)
        for o in ps: o.parent = piv
        lo, hi = bbox(ps)
        piv.location = (x - lo.x, -(H if k != "D" else H), 0)   # all bodies' tops on one line
        x += (hi.x - lo.x) + 22
        allobjs += ps
    lo, hi = bbox(allobjs); ctr = (lo + hi) / 2
    camera(tuple(ctr + Vector((0.0, -0.78, 0.63)).normalized() * 800), tuple(ctr), (hi.x - lo.x) * 1.25)
    shoot(f"{out}/lineup.png", 2400, 1000)
