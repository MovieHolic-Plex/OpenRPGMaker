#!/usr/bin/env python3
"""Beodeul Great Forest Master Ecosystem micro-batch bd_eco_b73 generator (OPRN v5 + Derek Yu v3.1)."""
from __future__ import annotations

import math
import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/palette_beodeul_ecosystem_v2.json"
OUT_DIR = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/bd_eco_b73/pieces"


def paint_tuft(mc: MaterialCanvas, cx: int, cy: int, w: int, h: int, mat: str, t: int, shape: int = 0) -> None:
    """Paint a crisp 2-5px stepped leaf/moss cluster (zero 1px speckles, zero smooth circles)."""
    x0 = cx - w // 2
    y0 = cy - h // 2
    for dy in range(h):
        for dx in range(w):
            if w >= 3 and h >= 2:
                if dy == 0 and dx == w - 1 and shape % 2 == 0:
                    continue
                if dy == h - 1 and dx == 0 and shape % 2 == 1:
                    continue
                if w >= 4 and h >= 3 and dy == 0 and dx == 0 and shape % 3 == 0:
                    continue
            mc.P(x0 + dx, y0 + dy, mat, t)


def moss_pad(mc: MaterialCanvas, cx: int, cy: int, mat: str = "oak_foliage", seed: int = 0, bright: bool = True) -> None:
    """Build a multi-step jagged 2-5px moss cushion with 45-deg top-left value planes."""
    hi = mc.ramp_len(mat) - 1
    paint_tuft(mc, cx + 1, cy + 1, 5, 3, mat, max(1, hi - 3), shape=seed)
    paint_tuft(mc, cx, cy, 5, 3, mat, hi - 2, shape=seed + 1)
    paint_tuft(mc, cx - 1, cy - 1, 4, 2, mat, hi - (0 if bright else 1), shape=seed + 2)


def clean_speckles(mc: MaterialCanvas, protect_mats: tuple[str, ...] = ("fungi_berry", "ginkgo_gold")) -> None:
    """Remove accidental isolated 1px single-tone noise while keeping >=2px details crisp."""
    for _ in range(2):
        updates: list[tuple[int, int, str, int]] = []
        for y in range(mc.h):
            for x in range(mc.w):
                cur = mc.get(x, y)
                if cur is None or cur[0] in protect_mats:
                    continue
                nbs: list[tuple[str, int]] = []
                same = 0
                for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    g = mc.get(x + ox, y + oy)
                    if g is not None:
                        nbs.append(g)
                        if g == cur:
                            same += 1
                if same == 0 and len(nbs) >= 3:
                    best = max(set(nbs), key=nbs.count)
                    updates.append((x, y, best[0], best[1]))
        for x, y, mat, t in updates:
            mc.P(x, y, mat, t)


