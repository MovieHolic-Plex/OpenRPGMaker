#!/usr/bin/env python3
"""Wild-Frontier Wave 1 — Round 1 Batch 1: Hyrule Forest & Biome Trees Diversity (6 Hero Trees).

Generates 6 distinct 16px-grid 3/4 top-down hero tree sprites locked 100% to `fable-city.json`
(pv=0, av=0, #000000=0px, binary alpha 0|255) into `tiledata/wild-frontier/props/nature/`
and renders a 4x Visual QA sheet `r1_b1_trees_4x.png` alongside `hyrule-oak-tree.png` and
a 24x32 RPG character from `FantasyPeople1.png`.
"""
from __future__ import annotations

from collections import deque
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
REF_OAK_PATH = WORKSPACE / "tiledata/wild-frontier/props/nature/hyrule-oak-tree.png"
OUT_DIR = WORKSPACE / "tiledata/wild-frontier/props/nature"
QA_SHEET_PATH = Path(
    "/home/main/.t3/userdata/providers/antigravity/"
    "1215d1df389046c18c14329ef8e6783cda7be00ee4378020db0a7caae29fa63b/"
    "antigravity-acp/brain/2a245a3e-da0d-44c2-91fa-33cfc9f91534/"
    "scratch/wild_frontier_vqa/r1_b1_trees_4x.png"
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


def _hash2d(x: int, y: int, seed: int = 0) -> float:
    n = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFF) / 65536.0


def _leaf_wave(angle: float, seed: int, spiky: float = 1.0) -> float:
    w = (
        0.10 * math.sin(angle * 5.0 + seed * 1.1)
        + 0.07 * math.cos(angle * 9.0 - seed * 0.7)
        + 0.048 * math.sin(angle * 14.0 + seed * 2.3)
    )
    if spiky > 1.0:
        w += 0.036 * (spiky - 1.0) * math.cos(angle * 19.0 + seed * 1.7)
    return w


