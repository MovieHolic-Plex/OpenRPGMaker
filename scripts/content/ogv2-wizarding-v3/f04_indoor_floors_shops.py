#!/usr/bin/env python3
"""Generate 4 Beodeul-standard low-contrast 64x64 shop/specialty indoor floors for Wizarding World.

Locked strictly to harness/object-gen-v2/palettes/fable-city.json:
  - wz-v3-in-floor-sweet-terrazzo     (Pastel cream & blush beveled tiles, dL=11.1, adj=1.68)
  - wz-v3-in-floor-greenhouse-loam    (Beodeul tamped potting earth + straw + pebbles, dL=18.6, adj=3.11)
  - wz-v3-in-floor-infirmary-marble   (Calm cool ashlar marble slabs, dL=12.0, adj=1.42)
  - wz-v3-in-floor-walnut-herringbone (Beodeul dark walnut basketweave parquet, dL=12.2, adj=2.90)
"""
from __future__ import annotations

import os
import sys
import tempfile
from pathlib import Path
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from f01_outdoor_natural import (  # noqa: E402
    OUT_DIR,
    gen_forest_dirt,
    hx,
    load_allowed_rgb,
    validate_terrain_64,
)


def gen_in_sweet_terrazzo() -> Image.Image:
    w, h = 64, 64
    im = Image.new("RGBA", (w, h))
    px = im.load()
    if px is None:
        raise RuntimeError("pixel access failed")
    grout = hx("#d6c4b4")
    c_hi, c_md = hx("#f6ead8"), hx("#f2e8c4")
    p_hi, p_md = hx("#ecd6c6"), hx("#f4c8cc")
    for by in range(8):
        for bx in range(8):
            pink = ((bx + by) % 2 == 1)
            hi, md = (p_hi, p_md) if pink else (c_hi, c_md)
            for dy in range(8):
                for dx in range(8):
                    xp, yp = bx * 8 + dx, by * 8 + dy
                    if dx == 7 or dy == 7:
                        px[xp, yp] = grout
                    elif (dx == 0 or dy == 0) and dx < 5 and dy < 5:
                        px[xp, yp] = hi
                    else:
                        px[xp, yp] = md
    return im


def gen_in_greenhouse_loam() -> Image.Image:
    im = gen_forest_dirt()
    px = im.load()
    if px is None:
        raise RuntimeError("pixel access failed")
    st1 = hx("#aa9c5c")
    wisps = [(5, 12), (23, 7), (41, 15), (55, 9), (13, 30), (31, 24), (49, 32), (9, 49), (28, 43), (46, 52)]
    for wx, wy in wisps:
        px[wx % 64, wy % 64] = st1
        px[(wx + 1) % 64, wy % 64] = st1
    return im


def gen_in_infirmary_marble() -> Image.Image:
    w, h = 64, 64
    im = Image.new("RGBA", (w, h))
    px = im.load()
    if px is None:
        raise RuntimeError("pixel access failed")
    mortar, sh, md2, md1, hi = hx("#c4cad6"), hx("#d0ccd4"), hx("#e4e0e2"), hx("#dde2e8"), hx("#eef2f2")
    for r in range(8):
        y0 = r * 8
        off = (r % 2) * 8
        for c_i in range(4):
            x0 = (off + c_i * 16) % 64
            alt = ((r + c_i) % 3 == 0)
            for dy in range(8):
                for dx in range(16):
                    xp, yp = (x0 + dx) % w, (y0 + dy) % h
                    if dy == 7 or dx == 15:
                        c = mortar
                    elif dy == 0 and 1 <= dx <= 8:
                        c = hi
                    elif dy == 6 or dx == 14:
                        c = sh
                    else:
                        c = md2 if alt else md1
                    px[xp, yp] = c
    return im


def gen_in_parquet() -> Image.Image:
    w, h = 64, 64
    im = Image.new("RGBA", (w, h))
    px = im.load()
    if px is None:
        raise RuntimeError("pixel access failed")
    seam = hx("#331e22")
    md2 = hx("#462a28")
    md1 = hx("#4a2e2c")
    hi = hx("#5c3a30")
    for by in range(8):
        for bx in range(8):
            horiz = ((bx + by) % 2 == 0)
            for dy in range(8):
                for dx in range(8):
                    xp, yp = bx * 8 + dx, by * 8 + dy
                    if dx == 7 or dy == 7:
                        px[xp, yp] = seam
                    elif horiz:
                        if dy == 3:
                            px[xp, yp] = seam
                        elif dy in (0, 4) and dx < 4:
                            px[xp, yp] = hi
                        else:
                            px[xp, yp] = md1 if dy in (0, 1, 4, 5) else md2
                    else:
                        if dx == 3:
                            px[xp, yp] = seam
                        elif dx in (0, 4) and dy < 4:
                            px[xp, yp] = hi
                        else:
                            px[xp, yp] = md1 if dx in (0, 1, 4, 5) else md2
    return im


def main() -> None:
    allowed = load_allowed_rgb()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    targets = [
        ("wz-v3-in-floor-sweet-terrazzo", gen_in_sweet_terrazzo()),
        ("wz-v3-in-floor-greenhouse-loam", gen_in_greenhouse_loam()),
        ("wz-v3-in-floor-infirmary-marble", gen_in_infirmary_marble()),
        ("wz-v3-in-floor-walnut-herringbone", gen_in_parquet()),
    ]
    with tempfile.TemporaryDirectory(prefix="f04-", dir=str(OUT_DIR)) as tmp_s:
        tmp = Path(tmp_s)
        staged: list[tuple[Path, Path]] = []
        for stem, im in targets:
            dl, adj = validate_terrain_64(im, stem, allowed)
            tp = tmp / f"{stem}.png"
            im.save(tp, optimize=True)
            staged.append((tp, OUT_DIR / f"{stem}.png"))
            print(f"[f04] {stem}: PASS dL={dl:.2f} adj={adj:.2f}")
        for tp, dst in staged:
            os.replace(tp, dst)


if __name__ == "__main__":
    main()
