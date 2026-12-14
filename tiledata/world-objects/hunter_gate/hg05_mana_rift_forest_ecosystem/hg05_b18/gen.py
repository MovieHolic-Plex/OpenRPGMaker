#!/usr/bin/env python3
"""Hunter Gate hg05_b18 — Mana Rift Forest Ecosystem Micro-Batch (4 sprites, 32x32).

OPRN v5 + Derek Yu v3.1 craft mode:
- Overlapping multi-lobed 3D clay volumes lit from 45-deg top-left
- Open top-left selective outlining (zero dark rings on sunlit crowns, zero #000000)
- Contiguous 2-6px tonal clusters (zero 1px salt-and-pepper noise)
- Chunky 3-8px stalks/prisms with clear 30-45% 3/4 top planes & 2px grounded foot shadows
"""
from __future__ import annotations

import math
from pathlib import Path
import sys

sys.path.insert(0, "/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9/harness/object-gen-v2")
from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster

PALETTE_PATH = Path(
    "/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9/harness/object-gen-v2/palettes/hunter-gate.json"
)
OUT_DIR = Path(__file__).resolve().parent / "pieces"
TARGETS = (
    "hg-w05-fungi-sapphire-cluster",
    "hg-w05-anom-floating-shards",
    "hg-w05-fungi-red-cluster",
    "hg-w05-fungi-vent-mound",
)


def paint_clay_mass(
    c: MaterialCanvas,
    lobes: list[tuple[float, float, float, float]],
    mat: str,
    *,
    tones: tuple[int, int, int, int] = (1, 2, 4, 5),
    light: tuple[float, float] = (-0.62, -0.78),
    shade_br_rim: bool = True,
    inner_crease: bool = True,
) -> set[tuple[int, int]]:
    """Sculpt an asymmetric multi-lobe 3D clay mass with open top-left sel-out."""
    pts: dict[tuple[int, int], tuple[int, float, float, float]] = {}
    for idx, (cx, cy, rx, ry) in enumerate(lobes):
        x0, x1 = int(math.floor(cx - rx - 1)), int(math.ceil(cx + rx + 1))
        y0, y1 = int(math.floor(cy - ry - 1)), int(math.ceil(cy + ry + 1))
        for y in range(max(0, y0), min(c.h, y1 + 1)):
            for x in range(max(0, x0), min(c.w, x1 + 1)):
                dx = (x + 0.5 - cx) / max(0.5, rx)
                dy = (y + 0.5 - cy) / max(0.5, ry)
                d = dx * dx + dy * dy
                if d <= 1.0:
                    pts[(x, y)] = (idx, dx, dy, d)
    if not pts:
        return set()

    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    min_x, max_x, min_y, max_y = min(xs), max(xs), min(ys), max(ys)
    span_x, span_y = max(1.0, float(max_x - min_x)), max(1.0, float(max_y - min_y))
    t_dark, t_shd, t_mid, t_lit = tones

    for (x, y), (_, dx, dy, d) in pts.items():
        gx = ((x - min_x) / span_x) * 2.0 - 1.0
        gy = ((y - min_y) / span_y) * 2.0 - 1.0
        nz = math.sqrt(max(0.0, 1.0 - d * 0.82))
        score = (dx * light[0] + dy * light[1]) * 0.44 + (gx * light[0] + gy * light[1]) * 0.46 + nz * 0.25
        t = t_lit if score > 0.34 else t_mid if score > -0.06 else t_shd if score > -0.44 else t_dark
        c.P(x, y, mat, t)

    if inner_crease:
        for (x, y), (idx, _, dy, d) in pts.items():
            if d > 0.62 and dy < -0.18:
                up = pts.get((x, y - 1))
                if up is not None and up[0] < idx:
                    c.P(x, y - 1, mat, t_dark)

    if shade_br_rim:
        for (x, y) in pts:
            dn_out, rt_out = (x, y + 1) not in pts, (x + 1, y) not in pts
            up_out, lf_out = (x, y - 1) not in pts, (x - 1, y) not in pts
            gx, gy = (x - min_x) / span_x, (x - min_x) / span_x
            gy = (y - min_y) / span_y
            if dn_out and not (up_out and gx < 0.35):
                c.P(x, y, mat, max(0, t_dark - 1) if gy > 0.68 else t_dark)
            elif rt_out and not up_out and gx > 0.58:
                c.P(x, y, mat, t_dark)
            elif up_out and lf_out and gx < 0.45 and gy < 0.45:
                c.P(x, y, mat, t_lit)
    return set(pts.keys())


