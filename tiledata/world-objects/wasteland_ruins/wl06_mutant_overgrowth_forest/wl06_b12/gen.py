#!/usr/bin/env python3
"""WL06 Micro-Batch 12 generator (wasteland_ruins mutant overgrowth forest).

Generates 4 sprites in 1-shot OPRN v5 + Derek Yu v3.1 craft mode:
  - wl-w06-stump-bleached-sm  (16x16, 1x1 tiles, formClass=B, decal=False)
  - wl-w06-bramble-razor-wire (48x32, 3x2 tiles, formClass=A, decal=False)
  - wl-w06-fern-mutant-giant  (32x32, 2x2 tiles, formClass=A, decal=False)
  - wl-w06-bush-rad-berry     (32x32, 2x2 tiles, formClass=A, decal=False)
"""
from __future__ import annotations

import math
from pathlib import Path
import sys

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, h32, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/wasteland-ruins.json"
OUT_DIR = (
    REPO_ROOT
    / "tiledata/world-objects/wasteland_ruins/wl06_mutant_overgrowth_forest/wl06_b12/pieces"
)


def paint_clay_mass(
    c: MaterialCanvas,
    lobes: list[tuple[float, float, float, float]],
    mat: str,
    *,
    tones: tuple[int, int, int, int, int] = (1, 2, 3, 4, 5),
    seed: int = 1,
    open_sunlit_rim: bool = True,
) -> None:
    """Sculpt overlapping multi-lobed 3D clay volumes with 3x2 clusters and sel-out."""
    pts: dict[tuple[int, int], tuple[int, float, float, float]] = {}
    all_cx = sum(lb[0] for lb in lobes) / max(1, len(lobes))
    all_cy = sum(lb[1] for lb in lobes) / max(1, len(lobes))
    for k, (cx, cy, rx, ry) in enumerate(lobes):
        for y in range(max(0, int(cy - ry - 1)), min(c.h, int(cy + ry + 2))):
            for x in range(max(0, int(cx - rx - 1)), min(c.w, int(cx + rx + 2))):
                dx = (x + 0.5 - cx) / max(0.5, rx)
                dy = (y + 0.5 - cy) / max(0.5, ry)
                wob = ((h32(x // 3, y // 3, seed + k * 13) % 100) / 100.0 - 0.5) * 0.22
                d = dx * dx + dy * dy + wob
                if d <= 1.0:
                    pts[(x, y)] = (k, dx, dy, max(0.0, d))

    t_deep, t_shd, t_mid, t_lit, t_hi = tones
    for (x, y), (k, dx, dy, d) in pts.items():
        nz = math.sqrt(max(0.0, 1.0 - min(1.0, d)))
        gx, gy = (x - all_cx) / 18.0, (y - all_cy) / 18.0
        lit = (-0.64 * dx - 0.77 * dy) * 0.64 + (-0.45 * gx - 0.55 * gy) * 0.36 + nz * 0.28
        cl = ((h32(x // 3, y // 2, seed + 71 + k * 7) % 100) / 100.0 - 0.5) * 0.42
        v = lit + cl
        t = t_hi if v > 0.58 else (t_lit if v > 0.18 else (t_mid if v > -0.18 else (t_shd if v > -0.50 else t_deep)))
        c.P(x, y, mat, t)

    for (x, y), (k, dx, dy, _d) in pts.items():
        for ox, oy in ((0, -1), (-1, 0), (1, 0), (0, 1)):
            nb = pts.get((x + ox, y + oy))
            if nb is not None and nb[0] < k and (dy > 0.15 or dx > 0.25):
                g = c.get(x + ox, y + oy)
                if g is not None and g[0] == mat:
                    c.P(x + ox, y + oy, mat, max(t_deep, g[1] - 2))

    for (x, y) in pts:
        up_out, dn_out = (x, y - 1) not in pts, (x, y + 1) not in pts
        lf_out, rt_out = (x - 1, y) not in pts, (x + 1, y) not in pts
        if not (up_out or dn_out or lf_out or rt_out):
            continue
        sun_side = (x - all_cx) + (y - all_cy) < -0.5 and not dn_out
        if dn_out or (rt_out and not up_out):
            c.P(x, y, mat, t_deep if dn_out else t_shd)
        elif not open_sunlit_rim and (lf_out or up_out):
            c.P(x, y, mat, t_shd)
        elif sun_side:
            g = c.get(x, y)
            if g is not None:
                c.P(x, y, mat, max(t_mid, min(t_lit, g[1])))


def paint_thick_arc(
    c: MaterialCanvas,
    pts: list[tuple[float, float]],
    width: float,
    mat: str,
    *,
    t_lit: int,
    t_mid: int,
    t_shd: int,
    taper: float = 0.22,
) -> None:
    """Paint a chunky (>=2-5px) curved limb, root, or stalk with 45-deg top-left lighting."""
    half = width * 0.5
    for idx in range(len(pts) - 1):
        x0, y0 = pts[idx]
        x1, y1 = pts[idx + 1]
        steps = max(2, int(math.hypot(x1 - x0, y1 - y0) * 2.4))
        for s in range(steps + 1):
            u = s / steps
            cx, cy = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
            r = max(1.05, half * (1.0 - taper * (idx + u) / max(1, len(pts) - 1)))
            ir = int(math.ceil(r + 1))
            for dy in range(-ir, ir + 1):
                for dx in range(-ir, ir + 1):
                    if dx * dx + dy * dy <= r * r:
                        bias = -0.65 * dx - 0.75 * dy
                        t = t_lit if bias > 0.30 else (t_mid if bias > -0.34 else t_shd)
                        c.P(int(round(cx + dx)), int(round(cy + dy)), mat, t)


def paint_wire_coil(
    c: MaterialCanvas,
    pts: list[tuple[float, float]],
    *,
    width: float = 2.4,
    seed: int = 17,
) -> None:
    """Paint a chunky 2-3px coiled steel razor-wire ribbon with contiguous rust patches and 2x2 barbs."""
    half = width * 0.5
    barbs: list[tuple[int, int]] = []
    for idx in range(len(pts) - 1):
        x0, y0 = pts[idx]
        x1, y1 = pts[idx + 1]
        steps = max(3, int(math.hypot(x1 - x0, y1 - y0) * 2.4))
        for s in range(steps + 1):
            u = s / steps
            cx, cy = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
            if idx == 1 and s == steps // 2:
                barbs.append((int(round(cx)), int(round(cy))))
            ir = int(math.ceil(half + 1))
            for dy in range(-ir, ir + 1):
                for dx in range(-ir, ir + 1):
                    if dx * dx + dy * dy <= half * half:
                        px, py = int(round(cx + dx)), int(round(cy + dy))
                        bias = -0.65 * dx - 0.75 * dy
                        rusted = (h32(px // 6, py // 5, seed) % 3) == 0
                        mat = "aka" if rusted else "steel"
                        t = (5 if rusted else 6) if bias > 0.30 else (3 if bias > -0.32 else 1)
                        c.P(px, py, mat, t)
    for bx, by in barbs:
        c.R(bx - 1, by - 1, 2, 2, "steel", 5)
        c.P(bx - 1, by - 1, "steel", 6)
        c.P(bx, by, "aka", 4)


def build_stump_bleached_sm(ramps: PaletteRamps) -> MaterialCanvas:
    """wl-w06-stump-bleached-sm (16x16): Sun-bleached 3/4 bone-grey wood stump with dark root crevices."""
    c = MaterialCanvas(16, 16, ramps)

    # Solid bleached trunk core & splayed chunky 3/4 root toes (zero interior pinholes)
    for y in range(6, 13):
        x0 = 3 if y < 10 else (2 if y == 10 else 1)
        x1 = 12 if y < 10 else (13 if y == 10 else 14)
        for x in range(x0, x1 + 1):
            t = 5 if x <= 4 else (4 if x <= 8 else (3 if x <= 10 else 1))
            c.P(x, y, "cedar" if x <= 10 else "wood", t)
    c.R(6, 13, 4, 1, "cedar", 3)

    paint_thick_arc(c, [(5, 9), (3, 11), (1, 12)], 2.8, "cedar", t_lit=5, t_mid=4, t_shd=2, taper=0.12)
    paint_thick_arc(c, [(10, 9), (12, 11), (14, 12)], 2.8, "cedar", t_lit=4, t_mid=2, t_shd=0, taper=0.12)
    paint_thick_arc(c, [(8, 9), (8, 12), (7, 13)], 3.0, "cedar", t_lit=5, t_mid=3, t_shd=1, taper=0.10)

    # Deep 2px dark root crevices separating the 3 root buttresses
    c.R(5, 9, 2, 4, "darkwood", 1)
    c.VL(6, 10, 3, "darkwood", 0)
    c.R(10, 9, 2, 4, "darkwood", 0)

    # Clear 3/4 elliptical sun-bleached cut top plane (y=2..6, ~42% height, open sunlit top-left rim)
    for y, x0, x1 in ((2, 4, 11), (3, 3, 12), (4, 3, 12), (5, 3, 12), (6, 4, 11)):
        for x in range(x0, x1 + 1):
            if y == 2:
                c.P(x, y, "cedar", 5 if x <= 7 else 4)
            elif y == 6:
                c.P(x, y, "cedar", 6 if 5 <= x <= 9 else 5)
            else:
                c.P(x, y, "cedar", 6 if (x + y) <= 10 else 5)
    c.HL(5, 6, 4, "cream", 5)  # crisp 1px front bevel highlight

    # Heartwood growth ring + radial split crack + 1px under-lip crease
    c.R(6, 4, 4, 2, "cedar", 4)
    c.R(7, 4, 2, 1, "wood", 3)
    c.P(9, 5, "wood", 2)
    c.HL(4, 7, 5, "cedar", 3)
    c.HL(9, 7, 3, "wood", 1)

    # Small hardy moss cushion on left root pocket + grounded 2px contact shadow
    c.R(2, 9, 3, 2, "midori", 4)
    c.P(2, 9, "midori", 5)
    c.P(4, 10, "midori", 2)
    c.HL(1, 13, 4, "wood", 1)
    c.HL(10, 13, 5, "darkwood", 0)
    c.foot_shadow(2, 13, 12, h=2, mat="ink", t=0)
    return c


def build_bramble_razor_wire(ramps: PaletteRamps) -> MaterialCanvas:
    """wl-w06-bramble-razor-wire (48x32): Chunky 3/4 olive-green thorn thicket woven through rusted coiled steel wire."""
    c = MaterialCanvas(48, 32, ramps)

    # Back coiled razor-wire arches & tilted rusted steel fence stakes (with clear 3/4 top caps)
    paint_wire_coil(c, [(4, 16), (9, 8), (17, 7), (22, 14)], width=2.3, seed=11)
    paint_wire_coil(c, [(25, 13), (31, 6), (39, 7), (44, 15)], width=2.3, seed=23)
    for sx, sy, sh in ((12, 4, 22), (35, 5, 21)):
        c.R(sx, sy, 3, sh, "steel", 3)
        c.VL(sx, sy, sh, "steel", 5)
        c.VL(sx + 2, sy, sh, "steel", 1)
        c.R(sx, sy + 5, 2, 4, "aka", 4)
        c.R(sx + 1, sy + 11, 2, 4, "aka", 2)
        c.HL(sx, sy, 3, "steel", 6)

    # Deep base & background scrub shadow mass (seals bottom silhouette cleanly into foot_shadow)
    c.R(9, 22, 30, 5, "darkwood", 1)
    paint_clay_mass(
        c,
        [(10, 18, 7.2, 5.8), (23, 16, 8.8, 6.6), (37, 18, 7.2, 5.8)],
        "moss",
        tones=(0, 1, 2, 3, 4),
        seed=31,
    )

    # Gnarled thorny woody boughs weaving under & out of the thicket
    paint_thick_arc(c, [(9, 25), (4, 22), (2, 19)], 2.8, "wood", t_lit=4, t_mid=3, t_shd=1)
    paint_thick_arc(c, [(15, 25), (24, 23), (33, 25)], 3.2, "wood", t_lit=4, t_mid=2, t_shd=0)
    paint_thick_arc(c, [(39, 25), (43, 22), (45, 19)], 2.8, "wood", t_lit=4, t_mid=2, t_shd=0)

    # Main 8-lobe 3/4 olive-green mutant thorn thicket
    paint_clay_mass(
        c,
        [
            (15, 12, 7.2, 5.4),
            (25, 11, 7.8, 5.8),
            (33, 13, 6.8, 5.2),
            (8, 19, 6.4, 5.2),
            (40, 19, 6.2, 5.0),
            (15, 21, 7.5, 5.5),
            (25, 21, 8.2, 5.6),
            (34, 21, 7.0, 5.4),
        ],
        "midori",
        tones=(1, 2, 3, 5, 6),
        seed=47,
    )
    for lx, ly in ((11, 9), (20, 8), (11, 16), (21, 15)):
        c.R(lx, ly, 4, 2, "lawn", 4)
        c.HL(lx, ly, 3, "midori", 6)

    # Front concertina razor-wire coils woven OVER and THROUGH the front bramble lobes
    paint_wire_coil(c, [(5, 23), (10, 14), (17, 15), (20, 24)], width=2.4, seed=59)
    paint_wire_coil(c, [(19, 23), (25, 13), (32, 14), (34, 25)], width=2.4, seed=71)
    paint_wire_coil(c, [(33, 23), (38, 14), (43, 16), (45, 23)], width=2.4, seed=83)

    # Overlapping front bramble clusters partially swallowing wire transitions + chunky 2x2 pale thorns
    paint_clay_mass(c, [(19, 22, 4.4, 3.4), (33, 22, 4.2, 3.2)], "midori", tones=(0, 1, 3, 4, 5), seed=97)
    for tx, ty in ((3, 18), (13, 18), (23, 18), (29, 20), (41, 15), (44, 18)):
        c.R(tx, ty, 2, 2, "yellow", 4)
        c.P(tx, ty, "yellow", 5)

    c.foot_shadow(5, 26, 38, h=2, mat="ink", t=0)
    c.foot_shadow(8, 28, 32, h=2, mat="ink", t=0)
    return c


def paint_fern_frond(
    c: MaterialCanvas,
    pts: list[tuple[float, float]],
    rx0: float,
    ry0: float,
    mat: str,
    *,
    tones: tuple[int, int, int, int, int],
    rib_mat: str,
    rib_lit: int,
    seed: int,
) -> None:
    """Sculpt a curved 3/4 fleshy fern frond from overlapping pinnae clay lobes + subtle midrib."""
    lobes: list[tuple[float, float, float, float]] = []
    for k, (px, py) in enumerate(pts):
        fade = 1.0 - 0.34 * (k / max(1, len(pts) - 1))
        lobes.append((px, py, rx0 * fade, ry0 * fade))
    paint_clay_mass(c, lobes, mat, tones=tones, seed=seed)
    paint_thick_arc(c, pts, 2.0, rib_mat, t_lit=rib_lit, t_mid=max(1, rib_lit - 1), t_shd=max(0, rib_lit - 3), taper=0.28)


def paint_fiddlehead(c: MaterialCanvas, sx: int, sy: int, hx: int, hy: int, *, flip: bool = False) -> None:
    """Paint a chunky 2-3px lime stalk topped with a rounded 5x5 coiled mutant fiddlehead spiral."""
    paint_thick_arc(
        c,
        [(sx, sy), ((sx + hx) * 0.5 + (-1 if flip else 1), (sy + hy) * 0.5), (hx, hy + 2)],
        2.5,
        "green",
        t_lit=5,
        t_mid=3,
        t_shd=1,
    )
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            if abs(dx) == 2 and abs(dy) == 2:
                continue
            t = 5 if (dx + dy) <= -1 else (4 if (dx + dy) <= 1 else 2)
            c.P(hx + dx, hy + dy, "green" if t >= 4 else "foliage", t)
    c.HL(hx - 1, hy - 2, 2, "foliage", 6)
    cx_in = hx + (0 if flip else -1)
    c.R(cx_in, hy - 1, 2, 2, "foliage", 1)
    c.P(cx_in + (1 if flip else 0), hy, "green", 5)


def build_fern_mutant_giant(ramps: PaletteRamps) -> MaterialCanvas:
    """wl-w06-fern-mutant-giant (32x32): Broad 3/4 fleshy teal-and-lime mutant fern rosette with curled fiddlehead shoots."""
    c = MaterialCanvas(32, 32, ramps)

    # Solid damp mossy rhizome base mound (seals center-bottom silhouette cleanly)
    paint_clay_mass(c, [(12, 23, 6.2, 3.8), (19, 23, 6.2, 3.8)], "soil", tones=(0, 1, 2, 3, 4), seed=12)

    # Back-tier broad fleshy teal fronds arching up-left, up-center, and up-right
    paint_fern_frond(c, [(14, 16), (10, 11), (6, 7)], 4.8, 3.6, "teal", tones=(0, 1, 2, 4, 5), rib_mat="foliage", rib_lit=5, seed=21)
    paint_fern_frond(c, [(16, 15), (16, 10), (16, 6)], 4.6, 3.4, "teal", tones=(0, 1, 3, 4, 5), rib_mat="foliage", rib_lit=5, seed=29)
    paint_fern_frond(c, [(18, 16), (22, 11), (26, 8)], 4.6, 3.5, "teal", tones=(0, 1, 2, 3, 4), rib_mat="teal", rib_lit=4, seed=37)

    # Mid-tier wide lateral fleshy fronds sweeping left and right
    paint_fern_frond(c, [(13, 18), (8, 16), (3, 16)], 5.0, 3.8, "foliage", tones=(0, 2, 3, 5, 6), rib_mat="green", rib_lit=5, seed=45)
    paint_fern_frond(c, [(19, 18), (24, 17), (28, 17)], 4.8, 3.8, "foliage", tones=(0, 1, 2, 4, 5), rib_mat="foliage", rib_lit=4, seed=53)

    # Front-tier foreshortened 3/4 fleshy fronds drooping forward & down
    paint_fern_frond(c, [(14, 19), (10, 22), (7, 24)], 4.8, 3.6, "foliage", tones=(0, 2, 4, 5, 6), rib_mat="lawn", rib_lit=5, seed=61)
    paint_fern_frond(c, [(18, 19), (22, 22), (25, 24)], 4.8, 3.6, "foliage", tones=(0, 1, 3, 4, 5), rib_mat="green", rib_lit=4, seed=69)
    paint_fern_frond(c, [(16, 19), (16, 23), (16, 25)], 4.6, 3.5, "green", tones=(0, 1, 3, 4, 5), rib_mat="lawn", rib_lit=5, seed=77)

    # Deep central rosette pocket + 3 curled lime-mint fiddlehead shoots
    c.R(13, 15, 6, 4, "foliage", 0)
    paint_fiddlehead(c, 15, 16, 11, 6, flip=False)
    paint_fiddlehead(c, 17, 16, 21, 8, flip=True)
    for dy in range(4):
        for dx in range(4):
            if (dx in (0, 3)) and (dy in (0, 3)):
                continue
            c.P(14 + dx, 13 + dy, "green", 5 if dx + dy <= 2 else 3)
    c.P(15, 14, "foliage", 1)
    c.P(15, 13, "foliage", 6)

    c.foot_shadow(5, 26, 22, h=2, mat="ink", t=0)
    c.foot_shadow(8, 28, 16, h=2, mat="ink", t=0)
    return c


def paint_berry_cluster(c: MaterialCanvas, cx: int, cy: int) -> None:
    """Paint an organic rounded 3-drupe cluster of bright orange-amber mutant berries."""
    # Curved dark leaf-cup crease only underneath the rounded cluster (no rectangular halo)
    c.HL(cx - 1, cy + 3, 4, "midori", 0)
    c.P(cx + 3, cy + 2, "midori", 0)
    # Right shaded berry (2x2) + left warm berry (2x2) + top-center plump amber berry (3x2)
    c.R(cx + 1, cy + 1, 2, 2, "red", 3)
    c.P(cx + 2, cy + 2, "red", 1)
    c.R(cx - 1, cy + 1, 2, 2, "aka", 5)
    c.P(cx - 1, cy + 1, "aka", 6)
    c.P(cx, cy + 2, "red", 2)
    c.R(cx, cy, 2, 2, "aka", 6)
    c.P(cx, cy, "aka", 7)
    c.P(cx + 1, cy, "cha", 7)


def build_bush_rad_berry(ramps: PaletteRamps) -> MaterialCanvas:
    """wl-w06-bush-rad-berry (32x32): Hardy 3/4 wasteland shrub dotted with bright orange-amber mutant berry clusters."""
    c = MaterialCanvas(32, 32, ramps)

    # Small weathered 3/4 rubble stone slab & gnarled forked woody rootstock at base
    for j in range(5):
        for i in range(8):
            px, py = 19 + i, 22 + j
            if j < 2:
                _, t = tex_cluster(px, py, "stone", 4, s=15, scale=3, amt=0.3)
                c.P(px, py, "stone", 5 if j == 1 and 1 <= i <= 6 else t)
            else:
                c.P(px, py, "stone", 2 if i < 5 else 1)

    paint_thick_arc(c, [(13, 19), (12, 23), (10, 26)], 3.4, "wood", t_lit=5, t_mid=3, t_shd=1, taper=0.12)
    paint_thick_arc(c, [(17, 19), (18, 23), (20, 26)], 3.2, "wood", t_lit=4, t_mid=2, t_shd=0, taper=0.12)
    c.R(13, 21, 5, 5, "darkwood", 1)

    # Back shadow foliage cushion & 7-lobe hardy olive-sage 3/4 wasteland shrub canopy
    paint_clay_mass(c, [(8, 17, 5.8, 4.8), (16, 15, 6.8, 5.4), (24, 17, 5.8, 4.8)], "moss", tones=(0, 1, 2, 3, 4), seed=33)
    paint_clay_mass(
        c,
        [
            (12, 10, 6.6, 5.2),
            (20, 11, 6.2, 5.0),
            (7, 16, 5.8, 4.8),
            (16, 14, 6.6, 5.2),
            (24, 16, 5.6, 4.6),
            (11, 20, 6.4, 4.8),
            (20, 20, 6.2, 4.6),
        ],
        "midori",
        tones=(1, 2, 3, 5, 6),
        seed=57,
    )

    # Contiguous sunlit upper-left leaf highlights (3-4px clusters)
    c.R(8, 7, 4, 2, "midori", 6)
    c.P(9, 7, "midori", 7)
    c.R(5, 13, 3, 2, "lawn", 4)
    c.R(14, 11, 4, 2, "midori", 6)

    # Organically staggered bright orange-amber mutant berry clusters + 2 secondary 2x2 berries
    for bx, by in ((10, 9), (19, 10), (7, 15), (15, 15), (22, 17)):
        paint_berry_cluster(c, bx, by)
    for sx, sy in ((12, 19), (25, 13)):
        c.R(sx, sy, 2, 2, "aka", 6)
        c.P(sx, sy, "aka", 7)
        c.P(sx + 1, sy + 1, "red", 3)

    c.foot_shadow(5, 25, 23, h=2, mat="ink", t=0)
    c.foot_shadow(7, 27, 19, h=2, mat="ink", t=0)
    return c


def main() -> None:
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for sprite_id, builder in (
        ("wl-w06-stump-bleached-sm", build_stump_bleached_sm),
        ("wl-w06-bramble-razor-wire", build_bramble_razor_wire),
        ("wl-w06-fern-mutant-giant", build_fern_mutant_giant),
        ("wl-w06-bush-rad-berry", build_bush_rad_berry),
    ):
        canvas = builder(ramps)
        canvas.save(OUT_DIR / f"{sprite_id}.png")
        print(f"Generated {sprite_id}.png ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