def build_spirit_shrine_sm(ramps: PaletteRamps) -> MaterialCanvas:
    """32x32 3/4 miniature pitched-stone spirit shrine nestled in moss with warm glowing offering candle."""
    mc = MaterialCanvas(32, 32, ramps)

    # 1. Grounded mossy forest bed & stepped 3/4 stone plinth (x=5..26, y=21..28)
    moss_pad(mc, 7, 25, "oak_foliage", seed=1, bright=True)
    moss_pad(mc, 25, 25, "oak_foliage", seed=4, bright=False)

    mc.F(6, 21, 20, 3, lambda wx, wy, lx, ly: tex_cluster(wx, wy, "slate_stone", 4 if lx < 12 else 3, s=11, scale=3))
    mc.HL(6, 23, 19, "slate_stone", 5)
    mc.F(6, 24, 20, 4, lambda wx, wy, lx, ly: tex_cluster(wx, wy, "slate_stone", 2 if lx < 13 else 1, s=19, scale=3))
    mc.HL(6, 24, 20, "slate_stone", 1)
    mc.VL(13, 25, 3, "slate_stone", 0)
    mc.VL(20, 24, 4, "slate_stone", 0)
    mc.HL(7, 27, 19, "slate_stone", 0)

    # Staggered offering altar step in front (x=10..19, y=26..29)
    mc.R(10, 26, 9, 2, "roman_marble", 4)
    mc.HL(10, 26, 7, "roman_marble", 5)
    mc.R(10, 28, 9, 2, "slate_stone", 1)
    mc.HL(11, 29, 8, "slate_stone", 0)

    # 2. Carved stone shrine body & deep candlelit niche (x=8..23, y=13..22)
    mc.F(8, 13, 4, 9, lambda wx, wy, lx, ly: ("roman_marble", 5 if lx == 0 else 4 if lx < 3 else 3))
    mc.F(20, 13, 4, 9, lambda wx, wy, lx, ly: ("slate_stone", 3 if lx == 0 else 2 if lx < 3 else 1))
    mc.VL(23, 14, 8, "slate_stone", 0)

    mc.R(12, 14, 8, 8, "red_cedar", 0)
    mc.R(12, 14, 8, 2, "oak_foliage", 0)
    mc.VL(12, 16, 5, "red_cedar", 3)
    mc.VL(19, 17, 4, "red_cedar", 2)
    mc.HL(12, 21, 8, "autumn_amber", 2)
    mc.HL(13, 22, 6, "roman_marble", 4)

    # Offering candle + warm glowing flame & golden aura
    mc.R(15, 19, 2, 3, "birch_cream", 5)
    mc.P(16, 20, "birch_cream", 3)
    mc.P(16, 21, "birch_cream", 3)
    mc.R(14, 16, 4, 3, "autumn_amber", 3)
    mc.R(14, 16, 3, 2, "autumn_amber", 4)
    mc.R(15, 15, 2, 2, "autumn_amber", 5)
    mc.R(15, 16, 2, 2, "fungi_berry", 5)

    # 3. 3/4 Pitched carved-stone gable roof (x=4..27, y=3..14) with sunlit left roof plane & shaded right slope
    mc.R(14, 3, 4, 2, "roman_marble", 5)  # carved stone ridge finial cap
    for ry in range(5, 13):
        half = 3 + int((ry - 4) * 1.15)
        x0 = max(4, 16 - half)
        x1 = min(27, 15 + half)
        for rx in range(x0, x1 + 1):
            course_seam = (ry == 9) or ((rx - x0) % 5 == 4 and ry >= 8)
            if rx < 16:
                # Left pitched stone roof plane (45-deg top-left sunlit)
                base_t = 6 if (ry <= 7 and rx < 13) else 5 if ry <= 9 else 4
                mc.P(rx, ry, "roman_marble", (base_t - 1) if course_seam else base_t)
            elif rx == 16:
                # Central gable ridge spine
                mc.P(rx, ry, "roman_marble", 5 if ry < 11 else 6)
            else:
                # Right receding pitched stone slope (cooler mid-shade)
                base_t = 3 if (rx < 21 and ry <= 9) else 2 if rx < 24 else 1
                mc.P(rx, ry, "slate_stone", max(0, base_t - (1 if course_seam else 0)))

    # Chunky 2px overhanging front stone eaves (y=12..13) + cast shadow on lintel (y=14)
    mc.HL(4, 12, 13, "roman_marble", 5)
    mc.HL(17, 12, 10, "slate_stone", 3)
    mc.HL(5, 13, 12, "slate_stone", 2)
    mc.HL(17, 13, 10, "slate_stone", 1)
    mc.HL(8, 14, 15, "slate_stone", 0)

    # 4. Stepped 2-5px woodland moss tufts clinging to pitched roof & base corners
    paint_tuft(mc, 10, 7, 5, 3, "moss_olive", 4, shape=2)
    paint_tuft(mc, 9, 6, 4, 2, "moss_olive", 5, shape=1)
    paint_tuft(mc, 12, 8, 4, 2, "oak_foliage", 4, shape=3)
    paint_tuft(mc, 23, 11, 5, 3, "oak_foliage", 3, shape=0)
    paint_tuft(mc, 22, 10, 3, 2, "moss_olive", 4, shape=2)
    paint_tuft(mc, 7, 22, 5, 3, "moss_olive", 4, shape=1)
    paint_tuft(mc, 6, 21, 3, 2, "moss_olive", 5, shape=0)
    paint_tuft(mc, 24, 23, 5, 3, "oak_foliage", 2, shape=2)

    clean_speckles(mc)
    mc.foot_shadow(5, 28, 22, h=2, mat="oak_foliage", t=0)
    mc.foot_shadow(10, 30, 10, h=1, mat="oak_foliage", t=0)
    return mc


