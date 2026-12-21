"""Earwitness compact: case parts, STL export, renders, exploded-view frames, interference check.
Blender 4.4 (bpy), Workbench engine.

  python case.py -- stl      <outdir>
  python case.py -- renders  <board.glb> <outdir>          front, back, side, thickness comparison
  python case.py -- scenes   <board.glb> <outdir>          on a shirt pocket, on a steel wall (simple 3D scenes)
  python case.py -- explode  <board.glb> <outdir> <frames> frames for the scroll-driven exploded view
  python case.py -- check    <board.glb>                   board, cell, pad and magnets vs. case parts

Frame: 1 unit = 1 mm. Origin at the centre of the outline, +y up when worn (microphone end),
+z away from the body. Board bottom face is z = 0.

Shape B1 (earwitness/fix_20261221 shape study, chosen 2026-12-21): the 33 x 33 mm board on the left,
the cell beside it on the right, one layer deep.
  outline 59.0 x 37.2 = wall 1.8 + board bay 33.6 + divider 0.8 + cell bay 21.0 + wall 1.8
  thickness 7.0: front wall 1.2, front parts 1.85 (module), board 0.8, back gap 1.75 (J3 1.65
  mated [A]), back wall 1.4. Cell bay: front wall 1.0, cell 4.3 max + 0.4, back wall 1.0... see Z_*.
Board data (KiCad coordinates, y down, antenna strip y 0..3.75), from earwitness/hw/gen_pcb.py:
  mic ports (holes in the board)   (4.2, 5.0), (28.8, 5.0)  -> front ports, 7.1 mm below the top edge
  LEDs D3 / D4                     (4.4, 26.05) / (4.4, 27.45)
  button SW1 TS-1187A (top push)   (30.05, 12.0), 5.1 x 5.1 x 1.5
  microSD J1                       card enters at the y 33 edge, x 9.7..23.4, z -1.42..0
  USB-C J2                         left edge notch, centre y 18.3, mouth flush with the case side
  battery plug J3 (78171-0002)     side B, x 25.9..31.1, y 18.2..24.1
  NTC RT1                          side B (31.5, 15.0); a gap pad reaches the cell through the divider
  magnets M1 / M2 (8 x 2 mm N42)   (4.7, 28.6) / (27.9, 28.8), in the back shell under the board
Attachment: the back is flat, so the two magnets hold the device on a steel surface directly.
  keeper     a flat plate with two magnets, worn on the outside of the fabric (device inside)
  clip       a back plate with two magnets and a spring leaf, held on by the device's magnets and
             a lip over the top edge; the leaf's root is at the top (microphone end)
"""
import bpy, bmesh, math, sys, json, os
from mathutils import Vector, Matrix
from bpy_extras.object_utils import world_to_camera_view

argv = sys.argv[sys.argv.index("--") + 1:]
MODE = argv[0]

W, HT, CR = 59.0, 37.2, 5.1          # outline
WALL = 1.8
BAY_B = 33.6                         # board bay (board 33 + 0.3 each side), corner R3.3
BAY_C = 21.0                         # cell bay (LP402030 20.5 max + 0.5)
DIV = 0.8
XB0 = -W / 2 + WALL                  # board bay x -27.7 .. 5.9
XD0 = XB0 + BAY_B                    # divider 5.9 .. 6.7
XC0 = XD0 + DIV                      # cell bay 6.7 .. 27.7
XC = XC0 + BAY_C / 2                 # cell bay centre x 17.2
BX = XB0 + BAY_B / 2                 # board centre x -10.9
ZF, ZB = 3.85, -3.15                 # outer front / back faces (7.0 mm)
Z_ROOF = 2.65                        # inside of the front wall over the board (module top)
Z_FLOOR = -1.75                      # inside of the back wall under the board
ZC_ROOF, ZC_FLOOR = 2.85, -2.15      # cell bay: 1.0 mm walls, 5.0 mm inside for a 4.3 mm cell
LIP = 1.2
USB_Y = 18.3
CELL = (31.0, 20.5, 4.3)             # EEMB LP402030, maximum size
CELL_Y = (-16.8 + 2.3, 16.8)         # cell in the bay: wire end down, 2.3 mm left for the wires
MAG_R, MAG_T = 4.0, 2.0              # 8 x 2 mm, N42
MAGNETS = ((4.7, 28.6), (27.9, 28.8))
H = HT / 2

def B(bx, by):
    """board (bx, by) in KiCad mm -> local (x, y); antenna edge up"""
    return (bx - 16.5 + BX, 16.5 - by)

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

