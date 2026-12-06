#!/usr/bin/env python3
"""Category 09 (`cat09_fortress_guard` — 망루·성채·경비·감옥 10종) Builder.

Authors 9 locked-palette 16px signature fortress/guard/prison modular parts (`c09_*`)
and assembles 10 genuinely distinct 2-layer modular castle, watchtower, gatehouse,
garrison, barracks, prison, armory, bastion, and inner keep buildings.

Strict invariants:
- Locked 91-color Beodeul palette (`beodeul-city.json`), zero `#000000`, binary alpha `{0, 255}`.
- Zero opening overlaps (`C_NO_OPENING_OVERLAP`), 0px 2-layer vs flat diff.
- Realistic 24x32 hero doorways (`cavity_arch_2x2`, `cavity_double_2x2`, `cavity_single_1x2`).
- Cylindrical spires/walls strictly paired with cylindrical `sl_tower_base_cylinder_*` bases.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image

REPO = Path(__file__).resolve().parents[4]
if str(REPO / "harness/building-gen") not in sys.path:
    sys.path.insert(0, str(REPO / "harness/building-gen"))

from building_gen.catalog100_lib import (
    BGEN_ROOT,
    UnifiedPartLibrary,
    emit_pack_outputs,
    pal_color,
    save_verified_part,
)

PACK_SLUG = "cat09_fortress_guard"
PACK_TITLE = "망루·성채·경비·감옥 10종"
OUT_DIR = BGEN_ROOT / "catalog100" / PACK_SLUG
PARTS_DIR = OUT_DIR / "parts"

# -----------------------------------------------------------------------------
# Locked 91-color Beodeul palette constants (ZERO #000000!)
# -----------------------------------------------------------------------------
TR = (0, 0, 0, 0)

# Deep warm/cold recesses & crisp 1px drop shadow
CAV0 = pal_color("#130d06")
CAV1 = pal_color("#1e150a")
SHD = pal_color("#22150c")
NV0 = pal_color("#071528")
NV1 = pal_color("#212d42")

# Forged Iron & Cool Stone ramp
I0 = pal_color("#262729")
I1 = pal_color("#37383c")
I2 = pal_color("#4b4b52")
I3 = pal_color("#5a5b62")
I4 = pal_color("#797a84")
S3 = pal_color("#595b58")
S4 = pal_color("#777579")
S5 = pal_color("#929391")
S6 = pal_color("#a8aaa7")
S7 = pal_color("#c5c7c4")
S8 = pal_color("#dee0dd")

# Oak / Timber / Spear Shafts
W0 = pal_color("#22150c")
W1 = pal_color("#312210")
W2 = pal_color("#452a17")
W3 = pal_color("#573921")
W4 = pal_color("#6f4725")
W5 = pal_color("#885a26")
W6 = pal_color("#ae6930")
W7 = pal_color("#c69250")

# Crimson Heraldry & Watch-Fire Flames / Gold Crest
R0 = pal_color("#341826")
R1 = pal_color("#502120")
R2 = pal_color("#6b2c2b")
R3 = pal_color("#7f3433")
R4 = pal_color("#923b3a")
R5 = pal_color("#a40100")

F1 = pal_color("#b85530")
F2 = pal_color("#c97a33")
G_LO = pal_color("#9b5d2b")
G_MD = pal_color("#c69250")
G_HI = pal_color("#fbc10d")
G_BR = pal_color("#f0df97")


def rect(a: np.ndarray, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
    x0 = max(0, x0)
    y0 = max(0, y0)
    x1 = min(a.shape[1], x1)
    y1 = min(a.shape[0], y1)
    if x1 > x0 and y1 > y0:
        a[y0:y1, x0:x1] = col


def px(a: np.ndarray, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    if 0 <= y < a.shape[0] and 0 <= x < a.shape[1]:
        a[y, x] = col


def add_wall_shadow(a: np.ndarray, col: tuple[int, int, int, int] = SHD) -> None:
    """Add crisp 1px right & bottom drop shadow onto transparent pixels adjacent to opaque art."""
    h, w, _ = a.shape
    orig = a[:, :, 3] == 255
    for y in range(h):
        for x in range(w):
            if orig[y, x]:
                continue
            if (x > 0 and orig[y, x - 1]) or (y > 0 and orig[y - 1, x]):
                a[y, x] = col


# =============================================================================
# PART A — AUTHOR 9 SIGNATURE FORTRESS / GUARD / PRISON 16px PARTS (`c09_*`)
# =============================================================================


def build_c09_parts() -> list[Path]:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    saved: list[Path] = []

    # 1. c09_win_prison_bars_2w (32x32, 2x2): recessed dark stone jail window with thick vertical iron bars
    a = np.zeros((32, 32, 4), dtype=np.uint8)
    # Heavy dressed basalt/granite lintel (x=5..27, y=4..7) — transparent outer edges!
    rect(a, 5, 4, 27, 5, S7)
    rect(a, 5, 5, 27, 6, S5)
    rect(a, 5, 6, 27, 7, I2)
    px(a, 11, 5, I2); px(a, 20, 5, I2)
    px(a, 15, 4, S8); px(a, 16, 4, S8)  # keystone highlight
    # Stone jambs (x=6..8 & x=24..26, y=7..23)
    rect(a, 6, 7, 8, 23, S4)
    rect(a, 6, 7, 7, 23, S6)
    rect(a, 24, 7, 26, 23, I2)
    rect(a, 25, 7, 26, 23, I1)
    for jy in (11, 16, 20):
        rect(a, 6, jy, 8, jy + 1, I1)
        rect(a, 24, jy, 26, jy + 1, I0)
    # Deep prison cell interior recess (x=8..24, y=7..23) with cold slate depth gradient
    for y in range(7, 23):
        for x in range(8, 24):
            if y <= 8 or x <= 8:
                a[y, x] = CAV0
            elif y <= 12:
                a[y, x] = NV0
            else:
                a[y, x] = NV1 if (x + y) % 5 == 0 else NV0
    # Horizontal forged-iron flat cross-straps (y=11..12 and y=18..19)
    rect(a, 8, 11, 24, 13, I1)
    rect(a, 8, 11, 24, 12, I3)
    rect(a, 8, 18, 24, 20, I1)
    rect(a, 8, 18, 24, 19, I3)
    # 4 thick 2px vertical forged iron bars (x=10..12, 14..16, 17..19, 21..23 -> symmetric!)
    for bx in (9, 13, 17, 21):
        rect(a, bx, 7, bx + 2, 23, I0)
        rect(a, bx, 7, bx + 1, 23, I4)  # metallic left highlight
        px(a, bx, 11, S7)  # bright iron rivet at upper cross-strap
        px(a, bx, 18, S6)  # iron rivet at lower cross-strap
    # Projecting weathered stone sill + corbels (x=4..28, y=23..26)
    rect(a, 4, 23, 28, 24, S7)
    rect(a, 4, 24, 28, 25, S5)
    rect(a, 4, 25, 28, 26, I2)
    px(a, 15, 24, I2)
    rect(a, 6, 26, 9, 27, I1)
    rect(a, 23, 26, 26, 27, I1)
    add_wall_shadow(a, I0)
    saved.append(save_verified_part(Image.fromarray(a, "RGBA"), PARTS_DIR / "c09_win_prison_bars_2w.png", check_dark0=True))

    # 2. c09_win_prison_bars_1w (16x32, 1x2): narrow single-tile iron-barred cell window
    a = np.zeros((32, 16, 4), dtype=np.uint8)
    # Stone lintel (x=2..14, y=5..8) — transparent outer columns x=0..1, 14..15!
    rect(a, 2, 5, 14, 6, S7)
    rect(a, 2, 6, 14, 7, S5)
    rect(a, 2, 7, 14, 8, I2)
    # Stone jambs (x=3..4 & x=12..13, y=8..22)
    rect(a, 3, 8, 4, 22, S6)
    rect(a, 12, 8, 13, 22, I1)
    for jy in (12, 17):
        px(a, 3, jy, I2); px(a, 12, jy, I0)
    # Dark cell interior (x=4..12, y=8..22)
    for y in range(8, 22):
        for x in range(4, 12):
            a[y, x] = CAV0 if y <= 9 else (NV1 if (x + y) % 5 == 0 else NV0)
    # Horizontal iron cross-bar (y=14..16)
    rect(a, 4, 14, 12, 16, I1)
    rect(a, 4, 14, 12, 15, I3)
    # 3 vertical iron bars (x=5, 8, 10 -> symmetric inside 4..12: 5, 7..9, 10? Let's use x=5, 8, 10 or x=5, 7, 10 -> 4..12 is 8px wide: bars at x=5, x=7..9(center 2px), x=10? Better: expand interior to x=3..13 (jambs at x=2..3 and 13..14, interior 9px x=3..12 -> x=3..13 is 10px: jambs x=2..3 & 13..14, interior x=3..13 -> bars at x=4..5, 7..9, 11..12 or 1px+highlight bars at x=4, 7, 10!)
    a.fill(0)
    rect(a, 2, 5, 14, 6, S7)
    rect(a, 2, 6, 14, 7, S5)
    rect(a, 2, 7, 14, 8, I2)
    rect(a, 2, 8, 3, 22, S6)
    rect(a, 13, 8, 14, 22, I1)
    for y in range(8, 22):
        for x in range(3, 13):
            a[y, x] = CAV0 if y <= 9 else (NV1 if (x + y) % 4 == 0 else NV0)
    rect(a, 3, 14, 13, 16, I1)
    rect(a, 3, 14, 13, 15, I3)
    for bx in (4, 7, 10):
        rect(a, bx, 8, bx + 2, 22, I0)
        rect(a, bx, 8, bx + 1, 22, I4)
        px(a, bx, 14, S7)
    rect(a, 2, 22, 14, 23, S7)
    rect(a, 2, 23, 14, 24, S5)
    rect(a, 2, 24, 14, 25, I2)
    px(a, 3, 25, I1); px(a, 12, 25, I1)
    add_wall_shadow(a, I0)
    saved.append(save_verified_part(Image.fromarray(a, "RGBA"), PARTS_DIR / "c09_win_prison_bars_1w.png", check_dark0=True))

    # 3. c09_addon_portcullis_arch_2x2 (32x32, 2x2): heavy iron grate portcullis overlay for gatehouses
    # Fits cleanly inside `tg_arch_carriage_4x4` tunnel opening (stamped at gx+1, gy+1 -> local x=3..29, y=7..28)
    # AND inside open barbicans / arches with transparent background!
    a = np.zeros((32, 32, 4), dtype=np.uint8)
    def port_top(x: int) -> int:
        # Matches stone arch soffit curve cleanly!
        d = abs(x - 15.5)
        if d <= 5.0:
            return 6
        if d <= 9.0:
            return 8
        if d <= 11.5:
            return 10
        return 12

    # Heavy curved upper iron head-beam & chain guides
    for x in range(3, 29):
        yt = port_top(x)
        px(a, x, yt, I4)
        px(a, x, yt + 1, I1)
        px(a, x, yt + 2, I0)
    # Hoist chains rising at x=7 and x=24
    for cy in range(4, 9):
        px(a, 7, cy, I4 if cy % 2 == 0 else I0)
        px(a, 24, cy, I4 if cy % 2 == 0 else I0)
    # Horizontal iron portcullis cross-bars (y=13..15, y=19..21, y=24..26)
    for hy in (13, 19, 24):
        rect(a, 3, hy, 29, hy + 1, I4)
        rect(a, 3, hy + 1, 29, hy + 2, I0)
    # 6 heavy vertical iron portcullis spears with sharp bottom spikes (y..29)
    for vx in (4, 8, 12, 18, 22, 26):
        yt = port_top(vx)
        rect(a, vx, yt, vx + 2, 27, I0)
        rect(a, vx, yt, vx + 1, 27, I3)
        # Sharp iron spike teeth hanging menacingly at bottom (y=27..30)
        rect(a, vx, 27, vx + 2, 29, I4)
        px(a, vx + 1, 27, I1)
        px(a, vx, 29, S7)  # glinting steel spike tip!
        # Rivets at crossbar intersections
        for hy in (13, 19, 24):
            px(a, vx, hy, S8)
    saved.append(save_verified_part(Image.fromarray(a, "RGBA"), PARTS_DIR / "c09_addon_portcullis_arch_2x2.png"))

    # 4. c09_banner_shield_1x2 (16x32, 1x2): crimson & gold guard heraldic shield wall banner
    a = np.zeros((32, 16, 4), dtype=np.uint8)
    # Wrought-iron mounting rod + gold spear-finials (y=3..4, x=2..14)
    rect(a, 3, 3, 13, 4, I3)
    rect(a, 3, 4, 13, 5, I0)
    rect(a, 1, 2, 3, 5, G_HI); px(a, 2, 4, G_LO)
    rect(a, 13, 2, 15, 5, G_HI); px(a, 14, 4, G_LO)
    # Crimson swallowtail/pointed royal guard cloth banner (x=3..13, y=5..28)
    for y in range(5, 28):
        if y <= 21:
            x0, x1 = 3, 13
        else:
            shrink = (y - 21) // 2 + 1
            x0, x1 = 3 + shrink, 13 - shrink
        for x in range(x0, x1):
            if x == x0 or x == x1 - 1:
                c = G_MD if y % 2 == 0 else G_LO  # golden braided trim border!
            elif y == 5:
                c = R1
            elif x <= 6:
                c = R5 if (x + y) % 4 != 0 else R4
            elif x <= 9:
                c = R4
            else:
                c = R2 if x == x1 - 2 else R3
            px(a, x, y, c)
    # Golden bottom tip tassel (x=7..9, y=27..29)
    rect(a, 7, 27, 9, 29, G_HI)
    px(a, 8, 29, G_LO)
    # Embossed Gold & Steel Heater Shield Crest in center (x=5..11, y=9..18)
    for y in range(9, 18):
        sx0 = 5 if y <= 14 else (6 if y <= 16 else 7)
        sx1 = 11 if y <= 14 else (10 if y <= 16 else 9)
        for x in range(sx0, sx1):
            if x == sx0 or x == sx1 - 1 or y == 9 or y == 17:
                px(a, x, y, G_HI if (x <= 8 and y <= 14) else G_MD)
            else:
                # Quartered royal guard emblem (steel & bright gold cross)
                if x in (7, 8) or y == 13:
                    px(a, x, y, G_BR if (x == 7 and y <= 13) else G_HI)
                else:
                    px(a, x, y, R1 if x >= 8 else I3)
    add_wall_shadow(a, SHD)
    saved.append(save_verified_part(Image.fromarray(a, "RGBA"), PARTS_DIR / "c09_banner_shield_1x2.png"))

    # 5. c09_addon_weapon_rack_2x1 (32x16, 2x1): standing guardhouse spear & shield rack
    a = np.zeros((16, 32, 4), dtype=np.uint8)
    # Ground shadow under oak rack feet
    rect(a, 2, 15, 30, 16, SHD)
    # Heavy oak horizontal rails (y=7..8 and y=12..13) + side A-frame posts (x=3..5 and x=27..29)
    rect(a, 3, 7, 29, 9, W2)
    rect(a, 3, 7, 29, 8, W5)
    rect(a, 3, 12, 29, 14, W1)
    rect(a, 3, 12, 29, 13, W4)
    for px0 in (3, 27):
        rect(a, px0, 5, px0 + 2, 15, W2)
        rect(a, px0, 5, px0 + 1, 15, W5)
        rect(a, px0 - 1, 14, px0 + 3, 15, W1)
    # 4 upright guard spears / halberds (x=6, 10, 21, 25) — 1px top clearance at y=0!
    for sx, is_halberd in [(6, False), (10, True), (21, True), (25, False)]:
        # Ash wood shaft (y=5..15)
        rect(a, sx, 5, sx + 2, 15, W3)
        rect(a, sx, 5, sx + 1, 15, W6)
        # Forged steel spearhead (y=1..5)
        px(a, sx, 1, S8)
        rect(a, sx, 2, sx + 2, 5, S6)
        px(a, sx, 2, S8); px(a, sx + 1, 4, I3)
        if is_halberd:
            # Halberd axe blade wing!
            ax = sx - 2 if sx < 16 else sx + 2
            bx = sx if sx < 16 else sx + 4
            rect(a, ax, 3, bx, 6, S7 if sx < 16 else S5)
            px(a, ax, 3, S8)
            px(a, sx, 5, G_HI)  # brass collar
    # Central Crimson & Gold Guard Heater Shield resting on rack (x=12..20, y=5..14)
    for y in range(5, 14):
        dx = 0 if y <= 10 else (1 if y <= 12 else 2)
        x0, x1 = 12 + dx, 20 - dx
        for x in range(x0, x1):
            if x == x0 or x == x1 - 1 or y == 5 or y == 13:
                px(a, x, y, G_HI if x < 16 else G_MD)
            else:
                px(a, x, y, R5 if x < 16 else R3)
    # Raised golden shield boss & horizontal bar
    rect(a, 14, 8, 18, 10, G_HI)
    rect(a, 15, 8, 17, 9, G_BR)
    saved.append(save_verified_part(Image.fromarray(a, "RGBA"), PARTS_DIR / "c09_addon_weapon_rack_2x1.png"))

    # 6. c09_addon_brazier_2x1 (32x16, 2x1): iron guard watch-fire brazier pair
    a = np.zeros((16, 32, 4), dtype=np.uint8)
    for cx in (7, 24):
        # Crisp ground shadow under tripod
        rect(a, cx - 5, 15, cx + 6, 16, SHD)
        # 3-legged wrought-iron tripod stand (y=10..15)
        for dy in range(5):
            px(a, cx - 2 - dy // 2, 10 + dy, I2)
            px(a, cx - 1 - dy // 2, 10 + dy, I0)
            px(a, cx, 10 + dy, I1)
            px(a, cx + 2 + dy // 2, 10 + dy, I0)
            px(a, cx + 1 + dy // 2, 10 + dy, I2)
        rect(a, cx - 3, 12, cx + 4, 13, I1)  # tripod ring brace
        # Ribbed iron fire basket bowl (x=cx-5..cx+6, y=6..10)
        rect(a, cx - 5, 6, cx + 6, 7, I4)
        rect(a, cx - 4, 7, cx + 5, 10, I0)
        rect(a, cx - 3, 10, cx + 4, 11, I1)
        # Glowing hot coals visible between iron basket ribs!
        for gx in (cx - 3, cx - 1, cx + 1, cx + 3):
            px(a, gx, 7, R5)
            px(a, gx, 8, F2 if gx in (cx - 1, cx + 1) else F1)
        # Multi-layered roaring watch-fire flames (y=1..6)
        rect(a, cx - 4, 5, cx + 5, 6, R5)
        rect(a, cx - 3, 4, cx + 4, 6, F1)
        rect(a, cx - 2, 3, cx + 3, 6, F2)
        rect(a, cx - 2, 4, cx + 2, 6, G_HI)
        rect(a, cx - 1, 2, cx + 2, 5, G_HI)
        px(a, cx, 1, F2)
        px(a, cx - 2, 2, R5)
        px(a, cx + 2, 3, R5)
        rect(a, cx - 1, 4, cx + 1, 6, G_BR)  # white-gold core flame!
    saved.append(save_verified_part(Image.fromarray(a, "RGBA"), PARTS_DIR / "c09_addon_brazier_2x1.png"))

    # 7. c09_sign_guard_crest_1x1 (16x16, 1x1): hanging crossed-swords guardhouse sign
    a = np.zeros((16, 16, 4), dtype=np.uint8)
    # Wrought-iron horizontal wall bracket & scroll (y=1..3, x=1..14)
    rect(a, 1, 1, 3, 5, I1)
    rect(a, 1, 2, 14, 3, I3)
    rect(a, 2, 3, 13, 4, I0)
    px(a, 13, 1, G_HI)  # brass bracket finial
    px(a, 5, 4, I2); px(a, 10, 4, I2)  # hanging chains
    # Heraldic crimson-and-iron shield plaque (x=3..13, y=5..14)
    for y in range(5, 15):
        dx = 0 if y <= 10 else (1 if y <= 12 else (2 if y == 13 else 4))
        x0, x1 = 3 + dx, 13 - dx
        for x in range(x0, x1):
            if x == x0 or x == x1 - 1 or y == 5 or y == 14:
                px(a, x, y, I4 if x < 8 else I1)
            else:
                px(a, x, y, R4 if x < 8 else R1)
    # Crisp crossed silver blades + gold crossguards!
    for i in range(5):
        px(a, 5 + i, 7 + i, S8 if i < 4 else G_HI)
        px(a, 10 - i, 7 + i, S7 if i < 4 else G_HI)
    px(a, 4, 12, G_HI); px(a, 5, 11, G_MD)  # left sword hilt
    px(a, 11, 12, G_HI); px(a, 10, 11, G_MD)  # right sword hilt
    add_wall_shadow(a, SHD)
    saved.append(save_verified_part(Image.fromarray(a, "RGBA"), PARTS_DIR / "c09_sign_guard_crest_1x1.png"))

    # 8. c09_sign_jail_keys_1x1 (16x16, 1x1): hanging iron prison keys sign
    a = np.zeros((16, 16, 4), dtype=np.uint8)
    # Heavy iron gallows bracket (y=1..3, x=1..14)
    rect(a, 1, 1, 3, 6, I0)
    rect(a, 1, 1, 2, 5, I3)
    rect(a, 2, 2, 14, 3, I3)
    rect(a, 2, 3, 13, 4, I0)
    px(a, 3, 4, I1); px(a, 4, 3, I1)  # diagonal iron brace
    # Forged iron jailer's ring (center (8, 6), outer 6..11, y=4..8)
    for ry in range(4, 9):
        for rx in range(6, 11):
            if ry in (4, 8) or rx in (6, 10):
                if not (ry in (4, 8) and rx in (6, 10)):
                    px(a, rx, ry, S6 if (rx <= 8 and ry <= 6) else I1)
    # Left heavy warded prison key (x=5..7, y=8..14)
    rect(a, 6, 8, 7, 14, S6)
    rect(a, 7, 8, 8, 14, I0)
    rect(a, 4, 11, 6, 12, S6)  # upper key bit tooth
    rect(a, 4, 13, 6, 14, S7)  # lower key bit tooth
    # Right longer dungeon master key (x=9..12, y=8..15)
    rect(a, 9, 8, 10, 15, S5)
    rect(a, 10, 8, 11, 15, I0)
    rect(a, 11, 12, 13, 13, S6)  # upper ward tooth
    rect(a, 11, 14, 13, 15, S7)  # lower ward tooth
    add_wall_shadow(a, SHD)
    saved.append(save_verified_part(Image.fromarray(a, "RGBA"), PARTS_DIR / "c09_sign_jail_keys_1x1.png"))

    # 9. c09_tower_shaft_stone_4x2 (64x32, 4x2): exact 42px (x=11..52) stone+oak watchtower shaft
    # Bridges `tc_tower_pavilion_balcony` (yEnd_x=[11..52]) and `tc_tower_base_cavity_4x3` (y0_x=[11..52]) seamlessly!
    base_src = np.asarray(Image.open(BGEN_ROOT / "parts_v2" / "tc_tower_base_cavity_4x3.png").convert("RGBA"))
    a = np.zeros((32, 64, 4), dtype=np.uint8)
    # Sample top 12px of intact stone+oak masonry from tc_tower_base_cavity_4x3 (rows 0..11, x=11..52)
    a[0:12, :] = base_src[0:12, :]
    a[12:24, :] = base_src[2:14, :]
    a[24:32, :] = base_src[4:12, :]
    # Preserve vertical oak corner posts at x=11..14 and x=50..53
    rect(a, 11, 0, 14, 32, W3)
    rect(a, 11, 0, 12, 32, W5)
    rect(a, 13, 0, 14, 32, W1)
    rect(a, 50, 0, 53, 32, W2)
    rect(a, 50, 0, 51, 32, W4)
    rect(a, 52, 0, 53, 32, W0)
    saved.append(save_verified_part(Image.fromarray(a, "RGBA"), PARTS_DIR / "c09_tower_shaft_stone_4x2.png", check_dark0=True))

    return saved


# =============================================================================
# PART B — ASSEMBLE 10 DISTINCT FORTRESS, WATCHTOWER, GUARD & PRISON BUILDINGS
# =============================================================================


def _fwall(style: str, x: int, y: int, w: int, *, l_out: bool = True, r_out: bool = True) -> dict[str, Any]:
    return {
        "macro": "wall_span",
        "x": x,
        "y": y,
        "w": w,
        "left": f"cf_wall_{style}_l" if l_out else f"cf_wall_{style}_mA",
        "mids": [f"cf_wall_{style}_mA", f"cf_wall_{style}_mB"],
        "right": f"cf_wall_{style}_r" if r_out else f"cf_wall_{style}_mB",
    }


def _fplinth(style: str, x: int, y: int, w: int, *, l_out: bool = True, r_out: bool = True) -> dict[str, Any]:
    return {
        "macro": "wall_span",
        "x": x,
        "y": y,
        "w": w,
        "left": f"cf_wall_{style}_pl" if l_out else f"cf_wall_{style}_pmA",
        "mids": [f"cf_wall_{style}_pmA", f"cf_wall_{style}_pmB"],
        "right": f"cf_wall_{style}_pr" if r_out else f"cf_wall_{style}_pmB",
    }


def _fparapet(style: str, x: int, y: int, w: int, *, l_out: bool = True, r_out: bool = True) -> dict[str, Any]:
    return {
        "macro": "band_span",
        "x": x,
        "y": y,
        "w": w,
        "left": f"cf_parapet_{style}_l" if l_out else f"cf_parapet_{style}_m",
        "mids": [f"cf_parapet_{style}_m"],
        "right": f"cf_parapet_{style}_r" if r_out else f"cf_parapet_{style}_m",
    }


def _basalt_roof_span(x: int, y: int, w: int) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = [{"part": "cf_basalt_roof_l", "x": x, "y": y}]
    mids = ("cf_basalt_roof_mA", "cf_basalt_roof_mB")
    for i in range(1, w - 1):
        out.append({"part": mids[(i - 1) % 2], "x": x + i, "y": y})
    if w >= 2:
        out.append({"part": "cf_basalt_roof_r", "x": x + w - 1, "y": y})
    return out


def _door_arch(x: int, y: int) -> dict[str, Any]:
    return {
        "x": x,
        "y": y,
        "w": 2,
        "h": 2,
        "cavityPart": "cavity_arch_2x2",
        "doorClosed": "door_arch_iron_f0",
        "doorStrip": "door_arch_iron_strip",
        "frames": 4,
    }


def _door_double(x: int, y: int) -> dict[str, Any]:
    return {
        "x": x,
        "y": y,
        "w": 2,
        "h": 2,
        "cavityPart": "cavity_double_2x2",
        "doorClosed": "door_tavern_double_f0",
        "doorStrip": "door_tavern_double_strip",
        "frames": 4,
    }


COMMON_TAGS = [
    "망루", "성채", "성문", "경비대", "병영", "막사", "감옥", "무기고", "요새",
    "fortress", "castle", "watchtower", "gatehouse", "barracks", "guardhouse",
    "prison", "jail", "armory", "keep",
]


def build_10_buildings() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    # -------------------------------------------------------------------------
    # 1. c09_timber_watchtower — 단독 목조 발코니 망루 (4x9, small)
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c09_timber_watchtower",
        "name": "단독 목조 발코니 망루",
        "enName": "Standalone Timber Balcony Watchtower",
        "description": "돌출 참나무 X자 난간 전망 발코니와 3/4 사모지붕, 총안(화살구멍) 석조 탑신, 철제 아치 출입문을 갖춘 4칸 단독 경비 망루.",
        "cat": "castle",
        "interior": ["barracks"],
        "tags": ["망루", "목조망루", "초소", "경비탑", "watchtower", "lookout", "turret", "guard", *COMMON_TAGS],
        "width": 4,
        "height": 9,
        "stamps": [
            {"part": "tc_tower_pavilion_balcony", "x": 0, "y": 0},
            {"part": "c09_tower_shaft_stone_4x2", "x": 0, "y": 4},
            {"part": "tw_win_arrow_slit_1w", "x": 1, "y": 4},
            {"part": "tw_win_arrow_slit_1w", "x": 2, "y": 4},
            {"part": "tc_tower_base_cavity_4x3", "x": 0, "y": 6},
            {"part": "c09_sign_guard_crest_1x1", "x": 1, "y": 6},
            {"part": "addon_lantern_lit", "x": 2, "y": 6},
        ],
        "doorEvents": [_door_arch(1, 7)],
    })

    # -------------------------------------------------------------------------
    # 2. c09_cylinder_stone_turret — 단독 원통 석조 첨탑 망루 (4x9, small)
    #    Strictly uses cylindrical `sl_tower_base_cylinder_cavity_4x3` + `rs_wall_arcane_cylinder_2f_4w`!
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c09_cylinder_stone_turret",
        "name": "단독 원통 석조 첨탑 망루",
        "enName": "Cylindrical Conical Stone Turret",
        "description": "방사형 청석 고깔 첨탑(`sl_tower_conical_spire`)과 곡면 다듬돌 원통 탑신·원통 기단(`sl_tower_base_cylinder_cavity_4x3`), 붉은 방패 군기가 조화를 이루는 4칸 원형 성곽 망루.",
        "cat": "castle",
        "interior": ["barracks"],
        "tags": ["원통망루", "첨탑", "석탑", "망루", "경비탑", "turret", "spire", "watchtower", "cylinder", *COMMON_TAGS],
        "width": 4,
        "height": 9,
        "stamps": [
            {"part": "sl_tower_base_cylinder_cavity_4x3", "x": 0, "y": 4},
            {"part": "sl_tower_base_cylinder_cavity_4x3", "x": 0, "y": 5},
            {"part": "sl_tower_base_cylinder_cavity_4x3", "x": 0, "y": 6},
            {"part": "sl_tower_conical_spire", "x": 0, "y": 0},
            {"part": "c09_banner_shield_1x2", "x": 1, "y": 4},
            {"part": "tw_win_arrow_slit_1w", "x": 2, "y": 4},
            {"part": "addon_lantern_lit", "x": 2, "y": 6},
        ],
        "doorEvents": [_door_arch(1, 7)],
    })

    # -------------------------------------------------------------------------
    # 3. c09_central_tower_outpost — 중앙 사각망루+쌍날개 초소 (12x10, large)
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c09_central_tower_outpost",
        "name": "중앙 사각망루 쌍날개 초소",
        "enName": "Central Watchtower Twin-Wing Outpost",
        "description": "양쪽 낮은 화강암 수비대 날개동 위로 높은 중앙 사각 망루가 솟아오르고, 창·방패 무기 거치대와 총안·군기가 배치된 가도 검문 초소.",
        "cat": "castle",
        "interior": ["barracks"],
        "tags": ["초소", "검문소", "망루", "경비초소", "수비대", "outpost", "checkpoint", "watchtower", "guardhouse", *COMMON_TAGS],
        "width": 12,
        "height": 10,
        "stamps": [
            {"part": "rd_watchtower_crown_4x3", "x": 4, "y": 0},
            {"part": "rd_watchtower_shaft_4x2", "x": 4, "y": 3},
            {"part": "rd_win_watchtower_belfry_2w", "x": 5, "y": 3},
            # Flanking lower wing roofs + central saddle
            {"part": "tc_roof_hip_l", "x": 0, "y": 5},
            {"part": "tc_roof_hip_mA", "x": 2, "y": 5},
            {"part": "tc_roof_hip_mB", "x": 3, "y": 5},
            {"part": "rd_watchtower_saddle_4x3", "x": 4, "y": 5},
            {"part": "rd_wing_roof_shadow_1x3", "x": 8, "y": 5},
            {"part": "tc_roof_hip_mB", "x": 9, "y": 5},
            {"part": "tc_roof_hip_r", "x": 10, "y": 5},
            # 1F fortified granite guardhouse wall
            _fplinth("granite", 0, 8, 12),
            {"part": "tw_win_arrow_slit_1w", "x": 1, "y": 8},
            {"part": "c09_addon_weapon_rack_2x1", "x": 2, "y": 9},
            {"part": "c09_banner_shield_1x2", "x": 4, "y": 8},
            {"part": "c09_sign_guard_crest_1x1", "x": 3, "y": 8},
            {"part": "cavity_arch_2x2", "x": 5, "y": 8},
            {"part": "c09_banner_shield_1x2", "x": 7, "y": 8},
            {"part": "c09_addon_weapon_rack_2x1", "x": 8, "y": 9},
            {"part": "tw_win_arrow_slit_1w", "x": 10, "y": 8},
        ],
        "doorEvents": [_door_arch(5, 8)],
    })

    # -------------------------------------------------------------------------
    # 4. c09_twin_gable_gatehouse — 쌍박공 마차 아치 성문루 (14x11, 2 doors -> large)
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c09_twin_gable_gatehouse",
        "name": "쌍박공 마차 아치 성문루",
        "enName": "Twin-Gable Portcullis Carriage Gatehouse",
        "description": "5칸 쌍둥이 석조 앞박공 날개 사이로 테라스 망루교와 쇠창살 포트컬리스(`c09_addon_portcullis_arch_2x2`)가 내려온 마차 통행 아치가 열린 성문루.",
        "cat": "castle",
        "interior": ["barracks"],
        "tags": ["성문", "성문루", "문루", "포트컬리스", "관문", "gatehouse", "portcullis", "city_gate", "archway", *COMMON_TAGS],
        "width": 14,
        "height": 11,
        "stamps": [
            # Central recessed fortified bridge & open carriageway arch (`x=4..9`, visible `x=5..8`)
            {"part": "tg_bridge_roof_terrace_6x3", "x": 4, "y": 1},
            {"part": "tg_wall_plaster2f_shaded_m", "x": 4, "y": 4},
            {"part": "tg_wall_plaster2f_mA", "x": 5, "y": 4},
            {"part": "tg_wall_plaster2f_mA", "x": 6, "y": 4},
            {"part": "tg_wall_plaster2f_mA", "x": 7, "y": 4},
            {"part": "tg_wall_plaster2f_mA", "x": 8, "y": 4},
            {"part": "tg_wall_plaster2f_shaded_m", "x": 9, "y": 4},
            {"part": "tg_win_guard_lancet_2x2", "x": 6, "y": 4},
            {"part": "tg_band_stone_shaded_m", "x": 4, "y": 6},
            {"part": "tg_band_stone_m", "x": 5, "y": 6},
            {"part": "tg_band_stone_m", "x": 6, "y": 6},
            {"part": "tg_band_stone_m", "x": 7, "y": 6},
            {"part": "tg_band_stone_m", "x": 8, "y": 6},
            {"part": "tg_band_stone_shaded_m", "x": 9, "y": 6},
            {"part": "tg_bridge_shadow_l_1x3", "x": 5, "y": 4},
            {"part": "tg_wall_stone1f_shaded_m", "x": 4, "y": 7},
            {"part": "tg_wall_stone1f_shaded_m", "x": 4, "y": 9},
            {"part": "tg_wall_stone1f_shaded_m", "x": 9, "y": 7},
            {"part": "tg_wall_stone1f_shaded_m", "x": 9, "y": 9},
            {"part": "tg_arch_carriage_4x4", "x": 5, "y": 7},
            # Heavy spiked wrought-iron portcullis lowered inside carriageway arch!
            {"part": "c09_addon_portcullis_arch_2x2", "x": 6, "y": 8},

            # West 5w Fortified Ashlar Gable Wing (`x=0..4, y=0..10`)
            {"part": "tg_gable5_north_cap_5x2", "x": 0, "y": 0},
            {"part": "tg_gable5_slope_5x1", "x": 0, "y": 2},
            {"part": "tg_gable5_front_ashlar_5x3", "x": 0, "y": 3},
            _fwall("granite", 0, 6, 5),
            {"part": "tg_win_guard_lancet_2x2", "x": 1, "y": 6},
            {"part": "tw_win_arrow_slit_1w", "x": 3, "y": 6},
            {"part": "c09_banner_shield_1x2", "x": 4, "y": 6},
            {"macro": "band_span", "x": 0, "y": 8, "w": 5, "left": "tg_band_stone_l", "mids": ["tg_band_stone_m"], "right": "tg_band_stone_r"},
            _fplinth("granite", 0, 9, 5),
            {"part": "cavity_arch_2x2", "x": 1, "y": 9},
            {"part": "tw_win_arrow_slit_1w", "x": 3, "y": 9},
            {"part": "c09_sign_guard_crest_1x1", "x": 4, "y": 9},

            # East 5w Fortified Ashlar Gable Wing (`x=9..13, y=0..10`)
            {"part": "tg_gable5_north_cap_5x2", "x": 9, "y": 0},
            {"part": "tg_gable5_slope_5x1", "x": 9, "y": 2},
            {"part": "tg_gable5_front_ashlar_5x3", "x": 9, "y": 3},
            _fwall("granite", 9, 6, 5),
            {"part": "c09_banner_shield_1x2", "x": 9, "y": 6},
            {"part": "tw_win_arrow_slit_1w", "x": 10, "y": 6},
            {"part": "tg_win_guard_lancet_2x2", "x": 11, "y": 6},
            {"macro": "band_span", "x": 9, "y": 8, "w": 5, "left": "tg_band_stone_l", "mids": ["tg_band_stone_m"], "right": "tg_band_stone_r"},
            _fplinth("granite", 9, 9, 5),
            {"part": "addon_lantern_lit", "x": 9, "y": 9},
            {"part": "tw_win_arrow_slit_1w", "x": 10, "y": 9},
            {"part": "cavity_arch_2x2", "x": 11, "y": 9},
        ],
        "doorEvents": [_door_arch(1, 9), _door_arch(11, 9)],
    })

    # -------------------------------------------------------------------------
    # 5. c09_forward_watch_garrison — 전방 돌출 망루 경비대 (12x10, large)
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c09_forward_watch_garrison",
        "name": "전방 돌출 망루 경비대",
        "enName": "Forward-Tower Watch Garrison",
        "description": "2층 석조 경비 본관 우측으로 4각 성가퀴 망루가 한 칸 전방 돌출하고, 쌍검 경비대 현판과 화톳불 화로·창 거치대가 입구를 지키는 치안 경비대.",
        "cat": "castle",
        "interior": ["barracks"],
        "tags": ["경비대", "치안대", "수비대", "위병소", "돌출망루", "garrison", "guardhouse", "city_watch", "watchtower", *COMMON_TAGS],
        "width": 12,
        "height": 10,
        "stamps": [
            # Recessed 2-storey Guardhouse Hall (`x=0..8` backing so x=8 seam behind tower has 0px gap, grounded at y=8!)
            {"part": "wt_chimney_stone_2x2", "x": 2, "y": 0},
            *_basalt_roof_span(0, 1, 9),
            _fwall("granite", 0, 4, 9, l_out=True, r_out=False),
            {"part": "cf_win_granite_2w", "x": 1, "y": 4},
            {"part": "c09_banner_shield_1x2", "x": 4, "y": 4},
            {"part": "cf_win_granite_2w", "x": 5, "y": 4},
            {"macro": "band_span", "x": 0, "y": 6, "w": 9, "left": "tg_band_stone_l", "mids": ["tg_band_stone_m"], "right": "tg_band_stone_shaded_m"},
            _fplinth("granite", 0, 7, 9, l_out=True, r_out=False),
            {"part": "ao_seam_left_1x6", "x": 8, "y": 3},
            {"part": "tw_win_arrow_slit_1w", "x": 1, "y": 7},
            {"part": "c09_sign_guard_crest_1x1", "x": 2, "y": 7},
            {"part": "cavity_arch_2x2", "x": 3, "y": 7},
            {"part": "c09_addon_brazier_2x1", "x": 5, "y": 8},
            {"part": "tw_win_arrow_slit_1w", "x": 7, "y": 7},

            # Forward-Projecting (+1 tile south to y=9!) Square Granite Battlement Watchtower (`x=8..11, y=0..9`)
            {"part": "cf_tower_granite_base_4w", "x": 8, "y": 8},
            {"part": "cf_tower_granite_shaft_b_4w", "x": 8, "y": 6},
            {"part": "cf_tower_granite_shaft_4w", "x": 8, "y": 4},
            {"part": "cf_tower_granite_top_4w", "x": 8, "y": 0},
            {"part": "c09_banner_shield_1x2", "x": 9, "y": 4},
        ],
        "doorEvents": [_door_arch(3, 7)],
    })

    # -------------------------------------------------------------------------
    # 6. c09_stone_barracks_hall — 석조 병영·훈련 막사 (16x9, 2 doors -> large)
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c09_stone_barracks_hall",
        "name": "석조 병영 훈련 막사",
        "enName": "Dressed Granite Regiment Barracks",
        "description": "장대한 16칸 화강암 2층 연대 병영관으로, 쌍둥이 연병장 출입문과 붉은 군기 열주, 전면 무기 거치대 쌍과 석조 중앙 박공이 위용을 갖춘 훈련 막사.",
        "cat": "castle",
        "interior": ["barracks"],
        "tags": ["병영", "막사", "연병장", "훈련소", "주둔지", "barracks", "regiment", "quarters", "military", *COMMON_TAGS],
        "width": 16,
        "height": 9,
        "stamps": [
            {"part": "wt_chimney_stone_2x2", "x": 2, "y": 0},
            {"part": "wt_chimney_stone_2x2", "x": 12, "y": 0},
            {"macro": "ridge_span", "x": 0, "y": 1, "w": 16, "left": "sl_roof_hip_l", "mids": ["sl_roof_hip_mA"], "right": "sl_roof_hip_r"},
            {"part": "ge_dormer_1x2", "x": 3, "y": 2},
            {"part": "sl_gable_front_4w", "x": 6, "y": 2},
            {"part": "ge_dormer_1x2", "x": 12, "y": 2},
            # 2F Granite Dormitory Hall
            _fwall("granite", 0, 4, 16),
            {"part": "cf_win_granite_2w", "x": 1, "y": 4},
            {"part": "c09_banner_shield_1x2", "x": 3, "y": 4},
            {"part": "cf_win_granite_2w", "x": 4, "y": 4},
            {"part": "c09_banner_shield_1x2", "x": 6, "y": 4},
            {"part": "sl_win_lancet_pair_2w", "x": 7, "y": 4},
            {"part": "c09_banner_shield_1x2", "x": 9, "y": 4},
            {"part": "cf_win_granite_2w", "x": 10, "y": 4},
            {"part": "c09_banner_shield_1x2", "x": 12, "y": 4},
            {"part": "cf_win_granite_2w", "x": 13, "y": 4},
            # Cornice band
            {"macro": "band_span", "x": 0, "y": 6, "w": 16, "left": "tg_band_stone_l", "mids": ["tg_band_stone_m"], "right": "tg_band_stone_r"},
            # 1F Plinth Wall + Twin Entrances + Weapon Racks
            _fplinth("granite", 0, 7, 16),
            {"part": "tw_win_arrow_slit_1w", "x": 1, "y": 7},
            {"part": "c09_sign_guard_crest_1x1", "x": 2, "y": 7},
            {"part": "cavity_double_2x2", "x": 3, "y": 7},
            {"part": "addon_lantern_lit", "x": 5, "y": 7},
            {"part": "c09_addon_weapon_rack_2x1", "x": 6, "y": 8},
            {"part": "c09_addon_weapon_rack_2x1", "x": 8, "y": 8},
            {"part": "addon_lantern_lit", "x": 10, "y": 7},
            {"part": "cavity_double_2x2", "x": 11, "y": 7},
            {"part": "c09_sign_guard_crest_1x1", "x": 13, "y": 7},
            {"part": "tw_win_arrow_slit_1w", "x": 14, "y": 7},
        ],
        "doorEvents": [_door_double(3, 7), _door_double(11, 7)],
    })

    # -------------------------------------------------------------------------
    # 7. c09_iron_bar_prison — 철창 감옥·구치소 (10x7, medium, featured_gif_index=6!)
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c09_iron_bar_prison",
        "name": "흑현무암 철창 감옥 구치소",
        "enName": "Basalt Iron-Barred Prison & Gaol",
        "description": "중후한 흑현무암 거석 외벽에 굵은 쇠창살 감방 창문(`c09_win_prison_bars_2w`·`1w`)과 감옥 열쇠 현판(`c09_sign_jail_keys_1x1`), 철갑 아치문이 달린 구치소.",
        "cat": "castle",
        "interior": ["barracks", "cellar"],
        "tags": ["감옥", "구치소", "감방", "지하감옥", "옥사", "철창", "prison", "jail", "gaol", "dungeon_cell", *COMMON_TAGS],
        "width": 10,
        "height": 7,
        "stamps": [
            *_basalt_roof_span(0, 0, 10),
            {"part": "mc_chimney_1x2", "x": 8, "y": 0},
            # 2F Upper Cellblock (`y=3..4`)
            _fwall("basalt", 0, 3, 10),
            {"part": "c09_win_prison_bars_2w", "x": 1, "y": 3},
            {"part": "c09_win_prison_bars_1w", "x": 4, "y": 3},
            {"part": "c09_win_prison_bars_1w", "x": 5, "y": 3},
            {"part": "c09_win_prison_bars_2w", "x": 7, "y": 3},
            # 1F Lower Cellblock & Guard Gate (`y=5..6`)
            _fplinth("basalt", 0, 5, 10),
            {"part": "c09_win_prison_bars_2w", "x": 1, "y": 5},
            {"part": "c09_sign_jail_keys_1x1", "x": 3, "y": 5},
            {"part": "cavity_arch_2x2", "x": 4, "y": 5},
            {"part": "addon_lantern_lit", "x": 6, "y": 5},
            {"part": "c09_win_prison_bars_1w", "x": 7, "y": 5},
            {"part": "c09_win_prison_bars_1w", "x": 8, "y": 5},
        ],
        "doorEvents": [_door_arch(4, 5)],
    })

    # -------------------------------------------------------------------------
    # 8. c09_armory_powder_house — 무기고·화약고 석조창고 (8x8, medium)
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c09_armory_powder_house",
        "name": "철문 무기고 화약고 석조창고",
        "enName": "Fortified Stone Armory & Powder Magazine",
        "description": "폭발과 습기를 막는 두꺼운 부벽(Buttress) 석벽과 좁은 총안구, 계단식 방화 박공, 붉은 방패 군기와 철갑 아치문을 갖춘 군용 무기고·화약고.",
        "cat": "castle",
        "interior": ["barracks", "warehouse"],
        "tags": ["무기고", "화약고", "병기고", "군수창고", "탄약고", "armory", "arsenal", "powder_house", "magazine", *COMMON_TAGS],
        "width": 8,
        "height": 8,
        "stamps": [
            *_basalt_roof_span(0, 1, 8),
            {"part": "bg_stepped_gable_4w", "x": 2, "y": 0},
            {"part": "cg_chimney_blast_furnace", "x": 6, "y": 0},
            # 2F Heavy Stone Vault Wall (`y=4..5`) + Corner Pilaster Buttresses (`y=4..7`)
            _fwall("basalt", 0, 4, 8),
            {"part": "tw_win_arrow_slit_1w", "x": 1, "y": 4},
            {"part": "c09_banner_shield_1x2", "x": 2, "y": 4},
            {"part": "tw_win_arrow_slit_1w", "x": 3, "y": 4},
            {"part": "tw_win_arrow_slit_1w", "x": 4, "y": 4},
            {"part": "c09_banner_shield_1x2", "x": 5, "y": 4},
            {"part": "tw_win_arrow_slit_1w", "x": 6, "y": 4},
            # 1F Heavy Basalt Plinth + Buttresses + Iron Arch Door + Weapon Rack
            _fplinth("basalt", 0, 6, 8),
            {"part": "sl_pilaster_buttress_4h", "x": 0, "y": 4},
            {"part": "sl_pilaster_buttress_4h", "x": 7, "y": 4},
            {"part": "c09_sign_guard_crest_1x1", "x": 2, "y": 6},
            {"part": "c09_addon_weapon_rack_2x1", "x": 1, "y": 7},
            {"part": "cavity_arch_2x2", "x": 3, "y": 6},
            {"part": "c09_addon_brazier_2x1", "x": 5, "y": 7},
        ],
        "doorEvents": [_door_arch(3, 6)],
    })

    # -------------------------------------------------------------------------
    # 9. c09_battlement_bastion — 성벽 보루·총안 요새관 (14x9, large)
    #    Dual cylindrical open-battlement turrets strictly on `sl_tower_base_cylinder_slit_4x3`!
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c09_battlement_bastion",
        "name": "성벽 보루 쌍원탑 총안 요새관",
        "enName": "Crenellated Dual-Turret Bastion",
        "description": "개방형 원형 성가퀴 쌍원탑(`sl_tower_open_battlement`)과 화강암 총안 성벽보도(Allure), 화톳불 화로와 철갑 성문을 결합한 방어선 핵심 보루 요새관.",
        "cat": "castle",
        "interior": ["barracks", "great_hall"],
        "tags": ["보루", "요새", "성벽", "총안", "성가퀴", "치성", "bastion", "battlement", "rampart", "stronghold", *COMMON_TAGS],
        "width": 14,
        "height": 9,
        "stamps": [
            # Central Crenellated Bastion Curtain Hall (`x=3..10` backing `w=8` so curved turret seams have 0px gap!)
            _fparapet("granite", 3, 2, 8, l_out=False, r_out=False),
            {"part": "c09_addon_brazier_2x1", "x": 4, "y": 2},
            {"part": "c09_addon_brazier_2x1", "x": 8, "y": 2},
            {"macro": "wall_span", "x": 3, "y": 4, "w": 8, "left": "sl_wall_ashlar_mA", "mids": ["sl_wall_ashlar_mA"], "right": "sl_wall_ashlar_mA"},
            {"macro": "band_span", "x": 3, "y": 6, "w": 8, "left": "sl_band_cornice_m", "mids": ["sl_band_cornice_m"], "right": "sl_band_cornice_m"},
            {"macro": "wall_span", "x": 3, "y": 7, "w": 8, "left": "sl_wall_plinth_m", "mids": ["sl_wall_plinth_m"], "right": "sl_wall_plinth_m"},
            {"part": "sl_win_lancet_pair_2w", "x": 4, "y": 4},
            {"part": "c09_banner_shield_1x2", "x": 6, "y": 4},
            {"part": "c09_banner_shield_1x2", "x": 7, "y": 4},
            {"part": "sl_win_lancet_pair_2w", "x": 8, "y": 4},
            {"part": "tw_win_arrow_slit_1w", "x": 4, "y": 7},
            {"part": "c09_sign_guard_crest_1x1", "x": 5, "y": 7},
            {"part": "cavity_arch_2x2", "x": 6, "y": 7},
            {"part": "addon_lantern_lit", "x": 8, "y": 7},
            {"part": "tw_win_arrow_slit_1w", "x": 9, "y": 7},

            # West & East Cylindrical Open-Battlement Turrets (`x=0..3` & `x=10..13`, strictly cylindrical bases!)
            {"part": "sl_tower_open_battlement", "x": 0, "y": 0},
            {"part": "sl_wall_cylinder_lancet_4w", "x": 0, "y": 4},
            {"part": "sl_tower_base_cylinder_slit_4x3", "x": 0, "y": 6},

            {"part": "sl_tower_open_battlement", "x": 10, "y": 0},
            {"part": "sl_wall_cylinder_lancet_4w", "x": 10, "y": 4},
            {"part": "sl_tower_base_cylinder_slit_4x3", "x": 10, "y": 6},
        ],
        "doorEvents": [_door_arch(6, 7)],
    })

    # -------------------------------------------------------------------------
    # 10. c09_inner_castle_keep — 영주 내성 성채 본관 (16x12, xlarge)
    # -------------------------------------------------------------------------
    buildings.append({
        "id": "c09_inner_castle_keep",
        "name": "영주 내성 천수 성채 본관",
        "enName": "Lord's Inner Castle Keep Donjon",
        "description": "청석 우진각 대천수각 크라운(`cf_crown_granite_donjon_6w`)이 중앙에 우뚝 솟고, 양익 5층 사각 성가퀴 귀탑과 총안 성벽보도, 왕실 방패 군기와 대성문이 감싸는 영주 내성 본관.",
        "cat": "castle",
        "interior": ["great_hall", "barracks"],
        "tags": ["성채", "내성", "천수각", "왕성", "본성", "영주성", "keep", "donjon", "citadel", "royal_castle", *COMMON_TAGS],
        "width": 16,
        "height": 12,
        "stamps": [
            # Upper Recessed Inner Keep Curtain (`x=3..12`, `y=3..8`) + Soaring Central 6w Donjon (`x=5..10`, `y=0..8`)!
            _fparapet("granite", 3, 3, 10, l_out=False, r_out=False),
            _fwall("granite", 5, 4, 6, l_out=True, r_out=True),
            {"part": "cf_crown_granite_donjon_6w", "x": 5, "y": 0},
            _fwall("granite", 3, 5, 10, l_out=False, r_out=False),
            _fwall("granite", 3, 7, 10, l_out=False, r_out=False),
            # Royal Keep Windows + Heraldic Banners
            {"part": "cf_win_granite_2w", "x": 4, "y": 5},
            {"part": "c09_banner_shield_1x2", "x": 6, "y": 5},
            {"part": "sl_win_lancet_stained", "x": 7, "y": 5},
            {"part": "c09_banner_shield_1x2", "x": 9, "y": 5},
            {"part": "cf_win_granite_2w", "x": 10, "y": 5},

            # Forward Lower Bailey Curtain Flanks (`x=3..5` & `x=10..12, y=8..11`)
            _fparapet("granite", 3, 8, 3, l_out=False, r_out=False),
            _fplinth("granite", 3, 10, 3, l_out=False, r_out=False),
            _fparapet("granite", 10, 8, 3, l_out=False, r_out=False),
            _fplinth("granite", 10, 10, 3, l_out=False, r_out=False),
            {"part": "c09_addon_weapon_rack_2x1", "x": 4, "y": 11},
            {"part": "c09_addon_brazier_2x1", "x": 10, "y": 11},

            # Central Projecting Royal Gatehouse (`cf_gate_granite_4w` at `x=6, y=7..10`)
            # with clean slate roof + real 24x32 animated iron arch doorway (`cavity_arch_2x2` at `x=7, y=9`)!
            {"part": "cf_gate_granite_4w", "x": 6, "y": 7},
            {"part": "cf_wall_granite_pmA", "x": 7, "y": 9},
            {"part": "cf_wall_granite_pmB", "x": 8, "y": 9},
            {"part": "cavity_arch_2x2", "x": 7, "y": 9},
            {"part": "c09_banner_shield_1x2", "x": 6, "y": 8},
            {"part": "c09_banner_shield_1x2", "x": 9, "y": 8},

            # Tall Continuous 5-Storey West & East Granite Corner Bastion Towers (`x=0..3` & `x=12..15, y=2..11`)!
            {"part": "cf_tower_granite_base_4w", "x": 0, "y": 10},
            {"part": "cf_tower_granite_shaft_b_4w", "x": 0, "y": 8},
            {"part": "cf_tower_granite_shaft_4w", "x": 0, "y": 6},
            {"part": "cf_tower_granite_top_4w", "x": 0, "y": 2},
            {"part": "c09_banner_shield_1x2", "x": 1, "y": 8},

            {"part": "cf_tower_granite_base_4w", "x": 12, "y": 10},
            {"part": "cf_tower_granite_shaft_b_4w", "x": 12, "y": 8},
            {"part": "cf_tower_granite_shaft_4w", "x": 12, "y": 6},
            {"part": "cf_tower_granite_top_4w", "x": 12, "y": 2},
            {"part": "c09_banner_shield_1x2", "x": 14, "y": 8},
        ],
        "doorEvents": [_door_arch(7, 9)],
    })

    return buildings


def main() -> None:
    saved_parts = build_c09_parts()
    lib = UnifiedPartLibrary([PARTS_DIR])
    buildings = build_10_buildings()
    pack_doc = emit_pack_outputs(
        PACK_SLUG,
        PACK_TITLE,
        OUT_DIR,
        buildings,
        lib,
        featured_gif_index=6,
    )
    summary = {
        "packSlug": pack_doc["packSlug"],
        "newPartsCount": pack_doc["newPartsCount"],
        "typesCount": pack_doc["typesCount"],
        "unique2LayerTiles": pack_doc["unique2LayerTiles"],
        "pvErrors": pack_doc["pvErrors"],
        "overlapErrors": pack_doc["overlapErrors"],
        "tiers": {b["id"]: b["tier"] for b in pack_doc["buildings"]},
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
