#!/usr/bin/env python3
"""Wild-Frontier Wave 2 — Batch 4: Cave 4-Biome Arches, Stalagmites, Basalt, Ice Spires & Glowing Cave Flora.

Crafts 16 distinct 16px-grid 3/4 top-down cave & subterranean biome hero props locked 100%
to `fable-city.json` (pv=0, av=0, #000000=0px, binary alpha 0|255) and renders a 4x Visual QA
sheet `w2_b4_cave_biomes_4x.png` alongside a 24x32 RPG character from `FantasyPeople1.png`.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from PIL import Image, ImageDraw

WORKSPACE = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(WORKSPACE / "harness/object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = WORKSPACE / "harness/object-gen-v2/palettes/fable-city.json"
CHARSET_PATH = WORKSPACE / "public/assets/generated/charsets/FantasyPeople1.png"
OUT_DIR = WORKSPACE / "tiledata/wild-frontier/props/cave-dungeon"
QA_PATH = Path(
    "/home/main/.t3/userdata/providers/antigravity/"
    "404f29b3a6136bda535a7d3105eccd57b210560a9a3ef0697abf9fa54f228d5a/"
    "antigravity-acp/brain/a0cc1e82-2945-48d4-9da3-6687ce538a38/"
    "scratch/wild_frontier_w2_vqa/w2_b4_cave_biomes_4x.png"
)

RGBA = tuple[int, int, int, int]
CLEAR: RGBA = (0, 0, 0, 0)


def load_ramps() -> dict[str, list[RGBA]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    out: dict[str, list[RGBA]] = {}
    for k, hexes in raw.items():
        out[k] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            for h in hexes
        ]
    return out


R = load_ramps()


def new_canvas(w: int, h: int) -> Image.Image:
    return Image.new("RGBA", (w, h), CLEAR)


def px(im: Image.Image, x: int, y: int, col: RGBA) -> None:
    if 0 <= x < im.width and 0 <= y < im.height:
        im.putpixel((x, y), col)


def hspan(im: Image.Image, y: int, x0: int, x1: int, col: RGBA) -> None:
    if 0 <= y < im.height:
        for x in range(max(0, x0), min(im.width - 1, x1) + 1):
            im.putpixel((x, y), col)


def _hash2d(x: int, y: int, seed: int = 0) -> float:
    n = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFF) / 65536.0


def paint_ground_shadow(
    im: Image.Image,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    c_core: RGBA,
    c_rim: RGBA,
    seed: int = 11,
) -> None:
    """Grounded opaque 3/4 contact & drop shadow shifted slightly down-right (av=0)."""
    for y in range(int(cy - ry - 2), int(cy + ry + 3)):
        for x in range(int(cx - rx - 2), int(cx + rx + 3)):
            if not (0 <= x < im.width and 0 <= y < im.height):
                continue
            dx = (x - cx) / max(1.0, rx)
            dy = (y - cy) / max(1.0, ry)
            ang = math.atan2(dy, dx)
            wav = 0.06 * math.sin(ang * 5.0 + seed) + 0.04 * math.cos(ang * 8.0 - seed)
            d = math.hypot(dx, dy) - wav
            if d <= 0.78:
                px(im, x, y, c_core)
            elif d <= 1.0:
                px(im, x, y, c_core if (x + y) % 2 == 0 else c_rim)
            elif d <= 1.12 and (x + y) % 2 == 0 and _hash2d(x, y, seed + 3) > 0.35:
                px(im, x, y, c_rim)


# ==============================================================================
# BIOME 1: LIMESTONE CAVE (4)
# ==============================================================================

# ------------------------------------------------------------------------------
# 1. cave-arch-limestone.png (48x48, 3x3)
#    Towering Hero-scale stratified warm-limestone cave tunnel entrance with
#    hanging mossy vines, thick 3/4 rock brow, and >=24x26px dark cave throat
# ------------------------------------------------------------------------------
def gen_cave_arch_limestone() -> Image.Image:
    im = new_canvas(48, 48)

    k_void = R["ink"][0]        # #1a1226 pitch-dark cave throat void
    k_deep = R["ink"][1]        # #2b203f receding inner cave wall
    k_out = R["asphalt"][0]     # #1c1a2c base/shadow contour
    k_shd = R["flagstone"][0]   # #2a2a30 dark shaded rock
    k_drk = R["flagstone"][1]   # #44443e cool karst shadow
    k_seam = R["cream"][0]      # #5e4f5c warm horizontal bedding seam
    k_mid1 = R["flagstone"][2]  # #605f52 mid-dark limestone
    k_mid2 = R["flagstone"][3]  # #7e7c68 weathered mid buff-gray
    k_warm = R["cream"][2]      # #ab9a78 warm buff limestone
    k_lit1 = R["flagstone"][4]  # #9c9a82 pale gray-buff
    k_lit2 = R["cream"][3]      # #cdbd92 sunlit karst facet
    k_top = R["stone"][6]       # #dcd4c4 3/4 horizontal strata top shelf
    k_hi = R["cream"][4]        # #e4d6a8 bright sunlit karst cap bevel
    k_spec = R["cream"][5]      # #f2e8c4 sunlit damp calcite edge highlight

    # 1) Grounded abutment contact shadows + dark cave-mouth threshold floor (y=41..47)
    paint_ground_shadow(im, 7.2, 44.6, 6.8, 2.3, k_out, R["moss"][0], seed=17)
    paint_ground_shadow(im, 40.8, 44.6, 6.8, 2.3, k_out, R["moss"][0], seed=29)
    for y in range(41, 47):
        for x in range(10, 38):
            dx = (x - 23.5) / 14.2
            dy = (y - 43.8) / 3.0
            if dx * dx + dy * dy <= 1.0:
                px(im, x, y, k_void if y <= 44 else k_out)

    # 2) Grand Hero-Scale Pitch-Dark Cavern Throat (x=11..36 -> 26px wide, y=14..45 -> 32px tall!)
    for y in range(13, 46):
        for x in range(11, 37):
            dx = (x - 23.5) / 13.2
            arch_top = 13.2 + 4.8 * (dx * dx)
            if y < arch_top:
                continue
            if y <= arch_top + 1.5:
                # Deep soffit shadow right under thick limestone brow
                px(im, x, y, k_void)
            elif x <= 14:
                # 3/4 receding inner left limestone tunnel barrel stepping back into darkness
                if x <= 12 and y < 43:
                    col = k_out if (y in (24, 30, 36, 41)) else k_shd
                elif x == 13 and y < 42:
                    col = k_deep if (y % 6 != 0) else k_out
                else:
                    col = k_deep if (x == 14 and 20 <= y <= 39 and y % 4 != 0) else k_void
                px(im, x, y, col)
            elif y >= 42:
                # Receding subterranean threshold gravel & worn flagstones disappearing into void
                if y == 45 and 13 <= x <= 34:
                    col = k_shd if (x % 5 in (1, 2)) else (k_deep if (x + y) % 2 == 0 else k_out)
                elif y == 44 and x in (16, 17, 22, 23, 28, 29, 32):
                    col = k_shd if x < 25 else k_deep
                elif y == 43 and x in (19, 20, 26, 27):
                    col = k_deep
                else:
                    col = k_void
                px(im, x, y, col)
            else:
                px(im, x, y, k_void)

    # 3) Towering 3/4 Stratified Limestone Arch Mass (8px 3/4 sloped upper crown + 5px brow lintel + sturdy side piers)
    arch_mask = [[False] * 48 for _ in range(48)]
    for y in range(1, 46):
        for x in range(1, 47):
            # Craggy highland karst crown silhouette
            top_crag = 1.2 + 0.9 * math.sin(x * 0.22 + 0.4)
            if x < 9:
                top_crag += (9 - x) * 0.55
            if x > 38:
                top_crag += (x - 38) * 0.58

            # Stepped sturdy side rock abutments (wider grounded boulder toes near y=34..45!)
            if y < 8:
                in_l, in_r = 3, 3
            elif y < 17:
                in_l, in_r = 2, 2
            elif y < 34:
                in_l = 1 + (1 if (y % 7 == 0) else 0)
                in_r = 1 + (1 if (y % 8 == 0) else 0)
            else:
                in_l = 0 if (37 <= y <= 43) else 1
                in_r = 0 if (38 <= y <= 43) else 1

            left_bound = 1 + in_l
            right_bound = 46 - in_r
            if y < top_crag or x < left_bound or x > right_bound:
                continue

            # Carve Hero-scale arched tunnel opening:
            #   x=11..36 (26px wide!), apex y=14..45 (32px tall!), >=24x28px unobstructed rectangle (x=12..35, y=18..45)
            dx = (x - 23.5) / 13.0
            arch_roof = 13.6 + 4.8 * (dx * dx) + 0.28 * math.sin(x * 1.25)
            if abs(dx) < 1.0 and y >= arch_roof:
                continue

            # Natural boulder toe notches at y=45
            if y == 45 and x in (1, 2, 10, 37, 45, 46):
                continue
            arch_mask[y][x] = True

    seam_rows = {12, 18, 24, 30, 36, 41}

    for y in range(1, 46):
        for x in range(1, 47):
            if not arch_mask[y][x]:
                continue
            top_open = y == 0 or not arch_mask[y - 1][x]
            bot_open = y == 47 or not arch_mask[y + 1][x]
            left_open = x == 0 or not arch_mask[y][x - 1]
            right_open = x == 47 or not arch_mask[y][x + 1]

            top_y = y
            while top_y > 0 and arch_mask[top_y - 1][x]:
                top_y -= 1
            depth_from_top = y - top_y
            # Thick 8px 3/4 sloped upper rock crown over main portal, tapering to 5px on outer shoulders
            table_depth = 8 if 10 <= x <= 37 else (6 if 6 <= x <= 41 else 5)

            # Outer silhouette contours (strictly material-colored, #000000 = 0px)
            if right_open and x > 38:
                px(im, x, y, k_out if y > 16 else k_shd)
                continue
            if bot_open and y >= 44:
                px(im, x, y, k_out)
                continue
            if left_open and x < 10:
                px(im, x, y, k_lit2 if depth_from_top <= table_depth else k_mid2)
                continue

            # Inner arch soffit & pier cheek contours framing the 26x30px dark cave throat
            if bot_open and 11 <= x <= 36 and y < 24:
                px(im, x, y, k_shd if x < 26 else k_out)
                continue
            if right_open and x <= 14 and y >= 17:
                # Left abutment inner cheek facing right into dark cave throat
                px(im, x, y, k_shd if y < 34 else k_out)
                continue
            if left_open and x >= 33 and y >= 17:
                # Right abutment inner cheek catching diagonal top-left cross-light!
                px(im, x, y, k_warm if y < 24 else (k_mid1 if y < 35 else k_drk))
                continue

            # 3/4 Sloped Upper Karst Crown & Stepped Horizontal Rock Terrace (9px deep!)
            if depth_from_top < table_depth:
                u_all = (x - 3) / 42.0
                terrace_row = 4 + int(round(0.6 * math.sin(x * 0.25 + 0.5)))
                if top_open:
                    col = k_hi if u_all < 0.56 else k_top
                elif depth_from_top == table_depth - 1:
                    # Crisp sunlit 1px front brow cliff rim bevel!
                    col = k_spec if u_all < 0.34 else (k_hi if u_all < 0.66 else (k_top if u_all < 0.86 else k_lit1))
                elif depth_from_top == terrace_row and 7 <= x <= 40:
                    # Mid-crown stepped horizontal sedimentary shelf crease
                    col = k_warm if u_all < 0.48 else k_mid2
                elif depth_from_top == terrace_row + 1 and 7 <= x <= 36:
                    col = k_hi if u_all < 0.45 else k_top
                else:
                    n = _hash2d(x // 2, y // 2, 41)
                    if u_all < 0.42:
                        col = k_hi if n > 0.55 else k_top
                    elif u_all < 0.76:
                        col = k_top if n > 0.36 else k_lit2
                    else:
                        col = k_lit1
                px(im, x, y, col)
                continue

            # 1px overhang shadow directly underneath the 3/4 crown lip
            if depth_from_top == table_depth:
                px(im, x, y, k_seam if x < 28 else k_drk)
                continue

            # Stratified front lintel brow (y=10..16) & sturdy left/right side rock abutments (y=17..44)
            if y < 18:
                u = (x - 2) / 42.0
            elif x < 24:
                u = (x - 1) / 10.5
            else:
                u = (x - 36) / 10.5

            # Stepped lower abutment boulder shelf bevel at y=35
            if y == 35 and (x <= 8 or x >= 39):
                px(im, x, y, k_hi if x < 24 else k_lit1)
                continue

            if y in seam_rows:
                # Staggered horizontal sedimentary limestone bedding seams
                if (x + y) % 6 == 0:
                    col = k_lit1 if x < 24 else k_mid2
                else:
                    col = k_seam if u < 0.52 else (k_drk if u < 0.82 else k_shd)
                px(im, x, y, col)
                continue

            if (y - 1) in seam_rows and u < 0.62:
                px(im, x, y, k_top if (x < 24 and u < 0.35) else k_lit2)
                continue

            # Vertical chiseled karst facets + damp calcite mineral ribs
            flute = x in (5, 8, 16, 23, 31, 40, 43)
            calcite_rib = (x in (3, 4) and 19 <= y <= 40 and y % 5 != 0)
            if calcite_rib:
                col = k_spec if y % 4 == 1 else k_hi
            elif flute and y % 4 != 0:
                col = k_mid1 if x < 28 else k_drk
            elif u < 0.30:
                col = k_lit2 if x < 38 else k_lit1
            elif u < 0.58:
                col = k_warm if (x + y) % 3 != 0 else k_lit1
            elif u < 0.82:
                col = k_mid2 if x < 38 else k_mid1
            else:
                col = k_drk
            px(im, x, y, col)

    # 4) Short dripstone stalactite teeth jutting from arch brow over the 26x32px dark throat
    stalactites = [
        (16, 15, 3),
        (21, 14, 3),
        (26, 14, 3),
        (31, 15, 3),
    ]
    for sx, sy0, slen in stalactites:
        for dy in range(slen):
            yy = sy0 + dy
            if dy == 0:
                px(im, sx - 1, yy, k_lit2)
                px(im, sx, yy, k_mid2)
                px(im, sx + 1, yy, k_shd)
            elif dy < slen - 1:
                px(im, sx, yy, k_top if dy == 1 else k_warm)
                px(im, sx + 1, yy, k_drk)
            else:
                px(im, sx, yy, k_hi if sx < 26 else k_lit1)

    # 5) Lush cavern moss cushions & hanging mossy vines draping down over the limestone brow!
    m_void = R["foliage"][0]
    m_shd = R["foliage"][1]
    m_drk = R["foliage"][2]
    m_em1 = R["foliage"][3]
    m_em2 = R["foliage"][4]
    m_oli = R["moss"][3]
    m_lim = R["foliage"][5]
    m_hi = R["foliage"][6]

    moss_patches = [
        (5,  3,  9, 4, True),   # broad upper-left 3/4 karst crown moss mantle
        (17, 7,  7, 3, True),   # center-left brow ledge moss cushion feeding hanging vines
        (28, 6,  6, 3, True),   # center-right brow moss pad
        (36, 5,  6, 3, False),  # upper-right shoulder moss pad
        (3,  25, 5, 3, True),   # mid-left abutment ledge moss tuft
        (2,  39, 6, 4, True),   # lower-left damp boulder toe moss
        (40, 40, 5, 3, False),  # lower-right boulder toe moss
    ]
    for mx0, my0, mw, mh, bright in moss_patches:
        for dy in range(mh):
            for dx in range(mw):
                mx, my = mx0 + dx, my0 + dy
                if not (0 <= mx < 48 and 0 <= my < 48 and arch_mask[my][mx]):
                    continue
                if (dy == 0 or dy == mh - 1) and (dx == 0 or dx == mw - 1) and mw >= 5:
                    continue
                if dy == mh - 1:
                    px(im, mx, my, m_drk if dx < mw - 1 else m_shd)
                    if my + 1 < 45 and arch_mask[my + 1][mx]:
                        px(im, mx, my + 1, k_drk if dx < mw // 2 else k_shd)
                elif dy == 0:
                    px(im, mx, my, (m_hi if dx < mw // 2 else m_lim) if bright else (m_lim if dx < mw // 2 else m_oli))
                else:
                    px(im, mx, my, m_em2 if dx < (mw + 1) // 2 else m_em1)

    # Crisp hanging mossy vines draping from brow & lintel across upper cave opening & rock piers!
    hanging_vines = [
        # (x_anchor, y_start, [(dx, col), ...])
        (7,  7,  [(0, m_lim), (0, m_em2), (1, m_em2), (1, m_em1), (1, m_drk), (1, m_shd)]),
        (14, 14, [(0, m_em2), (0, m_lim), (0, m_em2), (1, m_em1), (1, m_lim), (1, m_drk)]),
        (18, 10, [(0, m_hi), (0, m_lim), (1, m_em2), (1, m_lim), (1, m_hi), (1, m_em2), (2, m_em1), (2, m_drk)]),
        (24, 12, [(0, m_lim), (0, m_em2), (0, m_hi), (0, m_em1), (0, m_drk)]),
        (29, 9,  [(0, m_lim), (0, m_em2), (0, m_em1), (-1, m_em2), (-1, m_lim), (-1, m_em1), (-1, m_drk), (-1, m_void)]),
        (33, 14, [(0, m_em2), (0, m_em1), (-1, m_lim), (-1, m_em1), (-1, m_drk)]),
    ]
    for vx0, vy0, segs in hanging_vines:
        for idx, (ox, vc) in enumerate(segs):
            vx, vy = vx0 + ox, vy0 + idx
            px(im, vx, vy, vc)
            # Tiny 1px side leaflet every 3rd segment for rich botanical silhouette
            if idx in (2, 5) and 13 <= vx <= 34:
                px(im, vx + (1 if vx < 24 else -1), vy, m_em1 if idx == 2 else m_drk)

    return im


# ------------------------------------------------------------------------------
# 2. stalagmite-tall.png (16x32, 1x2)
#    Tapered wet limestone stalagmite spire with mineral ridges
# ------------------------------------------------------------------------------
def gen_stalagmite_tall() -> Image.Image:
    im = new_canvas(16, 32)

    k_out = R["asphalt"][0]     # #1c1a2c
    k_shd = R["flagstone"][0]   # #2a2a30
    k_drk = R["flagstone"][1]   # #44443e
    k_seam = R["cream"][0]      # #5e4f5c
    k_mid1 = R["flagstone"][2]  # #605f52
    k_mid2 = R["flagstone"][3]  # #7e7c68
    k_warm = R["cream"][2]      # #ab9a78
    k_lit = R["cream"][3]       # #cdbd92
    k_top = R["cream"][4]       # #e4d6a8
    k_wet = R["cream"][5]       # #f2e8c4 glossy wet calcite ridge
    k_spec = R["cream"][6]      # #faf3dc wet mineral droplet glint

    # Cool wet puddle & contact shadow around flowstone skirt (y=26..30)
    paint_ground_shadow(im, 8.2, 28.4, 6.2, 2.2, k_out, R["teal"][0], seed=31)
    # Wet damp water meniscus flecks at toe
    for wx, wy, wc in [(3, 28, R["teal"][1]), (4, 29, R["teal"][2]), (12, 29, R["teal"][1]), (5, 29, R["glass"][5])]:
        px(im, wx, wy, wc)

    # Tiered dripstone flow-curtain profile from rounded drip-tip (y=3) down to flared skirt (y=29)
    mask = [[False] * 16 for _ in range(32)]
    bounds: dict[int, tuple[int, int]] = {}
    for y in range(3, 30):
        t = (y - 3) / 26.0  # 0 at tip -> 1 at base
        # Stepped drip-lobe bulges every ~6px (authentic travertine stalagmite accretion rings!)
        drip_bulge = 0.45 * math.sin((y - 4) * 1.05) if y > 5 else 0.0
        hw = 1.05 + 4.3 * (t ** 1.18) + max(0.0, drip_bulge)
        if y >= 25:
            hw += (y - 24) * 0.35  # flared flowstone apron
        cx = 7.8 + 0.25 * math.sin(y * 0.3)
        xl = max(2, int(round(cx - hw)))
        xr = min(13, int(round(cx + hw)))
        if y == 3:
            xl, xr = 7, 8
        elif y == 4:
            xl, xr = 6, 9
        bounds[y] = (xl, xr)
        for x in range(xl, xr + 1):
            if y == 29 and x in (2, 13):
                continue
            mask[y][x] = True

    ring_lips = {9, 15, 21, 26}

    for y in range(3, 30):
        xl, xr = bounds[y]
        span = max(1, xr - xl)
        for x in range(xl, xr + 1):
            if not mask[y][x]:
                continue
            u = (x - xl) / span
            top_open = not mask[y - 1][x]
            bot_open = y == 29 or not mask[y + 1][x]
            left_open = not mask[y][x - 1]
            right_open = not mask[y][x + 1]

            if right_open:
                px(im, x, y, k_out if y >= 14 else k_shd)
                continue
            if bot_open and y >= 28:
                px(im, x, y, k_out if u > 0.4 else k_shd)
                continue
            if top_open and y <= 5:
                # 3/4 rounded wet drip-cupped apex!
                px(im, x, y, k_spec if u < 0.45 else (k_wet if u < 0.8 else k_lit))
                continue
            if left_open:
                px(im, x, y, k_top if y < 22 else k_warm)
                continue

            # Horizontal dripstone accretion ring overhang & wet upper shoulder
            if y in ring_lips:
                col = k_seam if u < 0.48 else (k_drk if u < 0.8 else k_shd)
                px(im, x, y, col)
                continue
            if (y - 1) in ring_lips:
                col = k_wet if u < 0.35 else (k_top if u < 0.65 else k_mid2)
                px(im, x, y, col)
                continue

            # Vertical fluted mineral ridges + wet specular highlight ribbon
            is_ridge = (x == xl + 1) or (span >= 6 and x == xl + 3)
            is_groove = (span >= 5 and x == xl + 2) or (span >= 8 and x == xl + 5)

            if is_ridge and u < 0.48:
                col = k_spec if (y in (6, 7, 11, 17) and x == xl + 1) else k_wet
            elif is_groove:
                col = k_mid1 if u < 0.55 else k_drk
            elif u < 0.34:
                col = k_top
            elif u < 0.60:
                col = k_lit if y % 3 != 0 else k_warm
            elif u < 0.82:
                col = k_mid2 if y < 24 else k_mid1
            else:
                col = k_drk
            px(im, x, y, col)

    return im


# ------------------------------------------------------------------------------
# 3. stalagmite-cluster.png (32x32, 2x2)
#    3-spire clustered limestone stalagmites & dripstone pool base
# ------------------------------------------------------------------------------
def gen_stalagmite_cluster() -> Image.Image:
    im = new_canvas(32, 32)

    k_out = R["asphalt"][0]
    k_shd = R["flagstone"][0]
    k_drk = R["flagstone"][1]
    k_seam = R["cream"][0]
    k_mid1 = R["flagstone"][2]
    k_mid2 = R["flagstone"][3]
    k_warm = R["cream"][2]
    k_lit = R["cream"][3]
    k_top = R["cream"][4]
    k_wet = R["cream"][5]
    k_spec = R["cream"][6]

    w_deep = R["teal"][0]       # #0c2a34 deep cave pool
    w_drk = R["teal"][1]        # #144a50
    w_mid = R["teal"][2]        # #20706c clear mineral pool
    w_lit = R["teal"][3]        # #3c9888 turquoise shallow mineral rim
    w_rip = R["glass"][5]       # #86b8c8 drip ripple ring
    w_hi = R["glass"][6]        # #c4e0e4 water glint

    # 1) Grounded contact shadow beneath travertine rimstone pool dam (y=23..30)
    paint_ground_shadow(im, 16.0, 27.2, 13.5, 3.6, k_out, w_deep, seed=43)

    # 2) 3/4 Travertine rimstone dam (gour basin) cradling a glowing mineral dripstone pool!
    # Outer stone rim ellipse: cx=15.8, cy=24.8, rx=13.2, ry=5.0
    for y in range(19, 31):
        for x in range(2, 30):
            dx = (x - 15.8) / 13.2
            dy = (y - 24.8) / 5.0
            r = math.hypot(dx, dy) + 0.04 * math.sin(x * 0.9 + y)
            if r > 1.0:
                continue
            # Inner water pool ellipse shifted slightly up so front stone dam wall is 2-3px thick in 3/4!
            wdx = (x - 15.8) / 10.8
            wdy = (y - 24.0) / 3.2
            wr = math.hypot(wdx, wdy)
            if wr <= 1.0:
                # Mineral dripstone water pool
                if y <= 21 or wdy < -0.55:
                    # Back stone inner rim wall above water surface (crucial 3/4 basin depth!)
                    px(im, x, y, k_drk if dx > 0 else k_mid1)
                elif wr > 0.80:
                    px(im, x, y, w_lit if dx < 0.2 else w_mid)
                elif wr > 0.45:
                    px(im, x, y, w_mid if dx < 0.3 else w_drk)
                else:
                    px(im, x, y, w_drk if dx < 0 else w_deep)
            else:
                # Travertine rimstone dam lip & 2px front wall
                if r > 0.90 and y >= 27:
                    col = k_out
                elif y >= 27:
                    col = k_mid2 if dx < -0.2 else (k_mid1 if dx < 0.35 else k_drk)
                elif dy < 0:
                    col = k_top if dx < 0 else k_lit
                else:
                    col = k_wet if dx < -0.25 else (k_top if dx < 0.35 else k_warm)
                px(im, x, y, col)

    # Helper to paint a tapered fluted wet stalagmite spire rising out of the dripstone pool
    def paint_spire(cx0: float, y_tip: int, y_base: int, hw_base: float, rings: set[int]) -> None:
        smask: set[tuple[int, int]] = set()
        sbounds: dict[int, tuple[int, int]] = {}
        span_y = max(1, y_base - y_tip)
        for y in range(y_tip, y_base + 1):
            t = (y - y_tip) / span_y
            bulge = 0.35 * math.sin((y - y_tip) * 1.1) if y > y_tip + 2 else 0.0
            hw = 0.9 + (hw_base - 0.9) * (t ** 1.15) + max(0.0, bulge)
            xl = int(round(cx0 - hw))
            xr = int(round(cx0 + hw))
            if y == y_tip:
                xl = int(round(cx0 - 0.4))
                xr = xl + 1
            sbounds[y] = (xl, xr)
            for x in range(xl, xr + 1):
                smask.add((x, y))

        for y in range(y_tip, y_base + 1):
            xl, xr = sbounds[y]
            sp = max(1, xr - xl)
            for x in range(xl, xr + 1):
                u = (x - xl) / sp
                top_o = (x, y - 1) not in smask
                left_o = (x - 1, y) not in smask
                right_o = (x + 1, y) not in smask

                if y == y_base:
                    # Submerged wet meniscus ring where spire meets turquoise water!
                    px(im, x, y, w_rip if u < 0.55 else w_mid)
                    continue
                if right_o:
                    px(im, x, y, k_shd if y < y_base - 3 else k_out)
                    continue
                if top_o and y <= y_tip + 1:
                    px(im, x, y, k_spec if u < 0.5 else k_wet)
                    continue
                if left_o:
                    px(im, x, y, k_top if y < y_base - 2 else k_warm)
                    continue
                if y in rings:
                    px(im, x, y, k_seam if u < 0.5 else k_drk)
                    continue
                if (y - 1) in rings:
                    px(im, x, y, k_wet if u < 0.4 else k_lit)
                    continue

                ridge = (x == xl + 1) or (sp >= 6 and x == xl + 3)
                groove = (sp >= 5 and x == xl + 2)
                if ridge and u < 0.48:
                    col = k_spec if (y - y_tip) in (3, 7) else k_wet
                elif groove:
                    col = k_mid1 if u < 0.55 else k_drk
                elif u < 0.35:
                    col = k_top
                elif u < 0.62:
                    col = k_lit if (x + y) % 3 != 0 else k_warm
                elif u < 0.84:
                    col = k_mid2
                else:
                    col = k_drk
                px(im, x, y, col)

    # Paint back-to-front 3 clustered stalagmite spires:
    # Spire B (back-right medium spire): cx=21.2, y=8..24
    paint_spire(21.2, 8, 24, 3.6, {13, 18, 22})
    # Spire A (hero tall left-center spire): cx=13.5, y=2..25
    paint_spire(13.5, 2, 25, 4.4, {8, 14, 19, 23})
    # Spire C (foreground left stout spire): cx=8.2, y=14..26
    paint_spire(8.2, 14, 26, 3.1, {19, 23})

    # Crisp concentric drip ripple glints on the pool surface around the spires
    for rx, ry, rc in [
        (17, 25, w_hi), (18, 25, w_rip), (19, 26, w_lit),
        (12, 26, w_hi), (13, 26, w_rip), (23, 25, w_rip),
    ]:
        px(im, rx, ry, rc)

    return im


# ------------------------------------------------------------------------------
# 4. limestone-pillar.png (32x48, 2x3)
#    Floor-to-ceiling natural cavern limestone column with mineral ribbing & wet base
# ------------------------------------------------------------------------------
def gen_limestone_pillar() -> Image.Image:
    im = new_canvas(32, 48)

    k_out = R["asphalt"][0]
    k_void = R["stone"][0]
    k_shd = R["flagstone"][0]
    k_drk = R["flagstone"][1]
    k_seam = R["cream"][0]
    k_mid1 = R["flagstone"][2]
    k_mid2 = R["flagstone"][3]
    k_warm = R["cream"][2]
    k_lit1 = R["flagstone"][4]
    k_lit2 = R["cream"][3]
    k_top = R["stone"][6]
    k_wet = R["cream"][5]
    k_spec = R["cream"][6]

    # 1) Grounded shadow + damp mineral floor puddle rim (y=40..46)
    paint_ground_shadow(im, 16.2, 43.5, 13.0, 3.0, k_out, R["teal"][0], seed=59)
    for wx, wy, wc in [
        (4, 44, R["teal"][1]), (5, 45, R["teal"][2]), (6, 45, R["glass"][5]),
        (25, 45, R["teal"][1]), (26, 44, R["teal"][0]), (12, 46, R["teal"][2]),
    ]:
        px(im, wx, wy, wc)

    # 2) Fused stalactite-stalagmite hourglass travertine column silhouette (y=2..45)
    # CRITICAL 3/4 column rule (view34-guide.png): 6px deep 3/4 elliptical cross-section cap at top (y=2..7)!
    col_mask = [[False] * 32 for _ in range(48)]
    row_bounds: dict[int, tuple[int, int]] = {}

    # Top 3/4 ellipse ceiling attachment plane centered at (15.5, 5.0), rx=10.5, ry=3.2
    cap_pts: set[tuple[int, int]] = set()
    for y in range(2, 9):
        for x in range(4, 28):
            dx = (x - 15.5) / 10.5
            dy = (y - 5.0) / 3.1
            if dx * dx + dy * dy <= 1.0:
                cap_pts.add((x, y))
                col_mask[y][x] = True

    # Hourglass fluted body from ceiling capital flare (y=5..15) -> pinched ribbed waist (y=21..26) -> wide wet flowstone base (y=35..45)
    for y in range(5, 46):
        if y <= 23:
            # Upper descending stalactite capital tapering inward toward waist y=23
            t = (y - 5) / 18.0
            hw = 10.4 - 4.4 * (t ** 0.85) + 0.35 * math.sin(y * 0.9)
        else:
            # Lower ascending stalagmite pedestal flaring outward toward wet base y=45
            t = (y - 23) / 22.0
            hw = 6.0 + 6.5 * (t ** 1.25) + 0.4 * math.sin(y * 0.85)
        cx = 15.5 + 0.25 * math.sin(y * 0.25)
        xl = max(3, int(round(cx - hw)))
        xr = min(28, int(round(cx + hw)))
        for x in range(xl, xr + 1):
            if y == 45 and x in (3, 4, 27, 28):
                continue
            col_mask[y][x] = True

    for y in range(2, 46):
        xs = [x for x in range(32) if col_mask[y][x]]
        if xs:
            row_bounds[y] = (min(xs), max(xs))

    # Accretion drapery rings & fluted vertical calcite ribs
    ring_rows = {14, 20, 25, 31, 37, 42}

    for y in range(2, 46):
        if y not in row_bounds:
            continue
        xl, xr = row_bounds[y]
        span = max(1, xr - xl)
        for x in range(xl, xr + 1):
            if not col_mask[y][x]:
                continue
            u = (x - xl) / span

            # 1) 3/4 Elliptical ceiling cross-section cap (6px tall ellipse at y=2..8!)
            if (x, y) in cap_pts:
                is_front_rim = (x, y + 1) not in cap_pts
                is_back_rim = (x, y - 1) not in cap_pts or (x - 1, y) not in cap_pts or (x + 1, y) not in cap_pts
                if is_front_rim:
                    # Bright 1px front bevel of 3/4 elliptical column top
                    px(im, x, y, k_wet if u < 0.55 else (k_top if u < 0.82 else k_lit1))
                elif is_back_rim:
                    px(im, x, y, k_lit1 if u < 0.6 else k_mid2)
                else:
                    # Concentric sedimentary calcite rings visible on 3/4 top cut!
                    rd = math.hypot((x - 15.5) / 10.5, (y - 5.0) / 3.1)
                    if 0.42 < rd < 0.60:
                        px(im, x, y, k_warm if u < 0.6 else k_lit1)
                    else:
                        px(im, x, y, k_top if u < 0.65 else k_lit2)
                continue

            # Immediately below the 3/4 ellipse front lip: 1px capital necking shadow
            if (x, y - 1) in cap_pts:
                px(im, x, y, k_seam if u < 0.55 else k_drk)
                continue

            right_open = x == 31 or not col_mask[y][x + 1]
            left_open = x == 0 or not col_mask[y][x - 1]
            bot_open = y == 47 or not col_mask[y + 1][x]

            if right_open:
                px(im, x, y, k_out if y > 18 else k_shd)
                continue
            if bot_open and y >= 44:
                px(im, x, y, k_out if u > 0.35 else k_shd)
                continue
            if left_open:
                px(im, x, y, k_top if y < 34 else k_warm)
                continue

            # Horizontal flowstone drapery rings
            if y in ring_rows:
                # Staggered icicle-fold scallops along the ring!
                scallop = (x % 4 == 0)
                if scallop and u < 0.65:
                    col = k_lit2
                else:
                    col = k_seam if u < 0.48 else (k_drk if u < 0.80 else k_void)
                px(im, x, y, col)
                continue

            if (y - 1) in ring_rows and u < 0.62:
                px(im, x, y, k_wet if u < 0.32 else k_top)
                continue

            # Continuous vertical mineral calcite flutes & deep recesses
            rel_flute = int(round(u * 6.0))
            in_groove = (x in (xl + 3, xl + 6, xl + 9, xl + 12, xl + 15)) and (x < xr - 1)
            on_rib = (x in (xl + 1, xl + 2, xl + 4, xl + 7, xl + 10)) and (x < xr - 2)

            if in_groove:
                col = k_mid2 if u < 0.35 else (k_mid1 if u < 0.65 else k_drk)
            elif on_rib and u < 0.42:
                # Glossy wet mineral highlight along sunlit left flutes & damp base
                if (y > 34 or (10 <= y <= 28 and x <= xl + 2)) and y % 4 == 1:
                    col = k_spec
                else:
                    col = k_wet if u < 0.25 else k_top
            elif u < 0.32:
                col = k_top
            elif u < 0.58:
                col = k_lit2 if (x + y + rel_flute) % 3 != 0 else k_warm
            elif u < 0.80:
                col = k_mid2 if y < 38 else k_mid1
            else:
                col = k_drk
            px(im, x, y, col)

    # Hanging stalactite curtain tips dripping off upper capital flare (y=11..18)
    for sx, sy0, sl in [(7, 11, 5), (11, 13, 6), (16, 14, 5), (21, 13, 5), (24, 11, 4)]:
        for dy in range(sl):
            yy = sy0 + dy
            if dy < sl - 1:
                px(im, sx, yy, k_wet if sx < 17 else k_lit1)
                px(im, sx + 1, yy, k_drk if sx < 20 else k_shd)
            else:
                px(im, sx, yy, k_spec if sx < 15 else k_mid2)

    return im


# ==============================================================================
# BIOME 2: VOLCANIC CAVE (4)
# ==============================================================================

# ------------------------------------------------------------------------------
# 5. cave-arch-volcanic.png (48x48, 3x3)
#    Imposing Hero-scale jagged dark-basalt volcanic cavern arch with glowing
#    orange-amber crack veins, thick 3/4 basalt brow, and >=24x26px dark mouth
# ------------------------------------------------------------------------------
def gen_cave_arch_volcanic() -> Image.Image:
    im = new_canvas(48, 48)

    b_void = R["kuro"][0]       # #14121f deep basalt void
    b_shd = R["kuro"][1]        # #201e30 dark basalt shadow
    b_drk = R["kuro"][2]        # #2f2e42 volcanic dark slate
    b_mid = R["kuro"][3]        # #414257 mid basalt facet
    b_lit = R["kuro"][4]        # #575a6c lit basalt edge
    b_top = R["kuro"][5]        # #727685 3/4 top cooling-slab plane
    b_hi = R["kuro"][6]         # #949aa2 sharp volcanic ridge highlight
    b_spec = R["ibushi"][6]     # #bdbcb6 razor sunlit volcanic crag edge

    e_glow0 = R["red"][0]       # #3a1030 deep crimson throat warmth
    e_glow1 = R["red"][1]       # #641a30 warm roasted basalt bounce
    e_red = R["red"][3]         # #b84434 glowing ember crack
    e_org = R["orange"][3]      # #d07a2c bright ember orange
    e_amb = R["orange"][4]      # #e8a448 molten ember core
    e_yel = R["yellow"][4]      # #ecd060 incandescent ember spark

    # 1) Grounded dark volcanic abutment shadows + roasted cavern threshold (y=41..47)
    paint_ground_shadow(im, 7.2, 44.6, 6.8, 2.3, b_void, b_shd, seed=61)
    paint_ground_shadow(im, 40.8, 44.6, 6.8, 2.3, b_void, b_shd, seed=73)
    for y in range(41, 47):
        for x in range(10, 38):
            dx = (x - 23.5) / 14.2
            dy = (y - 43.8) / 3.0
            if dx * dx + dy * dy <= 1.0:
                px(im, x, y, b_void if y <= 44 else e_glow0)

    # 2) Grand Hero-Scale Dark Volcanic Mouth (x=11..36 -> 26px wide, y=14..45 -> 32px tall!)
    for y in range(13, 46):
        for x in range(11, 37):
            dx = (x - 23.5) / 13.2
            if y < 13.0 + 4.8 * (dx * dx):
                continue
            if x <= 14:
                # 3/4 receding inner left volcanic tunnel wall warmed by deep magma bounce below!
                if x <= 12 and y < 44:
                    col = e_glow1 if y >= 35 else (e_glow0 if y >= 26 else b_shd)
                elif x == 13 and y < 43:
                    col = e_glow0 if y >= 31 else (b_shd if y < 24 else b_void)
                else:
                    col = e_glow0 if (x == 14 and y >= 37 and y % 2 == 0) else b_void
                px(im, x, y, col)
            elif y >= 42:
                # Roasted basalt threshold slabs & faint glowing ember seam disappearing into void
                if y == 45 and 13 <= x <= 34:
                    col = e_glow1 if (x in (17, 23, 24, 30)) else (e_glow0 if x % 2 == 0 else b_void)
                elif y == 44 and x in (18, 22, 23, 27, 31):
                    col = e_red if x == 23 else e_glow0
                elif y == 43 and x in (20, 21, 25, 26):
                    col = e_glow0
                else:
                    col = b_void
                px(im, x, y, col)
            else:
                px(im, x, y, b_void)

    # 3) Imposing Jagged 3/4 Fractured Dark-Basalt Arch Body (8px 3/4 upper slab + 5px lintel + jagged piers)
    arch_mask = [[False] * 48 for _ in range(48)]
    for y in range(1, 46):
        for x in range(1, 47):
            # Angular jagged volcanic crag skyline with sharp basaltic horns
            jag = -1.1 if x in (11, 20, 28, 36) else (((x * 7) % 5) * 0.28 - 0.35)
            top_crag = 1.4 + abs(x - 23.5) * 0.05 + jag
            if x < 9:
                top_crag += (9 - x) * 0.58
            if x > 38:
                top_crag += (x - 38) * 0.62

            # Angular stepped volcanic buttress flanks (flaring into grounded basalt spurs below y=33)
            if y < 8:
                in_l, in_r = 3, 3
            elif y < 17:
                in_l, in_r = 2, 2
            elif y < 33:
                in_l = 1 + (1 if y in (21, 28) else 0)
                in_r = 1 + (1 if y in (22, 29) else 0)
            else:
                in_l = 0 if (35 <= y <= 43) else 1
                in_r = 0 if (36 <= y <= 43) else 1

            left_b = 1 + in_l
            right_b = 46 - in_r
            if y < top_crag or x < left_b or x > right_b:
                continue

            # Jagged angular polygonal volcanic tunnel vault opening:
            #   x=11..36 (26px wide!), apex y=14..45 (32px tall!), >=24x28px unobstructed rectangle
            dx = (x - 23.5) / 13.0
            vault_jag = -0.55 if x in (15, 19, 24, 28, 32) else 0.30
            arch_roof = 13.6 + 5.0 * (dx * dx) + vault_jag
            if abs(dx) < 1.0 and y >= arch_roof:
                continue
            if y == 45 and x in (1, 2, 10, 37, 45, 46):
                continue
            arch_mask[y][x] = True

    # Multi-tier angular Voronoi basalt fracture blocks across the entire 48x48 arch
    facets = [
        # Upper crown & lintel keystone blocks
        (8.0,  6.5, 4), (16.5, 6.0, 4), (24.0, 11.5, 3), (31.0, 6.0, 3), (39.5, 7.0, 2),
        (5.5, 13.5, 4), (12.0, 13.0, 3), (18.5, 13.5, 3), (29.5, 13.5, 2), (35.5, 13.0, 2), (42.0, 14.0, 1),
        # Upper-mid left & right basalt piers
        (4.5, 21.0, 4), (9.0,  20.5, 3), (38.5, 20.5, 2), (43.0, 21.5, 1),
        # Lower-mid left & right basalt piers
        (4.5, 29.5, 3), (8.8,  29.0, 2), (38.8, 29.0, 2), (43.2, 30.0, 1),
        # Flared basal volcanic buttress blocks
        (3.8, 37.5, 3), (8.5,  37.0, 2), (39.0, 37.0, 1), (43.5, 38.0, 0),
        (4.5, 43.0, 2), (8.8,  43.0, 1), (38.8, 43.0, 1), (43.0, 43.5, 0),
    ]
    tones = [b_shd, b_drk, b_mid, b_lit, b_top]

    for y in range(1, 46):
        for x in range(1, 47):
            if not arch_mask[y][x]:
                continue
            top_open = y == 0 or not arch_mask[y - 1][x]
            bot_open = y == 47 or not arch_mask[y + 1][x]
            left_open = x == 0 or not arch_mask[y][x - 1]
            right_open = x == 47 or not arch_mask[y][x + 1]

            top_y = y
            while top_y > 0 and arch_mask[top_y - 1][x]:
                top_y -= 1
            depth = y - top_y
            # Thick 8px 3/4 sloped upper cooling-basalt brow slab!
            table_d = 8 if 10 <= x <= 37 else (6 if 6 <= x <= 41 else 5)

            if right_open and x > 38:
                px(im, x, y, b_void if y > 15 else b_shd)
                continue
            if bot_open and y >= 44:
                px(im, x, y, b_void)
                continue
            if left_open and x < 10:
                px(im, x, y, b_hi if depth <= table_d else b_lit)
                continue

            # Inner arch brow & throat cheeks (warmed by deep volcanic ember bounce!)
            if bot_open and 11 <= x <= 36 and y < 24:
                px(im, x, y, e_glow1 if (16 <= x <= 31) else b_void)
                continue
            if right_open and x <= 14 and y >= 17:
                px(im, x, y, e_glow1 if y >= 36 else (e_glow0 if y >= 26 else b_void))
                continue
            if left_open and x >= 33 and y >= 17:
                px(im, x, y, e_glow1 if y >= 34 else (b_mid if y < 24 else b_drk))
                continue

            # 3/4 Fractured Upper Basalt Brow Crown (9px deep!)
            if depth < table_d:
                u_all = (x - 3) / 42.0
                roof_step_y = 4 + int(round(0.9 * math.sin(x * 0.26 + 0.8)))
                if top_open:
                    col = b_spec if u_all < 0.25 else (b_hi if u_all < 0.54 else b_top)
                elif depth == table_d - 1:
                    # Sharp sunlit basalt cliff brow edge!
                    col = b_spec if u_all < 0.28 else (b_hi if u_all < 0.62 else (b_top if u_all < 0.85 else b_lit))
                elif depth == roof_step_y and 7 <= x <= 40:
                    col = b_drk if u_all > 0.46 else b_mid
                elif depth == roof_step_y + 1 and 7 <= x <= 35:
                    col = b_hi if u_all < 0.45 else b_top
                else:
                    n = _hash2d(x // 3, y // 2, 67)
                    if u_all < 0.46:
                        col = b_top if n > 0.24 else b_lit
                    elif u_all < 0.80:
                        col = b_lit if n > 0.34 else b_mid
                    else:
                        col = b_mid
                px(im, x, y, col)
                continue

            if depth == table_d:
                px(im, x, y, b_shd if x < 29 else b_void)
                continue

            # Angular basalt Voronoi blocks with crisp cooling-joint crevices & top-left ridge bevels
            dists = sorted((((x - fx) ** 2 + (y - fy) ** 2, fl, fx, fy) for fx, fy, fl in facets), key=lambda t: t[0])
            (d0, l0, fx0, fy0), (d1, l1, fx1, fy1) = dists[0], dists[1]
            col = tones[l0]
            if abs(math.sqrt(d0) - math.sqrt(d1)) < 0.64:
                if fx0 < fx1 or fy0 < fy1:
                    col = b_shd if l0 <= 2 else b_drk
                else:
                    col = b_hi if (l0 >= 3 and x < 16) else (b_top if l0 >= 2 else b_lit)
            px(im, x, y, col)

    # 4) Jagged volcanic basalt fangs protruding along the arch soffit over the 26x32px dark mouth
    for fx, fy0, fl in [(15, 15, 3), (20, 14, 3), (27, 14, 3), (32, 15, 3)]:
        for dy in range(fl):
            px(im, fx, fy0 + dy, b_lit if dy < fl - 1 else e_glow1)
            px(im, fx + 1, fy0 + dy, b_void)

    # 5) Branching Glowing Orange-Amber Magma Crack Veins pulsing across brow & both piers!
    ember_cracks = [
        # Brow keystone branching fissure (y=6..12)
        [
            (17, 6, e_red), (18, 7, e_org), (19, 8, e_amb), (20, 9, e_yel),
            (21, 10, e_amb), (21, 11, e_org), (22, 12, e_red),
            (19, 10, e_org), (18, 11, e_red),
        ],
        # Upper-right 3/4 basalt crown cooling fissure
        [
            (30, 5, e_red), (31, 6, e_org), (32, 6, e_amb), (33, 7, e_org), (34, 8, e_red),
        ],
        # Left basalt pier long branching magma vein (y=17..38)
        [
            (5, 17, e_red), (5, 18, e_org), (6, 19, e_amb), (6, 20, e_yel),
            (7, 21, e_amb), (7, 22, e_org), (7, 23, e_amb), (6, 24, e_org),
            (6, 25, e_red), (5, 27, e_red), (5, 28, e_org), (6, 29, e_amb),
            (6, 30, e_yel), (7, 31, e_amb), (7, 32, e_org), (8, 33, e_red),
            (5, 31, e_org), (4, 32, e_red), (4, 36, e_red), (5, 37, e_org), (6, 38, e_red),
        ],
        # Right basalt pier glowing amber crack network (y=19..40)
        [
            (40, 19, e_red), (40, 20, e_org), (41, 21, e_amb), (41, 22, e_yel),
            (42, 23, e_amb), (42, 24, e_org), (41, 25, e_red),
            (39, 22, e_org), (38, 23, e_red),
            (39, 29, e_red), (40, 30, e_org), (40, 31, e_amb), (41, 32, e_yel),
            (41, 33, e_amb), (42, 34, e_org), (42, 35, e_red),
            (39, 33, e_org), (38, 34, e_red), (40, 38, e_red), (41, 39, e_org), (41, 40, e_red),
        ],
    ]
    for crack in ember_cracks:
        # Warm roasted crimson-basalt halo around each glowing crack pixel
        for cx, cy, _ in crack:
            for ox, oy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                nx, ny = cx + ox, cy + oy
                if 0 <= nx < 48 and 0 <= ny < 48 and arch_mask[ny][nx]:
                    px(im, nx, ny, e_glow1 if (ox < 0 or oy < 0) else e_glow0)
        for cx, cy, ec in crack:
            px(im, cx, cy, ec)

    return im


# ------------------------------------------------------------------------------
# 6. basalt-column-cluster.png (32x48, 2x3)
#    Stepped hexagonal dark basalt rock pillars (Giant's Causeway style, crisp 3/4 hex tops!)
# ------------------------------------------------------------------------------
def gen_basalt_column_cluster() -> Image.Image:
    im = new_canvas(32, 48)

    b_void = R["kuro"][0]       # #14121f crisp inter-column joint & base contour
    b_shd = R["kuro"][1]        # #201e30 shaded right hex prism face
    b_drk = R["kuro"][2]        # #2f2e42 lower/shaded front face
    b_mid = R["kuro"][3]        # #414257 mid front hex prism face
    b_lit = R["kuro"][4]        # #575a6c sunlit front-left hex prism face
    b_top1 = R["kuro"][5]       # #727685 3/4 hexagonal top plane
    b_top2 = R["ibushi"][5]     # #9c9ca0 bright 3/4 hex top table
    b_hi = R["ibushi"][6]       # #bdbcb6 crisp 1px front-left hex rim bevel

    # Grounded dark basalt contact shadow (y=41..46)
    paint_ground_shadow(im, 16.0, 43.8, 13.0, 2.8, b_void, b_shd, seed=83)

    def paint_hex_column(cx: int, y_top: int, y_bot: int, hw: int, bright_top: bool = True) -> None:
        """Draws a single Giant's Causeway hexagonal basalt prism with a crisp 5px 3/4 hex top cap
        and 3 distinct vertical prism facets (front-left lit, center mid, front-right shaded).
        """
        # 3/4 foreshortened hexagon top table (5 rows tall: y_top .. y_top+4):
        # row 0: [cx-hw+2 .. cx+hw-2] (back edge)
        # row 1: [cx-hw+1 .. cx+hw-1]
        # row 2: [cx-hw   .. cx+hw  ] (widest left/right corners)
        # row 3: [cx-hw+1 .. cx+hw-1]
        # row 4: [cx-hw+2 .. cx+hw-2] (front edge!)
        # Vertical shaft descends from row 2..y_bot across [cx-hw .. cx+hw], partitioned into 3 prism faces:
        #   Face L (sunlit front-left): [cx-hw .. cx-hw//2]
        #   Face C (center front):      [cx-hw//2+1 .. cx+hw//2-1]
        #   Face R (shaded front-right):[cx+hw//2 .. cx+hw]
        x_l = cx - hw
        x_m1 = cx - max(1, hw // 3)
        x_m2 = cx + max(1, hw // 3)
        x_r = cx + hw

        # 1) Paint 3 vertical prism faces from y_top+2 down to y_bot
        for y in range(y_top + 2, y_bot + 1):
            # Subtle horizontal chisel cooling-joint cross-fracture every ~9px
            cross_seam = ((y - y_top) in (11, 21, 30)) and (y < y_bot - 2)
            below_seam = ((y - y_top - 1) in (11, 21, 30)) and (y < y_bot - 1)

            for x in range(x_l, x_r + 1):
                # Follow hexagonal lower base bevel on last 2 rows so base sits as a true 3/4 hex!
                if y == y_bot and (x <= x_l + 1 or x >= x_r - 1):
                    continue
                if y == y_bot - 1 and (x == x_l or x == x_r):
                    continue

                is_bottom_lip = (
                    (y == y_bot)
                    or (y == y_bot - 1 and (x == x_l + 1 or x == x_r - 1))
                    or (y == y_bot - 2 and (x == x_l or x == x_r))
                )
                if is_bottom_lip or x == x_r:
                    px(im, x, y, b_void)
                    continue
                if x == x_l:
                    px(im, x, y, b_lit if y < y_bot - 6 else b_mid)
                    continue

                if cross_seam:
                    col = b_drk if x <= x_m1 else (b_shd if x <= x_m2 else b_void)
                elif below_seam and x <= x_m2:
                    col = b_top1 if x <= x_m1 else b_lit
                elif x < x_m1:
                    # Front-left sunlit prism face
                    col = b_lit if (y - y_top) < 22 else b_mid
                elif x == x_m1:
                    # Crisp vertical front-left arris ridge!
                    col = b_top1 if (y - y_top) < 18 else b_lit
                elif x <= x_m2:
                    # Front-center prism face
                    col = b_mid if (y - y_top) < 26 else b_drk
                else:
                    # Front-right shaded prism face
                    col = b_shd if x < x_r - 1 else b_void
                px(im, x, y, col)

        # 2) Paint crisp 5px-tall 3/4 hexagonal top cap (y_top .. y_top+4)
        hex_insets = [2, 1, 0, 1, 2]
        for dy, ins in enumerate(hex_insets):
            yy = y_top + dy
            hx0, hx1 = x_l + ins, x_r - ins
            for x in range(hx0, hx1 + 1):
                u = (x - x_l) / max(1, x_r - x_l)
                is_back = (dy == 0) or (dy in (1, 2) and (x == hx0 or x == hx1))
                is_front = (dy == 4) or (dy == 3 and (x == hx0 or x == hx1))
                if is_front:
                    # Bright 1px front hexagonal bevel rim + 1px dark under-lip immediately below!
                    px(im, x, yy, b_hi if (u < 0.65 and bright_top) else b_top2)
                    if yy + 1 <= y_bot:
                        px(im, x, yy + 1, b_drk if x <= x_m1 else (b_shd if x <= x_m2 else b_void))
                elif is_back:
                    px(im, x, yy, b_top2 if (u < 0.45 and bright_top) else (b_top1 if u < 0.8 else b_mid))
                else:
                    # Subtle slightly dished Giant's Causeway ball-and-socket weathering in center of hex!
                    dished = (dy == 2 and hx0 + 2 <= x <= hx1 - 2)
                    if dished:
                        col = b_top1 if bright_top else b_lit
                    else:
                        col = (b_top2 if u < 0.62 else b_top1) if bright_top else (b_top1 if u < 0.6 else b_lit)
                    px(im, x, yy, col)

            # Dark inter-column vertical boundary seam on outer flanks so packed columns separate cleanly!
            if dy >= 2:
                if hx0 - 1 >= 2 and im.getpixel((hx0 - 1, yy))[3] == 255:
                    px(im, hx0, yy, b_void)
                if hx1 + 1 < 30 and im.getpixel((hx1 + 1, yy))[3] == 255:
                    px(im, hx1, yy, b_void)

    # Paint 8 tightly-packed stepped Giant's Causeway hexagonal pillars strictly back-to-front!
    # Back row (tallest monoliths)
    paint_hex_column(cx=14, y_top=2,  y_bot=38, hw=5, bright_top=True)   # Hero tallest back-center hex column
    paint_hex_column(cx=22, y_top=7,  y_bot=40, hw=4, bright_top=True)   # Back-right tall hex column
    paint_hex_column(cx=7,  y_top=10, y_bot=40, hw=4, bright_top=True)   # Back-left tall hex column

    # Mid row (stepped mid-height hex columns)
    paint_hex_column(cx=18, y_top=15, y_bot=43, hw=5, bright_top=True)   # Mid-right stepped hex column
    paint_hex_column(cx=10, y_top=18, y_bot=43, hw=4, bright_top=True)   # Mid-left stepped hex column
    paint_hex_column(cx=25, y_top=22, y_bot=43, hw=3, bright_top=False)  # Outer-right lower hex step

    # Foreground row (low stepped hex plinths inviting 3/4 stair-step read!)
    paint_hex_column(cx=6,  y_top=28, y_bot=44, hw=3, bright_top=True)   # Front-left low hex step
    paint_hex_column(cx=14, y_top=27, y_bot=45, hw=4, bright_top=True)   # Center-front hero hex step
    paint_hex_column(cx=21, y_top=32, y_bot=45, hw=4, bright_top=False)  # Front-right lowest hex step

    # Faint volcanic ember glow peeking deep inside one lower base joint (x=17..18, y=41..43)
    px(im, 18, 41, R["red"][2])
    px(im, 18, 42, R["orange"][3])
    px(im, 18, 43, R["red"][1])
    px(im, 17, 42, R["red"][1])

    return im


# ------------------------------------------------------------------------------
# 7. magma-vent-fissure.png (32x32, 2x2)
#    Cracked volcanic floor mound with glowing orange-yellow magma fissure crater
# ------------------------------------------------------------------------------
def gen_magma_vent_fissure() -> Image.Image:
    im = new_canvas(32, 32)

    b_void = R["kuro"][0]       # #14121f
    b_shd = R["kuro"][1]        # #201e30
    b_drk = R["kuro"][2]        # #2f2e42
    b_mid = R["kuro"][3]        # #414257
    b_lit = R["kuro"][4]        # #575a6c
    b_top = R["kuro"][5]        # #727685

    r_dark = R["red"][0]        # #3a1030 roasted basalt shadow
    r_warm = R["red"][1]        # #641a30 heated crater wall
    r_rim = R["red"][2]         # #8e2a30 glowing red slag rim
    m_red = R["red"][3]         # #b84434 cooling lava crust edge
    m_org1 = R["orange"][3]     # #d07a2c molten orange magma
    m_org2 = R["orange"][4]     # #e8a448 bright lava glow
    m_yel1 = R["yellow"][4]     # #ecd060 incandescent yellow-gold magma
    m_yel2 = R["yellow"][5]     # #f8eca0 white-hot magma heart

    # 1) Grounded dark volcanic slag shadow (y=23..30)
    paint_ground_shadow(im, 16.0, 26.8, 13.8, 3.6, b_void, r_dark, seed=97)

    # 2) Blistered 3/4 dark basalt tumulus / volcanic vent mound (x=2..29, y=5..29)
    mound_lobes = [
        (15.8, 18.0, 13.0, 10.5),
        (9.5,  20.5, 7.5,  7.2),
        (22.5, 19.5, 7.5,  7.6),
    ]
    mound_mask = [[False] * 32 for _ in range(32)]
    for y in range(5, 30):
        for x in range(2, 30):
            crag = 0.06 * math.sin(x * 0.9 + y * 0.7) + 0.04 * math.cos(y * 1.3 - x * 0.5)
            d = min(math.hypot((x - cx) / rx, (y - cy) / ry) for cx, cy, rx, ry in mound_lobes)
            if d + crag <= 1.0 and y <= 28:
                mound_mask[y][x] = True

    # Paint rugged stepped basaltic slag slopes (before carving incandescent crater & radial fissures)
    for y in range(5, 29):
        for x in range(2, 30):
            if not mound_mask[y][x]:
                continue
            is_edge = not (
                mound_mask[y - 1][x] and mound_mask[y + 1][x] and mound_mask[y][x - 1] and mound_mask[y][x + 1]
            )
            dx = (x - 15.8) / 13.0
            dy = (y - 17.0) / 10.5
            if is_edge:
                if y >= 26 or dx > 0.55:
                    px(im, x, y, b_void)
                elif dx < -0.2 and dy < 0.2:
                    px(im, x, y, b_lit)
                else:
                    px(im, x, y, b_shd)
                continue

            # Stepped concentric lava-crust ridges around the vent cone
            r_cone = math.hypot(dx, dy * 1.15)
            sun = -0.55 * dx - 0.50 * dy + 0.12 * math.sin(r_cone * 14.0)
            if sun > 0.36:
                col = b_top if r_cone < 0.68 else b_lit
            elif sun > 0.08:
                col = b_lit if (x + y) % 3 != 0 else b_mid
            elif sun > -0.20:
                col = b_mid if r_cone < 0.75 else b_drk
            else:
                col = b_drk if sun > -0.42 else b_shd
            px(im, x, y, col)

    # 3) Carve 3/4 sunken volcanic vent caldera at top of mound (cx=15.8, cy=14.2, rx=7.4, ry=4.4)
    #    Show 2-3px inner back crater cliff wall (y=9..12) lit from below by molten magma!
    for y in range(9, 20):
        for x in range(7, 25):
            dx = (x - 15.8) / 7.4
            dy = (y - 14.2) / 4.3
            jag = 0.08 * math.sin(x * 1.7 + y * 1.1)
            r = math.hypot(dx, dy) + jag
            if r > 1.05:
                continue
            if r > 0.88:
                # Outer sharp crater rim catching fiery upward magma glow!
                px(im, x, y, m_org1 if dy > 0.3 else (r_rim if dx < 0.3 else r_warm))
                continue

            # Inside caldera: upper 2-3px is the 3/4 vertical back crater wall above the molten pool!
            pool_dy = (y - 15.2) / 3.1
            pool_r = math.hypot(dx * 1.04, pool_dy) + jag * 0.7
            if y <= 12 or pool_r > 1.0:
                # Vertical roasted inner back wall of the crater (proves 3/4 top-down depth!)
                px(im, x, y, r_rim if y == 12 else (r_warm if dx < 0.25 else r_dark))
            else:
                # Boiling incandescent magma pool inside the caldera!
                if pool_r < 0.36:
                    col = m_yel2
                elif pool_r < 0.62:
                    col = m_yel1 if (x + y) % 4 != 0 else m_org2
                elif pool_r < 0.84:
                    col = m_org2 if pool_dy < 0.2 else m_org1
                else:
                    col = m_red
                # Dark floating cooled basalt crust island speck in magma pool for realism!
                if (x, y) in ((18, 15), (19, 15)):
                    col = r_dark
                px(im, x, y, col)

    # 4) Branching jagged glowing magma fissures splitting the mound slopes + front lava breach!
    fissure_branches = [
        # Front-left main lava breach spilling out of crater lip down slope (y=18..26)
        [(14, 18, 2), (13, 19, 2), (13, 20, 2), (12, 21, 2), (11, 22, 1), (11, 23, 1), (10, 24, 1), (10, 25, 0)],
        # Front-right jagged fissure branch
        [(18, 18, 1), (19, 19, 2), (20, 20, 1), (21, 21, 1), (22, 22, 1), (23, 23, 0), (24, 24, 0)],
        # Upper-left crust crack
        [(9, 13, 1), (7, 13, 0), (6, 12, 0), (5, 12, 0)],
        # Upper-right crust crack
        [(23, 14, 1), (24, 14, 0), (26, 13, 0)],
        # Secondary front-center hairline crack
        [(16, 19, 1), (16, 20, 1), (17, 21, 0), (17, 22, 0), (16, 23, 0)],
    ]
    for branch in fissure_branches:
        # Roasted crimson halo on rock lips bordering the crack
        for fx, fy, tier in branch:
            for ox, oy in [(-1, 0), (1, 0), (0, -1), (0, 1), (2, 0)]:
                nx, ny = fx + ox, fy + oy
                if 0 <= nx < 32 and 0 <= ny < 32 and mound_mask[ny][nx]:
                    cur = im.getpixel((nx, ny))
                    if cur in (b_void, b_shd, b_drk, b_mid, b_lit, b_top):
                        px(im, nx, ny, r_warm if tier >= 1 else r_dark)
        for fx, fy, tier in branch:
            if tier == 2:
                px(im, fx, fy, m_yel1)
                px(im, fx + 1, fy, m_org2)
                px(im, fx - 1, fy, m_red)
            elif tier == 1:
                px(im, fx, fy, m_org2)
                px(im, fx + 1, fy, m_red)
            else:
                px(im, fx, fy, m_org1 if (fx + fy) % 2 == 0 else m_red)

    return im


# ------------------------------------------------------------------------------
# 8. obsidian-spire.png (32x48, 2x3)
#    Sharp faceted glassy dark purple-black obsidian crystal rock spire
# ------------------------------------------------------------------------------
def gen_obsidian_spire() -> Image.Image:
    im = new_canvas(32, 48)

    o_blk = R["kuro"][0]        # #14121f razor-dark volcanic glass core
    o_ink0 = R["ink"][0]        # #1a1226 deep obsidian violet-black
    o_ink1 = R["ink"][1]        # #2b203f rich dark amethyst-obsidian
    o_ink2 = R["ink"][2]        # #3d2f52 mid purple-obsidian sheen
    o_pur = R["stone"][1]       # #4a3a52 smoky violet glass plane
    o_plum = R["pink"][0]       # #3c1c38 warm purple-wine glass reflection
    o_nav = R["navy"][1]        # #181c4c cold midnight glass shadow
    o_gl1 = R["kawara"][4]      # #6a7592 cool slate glass reflection
    o_gl2 = R["kawara"][5]      # #8a94a8 bright glass bevel reflection
    o_gl3 = R["kawara"][6]      # #adb3ba sharp obsidian edge sheen
    o_spec = R["white"][5]      # #f2eeea razor specular glass glint

    # 1) Grounded dark volcanic shadow + rough basalt collar stones (y=39..46)
    paint_ground_shadow(im, 16.0, 43.8, 12.6, 2.7, o_blk, o_ink0, seed=109)

    def paint_obsidian_shard(
        x_tip: float,
        y_tip: int,
        x_base: float,
        y_base: int,
        hw_base: float,
        hero: bool = False,
    ) -> None:
        """Draws a razor-sharp multi-faceted volcanic glass spire with splayed crystal taper,
        chiseled conchoidal fracture steps, and lustrous dark purple-black glass reflections.
        """
        span_y = max(1, y_base - y_tip)
        pts: set[tuple[int, int]] = set()
        row_x: dict[int, tuple[int, int, int]] = {}

        for y in range(y_tip, y_base + 1):
            t = (y - y_tip) / span_y
            cx = x_tip + (x_base - x_tip) * t
            # Continuous crystalline taper from razor tip down to wider rooted base + conchoidal step!
            step_notch = -0.55 if (hero and 0.44 < t < 0.50) else 0.0
            hw = 0.35 + (hw_base - 0.35) * (t ** 0.78) + step_notch
            xl = int(round(cx - hw))
            xr = int(round(cx + hw))
            if y == y_tip:
                xl = xr = int(round(x_tip))
            xm = int(round(xl + (xr - xl) * 0.43))
            row_x[y] = (xl, xm, xr)
            for x in range(xl, xr + 1):
                if y == y_base and (x == xl or x == xr) and (xr - xl) >= 4:
                    continue
                pts.add((x, y))

        shoulder_y = y_tip + max(3, int(span_y * 0.24))

        for y in range(y_tip, y_base + 1):
            xl, xm, xr = row_x[y]
            t = (y - y_tip) / span_y
            for x in range(xl, xr + 1):
                if (x, y) not in pts:
                    continue
                left_o = (x - 1, y) not in pts
                right_o = (x + 1, y) not in pts
                bot_o = (x, y + 1) not in pts

                if bot_o and y >= y_base - 1:
                    px(im, x, y, o_blk)
                    continue
                if right_o:
                    px(im, x, y, o_blk if y > y_tip + 4 else o_ink1)
                    continue
                if left_o:
                    # Razor sunlit left volcanic-glass edge!
                    px(im, x, y, o_gl3 if t < 0.52 else (o_gl1 if t < 0.80 else o_ink2))
                    continue

                # Upper 3/4 oblique chiseled pyramidal crystal termination facets (y <= shoulder_y)!
                if y <= shoulder_y:
                    if x <= xm:
                        col = o_spec if (y <= y_tip + 3 or x == xm) else o_gl3
                    else:
                        col = o_pur if x == xm + 1 else o_ink1
                    px(im, x, y, col)
                    continue

                # Diagonal shoulder bevel + mid-shaft conchoidal fracture shelf on hero spire
                shoulder_line = shoulder_y + abs(x - xm) // 2
                mid_fracture = y_tip + int(span_y * 0.50) + (x - xm) // 2
                if y == shoulder_line or (hero and y == mid_fracture and x <= xm + 2):
                    px(im, x, y, o_spec if x <= xm else o_gl1)
                    continue

                # Central vertical prism ridge arris (continuous lustrous obsidian highlight!)
                if x == xm:
                    col = o_spec if (hero and t < 0.55) else (o_gl3 if t < 0.72 else o_pur)
                    px(im, x, y, col)
                    continue

                # Sleek vertical glassy purple-black planes (graduated sheen, zero window stripes!)
                if x < xm:
                    u_l = (xm - x) / max(1, xm - xl)
                    if t < 0.45 and u_l < 0.45:
                        col = o_gl2 if hero else o_gl1
                    elif t < 0.68:
                        col = o_pur if u_l < 0.55 else o_ink2
                    else:
                        col = o_ink2 if u_l < 0.5 else o_ink1
                    px(im, x, y, col)
                else:
                    if x == xm + 1:
                        col = o_blk
                    elif t < 0.55 and x == xm + 2:
                        col = o_plum
                    elif x < xr - 1:
                        col = o_ink1 if (y % 5 != 0) else o_nav
                    else:
                        col = o_ink0
                    px(im, x, y, col)

    # Splayed natural volcanic-glass crystal cluster erupting outward from dark basalt host rock!
    paint_obsidian_shard(x_tip=25.0, y_tip=13, x_base=20.5, y_base=42, hw_base=4.0, hero=False)
    paint_obsidian_shard(x_tip=6.2,  y_tip=11, x_base=11.0, y_base=42, hw_base=4.2, hero=False)
    paint_obsidian_shard(x_tip=15.5, y_tip=2,  x_base=15.8, y_base=43, hw_base=5.6, hero=True)
    paint_obsidian_shard(x_tip=4.5,  y_tip=26, x_base=9.5,  y_base=44, hw_base=2.8, hero=False)
    paint_obsidian_shard(x_tip=26.8, y_tip=27, x_base=21.8, y_base=44, hw_base=2.7, hero=False)
    paint_obsidian_shard(x_tip=13.5, y_tip=25, x_base=14.8, y_base=45, hw_base=3.0, hero=False)

    # Craggy organic dark basalt host-rock collar cradling the obsidian cluster base (y=38..45)
    collar_lobes = [(8.5, 42.5, 5.2, 3.0), (15.8, 43.2, 5.6, 2.8), (23.0, 42.6, 5.0, 2.9)]
    for y in range(39, 46):
        for x in range(3, 29):
            d = min(math.hypot((x - cx) / rx, (y - cy) / ry) for cx, cy, rx, ry in collar_lobes)
            if d <= 1.0:
                if y >= 44 or d > 0.85:
                    px(im, x, y, o_blk)
                elif y <= 41:
                    px(im, x, y, R["kuro"][4] if x < 18 else R["kuro"][3])
                else:
                    px(im, x, y, R["kuro"][2] if x < 19 else R["kuro"][1])

    return im


# ==============================================================================
# BIOME 3: ICE CAVERN (4)
# ==============================================================================

# ------------------------------------------------------------------------------
# 9. cave-arch-ice.png (48x48, 3x3)
#    Dramatic Hero-scale glacial ice cavern arch with frosted 3/4 snow-and-ice
#    brow, crisp hanging icicles framing the top of a >=24x26px dark frost mouth
# ------------------------------------------------------------------------------
def gen_cave_arch_ice() -> Image.Image:
    im = new_canvas(48, 48)

    i_void = R["glass"][0]      # #0e1630 deep frigid abyssal cave throat
    i_abyss = R["blue"][0]      # #101a40 dark sapphire inner cave
    i_deep = R["glass"][1]      # #162a4a deep glacial shadow
    i_shd = R["glass"][2]       # #224868 shaded glacier ice
    i_mid = R["glass"][3]       # #346a86 mid teal-blue glacier ice
    i_cyn = R["glass"][4]       # #5490a8 rich glacial cyan
    i_lit = R["glass"][5]       # #86b8c8 bright translucent cyan ice
    i_ice = R["glass"][6]       # #c4e0e4 pale frost-cyan glint
    i_blu = R["blue"][4]        # #6c98cc alpine ice-blue facet
    i_sky = R["blue"][5]        # #a0c0e0 frosted ice-blue

    s_out = R["tile"][2]        # #3e5070 slate-blue snow contour
    s_lip = R["coolwhite"][1]   # #8088a0 cool snow shadow lip
    s_shd = R["coolwhite"][3]   # #c4cad6 snow half-shadow
    s_mid = R["coolwhite"][4]   # #dde2e8 snow mid
    s_lit = R["coolwhite"][5]   # #eef2f2 bright snow
    s_wht = R["white"][6]       # #fcfaf4 crisp sunlit frost/specular crest

    # 1) Cool glacial blue contact shadows & frosted threshold sheet (y=41..47)
    paint_ground_shadow(im, 7.2, 44.6, 7.0, 2.3, i_deep, s_out, seed=113)
    paint_ground_shadow(im, 40.8, 44.6, 7.0, 2.3, i_deep, s_out, seed=127)
    for y in range(41, 47):
        for x in range(10, 38):
            dx = (x - 23.5) / 14.2
            dy = (y - 43.8) / 3.0
            if dx * dx + dy * dy <= 1.0:
                px(im, x, y, i_void if y <= 44 else i_deep)

    # 2) Grand Hero-Scale Frigid Deep-Sapphire Cavern Opening (x=11..36 -> 26px wide, y=14..45 -> 32px tall!)
    for y in range(13, 46):
        for x in range(11, 37):
            dx = (x - 23.5) / 13.2
            if y < 13.2 + 4.8 * (dx * dx):
                continue
            if x <= 14:
                # 3/4 receding translucent sapphire inner glacier tunnel wall!
                if x <= 12 and y < 43:
                    col = i_mid if (y < 27 and (x + y) % 5 == 0) else (i_shd if y < 34 else i_deep)
                elif x == 13 and y < 42:
                    col = i_deep if y < 32 else i_abyss
                else:
                    col = i_abyss if (x == 14 and y < 36 and y % 3 != 0) else i_void
                px(im, x, y, col)
            elif y >= 42:
                # Dark glassy frost floor receding into deep abyssal cold
                if y == 45 and 13 <= x <= 34:
                    col = i_shd if x in (17, 18, 24, 25, 30) else (i_deep if x % 2 == 0 else i_abyss)
                elif y == 44 and x in (19, 20, 26, 27, 31):
                    col = i_shd if x == 20 else i_deep
                elif y == 43 and x in (21, 22, 28):
                    col = i_deep
                else:
                    col = i_void
                px(im, x, y, col)
            else:
                px(im, x, y, i_void if y < 38 else i_abyss)

    # 3) Sculpted 3/4 Glacial Ice Archway + Frosted 3/4 Snow-and-Ice Brow (y=1..45)
    arch_mask = [[False] * 48 for _ in range(48)]
    for y in range(1, 46):
        for x in range(1, 47):
            top_pillow = 1.2 + 0.80 * math.sin(x * 0.24 + 0.6)
            if x < 9:
                top_pillow += (9 - x) * 0.54
            if x > 38:
                top_pillow += (x - 38) * 0.58

            if y < 8:
                in_l, in_r = 3, 3
            elif y < 17:
                in_l, in_r = 2, 2
            elif y < 34:
                in_l = 1 + (1 if y in (23, 30) else 0)
                in_r = 1 + (1 if y in (24, 31) else 0)
            else:
                in_l = 0 if (37 <= y <= 43) else 1
                in_r = 0 if (37 <= y <= 43) else 1

            left_b = 1 + in_l
            right_b = 46 - in_r
            if y < top_pillow or x < left_b or x > right_b:
                continue

            # Carve Hero-scale frost cavern opening:
            #   x=11..36 (26px wide!), apex y=14..45 (32px tall!), >=24x28px unobstructed rectangle
            dx = (x - 23.5) / 13.0
            arch_roof = 13.6 + 4.8 * (dx * dx)
            if abs(dx) < 1.0 and y >= arch_roof:
                continue
            if y == 45 and x in (1, 2, 10, 37, 45, 46):
                continue
            arch_mask[y][x] = True

    for y in range(1, 46):
        for x in range(1, 47):
            if not arch_mask[y][x]:
                continue
            top_open = y == 0 or not arch_mask[y - 1][x]
            bot_open = y == 47 or not arch_mask[y + 1][x]
            left_open = x == 0 or not arch_mask[y][x - 1]
            right_open = x == 47 or not arch_mask[y][x + 1]

            top_y = y
            while top_y > 0 and arch_mask[top_y - 1][x]:
                top_y -= 1
            depth = y - top_y
            # Thick 7..8px pillowy 3/4 snow-and-rime brow mantle over glacial ice lintel!
            snow_d = (7 if 10 <= x <= 37 else (6 if 6 <= x <= 41 else 5)) + int(round(0.8 * math.cos(x * 0.45)))

            # Outer contours
            if right_open and x > 38:
                px(im, x, y, s_out if depth < snow_d else i_deep)
                continue
            if bot_open and y >= 44:
                px(im, x, y, i_deep)
                continue
            if left_open and x < 10:
                px(im, x, y, s_lip if depth < snow_d else i_ice)
                continue

            # Inner arch brow & glacial pier cheeks
            if bot_open and 11 <= x <= 36 and y < 24:
                px(im, x, y, i_lit if x < 20 else (i_cyn if x < 29 else i_shd))
                continue
            if right_open and x <= 14 and y >= 17:
                px(im, x, y, i_shd if y < 34 else i_deep)
                continue
            if left_open and x >= 33 and y >= 17:
                # Right glacial cheek catching bright crystalline cross-light!
                px(im, x, y, i_ice if y < 24 else (i_lit if y < 34 else i_mid))
                continue

            # 3/4 Frosted Snow-and-Ice Upper Brow Mantle (8..9px deep!)
            if depth < snow_d:
                u_all = (x - 3) / 42.0
                drift_step = 4 + int(round(0.7 * math.sin(x * 0.28 + 0.4)))
                if top_open:
                    col = s_lip if u_all > 0.74 else s_wht
                elif depth == snow_d - 1:
                    # Pillowy overhanging snow cornice lip above translucent cyan glacier ice!
                    col = s_wht if u_all < 0.34 else (s_lit if u_all < 0.56 else (s_shd if u_all < 0.78 else i_lit))
                elif depth == drift_step and 8 <= x <= 39:
                    # Sculpted 3/4 wind-swept snow ridge step across upper crown!
                    col = s_shd if u_all < 0.55 else i_sky
                elif depth == drift_step + 1 and 8 <= x <= 34:
                    col = s_wht if u_all < 0.50 else s_lit
                else:
                    sun = -0.55 * (u_all - 0.38) - 0.09 * depth + 0.38
                    if sun > 0.30:
                        col = s_wht
                    elif sun > 0.12:
                        col = s_lit
                    elif sun > -0.06:
                        col = s_mid
                    else:
                        col = i_sky if (x + y) % 2 == 0 else s_shd
                px(im, x, y, col)
                continue

            # 1px crisp cyan-ice occlusion band right under frosted snow overhang
            if depth == snow_d:
                px(im, x, y, i_cyn if x < 28 else i_mid)
                continue

            # Faceted translucent cyan-blue glacial ice lintel & sturdy side abutments!
            if y < 17:
                u = (x - 2) / 42.0
            elif x < 24:
                u = (x - 1) / 10.5
            else:
                u = (x - 36) / 10.5

            refr = (x + y) % 9
            is_arris = x in (4, 8, 16, 24, 31, 39, 43)

            if is_arris and u < 0.68:
                col = s_wht if (x < 26 and y < 35) else i_ice
            elif refr in (0, 1) and u < 0.75:
                # Internal diagonal crystalline white-cyan refraction band!
                col = s_wht if (refr == 0 and u < 0.32 and x < 24) else (i_ice if (u < 0.48 and x < 39) else i_lit)
            elif u < 0.32:
                col = i_lit if x < 38 else i_cyn
            elif u < 0.62:
                col = i_cyn if (x + y) % 3 != 0 else i_blu
            elif u < 0.85:
                col = i_mid
            else:
                col = i_shd
            px(im, x, y, col)

    # Frosted mid-abutment snow shelves resting on stepped glacier ledges (left & right piers)
    for sx0, sy0, sw_l, slit in [(3, 27, 5, True), (40, 28, 5, False)]:
        hspan(im, sy0, sx0 + 1, sx0 + sw_l - 1, s_wht if slit else s_lit)
        hspan(im, sy0 + 1, sx0, sx0 + sw_l - 1, s_shd if slit else s_lip)

    # 4) Crisp Hanging Icicles framing the top of the 26x32px dark frost cavern opening!
    #    (Tuned so even below icicle tips there is full Hero headroom with dark void visible!)
    icicles = [
        (6,  11, 6),  # Left outer ice shoulder fang
        (13, 16, 4),
        (16, 14, 5),
        (19, 13, 4),
        (22, 13, 5),  # Central icicle spear sparkling above Hero head!
        (25, 13, 4),
        (28, 13, 5),
        (31, 14, 5),
        (34, 16, 4),
        (41, 12, 5),  # Right outer ice shoulder fang
    ]
    for ix, iy0, ilen in icicles:
        for dy in range(ilen):
            yy = iy0 + dy
            if dy == 0:
                px(im, ix - 1, yy, i_ice)
                px(im, ix, yy, s_wht)
                px(im, ix + 1, yy, i_cyn)
            elif dy < ilen - 2:
                px(im, ix, yy, s_wht if dy <= 2 else i_ice)
                px(im, ix + 1, yy, i_cyn if dy <= 3 else i_mid)
            elif dy == ilen - 2:
                px(im, ix, yy, i_ice)
                px(im, ix + 1, yy, i_shd)
            else:
                px(im, ix, yy, s_wht if ix < 32 else i_lit)

    # 5) Pillowy 3/4 snowdrift cushions banked around left & right glacial pier toes (y=39..45)
    toe_drifts = [(6.0, 42.6, 5.2, 2.8, True), (41.8, 42.8, 5.0, 2.7, False)]
    for dcx, dcy, drx, dry, dlit in toe_drifts:
        for y in range(39, 46):
            for x in range(1, 47):
                dx = (x - dcx) / drx
                dy = (y - dcy) / dry
                if dx * dx + dy * dy <= 1.0:
                    if y == 45 or dy > 0.66:
                        px(im, x, y, s_out)
                    elif dy < -0.24:
                        px(im, x, y, s_wht if (dlit and dx < 0.35) else s_lit)
                    elif dy < 0.25:
                        px(im, x, y, s_mid if dlit else s_shd)
                    else:
                        px(im, x, y, i_sky if dlit else s_lip)

    return im


# ------------------------------------------------------------------------------
# 10. ice-crystal-spire.png (32x48, 2x3)
#     Faceted cyan-white glacial crystal pillar cluster with bright top-left specular edges
# ------------------------------------------------------------------------------
def gen_ice_crystal_spire() -> Image.Image:
    im = new_canvas(32, 48)

    i_deep = R["glass"][1]      # #162a4a
    i_shd = R["glass"][2]       # #224868
    i_mid = R["glass"][3]       # #346a86
    i_cyn = R["glass"][4]       # #5490a8
    i_lit = R["glass"][5]       # #86b8c8
    i_ice = R["glass"][6]       # #c4e0e4
    i_blu = R["blue"][3]        # #4470b0
    i_sky = R["blue"][5]        # #a0c0e0
    s_out = R["tile"][2]        # #3e5070
    s_shd = R["coolwhite"][3]   # #c4cad6
    s_lit = R["coolwhite"][5]   # #eef2f2
    s_wht = R["white"][6]       # #fcfaf4

    # Grounded icy shadow (y=40..46)
    paint_ground_shadow(im, 16.0, 43.6, 12.8, 2.8, i_deep, s_out, seed=131)

    def paint_ice_prism(
        x_tip: float,
        y_tip: int,
        x_base: float,
        y_base: int,
        hw_base: float,
        bright: bool = True,
    ) -> None:
        span_y = max(1, y_base - y_tip)
        pts: set[tuple[int, int]] = set()
        rows: dict[int, tuple[int, int, int]] = {}
        for y in range(y_tip, y_base + 1):
            t = (y - y_tip) / span_y
            cx = x_tip + (x_base - x_tip) * t
            if t < 0.20:
                hw = hw_base * (t / 0.20) * 0.80
            else:
                hw = hw_base * (0.80 + 0.20 * ((t - 0.20) / 0.80))
            xl = int(round(cx - hw))
            xr = int(round(cx + hw))
            if y == y_tip:
                xl = xr = int(round(x_tip))
            xm = int(round(xl + (xr - xl) * 0.45))
            rows[y] = (xl, xm, xr)
            for x in range(xl, xr + 1):
                if y == y_base and (x == xl or x == xr) and (xr - xl) >= 4:
                    continue
                pts.add((x, y))

        term_y = y_tip + int(span_y * 0.20)

        for y in range(y_tip, y_base + 1):
            xl, xm, xr = rows[y]
            for x in range(xl, xr + 1):
                if (x, y) not in pts:
                    continue
                left_o = (x - 1, y) not in pts
                right_o = (x + 1, y) not in pts
                bot_o = (x, y + 1) not in pts

                if bot_o and y >= y_base - 1:
                    px(im, x, y, i_deep)
                    continue
                if right_o:
                    px(im, x, y, i_deep if y > term_y + 4 else i_shd)
                    continue
                if left_o:
                    # Brilliant top-left specular edge!
                    px(im, x, y, s_wht if (bright and y < y_base - 8) else i_ice)
                    continue

                # 3/4 Oblique hexagonal crystal termination facets at top!
                if y <= term_y:
                    if x <= xm:
                        px(im, x, y, s_wht if bright else i_ice)
                    else:
                        px(im, x, y, i_ice if x == xm + 1 else i_lit)
                    continue

                # Crisp diagonal bevel separating upper termination from prism shaft
                if y == term_y + abs(x - xm) // 2:
                    px(im, x, y, s_wht if x <= xm + 1 else i_ice)
                    continue

                # Central vertical crystal arris ridge
                if x == xm:
                    px(im, x, y, s_wht if (bright and y < y_base - 6) else i_ice)
                    continue

                # Sleek vertical translucent ice crystal facets + subtle diagonal internal gleam
                t_shaft = (y - term_y) / max(1, y_base - term_y)
                gleam = abs((x - xl) + (y - term_y) - 5) <= 1 or abs((x - xl) + (y - term_y) - 16) <= 1
                if x < xm:
                    if gleam and y < y_base - 5:
                        col = s_wht if bright else i_ice
                    elif t_shaft < 0.45:
                        col = i_ice if (x == xm - 1 and bright) else i_lit
                    elif t_shaft < 0.78:
                        col = i_lit if x < xm - 1 else i_sky
                    else:
                        col = i_cyn
                else:
                    if gleam and y < y_base - 6 and x <= xm + 2:
                        col = i_lit
                    elif x == xm + 1:
                        col = i_cyn if t_shaft < 0.65 else i_blu
                    elif x < xr - 1:
                        col = i_blu if t_shaft < 0.55 else i_mid
                    else:
                        col = i_shd
                px(im, x, y, col)

    # Back-to-front splayed cluster of 6 faceted glacial crystal prisms!
    paint_ice_prism(x_tip=24.8, y_tip=10, x_base=20.8, y_base=42, hw_base=4.1, bright=False)
    paint_ice_prism(x_tip=6.5,  y_tip=12, x_base=10.8, y_base=42, hw_base=4.1, bright=True)
    paint_ice_prism(x_tip=15.2, y_tip=2,  x_base=15.6, y_base=43, hw_base=5.5, bright=True)
    paint_ice_prism(x_tip=4.8,  y_tip=25, x_base=9.5,  y_base=44, hw_base=2.9, bright=True)
    paint_ice_prism(x_tip=26.5, y_tip=26, x_base=21.5, y_base=44, hw_base=2.8, bright=False)
    paint_ice_prism(x_tip=13.8, y_tip=24, x_base=15.0, y_base=45, hw_base=3.2, bright=True)

    # Organic sculpted 3/4 snowdrift & rime-ice base collar (y=39..45)
    collar_drifts = [(8.5, 42.6, 5.5, 2.7), (15.8, 43.2, 6.2, 2.7), (22.8, 42.6, 5.4, 2.7)]
    for y in range(39, 46):
        for x in range(3, 29):
            d = min(math.hypot((x - cx) / rx, (y - cy) / ry) for cx, cy, rx, ry in collar_drifts)
            if d <= 1.0:
                u = (x - 3) / 25.0
                if y == 45 or d > 0.86 and y >= 43:
                    px(im, x, y, s_out)
                elif y <= 41:
                    px(im, x, y, s_wht if u < 0.58 else s_lit)
                elif y == 42:
                    px(im, x, y, s_lit if u < 0.5 else s_shd)
                else:
                    px(im, x, y, i_sky if u < 0.55 else R["coolwhite"][1])

    return im


# ------------------------------------------------------------------------------
# 11. frozen-waterfall-wall.png (48x48, 3x3)
#     Cascading frozen ice waterfall wall section with vertical icicle ribs and frosty base
# ------------------------------------------------------------------------------
def gen_frozen_waterfall_wall() -> Image.Image:
    im = new_canvas(48, 48)

    r_out = R["kuro"][0]        # #14121f dark cavern cliff rock
    r_shd = R["tile"][0]        # #1e2440 cold slate cliff shadow
    r_drk = R["tile"][1]        # #2c3858 dark frozen cliff rock
    r_mid = R["tile"][2]        # #3e5070 mid cold cliff rock
    r_lit = R["tile"][3]        # #546a88 lit cold cliff rock

    i_deep = R["glass"][1]      # #162a4a
    i_shd = R["glass"][2]       # #224868
    i_mid = R["glass"][3]       # #346a86
    i_cyn = R["glass"][4]       # #5490a8
    i_lit = R["glass"][5]       # #86b8c8
    i_ice = R["glass"][6]       # #c4e0e4
    i_sky = R["blue"][5]        # #a0c0e0

    s_out = R["tile"][2]        # #3e5070
    s_lip = R["coolwhite"][1]   # #8088a0
    s_shd = R["coolwhite"][3]   # #c4cad6
    s_mid = R["coolwhite"][4]   # #dde2e8
    s_lit = R["coolwhite"][5]   # #eef2f2
    s_wht = R["white"][6]       # #fcfaf4

    # 1) Grounded frozen plunge apron & snow-rimmed ice sheet shadow (y=38..46)
    paint_ground_shadow(im, 24.0, 43.2, 20.5, 3.6, i_deep, r_mid, seed=139)

    # 2) Flanking 3/4 craggy frosted cavern cliff shoulders (x=2..45, y=2..43) framing the cascade!
    cliff_mask = [[False] * 48 for _ in range(48)]
    for y in range(2, 44):
        for x in range(2, 46):
            top_c = 2.0 + 1.0 * math.sin(x * 0.25) + (2.4 if (x < 6 or x > 41) else 0.0)
            # Craggy stepped highland/cavern rock silhouette (wider toward lower cliff base!)
            t_y = (y - 2) / 41.0
            in_l = int(round(3.8 * (1.0 - t_y) + 1.2 * math.sin(y * 0.45)))
            in_r = int(round(3.8 * (1.0 - t_y) + 1.2 * math.cos(y * 0.42)))
            xl = max(2, 2 + in_l)
            xr = min(45, 45 - in_r)
            if y >= top_c and xl <= x <= xr:
                cliff_mask[y][x] = True

    cliff_facets = [
        (6.0, 13.0, 3), (41.0, 13.0, 1),
        (5.5, 22.0, 3), (9.5,  20.0, 2), (38.5, 20.0, 1), (42.5, 23.0, 0),
        (5.0, 31.0, 2), (9.0,  30.0, 2), (39.0, 31.0, 1), (43.0, 32.0, 0),
        (5.5, 39.0, 2), (42.0, 39.0, 0),
    ]
    cliff_tones = [r_out, r_shd, r_drk, r_mid]

    for y in range(2, 44):
        for x in range(2, 46):
            if not cliff_mask[y][x]:
                continue
            top_y = y
            while top_y > 0 and cliff_mask[top_y - 1][x]:
                top_y -= 1
            depth = y - top_y
            right_o = x == 47 or not cliff_mask[y][x + 1]
            left_o = x == 0 or not cliff_mask[y][x - 1]
            bot_o = y == 47 or not cliff_mask[y + 1][x]

            if right_o:
                px(im, x, y, r_out if depth >= 7 else r_mid)
                continue
            if bot_o:
                px(im, x, y, r_out)
                continue
            if left_o:
                px(im, x, y, s_lip if depth < 7 else r_lit)
                continue

            # 3/4 Upper cavern ledge top plane (7px deep: snow-dusted cliff shoulders + frozen feed stream!)
            if depth < 7:
                if 12 <= x <= 35:
                    # 3/4 frozen upper feed stream channel flowing forward to the cascade lip!
                    su = abs(x - 23.5) / 12.0
                    if depth == 6:
                        col = s_wht if x < 28 else i_ice
                    elif su < 0.45:
                        col = i_ice if (x + y) % 3 == 0 else i_lit
                    elif su < 0.78:
                        col = i_cyn
                    else:
                        col = i_mid
                else:
                    # Frosted snow cushions capping the left & right cliff shoulders
                    col = s_wht if (x < 20 and depth < 5) else (s_lit if depth < 5 else s_shd)
                px(im, x, y, col)
                continue

            # Natural Voronoi faceted cold slate cliff rock flanking the frozen cascade!
            dists = sorted((((x - fx) ** 2 + (y - fy) ** 2, fl) for fx, fy, fl in cliff_facets), key=lambda t: t[0])
            (d0, l0), (d1, l1) = dists[0], dists[1]
            col = cliff_tones[l0]
            if abs(math.sqrt(d0) - math.sqrt(d1)) < 0.70:
                col = r_lit if (x < 14 and l0 >= 2) else r_out
            px(im, x, y, col)

    # Small frosted snow ledges resting on craggy mid-cliff steps (left & right shoulders)
    for sx0, sy0, sw, slit in [(4, 21, 5, True), (3, 33, 5, True), (39, 22, 5, False), (40, 34, 4, False)]:
        hspan(im, sy0, sx0 + 1, sx0 + sw - 1, s_wht if slit else s_lit)
        hspan(im, sy0 + 1, sx0, sx0 + sw - 1, s_shd if slit else s_lip)

    # 3) Two-tiered 3/4 Frozen Waterfall Organ-Pipe Curtain & Hanging Icicle Ribs (x=9..38, y=8..43)!
    #    - Tier 1 (Upper cascade curtain): y=8..25, x=11..36, bulging over a mid-cliff frozen ledge!
    #    - Tier 2 (Lower flared organ-pipe icicle curtain): y=23..42, x=8..39!
    # Organize vertical organ-pipe columns across x=8..39:
    organ_pipes = [
        # (cx, half_w, y_top, y_tip, tier)
        (12, 2, 9,  27, 1),
        (16, 2, 8,  29, 1),
        (20, 3, 8,  30, 1),
        (25, 3, 8,  29, 1),
        (30, 2, 8,  28, 1),
        (34, 2, 9,  26, 1),
        # Lower flared tier (stepped forward in 3/4 with frosted dome shoulders at y=23..26!)
        (10, 2, 24, 39, 2),
        (14, 2, 23, 41, 2),
        (18, 3, 22, 42, 2),
        (23, 3, 22, 43, 2),
        (28, 3, 22, 42, 2),
        (33, 2, 23, 40, 2),
        (37, 2, 24, 38, 2),
    ]

    for tier_pass in (1, 2):
        for pcx, phw, py0, py1, ptier in organ_pipes:
            if ptier != tier_pass:
                continue
            for y in range(py0, py1 + 1):
                # Taper bottom 5px into sharp hanging icicle point!
                rem = py1 - y
                if rem < 4:
                    cur_hw = max(0, (phw * rem) // 4)
                else:
                    cur_hw = phw
                xl, xr = pcx - cur_hw, pcx + cur_hw
                sp = max(1, xr - xl)
                for x in range(xl, xr + 1):
                    u = (x - xl) / sp
                    dy_top = y - py0
                    # 3/4 rounded frozen foam crest at top of each cascade tier (3px deep!)
                    if dy_top == 0 and (x == xl or x == xr) and cur_hw >= 2:
                        continue
                    if dy_top <= 2:
                        col = s_wht if (pcx < 30 and u < 0.65) else (s_lit if u < 0.8 else i_ice)
                    elif rem == 0:
                        # Sparkling icicle tip over dark rock / plunge pool
                        col = s_wht if pcx < 30 else i_ice
                    elif x == xr and cur_hw >= 1:
                        # Deep cyan-blue flute groove separating adjacent organ-pipe ribs!
                        col = i_shd if pcx > 26 else i_mid
                    elif u < 0.36:
                        # Sunlit vertical specular ice rib
                        col = s_wht if (y % 5 != 0 and pcx < 32) else i_ice
                    elif u < 0.68:
                        col = i_ice if (y + pcx) % 4 == 0 else i_lit
                    else:
                        col = i_cyn if pcx < 30 else i_mid
                    px(im, x, y, col)

    # 4) Frozen plunge pool apron at base (y=38..46, x=5..42) with glassy radial ice rings & snowdrifts!
    for y in range(38, 46):
        for x in range(5, 43):
            dx = (x - 23.8) / 18.5
            dy = (y - 42.0) / 3.6
            r = math.hypot(dx, dy)
            if r > 1.0:
                continue
            if r > 0.82:
                # Frosted snow & rime-ice rim banking the frozen plunge pool
                col = s_out if y >= 45 else (s_lit if dx < 0.2 else s_shd)
            elif abs(r - 0.52) < 0.11:
                # Frozen concentric splash ring frozen solid in the ice!
                col = s_wht if dx < 0.3 else i_ice
            else:
                col = i_lit if (dx < -0.15 and (x + y) % 3 != 0) else (i_cyn if dx < 0.4 else i_mid)
            px(im, x, y, col)

    # Extra pillowy frozen foam mounds right where icicle tips meet the plunge ice (y=38..41)
    for fx0, fw in [(12, 6), (20, 8), (29, 6)]:
        hspan(im, 39, fx0 + 1, fx0 + fw - 2, s_wht)
        hspan(im, 40, fx0, fx0 + fw - 1, s_lit if fx0 < 26 else i_ice)
        hspan(im, 41, fx0 + 1, fx0 + fw - 2, i_sky)

    return im


# ------------------------------------------------------------------------------
# 12. icicle-cluster-ground.png (32x32, 2x2)
#     Jagged ice-shard stalagmite cluster emerging from snowdrift base
# ------------------------------------------------------------------------------
def gen_icicle_cluster_ground() -> Image.Image:
    im = new_canvas(32, 32)

    i_deep = R["glass"][1]
    i_shd = R["glass"][2]
    i_mid = R["glass"][3]
    i_cyn = R["glass"][4]
    i_lit = R["glass"][5]
    i_ice = R["glass"][6]
    i_blu = R["blue"][3]
    i_sky = R["blue"][5]

    s_out = R["tile"][2]
    s_lip = R["coolwhite"][1]
    s_shd = R["coolwhite"][3]
    s_mid = R["coolwhite"][4]
    s_lit = R["coolwhite"][5]
    s_wht = R["white"][6]

    # 1) Grounded cool alpine shadow (y=24..30)
    paint_ground_shadow(im, 16.0, 27.4, 13.5, 3.0, i_deep, s_out, seed=149)

    # 2) Pillowy 3/4 sculpted snowdrift base mound (x=2..29, y=19..29)
    drift_lobes = [
        (15.5, 24.5, 12.8, 4.6),
        (9.0,  25.0, 7.2,  3.8),
        (22.5, 25.2, 7.0,  3.6),
    ]
    drift_pts: set[tuple[int, int]] = set()
    for y in range(19, 30):
        for x in range(2, 30):
            d = min(math.hypot((x - cx) / rx, (y - cy) / ry) for cx, cy, rx, ry in drift_lobes)
            if d <= 1.0:
                drift_pts.add((x, y))

    for (x, y) in drift_pts:
        bot_o = (x, y + 1) not in drift_pts
        right_o = (x + 1, y) not in drift_pts
        left_o = (x - 1, y) not in drift_pts
        top_o = (x, y - 1) not in drift_pts
        u = (x - 3) / 26.0
        v = (y - 19) / 10.0
        if bot_o and y >= 28:
            px(im, x, y, s_out)
        elif right_o:
            px(im, x, y, s_out if u > 0.7 else s_lip)
        elif left_o or top_o:
            px(im, x, y, s_lip if u > 0.65 else s_lit)
        else:
            sun = -0.55 * (u - 0.35) - 0.45 * (v - 0.35)
            if sun > 0.18:
                col = s_wht
            elif sun > 0.0:
                col = s_lit
            elif sun > -0.18:
                col = s_mid
            else:
                col = i_sky if (x + y) % 2 == 0 else s_shd
            px(im, x, y, col)

    # Helper for jagged angled glacial ice-shard stalagmites bursting from the snowdrift
    def paint_shard(x_tip: float, y_tip: int, x_base: float, y_base: int, hw_b: float, hero: bool = False) -> None:
        span = max(1, y_base - y_tip)
        pts: set[tuple[int, int]] = set()
        rbounds: dict[int, tuple[int, int, int]] = {}
        for y in range(y_tip, y_base + 1):
            t = (y - y_tip) / span
            cx = x_tip + (x_base - x_tip) * t
            # Jagged stepped ice notch halfway up shard silhouette
            jag = -0.45 if (abs(t - 0.48) < 0.08 and hero) else 0.0
            hw = 0.4 + (hw_b - 0.4) * (t ** 0.92) + jag
            xl = int(round(cx - hw))
            xr = int(round(cx + hw))
            if y == y_tip:
                xl = xr = int(round(x_tip))
            xm = int(round(xl + (xr - xl) * 0.45))
            rbounds[y] = (xl, xm, xr)
            for x in range(xl, xr + 1):
                pts.add((x, y))

        # Cool ice-blue occlusion ring on the snowdrift right around shard base!
        bxl, _, bxr = rbounds[y_base]
        for sx in range(bxl - 1, bxr + 3):
            for sy in range(y_base, y_base + 2):
                if (sx, sy) in drift_pts:
                    px(im, sx, sy, i_lit if sx < (bxl + bxr) // 2 else s_lip)

        for y in range(y_tip, y_base + 1):
            xl, xm, xr = rbounds[y]
            for x in range(xl, xr + 1):
                left_o = (x - 1, y) not in pts
                right_o = (x + 1, y) not in pts
                if y <= y_tip + 1:
                    px(im, x, y, s_wht if x <= xm else i_ice)
                elif right_o:
                    px(im, x, y, i_shd if y < y_base - 2 else i_mid)
                elif left_o or x == xm:
                    px(im, x, y, s_wht if (y < y_base - 2) else i_ice)
                elif x < xm:
                    col = i_ice if (x + y) % 3 == 0 else i_lit
                    px(im, x, y, col)
                else:
                    col = i_cyn if (x + y) % 3 != 0 else i_blu
                    px(im, x, y, col)

    # 5 jagged angled ice shards radiating from the snowdrift (back-to-front)!
    paint_shard(x_tip=23.5, y_tip=7,  x_base=20.8, y_base=23, hw_b=3.3)
    paint_shard(x_tip=7.0,  y_tip=8,  x_base=10.5, y_base=23, hw_b=3.3)
    paint_shard(x_tip=15.0, y_tip=2,  x_base=15.5, y_base=24, hw_b=4.4, hero=True)
    paint_shard(x_tip=5.5,  y_tip=15, x_base=8.5,  y_base=26, hw_b=2.5)
    paint_shard(x_tip=26.0, y_tip=16, x_base=23.0, y_base=26, hw_b=2.5)
    paint_shard(x_tip=14.0, y_tip=15, x_base=14.8, y_base=27, hw_b=2.6)

    # Fresh snow crumbs overlapping base of foreground shards so they look embedded in the drift!
    for sx, sy, sc in [
        (8, 26, s_wht), (9, 26, s_lit), (14, 27, s_wht), (15, 27, s_lit),
        (16, 27, s_mid), (22, 26, s_lit), (23, 26, s_shd),
    ]:
        px(im, sx, sy, sc)

    return im


# ==============================================================================
# BIOME 4: GLOWING UNDERGROUND FLORA & WATER (4)
# ==============================================================================

# ------------------------------------------------------------------------------
# 13. luminous-crystal-giant.png (32x48, 2x3)
#     Large glowing teal-mint Luminous Stone crystal formation bursting from dark cavern rock
# ------------------------------------------------------------------------------
def gen_luminous_crystal_giant() -> Image.Image:
    im = new_canvas(32, 48)

    r_blk = R["kuro"][0]        # #14121f dark cavern rock shadow
    r_shd = R["kuro"][1]        # #201e30 dark host rock
    r_drk = R["kuro"][2]        # #2f2e42 mid-dark host rock
    r_mid = R["kuro"][3]        # #414257 cavern rock facet
    r_glow0 = R["teal"][0]      # #0c2a34 deep teal bounce light on dark rock
    r_glow1 = R["teal"][1]      # #144a50 teal bounce rim on host rock

    c_shd = R["teal"][1]        # #144a50 deep emerald-teal crystal edge
    c_drk = R["teal"][2]        # #20706c rich dark luminous teal
    c_mid = R["teal"][3]        # #3c9888 vibrant luminous turquoise-teal
    c_mnt = R["teal"][4]        # #6cbca0 glowing seafoam-mint crystal
    c_lit = R["teal"][5]        # #a4dcc0 radiant pale mint-turquoise
    c_grn = R["green"][5]       # #a0dca0 bioluminescent emerald-mint core glow
    c_ice = R["glass"][6]       # #c4e0e4 icy mint specular bevel
    c_wht = R["white"][6]       # #fcfaf4 incandescent crystal ridge highlight

    # 1) Grounded cavern shadow with faint teal bioluminescent floor halo (y=40..46)
    paint_ground_shadow(im, 16.0, 43.6, 13.2, 2.9, r_blk, r_glow0, seed=157)

    # 2) Craggy dark cavern host boulder base (x=3..28, y=28..45) bathed in teal crystal down-light!
    rock_lobes = [
        (15.8, 37.5, 12.2, 7.6),
        (8.5,  39.0, 6.8,  5.6),
        (23.2, 39.2, 6.6,  5.5),
    ]
    rock_mask = [[False] * 32 for _ in range(48)]
    for y in range(28, 46):
        for x in range(3, 29):
            crag = 0.06 * math.sin(x * 1.1 + y * 0.7)
            d = min(math.hypot((x - cx) / rx, (y - cy) / ry) for cx, cy, rx, ry in rock_lobes)
            if d + crag <= 1.0 and y <= 45:
                rock_mask[y][x] = True

    for y in range(28, 46):
        for x in range(3, 29):
            if not rock_mask[y][x]:
                continue
            top_o = not rock_mask[y - 1][x]
            bot_o = y == 45 or not rock_mask[y + 1][x]
            right_o = not rock_mask[y][x + 1]
            left_o = not rock_mask[y][x - 1]
            dist_center = math.hypot((x - 15.8) / 10.0, (y - 34.0) / 6.0)

            if bot_o or right_o:
                px(im, x, y, r_blk)
            elif top_o or dist_center < 0.78:
                # Upper stone facets & crystal socket shelves strongly lit by glowing teal-mint crystals!
                px(im, x, y, c_drk if dist_center < 0.48 else (r_glow1 if (x + y) % 2 == 0 else r_glow0))
            elif left_o:
                px(im, x, y, r_mid if y < 38 else r_drk)
            else:
                px(im, x, y, r_drk if x < 17 else r_shd)

    # 3) Bursting cluster of chunky 3/4 hexagonal Luminous Stone crystals (TotK/BoTW Luminous Deposit!)
    def paint_luminous_prism(
        x_tip: float,
        y_tip: int,
        x_base: float,
        y_base: int,
        hw_b: float,
        hero: bool = False,
    ) -> None:
        span = max(1, y_base - y_tip)
        pts: set[tuple[int, int]] = set()
        rows: dict[int, tuple[int, int, int]] = {}
        for y in range(y_tip, y_base + 1):
            t = (y - y_tip) / span
            cx = x_tip + (x_base - x_tip) * t
            if t < 0.22:
                hw = hw_b * (t / 0.22) * 0.85
            else:
                hw = hw_b * (0.85 + 0.15 * ((t - 0.22) / 0.78))
            xl = int(round(cx - hw))
            xr = int(round(cx + hw))
            if y == y_tip:
                xl = int(round(x_tip - 0.4))
                xr = xl + (1 if hero else 0)
            xm = int(round(xl + (xr - xl) * 0.46))
            rows[y] = (xl, xm, xr)
            for x in range(xl, xr + 1):
                if y == y_base and (x == xl or x == xr) and (xr - xl) >= 4:
                    continue
                pts.add((x, y))

        term_y = y_tip + int(span * 0.22)

        for y in range(y_tip, y_base + 1):
            xl, xm, xr = rows[y]
            t = (y - y_tip) / span
            for x in range(xl, xr + 1):
                if (x, y) not in pts:
                    continue
                left_o = (x - 1, y) not in pts
                right_o = (x + 1, y) not in pts
                bot_o = (x, y + 1) not in pts

                if bot_o:
                    # Bright glowing socket seam where crystal erupts out of dark host rock!
                    px(im, x, y, c_drk if x > xm else c_mid)
                    continue
                if right_o:
                    px(im, x, y, c_shd if y > term_y + 3 else c_drk)
                    continue
                if left_o:
                    px(im, x, y, c_wht if (hero and y < y_base - 8) else c_lit)
                    continue

                # 3/4 Oblique crystal termination cap (radiant glowing mint-white facets!)
                if y <= term_y:
                    if x <= xm:
                        px(im, x, y, c_wht if (hero or y <= y_tip + 2) else c_ice)
                    else:
                        px(im, x, y, c_lit if x <= xm + 2 else c_mnt)
                    continue

                if y == term_y + abs(x - xm) // 2:
                    px(im, x, y, c_wht if x <= xm + 1 else c_lit)
                    continue

                if x == xm:
                    px(im, x, y, c_wht if (y < y_base - 5) else c_lit)
                    continue

                # Inner bioluminescent core glow (brightest in upper-center crystal heart, rich teal toward edges!)
                core_glow = 1.0 - abs((x - xm) / max(1.5, hw_b)) * 0.55 - abs(t - 0.42) * 0.65
                if x < xm:
                    if core_glow > 0.72:
                        col = c_ice if (x + y) % 3 == 0 else c_lit
                    elif core_glow > 0.48:
                        col = c_grn if (x + y) % 4 == 0 else c_mnt
                    else:
                        col = c_mid
                else:
                    if core_glow > 0.68:
                        col = c_mnt
                    elif core_glow > 0.42:
                        col = c_mid
                    else:
                        col = c_drk if x < xr - 1 else c_shd
                px(im, x, y, col)

    # 5 bold splayed Luminous Stone prisms erupting from the dark cavern boulder!
    paint_luminous_prism(x_tip=24.5, y_tip=11, x_base=20.8, y_base=36, hw_b=4.0, hero=False)
    paint_luminous_prism(x_tip=6.8,  y_tip=10, x_base=11.0, y_base=36, hw_b=4.1, hero=False)
    paint_luminous_prism(x_tip=15.5, y_tip=3,  x_base=15.8, y_base=37, hw_b=5.4, hero=True)
    paint_luminous_prism(x_tip=4.5,  y_tip=23, x_base=9.2,  y_base=39, hw_b=3.0, hero=False)
    paint_luminous_prism(x_tip=27.0, y_tip=24, x_base=22.2, y_base=39, hw_b=2.9, hero=False)
    paint_luminous_prism(x_tip=14.2, y_tip=22, x_base=15.0, y_base=40, hw_b=3.2, hero=False)

    # Dark jagged host-rock teeth overlapping bottom 2px of crystals + tiny glowing teal ore flecks in rock!
    for rx, ry in [(9, 39), (10, 40), (15, 40), (16, 40), (21, 39), (22, 40)]:
        px(im, rx, ry, r_glow1)
        px(im, rx, ry + 1, r_drk)
    for ox, oy, oc in [(7, 41, c_mnt), (8, 41, c_mid), (23, 41, c_mnt), (18, 43, c_mid), (12, 43, c_lit)]:
        px(im, ox, oy, oc)

    return im


# ------------------------------------------------------------------------------
# 14. glow-mushroom-cluster.png (32x32, 2x2)
#     Cluster of glowing cyan/blue bioluminescent cavern toadstools on mossy stone
# ------------------------------------------------------------------------------
def gen_glow_mushroom_cluster() -> Image.Image:
    im = new_canvas(32, 32)

    r_blk = R["kuro"][0]
    r_shd = R["kuro"][1]
    r_drk = R["kuro"][2]
    m_deep = R["foliage"][0]
    m_shd = R["foliage"][1]
    m_drk = R["foliage"][2]
    m_em = R["foliage"][3]

    # Bioluminescent cyan-blue mushroom palette
    g_nav = R["blue"][1]        # #1c3068 deep bioluminescent cobalt rim
    g_blu1 = R["blue"][2]       # #2c4c90 rich royal blue cap skirt
    g_blu2 = R["blue"][3]       # #4470b0 mid sapphire-blue dome
    g_blu3 = R["blue"][4]       # #6c98cc glowing azure dome
    g_sky = R["blue"][5]        # #a0c0e0 bright sky-cyan cap crown
    g_tl1 = R["teal"][2]        # #20706c cyan bounce on mossy stone
    g_tl2 = R["teal"][3]        # #3c9888 glowing under-gill teal
    g_tl3 = R["teal"][4]        # #6cbca0 bright gill glow
    g_mnt = R["teal"][5]        # #a4dcc0 radiant cyan-mint gill & spot glow
    g_ice = R["glass"][6]       # #c4e0e4 glowing pale-cyan stem & spot
    g_wht = R["white"][6]       # #fcfaf4 brilliant bioluminescent spot core

    # 1) Grounded cavern shadow (y=24..30)
    paint_ground_shadow(im, 16.0, 27.4, 13.0, 2.9, r_blk, m_deep, seed=163)

    # 2) Damp mossy cavern stone hummock (x=3..28, y=20..29) illuminated from above by cyan gill-glow!
    for y in range(20, 30):
        for x in range(3, 29):
            dx = (x - 16.0) / 12.4
            dy = (y - 25.0) / 4.4
            r = math.hypot(dx, dy) + 0.05 * math.sin(x * 1.1 + y)
            if r > 1.0:
                continue
            if r > 0.86 and y >= 27:
                px(im, x, y, r_blk)
            elif dy < -0.15:
                # Top mossy surface catching glowing cyan-teal bioluminescence from mushroom gills!
                px(im, x, y, g_tl2 if abs(dx) < 0.55 and (x + y) % 2 == 0 else (g_tl1 if abs(dx) < 0.75 else m_em))
            elif y <= 25:
                px(im, x, y, m_drk if dx < 0.25 else m_shd)
            else:
                px(im, x, y, r_drk if dx < 0.1 else r_shd)

    def paint_stalk(pts: list[tuple[float, float]], rad: float) -> None:
        """Curved slender bioluminescent stalk brightest right under the glowing gills."""
        for i in range(len(pts) - 1):
            x0, y0 = pts[i]
            x1, y1 = pts[i + 1]
            steps = int(max(abs(x1 - x0), abs(y1 - y0)) * 3) + 1
            for s in range(steps + 1):
                t_seg = s / steps
                t_all = (i + t_seg) / (len(pts) - 1)  # 0 at gill top -> 1 at mossy base
                cx = x0 + (x1 - x0) * t_seg
                cy = y0 + (y1 - y0) * t_seg
                ix0, ix1 = int(round(cx - rad)), int(round(cx + rad))
                iy = int(round(cy))
                for sx in range(ix0, ix1 + 1):
                    u = (sx - ix0) / max(1, ix1 - ix0)
                    if t_all < 0.32:
                        # Flooded with radiant cyan gill light!
                        col = g_wht if u < 0.45 else (g_mnt if u < 0.8 else g_tl3)
                    elif t_all < 0.72:
                        col = g_ice if u < 0.45 else (g_sky if u < 0.8 else g_blu2)
                    else:
                        col = g_tl3 if u < 0.5 else g_tl1
                    px(im, sx, iy, col)

    def paint_glow_cap(
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        spots: list[tuple[int, int, bool]],
    ) -> None:
        """3/4 domed bioluminescent toadstool cap with glowing cyan under-gill crescent & luminous spots."""
        # 1px radiant cyan-mint under-gill rim peeking along front/bottom skirt of 3/4 dome!
        for x in range(int(cx - rx + 1), int(cx + rx)):
            dx = (x - cx) / rx
            if abs(dx) <= 0.88:
                gy = int(round(cy + ry * math.sqrt(max(0.0, 1.0 - dx * dx)) * 0.72)) + 1
                px(im, x, gy, g_mnt if abs(dx) < 0.48 else g_tl3)

        cap_pts: set[tuple[int, int]] = set()
        for y in range(int(cy - ry - 2), int(cy + ry + 2)):
            for x in range(int(cx - rx - 2), int(cx + rx + 3)):
                dx = (x - cx) / rx
                # Flatter bottom skirt curve + plump domed top crown!
                dy = (y - cy) / (ry * (1.15 if y < cy else 0.72))
                if dx * dx + dy * dy <= 1.0:
                    cap_pts.add((x, y))

        for (x, y) in cap_pts:
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            top_o = (x, y - 1) not in cap_pts
            bot_o = (x, y + 1) not in cap_pts
            left_o = (x - 1, y) not in cap_pts
            right_o = (x + 1, y) not in cap_pts

            if bot_o:
                # Translucent glowing cyan rim along the umbrella margin!
                px(im, x, y, g_ice if dx < -0.15 else (g_sky if dx < 0.45 else g_blu3))
                continue
            if right_o:
                px(im, x, y, g_nav if dy > -0.1 else g_blu1)
                continue
            if left_o or top_o:
                px(im, x, y, g_sky if (dx < 0.25 and dy < 0.1) else g_blu2)
                continue

            # Rich sapphire-to-cyan 3D dome shading
            dome = -0.45 * dx - 0.55 * dy
            if dome > 0.30:
                col = g_sky
            elif dome > 0.04:
                col = g_blu3
            elif dome > -0.24:
                col = g_blu2
            else:
                col = g_blu1
            px(im, x, y, col)

        # Glowing pale-mint & white bioluminescent spots on the blue dome!
        for sx, sy, big in spots:
            if (sx, sy) in cap_pts:
                px(im, sx, sy, g_wht)
                if big:
                    for ox, oy, oc in [(1, 0, g_mnt), (0, 1, g_ice), (-1, 0, g_ice)]:
                        if (sx + ox, sy + oy) in cap_pts:
                            px(im, sx + ox, sy + oy, oc)

    # Paint 5 clustered bioluminescent cavern toadstools back-to-front!
    # 1) Back-right medium toadstool
    paint_stalk([(21.5, 14.0), (21.0, 18.5), (20.2, 23.0)], rad=1.0)
    paint_glow_cap(21.8, 12.2, 5.4, 3.6, [(19, 10, True), (23, 11, False), (21, 13, False)])

    # 2) Hero tall upper-left/center toadstool
    paint_stalk([(13.2, 10.5), (13.6, 16.5), (14.5, 22.5)], rad=1.35)
    paint_glow_cap(13.0, 7.8, 7.2, 4.6, [(10, 5, True), (14, 5, True), (8, 8, False), (13, 8, True), (17, 7, False)])

    # 3) Foreground left toadstool leaning slightly left
    paint_stalk([(8.5, 17.5), (9.8, 21.0), (11.2, 24.0)], rad=0.9)
    paint_glow_cap(8.0, 15.6, 4.6, 3.0, [(6, 14, True), (9, 15, False)])

    # 4) Foreground center-right small toadstool
    paint_stalk([(18.2, 20.0), (17.8, 22.5), (17.5, 24.8)], rad=0.65)
    paint_glow_cap(18.4, 18.8, 3.4, 2.2, [(17, 18, False), (19, 18, False)])

    # 5) Tiny baby glowing pin-shroom on lower-right moss
    paint_stalk([(24.8, 21.8), (24.2, 24.5)], rad=0.45)
    paint_glow_cap(25.0, 20.8, 2.3, 1.6, [(25, 20, False)])

    # Floating 1px bioluminescent spore motes drifting in the dark cavern air!
    for mx, my, mc in [(4, 9, g_mnt), (21, 5, g_ice), (27, 15, g_tl3), (17, 13, g_wht)]:
        px(im, mx, my, mc)

    return im


# ------------------------------------------------------------------------------
# 15. brightbloom-giant-bud.png (32x32, 2x2)
#     BoTW/TotK-inspired giant golden glowing brightbloom cave flower illuminated on dark stem
# ------------------------------------------------------------------------------
def gen_brightbloom_giant_bud() -> Image.Image:
    im = new_canvas(32, 32)

    # Dark cavern stem & curled basal foliage palette
    f_blk = R["kuro"][0]        # #14121f
    f_deep = R["foliage"][0]    # #0e2024
    f_shd = R["foliage"][1]     # #163428
    f_drk = R["foliage"][2]     # #204c2c
    f_mid = R["foliage"][3]     # #2f6a36
    f_lit = R["moss"][3]        # #768644 warm golden-lit leaf rim
    f_gld = R["moss"][4]        # #98a85e bright bloom-lit leaf edge

    # Radiant TotK Giant Brightbloom petal & incandescent lantern core palette
    p_sep = R["straw"][1]       # #5f5230 outer sepal cup shadow
    p_brz = R["yellow"][1]      # #7a5420 deep bronze-amber outer petal shadow
    p_amb = R["orange"][3]      # #d07a2c rich glowing amber petal shading
    p_gld1 = R["yellow"][2]     # #aa8024 warm antique gold petal
    p_gld2 = R["yellow"][3]     # #d4ac38 rich golden petal body
    p_pch = R["orange"][5]      # #f6cc7c warm peach-gold inner petal glow
    p_yel1 = R["yellow"][4]     # #ecd060 radiant sunlit yellow-gold petal & core
    p_yel2 = R["yellow"][5]     # #f8eca0 blazing pale-gold lantern heart
    p_wht = R["white"][6]       # #fcfaf4 incandescent white-gold stamen core

    # 1) Grounded shadow with warm golden down-bounce on cavern floor (y=24..30)
    paint_ground_shadow(im, 16.0, 27.5, 12.8, 2.8, f_blk, R["straw"][0], seed=173)

    # 2) Curled dark cavern basal leaves & root-bulb (y=19..29) catching golden light on upper rims!
    basal_leaves = [
        # (tip_x, tip_y, base_x, base_y, arch_y, width)
        (4.0,  22.5, 14.5, 26.5, 19.8, 2.3),  # sweeping left leaf
        (27.5, 22.8, 17.5, 26.5, 20.2, 2.3),  # sweeping right leaf
        (7.5,  27.5, 15.0, 26.8, 24.5, 2.1),  # front-left lower leaf
        (24.5, 27.5, 17.0, 26.8, 24.5, 2.1),  # front-right lower leaf
        (16.0, 29.0, 16.0, 25.5, 27.0, 2.6),  # center-front curled tongue leaf
    ]
    for tx, ty, bx, by, ay, lw in basal_leaves:
        steps = 28
        for s in range(steps + 1):
            t = s / steps  # 0 at tip -> 1 at stem base
            # Quadratic Bezier curve for graceful arched cavern leaf
            mx = (tx + bx) * 0.5
            cx = (1 - t) ** 2 * tx + 2 * (1 - t) * t * mx + t ** 2 * bx
            cy = (1 - t) ** 2 * ty + 2 * (1 - t) * t * ay + t ** 2 * by
            rad = lw * math.sin(math.pi * (0.12 + 0.80 * t))
            for y in range(int(cy - rad - 1), int(cy + rad + 2)):
                for x in range(int(cx - rad - 1), int(cx + rad + 2)):
                    if math.hypot(x - cx, (y - cy) * 1.15) <= rad:
                        # Upper surface of leaf catches warm golden glow from the giant bloom above!
                        if y < cy - 0.25 * rad:
                            col = f_gld if t > 0.45 else f_lit
                        elif y < cy + 0.35 * rad:
                            col = f_mid if t > 0.35 else f_drk
                        else:
                            col = f_shd if y < 28 else f_deep
                        px(im, x, y, col)

    # Sturdy curved dark stem & swollen golden-olive receptacle calyx cup (y=15..27, x=13..18)
    for y in range(16, 27):
        t = (y - 16) / 10.0
        cx = 16.0 - 0.7 * math.sin(t * math.pi)
        hw = 2.6 - 0.8 * t if y < 22 else 1.8 + 1.0 * ((y - 22) / 5.0)
        xl, xr = int(round(cx - hw)), int(round(cx + hw))
        for x in range(xl, xr + 1):
            u = (x - xl) / max(1, xr - xl)
            if y <= 18:
                # Warm golden-lit sepal calyx directly cradling the glowing blossom!
                col = f_gld if u < 0.4 else (p_sep if u < 0.78 else f_drk)
            else:
                col = f_lit if u < 0.32 else (f_mid if u < 0.65 else (f_shd if u < 0.88 else f_deep))
            px(im, x, y, col)

    # 3) Giant TotK Brightbloom Lotus-Lantern Blossom (x=4..27, y=2..20)!
    #    - Back pointed crown petals (3 tips at y=2..11) framing the glowing core
    #    - Blazing incandescent central lantern bulb (cx=16.0, cy=11.0)
    #    - Cupped lateral & foreground pointed golden petals unfurling in 3/4!
    def paint_petal(
        tip_x: float,
        tip_y: float,
        base_x: float,
        base_y: float,
        ctrl_x: float,
        ctrl_y: float,
        max_w: float,
        layer: str,
    ) -> None:
        pts: set[tuple[int, int]] = set()
        steps = 36
        for s in range(steps + 1):
            t = s / steps  # 0 = pointed tip -> 1 = cupped petal base
            cx = (1 - t) ** 2 * tip_x + 2 * (1 - t) * t * ctrl_x + t ** 2 * base_x
            cy = (1 - t) ** 2 * tip_y + 2 * (1 - t) * t * ctrl_y + t ** 2 * base_y
            rad = max_w * (math.sin(math.pi * (t ** 0.72)) ** 0.85)
            if t < 0.08:
                rad = 0.55
            for y in range(int(cy - rad - 1), int(cy + rad + 2)):
                for x in range(int(cx - rad - 1), int(cx + rad + 2)):
                    if math.hypot(x - cx, y - cy) <= rad:
                        pts.add((x, y))

        for (x, y) in pts:
            is_edge = (
                (x - 1, y) not in pts
                or (x + 1, y) not in pts
                or (x, y - 1) not in pts
                or (x, y + 1) not in pts
            )
            dist_core = math.hypot((x - 16.0) / 7.5, (y - 10.8) / 6.0)
            if layer == "back":
                # Back petals have glowing inner concave face facing the blazing core!
                if is_edge:
                    col = p_yel2 if y <= 6 else p_gld2
                elif dist_core < 0.85:
                    col = p_yel2 if dist_core < 0.58 else p_yel1
                else:
                    col = p_pch if x < 18 else p_gld2
            elif layer == "side":
                if is_edge:
                    if y >= 15 or x >= 24:
                        col = p_brz if x > 18 else p_gld1
                    else:
                        col = p_yel2 if y <= 10 else p_yel1
                elif dist_core < 0.82:
                    col = p_yel2 if dist_core < 0.60 else p_yel1
                else:
                    col = p_gld2 if x < 17 else p_amb
            else:
                # Foreground cupped petals: darker warm bronze-amber outer belly below, blazing golden rim on top!
                top_rim = (x, y - 1) not in pts
                bot_rim = (x, y + 1) not in pts
                if top_rim:
                    # Bright glowing upper margin of foreground petal backlit by the incandescent core!
                    col = p_wht if abs(x - 16) <= 4 else p_yel2
                elif bot_rim or y >= 18:
                    col = p_brz if y >= 19 else p_gld1
                elif y <= 14:
                    col = p_yel1 if abs(x - 16) <= 5 else p_pch
                else:
                    col = p_gld2 if x <= 16 else p_amb
            px(im, x, y, col)

    # A) Back crown petals (3 pointed TotK petal tips rising at y=2..4)
    paint_petal(16.0, 2.0,  16.0, 12.5, 16.0, 7.0,  3.8, "back")  # tall center-back crown petal
    paint_petal(9.0,  4.0,  14.0, 13.0, 10.5, 8.5,  3.4, "back")  # upper-left crown petal
    paint_petal(23.0, 4.0,  18.0, 13.0, 21.5, 8.5,  3.4, "back")  # upper-right crown petal

    # B) Sweeping lateral wing petals
    paint_petal(4.5,  9.5,  13.8, 15.5, 7.5,  13.5, 3.3, "side")  # wide left petal
    paint_petal(27.5, 9.5,  18.2, 15.5, 24.5, 13.5, 3.3, "side")  # wide right petal

    # C) Blazing incandescent golden-white central lantern bulb & glowing stamen filaments (cx=16, cy=10.8)!
    for y in range(6, 16):
        for x in range(11, 22):
            dx = (x - 16.0) / 4.4
            dy = (y - 10.6) / 4.0
            r = math.hypot(dx, dy)
            if r <= 0.48:
                px(im, x, y, p_wht)
            elif r <= 0.78:
                px(im, x, y, p_yel2)
            elif r <= 0.96:
                px(im, x, y, p_yel1)
            elif r <= 1.14 and y >= 9:
                # Warm amber-gold petal-cup recess framing the glowing stamen bulb in 3D!
                px(im, x, y, p_amb if x > 16 else p_gld2)

    # Crisp glowing stamen tips crowning the incandescent bulb (y=5..8)
    for sx, sy in [(14, 6), (16, 5), (18, 6), (15, 7), (17, 7)]:
        px(im, sx, sy, p_wht)

    # D) Foreground 3/4 cupped petals wrapping in front of the lower half of the glowing core!
    paint_petal(8.0,  14.0, 14.8, 18.2, 10.5, 17.5, 3.1, "front") # front-left cupped petal
    paint_petal(24.0, 14.0, 17.2, 18.2, 21.5, 17.5, 3.1, "front") # front-right cupped petal
    paint_petal(16.0, 12.5, 16.0, 19.2, 16.0, 16.5, 3.6, "front") # center-front hero cupped petal

    # Warm floating golden pollen sparks radiating around the Giant Brightbloom!
    for gx, gy, gc in [(6, 5, p_yel2), (25, 6, p_yel1), (3, 14, p_pch), (28, 14, p_gld2), (16, 1, p_wht)]:
        px(im, gx, gy, gc)

    return im


# ------------------------------------------------------------------------------
# 16. cave-waterfall-pool.png (48x32, 3x2)
#     Rocky cavern grotto ledge with gentle underground waterfall pouring into
#     a glowing turquoise basin
# ------------------------------------------------------------------------------
def gen_cave_waterfall_pool() -> Image.Image:
    im = new_canvas(48, 32)

    r_blk = R["kuro"][0]        # #14121f deep cavern stone shadow
    r_shd = R["kuro"][1]        # #201e30 dark grotto stone
    r_drk = R["flagstone"][0]   # #2a2a30 dark wet slate
    r_mid1 = R["kuro"][2]       # #2f2e42 wet cavern slate
    r_mid2 = R["kuro"][3]       # #414257 mid grotto rock
    r_lit = R["kuro"][4]        # #575a6c lit grotto shelf
    r_top = R["kuro"][5]        # #727685 3/4 top ledge highlight

    w_abyss = R["teal"][0]      # #0c2a34 deep basin edge
    w_deep = R["teal"][1]       # #144a50 deep grotto water
    w_mid = R["teal"][2]        # #20706c rich turquoise basin
    w_glow = R["teal"][3]       # #3c9888 glowing turquoise water
    w_mnt = R["teal"][4]        # #6cbca0 radiant bioluminescent turquoise
    w_lit = R["teal"][5]        # #a4dcc0 bright glowing plunge aura
    w_ice = R["glass"][6]       # #c4e0e4 silky waterfall mist & ripple
    w_wht = R["white"][6]       # #fcfaf4 crisp waterfall foam crest

    m_shd = R["foliage"][1]
    m_drk = R["foliage"][2]
    m_em1 = R["foliage"][3]
    m_em2 = R["foliage"][4]
    m_lim = R["foliage"][5]

    # 1) Grounded shadow beneath 3/4 grotto rock ledge & front basin dam (y=24..30)
    paint_ground_shadow(im, 24.0, 27.8, 21.2, 3.2, r_blk, w_abyss, seed=181)

    # 2) Upper 3/4 stratified dark cavern grotto shelf (x=3..44, y=1..19)
    ledge_mask = [[False] * 48 for _ in range(32)]
    for y in range(1, 20):
        for x in range(3, 45):
            top_c = 1.5 + 0.9 * math.sin(x * 0.25 + 0.5) + (2.0 if (x < 7 or x > 40) else 0.0)
            xl = 3 + (2 if y < 7 else (1 if y < 13 else 0))
            xr = 44 - (2 if y < 7 else (1 if y < 13 else 0))
            if y >= top_c and xl <= x <= xr:
                ledge_mask[y][x] = True

    for y in range(1, 20):
        for x in range(3, 45):
            if not ledge_mask[y][x]:
                continue
            top_y = y
            while top_y > 0 and ledge_mask[top_y - 1][x]:
                top_y -= 1
            depth = y - top_y
            shelf_d = 6 if (x < 17 or x > 30) else 5

            right_o = x == 47 or not ledge_mask[y][x + 1]
            left_o = x == 0 or not ledge_mask[y][x - 1]
            if right_o:
                px(im, x, y, r_blk)
                continue
            if left_o:
                px(im, x, y, r_top if depth < shelf_d else r_lit)
                continue

            # 3/4 Upper grotto rock table + notched underground feed stream channel (x=18..29)!
            if depth < shelf_d:
                if 18 <= x <= 29:
                    # 3/4 top feed stream emerging from dark cleft at back and flowing to spill lip!
                    su = abs(x - 23.5) / 6.0
                    if depth == 0:
                        col = r_shd if su > 0.6 else w_deep
                    elif su < 0.38:
                        col = w_ice if (x + y) % 3 == 0 else w_mnt
                    elif su < 0.72:
                        col = w_glow
                    else:
                        col = w_mid
                else:
                    u = (x - 4) / 40.0
                    if depth == shelf_d - 1:
                        col = r_top if u < 0.58 else r_lit
                    else:
                        col = r_lit if u < 0.52 else r_mid2
                px(im, x, y, col)
                continue

            if depth == shelf_d:
                px(im, x, y, r_shd if x < 28 else r_blk)
                continue

            # Stratified wet cavern cliff face behind the waterfall & basin
            u = (x - 4) / 40.0
            if y in (11, 15):
                col = r_blk if u > 0.5 else r_shd
            elif 15 <= x <= 32:
                # Wet rock wall flanking the waterfall catches turquoise water-bounce light!
                col = w_abyss if abs(x - 23.5) > 7.5 else w_deep
            elif u < 0.35:
                col = r_mid2
            else:
                col = r_mid1 if u < 0.75 else r_shd
            px(im, x, y, col)

    # 3) 3/4 Rimstone grotto basin (x=3..44, y=15..30) cradling a glowing turquoise water pool!
    for y in range(15, 31):
        for x in range(3, 45):
            dx = (x - 23.8) / 20.5
            dy = (y - 23.2) / 6.8
            r = math.hypot(dx, dy) + 0.03 * math.sin(x * 0.8 + y)
            if r > 1.0:
                continue

            # Inner glowing turquoise pool ellipse shifted up so front stone rim wall is 3px thick (y=27..29)!
            wdx = (x - 23.8) / 17.2
            wdy = (y - 22.2) / 4.6
            wr = math.hypot(wdx, wdy)

            if wr <= 1.0:
                if y <= 17:
                    # 2px inner back grotto wall directly above water surface (illuminated by turquoise glow!)
                    px(im, x, y, w_mid if abs(x - 23.5) < 9 else w_abyss)
                    continue
                # Radial turquoise bioluminescent glow strongest around plunge center (23.8, 21.5)!
                pr = math.hypot((x - 23.8) / 13.5, (y - 21.5) / 3.8)
                if pr < 0.34:
                    col = w_lit
                elif pr < 0.58:
                    col = w_mnt
                elif pr < 0.82:
                    col = w_glow
                elif wr < 0.88:
                    col = w_mid
                else:
                    col = w_deep
                px(im, x, y, col)
            else:
                # Sculpted 3/4 stone basin rim lip & front wall (catching subtle teal inner rim bounce!)
                if r > 0.90 and y >= 28:
                    col = r_blk
                elif y >= 28:
                    col = r_mid2 if dx < -0.15 else (r_mid1 if dx < 0.4 else r_shd)
                elif wr <= 1.14 and y >= 24:
                    # Wet inner top lip of front stone dam reflecting turquoise pool glow!
                    col = w_mid if abs(dx) < 0.45 else r_top
                else:
                    col = r_top if dx < -0.1 else (r_lit if dx < 0.45 else r_mid2)
                px(im, x, y, col)

    # 4) Gentle silky underground waterfall pouring from upper spill lip (y=6..21, x=19..28) into the basin!
    for y in range(6, 22):
        v = (y - 6) / 15.0
        # Slight graceful flare as gentle veil approaches the plunge line y=21
        xl = 19 - (1 if y >= 18 else 0)
        xr = 28 + (1 if y >= 18 else 0)
        sp = max(1, xr - xl)
        for x in range(xl, xr + 1):
            u = (x - xl) / sp
            # Vertical silky water threads & aerated white foam ribbons
            stream_rib = x in (20, 23, 26)
            if y <= 7:
                # Rounded 3/4 rollover crest at spill lip!
                col = w_wht if stream_rib else w_ice
            elif stream_rib:
                col = w_wht if (y % 4 != 2) else w_ice
            elif x in (xl, xr):
                col = w_glow if x == xl else w_mid
            elif (x + y) % 3 == 0:
                col = w_ice if v > 0.5 else w_lit
            else:
                col = w_mnt if u < 0.6 else w_glow
            px(im, x, y, col)

    # 5) Frothy plunge foam cushion & concentric glowing ripple rings on the turquoise pool surface!
    # Plunge foam collar at (x=17..30, y=20..22)
    hspan(im, 20, 18, 29, w_ice)
    hspan(im, 21, 17, 30, w_wht)
    hspan(im, 22, 19, 28, w_ice)
    px(im, 17, 21, w_ice)
    px(im, 30, 21, w_lit)

    # Concentric horizontal foreshortened 3/4 ripple arcs across the glowing turquoise basin
    ripple_pts = [
        # Inner bright ring
        (15, 21, w_ice), (16, 22, w_ice), (21, 23, w_wht), (22, 23, w_ice), (25, 23, w_ice), (26, 23, w_wht),
        (31, 22, w_ice), (32, 21, w_lit),
        # Outer gentle turquoise meniscus glints
        (11, 22, w_lit), (12, 23, w_mnt), (17, 25, w_ice), (18, 25, w_lit), (23, 25, w_lit),
        (28, 25, w_ice), (29, 25, w_lit), (35, 23, w_lit), (36, 22, w_mnt),
    ]
    for rx, ry, rc in ripple_pts:
        px(im, rx, ry, rc)

    # 6) Damp cavern moss tufts & tiny bioluminescent teal moss flecks on grotto shoulders & dam rim!
    moss_spots = [
        (7, 4, 6, 3, True),    # upper-left grotto ledge moss
        (34, 4, 6, 3, False),  # upper-right grotto ledge moss
        (5, 24, 5, 3, True),   # front-left basin rim moss
        (38, 25, 5, 3, False), # front-right basin rim moss
    ]
    for mx0, my0, mw, mh, lit in moss_spots:
        for dy in range(mh):
            for dx in range(mw):
                if (dy == 0 or dy == mh - 1) and (dx == 0 or dx == mw - 1):
                    continue
                mx, my = mx0 + dx, my0 + dy
                if dy == 0:
                    col = m_lim if (lit and dx < mw // 2) else m_em2
                elif dy == mh - 1:
                    col = m_shd
                else:
                    col = m_em1 if dx < mw // 2 else m_drk
                px(im, mx, my, col)

    # Tiny glowing turquoise moss/lichen pinpoints on damp grotto stones
    for gx, gy in [(11, 5), (36, 5), (8, 25)]:
        px(im, gx, gy, w_mnt)

    return im


# ==============================================================================
# 4x Zoomed 4-Biome Cave Visual QA Sheet (`w2_b4_cave_biomes_4x.png`)
# ==============================================================================
def build_qa_sheet(sprites: dict[str, Image.Image], out_path: Path) -> None:
    """Renders a 4x zoomed 4-biome subterranean QA sheet beside & in front of 24x32 RPG characters."""
    sw, sh = 360, 268
    scene = Image.new("RGBA", (sw, sh), R["tarmac"][1])

    # 4 distinct low-contrast subterranean floor zones so every cave biome sits on authentic ground:
    #   Row 1 (y=0..63):   Karst Limestone Cavern floor (warm buff-slate flagstone/stone low-contrast)
    #   Row 2 (y=64..129): Volcanic Basalt Cavern floor (dark charcoal tarmac/kuro low-contrast)
    #   Row 3 (y=130..199): Glacial Ice Cavern floor (frosted slate-blue tile/coolwhite low-contrast)
    #   Row 4 (y=200..267): Deep Bioluminescent Grotto floor (dark damp slate-teal tarmac/midori)
    for y in range(0, sh, 2):
        for x in range(0, sw, 3):
            h = _hash2d(x // 3, y // 2, 211)
            if y < 64:
                c = R["flagstone"][1] if h < 0.25 else (R["flagstone"][2] if h < 0.78 else R["stone"][2])
            elif y < 130:
                c = R["tarmac"][0] if h < 0.28 else (R["tarmac"][1] if h < 0.78 else R["kuro"][2])
            elif y < 200:
                c = R["tile"][2] if h < 0.25 else (R["tile"][3] if h < 0.76 else R["tile"][4])
            else:
                c = R["midori"][0] if h < 0.26 else (R["tarmac"][0] if h < 0.74 else R["midori"][1])

            for dy in range(2):
                for dx in range(3):
                    if x + dx < sw and y + dy < sh:
                        scene.putpixel((x + dx, y + dy), c)

    # Subtle 1px horizontal biome divider lines + vertical clearance-demo column divider (x=286)
    for dy_line in (64, 130, 200):
        hspan(scene, dy_line, 0, sw - 1, R["kuro"][0])
    for vy in range(0, 200):
        if vy % 2 == 0:
            px(scene, 286, vy, R["kuro"][0])

    def paste(sp: Image.Image, x: int, y: int) -> None:
        scene.alpha_composite(sp, (x, y))

    hero: Image.Image | None = None
    if CHARSET_PATH.exists():
        charset = Image.open(CHARSET_PATH).convert("RGBA")
        hero = charset.crop((24, 64, 48, 96))  # 24x32 front-facing idle RPG character

    # Row 1: Limestone Cave (4) + Hero beside arch + Hero in front of arch mouth
    paste(sprites["cave-arch-limestone.png"], 10, 4)
    if hero:
        paste(hero, 62, 19)
    paste(sprites["stalagmite-tall.png"], 110, 18)
    paste(sprites["stalagmite-cluster.png"], 152, 18)
    paste(sprites["limestone-pillar.png"], 216, 4)
    paste(sprites["cave-arch-limestone.png"], 298, 4)
    if hero:
        paste(hero, 310, 19)

    # Row 2: Volcanic Cave (4) + Hero beside arch + Hero in front of arch mouth
    paste(sprites["cave-arch-volcanic.png"], 10, 70)
    if hero:
        paste(hero, 62, 85)
    paste(sprites["basalt-column-cluster.png"], 110, 70)
    paste(sprites["magma-vent-fissure.png"], 170, 84)
    paste(sprites["obsidian-spire.png"], 226, 70)
    paste(sprites["cave-arch-volcanic.png"], 298, 70)
    if hero:
        paste(hero, 310, 85)

    # Row 3: Ice Cavern (4) + Hero beside arch + Hero in front of arch mouth
    paste(sprites["cave-arch-ice.png"], 10, 138)
    if hero:
        paste(hero, 62, 153)
    paste(sprites["ice-crystal-spire.png"], 108, 138)
    paste(sprites["frozen-waterfall-wall.png"], 162, 138)
    paste(sprites["icicle-cluster-ground.png"], 236, 154)
    paste(sprites["cave-arch-ice.png"], 298, 138)
    if hero:
        paste(hero, 310, 153)

    # Row 4: Glowing Underground Flora & Water (4) + Hero
    paste(sprites["luminous-crystal-giant.png"], 16, 208)
    if hero:
        paste(hero, 62, 222)
    paste(sprites["glow-mushroom-cluster.png"], 104, 222)
    paste(sprites["brightbloom-giant-bud.png"], 162, 222)
    paste(sprites["cave-waterfall-pool.png"], 222, 222)

    zoomed = scene.resize((sw * 4, sh * 4), Image.Resampling.NEAREST)
    draw = ImageDraw.Draw(zoomed)

    labels = [
        # Row 1 labels
        (16,   212, "1. cave-arch-limestone (48x48)"),
        (244,  212, "Hero 24x32"),
        (404,  212, "2. stalagmite-tall (16x32)"),
        (590,  212, "3. stalagmite-cluster (32x32)"),
        (844,  212, "4. limestone-pillar (32x48)"),
        (1176, 212, "In-Mouth Clearance (26x32)"),
        # Row 2 labels
        (16,   476, "5. cave-arch-volcanic (48x48)"),
        (244,  476, "Hero 24x32"),
        (412,  476, "6. basalt-column-cluster (32x48)"),
        (660,  476, "7. magma-vent-fissure (32x32)"),
        (884,  476, "8. obsidian-spire (32x48)"),
        (1176, 476, "In-Mouth Clearance (26x32)"),
        # Row 3 labels
        (16,   756, "9. cave-arch-ice (48x48)"),
        (244,  756, "Hero 24x32"),
        (404,  756, "10. ice-crystal-spire (32x48)"),
        (636,  756, "11. frozen-waterfall-wall (48x48)"),
        (918,  756, "12. icicle-cluster-ground (32x32)"),
        (1176, 756, "In-Mouth Clearance (26x32)"),
        # Row 4 labels
        (20,   1036, "13. luminous-crystal-giant (32x48)"),
        (250,  1036, "Hero"),
        (388,  1036, "14. glow-mushroom-cluster (32x32)"),
        (634,  1036, "15. brightbloom-giant-bud (32x32)"),
        (884,  1036, "16. cave-waterfall-pool (48x32)"),
        (1168, 1036, "All 3 Arches: 48x48 (3x3)"),
    ]
    for lx, ly, text in labels:
        draw.text((lx + 2, ly + 2), text, fill=(20, 18, 31, 255))
        draw.text((lx, ly), text, fill=(250, 243, 220, 255))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    zoomed.save(out_path)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgb = load_palette(PALETTE_PATH)

    builders = [
        # Limestone Cave (4)
        ("cave-arch-limestone.png", gen_cave_arch_limestone),
        ("stalagmite-tall.png", gen_stalagmite_tall),
        ("stalagmite-cluster.png", gen_stalagmite_cluster),
        ("limestone-pillar.png", gen_limestone_pillar),
        # Volcanic Cave (4)
        ("cave-arch-volcanic.png", gen_cave_arch_volcanic),
        ("basalt-column-cluster.png", gen_basalt_column_cluster),
        ("magma-vent-fissure.png", gen_magma_vent_fissure),
        ("obsidian-spire.png", gen_obsidian_spire),
        # Ice Cavern (4)
        ("cave-arch-ice.png", gen_cave_arch_ice),
        ("ice-crystal-spire.png", gen_ice_crystal_spire),
        ("frozen-waterfall-wall.png", gen_frozen_waterfall_wall),
        ("icicle-cluster-ground.png", gen_icicle_cluster_ground),
        # Glowing Underground Flora & Water (4)
        ("luminous-crystal-giant.png", gen_luminous_crystal_giant),
        ("glow-mushroom-cluster.png", gen_glow_mushroom_cluster),
        ("brightbloom-giant-bud.png", gen_brightbloom_giant_bud),
        ("cave-waterfall-pool.png", gen_cave_waterfall_pool),
    ]

    sprites: dict[str, Image.Image] = {}
    all_ok = True
    print(
        f"{'Sprite':<28} {'Size':<8} {'Opaque':>7} {'Cols':>5} "
        f"{'pv':>3} {'av':>3} {'blk':>4} {'dL_span':>8} {'adj_dL':>7}  Status"
    )
    print("-" * 96)
    for fname, fn in builders:
        im = fn()
        out_p = OUT_DIR / fname
        im.save(out_p)
        sprites[fname] = im

        rep = verify_sprite(out_p, allowed_rgb, forbid_pure_black=True)
        status = "PASS" if rep.ok else f"FAIL ({'; '.join(rep.errors)})"
        if not rep.ok:
            all_ok = False
        print(
            f"{fname:<28} {f'{rep.width}x{rep.height}':<8} "
            f"{rep.opaque_pixels:>7} {rep.unique_colors:>5} "
            f"{rep.palette_violations:>3} {rep.alpha_violations:>3} {rep.pure_black_pixels:>4} "
            f"{rep.oklab_dl_span:>8.2f} {rep.adj_oklab_dl:>7.2f}  {status}"
        )

    build_qa_sheet(sprites, QA_PATH)
    print("-" * 96)
    print(f"Verified: {sum(1 for _ in sprites)}/{len(builders)} PASS")
    print(f"QA Sheet written to: {QA_PATH}")
    if not all_ok:
        sys.exit(1)


if __name__ == "__main__":
    main()
