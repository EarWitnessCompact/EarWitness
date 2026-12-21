"""Grid A* router for the few connections Freerouting leaves open (2026-12-21: TS and CHG_N,
both from U2's inner ball column). Plain Python (numpy, shapely), not KiCad's.

  gen_pcb.py obstacles pcb/earwitness.kicad_pcb pcb/obstacles.json        (KiCad python)
  python3 grid_route.py pcb/obstacles.json '<jobs json>' pcb/hand_routes.json
  gen_pcb.py hand pcb/earwitness.kicad_pcb pcb/hand_routes.json pcb/earwitness.kicad_pcb   (KiCad python)

Layers F, In1, B; In2 (the +3V3 plane) only for vias. Grid 0.05 mm. Obstacles: copper of
other nets inflated by clearance 0.10 + half the 0.10 track (+0.04 grid margin), holes by
0.20, the board edge by 0.30, and the board's rule areas. Via 0.5 / 0.3 mm. Paths are
straightened by line of sight on the same grid. DRC afterwards is the real check.
VIACOST (env, default 40; 120 used) trades length against vias."""
import json, sys, heapq, math
import numpy as np
from shapely.geometry import Polygon, Point
from shapely.ops import unary_union
import shapely
obs = json.load(open(sys.argv[1])); jobs = json.loads(sys.argv[2]); outp = sys.argv[3]
G = 0.05; N = int(33.0 / G) + 1
xs = np.arange(N) * G
XX, YY = np.meshgrid(xs, xs, indexing="ij")
W, CL, VR, MARG = 0.10, 0.10, 0.25, 0.04
VIACOST = float(__import__("os").environ.get("VIACOST", 40))
LAYS = ["F", "In1", "B"]; ALL = ["F", "In1", "In2", "B"]
def P(pl):
    ps = [Polygon(p).buffer(0) for p in pl if len(p) >= 3]
    return unary_union(ps) if ps else None
edge = P(obs["edge"])
items = [(it["layer"], it["net"], P(it["poly"])) for it in obs["items"]]
items = [i for i in items if i[2] is not None and not i[2].is_empty]
def mask(geom):
    if geom is None or geom.is_empty: return np.zeros_like(XX, bool)
    return shapely.contains_xy(geom, XX, YY)
inside_t = mask(edge.buffer(-(0.3 + W / 2 + MARG)))
inside_v = mask(edge.buffer(-(0.3 + VR + MARG)))
routed = []   # (layer, LineString buffer) added after each job
def grids(net, in1_ok):
    tr, vi = {}, np.ones_like(XX, bool) & inside_v
    for L in ALL:
        g_t = [it[2] for it in items if it[0] == L and it[1] != net and not it[1].startswith("__hole__")]
        g_h = [it[2] for it in items if it[0] == L and it[1].startswith("__hole__")]
        g_t += [g for (l, g) in routed if l == L]
        u = unary_union(g_t) if g_t else None; h = unary_union(g_h) if g_h else None
        if L in LAYS:
            m = inside_t.copy()
            if u is not None: m &= ~mask(u.buffer(CL + W / 2 + MARG))
            if h is not None: m &= ~mask(h.buffer(0.2 + W / 2 + MARG))
            tr[L] = m
        if u is not None: vi &= ~mask(u.buffer(CL + VR + MARG))
        if h is not None: vi &= ~mask(h.buffer(0.25 + 0.15 + MARG))
    for r in obs["rules"]:
        g = P(r["poly"])
        for L in r["layers"]:
            if L in tr and not r["tracks"]: tr[L] &= ~mask(g.buffer(W / 2 + MARG))
        if not r["vias"]: vi &= ~mask(g.buffer(VR + MARG))
    if not in1_ok: tr["In1"][:] = False
    return tr, vi