def build_well_overgrown(ramps: PaletteRamps) -> MaterialCanvas:
    """32x32 3/4 circular mossy stone well curb wrapped in briar vines with dark blue water inside."""
    mc = MaterialCanvas(32, 32, ramps)
    cx, cy = 16, 12
    rx, ry = 11.2, 5.4
    body_h = 13

    # 1. Cylindrical 3/4 ashlar stone masonry wall (y=12..27)
    for py in range(cy, cy + body_h + int(ry) + 1):
        for px in range(4, 29):
            nx = (px - cx) / rx
            if abs(nx) > 1.0:
                continue
            rim_front_y = cy + ry * math.sqrt(max(0.0, 1.0 - nx * nx))
            bot_y = rim_front_y + body_h * (0.85 + 0.15 * math.sqrt(max(0.0, 1.0 - nx * nx)))
            if py < int(rim_front_y) or py > int(round(bot_y)):
                continue
            ly = py - int(rim_front_y)
            course = ly // 4
            mortar_h = (ly % 4 == 3)
            joint_x = ((px + (3 if course % 2 else 0)) % 6 == 0)
            if nx < -0.42:
                base_t = 4
            elif nx < 0.15:
                base_t = 3
            elif nx < 0.62:
                base_t = 2
            else:
                base_t = 1
            if ly == 0:
                t = max(0, base_t - 2)
            elif py >= int(round(bot_y)) - 1 or nx > 0.85:
                t = 0 if nx > 0.35 else 1
            elif mortar_h or joint_x:
                t = max(0, base_t - 2)
            else:
                _, ct = tex_cluster(px, py, "slate_stone", base_t, s=31, scale=3, amt=0.25)
                t = max(1, min(4, ct))
            mc.P(px, py, "slate_stone", t)

    # 2. Broad 3/4 elliptical stone coping ring & deep gleaming dark-blue water shaft
    in_rx, in_ry = 7.6, 3.4
    for py in range(cy - 6, cy + 7):
        for px in range(4, 29):
            dx = px - cx
            dy = py - cy
            d_out = (dx / rx) ** 2 + (dy / ry) ** 2
            d_in = (dx / in_rx) ** 2 + (dy / in_ry) ** 2
            if d_in < 1.0:
                # Shaded inner back masonry wall (top 2px) + dark blue gleaming water surface below
                water_y = cy - 1.1
                if py < water_y:
                    wt = 2 if dx < -1 else 1 if dx < 3 else 0
                    mc.P(px, py, "slate_stone", wt)
                else:
                    wy_rel = py - water_y
                    wt = 0 if wy_rel < 0.9 else (3 if (dx < 1 and wy_rel > 1.8) else 2)
                    mc.P(px, py, "spring_water", wt)
            elif d_out <= 1.05:
                ang = math.atan2(dy * 1.8, dx)
                seam = any(abs(ang - a) < 0.11 for a in (-2.4, -1.3, -0.2, 0.9, 2.0, 2.9))
                if dx < 2 and dy <= 1:
                    mat = "roman_marble" if (dx < -2 and dy < 0) else "slate_stone"
                    top_t = 5 if dy <= 0 else 4
                elif dy > 0 and dx < 5:
                    mat = "slate_stone"
                    top_t = 5 if d_out > 0.72 else 4
                else:
                    mat = "slate_stone"
                    top_t = 3 if dy < 1 else 2
                if seam:
                    top_t = max(1, top_t - 2)
                elif d_out > 0.86 and dx > 4 and dy > 1:
                    top_t = min(top_t, 1)
                mc.P(px, py, mat, top_t)

    # Crisp 2-5px horizontal water specular gleams inside the dark blue well pool
    mc.HL(11, 12, 5, "spring_water", 5)
    mc.HL(12, 12, 3, "spring_water", 6)
    mc.HL(16, 13, 4, "spring_water", 4)
    mc.HL(17, 13, 2, "spring_water", 5)

    # 3. Woody briar vines & stepped 2-5px moss/leaf clusters wrapping outer curb (leaving water unobstructed)
    for vx, vy, vt in (
        (8, 25, 2), (9, 24, 3), (9, 23, 3), (10, 22, 3), (11, 21, 3), (12, 20, 2),
        (13, 19, 2), (14, 18, 2), (22, 15, 2), (23, 16, 2), (23, 17, 1), (24, 18, 1), (24, 19, 1),
    ):
        mc.P(vx, vy, "oak_bark", vt)
        mc.P(vx + 1, vy, "oak_bark", max(0, vt - 1))

    moss_pad(mc, 7, 16, "oak_foliage", seed=2, bright=True)
    paint_tuft(mc, 6, 15, 4, 2, "moss_olive", 5, shape=1)
    paint_tuft(mc, 11, 19, 5, 3, "oak_foliage", 4, shape=3)
    paint_tuft(mc, 10, 18, 3, 2, "lush_green", 5, shape=0)
    paint_tuft(mc, 24, 14, 5, 3, "oak_foliage", 3, shape=2)
    paint_tuft(mc, 23, 13, 3, 2, "moss_olive", 4, shape=1)
    paint_tuft(mc, 25, 18, 4, 3, "oak_foliage", 2, shape=0)
    moss_pad(mc, 8, 25, "moss_olive", seed=5, bright=True)
    paint_tuft(mc, 18, 26, 5, 3, "oak_foliage", 3, shape=2)
    paint_tuft(mc, 17, 25, 3, 2, "moss_olive", 4, shape=1)
    paint_tuft(mc, 25, 24, 5, 3, "oak_foliage", 1, shape=3)

    # 2x2 briar rosebud accents on outer vine clusters
    mc.R(7, 16, 2, 2, "fungi_berry", 3)
    mc.P(7, 16, "fungi_berry", 4)
    mc.R(23, 14, 2, 2, "fungi_berry", 2)
    mc.P(23, 14, "fungi_berry", 3)

    clean_speckles(mc)
    mc.foot_shadow(6, 27, 21, h=2, mat="oak_foliage", t=0)
    mc.foot_shadow(9, 28, 15, h=2, mat="oak_foliage", t=0)
    return mc


