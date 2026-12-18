#!/usr/bin/env python3
"""Category 04 (`cat04_crafts_industry` — 대장간·방앗간·장인 공방 10종) Builder.

Authors 10 iconic 16px modular craft & industrial parts (`c04_*`) strictly in the
locked 91-color Beodeul palette (`pv=0`, `av=0`, `#000000=0px`) and assembles 10
genuinely distinct 2-layer RPG Maker craft & industry buildings with animated hero doors.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image

REPO = Path(__file__).resolve().parents[4]
if str(REPO / "harness/building-gen") not in sys.path:
    sys.path.insert(0, str(REPO / "harness/building-gen"))

from building_gen.assemble import _expand_macro
from building_gen.catalog100_lib import (
    BGEN_ROOT,
    UnifiedPartLibrary,
    compute_kit_tier,
    emit_pack_outputs,
    pal_color,
    save_verified_part,
)

OUT_DIR = BGEN_ROOT / "catalog100" / "cat04_crafts_industry"
PARTS_DIR = OUT_DIR / "parts"

TR = (0, 0, 0, 0)

# ---------------------------------------------------------------------------
# Locked 91-color Beodeul Palette Swatches (ZERO #000000)
# ---------------------------------------------------------------------------
# Warm dark outlines & interior shadows
K0 = pal_color("#130d06")
K1 = pal_color("#1e150a")
K2 = pal_color("#22150c")

# Oak / Timber / Bark ramp
W0 = pal_color("#22150c")
W1 = pal_color("#312210")
W2 = pal_color("#452a17")
W3 = pal_color("#573921")
W4 = pal_color("#6f4725")
W5 = pal_color("#885a26")
W6 = pal_color("#ae6930")
W7 = pal_color("#c69250")

# Iron / Steel / Stone grey ramp
S0 = pal_color("#262729")
S1 = pal_color("#37383c")
S2 = pal_color("#4b4b52")
S3 = pal_color("#5a5b62")
S4 = pal_color("#797a84")
S5 = pal_color("#929491")
S6 = pal_color("#a8aaa7")
S7 = pal_color("#c5c7c4")
S8 = pal_color("#dee0dd")
SW = pal_color("#f7fdff")

# Cream Canvas / Limestone / Burlap Plaster ramp
P0 = pal_color("#867972")
P1 = pal_color("#9a8c81")
P2 = pal_color("#ad9d94")
P3 = pal_color("#bcaaa0")
P4 = pal_color("#c8b5a8")
P5 = pal_color("#e5d4c3")
P6 = pal_color("#ebd5c5")
P7 = pal_color("#f4ddcc")

# Brick / Terracotta / Fire / Gold ramp
B0 = pal_color("#341826")
B1 = pal_color("#502120")
B2 = pal_color("#6b2c2b")
B3 = pal_color("#7f3433")
B4 = pal_color("#923b3a")
B5 = pal_color("#9b5d2b")
B6 = pal_color("#b85530")
B7 = pal_color("#c87937")
F_RED = pal_color("#a40100")
F_ORG = pal_color("#c97a33")
F_GLD = pal_color("#fbc10d")
F_CRM = pal_color("#f0df97")

# Water / Slate / Celadon / Hops foliage
WT_DEEP = pal_color("#071528")
WT_NAVY = pal_color("#212d42")
WT_SLAT = pal_color("#374243")
WT_MUTE = pal_color("#5b6667")
WT_TEAL = pal_color("#3fa2ae")

G0 = pal_color("#3f723e")
G1 = pal_color("#618c3b")
G2 = pal_color("#7aa34b")
G3 = pal_color("#8bb14e")


def new_canvas(tw: int, th: int) -> np.ndarray:
    return np.zeros((th * 16, tw * 16, 4), dtype=np.uint8)


def px(a: np.ndarray, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    if 0 <= y < a.shape[0] and 0 <= x < a.shape[1]:
        a[y, x] = col


def rect(a: np.ndarray, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
    x0 = max(0, x0)
    y0 = max(0, y0)
    x1 = min(a.shape[1], x1)
    y1 = min(a.shape[0], y1)
    if x1 > x0 and y1 > y0:
        a[y0:y1, x0:x1] = col


def hline(a: np.ndarray, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
    rect(a, x0, y, x1 + 1, y + 1, col)


def vline(a: np.ndarray, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
    rect(a, x, y0, x + 1, y1 + 1, col)


def ensure_non_opaque_cells(a: np.ndarray) -> None:
    """Guarantee every 16x16 sub-tile of an overlay part has >=1 transparent pixel so it stays in upper layer."""
    h, w, _ = a.shape
    for ty in range(h // 16):
        for tx in range(w // 16):
            sub = a[ty * 16 : (ty + 1) * 16, tx * 16 : (tx + 1) * 16, 3]
            if (sub == 255).all():
                a[ty * 16, tx * 16] = TR


# ===========================================================================
# PART A — 10 SIGNATURE CRAFT & INDUSTRIAL PARTS (`c04_*`)
# ===========================================================================


def paint_cobble_pad(a: np.ndarray, x0: int, x1: int, y_bot: int) -> None:
    """Organic bevel-edged dark stone cobble base apron (transparent corners so it blends on any terrain)."""
    hline(a, x0 + 2, x1 - 2, y_bot, K1)
    for x in range(x0 + 1, x1):
        joint = (x % 5 == 0)
        px(a, x, y_bot - 1, S0 if joint else S2)
    for x in range(x0 + 2, x1 - 1):
        joint = ((x + 2) % 5 == 0)
        px(a, x, y_bot - 2, S1 if joint else (S4 if x % 2 == 0 else S3))


def build_c04_windmill_sails_4x4() -> Image.Image:
    """`4x4` (64x64) Iconic 4-blade X-lattice medieval windmill sails + cream canvas sheets + windshaft cap boss."""
    a = new_canvas(4, 4)
    cx, cy = 31.5, 33.0

    # 1) Projected wooden cap gablet / windshaft collar housing (`x=25..38, y=26..40`) + soft cap cast shadow
    for y in range(26, 41):
        for x in range(25, 40):
            dx, dy = x - cx, y - cy
            if abs(dx) <= 6.5 and -6.5 <= dy <= 7.0:
                if dx > 4.5 or dy > 5.0:
                    px(a, x, y, S0)
                elif dy < -4.0:
                    px(a, x, y, S2 if abs(dx) < 4.5 else W1)
                else:
                    px(a, x, y, W2 if dx > 0 else W4)
    hline(a, 26, 37, 25, W5)
    hline(a, 27, 36, 24, S4)

    # 2) Four 45-degree diagonal arms (`NW`, `NE`, `SE`, `SW`) in classic pinwheel rotational symmetry!
    arms = [
        (-1, -1, 1, -1),   # NW arm -> cream sail billows toward NE
        (1, -1, 1, 1),     # NE arm -> cream sail billows toward SE
        (1, 1, -1, 1),     # SE arm -> cream sail billows toward SW
        (-1, 1, -1, -1),   # SW arm -> cream sail billows toward NW
    ]

    inv_sqrt2 = 1.0 / math.sqrt(2.0)
    for y in range(1, 63):
        for x in range(1, 63):
            rx = x - cx
            ry = y - cy
            for ux_i, uy_i, nx_i, ny_i in arms:
                ux, uy = ux_i * inv_sqrt2, uy_i * inv_sqrt2
                nx, ny = nx_i * inv_sqrt2, ny_i * inv_sqrt2
                u = rx * ux + ry * uy
                v = rx * nx + ry * ny

                if u < 3.8 or u > 39.5:
                    continue

                # Subtle 1px cast shadow right under inner spar (u=5..18)
                if 5.0 <= u <= 18.0 and -3.0 <= v < -1.9 and y > cy - 4:
                    if a[y, x, 3] == 0:
                        px(a, x, y, K2)
                    continue

                # Leading-edge short wooden lattice rungs (`u=8..37.5`, `v in [-2.5 .. -0.85]`)
                if 8.0 <= u <= 37.5 and -2.6 <= v < -0.85:
                    rung_mod = u % 4.0
                    is_outer_rail = -2.5 <= v <= -1.6 and 8.5 <= u <= 37.0
                    is_rung = rung_mod < 1.15
                    if is_outer_rail or is_rung:
                        px(a, x, y, W5 if (x + y) % 2 == 0 else W3)
                    continue

                # Main heavy oak whip spar (`v in [-0.85 .. +1.05]`, `u=3.8..39.5`)
                if -0.85 <= v <= 1.05:
                    if u >= 38.3:
                        px(a, x, y, W1)
                    elif v < -0.2:
                        px(a, x, y, W7 if (ux_i + uy_i <= 0) else W6)
                    elif v < 0.45:
                        px(a, x, y, W5 if u < 29 else W4)
                    else:
                        px(a, x, y, W1)
                    continue

                # Trailing side: Billowing cream-linen sailcloth over wooden lattice (`u=7.5..37.8`, `v=1.05..8.4`)
                sail_w = 8.4
                if u < 10.0:
                    sail_w = 5.5 + (u - 7.5) * 1.15
                elif u > 33.5:
                    sail_w = 8.4 - (u - 33.5) * 0.85

                if 7.5 <= u <= 37.8 and 1.05 < v <= sail_w:
                    rung_phase = u % 4.5
                    is_hemline = (v >= sail_w - 1.05) or (u <= 8.4) or (u >= 36.8)
                    is_stitch_rib = rung_phase < 0.95
                    is_mid_batten = abs(v - (1.0 + sail_w * 0.52)) < 0.55

                    if is_hemline:
                        px(a, x, y, W2 if (v >= sail_w - 0.6 or u >= 37.1) else P1)
                    elif is_stitch_rib:
                        px(a, x, y, P2 if v < 5.2 else P1)
                    elif is_mid_batten:
                        px(a, x, y, P3 if y < cy else P2)
                    else:
                        sun_score = (-rx * 0.03) + (-ry * 0.04) + (0.35 if v < 5.0 else -0.15)
                        if sun_score > 0.45:
                            px(a, x, y, P7)
                        elif sun_score > 0.05:
                            px(a, x, y, P6)
                        elif sun_score > -0.45:
                            px(a, x, y, P5)
                        else:
                            px(a, x, y, P4)

    # 3) Central Iron-Bound Oak Windshaft Boss (`r <= 5.2` around `(31.5, 33.0)`)
    for y in range(26, 40):
        for x in range(25, 39):
            d = math.hypot(x - cx, y - cy)
            if d <= 5.3:
                if d >= 4.2:
                    px(a, x, y, S0 if (x + y > 64) else S2)
                elif d >= 2.8:
                    px(a, x, y, W6 if (x + y < 63) else W3)
                elif d >= 1.4:
                    px(a, x, y, S5 if (x <= 31 and y <= 33) else S2)
                else:
                    px(a, x, y, F_CRM if (x == 31 and y == 33) else F_GLD)

    ensure_non_opaque_cells(a)
    return Image.fromarray(a, mode="RGBA")


def build_c04_waterwheel_side_2x3() -> Image.Image:
    """`2x3` (32x48) 3/4 foreshortened wooden paddle waterwheel + wall sluice gate + splashing tailrace."""
    a = new_canvas(2, 3)

    # 1) Stone & iron axle pillow-block mounted onto right mill wall (`x=6..13, y=20..28`)
    rect(a, 7, 20, 14, 28, S2)
    hline(a, 7, 13, 20, S5)
    hline(a, 7, 13, 27, S0)
    vline(a, 7, 20, 27, S4)
    rect(a, 6, 21, 7, 28, K2)

    # 2) Stone-arched wall sluice outlet (`x=6..13, y=1..8`) + wooden headrace flume (`x=10..24, y=3..8`)
    rect(a, 6, 2, 13, 8, S2)
    hline(a, 7, 12, 1, S5)
    vline(a, 6, 2, 7, S4)
    rect(a, 8, 3, 13, 7, K0)   # dark sluice mouth inside wall
    rect(a, 10, 4, 24, 8, W3)
    hline(a, 10, 23, 3, W6)    # sunlit wooden chute lip
    hline(a, 10, 23, 7, W1)
    # Diagonal timber support strut bolted back to wall (`x=9..15, y=8..14`)
    for i in range(6):
        px(a, 9 + i, 13 - i, W4)
        px(a, 10 + i, 13 - i, W1)
    # Bright rushing millstream emerging from stone sluice mouth (`x=9..24, y=4..5`)
    for x in range(9, 25):
        px(a, x, 4, SW if x % 4 == 0 else WT_TEAL)
        px(a, x, 5, P7 if x % 5 == 2 else WT_SLAT)

    # 3) Low stone tailrace trough at bottom (`x=10..30, y=41..47`, grounded flush at y=46..47)
    rect(a, 10, 42, 30, 47, S2)
    hline(a, 10, 29, 41, S5)
    hline(a, 10, 29, 46, S0)
    hline(a, 11, 29, 47, K1)
    # Swirling water & white foam inside tailrace basin (`x=12..28, y=43..45`)
    for x in range(12, 29):
        px(a, x, 43, SW if x in (16, 17, 21, 22, 25) else WT_TEAL)
        px(a, x, 44, S8 if x in (15, 20, 24, 26) else WT_SLAT)
        px(a, x, 45, WT_NAVY)

    # 4) 3/4 Foreshortened Double-Rimmed Wooden Paddle Wheel (`cy=24.0`, `ry=17.5`)
    # Inner rim centered at `cx_in=15.5`, outer rim centered at `cx_out=21.5` (`6px` paddle width!)
    cy = 24.0
    ry = 17.5
    rx_in = 4.2
    rx_out = 4.6
    cx_in = 15.5
    cx_out = 21.5

    # Back half of spokes & back rim (`cos(theta) < 0`, i.e., curving behind axle toward north/wall)
    for deg in range(100, 265, 3):
        rad = math.radians(deg)
        xi = int(round(cx_in + rx_in * math.cos(rad)))
        yi = int(round(cy + ry * math.sin(rad)))
        xo = int(round(cx_out + rx_out * math.cos(rad)))
        yo = int(round(cy + ry * math.sin(rad)))
        px(a, xi, yi, W2)
        px(a, xo, yo, W2)
        if deg in (120, 165, 210, 255):
            # Back paddle board
            hline(a, min(xi, xo), max(xi, xo), yi, W1)

    # Heavy oak drive-shaft axle connecting wall bearing (`x=9`) through inner & outer hubs (`x=23`)
    rect(a, 9, 22, 23, 26, W4)
    hline(a, 9, 22, 22, W6)
    hline(a, 9, 22, 25, W1)
    vline(a, 13, 21, 26, S1)  # iron collar at wall

    # Radial oak spokes on outer & inner wheel faces (8 spokes every 45 deg)
    for sp_deg in range(0, 360, 45):
        rad = math.radians(sp_deg)
        for t in range(2, 16):
            frac = t / 16.0
            sx = int(round(cx_out + rx_out * frac * math.cos(rad)))
            sy = int(round(cy + ry * frac * math.sin(rad)))
            px(a, sx, sy, W5 if sy < cy else W3)

    # Front half of inner & outer oak rims (`deg = -88 .. +88`, facing camera/east!) + 9 crisp wooden paddles!
    for deg in range(-92, 93, 2):
        rad = math.radians(deg)
        xi = int(round(cx_in + rx_in * math.cos(rad)))
        yi = int(round(cy + ry * math.sin(rad)))
        xo = int(round(cx_out + rx_out * math.cos(rad)))
        yo = int(round(cy + ry * math.sin(rad)))
        rim_col = W7 if yi < 16 else (W6 if yi < 28 else (W4 if yi < 36 else W2))
        px(a, xi, yi, W3 if yi >= 26 else W5)
        px(a, xi - 1, yi, W1)
        px(a, xo, yo, rim_col)
        px(a, xo + 1, yo, W1)

    # Horizontal 3/4 wooden float-paddles spanning between inner & outer rims (`9` distinct steps!)
    for p_deg in (-80, -58, -36, -14, 8, 30, 52, 74):
        rad = math.radians(p_deg)
        xi = int(round(cx_in + rx_in * math.cos(rad)))
        xo = int(round(cx_out + rx_out * math.cos(rad)))
        py = int(round(cy + ry * math.sin(rad)))
        top_c = W7 if p_deg < 0 else (W6 if p_deg < 35 else W4)
        bot_c = W3 if p_deg < 20 else W1
        hline(a, xi, xo, py, top_c)
        if py + 1 < 44:
            hline(a, xi, xo, py + 1, bot_c)

    # Outer forged-iron hub boss (`x=20..23, y=22..26`)
    rect(a, 20, 22, 24, 26, S2)
    rect(a, 21, 23, 23, 25, S6)
    px(a, 21, 23, SW)

    # 5) Cascading water curtain & foam droplets spilling off chute (`x=22..29, y=5..43`) over outer paddles!
    for y in range(5, 44):
        x_fall = 23 + int((y - 5) * 0.12)
        if y < 14:
            px(a, x_fall, y, SW if y % 2 == 0 else WT_TEAL)
            px(a, x_fall + 1, y, WT_TEAL if y % 3 != 0 else S8)
        elif y % 3 != 2:
            px(a, x_fall + 1, y, SW if y % 4 == 0 else WT_TEAL)
            if y % 2 == 0:
                px(a, x_fall + 2, y, S8 if y > 34 else WT_MUTE)
    # Splash droplets above tailrace (`y=38..42`)
    for sx, sy in ((19, 41), (27, 39), (28, 41), (26, 42), (16, 42)):
        px(a, sx, sy, SW)

    ensure_non_opaque_cells(a)
    return Image.fromarray(a, mode="RGBA")


def build_c04_addon_anvil_forge_2x2() -> Image.Image:
    """`2x2` (32x32) Glowing outdoor coal forge hearth + steel horn anvil on oak stump + quench barrel."""
    a = new_canvas(2, 2)
    paint_cobble_pad(a, 0, 31, 31)

    # 1) Raised stone & brick coal forge hearth (`x=1..16, y=5..30`)
    # Short stone hood/chimney backsplash (`x=2..13, y=4..14`)
    rect(a, 3, 4, 13, 14, S2)
    hline(a, 2, 13, 4, S5)
    hline(a, 2, 13, 5, S3)
    vline(a, 3, 5, 14, S4)
    vline(a, 12, 5, 14, S0)
    # Forge table & brick base (`x=1..16, y=14..30`)
    rect(a, 1, 14, 16, 30, B2)
    hline(a, 1, 15, 14, S5)
    hline(a, 1, 15, 15, S3)
    vline(a, 1, 14, 29, S4)
    vline(a, 15, 14, 29, K2)
    hline(a, 1, 16, 29, S0)
    hline(a, 2, 16, 30, K1)
    # Small arched ash pit under hearth (`x=5..11, y=22..29`)
    rect(a, 5, 23, 11, 29, K0)
    hline(a, 6, 10, 22, S1)
    px(a, 7, 27, F_RED)
    px(a, 8, 28, F_ORG)
    # Glowing coal bed (`x=3..14, y=12..18`)
    rect(a, 3, 13, 14, 18, B1)
    rect(a, 4, 13, 13, 17, F_RED)
    rect(a, 5, 13, 12, 16, F_ORG)
    rect(a, 6, 14, 11, 16, F_GLD)
    px(a, 7, 14, F_CRM)
    px(a, 8, 14, SW)
    px(a, 9, 15, F_CRM)
    # Dark coal nuggets around rim
    for cx_c, cy_c in ((4, 13), (12, 13), (4, 16), (13, 16), (6, 12), (10, 12)):
        px(a, cx_c, cy_c, S0)

    # 2) Iron-hooped oak quench barrel (`x=22..30, y=12..28`)
    for y in range(13, 28):
        for x in range(22, 30):
            if y in (16, 23):
                col = S4 if x < 26 else S1  # iron hoops
            elif x in (22, 23):
                col = W6
            elif x in (24, 25, 26):
                col = W4
            else:
                col = W2
            px(a, x, y, col)
    hline(a, 23, 28, 12, W6)
    hline(a, 23, 28, 13, WT_TEAL)
    px(a, 24, 13, SW)
    px(a, 27, 13, WT_SLAT)
    hline(a, 22, 29, 28, K2)

    # 3) Classic horned steel blacksmith anvil (`x=12..25, y=17..30`) in foreground!
    # Stout oak tree-stump block (`x=15..22, y=23..30`)
    rect(a, 15, 23, 23, 30, W4)
    vline(a, 15, 23, 29, W6)
    vline(a, 16, 23, 29, W5)
    vline(a, 21, 23, 29, W2)
    vline(a, 22, 23, 29, W1)
    hline(a, 14, 23, 30, K1)
    # Iron anvil foot & waist (`x=15..22, y=20..23`)
    hline(a, 14, 23, 23, S1)
    rect(a, 16, 20, 21, 23, S2)
    vline(a, 17, 20, 22, S4)
    # Polished steel anvil face (`x=15..24, y=18..19`) + tapered left horn (`x=11..15, y=18..19`)
    hline(a, 14, 24, 18, S8)
    hline(a, 15, 24, 19, S5)
    px(a, 16, 18, SW)
    px(a, 17, 18, SW)
    # Pointed horn pointing left (`x=11..14`)
    px(a, 11, 19, S5)
    px(a, 12, 18, S7); px(a, 12, 19, S3)
    px(a, 13, 18, S8); px(a, 13, 19, S4)
    # Glowing orange iron bar & smith's hammer resting on anvil!
    hline(a, 18, 22, 17, F_GLD)
    px(a, 22, 17, F_RED)
    px(a, 20, 16, S1)

    ensure_non_opaque_cells(a)
    return Image.fromarray(a, mode="RGBA")


def build_c04_addon_pottery_kiln_2x2() -> Image.Image:
    """`2x2` (32x32) Rounded brick beehive pottery/glass kiln with blazing fire mouth + glazed pots."""
    a = new_canvas(2, 2)
    paint_cobble_pad(a, 1, 31, 31)

    # 1) Top brick vent chimney throat (`x=10..17, y=1..6`)
    rect(a, 10, 2, 18, 6, B3)
    hline(a, 9, 18, 2, P3)
    hline(a, 11, 16, 1, F_ORG)  # warm kiln heat shimmer inside crown
    px(a, 13, 1, F_GLD)
    vline(a, 10, 3, 5, B6)
    vline(a, 17, 3, 5, B0)

    # 2) Domed Beehive Terracotta-Brick Body (`cx=13.5`, `y=5..29`, `x=2..25`)
    cx = 13.5
    for y in range(5, 30):
        # Smooth beehive profile: dome top (`y=5..18`) + cylindrical base (`y=18..29`)
        if y < 19:
            t = (19 - y) / 14.0
            hw = 11.2 * math.sqrt(max(0.08, 1.0 - 0.78 * t * t))
        else:
            hw = 11.2
        xl = int(round(cx - hw))
        xr = int(round(cx + hw))
        course = y // 3
        is_mortar = (y % 3 == 0)
        is_iron_band = y in (11, 18)

        for x in range(xl, xr + 1):
            if x == xl:
                px(a, x, y, W2)
            elif x == xr:
                px(a, x, y, B0)
            elif is_iron_band:
                px(a, x, y, S5 if x < cx - 2 else (S3 if x < cx + 4 else S0))
            elif is_mortar:
                px(a, x, y, P2 if x < cx + 2 else P0)
            else:
                joint = ((x + (course % 2) * 3) % 5 == 0)
                if joint:
                    px(a, x, y, B1)
                elif x < cx - 3:
                    px(a, x, y, B7 if (x + course) % 2 == 0 else B6)
                elif x < cx + 3:
                    px(a, x, y, B5 if (x + course) % 2 == 0 else B4)
                else:
                    px(a, x, y, B3 if x < xr - 2 else B2)

    # Ground plinth & shadow (`y=29..30`)
    hline(a, 2, 26, 29, S1)
    hline(a, 3, 27, 30, K1)

    # 3) Arched stone-rimmed fire mouth (`x=7..20, y=18..29`) with warm kiln fire!
    for y in range(18, 29):
        for x in range(7, 20):
            dx = x - 13.0
            dy = max(0.0, 22.0 - y)
            d_arch = math.hypot(dx, dy * 1.15)
            if y >= 22 and abs(dx) <= 5.5 or (y < 22 and d_arch <= 5.6):
                if abs(dx) >= 4.2 or (y < 22 and d_arch >= 4.2):
                    # Pale firebrick arch voussoirs
                    px(a, x, y, P5 if dx < 0 else P1)
                else:
                    # Blazing interior kiln chamber (`#130d06` top -> `#a40100` -> `#fbc10d` -> `#f0df97` core!)
                    if y <= 21:
                        px(a, x, y, B1 if y == 20 else F_RED)
                    elif y <= 24:
                        px(a, x, y, F_ORG if abs(dx) < 2.5 else F_RED)
                    elif y <= 27:
                        px(a, x, y, F_CRM if (abs(dx) <= 1.2 and y == 26) else (F_GLD if abs(dx) <= 2.6 else F_ORG))
                    else:
                        px(a, x, y, W1)  # hearth sill

    # 4) Two freshly fired glazed ceramic amphora/pots cooling on right (`x=23..30, y=20..30`)
    # Tall terracotta jar (`x=23..27, y=20..29`)
    hline(a, 24, 26, 20, B7)
    rect(a, 23, 22, 28, 28, B6)
    vline(a, 24, 22, 27, F_ORG)
    vline(a, 27, 22, 28, B2)
    hline(a, 24, 27, 28, B1)
    # Celadon-teal glazed pot (`x=26..30, y=24..30`)
    hline(a, 27, 29, 24, P6)
    rect(a, 26, 25, 31, 29, WT_TEAL)
    px(a, 27, 26, SW)
    vline(a, 30, 25, 29, WT_SLAT)
    hline(a, 26, 30, 30, K2)

    ensure_non_opaque_cells(a)
    return Image.fromarray(a, mode="RGBA")


def build_c04_addon_lumber_logs_2x1() -> Image.Image:
    """`2x1` (32x16) Pyramid stack of peeled timber logs + sawn oak planks + X-frame sawbuck & steel saw."""
    a = new_canvas(2, 1)
    paint_cobble_pad(a, 0, 31, 15)

    def draw_log_end_and_barrel(x_end: int, y_top: int, length: int) -> None:
        # Bark barrel body extending right (`x_end+3 .. x_end+length`)
        rect(a, x_end + 2, y_top, x_end + length, y_top + 4, W4)
        hline(a, x_end + 2, x_end + length - 1, y_top, W6)
        hline(a, x_end + 2, x_end + length - 1, y_top + 3, W1)
        # Circular pale-gold cut end-grain (`4x4` at `x_end..x_end+3, y_top..y_top+3`)
        rect(a, x_end, y_top, x_end + 4, y_top + 4, W2)
        rect(a, x_end + 1, y_top + 1, x_end + 3, y_top + 3, F_CRM)
        px(a, x_end + 2, y_top + 2, W6)

    # Bottom row of 3 logs (`y=11..14`), middle row of 2 logs (`y=8..11`), top sawn golden planks (`y=4..7`)
    draw_log_end_and_barrel(1, 11, 15)
    draw_log_end_and_barrel(6, 11, 13)
    draw_log_end_and_barrel(3, 8, 15)
    # Neat stack of freshly sawn golden-oak planks on top (`x=2..18, y=4..7`)
    rect(a, 2, 4, 18, 6, W7)
    hline(a, 2, 17, 4, F_CRM)
    hline(a, 2, 17, 6, W5)
    hline(a, 2, 17, 7, W2)
    vline(a, 7, 4, 7, S2)   # iron binding strap
    vline(a, 14, 4, 7, S2)

    # Right (`x=19..30, y=3..14`): Carpenter's X-frame sawbuck + half-sawn beam + steel crosscut saw!
    # Beam on sawbuck (`x=19..30, y=6..8`)
    rect(a, 19, 6, 30, 9, W6)
    hline(a, 19, 29, 6, F_CRM)
    hline(a, 19, 29, 8, W3)
    # Front & rear X-legs (`x=20..24` and `x=25..29`, `y=5..14`)
    for bx in (20, 25):
        for i in range(9):
            px(a, bx + (i // 2), 6 + i, W5)
            px(a, bx + 4 - (i // 2), 6 + i, W3)
    # Angled bright-steel handsaw blade cutting midway (`x=23..28, y=2..10`)
    px(a, 23, 2, W5); px(a, 24, 2, W2)  # wooden saw handle
    px(a, 23, 3, W6)
    for i in range(6):
        px(a, 24 + (i // 2), 4 + i, SW if i < 3 else S7)
        px(a, 25 + (i // 2), 4 + i, S4)

    ensure_non_opaque_cells(a)
    return Image.fromarray(a, mode="RGBA")


def build_c04_addon_stone_blocks_2x1() -> Image.Image:
    """`2x1` (32x16) Dressed cream-limestone ashlar blocks + fluted column drum + mason's chisel bench."""
    a = new_canvas(2, 1)
    paint_cobble_pad(a, 0, 31, 15)

    # 1) Left (`x=1..17, y=3..14`): Dressed ashlar blocks on timber pallet
    hline(a, 1, 17, 14, W2)
    # Bottom ashlar blocks (`x=1..9, y=9..13` and `x=10..17, y=9..13`)
    rect(a, 1, 9, 9, 14, P5)
    hline(a, 1, 8, 9, P7)
    vline(a, 1, 9, 13, P6)
    vline(a, 8, 9, 13, P1)
    hline(a, 1, 8, 13, P0)

    rect(a, 9, 9, 17, 14, S7)
    hline(a, 9, 16, 9, S8)
    vline(a, 16, 9, 13, S4)
    hline(a, 9, 16, 13, S2)

    # Upper carved fluted limestone block / column drum (`x=3..14, y=3..8`)
    rect(a, 3, 4, 14, 9, P5)
    hline(a, 3, 13, 3, P7)
    hline(a, 3, 13, 8, P1)
    for fx in (5, 7, 9, 11):
        vline(a, fx, 4, 7, P2)
        vline(a, fx - 1, 4, 7, P7)
    vline(a, 13, 4, 8, P0)

    # 2) Right (`x=18..30, y=4..14`): Heavy oak banker workbench + relief stone + mallet & chisel
    # Thick oak bench top (`x=18..30, y=8..10`) + legs (`x=19..20`, `x=28..29`)
    rect(a, 18, 8, 30, 10, W6)
    hline(a, 18, 29, 8, W7)
    hline(a, 18, 29, 10, W2)
    rect(a, 19, 10, 21, 15, W4)
    rect(a, 27, 10, 29, 15, W3)
    # Half-carved stone relief slab on bench (`x=19..25, y=4..7`)
    rect(a, 19, 4, 26, 8, S8)
    rect(a, 20, 5, 25, 7, P4)
    px(a, 22, 6, P7)
    vline(a, 25, 4, 7, S4)
    # Mason's wooden mallet & steel chisel (`x=26..29, y=5..7`) + white marble chips on ground
    rect(a, 27, 5, 30, 7, W5)
    px(a, 26, 7, SW)
    px(a, 25, 7, S6)
    for cx_d in (17, 22, 25):
        px(a, cx_d, 14, P7)

    ensure_non_opaque_cells(a)
    return Image.fromarray(a, mode="RGBA")