def paint_spot(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t_hi: int, t_lo: int, mask: set[tuple[int, int]]) -> None:
    for dy in range(h):
        for dx in range(w):
            if (x + dx, y + dy) in mask:
                c.P(x + dx, y + dy, mat, t_hi if (dy == 0 and dx < max(1, w - 1)) else t_lo)


def paint_stalk_34(c: MaterialCanvas, cx0: float, cx1: float, y0: int, y1: int, w0: int, w1: int, mat: str, shd_rows: int = 2) -> None:
    span = max(1, y1 - y0)
    for y in range(y0, y1 + 1):
        u = (y - y0) / float(span)
        cx = cx0 + (cx1 - cx0) * u
        w = int(round(w0 + (w1 - w0) * (u * u)))
        xs = int(round(cx - w / 2.0))
        for i in range(w):
            nx = i / float(max(1, w - 1)) if w > 1 else 0.5
            if y - y0 < shd_rows:
                c.P(xs + i, y, "tile", 1 if nx > 0.45 else 2)
            else:
                t = 4 if nx < 0.28 else 3 if nx < 0.62 else 2 if nx < 0.85 else 1
                c.P(xs + i, y, mat, max(0, t - 1) if y >= y1 - 1 else t)


def paint_prism_34(
    c: MaterialCanvas,
    top_pts: list[tuple[float, float]],
    left_pts: list[tuple[float, float]],
    right_pts: list[tuple[float, float]],
    mat: str,
    *,
    top_t: int,
    left_t: int,
    right_t: int,
    ridge: tuple[str, int],
    tip_t: int = 0,
) -> None:
    """Chunky 3/4 faceted crystal prism: 3/4 top bevel + lit left face + shaded right face + bright ridge."""
    c.poly(left_pts, lambda x, y: tex_cluster(x, y, mat, left_t, s=13, scale=3, amt=0.22))
    c.poly(right_pts, lambda x, y: tex_cluster(x, y, mat, right_t, s=29, scale=3, amt=0.24))
    c.poly(top_pts, lambda x, y: (mat, top_t))

    # Central vertical ridge & top-left front bevel
    rx0, ry0 = int(round(left_pts[1][0])), int(round(left_pts[1][1]))
    rx1, ry1 = int(round(left_pts[2][0])), int(round(left_pts[2][1]))
    c.line(rx0, ry0, rx1, ry1, ridge[0], ridge[1])
    c.line(int(round(left_pts[0][0])), int(round(left_pts[0][1])), rx0, ry0, ridge[0], ridge[1])

    # Shaded lower-right edge to lower tip (selective outline on dark side only)
    sh_x, sh_y = int(round(right_pts[2][0])), int(round(right_pts[2][1]))
    c.line(sh_x, sh_y, rx1, ry1, mat, tip_t)


