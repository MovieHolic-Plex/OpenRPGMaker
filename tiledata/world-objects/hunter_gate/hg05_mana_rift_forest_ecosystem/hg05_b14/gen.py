#!/usr/bin/env python3
"""Generator for hunter_gate hg05_b14 (4 forest logs & mana-core stump sprites)."""
from __future__ import annotations

import math
import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/hunter-gate.json"
OUT_DIR = REPO_ROOT / "tiledata/world-objects/hunter_gate/hg05_mana_rift_forest_ecosystem/hg05_b14/pieces"


def directional_selout(
    c: MaterialCanvas,
    *,
    sun_keep: tuple[str, ...] = ("glass", "coolwhite", "teal", "foliage", "moss", "blue"),
) -> None:
    """Derek Yu v3.1 selective outlining: open sunlit top-left crowns, dark shaded overhangs."""
    snap_m = [row[:] for row in c.m_grid]
    snap_t = [row[:] for row in c.t_grid]
    for y in range(c.h):
        for x in range(c.w):
            mi = snap_m[y][x]
            if mi < 0:
                continue
            mat = c.mats[mi]
            if mat == "ink":
                continue
            up = y == 0 or snap_m[y - 1][x] < 0
            dn = y == c.h - 1 or snap_m[y + 1][x] < 0
            lf = x == 0 or snap_m[y][x - 1] < 0
            rt = x == c.w - 1 or snap_m[y][x + 1] < 0
            if not (up or dn or lf or rt):
                continue
            t, n = snap_t[y][x], c.nt[mi]
            if dn and y >= c.h - 8:
                c.P(x, y, mat, 0 if n <= 6 else 1)
            elif dn:
                c.P(x, y, mat, max(2, t - 1) if mat in sun_keep else min(t, 1))
            elif rt and not up:
                c.P(x, y, mat, max(2, t - 1) if mat in ("glass", "coolwhite") else min(t, 1))
            elif up or lf:
                c.P(x, y, mat, max(2, t) if mat in sun_keep else max(2, min(t, n - 3)))