def prism(name, pts, z0, z1, m=None, at=(0, 0), bevel=0.0):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    lo = [bm.verts.new((at[0] + x, at[1] + y, z0)) for x, y in pts]
    hi = [bm.verts.new((at[0] + x, at[1] + y, z1)) for x, y in pts]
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

def cyl(name, x, y, z0, z1, r, m=None, seg=40):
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

COL = dict(front="#d9d6cf", back="#2f3133", clip="#2f3133", keeper="#2f3133", accent="#c8553d")

# --------------------------------------------------------------------------- parts
def bays(z0, z1, zc0=None, zc1=None):
    """the two cavities as cutting tools"""
    zc0 = z0 if zc0 is None else zc0; zc1 = z1 if zc1 is None else zc1
    return (prism("bay_b", rrect(BAY_B, BAY_B, 3.3), z0, z1, at=(BX, 0)),
            prism("bay_c", rrect(BAY_C, BAY_B, 1.5), zc0, zc1, at=(XC, 0)))

def parts():
    out = {}
    cf, cb = mat("front", COL["front"]), mat("back", COL["back"])
    inner = (W - 2 * WALL, HT - 2 * WALL)

    # ---- front cover: z 0..3.85 and a lip 1.2 mm into the back shell
    fc = prism("front_cover", rrect(W, HT, CR), 0.0, ZF, cf, bevel=0.8)
    lip = prism("lip", rrect(W - 2.3, HT - 2.3, CR - 1.15), -LIP, 0.01)
    sub(lip, prism("lip_in", rrect(*inner, 3.3), -LIP - 1, 1))
    add(fc, lip)
    sub(fc, *bays(-LIP - 1, Z_ROOF, -LIP - 1, ZC_ROOF))
    # clamps on the board's front edges where side F has no parts
    for (bx0, by0, bx1, by1) in ((-0.3, 5.0, 1.2, 11.0), (-0.3, 25.6, 1.2, 30.0), (31.6, 17.0, 33.3, 26.0)):
        (xa, ya), (xb, yb) = B(bx0, by0), B(bx1, by1)
        add(fc, box("clamp", xa, xb, ya, yb, 0.8, Z_ROOF + 0.1))
    # 0.15 mm relief over the module
    (xa, ya), (xb, yb) = B(11.4, -0.5), B(21.6, 14.8)
    sub(fc, box("u1_relief", xa, xb, ya, yb, Z_ROOF - 0.5, Z_ROOF + 0.15))
    # mic ports 0.8 mm with a 1.6 mm counterbore, on bosses sealed to the board by a foam ring
    for bx in (4.2, 28.8):
        x, y = B(bx, 5.0)
        bos = cyl("boss", x, y, 0.8 + 0.3, Z_ROOF + 0.05, 1.1); sub(bos, cyl("boss_in", x, y, 0, ZF, 0.45))
        add(fc, bos)
        sub(fc, cyl("mic", x, y, Z_ROOF - 1, ZF + 1, 0.4), cyl("mic_cb", x, y, ZF - 0.3, ZF + 1, 0.8))
    # LED window 1.5 mm
    x, y = B(4.4, 26.75); sub(fc, cyl("led", x, y, Z_ROOF - 1, ZF + 1, 0.75))
    # button: a tongue in the front wall over SW1 (hinged on the cell side), with a nub that
    # stops 0.1 mm above the switch (top z 0.8 + 1.5 = 2.3) and a raised dot outside
    x, y = B(30.05, 12.0)
    tw, tl, s = 4.2, 6.0, 0.5                      # tongue width (y), length (x), slot
    xh = x + tl / 2                                # hinge at +x
    sub(fc, box("slot_a", x - tl / 2 - s, xh, y + tw / 2, y + tw / 2 + s, Z_ROOF - 1, ZF + 1),
        box("slot_b", x - tl / 2 - s, xh, y - tw / 2 - s, y - tw / 2, Z_ROOF - 1, ZF + 1),
        box("slot_c", x - tl / 2 - s, x - tl / 2, y - tw / 2 - s, y + tw / 2 + s, Z_ROOF - 1, ZF + 1),
        box("thin", x - tl / 2, xh - 0.6, y - tw / 2, y + tw / 2, Z_ROOF - 1, Z_ROOF + 0.4))   # tongue 0.8 thick
    add(fc, cyl("nub", x - 0.8, y, 2.4, Z_ROOF + 0.45, 0.9),
        cyl("dot", x - 0.8, y, ZF - 0.05, ZF + 0.35, 1.3))
    # USB-C J2: roof pocket over the shell (top 3.03 + 0.15 tol.), front wall 0.62 there
    (xa, ya), (xb, yb) = B(-2.2, USB_Y - 5.1), B(9.2, USB_Y + 5.1)
    sub(fc, box("usb_roof", xa, xb, ya, yb, -LIP - 1, 3.23))
    out["front_cover"] = fc

    # ---- back shell: z -3.15..0
    bs = prism("back_shell", rrect(W, HT, CR), ZB, 0.0, cb, bevel=0.8)
    sub(bs, *bays(Z_FLOOR, 1, ZC_FLOOR, 1),
        prism("counterbore", rrect(W - 2.1, HT - 2.1, CR - 1.1), -LIP - 0.05, 1))
    # rails under the board where side B has no parts (antenna edge, left edge, right edge
    # above the NTC); z -1.6..-0.05
    for (bx0, by0, bx1, by1) in ((3.5, -0.3, 29.5, 1.5), (-0.3, 4.0, 1.5, 11.0), (-0.3, 25.6, 0.2, 30.0),
                                 (31.5, 4.0, 33.3, 12.5)):
        (xa, ya), (xb, yb) = B(bx0, by0), B(bx1, by1)
        add(bs, box("rail", xa, xb, ya, yb, -1.6, -0.05))
    # magnet pockets: a boss on the floor, the magnet in it with a 0.5 mm skin outside
    for (mx, my) in MAGNETS:
        x, y = B(mx, my)
        add(bs, cyl("mboss", x, y, Z_FLOOR - 0.01, -0.75, MAG_R + 0.4))
        sub(bs, cyl("mpocket", x, y, ZB + 0.5, 0.5, MAG_R + 0.05))
    # divider openings: the cell wires (bottom, under the board) and the NTC gap pad
    sub(bs, box("wire_gate", XD0 - 0.5, XC0 + 0.5, -H + WALL - 0.1, -H + WALL + 3.0, Z_FLOOR, 1),
        box("pad_gate", XD0 - 0.5, XC0 + 0.5, B(0, 16.4)[1], B(0, 13.6)[1], Z_FLOOR + 0.2, 1))
    # microSD slot (bottom edge) and USB-C opening (left side), both through the seam
    xa, ya = B(9.4, 33.0); xb, _ = B(23.7, 33.0)
    for part_, nm in ((bs, "sd_b"), (fc, "sd_f")):
        sub(part_, box(nm, xa, xb, -H + WALL - 0.5, -H - 1, -1.9, 0.5))
    (xa, ya), (xb, yb) = B(-4.0, USB_Y - 5.1), B(2.5, USB_Y + 5.1)
    for part_, nm in ((bs, "usb_b"), (fc, "usb_f")):
        sub(part_, box(nm, xa, xb, ya, yb, -0.63, 3.23))
    out["back_shell"] = bs

    # ---- clip plate: covers the back from the left edge to past the magnets, magnets 0.5 mm
    # from its front face (so the pair gap is 1.0 mm), a 0.8 mm lip over the device's top edge,
    # and a 12 mm PETG leaf (1.4 mm, 1.6 mm gap for fabric) whose root is at the top
    cl = mat("clip", COL["clip"])
    (x1, y1), (x2, y2) = B(*MAGNETS[0]), B(*MAGNETS[1])
    PT = 2.5
    cx0, cx1 = -W / 2 + 0.6, x2 + MAG_R + 3.0
    clip = prism("clip", rrect(cx1 - cx0, HT - 1.2, CR - 0.6), ZB - PT, ZB - 0.02, cl, at=((cx0 + cx1) / 2, 0), bevel=0.4)
    add(clip, box("lip", cx0 + 4, cx1 - 4, H - 0.6, H + 0.8, ZB - PT, ZB + 1.2, bevel=0.2))
    for (x, y) in ((x1, y1), (x2, y2)):
        sub(clip, cyl("cpocket", x, y, ZB - PT - 1, ZB - 0.52, MAG_R + 0.05))
    lx = (cx0 + cx1) / 2
    add(clip, box("root", lx - 6, lx + 6, H - 4.0, H + 0.8, ZB - PT - 3.0, ZB - PT + 0.01, bevel=0.3),
        box("leaf", lx - 6, lx + 6, -8.0, H + 0.8, ZB - PT - 3.0, ZB - PT - 1.6, bevel=0.3),
        cyl("tip", lx, -6.5, ZB - PT - 1.65, ZB - PT - 0.9, 1.2))
    out["clip"] = clip

    # ---- magnet keeper: worn outside the fabric, two 8 x 2 magnets at the same spacing
    (x1, y1), (x2, y2) = B(*MAGNETS[0]), B(*MAGNETS[1])
    kc = ((x1 + x2) / 2, (y1 + y2) / 2); span = abs(x2 - x1)
    kp = prism("keeper", rrect(span + 13.0, 13.0, 6.0), 0, 3.0, mat("keeper", COL["keeper"]), at=kc, bevel=0.5)
    for (x, y) in ((x1, y1), (x2, y2)):
        sub(kp, cyl("kpocket", x, y, 0.5, 3.5, MAG_R + 0.05))
    kp.location = (0, 0, ZB - 6.0)      # shown behind the back; the fabric goes in between
    out["keeper"] = kp
    for o in out.values():
        for poly in o.data.polygons: poly.use_smooth = False
    return out

