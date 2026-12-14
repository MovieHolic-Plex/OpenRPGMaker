#!/usr/bin/env python3
"""OPRN v5 + Derek Yu v3.1 generator for beodeul_city micro-batch bd_eco_b04 (4 sprites)."""
from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Sequence

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/palette_oak_ecosystem_24.json"
OUT_DIR = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/bd_eco_b04/pieces"
RAMPS = PaletteRamps.from_json(PALETTE_PATH)


def pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int, notch: int = 3) -> None:
    """Draw a chunky 2-8px stepped pixel tuft pad with corner notches (zero radial rings)."""
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3:
                if ((notch & 1) and dx == 0 and dy == 0) or ((notch & 2) and dx == w - 1 and dy == 0):
                    continue
                if ((notch & 4) and dx == 0 and dy == h - 1) or ((notch & 8) and dx == w - 1 and dy == h - 1):
                    continue
            c.P(x + dx, y + dy, mat, t)


def oak_lobe(
    c: MaterialCanvas, x: int, y: int, w: int, h: int, *,
    mat: str = "foliage", bright_crown: bool = True, deep_base: bool = True, variant: int = 0,
) -> None:
    """Sculpt one 3D broadleaf lobe from stepped 2-5px keyaki leaf tufts (45-deg top-left lit, sel-out)."""
    if deep_base:
        pad(c, x + w // 4, y + h - 3, max(3, w - w // 4 - 2), 3, mat, 0, notch=12)
        pad(c, x + w - 4, y + h // 3, 4, max(3, h - h // 3 - 1), mat, 0, notch=10)
    pad(c, x + 2, y + h - 4, max(4, w - 4), 3, mat, 1, notch=15)
    pad(c, x + w - 5, y + 2, 4, max(3, h - 4), mat, 1, notch=10)

    pad(c, x + 1, y + h // 2, max(4, w - 3), max(3, h // 2 - 1), mat, 2, notch=15)
    pad(c, x + w // 2, y + 1, max(3, w // 2 - 1), max(3, h - 3), mat, 2, notch=11)

    pad(c, x + 1, y + 1, max(4, w - 3), max(3, h - 4), mat, 3, notch=15)
    pad(c, x, y + 2 + (variant % 2), 3, max(2, h // 2 - 1), mat, 3, notch=5)
    pad(c, x + 3 + (variant % 3), y + h - 3, max(3, w // 3), 2, mat, 2, notch=12)
    if w >= 10:
        pad(c, x + w // 2 + 1, y + h // 2 + (variant % 2), 3, 2, mat, 1, notch=0)
        pad(c, x + w // 3, y + h // 2, 3, 2, mat, 2, notch=0)

    tw, th = max(3, (w * 3) // 5), max(2, (h * 3) // 5)
    pad(c, x + 2, y, max(3, tw - 1), max(2, th - 1), mat, 4, notch=3)
    pad(c, x, y + 1, max(3, tw - 1), max(2, th - 1), mat, 4, notch=5)
    if w >= 9:
        pad(c, x + tw, y + 2 + (variant % 2), max(2, w - tw - 3), 2, mat, 4, notch=0)

    if bright_crown:
        cw = max(2, min(5, w // 3 + 1))
        pad(c, x + 2, y, cw, 2, mat, 5, notch=1)
        if w >= 9 and h >= 7:
            pad(c, x + 1, y + 2, max(2, cw - 1), 2, mat, 5, notch=0)
        if w >= 12:
            pad(c, x + 2 + cw + 1, y + 1, 3, 2, mat, 5, notch=0)


def wood_limb(
    c: MaterialCanvas, pts: Sequence[tuple[float, float, float]], *,
    mat: str = "bark", seed: int = 0, heartwood: bool = False,
) -> None:
    """Draw a chunky >=2-16px 3D furrowed trunk, leaning bough, deadwood spire, or root buttress."""
    for idx in range(len(pts) - 1):
        x0, y0, w0 = pts[idx]
        x1, y1, w1 = pts[idx + 1]
        dx_seg, dy_seg = x1 - x0, y1 - y0
        steps = max(1, int(math.ceil(max(abs(dx_seg), abs(dy_seg)) * 1.6)))
        horiz = abs(dx_seg) > abs(dy_seg) * 1.18

        for s in range(steps + 1):
            u = s / float(steps)
            cx, cy = x0 + dx_seg * u, y0 + dy_seg * u
            w = max(2, int(round(w0 + (w1 - w0) * u)))
            half = w // 2
            if horiz:
                y_start, px = int(round(cy)) - half, int(round(cx))
                for k in range(w):
                    py = y_start + k
                    t = 3 if (k == 0 and (w >= 3 and ((px // 3 + seed) % 3 != 2))) else (
                        0 if k == w - 1 else (2 if (k <= 1 and w >= 3) else 1)
                    )
                    c.P(px, py, mat, t)
                    c.P(px + 1, py, mat, t)
            else:
                x_start, py = int(round(cx)) - half, int(round(cy))
                for k in range(w):
                    px = x_start + k
                    rel = k / float(max(1, w - 1))
                    plate = ((py + k * 2 + seed) // 3) % 4
                    if k == 0:
                        t = 3 if (w >= 3 and plate != 3) else 2
                    elif k == w - 1:
                        t = 0
                    elif rel < 0.42:
                        t = 3 if (w >= 6 and plate == 0) else 2
                    elif rel < 0.72:
                        t = 0 if (w >= 6 and k == (w // 2) and ((py + seed) // 3) % 2 == 0) else 1
                    else:
                        t = 1 if (plate == 1 and k < w - 2) else 0
                    if heartwood and k == 1 and w >= 5 and ((py // 4 + seed) % 2 == 0):
                        c.P(px, py, "fungi", 2)
                    else:
                        c.P(px, py, mat, t)


def moss_cushion(c: MaterialCanvas, x: int, y: int, w: int, h: int, *, beard: int = 0, bright: bool = True) -> None:
    """Sculpt a plush 3/4 moss cushion with ~40% sunlit top plane and optional 2-3px hanging moss fringes."""
    pad(c, x + 1, y + h - 2, max(3, w - 1), 2, "moss", 0, notch=12)
    pad(c, x, y + 1, w, max(2, h - 1), "moss", 1, notch=15)
    pad(c, x, y, max(3, w - 1), max(2, h - 1), "moss", 2, notch=15)
    pad(c, x, y, max(3, w - 2), max(2, h - 2), "moss", 3, notch=7)
    top_w, top_h = max(2, (w * 3) // 5), max(2, (h + 1) // 2)
    pad(c, x + 1, y, top_w, top_h, "moss", 4, notch=3)
    if bright and w >= 5:
        c.R(x + 1, y, max(2, top_w - 2), min(2, top_h), "moss", 5)
    if beard > 0 and w >= 5:
        c.R(x + 1, y + h - 1, 2, beard, "moss", 2)
        c.VL(x + 2, y + h - 1, beard, "moss", 1)
        if w >= 8:
            c.R(x + w - 4, y + h - 1, 2, max(2, beard - 1), "moss", 1)


def shelf_fungus(c: MaterialCanvas, x: int, y: int, w: int, h: int = 3) -> None:
    """Sculpt a semicircular 3/4 amber shelf mushroom showing sunlit ochre cap top and rust pore rim."""
    w, h = max(5, w), max(3, h)
    c.R(x + 1, y + h, max(2, w - 2), 1, "bark", 0)
    pad(c, x, y + 1, w, h - 1, "fungi", 0, notch=15)
    pad(c, x, y + 1, w - 1, h - 1, "fungi", 1, notch=15)
    pad(c, x + 1, y, max(3, w - 2), max(2, h - 1), "fungi", 2, notch=3)
    c.R(x, y + 1, max(3, w - 2), 1, "fungi", 2)
    c.R(x + 1, y, max(2, w // 3), 1, "fungi", 3)
    c.P(x + 1, y + 1, "fungi", 3)


def burl_knot(c: MaterialCanvas, cx: int, cy: int, rx: int, ry: int, *, sun_left: bool = True) -> None:
    """Sculpt an organic rounded 3D bulbous burl nodule swelling seamlessly out of the ancient trunk."""
    for dy in range(-ry, ry + 1):
        for dx in range(-rx, rx + 1):
            d = (dx / float(max(1, rx))) ** 2 + (dy / float(max(1, ry))) ** 2
            if d > 1.05:
                continue
            if dy == ry or (dx == rx and not sun_left) or (d > 0.78 and dy > 0):
                t = 0
            elif (sun_left and dx <= 0 and dy <= 0 and d < 0.58) or (not sun_left and dx < 0 and dy <= 0 and d < 0.45):
                t = 3
            elif dy <= 0 or (sun_left and dx < rx // 2):
                t = 2
            else:
                t = 1
            # Curved inner wood-whorl crease (chunky 2px arc, never a boxy drawer line)
            if 0.22 <= d <= 0.44 and dy >= 0 and abs(dx) <= max(1, rx - 2):
                t = max(0, t - 1)
            c.P(cx + dx, cy + dy, "bark", t)


def clean_single_speckles(c: MaterialCanvas) -> None:
    """Eliminate any accidental 1px isolated alpha pixel or 1px single-tone confetti island."""
    for y in range(c.h):
        for x in range(c.w):
            if c.on(x, y) and not any(c.on(x + ox, y + oy) for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))):
                c.P(x, y, None)

    snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
    for y in range(1, c.h - 1):
        for x in range(1, c.w - 1):
            cur = snap[y][x]
            if cur is None:
                continue
            nbrs = [snap[y + oy][x + ox] for ox in (-1, 0, 1) for oy in (-1, 0, 1) if (ox or oy)]
            if any(n == cur for n in nbrs):
                continue
            orth = [
                snap[y + oy][x + ox]
                for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
                if snap[y + oy][x + ox] is not None
            ]
            if len(orth) >= 3:
                best = max(set(orth), key=orth.count)
                c.P(x, y, best[0], best[1])


def build_leaning_brook() -> MaterialCanvas:
    """bd-eco-tree-leaning-brook (48x48, 3x3): 3/4 tree leaning gracefully rightward + counter-balanced root buttress."""
    c = MaterialCanvas(48, 48, RAMPS)

    # 1. Brookside mossy bank stone & turf anchor on the left (35-40% 3/4 top plane)
    pad(c, 5, 38, 17, 6, "stone", 1, notch=15)
    pad(c, 5, 36, 15, 4, "stone", 3, notch=7)
    pad(c, 6, 36, 9, 2, "stone", 4, notch=1)
    c.HL(6, 39, 13, "stone", 2)
    c.HL(7, 43, 14, "stone", 0)
    moss_cushion(c, 4, 37, 7, 4, bright=True)

    # 2. Counter-balanced tension root buttresses flaring strongly leftward & forward-center
    wood_limb(c, [(17, 34, 6), (12, 37, 5), (7, 40, 4), (4, 43, 3)], seed=3)
    wood_limb(c, [(18, 35, 5), (14, 40, 4), (11, 44, 3)], seed=7)
    wood_limb(c, [(20, 36, 5), (19, 41, 4), (18, 44, 4)], seed=11)
    wood_limb(c, [(21, 36, 4), (24, 40, 3), (26, 43, 3)], seed=15)
    c.R(14, 41, 3, 3, "bark", 0)
    c.R(21, 40, 3, 4, "bark", 0)
    moss_cushion(c, 13, 39, 5, 3, bright=True)

    # 3. Back-layer canopy mass + gracefully leaning S-curved trunk & overhanging brook boughs
    oak_lobe(c, 18, 9, 14, 11, bright_crown=False, deep_base=True, variant=1)
    oak_lobe(c, 28, 13, 14, 11, bright_crown=False, deep_base=True, variant=2)
    wood_limb(
        c, [(18, 37, 8), (19, 32, 7), (22, 27, 6), (27, 22, 5), (32, 18, 4), (37, 17, 3)], seed=19,
    )
    wood_limb(c, [(23, 26, 4), (21, 20, 4), (23, 13, 3)], seed=23)
    wood_limb(c, [(29, 21, 4), (36, 23, 3), (41, 25, 3)], seed=29)
    c.R(20, 26, 5, 2, "bark", 0)
    c.R(28, 19, 5, 2, "bark", 0)

    # 4. Overlapping stepped 3/4 broadleaf lobes cascading rightward over the brook
    oak_lobe(c, 10, 14, 13, 10, bright_crown=True, deep_base=True, variant=0)
    oak_lobe(c, 26, 7, 15, 11, bright_crown=True, deep_base=True, variant=2)
    oak_lobe(c, 16, 3, 15, 11, bright_crown=True, deep_base=False, variant=1)
    oak_lobe(c, 19, 10, 13, 9, bright_crown=True, deep_base=False, variant=2)
    pad(c, 25, 15, 6, 4, "foliage", 0, notch=3)
    c.R(26, 17, 3, 2, "bark", 2)

    oak_lobe(c, 19, 15, 14, 10, bright_crown=True, deep_base=True, variant=0)
    oak_lobe(c, 29, 19, 16, 11, bright_crown=False, deep_base=True, variant=2)
    oak_lobe(c, 32, 13, 14, 11, bright_crown=True, deep_base=True, variant=1)
    oak_lobe(c, 34, 18, 12, 10, bright_crown=True, deep_base=True, variant=0)

    c.foot_shadow(4, 44, 24, h=2, mat="foliage", t=0)
    clean_single_speckles(c)
    return c


def build_lightning_snag() -> MaterialCanvas:
    """bd-eco-tree-lightning-snag (48x64, 3x4): Veteran 3/4 tree with jagged deadwood spire + 2 living lower boughs."""
    c = MaterialCanvas(48, 64, RAMPS)

    # 1. Veteran flared root base & heavy lower trunk (x=10..38, y=32..59)
    c.R(16, 54, 16, 4, "bark", 0)
    wood_limb(c, [(19, 49, 6), (14, 54, 5), (10, 58, 4)], seed=3)
    wood_limb(c, [(28, 49, 6), (33, 54, 5), (37, 58, 4)], seed=5)
    wood_limb(c, [(24, 56, 13), (24, 47, 12), (23, 38, 11), (23, 28, 9)], seed=9)
    wood_limb(c, [(21, 51, 5), (19, 56, 4), (18, 59, 4)], seed=11)
    wood_limb(c, [(27, 51, 5), (29, 56, 4), (30, 59, 4)], seed=13)
    moss_cushion(c, 11, 55, 6, 4, bright=True)
    moss_cushion(c, 31, 56, 6, 3, bright=False)

    # 2. Towering jagged lightning-struck deadwood spire + connected splintered forks (y=3..31)
    wood_limb(
        c, [(23, 29, 9), (22, 22, 7), (21, 15, 6), (20, 9, 4), (19, 4, 3)], seed=17, heartwood=True,
    )
    # Connected jagged splinter forks jutting from the shattered spire crown (2-4px chunky wood)
    wood_limb(c, [(22, 17, 4), (25, 12, 3), (26, 8, 2)], seed=19)
    wood_limb(c, [(24, 26, 5), (29, 21, 4), (33, 16, 3), (35, 13, 2)], seed=21, heartwood=True)
    wood_limb(c, [(20, 21, 4), (16, 17, 3), (15, 14, 2)], seed=23)
    # Warm ochre/cream splintered sapwood tips on shattered fork ends
    c.R(18, 3, 2, 3, "fungi", 3)
    c.R(19, 5, 2, 4, "fungi", 2)
    c.R(25, 8, 2, 3, "fungi", 2)
    c.R(34, 12, 2, 3, "fungi", 3)
    c.R(14, 13, 2, 3, "fungi", 2)

    # Diagonal charred lightning fissure & exposed warm sapwood edge twisting down into basal hollow
    for idx, (sx, sy) in enumerate(
        [(20, 10), (21, 13), (21, 16), (22, 19), (22, 23), (23, 27), (23, 31), (23, 35), (22, 39), (22, 43)]
    ):
        c.R(sx, sy, 2, 4, "bark", 0)
        c.VL(sx - 1, sy, 4, "fungi" if idx % 2 == 0 else "bark", 2 if idx % 2 == 0 else 3)
    # Staggered 3/4 basal lightning hollow cavity (y=45..53) showing 2px lit left inner wall thickness
    c.R(21, 45, 5, 8, "bark", 0)
    c.R(20, 46, 2, 7, "bark", 2)
    c.VL(26, 46, 7, "bark", 1)

    # 3. Two vigorous living leafy lower boughs (staggered Y-depth, framing the dead spire)
    wood_limb(c, [(19, 38, 5), (14, 35, 4), (9, 33, 3)], seed=27)
    oak_lobe(c, 7, 26, 12, 11, bright_crown=False, deep_base=True, variant=1)
    oak_lobe(c, 2, 28, 12, 11, bright_crown=True, deep_base=True, variant=0)
    oak_lobe(c, 5, 23, 13, 10, bright_crown=True, deep_base=False, variant=2)
    pad(c, 15, 33, 5, 5, "foliage", 0, notch=2)

    wood_limb(c, [(27, 42, 5), (33, 39, 4), (39, 37, 3)], seed=31)
    oak_lobe(c, 32, 32, 14, 12, bright_crown=False, deep_base=True, variant=0)
    oak_lobe(c, 26, 31, 13, 12, bright_crown=True, deep_base=True, variant=1)
    oak_lobe(c, 30, 27, 14, 10, bright_crown=True, deep_base=False, variant=2)

    c.foot_shadow(9, 59, 30, h=2, mat="foliage", t=0)
    clean_single_speckles(c)
    return c


def build_dead_mossy() -> MaterialCanvas:
    """bd-eco-tree-dead-mossy (48x64, 3x4): Chunky 3/4 deadwood snag draped with moss cushions & amber shelf mushrooms."""
    c = MaterialCanvas(48, 64, RAMPS)

    # 1. Chunky flared deadwood roots & thick furrowed heartwood snag trunk (x=8..40, y=6..59)
    c.R(15, 54, 18, 4, "bark", 0)
    wood_limb(c, [(18, 48, 6), (13, 53, 5), (8, 58, 4)], seed=5)
    wood_limb(c, [(30, 48, 6), (35, 53, 5), (40, 58, 4)], seed=7)
    wood_limb(
        c, [(24, 56, 14), (24, 46, 13), (23, 35, 12), (23, 24, 11), (22, 14, 10), (22, 9, 9)],
        seed=11, heartwood=True,
    )
    wood_limb(c, [(21, 51, 5), (18, 56, 4), (16, 59, 4)], seed=13)
    wood_limb(c, [(27, 51, 5), (30, 56, 4), (32, 59, 4)], seed=17)

    # Sculpted 3/4 shattered snag top cross-section (~35% warm ochre heartwood top plane + jagged rim)
    pad(c, 17, 7, 10, 5, "fungi", 2, notch=15)
    c.R(18, 7, 5, 2, "fungi", 3)
    c.R(20, 9, 4, 2, "bark", 2)
    c.R(25, 5, 3, 5, "bark", 2)
    c.VL(27, 6, 5, "bark", 0)

    # 2. Three chunky broken dead limbs (>=4-6px thick) with warm 3/4 snapped cross-sections
    wood_limb(c, [(18, 24, 6), (12, 21, 5), (7, 19, 4)], seed=21, heartwood=True)
    pad(c, 5, 17, 4, 4, "fungi", 2, notch=5)
    c.R(6, 18, 2, 2, "fungi", 3)

    wood_limb(c, [(28, 29, 6), (35, 27, 5), (40, 26, 4)], seed=25, heartwood=True)
    pad(c, 39, 24, 4, 4, "fungi", 2, notch=10)
    c.VL(42, 25, 3, "bark", 0)

    wood_limb(c, [(18, 40, 5), (13, 39, 4), (10, 38, 4)], seed=29)

    # Staggered 3/4 dark hollow cavity in mid-lower trunk (2px lit left inner wall thickness)
    pad(c, 21, 37, 6, 10, "bark", 0, notch=3)
    c.R(20, 38, 2, 8, "bark", 2)
    c.VL(22, 38, 8, "bark", 1)

    # 3. Thick draped 3/4 moss cushions & hanging moss beards across broken crown, limbs, and roots
    moss_cushion(c, 16, 9, 11, 6, beard=4, bright=True)
    moss_cushion(c, 7, 18, 11, 5, beard=3, bright=True)
    moss_cushion(c, 27, 24, 12, 5, beard=4, bright=True)
    moss_cushion(c, 18, 23, 9, 6, beard=3, bright=True)
    moss_cushion(c, 9, 36, 8, 5, beard=2, bright=True)
    moss_cushion(c, 10, 53, 8, 5, bright=True)
    moss_cushion(c, 29, 53, 9, 5, bright=False)
    moss_cushion(c, 20, 55, 7, 4, bright=True)

    # 4. Organically clustered amber 3/4 shelf mushrooms (conks) on bark flanks & root collar
    shelf_fungus(c, 26, 33, 8, 3)
    shelf_fungus(c, 28, 37, 6, 3)
    shelf_fungus(c, 15, 29, 7, 3)
    shelf_fungus(c, 25, 48, 8, 4)
    shelf_fungus(c, 15, 46, 6, 3)

    c.foot_shadow(8, 59, 33, h=2, mat="foliage", t=0)
    clean_single_speckles(c)
    return c


def build_burl_ancient() -> MaterialCanvas:
    """bd-eco-tree-burl-ancient (48x64, 3x4): Knotted 3/4 burl-trunk forest tree with mossy root pockets & dense canopy."""
    c = MaterialCanvas(48, 64, RAMPS)

    # 1. Wide ancient root buttresses enclosing recessed mossy root pockets (x=6..42, y=47..60)
    c.R(13, 54, 22, 5, "bark", 0)
    wood_limb(c, [(17, 47, 6), (11, 53, 5), (7, 58, 4)], seed=3)
    wood_limb(c, [(31, 47, 6), (37, 53, 5), (41, 58, 4)], seed=7)
    wood_limb(c, [(24, 55, 16), (24, 45, 15), (24, 35, 14), (24, 27, 11)], seed=11)
    wood_limb(c, [(20, 49, 5), (17, 55, 4), (15, 59, 4)], seed=15)
    wood_limb(c, [(28, 49, 5), (31, 55, 4), (33, 59, 4)], seed=19)

    c.R(11, 54, 5, 4, "moss", 0)
    moss_cushion(c, 9, 54, 7, 5, bright=True)
    c.R(20, 53, 8, 5, "moss", 0)
    moss_cushion(c, 19, 54, 9, 5, bright=True)
    c.R(32, 54, 5, 4, "moss", 0)
    moss_cushion(c, 33, 55, 7, 4, bright=False)

    # 2. Organic swollen 3D burl knots (혹줄기) protruding asynchronously from the ancient trunk
    c.R(16, 30, 16, 4, "bark", 0)
    burl_knot(c, 16, 38, 4, 3, sun_left=True)
    burl_knot(c, 31, 37, 4, 3, sun_left=False)
    burl_knot(c, 23, 42, 5, 3, sun_left=True)
    burl_knot(c, 17, 47, 4, 3, sun_left=True)
    burl_knot(c, 30, 46, 4, 3, sun_left=False)
    moss_cushion(c, 13, 33, 5, 3, bright=True)
    shelf_fungus(c, 28, 41, 6, 3)

    # 3. Heavy gnarled primary boughs + dense staggered 9-lobe 3/4 ancient oak canopy (x=2..46, y=2..34)
    wood_limb(c, [(18, 31, 5), (11, 26, 4), (6, 23, 3)], seed=23)
    wood_limb(c, [(30, 31, 5), (37, 26, 4), (41, 23, 3)], seed=27)

    oak_lobe(c, 16, 11, 16, 12, bright_crown=False, deep_base=True, variant=1)
    oak_lobe(c, 2, 16, 15, 13, bright_crown=True, deep_base=True, variant=0)
    oak_lobe(c, 31, 18, 15, 13, bright_crown=False, deep_base=True, variant=2)
    oak_lobe(c, 5, 8, 15, 12, bright_crown=True, deep_base=True, variant=2)
    oak_lobe(c, 28, 9, 15, 12, bright_crown=True, deep_base=True, variant=1)

    pad(c, 15, 17, 7, 5, "foliage", 0, notch=3)
    pad(c, 26, 18, 7, 5, "foliage", 0, notch=3)
    c.R(18, 19, 3, 2, "bark", 2)
    c.R(28, 20, 3, 2, "bark", 1)

    oak_lobe(c, 9, 20, 15, 12, bright_crown=True, deep_base=True, variant=1)
    oak_lobe(c, 23, 21, 15, 12, bright_crown=True, deep_base=True, variant=0)
    oak_lobe(c, 15, 9, 17, 13, bright_crown=True, deep_base=False, variant=0)
    oak_lobe(c, 13, 2, 19, 11, bright_crown=True, deep_base=False, variant=2)

    for py in range(3, 14):
        for px in range(15, 30):
            g = c.get(px, py)
            if g and g[0] == "foliage" and g[1] >= 3:
                _, nt = tex_cluster(px, py, "foliage", g[1], s=41, scale=3, amt=0.26)
                c.P(px, py, "foliage", max(2, min(5, nt)))

    c.foot_shadow(7, 60, 35, h=2, mat="foliage", t=0)
    clean_single_speckles(c)
    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for sprite_id, fn in (
        ("bd-eco-tree-leaning-brook", build_leaning_brook),
        ("bd-eco-tree-lightning-snag", build_lightning_snag),
        ("bd-eco-tree-dead-mossy", build_dead_mossy),
        ("bd-eco-tree-burl-ancient", build_burl_ancient),
    ):
        canvas = fn()
        canvas.save(OUT_DIR / f"{sprite_id}.png")
        print(f"Generated {sprite_id}.png ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
