#!/usr/bin/env python3
"""WL06 Micro-Batch 11 generator (wasteland_ruins mutant overgrowth forest).

Generates 4 sprites in 1-shot OPRN v5 + Derek Yu v3.1 craft mode:
  - wl-w06-log-uprooted-slab   (64x48, 4x3 tiles, formClass=B, decal=False)
  - wl-w06-log-drum-nurse      (48x32, 3x2 tiles, formClass=B, decal=False)
  - wl-w06-stump-mutant-sprout (32x32, 2x2 tiles, formClass=B, decal=False)
  - wl-w06-log-charred-hollow  (48x32, 3x2 tiles, formClass=B, decal=False)
"""
from __future__ import annotations

import math
from pathlib import Path
import sys

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, h32, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/wasteland-ruins.json"
OUT_DIR = REPO_ROOT / "tiledata/world-objects/wasteland_ruins/wl06_mutant_overgrowth_forest/wl06_b11/pieces"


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
                dx, dy = (x + 0.5 - cx) / max(0.5, rx), (y + 0.5 - cy) / max(0.5, ry)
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
        t = t_hi if v > 0.58 else (t_lit if v > 0.18 else (t_mid if v > -0.18 else (t_shd if v > -0.52 else t_deep)))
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
        sun_side = (x - all_cx) + (y - all_cy) < -0.8 and not dn_out
        if dn_out or (rt_out and not up_out):
            c.P(x, y, mat, t_deep if dn_out else t_shd)
        elif not open_sunlit_rim and (lf_out or up_out):
            c.P(x, y, mat, t_shd)
        elif sun_side:
            g = c.get(x, y)
            if g is not None:
                c.P(x, y, mat, max(t_mid, min(t_hi, g[1])))


def paint_thick_arc(
    c: MaterialCanvas,
    pts: list[tuple[float, float]],
    width: float,
    mat: str,
    *,
    t_lit: int,
    t_mid: int,
    t_shd: int,
) -> None:
    """Paint a chunky (>=2.4-5px) curved root/branch/shoot with 45-deg top-left lighting."""
    half = width * 0.5
    for idx in range(len(pts) - 1):
        x0, y0 = pts[idx]
        x1, y1 = pts[idx + 1]
        steps = max(2, int(math.hypot(x1 - x0, y1 - y0) * 2.4))
        for s in range(steps + 1):
            u = s / steps
            cx, cy = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
            r = max(1.15, half * (1.0 - 0.22 * (idx + u) / max(1, len(pts) - 1)))
            ir = int(math.ceil(r + 1))
            for dy in range(-ir, ir + 1):
                for dx in range(-ir, ir + 1):
                    if dx * dx + dy * dy <= r * r:
                        bias = -0.65 * dx - 0.75 * dy
                        t = t_lit if bias > 0.30 else (t_mid if bias > -0.35 else t_shd)
                        c.P(int(round(cx + dx)), int(round(cy + dy)), mat, t)


def paint_tilted_slab_34(
    c: MaterialCanvas, pts: list[tuple[float, float]], thick: int, *,
    mat_top: str = "pavement", mat_edge: str = "asphalt", top_base: int = 4, seed: int = 11,
) -> None:
    """Paint a tilted 3/4 broken asphalt/concrete slab with sunlit top face + aggregate thickness."""
    for dz in range(thick, 0, -1):
        c.poly(
            [(px, py + dz) for (px, py) in pts],
            lambda x, y, z=dz: (mat_edge, 1 if z == thick else tex_cluster(x, y, mat_edge, 2, s=seed + 19, scale=3, amt=0.35)[1]),
        )
    top_mask: set[tuple[int, int]] = set()

    def _shade_top(x: int, y: int) -> tuple[str, int]:
        top_mask.add((x, y))
        _, t = tex_cluster(x, y, mat_top, top_base, s=seed, scale=3, amt=0.34)
        return (mat_top, max(2, min(c.ramp_len(mat_top) - 2, t)))

    c.poly(pts, _shade_top)
    hi = min(c.ramp_len(mat_top) - 1, top_base + 1)
    for x, y in top_mask:
        if (x, y + 1) not in top_mask or ((x - 1, y) not in top_mask and (x, y - 1) not in top_mask):
            c.P(x, y, mat_top, hi)