def inner_parts():
    """the cell, the gap pad and the two magnets, at their assembled positions"""
    cell = prism("cell", rrect(CELL[1], CELL[0], 1.0, 8), ZC_FLOOR, ZC_FLOOR + CELL[2], mat("cell", "#b8bdc4"),
                 at=(XC, (CELL_Y[0] + CELL_Y[1]) / 2), bevel=0.5)
    x, y = B(31.5, 15.0)
    pad = box("pad", x - 1.3, XC0 + 0.25, y - 1.3, y + 1.3, -1.55, -0.02, mat("pad", "#c46a5a"), 0.2)
    mags = []
    for (mx, my) in MAGNETS:
        x, y = B(mx, my)
        mags.append(cyl("magnet", x, y, ZB + 0.5, ZB + 0.5 + MAG_T, MAG_R, mat("magnet", "#8a8d91")))
    return cell, pad, mags

def board(glb):
    before = set(sc.objects)
    bpy.ops.import_scene.gltf(filepath=glb)
    objs = [o for o in sc.objects if o not in before]
    root = bpy.data.objects.new("board", None); sc.collection.objects.link(root)
    for o in objs:
        if o.parent is None: o.parent = root
    root.scale = (1000, 1000, 1000)
    bpy.context.view_layer.update()
    grey = mat("shield", "#a7aaae"); dark = mat("dark", "#222326")
    # parts with no KiCad 3D model; GLB frame x 0..33, y -33..0
    extra = [box("U1", 11.75, 21.25, -14.4, 0.1, 0.8, 2.65, grey, 0.15),
             box("J1", 9.8, 23.2, -33.2, -20.2, -1.42, 0.0, grey, 0.1),
             box("J2", -2.1, 8.97, -23.165, -13.435, -0.43, 3.03, grey, 0.1),
             box("J2r", 2.39, 8.97, -23.41, -13.19, 0.8, 2.2, grey, 0.02),
             box("J2w", 2.39, 8.97, -24.22, -12.38, 0.8, 1.3, grey, 0.02),
             box("J3", 25.88, 31.12, -24.05, -18.17, -1.65, 0.0, dark, 0.05),
             box("SW1", 27.5, 32.6, -14.55, -9.45, 0.8, 2.3, dark, 0.1)]
    for n, x in (("MK1", 4.2), ("MK2", 28.8)):
        extra.append(box(n, x - 1.75, x + 1.75, -7.4, -4.75, -0.98, 0.0, grey, 0.08))
    piv = bpy.data.objects.new("board_local", None); sc.collection.objects.link(piv)
    root.parent = piv
    for o in extra: o.parent = piv
    piv.matrix_world = Matrix.Translation((BX - 16.5, 16.5, 0))
    return piv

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

