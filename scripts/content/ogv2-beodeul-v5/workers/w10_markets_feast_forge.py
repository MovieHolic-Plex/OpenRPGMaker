#!/usr/bin/env python3
"""Worker W10 — Pack M-C: Markets, Mercenary Feast & Dwarven Forge (`beodeul-ogv2-v5`).

Produces 5 animated multi-frame 3/4 pixel-art kits locked 100% to `fable-city.json`:
1. `bd-v5-alchemist-herb-garden` (3x2 = 48x32px, 8 frames)
2. `bd-v5-dwarven-anvil-forge`   (2x2 = 32x32px, 8 frames)
3. `bd-v5-tavern-outdoor-feast`  (3x2 = 48x32px, 8 frames)
4. `bd-v5-guild-weapon-stall`    (3x2 = 48x32px, 8 frames, ZERO text)
5. `bd-v5-arcane-curio-stall`    (3x2 = 48x32px, 12 frames, ZERO text)
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from ogv2_craft_v5 import (  # noqa: E402
    Canvas,
    draw_ground_shadow,
    draw_sparkle,
    fill_wood_planks,
    hash2d,
    rc,
    save_png_kit,
)


# ==============================================================================
# 1. bd-v5-alchemist-herb-garden (3x2 = 48x32px, 8 frames)
#    Witch / Herbalist Raised Timber Alchemy Planter Bed + Copper Watering Can
# ==============================================================================


def _draw_wolfsbane_stalk(cv: Canvas, bx: int, by: int, sway: int, tall: int = 7, seed: int = 1) -> None:
    """Violet-blue Wolfsbane (Monkshood) spike with serrated dark-green basal leaves."""
    # Basal palmate leaf rosette anchored on soil
    cv.px(bx - 2, by, rc("foliage", 1))
    cv.px(bx - 1, by, rc("foliage", 3))
    cv.px(bx, by, rc("foliage", 2))
    cv.px(bx + 1, by, rc("foliage", 4))
    cv.px(bx + 2, by, rc("foliage", 1))
    cv.px(bx - 2, by - 1, rc("foliage", 4))
    cv.px(bx + 2, by - 1, rc("foliage", 2))
    cv.px(bx - 1, by + 1, rc("foliage", 0))
    cv.px(bx + 1, by + 1, rc("foliage", 1))

    # Erect stem bending gently near top
    for dy in range(1, tall + 1):
        sx = bx + (sway if dy >= tall - 3 else (sway // 2 if dy >= 3 else 0))
        sy = by - dy
        stem_c = rc("foliage", 3 if dy < tall - 1 else 4)
        cv.px(sx, sy, stem_c)
        if dy == 2:
            cv.px(sx - 1, sy, rc("foliage", 4))
            cv.px(sx + 1, sy, rc("foliage", 2))

    # Hooded violet-blue florets clustered along upper spike
    florets = [
        (tall - 3, -1, 3),
        (tall - 3, 1, 2),
        (tall - 2, 0, 4),
        (tall - 2, -1, 5),
        (tall - 1, 1, 4),
        (tall - 1, 0, 3),
        (tall, 0, 5),
    ]
    for dy, ox, b_idx in florets:
        if dy < 2:
            continue
        sx = bx + (sway if dy >= tall - 3 else 0) + ox
        sy = by - dy
        use_pink = ((dy + ox + seed) % 3 == 0)
        if use_pink:
            cv.px(sx, sy, rc("pink", min(4, b_idx - 1)))
        else:
            cv.px(sx, sy, rc("blue", b_idx))
    # Dark indigo calyx shadow at base of flower cluster + pale stamen glint
    top_x = bx + sway
    cv.px(top_x, by - tall + 1, rc("navy", 2))
    cv.px(top_x, by - tall, rc("blue", 5))
    if (seed + sway) % 2 == 0:
        cv.px(top_x - 1, by - tall + 1, rc("pink", 4))


def _draw_celandine_clump(cv: Canvas, bx: int, by: int, sway: int, tall: int = 6, seed: int = 2) -> None:
    """Golden Celandine clump with lobed sage-emerald leaves & 4-petal yellow blossoms."""
    # Lush scalloped foliage mound
    leaf_pts = [
        (-2, 0, 2), (-1, 0, 4), (0, 0, 3), (1, 0, 5), (2, 0, 2),
        (-2, -1, 5), (-1, -1, 3), (0, -1, 4), (1, -1, 3), (2, -1, 1),
        (-1, 1, 1), (0, 1, 0), (1, 1, 2),
    ]
    for ox, oy, f_idx in leaf_pts:
        cv.px(bx + ox, by + oy, rc("foliage", f_idx))

    # Slender branching stems
    for dy in range(2, tall):
        sx = bx + (sway if dy >= tall - 2 else 0)
        cv.px(sx, by - dy, rc("foliage", 4))
    # Twin golden blossoms
    b1x, b1y = bx + sway - 1, by - tall + 1
    b2x, b2y = bx + sway + 1, by - tall + 2
    for cx, cy, main_i in ((b1x, b1y, 5), (b2x, b2y, 4)):
        cv.px(cx, cy, rc("orange", 4))
        cv.px(cx - 1, cy, rc("yellow", main_i))
        cv.px(cx + 1, cy, rc("yellow", main_i - 1))
        cv.px(cx, cy - 1, rc("yellow", 5))
        cv.px(cx, cy + 1, rc("yellow", 3))


def _draw_mandrake_berbercane(cv: Canvas, bx: int, by: int, sway: int, tall: int = 6, seed: int = 3) -> None:
    """Crimson Mandrake / Berbercane with dark rosette leaves, root shoulder & scarlet berries."""
    # Plump pale-ochre mandrake root crown peeking out of soil
    cv.px(bx, by + 1, rc("cream", 3))
    cv.px(bx - 1, by + 1, rc("soil", 4))
    cv.px(bx + 1, by + 1, rc("cream", 2))

    # Broad crinkled dark-emerald rosette leaves
    rosette = [
        (-3, 0, 1), (-2, 0, 3), (-1, 0, 2), (0, 0, 3), (1, 0, 4), (2, 0, 2), (3, 0, 0),
        (-2, -1, 4), (-1, -1, 2), (1, -1, 3), (2, -1, 1),
    ]
    for ox, oy, g_idx in rosette:
        cv.px(bx + ox, by + oy, rc("green", g_idx))

    # Central crimson-tinged stalk
    for dy in range(1, tall):
        sx = bx + (sway if dy >= tall - 2 else 0)
        cv.px(sx, by - dy, rc("maple", 2) if dy == 1 else rc("foliage", 3))

    # Vivid crimson berry & bell-flower cluster
    tx, ty = bx + sway, by - tall + 1
    berries = [
        (0, -1, "red", 5),
        (-1, 0, "red", 4),
        (0, 0, "red", 3),
        (1, 0, "maple", 3),
        (-1, 1, "red", 3),
        (1, 1, "red", 4),
        (0, -2, "orange", 5),
    ]
    for ox, oy, r_name, r_idx in berries:
        cv.px(tx + ox, ty + oy, rc(r_name, r_idx))
    if (seed + sway) % 2 == 0:
        cv.px(tx - 1, ty - 1, rc("red", 5))


def _draw_copper_watering_can(cv: Canvas) -> None:
    """Burnished 3/4 copper watering can resting at bottom-right (x=37..46, y=18..29)."""
    # Arched top carry handle (x=41..45, y=18..20)
    cv.hline(42, 44, 18, rc("cha", 6))
    cv.px(41, 19, rc("cha", 4))
    cv.px(45, 19, rc("cha", 2))
    cv.px(41, 20, rc("cha", 2))
    cv.px(45, 20, rc("cha", 1))

    # Rear D-handle on right (x=46, y=22..26)
    cv.px(46, 22, rc("cha", 4))
    cv.vline(46, 23, 25, rc("cha", 3))
    cv.px(46, 26, rc("cha", 1))

    # Cylindrical copper vessel body (x=41..45, y=21..28) with crisp dark contour
    cv.vline(40, 21, 28, rc("cha", 0))
    for y in range(21, 29):
        for x in range(41, 46):
            if x == 41:
                c = rc("cha", 6 if y < 26 else 4)
            elif x == 42:
                c = rc("cha", 7 if y in (22, 23, 25) else 6)
            elif x == 43:
                c = rc("rooftile", 4 if y < 26 else 3)
            elif x == 44:
                c = rc("cha", 3 if y < 27 else 2)
            else:
                c = rc("cha", 1 if y < 27 else 0)
            cv.px(x, y, c)

    # Rolled brass/copper belly seam & bottom foot rim
    cv.hline(41, 45, 24, rc("cha", 5))
    cv.px(42, 24, rc("cha", 7))
    cv.px(45, 24, rc("cha", 2))
    cv.hline(41, 45, 28, rc("cha", 1))
    cv.hline(41, 45, 29, rc("cha", 0))

    # 3/4 oval top opening + water glint inside
    cv.hline(41, 45, 20, rc("cha", 5))
    cv.hline(42, 44, 20, rc("cha", 6))
    cv.hline(41, 44, 21, rc("cha", 1))
    cv.px(42, 21, rc("glass", 4))
    cv.px(43, 21, rc("glass", 6))

    # Long diagonal spout jutting up-left (x=37..40, y=20..25) + dark backing separation
    cv.px(40, 25, rc("cha", 4))
    cv.px(39, 24, rc("cha", 6))
    cv.px(39, 25, rc("cha", 1))
    cv.px(38, 23, rc("cha", 6))
    cv.px(38, 24, rc("cha", 2))
    cv.px(38, 22, rc("cha", 0))
    # Perforated brass sprinkler rose head at (36..38, 20..22)
    cv.px(37, 20, rc("cha", 1))
    cv.px(36, 21, rc("yellow", 5))
    cv.px(37, 21, rc("yellow", 4))
    cv.px(36, 22, rc("yellow", 4))
    cv.px(37, 22, rc("cha", 5))
    cv.px(37, 23, rc("cha", 1))


def build_alchemist_herb_garden() -> list[Canvas]:
    w, h, n_frames = 48, 32, 8
    base = Canvas(w, h)

    # Ground contact shadows under raised timber bed & watering can
    draw_ground_shadow(base, 21.0, 27.5, 20.5, 3.2)
    draw_ground_shadow(base, 42.5, 28.0, 4.2, 2.2)

    # Raised cedar planter outer box: x=2..39, y=8..28 (with corner feet to y=29)
    # Back top plank rim (y=8..9)
    base.hline(3, 38, 8, rc("cedar", 1))
    base.hline(3, 38, 9, rc("cedar", 5))
    base.px(2, 9, rc("cedar", 2))
    base.px(39, 9, rc("cedar", 1))

    # Left & right side plank rims (x=2..4 and x=37..39, y=9..20)
    for y in range(9, 21):
        base.px(2, y, rc("cedar", 1))
        base.px(3, y, rc("cedar", 5 if y < 18 else 4))
        base.px(4, y, rc("cedar", 3))
        base.px(37, y, rc("cedar", 2))
        base.px(38, y, rc("cedar", 4 if y < 17 else 3))
        base.px(39, y, rc("cedar", 0))

    # Tilled dark alchemy loam inside bed (x=5..36, y=10..19) divided into 3 neat rows
    for y in range(10, 20):
        for x in range(5, 37):
            h_val = hash2d(x, y, 301)
            # Inner north wall shadow right below back rim
            if y == 10:
                s_idx = 0
            elif y % 3 == 1:
                # Raised tilled soil ridge
                s_idx = 2 + (1 if (h_val % 3 == 0) else 0)
            elif y % 3 == 2:
                s_idx = 1 + (1 if (h_val % 4 == 0) else 0)
            else:
                # Furrow trench
                s_idx = 0 + (1 if (h_val % 5 == 0) else 0)
            base.px(x, y, rc("soil", s_idx))

    # Two neat cedar bed divider slats at x=15 and x=26 separating the 3 herb sections
    for div_x in (15, 26):
        for y in range(10, 20):
            base.px(div_x, y, rc("cedar", 3 if y % 2 == 0 else 2))
            base.px(div_x + 1, y, rc("soil", 0))

    # Front horizontal cedar top lip (x=2..39, y=19..20)
    base.hline(2, 39, 19, rc("cedar", 2))
    base.hline(3, 38, 19, rc("cedar", 5))
    base.hline(4, 28, 19, rc("cedar", 6))
    base.hline(2, 39, 20, rc("cedar", 3))
    base.px(2, 20, rc("cedar", 1))
    base.px(39, 20, rc("cedar", 0))

    # Front vertical plank apron (x=2..39, y=21..27) — 2 thick dovetailed cedar boards
    fill_wood_planks(base, 2, 21, 39, 27, ramp="cedar", base=3, plank_size=3, vertical=False, seed=88, contour=False)
    # Dark contour around front apron
    base.vline(2, 21, 28, rc("wood", 0))
    base.vline(39, 21, 28, rc("wood", 0))
    base.hline(2, 39, 27, rc("wood", 1))

    # Interlocking dovetail corner finger joints on front-left (x=2..5) & front-right (x=36..39)
    for fy in (22, 24, 26):
        base.hline(3, 4, fy, rc("wood", 2))
        base.px(5, fy, rc("cedar", 5))
        base.hline(37, 38, fy, rc("wood", 1))
        base.px(36, fy, rc("cedar", 4))

    # Vertical batten posts & raised legs (x=3..5, x=19..21, x=36..38 reaching y=29)
    for px0 in (3, 19, 36):
        for y in range(21, 29):
            base.px(px0, y, rc("wood", 1))
            base.px(px0 + 1, y, rc("cedar", 4 if y < 27 else 3))
            base.px(px0 + 2, y, rc("wood", 2))
        base.hline(px0, px0 + 2, 29, rc("wood", 0))
        # Iron reinforcement bolts
        base.px(px0 + 1, 22, rc("kuro", 2))
        base.px(px0 + 1, 26, rc("kuro", 2))

    # Recessed shadow gap beneath the raised bed between legs (y=28)
    base.hline(6, 18, 28, rc("ink", 0))
    base.hline(22, 35, 28, rc("ink", 0))

    # Wrought-iron corner brackets on back & front rim corners
    for cx0 in (2, 38):
        base.hline(cx0, cx0 + 1, 9, rc("kuro", 3))
        base.hline(cx0, cx0 + 1, 19, rc("kuro", 3))
        base.px(cx0, 19, rc("steel", 4))

    # Copper watering can at bottom-right
    _draw_copper_watering_can(base)

    frames: list[Canvas] = []
    for f in range(n_frames):
        cv = base.clone()
        phase = 2.0 * math.pi * (f / n_frames)

        # Back-to-front painter's order across the 3 alchemy herb sections
        # Section 1 (Left x=6..14): Violet-Blue Wolfsbane (2 sub-rows of 3)
        wb_specs = [
            (7, 13, 7, 0.0, 11), (10, 12, 8, 0.5, 12), (13, 13, 7, 1.0, 13),
            (8, 17, 7, 0.3, 14), (11, 18, 8, 0.8, 15), (13, 17, 6, 1.3, 16),
        ]
        for hx, hy, htall, p_off, hseed in wb_specs:
            sw = int(round(math.sin(phase - p_off) * 1.15))
            _draw_wolfsbane_stalk(cv, hx, hy, sw, tall=htall, seed=hseed)

        # Section 2 (Center x=17..25): Golden Celandine
        cel_specs = [
            (18, 13, 6, 0.4, 21), (21, 12, 7, 0.9, 22), (24, 13, 6, 1.4, 23),
            (18, 17, 6, 0.7, 24), (21, 18, 7, 1.2, 25), (24, 17, 6, 1.7, 26),
        ]
        for hx, hy, htall, p_off, hseed in cel_specs:
            sw = int(round(math.sin(phase - p_off) * 1.1))
            _draw_celandine_clump(cv, hx, hy, sw, tall=htall, seed=hseed)

        # Section 3 (Right x=28..35): Crimson Mandrake / Berbercane
        man_specs = [
            (29, 13, 6, 0.8, 31), (32, 12, 7, 1.3, 32), (35, 13, 6, 1.8, 33),
            (29, 17, 6, 1.1, 34), (32, 18, 7, 1.6, 35), (35, 17, 5, 2.1, 36),
        ]
        for hx, hy, htall, p_off, hseed in man_specs:
            sw = int(round(math.sin(phase - p_off) * 1.1))
            _draw_mandrake_berbercane(cv, hx, hy, sw, tall=htall, seed=hseed)

        # Subtle morning dewdrop glint + tiny water bead from watering can spout
        if f in (1, 2):
            cv.px(35, 22 + (f - 1), rc("glass", 6))
        elif f == 3:
            cv.px(35, 25, rc("glass", 5))
        if f in (4, 5):
            cv.px(10, 6, rc("white", 6))
        if f in (0, 7):
            cv.px(21, 7, rc("yellow", 5))

        frames.append(cv)

    return frames


# ==============================================================================
# 2. bd-v5-dwarven-anvil-forge (2x2 = 32x32px, 8 frames)
#    Dwarven Horned Anvil on Oak Stump, Glowing Greatsword, Hammer, Tongs & Tub
# ==============================================================================


def build_dwarven_anvil_forge() -> list[Canvas]:
    w, h, n_frames = 32, 32, 8
    base = Canvas(w, h)

    # Ground contact shadows under oak stump (left) and wooden quench tub (right)
    draw_ground_shadow(base, 11.0, 27.8, 9.2, 3.0)
    draw_ground_shadow(base, 25.0, 27.8, 6.2, 2.8)

    # --- Heavy Bark-Furrowed Oak Stump (x=4..18, y=18..29) ---
    # Warm cut end-grain wood surface at top of stump (y=18..19)
    base.hline(5, 16, 18, rc("cedar", 4))
    base.hline(6, 15, 18, rc("straw", 4))
    base.hline(5, 17, 19, rc("cedar", 3))

    # Vertical furrowed oak bark cylinder (x=5..17, y=20..28)
    for y in range(20, 29):
        for x in range(5, 18):
            if x == 5:
                c = rc("darkwood", 1)
            elif x == 17:
                c = rc("darkwood", 0)
            else:
                furrow = (x in (8, 12, 15))
                if furrow:
                    c = rc("darkwood", 1 if y < 25 else 0)
                elif x < 11:
                    c = rc("wood", 4 if (y + x) % 3 != 0 else 3)
                else:
                    c = rc("wood", 2 if (y + x) % 2 == 0 else 3)
            base.px(x, y, c)

    # Flared root toes anchoring stump into ground (y=27..29)
    base.px(4, 28, rc("darkwood", 1))
    base.px(4, 29, rc("darkwood", 0))
    base.hline(5, 8, 29, rc("darkwood", 1))
    base.px(7, 28, rc("wood", 4))
    base.hline(10, 13, 29, rc("darkwood", 0))
    base.px(11, 28, rc("wood", 3))
    base.hline(15, 18, 29, rc("darkwood", 0))
    base.px(18, 28, rc("darkwood", 0))

    # Forged iron hoop strap around oak stump (y=22..23) with rivets
    base.hline(5, 17, 22, rc("kuro", 3))
    base.hline(5, 17, 23, rc("kuro", 1))
    base.px(5, 22, rc("kuro", 1))
    base.px(17, 22, rc("kuro", 0))
    for rx in (7, 11, 15):
        base.px(rx, 22, rc("steel", 4))

    # --- Dwarven Horned Wrought-Iron Anvil (x=1..19, y=10..18) ---
    # Heavy splayed anvil feet resting on stump (x=6..16, y=17..18) + iron hold-down staples
    base.hline(6, 16, 18, rc("kuro", 0))
    base.hline(6, 16, 17, rc("kuro", 2))
    base.hline(7, 12, 17, rc("kuro", 3))
    base.vline(7, 17, 19, rc("kuro", 1))
    base.vline(15, 17, 19, rc("kuro", 0))

    # Sculpted narrow waist (x=8..14, y=14..16) with Dwarven bevel facet
    for y in range(14, 17):
        base.hline(8, 14, y, rc("kuro", 2))
        base.px(8, y, rc("kuro", 1))
        base.px(9, y, rc("kuro", 4 if y == 15 else 3))
        base.px(10, y, rc("steel", 3 if y == 15 else 2))
        base.px(14, y, rc("kuro", 0))

    # Broad anvil shoulder & heel overhang (x=5..19, y=12..13)
    base.hline(5, 18, 13, rc("kuro", 1))
    base.hline(6, 15, 13, rc("kuro", 2))
    base.px(19, 12, rc("kuro", 0))
    base.hline(5, 18, 12, rc("kuro", 3))
    base.hline(6, 14, 12, rc("steel", 3))

    # Conical tapering horn jutting left into clean air (x=1..5, y=10..13)
    base.px(1, 11, rc("steel", 5))
    base.px(1, 12, rc("kuro", 1))
    base.px(2, 11, rc("steel", 6))
    base.px(2, 12, rc("kuro", 2))
    base.px(3, 10, rc("steel", 5))
    base.px(3, 11, rc("steel", 5))
    base.px(3, 12, rc("kuro", 2))
    base.px(4, 10, rc("steel", 6))
    base.px(4, 11, rc("steel", 4))
    base.px(4, 12, rc("kuro", 2))
    base.px(4, 13, rc("kuro", 1))
    base.px(5, 10, rc("steel", 5))
    base.px(5, 11, rc("steel", 4))

    # Crisp 3/4 polished steel top face (x=6..18, y=10..11)
    base.hline(6, 18, 10, rc("steel", 5))
    base.hline(7, 14, 10, rc("steel", 6))
    base.hline(6, 18, 11, rc("steel", 4))
    base.px(18, 10, rc("steel", 3))
    base.px(18, 11, rc("kuro", 2))

    # --- Blacksmith Cross-Peen Hammer Leaning at Front-Left (x=2..7, y=20..29) ---
    handle_pts = [(7, 20), (6, 21), (6, 22), (5, 23), (5, 24), (4, 25), (4, 26)]
    for hx, hy in handle_pts:
        base.px(hx, hy, rc("cedar", 5))
        base.px(hx + 1, hy, rc("wood", 1))
    base.rect(2, 26, 6, 28, rc("kuro", 2))
    base.hline(2, 5, 26, rc("steel", 5))
    base.hline(3, 5, 27, rc("steel", 4))
    base.px(2, 27, rc("steel", 3))
    base.hline(2, 6, 29, rc("kuro", 0))
    base.px(6, 27, rc("kuro", 1))

    # --- Iron Blacksmith Tongs Gripping Sword Hilt on Right Heel (x=15..20, y=6..10) ---
    base.line(16, 8, 20, 6, rc("steel", 4))
    base.line(16, 9, 20, 8, rc("kuro", 3))
    base.px(18, 7, rc("steel", 5))
    base.px(20, 6, rc("kuro", 1))
    base.px(20, 8, rc("kuro", 1))

    # Sword steel crossguard & ricasso at right heel (x=15..17, y=8..11)
    base.px(16, 8, rc("steel", 6))
    base.px(16, 9, rc("steel", 5))
    base.px(16, 10, rc("steel", 4))
    base.px(16, 11, rc("kuro", 2))
    base.px(17, 9, rc("cha", 4))

    # --- Iron-Hooped Oak Quench Water Tub at Right (x=20..30, y=14..29) ---
    # Vertical oak staves cylinder (x=20..30, y=16..28)
    for y in range(16, 29):
        for x in range(20, 31):
            if x == 20:
                c = rc("wood", 1)
            elif x == 30:
                c = rc("wood", 0)
            elif x in (23, 26, 28):
                # Stave vertical seam
                c = rc("wood", 2 if x < 26 else 1)
            elif x < 25:
                c = rc("cedar", 4 if y < 25 else 3)
            elif x < 28:
                c = rc("wood", 4 if y < 25 else 3)
            else:
                c = rc("wood", 2)
            base.px(x, y, c)

    # Rounded tub bottom arc (y=28..29)
    base.px(20, 28, rc("pavement", 1))
    base.px(30, 28, rc("ink", 0))
    base.hline(21, 29, 28, rc("wood", 1))
    base.hline(22, 28, 29, rc("wood", 0))

    # Two riveted wrought-iron hoops around tub (y=19..20 and y=25..26)
    for hy in (19, 25):
        base.hline(20, 30, hy, rc("kuro", 3))
        base.hline(21, 25, hy, rc("steel", 3))
        base.hline(20, 30, hy + 1, rc("kuro", 1))
        base.px(20, hy, rc("kuro", 1))
        base.px(30, hy, rc("kuro", 0))
        base.px(22, hy, rc("steel", 5))
        base.px(27, hy, rc("steel", 4))

    # 3/4 oval wooden rim & cool quenching water surface (x=20..30, y=14..17)
    base.hline(21, 29, 14, rc("cedar", 4))
    base.hline(22, 27, 14, rc("cedar", 5))
    base.px(20, 15, rc("wood", 2))
    base.px(30, 15, rc("wood", 1))
    base.px(20, 16, rc("wood", 1))
    base.px(30, 16, rc("wood", 0))
    # Quench water interior (x=21..29, y=15..16) + front rim lip (y=17)
    base.hline(21, 29, 15, rc("glass", 2))
    base.hline(22, 28, 15, rc("glass", 4))
    base.hline(21, 29, 16, rc("glass", 3))
    base.hline(23, 27, 16, rc("glass", 5))
    base.hline(21, 29, 17, rc("cedar", 5))
    base.hline(26, 29, 17, rc("cedar", 3))
    # Hot quenched iron bar handle sticking out of tub corner
    base.px(28, 13, rc("kuro", 3))
    base.px(27, 14, rc("kuro", 2))
    base.px(26, 15, rc("red", 3))

    frames: list[Canvas] = []
    for f in range(n_frames):
        cv = base.clone()
        phase = 2.0 * math.pi * (f / n_frames)
        heat = 0.5 + 0.5 * math.sin(phase)  # 0.0 .. 1.0 pulsing forge heat

        # --- Freshly Forged Greatsword Blade on Anvil Face (x=6..15, y=9..11, tip pointing left!) ---
        for bx in range(6, 16):
            # Pointed blade tip at bx == 6, hottest forged zone at bx=7..13
            local_h = heat + (0.25 if 7 <= bx <= 13 else -0.15)
            if bx == 6:
                c_mid = rc("white", 6) if local_h > 0.65 else rc("yellow", 5)
                cv.px(bx, 10, c_mid)
                continue
            if local_h > 0.82:
                c_top, c_core, c_bot = rc("orange", 5), rc("white", 6), rc("red", 4)
            elif local_h > 0.52:
                c_top, c_core, c_bot = rc("orange", 4), rc("yellow", 5), rc("red", 3)
            elif local_h > 0.25:
                c_top, c_core, c_bot = rc("red", 4), rc("orange", 5), rc("maple", 3)
            else:
                c_top, c_core, c_bot = rc("red", 3), rc("orange", 4), rc("maple", 2)

            cv.px(bx, 9, c_top)
            cv.px(bx, 10, c_core)
            if bx >= 8:
                cv.px(bx, 11, c_bot)

        # Warm reflected orange glow on anvil top edge adjacent to blade
        if heat > 0.45:
            cv.hline(7, 14, 11, rc("red", 4 if heat > 0.75 else 3))
            cv.px(6, 11, rc("orange", 4))

        # Tiny rising forge sparks above hot blade (2 staggered motes)
        for m_i in range(2):
            m_prog = ((f / n_frames) + m_i * 0.5) % 1.0
            if m_prog < 0.75:
                mx = 8 + m_i * 4 + int(round(math.sin(phase + m_i * 2.1)))
                my = 8 - int(m_prog * 5.0)
                cv.px(mx, my, rc("yellow", 5) if m_prog < 0.35 else rc("orange", 4))

        # Quench water surface shimmer ripple
        rx_off = f % 4
        cv.px(22 + rx_off, 15, rc("coolwhite", 5))
        cv.px(27 - (rx_off // 2), 16, rc("glass", 6))
        cv.px(26, 15, rc("orange", 4) if f % 2 == 0 else rc("red", 3))

        # --- 8-Frame Curling White Steam Wisps Rising from Quench Tub ---
        # Primary central curling steam wisp + secondary shorter offset puff (parallel phase, never looping)
        for dy in range(1, 9):
            t = dy / 8.0
            sy = 14 - dy
            sx = 25 + int(round(math.sin(phase - dy * 0.65) * 1.25))
            if dy <= 2:
                cv.px(sx, sy, rc("white", 6))
                cv.px(sx + 1, sy, rc("coolwhite", 4))
            elif dy <= 5:
                cv.px(sx, sy, rc("coolwhite", 5 if dy <= 4 else 4))
            elif (dy + f) % 3 != 0:
                cv.px(sx, sy, rc("coolwhite", 3 if dy == 6 else 2))
        # Secondary smaller rising puff on right side of tub
        p2 = ((f + 3) % n_frames) / n_frames
        if p2 < 0.75:
            s2y = 14 - int(round(p2 * 6.0))
            s2x = 28 + int(round(math.sin(phase - 0.8) * 0.8))
            cv.px(s2x, s2y, rc("coolwhite", 5 if p2 < 0.35 else 3))

        frames.append(cv)

    return frames


# ==============================================================================
# 3. bd-v5-tavern-outdoor-feast (3x2 = 48x32px, 8 frames)
#    Adventurer & Mercenary Banquet Trestle Table (Giant Bone-In Roast & Ale!)
# ==============================================================================


def _draw_ale_tankard(cv: Canvas, x: int, y: int, handle_right: bool = True) -> None:
    """5x6 frothy golden ale mug with oak staves, brass band, handle & snowy foam cap."""
    # Mug body (3px wide core at x..x+2, y+1..y+5)
    for dy in range(1, 6):
        cv.px(x, y + dy, rc("wood", 4 if dy != 3 else 5))
        cv.px(x + 1, y + dy, rc("cedar", 5 if dy < 4 else 4))
        cv.px(x + 2, y + dy, rc("wood", 2 if dy != 3 else 3))
    # Brass hoop at y+3 & dark bottom contour at y+5
    cv.px(x, y + 3, rc("yellow", 3))
    cv.px(x + 1, y + 3, rc("yellow", 5))
    cv.px(x + 2, y + 3, rc("yellow", 2))
    cv.hline(x, x + 2, y + 5, rc("wood", 1))
    # Iron/wood handle on side
    hx = x + 3 if handle_right else x - 1
    cv.px(hx, y + 2, rc("steel", 4))
    cv.px(hx, y + 3, rc("steel", 3))
    cv.px(hx, y + 4, rc("kuro", 2))
    # Snowy frothy beer head + golden amber peek + foam drip
    cv.px(x, y, rc("white", 6))
    cv.px(x + 1, y - 1, rc("white", 6))
    cv.px(x + 1, y, rc("cream", 6))
    cv.px(x + 2, y, rc("cream", 5))
    cv.px(x + 1, y + 1, rc("yellow", 4))
    cv.px(x, y + 1, rc("white", 5))


def build_tavern_outdoor_feast() -> list[Canvas]:
    w, h, n_frames = 48, 32, 8
    base = Canvas(w, h)

    # Ground contact shadow beneath trestle table & twin benches
    draw_ground_shadow(base, 24.0, 27.5, 22.0, 3.6)

    # --- Back Wooden Bench (peeking behind tabletop at x=6..41, y=8..11) ---
    base.hline(6, 41, 8, rc("wood", 1))
    base.hline(7, 40, 9, rc("cedar", 4))
    base.hline(7, 26, 9, rc("cedar", 5))
    base.hline(6, 41, 10, rc("wood", 2))
    base.px(6, 9, rc("wood", 1))
    base.px(41, 9, rc("wood", 0))

    # --- Long Heavy Oak Plank Trestle Table (x=3..44, y=11..26) ---
    # 3/4 broad oak tabletop (x=3..44, y=11..20)
    fill_wood_planks(base, 3, 11, 44, 20, ramp="wood", base=4, plank_size=3, vertical=False, seed=55, contour=False)
    # Warm sunlit cedar highlights along left-top planks
    base.hline(4, 36, 11, rc("cedar", 5))
    base.hline(4, 43, 19, rc("cedar", 5))
    # Material-native dark oak border & iron corner studs
    base.hline(3, 44, 10, rc("wood", 1))
    base.vline(3, 11, 21, rc("wood", 1))
    base.vline(44, 11, 21, rc("wood", 0))
    for cx0, cy0 in ((4, 11), (43, 11), (4, 19), (43, 19)):
        base.px(cx0, cy0, rc("kuro", 2))

    # Table front apron & heavy trestle legs (y=20..26)
    base.hline(3, 44, 20, rc("wood", 2))
    base.hline(4, 43, 21, rc("darkwood", 2))
    base.hline(4, 43, 22, rc("darkwood", 1))
    for lx in (7, 23, 38):
        base.rect(lx, 22, lx + 2, 26, rc("darkwood", 2))
        base.vline(lx, 22, 26, rc("darkwood", 0))
        base.vline(lx + 2, 22, 26, rc("darkwood", 0))

    # Embroidered Crimson & Cream Banquet Runner across center (x=17..30, y=11..22)
    for y in range(11, 23):
        for x in range(17, 31):
            if x in (17, 30):
                c = rc("cream", 4 if y < 20 else 2)
            elif y >= 20:
                c = rc("maple", 2 if y == 20 else 1)
            else:
                c = rc("red", 2 if (x + y) % 3 == 0 else 3)
            base.px(x, y, c)
    # Golden tassels hanging on front runner hem
    for tx in (18, 21, 26, 29):
        base.px(tx, 23, rc("yellow", 4))

    # --- Front Oak Plank Bench (x=5..42, y=24..29) ---
    base.hline(5, 42, 23, rc("wood", 1))
    for x in range(6, 42):
        base.px(x, 24, rc("cedar", 5 if x < 30 else 4))
        base.px(x, 25, rc("wood", 4 if (x % 7 != 0) else 3))
    base.px(5, 24, rc("wood", 1))
    base.px(42, 24, rc("wood", 0))
    base.px(5, 25, rc("wood", 1))
    base.px(42, 25, rc("wood", 0))
    base.hline(5, 42, 26, rc("wood", 2))
    base.hline(6, 41, 27, rc("darkwood", 1))
    # Stout front bench legs + dark gaps under bench
    for blx in (8, 23, 37):
        base.rect(blx, 27, blx + 2, 29, rc("wood", 3))
        base.vline(blx, 27, 29, rc("darkwood", 1))
        base.vline(blx + 2, 27, 29, rc("darkwood", 0))
        base.hline(blx, blx + 2, 29, rc("darkwood", 0))

    # --- Feast Prop 1: 2-Arm Brass Candelabra at Left-Back (x=6..10, y=6..12) ---
    base.hline(7, 9, 12, rc("yellow", 2))
    base.px(8, 12, rc("yellow", 4))
    base.vline(8, 8, 11, rc("yellow", 4))
    base.hline(6, 10, 9, rc("yellow", 3))
    base.px(6, 8, rc("yellow", 5))
    base.px(10, 8, rc("yellow", 4))
    for cx in (6, 10):
        base.vline(cx, 6, 7, rc("cream", 5))
        base.px(cx, 6, rc("cream", 6))

    # --- Feast Prop 2: Wooden Trencher of Crusty Bread & Golden Cheese (x=4..12, y=13..18) ---
    base.ellipse(8.0, 16.0, 4.0, 2.4, rc("darkwood", 2))
    base.ellipse(8.0, 15.7, 3.4, 1.9, rc("wood", 4))
    # Crusty scored boule loaf (x=5..8, y=14..17)
    base.ellipse(6.5, 15.2, 2.0, 1.6, rc("orange", 3))
    base.px(6, 14, rc("orange", 5))
    base.px(7, 14, rc("straw", 5))
    base.px(6, 15, rc("cream", 5))
    # Cut golden cheese wedge (x=9..11, y=14..16)
    base.rect(9, 14, 11, 16, rc("yellow", 4))
    base.hline(9, 11, 14, rc("yellow", 5))
    base.px(11, 16, rc("orange", 3))

    # --- Feast Prop 3: Giant Glazed Bone-In Roast Meat Platter (x=14..33, y=9..18) ---
    # Pewter/silver oval platter + parsley garnish bed
    base.ellipse(23.5, 15.5, 7.6, 3.3, rc("steel", 2))
    base.ellipse(23.5, 15.2, 6.8, 2.7, rc("steel", 5))
    base.ellipse(23.5, 15.2, 5.8, 2.1, rc("steel", 3))
    for gx, gy in ((18, 15), (19, 16), (20, 17), (27, 17), (28, 16), (29, 15)):
        base.px(gx, gy, rc("foliage", 4 if (gx + gy) % 2 == 0 else 3))

    # Ivory bone ends jutting unmistakably left (x=14..18) and right (x=29..33) with dark outline
    base.rect(14, 11, 16, 15, rc("wood", 1))
    base.hline(15, 18, 13, rc("cream", 6))
    base.px(14, 12, rc("white", 6))
    base.px(15, 12, rc("cream", 6))
    base.px(14, 14, rc("cream", 5))
    base.px(15, 14, rc("cream", 4))

    base.rect(31, 11, 33, 15, rc("wood", 1))
    base.hline(29, 32, 13, rc("cream", 6))
    base.px(33, 12, rc("white", 6))
    base.px(32, 12, rc("cream", 6))
    base.px(33, 14, rc("cream", 5))
    base.px(32, 14, rc("cream", 4))

    # Huge honey-glazed roast haunch (x=18..29, y=9..16)
    for y in range(9, 17):
        for x in range(18, 30):
            dx = (x - 23.5) / 5.9
            dy = (y - 13.0) / 4.0
            d2 = dx * dx + dy * dy
            if d2 > 1.0:
                continue
            if d2 > 0.78:
                base.px(x, y, rc("cha", 1 if y >= 13 else 2))
            else:
                light = -dx * 0.55 - dy * 0.85
                if light > 0.45:
                    c = rc("rooftile", 5)
                elif light > 0.12:
                    c = rc("rooftile", 4)
                elif light > -0.22:
                    c = rc("rooftile", 3)
                else:
                    c = rc("cha", 2)
                base.px(x, y, c)

    # Crispy cross-score sear bands & glossy honey glaze highlights + juicy cut ring
    for sx in (20, 23, 26):
        base.line(sx, 10, sx + 1, 15, rc("cha", 2))
    base.hline(20, 25, 10, rc("orange", 5))
    base.px(21, 11, rc("cream", 6))
    base.px(22, 11, rc("orange", 5))
    base.px(25, 11, rc("rooftile", 5))
    base.px(28, 12, rc("pink", 4))
    base.px(28, 13, rc("cream", 5))
    base.px(28, 14, rc("pink", 3))

    # --- Feast Prop 4: 3 Frothy Golden Ale Tankards & Spilled Coins ---
    _draw_ale_tankard(base, 11, 14, handle_right=False)
    _draw_ale_tankard(base, 35, 10, handle_right=True)
    _draw_ale_tankard(base, 39, 13, handle_right=True)

    # Leather coin pouch & spilled gold/silver coins (x=32..37, y=16..19)
    base.rect(32, 16, 33, 18, rc("cha", 3))
    base.px(32, 15, rc("yellow", 4))
    base.px(32, 16, rc("cha", 5))
    for cx, cy, ci in ((34, 17, 5), (35, 18, 4), (36, 17, 5), (33, 19, 4), (37, 18, 3)):
        base.px(cx, cy, rc("yellow", ci))

    frames: list[Canvas] = []
    for f in range(n_frames):
        cv = base.clone()
        phase = 2.0 * math.pi * (f / n_frames)

        # Animated twin candle flames on brass candelabra (x=6 and x=10, base y=5)
        for ci, cx in enumerate((6, 10)):
            sway = int(round(math.sin(phase + ci * 1.8) * 0.6))
            tall_f = 3 if (f + ci) % 3 != 0 else 2
            cv.px(cx, 5, rc("yellow", 5))
            cv.px(cx + sway, 4, rc("orange", 5))
            if tall_f == 3:
                cv.px(cx + sway, 3, rc("red", 4))

        # Coin glint & frothy ale bubble pop
        if f in (2, 3):
            cv.px(36, 17, rc("white", 6))
        if f in (5, 6):
            cv.px(36, 9, rc("white", 6))

        # --- 8-Frame Savory Curling Steam Wisps Above the Giant Roast ---
        for w_col, base_x, h_max, p_lag in ((0, 22, 6, 0.0), (1, 26, 5, 0.7)):
            for dy in range(1, h_max + 1):
                sy = 9 - dy
                sx = base_x + int(round(math.sin(phase - dy * 0.75 - p_lag) * 1.0))
                if dy == 1:
                    cv.px(sx, sy, rc("white", 6))
                elif dy <= 3:
                    cv.px(sx, sy, rc("cream", 6 if dy == 2 else 5))
                elif (dy + f + w_col) % 3 != 0:
                    cv.px(sx, sy, rc("coolwhite", 4 if dy == 4 else 3))

        frames.append(cv)

    return frames


# ==============================================================================
# 4. bd-v5-guild-weapon-stall (3x2 = 48x32px, 8 frames, ZERO text)
#    Frontier Mercenary Arms & Armor Market Stall (Crimson-Ochre Striped Awning)
# ==============================================================================


def _draw_weapon_stall_awning(cv: Canvas, frame_idx: int, n_frames: int) -> None:
    """Sloped 3/4 crimson-and-ochre striped canvas awning + swaying scalloped valance (NO text)."""
    phase = 2.0 * math.pi * (frame_idx / n_frames)

    # Ridge timber beam at top (x=3..44, y=1..2)
    cv.hline(3, 44, 1, rc("wood", 2))
    cv.hline(4, 43, 2, rc("cedar", 4))

    # Sloped canvas roof plane (x=2..45, y=3..9), 7 alternating stripes (width ~6px each)
    for y in range(3, 10):
        # Slight outward flare toward front eave
        x_left = 3 if y < 5 else 2
        x_right = 44 if y < 5 else 45
        for x in range(x_left, x_right + 1):
            # Subtle 3/4 perspective slant outward from center
            rel_x = x - 24
            slant = (rel_x * (y - 3)) // 26
            stripe = (x - slant - 2) // 6
            in_stripe = (x - slant - 2) % 6
            is_crimson = (stripe % 2 == 0)

            # Sunlit upper-left slope, slightly shaded near front eave crease (y=9)
            shade = 0
            if y == 3:
                shade = 1
            elif y == 9:
                shade = -1
            if x > 34:
                shade -= 1
            # Subtle seam line between stripes
            if in_stripe == 0 and x > x_left:
                shade -= 1

            if is_crimson:
                c = rc("red", max(1, min(5, 3 + shade)))
            else:
                c = rc("straw", max(2, min(5, 4 + shade)))
            cv.px(x, y, c)

    # Material-colored awning side contours
    cv.vline(2, 5, 9, rc("red", 0))
    cv.vline(45, 5, 9, rc("red", 0))
    cv.px(3, 3, rc("red", 1))
    cv.px(44, 3, rc("red", 0))

    # Golden cord braid along front eave crease (y=9)
    for x in range(2, 46):
        if x % 2 == 0:
            cv.px(x, 9, rc("yellow", 4 if x < 32 else 3))

    # Hanging scalloped valance fringe (y=10..12) swaying 1px with wind wave
    for x in range(2, 46):
        stripe = (x - 2) // 6
        in_s = (x - 2) % 6
        is_crimson = (stripe % 2 == 0)
        wave = math.sin(phase - stripe * 0.85)
        sway_drop = 1 if wave > 0.45 else 0
        # Rounded scallop: deeper in middle of each 6px stripe (in_s in 1..4)
        base_len = 2 if (1 <= in_s <= 4) else 1
        val_len = base_len + (sway_drop if (2 <= in_s <= 3) else 0)
        for dy in range(val_len):
            vy = 10 + dy
            if dy == val_len - 1:
                c = rc("maple", 1) if is_crimson else rc("straw", 2)
            else:
                c = rc("red", 3) if is_crimson else rc("straw", 4)
            cv.px(x, vy, c)
        # Tiny brass bead tip at center of each scallop
        if in_s in (2, 3) and val_len >= 2:
            cv.px(x, 10 + val_len - 1, rc("yellow", 4))


def build_guild_weapon_stall() -> list[Canvas]:
    w, h, n_frames = 48, 32, 8
    base = Canvas(w, h)

    # Ground contact shadow beneath booth counter, shield & arrow barrel
    draw_ground_shadow(base, 24.0, 28.2, 22.0, 3.2)

    # --- Shaded Back Timber Rack & Corner Posts (x=4..43, y=10..28) ---
    # Deep interior slatted weapon display wall (x=6..41, y=10..19)
    for y in range(10, 20):
        for x in range(6, 42):
            if y % 3 == 0:
                base.px(x, y, rc("darkwood", 0))
            else:
                base.px(x, y, rc("darkwood", 2 if (x + y) % 5 != 0 else 1))

    # Sturdy front-left & front-right oak posts (x=4..5 and x=41..42, y=9..29)
    for px0, dark_r in ((4, False), (41, True)):
        for y in range(9, 30):
            base.px(px0, y, rc("wood", 1 if dark_r else 4))
            base.px(px0 + 1, y, rc("wood", 0 if dark_r else 2))
        base.hline(px0, px0 + 1, 29, rc("darkwood", 0))

    # --- Back Rack Merchandise (y=11..19) ---
    # 1) Steel Breastplate Cuirass on Stand (left: x=7..14, y=11..19)
    base.vline(10, 11, 19, rc("wood", 3))
    base.hline(8, 12, 12, rc("wood", 4))
    for y in range(12, 19):
        for x in range(8, 14):
            if (y == 12 and x in (8, 13)) or (y == 18 and x in (8, 13)):
                continue
            if x == 8 or y == 18:
                c = rc("kuro", 1)
            elif x == 13:
                c = rc("steel", 1)
            elif x in (9, 10) and y in (13, 14, 15):
                c = rc("steel", 5 if x == 9 else 6)
            elif x == 11:
                c = rc("steel", 4)
            else:
                c = rc("steel", 2)
            base.px(x, y, c)
    # Leather shoulder straps & brass buckles on breastplate
    base.px(9, 12, rc("cha", 4))
    base.px(12, 12, rc("cha", 3))
    base.hline(9, 12, 16, rc("cha", 3))
    base.px(10, 16, rc("yellow", 4))

    # 2) Crossed Twin Daggers on Crimson Shield Plaque (center: x=17..25, y=11..18)
    base.rect(18, 12, 24, 17, rc("maple", 1))
    base.frame(18, 12, 24, 17, rc("wood", 2))
    # Diagonal dagger 1: top-left (17,12) -> bottom-right tip (25,18)
    base.line(18, 13, 24, 17, rc("steel", 5))
    base.px(17, 12, rc("yellow", 4))
    base.px(18, 12, rc("cha", 4))
    base.px(19, 12, rc("yellow", 5))
    base.px(17, 13, rc("yellow", 3))
    # Diagonal dagger 2: top-right (25,12) -> bottom-left tip (17,18)
    base.line(24, 13, 18, 17, rc("steel", 6))
    base.px(25, 12, rc("yellow", 4))
    base.px(24, 12, rc("cha", 4))
    base.px(23, 12, rc("yellow", 5))
    base.px(25, 13, rc("yellow", 3))
    base.px(21, 15, rc("white", 6))

    # 3) Wooden Mercenary Crossbow (right rack/counter: x=28..38, y=12..19)
    # Curved steel bow prod spanning x=28..37, y=13..15
    base.hline(30, 35, 13, rc("steel", 5))
    base.hline(28, 30, 14, rc("steel", 4))
    base.hline(35, 37, 14, rc("steel", 3))
    base.px(28, 15, rc("kuro", 2))
    base.px(37, 15, rc("kuro", 1))
    # Taut bowstring at y=16
    base.hline(29, 36, 16, rc("cream", 4))
    # Carved walnut crossbow stock/tiller (x=32..33, y=12..19) + brass trigger nut + bolt
    base.vline(32, 12, 19, rc("cedar", 4))
    base.vline(33, 12, 19, rc("wood", 2))
    base.px(32, 12, rc("steel", 6))  # quarrel iron bolt tip
    base.px(32, 16, rc("yellow", 4))

    # --- Wooden Display Counter & Mercenary Greatsword (x=4..42, y=19..29) ---
    # 3/4 plank countertop (x=4..42, y=19..23)
    fill_wood_planks(base, 4, 19, 42, 23, ramp="cedar", base=4, plank_size=3, vertical=False, seed=91, contour=False)
    base.hline(4, 42, 19, rc("wood", 2))
    base.hline(5, 41, 23, rc("cedar", 5))
    base.hline(4, 42, 24, rc("wood", 1))

    # Oiled dark-olive weapon cloth under the greatsword (x=10..31, y=20..23)
    base.rect(10, 20, 31, 22, rc("moss", 1))
    base.hline(11, 30, 20, rc("moss", 2))
    base.hline(12, 28, 23, rc("moss", 2))

    # 4) Mercenary Claymore / Greatsword lying across counter (x=8..31, y=20..22)
    # Leather grip & pommel on left (x=8..12) + wide brass crossguard at x=13
    base.px(8, 21, rc("yellow", 5))
    base.hline(9, 12, 21, rc("cha", 3))
    base.px(10, 21, rc("cha", 5))
    base.vline(13, 19, 23, rc("yellow", 4))
    base.px(13, 19, rc("yellow", 5))
    base.px(13, 23, rc("yellow", 2))
    # Broad double-edged steel blade with fuller groove (x=14..30, y=20..22)
    base.hline(14, 28, 20, rc("steel", 6))
    base.hline(14, 29, 21, rc("steel", 4))
    base.hline(15, 26, 21, rc("kuro", 3))  # fuller blood groove
    base.hline(14, 28, 22, rc("steel", 3))
    base.px(30, 21, rc("steel", 5))  # sharp point

    # Counter front wooden paneling (x=6..40, y=25..28)
    fill_wood_planks(base, 6, 25, 40, 28, ramp="wood", base=3, plank_size=4, vertical=True, seed=92, contour=False)
    base.hline(6, 40, 28, rc("darkwood", 0))
    for rx0 in (8, 19, 30):
        base.frame(rx0, 25, rx0 + 7, 27, rc("darkwood", 1))

    # 5) Iron-Bossed Heater/Round Shield Leaning Front-Right (x=33..41, y=20..29)
    for y in range(20, 30):
        for x in range(33, 42):
            dx = (x - 37.0) / 4.3
            dy = (y - 24.5) / 4.8
            d2 = dx * dx + dy * dy
            if d2 > 1.0:
                continue
            if d2 > 0.72:
                # Riveted steel rim
                c = rc("steel", 5 if (dx + dy < -0.2) else (3 if dx < 0.3 else 1))
            elif d2 < 0.16:
                # Raised central iron umbo boss
                c = rc("steel", 6 if (x <= 37 and y <= 24) else 4)
            else:
                # Painted crimson & dark-oak quartered shield face
                is_q = ((x < 37) ^ (y < 25))
                if is_q:
                    c = rc("red", 4 if dy < 0 else 2)
                else:
                    c = rc("wood", 4 if dy < 0 else 2)
            base.px(x, y, c)
    base.px(37, 24, rc("white", 6))

    # Quiver barrel of fletched arrows tucked beside right post (x=43..46, y=18..29)
    base.rect(43, 22, 46, 28, rc("wood", 3))
    base.vline(43, 22, 28, rc("wood", 4))
    base.vline(46, 22, 28, rc("darkwood", 0))
    base.hline(43, 46, 24, rc("kuro", 2))
    base.hline(43, 46, 27, rc("kuro", 1))
    base.hline(43, 46, 29, rc("darkwood", 0))
    # White & red feather fletchings sticking out of barrel (y=18..21)
    for ax, fc in ((43, "white"), (45, "red"), (46, "cream")):
        base.vline(ax, 19, 21, rc("cedar", 4))
        base.px(ax, 18, rc(fc, 5))
        base.px(ax, 19, rc(fc, 4))

    frames: list[Canvas] = []
    for f in range(n_frames):
        cv = base.clone()
        _draw_weapon_stall_awning(cv, f, n_frames)

        # Traveling specular steel sheen across greatsword blade & armor glints
        sheen_x = 15 + f * 2
        if 14 <= sheen_x <= 28:
            cv.px(sheen_x, 20, rc("white", 6))
            cv.px(sheen_x + 1, 21, rc("steel", 6))
        if f in (1, 2):
            draw_sparkle(cv, 10, 14, 2 if f == 1 else 1, core=rc("white", 6), arm=rc("coolwhite", 4))
        elif f in (4, 5):
            draw_sparkle(cv, 37, 24, 2 if f == 4 else 1, core=rc("white", 6), arm=rc("steel", 6))
        elif f == 6:
            cv.px(21, 15, rc("white", 6))
            cv.px(32, 12, rc("white", 6))

        frames.append(cv)

    return frames


# ==============================================================================
# 5. bd-v5-arcane-curio-stall (3x2 = 48x32px, 12 frames, ZERO text)
#    Wandering Mage & Magic-Stone Curio Stall (Midnight-Navy Celestial Awning)
# ==============================================================================


def _draw_arcane_awning(cv: Canvas, frame_idx: int, n_frames: int) -> None:
    """Deep midnight-navy sloped awning embroidered with golden crescent moon & stars (NO text)."""
    phase = 2.0 * math.pi * (frame_idx / n_frames)

    # Dark walnut ridge pole + gilded brass finial orbs at ends (x=3..44, y=1..2)
    cv.hline(4, 43, 1, rc("darkwood", 2))
    cv.hline(5, 42, 2, rc("yellow", 3))
    for fx in (3, 44):
        cv.px(fx, 1, rc("yellow", 5))
        cv.px(fx, 2, rc("yellow", 3))

    # Sloped midnight-navy velvet canopy (x=2..45, y=3..9)
    for y in range(3, 10):
        xl = 3 if y < 5 else 2
        xr = 44 if y < 5 else 45
        for x in range(xl, xr + 1):
            fold = ((x - 2) % 8)
            if x in (xl, xr):
                n_idx = 0
            elif y == 3:
                n_idx = 4 if x < 30 else 3
            elif y == 9:
                n_idx = 1
            elif fold in (0, 7):
                n_idx = 1
            elif fold in (2, 3) and x < 34:
                n_idx = 3
            else:
                n_idx = 2
            cv.px(x, y, rc("navy", n_idx))

    # Gold-braided side borders & stitched eave trim
    for y in range(3, 10):
        cv.px(4 if y < 5 else 3, y, rc("yellow", 3))
        cv.px(43 if y < 5 else 44, y, rc("yellow", 2))
    for x in range(3, 45):
        cv.px(x, 9, rc("yellow", 4 if (x % 2 == 0 and x < 34) else 3))

    # Embroidered Golden Crescent Moon at center (x=22..26, y=4..8) — pure celestial art, ZERO text
    moon_pts = [
        (24, 4, 5), (25, 4, 4),
        (23, 5, 5), (24, 5, 4),
        (22, 6, 5), (23, 6, 5),
        (23, 7, 5), (24, 7, 4),
        (24, 8, 4), (25, 8, 3),
    ]
    for mx, my, yi in moon_pts:
        cv.px(mx, my, rc("yellow", yi))
    cv.px(23, 6, rc("cream", 6))

    # Symmetrical embroidered 4-point golden stars & constellation dots on canopy
    for sx, sy in ((12, 6), (35, 6)):
        cv.px(sx, sy, rc("cream", 6))
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            cv.px(sx + dx, sy + dy, rc("yellow", 4))
    for dx, dy in ((8, 5), (16, 4), (18, 7), (29, 5), (31, 7), (39, 5)):
        cv.px(dx, dy, rc("yellow", 3 if (dx + frame_idx) % 4 != 0 else 5))

    # Pointed midnight-navy valance flags (y=10..12) + gently swaying golden tassels
    for seg in range(7):
        sx0 = 3 + seg * 6
        sway = 1 if math.sin(phase - seg * 0.7) > 0.5 else 0
        for ox in range(6):
            vx = sx0 + ox
            if vx >= 45:
                continue
            depth = 2 if ox in (2, 3) else 1
            for dy in range(depth):
                cv.px(vx, 10 + dy, rc("navy", 2 if dy == 0 else 1))
        # Golden tassel tip under each pointed scallop
        tx = sx0 + 2 + (sway if seg % 2 == 0 else 0)
        if tx < 45:
            cv.px(tx, 12, rc("yellow", 5 if (seg + frame_idx) % 3 == 0 else 4))


def build_arcane_curio_stall() -> list[Canvas]:
    w, h, n_frames = 48, 32, 12
    base = Canvas(w, h)

    # Ground contact shadow beneath arcane booth
    draw_ground_shadow(base, 24.0, 28.2, 22.0, 3.2)

    # --- Shaded Mystic Curio Back Shelf & Walnut Posts (x=4..43, y=10..29) ---
    for y in range(10, 20):
        for x in range(6, 42):
            base.px(x, y, rc("ink", 0 if y in (10, 15) else 1))
    # Shelf ledge at y=16 across back wall
    base.hline(6, 41, 16, rc("darkwood", 4))
    base.hline(6, 41, 17, rc("darkwood", 1))

    # Carved darkwood corner posts (x=4..5 and x=42..43, y=9..29)
    for px0, right_side in ((4, False), (42, True)):
        for y in range(9, 30):
            base.px(px0, y, rc("darkwood", 2 if right_side else 4))
            base.px(px0 + 1, y, rc("darkwood", 0 if right_side else 2))
        base.hline(px0, px0 + 1, 29, rc("darkwood", 0))
        base.px(px0, 14, rc("yellow", 3))

    # Hanging arcane brass lantern on left post bracket (x=1..4, y=11..16)
    base.hline(1, 3, 11, rc("yellow", 3))
    base.px(2, 12, rc("kuro", 3))
    base.hline(1, 3, 13, rc("kuro", 2))
    base.rect(1, 14, 3, 15, rc("glass", 4))
    base.px(2, 14, rc("glass", 6))
    base.hline(1, 3, 16, rc("kuro", 1))

    # --- Velvet-Draped Display Counter (x=4..43, y=19..29) ---
    # Royal midnight-navy velvet countertop (x=5..42, y=19..22)
    for y in range(19, 23):
        for x in range(5, 43):
            c = rc("navy", 3 if (y in (20, 21) and x < 36) else 2)
            if y == 19:
                c = rc("navy", 1)
            base.px(x, y, c)
    base.hline(5, 42, 22, rc("yellow", 3))

    # Gold-bordered front velvet altar skirt (x=8..39, y=23..27, NO text — pure diamond border)
    fill_wood_planks(base, 6, 23, 41, 28, ramp="darkwood", base=3, plank_size=4, vertical=True, seed=108, contour=False)
    base.hline(6, 41, 28, rc("darkwood", 0))
    for y in range(23, 28):
        for x in range(9, 39):
            if y == 27 or x in (9, 38):
                c = rc("yellow", 3 if (x + y) % 2 == 0 else 4)
            elif y == 25 and (x - 9) % 6 == 3:
                # Tiny golden diamond stud motif
                c = rc("yellow", 5)
            else:
                c = rc("navy", 1 if y > 24 else 2)
            base.px(x, y, c)

    # --- Upper Shelf Curios: Corked Potion Flasks & Brass Astrolabe (y=11..15) ---
    # 3 colorful apothecary flasks on back shelf left-center (x=13..21, y=12..15)
    shelf_potions = [
        (13, "red", 4, "pink", 4),
        (16, "yellow", 4, "orange", 4),
        (19, "teal", 4, "green", 5),
    ]
    for px, r1, i1, r2, i2 in shelf_potions:
        base.px(px + 1, 12, rc("cedar", 4))  # cork
        base.hline(px, px + 2, 13, rc("coolwhite", 4))
        base.rect(px, 14, px + 2, 15, rc(r1, i1))
        base.px(px, 14, rc("white", 6))
        base.px(px + 1, 14, rc(r2, i2))

    # Miniature Brass Astrolabe / Armillary Sphere on upper-right shelf (x=29..35, y=10..15)
    base.hline(31, 33, 15, rc("yellow", 3))
    base.px(32, 14, rc("yellow", 4))
    base.ring_ellipse(32.0, 12.0, 2.6, 2.2, 1.0, rc("yellow", 4))
    base.line(30, 13, 34, 11, rc("orange", 4))
    base.px(32, 12, rc("glass", 5))
    base.px(31, 10, rc("yellow", 5))

    # --- Countertop Merchandise (y=15..22) ---
    # 1) Glowing Azure & Emerald Magic Stones on crimson velvet pad (x=6..15, y=16..21)
    base.hline(7, 14, 21, rc("maple", 2))
    # Tall faceted Azure Mana Crystal (x=7..10, y=16..20)
    azure_pts = [
        (8, 16, "glass", 6), (9, 16, "blue", 4),
        (7, 17, "glass", 5), (8, 17, "white", 6), (9, 17, "blue", 5), (10, 17, "blue", 3),
        (7, 18, "blue", 4), (8, 18, "glass", 5), (9, 18, "blue", 4), (10, 18, "navy", 2),
        (7, 19, "blue", 3), (8, 19, "blue", 4), (9, 19, "blue", 3), (10, 19, "navy", 1),
        (8, 20, "blue", 2), (9, 20, "navy", 1),
    ]
    for cx, cy, rn, ri in azure_pts:
        base.px(cx, cy, rc(rn, ri))

    # Faceted Emerald Spirit Crystal beside it (x=11..14, y=17..20)
    emerald_pts = [
        (12, 17, "foliage", 6), (13, 17, "green", 4),
        (11, 18, "green", 5), (12, 18, "white", 6), (13, 18, "green", 4), (14, 18, "teal", 2),
        (11, 19, "green", 4), (12, 19, "green", 5), (13, 19, "teal", 3), (14, 19, "green", 1),
        (12, 20, "green", 2), (13, 20, "green", 1),
    ]
    for cx, cy, rn, ri in emerald_pts:
        base.px(cx, cy, rc(rn, ri))

    # 2) Mystic Crystal Ball on Clawed Brass Tripod (center: x=20..26, y=15..21)
    base.px(21, 21, rc("yellow", 3))
    base.px(23, 21, rc("yellow", 5))
    base.px(25, 21, rc("yellow", 2))
    base.hline(21, 25, 20, rc("yellow", 4))
    # 5x5 crystal sphere at (21..25, 15..19)
    for y in range(15, 20):
        for x in range(21, 26):
            if (x in (21, 25)) and (y in (15, 19)):
                continue
            if x == 25 or y == 19:
                c = rc("blue", 2)
            elif x == 21 or y == 15:
                c = rc("glass", 5)
            else:
                c = rc("glass", 4)
            base.px(x, y, c)
    base.px(22, 16, rc("white", 6))

    # 3) Foreground Corked Ruby & Amethyst Elixir Vials (x=28..34, y=17..21)
    # Ruby round-bellied potion flask (x=28..30, y=17..21)
    base.px(29, 17, rc("cedar", 5))
    base.px(29, 18, rc("coolwhite", 5))
    base.rect(28, 19, 30, 21, rc("red", 4))
    base.px(28, 19, rc("white", 6))
    base.px(29, 19, rc("red", 5))
    base.px(30, 21, rc("maple", 2))
    # Tall slim amethyst/pink phial (x=32..33, y=17..21)
    base.px(32, 17, rc("cedar", 4))
    base.vline(32, 18, 21, rc("pink", 4))
    base.vline(33, 18, 21, rc("pink", 2))
    base.px(32, 18, rc("white", 6))

    # 4) Stacked Leather-Bound Grimoires with Gold Clasps (right: x=35..41, y=17..21)
    # Bottom crimson tome (y=20..21)
    base.rect(35, 20, 41, 21, rc("maple", 3))
    base.hline(36, 40, 21, rc("cream", 5))  # gilded page edges
    base.px(38, 20, rc("yellow", 5))
    # Middle emerald tome (y=18..19)
    base.rect(36, 18, 41, 19, rc("midori", 3))
    base.hline(37, 40, 19, rc("cream", 4))
    base.px(39, 18, rc("yellow", 4))
    # Rolled parchment scroll & brass seal on top (x=36..40, y=17)
    base.hline(36, 40, 17, rc("cream", 5))
    base.px(38, 17, rc("red", 4))

    frames: list[Canvas] = []
    # Swirling inner nebula coordinates inside crystal ball (around 23, 17)
    orb_ring = [(23, 16), (24, 16), (24, 17), (24, 18), (23, 18), (22, 18), (22, 17), (22, 16)]

    for f in range(n_frames):
        cv = base.clone()
        _draw_arcane_awning(cv, f, n_frames)

        phase = 2.0 * math.pi * (f / n_frames)
        pulse_az = 0.5 + 0.5 * math.sin(phase)
        pulse_em = 0.5 + 0.5 * math.sin(phase - 2.1)

        # Pulse Azure & Emerald magic stones
        if pulse_az > 0.65:
            cv.px(8, 16, rc("white", 6))
            cv.px(9, 17, rc("glass", 6))
            cv.px(7, 18, rc("glass", 6))
        elif pulse_az < 0.30:
            cv.px(8, 17, rc("glass", 5))

        if pulse_em > 0.65:
            cv.px(12, 17, rc("white", 6))
            cv.px(13, 18, rc("foliage", 6))
            cv.px(11, 19, rc("green", 5))

        # Swirling pink/cyan nebula mist inside the crystal ball across 12 frames
        ox1, oy1 = orb_ring[f % len(orb_ring)]
        ox2, oy2 = orb_ring[(f + 4) % len(orb_ring)]
        cv.px(ox1, oy1, rc("pink", 4))
        cv.px(ox2, oy2, rc("glass", 6))
        cv.px(23, 17, rc("white", 6) if f % 3 == 0 else rc("pink", 5))
        cv.px(22, 16, rc("white", 6))

        # Hanging arcane lantern pulse on left post
        cv.px(2, 14, rc("white", 6) if f % 2 == 0 else rc("glass", 6))
        cv.px(2, 15, rc("glass", 5) if f % 3 != 0 else rc("teal", 5))

        # Coordinated 12-frame twinkling sparkles across curios
        if f in (0, 1):
            draw_sparkle(cv, 8, 15, 2 if f == 0 else 1, core=rc("white", 6), arm=rc("glass", 6))
        elif f in (3, 4):
            draw_sparkle(cv, 23, 15, 2 if f == 3 else 1, core=rc("white", 6), arm=rc("pink", 4))
        elif f in (6, 7):
            draw_sparkle(cv, 12, 16, 2 if f == 6 else 1, core=rc("white", 6), arm=rc("green", 5))
        elif f in (9, 10):
            draw_sparkle(cv, 32, 11, 2 if f == 9 else 1, core=rc("white", 6), arm=rc("yellow", 5))
        elif f == 11:
            cv.px(29, 19, rc("white", 6))
            cv.px(38, 20, rc("white", 6))

        frames.append(cv)

    return frames


# ==============================================================================
# Entry Point
# ==============================================================================


def build_all() -> None:
    save_png_kit("bd-v5-alchemist-herb-garden", build_alchemist_herb_garden(), rep_frame=2)
    save_png_kit("bd-v5-dwarven-anvil-forge", build_dwarven_anvil_forge(), rep_frame=2)
    save_png_kit("bd-v5-tavern-outdoor-feast", build_tavern_outdoor_feast(), rep_frame=2)
    save_png_kit("bd-v5-guild-weapon-stall", build_guild_weapon_stall(), rep_frame=2)
    save_png_kit("bd-v5-arcane-curio-stall", build_arcane_curio_stall(), rep_frame=2)


if __name__ == "__main__":
    build_all()