def build_sword_in_stone(ramps: PaletteRamps) -> MaterialCanvas:
    """32x32 3/4 beveled mossy forest boulder pierced at an angle by an ancient weathered steel broadsword."""
    mc = MaterialCanvas(32, 32, ramps)

    # 1. Sculpted faceted 3/4 forest boulder (y=16..28, broad sunlit top plateau + beveled front/side faces)
    boulder_poly = [
        (8, 16), (15, 15), (22, 16), (26, 19), (27, 24), (24, 27), (13, 28), (6, 26), (4, 22), (5, 18),
    ]

    def shade_boulder(px: int, py: int) -> tuple[str, int]:
        if py <= 20 and px <= 21 - (py - 16) // 2:
            base = 5 if (px < 15 and py <= 18) else 4
        elif py == 21 and px < 20:
            base = 5 if px < 14 else 4
        elif px < 12 and py < 26:
            base = 3
        elif px < 19 and py < 26:
            base = 2
        else:
            base = 1 if py < 27 else 0
        _, ct = tex_cluster(px, py, "slate_stone", base, s=47, scale=3, amt=0.24)
        return ("slate_stone", max(0, min(5, ct)))

    mc.poly(boulder_poly, shade_boulder)
    mc.line(12, 21, 14, 27, "slate_stone", 1)
    mc.line(20, 19, 22, 26, "slate_stone", 0)
    mc.HL(8, 27, 16, "slate_stone", 0)

    # Y-staggered companion foreground rock on lower-right (x=20..28, y=23..28)
    mc.poly(
        [(21, 23), (26, 23), (28, 25), (26, 28), (20, 28), (19, 25)],
        lambda px, py: ("slate_stone", 4 if py <= 24 and px < 25 else 2 if px < 25 and py < 27 else 0),
    )

    # 2. Stepped 2-5px lush moss cushions blanketing upper-left shoulder & base clefts
    moss_pad(mc, 8, 18, "oak_foliage", seed=3, bright=True)
    paint_tuft(mc, 7, 17, 4, 2, "moss_olive", 5, shape=0)
    paint_tuft(mc, 11, 17, 4, 2, "moss_olive", 4, shape=2)
    moss_pad(mc, 7, 25, "oak_foliage", seed=6, bright=True)
    paint_tuft(mc, 18, 27, 5, 3, "moss_olive", 3, shape=1)
    paint_tuft(mc, 22, 23, 4, 2, "oak_foliage", 3, shape=2)

    # Deep stone cleft socket on the sunlit top plane where the broadsword plunges in
    mc.R(12, 18, 5, 2, "slate_stone", 0)
    mc.HL(12, 20, 5, "roman_marble", 5)

    # 3. Heroic ancient weathered steel broadsword piercing diagonally (pommel (20,2) -> cleft (14,18))
    # Long 11px angled broadsword blade (y=8..18, 4px wide with central fuller & rust patina)
    for dy in range(8, 19):
        t_u = (dy - 8) / 10.0
        bx = int(round(17.5 - 3.5 * t_u))
        mc.P(bx - 1, dy, "spring_water", 6 if dy < 15 else 5)
        if dy in (14, 15, 16):
            mc.P(bx, dy, "autumn_amber", 3 if dy < 16 else 2)
            mc.P(bx + 1, dy, "terracotta", 3)
        else:
            mc.P(bx, dy, "wisteria_violet", 5)
            mc.P(bx + 1, dy, "slate_stone", 3 if dy < 12 else 2)
        mc.P(bx + 2, dy, "slate_stone", 1)

    paint_tuft(mc, 17, 18, 3, 2, "moss_olive", 4, shape=1)

    # Angled tarnished-bronze crossguard ((13,6) -> (22,9))
    for i in range(10):
        gx = 13 + i
        gy = 6 + (i * 3) // 9
        mc.P(gx, gy, "ginkgo_gold", 4 if i < 5 else 3)
        mc.P(gx, gy + 1, "autumn_amber", 2 if i < 6 else 1)
    mc.R(12, 6, 2, 2, "ginkgo_gold", 4)
    mc.R(22, 8, 2, 2, "autumn_amber", 2)

    # Wrapped leather grip ((18,4)..(20,6)) + faceted antique bronze pommel ((19,2)..(21,3))
    for gy, gx in ((6, 18), (5, 19), (4, 19)):
        mc.P(gx, gy, "red_cedar", 4)
        mc.P(gx + 1, gy, "red_cedar", 2)
    mc.R(19, 2, 3, 2, "ginkgo_gold", 4)
    mc.R(19, 2, 2, 2, "ginkgo_gold", 5)
    mc.P(21, 3, "autumn_amber", 2)

    clean_speckles(mc)
    mc.foot_shadow(5, 28, 22, h=2, mat="oak_foliage", t=0)
    mc.foot_shadow(11, 29, 15, h=1, mat="oak_foliage", t=0)
    return mc