def camera(loc, look, scale, up="Y"):
    cam = bpy.data.cameras.get("cam") or bpy.data.cameras.new("cam")
    o = sc.objects.get("cam") or bpy.data.objects.new("cam", cam)
    if o.name not in sc.collection.objects: sc.collection.objects.link(o)
    o.location = loc; o.rotation_euler = (Vector(look) - Vector(loc)).to_track_quat("-Z", up).to_euler()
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

def fit(groups, view_dir, w, h, margin=0.06, up="Y"):
    """Ortho camera along view_dir that frames every 8-corner box in groups (lists of objects)."""
    ctr = Vector((0, 0, 0)); cam = camera(tuple(view_dir * 700), (0, 0, 0), 100, up)
    bpy.context.view_layer.update()
    inv = cam.matrix_world.inverted()
    pts = []
    for objs in groups:
        a, b = bbox(objs)
        pts += [inv @ Vector((x, y, z)) for x in (a.x, b.x) for y in (a.y, b.y) for z in (a.z, b.z)]
    xs = [p.x for p in pts]; ys = [p.y for p in pts]
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    sx, sy = max(xs) - min(xs), max(ys) - min(ys)
    # Blender's ortho_scale spans the longer side of the frame
    scale = (max(sx, sy * w / h) if w >= h else max(sx * h / w, sy)) / (1 - 2 * margin)
    off = cam.matrix_world.to_3x3() @ Vector((cx, cy, 0))
    return camera(tuple(view_dir * 700 + off), tuple(off), scale, up)

