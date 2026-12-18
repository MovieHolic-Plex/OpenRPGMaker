#!/usr/bin/env python3
"""Generator for occult_zombie oz05_b13 micro-batch (4 forest sprites).

Derek Yu v3.1 + OPRN v5 craft mode:
- Locked palette: occult-zombie.json (zero #000000)
- Multi-lobed 3D clay volumes lit from 45-deg top-left, 3-8px contiguous value clusters
- Selective outlining (open sunlit top-left crowns, shaded bottom-right crevices)
- Chunky 2-5px stems/canes/roots/talismans & true 30-45% 3/4 top planes
"""
from __future__ import annotations

import math
from pathlib import Path
import sys

sys.path.insert(0, "/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9/harness/object-gen-v2")
from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster

PALETTE_PATH = Path(
    "/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9/harness/object-gen-v2/palettes/occult-zombie.json"
)
PIECES_DIR = Path(__file__).resolve().parent / "pieces"


def sculpt_lobe_cluster(
    c: MaterialCanvas,
    lobes: list[tuple[float, float, float, float]],
    mat: str,
    *,
    tones: tuple[int, int, int, int] = (1, 2, 3, 4),
    seed: int = 0,
    crevice_mat: str | None = None,
    crevice_t: int = 0,
    crease: bool = True,
) -> None:
    """Sculpt overlapping 3D clay lobes with open top-left rims and bottom-right sel-out."""
    t_shd, t_mid, t_lit, t_hi = tones
    pts: dict[tuple[int, int], tuple[int, float, float, float]] = {}
    for k, (cx, cy, rx, ry) in enumerate(lobes):
        for y in range(int(cy - ry - 1), int(cy + ry + 2)):
            for x in range(int(cx - rx - 1), int(cx + rx + 2)):
                if not (0 <= x < c.w and 0 <= y < c.h):
                    continue
                dx = (x + 0.5 - cx) / max(rx, 0.1)
                dy = (y + 0.5 - cy) / max(ry, 0.1)
                d = dx * dx + dy * dy
                if d <= 1.0:
                    pts[(x, y)] = (k, dx, dy, d)
    if not pts:
        return

    cx_mean = sum(l[0] for l in lobes) / len(lobes)
    cy_mean = sum(l[1] for l in lobes) / len(lobes)
    for (x, y), (k, dx, dy, d) in pts.items():
        nz = math.sqrt(max(0.0, 1.0 - d))
        lit = (-0.65 * dx - 0.76 * dy) * 0.78 + nz * 0.38
        _, ct = tex_cluster(x, y, mat, 0, s=seed + k * 5, scale=4, amt=0.26)
        lit += ct * 0.14
        tone = t_hi if lit > 0.62 else t_lit if lit > 0.20 else t_mid if lit > -0.22 else t_shd
        c.P(x, y, mat, tone)

    if crease:
        for (x, y), (k, dx, dy, d) in pts.items():
            up = pts.get((x, y - 1))
            if up and up[0] < k and d > 0.60 and dy < -0.15:
                c.P(x, y - 1, mat, t_shd)

    for (x, y) in pts:
        dn_out = (x, y + 1) not in pts
        rt_out = (x + 1, y) not in pts
        up_out = (x, y - 1) not in pts
        lf_out = (x - 1, y) not in pts
        if dn_out and not up_out:
            if crevice_mat is not None and x >= cx_mean - 1:
                c.P(x, y, crevice_mat, crevice_t)
            else:
                c.P(x, y, mat, max(0, t_shd - 1))
        elif rt_out and not lf_out and y >= cy_mean - 1:
            c.P(x, y, mat, t_shd)