def paint_bracket_shelf(
    c: MaterialCanvas, cx: int, cy: int, rx: int, ry: int, *,
    mat_cap: str = "aka", mat_gill: str = "red", t_hi: int = 7, t_top: int = 5, t_gill: int = 2,
) -> None:
    """Paint a plump rounded 3/4 bracket mushroom shelf (lit top plane + pale margin + gill underside)."""
    rx_f, ry_f = rx + 0.45, ry + 0.55
    for dy in range(-ry, ry + 2):
        for dx in range(-rx, rx + 1):
            nx = dx / rx_f
            if dy <= ry:
                d = nx * nx + (dy / ry_f) ** 2
                if d <= 1.0:
                    if (dy == ry and abs(nx) < 0.85) or (d >= 0.65 and dy >= 0 and dx < rx):
                        c.P(cx + dx, cy + dy, mat_cap, t_hi)
                    elif dx <= 0 and dy <= 0:
                        c.P(cx + dx, cy + dy, mat_cap, min(t_hi, t_top + 1))
                    else:
                        c.P(cx + dx, cy + dy, mat_cap, t_top)
            elif abs(nx) <= 0.86:
                c.P(cx + dx, cy + dy, mat_gill, t_gill if dx < 1 else max(0, t_gill - 1))


def build_log_uprooted_slab(ramps: PaletteRamps) -> MaterialCanvas:
    """wl-w06-log-uprooted-slab (64x48): fallen 3/4 dead tree clutching tilted grey asphalt slabs."""
    c = MaterialCanvas(64, 48, ramps)

    # Torn asphalt/soil crater bed on the left where the rootball ripped free
    paint_clay_mass(
        c,
        [(13, 37, 8.5, 4.0), (22, 39, 7.5, 3.6), (17, 34, 6.5, 3.2)],
        "soil",
        tones=(0, 1, 2, 3, 4),
        seed=15,
    )
    c.R(9, 36, 13, 3, "asphalt", 1)
    c.HL(10, 35, 10, "pavement", 3)

    # Upper-back tilted asphalt chunk & dark uplifted rootball earth core
    paint_tilted_slab_34(c, [(11, 5), (21, 3), (24, 9), (13, 12)], 3, mat_top="pavement", mat_edge="asphalt", seed=23)
    paint_clay_mass(
        c,
        [(13, 16, 7.2, 6.5), (20, 18, 6.8, 6.4), (11, 25, 6.8, 6.2), (19, 27, 7.4, 6.2), (15, 32, 6.6, 4.8)],
        "soil",
        tones=(0, 1, 2, 3, 4),
        seed=31,
    )

    # Back dead branch fork reaching behind trunk crown
    paint_thick_arc(c, [(45, 24), (53, 18), (60, 15)], 4.0, "cedar", t_lit=5, t_mid=3, t_shd=1)
    paint_thick_arc(c, [(53, 18), (57, 12)], 3.0, "cedar", t_lit=5, t_mid=3, t_shd=1)

    # Main fallen 3/4 dead tree trunk (x=21..53): 5px sunlit 3/4 top bark plane + bevel + 8px front bark
    for x in range(21, 54):
        u = (x - 21) / 32.0
        y_top = int(round(19.5 + u * 5.0 + math.sin(u * 3.1) * 0.8))
        h_tot = 14 if x < 30 else (13 if x < 44 else 12)
        top_h = 5 if x < 46 else 4
        for j in range(h_tot):
            py = y_top + j
            if j < top_h:
                _, t = tex_cluster(x, py, "cedar", 4, s=43, scale=4, amt=0.34)
                c.P(x, py, "cedar", max(2, min(5, t - (1 if j == 0 and x > 28 else 0))))
            elif j == top_h:
                c.P(x, py, "cedar", 6 if (x // 4) % 3 != 0 else 5)
            else:
                fj = j - top_h
                base_w = 3 if fj <= 3 else (2 if fj <= 5 else 1)
                if ((x + fj) // 4) % 4 == 0 and 2 <= fj <= 5:
                    c.P(x, py, "darkwood", 1)
                else:
                    _, wt = tex_cluster(x, py, "wood", base_w, s=59, scale=3, amt=0.32)
                    c.P(x, py, "wood", max(0, min(5, wt)))

    # Shattered right trunk end, foreground broken dead limb, and mid-trunk snapped branch knot
    c.R(52, 26, 5, 9, "wood", 2)
    c.R(53, 27, 4, 7, "cha", 5)
    c.R(55, 28, 3, 4, "cha", 6)
    c.HL(53, 26, 4, "cedar", 5)
    paint_thick_arc(c, [(48, 31), (55, 36), (61, 39)], 4.2, "wood", t_lit=4, t_mid=2, t_shd=1)
    c.R(59, 38, 3, 3, "cha", 6)
    c.P(61, 39, "cha", 7)

    c.R(36, 29, 6, 6, "wood", 1)
    c.HL(36, 29, 5, "cedar", 4)
    c.R(37, 30, 4, 4, "cha", 5)
    c.R(38, 31, 2, 2, "cha", 3)

    # Hero tilted grey asphalt slab clutched high in rootball + faded yellow road stripe + crack
    paint_tilted_slab_34(c, [(4, 15), (17, 9), (22, 20), (8, 26)], 4, mat_top="pavement", mat_edge="asphalt", seed=71)
    for k in range(8):
        c.R(9 + k, 19 - (k // 2), 2, 2, "yellow", 4 if k < 5 else 3)
    c.line(12, 12, 15, 18, "asphalt", 1)
    c.line(13, 12, 16, 18, "pavement", 5)

    # Lower-front tilted broken concrete/asphalt slab wedged in lower roots
    paint_tilted_slab_34(c, [(13, 29), (24, 26), (27, 34), (16, 37)], 3, mat_top="concrete", mat_edge="asphalt", top_base=3, seed=89)

    # Chunky 3-4.5px gnarled roots wrapping over and gripping the tilted slabs
    paint_thick_arc(c, [(24, 21), (18, 15), (13, 9), (9, 7)], 3.8, "floorwood", t_lit=5, t_mid=3, t_shd=1)
    paint_thick_arc(c, [(23, 24), (17, 22), (10, 23), (5, 26)], 4.2, "wood", t_lit=5, t_mid=3, t_shd=1)
    paint_thick_arc(c, [(24, 28), (19, 27), (14, 31), (10, 38)], 4.0, "wood", t_lit=4, t_mid=2, t_shd=0)
    paint_thick_arc(c, [(26, 31), (23, 36), (20, 41)], 3.8, "darkwood", t_lit=4, t_mid=2, t_shd=0)
    paint_thick_arc(c, [(15, 11), (10, 12), (6, 15)], 3.0, "floorwood", t_lit=5, t_mid=3, t_shd=1)

    # Wasteland moss cushions colonizing bark saddle and damp slab crevice
    paint_clay_mass(c, [(28, 22, 4.5, 2.5), (33, 23, 4.0, 2.3), (43, 25, 4.2, 2.3)], "midori", tones=(1, 2, 4, 5, 6), seed=107)
    paint_clay_mass(c, [(19, 12, 3.6, 2.2), (22, 13, 3.0, 2.0)], "moss", tones=(1, 2, 3, 4, 5), seed=113)

    c.foot_shadow(6, 39, 22, h=3, mat="ink", t=0)
    c.foot_shadow(23, 35, 31, h=2, mat="ink", t=0)
    c.foot_shadow(53, 39, 9, h=2, mat="ink", t=0)
    return c


def build_log_drum_nurse(ramps: PaletteRamps) -> MaterialCanvas:
    """wl-w06-log-drum-nurse (48x32): rotting 3/4 log wedged against rusted steel drum with moss & fungi."""
    c = MaterialCanvas(48, 32, ramps)

    # Back-left 3/4 corroded 55-gallon steel drum (cx=15, cy=6, rx=8, ry=3, body_h=16)
    c.cyl3(15, 6, 8, 3, 16, "steel", top_t=4, seed=17)
    for dx in range(-6, 7):
        for dy in range(-2, 3):
            if (dx / 6.2) ** 2 + (dy / 2.2) ** 2 <= 1.0:
                c.P(15 + dx, 6 + dy, "steel", 3 if dy == -2 else (5 if dx < 0 else 4))
    c.R(11, 5, 3, 2, "ink", 1)
    c.P(11, 5, "steel", 6)
    c.R(16, 6, 4, 2, "aka", 4)

    for ry_rib in (11, 16):
        for dx in range(-8, 9):
            py = ry_rib + int(round(1.6 * math.sqrt(max(0.0, 1.0 - (dx / 8.5) ** 2))))
            c.P(15 + dx, py, "steel", 6 if dx < -1 else (4 if dx < 4 else 2))
            c.P(15 + dx, py + 1, "steel", 1 if dx < 3 else 0)
    for rx0, ry0, rw, rh, rt in ((9, 9, 4, 3, 5), (16, 12, 5, 4, 4), (10, 17, 4, 3, 3), (18, 9, 3, 3, 3)):
        c.R(rx0, ry0, rw, rh, "aka", rt)
        c.HL(rx0, ry0, max(2, rw - 1), "aka", min(7, rt + 1))

    # Rotting 3/4 nurse log wedged diagonally across front of drum (x=4..43, y=13..27)
    for x in range(4, 43):
        y_top = int(round(13.0 + ((x - 4) / 38.0) * 2.4))
        for j in range(12):
            py = y_top + j
            if j < 5:
                _, t = tex_cluster(x, py, "floorwood", 4, s=53, scale=3, amt=0.35)
                c.P(x, py, "floorwood", max(2, min(5, 3 if (j == 0 and x > 14) else t)))
            elif j == 5:
                c.P(x, py, "floorwood", 5 if (x // 3) % 3 != 0 else 4)
            else:
                fj = j - 5
                bw = 3 if fj <= 2 else (2 if fj <= 4 else 1)
                if ((x + fj) // 4) % 3 == 0 and 2 <= fj <= 5:
                    c.P(x, py, "darkwood", 1)
                else:
                    _, wt = tex_cluster(x, py, "wood", bw, s=67, scale=3, amt=0.34)
                    c.P(x, py, "wood", max(0, min(4, wt)))

    paint_thick_arc(c, [(8, 15), (4, 14), (2, 16)], 3.6, "floorwood", t_lit=5, t_mid=3, t_shd=1)
    paint_thick_arc(c, [(9, 21), (5, 24), (2, 26)], 3.8, "wood", t_lit=4, t_mid=2, t_shd=0)

    # Right 3/4 hollow rotting heartwood cross-section
    for dy in range(-5, 6):
        for dx in range(-3, 4):
            d = (dx / 3.2) ** 2 + (dy / 5.2) ** 2
            if d <= 1.05:
                px, py = 42 + dx, 21 + dy
                if d >= 0.62:
                    c.P(px, py, "wood", 4 if (dx <= 0 and dy <= 0) else 2)
                elif d >= 0.24:
                    c.P(px, py, "cha", 6 if dy < 0 else 4)
                else:
                    c.P(px, py, "darkwood", 0)

    # Multi-lobed 3D moss blanket bridging drum-to-log saddle & log top
    paint_clay_mass(c, [(14, 12, 5.2, 3.0), (20, 13, 5.8, 3.2), (25, 14, 4.8, 2.8), (18, 10, 4.2, 2.5)], "midori", tones=(1, 2, 4, 5, 6), seed=83)
    paint_clay_mass(c, [(33, 15, 4.8, 2.6), (38, 16, 3.8, 2.3)], "moss", tones=(1, 2, 3, 4, 5), seed=97)

    # Vivid orange 3/4 bracket/shelf fungi tiers
    paint_bracket_shelf(c, 10, 14, 3, 1, mat_cap="aka", mat_gill="red", t_hi=7, t_top=5, t_gill=2)
    paint_bracket_shelf(c, 18, 20, 4, 2, mat_cap="aka", mat_gill="red", t_hi=7, t_top=5, t_gill=2)
    paint_bracket_shelf(c, 23, 23, 3, 1, mat_cap="red", mat_gill="maple", t_hi=5, t_top=4, t_gill=1)
    paint_bracket_shelf(c, 30, 19, 4, 2, mat_cap="aka", mat_gill="red", t_hi=7, t_top=6, t_gill=2)
    paint_bracket_shelf(c, 35, 22, 3, 2, mat_cap="aka", mat_gill="red", t_hi=6, t_top=5, t_gill=1)

    c.foot_shadow(4, 24, 41, h=3, mat="ink", t=0)
    return c


def build_stump_mutant_sprout(ramps: PaletteRamps) -> MaterialCanvas:
    """wl-w06-stump-mutant-sprout (32x32): wide 3/4 charred stump with bright-green mutant shoots & fungi."""
    c = MaterialCanvas(32, 32, ramps)

    # Wide charred stump body (y=13..27) tapering outward toward gnarled root flare
    for dy in range(15):
        py = 13 + dy
        hw = 9 + (dy // 4)
        for dx in range(-hw, hw + 1):
            px = 16 + dx
            nx = dx / max(1.0, float(hw))
            ridge = h32((px + dy // 4) // 3, py // 4, 37) % 5
            base_t = 4 if nx < -0.45 else (3 if nx < 0.05 else (2 if nx < 0.55 else 1))
            if ridge == 0 and abs(dx) < hw - 1:
                c.P(px, py, "darkwood", 0 if nx > 0 else 1)
            elif ridge == 4 and nx < 0.2:
                c.P(px, py, "kuro", min(5, base_t + 1))
            else:
                c.P(px, py, "kuro", max(1, base_t))

    # 4 chunky 3/4 spreading charred root claws anchoring stump to soil
    paint_thick_arc(c, [(9, 21), (5, 24), (2, 26)], 4.2, "kuro", t_lit=5, t_mid=3, t_shd=1)
    paint_thick_arc(c, [(13, 22), (11, 26), (9, 28)], 4.2, "kuro", t_lit=4, t_mid=2, t_shd=1)
    paint_thick_arc(c, [(19, 22), (21, 26), (23, 28)], 4.2, "darkwood", t_lit=3, t_mid=2, t_shd=0)
    paint_thick_arc(c, [(23, 21), (27, 24), (29, 26)], 4.0, "kuro", t_lit=3, t_mid=2, t_shd=0)

    # Clear 35-40% 3/4 elliptical charred & singed heartwood top plane (cx=16, cy=13, rx=9, ry=4)
    for dy in range(-4, 5):
        for dx in range(-9, 10):
            d = (dx / 9.2) ** 2 + (dy / 4.2) ** 2
            if d <= 1.06:
                px, py = 16 + dx, 13 + dy
                if d >= 0.72:
                    c.P(px, py, "kuro", 5 if (dy >= 2 and dx < 6) else (4 if dx < 0 else 2))
                elif d >= 0.30:
                    c.P(px, py, "floorwood", 4 if (dx + dy) < 0 else 2)
                else:
                    c.P(px, py, "kuro", 0 if dx >= 0 else 1)

    # Vigorous bright-green mutant shoots & multi-lobed glowing leaf clusters
    paint_thick_arc(c, [(17, 13), (20, 9), (23, 6)], 2.8, "green", t_lit=4, t_mid=3, t_shd=1)
    paint_thick_arc(c, [(15, 13), (13, 8), (11, 4)], 3.2, "green", t_lit=5, t_mid=3, t_shd=2)
    paint_thick_arc(c, [(14, 13), (9, 10), (6, 9)], 2.8, "foliage", t_lit=5, t_mid=4, t_shd=2)
    paint_clay_mass(
        c,
        [(11, 4, 4.2, 3.0), (15, 6, 3.8, 2.8), (6, 9, 3.8, 2.7), (23, 6, 3.8, 2.8), (19, 8, 3.2, 2.4)],
        "foliage",
        tones=(2, 3, 4, 5, 6),
        seed=121,
    )
    for hx, hy in ((9, 3), (12, 3), (5, 8), (21, 5)):
        c.R(hx, hy, 2, 2, "green", 5)

    # Lower-left side mutant sprout emerging from root notch
    paint_thick_arc(c, [(8, 22), (5, 19)], 2.6, "green", t_lit=5, t_mid=3, t_shd=1)
    paint_clay_mass(c, [(5, 18, 3.0, 2.2), (7, 19, 2.6, 2.0)], "green", tones=(1, 2, 3, 4, 5), seed=137)

    # Plump rounded warm orange shelf mushrooms on front-right & mid-front charred bark
    paint_bracket_shelf(c, 22, 19, 4, 2, mat_cap="aka", mat_gill="red", t_hi=7, t_top=5, t_gill=2)
    paint_bracket_shelf(c, 25, 22, 3, 1, mat_cap="aka", mat_gill="red", t_hi=6, t_top=5, t_gill=1)
    paint_bracket_shelf(c, 15, 22, 3, 2, mat_cap="red", mat_gill="maple", t_hi=5, t_top=4, t_gill=1)

    c.foot_shadow(2, 26, 28, h=3, mat="ink", t=0)
    return c


def build_log_charred_hollow(ramps: PaletteRamps) -> MaterialCanvas:
    """wl-w06-log-charred-hollow (48x32): hollow 3/4 blackened trunk carpeted inside & atop with sage moss."""
    c = MaterialCanvas(48, 32, ramps)

    # Charred trunk body (x=5..41): intact left 3/4 arch + right burned-open hollow trough
    for x in range(5, 42):
        y_top = int(round(9.0 + ((x - 5) / 36.0) * 2.5))
        for j in range(16):
            py = y_top + j
            if x <= 21:
                if j < 5:
                    _, t = tex_cluster(x, py, "kuro", 5, s=19, scale=3, amt=0.34)
                    c.P(x, py, "kuro", max(3, min(6, t - (1 if j == 0 else 0))))
                elif j == 5:
                    c.P(x, py, "ibushi", 6 if (x // 3) % 3 != 0 else 5)
                else:
                    fj = j - 5
                    bt = 3 if fj <= 3 else (2 if fj <= 6 else 1)
                    if ((x + fj) // 3) % 4 == 0 and 2 <= fj <= 6:
                        c.P(x, py, "darkwood", 0)
                    else:
                        _, kt = tex_cluster(x, py, "kuro", bt, s=29, scale=3, amt=0.32)
                        c.P(x, py, "kuro", max(1, min(4, kt)))
            else:
                if j < 3:
                    c.P(x, py, "kuro", 4 if j == 1 else 3)
                elif j < 10:
                    c.P(x, py, "ink" if j < 6 else "kuro", 0 if j < 8 else 1)
                elif j == 10:
                    c.P(x, py, "ibushi", 4)
                else:
                    _, kt = tex_cluster(x, py, "kuro", 2 if j < 13 else 1, s=37, scale=3, amt=0.30)
                    c.P(x, py, "kuro", max(1, min(3, kt)))

    paint_thick_arc(c, [(8, 12), (4, 11), (3, 14)], 3.6, "kuro", t_lit=5, t_mid=3, t_shd=1)
    paint_thick_arc(c, [(9, 20), (5, 23), (3, 25)], 4.0, "kuro", t_lit=4, t_mid=2, t_shd=1)
    paint_thick_arc(c, [(17, 22), (14, 26)], 3.8, "darkwood", t_lit=3, t_mid=2, t_shd=0)
    paint_thick_arc(c, [(29, 23), (31, 27)], 3.6, "kuro", t_lit=3, t_mid=2, t_shd=1)

    # Wide 3/4 elliptical blackened hollow mouth at right end (cx=40, cy=19, rx=4, ry=7)
    for dy in range(-7, 8):
        for dx in range(-4, 5):
            d = (dx / 4.3) ** 2 + (dy / 7.2) ** 2
            if d <= 1.06:
                px, py = 40 + dx, 19 + dy
                c.P(px, py, "kuro" if d >= 0.56 else "ink", (5 if (dx <= 0 and dy <= -1) else (4 if dy > 2 else 2)) if d >= 0.56 else 0)

    # Hardy sage moss carpeting INSIDE the hollow cavity & spilling out the right mouth
    paint_clay_mass(c, [(24, 18, 4.8, 2.5), (30, 19, 5.2, 2.7), (36, 20, 4.8, 2.7), (41, 22, 4.2, 2.5)], "moss", tones=(1, 2, 3, 4, 5), seed=149)
    for x in range(21, 37):
        py_lip = int(round(19.5 + ((x - 5) / 36.0) * 2.5))
        c.P(x, py_lip, "ibushi", 4 if x % 4 != 0 else 5)
        c.P(x, py_lip + 1, "kuro", 2)
        c.P(x, py_lip + 2, "kuro", 1)

    # Hardy sage moss cushions draped ATOP the blackened trunk crown & upper rim
    paint_clay_mass(c, [(10, 9, 4.8, 2.8), (15, 8, 5.5, 3.0), (20, 10, 4.8, 2.8), (28, 10, 4.2, 2.2), (33, 11, 3.6, 2.0)], "moss", tones=(1, 2, 3, 4, 5), seed=163)
    paint_clay_mass(c, [(13, 8, 3.6, 2.1), (18, 9, 3.4, 2.0), (31, 19, 3.4, 1.8)], "midori", tones=(2, 3, 4, 5, 6), seed=179)

    c.foot_shadow(4, 24, 41, h=3, mat="ink", t=0)
    return c


def main() -> None:
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for sprite_id, builder in (
        ("wl-w06-log-uprooted-slab", build_log_uprooted_slab),
        ("wl-w06-log-drum-nurse", build_log_drum_nurse),
        ("wl-w06-stump-mutant-sprout", build_stump_mutant_sprout),
        ("wl-w06-log-charred-hollow", build_log_charred_hollow),
    ):
        canvas = builder(ramps)
        canvas.save(OUT_DIR / f"{sprite_id}.png")
        print(f"Generated {sprite_id}.png ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