def build_c04_sign_smithy_1x1() -> Image.Image:
    """`1x1` (16x16) Hanging wrought-iron smithy sign with bright steel anvil & golden hammer."""
    a = new_canvas(1, 1)

    # Wall mounting plate (`x=1..2, y=1..7`) + top wrought-iron scroll bar (`x=1..14, y=2..3`)
    vline(a, 1, 1, 7, S1)
    vline(a, 2, 2, 6, S4)
    hline(a, 2, 13, 2, S1)
    hline(a, 2, 12, 3, K2)
    px(a, 14, 1, F_GLD)  # brass finial curl
    px(a, 14, 2, S3)
    # Hanging chains (`x=5` and `x=11`, `y=3..4`)
    px(a, 5, 3, S5); px(a, 5, 4, S1)
    px(a, 11, 3, S5); px(a, 11, 4, S1)

    # Shield plaque (`x=3..13, y=5..14`) + 1px wall drop shadow (`x=14, y=6..14`, `y=15, x=5..13`)
    vline(a, 14, 6, 13, K2)
    hline(a, 5, 12, 15, K2)
    rect(a, 3, 5, 14, 13, WT_DEEP)
    hline(a, 4, 12, 13, WT_DEEP)
    hline(a, 6, 10, 14, S0)
    # Warm bronze/gold shield border
    hline(a, 3, 13, 5, W7)
    vline(a, 3, 5, 12, W6)
    vline(a, 13, 5, 12, W3)
    hline(a, 4, 12, 13, W4)
    hline(a, 6, 10, 14, W2)

    # Crisp Anvil + Hammer emblem inside (`x=5..11, y=6..12`)
    # Golden hammer angled above anvil (`y=6..8`)
    px(a, 7, 6, SW); px(a, 8, 6, S7); px(a, 9, 6, S5)  # steel hammer head
    px(a, 8, 7, F_GLD); px(a, 9, 8, W7)                 # handle
    # Bright steel horned anvil (`x=5..11, y=9..12`)
    px(a, 5, 10, S6)                                    # horn
    hline(a, 6, 11, 9, SW)                              # polished anvil face
    hline(a, 6, 11, 10, S6)
    rect(a, 7, 11, 10, 12, S4)                          # waist
    hline(a, 6, 10, 12, S7)                             # base

    ensure_non_opaque_cells(a)
    return Image.fromarray(a, mode="RGBA")