def draw_thick_arch_cane(
    c: MaterialCanvas,
    pts: list[tuple[int, int]],
    mat: str,
    *,
    tones: tuple[int, int, int] = (1, 2, 4),
    thorns: list[tuple[int, int, int]] | None = None,
) -> None:
    """Draw a 3px chunky gnarled cane with lit upper-left edge, shaded belly, and 2px hooked thorns."""
    t_shd, t_mid, t_lit = tones
    backbone: list[tuple[int, int]] = []
    for i in range(len(pts) - 1):
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for k in range(steps + 1):
            backbone.append((int(round(x0 + (x1 - x0) * k / steps)), int(round(y0 + (y1 - y0) * k / steps))))

    for px, py in backbone:
        c.P(px + 1, py + 1, mat, t_shd)
        c.P(px, py + 1, mat, t_shd)
    for px, py in backbone:
        c.P(px + 1, py, mat, t_mid)
        c.P(px, py, mat, t_mid)
    for idx, (px, py) in enumerate(backbone):
        c.P(px, py - 1, mat, t_lit if (idx // 4) % 3 != 2 else t_mid + 1)

    for frac_idx, dx, dy in (thorns or ()):
        bx, by = backbone[min(len(backbone) - 1, max(0, frac_idx))]
        c.P(bx + dx, by + dy, "cedar", 4 if dy <= 0 else 3)
        c.P(bx + dx + (1 if dx >= 0 else -1), by + dy, "cedar", 3 if dy <= 0 else 2)
        c.P(bx + dx, by + dy + 1, mat, t_mid)


def gen_stump_split_tal(ramps: PaletteRamps) -> MaterialCanvas:
    """oz-w05-stump-split-tal (16x32): 부적 꽂힌 쪼개진 그루터기 (formClass=A, decal=False)."""
    c = MaterialCanvas(16, 32, ramps)

    sculpt_lobe_cluster(
        c,
        [
            (3.5, 26.2, 2.8, 2.2),
            (6.5, 27.0, 3.0, 2.4),
            (9.8, 26.8, 2.8, 2.3),
            (12.5, 26.0, 2.6, 2.1),
            (7.8, 24.0, 4.6, 2.8),
        ],
        "wood",
        tones=(1, 2, 3, 4),
        seed=17,
        crevice_mat="darkwood",
    )

    for y in range(16, 27):
        for x in range(3, 13):
            t = 4 if x in (3, 4) and y < 23 else 3 if x in (3, 4, 5) else 2 if x in (6, 9, 10) else 1
            c.P(x, y, "wood", t)
        c.P(12, y, "darkwood", 1 if y < 22 else 0)

    c.R(1, 26, 3, 2, "wood", 4)
    c.HL(1, 28, 3, "wood", 2)
    c.R(5, 27, 3, 2, "wood", 3)
    c.HL(5, 29, 3, "darkwood", 1)
    c.R(11, 26, 3, 2, "wood", 2)
    c.HL(11, 28, 3, "darkwood", 0)

    sculpt_lobe_cluster(c, [(3.8, 23.8, 2.4, 1.8), (5.4, 24.8, 2.0, 1.6)], "moss", tones=(1, 2, 3, 4), seed=5, crease=False)

    # Left taller lightning-split prong (x=2..6, y=6..18) with true 3/4 slanted wood top plane
    for y in range(10, 18):
        c.P(2, y, "wood", 4)
        c.P(3, y, "wood", 5 if y < 15 else 4)
        c.P(4, y, "wood", 3)
        c.P(5, y, "wood", 2)
        c.P(6, y, "darkwood", 1)
    c.R(3, 6, 2, 2, "cedar", 6)
    c.R(2, 8, 4, 4, "cedar", 5)
    c.HL(2, 8, 3, "cedar", 6)
    c.R(3, 9, 2, 2, "floorwood", 4)
    c.HL(2, 11, 4, "cedar", 6)
    c.HL(3, 12, 3, "wood", 2)
    c.VL(6, 9, 10, "darkwood", 1)
    c.VL(7, 13, 11, "ink", 0)

    # Right shorter split prong (x=10..13, y=9..19) leaving crisp open lightning V-cleft at x=7..9, y=8..12
    for y in range(13, 19):
        c.P(10, y, "darkwood", 1)
        c.P(11, y, "wood", 3 if y < 16 else 2)
        c.P(12, y, "wood", 2 if y < 16 else 1)
        c.P(13, y, "darkwood", 1)
    c.R(11, 9, 2, 2, "cedar", 5)
    c.R(10, 11, 4, 3, "cedar", 4)
    c.HL(10, 11, 3, "cedar", 5)
    c.R(11, 12, 2, 2, "floorwood", 3)
    c.HL(10, 13, 3, "cedar", 5)
    c.VL(9, 13, 10, "darkwood", 0)

    # Weathered 4px-wide paper talisman wedged into cleft (x=6..10, y=12..21)
    c.R(6, 12, 3, 2, "yellow", 4)
    c.P(6, 12, "yellow", 5)
    for y in range(14, 21):
        ox = 6 if y < 18 else 7
        c.P(ox, y, "yellow", 5 if y < 18 else 4)
        c.P(ox + 1, y, "yellow", 4)
        c.P(ox + 2, y, "yellow", 4 if y < 17 else 3)
        c.P(ox + 3, y, "yellow", 2)
    c.R(7, 21, 3, 1, "yellow", 3)
    c.P(9, 21, "yellow", 2)
    c.R(7, 13, 2, 2, "red", 3)
    c.P(7, 14, "maple", 4)
    c.R(7, 16, 2, 2, "red", 2)
    c.R(8, 18, 2, 2, "maple", 3)

    c.foot_shadow(2, 29, 12, h=2, mat="ink", t=0)
    return c


def gen_bramble_black_thorn(ramps: PaletteRamps) -> MaterialCanvas:
    """oz-w05-bramble-black-thorn (48x32): 폐가 검은 가시덩굴 (formClass=A, decal=False)."""
    c = MaterialCanvas(48, 32, ramps)

    sculpt_lobe_cluster(
        c,
        [(9.0, 26.5, 5.5, 2.6), (17.5, 26.8, 6.2, 2.6), (26.0, 27.0, 6.5, 2.5), (34.5, 26.8, 6.0, 2.6), (40.5, 26.2, 4.8, 2.4)],
        "soil",
        tones=(1, 2, 3, 4),
        seed=21,
        crevice_mat="ink",
    )
    sculpt_lobe_cluster(
        c,
        [
            (10.0, 19.5, 6.8, 6.5),
            (18.0, 17.5, 7.5, 7.8),
            (25.5, 19.0, 6.8, 6.8),
            (33.5, 17.8, 7.6, 7.5),
            (40.0, 20.5, 5.8, 5.8),
            (14.5, 13.0, 6.2, 5.5),
            (35.0, 13.5, 6.0, 5.2),
        ],
        "foliage",
        tones=(0, 0, 1, 2),
        seed=33,
        crevice_mat="ink",
    )

    olive_groups = [
        ([(12.5, 10.5, 4.8, 4.0), (16.5, 11.2, 4.5, 3.8), (9.5, 13.0, 4.2, 3.6), (14.0, 14.0, 4.8, 3.6)], "midori", (1, 2, 3, 4), 41),
        ([(6.0, 18.5, 4.2, 3.6), (9.5, 19.5, 4.6, 3.8), (5.5, 22.0, 3.8, 3.2), (10.5, 22.8, 4.4, 3.2)], "foliage", (0, 1, 2, 3), 47),
        ([(17.0, 20.5, 5.0, 4.0), (21.0, 21.5, 4.8, 3.8), (15.5, 23.5, 4.6, 3.2)], "midori", (1, 2, 3, 4), 53),
        ([(23.5, 15.0, 4.6, 3.8), (27.5, 15.8, 4.5, 3.8), (25.5, 18.5, 4.8, 3.6)], "moss", (1, 2, 3, 4), 59),
        ([(33.0, 11.0, 4.8, 3.8), (37.2, 12.2, 4.6, 3.8), (31.0, 14.0, 4.4, 3.5), (35.5, 15.0, 4.8, 3.6)], "midori", (1, 2, 3, 4), 67),
        ([(30.5, 21.5, 5.0, 3.8), (35.0, 22.2, 5.2, 3.8), (32.5, 24.5, 4.6, 3.0)], "foliage", (0, 1, 2, 3), 71),
        ([(40.5, 18.0, 4.2, 3.6), (42.8, 21.2, 3.8, 3.4), (39.5, 23.5, 4.4, 3.2)], "moss", (0, 1, 2, 3), 79),
    ]
    for lobes, mat, tones, sd in olive_groups:
        sculpt_lobe_cluster(c, lobes, mat, tones=tones, seed=sd, crevice_mat="ink")

    # Intertwined 3px charcoal & dark-wood thorny canes woven through the dark-olive bramble masses
    draw_thick_arch_cane(
        c,
        [(4, 25), (8, 15), (14, 7), (21, 11), (27, 19), (32, 26)],
        "kuro",
        tones=(1, 2, 4),
        thorns=[(4, -2, -1), (10, 0, -2), (15, 1, -2), (21, 2, -1)],
    )
    draw_thick_arch_cane(
        c,
        [(13, 26), (19, 17), (26, 11), (34, 8), (41, 14), (44, 24)],
        "darkwood",
        tones=(1, 2, 4),
        thorns=[(6, -2, -1), (13, 0, -2), (20, 1, -2), (26, 2, 0)],
    )
    draw_thick_arch_cane(
        c,
        [(7, 21), (16, 16), (24, 21), (33, 16), (42, 22)],
        "kuro",
        tones=(0, 2, 3),
        thorns=[(5, 0, -2), (14, 1, 2), (22, 0, -2), (30, 2, -1)],
    )
    draw_thick_arch_cane(
        c,
        [(10, 26), (17, 23), (26, 26), (35, 23), (41, 26)],
        "wood",
        tones=(1, 2, 3),
        thorns=[(5, 0, -2), (16, 1, -2), (23, -1, -2)],
    )

    # Foreground dark-olive bramble clumps overlapping cane crossings for true 3D tangle depth
    sculpt_lobe_cluster(c, [(19.5, 15.8, 3.6, 2.8), (22.0, 16.5, 3.2, 2.6)], "midori", tones=(1, 2, 3, 4), seed=83, crease=False)
    sculpt_lobe_cluster(c, [(21.5, 24.5, 3.8, 2.6), (24.5, 25.2, 3.4, 2.4)], "midori", tones=(0, 1, 2, 3), seed=87, crease=False)
    sculpt_lobe_cluster(c, [(35.5, 19.2, 3.6, 2.8), (38.0, 20.0, 3.2, 2.5)], "moss", tones=(1, 2, 3, 4), seed=89, crease=False)

    c.foot_shadow(4, 28, 40, h=2, mat="ink", t=0)
    c.foot_shadow(7, 29, 34, h=2, mat="ink", t=0)
    return c


def draw_fern_frond_3d(
    c: MaterialCanvas,
    pts: list[tuple[float, float, float]],
    mat: str,
    *,
    tones: tuple[int, int, int, int] = (1, 2, 4, 5),
    rib_mat: str = "midori",
    rib_t: int = 4,
    under_shadow: bool = True,
) -> None:
    """Sculpt a thick 4-6px pinnate 3D fern frond from overlapping leaflet pairs + 2px central rachis."""
    lobes = [(cx, cy, r * 1.15, r * 0.95) for cx, cy, r in pts]
    sculpt_lobe_cluster(
        c,
        lobes,
        mat,
        tones=tones,
        seed=int(pts[0][0] * 7 + pts[-1][1] * 3),
        crevice_mat="ink" if under_shadow else "foliage",
        crevice_t=0,
        crease=False,
    )
    for i in range(len(pts) - 1):
        x0, y0, _ = pts[i]
        x1, y1, _ = pts[i + 1]
        steps = max(int(abs(x1 - x0)), int(abs(y1 - y0)), 1)
        for k in range(steps + 1):
            px = int(round(x0 + (x1 - x0) * k / steps))
            py = int(round(y0 + (y1 - y0) * k / steps))
            c.P(px, py, rib_mat, rib_t)
            c.P(px + 1, py + 1, mat, max(1, tones[1]))


def gen_fern_shade_thicket(ramps: PaletteRamps) -> MaterialCanvas:
    """oz-w05-fern-shade-thicket (32x32): 응달 고사리·양치 수풀 (formClass=A, decal=False)."""
    c = MaterialCanvas(32, 32, ramps)

    sculpt_lobe_cluster(
        c,
        [(10.0, 25.8, 4.8, 2.6), (15.5, 26.5, 5.5, 2.6), (21.5, 26.0, 5.0, 2.6), (15.5, 23.8, 6.2, 2.8)],
        "soil",
        tones=(1, 2, 3, 4),
        seed=12,
        crevice_mat="ink",
    )
    c.box3(22, 23, 5, 2, 3, "stone", tt=4, ft=2, grain=False)
    c.HL(22, 23, 3, "moss", 3)

    sculpt_lobe_cluster(
        c,
        [(12.0, 17.5, 5.5, 5.0), (19.5, 18.0, 5.5, 5.0), (15.8, 15.0, 6.0, 5.2), (15.8, 20.5, 6.2, 4.5)],
        "foliage",
        tones=(0, 1, 2, 2),
        seed=19,
        crevice_mat="ink",
    )

    # Back, lateral, and foreground 3/4 arching mountain fern fronds
    draw_fern_frond_3d(c, [(14.5, 15.0, 2.6), (12.0, 11.5, 2.8), (9.5, 8.5, 2.5), (7.0, 6.5, 2.0)], "foliage", tones=(1, 3, 4, 5), rib_mat="midori", rib_t=5, under_shadow=False)
    draw_fern_frond_3d(c, [(16.0, 14.5, 2.6), (16.0, 10.8, 2.9), (15.5, 7.5, 2.5), (15.0, 5.2, 1.9)], "foliage", tones=(1, 3, 4, 5), rib_mat="foliage", rib_t=5, under_shadow=False)
    draw_fern_frond_3d(c, [(18.0, 15.0, 2.6), (20.8, 11.8, 2.8), (23.5, 9.2, 2.4), (25.5, 7.5, 1.9)], "teal", tones=(0, 1, 2, 3), rib_mat="foliage", rib_t=4)
    draw_fern_frond_3d(c, [(13.5, 17.0, 2.8), (9.8, 15.5, 3.1), (6.2, 15.2, 2.8), (3.5, 16.5, 2.1)], "foliage", tones=(1, 3, 4, 5), rib_mat="midori", rib_t=5)
    draw_fern_frond_3d(c, [(18.5, 17.5, 2.8), (22.2, 16.2, 3.1), (25.8, 16.2, 2.8), (28.2, 17.8, 2.1)], "teal", tones=(0, 1, 2, 3), rib_mat="foliage", rib_t=3)
    draw_fern_frond_3d(c, [(14.0, 19.0, 2.7), (10.5, 20.8, 3.0), (7.5, 22.8, 2.6), (5.5, 24.8, 2.0)], "foliage", tones=(1, 2, 4, 5), rib_mat="midori", rib_t=4)
    draw_fern_frond_3d(c, [(18.0, 19.2, 2.7), (21.0, 21.0, 2.9), (23.5, 23.0, 2.5)], "foliage", tones=(0, 1, 2, 3), rib_mat="teal", rib_t=3)
    draw_fern_frond_3d(c, [(15.8, 19.5, 2.8), (15.2, 22.5, 3.1), (14.5, 25.2, 2.6), (14.0, 27.0, 1.9)], "foliage", tones=(1, 2, 3, 4), rib_mat="foliage", rib_t=5)

    # Smooth curved 3px fiddlehead shoots unfurling from rosette center (no hollow donut pixel)
    c.R(13, 12, 2, 5, "foliage", 4)
    c.VL(14, 12, 5, "foliage", 2)
    c.R(11, 10, 3, 2, "foliage", 5)
    c.HL(11, 10, 2, "foliage", 6)
    c.R(17, 14, 2, 4, "foliage", 3)
    c.R(18, 12, 3, 2, "midori", 5)
    c.HL(18, 13, 2, "foliage", 3)

    c.foot_shadow(6, 28, 21, h=2, mat="ink", t=0)
    return c


def draw_spider_lily_umbel(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    y_base: int,
    *,
    rx: float = 4.6,
    ry: float = 2.8,
    stem_w: int = 2,
    seed: int = 0,
) -> None:
    """Draw one 3/4 dark-green scape stalk + blood-crimson spider-lily umbel (chunky >=2px, zero 1px dots)."""
    sx = cx - stem_w // 2
    for y in range(cy + 1, y_base + 1):
        c.P(sx, y, "foliage", 3 if y < y_base - 1 else 2)
        c.P(sx + 1, y, "foliage", 2 if stem_w >= 3 else 1)
        if stem_w >= 3:
            c.P(sx + 2, y, "foliage", 1)

    lobes = [
        (cx - rx * 0.50, cy - ry * 0.20, rx * 0.54, ry * 0.65),
        (cx + rx * 0.02, cy - ry * 0.45, rx * 0.56, ry * 0.66),
        (cx + rx * 0.50, cy - ry * 0.15, rx * 0.52, ry * 0.64),
        (cx - rx * 0.32, cy + ry * 0.35, rx * 0.54, ry * 0.64),
        (cx + rx * 0.34, cy + ry * 0.38, rx * 0.53, ry * 0.64),
    ]
    sculpt_lobe_cluster(c, lobes, "maple", tones=(1, 2, 3, 4), seed=seed, crevice_mat="red", crevice_t=0, crease=False)

    # Crimson-vermilion 3/4 top whorl highlights + chunky 2px recurved spider-lily petal flares
    lx, rx_end = int(round(cx - rx)), int(round(cx + rx - 1))
    ty, by = int(round(cy - ry)), int(round(cy + ry))
    c.R(lx + 1, ty, 3, 2, "red", 3)
    c.HL(lx + 1, ty, 2, "red", 4)
    c.R(cx, ty, 2, 2, "maple", 4)
    c.R(cx - 1, cy, 2, 2, "red", 1)
    # Chunky 2px outward arching recurved spider-lily petals/stamens
    c.R(lx - 1, cy - 1, 2, 2, "maple", 4)
    c.R(lx - 2, cy + 1, 2, 2, "red", 2)
    c.R(rx_end, cy - 1, 2, 2, "maple", 3)
    c.R(rx_end + 1, cy + 1, 2, 2, "maple", 1)
    c.R(cx - 3, by, 2, 2, "red", 2)
    c.R(cx + 2, by, 2, 2, "maple", 1)


def gen_flora_spider_lily(ramps: PaletteRamps) -> MaterialCanvas:
    """oz-w05-flora-spider-lily (32x32): 핏빛 꽃무릇(석산) 군락 (formClass=C, decal=True)."""
    c = MaterialCanvas(32, 32, ramps)

    # Walkable low 3/4 damp moss & basal dark-green shoot pads (skip foot_shadow on decal=True)
    sculpt_lobe_cluster(c, [(8.5, 19.5, 3.8, 2.0), (11.5, 20.2, 3.2, 1.8)], "moss", tones=(1, 2, 3, 3), seed=11, crease=False)
    sculpt_lobe_cluster(c, [(21.5, 21.5, 4.0, 2.1), (24.5, 22.2, 3.2, 1.8)], "foliage", tones=(1, 2, 3, 3), seed=23, crease=False)
    sculpt_lobe_cluster(c, [(10.5, 27.5, 4.2, 2.0), (16.5, 27.0, 4.6, 2.1), (20.5, 27.5, 3.5, 1.8)], "moss", tones=(1, 2, 3, 4), seed=37, crease=False)

    c.R(4, 20, 3, 2, "foliage", 3)
    c.R(25, 22, 3, 2, "foliage", 2)
    c.R(7, 27, 3, 2, "foliage", 3)
    c.R(21, 27, 3, 2, "foliage", 1)

    # Five staggered 3/4 blood-crimson spider-lily stalks + umbel blooms (back-to-front)
    draw_spider_lily_umbel(c, cx=10, cy=7, y_base=19, rx=4.4, ry=2.6, stem_w=3, seed=41)
    draw_spider_lily_umbel(c, cx=23, cy=9, y_base=21, rx=4.2, ry=2.5, stem_w=2, seed=53)
    draw_spider_lily_umbel(c, cx=7, cy=16, y_base=26, rx=4.0, ry=2.4, stem_w=2, seed=67)
    draw_spider_lily_umbel(c, cx=19, cy=16, y_base=27, rx=4.6, ry=2.8, stem_w=3, seed=79)
    draw_spider_lily_umbel(c, cx=13, cy=22, y_base=28, rx=3.6, ry=2.2, stem_w=2, seed=97)
    return c


def main() -> None:
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    targets = {
        "oz-w05-stump-split-tal": gen_stump_split_tal,
        "oz-w05-bramble-black-thorn": gen_bramble_black_thorn,
        "oz-w05-fern-shade-thicket": gen_fern_shade_thicket,
        "oz-w05-flora-spider-lily": gen_flora_spider_lily,
    }
    for item_id, fn in targets.items():
        canvas = fn(ramps)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
