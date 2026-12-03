#!/usr/bin/env python3
"""Worker F: Seamless Low-Contrast Regional Terrain Tiles (4 sprites).

Upgrades the 4 terrain tiles with organic Beodeul-style stone dressing and curved
coastal sea wavelets while strictly obeying `max_oklab_dl <= 20.0` & `max_adj_dl <= 3.2`:
  1. mc-prop-kr-pave-eupnae.png (32x32)
  2. mc-prop-kr-quay-stone.png  (32x32)
  3. mc-prop-kr-sea-water.png   (32x32)
  4. mc-prop-kr-hill-wall.png   (32x32)
"""
from __future__ import annotations

import math

from PIL import Image

from common import PB, h2, save_and_verify


def build_pave_eupnae() -> Image.Image:
    """32x32 seamless provincial cool-cement & aggregate sidewalk slabs."""
    im = Image.new("RGBA", (32, 32))
    px = im.load()
    # Irregular 16x8 & 8x8 interlocking provincial cement pavers using lane[0..5] + kawara[5]
    for y in range(32):
        row_idx = y // 8
        ly = y % 8
        stag = (row_idx * 6) % 16
        for x in range(32):
            sx = (x + stag) % 32
            slab_w = 10 if ((sx // 10 + row_idx) % 2 == 0) else 6
            lx = sx % slab_w
            n = h2(x, y, 101)
            if ly == 7 or lx == slab_w - 1:
                col = PB.c("lane", 0 if (ly == 7 and lx == slab_w - 1) else 1)
            elif ly == 0 and 1 <= lx <= slab_w - 3:
                col = PB.c("lane", 5 if n < 45 else 4)
            elif lx == 0 and 1 <= ly <= 5:
                col = PB.c("lane", 4)
            else:
                if n < 18:
                    col = PB.c("kawara", 5)
                elif n < 62:
                    col = PB.c("lane", 3)
                elif n < 85:
                    col = PB.c("lane", 4)
                else:
                    col = PB.c("lane", 2)
            px[x, y] = col
    return im


def build_quay_stone() -> Image.Image:
    """32x32 seamless waterfront dressed-granite quay apron."""
    im = Image.new("RGBA", (32, 32))
    px = im.load()
    for y in range(32):
        course = y // 8
        ly = y % 8
        stag = 8 if (course % 2 == 1) else 0
        for x in range(32):
            sx = (x + stag) % 32
            bx = sx // 16
            lx = sx % 16
            n = h2(x // 2, y // 2, 211)
            if ly == 7 or lx == 15:
                col = PB.c("lane", 1)
            elif lx in (2, 12) and ly == 3 and (course + bx) % 2 == 0:
                col = PB.c("lane", 1)
            elif ly == 0 and 1 <= lx <= 13:
                col = PB.c("lane", 4 if n < 65 else 5)
            elif lx == 0 and 1 <= ly <= 5:
                col = PB.c("lane", 4)
            else:
                if (course + bx) % 2 == 0:
                    col = PB.c("lane", 3 if n < 60 else (2 if n < 85 else 4))
                else:
                    col = PB.c("kawara", 5) if n < 30 else PB.c("lane", 2 if n < 78 else 3)
            px[x, y] = col
    return im


def build_sea_water() -> Image.Image:
    """32x32 seamless deep cobalt Korean harbor sea water with wide 3/4 horizontal swells."""
    im = Image.new("RGBA", (32, 32))
    px = im.load()
    # Wide horizontal-undulating swells (3/4 foreshortened: compressed in y, stretched in x)
    crests = [
        (3, 5, 11, 1),
        (7, 19, 27, -1),
        (11, 1, 8, 1),
        (15, 14, 22, 1),
        (19, 24, 31, -1),
        (23, 6, 15, -1),
        (27, 18, 25, 1),
        (31, 0, 5, -1),
    ]
    for y in range(32):
        ay = 2.0 * math.pi * y / 32.0
        for x in range(32):
            ax = 2.0 * math.pi * x / 32.0
            # Foreshortened 3/4 sea swell: 4 wave bands per 32px vertically, 1 gentle undulation horizontally
            swell = (
                0.62 * math.sin(4.0 * ay + 1.15 * math.sin(ax + 0.5))
                + 0.30 * math.cos(3.0 * ay - ax)
            )
            if swell > 0.42:
                col = PB.c("blue", 1)
            elif swell > 0.02:
                col = PB.c("glass", 1)
            elif swell > -0.42:
                col = PB.c("navy", 2)
            else:
                col = PB.c("navy", 1)
            px[x, y] = col

    # Carve delicate 1px curved horizontal wavelet highlights & trough accents
    for cy, x0, x1, bend in crests:
        mid = 0.5 * (x0 + x1)
        span = max(1.0, 0.5 * (x1 - x0))
        for x in range(x0, x1 + 1):
            t = (x - mid) / span
            dy = int(round(bend * (1.0 - t * t)))
            yy = (cy + dy) % 32
            xx = x % 32
            px[xx, yy] = PB.c("blue", 2 if abs(t) < 0.55 else 1)
            px[xx, (yy + 1) % 32] = PB.c("navy", 1)
    return im


def build_hill_wall() -> Image.Image:
    """32x32 seamless Busan hillside coursed rubble-granite retaining wall."""
    im = Image.new("RGBA", (32, 32))
    px = im.load()
    course_splits = [
        (0, 11, 21, 32),
        (5, 16, 27, 37),
        (2, 14, 23, 34),
        (8, 19, 29, 40),
    ]
    for y in range(32):
        c_idx = y // 8
        ly = y % 8
        splits = course_splits[c_idx]
        for x in range(32):
            in_joint_x = any((x - s) % 32 == 0 for s in splits[:-1])
            after_joint_x = any((x - s - 1) % 32 == 0 for s in splits[:-1])
            n = h2(x // 2, y // 2, 307 + c_idx * 13)
            if ly == 7 or in_joint_x:
                col = PB.c("tarmac", 1)
            elif ly == 0 and not after_joint_x:
                col = PB.c("tarmac", 4 if n < 60 else 5)
            elif after_joint_x and 1 <= ly <= 5:
                col = PB.c("tarmac", 4)
            elif ly == 6:
                col = PB.c("tarmac", 2)
            else:
                if n < 24:
                    col = PB.c("kawara", 2)
                elif n < 66:
                    col = PB.c("tarmac", 3)
                else:
                    col = PB.c("tarmac", 2)
            px[x, y] = col
    return im


def main() -> None:
    for fn, im in (
        ("mc-prop-kr-pave-eupnae.png", build_pave_eupnae()),
        ("mc-prop-kr-quay-stone.png", build_quay_stone()),
        ("mc-prop-kr-sea-water.png", build_sea_water()),
        ("mc-prop-kr-hill-wall.png", build_hill_wall()),
    ):
        save_and_verify(im, fn, terrain_low_contrast=True)
    print("Summary: 4/4 upgraded regional terrain tiles PASSED!")


if __name__ == "__main__":
    main()
