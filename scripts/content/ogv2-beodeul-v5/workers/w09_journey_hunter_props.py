#!/usr/bin/env python3
"""Worker W09 — Journey, elven_journey Dungeon & monster_hunter Trophy Props (`beodeul-ogv2-v5` Pack M-B).

Sprites produced (100% locked to `fable-city.json`, `pv=0, av=0, #000000=0px`):
1. `bd-v5-dungeon-treasure-vault` (`3x2` = `48x32`px, `12`f) — Royal Dungeon Treasure Dais, Ornate Gold & Ivory Chest, Grimoires & Goblets
2. `bd-v5-mage-bookshelf-ruin`    (`3x2` = `48x32`px, `8`f)  — Ruined Arcane Stone & Oak 3-Bay Bookcase + Levitating Golden Spell-Scroll
3. `bd-v5-travel-horse-tether`    (`2x2` = `32x32`px, `8`f)  — Tethered Chestnut Travel Horse (steed) + Hitching Post & Water Trough
4. `bd-v5-woodchop-stack-axe`     (`2x2` = `32x32`px, `1`f)  — Roofed Split-Cedar Cordwood Stack & Oak Stump with Embedded Steel Axe
5. `bd-v5-griffin-trophy-cart`    (`3x2` = `48x32`px, `8`f)  — Monster-Slayer's Chained Royal Griffin Head & Wing Handcart + Swaying Lantern
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

WORKERS_DIR = Path(__file__).resolve().parent
if str(WORKERS_DIR) not in sys.path:
    sys.path.insert(0, str(WORKERS_DIR))

from ogv2_craft_v5 import (  # noqa: E402
    Canvas,
    draw_ground_shadow,
    draw_sparkle,
    fill_ashlar,
    fill_stone_top,
    fill_wood_planks,
    hash2d,
    rc,
    save_png_kit,
    scatter_moss,
)


# ==============================================================================
# 1. bd-v5-dungeon-treasure-vault (3x2 = 48x32px, 12 frames)
# ==============================================================================


def build_dungeon_treasure_vault() -> list[Canvas]:
    """elven_journey Labyrinth Boss-Room Royal Treasure Dais (`48x32`px, `12` frames).

    Stepped coursed stone dais (`x=2..45, y=14..29`) draped with a crimson-and-gold
    velvet runner carpet, centered by a genuine ornate gold-and-ivory treasure chest
    (ruby lockplate, chased gold ribs, ivory panels — distinct from wooden Mimics!),
    flanked by a 3-arm golden candelabrum, stacked ancient grimoires, and jeweled
    golden goblets sparkling across 12 frames.
    """
    w, h, n_frames = 48, 32, 12
    base = Canvas(w, h)

    # Grounded 2-step contact shadow beneath the broad stepped stone dais
    draw_ground_shadow(base, 24.0, 28.6, 22.8, 2.8)
    base.hline(4, 44, 29, rc("ink", 0))
    base.hline(6, 42, 30, rc("pavement", 0))

    # --- Lower Stone Plinth Tier (x=2..45, y=19..28) ---
    fill_stone_top(base, 2, 19, 45, 22, ramp="stone", base=5, slab_w=7, slab_h=3, seed=11)
    fill_ashlar(base, 2, 23, 45, 28, ramp="stone", base=3, course_h=3, block_w=7, seed=19, contour=True)
    base.hline(3, 44, 22, rc("stone", 6))
    base.hline(3, 44, 23, rc("stone", 4))
    # Corner stone pilaster quoins on lower tier
    for qx0, qx1, shade in ((2, 5, 4), (42, 45, 2)):
        base.rect(qx0, 20, qx1, 28, rc("stone", shade))
        base.frame(qx0, 20, qx1, 28, rc("stone", 0))
        base.hline(qx0 + 1, qx1 - 1, 20, rc("stone", min(6, shade + 2)))
        base.hline(qx0 + 1, qx1 - 1, 24, rc("stone", max(1, shade - 1)))

    # --- Upper Central Dais Tier (x=6..41, y=14..21) ---
    fill_stone_top(base, 6, 14, 41, 18, ramp="stone", base=5, slab_w=6, slab_h=3, seed=31)
    fill_ashlar(base, 6, 19, 41, 21, ramp="stone", base=3, course_h=3, block_w=6, seed=37, contour=True)
    base.hline(7, 40, 14, rc("stone", 6))
    base.hline(7, 40, 18, rc("stone", 6))
    scatter_moss(base, 3, 25, 14, 28, density=7, seed=41)
    scatter_moss(base, 34, 25, 44, 28, density=7, seed=47)

    # --- Crimson-and-Gold Royal Runner Carpet (x=17..30, y=14..29) ---
    for y in range(14, 30):
        is_riser = y in (19, 20, 21) or y >= 23
        for x in range(17, 31):
            if x in (17, 30):
                c = rc("maple", 0 if is_riser else 1)
            elif x in (18, 29):
                c = rc("yellow", 3 if is_riser else 4)
            else:
                pat = ((x - 24) + (y - 14)) % 4 == 0 and ((x - 24) - (y - 14)) % 4 == 0
                if is_riser:
                    idx = 2 if pat else 1
                    if y in (19, 23):
                        idx = 1
                    c = rc("red", idx)
                else:
                    idx = 4 if (pat or y in (18, 22)) else 3
                    c = rc("red", idx)
            base.px(x, y, c)
    # Brass carpet stair rod in step crease + golden fringe tassels along bottom hem
    base.hline(17, 30, 21, rc("yellow", 2))
    base.px(17, 21, rc("yellow", 4))
    base.px(30, 21, rc("yellow", 3))
    for x in range(18, 30):
        base.px(x, 29, rc("yellow", 4 if x % 2 == 0 else 2))

    # --- Scattered Gold Coins & Faceted Gems on Dais ---
    coin_spots = [
        (13, 18, 5), (14, 18, 4), (15, 19, 5), (14, 22, 4), (15, 22, 5),
        (32, 18, 5), (33, 18, 4), (34, 19, 3), (32, 22, 5), (33, 22, 4),
        (19, 22, 5), (28, 22, 4),
    ]
    for cx, cy, cidx in coin_spots:
        base.px(cx, cy, rc("yellow", cidx))
        base.px_if_empty(cx, cy + 1, rc("yellow", 1))
    base.px(16, 22, rc("teal", 4))
    base.px(31, 22, rc("blue", 4))
    base.px(35, 18, rc("green", 4))

    # --- Left Flank: Stacked Ancient Grimoires (x=8..15, y=11..18) ---
    # Bottom emerald tome (x=8..15, y=16..18)
    base.rect(8, 16, 15, 18, rc("green", 2))
    base.hline(8, 14, 16, rc("green", 4))
    base.frame(8, 16, 15, 18, rc("green", 0))
    base.hline(9, 14, 17, rc("cream", 5))
    base.px(11, 17, rc("yellow", 4))

    # Middle sapphire tome (x=9..15, y=14..15)
    base.rect(9, 14, 15, 15, rc("blue", 3))
    base.hline(9, 14, 14, rc("blue", 5))
    base.hline(10, 14, 15, rc("cream", 5))
    base.px(9, 14, rc("blue", 1))
    base.px(9, 15, rc("blue", 0))
    base.px(15, 14, rc("blue", 1))
    base.px(12, 15, rc("yellow", 4))

    # Top elven_journey crimson-and-gold grimoire (x=9..14, y=11..13)
    base.rect(9, 11, 14, 13, rc("red", 3))
    base.hline(10, 13, 11, rc("red", 4))
    base.px(9, 11, rc("maple", 0))
    base.px(9, 12, rc("maple", 1))
    base.px(9, 13, rc("maple", 0))
    base.px(14, 11, rc("maple", 1))
    base.px(14, 12, rc("maple", 0))
    base.hline(10, 13, 13, rc("cream", 5))
    base.px(11, 11, rc("yellow", 5))
    base.px(12, 12, rc("yellow", 4))
    base.px(14, 13, rc("yellow", 3))

    # --- Far-Left Flank: Ornate 3-Arm Golden Candelabrum (x=3..9, y=6..18) ---
    base.hline(4, 8, 18, rc("yellow", 1))
    base.hline(5, 7, 17, rc("yellow", 4))
    base.px(6, 17, rc("yellow", 5))
    for sy in range(10, 17):
        base.px(6, sy, rc("yellow", 4 if sy % 2 == 0 else 3))
    # Graceful U-curved golden arms spanning x=3..9 at y=10..12
    base.hline(4, 8, 12, rc("yellow", 3))
    base.px(6, 12, rc("yellow", 5))
    base.px(3, 11, rc("yellow", 4))
    base.px(4, 11, rc("yellow", 3))
    base.px(8, 11, rc("yellow", 2))
    base.px(9, 11, rc("yellow", 3))
    # Golden wax drip pans & ivory candles at x=3, x=6, x=9
    for cx, top_y in ((3, 8), (6, 7), (9, 8)):
        base.px(cx, top_y + 2, rc("yellow", 4))
        base.px(cx, top_y + 1, rc("cream", 5))
        base.px(cx, top_y, rc("cream", 6))

    # --- Centerpiece: Genuine Ornate Gold-and-Ivory Royal Treasure Chest (x=16..31, y=7..18) ---
    # Classic 3/4 chest proportions (`16w x 11h`) with unmistakable vaulted top lid + recessed lid seam!
    base.hline(16, 31, 18, rc("maple", 0))
    for fx in (16, 17, 30, 31):
        base.px(fx, 18, rc("yellow", 4 if fx == 16 else (3 if fx < 24 else 2)))

    # Lower chest box body (x=16..31, y=13..17)
    base.rect(16, 13, 31, 17, rc("cream", 4))
    base.rect(25, 13, 30, 16, rc("cream", 3))
    base.rect(18, 14, 21, 15, rc("cream", 5))
    base.frame(16, 13, 31, 17, rc("yellow", 0))
    base.vline(17, 13, 17, rc("yellow", 4))
    base.vline(30, 13, 17, rc("yellow", 2))
    base.hline(17, 30, 17, rc("yellow", 2))
    # Vertical chased gold ribs on lower body
    base.vline(21, 13, 17, rc("yellow", 4))
    base.vline(26, 13, 17, rc("yellow", 3))
    base.px(19, 15, rc("yellow", 3))
    base.px(28, 15, rc("yellow", 2))

    # Crisp 3/4 Chest Opening Seam at y=12 (dark gold shadow crease under overhanging lid lip!)
    base.hline(16, 31, 12, rc("yellow", 0))
    base.hline(17, 30, 12, rc("cha", 1))

    # Domed 3/4 Ornate Gold & Ivory Lid (x=16..31, y=7..11)
    base.hline(18, 29, 7, rc("yellow", 1))
    base.hline(17, 30, 8, rc("cream", 6))    # bright sunlit top ivory vault
    base.rect(16, 9, 31, 11, rc("cream", 5))
    base.rect(25, 9, 30, 10, rc("cream", 4))
    base.vline(16, 8, 11, rc("yellow", 0))
    base.vline(31, 8, 11, rc("yellow", 0))
    base.px(17, 7, rc("yellow", 0))
    base.px(30, 7, rc("yellow", 0))
    # Chased solid-gold straps arching over the vaulted lid
    for sx, s_hi, s_mid in ((17, 5, 4), (21, 5, 4), (26, 4, 3), (30, 3, 2)):
        for sy in range(8, 12):
            base.px(sx, sy, rc("yellow", s_hi if sy <= 9 else s_mid))
    base.hline(21, 26, 7, rc("yellow", 4))
    base.hline(22, 25, 7, rc("yellow", 5))
    # Overhanging golden lid brow rim at y=11
    base.hline(17, 30, 11, rc("yellow", 4))
    base.hline(18, 25, 11, rc("yellow", 5))
    # Faceted sapphire & emerald cabochons set into the lid brow
    base.px(19, 9, rc("blue", 4))
    base.px(28, 9, rc("teal", 4))

    # Ornate Royal Ruby Lockplate straddling the lid seam (x=22..25, y=11..15)
    base.rect(22, 11, 25, 15, rc("yellow", 4))
    base.px(22, 11, rc("yellow", 5))
    base.px(25, 15, rc("yellow", 1))
    base.px(23, 12, rc("pink", 5))
    base.px(24, 12, rc("red", 4))
    base.px(23, 13, rc("red", 3))
    base.px(24, 13, rc("maple", 2))
    base.hline(23, 24, 14, rc("yellow", 2))

    # --- Right Flank: Jeweled Royal Chalice, Silver Goblet & Relic Scroll (x=33..43, y=10..18) ---
    base.hline(34, 36, 18, rc("yellow", 1))
    base.px(35, 17, rc("yellow", 4))
    base.px(35, 16, rc("yellow", 3))
    base.px(35, 15, rc("yellow", 5))
    base.rect(33, 11, 37, 14, rc("yellow", 3))
    base.vline(34, 11, 14, rc("yellow", 5))
    base.vline(33, 11, 13, rc("yellow", 1))
    base.vline(37, 11, 13, rc("yellow", 0))
    base.px(34, 14, rc("yellow", 2))
    base.px(36, 14, rc("yellow", 1))
    base.hline(34, 36, 10, rc("yellow", 5))
    base.hline(34, 36, 11, rc("cha", 0))
    base.px(33, 10, rc("yellow", 3))
    base.px(37, 10, rc("yellow", 2))
    base.px(35, 12, rc("red", 4))
    base.px(36, 13, rc("teal", 4))

    # Smaller silver-gilt goblet & sealed royal scroll
    base.hline(38, 40, 18, rc("steel", 2))
    base.px(39, 17, rc("coolwhite", 4))
    base.rect(38, 14, 40, 16, rc("coolwhite", 4))
    base.px(38, 14, rc("coolwhite", 5))
    base.px(39, 14, rc("steel", 1))
    base.px(40, 15, rc("coolwhite", 2))
    base.px(39, 15, rc("yellow", 4))

    for i in range(4):
        base.px(41 + (i // 2), 14 + i, rc("cream", 5 if i < 2 else 4))
        base.px(42 + (i // 2), 14 + i, rc("cream", 3))
    base.px(41, 14, rc("cha", 1))
    base.px(42, 16, rc("red", 3))

    # --- 12-Frame Royal Shimmer & Candlelight Animation ---
    glint_anchors = [
        (22, 8, rc("white", 6), rc("yellow", 5)),   # 0: Left gold chest vault
        (35, 10, rc("white", 6), rc("yellow", 4)),  # 1: Golden chalice rim
        (23, 12, rc("white", 6), rc("pink", 4)),    # 2: Ruby lockplate heart
        (11, 11, rc("white", 6), rc("yellow", 4)),  # 3: elven_journey crimson grimoire sigil
        (28, 9, rc("white", 6), rc("teal", 5)),     # 4: Chest emerald-teal cabochon
        (15, 19, rc("white", 6), rc("yellow", 4)),  # 5: Spilled gold coin hoard
    ]

    frames: list[Canvas] = []
    for f in range(n_frames):
        cv = base.clone()
        phase = 2.0 * math.pi * (f / n_frames)

        # 1) Three candelabrum candle flames gently swaying & breathing
        candle_tips = ((3, 7, 0.0), (6, 6, 1.8), (9, 7, 3.6))
        for cx, cy, c_off in candle_tips:
            sway = int(round(math.sin(phase + c_off) * 0.6))
            tall = 1 if math.cos(phase + c_off * 1.3) > 0.25 else 0
            cv.px(cx, cy, rc("yellow", 5))
            cv.px(cx + sway, cy - 1, rc("orange", 4 if tall == 0 else 5))
            if tall:
                cv.px(cx + sway, cy - 2, rc("red", 3))
            cv.px(cx, cy + 1, rc("yellow", 5 if (f + int(c_off)) % 3 == 0 else 4))

        # 2) Traveling specular sheen along the chest's gold vault brow (x=18..29, y=8)
        sheen_x = 18 + ((f * 2) % 12)
        if 18 <= sheen_x <= 29:
            cv.px(sheen_x, 8, rc("white", 6))
            if sheen_x + 1 <= 29:
                cv.px(sheen_x + 1, 8, rc("yellow", 5))

        # 3) Pulsing ruby lockplate inner glow
        ruby_pulse = f % 6
        if ruby_pulse in (1, 2, 3):
            cv.px(23, 12, rc("white", 6) if ruby_pulse == 2 else rc("pink", 5))
            cv.px(24, 12, rc("red", 5))

        # 4) Staggered star sparkles across chest, chalice, grimoire & gems
        for idx, (gx, gy, c_core, c_arm) in enumerate(glint_anchors):
            local = (f - idx * 2) % n_frames
            if local == 0:
                draw_sparkle(cv, gx, gy, 2, core=c_core, arm=c_arm)
            elif local in (1, 11):
                draw_sparkle(cv, gx, gy, 1, core=c_arm, arm=c_arm)

        frames.append(cv)

    return frames


# ==============================================================================
# 2. bd-v5-mage-bookshelf-ruin (3x2 = 48x32px, 8 frames)
# ==============================================================================


def build_mage_bookshelf_ruin() -> list[Canvas]:
    """Ruined Arcane Stone & Oak Library Bookcase (`48x32`px, `8` frames).

    Arched stone-and-darkwood 3-bay bookcase (`x=3..44, y=2..29`, fractured mossy
    right cornice + fallen stone rubble) packed with colorful leather-bound grimoires
    (`red`, `blue`, `green`, `yellow`, `cha` spines) and rolled parchment scrolls,
    while one unfolded glowing golden spell-scroll levitates & bobs gently in front
    of the center bay across 8 frames.
    """
    w, h, n_frames = 48, 32, 8
    base = Canvas(w, h)

    # Grounded shadow + fallen ruin rubble on right side
    draw_ground_shadow(base, 24.0, 28.4, 22.0, 2.5)
    base.hline(4, 44, 29, rc("ink", 0))

    # --- Main 3-Bay Bookcase Carcass (x=3..43, y=2..28) ---
    base.rect(5, 7, 41, 26, rc("darkwood", 0))
    base.rect(6, 8, 40, 25, rc("darkwood", 1))

    # 3/4 Top Horizontal Stone Cornice Slab (intact x=3..35, y=2..6; ruined right x=36..43, y=4..8)
    fill_stone_top(base, 3, 2, 35, 6, ramp="stone", base=5, slab_w=6, slab_h=3, seed=53)
    # Recessed stone coffer line on top slab for extra 3/4 architectural depth
    base.hline(5, 33, 4, rc("stone", 4))
    fill_stone_top(base, 35, 4, 40, 7, ramp="stone", base=4, slab_w=5, slab_h=3, seed=59)
    base.rect(40, 6, 43, 9, rc("stone", 3))
    base.px(35, 3, rc("stone", 2))
    base.px(36, 3, rc("stone", 4))
    base.px(40, 5, rc("stone", 4))
    base.px(43, 6, rc("stone", 0))
    # Sunlit front cornice molding lip (y=6) + recessed cornice overhang shadow (y=7)
    base.hline(4, 34, 6, rc("stone", 6))
    base.hline(4, 34, 7, rc("stone", 2))
    base.hline(3, 35, 2, rc("stone", 1))
    base.vline(3, 2, 7, rc("stone", 0))

    # Stone Base Plinth across bottom of bookcase (x=3..43, y=25..28)
    fill_ashlar(base, 3, 25, 43, 28, ramp="stone", base=3, course_h=3, block_w=7, seed=67, contour=True)
    base.hline(4, 42, 25, rc("stone", 5))

    # Four Structural Stone Pilasters dividing the 3 bays
    pilasters = ((4, 6, 7, 25, 4), (16, 17, 7, 25, 3), (30, 31, 7, 25, 3), (41, 43, 8, 25, 2))
    for px0, px1, py0, py1, p_base in pilasters:
        fill_ashlar(base, px0, py0, px1, py1, ramp="stone", base=p_base, course_h=4, block_w=4, seed=71 + px0, contour=False)
        base.vline(px0, py0, py1, rc("stone", 0 if px0 in (4, 41) else 1))
        if px1 > px0:
            base.vline(px1, py0, py1, rc("stone", 0 if px1 == 43 else 2))
        if px0 == 4:
            base.vline(5, py0 + 1, py1 - 1, rc("stone", 5))

    # Carved Darkwood Arches at top of each bay
    bay_spans = ((7, 15, 7), (18, 29, 7), (32, 40, 8))
    for bx0, bx1, by0 in bay_spans:
        base.hline(bx0, bx1, by0, rc("darkwood", 3))
        base.hline(bx0, bx1, by0 + 1, rc("darkwood", 2))
        base.px(bx0, by0 + 2, rc("darkwood", 3))
        base.px(bx0 + 1, by0 + 2, rc("darkwood", 2))
        base.px(bx0, by0 + 3, rc("darkwood", 2))
        base.px(bx1, by0 + 2, rc("darkwood", 2))
        base.px(bx1 - 1, by0 + 2, rc("darkwood", 1))
        base.px(bx1, by0 + 3, rc("darkwood", 1))
        kx = (bx0 + bx1) // 2
        base.vline(kx, by0 - 1, by0 + 1, rc("stone", 4))

    # Horizontal Oak Shelves across the 3 bays
    for bx0, bx1, _ in bay_spans:
        for sy in (14, 20):
            base.hline(bx0, bx1, sy, rc("cedar", 4))
            base.hline(bx0, bx1, sy + 1, rc("wood", 2))
        base.hline(bx0, bx1, 24, rc("wood", 3))

    def draw_book_row(x_start: int, x_end: int, shelf_y: int, specs: list[tuple[int, str, int, int]]) -> None:
        cx = x_start
        for bw, ramp_n, bh, band in specs:
            if cx + bw - 1 > x_end:
                break
            top_y = shelf_y - bh
            for bx in range(cx, cx + bw):
                shade = 4 if bx == cx else (3 if bx < cx + bw - 1 else 2)
                base.vline(bx, top_y, shelf_y - 1, rc(ramp_n, shade))
            base.hline(cx, cx + bw - 1, top_y, rc("cream", 4) if bw >= 2 else rc(ramp_n, 4))
            if bw >= 2:
                base.px(cx, top_y, rc(ramp_n, 4))
            if band == 1 and bh >= 4:
                base.hline(cx, cx + bw - 1, top_y + 2, rc("yellow", 4))
            elif band == 2 and bh >= 4:
                base.px(cx, shelf_y - 2, rc("yellow", 4))
            cx += bw

    # Bay 1 (Left, x=7..15): Dense Colorful Grimoire Rows
    draw_book_row(7, 15, 14, [(2, "red", 4, 1), (1, "yellow", 3, 0), (2, "blue", 4, 2), (2, "cha", 4, 1), (2, "green", 3, 0)])
    draw_book_row(7, 15, 20, [(2, "blue", 4, 1), (2, "red", 4, 2), (1, "cream", 3, 0), (2, "green", 4, 1), (2, "pink", 4, 2)])
    draw_book_row(7, 12, 24, [(2, "cha", 3, 1), (2, "yellow", 3, 0), (2, "navy", 3, 2)])
    base.px(13, 21, rc("red", 4))
    base.px(14, 22, rc("red", 3))
    base.px(14, 23, rc("red", 2))
    base.px(15, 23, rc("red", 1))

    # Bay 2 (Center, x=18..29): Curios, Arcane Phials & Master Grimoires
    base.px(19, 11, rc("cream", 4))
    base.rect(19, 12, 20, 13, rc("teal", 4))
    base.px(19, 12, rc("teal", 5))
    base.rect(22, 11, 24, 12, rc("cream", 5))
    base.px(22, 12, rc("ink", 0))
    base.px(24, 12, rc("ink", 0))
    base.hline(22, 23, 13, rc("cream", 3))
    draw_book_row(25, 29, 14, [(2, "red", 4, 1), (1, "yellow", 4, 0), (2, "blue", 3, 1)])

    draw_book_row(18, 21, 20, [(2, "green", 4, 1), (2, "cha", 4, 2)])
    draw_book_row(26, 29, 20, [(2, "navy", 4, 1), (2, "red", 4, 1)])

    base.hline(18, 22, 23, rc("cha", 3))
    base.hline(19, 22, 22, rc("cream", 4))
    base.hline(18, 21, 21, rc("red", 3))
    draw_book_row(23, 29, 24, [(2, "blue", 3, 1), (2, "yellow", 3, 2), (2, "green", 3, 0), (1, "cha", 3, 0)])

    # Bay 3 (Right, x=32..40): Rolled Parchment Scrolls & Weathered Ruin
    for sx, sy in ((33, 13), (35, 13), (37, 13), (34, 12), (36, 12)):
        base.px(sx, sy, rc("cream", 5))
        base.px(sx + 1, sy, rc("cha", 1))
        base.px(sx, sy - 1, rc("cream", 3))
    draw_book_row(32, 36, 20, [(2, "cha", 4, 1), (1, "red", 3, 0), (2, "teal", 4, 1)])
    for sx, sy in ((37, 19), (39, 19), (38, 18)):
        base.px(sx, sy, rc("cream", 5))
        base.px(sx + 1, sy, rc("red", 3) if sx == 38 else rc("cha", 1))
    draw_book_row(32, 37, 24, [(2, "navy", 3, 0), (2, "cha", 3, 1), (2, "green", 3, 0)])
    base.rect(38, 22, 40, 23, rc("stone", 3))
    base.px(38, 22, rc("stone", 5))

    # Creeping Ruin Moss, Hanging Ivy & Fallen Floor Tome/Rubble
    ivy_clusters = [
        (34, 3, 3), (35, 4, 4), (36, 5, 3), (37, 4, 5), (38, 5, 4), (39, 6, 3),
        (40, 7, 4), (41, 8, 3), (42, 9, 2), (39, 8, 2), (39, 9, 3), (39, 10, 2),
        (42, 10, 3), (42, 11, 2), (43, 12, 1),
        (5, 3, 3), (6, 3, 4), (5, 4, 2),
    ]
    for ix, iy, im in ivy_clusters:
        base.px(ix, iy, rc("foliage", im))
    scatter_moss(base, 31, 4, 43, 13, density=4, seed=83)
    scatter_moss(base, 4, 24, 14, 28, density=6, seed=89)

    base.rect(41, 26, 45, 28, rc("stone", 3))
    base.hline(41, 44, 26, rc("stone", 5))
    base.frame(41, 26, 45, 28, rc("stone", 0))
    base.px(42, 26, rc("moss", 3))
    base.rect(11, 27, 15, 28, rc("blue", 3))
    base.hline(12, 14, 27, rc("blue", 4))
    base.hline(12, 14, 28, rc("cream", 5))
    base.px(11, 28, rc("blue", 0))
    base.px(15, 28, rc("blue", 0))

    # --- 8-Frame Levitating Unfolded Golden Spell-Scroll Animation ---
    bob_offsets = [-1, -1, 0, 1, 1, 1, 0, -1]

    frames: list[Canvas] = []
    for f in range(n_frames):
        cv = base.clone()
        dy = bob_offsets[f]
        phase = 2.0 * math.pi * (f / n_frames)
        sy0 = 13 + dy

        # 1) 3D drop-shadow onto the bookcase behind & right of scroll
        for shy in range(sy0 + 1, sy0 + 9):
            for shx in range(21, 29):
                if 8 <= shy <= 24:
                    cv.px(shx, shy, rc("darkwood", 0))

        # 2) Soft golden magic aura tinting nearby shelf edge
        aura_idx = 5 if f in (1, 2, 5, 6) else 4
        cv.hline(20, 27, 20, rc("yellow", aura_idx - 1))

        # 3) Top wooden/gold scroll roller rod (`x=18..27, y=sy0`)
        cv.px(18, sy0, rc("yellow", 5))      # left gilded finial knob
        cv.px(19, sy0, rc("wood", 2))
        cv.hline(20, 26, sy0, rc("cream", 6))
        cv.px(27, sy0, rc("yellow", 4))      # right gilded finial knob
        cv.hline(20, 26, sy0 - 1, rc("yellow", 2))

        # 4) S-curved Unfolded Golden Parchment Body (`x=20..26, y=sy0+1 .. sy0+6`)
        for r_i in range(1, 7):
            py = sy0 + r_i
            x_shift = 1 if r_i in (4, 5) else 0
            lx = 20 + x_shift
            rx = 26 + x_shift
            cv.px(lx - 1, py, rc("yellow", 1))
            cv.px(rx + 1, py, rc("cha", 1))
            for px in range(lx, rx + 1):
                tone = 6 if (r_i <= 2 and px <= lx + 2) else (5 if r_i != 4 else 4)
                cv.px(px, py, rc("cream", tone))

            # Crisp readable glowing rune script & spell circle on the parchment
            if r_i == 2:
                cv.px(lx + 1, py, rc("orange", 3))
                cv.px(lx + 2, py, rc("yellow", 5 if f % 2 == 0 else 4))
                cv.px(lx + 4, py, rc("teal", 3))
                cv.px(lx + 5, py, rc("orange", 3))
            elif r_i == 3:
                cv.px(lx + 2, py, rc("teal", 4))
                cv.px(lx + 3, py, rc("white", 6) if f in (2, 6) else rc("yellow", 5))
                cv.px(lx + 4, py, rc("teal", 3))
            elif r_i == 5:
                cv.px(lx + 1, py, rc("orange", 3))
                cv.px(lx + 3, py, rc("yellow", 5 if f % 2 == 1 else 3))
                cv.px(lx + 4, py, rc("orange", 3))

        # 5) Bottom curled scroll roller + crimson wax seal tag (`x=19..28, y=sy0+7`)
        by = sy0 + 7
        cv.px(19, by, rc("yellow", 4))
        cv.hline(20, 27, by, rc("cream", 4))
        cv.hline(20, 27, by + 1, rc("yellow", 1))
        cv.px(28, by, rc("yellow", 3))
        cv.px(27, by, rc("cha", 1))
        cv.px(23, by + 1, rc("red", 3))      # hanging crimson seal ribbon

        # 6) Orbiting Arcane Golden Motes around the levitating scroll
        mote1_x = 18 + int(round(math.cos(phase) * 1.2))
        mote1_y = sy0 + 3 + int(round(math.sin(phase) * 2.2))
        mote2_x = 29 + int(round(math.cos(phase + math.pi) * 1.2))
        mote2_y = sy0 + 4 + int(round(math.sin(phase + math.pi) * 2.2))
        cv.px(mote1_x, mote1_y, rc("yellow", 5 if f % 2 == 0 else 4))
        cv.px(mote2_x, mote2_y, rc("teal", 5 if f % 2 == 1 else 4))
        if f in (2, 6):
            cv.px(18, sy0 - 1, rc("white", 6))

        frames.append(cv)

    return frames


# ==============================================================================
# 3. bd-v5-travel-horse-tether (2x2 = 32x32px, 8 frames)
# ==============================================================================


def build_travel_horse_tether() -> list[Canvas]:
    """Tethered Travel Horse & Water Trough — monster_hunter steed (`32x32`px, `8` frames).

    Left-front (`x=1..12, y=14..29`) timber hitching post & water-filled oak trough;
    right (`x=9..30, y=4..29`) well-proportioned 3/4 bay/chestnut riding horse
    (`cha[1..6]`, `wood[1..4]`, dark mane & tail `darkwood[0..2]`, white blaze on nose,
    leather saddle & rolled travel pack) subtly nodding its head `0..1`px and swishing
    its tail across 8 frames.
    """
    w, h, n_frames = 32, 32, 8
    base = Canvas(w, h)

    # Grounded contact shadows beneath trough/post (left) and horse hooves (right)
    draw_ground_shadow(base, 7.0, 27.8, 6.2, 2.2)
    draw_ground_shadow(base, 21.5, 27.6, 8.8, 2.4)

    # --- Left-Front: Wooden Hitching Post (x=2..4, y=14..27) ---
    base.rect(2, 15, 4, 26, rc("wood", 3))
    base.vline(2, 15, 26, rc("wood", 4))
    base.vline(4, 15, 26, rc("wood", 1))
    base.hline(2, 4, 14, rc("cedar", 5))
    base.px(1, 15, rc("wood", 0))
    base.vline(1, 16, 26, rc("wood", 0))
    base.hline(2, 4, 27, rc("wood", 0))
    # Iron hitching ring mounted on right side of post at (x=5, y=17..18)
    base.px(5, 17, rc("steel", 5))
    base.px(5, 18, rc("steel", 2))

    # --- Left-Front: Water-Filled Oak Trough (x=1..12, y=20..29) ---
    base.rect(1, 20, 12, 24, rc("cedar", 4))
    base.frame(1, 20, 12, 24, rc("wood", 0))
    base.hline(2, 11, 20, rc("cedar", 5))
    base.hline(2, 11, 24, rc("cedar", 5))
    # Cool sparkling water surface inside basin (x=3..10, y=21..23)
    base.rect(3, 21, 10, 23, rc("glass", 4))
    base.hline(3, 10, 21, rc("glass", 3))
    base.hline(4, 8, 22, rc("glass", 5))
    base.px(5, 22, rc("glass", 6))
    # Oak front planks + sunlit left corner bevel + iron binding straps
    fill_wood_planks(base, 1, 25, 12, 28, ramp="wood", base=3, plank_size=2, vertical=False, seed=91, contour=True)
    base.vline(2, 25, 27, rc("cedar", 4))
    base.vline(3, 24, 28, rc("steel", 2))
    base.vline(10, 24, 28, rc("steel", 1))
    base.px(3, 25, rc("steel", 4))
    base.px(10, 25, rc("steel", 3))
    base.hline(2, 4, 29, rc("darkwood", 1))
    base.hline(9, 11, 29, rc("darkwood", 1))

    # --- Right: 3/4 Bay/Chestnut Riding Horse ("steed", x=12..28, y=9..28) ---
    # 1) Far legs
    base.vline(14, 20, 26, rc("cha", 2))
    base.vline(15, 20, 26, rc("cha", 1))
    base.vline(13, 21, 26, rc("darkwood", 0))
    base.hline(14, 15, 27, rc("kuro", 1))
    base.vline(23, 20, 26, rc("cha", 2))
    base.vline(24, 20, 26, rc("cha", 1))
    base.hline(23, 24, 27, rc("kuro", 1))

    # 2) Muscular 3/4 Barrel, Chest & Rounded Croup (x=13..27, y=12..19)
    body_rows = [
        (12, 15, 25),
        (13, 14, 26),
        (14, 13, 27),
        (15, 13, 27),
        (16, 13, 27),
        (17, 13, 27),
        (18, 14, 27),
        (19, 15, 26),
    ]
    for by, bx0, bx1 in body_rows:
        for bx in range(bx0, bx1 + 1):
            if by == 12:
                c = rc("cha", 5 if bx < 24 else 4)
            elif by in (13, 14):
                c = rc("cha", 5 if bx <= 17 else (4 if bx <= 25 else 3))
            elif by in (15, 16):
                c = rc("cha", 4 if bx <= 17 else (3 if bx <= 25 else 2))
            elif by == 17:
                c = rc("cha", 3 if bx <= 17 else 2)
            elif by == 18:
                c = rc("wood", 2 if bx <= 23 else 1)
            else:
                c = rc("wood", 1)
            base.px(bx, by, c)
    # Smooth rounded equine contours (`cha[0]` / `wood[0]`)
    base.hline(17, 25, 11, rc("cha", 0))
    base.px(26, 12, rc("cha", 0))
    base.px(27, 13, rc("cha", 0))
    base.vline(28, 14, 18, rc("cha", 0))
    base.px(12, 14, rc("cha", 0))
    base.vline(12, 15, 17, rc("cha", 0))
    base.px(13, 18, rc("wood", 0))
    base.hline(16, 24, 20, rc("wood", 0))
    # Sunlit chestnut shoulder & croup highlights
    base.px(15, 14, rc("cha", 6))
    base.px(16, 14, rc("cha", 5))
    base.px(25, 13, rc("cha", 5))
    base.px(26, 14, rc("cha", 4))

    # 3) Near Legs & Hooves
    base.vline(16, 19, 26, rc("cha", 4))
    base.vline(17, 19, 26, rc("cha", 2))
    base.vline(18, 21, 26, rc("wood", 0))
    base.px(16, 26, rc("cream", 4))
    base.hline(16, 17, 27, rc("kuro", 2))
    base.hline(16, 17, 28, rc("kuro", 0))

    base.rect(25, 18, 27, 21, rc("cha", 3))
    base.vline(25, 18, 21, rc("cha", 4))
    base.vline(26, 22, 26, rc("cha", 3))
    base.vline(27, 22, 26, rc("cha", 2))
    base.vline(25, 22, 26, rc("wood", 0))
    base.vline(28, 19, 26, rc("wood", 0))
    base.px(26, 26, rc("cream", 4))
    base.hline(26, 27, 27, rc("kuro", 2))
    base.hline(26, 27, 28, rc("kuro", 0))

    # 4) Tooled Leather Saddle, Iron Stirrup & Rolled Mercenary Travel Pack (x=17..26, y=9..19)
    base.hline(18, 24, 15, rc("maple", 3))
    base.px(18, 16, rc("maple", 2))
    base.hline(18, 22, 11, rc("cedar", 4))
    base.px(18, 10, rc("cedar", 5))
    base.px(22, 10, rc("cedar", 4))
    base.rect(18, 12, 22, 14, rc("wood", 3))
    base.hline(19, 21, 12, rc("cedar", 3))
    base.vline(19, 15, 19, rc("darkwood", 1))
    base.hline(13, 17, 15, rc("darkwood", 1))
    base.px(15, 15, rc("yellow", 4))
    base.px(19, 17, rc("steel", 4))
    base.px(19, 18, rc("steel", 5))
    base.px(20, 18, rc("steel", 3))
    # Rolled canvas bedroll behind saddle (`x=22..26, y=9..12`)
    base.rect(22, 10, 26, 12, rc("straw", 4))
    base.hline(22, 25, 10, rc("straw", 5))
    base.px(26, 11, rc("straw", 2))
    base.vline(23, 10, 12, rc("wood", 1))
    base.vline(25, 10, 12, rc("wood", 1))
    base.hline(22, 26, 9, rc("straw", 1))
    # Leather saddlebag on flank (`x=22..25, y=13..16`)
    base.rect(22, 13, 25, 16, rc("cedar", 3))
    base.hline(22, 25, 13, rc("cedar", 4))
    base.frame(22, 13, 25, 16, rc("wood", 1))
    base.px(23, 14, rc("yellow", 4))

    # Base lower neck root (`x=13..17, y=10..14`)
    base.rect(13, 10, 17, 14, rc("cha", 4))
    base.vline(13, 11, 14, rc("cha", 5))
    base.vline(17, 10, 12, rc("darkwood", 1))

    # --- 8-Frame Head Nod, Tether Rope, Water Shimmer & Swishing Tail ---
    head_dys = [0, 0, 0, 0, 1, 1, 1, 0]
    tail_tips = [0, 1, 1, 0, -1, -1, 0, 0]

    frames: list[Canvas] = []
    for f in range(n_frames):
        cv = base.clone()
        hdy = head_dys[f]
        tsw = tail_tips[f]

        hy = 5 + hdy
        # Smoothly bridge upper neck into chest with zero pinched pixels
        cv.rect(12, hy + 2, 16, 13, rc("cha", 4))
        cv.vline(12, hy + 3, 12, rc("cha", 5))
        cv.px(12, 13, rc("cha", 5))
        # Flowing dark horsehair mane along crest (`x=14..17`)
        for my_off, mx in ((0, 14), (1, 15), (2, 16), (3, 16), (4, 17), (5, 17)):
            cv.px(mx, hy + my_off, rc("darkwood", 0))
            cv.px(mx - 1, hy + my_off + 1, rc("darkwood", 2 if my_off % 2 == 0 else 1))

        # Pointed equine ears (`x=12..14, y=hy-1 .. hy`)
        ear_flick = 1 if f == 3 else 0
        cv.px(12, hy - 1, rc("cha", 0))
        cv.px(12, hy, rc("cha", 4))
        cv.px(14, hy - 1 + ear_flick, rc("cha", 0))
        cv.px(14, hy, rc("cha", 5))
        cv.px(13, hy, rc("darkwood", 1))

        # Sculpted 3/4 horse head angling down-left toward trough (`x=9..14, y=hy+1 .. hy+7`)
        cv.rect(11, hy + 1, 14, hy + 4, rc("cha", 4))
        cv.rect(10, hy + 3, 13, hy + 6, rc("cha", 4))
        cv.rect(9, hy + 5, 11, hy + 7, rc("kinari", 1))
        cv.px(9, hy + 6, rc("cha", 1))
        # Clean outer head contour (`cha[0]`) without pinching throat latch
        cv.px(11, hy, rc("cha", 0))
        cv.px(10, hy + 1, rc("cha", 0))
        cv.px(10, hy + 2, rc("cha", 0))
        cv.px(9, hy + 3, rc("cha", 0))
        cv.px(9, hy + 4, rc("cha", 0))
        cv.px(8, hy + 5, rc("cha", 0))
        cv.px(8, hy + 6, rc("cha", 0))
        cv.px(8, hy + 7, rc("cha", 0))
        cv.hline(9, 11, hy + 8, rc("cha", 0))
        cv.px(12, hy + 7, rc("wood", 1))

        # Iconic White Blaze down steed's nose bridge! (`x=9..11, y=hy+1 .. hy+5`)
        cv.px(11, hy + 1, rc("white", 5))
        cv.px(11, hy + 2, rc("white", 6))
        cv.px(10, hy + 3, rc("white", 5))
        cv.px(10, hy + 4, rc("cream", 5))
        cv.px(9, hy + 5, rc("white", 5))

        # Dark expressive horse eye (`x=12, y=hy+2`)
        cv.px(12, hy + 2, rc("cha", 2) if f == 6 else rc("kuro", 0))
        if f != 6:
            cv.px(12, hy + 1, rc("cha", 5))

        # Leather bridle, cheekstrap & brass bit ring
        cv.px(13, hy + 3, rc("darkwood", 1))
        cv.px(12, hy + 4, rc("darkwood", 1))
        cv.px(11, hy + 5, rc("darkwood", 1))
        cv.px(10, hy + 6, rc("yellow", 4))

        # Slack Hemp Tether Rope from Brass Bit to Hitching Post Ring `(5, 17)`
        rope_pts = (
            [(5, 17), (6, 18), (7, 18), (8, 17), (9, 15), (10, hy + 7)]
            if hdy == 0
            else [(5, 17), (6, 18), (7, 19), (8, 18), (9, 16), (10, hy + 7)]
        )
        for rx, ry in rope_pts:
            cv.px(rx, ry, rc("straw", 3 if (rx + ry) % 2 == 0 else 4))

        # Flowing Dark Horsehair Tail (`x=28..30, y=14..24`) swishing across 8 frames
        cv.px(28, 14, rc("darkwood", 1))
        cv.px(29, 14, rc("darkwood", 0))
        for ty in range(15, 24):
            shift = tsw if ty >= 19 else (1 if (tsw > 0 and ty >= 17) else 0)
            tx = 29 + shift
            cv.px(tx, ty, rc("darkwood", 1 if ty < 21 else 0))
            if ty <= 21:
                cv.px(tx - 1, ty, rc("darkwood", 2 if ty in (16, 17, 18) else 0))

        # Subtle Trough Water Shimmer
        ripple_x = 5 + (f % 4)
        cv.px(ripple_x, 22, rc("white", 6) if hdy == 1 else rc("glass", 6))
        cv.px(9 - (f % 3), 23, rc("glass", 5))

        frames.append(cv)

    return frames


# ==============================================================================
# 4. bd-v5-woodchop-stack-axe (2x2 = 32x32px, 1 frame static)
# ==============================================================================


def build_woodchop_stack_axe() -> list[Canvas]:
    """Mountain Cabin Split-Firewood Rack & Chopping Block (`32x32`px, `1` frame).

    Back-left (`x=1..21, y=5..25`) neat timber-roofed & braced cordwood stack showing
    dozens of pale split-cedar round/triangular end-grains against dark bark;
    front-right (`x=17..30, y=6..29`) thick oak tree-stump chopping block with
    concentric growth rings, a steel woodcutter's axe embedded at an angle, and
    scattered woodchips on the ground.
    """
    cv = Canvas(32, 32)

    draw_ground_shadow(cv, 11.5, 24.8, 10.2, 2.2)
    draw_ground_shadow(cv, 23.5, 28.0, 7.2, 2.3)

    # --- Back-Left: Timber-Roofed Split-Firewood Rack (x=1..21, y=5..25) ---
    cv.hline(2, 20, 24, rc("wood", 2))
    cv.hline(2, 20, 25, rc("wood", 0))
    cv.rect(3, 10, 19, 23, rc("wood", 0))

    for px0, shade in ((2, 4), (19, 2)):
        cv.vline(px0, 9, 24, rc("wood", shade))
        cv.vline(px0 + 1, 9, 24, rc("wood", max(1, shade - 1)))
    cv.vline(1, 9, 24, rc("wood", 0))
    cv.vline(21, 10, 20, rc("wood", 0))

    # Honeycomb courses of split-cedar round & wedge end-grains (`x=4..18, y=11..23`)
    log_rows = [
        (21, [4, 7, 10, 13, 16], "round"),
        (18, [5, 8, 11, 14, 17], "tri_up"),
        (15, [4, 7, 10, 13, 16], "round"),
        (12, [5, 8, 11, 14, 17], "tri_dn"),
    ]
    for ly, xs, shape in log_rows:
        for i, lx in enumerate(xs):
            bright = rc("cream", 4 if (i + ly) % 2 == 0 else 5)
            mid = rc("cedar", 5 if i % 2 == 0 else 4)
            warm = rc("cedar", 3)
            bark = rc("wood", 1)
            if shape == "round":
                cv.rect(lx, ly, lx + 2, ly + 2, mid)
                cv.px(lx + 1, ly + 1, bright)
                cv.px(lx, ly, warm)
                cv.px(lx + 2, ly + 2, bark)
                cv.px(lx + 2, ly, rc("cedar", 4))
            elif shape == "tri_up":
                cv.px(lx + 1, ly, bright)
                cv.hline(lx, lx + 2, ly + 1, mid)
                cv.px(lx + 1, ly + 1, bright)
                cv.hline(lx, lx + 2, ly + 2, warm)
                cv.px(lx + 2, ly + 2, bark)
            else:
                cv.hline(lx, lx + 2, ly, bright)
                cv.px(lx + 2, ly, mid)
                cv.hline(lx, lx + 2, ly + 1, mid)
                cv.px(lx + 1, ly + 2, warm)
                cv.px(lx, ly + 2, bark)

    # Full 3/4 receding bark & split log course tucked right under the shelter eaves (y=10..11)
    for lx in (4, 7, 10, 13, 16):
        cv.hline(lx, lx + 2, 11, rc("cedar", 4))
        cv.px(lx + 1, 11, rc("cream", 4))
        cv.hline(lx, lx + 1, 10, rc("wood", 2))

    # 3/4 Slanted Plank Weather Roof over the Cordwood Rack (x=1..21, y=5..9)
    fill_wood_planks(cv, 1, 5, 21, 9, ramp="cedar", base=4, plank_size=3, vertical=True, seed=103, contour=True)
    cv.hline(2, 20, 5, rc("wood", 0))
    cv.hline(2, 20, 6, rc("cedar", 6))
    cv.hline(2, 20, 9, rc("cedar", 5))
    cv.hline(2, 20, 10, rc("wood", 0))
    # Woodland moss tuft on top-left corner of firewood roof
    cv.px(3, 6, rc("moss", 3))
    cv.px(4, 6, rc("moss", 4))
    cv.px(3, 7, rc("moss", 2))
    cv.px(5, 7, rc("moss", 3))

    # --- Front-Right: Thick Oak Tree-Stump Chopping Block (x=17..30, y=16..29) ---
    for sy in range(19, 29):
        rx_l = 17 if sy >= 26 else 18
        rx_r = 30 if sy >= 27 else 29
        for sx in range(rx_l, rx_r + 1):
            if sx in (rx_l, rx_r):
                cv.px(sx, sy, rc("darkwood", 0))
                continue
            furrow = hash2d(sx, sy // 3, 113) % 4 == 0
            if sx <= 20:
                idx = 3 if furrow else 4
            elif sx <= 24:
                idx = 2 if furrow else 3
            elif sx <= 27:
                idx = 1 if furrow else 2
            else:
                idx = 1
            cv.px(sx, sy, rc("wood", idx))
    cv.hline(17, 20, 28, rc("wood", 2))
    cv.hline(22, 25, 29, rc("wood", 2))
    cv.hline(27, 29, 28, rc("wood", 1))
    cv.hline(17, 20, 29, rc("darkwood", 0))
    cv.hline(26, 30, 29, rc("darkwood", 0))

    # 3/4 Elliptical Cut Wood Top Plane with Concentric Growth Rings
    cv.ellipse(23.5, 18.5, 5.8, 2.8, rc("wood", 0))
    cv.ellipse(23.5, 18.4, 4.9, 2.1, rc("cream", 5))
    cv.ring_ellipse(23.5, 18.4, 3.8, 1.5, 0.7, rc("cedar", 4))
    cv.ellipse(23.5, 18.4, 2.3, 0.9, rc("cream", 4))
    cv.px(23, 18, rc("cedar", 3))
    cv.px(24, 18, rc("cedar", 4))
    cv.px(21, 20, rc("cedar", 5))
    cv.px(26, 20, rc("wood", 2))

    # --- Embedded Steel Woodcutter's Axe (`x=19..30, y=6..18`) ---
    cv.hline(20, 24, 18, rc("darkwood", 1))
    cv.px(19, 18, rc("cream", 6))

    cv.hline(20, 23, 17, rc("white", 6))
    cv.px(19, 16, rc("steel", 6))
    cv.hline(20, 23, 16, rc("steel", 5))
    cv.rect(20, 14, 24, 15, rc("steel", 4))
    cv.px(20, 14, rc("steel", 5))
    cv.hline(21, 24, 13, rc("steel", 3))
    cv.px(24, 14, rc("steel", 2))
    cv.px(25, 13, rc("steel", 2))
    cv.px(25, 14, rc("steel", 1))
    cv.px(19, 15, rc("steel", 0))
    cv.px(19, 14, rc("steel", 0))
    cv.px(20, 13, rc("steel", 0))
    cv.hline(21, 24, 12, rc("steel", 0))
    cv.px(26, 13, rc("steel", 0))
    cv.px(25, 15, rc("steel", 0))

    handle_pts = [(23, 13), (24, 12), (25, 11), (26, 10), (27, 9), (28, 8), (29, 7)]
    for hx, hy in handle_pts:
        cv.px(hx, hy, rc("cedar", 6 if hy <= 10 else 5))
        cv.px(hx + 1, hy + 1, rc("cedar", 3))
        cv.px(hx - 1, hy, rc("wood", 0))
        cv.px(hx + 1, hy + 2, rc("wood", 0))
    cv.px(29, 6, rc("wood", 0))
    cv.px(30, 7, rc("cedar", 5))
    cv.px(30, 8, rc("wood", 0))
    cv.px(23, 13, rc("cream", 5))

    # Freshly Split Half-Log & Scattered Cedar Woodchips
    cv.hline(12, 15, 25, rc("cream", 5))
    cv.hline(11, 15, 26, rc("cedar", 5))
    cv.hline(11, 16, 27, rc("wood", 2))
    cv.px(11, 26, rc("cream", 6))
    cv.hline(11, 16, 28, rc("wood", 0))
    cv.px(10, 26, rc("wood", 0))
    cv.px(16, 26, rc("wood", 0))

    for cx, cy, cidx in ((8, 26, 5), (9, 27, 4), (15, 29, 5), (16, 29, 4), (21, 30, 5), (28, 30, 4), (30, 26, 5)):
        cv.px(cx, cy, rc("cedar", cidx))

    return [cv]


# ==============================================================================
# 5. bd-v5-griffin-trophy-cart (3x2 = 48x32px, 8 frames)
# ==============================================================================


def build_griffin_trophy_cart() -> list[Canvas]:
    """Monster-Slayer's Giant Griffin/Wyvern Trophy Handcart (`48x32`px, `8` frames).

    Two-wheeled iron-bound wooden handcart (`x=3..45, y=6..29`) lashed with iron
    chains & hemp cargo net over a massive severed Royal Griffin head & feathered
    wing (`cream[3..6]` hooked eagle beak, `cha[2..6]`/`straw[2..5]` layered plumage,
    crimson lion-mane crest `maple[1..5]`), with a rear wrought-iron lantern swaying
    & glowing across 8 frames.
    """
    w, h, n_frames = 48, 32, 8
    base = Canvas(w, h)

    draw_ground_shadow(base, 22.0, 27.8, 17.5, 2.5)
    draw_ground_shadow(base, 39.0, 26.8, 5.5, 1.6)

    # Far wheel top rim peek behind cart bed (`x=17..23, y=14..16`)
    base.hline(18, 22, 14, rc("steel", 1))
    base.hline(17, 23, 15, rc("wood", 1))

    # --- Iron-Bound Wooden Handcart Bed & Pulling Shafts (`x=6..45, y=16..28`) ---
    base.vline(33, 23, 27, rc("wood", 3))
    base.vline(34, 23, 27, rc("wood", 1))
    base.hline(33, 34, 28, rc("wood", 0))

    base.line(35, 18, 43, 19, rc("wood", 2))
    base.line(35, 19, 43, 20, rc("wood", 0))

    fill_wood_planks(base, 6, 17, 36, 24, ramp="wood", base=3, plank_size=3, vertical=False, seed=127, contour=True)
    base.hline(7, 35, 17, rc("cedar", 5))
    base.hline(7, 35, 18, rc("cedar", 3))
    for sx in (7, 14, 26, 35):
        base.vline(sx, 17, 24, rc("steel", 2))
        base.px(sx, 18, rc("steel", 4))
        base.px(sx, 23, rc("steel", 3))

    base.line(35, 21, 44, 22, rc("cedar", 4))
    base.line(35, 22, 44, 23, rc("wood", 2))
    base.line(35, 23, 44, 24, rc("wood", 0))
    base.line(43, 19, 45, 23, rc("cedar", 5))
    base.px(43, 18, rc("steel", 3))
    base.px(45, 23, rc("steel", 3))
    base.px(45, 24, rc("wood", 0))
    base.px(39, 23, rc("straw", 4))
    base.px(40, 24, rc("straw", 3))
    base.px(39, 25, rc("straw", 2))

    # Monster-Slayer's Silver Sword Scabbard strapped diagonally on cart side (`x=26..36, y=17..22`)
    base.line(26, 22, 34, 19, rc("darkwood", 1))
    base.line(26, 21, 34, 18, rc("steel", 4))
    base.px(35, 18, rc("steel", 6))
    base.px(36, 17, rc("white", 6))

    # --- Massive Severed Royal Griffin Trophy (`x=8..37, y=5..20`) ---
    # 1) Sweeping Layered Feathered Wing (`x=8..24, y=6..17`)
    wing_rows = [
        (6, 14, 22),
        (7, 11, 23),
        (8, 9, 24),
        (9, 8, 24),
        (10, 10, 24),
        (11, 8, 24),
        (12, 9, 24),
        (13, 10, 23),
        (14, 9, 23),
        (15, 11, 23),
        (16, 12, 22),
        (17, 13, 21),
    ]
    for wy, wx0, wx1 in wing_rows:
        base.px(wx0 - 1, wy, rc("darkwood", 0))
        for wx in range(wx0, wx1 + 1):
            rank = (wx + wy // 2) % 4
            if wy <= 8:
                c = rc("straw", 5 if rank == 0 else 4) if wx < 19 else rc("cha", 5)
            elif wy <= 12:
                if rank == 0:
                    c = rc("straw", 4)
                elif rank == 1:
                    c = rc("cha", 5)
                elif rank == 2:
                    c = rc("cha", 4)
                else:
                    c = rc("cha", 2)
            else:
                c = rc("cha", 3 if rank < 2 else 2)
            base.px(wx, wy, c)
    base.hline(14, 22, 5, rc("darkwood", 0))
    base.hline(11, 13, 6, rc("darkwood", 0))
    base.hline(13, 20, 7, rc("straw", 5))
    base.px(15, 6, rc("cream", 5))

    # Draping Scaled Griffin Foreleg & Ivory Talons over the near sideboard (`x=13..17, y=17..21`)
    base.rect(14, 17, 16, 18, rc("yellow", 3))
    base.px(14, 17, rc("yellow", 4))
    for tx in (13, 15, 17):
        base.px(tx, 19, rc("cream", 5))
        base.px(tx, 20, rc("cream", 3))
        base.px(tx, 21, rc("darkwood", 0))

    # 2) Rich Crimson Lion-Mane Crest & Feathered Ear-Horns (`x=22..29, y=5..16`)
    # Dark collar crease separating folded wing on left from the crimson neck ruff
    base.vline(22, 8, 15, rc("maple", 0))
    mane_spikes = [
        (23, 5, 5), (24, 6, 4), (25, 5, 5), (26, 6, 4), (27, 6, 3),
        (22, 7, 4), (23, 6, 4), (23, 7, 5), (24, 7, 4), (25, 7, 5), (26, 7, 4),
        (23, 8, 4), (24, 8, 4), (25, 8, 3),
        (23, 9, 3), (24, 9, 4), (23, 10, 3), (24, 10, 3),
        (23, 11, 2), (24, 11, 3), (24, 12, 2), (25, 13, 2), (25, 14, 1),
    ]
    for mx, my, midx in mane_spikes:
        base.px(mx, my, rc("maple", midx))
        base.px_if_empty(mx, my - 1, rc("maple", 0))
    # Swept-back golden-ivory feathered griffin ear-horn (`x=26..30, y=5..8`)
    base.line(26, 8, 29, 5, rc("cream", 5))
    base.px(30, 5, rc("cha", 0))
    base.px(28, 6, rc("cha", 5))

    # 3) Fierce Royal Griffin Skull, Supraorbital Brow & Massive Hooked Eagle Beak (`x=25..37, y=8..16`)
    base.rect(25, 9, 31, 15, rc("cha", 4))
    base.hline(26, 31, 9, rc("cream", 6))    # bold sunlit eagle brow ridge
    base.hline(26, 30, 10, rc("cha", 5))
    base.rect(25, 14, 30, 16, rc("cha", 2))
    base.hline(26, 30, 8, rc("cha", 0))
    # Fierce golden predator eye (`x=29..30, y=10..11`) recessed under brow
    base.px(28, 11, rc("darkwood", 0))
    base.px(29, 10, rc("yellow", 5))
    base.px(29, 11, rc("orange", 4))
    base.px(30, 11, rc("darkwood", 0))

    # Massive Hooked Ivory-Gold Raptor Beak (`x=31..37, y=9..16`)
    base.px(31, 10, rc("yellow", 4))         # golden cere at beak root
    base.px(31, 11, rc("yellow", 3))
    base.hline(32, 35, 9, rc("cha", 0))
    base.hline(32, 35, 10, rc("cream", 6))
    base.hline(32, 36, 11, rc("cream", 5))
    base.hline(32, 36, 12, rc("cream", 4))
    base.px(35, 13, rc("cream", 5))
    base.px(36, 13, rc("cream", 4))
    base.px(36, 14, rc("cream", 4))
    base.px(36, 15, rc("cream", 3))          # unmistakable downward raptorial hook!
    base.px(36, 10, rc("cha", 0))
    base.vline(37, 11, 15, rc("cha", 0))
    base.px(36, 16, rc("cha", 0))
    # Parted dark beak cleft & lower mandible (`x=31..34, y=13..15`)
    base.hline(31, 34, 13, rc("cha", 0))
    base.px(32, 13, rc("maple", 2))          # hint of crimson tongue inside cleft
    base.hline(31, 34, 14, rc("cream", 3))
    base.hline(31, 34, 15, rc("cha", 0))

    # --- Heavy Iron Chains & Hemp Cargo Net Lashed Over the Trophy ---
    net_lines = [
        (11, 9, 19, 17),
        (15, 7, 22, 14),
        (10, 15, 18, 7),
        (14, 17, 21, 10),
    ]
    for x0, y0, x1, y1 in net_lines:
        dx = 1 if x1 > x0 else -1
        dy = 1 if y1 > y0 else -1
        steps = abs(x1 - x0)
        for s in range(0, steps + 1, 2):
            base.px(x0 + s * dx, y0 + s * dy, rc("straw", 3 if s % 4 == 0 else 2))

    chain_paths = [
        [(12, 8), (13, 9), (13, 10), (14, 11), (14, 12), (15, 13), (15, 14), (16, 15), (16, 16), (16, 17)],
        [(22, 8), (23, 9), (23, 10), (24, 11), (24, 12), (25, 13), (25, 14), (25, 15), (26, 16), (26, 17)],
    ]
    for chain in chain_paths:
        for idx, (cx, cy) in enumerate(chain):
            base.px(cx, cy, rc("steel", 5 if idx % 2 == 0 else 2))
            base.px(cx + 1, cy, rc("steel", 1 if idx % 2 == 0 else 4))

    # --- Near Large Spoked Iron-Rimmed Wheel (`cx=21, cy=24, r=5`) ---
    wcx, wcy = 21, 24
    base.disc(wcx, wcy, 5.3, rc("steel", 0))
    base.ring_ellipse(wcx, wcy, 5.0, 5.0, 1.2, rc("steel", 3))
    base.px(wcx - 3, wcy - 4, rc("steel", 5))
    base.px(wcx - 4, wcy - 3, rc("steel", 5))
    base.ring_ellipse(wcx, wcy, 3.9, 3.9, 1.1, rc("wood", 4))
    base.disc(wcx, wcy, 2.7, rc("ink", 0))
    for dx, dy in ((-2, 0), (2, 0), (0, -2), (0, 2), (-1, 0), (1, 0), (0, -1), (0, 1), (-2, -2), (2, 2), (-2, 2), (2, -2)):
        base.px(wcx + dx, wcy + dy, rc("cedar", 4 if (dx + dy) <= 0 else 3))
    base.rect(wcx - 1, wcy - 1, wcx + 1, wcy + 1, rc("steel", 2))
    base.px(wcx, wcy, rc("yellow", 4))
    base.px(wcx - 1, wcy - 1, rc("steel", 5))

    # --- Rear Wrought-Iron Gooseneck Lantern Pole (`x=3..7, y=6..17`) ---
    base.vline(6, 8, 17, rc("steel", 2))
    base.vline(7, 9, 17, rc("steel", 0))
    base.px(6, 7, rc("steel", 4))
    base.hline(4, 5, 6, rc("steel", 3))
    base.px(3, 7, rc("steel", 4))

    # --- 8-Frame Swaying Rear Iron Lantern & Warm Wing/Cart Rim Glow ---
    lantern_dx = [0, 1, 1, 0, 0, -1, -1, 0]

    frames: list[Canvas] = []
    for f in range(n_frames):
        cv = base.clone()
        ldx = lantern_dx[f]
        lx = 3 + ldx
        ly = 8

        cv.px(lx, ly, rc("steel", 3))
        cv.hline(lx - 1, lx + 1, ly + 1, rc("steel", 1))
        cv.px(lx, ly + 1, rc("steel", 4))
        cv.hline(lx - 1, lx + 1, ly + 5, rc("steel", 1))

        flicker = f % 4
        core_c = rc("white", 6) if flicker in (1, 2) else rc("yellow", 5)
        mid_c = rc("yellow", 5 if flicker != 3 else 4)
        warm_c = rc("orange", 4 if flicker in (0, 2) else 3)

        cv.rect(lx - 1, ly + 2, lx + 1, ly + 4, warm_c)
        cv.px(lx, ly + 3, core_c)
        cv.px(lx, ly + 2, mid_c)
        cv.px(lx - 1, ly + 3, mid_c)
        cv.px(lx - 2, ly + 2, rc("steel", 0))
        cv.px(lx + 2, ly + 4, rc("steel", 0))

        glow_boost = 5 if ldx >= 0 else 4
        cv.px(8, 9, rc("yellow", glow_boost))
        cv.px(8, 11, rc("yellow", glow_boost))
        cv.px(9, 12, rc("orange", 4 if ldx > 0 else 3))
        cv.px(7, 17, rc("yellow", 4 if flicker in (1, 2) else 3))

        if f in (2, 6):
            cv.px(34, 10, rc("white", 6))

        frames.append(cv)

    return frames


# ==============================================================================
# Entrypoint
# ==============================================================================


def build_all() -> None:
    save_png_kit("bd-v5-dungeon-treasure-vault", build_dungeon_treasure_vault(), rep_frame=2)
    save_png_kit("bd-v5-mage-bookshelf-ruin", build_mage_bookshelf_ruin(), rep_frame=2)
    save_png_kit("bd-v5-travel-horse-tether", build_travel_horse_tether(), rep_frame=2)
    save_png_kit("bd-v5-woodchop-stack-axe", build_woodchop_stack_axe(), rep_frame=0)
    save_png_kit("bd-v5-griffin-trophy-cart", build_griffin_trophy_cart(), rep_frame=2)


if __name__ == "__main__":
    build_all()
