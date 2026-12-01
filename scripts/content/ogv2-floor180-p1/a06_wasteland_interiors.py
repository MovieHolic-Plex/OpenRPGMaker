#!/usr/bin/env python3
"""Worker A06 — Wasteland Ruins (`wasteland-ruins`) Bunker, Vault & Clinic Interiors (18 pieces).

Pure Carbon Medium 1-pass procedural pixel-art generator locked strictly to `fable-city.json`.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _pal import TRANSPARENT, Canvas, c, verify_and_publish  # noqa: E402


# ---------------------------------------------------------------------------
# Drawing helpers
# ---------------------------------------------------------------------------
def line(cv: Canvas, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
    dx = abs(x1 - x0)
    sx = 1 if x0 < x1 else -1
    dy = -abs(y1 - y0)
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        cv.px(x0, y0, col)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def hazard_band(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    period: int = 6,
    hi_y: bool = True,
) -> None:
    """Crisp 45-degree yellow/dark industrial hazard stripes."""
    for y in range(y0, y1):
        for x in range(x0, x1):
            is_ylw = ((x + y) % period) < (period // 2)
            if is_ylw:
                yi = 5 if (hi_y and y == y0) else (3 if y == y1 - 1 else 4)
                cv.px(x, y, c("yellow", yi))
            else:
                cv.px(x, y, c("kuro", 1 if y < y1 - 1 else 0))


def draw_rivets(cv: Canvas, xs: list[int], ys: list[int], hi_ramp: str = "steel", hi_i: int = 5, sh_i: int = 1) -> None:
    for ry in ys:
        for rx in xs:
            cv.px(rx, ry, c(hi_ramp, hi_i))
            cv.px(rx, ry + 1, c(hi_ramp, sh_i))


# ---------------------------------------------------------------------------
# 1. wl-f18-in-vault-steel-wall (4x3 = 64x48, structure)
# ---------------------------------------------------------------------------
def build_vault_steel_wall() -> Canvas:
    cv = Canvas(4, 3)

    # --- 3/4 Top Armored Bulkhead Deck (y=0..10) ---
    cv.hline(0, 64, 0, c("steel", 1))
    cv.hline(0, 64, 1, c("steel", 5))
    cv.rect(0, 2, 64, 9, c("steel", 4))
    # Recessed navy deck cells between structural cross-ribs every 16px
    for bx in range(0, 64, 16):
        cv.vline(bx, 1, 9, c("steel", 5))
        cv.vline(bx + 15, 1, 9, c("steel", 2))
        cv.rect(bx + 2, 3, bx + 14, 8, c("navy", 2))
        cv.hline(bx + 2, bx + 14, 3, c("navy", 1))
        cv.hline(bx + 2, bx + 14, 7, c("navy", 3))
        # Deck corner bolts
        cv.px(bx + 3, 4, c("steel", 5))
        cv.px(bx + 12, 4, c("steel", 5))
    cv.hline(0, 64, 9, c("steel", 6))
    cv.hline(0, 64, 10, c("steel", 1))

    # --- Overhead Horizontal Pressurized Conduit Pipe & Valve (y=10..15) ---
    cv.hline(0, 64, 10, c("steel", 1))
    cv.hline(0, 64, 11, c("steel", 6))
    cv.hline(0, 64, 12, c("steel", 4))
    cv.hline(0, 64, 13, c("steel", 2))
    cv.hline(0, 64, 14, c("kuro", 0))
    # Pipe clamp collars every 16px
    for cx in (7, 23, 39, 55):
        cv.rect(cx - 1, 10, cx + 2, 15, c("steel", 3))
        cv.vline(cx - 1, 10, 14, c("steel", 5))
        cv.vline(cx + 1, 10, 15, c("kuro", 1))
    # Brass shutoff valve & mini pressure gauge at x=45..50
    cv.rect(45, 9, 50, 15, c("orange", 3))
    cv.hline(45, 50, 9, c("orange", 5))
    cv.rect(46, 6, 49, 9, c("red", 4))
    cv.hline(45, 50, 6, c("red", 5))

    # --- Main Vertical Modular Steel/Navy Bulkhead Panels (y=15..40) ---
    cv.rect(0, 15, 64, 40, c("steel", 3))
    for m in range(4):
        x0 = m * 16
        # Vertical rib stiles
        cv.vline(x0, 15, 40, c("steel", 5))
        cv.vline(x0 + 1, 15, 40, c("steel", 4))
        cv.vline(x0 + 14, 15, 40, c("steel", 2))
        cv.vline(x0 + 15, 15, 40, c("steel", 1))

        # Upper recessed navy armor bay (y=16..25)
        cv.outline_box(x0 + 2, 16, x0 + 14, 25, c("navy", 2), c("navy", 0), hi=c("navy", 4), sh=c("navy", 1))
        # Subtle diagonal brushed sheen in bay
        line(cv, x0 + 4, 23, x0 + 9, 18, c("navy", 3))

        # Mid horizontal structural girder & yellow Vault trim (y=25..29)
        cv.hline(x0 + 1, x0 + 15, 25, c("steel", 5))
        cv.hline(x0 + 1, x0 + 15, 26, c("yellow", 4))
        cv.hline(x0 + 1, x0 + 15, 27, c("yellow", 2))
        cv.hline(x0 + 1, x0 + 15, 28, c("steel", 1))

        # Lower recessed steel/navy bay (y=29..39)
        cv.outline_box(x0 + 2, 29, x0 + 14, 39, c("navy", 1), c("kuro", 0), hi=c("navy", 3), sh=c("navy", 0))
        # Louver vents in bay 1 & 3, inspection plate in bay 0 & 2
        if m in (1, 3):
            for ly in (31, 33, 35, 37):
                cv.hline(x0 + 4, x0 + 12, ly, c("kuro", 0))
                cv.hline(x0 + 4, x0 + 12, ly - 1, c("steel", 3))
        else:
            cv.rect(x0 + 4, 31, x0 + 12, 37, c("steel", 2))
            cv.hline(x0 + 4, x0 + 12, 31, c("steel", 4))
            # Status LED on module 2
            if m == 2:
                cv.px(x0 + 6, 33, c("teal", 5))
                cv.px(x0 + 9, 33, c("yellow", 5))

        # Rivet columns along ribs
        draw_rivets(cv, [x0 + 1, x0 + 14], [17, 22, 31, 36])

    # --- Sloped Hazard Baseboard Kickplate (y=40..48) ---
    cv.hline(0, 64, 40, c("steel", 5))
    hazard_band(cv, 0, 41, 64, 45, period=6)
    cv.hline(0, 64, 45, c("steel", 2))
    cv.hline(0, 64, 46, c("steel", 1))
    cv.hline(0, 64, 47, c("kuro", 0))
    for bx in range(4, 64, 8):
        cv.px(bx, 46, c("steel", 4))
    return cv


# ---------------------------------------------------------------------------
# 2. wl-f18-in-cracked-bunker-wall (4x3 = 64x48, structure)
# ---------------------------------------------------------------------------
def build_cracked_bunker_wall() -> Canvas:
    cv = Canvas(4, 3)

    # --- 3/4 Top Poured Concrete Slab (y=0..10) ---
    cv.hline(0, 64, 0, c("pavement", 0))
    cv.rect(0, 1, 64, 9, c("concrete", 4))
    cv.hline(0, 64, 1, c("concrete", 5))
    # Slab expansion joints & weathered Aggregate speckles
    for jx in (16, 32, 48):
        cv.vline(jx, 1, 9, c("pavement", 2))
        cv.vline(jx + 1, 1, 9, c("concrete", 5))
    for sx, sy, ci in [(5, 4, 3), (11, 6, 5), (22, 3, 3), (27, 7, 2), (38, 4, 5), (44, 6, 3), (55, 3, 2), (60, 6, 5)]:
        cv.rect(sx, sy, sx + 2, sy + 2, c("concrete", ci))
    # Chipped top front concrete edge
    cv.hline(0, 64, 9, c("concrete", 6))
    for cx in (9, 10, 25, 39, 40, 41, 57):
        cv.px(cx, 9, c("pavement", 2))
    cv.hline(0, 64, 10, c("pavement", 1))

    # --- Rusted Iron Conduit Pipe Along Upper Wall (y=10..14) ---
    cv.hline(0, 64, 11, c("aka", 5))
    cv.hline(0, 64, 12, c("aka", 3))
    cv.hline(0, 64, 13, c("aka", 1))
    # Broken/sagged coupler & rust drip streaks
    for kx in (12, 30, 50):
        cv.rect(kx - 1, 10, kx + 2, 14, c("steel", 2))
        cv.px(kx, 10, c("steel", 4))
        # Rust stain weeping down concrete
        for dy in range(14, 21 + (kx % 5)):
            cv.px(kx, dy, c("orange", 1 if dy > 17 else 2))

    # --- Weathered Formwork Concrete Wall Face (y=14..42) ---
    for y in range(14, 42):
        row_band = (y - 14) // 9
        for x in range(64):
            # Subtle horizontal formwork seam every 9px & vertical panel seam every 32px
            if (y - 14) % 9 == 8:
                col = c("pavement", 2)
            elif (y - 14) % 9 == 0:
                col = c("concrete", 5 if (x + y) % 7 != 0 else 4)
            elif x in (0, 32):
                col = c("pavement", 2)
            else:
                # Damp darkening toward lower wall
                base_idx = 4 if y < 26 else (3 if y < 35 else 2)
                if ((x * 5 + y * 3 + row_band) % 13) == 0:
                    col = c("pavement", max(1, base_idx))
                elif ((x * 7 + y * 11) % 17) == 0:
                    col = c("concrete", min(5, base_idx + 1))
                else:
                    col = c("concrete", base_idx)
            cv.px(x, y, col)

    # Form-tie snap holes
    for ty in (18, 27, 36):
        for tx in (6, 24, 58):
            cv.px(tx, ty, c("pavement", 0))
            cv.px(tx + 1, ty + 1, c("concrete", 5))

    # --- Exposed Recessed Red-Brick Patch & Bent Rebar (x=33..54, y=18..36) ---
    # Irregular spalled plaster cutout mask
    for y in range(18, 37):
        inset_l = 33 + int(2.5 * math.sin(y * 0.45)) + (3 if y < 21 else 0) + (2 if y > 33 else 0)
        inset_r = 53 - int(2.0 * math.cos(y * 0.5)) - (3 if y < 20 else 0) - (2 if y > 34 else 0)
        if inset_l >= inset_r:
            continue
        # Deep shadow under top/left broken concrete lip
        cv.px(inset_l - 1, y, c("concrete", 5))
        cv.px(inset_r + 1, y, c("pavement", 1))
        for x in range(inset_l, inset_r + 1):
            ry = (y - 18) % 4
            row_i = (y - 18) // 4
            off = 4 if (row_i % 2) else 0
            if y <= 19 or x == inset_l:
                cv.px(x, y, c("brick", 0))  # cast shadow inside cavity
            elif ry == 3 or ((x + off) % 8 == 0):
                cv.px(x, y, c("stone", 1))  # mortar
            elif ry == 0:
                cv.px(x, y, c("brick", 5 if (x + row_i) % 3 else 4))
            else:
                cv.px(x, y, c("brick", 3 if (x // 8 + row_i) % 2 == 0 else 2))

        # Highlight along bottom broken concrete lip
        if y == 36:
            cv.hline(inset_l, inset_r + 1, y + 1, c("concrete", 5))

    # Exposed rusted rebar grid inside deepest part of spall (x=40..47, y=23..32)
    cv.vline(42, 22, 33, c("aka", 2))
    cv.vline(46, 21, 32, c("steel", 2))
    cv.hline(39, 49, 26, c("aka", 3))

    # --- Jagged Structural Fissure Crack on Left Side (x=10..25, y=15..39) ---
    crack_pts = [
        (14, 15), (15, 16), (15, 17), (16, 18), (17, 19), (16, 20), (17, 21),
        (18, 22), (19, 23), (19, 24), (20, 25), (19, 26), (18, 27), (18, 28),
        (19, 29), (20, 30), (21, 31), (21, 32), (20, 33), (19, 34), (19, 35), (18, 36),
    ]
    for cx, cy in crack_pts:
        cv.px(cx, cy, c("pavement", 0))
        cv.px(cx + 1, cy, c("concrete", 5))
    # Branch crack
    for cx, cy in [(16, 21), (15, 22), (13, 23), (12, 24), (11, 25)]:
        cv.px(cx, cy, c("pavement", 0))
        cv.px(cx, cy + 1, c("concrete", 4))

    # --- Cracked Concrete Baseboard & Rubble Toe (y=42..48) ---
    cv.hline(0, 64, 42, c("pavement", 4))
    cv.rect(0, 43, 64, 47, c("pavement", 1))
    cv.hline(0, 64, 46, c("pavement", 0))
    cv.hline(0, 64, 47, c("asphalt", 0))
    # Fallen brick & concrete crumbs along base below spall
    for rx, rw, col in [(36, 3, c("brick", 3)), (41, 4, c("concrete", 4)), (47, 3, c("brick", 4)), (18, 3, c("concrete", 3))]:
        cv.rect(rx, 45, rx + rw, 47, col)
        cv.px(rx, 45, c("concrete", 5) if col == c("concrete", 4) else col)
    return cv


# ---------------------------------------------------------------------------
# 3. wl-f18-in-cryo-stasis-pod (2x3 = 32x48, tall_furniture)
# ---------------------------------------------------------------------------
def build_cryo_stasis_pod() -> Canvas:
    cv = Canvas(2, 3)

    # Ground contact shadow
    cv.ellipse_fill(16.0, 44.0, 12.5, 3.0, c("asphalt", 0))

    # Back-left insulated cryo coolant hose curving into top cap (x=3..8, y=5..36)
    for y in range(7, 36):
        hx = 4 if 10 <= y <= 32 else 5
        cv.px(hx, y, c("kuro", 2 if y % 3 else 3))
        cv.px(hx + 1, y, c("teal", 2 if y % 4 == 0 else 1))
        cv.px(hx + 2, y, c("kuro", 0))

    # --- 3/4 Cylindrical Armored Top Cap (x=6..25, y=2..13) ---
    for y in range(2, 14):
        dy = (y - 7.5) / 5.5
        span = math.sqrt(max(0.0, 1.0 - dy * dy))
        lx = int(round(15.5 - 9.5 * span))
        rx = int(round(15.5 + 9.5 * span))
        for x in range(lx, rx + 1):
            if x == lx or x == rx or y == 2:
                col = c("steel", 1) if x < 16 else c("kuro", 0)
            elif y >= 11:
                col = c("steel", 2 if x > 18 else (5 if x < 12 else 3))
            else:
                # Inner glowing cryo-seal ring on 3/4 top lid
                d_in = math.hypot((x - 15.5) / 5.5, (y - 6.8) / 2.6)
                if 0.65 <= d_in <= 1.0:
                    col = c("teal", 5 if x < 15 else 3)
                elif d_in < 0.65:
                    col = c("steel", 4 if x < 16 else 3)
                else:
                    col = c("steel", 6 if (x < 13 and y < 7) else (5 if x < 17 else 3))
            cv.px(x, y, col)

    # --- Vertical Frost-Blue Curved Glass Stasis Chamber (x=6..25, y=12..35) ---
    for y in range(12, 36):
        for x in range(6, 26):
            # Left & right vertical steel mullions
            if x in (6, 7):
                col = c("steel", 1 if x == 6 else 5)
            elif x in (24, 25):
                col = c("kuro", 0 if x == 25 else 2)
            else:
                # Cylindrical frost-blue chamber shading
                nx = (x - 15.5) / 8.5  # -1..+1
                is_rime = (y <= 14 and (x + y) % 2 == 0) or (y >= 33 and (x * 3 + y) % 3 == 0)
                # Subtle suspended human headrest/shoulder cryo-cradle silhouette inside
                in_cradle = (13 <= x <= 18 and 16 <= y <= 20) or (11 <= x <= 20 and 21 <= y <= 30)
                if x in (9, 10) and 14 <= y <= 32:
                    # Bright vertical cylindrical specular highlight
                    col = c("white", 6) if (x == 9 and 15 <= y <= 26) else c("glass", 6)
                elif is_rime:
                    col = c("coolwhite", 5 if nx < 0 else 4)
                elif in_cradle and ((x + y) % 2 == 0 or 14 <= x <= 17):
                    col = c("glass", 2 if y < 21 else 1)
                elif nx < -0.35:
                    col = c("glass", 5)
                elif nx < 0.25:
                    col = c("teal", 4 if y < 24 else 3)
                elif nx < 0.65:
                    col = c("glass", 3)
                else:
                    col = c("glass", 1)
            cv.px(x, y, col)

    # Mid-height stainless clamp ring with status clasp (y=23..24)
    cv.hline(6, 26, 23, c("steel", 5))
    cv.hline(6, 26, 24, c("steel", 1))
    cv.rect(14, 22, 18, 25, c("steel", 4))
    cv.px(15, 23, c("teal", 5))

    # --- Side Telemetry Pod with Status Gauges (x=24..29, y=18..33) ---
    cv.outline_box(24, 18, 30, 33, c("steel", 2), c("kuro", 0), hi=c("steel", 5), sh=c("steel", 1))
    # Pressure dial & biometry LEDs
    cv.rect(25, 20, 29, 24, c("coolwhite", 5))
    cv.px(27, 21, c("red", 4))
    cv.px(26, 22, c("teal", 3))
    cv.px(25, 26, c("foliage", 5))
    cv.px(27, 26, c("teal", 5))
    cv.px(25, 28, c("yellow", 5))
    cv.hline(25, 29, 30, c("kuro", 1))

    # --- Heavy Octagonal Base Pedestal (x=4..27, y=34..45) ---
    for y in range(34, 45):
        chamfer = 2 if y in (34, 44) else (1 if y in (35, 43) else 0)
        lx, rx = 4 + chamfer, 27 - chamfer
        for x in range(lx, rx + 1):
            if x == lx or x == rx or y == 44:
                col = c("kuro", 0)
            elif y <= 36:
                col = c("steel", 6 if x < 13 else (4 if x < 21 else 2))
            elif y in (38, 39):
                # Hazard stripe collar
                col = c("yellow", 4 if x < 20 else 3) if ((x + y) % 4 < 2) else c("kuro", 1)
            elif 41 <= y <= 42 and 10 <= x <= 21:
                col = c("kuro", 0) if x % 2 == 0 else c("steel", 3)  # exhaust vent
            else:
                col = c("navy", 3 if x < 12 else (2 if x < 21 else 1))
            cv.px(x, y, col)
    return cv


# ---------------------------------------------------------------------------
# 4. wl-f18-in-decon-rad-shower (3x3 = 48x48, tall_furniture)
# ---------------------------------------------------------------------------
def build_decon_rad_shower() -> Canvas:
    cv = Canvas(3, 3)

    # Ground contact shadow around pan
    cv.drop_shadow(5, 45, 45, 47, c("asphalt", 0))
    cv.drop_shadow(43, 34, 45, 46, c("asphalt", 0))

    # --- 1. Floor 3/4 Stainless Drainage Pan & Slotted Grate (x=4..43, y=31..45) ---
    cv.outline_box(4, 31, 44, 42, c("steel", 3), c("steel", 0), hi=c("steel", 5), sh=c("steel", 1))
    # Recessed dark sump & stainless grate bars
    cv.rect(7, 33, 41, 40, c("kuro", 0))
    for gx in range(8, 40, 3):
        cv.vline(gx, 33, 40, c("steel", 4 if gx < 28 else 3))
    cv.hline(7, 41, 36, c("steel", 2))
    # Glowing cyan decon runoff glint in central drain
    cv.rect(22, 35, 26, 38, c("teal", 3))
    cv.px(23, 36, c("teal", 5))
    # Front beveled hazard threshold step (y=41..45)
    cv.hline(4, 44, 41, c("steel", 6))
    hazard_band(cv, 5, 42, 43, 45, period=6)
    cv.vline(4, 41, 45, c("steel", 1))
    cv.vline(43, 41, 45, c("kuro", 0))
    cv.hline(4, 44, 45, c("kuro", 0))

    # --- 2. Back-Row Structural Frame Uprights (drawn behind spray mist, x=9..12 & x=35..38) ---
    for bx in (9, 35):
        cv.rect(bx, 6, bx + 3, 33, c("steel", 2))
        cv.vline(bx, 6, 33, c("steel", 4))
        cv.vline(bx + 2, 6, 33, c("steel", 0))
        # Horizontal side-spray nozzles inside booth
        for ny in (16, 22, 28):
            dir_x = bx + 3 if bx < 24 else bx - 2
            cv.rect(dir_x, ny, dir_x + 2, ny + 2, c("orange", 4))

    # Subtle decon mist droplets inside booth archway
    for mx, my, col in [
        (17, 17, c("glass", 5)), (23, 18, c("teal", 5)), (30, 17, c("glass", 5)),
        (15, 21, c("teal", 4)), (21, 23, c("glass", 6)), (26, 21, c("teal", 4)), (32, 22, c("glass", 5)),
        (18, 27, c("glass", 4)), (24, 28, c("teal", 4)), (29, 26, c("glass", 5)),
    ]:
        cv.px(mx, my, col)

    # --- 3. Front Stainless Uprights with Hazard Collars & Pull Chain (x=5..9 & x=39..43, y=9..42) ---
    for fx in (5, 39):
        cv.rect(fx, 10, fx + 4, 42, c("steel", 3))
        cv.vline(fx, 10, 42, c("steel", 1))
        cv.vline(fx + 1, 10, 42, c("steel", 6))
        cv.vline(fx + 3, 10, 42, c("kuro", 0))
        # Hazard band near bottom & mid clamp
        hazard_band(cv, fx + 1, 35, fx + 3, 40, period=4)
        cv.hline(fx, fx + 4, 21, c("steel", 5))
        cv.hline(fx, fx + 4, 22, c("steel", 1))

    # Right post emergency pull-triangle & pressure gauge
    cv.vline(37, 13, 22, c("steel", 4))
    cv.hline(35, 40, 22, c("yellow", 5))
    cv.hline(36, 39, 23, c("yellow", 4))
    cv.px(37, 24, c("red", 4))
    # Left post round pressure dial
    cv.rect(3, 18, 7, 22, c("coolwhite", 5))
    cv.hline(3, 7, 18, c("steel", 1))
    cv.px(4, 19, c("red", 4))
    cv.px(5, 20, c("teal", 3))

    # --- 4. Overhead 3/4 Piping Canopy, Hazard Header & 3 Spray Nozzles (y=1..16) ---
    # Back canopy bar (y=4..7) + side rafters connecting front & back
    cv.outline_box(8, 4, 40, 7, c("steel", 3), c("steel", 0), hi=c("steel", 5))
    for sx in (6, 38):
        line(cv, sx + 3, 5, sx, 10, c("steel", 5))
        line(cv, sx + 4, 5, sx + 1, 10, c("steel", 3))
        line(cv, sx + 5, 6, sx + 2, 10, c("steel", 1))
    # Center overhead water supply manifold pipe (y=6..10)
    cv.rect(12, 7, 36, 10, c("steel", 4))
    cv.hline(12, 36, 7, c("steel", 6))
    # Front 3/4 canopy header beam with yellow/black stripes (x=4..44, y=9..14)
    cv.outline_box(4, 9, 44, 14, c("steel", 4), c("kuro", 0), hi=c("steel", 6))
    hazard_band(cv, 6, 10, 42, 13, period=6)
    # 3 Brass/Steel Conical Overhead Spray Nozzles (x=16, 23, 30)
    for nx in (16, 23, 30):
        cv.rect(nx, 13, nx + 3, 15, c("orange", 4))
        cv.hline(nx - 1, nx + 4, 15, c("steel", 5))
        cv.hline(nx - 1, nx + 4, 16, c("steel", 1))
    # Top radiation warning strobe beacon at center (x=21..27, y=1..5)
    cv.rect(21, 4, 27, 6, c("steel", 2))
    cv.rect(22, 1, 26, 4, c("orange", 5))
    cv.px(22, 1, c("yellow", 5))
    cv.px(25, 2, c("red", 4))
    return cv


# ---------------------------------------------------------------------------
# 5. wl-f18-in-chem-lab-bench (4x2 = 64x32, low_furniture)
# ---------------------------------------------------------------------------
def build_chem_lab_bench() -> Canvas:
    cv = Canvas(4, 2)

    # Ground shadow
    cv.drop_shadow(4, 29, 62, 31, c("asphalt", 0))

    # --- 1. Bench Front Frame, Drawers, Open Kneehole & Reagent Locker (y=18..30) ---
    # Four heavy tubular steel legs
    for lx in (3, 21, 41, 58):
        cv.rect(lx, 18, lx + 3, 30, c("steel", 2))
        cv.vline(lx, 18, 30, c("steel", 4))
        cv.vline(lx + 2, 18, 30, c("kuro", 0))
        cv.hline(lx, lx + 3, 29, c("kuro", 0))

    # Left 2-drawer steel reagent cabinet (x=6..21, y=19..28)
    cv.outline_box(6, 19, 21, 28, c("steel", 3), c("steel", 0), hi=c("steel", 4), sh=c("steel", 1))
    cv.hline(7, 20, 23, c("steel", 0))
    cv.hline(7, 20, 24, c("steel", 4))
    for hy in (21, 26):
        cv.rect(11, hy, 16, hy + 1, c("steel", 6))
        cv.px(8, hy, c("yellow", 4))

    # Center open kneehole & bottom stretcher shelf with amber acid carboy (x=24..41, y=19..28)
    cv.rect(24, 19, 41, 27, c("asphalt", 1))
    cv.hline(24, 41, 26, c("steel", 3))
    cv.hline(24, 41, 27, c("steel", 1))
    # Amber acid carboy + steel waste pail on lower shelf
    cv.rect(26, 21, 32, 26, c("orange", 2))
    cv.rect(27, 22, 29, 25, c("orange", 4))
    cv.rect(28, 20, 30, 21, c("coolwhite", 4))
    cv.rect(34, 22, 39, 26, c("steel", 2))
    cv.hline(34, 39, 22, c("steel", 5))

    # Right hazmat cabinet (x=44..58, y=19..28)
    cv.outline_box(44, 19, 58, 28, c("midori", 2), c("kuro", 0), hi=c("midori", 4), sh=c("midori", 1))
    cv.vline(51, 20, 27, c("midori", 0))
    # Yellow warning diamond on right door
    cv.rect(53, 22, 56, 25, c("yellow", 4))
    cv.px(54, 23, c("red", 4))

    # --- 2. Scarred 3/4 Steel & Dark Slate-Wood Worktop (x=2..62, y=8..19) ---
    cv.outline_box(2, 8, 62, 17, c("tarmac", 2), c("steel", 1), hi=c("steel", 5))
    # Scarred chemical slate/plank top texture inside steel rim
    for y in range(10, 16):
        for x in range(4, 60):
            col = c("tarmac", 3 if (x + y * 3) % 7 != 0 else 2)
            if y in (12, 14) and 15 <= x <= 48 and x % 11 == 0:
                col = c("wood", 3)
            cv.px(x, y, col)
    # Acid/scorch blotch near burner
    cv.ellipse_fill(13, 13, 4.0, 1.8, c("asphalt", 1))
    cv.px(29, 14, c("teal", 3))
    cv.px(30, 14, c("teal", 4))
    # Thick riveted front steel edge (y=17..19)
    cv.hline(2, 62, 17, c("steel", 5))
    cv.hline(2, 62, 18, c("steel", 2))
    cv.hline(2, 62, 19, c("kuro", 0))
    for rx in range(5, 60, 9):
        cv.px(rx, 18, c("steel", 5))

    # --- 3. Lab Apparatus on Tabletop (y=1..15) ---
    # (A) Left: Iron ring-stand, Bunsen burner with cyan flame & glowing orange retort flask (x=6..19)
    cv.rect(6, 13, 12, 15, c("kuro", 2))
    cv.vline(7, 2, 14, c("steel", 3))
    cv.hline(7, 16, 7, c("steel", 4))
    # Bunsen burner & blue flame
    cv.rect(12, 11, 14, 14, c("orange", 4))
    cv.px(12, 10, c("teal", 5))
    cv.px(13, 9, c("glass", 6))
    cv.px(12, 9, c("blue", 4))
    # Round-bottom glass flask filled with glowing orange reagent
    cv.ellipse_fill(13.0, 6.0, 3.2, 3.0, c("glass", 4))
    cv.ellipse_fill(13.0, 6.8, 2.5, 1.9, c("orange", 4))
    cv.px(12, 6, c("yellow", 5))
    cv.px(11, 4, c("white", 6))
    cv.rect(12, 2, 15, 4, c("glass", 5))

    # (B) Condenser glass bridge feeding into glowing Teal Erlenmeyer flask & test-tube rack (x=15..41)
    line(cv, 15, 3, 25, 6, c("glass", 5))
    line(cv, 15, 4, 25, 7, c("teal", 4))
    # Conical Erlenmeyer flask at x=23..30, y=6..14
    cv.rect(25, 6, 28, 9, c("glass", 5))
    for fy, hw in [(9, 2), (10, 3), (11, 3), (12, 4), (13, 4)]:
        cv.hline(26 - hw, 27 + hw, fy, c("teal", 4 if fy < 12 else 3))
        cv.px(26 - hw, fy, c("glass", 6))
        cv.px(27 + hw - 1, fy, c("teal", 1))
    cv.px(25, 11, c("white", 6))

    # Wooden test-tube rack with colorful serum vials (x=32..42, y=8..14)
    cv.rect(32, 10, 42, 11, c("wood", 5))
    cv.rect(32, 13, 42, 15, c("wood", 3))
    cv.vline(32, 10, 15, c("wood", 2))
    cv.vline(41, 10, 15, c("wood", 1))
    for vx, vcol in [(34, c("red", 4)), (36, c("teal", 5)), (38, c("yellow", 4)), (40, c("foliage", 5))]:
        cv.px(vx, 8, c("glass", 6))
        cv.px(vx, 9, c("glass", 5))
        cv.vline(vx, 11, 13, vcol)

    # (C) Right: Benchtop Clinical Centrifuge & Brass Microscope (x=44..59)
    cv.outline_box(44, 7, 54, 15, c("coolwhite", 3), c("steel", 1), hi=c("coolwhite", 5), sh=c("coolwhite", 1))
    # Domed dark rotor lid on 3/4 top
    cv.ellipse_fill(49.0, 8.5, 3.5, 2.0, c("kuro", 2))
    cv.ellipse_fill(48.5, 8.0, 2.0, 1.0, c("steel", 4))
    cv.px(46, 12, c("foliage", 5))
    cv.px(48, 12, c("yellow", 4))
    cv.rect(50, 12, 53, 14, c("kuro", 1))
    # Compact microscope at x=55..59, y=5..14
    cv.rect(55, 12, 60, 14, c("kuro", 1))
    cv.vline(58, 6, 13, c("orange", 4))
    line(cv, 55, 5, 58, 8, c("steel", 5))
    cv.px(55, 5, c("kuro", 0))
    cv.hline(55, 58, 10, c("steel", 4))
    return cv


# ---------------------------------------------------------------------------
# 6. wl-f18-in-armory-cage-locker (3x3 = 48x48, tall_furniture)
# ---------------------------------------------------------------------------
def build_armory_cage_locker() -> Canvas:
    cv = Canvas(3, 3)

    # Ground shadow
    cv.drop_shadow(5, 45, 45, 47, c("asphalt", 0))
    cv.drop_shadow(44, 14, 46, 46, c("asphalt", 0))

    # --- 1. 3/4 Olive-Steel Locker Roof + Top Ammo Crate Prop (x=4..44, y=2..13) ---
    cv.outline_box(4, 5, 44, 13, c("midori", 3), c("midori", 0), hi=c("midori", 5), sh=c("midori", 1))
    for rx in (14, 24, 34):
        cv.vline(rx, 6, 12, c("midori", 2))
    # Surplus olive wooden/steel ammo box & rolled canvas tarp on top-left (breaks boxy outline!)
    cv.outline_box(7, 1, 20, 9, c("midori", 4), c("midori", 0), hi=c("midori", 6), sh=c("midori", 2))
    cv.hline(9, 18, 5, c("yellow", 4))  # stencil stripe
    cv.rect(22, 3, 31, 8, c("straw", 3))
    cv.hline(22, 31, 3, c("straw", 5))
    cv.vline(25, 3, 8, c("wood", 2))
    cv.vline(28, 3, 8, c("wood", 2))

    # --- 2. Main Olive-Drab & Steel Locker Body (x=4..44, y=12..44) ---
    cv.outline_box(4, 12, 44, 44, c("midori", 2), c("kuro", 0), hi=c("midori", 4), sh=c("midori", 1))
    # Left/center/right heavy angle-iron stiles
    cv.vline(5, 13, 43, c("midori", 4))
    cv.rect(22, 13, 26, 43, c("steel", 2))
    cv.vline(23, 13, 43, c("steel", 4))

    # --- Left Mesh Door Cavity: 3 Standing Service Rifles (x=7..22, y=15..40) ---
    cv.rect(7, 15, 22, 40, c("kuro", 0))
    cv.hline(7, 22, 27, c("wood", 2))  # notched barrel rest bar
    for rx in (9, 14, 18):
        # Rifle barrel, receiver, wooden handguard & buttstock
        cv.vline(rx + 1, 17, 28, c("steel", 5))
        cv.rect(rx, 24, rx + 3, 31, c("steel", 3))
        cv.rect(rx, 21, rx + 2, 25, c("wood", 5))
        cv.rect(rx, 33, rx + 3, 39, c("wood", 4))
        cv.vline(rx + 2, 34, 39, c("wood", 2))
        cv.px(rx + 2, 28, c("steel", 4))  # curved magazine

    # --- Right Mesh Door Cavity: 3 Shelves of Ammo Cans & SMG (x=26..41, y=15..40) ---
    cv.rect(26, 15, 41, 40, c("kuro", 0))
    # Shelf 1 (y=16..23): .308 & 5.56 olive/yellow ammo cans
    cv.hline(26, 41, 23, c("steel", 3))
    cv.outline_box(27, 17, 33, 23, c("midori", 3), c("midori", 1), hi=c("midori", 5))
    cv.hline(28, 32, 20, c("yellow", 4))
    cv.outline_box(34, 18, 40, 23, c("midori", 4), c("midori", 1), hi=c("midori", 5))
    cv.px(36, 20, c("yellow", 5))
    # Shelf 2 (y=25..32): red shotgun shell box, steel grenade crate
    cv.hline(26, 41, 32, c("steel", 3))
    cv.rect(27, 27, 32, 32, c("red", 3))
    cv.hline(27, 32, 27, c("red", 5))
    cv.outline_box(33, 26, 40, 32, c("steel", 3), c("steel", 1), hi=c("steel", 5))
    hazard_band(cv, 34, 29, 39, 31, period=4)
    # Bottom bay (y=33..40): heavy wooden ordnance crate
    cv.outline_box(27, 34, 40, 40, c("wood", 3), c("wood", 1), hi=c("wood", 5))
    cv.hline(29, 38, 37, c("yellow", 4))

    # --- Wire Mesh Overlay on Both Doors (crisp diamond security grid!) ---
    for bx0, bx1 in [(7, 22), (26, 41)]:
        # Inner steel door frame
        cv.hline(bx0, bx1, 15, c("steel", 1))
        cv.hline(bx0, bx1, 39, c("steel", 4))
        for y in range(16, 39):
            for x in range(bx0, bx1):
                if (x + y) % 4 == 0 or (x - y) % 4 == 0:
                    # Semi-open mesh feel using crisp alternating steel wire pixels
                    if (x + y) % 2 == 0 and ((x // 2 + y // 2) % 2 == 0):
                        cv.px(x, y, c("steel", 4 if x < bx0 + 7 else 3))

    # Center security hasp & brass padlock (x=21..27, y=26..31)
    cv.rect(21, 26, 27, 28, c("steel", 5))
    cv.rect(23, 28, 26, 31, c("yellow", 4))
    cv.px(23, 28, c("yellow", 5))

    # Short corner legs at bottom (y=44..46)
    cv.rect(5, 44, 9, 46, c("steel", 2))
    cv.rect(39, 44, 43, 46, c("kuro", 1))
    return cv


# ---------------------------------------------------------------------------
# 7. wl-f18-in-medkit-wall-cabinet (2x2 = 32x32, wall_mounted, hang=True)
# ---------------------------------------------------------------------------
def build_medkit_wall_cabinet() -> Canvas:
    cv = Canvas(2, 2)

    # Wall drop shadow (bottom + right)
    cv.drop_shadow(5, 27, 30, 29, c("asphalt", 0))
    cv.drop_shadow(28, 7, 30, 28, c("asphalt", 0))

    # --- Top Small Props Resting on Cabinet Roof (breaks rectangular silhouette, y=1..5) ---
    # Amber antiseptic bottle & gauze roll on top-left
    cv.rect(7, 2, 11, 6, c("orange", 3))
    cv.px(8, 1, c("coolwhite", 5))
    cv.px(8, 3, c("orange", 5))
    cv.rect(12, 3, 16, 6, c("white", 6))
    cv.hline(12, 16, 4, c("red", 4))

    # --- 3/4 Enameled White/Rusty Steel Cabinet Top (x=3..28, y=4..9) ---
    cv.outline_box(3, 4, 28, 9, c("coolwhite", 4), c("coolwhite", 0), hi=c("white", 6), sh=c("coolwhite", 2))
    # Chipped rust patch on right top corner
    cv.rect(23, 5, 27, 8, c("aka", 3))
    cv.px(24, 5, c("orange", 4))

    # --- Front Cabinet Body (x=3..28, y=8..27) ---
    cv.outline_box(3, 8, 28, 27, c("coolwhite", 4), c("steel", 0), hi=c("white", 6), sh=c("coolwhite", 1))

    # Left Door (x=4..16, y=9..26): Enameled white panel with bold Red Cross & rust streaks
    cv.outline_box(4, 9, 16, 26, c("coolwhite", 5), c("coolwhite", 1), hi=c("white", 6), sh=c("coolwhite", 2))
    # Crisp 6x6 Red Cross emblem centered at (10, 16)
    cv.rect(9, 13, 11, 20, c("red", 3))
    cv.rect(7, 15, 13, 18, c("red", 3))
    cv.hline(7, 13, 15, c("red", 4))
    cv.px(9, 13, c("red", 4))
    # Rust drips from top hinge & bottom corner
    cv.vline(4, 11, 15, c("aka", 3))
    cv.rect(4, 23, 8, 26, c("aka", 2))
    cv.px(5, 24, c("orange", 3))
    # Chrome latch handle
    cv.vline(14, 16, 19, c("steel", 4))

    # Right Windowed/Open Compartment (x=16..27, y=9..26): Stimpaks & Bandages inside!
    cv.rect(17, 10, 26, 25, c("glass", 1))
    cv.hline(17, 26, 17, c("steel", 4))  # middle metal shelf
    # Top shelf (y=11..17): 2 Red-vial Stimpaks with silver needles/gauges + cyan Med-X
    for sx in (18, 21):
        cv.vline(sx, 11, 13, c("steel", 6))  # syringe needle/cap
        cv.rect(sx, 13, sx + 2, 17, c("red", 4))
        cv.px(sx + 1, 14, c("coolwhite", 5))  # micro gauge
    cv.rect(24, 12, 26, 17, c("teal", 4))
    cv.px(24, 11, c("white", 6))
    # Bottom shelf (y=19..25): white bandage rolls & orange buffout bottle
    cv.rect(18, 20, 22, 25, c("white", 6))
    cv.vline(20, 20, 25, c("coolwhite", 2))
    cv.hline(18, 22, 22, c("red", 4))
    cv.rect(23, 20, 26, 25, c("orange", 4))
    cv.hline(23, 26, 20, c("white", 5))
    # Subtle glass glint at upper-left of window
    line(cv, 17, 12, 19, 10, c("glass", 5))

    # Top/bottom wall mounting tabs
    for mx in (6, 24):
        cv.rect(mx, 2, mx + 2, 4, c("steel", 3))
        cv.rect(mx, 27, mx + 2, 28, c("steel", 2))
    return cv


# ---------------------------------------------------------------------------
# 8. wl-f18-in-crt-mainframe-bank (4x3 = 64x48, tall_furniture)
# ---------------------------------------------------------------------------
def build_crt_mainframe_bank() -> Canvas:
    cv = Canvas(4, 3)

    # Ground shadow (including protruding operator console)
    cv.drop_shadow(4, 45, 62, 47, c("asphalt", 0))
    cv.drop_shadow(20, 46, 48, 48, c("asphalt", 0))

    # --- 1. 3/4 Armored Mainframe Top Deck & Overhead Conduit (x=3..61, y=2..12) ---
    cv.outline_box(3, 4, 61, 12, c("steel", 3), c("kuro", 0), hi=c("steel", 5), sh=c("steel", 1))
    # Module seam lines & recessed dark heat-sink vents on roof
    cv.vline(23, 5, 11, c("steel", 1))
    cv.vline(43, 5, 11, c("steel", 1))
    for vx in (7, 27, 47):
        cv.rect(vx, 6, vx + 11, 9, c("kuro", 1))
        for sx in range(vx + 1, vx + 10, 2):
            cv.vline(sx, 6, 9, c("steel", 4))
    # Orange rotary status beacon + thick cable bundle on top-left (non-boxy silhouette)
    cv.rect(12, 1, 16, 4, c("orange", 5))
    cv.px(13, 1, c("yellow", 5))
    cv.rect(49, 2, 57, 5, c("kuro", 2))
    cv.hline(49, 57, 2, c("steel", 4))

    # --- 2. Main Cabinet Facade (x=3..61, y=12..45) ---
    cv.outline_box(3, 12, 61, 45, c("navy", 2), c("kuro", 0), hi=c("steel", 5), sh=c("kuro", 1))
    cv.vline(23, 12, 44, c("kuro", 0))
    cv.vline(24, 13, 44, c("steel", 4))
    cv.vline(43, 12, 44, c("kuro", 0))
    cv.vline(44, 13, 44, c("steel", 4))

    # --- Left Bay (x=5..22, y=14..32): Twin Reel-to-Reel Magnetic Tape Drives ---
    cv.outline_box(5, 14, 22, 32, c("kuro", 1), c("kuro", 0), hi=c("steel", 3))
    for cx in (9.5, 17.5):
        # 7x7 circular spoked silver tape reels
        cv.ellipse_fill(cx, 19.5, 3.4, 3.4, c("steel", 5))
        cv.ellipse_fill(cx, 19.5, 2.2, 2.2, c("darkwood", 2))  # wound brown magnetic tape
        cv.px(int(cx), 19, c("white", 6))
        cv.px(int(cx), 20, c("red", 4))
        # Spoke glints
        cv.px(int(cx) - 2, 18, c("steel", 6))
        cv.px(int(cx) + 2, 21, c("steel", 6))
    # Tape path threading down over pinch rollers & read head (y=24..30)
    line(cv, 7, 22, 11, 28, c("cedar", 4))
    line(cv, 19, 22, 16, 28, c("cedar", 4))
    cv.rect(12, 26, 16, 30, c("steel", 4))
    cv.px(7, 29, c("foliage", 5))
    cv.px(9, 29, c("red", 4))
    cv.px(19, 29, c("yellow", 5))

    # --- Center Bay (x=25..42, y=14..29): Glowing Green Phosphor CRT Monitor ---
    cv.outline_box(25, 14, 42, 29, c("steel", 2), c("kuro", 0), hi=c("steel", 4))
    cv.rect(27, 16, 40, 27, c("foliage", 0))
    cv.rect(28, 17, 39, 26, c("foliage", 1))
    # Bright green phosphor Vault OS header, text lines & sine wave
    cv.hline(29, 38, 18, c("foliage", 5))
    cv.hline(29, 35, 20, c("foliage", 6))
    cv.hline(29, 37, 22, c("foliage", 4))
    for wx, wy in [(29, 25), (30, 24), (31, 23), (32, 24), (33, 25), (34, 24), (35, 23), (36, 24), (37, 25)]:
        cv.px(wx, wy, c("foliage", 6))
    cv.px(28, 17, c("white", 6))  # screen glass glint

    # --- Right Bay (x=45..59, y=14..32): Analog VU Meters, Toggle Matrix & Blinkenlights ---
    for dx in (46, 53):
        cv.outline_box(dx, 14, dx + 6, 19, c("cream", 5), c("kuro", 0))
        line(cv, dx + 3, 17, dx + 4, 15, c("red", 4))
    # Blinking register LED matrix (y=20..26)
    cv.rect(46, 20, 59, 27, c("kuro", 0))
    led_cols = [c("foliage", 5), c("yellow", 5), c("red", 4), c("teal", 5)]
    for ly in (21, 23, 25):
        for lx in range(47, 58, 2):
            if (lx + ly) % 3 != 0:
                cv.px(lx, ly, led_cols[(lx + ly) % 4])
    # Patch cords / toggle switches (y=28..32)
    for tx in range(46, 59, 3):
        cv.px(tx, 29, c("steel", 6))
        cv.px(tx, 30, c("kuro", 0))

    # --- 3. Protruding 3/4 Operator Keyboard Desk Ledge (x=19..47, y=29..37) ---
    cv.outline_box(19, 29, 47, 35, c("steel", 4), c("kuro", 0), hi=c("steel", 6), sh=c("steel", 2))
    # Mechanical keyboard keycap rows & red emergency switch
    cv.rect(22, 30, 38, 33, c("kuro", 1))
    for ky in (30, 32):
        for kx in range(23, 37, 2):
            cv.px(kx, ky, c("coolwhite", 4))
    cv.rect(40, 30, 43, 33, c("red", 4))
    cv.px(44, 31, c("foliage", 5))
    # Front thickness of protruding console
    cv.hline(19, 47, 35, c("steel", 2))
    cv.hline(19, 47, 36, c("kuro", 0))

    # --- 4. Lower Cabinet Intake Louvers & Yellow Hazard Base (y=34..45) ---
    for lx0, lx1 in [(6, 18), (48, 58)]:
        for ly in range(35, 42, 2):
            cv.hline(lx0, lx1, ly, c("kuro", 0))
            cv.hline(lx0, lx1, ly + 1, c("steel", 3))
    # Recessed knee/service panel under console (x=22..44, y=37..43)
    cv.rect(22, 37, 44, 43, c("kuro", 1))
    hazard_band(cv, 24, 40, 42, 42, period=6)
    cv.hline(3, 61, 43, c("steel", 2))
    cv.hline(3, 61, 44, c("kuro", 0))
    return cv


# ---------------------------------------------------------------------------
# 9. wl-f18-in-mess-galley-table (4x3 = 64x48, low_furniture)
# ---------------------------------------------------------------------------
def build_mess_galley_table() -> Canvas:
    cv = Canvas(4, 3)

    # --- 1. Back Row of 3 Attached Round Blue Stools (peeking behind tabletop, y=4..13) ---
    stool_xs = [13, 31, 49]
    for sx in stool_xs:
        cv.ellipse_fill(sx + 0.5, 8.5, 5.2, 3.4, c("steel", 1))
        cv.ellipse_fill(sx + 0.5, 8.0, 4.5, 2.8, c("blue", 3))
        cv.ellipse_fill(sx - 0.5, 7.2, 2.6, 1.4, c("blue", 5))
        cv.rect(sx - 1, 11, sx + 2, 14, c("steel", 2))

    # --- 2. Under-Table Bolted Steel Pedestal Legs & Swing-Arm Struts (y=28..41) ---
    cv.drop_shadow(8, 37, 57, 40, c("asphalt", 0))
    # Central longitudinal stretcher beam
    cv.rect(12, 34, 52, 37, c("steel", 1))
    cv.hline(12, 52, 34, c("steel", 3))
    for px in (15, 48):
        cv.rect(px - 2, 29, px + 3, 39, c("steel", 2))
        cv.vline(px - 1, 29, 39, c("steel", 4))
        # Bolted floor flange
        cv.outline_box(px - 4, 37, px + 5, 40, c("steel", 3), c("kuro", 0), hi=c("steel", 5))

    # Swing-arm brackets extending forward to front stools
    for sx in stool_xs:
        cv.rect(sx - 1, 30, sx + 2, 37, c("steel", 2))
        cv.vline(sx, 30, 37, c("steel", 4))

    # --- 3. Wide 3/4 Bolted Stainless Galley Tabletop (x=5..59, y=11..30) ---
    # Notched chamfered corners for industrial cafeteria silhouette
    for y in range(11, 30):
        ch = 2 if y in (11, 29) else (1 if y in (12, 28) else 0)
        lx, rx = 5 + ch, 58 - ch
        for x in range(lx, rx + 1):
            if x == lx or x == rx or y in (11, 29):
                col = c("steel", 1) if (y == 11 or x == lx) else c("kuro", 0)
            elif y == 12 or x == lx + 1:
                col = c("steel", 6)
            elif y == 27:
                col = c("steel", 5)
            elif y == 28:
                col = c("steel", 2)  # front stainless apron rim
            else:
                # Brushed stainless sheen
                col = c("steel", 5 if (x + y * 2) % 11 == 0 else (4 if y < 22 else 3))
            cv.px(x, y, col)

    # Corner perimeter rivets on tabletop
    draw_rivets(cv, [8, 22, 41, 55], [13, 25])

    # --- 3 Stamped-Tin Ration Trays & Condiment Caddy on Tabletop ---
    # Tray 1 (front-left, x=9..21, y=19..26)
    for tx, ty in [(9, 19), (43, 19), (25, 13)]:
        cv.outline_box(tx, ty, tx + 11, ty + 6, c("steel", 2), c("steel", 1), hi=c("steel", 6))
        # Food compartments: brown meatloaf, green pea mash, yellow ration biscuit
        cv.rect(tx + 1, ty + 1, tx + 5, ty + 4, c("aka", 4))
        cv.rect(tx + 6, ty + 1, tx + 10, ty + 3, c("moss", 4))
        cv.rect(tx + 6, ty + 4, tx + 10, ty + 5, c("yellow", 4))
        # Tin mug beside tray
        cv.rect(tx + 12, ty + 1, tx + 15, ty + 5, c("steel", 5))
        cv.px(tx + 13, ty + 1, c("darkwood", 2))

    # Central red/yellow condiment caddy (x=28..35, y=20..25)
    cv.rect(28, 22, 35, 25, c("steel", 2))
    cv.rect(29, 19, 31, 23, c("red", 4))
    cv.px(29, 18, c("white", 6))
    cv.rect(32, 19, 34, 23, c("yellow", 4))
    cv.px(32, 18, c("white", 6))

    # --- 4. Front Row of 3 Attached Round Blue Stools (y=33..46) ---
    for sx in stool_xs:
        cv.ellipse_fill(sx + 1.0, 44.5, 5.5, 2.2, c("asphalt", 0))  # stool floor shadow
        # Central bolted post
        cv.rect(sx - 1, 39, sx + 2, 44, c("steel", 2))
        cv.vline(sx, 39, 44, c("steel", 5))
        cv.hline(sx - 3, sx + 4, 44, c("steel", 3))
        # 3/4 Round Chrome Rim & Padded Blue Vinyl Seat (y=33..40)
        cv.ellipse_fill(sx + 0.5, 37.2, 5.6, 3.6, c("kuro", 0))
        cv.ellipse_fill(sx + 0.5, 36.8, 5.0, 3.0, c("steel", 5))  # chrome band
        cv.ellipse_fill(sx + 0.5, 36.0, 4.6, 2.7, c("blue", 3))
        cv.ellipse_fill(sx - 0.6, 35.3, 2.8, 1.5, c("blue", 5))
        cv.px(sx - 1, 35, c("white", 6))
    return cv


# ---------------------------------------------------------------------------
# 10. wl-f18-in-rust-bunk-bed (3x3 = 48x48, tall_furniture)
# ---------------------------------------------------------------------------
def build_rust_bunk_bed() -> Canvas:
    cv = Canvas(3, 3)

    # Ground shadow
    cv.drop_shadow(5, 45, 45, 47, c("asphalt", 0))

    # --- 1. Back Corner Posts & Headboard/Footboard Rails (drawn first for depth) ---
    for px in (7, 41):
        cv.rect(px, 2, px + 3, 44, c("tarmac", 2))
        cv.vline(px, 2, 44, c("tarmac", 4))
        cv.vline(px + 2, 2, 44, c("kuro", 0))
    # Arched headboard crossbars on left (x=4..9) & right (x=40..44)
    cv.line_h = cv.hline
    for ry in (4, 8, 23, 27):
        cv.hline(5, 9, ry, c("aka", 3))
        cv.hline(40, 43, ry, c("tarmac", 3))

    # --- 2. Under-Bunk Storage: Olive Footlocker & Combat Boots (y=39..45) ---
    cv.rect(8, 39, 40, 45, c("asphalt", 1))
    # Footlocker at x=10..24, y=39..45
    cv.outline_box(10, 39, 24, 45, c("midori", 2), c("kuro", 0), hi=c("midori", 4))
    cv.rect(16, 41, 18, 43, c("yellow", 4))
    # Pair of leather wasteland boots at x=26..31, y=41..45
    cv.rect(26, 41, 28, 45, c("wood", 2))
    cv.rect(25, 43, 28, 45, c("wood", 3))
    cv.rect(29, 41, 31, 45, c("wood", 1))
    cv.rect(28, 43, 31, 45, c("wood", 2))

    # --- 3. Lower Bunk Tier (x=6..42, y=26..39) ---
    # 3/4 Mattress & Drab Moss/Tarmac Patched Blanket (y=26..36)
    cv.outline_box(6, 26, 42, 36, c("moss", 2), c("tarmac", 0), hi=c("moss", 4), sh=c("moss", 1))
    # Cream sheet fold & pillow on left (x=7..16, y=27..34)
    cv.rect(7, 27, 17, 35, c("cream", 3))
    cv.outline_box(8, 27, 15, 33, c("kinari", 4), c("cream", 1), hi=c("kinari", 5))
    # Sewn grey fabric patch & crease lines on lower blanket
    cv.outline_box(23, 29, 30, 34, c("tarmac", 4), c("tarmac", 1), hi=c("tarmac", 5))
    cv.vline(20, 27, 35, c("moss", 1))
    cv.vline(34, 27, 35, c("moss", 3))
    # Rusted angle-iron lower bed rail (y=36..39)
    cv.hline(5, 43, 36, c("tarmac", 5))
    cv.hline(5, 43, 37, c("aka", 3))
    cv.hline(5, 43, 38, c("kuro", 0))
    for sx in range(8, 40, 4):
        cv.px(sx, 37, c("tarmac", 2))

    # --- 4. Upper Bunk Tier (x=6..42, y=6..20) ---
    cv.outline_box(6, 6, 42, 17, c("moss", 3), c("tarmac", 0), hi=c("moss", 5), sh=c("moss", 1))
    # Turned-back canvas sheet & stitched pillow on left (x=7..17, y=7..15)
    cv.rect(7, 7, 18, 16, c("cream", 4))
    cv.vline(17, 7, 16, c("cream", 6))
    cv.outline_box(8, 7, 15, 14, c("cream", 5), c("cream", 2), hi=c("cream", 6))
    cv.rect(10, 9, 13, 12, c("earth", 2))  # patched pillow square
    # Blanket folds & drab patch on upper bunk
    cv.vline(24, 7, 16, c("moss", 2))
    cv.vline(25, 7, 16, c("moss", 4))
    cv.outline_box(28, 9, 35, 14, c("tarmac", 3), c("tarmac", 1), hi=c("tarmac", 5))
    # Upper safety guard rail & rusted bedframe apron (y=15..20)
    cv.hline(19, 31, 14, c("tarmac", 5))
    cv.hline(5, 43, 17, c("tarmac", 5))
    cv.hline(5, 43, 18, c("tarmac", 2))
    cv.hline(5, 43, 19, c("kuro", 0))
    for rx in (11, 19, 27, 36):
        cv.rect(rx, 17, rx + 3, 19, c("aka", 3))

    # --- 5. Front Tubular Steel Posts & Welded Access Ladder (x=4..7, x=39..42, ladder x=32..38) ---
    for px in (4, 39):
        cv.rect(px, 4, px + 3, 46, c("tarmac", 3))
        cv.vline(px, 4, 46, c("tarmac", 5))
        cv.vline(px + 2, 4, 46, c("kuro", 0))
        # Rust patches on posts
        cv.rect(px, 19, px + 2, 23, c("aka", 3))
        cv.rect(px, 39, px + 2, 43, c("aka", 2))
        cv.hline(px, px + 3, 4, c("steel", 5))  # post cap

    # Welded steel ladder on front-right (x=32..38, y=13..45)
    for lx in (32, 37):
        cv.vline(lx, 13, 45, c("steel", 5))
        cv.vline(lx + 1, 13, 45, c("kuro", 0))
    for ly in range(17, 43, 5):
        cv.hline(33, 37, ly, c("steel", 5))
        cv.hline(33, 37, ly + 1, c("steel", 1))
    return cv


# ---------------------------------------------------------------------------
# 11. wl-f18-in-hydro-grow-shelf (3x3 = 48x48, tall_furniture)
# ---------------------------------------------------------------------------
def build_hydro_grow_shelf() -> Canvas:
    cv = Canvas(3, 3)

    # Ground shadow
    cv.drop_shadow(5, 45, 45, 47, c("asphalt", 0))

    # Back uprights
    for bx in (7, 39):
        cv.vline(bx, 3, 43, c("steel", 2))
        cv.vline(bx + 1, 3, 43, c("kuro", 0))

    # --- Top 3/4 Rack Frame & Ballast Power Box (x=4..44, y=2..9) ---
    cv.outline_box(4, 3, 44, 9, c("steel", 3), c("steel", 0), hi=c("steel", 5), sh=c("steel", 1))
    # Ballast transformer on top-left (non-boxy silhouette)
    cv.outline_box(8, 1, 19, 7, c("navy", 2), c("kuro", 0), hi=c("navy", 4))
    cv.px(10, 3, c("yellow", 5))
    cv.px(16, 3, c("teal", 5))

    # --- Helper to draw an illuminated grow tier (LED light bar + lush leafy tray) ---
    def draw_grow_tier(y_led: int, y_tray: int, seed: int) -> None:
        # Under-shelf LED grow-light bar alternating magenta (`pink`) and cyan (`teal`)
        cv.hline(6, 42, y_led, c("steel", 2))
        for x in range(7, 41):
            is_pink = ((x // 4 + seed) % 2 == 0)
            cv.px(x, y_led + 1, c("pink", 5) if is_pink else c("teal", 5))
            if x % 2 == 0:
                cv.px(x, y_led + 2, c("pink", 3) if is_pink else c("teal", 3))

        # Lush clustered leafy crops rising out of tray (y_tray - 5 .. y_tray + 2)
        for i, cx in enumerate(range(10, 39, 6)):
            rx, ry = 3.2, 2.8
            cy = y_tray - 2 + (i % 2)
            cv.ellipse_fill(cx, cy + 1, rx, ry, c("foliage", 1))
            cv.ellipse_fill(cx - 0.6, cy, rx * 0.8, ry * 0.8, c("foliage", 4))
            cv.rect(cx - 2, cy - 2, cx, cy, c("foliage", 6 if i % 2 == 0 else 5))
            # Subtle UV pink/cyan rim reflection on top leaf tip!
            cv.px(cx + 1, cy - 2, c("pink", 4) if (i + seed) % 2 == 0 else c("teal", 5))

        # 3/4 Galvanized Hydroponic Water Tray
        cv.outline_box(5, y_tray, 43, y_tray + 5, c("steel", 3), c("kuro", 0), hi=c("steel", 5), sh=c("steel", 1))
        # Nutrient water level slot window
        cv.hline(8, 15, y_tray + 2, c("teal", 4))

    # Upper Grow Tier (y=9..21) & Middle Grow Tier (y=22..34)
    draw_grow_tier(9, 16, seed=0)
    draw_grow_tier(22, 29, seed=1)

    # --- Bottom Utility Shelf: Nutrient Jugs & Pump (y=35..45) ---
    cv.outline_box(5, 41, 43, 44, c("steel", 2), c("kuro", 0), hi=c("steel", 4))
    # Two white/cyan nutrient jugs (x=9..15, x=17..23)
    for jx, lcol in [(9, c("teal", 4)), (17, c("pink", 4))]:
        cv.outline_box(jx, 35, jx + 6, 42, c("coolwhite", 4), c("steel", 1), hi=c("white", 6))
        cv.rect(jx + 1, 38, jx + 5, 41, lcol)
        cv.rect(jx + 2, 34, jx + 4, 35, c("blue", 4))
    # Orange circulation pump & PVC pipe manifold (x=27..38)
    cv.outline_box(27, 36, 36, 42, c("orange", 3), c("kuro", 0), hi=c("orange", 5))
    cv.px(30, 38, c("foliage", 5))

    # --- Front Slotted Angle-Iron Uprights & Right Irrigation Pipe (y=3..46) ---
    for fx in (4, 41):
        cv.rect(fx, 3, fx + 3, 46, c("steel", 3))
        cv.vline(fx, 3, 46, c("steel", 5))
        cv.vline(fx + 2, 3, 46, c("kuro", 0))
        for sy in range(5, 45, 3):
            cv.px(fx + 1, sy, c("kuro", 1))
    # Vertical teal water feed tube clamped to right side (x=44..45, y=11..40)
    cv.vline(44, 11, 40, c("teal", 4))
    cv.vline(45, 11, 40, c("teal", 1))
    for cy in (17, 30, 39):
        cv.hline(41, 45, cy, c("teal", 5))
    return cv


# ---------------------------------------------------------------------------
# 12. wl-f18-in-fusion-core-generator (4x3 = 64x48, tall_furniture)
# ---------------------------------------------------------------------------
def build_fusion_core_generator() -> Canvas:
    cv = Canvas(4, 3)

    # Ground shadow
    cv.drop_shadow(4, 45, 62, 47, c("asphalt", 0))

    # --- 1. Heavy Bolted I-Beam Skid Base with Hazard Stripes (x=3..61, y=38..46) ---
    cv.outline_box(3, 38, 61, 45, c("steel", 2), c("kuro", 0), hi=c("steel", 5), sh=c("steel", 1))
    hazard_band(cv, 6, 40, 42, 43, period=6)
    # Rubber vibration mounts at bottom
    for mx in (6, 22, 38, 54):
        cv.rect(mx, 44, mx + 5, 46, c("kuro", 1))
        cv.px(mx + 1, 44, c("steel", 4))

    # --- 2. Top Exhaust Stacks & Cooling Fin Pipes (breaks upper silhouette, y=1..9) ---
    for ex in (10, 16):
        cv.rect(ex, 2, ex + 4, 8, c("kuro", 2))
        cv.vline(ex, 2, 8, c("steel", 4))
        cv.hline(ex - 1, ex + 5, 2, c("kuro", 0))
    # Overhead copper busbar pipe connecting turbine to dynamo (x=32..50, y=4..8)
    cv.hline(32, 50, 5, c("orange", 5))
    cv.hline(32, 50, 6, c("orange", 3))
    cv.hline(32, 50, 7, c("wood", 1))

    # --- 3. Sculpted Yellow-Painted Left Turbine Cowling (x=4..22, y=6..39) ---
    for y in range(6, 39):
        chamfer = 3 if y == 6 else (2 if y == 7 else (1 if y == 8 else 0))
        lx, rx = 4 + chamfer, 22
        for x in range(lx, rx):
            if x == lx or y == 6:
                col = c("yellow", 1)
            elif y <= 13:
                # Curved 3/4 top hood specular band
                col = c("yellow", 5 if (y in (8, 9) and x < 19) else 4)
            elif 20 <= y <= 31 and 7 <= x <= 18:
                # Recessed black cooling louver slats
                col = c("kuro", 0) if y % 2 == 0 else c("steel", 3)
            else:
                col = c("yellow", 4 if x < 14 else 3)
            cv.px(x, y, col)
    # Paint chips / weathered steel edges on yellow cowling
    cv.rect(5, 14, 8, 16, c("steel", 3))
    cv.rect(17, 34, 21, 37, c("aka", 2))

    # --- 4. Central Open Cradle with Blazing Cyan Fusion Core (x=21..39, y=8..39) ---
    cv.outline_box(21, 8, 39, 39, c("kuro", 1), c("kuro", 0), hi=c("steel", 4))
    # Upper & lower magnetic copper/steel containment clamps
    for cy in (10, 32):
        cv.rect(23, cy, 37, cy + 4, c("steel", 3))
        cv.hline(23, 37, cy, c("steel", 5))
        cv.rect(25, cy + 1, 35, cy + 3, c("orange", 4))

    # Blazing Vertical Cylindrical Fusion Core (`teal` + `glass` + `white`) at x=26..34, y=14..32
    for y in range(14, 32):
        for x in range(25, 35):
            if x in (25, 34):
                # Rim glow on dark chamber walls
                cv.px(x, y, c("teal", 2))
            elif y in (18, 23, 28):
                # Steel containment rib rings around core
                cv.px(x, y, c("steel", 5 if x < 30 else 2))
            elif 28 <= x <= 30:
                cv.px(x, y, c("white", 6) if x == 29 else c("glass", 6))
            elif x in (27, 31):
                cv.px(x, y, c("teal", 5))
            else:
                cv.px(x, y, c("teal", 3))

    # --- 5. Right Gunmetal Dynamo Drum & Control Panel (x=38..60, y=8..39) ---
    for y in range(8, 39):
        ch = 2 if y == 8 else (1 if y == 9 else 0)
        for x in range(38, 60 - ch):
            if x == 59 - ch or y == 8:
                col = c("kuro", 0)
            elif y <= 14:
                col = c("steel", 5 if x < 50 else 4)
            else:
                col = c("steel", 3 if x < 52 else 2)
            cv.px(x, y, col)

    # Control gauges, radiation trefoil plaque & red breaker switch (x=41..57, y=15..36)
    cv.outline_box(41, 15, 48, 21, c("cream", 5), c("kuro", 0))
    line(cv, 44, 19, 46, 16, c("red", 4))
    # Yellow radiation warning square
    cv.outline_box(50, 15, 57, 21, c("yellow", 4), c("kuro", 0))
    cv.px(53, 17, c("kuro", 0))
    cv.px(52, 19, c("kuro", 0))
    cv.px(54, 19, c("kuro", 0))
    # Red knife-switch & heavy black output cables
    cv.outline_box(42, 23, 49, 31, c("kuro", 1), c("kuro", 0))
    cv.rect(44, 24, 47, 27, c("red", 4))
    cv.px(52, 24, c("foliage", 5))
    cv.px(55, 24, c("teal", 5))
    # Thick ribbed power cables curving out of right housing down to floor
    for cx in (52, 55):
        cv.vline(cx, 28, 44, c("kuro", 2))
        cv.vline(cx + 1, 28, 44, c("kuro", 0))
    return cv


# ---------------------------------------------------------------------------
# 13. wl-f18-in-ham-radio-desk (3x2 = 48x32, low_furniture)
# ---------------------------------------------------------------------------
def build_ham_radio_desk() -> Canvas:
    cv = Canvas(3, 2)

    # Ground shadow
    cv.drop_shadow(4, 29, 46, 31, c("asphalt", 0))

    # --- 1. Under-Desk Legs, Battery Bank & Right Drawer Pedestal (y=18..30) ---
    for lx in (3, 28, 42):
        cv.rect(lx, 18, lx + 3, 30, c("steel", 2))
        cv.vline(lx, 18, 30, c("steel", 4))
        cv.vline(lx + 2, 18, 30, c("kuro", 0))

    # Dark kneehole with heavy lead-acid radio battery & cables (x=6..28, y=19..28)
    cv.rect(6, 19, 28, 26, c("asphalt", 1))
    cv.outline_box(8, 22, 19, 29, c("navy", 2), c("kuro", 0), hi=c("navy", 4))
    cv.px(10, 21, c("red", 4))
    cv.px(16, 21, c("yellow", 5))
    line(cv, 10, 21, 12, 19, c("red", 3))
    line(cv, 16, 21, 15, 19, c("kuro", 2))

    # Right 2-drawer steel pedestal (x=30..43, y=19..29)
    cv.outline_box(30, 19, 43, 29, c("midori", 2), c("kuro", 0), hi=c("midori", 4), sh=c("midori", 1))
    cv.hline(31, 42, 24, c("kuro", 0))
    cv.rect(35, 21, 38, 22, c("steel", 5))
    cv.rect(35, 26, 38, 27, c("steel", 5))

    # --- 2. 3/4 Steel Operator Desktop (x=2..45, y=9..19) ---
    cv.outline_box(2, 9, 46, 17, c("tarmac", 3), c("steel", 0), hi=c("steel", 5))
    cv.hline(2, 46, 17, c("steel", 5))
    cv.hline(2, 46, 18, c("steel", 2))
    cv.hline(2, 46, 19, c("kuro", 0))

    # --- 3. Vintage Vacuum-Tube Ham Radio Transceiver & Whip Antenna (x=4..24, y=0..15) ---
    # Whip antenna rising on far left (non-boxy height accent)
    cv.vline(6, 0, 6, c("steel", 5))
    cv.px(6, 0, c("red", 4))
    cv.rect(5, 4, 8, 6, c("orange", 4))
    # 3/4 Radio cabinet top (y=4..8) & front panel (y=8..15)
    cv.outline_box(4, 4, 24, 9, c("midori", 3), c("kuro", 0), hi=c("midori", 5))
    for vx in range(8, 21, 2):
        cv.px(vx, 6, c("orange", 4) if vx in (10, 12) else c("kuro", 1))  # warm vacuum tube glow through vents!
    cv.outline_box(4, 8, 24, 15, c("steel", 2), c("kuro", 0), hi=c("steel", 4))
    # Two warm backlit amber frequency dials
    cv.rect(6, 10, 12, 13, c("orange", 5))
    cv.px(8, 11, c("red", 4))
    cv.px(10, 10, c("yellow", 5))
    cv.rect(13, 10, 17, 12, c("yellow", 5))
    cv.px(15, 11, c("red", 3))
    # Big black VFO tuning knob & red TX LED
    cv.ellipse_fill(20.0, 11.5, 2.0, 2.0, c("kuro", 0))
    cv.px(19, 11, c("steel", 4))
    cv.px(6, 13, c("foliage", 5))
    cv.px(8, 13, c("red", 4))

    # --- 4. Gooseneck Microphone, Headphones & Pinned Wasteland Map (x=24..44) ---
    # Chrome gooseneck mic (x=25..29, y=9..16)
    cv.rect(25, 14, 29, 16, c("kuro", 1))
    line(cv, 27, 14, 26, 10, c("steel", 6))
    cv.rect(26, 9, 29, 11, c("kuro", 0))
    cv.px(27, 9, c("steel", 5))
    # Operator headphones resting at x=20..25, y=14..16
    cv.hline(20, 24, 14, c("steel", 5))
    cv.rect(19, 15, 21, 17, c("kuro", 1))
    cv.rect(23, 15, 25, 17, c("kuro", 1))

    # Pinned parchment wasteland map on right side of desk (x=31..43, y=10..16)
    cv.outline_box(31, 10, 43, 16, c("cream", 5), c("straw", 2), hi=c("cream", 6))
    line(cv, 33, 14, 40, 11, c("teal", 3))  # river route
    cv.px(35, 12, c("red", 4))  # target pin
    cv.px(39, 14, c("red", 4))
    # Tin coffee mug at front-right corner (x=41..44, y=13..17)
    cv.rect(41, 13, 44, 16, c("red", 3))
    cv.hline(41, 44, 13, c("white", 6))
    return cv


# ---------------------------------------------------------------------------
# 14. wl-f18-in-field-surgery-table (3x3 = 48x48, low_furniture)
# ---------------------------------------------------------------------------
def build_field_surgery_table() -> Canvas:
    cv = Canvas(3, 3)

    # Ground shadows under H-base, Mayo stand & IV pole
    cv.drop_shadow(13, 43, 32, 46, c("asphalt", 0))
    cv.drop_shadow(5, 42, 13, 44, c("asphalt", 0))
    cv.drop_shadow(37, 38, 45, 40, c("asphalt", 0))

    # --- 1. Right-Rear Chrome IV Stand with Saline & Blood Bags (x=37..45, y=4..39) ---
    cv.vline(40, 5, 38, c("steel", 5))
    cv.vline(41, 5, 38, c("steel", 2))
    cv.hline(37, 45, 5, c("steel", 5))
    cv.hline(37, 45, 38, c("steel", 3))
    cv.px(37, 39, c("kuro", 0))
    cv.px(44, 39, c("kuro", 0))
    # Cyan saline bag (left hook) & crimson blood transfusion bag (right hook)
    cv.outline_box(36, 7, 40, 14, c("teal", 4), c("glass", 2), hi=c("white", 6))
    cv.outline_box(42, 7, 46, 14, c("red", 3), c("red", 1), hi=c("red", 5))
    line(cv, 38, 14, 35, 22, c("glass", 5))

    # --- 2. Hydraulic Pedestal & Cast-Steel H-Base under Table (x=13..31, y=32..45) ---
    # Splayed H-base rails
    cv.outline_box(13, 40, 31, 44, c("steel", 3), c("kuro", 0), hi=c("steel", 5))
    # Accordion rubber hydraulic column & foot pump pedal
    for hy in range(32, 41):
        w_off = 0 if hy % 2 == 0 else 1
        cv.hline(19 + w_off, 25 - w_off, hy, c("kuro", 2 if hy % 2 == 0 else 0))
    cv.rect(26, 38, 30, 40, c("yellow", 4))

    # --- 3. Angled Stainless Steel Operating Table & Inclined Headrest (x=5..39, y=16..33) ---
    # Inclined headrest section on left (x=5..14, y=16..28)
    for y in range(16, 28):
        lx = 5 + max(0, (20 - y) // 2)
        cv.hline(lx, 15, y, c("coolwhite", 4 if y < 23 else 2))
        cv.px(lx, y, c("steel", 1))
        if y == 16:
            cv.hline(lx, 15, y, c("white", 6))
    cv.hline(5, 15, 27, c("steel", 5))
    cv.hline(5, 15, 28, c("steel", 1))

    # Main flat 3/4 operating mattress & stainless blood-channel frame (x=14..39, y=20..32)
    cv.outline_box(14, 20, 39, 30, c("coolwhite", 4), c("steel", 1), hi=c("white", 6), sh=c("coolwhite", 2))
    # Cushion segment seam, restraint straps & weathered dried crimson stain
    cv.vline(26, 21, 29, c("coolwhite", 1))
    cv.vline(19, 20, 31, c("wood", 2))  # leather chest strap
    cv.vline(32, 20, 31, c("wood", 2))  # leg strap
    cv.px(19, 25, c("steel", 6))
    cv.px(32, 25, c("steel", 6))
    # Subtle field-clinic blood stain & clean surgical drape patch
    cv.rect(21, 23, 25, 26, c("aka", 3))
    cv.px(22, 24, c("red", 3))
    cv.rect(27, 22, 31, 27, c("teal", 4))  # sterile green/teal surgical cloth

    # Stainless side rail & frame thickness (y=30..33)
    cv.hline(13, 39, 30, c("steel", 6))
    cv.hline(13, 39, 31, c("steel", 3))
    cv.hline(13, 39, 32, c("kuro", 0))
    # Accessory chrome grab rail below rim
    cv.hline(15, 36, 33, c("steel", 5))

    # --- 4. Front-Left Mayo Surgical Instrument Tray (x=4..13, y=30..43) ---
    cv.vline(8, 34, 42, c("steel", 4))
    cv.hline(5, 12, 42, c("steel", 3))
    cv.outline_box(3, 30, 13, 35, c("steel", 4), c("steel", 1), hi=c("steel", 6))
    # Glinting scalpels & hemostat + bloody gauze
    cv.hline(5, 9, 32, c("white", 6))
    cv.hline(5, 8, 33, c("steel", 6))
    cv.rect(10, 31, 12, 33, c("red", 4))

    # --- 5. Overhead Articulated Surgical Lamp Mast & Glowing Saucer Dome (y=1..20) ---
    # Rear mast post rising behind headrest (x=13..15, y=4..20)
    cv.vline(13, 4, 20, c("steel", 5))
    cv.vline(14, 4, 20, c("steel", 2))
    # Articulated boom arm reaching over table center (x=13..28, y=1..7)
    line(cv, 13, 5, 21, 1, c("steel", 6))
    line(cv, 13, 6, 21, 2, c("steel", 3))
    cv.rect(20, 1, 23, 3, c("orange", 4))  # brass pivot joint
    line(cv, 22, 2, 28, 6, c("steel", 5))
    line(cv, 22, 3, 28, 7, c("steel", 2))
    # Circular 3/4 Surgical Lamp Dome (x=22..35, y=6..13)
    cv.ellipse_fill(28.5, 9.0, 6.2, 3.0, c("steel", 1))
    cv.ellipse_fill(28.5, 8.5, 5.5, 2.4, c("coolwhite", 4))
    cv.ellipse_fill(27.5, 7.7, 3.2, 1.2, c("white", 6))
    # Bright multi-reflector surgical bulbs shining on underside
    cv.hline(24, 33, 11, c("yellow", 5))
    for bx in (25, 28, 31):
        cv.px(bx, 11, c("white", 6))
    cv.hline(25, 32, 12, c("yellow", 4))
    return cv


# ---------------------------------------------------------------------------
# 15. wl-f18-in-water-purifier-vat (3x3 = 48x48, tall_furniture)
# ---------------------------------------------------------------------------
def build_water_purifier_vat() -> Canvas:
    cv = Canvas(3, 3)

    # Ground shadow
    cv.drop_shadow(5, 45, 45, 47, c("asphalt", 0))

    # --- 1. Overhead & Mid-Level Copper Crossover Pipes + Red Gate Valve (y=2..28) ---
    # Overhead U-pipe connecting Column A (x=13) to Column B (x=33)
    cv.rect(12, 3, 35, 6, c("orange", 3))
    cv.hline(12, 35, 3, c("orange", 5))
    cv.hline(12, 35, 5, c("wood", 2))
    cv.rect(12, 5, 15, 9, c("orange", 4))
    cv.rect(32, 5, 35, 10, c("orange", 4))
    # Red spoked valve wheel at top center (x=21..26, y=1..6)
    cv.outline_box(21, 1, 26, 6, c("red", 4), c("red", 1), hi=c("red", 5))
    cv.px(23, 3, c("yellow", 5))

    # Mid-height copper transfer pipe & pump between columns (x=20..27, y=24..28)
    cv.rect(20, 24, 27, 27, c("orange", 4))
    cv.hline(20, 27, 24, c("orange", 5))
    cv.hline(20, 27, 26, c("wood", 2))

    # --- 2. Left Column: Charcoal & Sand Settling Filter Vat (x=5..21, y=7..40) ---
    # 3/4 Domed Copper Cap (y=7..13)
    cv.ellipse_fill(13.0, 10.0, 7.8, 3.2, c("wood", 1))
    cv.ellipse_fill(13.0, 9.6, 7.0, 2.6, c("orange", 3))
    cv.ellipse_fill(11.5, 8.8, 4.0, 1.4, c("orange", 5))
    # Cylindrical Glass & Filter Media Body (y=12..39)
    for y in range(12, 40):
        for x in range(5, 22):
            if x in (5, 21):
                col = c("steel", 1) if x == 5 else c("kuro", 0)
            elif y in (12, 23, 38):
                # Copper/steel reinforcing bands
                col = c("orange", 5 if x < 12 else (3 if x < 18 else 1))
            elif x in (7, 8) and 14 <= y <= 36:
                col = c("white", 6) if (x == 7 and y < 28) else c("glass", 6)
            elif y >= 30:
                # Layered charcoal/gravel filter bed inside bottom of column
                col = c("tarmac", 3 if (x + y) % 2 == 0 else 1) if y >= 34 else c("straw", 3 if x < 15 else 2)
            else:
                col = c("teal", 3 if x < 14 else 2) if (x + y) % 5 != 0 else c("glass", 4)
            cv.px(x, y, col)

    # --- 3. Right Column: Crystal-Clear Purified Water Tank (x=25..42, y=9..40) ---
    cv.ellipse_fill(33.5, 11.8, 8.0, 3.0, c("wood", 1))
    cv.ellipse_fill(33.5, 11.3, 7.2, 2.4, c("orange", 4))
    cv.ellipse_fill(31.8, 10.6, 3.8, 1.2, c("yellow", 5))
    for y in range(14, 40):
        for x in range(25, 43):
            if x in (25, 42):
                col = c("steel", 1) if x == 25 else c("kuro", 0)
            elif y in (14, 27, 38):
                col = c("steel", 5 if x < 33 else (3 if x < 39 else 1))
            elif x in (27, 28) and 16 <= y <= 36:
                col = c("white", 6) if (x == 27 and y < 30) else c("glass", 6)
            elif y <= 17:
                # Air headspace at top of tank
                col = c("glass", 5 if x < 34 else 3)
            else:
                # Crisp purified cyan water + rising micro-bubbles
                if (x, y) in [(32, 21), (35, 25), (31, 31), (36, 34)]:
                    col = c("white", 6)
                elif x < 34:
                    col = c("glass", 5 if y == 18 else 4)
                elif x < 39:
                    col = c("teal", 4)
                else:
                    col = c("glass", 2)
            cv.px(x, y, col)

    # Brass pressure gauge & front dispensing spigot on right column
    cv.outline_box(32, 19, 37, 24, c("cream", 5), c("kuro", 0))
    cv.px(34, 21, c("red", 4))
    cv.rect(32, 33, 36, 36, c("orange", 4))
    cv.hline(31, 37, 32, c("red", 4))  # spigot tap handle
    cv.px(34, 37, c("glass", 6))  # pure water droplet

    # --- 4. Riveted Steel Containment Drip-Tray Skid Base (x=3..44, y=39..46) ---
    cv.outline_box(3, 39, 44, 45, c("steel", 3), c("kuro", 0), hi=c("steel", 5), sh=c("steel", 1))
    draw_rivets(cv, [6, 14, 23, 32, 40], [41])
    cv.px(22, 41, c("foliage", 5))
    return cv


# ---------------------------------------------------------------------------
# 16. wl-f18-in-ration-tin-rack (3x3 = 48x48, tall_furniture)
# ---------------------------------------------------------------------------
def build_ration_tin_rack() -> Canvas:
    cv = Canvas(3, 3)

    # Ground shadow
    cv.drop_shadow(5, 45, 45, 47, c("asphalt", 0))

    # Back uprights & cross-bracing X-wire
    for bx in (7, 39):
        cv.vline(bx, 3, 44, c("steel", 2))
    line(cv, 8, 6, 39, 42, c("steel", 1))
    line(cv, 39, 6, 8, 42, c("steel", 1))

    # --- Helper for a 3/4 steel shelf deck ---
    def shelf_deck(y0: int) -> None:
        cv.outline_box(4, y0, 44, y0 + 4, c("steel", 3), c("kuro", 0), hi=c("steel", 5), sh=c("steel", 1))

    # --- Shelf 1 (Top, y=2..11): MRE Cardboard Cartons & Tall Tins ---
    shelf_deck(8)
    # Two MRE ration cartons (x=7..18, x=19..29) + stacked cans (x=31..40)
    cv.outline_box(7, 2, 18, 9, c("cedar", 4), c("wood", 1), hi=c("cedar", 6), sh=c("cedar", 2))
    cv.hline(9, 16, 5, c("wood", 1))  # "MRE" stencil band
    cv.outline_box(19, 3, 29, 9, c("straw", 3), c("wood", 1), hi=c("straw", 5))
    cv.hline(21, 27, 6, c("red", 3))
    for cx, col in [(31, c("red", 4)), (36, c("blue", 4))]:
        cv.rect(cx, 3, cx + 4, 9, col)
        cv.hline(cx, cx + 4, 3, c("steel", 6))
        cv.vline(cx + 3, 4, 9, c("kuro", 1))

    # --- Shelf 2 (Upper-Mid, y=13..22): Packed Rows of Labeled Cylindrical Tin Cans ---
    shelf_deck(19)
    can_specs = [
        (7, "red", 4), (12, "red", 3), (17, "blue", 4),
        (22, "yellow", 4), (27, "foliage", 4), (32, "orange", 4), (37, "blue", 3),
    ]
    for cx, ramp_n, ri in can_specs:
        # Back-row can lid peeking behind front can!
        cv.hline(cx + 1, cx + 4, 12, c("steel", 5))
        # Front cylindrical tin can (4px wide, 6px tall)
        cv.rect(cx, 14, cx + 4, 20, c(ramp_n, ri))
        cv.hline(cx, cx + 4, 14, c("steel", 6))  # silver tin lid
        cv.hline(cx, cx + 3, 16, c("white", 6))  # paper label highlight
        cv.vline(cx + 3, 15, 20, c(ramp_n, max(1, ri - 2)))

    # --- Shelf 3 (Lower-Mid, y=24..33): Olive Ration Tins, Flour Sack & Pickled Jars ---
    shelf_deck(30)
    # Olive rectangular military Spam/ration tins (x=7..19)
    cv.outline_box(7, 25, 13, 31, c("midori", 4), c("midori", 1), hi=c("midori", 6))
    cv.px(9, 27, c("yellow", 5))
    cv.outline_box(14, 24, 20, 31, c("midori", 3), c("midori", 1), hi=c("midori", 5))
    cv.hline(15, 19, 27, c("yellow", 4))
    # Tied white canvas flour/grain sack (x=21..30)
    cv.ellipse_fill(25.5, 27.8, 4.2, 2.8, c("cream", 4))
    cv.ellipse_fill(24.8, 27.0, 2.8, 1.8, c("cream", 6))
    cv.rect(24, 24, 27, 26, c("cream", 5))
    cv.hline(24, 27, 25, c("red", 3))
    # Two amber glass preserved food jars (x=31..40)
    for jx, jcol in [(31, c("orange", 4)), (36, c("red", 3))]:
        cv.rect(jx, 25, jx + 4, 31, jcol)
        cv.hline(jx, jx + 4, 24, c("steel", 5))
        cv.vline(jx + 1, 26, 30, c("yellow", 5))

    # --- Shelf 4 (Bottom, y=35..45): Three 5-Gallon Blue Purified Water Jugs ---
    shelf_deck(42)
    for wx in (8, 18, 28):
        cv.outline_box(wx, 36, wx + 8, 43, c("blue", 4), c("blue", 1), hi=c("glass", 6), sh=c("blue", 2))
        cv.hline(wx + 1, wx + 7, 39, c("blue", 3))  # moulded jug rib
        cv.rect(wx + 2, 34, wx + 6, 36, c("glass", 5))
        cv.hline(wx + 2, wx + 6, 34, c("white", 6))  # white cap
    # Small red tool/opener box on bottom-right (x=37..41)
    cv.rect(37, 38, 41, 43, c("red", 3))
    cv.hline(37, 41, 38, c("red", 5))

    # --- Front Slotted Steel Angle-Iron Posts (x=4..6 & x=41..43, y=2..46) ---
    for fx in (4, 41):
        cv.rect(fx, 2, fx + 3, 46, c("steel", 3))
        cv.vline(fx, 2, 46, c("steel", 5))
        cv.vline(fx + 2, 2, 46, c("kuro", 0))
        for sy in range(4, 45, 3):
            cv.px(fx + 1, sy, c("kuro", 1))
    return cv


# ---------------------------------------------------------------------------
# 17. wl-f18-in-wall-vault-sign (2x1 = 32x16, wall_mounted, hang=True)
# ---------------------------------------------------------------------------
def build_wall_vault_sign() -> Canvas:
    cv = Canvas(2, 1)

    # Chamfered octagonal steel plaque with 1px wall drop shadow
    for y in range(2, 14):
        ch = 2 if y in (2, 13) else (1 if y in (3, 12) else 0)
        lx, rx = 2 + ch, 29 - ch
        # Drop shadow on wall (offset +1, +1)
        cv.px(rx + 1, y + 1, c("asphalt", 0))
        if y == 13:
            cv.hline(lx + 1, rx + 2, 14, c("asphalt", 0))
        for x in range(lx, rx + 1):
            if y == 2 or x == lx:
                col = c("steel", 5)  # 3/4 top-left steel bevel rim
            elif y == 13 or x == rx:
                col = c("navy", 0)
            elif y in (3, 12) or x in (lx + 1, rx - 1):
                col = c("yellow", 5 if (y == 3 or x == lx + 1) else 3)  # crisp yellow Vault border!
            else:
                col = c("navy", 2 if y < 9 else 1)
            cv.px(x, y, col)

    # 4 Bolted mounting ears at chamfer corners
    for ex, ey in [(3, 3), (28, 3), (3, 12), (28, 12)]:
        cv.px(ex, ey, c("steel", 5))

    # --- Crisp Geometric Vault Gear Emblem (centered at x=10.5, y=7.5) ---
    # 8-tooth yellow gear ring
    gear_px = [
        (10, 4), (11, 4),  # N tooth
        (10, 11), (11, 11),  # S tooth
        (7, 7), (7, 8),  # W tooth
        (14, 7), (14, 8),  # E tooth
        (8, 5), (13, 5), (8, 10), (13, 10),  # 4 diagonal teeth
        (9, 5), (10, 5), (11, 5), (12, 5),
        (8, 6), (9, 6), (12, 6), (13, 6),
        (8, 7), (13, 7),
        (8, 8), (13, 8),
        (8, 9), (9, 9), (12, 9), (13, 9),
        (9, 10), (10, 10), (11, 10), (12, 10),
    ]
    for gx, gy in gear_px:
        cv.px(gx, gy, c("yellow", 5 if (gx + gy) < 18 else 4))
    # Inner hub dot inside navy bore
    cv.rect(9, 6, 13, 10, c("navy", 0))
    cv.rect(10, 7, 12, 9, c("yellow", 5))

    # --- Horizontal Wing Bar & Bold Sector "18" Glyph on Right (x=15..26, y=5..10) ---
    cv.hline(15, 18, 7, c("yellow", 4))
    cv.hline(15, 18, 8, c("yellow", 3))
    # Digit "1" (x=19..20, y=5..10)
    cv.px(18, 6, c("yellow", 4))
    cv.vline(19, 5, 11, c("yellow", 5))
    cv.hline(18, 21, 10, c("yellow", 4))
    # Digit "8" (x=22..25, y=5..10)
    cv.rect(22, 5, 26, 11, c("yellow", 4))
    cv.hline(22, 26, 5, c("yellow", 5))
    cv.rect(23, 6, 25, 7, c("navy", 0))
    cv.rect(23, 8, 25, 10, c("navy", 0))
    return cv


# ---------------------------------------------------------------------------
# 18. wl-f18-in-wall-exhaust-fan (2x2 = 32x32, wall_mounted, hang=True)
# ---------------------------------------------------------------------------
def build_wall_exhaust_fan() -> Canvas:
    cv = Canvas(2, 2)

    # Wall drop shadow (bottom & right)
    for y in range(4, 30):
        ch = 3 if y in (4, 29) else (2 if y in (5, 28) else (1 if y in (6, 27) else 0))
        cv.px(29 - ch, y + 1, c("asphalt", 0))
    cv.hline(6, 28, 30, c("asphalt", 0))

    # --- 1. Heavy Octagonal/Circular Riveted Steel Outer Housing (x=2..29, y=2..29) ---
    for y in range(2, 30):
        ch = 4 if y in (2, 29) else (3 if y in (3, 28) else (2 if y in (4, 27) else (1 if y in (5, 26) else 0)))
        lx, rx = 2 + ch, 29 - ch
        for x in range(lx, rx + 1):
            if y == 2 or x == lx:
                col = c("steel", 1)
            elif y == 29 or x == rx:
                col = c("kuro", 0)
            elif y == 3 or x == lx + 1:
                col = c("steel", 6)  # 3/4 top-left rim highlight
            else:
                col = c("steel", 4 if (x + y) < 30 else 3)
            cv.px(x, y, col)

    # 4 Corner mounting bolt lugs
    for bx, by in [(4, 4), (26, 4), (4, 26), (26, 26)]:
        cv.rect(bx, by, bx + 2, by + 2, c("steel", 5))
        cv.px(bx + 1, by + 1, c("steel", 1))

    # --- 2. Deep Circular Duct Shroud Cavity (cx=15.5, cy=16.0, r=11.0) ---
    cx, cy = 15.5, 16.0
    for y in range(4, 29):
        for x in range(4, 28):
            d = math.hypot(x - cx, y - cy)
            if d <= 11.0:
                if d >= 9.7:
                    # Inner beveled steel duct ring (shadowed at top-left, lit at bottom-right!)
                    lit_inner = (x - cx) + (y - cy)
                    col = c("steel", 5) if lit_inner > 4 else (c("steel", 2) if lit_inner > -3 else c("kuro", 1))
                else:
                    # Deep dark exhaust shaft interior with subtle horizontal back-louvers
                    col = c("asphalt", 1) if (y % 3 == 0 and d < 8.5) else c("asphalt", 0)
                cv.px(x, y, col)

    # --- 3. Crisp 6-Blade Industrial Steel Propeller (60° intervals) ---
    for y in range(6, 27):
        for x in range(6, 26):
            dx, dy = x - cx, y - cy
            r = math.hypot(dx, dy)
            if 2.6 <= r <= 9.3:
                ang = (math.degrees(math.atan2(dy, dx)) + 360.0 + 15.0) % 60.0
                # Blade chord widens slightly toward tip
                blade_span = 26.0 + (r / 9.3) * 8.0
                if ang <= blade_span:
                    if ang < 7.5:
                        col = c("steel", 6 if dy < 2 else 5)  # crisp leading-edge specular
                    elif ang > blade_span - 7.0:
                        col = c("steel", 1)  # trailing-edge shadow
                    else:
                        col = c("steel", 4 if (dx + dy) < 2 else 3)
                    cv.px(x, y, col)

    # --- 4. Central Motor Hub & Subtle Wire Safety Guard Crossbars ---
    # Thin wire safety crosshairs & ring glint
    for gx in range(6, 26, 2):
        if abs(gx - cx) > 3.2:
            cv.px(gx, 16, c("steel", 4))
    for gy in range(6, 27, 2):
        if abs(gy - cy) > 3.2:
            cv.px(16, gy, c("steel", 4))

    # Central bolted rotor nose cone (r <= 3.0)
    cv.ellipse_fill(cx, cy, 3.1, 3.1, c("kuro", 0))
    cv.ellipse_fill(cx, cy, 2.3, 2.3, c("steel", 4))
    cv.px(15, 15, c("yellow", 5))
    cv.px(16, 15, c("yellow", 4))
    cv.px(15, 16, c("kuro", 1))
    cv.px(16, 16, c("yellow", 3))
    return cv


# ---------------------------------------------------------------------------
# Manifest & Entry Point
# ---------------------------------------------------------------------------
def main() -> None:
    pieces = [
        {
            "id": "wl-f18-in-vault-steel-wall",
            "name": "볼트 방공호 리벳 강철 내벽",
            "type": "structure",
            "w": 4,
            "h": 3,
            "tags": ["wasteland", "vault", "bunker", "wall", "steel", "interior"],
            "description": "4x3 modular riveted Vault steel bulkhead with overhead pressurized pipe conduit and yellow hazard baseboard.",
            "canvas": build_vault_steel_wall(),
        },
        {
            "id": "wl-f18-in-cracked-bunker-wall",
            "name": "균열 간 콘크리트 벙커 내벽",
            "type": "structure",
            "w": 4,
            "h": 3,
            "tags": ["wasteland", "bunker", "wall", "concrete", "brick", "ruins", "interior"],
            "description": "4x3 weathered concrete bunker wall with structural cracks, rusted conduit pipe, and spalled brick/rebar patch.",
            "canvas": build_cracked_bunker_wall(),
        },
        {
            "id": "wl-f18-in-cryo-stasis-pod",
            "name": "냉동 수면 크라이오 포드",
            "type": "tall_furniture",
            "w": 2,
            "h": 3,
            "tags": ["wasteland", "vault", "cryo", "pod", "scifi", "clinic", "interior"],
            "description": "Vertical frost-blue glass cryo-stasis cylinder with 3/4 domed steel cap, coolant hose, and side status gauges.",
            "canvas": build_cryo_stasis_pod(),
        },
        {
            "id": "wl-f18-in-decon-rad-shower",
            "name": "방사능 제염 샤워 부스",
            "type": "tall_furniture",
            "w": 3,
            "h": 3,
            "tags": ["wasteland", "vault", "decon", "shower", "radiation", "clinic", "interior"],
            "description": "Walk-through stainless rad-decontamination frame with hazard stripes, overhead spray nozzles, pull chain, and floor grate.",
            "canvas": build_decon_rad_shower(),
        },
        {
            "id": "wl-f18-in-chem-lab-bench",
            "name": "생존 약품 조합 실험대",
            "type": "low_furniture",
            "w": 4,
            "h": 2,
            "tags": ["wasteland", "clinic", "lab", "chemistry", "workbench", "interior"],
            "description": "Scarred steel chemistry lab bench with Bunsen burner, glowing orange/teal glass retorts, test-tube rack, and centrifuge.",
            "canvas": build_chem_lab_bench(),
        },
        {
            "id": "wl-f18-in-armory-cage-locker",
            "name": "철망 총기 보관 캐비닛",
            "type": "tall_furniture",
            "w": 3,
            "h": 3,
            "tags": ["wasteland", "bunker", "armory", "locker", "weapons", "interior"],
            "description": "Olive-drab security gun locker with diamond wire-mesh doors revealing upright rifles, ammo cans, and top ordnance crate.",
            "canvas": build_armory_cage_locker(),
        },
        {
            "id": "wl-f18-in-medkit-wall-cabinet",
            "name": "벽걸이 구급상자 약장",
            "type": "wall_mounted",
            "w": 2,
            "h": 2,
            "hang": True,
            "tags": ["wasteland", "clinic", "medkit", "cabinet", "wall", "medical", "interior"],
            "description": "Wall-mounted white and rust-chipped metal medical cabinet with red cross emblem, Stimpaks, and bandage rolls.",
            "canvas": build_medkit_wall_cabinet(),
        },
        {
            "id": "wl-f18-in-crt-mainframe-bank",
            "name": "그린 모니터 메인프레임 콘솔",
            "type": "tall_furniture",
            "w": 4,
            "h": 3,
            "tags": ["wasteland", "vault", "mainframe", "computer", "crt", "console", "interior"],
            "description": "Retro-futuristic Vault mainframe console with twin reel-to-reel tape drives, phosphor-green CRT screen, VU meters, and keyboard.",
            "canvas": build_crt_mainframe_bank(),
        },
        {
            "id": "wl-f18-in-mess-galley-table",
            "name": "방공호 식당 일체형 철제 식탁",
            "type": "low_furniture",
            "w": 4,
            "h": 3,
            "tags": ["wasteland", "vault", "bunker", "mess", "table", "cafeteria", "interior"],
            "description": "Bolted stainless mess-hall table with six swing-out round blue vinyl stools, tin ration trays, and condiment caddy.",
            "canvas": build_mess_galley_table(),
        },
        {
            "id": "wl-f18-in-rust-bunk-bed",
            "name": "2층 철제 침상",
            "type": "tall_furniture",
            "w": 3,
            "h": 3,
            "tags": ["wasteland", "bunker", "vault", "bed", "bunk", "quarters", "interior"],
            "description": "Two-tier rusted tubular steel bunk bed with drab olive patched blankets, pillows, welded ladder, and under-bed footlocker.",
            "canvas": build_rust_bunk_bed(),
        },
        {
            "id": "wl-f18-in-hydro-grow-shelf",
            "name": "실내 인공조명 수경재배 선반",
            "type": "tall_furniture",
            "w": 3,
            "h": 3,
            "tags": ["wasteland", "vault", "hydroponics", "plants", "shelf", "interior"],
            "description": "3-tier metal hydroponic grow rack with magenta/cyan LED light strips, leafy crop trays, nutrient jugs, and circulation pump.",
            "canvas": build_hydro_grow_shelf(),
        },
        {
            "id": "wl-f18-in-fusion-core-generator",
            "name": "소형 핵융합 코어 발전기",
            "type": "tall_furniture",
            "w": 4,
            "h": 3,
            "tags": ["wasteland", "vault", "generator", "fusion", "power", "machine", "interior"],
            "description": "Heavy yellow-and-gunmetal turbine generator housing a blazing cyan fusion core with copper clamps and hazard skid base.",
            "canvas": build_fusion_core_generator(),
        },
        {
            "id": "wl-f18-in-ham-radio-desk",
            "name": "단파 무전기 오퍼레이터 책상",
            "type": "low_furniture",
            "w": 3,
            "h": 2,
            "tags": ["wasteland", "bunker", "radio", "comms", "desk", "interior"],
            "description": "Metal comms operator desk with backlit shortwave transceiver, whip antenna, gooseneck mic, headphones, and pinned sector map.",
            "canvas": build_ham_radio_desk(),
        },
        {
            "id": "wl-f18-in-field-surgery-table",
            "name": "응급 외과 수술대와 조명기",
            "type": "low_furniture",
            "w": 3,
            "h": 3,
            "tags": ["wasteland", "clinic", "surgery", "medical", "table", "interior"],
            "description": "Angled stainless operating table with articulated overhead surgical saucer lamp, IV saline/blood stand, and Mayo scalpel tray.",
            "canvas": build_field_surgery_table(),
        },
        {
            "id": "wl-f18-in-water-purifier-vat",
            "name": "실내 정수 필터 탱크",
            "type": "tall_furniture",
            "w": 3,
            "h": 3,
            "tags": ["wasteland", "vault", "bunker", "water", "purifier", "tank", "interior"],
            "description": "Twin glass-and-copper cylindrical water purification columns with charcoal filter bed, overhead red gate valve, and brass spigot.",
            "canvas": build_water_purifier_vat(),
        },
        {
            "id": "wl-f18-in-ration-tin-rack",
            "name": "통조림 비상식량 보관 선반",
            "type": "tall_furniture",
            "w": 3,
            "h": 3,
            "tags": ["wasteland", "bunker", "vault", "rations", "storage", "shelf", "interior"],
            "description": "Slotted angle-iron pantry rack packed with MRE cartons, colorful labeled tin cans, grain sack, and 5-gallon water jugs.",
            "canvas": build_ration_tin_rack(),
        },
        {
            "id": "wl-f18-in-wall-vault-sign",
            "name": "방공호 구역 번호 벽 표지판",
            "type": "wall_mounted",
            "w": 2,
            "h": 1,
            "hang": True,
            "tags": ["wasteland", "vault", "sign", "plaque", "wall", "interior"],
            "description": "Chamfered navy-and-yellow Vault steel plaque with geometric 8-tooth gear emblem and sector 18 stencil.",
            "canvas": build_wall_vault_sign(),
        },
        {
            "id": "wl-f18-in-wall-exhaust-fan",
            "name": "대형 환기구 철제 프로펠러",
            "type": "wall_mounted",
            "w": 2,
            "h": 2,
            "hang": True,
            "tags": ["wasteland", "bunker", "vault", "fan", "vent", "wall", "interior"],
            "description": "Chamfered steel wall exhaust housing with deep circular duct cavity, 6-blade pitched industrial fan, and wire guard.",
            "canvas": build_wall_exhaust_fan(),
        },
    ]
    assert TRANSPARENT == (0, 0, 0, 0)
    verify_and_publish("a06", "wasteland-ruins", pieces)


if __name__ == "__main__":
    main()
