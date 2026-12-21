#!/usr/bin/env python3
"""Pull force of a disc magnet in the device against (a) an identical disc on the other side
of the fabric, (b) a thick steel plate (wall, whiteboard), vs. the gap (2026-12-21).

Model: Coulombian (surface charge) model, axially magnetised cylinders, coaxial. Each face
carries a magnetic surface charge M = Br / mu0; faces are discretised into rings x sectors
and the axial force is summed over all charge pairs. Steel plate: method of images
(mu_r -> infinity, no saturation), i.e. the magnet against its own mirror image at twice the gap.
Values are [C] calculations; Br is the grade's nominal value [N] (N42: 1.28-1.32 T).
Run: python magnet_force.py -> ../out/magnet_force.md
"""
import math, os, sys
import numpy as np

MU0 = 4e-7 * math.pi


def face(R, z, sign, M, nr=24, nt=48):
    r = (np.arange(nr) + 0.5) / nr * R
    t = (np.arange(nt) + 0.5) / nt * 2 * math.pi
    rr, tt = np.meshgrid(r, t, indexing="ij")
    dA = (R / nr) * rr * (2 * math.pi / nt)
    return np.c_[(rr * np.cos(tt)).ravel(), (rr * np.sin(tt)).ravel(), np.full(rr.size, z)], (sign * M * dA).ravel()


def magnet(R, H, z0, Br, flip=False):
    M = Br / MU0
    s = -1 if flip else 1
    p1, q1 = face(R, z0 + H, +s, M); p2, q2 = face(R, z0, -s, M)
    return np.r_[p1, p2], np.r_[q1, q2]


def axial_force(a, b):
    (pa, qa), (pb, qb) = a, b
    d = pa[:, None, :] - pb[None, :, :]
    r = np.linalg.norm(d, axis=2)
    return float((MU0 / (4 * math.pi) * qa[:, None] * qb[None, :] * d[:, :, 2] / r ** 3).sum())


def pair(R, H, gap, Br):
    """two identical magnets, attracting (N faces S), separated by gap; force on the upper one"""
    lower = magnet(R, H, -H, Br)          # top face at z = 0
    upper = magnet(R, H, gap, Br)         # same direction -> attract
    return -axial_force(upper, lower)     # positive = attraction


def steel(R, H, gap, Br):
    return pair(R, H, 2 * gap, Br)


def main(outdir):
    Br = 1.30
    sizes = [(10, 2), (10, 3), (12, 2), (8, 2)]
    gaps = [0.6, 1.0, 1.5, 2.0, 3.0, 4.0]
    L = ["# 磁石の吸着力（sim/magnet_force.py の出力）", "",
         f"モデル: 表面磁荷モデル、同軸の円柱磁石、Br = {Br} T（N42 の公称 [N]）。鋼板は鏡像法（飽和なし）。[C] 計算値。",
         "すき間 = 磁石の面と面（または鋼板）の距離。ケース背面壁（磁石の上に 0.6 mm 残す想定）＋布の厚さ。", ""]
    for kind, fn in (("磁石どうし（服の内と外で挟む）", pair), ("鋼板（壁・ホワイトボード）", steel)):
        L.append(f"## {kind} [N]"); L.append("")
        L.append("| 磁石 直径×厚さ [mm] | " + " | ".join(f"すき間 {g} mm" for g in gaps) + " |")
        L.append("|---|" + "---:|" * len(gaps))
        for d, h in sizes:
            fs = [fn(d / 2e3, h / 1e3, g / 1e3, Br) for g in gaps]
            L.append(f"| φ{d}×{h} | " + " | ".join(f"{f:.2f}" for f in fs) + " |")
        L.append("")
    m = 0.020
    L.append(f"必要な吸着力の目安: 本体 {m*1e3:.0f} g の重さ {m*9.81:.2f} N。布や壁に沿ってずり落ちないには "
             f"摩擦係数 0.3 [A] で {m*9.81/0.3:.2f} N 以上、安全率 3 で {3*m*9.81/0.3:.2f} N 以上。")
    os.makedirs(outdir, exist_ok=True)
    open(os.path.join(outdir, "magnet_force.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "out"))