def build_c04_sign_brewery_1x1() -> Image.Image:
    """`1x1` (16x16) Hanging brewery tavern sign with golden oak cask, iron hoops, foam & green hop leaf."""
    a = new_canvas(1, 1)

    # Wrought-iron bracket (`x=1..14, y=1..4`)
    vline(a, 1, 1, 7, S1)
    vline(a, 2, 2, 6, S4)
    hline(a, 2, 13, 2, S1)
    px(a, 14, 1, F_GLD)
    px(a, 14, 2, S3)
    px(a, 5, 3, S5); px(a, 5, 4, S1)
    px(a, 11, 3, S5); px(a, 11, 4, S1)

    # Plump hanging oak cask sign (`x=3..13, y=5..14`) + 1px drop shadow
    vline(a, 14, 7, 13, K2)
    hline(a, 5, 12, 15, K2)
    for y in range(5, 15):
        xl = 4 if y in (5, 14) else 3
        xr = 12 if y in (5, 14) else 13
        for x in range(xl, xr + 1):
            if y in (7, 12):
                # Iron barrel hoops
                px(a, x, y, S6 if x < 8 else (S3 if x < 11 else S1))
            elif y in (5, 14):
                px(a, x, y, W5 if x < 9 else W2)
            elif x <= xl + 1:
                px(a, x, y, W7)
            elif x <= 8:
                px(a, x, y, W6)
            elif x <= 10:
                px(a, x, y, W4)
            else:
                px(a, x, y, W2)

    # Frothy white ale foam crown (`x=6..10, y=4..5`) + bright green hop cone (`x=10..12, y=8..11`)!
    hline(a, 6, 9, 5, SW)
    px(a, 7, 4, SW); px(a, 8, 4, P7)
    px(a, 7, 9, F_GLD); px(a, 8, 9, F_CRM)  # brass bung/spigot in center
    # Green hop cone cluster on right side of cask
    px(a, 10, 8, G3); px(a, 11, 8, G2)
    px(a, 10, 9, G2); px(a, 11, 9, G3); px(a, 12, 9, G1)
    px(a, 11, 10, G1); px(a, 10, 10, G0)

    ensure_non_opaque_cells(a)
    return Image.fromarray(a, mode="RGBA")