def build_sapphire_cluster(ramps: PaletteRamps) -> MaterialCanvas:
    """hg-w05-fungi-sapphire-cluster: Three tiered 3/4 thick-stemmed blue-cyan dungeon mushrooms."""
    c = MaterialCanvas(32, 32, ramps)
    paint_clay_mass(c, [(10.5, 27.0, 6.2, 2.5), (16.5, 27.4, 7.2, 2.4), (22.5, 27.0, 5.2, 2.3)], "kuro", tones=(1, 2, 3, 4))
    paint_clay_mass(c, [(7.5, 26.8, 3.6, 2.0), (15.0, 27.8, 4.2, 1.8), (24.2, 27.2, 3.4, 1.9)], "moss", tones=(0, 1, 3, 4))

    # Tier 1: Back-top giant mushroom
    paint_stalk_34(c, 14.5, 13.5, 13, 27, 5, 7, "coolwhite", shd_rows=3)
    c.poly([(7, 13), (22, 13), (20, 15), (9, 15)], lambda x, y: ("navy", 0 if x > 14 else 1))
    cap1 = paint_clay_mass(
        c,
        [(10.8, 8.2, 5.2, 4.0), (15.2, 6.8, 6.2, 4.5), (19.6, 8.6, 4.8, 3.9), (15.2, 10.2, 7.8, 3.1)],
        "blue",
        tones=(1, 2, 4, 5),
        inner_crease=False,
    )
    for (x, y) in cap1:
        if x + y < 20 and (c.get(x, y) or ("", 0))[1] >= 4:
            c.P(x, y, "glass", 5 if x < 13 and y < 7 else 4)
    paint_spot(c, 9, 6, 3, 2, "coolwhite", 5, 4, cap1)
    paint_spot(c, 14, 4, 3, 2, "coolwhite", 5, 4, cap1)
    paint_spot(c, 13, 9, 3, 2, "glass", 6, 5, cap1)
    paint_spot(c, 19, 7, 2, 2, "glass", 5, 4, cap1)

    # Tier 2: Mid-left medium mushroom
    c.R(10, 18, 3, 8, "tile", 1)
    paint_stalk_34(c, 7.8, 8.6, 19, 28, 4, 5, "coolwhite", shd_rows=2)
    c.HL(4, 19, 8, "navy", 0)
    cap2 = paint_clay_mass(
        c,
        [(5.6, 16.0, 3.6, 2.8), (8.4, 15.0, 4.4, 3.3), (11.0, 16.4, 3.4, 2.7), (8.2, 17.2, 4.8, 2.1)],
        "blue",
        tones=(0, 2, 3, 5),
        inner_crease=False,
    )
    for x in range(8, 13):
        if (x, 14) in cap2 or (x, 15) in cap2:
            if c.on(x, 13):
                c.P(x, 13, "navy", 0)
    paint_spot(c, 5, 14, 2, 2, "coolwhite", 5, 4, cap2)
    paint_spot(c, 9, 16, 2, 2, "glass", 6, 5, cap2)

    # Tier 3: Front-right broader cyan-sapphire mushroom
    c.R(16, 20, 3, 7, "navy", 0)
    paint_stalk_34(c, 21.2, 20.6, 21, 28, 4, 6, "coolwhite", shd_rows=2)
    c.HL(17, 21, 8, "navy", 0)
    cap3 = paint_clay_mass(
        c,
        [(18.8, 18.0, 3.8, 2.8), (21.6, 17.0, 4.4, 3.2), (24.2, 18.4, 3.4, 2.6), (21.4, 19.2, 4.8, 2.1)],
        "glass",
        tones=(1, 2, 4, 5),
        inner_crease=False,
    )
    for (x, y) in cap3:
        if y >= 20 or x >= 24:
            c.P(x, y, "blue", 1 if y >= 20 else 2)
    paint_spot(c, 19, 16, 2, 2, "coolwhite", 5, 4, cap3)
    paint_spot(c, 22, 18, 2, 2, "coolwhite", 5, 4, cap3)

    paint_clay_mass(c, [(14.5, 27.2, 2.2, 1.6), (16.2, 27.6, 2.0, 1.4)], "foliage", tones=(1, 2, 4, 5))
    c.foot_shadow(4, 29, 24, h=2, mat="ink", t=0)
    return c


