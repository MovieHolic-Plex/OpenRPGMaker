#!/usr/bin/env python3
"""Worker W11: `wizarding_world` Magic Academy Classrooms, Dorms, Shops & Courtyard (20 sprites).

12 Indoor (`wizardingRoomSpec.json` + `wizardingWorldTileset.json`) + 8 Outdoor (`wizardingWorldTileset.json`),
locked 100% to `fable-city.json` (`pv=0, av=0, #000000=0px`).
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

OUT_BASE = ROOT / "tiledata" / "fantasy-ogv2-280" / "track3-wizarding"
PIECES_DIR = OUT_BASE / "pieces"
META_PATH = OUT_BASE / "meta_w11.json"

RAMPS, ALLOWED, _ = load_ramps("fable-city.json")


def draw_01_astronomy_telescope() -> Canvas:
    # 2x3 (32x48) brass refractor telescope on mahogany & geared equatorial mount
    cv = Canvas(2, 3, RAMPS)
    cv.ground_shadow(15, 43, 11, 4)
    # Tripod mahogany legs
    for tx, ty in ((6, 44), (16, 45), (26, 43)):
        cv.line(16, 28, tx, ty, cv.c("darkwood", 0), 3)
        cv.line(16, 28, tx, ty - 1, cv.c("wood", 4), 1)
        cv.fill_rect(tx - 1, ty - 1, 3, 2, cv.c("yellow", 3))
    # Brass central pier & equatorial gear housing
    cv.box34(12, 20, 8, 3, 9, "yellow", grain="metal")
    cv.fill_ellipse(16, 23, 5, 5, cv.c("yellow", 1))
    cv.fill_ellipse(16, 23, 4, 4, cv.c("yellow", 4))
    cv.set_px(16, 23, cv.c("steel", 5))
    # Counterweight rod & brass weight
    cv.line(16, 22, 25, 31, cv.c("steel", 3), 1)
    cv.fill_ellipse(24, 30, 3, 2, cv.c("steel", 1))
    cv.fill_ellipse(24, 29.5, 2, 1.5, cv.c("steel", 4))
    # Angled gleaming brass main telescope tube (bottom-left eyepiece -> upper-right objective lens)
    for step in range(24):
        cx = int(round(6 + step * 0.92))
        cy = int(round(25 - step * 0.78))
        rad = 2 if step < 8 else (3 if step < 19 else 4)
        cv.fill_ellipse(cx, cy, rad, rad, cv.c("yellow", 0))
        cv.fill_ellipse(cx, cy - 0.4, max(1, rad - 1), max(1, rad - 1), cv.c("yellow", 4 if step % 6 != 0 else 2))
        cv.set_px(cx - 1, cy - max(1, rad - 2), cv.c("yellow", 5))
    # Sapphire objective glass lens at upper-right
    cv.fill_ellipse(28, 7, 3.5, 4.2, cv.c("yellow", 0))
    cv.fill_ellipse(28, 7, 2.5, 3.2, cv.c("blue", 3))
    cv.fill_ellipse(27.5, 6.2, 1.5, 2.0, cv.c("glass", 6))
    # Finder scope on top
    cv.line(11, 17, 21, 9, cv.c("yellow", 0), 2)
    cv.line(11, 16, 21, 8, cv.c("yellow", 5), 1)
    # Eyepiece brass cup
    cv.fill_rect(3, 25, 3, 3, cv.c("darkwood", 1))
    cv.set_px(4, 26, cv.c("yellow", 4))
    return cv


def draw_02_divination_table() -> Canvas:
    # 2x2 (32x32) fringed crimson/violet divination round table + misty crystal orb & tea cup
    cv = Canvas(2, 2, RAMPS)
    cv.ground_shadow(16, 27, 13, 5)
    # Two velvet pouf cushions flanking
    for px, py, rmp in ((5, 24, "pink"), (26, 24, "navy")):
        cv.fill_ellipse(px, py + 1, 4.5, 3, cv.c(rmp, 0))
        cv.fill_ellipse(px, py, 4.0, 2.5, cv.c(rmp, 3))
        cv.set_px(px, py - 1, cv.c("yellow", 4))
    # Carved pedestal leg
    cv.fill_rect(14, 21, 4, 7, cv.c("darkwood", 1))
    cv.vline(15, 21, 27, cv.c("wood", 3))
    # Draped crimson/plum tablecloth skirt + golden tassels
    cv.cylinder34(16, 13, 11, 6, 8, "maple", rim_ramp="red", seed=5)
    for dx in range(-10, 11, 3):
        cv.vline(16 + dx, 20, 22, cv.c("yellow", 4))
    # Indigo inner cloth runner
    cv.fill_ellipse(16, 13, 8, 4, cv.c("navy", 2))
    # Misty crystal ball on brass claw stand
    cv.fill_rect(13, 12, 5, 2, cv.c("yellow", 3))
    cv.fill_ellipse(15, 8.5, 4.2, 4.2, cv.c("glass", 1))
    cv.fill_ellipse(15, 8.5, 3.3, 3.3, cv.c("glass", 4))
    cv.fill_ellipse(14.5, 7.5, 2.0, 1.8, cv.c("pink", 4))
    cv.set_px(13, 6, cv.c("white", 6))
    # Porcelain teacup & saucer with tea leaves
    cv.fill_ellipse(21, 14, 2.6, 1.5, cv.c("white", 4))
    cv.fill_rect(20, 12, 3, 2, cv.c("white", 5))
    cv.set_px(21, 12, cv.c("cha", 2))
    # Small brass candle
    cv.vline(10, 10, 13, cv.c("cream", 5))
    cv.set_px(10, 9, cv.c("orange", 4))
    cv.set_px(10, 8, cv.c("yellow", 5))
    return cv


def draw_03_broomstick_rack() -> Canvas:
    # 3x2 (48x32) oak broomstick display stand with 3 racing brooms & wax kit
    cv = Canvas(3, 2, RAMPS)
    cv.rect_shadow(4, 24, 39, 6)
    # Oak display base & upright back frame
    cv.box34(4, 21, 40, 4, 5, "wood", grain="wood", seed=11)
    for px in (7, 40):
        cv.box34(px, 5, 3, 2, 17, "darkwood", grain="wood")
    cv.box34(6, 7, 36, 2, 3, "wood", grain="wood")
    # 3 Diagonal/Vertical sleek racing broomsticks
    brooms = [
        (14, "cedar", "yellow", "straw"),
        (23, "darkwood", "steel", "cha"),
        (32, "maple", "yellow", "wood"),
    ]
    for bx, h_rmp, trim_rmp, twig_rmp in brooms:
        # Handle
        cv.vline(bx, 3, 20, cv.c(h_rmp, 0))
        cv.vline(bx + 1, 3, 20, cv.c(h_rmp, 4))
        cv.set_px(bx + 1, 4, cv.c(trim_rmp, 5))
        # Brass stirrups
        cv.hline(bx - 1, bx + 2, 13, cv.c(trim_rmp, 4))
        # Bound bristled tail at bottom
        cv.fill_poly([(bx, 16), (bx - 3, 23), (bx + 4, 23), (bx + 1, 16)], cv.c(twig_rmp, 2))
        cv.line(bx, 17, bx - 2, 22, cv.c(twig_rmp, 4))
        cv.line(bx + 1, 17, bx + 2, 22, cv.c(twig_rmp, 3))
        cv.hline(bx - 2, bx + 2, 17, cv.c(trim_rmp, 4))
        cv.hline(bx - 2, bx + 3, 19, cv.c(trim_rmp, 3))
    # Polish wax tin & cloth on base right
    cv.box34(35, 19, 6, 2, 3, "red", grain="metal")
    cv.fill_ellipse(38, 19, 2, 1, cv.c("yellow", 4))
    return cv


def draw_04_portrait_gallery() -> Canvas:
    # 3x2 (48x32) hang: 3 ornate gilded wizard portraits (no drop shadow!)
    cv = Canvas(3, 2, RAMPS)
    frames = [
        (2, 3, 13, 25, "navy", "blue", "white"),     # Archmage in blue hat
        (17, 2, 14, 27, "maple", "red", "yellow"),   # Witch in pointed hat
        (33, 4, 13, 24, "foliage", "steel", "cream") # Enchanted knight
    ]
    for fx, fy, fw, fh, bg, garment, acc in frames:
        # Gilded carved frame
        cv.fill_rect(fx, fy, fw, fh, cv.c("yellow", 0))
        cv.fill_rect(fx + 1, fy + 1, fw - 2, fh - 2, cv.c("yellow", 4))
        cv.hline(fx + 1, fx + fw - 2, fy + 1, cv.c("yellow", 5))
        # Corner bosses
        for cx, cy in ((fx + 1, fy + 1), (fx + fw - 2, fy + 1), (fx + 1, fy + fh - 2), (fx + fw - 2, fy + fh - 2)):
            cv.set_px(cx, cy, cv.c("orange", 4))
        # Canvas background
        cv.fill_rect(fx + 2, fy + 2, fw - 4, fh - 4, cv.c(bg, 1))
        mcx = fx + fw // 2
        # Bust shoulders & robe
        cv.fill_poly([(mcx - 4, fy + fh - 3), (mcx + 4, fy + fh - 3), (mcx + 3, fy + 14), (mcx - 3, fy + 14)], cv.c(garment, 3))
        cv.vline(mcx, fy + 15, fy + fh - 4, cv.c(acc, 4))
        # Head
        cv.fill_ellipse(mcx, fy + 11, 2.5, 3.0, cv.c("kinari", 4))
        # Hat / beard / visor detail
        if bg == "navy":
            cv.fill_poly([(mcx, fy + 4), (mcx - 3, fy + 9), (mcx + 3, fy + 9)], cv.c("blue", 4))
            cv.fill_poly([(mcx - 2, fy + 13), (mcx + 2, fy + 13), (mcx, fy + 18)], cv.c("white", 5))
        elif bg == "maple":
            cv.fill_poly([(mcx + 1, fy + 4), (mcx - 4, fy + 9), (mcx + 4, fy + 9)], cv.c("darkwood", 1))
            cv.hline(mcx - 4, mcx + 4, fy + 9, cv.c("yellow", 4))
        else:
            cv.fill_ellipse(mcx, fy + 10, 2.8, 3.0, cv.c("steel", 5))
            cv.hline(mcx - 1, mcx + 1, fy + 10, cv.c("glass", 5))
    return cv


def draw_05_transfiguration_desk() -> Canvas:
    # 3x2 (48x32) oak classroom desk with silver birdcage, owl feather, goblet & wand
    cv = Canvas(3, 2, RAMPS)
    cv.rect_shadow(3, 24, 41, 6)
    # Bench behind/underneath & desk body
    cv.box34(4, 12, 40, 7, 10, "wood", grain="wood", seed=23)
    # Carved knee kneehole arch in front
    cv.fill_rect(17, 22, 14, 7, cv.c("darkwood", 1))
    cv.hline(17, 30, 22, cv.c("darkwood", 0))
    # Brass domed birdcage on left of desktop
    cv.fill_ellipse(12, 14, 4.5, 2.0, cv.c("yellow", 2))
    for dx in (-3, -1, 1, 3):
        cv.vline(12 + dx, 6, 14, cv.c("steel", 5))
    cv.stroke_ellipse(12, 7, 4, 4, cv.c("steel", 4))
    cv.set_px(12, 3, cv.c("yellow", 5))
    # Tiny bluebird inside cage
    cv.fill_ellipse(12, 10, 1.8, 1.4, cv.c("blue", 4))
    # Open textbook in middle
    cv.fill_rect(20, 13, 9, 5, cv.c("red", 2))
    cv.fill_rect(21, 13, 3, 4, cv.c("cream", 5))
    cv.fill_rect(25, 13, 3, 4, cv.c("cream", 4))
    # Silver goblet & white feather + wand on right
    cv.vline(33, 11, 15, cv.c("steel", 5))
    cv.fill_ellipse(33, 10, 2, 1.5, cv.c("steel", 6))
    cv.line(36, 16, 41, 12, cv.c("white", 6), 1)
    cv.line(30, 17, 38, 17, cv.c("darkwood", 2), 1)
    cv.set_px(38, 17, cv.c("glass", 6))
    return cv


def draw_06_wizard_chess_table() -> Canvas:
    # 2x2 (32x32) stone pedestal table with marble chessboard & sculpted pieces
    cv = Canvas(2, 2, RAMPS)
    cv.ground_shadow(16, 27, 12, 4.5)
    # Fluted stone pedestal
    cv.box34(11, 20, 10, 2, 8, "stone", grain="stone")
    # Carved marble table top
    cv.box34(4, 10, 24, 9, 4, "stone", grain="stone", seed=41)
    # 6x4 checkered marble board inlaid on top plane
    for gy in range(4):
        for gx in range(6):
            light = (gx + gy) % 2 == 0
            col = cv.c("white", 5) if light else cv.c("kuro", 2)
            cv.fill_rect(7 + gx * 3, 11 + gy * 2, 3, 2, col)
    # Miniature animated knight & king pieces (crimson vs alabaster)
    for px, py, rmp in ((9, 8, "white"), (13, 7, "white"), (19, 8, "red"), (22, 7, "red")):
        cv.vline(px, py, py + 4, cv.c(rmp, 0))
        cv.vline(px + 1, py, py + 4, cv.c(rmp, 4))
        cv.set_px(px + 1, py - 1, cv.c("yellow", 5))
    return cv


def draw_07_monster_book_lectern() -> Canvas:
    # 1x2 (16x32) oak & iron lectern holding buckled furry fanged monster book
    cv = Canvas(1, 2, RAMPS)
    cv.ground_shadow(8, 28, 6, 3)
    # Pedestal base & shaft
    cv.box34(3, 24, 10, 2, 4, "darkwood", grain="wood")
    cv.box34(6, 15, 4, 2, 10, "wood", grain="wood")
    # Slanted iron-clamped lectern tray
    cv.box34(2, 7, 12, 7, 4, "darkwood", grain="wood")
    # Furry monster book with 4 yellow eyes, jagged ivory fangs & leather strap buckle
    cv.fill_rect(3, 6, 10, 7, cv.c("cha", 3))
    for fx in range(3, 13, 2):
        cv.set_px(fx, 5, cv.c("cha", 4))
        cv.set_px(fx, 13, cv.c("white", 6))  # fangs!
    # Leather belt & brass buckle clamping it shut
    cv.vline(8, 5, 13, cv.c("darkwood", 1))
    cv.fill_rect(7, 8, 3, 3, cv.c("yellow", 4))
    # Glowing monster eyes peeking out
    for ex in (5, 6, 10, 11):
        cv.set_px(ex, 7, cv.c("yellow", 5))
    cv.set_px(5, 12, cv.c("red", 4))
    cv.set_px(10, 12, cv.c("red", 4))
    return cv


def draw_08_house_banners() -> Canvas:
    # 3x2 (48x32) hang: 4 heraldic house silk banners on golden crossbar (no drop shadow!)
    cv = Canvas(3, 2, RAMPS)
    cv.hline(2, 45, 3, cv.c("yellow", 0))
    cv.hline(2, 45, 4, cv.c("yellow", 4))
    for fx in (2, 45):
        cv.fill_rect(fx - 1, 2, 2, 3, cv.c("yellow", 5))
    houses = [
        (4, "red", "yellow"),      # Lion crimson/gold
        (15, "green", "steel"),    # Serpent emerald/silver
        (26, "blue", "orange"),    # Eagle sapphire/bronze
        (37, "yellow", "kuro"),    # Badger gold/charcoal
    ]
    for bx, main_r, emb_r in houses:
        w = 8
        # Banner body + swallowtail bottom
        cv.fill_rect(bx, 5, w, 20, cv.c(main_r, 0))
        cv.fill_rect(bx + 1, 5, w - 2, 19, cv.c(main_r, 3))
        cv.vline(bx + 1, 5, 23, cv.c(main_r, 4))
        for dx in range(w):
            drop = 4 - abs(dx - (w // 2 - 0.5))
            h_tail = max(1, int(drop))
            cv.vline(bx + dx, 24, 24 + h_tail, cv.c(main_r, 2 if 0 < dx < w - 1 else 0))
            cv.set_px(bx + dx, 24 + h_tail + 1, cv.c(emb_r, 4))
        # Heraldic diamond & emblem silhouette in center
        cv.fill_ellipse(bx + 3.5, 14, 2.5, 3.5, cv.c(emb_r, 4))
        cv.set_px(bx + 3, 13, cv.c(emb_r, 5))
    return cv


def draw_09_magic_sweets_counter() -> Canvas:
    # 3x2 (48x32) whimsical pink/cream/mint candy shop counter with bean jars & frog boxes
    cv = Canvas(3, 2, RAMPS)
    cv.rect_shadow(3, 24, 41, 6)
    cv.box34(3, 13, 42, 6, 10, "cream", grain="wood", seed=9)
    # Candy-striped front panels (pink & mint teal)
    for sx in range(5, 42, 4):
        rmp = "pink" if ((sx - 5) // 4) % 2 == 0 else "teal"
        cv.fill_rect(sx, 20, 3, 7, cv.c(rmp, 3))
        cv.hline(sx, sx + 2, 20, cv.c("yellow", 4))
    # Colorful glass candy jars on counter top
    for jx, candy_r in ((8, "red"), (14, "green"), (20, "yellow"), (26, "pink")):
        cv.fill_rect(jx, 8, 4, 6, cv.c("glass", 5))
        cv.fill_rect(jx + 1, 9, 2, 4, cv.c(candy_r, 4))
        cv.hline(jx, jx + 3, 7, cv.c("yellow", 4))
    # Pentagonal blue-and-gold chocolate frog boxes & brass scale on right
    cv.fill_poly([(33, 8), (30, 11), (31, 15), (35, 15), (36, 11)], cv.c("navy", 3))
    cv.stroke_ellipse(33, 11, 2, 2, cv.c("yellow", 5))
    cv.vline(40, 8, 15, cv.c("yellow", 4))
    cv.hline(38, 42, 9, cv.c("yellow", 5))
    cv.fill_ellipse(38, 12, 1.5, 1, cv.c("yellow", 4))
    cv.fill_ellipse(42, 12, 1.5, 1, cv.c("yellow", 4))
    return cv


def draw_10_self_writing_quill_desk() -> Canvas:
    # 2x2 (32x32) carved walnut professor desk with hovering emerald peacock quill & scrolls
    cv = Canvas(2, 2, RAMPS)
    cv.rect_shadow(3, 24, 25, 6)
    cv.box34(3, 12, 26, 7, 10, "darkwood", grain="wood", seed=55)
    # Gold drawer pulls on front
    for dx in (7, 22):
        cv.fill_rect(dx, 21, 3, 2, cv.c("yellow", 4))
    # Parchment sheet & rolled scrolls
    cv.fill_rect(11, 13, 9, 5, cv.c("cream", 5))
    cv.hline(12, 18, 15, cv.c("ink", 1))
    # Brass inkpot + upright hovering emerald/teal peacock feather quill with magic sparkles
    cv.fill_rect(18, 11, 3, 3, cv.c("yellow", 3))
    cv.line(15, 14, 21, 3, cv.c("white", 6), 1)
    cv.fill_ellipse(20, 5, 2.8, 3.8, cv.c("teal", 3))
    cv.fill_ellipse(20, 4.5, 1.6, 2.0, cv.c("blue", 4))
    cv.set_px(20, 4, cv.c("yellow", 5))
    # Stack of books & lit candle on left
    cv.box34(5, 10, 5, 2, 3, "red", grain="wood")
    cv.vline(8, 6, 10, cv.c("cream", 6))
    cv.flame(8, 6, 3)
    return cv


def draw_11_enchanted_armor_niche() -> Canvas:
    # 2x3 (32x48) gothic stone wall niche framing glowing-visor silver suit of armor
    cv = Canvas(2, 3, RAMPS)
    cv.rect_shadow(3, 41, 25, 5)
    # Stone gothic pointed arch niche
    cv.box34(3, 8, 26, 4, 34, "stone", grain="stone", seed=77)
    cv.fill_poly([(16, 4), (4, 12), (28, 12)], cv.c("stone", 4))
    cv.line(16, 4, 4, 12, cv.c("stone", 0))
    cv.line(16, 4, 28, 12, cv.c("stone", 0))
    # Deep recessed alcove interior
    cv.fill_rect(7, 13, 18, 27, cv.c("pavement", 0))
    cv.fill_poly([(16, 8), (7, 14), (25, 14)], cv.c("pavement", 0))
    # Silver knight armor inside with glowing cyan visor & heraldic shield
    # Helmet + cyan visor glow
    cv.fill_ellipse(16, 16, 3.5, 4.0, cv.c("steel", 4))
    cv.hline(14, 18, 16, cv.c("glass", 6))
    cv.set_px(16, 11, cv.c("blue", 4))  # plume
    # Cuirass & pauldrons
    cv.fill_ellipse(11, 21, 2.5, 2.5, cv.c("steel", 5))
    cv.fill_ellipse(21, 21, 2.5, 2.5, cv.c("steel", 3))
    cv.box34(12, 20, 8, 3, 7, "steel", grain="metal")
    # Greaves
    cv.vline(14, 28, 38, cv.c("steel", 4))
    cv.vline(18, 28, 38, cv.c("steel", 3))
    # Heater shield with golden star & halberd shaft
    cv.fill_poly([(9, 23), (15, 23), (15, 30), (12, 34), (9, 30)], cv.c("blue", 3))
    cv.set_px(12, 27, cv.c("yellow", 5))
    cv.vline(22, 12, 39, cv.c("wood", 3))
    cv.fill_poly([(22, 10), (20, 14), (24, 14)], cv.c("steel", 6))
    return cv


def draw_12_infirmary_bed() -> Canvas:
    # 2x3 (32x48) crisp white iron-frame school hospital bed + privacy screen & green potion nightstand
    cv = Canvas(2, 3, RAMPS)
    cv.rect_shadow(2, 39, 27, 6)
    # Folding white-and-brass privacy screen behind top-left
    cv.box34(2, 4, 14, 2, 18, "wood", grain="wood")
    cv.fill_rect(4, 7, 4, 13, cv.c("cream", 5))
    cv.fill_rect(10, 7, 4, 13, cv.c("cream", 4))
    # Nightstand on top-right with glowing emerald Skele-Gro / healing vial
    cv.box34(22, 14, 8, 4, 9, "wood", grain="wood")
    cv.fill_rect(25, 10, 3, 5, cv.c("green", 4))
    cv.set_px(26, 9, cv.c("yellow", 5))
    # White wrought-iron headboard & footboard + crisp linen mattress
    cv.box34(4, 18, 17, 14, 8, "white", grain="stone", seed=13)
    # Pillow & emerald-trimmed blanket fold
    cv.fill_rect(6, 19, 13, 4, cv.c("white", 6))
    cv.hline(5, 19, 24, cv.c("teal", 4))
    cv.hline(5, 19, 25, cv.c("teal", 3))
    # Brass finials on 4 iron bedposts
    for px, py in ((4, 15), (20, 15), (4, 34), (20, 34)):
        cv.vline(px, py, py + 7, cv.c("steel", 2))
        cv.set_px(px, py - 1, cv.c("yellow", 5))
    return cv


def draw_13_quidditch_hoops() -> Canvas:
    # 3x4 (48x64) stone-and-turf base with 3 staggered tall golden goal hoops
    cv = Canvas(3, 4, RAMPS)
    cv.ground_shadow(24, 58, 18, 4.5)
    # Carved oval stone & turf base plinth
    cv.cylinder34(24, 52, 17, 4, 6, "stone", rim_ramp="lawn", seed=31)
    hoops = [(11, 18), (24, 8), (37, 15)]
    for hx, top_y in hoops:
        # Slender brass pole
        cv.vline(hx, top_y + 10, 53, cv.c("yellow", 1))
        cv.vline(hx + 1, top_y + 10, 53, cv.c("yellow", 4))
        # Vertical 3/4 golden ring hoop at top
        cv.stroke_ellipse(hx + 0.5, top_y + 5, 5.5, 6.5, cv.c("yellow", 0))
        cv.stroke_ellipse(hx + 0.5, top_y + 5, 4.5, 5.5, cv.c("yellow", 4))
        cv.stroke_ellipse(hx + 0.2, top_y + 4.8, 3.8, 4.8, cv.c("yellow", 5))
    return cv


def draw_14_courtyard_sundial() -> Canvas:
    # 3x3 (48x48) stepped cloister monument with rune rim & bronze winged griffin gnomon
    cv = Canvas(3, 3, RAMPS)
    cv.ground_shadow(24, 41, 19, 5)
    cv.cylinder34(24, 34, 18, 6, 6, "stone", seed=21)
    cv.cylinder34(24, 24, 12, 5, 10, "stone", rim_ramp="cream", seed=22)
    # Brass rune ring on dial face
    cv.stroke_ellipse(24, 24, 10, 4, cv.c("yellow", 3))
    for ang_i in range(8):
        ang = ang_i * math.pi / 4
        cv.set_px(int(round(24 + 8 * math.cos(ang))), int(round(24 + 3 * math.sin(ang))), cv.c("glass", 5))
    # Winged bronze griffin statue gnomon in center
    cv.box34(21, 15, 6, 3, 9, "cha", grain="metal")
    cv.fill_poly([(21, 16), (13, 8), (19, 19)], cv.c("yellow", 3))  # left wing
    cv.fill_poly([(27, 16), (35, 8), (29, 19)], cv.c("yellow", 4))  # right wing
    cv.fill_ellipse(24, 12, 2.5, 2.5, cv.c("yellow", 5))
    return cv


def draw_15_greenhouse_dome() -> Canvas:
    # 3x3 (48x48) wrought-iron & cyan glass cloche dome housing luminous flora
    cv = Canvas(3, 3, RAMPS)
    cv.ground_shadow(24, 41, 19, 5)
    # Octagonal stone planter base
    cv.cylinder34(24, 31, 18, 6, 9, "stone", liquid_ramp="soil", seed=61)
    # Glass dome interior glow + exotic glowing plants inside
    cv.fill_ellipse(24, 23, 15, 13, cv.c("glass", 3))
    cv.fill_ellipse(21, 19, 10, 9, cv.c("glass", 4))
    # Lush emerald tendrils & crimson magic blooms inside glass
    for lx, ly in ((18, 27), (24, 25), (30, 27), (22, 21), (27, 22)):
        cv.fill_ellipse(lx, ly, 3.5, 2.5, cv.c("foliage", 4))
    cv.fill_ellipse(24, 20, 2.5, 2.5, cv.c("red", 4))
    cv.set_px(24, 20, cv.c("yellow", 5))
    cv.fill_ellipse(19, 24, 2.0, 2.0, cv.c("teal", 5))
    # Wrought-iron dome ribs & specular glass highlight + brass finial
    cv.stroke_ellipse(24, 24, 15.5, 13.5, cv.c("kuro", 1))
    for rx in (-8, 0, 8):
        cv.line(24, 10, 24 + rx, 31, cv.c("kuro", 2), 1)
    cv.hline(9, 39, 23, cv.c("kuro", 2))
    cv.line(15, 16, 19, 13, cv.c("white", 6), 1)
    cv.fill_rect(23, 7, 3, 3, cv.c("yellow", 4))
    return cv


def draw_16_floating_lantern_arch() -> Canvas:
    # 3x3 (48x48) arch: gothic cloister stone archway with hovering golden lanterns
    cv = Canvas(3, 3, RAMPS)
    cv.ground_shadow(8, 43, 6, 3)
    cv.ground_shadow(40, 43, 6, 3)
    # Left & right stone piers (leaving center x=14..33 walkable!)
    cv.box34(4, 12, 9, 4, 28, "stone", grain="stone", seed=3)
    cv.box34(35, 12, 9, 4, 28, "stone", grain="stone", seed=4)
    # Pointed gothic arch span across top
    cv.fill_poly([(24, 2), (4, 14), (13, 16), (24, 8), (35, 16), (44, 14)], cv.c("stone", 4))
    cv.line(24, 2, 4, 14, cv.c("stone", 0))
    cv.line(24, 2, 44, 14, cv.c("stone", 0))
    cv.line(13, 16, 24, 8, cv.c("stone", 1))
    cv.line(35, 16, 24, 8, cv.c("stone", 1))
    # Trailing ivy clusters on piers
    for ix, iy in ((6, 18), (8, 23), (38, 17), (40, 22)):
        cv.fill_ellipse(ix, iy, 2.5, 2.0, cv.c("foliage", 3))
        cv.set_px(ix - 1, iy - 1, cv.c("foliage", 5))
    # Two magically floating warm amber lanterns in mid-air!
    for lx, ly in ((16, 18), (32, 16)):
        cv.hline(lx - 1, lx + 2, ly - 2, cv.c("yellow", 3))
        cv.fill_rect(lx - 1, ly - 1, 4, 4, cv.c("orange", 4))
        cv.fill_rect(lx, ly, 2, 2, cv.c("yellow", 5))
        cv.hline(lx - 1, lx + 2, ly + 3, cv.c("darkwood", 1))
    return cv


def draw_17_owl_mail_pillar() -> Canvas:
    # 1x3 (16x48) crimson-and-brass octagonal magic postbox pillar topped with golden owl
    cv = Canvas(1, 3, RAMPS)
    cv.ground_shadow(8, 44, 6, 3)
    cv.box34(3, 39, 10, 2, 6, "stone", grain="stone")
    cv.cylinder34(8, 18, 5, 2, 21, "red", rim_ramp="yellow", seed=17)
    # Brass mail slot & wax seal relief
    cv.fill_rect(5, 23, 6, 3, cv.c("yellow", 4))
    cv.hline(6, 10, 24, cv.c("darkwood", 0))
    cv.fill_ellipse(8, 31, 2.5, 2.5, cv.c("yellow", 4))
    # Perched sculpted golden owl on top cap
    cv.fill_ellipse(8, 12, 3.5, 5.0, cv.c("yellow", 4))
    cv.fill_ellipse(8, 8, 3.0, 2.8, cv.c("yellow", 5))
    cv.set_px(6, 6, cv.c("yellow", 4))  # ear tufts
    cv.set_px(10, 6, cv.c("yellow", 4))
    cv.set_px(7, 8, cv.c("orange", 4))
    cv.set_px(9, 8, cv.c("orange", 4))
    return cv


def draw_18_beast_feeding_pen() -> Canvas:
    # 3x2 (48x32) stone-and-rail paddock corner with meat/berry trough & silver beast feathers
    cv = Canvas(3, 2, RAMPS)
    cv.rect_shadow(3, 24, 41, 6)
    # Rustic split-rail fence posts along back
    for px in (5, 22, 40):
        cv.box34(px, 6, 4, 2, 16, "wood", grain="wood")
    cv.hline(5, 43, 10, cv.c("cedar", 4))
    cv.hline(5, 43, 11, cv.c("wood", 2))
    cv.hline(5, 43, 16, cv.c("cedar", 3))
    # Golden straw bedding mound on left
    cv.fill_ellipse(13, 23, 8, 4, cv.c("straw", 3))
    cv.fill_ellipse(12, 22, 6, 3, cv.c("straw", 4))
    # Stone & oak feeding trough on right filled with red berries/meat
    cv.box34(23, 17, 18, 4, 7, "stone", grain="stone")
    cv.fill_rect(25, 18, 14, 2, cv.c("red", 3))
    cv.set_px(28, 18, cv.c("red", 5))
    cv.set_px(34, 18, cv.c("orange", 4))
    # Shimmering silver-cyan hippogriff feathers on ground
    cv.line(9, 24, 14, 21, cv.c("coolwhite", 5), 1)
    cv.line(15, 26, 19, 23, cv.c("glass", 6), 1)
    return cv


def draw_19_broom_starting_rack() -> Canvas:
    # 3x2 (48x32) lawn broom practice rack + open leather Quidditch ball trunk
    cv = Canvas(3, 2, RAMPS)
    cv.rect_shadow(3, 24, 41, 6)
    # Low timber A-frame rack on left (x=4..27) with 4 resting brooms
    cv.box34(4, 14, 23, 3, 11, "wood", grain="wood")
    for bx in (8, 13, 18, 23):
        cv.line(bx, 6, bx, 25, cv.c("darkwood", 2), 2)
        cv.vline(bx, 6, 18, cv.c("cedar", 4))
        cv.fill_poly([(bx, 18), (bx - 2, 25), (bx + 2, 25)], cv.c("straw", 3))
        cv.hline(bx - 1, bx + 1, 19, cv.c("yellow", 4))
    # Strapped leather Quidditch ball crate on right (x=29..44)
    cv.box34(29, 15, 15, 5, 9, "cha", grain="wood")
    cv.fill_rect(31, 16, 11, 3, cv.c("darkwood", 1))
    # Scarlet Quaffle, two dark iron Bludgers & tiny winged Golden Snitch!
    cv.fill_ellipse(36, 17, 2.2, 1.8, cv.c("red", 4))
    cv.fill_ellipse(32, 17, 1.5, 1.3, cv.c("steel", 2))
    cv.fill_ellipse(40, 17, 1.5, 1.3, cv.c("steel", 2))
    cv.set_px(36, 13, cv.c("yellow", 5))
    cv.hline(34, 38, 12, cv.c("white", 6))
    return cv


def draw_20_rune_fountain() -> Canvas:
    # 3x3 (48x48) gothic stone courtyard fountain with spire pinnacle & starlit azure water
    cv = Canvas(3, 3, RAMPS)
    cv.ground_shadow(24, 42, 19, 5)
    cv.cylinder34(24, 31, 18, 6, 9, "stone", liquid_ramp="blue", seed=91)
    # Shimmering starlit ripples in basin
    for sx, sy in ((14, 31), (19, 33), (30, 32), (34, 30)):
        cv.hline(sx, sx + 2, sy, cv.c("glass", 6))
    # Tiered upper gothic basin + spire pinnacle
    cv.cylinder34(24, 19, 9, 3, 11, "stone", liquid_ramp="glass", seed=92)
    cv.fill_poly([(24, 4), (19, 19), (29, 19)], cv.c("stone", 4))
    cv.line(24, 4, 19, 19, cv.c("stone", 0))
    cv.line(24, 4, 29, 19, cv.c("stone", 0))
    cv.vline(24, 5, 18, cv.c("stone", 5))
    cv.set_px(24, 3, cv.c("yellow", 5))
    # Cascading water arcs from upper bowl into lower basin
    for wx in (17, 21, 27, 31):
        cv.vline(wx, 21, 30, cv.c("glass", 5))
        cv.set_px(wx, 30, cv.c("white", 6))
    return cv


SPECS = [
    # 12 Indoor
    ("wz-ogv2-astronomy-brass-telescope", "indoor", "천문학 탑 회전식 대형 황동 망원경", "적도의 기어 삼각대 위 푸른 대물렌즈가 빛나는 황동 굴절망원경", 2, 3, 1, 32, "floor", "tall_furniture", "wz-class", "교실·도서관", ["read"], ["마법학교", "천문학탑", "망원경", "교실"], draw_01_astronomy_telescope),
    ("wz-ogv2-divination-crystal-tea-table", "indoor", "점술 교실 수정구와 찻잎 벨벳 원탁", "성운이 감도는 예언 수정구와 백자 찻잔이 놓인 술 장식 원탁", 2, 2, 1, 16, "floor", "low_furniture", "wz-class", "교실·도서관", ["sit", "read"], ["마법학교", "점술교실", "수정구", "원탁"], draw_02_divination_table),
    ("wz-ogv2-broomstick-display-rack", "indoor", "금장 비행 빗자루와 손질도구 진열대", "세 자루 경주용 마법 빗자루와 손질 왁스함이 놓인 참나무 거치대", 3, 2, 1, 16, "wall", "tall_furniture", "wz-shop", "마법상점", ["search"], ["마법학교", "빗자루점", "비행빗자루", "상점"], draw_03_broomstick_rack),
    ("wz-ogv2-talking-portrait-gallery-wall", "indoor", "금박 액자 움직이는 마법사 초상화군", "대마법사·마녀·기사가 그려진 금장 조각 액자 삼연 벽걸이", 3, 2, 0, 32, "hang", "wall_mounted", "wz-hall", "대연회장·기숙사", ["read"], ["마법학교", "기숙사", "초상화", "벽걸이"], draw_04_portrait_gallery),
    ("wz-ogv2-transfiguration-cage-desk", "indoor", "은빛 새장과 변신술 깃털 실습 책상", "파랑새가 든 황동 새장과 은잔·깃털·마법지팡이가 놓인 실습대", 3, 2, 1, 16, "floor", "low_furniture", "wz-class", "교실·도서관", ["sit"], ["마법학교", "변신술교실", "실습책상", "새장"], draw_05_transfiguration_desk),
    ("wz-ogv2-wizard-chess-marble-table", "indoor", "살아 움직이는 석조 기물 마법 체스탁", "흑백 대리석 격자판 위 조각 기사·왕 기물이 대치하는 체스 탁자", 2, 2, 1, 16, "floor", "low_furniture", "wz-hall", "대연회장·기숙사", ["sit"], ["마법학교", "기숙사휴게실", "마법체스", "탁자"], draw_06_wizard_chess_table),
    ("wz-ogv2-monster-book-iron-lectern", "indoor", "가죽벨트 묶인 이빨 괴물 마도서 단상", "네 눈과 송곳니가 달린 털가죽 괴물 책을 벨트로 묶어 둔 독서대", 1, 2, 1, 16, "floor", "tall_furniture", "wz-class", "교실·도서관", ["read"], ["마법학교", "마도서", "독서대", "도서관"], draw_07_monster_book_lectern),
    ("wz-ogv2-house-banner-trio-tapestry", "indoor", "사대 기숙사 문장 금수놓이 태피스트리", "적·녹·청·황 네 기숙사 상징 문장이 수놓인 비단 수직 배너군", 3, 2, 0, 32, "hang", "wall_mounted", "wz-hall", "대연회장·기숙사", [], ["마법학교", "대연회장", "기숙사배너", "태피스트리"], draw_08_house_banners),
    ("wz-ogv2-magic-sweets-jar-counter", "indoor", "개구리 초콜릿과 색색 젤리 과자점 매대", "유리 사탕 단지와 오각 초콜릿 상자·저울이 늘어선 과자 상점 매대", 3, 2, 1, 16, "floor", "low_furniture", "wz-shop", "마법상점", ["search"], ["마법학교", "마법과자점", "상점매대", "캔디"], draw_09_magic_sweets_counter),
    ("wz-ogv2-self-writing-quill-desk", "indoor", "공작 깃펜과 마법 잉크 교수 집무책상", "황동 잉크병 위 청록 공작 깃펜이 스스로 필기하는 교수 책상", 2, 2, 1, 16, "floor", "low_furniture", "wz-class", "교실·도서관", ["read"], ["마법학교", "교수실", "집무책상", "깃펜"], draw_10_self_writing_quill_desk),
    ("wz-ogv2-enchanted-armor-shield-niche", "indoor", "푸른 마력 깃든 은빛 기사갑주 벽감", "첨두 석조 벽감 안 투구 틈이 푸르게 빛나는 마법 판금갑옷", 2, 3, 1, 32, "wall", "tall_furniture", "wz-hall", "대연회장·기숙사", ["search"], ["마법학교", "복도", "마법갑옷", "벽감"], draw_11_enchanted_armor_niche),
    ("wz-ogv2-infirmary-curtain-recovery-bed", "indoor", "흰 병풍과 회복비약 마법병동 침대", "접이식 가리개 병풍과 초록 뼈회복 물약 협탁이 놓인 병동 침대", 2, 3, 2, 16, "floor", "tall_furniture", "wz-hall", "대연회장·기숙사", ["sleep"], ["마법학교", "병동", "보건실", "침대"], draw_12_infirmary_bed),
]

OUTDOOR_SPECS = [
    # 8 Outdoor
    ("wz-ogv2-quidditch-golden-hoop-trio", "마법 경기장 높낮이 황금 득점링 삼주", "석조 잔디 기단 위 높이가 다른 세 황금 고리 골대가 솟은 경기장 기둥", 3, 4, 1, "prop", "structure", ["마법학교", "경기장", "득점링", "골대"], draw_13_quidditch_hoops),
    ("wz-ogv2-courtyard-griffin-sundial", "안뜰 날개 그리핀 조각 룬 석조 해시계", "룬 문자가 새겨진 원형 석단 위 청동 날개 그리핀이 선 안뜰 해시계", 3, 3, 2, "prop", "structure", ["마법학교", "성채중정", "해시계", "그리핀"], draw_14_courtyard_sundial),
    ("wz-ogv2-greenhouse-glass-planter-dome", "주철 유리돔 발광 마법식물 야외온실함", "팔각 돌화분 위 주철 유리 돔 안에 희귀 발광 식물이 자라는 온실함", 3, 3, 2, "prop", "structure", ["마법학교", "약초학온실", "유리돔", "마법식물"], draw_15_greenhouse_dome),
    ("wz-ogv2-floating-lantern-stone-arch", "공중 부유 등불 마법학교 회랑 아치문", "담쟁이 낀 첨두 석조 아치 양옆에 호박빛 등불이 떠 있는 회랑문", 3, 3, 1, "arch", "structure", ["마법학교", "회랑아치", "부유등불", "성채"], draw_16_floating_lantern_arch),
    ("wz-ogv2-owl-mail-drop-pillar", "황금 부엉이 조각 마법 우편 투입기둥", "꼭대기에 황금 부엉이가 앉은 붉은 팔각 마법 우편함 기둥", 1, 3, 1, "prop", "tall_furniture", ["마법학교", "부엉이우편", "우체통", "상점가"], draw_17_owl_mail_pillar),
    ("wz-ogv2-magical-beast-feeding-pen", "은빛 깃털과 먹이구유 신비동물 사육칸", "통나무 울타리와 짚단·열매 구유·은빛 깃털이 놓인 사육장 모퉁이", 3, 2, 1, "prop", "low_furniture", ["마법학교", "신비동물", "사육장", "숲가장자리"], draw_18_beast_feeding_pen),
    ("wz-ogv2-broom-flight-starting-rack", "비행 수업 빗자루 거치대와 공 보관상자", "훈련용 빗자루 네 자루와 날개 달린 황금 공 상자가 놓인 출발대", 3, 2, 1, "prop", "low_furniture", ["마법학교", "비행수업", "경기장", "빗자루"], draw_19_broom_starting_rack),
    ("wz-ogv2-ancient-rune-fountain-basin", "별물결 흐르는 마법학교 회랑 분수대", "첨탑 중앙 기둥에서 푸른 별빛 물줄기가 쏟아지는 회랑 석조 분수", 3, 3, 2, "prop", "structure", ["마법학교", "성채중정", "회랑분수", "분수대"], draw_20_rune_fountain),
]


def main() -> None:
    meta_items: list[dict] = []
    for pid, scope, ko, desc, w, th, h_foot, up, kind, gk, cat, cat_ko, use, tags, fn in SPECS:
        cv = fn()
        rep = save_and_verify(cv, PIECES_DIR, pid, ALLOWED, min_colors=8)
        print(f"[W11 INDOOR OK] {pid:38s} {rep['width']}x{rep['height']} colors={rep['colors']} sha={rep['sha']}")
        meta_items.append({
            "id": pid,
            "scope": scope,
            "name": ko,
            "desc": desc,
            "w": w,
            "total_h": th,
            "h": h_foot,
            "up": up,
            "kind": kind,
            "gate_kind": gk,
            "category": cat,
            "category_ko": cat_ko,
            "use": use,
            "tags": tags,
        })

    for pid, ko, desc, w, h, foot_h, mode, gk, tags, fn in OUTDOOR_SPECS:
        cv = fn()
        rep = save_and_verify(cv, PIECES_DIR, pid, ALLOWED, min_colors=8)
        print(f"[W11 OUTDOOR OK] {pid:37s} {rep['width']}x{rep['height']} colors={rep['colors']} sha={rep['sha']}")
        meta_items.append({
            "id": pid,
            "scope": "outdoor",
            "name": ko,
            "desc": desc,
            "w": w,
            "h": h,
            "foot_h": foot_h,
            "mode": mode,
            "gate_kind": gk,
            "tags": tags,
        })

    validate_worker_meta(meta_items, 20, "wizarding_world")
    META_PATH.parent.mkdir(parents=True, exist_ok=True)
    META_PATH.write_text(json.dumps({"items": meta_items}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {len(meta_items)} verified items -> {META_PATH}")


if __name__ == "__main__":
    main()
