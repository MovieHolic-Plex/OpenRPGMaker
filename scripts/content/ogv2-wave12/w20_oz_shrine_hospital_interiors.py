#!/usr/bin/env python3
"""Worker W20 — K-Occult Shaman Shrine, Abandoned Hospital & Subway Shelter Interiors (`occult-zombie`).

Authors 12 16px-grid 3/4 top-down indoor pieces locked strictly to `fable-city.json`:
  1. oz-in-wall-hospital (structure, 4x3)
  2. oz-in-wall-shrine (structure, 4x3)
  3. oz-in-shaman-main-altar (tall_furniture, 5x3)
  4. oz-in-talisman-desk (low_furniture, 3x2)
  5. oz-in-cursed-jar-cabinet (tall_furniture, 3x3)
  6. oz-in-operating-table-light (low_furniture, 4x3)
  7. oz-in-broken-med-cabinet (tall_furniture, 3x3)
  8. oz-in-gurney-iv-stand (low_furniture, 3x2)
  9. oz-in-morgue-coolers (tall_furniture, 4x3)
 10. oz-in-shelter-pop-tent (structure, 3x3)
 11. oz-in-survivor-radio-map (low_furniture, 4x2)
 12. oz-in-supply-water-stack (container, 3x2)
"""
from __future__ import annotations

import sys
from pathlib import Path
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _pal import Canvas, c, verify_and_publish  # noqa: E402


# ---------------------------------------------------------------------------
# Micro-detail pixel helpers
# ---------------------------------------------------------------------------

def draw_talisman(cv: Canvas, x: int, y: int, w: int, h: int, tilted: int = 0) -> None:
    """Draw a miniature yellow paper Korean talisman (부적) with red cinnabar sigils."""
    for dy in range(h):
        ox = (dy * tilted) // max(1, h)
        for dx in range(w):
            px_x, px_y = x + dx + ox, y + dy
            if dx == 0 or dy == 0:
                col = c("yellow", 5)
            elif dx == w - 1 or dy == h - 1:
                col = c("yellow", 2)
            else:
                col = c("yellow", 4)
            cv.px(px_x, px_y, col)
        if 1 <= dy <= h - 2 and w >= 4:
            mid = x + ox + w // 2
            if dy % 2 == 1:
                cv.px(mid, y + dy, c("red", 2))
                if w >= 5 and dy in (2, h - 3):
                    cv.px(mid - 1, y + dy, c("red", 3))
                    cv.px(mid + 1, y + dy, c("red", 3))
            else:
                cv.px(mid, y + dy, c("red", 3))


def draw_candle(cv: Canvas, cx: int, base_y: int, stick_h: int = 5, wax_h: int = 5) -> None:
    """Brass candlestick + white candle + glowing flame."""
    cv.hline(cx - 2, cx + 3, base_y, c("yellow", 2))
    cv.hline(cx - 1, cx + 2, base_y - 1, c("yellow", 4))
    for dy in range(2, stick_h):
        cv.px(cx, base_y - dy, c("yellow", 3 if dy % 2 else 4))
    cv.hline(cx - 1, cx + 2, base_y - stick_h, c("yellow", 4))
    wy0 = base_y - stick_h - wax_h
    for y in range(wy0, base_y - stick_h):
        cv.px(cx, y, c("white", 6))
        cv.px(cx + 1, y, c("white", 4))
    cv.px(cx, wy0 - 1, c("orange", 4))
    cv.px(cx, wy0 - 2, c("yellow", 5))
    cv.px(cx + 1, wy0 - 1, c("red", 4))


def wood_panel_fill(cv: Canvas, x0: int, y0: int, x1: int, y1: int, ramp: str = "wood", base: int = 3) -> None:
    """Subtle horizontal wood grain texture."""
    for y in range(y0, y1):
        for x in range(x0, x1):
            h = (x * 7 + y * 13) % 11
            if h == 0:
                idx = max(1, base - 1)
            elif h == 3:
                idx = min(5, base + 1)
            else:
                idx = base
            cv.px(x, y, c(ramp, idx))


# ---------------------------------------------------------------------------
# 1. oz-in-wall-hospital (structure, 4x3 = 64x48)
# ---------------------------------------------------------------------------