def build_axe_chop_stump(ramps: PaletteRamps) -> MaterialCanvas:
    """32x32 3/4 wide oak chopping block stump with wedged steel woodcutter axe & split billets."""
    mc = MaterialCanvas(32, 32, ramps)
    cx, cy = 13, 15
    rx, ry = 8.0, 3.8
    body_h = 11

    # 1. Flared 3/4 oak root buttresses gripping forest floor (y=22..28)
    mc.poly(
        [(3, 26), (7, 22), (9, 25), (6, 27), (3, 27)],
        lambda px, py: ("oak_bark", 3 if py <= 25 and px < 7 else 2),
    )
    mc.poly(
        [(10, 24), (15, 24), (16, 28), (11, 28)],
        lambda px, py: ("oak_bark", 2 if px < 14 else 1),
    )
    mc.poly(
        [(19, 22), (23, 25), (22, 26), (18, 25)],
        lambda px, py: ("oak_bark", 1 if py < 25 else 0),
    )

    # 2. Cylindrical 45-deg top-left lit oak chopping block bark body (y=15..27)
    for py in range(cy, cy + body_h + 4):
        for px in range(5, 22):
            nx = (px - cx) / rx
            if abs(nx) > 1.0:
                continue
            rim_y = cy + ry * math.sqrt(max(0.0, 1.0 - nx * nx))
            bot_y = cy + body_h + 0.65 * ry * math.sqrt(max(0.0, 1.0 - nx * nx))
            if py < int(rim_y) or py > int(round(bot_y)):
                continue
            groove = ((px + (py // 4)) % 4 == 0)
            if nx < -0.40:
                t = 3 if not groove else 2
            elif nx < 0.20:
                t = 2 if not groove else 1
            elif nx < 0.65:
                t = 1
            else:
                t = 0
            if py == int(rim_y):
                t = max(0, t - 1)
            mc.P(px, py, "oak_bark", t)

    # 3. Broad 3/4 elliptical cut heartwood top plane (~40% visible top surface, y=11..19)
    for py in range(cy - 4, cy + 5):
        for px in range(5, 22):
            dx = (px - cx) / rx
            dy = (py - cy) / ry
            d = dx * dx + dy * dy
            if d <= 1.05:
                if d >= 0.80:
                    mc.P(px, py, "oak_bark", 3 if (dx < 0.2 and dy <= 0) else 2 if dy > 0 and dx < 0.3 else 1)
                elif 0.30 <= d <= 0.46:
                    mc.P(px, py, "red_cedar", 5 if dx < 0.2 else 4)
                else:
                    mc.P(px, py, "birch_cream", 5 if (dx < 0.25 and dy <= 0.3) else 4)
    mc.HL(9, 15, 3, "oak_bark", 2)
    mc.R(12, 14, 4, 2, "oak_bark", 0)

    moss_pad(mc, 6, 26, "moss_olive", seed=2, bright=True)
    paint_tuft(mc, 5, 25, 3, 2, "oak_foliage", 4, shape=1)

    # 4. Split firewood billets staggered beside stump on lower-right (x=17..28, y=20..29)
    mc.poly(
        [(20, 22), (27, 20), (28, 22), (21, 24)],
        lambda px, py: ("birch_cream", 5 if px < 25 else 4),
    )
    mc.poly(
        [(21, 24), (28, 22), (28, 24), (21, 26)],
        lambda px, py: ("oak_bark", 2 if px < 25 else 0),
    )
    mc.poly(
        [(17, 25), (24, 24), (26, 26), (19, 27)],
        lambda px, py: ("red_cedar", 6 if px < 22 else 5),
    )
    mc.HL(18, 26, 6, "birch_cream", 5)
    mc.poly(
        [(17, 27), (26, 26), (26, 28), (18, 29)],
        lambda px, py: ("oak_bark", 1 if px < 22 else 0),
    )

    # 5. Woodcutter's steel-headed axe wedged cleanly into top grain + continuous ash-wood haft
    axe_poly = [(11, 15), (10, 12), (14, 8), (17, 10), (16, 13), (15, 15)]

    def shade_axe_head(px: int, py: int) -> tuple[str, int]:
        if px <= 12 or py >= 14:
            return ("spring_water", 6)
        if px <= 14 and py <= 12:
            return ("wisteria_violet", 5)
        if px >= 16:
            return ("slate_stone", 1)
        return ("slate_stone", 3)

    mc.poly(axe_poly, shade_axe_head)
    mc.R(15, 9, 2, 2, "slate_stone", 1)

    # Continuous every-column diagonal wooden axe haft (dx=0..9 from (16,9) up to (25,3))
    for step in range(10):
        hx = 16 + step
        hy = int(round(9.2 - step * 0.68))
        mc.P(hx, hy - 1, "birch_cream", 5)
        mc.P(hx, hy, "oak_bark", 4 if step < 8 else 3)
        mc.P(hx, hy + 1, "oak_bark", 2 if step < 7 else 1)
    # Swelled fawn's-foot handle knob at end (x=25..26, y=2..4)
    mc.R(25, 2, 2, 2, "birch_cream", 5)
    mc.R(25, 4, 2, 1, "oak_bark", 2)

    clean_speckles(mc)
    mc.foot_shadow(5, 28, 17, h=2, mat="oak_foliage", t=0)
    mc.foot_shadow(17, 29, 10, h=2, mat="oak_foliage", t=0)
    return mc


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    targets = {
        "bd-eco-ruin-spirit-shrine-sm": build_spirit_shrine_sm,
        "bd-eco-ruin-well-overgrown": build_well_overgrown,
        "bd-eco-ruin-sword-in-stone": build_sword_in_stone,
        "bd-eco-craft-axe-chop-stump": build_axe_chop_stump,
    }
    for sprite_id, builder in targets.items():
        out_path = OUT_DIR / f"{sprite_id}.png"
        builder(ramps).save(out_path)
        print(f"Wrote {out_path}")


if __name__ == "__main__":
    main()
