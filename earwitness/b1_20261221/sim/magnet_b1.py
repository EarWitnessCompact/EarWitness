#!/usr/bin/env python3
"""Earwitness compact, B1: holding force of the two 8 x 2 mm N42 magnets at the gaps the case
actually has (docs/src/case.py), 2026-12-21. Uses the model in fix_20261221/sim/magnet_force.py.
Gaps (magnet face to magnet face, or to steel):
  device back wall over the magnets 0.5 mm [D]; keeper magnets sit 0.5 mm below its face [D];
  clip plate magnets 0.5 mm from its front face [D]; fabric 0.9 mm (shirt) / 3.0 mm (coat) [A].
Run: python magnet_b1.py <outdir> -> <outdir>/magnet_b1.md
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "fix_20261221", "sim"))
from magnet_force import pair, steel

BR, R, H, N = 1.30, 4e-3, 2e-3, 2
MASS = 0.0171          # case 8.22 g [D, STL volume x PETG 1.27] + board 1.6 + parts 2.0 [A] + cell 3.8 [N] + magnets 1.5 [C]
CASES = [
    ("鋼板（壁・ホワイトボード）に直接", steel, 0.5),
    ("鋼板、塗装や紙 0.3 mm 越し [A]", steel, 0.8),
    ("磁気クリップ板（本体と板）", pair, 1.0),
    ("キーパーで服を挟む、薄手 0.9 mm [A]", pair, 1.9),
    ("キーパーで服を挟む、厚手 3.0 mm [A]", pair, 4.0),
]

def main(out):
    w = MASS * 9.81
    need = 3 * w / 0.3
    L = ["# B1 磁石の吸着力（sim/magnet_b1.py の出力）", "",
         f"φ8 × 2 mm N42（Br {BR} T [N]）× 2 個。モデルは fix_20261221/sim/magnet_force.py（表面磁荷、鋼板は鏡像法・飽和なし）。[C] 計算値。", "",
         "| 使い方 | すき間 [mm] | 1 個 [N] | 2 個 [N] | 目安との比 |", "|---|---:|---:|---:|---:|"]
    for name, fn, g in CASES:
        f = fn(R, H, g / 1e3, BR)
        L.append(f"| {name} | {g:.1f} | {f:.2f} | {N*f:.2f} | {N*f/need:.1f} 倍 |")
    L += ["", f"目安: 本体 {MASS*1e3:.1f} g の重さ {w:.3f} N。ずり落ちない条件は 摩擦係数 0.3 [A] で {w/0.3:.2f} N、安全率 3 で {need:.2f} N。",
          "垂直な面では、磁石は面に押し付ける力を出すだけで、本体を支えるのは摩擦。摩擦係数は布・塗装で大きく違う [A]。",
          "鋼板の値は厚い鋼板の上限。薄い鋼板（冷蔵庫の扉など 0.5 mm 前後）は飽和して小さくなる [A]。"]
    open(os.path.join(out, "magnet_b1.md"), "w").write("\n".join(L) + "\n"); print("\n".join(L))

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "out")
