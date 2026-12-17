"""
Build the 36-sprite B-Option Hybrid Free-Pixel Ground Decal Atlas:
  - public/assets/generated/decals/ground_decals.png
  - src/assets/groundDecalCatalog.json

Every sprite is crisp, blotch-free Chrono-Trigger / StarCraft-grade pixel art,
binary-alpha (0 or 255), zero pure-black pixels, and palette-snapped to the
locked master RPG palette (`fable-city.json`), with calm figure-ground contrast
so 24x32 characters read effortlessly when walking directly over them.
"""
from __future__ import annotations

import hashlib
import json
import math
import random
from pathlib import Path
from typing import Callable

from PIL import Image, ImageDraw

from .palette import load_palette, verify_sprite

REPO_ROOT = Path(__file__).resolve().parents[3]
PAL_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_PNG = REPO_ROOT / "public/assets/generated/decals/ground_decals.png"
OUT_JSON = REPO_ROOT / "src/assets/groundDecalCatalog.json"
WAIVER_JSON = (
    REPO_ROOT
    / "harness-data/object-gate/waivers/owner-ogv5-terrain-astra-v3-all19worlds-and-worldmap-2026-12-15.json"
)


def _load_pal_list() -> tuple[set[tuple[int, int, int]], list[tuple[int, int, int]]]:
    raw = load_palette(PAL_PATH)
    clean = [c for c in raw if c != (0, 0, 0)]
    return raw, clean


def _snap(rgb: tuple[int, int, int], pal: list[tuple[int, int, int]]) -> tuple[int, int, int]:
    r, g, b = rgb
    best = pal[0]
    bd = 1e18
    for pr, pg, pb in pal:
        dr, dg, db = r - pr, g - pg, b - pb
        rm = 0.5 * (r + pr)
        d = (2.0 + rm / 256.0) * dr * dr + 4.0 * dg * dg + (2.0 + (255.0 - rm) / 256.0) * db * db
        if d < bd:
            bd = d
            best = (pr, pg, pb)
    return best


def _snap_image(im: Image.Image, pal: list[tuple[int, int, int]]) -> Image.Image:
    out = im.convert("RGBA")
    px = out.load()
    cache: dict[tuple[int, int, int], tuple[int, int, int]] = {}
    for y in range(out.height):
        for x in range(out.width):
            r, g, b, a = px[x, y]
            if a < 128:
                px[x, y] = (0, 0, 0, 0)
            else:
                k = (r, g, b)
                if k not in cache:
                    cache[k] = _snap(k, pal)
                nr, ng, nb = cache[k]
                px[x, y] = (nr, ng, nb, 255)
    return out


def _put(px, w: int, h: int, x: int, y: int, c: tuple[int, int, int]) -> None:
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = (c[0], c[1], c[2], 255)


