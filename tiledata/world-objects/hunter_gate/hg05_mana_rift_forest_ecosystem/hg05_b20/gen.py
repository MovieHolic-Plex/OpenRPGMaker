#!/usr/bin/env python3
"""Generator for hunter_gate forest ecosystem micro-batch hg05_b20 (4 sprites)."""
from __future__ import annotations

import math
from pathlib import Path
import sys

sys.path.insert(0, "/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9/harness/object-gen-v2")
from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

PALETTE_PATH = Path(
    "/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9/harness/object-gen-v2/palettes/hunter-gate.json"
)
OUT_DIR = Path(
    "/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9/tiledata/world-objects/hunter_gate/hg05_mana_rift_forest_ecosystem/hg05_b20/pieces"
)


def sculpt_slab(
    c: MaterialCanvas,
    top_pts: list[tuple[float, float]],
    wall_h: int,
    *,
    top_mat: str = "stone",
    top_t: int = 5,
    wall_mat: str = "stone",
    wall_t: int = 2,
    shade_mat: str = "ibushi",
    seed: int = 1,
    split_x: int | None = None,
) -> None:
    """Sculpt an angular 3/4 flat-topped slate block with front bevel, lip & faceted cliff."""
    xs = [p[0] for p in top_pts]
    ys = [p[1] for p in top_pts]
    cx_mid = (min(xs) + max(xs)) * 0.5 if split_x is None else float(split_x)
    mid_y = (min(ys) + max(ys)) * 0.55

    for h_off in range(1, wall_h + 1):
        shifted = [(px, py + h_off) for (px, py) in top_pts]

        def wall_fn(x: int, y: int, ho: int = h_off) -> tuple[str, int]:
            right_side = x >= cx_mid + 1
            m = shade_mat if right_side else wall_mat
            bt = (wall_t - 1) if right_side else (wall_t + (1 if x < cx_mid - 4 else 0))
            _, ct = tex_cluster(x, y, m, max(1, bt), s=seed + 19, scale=3, amt=0.30)
            return (m, max(0, ct - (1 if ho == wall_h else 0)))

        c.poly(shifted, wall_fn)

    def top_fn(x: int, y: int) -> tuple[str, int]:
        bias = 1 if (x < cx_mid - 2 and y < mid_y) else 0
        m, ct = tex_cluster(x, y, top_mat, top_t + bias, s=seed + 7, scale=3, amt=0.32)
        return (m, min(c.ramp_len(m) - 1, max(2, ct)))

    c.poly(top_pts, top_fn)

    probe = MaterialCanvas(c.w, c.h, {"s": [(40, 50, 60), (90, 100, 110)]})
    probe.poly(top_pts, lambda x, y: ("s", 1))
    top_mask = {(x, y) for y in range(c.h) for x in range(c.w) if probe.on(x, y)}
    n_top = c.ramp_len(top_mat)
    for (x, y) in sorted(top_mask):
        if (x, y + 1) not in top_mask:
            c.P(x, y, top_mat, min(n_top - 1, top_t + (1 if x <= cx_mid + 3 else 0)))
            if wall_h >= 2 and c.on(x, y + 1):
                g = c.get(x, y + 1)
                if g:
                    c.P(x, y + 1, g[0], max(1, g[1] - 1))
        elif (x, y - 1) not in top_mask and x > cx_mid + 2:
            c.P(x, y, top_mat, max(3, top_t - 1))


