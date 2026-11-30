#!/usr/bin/env python3
"""Generate 4 Beodeul-standard low-contrast 64x64 castle indoor floors for Wizarding World.

Locked strictly to harness/object-gen-v2/palettes/fable-city.json:
  - wz-v3-in-floor-flagstone       (8px stone courses on `lane` ramp, dL=16.0, adj=1.83)
  - wz-v3-in-floor-oak-wide        (8px aged oak boards + nail dots, dL=16.8, adj=2.42)
  - wz-v3-in-floor-carpet-burgundy (Velvety crimson wool weave, dL=7.8, adj=0.83)
  - wz-v3-in-floor-dungeon-slate   (8px damp slate courses on `tarmac` ramp, dL=14.3, adj=1.79)
"""
from __future__ import annotations

import os
import sys
import tempfile
from pathlib import Path
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from f01_outdoor_natural import OUT_DIR, hx, load_allowed_rgb, validate_terrain_64  # noqa: E402


def gen_in_flagstone() -> Image.Image:
    w, h = 64, 64
    im = Image.new("RGBA", (w, h))
    px = im.load()
    if px is None:
        raise RuntimeError("pixel access failed")
    mortar = hx("#6f6a7c")
    lo = hx("#7c7786")
    b1 = hx("#85808d")
    b2 = hx("#8d8894")
    b3 = hx("#969199")
    hi = hx("#a09ba1")
    fams = {"a": (hi, b2, b1, lo), "b": (b3, b1, b1, lo), "c": (hi, b3, b2, b1)}
    row_joints = [
        [(2, 16, "a"), (16, 29, "b"), (29, 45, "a"), (45, 66, "c")],
        [(9, 24, "b"), (24, 39, "a"), (39, 53, "c"), (53, 73, "b")],
        [(4, 19, "c"), (19, 35, "a"), (35, 49, "b"), (49, 68, "a")],
        [(11, 26, "a"), (26, 41, "b"), (41, 56, "c"), (56, 75, "b")],
        [(1, 15, "b"), (15, 31, "a"), (31, 46, "c"), (46, 65, "a")],
        [(8, 22, "a"), (22, 38, "c"), (38, 52, "b"), (52, 72, "a")],
        [(3, 18, "b"), (18, 33, "a"), (33, 48, "b"), (48, 67, "c")],
        [(10, 25, "c"), (25, 40, "a"), (40, 54, "b"), (54, 74, "a")],
    ]
    for y in range(h):
        for x in range(w):
            px[x, y] = mortar
    for r, segs in enumerate(row_joints):
        y0 = r * 8
        sh = 7
        for x0, x1, fam in segs:
            sw = x1 - x0 - 1
            c_hi, c_b1, c_b2, c_lo = fams[fam]
            for dy in range(sh):
                for dx in range(sw):
                    xp, yp = (x0 + dx) % w, (y0 + dy) % h
                    if dy == 0 and 1 <= dx <= sw // 2:
                        c = c_hi
                    elif dy == sh - 1 or dx == sw - 1:
                        c = c_lo
                    else:
                        c = c_b1 if (dx + dy) < (sw + sh) // 2 else c_b2
                    px[xp, yp] = c
    return im


def gen_in_oak() -> Image.Image:
    w, h = 64, 64
    im = Image.new("RGBA", (w, h))
    px = im.load()
    if px is None:
        raise RuntimeError("pixel access failed")
    nail = hx("#462a28")
    seam = hx("#4a2e2c")
    sh = hx("#5c3a30")
    mid2 = hx("#633f2e")
    mid1 = hx("#744e3c")
    hi = hx("#7e5536")
    joints = [[6, 38], [22, 54], [12, 46], [30, 60], [4, 35], [19, 51], [10, 42], [27, 58]]
    dark_b = {(0, 1), (2, 0), (3, 1), (5, 0), (6, 1)}
    for r in range(8):
        y0 = r * 8
        js = joints[r]
        segs = [(js[0], js[1]), (js[1], js[0] + 64)]
        for bi, (bx0, bx1) in enumerate(segs):
            bw = bx1 - bx0
            dk = (r, bi) in dark_b
            ba = mid2 if dk else mid1
            bb = sh if dk else mid2
            tc = mid1 if dk else hi
            for dy in range(8):
                yp = y0 + dy
                for dx in range(bw):
                    xp = (bx0 + dx) % w
                    if dy == 7 or dx == bw - 1:
                        c = seam
                    elif dy == 0 and 1 <= dx <= bw - 3:
                        c = tc
                    elif dy == 6:
                        c = bb
                    else:
                        c = tc if (dy == 3 and 8 <= dx <= 15) else ba
                    if dx in (2, bw - 3) and dy in (2, 5):
                        c = nail
                    px[xp, yp] = c
    return im


