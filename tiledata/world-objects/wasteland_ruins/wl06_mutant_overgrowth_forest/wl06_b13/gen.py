#!/usr/bin/env python3
"""WL06 Micro-Batch 13 generator (wasteland_ruins mutant overgrowth forest).

Generates 4 sprites in 1-shot OPRN v5 + Derek Yu v3.1 craft mode:
  - wl-w06-reeds-sludge-clump (32x32, 2x2 tiles, formClass=A, decal=False)
  - wl-w06-flora-cracked-vines (32x32, 2x2 tiles, formClass=C, decal=True)
  - wl-w06-bush-tumble-thorn  (32x16, 2x1 tiles, formClass=B, decal=False)
  - wl-w06-sprout-rad-weed    (16x16, 1x1 tiles, formClass=C, decal=True)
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
    / "tiledata/world-objects/wasteland_ruins/wl06_mutant_overgrowth_forest/wl06_b13/pieces"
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
    """Sculpt overlapping multi-lobed 3D clay volumes lit from 45-deg top-left with sel-out."""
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
        gx = (x - all_cx) / max(6.0, c.w * 0.4)
        gy = (y - all_cy) / max(6.0, c.h * 0.4)
        lit = (-0.64 * dx - 0.77 * dy) * 0.62 + (-0.48 * gx - 0.56 * gy) * 0.38 + nz * 0.26
        cl = ((h32(x // 3, y // 2, seed + 53 + k * 7) % 100) / 100.0 - 0.5) * 0.40
        v = lit + cl
        t = t_hi if v > 0.56 else (t_lit if v > 0.18 else (t_mid if v > -0.18 else (t_shd if v > -0.52 else t_deep)))
        c.P(x, y, mat, t)

    # Inter-lobe crevice occlusion where front/upper lobes overlap earlier lobes
    for (x, y), (k, dx, dy, _d) in pts.items():
        for ox, oy in ((0, -1), (-1, 0), (1, 0), (0, 1)):
            nb = pts.get((x + ox, y + oy))
            if nb is not None and nb[0] < k and (dy > 0.12 or dx > 0.22):
                g = c.get(x + ox, y + oy)
                if g is not None and g[0] == mat:
                    c.P(x + ox, y + oy, mat, max(t_deep, g[1] - 2))

    # Selective outlining: open sunlit top-left crown, deep shaded bottom-right overhangs
    for (x, y), (_k, _dx, _dy, _d) in pts.items():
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
                c.P(x, y, mat, max(t_mid, min(t_hi, g[1])))


def paint_chunky_stalk(
    c: MaterialCanvas,
    pts: list[tuple[float, float]],
    width: float,
    mat: str,
    *,
    t_lit: int,
    t_mid: int,
    t_shd: int,
) -> None:
    """Paint a chunky (2-4px thick) reed culm, vine runner, or thorny branch with lit/shaded sides."""
    half = max(1.05, width * 0.5)
    for idx in range(len(pts) - 1):
        x0, y0 = pts[idx]
        x1, y1 = pts[idx + 1]
        steps = max(2, int(math.hypot(x1 - x0, y1 - y0) * 2.5))
        for s in range(steps + 1):
            u = s / steps
            cx, cy = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
            taper = 1.0 - 0.18 * ((idx + u) / max(1, len(pts) - 1))
            r = max(1.05, half * taper)
            ir = int(math.ceil(r + 1))
            for dy in range(-ir, ir + 1):
                for dx in range(-ir, ir + 1):
                    if dx * dx + dy * dy <= r * r:
                        bias = -0.68 * dx - 0.72 * dy
                        t = t_lit if bias > 0.25 else (t_mid if bias > -0.32 else t_shd)
                        c.P(int(round(cx + dx)), int(round(cy + dy)), mat, t)


def draw_pebble_34(
    c: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    top_h: int,
    front_h: int,
    mat: str,
    *,
    top_t: int = 4,
    front_t: int = 2,
    seed: int = 1,
) -> None:
    """Draw a chunky 3/4 mud/stone slab or pebble with clear 35-45% top plane & shaded front."""
    total_h = top_h + front_h
    n = c.ramp_len(mat)
    for j in range(total_h):
        in_top = j < top_h
        in_l = 1 if j in (0, total_h - 1) and w >= 5 else 0
        in_r = 1 if j in (0, total_h - 1) and w >= 4 else 0
        for i in range(in_l, max(in_l + 1, w - in_r)):
            px, py = x + i, y + j
            if in_top:
                _, t = tex_cluster(px, py, mat, top_t, s=seed, scale=3, amt=0.30)
                if j == top_h - 1 and i < w - in_r - 1:
                    t = min(n - 1, top_t + 1)
            else:
                fj = j - top_h
                _, t = tex_cluster(px, py, mat, front_t, s=seed + 17, scale=3, amt=0.28)
                if fj == 0 or i >= w - in_r - 1:
                    t = max(0, front_t - 1)
                if fj == front_h - 1:
                    t = max(0, front_t - 2)
            c.P(px, py, mat, max(0, min(n - 1, t)))


def build_reeds_sludge_clump(ramps: PaletteRamps) -> MaterialCanvas:
    """wl-w06-reeds-sludge-clump (32x32, formClass=A, decal=False): olive reeds & seed heads in mud."""
    c = MaterialCanvas(32, 32, ramps)

    # 3/4 cracked mud mound & sludge pocket at base (y=21..29)
    paint_clay_mass(
        c,
        [
            (11.0, 25.0, 7.2, 3.6),
            (19.5, 25.2, 7.6, 3.8),
            (15.5, 26.5, 8.5, 3.4),
        ],
        "soil",
        tones=(0, 1, 2, 3, 4),
        seed=11,
    )
    # Dark mud desiccation fissures (chunky 2px stepped crack + lit mud lip)
    c.R(10, 26, 4, 2, "wood", 0)
    c.HL(10, 25, 4, "soil", 4)
    c.R(18, 27, 4, 2, "wood", 0)
    c.HL(18, 26, 3, "soil", 4)
    # Small toxic sludge seep pocket on front-left mud shelf (3/4 recessed pool)
    c.R(13, 25, 5, 3, "teal", 2)
    c.HL(13, 25, 5, "soil", 1)
    c.HL(14, 26, 3, "green", 4)

    # Chunky 3/4 mud pebbles with clear top planes (40%+ top face, staggered organically)
    draw_pebble_34(c, 3, 23, 6, 3, 2, "stone", top_t=4, front_t=2, seed=3)
    draw_pebble_34(c, 22, 24, 6, 3, 2, "pavement", top_t=4, front_t=2, seed=7)
    draw_pebble_34(c, 15, 26, 5, 2, 2, "stone", top_t=3, front_t=1, seed=9)
    draw_pebble_34(c, 7, 26, 5, 2, 2, "soil", top_t=4, front_t=1, seed=13)

    # Basal olive-moss reed tussock (6 overlapping 3D clay lobes)
    paint_clay_mass(
        c,
        [
            (10.5, 21.0, 4.8, 3.5),
            (20.5, 21.2, 4.8, 3.5),
            (15.5, 19.8, 5.6, 4.0),
            (8.0, 22.8, 3.8, 2.8),
            (23.0, 22.8, 3.8, 2.8),
            (15.0, 22.5, 5.2, 3.2),
        ],
        "moss",
        tones=(0, 1, 2, 3, 4),
        seed=23,
    )

    # Arching broad 2-3px olive reed blades fanning left and right
    paint_chunky_stalk(c, [(11, 22), (7, 17), (3, 19)], 2.6, "midori", t_lit=6, t_mid=4, t_shd=2)
    paint_chunky_stalk(c, [(13, 21), (8, 13), (4, 14)], 2.5, "midori", t_lit=6, t_mid=5, t_shd=2)
    paint_chunky_stalk(c, [(19, 21), (24, 14), (28, 16)], 2.6, "midori", t_lit=5, t_mid=3, t_shd=1)
    paint_chunky_stalk(c, [(21, 22), (26, 18), (29, 21)], 2.4, "moss", t_lit=4, t_mid=2, t_shd=0)

    # Four sturdy 2-3px upright 3/4 reed culms (sunlit left column, shaded right column)
    culms = [
        (9, 7, 22, "midori", 6, 3),
        (13, 3, 21, "midori", 6, 4),
        (18, 5, 22, "midori", 5, 3),
        (22, 9, 22, "moss", 4, 2),
    ]
    for sx, y0, y1, mat, t_l, t_r in culms:
        h = y1 - y0
        c.VL(sx, y0, h, mat, t_l)
        c.VL(sx + 1, y0, h, mat, t_r)
        if sx in (13, 18):
            c.VL(sx + 2, y0 + 4, h - 4, mat, max(1, t_r - 2))
        # Dry straw sheath node rings along stalk
        for ny in range(y0 + 6, y1 - 2, 6):
            c.HL(sx, ny, 2, "yellow", 4)

    # Chunky 3-4px x 6px dark cylindrical cattail seed heads with 3/4 top bevel & dry spike
    heads = [
        (8, 7, 3, 5),
        (12, 4, 4, 6),
        (17, 6, 4, 6),
        (21, 10, 3, 5),
    ]
    for hx, hy, hw, hh in heads:
        # Pale straw terminal spike above seed head (2px wide)
        c.R(hx + 1, max(1, hy - 2), 2, 2, "yellow", 4)
        c.P(hx + 1, max(1, hy - 2), "yellow", 5)
        # Velvety dark brown cattail cylinder
        c.R(hx, hy, hw, hh, "cha", 2)
        c.VL(hx, hy, hh, "cha", 4)
        if hw >= 4:
            c.VL(hx + 1, hy, hh, "cha", 3)
        c.VL(hx + hw - 1, hy, hh, "darkwood", 1)
        # 3/4 lit top cap & bottom shadow rim
        c.HL(hx, hy, max(2, hw - 1), "cha", 5)
        c.HL(hx, hy + hh - 1, hw, "darkwood", 0)

    # Foreground bright reed blade overlap for depth
    paint_chunky_stalk(c, [(15, 23), (15, 15), (11, 11)], 2.4, "midori", t_lit=7, t_mid=5, t_shd=2)

    # Grounded 2px opaque contact shadow (decal=False)
    c.foot_shadow(4, 29, 24, h=2, mat="ink", t=0)
    return c


def build_flora_cracked_vines(ramps: PaletteRamps) -> MaterialCanvas:
    """wl-w06-flora-cracked-vines (32x32, formClass=C, decal=True): ivy & dandelions in broken tarmac."""
    c = MaterialCanvas(32, 32, ramps)

    # Organic broken 3/4 tarmac slabs flanking a Y-shaped rupture (no rectangular decal box!)
    slabs = [
        (3, 7, 10, 5, 2, "asphalt", 4, 2, 11),
        (17, 5, 11, 5, 2, "tarmac", 4, 2, 17),
        (2, 16, 9, 6, 2, "tarmac", 4, 1, 23),
        (19, 16, 10, 6, 2, "asphalt", 4, 2, 29),
        (10, 23, 11, 4, 2, "pavement", 3, 1, 31),
    ]
    for sx, sy, sw, st, sf, mat, tt, ft, sd in slabs:
        draw_pebble_34(c, sx, sy, sw, st, sf, mat, top_t=tt, front_t=ft, seed=sd)

    # Deep 2-3px tarmac crack trench connecting between slabs (with lit broken concrete bevels)
    paint_chunky_stalk(c, [(7, 12), (14, 14), (16, 21), (14, 26)], 3.0, "asphalt", t_lit=1, t_mid=0, t_shd=0)
    paint_chunky_stalk(c, [(24, 12), (15, 14), (9, 20)], 2.8, "asphalt", t_lit=1, t_mid=0, t_shd=0)
    c.HL(8, 11, 5, "pavement", 5)
    c.HL(18, 10, 6, "pavement", 4)

    # Chunky 2-3px woody & green creeping vine runners snaking out of the tarmac cracks
    paint_chunky_stalk(c, [(15, 15), (9, 10), (4, 8)], 2.4, "midori", t_lit=5, t_mid=3, t_shd=1)
    paint_chunky_stalk(c, [(15, 15), (22, 11), (27, 8)], 2.4, "midori", t_lit=5, t_mid=3, t_shd=1)
    paint_chunky_stalk(c, [(15, 16), (8, 21), (4, 24)], 2.4, "green", t_lit=4, t_mid=2, t_shd=1)
    paint_chunky_stalk(c, [(16, 16), (23, 21), (27, 24)], 2.4, "midori", t_lit=4, t_mid=2, t_shd=1)

    # Multi-lobed 3D creeping ivy & dandelion foliage clusters bursting from the central rupture
    paint_clay_mass(
        c,
        [
            (14.5, 14.5, 5.6, 4.4),
            (10.5, 13.0, 4.4, 3.4),
            (19.5, 13.5, 4.5, 3.5),
            (11.5, 18.5, 4.6, 3.5),
            (18.5, 18.8, 4.6, 3.5),
            (7.5, 10.0, 3.2, 2.5),
            (23.5, 21.5, 3.4, 2.6),
        ],
        "midori",
        tones=(1, 2, 4, 5, 6),
        seed=41,
    )
    # Vibrant hardy mutant ivy & dandelion leaf highlights (3-5px contiguous clusters)
    paint_clay_mass(
        c,
        [
            (13.5, 13.2, 3.6, 2.8),
            (18.5, 16.5, 3.4, 2.6),
            (10.2, 17.5, 3.2, 2.5),
        ],
        "green",
        tones=(1, 2, 3, 4, 5),
        seed=59,
    )

    # Chunky 3x3 / 4x3 golden-amber dandelion blooms & 1 pale seed-puff ball (zero 1px speckles)
    for bx, by in ((11, 11), (18, 15), (9, 17)):
        c.R(bx, by, 3, 3, "cha", 6)
        c.HL(bx, by, 2, "cha", 7)
        c.P(bx, by, "yellow", 5)
        c.P(bx + 2, by + 2, "cha", 4)
    # Fluffy 3/4 dandelion seed-head sphere on upper right tuft
    c.R(20, 11, 3, 3, "yellow", 4)
    c.HL(20, 11, 2, "yellow", 5)
    c.P(22, 13, "yellow", 2)

    # Walkable decal=True -> intentionally NO foot_shadow so tarmac/ivy blends cleanly onto ground
    return c


def build_bush_tumble_thorn(ramps: PaletteRamps) -> MaterialCanvas:
    """wl-w06-bush-tumble-thorn (32x16, formClass=B, decal=False): dry straw & olive thorny scrub."""
    c = MaterialCanvas(32, 16, ramps)

    # Underlying gnarled woody skeleton & lateral thorny twigs emerging at edges
    paint_chunky_stalk(c, [(10, 12), (5, 9), (2, 7)], 2.3, "cha", t_lit=5, t_mid=3, t_shd=1)
    paint_chunky_stalk(c, [(21, 12), (26, 9), (29, 8)], 2.3, "wood", t_lit=4, t_mid=2, t_shd=0)
    paint_chunky_stalk(c, [(15, 12), (13, 6), (10, 2)], 2.2, "cha", t_lit=5, t_mid=3, t_shd=1)
    paint_chunky_stalk(c, [(17, 12), (20, 6), (22, 3)], 2.2, "wood", t_lit=4, t_mid=2, t_shd=1)

    # Dense multi-lobed 3D olive-scrub mound core (y=3..13)
    paint_clay_mass(
        c,
        [
            (9.5, 8.6, 5.8, 4.2),
            (21.5, 8.8, 6.0, 4.2),
            (15.5, 8.2, 6.8, 4.8),
            (6.2, 10.2, 3.8, 2.7),
            (25.2, 10.4, 3.8, 2.7),
        ],
        "midori",
        tones=(0, 1, 3, 4, 5),
        seed=73,
    )

    # Overlapping dry straw-amber tumbleweed lobes (warm sun-bleached desert-ruins scrub)
    paint_clay_mass(
        c,
        [
            (12.5, 6.2, 4.8, 3.3),
            (19.2, 6.8, 4.6, 3.2),
            (8.2, 7.6, 3.8, 2.7),
            (16.0, 9.5, 4.6, 2.8),
        ],
        "yellow",
        tones=(0, 1, 2, 3, 4),
        seed=89,
    )

    # Front-overlapping olive & warm bramble clumps so branches weave INSIDE the volume
    paint_clay_mass(
        c,
        [
            (14.5, 7.4, 3.8, 2.7),
            (21.0, 8.6, 3.6, 2.5),
        ],
        "moss",
        tones=(1, 2, 3, 4, 5),
        seed=97,
    )

    # Short exposed thorny branch tips & 2px pale thorn spurs poking through crevices
    c.R(14, 10, 2, 3, "wood", 2)
    c.VL(14, 10, 2, "cha", 4)
    c.HL(2, 6, 2, "yellow", 4)
    c.HL(9, 2, 2, "yellow", 4)
    c.HL(22, 2, 2, "cha", 6)
    c.HL(28, 7, 2, "yellow", 3)

    # Grounded 2px opaque contact shadow under the scrub clump (decal=False)
    c.foot_shadow(4, 13, 24, h=2, mat="ink", t=0)
    return c


def build_sprout_rad_weed(ramps: PaletteRamps) -> MaterialCanvas:
    """wl-w06-sprout-rad-weed (16x16, formClass=C, decal=True): walkable hardy green weed tuft."""
    c = MaterialCanvas(16, 16, ramps)

    # 5 overlapping 3D clay rosette lobes in 3/4 view (foreshortened top-left, full front-right)
    paint_clay_mass(
        c,
        [
            (7.8, 9.5, 4.6, 3.2),
            (5.2, 8.4, 3.4, 2.6),
            (10.6, 9.0, 3.6, 2.7),
            (7.6, 6.8, 3.5, 2.5),
            (8.2, 11.0, 3.8, 2.2),
        ],
        "midori",
        tones=(1, 2, 4, 5, 6),
        seed=107,
    )

    # Chunky 2-3px broad hardy weed blades fanning radially in 3/4 perspective
    paint_chunky_stalk(c, [(7, 9), (4, 6), (2, 5)], 2.2, "green", t_lit=5, t_mid=3, t_shd=1)
    paint_chunky_stalk(c, [(8, 8), (8, 4), (9, 3)], 2.2, "lawn", t_lit=5, t_mid=3, t_shd=1)
    paint_chunky_stalk(c, [(9, 9), (12, 7), (13, 7)], 2.2, "midori", t_lit=5, t_mid=3, t_shd=1)
    paint_chunky_stalk(c, [(6, 10), (4, 11), (3, 12)], 2.2, "green", t_lit=4, t_mid=3, t_shd=1)
    paint_chunky_stalk(c, [(9, 10), (11, 11), (12, 12)], 2.2, "midori", t_lit=4, t_mid=2, t_shd=0)

    # Crisp 2x2 warm amber mutant bud nestled in the sunlit rosette crown
    c.R(7, 7, 2, 2, "cha", 6)
    c.P(7, 7, "yellow", 5)
    c.HL(6, 9, 2, "green", 5)
    c.HL(8, 11, 4, "midori", 1)

    # Walkable decal=True -> skip foot_shadow for clean blending onto grass/soil/ruins
    return c


def seal_pinholes(c: MaterialCanvas) -> None:
    """Seal accidental 1px enclosed pinholes with darkest adjacent material tone."""
    for y in range(1, c.h - 1):
        for x in range(1, c.w - 1):
            if not c.on(x, y):
                nbs = [c.get(x + dx, y + dy) for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))]
                if all(nb is not None for nb in nbs):
                    mat, tone = min((nb for nb in nbs if nb is not None), key=lambda item: item[1])
                    c.P(x, y, mat, tone)


def main() -> None:
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    targets = {
        "wl-w06-reeds-sludge-clump.png": build_reeds_sludge_clump,
        "wl-w06-flora-cracked-vines.png": build_flora_cracked_vines,
        "wl-w06-bush-tumble-thorn.png": build_bush_tumble_thorn,
        "wl-w06-sprout-rad-weed.png": build_sprout_rad_weed,
    }
    for filename, builder in targets.items():
        canvas = builder(ramps)
        seal_pinholes(canvas)
        out_path = OUT_DIR / filename
        canvas.save(out_path)
        print(f"Wrote {out_path.name} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
