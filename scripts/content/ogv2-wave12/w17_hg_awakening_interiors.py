#!/usr/bin/env python3
"""Wave 1+2 Worker W17 — Hunter Gate Awakening Center & Guild HQ Interiors (12 pieces).

Theme: `hunter-gate`, Worker: `w17`
Pieces:
  1. hg-in-wall-guild          (structure,      4x3)
  2. hg-in-wall-dungeon        (structure,      4x3)
  3. hg-in-mana-orb-chamber    (structure,      4x4)
  4. hg-in-reception-counter   (tall_furniture, 5x3)
  5. hg-in-raid-holo-table     (low_furniture,  4x3)
  6. hg-in-artifact-glass-case (tall_furniture, 4x3)
  7. hg-in-healing-pod         (tall_furniture, 3x3)
  8. hg-in-quest-board         (tall_furniture, 4x3)
  9. hg-in-guildmaster-desk    (low_furniture,  4x2)
 10. hg-in-mana-refiner        (tall_furniture, 3x3)
 11. hg-in-training-dps-dummy  (prop,           2x3)
 12. hg-in-lounge-sofa-set     (low_furniture,  4x2)
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _pal import Canvas, c, verify_and_publish  # noqa: E402


def dither_marble(cv: Canvas, x0: int, y0: int, x1: int, y1: int, light: bool = True) -> None:
    """Subtle reinforced white marble slab texture with diagonal mineral veins."""
    base = c("coolwhite", 5) if light else c("coolwhite", 4)
    alt = c("white", 5) if light else c("coolwhite", 3)
    vein1 = c("coolwhite", 3) if light else c("coolwhite", 2)
    vein2 = c("white", 6)
    for y in range(y0, y1):
        for x in range(x0, x1):
            col = alt if ((x * 3 + y * 5) % 11 == 0) else base
            # Diagonal subtle marble veins
            v = (x + y * 2) % 23
            if v == 0 and ((x ^ y) % 3 != 0):
                col = vein1
            elif v == 1 and ((x + y) % 4 == 0):
                col = vein2
            cv.px(x, y, col)


def draw_guild_crest_small(cv: Canvas, cx: int, cy: int) -> None:
    """Crisp winged sword-and-gate gold Hunter Association crest (~9x9 px)."""
    # Shield / diamond backing
    cv.rect(cx - 2, cy - 3, cx + 3, cy + 3, c("navy", 1))
    # Wings
    for dx in (-4, -3, 3, 4):
        cv.px(cx + dx, cy - 2, c("yellow", 4))
        cv.px(cx + dx, cy - 1, c("yellow", 3))
    cv.px(cx - 2, cy - 1, c("yellow", 5))
    cv.px(cx + 2, cy - 1, c("yellow", 4))
    # Central vertical blade / gate spire
    cv.vline(cx, cy - 4, cy + 4, c("yellow", 5))
    cv.hline(cx - 2, cx + 3, cy, c("yellow", 4))
    cv.px(cx, cy, c("white", 6))
    cv.px(cx - 1, cy + 2, c("yellow", 3))
    cv.px(cx + 1, cy + 2, c("yellow", 3))


# ---------------------------------------------------------------------------
# 1. hg-in-wall-guild (structure, 4x3 = 64x48)
# ---------------------------------------------------------------------------
def make_wall_guild() -> Canvas:
    cv = Canvas(4, 3)  # 64x48
    # Continuous 3/4 structural wall top cap (y=0..11) — sleek reinforced marble & steel coping
    cv.hline(0, 64, 0, c("steel", 1))
    cv.hline(0, 64, 1, c("steel", 4))
    cv.rect(0, 2, 64, 10, c("coolwhite", 3))
    for sx in (16, 32, 48):
        cv.vline(sx, 1, 10, c("coolwhite", 1))
        cv.vline(sx + 1, 2, 10, c("coolwhite", 4))
    # Recessed glowing blue mana conduit channel running continuously along top cap
    cv.hline(0, 64, 4, c("steel", 1))
    cv.hline(0, 64, 5, c("blue", 3))
    cv.hline(0, 64, 6, c("glass", 5))
    cv.hline(0, 64, 7, c("steel", 2))
    for x in range(3, 64, 8):
        cv.hline(x, x + 3, 6, c("white", 6))
    # Front upper cornice lip (y=10..13)
    cv.hline(0, 64, 10, c("white", 6))
    cv.hline(0, 64, 11, c("coolwhite", 4))
    cv.hline(0, 64, 12, c("coolwhite", 1))

    # Recessed upper blue LED cove molding (y=13..16)
    cv.hline(0, 64, 13, c("navy", 2))
    cv.hline(0, 64, 14, c("glass", 6))
    cv.hline(0, 64, 15, c("blue", 4))

    # Main white reinforced marble wall face (y=16..42)
    dither_marble(cv, 0, 16, 64, 35, light=True)
    # Horizontal ashlar marble joint lines
    cv.hline(0, 64, 25, c("coolwhite", 2))
    cv.hline(0, 64, 26, c("white", 6))

    # Lower dado rail with blue LED strip & darker marble wainscot (y=35..42)
    cv.hline(0, 64, 35, c("steel", 3))
    cv.hline(0, 64, 36, c("glass", 5))
    cv.hline(0, 64, 37, c("blue", 3))
    dither_marble(cv, 0, 38, 64, 42, light=False)

    # Reinforced brushed-steel vertical pilaster columns at x=0..5, 29..35, 59..64
    for px0, pw in ((0, 5), (29, 6), (59, 5)):
        cv.rect(px0, 10, px0 + pw, 45, c("steel", 3))
        cv.vline(px0, 10, 45, c("steel", 1))
        cv.vline(px0 + 1, 10, 45, c("steel", 5))
        cv.vline(px0 + pw - 1, 10, 45, c("steel", 1))
        # Vertical glowing LED slit inside center pilaster
        if pw == 6:
            cv.vline(px0 + 2, 16, 35, c("blue", 3))
            cv.vline(px0 + 3, 16, 35, c("glass", 5))
            cv.px(px0 + 3, 18, c("white", 6))
            cv.px(px0 + 3, 28, c("white", 6))

    # Recessed decorative marble frames in the two bays (x=7..27, x=37..57)
    for bx0, bx1 in ((7, 27), (37, 57)):
        cv.hline(bx0, bx1, 18, c("coolwhite", 1))
        cv.vline(bx0, 18, 33, c("coolwhite", 2))
        cv.hline(bx0, bx1, 33, c("white", 6))
        cv.vline(bx1 - 1, 18, 33, c("white", 6))

    # Two Hunter Association Banners hanging on left & right bays!
    for bcx in (17, 47):
        # Brass crossbar rod + finials
        cv.hline(bcx - 7, bcx + 8, 17, c("yellow", 3))
        cv.px(bcx - 7, 17, c("yellow", 5))
        cv.px(bcx + 7, 17, c("yellow", 5))
        # Drop shadow of banner on marble
        cv.vline(bcx + 6, 19, 36, c("coolwhite", 1))
        for dy in range(4):
            cv.px(bcx + 5 - dy, 35 + dy, c("coolwhite", 1))
        # Royal navy banner cloth with pointed swallowtail / V-tip
        cv.rect(bcx - 5, 18, bcx + 6, 34, c("navy", 2))
        cv.vline(bcx - 5, 18, 34, c("navy", 0))
        cv.vline(bcx + 5, 18, 34, c("navy", 0))
        cv.vline(bcx - 4, 18, 33, c("blue", 3))  # left fold highlight
        cv.vline(bcx + 4, 18, 33, c("yellow", 3))  # gold border
        cv.vline(bcx - 4, 18, 33, c("yellow", 4))
        # Pointed V bottom (y=34..38)
        for dy in range(5):
            w = 5 - dy
            cv.hline(bcx - w, bcx + w + 1, 34 + dy, c("navy", 1 if dy > 2 else 2))
            cv.px(bcx - w, 34 + dy, c("yellow", 3))
            cv.px(bcx + w, 34 + dy, c("yellow", 2))
        cv.px(bcx, 39, c("yellow", 4))  # gold tassel
        # Gold crest on banner
        draw_guild_crest_small(cv, bcx, 26)

    # Heavy dark titanium plinth baseboard (y=42..46) + contact shadow (y=46..48)
    cv.hline(0, 64, 42, c("steel", 4))
    cv.rect(0, 43, 64, 46, c("kuro", 1))
    cv.hline(0, 64, 45, c("kuro", 0))
    cv.rect(0, 46, 64, 48, c("asphalt", 0))
    return cv


# ---------------------------------------------------------------------------
# 2. hg-in-wall-dungeon (structure, 4x3 = 64x48)
# ---------------------------------------------------------------------------
def make_wall_dungeon() -> Canvas:
    cv = Canvas(4, 3)  # 64x48
    # Top 3/4 rough obsidian wall cap (y=0..13) with organic jagged front edge
    for y in range(1, 13):
        for x in range(64):
            # Subtle irregular top notch at y=1
            if y == 1 and ((x * 7) % 13 in (0, 5)):
                continue
            n = (x * 5 + y * 11) % 9
            col = c("kuro", 2 if n < 5 else (3 if n < 8 else 1))
            if (x % 16 == 0) or (y == 7 and (x % 11 != 0)):
                col = c("kuro", 0)
            cv.px(x, y, col)
    # Top front rocky bevel highlight (y=11..13)
    for x in range(64):
        hi = 4 if ((x * 3) % 7 < 4) else 3
        cv.px(x, 12, c("kawara", hi))
        cv.px(x, 13, c("kuro", 0))

    # Glowing mana fissure & emerging small crystal cluster on top cap
    for x in range(14, 28):
        fy = 5 + ((x * 3) % 3) - 1
        cv.px(x, fy, c("blue", 4))
        cv.px(x, fy + 1, c("glass", 5))
    # Crystal shards poking out at x=20..24, y=1..6
    cv.vline(21, 1, 6, c("glass", 6))
    cv.vline(22, 2, 7, c("blue", 4))
    cv.vline(19, 3, 7, c("blue", 5))
    cv.px(21, 1, c("white", 6))

    # Front obsidian block courses (y=14..44)
    row_heights = [14, 21, 29, 37, 44]
    for r_idx in range(len(row_heights) - 1):
        ya, yb = row_heights[r_idx], row_heights[r_idx + 1]
        off = 7 if (r_idx % 2 == 1) else 0
        for y in range(ya, yb):
            for x in range(64):
                bx = (x + off) // 13
                jx = (x + off) % 13
                if y == yb - 1 or jx == 0:
                    cv.px(x, y, c("kuro", 0))
                elif y == ya and jx > 1:
                    cv.px(x, y, c("kawara", 3 if (bx + r_idx) % 2 == 0 else 2))
                else:
                    shade = 1 + ((bx * 3 + r_idx * 5 + (x ^ y)) % 3)
                    cv.px(x, y, c("kuro", shade))

    # Heavy carved obsidian buttress pillars at x=1..8 and x=56..63
    for px0 in (1, 55):
        cv.rect(px0, 11, px0 + 8, 45, c("kuro", 2))
        cv.vline(px0, 11, 45, c("kuro", 0))
        cv.vline(px0 + 7, 11, 45, c("kuro", 0))
        cv.vline(px0 + 1, 12, 44, c("kawara", 3))
        cv.hline(px0 + 1, px0 + 7, 12, c("kawara", 4))
        cv.hline(px0, px0 + 8, 24, c("kuro", 0))
        cv.hline(px0 + 1, px0 + 7, 25, c("kawara", 3))
        # Glowing rune carved into pillar
        cv.vline(px0 + 3, 16, 22, c("blue", 4))
        cv.px(px0 + 4, 18, c("glass", 6))
        cv.px(px0 + 2, 19, c("glass", 5))
        cv.vline(px0 + 3, 29, 36, c("blue", 4))
        cv.px(px0 + 4, 32, c("glass", 6))

    # Branching luminous blue mana ore veins & embedded crystal nodes across obsidian face!
    vein_paths = [
        [(10, 16), (13, 18), (16, 21), (19, 24), (21, 28), (22, 33), (20, 38), (18, 42)],
        [(16, 21), (13, 25), (11, 29), (12, 34)],
        [(49, 15), (46, 19), (43, 22), (40, 27), (41, 32), (44, 37), (46, 42)],
        [(43, 22), (48, 25), (51, 29), (50, 34)],
    ]
    for path in vein_paths:
        for i in range(len(path) - 1):
            x0, y0 = path[i]
            x1, y1 = path[i + 1]
            steps = max(abs(x1 - x0), abs(y1 - y0), 1)
            for s in range(steps + 1):
                vx = round(x0 + (x1 - x0) * s / steps)
                vy = round(y0 + (y1 - y0) * s / steps)
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    old = cv.get(vx + dx, vy + dy)
                    if old not in (c("glass", 6), c("glass", 5), c("white", 6), c("blue", 4)):
                        cv.px(vx + dx, vy + dy, c("navy", 2))
                cv.px(vx, vy, c("blue", 4) if (s % 3 == 1) else c("glass", 5))
                if s == 0 and i % 2 == 1:
                    # 2x2 embedded raw mana crystal pocket at branch node!
                    cv.rect(vx, vy, vx + 2, vy + 2, c("glass", 6))
                    cv.px(vx, vy, c("white", 6))

    # Center iron sconce with glowing blue mana crystal cluster (cx=32, y=19..33)
    # Ambient glow behind sconce
    cv.ellipse_fill(32, 23, 6, 6, c("navy", 2))
    cv.ellipse_fill(32, 23, 4, 4, c("blue", 2))
    # Crystal torch flame/shard
    cv.vline(32, 17, 25, c("white", 6))
    cv.vline(31, 19, 25, c("glass", 6))
    cv.vline(33, 19, 25, c("blue", 4))
    cv.px(30, 21, c("glass", 5))
    cv.px(34, 21, c("blue", 3))
    # Iron bracket
    cv.hline(29, 36, 25, c("steel", 3))
    cv.hline(30, 35, 26, c("kuro", 1))
    cv.vline(32, 26, 32, c("steel", 2))
    cv.px(32, 32, c("steel", 4))

    # Jagged basal obsidian plinth + protruding mana crystal cluster at base + shadow
    cv.rect(0, 43, 64, 46, c("kuro", 1))
    cv.hline(0, 64, 43, c("kawara", 2))
    # Small crystal cluster at bottom-left foot (x=12..17, y=40..46)
    cv.vline(14, 39, 46, c("glass", 6))
    cv.vline(15, 40, 46, c("blue", 4))
    cv.vline(13, 41, 46, c("blue", 5))
    cv.px(14, 39, c("white", 6))
    cv.rect(0, 46, 64, 48, c("asphalt", 0))
    return cv


# ---------------------------------------------------------------------------
# 3. hg-in-mana-orb-chamber (structure, 4x4 = 64x64)
# ---------------------------------------------------------------------------
def make_mana_orb_chamber() -> Canvas:
    cv = Canvas(4, 4)  # 64x64

    # Ground contact shadow under octagonal platform
    for y in range(28, 63):
        cut = max(0, 12 - (y - 28)) + max(0, (y - 51))
        cv.drop_shadow(4 + cut, y, 62 - max(0, cut - 2), y + 1, c("asphalt", 0))

    # Lower octagonal stepped platform deck (top plane y=24..52, front risers y=52..61)
    for y in range(24, 53):
        # Chamfered top & bottom corners for crisp 3/4 octagon
        chamfer_top = max(0, 34 - y)
        chamfer_bot = max(0, y - 43)
        cut = max(chamfer_top, chamfer_bot)
        xa, xb = 3 + cut, 61 - cut
        for x in range(xa, xb):
            if x in (xa, xb - 1) or y in (24, 52):
                cv.px(x, y, c("kuro", 1))
            elif y == 25 or x == xa + 1:
                cv.px(x, y, c("coolwhite", 5))
            else:
                # Brushed light composite deck with subtle radial panel seams
                col = c("coolwhite", 3 if ((x + y) % 13 == 0) else 4)
                if abs(x - 32) == 1 or abs(y - 38) == 1:
                    col = c("steel", 3)
                cv.px(x, y, col)

    # Front 3/4 octagonal vertical skirt & central entry steps (y=52..61)
    for y in range(52, 61):
        cut = max(0, 9 - (60 - y) // 2)
        xa, xb = 3 + cut, 61 - cut
        for x in range(xa, xb):
            if x in (xa, xb - 1) or y == 60:
                cv.px(x, y, c("kuro", 0))
            elif y == 52:
                cv.px(x, y, c("white", 6))
            elif y == 55:
                # Glowing blue platform perimeter strip!
                cv.px(x, y, c("glass", 5 if (x % 4 != 0) else 6))
            else:
                cv.px(x, y, c("steel", 2 if x < 32 else 1))

    # Central protruding front 2-step stair (x=22..42, y=50..62)
    cv.outline_box(22, 51, 42, 57, c("coolwhite", 3), c("steel", 1), hi=c("white", 6), sh=c("steel", 2))
    cv.hline(24, 40, 54, c("glass", 5))
    cv.outline_box(20, 56, 44, 62, c("coolwhite", 2), c("kuro", 0), hi=c("coolwhite", 5), sh=c("steel", 1))
    cv.hline(23, 41, 59, c("blue", 4))

    # Glowing cyan mana circuit ring & diagonal conduits inlaid on deck around center (cx=32, cy=36)
    for y in range(26, 50):
        for x in range(8, 56):
            dx, dy = (x - 32) / 1.0, (y - 36) / 0.62
            dist = math.hypot(dx, dy)
            if 16.2 <= dist <= 17.8:
                cv.px(x, y, c("glass", 5 if (x + y) % 2 == 0 else 4))
            elif 11.5 <= dist <= 12.8:
                cv.px(x, y, c("blue", 4))

    # Elevated central dais cradle under the Mana Orb (cx=32, cy=34)
    cv.ellipse_fill(32, 36, 12, 6, c("kuro", 0))
    cv.ellipse_fill(32, 34, 12, 6, c("steel", 2))
    cv.ellipse_fill(32, 33, 10, 5, c("steel", 4))
    cv.ellipse_fill(32, 33, 8, 4, c("blue", 2))
    cv.ellipse_fill(32, 33, 6, 3, c("glass", 5))

    # Rear claw prongs behind orb
    for px0 in (22, 41):
        cv.vline(px0, 14, 30, c("steel", 2))
        cv.vline(px0 + 1, 15, 30, c("yellow", 3))
        cv.px(px0, 13, c("yellow", 5))

    # GIANT AWAKENING MANA CRYSTAL ORB (cx=32, cy=20, r=13)
    ocx, ocy, orad = 32, 20, 13.0
    for y in range(int(ocy - orad - 1), int(ocy + orad + 2)):
        for x in range(int(ocx - orad - 1), int(ocx + orad + 2)):
            dx, dy = x - ocx, y - ocy
            d = math.hypot(dx, dy)
            if d > orad:
                continue
            if d > orad - 1.15:
                # Material-colored deep navy/ sapphire rim (lighter top-left, darker bottom-right)
                cv.px(x, y, c("blue", 2) if (dx + dy < -2) else c("navy", 0))
                continue
            # Lit from top-left (-5, -5) plus internal swirling mana core
            ld = math.hypot(dx + 4.5, dy + 4.8)
            core_d = math.hypot(dx - 1.0 * math.sin(dy * 0.45), dy * 0.85)
            if ld < 3.2:
                col = c("white", 6)
            elif ld < 5.6:
                col = c("glass", 6)
            elif core_d < 4.5:
                col = c("glass", 5 if (x + y) % 2 == 0 else 6)
            elif d < 8.5:
                col = c("blue", 4 if (dx + dy < 3) else 3)
            elif d < 10.8:
                col = c("blue", 3 if (dx + dy < 0) else 2)
            else:
                # Bottom-right internal refraction bounce glow!
                col = c("glass", 4) if (dx > 3 and dy > 3 and d > 10.2) else c("navy", 2)
            cv.px(x, y, col)

    # Golden S-Rank resonance calibration ring hugging the orb equator + front claw prongs
    for x in range(18, 47):
        ry = int(round(21 + 3.8 * math.sin((x - 18) / 28.0 * math.pi)))
        cv.px(x, ry, c("yellow", 5 if x < 34 else 3))
        cv.px(x, ry + 1, c("yellow", 2))
    # Front claw prongs gripping lower half of orb
    for sign in (-1, 1):
        bx = 32 + sign * 10
        cv.vline(bx, 24, 34, c("steel", 4 if sign < 0 else 2))
        cv.vline(bx + sign, 26, 35, c("kuro", 1))
        cv.px(bx - sign, 23, c("yellow", 5))
        cv.px(bx, 23, c("yellow", 4))

    # Floating mana sparkles around orb crown
    for sx, sy, sc in ((17, 10, c("glass", 6)), (46, 9, c("white", 6)), (25, 5, c("glass", 5)), (40, 6, c("blue", 5))):
        cv.px(sx, sy, sc)
        cv.px(sx + 1, sy, c("blue", 4))

    # Left & Right 3/4 Measurement Readout Consoles (x=5..18 and x=46..59, y=31..50)
    for side, cx0 in ((-1, 5), (1, 46)):
        cx1 = cx0 + 13
        # Console stand & base
        cv.outline_box(cx0 + 2, 41, cx1 - 2, 50, c("steel", 2), c("kuro", 0), hi=c("steel", 4))
        cv.vline(cx0 + 6, 42, 49, c("glass", 5))
        # Angled 3/4 monitor & keypad head (y=30..42)
        cv.outline_box(cx0, 30, cx1, 42, c("coolwhite", 4), c("steel", 0), hi=c("white", 6), sh=c("steel", 2))
        # Dark diagnostic screen (y=32..38)
        cv.rect(cx0 + 2, 32, cx1 - 2, 38, c("ink", 0))
        if side < 0:
            # Left screen: S-Rank mana spike waveform
            for i, hgt in enumerate((1, 2, 4, 5, 3, 5, 2, 3, 4)):
                cv.vline(cx0 + 2 + i, 38 - hgt, 38, c("glass", 5 if hgt < 5 else 6))
            cv.px(cx0 + 5, 33, c("yellow", 5))
        else:
            # Right screen: S-tier gauge bars (green / cyan / gold / red)
            cv.hline(cx0 + 3, cx0 + 10, 33, c("yellow", 5))
            cv.hline(cx0 + 3, cx0 + 9, 35, c("glass", 5))
            cv.hline(cx0 + 3, cx0 + 8, 37, c("green", 4))
        # Keypad buttons on slanted deck (y=39..41)
        cv.px(cx0 + 3, 39, c("green", 4))
        cv.px(cx0 + 5, 39, c("yellow", 4))
        cv.px(cx0 + 7, 39, c("red", 4))
        cv.hline(cx0 + 3, cx1 - 3, 40, c("steel", 3))
        # Heavy power cable snaking into central dais
        cable_x0 = cx1 if side < 0 else cx0 - 4
        cv.hline(cable_x0, cable_x0 + 4, 45, c("kuro", 1))
        cv.hline(cable_x0, cable_x0 + 4, 46, c("blue", 4))

    return cv


# ---------------------------------------------------------------------------
# 4. hg-in-reception-counter (tall_furniture, 5x3 = 80x48)
# ---------------------------------------------------------------------------
def make_reception_counter() -> Canvas:
    cv = Canvas(5, 3)  # 80x48

    # Ground contact shadow
    cv.drop_shadow(4, 44, 78, 47, c("asphalt", 0))
    cv.drop_shadow(76, 22, 79, 46, c("asphalt", 0))

    # Main counter body with beveled side wings (x=3..77, y=15..45)
    # 3/4 Top white marble countertop (y=15..27)
    cv.outline_box(3, 15, 77, 27, c("coolwhite", 5), c("steel", 1), hi=c("white", 6), sh=c("coolwhite", 3))
    dither_marble(cv, 5, 17, 75, 25, light=True)
    # Brushed steel front bullnose edge (y=25..28)
    cv.hline(3, 77, 25, c("white", 6))
    cv.hline(3, 77, 26, c("coolwhite", 3))
    cv.hline(3, 77, 27, c("steel", 1))

    # Front architectural facade (y=28..45)
    cv.rect(4, 28, 76, 44, c("coolwhite", 3))
    cv.vline(3, 16, 45, c("steel", 1))
    cv.vline(4, 28, 44, c("coolwhite", 5))
    cv.vline(75, 28, 44, c("coolwhite", 1))
    cv.vline(76, 16, 45, c("steel", 0))

    # Glowing horizontal cyan LED strip under counter lip (y=28..30)
    cv.hline(5, 75, 28, c("navy", 2))
    cv.hline(5, 75, 29, c("glass", 5))
    for x in range(8, 73, 10):
        cv.hline(x, x + 4, 29, c("white", 6))

    # Left & Right recessed architectural front panels (x=7..26, x=54..73)
    for px0, px1 in ((7, 27), (53, 73)):
        cv.outline_box(px0, 31, px1, 41, c("coolwhite", 4), c("coolwhite", 1), hi=c("white", 5), sh=c("coolwhite", 2))
        cv.hline(px0 + 3, px1 - 3, 36, c("glass", 4))

    # Center Royal Navy Guild Emblem Panel (x=29..51, y=30..42)
    cv.outline_box(29, 30, 51, 42, c("navy", 1), c("steel", 0), hi=c("blue", 3), sh=c("navy", 0))
    cv.vline(30, 31, 41, c("yellow", 3))
    cv.vline(49, 31, 41, c("yellow", 3))
    draw_guild_crest_small(cv, 40, 36)

    # Dark steel recessed kickplate plinth (y=42..45)
    cv.rect(4, 42, 76, 45, c("kuro", 1))
    cv.hline(4, 76, 42, c("steel", 3))
    cv.hline(4, 76, 44, c("kuro", 0))

    # --- TOP SURFACE PROPS (projecting up to y=4..25 for crisp 3/4 silhouette) ---

    # 1) Left: Dual Gate Assignment Monitors (x=7..30, y=5..22)
    # Monitor 1 (angled left, rear/3-4 housing + glowing top/side edge + front customer sub-ticker)
    cv.outline_box(7, 6, 18, 17, c("steel", 2), c("kuro", 0), hi=c("steel", 4), sh=c("steel", 1))
    # Customer-facing Gate Alert Mini-Display mounted on back of Monitor 1!
    cv.rect(9, 8, 16, 14, c("ink", 0))
    cv.hline(10, 15, 9, c("red", 4))     # Red Gate alert bar
    cv.hline(10, 14, 11, c("glass", 5))  # B-Rank gate bar
    cv.hline(10, 13, 13, c("green", 4))  # Clear status
    # Stand arm & base
    cv.rect(11, 17, 14, 20, c("steel", 1))
    cv.rect(9, 19, 16, 21, c("steel", 3))

    # Monitor 2 (beside it, x=19..30, y=5..16)
    cv.outline_box(19, 5, 30, 16, c("steel", 2), c("kuro", 0), hi=c("steel", 5), sh=c("steel", 1))
    cv.rect(21, 7, 28, 13, c("navy", 1))
    # Radar map on sub-screen
    cv.ellipse_fill(24, 10, 2.5, 2.0, c("blue", 3))
    cv.px(24, 10, c("glass", 6))
    cv.px(26, 9, c("red", 4))
    cv.rect(23, 16, 26, 19, c("steel", 1))
    cv.rect(21, 18, 28, 20, c("steel", 3))
    # Staff keyboard tucked behind monitors on inner desk edge
    cv.rect(11, 21, 26, 24, c("kuro", 2))
    for kx in range(12, 25, 2):
        cv.px(kx, 22, c("steel", 4))

    # 2) Center: Hunter License Card Terminal & Biometric Mana Scanner (x=34..49, y=12..24)
    cv.outline_box(34, 14, 48, 23, c("steel", 2), c("kuro", 0), hi=c("steel", 5), sh=c("steel", 1))
    # Glowing cyan biometric palm/mana pad
    cv.rect(36, 16, 42, 21, c("blue", 2))
    cv.rect(37, 17, 41, 20, c("glass", 5))
    cv.px(38, 18, c("white", 6))
    # S-Rank Gold Hunter License Card inserted upright in slot!
    cv.outline_box(43, 11, 47, 17, c("yellow", 4), c("yellow", 1), hi=c("yellow", 5))
    cv.px(44, 13, c("glass", 6))
    cv.hline(43, 47, 17, c("kuro", 0))  # card slot
    cv.px(44, 19, c("green", 4))  # verified LED
    cv.px(46, 19, c("yellow", 4))

    # 3) Right: Translucent Cyan Bulletproof Teller Partition + Intercom + Raid Brochures (x=52..74, y=7..24)
    # Framed pale-cyan glass teller guard with open pass-through slot at bottom (x=52..66, y=7..20)
    cv.rect(53, 8, 65, 18, c("glass", 5))
    cv.rect(54, 9, 64, 17, c("glass", 6))
    for d in range(6):
        cv.px(55 + d, 10 + d, c("white", 6))
    cv.hline(52, 66, 7, c("steel", 4))
    cv.vline(52, 7, 21, c("steel", 2))
    cv.vline(65, 7, 21, c("steel", 2))
    # Pass-through document slot under glass + circular brass talk-grille
    cv.hline(54, 64, 18, c("steel", 3))
    cv.rect(55, 19, 63, 21, c("coolwhite", 2))
    cv.ellipse_fill(59, 13, 1.8, 1.8, c("steel", 3))
    cv.px(59, 13, c("kuro", 1))
    # Neat stack of Guild Registration & Gate Insurance brochures on far right (x=68..74, y=17..23)
    cv.outline_box(68, 17, 74, 23, c("white", 6), c("coolwhite", 1))
    cv.hline(69, 73, 18, c("blue", 4))
    cv.hline(69, 73, 20, c("coolwhite", 3))

    return cv


# ---------------------------------------------------------------------------
# 5. hg-in-raid-holo-table (low_furniture, 4x3 = 64x48)
# ---------------------------------------------------------------------------
def make_raid_holo_table() -> Canvas:
    cv = Canvas(4, 3)  # 64x48

    # Ground contact shadow under oval tactical table
    cv.ellipse_fill(32, 42, 27, 5, c("asphalt", 0))

    # Heavy armored steel twin pedestal legs + central projector core (y=31..44)
    cv.outline_box(13, 33, 22, 43, c("steel", 2), c("kuro", 0), hi=c("steel", 4))
    cv.outline_box(42, 33, 51, 43, c("steel", 1), c("kuro", 0), hi=c("steel", 3))
    cv.outline_box(23, 34, 41, 44, c("kuro", 2), c("kuro", 0), hi=c("steel", 3))
    # Red power core indicator strip on base
    cv.hline(26, 38, 39, c("red", 3))
    cv.hline(28, 36, 39, c("orange", 4))

    # Oval/Octagonal 3/4 Tactical Briefing Tabletop (cx=32, cy=28, rx=28, ry=10.5)
    # Table skirt / front thickness (y=28..35)
    for y in range(20, 36):
        for x in range(3, 61):
            dx = (x - 32) / 28.0
            dy_top = (y - 27.0) / 10.0
            dy_bot = (y - 31.0) / 10.0
            in_top = (dx * dx + dy_top * dy_top) <= 1.0
            in_bot = (dx * dx + dy_bot * dy_bot) <= 1.0 and y >= 27
            if in_top:
                dist = math.hypot(dx, dy_top)
                if dist > 0.92:
                    cv.px(x, y, c("kuro", 0))
                elif dist > 0.82:
                    cv.px(x, y, c("steel", 4 if (x + y < 58) else 2))
                elif dist > 0.58:
                    # Tactical dark slate deck ring with warm red bounce near emitter
                    cv.px(x, y, c("kuro", 3 if y < 27 else 2))
                elif dist > 0.50:
                    # Glowing crimson emitter bezel ring!
                    cv.px(x, y, c("red", 4 if (x + y) % 2 == 0 else 3))
                else:
                    # Deep holographic projector lens well
                    cv.px(x, y, c("red", 0) if dist > 0.28 else c("maple", 1))
            elif in_bot:
                dist_b = math.hypot(dx, dy_bot)
                if dist_b > 0.92 or y == 35:
                    cv.px(x, y, c("kuro", 0))
                elif abs(y - 31) == 0 and abs(x - 32) < 22:
                    cv.px(x, y, c("red", 3))
                else:
                    cv.px(x, y, c("steel", 2 if x < 32 else 1))

    # 6 Raid Squad Datapad Stations arranged around the outer table rim
    pads = [(9, 25), (17, 32), (31, 34), (45, 32), (53, 25), (17, 20), (45, 20)]
    for px0, py0 in pads:
        cv.rect(px0 - 2, py0 - 1, px0 + 3, py0 + 2, c("steel", 4))
        cv.rect(px0 - 1, py0 - 1, px0 + 2, py0 + 1, c("glass", 5))
        cv.px(px0 + 2, py0, c("red", 4))

    # --- 3D RED GATE HOLOGRAM TERRAIN & PORTAL VORTEX (projecting up to y=3..29) ---
    # Holographic scan-grid ellipse on emitter bed (cx=32, cy=26)
    for x in range(19, 46):
        if x % 3 == 0:
            cv.vline(x, 23, 30, c("red", 2))
    for y in (24, 27, 29):
        cv.hline(19, 45, y, c("red", 2))

    # 3D Stepped wireframe Red Dungeon Mountain Peaks (left peak x=23, center boss spire x=32, right ridge x=40)
    peaks = [
        (23, 27, 5, 9),   # left crag
        (40, 27, 5, 10),  # right crag
        (32, 26, 7, 14),  # central dungeon citadel peak
    ]
    for pcx, pby, prx, ph in peaks:
        for dy in range(ph):
            y = pby - dy
            hw = max(1, round(prx * (1.0 - dy / (ph + 1.0))))
            # Scanline / wireframe look: alternating bright & deep crimson layers
            fill_c = c("red", 3 if dy % 2 == 0 else 2)
            edge_c = c("orange", 4) if dy % 2 == 0 else c("red", 4)
            cv.hline(pcx - hw, pcx + hw + 1, y, fill_c)
            cv.px(pcx - hw, y, edge_c)
            cv.px(pcx + hw, y, c("red", 4))
        cv.px(pcx, pby - ph, c("yellow", 5))

    # Hovering S-Rank RED GATE VORTEX PORTAL above the central spire (cx=32, cy=9, rx=7, ry=6)
    cv.ellipse_fill(32, 9, 7.5, 5.5, c("red", 1))
    cv.ellipse_fill(32, 9, 6.0, 4.3, c("red", 3))
    cv.ellipse_fill(32, 9, 4.2, 3.0, c("orange", 4))
    cv.ellipse_fill(32, 9, 2.3, 1.8, c("yellow", 5))
    cv.px(32, 9, c("white", 6))
    # Swirling portal sparks & tactical target reticle brackets around vortex!
    for bx, by in ((23, 5), (41, 5), (23, 13), (41, 13)):
        cv.px(bx, by, c("orange", 5))
        cv.px(bx + (1 if bx < 32 else -1), by, c("red", 4))
        cv.px(bx, by + (1 if by < 9 else -1), c("red", 4))
    # Vertical projection light rays from emitter up to gate
    for lx in (25, 32, 39):
        for ly in range(14, 25, 2):
            cv.px(lx, ly, c("red", 4 if lx != 32 else 5))

    return cv


# ---------------------------------------------------------------------------
# 6. hg-in-artifact-glass-case (tall_furniture, 4x3 = 64x48)
# ---------------------------------------------------------------------------
def make_artifact_glass_case() -> Canvas:
    cv = Canvas(4, 3)  # 64x48

    # Ground contact shadow
    cv.drop_shadow(4, 44, 61, 47, c("asphalt", 0))
    cv.drop_shadow(59, 10, 62, 46, c("asphalt", 0))

    # Top 3/4 Reinforced Vault Canopy (x=3..60, y=2..12)
    cv.outline_box(3, 2, 60, 11, c("kuro", 2), c("kuro", 0), hi=c("steel", 4), sh=c("kuro", 1))
    # Top inset brass trim & recessed ceiling vent
    cv.outline_box(6, 4, 57, 9, c("steel", 2), c("yellow", 2), hi=c("yellow", 4))
    # Front canopy fascia with 3 downward spotlight lenses (y=10..12)
    cv.hline(3, 60, 10, c("yellow", 3))
    cv.hline(3, 60, 11, c("kuro", 0))
    for lx in (14, 31, 49):
        cv.hline(lx - 2, lx + 3, 11, c("white", 6))
        cv.hline(lx - 3, lx + 4, 12, c("glass", 5))

    # Interior velvet backdrop & 3 display bays (x=5..58, y=12..34)
    cv.rect(5, 12, 58, 34, c("navy", 0))
    # Subtle spotlight cones behind each of the 3 artifacts
    for lx in (14, 31, 49):
        for dy in range(1, 18):
            hw = 2 + dy // 3
            cv.hline(lx - hw, lx + hw + 1, 12 + dy, c("navy", 1 if dy < 11 else 0))

    # Velvet display deck floor inside glass case (y=29..34) + 3 stepped pedestals
    cv.rect(5, 30, 58, 34, c("maple", 1))
    cv.hline(5, 58, 30, c("maple", 3))
    for px0, px1 in ((8, 20), (25, 38), (43, 55)):
        cv.outline_box(px0, 28, px1, 33, c("kuro", 2), c("kuro", 0), hi=c("yellow", 3))

    # --- ARTIFACT 1 (Left, cx=14): S-Rank Luminous Mana Greatsword ---
    # Glowing cyan aura
    cv.vline(13, 14, 26, c("blue", 3))
    cv.vline(15, 14, 26, c("blue", 3))
    # Radiant blade
    cv.vline(14, 13, 25, c("white", 6))
    cv.px(14, 13, c("glass", 6))
    cv.px(13, 15, c("glass", 5))
    cv.px(15, 16, c("glass", 5))
    # Winged golden crossguard + pommel
    cv.hline(11, 18, 24, c("yellow", 4))
    cv.px(11, 23, c("yellow", 5))
    cv.px(17, 23, c("yellow", 5))
    cv.px(14, 24, c("glass", 6))  # mana gem in crossguard
    cv.vline(14, 25, 28, c("maple", 3))
    cv.px(14, 28, c("yellow", 5))

    # --- ARTIFACT 2 (Center, cx=31): Crimson Dragon-Scale Cuirass Armor ---
    # Armor stand pole
    cv.vline(31, 26, 29, c("steel", 3))
    # Pauldrons (shoulders)
    cv.rect(25, 16, 29, 21, c("red", 3))
    cv.hline(25, 29, 16, c("yellow", 4))
    cv.px(25, 15, c("yellow", 5))  # dragon horn spike
    cv.rect(34, 16, 38, 21, c("red", 2))
    cv.hline(34, 38, 16, c("yellow", 3))
    cv.px(37, 15, c("yellow", 4))
    # Chestplate with dragon scale pattern & glowing core gem
    cv.outline_box(27, 16, 36, 26, c("red", 3), c("maple", 0), hi=c("orange", 4), sh=c("maple", 2))
    for sy in (19, 21, 23):
        for sx in range(28, 35, 2):
            cv.px(sx + (sy % 2), sy, c("red", 4))
    # Gold collar & waist tassets + glowing orange dragon heart core
    cv.hline(29, 34, 16, c("yellow", 5))
    cv.rect(30, 18, 33, 21, c("yellow", 4))
    cv.px(31, 19, c("white", 6))
    cv.px(31, 20, c("orange", 5))
    cv.rect(27, 25, 30, 28, c("maple", 2))
    cv.rect(33, 25, 36, 28, c("maple", 2))

    # --- ARTIFACT 3 (Right, cx=49): Ancient S-Rank Floating Grimoire ---
    # Brass lectern stand
    cv.vline(49, 24, 29, c("yellow", 3))
    cv.hline(46, 53, 24, c("yellow", 2))
    # Open spellbook covers (purple/crimson leather + gold corners)
    cv.outline_box(44, 17, 55, 24, c("pink", 1), c("ink", 0), hi=c("yellow", 4))
    # Open glowing parchment pages (left & right page)
    cv.rect(45, 18, 49, 23, c("cream", 6))
    cv.rect(50, 18, 54, 23, c("cream", 5))
    cv.vline(49, 18, 23, c("cha", 3))  # spine crease
    # Glowing arcane runes & rising mana motes above grimoire!
    cv.px(46, 19, c("teal", 4))
    cv.px(47, 21, c("blue", 4))
    cv.px(51, 19, c("yellow", 4))
    cv.px(52, 21, c("teal", 4))
    cv.px(48, 15, c("glass", 6))
    cv.px(51, 14, c("yellow", 5))
    cv.px(49, 13, c("white", 6))

    # Bulletproof Glass mullions, front corner pillars & diagonal glass glare!
    cv.vline(4, 11, 34, c("steel", 2))
    cv.vline(5, 12, 34, c("glass", 5))
    cv.vline(58, 12, 34, c("glass", 4))
    cv.vline(59, 11, 34, c("steel", 1))
    # Internal glass divider mullions between the 3 bays
    for mx in (22, 40):
        cv.vline(mx, 12, 34, c("glass", 3))
        cv.vline(mx + 1, 12, 34, c("steel", 1))
    # Crisp diagonal bulletproof glass specular highlights (never heavy X across whole pane)
    for gx, gy in ((8, 14), (19, 24), (26, 14), (44, 14), (54, 25)):
        for d in range(4):
            cv.px(gx + d, gy + d, c("white", 6) if d == 1 else c("glass", 6))

    # Lower Heavy Vault Cabinet Base (x=3..60, y=34..45)
    cv.outline_box(3, 34, 60, 45, c("kuro", 2), c("kuro", 0), hi=c("steel", 4), sh=c("kuro", 1))
    # 3 Brass artifact plaques + laser security status bar
    for px0 in (9, 26, 44):
        cv.rect(px0, 36, px0 + 10, 39, c("yellow", 4))
        cv.hline(px0 + 1, px0 + 9, 37, c("yellow", 2))
        cv.outline_box(px0 - 1, 40, px0 + 11, 44, c("steel", 1), c("kuro", 0))
    # Electronic biometric lock pad on right pillar (x=56..59, y=22..28)
    cv.outline_box(56, 22, 60, 28, c("kuro", 1), c("kuro", 0), hi=c("steel", 3))
    cv.px(57, 24, c("green", 4))
    cv.px(58, 24, c("glass", 5))
    cv.px(57, 26, c("red", 4))

    return cv


# ---------------------------------------------------------------------------
# 7. hg-in-healing-pod (tall_furniture, 3x3 = 48x48)
# ---------------------------------------------------------------------------
def make_healing_pod() -> Canvas:
    cv = Canvas(3, 3)  # 48x48

    # Ground contact shadow under horizontal/angled 3/4 capsule bed
    cv.drop_shadow(4, 42, 46, 46, c("asphalt", 0))
    cv.drop_shadow(43, 20, 46, 44, c("asphalt", 0))

    # Left/Rear Bio-Monitor & Mana Infusion Head Tower (x=3..44, y=4..19)
    # Recessed 3/4 top deck of head console (y=4..9) + front instrument panel (y=9..18)
    cv.outline_box(6, 4, 42, 10, c("coolwhite", 5), c("steel", 1), hi=c("white", 6))
    cv.outline_box(6, 9, 42, 18, c("coolwhite", 3), c("steel", 0), hi=c("coolwhite", 5), sh=c("steel", 2))
    # Twin glowing Mana Solution Reservoir Cylinders on top-left & top-right!
    for tx0 in (8, 34):
        cv.outline_box(tx0, 2, tx0 + 6, 15, c("teal", 3), c("teal", 0), hi=c("glass", 6), sh=c("teal", 1))
        cv.vline(tx0 + 1, 4, 14, c("white", 6))
        cv.vline(tx0 + 3, 4, 14, c("green", 4))
        cv.hline(tx0, tx0 + 6, 2, c("steel", 4))
    # Central Vitals ECG Monitor (x=16..32, y=6..15)
    cv.outline_box(16, 6, 32, 15, c("kuro", 1), c("kuro", 0), hi=c("steel", 3))
    cv.rect(17, 7, 31, 14, c("ink", 0))
    ecg_y = [11, 11, 10, 12, 8, 13, 10, 11, 11, 9, 11, 11, 10, 11]
    for idx, ey in enumerate(ecg_y):
        cv.px(17 + idx, ey, c("green", 5 if ey <= 9 else 4))
    cv.hline(18, 29, 13, c("glass", 5))

    # --- 3/4 CYLINDRICAL REGENERATION BED CAPSULE (x=3..45, y=15..35) ---
    # Side curved steel end-caps (head bolster on left x=3..9, foot dome on right x=39..45)
    cv.outline_box(3, 17, 9, 35, c("coolwhite", 4), c("steel", 0), hi=c("white", 6), sh=c("coolwhite", 2))
    cv.vline(5, 19, 33, c("teal", 4))
    cv.outline_box(39, 17, 45, 35, c("coolwhite", 3), c("steel", 0), hi=c("coolwhite", 5), sh=c("steel", 2))
    cv.vline(42, 19, 33, c("teal", 3))

    # Arched Transparent Capsule Canopy filled with Luminous Green-Cyan Mana Fluid (x=8..40, y=15..35)
    for y in range(15, 35):
        inset = 2 if y == 15 else (1 if y == 16 else 0)
        xa, xb = 8 + inset, 40 - inset
        for x in range(xa, xb):
            if y == 15:
                cv.px(x, y, c("steel", 2))
            elif y == 16:
                cv.px(x, y, c("white", 6))
            elif y <= 19:
                # Curved 3/4 top glass canopy + pale cyan mana mist above liquid line
                cv.px(x, y, c("glass", 6 if (y == 17 and x < 28) else 5))
            else:
                # Glowing green-cyan regenerative mana bath
                wave = int(round(0.7 * math.sin(x * 0.4)))
                if y == 20 + wave:
                    cv.px(x, y, c("white", 6) if x % 3 != 0 else c("green", 5))
                elif y < 26:
                    cv.px(x, y, c("teal", 4 if (x + y) % 4 != 0 else 5))
                elif y < 31:
                    cv.px(x, y, c("green", 3 if x < 30 else 2))
                else:
                    cv.px(x, y, c("teal", 2 if x < 28 else 1))

    # Reclining ergonomic bed mattress, pillow & oxygen mask inside the horizontal capsule!
    # Head pillow on left (x=10..17, y=23..28) + breather mask dome + reclined body pad (x=17..36, y=26..31)
    cv.outline_box(10, 23, 17, 29, c("coolwhite", 5), c("teal", 2), hi=c("white", 6))
    cv.ellipse_fill(14, 25, 2.2, 1.8, c("glass", 6))  # oxygen/mana mask
    cv.rect(17, 26, 36, 31, c("teal", 1))
    cv.hline(17, 36, 26, c("teal", 3))
    cv.hline(18, 34, 27, c("green", 4))

    # Rising healing mana bubbles
    for bx, by in ((12, 21), (19, 24), (22, 22), (26, 29), (29, 23), (33, 25), (37, 22)):
        cv.px(bx, by, c("white", 6))
        cv.px(bx, by + 1, c("green", 5))

    # Curved steel canopy hinge ring at x=24 + bright 3/4 glass specular highlight
    cv.vline(24, 15, 20, c("steel", 4))
    cv.vline(24, 31, 35, c("steel", 2))
    cv.hline(11, 22, 17, c("white", 6))
    cv.hline(26, 35, 17, c("white", 6))

    # Heavy Medical Bed Base Chassis (x=3..45, y=34..44)
    cv.outline_box(3, 34, 45, 44, c("coolwhite", 4), c("steel", 0), hi=c("white", 6), sh=c("coolwhite", 2))
    cv.outline_box(8, 37, 32, 42, c("kuro", 1), c("kuro", 0))
    cv.hline(10, 29, 39, c("green", 4))
    cv.hline(10, 23, 40, c("glass", 5))
    cv.outline_box(34, 37, 41, 42, c("orange", 4), c("orange", 1), hi=c("yellow", 5))
    cv.rect(6, 43, 13, 45, c("kuro", 0))
    cv.rect(35, 43, 42, 45, c("kuro", 0))

    return cv


# ---------------------------------------------------------------------------
# 8. hg-in-quest-board (tall_furniture, 4x3 = 64x48)
# ---------------------------------------------------------------------------
def make_quest_board() -> Canvas:
    cv = Canvas(4, 3)  # 64x48

    # Ground contact shadow under twin trestle feet
    cv.drop_shadow(3, 44, 15, 47, c("asphalt", 0))
    cv.drop_shadow(51, 44, 63, 47, c("asphalt", 0))
    cv.drop_shadow(10, 45, 56, 47, c("asphalt", 0))

    # Overhanging 3/4 Pitched Darkwood & Brass Guild Canopy Roof (x=2..62, y=2..11)
    cv.roof_shingles(2, 2, 62, 9, ramp="darkwood", dark_i=1, mid_i=3, light_i=5, step_y=3, step_x=8)
    cv.hline(2, 62, 2, c("wood", 5))
    cv.vline(2, 2, 10, c("darkwood", 0))
    cv.vline(61, 2, 10, c("darkwood", 0))
    # Brass fascia band with S~E rank header emblem (y=8..11)
    cv.rect(2, 8, 62, 11, c("darkwood", 1))
    cv.hline(3, 61, 8, c("yellow", 4))
    cv.hline(2, 62, 10, c("darkwood", 0))
    # Center Guild Emblem medallion on roof fascia
    cv.outline_box(27, 4, 37, 11, c("navy", 1), c("yellow", 3), hi=c("yellow", 5))
    cv.vline(32, 5, 10, c("yellow", 5))
    cv.hline(29, 35, 7, c("yellow", 4))

    # Main Heavy Timber Frame & Cork Bulletin Board (x=4..60, y=11..36)
    cv.outline_box(4, 11, 60, 36, c("darkwood", 3), c("darkwood", 0), hi=c("wood", 5), sh=c("darkwood", 1))
    # Recessed warm corkboard backing (x=7..57, y=13..34)
    for y in range(13, 34):
        for x in range(7, 57):
            cork = 3 if ((x * 5 + y * 7) % 6 != 0) else 2
            if y == 13:
                cork = 1  # canopy shadow under eaves!
            cv.px(x, y, c("cedar", cork))

    # Vertical brass rank divider strips (S/A zone | B/C zone | D/E & Bounties zone)
    cv.vline(23, 13, 34, c("darkwood", 1))
    cv.vline(41, 13, 34, c("darkwood", 1))

    # --- POSTERS & QUEST NOTICES ---
    # 1) Left Zone (S / A Rank Urgent Subjugation): Crimson & Gold Urgent Raid Poster (x=9..21, y=15..28)
    cv.drop_shadow(10, 16, 22, 29, c("darkwood", 1))
    cv.outline_box(9, 15, 21, 28, c("cream", 5), c("red", 2), hi=c("cream", 6))
    cv.rect(10, 16, 20, 19, c("red", 3))  # S-RANK header banner
    cv.px(11, 17, c("yellow", 5))
    cv.px(12, 17, c("yellow", 5))
    # Monster boss skull/silhouette box + red wax seal
    cv.rect(11, 20, 16, 24, c("kuro", 2))
    cv.px(12, 21, c("red", 4))
    cv.px(14, 21, c("red", 4))
    cv.hline(11, 19, 25, c("cedar", 2))
    cv.rect(17, 24, 20, 27, c("red", 3))  # wax seal
    cv.px(15, 15, c("yellow", 5))  # gold tack
    # Small A-rank slip below it (x=11..21, y=29..33)
    cv.rect(11, 29, 21, 33, c("kinari", 5))
    cv.hline(12, 20, 30, c("orange", 4))
    cv.hline(12, 19, 31, c("cedar", 3))

    # 2) Center Zone (B / C Rank Gate Clears): Overlapping white, blue & parchment flyers
    # Blue B-Rank Dungeon Gate notice (x=25..33, y=15..23)
    cv.rect(25, 15, 33, 23, c("white", 6))
    cv.hline(25, 33, 15, c("blue", 4))
    cv.hline(26, 32, 16, c("blue", 3))
    cv.hline(26, 31, 18, c("coolwhite", 2))
    cv.hline(26, 32, 20, c("coolwhite", 2))
    cv.px(29, 15, c("red", 4))  # red pin

    # Yellow Bounty Poster (x=34..40, y=16..25)
    cv.rect(34, 16, 40, 25, c("cream", 4))
    cv.rect(35, 18, 39, 21, c("darkwood", 2))  # wanted portrait
    cv.px(37, 19, c("orange", 4))
    cv.hline(35, 39, 23, c("red", 3))
    cv.px(37, 16, c("blue", 4))

    # Wide C-Rank herb/monster part request (x=26..39, y=25..33)
    cv.rect(26, 25, 39, 33, c("white", 5))
    cv.hline(27, 35, 26, c("green", 4))
    cv.hline(27, 38, 28, c("coolwhite", 2))
    cv.hline(27, 36, 30, c("coolwhite", 2))
    cv.px(37, 30, c("red", 3))  # stamp
    cv.px(32, 25, c("yellow", 4))

    # 3) Right Zone (D / E Rank & Wanted Bounties): 4 crisp staggered slips
    cv.rect(43, 15, 50, 22, c("cream", 6))
    cv.hline(44, 49, 16, c("teal", 3))
    cv.hline(44, 49, 18, c("cedar", 3))
    cv.hline(44, 48, 20, c("cedar", 3))
    cv.px(46, 15, c("red", 4))

    cv.rect(51, 15, 56, 23, c("kinari", 4))
    cv.hline(52, 55, 16, c("red", 3))
    cv.rect(52, 18, 55, 21, c("kuro", 2))
    cv.px(53, 15, c("yellow", 5))

    cv.rect(43, 24, 49, 32, c("white", 6))
    cv.hline(44, 48, 25, c("green", 3))
    cv.hline(44, 48, 27, c("coolwhite", 2))
    cv.px(46, 24, c("green", 4))

    cv.rect(50, 25, 56, 33, c("cream", 5))
    cv.hline(51, 55, 26, c("orange", 3))
    cv.hline(51, 55, 28, c("cedar", 2))
    cv.px(54, 31, c("red", 3))

    # Protruding lower tray ledge (y=35..38) with quest tear-off pads & red stamp
    cv.outline_box(3, 35, 61, 38, c("wood", 4), c("darkwood", 0), hi=c("cedar", 5))
    cv.rect(18, 34, 23, 36, c("white", 6))  # tear-off pad
    cv.rect(45, 34, 48, 36, c("red", 4))    # guild ink stamp

    # Twin Heavy Trestle Legs + Lower Crossbar & Flyer Box (y=38..46)
    for lx0 in (5, 53):
        cv.outline_box(lx0, 38, lx0 + 6, 46, c("darkwood", 3), c("darkwood", 0), hi=c("wood", 4))
        # Wide trestle foot shoe
        cv.outline_box(lx0 - 2, 43, lx0 + 8, 46, c("darkwood", 2), c("darkwood", 0), hi=c("wood", 4))
    # Horizontal lower stretcher bar + wooden quest submission drop-box in center!
    cv.rect(11, 40, 53, 43, c("darkwood", 2))
    cv.hline(11, 53, 40, c("wood", 4))
    cv.outline_box(26, 38, 38, 45, c("wood", 3), c("darkwood", 0), hi=c("cedar", 5))
    cv.hline(29, 35, 40, c("darkwood", 0))  # mail slot
    cv.px(32, 42, c("yellow", 4))           # brass padlock

    return cv


# ---------------------------------------------------------------------------
# 9. hg-in-guildmaster-desk (low_furniture, 4x2 = 64x32)
# ---------------------------------------------------------------------------
def make_guildmaster_desk() -> Canvas:
    cv = Canvas(4, 2)  # 64x32

    # Ground contact shadow
    cv.drop_shadow(5, 29, 60, 32, c("asphalt", 0))
    cv.drop_shadow(58, 12, 61, 30, c("asphalt", 0))

    # --- High-Back Tufted Burgundy/Black Leather Executive Chair behind desk (x=23..41, y=1..11) ---
    cv.outline_box(24, 1, 40, 11, c("maple", 2), c("kuro", 0), hi=c("maple", 4))
    # Winged headrest bolsters & brass nailhead trim
    cv.vline(25, 2, 10, c("yellow", 4))
    cv.vline(38, 2, 10, c("yellow", 3))
    # Diamond leather tufting
    for tx in (28, 32, 35):
        for ty in (4, 7):
            cv.px(tx, ty, c("maple", 0))
            cv.px(tx, ty - 1, c("maple", 4))
    # Chair armrests peeking slightly at sides
    cv.rect(22, 7, 25, 10, c("darkwood", 2))
    cv.rect(39, 7, 42, 10, c("darkwood", 2))

    # --- Solid Ebony Wood Executive Desktop (x=4..60, y=9..20) ---
    cv.outline_box(4, 9, 60, 20, c("darkwood", 3), c("darkwood", 0), hi=c("wood", 4), sh=c("darkwood", 1))
    # Rich dark ebony woodgrain + inset gold filigree border
    for y in range(11, 18):
        for x in range(6, 58):
            grain = 2 if ((x + y * 3) % 7 == 0) else 3
            cv.px(x, y, c("darkwood", grain))
    cv.hline(6, 58, 10, c("yellow", 2))
    cv.px(6, 10, c("yellow", 4))
    cv.px(57, 10, c("yellow", 4))
    # Thick carved bullnose front edge of ebony desk (y=18..21)
    cv.hline(4, 60, 18, c("wood", 4))
    cv.hline(4, 60, 19, c("darkwood", 2))
    cv.hline(4, 60, 20, c("darkwood", 0))

    # --- Front Pedestal Cabinets & Kneehole Recess (y=21..30) ---
    # Deep shadow kneehole recess (x=20..44, y=21..29) with chair pedestal base peeking underneath
    cv.rect(20, 21, 44, 29, c("darkwood", 0))
    cv.rect(22, 22, 42, 28, c("kuro", 0))
    # Modesty panel + brass emblem in kneehole
    cv.rect(23, 21, 41, 26, c("darkwood", 1))
    cv.rect(30, 22, 34, 25, c("yellow", 3))
    cv.px(32, 23, c("yellow", 5))
    # Chair caster base peeking at y=27..29
    cv.hline(28, 36, 28, c("steel", 2))

    # Left & Right Heavy Carved Ebony Drawer Pedestals (x=5..21, x=43..59, y=21..30)
    for px0 in (5, 43):
        cv.outline_box(px0, 21, px0 + 16, 30, c("darkwood", 2), c("darkwood", 0), hi=c("darkwood", 4))
        # Two stacked drawers with brass pulls
        cv.outline_box(px0 + 2, 22, px0 + 14, 25, c("darkwood", 3), c("darkwood", 1))
        cv.hline(px0 + 6, px0 + 10, 23, c("yellow", 4))
        cv.outline_box(px0 + 2, 26, px0 + 14, 29, c("darkwood", 3), c("darkwood", 1))
        cv.hline(px0 + 6, px0 + 10, 27, c("yellow", 4))

    # --- DESKTOP PROPS ---
    # 1) Left (x=8..16, y=4..16): Golden Dragon-Slayer Trophy + Guildmaster Brass Nameplate!
    # Marble plinth + golden winged cup/dragon trophy
    cv.rect(9, 13, 15, 16, c("kuro", 1))
    cv.hline(9, 15, 13, c("coolwhite", 4))
    cv.vline(11, 8, 13, c("yellow", 4))
    cv.vline(12, 8, 13, c("yellow", 5))
    cv.hline(9, 15, 7, c("yellow", 5))
    cv.px(8, 6, c("yellow", 4))
    cv.px(15, 6, c("yellow", 4))
    cv.rect(10, 5, 14, 8, c("yellow", 4))
    cv.px(11, 5, c("white", 6))
    # Guildmaster brass nameplate at front-left edge (x=15..23, y=15..18)
    cv.outline_box(15, 15, 23, 18, c("yellow", 4), c("darkwood", 0), hi=c("yellow", 5))

    # 2) Center (x=24..41, y=11..18): Leather Blotter, Open Raid Charter & Mana Crystal Paperweight
    cv.rect(24, 11, 41, 18, c("kuro", 1))
    # Open parchment scroll/ledger
    cv.rect(26, 12, 33, 17, c("cream", 6))
    cv.rect(33, 12, 39, 17, c("cream", 5))
    cv.hline(27, 31, 13, c("cedar", 2))
    cv.hline(27, 32, 15, c("cedar", 2))
    cv.hline(34, 38, 13, c("cedar", 2))
    cv.rect(36, 15, 38, 17, c("red", 4))  # official guildmaster seal!
    # Glowing S-Rank blue mana crystal paperweight + gold fountain pen
    cv.rect(40, 12, 42, 15, c("glass", 6))
    cv.px(40, 12, c("white", 6))
    cv.px(42, 16, c("yellow", 5))
    cv.px(43, 15, c("yellow", 4))

    # 3) Right (x=44..58, y=5..18): Stacked Raid Dossiers + Emerald Banker's Desk Lamp
    cv.outline_box(43, 13, 50, 18, c("navy", 2), c("kuro", 0), hi=c("blue", 4))
    cv.px(46, 15, c("yellow", 4))
    # Emerald-green shade & brass stand Banker's Lamp (x=51..58, y=5..16)
    cv.rect(53, 14, 57, 16, c("yellow", 4))
    cv.vline(55, 9, 14, c("yellow", 3))
    cv.outline_box(51, 5, 58, 10, c("green", 3), c("green", 0), hi=c("green", 5))
    cv.hline(52, 57, 10, c("yellow", 5))  # warm downward lamp glow!

    return cv


# ---------------------------------------------------------------------------
# 10. hg-in-mana-refiner (tall_furniture, 3x3 = 48x48)
# ---------------------------------------------------------------------------
def make_mana_refiner() -> Canvas:
    cv = Canvas(3, 3)  # 48x48

    # Ground contact shadow
    cv.drop_shadow(4, 43, 45, 47, c("asphalt", 0))
    cv.drop_shadow(43, 22, 46, 45, c("asphalt", 0))

    # Heavy Industrial Octagonal Steel Base Chassis (x=4..44, y=34..45)
    cv.outline_box(4, 34, 44, 45, c("steel", 2), c("kuro", 0), hi=c("steel", 4), sh=c("kuro", 1))
    # Yellow/black industrial hazard stripe along lower skirt (y=41..43)
    for x in range(6, 42):
        col = c("yellow", 4) if ((x + 1) // 3) % 2 == 0 else c("kuro", 1)
        cv.px(x, 41, col)
        cv.px(x, 42, c("yellow", 3) if col == c("yellow", 4) else c("kuro", 0))
    # Shock-absorber rubber feet
    for fx in (6, 21, 36):
        cv.rect(fx, 44, fx + 6, 46, c("kuro", 0))

    # --- LEFT UNIT (x=4..16, y=15..35): Raw Mana Ore Hopper & Crusher Chute ---
    # Funnel mouth loaded with raw jagged mana ore stones!
    cv.outline_box(4, 17, 16, 24, c("steel", 3), c("kuro", 0), hi=c("steel", 5))
    # Jagged raw purple/cyan mana crystals heaped in top of hopper (y=13..19)
    ores = [
        (6, 14, 3, 4, c("navy", 3), c("blue", 5)),
        (9, 12, 4, 6, c("blue", 4), c("glass", 6)),
        (12, 14, 3, 4, c("navy", 2), c("blue", 4)),
    ]
    for ox, oy, ow, oh, obase, ohi in ores:
        cv.rect(ox, oy, ox + ow, oy + oh, obase)
        cv.px(ox + 1, oy, c("white", 6))
        cv.vline(ox, oy + 1, oy + oh, ohi)
    # Tapered feed chute & crusher housing into central centrifuge
    cv.outline_box(6, 24, 16, 34, c("steel", 2), c("kuro", 0), hi=c("steel", 4))
    cv.rect(14, 26, 18, 30, c("orange", 3))  # copper feed coupling

    # --- CENTER UNIT (x=16..34, y=3..36): Rotary Centrifuge Extraction Column ---
    # Top drive motor & pressure gauge crown (x=17..33, y=3..12)
    cv.outline_box(17, 3, 33, 12, c("kuro", 2), c("kuro", 0), hi=c("steel", 5), sh=c("kuro", 1))
    # Analog pressure gauge dial on motor front (cx=25, cy=7)
    cv.ellipse_fill(25, 7, 3.2, 3.2, c("kuro", 0))
    cv.ellipse_fill(25, 7, 2.2, 2.2, c("white", 6))
    cv.px(25, 7, c("red", 4))
    cv.px(26, 6, c("red", 3))
    # Top exhaust/pressure relief valve
    cv.rect(23, 1, 27, 4, c("orange", 3))
    cv.hline(22, 28, 1, c("yellow", 4))

    # Tall Armored Glass Centrifuge Cylinder (x=17..33, y=12..34)
    for y in range(12, 34):
        for x in range(17, 33):
            if x in (17, 32):
                cv.px(x, y, c("steel", 1))
            else:
                # High-speed spinning helical vortex of glowing liquid mana!
                helix = math.sin((y - 12) * 0.55 + (x - 25) * 0.35)
                dist_c = abs(x - 24.5)
                if dist_c < 2.2 and helix > -0.2:
                    col = c("white", 6) if helix > 0.45 else c("glass", 6)
                elif helix > 0.25:
                    col = c("glass", 5)
                elif dist_c < 5.0:
                    col = c("blue", 4 if x < 26 else 3)
                else:
                    col = c("blue", 2) if x > 25 else c("glass", 4)
                cv.px(x, y, col)
    # Crisp vertical glass cylinder specular reflection
    cv.vline(19, 13, 33, c("white", 6))
    cv.vline(20, 13, 33, c("glass", 6))

    # Copper/Brass Electromagnetic Induction Coils wrapping the cylinder (y=16..18, 23..25, 30..32)
    for cy0 in (16, 23, 30):
        cv.hline(16, 34, cy0, c("yellow", 4))
        cv.hline(16, 34, cy0 + 1, c("orange", 3))
        cv.px(16, cy0, c("orange", 1))
        cv.px(33, cy0, c("orange", 1))
        cv.px(16, cy0 + 1, c("orange", 0))
        cv.px(33, cy0 + 1, c("orange", 0))

    # Lower rotor collar (y=33..36)
    cv.outline_box(16, 33, 34, 37, c("steel", 3), c("kuro", 0), hi=c("steel", 5))

    # --- RIGHT UNIT (x=33..45, y=15..35): Condenser Coil & Refined Mana Essence Vial Rack ---
    # Overhead brass condensing pipe curving from centrifuge top down to vial manifold
    cv.hline(33, 40, 9, c("orange", 4))
    cv.hline(33, 40, 10, c("orange", 2))
    cv.vline(39, 9, 22, c("orange", 4))
    cv.vline(40, 10, 22, c("orange", 2))
    # Essence dispenser manifold & 3 glowing crystal vials on rack (x=34..45, y=21..35)
    cv.outline_box(34, 21, 45, 25, c("steel", 3), c("kuro", 0), hi=c("steel", 5))
    for vx in (35, 38, 41):
        # Glowing refined teal/cyan mana essence vial!
        cv.rect(vx, 25, vx + 3, 33, c("glass", 6))
        cv.vline(vx + 1, 26, 32, c("teal", 5) if vx != 38 else c("white", 6))
        cv.vline(vx + 2, 26, 33, c("teal", 3))
        cv.hline(vx, vx + 3, 25, c("yellow", 4))
    cv.outline_box(34, 32, 45, 35, c("steel", 2), c("kuro", 0), hi=c("steel", 4))

    return cv


# ---------------------------------------------------------------------------
# 11. hg-in-training-dps-dummy (prop, 2x3 = 32x48)
# ---------------------------------------------------------------------------
def make_training_dps_dummy() -> Canvas:
    cv = Canvas(2, 3)  # 32x48

    # Ground contact shadow under bolted baseplate
    cv.ellipse_fill(16, 44, 12, 3.2, c("asphalt", 0))

    # Rear steel telemetry stanchion pole holding overhead Digital DPS Scoreboard (x=23..26, y=11..41)
    cv.vline(24, 11, 41, c("steel", 3))
    cv.vline(25, 11, 41, c("kuro", 1))

    # Heavy Bolted Hydraulic Baseplate & Recoil Coil Spring (y=35..45)
    cv.ellipse_fill(15, 42, 11, 4.0, c("kuro", 0))
    cv.ellipse_fill(15, 41, 10, 3.4, c("steel", 2))
    cv.ellipse_fill(15, 40, 8, 2.5, c("steel", 4))
    # Yellow/black safety bolts around rim
    for bx, by in ((7, 41), (11, 43), (19, 43), (23, 41)):
        cv.px(bx, by, c("yellow", 4))
    # Heavy shock-absorbing central spring (x=12..19, y=33..40)
    cv.rect(12, 33, 19, 40, c("kuro", 0))
    for sy in (34, 36, 38):
        cv.hline(12, 19, sy, c("steel", 4))
        cv.px(12, sy, c("steel", 5))
        cv.px(18, sy + 1, c("steel", 2))

    # --- DIGITAL DPS METER SCOREBOARD (x=3..29, y=2..13) ---
    cv.outline_box(3, 2, 29, 13, c("kuro", 2), c("kuro", 0), hi=c("steel", 4), sh=c("kuro", 1))
    cv.rect(5, 4, 27, 11, c("ink", 0))
    # Crisp 3x5 pixel LED digits "984" (high-impact DPS readout) in glowing orange/red/gold!
    # Digit '9' at x=6..9, y=5..10
    cv.rect(6, 5, 9, 8, c("red", 4))
    cv.px(7, 6, c("ink", 0))
    cv.vline(8, 5, 10, c("orange", 5))
    cv.hline(6, 9, 9, c("red", 4))
    # Digit '8' at x=10..13, y=5..10
    cv.rect(10, 5, 13, 10, c("orange", 4))
    cv.px(11, 6, c("ink", 0))
    cv.px(11, 8, c("ink", 0))
    cv.px(10, 5, c("yellow", 5))
    # Digit '4' at x=14..17, y=5..10
    cv.vline(14, 5, 8, c("orange", 4))
    cv.hline(14, 17, 7, c("yellow", 5))
    cv.vline(16, 5, 10, c("yellow", 5))
    # Right side of scoreboard: vertical combo/force bar graph (x=19..26)
    cv.vline(19, 7, 10, c("green", 4))
    cv.vline(21, 6, 10, c("yellow", 4))
    cv.vline(23, 5, 10, c("orange", 4))
    cv.vline(25, 5, 10, c("red", 4))
    cv.px(25, 5, c("white", 6))

    # --- AWAKENED STRIKE TORSO DUMMY (x=6..24, y=13..34) ---
    # Rounded armored mannequin helmet/head dome (cx=15, cy=16) + neck post
    cv.rect(13, 18, 17, 20, c("kuro", 1))
    cv.ellipse_fill(15, 16, 4.2, 3.3, c("darkwood", 0))
    cv.ellipse_fill(15, 16, 3.2, 2.4, c("cedar", 4))
    cv.px(13, 15, c("cedar", 6))
    cv.hline(13, 18, 16, c("glass", 5))  # glowing blue head-hit visor sensor!
    cv.px(14, 16, c("white", 6))

    # Armored shoulder pads (x=5..10 and x=20..25, y=19..25)
    cv.outline_box(5, 19, 10, 25, c("steel", 3), c("kuro", 0), hi=c("steel", 5))
    cv.outline_box(20, 19, 25, 25, c("steel", 2), c("kuro", 0), hi=c("steel", 4))

    # Heavy stitched kevlar/leather torso with mana impact sensor ribs (x=8..22, y=19..34)
    cv.outline_box(8, 19, 22, 34, c("cha", 4), c("darkwood", 0), hi=c("cedar", 5), sh=c("cha", 2))
    # Side shadow & leather stitching
    cv.vline(20, 20, 33, c("cha", 2))
    for sy in range(21, 33, 3):
        cv.px(9, sy, c("cedar", 6))
        cv.px(20, sy, c("darkwood", 1))

    # Painted Red-and-White Bullseye Target on chest (cx=15, cy=25)
    cv.ellipse_fill(15, 25, 4.2, 4.2, c("red", 3))
    cv.ellipse_fill(15, 25, 2.8, 2.8, c("white", 5))
    cv.ellipse_fill(15, 25, 1.4, 1.4, c("red", 4))
    cv.px(15, 25, c("yellow", 5))
    # Diagonal sword/claw test slash scar across chest!
    for d in range(6):
        cv.px(11 + d, 22 + d, c("darkwood", 1))
        cv.px(12 + d, 22 + d, c("glass", 5) if d in (2, 3) else c("cedar", 5))

    # Armored waist belt + sensor cable plugged into telemetry pole
    cv.outline_box(8, 31, 22, 34, c("kuro", 2), c("kuro", 0), hi=c("steel", 3))
    cv.px(15, 32, c("glass", 6))
    cv.hline(21, 25, 32, c("blue", 4))  # glowing telemetry wire to stanchion

    return cv


# ---------------------------------------------------------------------------
# 12. hg-in-lounge-sofa-set (low_furniture, 4x2 = 64x32)
# ---------------------------------------------------------------------------
def make_lounge_sofa_set() -> Canvas:
    cv = Canvas(4, 2)  # 64x32

    # Ground contact shadows for sofa, coffee table, and standing potion cooler
    cv.drop_shadow(3, 20, 46, 23, c("asphalt", 0))
    cv.drop_shadow(11, 28, 43, 31, c("asphalt", 0))
    cv.drop_shadow(47, 26, 62, 30, c("asphalt", 0))

    # --- 1) PLUSH 3-SEAT QUILTED LEATHER SOFA (x=2..45, y=2..21) ---
    # Chrome base legs
    for lx in (4, 22, 41):
        cv.rect(lx, 19, lx + 3, 22, c("steel", 4))
        cv.px(lx + 2, 20, c("kuro", 1))

    # Backrest with 3 plump dark navy/charcoal leather cushions (x=4..43, y=2..12)
    cv.outline_box(3, 2, 44, 13, c("kuro", 2), c("kuro", 0), hi=c("kuro", 4))
    for cx0 in (5, 18, 31):
        cv.outline_box(cx0, 3, cx0 + 11, 12, c("navy", 1), c("kuro", 0), hi=c("navy", 3), sh=c("kuro", 1))
        # Subtle leather button tuft
        cv.px(cx0 + 5, 7, c("kuro", 0))
        cv.px(cx0 + 5, 6, c("navy", 3))

    # Wide padded leather armrests with brushed-steel side trim (x=2..6, x=41..45, y=6..19)
    cv.outline_box(2, 6, 7, 20, c("kuro", 3), c("kuro", 0), hi=c("kuro", 5), sh=c("kuro", 1))
    cv.vline(3, 8, 19, c("steel", 4))
    cv.outline_box(40, 6, 45, 20, c("kuro", 2), c("kuro", 0), hi=c("kuro", 4), sh=c("kuro", 1))
    cv.vline(43, 8, 19, c("steel", 3))

    # 3 Deep 3/4 Seat Cushions (x=6..41, y=10..19)
    for sx0 in (6, 18, 30):
        cv.outline_box(sx0, 10, sx0 + 11, 19, c("kuro", 3), c("kuro", 0), hi=c("navy", 3), sh=c("kuro", 1))
        cv.hline(sx0 + 1, sx0 + 10, 15, c("kuro", 4))  # front cushion roll highlight!

    # Cozy hunter crimson throw pillow / folded raid cape on left corner of sofa (x=6..13, y=6..13)
    cv.outline_box(6, 6, 13, 13, c("red", 3), c("maple", 0), hi=c("orange", 4), sh=c("red", 1))
    cv.px(9, 9, c("yellow", 4))

    # --- 2) POTION COOLER COFFEE TABLE in foreground (x=10..42, y=17..30) ---
    # Brushed steel frame & legs
    cv.outline_box(10, 17, 42, 27, c("steel", 4), c("kuro", 0), hi=c("white", 6), sh=c("steel", 2))
    cv.rect(11, 27, 14, 30, c("steel", 3))
    cv.rect(38, 27, 41, 30, c("steel", 2))
    cv.hline(14, 38, 28, c("kuro", 1))

    # Left half of coffee table: sleek dark glass surface with open raid magazine/snack tray (x=12..23, y=18..24)
    cv.rect(12, 18, 23, 24, c("glass", 2))
    cv.px(13, 19, c("glass", 5))
    cv.px(14, 20, c("glass", 5))
    # Small raid guide tablet on table
    cv.rect(15, 19, 21, 23, c("white", 5))
    cv.hline(16, 20, 20, c("blue", 4))

    # Right half of coffee table: Recessed Refrigerated Chiller Well stocked with HP/MP/Stamina Potions! (x=24..40, y=18..24)
    cv.outline_box(24, 18, 40, 25, c("glass", 4), c("steel", 1), hi=c("glass", 6))
    # Red HP Potions (2 bottles)
    for bx in (26, 29):
        cv.rect(bx, 19, bx + 2, 23, c("red", 4))
        cv.px(bx, 18, c("white", 6))  # stopper
        cv.px(bx, 20, c("orange", 5))
    # Blue MP Potions (2 bottles)
    for bx in (32, 35):
        cv.rect(bx, 19, bx + 2, 23, c("blue", 4))
        cv.px(bx, 18, c("white", 6))
        cv.px(bx, 20, c("glass", 6))
    # Green Elixir bottle
    cv.rect(38, 19, 39, 23, c("green", 4))
    cv.px(38, 18, c("yellow", 5))
    # Glowing cyan cooling indicator LED on front skirt of table
    cv.hline(27, 37, 25, c("glass", 5))

    # --- 3) STANDING MINI POTION FRIDGE / COOLER CABINET on right (x=47..61, y=6..28) ---
    # 3/4 Top plane of mini cooler (y=6..12) with 2 energy drink cans on top!
    cv.outline_box(47, 6, 61, 12, c("coolwhite", 4), c("steel", 0), hi=c("white", 6), sh=c("coolwhite", 2))
    # Two small recovery cans sitting on top
    cv.rect(50, 4, 52, 8, c("blue", 4))
    cv.px(50, 4, c("white", 6))
    cv.rect(54, 4, 56, 8, c("orange", 4))
    cv.px(54, 4, c("white", 6))

    # Front body of Potion Cooler with illuminated glass door (y=12..28)
    cv.outline_box(47, 12, 61, 28, c("steel", 2), c("kuro", 0), hi=c("steel", 4), sh=c("kuro", 1))
    # Illuminated blue chiller interior behind glass door (x=49..59, y=14..24)
    cv.rect(49, 14, 59, 24, c("glass", 3))
    cv.hline(49, 59, 19, c("steel", 4))  # middle wire shelf
    # Top shelf: Red HP & Gold S-Elixir bottles
    cv.rect(50, 15, 52, 19, c("red", 4))
    cv.px(50, 15, c("white", 6))
    cv.rect(53, 15, 55, 19, c("red", 3))
    cv.rect(56, 15, 58, 19, c("yellow", 5))
    # Bottom shelf: Blue MP & Green Stamina bottles
    cv.rect(50, 20, 52, 24, c("blue", 4))
    cv.rect(53, 20, 55, 24, c("glass", 6))
    cv.rect(56, 20, 58, 24, c("green", 4))
    # Door handle + lower compressor louver grille
    cv.vline(59, 15, 22, c("white", 6))
    cv.hline(49, 57, 26, c("kuro", 0))
    cv.px(58, 26, c("green", 4))

    return cv


def render_preview_3x(items: list[dict], out_path: Path) -> None:
    """Render a crisp 3x NEAREST contact sheet at `/tmp/preview_w17.png` for visual QA."""
    scale = 3
    cols = 4
    rows = (len(items) + cols - 1) // cols
    cell_w, cell_h = 264, 220
    pad = 16
    sheet = Image.new("RGBA", (cols * cell_w + pad * 2, rows * cell_h + pad * 2), (34, 34, 46, 255))
    draw = ImageDraw.Draw(sheet)

    for idx, it in enumerate(items):
        gx = idx % cols
        gy = idx // cols
        ox = pad + gx * cell_w
        oy = pad + gy * cell_h

        # Subtle neutral card with checker stage
        draw.rectangle([ox + 4, oy + 4, ox + cell_w - 5, oy + cell_h - 5], fill=(48, 48, 62, 255), outline=(76, 78, 96, 255))

        cv: Canvas = it["canvas"]
        sw, sh = cv.w * scale, cv.h * scale
        sx = ox + (cell_w - sw) // 2
        sy = oy + 12 + (cell_h - 42 - sh) // 2

        # Checkerboard behind sprite to inspect silhouette & binary alpha
        chk = 8
        for cy in range(sy, sy + sh, chk):
            for cx in range(sx, sx + sw, chk):
                even = ((cx - sx) // chk + (cy - sy) // chk) % 2 == 0
                cfill = (68, 70, 84, 255) if even else (56, 58, 72, 255)
                draw.rectangle([cx, cy, min(sx + sw - 1, cx + chk - 1), min(sy + sh - 1, cy + chk - 1)], fill=cfill)

        up = cv.im.resize((sw, sh), Image.Resampling.NEAREST)
        sheet.alpha_composite(up, (sx, sy))

        label = f"{it['id']} ({it['w']}x{it['h']})"
        draw.text((ox + 10, oy + cell_h - 24), label, fill=(226, 230, 240, 255))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path, format="PNG")
    print(f"[w17] Wrote 3x preview -> {out_path} ({sheet.width}x{sheet.height})")


def main() -> None:
    items = [
        {
            "id": "hg-in-wall-guild",
            "name": "헌터 협회 대리석 벽체",
            "type": "structure",
            "w": 4,
            "h": 3,
            "tags": ["hunter-gate", "indoor", "wall", "guild", "marble", "led"],
            "description": "백색 강화 대리석과 푸른 LED 몰딩·협회 배너가 걸린 실내 벽체",
            "canvas": make_wall_guild(),
        },
        {
            "id": "hg-in-wall-dungeon",
            "name": "마나 광맥 흑요암 회랑 벽체",
            "type": "structure",
            "w": 4,
            "h": 3,
            "tags": ["hunter-gate", "indoor", "wall", "dungeon", "obsidian", "mana"],
            "description": "푸른 마나 광맥이 박힌 흑요암 던전 회랑 실내 벽체",
            "canvas": make_wall_dungeon(),
        },
        {
            "id": "hg-in-mana-orb-chamber",
            "name": "각성 마력 측정 수정구 플랫폼",
            "type": "structure",
            "w": 4,
            "h": 4,
            "tags": ["hunter-gate", "indoor", "awakening", "mana-orb", "platform", "console"],
            "description": "각성 등급 측정실 중앙 마력 측정 대형 수정구 플랫폼과 계측 콘솔",
            "canvas": make_mana_orb_chamber(),
        },
        {
            "id": "hg-in-reception-counter",
            "name": "헌터 협회 접수 데스크",
            "type": "tall_furniture",
            "w": 5,
            "h": 3,
            "tags": ["hunter-gate", "indoor", "guild", "counter", "reception", "terminal"],
            "description": "게이트 배정 모니터와 헌터 라이선스 단말기가 놓인 협회 접수 데스크",
            "canvas": make_reception_counter(),
        },
        {
            "id": "hg-in-raid-holo-table",
            "name": "공격대 레드게이트 홀로그램 원탁",
            "type": "low_furniture",
            "w": 4,
            "h": 3,
            "tags": ["hunter-gate", "indoor", "raid", "hologram", "briefing", "table"],
            "description": "적색 게이트 3D 홀로그램 지형이 투사되는 공격대 브리핑 원탁",
            "canvas": make_raid_holo_table(),
        },
        {
            "id": "hg-in-artifact-glass-case",
            "name": "S급 아티팩트 방탄 유리 진열관",
            "type": "tall_furniture",
            "w": 4,
            "h": 3,
            "tags": ["hunter-gate", "indoor", "artifact", "showcase", "sword", "armor", "grimoire"],
            "description": "S급 발광 마검·용린 갑주·마도서가 보관된 방탄 유리 진열관",
            "canvas": make_artifact_glass_case(),
        },
        {
            "id": "hg-in-healing-pod",
            "name": "마나 재생 치료 캡슐 베드",
            "type": "tall_furniture",
            "w": 3,
            "h": 3,
            "tags": ["hunter-gate", "indoor", "medical", "healing-pod", "capsule", "mana"],
            "description": "녹색·청색 재생 마나 용액이 채워진 중상자 치료 캡슐 베드",
            "canvas": make_healing_pod(),
        },
        {
            "id": "hg-in-quest-board",
            "name": "헌터 토벌 의뢰 대형 게시판",
            "type": "tall_furniture",
            "w": 4,
            "h": 3,
            "tags": ["hunter-gate", "indoor", "guild", "quest-board", "bounty", "notice"],
            "description": "S~E급 토벌 공고문과 현상금 전단이 붙은 대형 의뢰 게시판",
            "canvas": make_quest_board(),
        },
        {
            "id": "hg-in-guildmaster-desk",
            "name": "길드마스터 흑단 집무탁",
            "type": "low_furniture",
            "w": 4,
            "h": 2,
            "tags": ["hunter-gate", "indoor", "guildmaster", "desk", "ebony", "office"],
            "description": "통원목 흑단 책상과 가죽 의자·트로피가 놓인 길드마스터 집무탁",
            "canvas": make_guildmaster_desk(),
        },
        {
            "id": "hg-in-mana-refiner",
            "name": "회전 원심 마나 정제 장치",
            "type": "tall_furniture",
            "w": 3,
            "h": 3,
            "tags": ["hunter-gate", "indoor", "refiner", "centrifuge", "mana-stone", "machine"],
            "description": "원석에서 마나 정수를 추출하는 회전 원심 정제 장치",
            "canvas": make_mana_refiner(),
        },
        {
            "id": "hg-in-training-dps-dummy",
            "name": "디지털 DPS 타격 측정 인형",
            "type": "prop",
            "w": 2,
            "h": 3,
            "tags": ["hunter-gate", "indoor", "training", "dummy", "dps-meter", "target"],
            "description": "디지털 데미지 미터기 전광판이 달린 각성자 타격 측정 인형",
            "canvas": make_training_dps_dummy(),
        },
        {
            "id": "hg-in-lounge-sofa-set",
            "name": "레이드 대기실 소파·포션 쿨러 세트",
            "type": "low_furniture",
            "w": 4,
            "h": 2,
            "tags": ["hunter-gate", "indoor", "lounge", "sofa", "potion-cooler", "table"],
            "description": "레이드 대기실 가죽 소파와 포션 쿨러 테이블",
            "canvas": make_lounge_sofa_set(),
        },
    ]

    verify_and_publish("w17", "hunter-gate", items)
    render_preview_3x(items, Path("/tmp/preview_w17.png"))


if __name__ == "__main__":
    main()