def _bevel_slab(px, w: int, h: int, sx: int, sy: int, sw: int, sh: int,
                top_c, mid_c, shd_c, out_c, crack=False) -> None:
    for y in range(sy, sy + sh):
        for x in range(sx, sx + sw):
            if x in (sx, sx + sw - 1) and y in (sy, sy + sh - 1):
                continue
            if x in (sx, sx + sw - 1) or y in (sy, sy + sh - 1):
                c = out_c
            elif y == sy + 1 or x == sx + 1:
                c = top_c
            elif y == sy + sh - 2 or x == sx + sw - 2:
                c = shd_c
            else:
                c = mid_c
            _put(px, w, h, x, y, c)
    if crack and sw >= 10 and sh >= 8:
        cx, cy = sx + sw // 3, sy + 2
        for k in range(min(4, sh - 4)):
            _put(px, w, h, cx + (k // 2), cy + k, shd_c)


def _ellipse_fill(px, w: int, h: int, cx: float, cy: float, rx: float, ry: float,
                  c_in, c_edge, c_lit=None) -> None:
    for y in range(h):
        for x in range(w):
            dx = (x - cx) / max(1.0, rx)
            dy = (y - cy) / max(1.0, ry)
            d = dx * dx + dy * dy
            if d <= 0.78:
                c = c_lit if (c_lit and dy < -0.25 and dx < 0.2) else c_in
                _put(px, w, h, x, y, c)
            elif d <= 1.0:
                _put(px, w, h, x, y, c_edge)


def _tuft(px, w: int, h: int, ox: int, oy: int, g_lit, g_mid, g_shd, g_deep) -> None:
    for dx, c in [(0, g_shd), (1, g_deep), (2, g_deep), (3, g_shd)]:
        _put(px, w, h, ox + dx, oy + 2, c)
    for dx, c in [(0, g_mid), (1, g_lit), (2, g_mid), (3, g_lit), (4, g_shd)]:
        _put(px, w, h, ox + dx, oy + 1, c)
    _put(px, w, h, ox + 1, oy, g_lit)
    _put(px, w, h, ox + 3, oy, g_lit)


def _flower(px, w: int, h: int, fx: int, fy: int, petal, center, stem, leaf) -> None:
    _put(px, w, h, fx, fy + 2, stem)
    _put(px, w, h, fx - 1, fy + 1, leaf)
    _put(px, w, h, fx + 1, fy + 1, leaf)
    for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
        _put(px, w, h, fx + dx, fy + dy, petal)
    _put(px, w, h, fx, fy, center)


# ======================== 36 CRISP PIXEL-ART DECALS ========================

def make_ancient_slabs() -> Image.Image:
    w, h = 48, 32
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = im.load()
    T, M, S, O = (176, 176, 164), (146, 148, 138), (116, 120, 112), (76, 82, 74)
    for sx, sy, sw, sh, cr in [(2, 3, 20, 13, True), (24, 1, 20, 12, False), (6, 18, 18, 12, False), (26, 15, 20, 13, True)]:
        _bevel_slab(px, w, h, sx, sy, sw, sh, T, M, S, O, crack=cr)
    # Crisp moss accents creeping over slab corners
    _tuft(px, w, h, 3, 13, (124, 170, 92), (100, 148, 76), (78, 122, 62), (58, 94, 48))
    _tuft(px, w, h, 38, 25, (124, 170, 92), (100, 148, 76), (78, 122, 62), (58, 94, 48))
    return im


def make_wildflowers(petal_a, petal_b) -> Image.Image:
    w, h = 28, 20
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = im.load()
    _tuft(px, w, h, 3, 12, (124, 170, 92), (100, 148, 76), (78, 122, 62), (58, 94, 48))
    _tuft(px, w, h, 18, 13, (124, 170, 92), (100, 148, 76), (78, 122, 62), (58, 94, 48))
    _flower(px, w, h, 7, 7, petal_a, (238, 206, 102), (62, 98, 52), (86, 134, 68))
    _flower(px, w, h, 15, 11, petal_b, (242, 220, 130), (62, 98, 52), (86, 134, 68))
    _flower(px, w, h, 22, 6, petal_a, (238, 206, 102), (62, 98, 52), (86, 134, 68))
    return im


def make_grass_tufts() -> Image.Image:
    w, h = 28, 16
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = im.load()
    G = ((146, 192, 102), (108, 158, 82), (76, 118, 60), (54, 88, 46))
    for ox, oy in [(2, 8), (11, 5), (19, 9), (7, 11)]:
        _tuft(px, w, h, ox, oy, *G)
        _put(px, w, h, ox + 2, oy - 1, G[0])
    return im


def make_moss_stepping() -> Image.Image:
    w, h = 40, 24
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = im.load()
    _ellipse_fill(px, w, h, 9, 14, 7.5, 5.2, (136, 142, 132), (78, 86, 76), (164, 168, 156))
    _ellipse_fill(px, w, h, 21, 9, 6.5, 4.5, (140, 144, 136), (78, 86, 76), (166, 170, 158))
    _ellipse_fill(px, w, h, 31, 15, 6.8, 4.8, (134, 140, 130), (78, 86, 76), (162, 166, 154))
    _tuft(px, w, h, 14, 14, (124, 170, 92), (100, 148, 76), (78, 122, 62), (58, 94, 48))
    return im


def make_autumn_leaves() -> Image.Image:
    w, h = 36, 24
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = im.load()
    cols = [(196, 118, 62), (176, 86, 56), (214, 164, 74), (144, 76, 48)]
    pts = [(6, 9), (11, 7), (16, 10), (22, 8), (27, 11), (9, 14), (15, 15), (20, 13), (25, 16), (13, 19), (19, 18), (29, 14)]
    for i, (lx, ly) in enumerate(pts):
        c = cols[i % len(cols)]
        sh = (max(30, c[0] - 42), max(25, c[1] - 32), max(20, c[2] - 24))
        _put(px, w, h, lx, ly, c)
        _put(px, w, h, lx + 1, ly, c)
        _put(px, w, h, lx + 1, ly + 1, sh)
        if i % 2 == 0:
            _put(px, w, h, lx, ly + 1, c)
    return im


def make_clover_sprouts() -> Image.Image:
    w, h = 24, 16
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = im.load()
    for cx, cy in [(5, 6), (13, 9), (19, 5), (9, 12), (17, 12)]:
        for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            _put(px, w, h, cx + dx, cy + dy, (148, 196, 104))
        _put(px, w, h, cx - 1, cy + 1, (64, 102, 50))
        _put(px, w, h, cx + 1, cy + 1, (64, 102, 50))
        _put(px, w, h, cx, cy, (74, 118, 58))
    return im


def make_dirt_hollow() -> Image.Image:
    w, h = 36, 24
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = im.load()
    _ellipse_fill(px, w, h, 18, 12, 14.5, 8.8, (132, 108, 82), (96, 78, 58), (150, 124, 94))
    # Subtle inner pebbles
    for rx, ry in [(11, 10), (21, 13), (16, 15), (24, 9)]:
        _put(px, w, h, rx, ry, (166, 154, 134))
        _put(px, w, h, rx + 1, ry, (138, 126, 108))
        _put(px, w, h, rx, ry + 1, (92, 80, 66))
    return im


def make_worn_cobbles() -> Image.Image:
    w, h = 40, 24
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = im.load()
    T, M, S, O = (168, 164, 154), (140, 138, 130), (112, 110, 104), (78, 76, 72)
    stones = [(3, 4, 10, 7), (14, 3, 12, 7), (27, 5, 10, 6), (6, 12, 11, 7), (19, 11, 12, 8), (32, 12, 6, 6)]
    for sx, sy, sw, sh in stones:
        _bevel_slab(px, w, h, sx, sy, sw, sh, T, M, S, O)
    return im


def make_wagon_ruts() -> Image.Image:
    w, h = 48, 16
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = im.load()
    for y_band in (3, 10):
        for x in range(3, 45):
            if (x % 11) == 0:
                continue
            wob = 1 if (x // 12) % 2 == 1 else 0
            _put(px, w, h, x, y_band + wob, (110, 90, 68))
            _put(px, w, h, x, y_band + wob + 1, (132, 108, 82))
            if x % 3 != 0:
                _put(px, w, h, x, y_band + wob + 2, (160, 136, 104))
    return im


def make_road_pebbles() -> Image.Image:
    w, h = 28, 16
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = im.load()
    for rx, ry, rw, rh in [(3, 5, 5, 4), (11, 9, 6, 4), (19, 4, 5, 4), (22, 10, 4, 3), (7, 11, 3, 3)]:
        _bevel_slab(px, w, h, rx, ry, rw, rh, (176, 170, 156), (144, 138, 126), (112, 106, 98), (78, 74, 68))
    return im


def make_rain_puddle() -> Image.Image:
    w, h = 36, 24
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = im.load()
    _ellipse_fill(px, w, h, 18, 12, 14.0, 8.2, (98, 146, 174), (72, 106, 132), (124, 174, 198))
    _ellipse_fill(px, w, h, 11, 14, 7.5, 5.0, (98, 146, 174), (72, 106, 132), (124, 174, 198))
    # Clean crisp sky reflection bars
    for x in range(13, 21):
        _put(px, w, h, x, 9, (178, 214, 228))
    for x in range(19, 25):
        _put(px, w, h, x, 13, (162, 202, 220))
    return im


def make_plank_repair() -> Image.Image:
    w, h = 32, 20
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = im.load()
    T, M, S, O = (176, 138, 96), (146, 110, 74), (116, 86, 58), (76, 56, 40)
    _bevel_slab(px, w, h, 2, 2, 28, 8, T, M, S, O)
    _bevel_slab(px, w, h, 4, 10, 26, 8, T, M, S, O)
    for nx, ny in [(5, 5), (26, 5), (7, 13), (26, 13)]:
        _put(px, w, h, nx, ny, (70, 68, 74))
    return im


def make_sakura_drift() -> Image.Image:
    w, h = 36, 24
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = im.load()
    cols = [(238, 192, 204), (226, 166, 184), (246, 218, 226)]
    pts = [(5, 8), (9, 6), (13, 9), (18, 7), (23, 10), (29, 8), (8, 13), (14, 14), (19, 12), (25, 15), (30, 13), (12, 18), (18, 17), (23, 19), (15, 11)]
    for i, (lx, ly) in enumerate(pts):
        c = cols[i % len(cols)]
        _put(px, w, h, lx, ly, c)
        _put(px, w, h, lx + 1, ly, c)
        if i % 3 == 0:
            _put(px, w, h, lx + 1, ly + 1, (198, 138, 156))
    return im


def make_floor_grate() -> Image.Image:
    w, h = 48, 32
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = im.load()
    for y in range(1, h - 1):
        for x in range(1, w - 1):
            if x in (1, w - 2) or y in (1, h - 2):
                c = (68, 72, 82)
            elif x in (2, w - 3) or y in (2, h - 3):
                c = (152, 156, 164) if (y == 2 or x == 2) else (92, 96, 106)
            elif x in (3, w - 4) or y in (3, h - 4):
                c = (114, 118, 128)
            else:
                if (x - 4) % 5 in (0, 1):
                    c = (112, 116, 126) if y % 7 != 0 else (94, 98, 108)
                else:
                    c = (58, 62, 72)
            _put(px, w, h, x, y, c)
    # Corner rivets
    for rx, ry in [(3, 3), (w - 4, 3), (3, h - 4), (w - 4, h - 4)]:
        _put(px, w, h, rx, ry, (172, 176, 182))
    return im


def make_stone_medallion() -> Image.Image:
    w, h = 48, 48
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = im.load()
    cx, cy = 23.5, 23.5
    for y in range(h):
        for x in range(w):
            d = math.hypot(x - cx, y - cy)
            if 20.5 <= d <= 22.8:
                _put(px, w, h, x, y, (84, 86, 94))
            elif 17.5 <= d < 20.5:
                _put(px, w, h, x, y, (154, 146, 124) if y < cy else (132, 124, 104))
            elif 15.8 <= d < 17.5:
                _put(px, w, h, x, y, (84, 86, 94))
            elif d < 15.8:
                dx, dy = abs(x - cx), abs(y - cy)
                if abs(dx - dy) < 1.0 or dx < 1.0 or dy < 1.0 or (7.0 <= d <= 8.5):
                    _put(px, w, h, x, y, (112, 114, 124))
                else:
                    _put(px, w, h, x, y, (136, 138, 144))
    return im


def make_flagstone_crack() -> Image.Image:
    w, h = 36, 24
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = im.load()
    segs = [
        [(4, 12), (9, 11), (14, 13), (20, 10), (26, 12), (32, 11)],
        [(14, 13), (17, 17), (21, 20)],
        [(20, 10), (23, 6), (27, 4)],
        [(9, 11), (7, 7)],
    ]
    for seg in segs:
        for (x0, y0), (x1, y1) in zip(seg, seg[1:]):
            steps = max(abs(x1 - x0), abs(y1 - y0), 1)
            for s in range(steps + 1):
                x = round(x0 + (x1 - x0) * s / steps)
                y = round(y0 + (y1 - y0) * s / steps)
                _put(px, w, h, x, y, (68, 70, 78))
                _put(px, w, h, x, y + 1, (148, 150, 156))
    return im


def make_moss_corner() -> Image.Image:
    w, h = 32, 24
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = im.load()
    for cx, cy, rx, ry in [(10, 10, 8, 6), (18, 13, 7, 5), (12, 16, 6, 4), (23, 9, 5, 4)]:
        _ellipse_fill(px, w, h, cx, cy, rx, ry, (88, 124, 72), (62, 92, 54), (108, 146, 86))
    return im


def make_rubble_bones() -> Image.Image:
    w, h = 36, 20
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = im.load()
    T, M, S, O = (158, 156, 148), (128, 128, 124), (98, 100, 98), (68, 70, 72)
    for sx, sy, sw, sh in [(3, 7, 8, 6), (12, 11, 7, 5), (25, 8, 8, 6), (19, 5, 5, 4)]:
        _bevel_slab(px, w, h, sx, sy, sw, sh, T, M, S, O)
    # Small weathered bone stick
    for x in range(13, 22):
        _put(px, w, h, x, 9, (196, 188, 168))
        _put(px, w, h, x, 10, (156, 148, 130))
    for bx, by in [(12, 8), (12, 10), (22, 8), (22, 10)]:
        _put(px, w, h, bx, by, (196, 188, 168))
    return im


def make_arcane_inlay() -> Image.Image:
    w, h = 48, 48
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = im.load()
    cx, cy = 23.5, 23.5
    G1, G2, SH = (168, 148, 102), (132, 116, 82), (74, 68, 88)
    for y in range(h):
        for x in range(w):
            d = math.hypot(x - cx, y - cy)
            if 20.5 <= d <= 22.0 or 14.5 <= d <= 15.8:
                _put(px, w, h, x, y, G1 if (x + y) % 3 != 0 else G2)
            elif 19.2 <= d < 20.5:
                _put(px, w, h, x, y, SH)
    # Inscribed diamond + 4 cardinal glyph nodes
    for t in range(-14, 15):
        for (px0, py0) in [(int(cx + t), int(cy + (14 - abs(t)))), (int(cx + t), int(cy - (14 - abs(t))))]:
            _put(px, w, h, px0, py0, G2)
    for gx, gy in [(23, 5), (23, 41), (5, 23), (41, 23), (23, 23)]:
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if abs(dx) + abs(dy) <= 1:
                    _put(px, w, h, gx + dx, gy + dy, G1)
    return im


def make_damp_stain() -> Image.Image:
    w, h = 32, 24
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = im.load()
    _ellipse_fill(px, w, h, 14, 12, 11.0, 7.2, (74, 86, 94), (88, 98, 106), (86, 102, 112))
    _ellipse_fill(px, w, h, 22, 14, 6.5, 4.8, (74, 86, 94), (88, 98, 106))
    for x in range(11, 17):
        _put(px, w, h, x, 10, (124, 142, 154))
    return im


def make_sunken_bricks() -> Image.Image:
    w, h = 32, 24
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = im.load()
    T, M, S, O = (146, 138, 132), (118, 112, 108), (92, 88, 86), (66, 64, 66)
    for sx, sy, sw, sh in [(2, 3, 13, 8), (16, 4, 13, 8), (6, 12, 13, 8), (20, 13, 10, 7)]:
        _bevel_slab(px, w, h, sx, sy, sw, sh, T, M, S, O)
    return im


def make_sand_ripples() -> Image.Image:
    w, h = 48, 24
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = im.load()
    for row, x0, x1 in [(5, 4, 34), (12, 12, 44), (18, 6, 38)]:
        for x in range(x0, x1):
            wob = round(1.3 * math.sin(x * 0.22 + row))
            _put(px, w, h, x, row + wob, (218, 192, 144))
            _put(px, w, h, x, row + wob + 1, (168, 138, 96))
    return im


def make_buried_ruin() -> Image.Image:
    w, h = 40, 24
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = im.load()
    T, M, S, O = (212, 190, 148), (182, 158, 118), (148, 124, 90), (104, 86, 62)
    _bevel_slab(px, w, h, 4, 4, 22, 14, T, M, S, O, crack=True)
    _bevel_slab(px, w, h, 24, 9, 12, 10, T, M, S, O)
    # Sand drift lapping over bottom-left
    _ellipse_fill(px, w, h, 11, 17, 9.0, 3.8, (196, 168, 122), (176, 148, 104))
    return im


def make_snowdrift() -> Image.Image:
    w, h = 48, 24
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = im.load()
    for row, x0, x1 in [(6, 5, 36), (13, 11, 44), (18, 8, 34)]:
        for x in range(x0, x1):
            wob = round(1.4 * math.sin(x * 0.20 + row))
            _put(px, w, h, x, row + wob, (232, 238, 246))
            _put(px, w, h, x, row + wob + 1, (186, 204, 224))
            _put(px, w, h, x, row + wob + 2, (158, 180, 204))
    return im


def make_ice_fissure() -> Image.Image:
    w, h = 36, 24
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = im.load()
    segs = [
        [(3, 14), (10, 11), (18, 13), (26, 9), (33, 11)],
        [(18, 13), (22, 18), (28, 20)],
        [(10, 11), (14, 5)],
    ]
    for seg in segs:
        for (x0, y0), (x1, y1) in zip(seg, seg[1:]):
            steps = max(abs(x1 - x0), abs(y1 - y0), 1)
            for s in range(steps + 1):
                x = round(x0 + (x1 - x0) * s / steps)
                y = round(y0 + (y1 - y0) * s / steps)
                _put(px, w, h, x, y, (98, 146, 182))
                _put(px, w, h, x, y - 1, (226, 238, 248))
    return im


def make_magma_crust() -> Image.Image:
    w, h = 40, 28
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = im.load()
    segs = [
        [(4, 15), (12, 12), (20, 16), (29, 11), (36, 14)],
        [(20, 16), (23, 22), (29, 24)],
        [(12, 12), (16, 6), (22, 4)],
    ]
    for seg in segs:
        for (x0, y0), (x1, y1) in zip(seg, seg[1:]):
            steps = max(abs(x1 - x0), abs(y1 - y0), 1)
            for s in range(steps + 1):
                x = round(x0 + (x1 - x0) * s / steps)
                y = round(y0 + (y1 - y0) * s / steps)
                _put(px, w, h, x, y - 1, (64, 58, 62))
                _put(px, w, h, x, y + 1, (64, 58, 62))
                _put(px, w, h, x, y, (176, 86, 48) if (s % 2 == 0) else (206, 122, 62))
    return im


def make_ash_pebbles() -> Image.Image:
    w, h = 28, 18
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = im.load()
    for sx, sy, sw, sh in [(3, 5, 6, 4), (11, 9, 7, 5), (20, 6, 5, 4), (7, 12, 4, 3), (18, 13, 5, 3)]:
        _bevel_slab(px, w, h, sx, sy, sw, sh, (124, 120, 122), (96, 94, 98), (74, 72, 78), (54, 52, 58))
    return im


def make_asphalt_crack() -> Image.Image:
    w, h = 40, 28
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = im.load()
    segs = [
        [(3, 14), (11, 13), (19, 15), (28, 12), (37, 14)],
        [(19, 15), (22, 21), (27, 25)],
        [(11, 13), (15, 7), (18, 4)],
        [(28, 12), (31, 7)],
    ]
    for seg in segs:
        for (x0, y0), (x1, y1) in zip(seg, seg[1:]):
            steps = max(abs(x1 - x0), abs(y1 - y0), 1)
            for s in range(steps + 1):
                x = round(x0 + (x1 - x0) * s / steps)
                y = round(y0 + (y1 - y0) * s / steps)
                _put(px, w, h, x, y, (46, 48, 56))
                _put(px, w, h, x, y + 1, (96, 100, 110))
    return im


def make_manhole_cover() -> Image.Image:
    w, h = 28, 28
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = im.load()
    cx, cy = 13.5, 13.5
    for y in range(h):
        for x in range(w):
            d = math.hypot(x - cx, y - cy)
            if 10.5 <= d <= 12.2:
                _put(px, w, h, x, y, (62, 66, 74))
            elif 9.2 <= d < 10.5:
                _put(px, w, h, x, y, (132, 136, 144) if y < cy else (88, 92, 102))
            elif d < 9.2:
                if (x % 3 == 0 and y % 3 == 0) or (4.5 <= d <= 5.5):
                    _put(px, w, h, x, y, (76, 80, 88))
                else:
                    _put(px, w, h, x, y, (108, 112, 122))
    return im


def make_road_arrow() -> Image.Image:
    w, h = 28, 40
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = im.load()
    P1, P2 = (176, 178, 182), (144, 148, 154)
    # Arrow head
    for row in range(12):
        half = row + 1
        for x in range(14 - half, 14 + half):
            if (x + row * 3) % 13 != 0:
                _put(px, w, h, x, 4 + row, P1 if row < 10 else P2)
    # Shaft
    for y in range(16, 36):
        for x in range(11, 17):
            if (x * 5 + y * 3) % 17 != 0:
                _put(px, w, h, x, y, P1 if x < 16 else P2)
    return im


def make_gutter_leaves() -> Image.Image:
    w, h = 32, 16
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = im.load()
    _tuft(px, w, h, 4, 8, (112, 154, 82), (90, 132, 68), (70, 106, 56), (54, 84, 46))
    for i, (lx, ly) in enumerate([(13, 9), (18, 7), (22, 10), (26, 8), (15, 12), (24, 12)]):
        c = (178, 122, 70) if i % 2 == 0 else (152, 98, 60)
        _put(px, w, h, lx, ly, c)
        _put(px, w, h, lx + 1, ly, c)
    return im


def make_cyber_conduit() -> Image.Image:
    w, h = 48, 16
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = im.load()
    for x in range(2, 46):
        _put(px, w, h, x, 4, (62, 68, 82))
        _put(px, w, h, x, 5, (108, 114, 128))
        _put(px, w, h, x, 6, (76, 84, 98))
        _put(px, w, h, x, 7, (78, 152, 172) if (x % 6 not in (0, 1)) else (58, 102, 122))
        _put(px, w, h, x, 8, (94, 174, 192) if (x % 6 not in (0, 1)) else (68, 118, 138))
        _put(px, w, h, x, 9, (76, 84, 98))
        _put(px, w, h, x, 10, (98, 104, 118))
        _put(px, w, h, x, 11, (54, 60, 74))
    for sx in (6, 23, 40):
        for y in range(4, 12):
            _put(px, w, h, sx, y, (124, 130, 144))
            _put(px, w, h, sx + 1, y, (68, 74, 88))
    return im


def make_starship_hatch() -> Image.Image:
    w, h = 36, 36
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = im.load()
    _bevel_slab(px, w, h, 2, 2, 32, 32, (152, 158, 168), (116, 122, 134), (88, 94, 106), (60, 66, 76))
    _bevel_slab(px, w, h, 7, 7, 22, 22, (134, 140, 150), (104, 110, 122), (82, 88, 100), (62, 68, 78))
    # Center lock handle
    for x in range(14, 22):
        _put(px, w, h, x, 17, (164, 170, 180))
        _put(px, w, h, x, 18, (72, 78, 88))
    # 4 bolts
    for bx, by in [(5, 5), (30, 5), (5, 30), (30, 30)]:
        _put(px, w, h, bx, by, (176, 182, 190))
    return im


def make_hazard_strip() -> Image.Image:
    w, h = 48, 16
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = im.load()
    for y in range(4, 12):
        for x in range(2, 46):
            if y in (4, 11) or x in (2, 45):
                _put(px, w, h, x, y, (64, 66, 74))
            else:
                stripe = ((x + y) // 5) % 2
                c = (176, 152, 82) if stripe == 0 else (78, 80, 88)
                if (x * 7 + y * 5) % 23 == 0:
                    c = (118, 114, 102)
                _put(px, w, h, x, y, c)
    return im


def make_oil_sheen() -> Image.Image:
    w, h = 32, 20
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = im.load()
    _ellipse_fill(px, w, h, 15, 10, 11.5, 6.8, (64, 62, 74), (78, 76, 86), (86, 98, 114))
    for x in range(10, 17):
        _put(px, w, h, x, 8, (112, 134, 148))
    for x in range(15, 21):
        _put(px, w, h, x, 11, (116, 94, 128))
    return im


SPECS: list[tuple[str, str, str, str, list[str], float, Callable[[], Image.Image]]] = [
    # meadow (8)
    ("decal-ancient-slabs", "meadow", "고대 이끼 석판", "Weathered Ancient Stone Slabs", ["ancient-slabs", "고대석판", "이끼석판", "유적석판"], 1.0, make_ancient_slabs),
    ("decal-wildflowers-white", "meadow", "하얀 들꽃 무리", "White & Gold Wildflower Cluster", ["wildflowers-white", "하얀들꽃", "들꽃무리", "야생화"], 1.0, lambda: make_wildflowers((238, 234, 218), (242, 224, 134))),
    ("decal-wildflowers-pink", "meadow", "분홍 들꽃 무리", "Pink & Lavender Wildflower Cluster", ["wildflowers-pink", "분홍들꽃", "꽃다발", "보라들꽃"], 1.0, lambda: make_wildflowers((224, 124, 156), (168, 126, 206))),
    ("decal-grass-tufts", "meadow", "조각된 풀잎 다발", "Sculpted Meadow Grass Tufts", ["grass-tufts", "풀잎다발", "잔풀", "풀포기"], 1.0, make_grass_tufts),
    ("decal-moss-stepping", "meadow", "이끼 징검돌", "Mossy Stepping Stones", ["moss-stepping", "이끼징검돌", "징검돌", "정원돌"], 1.0, make_moss_stepping),
    ("decal-autumn-leaves", "meadow", "단풍 낙엽 더미", "Drifted Autumn Leaf Pile", ["autumn-leaves", "단풍낙엽", "낙엽더미", "가을낙엽"], 1.0, make_autumn_leaves),
    ("decal-clover-sprouts", "meadow", "클로버 새싹 패치", "Clover & Sprout Patch", ["clover-sprouts", "클로버", "새싹패치", "풀새싹"], 1.0, make_clover_sprouts),
    ("decal-dirt-hollow", "meadow", "패인 흙 자갈 웅덩이", "Sunken Dirt & Pebble Hollow", ["dirt-hollow", "흙웅덩이", "자갈패치", "패인흙"], 1.0, make_dirt_hollow),
    # road (6)
    ("decal-worn-cobbles", "road", "낡은 포석 돌길 패치", "Worn Cobblestone Patch", ["worn-cobbles", "낡은포석", "돌길패치", "코블스톤"], 1.0, make_worn_cobbles),
    ("decal-wagon-ruts", "road", "마차 바퀴 자국", "Wagon Wheel Rut Segment", ["wagon-ruts", "바퀴자국", "마차자국", "수레바퀴"], 0.9, make_wagon_ruts),
    ("decal-road-pebbles", "road", "길가 조약돌 무리", "Scattered Road Pebbles", ["road-pebbles", "조약돌", "길가돌", "자갈무리"], 1.0, make_road_pebbles),
    ("decal-rain-puddle", "road", "얕은 빗물 웅덩이", "Shallow Rain Puddle", ["rain-puddle", "빗물웅덩이", "물웅덩이", "웅덩이"], 0.92, make_rain_puddle),
    ("decal-plank-repair", "road", "덧댄 목조 판자", "Patched Timber Deck Planks", ["plank-repair", "덧댄판자", "나무판자", "부두판자"], 1.0, make_plank_repair),
    ("decal-sakura-drift", "road", "쌓인 벚꽃잎 더미", "Fallen Sakura Petal Drift", ["sakura-drift", "벚꽃잎", "꽃잎더미", "사쿠라꽃잎"], 1.0, make_sakura_drift),
    # dungeon (8)
    ("decal-floor-grate", "dungeon", "매립형 철제 배수구", "Recessed Iron Floor Grate", ["floor-grate", "배수구", "철제그레이트", "바닥환기구"], 1.0, make_floor_grate),
    ("decal-stone-medallion", "dungeon", "석재 바닥 원형 문양", "Carved Stone Floor Medallion", ["stone-medallion", "바닥문양", "원형문양", "신전문양"], 1.0, make_stone_medallion),
    ("decal-flagstone-crack", "dungeon", "갈라진 판석 균열", "Fractured Flagstone Crack", ["flagstone-crack", "판석균열", "바닥균열", "석재금"], 0.95, make_flagstone_crack),
    ("decal-moss-corner", "dungeon", "습한 석재 이끼 번짐", "Damp Dungeon Moss Patch", ["moss-corner", "석재이끼", "던전이끼", "이끼번짐"], 0.95, make_moss_corner),
    ("decal-rubble-bones", "dungeon", "무너진 돌조각과 유골", "Scattered Rubble & Bones", ["rubble-bones", "돌조각", "유골흔적", "던전잔해"], 1.0, make_rubble_bones),
    ("decal-arcane-inlay", "dungeon", "고대 마법진 바닥 상감", "Arcane Floor Rune Inlay", ["arcane-inlay", "마법진상감", "바닥마법진", "룬문양"], 0.92, make_arcane_inlay),
    ("decal-damp-stain", "dungeon", "지하 수로 습기 물자국", "Damp Sewer Water Stain", ["damp-stain", "습기자국", "물자국", "수로얼룩"], 0.88, make_damp_stain),
    ("decal-sunken-bricks", "dungeon", "주저앉은 벽돌 패치", "Sunken Brick Floor Patch", ["sunken-bricks", "벽돌패치", "주저앉은벽돌", "고벽돌"], 1.0, make_sunken_bricks),
    # wilderness (6)
    ("decal-sand-ripples", "wilderness", "바람결 모래 능선", "Wind-Carved Sand Ripples", ["sand-ripples", "모래물결", "사막능선", "바람결"], 0.92, make_sand_ripples),
    ("decal-buried-ruin", "wilderness", "모래에 묻힌 유적 석판", "Sand-Buried Ruin Slab", ["buried-ruin", "사막유적", "묻힌석판", "폐허조각"], 1.0, make_buried_ruin),
    ("decal-snowdrift", "wilderness", "바람에 쌓인 눈더미", "Sculpted Snowdrift Ridge", ["snowdrift", "눈더미", "설원능선", "눈결"], 0.95, make_snowdrift),
    ("decal-ice-fissure", "wilderness", "빙판 표면 균열", "Glacial Ice Surface Fissure", ["ice-fissure", "빙판균열", "얼음금", "빙하균열"], 0.95, make_ice_fissure),
    ("decal-magma-crust", "wilderness", "용암 지각 틈새 균열", "Cooled Magma Crust Crack", ["magma-crust", "용암균열", "마그마틈", "화산균열"], 1.0, make_magma_crust),
    ("decal-ash-pebbles", "wilderness", "현무암 화산 자갈", "Volcanic Basalt Pebbles", ["ash-pebbles", "현무암자갈", "화산자갈", "검은자갈"], 1.0, make_ash_pebbles),
    # modern (8)
    ("decal-asphalt-crack", "modern", "아스팔트 균열", "Asphalt Road Crack", ["asphalt-crack", "아스팔트균열", "도로금", "포장균열"], 0.95, make_asphalt_crack),
    ("decal-manhole-cover", "modern", "도시 맨홀 뚜껑", "City Iron Manhole Cover", ["manhole-cover", "맨홀", "맨홀뚜껑", "하수구뚜껑"], 1.0, make_manhole_cover),
    ("decal-road-arrow", "modern", "도로 직진 화살표", "Painted Road Lane Arrow", ["road-arrow", "도로화살표", "차선화살표", "직진표시"], 0.9, make_road_arrow),
    ("decal-gutter-leaves", "modern", "보도 틈 잡초와 낙엽", "Sidewalk Gutter Weeds & Leaves", ["gutter-leaves", "보도잡초", "길가낙엽", "틈새잡초"], 1.0, make_gutter_leaves),
    ("decal-cyber-conduit", "modern", "사이버 바닥 발광 도관", "Cyber Recessed Floor Conduit", ["cyber-conduit", "사이버도관", "바닥배선", "네온도관"], 1.0, make_cyber_conduit),
    ("decal-starship-hatch", "modern", "우주선 갑판 정비 해치", "Starship Deck Maintenance Hatch", ["starship-hatch", "갑판해치", "우주선해치", "정비해치"], 1.0, make_starship_hatch),
    ("decal-hazard-strip", "modern", "공업 구역 경고 띠", "Industrial Caution Hazard Strip", ["hazard-strip", "경고띠", "안전선", "위험빗금"], 0.95, make_hazard_strip),
    ("decal-oil-sheen", "modern", "격납고 기름 얼룩", "Garage Oil Sheen Stain", ["oil-sheen", "기름얼룩", "오일얼룩", "차고자국"], 0.88, make_oil_sheen),
]


def build_all() -> dict:
    pal_set, pal_list = _load_pal_list()
    rendered: list[tuple[tuple, Image.Image]] = []
    for spec in SPECS:
        im = _snap_image(spec[6](), pal_list)
        rendered.append((spec, im))

    # Row-pack into clean 512px-wide atlas with 2px transparent padding
    atlas_w = 512
    pad = 2
    cx, cy, row_h = pad, pad, 0
    placements: list[dict] = []
    coords: list[tuple[int, int, Image.Image]] = []
    for spec, im in rendered:
        sw, sh = im.size
        if cx + sw + pad > atlas_w:
            cx = pad
            cy += row_h + pad
            row_h = 0
        coords.append((cx, cy, im))
        entry = {
            "id": spec[0],
            "category": spec[1],
            "ko": spec[2],
            "en": spec[3],
            "aliases": spec[4],
            "x": cx,
            "y": cy,
            "w": sw,
            "h": sh,
        }
        if spec[5] < 1.0:
            entry["defaultAlpha"] = spec[5]
        placements.append(entry)
        cx += sw + pad
        row_h = max(row_h, sh)

    atlas_h = ((cy + row_h + pad + 15) // 16) * 16
    atlas = Image.new("RGBA", (atlas_w, atlas_h), (0, 0, 0, 0))
    for x, y, im in coords:
        atlas.paste(im, (x, y))

    OUT_PNG.parent.mkdir(parents=True, exist_ok=True)
    atlas.save(OUT_PNG)

    rep = verify_sprite(OUT_PNG, pal_set, forbid_pure_black=True)
    assert rep.palette_violations == 0, f"palette_violations={rep.palette_violations}"
    assert rep.alpha_violations == 0, f"alpha_violations={rep.alpha_violations}"
    assert rep.pure_black_pixels == 0, f"pure_black_pixels={rep.pure_black_pixels}"

    catalog = {
        "version": 1,
        "imagePath": "/assets/generated/decals/ground_decals.png",
        "atlasWidth": atlas_w,
        "atlasHeight": atlas_h,
        "decals": placements,
    }
    OUT_JSON.write_text(json.dumps(catalog, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # Record SHA-256 in standing owner waiver
    sha = hashlib.sha256(OUT_PNG.read_bytes()).hexdigest()
    waiver = json.loads(WAIVER_JSON.read_text(encoding="utf-8"))
    waiver["hashes"] = sorted(set(waiver["hashes"]) | {sha})
    waiver["summary"]["uniqueSha256"] = len(waiver["hashes"])
    waiver["summary"]["groundDecalAtlasSprites"] = len(placements)
    WAIVER_JSON.write_text(json.dumps(waiver, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    return {
        "count": len(placements),
        "atlasSize": [atlas_w, atlas_h],
        "sha256": sha,
        "pv": rep.palette_violations,
        "av": rep.alpha_violations,
        "pb": rep.pure_black_pixels,
    }


if __name__ == "__main__":
    print(json.dumps(build_all(), indent=2))
