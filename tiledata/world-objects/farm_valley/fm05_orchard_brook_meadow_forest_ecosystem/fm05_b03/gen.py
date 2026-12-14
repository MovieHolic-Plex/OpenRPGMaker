#!/usr/bin/env python3
"""fm05_b03 generator: Harvest Maple, Butter Ginkgo, White Birch, Orchard Sapling, Raspberry Ripe Bush."""
from __future__ import annotations

import math
import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, h32  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/farm-valley.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"
TARGETS = (
    "fm-w05-tree-harvest-maple",
    "fm-w05-tree-butter-ginkgo",
    "fm-w05-tree-white-birch",
    "fm-w05-tree-orchard-sapling",
    "fm-w05-bush-raspberry-ripe",
)


def stamp_pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int) -> None:
    """Paint a stepped 2-6px chunky leaf, drift, or moss cluster."""
    w, h = max(2, int(w)), max(2, int(h))
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3 and dy in (0, h - 1) and dx in (0, w - 1):
                continue
            c.P(x + dx, y + dy, mat, t)


def thick_limb(
    c: MaterialCanvas,
    pts: list[tuple[float, float, int]],
    mat_lit: str = "cedar",
    mat_mid: str = "wood",
    mat_shd: str = "darkwood",
    *,
    lit_t: int = 5,
    mid_t: int = 3,
    shd_t: int = 1,
    horiz: bool = False,
) -> None:
    """Sculpt a curved 2-6px 3D trunk, root, or bough with 45-deg top-left lighting."""
    for idx in range(len(pts) - 1):
        x0, y0, w0 = pts[idx]
        x1, y1, w1 = pts[idx + 1]
        steps = max(int(math.hypot(x1 - x0, y1 - y0) * 2.2), 1)
        for k in range(steps + 1):
            u = k / steps
            cx, cy = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
            w = max(2, int(round(w0 + (w1 - w0) * u)))
            half = w // 2
            for o in range(-half, -half + w):
                px = int(round(cx)) + (0 if horiz else o)
                py = int(round(cy)) + (o if horiz else 0)
                frac = (o + half) / max(1, w - 1)
                if frac <= 0.30:
                    c.P(px, py, mat_lit, lit_t)
                elif frac <= 0.68:
                    c.P(px, py, mat_mid, mid_t)
                else:
                    c.P(px, py, mat_shd, shd_t)


