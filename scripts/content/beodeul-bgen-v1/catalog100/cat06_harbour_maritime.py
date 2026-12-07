#!/usr/bin/env python3
"""Category 06 (`cat06_harbour_maritime` — 항구·선착장·무역 10종) of the 100-Type 2-Layer Beodeul Catalog.

Authors 10 signature maritime/harbour 16px modular parts (`c06_*`) strictly within the locked
91-color `beodeul-city.json` palette (pv=0, av=0, #000000=0px), then compiles 10 genuinely
distinct harbour, shipyard, lighthouse, customs, fish-market, and maritime trading buildings
with true 2-layer separation and animated 24x32-hero door events.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image

REPO = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(REPO / "harness/building-gen"))

from building_gen.catalog100_lib import (  # noqa: E402
    BGEN_ROOT,
    UnifiedPartLibrary,
    emit_pack_outputs,
    pal_color,
    save_verified_part,
)

PACK_SLUG = "cat06_harbour_maritime"
PACK_TITLE = "항구·선착장·무역 10종"
OUT_DIR = REPO / "tiledata/beodeul-city/bgen-v1/catalog100" / PACK_SLUG
PARTS_DIR = OUT_DIR / "parts"

TR = (0, 0, 0, 0)

# Locked Beodeul 91-color palette ramps (zero #000000!)
SHD0 = pal_color("#130d06")
SHD1 = pal_color("#1e150a")
SHD2 = pal_color("#22150c")

# Iron / Slate / Steel
I0 = pal_color("#262729")
I1 = pal_color("#37383c")
I2 = pal_color("#4b4b52")
I3 = pal_color("#5a5b62")
I4 = pal_color("#797a84")
I5 = pal_color("#929391")
I6 = pal_color("#a8aaa7")
I7 = pal_color("#c4c6c3")
I8 = pal_color("#dee0dd")

# Whitewashed Coastal Plaster & Limestone (matches `sl_*_cylinder_*` ramp)
P_DK2 = pal_color("#595b58")
P_DK1 = pal_color("#776b6d")
P_DK0 = pal_color("#929491")
P_MID = pal_color("#bcaaa0")
P_WRM = pal_color("#c8b5a8")
P_CRM = pal_color("#d9d2be")
P_LT0 = pal_color("#e5d4c3")
P_LT1 = pal_color("#ecd6c6")
P_LT2 = pal_color("#f4ddcc")
P_WHT = pal_color("#f7fdff")

# Maritime Crimson / Terracotta Daymark Stripe & Buoys
R_DK2 = pal_color("#341826")
R_DK1 = pal_color("#502120")
R_DK0 = pal_color("#6b2c2b")
R_MID = pal_color("#793130")
R_BRT = pal_color("#7f3433")
R_RED = pal_color("#863736")
R_HI0 = pal_color("#923b3a")
R_HI1 = pal_color("#b85530")
R_HI2 = pal_color("#c87937")
R_VIV = pal_color("#a40100")

# Burnished Copper & Sea-Air Verdigris Patina
V_DK1 = pal_color("#374243")
V_DK0 = pal_color("#3f723e")
V_MID = pal_color("#618c3b")
V_BRT = pal_color("#6e9943")
V_HI0 = pal_color("#7aa34b")
V_HI1 = pal_color("#84ab52")

# Timber / Driftwood / Hemp Rope / Brass / Amber Fresnel Beacon
W0 = pal_color("#22150c")
W1 = pal_color("#312210")
W2 = pal_color("#452a17")
W3 = pal_color("#573921")
W4 = pal_color("#6f4725")
W5 = pal_color("#885a26")
W6 = pal_color("#ae6930")
W7 = pal_color("#ba7033")
W8 = pal_color("#c69250")
G_GOLD = pal_color("#fbc10d")
G_PALE = pal_color("#f0df97")

# Maritime Indigo / Nautical Glass / Silver-Blue Fish & Ice
B0 = pal_color("#071528")
B1 = pal_color("#201e45")
B2 = pal_color("#212d42")
B3 = pal_color("#2e2b66")
B4 = pal_color("#524cb1")
B5 = pal_color("#5650b5")
B6 = pal_color("#cbc6e5")
B7 = pal_color("#ccc7e6")


def new_canvas(tw: int, th: int) -> np.ndarray:
    return np.zeros((th * 16, tw * 16, 4), dtype=np.uint8)


def px(a: np.ndarray, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    if 0 <= y < a.shape[0] and 0 <= x < a.shape[1]:
        a[y, x] = col


def rect(a: np.ndarray, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
    xa, xb = max(0, x0), min(a.shape[1], x1)
    ya, yb = max(0, y0), min(a.shape[0], y1)
    if xb > xa and yb > ya:
        a[ya:yb, xa:xb] = col


def add_drop_shadow_1px(a: np.ndarray, col: tuple[int, int, int, int] = SHD2) -> None:
    h, w, _ = a.shape
    op = a[:, :, 3] == 255
    for y in range(h):
        for x in range(w):
            if op[y, x]:
                continue
            if (x > 0 and op[y, x - 1]) or (y > 0 and op[y - 1, x]):
                a[y, x] = col


def cyl_curve_dy(x: int, x_left: int = 7, x_right: int = 56, amp: float = 4.0) -> int:
    """3/4 top-down cylinder horizontal ring dip (curves gently downward toward center)."""
    if x <= x_left or x >= x_right:
        return 0
    u = (x - x_left) / float(x_right - x_left)
    return int(round(amp * math.sin(math.pi * u)))


def cyl_white_tone(x: int, y: int) -> tuple[int, int, int, int]:
    """Sunlit-left to shaded-right coastal whitewashed limestone ramp across x=7..56."""
    u = (x - 7) / 49.0
    course = (y - cyl_curve_dy(x, 7, 56, 3.5)) % 5
    joint = course == 0 and ((x + (y // 5) * 7) % 9 != 0)
    v_joint = ((x + (y // 5) * 4) % 9 == 0) and (course != 0)
    if x in (7, 56):
        return P_DK1 if x == 7 else P_DK2
    if u < 0.14:
        return P_MID if (joint or v_joint) else P_WRM
    if u < 0.36:
        return P_LT0 if (joint or v_joint) else (P_WHT if (u < 0.25 and course in (1, 2)) else P_LT2)
    if u < 0.58:
        return P_WRM if (joint or v_joint) else P_LT1
    if u < 0.76:
        return P_MID if (joint or v_joint) else P_CRM
    if u < 0.90:
        return P_DK1 if (joint or v_joint) else P_DK0
    return P_DK2 if (joint or v_joint) else P_DK1


def cyl_red_tone(x: int, y: int) -> tuple[int, int, int, int]:
    """Sunlit-left to shaded-right bold maritime crimson/terracotta stripe across x=7..56."""
    u = (x - 7) / 49.0
    course = (y - cyl_curve_dy(x, 7, 56, 3.5)) % 5
    joint = course == 0
    v_joint = ((x + (y // 5) * 5) % 10 == 0) and not joint
    if x in (7, 56):
        return R_DK1 if x == 7 else R_DK2
    if u < 0.14:
        return R_DK0 if (joint or v_joint) else R_RED
    if u < 0.34:
        return R_RED if (joint or v_joint) else (R_HI2 if (u < 0.24 and course in (1, 2)) else R_HI1)
    if u < 0.58:
        return R_MID if (joint or v_joint) else R_HI0
    if u < 0.76:
        return R_DK0 if (joint or v_joint) else R_BRT
    if u < 0.90:
        return R_DK1 if (joint or v_joint) else R_DK0
    return R_DK2 if (joint or v_joint) else R_DK1


# =============================================================================
# PART A — AUTHOR 10 SIGNATURE MARITIME / HARBOUR 16px PARTS (`c06_*`)
# =============================================================================

def build_c06_lighthouse_stripe_shaft_4x2() -> Image.Image:
    """`4x2` (`64x32`) Alternating red/terracotta & whitewashed coastal cylindrical shaft."""
    a = new_canvas(4, 2)
    for y in range(32):
        for x in range(7, 57):
            dip = cyl_curve_dy(x, 7, 56, 3.5)
            split_y = 14 + dip
            if y < split_y - 1:
                c = cyl_red_tone(x, y)
            elif y == split_y - 1:
                # Crisp painted stripe border highlight/seam
                c = R_DK1 if x > 42 else R_DK0
            elif y == split_y:
                c = P_WHT if 14 <= x <= 30 else (P_LT1 if x <= 44 else P_DK0)
            else:
                c = cyl_white_tone(x, y)
            a[y, x] = c

    # Subtle weathered salt-spray speckles near transitions
    for sx, sy, sc in [(16, 15, P_LT2), (24, 17, R_HI0), (39, 16, P_MID), (45, 14, R_DK0)]:
        px(a, sx, sy, sc)

    # Centered brass-rimmed stairwell porthole (`x=28..35, y=6..13`) in the upper red band
    cx, cy = 31.5, 9.5
    for y in range(5, 15):
        for x in range(27, 37):
            d = math.hypot(x - cx, y - cy)
            if 3.2 <= d <= 4.5:
                a[y, x] = G_PALE if (x < cx and y < cy) else (W8 if x < cx + 1 else W4)
            elif d < 3.2:
                if d < 1.7:
                    a[y, x] = G_GOLD if y >= cy else G_PALE
                else:
                    a[y, x] = W7 if y >= cy else B2
    # Tiny brass rivets + bottom shadow under porthole
    for rx, ry in [(28, 9), (35, 9), (31, 6), (32, 13)]:
        px(a, rx, ry, W2)
    for x in range(29, 35):
        px(a, x, 14, R_DK2)

    return Image.fromarray(a, mode="RGBA")


def build_c06_lighthouse_lantern_4x4() -> Image.Image:
    """`4x4` (`64x64`) Coastal stone lighthouse iron gallery, glowing Fresnel lantern & copper cap."""
    a = new_canvas(4, 4)

    # 1) Lower cylindrical stone throat (`y=48..63`, exact `x=7..56` matching `sl_*_cylinder_*`)
    for y in range(48, 64):
        for x in range(7, 57):
            dip = cyl_curve_dy(x, 7, 56, 3.5)
            c = cyl_white_tone(x, y)
            # Deep curved gallery overhang shadow on upper stone throat (`y=48..52+dip`)
            if y <= 49 + dip:
                c = I1 if x > 40 else P_DK2
            elif y <= 51 + dip:
                c = P_DK2 if x > 42 else P_DK1
            a[y, x] = c

    # Carved stone corbel brackets flaring out (`y=46..54`) under the iron catwalk
    for bx in (9, 16, 24, 32, 40, 47, 54):
        dip = cyl_curve_dy(bx, 7, 56, 3.5)
        by0 = 46 + dip
        for dy in range(6):
            w_corb = 2 if dy < 4 else 1
            for dx in range(-w_corb + 1, w_corb + 1):
                gx = bx + dx
                if 6 <= gx <= 57 and 0 <= by0 + dy < 64:
                    tone = P_LT1 if (bx < 34 and dx <= 0) else (P_MID if bx < 44 else P_DK1)
                    if dy >= 4:
                        tone = P_DK2
                    px(a, gx, by0 + dy, tone)

    # 2) Circular overhanging wrought-iron gallery / catwalk deck (`x=3..60`, `y=41..49`)
    for x in range(3, 61):
        dip = cyl_curve_dy(x, 3, 60, 4.5)
        yd = 43 + dip
        # Steel deck plate + dark iron rim + sunlit front lip
        px(a, x, yd - 1, I5 if x < 34 else I3)
        px(a, x, yd, I6 if 10 <= x <= 32 else (I4 if x <= 46 else I2))
        px(a, x, yd + 1, I1)
        px(a, x, yd + 2, I0)

    # Back/interior floor of gallery around lantern base (`x=6..57`, `y=39..44`)
    for y in range(39, 45):
        for x in range(6, 58):
            dip = cyl_curve_dy(x, 6, 57, 3.5)
            if y <= 42 + dip and a[y, x, 3] == 0:
                a[y, x] = I2 if x < 32 else I1

    # 3) Cylindrical Glowing Amber Fresnel Lantern Room (`x=14..49`, `y=20..44`)
    for y in range(20, 45):
        for x in range(14, 50):
            dip = cyl_curve_dy(x, 14, 49, 2.5)
            if y > 42 + dip:
                continue
            # Iron base plinth of lantern (`y=40+dip .. 42+dip`)
            if y >= 40 + dip:
                a[y, x] = I3 if x < 28 else (I2 if x < 40 else I0)
                continue
            # Outer iron frame posts (`x=14..15` and `x=48..49`) & intermediate mullions (`x=22, 31, 40`)
            is_post = x in (14, 15, 22, 31, 32, 40, 48, 49)
            # Diagonal storm-lattice astragal bars
            diag = ((x - 14 + y) % 9 == 0) or ((x - 14 - y) % 9 == 0)
            if x in (14, 49):
                a[y, x] = I1 if x == 14 else I0
            elif is_post:
                a[y, x] = I4 if x in (15, 22) else (I2 if x in (31, 32) else I1)
            elif y <= 21 + dip:
                a[y, x] = I1  # under-eave lantern cornice shadow
            else:
                # Radiant concentric Fresnel lens beacon centered at (30, 31)
                dist = math.hypot((x - 30.0) * 0.85, (y - 31.0) * 1.15)
                # Horizontal Fresnel prism ring highlights at y=28, 31, 34
                prism_ring = y in (28 + dip // 2, 31 + dip // 2, 34 + dip // 2)
                if diag and dist > 4.5:
                    a[y, x] = W3 if dist < 10 else I2
                elif dist < 3.2:
                    a[y, x] = P_WHT
                elif dist < 6.0:
                    a[y, x] = P_WHT if prism_ring else G_PALE
                elif dist < 9.5:
                    a[y, x] = G_PALE if prism_ring else G_GOLD
                elif dist < 13.0:
                    a[y, x] = G_GOLD if prism_ring else W8
                elif x < 42:
                    a[y, x] = W7 if not prism_ring else W8
                else:
                    a[y, x] = W5 if y < 35 else B2

    # 4) Foreground Wrought-Iron Gallery Railing (`x=3..60`, `y=35..44`) in front of lantern base!
    for x in range(3, 61):
        dip = cyl_curve_dy(x, 3, 60, 4.5)
        y_rail = 36 + dip
        y_floor = 43 + dip
        # Curved top handrail (`2px`: sunlit steel top + dark iron underside)
        px(a, x, y_rail, I7 if 8 <= x <= 28 else (I5 if x <= 46 else I3))
        px(a, x, y_rail + 1, I0)
        # Middle safety knee-rail
        if x % 2 == 0:
            px(a, x, y_rail + 4, I2 if x < 36 else I0)
        # Vertical iron stanchions / balusters every 5px + end posts
        if x in (3, 4, 9, 15, 21, 27, 33, 39, 45, 51, 56, 59, 60):
            for ry in range(y_rail + 1, y_floor):
                px(a, x, ry, I4 if (x < 30 and x not in (3, 60)) else I0)
        # Brass corner finials on outer railing posts
        if x in (4, 27, 33, 59):
            px(a, x, y_rail - 1, G_PALE if x < 34 else W8)

    # 5) Conical Burnished Copper & Sea-Verdigris Cap (`y=5..23`, flaring to `x=9..54` at eave!)
    for y in range(5, 24):
        t = (y - 5) / 18.0  # 0 at apex -> 1 at eave
        half_w = 1.0 + t * 21.5
        xl = int(round(31.5 - half_w))
        xr = int(round(31.5 + half_w))
        for x in range(xl, xr + 1):
            dip = cyl_curve_dy(x, xl, max(xl + 1, xr), 2.5 * t)
            gy = min(63, y + dip)
            rel = (x - 31.5) / max(1.0, half_w)  # -1.0 (left sunlit) .. +1.0 (right shaded)
            # Standing-seam radial ribs (5 ribs fanning from apex)
            rib = any(abs(rel - r_pos) < (0.06 + 0.02 * (1.0 - t)) for r_pos in (-0.62, -0.22, 0.20, 0.62))
            if y >= 22:
                # Rolled bronze/copper drip cornice rim at bottom of cap
                c = W8 if rel < -0.2 else (W6 if rel < 0.35 else (W3 if rel < 0.75 else W1))
            elif x == xl:
                c = V_HI1 if y % 2 == 0 else W8
            elif x == xr:
                c = V_DK1 if y < 18 else W1
            elif rib:
                c = W8 if rel < 0.0 else (W6 if rel < 0.45 else W3)
            else:
                # Authentic sea-weathered verdigris copper patina blended with warm bronze
                patina_band = ((x * 3 + y * 5) % 7) in (0, 1, 2)
                if rel < -0.45:
                    c = V_HI1 if not patina_band else G_PALE
                elif rel < -0.05:
                    c = V_HI0 if not patina_band else V_HI1
                elif rel < 0.32:
                    c = V_BRT if not patina_band else W7
                elif rel < 0.68:
                    c = V_MID if not patina_band else W4
                else:
                    c = V_DK0 if (y + x) % 2 == 0 else V_DK1
            px(a, x, gy, c)

    # Copper ventilator collar & golden lightning ball finial + maritime wind-vane (`y=0..6`)
    rect(a, 29, 5, 35, 7, W4)
    rect(a, 30, 5, 33, 6, W8)
    # Brass sphere (`x=30..33, y=2..4`) + spire tip (`y=0..1`) + wind-vane banner (`x=33..38, y=1..3`)
    rect(a, 30, 2, 34, 5, G_GOLD)
    px(a, 31, 2, P_WHT)
    px(a, 33, 4, W5)
    px(a, 31, 0, G_PALE); px(a, 32, 0, W8)
    px(a, 31, 1, G_GOLD); px(a, 32, 1, W6)
    # Tiny directional arrow/pennant vane pointing east
    rect(a, 34, 1, 38, 2, G_GOLD)
    px(a, 34, 2, W7); px(a, 35, 2, W7); px(a, 37, 2, R_HI1)
    px(a, 28, 1, I6); px(a, 29, 1, G_PALE)

    return Image.fromarray(a, mode="RGBA")


def build_c06_addon_fishing_nets_2x2() -> Image.Image:
    """`2x2` (`32x32`) Draped wooden drying rack with knotted hemp fishing nets & cork/glass buoys."""
    a = new_canvas(2, 2)

    # Ground shadow under posts and coiled basket (`y=29..31`)
    rect(a, 1, 30, 8, 31, SHD1)
    rect(a, 25, 30, 31, 31, SHD1)
    rect(a, 7, 29, 18, 31, SHD1)

    # Two sturdy driftwood drying-rack posts (`x=2..4` and `x=27..29`, `y=4..30`) + diagonal braces
    for px0, sunlit in ((2, True), (27, False)):
        for y in range(4, 30):
            px(a, px0, y, W7 if sunlit else W5)
            px(a, px0 + 1, y, W5 if sunlit else W3)
            px(a, px0 + 2, y, W2 if sunlit else W1)
        # Rope lashing at top of post (`y=5..6`)
        rect(a, px0, 5, px0 + 3, 7, G_PALE if sunlit else W8)
        # Post cap
        rect(a, px0, 3, px0 + 3, 4, W8 if sunlit else W6)

    # Horizontal top cedar cross-pole (`x=1..30, y=5..6`)
    for x in range(1, 31):
        if x not in (2, 3, 4, 27, 28, 29):
            px(a, x, 5, W8 if x % 5 != 0 else W6)
            px(a, x, 6, W3)

    # Draped catenary fishing net mesh (`x=4..27, y=7..25`) — open diamond weave!
    for x in range(4, 28):
        u = (x - 4) / 23.0
        sag_top = 6 + int(round(2.2 * math.sin(math.pi * u)))
        # Asymmetric twin-drape bottom hem
        sag_bot = 21 + int(round(4.5 * math.sin(math.pi * min(1.0, u * 1.15))))
        for y in range(sag_top, sag_bot + 1):
            if y == sag_top:
                # Thick braided headline rope
                px(a, x, y, G_PALE if x % 2 == 0 else W8)
            elif y == sag_bot:
                # Lead-weighted footrope hem
                px(a, x, y, I3 if x % 3 == 0 else W5)
            else:
                # Open diamond hemp mesh (transparent holes let wall/grass show through!)
                d1 = (x + y) % 4 == 0
                d2 = (x - y) % 4 == 0
                if d1 and d2:
                    px(a, x, y, G_PALE)  # bright hemp knot
                elif d1 or d2:
                    px(a, x, y, W8 if y < 15 else (W6 if x < 20 else W4))

    # Colorful maritime floats: red/terracotta cork floats along headline + indigo glass buoys!
    for fx, fy in [(7, 7), (12, 8), (17, 8), (22, 7)]:
        rect(a, fx, fy, fx + 2, fy + 2, R_HI1)
        px(a, fx, fy, R_HI2)
        px(a, fx + 1, fy + 1, R_DK0)
    # Round blown-glass fishing buoys hanging on net (`(9, 14)` & `(21, 15)`)
    for bx, by in [(9, 13), (21, 14)]:
        rect(a, bx, by, bx + 3, by + 3, B4)
        px(a, bx, by, B6)
        px(a, bx + 2, by + 2, B2)

    # Wicker fish-basket & coiled spare rope at foot of left post (`x=7..16, y=23..29`)
    for y in range(24, 30):
        for x in range(8, 17):
            if y == 24:
                px(a, x, y, G_PALE if x % 2 == 0 else W7)
            elif x in (8, 16) or y == 29:
                px(a, x, y, W2)
            else:
                weave = (x + y) % 2 == 0
                px(a, x, y, W7 if weave else W4)
    # Silver dried fish peeking / hanging on right side (`x=24..25, y=10..15`)
    px(a, 24, 10, B6); px(a, 25, 10, B4)
    px(a, 24, 11, P_WHT); px(a, 25, 11, B5)
    px(a, 24, 12, B6); px(a, 25, 12, B3)
    px(a, 24, 13, B4); px(a, 25, 14, B5)

    return Image.fromarray(a, mode="RGBA")


def build_c06_addon_anchor_ropes_2x1() -> Image.Image:
    """`2x1` (`32x16`) Heavy forged iron ship anchor + coiled golden hemp hawser & tar barrel."""
    a = new_canvas(2, 1)

    # Ground shadow (`y=14..15`)
    rect(a, 2, 14, 30, 16, SHD1)

    # 1) Tarred oak dock barrel on right (`x=21..29, y=2..14`)
    for y in range(2, 15):
        inset = 1 if y in (2, 3, 14) else 0
        for x in range(21 + inset, 30 - inset):
            if y in (2, 3):
                # Top wooden barrel head in 3/4 view
                c = W7 if (22 < x < 28 and y == 3) else W4
            elif y in (5, 11):
                # Forged iron barrel hoops + silver rivet
                c = I6 if x == 24 else (I3 if x < 26 else I0)
            elif x == 21 + inset:
                c = W2
            elif x == 29 - inset:
                c = W0
            else:
                c = W6 if x in (23, 24) else (W4 if x < 27 else W2)
            px(a, x, y, c)

    # 2) Thick coiled golden-hemp dock hawser rope (`x=12..22, y=7..14`)
    cx, cy = 17.0, 11.0
    for y in range(7, 15):
        for x in range(12, 23):
            d = math.hypot((x - cx) * 0.82, (y - cy) * 1.35)
            if d <= 4.3:
                ring = int(round(d * 1.6)) % 2 == 0
                if d < 1.3:
                    c = W1  # dark center hole of coil
                elif y >= 13:
                    c = W3
                elif ring:
                    c = G_PALE if x < 18 else W8
                else:
                    c = W6 if x < 18 else W4
                px(a, x, y, c)

    # 3) Heavy Forged Wrought-Iron Ship Anchor (`x=1..14, y=0..14`)
    # Top shackle ring (`x=6..9, y=0..2`)
    for rx, ry in [(7, 0), (8, 0), (6, 1), (9, 1), (7, 2), (8, 2)]:
        px(a, rx, ry, I6 if rx <= 7 else I2)
    # Wooden anchor stock crossbar (`x=2..13, y=3..4`) with iron bands
    rect(a, 2, 3, 14, 5, W6)
    rect(a, 2, 4, 14, 5, W3)
    px(a, 5, 3, I1); px(a, 10, 3, I1)
    # Vertical iron shank (`x=7..8, y=2..13`)
    for y in range(2, 14):
        px(a, 7, y, I6 if y < 11 else I4)
        px(a, 8, y, I1)
    # Curved twin iron arms & sharp triangular flukes (`x=2..13, y=9..14`)
    for x in range(3, 13):
        curve_y = 13 - abs(x - 7) // 2
        px(a, x, curve_y, I5 if x < 8 else I2)
        px(a, x, min(14, curve_y + 1), I0)
    # Left & Right broad anchor flukes (palms)
    for fx, fy, hi in [(2, 9, True), (3, 9, True), (2, 10, True), (12, 9, False), (13, 9, False), (13, 10, False)]:
        px(a, fx, fy, I7 if hi else I3)
    px(a, 1, 10, I2); px(a, 14, 10, I0)

    return Image.fromarray(a, mode="RGBA")


def build_c06_addon_fish_crates_2x1() -> Image.Image:
    """`2x1` (`32x16`) Iced wooden fish market crates brimming with crushed sea ice & silver/red fish."""
    a = new_canvas(2, 1)

    # Crisp dock shadow (`y=14..15`)
    rect(a, 1, 14, 31, 16, SHD1)

    def draw_crate(x0: int, y0: int, w: int, h: int, red_fish: bool) -> None:
        x1, y1 = x0 + w, y0 + h
        # 3/4 pine crate box: top open rim (`y0..y0+4`) + slatted front face (`y0+4..y1`)
        rect(a, x0, y0, x1, y1, W2)
        # Wooden rim frame
        rect(a, x0, y0, x1, y0 + 1, W8)
        rect(a, x0, y0, x0 + 1, y0 + 5, W8)
        rect(a, x1 - 1, y0, x1, y1, W1)
        # Crushed glistening sea ice bed (`x0+1..x1-1, y0+1..y0+5`)
        for iy in range(y0 + 1, y0 + 5):
            for ix in range(x0 + 1, x1 - 1):
                ice_hi = ((ix * 3 + iy * 5) % 4) in (0, 1)
                px(a, ix, iy, P_WHT if ice_hi else (B6 if (ix + iy) % 3 == 0 else I8))
        # Fresh catch nestled on the ice!
        if not red_fish:
            # Two silver-blue mackerel / cod diagonal on left crate
            for step in range(5):
                px(a, x0 + 2 + step, y0 + 1 + step // 2, B4 if step < 4 else B2)
                px(a, x0 + 2 + step, y0 + 2 + step // 2, P_WHT if step in (1, 2) else B6)
                px(a, x0 + 7 + step, y0 + 1 + step // 2, B5 if step < 4 else B3)
                px(a, x0 + 7 + step, y0 + 2 + step // 2, B7 if step in (1, 2) else B4)
        else:
            # Prized red sea-bream / snapper + silver herring on right crate
            for step in range(5):
                px(a, x0 + 2 + step, y0 + 1 + step // 2, R_HI1 if step < 4 else R_DK0)
                px(a, x0 + 2 + step, y0 + 2 + step // 2, P_LT2 if step == 2 else R_HI2)
                px(a, x0 + 8 + step, y0 + 2, B4 if step % 2 == 0 else P_WHT)
        # Front slatted pine boards (`y0+5..y1`) with corner iron brackets
        for sy in range(y0 + 5, y1):
            is_gap = sy in (y0 + 5, y0 + 8)
            for sx in range(x0 + 1, x1 - 1):
                if sx in (x0 + 1, x1 - 2):
                    px(a, sx, sy, W5 if sx == x0 + 1 else W3)  # vertical corner cleats
                elif is_gap:
                    px(a, sx, sy, W1)
                else:
                    px(a, sx, sy, W8 if sy == y0 + 6 else W6)
        px(a, x0 + 1, y0 + 6, I2); px(a, x1 - 2, y0 + 6, I1)

    draw_crate(1, 2, 14, 12, red_fish=False)
    draw_crate(16, 3, 14, 11, red_fish=True)

    return Image.fromarray(a, mode="RGBA")


def build_c06_sign_anchor_1x1() -> Image.Image:
    """`1x1` (`16x16`) Hanging wrought-iron bracket maritime sign with golden/iron anchor."""
    a = new_canvas(1, 1)

    # Top wrought-iron wall bracket (`x=1..13, y=1..2`) + scroll curl
    rect(a, 1, 1, 3, 6, I1)
    rect(a, 2, 2, 14, 3, I0)
    px(a, 3, 1, I4); px(a, 8, 1, I4); px(a, 13, 1, I5)
    # Twin suspension chains (`x=5` and `x=11`, `y=3..4`)
    px(a, 5, 3, I5); px(a, 11, 3, I5)
    px(a, 5, 4, I2); px(a, 11, 4, I2)

    # Shield-shaped dark-navy & oak plaque (`x=3..13, y=5..14`) with brass border
    for y in range(5, 15):
        inset = 1 if y == 13 else (2 if y == 14 else 0)
        xl, xr = 3 + inset, 13 - inset
        for x in range(xl, xr + 1):
            is_border = x in (xl, xr) or y == 5 or (y >= 13 and x in (xl + 1, xr - 1)) or y == 14
            if is_border:
                c = G_PALE if (x == xl or y == 5) else W5
            else:
                c = B1 if (x + y) % 3 != 0 else B2
            px(a, x, y, c)

    # Crisp golden ship anchor emblem centered at `x=8, y=6..12`
    px(a, 8, 6, G_PALE)                          # ring top
    rect(a, 6, 7, 11, 8, G_GOLD)                 # anchor crossbar stock
    for y in range(7, 13):
        px(a, 8, y, G_PALE if y < 11 else G_GOLD)  # vertical shank
    # Curved anchor flukes (`y=10..12`)
    px(a, 5, 10, G_PALE); px(a, 11, 10, G_GOLD)
    px(a, 6, 11, G_GOLD); px(a, 10, 11, G_GOLD)
    px(a, 7, 12, G_GOLD); px(a, 9, 12, W8)

    add_drop_shadow_1px(a, SHD2)
    return Image.fromarray(a, mode="RGBA")


def build_c06_sign_fish_1x1() -> Image.Image:
    """`1x1` (`16x16`) Hanging fish-market bracket sign with silver-blue fish icon."""
    a = new_canvas(1, 1)

    # Top wrought-iron wall bracket (`x=1..14, y=1..2`) + chains
    rect(a, 1, 1, 3, 6, I1)
    rect(a, 2, 2, 14, 3, I0)
    px(a, 4, 1, I4); px(a, 12, 1, I5)
    px(a, 5, 3, I5); px(a, 11, 3, I5)
    px(a, 5, 4, I2); px(a, 11, 4, I2)

    # Framed weathered-oak rectangular fishmonger board (`x=2..14, y=5..13`)
    rect(a, 2, 5, 15, 14, W2)
    rect(a, 2, 5, 15, 6, W7)
    rect(a, 2, 5, 3, 14, W7)
    rect(a, 3, 6, 14, 13, W1)

    # Vivid silver-blue market fish icon (`x=4..13, y=7..11`, facing left with forked tail on right!)
    # Body oval (`x=4..10, y=8..11`) + dorsal fin (`x=7..8, y=7`) + forked tail (`x=11..13, y=7..11`)
    px(a, 7, 7, B5); px(a, 8, 7, B4)
    for x in range(5, 11):
        px(a, x, 8, B6 if x <= 7 else B4)
    for x in range(4, 12):
        px(a, x, 9, P_WHT if x in (6, 7, 8) else B5)
    for x in range(5, 11):
        px(a, x, 10, P_WHT if x <= 8 else B6)
    px(a, 7, 11, B4); px(a, 8, 11, B3)
    # Forked tail (`x=12..13`)
    px(a, 12, 8, B6); px(a, 13, 7, B4)
    px(a, 12, 10, B5); px(a, 13, 11, B3)
    # Crisp dark eye (`x=5, y=9`)
    px(a, 5, 9, B0)

    add_drop_shadow_1px(a, SHD2)
    return Image.fromarray(a, mode="RGBA")


def build_c06_win_porthole_1w() -> Image.Image:
    """`1x2` (`16x32`) Brass-rimmed round nautical porthole window with transparent outer edges."""
    a = new_canvas(1, 2)

    # Keep outer margins (`x=0..1`, `x=14..15`, `y=0..7`, `y=23..31`) 100% transparent!
    cx, cy = 7.5, 14.5
    for y in range(8, 22):
        for x in range(2, 14):
            d = math.hypot(x - cx, y - cy)
            if 4.0 <= d <= 5.7:
                # Sculpted burnished-brass circular bezel (`sunlit top-left, shaded bottom-right`)
                if x + y < 21:
                    c = G_PALE if d < 4.9 else G_GOLD
                elif x + y < 24:
                    c = W8
                else:
                    c = W4 if d < 5.0 else W2
                a[y, x] = c
            elif d < 4.0:
                # Deep recessed maritime glass with warm cabin lantern glow + sky reflection
                if y == 14 or x == 7:
                    # Crossed brass storm-bar muntin
                    a[y, x] = W6 if (x + y < 22) else W3
                elif x < cx and y < cy:
                    a[y, x] = B6 if (x == 5 and y == 12) else B2
                elif d < 2.6 and y > cy - 0.5:
                    a[y, x] = G_GOLD if y == 16 else W7
                else:
                    a[y, x] = B1 if y < cy else W3

    # 4 dark-iron bolt rivets on the brass flange (N, S, W, E) + latch hinge on right
    for rx, ry in [(7, 9), (8, 20), (2, 14), (13, 15)]:
        px(a, rx, ry, W1)
    # Crisp 1px bottom-right wall drop shadow (snapshot opaque mask first so it never floods!)
    orig_op = a[:, :, 3] == 255
    for y in range(9, 23):
        for x in range(3, 15):
            if not orig_op[y, x] and (orig_op[y, x - 1] or orig_op[y - 1, x]):
                a[y, x] = SHD2

    return Image.fromarray(a, mode="RGBA")


def build_c06_addon_market_awning_4x1() -> Image.Image:
    """`4x1` (`64x16`) Maritime indigo-blue & sailcloth-cream striped harbour market awning."""
    a = new_canvas(4, 1)

    # Top timber ledger bar bolted to wall (`x=0..63, y=0..1`)
    rect(a, 0, 0, 64, 1, W6)
    rect(a, 0, 1, 64, 2, W2)

    # Sloped 3/4 striped sailcloth canopy (`y=2..11`) + scalloped valance (`y=12..14`) + shadow (`y=15`)
    for y in range(2, 15):
        # Subtle 3/4 side flare (1px inset near top, full width 0..63 below y=5)
        inset = 1 if y < 4 else 0
        for x in range(inset, 64 - inset):
            stripe = ((x + (10 - min(10, y)) // 4) // 4) % 2 == 0
            seam = ((x + (10 - min(10, y)) // 4) % 4) == 0
            if y <= 10:
                if stripe:
                    # Maritime indigo stripe
                    c = B3 if (seam or y >= 9) else (B5 if y <= 5 else B4)
                else:
                    # Bleached sailcloth cream stripe
                    c = P_WRM if seam else (P_WHT if y <= 4 else (P_LT2 if y <= 8 else P_LT0))
                px(a, x, y, c)
            elif y == 11:
                # Gold/rope piping cord along front edge
                px(a, x, y, G_PALE if x % 2 == 0 else W7)
            else:
                # Scalloped hanging valance (`y=12..14`, each 4px scallop rounds off at y=14)
                in_scallop = (x % 4) in (1, 2) or y < 14
                if in_scallop:
                    if (x // 4) % 2 == 0:
                        px(a, x, y, B4 if y == 12 else B2)
                    else:
                        px(a, x, y, P_LT1 if y == 12 else P_MID)
                elif y == 14:
                    px(a, x, y, SHD1)

    # Under-awning cast shadow across row 15
    for x in range(1, 63):
        if a[14, x, 3] == 255:
            px(a, x, 15, SHD1)

    return Image.fromarray(a, mode="RGBA")


def build_c06_addon_boat_hull_3x2() -> Image.Image:
    """`3x2` (`48x32`) Clinker-built wooden boat hull & oak ribs on shipwright sawhorse trestles."""
    a = new_canvas(3, 2)

    # Ground shadow & wood shavings under shipwright stocks (`y=28..31`)
    rect(a, 5, 29, 43, 31, SHD1)
    for sx, sy in [(10, 29), (18, 30), (31, 29), (36, 30)]:
        px(a, sx, sy, G_PALE)

    # Two heavy oak shipwright trestle stocks (`x=11..15` and `x=32..36`, `y=21..29`)
    for tx in (11, 32):
        rect(a, tx - 1, 22, tx + 6, 24, W6)
        rect(a, tx - 1, 23, tx + 6, 24, W3)
        for dy in range(6):
            px(a, tx + (0 if dy < 3 else -1), 24 + dy, W7)
            px(a, tx + 1, 24 + dy, W3)
            px(a, tx + 3, 24 + dy, W5)
            px(a, tx + 4 + (0 if dy < 3 else 1), 24 + dy, W2)

    # Curved 3/4 clinker-planked skiff hull (`x=3..44, y=7..23`) with pointed bow/stern & open rib interior!
    cx = 23.5
    for x in range(3, 45):
        u = abs(x - cx) / 20.5  # 0 at amidships -> 1.0 at bow/stern tips
        if u > 1.0:
            continue
        # Sheer line (gunwale) rises gracefully at bow & stern!
        y_top_back = int(round(10.0 - 3.2 * (u ** 1.6)))
        y_gunwale_front = int(round(14.5 - 4.2 * (u ** 1.5)))
        y_keel = int(round(23.0 - 5.5 * (u ** 1.8)))

        # Interior open boat cavity (`y_top_back .. y_gunwale_front`) showing curved oak ribs!
        for y in range(y_top_back, y_gunwale_front + 1):
            if y == y_top_back:
                px(a, x, y, W7 if x < 30 else W5)  # far gunwale rail
            else:
                is_rib = ((x - 5) % 4 == 0) and u < 0.85
                if is_rib:
                    px(a, x, y, G_PALE if y <= y_top_back + 2 else W8)
                else:
                    px(a, x, y, W2 if y > y_top_back + 2 else W3)

        # Exterior clinker cedar strakes (`y_gunwale_front .. y_keel`)
        for y in range(y_gunwale_front, y_keel + 1):
            if y == y_gunwale_front:
                px(a, x, y, G_PALE if x < 32 else W8)  # sunlit oak gunwale rub-rail!
            elif y == y_keel:
                px(a, x, y, W1)  # heavy keel timber
            else:
                strake = (y - y_gunwale_front) % 3
                shade_r = x > 34
                if strake == 0:
                    px(a, x, y, W5 if shade_r else W7)
                elif strake == 1:
                    px(a, x, y, W3 if shade_r else W6)
                else:
                    px(a, x, y, W1 if shade_r else W2)  # clinker lap shadow line!

    # Carved stempost & sternpost tips (`x=2..4` and `x=43..45`)
    for dy in range(4):
        px(a, 3 - dy // 2, 7 + dy, G_PALE)
        px(a, 4, 7 + dy, W4)
        px(a, 44 + dy // 2, 7 + dy, W6)
        px(a, 43, 7 + dy, W2)
    # Thwart bench plank across amidships (`x=21..25, y=11..13`)
    rect(a, 21, 11, 26, 13, W8)
    rect(a, 21, 13, 26, 14, W3)

    return Image.fromarray(a, mode="RGBA")


def author_all_c06_parts() -> dict[str, Path]:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    authored = {
        "c06_lighthouse_lantern_4x4": build_c06_lighthouse_lantern_4x4(),
        "c06_lighthouse_stripe_shaft_4x2": build_c06_lighthouse_stripe_shaft_4x2(),
        "c06_addon_fishing_nets_2x2": build_c06_addon_fishing_nets_2x2(),
        "c06_addon_anchor_ropes_2x1": build_c06_addon_anchor_ropes_2x1(),
        "c06_addon_fish_crates_2x1": build_c06_addon_fish_crates_2x1(),
        "c06_sign_anchor_1x1": build_c06_sign_anchor_1x1(),
        "c06_sign_fish_1x1": build_c06_sign_fish_1x1(),
        "c06_win_porthole_1w": build_c06_win_porthole_1w(),
        "c06_addon_market_awning_4x1": build_c06_addon_market_awning_4x1(),
        "c06_addon_boat_hull_3x2": build_c06_addon_boat_hull_3x2(),
    }
    saved: dict[str, Path] = {}
    for name, im in authored.items():
        saved[name] = save_verified_part(im, PARTS_DIR / f"{name}.png", check_dark0=True)
    return saved


# =============================================================================
# PART B — ASSEMBLE 10 DISTINCT HARBOUR & MARITIME BUILDING TYPES
# =============================================================================

def build_10_harbour_buildings() -> list[dict[str, Any]]:
    wt_roof_mids = ["wt_roof_mB", "wt_roof_mA"]
    wt_clap_mids = ["wt_wall_clap2f_mA", "wt_wall_clap2f_mB"]
    wt_cobble_mids = ["wt_wall_cobble1f_mA", "wt_wall_cobble1f_mB"]
    tc_roof_mids = ["tc_roof_hip_mA", "tc_roof_hip_mB"]
    tc_tim_mids = ["tc_wall_timber2f_mA", "tc_wall_timber2f_mB"]
    tc_stn_mids = ["tc_wall_stone1f_mA", "tc_wall_stone1f_mB"]
    bg_roof_mids = ["bg_roof_mA", "bg_roof_mB", "bg_roof_mA"]
    bg_brk_mids = ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"]
    bg_slt_mids = ["bg_wall_slate1f_mA", "bg_wall_slate1f_mB"]
    sl_roof_mids = ["sl_roof_hip_mA", "sl_roof_hip_mB"]
    sl_ash_mids = ["sl_wall_ashlar_mA", "sl_wall_ashlar_mB"]
    mc_roof_mids = ["mc_roof_mB", "mc_roof_mA"]
    mc_fld_mids = ["mc_wall_field1f_mA", "mc_wall_field1f_mB"]

    buildings: list[dict[str, Any]] = []

    # -------------------------------------------------------------------------
    # 1. c06_fishermans_moss_hut — 어부 이끼지붕 오두막 (7x5, 1 door -> area=35 -> small)
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c06_fishermans_moss_hut",
        "name": "어부 이끼지붕 오두막",
        "enName": "Fisherman's Moss-Roof Hut",
        "description": "이끼 낀 나무싱글 지붕과 둥근 황동 현창, 마당의 어망 건조대가 어우러진 바닷가 어부의 소박한 오두막.",
        "cat": "harbour",
        "interior": ["house"],
        "tags": [
            "항구", "부두", "어부", "오두막", "민가", "그물", "현창",
            "harbour", "port", "fisherman", "hut", "cottage", "fishing-nets", "coastal",
        ],
        "width": 7,
        "height": 5,
        "stamps": [
            # Mossy weathered-timber 5w cottage (`x=0..4, y=0..4`)
            {"macro": "ridge_span", "x": 0, "y": 0, "w": 5, "left": "wt_roof_l", "mids": ["wt_roof_mB"], "right": "wt_roof_r"},
            {"part": "mc_chimney_1x2", "x": 1, "y": 0},
            {"macro": "wall_span", "x": 0, "y": 3, "w": 5, "left": "wt_wall_cobble1f_l", "mids": wt_cobble_mids, "right": "wt_wall_cobble1f_r"},
            {"part": "mc_addon_ivy_wall_1x2", "x": 0, "y": 3},
            {"part": "cavity_single_1x2", "x": 1, "y": 3},
            {"part": "c06_sign_fish_1x1", "x": 2, "y": 3},
            {"part": "c06_win_porthole_1w", "x": 3, "y": 3},
            # Adjacent outdoor fishing-net drying rack yard (`x=5..6, y=3..4`)
            {"part": "c06_addon_fishing_nets_2x2", "x": 5, "y": 3},
        ],
        "doorEvents": [
            {"x": 1, "y": 3, "w": 1, "h": 2, "doorClosed": "door_oak_single_f0", "doorStrip": "door_oak_single_strip"},
        ],
    })

    # -------------------------------------------------------------------------
    # 2. c06_dockside_crane_workshop — 부두 선박 공방·크레인 (8x8, 1 door -> area=64 -> medium)
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c06_dockside_crane_workshop",
        "name": "부두 선박 공방·크레인",
        "enName": "Dockside Crane & Rigging Workshop",
        "description": "풍화된 판자벽 선박 수리 공방 옆 석조 부두에 목재 하역 크레인과 쇠닻·밧줄 타래가 놓인 작업장.",
        "cat": "harbour",
        "interior": ["smithy", "warehouse"],
        "tags": [
            "항구", "부두", "선착장", "공방", "대장간", "크레인", "닻", "수리소",
            "harbour", "port", "dockside", "crane", "workshop", "rigging", "anchor", "warehouse",
        ],
        "width": 8,
        "height": 8,
        "stamps": [
            # Main 2F 5w Weathered-Timber Workshop (`x=0..4, y=0..7`)
            {"macro": "ridge_span", "x": 0, "y": 0, "w": 5, "left": "wt_roof_l", "mids": ["wt_roof_mB"], "right": "wt_roof_r"},
            {"part": "cg_chimney_blast_furnace", "x": 1, "y": 0},
            {"macro": "wall_span", "x": 0, "y": 3, "w": 5, "left": "wt_wall_clap2f_l", "mids": wt_clap_mids, "right": "wt_wall_clap2f_r"},
            {"part": "wt_win_timber_lit_2w", "x": 1, "y": 3},
            {"part": "c06_win_porthole_1w", "x": 3, "y": 3},
            {"macro": "band_span", "x": 0, "y": 5, "w": 5, "left": "wt_band_l", "mids": ["wt_band_m"], "right": "wt_band_r"},
            {"macro": "wall_span", "x": 0, "y": 6, "w": 5, "left": "wt_wall_cobble1f_l", "mids": wt_cobble_mids, "right": "wt_wall_cobble1f_r"},
            {"part": "addon_lantern_lit", "x": 0, "y": 6},
            {"part": "cavity_arch_2x2", "x": 1, "y": 6},
            {"part": "c06_sign_anchor_1x1", "x": 3, "y": 6},
            {"part": "c06_addon_anchor_ropes_2x1", "x": 3, "y": 7},
            # Right 3w Cobblestone Wharf Apron & Swinging Harbour Crane (`x=5..7, y=5..7`)
            {"part": "rd_cobble_deck_mA", "x": 5, "y": 6},
            {"part": "rd_cobble_deck_mB", "x": 6, "y": 6},
            {"part": "rd_cobble_deck_mC", "x": 7, "y": 6},
            {"part": "rd_parapet_north_m_1x1", "x": 5, "y": 6},
            {"part": "rd_parapet_north_m_1x1", "x": 6, "y": 6},
            {"part": "rd_parapet_north_ne_1x1", "x": 7, "y": 6},
            {"part": "rd_cobble_deck_mD", "x": 5, "y": 7},
            {"part": "rd_cobble_deck_mA", "x": 6, "y": 7},
            {"part": "rd_cobble_deck_mB", "x": 7, "y": 7},
            {"part": "rd_parapet_east_1x1", "x": 7, "y": 7},
            {"part": "rd_parapet_south_m_1x1", "x": 5, "y": 7},
            {"part": "rd_parapet_south_m_1x1", "x": 6, "y": 7},
            {"part": "rd_parapet_south_se_1x1", "x": 7, "y": 7},
            {"part": "tc_addon_harbour_crane", "x": 5, "y": 5},
        ],
        "doorEvents": [
            {"x": 1, "y": 6, "w": 2, "h": 2, "doorClosed": "door_arch_iron_f0", "doorStrip": "door_arch_iron_strip"},
        ],
    })

    # -------------------------------------------------------------------------
    # 3. c06_twin_skybridge_customs — 쌍둥이 해관·구름다리 창고 (20x15, 2 doors -> area=150 -> xlarge)
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c06_twin_skybridge_customs",
        "name": "쌍둥이 해관·구름다리 창고",
        "enName": "Twin Skybridge Harbour Customs & Bonded Depot",
        "description": "수평 목조 구름다리(`tc_skybridge_level_4x6`)로 2층이 연결된 쌍둥이 해관 청사와 적벽돌 보세창고 복합단지.",
        "cat": "harbour",
        "interior": ["warehouse", "waiting_room"],
        "tags": [
            "항구", "부두", "해관", "세관", "창고", "구름다리", "쌍둥이", "무역",
            "harbour", "port", "customs", "warehouse", "skybridge", "twin", "trade",
        ],
        "width": 20,
        "height": 15,
        "stamps": [
            # --- Left 4-Story Timber & Stone Harbour Customs Wing (`x=0..7, y=0..14`) ---
            {"macro": "ridge_span", "x": 0, "y": 1, "w": 8, "left": "tc_roof_hip_l", "mids": tc_roof_mids, "right": "tc_roof_hip_r"},
            {"part": "tc_crown_belfry_cupola", "x": 2, "y": 0},
            {"part": "tc_addon_chimney_pair", "x": 6, "y": 0},
            # 4F Attic/Counting Loft (`y=4..5`)
            {"macro": "wall_span", "x": 0, "y": 4, "w": 8, "left": "tc_wall_timber2f_l", "mids": tc_tim_mids, "right": "tc_wall_timber2f_r"},
            {"part": "tc_win_twin_post_lit_2w", "x": 1, "y": 4},
            {"part": "tc_win_twin_post_day_2w", "x": 3, "y": 4},
            {"part": "tc_win_casement_lit_2w", "x": 5, "y": 4},
            {"macro": "band_span", "x": 0, "y": 6, "w": 8, "left": "tc_band_oak_l", "mids": ["tc_band_oak_m"], "right": "tc_band_oak_r"},
            # 3F Registry Hall (`y=7..8`)
            {"macro": "wall_span", "x": 0, "y": 7, "w": 8, "left": "tc_wall_timber2f_l", "mids": tc_tim_mids, "right": "tc_wall_timber2f_r"},
            {"part": "tc_win_flowerbox_lit_2w", "x": 1, "y": 7},
            {"part": "tc_win_leaded_tavern_2w", "x": 3, "y": 7},
            {"part": "tc_win_flowerbox_lit_2w", "x": 5, "y": 7},
            {"macro": "band_span", "x": 0, "y": 9, "w": 8, "left": "tc_band_oak_l", "mids": ["tc_band_oak_m"], "right": "tc_band_oak_r"},
            # 2F Skybridge Level (`y=10..11`)
            {"macro": "wall_span", "x": 0, "y": 10, "w": 8, "left": "tc_wall_timber2f_l", "mids": tc_tim_mids, "right": "tc_wall_timber2f_r"},
            {"part": "tc_win_twin_post_day_2w", "x": 1, "y": 10},
            {"part": "tc_win_twin_post_lit_2w", "x": 5, "y": 10},
            {"macro": "band_span", "x": 0, "y": 12, "w": 8, "left": "tc_band_oak_l", "mids": ["tc_band_oak_m"], "right": "tc_band_oak_r"},
            # 1F Quayside Customs Entrance (`y=13..14`)
            {"macro": "wall_span", "x": 0, "y": 13, "w": 8, "left": "tc_wall_stone1f_l", "mids": tc_stn_mids, "right": "tc_wall_stone1f_r"},
            {"part": "tc_win_casement_lit_1w", "x": 1, "y": 13},
            {"part": "addon_lantern_lit", "x": 2, "y": 13},
            {"part": "cavity_double_2x2", "x": 3, "y": 13},
            {"part": "c06_sign_anchor_1x1", "x": 5, "y": 13},
            {"part": "c06_addon_anchor_ropes_2x1", "x": 5, "y": 14},

            # --- Right 4-Story Brick Bonded Warehouse Wing (`x=12..19, y=1..14`) ---
            {"macro": "ridge_span", "x": 12, "y": 1, "w": 8, "left": "bg_roof_l", "mids": bg_roof_mids, "right": "bg_roof_r"},
            {"part": "bg_chimney_2x2", "x": 17, "y": 0},
            {"part": "bg_stepped_gable_4w", "x": 14, "y": 1},
            # 4F Brick Loft (`y=4..5`)
            {"macro": "wall_span", "x": 12, "y": 4, "w": 8, "left": "bg_wall_brick2f_l", "mids": bg_brk_mids, "right": "bg_wall_brick2f_r"},
            {"part": "bg_win_arch_lit_2w", "x": 13, "y": 4},
            {"part": "bg_win_arch_lit_2w", "x": 16, "y": 4},
            {"macro": "band_span", "x": 12, "y": 6, "w": 8, "left": "bg_band_l", "mids": ["bg_band_m"], "right": "bg_band_r"},
            # 3F Cargo Floor (`y=7..8`)
            {"macro": "wall_span", "x": 12, "y": 7, "w": 8, "left": "bg_wall_brick2f_l", "mids": bg_brk_mids, "right": "bg_wall_brick2f_r"},
            {"part": "bg_win_merchant_1w", "x": 13, "y": 7},
            {"part": "bg_win_balcony_2w", "x": 15, "y": 7},
            {"part": "bg_win_merchant_1w", "x": 18, "y": 7},
            {"macro": "band_span", "x": 12, "y": 9, "w": 8, "left": "bg_band_l", "mids": ["bg_band_m"], "right": "bg_band_r"},
            # 2F Skybridge Level (`y=10..11`)
            {"macro": "wall_span", "x": 12, "y": 10, "w": 8, "left": "bg_wall_brick2f_l", "mids": bg_brk_mids, "right": "bg_wall_brick2f_r"},
            {"part": "bg_win_arch_lit_2w", "x": 13, "y": 10},
            {"part": "bg_win_arch_lit_2w", "x": 16, "y": 10},
            {"macro": "band_span", "x": 12, "y": 12, "w": 8, "left": "bg_band_l", "mids": ["bg_band_m"], "right": "bg_band_r"},
            # 1F Bonded Hoist Portal & Cargo Door (`y=13..14`)
            {"macro": "wall_span", "x": 12, "y": 13, "w": 8, "left": "bg_wall_slate1f_l", "mids": bg_slt_mids, "right": "bg_wall_slate1f_r"},
            {"part": "tc_portal_customs_hoist", "x": 13, "y": 12},
            {"part": "cavity_arch_2x2", "x": 14, "y": 13},
            {"part": "c06_addon_fish_crates_2x1", "x": 17, "y": 14},

            # --- Central Level 4x6 Skybridge over Walkable Quay Alley (`x=8..11, y=9..14`) ---
            {"part": "tc_skybridge_level_4x6", "x": 8, "y": 9},
        ],
        "doorEvents": [
            {"x": 3, "y": 13, "w": 2, "h": 2, "doorClosed": "door_tavern_double_f0", "doorStrip": "door_tavern_double_strip"},
            {"x": 14, "y": 13, "w": 2, "h": 2, "doorClosed": "door_arch_iron_f0", "doorStrip": "door_arch_iron_strip"},
        ],
    })

    # -------------------------------------------------------------------------
    # 4. c06_brick_bonded_warehouse — 적벽돌 항구 보세창고 (13x9, 1 door -> area=117 -> large)
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c06_brick_bonded_warehouse",
        "name": "적벽돌 항구 보세창고",
        "enName": "Red-Brick Harbour Bonded Warehouse",
        "description": "계단식 적벽돌 박공과 세관 도르래 출입구, 부두 하역 크레인·화물 상자를 갖춘 대형 보세창고.",
        "cat": "harbour",
        "interior": ["warehouse"],
        "tags": [
            "항구", "부두", "창고", "보세창고", "적벽돌", "크레인", "화물", "무역",
            "harbour", "port", "warehouse", "bonded", "brick", "hoist", "crane", "cargo",
        ],
        "width": 13,
        "height": 9,
        "stamps": [
            # Sturdy 10w Brick Guild Port Warehouse (`x=0..9, y=0..8`)
            {"macro": "ridge_span", "x": 0, "y": 1, "w": 10, "left": "bg_roof_l", "mids": bg_roof_mids, "right": "bg_roof_r"},
            {"part": "bg_chimney_2x2", "x": 1, "y": 0},
            {"part": "bg_stepped_gable_4w", "x": 3, "y": 1},
            {"macro": "wall_span", "x": 0, "y": 4, "w": 10, "left": "bg_wall_brick2f_l", "mids": bg_brk_mids, "right": "bg_wall_brick2f_r"},
            {"part": "bg_win_arch_lit_2w", "x": 1, "y": 4},
            {"part": "bg_win_merchant_1w", "x": 4, "y": 4},
            {"part": "bg_win_merchant_1w", "x": 5, "y": 4},
            {"part": "bg_win_arch_lit_2w", "x": 7, "y": 4},
            {"macro": "band_span", "x": 0, "y": 6, "w": 10, "left": "bg_band_l", "mids": ["bg_band_m"], "right": "bg_band_r"},
            {"macro": "wall_span", "x": 0, "y": 7, "w": 10, "left": "bg_wall_slate1f_l", "mids": bg_slt_mids, "right": "bg_wall_slate1f_r"},
            {"part": "win_shutter_closed", "x": 1, "y": 7},
            {"part": "tc_portal_customs_hoist", "x": 3, "y": 6},
            {"part": "cavity_arch_2x2", "x": 4, "y": 7},
            {"part": "win_shutter_closed", "x": 7, "y": 7},
            {"part": "c06_addon_fish_crates_2x1", "x": 1, "y": 8},
            {"part": "c06_addon_anchor_ropes_2x1", "x": 7, "y": 8},
            # Right 3w Dockside Crane Apron (`x=10..12, y=6..8`)
            {"part": "rd_cobble_deck_mA", "x": 10, "y": 7},
            {"part": "rd_cobble_deck_mB", "x": 11, "y": 7},
            {"part": "rd_cobble_deck_mC", "x": 12, "y": 7},
            {"part": "rd_parapet_north_m_1x1", "x": 10, "y": 7},
            {"part": "rd_parapet_north_m_1x1", "x": 11, "y": 7},
            {"part": "rd_parapet_north_ne_1x1", "x": 12, "y": 7},
            {"part": "rd_cobble_deck_mD", "x": 10, "y": 8},
            {"part": "rd_cobble_deck_mA", "x": 11, "y": 8},
            {"part": "rd_cobble_deck_mB", "x": 12, "y": 8},
            {"part": "rd_parapet_east_1x1", "x": 12, "y": 8},
            {"part": "rd_parapet_south_m_1x1", "x": 10, "y": 8},
            {"part": "rd_parapet_south_m_1x1", "x": 11, "y": 8},
            {"part": "rd_parapet_south_se_1x1", "x": 12, "y": 8},
            {"part": "tc_addon_harbour_crane", "x": 10, "y": 6},
        ],
        "doorEvents": [
            {"x": 4, "y": 7, "w": 2, "h": 2, "doorClosed": "door_arch_iron_f0", "doorStrip": "door_arch_iron_strip"},
        ],
    })

    # -------------------------------------------------------------------------
    # 5. c06_coastal_stone_lighthouse — 해안 석조 등대 (6x11, 1 door -> area=66 -> medium) [FEATURED GIF!]
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c06_coastal_stone_lighthouse",
        "name": "해안 석조 등대",
        "enName": "Coastal Striped Stone Lighthouse",
        "description": "붉은 줄무늬 회벽 원통 탑신 위에 철제 난간 전망대와 황금빛 등명실·청동 구리 지붕이 빛나는 해안 등대.",
        "cat": "harbour",
        "interior": ["waiting_room"],
        "tags": [
            "항구", "해안", "등대", "망루", "표지", "선착장", "바다",
            "harbour", "port", "lighthouse", "beacon", "coastal", "tower", "maritime",
        ],
        "width": 6,
        "height": 11,
        "stamps": [
            # Continuous 6x2 cut-stone headland seawall promenade (`x=0..5, y=9..10`) under the cylinder!
            {"part": "rd_cobble_deck_mA", "x": 0, "y": 9},
            {"part": "rd_cobble_deck_mB", "x": 1, "y": 9},
            {"part": "rd_cobble_deck_mC", "x": 4, "y": 9},
            {"part": "rd_cobble_deck_mD", "x": 5, "y": 9},
            {"part": "rd_parapet_north_nw_1x1", "x": 0, "y": 9},
            {"part": "rd_parapet_north_m_1x1", "x": 1, "y": 9},
            {"part": "rd_parapet_north_m_1x1", "x": 4, "y": 9},
            {"part": "rd_parapet_north_ne_1x1", "x": 5, "y": 9},
            {"part": "rd_cobble_deck_mC", "x": 0, "y": 10},
            {"part": "rd_cobble_deck_mD", "x": 1, "y": 10},
            {"part": "rd_cobble_deck_mA", "x": 4, "y": 10},
            {"part": "rd_cobble_deck_mB", "x": 5, "y": 10},
            {"part": "rd_parapet_south_sw_1x1", "x": 0, "y": 10},
            {"part": "rd_parapet_south_m_1x1", "x": 1, "y": 10},
            {"part": "rd_parapet_south_m_1x1", "x": 4, "y": 10},
            {"part": "rd_parapet_south_se_1x1", "x": 5, "y": 10},
            # Tall cylindrical striped stone lighthouse (`x=1..4, y=0..10`)
            {"part": "sl_tower_base_cylinder_cavity_4x3", "x": 1, "y": 8},
            {"part": "c06_lighthouse_stripe_shaft_4x2", "x": 1, "y": 6},
            {"part": "c06_lighthouse_stripe_shaft_4x2", "x": 1, "y": 4},
            {"part": "c06_lighthouse_lantern_4x4", "x": 1, "y": 0},
            # Maritime lantern, anchor sign & dock hawser on headland terrace
            {"part": "addon_lantern_lit", "x": 1, "y": 9},
            {"part": "c06_sign_anchor_1x1", "x": 4, "y": 9},
            {"part": "c06_addon_anchor_ropes_2x1", "x": 4, "y": 10},
        ],
        "doorEvents": [
            {"x": 2, "y": 9, "w": 2, "h": 2, "doorClosed": "door_arch_iron_f0", "doorStrip": "door_arch_iron_strip"},
        ],
    })

    # -------------------------------------------------------------------------
    # 6. c06_shipwright_boathouse — 조선소·건조선박 공방 (16x9, 2 doors -> area=72 -> large)
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c06_shipwright_boathouse",
        "name": "조선소·건조선박 공방",
        "enName": "Shipwright's Slipway Boathouse",
        "description": "넓은 쌍둥이 선대 아치문과 좌측 목재 가건물(lean-to), 우측 야외 건조 중인 목선 선체가 있는 조선소.",
        "cat": "harbour",
        "interior": ["smithy", "warehouse"],
        "tags": [
            "항구", "부두", "조선소", "선박", "보트하우스", "공방", "창고",
            "harbour", "port", "shipyard", "shipwright", "boathouse", "slipway", "smithy", "warehouse",
        ],
        "width": 16,
        "height": 9,
        "stamps": [
            # Left Timber Lean-To Shed (`x=0..1, y=4..8`)
            {"part": "lf_leanto_roof_l_2w", "x": 0, "y": 4},
            {"part": "lf_leanto_barrels_l_2w", "x": 0, "y": 7},
            # Main Long Timber Shipwright Boathouse (`x=2..12, y=0..8`)
            {"macro": "ridge_span", "x": 2, "y": 0, "w": 11, "left": "wt_roof_l", "mids": wt_roof_mids, "right": "wt_roof_r"},
            {"part": "wt_chimney_stone_2x2", "x": 2, "y": 0},
            {"part": "tc_gable_front_4w", "x": 4, "y": 1},
            {"part": "tc_gable_front_4w", "x": 8, "y": 1},
            {"macro": "wall_span", "x": 2, "y": 3, "w": 11, "left": "wt_wall_clap2f_l", "mids": wt_clap_mids, "right": "wt_wall_clap2f_r"},
            {"part": "wt_win_net_shutter_2w", "x": 3, "y": 3},
            {"part": "c06_win_porthole_1w", "x": 6, "y": 3},
            {"part": "c06_win_porthole_1w", "x": 8, "y": 3},
            {"part": "wt_win_timber_lit_2w", "x": 10, "y": 3},
            {"macro": "band_span", "x": 2, "y": 5, "w": 11, "left": "wt_band_l", "mids": ["wt_band_m"], "right": "wt_band_r"},
            {"macro": "band_span", "x": 2, "y": 6, "w": 11, "left": "tc_band_oak_l", "mids": ["tc_band_oak_m"], "right": "tc_band_oak_r"},
            {"macro": "wall_span", "x": 2, "y": 7, "w": 11, "left": "wt_wall_cobble1f_l", "mids": wt_cobble_mids, "right": "wt_wall_cobble1f_r"},
            # Twin broad arched slipway doors (`x=4..5` and `x=8..9`)
            {"part": "addon_lantern_lit", "x": 3, "y": 7},
            {"part": "cavity_arch_2x2", "x": 4, "y": 7},
            {"part": "c06_sign_anchor_1x1", "x": 6, "y": 7},
            {"part": "addon_lantern_lit", "x": 7, "y": 7},
            {"part": "cavity_arch_2x2", "x": 8, "y": 7},
            {"part": "c06_addon_anchor_ropes_2x1", "x": 10, "y": 8},
            # Right Outdoor Shipwright Stocks with Wooden Boat Hull (`x=13..15, y=7..8`)
            {"part": "c06_addon_boat_hull_3x2", "x": 13, "y": 7},
        ],
        "doorEvents": [
            {"x": 4, "y": 7, "w": 2, "h": 2, "doorClosed": "door_arch_iron_f0", "doorStrip": "door_arch_iron_strip"},
            {"x": 8, "y": 7, "w": 2, "h": 2, "doorClosed": "door_arch_iron_f0", "doorStrip": "door_arch_iron_strip"},
        ],
    })

    # -------------------------------------------------------------------------
    # 7. c06_open_fish_market — 어시장 개방형 경매장 (13x8, 1 door -> area=104 -> large)
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c06_open_fish_market",
        "name": "어시장 개방형 경매장",
        "enName": "Open-Air Harbour Fish Market & Auction Hall",
        "description": "파란 줄무늬 차양 아래 개방형 아케이드 매대와 얼음 채운 생선 상자, 물고기 간판이 늘어선 활기찬 어시장.",
        "cat": "harbour",
        "interior": ["shop"],
        "tags": [
            "항구", "부두", "어시장", "수산시장", "경매장", "상점", "생선", "시장",
            "harbour", "port", "fish-market", "market", "shop", "auction", "arcade",
        ],
        "width": 13,
        "height": 8,
        "stamps": [
            {"macro": "ridge_span", "x": 0, "y": 0, "w": 13, "left": "tc_roof_hip_l", "mids": tc_roof_mids, "right": "tc_roof_hip_r"},
            {"part": "ci_crown_weathervane_2x2", "x": 6, "y": 0},
            {"part": "tc_gable_front_4w", "x": 4, "y": 1},
            # 2F Auctioneer Loft (`y=3..4`)
            {"macro": "wall_span", "x": 0, "y": 3, "w": 13, "left": "wt_wall_clap2f_l", "mids": wt_clap_mids, "right": "wt_wall_clap2f_r"},
            {"part": "wt_win_net_shutter_2w", "x": 1, "y": 3},
            {"part": "tc_win_twin_post_lit_2w", "x": 4, "y": 3},
            {"part": "c06_win_porthole_1w", "x": 7, "y": 3},
            {"part": "wt_win_net_shutter_2w", "x": 9, "y": 3},
            # Striped Maritime Canvas Awnings over Open Arcade Bays (`y=5`)
            {"macro": "band_span", "x": 0, "y": 5, "w": 13, "left": "wt_band_l", "mids": ["wt_band_m"], "right": "wt_band_r"},
            {"part": "c06_addon_market_awning_4x1", "x": 0, "y": 5},
            {"part": "c06_addon_market_awning_4x1", "x": 9, "y": 5},
            # 1F Open Fish-Stall Arcades (`x=0..3` & `x=9..12`) + Central Porch Entrance (`x=4..8`)
            {"part": "tc_arcade_market_bayA", "x": 0, "y": 6},
            {"part": "c06_addon_fish_crates_2x1", "x": 0, "y": 7},
            {"macro": "wall_span", "x": 4, "y": 6, "w": 5, "left": "wt_wall_cobble1f_l", "mids": wt_cobble_mids, "right": "wt_wall_cobble1f_r"},
            {"part": "wt_porch_roof_4w", "x": 4, "y": 6},
            {"part": "cavity_double_2x2", "x": 5, "y": 6},
            {"part": "c06_sign_fish_1x1", "x": 8, "y": 6},
            {"part": "tc_arcade_market_bayB", "x": 9, "y": 6},
            {"part": "c06_addon_fish_crates_2x1", "x": 11, "y": 7},
        ],
        "doorEvents": [
            {"x": 5, "y": 6, "w": 2, "h": 2, "doorClosed": "door_tavern_double_f0", "doorStrip": "door_tavern_double_strip"},
        ],
    })

    # -------------------------------------------------------------------------
    # 8. c06_port_authority_office — 항만 관리소·세관 (8x8, 1 door -> area=64 -> medium)
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c06_port_authority_office",
        "name": "항만 관리소·세관",
        "enName": "Port Authority & Harbourmaster Office",
        "description": "시계 종탑 큐폴라가 솟은 청회색 슬레이트 지붕과 정교한 마름돌 벽, 닻 현판이 걸린 공식 항만 관리청.",
        "cat": "harbour",
        "interior": ["waiting_room", "great_hall"],
        "tags": [
            "항구", "항만관리소", "세관", "관청", "시계탑", "선착장", "해관",
            "harbour", "port", "port-authority", "customs", "office", "harbourmaster", "civic",
        ],
        "width": 8,
        "height": 8,
        "stamps": [
            {"macro": "ridge_span", "x": 0, "y": 1, "w": 8, "left": "sl_roof_hip_l", "mids": sl_roof_mids, "right": "sl_roof_hip_r"},
            {"part": "tc_crown_belfry_cupola", "x": 2, "y": 0},
            {"macro": "wall_span", "x": 0, "y": 4, "w": 8, "left": "sl_wall_ashlar_l", "mids": sl_ash_mids, "right": "sl_wall_ashlar_r"},
            {"part": "sl_win_ashlar_lit_2w", "x": 1, "y": 4},
            {"part": "c06_win_porthole_1w", "x": 3, "y": 4},
            {"part": "c06_win_porthole_1w", "x": 4, "y": 4},
            {"part": "sl_win_ashlar_lit_2w", "x": 5, "y": 4},
            {"macro": "wall_span", "x": 0, "y": 6, "w": 8, "left": "sl_wall_plinth_l", "mids": ["sl_wall_plinth_m"], "right": "sl_wall_plinth_r"},
            {"part": "sl_win_balustrade_1w", "x": 1, "y": 6},
            {"part": "c06_sign_anchor_1x1", "x": 2, "y": 6},
            {"part": "cavity_double_2x2", "x": 3, "y": 6},
            {"part": "addon_lantern_lit", "x": 5, "y": 6},
            {"part": "sl_win_balustrade_1w", "x": 6, "y": 6},
        ],
        "doorEvents": [
            {"x": 3, "y": 6, "w": 2, "h": 2, "doorClosed": "door_tavern_double_f0", "doorStrip": "door_tavern_double_strip"},
        ],
    })

    # -------------------------------------------------------------------------
    # 9. c06_lighthouse_keepers_house — 등대지기 사택·망루 (12x10, 1 door -> area=120 -> large)
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c06_lighthouse_keepers_house",
        "name": "등대지기 사택·망루",
        "enName": "Lighthouse Keeper's Cottage & Watchtower",
        "description": "담쟁이 낀 아늑한 석조 사택이 해안 줄무늬 등대 망루와 한 몸으로 이어진 등대지기의 관사.",
        "cat": "harbour",
        "interior": ["house", "waiting_room"],
        "tags": [
            "항구", "해안", "등대", "등대지기", "사택", "망루", "집",
            "harbour", "port", "lighthouse", "keeper", "cottage", "watchtower", "house",
        ],
        "width": 12,
        "height": 10,
        "stamps": [
            # Left Cozy Mossy-Cobble Keeper's Cottage (`x=0..6, y=3..9`) tucked seamlessly behind cylinder at x=6
            {"macro": "ridge_span", "x": 0, "y": 4, "w": 7, "left": "mc_roof_l", "mids": mc_roof_mids, "right": "mc_roof_r"},
            {"part": "mc_chimney_1x2", "x": 1, "y": 3},
            {"macro": "band_span", "x": 0, "y": 7, "w": 7, "left": "mc_band_l", "mids": ["mc_band_m"], "right": "mc_band_m"},
            {"macro": "wall_span", "x": 0, "y": 8, "w": 7, "left": "mc_wall_field1f_l", "mids": mc_fld_mids, "right": "mc_wall_field1f_mB"},
            {"part": "mc_addon_ivy_wall_1x2", "x": 0, "y": 8},
            {"part": "addon_lantern_lit", "x": 1, "y": 8},
            {"part": "cavity_single_1x2", "x": 2, "y": 8},
            {"part": "c06_sign_anchor_1x1", "x": 3, "y": 8},
            {"part": "mc_win_ivy_lit_2w", "x": 4, "y": 8},
            # Vertical AO shadow where cottage meets attached coastal watchtower/lighthouse (`x=6..9, y=0..9`)
            {"part": "ao_seam_left_1x6", "x": 6, "y": 4},
            {"part": "sl_base_cylinder_4w", "x": 6, "y": 8},
            {"part": "sl_wall_cylinder_shutter_4w", "x": 6, "y": 6},
            {"part": "c06_lighthouse_stripe_shaft_4x2", "x": 6, "y": 4},
            {"part": "c06_lighthouse_lantern_4x4", "x": 6, "y": 0},
            # Outdoor fishing-net drying rack cleanly beside the stone lighthouse (`x=10..11, y=8..9`)
            {"part": "c06_addon_fishing_nets_2x2", "x": 10, "y": 8},
        ],
        "doorEvents": [
            {"x": 2, "y": 8, "w": 1, "h": 2, "doorClosed": "door_oak_single_f0", "doorStrip": "door_oak_single_strip"},
        ],
    })

    # -------------------------------------------------------------------------
    # 10. c06_maritime_trading_co — 해상 무역상회 본관 (16x11, 1 door -> area=176 -> xlarge)
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c06_maritime_trading_co",
        "name": "해상 무역상회 본관",
        "enName": "Grand Maritime Trading Company Headquarters",
        "description": "화려한 계단식 박공과 쌍둥이 상회 깃발, 종탑 큐폴라·하역 크레인을 거느린 대항해 무역상회 본관.",
        "cat": "harbour",
        "interior": ["shop", "great_hall"],
        "tags": [
            "항구", "부두", "무역상회", "상단", "길드", "본관", "상점", "대청",
            "harbour", "port", "trading-company", "merchant", "guild", "headquarters", "shop", "great-hall",
        ],
        "width": 16,
        "height": 11,
        "stamps": [
            # Grand 13w 3-Story Merchant Headquarters (`x=0..12, y=0..10`)
            {"macro": "ridge_span", "x": 0, "y": 1, "w": 13, "left": "bg_roof_l", "mids": bg_roof_mids, "right": "bg_roof_r"},
            {"part": "bg_chimney_2x2", "x": 1, "y": 0},
            {"part": "bg_stepped_gable_4w", "x": 4, "y": 1},
            {"part": "tc_crown_belfry_cupola", "x": 8, "y": 0},
            # 3F Chartroom & Counting Hall (`y=4..5`)
            {"macro": "wall_span", "x": 0, "y": 4, "w": 13, "left": "bg_wall_brick2f_l", "mids": bg_brk_mids, "right": "bg_wall_brick2f_r"},
            {"part": "bg_win_arch_lit_2w", "x": 1, "y": 4},
            {"part": "bg_win_balcony_2w", "x": 5, "y": 4},
            {"part": "bg_win_arch_lit_2w", "x": 8, "y": 4},
            {"part": "c06_win_porthole_1w", "x": 11, "y": 4},
            {"macro": "band_span", "x": 0, "y": 6, "w": 13, "left": "bg_band_l", "mids": ["bg_band_m"], "right": "bg_band_r"},
            # 2F Executive Gallery + Twin Banners (`y=7..8`)
            {"macro": "wall_span", "x": 0, "y": 7, "w": 13, "left": "bg_wall_brick2f_l", "mids": bg_brk_mids, "right": "bg_wall_brick2f_r"},
            {"part": "bg_win_arch_lit_2w", "x": 1, "y": 7},
            {"part": "tc2_banner_guild_1x2", "x": 4, "y": 7},
            {"part": "rm_win_juliette_lit_2w", "x": 5, "y": 7},
            {"part": "tc2_banner_crest_alt_1x2", "x": 7, "y": 7},
            {"part": "bg_win_arch_lit_2w", "x": 8, "y": 7},
            {"part": "bg_win_merchant_1w", "x": 11, "y": 7},
            # 1F Grand Trading Exchange Entrance (`y=9..10`)
            {"macro": "wall_span", "x": 0, "y": 9, "w": 13, "left": "bg_wall_slate1f_l", "mids": bg_slt_mids, "right": "bg_wall_slate1f_r"},
            {"part": "tc_win_shop_awning_2w", "x": 1, "y": 9},
            {"part": "c06_sign_anchor_1x1", "x": 3, "y": 9},
            {"part": "wt_porch_roof_4w", "x": 4, "y": 9},
            {"part": "cavity_double_2x2", "x": 5, "y": 9},
            {"part": "addon_lantern_lit", "x": 8, "y": 9},
            {"part": "tc_win_shop_awning_2w", "x": 9, "y": 9},
            {"part": "c06_addon_anchor_ropes_2x1", "x": 11, "y": 10},
            # Right Stepped Wharf Crane & Cargo Terrace (`x=13..15, y=8..10`)
            {"part": "rd_cobble_deck_mA", "x": 13, "y": 9},
            {"part": "rd_cobble_deck_mB", "x": 14, "y": 9},
            {"part": "rd_cobble_deck_mC", "x": 15, "y": 9},
            {"part": "rd_parapet_north_m_1x1", "x": 13, "y": 9},
            {"part": "rd_parapet_north_m_1x1", "x": 14, "y": 9},
            {"part": "rd_parapet_north_ne_1x1", "x": 15, "y": 9},
            {"part": "rd_cobble_deck_mD", "x": 13, "y": 10},
            {"part": "rd_cobble_deck_mA", "x": 14, "y": 10},
            {"part": "rd_cobble_deck_mB", "x": 15, "y": 10},
            {"part": "rd_parapet_east_1x1", "x": 15, "y": 10},
            {"part": "rd_parapet_south_m_1x1", "x": 13, "y": 10},
            {"part": "rd_parapet_south_m_1x1", "x": 14, "y": 10},
            {"part": "rd_parapet_south_se_1x1", "x": 15, "y": 10},
            {"part": "tc_addon_harbour_crane", "x": 13, "y": 8},
            {"part": "c06_addon_fish_crates_2x1", "x": 13, "y": 10},
        ],
        "doorEvents": [
            {"x": 5, "y": 9, "w": 2, "h": 2, "doorClosed": "door_tavern_double_f0", "doorStrip": "door_tavern_double_strip"},
        ],
    })

    return buildings


def main() -> None:
    saved_parts = author_all_c06_parts()
    print(f"[cat06] Authored & verified {len(saved_parts)} signature maritime parts in {PARTS_DIR}")

    lib = UnifiedPartLibrary([PARTS_DIR])
    buildings = build_10_harbour_buildings()
    pack_doc = emit_pack_outputs(
        PACK_SLUG,
        PACK_TITLE,
        OUT_DIR,
        buildings,
        lib,
        featured_gif_index=4,
    )
    print(
        f"[cat06] Emitted {pack_doc['typesCount']} harbour buildings "
        f"({pack_doc['unique2LayerTiles']} unique 2-layer tiles, "
        f"pv={pack_doc['pvErrors']}, overlap={pack_doc['overlapErrors']})"
    )
    for b in pack_doc["buildings"]:
        print(f"  - {b['id']:30s} {b['width']:2d}x{b['height']:2d}  tier={b['tier']:6s}  doors={len(b['doorEvents'])}  dual={b['dualCells']}")


if __name__ == "__main__":
    main()
