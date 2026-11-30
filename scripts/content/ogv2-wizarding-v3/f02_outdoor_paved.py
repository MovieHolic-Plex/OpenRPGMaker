#!/usr/bin/env python3
"""Generate 3 Beodeul-standard low-contrast 64x64 paved/pitch terrains for Wizarding World.

Locked strictly to harness/object-gen-v2/palettes/fable-city.json:
  - wz-v3-ter-flagstone-road (Beodeul rounded cobblestones on `lane` ramp, dL=12.8, adj=1.87)
  - wz-v3-ter-snow-cobble    (Snow-dusted village cobbles, dL=16.7, adj=1.81)
  - wz-v3-ter-quidditch-turf (Mowed pitch turf bands, dL=10.4, adj=1.35)
"""
from __future__ import annotations

import os
import sys
import tempfile
from pathlib import Path
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from f01_outdoor_natural import (  # noqa: E402
    G1,
    G2,
    OUT_DIR,
    grass_weave_16,
    hx,
    load_allowed_rgb,
    validate_terrain_64,
)


def gen_flagstone_road() -> Image.Image:
    im = Image.new("RGBA", (64, 64))
    px = im.load()
    if px is None:
        raise RuntimeError("pixel access failed")
    mrt = hx("#6f6a7c")
    sh = hx("#7c7786")
    md1 = hx("#85808d")
    md2 = hx("#8d8894")
    hi = hx("#969199")
    for y in range(64):
        for x in range(64):
            px[x, y] = mrt
    for gy in range(8):
        for gx in range(8):
            ox = (gx * 8 + (4 if gy % 2 else 0) + ((gx * 5 + gy * 3) % 2)) % 64
            oy = (gy * 8 + ((gx * 3 + gy * 7) % 2)) % 64
            sw, sh_h = 7, 7
            body = md1 if ((gx * 3 + gy * 5) % 2 == 0) else md2
            for dy in range(sh_h):
                for dx in range(sw):
                    if (dy in (0, sh_h - 1)) and (dx in (0, sw - 1)):
                        continue
                    xp, yp = (ox + dx) % 64, (oy + dy) % 64
                    if dy == 0 and 1 <= dx <= 4:
                        c = hi
                    elif dy == sh_h - 1:
                        c = sh
                    else:
                        c = body
                    px[xp, yp] = c
    return im


def gen_snow_cobble() -> Image.Image:
    im = Image.new("RGBA", (64, 64))
    px = im.load()
    if px is None:
        raise RuntimeError("pixel access failed")
    slush_mid, slush_hi = hx("#c4cad6"), hx("#dde2e8")
    st_rim, st_mid, st_hi = hx("#a4acbe"), hx("#b4b0be"), hx("#d0ccd4")
    for y in range(64):
        for x in range(64):
            px[x, y] = slush_hi if (((x // 2) * 5 + (y // 2) * 7) % 5 == 0) else slush_mid
    for gy in range(8):
        for gx in range(8):
            if (gx * 3 + gy * 7) % 5 == 0:
                continue
            ox = (gx * 8 + (4 if gy % 2 else 0)) % 64
            oy = (gy * 8 + ((gx + gy) % 2)) % 64
            for dy in range(5):
                for dx in range(6):
                    if (dy in (0, 4)) and (dx in (0, 5)):
                        continue
                    xp, yp = (ox + dx) % 64, (oy + dy) % 64
                    px[xp, yp] = st_hi if (dy == 0 and 1 <= dx <= 3) else (st_rim if dy == 4 else st_mid)
    return im


def gen_quidditch_turf() -> Image.Image:
    im = Image.new("RGBA", (64, 64))
    px = im.load()
    if px is None:
        raise RuntimeError("pixel access failed")
    for y in range(64):
        for x in range(64):
            band = (x // 16) % 2
            c = grass_weave_16(x, y)
            if band == 1 and c == G1:
                c = G2
            px[x, y] = c
    return im


def main() -> None:
    allowed = load_allowed_rgb()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    targets = [
        ("wz-v3-ter-flagstone-road", gen_flagstone_road()),
        ("wz-v3-ter-snow-cobble", gen_snow_cobble()),
        ("wz-v3-ter-quidditch-turf", gen_quidditch_turf()),
    ]
    with tempfile.TemporaryDirectory(prefix="f02-", dir=str(OUT_DIR)) as tmp_s:
        tmp = Path(tmp_s)
        staged: list[tuple[Path, Path]] = []
        for stem, im in targets:
            dl, adj = validate_terrain_64(im, stem, allowed)
            tp = tmp / f"{stem}.png"
            im.save(tp, optimize=True)
            staged.append((tp, OUT_DIR / f"{stem}.png"))
            print(f"[f02] {stem}: PASS dL={dl:.2f} adj={adj:.2f}")
        for tp, dst in staged:
            os.replace(tp, dst)


if __name__ == "__main__":
    main()