def paint_crystal_shard(
    c: MaterialCanvas,
    pts_left: list[tuple[float, float]],
    pts_right: list[tuple[float, float]],
    *,
    mat: str = "glass",
    lit_t: int = 5,
    shade_t: int = 2,
    tip_mat: str = "coolwhite",
    tip_t: int = 5,
) -> None:
    """Paint a chunky 2-facet 3/4 mana crystal prism with crisp specular spine."""
    c.poly(pts_right, lambda x, y: (mat, shade_t + (1 if (x + y) // 3 % 2 == 0 else 0)))
    c.poly(pts_left, lambda x, y: (mat, lit_t))
    ax, ay = int(round(pts_left[0][0])), int(round(pts_left[0][1]))
    c.R(ax - 1, ay + 1, 2, 2, tip_mat, tip_t)
    c.R(ax - 1, ay + 3, 2, 2, mat, min(c.ramp_len(mat) - 1, lit_t + 1))


def paint_root_tendril(
    c: MaterialCanvas,
    pts: list[tuple[int, int]],
    *,
    th: int = 3,
    mat: str = "wood",
    lit_t: int = 4,
    mid_t: int = 2,
    dark_t: int = 1,
) -> None:
    """Chunky 3-4px root or branch with top-left lit edge and bottom-right shaded underside."""
    for i in range(len(pts) - 1):
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for k in range(steps + 1):
            px = round(x0 + (x1 - x0) * k / steps)
            py = round(y0 + (y1 - y0) * k / steps)
            for dy in range(th):
                for dx in range(th):
                    tone = lit_t if (dx == 0 and dy == 0) else (dark_t if (dy == th - 1 or dx == th - 1) else mid_t)
                    c.P(px + dx, py + dy, mat, tone)


def paint_ground_shadow(c: MaterialCanvas, y_pad: int = 2) -> None:
    """Cast a 2px grounded opaque ink contact shadow beneath the bottom silhouette."""
    snap = [row[:] for row in c.m_grid]
    for x in range(1, c.w - 1):
        bot = next((y for y in range(c.h - 1, c.h // 2 - 1, -1) if snap[y][x] >= 0), -1)
        if bot >= 0:
            for dy in range(1, y_pad + 1):
                sy = bot + dy
                if sy < c.h and c.m_grid[sy][x] < 0:
                    c.P(x, sy, "ink", 0 if dy == 1 else 1)


def build_uprooted_giant(ramps: PaletteRamps) -> MaterialCanvas:
    """hg-w05-log-uprooted-giant (64x48): Toppled 3/4 trunk + flared earth/crystal rootball + moss."""
    c = MaterialCanvas(64, 48, ramps)
    soil_lobes = [(12, 14, 5.5), (16, 10, 4.8), (9, 20, 5.8), (8, 28, 5.5), (11, 35, 5.2), (16, 38, 4.8)]
    c.blob(soil_lobes, "soil", base=3, s=11, rim=None)
    c.ell(
        17.5,
        24.5,
        7.5,
        14.5,
        lambda x, y, dx, dy, d: (
            tex_cluster(x, y, "earth", 3 if dx < 0 and dy < 0 else 2, s=19, scale=3, amt=0.32)
            if d < 0.72
            else ("soil", 1 if (dx > 0.2 or dy > 0.3) else 3)
        ),
    )

    for x in range(18, 58):
        t_prog = (x - 18) / 40.0
        y_top = int(round(17 + t_prog * 3.0 + (1 if 34 <= x <= 42 else 0)))
        y_mid = y_top + 9
        y_bot = y_top + 21 - int(t_prog * 2.0)
        if x >= 52:
            notch = x - 51
            y_top += notch // 3
            y_bot -= notch // 2
        for y in range(y_top, y_bot + 1):
            if y <= y_mid:
                band = ((y - y_top) + (x // 6)) % 4
                base_t = 5 if (y < y_top + 4 or y == y_mid) else (3 if (band == 2 and x % 9 < 6) else 4)
                c.P(x, y, *tex_cluster(x, y, "wood", base_t, s=31, scale=4, amt=0.25))
            else:
                fy, fh = y - y_mid, max(1, y_bot - y_mid)
                base_t = 3 if fy <= 2 else (2 if fy < fh - 2 else 1)
                if fy == 1:
                    c.P(x, y, "wood", 2)
                elif (fy in (4, 5) and (x // 5) % 3 == 1) or (fy in (8, 9) and (x // 6) % 2 == 0):
                    c.P(x, y, "darkwood", 1)
                else:
                    c.P(x, y, *tex_cluster(x, y, "wood", base_t, s=47, scale=3, amt=0.28))

    c.ell(
        54.5,
        29.5,
        4.2,
        8.5,
        lambda x, y, dx, dy, d: (
            ("wood", 1 if dy > 0.3 else 3)
            if d > 0.74
            else (("darkwood", 1) if d < 0.16 else ("cedar", 5 if (dx < 0 and dy < 0.2) else 3))
        ),
    )
    c.R(55, 21, 5, 2, "cedar", 5)
    c.R(55, 23, 4, 1, "wood", 3)
    c.R(56, 33, 5, 2, "cedar", 4)
    c.R(56, 35, 4, 1, "darkwood", 1)

    paint_root_tendril(c, [(19, 17), (15, 11), (11, 6), (8, 4)], th=3, mat="wood", lit_t=5, mid_t=3, dark_t=1)
    paint_root_tendril(c, [(13, 18), (7, 15), (3, 13)], th=3, mat="wood", lit_t=5, mid_t=3, dark_t=1)
    paint_root_tendril(c, [(11, 27), (5, 28), (2, 30)], th=3, mat="wood", lit_t=4, mid_t=2, dark_t=1)
    paint_root_tendril(c, [(14, 35), (9, 39), (5, 41)], th=3, mat="darkwood", lit_t=4, mid_t=2, dark_t=0)
    paint_root_tendril(c, [(21, 33), (24, 39), (29, 42)], th=3, mat="wood", lit_t=4, mid_t=2, dark_t=1)
    paint_root_tendril(c, [(37, 36), (40, 41), (45, 42)], th=3, mat="darkwood", lit_t=4, mid_t=2, dark_t=0)

    paint_crystal_shard(c, [(13, 13), (10, 19), (15, 21)], [(13, 13), (15, 21), (19, 19)], mat="glass", lit_t=5, shade_t=3)
    paint_crystal_shard(c, [(17, 22), (14, 28), (18, 29)], [(17, 22), (18, 29), (23, 26)], mat="glass", lit_t=6, shade_t=3)
    paint_crystal_shard(
        c, [(12, 29), (9, 34), (14, 35)], [(12, 29), (14, 35), (17, 32)], mat="teal", lit_t=4, shade_t=2, tip_mat="glass", tip_t=6
    )
    paint_crystal_shard(c, [(54, 26), (52, 30), (56, 30)], [(54, 26), (56, 30), (59, 28)], mat="glass", lit_t=5, shade_t=3)

    moss_lobes = [(27, 19, 4.4), (32, 18, 5.0), (38, 19, 4.8), (43, 21, 4.2), (34, 23, 3.8), (23, 16, 3.6)]
    for mx, my, mr in moss_lobes:
        for dx in range(-int(mr), int(mr) + 1):
            if c.on(int(mx + dx), int(my + mr)):
                c.shift(int(mx + dx), int(my + mr), -2)
    c.blob(moss_lobes, "foliage", base=4, s=61, rim=None)
    c.R(30, 15, 4, 2, "foliage", 5)
    c.R(25, 16, 3, 2, "foliage", 5)
    c.R(36, 16, 4, 2, "moss", 4)

    directional_selout(c)
    paint_ground_shadow(c, y_pad=2)
    return c


def build_nurse_moss_log(ramps: PaletteRamps) -> MaterialCanvas:
    """hg-w05-log-nurse-moss (48x32): Decaying 3/4 horizontal log + end-grain + teal moss + blue shelf fungi."""
    c = MaterialCanvas(48, 32, ramps)
    for x in range(5, 41):
        sag = 1 if 18 <= x <= 30 else 0
        y_top, y_mid = 9 + sag, 16 + sag
        y_bot = 25 + (1 if 14 <= x <= 34 else 0)
        if x < 8:
            y_top += (8 - x) // 2
            y_bot -= (7 - x) // 2
        for y in range(y_top, y_bot + 1):
            if y <= y_mid:
                c.P(x, y, *tex_cluster(x, y, "wood", 4 if y < y_mid else 5, s=13, scale=3, amt=0.25))
            else:
                fy = y - y_mid
                base_t = 3 if fy <= 2 else (2 if fy <= 6 else 1)
                if (fy in (3, 4) and (x // 5) % 2 == 1) or (fy in (6, 7) and (x // 6) % 2 == 0):
                    c.P(x, y, "darkwood", 1)
                else:
                    c.P(x, y, *tex_cluster(x, y, "wood", base_t, s=23, scale=3, amt=0.28))

    c.R(7, 21, 5, 3, "darkwood", 0)
    c.R(8, 20, 4, 1, "darkwood", 2)
    paint_root_tendril(c, [(8, 23), (5, 25), (3, 26)], th=3, mat="wood", lit_t=4, mid_t=2, dark_t=1)
    paint_root_tendril(c, [(31, 24), (34, 26)], th=3, mat="darkwood", lit_t=3, mid_t=2, dark_t=0)

    c.ell(
        39.5,
        18.0,
        4.6,
        7.8,
        lambda x, y, dx, dy, d: (
            ("wood", 1 if (dx > 0.2 or dy > 0.3) else 3)
            if d > 0.74
            else (
                ("darkwood", 0 if dy < 0 else 1)
                if d < 0.14
                else (("cedar", 3) if 0.34 <= d <= 0.50 else ("cedar", 5 if (dx < 0.1 and dy < 0.1) else 4))
            )
        ),
    )

    teal_lobes = [(11, 11, 4.2), (16, 10, 4.8), (22, 11, 5.0), (28, 11, 4.6), (34, 12, 4.0), (19, 14, 4.0), (26, 15, 3.8)]
    for mx, my, mr in teal_lobes:
        for dx in range(-int(mr), int(mr) + 1):
            if c.on(int(mx + dx), int(my + mr)):
                c.shift(int(mx + dx), int(my + mr), -2)
    c.blob(teal_lobes, "teal", base=3, s=41, rim=None)
    c.R(14, 7, 4, 2, "teal", 5)
    c.R(20, 8, 5, 2, "teal", 4)
    c.R(26, 8, 4, 2, "teal", 4)
    c.R(9, 9, 3, 2, "foliage", 5)
    c.R(17, 13, 4, 2, "teal", 4)

    for sx, sy, sw, sh in [(12, 17, 7, 3), (15, 21, 6, 3), (24, 18, 8, 3), (28, 22, 6, 3), (38, 20, 5, 3)]:
        c.HL(sx + 1, sy + sh, sw - 1, "darkwood", 0)
        c.HL(sx + 1, sy, sw - 2, "glass", 6)
        c.HL(sx, sy + 1, sw, "blue", 5)
        c.HL(sx + 1, sy + 1, max(2, sw // 2), "glass", 5)
        c.HL(sx, sy + 2, sw, "blue", 2)
        c.P(sx + sw - 1, sy + 1, "blue", 3)

    directional_selout(c)
    paint_ground_shadow(c, y_pad=2)
    return c


def build_stump_mana_core(ramps: PaletteRamps) -> MaterialCanvas:
    """hg-w05-stump-mana-core (32x32): Chunky 3/4 ancient stump + top ring plane + cyan mana crystal core."""
    c = MaterialCanvas(32, 32, ramps)
    for y in range(11, 27):
        flare = max(0, (y - 18) // 2)
        x0, x1 = 6 - flare, 25 + flare
        for x in range(x0, x1 + 1):
            nx = (x - 15.5) / max(1.0, (x1 - x0) * 0.5)
            if (x in (10, 11) and y >= 16) or (x in (16, 17) and y >= 17):
                c.P(x, y, "darkwood", 1)
            elif x in (21, 22) and y >= 16:
                c.P(x, y, "darkwood", 0)
            else:
                base_t = 4 if nx < -0.35 else (3 if nx < 0.2 else (2 if nx < 0.6 else 1))
                c.P(x, y, *tex_cluster(x, y, "wood", base_t, s=71, scale=3, amt=0.25))

    paint_root_tendril(c, [(7, 22), (4, 25), (2, 27)], th=3, mat="wood", lit_t=5, mid_t=3, dark_t=1)
    paint_root_tendril(c, [(12, 23), (10, 27), (8, 28)], th=3, mat="wood", lit_t=4, mid_t=3, dark_t=1)
    paint_root_tendril(c, [(19, 23), (20, 27), (22, 28)], th=3, mat="wood", lit_t=3, mid_t=2, dark_t=1)
    paint_root_tendril(c, [(24, 22), (27, 25), (29, 27)], th=3, mat="darkwood", lit_t=3, mid_t=1, dark_t=0)

    c.ell(
        15.5,
        11.5,
        9.8,
        4.8,
        lambda x, y, dx, dy, d: (
            ("wood", 2 if (dy < 0 and dx > 0) else (4 if dy > 0 and dx < 0.3 else 3))
            if d > 0.76
            else (
                ("glass", 4)
                if d < 0.30
                else (("cedar", 3) if 0.48 <= d <= 0.60 else ("cedar", 6 if (dx < 0.1 and dy > -0.2) else 4))
            )
        ),
    )
    for x in range(8, 24):
        ly = 12 + int(round(4.8 * math.sqrt(max(0.0, 1.0 - ((x - 15.5) / 9.8) ** 2))))
        if c.on(x, ly):
            c.P(x, ly, "darkwood", 1)

    c.R(9, 11, 3, 2, "teal", 4)
    c.R(20, 12, 3, 2, "teal", 4)
    c.R(14, 15, 2, 5, "glass", 5)
    c.P(16, 16, "teal", 3)
    c.blob([(7, 19, 2.6), (9, 20, 2.4), (5, 21, 2.2)], "foliage", base=4, s=83, rim=None)

    paint_crystal_shard(
        c, [(12, 4), (10, 11), (13, 12)], [(12, 4), (13, 12), (15, 11)], mat="teal", lit_t=5, shade_t=3, tip_mat="glass", tip_t=6
    )
    paint_crystal_shard(c, [(19, 5), (17, 11), (19, 12)], [(19, 5), (19, 12), (22, 11)], mat="glass", lit_t=5, shade_t=2)
    paint_crystal_shard(c, [(15, 2), (13, 12), (16, 13)], [(15, 2), (16, 13), (19, 12)], mat="glass", lit_t=6, shade_t=3)
    paint_crystal_shard(c, [(11, 8), (9, 13), (12, 13)], [(11, 8), (12, 13), (14, 12)], mat="glass", lit_t=5, shade_t=3)

    directional_selout(c)
    paint_ground_shadow(c, y_pad=2)
    return c


def build_split_prism_log(ramps: PaletteRamps) -> MaterialCanvas:
    """hg-w05-log-split-prism (48x32): Split 3/4 darkwood trunk revealing crystalline cyan heartwood inside top cleft."""
    c = MaterialCanvas(48, 32, ramps)
    for x in range(5, 43):
        arch = 1 if 16 <= x <= 32 else 0
        y0, y1 = 6 + arch + (1 if x < 8 or x > 39 else 0), 13 + arch
        for y in range(y0, y1 + 1):
            if y <= y0 + 4:
                c.P(x, y, *tex_cluster(x, y, "wood", 4 if y < y0 + 2 else 3, s=91, scale=4, amt=0.25))
            else:
                c.P(x, y, "cedar", 4 if y == y0 + 5 else 3)

    for x in range(7, 41):
        arch = 1 if 16 <= x <= 32 else 0
        for y in range(11 + arch, 18 + arch):
            band = (x // 4 + y // 2) % 3
            c.P(x, y, "glass" if band != 1 else "teal", 5 if y <= 13 + arch else (4 if band == 0 else 3))

    for tx, ty, lx, ly, mx, my, rx, ry, smat, l_t, s_t in [
        (12, 8, 10, 15, 13, 15, 16, 14, "teal", 5, 2),
        (18, 6, 15, 15, 19, 16, 22, 14, "glass", 6, 3),
        (25, 7, 22, 16, 26, 17, 29, 15, "glass", 5, 3),
        (31, 6, 28, 16, 32, 17, 35, 14, "teal", 5, 3),
        (36, 9, 34, 15, 37, 16, 40, 14, "glass", 6, 3),
    ]:
        paint_crystal_shard(c, [(tx, ty), (lx, ly), (mx, my)], [(tx, ty), (mx, my), (rx, ry)], mat=smat, lit_t=l_t, shade_t=s_t)

    for x in range(4, 42):
        dip = 1 if 17 <= x <= 31 else 0
        y_top = 15 + dip + (1 if 22 <= x <= 27 else 0) + max(0, (8 - x) // 2)
        y_lip = y_top + 3
        y_bot = 25 + (1 if 12 <= x <= 34 else 0) - max(0, 7 - x)
        for y in range(y_top, y_bot + 1):
            if y == y_top:
                c.P(x, y, "cedar", 5 if (x // 3) % 2 == 0 else 4)
            elif y <= y_lip:
                c.P(x, y, "darkwood", 5 if y == y_lip else 4)
            else:
                fy = y - y_lip
                if (fy in (2, 3) and (x // 6) % 2 == 1) or fy >= 5:
                    c.P(x, y, "darkwood", 1 if fy < 6 else 0)
                else:
                    c.P(x, y, *tex_cluster(x, y, "darkwood", 3 if fy <= 2 else 2, s=107, scale=3, amt=0.30))

    c.ell(41.0, 12.0, 3.2, 4.2, lambda x, y, dx, dy, d: ("darkwood", 1) if d > 0.72 else ("cedar", 4 if dx < 0 else 3))
    c.ell(40.5, 20.5, 3.6, 4.8, lambda x, y, dx, dy, d: ("darkwood", 1) if d > 0.72 else ("cedar", 5 if (dx < 0 and dy < 0) else 3))
    c.R(38, 14, 5, 3, "glass", 5)
    c.R(40, 15, 4, 2, "teal", 4)
    c.R(39, 13, 3, 2, "coolwhite", 5)

    c.blob([(8, 9, 2.8), (11, 8, 2.6), (6, 11, 2.5), (9, 12, 2.3)], "moss", base=3, s=113, rim=None)
    paint_root_tendril(c, [(10, 23), (7, 25), (4, 26)], th=3, mat="darkwood", lit_t=4, mid_t=2, dark_t=0)

    directional_selout(c)
    paint_ground_shadow(c, y_pad=2)
    return c


def main() -> None:
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    targets = {
        "hg-w05-log-uprooted-giant.png": build_uprooted_giant,
        "hg-w05-log-nurse-moss.png": build_nurse_moss_log,
        "hg-w05-stump-mana-core.png": build_stump_mana_core,
        "hg-w05-log-split-prism.png": build_split_prism_log,
    }
    for fname, builder in targets.items():
        canvas = builder(ramps)
        canvas.save(OUT_DIR / fname)


if __name__ == "__main__":
    main()