def prune_detached_canopy_specks(im: Image.Image, max_canopy_y: int) -> None:
    """Removes any accidental 1~4px floating canopy specks above ground level (keeps intentional ground details)."""
    w, h = im.size
    seen = [[False] * w for _ in range(h)]
    for y in range(min(h, max_canopy_y)):
        for x in range(w):
            if seen[y][x] or im.getpixel((x, y))[3] == 0:
                continue
            comp: list[tuple[int, int]] = []
            q: deque[tuple[int, int]] = deque([(x, y)])
            seen[y][x] = True
            touches_lower = False
            while q:
                cx, cy = q.popleft()
                comp.append((cx, cy))
                if cy >= max_canopy_y:
                    touches_lower = True
                for dy in (-1, 0, 1):
                    for dx in (-1, 0, 1):
                        if dx == 0 and dy == 0:
                            continue
                        nx, ny = cx + dx, cy + dy
                        if 0 <= nx < w and 0 <= ny < h and not seen[ny][nx] and im.getpixel((nx, ny))[3] > 0:
                            seen[ny][nx] = True
                            q.append((nx, ny))
            if not touches_lower and len(comp) <= 10:
                for cx, cy in comp:
                    im.putpixel((cx, cy), CLEAR)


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
            d = math.hypot(dx, dy) - _leaf_wave(ang, seed) * 0.78
            if d <= 0.64:
                if 0.36 < d < 0.58 and _hash2d(x // 2, y // 2, seed + 19) > 0.82:
                    px(im, x, y, c_mid)
                else:
                    px(im, x, y, c_core if d < 0.38 else c_mid)
            elif d <= 0.88:
                px(im, x, y, c_mid if (x + y) % 2 == 0 else c_rim)
            elif d <= 1.04:
                if (x + y) % 2 == 0 and _hash2d(x, y, seed + 3) > 0.28:
                    px(im, x, y, c_rim)


def paint_limb_segment(
    im: Image.Image,
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    r0: float,
    r1: float,
    bark: list[tuple[int, int, int, int]],
    curve_y: float = 0.0,
) -> None:
    """Paints a curved 3/4 cylindrical branch/root with NW lighting (bark = [out, shd, fur, mid, lit, hi, crest])."""
    w_out, w_shd, w_fur, w_mid, w_lit, w_hi, c_hi = bark
    steps = int(max(abs(x1 - x0), abs(y1 - y0), 1) * 3.0)
    for s in range(steps + 1):
        t = s / max(1, steps)
        cx = x0 + (x1 - x0) * t
        cy = y0 + (y1 - y0) * t + curve_y * math.sin(t * math.pi)
        rad = max(0.70, r0 + (r1 - r0) * t)
        ix0, ix1 = int(math.floor(cx - rad - 0.5)), int(math.ceil(cx + rad + 0.5))
        iy0, iy1 = int(math.floor(cy - rad - 0.5)), int(math.ceil(cy + rad + 0.5))
        for y in range(iy0, iy1 + 1):
            for x in range(ix0, ix1 + 1):
                dx = (x - cx) / rad
                dy = (y - cy) / rad
                d = math.hypot(dx, dy)
                if d > 1.04:
                    continue
                sun = -0.62 * dx - 0.78 * dy
                if d > 0.80:
                    col = w_fur if sun > 0.15 else w_out
                elif sun > 0.45:
                    col = c_hi if t < 0.72 else w_hi
                elif sun > 0.12:
                    col = w_lit
                elif sun > -0.22:
                    col = w_mid
                elif sun > -0.52:
                    col = w_fur
                else:
                    col = w_shd
                px(im, x, y, col)


def paint_gnarled_trunk(
    im: Image.Image,
    base_x: float,
    top_y: int,
    base_y: int,
    waist_w: float,
    lean: float = 0.0,
    flare_scale: float = 4.4,
    roots: list[tuple[float, float, float, float, float]] | None = None,
    limbs: list[tuple[float, float, float, float, float, float, float]] | None = None,
    bark: list[tuple[int, int, int, int]] | None = None,
    moss_level: float = 0.25,
    knot: tuple[int, int, int] | None = None,
) -> None:
    """Sculpts a sturdy 3/4 gnarled trunk with solid buttress root collar, splayed roots & boughs."""
    if bark is None:
        bark = [
            R["wood"][0],   # out  #1e1420
            R["wood"][1],   # shd  #33202a
            R["wood"][2],   # fur  #4a2e2c
            R["wood"][3],   # mid  #633f2e
            R["wood"][4],   # lit  #7e5536
            R["wood"][5],   # hi   #9b6f44
            R["cedar"][4],  # crest #b88e5c
        ]
    w_out, w_shd, w_fur, w_mid, w_lit, w_hi, c_hi = bark
    moss_d = R["moss"][1]
    moss_m = R["moss"][2]
    moss_l = R["moss"][3]

    if limbs:
        for lx0, ly0, lx1, ly1, lr0, lr1, lcurve in limbs:
            paint_limb_segment(im, lx0, ly0, lx1, ly1, lr0, lr1, bark, curve_y=lcurve)

    span_h = max(1, base_y - top_y)
    for y in range(top_y, base_y + 1):
        v = (y - top_y) / span_h
        cx = base_x + lean * (1.0 - v) + 0.45 * math.sin(v * 3.5)
        flare = (
            1.2 * ((1.0 - v) ** 2.3 if v < 0.28 else 0.0)
            + flare_scale * (max(0.0, v - 0.48) / 0.52) ** 1.65
        )
        hw = waist_w * 0.5 + flare
        x0 = int(math.floor(cx - hw))
        x1 = int(math.ceil(cx + hw))
        width = max(1, x1 - x0)
        for x in range(x0, x1 + 1):
            u = (x - x0) / width
            # Solid buttress base — shade root-arch recesses with deep bark shadow instead of punching holes
            if y == base_y and (0.28 < u < 0.40 or 0.60 < u < 0.72):
                px(im, x, y, w_out)
                continue

            if x == x0:
                col = w_fur if v > 0.20 else w_shd
            elif x == x1:
                col = w_out
            elif y < top_y + 2:
                col = w_out if u > 0.50 else w_shd
            else:
                ridge = math.sin((x - cx) * 1.55 + y * 0.34) + 0.35 * math.cos(x * 0.9 - y * 0.5)
                if u < 0.25:
                    col = c_hi if (ridge > 0.38 and 0.24 < v < 0.88) else w_hi
                elif u < 0.48:
                    col = w_lit if ridge > -0.18 else w_mid
                elif u < 0.73:
                    col = w_mid if ridge > 0.20 else w_fur
                else:
                    col = w_shd if ridge > -0.35 else w_out

                if moss_level > 0.0:
                    mh = _hash2d(x, y, 91)
                    if v > (1.0 - moss_level * 1.35) and 0.36 <= u <= 0.88 and mh < moss_level:
                        col = moss_l if u < 0.52 else (moss_m if u < 0.72 else moss_d)
            px(im, x, y, col)

    if roots:
        for rx0, ry0, rx1, ry1, r_rad in roots:
            paint_limb_segment(
                im, rx0, ry0, rx1, ry1, r_rad, max(0.75, r_rad * 0.38), bark, curve_y=0.35
            )
            if moss_level >= 0.45:
                mx = int(round((rx0 + rx1) * 0.46))
                my = int(round((ry0 + ry1) * 0.46))
                px(im, mx, my - 1, moss_m)
                px(im, mx - 1, my - 1, moss_l)

    if knot is not None:
        kx, ky, ksize = knot
        for dy in range(-ksize, ksize + 1):
            for dx in range(-ksize, ksize + 1):
                d = math.hypot(dx, dy * 0.85)
                if d <= ksize * 0.58:
                    px(im, kx + dx, ky + dy, R["darkwood"][0])
                elif d <= ksize * 1.05:
                    rim_c = w_hi if (dx >= 0 and dy >= 0) else (w_fur if dx < 0 else w_shd)
                    px(im, kx + dx, ky + dy, rim_c)


def paint_canopy_lobes(
    im: Image.Image,
    lobes: list[tuple[float, float, float, float, float, int]],
    tufts: list[tuple[int, int, int, str]],
    tone_table: list[tuple[int, int, int, int]],
    rim_outer_shd: tuple[int, int, int, int],
    spiky: float = 1.0,
    occlusion_start: int = 2,
) -> None:
    """Sculpts multi-lobed 3/4 BoTW foliage clusters with NW sun, occlusion valleys & leaf tufts."""
    c_deep, c_shd1, c_shd2, c_mid1, c_mid2, c_mid3, c_lit1, c_lit2, c_crest = tone_table

    for idx, (cx, cy, rx, ry, sun_bias, seed) in enumerate(lobes):
        if idx >= occlusion_start:
            for y in range(int(cy - ry - 1), int(cy + ry + 5)):
                for x in range(int(cx - rx - 2), int(cx + rx + 4)):
                    if not (0 <= x < im.width and 0 <= y < im.height):
                        continue
                    if im.getpixel((x, y))[3] == 0:
                        continue
                    dx = (x - (cx + 1.2)) / (rx + 0.9)
                    dy = (y - (cy + 2.3)) / (ry + 1.1)
                    ang = math.atan2(dy, dx)
                    d = math.hypot(dx, dy) - _leaf_wave(ang, seed, spiky)
                    if 0.74 <= d <= 1.16 and dy > -0.06:
                        px(im, x, y, c_shd2 if d > 1.04 else (c_shd1 if d > 0.90 else c_deep))

        for y in range(int(cy - ry - 3), int(cy + ry + 3)):
            for x in range(int(cx - rx - 3), int(cx + rx + 3)):
                # Keep 1px organic margin at left/right/top so lobes never flat-clip against canvas walls
                if not (0 <= x < im.width and 0 <= y < im.height):
                    continue
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                ang = math.atan2(dy, dx)
                rad = math.hypot(dx, dy)
                edge = 1.0 + _leaf_wave(ang, seed, spiky)
                if rad > edge:
                    continue

                rim_dist = edge - rad
                sun_dir = -0.62 * dx - 0.78 * dy
                if rim_dist <= 0.14 or x == 0 or x == im.width - 1 or y == 0:
                    is_outer = im.getpixel((x, y))[3] == 0 or x == 0 or x == im.width - 1 or y == 0
                    if sun_dir > 0.18:
                        px(im, x, y, c_mid1 if is_outer else c_mid2)
                    elif sun_dir > -0.22:
                        px(im, x, y, c_shd2 if is_outer else c_shd1)
                    else:
                        px(im, x, y, rim_outer_shd if is_outer else c_shd1)
                    continue

                cell_x = (x + (y // 2)) // 3
                cell_y = y // 2
                tuft_bump = (_hash2d(cell_x, cell_y, seed) - 0.48) * 0.38

                lx = dx + 0.38
                ly = dy + 0.45
                dome = max(0.0, 1.0 - 0.55 * (lx * lx + ly * ly))
                lit = dome * 0.70 + sun_dir * 0.30 + sun_bias + tuft_bump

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
        ([(-1, 0), (0, 0), (-1, 1), (1, 1), (0, 2)], [(1, 2), (0, 3)]),
    ]
    mode_pal = {
        "crest": (c_crest, c_lit2),
        "lit": (c_lit2, c_mid3),
        "vivid": (c_lit1, c_mid2),
        "mid": (c_mid3, c_mid1),
        "shade": (c_mid1, c_shd1),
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


OAK_TONES = [
    R["foliage"][0],  # 0 #0e2024
    R["foliage"][1],  # 1 #163428
    R["foliage"][2],  # 2 #204c2c
    R["foliage"][3],  # 3 #2f6a36
    R["lawn"][2],     # 4 #3d7b39
    R["foliage"][4],  # 5 #4b8c3c
    R["lawn"][4],     # 6 #5c9c3d
    R["foliage"][5],  # 7 #73b83e
    R["foliage"][6],  # 8 #a4d468
]


# ==============================================================================
# 1. oak-tree-sm.png (32x48, 2x3 tiles)
#    Young sunlit highland oak sapling with airy layered emerald-gold leaf tufts & slender trunk
# ==============================================================================
def gen_oak_tree_sm() -> Image.Image:
    im = new_canvas(32, 48)

    paint_dappled_tree_shadow(im, cx=16.5, cy=42.5, rx=10.2, ry=3.3, seed=31)

    sapling_roots = [
        (15.0, 40.2, 10.8, 43.0, 1.25),
        (16.0, 40.8, 14.8, 44.5, 1.1),
        (17.2, 40.2, 21.2, 43.0, 1.25),
    ]
    sapling_limbs = [
        (15.5, 29.5, 9.5, 21.5, 1.6, 0.95, 0.5),
        (16.5, 28.5, 22.5, 22.0, 1.5, 0.95, 0.4),
        (15.8, 27.5, 15.2, 15.0, 1.45, 0.85, -0.3),
    ]
    paint_gnarled_trunk(
        im,
        base_x=16.0,
        top_y=27,
        base_y=42,
        waist_w=3.4,
        lean=-0.5,
        flare_scale=2.2,
        roots=sapling_roots,
        limbs=sapling_limbs,
        moss_level=0.15,
    )

    # Airy asymmetric sapling puffs with clean trunk neck & Y-branch peek-gap
    lobes = [
        (8.6, 21.0, 6.6, 5.3, -0.02, 301),    # lower-left airy bough
        (23.4, 22.2, 6.6, 5.4, -0.18, 302),   # lower-right shaded bough
        (16.8, 23.8, 5.4, 4.1, -0.12, 303),   # lower-front small cluster (cleanly above trunk neck)
        (21.2, 14.5, 6.8, 5.5, 0.03, 304),    # upper-right bough
        (10.8, 13.4, 7.0, 5.8, 0.16, 305),    # upper-left sunlit bough
        (16.0, 7.6, 6.5, 5.1, 0.22, 306),     # perky sunlit sapling crown
    ]
    tufts = [
        (13, 4, 0, "crest"), (16, 5, 1, "crest"), (18, 7, 2, "lit"),
        (7, 10, 0, "crest"), (10, 11, 1, "lit"), (13, 13, 2, "vivid"),
        (19, 12, 0, "lit"), (22, 14, 1, "vivid"),
        (6, 18, 1, "lit"), (9, 20, 0, "vivid"),
        (15, 21, 2, "crevice"), (17, 23, 1, "mid"),
        (22, 20, 0, "mid"), (25, 23, 1, "shade"), (20, 24, 2, "shade"),
    ]
    paint_canopy_lobes(im, lobes, tufts, OAK_TONES, R["moss"][0], spiky=1.05, occlusion_start=2)

    # Tiny sunlit root sprout leaf on left root collar
    px(im, 12, 41, R["foliage"][5])
    px(im, 11, 41, R["foliage"][4])
    px(im, 12, 42, R["foliage"][3])
    prune_detached_canopy_specks(im, max_canopy_y=36)
    return im


# ==============================================================================
# 2. oak-tree-ancient.png (64x80, 4x5 tiles)
#    Grand towering ancient Hyrule oak landmark tree!
# ==============================================================================
def gen_oak_tree_ancient() -> Image.Image:
    im = new_canvas(64, 80)

    paint_dappled_tree_shadow(im, cx=33.0, cy=71.5, rx=25.5, ry=6.5, seed=47)

    ancient_bark = [
        R["darkwood"][1],  # out   #22141c
        R["wood"][1],      # shd   #33202a
        R["wood"][2],      # fur   #4a2e2c
        R["wood"][3],      # mid   #633f2e
        R["wood"][4],      # lit   #7e5536
        R["wood"][5],      # hi    #9b6f44
        R["cedar"][4],     # crest #b88e5c
    ]
    # Roots originate deep inside the solid flared root collar (zero interior grass pinholes!)
    ancient_roots = [
        (27.0, 66.5, 11.5, 71.5, 2.8),
        (28.5, 68.0, 17.8, 75.2, 2.5),
        (30.5, 69.0, 26.2, 76.8, 2.3),
        (34.0, 69.0, 38.2, 76.6, 2.3),
        (35.8, 68.0, 46.2, 74.6, 2.5),
        (37.2, 66.5, 52.5, 70.8, 2.6),
    ]
    ancient_limbs = [
        (28.0, 49.0, 10.5, 40.5, 3.8, 2.0, 1.5),   # grand low-sweeping left elder limb
        (35.5, 49.0, 51.5, 38.5, 3.6, 1.9, 1.2),   # sweeping right limb
        (29.5, 47.0, 20.5, 30.0, 3.3, 1.8, 0.6),   # inner left ascending bough
        (34.0, 47.0, 44.0, 29.0, 3.1, 1.8, 0.6),   # inner right ascending bough
    ]
    paint_gnarled_trunk(
        im,
        base_x=32.0,
        top_y=44,
        base_y=71,
        waist_w=11.8,
        lean=-1.3,
        flare_scale=6.4,
        roots=ancient_roots,
        limbs=ancient_limbs,
        bark=ancient_bark,
        moss_level=0.52,
        knot=(32, 57, 2),
    )

    # Extra lush moss cushions on the ancient root buttresses
    for mx, my in [(25, 66), (26, 67), (29, 69), (35, 68), (36, 69), (20, 71), (41, 71)]:
        px(im, mx, my, R["moss"][3])
        px(im, mx + 1, my, R["moss"][2])
        px(im, mx, my + 1, R["moss"][1])

    # Boldly asymmetrical 3-tier monumental elder crown:
    #   - Left side sweeps lower & wider (reaching x=2..22 at y=34..47)
    #   - Towering NW-shifted sovereign crown dome (peaking around x=24, y=3..16)
    #   - Right side steps down into a distinct secondary sub-crown & shaded lower overhang
    lobes = [
        # Tier 1: Wide asymmetric low sweeping understory boughs
        (11.2, 40.5, 9.6, 7.4, -0.10, 401),   # low-sweeping left elder bough
        (51.8, 37.5, 9.8, 7.6, -0.28, 402),   # higher-tucked right understory bough
        (22.8, 43.2, 10.6, 6.8, -0.20, 403),  # lower-left-center overhang
        (40.5, 42.5, 10.8, 7.0, -0.28, 404),  # lower-right-center deep shadow overhang
        # Tier 2: Broad billowing mid-story bough masses with deep foliage bays
        (10.5, 28.0, 9.2, 8.0, 0.08, 405),    # mid-left sunlit outer bough
        (52.5, 26.5, 9.2, 7.8, -0.15, 406),   # mid-right outer sub-crown
        (21.2, 32.0, 11.4, 8.2, 0.00, 407),   # central-left mid mass
        (42.5, 31.0, 11.2, 8.2, -0.14, 408),  # central-right mid mass
        (31.8, 35.0, 11.6, 7.6, -0.08, 409),  # central heart mass
        # Tier 3: Towering asymmetrical NW sovereign crown + right secondary crown
        (15.5, 17.5, 10.4, 8.0, 0.18, 410),   # upper-left sunlit shoulder
        (45.5, 17.5, 9.6, 7.6, -0.04, 411),   # distinct right secondary sub-crown (creates notch around x=38, y=10!)
        (32.5, 21.5, 12.0, 8.4, 0.08, 412),   # upper-center bridge dome
        (35.5, 12.5, 9.6, 7.2, 0.10, 413),    # upper-right crown shoulder
        (23.5, 9.5, 11.4, 7.8, 0.24, 414),    # grand NW sovereign crown apex!
    ]
    tufts = [
        # Crown crest highlights
        (18, 4, 0, "crest"), (23, 3, 1, "crest"), (27, 5, 2, "crest"), (21, 7, 1, "lit"),
        (33, 8, 0, "crest"), (37, 10, 1, "lit"), (41, 13, 2, "vivid"),
        # Upper-left & mid-left sunlit tufts
        (9, 13, 0, "crest"), (13, 12, 1, "crest"), (17, 15, 0, "lit"),
        (5, 24, 1, "crest"), (9, 25, 0, "lit"), (13, 27, 2, "vivid"),
        # Deep mid-canopy occlusion pockets
        (25, 18, 2, "crevice"), (39, 19, 2, "crevice"),
        (17, 29, 2, "crevice"), (31, 30, 2, "crevice"), (45, 29, 2, "crevice"),
        # Mid billowing sunlit domes
        (27, 19, 0, "crest"), (32, 20, 1, "lit"), (36, 22, 2, "vivid"),
        (17, 26, 0, "lit"), (21, 28, 1, "vivid"), (28, 33, 0, "vivid"), (33, 34, 1, "mid"),
        (44, 15, 0, "lit"), (48, 18, 1, "mid"), (52, 24, 2, "mid"),
        # Lower sweeping understory boughs
        (5, 37, 1, "lit"), (9, 39, 0, "vivid"), (14, 41, 2, "mid"),
        (20, 42, 1, "mid"), (25, 44, 2, "shade"),
        (38, 41, 0, "shade"), (43, 43, 1, "shade"),
        (49, 35, 0, "shade"), (54, 38, 1, "shade"), (47, 42, 2, "crevice"),
    ]
    paint_canopy_lobes(im, lobes, tufts, OAK_TONES, R["moss"][0], spiky=1.0, occlusion_start=3)
    prune_detached_canopy_specks(im, max_canopy_y=58)
    return im


# ==============================================================================
# 3. birch-tree.png (48x64, 3x4 tiles)
#    Tall graceful silver birch with pale cream/white peeling bark & lenticels
# ==============================================================================
BIRCH_TONES = [
    R["foliage"][0],  # 0 #0e2024 deep shadow crevice
    R["foliage"][1],  # 1 #163428 deep birch shade
    R["foliage"][2],  # 2 #204c2c cool leaf shadow
    R["moss"][2],     # 3 #566432 warm olive-green mid-base
    R["foliage"][4],  # 4 #4b8c3c fresh birch green
    R["lawn"][4],     # 5 #5c9c3d vibrant spring green
    R["foliage"][5],  # 6 #73b83e sunlit yellow-lime
    R["foliage"][6],  # 7 #a4d468 bright chartreuse-gold
    R["yellow"][4],   # 8 #ecd060 sunlit golden-birch crest
]

BIRCH_BARK = [
    R["stone"][0],    # out   #2b203f dark bark edge
    R["stone"][2],    # shd   #6d6363 cool grey-taupe shade
    R["cream"][2],    # fur   #ab9a78 warm peeling shadow
    R["cream"][4],    # mid   #e4d6a8 warm pale cream
    R["white"][5],    # lit   #f2eeea bright silver-white
    R["cream"][6],    # hi    #faf3dc sunlit birch cream
    R["white"][6],    # crest #fcfaf4 crisp silver-white highlight
]


def gen_birch_tree() -> Image.Image:
    im = new_canvas(48, 64)

    paint_dappled_tree_shadow(im, cx=24.5, cy=57.5, rx=13.2, ry=4.0, seed=63)

    # Graceful tall slender white birch trunk + high twin fork peeking through airy crown
    birch_limbs = [
        (22.8, 41.0, 15.5, 25.0, 1.9, 1.0, 0.7),   # graceful left twin stem
        (24.2, 35.0, 31.5, 22.0, 1.7, 0.95, 0.5),  # slender right white bough
        (23.5, 31.0, 22.5, 15.0, 1.8, 0.9, -0.4),  # central ascending white stem
    ]
    birch_roots = [
        (22.2, 54.8, 17.2, 58.2, 1.45),
        (23.6, 55.5, 22.0, 59.5, 1.3),
        (25.0, 54.8, 29.8, 58.2, 1.45),
    ]
    paint_gnarled_trunk(
        im,
        base_x=23.6,
        top_y=28,
        base_y=57,
        waist_w=4.4,
        lean=0.9,
        flare_scale=2.4,
        roots=birch_roots,
        limbs=birch_limbs,
        bark=BIRCH_BARK,
        moss_level=0.0,
    )

    # Realistic fissured silver-birch basal collar (sunlit grey-cream ridges on left, dark fissure bark on right)
    for y in range(53, 61):
        for x in range(16, 32):
            if im.getpixel((x, y))[3] == 0:
                continue
            # Only recolor bark/root pixels (leave dark green/olive ground shadow untouched)
            if im.getpixel((x, y)) in (R["foliage"][0], R["foliage"][1], R["moss"][0]):
                continue
            if y >= 55 or (x + y) % 2 == 0:
                if x <= 21:
                    px(im, x, y, R["cream"][2] if y < 57 else R["stone"][3])
                elif x <= 24:
                    px(im, x, y, R["stone"][2] if (x + y) % 2 == 0 else R["stone"][1])
                else:
                    px(im, x, y, R["stone"][0] if x >= 26 else R["stone"][1])

    # Unmistakable horizontal dark lenticels & branch-scar chevrons along white trunk & forks
    lenticels = [
        (22, 31, 2), (24, 34, 2), (21, 37, 2), (23, 40, 3),
        (22, 43, 2), (24, 46, 2), (21, 49, 3), (23, 51, 2),
        (18, 31, 2), (17, 28, 1), (28, 27, 2),
    ]
    for lx, ly, lw in lenticels:
        for dx in range(lw):
            if 0 <= lx + dx < im.width and im.getpixel((lx + dx, ly))[3] > 0:
                px(im, lx + dx, ly, R["ink"][0] if dx == lw - 1 else R["stone"][1])
        if lw >= 3 and im.getpixel((lx + 1, ly + 1))[3] > 0:
            px(im, lx + 1, ly + 1, R["cream"][2])

    # High, airy, delicate tapered birch crown
    lobes = [
        (12.2, 26.2, 7.6, 5.6, 0.04, 501),    # airy left wing cluster
        (34.8, 27.2, 7.8, 5.6, -0.14, 502),   # airy right wing cluster
        (24.2, 29.5, 6.2, 4.6, -0.06, 503),   # light central lower tuft
        (13.6, 17.5, 8.2, 6.4, 0.14, 504),    # mid-left sunlit birch plume
        (33.4, 18.5, 8.2, 6.4, -0.05, 505),   # mid-right birch plume
        (23.5, 19.5, 8.0, 6.2, 0.08, 506),    # central heart cluster
        (28.5, 11.2, 7.4, 5.8, 0.08, 507),    # upper-right crown
        (19.5, 10.2, 7.8, 6.2, 0.20, 508),    # upper-left sunlit crown
        (23.6, 5.8, 5.8, 4.6, 0.24, 509),     # delicate tapered birch apex
    ]
    tufts = [
        (21, 3, 0, "crest"), (24, 4, 1, "crest"),
        (15, 7, 0, "crest"), (18, 8, 1, "crest"), (22, 9, 2, "lit"),
        (27, 9, 0, "lit"), (30, 11, 1, "vivid"),
        (9, 14, 0, "crest"), (13, 15, 1, "lit"), (17, 17, 2, "vivid"),
        (22, 17, 0, "lit"), (26, 19, 1, "vivid"),
        (32, 16, 0, "vivid"), (36, 18, 1, "mid"),
        (8, 24, 1, "lit"), (12, 26, 0, "vivid"),
        (23, 28, 2, "mid"), (33, 25, 0, "mid"), (37, 28, 1, "shade"),
    ]
    paint_canopy_lobes(im, lobes, tufts, BIRCH_TONES, R["moss"][0], spiky=1.18, occlusion_start=3)

    # Re-expose crisp silver-white fork bark glints inside the lower crown fork windows
    for bx, by, bc in [
        (19, 32, R["white"][6]), (20, 32, R["cream"][4]), (18, 30, R["white"][5]),
        (27, 29, R["cream"][5]), (28, 28, R["cream"][3]),
    ]:
        px(im, bx, by, bc)

    # Delicate fallen yellow-green birch leaves on the ground shadow
    for fx, fy, fc in [
        (15, 57, R["yellow"][4]), (16, 57, R["foliage"][6]),
        (30, 59, R["foliage"][6]), (32, 57, R["yellow"][3]),
    ]:
        px(im, fx, fy, fc)

    prune_detached_canopy_specks(im, max_canopy_y=46)
    return im


# ==============================================================================
# 4. akkala-maple-red.png (48x64, 3x4 tiles)
#    Vivid crimson/scarlet/vermilion Akkala autumn maple with cloud-tiered boughs & fallen leaves
# ==============================================================================
RED_MAPLE_TONES = [
    R["maple"][0],    # 0 #2c1024 deepest garnet-plum crevice
    R["maple"][1],    # 1 #4c1428 dark burgundy shade
    R["aka"][2],      # 2 #6e2a36 deep crimson shadow
    R["maple"][2],    # 3 #701c2c rich maple shadow-mid
    R["red"][2],      # 4 #8e2a30 vivid ruby-crimson body
    R["maple"][3],    # 5 #942c30 warm Akkala crimson
    R["red"][3],      # 6 #b84434 brilliant scarlet cluster
    R["red"][4],      # 7 #d86a44 sunlit vermilion-scarlet
    R["orange"][4],   # 8 #e8a448 glowing vermilion-amber crest
]

DARK_MAPLE_BARK = [
    R["darkwood"][0],  # out   #140c14
    R["darkwood"][1],  # shd   #22141c
    R["darkwood"][2],  # fur   #331e22
    R["darkwood"][3],  # mid   #462a28
    R["darkwood"][4],  # lit   #5c3a30
    R["darkwood"][5],  # hi    #744e3c
    R["cha"][4],       # crest #95593f
]


def gen_akkala_maple_red() -> Image.Image:
    im = new_canvas(48, 64)

    paint_dappled_tree_shadow(im, cx=24.5, cy=57.2, rx=16.2, ry=4.6, seed=79)

    # Picturesque sinuous Japanese/Akkala maple trunk splitting into wide horizontal cloud limbs
    maple_roots = [
        (20.5, 54.5, 13.5, 58.0, 1.65),
        (22.2, 55.5, 18.8, 60.0, 1.45),
        (24.8, 55.5, 28.5, 59.8, 1.45),
        (26.0, 54.5, 33.2, 58.0, 1.55),
    ]
    maple_limbs = [
        (21.8, 40.5, 10.5, 31.5, 2.4, 1.2, 1.2),   # sweeping low-left cloud bough
        (24.5, 39.5, 37.5, 28.5, 2.3, 1.2, 1.0),   # sweeping mid-right cloud bough
        (23.0, 38.0, 21.0, 11.5, 2.3, 1.1, -0.9),  # continuous sinuous upper-crown trunk (supports top pad!)
        (22.2, 24.0, 31.5, 13.5, 1.7, 0.95, 0.5),  # upper-right branch
    ]
    paint_gnarled_trunk(
        im,
        base_x=23.2,
        top_y=36,
        base_y=57,
        waist_w=5.8,
        lean=-1.6,
        flare_scale=3.7,
        roots=maple_roots,
        limbs=maple_limbs,
        bark=DARK_MAPLE_BARK,
        moss_level=0.08,
    )

    # Horizontally terraced cloud-like maple pads with deep garnet back-foliage pocket connecting tiers
    lobes = [
        (23.5, 17.0, 8.2, 5.4, -0.24, 600),    # deep interior garnet under-bough connecting upper & mid tiers
        (10.5, 31.0, 9.8, 5.6, -0.02, 601),    # lower-left sweeping crimson cloud pad
        (36.4, 29.0, 10.2, 5.8, -0.18, 602),   # mid-right sweeping crimson cloud pad
        (23.8, 33.8, 9.0, 4.8, -0.18, 603),    # lower-center shaded crimson pad
        (13.5, 20.8, 10.4, 5.8, 0.14, 604),    # mid-upper left scarlet terrace
        (34.2, 19.5, 10.0, 5.8, -0.04, 605),   # upper-right crimson terrace
        (23.8, 24.5, 10.2, 5.6, 0.04, 606),    # central scarlet heart pad
        (29.8, 11.5, 9.2, 5.4, 0.08, 607),     # high right crown pad
        (18.5, 9.8, 10.4, 5.8, 0.22, 608),     # high NW sunlit vermilion-scarlet crest pad
    ]
    tufts = [
        (13, 5, 0, "crest"), (17, 5, 1, "crest"), (21, 7, 2, "lit"),
        (27, 8, 0, "lit"), (31, 10, 1, "vivid"),
        (7, 17, 0, "crest"), (11, 18, 1, "lit"), (16, 19, 2, "vivid"),
        (21, 15, 3, "crevice"), (28, 16, 3, "crevice"),
        (20, 22, 0, "lit"), (25, 23, 1, "vivid"), (33, 17, 0, "vivid"), (37, 19, 1, "mid"),
        (5, 28, 1, "lit"), (9, 29, 0, "vivid"), (14, 31, 2, "mid"),
        (22, 32, 1, "mid"), (26, 34, 2, "shade"),
        (34, 27, 0, "mid"), (39, 29, 1, "shade"), (35, 32, 3, "crevice"),
    ]
    paint_canopy_lobes(im, lobes, tufts, RED_MAPLE_TONES, R["maple"][0], spiky=1.32, occlusion_start=2)

    # Dark wood under-canopy trunk shadow transition at y=37..39 so no red rim stripe crosses the bark
    for y in range(37, 40):
        for x in range(19, 27):
            if im.getpixel((x, y))[3] > 0:
                px(im, x, y, R["darkwood"][0] if x >= 23 else R["darkwood"][1])

    # Visible dark maple branch glimpse inside the upper-left terrace cleft (authentic bonsai/Japanese maple structure!)
    px(im, 20, 15, R["darkwood"][2])
    px(im, 21, 15, R["darkwood"][1])
    px(im, 21, 16, R["darkwood"][0])

    # Scatter fallen scarlet/crimson/vermilion maple leaves around the roots & dappled shadow
    fallen_red = [
        (11, 56, R["red"][3], R["maple"][2]),
        (15, 59, R["red"][4], R["red"][2]),
        (20, 60, R["red"][3], R["maple"][1]),
        (27, 58, R["orange"][4], R["red"][3]),
        (31, 60, R["red"][3], R["maple"][2]),
        (36, 57, R["red"][2], R["maple"][1]),
    ]
    for fx, fy, c_hi, c_lo in fallen_red:
        px(im, fx, fy, c_hi)
        px(im, fx + 1, fy, c_lo)
        px(im, fx, fy + 1, c_lo)

    prune_detached_canopy_specks(im, max_canopy_y=45)
    return im


# ==============================================================================
# 5. akkala-maple-gold.png (48x64, 3x4 tiles)
#    Luminous golden-ochre/amber Akkala autumn tree with uplifted 3-plume flame-fan crown
# ==============================================================================
GOLD_MAPLE_TONES = [
    R["straw"][0],    # 0 #3c3020 deep umber-bronze pocket
    R["yellow"][0],   # 1 #4a3020 dark bronze-ochre shade
    R["orange"][1],   # 2 #783420 warm russet-amber shadow
    R["yellow"][1],   # 3 #7a5420 rich golden-umber outline/base
    R["orange"][2],   # 4 #a85420 deep burnt amber
    R["yellow"][2],   # 5 #aa8024 warm ochre-gold body
    R["orange"][3],   # 6 #d07a2c glowing amber-orange cluster
    R["yellow"][3],   # 7 #d4ac38 bright sunlit gold
    R["yellow"][4],   # 8 #ecd060 luminous Akkala golden crest
]

CEDAR_GOLD_BARK = [
    R["wood"][0],     # out   #1e1420
    R["cedar"][0],    # shd   #3b2634
    R["cedar"][1],    # fur   #5a3b38
    R["cedar"][2],    # mid   #7a543e
    R["cedar"][3],    # lit   #9a7048
    R["cedar"][4],    # hi    #b88e5c
    R["cedar"][5],    # crest #d2ac78
]


def gen_akkala_maple_gold() -> Image.Image:
    im = new_canvas(48, 64)

    paint_dappled_tree_shadow(im, cx=24.5, cy=57.2, rx=15.0, ry=4.4, seed=93)

    # Sturdy warm cedar trunk with solid root collar splitting into 3 uplifted candelabra/flame-fan boughs
    gold_roots = [
        (21.5, 54.5, 14.8, 58.2, 1.65),
        (23.0, 55.5, 19.8, 60.0, 1.5),
        (25.2, 55.5, 28.5, 59.8, 1.5),
        (26.5, 54.5, 32.8, 58.0, 1.6),
    ]
    gold_limbs = [
        (22.5, 39.5, 11.0, 20.0, 2.2, 1.1, 0.4),   # ascending left fan limb
        (25.5, 39.5, 36.5, 21.0, 2.2, 1.1, 0.4),   # ascending right fan limb
        (24.0, 38.0, 22.8, 12.0, 2.3, 1.1, -0.3),  # tall central golden spire limb
    ]
    paint_gnarled_trunk(
        im,
        base_x=24.0,
        top_y=37,
        base_y=57,
        waist_w=5.8,
        lean=0.4,
        flare_scale=3.6,
        roots=gold_roots,
        limbs=gold_limbs,
        bark=CEDAR_GOLD_BARK,
        moss_level=0.12,
        knot=(24, 47, 1),
    )

    # Distinct V-flaring 3-plume golden fan silhouette:
    #   Slimmer lower waist (y=29..36), wide uplifted left & right golden fan wings (y=13..24),
    #   and a soaring central golden flame spire peaking at y=2..10!
    lobes = [
        (17.2, 32.0, 6.8, 6.0, -0.06, 701),    # slim tucked lower-left golden waist
        (30.8, 32.5, 6.8, 6.0, -0.20, 702),    # slim tucked lower-right amber waist
        (24.0, 34.2, 7.2, 5.8, -0.14, 703),    # central lower collar cluster
        (9.8, 18.5, 8.2, 7.8, 0.16, 704),      # high flaring left golden fan plume!
        (37.8, 19.5, 8.2, 7.8, -0.08, 705),    # high flaring right amber fan plume!
        (23.8, 23.5, 9.4, 7.4, 0.06, 706),     # central luminous heart mass
        (31.8, 12.8, 7.0, 6.8, 0.06, 707),     # upper-right ascending fan tip
        (16.2, 12.0, 7.2, 7.0, 0.18, 708),     # upper-left ascending sunlit fan tip
        (23.2, 7.0, 6.6, 5.8, 0.26, 709),      # soaring central golden flame spire!
    ]
    tufts = [
        (20, 3, 0, "crest"), (23, 3, 1, "crest"), (13, 7, 0, "crest"), (16, 9, 1, "lit"),
        (29, 8, 0, "lit"), (32, 10, 1, "vivid"),
        (5, 14, 0, "crest"), (8, 16, 1, "lit"), (12, 18, 2, "vivid"),
        (18, 17, 3, "crevice"), (29, 17, 3, "crevice"),
        (21, 20, 0, "crest"), (25, 22, 1, "lit"), (28, 24, 2, "vivid"),
        (36, 15, 0, "lit"), (40, 18, 1, "mid"), (38, 23, 2, "shade"),
        (15, 30, 1, "vivid"), (21, 31, 0, "mid"), (25, 33, 2, "shade"),
        (30, 31, 1, "shade"), (28, 35, 3, "crevice"),
    ]
    paint_canopy_lobes(im, lobes, tufts, GOLD_MAPLE_TONES, R["straw"][0], spiky=1.24, occlusion_start=3)

    # Dazzling top-NW sunlit yellow[5] (#f8eca0) sparkle tips on the highest golden crests
    for sx, sy in [(21, 3), (22, 3), (14, 7), (15, 7), (6, 14), (7, 14), (21, 20)]:
        if im.getpixel((sx, sy))[3] > 0:
            px(im, sx, sy, R["yellow"][5])

    # Fallen luminous gold & amber leaves around the roots
    fallen_gold = [
        (13, 57, R["yellow"][4], R["orange"][3]),
        (18, 59, R["yellow"][5], R["yellow"][3]),
        (26, 60, R["yellow"][4], R["orange"][2]),
        (31, 58, R["orange"][4], R["yellow"][2]),
        (35, 57, R["yellow"][3], R["orange"][2]),
    ]
    for fx, fy, c_hi, c_lo in fallen_gold:
        px(im, fx, fy, c_hi)
        px(im, fx + 1, fy, c_lo)

    prune_detached_canopy_specks(im, max_canopy_y=45)
    return im


# ==============================================================================
# 6. pine-tree-alpine.png (48x64, 3x4 tiles)
#    Layered conical mountain conifer pine with drooping needle boughs & crisp shaded tiers
# ==============================================================================
PINE_BARK = [
    R["darkwood"][0],  # out   #140c14
    R["darkwood"][1],  # shd   #22141c
    R["wood"][1],      # fur   #33202a
    R["wood"][2],      # mid   #4a2e2c
    R["cedar"][2],     # lit   #7a543e
    R["cedar"][3],     # hi    #9a7048
    R["cedar"][4],     # crest #b88e5c
]


def _paint_pine_whorl(
    im: Image.Image,
    cx: float,
    top_y: float,
    height: float,
    top_hw: float,
    bot_hw: float,
    droop: float,
    seed: int,
    cast_shadow_below: bool = True,
) -> None:
    """Sculpts one conical alpine conifer bough whorl with drooping serrated needle fingers."""
    c_deep = R["foliage"][0]   # #0e2024 deepest pine under-bough shadow
    c_m0 = R["midori"][0]      # #12222c cold alpine blue-pine outline
    c_m1 = R["midori"][1]      # #1c3638 deep pine needle shade
    c_f2 = R["foliage"][2]     # #204c2c rich forest needle dark
    c_m2 = R["midori"][2]      # #2a4e48 cool spruce shadow-mid
    c_g2 = R["green"][2]       # #247048 saturated mountain pine green
    c_m3 = R["midori"][3]      # #3d6a5a alpine midori body
    c_m4 = R["midori"][4]      # #588868 sunlit alpine needle cluster
    c_l3 = R["lawn"][3]        # #4b8c3c warm sunlit pine needle accent
    c_m5 = R["midori"][5]      # #7ea67e crisp NW highland needle crest

    # Deep crisp tier-separation shadow band cast onto the whorl below
    if cast_shadow_below:
        for ix in range(int(cx - bot_hw - 2), int(cx + bot_hw + 3)):
            if not (0 <= ix < im.width):
                continue
            u = (ix - cx) / max(1.0, bot_hw)
            if abs(u) > 1.02:
                continue
            taper = max(0.25, 1.0 - 0.55 * (u * u))
            finger = taper * (
                1.7 * math.sin(u * 12.0 + seed * 1.3)
                + 1.0 * math.cos(u * 21.0 - seed * 0.9)
            )
            skirt_y = top_y + height + droop * (u * u) + finger
            for sy in range(int(skirt_y), int(skirt_y + 4.2)):
                if 0 <= sy < im.height and im.getpixel((ix, sy))[3] > 0:
                    px(im, ix, sy, c_deep if sy < skirt_y + 2.4 else c_m1)

    y_min = max(0, int(top_y - 2))
    y_max = min(im.height - 1, int(top_y + height + droop + 5))
    for y in range(y_min, y_max + 1):
        for x in range(1, im.width - 1):
            rel_y = y - top_y
            if rel_y < -1.0:
                continue
            t_approx = min(1.22, max(0.0, rel_y / max(1.0, height)))
            hw_here = top_hw + (bot_hw - top_hw) * (t_approx ** 0.88)
            side_jit = 0.85 * math.sin(y * 1.3 + seed) + 0.45 * math.cos(y * 2.2 - seed * 0.6)
            hw_eff = hw_here + side_jit * min(1.0, t_approx * 1.3)
            if abs(x - cx) > hw_eff:
                continue

            u = (x - cx) / max(1.0, bot_hw)
            # Taper finger amplitude near wingtips so tips never pinch into detached 1px islands
            taper = max(0.25, 1.0 - 0.55 * (u * u))
            finger = taper * (
                1.75 * math.sin(u * 12.0 + seed * 1.3)
                + 1.05 * math.cos(u * 21.0 - seed * 0.9)
            )
            skirt_y = top_y + height + droop * (u * u) + finger
            crown_y = top_y + 1.8 * (abs(x - cx) / max(1.0, top_hw + 2.5)) ** 1.15
            if y < crown_y or y > skirt_y:
                continue

            v = (y - crown_y) / max(1.0, skirt_y - crown_y)
            u_local = (x - cx) / max(1.0, hw_eff)

            needle_rib = math.sin((u_local * 9.5 - v * 3.2) + seed * 0.7) * 0.16
            clump_hash = (_hash2d((x + y // 2) // 2, y // 2, seed) - 0.5) * 0.22

            is_left_rim = abs(x - cx) >= hw_eff - 1.05 and x < cx
            is_right_rim = abs(x - cx) >= hw_eff - 1.05 and x >= cx
            is_skirt_tip = y >= skirt_y - 1.15

            if is_skirt_tip:
                px(im, x, y, c_m2 if u_local < -0.25 else (c_m1 if u_local < 0.20 else c_m0))
                continue
            if is_right_rim:
                px(im, x, y, c_m0)
                continue
            if is_left_rim:
                px(im, x, y, c_m3 if v < 0.65 else c_m2)
                continue

            sun = (-0.58 * u_local) + 0.42 * (1.0 - v) - 0.32 * (v ** 1.6) + needle_rib + clump_hash

            if sun >= 0.55:
                col = c_m5
            elif sun >= 0.37:
                col = c_m4 if (x + y) % 3 != 0 else c_l3
            elif sun >= 0.19:
                col = c_m3
            elif sun >= 0.03:
                col = c_g2 if (x + y) % 2 == 0 else c_m2
            elif sun >= -0.14:
                col = c_m2
            elif sun >= -0.32:
                col = c_f2
            else:
                col = c_m1 if sun >= -0.48 else c_deep
            px(im, x, y, col)


def gen_pine_tree_alpine() -> Image.Image:
    im = new_canvas(48, 64)

    paint_dappled_tree_shadow(im, cx=24.5, cy=58.0, rx=15.5, ry=4.4, seed=109)

    pine_roots = [
        (22.2, 55.0, 16.0, 58.5, 1.6),
        (23.5, 55.8, 21.2, 60.2, 1.45),
        (25.2, 55.8, 28.0, 60.0, 1.45),
        (26.2, 55.0, 32.2, 58.2, 1.55),
    ]
    paint_gnarled_trunk(
        im,
        base_x=24.0,
        top_y=14,
        base_y=58,
        waist_w=5.0,
        lean=0.0,
        flare_scale=2.9,
        roots=pine_roots,
        bark=PINE_BARK,
        moss_level=0.16,
    )

    # 5 layered conical bough whorls painted bottom-to-top so upper whorls cast crisp deep shadows onto lower whorls!
    whorls = [
        # (cx, top_y, height, top_hw, bot_hw, droop, seed, cast_shadow_below)
        (24.0, 37.0, 11.2, 9.2, 19.5, 3.0, 801, False),   # Tier 1: Wide sweeping basal alpine boughs
        (24.0, 27.2, 10.2, 7.5, 16.8, 2.7, 802, True),    # Tier 2: Lower-mid drooping whorl
        (23.9, 18.5, 9.2, 5.8, 13.8, 2.4, 803, True),     # Tier 3: Mid-high bough whorl
        (23.8, 10.8, 8.2, 3.8, 10.4, 2.0, 804, True),     # Tier 4: Upper crown whorl
        (23.8, 3.5, 7.6, 1.2, 6.6, 1.4, 805, True),       # Tier 5: Conical summit spire
    ]
    for cx, ty, h, thw, bhw, drp, sd, csh in whorls:
        _paint_pine_whorl(im, cx, ty, h, thw, bhw, drp, sd, cast_shadow_below=csh)

    # Crisp windswept alpine leader tip at y=2..4
    px(im, 23, 2, R["midori"][4])
    px(im, 23, 3, R["midori"][5])
    px(im, 24, 3, R["midori"][3])
    px(im, 23, 4, R["midori"][5])
    px(im, 24, 4, R["midori"][2])

    # Hand-placed crisp sunlit NW needle-cluster accents on each tier shoulder
    needle_highlights = [
        (21, 6, R["midori"][5]), (22, 7, R["midori"][4]),
        (18, 13, R["midori"][5]), (19, 14, R["midori"][4]), (16, 15, R["midori"][4]),
        (15, 21, R["midori"][5]), (16, 22, R["midori"][4]), (13, 23, R["midori"][4]), (20, 23, R["midori"][4]),
        (12, 30, R["midori"][5]), (13, 31, R["midori"][4]), (10, 33, R["midori"][4]), (18, 32, R["midori"][4]),
        (9, 40, R["midori"][5]), (10, 41, R["midori"][4]), (8, 43, R["midori"][4]), (15, 42, R["midori"][4]),
    ]
    for nx, ny, nc in needle_highlights:
        if im.getpixel((nx, ny))[3] > 0:
            px(im, nx, ny, nc)

    prune_detached_canopy_specks(im, max_canopy_y=53)
    return im


# ==============================================================================
# 4x Zoomed Meadow-Green QA Sheet (`r1_b1_trees_4x.png`)
# ==============================================================================
def build_qa_sheet(sprites: dict[str, Image.Image], out_path: Path) -> None:
    """Renders a 4x zoomed meadow backdrop QA sheet with FantasyPeople1 24x32 RPG character & reference oak."""
    sw, sh = 332, 184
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

    hero: Image.Image | None = None
    if CHARSET_PATH.exists():
        charset = Image.open(CHARSET_PATH).convert("RGBA")
        hero = charset.crop((24, 64, 48, 96))

    # Row 1: Reference hyrule-oak-tree (48x64) -> 1. oak-tree-sm (32x48) -> Hero (24x32) -> 2. oak-tree-ancient (64x80) -> 3. birch-tree (48x64)
    if REF_OAK_PATH.exists():
        ref_oak = Image.open(REF_OAK_PATH).convert("RGBA")
        paste_sprite(ref_oak, 10, 18)
    paste_sprite(sprites["oak-tree-sm.png"], 72, 34)
    if hero is not None:
        paste_sprite(hero, 114, 50)
    paste_sprite(sprites["oak-tree-ancient.png"], 148, 4)
    paste_sprite(sprites["birch-tree.png"], 230, 18)
    if hero is not None:
        paste_sprite(hero, 288, 50)

    # Row 2: Autumn & Alpine Biome Lineup — 4. akkala-maple-red (48x64) -> 5. akkala-maple-gold (48x64) -> Hero -> 6. pine-tree-alpine (48x64)
    paste_sprite(sprites["akkala-maple-red.png"], 28, 102)
    paste_sprite(sprites["akkala-maple-gold.png"], 108, 102)
    if hero is not None:
        paste_sprite(hero, 174, 134)
    paste_sprite(sprites["pine-tree-alpine.png"], 216, 102)

    zoomed = scene.resize((sw * 4, sh * 4), Image.Resampling.NEAREST)
    draw = ImageDraw.Draw(zoomed)
    labels = [
        (24, 332, "REF: hyrule-oak (48x64)"),
        (272, 332, "1. oak-tree-sm (32x48)"),
        (444, 332, "Hero"),
        (596, 332, "2. oak-tree-ancient (64x80)"),
        (916, 332, "3. birch-tree (48x64)"),
        (96, 678, "4. akkala-maple-red (48x64)"),
        (416, 678, "5. akkala-maple-gold (48x64)"),
        (688, 678, "Hero"),
        (852, 678, "6. pine-tree-alpine (48x64)"),
    ]
    for lx, ly, text in labels:
        draw.text((lx + 2, ly + 2), text, fill=(26, 18, 38, 255))
        draw.text((lx, ly), text, fill=(250, 243, 220, 255))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    zoomed.save(out_path)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgb = load_palette(PALETTE_PATH)

    builders = [
        ("oak-tree-sm.png", gen_oak_tree_sm),
        ("oak-tree-ancient.png", gen_oak_tree_ancient),
        ("birch-tree.png", gen_birch_tree),
        ("akkala-maple-red.png", gen_akkala_maple_red),
        ("akkala-maple-gold.png", gen_akkala_maple_gold),
        ("pine-tree-alpine.png", gen_pine_tree_alpine),
    ]

    sprites: dict[str, Image.Image] = {}
    all_ok = True
    print(
        f"{'Sprite':<24} {'Size':<8} {'Opaque':>7} {'Cols':>5} "
        f"{'pv':>3} {'av':>3} {'blk':>4} {'dL_span':>8} {'adj_dL':>7}  Status"
    )
    print("-" * 88)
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
            f"{fname:<24} {f'{rep.width}x{rep.height}':<8} "
            f"{rep.opaque_pixels:>7} {rep.unique_colors:>5} "
            f"{rep.palette_violations:>3} {rep.alpha_violations:>3} {rep.pure_black_pixels:>4} "
            f"{rep.oklab_dl_span:>8.2f} {rep.adj_oklab_dl:>7.2f}  {status}"
        )

    build_qa_sheet(sprites, QA_SHEET_PATH)
    print("-" * 88)
    print(f"QA Sheet written to: {QA_SHEET_PATH}")
    if not all_ok:
        sys.exit(1)


if __name__ == "__main__":
    main()