def sculpt_moss_pad(
    c: MaterialCanvas,
    lobes: list[tuple[float, float, float, float]],
    *,
    mat: str = "foliage",
    accent_mat: str = "moss",
    base_t: int = 4,
    seed: int = 11,
    cast_lip: bool = True,
) -> None:
    """Multi-lobed 3D forest moss cushion with open sunlit crown & bottom-right crease."""
    pts: dict[tuple[int, int], tuple[int, float, float, float]] = {}
    for k, (cx, cy, rx, ry) in enumerate(lobes):
        for y in range(max(0, int(cy - ry - 1)), min(c.h, int(cy + ry + 2))):
            for x in range(max(0, int(cx - rx - 1)), min(c.w, int(cx + rx + 2))):
                dx, dy = (x + 0.5 - cx) / max(rx, 0.1), (y + 0.5 - cy) / max(ry, 0.1)
                d = dx * dx + dy * dy
                if d <= 1.0:
                    pts[(x, y)] = (k, dx, dy, d)

    n_m, n_a = c.ramp_len(mat), c.ramp_len(accent_mat)
    for (x, y), (k, dx, dy, d) in pts.items():
        lit = (-0.62 * dx - 0.78 * dy) * 0.78 + math.sqrt(max(0.0, 1.0 - d)) * 0.42
        _, cl = tex_cluster(x, y, mat, 3, s=seed + k * 5, scale=3, amt=0.34)
        lit += (cl - 3) * 0.22
        if lit > 0.62:
            um = accent_mat if ((x // 3 + y // 3 + k) % 3 == 0) else mat
            c.P(x, y, um, min((n_a if um == accent_mat else n_m) - 1, base_t + 1))
        elif lit > 0.14:
            c.P(x, y, mat, min(n_m - 1, base_t))
        elif lit > -0.28:
            c.P(x, y, mat, max(1, base_t - 1))
        else:
            c.P(x, y, mat, max(1, base_t - 2))

    for (x, y), (k, dx, dy, d) in pts.items():
        up = pts.get((x, y - 1))
        if up and up[0] != k and dy < -0.15 and d > 0.52:
            g = c.get(x, y - 1)
            if g:
                c.P(x, y - 1, g[0], max(1, g[1] - 1))
        dn_out, rt_out, up_out = (x, y + 1) not in pts, (x + 1, y) not in pts, (x, y - 1) not in pts
        if dn_out or (rt_out and not up_out):
            c.P(x, y, mat, max(1, base_t - 2))
            if cast_lip and dn_out and c.on(x, y + 1):
                below = c.get(x, y + 1)
                if below and below[0] not in ("glass", "teal", "blue"):
                    c.P(x, y + 1, below[0], max(0, below[1] - 1))


def apply_selective_outline(c: MaterialCanvas, *, skip_mats: set[str] | None = None) -> None:
    """Derek Yu v3.1 sel-out: shade bottom/right overhangs only; keep top-left crowns lit."""
    skip = skip_mats or set()
    snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
    for y in range(c.h):
        for x in range(c.w):
            cur = snap[y][x]
            if cur is None or cur[0] in skip:
                continue
            mat, t = cur
            up_e = y == 0 or snap[y - 1][x] is None
            lf_e = x == 0 or snap[y][x - 1] is None
            dn_e = y == c.h - 1 or snap[y + 1][x] is None
            rt_e = x == c.w - 1 or snap[y][x + 1] is None
            if dn_e:
                c.P(x, y, mat, 0 if rt_e else min(t, 1))
            elif rt_e and not up_e:
                c.P(x, y, mat, min(t, 1))
            elif (up_e or lf_e) and t < 2:
                c.P(x, y, mat, 2)


def carve_fissure(c: MaterialCanvas, pts: list[tuple[int, int]], shade_mat: str = "ibushi") -> None:
    """Carve a chunky 2px rock crevice with a 1px lit catch-edge on its right lip."""
    for (x, y) in pts:
        c.P(x, y, shade_mat, 0)
        c.P(x + 1, y, shade_mat, 1)
        g = c.get(x + 2, y)
        if g and g[0] in ("stone", "ibushi", "pavement"):
            c.P(x + 2, y, g[0], min(c.ramp_len(g[0]) - 1, g[1] + 1))


def build_mana_spring(ramps: PaletteRamps) -> MaterialCanvas:
    """hg-w05-water-mana-spring (48x48, 3x3, formClass=B, decal=False)."""
    c = MaterialCanvas(48, 48, ramps)
    sculpt_slab(c, [(18, 6), (31, 5), (35, 9), (33, 14), (17, 14)], 6, top_t=4, wall_mat="ibushi", wall_t=2, seed=12)
    sculpt_slab(c, [(31, 8), (41, 10), (44, 16), (39, 20), (30, 16)], 7, top_t=4, wall_t=2, seed=23)
    sculpt_slab(c, [(6, 4), (17, 3), (21, 7), (19, 13), (9, 14), (5, 9)], 9, top_t=5, wall_t=3, seed=31)
    sculpt_slab(c, [(3, 15), (11, 14), (13, 22), (12, 30), (5, 31), (2, 23)], 7, top_t=5, wall_t=3, seed=41)
    sculpt_slab(c, [(36, 16), (44, 17), (46, 25), (43, 32), (36, 30), (35, 22)], 7, top_t=4, wall_mat="ibushi", wall_t=2, seed=53)

    c.poly([(11, 13), (22, 11), (34, 13), (38, 18), (37, 22), (10, 22)], lambda x, y: ("ibushi", 1 if x < 26 else 0))
    for rx in range(13, 35, 7):
        c.R(rx, 13, 3, 3, "stone", 2)

    pool_pts = [(11, 16), (22, 14), (34, 16), (38, 21), (37, 28), (29, 32), (16, 32), (10, 27), (9, 20)]

    def water_shader(x: int, y: int) -> tuple[str, int]:
        dx, dy = (x - 21.5) / 13.5, (y - 23.0) / 8.5
        r2 = dx * dx + dy * dy
        if y <= 16 or (x <= 12 and y <= 20):
            return ("glass", 2)
        if r2 < 0.14:
            return ("glass", 6)
        if r2 < 0.36:
            return ("glass", 5)
        if r2 < 0.66:
            return ("teal", 4) if y >= 24 else ("glass", 4)
        return ("glass", 3)

    c.poly(pool_pts, water_shader)
    # Springhead trickle cascade & contiguous surface shimmer bars
    c.R(14, 11, 3, 6, "glass", 5)
    c.VL(15, 11, 6, "coolwhite", 5)
    c.R(13, 17, 5, 2, "glass", 6)
    c.HL(14, 17, 3, "coolwhite", 5)
    c.HL(19, 20, 7, "glass", 6)
    c.HL(20, 22, 6, "coolwhite", 5)
    c.HL(25, 25, 6, "glass", 5)
    c.HL(14, 26, 6, "teal", 4)
    c.HL(21, 28, 9, "glass", 5)

    sculpt_slab(c, [(23, 30), (38, 28), (42, 32), (38, 35), (23, 35)], 8, top_t=4, wall_mat="ibushi", wall_t=2, seed=67)
    sculpt_slab(c, [(7, 29), (24, 30), (26, 34), (22, 36), (9, 35), (6, 32)], 8, top_t=5, wall_t=3, seed=79)
    c.HL(14, 30, 9, "glass", 5)
    c.HL(25, 29, 9, "teal", 4)
    carve_fissure(c, [(24, y) for y in range(34, 43)])
    c.R(24, 34, 2, 5, "glass", 5)
    c.P(24, 35, "coolwhite", 5)

    sculpt_moss_pad(c, [(8.5, 12.0, 4.2, 3.0), (12.5, 13.0, 3.6, 2.6), (6.5, 14.5, 3.2, 2.5)], accent_mat="teal", seed=101)
    sculpt_moss_pad(c, [(33.0, 10.5, 4.0, 2.8), (37.0, 12.0, 3.5, 2.5)], seed=109)
    sculpt_moss_pad(c, [(8.5, 33.0, 3.8, 2.5), (12.0, 34.5, 3.2, 2.3)], seed=117)
    sculpt_moss_pad(c, [(37.5, 31.5, 3.6, 2.5), (40.5, 33.0, 2.8, 2.2)], mat="moss", accent_mat="foliage", base_t=3, seed=125)

    apply_selective_outline(c)
    c.foot_shadow(7, 43, 34, h=2, mat="ink", t=0)
    return c


def build_slate_ledge(ramps: PaletteRamps) -> MaterialCanvas:
    """hg-w05-rock-slate-ledge (48x32, 3x2, formClass=B, decal=False)."""
    c = MaterialCanvas(48, 32, ramps)
    sculpt_slab(c, [(35, 15), (44, 16), (46, 20), (42, 23), (34, 21)], 6, top_t=4, wall_mat="ibushi", wall_t=2, seed=14)
    sculpt_slab(c, [(12, 14), (36, 13), (41, 18), (37, 22), (16, 23), (11, 19)], 6, top_t=4, wall_t=2, seed=28, split_x=27)
    sculpt_slab(c, [(22, 4), (33, 3), (37, 7), (34, 11), (21, 11)], 7, top_t=5, wall_mat="ibushi", wall_t=2, seed=37)
    sculpt_slab(c, [(5, 3), (23, 2), (27, 6), (24, 11), (9, 12), (3, 8)], 8, top_t=5, wall_t=3, seed=49, split_x=17)
    sculpt_slab(c, [(2, 13), (11, 12), (14, 16), (11, 20), (4, 20), (1, 16)], 7, top_t=5, wall_t=3, seed=63)

    c.R(14, 18, 12, 2, "ibushi", 2)
    c.R(25, 16, 10, 2, "ibushi", 2)
    carve_fissure(c, [(16, y) for y in range(12, 20)])
    carve_fissure(c, [(25, y) for y in range(22, 29)])

    sculpt_moss_pad(c, [(21.0, 9.5, 5.0, 3.0), (26.0, 10.5, 4.5, 3.2), (24.0, 13.5, 3.6, 3.0), (30.5, 10.0, 3.8, 2.6)], accent_mat="teal", seed=81)
    sculpt_moss_pad(c, [(7.5, 4.5, 4.2, 2.6), (12.0, 5.0, 3.4, 2.3)], mat="moss", accent_mat="foliage", seed=93)
    sculpt_moss_pad(c, [(14.5, 20.5, 4.5, 2.7), (19.0, 21.5, 3.8, 2.5)], seed=107)
    sculpt_moss_pad(c, [(37.5, 18.5, 3.8, 2.5), (41.0, 19.8, 3.0, 2.2)], accent_mat="teal", base_t=3, seed=119)

    apply_selective_outline(c)
    c.foot_shadow(3, 27, 11, h=2, mat="ink", t=0)
    c.foot_shadow(13, 28, 29, h=2, mat="ink", t=0)
    return c


def build_rune_outcrop(ramps: PaletteRamps) -> MaterialCanvas:
    """hg-w05-rock-rune-outcrop (32x32, 2x2, formClass=B, decal=False)."""
    c = MaterialCanvas(32, 32, ramps)
    sculpt_slab(c, [(14, 4), (25, 5), (29, 10), (26, 15), (14, 15)], 13, top_t=4, wall_t=2, seed=17, split_x=21)
    sculpt_slab(c, [(4, 3), (15, 2), (17, 8), (15, 14), (6, 13), (3, 8)], 14, top_t=5, wall_t=3, seed=29, split_x=11)
    sculpt_slab(c, [(2, 17), (10, 16), (12, 20), (9, 22), (2, 21)], 6, top_t=5, wall_t=3, seed=43)
    sculpt_slab(c, [(22, 18), (29, 18), (30, 22), (26, 23), (21, 21)], 5, top_t=3, wall_mat="ibushi", wall_t=1, seed=59)

    # Recessed diagonal mana-leyline fissure across 3/4 top table & forked down front cliff
    top_crack = [(11, 4), (12, 5), (13, 6), (14, 7), (15, 8), (16, 9), (16, 10), (15, 11), (15, 12), (15, 13)]
    front_crack = [(15, 14), (15, 15), (14, 16), (14, 17), (14, 18), (15, 19), (15, 20), (14, 21), (13, 22), (13, 23), (13, 24), (13, 25)]
    branch_r = [(16, 18), (17, 18), (18, 19), (19, 19), (20, 18), (20, 17)]
    top_fork = [(17, 7), (18, 7), (19, 6), (20, 6)]

    for (cx, cy) in top_crack + front_crack:
        c.R(cx - 1, cy, 4, 1, "ibushi", 1)
    for (cx, cy) in branch_r + top_fork:
        c.R(cx - 1, cy - 1, 3, 3, "ibushi", 1)

    for (cx, cy) in top_crack:
        c.P(cx, cy, "coolwhite" if cy in (7, 8, 11) else "glass", 5 if cy in (7, 8, 11) else 6)
        c.P(cx + 1, cy, "teal", 4)
        c.P(cx + 2, cy, "stone", 6)
    for (cx, cy) in top_fork:
        c.P(cx, cy, "glass", 5)
        c.P(cx, cy + 1, "teal", 4)

    for (cx, cy) in front_crack:
        c.P(cx, cy, "coolwhite" if cy in (15, 18, 21) else "glass", 5 if cy in (15, 18, 21) else 6)
        c.P(cx + 1, cy, "glass", 5 if cy < 22 else 4)
    for (cx, cy) in branch_r:
        c.P(cx, cy, "glass", 5)
        c.P(cx, cy + 1, "teal", 4)

    sculpt_moss_pad(c, [(5.8, 5.2, 3.0, 2.1), (8.2, 4.6, 2.3, 1.8)], seed=71)
    sculpt_moss_pad(c, [(24.5, 8.2, 3.2, 2.4), (26.5, 10.6, 2.6, 2.2)], accent_mat="teal", seed=83)
    sculpt_moss_pad(c, [(5.5, 18.5, 3.2, 2.2), (8.5, 19.5, 2.5, 2.0)], mat="moss", accent_mat="foliage", seed=97)

    apply_selective_outline(c, skip_mats={"glass", "coolwhite"})
    c.foot_shadow(3, 28, 25, h=2, mat="ink", t=0)
    return c


def build_step_stones(ramps: PaletteRamps) -> MaterialCanvas:
    """hg-w05-water-step-stones (32x32, 2x2, formClass=C, decal=True)."""
    c = MaterialCanvas(32, 32, ramps)

    def paint_ripple_ring(cx: float, cy: float, rx: float, ry: float) -> None:
        for y in range(max(1, int(cy - ry - 2)), min(31, int(cy + ry + 3))):
            for x in range(max(1, int(cx - rx - 2)), min(31, int(cx + rx + 3))):
                d = math.hypot((x + 0.5 - cx) / rx, (y + 0.5 - cy) / ry)
                if d <= 1.12:
                    if d > 0.92:
                        c.P(x, y, "glass", 5 if (x // 3 + y // 2) % 2 == 0 else 4)
                    elif d > 0.74:
                        c.P(x, y, "teal", 3)
                    else:
                        c.P(x, y, "glass", 4)

    paint_ripple_ring(20.5, 10.0, 8.4, 5.2)
    paint_ripple_ring(8.2, 11.5, 5.6, 4.1)
    paint_ripple_ring(10.8, 21.8, 8.2, 5.4)
    paint_ripple_ring(23.8, 21.5, 5.8, 4.2)

    c.HL(16, 4, 8, "glass", 6)
    c.HL(24, 13, 4, "glass", 6)
    c.HL(6, 26, 8, "glass", 6)
    c.HL(14, 27, 5, "glass", 5)
    c.HL(21, 25, 5, "glass", 6)
    c.HL(3, 14, 5, "glass", 5)

    sculpt_slab(c, [(14, 6), (22, 5), (27, 7), (26, 11), (20, 12), (13, 10)], 2, top_t=5, wall_t=2, shade_mat="glass", seed=13)
    sculpt_slab(c, [(4, 9), (9, 8), (12, 10), (10, 13), (4, 13)], 2, top_t=5, wall_t=2, shade_mat="glass", seed=27)
    sculpt_slab(c, [(4, 18), (13, 17), (18, 19), (16, 23), (8, 24), (4, 21)], 2, top_t=5, wall_t=2, shade_mat="glass", seed=39)
    sculpt_slab(c, [(20, 19), (26, 18), (28, 20), (27, 23), (21, 23)], 2, top_t=4, wall_t=2, shade_mat="glass", seed=51)

    c.HL(16, 14, 8, "coolwhite", 5)
    c.HL(6, 26, 8, "coolwhite", 5)
    c.HL(22, 25, 4, "glass", 6)

    sculpt_moss_pad(c, [(16.5, 7.5, 2.8, 1.9), (19.2, 7.0, 2.2, 1.6)], mat="moss", accent_mat="foliage", seed=61, cast_lip=False)
    sculpt_moss_pad(c, [(6.5, 19.8, 3.0, 1.9), (9.5, 19.2, 2.3, 1.7)], seed=73, cast_lip=False)
    sculpt_moss_pad(c, [(24.5, 20.0, 2.4, 1.7)], mat="moss", accent_mat="teal", seed=89, cast_lip=False)
    return c


def main() -> None:
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    targets = {
        "hg-w05-water-mana-spring": build_mana_spring,
        "hg-w05-rock-slate-ledge": build_slate_ledge,
        "hg-w05-rock-rune-outcrop": build_rune_outcrop,
        "hg-w05-water-step-stones": build_step_stones,
    }
    for sprite_id, builder in targets.items():
        canvas = builder(ramps)
        canvas.save(OUT_DIR / f"{sprite_id}.png")


if __name__ == "__main__":
    main()
