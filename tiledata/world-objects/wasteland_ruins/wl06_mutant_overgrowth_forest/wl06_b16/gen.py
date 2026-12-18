#!/usr/bin/env python3
"""WL06 Micro-Batch 16 generator (wasteland_ruins mutant overgrowth forest).

Produces 4 sprites in OPRN v5 + Derek Yu v3.1 craft mode (<= 480 lines):
  - wl-w06-rock-shale-outcrop  (32x32, formClass=B, decal=False)
  - wl-w06-water-scrap-stones  (32x32, formClass=C, decal=True)
  - wl-w06-ruin-highway-sign   (48x48, formClass=A, decal=False)
  - wl-w06-ruin-hydrant-shrine (32x32, formClass=B, decal=False)
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/wasteland-ruins.json"
PIECES_DIR = REPO_ROOT / "tiledata/world-objects/wasteland_ruins/wl06_mutant_overgrowth_forest/wl06_b16/pieces"


def _poly_mask(w: int, h: int, pts: list[tuple[float, float]]) -> set[tuple[int, int]]:
    out: set[tuple[int, int]] = set()
    ys = [p[1] for p in pts]
    for y in range(max(0, int(math.floor(min(ys)))), min(h - 1, int(math.ceil(max(ys)))) + 1):
        yc = y + 0.5
        xs = [
            ax + (yc - ay) * (bx - ax) / (by - ay)
            for (ax, ay), (bx, by) in zip(pts, pts[1:] + pts[:1])
            if (ay <= yc < by) or (by <= yc < ay)
        ]
        xs.sort()
        for a, b in zip(xs[0::2], xs[1::2]):
            for x in range(max(0, int(math.ceil(a - 0.5))), min(w - 1, int(math.floor(b - 0.5))) + 1):
                out.add((x, y))
    return out


def slab34(
    c: MaterialCanvas,
    pts_top: list[tuple[float, float]],
    depth: int,
    mat: str,
    *,
    tones: tuple[int, int, int, int] = (5, 6, 3, 1),
    strata: bool = False,
    seed: int = 1,
) -> set[tuple[int, int]]:
    """Extrude a polygonal 3/4 top plane downward with bevel, overhang lip, and sel-out."""
    t_top, t_bevel, t_front, t_shd = tones
    top_px = _poly_mask(c.w, c.h, pts_top)
    if not top_px:
        return top_px
    min_x = min(x for x, _ in top_px)
    span_x = max(1, max(x for x, _ in top_px) - min_x)
    body_px = {(x, y + dy) for x, y in top_px for dy in range(1, depth + 1) if y + dy < c.h}

    for x, y in sorted(body_px - top_px, key=lambda p: (p[1], p[0])):
        nx = (x - min_x) / span_x
        base_t = t_front + (1 if nx < 0.28 else (0 if nx < 0.68 else -1))
        _, ct = tex_cluster(x, y, mat, base_t, s=seed + 17, scale=3, amt=0.34)
        if strata and (y % 3 == 2):
            ct = max(t_shd, ct - 1)
        if (x, y - 1) in top_px:
            ct = max(t_shd, t_front - 1)
        if (x, y + 1) not in body_px:
            ct = max(0, t_shd - (1 if nx > 0.45 else 0))
        elif (x + 1, y) not in body_px and nx > 0.5:
            ct = t_shd
        c.P(x, y, mat, ct)

    for x, y in top_px:
        nx = (x - min_x) / span_x
        _, tt = tex_cluster(x, y, mat, t_top, s=seed + 3, scale=3, amt=0.30)
        if (x, y + 1) not in top_px:
            tt = t_bevel if nx < 0.78 else t_top
        elif (x, y - 1) not in top_px or (x - 1, y) not in top_px:
            tt = max(t_top - 1, tt)
        elif (x + 1, y) not in top_px:
            tt = max(t_front, t_top - 1)
        c.P(x, y, mat, tt)
    return top_px | body_px


def clay_clusters(
    c: MaterialCanvas,
    lobes: list[tuple[float, float, float, float]],
    mat: str,
    *,
    tones: tuple[int, int, int, int, int] = (1, 2, 3, 4, 5),
    seed: int = 5,
) -> None:
    """Sculpt multi-lobed 3D organic masses with 3px clusters and open sunlit sel-out."""
    pts: dict[tuple[int, int], tuple[int, float, float, float]] = {}
    cx_all = sum(lb[0] for lb in lobes) / max(1, len(lobes))
    cy_all = sum(lb[1] for lb in lobes) / max(1, len(lobes))
    for k, (cx, cy, rx, ry) in enumerate(lobes):
        for y in range(max(0, int(cy - ry - 1)), min(c.h, int(cy + ry + 2))):
            for x in range(max(0, int(cx - rx - 1)), min(c.w, int(cx + rx + 2))):
                dx, dy = (x + 0.5 - cx) / max(0.6, rx), (y + 0.5 - cy) / max(0.6, ry)
                d = dx * dx + dy * dy
                if d <= 1.0:
                    pts[(x, y)] = (k, dx, dy, d)

    t0, t1, t2, t3, t4 = tones
    for (x, y), (k, dx, dy, d) in pts.items():
        nz = math.sqrt(max(0.0, 1.0 - d))
        lit = (-0.64 * dx - 0.76 * dy) * 0.62 + (-0.45 * (x - cx_all) - 0.55 * (y - cy_all)) / 16.0 * 0.38 + nz * 0.25
        _, cl_t = tex_cluster(x, y, mat, 2, s=seed + k * 11, scale=3, amt=0.45)
        lit += (cl_t - 2) * 0.22
        c.P(x, y, mat, t4 if lit > 0.58 else (t3 if lit > 0.18 else (t2 if lit > -0.18 else (t1 if lit > -0.52 else t0))))

    for (x, y), (k, dx, dy, _d) in pts.items():
        for ox, oy in ((0, -1), (-1, 0), (1, 0), (0, 1)):
            nb = pts.get((x + ox, y + oy))
            if nb is not None and nb[0] < k and (dy > 0.18 or dx > 0.25):
                g = c.get(x + ox, y + oy)
                if g is not None and g[0] == mat:
                    c.P(x + ox, y + oy, mat, max(t0, g[1] - 2))

    for (x, y) in pts:
        dn_out, rt_out = (x, y + 1) not in pts, (x + 1, y) not in pts
        up_out, lf_out = (x, y - 1) not in pts, (x - 1, y) not in pts
        if dn_out:
            c.P(x, y, mat, t0 if (x - cx_all) > -3.0 else t1)
        elif rt_out and not up_out:
            c.P(x, y, mat, t1)
        elif (up_out or lf_out) and ((x - cx_all) + (y - cy_all) < -1.0):
            g = c.get(x, y)
            if g is not None:
                c.P(x, y, mat, max(t2, g[1]))


def thick_branch(
    c: MaterialCanvas,
    pts: list[tuple[float, float]],
    radius: float,
    mat: str,
    tones: tuple[int, int, int, int] = (1, 2, 4, 5),
) -> None:
    """Paint a chunky >=2-4px branch/vine/frond with lit top-left & shaded bottom-right."""
    t_deep, t_shd, t_mid, t_lit = tones
    n_seg = max(1, len(pts) - 1)
    for i, ((x0, y0), (x1, y1)) in enumerate(zip(pts, pts[1:])):
        steps = max(2, int(math.hypot(x1 - x0, y1 - y0) * 2.5))
        for s in range(steps + 1):
            u = s / steps
            cx, cy = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
            r = max(1.05, radius * (1.0 - 0.22 * ((i + u) / n_seg)))
            ir = int(math.ceil(r + 1))
            for dy in range(-ir, ir + 1):
                for dx in range(-ir, ir + 1):
                    if dx * dx + dy * dy <= r * r:
                        bias = -0.65 * dx - 0.75 * dy
                        t = t_lit if bias > 0.45 else (t_mid if bias > -0.15 else (t_shd if bias > -0.65 else t_deep))
                        c.P(int(round(cx + dx)), int(round(cy + dy)), mat, t)


def gen_rock_shale_outcrop(ramps: PaletteRamps) -> MaterialCanvas:
    """32x32 stepped 3/4 dusty slate rock outcrop with hardy scrub moss on top plane."""
    c = MaterialCanvas(32, 32, ramps)
    slab34(c, [(4, 23), (15, 21), (27, 22), (29, 26), (19, 28), (5, 27)], 2, "soil", tones=(3, 4, 2, 1), seed=11)
    slab34(c, [(15, 16), (26, 15), (30, 19), (27, 23), (16, 23), (13, 19)], 6, "pavement", tones=(4, 5, 2, 1), strata=True, seed=19)
    slab34(c, [(2, 13), (14, 11), (22, 14), (19, 19), (8, 20), (2, 17)], 8, "stone", tones=(4, 5, 2, 1), strata=True, seed=23)
    slab34(c, [(7, 19), (17, 18), (20, 22), (14, 24), (6, 23)], 5, "ibushi", tones=(5, 6, 3, 1), strata=True, seed=31)
    slab34(c, [(5, 5), (16, 4), (23, 7), (21, 12), (11, 13), (4, 10)], 6, "stone", tones=(5, 6, 3, 1), strata=True, seed=37)

    c.R(7, 15, 5, 2, "stone", 1)
    c.R(18, 13, 4, 2, "stone", 1)
    c.R(21, 24, 5, 2, "pavement", 0)
    c.R(9, 25, 4, 2, "earth", 3)

    moss_top = [(9.5, 7.5, 3.8, 2.4), (13.5, 7.0, 4.0, 2.5), (17.5, 8.2, 3.2, 2.2), (12.0, 9.8, 3.0, 2.2), (14.5, 11.8, 2.4, 2.2)]
    clay_clusters(c, moss_top, "moss", tones=(1, 2, 3, 4, 5), seed=41)
    clay_clusters(c, [(20.5, 17.2, 3.5, 2.2), (24.0, 17.8, 3.0, 2.0), (22.0, 19.2, 2.6, 1.8)], "midori", tones=(1, 2, 4, 5, 6), seed=47)
    c.foot_shadow(5, 29, 23, h=2, mat="ink", t=0)
    return c


def gen_water_scrap_stones(ramps: PaletteRamps) -> MaterialCanvas:
    """32x32 walkable 3/4 flat concrete slabs and mossy stones set in shallow water (decal=True)."""
    c = MaterialCanvas(32, 32, ramps)
    puddles = [(9.2, 9.2, 6.8, 4.3), (21.2, 16.2, 7.8, 4.8), (9.5, 23.2, 6.6, 4.2), (22.8, 25.5, 5.2, 3.2), (15.5, 21.0, 4.5, 3.0)]
    clay_clusters(c, puddles, "teal", tones=(1, 1, 2, 3, 4), seed=53)
    c.R(4, 11, 4, 2, "glass", 4)
    c.R(16, 11, 4, 2, "glass", 4)
    c.R(24, 20, 4, 2, "glass", 5)
    c.R(5, 26, 4, 2, "glass", 4)

    # Upper-left broken concrete slab + rusted 2px rebar stub
    slab34(c, [(4, 5), (12, 4), (15, 7), (13, 10), (5, 10), (3, 7)], 2, "concrete", tones=(5, 6, 3, 1), seed=61)
    c.R(14, 7, 4, 2, "cha", 5)
    c.HL(14, 8, 4, "cha", 2)

    # Center-right broad cracked concrete block
    slab34(c, [(15, 12), (25, 11), (29, 14), (27, 18), (17, 19), (14, 15)], 3, "concrete", tones=(5, 6, 2, 1), seed=67)
    c.R(20, 13, 2, 3, "pavement", 2)
    c.R(21, 15, 2, 3, "pavement", 1)

    # Lower-left slate stone & lower-right cobble
    slab34(c, [(4, 19), (12, 18), (15, 21), (13, 25), (6, 25), (3, 22)], 3, "stone", tones=(5, 6, 2, 1), seed=71)
    slab34(c, [(20, 23), (26, 23), (27, 26), (21, 27), (19, 25)], 2, "pavement", tones=(4, 5, 2, 1), seed=73)

    clay_clusters(c, [(6.5, 6.8, 2.6, 1.8), (8.8, 7.2, 2.2, 1.6)], "moss", tones=(1, 2, 3, 4, 5), seed=79)
    clay_clusters(c, [(24.5, 13.5, 3.2, 2.1), (26.5, 14.8, 2.5, 1.8), (22.5, 14.2, 2.2, 1.6)], "midori", tones=(1, 3, 4, 5, 6), seed=83)
    clay_clusters(c, [(11.5, 20.8, 2.8, 1.9), (9.5, 21.5, 2.2, 1.6)], "moss", tones=(1, 2, 3, 4, 5), seed=89)
    return c


def gen_ruin_highway_sign(ramps: PaletteRamps) -> MaterialCanvas:
    """48x48 3/4 rusted green highway gantry post heavily draped in climbing ivy and tree branches."""
    c = MaterialCanvas(48, 48, ramps)
    slab34(c, [(19, 36), (33, 35), (36, 39), (33, 42), (18, 42), (16, 39)], 4, "concrete", tones=(5, 6, 3, 1), seed=101)
    c.box3(23, 36, 7, 3, 2, "steel", tt=5, ft=2, grain=False)

    # Vertical 3/4 steel gantry I-beam column + top cap + cantilever truss arm
    c.R(24, 7, 5, 30, "steel", 3)
    c.VL(24, 7, 30, "steel", 5)
    c.VL(25, 7, 30, "steel", 4)
    c.VL(27, 7, 30, "steel", 2)
    c.VL(28, 7, 30, "steel", 1)
    c.box3(23, 5, 7, 2, 2, "steel", tt=6, ft=3, grain=False)
    c.box3(8, 13, 33, 3, 2, "steel", tt=5, ft=2, seed=103)

    # Gnarled woody tree trunk & branches embracing gantry post and arching above sign
    thick_branch(c, [(17, 43), (19, 34), (21, 25), (20, 14), (16, 6), (22, 3)], 2.5, "wood", tones=(1, 2, 4, 5))
    thick_branch(c, [(17, 7), (10, 4), (5, 5)], 2.0, "wood", tones=(1, 2, 4, 5))
    thick_branch(c, [(21, 27), (29, 24), (38, 20), (43, 16)], 2.1, "wood", tones=(1, 2, 4, 5))
    thick_branch(c, [(19, 39), (13, 42), (9, 44)], 2.0, "wood", tones=(1, 2, 4, 5))
    thick_branch(c, [(28, 40), (35, 43), (39, 44)], 1.9, "cedar", tones=(1, 2, 4, 5))

    # 3/4 Green Highway Guide Sign Cabinet (3px top housing + green enamel face)
    c.box3(7, 10, 33, 3, 15, "foliage", tt=4, ft=2, seed=107)
    c.R(7, 10, 33, 2, "steel", 5)
    c.HL(7, 12, 33, "steel", 6)
    c.HL(7, 13, 33, "foliage", 1)

    # Reflective white border, highway route bars & directional exit arrow
    c.HL(9, 14, 28, "coolwhite", 4)
    c.HL(9, 25, 21, "coolwhite", 3)
    c.VL(9, 14, 12, "coolwhite", 4)
    c.VL(37, 14, 9, "coolwhite", 3)
    c.R(12, 17, 7, 2, "coolwhite", 5)
    c.R(12, 21, 10, 2, "coolwhite", 4)
    c.R(29, 17, 5, 2, "coolwhite", 5)
    c.R(32, 16, 2, 5, "coolwhite", 5)
    c.R(27, 19, 3, 2, "coolwhite", 4)

    # Broken rusted bottom-right notch & oxidized rust clusters
    c.R(34, 23, 6, 5, None)
    c.R(31, 21, 5, 4, "cha", 4)
    c.R(33, 22, 3, 3, "cha", 2)
    c.R(19, 14, 5, 3, "aka", 4)
    c.R(20, 15, 3, 2, "cha", 3)
    c.R(25, 29, 4, 5, "cha", 4)

    # Multi-lobed 3D ivy masses & hanging 3px vine ropes
    ivy_top = [(10.5, 7.8, 4.8, 3.5), (15.8, 7.2, 5.0, 3.6), (20.8, 8.8, 4.2, 3.1), (7.8, 11.5, 4.2, 3.4), (13.2, 11.2, 4.3, 3.1), (9.5, 15.2, 3.5, 3.0)]
    clay_clusters(c, ivy_top, "green", tones=(1, 2, 3, 4, 5), seed=113)
    thick_branch(c, [(14, 13), (16, 19), (15, 26), (13, 31)], 1.6, "green", tones=(0, 1, 3, 4))
    thick_branch(c, [(23, 12), (24, 19), (23, 26)], 1.5, "midori", tones=(1, 2, 4, 5))
    clay_clusters(c, [(37.5, 12.5, 4.0, 3.0), (40.0, 15.8, 3.6, 3.0), (37.0, 19.0, 3.2, 2.6)], "midori", tones=(1, 2, 4, 5, 6), seed=127)
    moss_base = [(22.0, 30.5, 4.8, 3.4), (27.0, 31.8, 4.5, 3.2), (24.0, 34.5, 4.2, 2.8), (16.5, 39.5, 4.5, 3.0), (34.5, 40.5, 4.2, 2.8)]
    clay_clusters(c, moss_base, "moss", tones=(1, 2, 3, 4, 5), seed=131)
    c.foot_shadow(8, 45, 32, h=2, mat="ink", t=0)
    return c


def gen_ruin_hydrant_shrine(ramps: PaletteRamps) -> MaterialCanvas:
    """32x32 stacked 3/4 stone cairn and rusted hydrant overgrown with ferns."""
    c = MaterialCanvas(32, 32, ramps)
    slab34(c, [(4, 22), (17, 21), (28, 22), (29, 26), (17, 28), (3, 26)], 3, "flagstone", tones=(4, 5, 2, 1), seed=149)

    # Arching 2-3px back fern fronds with chunky pinnae lobes
    thick_branch(c, [(13, 21), (8, 15), (3, 11)], 1.7, "green", tones=(1, 2, 3, 4))
    thick_branch(c, [(15, 20), (14, 12), (11, 6)], 1.6, "midori", tones=(1, 2, 4, 5))
    thick_branch(c, [(21, 21), (26, 15), (30, 12)], 1.7, "green", tones=(1, 2, 3, 4))
    clay_clusters(c, [(4.5, 12.0, 2.4, 1.8), (11.5, 7.5, 2.3, 1.8), (28.5, 13.0, 2.5, 1.8)], "green", tones=(1, 2, 3, 4, 5), seed=150)

    # Left: Rusted 3/4 Fire Hydrant (cylindrical barrel, 3/4 bonnet, side & front nozzles, cloth tie)
    c.cyl3(9, 22, 4, 2, 3, "aka", top_t=4, seed=151)
    c.cyl3(9, 13, 3, 2, 9, "red", top_t=4, seed=157)
    c.R(9, 18, 3, 4, "cha", 4)
    c.R(10, 20, 2, 3, "cha", 2)
    c.box3(4, 15, 3, 2, 2, "steel", tt=5, ft=3, grain=False)
    c.box3(12, 15, 3, 2, 2, "steel", tt=4, ft=2, grain=False)
    c.box3(7, 16, 3, 2, 2, "steel", tt=5, ft=3, grain=False)
    c.cyl3(9, 11, 4, 2, 2, "red", top_t=5, seed=163)
    c.R(8, 9, 3, 2, "steel", 5)
    c.P(10, 10, "steel", 2)
    c.R(6, 13, 7, 2, "yellow", 4)
    c.HL(6, 13, 5, "yellow", 5)
    c.R(12, 14, 2, 4, "yellow", 3)

    # Right: Stacked 4-Tier 3/4 Survivor Stone Cairn
    slab34(c, [(16, 19), (25, 18), (28, 21), (26, 23), (17, 23), (15, 21)], 4, "stone", tones=(4, 5, 2, 1), seed=173)
    slab34(c, [(17, 15), (24, 14), (27, 16), (25, 18), (18, 18), (16, 16)], 3, "cedar", tones=(5, 6, 3, 1), seed=179)
    slab34(c, [(18, 11), (24, 11), (25, 13), (23, 14), (18, 14)], 3, "concrete", tones=(5, 6, 3, 1), seed=181)
    slab34(c, [(19, 8), (23, 8), (24, 10), (20, 10)], 2, "stone", tones=(5, 6, 3, 1), seed=191)

    # Foreground moss pads & low spreading fern fronds
    clay_clusters(c, [(14.5, 22.5, 3.4, 2.2), (17.5, 23.5, 3.2, 2.0), (7.5, 10.5, 2.2, 1.5), (25.5, 19.2, 2.6, 1.8)], "moss", tones=(1, 2, 3, 4, 5), seed=197)
    thick_branch(c, [(15, 24), (11, 26), (7, 27)], 1.5, "lawn", tones=(0, 1, 3, 4))
    thick_branch(c, [(17, 24), (21, 26), (25, 27)], 1.5, "lawn", tones=(0, 1, 3, 4))
    c.foot_shadow(4, 29, 25, h=2, mat="ink", t=0)
    return c


def main() -> None:
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    targets = {
        "wl-w06-rock-shale-outcrop": gen_rock_shale_outcrop,
        "wl-w06-water-scrap-stones": gen_water_scrap_stones,
        "wl-w06-ruin-highway-sign": gen_ruin_highway_sign,
        "wl-w06-ruin-hydrant-shrine": gen_ruin_hydrant_shrine,
    }
    for piece_id, fn in targets.items():
        canvas = fn(ramps)
        canvas.save(PIECES_DIR / f"{piece_id}.png")
        print(f"Wrote {piece_id}.png ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
