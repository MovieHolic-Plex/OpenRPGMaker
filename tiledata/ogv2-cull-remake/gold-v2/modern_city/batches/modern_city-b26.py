#!/usr/bin/env python3
"""Bespoke gold-standard object-gen-v2 pixel art generator for modern_city-b26.

Items (finale of modern_city, locked to hunter-gate.json):
1. mc-prop-keyaki-b    (3x4 -> 48x64) : 느티나무 가로수(큰 수관, 변형)
2. mc-prop-lamp-a      (1x3 -> 16x48) : 가로등
3. mc-prop-park-tree-a (4x5 -> 64x80) : 공원 큰 나무
4. mc-prop-signal-a    (1x3 -> 16x48) : 신호등
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[5]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/hunter-gate.json"
OUT_DIR = Path(__file__).resolve().parent / "modern_city-b26_out"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hex_list in data["ramps"].items():
        cols = []
        for h in hex_list:
            s = h.lstrip("#")
            cols.append((int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), 255))
        ramps[name] = cols
    return ramps


def put(img: Image.Image, x: int, y: int, c: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), c)


def hspan(img: Image.Image, y: int, x0: int, x1: int, c: tuple[int, int, int, int]) -> None:
    if 0 <= y < img.height:
        for x in range(max(0, x0), min(img.width - 1, x1) + 1):
            img.putpixel((x, y), c)


def _hash2(x: int, y: int, seed: int) -> float:
    """Deterministic pixel-art micro-cluster hash in [0, 1)."""
    n = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    n = n ^ (n >> 16)
    return (n & 0xFFFF) / 65536.0


def _draw_scalloped_shadow(
    img: Image.Image,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    core_col: tuple[int, int, int, int],
    rim_col: tuple[int, int, int, int],
    seed: int,
) -> None:
    """Opaque 2-step directional contact shadow with crisp pixel-art serrated leaf-dapple edge."""
    y0 = max(0, int(cy - ry - 2))
    y1 = min(img.height - 1, int(cy + ry + 2))
    x0 = max(0, int(cx - rx - 3))
    x1 = min(img.width - 1, int(cx + rx + 3))
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            ang = math.atan2(dy, dx)
            jag = 0.07 * math.sin(ang * 11.0 + seed) + 0.05 * math.cos((x // 2) * 1.9 + y * 1.3)
            d = math.hypot(dx, dy) + jag
            if d <= 0.76:
                img.putpixel((x, y), core_col)
            elif d <= 1.0:
                img.putpixel((x, y), rim_col)
            elif d <= 1.08 and ((x + y + seed) % 3 == 0) and dy >= -0.2:
                img.putpixel((x, y), rim_col)


def _render_foliage_clusters(
    img: Image.Image,
    lobes: list[tuple[float, float, float, float, float, int]],
    fol: list[tuple[int, int, int, int]],
    accent_ramp: list[tuple[int, int, int, int]] | None,
    global_cx: float,
    global_cy: float,
    global_rx: float,
    global_ry: float,
) -> None:
    """Sculpt multi-layered 3D leaf-cushion clusters matching b25 mc-prop-keyaki-a gold bar.

    Every individual bough lobe gets its own convex 3D leaf-spray lighting (dark lower-right
    self-cup, lush mid-tones, crisp upper-left leaf tufts, and sparing #88d7a2 crest highlights),
    plus deep crevice separation between overlapping foreground and background boughs.
    """
    w, h = img.size
    owner = [[-1] * w for _ in range(h)]
    local_val = [[0.0] * w for _ in range(h)]
    local_dist = [[1.0] * w for _ in range(h)]
    local_dx = [[0.0] * w for _ in range(h)]
    local_dy = [[0.0] * w for _ in range(h)]

    for idx, (cx, cy, rx, ry, bias, seed) in enumerate(lobes):
        x0 = max(0, int(cx - rx - 4))
        x1 = min(w - 1, int(cx + rx + 4))
        y0 = max(0, int(cy - ry - 4))
        y1 = min(h - 1, int(cy + ry + 4))

        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                ang = math.atan2(dy, dx)
                # Serrated 2-4px leaf-tuft perimeter (no smooth geometric ellipses)
                tuft_a = 0.12 * math.sin(ang * 7.0 + seed * 0.7)
                tuft_b = 0.08 * math.cos(ang * 13.0 - seed * 1.1)
                qx = (x // 2) * 2
                qy = (y // 2) * 2
                packet = (_hash2(qx, qy, seed) - 0.5) * 0.15
                droop = -0.05 if (dy > 0.35 and ((x + seed) // 2) % 2 == 0) else 0.0
                dist = math.hypot(dx, dy) - tuft_a - tuft_b - packet + droop
                if dist <= 1.0:
                    owner[y][x] = idx
                    local_dist[y][x] = max(0.0, dist)
                    local_dx[y][x] = dx
                    local_dy[y][x] = dy

                    # Strong PER-LOBE 3D cushion lighting so every bough reads individually!
                    lobe_sun = (-0.64 * dx - 0.77 * dy)
                    lobe_lit = lobe_sun * 0.44
                    # Moderate global canopy sun gradient (prevents top washed-out cap or bottom black blob)
                    gdx = (x - global_cx) / global_rx
                    gdy = (y - global_cy) / global_ry
                    glob_lit = (-0.42 * gdx - 0.58 * gdy) * 0.21
                    # 3D spherical cushion swell
                    dome = math.sqrt(max(0.0, 1.0 - min(1.0, dist * dist))) * 0.20
                    # Structured 2x2 diagonal leaf-packet facets (crisp pixel clusters, zero 1px static)
                    lx = (x + (y // 2)) // 2
                    ly = (y + (x & 1)) // 2
                    facet = (_hash2(lx, ly, seed + 37) - 0.50) * 0.22
                    tuft_crest = 0.07 if (((x // 2 + y // 2 + seed) % 3 == 0) and lobe_sun > 0.15 and dist < 0.75) else 0.0

                    # Lower-right self-cup shadow on each individual leaf cluster
                    self_cup = 0.0
                    if dist > 0.72 and lobe_sun < -0.15:
                        self_cup = (dist - 0.72) * 0.85

                    local_val[y][x] = 0.43 + lobe_lit + glob_lit + dome + bias + facet + tuft_crest - self_cup

    # Pass 2: Inter-lobe crevice separation + selective silhouette outline + 7-step ramp mapping
    for y in range(h):
        for x in range(w):
            oid = owner[y][x]
            if oid < 0:
                continue

            up_empty = (y == 0) or (owner[y - 1][x] < 0)
            dn_empty = (y == h - 1) or (owner[y + 1][x] < 0)
            lt_empty = (x == 0) or (owner[y][x - 1] < 0)
            rt_empty = (x == w - 1) or (owner[y][x + 1] < 0)
            is_outer = up_empty or dn_empty or lt_empty or rt_empty

            # Check overlap boundary:
            # (a) This rear lobe is tucked beneath/behind a higher-z foreground lobe -> cast crevice shadow
            # (b) This foreground lobe's shaded underside/right edge borders a rear lobe -> crisp dark rim
            crevice = 0.0
            front_rim = False
            lobe_sun = -0.64 * local_dx[y][x] - 0.77 * local_dy[y][x]
            for oy, ox, wgt in (
                (-1, 0, 0.36), (-2, 0, 0.22), (0, -1, 0.28), (-1, -1, 0.32),
                (1, 0, 0.20), (0, 1, 0.18), (1, 1, 0.22),
            ):
                ny, nx = y + oy, x + ox
                if 0 <= ny < h and 0 <= nx < w:
                    noid = owner[ny][nx]
                    if noid > oid:
                        crevice = max(crevice, wgt)
                    elif 0 <= noid < oid and abs(oy) + abs(ox) == 1:
                        # Foreground lobe's lower/right edge overhanging a background lobe
                        if (oy == 1 or ox == 1) and lobe_sun < 0.05:
                            front_rim = True

            v = local_val[y][x] - crevice
            if front_rim:
                v -= 0.24

            if is_outer:
                gdx = (x - global_cx) / global_rx
                gdy = (y - global_cy) / global_ry
                if dn_empty or (rt_empty and gdy > -0.10):
                    col = fol[0]
                elif rt_empty or (lt_empty and gdy > 0.30):
                    col = fol[1]
                elif up_empty and gdx < 0.20:
                    col = fol[2] if v > 0.62 else fol[1]
                else:
                    col = fol[1]
                img.putpixel((x, y), col)
                continue

            # Balanced 7-step ramp thresholds:
            # foliage[6] (#88d7a2) reserved strictly for crisp specular sun-crest tufts!
            if v < 0.21:
                ci = 0
            elif v < 0.35:
                ci = 1
            elif v < 0.49:
                ci = 2
            elif v < 0.63:
                ci = 3
            elif v < 0.78:
                ci = 4
            elif v < 0.92:
                ci = 5
            else:
                ci = 6

            col = fol[ci]
            if accent_ramp is not None and ci in (4, 5) and _hash2(x // 2, y // 2, 907) > 0.80:
                col = accent_ramp[4 if ci == 5 else 3]
            img.putpixel((x, y), col)


def make_keyaki_b(ramps: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    """1. mc-prop-keyaki-b (48x64, 3x4 tiles): 느티나무 가로수(큰 수관, 변형).

    Distinct variant from keyaki-a: broader vase-shaped twin-forked zelkova boughs,
    11 clearly separated 3D leaf-tuft cushions across 7 foliage steps, sidewalk stone/iron
    tree-pit collar around flared roots on the bottom center tile, and dappled ground shadow.
    """
    img = Image.new("RGBA", (48, 64), (0, 0, 0, 0))
    fol = ramps["foliage"]
    dw = ramps["darkwood"]
    wd = ramps["wood"]
    soil = ramps["soil"]
    cha = ramps["cha"]
    stone = ramps["stone"]
    pave = ramps["pavement"]
    ink = ramps["ink"]
    asp = ramps["asphalt"]

    # 1) Grounded directional contact shadow on bottom row (y=48..63)
    _draw_scalloped_shadow(img, cx=25.0, cy=57.5, rx=16.0, ry=4.5, core_col=ink[0], rim_col=asp[0], seed=17)

    # Sidewalk tree-pit granite curb collar tucked neatly inside the base shadow
    for x in range(17, 31):
        put(img, x, 55, pave[1] if x < 24 else pave[0])
        put(img, x, 60, pave[0] if x > 23 else pave[1])
    for y in range(56, 60):
        put(img, 16, y, stone[1])
        put(img, 31, y, pave[0])
    for gx in (18, 29):
        put(img, gx, 57, asp[1])
        put(img, gx, 58, ink[0])

    # 2) Zelkova trunk (centered in bottom tile [1,3]: x=21..26) + V-forked upper limbs
    for step in range(9):
        lx = 22 - step
        ly = 43 - step
        put(img, lx - 1, ly, dw[1])
        put(img, lx, ly, cha[3] if step < 4 else wd[3])
        put(img, lx + 1, ly, dw[2])
        rx = 25 + step
        ry = 43 - (step * 7) // 8
        put(img, rx - 1, ry, wd[3] if step < 3 else dw[2])
        put(img, rx, ry, dw[1])
        put(img, rx + 1, ry, dw[0])

    for y in range(41, 59):
        flare_l = (y - 52) // 2 if y >= 53 else 0
        flare_r = (y - 52 + 1) // 2 if y >= 53 else 0
        x0 = 21 - flare_l
        x1 = 26 + flare_r
        under_canopy = y <= 45
        for x in range(x0, x1 + 1):
            rel = (x - x0) / max(1, (x1 - x0))
            if x == x0:
                col = dw[1] if not under_canopy else dw[0]
            elif x == x1:
                col = dw[0]
            elif under_canopy:
                col = dw[1] if rel < 0.45 else dw[0]
            else:
                grain = ((y // 2) + x) % 3
                if rel < 0.28:
                    col = cha[4] if grain != 0 else soil[3]
                elif rel < 0.55:
                    col = soil[3] if grain == 1 else wd[4]
                elif rel < 0.78:
                    col = wd[2] if grain != 2 else dw[3]
                else:
                    col = dw[1]
            put(img, x, y, col)

    # Bark knot & root toe crevices
    put(img, 23, 49, dw[1])
    put(img, 23, 50, dw[0])
    put(img, 22, 50, cha[4])
    put(img, 22, 57, dw[1])
    put(img, 25, 57, dw[0])
    put(img, 20, 58, soil[3])
    put(img, 19, 58, dw[1])
    put(img, 27, 58, dw[0])

    # 3) 11-Lobe Vase-Spread Zelkova Canopy (each lobe moderate size so clusters stay distinct!)
    lobes = [
        # Lower/rear framing boughs (moderate negative bias so they still show mid-green cushions!)
        (36.5, 33.5, 8.2, 6.8, -0.10, 101),
        (11.5, 33.0, 8.0, 6.8, -0.02, 102),
        (24.0, 36.5, 8.2, 6.0, -0.08, 103),
        # Wide outer vase wings overhanging curb & street
        (38.5, 23.0, 8.0, 7.0, -0.04, 104),
        (9.5, 22.0, 8.0, 7.0, 0.05, 105),
        # Upper-right & upper-center-right secondary crown cushions
        (33.5, 13.5, 7.8, 6.5, 0.02, 106),
        (25.5, 9.5, 8.0, 6.5, 0.07, 107),
        # Mid-interior forward-right & central cushions
        (29.5, 26.5, 7.8, 6.6, -0.01, 108),
        (18.0, 27.0, 8.0, 6.6, 0.06, 109),
        # Sunlit upper-left crown & forward-left billow cushions
        (16.0, 12.5, 8.4, 6.8, 0.11, 110),
        (23.5, 18.5, 7.8, 6.4, 0.08, 111),
    ]
    _render_foliage_clusters(
        img,
        lobes=lobes,
        fol=fol,
        accent_ramp=None,
        global_cx=24.0,
        global_cy=23.5,
        global_rx=21.5,
        global_ry=19.5,
    )

    # Subtle fork branch glimpse under lower center notch
    put(img, 23, 41, dw[0])
    put(img, 24, 41, dw[1])
    put(img, 14, 58, fol[3])
    put(img, 33, 59, fol[2])
    return img


def make_lamp_a(ramps: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    """2. mc-prop-lamp-a (16x48, 1x3 tiles): 가로등.

    3/4 fluted dark metal pedestal on bottom blocked tile [0,2], slender cylindrical shaft
    with decorative cast collars, smooth overhead swan-neck arch + wrought scroll brace,
    and 3/4 domed-hood street lantern with glowing warm-white prism diffuser.
    """
    img = Image.new("RGBA", (16, 48), (0, 0, 0, 0))
    ib = ramps["ibushi"]
    st = ramps["steel"]
    ku = ramps["kuro"]
    ink = ramps["ink"]
    asp = ramps["asphalt"]
    wh = ramps["white"]
    cw = ramps["coolwhite"]
    gl = ramps["glass"]
    org = ramps["orange"]

    # 1) Directional opaque ground contact shadow (y=43..46)
    hspan(img, 43, 8, 12, asp[0])
    hspan(img, 44, 2, 13, asp[0])
    hspan(img, 44, 3, 11, ink[0])
    hspan(img, 45, 3, 12, asp[0])
    hspan(img, 45, 4, 10, ink[0])
    hspan(img, 46, 5, 10, asp[0])

    # 2) 3/4 Octagonal Cast-Metal Pedestal Foot (centered at x=5: x=2..8, y=34..44)
    for i, col in enumerate([ib[2], ib[5], ib[6], ib[4], ib[3], ib[2], ku[1]]):
        put(img, 2 + i, 42, col)
    for y in (43, 44):
        for i, col in enumerate([ib[1], ib[4], ib[3], ib[2], ib[2], ib[1], ku[0]]):
            put(img, 2 + i, y, col)
    put(img, 3, 43, ib[6])
    put(img, 7, 43, ib[4])
    hspan(img, 45, 3, 7, ku[0])

    # Tapered fluted pedestal column (x=3..7, y=36..41)
    for y in range(36, 42):
        put(img, 3, y, ib[1])
        put(img, 4, y, ib[5])
        put(img, 5, y, ib[3])
        put(img, 6, y, ib[1])
        put(img, 7, y, ku[0])
    put(img, 5, 38, ku[1])
    put(img, 6, 38, ku[1])
    put(img, 5, 40, ib[4])
    put(img, 6, 39, org[4])

    # 3/4 Molded pedestal neck ring (y=34..35)
    for i, col in enumerate([ib[2], ib[6], ib[5], ib[3], ku[1]]):
        put(img, 3 + i, 34, col)
    for i, col in enumerate([ib[1], ib[4], ib[3], ib[1], ku[0]]):
        put(img, 3 + i, 35, col)

    # 3) Slender Cylindrical Mast (x=4..6, y=5..33)
    for y in range(5, 34):
        put(img, 4, y, st[2])
        put(img, 5, y, st[6] if y < 24 else st[5])
        put(img, 6, y, st[0])

    # Decorative mid-shaft collar ring (y=23..24) & upper bracket collar (y=11..12)
    for cy in (23, 11):
        for i, col in enumerate([st[2], st[6], wh[5], st[3], st[1]]):
            put(img, 3 + i, cy, col)
        for i, col in enumerate([ku[1], st[3], st[2], ku[0], ku[0]]):
            put(img, 3 + i, cy + 1, col)

    # Turned mast-top finial spire (x=4..6, y=3..4)
    put(img, 5, 3, wh[5])
    put(img, 4, 4, st[4])
    put(img, 5, 4, st[6])
    put(img, 6, 4, st[1])

    # 4) Smooth Gooseneck Cantilever Arch (y=1..5, x=6..11) dropping cleanly to boss x=11
    arch_bot = [
        (6, 6, st[1]), (7, 4, st[2]), (8, 3, st[2]), (9, 2, st[2]),
        (10, 2, st[1]), (10, 3, st[1]), (12, 3, ku[0]), (12, 4, ku[0]),
    ]
    arch_top = [
        (6, 5, st[5]), (6, 4, st[6]), (7, 3, st[6]), (8, 2, wh[5]),
        (9, 1, wh[5]), (10, 1, st[6]), (11, 2, st[5]), (11, 3, st[5]), (11, 4, st[4]),
    ]
    for ax, ay, col in arch_bot:
        put(img, ax, ay, col)
    for ax, ay, col in arch_top:
        put(img, ax, ay, col)

    # Wrought scroll brace under arch
    for bx, by, col in [(6, 9, st[3]), (7, 8, st[4]), (8, 7, st[4]), (8, 6, st[2]), (7, 9, ku[1]), (8, 8, ku[1])]:
        put(img, bx, by, col)

    # 5) 3/4 Pendant Domed Street Lantern (centered at x=11: x=8..14, y=5..13)
    put(img, 10, 5, st[4])
    put(img, 11, 5, wh[5])
    put(img, 12, 5, st[1])

    # 3/4 Domed reflector hood (y=6..8)
    for i, col in enumerate([st[3], wh[5], st[6], st[4], st[1]]):
        put(img, 9 + i, 6, col)
    for i, col in enumerate([st[3], st[6], wh[5], st[5], st[3], st[2], ku[0]]):
        put(img, 8 + i, 7, col)
    for i, col in enumerate([ku[1], st[1], org[3], org[4], org[3], ku[1], ku[0]]):
        put(img, 8 + i, 8, col)

    # Faceted glowing glass diffuser globe (y=9..12)
    for i, col in enumerate([gl[5], wh[6], wh[6], org[5], gl[3]]):
        put(img, 9 + i, 9, col)
    for i, col in enumerate([cw[4], wh[6], org[5], org[4], st[2]]):
        put(img, 9 + i, 10, col)
    for i, col in enumerate([gl[4], org[5], org[4], org[3], ku[1]]):
        put(img, 9 + i, 11, col)
    put(img, 10, 12, st[4])
    put(img, 11, 12, ib[4])
    put(img, 12, 12, ku[0])
    put(img, 11, 13, ku[1])

    return img


def make_park_tree_a(ramps: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    """3. mc-prop-park-tree-a (64x80, 4x5 tiles): 공원 큰 나무.

    Monumental ancient park shade tree: gnarled spreading root flare seated firmly inside
    a broad dappled park shadow, fissured trunk + bark hollow + moss accents + 3 primary limbs,
    and a 15-cluster multi-tiered billowing crown where every bough cushion reads in crisp 3D.
    """
    img = Image.new("RGBA", (64, 80), (0, 0, 0, 0))
    fol = ramps["foliage"]
    grn = ramps["green"]
    moss = ramps["moss"]
    dw = ramps["darkwood"]
    wd = ramps["wood"]
    soil = ramps["soil"]
    cha = ramps["cha"]
    ink = ramps["ink"]
    asp = ramps["asphalt"]

    # 1) Broad dappled park ground shadow on bottom row (y=64..79), seating roots cleanly inside
    _draw_scalloped_shadow(img, cx=33.0, cy=73.0, rx=23.0, ry=5.2, core_col=ink[0], rim_col=asp[0], seed=43)

    # 2) Three spreading primary limbs (y=46..54) branching up into canopy underside
    for step in range(11):
        lx = 28 - int(step * 1.25)
        ly = 53 - int(step * 0.85)
        for dx, col in ((-2, dw[1]), (-1, cha[3] if step < 4 else wd[3]), (0, wd[2]), (1, dw[1])):
            put(img, lx + dx, ly, col)
        rx = 35 + int(step * 1.25)
        ry = 53 - int(step * 0.85)
        for dx, col in ((-1, wd[2]), (0, dw[2]), (1, dw[1]), (2, dw[0])):
            put(img, rx + dx, ry, col)
        cx = 31 + (step // 3)
        cy = 51 - step
        for dx, col in ((-1, dw[2]), (0, wd[2]), (1, dw[0])):
            put(img, cx + dx, cy, col)

    # 3) Ancient Gnarled Trunk (y=50..73) with spreading buttress roots seated inside shadow mat
    for y in range(50, 74):
        t = max(0.0, (y - 61) / 12.0)
        flare_l = int(round((t ** 1.55) * 8.5))
        flare_r = int(round((t ** 1.55) * 9.5))
        sway = -1 if 56 <= y <= 62 else 0
        x0 = 26 - flare_l + sway
        x1 = 37 + flare_r + sway
        under_canopy = y <= 54

        for x in range(x0, x1 + 1):
            rel = (x - x0) / max(1, (x1 - x0))
            ridge = ((x * 2 + (y // 2)) % 5)
            if x == x0:
                col = dw[1] if not under_canopy else dw[0]
            elif x == x1:
                col = dw[0]
            elif under_canopy:
                col = dw[2] if (rel < 0.35 and ridge != 0) else (dw[1] if rel < 0.65 else dw[0])
            else:
                if rel < 0.22:
                    col = cha[5] if (ridge == 1 and y > 57) else cha[4]
                elif rel < 0.42:
                    col = soil[4] if ridge in (1, 2) else cha[3]
                elif rel < 0.62:
                    col = wd[4] if ridge == 2 else (soil[2] if ridge == 0 else wd[3])
                elif rel < 0.82:
                    col = wd[2] if ridge != 0 else dw[2]
                else:
                    col = dw[1] if ridge != 3 else dw[0]
            put(img, x, y, col)

    # Sculpted root toes & dark clefts between buttress roots (y=70..74)
    for rx, ry, col in [
        (20, 72, cha[4]), (19, 73, soil[3]), (18, 73, dw[1]),
        (24, 70, dw[1]), (24, 71, dw[0]), (23, 72, dw[0]), (22, 73, ink[0]),
        (27, 71, cha[4]), (27, 72, soil[3]), (26, 73, soil[3]), (26, 74, dw[1]),
        (31, 70, dw[1]), (31, 71, dw[0]), (32, 72, dw[0]), (32, 73, ink[0]),
        (35, 71, wd[3]), (36, 72, wd[2]), (37, 73, dw[2]), (37, 74, dw[0]),
        (41, 71, dw[0]), (42, 72, ink[0]), (45, 72, dw[2]), (46, 73, dw[1]),
    ]:
        put(img, rx, ry, col)

    # Bark hollow / knot detail at (31..33, 59..62)
    put(img, 30, 59, cha[4])
    put(img, 30, 60, cha[4])
    for ky in range(59, 62):
        put(img, 31, ky, dw[0])
        put(img, 32, ky, ink[0] if ky == 60 else dw[0])
    put(img, 33, 60, dw[2])
    put(img, 31, 62, wd[2])

    # Moss patches clinging to old root crevices
    for mx, my, col in [
        (21, 71, moss[3]), (22, 71, moss[4]), (22, 72, moss[2]),
        (28, 72, moss[3]), (29, 73, moss[2]),
        (38, 70, moss[2]), (39, 71, moss[1]), (34, 66, moss[2]),
    ]:
        put(img, mx, my, col)

    # 4) Grand 15-Cluster Multi-Tiered Park Canopy (x=2..61, y=2..53)
    # Compact individual lobe radii (8.5..10px) so every bough cushion separates with crisp crevices!
    lobes = [
        # Lower overhanging bough skirt (left, center-left, center-right, right)
        (51.5, 41.5, 9.5, 7.8, -0.11, 201),
        (12.0, 41.0, 9.2, 7.6, -0.02, 202),
        (39.5, 44.0, 9.5, 7.2, -0.09, 203),
        (24.5, 44.0, 9.5, 7.2, -0.05, 204),
        # Wide lower-mid lateral boughs reaching across 4 tiles
        (52.5, 29.0, 9.5, 8.2, -0.06, 205),
        (10.5, 28.0, 9.2, 8.0, 0.05, 206),
        # Upper-right & upper-left outer shoulder boughs
        (46.5, 17.5, 9.5, 7.8, -0.01, 207),
        (16.5, 16.5, 9.6, 7.8, 0.09, 208),
        # High crown triad (upper-right dome, apex crown, upper-left crest)
        (37.5, 10.5, 9.2, 7.2, 0.05, 209),
        (26.5, 9.5, 9.8, 7.4, 0.12, 210),
        # Mid-tier interior & forward-projecting 3/4 volumetric cushions
        (42.0, 34.0, 9.0, 7.4, -0.04, 211),
        (21.0, 34.5, 9.2, 7.5, 0.04, 212),
        (35.5, 23.5, 9.4, 7.8, 0.03, 213),
        (23.0, 23.0, 9.6, 7.8, 0.10, 214),
        (30.5, 31.5, 9.0, 7.4, 0.04, 215),
    ]
    _render_foliage_clusters(
        img,
        lobes=lobes,
        fol=fol,
        accent_ramp=grn,
        global_cx=31.5,
        global_cy=27.5,
        global_rx=28.5,
        global_ry=24.5,
    )

    # Interior dark limb glimpse under lower bough notch
    put(img, 30, 50, dw[1])
    put(img, 31, 50, dw[0])
    put(img, 34, 50, dw[0])

    # Fallen park leaves on dappled shadow mat
    for lx, ly, col in [(15, 73, fol[4]), (16, 73, fol[3]), (48, 74, cha[5]), (42, 76, fol[3]), (24, 76, cha[4])]:
        put(img, lx, ly, col)

    return img


def make_signal_a(ramps: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    """4. mc-prop-signal-a (16x48, 1x3 tiles): 신호등.

    Galvanized steel mast on bolted 3/4 octagonal foundation plate, tactile yellow pedestrian
    push-button unit on the lower blocked shaft, mid-height 3/4 2-aspect pedestrian signal box,
    and upper cantilevered 3/4 3-aspect R/Y/G hooded vehicle traffic signal head.
    """
    img = Image.new("RGBA", (16, 48), (0, 0, 0, 0))
    st = ramps["steel"]
    ku = ramps["kuro"]
    wh = ramps["white"]
    cw = ramps["coolwhite"]
    ink = ramps["ink"]
    asp = ramps["asphalt"]
    red = ramps["red"]
    org = ramps["orange"]
    fol = ramps["foliage"]
    tl = ramps["teal"]
    bl = ramps["blue"]

    # 1) Grounded directional contact shadow (y=43..46)
    hspan(img, 43, 8, 12, asp[0])
    hspan(img, 44, 2, 13, asp[0])
    hspan(img, 44, 3, 11, ink[0])
    hspan(img, 45, 3, 12, asp[0])
    hspan(img, 45, 4, 10, ink[0])
    hspan(img, 46, 5, 10, asp[0])

    # 2) Heavy Galvanized Anchor Flange Base (x=2..8, y=41..44)
    put(img, 3, 41, st[4])
    put(img, 7, 41, st[2])
    for i, col in enumerate([st[3], cw[4], wh[5], cw[3], st[4], st[3], st[1]]):
        put(img, 2 + i, 42, col)
    for i, col in enumerate([st[2], wh[5], st[3], st[3], st[2], cw[3], ku[0]]):
        put(img, 2 + i, 43, col)
    for i, col in enumerate([ku[1], st[1], st[2], st[1], st[1], ku[1], ku[0]]):
        put(img, 2 + i, 44, col)

    # 3) Bright Galvanized Cylindrical Signal Mast (x=4..6, y=3..41)
    for y in range(3, 42):
        put(img, 4, y, st[4])
        put(img, 5, y, wh[5])
        put(img, 6, y, st[2])

    # 3/4 Weatherproof mast top dome cap (y=2..3)
    put(img, 4, 2, wh[5])
    put(img, 5, 2, wh[6])
    put(img, 6, 2, st[4])
    put(img, 3, 3, st[3])
    put(img, 7, 3, st[1])

    # 4) Lower Tactile Pedestrian Push-Button Box on Mast (x=3..7, y=33..38)
    for i, col in enumerate([org[3], org[5], org[5], org[4], org[2]]):
        put(img, 3 + i, 33, col)
    for y in range(34, 38):
        put(img, 3, y, org[2])
        put(img, 4, y, org[4])
        put(img, 5, y, org[3])
        put(img, 6, y, org[2])
        put(img, 7, y, org[0])
    put(img, 4, 34, bl[5])
    put(img, 5, 34, bl[4])
    put(img, 4, 35, bl[4])
    put(img, 5, 35, bl[3])
    put(img, 5, 36, wh[6])
    put(img, 4, 38, st[1])
    put(img, 5, 38, st[2])
    put(img, 6, 38, ku[0])

    # 5) Mid-Height 3/4 2-Aspect Pedestrian Signal Head (x=8..13, y=22..30)
    for by in (24, 28):
        for i, col in enumerate([st[3], wh[5], st[4], st[2], st[4]]):
            put(img, 3 + i, by, col)
        put(img, 7, by + 1, ku[0])

    # Framed 3/4 top plane of pedestrian signal housing (y=22..23, x=8..13)
    for i, col in enumerate([ku[1], ku[3], ku[3], ku[3], ku[2], ku[1]]):
        put(img, 8 + i, 22, col)
    for i, col in enumerate([ku[3], ku[6], ku[5], ku[5], ku[4], ku[1]]):
        put(img, 8 + i, 23, col)
    for y in range(24, 31):
        for x in range(8, 14):
            col = ku[2] if x == 8 else (ku[0] if x == 13 or y == 30 else ku[1])
            put(img, x, y, col)
    # Upper aspect: standby red man window (x=9..12, y=24..26)
    hspan(img, 24, 9, 12, ku[0])
    put(img, 9, 25, red[1]); put(img, 10, 25, red[3]); put(img, 11, 25, red[2]); put(img, 12, 25, red[0])
    put(img, 9, 26, red[0]); put(img, 10, 26, red[2]); put(img, 11, 26, red[1]); put(img, 12, 26, ku[0])
    # Lower aspect: active glowing walk emerald window (x=9..12, y=27..29)
    hspan(img, 27, 9, 12, ku[0])
    put(img, 9, 28, fol[4]); put(img, 10, 28, wh[6]); put(img, 11, 28, fol[6]); put(img, 12, 28, fol[3])
    put(img, 9, 29, fol[3]); put(img, 10, 29, fol[6]); put(img, 11, 29, tl[5]); put(img, 12, 29, fol[2])

    # 6) Upper Primary 3-Aspect Vehicle Traffic Signal Head (x=8..14, y=2..18)
    for ay in (5, 15):
        for i, col in enumerate([st[4], wh[6], cw[4], st[4], st[5]]):
            put(img, 3 + i, ay, col)
        for i, col in enumerate([ku[1], st[2], st[3], ku[1], ku[0]]):
            put(img, 3 + i, ay + 1, col)

    # Crisp framed 3/4 Top Plane of Vehicle Signal Head (y=2..4, x=8..14)
    # y=2: dark back rim enclosing the top plane
    for i, col in enumerate([ku[1], ku[2], ku[2], ku[2], ku[2], ku[1], ku[0]]):
        put(img, 8 + i, 2, col)
    # y=3: flat horizontal top surface
    for i, col in enumerate([ku[2], ku[5], ku[5], ku[4], ku[4], ku[3], ku[1]]):
        put(img, 8 + i, 3, col)
    # y=4: bright 1px front roof lip
    for i, col in enumerate([ku[3], ku[6], cw[3], ku[6], ku[5], ku[4], ku[2]]):
        put(img, 8 + i, 4, col)

    # Dark armored signal housing front face (y=5..18, x=8..14) — crisp 3px gap above y=22 ped head!
    for y in range(5, 19):
        for x in range(8, 15):
            if y == 5:
                col = ku[0]  # 1px under-roof eave shadow
            elif x == 8:
                col = ku[3] if y < 16 else ku[2]
            elif x == 14 or y == 18:
                col = ku[0]
            else:
                col = ku[1]
            put(img, x, y, col)

    # Aspect 1: RED lens (visor y=5, lens x=10..12, y=6..8)
    put(img, 10, 5, ku[3]); put(img, 11, 5, ku[2])
    put(img, 9, 6, ku[0]); put(img, 13, 6, ku[0])
    red_3x3 = [
        [red[4], red[3], red[2]],
        [red[3], red[2], red[1]],
        [red[2], red[1], red[0]],
    ]
    for dy in range(3):
        for dx in range(3):
            put(img, 10 + dx, 6 + dy, red_3x3[dy][dx])

    # Aspect 2: AMBER lens (visor y=9, lens x=10..12, y=10..12)
    hspan(img, 9, 9, 13, ku[0])
    put(img, 10, 9, ku[3]); put(img, 11, 9, ku[2])
    put(img, 9, 10, ku[0]); put(img, 13, 10, ku[0])
    amb_3x3 = [
        [org[5], org[4], org[2]],
        [org[4], org[3], org[2]],
        [org[2], org[1], org[0]],
    ]
    for dy in range(3):
        for dx in range(3):
            put(img, 10 + dx, 10 + dy, amb_3x3[dy][dx])

    # Aspect 3: Active Illuminated GREEN lens (visor y=13, lens x=10..12, y=14..16)
    hspan(img, 13, 9, 13, ku[0])
    put(img, 10, 13, ku[3]); put(img, 11, 13, ku[2])
    put(img, 9, 14, ku[0]); put(img, 13, 14, ku[0])
    grn_3x3 = [
        [wh[6], fol[6], fol[5]],
        [fol[6], tl[5], fol[5]],
        [fol[5], fol[4], fol[3]],
    ]
    for dy in range(3):
        for dx in range(3):
            put(img, 10 + dx, 14 + dy, grn_3x3[dy][dx])
    put(img, 10, 17, fol[1])
    put(img, 11, 17, fol[1])

    return img


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = load_ramps()

    sprites = {
        "mc-prop-keyaki-b.png": make_keyaki_b(ramps),
        "mc-prop-lamp-a.png": make_lamp_a(ramps),
        "mc-prop-park-tree-a.png": make_park_tree_a(ramps),
        "mc-prop-signal-a.png": make_signal_a(ramps),
    }

    expected = {
        "mc-prop-keyaki-b.png": (48, 64),
        "mc-prop-lamp-a.png": (16, 48),
        "mc-prop-park-tree-a.png": (64, 80),
        "mc-prop-signal-a.png": (16, 48),
    }

    for name, img in sprites.items():
        assert img.size == expected[name], f"{name}: got {img.size}, expected {expected[name]}"
        out_path = OUT_DIR / name
        img.save(out_path, format="PNG")
        print(f"Wrote {out_path.name} ({img.width}x{img.height})")


if __name__ == "__main__":
    main()
