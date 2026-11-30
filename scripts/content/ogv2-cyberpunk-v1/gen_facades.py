#!/usr/bin/env python3
"""Track 3: 20 Cyberpunk Windows, Glowing 1F Storefront Bays, Doors, Disciplined Neon Signs & 3/4 Rooftop Addons.

Outputs into tiledata/cyberpunk-ogv2-v1/modular/:
  Windows (4):
    1. cp-v1-win-corp-ribbon.png (16x32)
    2. cp-v1-win-kowloon-cage.png (16x32)
    3. cp-v1-win-holo-roundel.png (32x32)
    4. cp-v1-win-vent-casement.png (16x16)
  Storefront Bays (4):
    5. cp-v1-bay-ripperdoc.png (32x32)
    6. cp-v1-bay-ramen-bar.png (32x32)
    7. cp-v1-bay-cyber-tech.png (32x32)
    8. cp-v1-bay-konbini.png (32x32)
  Doors (4):
    9. cp-v1-door-corp-sliding.png (32x32)
   10. cp-v1-door-club-neon.png (32x32)
   11. cp-v1-door-alley-shutter.png (16x32)
   12. cp-v1-door-atrium-glass.png (32x32)
  Signs & Rooftop/Wall Addons (8):
   13. cp-v1-sign-fascia-cyan.png (32x16)
   14. cp-v1-sign-fascia-pink.png (32x16)
   15. cp-v1-sign-blade-vertical.png (16x32)
   16. cp-v1-wall-ac-cluster.png (16x16)
   17. cp-v1-roof-hvac-chiller.png (32x32)
   18. cp-v1-roof-water-tank.png (16x32)
   19. cp-v1-roof-holo-antenna.png (16x32)
   20. cp-v1-roof-billboard-frame.png (32x32)
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from common import Canvas, R, RGBA, save_png  # noqa: E402


def _draw_steel_threshold(cv: Canvas, x0: int, x1: int, y0: int = 29, neon_c: RGBA | None = None) -> None:
    """Grounded 3/4 steel/granite threshold step across [x0..x1], y0..y0+2."""
    cv.set(x0, y0, R("kuro", 0))
    cv.set(x1, y0, R("kuro", 0))
    for x in range(x0 + 1, x1):
        cv.set(x, y0, R("steel", 5 if x < (x0 + x1) // 2 else 4))
    cv.set(x0, y0 + 1, R("kuro", 0))
    cv.set(x1, y0 + 1, R("kuro", 0))
    for x in range(x0 + 1, x1):
        if neon_c is not None and (x - x0) % 3 != 0:
            cv.set(x, y0 + 1, neon_c)
        else:
            cv.set(x, y0 + 1, R("steel", 3 if x < (x0 + x1) // 2 else 2))
    for x in range(x0, x1 + 1):
        cv.set(x, y0 + 2, R("kuro", 0))


# =============================================================================
# 1. cp-v1-win-corp-ribbon.png (16x32) — y=4..23, x=2..13 (clears plinth & eave!)
# =============================================================================
def gen_win_corp_ribbon() -> Canvas:
    cv = Canvas(16, 32)
    # 3/4 projecting brushed-steel header lintel (y=4..6, x=2..13)
    cv.stroke_rect(2, 4, 12, 3, R("kuro", 0))
    for x in range(3, 13):
        cv.set(x, 4, R("steel", 5 if x < 9 else 4))
        cv.set(x, 5, R("steel", 3 if x < 9 else 2))
        cv.set(x, 6, R("kuro", 1))

    # Window frame (x=3..12, y=7..21)
    cv.fill_rect(3, 7, 10, 15, R("kuro", 1))
    cv.vline(3, 7, 21, R("kuro", 0))
    cv.vline(12, 7, 21, R("kuro", 0))
    cv.vline(7, 7, 21, R("steel", 3))
    cv.vline(8, 7, 21, R("kuro", 1))
    cv.hline(4, 11, 13, R("steel", 2))

    # Left & right illuminated night-office panes (x=4..6 and x=9..11)
    for px0, px1 in ((4, 6), (9, 11)):
        for y in range(7, 21):
            if y == 13:
                continue
            for x in range(px0, px1 + 1):
                if y == 7:
                    c = R("glass", 2)
                elif y in (8, 9, 10):
                    # Cool cyan ceiling fluorescent bands
                    c = R("glass", 5 if (y == 9 and x == px0 + 1) else 4)
                elif y in (11, 12):
                    c = R("teal", 3) if x < px1 else R("glass", 3)
                elif px0 == 9 and y in (16, 17) and x in (9, 10):
                    # Subtle warm desk monitor accent
                    c = R("yellow", 4) if y == 16 else R("orange", 3)
                elif y in (15, 16, 17):
                    c = R("teal", 4 if x == px0 else 3)
                else:
                    c = R("glass", 2)
                cv.set(x, y, c)

    # 3/4 steel sill (y=21..22, x=2..13 — ends at y=22, clearing plinth & fascia signs!)
    cv.set(2, 21, R("kuro", 0))
    cv.set(13, 21, R("kuro", 0))
    for x in range(3, 13):
        cv.set(x, 21, R("steel", 5 if x < 9 else 4))
    cv.set(2, 22, R("kuro", 0))
    cv.set(13, 22, R("kuro", 0))
    for x in range(3, 13):
        cv.set(x, 22, R("kuro", 2 if x < 9 else 1))
    return cv


# =============================================================================
# 2. cp-v1-win-kowloon-cage.png (16x32) — y=4..23, x=2..13 (warm tenement + iron grille!)
# =============================================================================
def gen_win_kowloon_cage() -> Canvas:
    cv = Canvas(16, 32)
    # Concrete/iron lintel hood (y=4..6, x=2..13)
    for x in range(2, 14):
        cv.set(x, 4, R("darkwood", 0) if x in (2, 13) else R("stone", 4 if x < 9 else 3))
        cv.set(x, 5, R("darkwood", 0) if x in (2, 13) else R("cha", 3))
        cv.set(x, 6, R("kuro", 0))

    # Recessed warm tenement window + projecting 3/4 iron security cage (x=2..13, y=7..21)
    for y in range(7, 21):
        cv.set(2, y, R("kuro", 1))
        cv.set(13, y, R("kuro", 0))
        for x in range(3, 13):
            if x in (3, 12):
                cv.set(x, y, R("steel", 2 if x == 3 else 1))
            elif y in (11, 16):
                # Horizontal iron cage bars
                cv.set(x, y, R("steel", 3 if x < 8 else 2))
            elif x in (5, 8, 10):
                # Vertical iron security cage bars
                cv.set(x, y, R("kuro", 2 if y % 2 == 0 else 1))
            else:
                # Warm tungsten apartment glow behind grille
                if y < 10:
                    cv.set(x, y, R("orange", 3))
                elif y < 15:
                    cv.set(x, y, R("yellow", 5 if x < 8 else 4))
                else:
                    cv.set(x, y, R("orange", 4 if x < 8 else 3))

    # Cage bottom tray + concrete sill (y=20..22, x=2..13 — clears plinth & fascia signs!)
    for x in range(2, 14):
        cv.set(x, 20, R("kuro", 0) if x in (2, 13) else R("steel", 4 if x < 9 else 3))
        cv.set(x, 21, R("kuro", 0) if x in (2, 13) else R("stone", 4 if x < 9 else 3))
    for bx in (3, 4, 11, 12):
        cv.set(bx, 22, R("kuro", 1))
    return cv


# =============================================================================
# 3. cp-v1-win-holo-roundel.png (32x32) — y=4..23, x=6..25 (circular cyber-medallion!)
# =============================================================================
def gen_win_holo_roundel() -> Canvas:
    cv = Canvas(32, 32)
    cx, cy = 15.5, 13.5
    for y in range(4, 24):
        for x in range(6, 26):
            dx = x - cx
            dy = y - cy
            r = math.hypot(dx, dy)
            if r > 9.8:
                continue
            if r >= 8.8:
                cv.set(x, y, R("kuro", 0))
            elif r >= 7.2:
                # Brushed titanium bezel ring
                top_l = (dx + dy) < 0
                cv.set(x, y, R("steel", 5 if top_l else 3))
            elif r >= 6.1:
                # Glowing neon outer ring (cyan top-left / magenta bottom-right)
                cv.set(x, y, R("glass", 5) if dy <= 0 else R("pink", 4))
            else:
                adx, ady = abs(dx), abs(dy)
                if adx < 0.6 or ady < 0.6:
                    cv.set(x, y, R("kuro", 1))
                elif r <= 2.1:
                    cv.set(x, y, R("pink", 5) if r <= 1.1 else R("pink", 3))
                elif abs(r - 4.2) < 0.55:
                    cv.set(x, y, R("teal", 4))
                else:
                    cv.set(x, y, R("glass", 3 if dx < 0 else 2))
    return cv


# =============================================================================
# 4. cp-v1-win-vent-casement.png (16x16) — y=5..15, x=2..13 (compact upper casement/louver)
# =============================================================================
def gen_win_vent_casement() -> Canvas:
    cv = Canvas(16, 16)
    for x in range(2, 14):
        cv.set(x, 5, R("kuro", 0) if x in (2, 13) else R("steel", 5 if x < 9 else 4))
        cv.set(x, 6, R("kuro", 0) if x in (2, 13) else R("kuro", 2))
    for y in range(7, 14):
        cv.set(3, y, R("kuro", 0))
        cv.set(12, y, R("kuro", 0))
        cv.set(4, y, R("steel", 3))
        cv.set(11, y, R("steel", 2))
        for x in range(5, 11):
            if x == 8:
                cv.set(x, y, R("kuro", 1))
            elif x < 8:
                # Left glowing cyan casement pane
                cv.set(x, y, R("glass", 5) if y in (8, 9) else R("teal", 3))
            else:
                # Right armored intake louver slats
                cv.set(x, y, R("steel", 3) if y % 2 == 0 else R("kuro", 1))
    for x in range(2, 14):
        cv.set(x, 14, R("kuro", 0) if x in (2, 13) else R("steel", 4 if x < 9 else 3))
    for x in range(3, 13):
        cv.set(x, 15, R("kuro", 1))
    return cv


# =============================================================================
# Shared 3/4 Cyberpunk Storefront Bay Frame (32x32, y=3..31, x=1..30)
# =============================================================================
def _draw_cyber_bay_frame(
    cv: Canvas,
    *,
    hood_top: RGBA,
    hood_mid: RGBA,
    trim_neon: RGBA,
    base_mid: RGBA,
    base_lo: RGBA,
) -> None:
    # 3/4 projecting canopy hood (y=3..8, x=1..30)
    for x in range(2, 30):
        cv.set(x, 3, R("kuro", 0))
        cv.set(x, 4, hood_top if x % 8 != 0 else hood_mid)
    for x in range(1, 31):
        cv.set(x, 5, R("kuro", 0) if x in (1, 30) else hood_top)
        cv.set(x, 6, R("kuro", 0) if x in (1, 30) else hood_mid)
        cv.set(x, 7, R("kuro", 0) if x in (1, 30) else trim_neon)
        cv.set(x, 8, R("kuro", 0))

    # Side brushed-steel mullions (x=1..3 and x=28..30, y=9..23)
    for y in range(9, 24):
        cv.set(1, y, R("kuro", 0))
        cv.set(2, y, R("steel", 4))
        cv.set(3, y, R("kuro", 1))
        cv.set(28, y, R("kuro", 1))
        cv.set(29, y, R("steel", 3))
        cv.set(30, y, R("kuro", 0))

    # Grounded 3/4 stall-riser kickplate (y=24..31, x=1..30)
    for x in range(1, 31):
        cv.set(x, 24, R("kuro", 0) if x in (1, 30) else R("steel", 5 if x < 18 else 4))
        cv.set(x, 25, R("kuro", 1))
    for y in range(26, 31):
        for x in range(1, 31):
            if x in (1, 30):
                cv.set(x, y, R("kuro", 0))
            elif x in (10, 21):
                cv.set(x, y, R("kuro", 1))
            elif y == 28 and x in (5, 6, 25, 26):
                cv.set(x, y, trim_neon)
            else:
                cv.set(x, y, base_mid if y < 29 else base_lo)
    for x in range(1, 31):
        cv.set(x, 31, R("kuro", 0))


# =============================================================================
# 5. cp-v1-bay-ripperdoc.png (32x32) — cyan med-cross & chrome cyber-hand display
# =============================================================================
def gen_bay_ripperdoc() -> Canvas:
    cv = Canvas(32, 32)
    _draw_cyber_bay_frame(
        cv,
        hood_top=R("steel", 5),
        hood_mid=R("steel", 3),
        trim_neon=R("glass", 5),
        base_mid=R("kawara", 3),
        base_lo=R("kawara", 2),
    )
    # Surgical cyan-lit interior window (x=4..27, y=9..23)
    for y in range(9, 24):
        for x in range(4, 28):
            if x == 16:
                cv.set(x, y, R("steel", 2))
            elif y == 9:
                cv.set(x, y, R("glass", 2))
            else:
                cv.set(x, y, R("teal", 2 if y > 18 else 3) if (x + y) % 5 != 0 else R("glass", 4))

    # Left pane (x=5..14): Glowing cyan/white medical cross emblem (x=7..13, y=11..17)
    for y in range(11, 18):
        for x in range(7, 14):
            in_v = 9 <= x <= 11
            in_h = 13 <= y <= 15
            if in_v or in_h:
                cv.set(x, y, R("coolwhite", 5) if (x == 10 and y == 14) else R("glass", 6))
    cv.fill_rect(6, 20, 8, 3, R("steel", 3))

    # Right pane (x=18..26): Articulated chrome cyber-arm/hand on display pedestal + pink bio-vial
    cv.fill_rect(19, 21, 5, 3, R("kuro", 1))
    cv.hline(19, 23, 20, R("steel", 5))
    # Chrome forearm + 3 cyber fingers
    for y in range(15, 20):
        cv.set(20, y, R("coolwhite", 5))
        cv.set(21, y, R("steel", 5))
        cv.set(22, y, R("steel", 3))
    for fx in (19, 21, 23):
        cv.set(fx, 13, R("coolwhite", 5))
        cv.set(fx, 14, R("steel", 4))
    # Pink & Acid Cyber-Lime bio-fluid canisters at x=24..26, y=16..22
    cv.fill_rect(24, 17, 1, 5, R("cyberlime", 5))
    cv.fill_rect(25, 16, 2, 6, R("pink", 5))
    cv.hline(24, 26, 15, R("steel", 4))
    cv.hline(24, 26, 22, R("steel", 3))
    return cv


# =============================================================================
# 6. cp-v1-bay-ramen-bar.png (32x32) — Warm Cedar Counter, Scarlet Awning, Cream Noren & Twin Chochin!
# =============================================================================
def gen_bay_ramen_bar() -> Canvas:
    cv = Canvas(32, 32)
    _draw_cyber_bay_frame(
        cv,
        hood_top=R("red", 5),
        hood_mid=R("maple", 3),
        trim_neon=R("orange", 5),
        base_mid=R("wood", 3),
        base_lo=R("darkwood", 2),
    )
    # Ribbed scarlet-burgundy street-yatai awning stripes on hood (y=4..7)
    for x in range(2, 30):
        rib = (x % 3 == 0)
        cv.set(x, 4, R("maple", 3 if rib else 5))
        cv.set(x, 5, R("red", 3 if rib else 5))
        cv.set(x, 6, R("maple", 2 if rib else 4))

    # Warm golden tungsten noodle-bar interior & cedar counter (x=4..27, y=9..23)
    for y in range(9, 24):
        for x in range(4, 28):
            if y < 15:
                cv.set(x, y, R("yellow", 4))
            elif y < 19:
                cv.set(x, y, R("yellow", 6 if (12 <= x <= 19) else 5))
            elif y in (19, 20):
                cv.set(x, y, R("wood", 6) if y == 19 else R("cedar", 4))
            else:
                cv.set(x, y, R("darkwood", 2))

    # Chef silhouette behind counter (x=15..18, y=15..18)
    cv.hline(15, 18, 15, R("cream", 7))
    cv.hline(15, 18, 16, R("orange", 6))
    cv.fill_rect(15, 17, 4, 2, R("cream", 6))

    # 4 Split Scarlet-Burgundy Noren Flaps with Warm Ivory `ラ ー メ ン` (x=8..23, y=9..14)
    for flap in range(4):
        fx0 = 8 + flap * 4
        cv.fill_rect(fx0, 9, 3, 5, R("red", 4 if flap % 2 == 0 else 3))
        cv.vline(fx0 + 3, 9, 13, R("darkwood", 1))
        cv.hline(fx0, fx0 + 2, 10, R("cream", 7))
        if flap != 1:
            cv.set(fx0 + 1, 12, R("cream", 6))

    # Twin Sculpted Glowing Fiery Orange-Red Chochin Lanterns (left x=4..7, right x=24..27, y=10..17)
    for lx0 in (4, 24):
        cv.hline(lx0 + 1, lx0 + 2, 10, R("ink", 0))
        cv.hline(lx0 + 1, lx0 + 2, 17, R("ink", 0))
        for y in range(11, 17):
            x_a, x_b = (lx0 + 1, lx0 + 2) if y in (11, 16) else (lx0, lx0 + 3)
            for x in range(x_a, x_b + 1):
                core = (x in (lx0 + 1, lx0 + 2)) and (y in (13, 14))
                cv.set(x, y, R("yellow", 7) if core else R("orange", 5 if x < lx0 + 3 else 4))

    # 3 Red Counter Bar Stools at y=21..23
    for sx in (10, 15, 20):
        cv.hline(sx, sx + 2, 21, R("red", 5))
        cv.vline(sx + 1, 22, 23, R("vsteel", 5))
    return cv


# =============================================================================
# 7. cp-v1-bay-cyber-tech.png (32x32) — glowing monitors, drones & cyberdecks
# =============================================================================
def gen_bay_cyber_tech() -> Canvas:
    cv = Canvas(32, 32)
    _draw_cyber_bay_frame(
        cv,
        hood_top=R("asphalt", 4),
        hood_mid=R("asphalt", 2),
        trim_neon=R("teal", 4),
        base_mid=R("asphalt", 2),
        base_lo=R("kuro", 1),
    )
    # Dark netrunner shop interior (x=4..27, y=9..23)
    cv.fill_rect(4, 9, 24, 15, R("navy", 0))
    cv.vline(15, 9, 23, R("steel", 2))

    # Left bay (x=5..13): Stacked glowing CRT/holo monitors + angled cyberdeck
    cv.stroke_rect(5, 10, 8, 6, R("kuro", 2))
    for y in range(11, 15):
        for x in range(6, 12):
            cv.set(x, y, R("green", 5) if (y == 12 and x % 2 == 0) else R("teal", 4 if y < 13 else 3))
    # Angled magenta/cyan cyberdeck on shelf (x=6..13, y=18..22)
    cv.fill_rect(5, 21, 9, 2, R("steel", 3))
    for x in range(6, 13):
        cv.set(x, 19, R("pink", 5) if x % 2 == 0 else R("glass", 5))
        cv.set(x, 20, R("steel", 4))

    # Right bay (x=17..26): Hovering quad-drone + holo-screen
    cv.stroke_rect(18, 10, 8, 5, R("kuro", 2))
    cv.fill_rect(19, 11, 6, 3, R("pink", 4))
    cv.hline(20, 23, 12, R("yellow", 5))
    # Quad-drone on display stand (x=18..25, y=17..22)
    cv.hline(17, 20, 17, R("glass", 5))
    cv.hline(23, 26, 17, R("glass", 5))
    cv.fill_rect(20, 18, 4, 2, R("steel", 5))
    cv.set(21, 19, R("teal", 5))
    cv.vline(21, 20, 22, R("kuro", 2))
    cv.hline(18, 25, 22, R("steel", 3))
    return cv


# =============================================================================
# 8. cp-v1-bay-konbini.png (32x32) — bright 24h cyber convenience store window
# =============================================================================
def gen_bay_konbini() -> Canvas:
    cv = Canvas(32, 32)
    _draw_cyber_bay_frame(
        cv,
        hood_top=R("coolwhite", 5),
        hood_mid=R("teal", 4),
        trim_neon=R("pink", 4),
        base_mid=R("tile", 3),
        base_lo=R("tile", 2),
    )
    # Crisp Konbini tri-band fascia stripe on hood (y=5..7: cyberlime, warm cream, fiery orange!)
    for x in range(2, 30):
        cv.set(x, 5, R("cyberlime", 5))
        cv.set(x, 6, R("cream", 7))
        cv.set(x, 7, R("orange", 5))

    # Bright 24h interior drink coolers & snack shelves (x=4..27, y=9..23)
    for y in range(9, 24):
        for x in range(4, 28):
            if x in (11, 19):
                cv.set(x, y, R("steel", 3))
            elif y in (9, 10):
                cv.set(x, y, R("coolwhite", 5))
            elif y in (14, 18, 22):
                # Shelf rails
                cv.set(x, y, R("steel", 4))
            else:
                # Colorful stocked drinks/bento rows
                slot = (x + y) % 4
                if y < 14:
                    c = R("glass", 5) if slot < 2 else R("teal", 4)
                elif y < 18:
                    c = R("orange", 4) if slot == 0 else (R("green", 4) if slot == 1 else R("cream", 5))
                else:
                    c = R("pink", 4) if slot == 0 else (R("yellow", 5) if slot == 2 else R("coolwhite", 4))
                cv.set(x, y, c)
    return cv


# =============================================================================
# 9. cp-v1-door-corp-sliding.png (32x32) — armored automatic glass/steel double doors
# =============================================================================
def gen_door_corp_sliding() -> Canvas:
    cv = Canvas(32, 32)
    # 3/4 brushed-steel security transom header (y=3..8, x=1..30)
    for x in range(2, 30):
        cv.set(x, 3, R("kuro", 0))
        cv.set(x, 4, R("steel", 5 if x < 18 else 4))
    for x in range(1, 31):
        cv.set(x, 5, R("kuro", 0) if x in (1, 30) else R("steel", 3))
        cv.set(x, 6, R("kuro", 0) if x in (1, 30) else (R("glass", 5) if 10 <= x <= 21 else R("kuro", 1)))
        cv.set(x, 7, R("kuro", 0) if x in (1, 30) else R("steel", 2))
        cv.set(x, 8, R("kuro", 0))

    # Heavy steel side jambs + automatic sliding glass leaves (y=9..28)
    for y in range(9, 29):
        cv.set(1, y, R("kuro", 0))
        cv.set(2, y, R("steel", 4))
        cv.set(3, y, R("steel", 3))
        cv.set(4, y, R("kuro", 1))
        cv.set(27, y, R("kuro", 1))
        cv.set(28, y, R("steel", 3))
        cv.set(29, y, R("steel", 2))
        cv.set(30, y, R("kuro", 0))

        for x in range(5, 27):
            if x in (15, 16):
                # Central sliding door parting seam
                cv.set(x, y, R("kuro", 0) if x == 15 else R("steel", 3))
            elif y in (19, 20):
                # Brushed chrome safety waist bar + cyan indicator
                cv.set(x, y, R("glass", 5) if x in (13, 18) else R("steel", 5 if y == 19 else 3))
            elif y >= 26:
                # Armored kickplate
                cv.set(x, y, R("steel", 2))
            else:
                streak = ((x + y) % 11) in (0, 1)
                cv.set(x, y, R("glass", 5) if streak else (R("glass", 3 if x < 15 else 2)))

    _draw_steel_threshold(cv, 1, 30, 29)
    return cv


# =============================================================================
# 10. cp-v1-door-club-neon.png (32x32) — magenta/cyan framed nightclub double entrance
# =============================================================================
def gen_door_club_neon() -> Canvas:
    cv = Canvas(32, 32)
    # Dark polymer canopy + twin neon tube portal surround (y=3..28, x=1..30)
    for x in range(2, 30):
        cv.set(x, 3, R("kuro", 0))
        cv.set(x, 4, R("asphalt", 4))
    for y in range(5, 29):
        for x in range(1, 31):
            if x in (1, 30) or y == 5:
                cv.set(x, y, R("kuro", 0))
            elif x == 2 or x == 29 or y == 6:
                # Outer magenta neon tube
                cv.set(x, y, R("pink", 5 if (y < 16 or x == 2) else 4))
            elif x == 3 or x == 28 or y == 7:
                cv.set(x, y, R("kuro", 1))
            elif x == 4 or x == 27 or y == 8:
                # Inner cyan neon tube
                cv.set(x, y, R("glass", 5 if y < 18 else 4))
            elif x == 5 or x == 26 or y == 9:
                cv.set(x, y, R("ink", 0))
            elif x in (15, 16):
                cv.set(x, y, R("kuro", 0))
            elif y in (19, 20) and x in (11, 12, 13, 18, 19, 20):
                # Chrome push bars
                cv.set(x, y, R("yellow", 5) if y == 19 else R("orange", 4))
            else:
                # Quilted acoustic dark club door leaves
                quilted = ((x + y) % 4 == 0)
                cv.set(x, y, R("ink", 2) if quilted else R("ink", 1))

    _draw_steel_threshold(cv, 1, 30, 29, neon_c=R("pink", 4))
    return cv


# =============================================================================
# 11. cp-v1-door-alley-shutter.png (16x32) — heavy steel security door with keypad
# =============================================================================
def gen_door_alley_shutter() -> Canvas:
    cv = Canvas(16, 32)
    # 3/4 concrete/steel lintel + caged amber bulkhead lamp (y=4..8, x=1..14)
    for x in range(2, 14):
        cv.set(x, 4, R("kuro", 0))
        cv.set(x, 5, R("steel", 4 if x < 9 else 3))
        cv.set(x, 6, R("kuro", 1))
    # Amber bulkhead light centered at x=7..8, y=6..7
    cv.set(7, 6, R("yellow", 5))
    cv.set(8, 6, R("orange", 4))
    cv.set(7, 7, R("orange", 4))
    cv.set(8, 7, R("orange", 3))

    # Heavy steel frame & ribbed security door (y=8..28, x=1..14)
    for y in range(8, 29):
        cv.set(1, y, R("kuro", 0))
        cv.set(2, y, R("steel", 3))
        cv.set(12, y, R("steel", 2))
        cv.set(13, y, R("steel", 1))
        cv.set(14, y, R("kuro", 0))
        for x in range(3, 12):
            if x == 3 or x == 11 or y == 8:
                cv.set(x, y, R("kuro", 0))
            elif 11 <= y <= 13 and 5 <= x <= 9:
                # Narrow armored wire-glass vision slit
                cv.set(x, y, R("kuro", 1) if y == 11 else R("teal", 3))
            elif y % 3 == 0:
                cv.set(x, y, R("kuro", 1))
            else:
                cv.set(x, y, R("steel", 3 if x < 8 else 2))

    # Glowing security keypad on right jamb (x=12..13, y=17..20)
    cv.set(12, 17, R("kuro", 0))
    cv.set(13, 17, R("kuro", 0))
    cv.set(12, 18, R("green", 5))
    cv.set(13, 18, R("green", 3))
    cv.set(12, 19, R("red", 4))
    cv.set(13, 19, R("kuro", 2))
    cv.set(12, 20, R("kuro", 0))
    cv.set(13, 20, R("kuro", 0))

    _draw_steel_threshold(cv, 1, 14, 29)
    return cv


# =============================================================================
# 12. cp-v1-door-atrium-glass.png (32x32) — full dark-steel spandrel glass mall entrance
# =============================================================================
def gen_door_atrium_glass() -> Canvas:
    cv = Canvas(32, 32)
    # Arched/stepped cyber-mall steel & neon portal (y=2..28, x=1..30)
    for x in range(2, 30):
        cv.set(x, 2, R("kuro", 0))
        cv.set(x, 3, R("steel", 5 if x < 18 else 4))
        cv.set(x, 4, R("glass", 5) if 6 <= x <= 25 else R("steel", 3))
        cv.set(x, 5, R("kuro", 1))

    for y in range(6, 29):
        cv.set(1, y, R("kuro", 0))
        cv.set(2, y, R("steel", 4))
        cv.set(3, y, R("teal", 4) if y % 6 == 0 else R("kuro", 2))
        cv.set(4, y, R("kuro", 0))
        cv.set(27, y, R("kuro", 0))
        cv.set(28, y, R("teal", 3) if y % 6 == 0 else R("kuro", 2))
        cv.set(29, y, R("steel", 3))
        cv.set(30, y, R("kuro", 0))

        for x in range(5, 27):
            if y == 11:
                # Transom bar matching neon-atrium wall!
                cv.set(x, y, R("steel", 4) if x in (10, 11, 20, 21) else R("kuro", 2))
            elif x in (15, 16):
                cv.set(x, y, R("kuro", 0) if x == 15 else R("steel", 4))
            elif y in (18, 19, 20) and x in (13, 18):
                # Tall vertical chrome door pulls
                cv.set(x, y, R("coolwhite", 5))
            elif y >= 24:
                # Matching spandrel kickplate with cyan trim at y=25
                if y == 24:
                    cv.set(x, y, R("steel", 4))
                elif y == 25:
                    cv.set(x, y, R("teal", 4))
                else:
                    cv.set(x, y, R("asphalt", 2))
            else:
                diag = (x + y) % 12
                if diag in (3, 4):
                    cv.set(x, y, R("coolwhite", 5) if diag == 3 else R("glass", 6))
                elif y < 11:
                    cv.set(x, y, R("pink", 4) if y in (7, 8) and 9 <= x <= 22 else R("glass", 4))
                else:
                    cv.set(x, y, R("teal", 4 if x < 15 else 3) if (x + y) % 3 == 0 else R("glass", 4 if x < 15 else 3))

    _draw_steel_threshold(cv, 1, 30, 29, neon_c=R("teal", 4))
    return cv


# =============================================================================
# 13. cp-v1-sign-fascia-cyan.png (32x16) — Strict y=6..15 Neon Fascia (`薬 局 +`)!
# =============================================================================
def gen_sign_fascia_cyan() -> Canvas:
    cv = Canvas(32, 16)
    cv.fill_rect(1, 6, 30, 9, R("crimson", 0))
    cv.hline(1, 30, 6, R("cyan", 6))
    cv.hline(2, 29, 14, R("cyan", 5))
    cv.hline(2, 30, 15, R("ink", 0))
    cv.vline(1, 6, 14, R("cyan", 5))
    cv.vline(30, 6, 14, R("holoblue", 4))
    # Crisp 7px `薬` (x=3), `局` (x=13), and `+` (x=23..28) inside y=7..13!
    g_pharma = [
        ("########", ".#.##.#.", "..####..", ".######.", "...##...", "########", ".#.##.#."),
        (".######.", ".#....#.", ".######.", ".#......", ".#.####.", "#..#..#.", "#..####."),
    ]
    for gi, rows in enumerate(g_pharma):
        gx0 = 3 + gi * 10
        for ry, row in enumerate(rows):
            for rx, bit in enumerate(row):
                if bit == "#":
                    cv.set(gx0 + rx, 7 + ry, R("cyan", 7 if ry < 4 else 6))
    for ry, row in enumerate(["..BB..", "..BB..", "BBBBBB", "BWWWWB", "BBBBBB", "..BB..", "..BB.."]):
        for rx, ch in enumerate(row):
            if ch != ".":
                cv.set(22 + rx, 7 + ry, R("cyan", 7) if ch == "W" else R("holoblue", 5))
    return cv


# =============================================================================
# 14. cp-v1-sign-fascia-pink.png (32x16) — Strict y=6..15 Hot-Pink Neon Fascia (`電 脳 堂`)!
# =============================================================================
def gen_sign_fascia_pink() -> Canvas:
    cv = Canvas(32, 16)
    cv.fill_rect(1, 6, 30, 9, R("crimson", 0))
    cv.hline(1, 30, 6, R("magenta", 6))
    cv.hline(2, 29, 14, R("magenta", 5))
    cv.hline(2, 30, 15, R("ink", 0))
    cv.vline(1, 6, 14, R("magenta", 6))
    cv.vline(30, 6, 14, R("crimson", 4))
    g_denno = [
        ("########", "#..##..#", "########", ".######.", ".#.##.#.", "...#....", "...#####"),
        ("##..#.#.", "##.####.", "##....#.", "##.#..#.", "##..##..", "#..#..#.", "#.#####."),
        ("...##...", ".######.", "..####..", "..#..#..", "..####..", "...##...", "########"),
    ]
    for gi, rows in enumerate(g_denno):
        gx0 = 3 + gi * 9
        for ry, row in enumerate(rows):
            for rx, bit in enumerate(row):
                if bit == "#":
                    cv.set(gx0 + rx, 7 + ry, R("magenta", 7 if ry < 4 else 6))
    return cv


# =============================================================================
# 15. cp-v1-sign-blade-vertical.png (16x32) — Strict x=5..13, y=4..27 `ネオン` Sleeve Sign!
# =============================================================================
def gen_sign_blade_vertical() -> Canvas:
    cv = Canvas(16, 32)
    for by in (7, 22):
        cv.set(3, by, R("vsteel", 4))
        cv.set(4, by, R("vsteel", 5))
        cv.set(3, by + 1, R("ink", 0))
        cv.set(4, by + 1, R("ink", 0))

    cv.fill_rect(5, 4, 9, 24, R("crimson", 0))
    cv.hline(6, 12, 4, R("magenta", 7))
    cv.hline(6, 12, 27, R("magenta", 5))
    cv.vline(5, 5, 26, R("magenta", 6))
    cv.vline(13, 5, 26, R("magenta", 5))
    mini_neon = [
        ("..#..", "#####", "....#", "..##.", "#.#.#", "..#.."),
        ("...#.", "#####", "..##.", ".#.#.", "#..#.", "..##."),
        ("##...", "..#.#", "....#", "...#.", ".###.", "##..."),
    ]
    for idx_g, rows in enumerate(mini_neon):
        gy0 = 6 + idx_g * 7
        for ry, row in enumerate(rows):
            for rx, bit in enumerate(row):
                if bit == "#":
                    cv.set(7 + rx, gy0 + ry, R("magenta", 7 if ry < 4 else 6))
    return cv


# =============================================================================
# 16. cp-v1-wall-ac-cluster.png (16x16) — 3/4 exterior AC condenser unit (y=4..15, x=1..14)
# =============================================================================
def gen_wall_ac_cluster() -> Canvas:
    cv = Canvas(16, 16)
    # 3/4 sunlit top metal lid (y=4..6, x=1..13) + copper pipe on x=14
    cv.hline(2, 13, 4, R("kuro", 0))
    for x in range(1, 14):
        cv.set(x, 5, R("kuro", 0) if x in (1, 13) else R("coolwhite", 5 if x < 9 else 4))
        cv.set(x, 6, R("kuro", 0) if x in (1, 13) else R("steel", 5 if x < 9 else 4))

    # Front casing (x=1..13, y=7..13): dark circular fan grille (x=3..8) + vents (x=10..11)
    for y in range(7, 14):
        cv.set(1, y, R("kuro", 0))
        cv.set(12, y, R("steel", 3))
        cv.set(13, y, R("kuro", 0))
        for x in range(2, 12):
            if y == 13:
                cv.set(x, y, R("kuro", 0))
            elif 3 <= x <= 8 and 7 <= y <= 12:
                # Circular fan grille
                corner = x in (3, 8) and y in (7, 12)
                if corner:
                    cv.set(x, y, R("steel", 4))
                elif (x in (5, 6) and y in (9, 10)):
                    cv.set(x, y, R("steel", 4))
                elif (x + y) % 2 == 0:
                    cv.set(x, y, R("kuro", 0))
                else:
                    cv.set(x, y, R("kuro", 2))
            elif x in (10, 11) and y in (8, 10, 11):
                cv.set(x, y, R("teal", 4) if (y == 8 and x == 10) else R("kuro", 2))
            else:
                cv.set(x, y, R("coolwhite", 4) if x < 10 else R("steel", 4))

    # Insulated copper coolant pipe on right (x=14, y=6..12) + steel wall L-brackets (y=14..15)
    for y in range(6, 13):
        cv.set(14, y, R("orange", 4 if y < 10 else 3))
    for bx in (2, 3, 11, 12):
        cv.set(bx, 14, R("steel", 2 if bx in (2, 11) else 1))
        cv.set(bx, 15, R("kuro", 0))
    return cv


# =============================================================================
# 17. cp-v1-roof-hvac-chiller.png (32x32) — 3/4 rooftop twin-fan industrial HVAC chiller box
# =============================================================================
def gen_roof_hvac_chiller() -> Canvas:
    cv = Canvas(32, 32)
    # 1) Prominent 3/4 flat top deck (x=2..28, y=4..13) with TWO recessed circular exhaust fans!
    cv.hline(3, 27, 4, R("kuro", 0))
    for y in range(5, 14):
        cv.set(2, y, R("kuro", 0))
        cv.set(28, y, R("kuro", 0))
        for x in range(3, 28):
            if y == 13:
                cv.set(x, y, R("kuro", 1))
            else:
                cv.set(x, y, R("steel", 5 if y < 8 else 4))

    # Twin recessed circular top fans centered at (9.5, 9.0) and (20.5, 9.0)
    for fcx in (9.5, 20.5):
        for y in range(6, 13):
            for x in range(int(fcx - 4.5), int(fcx + 5.5)):
                r = math.hypot(x - fcx, (y - 9.0) * 1.25)
                if r <= 4.2:
                    if r >= 3.3:
                        cv.set(x, y, R("kuro", 1))
                    elif r <= 1.1:
                        cv.set(x, y, R("steel", 5))
                    elif int(x - fcx) == 0 or int(y - 9) == 0:
                        cv.set(x, y, R("steel", 3))
                    else:
                        cv.set(x, y, R("kuro", 0))

    # 2) Front & right 3/4 chiller body (x=2..28, y=14..27) + copper coolant pipes on x=29
    for y in range(14, 28):
        cv.set(2, y, R("kuro", 0))
        cv.set(28, y, R("kuro", 0))
        for x in range(3, 28):
            if y == 27:
                cv.set(x, y, R("kuro", 0))
            elif x >= 25:
                # Shaded right 3/4 side depth panel!
                cv.set(x, y, R("kawara", 2 if x < 27 else 1))
            elif x == 24:
                cv.set(x, y, R("steel", 5))
            elif x == 13:
                cv.set(x, y, R("kuro", 1))
            elif (5 <= x <= 11 or 15 <= x <= 21) and (16 <= y <= 24):
                # Louvered intake grilles
                cv.set(x, y, R("kuro", 1) if y % 2 == 0 else R("steel", 3))
            elif x == 22 and y == 16:
                cv.set(x, y, R("green", 5))
            elif x == 22 and y == 18:
                cv.set(x, y, R("orange", 4))
            else:
                cv.set(x, y, R("steel", 4 if y < 18 else 3))

    # Copper coolant manifold on right (x=29, y=16..26) + steel vibration skids (y=28..29)
    for y in range(16, 27):
        cv.set(29, y, R("rooftile", 5 if y < 21 else 3))
    cv.hline(2, 29, 28, R("steel", 2))
    cv.hline(2, 29, 29, R("kuro", 0))
    return cv


# =============================================================================
# 18. cp-v1-roof-water-tank.png (16x32) — orthogonal/chamfered steel frame tank (NO grain silo!)
# =============================================================================
def gen_roof_water_tank() -> Canvas:
    cv = Canvas(16, 32)
    # 1) 3/4 Flat Rectangular/Chamfered Top Deck & Inspection Hatch (x=2..13, y=2..7)
    cv.hline(4, 11, 2, R("kuro", 0))
    cv.hline(3, 12, 3, R("kuro", 0))
    for x in range(4, 12):
        cv.set(x, 3, R("steel", 6 if x < 8 else 5))
    for y in range(4, 8):
        cv.set(2, y, R("kuro", 0))
        cv.set(13, y, R("kuro", 0))
        for x in range(3, 13):
            if y == 7:
                cv.set(x, y, R("kuro", 1))
            elif 6 <= x <= 9 and 4 <= y <= 5:
                # Square raised steel hatch cover
                cv.set(x, y, R("orange", 4) if y == 4 else R("kuro", 2))
            else:
                cv.set(x, y, R("steel", 5 if x < 9 else 4))

    # 2) Orthogonal Beveled Box-Tank Body (x=2..13, y=8..19 — sharp vertical corner seams at x=5 & x=10!)
    for y in range(8, 20):
        cv.set(2, y, R("kuro", 0))
        cv.set(13, y, R("kuro", 0))
        rib = y in (11, 15)
        for x in range(3, 13):
            if y == 19:
                cv.set(x, y, R("kuro", 0))
            elif x in (3, 4):
                # Sunlit left orthogonal bevel face
                cv.set(x, y, R("steel", 6 if rib else 5))
            elif x == 5:
                # Crisp vertical structural flange seam!
                cv.set(x, y, R("kuro", 2))
            elif x in (6, 7, 8, 9):
                # Front flat face with cyan water-level gauge (x=7) & hazard stripe (y=17)
                if y == 17:
                    cv.set(x, y, R("yellow", 5) if x % 2 == 0 else R("kuro", 1))
                elif x == 7 and 9 <= y <= 14:
                    cv.set(x, y, R("glass", 5) if y >= 11 else R("kuro", 1))
                else:
                    cv.set(x, y, R("kawara", 5 if rib else 4))
            elif x == 10:
                # Right vertical corner flange seam!
                cv.set(x, y, R("kuro", 1))
            else:
                # Shaded right orthogonal side face!
                cv.set(x, y, R("kawara", 3 if rib else 2))

    # 3) 4-Post Cross-Braced Structural Steel Trestle Frame (x=2..13, y=20..29)
    for y in range(20, 29):
        # Outer & inner vertical steel I-beam legs
        cv.set(3, y, R("kuro", 0))
        cv.set(4, y, R("steel", 4))
        cv.set(11, y, R("steel", 2))
        cv.set(12, y, R("kuro", 0))
        # Cross-girder at y=24 + diagonal steel truss X-bracing
        if y == 24:
            cv.hline(4, 11, y, R("steel", 3))
        else:
            dy = y - 20
            bx1 = 4 + (dy * 7) // 8
            bx2 = 11 - (dy * 7) // 8
            cv.set(bx1, y, R("kuro", 2))
            cv.set(bx2, y, R("steel", 2))
        # Central vertical standpipe
        cv.set(8, y, R("rooftile", 3))

    # Concrete footing pads at y=28..29
    cv.fill_rect(2, 28, 4, 2, R("concrete", 4))
    cv.fill_rect(10, 28, 4, 2, R("concrete", 3))
    cv.hline(2, 5, 29, R("kuro", 0))
    cv.hline(10, 13, 29, R("kuro", 0))
    return cv


# =============================================================================
# 19. cp-v1-roof-holo-antenna.png (16x32) — rooftop comms dish & cyan beacon mast
# =============================================================================
def gen_roof_holo_antenna() -> Canvas:
    cv = Canvas(16, 32)
    # Glowing cyan/pink omni-beacon tip (y=1..5, x=6..9)
    cv.set(7, 1, R("coolwhite", 5))
    cv.set(8, 1, R("glass", 5))
    cv.hline(6, 9, 2, R("glass", 6))
    cv.hline(6, 9, 3, R("teal", 4))
    cv.set(7, 4, R("pink", 4))
    cv.set(8, 4, R("pink", 4))

    # Steel lattice mast (x=7..8, y=5..21) + horizontal cross-arms at y=7
    cv.hline(4, 11, 7, R("steel", 4))
    cv.set(4, 6, R("glass", 5))
    cv.set(11, 6, R("pink", 5))
    for y in range(5, 22):
        cv.set(7, y, R("steel", 5 if y % 2 == 0 else 3))
        cv.set(8, y, R("kuro", 1 if y % 2 == 0 else 2))

    # 3/4 Parabolic microwave comms dish (centered at (6.5, 14.0), x=2..11, y=10..18)
    for y in range(10, 19):
        for x in range(2, 12):
            r = math.hypot((x - 6.5) * 0.95, y - 14.0)
            if r <= 4.3:
                if r >= 3.4:
                    cv.set(x, y, R("kuro", 0))
                elif r <= 1.2:
                    cv.set(x, y, R("teal", 4))
                else:
                    cv.set(x, y, R("coolwhite", 5) if (x + y) < 20 else R("steel", 4))

    # 3/4 Armored transceiver base box (x=3..12, y=21..29)
    cv.stroke_rect(3, 21, 10, 9, R("kuro", 0))
    for x in range(4, 12):
        cv.set(x, 22, R("steel", 5 if x < 9 else 4))
        cv.set(x, 23, R("kuro", 2))
    for y in range(24, 29):
        for x in range(4, 12):
            if x >= 10:
                cv.set(x, y, R("kawara", 2))
            elif x == 5 and y == 25:
                cv.set(x, y, R("glass", 5))
            else:
                cv.set(x, y, R("steel", 3))
    return cv


# =============================================================================
# 20. cp-v1-roof-billboard-frame.png (32x32) — v7 Curved Cyan-Louver Anime Portrait CRT Billboard!
# =============================================================================
def gen_roof_billboard_frame() -> Canvas:
    cv = Canvas(32, 32)
    # 1) 3/4 Top steel catwalk & floodlights (x=2..26, y=2..5)
    for x in (6, 14, 22):
        cv.set(x, 2, R("amber", 6)); cv.set(x + 1, 2, R("vsteel", 7))
        cv.set(x, 3, R("vsteel", 4)); cv.set(x + 1, 3, R("ink", 1))
    cv.hline(2, 26, 4, R("vsteel", 6))
    cv.hline(2, 26, 5, R("ink", 0))

    # 2) Curved Left Cyan Louver Bezel (x=2..4, y=6..22) + Horizontal-Scanline Anime Cyber-Girl Screen (x=5..25, y=6..22)!
    cv.stroke_rect(2, 6, 24, 17, R("ink", 0))
    for y in range(7, 22):
        # Left cyan louver column
        cv.set(3, y, R("cyan", 6) if y % 3 == 1 else (R("holoblue", 4) if y % 3 == 2 else R("vpipe", 1)))
        cv.set(4, y, R("vpipe", 1))
        scan = (y % 2 == 0)
        for x in range(5, 25):
            cv.set(x, y, R("neonpurp", 4 if scan else 5))

    # Crisp 20x15 1x Horizontal-Scanline Close-Up Anime Portrait inside (x=5..24, y=7..21)!
    mini_girl = [
        "..DDDHHHHHHHHHHHDD..",
        ".DDHHHHHLLHHHHHHHDD.",
        ".DHHHHHHFFFHHHHHHDD.",
        ".DHHHHFFFFFFFFHHHDD.",
        ".DHHHHFKKKKKKFFHHDD.",
        ".DHHHFFKWWIIIKFFHDD.",
        ".DHHGSFSWWIIIKFFFDD.",
        ".DHHG.SSFFFFFFFFFDD.",
        ".DDHHGGSSSFFFFFRKDD.",
        "..DDHHHDDDSSSFFKWW..",
        "..DDDHHDDDDDSSFF.WW.",
        "...DDHHDDDDDDSSF..WE",
        "....DDHDDDD..SSF....",
        ".............SSF....",
        "............SSSS....",
    ]
    for ry, row in enumerate(mini_girl):
        sy = 7 + ry
        scan = (sy % 2 == 0)
        for rx, ch in enumerate(row):
            if ch == ".":
                continue
            sx = 5 + rx
            if ch == "D":
                cv.set(sx, sy, R("neonpurp", 1))
            elif ch == "H":
                cv.set(sx, sy, R("neonpurp", 2 if scan else 3))
            elif ch == "L":
                cv.set(sx, sy, R("neonpurp", 4))
            elif ch == "F":
                cv.set(sx, sy, R("neonpurp", 6 if scan else 7))
            elif ch == "S":
                cv.set(sx, sy, R("pinkwash", 5))
            elif ch == "K":
                cv.set(sx, sy, R("ink", 0))
            elif ch == "W":
                cv.set(sx, sy, R("vsteel", 7))
            elif ch == "I":
                cv.set(sx, sy, R("neonpurp", 2))
            elif ch == "R":
                cv.set(sx, sy, R("crimson", 4))
            elif ch == "G":
                cv.set(sx, sy, R("amber", 6))
            elif ch == "E":
                cv.set(sx, sy, R("lantern", 6))

    # 3) 3/4 Rear Steel A-Frame Diagonal Strut Braces & Concrete Ballast Pads (x=25..30, y=6..29)!
    for y in range(6, 23):
        cv.set(26, y, R("vsteel", 3))
        sx = 26 + max(0, (y - 8) * 3 // 15)
        if sx <= 29:
            cv.set(sx, y, R("vsteel", 5))
            cv.set(min(30, sx + 1), y, R("ink", 0))
        if y in (12, 18):
            cv.hline(26, sx, y, R("vpipe", 1))

    for y in range(23, 29):
        for lx in (4, 14, 23):
            cv.set(lx, y, R("vsteel", 5))
            cv.set(lx + 1, y, R("ink", 0))
        if y == 25:
            cv.hline(4, 28, y, R("vsteel", 3))
    for bx in (3, 13, 22, 27):
        cv.fill_rect(bx, 27, 4, 2, R("sconcrete", 4 if bx < 25 else 3))
        cv.hline(bx, bx + 3, 29, R("ink", 0))
    return cv


def main() -> None:
    items: list[tuple[str, tuple[int, int], Canvas]] = [
        ("cp-v1-win-corp-ribbon", (16, 32), gen_win_corp_ribbon()),
        ("cp-v1-win-kowloon-cage", (16, 32), gen_win_kowloon_cage()),
        ("cp-v1-win-holo-roundel", (32, 32), gen_win_holo_roundel()),
        ("cp-v1-win-vent-casement", (16, 16), gen_win_vent_casement()),
        ("cp-v1-bay-ripperdoc", (32, 32), gen_bay_ripperdoc()),
        ("cp-v1-bay-ramen-bar", (32, 32), gen_bay_ramen_bar()),
        ("cp-v1-bay-cyber-tech", (32, 32), gen_bay_cyber_tech()),
        ("cp-v1-bay-konbini", (32, 32), gen_bay_konbini()),
        ("cp-v1-door-corp-sliding", (32, 32), gen_door_corp_sliding()),
        ("cp-v1-door-club-neon", (32, 32), gen_door_club_neon()),
        ("cp-v1-door-alley-shutter", (16, 32), gen_door_alley_shutter()),
        ("cp-v1-door-atrium-glass", (32, 32), gen_door_atrium_glass()),
        ("cp-v1-sign-fascia-cyan", (32, 16), gen_sign_fascia_cyan()),
        ("cp-v1-sign-fascia-pink", (32, 16), gen_sign_fascia_pink()),
        ("cp-v1-sign-blade-vertical", (16, 32), gen_sign_blade_vertical()),
        ("cp-v1-wall-ac-cluster", (16, 16), gen_wall_ac_cluster()),
        ("cp-v1-roof-hvac-chiller", (32, 32), gen_roof_hvac_chiller()),
        ("cp-v1-roof-water-tank", (16, 32), gen_roof_water_tank()),
        ("cp-v1-roof-holo-antenna", (16, 32), gen_roof_holo_antenna()),
        ("cp-v1-roof-billboard-frame", (32, 32), gen_roof_billboard_frame()),
    ]
    assert len(items) == 20
    for stem, sz, cv in items:
        assert cv.im.size == sz, f"{stem}: expected {sz}, got {cv.im.size}"
        out = save_png(cv.im, f"{stem}.png")
        print(f"OK {out.name}: {cv.im.width}x{cv.im.height}")


if __name__ == "__main__":
    main()
