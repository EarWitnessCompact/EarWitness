"""Measure an object's size in an orthographic render from its alpha channel.
  python3 -I measure.py <render.png> <px_per_mm>
scene.py's "check" mode renders the closed case from the front and the side
at 20 px/mm; this prints the silhouette size in mm. Standard library only."""
import struct, sys, zlib

def alpha_bbox(path):
    d = open(path, "rb").read(); i = 8; idat = b""
    while i < len(d):
        n = struct.unpack(">I", d[i:i + 4])[0]; t = d[i + 4:i + 8]; c = d[i + 8:i + 8 + n]
        if t == b"IHDR": w, h, bd, ct = struct.unpack(">IIBB", c[:10])
        if t == b"IDAT": idat += c
        i += 12 + n
    assert ct == 6, "needs an RGBA PNG"
    bpp = 4 * (2 if bd == 16 else 1); stride = w * bpp; raw = zlib.decompress(idat)
    prev = bytearray(stride); pos = 0; xs = []; ys = []
    for y in range(h):
        f = raw[pos]; line = bytearray(raw[pos + 1:pos + 1 + stride]); pos += 1 + stride
        for x in range(stride):
            a = line[x - bpp] if x >= bpp else 0; b = prev[x]; cc = prev[x - bpp] if x >= bpp else 0
            if f == 1: line[x] = (line[x] + a) & 255
            elif f == 2: line[x] = (line[x] + b) & 255
            elif f == 3: line[x] = (line[x] + ((a + b) >> 1)) & 255
            elif f == 4:
                p = a + b - cc; pa, pb, pc = abs(p - a), abs(p - b), abs(p - cc)
                line[x] = (line[x] + (a if pa <= pb and pa <= pc else b if pb <= pc else cc)) & 255
        for x in range(w):
            if line[x * bpp + bpp - (2 if bd == 16 else 1)] > 127:
                xs.append(x); ys.append(y)
        prev = line
    return min(xs), max(xs), min(ys), max(ys)

if __name__ == "__main__":
    x0, x1, y0, y1 = alpha_bbox(sys.argv[1]); k = float(sys.argv[2])
    print(f"{x1 - x0 + 1} x {y1 - y0 + 1} px = {(x1 - x0 + 1) / k:.2f} x {(y1 - y0 + 1) / k:.2f} mm")