def build_floating_shards(ramps: PaletteRamps) -> MaterialCanvas:
    """hg-w05-anom-floating-shards: Mossy stone cradle with 3 hovering 3/4 faceted cyan crystal prisms."""
    c = MaterialCanvas(32, 32, ramps)

    # 1. Grounded 3/4 mossy stone cradle bowl (y=21..28) + dark mana shadow basin
    paint_clay_mass(c, [(8.5, 23.0, 4.5, 2.4), (15.5, 22.3, 6.0, 2.2), (22.8, 23.0, 4.5, 2.4)], "stone", tones=(1, 2, 4, 5))
    c.poly([(8, 23), (23, 23), (25, 26), (6, 26)], lambda x, y: ("ink", 0 if 10 <= x <= 21 else 1))
    c.R(12, 24, 7, 2, "teal", 1)
    c.R(14, 24, 3, 1, "glass", 3)

    paint_clay_mass(c, [(6.8, 25.4, 4.0, 2.8), (10.5, 26.6, 4.2, 2.3)], "stone", tones=(0, 2, 4, 5))
    paint_clay_mass(c, [(21.0, 26.6, 4.4, 2.3), (24.8, 25.4, 3.8, 2.8)], "stone", tones=(0, 1, 3, 4))
    c.box3(11, 25, 10, 2, 2, "ibushi", tt=4, ft=2, back=False, seed=7)
    paint_clay_mass(c, [(5.8, 24.4, 3.0, 2.0), (9.0, 25.8, 2.8, 1.8)], "moss", tones=(1, 2, 4, 5))
    paint_clay_mass(c, [(22.4, 25.8, 3.0, 2.0), (25.6, 24.6, 2.6, 1.8), (15.5, 27.6, 3.2, 1.4)], "foliage", tones=(0, 2, 3, 5))
    c.foot_shadow(4, 29, 24, h=2, mat="ink", t=0)

    # 2. Three chunky 3/4 faceted cyan crystal prisms hovering above air gap (y=2..18)
    paint_prism_34(
        c,
        top_pts=[(12, 4), (15, 2), (19, 4), (16, 6)],
        left_pts=[(12, 4), (16, 6), (15, 16), (12, 12)],
        right_pts=[(16, 6), (19, 4), (19, 12), (15, 16)],
        mat="glass",
        top_t=6,
        left_t=5,
        right_t=2,
        ridge=("coolwhite", 5),
        tip_t=1,
    )
    c.VL(14, 6, 7, "teal", 4)
    c.VL(17, 6, 6, "teal", 2)

    paint_prism_34(
        c,
        top_pts=[(4, 8), (7, 6), (10, 8), (7, 10)],
        left_pts=[(4, 8), (7, 10), (8, 18), (5, 14)],
        right_pts=[(7, 10), (10, 8), (10, 14), (8, 18)],
        mat="teal",
        top_t=5,
        left_t=4,
        right_t=2,
        ridge=("glass", 6),
        tip_t=0,
    )

    paint_prism_34(
        c,
        top_pts=[(21, 9), (24, 7), (27, 9), (24, 11)],
        left_pts=[(21, 9), (24, 11), (23, 18), (20, 14)],
        right_pts=[(24, 11), (27, 9), (27, 14), (23, 18)],
        mat="glass",
        top_t=5,
        left_t=4,
        right_t=1,
        ridge=("coolwhite", 5),
        tip_t=0,
    )

    # Two chunky 2x2 hovering crystal fragments in mid-air
    c.R(11, 17, 2, 2, "glass", 5)
    c.P(12, 18, "teal", 2)
    c.R(18, 16, 2, 2, "teal", 4)
    c.P(19, 17, "glass", 1)
    return c