FRONT_DIR = Vector((0.35, -0.5, 0.79)).normalized()
BACK_DIR = Vector((-0.35, 0.45, -0.82)).normalized()

def assembled(glb=None):
    ps = parts(); ps["keeper"].hide_render = True; ps["clip"].hide_render = True
    things = list(ps.values())
    if glb:
        brd = board(glb); cell, pad, mags = inner_parts(); things += [brd, cell, pad] + mags
    return ps, things

if MODE == "stl":
    out = argv[1]; os.makedirs(out, exist_ok=True)
    ps = parts(); ps["keeper"].location = (0, 0, 0)
    info = {}
    for n, o in ps.items():
        # print orientation: front cover face down, back shell back down, clip on its side,
        # keeper flat
        if n == "front_cover": o.matrix_world = Matrix.Rotation(math.pi, 4, "X") @ o.matrix_world
        if n == "clip": o.matrix_world = Matrix.Rotation(math.pi / 2, 4, "Y") @ o.matrix_world
        bpy.context.view_layer.update()
        lo, hi = bbox([o]); o.location -= Vector((0, 0, lo.z)); bpy.context.view_layer.update()
        bpy.ops.object.select_all(action="DESELECT"); o.select_set(True)
        bpy.context.view_layer.objects.active = o
        path = f"{out}/earwitness_compact_{n}.stl"
        bpy.ops.wm.stl_export(filepath=path, export_selected_objects=True, apply_modifiers=True)
        lo, hi = bbox([o])
        bm = bmesh.new(); bm.from_mesh(o.data)
        bad = sum(1 for e in bm.edges if not e.is_manifold); vol = bm.calc_volume(signed=False); bm.free()
        info[n] = dict(size=[round(v, 2) for v in (hi - lo)], volume_mm3=round(vol, 1),
                       mass_petg_g=round(vol * 1.27e-3, 2))
        print("STL", os.path.basename(path), info[n], "non-manifold edges", bad)
    json.dump(info, open(f"{out}/parts.json", "w"), indent=1)

elif MODE == "renders":
    glb, out = argv[1], argv[2]; os.makedirs(out, exist_ok=True)
    ps, things = assembled(glb)
    lo, hi = bbox([o for o in ps.values() if not o.hide_render]); ctr = (lo + hi) / 2
    print("SIZE", [round(v, 2) for v in (hi - lo)])
    camera(tuple(ctr + FRONT_DIR * 400), tuple(ctr), 86); shoot(f"{out}/ec_front.png", 1400, 1000)
    camera(tuple(ctr + BACK_DIR * 400), tuple(ctr), 86); shoot(f"{out}/ec_back.png", 1400, 1000)
    # one scale for the straight-on views: 70 mm across the frame
    camera(tuple(ctr + Vector((0, 0, 400))), tuple(ctr), 70); shoot(f"{out}/ec_front_flat.png", 1400, 1000)
    camera(tuple(ctr + Vector((0, -400, 0))), tuple(ctr), 70, up="Z"); shoot(f"{out}/ec_side_flat.png", 1400, 500)
    # with the clip plate, from the back
    ps["clip"].hide_render = False
    lo, hi = bbox([o for o in ps.values() if not o.hide_render]); ctr = (lo + hi) / 2
    camera(tuple(ctr + BACK_DIR * 400), tuple(ctr), 92); shoot(f"{out}/ec_back_clip.png", 1400, 1000)
    # thickness: B1 beside the earlier 37.2 x 37.2 x 11.95 body (outer envelope only), seen from below
    clear()
    ps = parts(); ps["keeper"].hide_render = True; ps["clip"].hide_render = True
    old = prism("previous", rrect(37.2, 37.2, 5.1), -8.1, 3.85, mat("prev", "#9a9ea3"), bevel=0.8)
    old.location = (W / 2 + 30.0, 0, 0)
    vis = [o for o in ps.values() if not o.hide_render] + [old]
    lo, hi = bbox(vis); ctr = (lo + hi) / 2
    camera(tuple(ctr + Vector((0, -400, 0))), tuple(ctr), (hi.x - lo.x) * 1.12, up="Z")
    shoot(f"{out}/ec_thickness.png", 1800, 500)
    json.dump(dict(scale_flat_mm=70, thickness_frame_mm=round((hi.x - lo.x) * 1.12, 2)), open(f"{out}/renders.json", "w"))