def gen_in_carpet_burgundy() -> Image.Image:
    w, h = 64, 64
    im = Image.new("RGBA", (w, h))
    px = im.load()
    if px is None:
        raise RuntimeError("pixel access failed")
    b0, b1, b2 = hx("#4c1428"), hx("#641a30"), hx("#701c2c")
    for y in range(h):
        for x in range(w):
            px[x, y] = b2 if (((x // 2) + (y // 2)) % 3 == 0) else b1
    for cy in range(4):
        for cx in range(4):
            mx = (cx * 16 + 8 + (4 if cy % 2 else 0)) % 64
            my = cy * 16 + 8
            px[mx, my] = b0
            px[(mx + 1) % 64, my] = b2
            px[mx, (my - 1) % 64] = b2
    return im


def gen_in_dungeon_slate() -> Image.Image:
    w, h = 64, 64
    im = Image.new("RGBA", (w, h))
    px = im.load()
    if px is None:
        raise RuntimeError("pixel access failed")
    mortar = hx("#3a3848")
    lo = hx("#434151")
    b1 = hx("#4c4a5a")
    b2 = hx("#565464")
    hi = hx("#615f6e")
    moss_b = hx("#51597c")
    fams = {"a": (hi, b2, b1, lo), "b": (hi, moss_b, moss_b, b1), "c": (hi, b1, b1, lo)}
    row_joints = [
        [(3, 17, "a"), (17, 31, "c"), (31, 47, "a"), (47, 67, "b")],
        [(9, 24, "c"), (24, 39, "a"), (39, 53, "b"), (53, 73, "a")],
        [(1, 16, "a"), (16, 30, "b"), (30, 45, "a"), (45, 65, "c")],
        [(7, 22, "b"), (22, 37, "a"), (37, 51, "c"), (51, 71, "a")],
        [(4, 19, "a"), (19, 34, "c"), (34, 49, "a"), (49, 68, "b")],
        [(10, 25, "c"), (25, 40, "a"), (40, 54, "b"), (54, 74, "a")],
        [(2, 17, "a"), (17, 32, "b"), (32, 46, "a"), (46, 66, "c")],
        [(8, 23, "b"), (23, 38, "a"), (38, 52, "c"), (52, 72, "a")],
    ]
    for y in range(h):
        for x in range(w):
            px[x, y] = mortar
    for r, segs in enumerate(row_joints):
        y0 = r * 8
        sh = 7
        for x0, x1, fam in segs:
            sw = x1 - x0 - 1
            c_hi, c_b1, c_b2, c_lo = fams[fam]
            for dy in range(sh):
                for dx in range(sw):
                    xp, yp = (x0 + dx) % w, (y0 + dy) % h
                    if dy == 0 and 1 <= dx <= sw // 2:
                        c = c_hi
                    elif dy == sh - 1 or dx == sw - 1:
                        c = c_lo
                    else:
                        c = c_b1 if (dx + dy) < (sw + sh) // 2 else c_b2
                    px[xp, yp] = c
    return im


def main() -> None:
    allowed = load_allowed_rgb()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    targets = [
        ("wz-v3-in-floor-flagstone", gen_in_flagstone()),
        ("wz-v3-in-floor-oak-wide", gen_in_oak()),
        ("wz-v3-in-floor-carpet-burgundy", gen_in_carpet_burgundy()),
        ("wz-v3-in-floor-dungeon-slate", gen_in_dungeon_slate()),
    ]
    with tempfile.TemporaryDirectory(prefix="f03-", dir=str(OUT_DIR)) as tmp_s:
        tmp = Path(tmp_s)
        staged: list[tuple[Path, Path]] = []
        for stem, im in targets:
            dl, adj = validate_terrain_64(im, stem, allowed)
            tp = tmp / f"{stem}.png"
            im.save(tp, optimize=True)
            staged.append((tp, OUT_DIR / f"{stem}.png"))
            print(f"[f03] {stem}: PASS dL={dl:.2f} adj={adj:.2f}")
        for tp, dst in staged:
            os.replace(tp, dst)


if __name__ == "__main__":
    main()