def sculpt_tuft_lobe(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    *,
    main_mat: str = "foliage",
    sec_mat: str = "green",
    accent_mat: str | None = None,
    top_t: int = 5,
    mid_t: int = 3,
    shd_t: int = 1,
    seed: int = 1,
) -> None:
    """Sculpt one distinct 3D Keyaki leaf-tuft lobe with serrated tabs & 45-deg top-left light."""
    mask: set[tuple[int, int]] = set()
    for row in range(-ry + 1, ry):
        ny = row / max(1.0, float(ry))
        span = int(round(rx * math.sqrt(max(0.0, 1.0 - ny * ny * 0.90))))
        if span < 2:
            continue
        band = (row + ry) // 2
        jl = (h32(band, 1, seed) % 3) - 1
        jr = (h32(band, 2, seed) % 3) - 1
        for x in range(cx - span + jl, cx + span + jr + 1):
            mask.add((x, cy + row))

    n_tabs = max(6, (rx + ry) // 2 + 2)
    for k in range(n_tabs):
        ang = (k / n_tabs) * math.tau + (h32(k, 3, seed) % 5 - 2) * 0.07
        tx = int(round(cx + math.cos(ang) * (rx - 0.4)))
        ty = int(round(cy + math.sin(ang) * (ry - 0.4)))
        tw, th = 3 + (h32(k, 4, seed) % 3), 2 + (h32(k, 5, seed) % 2)
        for dy in range(th):
            for dx in range(tw):
                if tw >= 4 and th >= 3 and dy in (0, th - 1) and dx in (0, tw - 1):
                    continue
                mask.add((tx - tw // 2 + dx, ty - th // 2 + dy))

    cast_mats = {"foliage", "green", "moss", "lawn", "maple", "red", "orange", "yellow", "straw"}
    for (x, y) in mask:
        for ox, oy in ((0, 1), (0, 2), (1, 1), (2, 1), (-1, 1)):
            qx, qy = x + ox, y + oy
            if (qx, qy) not in mask and c.on(qx, qy):
                g = c.get(qx, qy)
                if g and g[0] in cast_mats:
                    c.P(qx, qy, g[0], min(g[1], max(0, shd_t - 1)))

    n_main, n_sec = c.ramp_len(main_mat), c.ramp_len(sec_mat)
    for (x, y) in sorted(mask, key=lambda p: (p[1], p[0])):
        nx = (x - cx) / max(1.0, float(rx))
        ny = (y - cy) / max(1.0, float(ry))
        bx, by = x // 3, y // 2
        cj = ((h32(bx, by, seed + 17) % 3) - 1) * 0.14
        lit = -0.54 * nx - 0.80 * ny + cj
        use_sec = h32(bx, by, seed + 31) % 3 == 0
        mat = sec_mat if use_sec else main_mat
        rmax = (n_sec if use_sec else n_main) - 1
        if ny > 0.52 or lit < -0.44:
            t = min(rmax, shd_t)
        elif lit < -0.08:
            t = min(rmax, max(shd_t, mid_t - 1))
        elif lit < 0.34:
            t = min(rmax, mid_t)
        else:
            t = min(rmax, max(mid_t, top_t - 1))
        c.P(x, y, mat, max(0, t))

    fan_offsets = [
        (-rx // 2, -ry // 2, 4, 2, top_t, accent_mat or main_mat),
        (-2, -ry + 2, 4, 2, top_t, sec_mat),
        (2, -ry // 2 + 1, 3, 2, max(mid_t, top_t - 1), main_mat),
        (-rx // 2 + 1, 0, 4, 2, min(n_main - 1, mid_t + 1), main_mat),
    ]
    for ox, oy, fw, fh, ft, fmat in fan_offsets:
        rmax = c.ramp_len(fmat) - 1
        tone = max(1, min(rmax, ft))
        fx, fy = cx + ox, cy + oy
        for dy in range(fh):
            for dx in range(fw):
                if (fx + dx, fy + dy) in mask:
                    c.P(fx + dx, fy + dy, fmat, tone)


def cleanup_confetti_and_selout(c: MaterialCanvas) -> None:
    """Merge isolated 1px speckles, then apply 45-deg top-left Derek Yu v3.1 sel-out."""
    for _ in range(2):
        snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
        for y in range(c.h):
            for x in range(c.w):
                cur = snap[y][x]
                if cur is None or cur[0] == "ink":
                    continue
                orth = [
                    snap[y + dy][x + dx]
                    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
                    if 0 <= x + dx < c.w and 0 <= y + dy < c.h and snap[y + dy][x + dx] is not None
                ]
                if len(orth) >= 3 and cur not in orth:
                    best = max(sorted(set(orth)), key=orth.count)
                    c.P(x, y, best[0], best[1])

    snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
    foliage_mats = {"foliage", "green", "moss", "lawn", "maple", "red", "orange", "yellow", "straw"}
    for y in range(c.h):
        for x in range(c.w):
            cell = snap[y][x]
            if cell is None or cell[0] == "ink":
                continue
            mat, tone = cell
            up_e = y == 0 or snap[y - 1][x] is None
            dn_e = y == c.h - 1 or snap[y + 1][x] is None
            lf_e = x == 0 or snap[y][x - 1] is None
            rt_e = x == c.w - 1 or snap[y][x + 1] is None
            if not (up_e or dn_e or lf_e or rt_e):
                continue
            if mat in foliage_mats:
                if dn_e or (rt_e and not up_e):
                    c.P(x, y, mat, min(tone, 0 if (dn_e and rt_e) else 1))
                elif up_e or lf_e:
                    floor_t = 3 if (x < c.w * 0.65 and y < c.h * 0.45) else 2
                    c.P(x, y, mat, max(tone, min(c.ramp_len(mat) - 2, floor_t)))
            else:
                if dn_e:
                    c.P(x, y, mat, min(tone, 0 if y >= c.h - 6 else 1))
                elif rt_e and not up_e:
                    c.P(x, y, mat, min(tone, 1))
                elif lf_e and not up_e:
                    c.P(x, y, mat, max(tone, 2))


def build_tree_harvest_maple(ramps: PaletteRamps) -> MaterialCanvas:
    """fm-w05-tree-harvest-maple (48x64): Warm 3/4 autumn scarlet-and-amber maple tree with leaf drift at base."""
    c = MaterialCanvas(48, 64, ramps)

    # 1. Dark warm maple trunk, visible upper fork & autumn leaf drift at base
    thick_limb(c, [(23, 56, 10), (23, 44, 8), (23, 34, 7)], "wood", "wood", "darkwood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(21, 36, 4), (13, 28, 3)], "cedar", "wood", "darkwood", lit_t=5, mid_t=3, shd_t=1, horiz=True)
    thick_limb(c, [(25, 36, 4), (34, 29, 3)], "wood", "darkwood", "darkwood", lit_t=4, mid_t=2, shd_t=0, horiz=True)
    thick_limb(c, [(20, 50, 4), (14, 57, 3)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1)
    thick_limb(c, [(26, 50, 4), (32, 57, 3)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=2, shd_t=0)

    # Grass & scarlet-amber fallen maple leaf drift around roots
    stamp_pad(c, 9, 55, 29, 5, "moss", 2)
    for lx, ly, lw, lmat, lt in (
        (10, 56, 5, "maple", 4),
        (15, 57, 5, "orange", 4),
        (25, 57, 6, "maple", 3),
        (31, 56, 5, "yellow", 4),
        (20, 58, 5, "red", 3),
    ):
        stamp_pad(c, lx, ly, lw, 2, lmat, lt)

    # 2. Fiery multi-tiered scarlet, crimson, and amber-gold autumn maple canopy (y=3..41)
    sculpt_tuft_lobe(c, 12, 29, 9, 6, main_mat="maple", sec_mat="red", accent_mat="orange", top_t=5, mid_t=3, shd_t=1, seed=11)
    sculpt_tuft_lobe(c, 35, 30, 9, 6, main_mat="maple", sec_mat="maple", top_t=4, mid_t=2, shd_t=0, seed=12)
    sculpt_tuft_lobe(c, 23, 33, 10, 6, main_mat="maple", sec_mat="red", accent_mat="orange", top_t=5, mid_t=3, shd_t=1, seed=13)

    sculpt_tuft_lobe(c, 14, 19, 10, 7, main_mat="orange", sec_mat="maple", accent_mat="yellow", top_t=5, mid_t=4, shd_t=1, seed=14)
    sculpt_tuft_lobe(c, 33, 20, 10, 7, main_mat="maple", sec_mat="red", accent_mat="orange", top_t=5, mid_t=3, shd_t=1, seed=15)
    sculpt_tuft_lobe(c, 24, 21, 11, 7, main_mat="maple", sec_mat="orange", accent_mat="yellow", top_t=5, mid_t=4, shd_t=1, seed=16)

    sculpt_tuft_lobe(c, 19, 11, 9, 6, main_mat="orange", sec_mat="yellow", accent_mat="yellow", top_t=5, mid_t=4, shd_t=2, seed=17)
    sculpt_tuft_lobe(c, 29, 12, 9, 6, main_mat="maple", sec_mat="orange", top_t=5, mid_t=3, shd_t=1, seed=18)

    cleanup_confetti_and_selout(c)
    c.foot_shadow(10, 59, 28, h=2, mat="ink", t=0)
    return c


def build_tree_butter_ginkgo(ramps: PaletteRamps) -> MaterialCanvas:
    """fm-w05-tree-butter-ginkgo (48x64): Bright 3/4 yellow ginkgo crown over sturdy pale-brown trunk."""
    c = MaterialCanvas(48, 64, ramps)

    # 1. Sturdy pale-brown cedar/straw trunk & golden fan-leaf carpet at base
    for y in range(36, 58):
        u = (y - 36) / 21.0
        w = int(round(7 + 4 * (u * u)))
        xl = 23 - w // 2
        for dx in range(w):
            fx = dx / max(1, w - 1)
            if fx < 0.30:
                c.P(xl + dx, y, "cedar", 6 if fx < 0.16 else 5)
            elif fx < 0.65:
                c.P(xl + dx, y, "cedar", 4 if (y // 4 + dx) % 2 == 0 else 3)
            else:
                c.P(xl + dx, y, "wood", 2)
    thick_limb(c, [(20, 51, 4), (15, 57, 3)], "cedar", "cedar", "wood", lit_t=5, mid_t=4, shd_t=2)
    thick_limb(c, [(26, 51, 4), (31, 57, 3)], "cedar", "wood", "wood", lit_t=4, mid_t=3, shd_t=1)

    stamp_pad(c, 11, 56, 26, 4, "green", 3)
    for gx, gy, gw, gt in ((12, 56, 6, 4), (19, 57, 6, 5), (27, 56, 7, 4)):
        stamp_pad(c, gx, gy, gw, 2, "yellow", gt)

    # 2. Ascending flame/fan-shaped golden ginkgo tiers (distinct tall spire-fan silhouette y=2..42!)
    sculpt_tuft_lobe(c, 13, 33, 8, 6, main_mat="yellow", sec_mat="orange", accent_mat="straw", top_t=5, mid_t=3, shd_t=1, seed=21)
    sculpt_tuft_lobe(c, 34, 34, 8, 6, main_mat="yellow", sec_mat="orange", top_t=4, mid_t=2, shd_t=1, seed=22)
    sculpt_tuft_lobe(c, 23, 35, 9, 6, main_mat="yellow", sec_mat="straw", top_t=5, mid_t=3, shd_t=1, seed=23)

    sculpt_tuft_lobe(c, 15, 23, 9, 6, main_mat="yellow", sec_mat="straw", accent_mat="yellow", top_t=5, mid_t=4, shd_t=1, seed=24)
    sculpt_tuft_lobe(c, 32, 24, 9, 6, main_mat="yellow", sec_mat="orange", top_t=4, mid_t=3, shd_t=1, seed=25)
    sculpt_tuft_lobe(c, 24, 24, 10, 6, main_mat="yellow", sec_mat="straw", top_t=5, mid_t=4, shd_t=2, seed=26)

    sculpt_tuft_lobe(c, 18, 14, 8, 6, main_mat="yellow", sec_mat="yellow", top_t=5, mid_t=4, shd_t=2, seed=27)
    sculpt_tuft_lobe(c, 29, 15, 8, 6, main_mat="yellow", sec_mat="orange", top_t=5, mid_t=3, shd_t=1, seed=28)
    sculpt_tuft_lobe(c, 23, 7, 7, 5, main_mat="yellow", sec_mat="straw", top_t=5, mid_t=4, shd_t=2, seed=29)

    cleanup_confetti_and_selout(c)
    c.foot_shadow(11, 59, 26, h=2, mat="ink", t=0)
    return c


def build_tree_white_birch(ramps: PaletteRamps) -> MaterialCanvas:
    """fm-w05-tree-white-birch (48x64): Clean 3/4 cream-barked birch tree with fresh green leaf shelves."""
    c = MaterialCanvas(48, 64, ramps)

    # 1. Rear shaded leaf lobe so white birch fork gleams cleanly in front
    sculpt_tuft_lobe(c, 24, 24, 11, 7, main_mat="foliage", sec_mat="green", top_t=3, mid_t=2, shd_t=0, seed=31)

    # 2. Slender cream-and-coolwhite birch trunk + delicate upper twin fork + dark horizontal lenticels!
    for y in range(28, 58):
        u = (y - 28) / 29.0
        xc = 23 + int(round(math.sin(u * 2.2) * 0.8))
        w = 6 if y < 46 else (7 if y < 53 else 9)
        xl = xc - w // 2
        for dx in range(w):
            fx = dx / max(1, w - 1)
            if fx < 0.34:
                c.P(xl + dx, y, "coolwhite" if (y // 3) % 2 == 0 else "cream", 5 if fx < 0.18 else 6)
            elif fx < 0.70:
                c.P(xl + dx, y, "cream", 4)
            else:
                c.P(xl + dx, y, "stone", 2 if fx < 0.88 else 1)

    # Peeking white birch limbs reaching into airy leaf shelves
    thick_limb(c, [(22, 33, 3), (15, 25, 3), (12, 21, 2)], "cream", "cream", "stone", lit_t=6, mid_t=4, shd_t=2)
    thick_limb(c, [(25, 31, 3), (32, 24, 3), (35, 20, 2)], "cream", "cream", "stone", lit_t=5, mid_t=3, shd_t=2)

    # Signature dark birch bark lenticel notches & basal dark bark triangle
    for lx, ly, lw in ((21, 35, 3), (24, 39, 3), (20, 43, 3), (23, 47, 3), (21, 51, 3)):
        c.R(lx, ly, lw, 1, "darkwood", 2)
        c.R(lx + 1, ly + 1, 2, 1, "stone", 1)
    c.R(21, 54, 5, 4, "darkwood", 1)

    stamp_pad(c, 13, 56, 21, 4, "green", 3)
    c.R(16, 57, 3, 2, "yellow", 5)

    # 3. Airy stepped spring-green birch leaf shelves (leaving glimpses of white fork at y=24..34!)
    sculpt_tuft_lobe(c, 12, 27, 8, 5, main_mat="green", sec_mat="moss", accent_mat="foliage", top_t=5, mid_t=4, shd_t=1, seed=32)
    sculpt_tuft_lobe(c, 35, 28, 8, 5, main_mat="green", sec_mat="foliage", top_t=4, mid_t=3, shd_t=1, seed=33)

    sculpt_tuft_lobe(c, 15, 18, 10, 6, main_mat="green", sec_mat="moss", top_t=5, mid_t=4, shd_t=1, seed=34)
    sculpt_tuft_lobe(c, 32, 19, 10, 6, main_mat="green", sec_mat="foliage", top_t=5, mid_t=3, shd_t=1, seed=35)
    sculpt_tuft_lobe(c, 24, 16, 10, 6, main_mat="green", sec_mat="moss", top_t=5, mid_t=4, shd_t=1, seed=36)

    sculpt_tuft_lobe(c, 20, 9, 8, 5, main_mat="moss", sec_mat="green", top_t=5, mid_t=4, shd_t=2, seed=37)
    sculpt_tuft_lobe(c, 28, 10, 8, 5, main_mat="green", sec_mat="foliage", top_t=5, mid_t=3, shd_t=1, seed=38)

    cleanup_confetti_and_selout(c)
    c.foot_shadow(13, 59, 21, h=2, mat="ink", t=0)
    return c


def build_tree_orchard_sapling(ramps: PaletteRamps) -> MaterialCanvas:
    """fm-w05-tree-orchard-sapling (32x48): Young 3/4 staked fruit sapling with fresh green leaves and support stick."""
    c = MaterialCanvas(32, 48, ramps)

    # 1. Mulched 3/4 orchard planting ring & lush grass rim at base (x=6..25, y=38..43)
    stamp_pad(c, 6, 39, 20, 5, "green", 3)
    stamp_pad(c, 8, 39, 16, 4, "soil", 3)
    c.R(10, 40, 12, 2, "soil", 2)
    c.R(7, 41, 4, 2, "moss", 4)
    c.R(21, 41, 4, 2, "foliage", 4)

    # 2. Sturdy 3px wooden support stake (right: x=19..21) + young slender cedar sapling stem (left: x=12..14)
    c.box3(19, 19, 3, 2, 22, "wood", tt=5, ft=3, grain=False)
    thick_limb(c, [(13, 41, 3), (13, 31, 3), (14, 21, 3)], "cedar", "cedar", "wood", lit_t=5, mid_t=4, shd_t=2)
    thick_limb(c, [(13, 24, 2), (9, 19, 2)], "cedar", "wood", "wood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(15, 23, 2), (18, 18, 2)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1)

    # Chunky 2px straw twine tie binding sapling to support stake!
    c.R(12, 29, 10, 2, "straw", 4)
    c.HL(12, 30, 10, "straw", 2)

    # 3. Fresh vibrant spring-green young leaf crown (y=5..23, x=5..26) + 2 budding blossoms
    sculpt_tuft_lobe(c, 10, 18, 6, 4, main_mat="green", sec_mat="foliage", accent_mat="lawn", top_t=5, mid_t=3, shd_t=1, seed=41)
    sculpt_tuft_lobe(c, 21, 18, 6, 4, main_mat="foliage", sec_mat="green", top_t=4, mid_t=3, shd_t=1, seed=42)
    sculpt_tuft_lobe(c, 15, 13, 8, 5, main_mat="green", sec_mat="foliage", accent_mat="moss", top_t=5, mid_t=4, shd_t=1, seed=43)
    sculpt_tuft_lobe(c, 14, 8, 6, 4, main_mat="green", sec_mat="moss", top_t=5, mid_t=4, shd_t=2, seed=44)

    cleanup_confetti_and_selout(c)

    # Two charming pink-cream blossom buds on the young fruit sapling
    c.R(9, 13, 3, 2, "pink", 4)
    c.R(9, 13, 2, 1, "cream", 6)
    c.R(18, 11, 3, 2, "pink", 4)
    c.R(18, 11, 2, 1, "cream", 5)

    c.foot_shadow(7, 43, 18, h=2, mat="ink", t=0)
    return c


def build_bush_raspberry_ripe(ramps: PaletteRamps) -> MaterialCanvas:
    """fm-w05-bush-raspberry-ripe (32x32): 3/4 plump green berry bush covered in ripe red raspberries."""
    c = MaterialCanvas(32, 32, ramps)

    # 1. Woody bramble canes peeking at bottom center
    c.R(11, 24, 10, 4, "darkwood", 1)
    thick_limb(c, [(13, 23, 3), (11, 28, 2)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1)
    thick_limb(c, [(18, 23, 3), (20, 28, 2)], "wood", "wood", "darkwood", lit_t=3, mid_t=2, shd_t=1)

    # 2. Plump 3/4 multi-lobed emerald & spring-green berry shrub (x=2..29, y=4..27)
    sculpt_tuft_lobe(c, 9, 20, 7, 5, main_mat="foliage", sec_mat="green", accent_mat="lawn", top_t=5, mid_t=3, shd_t=1, seed=51)
    sculpt_tuft_lobe(c, 22, 20, 7, 5, main_mat="foliage", sec_mat="lawn", top_t=4, mid_t=2, shd_t=0, seed=52)
    sculpt_tuft_lobe(c, 15, 22, 8, 5, main_mat="foliage", sec_mat="green", top_t=5, mid_t=3, shd_t=1, seed=53)

    sculpt_tuft_lobe(c, 11, 13, 8, 5, main_mat="green", sec_mat="foliage", accent_mat="lawn", top_t=5, mid_t=4, shd_t=1, seed=54)
    sculpt_tuft_lobe(c, 21, 14, 7, 5, main_mat="foliage", sec_mat="green", top_t=5, mid_t=3, shd_t=1, seed=55)
    sculpt_tuft_lobe(c, 15, 9, 7, 5, main_mat="green", sec_mat="foliage", accent_mat="moss", top_t=5, mid_t=4, shd_t=2, seed=56)

    cleanup_confetti_and_selout(c)

    # 3. Eight chunky 3x3 sculpted ripe red raspberry drupelet clusters!
    berries = [
        (6, 17), (10, 10), (16, 7), (21, 11),
        (14, 15), (23, 18), (11, 21), (18, 21),
    ]
    for bx, by in berries:
        c.R(bx + 1, by + 3, 2, 1, "foliage", 0)
        c.R(bx, by, 3, 3, "red", 3)
        c.R(bx, by, 2, 1, "pink", 5)
        c.R(bx + 1, by + 2, 2, 1, "red", 1)

    c.foot_shadow(6, 28, 20, h=2, mat="ink", t=0)
    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    builders = {
        "fm-w05-tree-harvest-maple": build_tree_harvest_maple,
        "fm-w05-tree-butter-ginkgo": build_tree_butter_ginkgo,
        "fm-w05-tree-white-birch": build_tree_white_birch,
        "fm-w05-tree-orchard-sapling": build_tree_orchard_sapling,
        "fm-w05-bush-raspberry-ripe": build_bush_raspberry_ripe,
    }
    for sprite_id in TARGETS:
        canvas = builders[sprite_id](ramps)
        out_path = OUT_DIR / f"{sprite_id}.png"
        canvas.save(out_path)
        print(f"Generated {out_path} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