def ij(x, y): return int(round(x / G)), int(round(y / G))
def route(net, a, b, in1_ok):
    tr, vi = grids(net, in1_ok)
    (sl, sx, sy), (gl, gx, gy) = a, b
    s = (LAYS.index(sl),) + ij(sx, sy); g = (LAYS.index(gl),) + ij(gx, gy)
    for L, i, j in (s, g):    # clear a small disc at the pad centres (same-net pad)
        tr[LAYS[L]][max(i-3,0):i+4, max(j-3,0):j+4] |= ((XX[max(i-3,0):i+4, max(j-3,0):j+4]-i*G)**2+(YY[max(i-3,0):i+4, max(j-3,0):j+4]-j*G)**2 < 0.1**2)
    nb = [(1,0,1),(-1,0,1),(0,1,1),(0,-1,1),(1,1,1.414),(1,-1,1.414),(-1,1,1.414),(-1,-1,1.414)]
    h = lambda n: math.hypot(n[1]-g[1], n[2]-g[2]) + 15 * abs(n[0]-g[0])
    dist = {s: 0}; prev = {}; pq = [(h(s), s)]
    while pq:
        f, n = heapq.heappop(pq)
        if n == g: break
        d = dist[n]
        if f - h(n) > d + 1e-9: continue
        L, i, j = n
        for di, dj, c in nb:
            m = (L, i+di, j+dj)
            if 0 <= m[1] < N and 0 <= m[2] < N and tr[LAYS[L]][m[1], m[2]]:
                nd = d + c
                if nd < dist.get(m, 1e18): dist[m] = nd; prev[m] = n; heapq.heappush(pq, (nd + h(m), m))
        if vi[i, j]:
            for L2 in range(3):
                if L2 != L and tr[LAYS[L2]][i, j]:
                    m = (L2, i, j); nd = d + VIACOST
                    if nd < dist.get(m, 1e18): dist[m] = nd; prev[m] = n; heapq.heappush(pq, (nd + h(m), m))
    if g not in prev: return None
    path = [g]
    while path[-1] != s: path.append(prev[path[-1]])
    path.reverse()
    # string pulling on each layer run: replace a run by the fewest straight segments that stay in free cells
    def clear(L, a, b):
        n = max(2, int(math.hypot(b[0]-a[0], b[1]-a[1]) * 4))
        for t in np.linspace(0, 1, n):
            i, j = int(round(a[0] + (b[0]-a[0]) * t)), int(round(a[1] + (b[1]-a[1]) * t))
            if not tr[LAYS[L]][i, j]: return False
            if not tr[LAYS[L]][int(math.floor(a[0] + (b[0]-a[0]) * t)), int(math.floor(a[1] + (b[1]-a[1]) * t))]: return False
            if not tr[LAYS[L]][int(math.ceil(a[0] + (b[0]-a[0]) * t)), int(math.ceil(a[1] + (b[1]-a[1]) * t))]: return False
        return True
    out = [path[0]]; k = 0
    while k < len(path) - 1:
        m = k + 1
        for q in range(len(path) - 1, k, -1):
            if all(path[r][0] == path[k][0] for r in range(k, q + 1)) and clear(path[k][0], path[k][1:], path[q][1:]):
                m = q; break
        out.append(path[m]); k = m
    return out
res = []
for job in jobs:
    p = route(job["net"], tuple(job["a"]), tuple(job["b"]), job.get("in1", True))
    if p is None: print("FAIL", job["net"]); res.append({"net": job["net"], "path": None}); continue
    pts = [(LAYS[L], round(i*G, 3), round(j*G, 3)) for L, i, j in p]
    # simplify: keep layer changes and direction changes
    keep = [pts[0]]
    for k in range(1, len(pts) - 1):
        a, b, c = pts[k-1], pts[k], pts[k+1]
        if a[0] != b[0] or b[0] != c[0] or (round(b[1]-a[1],3), round(b[2]-a[2],3)) != (round(c[1]-b[1],3), round(c[2]-b[2],3)):
            keep.append(b)
    keep.append(pts[-1])
    res.append({"net": job["net"], "path": keep})
    for k in range(1, len(keep)):
        a, b = keep[k-1], keep[k]
        if a[0] == b[0]:
            routed.append((a[0], shapely.LineString([a[1:], b[1:]]).buffer(W/2)))
        else:
            for L in ALL: routed.append((L, Point(a[1:]).buffer(VR)))
    print("OK", job["net"], len(keep), "points, vias", sum(1 for k in range(1,len(keep)) if keep[k][0]!=keep[k-1][0]))
json.dump(res, open(outp, "w"))