def build_red_cluster(ramps: PaletteRamps) -> MaterialCanvas:
    """hg-w05-fungi-red-cluster: Jagged 3/4 crimson-and-brick mana crystals erupting from mossy dark slate."""
    c = MaterialCanvas(32, 32, ramps)

    # 1. Jagged dark slate base boulders with 3/4 flat cleavage planes
    paint_clay_mass(c, [(7.5, 25.2, 5.5, 3.4), (16.0, 26.0, 7.5, 3.2), (24.2, 25.4, 5.5, 3.2)], "kuro", tones=(0, 1, 3, 4))
    c.box3(3, 23, 6, 2, 3, "rooftile", tt=4, ft=1, back=False, seed=3)
    c.box3(23, 24, 6, 2, 3, "kuro", tt=4, ft=1, back=False, seed=9)

    # 2. Flanking angled brick & crimson spires
    paint_prism_34(
        c,
        top_pts=[(19, 8), (22, 6), (26, 8), (23, 10)],
        left_pts=[(19, 8), (23, 10), (21, 24), (18, 22)],
        right_pts=[(23, 10), (26, 8), (26, 21), (21, 24)],
        mat="brick",
        top_t=6,
        left_t=4,
        right_t=2,
        ridge=("red", 5),
        tip_t=0,
    )
    paint_prism_34(
        c,
        top_pts=[(4, 9), (7, 7), (11, 9), (8, 11)],
        left_pts=[(4, 9), (8, 11), (10, 24), (6, 21)],
        right_pts=[(8, 11), (11, 9), (12, 21), (10, 24)],
        mat="red",
        top_t=5,
        left_t=4,
        right_t=1,
        ridge=("pink", 5),
        tip_t=0,
    )

    # 3. Dominant central crimson obelisk + deep flanking crevices
    c.VL(10, 12, 12, "maple", 0)
    c.VL(19, 11, 13, "brick", 0)
    paint_prism_34(
        c,
        top_pts=[(11, 5), (15, 2), (19, 5), (15, 8)],
        left_pts=[(11, 5), (15, 8), (15, 25), (11, 23)],
        right_pts=[(15, 8), (19, 5), (19, 23), (15, 25)],
        mat="red",
        top_t=5,
        left_t=4,
        right_t=2,
        ridge=("pink", 5),
        tip_t=0,
    )
    c.R(16, 10, 2, 11, "maple", 3)

    # 4. Foreground shorter chunky brick & crimson eruption shards
    c.HL(8, 15, 5, "maple", 0)
    paint_prism_34(
        c,
        top_pts=[(7, 17), (10, 15), (13, 17), (10, 19)],
        left_pts=[(7, 17), (10, 19), (10, 26), (7, 24)],
        right_pts=[(10, 19), (13, 17), (13, 25), (10, 26)],
        mat="brick",
        top_t=5,
        left_t=4,
        right_t=1,
        ridge=("pink", 4),
        tip_t=0,
    )
    paint_prism_34(
        c,
        top_pts=[(17, 16), (20, 14), (23, 16), (20, 18)],
        left_pts=[(17, 16), (20, 18), (20, 26), (16, 25)],
        right_pts=[(20, 18), (23, 16), (23, 24), (20, 26)],
        mat="red",
        top_t=4,
        left_t=3,
        right_t=1,
        ridge=("red", 5),
        tip_t=0,
    )

    # 5. Foreground mossy slate overlaps & grounded 2px foot shadow
    paint_clay_mass(c, [(6.5, 26.8, 3.8, 2.0), (14.5, 27.4, 3.8, 1.8), (24.2, 26.8, 3.8, 2.0)], "moss", tones=(0, 2, 3, 5))
    c.foot_shadow(3, 29, 26, h=2, mat="ink", t=0)
    return c


def paint_ovoid_pod(c: MaterialCanvas, cx: float, cy: float, rx: float, ry: float) -> None:
    """Organic rounded glowing teal spore pod nestled in a dark mossy socket."""
    paint_clay_mass(c, [(cx + 0.3, cy + 0.8, rx + 0.4, ry + 0.3)], "foliage", tones=(0, 0, 1, 1), shade_br_rim=False)
    pod = paint_clay_mass(c, [(cx, cy, rx, ry)], "teal", tones=(1, 3, 4, 5), shade_br_rim=False, inner_crease=False)
    px, py = int(round(cx - rx * 0.35)), int(round(cy - ry * 0.35))
    for dx, dy in ((0, 0), (1, 0), (0, 1)):
        if (px + dx, py + dy) in pod:
            c.P(px + dx, py + dy, "glass", 6)


