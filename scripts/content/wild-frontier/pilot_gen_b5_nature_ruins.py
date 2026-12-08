#!/usr/bin/env python3
"""BoTW 2D Open-World Pilot — Batch 5: Hyrule Trees, Ruined Temple Arch & Multi-State Destructibles.

Generates 7 strict 16px-grid 3/4 top-down sprites locked 100% to `fable-city.json`
(pv=0, av=0, #000000=0px, binary alpha 0|255) and renders a 4x Visual QA sheet `_qa_b5_4x.png`.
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
OUT_DIR = Path(
    "/home/main/.t3/userdata/providers/antigravity/"
    "1215d1df389046c18c14329ef8e6783cda7be00ee4378020db0a7caae29fa63b/"
    "antigravity-acp/brain/2a245a3e-da0d-44c2-91fa-33cfc9f91534/"
    "scratch/botw_pilot/b5_nature_ruins"
)


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    out: dict[str, list[tuple[int, int, int, int]]] = {}
    for k, hexes in raw.items():
        out[k] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            for h in hexes
        ]
    return out


R = load_ramps()
CLEAR = (0, 0, 0, 0)


def new_canvas(w: int, h: int) -> Image.Image:
    return Image.new("RGBA", (w, h), CLEAR)


def px(im: Image.Image, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    if 0 <= x < im.width and 0 <= y < im.height:
        im.putpixel((x, y), col)


def hspan(im: Image.Image, y: int, x0: int, x1: int, col: tuple[int, int, int, int]) -> None:
    if 0 <= y < im.height:
        for x in range(max(0, x0), min(im.width - 1, x1) + 1):
            im.putpixel((x, y), col)


def _hash2d(x: int, y: int, seed: int = 0) -> float:
    n = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFF) / 65536.0


def _leaf_wave(angle: float, seed: int) -> float:
    return (
        0.10 * math.sin(angle * 5.0 + seed * 1.1)
        + 0.07 * math.cos(angle * 9.0 - seed * 0.7)
        + 0.045 * math.sin(angle * 14.0 + seed * 2.3)
    )


def paint_dappled_tree_shadow(
    im: Image.Image,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    seed: int = 7,
) -> None:
    """Grounded opaque dappled canopy shadow with feathered 1px checkerboard edge (av=0)."""
    c_core = R["foliage"][0]   # #0e2024 deep forest shadow core
    c_mid = R["foliage"][1]    # #163428 rich grass shadow
    c_rim = R["moss"][0]       # #232a1c olive-umbra rim

    for y in range(int(cy - ry - 2), int(cy + ry + 3)):
        for x in range(int(cx - rx - 3), int(cx + rx + 4)):
            if not (0 <= x < im.width and 0 <= y < im.height):
                continue
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            ang = math.atan2(dy, dx)
            d = math.hypot(dx, dy) - _leaf_wave(ang, seed) * 0.75
            if d <= 0.64:
                if 0.38 < d < 0.58 and _hash2d(x // 2, y // 2, seed + 19) > 0.84:
                    px(im, x, y, c_mid)
                else:
                    px(im, x, y, c_core if d < 0.38 else c_mid)
            elif d <= 0.88:
                px(im, x, y, c_mid if (x + y) % 2 == 0 else c_rim)
            elif d <= 1.04:
                if (x + y) % 2 == 0 and _hash2d(x, y, seed + 3) > 0.28:
                    px(im, x, y, c_rim)


def paint_gnarled_trunk(
    im: Image.Image,
    base_x: float,
    top_y: int,
    base_y: int,
    waist_w: float,
    lean: float = 0.0,
    roots: list[tuple[float, int, float, int, float]] | None = None,
    knot_y: int | None = None,
) -> None:
    """Sculpts a sturdy 3/4 gnarled trunk with solid buttress root collar & tapered splayed roots."""
    w_out = R["wood"][0]      # #1e1420 deep bark shadow outline
    w_shd = R["wood"][1]      # #33202a dark bark shade
    w_fur = R["wood"][2]      # #4a2e2c bark furrow
    w_mid = R["wood"][3]      # #633f2e warm bark mid
    w_lit = R["wood"][4]      # #7e5536 sunlit bark
    w_hi = R["wood"][5]       # #9b6f44 bright bark ridge
    c_hi = R["cedar"][4]      # #b88e5c warm sunlit highlight
    moss_d = R["moss"][1]     # #3a4526 shady moss
    moss_m = R["moss"][2]     # #566432 mid moss

    # Upper fork boughs disappearing into canopy shadow
    for by in range(top_y - 4, top_y + 3):
        t = (top_y + 2 - by) / 6.0
        lx = int(round(base_x + lean - 2.6 * t))
        rx = int(round(base_x + lean + 2.9 * t))
        for dx in range(-2, 2):
            px(im, lx + dx, by, w_out if dx >= 1 else w_shd)
            px(im, rx + dx, by, w_out if dx >= 0 else w_shd)

    # Solid main trunk + broad buttress root collar down to base_y
    span_h = max(1, base_y - top_y)
    for y in range(top_y, base_y + 1):
        v = (y - top_y) / span_h
        cx = base_x + lean * (1.0 - v) + 0.45 * math.sin(v * 3.5)
        flare = 1.3 * ((1.0 - v) ** 2.4 if v < 0.28 else 0.0) + 4.4 * (max(0.0, v - 0.52) / 0.48) ** 1.65
        hw = waist_w * 0.5 + flare
        x0 = int(math.floor(cx - hw))
        x1 = int(math.ceil(cx + hw))
        width = max(1, x1 - x0)
        for x in range(x0, x1 + 1):
            u = (x - x0) / width
            # Carve shallow natural arch notches only along the very bottom row between buttresses
            if y >= base_y - 1 and (0.28 < u < 0.42 or 0.60 < u < 0.74):
                if y == base_y:
                    continue
                px(im, x, y, w_out)
                continue

            if x == x0:
                col = w_fur if v > 0.22 else w_shd
            elif x == x1:
                col = w_out
            elif y < top_y + 3:
                col = w_out if u > 0.52 else w_shd
            elif y == top_y + 3 and u < 0.52:
                col = w_fur
            else:
                ridge = math.sin((x - cx) * 1.8 + y * 0.35)
                if u < 0.27:
                    col = c_hi if (ridge > 0.32 and 0.30 < v < 0.88) else w_hi
                elif u < 0.52:
                    col = w_lit if ridge > -0.15 else w_mid
                elif u < 0.76:
                    col = w_mid if ridge > 0.22 else w_fur
                else:
                    col = w_shd

                if v > 0.68 and 0.56 <= u <= 0.86 and (x + y) % 3 == 0:
                    col = moss_d if u > 0.72 else moss_m
            px(im, x, y, col)

    if knot_y is not None:
        kx = int(round(base_x + 0.4))
        px(im, kx, knot_y, w_out)
        px(im, kx, knot_y + 1, w_shd)
        px(im, kx - 1, knot_y, w_fur)
        px(im, kx - 1, knot_y + 1, w_hi)
        px(im, kx + 1, knot_y, w_shd)

    # Thick tapered buttress roots radiating seamlessly from the solid root collar
    if roots:
        for rx0, ry0, rx1, ry1, r_rad in roots:
            steps = int(max(abs(rx1 - rx0), abs(ry1 - ry0), 1) * 2)
            going_left = rx1 < rx0
            for s in range(steps + 1):
                t = s / steps
                cx_r = rx0 + (rx1 - rx0) * t
                cy_r = ry0 + (ry1 - ry0) * t + 0.35 * math.sin(t * math.pi)
                rad = max(0.75, r_rad * (1.0 - 0.62 * t))
                ix0, ix1 = int(math.floor(cx_r - rad)), int(math.ceil(cx_r + rad))
                iy0, iy1 = int(math.floor(cy_r - rad * 0.8)), int(math.ceil(cy_r + rad * 0.8))
                for y in range(iy0, iy1 + 1):
                    for x in range(ix0, ix1 + 1):
                        d = math.hypot((x - cx_r) / rad, (y - cy_r) / (rad * 0.85))
                        if d > 1.0:
                            continue
                        rel_y = y - cy_r
                        if rel_y < -0.25 * rad:
                            col = c_hi if (going_left and t < 0.65) else (w_hi if going_left else w_lit)
                        elif rel_y < 0.35 * rad:
                            col = w_lit if going_left else w_mid
                        else:
                            col = w_fur if (going_left and d < 0.7) else w_out
                        px(im, x, y, col)


def paint_canopy_lobes(
    im: Image.Image,
    lobes: list[tuple[float, float, float, float, float, int]],
    tufts: list[tuple[int, int, int, str]],
) -> None:
    """Sculpts multi-lobed 3/4 BotW foliage with crisp inter-lobe occlusion valleys & leaf tufts."""
    c_deep = R["foliage"][0]   # #0e2024 deepest crevice
    c_oli = R["moss"][0]       # #232a1c shaded rim outline
    c_shd1 = R["foliage"][1]   # #163428 deep under-canopy shade
    c_shd2 = R["foliage"][2]   # #204c2c cool emerald shadow
    c_em1 = R["foliage"][3]    # #2f6a36 sunlit-edge outline & rich emerald base
    c_em2 = R["lawn"][2]       # #3d7b39 mid emerald leaf mass
    c_em3 = R["foliage"][4]    # #4b8c3c warm emerald leaf cluster
    c_lim1 = R["lawn"][4]      # #5c9c3d vibrant highland green
    c_lim2 = R["foliage"][5]   # #73b83e sunlit golden-lime cluster
    c_gold = R["foliage"][6]   # #a4d468 BotW sunlit crown crest highlight

    tone_table = [c_deep, c_shd1, c_shd2, c_em1, c_em2, c_em3, c_lim1, c_lim2, c_gold]

    for idx, (cx, cy, rx, ry, sun_bias, seed) in enumerate(lobes):
        # Cast stronger 3px emerald occlusion valley underneath foreground boughs for bold 3D layering
        if idx >= 2:
            for y in range(int(cy - ry - 1), int(cy + ry + 5)):
                for x in range(int(cx - rx - 2), int(cx + rx + 4)):
                    if not (0 <= x < im.width and 0 <= y < im.height):
                        continue
                    if im.getpixel((x, y))[3] == 0:
                        continue
                    dx = (x - (cx + 1.2)) / (rx + 0.9)
                    dy = (y - (cy + 2.3)) / (ry + 1.1)
                    ang = math.atan2(dy, dx)
                    d = math.hypot(dx, dy) - _leaf_wave(ang, seed)
                    if 0.76 <= d <= 1.16 and dy > -0.05:
                        px(im, x, y, c_shd2 if d > 1.04 else (c_shd1 if d > 0.90 else c_deep))

        for y in range(int(cy - ry - 3), int(cy + ry + 3)):
            for x in range(int(cx - rx - 3), int(cx + rx + 3)):
                if not (0 <= x < im.width and 0 <= y < im.height):
                    continue
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                ang = math.atan2(dy, dx)
                rad = math.hypot(dx, dy)
                edge = 1.0 + _leaf_wave(ang, seed)
                if rad > edge:
                    continue

                rim_dist = edge - rad
                sun_dir = (-0.62 * dx - 0.78 * dy)
                if rim_dist <= 0.14:
                    is_outer = im.getpixel((x, y))[3] == 0
                    if sun_dir > 0.18:
                        px(im, x, y, c_em1 if is_outer else c_em2)
                    elif sun_dir > -0.22:
                        px(im, x, y, c_shd2 if is_outer else c_shd1)
                    else:
                        px(im, x, y, c_oli if is_outer else c_shd1)
                    continue

                cell_x = (x + (y // 2)) // 3
                cell_y = y // 2
                tuft_bump = (_hash2d(cell_x, cell_y, seed) - 0.48) * 0.36

                lx = dx + 0.36
                ly = dy + 0.44
                dome = max(0.0, 1.0 - 0.54 * (lx * lx + ly * ly))
                lit = dome * 0.72 + sun_dir * 0.28 + sun_bias + tuft_bump

                if lit >= 0.93:
                    t_idx = 8
                elif lit >= 0.79:
                    t_idx = 7
                elif lit >= 0.66:
                    t_idx = 6
                elif lit >= 0.53:
                    t_idx = 5
                elif lit >= 0.40:
                    t_idx = 4
                elif lit >= 0.27:
                    t_idx = 3
                elif lit >= 0.14:
                    t_idx = 2
                else:
                    t_idx = 1
                px(im, x, y, tone_table[t_idx])

    tuft_shapes = [
        ([(-1, 0), (0, 0), (1, 0), (-2, 1), (-1, 1), (0, 1), (2, 1)], [(0, 2), (1, 2)]),
        ([(0, 0), (1, 0), (-1, 1), (0, 1), (1, 1), (2, 1)], [(-1, 2), (0, 2), (1, 2)]),
        ([(0, 0), (1, 0), (-1, 1), (0, 1)], [(1, 1), (0, 2)]),
    ]
    mode_pal = {
        "gold": (c_gold, c_lim2),
        "lime": (c_lim2, c_em3),
        "vivid": (c_lim1, c_em2),
        "em": (c_em3, c_em1),
        "shade": (c_em1, c_shd1),
        "crevice": (c_shd1, c_deep),
    }
    for tx, ty, var, mode in tufts:
        hi_c, lo_c = mode_pal[mode]
        top_pts, bot_pts = tuft_shapes[var % len(tuft_shapes)]
        for ox, oy in top_pts:
            if 0 <= tx + ox < im.width and 0 <= ty + oy < im.height and im.getpixel((tx + ox, ty + oy))[3] > 0:
                px(im, tx + ox, ty + oy, hi_c)
        for ox, oy in bot_pts:
            if 0 <= tx + ox < im.width and 0 <= ty + oy < im.height and im.getpixel((tx + ox, ty + oy))[3] > 0:
                px(im, tx + ox, ty + oy, lo_c)


# ==============================================================================
# 1. hyrule-oak-tree.png (48x64, 3x4 tiles)
# ==============================================================================
def gen_hyrule_oak_tree() -> Image.Image:
    im = new_canvas(48, 64)

    paint_dappled_tree_shadow(im, cx=25.0, cy=57.0, rx=16.5, ry=4.8, seed=11)

    oak_roots = [
        (20.0, 54, 13.0, 58, 1.7),
        (21.5, 55, 18.0, 60, 1.5),
        (25.5, 55, 28.5, 60, 1.5),
        (27.0, 54, 34.0, 58, 1.7),
    ]
    paint_gnarled_trunk(
        im,
        base_x=23.5,
        top_y=37,
        base_y=57,
        waist_w=6.4,
        lean=-0.6,
        roots=oak_roots,
        knot_y=45,
    )

    oak_lobes = [
        (12.5, 30.5, 11.2, 8.5, -0.10, 101),
        (35.5, 30.0, 11.2, 8.8, -0.25, 102),
        (24.5, 33.0, 10.8, 7.6, -0.19, 103),
        (11.0, 19.5, 10.2, 8.8, 0.08, 104),
        (36.0, 19.5, 10.5, 8.8, -0.10, 105),
        (23.0, 24.5, 11.2, 8.0, 0.04, 109),
        (30.5, 16.0, 9.8, 8.0, 0.02, 108),
        (16.0, 15.5, 10.2, 8.2, 0.16, 107),
        (23.5, 9.0, 11.0, 7.8, 0.16, 106),
    ]
    oak_tufts = [
        (19, 3, 0, "gold"), (23, 4, 1, "gold"), (16, 7, 2, "lime"),
        (9, 13, 0, "gold"), (13, 12, 1, "gold"), (18, 14, 0, "lime"),
        (6, 17, 1, "lime"), (11, 17, 2, "gold"), (15, 18, 1, "vivid"),
        (27, 11, 0, "lime"), (31, 13, 1, "vivid"), (35, 15, 2, "em"),
        (16, 21, 2, "crevice"), (26, 20, 2, "crevice"),
        (19, 22, 0, "gold"), (23, 23, 1, "lime"), (27, 24, 2, "vivid"),
        (7, 26, 1, "lime"), (11, 27, 0, "vivid"), (15, 29, 2, "em"),
        (21, 29, 1, "vivid"), (25, 30, 0, "em"), (30, 27, 1, "em"),
        (35, 23, 0, "shade"), (39, 26, 1, "shade"), (34, 32, 2, "crevice"),
        (22, 35, 1, "shade"), (13, 34, 2, "shade"),
    ]
    paint_canopy_lobes(im, oak_lobes, oak_tufts)
    return im


# ==============================================================================
# 2. hyrule-apple-tree.png (48x64, 3x4 tiles)
# ==============================================================================
def paint_apple(im: Image.Image, ax: int, ay: int, in_canopy: bool = True) -> None:
    """Sculpts a crisp ripe 3x3 ruby-red BotW apple tucked into a dark leaf pocket."""
    if in_canopy:
        for ox, oy in [(-1, 0), (3, 0), (-1, 1), (3, 1), (0, 3), (1, 3), (2, 3), (3, 2)]:
            if 0 <= ax + ox < im.width and 0 <= ay + oy < im.height and im.getpixel((ax + ox, ay + oy))[3] > 0:
                px(im, ax + ox, ay + oy, R["foliage"][0] if oy >= 2 else R["foliage"][1])
        px(im, ax + 1, ay - 1, R["wood"][1])
        px(im, ax + 2, ay - 1, R["foliage"][4])

    c_hi = R["red"][5]     # #ee9a6a crisp sunlit dot
    c_lit = R["red"][3]    # #b84434 bright ripe red
    c_mid = R["red"][2]    # #8e2a30 rich ruby core
    c_shd = R["red"][1]    # #641a30 shaded curve
    c_deep = R["maple"][1] # #4c1428 deep crimson underside

    px(im, ax, ay, c_lit)
    px(im, ax + 1, ay, c_mid)
    px(im, ax + 2, ay, c_lit)

    px(im, ax, ay + 1, c_hi)
    px(im, ax + 1, ay + 1, c_lit)
    px(im, ax + 2, ay + 1, c_shd)

    px(im, ax, ay + 2, c_mid)
    px(im, ax + 1, ay + 2, c_shd)
    px(im, ax + 2, ay + 2, c_deep)


def gen_hyrule_apple_tree() -> Image.Image:
    im = new_canvas(48, 64)

    paint_dappled_tree_shadow(im, cx=24.5, cy=57.0, rx=15.5, ry=4.6, seed=29)

    apple_roots = [
        (20.5, 54, 14.5, 58, 1.6),
        (22.5, 55, 20.0, 60, 1.4),
        (25.5, 55, 28.5, 59, 1.4),
        (26.5, 54, 33.0, 57, 1.5),
    ]
    paint_gnarled_trunk(
        im,
        base_x=24.0,
        top_y=38,
        base_y=57,
        waist_w=5.8,
        lean=-1.6,
        roots=apple_roots,
        knot_y=47,
    )

    apple_lobes = [
        (11.0, 29.0, 9.5, 8.0, -0.06, 201),
        (36.5, 28.5, 9.8, 8.2, -0.22, 202),
        (23.5, 33.5, 10.2, 7.5, -0.15, 203),
        (10.5, 19.5, 9.2, 7.8, 0.11, 206),
        (35.5, 20.0, 9.5, 7.8, -0.08, 207),
        (23.0, 22.0, 11.0, 8.5, 0.08, 208),
        (31.0, 12.0, 9.6, 7.8, 0.03, 205),
        (16.0, 10.5, 10.2, 8.0, 0.17, 204),
    ]
    apple_tufts = [
        (12, 5, 0, "gold"), (16, 6, 1, "gold"), (20, 8, 2, "lime"),
        (28, 7, 0, "lime"), (32, 9, 1, "vivid"),
        (6, 16, 1, "gold"), (10, 17, 0, "lime"),
        (19, 17, 0, "gold"), (23, 18, 1, "lime"), (28, 19, 2, "vivid"),
        (7, 26, 1, "vivid"), (19, 28, 0, "vivid"), (24, 30, 1, "em"),
        (34, 24, 0, "em"), (37, 28, 1, "shade"), (23, 35, 2, "shade"),
    ]
    paint_canopy_lobes(im, apple_lobes, apple_tufts)

    # 7 organically staggered ripe ruby-red apples (asymmetric orchard distribution!)
    canopy_apples = [
        (14, 9),   # high sunlit left crown
        (28, 12),  # upper-right crown cluster
        (7, 20),   # outer-left bough
        (18, 22),  # central lower-left pocket
        (25, 18),  # central upper-right pocket
        (35, 23),  # lower-right shaded bough
        (13, 30),  # low drooping left bough
    ]
    for ax, ay in canopy_apples:
        paint_apple(im, ax, ay, in_canopy=True)

    # 1 fallen ripe apple nestled beside the eastern buttress root
    fx, fy = 30, 57
    hspan(im, fy + 3, fx, fx + 2, R["foliage"][0])
    px(im, fx + 3, fy + 2, R["foliage"][0])
    paint_apple(im, fx, fy, in_canopy=False)
    px(im, fx + 1, fy - 1, R["wood"][2])

    return im


# ==============================================================================
# 3. tree-stump.png (16x16, 1x1 tile) — Multi-state logging state 2
# ==============================================================================
def gen_tree_stump() -> Image.Image:
    im = new_canvas(16, 16)

    w_out = R["wood"][0]
    w_shd = R["wood"][1]
    w_fur = R["wood"][2]
    w_mid = R["wood"][3]
    w_lit = R["wood"][4]
    w_hi = R["wood"][5]

    cut_hi = R["cream"][5]
    cut_pale = R["cream"][4]
    cut_ring = R["cedar"][5]
    cut_core = R["cedar"][3]
    shd_gnd = R["foliage"][0]

    # Grounded shadow
    hspan(im, 13, 2, 14, shd_gnd)
    hspan(im, 14, 3, 13, shd_gnd)
    px(im, 1, 13, R["moss"][0])
    px(im, 14, 12, R["moss"][0])

    # Sturdy 10px trunk collar flaring into 14px splayed buttress roots
    row_spans = {
        5: (3, 12),
        6: (3, 12),
        7: (3, 12),
        8: (3, 12),
        9: (3, 12),
        10: (2, 13),
        11: (2, 13),
        12: (1, 14),
        13: (2, 13),
    }
    for y, (x0, x1) in row_spans.items():
        for x in range(x0, x1 + 1):
            if x == x0:
                c = w_fur if y < 11 else w_mid
            elif x == x1:
                c = w_out
            elif x <= 5:
                c = w_hi if (x == 4 and y in (7, 8, 9, 10)) else w_lit
            elif x <= 8:
                c = w_mid if (x + y) % 3 != 0 else w_fur
            elif x <= 10:
                c = w_fur if x == 9 else w_shd
            else:
                c = w_shd if x < x1 - 1 else w_out
            px(im, x, y, c)

    # Splayed root notches & sunlit root ridges
    px(im, 5, 13, shd_gnd)
    px(im, 10, 13, shd_gnd)
    px(im, 2, 11, w_hi)
    px(im, 3, 11, w_lit)
    px(im, 1, 12, w_mid)
    px(im, 7, 11, w_lit)
    px(im, 7, 12, w_mid)
    px(im, 11, 11, R["moss"][2])
    px(im, 12, 12, R["moss"][1])

    # Prominent 3/4 oval freshly chopped top face (x=3..12, y=2..6)
    hspan(im, 2, 4, 11, w_fur)
    hspan(im, 6, 4, 11, w_mid)
    for y in (3, 4, 5):
        px(im, 3, y, w_fur if y == 3 else w_mid)
        px(im, 12, y, w_shd if y < 5 else w_out)
        for x in range(4, 12):
            px(im, x, y, cut_pale)

    # Sunlit sapwood crescent + full concentric growth ring + heartwood core
    px(im, 4, 3, cut_hi)
    px(im, 5, 3, cut_hi)
    px(im, 4, 4, cut_hi)
    for rx, ry in [(6, 3), (7, 3), (8, 3), (9, 3), (10, 4), (9, 5), (8, 5), (7, 5), (6, 5), (5, 4)]:
        px(im, rx, ry, cut_ring)
    px(im, 7, 4, cut_core)
    px(im, 8, 4, cut_core)
    # Axe notch on right rim
    px(im, 11, 4, cut_ring)
    px(im, 12, 4, cut_pale)

    # Grounded 2px fresh wood chips (with contact shadow so they don't look like stray pixels)
    px(im, 2, 13, cut_hi)
    px(im, 3, 13, cut_ring)
    px(im, 12, 13, cut_pale)
    px(im, 13, 13, cut_hi)

    return im


# ==============================================================================
# 4. felled-logs.png (32x16, 2x1 tiles) — Multi-state logging state 3
# ==============================================================================
def paint_horiz_log(
    im: Image.Image,
    x_face: int,
    y_top: int,
    length: int,
    diam: int,
) -> None:
    w_out = R["wood"][0]
    w_shd = R["wood"][1]
    w_fur = R["wood"][2]
    w_mid = R["wood"][3]
    w_lit = R["wood"][4]
    w_hi = R["wood"][5]
    c_hi = R["cedar"][4]

    cut_hi = R["cream"][5]
    cut_pale = R["cream"][4]
    cut_ring = R["cedar"][5]
    cut_core = R["cedar"][3]

    for dx in range(2, length + 1):
        shift = -1 if dx > (length * 0.55) else 0
        x = x_face + dx
        for dy in range(diam):
            y = y_top + dy + shift
            if dy == 0:
                col = w_fur if dx % 4 != 0 else w_mid
            elif dy == 1:
                col = c_hi if (dx % 5 in (1, 2)) else w_hi
            elif dy == 2:
                col = w_lit if (dx + y) % 3 != 0 else w_mid
            elif dy == diam - 2:
                col = w_shd if (dx % 3 != 0) else w_fur
            elif dy == diam - 1:
                col = w_out
            else:
                col = w_mid if (dx % 4 != 0) else w_fur
            px(im, x, y, col)

    shift_end = -1 if length > (length * 0.55) else 0
    for dy in range(1, diam - 1):
        px(im, x_face + length + 1, y_top + dy + shift_end, w_out if dy >= diam - 2 else w_shd)

    yc = y_top + (diam - 1) / 2.0
    xc = x_face + 1.5
    for dy in range(diam):
        y = y_top + dy
        for fx in range(4):
            x = x_face + fx
            ndx = (x - xc) / 2.1
            ndy = (y - yc) / (diam * 0.53)
            d = math.hypot(ndx, ndy)
            if d > 1.08:
                continue
            if d > 0.82:
                px(im, x, y, w_fur if ndy < 0 else w_out)
            elif d < 0.28:
                px(im, x, y, cut_core)
            elif 0.48 <= d <= 0.68:
                px(im, x, y, cut_ring)
            else:
                px(im, x, y, cut_hi if (ndx <= 0 and ndy <= 0) else cut_pale)


def gen_felled_logs() -> Image.Image:
    im = new_canvas(32, 16)
    shd = R["foliage"][0]
    shd_rim = R["moss"][0]

    hspan(im, 13, 3, 29, shd)
    hspan(im, 14, 4, 28, shd)
    px(im, 2, 13, shd_rim)
    px(im, 30, 13, shd_rim)
    px(im, 3, 14, shd_rim)
    px(im, 29, 14, shd_rim)

    paint_horiz_log(im, x_face=8, y_top=7, length=20, diam=6)
    hspan(im, 8, 8, 27, R["wood"][0])

    paint_horiz_log(im, x_face=3, y_top=8, length=21, diam=6)
    paint_horiz_log(im, x_face=5, y_top=3, length=21, diam=6)

    rope_hi = R["straw"][5]
    rope_mid = R["straw"][3]
    rope_shd = R["straw"][1]
    for bx in (13, 21):
        shift = -1 if bx > 17 else 0
        px(im, bx, 2 + shift, rope_mid)
        px(im, bx, 3 + shift, rope_hi)
        px(im, bx, 4 + shift, rope_hi)
        px(im, bx, 5 + shift, rope_mid)
        px(im, bx, 6 + shift, rope_shd)
        px(im, bx - 1, 8 + shift, rope_hi)
        px(im, bx - 1, 9 + shift, rope_mid)
        px(im, bx - 1, 10 + shift, rope_mid)
        px(im, bx - 1, 11 + shift, rope_shd)
        px(im, bx - 1, 12 + shift, R["wood"][0])

    px(im, 16, 4, R["moss"][3])
    px(im, 17, 4, R["moss"][2])
    # Grounded wood chips tucked cleanly onto the contact shadow
    px(im, 3, 13, R["cream"][5])
    px(im, 4, 13, R["cedar"][5])
    px(im, 26, 13, R["cream"][4])
    px(im, 27, 13, R["cedar"][5])

    return im


# ==============================================================================
# 5. ruined-temple-arch.png (48x48, 3x3 tiles)
# ==============================================================================
def gen_ruined_temple_arch() -> Image.Image:
    im = new_canvas(48, 48)

    s_out = R["stone"][0]
    s_shd = R["stone"][1]
    s_drk = R["stone"][2]
    s_mid = R["stone"][3]
    s_warm = R["flagstone"][4]
    s_lit = R["stone"][5]
    s_top = R["stone"][6]
    s_crest = R["cream"][5]

    m_deep = R["moss"][0]
    m_drk = R["moss"][1]
    m_mid = R["moss"][2]
    m_lit = R["moss"][3]
    m_hi = R["moss"][4]
    v_drk = R["foliage"][2]
    v_mid = R["foliage"][4]
    v_hi = R["foliage"][5]

    # Ground shadows under left plinth, right plinth & fallen blocks (open grass threshold in middle!)
    for y in range(41, 46):
        if y <= 44:
            hspan(im, y, 3, 17, m_deep if y == 44 else s_out)
            hspan(im, y, 31, 45, m_deep if y == 44 else s_out)
    hspan(im, 44, 24, 32, s_out)
    hspan(im, 45, 25, 31, m_deep)
    hspan(im, 45, 38, 46, m_deep)

    def stone_block(x0: int, y0: int, w: int, top_h: int, front_h: int, broken_right: bool = False) -> None:
        x1 = x0 + w - 1
        y_mid = y0 + top_h
        y1 = y_mid + front_h - 1
        for y in range(y0, y_mid):
            for x in range(x0, x1 + 1):
                if broken_right and x > x1 - (y - y0 + 1):
                    continue
                if y == y0:
                    c = s_drk if x > x0 + w * 0.7 else s_mid
                elif x == x0:
                    c = s_crest if y == y0 + 1 else s_top
                elif x == x1:
                    c = s_drk
                else:
                    c = s_top if x < x0 + w * 0.65 else s_lit
                px(im, x, y, c)
        for x in range(x0, x1 + 1):
            if broken_right and x > x1 - 1:
                continue
            px(im, x, y_mid, s_crest if x < x0 + w * 0.4 else (s_top if x < x1 else s_shd))
        for y in range(y_mid + 1, y1 + 1):
            for x in range(x0, x1 + 1):
                if y == y1:
                    c = s_out
                elif x == x0:
                    c = s_drk
                elif x == x1:
                    c = s_out
                else:
                    u = (x - x0) / max(1, w - 1)
                    if u < 0.35:
                        c = s_lit
                    elif u < 0.72:
                        c = s_warm if (x + y) % 4 == 0 else s_mid
                    else:
                        c = s_drk
                px(im, x, y, c)

    # Stepped plinth bases
    stone_block(3, 38, 14, top_h=2, front_h=4)
    stone_block(4, 35, 12, top_h=2, front_h=3)
    stone_block(31, 38, 14, top_h=2, front_h=4)
    stone_block(32, 35, 12, top_h=2, front_h=3)

    # Two fluted weathered limestone columns (both standing on plinths, supporting capitals!)
    def paint_fluted_shaft(x0: int, y_top: int, y_bot: int, chipped_right: bool = False) -> None:
        flute_profile = [s_drk, s_top, s_lit, s_shd, s_lit, s_warm, s_shd, s_mid, s_drk, s_out]
        for y in range(y_top, y_bot + 1):
            for dx in range(10):
                if chipped_right and y in (23, 24) and dx >= 8:
                    # Weathered battle-chipped notch on outer edge of right column
                    if dx == 8:
                        px(im, x0 + dx, y, s_shd)
                    continue
                c = flute_profile[dx]
                if y in (22, 29) and 0 < dx < 9:
                    c = s_shd if dx in (3, 6, 8) else s_drk
                elif (x0 + dx * 3 + y * 5) % 19 == 0 and 1 < dx < 8:
                    c = s_drk
                px(im, x0 + dx, y, c)

    paint_fluted_shaft(5, y_top=18, y_bot=35, chipped_right=False)
    stone_block(4, 14, 12, top_h=2, front_h=3)  # Left Temple capital (y=14..18)

    paint_fluted_shaft(33, y_top=18, y_bot=35, chipped_right=True)
    stone_block(32, 14, 12, top_h=2, front_h=3, broken_right=True)  # Weathered right capital!

    # Monumental Broken Gothic Pointed Temple Arch (y=2..16) springing from BOTH capitals,
    # with a dramatic collapsed gap in the upper-right haunch (x=27..33, y=4..12)!
    for y in range(2, 16):
        for x in range(5, 43):
            if x <= 23:
                r = math.hypot(x - 28.0, (y - 20.0) * 1.06)
            else:
                r = math.hypot(x - 19.0, (y - 20.0) * 1.06)

            if not (11.8 <= r <= 20.2):
                continue

            # Collapse breach in upper-right span (between x=26..33) with jagged stepped stone teeth!
            left_break = 26 + ((y * 3) % 3) - (1 if y > 9 else 0)
            right_break = 33 + (1 if y < 11 else 0) - ((y + 1) % 2)
            if left_break < x < right_break:
                continue

            ang = math.atan2(20.0 - y, x - 23.5)
            joint = any(abs(ang - j) < 0.06 for j in (0.42, 0.78, 1.14, 1.57, 1.98, 2.36, 2.72))

            if r > 19.3:
                col = s_drk if x < 24 else s_shd
            elif r >= 17.2:
                # Broad 3/4 sunlit top extrados stone plane!
                if x == right_break:
                    col = s_crest
                else:
                    col = s_crest if (x < 21 and r < 18.2) else (s_top if x < 27 else s_lit)
            elif r >= 13.5:
                # Monumental carved front Gothic voussoirs
                if x == left_break:
                    col = s_out  # dark broken right-facing fracture face
                elif x == right_break:
                    col = s_top  # sunlit broken left-facing fracture plane on right haunch!
                elif joint:
                    col = s_shd
                else:
                    col = s_lit if x < 19 else (s_warm if x < 26 else s_mid)
            else:
                # Deep recessed 3/4 arch underside soffit
                col = s_out if r < 12.6 else s_shd
            px(im, x, y, col)

    # Ornate Temple of Time Gothic apex crest & lancet relief keystone (x=21..25, y=1..7)
    hspan(im, 1, 22, 24, s_mid)
    hspan(im, 2, 21, 25, s_crest)
    hspan(im, 3, 21, 25, s_top)
    px(im, 25, 2, s_drk)
    px(im, 25, 3, s_out)
    px(im, 23, 5, s_shd)
    px(im, 22, 6, s_shd)
    px(im, 23, 6, s_out)
    px(im, 24, 6, s_shd)

    # Fallen carved voussoir stone blocks resting at the base directly under the collapsed right span!
    stone_block(25, 39, 7, top_h=2, front_h=4, broken_right=True)
    stone_block(39, 40, 6, top_h=2, front_h=3)
    px(im, 22, 42, s_top)
    px(im, 23, 42, s_lit)
    px(im, 22, 43, s_mid)
    px(im, 23, 43, s_out)

    # Lush highland moss carpets & draping ivy vines
    moss_pads = [
        (11, 7, 4), (14, 5, 5), (18, 3, 3),
        (5, 13, 5), (34, 10, 4), (38, 13, 4),
        (4, 37, 4), (32, 37, 3), (26, 39, 3), (40, 40, 3),
    ]
    for mx, my, mw in moss_pads:
        for dx in range(mw):
            px(im, mx + dx, my, m_hi if dx < mw // 2 else m_lit)
            px(im, mx + dx, my + 1, m_mid if dx < mw - 1 else m_drk)

    vines = [
        [(11, 8), (10, 9), (10, 10), (9, 12), (9, 14), (8, 16), (8, 18), (8, 20), (9, 22), (8, 24), (8, 26)],
        [(17, 11), (17, 12), (17, 13), (18, 14), (17, 15), (17, 16), (17, 17)],
        [(25, 9), (25, 10), (26, 11), (25, 12), (25, 13)],
        [(35, 13), (35, 15), (36, 17), (36, 19), (35, 21)],
    ]
    for strand in vines:
        for i, (vx, vy) in enumerate(strand):
            c = v_hi if i % 3 == 0 else (v_mid if i % 2 == 0 else v_drk)
            px(im, vx, vy, c)
            if i % 2 == 1 and i < len(strand) - 1:
                px(im, vx + 1, vy, m_drk if i % 4 == 1 else v_drk)

    return im


# ==============================================================================
# 6. bomb-cracked-boulder.png (32x32, 2x2 tiles)
# ==============================================================================
def gen_bomb_cracked_boulder() -> Image.Image:
    im = new_canvas(32, 32)

    r_out = R["asphalt"][0]     # #1c1a2c
    r_fiss = R["darkwood"][0]   # #140c14 deep fracture void
    r_shd = R["flagstone"][0]   # #2a2a30
    r_drk = R["flagstone"][1]   # #44443e
    r_mid1 = R["flagstone"][2]  # #605f52
    r_mid2 = R["flagstone"][3]  # #7e7c68
    r_lit1 = R["flagstone"][4]  # #9c9a82
    r_lit2 = R["flagstone"][5]  # #bab8a0
    r_hi = R["stone"][6]        # #dcd4c4
    r_dust = R["earth"][1]      # #7e5c44 warm dusty seam ochre
    r_rust = R["soil"][2]       # #604034 deep warm dusty crevice

    # 1) Grounded contact shadow
    for y in range(25, 31):
        for x in range(3, 30):
            dx = (x - 16.5) / 13.0
            dy = (y - 27.3) / 3.1
            if dx * dx + dy * dy <= 1.0:
                px(im, x, y, R["foliage"][0] if dy > 0.35 else r_out)

    # 2) Organic multi-lobed craggy highland boulder silhouette (union of 4 overlapping rock masses)
    rock_masses = [
        (14.5, 16.0, 12.2, 11.2),  # main boulder core
        (10.5, 19.5, 8.8, 8.2),    # broad settled lower-left shoulder
        (21.5, 19.0, 7.8, 8.2),    # settled lower-right shoulder
        (18.5, 10.5, 8.0, 6.8),    # asymmetric upper-right rock crown
    ]
    inside = [[False] * 32 for _ in range(32)]
    for y in range(2, 30):
        for x in range(2, 30):
            crag = 0.06 * math.sin(x * 0.75 + y * 0.4) + 0.04 * math.cos(y * 0.9 - x * 0.5)
            d_min = min(math.hypot((x - cx) / rx, (y - cy) / ry) for cx, cy, rx, ry in rock_masses)
            if d_min + crag <= 1.0 and y <= 28:
                inside[y][x] = True

    facets = [
        (11.0, 8.5, 5),
        (19.5, 8.5, 4),
        (7.0, 16.5, 4),
        (15.0, 15.5, 3),
        (23.0, 15.5, 2),
        (9.5, 23.5, 2),
        (17.5, 23.5, 1),
        (24.5, 22.5, 0),
    ]
    facet_tones = [r_shd, r_drk, r_mid1, r_mid2, r_lit1, r_lit2]

    for y in range(2, 30):
        for x in range(2, 30):
            if not inside[y][x]:
                continue
            is_edge = not (inside[y - 1][x] and inside[y + 1][x] and inside[y][x - 1] and inside[y][x + 1])
            if is_edge:
                if x + y < 23:
                    px(im, x, y, r_mid1)
                elif x + y < 34:
                    px(im, x, y, r_drk)
                else:
                    px(im, x, y, r_out)
                continue

            dists = sorted((((x - fx) ** 2 + (y - fy) ** 2, fl) for fx, fy, fl in facets), key=lambda t: t[0])
            d0, l0 = dists[0]
            d1, l1 = dists[1]
            col = facet_tones[l0]
            if abs(math.sqrt(d0) - math.sqrt(d1)) < 0.80 and min(l0, l1) >= 3 and y < 17:
                col = r_hi if (l0 + l1 >= 9 and x < 17) else r_lit2
            px(im, x, y, col)

    # 3) Deep jagged structural fracture seams with recessed dusty bevels (NO bright dotted line in dark shade!)
    seam_branches = [
        [(10, 5), (11, 6), (11, 7), (12, 8), (12, 9), (13, 10), (13, 11), (14, 12), (14, 13), (15, 14), (15, 15)],
        [(22, 6), (21, 7), (21, 8), (20, 9), (19, 10), (19, 11), (18, 12), (17, 13), (16, 14), (15, 15)],
        [(15, 15), (15, 16), (16, 17), (16, 18), (15, 19), (15, 20), (16, 21), (16, 22), (17, 23), (17, 24), (17, 25), (18, 26)],
        [(4, 18), (5, 18), (6, 17), (7, 17), (8, 16), (9, 16), (10, 16), (11, 15), (12, 15), (13, 15), (14, 15)],
        [(16, 18), (17, 18), (18, 19), (19, 19), (20, 20), (21, 20), (22, 21), (23, 21), (24, 22), (25, 22), (26, 23)],
    ]

    # Recessed bevel shadow & warm rusty-ochre dust lining the crack walls
    for branch in seam_branches:
        for sx, sy in branch:
            for ox, oy in [(-1, 0), (0, -1), (1, 0), (0, 1)]:
                nx, ny = sx + ox, sy + oy
                if 0 <= nx < 32 and 0 <= ny < 32 and inside[ny][nx]:
                    if ox <= 0 and oy <= 0:
                        px(im, nx, ny, r_rust if (sx + sy) % 2 == 0 else r_drk)
                    else:
                        # Lower-right lip catches sunlight ONLY on upper-left/mid facets, staying subtle mid-rock in deep shadow!
                        px(im, nx, ny, r_lit2 if (nx + ny < 29) else (r_mid2 if nx + ny < 39 else r_dust))

    # Carve deep dark fissure void + 2px central blast nexus
    for branch in seam_branches:
        for sx, sy in branch:
            if inside[sy][sx]:
                px(im, sx, sy, r_fiss)
    for wx, wy in [(14, 14), (15, 14), (16, 15), (14, 16), (15, 17), (16, 16), (12, 10), (19, 11), (16, 20)]:
        if inside[wy][wx]:
            px(im, wx, wy, r_fiss)

    # Subtle moss patches clinging to upper-right & lower-left ledges
    for mx, my, mc in [
        (21, 8, R["moss"][3]), (22, 8, R["moss"][2]), (23, 9, R["moss"][1]),
        (6, 23, R["moss"][3]), (7, 24, R["moss"][2]), (8, 24, R["moss"][1]),
    ]:
        if inside[my][mx]:
            px(im, mx, my, mc)

    # Wedged toe pebbles at base
    for px0, py0 in [(3, 26), (26, 26)]:
        px(im, px0, py0, r_lit1)
        px(im, px0 + 1, py0, r_mid2)
        px(im, px0, py0 + 1, r_drk)
        px(im, px0 + 1, py0 + 1, r_out)

    return im


# ==============================================================================
# 7. boulder-rubble.png (32x16, 2x1 tiles) — Multi-state blast aftermath
# ==============================================================================
def gen_boulder_rubble() -> Image.Image:
    im = new_canvas(32, 16)

    r_out = R["asphalt"][0]
    r_scorch = R["asphalt"][1]
    r_dust1 = R["soil"][1]
    r_dust2 = R["soil"][2]
    r_dust3 = R["earth"][2]

    r_shd = R["flagstone"][0]
    r_drk = R["flagstone"][1]
    r_mid1 = R["flagstone"][2]
    r_mid2 = R["flagstone"][3]
    r_lit1 = R["flagstone"][4]
    r_lit2 = R["flagstone"][5]
    r_hi = R["stone"][6]

    # 1) Scorched blast crater & dusty earth scatter
    for y in range(5, 15):
        for x in range(4, 28):
            dx = (x - 15.5) / 10.8
            dy = (y - 9.8) / 4.2
            d = math.hypot(dx, dy) + 0.12 * math.sin(x * 1.3 + y * 2.1)
            if d <= 0.46:
                px(im, x, y, r_out if (x + y) % 2 == 0 else r_scorch)
            elif d <= 0.78:
                px(im, x, y, r_scorch if (x + y) % 2 == 0 else r_dust1)
            elif d <= 1.02 and (x + y) % 2 == 0:
                px(im, x, y, r_dust2)

    # 2) Hand-sculpted varied angular rock chunks (slabs, triangular wedges, split shards — NO uniform domes!)
    # Chunk A (left large tilted angular wedge slab: x=3..10, y=4..11)
    chunk_a = [
        (4, "  233   "),
        (5, " 25542  "),
        (6, "254310  "),
        (7, "3432110 "),
        (8, "2321010 "),
        (9, "1210000 "),
        (10, " 00000  "),
    ]
    # Chunk B (right split craggy shard: x=19..27, y=3..11)
    chunk_b = [
        (3, "    342  "),
        (4, "  245420 "),
        (5, " 24303210"),
        (6, " 33202100"),
        (7, " 2211100 "),
        (8, "  10000  "),
    ]
    # Chunk C (rear-center low broken plate: x=12..17, y=2..6)
    chunk_c = [
        (2, " 3432 "),
        (3, "243210"),
        (4, "121100"),
        (5, " 0000 "),
    ]
    # Chunk D (front-left sharp triangular rock tooth: x=9..14, y=9..14)
    chunk_d = [
        (9,  "  43  "),
        (10, " 3531 "),
        (11, "232100"),
        (12, "12100 "),
        (13, " 000  "),
    ]
    # Chunk E (front-right flat split chip: x=16..22, y=9..13)
    chunk_e = [
        (9,  " 2443  "),
        (10, "243210 "),
        (11, "121100 "),
        (12, " 0000  "),
    ]

    cmap = {
        "0": r_out,
        "1": r_drk,
        "2": r_mid1,
        "3": r_mid2,
        "4": r_lit1,
        "5": r_lit2,
        "6": r_hi,
    }
    for x_off, rows in [(3, chunk_a), (19, chunk_b), (12, chunk_c), (9, chunk_d), (16, chunk_e)]:
        for y, pat in rows:
            for dx, ch in enumerate(pat):
                if ch in cmap:
                    px(im, x_off + dx, y, cmap[ch])

    # Crisp fracture bevel accent & moss fleck on outer chunks
    px(im, 5, 5, r_hi)
    px(im, 23, 4, r_hi)
    px(im, 25, 6, R["moss"][2])

    # Scattered blast gravel & scorched dust pebbles
    pebbles = [
        (1, 9, True), (2, 12, False), (7, 13, False),
        (15, 7, False), (14, 13, True),
        (26, 10, True), (28, 8, False), (29, 12, False),
    ]
    for px0, py0, big in pebbles:
        if big:
            px(im, px0, py0, r_lit1)
            px(im, px0 + 1, py0, r_mid1)
            px(im, px0, py0 + 1, r_shd)
            px(im, px0 + 1, py0 + 1, r_out)
        else:
            px(im, px0, py0, r_mid2 if (px0 + py0) % 2 == 0 else r_dust3)
            px(im, px0 + 1, py0, r_out)

    return im


# ==============================================================================
# 4x Zoomed Meadow-Green QA Sheet (`_qa_b5_4x.png`)
# ==============================================================================
def build_qa_sheet(sprites: dict[str, Image.Image], out_path: Path) -> None:
    """Renders a clean 4x zoomed meadow-green diorama + multi-state QA inspection sheet."""
    sw, sh = 256, 148
    scene = Image.new("RGBA", (sw, sh), R["lawn"][3])

    c_g0 = R["lawn"][2]
    c_g1 = R["lawn"][3]
    c_g2 = R["lawn"][4]
    c_gm = R["moss"][3]
    for y in range(0, sh, 2):
        for x in range(0, sw, 3):
            h = _hash2d(x // 3, y // 2, 77)
            if h < 0.22:
                c = c_g0
            elif h < 0.72:
                c = c_g1
            elif h < 0.88:
                c = c_g2
            else:
                c = c_gm
            for dy in range(2):
                for dx in range(3):
                    if x + dx < sw and y + dy < sh:
                        scene.putpixel((x + dx, y + dy), c)

    def paste_sprite(sp: Image.Image, x: int, y: int) -> None:
        scene.alpha_composite(sp, (x, y))

    # Row 1: Highland Oak + 24x32 RPG Hero + Ruined Temple Arch + Boulder -> Rubble Chain
    paste_sprite(sprites["hyrule-oak-tree.png"], 12, 6)
    if CHARSET_PATH.exists():
        charset = Image.open(CHARSET_PATH).convert("RGBA")
        hero = charset.crop((24, 64, 48, 96))
        paste_sprite(hero, 68, 34)
    paste_sprite(sprites["ruined-temple-arch.png"], 98, 18)

    paste_sprite(sprites["bomb-cracked-boulder.png"], 164, 28)
    paste_sprite(sprites["boulder-rubble.png"], 214, 42)

    # Row 2: Multi-State Logging Chain (Apple Tree -> Stump -> Felled Logs) + Extra Destructible Pair
    paste_sprite(sprites["hyrule-apple-tree.png"], 14, 74)
    paste_sprite(sprites["tree-stump.png"], 92, 118)
    paste_sprite(sprites["felled-logs.png"], 132, 118)

    paste_sprite(sprites["bomb-cracked-boulder.png"], 184, 98)
    paste_sprite(sprites["boulder-rubble.png"], 220, 114)

    arrow_c = R["cream"][6]
    arrow_sh = R["ink"][0]

    def draw_arrow_1x(x0: int, y0: int, length: int = 12) -> None:
        hspan(scene, y0 + 1, x0, x0 + length, arrow_sh)
        hspan(scene, y0, x0, x0 + length, arrow_c)
        for d in range(1, 4):
            px(scene, x0 + length - d, y0 - d, arrow_c)
            px(scene, x0 + length - d, y0 + d, arrow_c)
            px(scene, x0 + length - d, y0 + d + 1, arrow_sh)

    draw_arrow_1x(199, 47, length=11)
    draw_arrow_1x(70, 125, length=16)
    draw_arrow_1x(113, 125, length=14)

    zoomed = scene.resize((sw * 4, sh * 4), Image.Resampling.NEAREST)

    draw = ImageDraw.Draw(zoomed)
    labels = [
        (36, 280, "1. hyrule-oak-tree (48x64)"),
        (252, 268, "24x32 Hero"),
        (388, 268, "5. ruined-temple-arch (48x48)"),
        (652, 246, "6. bomb-cracked-boulder (32x32)  -->  7. boulder-rubble (32x16)"),
        (56, 566, "2. hyrule-apple-tree (48x64)   -->   3. tree-stump (16x16)   -->   4. felled-logs (32x16)"),
    ]
    for lx, ly, text in labels:
        draw.text((lx + 2, ly + 2), text, fill=(26, 18, 38, 255))
        draw.text((lx, ly), text, fill=(250, 243, 220, 255))

    zoomed.save(out_path)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgb = load_palette(PALETTE_PATH)

    builders = [
        ("hyrule-oak-tree.png", gen_hyrule_oak_tree),
        ("hyrule-apple-tree.png", gen_hyrule_apple_tree),
        ("tree-stump.png", gen_tree_stump),
        ("felled-logs.png", gen_felled_logs),
        ("ruined-temple-arch.png", gen_ruined_temple_arch),
        ("bomb-cracked-boulder.png", gen_bomb_cracked_boulder),
        ("boulder-rubble.png", gen_boulder_rubble),
    ]

    sprites: dict[str, Image.Image] = {}
    all_ok = True
    print(f"{'Sprite':<28} {'Size':<8} {'Opaque':>7} {'Cols':>5} {'pv':>3} {'av':>3} {'blk':>4} {'dL_span':>8} {'adj_dL':>7}  Status")
    print("-" * 92)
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

    qa_path = OUT_DIR / "_qa_b5_4x.png"
    build_qa_sheet(sprites, qa_path)
    print("-" * 92)
    print(f"QA Sheet written to: {qa_path}")
    if not all_ok:
        sys.exit(1)


if __name__ == "__main__":
    main()