def build_c04_chimney_smokestack_2x2() -> Image.Image:
    """`2x2` (32x32) Heavy tapered brick & iron industrial furnace smokestack with glowing flue throat."""
    a = new_canvas(2, 2)

    # 1) Corbeled cast-iron & stone crown (`x=5..26, y=1..7`) with 3/4 glowing furnace flue interior!
    rect(a, 6, 2, 26, 7, S2)
    hline(a, 5, 26, 3, S5)
    hline(a, 5, 26, 4, S3)
    hline(a, 5, 26, 6, S0)
    # Top 3/4 flue opening (`x=8..23, y=2..4`) showing glowing orange furnace updraft!
    hline(a, 7, 24, 1, S4)
    rect(a, 8, 2, 24, 4, B0)
    hline(a, 10, 21, 3, F_RED)
    hline(a, 12, 19, 3, F_ORG)
    px(a, 14, 3, F_GLD); px(a, 15, 3, F_GLD)

    # 2) Heavy slightly-tapered Flemish-brick industrial shaft (`y=7..27`, widening from `x=7..24` to `x=5..26`)
    for y in range(7, 28):
        pad = (y - 7) // 10  # 0 -> 1 -> 2px taper
        xl = 7 - pad
        xr = 24 + pad
        is_collar = y in (12, 13, 20, 21)
        is_mortar = (y % 3 == 0)
        course = y // 3

        for x in range(xl, xr + 1):
            if x == xl:
                px(a, x, y, W2)
            elif x == xr:
                px(a, x, y, K1)
            elif is_collar:
                # Riveted heavy wrought-iron tension collar
                if y in (12, 20) and x % 4 == 2:
                    px(a, x, y, S7)  # iron rivet highlight
                else:
                    px(a, x, y, S4 if x < 14 else (S2 if x < 20 else S0))
            elif is_mortar:
                px(a, x, y, P2 if x < 16 else P0)
            else:
                joint = ((x + (course % 2) * 3) % 5 == 0)
                if joint:
                    px(a, x, y, B1)
                elif x < 12:
                    px(a, x, y, B7 if (x + course) % 2 == 0 else B6)
                elif x < 19:
                    px(a, x, y, B4 if (x + course) % 2 == 0 else B3)
                else:
                    px(a, x, y, B2 if x < xr - 2 else B1)

    # 3) Stepped lead/stone roof flashing apron (`x=4..27, y=27..30`) + 3/4 east roof cast shadow
    rect(a, 4, 27, 28, 30, S3)
    hline(a, 4, 27, 27, S6)
    hline(a, 4, 27, 29, S1)
    hline(a, 5, 28, 30, S0)
    # East roof shadow (`x=26..29, y=19..30`)
    for y in range(19, 30):
        for x in range(26, min(30, 27 + (y - 19) // 3)):
            if a[y, x, 3] == 0:
                px(a, x, y, S0)

    ensure_non_opaque_cells(a)
    return Image.fromarray(a, mode="RGBA")


def build_c04_addon_grain_sacks_2x1() -> Image.Image:
    """`2x1` (32x16) Plump tied cream-burlap flour/grain sacks + open golden-wheat wooden bushel tub."""
    a = new_canvas(2, 1)

    hline(a, 2, 29, 15, K2)

    def draw_sack(x0: int, y0: int, w: int, h: int, open_wheat: bool = False) -> None:
        # Tied top ears / neck (`y0..y0+2`)
        mid = x0 + w // 2
        if open_wheat:
            hline(a, x0 + 1, x0 + w - 2, y0 + 1, P6)
            hline(a, x0 + 2, x0 + w - 3, y0 + 2, F_GLD)
            px(a, mid, y0 + 1, F_CRM)
        else:
            px(a, mid - 2, y0, P6); px(a, mid + 1, y0, P4)
            hline(a, mid - 2, mid + 1, y0 + 1, P5)
            hline(a, mid - 2, mid + 1, y0 + 2, B4)  # red-hemp twine tie!
        # Plump rounded burlap body (`y0+3 .. y0+h-1`)
        for y in range(y0 + 3, y0 + h):
            bulge = 1 if (y0 + 5 <= y <= y0 + h - 2) else 0
            xl = x0 - bulge
            xr = x0 + w - 1 + bulge
            for x in range(xl, xr + 1):
                if x == xl or y == y0 + h - 1:
                    px(a, x, y, P1 if x == xl else P0)
                elif x == xr:
                    px(a, x, y, P0)
                elif x < mid:
                    px(a, x, y, P7 if y < y0 + 7 else P6)
                elif x == mid and y % 2 == 0:
                    px(a, x, y, P3)  # burlap stitch seam
                else:
                    px(a, x, y, P4 if x < xr - 1 else P2)

    # Rear sack (`x=7..15, y=1..13`), left plump flour sack (`x=2..10, y=3..15`), center open wheat sack (`x=11..19, y=4..15`)
    draw_sack(7, 1, 8, 12, open_wheat=False)
    draw_sack(2, 3, 8, 12, open_wheat=False)
    draw_sack(11, 4, 8, 11, open_wheat=True)

    # Right (`x=20..29, y=6..15`): Wooden grain measure bushel tub overflowing with golden wheat!
    for y in range(8, 15):
        for x in range(20, 30):
            if y in (10, 13):
                px(a, x, y, S4 if x < 25 else S1)  # iron bands
            elif x <= 22:
                px(a, x, y, W6)
            elif x <= 26:
                px(a, x, y, W4)
            else:
                px(a, x, y, W2)
    # Golden grain heap on top (`x=21..28, y=5..8`)
    hline(a, 22, 27, 5, F_CRM)
    hline(a, 21, 28, 6, F_GLD)
    hline(a, 20, 29, 7, F_ORG)
    px(a, 24, 6, SW)

    ensure_non_opaque_cells(a)
    return Image.fromarray(a, mode="RGBA")


def author_all_c04_parts() -> list[Path]:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    specs = [
        ("c04_windmill_sails_4x4.png", build_c04_windmill_sails_4x4()),
        ("c04_waterwheel_side_2x3.png", build_c04_waterwheel_side_2x3()),
        ("c04_addon_anvil_forge_2x2.png", build_c04_addon_anvil_forge_2x2()),
        ("c04_addon_pottery_kiln_2x2.png", build_c04_addon_pottery_kiln_2x2()),
        ("c04_addon_lumber_logs_2x1.png", build_c04_addon_lumber_logs_2x1()),
        ("c04_addon_stone_blocks_2x1.png", build_c04_addon_stone_blocks_2x1()),
        ("c04_sign_smithy_1x1.png", build_c04_sign_smithy_1x1()),
        ("c04_sign_brewery_1x1.png", build_c04_sign_brewery_1x1()),
        ("c04_chimney_smokestack_2x2.png", build_c04_chimney_smokestack_2x2()),
        ("c04_addon_grain_sacks_2x1.png", build_c04_addon_grain_sacks_2x1()),
    ]
    saved: list[Path] = []
    for fname, im in specs:
        saved.append(save_verified_part(im, PARTS_DIR / fname))
    return saved


# ===========================================================================
# PART B — 10 DISTINCT CRAFT & INDUSTRY BUILDING RECIPES (`cat: "town"`)
# ===========================================================================


def build_catalog_entries() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = [
        # -------------------------------------------------------------------
        # 1. c04_village_smithy — 화덕·모루 마을 대장간 (10x7 = 70 -> medium)
        # -------------------------------------------------------------------
        {
            "id": "c04_village_smithy",
            "name": "화덕·모루 마을 대장간",
            "enName": "Village Anvil & Hearth Smithy",
            "description": "활활 타오르는 석탄 화덕 아케이드와 야외 모루·담금질 물통 작업장, 망치·모루 철제 간판과 묵직한 벽돌 연통을 갖춘 마을 대장간.",
            "cat": "town",
            "interior": ["smithy"],
            "tags": [
                "대장간", "화덕", "모루", "무기점", "철공소", "장인", "공방",
                "smithy", "forge", "blacksmith", "anvil", "weaponsmith", "craft", "industry",
            ],
            "width": 10,
            "height": 7,
            "stamps": [
                {"part": "c04_chimney_smokestack_2x2", "x": 2, "y": 0},
                {
                    "macro": "ridge_span",
                    "x": 0,
                    "y": 1,
                    "w": 8,
                    "left": "tc_roof_hip_l",
                    "mids": ["tc_roof_hip_mA", "tc_roof_hip_mB"],
                    "right": "tc_roof_hip_r",
                },
                {"part": "ci_dormer_terracotta_2x2", "x": 5, "y": 1},
                {
                    "macro": "band_span",
                    "x": 0,
                    "y": 4,
                    "w": 8,
                    "left": "tc_band_oak_l",
                    "mids": ["tc_band_oak_m"],
                    "right": "tc_band_oak_r",
                },
                {
                    "macro": "wall_span",
                    "x": 0,
                    "y": 5,
                    "w": 8,
                    "left": "tc_wall_stone1f_l",
                    "mids": ["tc_wall_stone1f_mA", "tc_wall_stone1f_mB"],
                    "right": "tc_wall_stone1f_r",
                },
                {"part": "tc_arcade_forge_bay", "x": 1, "y": 5},
                {"part": "cavity_arch_2x2", "x": 5, "y": 5},
                {"part": "c04_sign_smithy_1x1", "x": 7, "y": 5},
                # Outdoor side forge & anvil workyard on organic cobble base (x=8..9, y=5..6)
                {"part": "c04_addon_anvil_forge_2x2", "x": 8, "y": 5},
            ],
            "doorEvents": [
                {
                    "x": 5,
                    "y": 5,
                    "w": 2,
                    "h": 2,
                    "cavity": "cavity_arch_2x2",
                    "doorClosed": "door_arch_iron_f0",
                    "doorStrip": "door_arch_iron_strip",
                }
            ],
        },
        # -------------------------------------------------------------------
        # 2. c04_guild_foundry — 대형 길드 주조소 (12x9 = 108 -> large)
        # -------------------------------------------------------------------
        {
            "id": "c04_guild_foundry",
            "name": "대형 길드 주조소",
            "enName": "Grand Guild Blast Foundry",
            "description": "붉은 벽돌과 슬레이트 지붕의 2층 길드 제련 홀에 용광로 주조 철문, 쌍둥이 고로 굴뚝, 철제 아치 출입구를 갖춘 대형 주조소.",
            "cat": "town",
            "interior": ["smithy"],
            "tags": [
                "주조소", "제련소", "대장간", "길드", "용광로", "공방", "산업",
                "foundry", "smelter", "blast-furnace", "smithy", "guild", "forge", "industry",
            ],
            "width": 12,
            "height": 9,
            "stamps": [
                {"part": "cg_chimney_blast_furnace", "x": 2, "y": 0},
                {"part": "c04_chimney_smokestack_2x2", "x": 8, "y": 0},
                {
                    "macro": "ridge_span",
                    "x": 0,
                    "y": 1,
                    "w": 12,
                    "left": "bg_roof_l",
                    "mids": ["bg_roof_mB", "bg_roof_mA", "bg_roof_mB"],
                    "right": "bg_roof_r",
                },
                {"part": "bg_stepped_gable_4w", "x": 4, "y": 1},
                {
                    "macro": "wall_span",
                    "x": 0,
                    "y": 4,
                    "w": 12,
                    "left": "bg_wall_brick2f_l",
                    "mids": ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"],
                    "right": "bg_wall_brick2f_r",
                },
                {"part": "bg_win_arch_lit_2w", "x": 1, "y": 4},
                {"part": "bg_win_arch_lit_2w", "x": 5, "y": 4},
                {"part": "bg_win_arch_lit_2w", "x": 9, "y": 4},
                {
                    "macro": "band_span",
                    "x": 0,
                    "y": 6,
                    "w": 12,
                    "left": "bg_band_l",
                    "mids": ["bg_band_m"],
                    "right": "bg_band_r",
                },
                {
                    "macro": "wall_span",
                    "x": 0,
                    "y": 7,
                    "w": 12,
                    "left": "bg_wall_slate1f_l",
                    "mids": ["bg_wall_slate1f_mA", "bg_wall_slate1f_mB"],
                    "right": "bg_wall_slate1f_r",
                },
                {"part": "cg_portal_foundry_furnace_gate", "x": 1, "y": 6},
                {"part": "cavity_arch_2x2", "x": 5, "y": 7},
                {"part": "tc_arcade_forge_bay", "x": 7, "y": 7},
                {"part": "c04_sign_smithy_1x1", "x": 11, "y": 7},
            ],
            "doorEvents": [
                {
                    "x": 5,
                    "y": 7,
                    "w": 2,
                    "h": 2,
                    "cavity": "cavity_arch_2x2",
                    "doorClosed": "door_arch_iron_f0",
                    "doorStrip": "door_arch_iron_strip",
                }
            ],
        },
        # -------------------------------------------------------------------
        # 3. c04_grain_windmill — 풍차 제분 방앗간 (6x9 = 54 -> medium)
        # -------------------------------------------------------------------
        {
            "id": "c04_grain_windmill",
            "name": "풍차 제분 방앗간",
            "enName": "Stone Tower Grain Windmill",
            "description": "원통형 석조 탑과 원뿔 지붕 위에 거대한 4엽 크림색 돛 풍차 날개가 돌아가고 입구 양옆에 밀가루·곡물 포대가 쌓인 제분 방앗간.",
            "cat": "town",
            "interior": ["shop"],
            "tags": [
                "풍차", "방앗간", "제분소", "밀가루", "곡물", "농가", "장인",
                "windmill", "mill", "gristmill", "grain", "flour", "bakery", "craft",
            ],
            "width": 6,
            "height": 9,
            "stamps": [
                {"part": "sl_tower_conical_spire", "x": 1, "y": 0},
                {"part": "sl_wall_cylinder_shutter_4w", "x": 1, "y": 4},
                {"part": "sl_tower_base_cylinder_cavity_4x3", "x": 1, "y": 6},
                # 4-blade wooden lattice & cream canvas sails mounted cleanly onto conical cap!
                {"part": "c04_windmill_sails_4x4", "x": 1, "y": 0},
                # Grain & flour burlap sacks flanking the arched mill doorway
                {"part": "c04_addon_grain_sacks_2x1", "x": 0, "y": 8},
                {"part": "c04_addon_grain_sacks_2x1", "x": 4, "y": 8},
            ],
            "doorEvents": [
                {
                    "x": 2,
                    "y": 7,
                    "w": 2,
                    "h": 2,
                    "cavity": "cavity_arch_2x2",
                    "doorClosed": "door_arch_iron_f0",
                    "doorStrip": "door_arch_iron_strip",
                }
            ],
        },
        # -------------------------------------------------------------------
        # 4. c04_river_watermill — 강변 물레방앗간 (9x7 = 63 -> medium)
        # -------------------------------------------------------------------
        {
            "id": "c04_river_watermill",
            "name": "강변 물레방앗간",
            "enName": "Riverside Timber & Cobble Watermill",
            "description": "이끼 낀 강돌과 풍화된 목재로 지은 방앗간 우측 외벽에 나무 수로와 물보라 치는 대형 목재 물레방아 바퀴가 결합된 강변 방앗간.",
            "cat": "town",
            "interior": ["shop"],
            "tags": [
                "물레방아", "물레방앗간", "방앗간", "제분소", "강변", "수차", "공방",
                "watermill", "waterwheel", "mill", "river", "gristmill", "craft", "industry",
            ],
            "width": 9,
            "height": 7,
            "stamps": [
                {"part": "wt_chimney_stone_2x2", "x": 1, "y": 0},
                {
                    "macro": "ridge_span",
                    "x": 0,
                    "y": 1,
                    "w": 8,
                    "left": "lf_roof_shingle_l",
                    "mids": ["lf_roof_shingle_mA", "lf_roof_shingle_mB"],
                    "right": "lf_roof_shingle_r",
                },
                {"part": "lf_dormer_pointed_2w", "x": 3, "y": 1},
                {
                    "macro": "band_span",
                    "x": 0,
                    "y": 4,
                    "w": 8,
                    "left": "wt_band_l",
                    "mids": ["wt_band_m"],
                    "right": "wt_band_r",
                },
                {
                    "macro": "wall_span",
                    "x": 0,
                    "y": 5,
                    "w": 8,
                    "left": "wt_wall_cobble1f_l",
                    "mids": ["wt_wall_cobble1f_mA", "wt_wall_cobble1f_mB"],
                    "right": "wt_wall_cobble1f_r",
                },
                {"part": "wt_win_timber_lit_2w", "x": 1, "y": 5},
                {"part": "cavity_double_2x2", "x": 3, "y": 5},
                {"part": "c04_addon_grain_sacks_2x1", "x": 5, "y": 6},
                # Side-mounted 3/4 wooden paddle waterwheel bolted cleanly onto right wall x=7!
                {"part": "c04_waterwheel_side_2x3", "x": 7, "y": 4},
            ],
            "doorEvents": [
                {
                    "x": 3,
                    "y": 5,
                    "w": 2,
                    "h": 2,
                    "cavity": "cavity_double_2x2",
                    "doorClosed": "door_tavern_double_f0",
                    "doorStrip": "door_tavern_double_strip",
                }
            ],
        },
        # -------------------------------------------------------------------
        # 5. c04_carpenter_sawmill — 목수·제재소 작업장 (10x7 = 70 -> medium)
        # -------------------------------------------------------------------
        {
            "id": "c04_carpenter_sawmill",
            "name": "목수·제재소 작업장",
            "enName": "Carpenter & Timber Sawmill Yard",
            "description": "풍화된 비늘판자 목공소 본채 좌측에 헛간 가섭지붕을 달고 우측 마당에 켜낸 통나무·판재 더미와 톱틀을 배치한 목수 제재소.",
            "cat": "town",
            "interior": ["smithy", "shop"],
            "tags": [
                "목수", "제재소", "목공소", "목재소", "가구공방", "통나무", "공방",
                "carpenter", "sawmill", "lumber", "woodworker", "timber", "workshop", "craft",
            ],
            "width": 10,
            "height": 7,
            "stamps": [
                {"part": "wt_chimney_stone_2x2", "x": 6, "y": 0},
                # Left lean-to shed (x=0..1, y=2..6) bolted flush against main workshop at x=2
                {"part": "lf_leanto_roof_l_2w", "x": 0, "y": 2},
                {"part": "lf_leanto_barrels_l_2w", "x": 0, "y": 5},
                # Main weathered-timber clapboard workshop (x=2..7, y=1..6)
                {
                    "macro": "ridge_span",
                    "x": 2,
                    "y": 1,
                    "w": 6,
                    "left": "wt_roof_l",
                    "mids": ["wt_roof_mA", "wt_roof_mB"],
                    "right": "wt_roof_r",
                },
                {
                    "macro": "band_span",
                    "x": 2,
                    "y": 4,
                    "w": 6,
                    "left": "wt_band_l",
                    "mids": ["wt_band_m"],
                    "right": "wt_band_r",
                },
                {
                    "macro": "wall_span",
                    "x": 2,
                    "y": 5,
                    "w": 6,
                    "left": "wt_wall_clap2f_l",
                    "mids": ["wt_wall_clap2f_mA", "wt_wall_clap2f_mB"],
                    "right": "wt_wall_clap2f_r",
                },
                {"part": "cavity_double_2x2", "x": 3, "y": 5},
                {"part": "wt_win_timber_lit_2w", "x": 5, "y": 5},
                # Right sawn-timber & sawbuck workyard on organic cobble base (x=8..9, y=6)
                {"part": "c04_addon_lumber_logs_2x1", "x": 8, "y": 6},
            ],
            "doorEvents": [
                {
                    "x": 3,
                    "y": 5,
                    "w": 2,
                    "h": 2,
                    "cavity": "cavity_double_2x2",
                    "doorClosed": "door_tavern_double_f0",
                    "doorStrip": "door_tavern_double_strip",
                }
            ],
        },
        # -------------------------------------------------------------------
        # 6. c04_pottery_kiln_studio — 도자기·가마 공방 (8x8 = 64 -> medium)
        # -------------------------------------------------------------------
        {
            "id": "c04_pottery_kiln_studio",
            "name": "도자기·가마 공방",
            "enName": "Terracotta Pottery & Beehive Kiln Studio",
            "description": "따뜻한 회벽과 적갈색 테라코타 박공지붕 공방 옆에 불길이 타오르는 둥근 벌집형 벽돌 도자기 가마와 유약 항아리를 갖춘 도예 공방.",
            "cat": "town",
            "interior": ["shop"],
            "tags": [
                "도자기", "가마", "도예", "옹기", "항아리", "공방", "장인",
                "pottery", "kiln", "ceramics", "potter", "terracotta", "workshop", "craft",
            ],
            "width": 8,
            "height": 8,
            "stamps": [
                {"part": "lf_chimney_stone_2x2", "x": 1, "y": 0},
                {"part": "lf_gable_ridge_6w", "x": 0, "y": 0},
                {"part": "lf_gable_tympanum_6w", "x": 0, "y": 3},
                {"part": "lf_win_attic_oculus_2w", "x": 2, "y": 3},
                {
                    "macro": "wall_span",
                    "x": 0,
                    "y": 6,
                    "w": 6,
                    "left": "lf_wall_plaster1f_l",
                    "mids": ["lf_wall_plaster1f_mA", "lf_wall_plaster1f_mB"],
                    "right": "lf_wall_plaster1f_r",
                },
                {"part": "tc_win_shop_awning_2w", "x": 1, "y": 6},
                {"part": "cavity_arch_2x2", "x": 3, "y": 6},
                # Outdoor brick beehive kiln & glazed pots on organic cobble base (x=6..7, y=6..7)
                {"part": "c04_addon_pottery_kiln_2x2", "x": 6, "y": 6},
            ],
            "doorEvents": [
                {
                    "x": 3,
                    "y": 6,
                    "w": 2,
                    "h": 2,
                    "cavity": "cavity_arch_2x2",
                    "doorClosed": "door_arch_iron_f0",
                    "doorStrip": "door_arch_iron_strip",
                }
            ],
        },
        # -------------------------------------------------------------------
        # 7. c04_glassblower_works — 유리 세공 공방 (8x8 = 64 -> medium)
        # -------------------------------------------------------------------
        {
            "id": "c04_glassblower_works",
            "name": "유리 세공 공방",
            "enName": "Master Glassblower & Stained-Glass Works",
            "description": "고열 유리 용해로 벽돌 굴뚝과 연금 배기통 아래 화려한 스테인드글라스 장미창과 주홍빛 아치 노(爐) 창문이 빛나는 유리 세공 공방.",
            "cat": "town",
            "interior": ["smithy", "shop"],
            "tags": [
                "유리공방", "유리세공", "스테인드글라스", "세공소", "공방", "장인",
                "glassblower", "glassworks", "stained-glass", "artisan", "furnace", "workshop", "craft",
            ],
            "width": 8,
            "height": 8,
            "stamps": [
                {"part": "c04_chimney_smokestack_2x2", "x": 1, "y": 0},
                {"part": "cg_chimney_alchemist_flue", "x": 5, "y": 0},
                {
                    "macro": "ridge_span",
                    "x": 0,
                    "y": 1,
                    "w": 8,
                    "left": "bg_roof_l",
                    "mids": ["bg_roof_mA", "bg_roof_mB", "bg_roof_mB", "bg_roof_mA"],
                    "right": "bg_roof_r",
                },
                {
                    "macro": "wall_span",
                    "x": 0,
                    "y": 4,
                    "w": 8,
                    "left": "bg_wall_brick2f_l",
                    "mids": ["bg_wall_brick2f_mA", "bg_wall_brick2f_mB"],
                    "right": "bg_wall_brick2f_r",
                },
                {"part": "sl_win_lancet_stained", "x": 1, "y": 4},
                {"part": "cc_win_rose_chapel_2w", "x": 3, "y": 4},
                {"part": "sl_win_lancet_stained", "x": 5, "y": 4},
                {
                    "macro": "wall_span",
                    "x": 0,
                    "y": 6,
                    "w": 8,
                    "left": "bg_wall_slate1f_l",
                    "mids": ["bg_wall_slate1f_mA", "bg_wall_slate1f_mB"],
                    "right": "bg_wall_slate1f_r",
                },
                {"part": "bg_win_arch_lit_2w", "x": 1, "y": 6},
                {"part": "cavity_arch_2x2", "x": 3, "y": 6},
                {"part": "bg_win_arch_lit_2w", "x": 5, "y": 6},
            ],
            "doorEvents": [
                {
                    "x": 3,
                    "y": 6,
                    "w": 2,
                    "h": 2,
                    "cavity": "cavity_arch_2x2",
                    "doorClosed": "door_arch_iron_f0",
                    "doorStrip": "door_arch_iron_strip",
                }
            ],
        },
        # -------------------------------------------------------------------
        # 8. c04_leather_saddlery — 가죽·마구간 공방 (10x7 = 70 -> medium)
        # -------------------------------------------------------------------
        {
            "id": "c04_leather_saddlery",
            "name": "가죽·마구간 공방",
            "enName": "Tanner & Saddlery Timber Workshop",
            "description": "줄무늬 차양 진열창이 달린 석조·목조 마구 공방과 무두질 통·화물 상자가 가득 쌓인 우측 목조 처마 가섭 작업장으로 이루어진 가죽·안장 공방.",
            "cat": "town",
            "interior": ["shop"],
            "tags": [
                "가죽공방", "마구간", "마구점", "안장", "무두질", "방어구", "공방",
                "leatherworker", "tannery", "saddlery", "leather", "harness", "workshop", "craft",
            ],
            "width": 10,
            "height": 7,
            "stamps": [
                {"part": "ci_chimney_hearth_2x2", "x": 1, "y": 0},
                # Main timber & stone saddlery shopfront (x=0..5, y=1..6)
                {
                    "macro": "ridge_span",
                    "x": 0,
                    "y": 1,
                    "w": 6,
                    "left": "tc_roof_hip_l",
                    "mids": ["tc_roof_hip_mA", "tc_roof_hip_mB"],
                    "right": "tc_roof_hip_r",
                },
                {
                    "macro": "band_span",
                    "x": 0,
                    "y": 4,
                    "w": 6,
                    "left": "tc_band_oak_l",
                    "mids": ["tc_band_oak_m"],
                    "right": "tc_band_oak_r",
                },
                {
                    "macro": "wall_span",
                    "x": 0,
                    "y": 5,
                    "w": 6,
                    "left": "tc_wall_stone1f_l",
                    "mids": ["tc_wall_stone1f_mA", "tc_wall_stone1f_mB"],
                    "right": "tc_wall_stone1f_r",
                },
                {"part": "tc_win_shop_awning_2w", "x": 1, "y": 5},
                {"part": "cavity_single_1x2", "x": 3, "y": 5},
                {"part": "addon_lantern_lit", "x": 4, "y": 5},
                # Right 4w covered timber lean-to veranda with crates & tanning barrels (x=6..9, y=3..6)
                {
                    "macro": "band_span",
                    "x": 6,
                    "y": 4,
                    "w": 4,
                    "left": "lf_wall_frieze_l",
                    "mids": ["lf_wall_frieze_mA", "lf_wall_frieze_mB"],
                    "right": "lf_wall_frieze_r",
                },
                {
                    "macro": "wall_span",
                    "x": 6,
                    "y": 5,
                    "w": 4,
                    "left": "lf_wall_plaster1f_l",
                    "mids": ["lf_wall_plaster1f_mA", "lf_wall_plaster1f_mB"],
                    "right": "lf_wall_plaster1f_r",
                },
                {"part": "lf_woodshed_logs_barrels_4w", "x": 6, "y": 5},
                {"part": "lf_veranda_roof_l", "x": 6, "y": 3},
                {"part": "lf_veranda_roof_mA", "x": 7, "y": 3},
                {"part": "lf_veranda_roof_mB", "x": 8, "y": 3},
                {"part": "lf_veranda_roof_r", "x": 9, "y": 3},
                {"part": "lf_veranda_post_l", "x": 6, "y": 4},
                {"part": "lf_veranda_post_r", "x": 9, "y": 4},
            ],
            "doorEvents": [
                {
                    "x": 3,
                    "y": 5,
                    "w": 1,
                    "h": 2,
                    "cavity": "cavity_single_1x2",
                    "doorClosed": "door_oak_single_f0",
                    "doorStrip": "door_oak_single_strip",
                }
            ],
        },
        # -------------------------------------------------------------------
        # 9. c04_cask_brewery — 양조장·오크통 창고 (13x8 = 104 -> large)
        # -------------------------------------------------------------------
        {
            "id": "c04_cask_brewery",
            "name": "양조장·오크통 창고",
            "enName": "Oak-Cask Brewery & Malt Warehouse",
            "description": "지하 숙성고 철창 환기구, 오크통·홉 양조장 간판, 아치형 오크통 저장고와 측면 술통 헛간을 거느린 대형 맥아·에일 양조장.",
            "cat": "town",
            "interior": ["shop", "tavern"],
            "tags": [
                "양조장", "도가", "오크통", "맥주", "술창고", "주조장", "선술집",
                "brewery", "brewhouse", "cask", "barrel", "tavern", "alehouse", "warehouse", "craft",
            ],
            "width": 13,
            "height": 8,
            "stamps": [
                {"part": "c04_chimney_smokestack_2x2", "x": 3, "y": 0},
                {"part": "ci_chimney_hearth_2x2", "x": 9, "y": 0},
                # Left open barrel storage lean-to (x=0..1, y=3..7)
                {"part": "lf_leanto_roof_l_2w", "x": 0, "y": 3},
                {"part": "lf_leanto_barrels_l_2w", "x": 0, "y": 6},
                # Broad 2-story stone & stucco brewhouse (x=2..12, w=11, y=1..7)
                {
                    "macro": "ridge_span",
                    "x": 2,
                    "y": 1,
                    "w": 11,
                    "left": "mc_roof_l",
                    "mids": ["mc_roof_mA", "mc_roof_mB"],
                    "right": "mc_roof_r",
                },
                {"part": "ci_gable_front_6w", "x": 4, "y": 1},
                {
                    "macro": "wall_span",
                    "x": 2,
                    "y": 4,
                    "w": 11,
                    "left": "mc_wall_stucco2f_l",
                    "mids": ["mc_wall_stucco2f_mA", "mc_wall_stucco2f_mB"],
                    "right": "mc_wall_stucco2f_r",
                },
                {"part": "tc_win_leaded_tavern_2w", "x": 3, "y": 4},
                {"part": "ci_win_green_shutter_2w", "x": 6, "y": 4},
                {"part": "tc_win_leaded_tavern_2w", "x": 9, "y": 4},
                {
                    "macro": "wall_span",
                    "x": 2,
                    "y": 6,
                    "w": 11,
                    "left": "mc_wall_field1f_l",
                    "mids": ["mc_wall_field1f_mA", "mc_wall_field1f_mB"],
                    "right": "mc_wall_field1f_r",
                },
                {"part": "mc_win_cellar_grate_1w", "x": 3, "y": 6},
                {"part": "mc_win_cellar_grate_1w", "x": 4, "y": 6},
                {"part": "cavity_double_2x2", "x": 5, "y": 6},
                {"part": "c04_sign_brewery_1x1", "x": 7, "y": 6},
                {"part": "tc_arcade_market_bayB", "x": 8, "y": 6},
            ],
            "doorEvents": [
                {
                    "x": 5,
                    "y": 6,
                    "w": 2,
                    "h": 2,
                    "cavity": "cavity_double_2x2",
                    "doorClosed": "door_tavern_double_f0",
                    "doorStrip": "door_tavern_double_strip",
                }
            ],
        },
        # -------------------------------------------------------------------
        # 10. c04_stonemason_yard — 석공·조각가 작업장 (10x7 = 70 -> medium)
        # -------------------------------------------------------------------
        {
            "id": "c04_stonemason_yard",
            "name": "석공·조각가 작업장",
            "enName": "Ashlar Stonemason & Hoist Yard",
            "description": "정교하게 다듬은 백회석 마름돌 박공 작업실 옆 마당에 조각 중인 석재 블록·정 작업대와 대형 목제 인양 크레인을 배치한 석공소.",
            "cat": "town",
            "interior": ["smithy", "shop"],
            "tags": [
                "석공", "석공소", "조각가", "석재소", "채석", "크레인", "공방",
                "stonemason", "mason", "sculptor", "ashlar", "stonework", "crane", "workshop", "craft",
            ],
            "width": 10,
            "height": 7,
            "stamps": [
                # Monumental 5w stone-coped ashlar front-gable workshop (x=0..4, y=0..6)
                {"part": "tg_gable5_north_cap_5x2", "x": 0, "y": 0},
                {"part": "tg_gable5_front_ashlar_5x3", "x": 0, "y": 2},
                {
                    "macro": "wall_span",
                    "x": 0,
                    "y": 5,
                    "w": 5,
                    "left": "sl_wall_ashlar_l",
                    "mids": ["sl_wall_ashlar_mA", "sl_wall_ashlar_mB"],
                    "right": "sl_wall_ashlar_r",
                },
                {"part": "cavity_arch_2x2", "x": 1, "y": 5},
                {"part": "sl_win_balustrade_1w", "x": 3, "y": 5},
                # Outdoor carved stone blocks & timber hoist crane yard (x=5..9, y=4..6)
                {"part": "c04_addon_stone_blocks_2x1", "x": 5, "y": 6},
                {"part": "tc_addon_harbour_crane", "x": 7, "y": 4},
            ],
            "doorEvents": [
                {
                    "x": 1,
                    "y": 5,
                    "w": 2,
                    "h": 2,
                    "cavity": "cavity_arch_2x2",
                    "doorClosed": "door_arch_iron_f0",
                    "doorStrip": "door_arch_iron_strip",
                }
            ],
        },
    ]
    return buildings


def verify_strict_contracts(buildings: list[dict[str, Any]], lib: UnifiedPartLibrary) -> None:
    """Extra pre-flight checks: exact requested tiers + strict non-overlap across openings, arcades & addons."""
    expected_tiers = {
        "c04_village_smithy": "medium",
        "c04_guild_foundry": "large",
        "c04_grain_windmill": "medium",
        "c04_river_watermill": "medium",
        "c04_carpenter_sawmill": "medium",
        "c04_pottery_kiln_studio": "medium",
        "c04_glassblower_works": "medium",
        "c04_leather_saddlery": "medium",
        "c04_cask_brewery": "large",
        "c04_stonemason_yard": "medium",
    }
    for b in buildings:
        bid = b["id"]
        tier = compute_kit_tier(int(b["width"]), int(b["height"]), len(b["doorEvents"]))
        assert tier == expected_tiers[bid], f"{bid}: tier={tier} != expected {expected_tiers[bid]}"

        expanded = []
        for op in b["stamps"]:
            expanded.extend(_expand_macro(op))

        boxes: list[tuple[str, int, int, int, int]] = []
        for st in expanded:
            pid = st["part"]
            role = lib.part_roles[pid]
            if role in ("window", "door_cavity", "arcade_bay", "prop_addon"):
                im = lib.part_images[pid]
                sx, sy = int(st["x"]), int(st["y"])
                boxes.append((pid, sx, sy, sx + im.width // 16, sy + im.height // 16))
        for i in range(len(boxes)):
            p1, x1a, y1a, x1b, y1b = boxes[i]
            for j in range(i + 1, len(boxes)):
                p2, x2a, y2a, x2b, y2b = boxes[j]
                if not (x1b <= x2a or x2b <= x1a or y1b <= y2a or y2b <= y1a):
                    raise ValueError(f"{bid}: strict box overlap {p1}({x1a},{y1a}-{x1b},{y1b}) vs {p2}({x2a},{y2a}-{x2b},{y2b})")


def main() -> None:
    saved_parts = author_all_c04_parts()
    lib = UnifiedPartLibrary([PARTS_DIR])
    buildings = build_catalog_entries()
    verify_strict_contracts(buildings, lib)
    pack_doc = emit_pack_outputs(
        "cat04_crafts_industry",
        "대장간·방앗간·장인 공방 10종",
        OUT_DIR,
        buildings,
        lib,
        featured_gif_index=0,
    )
    print(
        f"[OK] {pack_doc['packSlug']}: {len(saved_parts)} c04_ parts, "
        f"{pack_doc['typesCount']} buildings, {pack_doc['unique2LayerTiles']} unique 2-layer tiles, "
        f"pv={pack_doc['pvErrors']}, overlap={pack_doc['overlapErrors']}"
    )


if __name__ == "__main__":
    main()
