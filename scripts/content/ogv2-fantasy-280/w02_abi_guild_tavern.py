#!/usr/bin/env python3
"""Worker W02 — `atlas_biome_interior` Adventurer Guild, Medieval Tavern & Inn (18 sprites).

Generates 18 1x pixel-art sprites locked to `fable-city.json` (`pv=0`, `av=0`, `#000000=0px`,
`min_colors=8`) and writes `tiledata/fantasy-ogv2-280/track1-interior/meta_w02.json`.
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
    ASCII_WORD_RE,
    Canvas,
    Color,
    ROOT,
    TRANSPARENT,
    h2d,
    load_ramps,
    save_and_verify,
    validate_worker_meta,
)

OUT_TRACK = ROOT / "tiledata" / "fantasy-ogv2-280" / "track1-interior"
PIECES_DIR = OUT_TRACK / "pieces"
META_PATH = OUT_TRACK / "meta_w02.json"


# ---------------------------------------------------------------------------
# Micro-prop helpers for guild, tavern & inn craftsmanship
# ---------------------------------------------------------------------------

def draw_framed_panel(cv: Canvas, x0: int, y0: int, w: int, h: int, ramp: str, inset_idx: int = 1) -> None:
    """Recessed wooden coffer panel on a front face."""
    cv.hline(x0, x0 + w - 1, y0, cv.c(ramp, 0))
    cv.vline(x0, y0, y0 + h - 1, cv.c(ramp, 0))
    cv.hline(x0 + 1, x0 + w - 1, y0 + h - 1, cv.c(ramp, 4))
    cv.vline(x0 + w - 1, y0 + 1, y0 + h - 1, cv.c(ramp, 3))
    for y in range(y0 + 1, y0 + h - 1):
        for x in range(x0 + 1, x0 + w - 1):
            idx = inset_idx + (1 if (x + y) % 5 == 0 else 0)
            cv.set_px(x, y, cv.c(ramp, idx))


def draw_tankard(cv: Canvas, x: int, y: int, *, frothy: bool = True, body_ramp: str = "wood") -> None:
    """5x6 3/4 ale mug with handle and creamy foam head."""
    # Handle on right
    cv.set_px(x + 4, y + 2, cv.c("steel", 3))
    cv.set_px(x + 4, y + 3, cv.c("steel", 2))
    cv.set_px(x + 4, y + 4, cv.c("steel", 1))
    # Body (4x5)
    for dy in range(1, 6):
        for dx in range(4):
            if dx == 0 or dx == 3 or dy == 5:
                col = cv.c(body_ramp, 0 if dx == 3 or dy == 5 else 2)
            else:
                col = cv.c(body_ramp, 5 if dx == 1 else 3)
            cv.set_px(x + dx, y + dy, col)
    # Metal hoop
    cv.hline(x, x + 3, y + 3, cv.c("steel", 4))
    cv.set_px(x + 3, y + 3, cv.c("steel", 1))
    if frothy:
        cv.hline(x, x + 2, y - 1, cv.c("coolwhite", 1))
        cv.set_px(x + 3, y, cv.c("coolwhite", 1))
        cv.set_px(x - 1, y, cv.c("coolwhite", 2))
        cv.hline(x, x + 3, y + 1, cv.c("white", 5))
        cv.hline(x, x + 2, y, cv.c("white", 6))
        cv.set_px(x + 1, y + 2, cv.c("white", 6))
        cv.set_px(x + 2, y + 1, cv.c("cream", 5))
    else:
        cv.hline(x + 1, x + 2, y + 1, cv.c("orange", 4))


def draw_bottle(cv: Canvas, x: int, y: int, h: int, ramp: str) -> None:
    """3px-wide jewel-toned glass liquor bottle with cork & specular glint."""
    # Cork & neck
    cv.set_px(x + 1, y, cv.c("cedar", 4))
    cv.set_px(x + 1, y + 1, cv.c(ramp, 3))
    # Body
    for dy in range(2, h):
        ry = y + dy
        cv.set_px(x, ry, cv.c(ramp, 2 if dy < h - 1 else 0))
        cv.set_px(x + 1, ry, cv.c(ramp, 4 if dy < h - 1 else 1))
        cv.set_px(x + 2, ry, cv.c(ramp, 0))
    # Specular glint & tiny cream label dot (no text)
    if h >= 5:
        cv.set_px(x, y + 2, cv.c(ramp, 5))
        cv.set_px(x + 1, y + h - 3, cv.c("cream", 5))


# ---------------------------------------------------------------------------
# 1. abi-ogv2-guild-quest-notice-board (48x32)
# ---------------------------------------------------------------------------

def make_guild_quest_notice_board(ramps: dict[str, list[Color]]) -> Canvas:
    cv = Canvas(3, 2, ramps)
    # Ground shadows under board & two timber legs (no interior shadow holes)
    cv.fill_rect(9, 27, 31, 3, cv.c("pavement", 1))
    cv.fill_rect(10, 28, 29, 2, cv.c("pavement", 0))
    cv.ground_shadow(7, 29, 4.5, 2.0)
    cv.ground_shadow(40, 29, 4.5, 2.0)

    # Side legs down to floor
    for lx in (5, 39):
        cv.box34(lx, 8, 4, 2, 20, "darkwood", grain="wood")
        # Iron base shoe
        cv.fill_rect(lx, 27, 4, 3, cv.c("steel", 1))
        cv.set_px(lx + 1, 27, cv.c("steel", 4))

    # Main framed board backing & cork plane
    cv.box34(8, 8, 32, 2, 18, "wood", grain="wood")
    # Recessed cork interior (x=10..37, y=10..23)
    for y in range(10, 24):
        for x in range(10, 38):
            n = h2d(x, y, 41) % 7
            idx = 2 if y == 10 else (3 if n < 3 else (4 if n < 6 else 2))
            cv.set_px(x, y, cv.c("straw" if n == 5 else "cedar", idx))
    # Cast shadow under roof eave
    cv.hline(9, 38, 9, cv.c("darkwood", 0))
    cv.hline(10, 37, 10, cv.c("wood", 1))

    # Bottom 3/4 protruding wooden ledge tray (lit top plane!)
    cv.box34(7, 24, 34, 2, 2, "cedar", grain="wood")

    # 3/4 Miniature gabled shingle canopy roof (y=1..9, x=2..45)
    # Visible lit upper-left/top roof slope (y=2..7) + dark ridge + front eave lip
    for ry in range(6):
        y = 2 + ry
        inset = (5 - ry) // 2
        xa, xb = 3 + inset, 44 - inset
        for x in range(xa, xb + 1):
            if x == xa or x == xb:
                col = cv.c("rooftile", 0)
            elif ry == 0:
                col = cv.c("cedar", 5 if x < 34 else 3)
            else:
                shingle = ((x + (ry % 2) * 2) % 4 == 0)
                base_i = 5 if (x < 22 and ry <= 2) else (4 if x < 34 else 3)
                if shingle:
                    base_i = max(1, base_i - 1)
                col = cv.c("rooftile", base_i)
            cv.set_px(x, y, col)
    # Central guild crestgable peak
    cv.fill_poly([(24, 1), (19, 5), (29, 5)], cv.c("wood", 2))
    cv.line(24, 1, 19, 5, cv.c("cedar", 5))
    cv.line(24, 1, 29, 5, cv.c("wood", 0))
    cv.set_px(24, 3, cv.c("yellow", 5))
    cv.set_px(24, 4, cv.c("yellow", 3))
    # Front eave beam
    cv.hline(2, 45, 8, cv.c("darkwood", 0))
    cv.hline(3, 44, 7, cv.c("wood", 4))

    # Quest parchments (NO text! Squiggle dots, wax seals, monster sketch & pinned dagger)
    def flyer(fx: int, fy: int, fw: int, fh: int, paper: str, seal_ramp: str | None) -> None:
        cv.fill_rect(fx + 1, fy + 1, fw, fh, cv.c("wood", 1))  # drop shadow on cork
        cv.fill_rect(fx, fy, fw, fh, cv.c(paper, 5))
        cv.hline(fx, fx + fw - 1, fy, cv.c(paper, 6))
        cv.vline(fx + fw - 1, fy, fy + fh - 1, cv.c(paper, 3))
        for sy in range(fy + 2, fy + fh - 2, 2):
            for sx in range(fx + 1, fx + fw - 1):
                if (sx + sy) % 2 == 0:
                    cv.set_px(sx, sy, cv.c("soil", 2))
        if seal_ramp:
            sx, sy = fx + fw - 2, fy + fh - 2
            cv.set_px(sx, sy, cv.c(seal_ramp, 3))
            cv.set_px(sx - 1, sy, cv.c(seal_ramp, 4))
            cv.set_px(sx, sy + 1, cv.c(seal_ramp, 1))

    flyer(11, 11, 6, 7, "cream", "red")
    flyer(18, 12, 8, 9, "white", "blue")
    # Monster bounty silhouette head inside center flyer
    cv.fill_rect(20, 14, 4, 3, cv.c("maple", 2))
    cv.set_px(19, 13, cv.c("maple", 3))
    cv.set_px(24, 13, cv.c("maple", 3))
    cv.set_px(21, 15, cv.c("yellow", 5))
    cv.set_px(22, 15, cv.c("yellow", 5))

    flyer(12, 19, 5, 5, "kinari", "green")
    flyer(27, 11, 5, 6, "cream", "red")
    flyer(26, 18, 6, 5, "cream", "yellow")
    flyer(32, 13, 5, 8, "white", "red")

    # Gleaming steel dagger pinning the right flyer at (34..37, 11..16)
    cv.set_px(37, 10, cv.c("red", 3))      # pommel
    cv.set_px(36, 11, cv.c("darkwood", 2)) # grip
    cv.line(35, 11, 36, 12, cv.c("yellow", 4))  # crossguard
    cv.set_px(35, 12, cv.c("steel", 6))    # blade
    cv.set_px(34, 13, cv.c("steel", 5))
    cv.set_px(34, 14, cv.c("steel", 3))
    return cv


# ---------------------------------------------------------------------------
# 2. abi-ogv2-guild-reception-counter (64x32)
# ---------------------------------------------------------------------------

def make_guild_reception_counter(ramps: dict[str, list[Color]]) -> Canvas:
    cv = Canvas(4, 2, ramps)
    cv.rect_shadow(3, 27, 58, 4)

    # Main guild desk volume: 10px 3/4 lit top plane (y=8..17) + 12px front face (y=18..29)
    cv.box34(3, 8, 58, 10, 12, "wood", grain="wood", seed=13)
    # Warm polished cedar inlay across top surface
    for y in range(9, 17):
        for x in range(5, 59):
            n = h2d(x, y, 29) % 9
            idx = 5 if y <= 11 else 4
            if (y - 9) % 3 == 1 and n < 3:
                idx = 3
            elif n == 0:
                idx = 6
            cv.set_px(x, y, cv.c("cedar", idx))
    cv.hline(4, 59, 17, cv.c("cedar", 6))

    # Stone L-trim raised corner & pilasters (left L-return + 3 front stone pillars)
    cv.box34(3, 6, 14, 5, 7, "stone", grain="stone", seed=5)
    for px0 in (3, 29, 56):
        cv.box34(px0, 18, 5, 1, 11, "stone", grain="stone", seed=px0)

    # Recessed dark oak panels on front face + brass guild crest in left-center bay
    draw_framed_panel(cv, 9, 19, 19, 9, "darkwood", 1)
    draw_framed_panel(cv, 35, 19, 20, 9, "darkwood", 1)
    # Brass shield emblem on front panel (x=16..21, y=20..26)
    cv.fill_poly([(16, 20), (21, 20), (21, 24), (18.5, 27), (16, 24)], cv.c("yellow", 3))
    cv.hline(17, 20, 21, cv.c("yellow", 5))
    cv.set_px(18, 23, cv.c("red", 3))
    cv.set_px(19, 23, cv.c("red", 4))

    # Prop 1: Brass balance scale on raised stone L-ledge (x=6..14, y=2..10)
    cv.hline(8, 12, 10, cv.c("yellow", 2))
    cv.vline(10, 2, 9, cv.c("yellow", 4))
    cv.set_px(10, 2, cv.c("yellow", 5))
    cv.hline(6, 14, 3, cv.c("yellow", 4))
    for sx in (6, 14):
        cv.vline(sx, 4, 6, cv.c("steel", 4))
        cv.hline(sx - 1, sx + 1, 7, cv.c("yellow", 4))
        cv.set_px(sx, 8, cv.c("yellow", 2))

    # Prop 2: Velvet rank-emblem display tray (x=19..32, y=9..15)
    cv.fill_rect(19, 9, 14, 6, cv.c("darkwood", 0))
    cv.fill_rect(20, 10, 12, 4, cv.c("navy", 2))
    # 4 rank badges: iron, bronze, silver, gold
    badges = [("steel", 4), ("rooftile", 4), ("coolwhite", 5), ("yellow", 5)]
    for i, (br, bi) in enumerate(badges):
        bx = 21 + i * 3
        cv.set_px(bx, 11, cv.c(br, bi))
        cv.set_px(bx + 1, 11, cv.c(br, max(1, bi - 1)))
        cv.set_px(bx, 12, cv.c("red" if i == 3 else br, 3))

    # Prop 3: Unrolled parchment scroll, red wax seal & white quill in inkpot (x=35..49, y=8..15)
    cv.fill_rect(36, 9, 10, 6, cv.c("cream", 5))
    cv.vline(35, 9, 14, cv.c("cream", 6))
    cv.vline(46, 9, 14, cv.c("cream", 3))
    cv.hline(38, 43, 11, cv.c("soil", 2))
    cv.hline(38, 42, 13, cv.c("soil", 2))
    cv.fill_rect(43, 13, 2, 2, cv.c("red", 3))
    # Inkpot & feather quill (contoured so white plume reads on any background)
    cv.fill_rect(48, 11, 3, 3, cv.c("glass", 1))
    cv.set_px(49, 11, cv.c("glass", 4))
    cv.line(49, 9, 52, 5, cv.c("coolwhite", 1))
    cv.line(50, 10, 53, 6, cv.c("coolwhite", 2))
    cv.line(49, 10, 52, 6, cv.c("white", 6))

    # Prop 4: Shiny brass call bell (x=53..57, y=10..14)
    cv.hline(53, 57, 14, cv.c("darkwood", 1))
    cv.fill_rect(54, 11, 3, 3, cv.c("yellow", 4))
    cv.set_px(54, 11, cv.c("yellow", 5))
    cv.set_px(55, 10, cv.c("yellow", 5))
    cv.set_px(56, 13, cv.c("yellow", 2))
    return cv


# ---------------------------------------------------------------------------
# 3. abi-ogv2-monster-trophy-wyvern-head (32x32, hang)
# ---------------------------------------------------------------------------

def make_monster_trophy_wyvern_head(ramps: dict[str, list[Color]]) -> Canvas:
    cv = Canvas(2, 2, ramps)
    # 3/4 Dark oak heraldic shield plaque (no floor ground shadow; beveled 2px side/bottom thickness)
    shield_outer = [(7, 2), (25, 2), (28, 7), (27, 19), (16, 30), (5, 19), (4, 7)]
    shield_face = [(7, 3), (24, 3), (26, 7), (25, 18), (16, 28), (6, 18), (5, 7)]
    cv.fill_poly([(x + 1, y + 1) for x, y in shield_outer], cv.c("darkwood", 0))
    cv.fill_poly(shield_outer, cv.c("darkwood", 1))
    cv.fill_poly(shield_face, cv.c("wood", 3))
    # Woodgrain & top bevel on shield
    cv.hline(8, 23, 3, cv.c("cedar", 5))
    for y in range(4, 27):
        for x in range(6, 26):
            if cv.get_px(x, y) == cv.c("wood", 3):
                if (x - 6) % 4 == 0:
                    cv.set_px(x, y, cv.c("wood", 2))
                elif x < 13 and y < 14:
                    cv.set_px(x, y, cv.c("wood", 4))
    # Brass corner rivets
    for rx, ry in ((8, 5), (23, 5), (16, 26)):
        cv.set_px(rx, ry, cv.c("yellow", 5))
        cv.set_px(rx + 1, ry, cv.c("yellow", 2))

    # Brass neck mounting collar
    cv.fill_ellipse(16, 15, 7, 6, cv.c("yellow", 2))
    cv.fill_ellipse(15.5, 14.5, 6, 5, cv.c("yellow", 4))

    # Swept-back curved ivory horns (left & right, ribbed)
    left_horn = [(11, 11), (6, 8), (2, 3), (4, 2), (9, 5), (13, 9)]
    right_horn = [(21, 11), (26, 8), (30, 3), (28, 2), (23, 5), (19, 9)]
    cv.fill_poly(left_horn, cv.c("cream", 4))
    cv.fill_poly(right_horn, cv.c("cream", 3))
    cv.line(2, 3, 11, 11, cv.c("soil", 0))
    cv.line(4, 2, 12, 9, cv.c("cream", 6))
    cv.line(30, 3, 21, 11, cv.c("soil", 0))
    cv.line(28, 2, 20, 9, cv.c("cream", 5))
    # Horn rings
    for hx, hy in ((6, 6), (9, 8), (25, 6), (22, 8)):
        cv.set_px(hx, hy, cv.c("soil", 2))

    # Fierce 3/4 projecting crimson wyvern skull & snout (lit upper snout bridge!)
    # Side frills / armoured cheeks
    cv.fill_poly([(9, 13), (5, 16), (9, 20), (12, 17)], cv.c("maple", 3))
    cv.fill_poly([(23, 13), (27, 16), (23, 20), (20, 17)], cv.c("maple", 2))

    # Cranium & top-down snout plane
    head_pts = [(11, 9), (21, 9), (23, 15), (20, 24), (16, 27), (12, 24), (9, 15)]
    cv.fill_poly(head_pts, cv.c("red", 2))
    # Outline cranium & jaws
    for i in range(len(head_pts)):
        x1, y1 = head_pts[i]
        x2, y2 = head_pts[(i + 1) % len(head_pts)]
        cv.line(x1, y1, x2, y2, cv.c("maple", 0))

    # Lit 3/4 top nasal ridge & brow plates
    snout_top = [(13, 10), (19, 10), (19, 21), (16, 24), (13, 21)]
    cv.fill_poly(snout_top, cv.c("red", 4))
    for sy in range(11, 23, 2):
        cv.hline(14, 17, sy, cv.c("red", 5))
        cv.set_px(18, sy + 1, cv.c("red", 3))
    # Central nasal horn spike at tip
    cv.set_px(16, 21, cv.c("cream", 6))
    cv.set_px(16, 22, cv.c("cream", 4))

    # Glowing golden reptilian eyes under heavy brow ridges
    cv.hline(10, 13, 14, cv.c("maple", 0))
    cv.hline(19, 22, 14, cv.c("maple", 0))
    cv.set_px(11, 15, cv.c("yellow", 5))
    cv.set_px(12, 15, cv.c("orange", 4))
    cv.set_px(20, 15, cv.c("orange", 4))
    cv.set_px(21, 15, cv.c("yellow", 5))

    # Open roaring maw & sharp white fangs at bottom (y=23..27)
    cv.fill_rect(13, 24, 6, 3, cv.c("maple", 0))
    cv.hline(14, 17, 25, cv.c("pink", 3))
    for fx in (13, 15, 17, 19):
        cv.set_px(fx, 24, cv.c("white", 6))
    cv.set_px(14, 26, cv.c("white", 5))
    cv.set_px(18, 26, cv.c("white", 5))
    return cv


# ---------------------------------------------------------------------------
# 4. abi-ogv2-adventurer-gear-locker-rack (48x32)
# ---------------------------------------------------------------------------

def make_adventurer_gear_locker_rack(ramps: dict[str, list[Color]]) -> Canvas:
    cv = Canvas(3, 2, ramps)
    cv.rect_shadow(3, 27, 42, 4)

    # Outer timber cabinet frame: 7px 3/4 lit top plank roof (y=4..10) + 19px front (y=11..29)
    cv.box34(3, 4, 42, 7, 19, "wood", grain="wood", seed=23)

    # Top-shelf stored gear: rolled green wool bedroll (left) & coiled hemp rope (right)
    # Bedroll cylinder on top plane (x=7..19, y=2..8)
    cv.fill_rect(7, 3, 12, 5, cv.c("green", 3))
    cv.hline(8, 18, 3, cv.c("green", 5))
    cv.hline(7, 18, 7, cv.c("green", 0))
    cv.fill_ellipse(19, 5, 2, 2.5, cv.c("moss", 4))
    cv.set_px(19, 5, cv.c("green", 1))
    # Leather straps on bedroll
    cv.vline(10, 3, 7, cv.c("cha", 3))
    cv.vline(15, 3, 7, cv.c("cha", 3))
    cv.set_px(10, 4, cv.c("yellow", 5))
    cv.set_px(15, 4, cv.c("yellow", 5))

    # Coiled rope on right side of top plane (x=26..37, y=3..8)
    cv.fill_ellipse(31, 5.5, 5.5, 2.8, cv.c("straw", 1))
    cv.fill_ellipse(31, 5.0, 4.5, 2.2, cv.c("straw", 4))
    cv.stroke_ellipse(31, 5.0, 3.0, 1.4, cv.c("straw", 2))
    cv.fill_ellipse(31, 5.0, 1.6, 0.9, cv.c("wood", 3))

    # 3 recessed dark cubby bays on front (x=5..15, 18..29, 32..42; y=12..27)
    bays = [(5, 11), (18, 12), (32, 11)]
    for bx, bw in bays:
        cv.fill_rect(bx, 12, bw, 16, cv.c("darkwood", 0))
        cv.fill_rect(bx + 1, 13, bw - 2, 14, cv.c("darkwood", 1))
    # Middle horizontal shelf across bay 2 and bay 3
    cv.hline(18, 29, 20, cv.c("cedar", 4))
    cv.hline(18, 29, 21, cv.c("wood", 1))
    cv.hline(32, 42, 19, cv.c("cedar", 4))
    cv.hline(32, 42, 20, cv.c("wood", 1))

    # Bay 1 (left): Hanging hooded forest-green cloak + sturdy leather boots below
    cv.set_px(10, 13, cv.c("yellow", 4))  # brass peg
    cloak_pts = [(10, 14), (14, 16), (14, 24), (7, 24), (7, 16)]
    cv.fill_poly(cloak_pts, cv.c("foliage", 3))
    cv.vline(9, 15, 23, cv.c("foliage", 5))
    cv.vline(12, 16, 23, cv.c("foliage", 1))
    # Pair of brown boots at bottom
    for boot_x in (7, 11):
        cv.fill_rect(boot_x, 25, 3, 3, cv.c("cha", 3))
        cv.set_px(boot_x, 25, cv.c("cha", 5))
        cv.set_px(boot_x + 2, 27, cv.c("cha", 1))

    # Bay 2 (center): Bulging leather rucksack (top) + spare rope & pouch (bottom)
    cv.fill_rect(20, 13, 8, 7, cv.c("cha", 4))
    cv.hline(21, 26, 13, cv.c("cha", 6))
    cv.fill_rect(21, 14, 6, 3, cv.c("floorwood", 4))  # top flap
    cv.vline(22, 14, 19, cv.c("darkwood", 1))
    cv.vline(25, 14, 19, cv.c("darkwood", 1))
    cv.set_px(22, 16, cv.c("yellow", 5))
    cv.set_px(25, 16, cv.c("yellow", 5))
    # Rolled map scroll sticking out right of pack
    cv.vline(28, 13, 16, cv.c("cream", 5))
    # Bottom cubby: red potion flask & leather satchel
    cv.fill_rect(20, 23, 5, 4, cv.c("aka", 4))
    cv.set_px(22, 24, cv.c("yellow", 4))
    draw_bottle(cv, 26, 22, 5, "red")

    # Bay 3 (right): Two glowing brass oil lanterns (top) + steel helm & crimson cape (bottom)
    for lx in (34, 39):
        cv.set_px(lx + 1, 13, cv.c("yellow", 3))
        cv.fill_rect(lx, 14, 3, 4, cv.c("yellow", 3))
        cv.fill_rect(lx + 1, 15, 1, 2, cv.c("yellow", 5))
        cv.set_px(lx, 15, cv.c("orange", 4))
        cv.hline(lx, lx + 2, 18, cv.c("darkwood", 2))
    # Steel helm & folded crimson cloth at bottom
    cv.fill_rect(33, 22, 5, 5, cv.c("steel", 3))
    cv.hline(34, 36, 22, cv.c("steel", 6))
    cv.vline(35, 23, 26, cv.c("steel", 1))  # nasal guard
    cv.fill_rect(39, 23, 3, 4, cv.c("red", 3))
    cv.hline(39, 41, 23, cv.c("red", 5))
    return cv


# ---------------------------------------------------------------------------
# 5. abi-ogv2-tavern-oak-tap-bar (64x32)
# ---------------------------------------------------------------------------

def make_tavern_oak_tap_bar(ramps: dict[str, list[Color]]) -> Canvas:
    cv = Canvas(4, 2, ramps)
    cv.rect_shadow(2, 27, 60, 4)

    # Wide tavern bar body: 10px 3/4 bartop (y=8..17) + 11px paneled front (y=18..28)
    cv.box34(2, 8, 60, 10, 11, "darkwood", grain="wood", seed=77)
    # Glossy honey-oak bartop surface inside raised rim
    for y in range(9, 17):
        for x in range(4, 60):
            n = h2d(x, y, 53) % 10
            idx = 4 if y <= 11 else 3
            if (y - 9) % 3 == 2 and n < 4:
                idx = 2
            elif n == 0:
                idx = 5
            cv.set_px(x, y, cv.c("floorwood", idx))
    cv.hline(3, 60, 17, cv.c("cedar", 5))

    # 4 recessed oak coffers on front face
    for i in range(4):
        draw_framed_panel(cv, 5 + i * 14, 19, 12, 7, "wood", 2)

    # Gleaming brass footrail across front bottom (y=27..28)
    cv.hline(4, 59, 27, cv.c("yellow", 4))
    cv.hline(4, 59, 28, cv.c("yellow", 2))
    for bx in (6, 22, 41, 57):
        cv.vline(bx, 26, 28, cv.c("steel", 2))

    # Slatted steel drip tray under draft tower (x=15..31, y=11..15)
    cv.fill_rect(15, 11, 17, 5, cv.c("steel", 1))
    for sx in range(16, 31, 2):
        cv.vline(sx, 12, 14, cv.c("steel", 4))

    # Heavy arched brass 3-tap draft tower (x=16..30, y=2..12)
    cv.fill_rect(17, 6, 3, 7, cv.c("yellow", 3))
    cv.fill_rect(27, 6, 3, 7, cv.c("yellow", 3))
    cv.fill_rect(16, 4, 15, 3, cv.c("yellow", 4))
    cv.hline(17, 29, 4, cv.c("yellow", 5))
    # 3 distinct wooden tap pulls (crimson, emerald, cedar) + brass spouts
    tap_pulls = [(19, "red"), (23, "green"), (27, "cedar")]
    for tx, pramp in tap_pulls:
        cv.vline(tx, 1, 3, cv.c(pramp, 4))
        cv.set_px(tx, 1, cv.c(pramp, 5))
        cv.set_px(tx, 7, cv.c("yellow", 5))
        cv.set_px(tx, 8, cv.c("yellow", 2))

    # 3 foaming ale tankards on bartop (x=35..50)
    draw_tankard(cv, 35, 8, frothy=True, body_ramp="wood")
    draw_tankard(cv, 41, 10, frothy=True, body_ramp="steel")
    draw_tankard(cv, 47, 7, frothy=True, body_ramp="wood")

    # Left bartop: folded checkered bar rag & bowl of roasted nuts
    cv.fill_rect(6, 11, 6, 4, cv.c("cream", 5))
    cv.hline(6, 11, 12, cv.c("red", 4))
    cv.vline(8, 11, 14, cv.c("red", 3))
    cv.vline(10, 11, 14, cv.c("red", 3))

    # Far right bartop: emerald liquor bottle & brass goblet
    draw_bottle(cv, 54, 7, 7, "green")
    cv.vline(58, 11, 14, cv.c("yellow", 4))
    cv.hline(57, 59, 11, cv.c("yellow", 5))
    return cv


# ---------------------------------------------------------------------------
# 6. abi-ogv2-stacked-ale-keg-cradle (48x32)
# ---------------------------------------------------------------------------

def draw_horizontal_keg(cv: Canvas, x0: int, y0: int, w: int, h: int) -> None:
    """3/4 horizontal oak beer barrel showing lit rounded upper stave plane + circular front head + spigot."""
    # Upper 3/4 barrel belly (top ~45% of keg height) + circular front head below
    top_d = max(5, (h * 5) // 11)
    head_cy = y0 + top_d + (h - top_d) // 2
    head_rx = w // 2 - 1
    head_ry = max(3, (h - top_d) // 2)
    cx = x0 + w // 2

    # Back/top stave cylinder visible in 3/4
    for y in range(y0, head_cy + 1):
        ry_norm = (y - y0) / max(1.0, float(top_d))
        half = int(round(head_rx + 1 - abs(ry_norm - 0.5) * 1.2))
        for x in range(cx - half, cx + half + 1):
            if x == cx - half or x == cx + half or y == y0:
                col = cv.c("darkwood", 0)
            else:
                # Iron hoops near back & front
                if y in (y0 + 2, y0 + top_d - 1):
                    col = cv.c("steel", 4 if x < cx else 2)
                else:
                    idx = 5 if (x < cx and y <= y0 + 3) else (4 if x < cx + 2 else 3)
                    if (x - x0) % 3 == 0:
                        idx = max(2, idx - 1)
                    col = cv.c("floorwood" if idx >= 4 else "wood", min(5, idx))
            cv.set_px(x, y, col)

    # Red wooden bung plug on top stave plane
    cv.set_px(cx, y0 + 2, cv.c("red", 4))
    cv.set_px(cx + 1, y0 + 2, cv.c("red", 2))

    # Front circular barrel head
    cv.fill_ellipse(cx, head_cy, head_rx + 1, head_ry + 1, cv.c("darkwood", 0))
    cv.fill_ellipse(cx, head_cy, head_rx, head_ry, cv.c("steel", 2))       # front iron chime hoop
    cv.fill_ellipse(cx, head_cy, max(1, head_rx - 1), max(1, head_ry - 1), cv.c("cedar", 4))
    cv.hline(cx - max(1, head_rx - 2), cx + max(1, head_rx - 2), head_cy - 1, cv.c("cedar", 5))

    # Brass tap spigot protruding at bottom-center of front head
    cv.set_px(cx, head_cy + 1, cv.c("yellow", 4))
    cv.set_px(cx, head_cy + 2, cv.c("yellow", 5))
    cv.set_px(cx + 1, head_cy + 2, cv.c("yellow", 2))
    cv.set_px(cx, head_cy + 3, cv.c("yellow", 3))


def make_stacked_ale_keg_cradle(ramps: dict[str, list[Color]]) -> Canvas:
    cv = Canvas(3, 2, ramps)
    cv.rect_shadow(3, 27, 42, 4)

    # Heavy notched dark timber cradle frame (lower & upper crossbeams + uprights)
    cv.box34(3, 23, 42, 3, 4, "darkwood", grain="wood")
    cv.box34(6, 12, 36, 3, 3, "darkwood", grain="wood")
    cv.fill_rect(5, 13, 3, 16, cv.c("wood", 2))
    cv.fill_rect(40, 13, 3, 16, cv.c("wood", 1))

    # Lower tier: 3 chunky oak kegs (y=13..26)
    draw_horizontal_keg(cv, 4, 13, 13, 13)
    draw_horizontal_keg(cv, 17, 13, 14, 13)
    draw_horizontal_keg(cv, 31, 13, 13, 13)

    # Upper tier: 2 chunky oak kegs nestled in upper cradle (y=2..15)
    draw_horizontal_keg(cv, 10, 2, 14, 13)
    draw_horizontal_keg(cv, 24, 2, 14, 13)

    # Two small pewter/wood drip buckets on the floor under spigots
    for bx in (10, 37):
        cv.cylinder34(bx, 27, 3, 1, 3, "steel", liquid_ramp="orange", seed=bx)
    return cv


# ---------------------------------------------------------------------------
# 7. abi-ogv2-hearth-roast-spit-fire (48x32)
# ---------------------------------------------------------------------------

def make_hearth_roast_spit_fire(ramps: dict[str, list[Color]]) -> Canvas:
    cv = Canvas(3, 2, ramps)
    cv.rect_shadow(2, 27, 44, 4)

    # Raised 3/4 stone hearthstone slab at bottom (y=23..29)
    cv.box34(2, 23, 44, 4, 3, "stone", grain="stone", seed=19)

    # Main wide stone hearth body + 7px 3/4 lit stone & timber mantel top plane (y=3..9)
    cv.box34(3, 3, 42, 6, 16, "stone", grain="stone", seed=31)
    # Heavy oak mantel shelf beam overhanging at y=8..10
    cv.box34(2, 7, 44, 3, 2, "wood", grain="wood", seed=9)

    # Mantel top props: copper kettle (left) & earthenware spice crock (right)
    cv.cylinder34(9, 4, 3, 1, 3, "rooftile", seed=4)
    cv.set_px(9, 2, cv.c("steel", 4))
    cv.set_px(12, 5, cv.c("rooftile", 5))
    cv.cylinder34(38, 4, 2, 1, 3, "cream", rim_ramp="red", seed=8)

    # Deep arched dark brick firebox (x=8..39, y=11..24)
    for y in range(11, 25):
        arch_in = 2 if y == 11 else (1 if y == 12 else 0)
        for x in range(8 + arch_in, 40 - arch_in):
            idx = 0 if (y <= 14 or x <= 9 or x >= 38) else (1 if (x + y * 3) % 5 == 0 else 0)
            cv.set_px(x, y, cv.c("brick" if idx else "ink", idx))
    # Stone arch stones around firebox top
    cv.hline(9, 38, 10, cv.c("stone", 4))
    for ax in range(9, 39, 4):
        cv.set_px(ax, 10, cv.c("stone", 1))

    # Bed of charred logs, glowing embers & flickering flames (y=19..24)
    cv.fill_rect(10, 22, 28, 3, cv.c("darkwood", 1))
    for ex in range(11, 37):
        col = cv.c("red", 3) if ex % 3 == 0 else (cv.c("orange", 4) if ex % 2 == 0 else cv.c("yellow", 4))
        cv.set_px(ex, 22 + (ex % 2), col)
    cv.flame(15, 23, 5)
    cv.flame(21, 23, 6)
    cv.flame(26, 23, 5)
    cv.flame(33, 23, 4)

    # Hanging cast-iron soup cauldron on right side of hearth (x=30..37, y=12..21)
    cv.vline(33, 11, 15, cv.c("steel", 3))
    cv.cylinder34(33, 16, 4, 2, 4, "kuro", liquid_ramp="orange", seed=61)
    cv.set_px(32, 16, cv.c("yellow", 5))  # bubbling stew highlight

    # Hand-cranked wrought-iron spit uprights + crossbar + glazed roast haunch of meat!
    cv.vline(7, 15, 25, cv.c("steel", 2))
    cv.vline(40, 15, 25, cv.c("steel", 2))
    cv.hline(7, 42, 16, cv.c("steel", 4))
    # Hand crank on right outside upright (x=42..44, y=16..19)
    cv.vline(42, 16, 19, cv.c("steel", 4))
    cv.hline(42, 44, 19, cv.c("wood", 5))

    # Juicy glazed roast meat haunch on spit (x=13..26, y=13..19)
    # White bone ends sticking out
    cv.hline(11, 13, 16, cv.c("cream", 6))
    cv.hline(26, 27, 16, cv.c("cream", 5))
    cv.fill_ellipse(19.5, 16, 6.5, 3.2, cv.c("aka", 1))
    cv.fill_ellipse(19.5, 15.6, 5.8, 2.6, cv.c("rooftile", 4))
    cv.fill_ellipse(18.5, 14.8, 4.0, 1.6, cv.c("rooftile", 5))
    # Crispy sear stripes & specular glaze
    for sx in (16, 19, 22):
        cv.line(sx, 14, sx + 1, 18, cv.c("aka", 2))
    cv.set_px(17, 14, cv.c("rooftile", 6))
    cv.set_px(20, 14, cv.c("rooftile", 6))
    return cv


# ---------------------------------------------------------------------------
# 8. abi-ogv2-tavern-round-mug-table (32x32)
# ---------------------------------------------------------------------------

def make_tavern_round_mug_table(ramps: dict[str, list[Color]]) -> Canvas:
    cv = Canvas(2, 2, ramps)
    cv.ground_shadow(16, 26, 13.0, 4.2)
    cv.ground_shadow(5, 23, 4.0, 2.0)
    cv.ground_shadow(27, 25, 4.0, 2.0)

    # Back-left wooden stool (x=1..8, y=14..23)
    cv.vline(3, 18, 23, cv.c("wood", 2))
    cv.vline(7, 18, 23, cv.c("wood", 1))
    cv.cylinder34(5, 16, 4, 2, 2, "cedar", seed=11)

    # Central heavy oak pedestal & trestle feet under round table
    cv.fill_rect(13, 20, 6, 7, cv.c("darkwood", 2))
    cv.vline(14, 20, 26, cv.c("wood", 4))
    cv.fill_rect(9, 25, 14, 3, cv.c("wood", 2))
    cv.hline(10, 21, 25, cv.c("cedar", 4))

    # Thick 3/4 round oak tabletop (cx=15.5, cy=13.5, rx=11.5, ry=7.0 -> 14px deep top!)
    cv.fill_ellipse(15.5, 15.5, 11.5, 7.0, cv.c("darkwood", 0))
    cv.fill_ellipse(15.5, 14.8, 11.2, 6.8, cv.c("wood", 2))
    cv.fill_ellipse(15.5, 13.2, 11.2, 6.5, cv.c("darkwood", 0))
    cv.fill_ellipse(15.5, 13.2, 10.4, 5.8, cv.c("floorwood", 4))
    # Plank seams & warm top-left wood highlight on tabletop
    for y in range(8, 19):
        for x in range(6, 26):
            if cv.get_px(x, y) == cv.c("floorwood", 4):
                if (y - 8) % 3 == 0:
                    cv.set_px(x, y, cv.c("wood", 3))
                elif x + y < 26:
                    cv.set_px(x, y, cv.c("floorwood", 5))

    # Front-right wooden stool (x=23..30, y=17..26)
    cv.vline(24, 21, 26, cv.c("wood", 3))
    cv.vline(28, 21, 26, cv.c("wood", 1))
    cv.cylinder34(26, 19, 4, 2, 2, "cedar", seed=17)

    # Tabletop feast:
    # 1. Crusty golden bread loaf on trencher (x=13..18, y=8..11)
    cv.fill_ellipse(15.5, 10, 3.2, 1.8, cv.c("wood", 1))
    cv.fill_ellipse(15.5, 9.3, 2.6, 1.5, cv.c("rooftile", 5))
    cv.set_px(15, 9, cv.c("rooftile", 6))

    # 2. Two frothy pewter & oak tankards
    draw_tankard(cv, 7, 7, frothy=True, body_ramp="steel")
    draw_tankard(cv, 19, 9, frothy=True, body_ramp="wood")

    # 3. Hot earthenware beef-stew bowl in front-center (x=11..17, y=12..17)
    cv.cylinder34(14, 14, 3, 2, 2, "cream", rim_ramp="soil", liquid_ramp="brick", seed=33)
    cv.set_px(13, 14, cv.c("orange", 5))  # carrot chunk
    cv.set_px(15, 14, cv.c("straw", 5))   # potato chunk
    return cv


# ---------------------------------------------------------------------------
# 9. abi-ogv2-bard-lute-stage-corner (48x32)
# ---------------------------------------------------------------------------

def make_bard_lute_stage_corner(ramps: dict[str, list[Color]]) -> Canvas:
    cv = Canvas(3, 2, ramps)
    cv.rect_shadow(2, 27, 44, 4)

    # Raised wooden stage platform: 13px 3/4 plank floor (y=10..22) + 6px carved riser (y=23..28)
    cv.box34(2, 10, 44, 13, 6, "cedar", grain="wood", seed=101)
    for i in range(3):
        draw_framed_panel(cv, 5 + i * 13, 24, 11, 4, "wood", 2)

    # Warm crimson & gold fringed rug on stage top plane (x=9..38, y=12..21)
    cv.fill_rect(9, 12, 30, 9, cv.c("red", 1))
    cv.fill_rect(10, 13, 28, 7, cv.c("red", 3))
    cv.stroke_ellipse(24, 16.5, 9, 2.2, cv.c("yellow", 4))
    for fx in range(9, 39, 2):
        cv.set_px(fx, 12, cv.c("yellow", 4))
        cv.set_px(fx, 20, cv.c("yellow", 3))

    # Performer's cushioned stool (x=20..27, y=8..17)
    cv.vline(21, 12, 17, cv.c("darkwood", 1))
    cv.vline(26, 12, 17, cv.c("darkwood", 0))
    cv.cylinder34(23, 10, 4, 2, 2, "navy", rim_ramp="yellow", seed=21)

    # Unmistakable pear-shaped wooden lute propped against stool (x=12..21, y=3..19)
    # Angled fretted neck & bent pegbox up-left
    cv.line(12, 4, 16, 11, cv.c("darkwood", 0), thick=2)
    cv.line(13, 4, 16, 10, cv.c("cedar", 5))
    cv.line(10, 5, 12, 4, cv.c("wood", 4))  # bent pegbox!
    cv.set_px(10, 4, cv.c("yellow", 5))
    cv.set_px(11, 3, cv.c("yellow", 5))
    # Pear-shaped golden belly (cx=17.5, cy=15)
    cv.fill_ellipse(18, 15.5, 3.8, 4.2, cv.c("darkwood", 0))
    cv.fill_ellipse(17.5, 15.2, 3.2, 3.6, cv.c("rooftile", 5))
    cv.fill_ellipse(17.0, 14.5, 2.0, 2.3, cv.c("rooftile", 6))
    # Soundhole rosette & bridge
    cv.fill_rect(17, 14, 2, 2, cv.c("darkwood", 1))
    cv.hline(16, 19, 17, cv.c("wood", 2))

    # Left of lute: cylindrical leather-laced hand drum (x=5..12, y=14..20)
    cv.cylinder34(8, 15, 3, 2, 4, "aka", rim_ramp="cream", seed=14)
    cv.fill_ellipse(8, 15, 2, 1, cv.c("cream", 6))
    for dx in (-2, 0, 2):
        cv.line(8 + dx, 16, 8 + dx + 1, 19, cv.c("straw", 5))

    # Right side: wrought-iron music stand with open cream sheet folio (x=29..39, y=5..19)
    cv.hline(32, 36, 19, cv.c("steel", 2))
    cv.vline(34, 11, 19, cv.c("steel", 3))
    cv.fill_rect(29, 5, 11, 6, cv.c("darkwood", 1))
    cv.hline(29, 39, 5, cv.c("wood", 4))
    cv.fill_rect(30, 6, 4, 4, cv.c("cream", 6))
    cv.fill_rect(35, 6, 4, 4, cv.c("cream", 5))
    cv.hline(31, 33, 7, cv.c("soil", 2))
    cv.hline(31, 32, 9, cv.c("soil", 2))
    cv.hline(36, 38, 7, cv.c("soil", 2))
    cv.hline(36, 37, 9, cv.c("soil", 2))

    # Two warm stage-corner floor candles in brass saucers
    for cx in (5, 42):
        cv.hline(cx - 1, cx + 1, 21, cv.c("yellow", 3))
        cv.vline(cx, 19, 20, cv.c("cream", 6))
        cv.set_px(cx, 18, cv.c("yellow", 5))
        cv.set_px(cx, 17, cv.c("orange", 4))
    return cv


# ---------------------------------------------------------------------------
# 10. abi-ogv2-inn-bunk-bed-oak (32x48)
# ---------------------------------------------------------------------------

def draw_bunk_mattress(
    cv: Canvas,
    x0: int,
    y0: int,
    w: int,
    h: int,
    blanket_a: str,
    blanket_b: str,
) -> None:
    """3/4 mattress top plane with white pillow, cream sheet fold & plaid wool blanket."""
    # Mattress base
    cv.fill_rect(x0, y0, w, h, cv.c("cream", 4))
    # Plump white pillow at head (top)
    cv.fill_rect(x0 + 2, y0 + 1, w - 4, 4, cv.c("white", 5))
    cv.hline(x0 + 3, x0 + w - 4, y0 + 1, cv.c("white", 6))
    cv.hline(x0 + 2, x0 + w - 3, y0 + 4, cv.c("white", 3))
    # Sheet turn-down strip
    cv.fill_rect(x0 + 1, y0 + 5, w - 2, 2, cv.c("cream", 6))
    # Plaid wool blanket covering main 3/4 plane + draped edge
    for y in range(y0 + 7, y0 + h):
        for x in range(x0, x0 + w):
            border = (x == x0 or x == x0 + w - 1 or y == y0 + h - 1)
            if border:
                col = cv.c(blanket_a, 0)
            else:
                gx = (x - x0) % 4 == 0
                gy = (y - y0) % 4 == 0
                shade = -1 if x >= x0 + w - 3 else (1 if y <= y0 + 9 else 0)
                if gx and gy:
                    col = cv.c("cedar", 5)
                elif gx or gy:
                    col = cv.c(blanket_b, max(1, min(5, 4 + shade)))
                else:
                    col = cv.c(blanket_a, max(1, min(5, 3 + shade)))
            cv.set_px(x, y, col)


def make_inn_bunk_bed_oak(ramps: dict[str, list[Color]]) -> Canvas:
    cv = Canvas(2, 3, ramps)
    cv.rect_shadow(3, 43, 26, 4)

    # Back headboard oak panel
    cv.box34(4, 3, 24, 3, 24, "darkwood", grain="wood")

    # Lower bunk frame & mattress (y=26..43)
    cv.box34(4, 26, 24, 13, 5, "wood", grain="wood", seed=43)
    draw_bunk_mattress(cv, 6, 26, 20, 13, "rooftile", "cha")
    # Carved lower footboard (y=37..44)
    cv.box34(5, 38, 22, 2, 6, "wood", grain="wood", seed=47)
    draw_framed_panel(cv, 8, 40, 16, 3, "darkwood", 2)

    # Upper bunk frame & full 3/4 visible mattress (y=6..24)
    cv.box34(4, 7, 24, 14, 4, "wood", grain="wood", seed=51)
    draw_bunk_mattress(cv, 6, 7, 20, 14, "green", "moss")
    # Upper bunk safety rail along front/left
    cv.hline(6, 21, 18, cv.c("cedar", 5))
    cv.hline(6, 21, 19, cv.c("wood", 2))

    # 4 sturdy turned corner posts running full height (with brass/cedar finials!)
    for px0 in (3, 26):
        # Back post top finial
        cv.fill_rect(px0, 2, 3, 43, cv.c("wood", 2 if px0 == 26 else 3))
        cv.vline(px0, 2, 44, cv.c("darkwood", 0))
        cv.vline(px0 + 2, 2, 44, cv.c("darkwood", 0))
        cv.vline(px0 + 1, 3, 43, cv.c("cedar", 4 if px0 == 3 else 3))
        cv.set_px(px0 + 1, 2, cv.c("cedar", 6))

    # Attached oak side ladder at front-right (x=21..26, y=18..44)
    cv.vline(21, 18, 44, cv.c("darkwood", 0))
    cv.vline(22, 18, 44, cv.c("cedar", 4))
    cv.vline(25, 18, 44, cv.c("cedar", 3))
    cv.vline(26, 18, 44, cv.c("darkwood", 0))
    for ry in (21, 26, 31, 36, 41):
        cv.hline(22, 25, ry, cv.c("cedar", 5))
        cv.hline(22, 25, ry + 1, cv.c("wood", 1))
    return cv


# ---------------------------------------------------------------------------
# 11. abi-ogv2-inn-washstand-pitcher (32x32)
# ---------------------------------------------------------------------------

def make_inn_washstand_pitcher(ramps: dict[str, list[Color]]) -> Canvas:
    cv = Canvas(2, 2, ramps)
    cv.rect_shadow(4, 27, 23, 4)

    # Cedar washstand splashback + 8px 3/4 top plane (y=9..16) + 12px cabinet front (y=17..28)
    cv.box34(4, 6, 21, 2, 4, "cedar", grain="wood", seed=3)
    cv.box34(4, 9, 21, 8, 12, "cedar", grain="wood", seed=7)
    # Upper drawer + brass knob
    draw_framed_panel(cv, 6, 18, 17, 3, "wood", 3)
    cv.set_px(14, 19, cv.c("yellow", 5))
    # Twin cupboard doors below
    draw_framed_panel(cv, 6, 22, 8, 5, "wood", 2)
    draw_framed_panel(cv, 15, 22, 8, 5, "wood", 2)
    cv.set_px(12, 24, cv.c("yellow", 4))
    cv.set_px(16, 24, cv.c("yellow", 4))

    # Side wooden towel bar + folded white-and-cobalt linen towel (x=25..29, y=12..23)
    cv.hline(25, 29, 12, cv.c("wood", 1))
    cv.fill_rect(25, 13, 5, 11, cv.c("coolwhite", 1))
    cv.fill_rect(25, 13, 4, 10, cv.c("cream", 5))
    cv.vline(26, 13, 22, cv.c("white", 6))
    cv.vline(28, 13, 22, cv.c("cream", 3))
    cv.hline(25, 28, 20, cv.c("blue", 3))
    cv.hline(25, 28, 22, cv.c("blue", 4))

    # Wide blue-rimmed white porcelain washbasin on tabletop (cx=12, cy=12)
    cv.fill_ellipse(12, 13, 6.2, 3.2, cv.c("coolwhite", 1))
    cv.fill_ellipse(12, 12, 6.0, 3.0, cv.c("blue", 3))
    cv.fill_ellipse(12, 12, 5.0, 2.2, cv.c("white", 6))
    cv.fill_ellipse(12, 12.2, 3.8, 1.5, cv.c("glass", 5))  # clear water

    # Tall white porcelain water pitcher standing inside/behind basin (x=10..17, y=3..12)
    cv.fill_ellipse(13, 9, 3.2, 3.4, cv.c("coolwhite", 1))
    cv.fill_ellipse(12.8, 8.8, 2.4, 2.8, cv.c("white", 6))
    cv.fill_rect(11, 3, 5, 5, cv.c("coolwhite", 1))
    cv.fill_rect(12, 4, 3, 4, cv.c("white", 5))
    cv.vline(12, 4, 7, cv.c("white", 6))
    cv.hline(11, 14, 3, cv.c("blue", 3))  # cobalt lip + spout
    # Curved ceramic handle on right
    cv.set_px(16, 4, cv.c("coolwhite", 1))
    cv.set_px(16, 5, cv.c("white", 5))
    cv.set_px(17, 5, cv.c("coolwhite", 1))
    cv.set_px(17, 6, cv.c("coolwhite", 1))
    cv.set_px(16, 7, cv.c("coolwhite", 2))

    # Brass soap dish + rose-pink soap bar at front-right of tabletop (x=19..23, y=12..14)
    cv.fill_rect(19, 13, 4, 2, cv.c("yellow", 3))
    cv.fill_rect(20, 12, 2, 2, cv.c("pink", 4))
    cv.set_px(20, 12, cv.c("pink", 5))
    return cv


# ---------------------------------------------------------------------------
# 12. abi-ogv2-bounty-poster-pillar-rack (16x32)
# ---------------------------------------------------------------------------

def make_bounty_poster_pillar_rack(ramps: dict[str, list[Color]]) -> Canvas:
    cv = Canvas(1, 2, ramps)
    cv.ground_shadow(7.5, 28.5, 5.2, 2.0)

    # Stepped octagonal stone & dark-oak plinth (x=2..13, y=24..29)
    cv.box34(2, 25, 12, 2, 3, "stone", grain="stone", seed=5)
    cv.box34(3, 23, 10, 2, 2, "darkwood", grain="wood")

    # Octagonal oak post showing 3 shaded facets (x=3..12, y=8..23)
    for y in range(8, 24):
        cv.set_px(3, y, cv.c("darkwood", 0))
        cv.set_px(4, y, cv.c("cedar", 4))
        cv.set_px(5, y, cv.c("cedar", 5))
        for x in range(6, 10):
            cv.set_px(x, y, cv.c("wood", 4 if (x + y) % 5 else 3))
        cv.set_px(10, y, cv.c("wood", 2))
        cv.set_px(11, y, cv.c("wood", 1))
        cv.set_px(12, y, cv.c("darkwood", 0))

    # Wrapped wanted portrait flyers & red wax ribbons (NO letters/numbers!)
    # Center front wanted portrait flyer (x=5..10, y=10..17)
    cv.fill_rect(5, 10, 6, 8, cv.c("cream", 5))
    cv.hline(5, 10, 10, cv.c("white", 6))
    # Outlaw portrait head silhouette inside flyer
    cv.fill_rect(7, 12, 2, 2, cv.c("maple", 3))
    cv.hline(6, 9, 14, cv.c("kuro", 2))
    cv.hline(6, 9, 16, cv.c("soil", 2))
    # Red wax seal & hanging ribbon
    cv.set_px(9, 17, cv.c("red", 4))
    cv.vline(9, 18, 20, cv.c("red", 3))

    # Second overlapping side flyer at lower-left (x=4..7, y=17..22)
    cv.fill_rect(4, 17, 4, 5, cv.c("white", 5))
    cv.set_px(5, 19, cv.c("foliage", 3))
    cv.set_px(6, 21, cv.c("blue", 3))

    # Top 3/4 hipped iron & brass lantern cap (x=2..13, y=1..8)
    cv.fill_rect(4, 5, 8, 3, cv.c("steel", 2))
    cv.fill_rect(6, 5, 4, 3, cv.c("yellow", 5))
    cv.set_px(7, 6, cv.c("orange", 4))
    # 3/4 Pyramid cap roof
    cv.fill_poly([(8, 1), (2, 5), (13, 5)], cv.c("steel", 3))
    cv.line(8, 1, 2, 5, cv.c("steel", 5))
    cv.line(8, 1, 13, 5, cv.c("steel", 0))
    cv.hline(2, 13, 5, cv.c("steel", 1))
    cv.set_px(8, 1, cv.c("yellow", 5))
    return cv


# ---------------------------------------------------------------------------
# 13. abi-ogv2-tavern-bottle-backbar (48x32)
# ---------------------------------------------------------------------------

def make_tavern_bottle_backbar(ramps: dict[str, list[Color]]) -> Canvas:
    cv = Canvas(3, 2, ramps)
    cv.rect_shadow(2, 27, 44, 4)

    # Lower closed cabinet + 5px 3/4 lit waist counter ledge (y=18..29)
    cv.box34(2, 18, 44, 5, 7, "darkwood", grain="wood", seed=67)
    for i in range(3):
        draw_framed_panel(cv, 5 + i * 13, 24, 11, 4, "wood", 2)
        cv.set_px(14 + i * 13, 25, cv.c("yellow", 4))

    # Upper arched backbar hutch with 5px 3/4 crown cornice top plane (y=2..19)
    cv.box34(3, 2, 42, 5, 13, "wood", grain="wood", seed=71)
    # Decorative brass-inlaid crest at center of cornice
    cv.fill_rect(21, 4, 6, 3, cv.c("darkwood", 2))
    cv.hline(22, 25, 5, cv.c("yellow", 5))

    # 3 arched mirror-backed bays (x=5..16, 18..29, 31..42; y=7..18)
    for bx in (5, 18, 31):
        for y in range(7, 19):
            arch = 1 if y == 7 else 0
            for x in range(bx + arch, bx + 12 - arch):
                # Mirror panel diagonal reflection
                d = (x + y) % 8
                col = cv.c("glass", 5 if d == 0 else (4 if d in (1, 2) else 2))
                if y == 7 or x == bx or x == bx + 11:
                    col = cv.c("darkwood", 0)
                cv.set_px(x, y, col)
        # Middle wooden bottle shelf at y=13
        cv.hline(bx + 1, bx + 10, 13, cv.c("cedar", 4))

    # Upper shelves (y=8..12): jewel-like spirit bottles
    draw_bottle(cv, 6, 8, 5, "green")
    draw_bottle(cv, 10, 8, 5, "orange")
    draw_bottle(cv, 13, 9, 4, "red")

    draw_bottle(cv, 19, 8, 5, "red")
    draw_bottle(cv, 23, 8, 5, "yellow")
    draw_bottle(cv, 26, 8, 5, "blue")

    draw_bottle(cv, 32, 8, 5, "orange")
    draw_bottle(cv, 36, 9, 4, "green")
    draw_bottle(cv, 39, 8, 5, "red")

    # Lower shelves (y=14..18): amber decanters, ruby wine & pewter tankards
    draw_bottle(cv, 6, 14, 5, "orange")
    draw_bottle(cv, 10, 14, 5, "red")
    draw_bottle(cv, 13, 14, 5, "green")

    draw_bottle(cv, 19, 14, 5, "yellow")
    draw_bottle(cv, 23, 14, 5, "orange")
    draw_bottle(cv, 26, 14, 5, "red")

    # Pewter mugs on right lower shelf + waist counter
    for mx in (32, 37):
        cv.fill_rect(mx, 15, 3, 4, cv.c("steel", 4))
        cv.vline(mx, 15, 18, cv.c("steel", 6))
        cv.vline(mx + 2, 15, 18, cv.c("steel", 1))
    return cv


# ---------------------------------------------------------------------------
# 14. abi-ogv2-traveler-trunk-bedroll (32x16)
# ---------------------------------------------------------------------------

def make_traveler_trunk_bedroll(ramps: dict[str, list[Color]]) -> Canvas:
    cv = Canvas(2, 1, ramps)
    cv.rect_shadow(2, 12, 28, 3)

    # Sturdy 3/4 wooden travel chest (x=2..21, y=2..13): 6px lit lid + 6px front face
    cv.box34(2, 2, 19, 6, 6, "wood", grain="wood", seed=83)
    # Brass corner Reinforcements
    for cx, cy in ((2, 2), (19, 2), (2, 7), (19, 7), (2, 12), (19, 12)):
        cv.fill_rect(cx, cy, 2, 2, cv.c("yellow", 4))
        cv.set_px(cx, cy, cv.c("yellow", 5))
    # Twin crimson-brown leather straps across lid & front with brass buckles
    for sx in (6, 15):
        cv.vline(sx, 2, 13, cv.c("aka", 3))
        cv.vline(sx + 1, 2, 13, cv.c("aka", 1))
        cv.fill_rect(sx, 8, 2, 2, cv.c("yellow", 5))
    # Central brass lock escutcheon
    cv.fill_rect(10, 7, 3, 3, cv.c("yellow", 4))
    cv.set_px(11, 8, cv.c("darkwood", 0))

    # Rolled moss-green wool sleeping mat beside trunk (x=21..30, y=5..12)
    cv.fill_rect(21, 5, 8, 6, cv.c("moss", 3))
    cv.hline(22, 28, 5, cv.c("moss", 5))
    cv.hline(21, 28, 10, cv.c("moss", 0))
    # Spiral end face of bedroll on right
    cv.fill_ellipse(28, 8, 2.0, 2.8, cv.c("moss", 4))
    cv.set_px(28, 8, cv.c("green", 1))
    cv.set_px(28, 7, cv.c("cream", 5))
    cv.vline(24, 5, 10, cv.c("cha", 3))

    # Round cloth-wrapped canteen leaning in front (x=21..26, y=8..14)
    cv.fill_ellipse(23.5, 11.5, 2.8, 2.6, cv.c("teal", 0))
    cv.fill_ellipse(23.5, 11.2, 2.2, 2.0, cv.c("teal", 3))
    cv.set_px(23, 10, cv.c("teal", 5))
    cv.set_px(24, 8, cv.c("yellow", 5))  # brass stopper
    return cv


# ---------------------------------------------------------------------------
# 15. abi-ogv2-fireplace-kettle-armchair (32x32)
# ---------------------------------------------------------------------------

def make_fireplace_kettle_armchair(ramps: dict[str, list[Color]]) -> Canvas:
    cv = Canvas(2, 2, ramps)
    cv.ground_shadow(13, 24.5, 10.5, 3.5)
    cv.ground_shadow(22, 28.0, 6.5, 2.5)

    # Short turned wooden legs of armchair
    for lx in (5, 20):
        cv.fill_rect(lx, 22, 2, 4, cv.c("darkwood", 1))

    # High tufted cognac-leather wingback backrest (x=4..22, y=3..17)
    cv.box34(5, 3, 16, 4, 13, "cha", grain="dark", seed=91)
    # Diamond button tufting on leather backrest
    for ty in (8, 11, 14):
        for tx in (8, 12, 16):
            cv.set_px(tx, ty, cv.c("cha", 1))
            cv.set_px(tx + 1, ty - 1, cv.c("cha", 6))

    # Left & right winged side cheeks + 3/4 rolled leather armrests (x=3..7 and x=19..23)
    cv.box34(3, 7, 4, 6, 10, "cha", grain="dark", seed=92)
    cv.box34(19, 7, 4, 6, 10, "cha", grain="dark", seed=93)

    # Plump 3/4 leather seat cushion (x=7..19, y=14..23)
    cv.box34(7, 14, 12, 5, 5, "rooftile", grain="dark", seed=94)
    # Brass tacks outlining front armrest scrolls & lower skirt!
    for ty in (14, 16, 18, 20):
        cv.set_px(5, ty, cv.c("yellow", 5))
        cv.set_px(21, ty, cv.c("yellow", 4))
    for bx in range(7, 19, 2):
        cv.set_px(bx, 22, cv.c("yellow", 4))

    # Cozy crimson tartan throw cushion nestled on seat (x=8..13, y=12..17)
    cv.fill_poly([(8, 13), (13, 12), (14, 16), (9, 17)], cv.c("red", 3))
    cv.line(9, 13, 12, 16, cv.c("yellow", 4))
    cv.set_px(10, 13, cv.c("red", 5))

    # Small wooden footstool with fluffy curly cream sheepskin fleece in front-right (x=15..28, y=21..29)
    for flx in (16, 26):
        cv.vline(flx, 26, 29, cv.c("wood", 2))
    cv.box34(15, 22, 13, 4, 3, "wood", grain="wood", seed=95)
    # Fluffy sheepskin top
    cv.fill_ellipse(21.5, 23.5, 6.2, 2.4, cv.c("cream", 3))
    cv.fill_ellipse(21.5, 23.0, 5.8, 2.0, cv.c("cream", 5))
    for fx in range(17, 27, 2):
        cv.set_px(fx, 22 + (fx % 2), cv.c("white", 6))
    return cv


# ---------------------------------------------------------------------------
# 16. abi-ogv2-hanging-cured-ham-herbs (32x32, hang)
# ---------------------------------------------------------------------------

def make_hanging_cured_ham_herbs(ramps: dict[str, list[Color]]) -> Canvas:
    cv = Canvas(2, 2, ramps)
    # Heavy 3/4 ceiling timber beam & forged wrought-iron hook bar (x=2..29, y=2..7, NO floor shadow)
    cv.box34(2, 2, 28, 3, 3, "wood", grain="wood", seed=12)
    cv.hline(3, 28, 6, cv.c("steel", 4))
    cv.hline(3, 28, 7, cv.c("steel", 1))
    for hx in (7, 15, 21, 26):
        cv.vline(hx, 6, 9, cv.c("steel", 5))
        cv.set_px(hx + 1, 9, cv.c("steel", 2))

    # 1. Plump smoked ham haunch on left (x=3..11, y=9..28)
    cv.fill_rect(6, 9, 3, 4, cv.c("soil", 1))
    cv.vline(7, 9, 12, cv.c("cream", 6))   # bone hock
    cv.hline(6, 8, 12, cv.c("straw", 4))   # twine tie
    cv.fill_ellipse(7.2, 20.5, 4.2, 7.2, cv.c("aka", 0))
    cv.fill_ellipse(7.0, 20.2, 3.4, 6.4, cv.c("aka", 3))
    cv.fill_ellipse(6.2, 18.5, 2.0, 4.5, cv.c("rooftile", 5))
    # Diamond scored glaze lines on ham
    cv.line(5, 17, 9, 21, cv.c("aka", 1))
    cv.line(5, 21, 9, 25, cv.c("aka", 1))
    cv.line(9, 17, 5, 21, cv.c("aka", 1))
    cv.set_px(6, 17, cv.c("rooftile", 6))

    # 2. Braided white garlic string in center (x=12..17, y=9..26)
    cv.vline(15, 9, 25, cv.c("straw", 3))
    for gy in (12, 16, 20, 24):
        gx = 14 if (gy // 4) % 2 == 0 else 16
        cv.fill_ellipse(gx, gy, 2.1, 1.9, cv.c("soil", 1))
        cv.fill_ellipse(gx, gy, 1.4, 1.3, cv.c("white", 6))
        cv.set_px(gx + 1, gy, cv.c("cream", 4))

    # 3. Second smaller cured ham & curved sausage links (x=18..24, y=9..25)
    cv.vline(21, 9, 11, cv.c("straw", 4))
    for i, (sx, sy) in enumerate(((20, 12), (21, 17), (20, 22))):
        cv.fill_ellipse(sx + 0.5, sy + 1.2, 2.2, 2.5, cv.c("brick", 0))
        cv.fill_ellipse(sx + 0.3, sy + 1.0, 1.4, 1.8, cv.c("brick", 4))
        cv.set_px(sx, sy, cv.c("red", 5))
        if i < 2:
            cv.set_px(sx + 1, sy + 3, cv.c("straw", 5))  # sausage link tie

    # 4. Upside-down dried sage & herb bundle on right (x=24..29, y=9..23)
    cv.hline(25, 27, 10, cv.c("red", 4))  # red twine knot
    herb_pts = [(26, 10), (29, 21), (26, 23), (24, 20)]
    cv.fill_poly(herb_pts, cv.c("moss", 2))
    cv.line(26, 11, 25, 20, cv.c("moss", 5))
    cv.line(26, 11, 27, 22, cv.c("midori", 5))
    cv.line(27, 12, 28, 20, cv.c("moss", 3))
    cv.set_px(25, 21, cv.c("pink", 4))    # dried lavender tips
    cv.set_px(27, 22, cv.c("pink", 4))
    return cv


# ---------------------------------------------------------------------------
# 17. abi-ogv2-dice-card-gambler-table (32x32)
# ---------------------------------------------------------------------------

def make_dice_card_gambler_table(ramps: dict[str, list[Color]]) -> Canvas:
    cv = Canvas(2, 2, ramps)
    cv.ground_shadow(16, 26.5, 13.0, 4.0)

    # Carved mahogany pedestal & splayed claw legs (y=20..28)
    cv.fill_rect(13, 20, 6, 7, cv.c("darkwood", 1))
    cv.vline(15, 21, 26, cv.c("wood", 4))
    cv.line(13, 25, 8, 28, cv.c("darkwood", 1), thick=2)
    cv.line(18, 25, 23, 28, cv.c("darkwood", 0), thick=2)
    cv.set_px(8, 28, cv.c("yellow", 4))
    cv.set_px(23, 28, cv.c("yellow", 3))

    # 3/4 Octagonal gaming tabletop (y=7..21 -> 14px deep top plane!)
    oct_rim_bot = [(9, 9), (22, 9), (28, 13), (28, 18), (22, 22), (9, 22), (3, 18), (3, 13)]
    oct_rim_top = [(9, 7), (22, 7), (28, 11), (28, 16), (22, 20), (9, 20), (3, 16), (3, 11)]
    oct_felt = [(10, 9), (21, 9), (25, 12), (25, 15), (21, 18), (10, 18), (6, 15), (6, 12)]

    cv.fill_poly(oct_rim_bot, cv.c("darkwood", 0))
    cv.fill_poly([(x, y - 1) for x, y in oct_rim_bot], cv.c("wood", 2))
    cv.fill_poly(oct_rim_top, cv.c("wood", 4))
    for i in range(len(oct_rim_top)):
        x1, y1 = oct_rim_top[i]
        x2, y2 = oct_rim_top[(i + 1) % len(oct_rim_top)]
        cv.line(x1, y1, x2, y2, cv.c("darkwood", 0))
    cv.hline(10, 21, 8, cv.c("cedar", 5))

    # Emerald green-baize playing felt
    cv.fill_poly(oct_felt, cv.c("green", 2))
    for y in range(10, 18):
        for x in range(7, 25):
            if cv.get_px(x, y) == cv.c("green", 2) and (x + y < 28):
                cv.set_px(x, y, cv.c("green", 3))

    # Props on green baize:
    # 1. Leather dice shaker cup + two ivory dice (x=8..14, y=9..14)
    cv.fill_rect(8, 9, 3, 4, cv.c("cha", 4))
    cv.hline(8, 10, 9, cv.c("cream", 5))
    # Two 2x2 white ivory dice with dark pips
    for dx, dy in ((12, 11), (15, 12)):
        cv.fill_rect(dx, dy, 2, 2, cv.c("white", 6))
        cv.set_px(dx + 1, dy, cv.c("ink", 0))

    # 2. Stacked glittering gold coins (x=18..23, y=12..16)
    for cx, ch in ((19, 3), (22, 2)):
        for cy in range(15 - ch, 16):
            cv.hline(cx, cx + 1, cy, cv.c("yellow", 5 if cy == 15 - ch else 3))
            cv.set_px(cx + 1, cy, cv.c("orange", 4))

    # 3. Three splayed ornate tarot-style cards (no text!)
    for cx, cy, col_pip in ((10, 15, "red"), (13, 15, "blue"), (16, 16, "yellow")):
        cv.fill_rect(cx, cy, 2, 3, cv.c("cream", 6))
        cv.set_px(cx, cy + 1, cv.c(col_pip, 4))

    # 4. Small glowing brass oil lamp on back-right rim (x=21..24, y=5..10)
    cv.hline(21, 24, 10, cv.c("yellow", 3))
    cv.fill_rect(22, 8, 2, 2, cv.c("yellow", 4))
    cv.set_px(22, 7, cv.c("yellow", 5))
    cv.set_px(22, 6, cv.c("orange", 4))
    return cv


# ---------------------------------------------------------------------------
# 18. abi-ogv2-inn-room-tag-pigeonhole (32x32, hang)
# ---------------------------------------------------------------------------

def make_inn_room_tag_pigeonhole(ramps: dict[str, list[Color]]) -> Canvas:
    cv = Canvas(2, 2, ramps)
    # Wall-mounted walnut pigeonhole cabinet (NO floor ground shadow; 5px 3/4 top cornice!)
    cv.box34(3, 4, 26, 5, 21, "darkwood", grain="wood", seed=59)
    # Protruding 3/4 bottom ledge
    cv.box34(2, 25, 28, 2, 2, "wood", grain="wood", seed=61)

    # Top shelf props: small brass bell (left) & sealed emerald flask (right)
    cv.hline(7, 9, 6, cv.c("darkwood", 1))
    cv.fill_rect(7, 4, 3, 2, cv.c("yellow", 4))
    cv.set_px(8, 3, cv.c("yellow", 5))
    draw_bottle(cv, 22, 2, 5, "teal")

    # 3x3 Walnut pigeonhole grid (cols at x=5..10, 13..18, 21..26; rows at y=10..13, 15..18, 20..23)
    cols = (5, 13, 21)
    rows = (10, 15, 20)
    for r_i, ry in enumerate(rows):
        for c_i, cx in enumerate(cols):
            cv.fill_rect(cx, ry, 6, 4, cv.c("ink", 0))
            cv.hline(cx, cx + 5, ry + 3, cv.c("wood", 3))

    # Rolled guest letters & wax-sealed envelopes inside selected cubbies (NO text!)
    # (0,0): cream envelope with red wax dot
    cv.fill_rect(6, 11, 4, 2, cv.c("cream", 5))
    cv.set_px(8, 12, cv.c("red", 4))
    # (0,2): rolled white scroll with blue ribbon
    cv.hline(22, 25, 12, cv.c("white", 6))
    cv.set_px(24, 12, cv.c("blue", 4))
    # (1,1): two stacked letters
    cv.fill_rect(14, 16, 4, 2, cv.c("white", 5))
    cv.set_px(16, 16, cv.c("green", 4))
    # (2,0): cream letter
    cv.fill_rect(6, 21, 4, 2, cv.c("kinari", 5))

    # Dangling gleaming brass oval room fobs/plaques on hooks with colored tassels!
    fobs = [
        (15, 11, "red"),
        (7, 16, "blue"),
        (23, 16, "green"),
        (15, 21, "red"),
        (23, 21, "blue"),
    ]
    for fx, fy, tassel in fobs:
        cv.set_px(fx, fy - 1, cv.c("steel", 4))       # brass/iron hook
        cv.fill_rect(fx, fy, 2, 3, cv.c("yellow", 4))  # brass oval fob plaque
        cv.set_px(fx, fy, cv.c("yellow", 5))
        cv.set_px(fx + 1, fy + 2, cv.c("orange", 3))
        cv.set_px(fx, fy + 3, cv.c(tassel, 4))         # colored cord tassel
    return cv


# ---------------------------------------------------------------------------
# Metadata & Execution
# ---------------------------------------------------------------------------

SPECS: list[tuple[dict, object]] = [
    (
        {
            "id": "abi-ogv2-guild-quest-notice-board",
            "name": "모험가 길드 봉랍 의뢰 공고판",
            "desc": "작은 지붕 아래 봉랍 의뢰서와 단검이 꽂힌 참나무 길드 공고판",
            "w": 3, "total_h": 2, "h": 1, "up": 16,
            "kind": "wall", "gate_kind": "tall_furniture",
            "category": "guild", "category_ko": "길드",
            "use": ["read"],
            "tags": ["길드", "의뢰", "공고판", "봉랍", "모험가", "단검"],
        },
        make_guild_quest_notice_board,
    ),
    (
        {
            "id": "abi-ogv2-guild-reception-counter",
            "name": "모험가 길드 등급패 접수 카운터",
            "desc": "황동 천칭과 등급 휘장함, 호출 종을 갖춘 참나무 석재 접수대",
            "w": 4, "total_h": 2, "h": 1, "up": 16,
            "kind": "floor", "gate_kind": "low_furniture",
            "category": "counter", "category_ko": "카운터",
            "use": ["counter"],
            "tags": ["길드", "카운터", "접수대", "천칭", "등급패", "모험가"],
        },
        make_guild_reception_counter,
    ),
    (
        {
            "id": "abi-ogv2-monster-trophy-wyvern-head",
            "name": "참나무 방패판 와이번 뿔 박제",
            "desc": "참나무 문장 방패판에 고정한 진홍 비늘 와이번 머리 박제 장식",
            "w": 2, "total_h": 2, "h": 0, "up": 32,
            "kind": "hang", "gate_kind": "wall_mounted",
            "category": "decor", "category_ko": "장식",
            "use": ["read"],
            "tags": ["와이번", "박제", "트로피", "방패판", "길드", "벽장식"],
        },
        make_monster_trophy_wyvern_head,
    ),
    (
        {
            "id": "abi-ogv2-adventurer-gear-locker-rack",
            "name": "모험가 배낭과 랜턴 장비 보관대",
            "desc": "가죽 배낭과 밧줄, 황동 랜턴과 망토를 수납한 목재 장비 선반",
            "w": 3, "total_h": 2, "h": 1, "up": 16,
            "kind": "wall", "gate_kind": "tall_furniture",
            "category": "storage", "category_ko": "수납",
            "use": ["search"],
            "tags": ["모험가", "배낭", "랜턴", "밧줄", "보관대", "장비"],
        },
        make_adventurer_gear_locker_rack,
    ),
    (
        {
            "id": "abi-ogv2-tavern-oak-tap-bar",
            "name": "황동 맥주 탭과 거품 잔 주점 바",
            "desc": "삼구 황동 생맥주 탭과 거품 가득한 잔이 놓인 참나무 주점 바",
            "w": 4, "total_h": 2, "h": 1, "up": 16,
            "kind": "floor", "gate_kind": "low_furniture",
            "category": "counter", "category_ko": "카운터",
            "use": ["counter"],
            "tags": ["주점", "카운터", "맥주탭", "생맥주", "참나무", "술집"],
        },
        make_tavern_oak_tap_bar,
    ),
    (
        {
            "id": "abi-ogv2-stacked-ale-keg-cradle",
            "name": "무쇠 테 에일 오크통 이단 거치대",
            "desc": "무쇠 테를 두른 에일 오크통과 물받이 양동이가 놓인 이단 거치대",
            "w": 3, "total_h": 2, "h": 1, "up": 16,
            "kind": "wall", "gate_kind": "tall_furniture",
            "category": "tavern", "category_ko": "주점",
            "use": ["search"],
            "tags": ["주점", "오크통", "에일", "맥주통", "거치대", "양조"],
        },
        make_stacked_ale_keg_cradle,
    ),
    (
        {
            "id": "abi-ogv2-hearth-roast-spit-fire",
            "name": "회전 통구이 꼬치와 무쇠솥 화덕",
            "desc": "이글거리는 숯불 위 통구이 고기와 무쇠 수프 솥이 걸린 돌 화덕",
            "w": 3, "total_h": 2, "h": 1, "up": 16,
            "kind": "wall", "gate_kind": "structure",
            "category": "hearth", "category_ko": "벽난로",
            "use": ["light"],
            "tags": ["화덕", "벽난로", "통구이", "무쇠솥", "모닥불", "주점"],
        },
        make_hearth_roast_spit_fire,
    ),
    (
        {
            "id": "abi-ogv2-tavern-round-mug-table",
            "name": "맥주 조끼와 스튜 통나무 원탁",
            "desc": "거품 맥주잔과 구운 빵, 따뜻한 스튜 그릇이 차려진 주점 원탁",
            "w": 2, "total_h": 2, "h": 1, "up": 16,
            "kind": "floor", "gate_kind": "low_furniture",
            "category": "table", "category_ko": "식탁",
            "use": ["sit"],
            "tags": ["원탁", "식탁", "주점", "맥주잔", "스튜", "의자"],
        },
        make_tavern_round_mug_table,
    ),
    (
        {
            "id": "abi-ogv2-bard-lute-stage-corner",
            "name": "류트와 작은 북 음유시인 연주단",
            "desc": "붉은 융단 위 류트와 손북, 보면대와 촛불을 갖춘 목재 연주단",
            "w": 3, "total_h": 2, "h": 1, "up": 16,
            "kind": "floor", "gate_kind": "low_furniture",
            "category": "tavern", "category_ko": "주점",
            "use": ["sit"],
            "tags": ["음유시인", "류트", "연주단", "무대", "주점", "악기"],
        },
        make_bard_lute_stage_corner,
    ),
    (
        {
            "id": "abi-ogv2-inn-bunk-bed-oak",
            "name": "양모 담요 참나무 여관 이층침대",
            "desc": "측면 사다리와 격자무늬 양모 담요를 갖춘 튼튼한 참나무 이층침대",
            "w": 2, "total_h": 3, "h": 2, "up": 16,
            "kind": "floor", "gate_kind": "tall_furniture",
            "category": "bed", "category_ko": "침대",
            "use": ["sleep"],
            "tags": ["여관", "이층침대", "침대", "참나무", "양모담요", "숙소"],
        },
        make_inn_bunk_bed_oak,
    ),
    (
        {
            "id": "abi-ogv2-inn-washstand-pitcher",
            "name": "백자 물주전자와 대야 여관 세면대",
            "desc": "푸른 테 백자 대야와 물주전자, 비누와 수건이 걸린 삼나무 세면대",
            "w": 2, "total_h": 2, "h": 1, "up": 16,
            "kind": "wall", "gate_kind": "low_furniture",
            "category": "inn", "category_ko": "여관",
            "use": ["search"],
            "tags": ["여관", "세면대", "물주전자", "대야", "수건", "삼나무"],
        },
        make_inn_washstand_pitcher,
    ),
    (
        {
            "id": "abi-ogv2-bounty-poster-pillar-rack",
            "name": "수배 초상화 육각 기둥 알림대",
            "desc": "랜턴 지붕 아래 수배 초상화 전단이 둘러 붙은 참나무 육각 기둥",
            "w": 1, "total_h": 2, "h": 1, "up": 16,
            "kind": "floor", "gate_kind": "tall_furniture",
            "category": "guild", "category_ko": "길드",
            "use": ["read"],
            "tags": ["길드", "수배서", "초상화", "기둥", "알림대", "랜턴"],
        },
        make_bounty_poster_pillar_rack,
    ),
    (
        {
            "id": "abi-ogv2-tavern-bottle-backbar",
            "name": "호박빛 증류주와 와인 주점 뒷선반",
            "desc": "거울 아치 선반마다 호박빛 증류주와 루비 와인병이 진열된 뒷선반",
            "w": 3, "total_h": 2, "h": 1, "up": 16,
            "kind": "wall", "gate_kind": "tall_furniture",
            "category": "tavern", "category_ko": "주점",
            "use": ["search"],
            "tags": ["주점", "뒷선반", "술병", "와인", "증류주", "진열장"],
        },
        make_tavern_bottle_backbar,
    ),
    (
        {
            "id": "abi-ogv2-traveler-trunk-bedroll",
            "name": "가죽 벨트 여장 궤짝과 침낭 묶음",
            "desc": "황동 모서리 나무 궤짝 옆에 둥글게 만 양모 침낭과 수통을 둔 짐",
            "w": 2, "total_h": 1, "h": 1, "up": 0,
            "kind": "floor", "gate_kind": "container",
            "category": "storage", "category_ko": "수납",
            "use": ["open"],
            "tags": ["궤짝", "침낭", "여행짐", "수통", "모험가", "수납"],
        },
        make_traveler_trunk_bedroll,
    ),
    (
        {
            "id": "abi-ogv2-fireplace-kettle-armchair",
            "name": "누빔 가죽 안락의자와 양털 발받침",
            "desc": "황동 징을 박은 갈색 가죽 날개 안락의자와 복슬한 양털 발받침",
            "w": 2, "total_h": 2, "h": 1, "up": 16,
            "kind": "floor", "gate_kind": "low_furniture",
            "category": "chair", "category_ko": "의자",
            "use": ["sit"],
            "tags": ["안락의자", "의자", "가죽", "발받침", "양털", "여관"],
        },
        make_fireplace_kettle_armchair,
    ),
    (
        {
            "id": "abi-ogv2-hanging-cured-ham-herbs",
            "name": "훈제 햄 다리와 마늘 향초 들보걸이",
            "desc": "무쇠 갈고리 들보에 훈제 햄과 엮은 마늘, 말린 향초를 매단 걸이",
            "w": 2, "total_h": 2, "h": 0, "up": 32,
            "kind": "hang", "gate_kind": "wall_mounted",
            "category": "kitchen", "category_ko": "주방",
            "use": [],
            "tags": ["훈제햄", "마늘", "향초", "소시지", "주방", "들보걸이"],
        },
        make_hanging_cured_ham_herbs,
    ),
    (
        {
            "id": "abi-ogv2-dice-card-gambler-table",
            "name": "상아 주사위와 금화 녹색 유희탁",
            "desc": "녹색 천 팔각 탁자 위에 상아 주사위와 금화 더미, 패를 펼친 유희탁",
            "w": 2, "total_h": 2, "h": 1, "up": 16,
            "kind": "floor", "gate_kind": "low_furniture",
            "category": "table", "category_ko": "식탁",
            "use": ["sit"],
            "tags": ["유희탁", "주사위", "금화", "팔각탁자", "주점", "식탁"],
        },
        make_dice_card_gambler_table,
    ),
    (
        {
            "id": "abi-ogv2-inn-room-tag-pigeonhole",
            "name": "황동 객실 번호패 여관 벽걸이함",
            "desc": "객실 번호패 걸이판과 봉인 서신, 황동 종을 갖춘 호두나무 벽걸이함",
            "w": 2, "total_h": 2, "h": 0, "up": 32,
            "kind": "hang", "gate_kind": "wall_mounted",
            "category": "inn", "category_ko": "여관",
            "use": ["search"],
            "tags": ["여관", "객실번호패", "걸이판", "서신함", "벽걸이함", "황동종"],
        },
        make_inn_room_tag_pigeonhole,
    ),
]

REQUIRED_KEYS = {
    "id", "name", "desc", "w", "total_h", "h", "up",
    "kind", "gate_kind", "category", "category_ko", "use", "tags",
}


def main() -> None:
    ramps, allowed_rgb, _ = load_ramps("fable-city.json")
    OUT_TRACK.mkdir(parents=True, exist_ok=True)
    PIECES_DIR.mkdir(parents=True, exist_ok=True)

    meta_items: list[dict] = []
    reports: list[dict] = []
    seen_descs: set[str] = set()

    for meta, builder in SPECS:
        assert set(meta.keys()) == REQUIRED_KEYS, f"Key mismatch on {meta['id']}: {set(meta.keys()) ^ REQUIRED_KEYS}"
        assert meta["total_h"] == meta["h"] + (meta["up"] // 16), f"Height invariant failed on {meta['id']}"
        if meta["kind"] == "hang":
            assert meta["h"] == 0, f"hang item {meta['id']} must have h=0"
        assert meta["desc"] not in seen_descs, f"Duplicate desc on {meta['id']}"
        seen_descs.add(meta["desc"])
        for t in meta["tags"]:
            assert not ASCII_WORD_RE.search(t), f"ASCII tag '{t}' on {meta['id']}"

        cv: Canvas = builder(ramps)
        assert cv.w == meta["w"] * 16 and cv.h == meta["total_h"] * 16, f"Dim mismatch on {meta['id']}"
        rep = save_and_verify(cv, PIECES_DIR, meta["id"], allowed_rgb, min_colors=8)
        reports.append(rep)
        meta_items.append(meta)

    validate_worker_meta(meta_items, 18, "atlas_biome_interior")
    META_PATH.write_text(json.dumps(meta_items, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(f"[W02 OK] Generated & verified {len(reports)} sprites -> {PIECES_DIR}")
    for r in reports:
        print(f"  - {r['id']:38s} {r['width']:2d}x{r['height']:2d}  colors={r['colors']:2d}  sha={r['sha']}")


if __name__ == "__main__":
    main()
