#!/usr/bin/env python3
"""wf03_b29 — wild_frontier Hyrule living forest ecosystem (4 sprites, <=480 lines).

OPRN v5 + Derek Yu v3.1 craft:
- Multi-lobed 3D faceted limestone & stepped 2-5px keyaki moss tufts (zero blob()/ellipse circles).
- True 30-45% 3/4 top planes; staggered Y-depth arch with visible inner soffit & side-wall.
- Selective outlining (sunlit top-left crowns stay bright; bottom-right overhangs & crevices dark).
- Contiguous 3-8px value clusters, zero 1px hash noise, zero #000000.
"""
from __future__ import annotations

from pathlib import Path
import sys

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = REPO_ROOT / "tiledata/world-objects/wild_frontier/wf03_hyrule_living_forest_ecosystem/wf03_b29/pieces"
TARGETS = (
    "wf-w03-rock-root-giant",
    "wf-w03-water-fairy-spring",
    "wf-w03-rock-moss-arch",
    "wf-w03-rock-stepped-outcrop",
)


def rock_mass(
    c: MaterialCanvas,
    top_pts: list[tuple[float, float]],
    front_h: int,
    *,
    mat: str = "stone",
    top_t: int = 5,
    front_t: int = 3,
    seed: int = 1,
) -> None:
    """Faceted 3/4 limestone block with 30-45% top plane, 1px sunlit bevel, and striated cliff face."""
    xs = [int(round(p[0])) for p in top_pts]
    x_min, x_max = min(xs), max(xs)
    w_span = max(1, x_max - x_min)

    tmp = MaterialCanvas(c.w, c.h, {"m": [(40, 40, 50), (80, 80, 90)]})
    tmp.poly(top_pts, lambda x, y: ("m", 1))
    mask: set[tuple[int, int]] = set()
    col_top: dict[int, int] = {}
    col_bot: dict[int, int] = {}
    for y in range(c.h):
        for x in range(c.w):
            if tmp.on(x, y):
                mask.add((x, y))
                col_top[x] = min(y, col_top.get(x, y))
                col_bot[x] = max(y, col_bot.get(x, y))

    for x, yb in sorted(col_bot.items()):
        nx = (x - x_min) / float(w_span)
        rag = ((x // 4 + seed) % 3) - 1
        fh = max(3, front_h + rag - (2 if nx > 0.78 else 0))
        base_ft = front_t + (1 if nx < 0.28 else 0 if nx < 0.68 else -1)
        for dy in range(1, fh + 1):
            py = yb + dy
            if dy == 1 or dy >= fh - 1:
                t = max(1, base_ft - 1)
            else:
                band = ((x + seed * 3) // 5 + (py // 3)) % 4
                dt = 1 if (band == 0 and nx < 0.62) else (-1 if band == 2 else 0)
                t = max(1, min(top_t, base_ft + dt))
            c.P(x, py, mat, t)

    hi_max = c.ramp_len(mat) - 1
    for x, y in mask:
        nx = (x - x_min) / float(w_span)
        if y == col_bot[x] and nx < 0.84:
            t = min(hi_max, top_t + 1)
        elif y == col_top[x] and nx > 0.35:
            t = max(2, top_t - 1)
        else:
            _, ct = tex_cluster(x, y, mat, top_t, s=seed + 11, scale=4, amt=0.30)
            t = ct - (1 if nx > 0.75 else 0)
        c.P(x, y, mat, max(2, min(hi_max, t)))


def rock_cleft(c: MaterialCanvas, pts: list[tuple[int, int]], mat: str = "stone") -> None:
    """2px chunky shaded rock fissure with 1px lit catch-edge."""
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for i in range(steps + 1):
            px = round(x0 + (x1 - x0) * i / steps)
            py = round(y0 + (y1 - y0) * i / steps)
            if c.on(px, py):
                c.P(px, py, mat, 1)
            if c.on(px + 1, py):
                c.P(px + 1, py, mat, 2)
            if c.on(px - 1, py) and (c.get(px - 1, py) or ("", 0))[1] >= 3:
                c.P(px - 1, py, mat, min(c.ramp_len(mat) - 1, 5))


def tuft_lobe(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    w: int,
    h: int,
    *,
    mat: str = "moss",
    hi_t: int = 5,
    mid_t: int = 4,
    shd_t: int = 2,
    crevice_t: int = 1,
    seed: int = 0,
) -> None:
    """Stepped keyaki-style 2-5px velvet moss/leaf tuft lobe with ragged overhanging lip."""
    hw, hh = max(3, w // 2), max(2, h // 2)
    for dy in range(-hh, hh + 1):
        py = cy + dy
        rr = abs(dy) / float(hh + 1)
        span = max(2, int(round(hw * (1.0 - 0.42 * rr * rr))))
        x0 = cx - span + (((dy // 2 + seed) % 2))
        x1 = cx + span - ((((dy + 1) // 2 + seed) % 2))
        for px in range(x0, x1 + 1):
            lx = (px - cx) / float(hw)
            ly = dy / float(hh)
            notch = ((px - x0) // 3 + (dy // 2)) % 3
            if dy == hh:
                t = crevice_t if lx > -0.25 else shd_t
            elif lx > 0.42 and ly > 0.10:
                t = shd_t
            elif ly <= -0.10 and lx < 0.35:
                t = hi_t if (lx < 0.10 and notch != 2) else mid_t
            else:
                t = mid_t if (lx < 0.25 and notch != 1) else max(shd_t, mid_t - 1)
            c.P(px, py, mat, max(0, t))
    for k, ox in enumerate(range(-hw + 1, hw - 1, 3)):
        tw = 2 + ((k + seed) % 2)
        c.R(cx + ox, cy + hh + 1, tw, 1, mat, crevice_t if ox >= 0 else shd_t)
        if (k + seed) % 2 == 0:
            c.R(cx + ox, cy + hh, tw, 1, mat, shd_t)


def root_strand(c: MaterialCanvas, pts: list[tuple[int, int]], widths: list[int], mat: str = "wood") -> None:
    """Chunky 3-5px 3D cylindrical tree root contouring across 3/4 planes."""
    for i, ((x0, y0), (x1, y1)) in enumerate(zip(pts, pts[1:])):
        w0 = widths[min(i, len(widths) - 1)]
        w1 = widths[min(i + 1, len(widths) - 1)]
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        dx_s, dy_s = x1 - x0, y1 - y0
        horiz = abs(dx_s) > abs(dy_s) * 1.15
        for s in range(steps + 1):
            u = s / float(steps)
            px, py = round(x0 + dx_s * u), round(y0 + dy_s * u)
            th = max(2, round(w0 + (w1 - w0) * u))
            for k in range(th):
                rx = px + (0 if horiz else k - th // 2)
                ry = py + (k - th // 2 if horiz else 0)
                t = (6 if th >= 4 else 5) if k == 0 else (4 if (k == 1 and th >= 4) else (1 if k == th - 1 else 3))
                c.P(rx, ry, mat, t)
                c.P(rx + (1 if horiz else 0), ry + (0 if horiz else 1), mat, max(1, t - 1))


def fern_clump(c: MaterialCanvas, cx: int, cy: int, mat: str = "green") -> None:
    """Connected chunky 2-3px arched fern blades radiating from a shaded hub (zero floating pixels)."""
    blades = [
        [(0, 0), (-2, -1), (-4, -2), (-5, -2)],
        [(0, 0), (2, -1), (4, -2), (5, -1)],
        [(0, 0), (-2, 1), (-4, 2)],
        [(0, 0), (2, 1), (4, 2)],
        [(0, 0), (-1, -2), (-1, -4)],
    ]
    for pts in blades:
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            c.line(cx + x0, cy + y0, cx + x1, cy + y1, mat, 5 if x1 <= 0 and y1 <= 0 else 4)
            c.line(cx + x0, cy + y0 + 1, cx + x1, cy + y1 + 1, mat, 2 if x1 > 0 or y1 > 0 else 3)
    c.R(cx - 1, cy, 3, 2, mat, 1)
    c.R(cx - 1, cy - 1, 2, 1, mat, 5)


def selout_directional(c: MaterialCanvas) -> None:
    """Selective outlining: keep sunlit top-left crowns bright; darken shaded bottom-right overhangs."""
    snap_m = [row[:] for row in c.m_grid]
    snap_t = [row[:] for row in c.t_grid]
    ys = [y for y in range(c.h) for x in range(c.w) if snap_m[y][x] >= 0]
    xs = [x for y in range(c.h) for x in range(c.w) if snap_m[y][x] >= 0]
    if not ys:
        return
    y_mid, x_mid = (min(ys) + max(ys)) * 0.48, (min(xs) + max(xs)) * 0.50
    for y in range(c.h):
        for x in range(c.w):
            mi = snap_m[y][x]
            if mi < 0 or c.mats[mi] == "ink":
                continue
            mat, t = c.mats[mi], snap_t[y][x]
            up = y == 0 or snap_m[y - 1][x] < 0
            dn = y == c.h - 1 or snap_m[y + 1][x] < 0
            lf = x == 0 or snap_m[y][x - 1] < 0
            rt = x == c.w - 1 or snap_m[y][x + 1] < 0
            if not (up or dn or lf or rt):
                continue
            if dn and not up:
                c.P(x, y, mat, min(t, 1))
            elif rt and not up and y > y_mid:
                c.P(x, y, mat, min(t, 1 if y > y_mid + 6 else 2))
            elif lf and y > y_mid + 8 and not up:
                c.P(x, y, mat, min(t, 2))
            elif up and x <= x_mid + 6:
                c.P(x, y, mat, max(t, 3))


def build_rock_root_giant(ramps: PaletteRamps) -> MaterialCanvas:
    """wf-w03-rock-root-giant (48x48): Monumental 3/4 mossy limestone boulder gripped by gnarled roots."""
    c = MaterialCanvas(48, 48, ramps)
    rock_mass(c, [(23, 8), (36, 9), (43, 15), (40, 21), (25, 22), (20, 15)], 18, mat="flagstone", top_t=4, front_t=2, seed=3)
    rock_mass(c, [(8, 7), (26, 6), (33, 12), (31, 21), (15, 23), (5, 17)], 21, mat="stone", top_t=5, front_t=3, seed=7)
    rock_mass(c, [(4, 23), (15, 22), (19, 27), (14, 31), (4, 29)], 12, mat="stone", top_t=5, front_t=4, seed=13)
    rock_mass(c, [(28, 23), (41, 22), (44, 27), (38, 31), (27, 30)], 12, mat="stone", top_t=4, front_t=2, seed=19)

    rock_cleft(c, [(20, 14), (19, 24), (21, 34), (20, 42)], "stone")
    rock_cleft(c, [(31, 19), (30, 29), (32, 39)], "stone")

    # Interlocking 7-lobe velvet moss cap across 3/4 top plane
    for cx, cy, w, h, m, hi, mid, sd in (
        (14, 9, 13, 6, "moss", 5, 4, 1),
        (22, 8, 13, 6, "foliage", 6, 4, 2),
        (30, 11, 11, 5, "moss", 4, 3, 3),
        (11, 13, 11, 5, "foliage", 5, 4, 4),
        (19, 13, 12, 5, "moss", 5, 4, 5),
        (9, 24, 9, 4, "moss", 5, 4, 6),
        (35, 24, 9, 4, "foliage", 5, 3, 7),
    ):
        tuft_lobe(c, cx, cy, w, h, mat=m, hi_t=hi, mid_t=mid, shd_t=2, crevice_t=1, seed=sd)

    # Gnarled 3/4 root collar contouring flat across top plane, then bending sharply over the bevel lip!
    root_strand(c, [(13, 10), (19, 9), (26, 10), (32, 13)], [4, 5, 5, 4], "wood")
    # Left gripping root: runs forward on top plane -> bends over lip at y=18 -> hugs knee boulder -> flares at ground
    root_strand(c, [(15, 10), (12, 16), (13, 23), (9, 31), (6, 41), (4, 43)], [4, 4, 4, 4, 3, 3], "wood")
    # Center-gnarled main strangler root: bends over front bevel at (22,20), splits into crooked fork
    root_strand(c, [(22, 9), (23, 18), (20, 26), (22, 35), (18, 44)], [5, 5, 4, 4, 3], "wood")
    root_strand(c, [(21, 27), (27, 32), (29, 39), (32, 43)], [4, 3, 3, 3], "wood")
    # Right shoulder root wrapping around side cliff
    root_strand(c, [(31, 12), (36, 18), (35, 25), (40, 34), (42, 42)], [4, 4, 3, 3, 3], "wood")

    fern_clump(c, 12, 40, "green")
    fern_clump(c, 36, 40, "foliage")

    selout_directional(c)
    c.foot_shadow(4, 44, 39, h=2, mat="ink", t=0)
    return c


def build_water_fairy_spring(ramps: PaletteRamps) -> MaterialCanvas:
    """wf-w03-water-fairy-spring (48x48): 3/4 mossy rock spring basin with crystal-blue water & petals."""
    c = MaterialCanvas(48, 48, ramps)
    rock_mass(c, [(11, 7), (25, 6), (29, 12), (24, 17), (10, 15)], 11, mat="stone", top_t=5, front_t=3, seed=2)
    rock_mass(c, [(25, 9), (38, 10), (43, 16), (37, 20), (26, 17)], 11, mat="flagstone", top_t=4, front_t=2, seed=5)
    rock_mass(c, [(3, 15), (12, 14), (14, 24), (8, 28), (2, 22)], 13, mat="stone", top_t=5, front_t=3, seed=8)
    rock_mass(c, [(35, 16), (44, 17), (46, 25), (40, 30), (34, 24)], 13, mat="stone", top_t=4, front_t=2, seed=11)

    c.poly([(9, 15), (38, 16), (39, 22), (8, 22)], lambda x, y: ("stone", 2 if y < 20 else 1))
    c.HL(10, 16, 27, "stone", 4)

    water_pts = [(9, 19), (24, 18), (38, 20), (40, 28), (35, 35), (22, 36), (11, 34), (7, 26)]
    c.poly(
        water_pts,
        lambda x, y: ("glass", 2 if y < 22 else (3 if (y < 25 or x > 33) else (5 if x < 22 and y < 31 else 4))),
    )
    c.poly([(12, 23), (27, 22), (31, 27), (24, 32), (13, 30)], lambda x, y: ("teal", 4 if x < 23 else 3))
    c.R(14, 24, 8, 3, "teal", 5)
    c.R(16, 25, 5, 2, "glass", 6)

    # Feeder trickle + bright water surface rim highlights
    c.R(18, 13, 3, 7, "glass", 5)
    c.VL(18, 13, 7, "glass", 6)
    c.R(16, 20, 7, 2, "glass", 6)
    c.R(11, 20, 4, 1, "glass", 6)
    c.R(26, 20, 7, 1, "glass", 6)
    c.R(27, 29, 6, 2, "glass", 5)
    c.R(28, 29, 4, 1, "glass", 6)

    # Chunky 3x2 floating fairy blossom petals
    for px, py in ((13, 27), (24, 24), (31, 24), (20, 30)):
        c.R(px, py, 3, 2, "pink", 4)
        c.R(px, py, 2, 1, "pink", 5)
        c.P(px + 1, py, "cream", 6)

    rock_mass(c, [(4, 27), (14, 28), (16, 33), (12, 36), (3, 33)], 9, mat="stone", top_t=5, front_t=3, seed=14)
    rock_mass(c, [(13, 32), (27, 33), (29, 37), (25, 39), (12, 37)], 6, mat="stone", top_t=5, front_t=3, seed=17)
    rock_mass(c, [(27, 30), (39, 29), (43, 33), (37, 37), (26, 36)], 8, mat="flagstone", top_t=4, front_t=2, seed=21)
    c.HL(14, 32, 12, "cream", 6)
    c.HL(28, 30, 8, "stone", 6)

    for cx, cy, w, h, m, hi, mid, sd in (
        (14, 8, 11, 5, "moss", 5, 4, 1),
        (30, 10, 11, 5, "foliage", 6, 4, 2),
        (6, 18, 9, 5, "moss", 5, 4, 3),
        (40, 19, 8, 5, "foliage", 5, 3, 4),
        (8, 29, 9, 4, "foliage", 6, 4, 5),
        (35, 31, 9, 4, "moss", 5, 3, 6),
        (21, 34, 9, 4, "moss", 5, 4, 7),
    ):
        tuft_lobe(c, cx, cy, w, h, mat=m, hi_t=hi, mid_t=mid, shd_t=2, crevice_t=1, seed=sd)

    fern_clump(c, 7, 13, "green")
    fern_clump(c, 41, 28, "green")

    selout_directional(c)
    c.foot_shadow(4, 43, 38, h=2, mat="ink", t=0)
    return c


def build_rock_moss_arch(ramps: PaletteRamps) -> MaterialCanvas:
    """wf-w03-rock-moss-arch (48x48): Staggered Y-depth 3/4 mossy boulder arch with soffit & vines."""
    c = MaterialCanvas(48, 48, ramps)
    # Right/back pier inner 3/4 side-wall thickness + outer boulder (base y ~ 39)
    c.poly([(24, 16), (29, 15), (29, 38), (24, 36)], lambda x, y: ("stone", 1 if y < 23 or x == 24 else 2))
    c.R(25, 22, 3, 4, "flagstone", 1)
    c.R(25, 29, 3, 4, "stone", 1)
    rock_mass(c, [(28, 11), (40, 10), (45, 15), (42, 20), (29, 19)], 19, mat="flagstone", top_t=4, front_t=2, seed=4)
    rock_cleft(c, [(36, 18), (35, 28), (37, 37)], "flagstone")

    # Underside arch soffit vault ceiling
    c.poly([(14, 16), (33, 14), (32, 20), (24, 19), (16, 22)], lambda x, y: ("stone", 0 if y < 19 else 1))

    # Left/front pier boulder staggered 6px forward (base y ~ 45)
    rock_mass(c, [(4, 16), (17, 15), (20, 21), (16, 25), (3, 22)], 20, mat="stone", top_t=5, front_t=3, seed=9)
    rock_mass(c, [(3, 32), (14, 31), (17, 35), (13, 38), (4, 37)], 7, mat="stone", top_t=5, front_t=3, seed=12)
    rock_cleft(c, [(11, 23), (12, 33), (10, 43)], "stone")

    # Heavy keystone lintel boulder bridging diagonally
    rock_mass(c, [(9, 6), (25, 4), (39, 6), (42, 11), (32, 14), (18, 16), (7, 12)], 7, mat="stone", top_t=5, front_t=3, seed=16)
    rock_cleft(c, [(24, 12), (23, 18)], "stone")

    for cx, cy, w, h, m, hi, mid, sd in (
        (16, 7, 13, 6, "foliage", 6, 4, 1),
        (25, 6, 14, 6, "moss", 5, 4, 2),
        (34, 8, 11, 5, "foliage", 5, 4, 3),
        (11, 12, 11, 5, "moss", 5, 4, 4),
        (20, 11, 11, 5, "foliage", 5, 3, 5),
        (8, 32, 9, 4, "moss", 5, 4, 6),
        (38, 16, 9, 4, "moss", 4, 3, 7),
    ):
        tuft_lobe(c, cx, cy, w, h, mat=m, hi_t=hi, mid_t=mid, shd_t=2, crevice_t=1, seed=sd)

    for vx, vy, vh, vmat in ((16, 16, 11, "foliage"), (20, 17, 7, "moss"), (27, 15, 9, "foliage"), (9, 16, 13, "foliage")):
        for dy in range(vh):
            px, py = vx + ((dy // 4) % 2), vy + dy
            c.P(px, py, vmat, 5 if dy < vh - 2 else 4)
            c.P(px + 1, py, vmat, 2 if dy > 2 else 1)
            if dy % 4 == 2 and dy < vh - 1:
                c.P(px - 1, py, vmat, 5)

    fern_clump(c, 12, 41, "green")
    fern_clump(c, 38, 35, "green")

    selout_directional(c)
    c.foot_shadow(3, 44, 16, h=2, mat="ink", t=0)
    c.foot_shadow(25, 38, 19, h=2, mat="ink", t=0)
    return c


def build_rock_stepped_outcrop(ramps: PaletteRamps) -> MaterialCanvas:
    """wf-w03-rock-stepped-outcrop (48x32): Two-level 3/4 limestone ledge blanketed in velvet moss."""
    c = MaterialCanvas(48, 32, ramps)
    # Tier 1 (lower broad 3/4 limestone shelf)
    rock_mass(c, [(2, 16), (22, 15), (44, 15), (46, 20), (39, 22), (14, 22), (2, 20)], 7, mat="stone", top_t=5, front_t=3, seed=6)
    rock_mass(c, [(32, 16), (44, 15), (46, 20), (40, 22), (31, 21)], 7, mat="flagstone", top_t=5, front_t=3, seed=10)

    # Tier 2 (elevated back-left to center 3/4 terrace + dark 2px step contact crease onto Tier 1)
    rock_mass(c, [(5, 4), (22, 3), (33, 4), (35, 9), (27, 10), (11, 10), (4, 8)], 7, mat="stone", top_t=5, front_t=3, seed=15)
    c.R(5, 16, 29, 2, "stone", 1)
    c.HL(16, 22, 14, "stone", 6)  # bright sunlit limestone step edge on lower shelf

    for pts, m in (([(15, 10), (14, 16)], "stone"), ([(26, 10), (27, 16)], "stone"), ([(12, 21), (13, 28)], "stone"), ([(25, 22), (24, 28)], "stone"), ([(38, 21), (39, 28)], "flagstone")):
        rock_cleft(c, pts, m)

    # Interlocking velvet moss blankets on Upper Tier & Lower Tier flanks (exposing sunlit step in center!)
    for cx, cy, w, h, m, hi, mid, sd in (
        (11, 6, 12, 5, "moss", 5, 4, 1),
        (19, 5, 13, 5, "foliage", 6, 4, 2),
        (28, 6, 12, 5, "moss", 5, 4, 3),
        (15, 8, 12, 4, "moss", 5, 4, 4),
        (8, 19, 11, 4, "foliage", 6, 4, 5),
        (13, 20, 9, 4, "moss", 5, 4, 6),
        (33, 19, 11, 4, "moss", 5, 4, 7),
        (40, 19, 10, 4, "foliage", 5, 3, 8),
    ):
        tuft_lobe(c, cx, cy, w, h, mat=m, hi_t=hi, mid_t=mid, shd_t=2, crevice_t=1, seed=sd)

    fern_clump(c, 36, 15, "green")

    selout_directional(c)
    c.foot_shadow(3, 29, 42, h=2, mat="ink", t=0)
    return c


def main() -> None:
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    builders = {
        "wf-w03-rock-root-giant": build_rock_root_giant,
        "wf-w03-water-fairy-spring": build_water_fairy_spring,
        "wf-w03-rock-moss-arch": build_rock_moss_arch,
        "wf-w03-rock-stepped-outcrop": build_rock_stepped_outcrop,
    }
    for name in TARGETS:
        canvas = builders[name](ramps)
        canvas.save(OUT_DIR / f"{name}.png")
        print(f"Wrote {name}.png ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
