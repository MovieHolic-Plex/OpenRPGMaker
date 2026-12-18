#!/usr/bin/env python3
"""Worker W07 — Track 2 (`beodeul_city`) Fantasy Market Stalls, Wagons & Artisan Yards (18 outdoor sprites).

Generates 18 palette-locked 3/4 top-down pixel-art props into:
  - `tiledata/fantasy-ogv2-280/track2-beodeul-outdoor/pieces/bd-v8-out-*.png`
  - `tiledata/fantasy-ogv2-280/track2-beodeul-outdoor/meta_w07.json`
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from fantasy_craft import (  # noqa: E402
    ROOT,
    TRANSPARENT,
    Canvas,
    h2d,
    load_ramps,
    save_and_verify,
    validate_worker_meta,
)

OUT_TRACK_DIR = ROOT / "tiledata" / "fantasy-ogv2-280" / "track2-beodeul-outdoor"
PIECES_DIR = OUT_TRACK_DIR / "pieces"
META_PATH = OUT_TRACK_DIR / "meta_w07.json"


# ---------------------------------------------------------------------------
# Shared Craftsmanship Helpers (3/4 Awnings, Spoked Wheels, Bottles, Crates)
# ---------------------------------------------------------------------------


def draw_spoked_wheel(
    cv: Canvas,
    cx: int,
    cy: int,
    r: int,
    *,
    wood_ramp: str = "wood",
    spoke_ramp: str = "cedar",
    rim_ramp: str = "steel",
    hub_glint_ramp: str = "steel",
) -> None:
    """Crisp 3/4 wagon/cart spoked wooden wheel with iron tire rim, felloe, 8 spokes & hub."""
    # Slight 3/4 tire thickness offset 1px up-right/back
    cv.fill_ellipse(cx, cy - 1, r, r, cv.c(rim_ramp, 1))
    # Dark interior behind spokes so wheel reads against chassis/shadow
    cv.fill_ellipse(cx, cy, max(1, r - 1), max(1, r - 1), cv.c("asphalt", 0))

    # 8 wooden spokes (+ and x directions)
    sr_in = max(1, r - 2)
    cv.hline(cx - sr_in, cx + sr_in, cy, cv.c(spoke_ramp, 4))
    cv.vline(cx, cy - sr_in, cy + sr_in, cv.c(spoke_ramp, 4))
    diag = max(1, int(round(sr_in * 0.7)))
    cv.line(cx - diag, cy - diag, cx + diag, cy + diag, cv.c(spoke_ramp, 3))
    cv.line(cx - diag, cy + diag, cx + diag, cy - diag, cv.c(spoke_ramp, 3))

    # Outer tire & wooden felloe ring
    outer_tol = 0.18 if r <= 4 else 0.38
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            d = math.hypot(dx, dy)
            if r - 0.65 <= d <= r + outer_tol:
                # Iron tire outer contour (lit top-left, dark bottom-right)
                idx = 3 if (dx + dy < -r * 0.4) else (1 if dx + dy < r * 0.3 else 0)
                cv.set_px(cx + dx, cy + dy, cv.c(rim_ramp, idx))
            elif r - 1.75 <= d < r - 0.65:
                # Wooden felloe ring
                w_idx = 5 if (dx + dy < -r * 0.2) else (4 if dy <= 0 else 2)
                cv.set_px(cx + dx, cy + dy, cv.c(wood_ramp, w_idx))

    # Central hub
    cv.fill_rect(cx - 1, cy - 1, 3, 3, cv.c(rim_ramp, 1))
    cv.set_px(cx, cy, cv.c(hub_glint_ramp, 5))
    cv.set_px(cx - 1, cy - 1, cv.c(wood_ramp, 4))


def draw_potion_flask(
    cv: Canvas,
    cx: int,
    y_bot: int,
    body_ramp: str,
    *,
    tall: bool = False,
) -> None:
    """Glowing glass potion flask with cork stopper and specular highlight."""
    if tall:
        # Conical / tall vial (width 5, height 7)
        for dy, hw in enumerate((2, 2, 2, 1, 1)):
            y = y_bot - dy
            for dx in range(-hw, hw + 1):
                if abs(dx) == hw or dy == 0:
                    col = cv.c(body_ramp, 1 if dy > 0 else 0)
                elif dx < 0:
                    col = cv.c(body_ramp, 5)
                else:
                    col = cv.c(body_ramp, 3)
                cv.set_px(cx + dx, y, col)
        cv.set_px(cx - 1, y_bot - 2, cv.c("white", 6))
        cv.hline(cx - 1, cx + 1, y_bot - 5, cv.c("glass", 5))
        cv.set_px(cx, y_bot - 6, cv.c("cedar", 4))
    else:
        # Round-bellied flask (width 5, height 6)
        cv.fill_ellipse(cx, y_bot - 2, 2.3, 2.1, cv.c(body_ramp, 1))
        cv.fill_ellipse(cx, y_bot - 2, 1.6, 1.5, cv.c(body_ramp, 4))
        cv.set_px(cx - 1, y_bot - 3, cv.c("white", 6))
        cv.set_px(cx, y_bot - 2, cv.c(body_ramp, 5))
        cv.hline(cx - 1, cx + 1, y_bot - 4, cv.c("glass", 5))
        cv.set_px(cx, y_bot - 5, cv.c("cedar", 4))


def draw_market_stall_base(
    cv: Canvas,
    stripe_a: str,
    stripe_b: str,
    *,
    trim_ramp: str | None = None,
    wood_ramp: str = "wood",
    counter_top_ramp: str = "cedar",
    apron_style: str = "panels",
    star_motif: bool = False,
) -> None:
    """Draws a grounded 3x3 (48x48) 3/4 market booth frame, counter table, posts & striped awning."""
    # 1. Grounded 2-tone contact shadow
    cv.rect_shadow(4, 38, 39, 8)

    # 2. Rear shaded interior backdrop & rear posts (gives strong 3/4 booth depth)
    cv.fill_rect(6, 17, 36, 11, cv.c("darkwood", 1))
    cv.hline(6, 41, 18, cv.c("darkwood", 0))
    # Rear cross-shelf inside booth
    cv.hline(7, 40, 23, cv.c("darkwood", 3))
    cv.hline(7, 40, 24, cv.c("darkwood", 0))
    # Rear corner posts
    for px in (6, 40):
        cv.fill_rect(px, 16, 2, 11, cv.c("darkwood", 2))
        cv.vline(px, 16, 26, cv.c("darkwood", 3))

    # 3. Counter table (3/4 top plane y=26..33, front face y=34..43)
    cv.box34(5, 26, 38, 8, 10, counter_top_ramp, seed=13, grain="wood", bevel=True)

    # Customize front apron details (y=34..43)
    if apron_style == "panels":
        for bx in (8, 18, 28):
            cv.fill_rect(bx, 36, 8, 6, cv.c(wood_ramp, 1))
            cv.fill_rect(bx + 1, 37, 6, 4, cv.c(wood_ramp, 3))
            cv.hline(bx + 1, bx + 6, 37, cv.c(wood_ramp, 2))
    elif apron_style == "slats":
        for sx in range(7, 41, 3):
            cv.vline(sx, 35, 42, cv.c(wood_ramp, 1))
    elif apron_style == "draped":
        # Decorative cloth valance / runner front
        cv.fill_rect(8, 34, 32, 5, cv.c(stripe_a, 2))
        cv.hline(8, 39, 34, cv.c(stripe_a, 3))
        cv.hline(8, 39, 38, cv.c(trim_ramp or "yellow", 4))
        for tx in range(9, 39, 3):
            cv.set_px(tx, 39, cv.c(trim_ramp or "yellow", 3))

    # 4. Sturdy front corner timber posts rising to support awning eave
    for px in (4, 41):
        cv.fill_rect(px, 16, 3, 29, cv.c(wood_ramp, 0))
        cv.vline(px + 1, 17, 43, cv.c(wood_ramp, 4))
        cv.vline(px + 2, 17, 43, cv.c(wood_ramp, 2))
        # Iron post strap
        cv.hline(px, px + 2, 26, cv.c("steel", 2))
        cv.set_px(px + 1, 26, cv.c("steel", 4))
        # Post foot
        cv.hline(px, px + 2, 44, cv.c(wood_ramp, 0))

    # 5. Sloped 3/4 Striped Cloth Awning (ridge y=3..4 -> front eave y=15, valance y=16..20)
    # Rear wooden ridge beam
    cv.hline(5, 42, 2, cv.c(wood_ramp, 0))
    cv.hline(5, 42, 3, cv.c(wood_ramp, 4))
    cv.set_px(5, 3, cv.c(wood_ramp, 0))
    cv.set_px(42, 3, cv.c(wood_ramp, 0))

    num_stripes = 7
    for y in range(4, 16):
        t = (y - 4) / 11.0  # 0.0 at ridge .. 1.0 at front eave
        xl = int(round(5.0 - 3.0 * t))
        xr = int(round(42.0 + 3.0 * t))
        span = max(1, xr - xl + 1)
        for x in range(xl, xr + 1):
            rel = (x - xl) / float(span)
            s_idx = min(num_stripes - 1, int(rel * num_stripes))
            local_u = rel * num_stripes - s_idx
            ramp = stripe_a if (s_idx % 2 == 0) else stripe_b

            if x == xl or x == xr:
                col = cv.c(ramp, 0)
            else:
                # Top-left directional sunlit roof plane shading
                base_idx = 5 if (t < 0.38 and x < 34) else (4 if t < 0.82 else 3)
                if x > 36:
                    base_idx = max(2, base_idx - 1)
                # Subtle cloth rib seam between stripes
                if local_u < 0.14 and s_idx > 0:
                    base_idx = max(1, base_idx - 1)
                col = cv.c(ramp, base_idx)
            cv.set_px(x, y, col)

    # Optional woven star/diamond motifs on stripe_a (for violet potion awning)
    if star_motif:
        for sx in (5, 17, 30, 41):
            cy = 9 if sx in (17, 30) else 10
            cv.set_px(sx, cy, cv.c("yellow", 5))
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                cv.set_px(sx + dx, cy + dy, cv.c("yellow", 3))

    if trim_ramp:
        cv.hline(5, 42, 4, cv.c(trim_ramp, 4))
        cv.hline(2, 45, 15, cv.c(trim_ramp, 3))
    else:
        # Eave fold crease
        for x in range(2, 46):
            rel = (x - 2) / 44.0
            s_idx = min(num_stripes - 1, int(rel * num_stripes))
            ramp = stripe_a if (s_idx % 2 == 0) else stripe_b
            cv.set_px(x, 15, cv.c(ramp, 2 if (x > 2 and x < 45) else 0))

    # 6. Scalloped front valance (y=16..20) + cast shadow at y=20..21
    for x in range(2, 46):
        rel = (x - 2) / 44.0
        s_idx = min(num_stripes - 1, int(rel * num_stripes))
        local_u = rel * num_stripes - s_idx  # 0..1 within scallop
        ramp = stripe_a if (s_idx % 2 == 0) else stripe_b
        # Scallop drops deepest in center (y=19), tucks up at seams (y=17..18)
        drop = 19 if 0.22 <= local_u <= 0.78 else 18
        if x == 2 or x == 45:
            drop = 18
        for y in range(16, drop + 1):
            if x == 2 or x == 45 or y == drop:
                if trim_ramp and y == drop:
                    cv.set_px(x, y, cv.c(trim_ramp, 4 if (x % 2 == 0) else 2))
                else:
                    cv.set_px(x, y, cv.c(ramp, 0))
            else:
                v_idx = 3 if y == 16 else 2
                if local_u < 0.15 and s_idx > 0:
                    v_idx = 1
                cv.set_px(x, y, cv.c(ramp, v_idx))
        # Cast shadow under scallop onto interior/posts
        if 4 <= x <= 43 and cv.get_px(x, drop + 1) != TRANSPARENT:
            cv.set_px(x, drop + 1, cv.c("darkwood", 0))


# ---------------------------------------------------------------------------
# 18 Bespoke Sprite Generators
# ---------------------------------------------------------------------------


def make_01_stall_weapons(ramps: dict) -> Canvas:
    """1. bd-v8-out-stall-weapons-red-awning (3x3 = 48x48)"""
    cv = Canvas(3, 3, ramps)
    draw_market_stall_base(cv, "red", "cream", wood_ramp="wood", counter_top_ramp="cedar")

    # Hanging weapons inside booth under valance (y=20..25)
    # Left: hanging round iron buckler
    cv.fill_ellipse(13, 22, 2.5, 2.5, cv.c("steel", 1))
    cv.fill_ellipse(13, 22, 1.6, 1.6, cv.c("steel", 4))
    cv.set_px(13, 22, cv.c("yellow", 4))
    # Right: hanging broad-bladed cleaver / shortsword rack
    cv.hline(25, 36, 21, cv.c("steel", 5))
    cv.hline(25, 36, 22, cv.c("steel", 2))
    cv.vline(25, 20, 23, cv.c("yellow", 4))
    cv.hline(23, 24, 21, cv.c("wood", 4))

    # Counter top display: crimson velvet weapon cloth on left (x=8..26, y=27..32)
    cv.fill_rect(8, 27, 18, 5, cv.c("maple", 1))
    cv.fill_rect(9, 28, 16, 3, cv.c("maple", 3))

    # Three steel longswords laid across the crimson cloth in 3/4 perspective
    for sy, sx in ((28, 10), (30, 11), (32, 9)):
        # Hilt & brass crossguard
        cv.hline(sx, sx + 1, sy, cv.c("wood", 3))
        cv.set_px(sx - 1, sy, cv.c("yellow", 4))
        cv.vline(sx + 2, sy - 1, sy + 1, cv.c("yellow", 4))
        # Gleaming steel blade
        cv.hline(sx + 3, sx + 12, sy, cv.c("steel", 6 if sy == 28 else 5))
        cv.set_px(sx + 13, sy, cv.c("steel", 3))

    # Right side of counter: double-bitted battle axe & whetstone block (x=28..39, y=26..32)
    cv.line(29, 31, 37, 27, cv.c("wood", 4))
    cv.line(29, 32, 37, 28, cv.c("wood", 1))
    # Twin curved steel axe blades around (35, 28)
    cv.fill_poly([(33, 26), (37, 25), (36, 28)], cv.c("steel", 5))
    cv.hline(33, 37, 25, cv.c("steel", 6))
    cv.fill_poly([(34, 29), (38, 30), (36, 32)], cv.c("steel", 4))
    cv.set_px(38, 31, cv.c("steel", 6))

    # Leaning buckler & heater shield against front of counter
    # Round steel buckler (x=11..18, y=36..44)
    cv.ground_shadow(15, 44, 4.5, 1.6)
    cv.fill_ellipse(15, 40, 4.0, 4.2, cv.c("steel", 0))
    cv.fill_ellipse(15, 40, 3.1, 3.3, cv.c("steel", 3))
    cv.fill_ellipse(14.5, 39.5, 2.2, 2.3, cv.c("steel", 5))
    cv.fill_rect(14, 39, 2, 2, cv.c("yellow", 4))
    cv.set_px(14, 39, cv.c("yellow", 5))

    # Red-and-gold kite shield (x=22..29, y=35..44)
    cv.ground_shadow(26, 44, 4.0, 1.6)
    pts_shield = [(22, 35), (29, 35), (29, 40), (25.5, 44), (22, 40)]
    cv.fill_poly(pts_shield, cv.c("steel", 0))
    cv.fill_poly([(23, 36), (28, 36), (28, 39.5), (25.5, 43), (23, 39.5)], cv.c("red", 3))
    cv.vline(25, 36, 42, cv.c("yellow", 4))
    cv.hline(23, 28, 38, cv.c("yellow", 4))

    # Whetstone & spear barrel at front-right (x=35..45, y=31..45)
    cv.ground_shadow(40, 44, 5.0, 2.0)
    # Upright steel blades / halberd tips sticking out of barrel before top liquid/rim
    cv.cylinder34(40, 34, 4, 2, 9, "wood", rim_ramp="cedar", liquid_ramp="stone", seed=29)
    cv.hline(36, 44, 37, cv.c("steel", 2))
    cv.hline(37, 43, 37, cv.c("steel", 4))
    cv.hline(36, 44, 41, cv.c("steel", 1))
    # Two sword/spear blades protruding upward out of barrel
    cv.vline(39, 29, 34, cv.c("steel", 5))
    cv.vline(40, 30, 34, cv.c("steel", 2))
    cv.hline(38, 41, 29, cv.c("yellow", 4))
    cv.vline(39, 27, 28, cv.c("wood", 3))
    cv.line(42, 34, 44, 29, cv.c("steel", 5))
    cv.set_px(44, 28, cv.c("steel", 6))
    return cv


def make_02_stall_potions(ramps: dict) -> Canvas:
    """2. bd-v8-out-stall-potions-violet-awning (3x3 = 48x48)"""
    cv = Canvas(3, 3, ramps)
    draw_market_stall_base(
        cv,
        "navy",
        "pink",
        trim_ramp="yellow",
        wood_ramp="darkwood",
        counter_top_ramp="wood",
        apron_style="draped",
        star_motif=True,
    )

    # Hanging herb bundles under awning (y=19..25)
    for hx, leaf_ramp in ((11, "foliage"), (23, "teal"), (34, "moss")):
        cv.set_px(hx, 19, cv.c("straw", 4))
        cv.set_px(hx, 20, cv.c("yellow", 4))
        cv.fill_poly([(hx, 20), (hx - 2, 24), (hx + 2, 24)], cv.c(leaf_ramp, 2))
        cv.vline(hx - 1, 21, 24, cv.c(leaf_ramp, 4))
        cv.set_px(hx, 22, cv.c(leaf_ramp, 5))
        cv.set_px(hx + 1, 25, cv.c(leaf_ramp, 1))

    # Stepped wooden display shelf on counter rear (x=8..38, y=25..28)
    cv.fill_rect(8, 25, 30, 3, cv.c("darkwood", 0))
    cv.hline(9, 37, 26, cv.c("cedar", 4))

    # Glowing potion flasks arranged in two staggered rows on counter!
    # Back row (on riser, y_bot=28)
    draw_potion_flask(cv, 11, 28, "red", tall=True)
    draw_potion_flask(cv, 17, 28, "blue", tall=False)
    draw_potion_flask(cv, 23, 28, "green", tall=True)
    draw_potion_flask(cv, 29, 28, "yellow", tall=False)
    draw_potion_flask(cv, 35, 28, "pink", tall=True)

    # Front row on counter surface (y_bot=32)
    draw_potion_flask(cv, 14, 32, "teal", tall=False)
    draw_potion_flask(cv, 20, 32, "red", tall=False)
    draw_potion_flask(cv, 26, 32, "blue", tall=True)
    draw_potion_flask(cv, 32, 32, "green", tall=False)

    # Woven herb basket at front-left (x=5..13, y=36..45)
    cv.ground_shadow(9, 44, 4.5, 1.8)
    cv.cylinder34(9, 38, 4, 2, 5, "cedar", rim_ramp="straw", liquid_ramp="foliage", seed=41)
    cv.set_px(8, 37, cv.c("pink", 4))
    cv.set_px(10, 37, cv.c("foliage", 6))
    cv.set_px(9, 36, cv.c("foliage", 5))

    # Brass cauldron with bubbling emerald brew at front-right (x=34..45, y=33..45)
    cv.ground_shadow(39, 44, 5.5, 2.0)
    # Belly of brass/bronze cauldron
    cv.fill_ellipse(39, 40, 5.2, 4.5, cv.c("yellow", 0))
    cv.fill_ellipse(39, 40, 4.3, 3.6, cv.c("orange", 2))
    cv.fill_ellipse(38, 39.5, 3.0, 2.5, cv.c("yellow", 3))
    cv.set_px(37, 39, cv.c("yellow", 5))
    # Brass handles on sides
    cv.set_px(33, 38, cv.c("yellow", 3))
    cv.set_px(45, 38, cv.c("yellow", 2))
    # Cauldron rim & glowing green potion brew
    cv.fill_ellipse(39, 36, 4.5, 2.0, cv.c("yellow", 1))
    cv.fill_ellipse(39, 36, 3.6, 1.4, cv.c("yellow", 4))
    cv.fill_ellipse(39, 36, 2.8, 1.0, cv.c("green", 4))
    cv.set_px(38, 36, cv.c("green", 5))
    cv.set_px(40, 35, cv.c("foliage", 6))  # rising potion bubble!
    cv.set_px(38, 34, cv.c("teal", 5))
    return cv


def make_03_stall_armor(ramps: dict) -> Canvas:
    """3. bd-v8-out-stall-armor-blue-awning (3x3 = 48x48)"""
    cv = Canvas(3, 3, ramps)
    draw_market_stall_base(cv, "blue", "coolwhite", wood_ramp="wood", counter_top_ramp="stone")

    # Centerpiece: Steel breastplate cuirass on wooden T-stand (x=19..28, y=19..31)
    cv.vline(23, 19, 31, cv.c("wood", 3))
    cv.hline(19, 27, 21, cv.c("wood", 4))
    # Pauldrons
    cv.fill_ellipse(19.5, 22.5, 2.2, 2.0, cv.c("steel", 1))
    cv.fill_ellipse(19.5, 22.5, 1.4, 1.2, cv.c("steel", 5))
    cv.fill_ellipse(27.5, 22.5, 2.2, 2.0, cv.c("steel", 1))
    cv.fill_ellipse(27.5, 22.5, 1.4, 1.2, cv.c("steel", 4))
    # Torso cuirass
    cv.fill_poly([(20, 21), (27, 21), (26, 29), (23.5, 30), (21, 29)], cv.c("steel", 0))
    cv.fill_poly([(21, 22), (26, 22), (25, 28), (23.5, 29), (22, 28)], cv.c("steel", 4))
    cv.vline(22, 22, 27, cv.c("steel", 6))  # specular chest ridge
    cv.vline(24, 22, 28, cv.c("steel", 3))
    cv.hline(21, 26, 26, cv.c("yellow", 4))  # gilded waist trim

    # Left counter: Two plumed steel helmets (x=8..17, y=23..32)
    # Helmet 1 with crimson plume
    cv.fill_poly([(10, 23), (13, 21), (15, 23), (12, 25)], cv.c("red", 4))
    cv.hline(11, 13, 21, cv.c("red", 5))
    cv.fill_ellipse(11, 28, 3.0, 3.2, cv.c("steel", 0))
    cv.fill_ellipse(11, 28, 2.2, 2.4, cv.c("steel", 4))
    cv.set_px(10, 27, cv.c("steel", 6))
    cv.hline(10, 12, 29, cv.c("kuro", 0))  # visor slit

    # Helmet 2 with blue/gold crest
    cv.hline(15, 17, 24, cv.c("blue", 4))
    cv.set_px(16, 23, cv.c("yellow", 5))
    cv.fill_ellipse(16, 29, 2.6, 2.8, cv.c("steel", 0))
    cv.fill_ellipse(16, 29, 1.8, 2.0, cv.c("steel", 5))
    cv.hline(15, 17, 30, cv.c("kuro", 0))

    # Right counter: Articulated steel gauntlets & chainmail coif (x=30..40, y=26..32)
    for gx in (31, 35):
        cv.fill_rect(gx, 28, 3, 4, cv.c("steel", 1))
        cv.fill_rect(gx + 1, 28, 1, 3, cv.c("steel", 5))
        cv.set_px(gx + 1, 27, cv.c("steel", 6))
        cv.set_px(gx, 29, cv.c("yellow", 4))
    # Stippled chainmail roll at right
    for my in range(26, 31):
        for mx in range(38, 41):
            cv.set_px(mx, my, cv.c("ibushi", 5 if (mx + my) % 2 == 0 else 2))

    # Front floor: Two heraldic kite shields leaning against counter (y=35..45)
    # Shield 1: Blue & gold geometric chevron (x=10..17, y=35..44)
    cv.ground_shadow(14, 44, 4.2, 1.6)
    cv.fill_poly([(10, 35), (17, 35), (17, 40), (13.5, 44), (10, 40)], cv.c("steel", 0))
    cv.fill_poly([(11, 36), (16, 36), (16, 39.5), (13.5, 43), (11, 39.5)], cv.c("blue", 3))
    cv.line(11, 39, 13, 37, cv.c("yellow", 4))
    cv.line(13, 37, 16, 39, cv.c("yellow", 4))
    cv.set_px(13, 37, cv.c("yellow", 5))

    # Shield 2: Coolwhite & crimson quartered heater shield (x=28..35, y=35..44)
    cv.ground_shadow(32, 44, 4.2, 1.6)
    cv.fill_poly([(28, 35), (35, 35), (35, 40), (31.5, 44), (28, 40)], cv.c("steel", 0))
    cv.fill_poly([(29, 36), (34, 36), (34, 39.5), (31.5, 43), (29, 39.5)], cv.c("coolwhite", 4))
    cv.vline(31, 36, 42, cv.c("red", 3))
    cv.hline(29, 34, 38, cv.c("red", 3))
    cv.set_px(31, 38, cv.c("yellow", 5))
    return cv


def make_04_stall_bakery(ramps: dict) -> Canvas:
    """4. bd-v8-out-stall-bakery-gold-awning (3x3 = 48x48)"""
    cv = Canvas(3, 3, ramps)
    draw_market_stall_base(
        cv,
        "yellow",
        "cream",
        trim_ramp="orange",
        wood_ramp="wood",
        counter_top_ramp="cedar",
    )

    # Hanging golden pretzel emblem & wheat bundle under awning (y=19..24)
    # Pretzel knot at x=15..19
    cv.stroke_ellipse(16, 22, 2, 1.5, cv.c("floorwood", 4))
    cv.stroke_ellipse(18, 22, 2, 1.5, cv.c("floorwood", 4))
    cv.set_px(17, 21, cv.c("yellow", 5))
    # Tied wheat sheaf at x=33
    cv.line(32, 20, 34, 24, cv.c("straw", 5))
    cv.line(34, 20, 32, 24, cv.c("straw", 4))
    cv.set_px(33, 22, cv.c("red", 3))

    # Clean cream baker's linen runner on counter top (x=7..40, y=27..32)
    cv.fill_rect(7, 27, 33, 5, cv.c("cream", 5))
    cv.hline(7, 39, 27, cv.c("cream", 3))

    # Left tray: Plump crusty golden boules & baguettes (x=8..18, y=26..32)
    for lx, ly in ((10, 28), (15, 28), (12, 30)):
        cv.fill_ellipse(lx, ly, 2.6, 1.8, cv.c("floorwood", 1))
        cv.fill_ellipse(lx, ly - 0.3, 2.0, 1.3, cv.c("orange", 4))
        cv.hline(lx - 1, lx, ly - 1, cv.c("yellow", 5))  # flour slash!

    # Center: Lattice berry pies & golden pretzels (x=19..30, y=26..32)
    # Pie 1 (crimson berry lattice)
    cv.fill_ellipse(22, 29, 3.0, 2.0, cv.c("cedar", 2))
    cv.fill_ellipse(22, 28.7, 2.3, 1.4, cv.c("red", 3))
    cv.line(20, 28, 24, 29, cv.c("cream", 5))
    cv.line(20, 29, 24, 28, cv.c("cream", 5))
    # Braided pretzels next to pie
    for px, py in ((28, 28), (27, 31)):
        cv.fill_ellipse(px, py, 2.1, 1.3, cv.c("floorwood", 3))
        cv.set_px(px - 1, py, cv.c("cedar", 1))
        cv.set_px(px + 1, py, cv.c("cedar", 1))
        cv.set_px(px, py - 1, cv.c("orange", 5))

    # Right: Honey jars with cloth bonnets (x=32..39, y=25..32)
    for jx, jy in ((34, 30), (38, 31), (36, 28)):
        cv.fill_rect(jx - 1, jy - 3, 3, 3, cv.c("yellow", 2))
        cv.fill_rect(jx - 1, jy - 3, 2, 2, cv.c("yellow", 4))
        cv.set_px(jx - 1, jy - 3, cv.c("yellow", 5))
        cv.hline(jx - 1, jx + 1, jy - 4, cv.c("cream", 6))
        cv.set_px(jx, jy - 4, cv.c("red", 3))  # red ribbon tie

    # Front-left: Overflowing wicker basket of tall French baguettes (x=5..14, y=33..45)
    cv.ground_shadow(9, 44, 4.8, 1.8)
    # Baguettes sticking diagonally up out of basket
    for bx, tilt in ((7, -1), (9, 0), (11, 1)):
        cv.line(bx, 39, bx + tilt, 32, cv.c("orange", 4), thick=2)
        cv.set_px(bx + tilt, 33, cv.c("yellow", 5))
        cv.set_px(bx + tilt, 35, cv.c("yellow", 5))
    cv.cylinder34(9, 38, 4, 2, 6, "cedar", rim_ramp="straw", seed=53)

    # Front-right: Tied burlap flour sack (x=35..43, y=35..45)
    cv.ground_shadow(39, 44, 4.5, 1.8)
    cv.fill_ellipse(39, 41, 4.0, 3.5, cv.c("straw", 1))
    cv.fill_ellipse(39, 41, 3.2, 2.7, cv.c("straw", 4))
    cv.fill_ellipse(38, 40, 2.0, 1.8, cv.c("cream", 5))
    cv.hline(38, 40, 37, cv.c("wood", 2))  # twine tie
    cv.hline(37, 41, 36, cv.c("straw", 5))  # sack ears
    return cv


def make_05_stall_fruits(ramps: dict) -> Canvas:
    """5. bd-v8-out-stall-fruits-green-awning (3x3 = 48x48)"""
    cv = Canvas(3, 3, ramps)
    draw_market_stall_base(
        cv,
        "green",
        "cream",
        wood_ramp="wood",
        counter_top_ramp="cedar",
        apron_style="slats",
    )

    # Hanging grape vines under valance
    for gx in (12, 24, 36):
        cv.hline(gx - 2, gx + 2, 20, cv.c("foliage", 4))
        cv.fill_poly([(gx - 1, 21), (gx + 1, 21), (gx, 24)], cv.c("pink", 2))
        cv.set_px(gx, 21, cv.c("pink", 4))

    # 4 slanted wooden produce crate bins across the 3/4 counter top (x=6..41, y=24..33)
    bin_xs = [(7, 14), (16, 23), (25, 32), (34, 40)]
    for x0, x1 in bin_xs:
        cv.fill_rect(x0 - 1, 25, x1 - x0 + 3, 8, cv.c("wood", 1))
        cv.fill_rect(x0, 26, x1 - x0 + 1, 6, cv.c("cedar", 2))

    # Bin 1 (7..14): Crisp crimson apples
    for ay in range(26, 32, 2):
        for ax in range(8, 15, 2):
            cv.fill_rect(ax, ay, 2, 2, cv.c("red", 3))
            cv.set_px(ax, ay, cv.c("red", 5))
            if (ax + ay) % 4 == 0:
                cv.set_px(ax + 1, ay - 1, cv.c("foliage", 5))

    # Bin 2 (16..23): Striped round green melons
    for mx, my in ((18, 28), (22, 28), (20, 30)):
        cv.fill_ellipse(mx, my, 2.3, 1.9, cv.c("foliage", 1))
        cv.fill_ellipse(mx, my, 1.7, 1.3, cv.c("foliage", 5))
        cv.vline(mx, my - 1, my + 1, cv.c("green", 2))
        cv.set_px(mx - 1, my - 1, cv.c("foliage", 6))

    # Bin 3 (25..32): Lush purple/magenta grape clusters
    for gy in range(26, 32):
        for gx in range(25, 33):
            n = h2d(gx, gy, 71) % 5
            col = cv.c("aka", 1) if n == 0 else (cv.c("pink", 2) if n < 3 else cv.c("pink", 4))
            cv.set_px(gx, gy, col)
    cv.hline(26, 28, 25, cv.c("foliage", 5))
    cv.hline(30, 31, 25, cv.c("foliage", 4))

    # Bin 4 (34..40): Golden pears & oranges
    for fy in range(26, 32, 2):
        for fx in range(34, 41, 2):
            cv.fill_rect(fx, fy, 2, 2, cv.c("orange", 4))
            cv.set_px(fx, fy, cv.c("yellow", 5))

    # Front-left floor: Ribbed orange pumpkins (x=5..17, y=36..45)
    cv.ground_shadow(11, 44, 6.0, 2.0)
    for px, py, rx, ry in ((9, 41, 3.6, 2.8), (15, 42, 3.0, 2.4)):
        cv.fill_ellipse(px, py, rx, ry, cv.c("orange", 1))
        cv.fill_ellipse(px, py, rx - 0.8, ry - 0.7, cv.c("orange", 4))
        cv.vline(int(px), int(py - ry + 1), int(py + ry - 1), cv.c("orange", 2))
        cv.set_px(int(px - 1), int(py - 1), cv.c("orange", 5))
        cv.vline(int(px), int(py - ry - 1), int(py - ry), cv.c("foliage", 3))

    # Front-right floor: Wooden apple/melon crate (x=33..43, y=36..45)
    cv.rect_shadow(33, 40, 10, 5)
    cv.box34(33, 37, 10, 3, 5, "cedar", seed=88, grain="wood")
    for ax in (35, 38, 40):
        cv.fill_rect(ax, 36, 2, 2, cv.c("red", 4))
        cv.set_px(ax, 36, cv.c("pink", 5))
    return cv


def make_06_stall_curios(ramps: dict) -> Canvas:
    """6. bd-v8-out-stall-curios-teal-awning (3x3 = 48x48)"""
    cv = Canvas(3, 3, ramps)
    draw_market_stall_base(
        cv,
        "teal",
        "cream",
        trim_ramp="yellow",
        wood_ramp="darkwood",
        counter_top_ramp="wood",
        apron_style="draped",
    )

    # Hanging brass astrolabe & bazaar lamp under awning (y=19..25)
    cv.stroke_ellipse(15, 22, 2, 2, cv.c("yellow", 4))
    cv.set_px(15, 22, cv.c("teal", 5))
    cv.fill_rect(32, 20, 3, 4, cv.c("yellow", 2))
    cv.fill_rect(33, 21, 1, 2, cv.c("orange", 5))

    # Ornate crimson & gold rug runner across counter top (x=7..40, y=27..32)
    cv.fill_rect(7, 27, 33, 5, cv.c("aka", 2))
    cv.hline(7, 39, 27, cv.c("yellow", 3))
    cv.hline(7, 39, 31, cv.c("yellow", 4))

    # 1) Brass spyglass on tripod (x=8..16, y=25..31)
    cv.line(9, 29, 16, 26, cv.c("yellow", 4), thick=2)
    cv.line(9, 30, 16, 27, cv.c("yellow", 1))
    cv.set_px(16, 26, cv.c("glass", 6))  # objective lens glint!
    cv.line(12, 28, 10, 31, cv.c("wood", 2))
    cv.line(12, 28, 14, 31, cv.c("wood", 2))

    # 2) Open ornate jewelry box sparkling with gems (x=18..24, y=26..31)
    cv.fill_rect(18, 26, 6, 3, cv.c("darkwood", 1))  # raised lid
    cv.hline(18, 23, 26, cv.c("yellow", 4))
    cv.fill_rect(18, 29, 6, 3, cv.c("darkwood", 0))
    cv.set_px(19, 29, cv.c("red", 5))
    cv.set_px(21, 29, cv.c("teal", 5))
    cv.set_px(22, 29, cv.c("yellow", 5))
    cv.set_px(20, 30, cv.c("pink", 5))

    # 3) Twin-bulb hourglass in brass frame (x=26..30, y=24..31)
    cv.hline(26, 30, 24, cv.c("yellow", 4))
    cv.hline(26, 30, 31, cv.c("yellow", 3))
    cv.vline(26, 24, 31, cv.c("yellow", 2))
    cv.vline(30, 24, 31, cv.c("yellow", 2))
    cv.fill_poly([(27, 25), (29, 25), (28, 28)], cv.c("glass", 5))
    cv.fill_poly([(28, 28), (27, 30), (29, 30)], cv.c("straw", 5))
    cv.set_px(27, 25, cv.c("white", 6))

    # 4) Golden ancient idol statuette (x=33..38, y=23..31)
    cv.fill_rect(34, 24, 4, 7, cv.c("yellow", 1))
    cv.fill_rect(34, 24, 3, 6, cv.c("yellow", 4))
    cv.hline(33, 38, 23, cv.c("yellow", 5))  # crown/headdress
    cv.set_px(35, 25, cv.c("green", 5))  # emerald eye
    cv.set_px(37, 25, cv.c("green", 4))
    cv.hline(34, 37, 30, cv.c("orange", 3))

    # Front-right floor: Barrel stuffed with rolled parchment maps (x=35..44, y=31..45)
    cv.ground_shadow(39, 44, 4.8, 1.8)
    cv.cylinder34(39, 36, 4, 2, 7, "wood", rim_ramp="cedar", liquid_ramp="darkwood", seed=61)
    cv.hline(35, 43, 39, cv.c("yellow", 3))
    # Rolled map scrolls protruding at angles
    for sx, tx, sy in ((37, 36, 30), (39, 40, 29), (41, 43, 31)):
        cv.line(sx, 36, tx, sy, cv.c("cream", 5), thick=2)
        cv.set_px(tx, sy, cv.c("cream", 2))  # scroll spiral end
        cv.set_px((sx + tx) // 2, (36 + sy) // 2, cv.c("red", 3))  # wax ribbon

    # Front-left floor: Brass-bound curio trunk (x=5..15, y=37..45)
    cv.ground_shadow(10, 44, 5.2, 1.6)
    cv.box34(5, 37, 10, 3, 5, "darkwood", seed=17, grain="wood")
    cv.vline(7, 37, 44, cv.c("yellow", 3))
    cv.vline(12, 37, 44, cv.c("yellow", 3))
    cv.set_px(10, 40, cv.c("yellow", 5))
    return cv


def make_07_covered_merchant_wagon(ramps: dict) -> Canvas:
    """7. bd-v8-out-covered-merchant-wagon (4x3 = 64x48)"""
    cv = Canvas(4, 3, ramps)

    # Grounded 2-tone contact shadow underneath entire caravan & wheels
    cv.fill_ellipse(30, 42, 26, 4.2, cv.c("pavement", 1))
    cv.fill_ellipse(29, 42, 22, 3.0, cv.c("pavement", 0))

    # Far-side wheels peeking slightly behind axle (dark depth cue)
    draw_spoked_wheel(cv, 22, 36, 5, wood_ramp="darkwood", spoke_ramp="wood", rim_ramp="asphalt")
    draw_spoked_wheel(cv, 47, 36, 4, wood_ramp="darkwood", spoke_ramp="wood", rim_ramp="asphalt")

    # Rear cargo rack & strapped barrels (x=3..12, y=22..35)
    cv.line(4, 34, 12, 34, cv.c("wood", 1), thick=2)
    cv.cylinder34(7, 24, 4, 2, 9, "cedar", rim_ramp="straw", seed=23)
    cv.hline(3, 11, 27, cv.c("steel", 2))
    cv.hline(3, 11, 31, cv.c("steel", 2))
    cv.line(4, 24, 11, 33, cv.c("straw", 4))  # diagonal lashing rope

    # Undercarriage axle beam
    cv.fill_rect(14, 34, 35, 3, cv.c("darkwood", 1))

    # Oak wagon plank bed (x=11..52, y=26..35) + driver bench & hitch shafts on right
    cv.box34(11, 26, 41, 3, 7, "wood", seed=31, grain="wood")
    # Horizontal plank groove & vertical iron side-straps along wagon bed
    cv.hline(12, 50, 31, cv.c("wood", 1))
    for ix in (15, 24, 33, 42, 49):
        cv.vline(ix, 28, 34, cv.c("steel", 2))
        cv.set_px(ix, 29, cv.c("steel", 4))

    # Front driver bench & footboard (x=48..57, y=20..33)
    cv.box34(48, 21, 7, 3, 6, "cedar", seed=9, grain="wood")
    cv.fill_rect(53, 28, 5, 3, cv.c("wood", 3))
    cv.hline(53, 57, 30, cv.c("wood", 0))
    # Twin wooden draft poles sloping down-right (x=55..62, y=31..36)
    cv.line(55, 31, 61, 34, cv.c("wood", 2))
    cv.line(55, 33, 62, 36, cv.c("cedar", 4))
    cv.vline(61, 33, 36, cv.c("steel", 3))

    # Ribbed cream canvas hoop-top (x=12..49, y=5..27) — authentic 3/4 barrel vault!
    # Rear dark interior arch peek at left (x=11..17, y=10..26) showing cargo crates inside
    for y in range(9, 27):
        arch_dx = int(round(3.0 * math.sqrt(max(0.0, 1.0 - ((y - 18) / 10.0) ** 2))))
        cv.hline(12 - arch_dx // 2, 16, y, cv.c("darkwood", 0 if y < 13 else 1))
    # Tiny crate & sack peeking inside rear canvas opening
    cv.fill_rect(12, 20, 4, 6, cv.c("cedar", 3))
    cv.hline(12, 15, 20, cv.c("cedar", 5))
    cv.fill_ellipse(15, 23, 2, 2.5, cv.c("straw", 4))

    # Main 3/4 arched canvas body (x=14..49): top sunlit crown y=5..14, curved front wall y=15..26
    hoop_xs = (15, 23, 31, 39, 47)
    for x in range(14, 49):
        # Slight arch crown taper at ends
        end_drop = 1 if x in (14, 48) else 0
        y_top = 5 + end_drop
        y_bot = 26
        is_rib = any(abs(x - hx) == 0 for hx in hoop_xs)
        is_rib_hi = any(x - hx == 1 for hx in hoop_xs)
        for y in range(y_top, y_bot + 1):
            v = (y - 5) / 21.0  # 0.0 crown .. 1.0 bottom edge
            if y == y_top or y == y_bot or x == 14 or x == 48:
                col = cv.c("cream", 0)
            elif is_rib:
                # Wooden/canvas hoop rib seam
                col = cv.c("cream", 2 if v < 0.55 else 1)
            else:
                if v < 0.22:
                    idx = 6 if not is_rib_hi else 6
                elif v < 0.48:
                    idx = 5
                elif v < 0.76:
                    idx = 4
                else:
                    idx = 3
                if is_rib_hi and idx < 6:
                    idx += 1
                col = cv.c("cream", idx)
            cv.set_px(x, y, col)

    # Rope tie-downzigzags along bottom edge of canvas (y=25..27)
    for hx in hoop_xs:
        cv.vline(hx, 25, 28, cv.c("straw", 3))
        cv.set_px(hx, 28, cv.c("steel", 4))

    # Warm glowing oil lantern hanging from front hoop post (x=50..54, y=13..20)
    cv.hline(48, 52, 13, cv.c("steel", 1))
    cv.vline(52, 13, 15, cv.c("steel", 2))
    cv.hline(51, 53, 15, cv.c("steel", 1))
    cv.fill_rect(51, 16, 3, 3, cv.c("orange", 4))
    cv.set_px(52, 17, cv.c("yellow", 5))
    cv.hline(51, 53, 19, cv.c("steel", 0))

    # Near-side spoked oak wheels (rear r=7, front r=6)
    draw_spoked_wheel(cv, 19, 36, 7, wood_ramp="wood", spoke_ramp="cedar", rim_ramp="steel")
    draw_spoked_wheel(cv, 44, 37, 6, wood_ramp="wood", spoke_ramp="cedar", rim_ramp="steel")
    return cv


def make_08_armored_treasury_carriage(ramps: dict) -> Canvas:
    """8. bd-v8-out-armored-treasury-carriage (4x3 = 64x48)"""
    cv = Canvas(4, 3, ramps)

    # Grounded contact shadow
    cv.fill_ellipse(31, 42, 26, 4.2, cv.c("pavement", 1))
    cv.fill_ellipse(30, 42, 22, 3.0, cv.c("pavement", 0))

    # Far-side wheels peeking
    draw_spoked_wheel(cv, 21, 36, 5, wood_ramp="darkwood", spoke_ramp="red", rim_ramp="asphalt")
    draw_spoked_wheel(cv, 48, 36, 4, wood_ramp="darkwood", spoke_ramp="red", rim_ramp="asphalt")

    # Rear armored iron strongbox vault attached at back (x=5..13, y=20..33)
    cv.box34(5, 20, 8, 4, 9, "steel", seed=19, grain="metal")
    cv.vline(8, 24, 31, cv.c("yellow", 3))
    cv.set_px(8, 27, cv.c("yellow", 5))  # brass padlock

    # Heavy iron chassis beam
    cv.fill_rect(12, 34, 40, 3, cv.c("steel", 0))
    cv.hline(14, 50, 35, cv.c("steel", 2))

    # Main Armored Coach Cabin (x=12..48, 3/4 roof plane y=10..17, armored front wall y=18..34)
    cv.box34(12, 10, 36, 8, 17, "darkwood", seed=43, grain="wood")

    # Heavy riveted steel armor trim framing roof & cabin corners
    cv.hline(12, 47, 10, cv.c("steel", 2))
    cv.hline(12, 47, 17, cv.c("steel", 4))
    cv.hline(12, 47, 18, cv.c("steel", 1))
    cv.hline(12, 47, 34, cv.c("steel", 1))
    for vx in (12, 13, 25, 39, 46, 47):
        cv.vline(vx, 18, 34, cv.c("steel", 2 if vx in (13, 25, 39, 46) else 0))
    # Rivet studs along top & bottom armor bands
    for rx in range(15, 46, 4):
        cv.set_px(rx, 19, cv.c("steel", 5))
        cv.set_px(rx, 33, cv.c("steel", 4))

    # Roof luggage rail (y=6..12) + strapped royal trunk & iron chest on 3/4 roof!
    # Back rail
    cv.hline(14, 45, 7, cv.c("steel", 3))
    for rpx in range(14, 46, 6):
        cv.vline(rpx, 7, 10, cv.c("steel", 1))
        cv.set_px(rpx, 7, cv.c("yellow", 4))
    # Royal blue trunk & iron strongbox on roof (y=7..14)
    cv.box34(17, 8, 11, 3, 4, "navy", seed=5, grain="wood")
    cv.vline(20, 8, 14, cv.c("yellow", 4))
    cv.vline(24, 8, 14, cv.c("yellow", 4))
    cv.box34(30, 8, 10, 3, 4, "steel", seed=12, grain="metal")
    cv.set_px(35, 12, cv.c("yellow", 5))
    # Front roof rail overlapping bottom of luggage
    cv.hline(14, 45, 14, cv.c("steel", 4))
    for rpx in range(14, 46, 6):
        cv.vline(rpx, 14, 16, cv.c("steel", 2))

    # Left & Right Barred Treasury Windows
    for wx0, wx1 in ((15, 23), (41, 45)):
        cv.fill_rect(wx0, 20, wx1 - wx0 + 1, 7, cv.c("kuro", 0))
        cv.fill_rect(wx0 + 1, 21, wx1 - wx0 - 1, 5, cv.c("glass", 1))
        for bx in range(wx0 + 1, wx1, 2):
            cv.vline(bx, 20, 26, cv.c("steel", 4))
            cv.set_px(bx, 21, cv.c("steel", 6))
        cv.hline(wx0, wx1, 20, cv.c("steel", 2))
        cv.hline(wx0, wx1, 26, cv.c("steel", 3))

    # Center Gilded Crest Door (x=27..38, y=19..33)
    cv.fill_rect(27, 19, 11, 15, cv.c("navy", 1))
    cv.fill_rect(28, 20, 9, 13, cv.c("navy", 2))
    cv.hline(27, 37, 19, cv.c("yellow", 3))
    cv.vline(27, 19, 33, cv.c("yellow", 2))
    cv.vline(37, 19, 33, cv.c("yellow", 2))
    # Golden royal shield/sunburst emblem in center of door (pure geometric crest, zero text)
    cv.fill_poly([(30, 22), (35, 22), (35, 26), (32.5, 29), (30, 26)], cv.c("yellow", 4))
    cv.hline(31, 34, 21, cv.c("yellow", 5))  # crown points
    cv.set_px(31, 20, cv.c("yellow", 5))
    cv.set_px(33, 20, cv.c("yellow", 5))
    cv.set_px(32, 24, cv.c("red", 4))  # ruby center jewel
    cv.set_px(35, 27, cv.c("yellow", 5))  # brass door handle

    # Front Armored Coachman Seat & Brass Lamp (x=48..57, y=18..34)
    cv.box34(48, 22, 8, 3, 9, "steel", seed=27, grain="metal")
    # Velvet seat cushion
    cv.fill_rect(48, 19, 6, 3, cv.c("red", 3))
    cv.hline(48, 53, 19, cv.c("red", 4))
    # Brass coach lamp at (49, 14..18)
    cv.fill_rect(49, 14, 3, 4, cv.c("yellow", 3))
    cv.set_px(50, 15, cv.c("yellow", 5))
    cv.set_px(50, 16, cv.c("orange", 5))
    # Iron-bound draft shaft on right
    cv.line(55, 31, 62, 35, cv.c("steel", 3), thick=2)
    cv.line(55, 32, 62, 36, cv.c("steel", 0))

    # Large iron-rimmed wheels with crimson spokes & gilded hubs
    draw_spoked_wheel(cv, 18, 36, 7, wood_ramp="red", spoke_ramp="red", rim_ramp="steel", hub_glint_ramp="yellow")
    draw_spoked_wheel(cv, 45, 37, 6, wood_ramp="red", spoke_ramp="red", rim_ramp="steel", hub_glint_ramp="yellow")
    return cv


def make_09_hay_timber_oxcart(ramps: dict) -> Canvas:
    """9. bd-v8-out-hay-timber-oxcart (3x2 = 48x32)"""
    cv = Canvas(3, 2, ramps)

    cv.fill_ellipse(23, 27, 19, 3.2, cv.c("pavement", 1))
    cv.fill_ellipse(22, 27, 15, 2.2, cv.c("pavement", 0))

    # Far wheel peeking
    draw_spoked_wheel(cv, 26, 21, 5, wood_ramp="darkwood", spoke_ramp="wood", rim_ramp="asphalt")

    # Twin wooden ox-shafts & crossbar yoke sloping forward-right (x=34..46, y=18..26)
    cv.line(34, 19, 44, 23, cv.c("wood", 2))
    cv.line(34, 21, 45, 26, cv.c("cedar", 4))
    cv.line(42, 21, 46, 25, cv.c("wood", 4), thick=2)
    cv.set_px(45, 24, cv.c("steel", 4))

    # Slatted rustic timber cart bed (x=6..36, y=17..23)
    cv.box34(6, 17, 30, 2, 5, "wood", seed=15, grain="wood")
    for sx in range(8, 35, 4):
        cv.vline(sx, 16, 22, cv.c("cedar", 3))

    # Lower cargo layer: 4 sawn cedar timber logs laid lengthwise (x=5..35, y=11..18)
    for ly, lx in ((12, 6), (15, 5), (14, 9)):
        # Cylindrical bark body extending right
        cv.fill_rect(lx + 2, ly - 2, 27, 4, cv.c("wood", 2))
        cv.hline(lx + 2, lx + 28, ly - 2, cv.c("cedar", 3))
        cv.hline(lx + 2, lx + 28, ly + 1, cv.c("wood", 0))
    # Crisp circular cut wood ends on left showing cedar tree rings!
    for cx, cy in ((7, 12), (6, 16), (11, 15), (9, 12)):
        cv.fill_ellipse(cx, cy, 2.3, 2.3, cv.c("wood", 0))
        cv.fill_ellipse(cx, cy, 1.6, 1.6, cv.c("cedar", 5))
        cv.set_px(cx, cy, cv.c("cedar", 3))
        cv.set_px(cx - 1, cy - 1, cv.c("cream", 5))

    # Upper cargo layer: Piled golden straw bales (x=8..33, y=3..12) with 3/4 lit top planes
    bales = [(8, 6, 12, 3, 4), (20, 6, 13, 3, 4), (13, 3, 13, 3, 4)]
    for bx, by, bw, bth, bfh in bales:
        cv.box34(bx, by, bw, bth, bfh, "straw", seed=bx + by, grain="wood")
        # Crisp golden straw stalk texture & sunny highlights
        for sx in range(bx + 1, bx + bw - 1, 2):
            cv.set_px(sx, by + 1, cv.c("yellow", 5 if sx % 4 == 1 else 4))
            cv.set_px(sx, by + bth + 1, cv.c("yellow", 3))
        # Twine bands around each bale
        cv.vline(bx + 3, by, by + bth + bfh - 1, cv.c("soil", 2))
        cv.vline(bx + bw - 4, by, by + bth + bfh - 1, cv.c("soil", 2))

    # Criss-cross cargo lashing ropes over logs & hay down to cart bed
    cv.line(12, 4, 16, 19, cv.c("soil", 1))
    cv.line(13, 4, 17, 19, cv.c("cedar", 5))
    cv.line(28, 5, 25, 19, cv.c("soil", 1))
    cv.line(27, 5, 24, 19, cv.c("cedar", 5))
    cv.line(15, 9, 26, 16, cv.c("cedar", 4))

    # Large central rustic spoked wooden wheel (cx=21, cy=23, r=6)
    draw_spoked_wheel(cv, 21, 23, 6, wood_ramp="wood", spoke_ramp="cedar", rim_ramp="steel")
    return cv


def make_10_stable_hitching_trough(ramps: dict) -> Canvas:
    """10. bd-v8-out-stable-hitching-trough (3x2 = 48x32)"""
    cv = Canvas(3, 2, ramps)

    # Grounded shadows under rail posts & water trough
    cv.ground_shadow(8, 25, 4.5, 1.8)
    cv.rect_shadow(17, 21, 27, 7)

    # Timber hitching rail posts & top crossbar (x=4..31, y=5..25)
    for px in (6, 28):
        cv.box34(px, 6, 4, 2, 17, "wood", seed=px, grain="wood")
    # Heavy horizontal tie-beam across posts (x=4..32, y=8..11)
    cv.box34(4, 8, 29, 2, 2, "cedar", seed=21, grain="wood")

    # Hanging iron hitching rings & coiled lead rope
    for rx in (10, 25):
        cv.stroke_ellipse(rx, 13, 1.5, 1.5, cv.c("steel", 4))
        cv.set_px(rx, 11, cv.c("steel", 1))
    cv.vline(25, 14, 18, cv.c("straw", 4))
    cv.set_px(26, 17, cv.c("straw", 3))

    # Resting leather saddle & crimson saddle blanket draped on rail (x=11..19, y=6..16)
    # Crimson blanket peeking beneath
    cv.fill_rect(11, 8, 9, 6, cv.c("red", 2))
    cv.hline(11, 19, 13, cv.c("yellow", 4))
    # Rich brown leather saddle seat, pommel & cantle
    cv.fill_poly([(12, 7), (19, 7), (18, 12), (12, 12)], cv.c("cha", 4))
    cv.hline(13, 17, 8, cv.c("cha", 6))  # sunlit seat curve
    cv.fill_rect(12, 6, 2, 3, cv.c("cha", 5))  # pommel
    cv.fill_rect(18, 6, 2, 3, cv.c("cha", 3))  # cantle
    cv.vline(15, 11, 15, cv.c("cha", 2))  # stirrup strap
    cv.stroke_ellipse(15, 16, 1.2, 1.2, cv.c("yellow", 4))  # brass stirrup!

    # Elevated wooden hay rack mounted on right post (x=20..32, y=3..11)
    cv.fill_poly([(20, 4), (32, 4), (30, 9), (22, 9)], cv.c("straw", 4))
    for hx in range(21, 32, 2):
        cv.set_px(hx, 4, cv.c("yellow", 5))
        cv.set_px(hx, 5, cv.c("straw", 5))
    # Wooden rack slats over hay
    cv.hline(20, 32, 4, cv.c("wood", 2))
    cv.hline(21, 31, 9, cv.c("wood", 1))
    for sx in range(21, 32, 3):
        cv.line(sx, 4, sx + 1, 9, cv.c("wood", 3))

    # Foreground Stone-and-Wood Water Trough (x=17..44, y=14..27) with wide 3/4 water top!
    cv.box34(17, 14, 27, 6, 7, "stone", seed=37, grain="stone")
    # Timber corner reinforcement straps on trough
    for bx in (17, 42):
        cv.fill_rect(bx, 14, 2, 13, cv.c("wood", 2))
        cv.set_px(bx, 14, cv.c("cedar", 4))
    # Crystal-clear recessed water surface inside 3/4 top plane (x=19..41, y=15..18)
    cv.fill_rect(19, 15, 23, 4, cv.c("glass", 3))
    cv.hline(19, 41, 15, cv.c("glass", 1))  # inner trough wall shadow on water
    cv.fill_rect(20, 16, 21, 2, cv.c("teal", 4))
    # Crisp specular water ripples
    cv.hline(22, 27, 16, cv.c("glass", 6))
    cv.hline(31, 35, 17, cv.c("glass", 6))
    cv.hline(25, 29, 18, cv.c("glass", 5))
    return cv


def make_11_outdoor_smithy_anvil_shed(ramps: dict) -> Canvas:
    """11. bd-v8-out-outdoor-smithy-anvil-shed (3x2 = 48x32)"""
    cv = Canvas(3, 2, ramps)

    # Grounded 3/4 cobblestone work pad (x=3..45, y=16..29)
    cv.rect_shadow(3, 18, 42, 11)
    cv.box34(3, 16, 41, 10, 3, "flagstone", seed=64, grain="stone", bevel=True)
    # Individual rounded cobble highlights on top plane
    for cy in range(18, 25, 3):
        for cx in range(6 + (cy % 2) * 2, 41, 5):
            cv.hline(cx, cx + 2, cy, cv.c("stone", 5))
            cv.set_px(cx + 3, cy + 1, cv.c("flagstone", 1))

    # 1) Left: Compact glowing charcoal brazier / forge hearth (x=5..16, y=6..24)
    cv.box34(5, 11, 12, 5, 8, "stone", seed=11, grain="stone")
    cv.hline(5, 16, 11, cv.c("kuro", 2))
    # Bed of dark coals + glowing orange/yellow embers & flame!
    cv.fill_rect(7, 11, 8, 4, cv.c("kuro", 0))
    for ex, ey, col_r, col_i in (
        (8, 13, "red", 4),
        (10, 14, "orange", 5),
        (12, 13, "yellow", 5),
        (14, 12, "red", 4),
        (9, 12, "orange", 4),
    ):
        cv.set_px(ex, ey, cv.c(col_r, col_i))
    cv.flame(11, 13, 6, outer_ramp="orange", core_ramp="yellow")
    # Arched firebox opening on front of stone hearth
    cv.fill_rect(9, 20, 4, 4, cv.c("kuro", 0))
    cv.hline(10, 11, 22, cv.c("orange", 4))

    # 2) Back-right: Wooden hammer & tongs rack (x=27..37, y=3..18)
    cv.vline(28, 4, 17, cv.c("wood", 2))
    cv.vline(36, 4, 17, cv.c("wood", 2))
    cv.hline(27, 37, 5, cv.c("cedar", 4))
    cv.hline(27, 37, 6, cv.c("wood", 0))
    # Hanging smith's hammers & tongs
    cv.vline(30, 6, 12, cv.c("cedar", 4))
    cv.hline(29, 31, 6, cv.c("steel", 5))
    cv.vline(33, 6, 13, cv.c("steel", 3))
    cv.set_px(32, 13, cv.c("steel", 4))
    cv.set_px(34, 13, cv.c("steel", 4))

    # 3) Center: Oak stump + Steel Horn Anvil (x=18..31, y=10..26)
    cv.ground_shadow(24, 25, 5.5, 1.8)
    # Round oak stump
    cv.cylinder34(24, 18, 4, 2, 6, "wood", rim_ramp="cedar", seed=77)
    # Heavy steel anvil base & waist
    cv.fill_rect(21, 16, 7, 3, cv.c("steel", 1))
    cv.hline(22, 27, 17, cv.c("steel", 3))
    cv.fill_rect(22, 14, 5, 2, cv.c("steel", 2))
    # Anvil 3/4 top face + pointed horn on left (x=17..30, y=11..14)
    cv.fill_poly([(17, 13), (21, 11), (30, 11), (30, 14), (21, 14)], cv.c("steel", 0))
    cv.fill_poly([(18, 13), (21, 12), (29, 12), (29, 13), (21, 13)], cv.c("steel", 5))
    cv.hline(22, 28, 12, cv.c("steel", 6))  # mirror-bright anvil face
    # Red-hot iron bar resting on anvil + small hammer handle
    cv.hline(23, 26, 12, cv.c("orange", 5))
    cv.set_px(24, 12, cv.c("yellow", 5))

    # 4) Right: Water quench barrel (x=35..44, y=13..26)
    cv.ground_shadow(39, 25, 4.5, 1.8)
    cv.cylinder34(39, 15, 4, 2, 8, "wood", rim_ramp="cedar", liquid_ramp="glass", seed=92)
    cv.hline(35, 43, 18, cv.c("steel", 2))
    cv.hline(36, 42, 18, cv.c("steel", 4))
    cv.hline(35, 43, 21, cv.c("steel", 1))
    return cv


def make_12_alchemist_herb_cart(ramps: dict) -> Canvas:
    """12. bd-v8-out-alchemist-herb-cart (2x2 = 32x32)"""
    cv = Canvas(2, 2, ramps)

    cv.fill_ellipse(16, 26, 11, 2.8, cv.c("pavement", 1))
    cv.fill_ellipse(15, 26, 8.5, 1.8, cv.c("pavement", 0))

    # Far wheel peek
    draw_spoked_wheel(cv, 16, 22, 4, wood_ramp="darkwood", spoke_ramp="wood", rim_ramp="asphalt")

    # Push-handle on left & support leg on right
    cv.line(2, 14, 7, 16, cv.c("wood", 1), thick=2)
    cv.line(2, 14, 7, 16, cv.c("cedar", 4))
    cv.set_px(2, 14, cv.c("wood", 0))
    cv.vline(22, 21, 26, cv.c("wood", 0))
    cv.vline(21, 21, 26, cv.c("wood", 3))

    # Tall arched sign post at right rear suspending brass mortar-and-pestle icon (x=23..30, y=2..16)
    cv.vline(24, 3, 15, cv.c("wood", 4))
    cv.vline(25, 3, 15, cv.c("wood", 0))
    cv.hline(24, 30, 2, cv.c("wood", 0))
    cv.hline(24, 30, 3, cv.c("cedar", 4))
    cv.set_px(30, 3, cv.c("wood", 0))
    cv.set_px(28, 4, cv.c("steel", 1))
    # Hanging brass mortar & pestle emblem with crisp dark contour (x=26..30, y=5..10)
    cv.set_px(29, 5, cv.c("yellow", 1))
    cv.set_px(28, 6, cv.c("yellow", 5))
    cv.set_px(29, 6, cv.c("yellow", 1))
    cv.fill_rect(26, 7, 5, 4, cv.c("yellow", 0))
    cv.fill_rect(27, 7, 3, 3, cv.c("yellow", 4))
    cv.set_px(27, 7, cv.c("yellow", 5))
    cv.hline(27, 29, 10, cv.c("yellow", 0))
    cv.set_px(26, 10, TRANSPARENT)
    cv.set_px(30, 10, TRANSPARENT)

    # Wooden pushcart tray (x=6..25, y=14..22) + dark interior bed backing
    cv.fill_rect(7, 11, 17, 5, cv.c("darkwood", 1))
    cv.box34(6, 14, 19, 3, 5, "wood", seed=51, grain="wood")
    cv.hline(7, 23, 19, cv.c("cedar", 3))

    # Left cargo: Potted medicinal herbs in terracotta pots (x=7..15, y=5..15)
    cv.cylinder34(10, 12, 3, 1, 3, "brick", rim_ramp="rooftile", seed=14)
    cv.fill_rect(9, 8, 4, 3, cv.c("foliage", 3))
    for lx, ly, ri in ((8, 9, 2), (10, 7, 5), (12, 9, 4), (9, 10, 3), (11, 10, 4)):
        cv.fill_rect(lx, ly, 2, 2, cv.c("foliage", ri))
    cv.set_px(8, 8, cv.c("foliage", 1))
    cv.set_px(10, 6, cv.c("foliage", 1))
    cv.set_px(9, 8, cv.c("pink", 5))
    cv.set_px(12, 8, cv.c("pink", 4))

    # Pot 2 (back-center silver-teal moonleaf)
    cv.fill_rect(13, 10, 3, 3, cv.c("brick", 3))
    cv.fill_poly([(14, 5), (12, 9), (16, 9)], cv.c("teal", 2))
    cv.vline(14, 6, 9, cv.c("teal", 5))
    cv.set_px(13, 8, cv.c("teal", 4))

    # Right cargo: Slatted potion crate with glowing blue & red flasks (x=15..24, y=8..16)
    cv.fill_rect(15, 11, 9, 5, cv.c("cedar", 1))
    draw_potion_flask(cv, 17, 14, "blue", tall=False)
    draw_potion_flask(cv, 21, 14, "red", tall=True)
    # Front wooden slat of crate overlapping lower belly of flasks!
    cv.hline(15, 23, 13, cv.c("cedar", 5))
    cv.hline(15, 23, 14, cv.c("cedar", 3))
    cv.vline(15, 11, 15, cv.c("wood", 0))
    cv.vline(23, 11, 15, cv.c("wood", 0))

    # Near-side spoked cart wheel (cx=13, cy=23, r=4)
    draw_spoked_wheel(cv, 13, 23, 4, wood_ramp="wood", spoke_ramp="cedar", rim_ramp="steel")
    return cv


def make_13_wine_press_oak_vat(ramps: dict) -> Canvas:
    """13. bd-v8-out-wine-press-oak-vat (2x2 = 32x32)"""
    cv = Canvas(2, 2, ramps)

    # Grounded shadows for press base & catch tub
    cv.ground_shadow(13, 26, 9.0, 2.8)
    cv.ground_shadow(26, 27, 4.2, 1.8)

    # Stone/oak press catch base & juice spout (x=5..24, y=21..27)
    cv.box34(5, 21, 17, 3, 4, "stone", seed=25, grain="stone")

    # Slatted oak basket press cylinder (cx=13, y=12..22, rx=6)
    # First fill purple grape mash inside
    cv.fill_rect(8, 13, 11, 9, cv.c("aka", 1))
    for gy in range(13, 22):
        for gx in range(8, 19):
            if (gx + gy) % 2 == 0:
                cv.set_px(gx, gy, cv.c("pink", 2))
            elif (gx * 3 + gy) % 5 == 0:
                cv.set_px(gx, gy, cv.c("pink", 4))

    # Vertical oak staves around basket with 1px gaps letting purple grape mash peek through!
    for sx in (7, 9, 11, 13, 15, 17, 19):
        u = (sx - 13) / 6.0
        w_idx = 5 if u < -0.2 else (4 if u < 0.3 else 2)
        if sx in (7, 19):
            w_idx = 0
        cv.vline(sx, 13, 21, cv.c("cedar", w_idx))
    # Iron hoops binding basket top & bottom
    cv.hline(7, 19, 14, cv.c("steel", 3))
    cv.hline(7, 19, 20, cv.c("steel", 2))

    # 3/4 Top rim of basket brimming with purple grapes & wooden pressing disc (cx=13, y=12)
    cv.fill_ellipse(13, 12, 6.2, 2.5, cv.c("wood", 0))
    cv.fill_ellipse(13, 12, 5.2, 1.8, cv.c("pink", 2))
    cv.set_px(9, 12, cv.c("pink", 4))
    cv.set_px(17, 12, cv.c("aka", 3))
    # Heavy oak pressing disc sitting on mash
    cv.fill_ellipse(13, 12, 3.8, 1.3, cv.c("cedar", 4))
    cv.hline(11, 15, 12, cv.c("cedar", 5))

    # Twin upright oak frame posts & heavy 3/4 crossbeam (x=4..22, y=4..25)
    for px in (5, 20):
        cv.fill_rect(px, 5, 2, 20, cv.c("wood", 0))
        cv.vline(px, 6, 24, cv.c("wood", 4))
    # Central threaded screw rod (x=12..14, y=2..12)
    for sy in range(2, 13):
        cv.set_px(12, sy, cv.c("steel", 4 if sy % 2 == 0 else 2))
        cv.set_px(13, sy, cv.c("steel", 5 if sy % 2 == 0 else 3))
        cv.set_px(14, sy, cv.c("steel", 1))
    # T-bar screw handle at very top (x=9..17, y=2..3)
    cv.hline(9, 17, 2, cv.c("cedar", 5))
    cv.hline(9, 17, 3, cv.c("wood", 1))
    # Heavy horizontal oak crossbeam (x=4..23, y=5..8) overlapping posts & screw
    cv.box34(4, 5, 19, 2, 2, "wood", seed=8, grain="wood")
    cv.fill_rect(12, 5, 3, 4, cv.c("steel", 2))  # iron screw collar nut
    cv.set_px(13, 6, cv.c("steel", 5))

    # Spout pouring crimson-purple grape juice into wooden tub at bottom-right (x=21..30, y=21..28)
    cv.hline(21, 24, 22, cv.c("wood", 3))
    cv.hline(21, 24, 23, cv.c("aka", 2))
    # Receiving tub with rich purple wine liquid
    cv.cylinder34(26, 24, 4, 2, 4, "wood", rim_ramp="cedar", liquid_ramp="pink", seed=33)
    # Pouring juice stream hitting wine surface!
    cv.vline(24, 22, 24, cv.c("aka", 3))
    cv.set_px(25, 24, cv.c("pink", 5))
    return cv


def make_14_fishmonger_ice_stall(ramps: dict) -> Canvas:
    """14. bd-v8-out-fishmonger-ice-stall (3x2 = 48x32)"""
    cv = Canvas(3, 2, ramps)

    cv.rect_shadow(4, 22, 33, 7)
    cv.ground_shadow(40, 26, 5.0, 2.0)

    # Sturdy timber legs & lower crate shelf under slanted fish table (x=4..36, y=18..28)
    cv.fill_rect(6, 22, 28, 3, cv.c("darkwood", 2))
    for lx in (5, 33):
        cv.fill_rect(lx, 18, 3, 10, cv.c("wood", 0))
        cv.vline(lx + 1, 19, 27, cv.c("wood", 4))

    # Wide 3/4 Slanted Crushed-Ice Market Tray (x=4..36, y=8..21)
    cv.box34(4, 8, 33, 10, 4, "wood", seed=47, grain="wood")
    # Fill tray interior (x=6..34, y=9..16) with glistening crushed ice!
    for iy in range(9, 17):
        for ix in range(6, 35):
            n = h2d(ix, iy, 109) % 7
            if n == 0:
                col = cv.c("white", 6)
            elif n < 3:
                col = cv.c("glass", 6)
            elif n < 5:
                col = cv.c("coolwhite", 4)
            else:
                col = cv.c("glass", 5)
            cv.set_px(ix, iy, col)

    # 1) Left on ice: Two sleek silver mackerel/seafish with crisp dark backs (x=7..16, y=10..16)
    for fx, fy in ((7, 11), (11, 13)):
        cv.fill_poly([(fx, fy + 2), (fx + 4, fy - 1), (fx + 6, fy), (fx + 2, fy + 3)], cv.c("tile", 1))
        cv.line(fx + 1, fy + 2, fx + 5, fy, cv.c("steel", 6))
        cv.line(fx + 1, fy + 1, fx + 4, fy - 1, cv.c("tile", 3))
        cv.set_px(fx + 5, fy, cv.c("kuro", 0))  # eye
        cv.set_px(fx - 1, fy + 2, cv.c("tile", 2))  # forked tail
        cv.set_px(fx, fy + 3, cv.c("tile", 2))

    # 2) Center on ice: Marbled orange-pink salmon fillet cut (x=18..25, y=10..15)
    cv.fill_poly([(18, 13), (22, 10), (25, 12), (21, 15)], cv.c("red", 1))
    cv.fill_poly([(19, 13), (22, 11), (24, 12), (21, 14)], cv.c("orange", 4))
    cv.set_px(20, 13, cv.c("white", 6))  # salmon marbling
    cv.set_px(22, 12, cv.c("white", 6))
    cv.set_px(21, 12, cv.c("pink", 4))

    # 3) Right on ice: Plump crimson red snapper (x=26..34, y=11..16)
    cv.fill_ellipse(30, 13, 3.2, 2.1, cv.c("red", 1))
    cv.fill_ellipse(30, 13, 2.4, 1.4, cv.c("red", 4))
    cv.hline(29, 31, 12, cv.c("pink", 5))
    cv.set_px(32, 13, cv.c("yellow", 5))  # golden snapper eye
    cv.fill_poly([(26, 13), (25, 11), (25, 15)], cv.c("red", 3))  # tail fin

    # Right side: Timber scale gallows post + Hanging Brass Scale (x=36..46, y=3..27)
    cv.vline(38, 3, 25, cv.c("wood", 3))
    cv.vline(39, 3, 25, cv.c("wood", 0))
    cv.hline(36, 45, 3, cv.c("wood", 0))
    cv.hline(36, 45, 4, cv.c("cedar", 4))
    cv.hline(36, 45, 5, cv.c("wood", 1))
    # Hanging brass pan scale with dark iron chains & contoured brass dish (x=40..46, y=6..15)
    cv.vline(43, 5, 8, cv.c("steel", 1))
    cv.hline(41, 45, 8, cv.c("yellow", 1))
    cv.hline(42, 44, 7, cv.c("yellow", 4))
    cv.line(41, 9, 40, 12, cv.c("steel", 1))
    cv.line(45, 9, 46, 12, cv.c("steel", 1))
    cv.hline(40, 46, 13, cv.c("yellow", 4))
    cv.hline(41, 45, 13, cv.c("yellow", 5))
    cv.hline(40, 46, 14, cv.c("yellow", 0))

    # Bottom-right: Wicker lobster basket with crimson lobster claws! (x=36..45, y=18..28)
    cv.cylinder34(40, 20, 4, 2, 6, "cedar", rim_ramp="straw", liquid_ramp="darkwood", seed=66)
    # Bright red lobster body & twin claws emerging from basket
    cv.fill_ellipse(40, 19, 2.5, 1.5, cv.c("red", 2))
    cv.set_px(40, 18, cv.c("red", 5))
    cv.fill_rect(37, 16, 2, 2, cv.c("red", 3))  # left claw
    cv.fill_rect(42, 16, 2, 2, cv.c("red", 3))  # right claw
    cv.set_px(37, 16, cv.c("orange", 5))
    cv.set_px(43, 16, cv.c("orange", 5))
    return cv


def make_15_firewood_log_shelter(ramps: dict) -> Canvas:
    """15. bd-v8-out-firewood-log-shelter (2x2 = 32x32)"""
    cv = Canvas(2, 2, ramps)

    cv.rect_shadow(3, 22, 19, 7)
    cv.ground_shadow(25, 27, 4.5, 1.8)

    # Lean-to shelter back darkness & side timber posts (x=3..21, y=11..27)
    cv.fill_rect(4, 11, 17, 16, cv.c("darkwood", 0))
    for px in (3, 20):
        cv.fill_rect(px, 11, 2, 17, cv.c("wood", 0))
        cv.vline(px, 12, 27, cv.c("wood", 4))
    # Bottom sill beam
    cv.hline(3, 21, 26, cv.c("wood", 3))
    cv.hline(3, 21, 27, cv.c("wood", 0))

    # Densely stacked split firewood log ends inside shelter (x=5..19, y=13..25)
    # Varied split log cross-sections (cedar, floorwood, straw, cream) for organic hand-stacked texture
    rows = [
        (24, ((6, "cedar"), (9, "cream"), (12, "straw"), (15, "cedar"), (18, "cream"))),
        (21, ((7, "straw"), (10, "cedar"), (13, "cream"), (16, "floorwood"), (18, "cedar"))),
        (18, ((6, "cream"), (9, "floorwood"), (12, "cedar"), (15, "cream"), (18, "straw"))),
        (15, ((7, "cedar"), (10, "cream"), (13, "straw"), (16, "cedar"))),
    ]
    for ly, items in rows:
        for idx, (lx, heart_ramp) in enumerate(items):
            cv.fill_rect(lx - 1, ly - 1, 3, 3, cv.c("wood", 1))
            cv.fill_rect(lx - 1, ly - 1, 2, 2, cv.c(heart_ramp, 4))
            cv.set_px(lx - 1, ly - 1, cv.c(heart_ramp, 5))
            if idx % 2 == 0:
                cv.set_px(lx, ly, cv.c("wood", 2))

    # Sloped 3/4 Shingled Lean-To Roof flaring forward from ridge (x=4..20, y=3) to eave (x=1..22, y=11)
    cv.hline(4, 20, 2, cv.c("wood", 0))
    cv.hline(4, 20, 3, cv.c("cedar", 5))
    for y in range(4, 12):
        t = (y - 4) / 7.0
        xl = int(round(4.0 - 2.0 * t))
        xr = int(round(20.0 + 2.0 * t))
        course = (y - 4) // 2
        for x in range(xl, xr + 1):
            if x == xl or x == xr:
                col = cv.c("wood", 0)
            elif y == 11:
                col = cv.c("wood", 0 if x % 3 == 0 else 2)  # overhanging shingle eave lip
            else:
                stagger = (course % 2) * 2
                is_seam = (x + stagger) % 4 == 0
                if is_seam:
                    col = cv.c("wood", 2 if t < 0.5 else 1)
                else:
                    r_idx = 6 if (t < 0.35 and x < 16) else (5 if t < 0.7 else 4)
                    col = cv.c("cedar", r_idx)
            cv.set_px(x, y, col)
    cv.hline(2, 22, 12, cv.c("darkwood", 0))

    # Foreground-right: Chopping block stump + embedded splitting axe (x=21..30, y=11..28)
    cv.cylinder34(25, 20, 4, 2, 6, "wood", rim_ramp="cedar", seed=84)
    # Steel splitting axe head wedged into top of stump (x=23..27, y=17..20)
    cv.fill_poly([(23, 20), (26, 17), (27, 19), (24, 20)], cv.c("steel", 1))
    cv.line(23, 20, 26, 17, cv.c("steel", 5))
    cv.set_px(25, 17, cv.c("steel", 6))
    # Contoured hickory axe handle rising up-right (x=25..30, y=11..18)
    cv.line(25, 17, 29, 11, cv.c("wood", 0), thick=2)
    cv.line(25, 18, 29, 11, cv.c("cedar", 5))
    return cv


def make_16_grain_sack_pallet_crane(ramps: dict) -> Canvas:
    """16. bd-v8-out-grain-sack-pallet-crane (3x2 = 48x32)"""
    cv = Canvas(3, 2, ramps)

    cv.rect_shadow(4, 22, 31, 7)
    cv.ground_shadow(39, 27, 5.0, 2.0)

    # Slatted 3/4 Wooden Cargo Pallet (x=4..34, y=20..27)
    cv.box34(4, 20, 30, 4, 3, "cedar", seed=39, grain="wood")
    # Pallet slat seams on top & dark fork-slots on front edge
    for sy in (21, 23):
        cv.hline(5, 32, sy, cv.c("wood", 2))
    for fx in (8, 17, 26):
        cv.fill_rect(fx, 25, 5, 2, cv.c("darkwood", 0))

    # Oak shipping crate on right half of pallet (x=22..32, y=12..22)
    cv.box34(22, 12, 10, 4, 7, "wood", seed=57, grain="wood")
    cv.line(23, 16, 30, 21, cv.c("cedar", 4))  # diagonal crate brace
    cv.set_px(23, 16, cv.c("steel", 4))
    cv.set_px(30, 16, cv.c("steel", 4))

    # Plump Burlap Flour Sacks stacked in pyramid on left/center of pallet (x=6..23, y=9..23)
    def draw_sack(cx: int, cy: int, open_flour: bool = False) -> None:
        cv.fill_ellipse(cx, cy, 4.5, 3.2, cv.c("straw", 1))
        cv.fill_ellipse(cx, cy, 3.6, 2.5, cv.c("straw", 4))
        cv.fill_ellipse(cx - 1, cy - 0.5, 2.2, 1.5, cv.c("cream", 5))
        if open_flour:
            # Open rolled burlap rim brimming with white flour!
            cv.fill_ellipse(cx, cy - 2.5, 2.5, 1.3, cv.c("straw", 2))
            cv.fill_ellipse(cx, cy - 2.5, 1.8, 0.9, cv.c("white", 6))
        else:
            cv.hline(cx - 1, cx + 1, int(cy - 3), cv.c("wood", 2))
            cv.set_px(cx - 1, int(cy - 4), cv.c("straw", 5))
            cv.set_px(cx + 1, int(cy - 4), cv.c("straw", 4))

    # Bottom row sacks
    draw_sack(10, 20)
    draw_sack(18, 20, open_flour=True)
    # Upper stacked sacks
    draw_sack(13, 15)
    draw_sack(9, 16)

    # Right: Swinging Timber Hoist Mast, Jib Arm, Pulley & Hook (x=27..44, y=2..28)
    # Stone/iron mast socket base
    cv.box34(36, 23, 6, 2, 4, "stone", seed=3, grain="stone")
    # Vertical heavy oak mast (x=37..40, y=3..24)
    cv.fill_rect(37, 3, 4, 21, cv.c("wood", 0))
    cv.vline(38, 4, 23, cv.c("wood", 4))
    cv.vline(39, 4, 23, cv.c("wood", 2))
    # Diagonal wooden strut bracing jib arm
    cv.line(37, 13, 31, 6, cv.c("wood", 3), thick=2)
    cv.line(37, 14, 31, 7, cv.c("wood", 0))
    # Swinging jib boom extending up-left over cargo (x=27..42, y=2..7)
    cv.line(42, 6, 27, 3, cv.c("cedar", 4), thick=2)
    cv.line(42, 7, 27, 4, cv.c("wood", 1))
    # Iron mast collar & pulley wheel at tip (x=27..29, y=4..7)
    cv.hline(37, 40, 6, cv.c("steel", 3))
    cv.hline(37, 40, 14, cv.c("steel", 3))
    cv.fill_ellipse(28, 6, 1.8, 1.8, cv.c("steel", 1))
    cv.set_px(28, 6, cv.c("steel", 5))
    # Hoist rope & iron hook descending at x=28, y=7..14
    cv.vline(28, 7, 11, cv.c("straw", 4))
    cv.set_px(28, 12, cv.c("steel", 5))
    cv.set_px(27, 13, cv.c("steel", 4))
    cv.set_px(28, 14, cv.c("steel", 2))
    cv.set_px(29, 13, cv.c("steel", 5))
    return cv


def make_17_flower_bouquet_wheelbarrow(ramps: dict) -> Canvas:
    """17. bd-v8-out-flower-bouquet-wheelbarrow (2x2 = 32x32)"""
    cv = Canvas(2, 2, ramps)

    cv.fill_ellipse(16, 25, 11, 2.8, cv.c("pavement", 1))
    cv.fill_ellipse(15, 25, 8.0, 1.8, cv.c("pavement", 0))

    # Wooden handles on left & V-support legs
    cv.line(2, 16, 9, 18, cv.c("cedar", 4), thick=2)
    cv.set_px(2, 16, cv.c("wood", 5))
    cv.line(10, 20, 9, 26, cv.c("wood", 2), thick=2)
    cv.line(10, 20, 12, 25, cv.c("wood", 1))
    # Frame spar extending to front wheel axle
    cv.line(18, 21, 25, 22, cv.c("wood", 3), thick=2)

    # Painted sage-green wooden wheelbarrow basin (x=7..23, y=13..21)
    tray_pts = [(7, 14), (23, 13), (21, 21), (9, 21)]
    cv.fill_poly(tray_pts, cv.c("midori", 0))
    cv.fill_poly([(8, 15), (22, 14), (20, 20), (10, 20)], cv.c("midori", 4))
    cv.hline(9, 20, 18, cv.c("midori", 2))
    cv.line(7, 14, 23, 13, cv.c("cedar", 5))  # wooden tray lip

    # Overflowing lush foliage & kraft bouquet cones on 3/4 top (x=6..23, y=4..15)
    cv.fill_ellipse(15, 11, 8.5, 4.5, cv.c("foliage", 1))
    cv.fill_ellipse(15, 10, 7.5, 3.8, cv.c("foliage", 3))
    # Kraft bouquet paper wrap peeking on left
    cv.fill_poly([(6, 11), (10, 9), (9, 14)], cv.c("cream", 5))

    # 1) Golden Sunflowers with dark brown seed centers & warm petal contour (left & top)
    for sx, sy in ((10, 8), (14, 6)):
        cv.fill_rect(sx - 2, sy - 2, 5, 5, cv.c("yellow", 1))
        cv.set_px(sx - 2, sy - 2, TRANSPARENT)
        cv.set_px(sx + 2, sy - 2, TRANSPARENT)
        cv.set_px(sx - 2, sy + 2, TRANSPARENT)
        cv.set_px(sx + 2, sy + 2, TRANSPARENT)
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (1, -1), (-1, 1), (1, 1)):
            cv.set_px(sx + dx, sy + dy, cv.c("yellow", 5 if dy <= 0 else 4))
        cv.set_px(sx, sy, cv.c("wood", 1))

    # 2) Fluffy Blue Hydrangea clusters (center-right)
    for hx, hy in ((18, 8), (21, 10), (17, 11)):
        cv.fill_ellipse(hx, hy, 2.2, 1.8, cv.c("blue", 3))
        cv.set_px(hx - 1, hy - 1, cv.c("blue", 5))
        cv.set_px(hx, hy, cv.c("glass", 6))
        cv.set_px(hx + 1, hy - 1, cv.c("blue", 4))

    # 3) Crimson Roses (front-left & center)
    for rx, ry in ((12, 12), (15, 10), (9, 12)):
        cv.fill_rect(rx - 1, ry - 1, 3, 3, cv.c("red", 2))
        cv.fill_rect(rx - 1, ry - 1, 2, 2, cv.c("red", 4))
        cv.set_px(rx, ry - 1, cv.c("pink", 5))
    # Bright green leaf accents
    for lx, ly in ((8, 10), (13, 13), (20, 12), (22, 9)):
        cv.set_px(lx, ly, cv.c("foliage", 5))

    # Front spoked wooden wheel (cx=25, cy=22, r=4)
    draw_spoked_wheel(cv, 25, 22, 4, wood_ramp="wood", spoke_ramp="cedar", rim_ramp="steel")

    # Cute tin watering can resting in foreground (x=14..21, y=20..28)
    cv.ground_shadow(17, 27, 3.5, 1.3)
    # Spout reaching right-up
    cv.line(19, 25, 22, 22, cv.c("steel", 4))
    cv.set_px(22, 21, cv.c("yellow", 4))  # brass sprinkler rose!
    # Handle loop on left/top
    cv.stroke_ellipse(16, 22, 2.0, 1.8, cv.c("steel", 4))
    # Cylindrical tin body
    cv.cylinder34(17, 23, 2, 1, 4, "steel", rim_ramp="coolwhite", liquid_ramp="glass", seed=12)
    return cv


def make_18_outdoor_tavern_picnic_set(ramps: dict) -> Canvas:
    """18. bd-v8-out-outdoor-tavern-picnic-set (3x2 = 48x32)"""
    cv = Canvas(3, 2, ramps)

    # Broad shade cast by parasol & picnic benches
    cv.fill_ellipse(24, 26, 19, 4.0, cv.c("pavement", 1))
    cv.fill_ellipse(24, 26, 15, 2.8, cv.c("pavement", 0))

    # Rear bench peeking behind tabletop (x=10..38, y=15..18)
    cv.box34(10, 15, 28, 2, 2, "wood", seed=18, grain="wood")

    # Rustic Plank Picnic Tabletop (x=9..39, y=16..23) + trestle legs
    cv.vline(13, 21, 27, cv.c("darkwood", 1))
    cv.vline(34, 21, 27, cv.c("darkwood", 1))
    cv.box34(9, 16, 30, 5, 2, "cedar", seed=29, grain="wood")
    # Horizontal plank seams & subtle parasol shade across middle of table
    cv.hline(10, 37, 18, cv.c("wood", 2))
    cv.fill_rect(20, 17, 8, 3, cv.c("cedar", 3))

    # Front Plank Bench overlapping lower table legs (x=7..41, y=22..28)
    cv.box34(7, 22, 34, 3, 2, "floorwood", seed=33, grain="wood")
    for lx in (11, 23, 36):
        cv.fill_rect(lx, 26, 2, 3, cv.c("wood", 1))
        cv.set_px(lx, 26, cv.c("wood", 3))

    # Center wooden parasol pole piercing tabletop (x=23..24, y=13..19)
    cv.vline(23, 13, 18, cv.c("wood", 4))
    cv.vline(24, 13, 18, cv.c("wood", 1))

    # Tavern Feast on Tabletop: Foaming Ale Mugs & Cheese/Sausage Platter!
    def draw_ale_mug(mx: int, my: int) -> None:
        # Handle
        cv.set_px(mx + 2, my - 1, cv.c("steel", 4))
        # Oak & brass stein body
        cv.fill_rect(mx - 1, my - 2, 3, 3, cv.c("wood", 3))
        cv.set_px(mx - 1, my - 1, cv.c("yellow", 4))  # golden ale gleam
        # Frothy white foam head spilling slightly
        cv.hline(mx - 1, mx + 1, my - 3, cv.c("white", 6))
        cv.set_px(mx, my - 4, cv.c("white", 5))
        cv.set_px(mx + 1, my - 2, cv.c("cream", 6))

    draw_ale_mug(14, 19)
    draw_ale_mug(18, 20)
    draw_ale_mug(34, 19)

    # Cheese wedge & cured sausage platter on right half (x=27..32, y=17..20)
    cv.fill_ellipse(29.5, 19, 3.0, 1.4, cv.c("wood", 1))
    # Golden cheese wedge
    cv.fill_poly([(27, 19), (30, 17), (30, 19)], cv.c("yellow", 4))
    cv.set_px(29, 18, cv.c("yellow", 5))
    # Cured red sausage slices & herb dot
    cv.set_px(31, 18, cv.c("red", 4))
    cv.set_px(31, 19, cv.c("red", 3))
    cv.set_px(28, 19, cv.c("foliage", 5))

    # Cream Octagonal Parasol Canopy (cx=24, y=2..13) — crisp 8-facet 3/4 geometry!
    apex = (24.0, 3.0)
    # 8 octagonal perimeter vertices around (24, 8) with rx=15, ry=5.2
    verts: list[tuple[float, float]] = []
    for k in range(8):
        ang = -math.pi / 2.0 + k * (math.pi / 4.0) + math.pi / 8.0
        vx = 24.0 + 15.5 * math.cos(ang)
        vy = 8.2 + 5.2 * math.sin(ang)
        verts.append((vx, vy))

    # Solid octagonal base fill first so zero 1px scanline gaps ever appear between facets!
    cv.fill_poly(verts, cv.c("cream", 4))

    # Facet lighting by top-left sun (sectors facing top-left brightest, bottom-right warmest shade)
    facet_cols = [
        ("cream", 5),   # top-right-ish
        ("kinari", 3),  # right
        ("cream", 3),   # front-right
        ("kinari", 4),  # front-center
        ("cream", 5),   # front-left
        ("cream", 6),   # left
        ("cream", 6),   # top-left (brightest)
        ("kinari", 5),  # top-center
    ]
    for k in range(8):
        p1 = verts[k]
        p2 = verts[(k + 1) % 8]
        r_name, r_idx = facet_cols[k]
        cv.fill_poly([apex, p1, p2], cv.c(r_name, r_idx))

    # Crisp rib lines & octagonal dark border trim + front valance drop
    for k in range(8):
        p1 = verts[k]
        p2 = verts[(k + 1) % 8]
        cv.line(int(round(apex[0])), int(round(apex[1])), int(round(p1[0])), int(round(p1[1])), cv.c("cream", 2))

    for k in range(8):
        p1 = verts[k]
        p2 = verts[(k + 1) % 8]
        cv.line(int(round(p1[0])), int(round(p1[1])), int(round(p2[0])), int(round(p2[1])), cv.c("cream", 0))

    # Gap-free 2px front valance skirt with crimson piping along the front canopy rim
    x_front_l = int(round(verts[5][0]))
    x_front_r = int(round(verts[2][0]))
    rim_dark = cv.c("cream", 0)
    for vx in range(x_front_l, x_front_r + 1):
        y_bot_edge = -1
        for vy in range(9, 15):
            if cv.get_px(vx, vy) == rim_dark:
                y_bot_edge = vy
        if y_bot_edge >= 9:
            cv.set_px(vx, y_bot_edge + 1, cv.c("red", 3))
            cv.set_px(vx, y_bot_edge + 2, rim_dark)

    # Wooden/brass finial cap at apex
    cv.fill_rect(23, 2, 2, 2, cv.c("wood", 2))
    cv.set_px(23, 2, cv.c("yellow", 5))
    return cv


# ---------------------------------------------------------------------------
# Metadata & Execution Manifest
# ---------------------------------------------------------------------------


SPRITE_SPECS: list[tuple[dict, object]] = [
    (
        {
            "id": "bd-v8-out-stall-weapons-red-awning",
            "name": "적백 차양 강철검과 방패 무기 노점",
            "desc": "적백 줄무늬 경사 차양 아래 장검과 도끼, 둥근 방패와 숫돌 물통을 진열한 무기 노점",
            "w": 3,
            "h": 3,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "structure",
            "tags": ["무기노점", "시장부스", "적백차양", "강철검", "방패", "버들항야외"],
        },
        make_01_stall_weapons,
    ),
    (
        {
            "id": "bd-v8-out-stall-potions-violet-awning",
            "name": "금별 남보라 차양 발광 포션 노점",
            "desc": "금장 별무늬 남보라 차양 아래 붉고 푸른 발광 물약병과 말린 약초, 황동 솥을 둔 노점",
            "w": 3,
            "h": 3,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "structure",
            "tags": ["포션노점", "연금술상점", "남보라차양", "물약병", "약초다발", "황동솥"],
        },
        make_02_stall_potions,
    ),
    (
        {
            "id": "bd-v8-out-stall-armor-blue-awning",
            "name": "청백 차양 투구와 흉갑 방어구 노점",
            "desc": "청백 줄무늬 차양 아래 거치대 강철 흉갑과 깃털 투구, 건틀릿과 문장 방패를 둔 방어구점",
            "w": 3,
            "h": 3,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "structure",
            "tags": ["방어구노점", "청백차양", "강철흉갑", "깃털투구", "기사방패", "장터"],
        },
        make_03_stall_armor,
    ),
    (
        {
            "id": "bd-v8-out-stall-bakery-gold-awning",
            "name": "황금 차양 화덕빵과 꿀단지 빵집 노점",
            "desc": "따스한 황금빛 차양 아래 노릇한 화덕빵과 프레첼, 베리 파이와 꿀단지를 쌓은 빵집 노점",
            "w": 3,
            "h": 3,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "structure",
            "tags": ["빵집노점", "황금차양", "화덕빵", "프레첼", "꿀단지", "밀가루포대"],
        },
        make_04_stall_bakery,
    ),
    (
        {
            "id": "bd-v8-out-stall-fruits-green-awning",
            "name": "초록 차양 사과와 포도 청과물 노점",
            "desc": "초록 줄무늬 차양 아래 경사 나무 상자마다 사과와 멜론, 포도 송이와 호박을 담은 청과 노점",
            "w": 3,
            "h": 3,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "structure",
            "tags": ["청과물노점", "초록차양", "사과상자", "포도송이", "멜론", "호박"],
        },
        make_05_stall_fruits,
    ),
    (
        {
            "id": "bd-v8-out-stall-curios-teal-awning",
            "name": "청록 차양 고대유물과 망원경 골동품 노점",
            "desc": "금술 장식 청록 차양 아래 황동 망원경과 보석함, 모래시계와 황금 우상, 고지도를 둔 만물상",
            "w": 3,
            "h": 3,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "structure",
            "tags": ["골동품노점", "만물상", "청록차양", "황동망원경", "모래시계", "고대유물"],
        },
        make_06_stall_curios,
    ),
    (
        {
            "id": "bd-v8-out-covered-merchant-wagon",
            "name": "아치 천막지붕 대상 포장마차",
            "desc": "활대 아치형 미색 천막지붕과 바퀴살 목재 바퀴, 등불과 후미 화물통을 갖춘 대상 포장마차",
            "w": 4,
            "h": 3,
            "foot_h": 2,
            "mode": "prop",
            "gate_kind": "structure",
            "tags": ["포장마차", "대상마차", "천막마차", "상단행렬", "목재바퀴", "수송수단"],
        },
        make_07_covered_merchant_wagon,
    ),
    (
        {
            "id": "bd-v8-out-armored-treasury-carriage",
            "name": "왕실 금장 문장 철갑 수송마차",
            "desc": "쇠창살 창문과 황금 문장 문짝, 지붕 짐칸 난간과 철테 바퀴를 두른 왕실 금고 수송마차",
            "w": 4,
            "h": 3,
            "foot_h": 2,
            "mode": "prop",
            "gate_kind": "structure",
            "tags": ["수송마차", "왕실마차", "철갑마차", "금장문장", "귀중품호송", "마차"],
        },
        make_08_armored_treasury_carriage,
    ),
    (
        {
            "id": "bd-v8-out-hay-timber-oxcart",
            "name": "황금 짚단과 통나무 대형 짐수레",
            "desc": "밧줄로 단단히 동여맨 황금빛 건초 더미와 제재한 삼나무 통나무를 높이 실은 두바퀴 짐수레",
            "w": 3,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "low_furniture",
            "tags": ["짐수레", "우마차", "황금짚단", "통나무화물", "농가소품", "목재수레"],
        },
        make_09_hay_timber_oxcart,
    ),
    (
        {
            "id": "bd-v8-out-stable-hitching-trough",
            "name": "맑은 물 여물통과 건초 마구간 매기대",
            "desc": "쇠고리 말 매기 기둥에 가죽 안장과 건초 시렁을 걸고 맑은 물 돌구유를 곁들인 마구간 설비",
            "w": 3,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "low_furniture",
            "tags": ["마구간", "여물통", "말매기대", "가죽안장", "건초시렁", "물구유"],
        },
        make_10_stable_hitching_trough,
    ),
    (
        {
            "id": "bd-v8-out-outdoor-smithy-anvil-shed",
            "name": "모루와 화로 야외 대장간 수리대",
            "desc": "박석 바닥 위에 이글거리는 숯불 화로와 그루터기 강철 모루, 망치 걸이와 담금질 물통을 둔 수리대",
            "w": 3,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "low_furniture",
            "tags": ["야외대장간", "강철모루", "숯불화로", "대장장이", "망치걸이", "수리대"],
        },
        make_11_outdoor_smithy_anvil_shed,
    ),
    (
        {
            "id": "bd-v8-out-alchemist-herb-cart",
            "name": "약초 화분과 비약상자 연금 손수레",
            "desc": "약초 화분과 푸르고 붉은 발광 물약 상자를 싣고 황동 약절구 간판을 매단 바퀴살 손수레",
            "w": 2,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "low_furniture",
            "tags": ["연금손수레", "약초화분", "비약상자", "약절구간판", "행상수레", "연금술"],
        },
        make_12_alchemist_herb_cart,
    ),
    (
        {
            "id": "bd-v8-out-wine-press-oak-vat",
            "name": "나사 압착기 참나무 포도주 착즙기",
            "desc": "굵은 가로보 나사 압착기로 으깬 보랏빛 포도 과즙을 나무 받침통에 따라 내는 참나무 착즙기",
            "w": 2,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "low_furniture",
            "tags": ["포도주착즙기", "나사압착기", "참나무통", "양조장", "포도수확", "공방기물"],
        },
        make_13_wine_press_oak_vat,
    ),
    (
        {
            "id": "bd-v8-out-fishmonger-ice-stall",
            "name": "얼음 궤짝 연어와 도미 항구 어물전",
            "desc": "잘게 부순 얼음 경사 매대 위에 은빛 생선과 연어, 붉은 도미와 바닷가재 바구니, 저울을 둔 어물전",
            "w": 3,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "low_furniture",
            "tags": ["어물전", "생선가게", "얼음매대", "연어와도미", "바닷가재", "항구장터"],
        },
        make_14_fishmonger_ice_stall,
    ),
    (
        {
            "id": "bd-v8-out-firewood-log-shelter",
            "name": "처마 지붕 참나무 장작더미와 도끼",
            "desc": "너와 처마 지붕 아래 가지런히 쌓은 참나무 쪼갠 장작더미와 그루터기에 꽂힌 장작 패기 도끼",
            "w": 2,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "container",
            "tags": ["장작더미", "장작보관대", "참나무장작", "도끼그루터기", "너와처마", "마당소품"],
        },
        make_15_firewood_log_shelter,
    ),
    (
        {
            "id": "bd-v8-out-grain-sack-pallet-crane",
            "name": "밀가루 마대자루 산과 도르래 하역대",
            "desc": "나무 파렛트 위 통통한 밀가루 마대자루 더미와 목재 화물상자, 갈고리 회전 기중기를 갖춘 하역대",
            "w": 3,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "container",
            "tags": ["하역대", "밀가루자루", "마대더미", "도르래기중기", "항구화물", "창고마당"],
        },
        make_16_grain_sack_pallet_crane,
    ),
    (
        {
            "id": "bd-v8-out-flower-bouquet-wheelbarrow",
            "name": "해바라기와 수국 꽃장수 외바퀴수레",
            "desc": "노란 해바라기와 푸른 수국, 붉은 장미 꽃다발이 탐스럽게 넘치는 초록 칠 외바퀴수레와 물뿌리개",
            "w": 2,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "organic",
            "tags": ["꽃수레", "외바퀴수레", "해바라기", "수국꽃다발", "물뿌리개", "꽃장수"],
        },
        make_17_flower_bouquet_wheelbarrow,
    ),
    (
        {
            "id": "bd-v8-out-outdoor-tavern-picnic-set",
            "name": "천막 파라솔과 맥주잔 주막 야외석",
            "desc": "팔각 미색 천막 파라솔 그늘 아래 거품 넘치는 맥주잔과 치즈 안주 접시를 차린 원목 야외 탁자",
            "w": 3,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "low_furniture",
            "tags": ["주막야외석", "천막파라솔", "맥주잔", "야외탁자", "치즈안주", "광장주점"],
        },
        make_18_outdoor_tavern_picnic_set,
    ),
]


def main() -> None:
    ramps, allowed_rgb, _ = load_ramps("fable-city.json")
    meta_items: list[dict] = []
    seen_descs: set[str] = set()

    required_keys = {"id", "name", "desc", "w", "h", "foot_h", "mode", "gate_kind", "tags"}

    for meta, builder in SPRITE_SPECS:
        assert set(meta.keys()) == required_keys, f"Key mismatch in {meta['id']}: {set(meta.keys())}"
        assert meta["mode"] == "prop", f"Invalid mode on {meta['id']}"
        assert meta["desc"] not in seen_descs, f"Duplicate desc on {meta['id']}"
        seen_descs.add(meta["desc"])

        cv: Canvas = builder(ramps)
        assert (cv.w, cv.h) == (meta["w"] * 16, meta["h"] * 16), f"Size mismatch on {meta['id']}"
        rep = save_and_verify(cv, PIECES_DIR, meta["id"], allowed_rgb, min_colors=8)
        print(
            f"[OK] {rep['id']:40s} {rep['width']:2d}x{rep['height']:2d} "
            f"colors={rep['colors']:2d} sha={rep['sha']}"
        )
        meta_items.append(meta)

    validate_worker_meta(meta_items, 18, "beodeul_city")
    OUT_TRACK_DIR.mkdir(parents=True, exist_ok=True)
    META_PATH.write_text(json.dumps(meta_items, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"\n[DONE] Wrote 18 verified sprites + {META_PATH.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