def build_wall_hospital() -> Canvas:
    cv = Canvas(4, 3)  # 64x48
    # 3/4 Top cut plane of concrete hospital partition wall (y=0..10)
    cv.rect(0, 0, 64, 11, c("concrete", 2))
    cv.hline(0, 64, 0, c("concrete", 0))
    cv.hline(0, 64, 1, c("concrete", 4))
    for y in range(2, 9):
        for x in range(0, 64):
            v = 1 if (x + y * 3) % 7 == 0 else (3 if (x * 5 + y) % 9 == 0 else 2)
            cv.px(x, y, c("concrete", v))
    for rx in (11, 29, 49):
        cv.rect(rx, 4, rx + 3, 7, c("steel", 1))
        cv.px(rx + 1, 5, c("cha", 4))
    cv.hline(0, 64, 9, c("coolwhite", 5))
    cv.hline(0, 64, 10, c("concrete", 1))
    cv.hline(0, 64, 11, c("coolwhite", 2))

    # Upper hospital off-white plaster wall (y=12..27)
    for y in range(12, 28):
        for x in range(0, 64):
            tone = 4 if (x // 4 + y // 3) % 3 else 3
            if y < 15:
                tone = 5 if x % 5 else 4
            cv.px(x, y, c("coolwhite", tone))

    for sx in (0, 32, 63):
        cv.vline(sx, 11, 44, c("coolwhite", 1))
        if sx + 1 < 64:
            cv.vline(sx + 1, 12, 28, c("coolwhite", 5))

    # Damp water stains dripping from ceiling cornice
    for wx, wh in ((4, 7), (5, 10), (27, 11), (28, 14), (29, 7), (59, 9)):
        for dy in range(wh):
            cv.px(wx, 12 + dy, c("pavement", 3 if dy > wh // 2 else 2))

    # Organic jagged peeled white paint patch (center-right upper wall) exposing concrete & brick lath
    upper_spans = [
        (14, 35, 43), (15, 33, 45), (16, 32, 47), (17, 31, 48),
        (18, 30, 48), (19, 31, 49), (20, 32, 48), (21, 31, 47),
        (22, 33, 46), (23, 35, 45), (24, 37, 43),
    ]
    for py, px0, px1 in upper_spans:
        cv.px(px0 - 1, py, c("white", 6))  # chipped paint edge highlight
        for x in range(px0, px1):
            if (py % 3 == 0) or ((x + (py // 3) * 2) % 5 == 0):
                cv.px(x, py, c("concrete", 1))
            elif (x + py) % 4 == 0:
                cv.px(x, py, c("brick", 2))
            else:
                cv.px(x, py, c("concrete", 2))
        cv.px(px1, py, c("coolwhite", 1))  # paint shadow edge

    # Deep diagonal structural crack
    for cx_p, cy_p in [(26, 13), (27, 14), (28, 15), (29, 16), (30, 17), (47, 23), (48, 24), (49, 25), (49, 26)]:
        cv.px(cx_p, cy_p, c("asphalt", 1))

    # Institutional bumper rail / dado molding (y=28..30)
    cv.hline(0, 64, 28, c("teal", 4))
    cv.hline(0, 64, 29, c("teal", 2))
    cv.hline(0, 64, 30, c("teal", 0))

    # Lower classic Korean hospital mint-green dado paint (y=31..43)
    for y in range(31, 44):
        for x in range(0, 64):
            idx = 4 if y < 35 else (3 if (x + y) % 5 else 2)
            cv.px(x, y, c("teal", idx))
    for sx in (0, 32, 63):
        cv.vline(sx, 31, 44, c("teal", 1))

    # Organic chipped mint paint islands near bottom-left exposing damp concrete
    lower_spans = [
        (34, 15, 20), (35, 13, 22), (36, 11, 24), (37, 10, 23),
        (38, 11, 25), (39, 12, 24), (40, 14, 22), (41, 15, 20),
    ]
    for py, px0, px1 in lower_spans:
        cv.px(px0 - 1, py, c("teal", 5))
        for x in range(px0, px1):
            cv.px(x, py, c("concrete", 1 if (x + py) % 3 == 0 else 2))
        cv.px(px1, py, c("teal", 1))

    # Dark dried blood smear & drip near lower right
    for bx, by, bi in [
        (41, 34, 3), (42, 34, 2), (43, 34, 3),
        (41, 35, 2), (42, 35, 1), (43, 35, 2), (44, 35, 2), (45, 35, 3),
        (42, 36, 1), (43, 36, 2), (42, 37, 2), (42, 38, 1),
        (44, 36, 2), (44, 37, 3), (44, 38, 2), (44, 39, 1), (44, 40, 2),
    ]:
        cv.px(bx, by, c("maple", bi))

    # Glowing Korean Emergency Exit Sign (비상구 유도등, x=7..24, y=13..22) + dangling wire on right
    cv.vline(8, 11, 14, c("steel", 2))   # left ceiling bracket intact
    cv.px(22, 11, c("kuro", 1))          # snapped right bracket + hanging wire
    cv.px(23, 12, c("kuro", 1))
    cv.px(23, 13, c("kuro", 1))
    cv.outline_box(7, 13, 24, 22, c("green", 3), c("steel", 1), hi=c("steel", 4), sh=c("steel", 0))
    cv.rect(8, 15, 23, 21, c("green", 3))
    cv.rect(9, 15, 22, 20, c("green", 4))
    # Running person & exit doorway glyph in crisp white
    cv.rect(10, 16, 13, 20, c("white", 6))
    cv.rect(11, 17, 13, 20, c("green", 2))
    for gx, gy in [
        (15, 16), (15, 17), (14, 17), (16, 17), (15, 18), (14, 19), (16, 19),
        (19, 17), (20, 17), (20, 16), (20, 18), (21, 17),
    ]:
        cv.px(gx, gy, c("white", 6))
    cv.hline(8, 23, 22, c("midori", 5))
    cv.vline(6, 14, 21, c("midori", 6))
    cv.vline(24, 14, 21, c("midori", 6))

    # Yellow Shaman Talismans (부적) pasted over the peeled crack!
    draw_talisman(cv, 34, 15, 6, 11, tilted=1)
    draw_talisman(cv, 41, 17, 6, 11, tilted=-1)
    draw_talisman(cv, 29, 27, 5, 9, tilted=0)

    # Exposed vertical steel electrical conduit + switch box on right (x=54..59)
    cv.vline(56, 11, 32, c("steel", 4))
    cv.vline(57, 11, 32, c("steel", 1))
    cv.outline_box(54, 24, 60, 31, c("steel", 3), c("steel", 1), hi=c("steel", 5))
    cv.px(56, 27, c("red", 3))
    # Torn quarantine notice paper beside conduit
    cv.rect(49, 15, 54, 22, c("white", 5))
    cv.hline(49, 54, 15, c("red", 3))
    cv.hline(50, 53, 17, c("asphalt", 2))
    cv.hline(50, 52, 19, c("asphalt", 3))
    cv.px(53, 21, c("coolwhite", 3))

    # Dark rubber hospital baseboard (y=44..47) + floor contact shadow (y=47)
    cv.hline(0, 64, 44, c("asphalt", 2))
    cv.hline(0, 64, 45, c("asphalt", 1))
    cv.hline(0, 64, 46, c("asphalt", 0))
    cv.hline(0, 64, 47, c("ink", 0))
    return cv


# ---------------------------------------------------------------------------
# 2. oz-in-wall-shrine (structure, 4x3 = 64x48)
# ---------------------------------------------------------------------------

def build_wall_shrine() -> Canvas:
    cv = Canvas(4, 3)  # 64x48
    # 3/4 Top cut plane of dark traditional timber shrine wall (y=0..10)
    cv.rect(0, 0, 64, 11, c("darkwood", 2))
    cv.hline(0, 64, 0, c("darkwood", 0))
    cv.hline(0, 64, 1, c("wood", 4))
    cv.rect(2, 2, 62, 8, c("stone", 3))
    for y in range(2, 8):
        for x in range(2, 62):
            if (x * 3 + y * 5) % 6 == 0:
                cv.px(x, y, c("stone", 2))
            elif (x + y) % 7 == 0:
                cv.px(x, y, c("cream", 2))
    for bx in (0, 15, 31, 47, 61):
        cv.rect(bx, 1, min(64, bx + 3), 10, c("darkwood", 3))
        cv.vline(bx, 1, 10, c("darkwood", 1))
    cv.hline(0, 64, 8, c("wood", 5))
    cv.hline(0, 64, 9, c("darkwood", 3))
    cv.hline(0, 64, 10, c("darkwood", 0))

    # Warm hanji paper / aged cream plaster wall background (y=11..41)
    for y in range(11, 42):
        for x in range(0, 64):
            v = 4 if (x // 6 + y // 4) % 2 == 0 else 3
            cv.px(x, y, c("cream", v))

    # Dark wood structural pillars (left x=0..3, middle x=30..33, right x=60..63)
    for px0 in (0, 30, 60):
        cv.rect(px0, 10, px0 + 4, 44, c("darkwood", 2))
        cv.vline(px0, 10, 44, c("darkwood", 0))
        cv.vline(px0 + 1, 11, 44, c("wood", 3))
        cv.vline(px0 + 3, 10, 44, c("darkwood", 0))

    # Left Bay (x=5..28, y=19..40): 십장생도 (Ten Symbols of Longevity scroll)
    cv.outline_box(5, 19, 29, 40, c("yellow", 2), c("darkwood", 1), hi=c("yellow", 4))
    cv.rect(7, 21, 27, 38, c("cream", 5))
    cv.ellipse_fill(22, 24, 2.3, 2.3, c("red", 3))
    cv.px(22, 23, c("red", 4))
    cv.hline(10, 16, 23, c("yellow", 4))
    cv.hline(12, 18, 24, c("cream", 6))
    for mx, mh in [(8, 6), (9, 8), (10, 10), (11, 9), (12, 7), (13, 6), (17, 7), (18, 9), (19, 11), (20, 9), (21, 7), (22, 5)]:
        y_top = 37 - mh
        for y in range(y_top, 37):
            cv.px(mx, y, c("teal", 4 if y == y_top else (3 if y < 34 else 2)))
    cv.vline(10, 29, 37, c("wood", 2))
    cv.px(11, 31, c("wood", 3))
    cv.rect(8, 26, 14, 29, c("foliage", 2))
    cv.hline(9, 13, 26, c("foliage", 4))
    cv.rect(11, 28, 16, 30, c("foliage", 3))
    cv.hline(7, 27, 36, c("blue", 3))
    cv.hline(8, 26, 37, c("blue", 4))
    cv.rect(22, 32, 25, 35, c("white", 6))
    cv.px(24, 31, c("white", 6))
    cv.px(23, 31, c("red", 3))

    # Right Bay (x=35..58, y=19..40): 무속 신장 탱화 (Fierce Shaman General Taenghwa)
    cv.outline_box(35, 19, 59, 40, c("red", 2), c("darkwood", 1), hi=c("yellow", 4))
    cv.rect(37, 21, 57, 38, c("aka", 2))
    cv.ellipse_fill(47, 28, 6.5, 6.0, c("green", 2))
    cv.ellipse_fill(47, 27, 4.8, 4.5, c("green", 4))
    cv.ellipse_fill(47, 26, 3.2, 3.0, c("yellow", 4))
    cv.rect(45, 22, 50, 25, c("navy", 2))
    cv.hline(44, 51, 23, c("yellow", 5))
    cv.px(43, 22, c("red", 4))
    cv.px(51, 22, c("red", 4))
    cv.rect(45, 25, 50, 29, c("kinari", 3))
    cv.px(46, 26, c("ink", 0))
    cv.px(48, 26, c("ink", 0))
    cv.hline(45, 50, 28, c("ink", 0))
    cv.hline(46, 49, 29, c("ink", 1))
    cv.rect(41, 30, 53, 37, c("blue", 2))
    cv.rect(43, 30, 51, 37, c("red", 3))
    for ay in (31, 33, 35):
        cv.hline(44, 50, ay, c("yellow", 4))
    cv.vline(53, 23, 31, c("steel", 6))
    cv.hline(52, 55, 30, c("yellow", 4))

    # Hanging folded white shaman paper strips (지전/설위) + talisman
    for gx in (31, 59):
        for gy in range(20, 35):
            if gy % 2 == 0:
                cv.hline(gx, gx + 2, gy, c("white", 6))
            else:
                cv.px(gx + 1, gy, c("coolwhite", 3))
    draw_talisman(cv, 30, 35, 4, 7, tilted=0)

    # Top Obangsaek 5-color Silk Valance Drape (오방색 비단 휘장, y=10..19)
    cv.hline(1, 63, 10, c("yellow", 3))
    obang_ramps = [
        ("blue", 2, 3, 4),
        ("red", 2, 3, 4),
        ("yellow", 3, 4, 5),
        ("white", 3, 5, 6),
        ("navy", 0, 1, 2),
    ]
    for i, (rmp, d_i, m_i, l_i) in enumerate(obang_ramps):
        sx0 = 2 + i * 12
        sx1 = sx0 + 12
        cx_s = sx0 + 6
        for x in range(sx0, sx1):
            dist = abs(x - cx_s)
            bot = 18 - (dist // 2)
            for y in range(11, bot):
                if y == 11:
                    col = c(rmp, l_i)
                elif y >= bot - 1:
                    col = c("yellow", 4)
                elif (x - sx0) % 3 == 0:
                    col = c(rmp, d_i)
                else:
                    col = c(rmp, m_i)
                cv.px(x, y, col)
            cv.px(x, bot, c("darkwood", 1))
        if i < 4:
            tx = sx1
            cv.rect(tx - 1, 12, tx + 1, 15, c("yellow", 4))
            cv.vline(tx, 15, 20, c("red", 3))
            cv.px(tx, 20, c("yellow", 5))

    # Lower dark wood wainscot / threshold rail (y=41..47)
    cv.hline(0, 64, 41, c("wood", 4))
    cv.rect(0, 42, 64, 46, c("darkwood", 2))
    for x in range(4, 60, 8):
        cv.rect(x, 43, x + 5, 45, c("darkwood", 3))
    cv.hline(0, 64, 46, c("darkwood", 0))
    cv.hline(0, 64, 47, c("ink", 0))
    return cv


# ---------------------------------------------------------------------------
# 3. oz-in-shaman-main-altar (tall_furniture, 5x3 = 80x48)
# ---------------------------------------------------------------------------

def build_shaman_main_altar() -> Canvas:
    cv = Canvas(5, 3)  # 80x48

    # --- Back 6-Panel Folding Screen (신장도·일월오봉 6폭 병풍, x=4..76, y=1..28) ---
    for p in range(6):
        px0 = 4 + p * 12
        for dx in range(12):
            top_y = (1 + dx // 5) if (p % 2 == 0) else (3 - dx // 5)
            cv.px(px0 + dx, top_y, c("darkwood", 0))
            cv.px(px0 + dx, top_y + 1, c("wood", 4 if p % 2 == 0 else 3))
            for y in range(top_y + 2, 27):
                if dx == 0 or dx == 11:
                    cv.px(px0 + dx, y, c("darkwood", 1 if dx == 0 else 0))
                elif y == top_y + 2:
                    cv.px(px0 + dx, y, c("yellow", 3))
                else:
                    cv.px(px0 + dx, y, c("cream", 5 if p % 2 == 0 else 4))
        if p > 0:
            cv.px(px0, 7, c("yellow", 4))
            cv.px(px0, 17, c("yellow", 4))

        cx = px0 + 6
        if p in (1, 4):
            # Panels 1 & 4: Sacred Sun/Moon Five-Peak Landscape & Pine (일월오봉·청송)
            orb_col = c("red", 3) if p == 1 else c("white", 6)
            cv.ellipse_fill(cx + 1, 8, 2.0, 2.0, orb_col)
            for mx, mh in [(-3, 7), (-2, 10), (-1, 8), (1, 9), (2, 11), (3, 7)]:
                for y in range(21 - mh, 21):
                    cv.px(cx + mx, y, c("teal", 4 if y == 21 - mh else 2))
            cv.vline(cx - 2, 14, 21, c("wood", 2))
            cv.rect(cx - 4, 11, cx, 14, c("foliage", 3))
        elif p in (2, 3):
            # Center Panels 2 & 3: Grand Shaman Deity & Mountain Spirit Tiger/Dragon
            robe = "red" if p == 2 else "navy"
            trim = "yellow" if p == 2 else "teal"
            cv.ellipse_fill(cx, 9, 3.2, 2.8, c("green", 3))
            cv.ellipse_fill(cx, 8.5, 2.1, 1.9, c("yellow", 5))
            cv.rect(cx - 2, 6, cx + 3, 8, c("yellow", 4))  # golden crown
            cv.rect(cx - 1, 8, cx + 2, 11, c("kinari", 3))
            cv.px(cx, 10, c("ink", 0))
            cv.rect(cx - 4, 11, cx + 5, 21, c(robe, 3))
            cv.rect(cx - 2, 12, cx + 3, 20, c(trim, 4))
            # Shaman fan (부채) or trident (삼지창)
            if p == 2:
                cv.ellipse_fill(cx - 3, 12, 2.0, 2.0, c("yellow", 5))
                cv.px(cx - 3, 12, c("red", 3))
            else:
                cv.vline(cx + 3, 6, 16, c("steel", 6))
                cv.hline(cx + 2, cx + 5, 7, c("steel", 5))
        else:
            # Outer Panels 0 & 5: Armored Obang Sinjang Generals (오방신장)
            arm_r = "blue" if p == 0 else "green"
            cv.ellipse_fill(cx, 9, 2.8, 2.6, c("yellow", 4))
            cv.rect(cx - 1, 7, cx + 2, 9, c("navy", 1))
            cv.rect(cx - 1, 9, cx + 2, 12, c("kinari", 3))
            cv.px(cx, 11, c("ink", 0))
            cv.rect(cx - 3, 12, cx + 4, 21, c("red", 3))
            cv.rect(cx - 2, 12, cx + 3, 19, c(arm_r, 3))
            cv.hline(cx - 2, cx + 3, 14, c("yellow", 4))
            cv.vline(cx + (3 if p == 5 else -3), 7, 15, c("steel", 5))

    # --- Upper Tier Altar Riser (이단 상단 공양대, x=10..70, y=20..27) ---
    cv.outline_box(10, 20, 70, 26, c("maple", 2), c("darkwood", 0), hi=c("aka", 5))
    wood_panel_fill(cv, 11, 21, 69, 25, "maple", 3)
    cv.hline(10, 70, 26, c("darkwood", 1))

    draw_candle(cv, 14, 24, stick_h=5, wax_h=5)
    draw_candle(cv, 65, 24, stick_h=5, wax_h=5)

    # 1) Red Apple Pyramid (x=20..28)
    cv.hline(21, 28, 24, c("yellow", 3))
    cv.hline(20, 29, 23, c("yellow", 4))
    for ax, ay in [(21, 21), (23, 21), (25, 21), (27, 21), (22, 19), (24, 19), (26, 19), (24, 17)]:
        cv.rect(ax, ay, ax + 2, ay + 2, c("red", 3))
        cv.px(ax, ay, c("red", 4))
    # 2) Golden Pear Pyramid (x=31..38)
    cv.hline(32, 38, 24, c("yellow", 3))
    cv.hline(31, 39, 23, c("yellow", 4))
    for px_i, py_i in [(32, 21), (34, 21), (36, 21), (33, 19), (35, 19), (34, 17)]:
        cv.rect(px_i, py_i, px_i + 2, py_i + 2, c("yellow", 5))
        cv.px(px_i + 1, py_i + 1, c("yellow", 3))
    # 3) White Steamed Rice Cake Stack + Dried Pollock (백설기 + 북어, x=41..49)
    cv.hline(42, 49, 24, c("yellow", 3))
    cv.hline(41, 50, 23, c("yellow", 4))
    cv.outline_box(42, 18, 49, 23, c("white", 5), c("white", 2), hi=c("white", 6))
    cv.hline(41, 50, 17, c("cream", 4))
    cv.px(41, 17, c("cream", 2))
    cv.px(45, 17, c("white", 6))
    cv.px(49, 16, c("cream", 5))
    # 4) Obang Hangwa Stack (x=52..60)
    cv.hline(53, 60, 24, c("yellow", 3))
    cv.hline(52, 61, 23, c("yellow", 4))
    cv.rect(53, 21, 60, 23, c("green", 4))
    cv.rect(53, 19, 60, 21, c("pink", 4))
    cv.rect(54, 17, 59, 19, c("yellow", 5))

    # --- Main Lower Altar Table Top Plane (본제단 상판, x=6..74, y=26..35) ---
    cv.outline_box(6, 26, 74, 35, c("wood", 3), c("darkwood", 0), hi=c("wood", 5), sh=c("darkwood", 2))
    wood_panel_fill(cv, 7, 27, 73, 34, "darkwood", 4)
    cv.hline(7, 73, 27, c("wood", 5))

    # Embroidered Crimson & Gold Altar Cloth Runner (제단보, x=29..51)
    cv.rect(29, 26, 51, 43, c("red", 2))
    cv.vline(29, 26, 43, c("yellow", 4))
    cv.vline(50, 26, 43, c("yellow", 4))
    cv.hline(29, 51, 34, c("yellow", 5))
    cv.hline(29, 51, 42, c("yellow", 4))
    cv.rect(37, 36, 43, 41, c("yellow", 4))
    cv.rect(38, 37, 42, 40, c("red", 3))
    cv.px(39, 38, c("yellow", 5))
    cv.px(40, 38, c("yellow", 5))

    # Centerpiece Bronze Tripod Incense Burner (청동 향로, x=36..44, y=24..33)
    for sx, sy, si in [(39, 21, 5), (40, 20, 4), (41, 19, 5), (39, 18, 4), (40, 16, 5)]:
        cv.px(sx, sy, c("coolwhite", si))
    for ix in (38, 40, 41):
        cv.vline(ix, 23, 26, c("straw", 3))
        cv.px(ix, 22, c("red", 4))
    cv.rect(37, 26, 43, 31, c("teal", 2))
    cv.hline(37, 43, 26, c("moss", 4))
    cv.rect(38, 27, 42, 30, c("teal", 3))
    cv.px(38, 27, c("yellow", 4))
    cv.px(35, 27, c("yellow", 3))
    cv.px(36, 28, c("teal", 2))
    cv.px(44, 27, c("yellow", 3))
    cv.px(43, 28, c("teal", 2))
    cv.px(37, 31, c("darkwood", 1))
    cv.px(40, 32, c("teal", 1))
    cv.px(42, 31, c("darkwood", 1))

    # Left & Right Ritual Vessels
    cv.ellipse_fill(22, 30, 3.0, 2.0, c("yellow", 3))
    cv.ellipse_fill(22, 29.5, 2.2, 1.2, c("glass", 5))
    cv.px(21, 29, c("white", 6))
    draw_talisman(cv, 10, 28, 6, 5, tilted=0)

    for wx in (54, 58, 62):
        cv.rect(wx, 29, wx + 3, 32, c("yellow", 4))
        cv.hline(wx, wx + 3, 29, c("white", 5))
        cv.hline(wx, wx + 3, 32, c("yellow", 2))
    cv.px(67, 30, c("yellow", 4))
    cv.px(69, 31, c("yellow", 5))

    # --- Front Carved Altar Cabinet Face & Cloud Legs (y=35..46) ---
    cv.rect(7, 35, 29, 44, c("darkwood", 2))
    cv.rect(51, 35, 73, 44, c("darkwood", 2))
    for fx0, fx1 in ((9, 27), (53, 71)):
        cv.outline_box(fx0, 36, fx1, 43, c("maple", 1), c("darkwood", 0), hi=c("wood", 3))
        mx = (fx0 + fx1) // 2
        cv.rect(mx - 2, 38, mx + 2, 41, c("yellow", 3))
        cv.px(mx - 1, 39, c("yellow", 5))
    cv.rect(29, 43, 51, 45, c("darkwood", 1))
    for lx in (7, 26, 51, 70):
        cv.rect(lx, 44, lx + 4, 46, c("darkwood", 1))
        cv.vline(lx, 35, 46, c("darkwood", 0))
    cv.drop_shadow(6, 45, 76, 48, c("ink", 0))
    cv.drop_shadow(74, 28, 76, 46, c("ink", 0))
    return cv


# ---------------------------------------------------------------------------
# 4. oz-in-talisman-desk (low_furniture, 3x2 = 48x32)
# ---------------------------------------------------------------------------

def build_talisman_desk() -> Canvas:
    cv = Canvas(3, 2)  # 48x32

    # Woven straw shaman sitting cushion (방석, x=16..32, y=23..30)
    cv.ellipse_fill(24, 27, 8.0, 3.2, c("straw", 2))
    cv.ellipse_fill(24, 26.5, 7.0, 2.4, c("straw", 4))
    cv.hline(19, 29, 26, c("straw", 5))
    cv.ellipse_fill(24, 26.5, 2.0, 1.0, c("red", 3))

    # Main 3/4 tabletop (x=5..43, y=5..19)
    cv.outline_box(5, 5, 43, 19, c("wood", 4), c("darkwood", 1), hi=c("cedar", 5), sh=c("wood", 2))
    wood_panel_fill(cv, 6, 6, 42, 18, "wood", 4)
    # Upturned rolled scroll ends (권초) on left & right edges
    for sx0, hi_x in ((3, 3), (42, 43)):
        cv.rect(sx0, 3, sx0 + 3, 19, c("wood", 3))
        cv.hline(sx0, sx0 + 3, 3, c("cedar", 5))
        cv.vline(sx0, 3, 19, c("darkwood", 1))
        cv.vline(sx0 + 2, 3, 19, c("darkwood", 1))
        cv.vline(hi_x, 4, 18, c("cedar", 4))

    # 1) Left: Dark stone Inkstone (벼루) filled with vivid red Cinnabar (경면주사) + Brush
    cv.outline_box(7, 7, 13, 15, c("kuro", 2), c("ink", 0), hi=c("kuro", 4))
    cv.rect(8, 8, 12, 12, c("red", 3))
    cv.px(9, 9, c("red", 5))
    cv.px(10, 13, c("red", 2))
    cv.vline(14, 8, 15, c("cedar", 5))
    cv.px(14, 15, c("white", 5))
    cv.px(14, 16, c("red", 3))

    # 2) Center: Yellow Talisman Paper Stack + Active Cinnabar Talisman
    cv.rect(18, 6, 27, 16, c("yellow", 3))
    draw_talisman(cv, 16, 7, 9, 10, tilted=0)
    cv.hline(18, 23, 9, c("red", 2))
    cv.vline(20, 8, 15, c("red", 3))
    cv.px(18, 11, c("red", 3))
    cv.px(22, 11, c("red", 3))
    cv.hline(18, 23, 14, c("red", 2))
    cv.rect(17, 6, 24, 8, c("teal", 3))
    cv.px(20, 6, c("yellow", 4))

    # 3) Upper-Right: Shaman Spirit Knife (신칼) with white/Obang streamers
    cv.hline(28, 36, 8, c("steel", 6))
    cv.hline(29, 36, 9, c("steel", 4))
    cv.px(28, 9, c("steel", 5))
    cv.rect(36, 7, 39, 10, c("yellow", 4))
    cv.hline(39, 42, 7, c("white", 6))
    cv.hline(39, 42, 9, c("red", 4))
    cv.hline(38, 41, 10, c("blue", 4))

    # 4) Lower-Right: Brass Shaman Cluster Bells (무당 칠성방울)
    cv.hline(29, 34, 15, c("red", 3))
    cv.px(29, 16, c("red", 4))
    cv.hline(32, 35, 14, c("yellow", 3))
    for bx, by, bi in [(35, 12, 5), (37, 13, 4), (35, 14, 4), (38, 14, 5), (36, 15, 5), (34, 16, 3)]:
        cv.rect(bx, by, bx + 2, by + 2, c("yellow", bi))
    cv.px(36, 13, c("orange", 3))

    # Front Carved Apron, Drawer & Trestle Legs
    cv.rect(6, 19, 42, 24, c("darkwood", 2))
    cv.outline_box(16, 19, 32, 24, c("wood", 2), c("darkwood", 0))
    cv.hline(23, 25, 21, c("yellow", 4))
    cv.px(24, 22, c("yellow", 3))
    for lx in (6, 39):
        cv.rect(lx, 19, lx + 3, 28, c("darkwood", 2))
        cv.vline(lx, 19, 28, c("darkwood", 0))
        cv.vline(lx + 1, 20, 27, c("wood", 3))
    cv.hline(5, 11, 28, c("darkwood", 1))
    cv.hline(37, 43, 28, c("darkwood", 1))

    cv.drop_shadow(4, 28, 45, 31, c("ink", 0))
    cv.drop_shadow(43, 6, 46, 29, c("ink", 0))
    return cv


# ---------------------------------------------------------------------------
# 5. oz-in-cursed-jar-cabinet (tall_furniture, 3x3 = 48x48)
# ---------------------------------------------------------------------------

def draw_sealed_onggi(cv: Canvas, cx: int, bot_y: int, rx: int, h: int, geumjul: bool = True) -> None:
    """Draw a glossy dark-brown Korean earthenware Onggi jar sealed with hanji, straw rope & talisman."""
    top_y = bot_y - h
    for dy in range(h):
        y = top_y + dy
        t = dy / max(1, h - 1)
        if t < 0.2:
            w = max(2, rx - 1)
        elif t < 0.65:
            w = rx
        else:
            w = max(2, int(rx * (1.15 - 0.45 * t)))
        for dx in range(-w, w + 1):
            if dx == -w or dx == w or dy == h - 1:
                col = c("cha", 0)
            elif dx == -w + 1 and 0.2 <= t <= 0.65:
                col = c("cha", 5)
            elif dx < 0:
                col = c("cha", 3)
            elif dx < w - 1:
                col = c("cha", 2)
            else:
                col = c("cha", 1)
            cv.px(cx + dx, y, col)
    cv.hline(cx - rx + 1, cx + rx, top_y, c("white", 5))
    cv.hline(cx - rx, cx + rx + 1, top_y + 1, c("cream", 4))
    cv.hline(cx - rx + 1, cx + rx, top_y + 2, c("red", 3))

    if geumjul:
        gy = top_y + h // 2
        for dx in range(-rx, rx + 1):
            cv.px(cx + dx, gy, c("straw", 4 if dx % 2 == 0 else 2))
        cv.vline(cx - 3, gy + 1, gy + 4, c("white", 6))
        cv.vline(cx + 3, gy + 1, gy + 4, c("red", 3))
        draw_talisman(cv, cx - 2, gy - 2, 4, 6, tilted=0)


def build_cursed_jar_cabinet() -> Canvas:
    cv = Canvas(3, 3)  # 48x48

    # 3/4 Top plane of antique zelkova/rosewood exorcist cabinet (x=5..43, y=5..12)
    cv.outline_box(5, 5, 43, 12, c("wood", 3), c("darkwood", 0), hi=c("wood", 5), sh=c("darkwood", 2))
    wood_panel_fill(cv, 6, 6, 42, 11, "wood", 3)

    # Small sealed Onggi jar + melted ritual candle sitting on top of the cabinet
    draw_sealed_onggi(cv, 15, 10, rx=4, h=8, geumjul=True)
    cv.hline(31, 37, 10, c("yellow", 3))
    cv.rect(33, 6, 35, 10, c("white", 5))
    cv.px(33, 5, c("orange", 4))
    cv.px(33, 4, c("yellow", 5))

    # Main Tall Cabinet Frame (x=5..43, y=12..45) with brass corner brackets (감잡이)
    cv.outline_box(5, 12, 43, 45, c("darkwood", 3), c("darkwood", 0))
    cv.vline(6, 12, 45, c("wood", 4))
    cv.vline(7, 12, 45, c("wood", 2))
    cv.vline(40, 12, 45, c("wood", 2))
    cv.vline(41, 12, 45, c("darkwood", 2))
    for cy_b in (13, 25, 36, 43):
        cv.px(6, cy_b, c("yellow", 3))
        cv.px(41, cy_b, c("yellow", 3))

    # --- Shelf 1 (y=13..25): Warm aged hanji/wood backing so glossy Onggi jars pop clearly! ---
    cv.rect(8, 13, 40, 25, c("darkwood", 2))
    cv.hline(8, 40, 13, c("ink", 0))  # under-top overhang shadow
    cv.rect(9, 15, 39, 25, c("soil", 1))
    draw_sealed_onggi(cv, 17, 25, rx=6, h=11, geumjul=True)
    draw_sealed_onggi(cv, 33, 25, rx=4, h=9, geumjul=False)
    draw_talisman(cv, 31, 18, 4, 5, tilted=0)
    cv.hline(6, 42, 25, c("wood", 4))
    cv.hline(6, 42, 26, c("darkwood", 0))

    # --- Shelf 2 (y=27..36): Cursed Straw Effigy Doll (짚인형) + Thread-Bound Occult Grimoires ---
    cv.rect(8, 27, 40, 36, c("darkwood", 2))
    cv.hline(8, 40, 27, c("ink", 0))
    cv.rect(9, 28, 39, 36, c("soil", 1))

    # Left: Cursed Straw Doll (짚인형/제웅)
    cv.rect(14, 28, 17, 30, c("straw", 4))
    cv.px(15, 28, c("straw", 5))
    cv.hline(11, 20, 31, c("straw", 4))
    cv.hline(12, 19, 32, c("straw", 3))
    cv.rect(14, 30, 17, 34, c("straw", 3))
    cv.px(13, 34, c("straw", 4))
    cv.px(12, 35, c("straw", 3))
    cv.px(17, 34, c("straw", 4))
    cv.px(18, 35, c("straw", 2))
    cv.rect(14, 31, 16, 33, c("red", 3))
    cv.px(16, 30, c("steel", 6))
    cv.px(17, 29, c("steel", 5))

    # Right: Thread-bound Korean Occult Grimoires (고서적)
    for bx, col_r in [(23, "navy"), (26, "cha"), (29, "navy")]:
        cv.rect(bx, 28, bx + 3, 36, c(col_r, 2))
        cv.vline(bx, 28, 36, c(col_r, 3))
        for sy in (29, 31, 33, 35):
            cv.px(bx + 1, sy, c("white", 5))
    cv.rect(33, 33, 40, 36, c("navy", 2))
    cv.hline(34, 39, 34, c("cream", 4))
    cv.rect(33, 30, 39, 33, c("maple", 2))
    cv.hline(34, 38, 31, c("cream", 5))

    cv.hline(6, 42, 36, c("wood", 4))
    cv.hline(6, 42, 37, c("darkwood", 0))

    # --- Lower Sealed Doors (y=38..44) with Brass Butterfly Lock & Ward Seal ---
    cv.outline_box(8, 38, 24, 44, c("wood", 2), c("darkwood", 0), hi=c("wood", 4))
    cv.outline_box(24, 38, 40, 44, c("wood", 2), c("darkwood", 0), hi=c("wood", 3))
    cv.rect(22, 39, 26, 43, c("yellow", 3))
    cv.px(23, 40, c("yellow", 5))
    cv.px(24, 41, c("darkwood", 0))
    for d in range(5):
        cv.px(20 + d, 39 + d // 2, c("white", 5))
        cv.px(21 + d, 40 + d // 2, c("red", 3))

    cv.rect(5, 44, 10, 46, c("darkwood", 1))
    cv.rect(38, 44, 43, 46, c("darkwood", 1))
    cv.drop_shadow(5, 45, 45, 48, c("ink", 0))
    cv.drop_shadow(43, 8, 45, 46, c("ink", 0))
    return cv


# ---------------------------------------------------------------------------
# 6. oz-in-operating-table-light (low_furniture, 4x3 = 64x48)
# ---------------------------------------------------------------------------

def build_operating_table_light() -> Canvas:
    cv = Canvas(4, 3)  # 64x48

    # --- Rear Steel Surgical Lamp Mast & Articulated Boom Arm (x=8..36, y=2..28) ---
    cv.rect(8, 6, 11, 30, c("steel", 2))
    cv.vline(8, 6, 30, c("steel", 5))
    cv.vline(10, 6, 30, c("steel", 1))
    cv.px(9, 14, c("cha", 3))
    for dx in range(18):
        ay = 6 - (dx // 4)
        cv.px(9 + dx, ay, c("steel", 5))
        cv.px(9 + dx, ay + 1, c("steel", 2))
        cv.px(9 + dx, ay + 2, c("steel", 0))
    cv.rect(25, 2, 29, 6, c("steel", 1))
    cv.px(26, 3, c("cha", 4))

    # Tilted Shadowless Surgical Lamp Dome (기울어진 무영등, x=15..39, y=4..16)
    cv.ellipse_fill(27, 9, 11.5, 5.2, c("steel", 0))
    cv.ellipse_fill(27, 8.5, 10.5, 4.3, c("coolwhite", 3))
    cv.ellipse_fill(26, 7.2, 8.5, 2.6, c("coolwhite", 5))
    cv.hline(23, 30, 5, c("teal", 3))
    cv.px(32, 7, c("cha", 3))
    cv.ellipse_fill(28, 10.5, 9.0, 3.2, c("glass", 2))
    for bx, by, lit in [(22, 10, True), (26, 9, False), (28, 11, True), (31, 9, True), (34, 11, False)]:
        cv.rect(bx, by, bx + 2, by + 2, c("yellow", 5) if lit else c("glass", 5))
        if lit:
            cv.px(bx, by, c("white", 6))
    cv.vline(28, 13, 16, c("steel", 3))
    cv.px(28, 16, c("teal", 3))

    # --- Abandoned Operating Table (폐병원 수술대, x=5..46, y=18..45) ---
    # Heavy T-shaped hydraulic cast-steel base on floor (x=15..39, y=39..45)
    cv.outline_box(15, 39, 39, 45, c("steel", 2), c("steel", 0), hi=c("steel", 4))
    cv.rect(18, 40, 36, 44, c("steel", 3))
    cv.px(20, 42, c("cha", 3))
    cv.px(33, 41, c("cha", 2))
    cv.rect(12, 41, 15, 43, c("steel", 4))
    # Central hydraulic column (x=23..31, y=32..40)
    cv.rect(23, 32, 31, 40, c("steel", 2))
    cv.vline(24, 32, 40, c("steel", 5))
    cv.vline(25, 32, 40, c("steel", 4))
    cv.vline(29, 32, 40, c("steel", 1))
    cv.hline(23, 31, 36, c("steel", 0))

    # Continuous steel sub-chassis bed frame connecting all 3 mattress sections (x=6..45, y=28..33)
    cv.rect(6, 28, 45, 33, c("steel", 2))
    cv.hline(6, 45, 31, c("steel", 5))  # stainless side accessory rail
    cv.hline(6, 45, 32, c("steel", 0))

    # Connected 3-Section Articulated Surgical Mattress Top Plane:
    # 1) Inclined tapered headrest cushion (x=6..15, y=18..29) + steel hinge gusset
    cv.outline_box(6, 18, 15, 29, c("teal", 2), c("teal", 0), hi=c("teal", 4))
    cv.rect(7, 19, 14, 28, c("teal", 3))
    cv.rect(8, 20, 13, 25, c("teal", 4))  # headrest pillow pad
    cv.rect(14, 28, 16, 31, c("steel", 4))
    # 2) Main torso pad (x=15..34, y=19..31)
    cv.outline_box(15, 19, 34, 31, c("teal", 2), c("teal", 0), hi=c("teal", 4))
    cv.rect(16, 20, 33, 30, c("teal", 3))
    # 3) Split leg pads (x=34..46, y=20..25 & y=25..31)
    cv.outline_box(34, 20, 46, 26, c("teal", 2), c("teal", 0), hi=c("teal", 4))
    cv.outline_box(34, 25, 46, 31, c("teal", 2), c("teal", 0), hi=c("teal", 3))

    # Torn surgical sheet & dark dried bloodstains across torso pad
    cv.rect(18, 21, 31, 29, c("coolwhite", 4))
    cv.rect(19, 22, 29, 28, c("coolwhite", 5))
    cv.rect(20, 29, 28, 33, c("coolwhite", 3))
    cv.hline(20, 28, 33, c("coolwhite", 1))
    for bx, by, bi in [
        (21, 23, 3), (22, 23, 2), (23, 23, 2), (24, 23, 3),
        (20, 24, 3), (21, 24, 1), (22, 24, 1), (23, 24, 2), (24, 24, 2), (25, 24, 3),
        (21, 25, 2), (22, 25, 1), (23, 25, 2), (24, 25, 3),
        (22, 26, 2), (23, 26, 3), (23, 30, 2), (23, 31, 1), (23, 32, 2),
    ]:
        cv.px(bx, by, c("maple", bi))

    # Dangling leather wrist restraint straps
    cv.vline(17, 31, 37, c("wood", 2))
    cv.px(17, 36, c("yellow", 4))
    cv.vline(32, 31, 36, c("wood", 2))

    # --- Rusted Mayo Surgical Instrument Stand & Tray (x=46..61, y=22..45) ---
    cv.outline_box(46, 22, 61, 31, c("steel", 4), c("steel", 1), hi=c("steel", 6))
    cv.rect(47, 23, 60, 30, c("steel", 3))
    cv.rect(48, 24, 51, 26, c("cha", 3))
    cv.px(57, 28, c("cha", 4))
    cv.hline(49, 55, 25, c("steel", 6))
    cv.px(54, 25, c("maple", 2))
    cv.hline(49, 55, 27, c("steel", 6))
    cv.px(49, 28, c("steel", 5))
    cv.rect(56, 24, 59, 28, c("steel", 5))
    cv.rect(57, 25, 58, 27, c("red", 3))

    cv.vline(53, 31, 43, c("steel", 4))
    cv.vline(54, 31, 43, c("cha", 2))
    cv.hline(48, 59, 43, c("steel", 3))
    cv.hline(48, 59, 44, c("steel", 1))
    cv.px(48, 45, c("asphalt", 0))
    cv.px(58, 45, c("asphalt", 0))

    # Spilled bloody gauze pad on floor
    cv.rect(41, 42, 45, 45, c("white", 5))
    cv.rect(42, 43, 44, 44, c("red", 3))

    cv.drop_shadow(14, 44, 41, 47, c("asphalt", 0))
    cv.drop_shadow(47, 44, 61, 47, c("asphalt", 0))
    return cv


# ---------------------------------------------------------------------------
# 7. oz-in-broken-med-cabinet (tall_furniture, 3x3 = 48x48)
# ---------------------------------------------------------------------------

def build_broken_med_cabinet() -> Canvas:
    cv = Canvas(3, 3)  # 48x48

    # 3/4 Top plane of institutional steel medical cabinet (x=5..43, y=3..11)
    cv.outline_box(5, 3, 43, 11, c("coolwhite", 3), c("steel", 1), hi=c("coolwhite", 5), sh=c("steel", 2))
    cv.outline_box(9, 4, 17, 9, c("red", 3), c("red", 1), hi=c("red", 4))
    cv.px(12, 6, c("yellow", 5))
    cv.px(13, 6, c("yellow", 5))
    cv.rect(31, 6, 36, 8, c("orange", 3))
    cv.px(36, 6, c("white", 6))

    # Main Steel Cabinet Body (x=5..43, y=11..44)
    cv.outline_box(5, 11, 43, 44, c("coolwhite", 4), c("steel", 0), hi=c("white", 5))
    cv.rect(6, 11, 42, 16, c("coolwhite", 4))
    cv.hline(6, 42, 15, c("steel", 2))
    cv.hline(22, 27, 13, c("green", 3))
    cv.vline(24, 12, 15, c("green", 3))
    cv.vline(6, 18, 25, c("cha", 3))
    cv.vline(41, 29, 36, c("cha", 3))

    # --- Double Glass Upper Doors (y=16..35) ---
    # Left Door (x=7..24): HALF-SHATTERED GLASS exposing dark interior & vaccine vials
    cv.outline_box(7, 16, 24, 35, c("ink", 0), c("steel", 2))
    cv.hline(8, 23, 22, c("steel", 3))
    cv.hline(8, 23, 28, c("steel", 3))

    for vx in (9, 12, 15):
        cv.rect(vx, 19, vx + 2, 22, c("glass", 5))
        cv.hline(vx, vx + 2, 18, c("blue", 4))
    cv.rect(18, 18, 22, 22, c("white", 5))
    cv.hline(18, 22, 19, c("green", 3))
    cv.rect(9, 24, 13, 28, c("orange", 2))
    cv.px(10, 25, c("orange", 4))
    cv.rect(10, 26, 12, 27, c("white", 6))
    cv.hline(10, 12, 23, c("steel", 4))
    cv.rect(15, 25, 19, 28, c("green", 3))
    cv.px(16, 26, c("white", 6))
    cv.rect(20, 24, 22, 28, c("blue", 4))
    cv.rect(9, 31, 14, 34, c("white", 5))
    cv.px(11, 32, c("red", 3))
    cv.hline(16, 21, 33, c("glass", 5))
    cv.px(16, 33, c("blue", 4))

    # Jagged Remaining Broken Glass Shards in upper-left & lower-right corners of left pane
    for gx0, gy0, gx1, gy1 in [
        (8, 17, 16, 18), (8, 18, 13, 19), (8, 19, 11, 20), (8, 20, 9, 23),
        (21, 31, 23, 34), (19, 33, 23, 34),
    ]:
        cv.rect(gx0, gy0, gx1, gy1, c("glass", 4))
    for fx, fy in [(15, 17), (13, 18), (11, 19), (9, 20), (8, 22), (21, 31), (20, 32), (19, 33)]:
        cv.px(fx, fy, c("white", 6))

    # Right Door (x=24..41): Semi-intact glass with a missing jagged lower-right knockout hole (zero X-cross!)
    cv.outline_box(24, 16, 41, 35, c("glass", 2), c("steel", 2))
    cv.hline(25, 40, 22, c("steel", 3))
    cv.hline(25, 40, 28, c("steel", 3))
    # Dimly visible IV bags & antibiotic boxes behind tinted hospital glass
    cv.rect(27, 18, 31, 22, c("glass", 4))
    cv.rect(33, 19, 38, 22, c("green", 3))
    cv.rect(26, 24, 31, 28, c("blue", 3))
    cv.rect(33, 24, 38, 28, c("red", 3))
    cv.rect(27, 30, 32, 34, c("coolwhite", 4))
    # Soft parallel diagonal glass reflection on upper left of right pane
    for d in range(6):
        cv.px(26 + d, 17 + d, c("glass", 5))
        if d < 4:
            cv.px(29 + d, 17 + d, c("glass", 4))
    # Jagged dark broken hole knocked into lower-right of right pane (x=33..39, y=29..34)
    cv.rect(34, 30, 40, 34, c("ink", 0))
    cv.rect(36, 29, 40, 30, c("ink", 0))
    # Crisp jagged glass fracture rim around the hole + bright exposed red ampoule inside
    for fx, fy in [(35, 29), (34, 30), (33, 31), (33, 32), (34, 33)]:
        cv.px(fx, fy, c("glass", 6))
    cv.px(35, 28, c("glass", 5))
    cv.px(34, 27, c("glass", 5))  # single upward crack line
    cv.rect(36, 31, 38, 34, c("red", 4))
    cv.px(36, 30, c("white", 6))

    # --- Lower Locked Steel Drawers/Doors (y=35..43) ---
    cv.outline_box(7, 36, 24, 42, c("coolwhite", 3), c("steel", 2), hi=c("white", 5))
    cv.outline_box(24, 36, 41, 42, c("coolwhite", 3), c("steel", 2), hi=c("white", 5))
    cv.hline(13, 18, 39, c("steel", 1))
    cv.hline(30, 35, 39, c("steel", 1))
    cv.rect(35, 37, 39, 40, c("red", 3))
    cv.px(37, 38, c("white", 6))

    # Short steel legs & floor contact shadow + scattered glass shards
    cv.rect(6, 44, 9, 46, c("steel", 1))
    cv.rect(39, 44, 42, 46, c("steel", 1))
    cv.drop_shadow(6, 45, 45, 48, c("asphalt", 0))
    cv.drop_shadow(43, 6, 45, 46, c("asphalt", 0))
    for sx, sy, col in [
        (10, 45, c("glass", 6)), (11, 45, c("white", 6)),
        (14, 46, c("glass", 5)), (15, 45, c("white", 6)), (16, 46, c("glass", 6)),
        (19, 45, c("glass", 5)), (35, 45, c("glass", 6)), (37, 46, c("white", 6)),
    ]:
        cv.px(sx, sy, col)
    cv.rect(12, 46, 14, 47, c("blue", 4))
    return cv


# ---------------------------------------------------------------------------
# 8. oz-in-gurney-iv-stand (low_furniture, 3x2 = 48x32)
# ---------------------------------------------------------------------------

def build_gurney_iv_stand() -> Canvas:
    cv = Canvas(3, 2)  # 48x32

    # --- 1) Rolling Chrome IV Drip Stand behind gurney/wheelchair (x=26..34, y=1..27) ---
    cv.hline(26, 34, 25, c("steel", 2))
    cv.px(26, 26, c("asphalt", 0))
    cv.px(33, 26, c("asphalt", 0))
    cv.vline(29, 2, 25, c("steel", 5))
    cv.vline(30, 2, 25, c("steel", 2))
    cv.hline(26, 34, 2, c("steel", 5))
    cv.px(26, 3, c("steel", 4))
    cv.px(33, 3, c("steel", 4))
    cv.rect(25, 4, 28, 9, c("glass", 5))
    cv.rect(26, 5, 27, 7, c("white", 6))
    cv.rect(31, 4, 34, 8, c("red", 3))
    cv.px(32, 5, c("red", 4))
    for lx, ly in [(26, 9), (26, 10), (25, 11), (24, 12), (23, 13)]:
        cv.px(lx, ly, c("glass", 6))

    # --- 2) Corridor Hospital Gurney / Stretcher (이송 침대, x=2..29, y=9..29) ---
    cv.hline(4, 27, 25, c("steel", 3))
    for d in range(8):
        cv.px(8 + d * 2, 20 + (d * 5) // 8, c("steel", 4))
        cv.px(8 + d * 2, 25 - (d * 5) // 8, c("steel", 2))
    for wx in (4, 11, 20, 26):
        cv.rect(wx, 26, wx + 3, 29, c("asphalt", 0))
        cv.px(wx + 1, 27, c("steel", 4))
        cv.px(wx, 26, c("red", 3))

    cv.outline_box(2, 11, 29, 20, c("tile", 4), c("steel", 1), hi=c("tile", 6))
    cv.outline_box(4, 9, 10, 16, c("white", 5), c("coolwhite", 1), hi=c("white", 6))
    cv.rect(11, 12, 26, 19, c("coolwhite", 4))
    cv.rect(13, 13, 23, 18, c("coolwhite", 5))
    cv.rect(15, 18, 22, 23, c("coolwhite", 3))
    cv.rect(16, 14, 19, 17, c("maple", 2))
    cv.px(17, 15, c("maple", 1))
    cv.hline(5, 26, 17, c("steel", 6))
    for rx in (6, 13, 25):
        cv.vline(rx, 17, 20, c("steel", 4))

    # --- 3) Abandoned Folding Wheelchair on Right (휠체어, x=32..46, y=9..30) ---
    cv.hline(43, 46, 9, c("kuro", 2))
    cv.outline_box(37, 10, 45, 19, c("navy", 1), c("ink", 0), hi=c("navy", 3))
    cv.outline_box(33, 16, 43, 21, c("navy", 2), c("ink", 0), hi=c("navy", 4))
    cv.hline(34, 43, 14, c("steel", 5))
    cv.vline(34, 14, 26, c("steel", 4))
    cv.rect(31, 25, 35, 27, c("kuro", 2))

    for y in range(18, 30):
        for x in range(36, 46):
            d2 = ((x - 40.5) / 4.8) ** 2 + ((y - 23.5) / 5.3) ** 2
            if 0.68 <= d2 <= 1.08:
                cv.px(x, y, c("asphalt", 0))
            elif 0.45 <= d2 < 0.68:
                cv.px(x, y, c("steel", 5))
    cv.hline(38, 44, 23, c("steel", 4))
    cv.vline(40, 20, 28, c("steel", 4))
    cv.rect(40, 23, 42, 25, c("steel", 6))
    cv.rect(33, 27, 36, 30, c("asphalt", 0))
    cv.px(34, 28, c("steel", 4))

    cv.drop_shadow(3, 28, 46, 31, c("asphalt", 0))
    return cv


# ---------------------------------------------------------------------------
# 9. oz-in-morgue-coolers (tall_furniture, 4x3 = 64x48)
# ---------------------------------------------------------------------------

def build_morgue_coolers() -> Canvas:
    cv = Canvas(4, 3)  # 64x48

    # 3/4 Brushed Stainless-Steel Insulated Top Plane (x=3..61, y=3..12)
    cv.outline_box(3, 3, 61, 12, c("steel", 4), c("steel", 0), hi=c("steel", 6), sh=c("steel", 2))
    cv.vline(22, 4, 11, c("steel", 2))
    cv.vline(41, 4, 11, c("steel", 2))

    # Rooftop Refrigeration Compressor Unit + frosted copper coolant pipe
    cv.outline_box(7, 1, 23, 9, c("steel", 2), c("steel", 0), hi=c("steel", 5))
    for ly in (3, 5, 7):
        cv.hline(9, 17, ly, c("asphalt", 0))
    cv.rect(18, 3, 21, 7, c("steel", 3))
    cv.hline(23, 30, 6, c("cha", 4))
    cv.hline(24, 29, 5, c("glass", 6))
    cv.rect(46, 5, 53, 9, c("cedar", 4))
    cv.rect(47, 5, 52, 8, c("white", 5))

    # Main Stainless Steel Cooler Bank Facade (x=3..61, y=12..44)
    cv.outline_box(3, 12, 61, 44, c("steel", 3), c("steel", 0))
    cv.rect(4, 12, 60, 16, c("steel", 2))
    cv.rect(27, 12, 37, 15, c("ink", 0))
    cv.hline(29, 32, 13, c("red", 4))
    cv.px(34, 13, c("green", 4))

    chambers = [
        (5, 16, 22, 29, False),
        (23, 16, 40, 29, False),
        (41, 16, 59, 29, False),
        (5, 30, 22, 43, False),
        (23, 30, 40, 43, True),
        (41, 30, 59, 43, False),
    ]

    for x0, y0, x1, y1, is_open in chambers:
        if not is_open:
            cv.outline_box(x0, y0, x1, y1, c("steel", 4), c("asphalt", 1), hi=c("steel", 6), sh=c("steel", 2))
            for d in range(5):
                cv.px(x0 + 3 + d, y0 + 2 + d, c("steel", 5))
                cv.px(x0 + 4 + d, y0 + 2 + d, c("steel", 6))
            mx = (x0 + x1) // 2
            cv.rect(mx - 3, y0 + 2, mx + 3, y0 + 5, c("kuro", 1))
            cv.hline(mx - 2, mx + 2, y0 + 3, c("white", 5))
            cv.rect(x0 + 1, y0 + 2, x0 + 2, y0 + 5, c("steel", 2))
            cv.rect(x0 + 1, y1 - 5, x0 + 2, y1 - 2, c("steel", 2))
            cv.rect(x1 - 5, (y0 + y1) // 2 - 1, x1 - 1, (y0 + y1) // 2 + 2, c("steel", 6))
            cv.hline(x1 - 5, x1 - 1, (y0 + y1) // 2 + 1, c("steel", 1))
        else:
            cv.outline_box(x0, y0, x1, y1, c("ink", 0), c("asphalt", 0))
            cv.rect(x0 + 1, y0 + 1, x1 - 1, y0 + 6, c("glass", 1))
            cv.hline(x0 + 2, x1 - 2, y0 + 2, c("glass", 3))

    # Shaman Talisman (봉인 부적) slapped across Chamber #3's latch
    draw_talisman(cv, 54, 19, 5, 8, tilted=0)

    # Open Hinged Vault Door of Chamber #5 swung out to the left (x=16..24, y=29..45)
    cv.outline_box(16, 29, 24, 45, c("steel", 5), c("steel", 1), hi=c("steel", 6))
    cv.vline(23, 30, 44, c("asphalt", 1))
    cv.rect(17, 36, 20, 38, c("steel", 2))

    # Sliding Stainless Cadaver Tray jutting forward in 3/4 from Chamber #5 (x=24..41, y=33..47)
    cv.outline_box(24, 34, 41, 47, c("steel", 3), c("steel", 0), hi=c("steel", 5))
    cv.vline(25, 34, 46, c("steel", 5))  # left telescopic tray lip
    cv.vline(39, 34, 46, c("steel", 2))  # right tray lip
    cv.hline(29, 36, 46, c("steel", 6))  # front tray pull bar

    # Sculpted 3D Shrouded Body Contour under sheet + kraft paper toe-tag!
    cv.rect(26, 32, 39, 44, c("coolwhite", 2))
    # Torso ridge
    cv.rect(28, 32, 37, 39, c("coolwhite", 4))
    cv.rect(29, 33, 35, 38, c("white", 5))
    cv.hline(30, 34, 33, c("white", 6))
    # Valley fold between knees & feet
    cv.hline(27, 38, 39, c("coolwhite", 2))
    # Two distinct upturned shrouded feet mounds at front (x=28..31 & x=34..37, y=39..44)
    cv.rect(28, 39, 31, 44, c("coolwhite", 4))
    cv.vline(29, 39, 43, c("white", 6))
    cv.rect(34, 39, 37, 44, c("coolwhite", 4))
    cv.vline(35, 39, 43, c("white", 5))
    # Kraft toe-tag hanging on red string from left foot
    cv.px(30, 43, c("red", 3))
    cv.rect(29, 44, 32, 46, c("cream", 5))
    cv.px(30, 45, c("red", 3))
    # Cold mist wisps spilling onto floor around open tray
    for fx, fy in [(22, 45), (23, 46), (41, 45), (42, 46), (43, 45)]:
        cv.px(fx, fy, c("glass", 6))

    cv.drop_shadow(4, 44, 62, 47, c("asphalt", 0))
    cv.drop_shadow(61, 6, 63, 45, c("asphalt", 0))
    return cv


# ---------------------------------------------------------------------------
# 10. oz-in-shelter-pop-tent (structure, 3x3 = 48x48)
# ---------------------------------------------------------------------------

def build_shelter_pop_tent() -> Canvas:
    cv = Canvas(3, 3)  # 48x48

    # Cardboard insulation mat laid under tent on cold subway tile floor (x=2..45, y=36..46)
    cv.outline_box(2, 36, 46, 46, c("cedar", 3), c("wood", 1), hi=c("cedar", 4))
    cv.vline(24, 37, 45, c("wood", 2))

    # --- Blue Municipal Disaster-Relief Dome Pop-Up Tent (x=4..41, y=4..42) ---
    cx, top_y, bot_y = 22.5, 5, 41
    for y in range(top_y, bot_y + 1):
        t = (y - top_y) / (bot_y - top_y)
        if t < 0.38:
            u = (0.38 - t) / 0.38
            half_w = int(18.5 * (1.0 - 0.42 * (u ** 1.8)))
        elif t > 0.88:
            u = (t - 0.88) / 0.12
            half_w = int(18.5 * (1.0 - 0.10 * u))
        else:
            half_w = 18
        x0, x1 = int(cx - half_w), int(cx + half_w) + 1
        # Curved 3/4 canopy roof-cap seam around y=15..16 (distinguishing top dome plane from front/side walls!)
        seam_y = 15 + (abs(x0 - 22) // 9)
        for x in range(x0, x1):
            local_seam = 16 - ((abs(x - int(cx))) // 7)
            if x == x0 or x == x1 - 1 or y == top_y or y == bot_y:
                col = c("navy", 0)
            elif y == local_seam:
                col = c("navy", 2)  # crisp 3/4 canopy rain-fly seam!
            elif y == local_seam - 1 and x < cx + 8:
                col = c("blue", 5)  # sunlit rain-fly lip highlight
            elif y < local_seam:
                col = c("blue", 5 if x < cx + 2 else 4)  # bright 3/4 top canopy plane
            else:
                col = c("blue", 3 if x < cx - 3 else (2 if x < cx + 9 else 1))
            cv.px(x, y, col)

    # Crossed fiberglass arch poles (X-arch across dome top + down to corners)
    for step in range(31):
        px_l = 7 + step
        px_r = 37 - step
        norm = (step - 15) / 15.0
        py = int(5 + 19 * (norm ** 2))
        cv.px(px_l, py, c("kuro", 1))
        cv.px(px_l, py + 1, c("steel", 4))
        cv.px(px_r, py, c("kuro", 1))
        cv.px(px_r, py + 1, c("steel", 4))
    cv.rect(21, 4, 24, 7, c("kuro", 2))
    cv.px(22, 5, c("orange", 4))

    # Korean Civil Defense / Disaster Relief Patch (`재난구호`, x=8..16, y=18..23)
    cv.outline_box(8, 18, 16, 23, c("white", 5), c("blue", 1))
    cv.rect(9, 19, 11, 22, c("orange", 4))
    cv.hline(12, 15, 19, c("blue", 3))
    cv.hline(12, 15, 21, c("red", 3))

    # --- Rolled-Open Arched Front Tent Doorway (x=14..32, y=21..41) ---
    for y in range(21, 41):
        dy = max(0, 25 - y)
        inset = dy // 2
        ix0, ix1 = 15 + inset, 31 - inset
        for x in range(ix0, ix1):
            cv.px(x, y, c("asphalt", 1) if y < 30 else c("teal", 2))
        cv.px(ix0 - 1, y, c("blue", 5))
        cv.px(ix0 - 2, y, c("blue", 2))
        cv.px(ix1, y, c("blue", 4))
        cv.px(ix1 + 1, y, c("navy", 1))

    # Warm Quilted Orange Sleeping Bag + White Pillow inside open tent
    cv.rect(19, 27, 27, 30, c("white", 5))
    cv.hline(20, 26, 27, c("white", 6))
    cv.outline_box(17, 30, 29, 41, c("orange", 3), c("orange", 0), hi=c("orange", 5))
    for qy in (33, 36, 39):
        cv.hline(18, 28, qy, c("orange", 1))
        cv.hline(18, 25, qy - 1, c("orange", 4))

    # Sandbag corner weight on left (since indoor subway floor cannot take tent stakes!) + sneakers
    cv.outline_box(3, 38, 8, 42, c("straw", 3), c("straw", 0), hi=c("straw", 4))
    cv.rect(8, 41, 11, 44, c("red", 3))
    cv.hline(8, 11, 43, c("white", 6))
    cv.rect(11, 42, 14, 45, c("blue", 3))
    cv.hline(11, 14, 44, c("white", 6))

    # Glowing Emergency LED Camping Lantern outside right of entrance (x=36..43, y=33..44)
    cv.hline(38, 41, 33, c("steel", 4))
    cv.rect(37, 34, 42, 36, c("kuro", 1))
    cv.rect(37, 36, 42, 41, c("yellow", 5))
    cv.rect(38, 37, 41, 40, c("white", 6))
    cv.rect(36, 41, 43, 44, c("red", 3))
    cv.hline(36, 43, 43, c("red", 1))
    cv.hline(35, 44, 44, c("yellow", 4))
    cv.px(35, 39, c("yellow", 4))
    cv.px(43, 39, c("yellow", 4))

    cv.drop_shadow(3, 45, 47, 48, c("asphalt", 0))
    return cv


# ---------------------------------------------------------------------------
# 11. oz-in-survivor-radio-map (low_furniture, 4x2 = 64x32)
# ---------------------------------------------------------------------------

def build_survivor_radio_map() -> Canvas:
    cv = Canvas(4, 2)  # 64x32

    cv.outline_box(11, 21, 23, 29, c("cedar", 3), c("wood", 0), hi=c("cedar", 4))
    cv.hline(13, 21, 24, c("red", 3))
    cv.outline_box(27, 22, 36, 29, c("moss", 2), c("ink", 0), hi=c("moss", 3))

    for lx in (5, 56):
        cv.rect(lx, 19, lx + 3, 29, c("steel", 2))
        cv.vline(lx, 19, 29, c("steel", 4))
        cv.vline(lx + 2, 19, 29, c("steel", 0))
    cv.vline(10, 20, 27, c("steel", 1))
    cv.vline(53, 20, 27, c("steel", 1))

    # 3/4 Folding Situation-Room Tabletop (x=3..61, y=5..20)
    cv.outline_box(3, 5, 61, 20, c("concrete", 4), c("steel", 0), hi=c("concrete", 6), sh=c("steel", 2))
    cv.rect(4, 6, 60, 18, c("concrete", 4))
    cv.hline(3, 61, 19, c("steel", 3))
    cv.vline(32, 6, 19, c("concrete", 3))

    # Unrolled Seoul / Urban Quarantine Zone Map (x=7..37, y=6..18)
    cv.outline_box(7, 6, 37, 18, c("cream", 5), c("cream", 1), hi=c("white", 6))
    cv.rect(8, 7, 36, 17, c("cream", 5))
    cv.rect(14, 7, 19, 10, c("moss", 4))
    cv.rect(28, 14, 33, 17, c("moss", 4))
    for gx in (12, 18, 24, 30):
        cv.vline(gx, 7, 17, c("cream", 3))
    cv.hline(8, 36, 10, c("cream", 3))
    han_river = [
        (8, 13), (9, 13), (10, 12), (11, 12), (12, 12), (13, 13), (14, 13),
        (15, 14), (16, 14), (17, 13), (18, 13), (19, 12), (20, 12), (21, 12),
        (22, 13), (23, 13), (24, 14), (25, 13), (26, 12), (27, 12), (28, 12),
        (29, 13), (30, 13), (31, 13), (32, 12), (33, 12), (34, 11), (35, 11),
    ]
    for rx, ry in han_river:
        cv.px(rx, ry, c("blue", 4))
        cv.px(rx, ry + 1, c("blue", 3))
    for qx, qy in [(16, 9), (24, 10), (20, 15), (32, 9)]:
        cv.rect(qx - 1, qy - 1, qx + 2, qy + 2, c("red", 3))
        cv.px(qx, qy, c("yellow", 5))
    cv.rect(8, 7, 11, 9, c("yellow", 5))
    cv.rect(34, 15, 36, 17, c("yellow", 4))

    # Survivor Field Transceiver Radio + 12V Car Battery
    cv.vline(46, 1, 7, c("steel", 6))
    cv.px(46, 0, c("red", 4))
    cv.outline_box(39, 5, 49, 14, c("moss", 2), c("ink", 0), hi=c("moss", 4))
    cv.rect(40, 8, 48, 13, c("kuro", 2))
    cv.rect(41, 9, 45, 11, c("green", 4))
    cv.px(42, 10, c("green", 5))
    cv.px(46, 9, c("yellow", 4))
    cv.px(46, 11, c("red", 4))
    cv.rect(38, 14, 41, 18, c("kuro", 1))
    cv.px(39, 15, c("green", 4))
    cv.vline(39, 12, 14, c("kuro", 2))
    cv.hline(42, 46, 15, c("kuro", 1))

    cv.outline_box(50, 7, 59, 16, c("navy", 1), c("ink", 0), hi=c("navy", 3))
    cv.hline(51, 58, 9, c("kuro", 3))
    cv.rect(51, 7, 53, 9, c("red", 4))
    cv.rect(56, 7, 58, 9, c("blue", 4))
    cv.hline(49, 52, 8, c("red", 3))
    cv.hline(49, 56, 12, c("kuro", 1))
    cv.rect(52, 11, 57, 14, c("white", 5))
    cv.px(54, 12, c("yellow", 4))

    cv.drop_shadow(4, 28, 61, 31, c("asphalt", 0))
    return cv


# ---------------------------------------------------------------------------
# 12. oz-in-supply-water-stack (container, 3x2 = 48x32)
# ---------------------------------------------------------------------------

def draw_water_sixpack(cv: Canvas, x0: int, y0: int) -> None:
    """Draw a 3x2 shrink-wrapped pack of 2L Korean bottled water (`15x11` px) in 3/4 view."""
    cv.outline_box(x0, y0 + 2, x0 + 15, y0 + 11, c("glass", 4), c("tile", 1), hi=c("glass", 6))
    cv.hline(x0 + 1, x0 + 14, y0 + 6, c("blue", 4))
    cv.hline(x0 + 1, x0 + 14, y0 + 7, c("white", 6))
    cv.px(x0 + 4, y0 + 7, c("pink", 3))
    cv.px(x0 + 10, y0 + 7, c("pink", 3))
    for row in range(2):
        by = y0 + row * 3
        for col in range(3):
            bx = x0 + 1 + col * 4 + (1 if row == 0 else 0)
            cv.rect(bx, by + 1, bx + 3, by + 4, c("glass", 5))
            cv.px(bx, by + 2, c("white", 6))
            cv.rect(bx + 1, by, bx + 3, by + 2, c("blue", 4))
            cv.px(bx + 1, by, c("blue", 5))


def build_supply_water_stack() -> Canvas:
    cv = Canvas(3, 2)  # 48x32

    cv.outline_box(2, 23, 45, 29, c("wood", 4), c("darkwood", 0), hi=c("cedar", 5), sh=c("wood", 2))
    for sy in (25, 27):
        cv.hline(3, 44, sy, c("wood", 3))
    for gx in (8, 21, 35):
        cv.rect(gx, 27, gx + 5, 29, c("ink", 0))

    draw_water_sixpack(cv, 4, 14)
    draw_water_sixpack(cv, 6, 5)

    cv.outline_box(21, 13, 44, 24, c("cedar", 4), c("wood", 1), hi=c("cedar", 5), sh=c("cedar", 2))
    cv.rect(22, 16, 43, 21, c("red", 3))
    cv.hline(22, 43, 16, c("yellow", 4))
    cv.rect(25, 17, 33, 20, c("white", 6))
    cv.px(27, 18, c("ink", 0))
    cv.px(29, 18, c("red", 3))
    cv.px(31, 18, c("ink", 0))

    cv.outline_box(22, 4, 42, 15, c("cedar", 4), c("wood", 1), hi=c("cedar", 6))
    cv.rect(23, 5, 41, 8, c("cedar", 5))
    cv.hline(23, 41, 6, c("cream", 4))
    cv.rect(23, 9, 41, 13, c("red", 2))
    cv.rect(26, 10, 32, 12, c("yellow", 5))

    for cx_r in (34, 38):
        cv.rect(cx_r, 2, cx_r + 3, 6, c("red", 3))
        cv.hline(cx_r, cx_r + 3, 1, c("white", 6))
        cv.hline(cx_r, cx_r + 3, 4, c("white", 5))

    cv.outline_box(25, 18, 38, 27, c("kuro", 2), c("ink", 0), hi=c("kuro", 4))
    cv.rect(26, 19, 34, 24, c("kuro", 1))
    cv.rect(28, 20, 32, 23, c("steel", 5))
    cv.rect(29, 21, 31, 22, c("yellow", 4))
    cv.px(27, 19, c("steel", 6))
    cv.px(32, 19, c("steel", 6))
    cv.px(27, 23, c("steel", 6))
    cv.px(32, 23, c("steel", 6))
    cv.rect(34, 19, 37, 24, c("kuro", 3))
    cv.px(35, 25, c("white", 5))
    cv.px(28, 25, c("red", 4))

    for bx, by in [(39, 17), (41, 18), (43, 17)]:
        cv.rect(bx, by + 2, bx + 2, by + 9, c("steel", 5))
        cv.hline(bx, bx + 2, by + 4, c("orange", 4))
        cv.hline(bx, bx + 2, by + 5, c("red", 3))
        cv.rect(bx, by, bx + 2, by + 2, c("red", 3))

    cv.drop_shadow(3, 28, 46, 31, c("asphalt", 0))
    return cv


# ---------------------------------------------------------------------------
# Preview sheet builder (/tmp/preview_w20.png at 3x) & Main Entrypoint
# ---------------------------------------------------------------------------

def render_preview_3x(items: list[dict], out_path: Path) -> None:
    scale = 3
    cols = 4
    rows = (len(items) + cols - 1) // cols
    cell_w, cell_h = 264, 188
    pad = 16
    sheet_w = pad * 2 + cols * cell_w
    sheet_h = pad * 2 + rows * cell_h
    im = Image.new("RGBA", (sheet_w, sheet_h), (28, 26, 40, 255))
    dr = ImageDraw.Draw(im)

    for idx, it in enumerate(items):
        gx = idx % cols
        gy = idx // cols
        x0 = pad + gx * cell_w
        y0 = pad + gy * cell_h
        dr.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5], fill=(42, 40, 56, 255), outline=(76, 74, 96, 255))

        cv: Canvas = it["canvas"]
        up = cv.im.resize((cv.w * scale, cv.h * scale), Image.NEAREST)
        px_x = x0 + (cell_w - up.width) // 2
        px_y = y0 + 14 + (144 - up.height) // 2
        for cy in range(0, up.height, 6):
            for cx_i in range(0, up.width, 6):
                chk = (56, 54, 72, 255) if ((cx_i // 6 + cy // 6) % 2 == 0) else (48, 46, 64, 255)
                dr.rectangle([px_x + cx_i, px_y + cy, px_x + min(up.width, cx_i + 6) - 1, px_y + min(up.height, cy + 6) - 1], fill=chk)
        im.alpha_composite(up, (px_x, px_y))
        label = f"{it['id']} ({it['w']}x{it['h']})"
        dr.text((x0 + 12, y0 + cell_h - 22), label, fill=(228, 224, 232, 255))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    im.save(out_path, format="PNG")
    print(f"[w20] Saved 3x preview -> {out_path} ({sheet_w}x{sheet_h})")


def main() -> None:
    items = [
        {
            "id": "oz-in-wall-hospital",
            "name": "폐병원 실내 벽체",
            "type": "structure",
            "w": 4,
            "h": 3,
            "tags": ["occult-zombie", "indoor", "hospital", "wall", "talisman", "exit-sign"],
            "description": "벗겨진 민트/백색 페인트와 부적·비상구 유도등이 붙은 폐병원 실내 벽체",
            "canvas": build_wall_hospital(),
        },
        {
            "id": "oz-in-wall-shrine",
            "name": "신당 실내 벽체",
            "type": "structure",
            "w": 4,
            "h": 3,
            "tags": ["occult-zombie", "indoor", "shrine", "shaman", "wall", "taenghwa", "obangsaek"],
            "description": "오방색 비단 휘장과 십장생/신장 탱화가 걸린 신당 실내 벽체",
            "canvas": build_wall_shrine(),
        },
        {
            "id": "oz-in-shaman-main-altar",
            "name": "신당 본제단",
            "type": "tall_furniture",
            "w": 5,
            "h": 3,
            "tags": ["occult-zombie", "indoor", "shrine", "shaman", "altar", "screen", "incense"],
            "description": "화려한 무속 신장도 병풍 앞 촛대·놋그릇 공양물·청동 향로가 차려진 신당 본제단",
            "canvas": build_shaman_main_altar(),
        },
        {
            "id": "oz-in-talisman-desk",
            "name": "부적 작화상",
            "type": "low_furniture",
            "w": 3,
            "h": 2,
            "tags": ["occult-zombie", "indoor", "shrine", "shaman", "desk", "talisman", "ritual"],
            "description": "황색 부적 종이·붉은 경면주사 벼루·신칼·무당 방울이 놓인 부적 작화상",
            "canvas": build_talisman_desk(),
        },
        {
            "id": "oz-in-cursed-jar-cabinet",
            "name": "퇴마 봉인 수납장",
            "type": "tall_furniture",
            "w": 3,
            "h": 3,
            "tags": ["occult-zombie", "indoor", "shrine", "exorcism", "cabinet", "onggi", "effigy"],
            "description": "금줄 감긴 봉인 옹기 단지와 짚인형·고서적이 든 퇴마 수납장",
            "canvas": build_cursed_jar_cabinet(),
        },
        {
            "id": "oz-in-operating-table-light",
            "name": "폐병원 수술대와 무영등",
            "type": "low_furniture",
            "w": 4,
            "h": 3,
            "tags": ["occult-zombie", "indoor", "hospital", "surgery", "operating-table", "surgical-light"],
            "description": "기울어진 무영등 아래 녹슨 수술 도구 트레이와 폐병원 수술대",
            "canvas": build_operating_table_light(),
        },
        {
            "id": "oz-in-broken-med-cabinet",
            "name": "깨진 약품 철제 캐비닛",
            "type": "tall_furniture",
            "w": 3,
            "h": 3,
            "tags": ["occult-zombie", "indoor", "hospital", "cabinet", "medicine", "vaccine", "broken-glass"],
            "description": "유리창이 반쯤 깨진 백신·항생제 약품 철제 캐비닛",
            "canvas": build_broken_med_cabinet(),
        },
        {
            "id": "oz-in-gurney-iv-stand",
            "name": "방치된 이송 침대와 링거·휠체어",
            "type": "low_furniture",
            "w": 3,
            "h": 2,
            "tags": ["occult-zombie", "indoor", "hospital", "gurney", "stretcher", "iv-stand", "wheelchair"],
            "description": "복도에 방치된 병원 이송 침대(스트레처)와 링거 거치대·휠체어",
            "canvas": build_gurney_iv_stand(),
        },
        {
            "id": "oz-in-morgue-coolers",
            "name": "영안실 안치 냉장고",
            "type": "tall_furniture",
            "w": 4,
            "h": 3,
            "tags": ["occult-zombie", "indoor", "hospital", "morgue", "cooler", "stainless"],
            "description": "한 칸이 살짝 열린 스테인리스 영안실 안치 냉장고 벽장",
            "canvas": build_morgue_coolers(),
        },
        {
            "id": "oz-in-shelter-pop-tent",
            "name": "지하철 재난 구호 텐트",
            "type": "structure",
            "w": 3,
            "h": 3,
            "tags": ["occult-zombie", "indoor", "subway", "shelter", "tent", "relief", "lantern"],
            "description": "지하철 대피소 바닥의 파란 재난 구호 텐트와 침낭·랜턴",
            "canvas": build_shelter_pop_tent(),
        },
        {
            "id": "oz-in-survivor-radio-map",
            "name": "생존자 상황실 무전 테이블",
            "type": "low_furniture",
            "w": 4,
            "h": 2,
            "tags": ["occult-zombie", "indoor", "subway", "shelter", "table", "map", "radio", "battery"],
            "description": "서울/도심 격리 구역 지도와 무전기·배터리가 놓인 생존자 상황실 테이블",
            "canvas": build_survivor_radio_map(),
        },
        {
            "id": "oz-in-supply-water-stack",
            "name": "생수·컵라면 비축 더미",
            "type": "container",
            "w": 3,
            "h": 2,
            "tags": ["occult-zombie", "indoor", "subway", "shelter", "supplies", "water", "ramen", "stove"],
            "description": "생수 묶음·컵라면 박스·휴대용 가스버너 비축 더미",
            "canvas": build_supply_water_stack(),
        },
    ]

    verify_and_publish("w20", "occult-zombie", items)
    render_preview_3x(items, Path("/tmp/preview_w20.png"))


if __name__ == "__main__":
    main()