elif MODE == "scenes":
    glb, out = argv[1], argv[2]; os.makedirs(out, exist_ok=True)
    # Simple 3D scenes at true scale, not photographs.
    # 1) clipped to a shirt pocket: the pocket's front panel goes between the clip plate and the
    #    leaf; the whole device stays outside the fabric, microphones uncovered.
    ps, things = assembled(); ps["clip"].hide_render = False
    fabric = mat("fabric", "#55708c"); panel = mat("panel", "#62809e")
    zp = ZB - 2.5                                   # clip plate back face
    box("shirt", -70, 70, -75, 55, zp - 3.6, zp - 3.0, fabric)
    box("pocket", -38, 38, -70, H - 3.2, zp - 1.25, zp - 0.35, panel)
    ctr = Vector((0, -6, 0))
    camera(tuple(ctr + Vector((0.3, -0.38, 0.88)).normalized() * 500), tuple(ctr), 118)
    shoot(f"{out}/ec_scene_pocket.png", 1400, 1000)
    # 2) on a steel surface by its own magnets, no clip
    clear(); ps, things = assembled()
    box("steel", -75, 75, -55, 55, ZB - 1.0, ZB - 0.02, mat("steel", "#c3c7cc"))
    ctr = Vector((0, 0, 0))
    camera(tuple(ctr + Vector((0.55, -0.5, 0.67)).normalized() * 500), tuple(ctr), 110)
    shoot(f"{out}/ec_scene_wall.png", 1400, 1000)
    # 3) inside clothing with the keeper outside: cut-away from the side
    clear(); ps, things = assembled(); ps["keeper"].hide_render = False
    ps["keeper"].location = (0, 0, ZB - 0.9 - 3.0)    # 0.9 mm fabric, keeper face against it
    # cloth cut back along y = -6 so the section shows device, fabric and keeper in one line
    box("cloth", -60, 60, -6, 50, ZB - 0.9, ZB - 0.02, mat("cloth", "#55708c"))
    ctr = Vector((0, -4, -2))
    camera(tuple(ctr + Vector((0.45, -0.85, 0.28)).normalized() * 500), tuple(ctr), 90)
    shoot(f"{out}/ec_scene_keeper.png", 1400, 1000)

elif MODE == "explode":
    glb, out, N = argv[1], argv[2], int(argv[3])      # N = 0: labels only
    os.makedirs(out, exist_ok=True)
    ps = parts(); brd = board(glb); cell, pad, mags = inner_parts()
    ps["keeper"].location = (0, 0, ZB)          # starts at the back face, moves away
    # numbered parts and where they go (mm)
    moves = [("1", "front_cover", ps["front_cover"], (0, 0, 58.0)),
             ("2", "board", brd, (0, 0, 36.0)),
             ("3", "cell", cell, (0, 0, 22.0)),
             ("4", "pad", pad, (-3.0, -10.0, 29.0)),   # out from under the cell, toward the viewer
             ("5", "back_shell", ps["back_shell"], (0, 0, 0)),
             ("6", "magnets", mags[0], (0, 0, -14.0)), ("6", "magnets", mags[1], (0, 0, -14.0)),
             ("7", "clip", ps["clip"], (0, 0, -30.0)),
             ("8", "keeper", ps["keeper"], (0, 0, -46.0))]
    base = [o.matrix_world.copy() for _, _, o, _ in moves]
    def pose(t):
        for (_, _, o, d), b in zip(moves, base):
            # staggered: front cover first, then the rest
            e = min(1.0, max(0.0, t * 1.25 - (0.0 if d[2] > 0 else 0.15)))
            e = e * e * (3 - 2 * e)
            o.matrix_world = Matrix.Translation(Vector(d) * e) @ b
        bpy.context.view_layer.update()
    Wd, Hd = 1050, 1350
    sc.render.resolution_x, sc.render.resolution_y = Wd, Hd
    VIEW = Vector((0.42, -0.72, 0.55)).normalized()
    pose(1.0)   # fully open frames everything: the cover only rises, the keeper only drops
    fit([[o for _, _, o, _ in moves]], VIEW, Wd, Hd)
    labels = []; seen = set()
    for num, key, o, _ in moves:
        if key in seen: continue
        seen.add(key)
        group = [m for n_, k_, m, _ in moves if k_ == key]
        a, b = bbox(group)
        pts = [project((x, y, z)) for x in (a.x, b.x) for y in (a.y, b.y) for z in (a.z, b.z)]
        anc = min(pts, key=lambda p: p[0]); anr = max(pts, key=lambda p: p[0])
        labels.append(dict(n=num, key=key, x=round(anc[0], 1), xr=round(anr[0], 1),
                           y=round((min(p[1] for p in pts) + max(p[1] for p in pts)) / 2, 1),
                           size_mm=[round(v, 2) for v in (b - a)]))
    json.dump(dict(w=Wd, h=Hd, labels=labels), open(f"{out}/labels.json", "w"), indent=1)
    for i in range(N):
        pose(i / (N - 1)); shoot(f"{out}/f_{i:02d}.png", Wd, Hd)
    print("EXPLODE done", N)

