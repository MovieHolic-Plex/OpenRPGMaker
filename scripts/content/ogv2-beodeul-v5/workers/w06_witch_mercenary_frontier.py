#!/usr/bin/env python3
"""Worker W06 — Pack K-B (`beodeul-ogv2-v5` Carbon Medium 1-Pass):
『변경 용병과 잿빛 마녀』 Zig Twinblades Camp, ash_witch Ash Atelier, Wanted Pillar,
Frontier Command Tent & Unknown-Continent Port Cargo Crane.

Strictly locked to `harness/object-gen-v2/palettes/fable-city.json`:
- `pv=0`, `av=0`, `#000000=0px`
- Material-native dark contours (`stone[0]`, `wood[0]`, `darkwood[0]`, `steel[0]`,
  `ibushi[0]`, `kuro[0]`, `cha[0]`) — zero uniform black sticker outlines
- ZERO text/letters on posters, scrolls, maps, or crates
- Stationary base pixels deterministic across frames via `base.clone()`
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

WORKER_DIR = Path(__file__).resolve().parent
if str(WORKER_DIR) not in sys.path:
    sys.path.insert(0, str(WORKER_DIR))

from ogv2_craft_v5 import (  # noqa: E402
    Canvas,
    draw_flame,
    draw_ground_shadow,
    draw_sparkle,
    fill_ashlar,
    fill_stone_top,
    fill_wood_planks,
    hash2d,
    rc,
    save_png_kit,
    scatter_moss,
)


# ==============================================================================
# 1. bd-v5-mercenary-twinblades-camp (3x2 tiles = 48x32px, 8 frames, land)
# ==============================================================================
def _draw_twinblade_sword(
    cv: Canvas,
    top_x: int,
    top_y: int,
    bot_x: int,
    bot_y: int,
    *,
    shade_shift: int = 0,
) -> None:
    """Sculpt one practical veteran mercenary straight twin-edged sword with iron ring pommel."""
    # Ring pommel (crisp 3x3 hollow iron ring loop at top, signature utilitarian Zig motif)
    cv.hline(top_x - 1, top_x + 1, top_y - 1, rc("steel", 5 + shade_shift))
    cv.px(top_x, top_y - 1, rc("steel", 6 + min(0, shade_shift)))
    cv.px(top_x - 1, top_y, rc("steel", 4 + shade_shift))
    cv.px(top_x, top_y, rc("ink", 0))  # crisp ring aperture dark recess
    cv.px(top_x + 1, top_y, rc("steel", 3 + shade_shift))
    cv.px(top_x + 2, top_y, rc("steel", 0))
    cv.hline(top_x - 1, top_x + 1, top_y + 1, rc("steel", 3 + shade_shift))
    cv.px(top_x, top_y + 2, rc("steel", 4 + shade_shift))
    cv.px(top_x + 1, top_y + 2, rc("steel", 2 + shade_shift))

    # Cord-wrapped dark leather grip (3px tall)
    for dy in range(3, 6):
        gx = top_x + (1 if dy >= 5 and bot_x > top_x else 0)
        gy = top_y + dy
        cv.px(gx - 1, gy, rc("darkwood", 0))
        cv.px(gx, gy, rc("cha", 4 if dy % 2 == 1 else 2))
        cv.px(gx + 1, gy, rc("darkwood", 2 if dy % 2 == 1 else 1))
        cv.px(gx + 2, gy, rc("darkwood", 0))

    # Practical straight steel crossguard (no flashy gems — pure mercenary utility)
    cy_g = top_y + 6
    cx_g = top_x + (1 if bot_x > top_x else 0)
    cv.px(cx_g - 3, cy_g, rc("steel", 0))
    cv.px(cx_g - 2, cy_g, rc("steel", 5))
    cv.px(cx_g - 1, cy_g, rc("steel", 6))
    cv.px(cx_g, cy_g, rc("steel", 4))
    cv.px(cx_g + 1, cy_g, rc("steel", 3))
    cv.px(cx_g + 2, cy_g, rc("steel", 2))
    cv.px(cx_g + 3, cy_g, rc("steel", 0))
    cv.hline(cx_g - 2, cx_g + 2, cy_g + 1, rc("steel", 1))

    # Straight double-edged steel blade leaning slightly down-right toward bot_x, bot_y
    blade_y0 = cy_g + 2
    blade_h = max(1, bot_y - blade_y0)
    for step in range(blade_h + 1):
        t = step / max(1, blade_h)
        bx = int(round(cx_g + (bot_x - cx_g) * t))
        by = blade_y0 + step
        if step >= blade_h - 2:
            # Dark leather scabbard chape / iron tip resting on ground
            cv.px(bx - 1, by, rc("steel", 0))
            cv.px(bx, by, rc("steel", 4 if step == blade_h - 1 else 2))
            cv.px(bx + 1, by, rc("darkwood", 1))
            cv.px(bx + 2, by, rc("steel", 0))
        else:
            # Left sunlit keen edge, central fuller, right shaded bevel, crisp steel[0] contour
            cv.px(bx - 1, by, rc("steel", 0))
            edge_idx = 6 if (step < blade_h // 2 and shade_shift >= 0) else 5
            cv.px(bx, by, rc("steel", edge_idx + min(0, shade_shift)))
            fuller_idx = 3 if (step % 3 != 0) else 4
            cv.px(bx + 1, by, rc("steel", fuller_idx + shade_shift))
            cv.px(bx + 2, by, rc("steel", 0))


def build_mercenary_twinblades_camp() -> None:
    """Zig Crane's Veteran Mercenary Bivouac & Rotary Grindstone (48x32, 8 frames)."""
    w, h, n_frames = 48, 32, 8
    base = Canvas(w, h)

    # 1. Grounded contact shadows (left boulder/gear + right grindstone trestle)
    draw_ground_shadow(base, 12.5, 28.2, 10.5, 2.8, outer=rc("pavement", 1), inner=rc("ink", 0))
    draw_ground_shadow(base, 34.5, 28.2, 10.2, 2.6, outer=rc("pavement", 1), inner=rc("ink", 0))

    # 2. Left Resting Boulder (x=3..20, y=13..28) — sculpted 3/4 mossy granite block
    boulder_top_pts = [(5, 14), (15, 13), (19, 15), (18, 19), (6, 20), (3, 17)]
    boulder_front_pts = [(3, 17), (6, 20), (18, 19), (20, 23), (18, 27), (6, 28), (3, 25)]
    base.poly(boulder_front_pts, rc("stone", 2))
    base.poly(boulder_top_pts, rc("stone", 5))

    # Chiseled rock facets, cracks & directional lighting on boulder
    for y in range(13, 29):
        for x in range(3, 21):
            if base.get(x, y)[3] == 0:
                continue
            hval = hash2d(x, y, 601)
            if y <= 18:
                # Sunlit warm-olive flagstone boulder table (contrasts cleanly with ash-grey cloak)
                idx = 4 + (1 if (x < 12 and (hval % 4 == 0)) else 0)
                if y == 18 and 5 <= x <= 16:
                    idx = 5  # crisp 3/4 front lip highlight
                elif hval % 7 == 0:
                    idx = 3
                base.px(x, y, rc("flagstone", idx))
            else:
                # Front/right vertical rock faces
                idx = 3 if x < 12 else 2
                if x >= 16 or y >= 26:
                    idx = 1
                elif (hval % 6) == 0:
                    idx += 1
                base.px(x, y, rc("flagstone", idx))

    # Boulder material-native dark contour (stone[0])
    for y in range(12, 29):
        for x in range(2, 21):
            if base.get(x, y)[3] != 0:
                is_edge = any(
                    base.get(x + dx, y + dy)[3] == 0
                    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
                )
                if is_edge:
                    base.px(x, y, rc("stone", 1 if (x + y < 24) else 0))

    # Creeping forest moss patches on lower-left & top crevice of boulder
    scatter_moss(base, 3, 15, 8, 27, density=3, seed=607, ramp="moss")
    base.px(4, 24, rc("moss", 3))
    base.px(5, 25, rc("moss", 4))
    base.px(5, 26, rc("moss", 2))
    base.px(15, 26, rc("moss", 2))
    base.px(16, 27, rc("moss", 1))

    # 3. Draped Weathered Ash-Grey Mercenary Cloak (ibushi[2..5] / pavement[1..4])
    cloak_pts = [(4, 14), (13, 13), (15, 16), (13, 24), (8, 25), (4, 22)]
    base.poly(cloak_pts, rc("ibushi", 3))
    for y in range(13, 26):
        for x in range(4, 16):
            if base.get(x, y) != rc("ibushi", 3):
                continue
            fold = (x * 2 + y) % 5
            if y <= 16:
                # Top-left sunlit shoulder fold over boulder
                c = rc("ibushi", 5 if fold in (0, 1) else 4)
            elif fold == 0:
                c = rc("pavement", 1)  # deep fold crease
            elif fold in (1, 2):
                c = rc("ibushi", 4 if x < 10 else 3)
            else:
                c = rc("pavement", 3 if x < 11 else 2)
            base.px(x, y, c)
    # Cloak outer fold contour & weathered hem + bronze cloak pin
    base.line(4, 14, 12, 13, rc("ibushi", 1))
    base.line(13, 14, 14, 17, rc("ibushi", 0))
    base.line(14, 17, 13, 24, rc("ibushi", 0))
    base.line(4, 15, 4, 22, rc("ibushi", 0))
    base.line(4, 22, 8, 25, rc("ibushi", 0))
    base.line(8, 25, 13, 24, rc("ibushi", 0))
    base.line(5, 21, 12, 23, rc("ibushi", 2))  # dusty hem trim
    base.px(11, 15, rc("yellow", 4))  # practical brass cloak clasp
    base.px(12, 15, rc("yellow", 2))

    # 4. Heavy Leather Ration Pack & Coin-Contract Pouch (x=5..14, y=21..29)
    base.rect(5, 22, 11, 28, rc("cha", 3))
    base.frame(5, 22, 11, 28, rc("cha", 0))
    base.hline(6, 10, 22, rc("cha", 5))  # top flap catchlight
    base.hline(6, 10, 23, rc("cha", 4))
    base.hline(6, 10, 25, rc("cha", 1))  # flap shadow underline
    # Leather strap & brass buckle
    base.vline(8, 22, 27, rc("wood", 2))
    base.px(8, 25, rc("yellow", 4))
    # Plump Mercenary Coin-Contract Pouch beside ration pack (x=10..14, y=24..29)
    base.disc(12.0, 26.8, 2.2, rc("cha", 4))
    base.px(11, 24, rc("straw", 4))  # tied drawstring neck
    base.px(12, 24, rc("straw", 3))
    base.px(11, 26, rc("cha", 6))  # sunlit leather belly
    base.px(13, 27, rc("cha", 2))
    base.px(12, 29, rc("cha", 0))
    base.px(10, 27, rc("cha", 0))
    base.px(14, 27, rc("cha", 0))
    # Tiny spilled gold contract coins glinting beside pouch
    base.px(13, 28, rc("yellow", 5))
    base.px(14, 28, rc("yellow", 3))

    # 5. Zig's Twin Practical Mercenary Swords leaned side-by-side (x=14..23, y=5..29)
    _draw_twinblade_sword(base, top_x=15, top_y=5, bot_x=17, bot_y=28, shade_shift=0)
    _draw_twinblade_sword(base, top_x=19, top_y=6, bot_x=21, bot_y=29, shade_shift=-1)

    # 6. Right Timber-Framed Treadle Rotary Whetstone Station (x=24..45, y=8..29)
    # Rear trestle legs & horizontal frame beam (drawn behind wheel)
    base.vline(27, 17, 27, rc("darkwood", 1))
    base.vline(28, 17, 27, rc("wood", 2))
    base.vline(40, 17, 27, rc("darkwood", 1))
    base.vline(41, 17, 27, rc("wood", 2))
    base.rect(25, 17, 43, 19, rc("wood", 3))
    base.hline(25, 43, 17, rc("wood", 5))
    base.hline(25, 43, 19, rc("darkwood", 0))

    # Rear-right wooden water dripper horn/cup on upright post (x=41..44, y=10..17)
    base.vline(42, 11, 17, rc("wood", 1))
    base.vline(43, 11, 17, rc("wood", 4))
    base.rect(40, 10, 44, 13, rc("cedar", 4))
    base.frame(40, 10, 44, 13, rc("wood", 0))
    base.hline(41, 43, 11, rc("cedar", 6))
    base.px(39, 13, rc("steel", 4))  # dripper spigot aimed at wheel rim

    # Rotary Whetstone Disc static body (cx=34, cy=14, r=5.6)
    # 3/4 bevel thickness on left/top rim + circular flat grindstone face
    for y in range(8, 22):
        for x in range(27, 41):
            # Left 3/4 rim thickness shifted by (-1.3, -0.4)
            d_rim = ((x - 32.8) / 5.5) ** 2 + ((y - 13.8) / 5.7) ** 2
            d_face = ((x - 34.2) / 5.3) ** 2 + ((y - 14.0) / 5.6) ** 2
            if d_face <= 1.0:
                if d_face >= 0.78:
                    base.px(x, y, rc("stone", 0 if (x + y > 49) else 2))
                else:
                    light = -(x - 34.2) * 0.45 - (y - 14.0) * 0.65
                    idx = 5 if light > 1.4 else (4 if light > -1.2 else 3)
                    base.px(x, y, rc("stone", idx))
            elif d_rim <= 1.0:
                if d_rim >= 0.78:
                    base.px(x, y, rc("stone", 1 if y < 14 else 0))
                else:
                    # Bright 3/4 cylindrical grinding edge!
                    base.px(x, y, rc("stone", 6 if y <= 14 else 5))

    # Wooden water trough hugging lower half of grindstone (x=27..41, y=18..23)
    fill_wood_planks(base, 27, 18, 41, 23, ramp="wood", base=4, plank_size=3, seed=611)
    base.hline(28, 40, 18, rc("cedar", 5))  # sunlit trough lip
    base.hline(29, 39, 19, rc("glass", 4))  # cooling water line inside trough
    base.px(31, 19, rc("glass", 6))
    base.px(37, 19, rc("glass", 5))
    # Iron corner straps on trough
    for bx in (28, 40):
        base.vline(bx, 18, 22, rc("steel", 2))
        base.px(bx, 19, rc("steel", 5))

    # Front splayed oak A-frame legs (x=25..28 and x=40..43, y=18..29)
    for lx0, lx1 in ((25, 27), (41, 43)):
        base.rect(lx0, 18, lx1, 28, rc("wood", 3))
        base.vline(lx0, 18, 28, rc("wood", 0))
        base.vline(lx0 + 1, 18, 28, rc("wood", 5 if lx0 < 30 else 4))
        base.vline(lx1, 18, 28, rc("darkwood", 0))
        base.hline(lx0, lx1, 28, rc("darkwood", 0))
    # Bottom stretcher bar
    base.hline(27, 41, 26, rc("darkwood", 2))
    base.hline(27, 41, 27, rc("darkwood", 0))

    # Iron axle hub center (34, 14) + steel honing billet resting at top-left rim (28..30, 10..12)
    base.disc(34.0, 14.0, 1.5, rc("steel", 2))
    base.px(34, 14, rc("steel", 5))
    # Honing test bar / sharpener guide clamped on left tool-rest
    base.line(26, 15, 29, 12, rc("wood", 4))
    base.line(26, 16, 29, 13, rc("darkwood", 0))
    base.line(28, 11, 30, 11, rc("steel", 5))
    base.px(30, 12, rc("steel", 6))

    # 7. Generate 8 animated frames: spinning grindstone grain, crank/treadle motion & flying sparks!
    spark_arcs = [
        [(29, 10, "core"), (27, 8, "mid"), (25, 7, "outer"), (28, 11, "bright")],
        [(29, 9, "core"), (26, 7, "bright"), (24, 7, "outer"), (27, 10, "mid")],
        [(30, 10, "core"), (28, 8, "bright"), (26, 6, "mid"), (23, 8, "ember"), (27, 9, "mid")],
        [(29, 10, "bright"), (27, 9, "core"), (25, 8, "mid"), (24, 10, "ember")],
        [(30, 9, "core"), (28, 7, "bright"), (25, 6, "outer"), (27, 11, "mid")],
        [(29, 10, "core"), (26, 8, "bright"), (24, 8, "mid"), (22, 9, "ember")],
        [(30, 10, "bright"), (28, 9, "core"), (26, 7, "mid"), (25, 5, "ember")],
        [(29, 9, "core"), (27, 7, "bright"), (25, 8, "outer"), (23, 9, "ember")],
    ]
    spark_colors = {
        "core": rc("white", 6),
        "bright": rc("yellow", 5),
        "mid": rc("orange", 4),
        "outer": rc("orange", 3),
        "ember": rc("red", 3),
    }

    frames: list[Canvas] = []
    for f in range(n_frames):
        cv = base.clone()
        angle = 2.0 * math.pi * (f / n_frames)

        # Rotating radial stone Dressing grooves on wheel face (cx=34.2, cy=14.0)
        for spoke in range(4):
            ang = angle + spoke * (math.pi / 2.0)
            for r_step in (2.3, 3.6):
                gx = int(round(34.2 + math.cos(ang) * r_step))
                gy = int(round(14.0 + math.sin(ang) * r_step))
                if ((gx - 34.2) / 4.6) ** 2 + ((gy - 14.0) / 4.8) ** 2 <= 1.0:
                    cv.px(gx, gy, rc("stone", 2 if spoke % 2 == 0 else 5))

        # Rotating iron crank arm & connecting rod to foot treadle
        crank_x = int(round(34.0 + math.cos(angle) * 2.0))
        crank_y = int(round(14.0 + math.sin(angle) * 2.0))
        cv.line(34, 14, crank_x, crank_y, rc("steel", 4))
        cv.px(34, 14, rc("steel", 6))
        cv.px(crank_x, crank_y, rc("steel", 2))

        # Foot treadle board rocking by 0..1px at bottom (x=30..38, y=27..29)
        pedal_dy = 0 if f in (0, 1, 2, 7) else 1
        pedal_y = 27 + pedal_dy
        cv.line(crank_x, crank_y + 1, 34, pedal_y, rc("steel", 1))  # iron pitman rod
        cv.hline(30, 38, pedal_y, rc("cedar", 4))
        cv.hline(30, 38, pedal_y + 1, rc("wood", 0))

        # Water droplet ripple on wheel bottom & water drip from horn cup
        if f % 2 == 0:
            cv.px(39, 14 + (f // 2) % 3, rc("glass", 6))
            cv.px(33, 19, rc("glass", 6))
        else:
            cv.px(35, 19, rc("glass", 6))

        # Crisp sharpening sparks flying off contact point (30, 11)
        cv.px(30, 11, rc("yellow", 5) if f % 2 == 0 else rc("white", 6))
        for sx, sy, skind in spark_arcs[f]:
            cv.px(sx, sy, spark_colors[skind])

        # Subtle travelling edge glint along Zig's primary twinblade
        glint_y = 14 + (f % 8)
        cv.px(16, glint_y, rc("white", 6))

        frames.append(cv)

    save_png_kit("bd-v5-mercenary-twinblades-camp", frames, rep_frame=2)


# ==============================================================================
# 2. bd-v5-witch-ash-atelier (3x2 tiles = 48x32px, 12 frames, land)
# ==============================================================================
def build_witch_ash_atelier() -> None:
    """ash_witch the Ash Witch's Study Desk & Coat Stand (48x32, 12 frames)."""
    w, h, n_frames = 48, 32, 12
    base = Canvas(w, h)

    # 1. Grounded contact shadows (left coat-tree + right carved oak desk)
    draw_ground_shadow(base, 9.0, 28.4, 6.2, 2.3, outer=rc("pavement", 1), inner=rc("ink", 0))
    draw_ground_shadow(base, 31.0, 28.4, 14.8, 2.7, outer=rc("pavement", 1), inner=rc("ink", 0))

    # 2. Left Turned Darkwood Coat-Tree, Ash Cloak, Pointed Witch Hat & Gem Staff (x=3..15, y=2..29)
    # Tripod wooden feet at bottom (y=25..29)
    base.line(8, 24, 4, 28, rc("darkwood", 3))
    base.line(8, 25, 4, 29, rc("darkwood", 0))
    base.line(8, 24, 12, 28, rc("darkwood", 2))
    base.line(8, 25, 12, 29, rc("darkwood", 0))
    base.vline(8, 5, 29, rc("darkwood", 4))
    base.vline(9, 5, 29, rc("darkwood", 1))
    base.px(8, 29, rc("darkwood", 0))
    # Brass coat hooks on upper post
    base.px(5, 10, rc("yellow", 4))
    base.px(6, 10, rc("yellow", 3))
    base.px(10, 10, rc("yellow", 3))
    base.px(11, 10, rc("yellow", 2))

    # Hung Ash-Grey Hooded Witch Cloak (x=4..11, y=10..25) — ibushi[1..5] / kuro[1..4]
    cloak_poly = [(6, 10), (10, 10), (11, 16), (11, 24), (8, 25), (4, 24), (5, 15)]
    base.poly(cloak_poly, rc("ibushi", 3))
    for y in range(10, 26):
        for x in range(4, 12):
            if base.get(x, y)[3] == 0:
                continue
            if (x == 8 or x == 9) and y >= 25:
                continue
            # Draped vertical pleats of ash_witch's ash-grey robe/cloak
            if x <= 5 or y == 24:
                c = rc("kuro", 1 if x == 4 else 2)
            elif x == 11:
                c = rc("kuro", 0)
            elif y <= 13:
                # Hood/collar drape around neck of stand
                c = rc("ibushi", 5 if x <= 8 else 3)
            else:
                pleat = (x + (y // 4)) % 3
                if pleat == 0:
                    c = rc("ibushi", 5 if x <= 7 else 4)
                elif pleat == 1:
                    c = rc("ibushi", 3)
                else:
                    c = rc("kuro", 2)
            base.px(x, y, c)
    # Cloak contour, silver-ash collar trim & clasp
    base.vline(4, 15, 24, rc("kuro", 0))
    base.hline(5, 10, 25, rc("kuro", 0))
    base.hline(5, 10, 24, rc("ibushi", 4))  # pale silver-ash hem
    base.px(8, 12, rc("coolwhite", 4))  # silver brooch at throat
    base.px(7, 12, rc("ibushi", 5))

    # Wide-Brimmed Pointed Witch Hat atop stand (x=3..13, y=2..10)
    # Bent tip pointing right-up (y=2..6) + conical crown + wide curved 3/4 brim (y=7..9)
    base.px(9, 2, rc("kuro", 2))
    base.px(10, 2, rc("kuro", 1))
    base.hline(7, 9, 3, rc("ibushi", 3))
    base.px(10, 3, rc("kuro", 0))
    base.hline(6, 9, 4, rc("ibushi", 4))
    base.px(6, 4, rc("kuro", 1))
    base.px(10, 4, rc("kuro", 0))
    base.hline(6, 10, 5, rc("ibushi", 3))
    base.px(7, 5, rc("ibushi", 5))
    base.px(5, 5, rc("kuro", 1))
    # Silver-ash hatband & tiny buckle at y=6
    base.hline(5, 10, 6, rc("ibushi", 5))
    base.px(8, 6, rc("coolwhite", 5))
    base.px(5, 6, rc("kuro", 1))
    base.px(11, 6, rc("kuro", 0))
    # Wide undulating witch-hat brim (x=3..13, y=7..9)
    base.hline(4, 12, 7, rc("ibushi", 4))
    base.hline(5, 9, 7, rc("ibushi", 5))  # sunlit top-left brim plane
    base.hline(3, 13, 8, rc("kuro", 2))
    base.hline(4, 8, 8, rc("ibushi", 3))
    base.px(3, 8, rc("kuro", 0))
    base.px(13, 8, rc("kuro", 0))
    base.hline(4, 12, 9, rc("kuro", 0))  # crisp dark underside of brim

    # Leaned Gnarled Wooden Witch Staff with Pale-Blue Gem (x=11..15, y=4..29)
    # Gnarled crook head (x=11..15, y=4..9) cradling mana crystal at (13, 6..7)
    base.hline(12, 14, 4, rc("wood", 5))
    base.px(11, 5, rc("wood", 4))
    base.px(15, 5, rc("wood", 2))
    base.px(15, 6, rc("darkwood", 0))
    base.px(11, 6, rc("wood", 3))
    base.px(11, 7, rc("darkwood", 1))
    base.px(12, 8, rc("wood", 4))
    base.px(14, 8, rc("wood", 2))
    # Pale-blue mana gem inside crook
    base.px(13, 5, rc("coolwhite", 5))
    base.px(12, 6, rc("glass", 6))
    base.px(13, 6, rc("glass", 5))
    base.px(14, 6, rc("blue", 4))
    base.px(13, 7, rc("blue", 3))
    # Leaning wooden staff shaft from (13, 8) down to (14, 29)
    for sy in range(8, 30):
        sx = 12 + (sy - 8) // 10
        base.px(sx, sy, rc("cedar", 4) if sy % 4 != 0 else rc("wood", 5))
        base.px(sx + 1, sy, rc("darkwood", 1))
    # Silver staff ferrule tip & mid-ring
    base.px(13, 16, rc("ibushi", 5))
    base.px(14, 28, rc("ibushi", 5))
    base.px(14, 29, rc("kuro", 0))

    # 3. Right Carved Oak Writing / Alchemy Desk (x=17..45, y=12..29)
    # 3/4 Chamfered Oak Tabletop (x=17..45, y=12..19)
    fill_wood_planks(base, 17, 12, 45, 19, ramp="wood", base=4, plank_size=3, seed=621, contour=False)
    base.frame(17, 12, 45, 19, rc("darkwood", 0))
    # Subtle 1px chamfer on rear-top corners for refined 3/4 silhouette
    base.px(17, 12, (0, 0, 0, 0))
    base.px(45, 12, (0, 0, 0, 0))
    base.px(18, 12, rc("darkwood", 0))
    base.px(44, 12, rc("darkwood", 0))
    base.hline(18, 44, 13, rc("cedar", 5))  # sunlit rear-top bevel
    base.hline(18, 44, 18, rc("cedar", 5))  # crisp front desk lip catchlight
    base.vline(18, 13, 18, rc("cedar", 4))

    # Desk Front Apron, Twin Drawers, Turned Legs & Lower Grimoire Shelf (y=20..29)
    base.rect(18, 20, 44, 24, rc("wood", 2))
    base.hline(18, 44, 20, rc("darkwood", 1))  # overhang shadow under tabletop
    base.hline(18, 44, 24, rc("darkwood", 0))
    # Two carved drawer faces + brass pulls
    for dx0, dx1, pull_x in ((20, 29, 24), (32, 41, 36)):
        base.rect(dx0, 21, dx1, 23, rc("wood", 3))
        base.hline(dx0, dx1, 21, rc("wood", 4))
        base.px(pull_x, 22, rc("yellow", 4))
        base.px(pull_x + 1, 22, rc("yellow", 2))

    # Desk legs (front-left x=18..20, front-right x=42..44, inner rear legs + shelf)
    for lx in (18, 42):
        base.vline(lx, 20, 29, rc("darkwood", 0))
        base.vline(lx + 1, 20, 28, rc("wood", 4 if lx < 30 else 3))
        base.vline(lx + 2, 20, 28, rc("darkwood", 1))
        base.hline(lx, lx + 2, 29, rc("darkwood", 0))
    # Lower stretcher shelf with stacked grimoires under kneehole (x=21..41, y=25..28)
    base.hline(21, 41, 27, rc("wood", 3))
    base.hline(21, 41, 28, rc("darkwood", 0))
    # Stacked bound grimoires on lower shelf (x=23..30, y=24..26)
    base.rect(23, 25, 29, 26, rc("maple", 3))
    base.hline(24, 28, 25, rc("cream", 4))  # book page edges
    base.rect(31, 25, 36, 26, rc("navy", 3))
    base.hline(32, 35, 25, rc("cream", 5))

    # 4. Study Props on Desk Surface:
    # (a) Open Spell Scroll / Geometric Magic Diagram (x=19..28, y=13..18) — ZERO letters/text!
    base.rect(20, 14, 27, 17, rc("cream", 5))
    base.vline(19, 13, 17, rc("cream", 3))  # left rolled scroll cylinder
    base.vline(20, 13, 17, rc("cream", 6))
    base.vline(28, 13, 17, rc("cream", 2))  # right rolled scroll cylinder
    base.hline(20, 27, 18, rc("wood", 1))   # scroll shadow on desk
    # Pure geometric magic circle diagram (circle + central cyan node — zero text!)
    base.px(23, 15, rc("teal", 3))
    base.px(24, 15, rc("ink", 2))
    base.px(23, 16, rc("ink", 2))
    base.px(24, 16, rc("teal", 4))
    base.px(22, 15, rc("cream", 3))
    base.px(25, 16, rc("cream", 3))

    # Brass Inkwell & White Feather Quill (x=29..31, y=10..16)
    base.rect(29, 15, 30, 16, rc("yellow", 3))
    base.px(29, 15, rc("yellow", 5))
    base.line(30, 14, 32, 10, rc("coolwhite", 5))  # white feather plume
    base.line(30, 13, 31, 10, rc("white", 6))

    # (b) Wooden Rack of Glass Reagent Vials (x=32..36, y=9..15)
    base.rect(31, 13, 36, 15, rc("darkwood", 2))
    base.hline(31, 36, 13, rc("wood", 4))
    # Cyan mana vial (x=32..33, y=9..14) + crimson reagent vial (x=35..36, y=10..14)
    base.px(32, 9, rc("cedar", 5))  # cork
    base.px(32, 10, rc("glass", 6))
    base.rect(32, 11, 33, 13, rc("teal", 4))
    base.px(32, 11, rc("glass", 6))
    base.px(35, 10, rc("cedar", 5))  # cork
    base.rect(35, 11, 36, 13, rc("pink", 3))
    base.px(35, 11, rc("white", 5))

    # (c) Ornate Dark-Iron & Silver Ash-Censer Brazier (x=38..44, y=11..17)
    base.hline(39, 43, 17, rc("kuro", 0))  # pedestal foot
    base.hline(39, 43, 16, rc("ibushi", 3))
    base.rect(38, 13, 44, 15, rc("kuro", 2))
    base.vline(38, 13, 15, rc("kuro", 0))
    base.vline(44, 13, 15, rc("kuro", 0))
    base.hline(38, 44, 13, rc("ibushi", 5))  # silver rim of censer bowl
    base.px(39, 14, rc("ibushi", 4))
    base.px(41, 14, rc("glass", 5))  # pierced censer vent glowing cyan
    # Bed of glowing silver witch-ash inside bowl (x=39..43, y=12)
    base.hline(39, 43, 12, rc("ibushi", 5))
    base.px(40, 12, rc("coolwhite", 5))
    base.px(41, 12, rc("glass", 6))
    base.px(42, 12, rc("coolwhite", 4))

    # 5. Generate 12 animated frames: swirling silver-ash & pale-cyan witch fire + gem pulse!
    frames: list[Canvas] = []
    for f in range(n_frames):
        cv = base.clone()
        phase = 2.0 * math.pi * (f / n_frames)

        # Glowing ash bed shimmer inside censer
        cv.px(40 + (f % 3), 12, rc("white", 6))
        cv.px(39 + ((f + 1) % 4), 12, rc("glass", 6))
        cv.px(41, 14, rc("glass", 6 if f % 3 == 0 else 4))

        # Pale-cyan & silver-ash witch fire curling up from censer (cx=41, base_y=11, y=2..11)
        stretch = 7 + int(round(1.3 * math.sin(phase)))
        for dy in range(stretch):
            t = dy / max(1.0, stretch - 1.0)
            sway = math.sin(phase - t * 3.1) * (1.8 * (t ** 1.15))
            cx_row = 41.0 + sway
            half_w = 2.3 * ((1.0 - t) ** 0.65)
            y = 11 - dy
            if y < 1:
                continue
            xmin = int(math.floor(cx_row - half_w - 0.6))
            xmax = int(math.ceil(cx_row + half_w + 0.6))
            for x in range(xmin, xmax + 1):
                dist = abs(x - cx_row)
                if dist > half_w + 0.35:
                    continue
                if dist < half_w * 0.38 and t < 0.45:
                    c = rc("white", 6)
                elif dist < half_w * 0.68 and t < 0.68:
                    c = rc("glass", 6) if (dy + f) % 2 == 0 else rc("coolwhite", 5)
                elif t < 0.72:
                    c = rc("teal", 4) if x >= cx_row else rc("coolwhite", 4)
                else:
                    # Upper swirling silver-ash smoke plume
                    c = rc("coolwhite", 3) if dist < 0.7 else rc("ibushi", 4)
                cv.px(x, y, c)

        # Orbiting silver-ash & cyan motes rising above censer (y=1..6)
        for m_i in range(3):
            m_prog = ((f / n_frames) + m_i * 0.33) % 1.0
            my = 10 - int(m_prog * 9.0)
            mx = 41 + int(round(math.sin(phase + m_i * 2.1) * 2.2))
            if 1 <= my <= 9:
                m_col = (
                    rc("glass", 6)
                    if m_i == 0
                    else (rc("coolwhite", 5) if m_prog < 0.55 else rc("ibushi", 5))
                )
                cv.px(mx, my, m_col)

        # Harmonic mana pulse on ash_witch's pale-blue staff gem (13, 6) & cyan vial (32, 11)
        if f in (1, 2, 3, 7, 8, 9):
            cv.px(13, 6, rc("white", 6))
            cv.px(12, 6, rc("glass", 6))
        if f in (2, 8):
            draw_sparkle(cv, 13, 5, 1, core=rc("white", 6))
            cv.px(32, 11, rc("white", 6))

        frames.append(cv)

    save_png_kit("bd-v5-witch-ash-atelier", frames, rep_frame=2)


# ==============================================================================
# 3. bd-v5-witch-hunt-wanted-pillar (1x2 tiles = 16x32px, 8 frames, ZERO text)
# ==============================================================================
def build_witch_hunt_wanted_pillar() -> None:
    """Old-Continent Witch-Hunt Inquisitor Wanted Pillar (16x32, 8 frames, ZERO text)."""
    w, h, n_frames = 16, 32, 8
    base = Canvas(w, h)

    # 1. Grounded contact shadow (fits cleanly inside 16px width)
    draw_ground_shadow(base, 8.0, 29.3, 6.2, 1.8, outer=rc("pavement", 1), inner=rc("ink", 0))

    # 2. Stepped Weathered Stone Plinth (x=2..13, y=25..30)
    fill_ashlar(base, 2, 26, 13, 29, ramp="ibushi", base=3, course_h=3, block_w=5, seed=631, contour=False)
    base.frame(2, 26, 13, 29, rc("ibushi", 0))
    base.hline(3, 10, 26, rc("stone", 5))  # sunlit plinth step lip
    base.hline(3, 12, 25, rc("ibushi", 4))
    base.px(2, 25, rc("ibushi", 1))
    base.px(13, 25, rc("ibushi", 0))
    # Tiny roadside moss specks at base corners
    base.px(3, 28, rc("moss", 2))
    base.px(4, 28, rc("moss", 3))
    base.px(12, 28, rc("moss", 1))

    # 3. Weathered Stone Notice Obelisk Shaft (x=4..12, y=10..25)
    for y in range(10, 26):
        for x in range(4, 13):
            if x == 4 or x == 12:
                base.px(x, y, rc("ibushi", 0))
            elif x >= 10:
                # Shaded right side plane of 3/4 obelisk
                base.px(x, y, rc("ibushi", 2 if (y % 5 != 0) else 1))
            else:
                # Sunlit front-left stone face with weathered stone grain
                hv = hash2d(x, y, 633)
                idx = 4 if x <= 7 else 3
                if y % 6 == 0:
                    idx -= 1  # horizontal ashlar joint
                elif (hv % 7) == 0:
                    idx += 1
                base.px(x, y, rc("stone", idx))

    # Molded stone cap cornice (x=3..13, y=9..10)
    base.hline(3, 13, 9, rc("stone", 5))
    base.px(3, 9, rc("ibushi", 1))
    base.px(13, 9, rc("ibushi", 0))
    base.hline(3, 13, 10, rc("ibushi", 2))
    base.hline(4, 9, 10, rc("stone", 4))

    # Heavy Riveted Iron Bands clamping obelisk (top y=11..12, bottom y=23..24)
    for by in (11, 23):
        base.hline(3, 12, by, rc("steel", 3))
        base.hline(4, 8, by, rc("steel", 4))
        base.px(5, by, rc("steel", 6))  # iron rivet highlight
        base.px(9, by, rc("steel", 5))
        base.px(3, by, rc("steel", 0))
        base.px(12, by, rc("steel", 0))
        base.hline(4, 12, by + 1, rc("kuro", 1))

    # 4. Dangling Iron Shackles / Manacles on Left Side (x=1..3, y=14..22)
    base.px(3, 14, rc("steel", 4))  # iron staple ring bolted into stone
    base.px(2, 14, rc("steel", 2))
    base.px(2, 15, rc("steel", 4))  # chain links
    base.px(2, 16, rc("kuro", 1))
    base.px(2, 17, rc("steel", 4))
    base.px(2, 18, rc("steel", 2))
    # Open curved iron wrist shackle cuff at y=19..22
    base.px(1, 19, rc("steel", 4))
    base.px(2, 19, rc("steel", 5))
    base.px(3, 19, rc("steel", 2))
    base.px(1, 20, rc("steel", 3))
    base.px(3, 20, rc("steel", 1))
    base.px(1, 21, rc("steel", 2))
    base.px(2, 21, rc("steel", 0))
    base.px(3, 21, rc("steel", 2))

    # 5. Parchment Wanted Poster (x=5..10, y=13..21) — ZERO letters/text!
    # Aged cream parchment sheet
    base.rect(5, 13, 10, 21, rc("cream", 4))
    base.hline(5, 9, 13, rc("cream", 6))  # sunlit top edge
    base.vline(5, 13, 20, rc("cream", 5))
    base.vline(10, 14, 21, rc("cream", 2))  # right edge shadow
    base.hline(6, 10, 21, rc("cream", 2))

    # Pinned at upper-right by an Inquisitor's Iron Dagger (x=9..13, y=12..14)
    base.px(9, 13, rc("steel", 5))   # blade tip piercing parchment into stone
    base.px(10, 13, rc("steel", 6))  # blade glint
    base.px(11, 12, rc("steel", 3))  # crossguard
    base.px(11, 13, rc("cha", 4))    # dagger hilt
    base.px(12, 12, rc("cha", 5))
    base.px(13, 12, rc("steel", 5))  # pommel

    # Graphic Icon ONLY (ZERO letters!): Tiny Dark Witch-Hat Silhouette + Crimson Wax Seal
    # Pointed witch hat icon centered at x=6..9, y=15..18
    base.px(7, 15, rc("kuro", 1))     # pointed tip
    base.px(7, 16, rc("kuro", 1))     # cone crown
    base.px(8, 16, rc("kuro", 2))
    base.hline(6, 9, 17, rc("kuro", 1))  # wide hat brim!
    # Red inquisitor wax seal at bottom-right of poster (x=8..9, y=19..20)
    base.px(8, 19, rc("red", 4))
    base.px(9, 19, rc("red", 3))
    base.px(8, 20, rc("maple", 2))  # wax ribbon tail

    # 6. Top Wrought-Iron Cresset Torch Basket (x=4..11, y=6..8)
    base.hline(5, 10, 8, rc("kuro", 1))
    base.hline(4, 11, 7, rc("kuro", 2))
    # Iron basket prongs/bars
    for prongs_x in (4, 6, 8, 11):
        base.px(prongs_x, 6, rc("steel", 3 if prongs_x < 8 else 1))
        base.px(prongs_x, 7, rc("kuro", 0))
    # Glowing coal bed inside cresset
    base.px(6, 7, rc("orange", 4))
    base.px(7, 7, rc("yellow", 4))
    base.px(9, 7, rc("red", 3))

    # 7. Generate 8 animated frames: flickering cresset torch & fluttering poster corner!
    frames: list[Canvas] = []
    for f in range(n_frames):
        cv = base.clone()

        # Top cresset torch flame (cx=8, base_y=6, width=5, height=5..6)
        draw_flame(cv, cx=8, base_y=6, width=5, height=5, frame_idx=f, n_frames=n_frames, style="fire", seed=637)
        # Re-assert front iron cresset prongs in front of lower flame base for 3D depth
        cv.px(5, 6, rc("kuro", 1))
        cv.px(7, 6, rc("orange", 5) if f % 2 == 0 else rc("yellow", 4))
        cv.px(10, 6, rc("kuro", 0))
        # Subtle warm torchlight flicker on stone cap & dagger blade
        if f in (1, 2, 5, 6):
            cv.px(6, 9, rc("cream", 5))
            cv.px(10, 13, rc("white", 6))

        # Fluttering bottom-left corner of parchment wanted poster (x=4..7, y=19..22)
        flutter = [0, 1, 2, 1, 0, 1, 2, 1][f]
        if flutter == 1:
            # Slightly lifted corner curling out to x=4
            cv.px(5, 21, rc("stone", 1))   # dark shadow revealed under lifted corner
            cv.px(4, 20, rc("cream", 6))   # bright curled parchment underside
            cv.px(5, 20, rc("cream", 5))
        elif flutter == 2:
            # Stronger wind gust curling corner up-left
            cv.px(5, 21, rc("stone", 1))
            cv.px(6, 21, rc("stone", 1))
            cv.px(5, 20, rc("stone", 2))
            cv.px(4, 19, rc("cream", 6))
            cv.px(5, 19, rc("cream", 6))
            cv.px(4, 20, rc("cream", 5))

        frames.append(cv)

    save_png_kit("bd-v5-witch-hunt-wanted-pillar", frames, rep_frame=2)


# ==============================================================================
# 4. bd-v5-frontier-command-tent (4x3 tiles = 64x48px, 8 frames, land)
# ==============================================================================
def _draw_roundshield(cv: Canvas, cx: int, cy: int, r: float, rim_ramp: str, body_ramp: str) -> None:
    """Sculpt a 3/4 mercenary wooden roundshield with iron rim and central steel boss."""
    for y in range(cy - 5, cy + 6):
        for x in range(cx - 5, cx + 6):
            d = ((x - cx) / r) ** 2 + ((y - cy) / (r * 1.05)) ** 2
            if d > 1.0:
                continue
            if d >= 0.72:
                # Iron shield rim with top-left catchlight & dark lower-right contour
                idx = 5 if (x - cx + y - cy) < -1 else (3 if (x - cx + y - cy) < 2 else 0)
                cv.px(x, y, rc(rim_ramp, idx))
            else:
                idx = 4 if (x <= cx and y <= cy) else (3 if y <= cy + 1 else 2)
                cv.px(x, y, rc(body_ramp, idx))
    # Central iron umbo boss
    cv.px(cx, cy, rc("steel", 6))
    cv.px(cx + 1, cy, rc("steel", 3))
    cv.px(cx, cy + 1, rc("steel", 2))


def build_frontier_command_tent() -> None:
    """Mercenary Company / Expedition Large Field Pavilion Tent (64x48, 8 frames)."""
    w, h, n_frames = 64, 48, 8
    base = Canvas(w, h)

    # 1. Grounded contact shadow beneath pavilion tent, pegs & weapon rack
    draw_ground_shadow(base, 32.0, 42.2, 26.5, 4.5, outer=rc("pavement", 1), inner=rc("ink", 0))
    draw_ground_shadow(base, 5.0, 41.0, 3.2, 1.5, outer=rc("pavement", 1), inner=rc("ink", 0))
    draw_ground_shadow(base, 58.5, 41.0, 3.2, 1.5, outer=rc("pavement", 1), inner=rc("ink", 0))

    # 2.Tent Side & Front Canvas Walls (x=10..53, y=22..43)
    # Battered canvas side skirts (slight outward flare from eaves y=22 to hem y=43)
    wall_pts = [(11, 22), (52, 22), (54, 42), (48, 44), (15, 44), (9, 42)]
    base.poly(wall_pts, rc("cream", 3))
    for y in range(22, 45):
        for x in range(9, 55):
            if base.get(x, y)[3] == 0:
                continue
            hv = hash2d(x, y, 641)
            # Left angled 3/4 side wall (x <= 15): bright sunlit canvas
            if x <= 15:
                idx = 4 + (1 if (hv % 5 == 0 and y < 38) else 0)
                ramp = "cream"
            # Right angled 3/4 side wall (x >= 48): deeper shaded canvas
            elif x >= 48:
                idx = 2 if x < 51 else 1
                ramp = "straw"
            else:
                # Front canvas wall with subtle vertical drape folds
                fold = (x // 4 + (1 if y > 33 else 0)) % 3
                ramp = "cream" if fold != 2 else "straw"
                idx = 3 if fold == 0 else (4 if (fold == 1 and x < 32) else 2)
            # Tanned-leather mud-skirt reinforcement along bottom hem (y >= 40)
            if y >= 40:
                ramp = "cha"
                idx = 3 if x < 34 else 2
                if y == 40:
                    idx = 4
            # Cast shadow directly beneath eaves valance (y=22..24)
            if y <= 24:
                ramp = "straw"
                idx = 1
            base.px(x, y, rc(ramp, idx))

    # Vertical leather corner & wall seams + outer wall contour
    for sx in (15, 48):
        base.vline(sx, 23, 43, rc("cha", 3 if sx < 32 else 2))
    base.line(11, 22, 9, 42, rc("cha", 1))
    base.line(52, 22, 54, 42, rc("cha", 0))
    base.hline(15, 48, 44, rc("cha", 0))
    base.line(9, 42, 15, 44, rc("cha", 0))
    base.line(48, 44, 54, 42, rc("cha", 0))

    # 3. 3/4 Ridge-Pole Canvas Roof Slope & Tanned-Leather Reinforced Seams (x=8..55, y=6..23)
    roof_pts = [(17, 7), (46, 7), (55, 20), (49, 22), (14, 22), (8, 20)]
    base.poly(roof_pts, rc("cream", 4))
    for y in range(7, 23):
        t = (y - 7) / 15.0
        for x in range(8, 56):
            if base.get(x, y)[3] == 0:
                continue
            hv = hash2d(x, y, 643)
            # Left hip slope (sunlit!), center 3/4 front slope, right hip slope (shaded)
            left_hip_x = int(round(17 - t * 3.0))
            right_hip_x = int(round(46 + t * 3.0))
            if x < left_hip_x:
                c = rc("cream", 5 if (y < 16 or hv % 3 == 0) else 4)
            elif x > right_hip_x:
                c = rc("straw", 2 if x < right_hip_x + 3 else 1)
            else:
                # Broad 3/4 front canvas roof slope with subtle horizontal canvas weave
                idx = 5 if y <= 11 else (4 if y <= 17 else 3)
                if x > 38:
                    idx -= 1
                if (hv & 7) == 0:
                    idx = min(5, idx + 1)
                c = rc("cream" if (y + (hv & 1)) % 3 != 0 else "straw", idx)
            base.px(x, y, c)

    # Tanned-leather reinforced rib seams stitched down the roof slope (cha[2..5])
    rib_anchors = [(17, 7, 14, 21), (26, 7, 24, 21), (37, 7, 39, 21), (46, 7, 49, 21)]
    for x0, y0, x1, y1 in rib_anchors:
        base.line(x0, y0, x1, y1, rc("cha", 3))
        base.line(x0 + 1, y0, x1 + 1, y1, rc("cha", 5 if x0 < 38 else 4))
    # Triangular tanned-leather corner patches at ridge & eaves
    base.rect(24, 8, 26, 10, rc("cha", 4))
    base.rect(37, 8, 39, 10, rc("cha", 3))

    # Heavy Wooden Ridge-Pole Beam & Iron-Capped Finials at Peak (x=14..49, y=5..8)
    base.hline(15, 48, 6, rc("wood", 5))
    base.hline(15, 48, 7, rc("darkwood", 2))
    base.hline(17, 46, 8, rc("cha", 2))  # leather ridge cap seam
    # Left & right projecting ridge-pole upright finials (x=16, x=47, y=4..7) + pennant
    for fx in (16, 47):
        base.vline(fx, 4, 7, rc("wood", 4))
        base.px(fx, 3, rc("steel", 5))  # iron finial spike
        base.px(fx + 1, 4, rc("darkwood", 0))
    # Small crimson mercenary company pennant on left finial (x=12..15, y=4..5)
    base.hline(13, 15, 4, rc("aka", 5))
    base.hline(12, 15, 5, rc("aka", 3))
    # Roof outer silhouette contour (material-colored cha[1]/cha[0])
    base.line(17, 7, 8, 20, rc("cha", 1))
    base.line(46, 7, 55, 20, rc("cha", 0))

    # Scalloped Eaves Valance with Brass Grommets (x=8..55, y=20..23)
    for x in range(9, 55):
        scallop = 1 if ((x // 3) % 2 == 0) else 0
        vy = 21 + scallop
        if 14 <= x <= 49:
            base.px(x, 21, rc("cha", 4 if x < 36 else 3))
            base.px(x, vy + 1, rc("cha", 1))
            if x % 6 == 2:
                base.px(x, 21, rc("yellow", 4))  # brass grommet

    # 4. Taut Guy-Ropes & Hammered Wooden Tent Pegs on Left (x=2..15) & Right (x=48..61)
    # Clean separated upper ridge guy-rope & lower eaves guy-rope on left
    base.line(15, 8, 3, 35, rc("straw", 4))
    base.line(9, 21, 5, 39, rc("straw", 5))
    # Wooden stakes hammered at angle on left
    base.line(2, 34, 4, 37, rc("wood", 4))
    base.px(2, 33, rc("cedar", 5))
    base.px(4, 37, rc("darkwood", 0))
    base.line(4, 38, 6, 41, rc("wood", 4))
    base.px(4, 37, rc("cedar", 5))
    base.px(6, 41, rc("darkwood", 0))

    # Clean separated upper ridge guy-rope & lower eaves guy-rope on right
    base.line(48, 8, 60, 35, rc("straw", 3))
    base.line(54, 21, 58, 39, rc("straw", 4))
    # Wooden stakes on right
    base.line(61, 34, 59, 37, rc("wood", 3))
    base.px(61, 33, rc("cedar", 4))
    base.px(59, 37, rc("darkwood", 0))
    base.line(59, 38, 57, 41, rc("wood", 3))
    base.px(59, 37, rc("cedar", 4))
    base.px(57, 41, rc("darkwood", 0))

    # 5. Front Entrance Interior: Warm Command Tent Map Table & Hanging Lantern (x=24..39, y=22..44)
    # Dark interior recess
    base.rect(25, 22, 38, 43, rc("darkwood", 0))
    base.rect(26, 23, 37, 42, rc("darkwood", 1))
    # Wooden threshold & warm lit ground rug at entrance (y=40..44)
    base.rect(26, 40, 37, 43, rc("cha", 2))
    base.hline(27, 36, 41, rc("orange", 2))
    # Interior Command Map Table (x=27..36, y=32..39)
    base.rect(27, 32, 36, 35, rc("wood", 4))
    base.hline(27, 36, 32, rc("cedar", 5))
    base.hline(27, 36, 36, rc("darkwood", 2))
    base.vline(28, 36, 40, rc("wood", 2))
    base.vline(35, 36, 40, rc("wood", 2))
    # Unrolled tactical parchment map on table (ZERO text — red/blue unit pins only!)
    base.rect(29, 33, 34, 34, rc("cream", 5))
    base.px(30, 33, rc("red", 3))
    base.px(33, 34, rc("blue", 4))
    base.px(31, 34, rc("moss", 3))
    # Center ridge pole visible inside doorway & hanging brass camp lantern (x=31..33, y=23..28)
    base.vline(31, 22, 24, rc("darkwood", 2))
    base.hline(31, 33, 25, rc("steel", 2))  # lantern cap
    base.rect(31, 26, 33, 27, rc("yellow", 4))
    base.px(32, 26, rc("yellow", 5))
    base.hline(31, 33, 28, rc("cha", 2))  # lantern base

    # Static upper part of tied-back canvas tent flaps (x=22..26 and x=37..41, y=22..32)
    for side, x_outer, x_inner in ((-1, 22, 26), (1, 41, 37)):
        xa, xb = min(x_outer, x_inner), max(x_outer, x_inner)
        for y in range(22, 33):
            t = (y - 22) / 10.0
            in_x = int(round(31 - 5 * t)) if side < 0 else int(round(32 + 5 * t))
            lo, hi = (xa, in_x) if side < 0 else (in_x, xb)
            for x in range(lo, hi + 1):
                c = rc("cream", 5 if (side < 0 and x < lo + 2) else 4)
                if x == lo or x == hi:
                    c = rc("cha", 2)
                base.px(x, y, c)
    # Leather tie-back cinch straps at waist height y=32
    base.hline(22, 26, 32, rc("cha", 4))
    base.hline(37, 41, 32, rc("cha", 3))

    # 6. Left Spear & Roundshield Rack beside Entrance (x=8..21, y=18..45)
    # Crossed timber weapon rack frame
    base.hline(9, 20, 34, rc("wood", 4))
    base.hline(9, 20, 35, rc("darkwood", 0))
    base.vline(10, 31, 44, rc("wood", 3))
    base.vline(19, 31, 44, rc("wood", 2))
    # Two tall iron-headed spears rising at x=10 and x=13 (y=17..44)
    for sp_x, tip_y in ((10, 17), (13, 18)):
        base.vline(sp_x, tip_y + 4, 44, rc("cedar", 4))
        base.vline(sp_x + 1, tip_y + 4, 44, rc("darkwood", 1))
        # Leaf-shaped steel spearhead
        base.px(sp_x, tip_y, rc("steel", 6))
        base.px(sp_x, tip_y + 1, rc("steel", 6))
        base.px(sp_x + 1, tip_y + 1, rc("steel", 3))
        base.px(sp_x - 1, tip_y + 2, rc("steel", 5))
        base.px(sp_x, tip_y + 2, rc("steel", 4))
        base.px(sp_x + 1, tip_y + 2, rc("steel", 2))
        base.px(sp_x, tip_y + 3, rc("yellow", 4))  # brass socket collar
    # Two weathered mercenary roundshields leaned against rack (y=35..44)
    _draw_roundshield(base, 13, 40, 4.2, rim_ramp="steel", body_ramp="aka")
    _draw_roundshield(base, 18, 40, 4.2, rim_ramp="steel", body_ramp="ibushi")

    # 7. Right Expedition Supply Chest & Rolled Map Case beside Entrance (x=43..53, y=34..45)
    fill_wood_planks(base, 43, 36, 52, 44, ramp="wood", base=3, plank_size=3, seed=647)
    base.hline(44, 51, 37, rc("cedar", 5))  # chest lid bevel
    for band_x in (45, 50):
        base.vline(band_x, 36, 44, rc("steel", 2))
        base.px(band_x, 39, rc("yellow", 4))
    # Rolled leather map tube leaned on chest
    base.line(44, 34, 50, 36, rc("cha", 5))
    base.line(44, 35, 50, 37, rc("cha", 2))

    # 8. Generate 8 animated frames: gently swaying tent flaps & warm interior lantern glow!
    flap_sways = [0, 0, 1, 1, 1, 0, -1, -1]
    glow_levels = [0, 1, 2, 1, 0, 1, 2, 1]

    frames: list[Canvas] = []
    for f in range(n_frames):
        cv = base.clone()
        sway = flap_sways[f]
        glow = glow_levels[f]

        # Warm pulsing lantern light inside command tent & across map table
        cv.px(32, 26, rc("white", 6) if glow == 2 else rc("yellow", 5))
        cv.px(31, 26, rc("yellow", 5 if glow >= 1 else 4))
        cv.px(33, 26, rc("orange", 4 + (1 if glow == 2 else 0)))
        if glow >= 1:
            # Warm amber rim light on map table & entrance threshold
            cv.hline(29, 34, 32, rc("rooftile", 5 if glow == 2 else 4))
            cv.hline(28, 35, 41, rc("orange", 3 if glow == 2 else 2))

        # Lower tied-back canvas tent flaps (y=33..44) swaying gently in breeze
        for y in range(33, 45):
            prog = (y - 33) / 11.0
            shift = int(round(sway * (0.4 + 0.8 * prog)))
            # Left lower flap (base x=22..26)
            lx0 = 22 + shift
            lx1 = 25 + shift
            for x in range(lx0, lx1 + 1):
                if x == lx0 or y == 44:
                    c = rc("cha", 1)
                elif x == lx1:
                    c = rc("rooftile", 5) if (glow >= 1 and y < 41) else rc("cream", 5)
                else:
                    c = rc("cream", 4 if x < lx0 + 2 else 3)
                cv.px(x, y, c)

            # Right lower flap (base x=38..41)
            rx0 = 38 + shift
            rx1 = 41 + shift
            for x in range(rx0, rx1 + 1):
                if x == rx1 or y == 44:
                    c = rc("cha", 0)
                elif x == rx0:
                    c = rc("rooftile", 4) if (glow >= 1 and y < 41) else rc("cream", 4)
                else:
                    c = rc("straw", 3 if x < rx1 - 1 else 2)
                cv.px(x, y, c)

        # Swaying leather tie-cord tassels at y=33..36
        cv.px(24 + sway, 33, rc("cha", 5))
        cv.px(24 + sway, 34, rc("cha", 3))
        cv.px(39 + sway, 33, rc("cha", 4))
        cv.px(39 + sway, 34, rc("cha", 2))

        frames.append(cv)

    save_png_kit("bd-v5-frontier-command-tent", frames, rep_frame=2)


# ==============================================================================
# 5. bd-v5-continent-dock-crane (3x3 tiles = 48x48px, 8 frames, land)
# ==============================================================================
def _build_cargo_net_sprite() -> Canvas:
    """Pre-sculpt the 15x21 suspended rope cargo net holding a supply crate & oak barrel."""
    cg = Canvas(16, 22)  # local coords x=0..15, y=0..21 (blitted around x=29+dx, y=17+dy)

    # Top iron swivel hook & spreader ring at local (7..8, 0..2)
    cg.px(7, 0, rc("steel", 5))
    cg.px(8, 0, rc("steel", 2))
    cg.px(7, 1, rc("steel", 6))
    cg.px(8, 1, rc("steel", 3))
    cg.hline(6, 9, 2, rc("steel", 4))
    cg.px(6, 2, rc("steel", 5))
    cg.px(9, 2, rc("steel", 1))

    # Converging upper hemp sling ropes from ring (7..8, 3) out to cargo corners (y=3..7)
    cg.line(6, 3, 2, 8, rc("straw", 4))
    cg.line(7, 3, 5, 8, rc("straw", 5))
    cg.line(8, 3, 10, 8, rc("straw", 3))
    cg.line(9, 3, 13, 8, rc("straw", 2))

    # Supply Crate on left-rear of net (local x=1..9, y=6..18) — ZERO letters!
    fill_wood_planks(cg, 1, 6, 9, 18, ramp="cedar", base=4, plank_size=3, seed=651, contour=False)
    cg.frame(1, 6, 9, 18, rc("wood", 0))
    # 3/4 crate top lid (y=6..8) + diagonal timber brace on front face
    cg.rect(2, 7, 8, 8, rc("cedar", 6))
    cg.hline(2, 8, 9, rc("wood", 2))
    cg.line(2, 10, 8, 17, rc("cedar", 5))
    # Non-text blue mana-diamond guild mark on crate
    cg.px(4, 13, rc("blue", 4))
    cg.px(5, 13, rc("glass", 5))

    # Bound Dark-Oak Barrel nestled on right-front of net (local x=7..14, y=8..19)
    for by in range(8, 20):
        bulge = 1 if 11 <= by <= 16 else 0
        bx0 = 8 - bulge
        bx1 = 13 + bulge
        for bx in range(bx0, bx1 + 1):
            if bx == bx0 or bx == bx1 or by in (8, 19):
                cg.px(bx, by, rc("darkwood", 0))
            elif by == 9:
                # 3/4 barrel top head
                cg.px(bx, by, rc("wood", 5 if bx <= 10 else 4))
            elif by in (11, 16):
                # Riveted iron barrel hoops (high contrast steel band!)
                cg.px(bx, by, rc("steel", 6 if bx <= 9 else (4 if bx <= 12 else 2)))
            else:
                # Rich dark-oak staves contrasting cleanly with pale cedar crate
                idx = 4 if bx <= 9 else (3 if bx <= 11 else 1)
                cg.px(bx, by, rc("darkwood", idx + 1) if idx <= 2 else rc("wood", idx - 1))

    # Sparse crisp diamond Rope Cargo Net wrapping over crate + barrel (straw[4..5])
    for k in (-5, 0, 5):
        for y in range(8, 20):
            if (y % 2) == 1:
                continue  # dotted braided rope knots so crate & barrel read clearly underneath!
            x_a = (y - 8) + k + 2
            x_b = 13 - (y - 8) + (k // 2)
            for rx in (x_a, x_b):
                if 2 <= rx <= 13 and cg.get(rx, y)[3] != 0:
                    cg.px(rx, y, rc("straw", 5 if rx <= 8 else 4))
    # Bottom knotted net cradle under load (y=19..20)
    cg.hline(3, 12, 19, rc("straw", 3))
    cg.hline(5, 10, 20, rc("straw", 1))
    cg.px(7, 19, rc("straw", 5))
    return cg


def build_continent_dock_crane() -> None:
    """Unknown-Continent Frontier Port Timber Cargo Crane (48x48, 8 frames)."""
    w, h, n_frames = 48, 48, 8
    base = Canvas(w, h)

    # 1. Grounded contact shadow under heavy stone-and-oak swivel base (x=4..27, y=42..46)
    draw_ground_shadow(base, 15.5, 43.2, 11.2, 3.2, outer=rc("pavement", 1), inner=rc("ink", 0))

    # 2. Heavy Bolted Stone-and-Oak Swivel Base (x=5..25, y=28..45)
    # 3/4 Dressed Harbor Stone Plinth (top slab y=35..38, vertical ashlar front y=39..45)
    fill_stone_top(base, 5, 35, 25, 38, ramp="stone", base=5, slab_w=6, slab_h=3, seed=653)
    fill_ashlar(base, 5, 39, 25, 45, ramp="ibushi", base=3, course_h=3, block_w=6, seed=655, contour=True)
    # Harbor dampness & sea-moss along lowest stone course (y=43..44)
    scatter_moss(base, 6, 42, 24, 44, density=4, seed=657, ramp="midori")
    # Four heavy iron anchor bolts clamping corners of stone plinth
    for bx, by in ((7, 36), (23, 36), (7, 38), (23, 38)):
        base.px(bx, by, rc("steel", 5))
        base.px(bx + 1, by, rc("steel", 1))

    # Oak cross-timber sill & heavy iron swivel turntable collar (x=8..22, y=32..36)
    fill_wood_planks(base, 8, 33, 22, 36, ramp="wood", base=4, plank_size=3, seed=659)
    base.hline(9, 21, 33, rc("cedar", 5))
    # Iron swivel bearing ring
    base.hline(10, 20, 32, rc("steel", 4))
    base.hline(11, 16, 32, rc("steel", 6))
    base.px(10, 32, rc("steel", 0))
    base.px(20, 32, rc("steel", 0))

    # 3. Squared Heavy Oak King-Post Mast (x=12..17, y=6..33) + Knee Struts
    for y in range(6, 33):
        base.px(12, y, rc("darkwood", 0))
        base.px(13, y, rc("cedar", 5 if y % 7 != 0 else 4))  # sunlit left bevel
        base.px(14, y, rc("wood", 4))
        base.px(15, y, rc("wood", 3))
        base.px(16, y, rc("darkwood", 2))
        base.px(17, y, rc("darkwood", 0))
    # Masthead iron cap & finial (x=12..17, y=5..7)
    base.rect(12, 5, 17, 6, rc("steel", 3))
    base.hline(13, 15, 5, rc("steel", 6))
    base.px(14, 4, rc("steel", 5))
    # Iron mast bands
    for band_y in (12, 21, 29):
        base.hline(12, 17, band_y, rc("steel", 4))
        base.px(13, band_y, rc("steel", 6))
        base.px(17, band_y, rc("steel", 0))

    # Diagonal oak knee-brace struts anchoring mast to swivel sill (left x=8..12, right x=17..21)
    for step in range(7):
        base.px(12 - step, 27 + step, rc("cedar", 4))
        base.px(12 - step, 28 + step, rc("darkwood", 0))
        base.px(17 + step, 27 + step, rc("wood", 3))
        base.px(17 + step, 28 + step, rc("darkwood", 0))

    # Rear-Left Stone Counterweight Box on Tail Boom (x=3..11, y=15..23)
    base.line(12, 16, 4, 18, rc("wood", 5))
    base.line(12, 22, 4, 22, rc("darkwood", 1))
    fill_ashlar(base, 3, 17, 11, 23, ramp="stone", base=4, course_h=3, block_w=4, seed=661)
    base.frame(3, 17, 11, 23, rc("wood", 1))  # timber framing straps around counterweight stones
    base.vline(7, 17, 23, rc("steel", 2))

    # 4. Tall Diagonal Braced Timber Jib Boom (x=16..42, y=5..26)
    # Upper tension chord: (16, 13) -> (40, 5)
    # Lower compression boom: (16, 23) -> (41, 8)
    for x in range(16, 41):
        t = (x - 16) / 24.0
        yu = int(round(13 - t * 8.0))
        yl = int(round(23 - t * 15.0))
        # Truss web cross-bracing between upper & lower boom timbers
        if (x - 16) % 5 in (0, 1) and yl - yu >= 3:
            for wy in range(yu + 1, yl):
                base.px(x, wy, rc("wood", 2 if (x % 2 == 0) else 3))
        # Upper timber chord
        base.px(x, yu - 1, rc("darkwood", 0))
        base.px(x, yu, rc("cedar", 5))
        base.px(x, yu + 1, rc("wood", 3))
        # Lower heavy timber boom
        base.px(x, yl - 1, rc("cedar", 5))
        base.px(x, yl, rc("wood", 4))
        base.px(x, yl + 1, rc("darkwood", 1))
        base.px(x, yl + 2, rc("darkwood", 0))

    # Heavy iron stay-chain / tension cable from masthead (16, 6) to jib peak (38, 6)
    base.line(17, 6, 37, 6, rc("steel", 3))
    for cx_s in range(18, 37, 2):
        base.px(cx_s, 6, rc("steel", 5))
    # Bolted steel gusset plates on boom joints
    for gx, gy in ((17, 13), (17, 22), (28, 16)):
        base.rect(gx, gy, gx + 1, gy + 1, rc("steel", 3))
        base.px(gx, gy, rc("steel", 6))

    # 5. Iron Pulley Block at Crane Head (x=37..43, y=4..12)
    base.rect(37, 4, 43, 10, rc("steel", 2))
    base.frame(37, 4, 43, 10, rc("steel", 0))
    base.hline(38, 42, 5, rc("steel", 5))
    # Twin iron pulley sheave wheel inside housing (cx=40, cy=7)
    base.disc(40.0, 7.5, 2.1, rc("steel", 4))
    base.px(39, 7, rc("steel", 6))
    base.px(40, 7, rc("steel", 1))  # axle pin
    # Lower iron clevis shackle at (39..41, 11..12)
    base.rect(39, 11, 41, 12, rc("steel", 3))
    base.px(39, 11, rc("steel", 5))

    # Hoist cable running from winch drum (17, 26) up under boom to pulley (39, 8)
    base.line(17, 26, 38, 9, rc("straw", 4))

    # 6. Wooden Capstan / Spoked Winch Wheel & Coiled Rope Drum on Base (x=6..21, y=24..33)
    # Coiled hemp hawser drum (x=13..19, y=25..29)
    for rx in range(13, 19):
        base.vline(rx, 25, 29, rc("straw", 5 if rx % 2 == 0 else 3))
    base.hline(13, 18, 25, rc("straw", 5))
    base.hline(13, 18, 29, rc("wood", 1))
    # Spoked wooden capstan handwheel on front-left of mast (cx=10, cy=28, r=4.2)
    base.ring_ellipse(10.0, 28.0, 4.3, 4.3, 1.3, rc("wood", 4))
    base.ring_ellipse(10.0, 28.0, 4.6, 4.6, 0.7, rc("darkwood", 0))
    for sp_dx, sp_dy in ((-3, 0), (3, 0), (0, -3), (0, 3), (-2, -2), (2, 2)):
        base.line(10, 28, 10 + sp_dx, 28 + sp_dy, rc("cedar", 4))
    # Projecting wooden capstan handles around wheel rim
    for hx, hy in ((5, 28), (15, 28), (10, 23), (10, 33), (6, 24), (14, 32)):
        base.px(hx, hy, rc("cedar", 6 if hy <= 28 else 4))
    base.disc(10.0, 28.0, 1.2, rc("steel", 4))
    base.px(10, 28, rc("steel", 6))

    # 7. Pre-build Cargo Net Sprite & Generate 8-Frame Gentle Pendulum (-1..0..+1px)!
    cargo_sprite = _build_cargo_net_sprite()

    # Smooth 8-frame harmonic pendulum cycle (`rep_frame=2` is centered at dx=0)
    dx_seq = [-1, -1, 0, 1, 1, 1, 0, -1]
    # Subtle rope tautness / apex micro-lift at extreme right (f=4) & extreme left (f=0)
    dy_seq = [0, 0, 0, 0, -1, 0, 0, 0]

    frames: list[Canvas] = []
    for f in range(n_frames):
        cv = base.clone()
        dx = dx_seq[f]
        dy = dy_seq[f]

        # Shifting grounded dock shadow directly beneath the suspended cargo (cx=37+dx, cy=44)
        draw_ground_shadow(
            cv,
            37.0 + dx * 0.9,
            44.0,
            6.2,
            2.1,
            outer=rc("pavement", 1),
            inner=rc("ink", 0),
        )

        # Pulley sheave micro-gleam alternating as rope rocks over wheel
        if f in (0, 1, 7):
            cv.px(39, 6, rc("white", 5))
        elif f in (3, 4, 5):
            cv.px(41, 6, rc("steel", 6))

        # Double hoist ropes descending from pulley clevis (39..40, 12) to cargo hook (36..37+dx, 18+dy)
        hook_x = 36 + dx
        hook_y = 18 + dy
        cv.line(39, 12, hook_x, hook_y, rc("straw", 5))
        cv.line(40, 12, hook_x + 1, hook_y, rc("straw", 3))
        # Subtle rope strand twist texture shifting along hoist line
        for ry in range(13, hook_y):
            t_r = (ry - 12) / max(1, hook_y - 12)
            rx_mid = int(round(39 + (hook_x - 39) * t_r))
            if (ry + f) % 2 == 0:
                cv.px(rx_mid, ry, rc("straw", 5))
            else:
                cv.px(rx_mid, ry, rc("straw", 3))

        # Blit suspended rope cargo net + crate + barrel at (29 + dx, 18 + dy) -> spans x=30..44, y=18..38!
        cv.blit(cargo_sprite, 29 + dx, 18 + dy)

        # Subtle secondary pendulum inertia: dangling rope tail under net sways 1 frame behind!
        tail_dx = dx_seq[(f - 1) % n_frames]
        cv.px(36 + tail_dx, 38 + dy, rc("straw", 4))
        cv.px(36 + tail_dx, 39 + dy, rc("straw", 2))

        frames.append(cv)

    save_png_kit("bd-v5-continent-dock-crane", frames, rep_frame=2)


def build_all() -> None:
    build_mercenary_twinblades_camp()
    build_witch_ash_atelier()
    build_witch_hunt_wanted_pillar()
    build_frontier_command_tent()
    build_continent_dock_crane()


if __name__ == "__main__":
    build_all()