def build_vent_mound(ramps: PaletteRamps) -> MaterialCanvas:
    """hg-w05-fungi-vent-mound (formClass=B): 3/4 organic mossy mound with dark crater rim & glowing teal spore pods."""
    c = MaterialCanvas(32, 32, ramps)

    # 1. Asymmetric 3/4 dark earth/root buttresses at base
    paint_clay_mass(
        c,
        [(7.2, 23.8, 5.2, 4.5), (13.8, 24.8, 6.8, 4.2), (20.8, 24.4, 6.4, 4.4), (25.5, 23.4, 4.5, 4.0)],
        "wood",
        tones=(0, 1, 3, 4),
    )

    # 2. Multi-lobed 3/4 mossy mound body with broad 40% upper plateau
    paint_clay_mass(
        c,
        [
            (9.2, 14.2, 6.0, 5.2),
            (15.2, 12.4, 7.6, 5.4),
            (22.2, 15.2, 5.8, 5.2),
            (11.2, 19.8, 6.4, 4.8),
            (19.8, 20.0, 6.6, 4.8),
            (15.5, 22.2, 6.0, 4.2),
        ],
        "moss",
        tones=(0, 1, 3, 4),
    )
    paint_clay_mass(
        c,
        [(8.8, 12.2, 4.4, 3.2), (14.2, 9.2, 5.5, 2.6), (12.2, 17.6, 4.5, 2.8), (21.8, 17.5, 4.0, 2.8)],
        "foliage",
        tones=(1, 2, 4, 5),
        shade_br_rim=False,
    )

    # Chunky 3px root ribs gripping front slopes
    c.poly([(6, 19), (8, 19), (7, 27), (4, 27)], lambda x, y: ("cedar", 4 if x <= 6 else 2))
    c.VL(8, 20, 7, "wood", 1)
    c.poly([(23, 19), (25, 19), (27, 27), (24, 27)], lambda x, y: ("wood", 3 if x <= 25 else 1))

    # 3. Raised 3/4 crater collar & dark foreshortened crater throat on upper plateau
    paint_clay_mass(
        c,
        [(11.8, 11.6, 4.2, 3.0), (15.8, 11.0, 5.2, 3.2), (19.8, 11.8, 4.0, 3.0)],
        "moss",
        tones=(1, 2, 4, 5),
        shade_br_rim=False,
    )
    c.HL(10, 15, 11, "foliage", 1)
    c.HL(12, 16, 7, "moss", 0)
    c.HL(11, 14, 9, "moss", 5)

    c.poly(
        [(10, 11), (15, 9), (20, 10), (21, 12), (18, 13), (12, 13)],
        lambda x, y: ("ink", 0 if y <= 11 else 1),
    )
    c.HL(12, 9, 7, "foliage", 0)
    c.R(12, 12, 6, 2, "teal", 2)

    # 4. Rounded glowing teal spore pods + rising 2x2 / 3x2 spore puffs
    paint_ovoid_pod(c, 15.8, 11.2, 2.3, 1.7)
    paint_ovoid_pod(c, 8.8, 16.8, 2.3, 2.0)
    paint_ovoid_pod(c, 15.0, 21.5, 2.6, 2.0)
    paint_ovoid_pod(c, 22.0, 17.5, 2.2, 1.9)
    paint_ovoid_pod(c, 20.2, 24.0, 1.8, 1.6)

    c.R(13, 5, 3, 2, "teal", 4)
    c.P(13, 5, "glass", 6)
    c.P(15, 6, "teal", 2)
    c.R(18, 3, 2, 2, "teal", 5)
    c.P(18, 3, "glass", 6)

    c.foot_shadow(3, 29, 26, h=2, mat="ink", t=0)
    return c


def main() -> None:
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    builders = {
        "hg-w05-fungi-sapphire-cluster": build_sapphire_cluster,
        "hg-w05-anom-floating-shards": build_floating_shards,
        "hg-w05-fungi-red-cluster": build_red_cluster,
        "hg-w05-fungi-vent-mound": build_vent_mound,
    }
    for name in TARGETS:
        canvas = builders[name](ramps)
        canvas.save(OUT_DIR / f"{name}.png")
        print(f"Wrote {name}.png ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