elif MODE == "steps":
    # assembly-guide pictures: the same parts, added one stage at a time, from one camera
    glb, out = argv[1], argv[2]; os.makedirs(out, exist_ok=True)
    ps = parts(); brd = board(glb); cell, pad, mags = inner_parts()
    # battery leads (drawn simply): from the cell's lower end, through the divider notch,
    # under the board's right edge, up to J3
    wires = []
    for k, (col, dx) in enumerate((("#c0392b", 0.0), ("#222222", 0.7))):
        m = mat(f"wire{k}", col)
        xw = B(32.5, 0)[0] + dx; yj = B(0, 21.0 + 1.5 - dx)[1]; xc = XC - 4 + dx * 2
        zw = (-1.45 + k * 0.05, -0.85 + k * 0.05)
        wires += [box("w", xc - 0.3, xc + 0.3, CELL_Y[0] - 1.6 - dx, CELL_Y[0] + 0.1, *zw, m),
                  box("w", xw - 0.3, xc + 0.3, CELL_Y[0] - 1.6 - dx, CELL_Y[0] - 1.0 - dx, *zw, m),
                  box("w", xw - 0.3, xw + 0.3, CELL_Y[0] - 1.6 - dx, yj, *zw, m)]
    stages = [
        ("step1_magnets", [ps["back_shell"]] + mags),
        ("step2_board", [ps["back_shell"], brd] + mags),
        ("step3_cell", [ps["back_shell"], brd, cell, pad] + mags + wires),
        ("step4_closed", [ps["front_cover"], ps["back_shell"], brd, cell, pad] + mags + wires),
    ]
    allobj = [ps["front_cover"], ps["back_shell"], brd, cell, pad] + mags + wires
    ps["clip"].hide_render = True; ps["keeper"].hide_render = True
    fit([[ps["back_shell"], ps["front_cover"]]], Vector((0.32, -0.55, 0.77)).normalized(), 1400, 1000, margin=0.05)
    for name, show in stages:
        for o in allobj:
            vis = o in show
            o.hide_render = not vis
            for c in o.children_recursive: c.hide_render = not vis
        shoot(f"{out}/{name}.png", 1400, 1000)
    # the two ways to wear it, from the back
    for o in allobj:
        o.hide_render = False
        for c in o.children_recursive: c.hide_render = False
    ps["clip"].hide_render = False
    fit([[ps["back_shell"], ps["clip"]]], BACK_DIR, 1400, 1000, margin=0.06)
    shoot(f"{out}/step5_clip.png", 1400, 1000)
    print("STEPS done")

