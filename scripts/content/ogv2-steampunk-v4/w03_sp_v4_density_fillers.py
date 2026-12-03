#!/usr/bin/env python3
"""Wave 03 + VQA Craftsmanship Upgrade: Steampunk v4 Architectural Modules, Canal Bridge & Yard Clutter (18 pieces).

Reuses the exact Flemish-bond brick, Welsh slate, verdigris mansard, stone quoin, and sash/arched window
engines from Wave 01 (`w01_sp_v4_boiler_compound`) & Wave 02 (`w02_sp_v4_viaduct_town`) so every infill
building, factory wing, perimeter module, compound wall, canal bridge, and barge shares 100% unified art style.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "scripts" / "content" / "ogv2-steampunk-v2"))
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from common import ALLOWED_RGB, Canvas, R, TRANSPARENT, darken_px, hash2d, verify_sprite  # noqa: E402
import w01_sp_v4_boiler_compound as w01  # noqa: E402
import w02_sp_v4_viaduct_town as w02  # noqa: E402

OUT_DIR = ROOT / "tiledata" / "steampunk-city" / "ogv2-v4-viaduct-boiler" / "pieces"


# ---------------------------------------------------------------------------
# 1. sp-v4-rowhouse-narrow-4w (4x7 = 64x112): Pixel-unified with rowhouse-terrace-a/b
# ---------------------------------------------------------------------------
def gen_rowhouse_narrow_4w() -> Image.Image:
    c = Canvas(64, 112, TRANSPARENT)
    w02.draw_brick_chimney(c, 5, 5, 10, 18, smoke=True)
    w02.fill_slate_roof(c, 0, 13, 63, 48, taper_px=0, scallop_h=4)
    w02.draw_gable_dormer(c, 33, 24, warm_lit=True)

    # Brick facade (y=52..105) + shared terrace cornice/belt/plinth moldings
    w02.fill_brick_region(c, 0, 52, 63, 105, y_origin=52, seamless_w=64)
    c.shadow_rect(0, 52, 63, 54, steps=1)
    w02._draw_rowhouse_common_moldings(c, 0, 63)

    # Subtle stone quoins / party-wall pilasters on edges
    for y in range(52, 106):
        c.p(0, y, "stone", 4 if (y % 6 < 3) else 2)
        c.p(63, y, "oxblood_brick", 2)

    # Upper story: twin sash windows with blooming rose boxes
    w02.draw_sash_window(c, 8, 57, 18, 13, flowerbox=True, warm_lit=False)
    w02.draw_sash_window(c, 38, 57, 18, 13, flowerbox=True, warm_lit=True)

    # Ground story: racing-green 4-panel door at dx=1 (x=17..30) + warm parlor window on right
    w02.draw_racing_green_door(c, 17, y0=81, w=14, h=27)
    w02.draw_sash_window(c, 38, 83, 18, 15, flowerbox=True, warm_lit=True)
    return c.im


# ---------------------------------------------------------------------------
# 2. sp-v4-brick-annex-5w (5x7 = 80x112): Pixel-unified verdigris copper & brick workshop
# ---------------------------------------------------------------------------
def gen_brick_annex_5w() -> Image.Image:
    c = Canvas(80, 112, TRANSPARENT)
    w02.draw_brick_chimney(c, 56, 5, 10, 18, smoke=True)
    w02.fill_verdigris_mansard(c, 0, 14, 79, 48)
    w02.draw_gable_dormer(c, 24, 24, warm_lit=True)
    w02.draw_gable_dormer(c, 54, 24, warm_lit=False)

    w02.fill_brick_region(c, 0, 52, 79, 105, y_origin=52, seamless_w=80)
    c.shadow_rect(0, 52, 79, 54, steps=1)
    w02._draw_rowhouse_common_moldings(c, 0, 79)
    w01.draw_stone_quoins(c, 0, 52, 105, side="left")
    w01.draw_stone_quoins(c, 79, 52, 105, side="right")

    # Vertical burnished copper rainwater downpipe at x=73..76
    for y in range(49, 109):
        c.set(73, y, R("burnished_copper", 1))
        c.set(74, y, R("burnished_copper", 9 if y % 12 != 0 else 11))
        c.set(75, y, R("burnished_copper", 6))
        c.set(76, y, R("boiler_soot", 0))

    # Upper floor arched workshop windows
    w01.draw_arched_window(c, 11, 56, 22, 16, mullion_cols=3, mullion_rows=2)
    w01.draw_arched_window(c, 45, 56, 22, 16, mullion_cols=3, mullion_rows=2)

    # Ground floor: central riveted iron workshop door at dx=2 (x=32..47, y=81..109) + side sash windows
    c.fill_rect(30, 78, 20, 3, R("stone", 5))
    c.hline(30, 49, 77, R("stone", 2))
    c.fill_rect(32, 81, 16, 28, R("boiler_soot", 0))
    for dy in range(1, 27):
        for dx in range(1, 15):
            if dx in (7, 8):
                col = R("boiler_soot", 1)
            elif 3 <= dy <= 9 and dx in (3, 4, 5, 10, 11, 12):
                col = R("gaslight_amber", 11 if dy < 7 else 9)
            else:
                rivet = dy in (2, 12, 24) and dx in (2, 13)
                col = R("pewter_zinc", 8) if rivet else R("gunmetal_blue", 5 if dx < 7 else 3)
            c.set(32 + dx, 81 + dy, col)
    c.set(38, 96, R("gilded_brass", 11))
    c.set(41, 96, R("gilded_brass", 11))
    c.fill_rect(30, 108, 20, 3, R("stone", 5))
    c.hline(30, 49, 111, R("stone", 0))

    w02.draw_sash_window(c, 8, 83, 17, 15, flowerbox=False, warm_lit=True)
    w02.draw_sash_window(c, 53, 83, 17, 15, flowerbox=False, warm_lit=False)
    w01.draw_wall_gaslamp(c, 39, 75)
    return c.im


# ---------------------------------------------------------------------------
# 3. sp-v4-ind-gatehouse-10w (10x6 = 160x96): Target 1 NW Red-Brick Industrial Gatehouse
# ---------------------------------------------------------------------------
def gen_ind_gatehouse_10w() -> Image.Image:
    """Matches Target 1 top-left building (10x6) and joins sp-v4-perim-factory-arch at (11, 0) seamlessly!"""
    c = Canvas(160, 96, TRANSPARENT)
    # Main pitched Welsh blue-slate roof matching perim-factory-seg (y=4..46)
    w01.fill_slate_roof(c, 0, 4, 160, 43, seed=601, tileable_w=160, ridge_cap=True, eave_lip=True)
    # Upper blue-glazed clerestory strip across main ridge (x=14..145, y=14..21)
    c.fill_rect(14, 14, 132, 8, R("gunmetal_blue", 2))
    c.stroke_rect(14, 14, 132, 8, R("boiler_soot", 0))
    for sx in range(18, 142, 6):
        c.fill_rect(sx, 16, 4, 4, R("stained_sapphire", 9))
        c.set(sx, 16, R("aether_cyan", 10))

    # Twin tall red-brick chimneys (x=28..37 and x=122..131, y=0..20)
    w01.draw_brick_chimney(c, 28, 0, 10, 20, copper_bands=False)
    w01.draw_brick_chimney(c, 122, 0, 10, 20, copper_bands=False)

    # Main brick facade (y=47..95) matching perim-factory-seg cornice y=47..50 & plinth y=88..95
    w01.fill_stone_cornice(c, 0, 47, 160, tileable_w=160)
    w01.fill_brick_wall(c, 0, 51, 160, 37, seed=613, tileable_w=160)
    w01.fill_stone_plinth(c, 0, 88, 160, 8, seed=619, tileable_w=160)
    w01.draw_stone_quoins(c, 0, 51, 87, side="left")

    # Central projecting gabled gatehouse pavilion (x=48..111, y=12..95)
    for y in range(12, 54):
        dy = y - 12
        hw = min(33, int(round(dy * 0.82)))
        xl, xr = 80 - hw, 79 + hw
        for x in range(xl, xr + 1):
            edge = min(x - xl, xr - x)
            if edge == 0:
                c.set(x, y, R("welsh_blue_slate", 0))
            elif edge <= 2:
                c.set(x, y, R("stone", 5 if edge == 1 else 3))
            else:
                sh = ((x // 6) + (y // 4)) % 3
                c.set(x, y, R("welsh_blue_slate", 7 if x < 80 else (4 + sh)))
        if 79 <= 80:
            c.set(79, y, R("stone", 5))
            c.set(80, y, R("stone", 3))

    # Pavilion brick projection (x=50..109, y=50..95)
    w01.fill_stone_cornice(c, 49, 49, 62)
    w01.fill_brick_wall(c, 50, 53, 60, 35, seed=641)
    w01.draw_stone_quoins(c, 50, 53, 87, side="left")
    w01.draw_stone_quoins(c, 109, 53, 87, side="right")
    w01.fill_stone_plinth(c, 49, 88, 62, 8, seed=647)

    # Sapphire diamond/roundel peak + twin circular bullseye windows on pavilion
    w02.fill_disc(c, 79.5, 36.0, 4.2, R("stone", 5))
    w02.fill_disc(c, 79.5, 36.0, 2.6, R("stained_sapphire", 9))
    for rcx in (67.0, 92.0):
        w02.fill_disc(c, rcx, 61.0, 5.2, R("stone", 5))
        w02.fill_disc(c, rcx, 61.0, 3.6, R("stained_sapphire", 8))
        c.hline(int(rcx - 3), int(rcx + 3), 61, R("portland_ivory", 10))
        c.vline(int(rcx), 58, 64, R("portland_ivory", 10))

    # Central arched double timber & iron gatehouse entrance at dx=4..5 (x=66..93, y=69..94)
    w02.fill_ellipse(c, 79.5, 76.0, 14.5, 9.0, R("stone", 5))
    c.fill_rect(65, 76, 30, 19, R("stone", 4))
    w02.fill_ellipse(c, 79.5, 76.0, 11.5, 7.0, R("walnut_burl", 2))
    c.fill_rect(68, 76, 24, 18, R("teak_varnish", 6))
    c.vline(79, 70, 93, R("boiler_soot", 1))
    c.vline(80, 70, 93, R("boiler_soot", 1))
    for px0 in (71, 82):
        c.fill_rect(px0, 74, 6, 5, R("stained_sapphire", 9))
        c.stroke_rect(px0, 81, 6, 10, R("walnut_burl", 2))
    c.set(77, 85, R("gilded_brass", 11))
    c.set(82, 85, R("gilded_brass", 11))
    c.fill_rect(66, 93, 28, 3, R("stone", 5))
    c.hline(66, 93, 95, R("boiler_soot", 0))

    # Left & right wing blue-glazed arched factory windows (matching Target 1!)
    for wx in (18, 126):
        wcx = wx + 7
        w02.fill_disc(c, wcx, 64, 7.5, R("stone", 5))
        c.fill_rect(wx, 64, 15, 16, R("stone", 4))
        w02.fill_disc(c, wcx, 64, 5.5, R("stained_sapphire", 8))
        c.fill_rect(wx + 2, 64, 11, 14, R("stained_sapphire", 7))
        c.vline(wcx, 59, 77, R("portland_ivory", 9))
        c.hline(wx + 2, wx + 12, 69, R("portland_ivory", 9))
        c.fill_rect(wx - 1, 79, 17, 2, R("stone", 5))

    return c.im


# ---------------------------------------------------------------------------
# 4. sp-v4-perim-pilaster-4w (4x6 = 64x96): Seamless 4-tile North Perimeter Wall
# ---------------------------------------------------------------------------
def gen_perim_pilaster_4w() -> Image.Image:
    """Exact 4-tile companion to sp-v4-perim-factory-seg (6x6) so North Wall needs ZERO overlap!"""
    c = Canvas(64, 96, TRANSPARENT)
    w01.fill_slate_roof(c, 0, 4, 64, 43, seed=601, tileable_w=64, ridge_cap=True, eave_lip=True)
    w01.draw_rect_skylight(c, 19, 18, 26, 10, panes=4)
    w01.fill_stone_cornice(c, 0, 47, 64, tileable_w=64)
    w01.fill_brick_wall(c, 0, 51, 64, 37, seed=613, tileable_w=64)
    w01.fill_stone_plinth(c, 0, 88, 64, 8, seed=619, tileable_w=64)
    for px in (0, 31, 32, 63):
        for y in range(51, 88):
            c.set(px, y, darken_px(c.get(px, y), 1))
    for wx in (9, 41):
        w01.draw_arched_window(c, wx, 58, 14, 20, mullion_cols=2, mullion_rows=3, iron_hood=False)
    return c.im


# ---------------------------------------------------------------------------
# 5 & 6. Continuous East Factory Wing: Top (5x9 = 80x144) + Base Shaft (5x14 = 80x224)
#        Eliminates the totem-pole double roof completely!
# ---------------------------------------------------------------------------
def gen_perim_east_wing_top() -> Image.Image:
    """5x9 (80x144): Clean L-turned north-south Welsh blue-slate wing roof (seamlessly meeting perim-pilaster-4w
    on x=0..1 without grey `/` `|` `\\` wireframe lines!) + brick gable pediment + 2 upper brick stories.
    """
    c = Canvas(80, 144, TRANSPARENT)
    # 1) Left L-turn eave join (x=0..39, y=4..46) seamlessly continuing perim-factory-seg roof into N-S wing ridge (x=39..40)!
    w01.fill_slate_roof(c, 0, 4, 40, 43, seed=601, tileable_w=64, ridge_cap=True, eave_lip=True)
    w01.fill_stone_cornice(c, 0, 47, 4, tileable_w=64)
    w01.fill_brick_wall(c, 0, 51, 4, 37, seed=613, tileable_w=64)
    w01.fill_stone_plinth(c, 0, 88, 4, 8, seed=619, tileable_w=64)

    # 2) North-South pitched Welsh blue-slate wing roof (x=2..77, y=4..58) with illuminated west slope & shaded east slope
    for y in range(4, 59):
        dy = y - 4
        inset = max(0, (8 - dy) // 2) if dy < 8 else 0
        xl = 0 if y <= 46 else 2
        xr = 77 - inset
        course = dy // 5
        cy = dy % 5
        shift = (course % 2) * 4
        # Valley diagonal where E-W perimeter roof meets N-S wing roof: from (39, 8) down-left to (2, 46)
        valley_x = int(round(39.0 - (y - 8) * (37.0 / 38.0))) if 8 <= y <= 46 else 2
        for x in range(max(xl, valley_x), xr + 1):
            if x == xr or y == 4:
                c.set(x, y, R("welsh_blue_slate", 0))
            elif x in (39, 40) and 6 <= y <= 43:
                # Subtle lead/slate central N-S ridge cap
                c.set(x, y, R("welsh_blue_slate", 9 if x == 39 else 4))
            elif x == valley_x and 9 <= y <= 46:
                c.set(x, y, R("welsh_blue_slate", 2))
            else:
                sx = (x - shift) % 8
                sh = hash2d((x - shift) // 8, course, 809)
                side_lift = 1 if x < 39 else -1
                base = max(3, min(9, 5 + (sh % 3) + side_lift))
                if cy == 4 or sx == 7:
                    c.set(x, y, R("welsh_blue_slate", 2))
                elif cy == 0:
                    c.set(x, y, R("welsh_blue_slate", min(10, base + 2)))
                else:
                    c.set(x, y, R("welsh_blue_slate", base))

    # Tall brick chimney on upper wing roof (x=18..27, y=0..21)
    w01.draw_brick_chimney(c, 18, 0, 10, 21, copper_bands=False)

    # Triangular stone-corniced brick south gable pediment (y=42..59, centered at x=39..40)
    for y in range(42, 60):
        dy = y - 42
        hw = int(round(dy * 2.05))
        xl, xr = max(2, 40 - hw), min(77, 39 + hw)
        for x in range(xl, xr + 1):
            dist_edge = min(x - xl, xr - x)
            if dist_edge == 0:
                c.set(x, y, R("boiler_soot", 1))
            elif dist_edge <= 2:
                c.set(x, y, R("stone", 5 if dist_edge == 1 else 3))
            else:
                cy = y % 4
                c.set(x, y, R("brick", 4 if cy < 2 else (3 if cy == 2 else 1)))
    for py in range(50, 57):
        for px in range(37, 44):
            d = math.hypot(px - 40, py - 53)
            if d <= 1.8:
                c.set(px, py, R("gunmetal_blue", 2))
            elif d <= 3.1:
                c.set(px, py, R("stone", 5))

    # 2 upper brick stories (y=60..143, NO bottom plinth!)
    w01.fill_brick_wall(c, 2, 60, 76, 84, seed=821)
    w01.draw_stone_quoins(c, 2, 60, 143, side="left")
    w01.draw_stone_quoins(c, 77, 60, 143, side="right")
    for sy in (59, 101):
        w01.fill_stone_cornice(c, 2, sy, 76)
    for wy in (68, 110):
        w01.draw_arched_window(c, 15, wy, 16, 20, mullion_cols=2, mullion_rows=3)
        w01.draw_arched_window(c, 49, wy, 16, 20, mullion_cols=2, mullion_rows=3)
    return c.im


def gen_perim_east_wing_base() -> Image.Image:
    """5x14 (80x224): Roofless continuous 4-story Victorian brick shaft + bottom stone plinth."""
    c = Canvas(80, 224, TRANSPARENT)
    w01.fill_brick_wall(c, 2, 0, 76, 216, seed=839)
    w01.draw_stone_quoins(c, 2, 0, 215, side="left")
    w01.draw_stone_quoins(c, 77, 0, 215, side="right")
    for sy in (0, 54, 108, 162):
        w01.fill_stone_cornice(c, 2, sy, 76)
    for wy in (12, 66, 120, 174):
        w01.draw_arched_window(c, 15, wy, 16, 22, mullion_cols=2, mullion_rows=3)
        w01.draw_arched_window(c, 49, wy, 16, 22, mullion_cols=2, mullion_rows=3)
    w01.fill_stone_plinth(c, 2, 216, 76, 8, seed=829)
    return c.im


# ---------------------------------------------------------------------------
# 7, 8 & 9. Industrial Compound Walls (NO wood pickets!) & Plain Retaining Wall Variant
# ---------------------------------------------------------------------------
def _build_ind_wall(with_ivy: bool) -> Image.Image:
    """4x3 (64x48): Heavy stone-coped grey ashlar & red-brick pier factory compound wall (Target 1)."""
    c = Canvas(64, 48, TRANSPARENT)
    # Wrought-iron low cresting finials along stone coping (y=15..19, x=14..63) — industrial, zero wood!
    c.hline(14, 63, 17, R("gunmetal_blue", 4))
    for sx in range(16, 64, 4):
        c.p(sx, 15, "pewter_zinc", 7)
        c.vline(sx, 16, 19, R("boiler_soot", 1))

    # Projecting dressed-stone coping ledge at y=20..24 (aligns flush with iron-gear-gate belt!)
    c.fill_rect(14, 20, 50, 1, R("stone", 1))
    c.fill_rect(14, 21, 50, 2, R("stone", 6))
    c.fill_rect(14, 23, 50, 1, R("stone", 3))
    c.fill_rect(14, 24, 50, 1, R("stone", 1))

    # Coursed heavy ashlar stone wall (y=25..47, x=14..63)
    for y in range(25, 48):
        ry = y - 25
        course = ry // 5
        cy = ry % 5
        for x in range(14, 64):
            if y == 47:
                c.p(x, y, "stone", 0)
            elif y == 46:
                c.p(x, y, "pavement", 1)
            elif cy == 4:
                c.p(x, y, "soot_mortar", 3)
            elif (x + (5 if course % 2 else 0)) % 10 == 0:
                c.p(x, y, "soot_mortar", 4)
            elif cy == 0:
                c.p(x, y, "stone", 5 if y > 26 else 3)
            else:
                n = hash2d(x // 10, course, 941 if with_ivy else 907) % 3
                c.p(x, y, "stone", 4 if n == 0 else (3 if n == 1 else 2))

    # Left red-brick & stone-capped pier (x=0..13, y=8..47)
    c.fill_rect(4, 8, 6, 2, R("stone", 6))
    c.fill_rect(2, 10, 10, 2, R("stone", 5))
    c.fill_rect(0, 12, 14, 1, R("stone", 6))
    c.fill_rect(0, 13, 14, 2, R("stone", 4))
    c.fill_rect(0, 15, 14, 1, R("stone", 1))
    w02.fill_brick_region(c, 1, 16, 12, 39, y_origin=16)
    for y in range(16, 40):
        c.p(0, y, "stone", 4 if (y % 4 != 0) else 2)
        c.p(13, y, "oxblood_brick", 2)
    c.fill_rect(0, 21, 14, 2, R("stone", 5))
    c.hline(0, 13, 23, R("stone", 2))
    c.fill_rect(0, 40, 14, 2, R("stone", 5))
    c.fill_rect(0, 42, 14, 4, R("pavement", 4))
    c.hline(0, 13, 46, R("pavement", 1))
    c.hline(0, 13, 47, R("stone", 0))
    c.shadow_rect(14, 25, 15, 45, steps=1)

    if with_ivy:
        w02.draw_ivy_vine(c, 34, 21, 41, max_half_w=5, seed=223)
        w02.draw_ivy_vine(c, 49, 21, 35, max_half_w=4, seed=251)
    return c.im


def gen_compound_wall_plain_4w() -> Image.Image:
    """4x3 (64x48): Picket + stone embankment wall WITHOUT hanging ivy (prevents 4-tile ivy clones!)."""
    c = Canvas(64, 48, TRANSPARENT)
    c.fill_rect(14, 14, 50, 2, R("teak_varnish", 6))
    c.hline(14, 63, 14, R("teak_varnish", 8))
    c.fill_rect(14, 18, 50, 2, R("wood", 4))
    for px in range(16, 64, 4):
        c.p(px, 11, "cedar", 5)
        c.fill_rect(px, 12, 2, 9, R("teak_varnish", 7))
        c.vline(px + 1, 12, 20, R("wood", 3))
    c.fill_rect(14, 21, 50, 1, R("stone", 6))
    c.fill_rect(14, 22, 50, 2, R("stone", 4))
    c.fill_rect(14, 24, 50, 1, R("stone", 1))
    for y in range(25, 48):
        ry = y - 25
        course = ry // 5
        cy = ry % 5
        for x in range(14, 64):
            if y == 47:
                c.p(x, y, "stone", 0)
            elif y == 46:
                c.p(x, y, "pavement", 1)
            elif cy == 4:
                c.p(x, y, "soot_mortar", 3)
            elif (x + (5 if course % 2 else 0)) % 10 == 0:
                c.p(x, y, "soot_mortar", 4)
            elif cy == 0:
                c.p(x, y, "stone", 5 if y > 26 else 3)
            else:
                n = hash2d(x // 10, course, 977) % 3
                c.p(x, y, "stone", 4 if n == 0 else (3 if n == 1 else 2))
    c.fill_rect(4, 8, 6, 2, R("stone", 6))
    c.fill_rect(2, 10, 10, 2, R("stone", 5))
    c.fill_rect(0, 12, 14, 1, R("stone", 6))
    c.fill_rect(0, 13, 14, 2, R("stone", 4))
    c.fill_rect(0, 15, 14, 1, R("stone", 1))
    w02.fill_brick_region(c, 1, 16, 12, 39, y_origin=16)
    for y in range(16, 40):
        c.p(0, y, "stone", 4 if (y % 4 != 0) else 2)
        c.p(13, y, "oxblood_brick", 2)
    c.fill_rect(0, 22, 14, 2, R("stone", 5))
    c.hline(0, 13, 24, R("stone", 2))
    c.fill_rect(0, 40, 14, 2, R("stone", 5))
    c.fill_rect(0, 42, 14, 4, R("pavement", 4))
    c.hline(0, 13, 46, R("pavement", 1))
    c.hline(0, 13, 47, R("stone", 0))
    c.shadow_rect(14, 25, 15, 45, steps=1)
    return c.im


# ---------------------------------------------------------------------------
# 10. sp-v4-canal-iron-bridge-8w (8x4 = 128x64): Unified 3/4 Canal Iron & Granite Bridge
# ---------------------------------------------------------------------------
def gen_canal_iron_bridge_8w() -> Image.Image:
    """Spans a uniform 6-wide canal (rx=1..6) with 1-tile granite abutments (rx=0, rx=7) on dry banks!
    ry=1..2 (y=16..47) is 100% opaque granite carriageway (`lower`, `PASS`); ry=0 & ry=3 are iron parapets (`SOLID`).
    """
    c = Canvas(128, 64, TRANSPARENT)

    # 1) ry=1..2 (y=16..47, x=0..127): 100% OPAQUE crowned granite setts carriageway + wheel curbs
    for y in range(16, 48):
        for x in range(128):
            if y in (16, 47):
                c.p(x, y, "stone", 1)
            elif y in (17, 18):
                c.p(x, y, "stone", 6 if (x % 12 != 0) else 3)
            elif y in (45, 46):
                c.p(x, y, "stone", 5 if y == 45 and (x % 12 != 0) else 3)
            else:
                row = (y - 19) // 4
                cy = (y - 19) % 4
                shift = 4 if (row % 2) else 0
                if cy == 3 or ((x + shift) % 8 == 0):
                    c.p(x, y, "soot_mortar", 3)
                else:
                    crown = 1 if 26 <= y <= 37 else 0
                    hv = hash2d((x + shift) // 8, row, 1201) % 4
                    c.p(x, y, "pavement", min(6, 4 + crown - (1 if hv == 0 else 0)))

    # 2) ry=0 (y=2..15): North wrought-iron balustrade + twin dressed-granite end piers with gas lamps
    for x in range(14, 114):
        nx = (x - 63.5) / 50.0
        arch_lift = int(round(2.0 * (1.0 - nx * nx)))
        yt = 6 - arch_lift
        c.p(x, yt, "boiler_soot", 0)
        c.p(x, yt + 1, "pewter_zinc", 8)
        c.p(x, yt + 2, "gunmetal_blue", 5)
        if x % 3 == 0:
            c.vline(x, yt + 3, 14, R("gunmetal_blue", 4 if x % 6 == 0 else 2))
        c.p(x, 14, "gunmetal_blue", 6)
        c.p(x, 15, "boiler_soot", 0)

    # 3) ry=3 (y=48..62): South wrought-iron balustrade + shallow 3/4 riveted iron arch fascia over water
    for x in range(14, 114):
        nx = (x - 63.5) / 50.0
        # South parapet handrail (y=42..52)
        c.p(x, 48, "pewter_zinc", 8)
        c.p(x, 49, "gunmetal_blue", 5)
        if x % 3 == 0:
            c.vline(x, 44, 51, R("gunmetal_blue", 3))
        c.p(x, 51, "boiler_soot", 0)
        # Shallow 3/4 bridge girder fascia & arch soffit (x=16..111 over the 6-wide canal!)
        if 16 <= x <= 111:
            wnx = (x - 63.5) / 48.0
            soffit_y = int(round(56.0 + 5.0 * (wnx * wnx)))
            for y in range(52, soffit_y + 1):
                if y == soffit_y:
                    c.p(x, y, "boiler_soot", 0)
                elif y == soffit_y - 1:
                    c.p(x, y, "pewter_zinc", 6)
                elif x % 8 == 0:
                    c.p(x, y, "pewter_zinc", 7)
                else:
                    c.p(x, y, "gunmetal_blue", 4 if y < 55 else 2)
    # Central brass gear bridge medallion on south girder (cx=63.5, cy=54)
    w02.fill_disc(c, 63.5, 54.0, 3.6, R("boiler_soot", 1))
    w02.draw_brass_gear(c, 63.5, 54.0, r=3.0, spokes=6)

    # 4) Four heavy dressed-granite abutment piers on rx=0 (x=1..14) & rx=7 (x=113..126)
    for px0 in (1, 113):
        # North pier (y=1..16) & South pier (y=45..62)
        for py0, ph in ((3, 14), (45, 17)):
            c.fill_rect(px0, py0, 14, ph, R("stone", 4))
            c.stroke_rect(px0, py0, 14, ph, R("boiler_soot", 0))
            c.hline(px0 + 1, px0 + 12, py0 + 1, R("stone", 6))
            for yy in range(py0 + 4, py0 + ph - 2, 4):
                c.hline(px0 + 1, px0 + 12, yy, R("soot_mortar", 3))
            # Glowing gaslight lantern atop each pier
            lx = px0 + 6
            ly = py0 - 3
            c.fill_rect(lx - 2, ly, 5, 4, R("boiler_soot", 1))
            c.fill_rect(lx - 1, ly + 1, 3, 2, R("gaslight_amber", 12))
            c.p(lx, ly - 1, "gilded_brass", 11)

    return c.im


# ---------------------------------------------------------------------------
# 11. sp-v4-canal-coal-barge (6x3 = 96x48): Waterborne Narrowboat Steam Barge
# ---------------------------------------------------------------------------
def gen_canal_coal_barge() -> Image.Image:
    """Waterborne Victorian steam coal & barrel narrowboat sitting IN the canal (waterline foam, zero asphalt shadow!)."""
    c = Canvas(96, 48, TRANSPARENT)

    # Subtle turquoise/white waterline wake ripples around hull (y=36..41)
    for x in range(6, 91):
        if (x + 1) % 5 < 3:
            c.p(x, 39, "verdigris_mint", 8 if x % 2 == 0 else 5)
        if x % 7 in (0, 1):
            c.p(x, 40, "coolwhite", 4)

    # Riveted oxblood & gunmetal iron narrowboat hull (x=5..90, y=22..38, tapered bow at right)
    for y in range(22, 39):
        dy = y - 22
        bow_taper = max(0, (dy - 4)) + (16 - dy) // 3
        stern_taper = dy // 3
        xl = 6 + stern_taper
        xr = 90 - bow_taper
        for x in range(xl, xr + 1):
            if x in (xl, xr) or y in (22, 38):
                c.p(x, y, "boiler_soot", 0)
            elif y in (23, 24):
                c.p(x, y, "teak_varnish", 7 if y == 23 else 5)
            elif y == 31:
                c.p(x, y, "portland_ivory", 10 if x % 4 != 0 else 7)
            elif y < 31:
                c.p(x, y, "gunmetal_blue", 5 if x % 8 != 0 else 7)
            else:
                c.p(x, y, "oxblood_brick", 6 if y < 35 else 3)

    # Open cargo hold (x=36..77, y=15..24) heaped with anthracite coal + 2 oak barrels
    c.fill_rect(35, 19, 43, 5, R("boiler_soot", 1))
    w01._draw_coal_heap(c, 50, 13, 23, 13, seed=1301)
    w01._draw_coal_heap(c, 65, 14, 23, 10, seed=1307)

    # Aft timber deckhouse cabin (x=13..33, y=12..23) + brass boiler smokestack + steam puff
    c.fill_rect(13, 12, 20, 12, R("teak_varnish", 6))
    c.stroke_rect(13, 12, 20, 12, R("boiler_soot", 0))
    c.fill_rect(12, 10, 22, 3, R("welsh_blue_slate", 5))
    c.stroke_rect(12, 10, 22, 3, R("boiler_soot", 0))
    for wx in (16, 24):
        c.fill_rect(wx, 15, 5, 4, R("gaslight_amber", 11))
        c.stroke_rect(wx - 1, 14, 7, 6, R("boiler_soot", 1))

    # Smokestack at x=34..38, y=4..21 + trailing white steam
    c.fill_rect(34, 5, 5, 17, R("gunmetal_blue", 4))
    c.stroke_rect(34, 5, 5, 17, R("boiler_soot", 0))
    c.fill_rect(34, 7, 5, 3, R("burnished_copper", 8))
    w01.draw_steam_plume(c, [(33, 3, 2), (28, 2, 3), (22, 2, 2)])
    return c.im


# ---------------------------------------------------------------------------
# 12–18. Refined Yard Clutter, Canteen Tables & Top-Closed 3-Way Valve
# ---------------------------------------------------------------------------
def _draw_crate(c: Canvas, x0: int, y0: int, w: int, h: int, ramp: str = "wood") -> None:
    top_h = max(3, h // 4)
    c.fill_rect(x0, y0, w, h, R("kuro", 0))
    for dy in range(1, top_h):
        for dx in range(1, w - 1):
            c.set(x0 + dx, y0 + dy, R(ramp, 5 if dx % 4 != 0 else 4))
    c.hline(x0 + 1, x0 + w - 2, y0 + top_h, R("kuro", 0))
    for dy in range(top_h + 1, h - 1):
        for dx in range(1, w - 1):
            frame = dx in (1, 2, w - 3, w - 2) or dy in (top_h + 1, h - 2)
            diag = abs((dx - 1) - int((dy - top_h - 1) * (w - 3) / max(1, h - top_h - 3))) <= 1
            if frame or diag:
                c.set(x0 + dx, y0 + dy, R(ramp, 4))
            else:
                c.set(x0 + dx, y0 + dy, R(ramp, 2 if dy % 3 == 0 else 3))


def _draw_barrel(c: Canvas, x0: int, y0: int, w: int, h: int) -> None:
    for dy in range(h):
        for dx in range(w):
            if (dy in (0, h - 1)) and (dx in (0, w - 1)):
                continue
            if dx in (0, w - 1) or dy in (0, h - 1):
                c.set(x0 + dx, y0 + dy, R("kuro", 0))
            elif dy <= 3:
                c.set(x0 + dx, y0 + dy, R("cedar", 4 if dx < w - 3 else 3))
            elif dy == 4 or dy in (h // 2, h - 4):
                c.set(x0 + dx, y0 + dy, R("pewter_zinc", 6 if dx < w // 2 else 3))
            else:
                c.set(x0 + dx, y0 + dy, R("wood", 4 if 2 <= dx <= w // 2 else (2 if dx >= w - 3 else 3)))


def gen_crate_barrel_yard() -> Image.Image:
    c = Canvas(48, 32)
    c.fill_rect(2, 26, 44, 5, R("asphalt", 0))
    _draw_crate(c, 3, 4, 18, 24, "wood")
    _draw_crate(c, 20, 10, 15, 19, "cedar")
    _draw_crate(c, 8, 14, 13, 15, "teak_varnish")
    _draw_barrel(c, 33, 12, 12, 17)
    _draw_barrel(c, 25, 15, 11, 15)
    return c.im


def gen_handcart_tools() -> Image.Image:
    c = Canvas(32, 32)
    c.fill_rect(3, 25, 26, 4, R("asphalt", 0))
    c.fill_rect(3, 14, 21, 9, R("kuro", 0))
    c.fill_rect(4, 15, 19, 7, R("wood", 3))
    c.hline(4, 22, 15, R("wood", 5))
    c.hline(23, 30, 16, R("kuro", 0))
    c.hline(23, 30, 17, R("wood", 4))
    c.hline(23, 29, 20, R("wood", 2))
    _draw_crate(c, 5, 6, 11, 11, "cedar")
    for yy in range(8, 16):
        for xx in range(15, 23):
            d = math.hypot(xx - 18.5, yy - 11.5)
            if 1.5 <= d <= 3.6:
                c.set(xx, yy, R("burnished_copper", 8 if xx < 19 else 4))
    cx, cy, r = 13, 23, 5
    for yy in range(cy - r, cy + r + 1):
        for xx in range(cx - r, cx + r + 1):
            d = math.hypot(xx - cx, yy - cy)
            if d <= r + 0.4:
                if d >= r - 1.0:
                    c.set(xx, yy, R("kuro", 0))
                elif d >= r - 2.0 or xx == cx or yy == cy:
                    c.set(xx, yy, R("pewter_zinc", 6))
                elif d <= 1.3:
                    c.set(xx, yy, R("burnished_copper", 7))
    return c.im


def gen_picnic_table_pair() -> Image.Image:
    """4x2 (64x32): Detailed 3/4 timber picnic tables with plank joints, A-frame trestles & tin mugs."""
    c = Canvas(64, 32)
    for idx_t, ox in enumerate((2, 34)):
        c.fill_rect(ox + 1, 26, 26, 4, R("asphalt", 0))
        # Back bench seat (y=7..11)
        c.fill_rect(ox + 3, 7, 22, 4, R("boiler_soot", 0))
        c.fill_rect(ox + 4, 8, 20, 2, R("teak_varnish", 6))
        # 3/4 planked tabletop (y=10..19) with end-grain bevels
        c.fill_rect(ox + 2, 10, 24, 10, R("boiler_soot", 0))
        for dy in range(1, 9):
            for dx in range(1, 23):
                plank_gap = dy in (3, 6)
                end_grain = dx in (1, 22)
                if plank_gap:
                    c.set(ox + 2 + dx, 10 + dy, R("walnut_burl", 2))
                elif end_grain:
                    c.set(ox + 2 + dx, 10 + dy, R("teak_varnish", 5))
                else:
                    c.set(ox + 2 + dx, 10 + dy, R("teak_varnish", 8 if dy <= 2 else 7))
        # Subtle tin kettle / lunch mugs on tabletop so it reads unmistakably as canteen tables
        if idx_t == 0:
            c.fill_rect(ox + 9, 11, 3, 3, R("pewter_zinc", 8))
            c.set(ox + 18, 13, R("portland_ivory", 11))
            c.set(ox + 19, 13, R("portland_ivory", 9))
        else:
            c.fill_rect(ox + 14, 12, 3, 3, R("burnished_copper", 8))
        # A-frame timber legs & iron cross-bolt
        for lx in (ox + 6, ox + 20):
            c.fill_rect(lx, 19, 3, 9, R("walnut_burl", 3))
            c.vline(lx, 19, 27, R("boiler_soot", 0))
            c.vline(lx + 2, 19, 27, R("boiler_soot", 0))
        # Front bench seat (y=20..25)
        c.fill_rect(ox, 20, 28, 5, R("boiler_soot", 0))
        c.fill_rect(ox + 1, 21, 26, 2, R("teak_varnish", 7))
        c.hline(ox + 1, ox + 26, 23, R("walnut_burl", 4))
        c.fill_rect(ox + 4, 25, 3, 4, R("boiler_soot", 1))
        c.fill_rect(ox + 21, 25, 3, 4, R("boiler_soot", 1))
    return c.im


def gen_shrub_flowerbed_3w() -> Image.Image:
    c = Canvas(48, 32)
    c.fill_rect(1, 27, 46, 4, R("asphalt", 0))
    c.fill_rect(2, 18, 44, 12, R("kuro", 0))
    c.fill_rect(3, 19, 42, 3, R("stone", 5))
    for dy in range(22, 29):
        for dx in range(3, 45):
            joint = (dx % 8 == 0) or (dy == 25)
            c.set(dx, dy, R("stone", 1 if joint else 3))
    lobes = [(11, 14, 8, 7), (24, 12, 10, 8), (37, 14, 8, 7), (17, 16, 7, 6), (31, 16, 7, 6)]
    for y in range(3, 22):
        for x in range(3, 45):
            best = 99.0
            for lx, ly, rx, ry in lobes:
                d = math.hypot((x - lx) / rx, (y - ly) / ry)
                if d < best:
                    best = d
            if best <= 1.0:
                if best >= 0.86:
                    c.set(x, y, R("english_ivy", 0))
                else:
                    lit = (y < 12) or (x < 24 and y < 15)
                    hv = hash2d(x, y, 71) % 7
                    if hv == 0 and y >= 8:
                        c.set(x, y, R("rose_petal", 10 if lit else 7))
                    elif hv == 1 and y >= 10:
                        c.set(x, y, R("crimson_enamel", 9))
                    else:
                        c.set(x, y, R("english_ivy", (9 if hv < 4 else 7) if lit else (5 if hv < 5 else 3)))
    return c.im


def gen_shrub_planter_1w() -> Image.Image:
    c = Canvas(16, 32)
    c.fill_rect(2, 28, 12, 3, R("asphalt", 0))
    c.fill_rect(2, 19, 12, 11, R("kuro", 0))
    c.fill_rect(3, 20, 10, 2, R("stone", 5))
    c.fill_rect(4, 22, 8, 7, R("stone", 3))
    c.vline(4, 22, 28, R("stone", 4))
    c.vline(11, 22, 28, R("stone", 2))
    for y in range(6, 21):
        for x in range(1, 15):
            d = math.hypot(x - 7.5, y - 13.0)
            if d <= 6.4:
                if d >= 5.4:
                    c.set(x, y, R("english_ivy", 0))
                elif (x, y) in ((5, 11), (10, 13), (7, 15)):
                    c.set(x, y, R("rose_petal", 10))
                elif (x, y) in ((9, 10), (5, 15)):
                    c.set(x, y, R("crimson_enamel", 9))
                else:
                    lit = (x + y) < 20
                    c.set(x, y, R("english_ivy", 8 if lit else 4))
    return c.im


def gen_overhead_pipe_bridge_4w() -> Image.Image:
    c = Canvas(64, 48)
    for y in range(6, 14):
        idx = {6: 0, 7: 5, 8: 10, 9: 8, 10: 6, 11: 4, 12: 2, 13: 0}[y]
        col = R("kuro", 0) if idx == 0 else R("burnished_copper", idx)
        c.hline(0, 63, y, col)
    for y in range(15, 22):
        idx = {15: 0, 16: 5, 17: 9, 18: 7, 19: 5, 20: 2, 21: 0}[y]
        col = R("kuro", 0) if idx == 0 else R("verdigris_mint", idx)
        c.hline(0, 63, y, col)
    c.hline(0, 63, 22, R("kuro", 0))
    c.hline(0, 63, 23, R("pewter_zinc", 7))
    c.hline(0, 63, 29, R("pewter_zinc", 4))
    c.hline(0, 63, 30, R("kuro", 0))
    for x in range(0, 64):
        if x % 8 in (0, 7):
            c.vline(x, 5, 30, R("pewter_zinc", 3 if x % 8 == 7 else 6))
        diag = x % 8
        yy = 24 + (diag if (x // 8) % 2 == 0 else (7 - diag)) * 5 // 7
        c.set(x, yy, R("gunmetal_blue", 6))
        c.set(x, min(29, yy + 1), R("kuro", 0))
    cx, cy, r = 32, 13, 6
    for yy in range(cy - r, cy + r + 1):
        for xx in range(cx - r, cx + r + 1):
            d = math.hypot(xx - cx, yy - cy)
            if r - 1.5 <= d <= r or (d <= r and (xx == cx or yy == cy)):
                c.set(xx, yy, R("kuro", 0) if d >= r - 0.6 else R("gilded_brass", 10))
    return c.im


def gen_pipe_cross_valve() -> Image.Image:
    """3x2 (48x32): Clean TOP-CLOSED 3-way `┬` Boiler Main Junction!
    Receives horizontal pipe from WEST (x=0..18, y=6..15), sends horizontal branch EAST (x=18..47, y=6..15)
    through a 6-spoke brass valve wheel into Shed 1, AND drops vertical manifold SOUTH (x=9..18, y=15..31).
    ZERO upward stub above y=6 (except the circular brass handwheel rim at x=23..37, y=4..5)!
    """
    c = Canvas(48, 32, TRANSPARENT)
    # Iron corner support bracket behind junction
    c.fill_rect(6, 17, 16, 5, R("gunmetal_blue", 3))
    c.stroke_rect(6, 17, 16, 5, R("boiler_soot", 0))

    # Continuous horizontal main pipe across x=0..47, y=6..15 + vertical drop x=9..18, y=12..31
    w01.draw_v_pipe_span(c, 9, 12, 31)
    w01.draw_h_pipe_span(c, 0, 47, 6)

    # Smooth copper `┬` intersection blend (x=10..17, y=7..15) with unbroken top outline at y=6!
    for y in range(7, 16):
        for x in range(10, 18):
            ci = max(w01.VP_COPPER_IDX[x - 9], w01.HP_COPPER_IDX[y - 6])
            c.set(x, y, R("burnished_copper", ci))
    c.hline(0, 47, 6, R("burnished_copper", 0))
    c.hline(0, 9, 15, R("burnished_copper", 0))
    c.hline(18, 47, 15, R("burnished_copper", 0))
    c.vline(9, 15, 31, R("burnished_copper", 0))
    c.vline(18, 15, 31, R("burnished_copper", 0))

    # Bolted copper flanges (keeping seam edges x=0, x=47, y=31 pure pipe profiles!)
    w01.draw_h_flange(c, 3, 6, w=3)
    w01.draw_v_flange(c, 9, 22, h=3)
    w01.draw_h_flange(c, 20, 6, w=3)
    w01.draw_h_flange(c, 41, 6, w=3)
    w01.draw_brass_handwheel(c, 30, 11, r=7)
    return c.im


# ---------------------------------------------------------------------------
# Round-2 VQA Fixes: N-S Canal Barges, Cinder Spur Track, Closing Wall Piers,
#                    Right-Pier Industrial Wall, Platform Curb & Mooring Pylon
# ---------------------------------------------------------------------------
def _gen_canal_barge_ns(southbound: bool) -> Image.Image:
    """3x6 (48x96): Authentic NORTH-SOUTH 3/4 narrowboat steam barge moored lengthwise in the canal!
    Takes only 3 tiles of canal width (`48px`), leaving 3 full tiles of open canal water beside it!
    """
    c = Canvas(48, 96, TRANSPARENT)
    # Subtle waterline foam ripples around N-S hull perimeter
    for y in range(6, 91):
        bow_t = max(0.0, (18.0 - y) / 12.0) if not southbound else max(0.0, (y - 77.0) / 13.0)
        stern_t = max(0.0, (14.0 - y) / 8.0) if southbound else max(0.0, (y - 81.0) / 9.0)
        inset = int(round(max(bow_t, stern_t) * 12.0))
        xl, xr = 5 + inset, 42 - inset
        if y % 4 in (0, 1):
            c.p(max(1, xl - 2), y, "verdigris_mint", 8)
            c.p(min(46, xr + 2), y, "verdigris_mint", 7)
        if y % 9 == 0:
            c.p(max(2, xl - 1), y, "coolwhite", 4)
            c.p(min(45, xr + 1), y, "coolwhite", 4)

    # 3/4 Top-Down N-S Riveted Iron Narrowboat Hull (x=6..41, y=6..90)
    for y in range(6, 91):
        bow_t = max(0.0, (20.0 - y) / 14.0) if not southbound else max(0.0, (y - 75.0) / 15.0)
        stern_t = max(0.0, (13.0 - y) / 7.0) if southbound else max(0.0, (y - 82.0) / 8.0)
        inset = int(round((bow_t ** 1.25) * 14.0 + (stern_t ** 1.3) * 8.0))
        xl, xr = 6 + inset, 41 - inset
        for x in range(xl, xr + 1):
            dist_edge = min(x - xl, xr - x)
            if dist_edge == 0 or y in (6, 90):
                c.p(x, y, "boiler_soot", 0)
            elif dist_edge in (1, 2):
                # Timber & brass gunwale rub-rail around entire deck perimeter!
                c.p(x, y, "teak_varnish", 8 if x < 24 else 5)
            elif y >= 85:
                # Visible 3/4 front hull freeboard at south end (oxblood + white waterline stripe)
                c.p(x, y, "portland_ivory" if y == 87 else "oxblood_brick", 10 if y == 87 else 5)
            else:
                # Planked dark timber deck interior
                c.p(x, y, "wood", 2 if (x % 4 == 0) else 3)

    if southbound:
        # Aft timber cabin + boiler stack at NORTH (y=15..38), open coal hold at CENTER-SOUTH (y=41..74)
        c.fill_rect(12, 16, 24, 21, R("teak_varnish", 6))
        c.stroke_rect(12, 16, 24, 21, R("boiler_soot", 0))
        # Cabin roof (3/4 top plane!)
        c.fill_rect(13, 17, 22, 14, R("welsh_blue_slate", 6))
        c.vline(24, 17, 30, R("stone", 5))
        c.hline(13, 34, 31, R("boiler_soot", 0))
        # Glowing cabin south windows (y=32..35)
        for wx in (15, 27):
            c.fill_rect(wx, 32, 5, 3, R("gaslight_amber", 11))
        # Brass-banded boiler smokestack + steam puff (x=21..26, y=8..22)
        c.fill_rect(21, 9, 6, 13, R("gunmetal_blue", 4))
        c.stroke_rect(21, 9, 6, 13, R("boiler_soot", 0))
        c.fill_rect(21, 11, 6, 3, R("burnished_copper", 8))
        w01.draw_steam_plume(c, [(24, 6, 2), (28, 4, 3), (33, 3, 2)])
        # Coaming + anthracite coal heaps in open cargo hold (x=11..36, y=41..73)
        c.fill_rect(11, 41, 26, 32, R("boiler_soot", 1))
        c.stroke_rect(11, 41, 26, 32, R("gunmetal_blue", 5))
        w01._draw_coal_heap(c, 24, 43, 57, 10, seed=1401)
        w01._draw_coal_heap(c, 24, 55, 71, 10, seed=1409)
    else:
        # Northbound cargo barge: crates & oak barrels at NORTH-CENTER (y=22..56), cabin + boiler at SOUTH (y=58..80)
        c.fill_rect(11, 23, 26, 33, R("boiler_soot", 1))
        c.stroke_rect(11, 23, 26, 33, R("gunmetal_blue", 5))
        _draw_crate(c, 13, 25, 11, 13, "cedar")
        _draw_crate(c, 24, 26, 11, 12, "wood")
        _draw_barrel(c, 13, 39, 10, 14)
        _draw_barrel(c, 24, 40, 10, 14)
        # Cabin + smokestack at y=58..80
        c.fill_rect(12, 60, 24, 19, R("teak_varnish", 6))
        c.stroke_rect(12, 60, 24, 19, R("boiler_soot", 0))
        c.fill_rect(13, 61, 22, 12, R("verdigris_mint", 6))
        c.hline(13, 34, 73, R("boiler_soot", 0))
        for wx in (15, 27):
            c.fill_rect(wx, 74, 5, 3, R("gaslight_amber", 11))
        c.fill_rect(21, 51, 6, 13, R("gunmetal_blue", 4))
        c.stroke_rect(21, 51, 6, 13, R("boiler_soot", 0))
        c.fill_rect(21, 53, 6, 3, R("gilded_brass", 9))
        w01.draw_steam_plume(c, [(25, 48, 2), (29, 46, 3), (34, 45, 2)])
    return c.im


def gen_cinder_spur_track() -> Image.Image:
    """4x2 (64x32): Industrial coal-yard spur track (sleepers & steel rails in y=16..31, y=0..15 transparent)
    composited onto `sp-v2-ter-coal-cinder` in `bake_sp_v2.py` so ZERO grey cobblestone cutout appears!
    """
    c = Canvas(64, 32, TRANSPARENT)
    # Timber sleepers every 8px across x=0..63, y=17..30
    for sx in range(2, 64, 8):
        c.fill_rect(sx, 17, 4, 14, R("walnut_burl", 4))
        c.stroke_rect(sx, 17, 4, 14, R("boiler_soot", 0))
        c.vline(sx + 1, 18, 29, R("teak_varnish", 6))
    # Twin horizontal steel rails at y=19..21 and y=26..28
    for ry in (19, 26):
        c.hline(0, 63, ry, R("boiler_soot", 0))
        c.hline(0, 63, ry + 1, R("pewter_zinc", 9))
        c.hline(0, 63, ry + 2, R("gunmetal_blue", 4))
    return c.im


def gen_wall_end_pier_1w() -> Image.Image:
    """1x3 (16x48): Closing red-brick & stone-capped end pier to cap any compound/retaining wall run!"""
    c = Canvas(16, 48, TRANSPARENT)
    c.fill_rect(5, 8, 6, 2, R("stone", 6))
    c.fill_rect(3, 10, 10, 2, R("stone", 5))
    c.fill_rect(1, 12, 14, 1, R("stone", 6))
    c.fill_rect(1, 13, 14, 2, R("stone", 4))
    c.fill_rect(1, 15, 14, 1, R("stone", 1))
    w02.fill_brick_region(c, 2, 16, 13, 39, y_origin=16)
    for y in range(16, 40):
        c.p(1, y, "stone", 4 if (y % 4 != 0) else 2)
        c.p(14, y, "oxblood_brick", 2)
    c.fill_rect(1, 22, 14, 2, R("stone", 5))
    c.hline(1, 14, 24, R("stone", 2))
    c.fill_rect(1, 40, 14, 2, R("stone", 5))
    c.fill_rect(1, 42, 14, 4, R("pavement", 4))
    c.hline(1, 14, 46, R("pavement", 1))
    c.hline(1, 14, 47, R("stone", 0))
    return c.im


def _build_ind_wall_right_pier(with_ivy: bool) -> Image.Image:
    """4x3 (64x48): Industrial wall with stone span on LEFT (x=0..49) and brick pier on RIGHT (x=50..63),
    eliminating the double-pier clash at `iron-gear-gate` (`x=27|28`) and capping `x=51` with a brick pier!
    """
    c = Canvas(64, 48, TRANSPARENT)
    # Left span x=0..49: wrought-iron cresting + stone coping + ashlar stone wall
    c.hline(0, 49, 17, R("gunmetal_blue", 4))
    for sx in range(2, 50, 4):
        c.p(sx, 15, "pewter_zinc", 7)
        c.vline(sx, 16, 19, R("boiler_soot", 1))
    c.fill_rect(0, 20, 50, 1, R("stone", 1))
    c.fill_rect(0, 21, 50, 2, R("stone", 6))
    c.fill_rect(0, 23, 50, 1, R("stone", 3))
    c.fill_rect(0, 24, 50, 1, R("stone", 1))
    for y in range(25, 48):
        ry = y - 25
        course = ry // 5
        cy = ry % 5
        for x in range(0, 50):
            if y == 47:
                c.p(x, y, "stone", 0)
            elif y == 46:
                c.p(x, y, "pavement", 1)
            elif cy == 4:
                c.p(x, y, "soot_mortar", 3)
            elif (x + (5 if course % 2 else 0)) % 10 == 0:
                c.p(x, y, "soot_mortar", 4)
            elif cy == 0:
                c.p(x, y, "stone", 5 if y > 26 else 3)
            else:
                n = hash2d(x // 10, course, 953 if with_ivy else 919) % 3
                c.p(x, y, "stone", 4 if n == 0 else (3 if n == 1 else 2))

    # Right red-brick & stone-capped pier (x=50..63, y=8..47)
    c.fill_rect(54, 8, 6, 2, R("stone", 6))
    c.fill_rect(52, 10, 10, 2, R("stone", 5))
    c.fill_rect(50, 12, 14, 1, R("stone", 6))
    c.fill_rect(50, 13, 14, 2, R("stone", 4))
    c.fill_rect(50, 15, 14, 1, R("stone", 1))
    w02.fill_brick_region(c, 51, 16, 62, 39, y_origin=16)
    for y in range(16, 40):
        c.p(50, y, "stone", 4 if (y % 4 != 0) else 2)
        c.p(63, y, "oxblood_brick", 2)
    c.fill_rect(50, 21, 14, 2, R("stone", 5))
    c.hline(50, 63, 23, R("stone", 2))
    c.fill_rect(50, 40, 14, 2, R("stone", 5))
    c.fill_rect(50, 42, 14, 4, R("pavement", 4))
    c.hline(50, 63, 46, R("pavement", 1))
    c.hline(50, 63, 47, R("stone", 0))

    if with_ivy:
        w02.draw_ivy_vine(c, 16, 21, 41, max_half_w=5, seed=311)
        w02.draw_ivy_vine(c, 32, 21, 35, max_half_w=4, seed=337)
    return c.im


def gen_platform_curb_4w() -> Image.Image:
    """4x2 (64x32): Raised granite station platform retaining wall + wrought-iron safety railing
    that joins `sp-v4-platform-stairs` seamlessly on both sides (Target 2 upper-left)!
    """
    c = Canvas(64, 32, TRANSPARENT)
    # Wrought-iron safety railing along platform edge (y=2..12)
    c.hline(0, 63, 3, R("boiler_soot", 0))
    c.hline(0, 63, 4, R("pewter_zinc", 8))
    c.hline(0, 63, 11, R("gunmetal_blue", 4))
    for x in range(2, 64, 4):
        c.vline(x, 5, 11, R("gunmetal_blue", 5 if x % 8 == 2 else 3))
    # Stone pier posts at x=0..5 and x=58..63
    for px0 in (0, 58):
        c.fill_rect(px0, 1, 6, 12, R("stone", 5))
        c.stroke_rect(px0, 1, 6, 12, R("boiler_soot", 0))
    # Raised dressed-granite retaining wall (y=12..31) matching platform-stairs height!
    c.fill_rect(0, 12, 64, 1, R("stone", 1))
    c.fill_rect(0, 13, 64, 2, R("stone", 6))
    c.fill_rect(0, 15, 64, 1, R("gaslight_amber", 9))  # Yellow platform edge stripe!
    for y in range(16, 32):
        ry = y - 16
        course = ry // 5
        cy = ry % 5
        for x in range(64):
            if y == 31:
                c.p(x, y, "stone", 0)
            elif y == 30:
                c.p(x, y, "pavement", 1)
            elif cy == 4 or ((x + (6 if course % 2 else 0)) % 12 == 0):
                c.p(x, y, "soot_mortar", 3)
            else:
                c.p(x, y, "stone", 4 if cy == 0 else 3)
    return c.im


def gen_airship_mooring_pylon() -> Image.Image:
    """2x5 (32x80): Riveted gunmetal & gilded-brass airship mooring mast with cyan beacon & docking arm."""
    c = Canvas(32, 80, TRANSPARENT)
    # Heavy bolted granite & cast-iron octagonal base (x=3..28, y=64..78)
    c.fill_rect(3, 72, 26, 6, R("stone", 4))
    c.stroke_rect(3, 72, 26, 6, R("boiler_soot", 0))
    c.hline(4, 27, 73, R("stone", 6))
    c.fill_rect(6, 65, 20, 8, R("gunmetal_blue", 4))
    c.stroke_rect(6, 65, 20, 8, R("boiler_soot", 0))
    for rx in (8, 15, 23):
        c.p(rx, 68, "pewter_zinc", 9)

    # Tapered steel lattice mooring tower (y=16..65)
    for y in range(16, 65):
        t = (y - 16) / 49.0
        hw = int(round(3.5 + t * 5.5))
        xl, xr = 15 - hw, 16 + hw
        # Left & right riveted main chords
        c.set(xl, y, R("boiler_soot", 0))
        c.set(xl + 1, y, R("pewter_zinc", 8))
        c.set(xl + 2, y, R("gunmetal_blue", 5))
        c.set(xr - 2, y, R("gunmetal_blue", 4))
        c.set(xr - 1, y, R("gunmetal_blue", 2))
        c.set(xr, y, R("boiler_soot", 0))
        # Horizontal collar rings every 10px + X-bracing
        if (y - 16) % 10 in (0, 1):
            c.hline(xl + 1, xr - 1, y, R("gilded_brass" if (y - 16) % 20 == 0 else "gunmetal_blue", 9 if (y - 16) % 20 == 0 else 6))
        else:
            phase = ((y - 16) % 10) / 9.0
            bx1 = int(round((xl + 2) + phase * (xr - xl - 4)))
            bx2 = int(round((xr - 2) - phase * (xr - xl - 4)))
            c.set(bx1, y, R("gunmetal_blue", 6))
            c.set(bx2, y, R("boiler_soot", 1))

    # Westward brass docking nose-cone arm at y=22..27 (x=1..14) reaching toward moored airship!
    c.fill_rect(2, 23, 12, 4, R("gilded_brass", 9))
    c.stroke_rect(2, 23, 12, 4, R("boiler_soot", 0))
    w02.fill_disc(c, 3.0, 24.5, 2.5, R("burnished_copper", 8))

    # Observation gallery & glowing aether_cyan beacon lantern at apex (y=2..16)
    c.fill_rect(9, 13, 14, 4, R("gilded_brass", 10))
    c.stroke_rect(9, 13, 14, 4, R("boiler_soot", 0))
    c.fill_rect(12, 6, 8, 7, R("boiler_soot", 1))
    c.fill_rect(13, 7, 6, 5, R("aether_cyan", 10))
    c.fill_rect(14, 8, 4, 3, R("coolwhite", 5))
    c.vline(15, 1, 5, R("gilded_brass", 12))
    c.vline(16, 2, 5, R("gilded_brass", 9))
    return c.im


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    jobs = [
        ("sp-v4-rowhouse-narrow-4w.png", gen_rowhouse_narrow_4w),
        ("sp-v4-brick-annex-5w.png", gen_brick_annex_5w),
        ("sp-v4-ind-gatehouse-10w.png", gen_ind_gatehouse_10w),
        ("sp-v4-perim-pilaster-4w.png", gen_perim_pilaster_4w),
        ("sp-v4-perim-east-wing-top.png", gen_perim_east_wing_top),
        ("sp-v4-perim-east-wing-base.png", gen_perim_east_wing_base),
        ("sp-v4-ind-wall-4w.png", lambda: _build_ind_wall(with_ivy=False)),
        ("sp-v4-ind-wall-ivy-4w.png", lambda: _build_ind_wall(with_ivy=True)),
        ("sp-v4-ind-wall-r-4w.png", lambda: _build_ind_wall_right_pier(with_ivy=False)),
        ("sp-v4-ind-wall-r-ivy-4w.png", lambda: _build_ind_wall_right_pier(with_ivy=True)),
        ("sp-v4-wall-end-pier-1w.png", gen_wall_end_pier_1w),
        ("sp-v4-compound-wall-plain-4w.png", gen_compound_wall_plain_4w),
        ("sp-v4-platform-curb-4w.png", gen_platform_curb_4w),
        ("sp-v4-airship-mooring-pylon.png", gen_airship_mooring_pylon),
        ("sp-v4-cinder-spur-track.png", gen_cinder_spur_track),
        ("sp-v4-canal-iron-bridge-8w.png", gen_canal_iron_bridge_8w),
        ("sp-v4-canal-coal-barge.png", gen_canal_coal_barge),
        ("sp-v4-canal-barge-ns-a.png", lambda: _gen_canal_barge_ns(southbound=True)),
        ("sp-v4-canal-barge-ns-b.png", lambda: _gen_canal_barge_ns(southbound=False)),
        ("sp-v4-crate-barrel-yard.png", gen_crate_barrel_yard),
        ("sp-v4-handcart-tools.png", gen_handcart_tools),
        ("sp-v4-picnic-table-pair.png", gen_picnic_table_pair),
        ("sp-v4-shrub-flowerbed-3w.png", gen_shrub_flowerbed_3w),
        ("sp-v4-shrub-planter-1w.png", gen_shrub_planter_1w),
        ("sp-v4-overhead-pipe-bridge-4w.png", gen_overhead_pipe_bridge_4w),
        ("sp-v4-pipe-cross-valve.png", gen_pipe_cross_valve),
    ]
    for fname, fn in jobs:
        im = fn()
        out_p = OUT_DIR / fname
        im.save(out_p, format="PNG")
        rep = verify_sprite(out_p, ALLOWED_RGB, forbid_pure_black=True)
        if not rep.ok:
            raise RuntimeError(f"{fname} failed verify: {rep.errors}")
        print(f"[PASS] {fname:36s} {im.width:3d}x{im.height:<3d} colors={rep.unique_colors:2d} pv={rep.palette_violations} av={rep.alpha_violations}")


if __name__ == "__main__":
    main()