elif MODE == "web":
    # light 3D model for the website's scroll animation (three.js): case parts, cell, pad, magnets,
    # clip, keeper, and the board as a 33 x 33 x 0.8 slab carrying top and bottom images of the
    # KiCad model (rendered here, orthographic), plus the tall parts KiCad has no model for.
    glb, out = argv[1], argv[2]; tmp = os.path.dirname(out) or "."
    from mathutils import Matrix as Mx
    brd = board(glb)
    x0, y0 = BX - 16.5, -16.5
    for side, z, up in (("top", 400, "Y"), ("bottom", -400, "Y")):
        camera((BX, 0, z), (BX, 0, 0), 33.0, up)
        shoot(f"{tmp}/board_{side}.png", 1024, 1024)
    clear()
    ps = parts(); cell, pad, mags = inner_parts()
    ps["keeper"].location = (0, 0, ZB)
    # board slab and the two image planes
    green = mat("pcb_edge", "#1f4d36")
    slab = box("board_slab", x0, x0 + 33, y0, y0 + 33, 0.02, 0.78, green)
    def plane(name, z, img, flip):
        me = bpy.data.meshes.new(name); bm = bmesh.new()
        vs = [bm.verts.new((x0 + a * 33, y0 + b * 33, z)) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))]
        f = bm.faces.new(vs if not flip else vs[::-1]); uv = bm.loops.layers.uv.new()
        for l in f.loops:
            a = (l.vert.co.x - x0) / 33; b = (l.vert.co.y - y0) / 33
            l[uv].uv = (1 - a if flip else a, b)
        bm.to_mesh(me); bm.free()
        o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
        m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
        tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = bpy.data.images.load(img)
        bs = nt.nodes["Principled BSDF"]; nt.links.new(tx.outputs["Color"], bs.inputs["Base Color"])
        bs.inputs["Roughness"].default_value = 0.55
        o.data.materials.append(m); return o
    top = plane("board_top", 0.8, f"{tmp}/board_top.png", False)
    bot = plane("board_bottom", 0.0, f"{tmp}/board_bottom.png", True)
    grey = mat("shield", "#a7aaae"); dark = mat("dark", "#222326")
    bx = lambda n, a, b, c, d, z0, z1, m: box(n, x0 + a, x0 + b, 16.5 + c, 16.5 + d, z0, z1, m, 0.1)
    extra = [bx("U1", 11.75, 21.25, -14.4, 0.1, 0.8, 2.65, grey), bx("J1", 9.8, 23.2, -33.2, -20.2, -1.42, 0.0, grey),
             bx("J2", -2.1, 8.97, -23.165, -13.435, -0.43, 3.03, grey), bx("J3", 25.88, 31.12, -24.05, -18.17, -1.65, 0.0, dark),
             bx("SW1", 27.5, 32.6, -14.55, -9.45, 0.8, 2.3, dark)]
    grp = bpy.data.objects.new("board", None); sc.collection.objects.link(grp)
    for o in [slab, top, bot] + extra: o.parent = grp
    names = dict(front_cover=ps["front_cover"], back_shell=ps["back_shell"], clip=ps["clip"], keeper=ps["keeper"],
                 cell=cell, pad=pad, magnet_1=mags[0], magnet_2=mags[1])
    for n, o in names.items(): o.name = n
    for m in bpy.data.materials:          # node materials so the colours reach the glTF file
        if m.use_nodes: continue
        m.use_nodes = True; bs = m.node_tree.nodes["Principled BSDF"]
        c = m.diffuse_color; lin = lambda v: v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
        bs.inputs["Base Color"].default_value = (lin(c[0]), lin(c[1]), lin(c[2]), 1)
        bs.inputs["Roughness"].default_value = 0.5
        bs.inputs["Metallic"].default_value = 1.0 if m.name in ("magnet", "shield") else 0.0
    for o in sc.objects:
        if o.type == "MESH":
            for poly in o.data.polygons: poly.use_smooth = False
    bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", export_image_format="JPEG",
                              export_jpeg_quality=82, export_apply=True)
    print("WEB done", os.path.getsize(out))

elif MODE == "check":
    from mathutils.bvhtree import BVHTree
    glb = argv[1]
    clear()
    ps = parts(); ps.pop("keeper"); brd = board(glb); cell, pad, mags = inner_parts()
    dg = bpy.context.evaluated_depsgraph_get()
    trees = {n: (o, BVHTree.FromObject(o, dg)) for n, o in ps.items()}
    inner = [o for o in [cell, pad] + mags + list(brd.children_recursive) if o.type == "MESH"]
    hits = {}; nv = 0
    for o in inner:
        name = o.name.split(".")[0]
        for v in o.data.vertices:
            w = o.matrix_world @ v.co; nv += 1
            for n, (po, t) in trees.items():
                lp = po.matrix_world.inverted() @ w
                org = lp + Vector((0, 1e-4, 2e-4)); c = 0
                while True:
                    loc, nrm, i, d = t.ray_cast(org, Vector((1, 0, 0)))
                    if loc is None: break
                    c += 1; org = loc + Vector((1e-4, 0, 0))
                if c % 2 == 1:
                    hits.setdefault((n, name), []).append(tuple(round(x, 2) for x in w))
    print(f"CHECK: {nv} vertices tested;", "no interference" if not hits else "")
    for (n, name), pts in sorted(hits.items()):
        print(f"  {name} inside {n}: {len(pts)} vertices, e.g. {pts[:2]}")
